#!/usr/bin/env python3
"""构建可供弥音启动器直接导入的 Companion v1 (format 3) 发行包。"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))
import sc2_site

FORBIDDEN_DIRS = {".miyin-data", "__pycache__", ".git", ".pytest_cache"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".log", ".tmp"}


def _is_forbidden(rel: Path) -> bool:
    if any(part.casefold() in FORBIDDEN_DIRS for part in rel.parts):
        return True
    return rel.suffix.casefold() in FORBIDDEN_SUFFIXES


def assert_clean(out_dir: Path) -> None:
    bad = [p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*") if _is_forbidden(p.relative_to(out_dir))]
    if bad:
        raise RuntimeError(f"构建产物混入运行期垃圾文件 ({len(bad)} 项): {bad[:10]}")


def _copy_filtered(src: Path, dst: Path, exclude_top_names: set[str] | None = None) -> int:
    count = 0
    for item in src.rglob("*"):
        if not item.is_file():
            continue
        rel = item.relative_to(src)
        if exclude_top_names and rel.parts and rel.parts[0] in exclude_top_names:
            continue
        if _is_forbidden(rel):
            continue
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Miyin Companion v1 release package")
    parser.add_argument("--out", required=True, help="输出发行目录")
    parser.add_argument("--with-runtime", default="", help="可选：便携 Python 目录（复制至包内 Runtime/Python）")
    parser.add_argument(
        "--mode",
        choices=("full", "core", "umojan-pack"),
        default="full",
        help="full=全量单大包（含6个尤摩扬Mod）；core=轻量核心包（排除849MB尤摩扬Mod）；umojan-pack=仅打包6个尤摩扬依赖Mod",
    )
    parser.add_argument("--zip", action="store_true", help="同时生成同名 .zip 压缩包")
    parser.add_argument("--force", action="store_true", help="覆盖已有输出目录")
    args = parser.parse_args()

    out = Path(args.out).resolve()
    if out.exists():
        if not args.force:
            print(f"[ERROR] 输出目录已存在，请加 --force: {out}", file=sys.stderr)
            return 1
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    meta = json.loads((ROOT / "metadata.json").read_text(encoding="utf-8"))
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    if meta.get("miyin", {}).get("format") != 3:
        raise RuntimeError("metadata.json 必须为 miyin format 3")
    if "panel" not in pkg or "health" not in pkg["panel"]:
        raise RuntimeError("package.json 缺少 panel/health 定义")

    total = 0
    umoj_set = set(sc2_site.UMOJ_MOD_NAMES)

    if args.mode == "umojan-pack":
        src_mods = ROOT / "Mods"
        for mod_name in sc2_site.UMOJ_MOD_NAMES:
            src_m = src_mods / mod_name
            if not src_m.exists():
                raise FileNotFoundError(f"缺少尤摩扬依赖 Mod: {src_m}")
            dst_m = out / "Mods" / mod_name
            if src_m.is_dir():
                total += _copy_filtered(src_m, dst_m)
            else:
                dst_m.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_m, dst_m)
                total += 1
        (out / "README_UMOJ_PACK.txt").write_text(
            "《精锐纪元》尤摩扬狂潮依赖扩展包（一次性安装）\n"
            "========================================\n"
            "将本目录内 Mods/ 下的 6 个目录（RevolutionOverdrive_Umojan* / SCORE-* / Zhelus.SC2Mod）\n"
            "复制合并到星际争霸 II 安装目录的 Mods/ 文件夹，或与 core 核心包合并后即可游玩全部 35 关。\n",
            encoding="utf-8",
        )
        total += 1
    else:
        for f in ("metadata.json", "package.json", "开始游戏.cmd", "README.md"):
            shutil.copy2(ROOT / f, out / f)
            total += 1
        exclude_mods = umoj_set if args.mode == "core" else None
        for d in ("Mods", "Maps", "launcher"):
            src_d = ROOT / d
            if src_d.is_dir():
                total += _copy_filtered(src_d, out / d, exclude_top_names=exclude_mods if d == "Mods" else None)

        if args.mode == "core":
            (out / "尤摩扬扩展包安装说明.txt").write_text(
                "《精锐纪元》轻量核心包（core 模式，不含 849MB 尤摩扬依赖 Mod）\n"
                "==============================================================\n"
                "1. 若本机星际争霸 II\\Mods\\ 目录已安装过 6 个尤摩扬依赖 Mod：\n"
                "   RevolutionOverdrive_Umojan.SC2Mod / RevolutionOverdrive_Umojan.Raw.SC2Mod /\n"
                "   SCORE-Umojan.SC2Mod / SCORE-HTXL.SC2Mod / SCORE-Other.SC2Mod / Zhelus.SC2Mod\n"
                "   可直接覆盖更新本核心包，无需重复下载 849MB 扩展资源。\n"
                "2. 首次安装用户请额外下载一次性 `umojan-pack` 并解压至 SC2\\Mods\\。\n",
                encoding="utf-8",
            )
            total += 1

        if args.with_runtime:
            rt_src = Path(args.with_runtime).resolve()
            if not (rt_src / "python.exe").is_file():
                raise FileNotFoundError(f"便携 Python 目录无效（缺少 python.exe）: {rt_src}")
            total += _copy_filtered(rt_src, out / "Runtime" / "Python")

    assert_clean(out)
    print(f"[OK] 弥音发行包 ({args.mode}) 已生成: {out} (共 {total} 个文件)")

    if args.zip:
        zip_path = out.parent / f"{out.name}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for item in sorted(out.rglob("*")):
                if item.is_file():
                    zf.write(item, item.relative_to(out).as_posix())
        size_mb = zip_path.stat().st_size / (1024 * 1024)
        print(f"[OK] 压缩包已生成: {zip_path} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
