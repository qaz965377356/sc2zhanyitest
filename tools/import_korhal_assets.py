#!/usr/bin/env python3
"""从《帝国之翼》WoMRoyalGuards.SC2Mod 导入经校验零缺贴图的克哈皇家卫队模型、贴图与图标。"""
from __future__ import annotations

import re
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))
sys.path.insert(0, str(ROOT / "tools"))

import extract_casc_maps as e
import sc2_site

DEFAULT_WOM_MOD = Path(r"E:\game\SC2战役\帝国之翼皇家兵工厂\WoMRoyalGuards.SC2Mod")
MOD_ROOT = ROOT / "Mods" / "EliteEpoch.SC2Mod"

BORROW_M3S = (
    r"Assets\Units\Terran\Marine\SonsOfKorhalMarine\SonsofKorhalMarine.m3",
    r"Assets\Units\Terran\Marine\RoyalGuard_ Warwolf.m3",
    r"Assets\Units\Terran\Medic\Medic_Mengsk_Coop.m3",
    r"Assets\Units\Terran\Incinerator\Incinerator.m3",
    r"Assets\Units\Terran\Goliath\Goliath_Mengsk_Coop.m3",
    r"Assets\Units\Terran\NightWolf\Banshee_Mengsk_RoyalGuard.m3",
    r"Assets\Portraits\Terran\Marine\Shadow_MarineMercenaryPortrait.m3",
)

BORROW_ICONS = (
    r"Assets\Textures\btn-unit-terran-SoKmarine.dds",
    r"Assets\Textures\btn-unit-terran-medic-mengsk-coop.dds",
    r"Assets\Textures\BTN_Incinerator.dds",
    r"Assets\Textures\btn-unit-terran-goliath-mengsk-coop.dds",
    r"Assets\Textures\btn-unit-terran-banshee-mengsk.dds",
)


def _load_base_casc_assets(sc2_root: Path) -> set[str]:
    casc = e.LocalSC2CASC(sc2_root)
    try:
        rd = casc.read_by_ckey(casc.root_ckey)
        hdr_ver = struct.unpack_from("<III", rd, 0)[1]
        pos = 12 + (8 if hdr_ver == 2 else 0)
        mi_off, _mi_cnt, _mi_sz, ck_off, ck_cnt, _fn_cnt, _ck_sz = struct.unpack_from("<7I", rd, pos)
        mis = [struct.unpack_from("<IIIII", rd, mi_off + i * 20) for i in range(3)]
        pkg_db = e.load_mar_db(rd, mis[0][3], mis[0][1])
        packages = {pidx: pname.replace("\\", "/").lower() for pname, pidx in pkg_db.enumerate_all()}
        fn_to_ck = [0]
        for i in range(ck_cnt):
            if struct.unpack_from("<I", rd, ck_off + i * 24)[0] & 0x80000000:
                fn_to_ck.append(i + 1)
        sdb = e.load_mar_db(rd, mis[1][3], mis[1][1])
        base_pkgs = {"mods/core.sc2mod/base.sc2assets", "mods/liberty.sc2mod/base.sc2assets"}
        out: set[str] = set()
        for rel, fidx in sdb.enumerate_all():
            if fidx >= len(fn_to_ck) - 1:
                continue
            low = rel.replace("\\", "/").lower()
            if not (low.endswith(".m3") or low.endswith(".dds")):
                continue
            for ci in range(fn_to_ck[fidx], fn_to_ck[fidx + 1]):
                if packages.get(struct.unpack_from("<I", rd, ck_off + ci * 24)[0] & 0x00FFFFFF, "") in base_pkgs:
                    out.add(low)
                    break
        return out
    finally:
        casc.close()


def main() -> int:
    if not DEFAULT_WOM_MOD.is_dir():
        raise FileNotFoundError(f"未找到帝国之翼 MOD 目录: {DEFAULT_WOM_MOD}")

    sc2_info = sc2_site.detect_sc2(ROOT)
    if not sc2_info.get("found"):
        raise FileNotFoundError("未探测到本地 SC2 客户端目录，无法校验 Core/Liberty 基础贴图")

    base_assets = _load_base_casc_assets(Path(sc2_info["path"]))
    to_copy: set[Path] = set()
    missing: list[tuple[str, str]] = []

    for rel in BORROW_M3S:
        src = DEFAULT_WOM_MOD / rel
        if not src.is_file():
            raise FileNotFoundError(f"缺少源模型: {src}")
        to_copy.add(Path(rel))
        raw = src.read_bytes()
        for m in re.findall(rb"[A-Za-z0-9_\\/\-\. ]+\.dds", raw, flags=re.I):
            d_rel = m.decode("ascii", errors="ignore")
            norm = d_rel.replace("\\", "/").lstrip("/").lower()
            if norm in base_assets:
                continue
            cand = DEFAULT_WOM_MOD / d_rel
            if cand.is_file():
                to_copy.add(cand.relative_to(DEFAULT_WOM_MOD))
            else:
                missing.append((rel, d_rel))

    for ic in BORROW_ICONS:
        cand = DEFAULT_WOM_MOD / ic
        if not cand.is_file():
            raise FileNotFoundError(f"缺少源图标: {cand}")
        to_copy.add(Path(ic))

    if missing:
        raise RuntimeError(f"检测到缺失贴图: {missing}")

    assets_dst = MOD_ROOT / "Assets"
    if assets_dst.exists():
        shutil.rmtree(assets_dst)

    total_bytes = 0
    for rel_path in sorted(to_copy):
        src_file = DEFAULT_WOM_MOD / rel_path
        dst_file = MOD_ROOT / rel_path
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        total_bytes += dst_file.stat().st_size

    print(f"[OK] 已导入 {len(to_copy)} 个克哈皇家卫队资源文件 ({total_bytes / (1024 * 1024):.2f} MB), 缺失贴图: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
