#!/usr/bin/env python3
"""从 custom_assets/swarm/喵头嘤の奇妙战役-虫群之心-模型.SC2Mod 导入选定的 6 个模型及全部依赖贴图/图标。"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_MOD = ROOT / "custom_assets" / "swarm" / "喵头嘤の奇妙战役-虫群之心-模型.SC2Mod"
DST_MOD = ROOT / "Mods" / "EliteEpoch.SC2Mod"

PICKED_MODELS: list[tuple[str, str]] = [
    ("Assets/Units/Storm_Hero_Raynor_Ultimate.m3", "Assets/Units/Storm_Hero_Raynor_Ultimate.m3"),
    ("Assets/Units/Unit_BehemothAdvanced_Experimented .m3", "Assets/Units/EE_HeroHybrid.m3"),
    ("Assets/Units/Medic_BlackOps.m3", "Assets/Units/Medic_BlackOps.m3"),
    ("Assets/Units/Umojan_Gorka.m3", "Assets/Units/Umojan_Gorka.m3"),
    ("Assets/Units/Unit_BattlecruiserGiant.m3", "Assets/Units/Unit_BattlecruiserGiant.m3"),
    ("Assets/Units/Unit_Royal_Warhound.m3", "Assets/Units/Unit_Royal_Warhound.m3"),
]

EXTRA_ICONS: list[str] = [
    "Assets/Buttons/btn-unit-terran-goliath-umojan.dds",
    "Assets/Buttons/wireframe-terran-goliath-umojan.dds",
    "Assets/Buttons/btn-ability-mengsk-royalwarhound.dds",
]


def main() -> int:
    if not SRC_MOD.is_dir():
        raise FileNotFoundError(f"未找到源资产目录: {SRC_MOD}")

    src_index = {p.relative_to(SRC_MOD).as_posix().lower(): p for p in SRC_MOD.rglob("*") if p.is_file()}
    copied_m3 = 0
    copied_dds: set[str] = set()

    for src_rel, dst_rel in PICKED_MODELS:
        src_p = SRC_MOD / src_rel
        if not src_p.is_file():
            raise FileNotFoundError(f"缺少源模型: {src_p}")
        dst_p = DST_MOD / dst_rel
        dst_p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_p, dst_p)
        copied_m3 += 1

        raw = src_p.read_bytes()
        for m in re.findall(rb"[A-Za-z0-9_\\/\-\. ]+\.dds", raw, flags=re.I):
            norm = m.decode("ascii", errors="ignore").replace("\\", "/").lstrip("/").lower()
            src_tex = src_index.get(norm)
            if src_tex is not None:
                rel_exact = src_tex.relative_to(SRC_MOD).as_posix()
                dst_tex = DST_MOD / rel_exact
                dst_tex.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_tex, dst_tex)
                copied_dds.add(rel_exact)

    for ic_rel in EXTRA_ICONS:
        src_ic = src_index.get(ic_rel.lower())
        if src_ic is None:
            raise FileNotFoundError(f"缺少自定义图标: {ic_rel}")
        rel_exact = src_ic.relative_to(SRC_MOD).as_posix()
        dst_ic = DST_MOD / rel_exact
        dst_ic.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_ic, dst_ic)
        copied_dds.add(rel_exact)

    print(f"[OK] 已导入 {copied_m3} 个自定义 .m3 模型，以及 {len(copied_dds)} 个包内依赖 .dds 贴图/图标。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
