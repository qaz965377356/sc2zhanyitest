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


def _copy_filtered(src: Path, dst: Path) -> int:
    count = 0
    for item in src.rglob("*"):
        if not item.is_file():
            continue
        rel = item.relative_to(src)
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
    for f in ("metadata.json", "package.json", "开始游戏.cmd", "README.md"):
        shutil.copy2(ROOT / f, out / f)
        total += 1
    for d in ("Mods", "Maps", "launcher"):
        src_d = ROOT / d
        if src_d.is_dir():
            total += _copy_filtered(src_d, out / d)

    if args.with_runtime:
        rt_src = Path(args.with_runtime).resolve()
        if not (rt_src / "python.exe").is_file():
            raise FileNotFoundError(f"便携 Python 目录无效（缺少 python.exe）: {rt_src}")
        total += _copy_filtered(rt_src, out / "Runtime" / "Python")

    assert_clean(out)
    print(f"[OK] 弥音发行包已生成: {out} (共 {total} 个文件)")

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
