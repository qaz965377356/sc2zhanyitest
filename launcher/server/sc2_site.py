"""星际争霸 II 安装探测与 MOD 内容完整性检查/同步。"""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

import catalog
import datapath

COMMON_PATHS = (
    "E:/wfzw/StarCraft II",
    "C:/Program Files (x86)/StarCraft II",
    "C:/Program Files/StarCraft II",
    "D:/StarCraft II",
    "E:/StarCraft II",
    "F:/StarCraft II",
    "D:/Games/StarCraft II",
    "E:/Games/StarCraft II",
)


def is_valid_sc2_root(root: Path) -> bool:
    try:
        return (root / "Versions").is_dir() or (root / "Support64" / "SC2Switcher_x64.exe").is_file()
    except OSError:
        return False


def sc2_version(root: Path) -> str | None:
    try:
        lines = (root / ".build.info").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    if len(lines) >= 2:
        headers = lines[0].split("|")
        values = lines[1].split("|")
        for idx, col in enumerate(headers):
            if col.split("!")[0].strip().lower() == "version" and idx < len(values):
                val = values[idx].strip()
                if val:
                    return val
    versions = root / "Versions"
    try:
        bases = sorted((p.name for p in versions.iterdir() if p.name.startswith("Base")), reverse=True)
        return bases[0][4:] if bases else None
    except OSError:
        return None


def _from_execute_info() -> Path | None:
    home = Path.home()
    for docs in (home / "Documents", home / "OneDrive" / "Documents"):
        f = docs / "StarCraft II" / "ExecuteInfo.txt"
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m = re.search(r"^\s*executable\s*=\s*(.+)$", text, re.MULTILINE)
        if not m:
            continue
        exe = Path(m.group(1).strip())
        for parent in [exe.parent, *exe.parents]:
            if is_valid_sc2_root(parent):
                return parent
    return None


def _saved_sc2_path(package_root: Path) -> str | None:
    cfg = datapath.config_dir(package_root) / "settings.json"
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
        val = str(data.get("sc2_root") or "").strip()
        return val or None
    except (OSError, ValueError):
        return None


def save_sc2_path(package_root: Path, sc2_path: str) -> None:
    cfg = datapath.config_dir(package_root) / "settings.json"
    data: dict[str, Any] = {}
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    data["sc2_root"] = sc2_path.strip()
    cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def detect_sc2(package_root: Path) -> dict[str, Any]:
    candidates: list[tuple[str, Path]] = []
    env = os.environ.get("SC2PATH", "").strip()
    if env:
        candidates.append(("环境变量 SC2PATH", Path(env)))
    saved = _saved_sc2_path(package_root)
    if saved:
        candidates.append(("已保存配置", Path(saved)))
    exe_info = _from_execute_info()
    if exe_info:
        candidates.append(("ExecuteInfo.txt", exe_info))
    for p in COMMON_PATHS:
        candidates.append(("常见路径", Path(p)))

    for source, path in candidates:
        if is_valid_sc2_root(path):
            return {
                "found": True,
                "path": str(path),
                "version": sc2_version(path) or "5.x",
                "source": source,
            }
    return {"found": False, "path": "", "version": "", "source": "未探测到"}


def check_content(sc2_root_str: str) -> dict[str, Any]:
    if not sc2_root_str:
        return {"installed": False, "missing": ["未配置 SC2 目录"], "mapsReady": 0, "mapsTotal": len(catalog.MISSIONS)}
    sc2_root = Path(sc2_root_str)
    missing: list[str] = []
    mod_galaxy = sc2_root / "Mods" / "EliteEpoch.SC2Mod" / "Base.SC2Data" / "EliteEpoch.galaxy"
    if not mod_galaxy.is_file():
        missing.append("Mods/EliteEpoch.SC2Mod")
    ready_maps = 0
    for m in catalog.MISSIONS:
        map_dir = sc2_root / "Maps" / m["mapRelPath"]
        if (map_dir / "MapScript.galaxy").is_file() or map_dir.is_file():
            ready_maps += 1
        else:
            missing.append(f"Maps/{m['mapRelPath']}")
    return {
        "installed": len(missing) == 0,
        "missing": missing,
        "mapsReady": ready_maps,
        "mapsTotal": len(catalog.MISSIONS),
    }


