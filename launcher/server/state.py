"""《精锐纪元》v0.3.1 指挥官存档、统一全池刷新、遗物/战后3选1、学派/诅咒/羁绊与卡牌锻造状态管理。"""
from __future__ import annotations

import json
import random
import threading
import time
from pathlib import Path
from typing import Any

import catalog
import datapath

UNIT_POOL_SIZE = 3
PERK_POOL_SIZE = 4
REGULAR_POOL_SIZE = 4

UNIFIED_REROLL_BASE = 70
UNIT_PERK_EQUIP_LIMIT = 2
BASE_TECH_SLOTS = 8
MAX_TECH_SLOTS = 17
MAX_LOCKED_OFFERS = 2
SHOP_FORGE_COST = 130
SHOP_PURGE_COST = 100
SHOP_REFORGE_COST = 40
REFORGE_REFUND_CREDITS = 100
CARD_REWARD_SKIP_CREDITS = 40
RELIC_SKIP_CREDITS = 50
SHOP_RELIEVE_DRAWBACK_COST = 90
FLOOR_BUY_BASE = 2
FLOOR_BUY_SMUGGLER = 3


def _default_meta() -> dict[str, Any]:
    return {
        "medals": 0,
        "totalMedalsEarned": 0,
        "totalClears": 0,
        "highestDifficultyCleared": 0,
        "clearedDoctrines": [],
        "upgrades": {},
    }


def _default_unlocked_units() -> list[str]:
    return [u["id"] for u in catalog.UNITS if u.get("defaultUnlocked")]


def _pick_unit_offers(unlocked: set[str], prev: list[str] | None = None, exclude: set[str] | None = None, limit: int = UNIT_POOL_SIZE) -> list[str]:
    if limit <= 0:
        return []
    ex = exclude or set()
    candidates = [u["id"] for u in catalog.UNITS if u["id"] not in unlocked and u["id"] not in ex]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [cid for cid in candidates if cid not in prev_set]
    pool = fresh if len(fresh) >= min(limit, len(candidates)) else candidates
    return random.sample(pool, k=min(limit, len(pool)))


def _pick_perk_offers(
    unlocked: set[str],
    owned: set[str],
    prev: list[str] | None = None,
    exclude: set[str] | None = None,
    limit: int = PERK_POOL_SIZE,
    focus_unit_id: str = "",
) -> list[str]:
    if limit <= 0:
        return []
    ex = exclude or set()
    pidx = catalog.perk_index()
    candidates = [
        pid
        for pid, pinfo in pidx.items()
        if pid not in owned and pid not in ex and (pinfo["unitId"] == "__all__" or pinfo["unitId"] in unlocked)
    ]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [pid for pid in candidates if pid not in prev_set]
    pool = list(fresh if len(fresh) >= min(limit, len(candidates)) else candidates)
    if focus_unit_id and focus_unit_id in unlocked:
        weights = [3 if pidx[pid]["unitId"] == focus_unit_id else 1 for pid in pool]
        out: list[str] = []
        while pool and len(out) < limit:
            tot = sum(weights)
            r = random.randrange(tot)
            acc = 0
            idx = 0
            for i, w in enumerate(weights):
                acc += w
                if r < acc:
                    idx = i
                    break
            out.append(pool.pop(idx))
            weights.pop(idx)
        return out
    return random.sample(pool, k=min(limit, len(pool)))


def _pick_regular_offers(owned: set[str], prev: list[str] | None = None, exclude: set[str] | None = None, limit: int = REGULAR_POOL_SIZE) -> list[str]:
    if limit <= 0:
        return []
    ex = exclude or set()
    candidates = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in owned and r["id"] not in ex]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [r for r in candidates if r["id"] not in prev_set]
    pool = fresh if len(fresh) >= min(limit, len(candidates)) else candidates

    picked: list[str] = []
    for cat in ("armory", "lab", "special", "unit_mod"):
        cat_items = [r["id"] for r in pool if r["category"] == cat and r["id"] not in picked]
        if cat_items and len(picked) < limit:
            picked.append(random.choice(cat_items))
    coal_items = [r["id"] for r in pool if r["category"] == "coalition" and r["id"] not in picked]
    if coal_items and random.random() < 0.35:
        if len(picked) < limit:
            picked.append(random.choice(coal_items))
        elif picked:
            picked[random.randrange(len(picked))] = random.choice(coal_items)
    rem = [r["id"] for r in pool if r["id"] not in picked]
    need = min(limit, len(pool)) - len(picked)
    if need > 0 and rem:
        picked.extend(random.sample(rem, k=min(need, len(rem))))
    random.shuffle(picked)
    return picked


def _roll_half_price_ids(unit_offers: list[str], perk_offers: list[str], reg_offers: list[str]) -> list[str]:
    all_offers = list(unit_offers) + list(perk_offers) + list(reg_offers)
    if not all_offers:
        return []
    cnt = random.randint(0, min(2, len(all_offers)))
    return random.sample(all_offers, k=cnt) if cnt > 0 else []


def _pick_relic_draft(owned_relics: set[str], count: int = 3) -> list[str]:
    candidates = [r["id"] for r in catalog.RELICS if r["id"] not in owned_relics]
    if not candidates:
        return []
    return random.sample(candidates, k=min(count, len(candidates)))


def _pick_drawback_offers(drawbacks_map: dict[str, int] | None = None, count: int = 3) -> list[str]:
    cur = drawbacks_map or {}
    unmaxed = [d["id"] for d in catalog.DRAWBACKS if int(cur.get(d["id"], 0)) < int(d["maxStacks"])]
    if len(unmaxed) >= count:
        return random.sample(unmaxed, k=count)
    rest = [d["id"] for d in catalog.DRAWBACKS if d["id"] not in unmaxed]
    pool = list(unmaxed) + random.sample(rest, k=min(count - len(unmaxed), len(rest)))
    random.shuffle(pool)
    return pool[:count]


def _new_draft_state(unlocked: set[str], owned_perks: set[str], owned_reg: set[str]) -> dict[str, Any]:
    u_off = _pick_unit_offers(unlocked)
    p_off = _pick_perk_offers(unlocked, owned_perks)
    r_off = _pick_regular_offers(owned_reg)
    return {
        "freeRerolls": 1,
        "rerollCost": UNIFIED_REROLL_BASE,
        "unitOffers": u_off,
        "unitBought": [],
        "perkOffers": p_off,
        "perkBought": [],
        "regularOffers": r_off,
        "regularBought": [],
        "halfPriceIds": _roll_half_price_ids(u_off, p_off, r_off),
        "lockedOffers": [],
    }


def _default_hero() -> dict[str, Any]:
    return {
        "archetype": "raynor_ultimate",
        "level": 1,
        "tiers": {"1": "", "2": "", "3": "", "4": "", "5": ""},
    }


def _normalize_hero(raw: Any) -> dict[str, Any]:
    base = _default_hero()
    if not isinstance(raw, dict):
        return base
    arch = str(raw.get("archetype") or "raynor_ultimate")
    if arch not in catalog.hero_archetype_index():
        arch = "raynor_ultimate"
    base["archetype"] = arch
    lv = max(1, min(int(catalog.HERO_CONFIG["maxLevel"]), int(raw.get("level", 1))))
    base["level"] = lv
    raw_tiers = raw.get("tiers", {})
    if isinstance(raw_tiers, dict):
        for t in ("1", "2", "3", "4", "5"):
            val = raw_tiers.get(t) or raw_tiers.get(int(t)) or ""
            base["tiers"][t] = str(val)
    return base


def _new_run_state(
    seed: int | None = None,
    unlocked: set[str] | None = None,
    owned_perks: set[str] | None = None,
    owned_reg: set[str] | None = None,
    ascension_level: int = 0,
) -> dict[str, Any]:
    s = int(seed) if seed is not None else random.randint(10000, 999999)
    ul = unlocked if unlocked is not None else set(_default_unlocked_units())
    op = owned_perks if owned_perks is not None else set()
    oreg = owned_reg if owned_reg is not None else set()
    asc_lv = max(0, min(10, int(ascension_level)))
    asc_info = catalog.ascension_tier_index().get(asc_lv, {"maxLives": 3})
    max_lives = int(asc_info.get("maxLives", 3))
    return {
        "seed": s,
        "ascensionLevel": asc_lv,
        "maxLives": max_lives,
        "lives": max_lives,
        "failed": False,
        "focusUnitId": "",
        "floorBuysMax": FLOOR_BUY_BASE,
        "floorBuysLeft": FLOOR_BUY_BASE,
        "defeatRewardClaimed": [],
        "nodes": catalog.generate_spire_route(s, ascension_level=asc_lv),
        "currentFloor": 1,
        "cleared": False,
        "clearRewarded": False,
        "failRewarded": False,
        "lastClearSummary": None,
        "doctrineId": "",
        "pendingDoctrinePick": True,
        "curses": [],
        "drawbacks": {},
        "hero": _default_hero(),
        "nextStartVetXP": 0,
        "nextForcedContract": "",
        "nextAllyBoost": 0,
        "relics": [],
        "pendingRelicDraft": [],
        "pendingRelicDrawbacks": [],
        "pendingCardDraft": [],
        "pendingCardDrawbacks": [],
        "draft": _new_draft_state(ul, op, oreg),
    }


def _default_profile(seed: int | None = None) -> dict[str, Any]:
    ul = _default_unlocked_units()
    return {
        "schemaVersion": 4,
        "credits": 420,
        "supplyCap": 100,
        "difficulty": 2,
        "gameSpeed": 4,
        "aiAllyMode": "light",
        "maxUnlockedAscension": 0,
        "unlockedUnits": ul,
        "ownedPerks": [],
        "equippedPerks": [],
        "ownedRegular": [],
        "equippedRegular": [],
        "forgedCards": [],
        "activeContracts": [],
        "completedMissions": [],
        "totalKills": 0,
        "totalVeterans": 0,
        "totalAces": 0,
        "history": [],
        "meta": _default_meta(),
        "run": _new_run_state(seed, set(ul), set(), set()),
        "updatedAt": int(time.time()),
    }


