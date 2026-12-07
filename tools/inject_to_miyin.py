#!/usr/bin/env python3
"""将打包好的《精锐纪元》发行包直接注入本地弥音启动器 (E:\\wfzw\\miyin_launcher_data)。"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import time
from pathlib import Path
from typing import Any


def _validate_pkg(pkg_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    meta_path = pkg_dir / "metadata.json"
    pkg_json_path = pkg_dir / "package.json"
    maps_dir = pkg_dir / "Maps" / "EliteEpoch"
    mod_dir = pkg_dir / "Mods" / "EliteEpoch.SC2Mod"
    py_exe = pkg_dir / "Runtime" / "Python" / "python.exe"

    for req in (meta_path, pkg_json_path, maps_dir, mod_dir, py_exe):
        if not req.exists():
            raise FileNotFoundError(f"源发行包缺少必要路径: {req}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    pkg_manifest = json.loads(pkg_json_path.read_text(encoding="utf-8"))
    return meta, pkg_manifest


def _sync_campaign_dir(src_pkg: Path, dst_dir: Path) -> int:
    """将发行包内容同步到目标战役目录，保留已有 .miyin-data 存档与配置目录。"""
    dst_dir.mkdir(parents=True, exist_ok=True)
    for item in list(dst_dir.iterdir()):
        if item.name == ".miyin-data":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

    for item in src_pkg.iterdir():
        if item.name == ".miyin-data":
            continue
        target = dst_dir / item.name
        if item.is_dir():
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)

    total_bytes = 0
    for p in dst_dir.rglob("*"):
        if ".miyin-data" in p.parts:
            continue
        if p.is_file():
            total_bytes += int(p.stat().st_size)
    return total_bytes


def _build_variant_entry(
    dst_dir: Path,
    meta: dict[str, Any],
    size_bytes: int,
    source_name: str,
) -> dict[str, Any]:
    maps_dir = dst_dir / "Maps" / "EliteEpoch"
    map_files = sorted(maps_dir.glob("*.SC2Map"), key=lambda p: p.name.lower())
    payloads: list[dict[str, Any]] = []
    for mp in map_files:
        rel = f"Maps/EliteEpoch/{mp.name}"
        payloads.append({
            "source": rel,
            "target": {"kind": "mirror", "path": rel},
            "expanded": False,
            "is_mod": False,
        })

    payloads.append({
        "source": "Mods/EliteEpoch.SC2Mod",
        "target": {"kind": "mod", "name": "EliteEpoch.SC2Mod"},
        "expanded": True,
        "is_mod": True,
    })

    miyin_meta = meta.get("miyin") or {}
    return {
        "id": "精锐纪元",
        "name": str(meta.get("name") or "精锐纪元"),
        "author": str(meta.get("author") or "EliteEpoch Dev"),
        "version": str(meta.get("version") or "0.3.1"),
        "description": str(meta.get("description") or ""),
        "format": "miyin",
        "imported_at": int(time.time()),
        "source": source_name,
        "map_count": len(map_files),
        "mod_count": 1,
        "size_bytes": size_bytes,
        "target_sub": None,
        "cover": None,
        "tags": list(miyin_meta.get("tags") or ["战役", "控制面板", "精锐改造"]),
        "registration_id": str(meta.get("id") or "elite-epoch"),
        "kind": "campaign",
        "payloads": payloads,
        "overrides": [],
        "main_map": None,
        "mounted_mods": None,
        "doc": None,
        "declared_mods": ["EliteEpoch.SC2Mod"],
        "companion": {
            "version": int((miyin_meta.get("companion") or {}).get("version") or 1),
            "manifest": str((miyin_meta.get("companion") or {}).get("manifest") or "package.json"),
            "panel": True,
        },
    }


def inject(pkg_dir: Path, miyin_data: Path) -> dict[str, Any]:
    meta, _ = _validate_pkg(pkg_dir)
    lib_path = miyin_data / "library.json"
    if not lib_path.is_file():
        raise FileNotFoundError(f"未找到弥音仓库索引: {lib_path}")

    lib = json.loads(lib_path.read_text(encoding="utf-8"))
    if lib.get("version") != 2 or "slots" not in lib or "custom" not in lib["slots"]:
        raise ValueError(f"library.json 结构非预期的 version=2 custom 槽位: {lib.get('version')}")

    dst_dir = miyin_data / "campaigns" / "custom" / "精锐纪元"
    size_bytes = _sync_campaign_dir(pkg_dir, dst_dir)

    source_name = f"{pkg_dir.name}.zip"
    entry = _build_variant_entry(dst_dir, meta, size_bytes, source_name)

    bak_path = miyin_data / "library.json.ee.bak"
    shutil.copy2(lib_path, bak_path)

    variants = list(lib["slots"]["custom"].get("variants") or [])
    variants = [v for v in variants if v.get("id") != "精锐纪元" and v.get("registration_id") != "elite-epoch"]
    variants.insert(0, entry)
    lib["slots"]["custom"]["variants"] = variants

    tmp_path = miyin_data / f"library.json.tmp.{os.getpid()}"
    tmp_path.write_text(json.dumps(lib, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_path, lib_path)
    return entry


def main() -> int:
    parser = argparse.ArgumentParser(description="将《精锐纪元》注入本地弥音启动器")
    parser.add_argument("--pkg", default=str(Path(__file__).resolve().parents[2] / "elite-epoch-dist" / "精锐纪元-0.3.1"))
    parser.add_argument("--miyin-data", default=r"E:\wfzw\miyin_launcher_data")
    args = parser.parse_args()

    pkg_dir = Path(args.pkg).resolve()
    miyin_data = Path(args.miyin_data).resolve()
    entry = inject(pkg_dir, miyin_data)
    print(f"[OK] 已注入弥音自定义战役: {miyin_data / 'campaigns' / 'custom' / '精锐纪元'}")
    print(f"     id={entry['id']} version={entry['version']} maps={entry['map_count']} mods={entry['mod_count']} size={entry['size_bytes']} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
