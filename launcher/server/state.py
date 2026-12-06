"""《精锐纪元》v0.3.1 指挥官存档、统一全池刷新、遗物3选1、商店与8层爬塔状态管理。"""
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


def _default_unlocked_units() -> list[str]:
    return [u["id"] for u in catalog.UNITS if u.get("defaultUnlocked")]


def _pick_unit_offers(unlocked: set[str], prev: list[str] | None = None) -> list[str]:
    candidates = [u["id"] for u in catalog.UNITS if u["id"] not in unlocked]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [cid for cid in candidates if cid not in prev_set]
    pool = fresh if len(fresh) >= min(UNIT_POOL_SIZE, len(candidates)) else candidates
    return random.sample(pool, k=min(UNIT_POOL_SIZE, len(pool)))


def _pick_perk_offers(unlocked: set[str], owned: set[str], prev: list[str] | None = None) -> list[str]:
    pidx = catalog.perk_index()
    candidates = [
        pid
        for pid, pinfo in pidx.items()
        if pid not in owned and (pinfo["unitId"] == "__all__" or pinfo["unitId"] in unlocked)
    ]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [pid for pid in candidates if pid not in prev_set]
    pool = fresh if len(fresh) >= min(PERK_POOL_SIZE, len(candidates)) else candidates
    return random.sample(pool, k=min(PERK_POOL_SIZE, len(pool)))


def _pick_regular_offers(owned: set[str], prev: list[str] | None = None) -> list[str]:
    candidates = [r for r in catalog.REGULAR_UPGRADES if r["id"] not in owned]
    if not candidates:
        return []
    prev_set = set(prev or [])
    fresh = [r for r in candidates if r["id"] not in prev_set]
    pool = fresh if len(fresh) >= min(REGULAR_POOL_SIZE, len(candidates)) else candidates

    picked: list[str] = []
    for cat in ("armory", "lab", "special", "unit_mod"):
        cat_items = [r["id"] for r in pool if r["category"] == cat and r["id"] not in picked]
        if cat_items and len(picked) < REGULAR_POOL_SIZE:
            picked.append(random.choice(cat_items))
    coal_items = [r["id"] for r in pool if r["category"] == "coalition" and r["id"] not in picked]
    if coal_items and random.random() < 0.35:
        if len(picked) < REGULAR_POOL_SIZE:
            picked.append(random.choice(coal_items))
        elif picked:
            picked[random.randrange(len(picked))] = random.choice(coal_items)
    rem = [r["id"] for r in pool if r["id"] not in picked]
    need = min(REGULAR_POOL_SIZE, len(pool)) - len(picked)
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
    }