class ProfileStore:
    def __init__(self, package_root: Path) -> None:
        self.package_root = package_root
        self._lock = threading.RLock()
        self._path = datapath.save_dir(package_root) / "profile.json"
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if self._path.is_file():
            try:
                raw = json.loads(self._path.read_text(encoding="utf-8"))
                ver = int(raw.get("schemaVersion", 1))
                if ver < 4 or "run" not in raw or "freeRerolls" not in raw.get("run", {}).get("draft", {}):
                    base = _default_profile()
                    base["credits"] = max(420, int(raw.get("credits", 420)))
                    base["supplyCap"] = max(100, int(raw.get("supplyCap", 100)))
                    base["difficulty"] = int(raw.get("difficulty", 2))
                    base["gameSpeed"] = int(raw.get("gameSpeed", 4))
                    base["history"] = raw.get("history", [])
                    self._save_unlocked(base)
                    return base
                base = _default_profile()
                base.update(raw)
                if int(base.get("supplyCap", 100)) < 80:
                    base["supplyCap"] = 100
                    self._save_unlocked(base)
                base.setdefault("forgedCards", [])
                base.setdefault("maxUnlockedAscension", 0)
                if base.get("aiAllyMode") not in ("off", "light", "heavy"):
                    base["aiAllyMode"] = "light"
                meta = base.setdefault("meta", _default_meta())
                for mk, mv in _default_meta().items():
                    meta.setdefault(mk, mv)
                run = base.setdefault("run", {})
                run.setdefault("clearRewarded", False)
                run.setdefault("failRewarded", False)
                run.setdefault("lastClearSummary", None)
                run.setdefault("doctrineId", "")
                asc_lv = max(0, min(10, int(run.setdefault("ascensionLevel", 0))))
                asc_info = catalog.ascension_tier_index().get(asc_lv, {"maxLives": 3})
                run.setdefault("maxLives", int(asc_info.get("maxLives", 3)))
                run.setdefault("lives", int(run["maxLives"]))
                run.setdefault("failed", False)
                run.setdefault("focusUnitId", "")
                doc_buys = FLOOR_BUY_SMUGGLER if run.get("doctrineId") == "doc_smuggler" else FLOOR_BUY_BASE
                run.setdefault("floorBuysMax", doc_buys)
                run.setdefault("floorBuysLeft", int(run["floorBuysMax"]))
                run.setdefault("defeatRewardClaimed", [])
                if "pendingDoctrinePick" not in run:
                    run["pendingDoctrinePick"] = not bool(run.get("doctrineId")) and int(run.get("currentFloor", 1)) <= 1
                run.setdefault("curses", [])
                run.setdefault("drawbacks", {})
                run["hero"] = _normalize_hero(run.get("hero"))
                run.setdefault("pendingRelicDrawbacks", [])
                if run.get("pendingRelicDraft") and not run.get("pendingRelicDrawbacks"):
                    run["pendingRelicDrawbacks"] = _pick_drawback_offers(run.get("drawbacks", {}), 3)
                run.setdefault("pendingCardDraft", [])
                run.setdefault("pendingCardDrawbacks", [])
                draft = run.setdefault("draft", {})
                draft.setdefault("halfPriceIds", [])
                draft.setdefault("lockedOffers", [])
                return base
            except (OSError, ValueError):
                pass
        data = _default_profile()
        self._save_unlocked(data)
        return data

    def _save_unlocked(self, data: dict[str, Any]) -> None:
        data["updatedAt"] = int(time.time())
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._path)

    def _has_relic(self, relic_id: str) -> bool:
        return relic_id in self.data.get("run", {}).get("relics", [])

    def _has_curse(self, curse_id: str) -> bool:
        return curse_id in self.data.get("run", {}).get("curses", [])

    def _active_doctrine(self) -> dict[str, Any] | None:
        did = str(self.data.get("run", {}).get("doctrineId") or "")
        return catalog.doctrine_index().get(did) if did else None

    def _discount_mult(self) -> float:
        return 0.8 if self._has_relic("relic_discount") else 1.0

    def _drawback_stacks(self, drawback_id: str) -> int:
        info = catalog.drawback_index().get(drawback_id)
        if not info:
            return 0
        raw = int(self.data.get("run", {}).get("drawbacks", {}).get(drawback_id, 0))
        return max(0, min(int(info["maxStacks"]), raw))

    def _add_drawback_unlocked(self, drawback_id: str, amount: int = 1) -> tuple[dict[str, Any], int]:
        info = catalog.drawback_index().get(drawback_id)
        if not info:
            raise ValueError(f"未知负面代价: {drawback_id}")
        run = self.data["run"]
        drawbacks: dict[str, int] = run.setdefault("drawbacks", {})
        cur = max(0, int(drawbacks.get(drawback_id, 0)))
        nxt = min(int(info["maxStacks"]), cur + max(1, int(amount)))
        drawbacks[drawback_id] = nxt
        return info, nxt

    def _drawback_packs(self) -> tuple[int, int]:
        pack_a = 0
        pack_b = 0
        for d in catalog.DRAWBACKS:
            cnt = self._drawback_stacks(d["id"])
            if cnt <= 0:
                continue
            mult = 10 ** int(d["slot"])
            if d["pack"] == "A":
                pack_a += cnt * mult
            else:
                pack_b += cnt * mult
        return pack_a, pack_b

    def _price_mult(self) -> float:
        tax_mult = 1.0 + 0.08 * self._drawback_stacks("db_player_tax")
        asc_mult = 1.15 if int(self.data.get("run", {}).get("ascensionLevel", 0)) >= 6 else 1.0
        return self._discount_mult() * (1.2 if self._has_curse("curse_market_inflation") else 1.0) * tax_mult * asc_mult

    def _meta_level(self, upgrade_id: str) -> int:
        info = catalog.meta_upgrade_index().get(upgrade_id)
        if not info:
            return 0
        raw = int(self.data.get("meta", {}).get("upgrades", {}).get(upgrade_id, 0))
        return max(0, min(int(info["maxLevel"]), raw))

    def _meta_pack(self) -> int:
        m_lv = min(8, self._meta_level("meta_start_minerals"))
        x_lv = min(8, self._meta_level("meta_xp_rate"))
        h_lv = min(8, self._meta_level("meta_unit_hp"))
        d_lv = min(8, self._meta_level("meta_unit_dmg"))
        return m_lv + x_lv * 16 + h_lv * 256 + d_lv * 4096

    def effective_cost(self, base_cost: int, half_price: bool = False) -> int:
        if base_cost <= 0:
            return 0
        mult = (0.5 if half_price else 1.0) * self._price_mult()
        return max(10, int(round(base_cost * mult)))

    def effective_reroll_cost(self) -> int:
        doc = self._active_doctrine()
        half = bool(doc and doc.get("rerollHalf"))
        base = max(15, UNIFIED_REROLL_BASE - 5 * self._meta_level("meta_reroll_discount"))
        return self.effective_cost(base, half_price=half)

    def max_tech_slots(self) -> int:
        doc = self._active_doctrine()
        relic_cnt = len(self.data.get("run", {}).get("relics", []))
        extra = int(doc.get("extraTechSlots", 0)) if doc else 0
        return min(MAX_TECH_SLOTS, BASE_TECH_SLOTS + relic_cnt // 2 + extra + self._meta_level("meta_tech_slot"))

    def shop_forge_cost(self) -> int:
        base = max(50, SHOP_FORGE_COST - 10 * self._meta_level("meta_forge_chance"))
        return self.effective_cost(base)

    def used_tech_slots(self) -> int:
        pidx = catalog.perk_index()
        doc_cnt = sum(1 for pid in self.data.get("equippedPerks", []) if pidx.get(pid, {}).get("unitId") == "__all__")
        reg_cnt = len(self.data.get("equippedRegular", []))
        return doc_cnt + reg_cnt

    def unit_equipped_perk_count(self, unit_id: str) -> int:
        pidx = catalog.perk_index()
        return sum(1 for pid in self.data.get("equippedPerks", []) if pidx.get(pid, {}).get("unitId") == unit_id)

    def compute_synergies(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
        counts: dict[str, int] = {s["id"]: 0 for s in catalog.SYNERGIES}
        forged = set(self.data.get("forgedCards", []))
        pidx = catalog.perk_index()
        ridx = catalog.regular_index()
        relidx = catalog.relic_index()
        unlocked = set(self.data.get("unlockedUnits", []))

        for pid in self.data.get("equippedPerks", []):
            info = pidx.get(pid)
            if not info:
                continue
            if info["unitId"] != "__all__" and info["unitId"] not in unlocked:
                continue
            tags = info.get("tags", [])
            for tid in tags:
                if tid in counts:
                    counts[tid] += 1
            if pid in forged and tags and tags[0] in counts:
                counts[tags[0]] += 1

        for rid in self.data.get("equippedRegular", []):
            info = ridx.get(rid)
            if not info:
                continue
            tags = info.get("tags", [])
            for tid in tags:
                if tid in counts:
                    counts[tid] += 1
            if rid in forged and tags and tags[0] in counts:
                counts[tags[0]] += 1

        for rel_id in self.data.get("run", {}).get("relics", []):
            rel = relidx.get(rel_id)
            if not rel:
                continue
            for tid in rel.get("tags", []):
                if tid in counts:
                    counts[tid] += 1

        doc = self._active_doctrine()
        if doc:
            for tid in doc.get("bonusTags", []):
                if tid in counts:
                    counts[tid] += 1

        hero = self.data.get("run", {}).get("hero", {})
        hero_lv = int(hero.get("level", 1))
        sk_idx = catalog.hero_skill_index()
        for sid in hero.get("tiers", {}).values():
            sk = sk_idx.get(sid)
            if sk and hero_lv >= int(sk.get("unlockLevel", 1)):
                for tid in sk.get("tags", []):
                    if tid in counts:
                        counts[tid] += 1

        synergy_mask = 0
        summary: list[dict[str, Any]] = []
        for s in catalog.SYNERGIES:
            cnt = counts.get(s["id"], 0)
            active_tier = 0
            for idx_t, t in enumerate(s["tiers"], start=1):
                if cnt >= int(t["count"]):
                    active_tier = idx_t
                    synergy_mask |= 1 << int(t["bit"])
            summary.append({
                "id": s["id"],
                "name": s["name"],
                "icon": s["icon"],
                "color": s["color"],
                "count": cnt,
                "activeTier": active_tier,
                "tiers": s["tiers"],
            })

        hybrid_summary: list[dict[str, Any]] = []
        for h in catalog.HYBRID_SYNERGIES:
            active = all(counts.get(k, 0) >= int(v) for k, v in h["requires"].items())
            if active:
                synergy_mask |= 1 << int(h["bit"])
            hybrid_summary.append({
                "id": h["id"],
                "icon": h["icon"],
                "name": h["name"],
                "reqLabel": h["reqLabel"],
                "desc": h["desc"],
                "active": active,
            })
        return summary, hybrid_summary, synergy_mask

    def compute_squad_combos(self) -> tuple[list[dict[str, Any]], int]:
        unlocked = set(self.data.get("unlockedUnits", []))
        mask = 0
        summary: list[dict[str, Any]] = []
        for c in catalog.SQUAD_COMBOS:
            req = list(c["requiredUnits"])
            have = [u for u in req if u in unlocked]
            active = len(have) == len(req)
            if active:
                mask |= 1 << int(c["bit"])
            summary.append({
                "id": c["id"],
                "icon": c["icon"],
                "name": c["name"],
                "requiredUnits": req,
                "desc": c["desc"],
                "ownedCount": len(have),
                "totalCount": len(req),
                "active": active,
            })
        return summary, mask

    def compute_forged_spec(self) -> tuple[list[dict[str, Any]], int]:
        forged = set(self.data.get("forgedCards", []))
        pidx = catalog.perk_index()
        ridx = catalog.regular_index()
        t_counts: dict[str, int] = {t["id"]: 0 for t in catalog.FORGE_TRACKS}
        for pid in self.data.get("equippedPerks", []):
            if pid in forged and pid in pidx:
                tid = pidx[pid].get("forgeTrack", "forge_frenzy")
                if tid in t_counts:
                    t_counts[tid] = min(7, t_counts[tid] + 1)
        for rid in self.data.get("equippedRegular", []):
            if rid in forged and rid in ridx:
                tid = ridx[rid].get("forgeTrack", "forge_frenzy")
                if tid in t_counts:
                    t_counts[tid] = min(7, t_counts[tid] + 1)
        mask = 0
        summary: list[dict[str, Any]] = []
        for t in catalog.FORGE_TRACKS:
            cnt = int(t_counts.get(t["id"], 0))
            if cnt > 0:
                mask += cnt * (8 ** int(t["index"]))
            summary.append({
                "id": t["id"],
                "index": t["index"],
                "icon": t["icon"],
                "name": t["name"],
                "perStack": t["perStack"],
                "desc": t["desc"],
                "count": cnt,
            })
        return summary, mask

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            masks = self.compute_masks()
            synergies, hybrid_synergies, _ = self.compute_synergies()
            combos, _ = self.compute_squad_combos()
            forge_tracks, forged_spec_mask = self.compute_forged_spec()
            forged = set(self.data.get("forgedCards", []))
            forged_elite = sum(1 for pid in self.data.get("equippedPerks", []) if pid in forged)
            forged_reg = sum(1 for rid in self.data.get("equippedRegular", []) if rid in forged)
            return {
                **self.data,
                "masks": masks,
                "synergies": synergies,
                "hybridSynergies": hybrid_synergies,
                "squadCombos": combos,
                "forgeTracks": forge_tracks,
                "forgedSpecMask": forged_spec_mask,
                "maxTechSlots": self.max_tech_slots(),
                "usedTechSlots": self.used_tech_slots(),
                "unitPerkLimit": UNIT_PERK_EQUIP_LIMIT,
                "maxLockedOffers": MAX_LOCKED_OFFERS,
                "forgedEliteCount": forged_elite,
                "forgedRegCount": forged_reg,
                "shopForgeCost": self.shop_forge_cost(),
                "shopPurgeCost": self.effective_cost(SHOP_PURGE_COST),
                "shopReforgeCost": self.effective_cost(SHOP_REFORGE_COST),
                "shopRelieveCost": self.effective_cost(SHOP_RELIEVE_DRAWBACK_COST),
                "contractBonusPct": self.contract_bonus_pct(),
                "effectiveSupplyCap": self.effective_supply_cap(),
                "discountActive": self._has_relic("relic_discount"),
                "inflationActive": self._has_curse("curse_market_inflation"),
                "priceMult": round(self._price_mult(), 4),
                "drawbackTotalStacks": sum(int(v) for v in self.data.get("run", {}).get("drawbacks", {}).values()),
                "heroUpgradeCost": self.hero_upgrade_cost(),
                "effectiveRerollCost": self.effective_reroll_cost(),
            }

    def contract_bonus_pct(self, extra_contract: str = "", extra_mutators: list[str] | None = None) -> int:
        cidx = catalog.contract_index()
        midx = catalog.mutator_index()
        active = set(self.data.get("activeContracts", []))
        if extra_contract and extra_contract in cidx:
            active.add(extra_contract)
        forced = self.data.get("run", {}).get("nextForcedContract", "")
        if forced and forced in cidx:
            active.add(forced)
        total = sum(int(cidx[cid]["bonusPct"]) for cid in active if cid in cidx)
        for mut_id in extra_mutators or []:
            if mut_id in midx:
                total += int(midx[mut_id].get("bonusPct", 0))
        return total

    def effective_supply_cap(self, special_mech_code: int = 0) -> int:
        cap = int(self.data.get("supplyCap", 100))
        if "low_supply" in self.data.get("activeContracts", []):
            cap -= 20
        if self._has_relic("relic_mobilize"):
            cap += 15
        doc = self._active_doctrine()
        if doc:
            cap += int(doc.get("supplyMod", 0))
        if self._has_curse("curse_supply_jam"):
            cap -= 10
        if special_mech_code == 16:
            cap += 20
        return max(60, min(200, cap))

    def compute_masks(
        self,
        extra_contract: str = "",
        extra_mutators: list[str] | None = None,
        extra_mechanics: list[str] | None = None,
    ) -> dict[str, int]:
        uidx = catalog.unit_index()
        pidx = catalog.perk_index()
        ridx = catalog.regular_index()
        relidx = catalog.relic_index()
        mutidx = catalog.mutator_index()
        mcidx = catalog.mechanic_index()
        cidx = catalog.contract_index()

        unlock_mask = 0
        unlocked_set = set(self.data.get("unlockedUnits", []))
        for uid in unlocked_set:
            uinfo = uidx.get(uid)
            if uinfo:
                unlock_mask |= 1 << int(uinfo["unlockBit"])

        perk_a = 0
        perk_b = 0
        for pid in self.data.get("equippedPerks", []):
            info = pidx.get(pid)
            if not info:
                continue
            if info["unitId"] != "__all__" and info["unitId"] not in unlocked_set:
                continue
            bit = 1 << int(info["bit"])
            if info.get("maskGroup") == "B":
                perk_b |= bit
            else:
                perk_a |= bit

        reg_mask = 0
        for rid in self.data.get("equippedRegular", []):
            rinfo = ridx.get(rid)
            if rinfo:
                reg_mask |= 1 << int(rinfo["bit"])

        relic_mask = 0
        for rel_id in self.data.get("run", {}).get("relics", []):
            rel = relidx.get(rel_id)
            if rel:
                relic_mask |= 1 << int(rel["bit"])

        mut_mask = 0
        for mid in extra_mutators or []:
            minfo = mutidx.get(mid)
            if minfo:
                mut_mask |= 1 << int(minfo["bit"])

        mech_mask = 0
        for mcid in extra_mechanics or []:
            mc = mcidx.get(mcid)
            if mc:
                mech_mask |= 1 << int(mc["bit"])

        c_set = set(self.data.get("activeContracts", []))
        forced = self.data.get("run", {}).get("nextForcedContract", "")
        if forced:
            c_set.add(forced)
        if extra_contract:
            c_set.add(extra_contract)
        c_mask = 0
        for cid in c_set:
            cinfo = cidx.get(cid)
            if cinfo:
                c_mask |= 1 << int(cinfo["bit"])

        _, _, synergy_mask = self.compute_synergies()

        curse_idx = catalog.curse_index()
        curse_mask = 0
        for cuid in self.data.get("run", {}).get("curses", []):
            cu = curse_idx.get(cuid)
            if cu:
                curse_mask |= 1 << int(cu["bit"])

        doc = self._active_doctrine()
        doctrine_mask = (1 << int(doc["bit"])) if doc else 0

        forged = set(self.data.get("forgedCards", []))
        forged_elite = min(10, sum(1 for pid in self.data.get("equippedPerks", []) if pid in forged))
        forged_reg = min(10, sum(1 for rid in self.data.get("equippedRegular", []) if rid in forged))
        forged_pack = forged_elite * 100 + forged_reg
        db_pack_a, db_pack_b = self._drawback_packs()
        focus_uid = str(self.data.get("run", {}).get("focusUnitId") or "")
        focus_info = uidx.get(focus_uid)
        focus_mask = (1 << int(focus_info["unlockBit"])) if (focus_uid in unlocked_set and focus_info) else 0
        _, forged_spec_mask = self.compute_forged_spec()
        _, squad_combo_mask = self.compute_squad_combos()
        asc_lv = max(0, min(10, int(self.data.get("run", {}).get("ascensionLevel", 0))))
        ai_ally_mode = str(self.data.get("aiAllyMode") or "light")
        ai_ally_code = int(catalog.ai_ally_mode_index().get(ai_ally_mode, {"code": 1})["code"])

        return {
            "unitUnlock": unlock_mask,
            "perkA": perk_a,
            "perkB": perk_b,
            "regular": reg_mask,
            "relic": relic_mask,
            "mutator": mut_mask,
            "mech": mech_mask,
            "contract": c_mask,
            "synergy": synergy_mask,
            "curse": curse_mask,
            "doctrine": doctrine_mask,
            "forgedPack": forged_pack,
            "metaPack": self._meta_pack(),
            "drawbackPackA": db_pack_a,
            "drawbackPackB": db_pack_b,
            "heroPack": self._hero_pack(),
            "focusUnitMask": focus_mask,
            "forgedSpecMask": forged_spec_mask,
            "ascensionLevel": asc_lv,
            "squadComboMask": squad_combo_mask,
            "aiAllyMode": ai_ally_code,
        }

    # ------------------------------------------------------------------
    # 统一全池刷新、锁定保留与购买
    # ------------------------------------------------------------------
    def toggle_lock_offer(self, item_id: str, locked: bool) -> dict[str, Any]:
        with self._lock:
            draft = self.data["run"]["draft"]
            locked_list: list[str] = draft.setdefault("lockedOffers", [])
            unbought = (
                (set(draft.get("unitOffers", [])) - set(draft.get("unitBought", [])))
                | (set(draft.get("perkOffers", [])) - set(draft.get("perkBought", [])))
                | (set(draft.get("regularOffers", [])) - set(draft.get("regularBought", [])))
            )
            if locked:
                if item_id not in unbought:
                    raise ValueError("只能锁定当前补给池中尚未购买的条目")
                if item_id not in locked_list:
                    if len(locked_list) >= MAX_LOCKED_OFFERS:
                        raise ValueError(f"最多同时锁定 {MAX_LOCKED_OFFERS} 个补给槽位，请先解锁 1 项")
                    locked_list.append(item_id)
            else:
                if item_id in locked_list:
                    locked_list.remove(item_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def reroll_pool(self, pool: str = "all", use_paid: bool = False) -> dict[str, Any]:
        _ = pool
        with self._lock:
            draft = self.data["run"]["draft"]
            unlocked = set(self.data["unlockedUnits"])
            owned_perks = set(self.data["ownedPerks"])
            owned_reg = set(self.data["ownedRegular"])
            locked_set = set(draft.get("lockedOffers", []))

            keep_units = [x for x in draft.get("unitOffers", []) if x in locked_set and x not in unlocked][:UNIT_POOL_SIZE]
            keep_perks = [x for x in draft.get("perkOffers", []) if x in locked_set and x not in owned_perks][:PERK_POOL_SIZE]
            keep_regs = [x for x in draft.get("regularOffers", []) if x in locked_set and x not in owned_reg][:REGULAR_POOL_SIZE]

            add_units = _pick_unit_offers(unlocked, draft.get("unitOffers"), exclude=set(keep_units), limit=UNIT_POOL_SIZE - len(keep_units))
            add_perks = _pick_perk_offers(
                unlocked,
                owned_perks,
                draft.get("perkOffers"),
                exclude=set(keep_perks),
                limit=PERK_POOL_SIZE - len(keep_perks),
                focus_unit_id=str(self.data.get("run", {}).get("focusUnitId") or ""),
            )
            add_regs = _pick_regular_offers(owned_reg, draft.get("regularOffers"), exclude=set(keep_regs), limit=REGULAR_POOL_SIZE - len(keep_regs))

            new_units = keep_units + add_units
            new_perks = keep_perks + add_perks
            new_regs = keep_regs + add_regs
            if not new_units and not new_perks and not new_regs:
                raise ValueError("所有精锐兵种、天赋与常规科技均已全部解锁完毕！")

            cost = self.effective_reroll_cost()
            used_free = False
            if not use_paid and int(draft.get("freeRerolls", 0)) > 0:
                draft["freeRerolls"] = int(draft["freeRerolls"]) - 1
                used_free = True
            else:
                if int(self.data["credits"]) < cost:
                    raise ValueError(f"军费不足（刷新全池需要 {cost}，当前 {self.data['credits']}）")
                self.data["credits"] = int(self.data["credits"]) - cost

            kept_all = set(keep_units) | set(keep_perks) | set(keep_regs)
            kept_half = [x for x in draft.get("halfPriceIds", []) if x in kept_all]
            fresh_half = _roll_half_price_ids(add_units, add_perks, add_regs)
            merged_half: list[str] = list(kept_half)
            for hid in fresh_half:
                if hid not in merged_half and len(merged_half) < 2:
                    merged_half.append(hid)

            draft["unitOffers"] = new_units
            draft["unitBought"] = []
            draft["perkOffers"] = new_perks
            draft["perkBought"] = []
            draft["regularOffers"] = new_regs
            draft["regularBought"] = []
            draft["halfPriceIds"] = merged_half
            draft["lockedOffers"] = [x for x in draft.get("lockedOffers", []) if x in kept_all]

            self._save_unlocked(self.data)
            return {
                "usedFree": used_free,
                "cost": 0 if used_free else cost,
                "profile": self.snapshot(),
            }

    def _consume_floor_buy_unlocked(self) -> int:
        run = self.data["run"]
        left = int(run.get("floorBuysLeft", FLOOR_BUY_BASE))
        if left <= 0:
            raise ValueError("本层补给池购买次数已用尽（请推进到下一节点后补充配额，或前往黑市商店采购）")
        run["floorBuysLeft"] = left - 1
        return run["floorBuysLeft"]

    def set_focus_unit(self, unit_id: str) -> dict[str, Any]:
        with self._lock:
            uid = unit_id.strip()
            if uid:
                if uid not in catalog.unit_index():
                    raise ValueError(f"未知精锐兵种: {uid}")
                if uid not in self.data.get("unlockedUnits", []):
                    raise ValueError("只能将已解锁的精锐兵种设为定向专注目标")
            self.data["run"]["focusUnitId"] = uid
            self._save_unlocked(self.data)
            return self.snapshot()

    def unlock_unit(self, unit_id: str) -> dict[str, Any]:
        uidx = catalog.unit_index()
        info = uidx.get(unit_id)
        if not info:
            raise ValueError(f"未知精锐兵种: {unit_id}")
        with self._lock:
            draft = self.data["run"]["draft"]
            if unit_id not in draft.get("unitOffers", []):
                raise ValueError("该兵种不在当前精锐招募池中，请先刷新补给池！")
            unlocked: list[str] = self.data["unlockedUnits"]
            if unit_id in unlocked:
                raise ValueError("该精锐兵种已解锁")
            is_half = unit_id in draft.get("halfPriceIds", [])
            cost = self.effective_cost(int(info["unlockCost"]), half_price=is_half)
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（需要 {cost}，当前 {self.data['credits']}）")
            self._consume_floor_buy_unlocked()
            self.data["credits"] = int(self.data["credits"]) - cost
            unlocked.append(unit_id)
            draft.setdefault("unitBought", []).append(unit_id)
            if unit_id in draft.get("lockedOffers", []):
                draft["lockedOffers"].remove(unit_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def _can_equip_perk_unlocked(self, perk_info: dict[str, Any]) -> bool:
        uid = perk_info["unitId"]
        if uid == "__all__":
            return self.used_tech_slots() < self.max_tech_slots()
        return self.unit_equipped_perk_count(uid) < UNIT_PERK_EQUIP_LIMIT

    def _grant_card_unlocked(self, kind: str, target_id: str, forged: bool = False) -> tuple[str, bool]:
        """发放精锐、天赋或常规科技，并在槽位允许时自动装配；返回 (名称, 是否已自动装配)。"""
        if kind == "unit":
            info = catalog.unit_index().get(target_id)
            if not info:
                raise ValueError(f"未知精锐兵种: {target_id}")
            if target_id not in self.data["unlockedUnits"]:
                self.data["unlockedUnits"].append(target_id)
            return info["name"], True
        if kind == "perk":
            info = catalog.perk_index().get(target_id)
            if not info:
                raise ValueError(f"未知天赋词条: {target_id}")
            if target_id not in self.data["ownedPerks"]:
                self.data["ownedPerks"].append(target_id)
            auto_eq = False
            if target_id in self.data["equippedPerks"]:
                auto_eq = True
            elif self._can_equip_perk_unlocked(info):
                self.data["equippedPerks"].append(target_id)
                auto_eq = True
            if forged and target_id not in self.data.setdefault("forgedCards", []):
                self.data["forgedCards"].append(target_id)
            return info["name"], auto_eq
        if kind == "regular":
            info = catalog.regular_index().get(target_id)
            if not info:
                raise ValueError(f"未知常规军团科技: {target_id}")
            if target_id not in self.data["ownedRegular"]:
                self.data["ownedRegular"].append(target_id)
            auto_eq = False
            if target_id in self.data["equippedRegular"]:
                auto_eq = True
            elif self.used_tech_slots() < self.max_tech_slots():
                self.data["equippedRegular"].append(target_id)
                auto_eq = True
            if forged and target_id not in self.data.setdefault("forgedCards", []):
                self.data["forgedCards"].append(target_id)
            return info["name"], auto_eq
        raise ValueError(f"未知卡牌类型: {kind}")

    def buy_perk(self, perk_id: str) -> dict[str, Any]:
        pidx = catalog.perk_index()
        info = pidx.get(perk_id)
        if not info:
            raise ValueError(f"未知天赋词条: {perk_id}")
        with self._lock:
            draft = self.data["run"]["draft"]
            if perk_id not in draft.get("perkOffers", []):
                raise ValueError("该天赋不在当前精锐天赋池中，请先刷新补给池！")
            if info["unitId"] != "__all__" and info["unitId"] not in self.data["unlockedUnits"]:
                raise ValueError(f"请先解锁精锐兵种「{info['unitName']}」，再购买其专属天赋")
            owned: list[str] = self.data["ownedPerks"]
            if perk_id in owned:
                raise ValueError("该天赋已解锁")
            is_half = perk_id in draft.get("halfPriceIds", [])
            cost = self.effective_cost(int(info["cost"]), half_price=is_half)
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（需要 {cost}，当前 {self.data['credits']}）")
            self._consume_floor_buy_unlocked()
            self.data["credits"] = int(self.data["credits"]) - cost
            self._grant_card_unlocked("perk", perk_id)
            draft.setdefault("perkBought", []).append(perk_id)
            if perk_id in draft.get("lockedOffers", []):
                draft["lockedOffers"].remove(perk_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def toggle_perk(self, perk_id: str, enabled: bool) -> dict[str, Any]:
        pidx = catalog.perk_index()
        info = pidx.get(perk_id)
        with self._lock:
            if perk_id not in self.data["ownedPerks"]:
                raise ValueError("尚未解锁该天赋")
            equipped: list[str] = self.data["equippedPerks"]
            if enabled and perk_id not in equipped:
                if info and info["unitId"] != "__all__":
                    if self.unit_equipped_perk_count(info["unitId"]) >= UNIT_PERK_EQUIP_LIMIT:
                        raise ValueError(f"「{info['unitName']}」最多同时装配 {UNIT_PERK_EQUIP_LIMIT} 项专属天赋（3选2），请先卸下 1 项")
                elif self.used_tech_slots() >= self.max_tech_slots():
                    raise ValueError(f"战术核心槽位已满 ({self.used_tech_slots()}/{self.max_tech_slots()})，请先关闭 1 项战法或常规科技")
                equipped.append(perk_id)
            elif not enabled and perk_id in equipped:
                equipped.remove(perk_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def buy_regular(self, reg_id: str) -> dict[str, Any]:
        ridx = catalog.regular_index()
        info = ridx.get(reg_id)
        if not info:
            raise ValueError(f"未知常规军团科技: {reg_id}")
        with self._lock:
            draft = self.data["run"]["draft"]
            if reg_id not in draft.get("regularOffers", []):
                raise ValueError("该科技不在当前常规科技池中，请先刷新补给池！")
            owned: list[str] = self.data["ownedRegular"]
            if reg_id in owned:
                raise ValueError("该常规科技已研发")
            is_half = reg_id in draft.get("halfPriceIds", [])
            cost = self.effective_cost(int(info["cost"]), half_price=is_half)
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（需要 {cost}，当前 {self.data['credits']}）")
            self._consume_floor_buy_unlocked()
            self.data["credits"] = int(self.data["credits"]) - cost
            self._grant_card_unlocked("regular", reg_id)
            draft.setdefault("regularBought", []).append(reg_id)
            if reg_id in draft.get("lockedOffers", []):
                draft["lockedOffers"].remove(reg_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def toggle_regular(self, reg_id: str, enabled: bool) -> dict[str, Any]:
        with self._lock:
            if reg_id not in self.data["ownedRegular"]:
                raise ValueError("尚未解锁该常规科技")
            equipped: list[str] = self.data["equippedRegular"]
            if enabled and reg_id not in equipped:
                if self.used_tech_slots() >= self.max_tech_slots():
                    raise ValueError(f"战术核心槽位已满 ({self.used_tech_slots()}/{self.max_tech_slots()})，请先关闭 1 项战法或常规科技")
                equipped.append(reg_id)
            elif not enabled and reg_id in equipped:
                equipped.remove(reg_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    # ------------------------------------------------------------------
    # 遗物 3 选 1 与商店生成
    # ------------------------------------------------------------------
    def _open_relic_draft_unlocked(self) -> bool:
        run = self.data["run"]
        if run.get("pendingRelicDraft"):
            if not run.get("pendingRelicDrawbacks"):
                run["pendingRelicDrawbacks"] = _pick_drawback_offers(run.get("drawbacks", {}), 3)
            return True
        picks = _pick_relic_draft(set(run.get("relics", [])), 3)
        if not picks:
            return False
        run["pendingRelicDraft"] = picks
        run["pendingRelicDrawbacks"] = _pick_drawback_offers(run.get("drawbacks", {}), 3)
        return True

    def pick_relic(self, relic_id: str, drawback_id: str = "") -> dict[str, Any]:
        with self._lock:
            run = self.data["run"]
            pending: list[str] = run.get("pendingRelicDraft", [])
            pending_db: list[str] = run.get("pendingRelicDrawbacks", [])
            if not pending:
                raise ValueError("当前没有待挑选的遗物")
            if relic_id == "__skip__":
                run["pendingRelicDraft"] = []
                run["pendingRelicDrawbacks"] = []
                self.data["credits"] = int(self.data["credits"]) + RELIC_SKIP_CREDITS
                self._save_unlocked(self.data)
                return {"message": f"放弃遗物与负面代价，折算获得 +{RELIC_SKIP_CREDITS} 军费！", "profile": self.snapshot()}
            if relic_id not in pending:
                raise ValueError("无效的遗物选项")
            rel = catalog.relic_index().get(relic_id)
            if not rel:
                raise ValueError(f"未知遗物: {relic_id}")
            if pending_db and drawback_id not in pending_db:
                raise ValueError("必须同时选择 1 项负面代价，与正面遗物成对领取！")
            if relic_id not in run["relics"]:
                run["relics"].append(relic_id)
            db_note = ""
            if pending_db:
                db_info, db_lv = self._add_drawback_unlocked(drawback_id)
                db_note = f"（叠加负面：{db_info['icon']} {db_info['name']} Lv.{db_lv}）"
            run["pendingRelicDraft"] = []
            run["pendingRelicDrawbacks"] = []
            self._save_unlocked(self.data)
            return {"message": f"获得战区遗物：{rel['icon']} {rel['name']}{db_note}！", "profile": self.snapshot()}

    def _build_shop_stock_unlocked(self) -> list[dict[str, Any]]:
        stock: list[dict[str, Any]] = []
        unlocked = set(self.data["unlockedUnits"])
        owned_perks = set(self.data["ownedPerks"])
        owned_reg = set(self.data["ownedRegular"])
        owned_rel = set(self.data["run"].get("relics", []))

        rel_cands = [r for r in catalog.RELICS if r["id"] not in owned_rel]
        if rel_cands:
            r = random.choice(rel_cands)
            base_p = 200 if r["rarity"] == "common" else (250 if r["rarity"] == "rare" else 310)
            stock.append({
                "itemId": f"shop_relic_{r['id']}", "kind": "relic", "targetId": r["id"],
                "title": f"{r['icon']} 遗物：{r['name']}", "desc": r["desc"],
                "price": self.effective_cost(int(round(base_p * 0.85))), "sold": False,
            })

        unit_cands = [u for u in catalog.UNITS if u["id"] not in unlocked]
        if unit_cands:
            u = random.choice(unit_cands)
            stock.append({
                "itemId": f"shop_unit_{u['id']}", "kind": "unit", "targetId": u["id"],
                "title": f"特招：{u['name']}", "desc": f"{u['subtitle']}（75折直招）",
                "price": self.effective_cost(int(round(u["unlockCost"] * 0.75))), "sold": False,
            })

        pidx = catalog.perk_index()
        perk_cands = [
            p for pid, p in pidx.items()
            if pid not in owned_perks and (p["unitId"] == "__all__" or p["unitId"] in unlocked)
        ]
        if perk_cands:
            p = random.choice(perk_cands)
            stock.append({
                "itemId": f"shop_perk_{p['id']}", "kind": "perk", "targetId": p["id"],
                "title": f"天赋：{p['name']}", "desc": f"【{p['unitName']}】{p['desc']}",
                "price": self.effective_cost(int(round(p["cost"] * 0.75))), "sold": False,
            })

        reg_cands = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in owned_reg]
        if reg_cands:
            rg = random.choice(reg_cands)
            stock.append({
                "itemId": f"shop_reg_{rg['id']}", "kind": "regular", "targetId": rg["id"],
                "title": f"科技：{rg['name']}", "desc": rg["desc"],
                "price": self.effective_cost(int(round(rg["cost"] * 0.75))), "sold": False,
            })

        stock.append({
            "itemId": "shop_reroll_pack", "kind": "reroll_pack", "targetId": "reroll_pack",
            "title": "战区情报补给包", "desc": "立即获得 +2 次全池免费刷新。",
            "price": self.effective_cost(85), "sold": False,
        })
        return stock

    def buy_shop_item(self, node_id: str, item_id: str) -> dict[str, Any]:
        with self._lock:
            node = self._find_node_unlocked(node_id)
            if not node or node["type"] != "shop":
                raise ValueError("无效的商店节点")
            if node["status"] != "available":
                raise ValueError("当前未驻留该黑市商店")
            if "shopStock" not in node:
                node["shopStock"] = self._build_shop_stock_unlocked()
            item = next((x for x in node["shopStock"] if x["itemId"] == item_id), None)
            if not item:
                raise ValueError("商店中无此货物")
            if item["sold"]:
                raise ValueError("该货物已售罄")
            price = int(item["price"])
            if int(self.data["credits"]) < price:
                raise ValueError(f"军费不足（需要 {price}，当前 {self.data['credits']}）")

            kind = item["kind"]
            tid = item["targetId"]
            if kind == "relic":
                if tid in self.data["run"]["relics"]:
                    raise ValueError("已持有该遗物")
                self.data["credits"] -= price
                self.data["run"]["relics"].append(tid)
                msg = f"购入遗物「{item['title']}」！"
            elif kind == "unit":
                if tid in self.data["unlockedUnits"]:
                    raise ValueError("该兵种已解锁")
                self.data["credits"] -= price
                self.data["unlockedUnits"].append(tid)
                msg = f"商店特招成功：「{item['title']}」已加入精锐序列！"
            elif kind == "perk":
                if tid in self.data["ownedPerks"]:
                    raise ValueError("该天赋已拥有")
                self.data["credits"] -= price
                _, auto_eq = self._grant_card_unlocked("perk", tid)
                msg = f"购入并装配天赋：「{item['title']}」！" if auto_eq else f"购入天赋：「{item['title']}」（槽位已满，已收入后备军械库）！"
            elif kind == "regular":
                if tid in self.data["ownedRegular"]:
                    raise ValueError("该常规科技已研发")
                self.data["credits"] -= price
                _, auto_eq = self._grant_card_unlocked("regular", tid)
                msg = f"购入并启用常规科技：「{item['title']}」！" if auto_eq else f"购入常规科技：「{item['title']}」（槽位已满，已收入后备军械库）！"
            elif kind == "reroll_pack":
                self.data["credits"] -= price
                d = self.data["run"]["draft"]
                d["freeRerolls"] = int(d.get("freeRerolls", 0)) + 2
                msg = "补给包已送达：获得 +2 次全池免费刷新！"
            else:
                raise ValueError("未知商店货物类型")

            item["sold"] = True
            self._save_unlocked(self.data)
            return {"message": msg, "profile": self.snapshot()}

    # ------------------------------------------------------------------
    # 开局学派、战后三选一、卡牌锻造与诅咒净化
    # ------------------------------------------------------------------
    def _add_random_curse_unlocked(self) -> dict[str, Any] | None:
        run = self.data["run"]
        cur = set(run.get("curses", []))
        cands = [c for c in catalog.CURSES if c["id"] not in cur]
        if not cands:
            return None
        pick = random.choice(cands)
        run.setdefault("curses", []).append(pick["id"])
        return pick

    def _refresh_draft_offers_unlocked(self) -> None:
        draft = self.data["run"]["draft"]
        unlocked = set(self.data["unlockedUnits"])
        owned_perks = set(self.data["ownedPerks"])
        owned_reg = set(self.data["ownedRegular"])
        focus_uid = str(self.data.get("run", {}).get("focusUnitId") or "")
        new_units = _pick_unit_offers(unlocked)
        new_perks = _pick_perk_offers(unlocked, owned_perks, focus_unit_id=focus_uid)
        new_regs = _pick_regular_offers(owned_reg)
        draft["unitOffers"] = new_units
        draft["unitBought"] = []
        draft["perkOffers"] = new_perks
        draft["perkBought"] = []
        draft["regularOffers"] = new_regs
        draft["regularBought"] = []
        draft["halfPriceIds"] = _roll_half_price_ids(new_units, new_perks, new_regs)

    def _apply_doctrine_unlocked(self, doctrine_id: str) -> str:
        run = self.data["run"]
        if doctrine_id == "__standard__":
            run["doctrineId"] = ""
            run["pendingDoctrinePick"] = False
            return "已选择标准远征开局！"
        doc = catalog.doctrine_index().get(doctrine_id)
        if not doc:
            raise ValueError(f"未知远征学派: {doctrine_id}")

        self.data["credits"] = max(100, int(self.data["credits"]) + int(doc["startCredits"]) - 420)
        draft = run["draft"]
        draft["freeRerolls"] = max(0, int(draft.get("freeRerolls", 1)) + int(doc["startFreeRerolls"]) - 1)
        for uid in doc.get("startUnits", []):
            if uid not in self.data["unlockedUnits"]:
                self.data["unlockedUnits"].append(uid)
        for rid in doc.get("startRelics", []):
            if rid not in run["relics"]:
                run["relics"].append(rid)
        for pid in doc.get("startPerks", []):
            if pid not in self.data["ownedPerks"]:
                self._grant_card_unlocked("perk", pid)
        for cuid in doc.get("startCurses", []):
            if cuid not in run["curses"]:
                run["curses"].append(cuid)
        for dbid, stacks in doc.get("startDrawbacks", {}).items():
            self._add_drawback_unlocked(dbid, int(stacks))

        run["doctrineId"] = doctrine_id
        run["pendingDoctrinePick"] = False
        buys_max = FLOOR_BUY_SMUGGLER if doctrine_id == "doc_smuggler" else FLOOR_BUY_BASE
        run["floorBuysMax"] = buys_max
        run["floorBuysLeft"] = buys_max
        self._refresh_draft_offers_unlocked()
        return f"已选定远征学派：{doc['icon']} {doc['name']}（{doc['subtitle']}）！"

    def select_doctrine(self, doctrine_id: str) -> dict[str, Any]:
        with self._lock:
            run = self.data["run"]
            if not run.get("pendingDoctrinePick") and (int(run.get("currentFloor", 1)) > 1 or run.get("doctrineId")):
                raise ValueError("本轮远征已选定指挥官学派")
            msg = self._apply_doctrine_unlocked(doctrine_id)
            self._save_unlocked(self.data)
            return {"message": msg, "profile": self.snapshot()}

    def _open_card_draft_unlocked(
        self,
        elite: bool = False,
        floor: int = 1,
        preferred_tag: str = "",
        exclude_id: str = "",
        require_negative: bool = True,
    ) -> bool:
        run = self.data["run"]
        if run.get("pendingCardDraft"):
            if require_negative and not run.get("pendingCardDrawbacks"):
                run["pendingCardDrawbacks"] = _pick_drawback_offers(run.get("drawbacks", {}), 3)
            return True
        unlocked = set(self.data["unlockedUnits"])
        owned_p = set(self.data["ownedPerks"])
        owned_r = set(self.data["ownedRegular"])
        pidx = catalog.perk_index()

        perk_cands = [
            {"kind": "perk", "targetId": pid, "rarity": "rare" if p["unitId"] == "__all__" else "common", "tags": p.get("tags", [])}
            for pid, p in pidx.items()
            if pid not in owned_p and pid != exclude_id and (p["unitId"] == "__all__" or p["unitId"] in unlocked)
        ]
        reg_cands = [
            {"kind": "regular", "targetId": r["id"], "rarity": "rare" if r["category"] in ("special", "unit_mod") else "common", "tags": r.get("tags", [])}
            for r in catalog.REGULAR_UPGRADES
            if r["id"] not in owned_r and r["id"] != exclude_id
        ]
        unit_cands = [
            {"kind": "unit", "targetId": u["id"], "rarity": "epic", "tags": []}
            for u in catalog.UNITS
            if u["id"] not in unlocked
        ]

        picks: list[dict[str, Any]] = []
        combined = perk_cands + reg_cands
        if preferred_tag:
            pref_cands = [c for c in combined if preferred_tag in c.get("tags", [])]
            if pref_cands:
                random.shuffle(pref_cands)
                picks.extend(pref_cands[:2])

        if not preferred_tag and unit_cands and random.random() < (0.35 if elite else 0.22):
            picks.append(random.choice(unit_cands))
        if len(picks) < 3 and perk_cands and not any(x["kind"] == "perk" for x in picks):
            picks.append(random.choice(perk_cands))
        if len(picks) < 3 and reg_cands and not any(x["kind"] == "regular" for x in picks):
            picks.append(random.choice(reg_cands))

        chosen_ids = {(x["kind"], x["targetId"]) for x in picks}
        rem = [c for c in combined if (c["kind"], c["targetId"]) not in chosen_ids]
        while len(picks) < 3 and rem:
            c = random.choice(rem)
            rem = [x for x in rem if (x["kind"], x["targetId"]) != (c["kind"], c["targetId"])]
            picks.append(c)

        if not picks:
            return False

        base_chance = 0.25 if (elite or floor >= 5) else 0.0
        forge_chance = min(0.75, base_chance + 0.05 * self._meta_level("meta_forge_chance"))
        for item in picks:
            item.pop("tags", None)
            item["forged"] = bool(item["kind"] != "unit" and forge_chance > 0 and random.random() < forge_chance)
        run["pendingCardDraft"] = picks
        run["pendingCardDrawbacks"] = _pick_drawback_offers(run.get("drawbacks", {}), 3) if require_negative else []
        return True

    def pick_card_reward(self, target_id: str, drawback_id: str = "") -> dict[str, Any]:
        with self._lock:
            run = self.data["run"]
            pending: list[dict[str, Any]] = run.get("pendingCardDraft", [])
            pending_db: list[str] = run.get("pendingCardDrawbacks", [])
            if not pending:
                raise ValueError("当前没有待挑选的战后战利品卡牌")
            if target_id == "__skip__":
                run["pendingCardDraft"] = []
                run["pendingCardDrawbacks"] = []
                self.data["credits"] = int(self.data["credits"]) + CARD_REWARD_SKIP_CREDITS
                self._save_unlocked(self.data)
                return {"message": f"放弃战利品与负面代价，折算获得 +{CARD_REWARD_SKIP_CREDITS} 军费！", "profile": self.snapshot()}
            item = next((x for x in pending if x.get("targetId") == target_id), None)
            if not item:
                raise ValueError("无效的战利品选项")
            if pending_db and drawback_id not in pending_db:
                raise ValueError("必须同时选择 1 项负面代价，与正面奖励成对领取！")
            is_forged = bool(item.get("forged"))
            name, auto_eq = self._grant_card_unlocked(item["kind"], target_id, forged=is_forged)
            db_note = ""
            if pending_db:
                db_info, db_lv = self._add_drawback_unlocked(drawback_id)
                db_note = f"；同时承受「{db_info['icon']} {db_info['name']} Lv.{db_lv}」"
            run["pendingCardDraft"] = []
            run["pendingCardDrawbacks"] = []
            self._save_unlocked(self.data)
            suffix = "+" if is_forged else ""
            eq_note = "并已装配生效" if auto_eq else "（槽位已满，已存入后备军械库）"
            return {"message": f"战后获选：{name}{suffix} {eq_note}{db_note}！", "profile": self.snapshot()}

    def _forge_eligible_ids_unlocked(self) -> list[str]:
        forged = set(self.data.get("forgedCards", []))
        return [cid for cid in list(self.data.get("ownedPerks", [])) + list(self.data.get("ownedRegular", [])) if cid not in forged]

    def _forge_card_unlocked(self, card_id: str) -> str:
        owned_all = set(self.data.get("ownedPerks", [])) | set(self.data.get("ownedRegular", []))
        if card_id not in owned_all:
            raise ValueError("只能锻造已拥有的天赋或常规科技卡牌")
        forged: list[str] = self.data.setdefault("forgedCards", [])
        if card_id in forged:
            raise ValueError("该卡牌已经锻造为 + 精炼版")
        forged.append(card_id)
        info = catalog.perk_index().get(card_id) or catalog.regular_index().get(card_id)
        return info["name"] if info else card_id

    def forge_card(self, card_id: str, source: str = "shop", node_id: str = "") -> dict[str, Any]:
        with self._lock:
            if source != "shop":
                raise ValueError("非商店锻造请通过节点结算接口触发")
            node = self._find_node_unlocked(node_id)
            if not node or node["type"] != "shop":
                raise ValueError("无效的商店节点")
            if node["status"] != "available":
                raise ValueError("当前未驻留该黑市商店")
            if node.get("shopForgedUsed"):
                raise ValueError("该商店本轮锻造次数已用完")
            price = self.shop_forge_cost()
            if int(self.data["credits"]) < price:
                raise ValueError(f"军费不足（锻造需要 {price}，当前 {self.data['credits']}）")
            name = self._forge_card_unlocked(card_id)
            self.data["credits"] = int(self.data["credits"]) - price
            node["shopForgedUsed"] = True
            self._save_unlocked(self.data)
            return {"message": f"黑市精工锻造成功：「{name}+」已升级（主羁绊计数翻倍 + 局内全轨强化）！", "profile": self.snapshot()}

    def _reforge_card_unlocked(self, card_id: str) -> tuple[str, bool, str]:
        owned_p: list[str] = self.data.get("ownedPerks", [])
        owned_r: list[str] = self.data.get("ownedRegular", [])
        if card_id in owned_p:
            info = catalog.perk_index().get(card_id)
            name = info["name"] if info else card_id
            owned_p.remove(card_id)
            if card_id in self.data.get("equippedPerks", []):
                self.data["equippedPerks"].remove(card_id)
        elif card_id in owned_r:
            info = catalog.regular_index().get(card_id)
            name = info["name"] if info else card_id
            owned_r.remove(card_id)
            if card_id in self.data.get("equippedRegular", []):
                self.data["equippedRegular"].remove(card_id)
        else:
            raise ValueError("只能重构已拥有的天赋或常规科技卡牌")

        if card_id in self.data.get("forgedCards", []):
            self.data["forgedCards"].remove(card_id)

        self.data["credits"] = int(self.data["credits"]) + REFORGE_REFUND_CREDITS
        syns, _, _ = self.compute_synergies()
        top_syn = max(syns, key=lambda s: int(s.get("count", 0))) if syns else None
        pref_tag = top_syn["id"] if (top_syn and int(top_syn.get("count", 0)) > 0) else ""
        pref_name = top_syn["name"] if pref_tag else "综合"
        opened = self._open_card_draft_unlocked(
            elite=False,
            floor=int(self.data.get("run", {}).get("currentFloor", 1)),
            preferred_tag=pref_tag,
            exclude_id=card_id,
            require_negative=False,
        )
        if not opened:
            self.data["credits"] = int(self.data["credits"]) + 80
        return name, opened, pref_name

    def reforge_card(self, card_id: str, source: str = "shop", node_id: str = "") -> dict[str, Any]:
        with self._lock:
            if source != "shop":
                raise ValueError("非商店重构请通过节点结算接口触发")
            node = self._find_node_unlocked(node_id)
            if not node or node["type"] != "shop":
                raise ValueError("无效的商店节点")
            if node["status"] != "available":
                raise ValueError("当前未驻留该黑市商店")
            if node.get("shopReforgedUsed"):
                raise ValueError("该商店本轮战术重构次数已用完")
            price = self.effective_cost(SHOP_REFORGE_COST)
            if int(self.data["credits"]) < price:
                raise ValueError(f"军费不足（战术重构需要 {price}，当前 {self.data['credits']}）")
            name, opened, pref_name = self._reforge_card_unlocked(card_id)
            self.data["credits"] = int(self.data["credits"]) - price
            node["shopReforgedUsed"] = True
            self._save_unlocked(self.data)
            tail = f"并开启「{pref_name}」定向 3 选 1！" if opened else "卡池已全满，额外返还 +80 军费！"
            return {"message": f"黑市战术重构完成：拆解「{name}」返还 +{REFORGE_REFUND_CREDITS} 军费，{tail}", "profile": self.snapshot()}

    # ------------------------------------------------------------------
    # 远征英雄等级成长与 5 阶 3 选 1 技能树（凯瑞甘式局外养成）
    # ------------------------------------------------------------------
    def _hero_state_unlocked(self) -> dict[str, Any]:
        run = self.data.setdefault("run", {})
        hero = _normalize_hero(run.get("hero"))
        run["hero"] = hero
        return hero

    def hero_upgrade_cost(self) -> int:
        hero = self._hero_state_unlocked()
        lv = int(hero["level"])
        max_lv = int(catalog.HERO_CONFIG["maxLevel"])
        if lv >= max_lv:
            return 0
        costs = catalog.HERO_CONFIG["levelCosts"]
        base = int(costs[lv - 1])
        if self._has_relic("relic_hero_crown"):
            base = int(round(base * 0.7))
        return self.effective_cost(base)

    def _apply_hero_level_up_unlocked(self) -> tuple[int, list[str]]:
        hero = self._hero_state_unlocked()
        max_lv = int(catalog.HERO_CONFIG["maxLevel"])
        cur_lv = int(hero["level"])
        if cur_lv >= max_lv:
            raise ValueError(f"远征英雄已达最高等级 Lv.{max_lv}")
        new_lv = cur_lv + 1
        hero["level"] = new_lv
        newly_unlocked: list[str] = []
        for tcfg in catalog.HERO_CONFIG["tiers"]:
            t_key = str(tcfg["tier"])
            if new_lv >= int(tcfg["unlockLevel"]) and not hero["tiers"].get(t_key):
                first_sk = tcfg["skills"][0]
                hero["tiers"][t_key] = first_sk["id"]
                newly_unlocked.append(f"T{t_key}·{first_sk['name']}")
        return new_lv, newly_unlocked

    def upgrade_hero(self) -> dict[str, Any]:
        with self._lock:
            hero = self._hero_state_unlocked()
            max_lv = int(catalog.HERO_CONFIG["maxLevel"])
            if int(hero["level"]) >= max_lv:
                raise ValueError(f"远征英雄已达满级 Lv.{max_lv}")
            cost = self.hero_upgrade_cost()
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（英雄升至 Lv.{int(hero['level']) + 1} 需要 {cost}，当前 {self.data['credits']}）")
            self.data["credits"] = int(self.data["credits"]) - cost
            new_lv, unlocked_sk = self._apply_hero_level_up_unlocked()
            self._save_unlocked(self.data)
            tail = f"（自动解锁并装备：{'、'.join(unlocked_sk)}，可在英雄页自由切换）" if unlocked_sk else ""
            return {
                "message": f"克哈远征指挥官晋升至 Lv.{new_lv}（花费 {cost} 军费）{tail}！",
                "profile": self.snapshot(),
            }

    def select_hero_skill(self, tier: int, skill_id: str) -> dict[str, Any]:
        with self._lock:
            hero = self._hero_state_unlocked()
            t_num = int(tier)
            t_cfg = next((t for t in catalog.HERO_CONFIG["tiers"] if int(t["tier"]) == t_num), None)
            if not t_cfg:
                raise ValueError(f"无效的英雄技能阶位: {tier}")
            if int(hero["level"]) < int(t_cfg["unlockLevel"]):
                raise ValueError(f"该阶技能需英雄达到 Lv.{t_cfg['unlockLevel']} 方可解锁（当前 Lv.{hero['level']}）")
            sk = next((s for s in t_cfg["skills"] if s["id"] == skill_id), None)
            if not sk:
                raise ValueError(f"技能 {skill_id} 不属于第 {t_num} 阶")
            hero["tiers"][str(t_num)] = skill_id
            self._save_unlocked(self.data)
            return {
                "message": f"英雄第 {t_num} 阶技能切换为：{sk['icon']} {sk['name']}！",
                "profile": self.snapshot(),
            }

    def select_hero_archetype(self, archetype_id: str) -> dict[str, Any]:
        arch = catalog.hero_archetype_index().get(archetype_id)
        if not arch:
            raise ValueError(f"未知远征英雄形态: {archetype_id}")
        with self._lock:
            hero = self._hero_state_unlocked()
            hero["archetype"] = archetype_id
            self._save_unlocked(self.data)
            return {
                "message": f"出战英雄已切换为：{arch['icon']} {arch['name']}！",
                "profile": self.snapshot(),
            }

    def _hero_pack(self) -> int:
        hero = _normalize_hero(self.data.get("run", {}).get("hero"))
        arch = catalog.hero_archetype_index().get(hero["archetype"])
        arch_code = int(arch["code"]) if arch else 0
        lv = int(hero["level"])
        pack = arch_code * 10000000 + lv * 100000
        for t_cfg in catalog.HERO_CONFIG["tiers"]:
            t_num = int(t_cfg["tier"])
            if lv < int(t_cfg["unlockLevel"]):
                continue
            sk_id = hero["tiers"].get(str(t_num), "")
            sk = next((s for s in t_cfg["skills"] if s["id"] == sk_id), None)
            if sk is None:
                sk = t_cfg["skills"][0]
            pack += int(sk["slot"]) * (10 ** (t_num - 1))
        return pack

    # ------------------------------------------------------------------
    # 局外永久传承（远征殿堂）
    # ------------------------------------------------------------------
    def buy_meta_upgrade(self, upgrade_id: str) -> dict[str, Any]:
        info = catalog.meta_upgrade_index().get(upgrade_id)
        if not info:
            raise ValueError(f"未知远征殿堂传承项目: {upgrade_id}")
        with self._lock:
            meta = self.data.setdefault("meta", _default_meta())
            upgrades: dict[str, int] = meta.setdefault("upgrades", {})
            cur_lv = max(0, int(upgrades.get(upgrade_id, 0)))
            max_lv = int(info["maxLevel"])
            if cur_lv >= max_lv:
                raise ValueError(f"「{info['name']}」已达满级 ({max_lv}/{max_lv})")
            cost = catalog.meta_upgrade_cost(info, cur_lv)
            medals = int(meta.get("medals", 0))
            if medals < cost:
                raise ValueError(f"远征勋章不足（升级需要 {cost}，当前 {medals}）")
            meta["medals"] = medals - cost
            upgrades[upgrade_id] = cur_lv + 1
            self._save_unlocked(self.data)
            return {"message": f"远征殿堂强化成功：{info['icon']} {info['name']} 升至 Lv.{cur_lv + 1}！", "profile": self.snapshot()}

    def grant_test_medals(self, amount: int) -> dict[str, Any]:
        with self._lock:
            meta = self.data.setdefault("meta", _default_meta())
            meta["medals"] = max(0, int(meta.get("medals", 0)) + int(amount))
            self._save_unlocked(self.data)
            return self.snapshot()

    def _purge_curse_unlocked(self, curse_id: str) -> str:
        curses: list[str] = self.data.get("run", {}).get("curses", [])
        if curse_id not in curses:
            raise ValueError("当前未携带该诅咒")
        curses.remove(curse_id)
        cinfo = catalog.curse_index().get(curse_id)
        return cinfo["name"] if cinfo else curse_id

    def purge_curse(self, curse_id: str, source: str = "shop", node_id: str = "") -> dict[str, Any]:
        with self._lock:
            if source != "shop":
                raise ValueError("非商店净化请通过节点结算接口触发")
            node = self._find_node_unlocked(node_id)
            if not node or node["type"] != "shop":
                raise ValueError("无效的商店节点")
            if node["status"] != "available":
                raise ValueError("当前未驻留该黑市商店")
            if node.get("shopPurgedUsed"):
                raise ValueError("该商店本轮净化名额已用完")
            price = self.effective_cost(SHOP_PURGE_COST)
            if int(self.data["credits"]) < price:
                raise ValueError(f"军费不足（净化需要 {price}，当前 {self.data['credits']}）")
            name = self._purge_curse_unlocked(curse_id)
            self.data["credits"] = int(self.data["credits"]) - price
            node["shopPurgedUsed"] = True
            self._save_unlocked(self.data)
            return {"message": f"黑市清除渠道生效：已净化诅咒「{name}」！", "profile": self.snapshot()}

    # ------------------------------------------------------------------
    # 设置、路线推进与非战斗节点
    # ------------------------------------------------------------------
    def relieve_drawback(self, drawback_id: str, source: str = "shop", node_id: str = "") -> dict[str, Any]:
        with self._lock:
            run = self.data["run"]
            dbs: dict[str, int] = run.setdefault("drawbacks", {})
            if int(dbs.get(drawback_id, 0)) <= 0:
                raise ValueError("当前未携带该项负面负担")
            info = catalog.drawback_index().get(drawback_id)
            if source == "shop":
                node = self._find_node_unlocked(node_id)
                if not node or node["type"] != "shop" or node["status"] != "available":
                    raise ValueError("无效的商店节点")
                if node.get("shopDrawbackRelieved"):
                    raise ValueError("每座黑市商店仅支持卸除 1 层负面负担")
                cost = self.effective_cost(SHOP_RELIEVE_DRAWBACK_COST)
                if int(self.data["credits"]) < cost:
                    raise ValueError(f"军费不足 {cost}")
                self.data["credits"] = int(self.data["credits"]) - cost
                node["shopDrawbackRelieved"] = True
            new_val = int(dbs[drawback_id]) - 1
            if new_val <= 0:
                del dbs[drawback_id]
            else:
                dbs[drawback_id] = new_val
            d_name = info["name"] if info else drawback_id
            self._save_unlocked(self.data)
            return {"message": f"黑市整肃成功：已卸除 1 层负面负担「{d_name}」！", "profile": self.snapshot()}

    def update_settings(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            if "supplyCap" in payload:
                cap = int(payload["supplyCap"])
                if cap not in (80, 100, 120, 150, 200):
                    raise ValueError("人口上限仅支持 80 / 100 / 120 / 150 / 200")
                self.data["supplyCap"] = cap
            if "difficulty" in payload:
                diff = int(payload["difficulty"])
                if diff not in (1, 2, 3, 4):
                    raise ValueError("难度必须在 1~4 之间")
                self.data["difficulty"] = diff
            if "gameSpeed" in payload:
                spd = int(payload["gameSpeed"])
                if spd not in (0, 3, 4, 5):
                    raise ValueError("无效的游戏速度")
                self.data["gameSpeed"] = spd
            if "aiAllyMode" in payload:
                mode_id = str(payload["aiAllyMode"]).strip()
                if mode_id not in catalog.ai_ally_mode_index():
                    raise ValueError("AI 驻防队友模式仅支持 off / light / heavy")
                self.data["aiAllyMode"] = mode_id
            if "activeContracts" in payload:
                cidx = catalog.contract_index()
                raw_list = payload["activeContracts"]
                if not isinstance(raw_list, list):
                    raise ValueError("契约列表格式错误")
                self.data["activeContracts"] = [c for c in raw_list if c in cidx]
            self._save_unlocked(self.data)
            return self.snapshot()

    def _find_node_unlocked(self, node_id: str) -> dict[str, Any] | None:
        for n in self.data.get("run", {}).get("nodes", []):
            if n["id"] == node_id:
                return n
        return None

    def _grant_step_rerolls_unlocked(self, amount: int | None = None) -> int:
        step = amount if amount is not None else (2 if self._has_relic("relic_intel_net") else 1)
        d = self.data["run"]["draft"]
        d["freeRerolls"] = int(d.get("freeRerolls", 0)) + step
        return step

    def _advance_route_unlocked(self, node_id: str) -> None:
        run = self.data["run"]
        nodes = run["nodes"]
        target = self._find_node_unlocked(node_id)
        if not target:
            return
        floor = int(target["floor"])
        target["status"] = "completed"
        for n in nodes:
            if int(n["floor"]) == floor and n["id"] != node_id and n["status"] == "available":
                n["status"] = "skipped"
        next_ids = set(target.get("next", []))
        if not next_ids:
            run["cleared"] = True
            return
        for n in nodes:
            if n["id"] in next_ids and n["status"] == "locked":
                n["status"] = "available"
                if n["type"] == "shop" and "shopStock" not in n:
                    n["shopStock"] = self._build_shop_stock_unlocked()
        run["currentFloor"] = floor + 1
        run["floorBuysLeft"] = int(run.get("floorBuysMax", FLOOR_BUY_BASE))
        self._grant_step_rerolls_unlocked()

    def resolve_non_combat_node(self, node_id: str, choice_id: str = "", target_id: str = "") -> dict[str, Any]:
        with self._lock:
            node = self._find_node_unlocked(node_id)
            if not node:
                raise ValueError(f"未知星图节点: {node_id}")
            if node["status"] != "available":
                raise ValueError("该节点当前不可进入")
            ntype = node["type"]
            msg = ""

            if ntype == "chest":
                reward = int(node.get("rewardCredits", 160))
                self.data["credits"] = int(self.data["credits"]) + reward
                opened = self._open_relic_draft_unlocked()
                msg = f"开启「{node['title']}」，获得 +{reward} 军费" + ("，并触发遗物 3 选 1！" if opened else "！")

            elif ntype == "shop":
                msg = f"已离开「{node['title']}」，继续向下一层推进。"

            elif ntype == "camp":
                if choice_id == "train_vet":
                    self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 800)
                    msg = "营地实弹演练完成：下一关所有精锐出厂直接为 ★老兵 (800 XP)！"
                elif choice_id == "train_elite":
                    cost = self.effective_cost(120)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 2000)
                    msg = "皇家王牌特训完成：下一关所有精锐出厂直接为 ★★精英 (2000 XP)！"
                elif choice_id == "resupply":
                    self.data["credits"] += 140
                    self._grant_step_rerolls_unlocked(1)
                    msg = "后勤休整完成：获得 +140 军费与 +1 次全池免费刷新！"
                elif choice_id == "repair_morale":
                    run = self.data["run"]
                    cur_lives = int(run.get("lives", 3))
                    max_lives = int(run.get("maxLives", 3))
                    if cur_lives >= max_lives:
                        raise ValueError("当前远征续航生命已满，请选择其他整备项")
                    run["lives"] = cur_lives + 1
                    msg = f"战损整备完成：远征续航生命恢复至 {run['lives']}/{max_lives} ❤！"
                elif choice_id == "relieve_drawback":
                    dbs: dict[str, int] = self.data["run"].get("drawbacks", {})
                    if not dbs:
                        raise ValueError("当前未携带任何负面负担，请选择其他整备项")
                    chosen_db = target_id if (target_id and int(dbs.get(target_id, 0)) > 0) else next(iter(dbs.keys()))
                    info = catalog.drawback_index().get(chosen_db)
                    new_lv = int(dbs[chosen_db]) - 1
                    if new_lv <= 0:
                        del dbs[chosen_db]
                    else:
                        dbs[chosen_db] = new_lv
                    d_name = info["name"] if info else chosen_db
                    msg = f"战地整肃卸压完成：已卸除 1 层负面负担「{d_name}」！"
                elif choice_id == "coalition_pact":
                    self.data["run"]["nextAllyBoost"] = max(int(self.data["run"].get("nextAllyBoost", 0)), 1)
                    msg = "联军战前简报签署完成：下一关全部 AI 友军伤害/生命 +35% 且每秒回血（孤军关改为开局空投补给）！"
                elif choice_id == "forge_card":
                    cands = self._forge_eligible_ids_unlocked()
                    if not cands:
                        raise ValueError("当前没有可锻造的已拥有天赋或常规科技，请先获取卡牌或选择其他整备项")
                    chosen = target_id if target_id else cands[0]
                    cname = self._forge_card_unlocked(chosen)
                    msg = f"营地精工锻造完成：「{cname}+」已升级（主羁绊计数翻倍 + 局内全轨强化）！"
                elif choice_id == "reforge_card":
                    cands = list(self.data.get("ownedPerks", [])) + list(self.data.get("ownedRegular", []))
                    if not cands:
                        raise ValueError("当前没有可拆解重构的已拥有天赋或常规科技，请选择其他整备方案")
                    chosen = target_id if target_id else cands[0]
                    cname, opened, pref_name = self._reforge_card_unlocked(chosen)
                    tail = f"并开启「{pref_name}」定向 3 选 1！" if opened else "卡池已全满，额外返还 +80 军费！"
                    msg = f"战术重构完成：拆解「{cname}」回收 +{REFORGE_REFUND_CREDITS} 军费，{tail}"
                elif choice_id == "purge_curse":
                    curses = self.data.get("run", {}).get("curses", [])
                    if not curses:
                        raise ValueError("当前未携带任何持续诅咒，请选择其他整备方案")
                    chosen_c = target_id if target_id else curses[0]
                    c_name = self._purge_curse_unlocked(chosen_c)
                    self.data["credits"] += 60
                    msg = f"战地纪律整肃完成：已净化诅咒「{c_name}」并提振军心获 +60 军费！"
                elif choice_id == "hero_training":
                    hero = self._hero_state_unlocked()
                    if int(hero["level"]) < int(catalog.HERO_CONFIG["maxLevel"]):
                        new_lv, unlocked_sk = self._apply_hero_level_up_unlocked()
                        tail = f"并解锁「{'、'.join(unlocked_sk)}」" if unlocked_sk else ""
                        msg = f"指挥官极限特训完成：远征英雄免费升至 Lv.{new_lv}{tail}！"
                    else:
                        self.data["credits"] += 180
                        self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 2000)
                        msg = "指挥官已达满级 Lv.10，特训转化为 +180 军费与下关 ★★精英出厂经验！"
                else:
                    raise ValueError(f"无效的营地抉择: {choice_id}")

            elif ntype == "event":
                ev = catalog.TACTICAL_EVENTS.get(node.get("eventId", ""))
                if not ev:
                    raise ValueError("事件数据缺失")
                if choice_id == "vet_boost":
                    cost = self.effective_cost(90)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 800)
                    msg = "教官特训完成：下一关精锐出厂即为 ★老兵 (800 XP)！"
                elif choice_id == "take_funds":
                    self.data["credits"] += 130
                    self._grant_step_rerolls_unlocked(1)
                    msg = "变卖冗余弹药：获得 +130 军费与 +1 次全池免费刷新！"
                elif choice_id == "free_unit":
                    locked = [u for u in catalog.UNITS if u["id"] not in self.data["unlockedUnits"]]
                    if locked:
                        pick = random.choice(locked)
                        self.data["unlockedUnits"].append(pick["id"])
                        msg = f"黑市蓝图解锁：免费获得皇家精锐「{pick['name']}」！"
                    else:
                        self.data["credits"] += 240
                        msg = "精锐兵种已全解锁，折算获得 +240 军费！"
                elif choice_id == "black_relic":
                    cost = self.effective_cost(140)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    opened = self._open_relic_draft_unlocked()
                    msg = "开启走私密封箱：触发遗物 3 选 1！" if opened else "遗物已全收集，折算返还 +140 军费！"
                    if not opened:
                        self.data["credits"] += cost
                elif choice_id == "sell_intel":
                    self.data["credits"] += 170
                    msg = "出售情报成功，获得 +170 军费！"
                elif choice_id == "risky_salvage":
                    self.data["credits"] += 280
                    self.data["run"]["nextForcedContract"] = "enemy_iron"
                    msg = "强行拆解反应堆：获得 +280 军费（下一关强制附加「铁血敌军」）！"
                elif choice_id == "safe_salvage":
                    self.data["credits"] += 140
                    msg = "稳妥回收外围物资，获得 +140 军费！"
                elif choice_id == "free_reg":
                    locked_r = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in self.data["ownedRegular"]]
                    if locked_r:
                        pick = random.choice(locked_r)
                        _, auto_eq = self._grant_card_unlocked("regular", pick["id"])
                        msg = f"后勤配发完成：免费解锁「{pick['name']}」" + ("并已启用！" if auto_eq else "（槽位已满，已存入后备库）！")
                    else:
                        self.data["credits"] += 180
                        msg = "常规军团科技已全满，折算获得 +180 军费！"
                elif choice_id == "reroll_surge":
                    self._grant_step_rerolls_unlocked(2)
                    msg = "接管补给清单：全池免费刷新 +2 次！"
                elif choice_id == "vault_relic":
                    self.data["run"]["nextForcedContract"] = "enemy_haste"
                    opened = self._open_relic_draft_unlocked()
                    msg = "遗物密室已开启（下一关附加「疾风狂潮」），请 3 选 1 遗物！" if opened else "遗物已全满，获得 +200 军费！"
                    if not opened:
                        self.data["credits"] += 200
                elif choice_id == "vault_perk":
                    pidx = catalog.perk_index()
                    unlocked = set(self.data["unlockedUnits"])
                    owned_p = set(self.data["ownedPerks"])
                    cands = [p for pid, p in pidx.items() if pid not in owned_p and (p["unitId"] == "__all__" or p["unitId"] in unlocked)]
                    if cands:
                        pick = random.choice(cands)
                        _, auto_eq = self._grant_card_unlocked("perk", pick["id"])
                        msg = f"晶核解析成功：免费获得「{pick['name']}」" + ("并已装配！" if auto_eq else "（槽位已满，已存入后备库）！")
                    else:
                        self.data["credits"] += 200
                        msg = "天赋已全满，折算获得 +200 军费！"
                elif choice_id == "lab_tech":
                    cost = self.effective_cost(110)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    cands = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in self.data["ownedRegular"] and r["category"] in ("armory", "lab")]
                    if not cands:
                        cands = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in self.data["ownedRegular"]]
                    if cands:
                        self.data["credits"] -= cost
                        pick = random.choice(cands)
                        _, auto_eq = self._grant_card_unlocked("regular", pick["id"])
                        msg = f"实验室研发完成：获得「{pick['name']}」" + ("并已启用！" if auto_eq else "（槽位已满，已存入后备库）！")
                    else:
                        self.data["credits"] += 150
                        msg = "全部军械库/实验室科技已满，获得 +150 资助回扣！"
                elif choice_id == "lab_xp":
                    self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 800)
                    msg = "模拟演习完成：下一关精锐出厂自带 ★老兵 (800 XP)！"
                elif choice_id == "hire_ace":
                    cost = self.effective_cost(150)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    self.data["run"]["nextStartVetXP"] = max(int(self.data["run"].get("nextStartVetXP", 0)), 2000)
                    msg = "雇佣王牌教官团成功：下一关精锐出厂即达 ★★精英 (2000 XP)！"
                elif choice_id == "bar_rumor":
                    self.data["credits"] += 90
                    self._grant_step_rerolls_unlocked(1)
                    msg = "收获黑市情报：获得 +90 军费与 +1 次全池免费刷新！"
                elif choice_id == "shrine_relic":
                    cost = self.effective_cost(100)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    opened = self._open_relic_draft_unlocked()
                    msg = "祭坛共鸣成功：开启遗物 3 选 1！" if opened else "遗物已全收集，返还军费并 +100 军费！"
                    if not opened:
                        self.data["credits"] += cost + 100
                elif choice_id == "shrine_credits":
                    self.data["credits"] += 200
                    msg = "拆解凯达林水晶出售，获得 +200 军费！"
                elif choice_id == "shrine_greed":
                    self.data["credits"] += 320
                    self._grant_step_rerolls_unlocked(1)
                    cu = self._add_random_curse_unlocked()
                    c_txt = f"获得持续诅咒「{cu['name']}」" if cu else "诅咒已满未新增"
                    msg = f"强夺凯达林核心：获得 +320 军费与 +1 次免费刷新（{c_txt}）！"
                elif choice_id == "reliquary_greed":
                    self.data["credits"] += 150
                    opened = self._open_relic_draft_unlocked()
                    cu = self._add_random_curse_unlocked()
                    c_txt = f"获得持续诅咒「{cu['name']}」" if cu else "诅咒已满"
                    msg = f"强取禁忌圣物：+150 军费{'并开启遗物 3 选 1' if opened else ''}（{c_txt}）！"
                elif choice_id == "reliquary_cleanse":
                    curses = self.data.get("run", {}).get("curses", [])
                    if curses:
                        chosen_c = target_id if (target_id and target_id in curses) else curses[0]
                        c_name = self._purge_curse_unlocked(chosen_c)
                        self.data["credits"] += 80
                        msg = f"圣化净化仪启动：清除诅咒「{c_name}」并获 +80 军费！"
                    else:
                        self.data["credits"] += 150
                        msg = "当前无诅咒缠身，圣殿赐予 +150 军费！"
                elif choice_id == "reliquary_safe":
                    self.data["credits"] += 130
                    msg = "稳妥封存外围残片，获得 +130 军费！"
                elif choice_id == "smuggle_bet":
                    parts: list[str] = []
                    locked_u = [u for u in catalog.UNITS if u["id"] not in self.data["unlockedUnits"]]
                    if locked_u:
                        up = random.choice(locked_u)
                        self._grant_card_unlocked("unit", up["id"])
                        parts.append(f"解锁「{up['name']}」")
                    else:
                        self.data["credits"] += 200
                        parts.append("+200 军费")
                    pidx = catalog.perk_index()
                    unlocked_now = set(self.data["unlockedUnits"])
                    owned_p = set(self.data["ownedPerks"])
                    p_cands = [p for pid, p in pidx.items() if pid not in owned_p and (p["unitId"] == "__all__" or p["unitId"] in unlocked_now)]
                    if p_cands:
                        pp = random.choice(p_cands)
                        self._grant_card_unlocked("perk", pp["id"])
                        parts.append(f"获得天赋「{pp['name']}」")
                    else:
                        self.data["credits"] += 150
                        parts.append("+150 军费")
                    cu = self._add_random_curse_unlocked()
                    c_txt = f"携带诅咒「{cu['name']}」" if cu else "诅咒已满"
                    msg = f"走私契约生效：{'、'.join(parts)}（{c_txt}）！"
                elif choice_id == "smuggle_forge":
                    cands = self._forge_eligible_ids_unlocked()
                    if cands:
                        chosen = target_id if target_id else cands[0]
                        cname = self._forge_card_unlocked(chosen)
                        msg = f"虚空熔炉锻造成功：「{cname}+」已升级为精炼版！"
                    else:
                        self.data["credits"] += 160
                        msg = "暂无可锻造卡牌，虚空熔炉折算返还 +160 军费！"
                elif choice_id == "smuggle_safe":
                    self.data["credits"] += 140
                    msg = "转卖星区坐标成功，获得 +140 军费！"
                elif choice_id == "ally_overdrive":
                    cost = self.effective_cost(100)
                    if int(self.data["credits"]) < cost:
                        raise ValueError(f"军费不足 {cost}")
                    self.data["credits"] -= cost
                    self.data["run"]["nextAllyBoost"] = max(int(self.data["run"].get("nextAllyBoost", 0)), 2)
                    msg = "联军重装支援就绪：下一关 AI 友军伤害/生命 +50%、攻速 +20%、护甲 +1（孤军关改为开局 +200矿 与 2 名精锐）！"
                elif choice_id == "ally_relic":
                    ally_rels = ["relic_coalition_banner", "relic_ally_medbay"]
                    owned_rels = set(self.data["run"].get("relics", []))
                    missing_ally = [rid for rid in ally_rels if rid not in owned_rels]
                    rel_idx = catalog.relic_index()
                    if missing_ally:
                        picked_id = random.choice(missing_ally)
                        self.data["run"]["relics"].append(picked_id)
                        r_obj = rel_idx[picked_id]
                        msg = f"获赠联军军需遗物：{r_obj['icon']} {r_obj['name']}！"
                    else:
                        opened = self._open_relic_draft_unlocked()
                        if opened:
                            msg = "联军遗物已全持有，转为开启常规「遗物 3 选 1」！"
                        else:
                            self.data["credits"] += 180
                            msg = "遗物已全收集，联军折算赠予 +180 军费！"
                elif choice_id == "ally_funds":
                    self.data["credits"] += 150
                    self._grant_step_rerolls_unlocked(1)
                    msg = "完成补给配额交换：获得 +150 军费与 +1 次全池免费刷新！"
                else:
                    raise ValueError(f"无效的事件选项: {choice_id}")
            else:
                raise ValueError("战斗节点请点击「启动出击」进入星际争霸 II")

            self._advance_route_unlocked(node_id)
            self._save_unlocked(self.data)
            return {"message": msg, "profile": self.snapshot()}

    def new_run(
        self,
        seed: int | None = None,
        keep_unlocks: bool = False,
        doctrine_id: str = "",
        ascension_level: int | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            prev_run = self.data.get("run", {})
            prev_asc = int(prev_run.get("ascensionLevel", 0))
            max_asc = int(self.data.get("maxUnlockedAscension", 0))
            if prev_run.get("cleared"):
                max_asc = min(10, max(max_asc, prev_asc + 1))
                self.data["maxUnlockedAscension"] = max_asc

            if ascension_level is not None:
                target_asc = int(ascension_level)
                if target_asc < 0 or target_asc > 10:
                    raise ValueError("进阶难度范围需在 A0 ~ A10 之间")
                if target_asc > max_asc:
                    raise ValueError(f"尚未解锁进阶 A{target_asc}（当前最高已解锁 A{max_asc}）")
            elif keep_unlocks:
                target_asc = min(10, prev_asc + 1) if prev_run.get("cleared") else min(max_asc, prev_asc)
            else:
                target_asc = 0

            start_credits = 420 + 25 * self._meta_level("meta_start_credits")
            if target_asc >= 2:
                start_credits = max(100, start_credits - 80)
            extra_reroll = 1 if self._meta_level("meta_reroll_discount") >= 5 else 0
            if keep_unlocks:
                ul = set(self.data.get("unlockedUnits", _default_unlocked_units()))
                op = set(self.data.get("ownedPerks", []))
                oreg = set(self.data.get("ownedRegular", []))
                old_hero = _normalize_hero(self.data.get("run", {}).get("hero"))
                self.data["run"] = _new_run_state(seed, ul, op, oreg, ascension_level=target_asc)
                self.data["run"]["hero"] = old_hero
                self.data["credits"] = max(int(self.data["credits"]), start_credits)
            else:
                old_hist = self.data.get("history", [])
                old_meta = self.data.get("meta", _default_meta())
                old_ai_ally = self.data.get("aiAllyMode", "light")
                self.data = _default_profile(seed)
                self.data["maxUnlockedAscension"] = max_asc
                self.data["run"] = _new_run_state(seed, set(self.data["unlockedUnits"]), set(), set(), ascension_level=target_asc)
                self.data["history"] = old_hist
                self.data["meta"] = old_meta
                self.data["aiAllyMode"] = old_ai_ally if old_ai_ally in ("off", "light", "heavy") else "light"
                self.data["credits"] = start_credits
            if target_asc >= 10:
                self._add_random_curse_unlocked()
            if extra_reroll > 0:
                d = self.data["run"]["draft"]
                d["freeRerolls"] = int(d.get("freeRerolls", 1)) + extra_reroll
            if doctrine_id:
                self._apply_doctrine_unlocked(doctrine_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def _award_clear_medals_unlocked(self) -> dict[str, Any] | None:
        run = self.data.get("run", {})
        if not run.get("cleared") or run.get("clearRewarded"):
            return None
        run["clearRewarded"] = True
        meta = self.data.setdefault("meta", _default_meta())
        diff = int(self.data.get("difficulty", 2))
        asc_lv = int(run.get("ascensionLevel", 0))
        asc_info = catalog.ascension_tier_index().get(asc_lv, {})
        base_medals = 2
        diff_bonus = max(0, diff - 1)
        asc_bonus = int(asc_info.get("medalBonus", 0))
        contract_bonus = min(3, max(0, self.contract_bonus_pct() // 50))
        doc_id = str(run.get("doctrineId") or "")
        cleared_docs: list[str] = meta.setdefault("clearedDoctrines", [])
        first_doc_bonus = 2 if (doc_id and doc_id not in cleared_docs) else 0
        if doc_id and doc_id not in cleared_docs:
            cleared_docs.append(doc_id)

        total = base_medals + diff_bonus + asc_bonus + contract_bonus + first_doc_bonus
        meta["medals"] = int(meta.get("medals", 0)) + total
        meta["totalMedalsEarned"] = int(meta.get("totalMedalsEarned", 0)) + total
        meta["totalClears"] = int(meta.get("totalClears", 0)) + 1
        meta["highestDifficultyCleared"] = max(int(meta.get("highestDifficultyCleared", 0)), diff)
        self.data["maxUnlockedAscension"] = min(10, max(int(self.data.get("maxUnlockedAscension", 0)), asc_lv + 1))
        summary = {
            "medals": total,
            "base": base_medals,
            "diffBonus": diff_bonus,
            "ascensionBonus": asc_bonus,
            "ascensionLevel": asc_lv,
            "contractBonus": contract_bonus,
            "firstDocBonus": first_doc_bonus,
            "doctrineId": doc_id,
        }
        run["lastClearSummary"] = summary
        return summary

    def record_mission_result(
        self,
        mission_id: str,
        outcome: str,
        kills: int,
        losses: int,
        veterans: int,
        aces: int,
        elapsed_sec: int,
        node_id: str = "",
        bonus_objectives: int = 0,
        practice: bool | None = None,
    ) -> dict[str, Any]:
        mission = catalog.find_mission(mission_id)
        base_reward = int(mission["baseReward"]) if mission else 280
        bonus_obj_cnt = max(0, min(10, int(bonus_objectives)))
        is_practice = bool(practice) if practice is not None else (not bool(node_id))
        with self._lock:
            run = self.data["run"]
            if is_practice:
                if outcome == "victory" and mission_id not in self.data["completedMissions"]:
                    self.data["completedMissions"].append(mission_id)
                self.data["totalKills"] = int(self.data.get("totalKills", 0)) + kills
                self.data["totalVeterans"] = int(self.data.get("totalVeterans", 0)) + veterans
                self.data["totalAces"] = int(self.data.get("totalAces", 0)) + aces
                entry = {
                    "missionId": mission_id,
                    "nodeId": "",
                    "practice": True,
                    "missionName": mission["name"] if mission else mission_id,
                    "outcome": outcome,
                    "reward": 0,
                    "bonusObjectives": bonus_obj_cnt,
                    "bonusObjCredits": 0,
                    "kills": kills,
                    "losses": losses,
                    "veterans": veterans,
                    "aces": aces,
                    "elapsedSec": elapsed_sec,
                    "supplyCap": self.effective_supply_cap(),
                    "timestamp": int(time.time()),
                }
                history = self.data.setdefault("history", [])
                history.insert(0, entry)
                del history[30:]
                self._save_unlocked(self.data)
                return {"entry": entry, "profile": self.snapshot()}

            node = self._find_node_unlocked(node_id) if node_id else None
            node_bonus = int(node.get("bonusPct", 0)) if node else 0
            node_contract = str(node.get("forcedContract", "")) if node else ""
            node_mutators = list(node.get("mutators", [])) if node else []
            bonus_pct = self.contract_bonus_pct(extra_contract=node_contract, extra_mutators=node_mutators) + node_bonus
            bonus_obj_credits = 0
            reward = 0

            if outcome == "victory":
                kill_bonus = min(90, int(kills) // 3)
                ace_bonus = min(80, int(aces) * 20)
                bonus_obj_credits = bonus_obj_cnt * 60
                reward = int(round(base_reward * (1.0 + bonus_pct / 100.0))) + kill_bonus + ace_bonus + bonus_obj_credits
                if mission_id not in self.data["completedMissions"]:
                    self.data["completedMissions"].append(mission_id)
                if node and node["status"] == "available":
                    is_elite = bool(node.get("eliteRisk"))
                    floor_num = int(node.get("floor", 1))
                    if node.get("grantsRelic"):
                        self._open_relic_draft_unlocked()
                    self._open_card_draft_unlocked(elite=is_elite, floor=floor_num)
                    self._advance_route_unlocked(node_id)
                    self._award_clear_medals_unlocked()
            else:
                claimed: list[str] = run.setdefault("defeatRewardClaimed", [])
                if node_id and node_id not in claimed:
                    claimed.append(node_id)
                    bonus_obj_credits = bonus_obj_cnt * 40
                    reward = min(base_reward // 3, kills + veterans * 12 + aces * 25) + bonus_obj_credits
                cur_lives = int(run.get("lives", 3))
                new_lives = max(0, cur_lives - 1)
                run["lives"] = new_lives
                if new_lives <= 0:
                    run["failed"] = True
                    if int(run.get("currentFloor", 1)) >= 5 and not run.get("failRewarded"):
                        run["failRewarded"] = True
                        meta = self.data.setdefault("meta", _default_meta())
                        meta["medals"] = int(meta.get("medals", 0)) + 1
                        meta["totalMedalsEarned"] = int(meta.get("totalMedalsEarned", 0)) + 1

            run["nextStartVetXP"] = 0
            run["nextForcedContract"] = ""
            run["nextAllyBoost"] = 0

            self.data["credits"] = int(self.data["credits"]) + reward
            self.data["totalKills"] = int(self.data.get("totalKills", 0)) + kills
            self.data["totalVeterans"] = int(self.data.get("totalVeterans", 0)) + veterans
            self.data["totalAces"] = int(self.data.get("totalAces", 0)) + aces
            entry = {
                "missionId": mission_id,
                "nodeId": node_id,
                "practice": False,
                "missionName": mission["name"] if mission else mission_id,
                "outcome": outcome,
                "reward": reward,
                "bonusObjectives": bonus_obj_cnt,
                "bonusObjCredits": bonus_obj_credits,
                "kills": kills,
                "losses": losses,
                "veterans": veterans,
                "aces": aces,
                "elapsedSec": elapsed_sec,
                "supplyCap": self.effective_supply_cap(),
                "timestamp": int(time.time()),
            }
            history = self.data.setdefault("history", [])
            history.insert(0, entry)
            del history[30:]
            self._save_unlocked(self.data)
            return {"entry": entry, "profile": self.snapshot()}

    def reset_profile(self) -> dict[str, Any]:
        with self._lock:
            self.data = _default_profile()
            self._save_unlocked(self.data)
            return self.snapshot()

    def grant_test_credits(self, amount: int) -> dict[str, Any]:
        with self._lock:
            self.data["credits"] = max(0, int(self.data["credits"]) + int(amount))
            self._save_unlocked(self.data)
            return self.snapshot()
