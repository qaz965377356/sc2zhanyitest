#!/usr/bin/env python3
"""《精锐纪元》v0.3.1 端到端自动化门禁：含暴雪原生 natives.galaxy 核验、18关纯净 MPQ、统一刷新池与每图随机 BUFF/机制校验。"""
from __future__ import annotations

import json
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "launcher" / "server"))
sys.path.insert(0, str(ROOT / "tools"))

import catalog
import sc2_site


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _http_json(url: str, method: str = "GET", body: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def _split_top_args(s: str) -> list[str]:
    if not s.strip():
        return []
    args, cur, d, in_s, esc = [], [], 0, False, False
    for ch in s:
        if esc:
            cur.append(ch)
            esc = False
            continue
        if ch == "\\" and in_s:
            cur.append(ch)
            esc = True
            continue
        if ch == '"':
            in_s = not in_s
            cur.append(ch)
            continue
        if not in_s:
            if ch == "(":
                d += 1
            elif ch == ")":
                d -= 1
            elif ch == "," and d == 0:
                args.append("".join(cur).strip())
                cur = []
                continue
        cur.append(ch)
    if cur:
        args.append("".join(cur).strip())
    return args


def _check_galaxy_against_blizzard_natives(code_only: str) -> None:
    """若本机可探测到 SC2，直接从 CASC 加载 natives.galaxy & NativeLib.galaxy 校验函数名和参数个数。"""
    sc2_info = sc2_site.detect_sc2(ROOT)
    if not sc2_info.get("found"):
        return
    import extract_casc_maps as e

    casc = e.LocalSC2CASC(Path(sc2_info["path"]))
    try:
        rd = casc.read_by_ckey(casc.root_ckey)
        hdr_ver = struct.unpack_from("<III", rd, 0)[1]
        pos = 12 + (8 if hdr_ver == 2 else 0)
        mi_off, _mi_cnt, _mi_sz, ck_off, ck_cnt, _fn_cnt, _ck_sz = struct.unpack_from("<7I", rd, pos)
        mis = [struct.unpack_from("<IIIII", rd, mi_off + i * 20) for i in range(3)]
        fn_to_ck = [0]
        for i in range(ck_cnt):
            if struct.unpack_from("<I", rd, ck_off + i * 24)[0] & 0x80000000:
                fn_to_ck.append(i + 1)
        sdb = e.load_mar_db(rd, mis[1][3], mis[1][1])

        all_defs = ""
        for rel, fidx in sdb.enumerate_all():
            rl = rel.lower().replace("\\", "/")
            if rl.endswith(".galaxy") and ("natives" in rl or "nativelib" in rl):
                if fidx < len(fn_to_ck) - 1:
                    for ci in range(fn_to_ck[fidx], fn_to_ck[fidx + 1]):
                        blob = casc.read_by_ckey(rd[ck_off + ci * 24 + 4 : ck_off + ci * 24 + 20])
                        if blob:
                            all_defs += "\n" + blob.decode("utf-8", errors="replace")
    finally:
        casc.close()

    fn_sigs: dict[str, tuple[str, int]] = {}
    for m in re.finditer(r"^\s*(?:native\s+)?(?:static\s+)?(\w+)\s+([A-Za-z_]\w*)\s*\(([^)]*)\)\s*;", all_defs, re.M):
        args = [a.strip() for a in m.group(3).split(",") if a.strip()]
        fn_sigs[m.group(2)] = (m.group(1), len(args))
    for m in re.finditer(r"^\s*(?:static\s+)?(\w+)\s+(libNtve_[A-Za-z0-9_]+)\s*\(([^)]*)\)\s*(?:\{|;)", all_defs, re.M):
        args = [a.strip() for a in m.group(3).split(",") if a.strip()]
        fn_sigs[m.group(2)] = (m.group(1), len(args))

    own_fns = set(re.findall(r"^\s*(?:static\s+)?(?:void|bool|int|fixed|string|unit|point)\s+([A-Za-z_]\w*)\s*\(", code_only, re.M))
    kw = {"if", "while", "for", "return", "else"}
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\(", code_only):
        name = m.group(1)
        if name in kw or name in own_fns:
            continue
        p = m.end()
        d, in_s, esc = 1, False, False
        i = p
        while i < len(code_only) and d > 0:
            ch = code_only[i]
            if esc:
                esc = False
            elif ch == "\\" and in_s:
                esc = True
            elif ch == '"':
                in_s = not in_s
            elif not in_s:
                if ch == "(":
                    d += 1
                elif ch == ")":
                    d -= 1
            i += 1
        n_args = len(_split_top_args(code_only[p : i - 1]))
        assert name in fn_sigs, f"EliteEpoch.galaxy 调用了不存在的暴雪原生函数: {name}()"
        exp_n = fn_sigs[name][1]
        assert n_args == exp_n, f"EliteEpoch.galaxy 调用 {name}() 参数数量错误: got {n_args}, expected {exp_n}"


def _check_galaxy_c89(galaxy_text: str) -> None:
    """静态检查 EliteEpoch.galaxy 是否存在违反 SC2 C89、括号平衡或单遍编译规则的语法。"""
    code_only = "\n".join(re.sub(r"//.*$", "", ln) for ln in galaxy_text.splitlines())
    code_nostr = re.sub(r'"(?:\\.|[^"\\])*"', '""', code_only)
    assert not re.search(r"(?<![+-])(\+\+|--)(?![+-])", code_nostr), "Galaxy 禁用 ++ / -- 运算符"
    assert not re.search(r"\bswitch\s*\(", code_nostr), "Galaxy 禁用 switch 语句"
    assert not re.search(r"\bfor\s*\(\s*(?:int|string|bool|fixed|unit)\b", code_nostr), "Galaxy 禁用 for 内联声明"
    assert "UnitGroupLoopBegin(" not in code_nostr, "禁止使用不可重入的 UnitGroupLoopBegin，请改用 UnitGroupCount/UnitGroupUnit"
    assert code_nostr.count("(") == code_nostr.count(")"), "Galaxy 圆括号 () 不平衡"
    assert code_nostr.count("[") == code_nostr.count("]"), "Galaxy 方括号 [] 不平衡"

    type_decl_re = re.compile(
        r"^(?:int|fixed|bool|string|unit|unitgroup|point|trigger|bank|region|color)(?:\s*\[\s*\d+\s*\])?\s+[A-Za-z_]\w*\s*(?:=|;)"
    )
    fn_head_re = re.compile(r"^(?:static\s+)?(?:void|bool|int|fixed|string|unit|point)\s+[A-Za-z_]\w*\s*\(.*\)\s*\{$")
    in_fn = False
    depth = 0
    seen_stmt = False
    for lineno, raw_line in enumerate(code_nostr.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if not in_fn:
            if fn_head_re.match(line):
                in_fn = True
                depth = 1
                seen_stmt = False
            else:
                depth += line.count("{") - line.count("}")
                assert depth == 0, f"Galaxy 顶层第 {lineno} 行括号不平衡 (depth={depth}): {line}"
            continue
        assert not (depth > 0 and fn_head_re.match(line)), f"Galaxy 第 {lineno} 行前一个函数缺少闭合 }}: {line}"
        opens = line.count("{")
        closes = line.count("}")
        if type_decl_re.match(line):
            assert depth == 1, f"Galaxy C89 违规：第 {lineno} 行禁止在嵌套块内声明局部变量 (depth={depth}): {line}"
            assert not seen_stmt, f"Galaxy C89 违规：第 {lineno} 行在可执行语句之后声明局部变量: {line}"
        elif not (depth == 1 and line == "}"):
            seen_stmt = True
        depth += opens - closes
        assert depth >= 0, f"Galaxy 第 {lineno} 行出现多余闭合 }}"
        if depth <= 0:
            in_fn = False
            depth = 0
    assert depth == 0, f"Galaxy 文件末尾括号未闭合 (depth={depth})"

    ee_defs: dict[str, int] = {}
    for m in re.finditer(r"^\s*(?:static\s+)?(?:void|bool|int|fixed|string|unit|point)\s+(EE_[A-Za-z0-9_]+)\s*\([^)]*\)\s*(?:\{|;)", code_nostr, re.M):
        ee_defs.setdefault(m.group(1), code_nostr[:m.start()].count("\n") + 1)
    for m in re.finditer(r"\b(EE_[A-Za-z0-9_]+)\s*\(", code_nostr):
        fn = m.group(1)
        call_ln = code_nostr[:m.start()].count("\n") + 1
        assert fn not in ee_defs or call_ln >= ee_defs[fn], f"Galaxy 单遍编译违规：第 {call_ln} 行调用 {fn}() 早于其首次声明/定义 (第 {ee_defs[fn]} 行)"

    _check_galaxy_against_blizzard_natives(code_only)


def check_mod_and_manifests() -> None:
    meta = json.loads((ROOT / "metadata.json").read_text(encoding="utf-8"))
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert meta["version"] == "0.3.1"
    assert meta["miyin"]["format"] == 3
    assert meta["miyin"]["companion"]["version"] == 1
    assert pkg["panel"]["health"]["path"] == "/api/health"

    mod = ROOT / "Mods" / "EliteEpoch.SC2Mod"
    for xml_file in (
        mod / "ComponentList.SC2Components",
        mod / "DocumentInfo",
        mod / "Base.SC2Data" / "GameData" / "AbilData.xml",
        mod / "Base.SC2Data" / "GameData" / "EffectData.xml",
        mod / "Base.SC2Data" / "GameData" / "UnitData.xml",
        mod / "Base.SC2Data" / "GameData" / "ActorData.xml",
        mod / "Base.SC2Data" / "GameData" / "ModelData.xml",
        mod / "Base.SC2Data" / "GameData" / "ButtonData.xml",
        mod / "Base.SC2Data" / "GameData" / "BehaviorData.xml",
        mod / "Base.SC2Data" / "GameData" / "RequirementData.xml",
        mod / "Base.SC2Data" / "GameData" / "RequirementNodeData.xml",
        mod / "Base.SC2Data" / "UI" / "Layout" / "DescIndex.SC2Layout",
        mod / "Base.SC2Data" / "UI" / "Layout" / "EE_UnitStatus_Rank.SC2Layout",
    ):
        ET.parse(xml_file)

    comp_txt = (mod / "ComponentList.SC2Components").read_text(encoding="utf-8")
    assert "UI/Layout/DescIndex.SC2Layout" in comp_txt, "ComponentList.SC2Components 缺少 DescIndex.SC2Layout 注册"

    unit_root = ET.parse(mod / "Base.SC2Data" / "GameData" / "UnitData.xml").getroot()
    actor_root = ET.parse(mod / "Base.SC2Data" / "GameData" / "ActorData.xml").getroot()
    model_root = ET.parse(mod / "Base.SC2Data" / "GameData" / "ModelData.xml").getroot()
    button_root = ET.parse(mod / "Base.SC2Data" / "GameData" / "ButtonData.xml").getroot()
    behavior_root = ET.parse(mod / "Base.SC2Data" / "GameData" / "BehaviorData.xml").getroot()

    allowed_actor_parents = {
        "GenericUnitStandard",
        "GenericUnitBase",
        "GenericUnitMorph",
        "GenericUnitMinimal",
        "TerranBuilding",
        "TerranBuildingEx",
    }
    allowed_model_parents = {
        "Unit",
        "Building",
        "BuildingDeath",
        "UnitDeath",
        "Portrait",
        "LaunchFX",
        "ImpactFX",
        "MissileFX",
        "PersistentSpellFX",
    }

    actor_models: dict[str, str] = {}
    all_dds_refs: set[str] = set()
    for act in actor_root.findall("CActorUnit"):
        aid = act.attrib.get("id", "")
        par = act.attrib.get("parent")
        if par is not None:
            assert par in allowed_actor_parents, f"ActorData.xml 中 {aid} 使用了非 default=\"1\" 的 parent=\"{par}\"（会导致游戏内变球）"
        uname = act.attrib.get("unitName")
        if uname:
            mdl_el = act.find("Model")
            assert mdl_el is not None and mdl_el.attrib.get("value"), f"ActorData.xml 中 {uname} 缺少显式 <Model>"
            actor_models[uname] = mdl_el.attrib["value"]
        for tag_name in ("UnitIcon", "HeroIcon", "LifeArmorIcon"):
            el = act.find(tag_name)
            if el is not None and el.attrib.get("value"):
                all_dds_refs.add(el.attrib["value"])
        for tag_name in ("GroupIcon", "Wireframe"):
            parent_el = act.find(tag_name)
            if parent_el is not None:
                img_el = parent_el.find("Image")
                if img_el is not None and img_el.attrib.get("value"):
                    all_dds_refs.add(img_el.attrib["value"])

    for btn in button_root.findall("CButton"):
        ic = btn.find("Icon")
        if ic is not None and ic.attrib.get("value"):
            all_dds_refs.add(ic.attrib["value"])
    layout_txt = (mod / "Base.SC2Data" / "UI" / "Layout" / "EE_UnitStatus_Rank.SC2Layout").read_text(encoding="utf-8")
    for tex_m in re.findall(r"Assets[/\\][^\"']+\.dds", layout_txt, flags=re.I):
        all_dds_refs.add(tex_m)

    model_m3s: dict[str, str] = {}
    for mdl in model_root.findall("CModel"):
        mid = mdl.attrib.get("id", "")
        par = mdl.attrib.get("parent")
        if par is not None:
            assert par in allowed_model_parents, f"ModelData.xml 中 {mid} 使用了非 default=\"1\" 的 parent=\"{par}\""
        path_el = mdl.find("Model")
        assert path_el is not None and path_el.attrib.get("value", "").lower().endswith(".m3"), f"ModelData.xml 中 {mid} 缺少显式 .m3 路径"
        model_m3s[mid] = path_el.attrib["value"]

    custom_units_checked: set[str] = set()
    cmd_unit = None
    for cu in unit_root.findall("CUnit"):
        uid = cu.attrib.get("id", "")
        assert "parent" not in cu.attrib, f"UnitData.xml 中 {uid} 禁止使用 parent 属性，必须独立定义或纯差量覆盖"
        if uid.startswith("EE_"):
            custom_units_checked.add(uid)
            assert cu.find("Race") is not None and cu.find("Race").attrib.get("value") == "Terr", f"{uid} 缺少 Race=Terr"
            assert cu.find("LifeStart") is not None and cu.find("LifeMax") is not None, f"{uid} 缺少完整生命字段"
            assert len(cu.findall("AbilArray")) >= 1 and len(cu.findall("CardLayouts")) >= 1, f"{uid} 缺少 AbilArray 或 CardLayouts"
            assert uid in actor_models, f"自定义单位 {uid} 缺少 CActorUnit(unitName={uid}) 绑定"
            assert actor_models[uid] in model_m3s, f"自定义单位 {uid} 引用的模型 {actor_models[uid]} 未在 ModelData.xml 定义"
        if uid == "EE_TerranCommander":
            cmd_unit = cu
    assert custom_units_checked == {
        "EE_EliteHub",
        "EE_TerranCommander",
        "EE_HeroHybrid",
        "EE_RoyalMedic",
        "EE_BlackOpsMedic",
        "EE_UmojanGorka",
        "EE_GehennaCruiser",
        "EE_RoyalWarhound",
    }
    assert cmd_unit is not None, "UnitData.xml 缺少 EE_TerranCommander"
    hero_flag = next((f for f in cmd_unit.findall("FlagArray") if f.attrib.get("index") == "Hero"), None)
    assert hero_flag is not None and hero_flag.attrib.get("value") == "1", "EE_TerranCommander 缺少 Hero=1 标记"
    assert cmd_unit.find("WeaponArray") is not None and cmd_unit.find("WeaponArray").attrib.get("Link") == "CommandoRifle", "EE_TerranCommander 缺少 CommandoRifle 武器"
    assert all(b.attrib.get("Link") != "HeroDeathPrevention" for b in cmd_unit.findall("BehaviorArray")), "EE_TerranCommander 不得携带 HeroDeathPrevention"

    mod_rel_files = {p.relative_to(mod).as_posix().lower() for p in mod.rglob("*") if p.is_file()}
    sc2_info = sc2_site.detect_sc2(ROOT)
    casc_paths: set[str] = set()
    if sc2_info.get("found"):
        import extract_casc_maps as e
        casc = e.LocalSC2CASC(Path(sc2_info["path"]))
        try:
            rd = casc.read_by_ckey(casc.root_ckey)
            hdr_ver = struct.unpack_from("<III", rd, 0)[1]
            pos = 12 + (8 if hdr_ver == 2 else 0)
            mi_off = struct.unpack_from("<7I", rd, pos)[0]
            mis = [struct.unpack_from("<IIIII", rd, mi_off + i * 20) for i in range(3)]
            sdb = e.load_mar_db(rd, mis[1][3], mis[1][1])
            casc_paths = {rel.lower().replace("\\", "/") for rel, _ in sdb.enumerate_all()}
        finally:
            casc.close()

    if casc_paths:
        for mid, m3_path in model_m3s.items():
            norm_m3 = m3_path.lower().replace("\\", "/")
            assert norm_m3 in mod_rel_files or norm_m3 in casc_paths, f"ModelData.xml 中 {mid} 的 .m3 路径既不在 Mod 内也不在本地 CASC: {m3_path}"
    else:
        print("[SKIP] 本地未探测到 SC2 CASC，跳过外部 Blizzard .m3/.dds CASC 闭包校验（仅校验 Mod 内文件与 XML 引用）")

    assert "EE_RaynorSnipeBeam" in model_m3s, "ModelData.xml 缺少 EE_RaynorSnipeBeam 光束模型"
    assert "EE_RankUpFX" in model_m3s, "ModelData.xml 缺少 EE_RankUpFX 升星特效模型"
    expected_elite_actors = {
        "KelmorianMiner", "HammerSecurity", "EE_RoyalMedic", "DevilDog",
        "SiegeBreaker", "SpartanCompany", "WreckingCrewFighter", "DuskWingBanshee",
        "DukesRevenge", "EE_BlackOpsMedic", "EE_UmojanGorka", "EE_GehennaCruiser", "EE_RoyalWarhound",
    }
    for e_aid in expected_elite_actors:
        a_el = next((a for a in actor_root.findall("CActorUnit") if a.attrib.get("id") == e_aid), None)
        assert a_el is not None and a_el.find("CustomUnitStatusFrame") is not None, f"ActorData.xml 中 {e_aid} 缺少 CustomUnitStatusFrame"

    for e_uid in (
        "WarPig", "HammerSecurity", "EE_RoyalMedic", "DevilDog", "SiegeBreaker", "SiegeBreakerSieged",
        "SpartanCompany", "HelsAngelFighter", "HelsAngelAssault", "DuskWing", "DukesRevenge",
        "EE_BlackOpsMedic", "EE_UmojanGorka", "EE_GehennaCruiser", "EE_RoyalWarhound",
    ):
        u_el = next((c for c in unit_root.findall("CUnit") if c.attrib.get("id") == e_uid), None)
        assert u_el is not None, f"UnitData.xml 缺少 {e_uid}"
        reqs = {lb.attrib.get("Requirements", "") for cl in u_el.findall("CardLayouts") for lb in cl.findall("LayoutButtons")}
        assert {"EE_Req_Rank1", "EE_Req_Rank2", "EE_Req_Rank3"}.issubset(reqs), f"UnitData.xml 中 {e_uid} 操作栏缺少 1/2/3★ 被动按钮"
    cmd_actor = next((a for a in actor_root.findall("CActorUnit") if a.attrib.get("id") == "EE_TerranCommander"), None)
    assert cmd_actor is not None, "ActorData.xml 缺少 EE_TerranCommander"
    assert any(
        on.attrib.get("Terms") == "ActorCreation" and "::global.RaynorCommando" in on.attrib.get("Send", "")
        for on in cmd_actor.findall("On")
    ), "EE_TerranCommander 缺少 RefSet ::global.RaynorCommando ::Self"
    snipe_beam_actor = next((b for b in actor_root.findall("CActorBeamSimple") if b.attrib.get("id") == "EE_RaynorSnipeBeam"), None)
    assert snipe_beam_actor is not None and snipe_beam_actor.attrib.get("parent") == "BeamSimpleAnimationStyleOneShot", "ActorData.xml 缺少 EE_RaynorSnipeBeam"
    hl = snipe_beam_actor.find("HostLaunch")
    assert hl is not None and hl.attrib.get("Subject") == "EE_TerranCommander", "EE_RaynorSnipeBeam 未绑定 Subject=EE_TerranCommander"

    vet_el = next((v for v in behavior_root.findall("CBehaviorVeterancy") if v.attrib.get("id") == "EE_Veterancy"), None)
    assert vet_el is not None, "BehaviorData.xml 缺少 EE_Veterancy"
    vet_levels = vet_el.findall("VeterancyLevelArray")
    assert [el.attrib.get("MinVeterancyXP") for el in vet_levels[1:]] == ["800", "2000", "3800"], "EE_Veterancy 经验阈值必须为 800/2000/3800"
    for rk_idx in (1, 2):
        mod_el = vet_levels[rk_idx].find("Modification")
        assert mod_el is not None and "LifeArmorBonus" not in mod_el.attrib, f"EE_Veterancy Rank {rk_idx} 不得叠加 LifeArmorBonus"
        assert mod_el.find("VitalMaxAdditiveMultiplierArray") is not None, f"EE_Veterancy Rank {rk_idx} 应采用百分比生命成长"
    r3_mod = vet_levels[3].find("Modification")
    assert r3_mod is not None and r3_mod.attrib.get("LifeArmorBonus") == "1", "EE_Veterancy Rank 3 护甲应为 +1"
    assert r3_mod.find("VitalMaxAdditiveMultiplierArray") is not None, "EE_Veterancy Rank 3 应采用百分比生命成长"

    unit_hp_map = {cu.attrib.get("id", ""): cu.find("LifeMax").attrib.get("value") for cu in unit_root.findall("CUnit") if cu.find("LifeMax") is not None}
    expected_elite_hps = {
        "EE_RoyalMedic": "165",
        "EE_BlackOpsMedic": "195",
        "EE_UmojanGorka": "290",
        "EE_GehennaCruiser": "1450",
        "EE_RoyalWarhound": "380",
        "WarPig": "115",
        "HammerSecurity": "280",
        "DevilDog": "260",
        "SiegeBreaker": "360",
        "SpartanCompany": "320",
        "HelsAngelFighter": "310",
        "DuskWing": "300",
        "DukesRevenge": "1100",
    }
    for eid, ehp in expected_elite_hps.items():
        assert unit_hp_map.get(eid) == ehp, f"UnitData.xml {eid} 基础生命预期 {ehp}，实际 {unit_hp_map.get(eid)}"

    beh_ids = {b.attrib.get("id", "") for b in behavior_root.findall("CBehaviorBuff")}
    for expected_ally_buff in (
        "EE_Ally_Command",
        "EE_Ally_SoloCommand",
        "EE_Ally_Aegis",
        "EE_Ally_Banner",
        "EE_Ally_ArmoryBase",
        "EE_Ally_ArmoryTier",
        "EE_Ally_MechSurge",
        "EE_Ally_MechFortify",
        "EE_Ally_CampBoost",
        "EE_Ally_EventOverdrive",
        "EE_EnemyThreatTier",
        "EE_EnemyThreatArmor",
        "EE_EnemyShield_Light",
        "EE_EnemyShield_Heavy",
        "EE_Mut_Avenger",
        "EE_Mut_VampBase",
        "EE_Mut_VampFrenzy",
        "EE_Mut_LongRange",
        "EE_Mech_DarkChamp",
        "EE_Mech_RadEnemy",
        "EE_Mech_RadPlayer",
        "EE_Mod_MarauderBrawler",
        "EE_Mod_FirebatNova",
        "EE_Mod_MedicOverdose",
        "EE_AuraMedicOverdose",
        "EE_Mod_TankRapid",
        "EE_Mod_VikingHeavy",
        "EE_Rank_WarPig1",
        "EE_Rank_WarPig3",
        "EE_Rank_Hammer1",
        "EE_Rank_HammerBarrier",
        "EE_Rank_Hammer3",
        "EE_Rank_Medic1",
        "EE_Aura_DawnArmor",
        "EE_Rank_Firebat1",
        "EE_Rank_FirebatOverload",
        "EE_Rank_Tank1",
        "EE_Rank_Goliath1",
        "EE_Rank_GoliathRepair",
        "EE_Rank_Viking1",
        "EE_Rank_PhoenixShield",
        "EE_Rank_Banshee1",
        "EE_Rank_Banshee2",
        "EE_Rank_BansheeCloak",
        "EE_Aura_PrideCommand",
        "EE_Rank_Pride3",
        "EE_Rank_PrideMatrix",
        "EE_Syn_Frenzy2",
        "EE_Syn_Shield2",
        "EE_Syn_ShieldPulse",
        "EE_Syn_Blast2",
        "EE_Syn_Ace4",
        "EE_Syn_Ally2",
        "EE_Syn_Ally4",
        "EE_Doc_Armored",
        "EE_Doc_CoalitionAlly",
        "EE_Curse_EnemyFrenzy",
        "EE_Curse_EnemyArmor",
        "EE_Forge_ElitePower",
        "EE_Forge_RegPower",
        "EE_Syn_Frenzy6",
        "EE_Syn_Shield6",
        "EE_Syn_Blast6",
        "EE_Syn_Ace6",
        "EE_Syn_Ally6",
        "EE_Hyb_BloodAegis",
        "EE_Hyb_TwinStarsAlly",
        "EE_Meta_Vitality",
        "EE_Meta_Firepower",
        "EE_Drawback_EnemyDmg",
        "EE_Drawback_PlayerFragile",
        "EE_Hero_LevelStat",
        "EE_Hero_T5_Executioner",
        "EE_Hero_T5_HubHaste",
        "EE_Hero_HybridPassive",
        "EE_T_BlackOps_Stim",
        "EE_Aura_BlackOpsTactical",
        "EE_T_Gorka_PhaseShield",
        "EE_Rank_GorkaShield",
        "EE_Aura_GehennaFlagship",
        "EE_Rank_GehennaBarrier",
        "EE_T_Warhound_Cannon",
        "EE_Rank_WarhoundShield",
        "EE_Rank_WarPigHonor",
        "EE_EnemyArmorCap",
        "EE_EnemyArmorOverflowHP",
        "EE_Drop_TempTimed",
        "EE_Asc_EnemyScale",
        "EE_Cast_CmdBombard",
        "EE_Buff_CmdOverdrive",
        "EE_Forge_SplashAmp",
        "EE_Combo_BioBall",
        "EE_Rank_BlackOpsCloakSpeed",
        "EE_Rank_GorkaFrenzy",
        "EE_Rank_GehennaBroadside",
        "EE_Rank_WarhoundAntiArmor",
        "EE_Umojan_EnemySoften",
        "EE_Ally_GarrisonStim",
    ):
        assert expected_ally_buff in beh_ids, f"BehaviorData.xml 缺少联军 Buff: {expected_ally_buff}"

    if casc_paths:
        for dds_ref in sorted(all_dds_refs):
            norm_dds = dds_ref.lower().replace("\\", "/")
            assert norm_dds in mod_rel_files or norm_dds in casc_paths, f"图标路径缺失: {dds_ref}"

        for m3_file in (mod / "Assets").rglob("*.m3"):
            raw = m3_file.read_bytes()
            for m in re.findall(rb"[A-Za-z0-9_\\/\-\. ]+\.dds", raw, flags=re.I):
                norm_tex = m.decode("ascii", errors="ignore").replace("\\", "/").lstrip("/").lower()
                assert norm_tex in mod_rel_files or norm_tex in casc_paths, f"{m3_file.name} 缺少贴图: {norm_tex}"

    galaxy = (mod / "Base.SC2Data" / "EliteEpoch.galaxy").read_text(encoding="utf-8")
    _check_galaxy_c89(galaxy)
    for token in (
        "void EliteEpoch_Init()",
        "void EE_RecordMissionOutcome(int outcomeCode)",
        "void EE_ObjectiveSetState(int obj, int state)",
        "int EE_ObjectiveGetState(int obj)",
        "CampaignMode(PlayerGroupAll(), false)",
        "MeleeSetOption(",
        "unit EE_ReplaceHeroWithTerran(unit oldHero)",
        "EE_ConvertNonTerranUnits()",
        "EE_EnsureEliteHub()",
        "EE_ApplyRegularTechs()",
        "EE_ApplyDifficultyAndSpeed()",
        "EE_RunBattlefieldMechanics()",
        "EE_DistributeSharedXP(",
        "UnitTypePlacementFromPoint(",
        "TechTreeUpgradeAddLevel(",
        "ObjectiveCreate(",
        "ObjectiveShow(",
        "MissionOutcome",
        "libNtve_gf_PlayerInCinematicMode(g_eePlayer)",
        "EE_IsAIAllyPlayer(",
        "EE_ScanAndBuffAIAllies()",
        "EE_RunAllyAndCoalitionEffects()",
        "TechTreeUpgradeCount(",
        "StringWord(msg, 15)",
        "EE_SpawnEnemyRaidSquad(",
        "EE_RunEnemyPressureAndHazards()",
        "EE_MarkDarkChampion()",
        "OrderTargetingPoint(",
        "StringWord(msg, 16)",
        "EE_InitAndMaintainCoalitionEscort()",
        "EE_OnUnitTrained_Func",
        "CatalogFieldValueSet(",
        "TriggerAddEventUnitTrainProgress(",
        "EE_ApplyRankSkills(",
        "EE_ProcessEliteRankSkills(",
        "EE_FireEliteAutoStrike(",
        "StringWord(msg, 17)",
        "StringWord(msg, 20)",
        "EE_SyncBuffStacks(",
        "EE_RunSynergyAndDoctrineEffects(",
        "g_eeSynergyMask",
        "g_eeCurseMask",
        "g_eeDoctrineMask",
        "g_eeForgedPack",
        "StringWord(msg, 21)",
        "g_eeMetaPack",
        "EE_HYB_CARPET_BOMB",
        "EE_SYN_DROP_6",
        "EE_Meta_Vitality",
        "EE_Meta_Firepower",
        "g_eeDrawbackPackA",
        "g_eeDrawbackPackB",
        "StringWord(msg, 22)",
        "StringWord(msg, 23)",
        "EE_Drawback_EnemyDmg",
        "EE_Drawback_PlayerFragile",
        "g_eeHeroPack",
        "StringWord(msg, 24)",
        "EE_EnsureHeroCommander",
        "EE_ApplyHeroUpgrades",
        "EE_RunHeroSkills",
        "EE_Hero_LevelStat",
        "EE_Hero_T5_Executioner",
        "EE_HeroArchetype",
        "EE_HeroUnitType",
        "EE_HeroHybrid",
        "EE_BlackOpsMedic",
        "EE_UmojanGorka",
        "EE_GehennaCruiser",
        "EE_RoyalWarhound",
        "DialogControlSetAnimationState",
        "EE_RankUpFX",
        "BonusObjectives",
        "ObjectiveGetPrimary",
        "EE_HandlePlayerKill",
        "EE_SpawnDropUnit",
        "EE_OnFastSkillTick_Func",
        "EE_AddEnemyArmorStacks",
        "EE_ForgeTrackLevel",
        "StringWord(msg, 25)",
        "StringWord(msg, 28)",
        "StringWord(msg, 29)",
        "g_eeAiAllyMode",
        "g_eeSynthAllyPlayer",
        "EE_PickIdleAllySlot",
        "EE_FindOutpostBuildSpot",
        "EE_RunAllyRepairSCVs",
        "EE_SetUmojanEdition",
        "g_eeIsUmojanMap",
        "EE_DetectUmojanMap",
        "EE_SyncGarrisonUpgrades",
        "CommandCenterU",
        "MarineU",
        "BattlecruiserU",
        "Zeratul",
        "if (g_eeIsUmojanMap || !g_eeIsNonTerranMap)",
    ):
        assert token in galaxy, f"EliteEpoch.galaxy 缺少关键符号: {token}"
    obj_fn_m = re.search(r"void EE_ObjectiveSetState\(int obj, int state\)\s*\{(.*?)\n\}", galaxy, re.S)
    assert obj_fn_m is not None and "ObjectiveSetState(obj, state);" in obj_fn_m.group(1) and "return;\n    }\n    ObjectiveSetState" not in obj_fn_m.group(1), "EE_ObjectiveSetState 不得在完成分支提前 return"

    sc2_launcher_py = (ROOT / "launcher" / "server" / "sc2_launcher.py").read_text(encoding="utf-8")
    assert '"-displayMode", "0"' not in sc2_launcher_py, "sc2_launcher.py 禁止硬编码 -displayMode 0"
    assert "_preferred_display_mode" in sc2_launcher_py and "missionOutcome" in sc2_launcher_py
    print("[PASS] 1/3 弥音清单 + default=\"1\" 继承规范 + 全克哈 .m3/.dds 贴图闭包 + T技能特效 + natives.galaxy 核验通过")


def check_attached_maps() -> None:
    import mpyq
    assert len(catalog.MISSIONS) == 35
    for m in catalog.MISSIONS:
        mpath = ROOT / "Maps" / m["mapRelPath"]
        assert mpath.is_file(), f"缺少单文件 MPQ 地图: {mpath}"
        arch = mpyq.MPQArchive(str(mpath))
        doc = arch.read_file(b"DocumentInfo").decode("utf-8", errors="replace")
        hdr = arch.read_file(b"DocumentHeader") or b""
        script = arch.read_file(b"MapScript.galaxy").decode("utf-8", errors="replace")
        assert "EliteEpoch.SC2Mod" in doc
        assert b"EliteEpoch.SC2Mod" in hdr
        assert b"Archipelago" not in hdr
        assert 'include "EliteEpoch"' in script
        assert "EliteEpoch_Init();" in script
        assert "EE_RecordMissionOutcome(1);" in script, f"{m['mapRelPath']} 缺少 EE_RecordMissionOutcome(1) 胜利挂钩"
        assert "EE_RecordMissionOutcome(2);" in script, f"{m['mapRelPath']} 缺少 EE_RecordMissionOutcome(2) 战败挂钩"
        assert "libSwaC_gf_SetMissionObjectiveProgress2(" not in script, (
            f"{m['mapRelPath']} 仍残留 libSwaC_gf_SetMissionObjectiveProgress2"
        )
        assert not re.search(r"(?<!EE_)\bObjectiveSetState\s*\(", script), (
            f"{m['mapRelPath']} 仍残留原生 ObjectiveSetState"
        )
        assert not re.search(r"(?<!EE_)\bObjectiveGetState\s*\(", script), (
            f"{m['mapRelPath']} 仍残留原生 ObjectiveGetState"
        )
        if m["race"] == "zerg":
            assert "EE_ReplaceHeroWithTerran(" in script
            assert "libSwaC_gf_SetHeroPanelUnit(1, gv_kerrigan);" in script
    print(f"[PASS] 2/3 全部 {len(catalog.MISSIONS)} 张单文件 MPQ 地图（含虫心英雄/面板钩子）校验通过")


def check_bridge_http() -> None:
    port = _free_port()
    tmp_data = tempfile.mkdtemp(prefix="ee_selftest_v31_")
    proc = subprocess.Popen(
        [sys.executable, "-B", str(ROOT / "launcher" / "server" / "bridge.py"), "--port", str(port), "--no-open", "--data-dir", tmp_data],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        ready = False
        for _ in range(30):
            try:
                code, health = _http_json(f"{base}/api/health")
                if code == 200 and health.get("ok") is True and health.get("service", {}).get("ready") is True:
                    ready = True
                    break
            except Exception:
                time.sleep(0.15)
        assert ready, "bridge /api/health 未能在超时内就绪"

        code, st = _http_json(f"{base}/api/state")
        assert code == 200 and st["ok"] is True
        prof = st["data"]["profile"]
        nodes = prof["run"]["nodes"]
        assert len(nodes) == 22

        # 校验每张战斗/精英/Boss 节点必带随机 BUFF 与随机战区机制，且绝不重复关卡
        combat_nodes = [n for n in nodes if n["type"] in ("combat", "elite", "boss")]
        mids = [n["missionId"] for n in combat_nodes]
        assert len(mids) == len(set(mids)), "星图存在重复关卡"
        for cn in combat_nodes:
            assert len(cn.get("mutators", [])) >= 1, f"{cn['id']} 缺少随机 BUFF"
            assert (len(cn.get("mechanics", [])) >= 1 or bool(cn.get("specialMechanic"))), f"{cn['id']} 缺少战区机制"

        # 校验统一全池刷新：1 次调用同时刷新 3 池且只扣 1 次免费刷新
        draft = prof["run"]["draft"]
        assert draft["freeRerolls"] == 1
        old_u = list(draft["unitOffers"])
        old_r = list(draft["regularOffers"])
        code, rr1 = _http_json(f"{base}/api/draft/reroll", "POST", {"pool": "all", "usePaid": False})
        assert code == 200 and rr1["usedFree"] is True
        d2 = rr1["profile"]["run"]["draft"]
        assert d2["freeRerolls"] == 0
        assert d2["unitOffers"] != old_u or d2["regularOffers"] != old_r

        # 军费统一全池刷新
        code, rr2 = _http_json(f"{base}/api/draft/reroll", "POST", {"pool": "all", "usePaid": False})
        assert code == 200 and rr2["usedFree"] is False and rr2["cost"] == 70

        # 不同种子生成的同关卡具备随机机制/BUFF差异性
        code, nr1 = _http_json(f"{base}/api/run/new", "POST", {"seed": 111222, "keepUnlocks": True})
        code, nr2 = _http_json(f"{base}/api/run/new", "POST", {"seed": 333444, "keepUnlocks": True})
        sig1 = [(n["missionId"], n.get("mutators"), n.get("mechanics"), n.get("specialMechanic")) for n in nr1["profile"]["run"]["nodes"] if n["missionId"]]
        sig2 = [(n["missionId"], n.get("mutators"), n.get("mechanics"), n.get("specialMechanic")) for n in nr2["profile"]["run"]["nodes"] if n["missionId"]]
        assert sig1 != sig2

        # 验证每推进一步获得 +1 次统一免费刷新 + 遗物3选1
        from state import ProfileStore
        store_tmp = ProfileStore(Path(tmp_data) / "pkg_probe")
        store_tmp._path = Path(tmp_data) / "Save" / "profile.json"
        store_tmp.data = store_tmp._load()
        f1_node = next(n for n in store_tmp.data["run"]["nodes"] if n["floor"] == 1 and n["status"] == "available")
        res_f1 = store_tmp.record_mission_result(f1_node["missionId"], "victory", 30, 1, 2, 1, 200, node_id=f1_node["id"])
        assert res_f1["profile"]["run"]["draft"]["freeRerolls"] == 2
        assert store_tmp._open_relic_draft_unlocked() is True
        relic_dbs = store_tmp.data["run"]["pendingRelicDrawbacks"]
        assert len(relic_dbs) == 3, f"遗物成对抉择应生成 3 项负面代价: {relic_dbs}"
        try:
            store_tmp.pick_relic(store_tmp.data["run"]["pendingRelicDraft"][0])
            raise AssertionError("遗物成对抉择未选负面代价应被拒绝")
        except ValueError:
            pass
        picked = store_tmp.pick_relic(store_tmp.data["run"]["pendingRelicDraft"][0], drawback_id=relic_dbs[0])
        assert picked["profile"]["masks"]["relic"] != 0
        assert picked["profile"]["drawbackTotalStacks"] == 1

        # 校验真实 24 张有友军关卡与 11 张无原生友军关卡标记、27 张尤摩扬重制 WoL 标记、地图风格标签与常规改造掩码
        assert len(catalog.MISSIONS) == 35
        ally_missions = [m for m in catalog.MISSIONS if m.get("hasAlly")]
        solo_missions = [m for m in catalog.MISSIONS if not m.get("hasAlly")]
        assert len(ally_missions) == 24, f"预期 24 张真实友军关卡，实际 {len(ally_missions)}"
        assert len(solo_missions) == 11, f"预期 11 张无原生友军关卡，实际 {len(solo_missions)}"
        wol_missions = [m for m in catalog.MISSIONS if m["campaignCode"] == "WoL"]
        assert len(wol_missions) == 27 and all(
            m.get("mapEdition") == "umojan" and bool(m.get("umojanHighlights")) for m in wol_missions
        )
        assert all(m.get("mapStyle") and m.get("mapStyleLabel") for m in catalog.MISSIONS)
        assert len(catalog.REGULAR_UPGRADES) == 26
        store_tmp.grant_test_credits(1200)
        camp_node = next(n for n in store_tmp.data["run"]["nodes"] if n["type"] == "camp")
        camp_node["status"] = "available"
        res_camp = store_tmp.resolve_non_combat_node(camp_node["id"], "coalition_pact")
        assert res_camp["profile"]["run"]["nextAllyBoost"] == 1
        ev_node = next(n for n in store_tmp.data["run"]["nodes"] if n["type"] == "event")
        ev_node["status"] = "available"
        ev_node["eventId"] = "coalition_liaison"
        res_ev1 = store_tmp.resolve_non_combat_node(ev_node["id"], "ally_overdrive")
        assert res_ev1["profile"]["run"]["nextAllyBoost"] == 2
        ev_node["status"] = "available"
        res_ev2 = store_tmp.resolve_non_combat_node(ev_node["id"], "ally_relic")
        assert any(r in res_ev2["profile"]["run"]["relics"] for r in ("relic_coalition_banner", "relic_ally_medbay"))

        store_tmp.data["ownedPerks"].append("doc_allied_command")
        store_tmp.data["equippedPerks"].append("doc_allied_command")
        store_tmp.data["ownedRegular"].extend(["spc_ally_armory", "mod_marine_pair", "mod_marauder_brawler"])
        store_tmp.data["equippedRegular"].extend(["spc_ally_armory", "mod_marine_pair", "mod_marauder_brawler"])
        test_masks = store_tmp.compute_masks(extra_mechanics=["mech_ally_surge"])
        assert (test_masks["perkB"] & 64) == 64
        assert (test_masks["regular"] & 262144) == 262144
        assert (test_masks["regular"] & 1048576) == 1048576
        assert (test_masks["regular"] & 2097152) == 2097152
        assert (test_masks["relic"] & (65536 | 131072)) != 0
        assert (test_masks["mech"] & 1024) == 1024

        # 验证每次刷新半价随机 0~2 项及半价扣费精准生效
        for _ in range(10):
            rr_hp = store_tmp.reroll_pool("all", use_paid=True)
            hp_ids = rr_hp["profile"]["run"]["draft"].get("halfPriceIds", [])
            assert 0 <= len(hp_ids) <= 2, f"halfPriceIds 数量超限: {hp_ids}"
            if hp_ids:
                target_id = hp_ids[0]
                d_cur = rr_hp["profile"]["run"]["draft"]
                before_cr = int(store_tmp.data["credits"])
                if target_id in d_cur["unitOffers"] and target_id not in store_tmp.data["unlockedUnits"]:
                    exp_cost = store_tmp.effective_cost(int(catalog.unit_index()[target_id]["unlockCost"]), half_price=True)
                    store_tmp.unlock_unit(target_id)
                    assert int(store_tmp.data["credits"]) == before_cr - exp_cost
                    break
                if target_id in d_cur["perkOffers"] and target_id not in store_tmp.data["ownedPerks"]:
                    exp_cost = store_tmp.effective_cost(int(catalog.perk_index()[target_id]["cost"]), half_price=True)
                    store_tmp.buy_perk(target_id)
                    assert int(store_tmp.data["credits"]) == before_cr - exp_cost
                    break
                if target_id in d_cur["regularOffers"] and target_id not in store_tmp.data["ownedRegular"]:
                    exp_cost = store_tmp.effective_cost(int(catalog.regular_index()[target_id]["cost"]), half_price=True)
                    store_tmp.buy_regular(target_id)
                    assert int(store_tmp.data["credits"]) == before_cr - exp_cost
                    break

        # 校验四维敌军威胁体系（14突变/15机制/7契约/8层温和梯度/1层无纯高危）
        assert len(catalog.MUTATORS) == 14
        assert len(catalog.MECHANICS) == 15
        assert len(catalog.CONTRACTS) == 7
        assert len(catalog.THREAT_TIERS) == 8
        mut_idx = catalog.mutator_index()
        mech_idx = catalog.mechanic_index()
        for f1n in [n for n in nodes if n["floor"] == 1]:
            assert all(mut_idx[x]["polarity"] != "challenge" for x in f1n["mutators"]), f"1层不应有高危突变: {f1n}"
            assert all(mech_idx[x].get("polarity") != "hazard" for x in f1n["mechanics"]), f"1层不应有高危机制: {f1n}"
        boss_node = next(n for n in nodes if n["type"] == "boss")
        assert boss_node.get("threatLevel") == 8
        assert len(boss_node["mutators"]) == 2 and all(mut_idx[x]["polarity"] == "challenge" for x in boss_node["mutators"])
        assert any(mech_idx[x].get("polarity") == "hazard" for x in boss_node["mechanics"])
        elite_nodes = [n for n in nodes if n["type"] == "elite"]
        for en in elite_nodes:
            assert en.get("threatLevel") == en["floor"]
            assert mut_idx[en["mutators"][0]]["polarity"] == "challenge"

        enemy_masks = store_tmp.compute_masks(
            extra_contract="enemy_shield",
            extra_mutators=["mut_avenger"],
            extra_mechanics=["mech_enemy_barrage"],
        )
        assert (enemy_masks["contract"] & 16) == 16
        assert (enemy_masks["mutator"] & 256) == 256
        assert (enemy_masks["mech"] & 4096) == 4096

        # 校验 20 组随机种子的星图路线：绝无连续两个非战斗节点，且任意路径至少 5 场战斗
        non_combat_types = {"event", "camp", "shop", "chest"}
        for test_seed in range(1001, 1021):
            r_nodes = catalog.generate_spire_route(test_seed)
            by_id = {rn["id"]: rn for rn in r_nodes}
            for rn in r_nodes:
                if rn["type"] in non_combat_types:
                    for nxt_id in rn["next"]:
                        assert by_id[nxt_id]["type"] not in non_combat_types, (
                            f"seed={test_seed} 出现连续非战斗节点: {rn['id']}({rn['type']}) -> {nxt_id}({by_id[nxt_id]['type']})"
                        )
            min_combats: dict[str, int] = {}
            for rn in sorted(r_nodes, key=lambda x: x["floor"]):
                is_c = 1 if rn["type"] in ("combat", "elite", "boss") else 0
                cur_best = min_combats.get(rn["id"], is_c if rn["floor"] == 1 else 99)
                if rn["floor"] == 1:
                    cur_best = is_c
                    min_combats[rn["id"]] = cur_best
                for nxt_id in rn["next"]:
                    nxt_c = 1 if by_id[nxt_id]["type"] in ("combat", "elite", "boss") else 0
                    cand = cur_best + nxt_c
                    if cand < min_combats.get(nxt_id, 99):
                        min_combats[nxt_id] = cand
            assert min_combats["n_8_1"] >= 5, f"seed={test_seed} 存在少于 5 战的路线: {min_combats['n_8_1']}"

        # 校验支线任务军费加成（非练习模式下胜利 +60/项，首次失败 +40/项），且练习模式隔绝军费与续航
        cr_before_bo = int(store_tmp.data["credits"])
        lives_before_bo = int(store_tmp.data["run"]["lives"])
        prac_res = store_tmp.record_mission_result("wol_outlaws", "victory", 12, 0, 0, 0, 120, node_id="", bonus_objectives=2, practice=True)
        assert prac_res["entry"]["practice"] is True and prac_res["entry"]["reward"] == 0
        assert int(store_tmp.data["credits"]) == cr_before_bo and int(store_tmp.data["run"]["lives"]) == lives_before_bo

        bo_win = store_tmp.record_mission_result(
            "wol_liberation_day", "victory", 12, 0, 0, 0, 120, bonus_objectives=2, practice=False
        )
        assert bo_win["entry"]["bonusObjectives"] == 2 and bo_win["entry"]["bonusObjCredits"] == 120
        bo_no = store_tmp.record_mission_result(
            "wol_liberation_day", "victory", 12, 0, 0, 0, 120, bonus_objectives=0, practice=False
        )
        assert bo_win["entry"]["reward"] == bo_no["entry"]["reward"] + 120
        bo_loss = store_tmp.record_mission_result(
            "wol_liberation_day", "defeat", 0, 0, 0, 0, 60, node_id="test_bo_node", bonus_objectives=2, practice=False
        )
        assert bo_loss["entry"]["bonusObjCredits"] == 80 and bo_loss["entry"]["reward"] == 80
        assert int(store_tmp.data["credits"]) == cr_before_bo + bo_win["entry"]["reward"] + bo_no["entry"]["reward"] + 80

        # 校验 13 精锐升星技能文案结构与 100~200 人口上限扩容
        assert prof["supplyCap"] == 100
        assert len(catalog.UNITS) == 13
        for u_item in catalog.UNITS:
            assert u_item.get("baseStats"), f"{u_item['id']} 缺少 baseStats"
            assert len(u_item.get("rankSkills", [])) == 3, f"{u_item['id']} 缺少 3 阶升星技能"
        for cap_val in (80, 100, 120, 150, 200):
            updated_cap = store_tmp.update_settings({"supplyCap": cap_val})
            assert updated_cap["supplyCap"] == cap_val

        # 校验肉鸽深化体系：开局学派、战后三选一、持续诅咒与净化、流派羁绊、卡牌+锻造与槽位限制
        assert len(catalog.SYNERGIES) == 6
        assert len(catalog.COMMANDER_DOCTRINES) == 4
        assert len(catalog.CURSES) == 6
        assert len(catalog.DRAWBACKS) == 8
        assert all(d.get("startDrawbacks") for d in catalog.COMMANDER_DOCTRINES)

        code, doc_run = _http_json(f"{base}/api/run/new", "POST", {"seed": 777888, "keepUnlocks": False})
        assert code == 200 and doc_run["profile"]["run"]["pendingDoctrinePick"] is True
        code, doc_pick = _http_json(f"{base}/api/run/doctrine", "POST", {"doctrineId": "doc_smuggler"})
        assert code == 200
        smug_prof = doc_pick["profile"]
        assert smug_prof["run"]["doctrineId"] == "doc_smuggler"
        assert smug_prof["run"]["pendingDoctrinePick"] is False
        assert "curse_enemy_frenzy" in smug_prof["run"]["curses"]
        assert smug_prof["run"]["drawbacks"].get("db_enemy_dmg") == 1
        assert smug_prof["masks"]["drawbackPackA"] == 10
        assert smug_prof["effectiveRerollCost"] == 35
        assert smug_prof["maxTechSlots"] == 10

        # 战后三选一成对抉择生成与挑选/拒绝未选负面/跳过
        store_rg = ProfileStore(Path(tmp_data) / "pkg_rg")
        store_rg._path = Path(tmp_data) / "Save" / "profile_rg.json"
        store_rg.data = store_rg._load()
        store_rg.select_doctrine("doc_airborne")
        assert store_rg.data["run"]["drawbacks"].get("db_player_fragile") == 1
        f1_rg = next(n for n in store_rg.data["run"]["nodes"] if n["floor"] == 1 and n["status"] == "available")
        res_rg = store_rg.record_mission_result(f1_rg["missionId"], "victory", 20, 0, 1, 0, 150, node_id=f1_rg["id"])
        pending_cards = res_rg["profile"]["run"]["pendingCardDraft"]
        pending_card_dbs = res_rg["profile"]["run"]["pendingCardDrawbacks"]
        assert 1 <= len(pending_cards) <= 3, f"战后三选一未生成: {pending_cards}"
        assert len(pending_card_dbs) == 3, f"战后成对抉择未生成负面代价: {pending_card_dbs}"
        try:
            store_rg.pick_card_reward(pending_cards[0]["targetId"])
            raise AssertionError("战后成对抉择未传 drawbackId 应被拒绝")
        except ValueError:
            pass
        picked_card = store_rg.pick_card_reward(pending_cards[0]["targetId"], drawback_id=pending_card_dbs[0])
        assert picked_card["profile"]["run"]["pendingCardDraft"] == []
        assert picked_card["profile"]["run"]["pendingCardDrawbacks"] == []
        assert picked_card["profile"]["drawbackTotalStacks"] == 2
        # 测试战时苛税正确拉高物价，且放弃领取不叠加负面
        store_rg.data["run"]["drawbacks"].pop("db_player_tax", None)
        store_rg._add_drawback_unlocked("db_player_tax", 1)
        assert store_rg.effective_cost(100) == 108
        store_rg.data["run"]["drawbacks"].pop("db_player_tax", None)
        assert store_rg._open_relic_draft_unlocked() is True
        before_db_stacks = sum(store_rg.data["run"]["drawbacks"].values())
        skip_rel = store_rg.pick_relic("__skip__")
        assert skip_rel["profile"]["drawbackTotalStacks"] == before_db_stacks

        # 诅咒（通胀与补给堵塞）与营地净化/锻造、商店净化/锻造
        store_rg.data["run"]["curses"] = ["curse_market_inflation", "curse_supply_jam"]
        snap_cursed = store_rg.snapshot()
        assert snap_cursed["effectiveSupplyCap"] == 90
        assert store_rg.effective_cost(100) == 120
        store_rg.grant_test_credits(1000)

        # 卡牌锻造后主羁绊权重翻倍，且反映在 forgedPack（先去重清理随机奖励可能已自动装配的海军陆战队天赋）
        for _pid in ("t_marine_stim", "t_marine_gauss", "t_marine_shield"):
            if _pid not in store_rg.data["ownedPerks"]:
                store_rg.data["ownedPerks"].append(_pid)
            while _pid in store_rg.data["equippedPerks"]:
                store_rg.data["equippedPerks"].remove(_pid)
        store_rg.data["equippedPerks"].extend(["t_marine_stim", "t_marine_gauss"])
        try:
            store_rg.toggle_perk("t_marine_shield", True)
            raise AssertionError("超出单兵种 2 天赋上限应拒绝")
        except ValueError:
            pass
        camp_rg = next(n for n in store_rg.data["run"]["nodes"] if n["type"] == "camp")
        camp_rg["status"] = "available"
        res_forge = store_rg.resolve_non_combat_node(camp_rg["id"], "forge_card", target_id="t_marine_stim")
        assert "t_marine_stim" in res_forge["profile"]["forgedCards"]
        assert res_forge["profile"]["masks"]["forgedPack"] >= 100

        camp_rg2 = next(n for n in store_rg.data["run"]["nodes"] if n["type"] == "camp" and n["id"] != camp_rg["id"])
        camp_rg2["status"] = "available"
        res_purge = store_rg.resolve_non_combat_node(camp_rg2["id"], "purge_curse", target_id="curse_market_inflation")
        assert "curse_market_inflation" not in res_purge["profile"]["run"]["curses"]

        shop_rg = next(n for n in store_rg.data["run"]["nodes"] if n["type"] == "shop")
        shop_rg["status"] = "available"
        res_spurge = store_rg.purge_curse("curse_supply_jam", source="shop", node_id=shop_rg["id"])
        assert "curse_supply_jam" not in res_spurge["profile"]["run"]["curses"]
        res_sforge = store_rg.forge_card("t_marine_gauss", source="shop", node_id=shop_rg["id"])
        assert "t_marine_gauss" in res_sforge["profile"]["forgedCards"]

        # 校验宗师6件羁绊与双流派融合技、补给锁定、卡牌重构、通关勋章与局外传承
        assert len(catalog.HYBRID_SYNERGIES) == 4
        assert len(catalog.META_UPGRADES) == 8

        # 1) 补给池锁定保留测试（最多2个，刷新不丢失）
        d_lock = store_rg.data["run"]["draft"]
        lock_u = d_lock["unitOffers"][0]
        lock_r = d_lock["regularOffers"][0]
        store_rg.toggle_lock_offer(lock_u, True)
        store_rg.toggle_lock_offer(lock_r, True)
        try:
            store_rg.toggle_lock_offer(d_lock["perkOffers"][0], True)
            raise AssertionError("超过最大锁定数 2 应拒绝")
        except ValueError:
            pass
        rr_locked = store_rg.reroll_pool("all", use_paid=True)
        assert lock_u in rr_locked["profile"]["run"]["draft"]["unitOffers"]
        assert lock_r in rr_locked["profile"]["run"]["draft"]["regularOffers"]

        # 2) 宗师6件 + 融合技掩码
        store_rg.data["unlockedUnits"].extend(["t_firebat", "t_tank", "t_goliath"])
        store_rg.data["ownedPerks"].extend(["t_firebat_napalm", "t_tank_barrel", "t_goliath_fire", "doc_executioner"])
        store_rg.data["equippedPerks"].extend(["t_firebat_napalm", "t_tank_barrel", "t_goliath_fire", "doc_executioner"])
        store_rg.data["ownedRegular"].extend(["arm_tank_siege", "mod_firebat_nova", "lab_orbital_drop", "lab_depot_drop"])
        store_rg.data["equippedRegular"].extend(["arm_tank_siege", "mod_firebat_nova", "lab_orbital_drop", "lab_depot_drop"])
        syn_snap = store_rg.snapshot()
        assert (syn_snap["masks"]["synergy"] & (1 << 15)) != 0, "重炮爆破 6件宗师应激活"
        assert (syn_snap["masks"]["synergy"] & (1 << 18)) != 0, "空投2+爆破2 融合技应激活"

        # 3) 商店战术重构（拆旧卡返+100军费并开定向3选1）
        store_rg.data["run"]["pendingCardDraft"] = []
        before_rf = int(store_rg.data["credits"])
        res_reforge = store_rg.reforge_card("lab_depot_drop", source="shop", node_id=shop_rg["id"])
        assert "lab_depot_drop" not in res_reforge["profile"]["ownedRegular"]
        assert len(res_reforge["profile"]["run"]["pendingCardDraft"]) >= 1
        assert int(store_rg.data["credits"]) == before_rf - store_rg.effective_cost(40) + 100
        store_rg.pick_card_reward("__skip__")

        # 4) 通关第8层Boss发放远征勋章 + 局外升级在纯净开局下持久保留
        boss_rg = next(n for n in store_rg.data["run"]["nodes"] if n["type"] == "boss")
        boss_rg["status"] = "available"
        res_boss = store_rg.record_mission_result(boss_rg["missionId"], "victory", 50, 2, 3, 2, 420, node_id=boss_rg["id"])
        meta_after = res_boss["profile"]["meta"]
        assert res_boss["profile"]["run"]["cleared"] is True
        assert meta_after["totalClears"] == 1
        assert meta_after["medals"] >= 5
        assert "doc_airborne" in meta_after["clearedDoctrines"]

        store_rg.buy_meta_upgrade("meta_start_credits")
        store_rg.buy_meta_upgrade("meta_unit_hp")
        store_rg.buy_meta_upgrade("meta_tech_slot")
        fresh_after = store_rg.new_run(seed=999111, keep_unlocks=False)
        assert fresh_after["meta"]["totalClears"] == 1
        assert fresh_after["credits"] == 445
        assert fresh_after["maxTechSlots"] == 9
        assert fresh_after["masks"]["metaPack"] == 256

        # 5) 远征英雄局外军费养成 + 凯瑞甘式 5 阶技能树 + 权杖 7 折 + 营地极限特训
        assert catalog.HERO_CONFIG["maxLevel"] == 10
        assert len(catalog.HERO_CONFIG["tiers"]) == 5
        assert all(len(t["skills"]) == 3 for t in catalog.HERO_CONFIG["tiers"])
        code, hr0 = _http_json(f"{base}/api/run/new", "POST", {"seed": 445566, "keepUnlocks": False})
        assert code == 200 and hr0["profile"]["run"]["hero"]["level"] == 1
        assert hr0["profile"]["masks"]["heroPack"] == 100000
        # 尚未达到 Lv.3 应拒绝切换 T1 技能
        code, bad_sk = _http_json(f"{base}/api/hero/skill", "POST", {"tier": 1, "skillId": "h_t1_frenzy"})
        assert code == 400 and bad_sk["ok"] is False
        # 连升 2 级至 Lv.3（花费 80 + 100 = 180），自动解锁并选中 T1 默认技能
        _http_json(f"{base}/api/profile/grant", "POST", {"amount": 500})
        code, hu1 = _http_json(f"{base}/api/hero/upgrade", "POST", {})
        assert code == 200 and hu1["profile"]["run"]["hero"]["level"] == 2
        code, hu2 = _http_json(f"{base}/api/hero/upgrade", "POST", {})
        assert code == 200 and hu2["profile"]["run"]["hero"]["level"] == 3
        assert hu2["profile"]["run"]["hero"]["tiers"]["1"] == "h_t1_snipe"
        assert hu2["profile"]["masks"]["heroPack"] == 300001
        # 自由切换 T1 技能至第 2 项
        code, hsw = _http_json(f"{base}/api/hero/skill", "POST", {"tier": 1, "skillId": "h_t1_frenzy"})
        assert code == 200 and hsw["profile"]["masks"]["heroPack"] == 300002
        # 切换双英雄形态至实验型混元体巨兽，再切回终极雷诺
        code, har = _http_json(f"{base}/api/hero/archetype", "POST", {"archetypeId": "hybrid_behemoth"})
        assert code == 200 and har["profile"]["run"]["hero"]["archetype"] == "hybrid_behemoth"
        assert har["profile"]["masks"]["heroPack"] >= 10300002
        code, har2 = _http_json(f"{base}/api/hero/archetype", "POST", {"archetypeId": "raynor_ultimate"})
        assert code == 200 and har2["profile"]["run"]["hero"]["archetype"] == "raynor_ultimate"
        # 验证权杖 7 折与营地英雄特训
        store_rg.new_run(seed=667788, keep_unlocks=False)
        store_rg.data["run"]["relics"].append("relic_hero_crown")
        assert store_rg.hero_upgrade_cost() == 56  # 80 * 0.7 = 56
        camp_h = next(n for n in store_rg.data["run"]["nodes"] if n["type"] == "camp")
        camp_h["status"] = "available"
        res_ht = store_rg.resolve_non_combat_node(camp_h["id"], "hero_training")
        assert res_ht["profile"]["run"]["hero"]["level"] == 2

        # 6) 校验 P0/P1/P2 新增深度机制：定向专注、单层买次配额、黑市/营地卸压、英雄技能标签羁绊、编队连携、专精锻造、首次战败限制与进阶 A0~A10
        # 6a) 护送关排除自毁 + 星图每层转换>=1条非交叉斜边
        for test_s in range(1001, 1021):
            m_esc, _, _ = catalog.roll_battle_modifiers("wol_evacuation", elite=True, boss=True, floor=8, ascension_level=5)
            assert "mut_self_destruct" not in m_esc
            rn = catalog.generate_spire_route(test_s, ascension_level=9)
            by_nid = {x["id"]: x for x in rn}
            for f in range(1, 7):
                f_nodes = [x for x in rn if x["floor"] == f]
                diags = [1 for x in f_nodes for tid in x["next"] if by_nid[tid]["lane"] != x["lane"]]
                assert len(diags) >= 1, f"seed={test_s} F{f} 缺少斜边"

        # 6b) 定向专注 API + 英雄技能标签计入羁绊 + 编队连携 + 专精锻造打包掩码
        _http_json(f"{base}/api/run/new", "POST", {"seed": 889900, "keepUnlocks": False})
        _http_json(f"{base}/api/profile/grant", "POST", {"amount": 2000})
        code, foc_res = _http_json(f"{base}/api/unit/focus", "POST", {"unitId": "t_marine"})
        assert code == 200 and foc_res["profile"]["masks"]["focusUnitMask"] == 1
        _http_json(f"{base}/api/hero/upgrade", "POST", {})
        _http_json(f"{base}/api/hero/upgrade", "POST", {})
        code, st_hero_syn = _http_json(f"{base}/api/hero/skill", "POST", {"tier": 1, "skillId": "h_t1_snipe"})
        assert code == 200
        syn_counts = {s["id"]: s["count"] for s in st_hero_syn["profile"]["synergies"]}
        assert syn_counts["blast"] >= 1 and syn_counts["ace"] >= 1

        store_p2 = ProfileStore(Path(tmp_data) / "pkg_p2")
        store_p2._path = Path(tmp_data) / "Save" / "profile_p2.json"
        store_p2.data = store_p2._load()
        store_p2.grant_test_credits(2000)
        store_p2.data["unlockedUnits"].extend(["t_marauder", "t_medic"])
        assert (store_p2.compute_masks()["squadComboMask"] & 1) == 1

        # 单层购买配额 (2次) 与推进恢复
        d_q = store_p2.data["run"]["draft"]
        assert store_p2.data["run"]["floorBuysLeft"] == 2
        buy_uid = next(uid for uid in d_q["unitOffers"] if uid not in store_p2.data["unlockedUnits"])
        store_p2.unlock_unit(buy_uid)
        store_p2.buy_regular(d_q["regularOffers"][0])
        assert store_p2.data["run"]["floorBuysLeft"] == 0
        try:
            store_p2.buy_perk(d_q["perkOffers"][0])
            raise AssertionError("超出单层补给买次配额应被拒绝")
        except ValueError:
            pass
        reg_for_forge = store_p2.data["ownedRegular"][0]
        store_p2._forge_card_unlocked(reg_for_forge)
        assert store_p2.compute_masks()["forgedSpecMask"] > 0

        # 战败扣续航生命 + 首次战败安慰奖 + 归零失败锁 + 5层+保底勋章 + 营地恢复/商店卸压
        store_p2._add_drawback_unlocked("db_enemy_hp", 2)
        shop_p2 = next(n for n in store_p2.data["run"]["nodes"] if n["type"] == "shop")
        shop_p2["status"] = "available"
        rel_shop = store_p2.relieve_drawback("db_enemy_hp", source="shop", node_id=shop_p2["id"])
        assert rel_shop["profile"]["run"]["drawbacks"]["db_enemy_hp"] == 1
        camp_p2 = next(n for n in store_p2.data["run"]["nodes"] if n["type"] == "camp")
        camp_p2["status"] = "available"
        store_p2.resolve_non_combat_node(camp_p2["id"], "relieve_drawback", target_id="db_enemy_hp")
        assert "db_enemy_hp" not in store_p2.data["run"]["drawbacks"]

        f1_p2 = next(n for n in store_p2.data["run"]["nodes"] if n["floor"] == 1 and n["status"] == "available")
        def1 = store_p2.record_mission_result(f1_p2["missionId"], "defeat", 30, 5, 2, 0, 120, node_id=f1_p2["id"], bonus_objectives=1, practice=False)
        assert def1["entry"]["reward"] > 0 and def1["profile"]["run"]["lives"] == 2
        def2 = store_p2.record_mission_result(f1_p2["missionId"], "defeat", 30, 5, 2, 0, 120, node_id=f1_p2["id"], bonus_objectives=1, practice=False)
        assert def2["entry"]["reward"] == 0 and def2["profile"]["run"]["lives"] == 1
        camp_heal = next(n for n in store_p2.data["run"]["nodes"] if n["type"] == "camp")
        camp_heal["status"] = "available"
        res_heal = store_p2.resolve_non_combat_node(camp_heal["id"], "repair_morale")
        assert res_heal["profile"]["run"]["lives"] == 2 and res_heal["profile"]["run"]["floorBuysLeft"] == 2

        store_p2.data["run"]["currentFloor"] = 5
        store_p2.record_mission_result(f1_p2["missionId"], "defeat", 10, 5, 0, 0, 60, node_id=f1_p2["id"], practice=False)
        res_fail = store_p2.record_mission_result(f1_p2["missionId"], "defeat", 10, 5, 0, 0, 60, node_id=f1_p2["id"], practice=False)
        assert res_fail["profile"]["run"]["lives"] == 0 and res_fail["profile"]["run"]["failed"] is True
        assert res_fail["profile"]["run"]["failRewarded"] is True and res_fail["profile"]["meta"]["medals"] >= 1

        # Boss 通关自动解锁下一阶进阶并可在 keepUnlocks 时步进
        store_p2.new_run(seed=556677, keep_unlocks=False)
        boss_p2 = next(n for n in store_p2.data["run"]["nodes"] if n["type"] == "boss")
        boss_p2["status"] = "available"
        store_p2.record_mission_result(boss_p2["missionId"], "victory", 120, 4, 3, 2, 360, node_id=boss_p2["id"])
        assert store_p2.data["maxUnlockedAscension"] == 1
        ng_p2 = store_p2.new_run(seed=556678, keep_unlocks=True)
        assert ng_p2["run"]["ascensionLevel"] == 1

        # AI 驻防队友模式（关闭 / 轻量防线 / 重装基地）配置下发与新局保留校验
        assert [m["id"] for m in catalog.AI_ALLY_MODES] == ["off", "light", "heavy"]
        code, st_modes = _http_json(f"{base}/api/state")
        assert code == 200 and [m["id"] for m in st_modes["data"]["catalog"]["aiAllyModes"]] == ["off", "light", "heavy"]
        for mode_id, mode_code in (("heavy", 2), ("off", 0), ("light", 1)):
            code, set_resp = _http_json(f"{base}/api/settings", "POST", {"aiAllyMode": mode_id})
            assert code == 200
            assert set_resp["profile"]["aiAllyMode"] == mode_id
            assert set_resp["profile"]["masks"]["aiAllyMode"] == mode_code
        code, bad_resp = _http_json(f"{base}/api/settings", "POST", {"aiAllyMode": "invalid"})
        assert code == 400 and bad_resp["ok"] is False

        store_p2.update_settings({"aiAllyMode": "heavy"})
        ng_ally = store_p2.new_run(seed=556679, keep_unlocks=False)
        assert ng_ally["aiAllyMode"] == "heavy" and ng_ally["masks"]["aiAllyMode"] == 2

        # 项目内完全自包含核验：6 个尤摩扬依赖 Mod、27 张已打包 WoL 重制 MPQ 地图与样本注入钩子（不依赖外部下载目录）
        import sc2_site
        for umod in sc2_site.UMOJ_MOD_NAMES:
            assert (ROOT / "Mods" / umod).exists(), f"项目 Mods/ 缺少内置尤摩扬依赖 Mod: {umod}"
        for wm in [m for m in catalog.MISSIONS if m["campaignCode"] == "WoL"]:
            mpq_p = ROOT / "Maps" / wm["mapRelPath"]
            assert mpq_p.is_file(), f"缺少已构建尤摩扬 WoL 地图 MPQ: {mpq_p}"
            doc_b = sc2_site._read_docinfo_bytes(mpq_p)
            assert b"EliteEpoch.SC2Mod" in doc_b and b"RevolutionOverdrive_Umojan.SC2Mod" in doc_b, (
                f"{mpq_p.name} DocumentInfo 依赖不完整"
            )
        assert sc2_site._uses_umojan_maps(ROOT / "Maps" / "EliteEpoch") is True
        if (ROOT / "umojan_maps").is_dir():
            sys.path.insert(0, str(ROOT / "tools"))
            import attach_maps
            for sample_id in ("wol_in_utter_darkness", "wol_all_in"):
                sm = next(m for m in catalog.MISSIONS if m["id"] == sample_id)
                files, _ = attach_maps._read_dir_files(ROOT / "umojan_maps" / sm["vanillaFile"])
                attach_maps._patch_document_info(files)
                attach_maps._patch_document_header(files)
                attach_maps._patch_map_script(files, mission=sm, is_umojan=True)
                doc_txt = next(v for k, v in files.items() if k.casefold() == "documentinfo").decode("utf-8", errors="replace")
                hdr_bytes = next(v for k, v in files.items() if k.casefold() == "documentheader")
                ms_txt = next(v for k, v in files.items() if k.casefold() == "mapscript.galaxy").decode("utf-8", errors="replace")
                assert "EliteEpoch.SC2Mod" in doc_txt and "RevolutionOverdrive_Umojan.SC2Mod" in doc_txt
                assert b"EliteEpoch.SC2Mod" in hdr_bytes and b"RevolutionOverdrive_Umojan.SC2Mod" in hdr_bytes
                assert "EE_SetUmojanEdition(true);" in ms_txt and "EliteEpoch_Init();" in ms_txt
                assert "EE_RecordMissionOutcome(1);" in ms_txt and "EE_RecordMissionOutcome(2);" in ms_txt

        with urllib.request.urlopen(f"{base}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
            assert "统一一键全池刷新" in html and "免费刷新全部补给池" in html
            assert "doctrineModal" in html and "cardRewardModal" in html and "spireSynergyBar" in html
            assert "tab-meta" in html and "metaUpgradeGrid" in html and "metaMedalPill" in html
            assert "tab-hero" in html and "heroTierList" in html and "heroPill" in html
            assert "livesPill" in html and "ascPill" in html and "ascSelect" in html and "floorBuysTag" in html
            assert "aiAllyChoices" in html and "aiAllyDesc" in html

        # 重复启动检测：同端口二次拉起 bridge.py 应识别现有控制台并退出 0
        dup_env = dict(**__import__("os").environ)
        dup_env["PYTHONIOENCODING"] = "utf-8"
        dup = subprocess.run(
            [sys.executable, "-B", str(ROOT / "launcher" / "server" / "bridge.py"), "--port", str(port), "--no-open", "--data-dir", tmp_data],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            env=dup_env,
        )
        assert dup.returncode == 0 and "已在" in dup.stdout, f"重复启动端口处理异常: rc={dup.returncode}, out={dup.stdout!r}, err={dup.stderr!r}"
        print("[PASS] 3/3 本地桥 v0.3.1 全接口（统一全池刷新 / 随机BUFF+机制 / 遗物 / 进阶A0~A10 / 连携专精锻造 / 端口重复启动）校验通过")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> int:
    check_mod_and_manifests()
    check_attached_maps()
    check_bridge_http()
    print("\n=== ALL v0.3.1 CHECKS PASSED (3/3) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