def sync_content_to_sc2(package_root: Path, sc2_root_str: str) -> dict[str, Any]:
    """将包内 Mods/EliteEpoch.SC2Mod 和 Maps/EliteEpoch 同步到 SC2 目录（仅写本 MOD 专属目录，零污染）。"""
    if not sc2_root_str:
        raise ValueError("尚未探测到星际争霸 II 目录")
    sc2_root = Path(sc2_root_str)
    if not is_valid_sc2_root(sc2_root):
        raise ValueError(f"无效的星际争霸 II 目录: {sc2_root}")

    src_mod = package_root / "Mods" / "EliteEpoch.SC2Mod"
    if not src_mod.is_dir():
        raise ValueError(f"包内缺少 Mod 目录: {src_mod}")
    dst_mod = sc2_root / "Mods" / "EliteEpoch.SC2Mod"
    if dst_mod.exists():
        shutil.rmtree(dst_mod)
    shutil.copytree(src_mod, dst_mod)

    src_maps = package_root / "Maps" / "EliteEpoch"
    copied_maps = 0
    if src_maps.is_dir():
        dst_maps = sc2_root / "Maps" / "EliteEpoch"
        if dst_maps.exists():
            shutil.rmtree(dst_maps)
        dst_maps.mkdir(parents=True, exist_ok=True)
        for item in src_maps.iterdir():
            target = dst_maps / item.name
            if item.is_dir():
                shutil.copytree(item, target)
                copied_maps += 1
            elif item.is_file():
                shutil.copy2(item, target)
                copied_maps += 1

    status = check_content(str(sc2_root))
    return {"ok": True, "copiedMaps": copied_maps, "content": status}


def _dir_fingerprint(root: Path) -> tuple[int, int, float]:
    """统计目录的文件数量、总字节数与最新 mtime，用于判断 Mods 是否需要自动同步。"""
    if not root.is_dir():
        return (0, 0, 0.0)
    count = 0
    total_size = 0
    max_mtime = 0.0
    for p in root.rglob("*"):
        if p.is_file():
            try:
                st = p.stat()
            except OSError:
                continue
            count += 1
            total_size += int(st.st_size)
            if st.st_mtime > max_mtime:
                max_mtime = float(st.st_mtime)
    return (count, total_size, max_mtime)


def sync_mod_if_needed(package_root: Path, sc2_root_str: str) -> dict[str, Any]:
    """启动关卡前检测游戏目录内 Mods/EliteEpoch.SC2Mod 是否陈旧，必要时自动增量同步。"""
    if not sc2_root_str:
        return {"synced": False, "reason": "no_sc2_root"}
    sc2_root = Path(sc2_root_str)
    src_mod = package_root / "Mods" / "EliteEpoch.SC2Mod"
    if not src_mod.is_dir():
        return {"synced": False, "reason": "no_src_mod"}
    dst_mod = sc2_root / "Mods" / "EliteEpoch.SC2Mod"

    src_fp = _dir_fingerprint(src_mod)
    dst_fp = _dir_fingerprint(dst_mod)
    if (
        dst_fp[0] == src_fp[0]
        and dst_fp[1] == src_fp[1]
        and dst_fp[2] >= src_fp[2] - 0.5
    ):
        return {"synced": False, "reason": "up_to_date"}

    try:
        if dst_mod.exists():
            shutil.rmtree(dst_mod)
        shutil.copytree(src_mod, dst_mod)
        return {"synced": True, "reason": "updated", "files": src_fp[0]}
    except PermissionError as exc:
        return {"synced": False, "locked": True, "reason": f"locked: {exc}"}
    except OSError as exc:
        return {"synced": False, "reason": f"error: {exc}"}
