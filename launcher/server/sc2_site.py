"""星际争霸 II 安装探测与 MOD 内容完整性检查/同步。"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import zlib
from pathlib import Path
from typing import Any

import catalog
import datapath

UMOJ_MOD_NAMES: tuple[str, ...] = (
    "RevolutionOverdrive_Umojan.SC2Mod",
    "RevolutionOverdrive_Umojan.Raw.SC2Mod",
    "SCORE-Umojan.SC2Mod",
    "SCORE-HTXL.SC2Mod",
    "SCORE-Other.SC2Mod",
    "Zhelus.SC2Mod",
)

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


def _mpq_crypt_table() -> list[int]:
    seed = 0x00100001
    table = [0] * 0x500
    for i in range(256):
        idx = i
        for _ in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            t1 = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            t2 = seed & 0xFFFF
            table[idx] = t1 | t2
            idx += 0x100
    return table


_MPQ_CRYPT = _mpq_crypt_table()
_MPQ_HASH_TYPE = {"TABLE_OFFSET": 0, "HASH_A": 1, "HASH_B": 2, "TABLE": 3}


def _mpq_hash(name: str, hash_type: str) -> int:
    seed1 = 0x7FED7FED
    seed2 = 0xEEEEEEEE
    base = _MPQ_HASH_TYPE[hash_type] << 8
    for b in name.upper().encode("utf-8"):
        seed1 = (_MPQ_CRYPT[base + b] ^ (seed1 + seed2)) & 0xFFFFFFFF
        seed2 = (b + seed1 + seed2 + (seed2 << 5) + 3) & 0xFFFFFFFF
    return seed1


def _mpq_decrypt(data: bytes, key: int) -> bytes:
    seed1 = key & 0xFFFFFFFF
    seed2 = 0xEEEEEEEE
    out = bytearray(len(data))
    for i in range(0, len(data) - (len(data) % 4), 4):
        seed2 = (seed2 + _MPQ_CRYPT[0x400 + (seed1 & 0xFF)]) & 0xFFFFFFFF
        val = struct.unpack_from("<I", data, i)[0]
        plain = (val ^ (seed1 + seed2)) & 0xFFFFFFFF
        struct.pack_into("<I", out, i, plain)
        seed1 = (((~seed1 << 0x15) + 0x11111111) | (seed1 >> 0x0B)) & 0xFFFFFFFF
        seed2 = (plain + seed2 + (seed2 << 5) + 3) & 0xFFFFFFFF
    return bytes(out)


def _read_docinfo_bytes(map_path: Path) -> bytes:
    if map_path.is_dir():
        doc = map_path / "DocumentInfo"
        return doc.read_bytes() if doc.is_file() else b""
    if not map_path.is_file():
        return b""
    try:
        import mpyq
        arch = mpyq.MPQArchive(str(map_path))
        return arch.read_file(b"DocumentInfo") or b""
    except Exception:
        pass
    try:
        raw = map_path.read_bytes()
        offset = 0
        if raw[:4] == b"MPQ\x1b" and len(raw) >= 16:
            offset = struct.unpack_from("<I", raw, 8)[0]
        if raw[offset : offset + 4] != b"MPQ\x1a" or len(raw) < offset + 32:
            return b""
        _, _, fmt_ver, s_shift, ht_off, bt_off, ht_cnt, bt_cnt = struct.unpack_from(
            "<IIHHIIII", raw, offset + 4
        )
        if fmt_ver != 0:
            return b""
        ht_raw = _mpq_decrypt(raw[offset + ht_off : offset + ht_off + ht_cnt * 16], _mpq_hash("(hash table)", "TABLE"))
        bt_raw = _mpq_decrypt(raw[offset + bt_off : offset + bt_off + bt_cnt * 16], _mpq_hash("(block table)", "TABLE"))
        ha = _mpq_hash("DocumentInfo", "HASH_A")
        hb = _mpq_hash("DocumentInfo", "HASH_B")
        slot = _mpq_hash("DocumentInfo", "TABLE_OFFSET") & (ht_cnt - 1)
        block_idx = None
        for _ in range(ht_cnt):
            eh, eb, _, _, bidx = struct.unpack_from("<IIHHI", ht_raw, slot * 16)
            if bidx == 0xFFFFFFFF:
                break
            if eh == ha and eb == hb and bidx < bt_cnt:
                block_idx = bidx
                break
            slot = (slot + 1) & (ht_cnt - 1)
        if block_idx is None:
            return b""
        f_off, _, f_size, flags = struct.unpack_from("<IIII", bt_raw, block_idx * 16)
        if f_size == 0:
            return b""
        file_start = offset + f_off
        if not (flags & 0x00000200):
            return raw[file_start : file_start + f_size]
        sec_size = 512 << s_shift
        num_sec = (f_size + sec_size - 1) // sec_size
        sec_offs = struct.unpack_from(f"<{num_sec + 1}I", raw, file_start)
        out = bytearray()
        for i in range(num_sec):
            chunk = raw[file_start + sec_offs[i] : file_start + sec_offs[i + 1]]
            expected = min(sec_size, f_size - len(out))
            if len(chunk) < expected and len(chunk) >= 2 and chunk[0] == 2:
                out.extend(zlib.decompress(chunk[1:]))
            else:
                out.extend(chunk)
        return bytes(out)
    except Exception:
        return b""


def _uses_umojan_maps(maps_dir: Path) -> bool:
    if not maps_dir.is_dir():
        return False
    for p in maps_dir.glob("ee_wol_*.SC2Map"):
        if b"RevolutionOverdrive_Umojan.SC2Mod" in _read_docinfo_bytes(p):
            return True
    return False


def check_content(sc2_root_str: str) -> dict[str, Any]:
    if not sc2_root_str:
        return {
            "installed": False,
            "missing": ["未配置 SC2 目录"],
            "mapsReady": 0,
            "mapsTotal": len(catalog.MISSIONS),
            "umojanActive": False,
            "umojanModsReady": 0,
            "umojanModsTotal": len(UMOJ_MOD_NAMES),
        }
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
    umojan_present = [name for name in UMOJ_MOD_NAMES if (sc2_root / "Mods" / name).exists()]
    uses_umojan = _uses_umojan_maps(sc2_root / "Maps" / "EliteEpoch")
    if uses_umojan:
        for name in UMOJ_MOD_NAMES:
            if not (sc2_root / "Mods" / name).exists():
                missing.append(f"Mods/{name}")
    return {
        "installed": len(missing) == 0,
        "missing": missing,
        "mapsReady": ready_maps,
        "mapsTotal": len(catalog.MISSIONS),
        "umojanActive": uses_umojan,
        "umojanModsReady": len(umojan_present),
        "umojanModsTotal": len(UMOJ_MOD_NAMES),
    }


def _same_entry(src: Path, dst: Path) -> bool:
    if src.is_dir() and dst.is_dir():
        sfp = _dir_fingerprint(src)
        dfp = _dir_fingerprint(dst)
        return sfp[0] == dfp[0] and sfp[1] == dfp[1] and dfp[2] >= sfp[2] - 0.5
    if src.is_file() and dst.is_file():
        ss = src.stat()
        ds = dst.stat()
        return ss.st_size == ds.st_size and ds.st_mtime >= ss.st_mtime - 0.5
    return False


def sync_content_to_sc2(package_root: Path, sc2_root_str: str) -> dict[str, Any]:
    """将包内 Mods/EliteEpoch.SC2Mod、Maps/EliteEpoch 及（如存在）尤摩扬依赖 Mod 同步到 SC2 目录。"""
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

    for umod in UMOJ_MOD_NAMES:
        src_u = package_root / "Mods" / umod
        if not src_u.exists():
            continue
        dst_u = sc2_root / "Mods" / umod
        if _same_entry(src_u, dst_u):
            continue
        if dst_u.is_dir():
            shutil.rmtree(dst_u)
        elif dst_u.is_file():
            dst_u.unlink()
        dst_u.parent.mkdir(parents=True, exist_ok=True)
        if src_u.is_dir():
            shutil.copytree(src_u, dst_u)
        else:
            shutil.copy2(src_u, dst_u)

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
