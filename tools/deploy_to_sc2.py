#!/usr/bin/env python3
"""一键将 Mods/EliteEpoch.SC2Mod 与 Maps/EliteEpoch 部署到本机 SC2 目录（仅写专属目录，零污染）。"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))

import sc2_site


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy EliteEpoch mod and maps to local SC2")
    parser.add_argument("--sc2-root", default="")
    args = parser.parse_args()

    sc2_root = args.sc2_root.strip() or sc2_site.detect_sc2(ROOT).get("path", "")
    if not sc2_root:
        print("[ERROR] 未探测到 SC2 目录，请传入 --sc2-root", file=sys.stderr)
        return 1

    res = sc2_site.sync_content_to_sc2(ROOT, sc2_root)
    print(f"[OK] 已部署到 {sc2_root}")
    print(f"     MOD: Mods/EliteEpoch.SC2Mod")
    print(f"     地图: {res['copiedMaps']} 张 ({res['content']['mapsReady']}/{res['content']['mapsTotal']} 就绪)")
    if res["content"]["missing"]:
        print(f"[WARN] 仍有缺失: {res['content']['missing']}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
