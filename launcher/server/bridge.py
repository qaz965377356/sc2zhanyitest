"""《精锐纪元》v0.2.0 本地 Web 控制面板后端（仅监听回环 127.0.0.1，兼容弥音 Companion v1）。"""
from __future__ import annotations

import argparse
import errno
import json
import mimetypes
import os
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from collections import deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SERVER_DIR = Path(__file__).resolve().parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

import catalog
import datapath
import sc2_launcher
import sc2_site
import state

PACKAGE_ROOT = SERVER_DIR.parents[1]
UI_DIST_DIR = PACKAGE_ROOT / "launcher" / "ui" / "dist"
VERSION = "0.3.1"
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


class LogRing:
    def __init__(self, log_file: Path, maxlen: int = 300) -> None:
        self._lock = threading.Lock()
        self._items: deque[dict[str, Any]] = deque(maxlen=maxlen)
        self._file = log_file

    def add(self, level: str, message: str) -> None:
        ts = time.strftime("%H:%M:%S")
        entry = {"time": ts, "level": level, "message": message}
        with self._lock:
            self._items.append(entry)
            try:
                with self._file.open("a", encoding="utf-8") as fh:
                    fh.write(f"[{ts}] [{level.upper()}] {message}\n")
            except OSError:
                pass

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._items)


class BridgeApp:
    def __init__(self, package_root: Path) -> None:
        self.package_root = package_root
        self.logs = LogRing(datapath.logs_dir(package_root) / "elite-epoch.log")
        self.profile = state.ProfileStore(package_root)
        self.sc2_info = sc2_site.detect_sc2(package_root)
        self.content_info = sc2_site.check_content(self.sc2_info.get("path", ""))
        self.launcher = sc2_launcher.SC2LaunchManager(
            log_fn=self.logs.add,
            on_finish_fn=self._on_mission_finish,
        )
        self.logs.add("info", f"《精锐纪元》v{VERSION} 就绪 | 数据目录: {datapath.data_root(package_root)}")
        self.logs.add("info", f"Python 解释器: {sys.executable}")

    def _on_mission_finish(self, mission_id: str, node_id: str, outcome: str, report: dict[str, int]) -> None:
        is_practice = bool(report.get("practice", not bool(node_id)))
        res = self.profile.record_mission_result(
            mission_id=mission_id,
            node_id=node_id,
            outcome=outcome,
            kills=report.get("kills", 0),
            losses=report.get("losses", 0),
            veterans=report.get("veterans", 0),
            aces=report.get("aces", 0),
            elapsed_sec=report.get("elapsedSec", 0),
            bonus_objectives=report.get("bonusObjectives", 0),
            practice=is_practice,
        )
        if is_practice:
            self.logs.add("info", "自由练兵练习模式完成：未改动攀登路线、续航生命与军费。")
            return
        clear_summary = res["profile"].get("run", {}).get("lastClearSummary")
        if clear_summary and res["entry"].get("outcome") == "victory":
            self.logs.add("info", f"★ 远征彻底凯旋！获颁 +{clear_summary['medals']} 枚远征勋章（可用于远征殿堂永久传承）")
        bonus_obj = int(res["entry"].get("bonusObjectives") or 0)
        bonus_cr = int(res["entry"].get("bonusObjCredits") or 0)
        extra = f"（含支线任务 x{bonus_obj} 奖励 +{bonus_cr} 军费）" if bonus_obj > 0 else ""
        self.logs.add("info", f"军费结算完成：+{res['entry']['reward']} 军费{extra}")

    def refresh_sc2(self) -> None:
        self.sc2_info = sc2_site.detect_sc2(self.package_root)
        self.content_info = sc2_site.check_content(self.sc2_info.get("path", ""))

    def state_snapshot(self) -> dict[str, Any]:
        return {
            "version": VERSION,
            "dataRoot": str(datapath.data_root(self.package_root)),
            "sc2": self.sc2_info,
            "content": self.content_info,
            "profile": self.profile.snapshot(),
            "launch": self.launcher.snapshot(),
            "catalog": {
                "missions": catalog.MISSIONS,
                "units": catalog.UNITS,
                "doctrinePerks": catalog.DOCTRINE_PERKS,
                "regularUpgrades": catalog.REGULAR_UPGRADES,
                "relics": catalog.RELICS,
                "synergies": catalog.SYNERGIES,
                "hybrids": catalog.HYBRID_SYNERGIES,
                "hybridSynergies": catalog.HYBRID_SYNERGIES,
                "metaUpgrades": catalog.META_UPGRADES,
                "doctrines": catalog.COMMANDER_DOCTRINES,
                "curses": catalog.CURSES,
                "drawbacks": catalog.DRAWBACKS,
                "mutators": catalog.MUTATORS,
                "mechanics": catalog.MECHANICS,
                "specialMechanics": catalog.SPECIAL_MECHANICS,
                "contracts": catalog.CONTRACTS,
                "threatTiers": catalog.THREAT_TIERS,
                "events": catalog.TACTICAL_EVENTS,
                "campActions": catalog.CAMP_ACTIONS,
                "difficulties": catalog.DIFFICULTIES,
                "gameSpeeds": catalog.GAME_SPEEDS,
                "aiAllyModes": catalog.AI_ALLY_MODES,
                "hero": catalog.HERO_CONFIG,
                "squadCombos": catalog.SQUAD_COMBOS,
                "forgeTracks": catalog.FORGE_TRACKS,
                "ascensionTiers": catalog.ASCENSION_TIERS,
            },
            "logs": self.logs.list(),
        }