def _new_run_state(
    seed: int | None = None,
    unlocked: set[str] | None = None,
    owned_perks: set[str] | None = None,
    owned_reg: set[str] | None = None,
) -> dict[str, Any]:
    s = int(seed) if seed is not None else random.randint(10000, 999999)
    ul = unlocked if unlocked is not None else set(_default_unlocked_units())
    op = owned_perks if owned_perks is not None else set()
    oreg = owned_reg if owned_reg is not None else set()
    return {
        "seed": s,
        "nodes": catalog.generate_spire_route(s),
        "currentFloor": 1,
        "cleared": False,
        "nextStartVetXP": 0,
        "nextForcedContract": "",
        "nextAllyBoost": 0,
        "relics": [],
        "pendingRelicDraft": [],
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
        "unlockedUnits": ul,
        "ownedPerks": [],
        "equippedPerks": [],
        "ownedRegular": [],
        "equippedRegular": [],
        "activeContracts": [],
        "completedMissions": [],
        "totalKills": 0,
        "totalVeterans": 0,
        "totalAces": 0,
        "history": [],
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
                base.setdefault("run", {}).setdefault("draft", {}).setdefault("halfPriceIds", [])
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

    def _discount_mult(self) -> float:
        return 0.8 if self._has_relic("relic_discount") else 1.0

    def effective_cost(self, base_cost: int, half_price: bool = False) -> int:
        if base_cost <= 0:
            return 0
        mult = (0.5 if half_price else 1.0) * self._discount_mult()
        return max(10, int(round(base_cost * mult)))

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            masks = self.compute_masks()
            return {
                **self.data,
                "masks": masks,
                "contractBonusPct": self.contract_bonus_pct(),
                "effectiveSupplyCap": self.effective_supply_cap(),
                "discountActive": self._has_relic("relic_discount"),
                "effectiveRerollCost": self.effective_cost(UNIFIED_REROLL_BASE),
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

        return {
            "unitUnlock": unlock_mask,
            "perkA": perk_a,
            "perkB": perk_b,
            "regular": reg_mask,
            "relic": relic_mask,
            "mutator": mut_mask,
            "mech": mech_mask,
            "contract": c_mask,
        }

    # ------------------------------------------------------------------
    # 统一全池刷新与购买
    # ------------------------------------------------------------------
    def reroll_pool(self, pool: str = "all", use_paid: bool = False) -> dict[str, Any]:
        _ = pool
        with self._lock:
            draft = self.data["run"]["draft"]
            unlocked = set(self.data["unlockedUnits"])
            owned_perks = set(self.data["ownedPerks"])
            owned_reg = set(self.data["ownedRegular"])

            new_units = _pick_unit_offers(unlocked, draft.get("unitOffers"))
            new_perks = _pick_perk_offers(unlocked, owned_perks, draft.get("perkOffers"))
            new_regs = _pick_regular_offers(owned_reg, draft.get("regularOffers"))
            if not new_units and not new_perks and not new_regs:
                raise ValueError("所有精锐兵种、天赋与常规科技均已全部解锁完毕！")

            cost = self.effective_cost(UNIFIED_REROLL_BASE)
            used_free = False
            if not use_paid and int(draft.get("freeRerolls", 0)) > 0:
                draft["freeRerolls"] = int(draft["freeRerolls"]) - 1
                used_free = True
            else:
                if int(self.data["credits"]) < cost:
                    raise ValueError(f"军费不足（刷新全池需要 {cost}，当前 {self.data['credits']}）")
                self.data["credits"] = int(self.data["credits"]) - cost

            draft["unitOffers"] = new_units
            draft["unitBought"] = []
            draft["perkOffers"] = new_perks
            draft["perkBought"] = []
            draft["regularOffers"] = new_regs
            draft["regularBought"] = []
            draft["halfPriceIds"] = _roll_half_price_ids(new_units, new_perks, new_regs)

            self._save_unlocked(self.data)
            return {
                "usedFree": used_free,
                "cost": 0 if used_free else cost,
                "profile": self.snapshot(),
            }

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
            self.data["credits"] = int(self.data["credits"]) - cost
            unlocked.append(unit_id)
            draft.setdefault("unitBought", []).append(unit_id)
            self._save_unlocked(self.data)
            return self.snapshot()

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
            equipped: list[str] = self.data["equippedPerks"]
            if perk_id in owned:
                raise ValueError("该天赋已解锁")
            is_half = perk_id in draft.get("halfPriceIds", [])
            cost = self.effective_cost(int(info["cost"]), half_price=is_half)
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（需要 {cost}，当前 {self.data['credits']}）")
            self.data["credits"] = int(self.data["credits"]) - cost
            owned.append(perk_id)
            if perk_id not in equipped:
                equipped.append(perk_id)
            draft.setdefault("perkBought", []).append(perk_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def toggle_perk(self, perk_id: str, enabled: bool) -> dict[str, Any]:
        with self._lock:
            if perk_id not in self.data["ownedPerks"]:
                raise ValueError("尚未解锁该天赋")
            equipped: list[str] = self.data["equippedPerks"]
            if enabled and perk_id not in equipped:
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
            equipped: list[str] = self.data["equippedRegular"]
            if reg_id in owned:
                raise ValueError("该常规科技已研发")
            is_half = reg_id in draft.get("halfPriceIds", [])
            cost = self.effective_cost(int(info["cost"]), half_price=is_half)
            if int(self.data["credits"]) < cost:
                raise ValueError(f"军费不足（需要 {cost}，当前 {self.data['credits']}）")
            self.data["credits"] = int(self.data["credits"]) - cost
            owned.append(reg_id)
            if reg_id not in equipped:
                equipped.append(reg_id)
            draft.setdefault("regularBought", []).append(reg_id)
            self._save_unlocked(self.data)
            return self.snapshot()

    def toggle_regular(self, reg_id: str, enabled: bool) -> dict[str, Any]:
        with self._lock:
            if reg_id not in self.data["ownedRegular"]:
                raise ValueError("尚未解锁该常规科技")
            equipped: list[str] = self.data["equippedRegular"]
            if enabled and reg_id not in equipped:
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
            return True
        picks = _pick_relic_draft(set(run.get("relics", [])), 3)
        if not picks:
            return False
        run["pendingRelicDraft"] = picks
        return True

    def pick_relic(self, relic_id: str) -> dict[str, Any]:
        with self._lock:
            run = self.data["run"]
            pending: list[str] = run.get("pendingRelicDraft", [])
            if not pending:
                raise ValueError("当前没有待挑选的遗物")
            if relic_id == "__skip__":
                run["pendingRelicDraft"] = []
                self.data["credits"] = int(self.data["credits"]) + 100
                self._save_unlocked(self.data)
                return {"message": "放弃遗物挑选，折算获得 +100 军费！", "profile": self.snapshot()}
            if relic_id not in pending:
                raise ValueError("无效的遗物选项")
            rel = catalog.relic_index().get(relic_id)
            if not rel:
                raise ValueError(f"未知遗物: {relic_id}")
            if relic_id not in run["relics"]:
                run["relics"].append(relic_id)
            run["pendingRelicDraft"] = []
            self._save_unlocked(self.data)
            return {"message": f"获得战区遗物：{rel['icon']} {rel['name']}！", "profile": self.snapshot()}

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
                self.data["ownedPerks"].append(tid)
                if tid not in self.data["equippedPerks"]:
                    self.data["equippedPerks"].append(tid)
                msg = f"购入并装配天赋：「{item['title']}」！"
            elif kind == "regular":
                if tid in self.data["ownedRegular"]:
                    raise ValueError("该常规科技已研发")
                self.data["credits"] -= price
                self.data["ownedRegular"].append(tid)
                if tid not in self.data["equippedRegular"]:
                    self.data["equippedRegular"].append(tid)
                msg = f"购入并启用常规科技：「{item['title']}」！"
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
    # 设置、路线推进与非战斗节点
    # ------------------------------------------------------------------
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
        self._grant_step_rerolls_unlocked()

    def resolve_non_combat_node(self, node_id: str, choice_id: str = "") -> dict[str, Any]:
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
                elif choice_id == "coalition_pact":
                    self.data["run"]["nextAllyBoost"] = max(int(self.data["run"].get("nextAllyBoost", 0)), 1)
                    msg = "联军战前简报签署完成：下一关全部 AI 友军伤害/生命 +35% 且每秒回血（孤军关改为开局空投补给）！"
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
                        self.data["ownedRegular"].append(pick["id"])
                        self.data["equippedRegular"].append(pick["id"])
                        msg = f"后勤配发完成：免费解锁「{pick['name']}」！"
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
                        self.data["ownedPerks"].append(pick["id"])
                        self.data["equippedPerks"].append(pick["id"])
                        msg = f"晶核解析成功：免费获得并装配「{pick['name']}」！"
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
                        self.data["ownedRegular"].append(pick["id"])
                        self.data["equippedRegular"].append(pick["id"])
                        msg = f"实验室研发完成：获得并启用「{pick['name']}」！"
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

    def new_run(self, seed: int | None = None, keep_unlocks: bool = False) -> dict[str, Any]:
        with self._lock:
            if keep_unlocks:
                ul = set(self.data.get("unlockedUnits", _default_unlocked_units()))
                op = set(self.data.get("ownedPerks", []))
                oreg = set(self.data.get("ownedRegular", []))
                self.data["run"] = _new_run_state(seed, ul, op, oreg)
                self.data["credits"] = max(int(self.data["credits"]), 420)
            else:
                old_hist = self.data.get("history", [])
                self.data = _default_profile(seed)
                self.data["history"] = old_hist
            self._save_unlocked(self.data)
            return self.snapshot()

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
    ) -> dict[str, Any]:
        mission = catalog.find_mission(mission_id)
        base_reward = int(mission["baseReward"]) if mission else 280
        with self._lock:
            node = self._find_node_unlocked(node_id) if node_id else None
            node_bonus = int(node.get("bonusPct", 0)) if node else 0
            node_contract = str(node.get("forcedContract", "")) if node else ""
            node_mutators = list(node.get("mutators", [])) if node else []
            bonus_pct = self.contract_bonus_pct(extra_contract=node_contract, extra_mutators=node_mutators) + node_bonus

            if outcome == "victory":
                reward = int(round(base_reward * (1.0 + bonus_pct / 100.0))) + kills + aces * 35
                if mission_id not in self.data["completedMissions"]:
                    self.data["completedMissions"].append(mission_id)
                if node and node["status"] == "available":
                    if node.get("grantsRelic"):
                        self._open_relic_draft_unlocked()
                    self._advance_route_unlocked(node_id)
            else:
                reward = min(base_reward // 3, kills + veterans * 12 + aces * 25)

            self.data["run"]["nextStartVetXP"] = 0
            self.data["run"]["nextForcedContract"] = ""
            self.data["run"]["nextAllyBoost"] = 0

            self.data["credits"] = int(self.data["credits"]) + reward
            self.data["totalKills"] = int(self.data.get("totalKills", 0)) + kills
            self.data["totalVeterans"] = int(self.data.get("totalVeterans", 0)) + veterans
            self.data["totalAces"] = int(self.data.get("totalAces", 0)) + aces
            entry = {
                "missionId": mission_id,
                "nodeId": node_id,
                "missionName": mission["name"] if mission else mission_id,
                "outcome": outcome,
                "reward": reward,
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
