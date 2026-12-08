#!/usr/bin/env python3
"""从本地《尤摩扬狂潮 v1.30》压缩包导入 10 张自由之翼重制底图与所需 6 个尤摩扬依赖 Mod。"""
from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))

import catalog

UMOJ_MOD_NAMES: tuple[str, ...] = (
    "RevolutionOverdrive_Umojan.SC2Mod",
    "RevolutionOverdrive_Umojan.Raw.SC2Mod",
    "SCORE-Umojan.SC2Mod",
    "SCORE-HTXL.SC2Mod",
    "SCORE-Other.SC2Mod",
    "Zhelus.SC2Mod",
)


def decode_zip_name(raw_name: str) -> str:
    try:
        return raw_name.encode("cp437").decode("gb18030")
    except Exception:
        return raw_name


def find_default_zip() -> Path | None:
    dl = Path.home() / "Downloads"
    if not dl.is_dir():
        return None
    cands = sorted(dl.glob("*尤摩扬狂潮*.zip"))
    if cands:
        return cands[-1]
    cands = sorted(dl.glob("*RevolutionOverdrive*.zip"))
    return cands[-1] if cands else None


def verify_zip_contents(zip_path: Path) -> tuple[list[str], list[str]]:
    wol_maps = [m["vanillaFile"] for m in catalog.MISSIONS if m["campaignCode"] == "WoL"]
    missing_maps: list[str] = []
    missing_mods: list[str] = []
    with zipfile.ZipFile(zip_path) as zf:
        names = [decode_zip_name(info.filename) for info in zf.infolist()]
        name_set = set(names)
        for wf in wol_maps:
            prefix = f"Maps/Campaign/{wf}/MapScript.galaxy"
            if prefix not in name_set:
                missing_maps.append(wf)
        for mod_name in UMOJ_MOD_NAMES:
            exact = f"Mods/{mod_name}"
            dir_prefix = f"Mods/{mod_name}/"
            if exact not in name_set and not any(n.startswith(dir_prefix) for n in names):
                missing_mods.append(mod_name)
    return missing_maps, missing_mods


def import_from_zip(
    zip_path: Path,
    maps_only: bool = False,
    dry_run: bool = False,
    sc2_root: str = "",
) -> dict[str, int]:
    if not zip_path.is_file():
        raise FileNotFoundError(f"未找到尤摩扬狂潮压缩包: {zip_path}")

    missing_maps, missing_mods = verify_zip_contents(zip_path)
    if missing_maps:
        raise RuntimeError(f"压缩包缺少重制自由之翼地图: {missing_maps}")
    if not maps_only and missing_mods:
        raise RuntimeError(f"压缩包缺少依赖 Mod: {missing_mods}")

    wol_maps = {m["vanillaFile"] for m in catalog.MISSIONS if m["campaignCode"] == "WoL"}
    umojan_dir = ROOT / "umojan_maps"
    mods_dir = ROOT / "Mods"

    if dry_run:
        print(f"[DRY-RUN] 压缩包校验通过: {zip_path}")
        print(f"          可导入 WoL 重制地图: {len(wol_maps)} 张")
        print(f"          可导入尤摩扬依赖 Mod: {len(UMOJ_MOD_NAMES)} 项")
        return {"maps": len(wol_maps), "mods": len(UMOJ_MOD_NAMES), "files": 0}

    for wf in wol_maps:
        dst_map = umojan_dir / wf
        if dst_map.exists():
            shutil.rmtree(dst_map)
    if not maps_only:
        for mod_name in UMOJ_MOD_NAMES:
            dst_mod = mods_dir / mod_name
            if dst_mod.is_dir():
                shutil.rmtree(dst_mod)
            elif dst_mod.is_file():
                dst_mod.unlink()

    extracted_files = 0
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = decode_zip_name(info.filename).replace("\\", "/")
            if name.startswith("Maps/Campaign/"):
                parts = name.split("/", 3)
                if len(parts) == 4 and parts[2] in wol_maps:
                    rel = parts[3]
                    if ".." in Path(rel).parts:
                        continue
                    target = umojan_dir / parts[2] / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info, "r") as src, target.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted_files += 1
            elif not maps_only and name.startswith("Mods/"):
                parts = name.split("/", 2)
                mod_name = parts[1]
                if mod_name in UMOJ_MOD_NAMES:
                    if len(parts) == 2:
                        target = mods_dir / mod_name
                    else:
                        if ".." in Path(parts[2]).parts:
                            continue
                        target = mods_dir / mod_name / parts[2]
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info, "r") as src, target.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted_files += 1

    print(f"[OK] 已导入 {len(wol_maps)} 张重制 WoL 地图到 {umojan_dir}（共写入 {extracted_files} 个文件）")
    if not maps_only:
        print(f"[OK] 已导入 {len(UMOJ_MOD_NAMES)} 项尤摩扬依赖 Mod 到 {mods_dir}")

    if sc2_root.strip():
        sys.path.insert(0, str(ROOT / "launcher" / "server"))
        import sc2_site

        if not sc2_site.is_valid_sc2_root(Path(sc2_root)):
            raise ValueError(f"无效的 SC2 目录: {sc2_root}")
        res = sc2_site.sync_content_to_sc2(ROOT, sc2_root)
        print(f"[OK] 已同步到 SC2 目录: {sc2_root} (Maps: {res['content']['mapsReady']}/{res['content']['mapsTotal']}, UmojanMods: {res['content'].get('umojanModsReady', 0)}/{len(UMOJ_MOD_NAMES)})")

    return {"maps": len(wol_maps), "mods": 0 if maps_only else len(UMOJ_MOD_NAMES), "files": extracted_files}


def main() -> int:
    parser = argparse.ArgumentParser(description="Import reworked WoL maps & mods from 尤摩扬狂潮 v1.30 zip")
    parser.add_argument("--zip", dest="zip_path", default="", help="尤摩扬狂潮 v1.30 .zip 文件路径")
    parser.add_argument("--maps-only", action="store_true", help="仅解压 10 张重制 WoL 地图到 umojan_maps/，跳过 Mods")
    parser.add_argument("--dry-run", action="store_true", help="仅校验压缩包内清单，不解压")
    parser.add_argument("--sc2-root", default="", help="可选：导入后同步至指定 StarCraft II 目录")
    args = parser.parse_args()

    zpath = Path(args.zip_path).expanduser().resolve() if args.zip_path.strip() else find_default_zip()
    if zpath is None:
        print("[ERROR] 未指定 --zip 且 ~/Downloads 下未找到尤摩扬狂潮压缩包", file=sys.stderr)
        return 1
    import_from_zip(zpath, maps_only=args.maps_only, dry_run=args.dry_run, sc2_root=args.sc2_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