def make_handler(app: BridgeApp, ui_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            pass

        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").split(":")[0].strip().lower()
            return not host or host in ALLOWED_HOSTS

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length") or "0")
            if length > 1024 * 1024:
                raise ValueError("请求体过大")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def _serve_static(self, rel_path: str) -> None:
            clean = rel_path.lstrip("/") or "index.html"
            target = (ui_dir / clean).resolve()
            if not str(target).startswith(str(ui_dir.resolve())) or not target.is_file():
                target = (ui_dir / "index.html").resolve()
                if not target.is_file():
                    self._send_json(404, {"ok": False, "error": "UI dist not found"})
                    return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            if not self._host_ok():
                self._send_json(403, {"ok": False, "error": "forbidden_host"})
                return
            path = urlparse(self.path).path
            if path == "/api/health":
                self._send_json(200, {"ok": True, "version": VERSION, "service": {"ready": True, "name": "elite-epoch"}})
                return
            if path == "/api/state":
                self._send_json(200, {"ok": True, "data": app.state_snapshot()})
                return
            if path == "/api/content":
                app.refresh_sc2()
                self._send_json(200, {"ok": True, "sc2": app.sc2_info, "content": app.content_info})
                return
            self._serve_static(path)

        def do_POST(self) -> None:
            if not self._host_ok():
                self._send_json(403, {"ok": False, "error": "forbidden_host"})
                return
            path = urlparse(self.path).path
            try:
                body = self._read_json()

                if path == "/api/unit/unlock":
                    prof = app.profile.unlock_unit(str(body.get("unitId") or ""))
                    app.logs.add("info", f"已解锁精锐兵种: {body.get('unitId')}")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/unit/focus":
                    uid = str(body.get("unitId") or "")
                    prof = app.profile.set_focus_unit(uid)
                    app.logs.add("info", f"定向专注目标更新: {uid or '取消定向'}")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/perk/buy":
                    prof = app.profile.buy_perk(str(body.get("perkId") or ""))
                    app.logs.add("info", f"已解锁并装配精锐词条: {body.get('perkId')}")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/perk/toggle":
                    prof = app.profile.toggle_perk(str(body.get("perkId") or ""), bool(body.get("enabled")))
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/regular/buy":
                    prof = app.profile.buy_regular(str(body.get("regId") or ""))
                    app.logs.add("info", f"已解锁常规军团强化: {body.get('regId')}")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/regular/toggle":
                    prof = app.profile.toggle_regular(str(body.get("regId") or ""), bool(body.get("enabled")))
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/draft/reroll":
                    res = app.profile.reroll_pool(
                        str(body.get("pool") or "all"),
                        use_paid=bool(body.get("usePaid", False)),
                    )
                    mode_txt = "免费全池刷新" if res["usedFree"] else f"军费全池刷新 (-{res['cost']})"
                    app.logs.add("info", mode_txt)
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/draft/lock":
                    prof = app.profile.toggle_lock_offer(
                        str(body.get("itemId") or ""),
                        bool(body.get("locked")),
                    )
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/relic/pick":
                    res = app.profile.pick_relic(
                        str(body.get("relicId") or ""),
                        drawback_id=str(body.get("drawbackId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/reward/pick":
                    res = app.profile.pick_card_reward(
                        str(body.get("targetId") or ""),
                        drawback_id=str(body.get("drawbackId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/run/doctrine":
                    res = app.profile.select_doctrine(str(body.get("doctrineId") or ""))
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/shop/buy":
                    res = app.profile.buy_shop_item(
                        str(body.get("nodeId") or ""),
                        str(body.get("itemId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/shop/forge":
                    res = app.profile.forge_card(
                        str(body.get("cardId") or ""),
                        source="shop",
                        node_id=str(body.get("nodeId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/shop/reforge":
                    res = app.profile.reforge_card(
                        str(body.get("cardId") or ""),
                        source="shop",
                        node_id=str(body.get("nodeId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/shop/purge":
                    res = app.profile.purge_curse(
                        str(body.get("curseId") or ""),
                        source="shop",
                        node_id=str(body.get("nodeId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/shop/relieve-drawback":
                    res = app.profile.relieve_drawback(
                        str(body.get("drawbackId") or ""),
                        source="shop",
                        node_id=str(body.get("nodeId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/meta/buy":
                    res = app.profile.buy_meta_upgrade(str(body.get("upgradeId") or ""))
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/hero/upgrade":
                    res = app.profile.upgrade_hero()
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/hero/skill":
                    res = app.profile.select_hero_skill(
                        int(body.get("tier") or 0),
                        str(body.get("skillId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/hero/archetype":
                    res = app.profile.select_hero_archetype(str(body.get("archetypeId") or ""))
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/meta/grant":
                    amt = int(body.get("amount") or 3)
                    prof = app.profile.grant_test_medals(amt)
                    app.logs.add("info", f"测试勋章：发放 +{amt} 远征勋章")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/run/new":
                    seed = body.get("seed")
                    keep = bool(body.get("keepUnlocks", False))
                    doc_id = str(body.get("doctrineId") or "")
                    asc = body.get("ascensionLevel")
                    prof = app.profile.new_run(
                        seed=int(seed) if seed not in (None, "") else None,
                        keep_unlocks=keep,
                        doctrine_id=doc_id,
                        ascension_level=int(asc) if asc not in (None, "") else None,
                    )
                    app.logs.add("info", f"已开启新一轮爬塔远征 (seed={prof['run']['seed']}, A{prof['run'].get('ascensionLevel', 0)})")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/route/node/resolve":
                    res = app.profile.resolve_non_combat_node(
                        str(body.get("nodeId") or ""),
                        str(body.get("choiceId") or ""),
                        target_id=str(body.get("targetId") or ""),
                    )
                    app.logs.add("info", res["message"])
                    self._send_json(200, {"ok": True, **res})
                    return

                if path == "/api/settings":
                    if "sc2Path" in body:
                        sc2_site.save_sc2_path(app.package_root, str(body.get("sc2Path") or ""))
                        app.refresh_sc2()
                    prof = app.profile.update_settings(body)
                    self._send_json(200, {"ok": True, "profile": prof, "sc2": app.sc2_info, "content": app.content_info})
                    return

                if path == "/api/content/sync":
                    app.refresh_sc2()
                    res = sc2_site.sync_content_to_sc2(app.package_root, app.sc2_info.get("path", ""))
                    app.content_info = res["content"]
                    app.logs.add("info", f"内容同步完成：已写入 Mods/EliteEpoch.SC2Mod 与 {res['copiedMaps']} 张地图")
                    self._send_json(200, res)
                    return

                if path == "/api/mission/launch":
                    mission_id = str(body.get("missionId") or "")
                    node_id = str(body.get("nodeId") or "")
                    forced_contract = str(body.get("forcedContract") or "")
                    node_mutators: list[str] = []
                    node_mechs: list[str] = []
                    special_mech_id = ""
                    threat_level = 1
                    snap_now = app.profile.snapshot()
                    run_now = snap_now.get("run", {})
                    if node_id:
                        if run_now.get("failed"):
                            raise ValueError("本次爬塔续航生命已耗尽，请先重新开启新一轮远征！")
                        if run_now.get("pendingRelicDraft") or run_now.get("pendingCardDraft"):
                            raise ValueError("当前仍有待挑选的战利品或遗物奖励，请先完成选择后再出征下一关！")
                        nodes = run_now["nodes"]
                        node = next((n for n in nodes if n["id"] == node_id), None)
                        if not node:
                            raise ValueError(f"未知星图节点: {node_id}")
                        if node["status"] != "available":
                            raise ValueError("该星图节点尚未解锁或已完成，请沿路线推进")
                        max_c = 2 if (node.get("dualContract") or (node.get("type") == "boss" and int(run_now.get("ascensionLevel", 0)) >= 9)) else 1
                        if len(snap_now.get("activeContracts", [])) > max_c:
                            raise ValueError(f"当前节点最多装配 {max_c} 项额外战区高危契约")
                        mission_id = node["missionId"]
                        forced_contract = str(node.get("forcedContract") or "")
                        node_mutators = list(node.get("mutators") or [])
                        node_mechs = list(node.get("mechanics") or [])
                        special_mech_id = str(node.get("specialMechanic") or "")
                        threat_level = int(node.get("threatLevel") or node.get("floor") or 1)
                    else:
                        m_preview = catalog.find_mission(mission_id)
                        tier_to_threat = {1: 1, 2: 4, 3: 6}
                        threat_level = tier_to_threat.get(int(m_preview.get("tier", 1)), 1) if m_preview else 1
                        node_mutators, node_mechs, special_mech_id = catalog.roll_battle_modifiers(
                            mission_id, elite=False, boss=False, floor=threat_level
                        )

                    mission = catalog.find_mission(mission_id)
                    if not mission:
                        raise ValueError(f"未知关卡: {mission_id}")
                    app.refresh_sc2()
                    if not app.sc2_info["found"]:
                        raise ValueError("未探测到星际争霸 II 安装目录")
                    mod_sync = sc2_site.sync_mod_if_needed(app.package_root, app.sc2_info.get("path", ""))
                    if mod_sync.get("synced"):
                        app.logs.add("info", "检测到新版 Mod，已自动同步 Mods/EliteEpoch.SC2Mod 至游戏目录")
                        app.content_info = sc2_site.check_content(app.sc2_info.get("path", ""))
                    elif mod_sync.get("locked"):
                        app.logs.add("warn", "Mods/EliteEpoch.SC2Mod 正被游戏占用，未能热更新，请重启 SC2 后同步")
                    if not app.content_info["installed"]:
                        raise ValueError("游戏目录缺少本 MOD 文件，请先点击「同步内容到游戏目录」")

                    smidx = catalog.special_mechanic_index()
                    special_mech_code = int(smidx[special_mech_id]["code"]) if special_mech_id in smidx else 0
                    snap = app.profile.snapshot()
                    snap["effectiveSupplyCap"] = app.profile.effective_supply_cap(special_mech_code=special_mech_code)
                    masks = app.profile.compute_masks(
                        extra_contract=forced_contract,
                        extra_mutators=node_mutators,
                        extra_mechanics=node_mechs,
                    )
                    masks["specialMechCode"] = special_mech_code
                    masks["allyBoost"] = int(snap.get("run", {}).get("nextAllyBoost", 0))
                    masks["threatLevel"] = threat_level
                    app.logs.add(
                        "info",
                        f"战区随机词条 [{mission['name']}] 威胁=Lv.{threat_level} | A{masks.get('ascensionLevel', 0)} | BUFF={node_mutators} | 机制={node_mechs} | 专属={special_mech_id or '无'} | 专注={masks.get('focusUnitMask', 0)} | 锻造专精={masks.get('forgedSpecMask', 0)} | 连携={masks.get('squadComboMask', 0)}",
                    )
                    start_vet_xp = int(snap.get("run", {}).get("nextStartVetXP", 0))
                    launch_state = app.launcher.launch_mission(
                        sc2_root=app.sc2_info["path"],
                        mission=mission,
                        profile_snapshot=snap,
                        masks=masks,
                        node_id=node_id,
                        start_vet_xp=start_vet_xp,
                    )
                    self._send_json(200, {"ok": True, "launch": launch_state})
                    return

                if path == "/api/profile/reset":
                    prof = app.profile.reset_profile()
                    app.logs.add("warn", "指挥官档案已重置")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                if path == "/api/profile/grant":
                    amt = int(body.get("amount") or 500)
                    prof = app.profile.grant_test_credits(amt)
                    app.logs.add("info", f"测试补给：发放 {amt} 军费")
                    self._send_json(200, {"ok": True, "profile": prof})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": f"unknown endpoint: {path}"})
            except Exception as exc:  # noqa: BLE001
                app.logs.add("error", str(exc))
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})

    return Handler


def _probe_existing_bridge(host: str, port: int) -> bool:
    url = f"http://{host}:{port}/api/health"
    try:
        with urllib.request.urlopen(url, timeout=1.5) as resp:
            if resp.status != 200:
                return False
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            svc_name = str(data.get("service", {}).get("name", "")).lower()
            return bool(data.get("ok")) and svc_name.startswith("elite")
    except Exception:
        return False


def _port_is_in_use(host: str, port: int) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        s.bind((host, port))
        return False
    except OSError:
        return True
    finally:
        s.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="EliteEpoch Local Web Bridge")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("ELITE_WEB_PORT", "18820")))
    parser.add_argument("--no-open", action="store_true")
    parser.add_argument("--data-dir", default="")
    args = parser.parse_args()

    if args.host not in ALLOWED_HOSTS:
        print(f"[ERROR] 仅允许监听回环地址，拒绝绑定: {args.host}", file=sys.stderr)
        return 1
    if args.data_dir:
        datapath.set_override(args.data_dir)

    url = f"http://{args.host}:{args.port}/"
    if _port_is_in_use(args.host, args.port):
        if _probe_existing_bridge(args.host, args.port):
            print(f"[EliteEpoch] 控制台已在 {url} 运行，正在直接唤起现有控制台页面...", flush=True)
            if not args.no_open:
                webbrowser.open(url)
            return 0
        print(
            f"[ERROR] 端口 {args.port} 已被其他程序占用，请先关闭占用该端口的程序，或使用 --port 指定其他端口。",
            file=sys.stderr,
            flush=True,
        )
        return 2

    app = BridgeApp(PACKAGE_ROOT)
    try:
        server = ThreadingHTTPServer((args.host, args.port), make_handler(app, UI_DIST_DIR))
    except OSError as exc:
        in_use = exc.errno in (errno.EADDRINUSE, 10048) or getattr(exc, "winerror", None) == 10048
        if in_use and _probe_existing_bridge(args.host, args.port):
            print(f"[EliteEpoch] 控制台已在 {url} 运行，正在直接唤起现有控制台页面...", flush=True)
            if not args.no_open:
                webbrowser.open(url)
            return 0
        print(f"[ERROR] 端口 {args.port} 绑定失败: {exc}", file=sys.stderr, flush=True)
        return 2
    print(f"[EliteEpoch] v{VERSION} Panel listening at {url}", flush=True)
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[EliteEpoch] Shutting down...", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
