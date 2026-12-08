"""《精锐纪元》v0.2.0 轻量级 SC2 Protobuf 直连启动器：支持双轨参数注入与胜负后自动退出回 Web。"""
from __future__ import annotations

import asyncio
import random
import socket
import subprocess
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _latest_sc2_exe(sc2_root: Path) -> Path:
    versions_dir = sc2_root / "Versions"
    if versions_dir.is_dir():
        bases: list[tuple[int, Path]] = []
        for child in versions_dir.iterdir():
            if child.is_dir() and child.name.startswith("Base"):
                try:
                    num = int(child.name[4:])
                except ValueError:
                    num = 0
                exe = child / "SC2_x64.exe"
                if exe.is_file():
                    bases.append((num, exe))
        if bases:
            bases.sort(key=lambda pair: pair[0], reverse=True)
            return bases[0][1]
    switcher = sc2_root / "Support64" / "SC2Switcher_x64.exe"
    if switcher.is_file():
        return switcher
    raise FileNotFoundError(f"未在 {sc2_root} 找到可用的 SC2_x64.exe")


def _preferred_display_mode() -> str:
    """读取玩家 SC2 Variables.txt 中的 displaymode，优先无边框窗口全屏 (1) 或独占全屏 (2)，避免不锁鼠小窗。"""
    home = Path.home()
    for base in (home / "Documents" / "StarCraft II", home / "OneDrive" / "Documents" / "StarCraft II"):
        var_file = base / "Variables.txt"
        if not var_file.is_file():
            continue
        try:
            for raw_line in var_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "=" not in raw_line:
                    continue
                k, v = raw_line.split("=", 1)
                if k.strip().lower() == "displaymode":
                    val = v.strip()
                    if val in ("1", "2"):
                        return val
        except OSError:
            continue
    return "1"


def _read_report_bank(expected_token: int) -> dict[str, int] | None:
    home = Path.home()
    roots = [
        home / "Documents" / "StarCraft II",
        home / "OneDrive" / "Documents" / "StarCraft II",
    ]
    candidates: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        direct = root / "Banks" / "EliteEpochReport.SC2Bank"
        if direct.is_file():
            candidates.append(direct)
        accounts = root / "Accounts"
        if accounts.is_dir():
            for p in accounts.rglob("EliteEpochReport.SC2Bank"):
                if p.is_file():
                    candidates.append(p)

    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for bank_file in candidates:
        try:
            tree = ET.parse(bank_file)
            root_el = tree.getroot()
            sec = root_el.find("./Section[@name='Mission']")
            if sec is None:
                continue
            vals: dict[str, int] = {}
            for key_el in sec.findall("./Key"):
                kname = key_el.attrib.get("name", "")
                val_el = key_el.find("./Value")
                if kname and val_el is not None and "int" in val_el.attrib:
                    vals[kname] = int(val_el.attrib["int"])
            if expected_token > 0 and vals.get("RunToken") != expected_token:
                continue
            return {
                "kills": vals.get("TotalKills", 0),
                "losses": vals.get("PlayerLosses", 0),
                "veterans": vals.get("VeteranPromotions", 0),
                "aces": vals.get("AcePromotions", 0),
                "elapsedSec": vals.get("ElapsedSec", 0),
                "missionOutcome": vals.get("MissionOutcome", 0),
                "bonusObjectives": vals.get("BonusObjectives", 0),
            }
        except (OSError, ET.ParseError, ValueError):
            continue
    return None


