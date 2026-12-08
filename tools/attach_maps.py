#!/usr/bin/env python3
"""将 18 张跨战役底图（WoL×10 + HotS×4 + LotV×4）注入 EliteEpoch.SC2Mod 并打包为标准 MPQ 单文件 .SC2Map。"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))
sys.path.insert(0, str(ROOT / "tools"))

import catalog
import mpq_writer

MOD_DEP_LINE = "        <Value>file:Mods\\EliteEpoch.SC2Mod</Value>"


def _read_mpq_files(mpq_path: Path) -> tuple[dict[str, bytes], bytes]:
    import mpyq
    archive = mpyq.MPQArchive(str(mpq_path))
    offset = int(archive.header.get("offset") or 0)
    prefix = mpq_path.read_bytes()[:offset] if offset > 0 else b""

    raw_names = [f.decode("utf-8", errors="replace") for f in (archive.files or [])]
    dir_prefixes: set[str] = set()
    for name in raw_names:
        parts = name.replace("\\", "/").strip("/").split("/")
        for i in range(1, len(parts)):
            dir_prefixes.add("/".join(parts[:i]).casefold())

    files: dict[str, bytes] = {}
    for raw_b, name in zip(archive.files or [], raw_names):
        if name.startswith("(") and name.endswith(")"):
            continue
        norm_slash = name.replace("\\", "/").strip("/")
        if not norm_slash or norm_slash.casefold() in dir_prefixes:
            continue
        data = archive.read_file(raw_b)
        if data is None:
            continue
        mpq_name = norm_slash.replace("/", "\\")
        files[mpq_name] = data
    return files, prefix


def _patch_document_info(files: dict[str, bytes]) -> None:
    key = next((k for k in files if k.casefold() == "documentinfo"), None)
    if not key:
        raise FileNotFoundError("底图缺少 DocumentInfo")
    text = files[key].decode("utf-8", errors="replace")
    if "EliteEpoch.SC2Mod" not in text:
        if "</Dependencies>" not in text:
            raise ValueError("DocumentInfo 缺少 </Dependencies>")
        text = text.replace("</Dependencies>", f"{MOD_DEP_LINE}\n    </Dependencies>", 1)
        files[key] = text.encode("utf-8")


def _patch_document_header(files: dict[str, bytes]) -> None:
    """向 SC2 二进制 DocumentHeader (H2CS) 注入 file:Mods\\EliteEpoch.SC2Mod 依赖。"""
    import struct

    key = next((k for k in files if k.casefold() == "documentheader"), None)
    if not key:
        raise FileNotFoundError("底图缺少 DocumentHeader")
    raw = files[key]
    if raw[:4] != b"H2CS":
        raise ValueError(f"无效的 DocumentHeader 魔数: {raw[:4]!r}")
    dep_bytes = b"file:Mods\\EliteEpoch.SC2Mod\x00"
    if b"EliteEpoch.SC2Mod" in raw:
        return
    dep_cnt = struct.unpack_from("<I", raw, 44)[0]
    pos = 48
    for _ in range(dep_cnt):
        nul = raw.index(b"\x00", pos)
        pos = nul + 1
    updated = raw[:44] + struct.pack("<I", dep_cnt + 1) + raw[48:pos] + dep_bytes + raw[pos:]
    files[key] = updated


def _patch_map_script(files: dict[str, bytes], mission: dict | None = None, is_umojan: bool = False) -> None:
    key = next((k for k in files if k.casefold() == "mapscript.galaxy"), None)
    if not key:
        raise FileNotFoundError("底图缺少 MapScript.galaxy")
    text = files[key].decode("utf-8", errors="replace")

    if 'include "EliteEpoch"' not in text:
        if 'include "TriggerLibs/NativeLib"' in text:
            text = text.replace(
                'include "TriggerLibs/NativeLib"',
                'include "TriggerLibs/NativeLib"\ninclude "EliteEpoch"',
                1,
            )
        else:
            text = 'include "EliteEpoch"\n' + text

    if "EliteEpoch_Init();" not in text:
        pattern = re.compile(r"(void\s+InitLibs\s*\(\s*\)\s*\{[^}]*)(\})", re.MULTILINE | re.DOTALL)
        match = pattern.search(text)
        if not match:
            raise ValueError("MapScript.galaxy 未找到 InitLibs()")
        init_inject = "    EE_SetUmojanEdition(true);\n    EliteEpoch_Init();\n" if is_umojan else "    EliteEpoch_Init();\n"
        text = text[: match.start(2)] + init_inject + text[match.start(2) :]
    elif is_umojan and "EE_SetUmojanEdition(" not in text:
        text = text.replace("EliteEpoch_Init();", "EE_SetUmojanEdition(true);\n    EliteEpoch_Init();", 1)

    # 虫心关卡开局英雄替换：把 gv_kerrigan = UnitLastCreated() 挂钩替换为泰伦远征指挥官，并同步英雄面板引用
    if mission and mission.get("race") == "zerg":
        if "EE_ReplaceHeroWithTerran(" not in text:
            text = re.sub(
                r"\bgv_kerrigan\s*=\s*UnitLastCreated\(\s*\)\s*;",
                "gv_kerrigan = EE_ReplaceHeroWithTerran(UnitLastCreated());",
                text,
            )
            text = re.sub(
                r"libSwaC_gf_SetHeroPanelUnit\(\s*1\s*,\s*UnitLastCreated\(\s*\)\s*\)\s*;",
                "libSwaC_gf_SetHeroPanelUnit(1, gv_kerrigan);",
                text,
            )

    # 在全部战役真正的 EndCampaignMission 调用前挂钩 EE_RecordMissionOutcome，杜绝阶段目标空白引发误判胜负
    if "EE_RecordMissionOutcome(" not in text:
        text, v_cnt = re.subn(
            r"([ \t]*)(lib\w+_gf_EndCampaignMission\s*\([^;]*c_gameOverVictory\s*\)\s*;)",
            r"\1EE_RecordMissionOutcome(1);\n\1\2",
            text,
        )
        text, d_cnt = re.subn(
            r"([ \t]*)(lib\w+_gf_EndCampaignMission\s*\([^;]*c_gameOverDefeat\s*\)\s*;)",
            r"\1EE_RecordMissionOutcome(2);\n\1\2",
            text,
        )
        if v_cnt < 1 or d_cnt < 1:
            raise ValueError(f"MapScript.galaxy 未能完整挂钩 EndCampaignMission (victory={v_cnt}, defeat={d_cnt})")

    text = re.sub(r"(?<!EE_)\bObjectiveSetState\s*\(", "EE_ObjectiveSetState(", text)
    text = re.sub(r"(?<!EE_)\bObjectiveGetState\s*\(", "EE_ObjectiveGetState(", text)
    text = re.sub(
        r"\blibSwaC_gf_SetMissionObjectiveProgress2\s*\(([^\n;]+)\)\s*;",
        r"libSwaC_gf_SetMissionObjectiveProgressAdvanced(\1, false);",
        text,
    )

    files[key] = text.encode("utf-8")


def _verify_mpq(out_path: Path, expected: dict[str, bytes]) -> None:
    try:
        import mpyq
    except ImportError:
        import sc2_site
        raw = out_path.read_bytes()
        assert b"MPQ\x1a" in raw[:1024] and len(raw) > 1024, f"无效的 MPQ 头部: {out_path.name}"
        doc = sc2_site._read_docinfo_bytes(out_path)
        assert b"EliteEpoch.SC2Mod" in doc, f"MPQ DocumentInfo 回读校验失败: {out_path.name}"
        return
    arch = mpyq.MPQArchive(str(out_path))
    for check_name in ("DocumentInfo", "MapScript.galaxy", "MapInfo"):
        key = next((k for k in expected if k.casefold() == check_name.casefold()), None)
        if key:
            got = arch.read_file(key.encode("utf-8"))
            assert got == expected[key], f"MPQ 回读校验失败: {out_path.name} -> {key}"


def _read_dir_files(map_dir: Path) -> tuple[dict[str, bytes], bytes]:
    files: dict[str, bytes] = {}
    for p in map_dir.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() in {".bak", ".tmp"} or p.name in {".DS_Store", "Thumbs.db"}:
            continue
        rel = p.relative_to(map_dir).as_posix().replace("/", "\\")
        files[rel] = p.read_bytes()
    return files, b""


def _decode_zip_name(raw_name: str) -> str:
    try:
        return raw_name.encode("cp437").decode("gb18030")
    except Exception:
        return raw_name


def _read_zip_map_files(zip_path: Path, map_folder_name: str) -> tuple[dict[str, bytes], bytes]:
    prefix = f"Maps/Campaign/{map_folder_name}/"
    files: dict[str, bytes] = {}
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = _decode_zip_name(info.filename).replace("\\", "/")
            if name.startswith(prefix):
                rel = name[len(prefix) :].replace("/", "\\")
                if rel:
                    files[rel] = zf.read(info)
    if not files:
        raise FileNotFoundError(f"压缩包中未找到地图目录: {prefix} ({zip_path})")
    return files, b""


def attach_all(
    sc2_root: Path,
    vanilla_dir: Path | None = None,
    umojan_dir: Path | None = None,
    umojan_zip: Path | None = None,
    only_umojan: bool = False,
) -> int:
    maps_root = sc2_root / "Maps"
    ee_maps_dir = ROOT / "Maps" / "EliteEpoch"
    ee_maps_dir.mkdir(parents=True, exist_ok=True)
    expected_names = {Path(m["mapRelPath"]).name for m in catalog.MISSIONS}
    for old_item in ee_maps_dir.iterdir():
        if old_item.name not in expected_names:
            if old_item.is_dir():
                shutil.rmtree(old_item)
            elif old_item.is_file():
                old_item.unlink()

    if umojan_dir is None and umojan_zip is None and (ROOT / "umojan_maps").is_dir():
        umojan_dir = ROOT / "umojan_maps"

    built_count = 0
    for mission in catalog.MISSIONS:
        want_umojan = mission.get("mapEdition") == "umojan"
        if only_umojan and not want_umojan:
            continue

        dst = ROOT / "Maps" / mission["mapRelPath"]
        is_umojan = False
        files: dict[str, bytes]
        prefix: bytes

        if want_umojan and umojan_zip is not None and umojan_zip.is_file():
            files, prefix = _read_zip_map_files(umojan_zip, mission["vanillaFile"])
            is_umojan = True
        elif want_umojan and umojan_dir is not None and (umojan_dir / mission["vanillaFile"]).exists():
            src = umojan_dir / mission["vanillaFile"]
            files, prefix = _read_dir_files(src) if src.is_dir() else _read_mpq_files(src)
            is_umojan = True
        else:
            if vanilla_dir is not None:
                src = vanilla_dir / mission["vanillaFile"]
            else:
                src = maps_root / mission["sourceRelPath"]
            if not src.exists():
                raise FileNotFoundError(f"未找到底图源: {src}")
            files, prefix = _read_dir_files(src) if src.is_dir() else _read_mpq_files(src)

        if dst.is_dir():
            shutil.rmtree(dst)
        elif dst.is_file():
            dst.unlink()

        _patch_document_info(files)
        _patch_document_header(files)
        _patch_map_script(files, mission=mission, is_umojan=is_umojan)
        mpq_writer.write_mpq(dst, files, prefix_bytes=prefix)
        _verify_mpq(dst, files)
        size_mb = dst.stat().st_size / (1024 * 1024)
        tag = "[尤摩扬重制]" if is_umojan else "[原版纯净]"
        print(f"[OK] {tag} {mission['campaign']} · {mission['name']} -> {dst.name} ({len(files)} files, {size_mb:.2f} MB)")
        built_count += 1
    return built_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 35 single-file MPQ maps attached with EliteEpoch.SC2Mod")
    parser.add_argument("--sc2-root", default=r"E:\wfzw\StarCraft II")
    parser.add_argument("--vanilla-dir", default="", help="可选：存放原版官方战役地图的目录")
    parser.add_argument("--umojan-dir", default="", help="可选：存放尤摩扬重制 WoL 地图目录（默认自动探测 umojan_maps/）")
    parser.add_argument("--umojan-zip", default="", help="可选：直接从尤摩扬狂潮 .zip 读取 27 张重制 WoL 地图")
    parser.add_argument("--only-umojan", action="store_true", help="仅打包 27 张尤摩扬重制自由之翼地图（跳过虫心/虚空）")
    args = parser.parse_args()
    vdir = Path(args.vanilla_dir) if args.vanilla_dir.strip() else None
    udir = Path(args.umojan_dir) if args.umojan_dir.strip() else None
    uzip = Path(args.umojan_zip).expanduser().resolve() if args.umojan_zip.strip() else None
    built = attach_all(Path(args.sc2_root), vanilla_dir=vdir, umojan_dir=udir, umojan_zip=uzip, only_umojan=args.only_umojan)
    print(f"\n[DONE] 共打包 {built} 张战役地图为暴雪标准 MPQ 单文件并校验通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