class SC2LaunchManager:
    def __init__(
        self,
        log_fn: Callable[[str, str], None],
        on_finish_fn: Callable[[str, str, str, dict[str, int]], None],
    ) -> None:
        self._log = log_fn
        self._on_finish = on_finish_fn
        self._lock = threading.RLock()
        self._state: dict[str, Any] = {
            "status": "idle",
            "missionId": "",
            "nodeId": "",
            "missionName": "",
            "pid": 0,
            "runToken": 0,
            "message": "",
            "startedAt": 0,
            "lastOutcome": "",
        }
        self._thread: threading.Thread | None = None

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._state)

    def launch_mission(
        self,
        sc2_root: str,
        mission: dict[str, Any],
        profile_snapshot: dict[str, Any],
        masks: dict[str, int],
        node_id: str = "",
        start_vet_xp: int = 0,
    ) -> dict[str, Any]:
        with self._lock:
            if self._state["status"] in ("launching", "running"):
                raise RuntimeError("当前已有星际争霸 II 对局正在运行，请先结束当前对局。")
            run_token = random.randint(100000, 99999999)
            self._state = {
                "status": "launching",
                "missionId": mission["id"],
                "nodeId": node_id,
                "missionName": mission["name"],
                "pid": 0,
                "runToken": run_token,
                "message": "正在拉起星际争霸 II...",
                "startedAt": int(time.time()),
                "lastOutcome": "",
            }

        t = threading.Thread(
            target=self._run_thread,
            args=(Path(sc2_root), mission, profile_snapshot, masks, node_id, start_vet_xp, run_token),
            daemon=True,
        )
        self._thread = t
        t.start()
        return self.snapshot()

    def _set_state(self, **kwargs: Any) -> None:
        with self._lock:
            self._state.update(kwargs)

    def _run_thread(
        self,
        sc2_root: Path,
        mission: dict[str, Any],
        profile: dict[str, Any],
        masks: dict[str, int],
        node_id: str,
        start_vet_xp: int,
        run_token: int,
    ) -> None:
        try:
            asyncio.run(self._run_async(sc2_root, mission, profile, masks, node_id, start_vet_xp, run_token))
        except Exception as exc:  # noqa: BLE001
            self._log("error", f"SC2 启动或控制异常: {exc}")
            self._set_state(status="failed", message=str(exc))

    async def _run_async(
        self,
        sc2_root: Path,
        mission: dict[str, Any],
        profile: dict[str, Any],
        masks: dict[str, int],
        node_id: str,
        start_vet_xp: int,
        run_token: int,
    ) -> None:
        import websockets
        from sc2_proto import common_pb2, sc2api_pb2

        map_path = sc2_root / "Maps" / mission["mapRelPath"]
        if not map_path.exists():
            raise FileNotFoundError(f"游戏目录缺少地图: {map_path}")

        exe = _latest_sc2_exe(sc2_root)
        port = _pick_free_port()
        tmp_dir = Path(tempfile.mkdtemp(prefix="elite_epoch_sc2_"))
        cwd = sc2_root / "Support64"
        if not cwd.is_dir():
            cwd = sc2_root

        display_mode = _preferred_display_mode()
        cmd = [
            str(exe),
            "-listen", "127.0.0.1",
            "-port", str(port),
            "-dataDir", str(sc2_root),
            "-tempDir", str(tmp_dir),
            "-displayMode", display_mode,
        ]
        self._log("info", f"拉起 SC2: {exe.name} (port={port}, displayMode={display_mode}) | 战区={mission['name']}")
        proc = subprocess.Popen(cmd, cwd=str(cwd))
        self._set_state(pid=proc.pid, message="等待 SC2 本地 API 就绪...")

        ws_url = f"ws://127.0.0.1:{port}/sc2api"
        ws = None
        deadline = time.monotonic() + 45.0
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"SC2 进程在握手前退出 (code={proc.returncode})")
            try:
                ws = await websockets.connect(ws_url, max_size=None, ping_interval=None, open_timeout=2.0)
                break
            except Exception:
                await asyncio.sleep(0.5)

        if ws is None:
            raise RuntimeError("连接 SC2 本地 API 超时（45秒）。")

        async def call_api(req: Any) -> Any:
            await ws.send(req.SerializeToString())
            raw = await ws.recv()
            resp = sc2api_pb2.Response()
            resp.ParseFromString(raw)
            return resp

        async def send_chat(message: str) -> None:
            req = sc2api_pb2.Request(
                action=sc2api_pb2.RequestAction(
                    actions=[
                        sc2api_pb2.Action(
                            action_chat=sc2api_pb2.ActionChat(
                                channel=sc2api_pb2.ActionChat.Broadcast,
                                message=message,
                            )
                        )
                    ]
                )
            )
            await call_api(req)

        outcome = "aborted"
        should_auto_quit = False
        try:
            race_map = {
                "terran": common_pb2.Terran,
                "zerg": common_pb2.Zerg,
                "protoss": common_pb2.Protoss,
            }
            race_enum = race_map.get(mission.get("race", "terran"), common_pb2.Terran)

            rel_map_path = str(Path(mission["mapRelPath"]))
            self._log("info", f"正在载入纯净地图: {rel_map_path}")
            create_resp = await call_api(
                sc2api_pb2.Request(
                    create_game=sc2api_pb2.RequestCreateGame(
                        local_map=sc2api_pb2.LocalMap(map_path=rel_map_path),
                        realtime=True,
                        disable_fog=False,
                        player_setup=[sc2api_pb2.PlayerSetup(type=sc2api_pb2.Participant)],
                    )
                )
            )
            if create_resp.error:
                raise RuntimeError(f"CreateGame 失败: {'; '.join(create_resp.error)}")
            if create_resp.create_game.HasField("error"):
                raise RuntimeError(
                    f"CreateGame 错误 ({create_resp.create_game.error}): {create_resp.create_game.error_details}"
                )

            join_resp = await call_api(
                sc2api_pb2.Request(
                    join_game=sc2api_pb2.RequestJoinGame(
                        race=race_enum,
                        options=sc2api_pb2.InterfaceOptions(raw=True, score=True),
                    )
                )
            )
            if join_resp.error:
                raise RuntimeError(f"JoinGame 失败: {'; '.join(join_resp.error)}")
            if join_resp.join_game.HasField("error"):
                raise RuntimeError(
                    f"JoinGame 错误 ({join_resp.join_game.error}): {join_resp.join_game.error_details}"
                )

            await call_api(sc2api_pb2.Request(observation=sc2api_pb2.RequestObservation()))
            self._set_state(status="running", message=f"战斗进行中：{mission['name']}")

            supply_cap = int(profile.get("effectiveSupplyCap", profile.get("supplyCap", 50)))
            diff_speed = int(profile.get("difficulty", 2)) * 10 + int(profile.get("gameSpeed", 4))
            cfg_cmd = (
                f"?EliteCfg {supply_cap} {masks['unitUnlock']} {masks['perkA']} {masks['perkB']} "
                f"{masks['regular']} {masks['relic']} {masks['mutator']} {masks.get('mech', 0)} "
                f"{masks.get('specialMechCode', 0)} {masks['contract']} {start_vet_xp} {diff_speed} "
                f"{run_token} {masks.get('allyBoost', 0)} {masks.get('threatLevel', 1)} "
                f"{masks.get('synergy', 0)} {masks.get('curse', 0)} {masks.get('doctrine', 0)} "
                f"{masks.get('forgedPack', 0)} {masks.get('metaPack', 0)} "
                f"{masks.get('drawbackPackA', 0)} {masks.get('drawbackPackB', 0)} "
                f"{masks.get('heroPack', 100000)} {masks.get('focusUnitMask', 0)} "
                f"{masks.get('forgedSpecMask', 0)} {masks.get('ascensionLevel', 0)} "
                f"{masks.get('squadComboMask', 0)} {masks.get('aiAllyMode', 1)}"
            )
            await send_chat(cfg_cmd)
            self._log("info", f"已下发双轨精锐配置: {cfg_cmd}")

            await asyncio.sleep(1.5)
            try:
                await send_chat(cfg_cmd)
            except Exception:
                pass

            # 轮询真战役胜负（通过 EndCampaignMission 写入的 MissionOutcome 判定；禁止在 in_game 阶段被 SC2API 虚假 player_result 误退）
            ignored_premature_result = False
            while True:
                if proc.poll() is not None:
                    break

                bank_now = _read_report_bank(run_token)
                if bank_now:
                    mo = int(bank_now.get("missionOutcome", 0))
                    if mo == 1:
                        outcome = "victory"
                        should_auto_quit = True
                        self._log("info", "检测到战役真正胜利 (MissionOutcome=1)，正在自动退出游戏返回 Web 控制台...")
                        break
                    if mo == 2:
                        outcome = "defeat"
                        should_auto_quit = True
                        self._log("info", "检测到战役战败 (MissionOutcome=2)，正在自动退出游戏返回 Web 控制台...")
                        break

                try:
                    obs_resp = await call_api(sc2api_pb2.Request(observation=sc2api_pb2.RequestObservation()))
                except Exception:
                    break

                if obs_resp.status in (sc2api_pb2.ended, sc2api_pb2.quit):
                    bank_end = _read_report_bank(run_token)
                    mission_outcome = int(bank_end.get("missionOutcome", 0)) if bank_end else -1
                    pr_list: list[str] = []
                    if obs_resp.observation and obs_resp.observation.player_result:
                        for pr in obs_resp.observation.player_result:
                            pr_list.append(f"p{pr.player_id}={pr.result}")
                    if mission_outcome == 1:
                        outcome = "victory"
                    elif mission_outcome == 2:
                        outcome = "defeat"
                    elif obs_resp.observation and obs_resp.observation.player_result:
                        for pr in obs_resp.observation.player_result:
                            if pr.player_id == 1:
                                if pr.result == sc2api_pb2.Victory:
                                    outcome = "victory"
                                elif pr.result == sc2api_pb2.Defeat:
                                    outcome = "defeat"
                                elif pr.result == sc2api_pb2.Tie:
                                    outcome = "tie"
                    game_loop = obs_resp.observation.game_loop if obs_resp.observation else -1
                    err_info = list(getattr(obs_resp, "error", []) or [])
                    should_auto_quit = True
                    self._log(
                        "info",
                        f"检测到对局状态结束 ({outcome}) [status={obs_resp.status}, gameLoop={game_loop}, "
                        f"missionOutcome={mission_outcome}, pr={pr_list}, errors={err_info}]，正在返回 Web 控制台...",
                    )
                    break

                if obs_resp.observation and obs_resp.observation.player_result and not ignored_premature_result:
                    ignored_premature_result = True
                    self._log("info", "忽略对局中阶段性目标引发的 SC2API 虚假 player_result，继续等待真正战役结算...")

                await asyncio.sleep(0.8)

            # 胜利/战败后延迟 1.2 秒确保 Bank 写完，随后直接发 Quit 跳过原版结算界面！
            if should_auto_quit:
                await asyncio.sleep(1.2)
                try:
                    await call_api(sc2api_pb2.Request(quit=sc2api_pb2.RequestQuit()))
                except Exception:
                    pass
        finally:
            try:
                await ws.close()
            except Exception:
                pass
            if should_auto_quit and proc.poll() is None:
                try:
                    proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    proc.terminate()

        await asyncio.sleep(0.5)
        report = _read_report_bank(run_token) or {
            "kills": 0,
            "losses": 0,
            "veterans": 0,
            "aces": 0,
            "elapsedSec": max(0, int(time.time()) - int(self._state.get("startedAt") or time.time())),
            "missionOutcome": 0,
        }
        if outcome == "aborted":
            mo_final = int(report.get("missionOutcome", 0))
            if mo_final == 1:
                outcome = "victory"
            elif mo_final == 2:
                outcome = "defeat"
        self._log(
            "info",
            f"战局结算 ({outcome}) | 击杀 {report['kills']} / 老兵晋升 {report['veterans']} / 王牌 {report['aces']} / 战损 {report['losses']}",
        )
        report["practice"] = 0 if node_id else 1
        self._on_finish(mission["id"], node_id, outcome, report)
        self._set_state(
            status="ended",
            pid=0,
            lastOutcome=outcome,
            message=f"上局已结束（{outcome}），已自动返回并结算军费。",
        )
