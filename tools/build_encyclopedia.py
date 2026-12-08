#!/usr/bin/env python3
"""从 catalog.py 自动生成《精锐纪元》（v0.3.2-dev）全系统图文百科全书（Markdown + 离线交互式 HTML）。"""
from __future__ import annotations

import base64
import html
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
ICONS_DIR = DOCS_DIR / "assets" / "icons"
DIAGRAMS_DIR = DOCS_DIR / "assets" / "diagrams"

sys.path.insert(0, str(ROOT / "launcher" / "server"))
import catalog  # noqa: E402

UNIT_ICONS: dict[str, str] = {
    "t_marine": "t_marine.png",
    "t_marauder": "t_marauder.svg",
    "t_medic": "t_medic.png",
    "t_firebat": "t_firebat.png",
    "t_tank": "t_tank.svg",
    "t_goliath": "t_goliath.png",
    "t_viking": "t_viking.svg",
    "t_banshee": "t_banshee.png",
    "t_bc": "t_bc.svg",
    "t_blackops_medic": "t_blackops_medic.svg",
    "t_umojan_gorka": "t_umojan_gorka.svg",
    "t_gehenna_bc": "t_gehenna_bc.svg",
    "t_royal_warhound": "t_royal_warhound.svg",
}

SYN_META: dict[str, tuple[str, str, str]] = {
    s["id"]: (s["icon"], s["name"], s["color"]) for s in catalog.SYNERGIES
}

RARITY_LABELS = {"common": "普通", "rare": "稀有", "epic": "史诗"}
POL_LABELS = {"positive": "纯增益", "mixed": "双刃混合", "challenge": "高危挑战"}
MECH_POL = {"hazard": "高危/双刃"}


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def _icon_data_uri(unit_id: str) -> str:
    fname = UNIT_ICONS[unit_id]
    p = ICONS_DIR / fname
    raw = p.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    mime = "image/svg+xml" if fname.endswith(".svg") else "image/png"
    return f"data:{mime};base64,{b64}"


def _read_diagram_svg(name: str) -> str:
    p = DIAGRAMS_DIR / name
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def _tag_chips_html(tags: list[str]) -> str:
    out = []
    for t in tags:
        if t in SYN_META:
            ico, nm, col = SYN_META[t]
            out.append(
                f'<span class="tag-chip" data-tag="{_esc(t)}" '
                f'style="border-color:{_esc(col)}55;color:{_esc(col)}">{ico} {_esc(nm)}</span>'
            )
    return "".join(out)


def _tag_badges_md(tags: list[str]) -> str:
    parts = []
    for t in tags:
        if t in SYN_META:
            ico, nm, _ = SYN_META[t]
            parts.append(f"`{ico} {nm}`")
    return " ".join(parts) if parts else "—"


def _compute_supply_stats() -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = {
        s["id"]: {"doc": 0, "uperk": 0, "dperk": 0, "hero": 0, "reg": 0, "rel": 0, "total": 0}
        for s in catalog.SYNERGIES
    }
    for d in catalog.COMMANDER_DOCTRINES:
        for t in d.get("bonusTags", []):
            if t in stats:
                stats[t]["doc"] += 1
    for u in catalog.UNITS:
        for pk in u.get("perks", []):
            for t in pk.get("tags", []):
                if t in stats:
                    stats[t]["uperk"] += 1
    for dp in catalog.DOCTRINE_PERKS:
        for t in dp.get("tags", []):
            if t in stats:
                stats[t]["dperk"] += 1
    for tier in catalog.HERO_CONFIG.get("tiers", []):
        for sk in tier.get("skills", []):
            for t in sk.get("tags", []):
                if t in stats:
                    stats[t]["hero"] += 1
    for r in catalog.REGULAR_UPGRADES:
        for t in r.get("tags", []):
            if t in stats:
                stats[t]["reg"] += 1
    for rel in catalog.RELICS:
        for t in rel.get("tags", []):
            if t in stats:
                stats[t]["rel"] += 1
    for row in stats.values():
        row["total"] = row["doc"] + row["uperk"] + row["dperk"] + row["hero"] + row["reg"] + row["rel"]
    return stats


def _meta_cost_seq(item: dict[str, Any]) -> str:
    return "→".join(str(catalog.meta_upgrade_cost(item, lv)) for lv in range(item["maxLevel"]))


def build_markdown(stats: dict[str, dict[str, int]]) -> str:
    total_perks = sum(len(u["perks"]) for u in catalog.UNITS)
    umojan_cnt = sum(1 for m in catalog.MISSIONS if m.get("mapEdition") == "umojan")
    ally_cnt = sum(1 for m in catalog.MISSIONS if m.get("hasAlly"))
    solo_cnt = len(catalog.MISSIONS) - ally_cnt

    lines: list[str] = []
    lines.append("# 《精锐纪元》（EliteEpoch v0.3.2-dev）全系统图文百科全书")
    lines.append("")
    lines.append(
        "> **数据基准**：由 `tools/build_encyclopedia.py` 自动同步自 "
        "[`catalog.py`](../launcher/server/catalog.py)、"
        "[`state.py`](../launcher/server/state.py) 与 "
        "[`BehaviorData.xml`](../Mods/EliteEpoch.SC2Mod/Base.SC2Data/GameData/BehaviorData.xml)。"
    )
    lines.append(
        f"> 收录完整系统：**2 名可切换远征英雄（Lv.1~10 + Q/W/E + D/F / Z/X/C + 5 阶技能树）**、"
        f"**{len(catalog.COMMANDER_DOCTRINES)} 大开局学派**、"
        f"**{len(catalog.SYNERGIES)} 大流派羁绊 + {len(catalog.HYBRID_SYNERGIES)} 种融合技**、"
        f"**{len(catalog.FORGE_TRACKS)} 条专精锻造**、**{len(catalog.SQUAD_COMBOS)} 组编队连携**、"
        f"**{len(catalog.UNITS)} 种克哈皇家精锐（{total_perks} 项专属天赋）**、"
        f"**{len(catalog.DOCTRINE_PERKS)} 项通用精锐战法**、"
        f"**{len(catalog.REGULAR_UPGRADES)} 项常规军备/改造**、**{len(catalog.RELICS)} 件肉鸽遗物**、"
        f"**进阶 A0~A10**、**联军驻防前哨 AI 3 模式**、**{len(catalog.MECHANICS) + len(catalog.SPECIAL_MECHANICS)} 种战区机制**、"
        f"**{len(catalog.TACTICAL_EVENTS)} 种战术事件**、**{len(catalog.CAMP_ACTIONS)} 种营地行动** 与 "
        f"**{len(catalog.MISSIONS)} 张跨战役地图（含 {umojan_cnt} 张《尤摩扬狂潮 v1.30》重制自由之翼）**。"
    )
    lines.append("")
    lines.append("## 导航目录")
    lines.append("")
    lines.append("- [一、系统全景与核心规则](#一系统全景与核心规则)")
    lines.append("- [二、流派体系：学派、羁绊、融合、专精锻造与编队连携](#二流派体系学派羁绊融合专精锻造与编队连携)")
    lines.append("- [三、13 种克哈皇家精锐、通用战法与双远征英雄](#三13-种克哈皇家精锐通用战法与双远征英雄)")
    lines.append("- [四、常规军备与肉鸽遗物库](#四常规军备与肉鸽遗物库)")
    lines.append("- [五、负面负担、诅咒、契约、突变、进阶 A0~A10 与尤摩扬校准](#五负面负担诅咒契约突变进阶-a0a10-与尤摩扬校准)")
    lines.append("- [六、战区机制、驻防前哨 AI、事件营地、传承与 35 张远征地图](#六战区机制驻防前哨-ai事件营地传承与-35-张远征地图)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 一、系统全景与核心规则")
    lines.append("")
    lines.append("![系统构筑与远征对抗全景图](assets/diagrams/architecture.svg)")
    lines.append("")
    lines.append("### 1.1 系统规模速览")
    lines.append("")
    lines.append("| 系统维度 | 当前数量 | 细分类别与说明 |")
    lines.append("| :--- | :---: | :--- |")
    lines.append(f"| **指挥官学派** | {len(catalog.COMMANDER_DOCTRINES)} | 开局 4 选 1（含一正一负代价），决定起步军费、解锁兵种与流派基数 |")
    lines.append(f"| **流派羁绊 / 融合技** | {len(catalog.SYNERGIES)} + {len(catalog.HYBRID_SYNERGIES)} | 6 大流派（2/4/6 阶共鸣） + 4 种双流派 ≥2 自动解锁融合技 |")
    lines.append(f"| **克哈皇家精锐** | {len(catalog.UNITS)} | 9 种经典卫队 + 4 名定制新精锐（含独立军衔被动与主动技）；`800 / 2000 / 3800` XP 三星晋升 |")
    lines.append(f"| **精锐专属天赋** | {total_perks} | 每兵种 3 项专属天赋，局内最多同时装配 **2 项**；支持选定 **1 名定向专注（60% 空投 + 3×权重）** |")
    lines.append("| **双远征英雄** | 2 名（共享 Lv.1~10） | **终极雷诺（T/D/F）** 与 **实验型混元体巨兽（Z/X/C）** 随时切换，全 35 关 0 人口参战 + **Q/W/E** 战区呼叫技 + 5 阶技能树 |")
    lines.append(f"| **通用精锐战法 / 常规军备** | {len(catalog.DOCTRINE_PERKS)} + {len(catalog.REGULAR_UPGRADES)} | 占用「战术核心槽位」（8~17 槽）；常规含军械库(6)+实验室(6)+特别(6)+改造(6)+联军(2) |")
    lines.append(f"| **专精锻造 / 编队连携** | {len(catalog.FORGE_TRACKS)} + {len(catalog.SQUAD_COMBOS)} | 「+」精炼卡按主标签激活 8 条专精轨道（上限 7 层）与主羁绊翻倍；解锁指定兵种组合自动激活 5 组连携 |")
    lines.append(f"| **肉鸽遗物** | {len(catalog.RELICS)} | 普通(6) / 稀有(9) / 史诗(5)，永久生效且每持 2 件额外 +1 战术槽位 |")
    lines.append(f"| **进阶 / 诅咒 / 负担 / 契约 / 突变** | A0~A10 · {len(catalog.CURSES)} / {len(catalog.DRAWBACKS)} / {len(catalog.CONTRACTS)} / {len(catalog.MUTATORS)} | 远征续航生命 `3/2/1 ❤`、单层买次配额（2 次/层，走私贩 3 次）、敌军护甲严格 `+4` 封顶（溢出转血量） |")
    lines.append(f"| **战区机制 / 事件 / 营地 / 地图** | {len(catalog.MECHANICS)+len(catalog.SPECIAL_MECHANICS)} / {len(catalog.TACTICAL_EVENTS)} / {len(catalog.CAMP_ACTIONS)} / {len(catalog.MISSIONS)} | 15 通用 + 16 专属 + 27 张尤摩扬重制 WoL + 4 虫心 + 4 虚空（{ally_cnt} 友军关 / {solo_cnt} 孤军·驻防前哨关） |")
    lines.append("")
    lines.append("### 1.2 核心构筑循环图")
    lines.append("")
    lines.append("```mermaid")
    lines.append("flowchart LR")
    lines.append('    A["开局学派 4选1 + 进阶 A0~A10"] --> B["爬塔星图推进 (+1免费刷新 / 重置买次配额)"]')
    lines.append('    B --> C["三大随机池 (招募3 / 天赋4 / 科技4 · 定向3×权重)"]')
    lines.append('    C --> D["精锐装配 & 战术槽位 & 8条专精锻造(+) & 5组编队连携"]')
    lines.append('    D --> E["流派羁绊 (2/4/6阶) & 4大融合技 & 双英雄技能树"]')
    lines.append('    F["遗物密匣 / 精英 / 黑市 / 营地卸压"] --> E')
    lines.append('    E --> G["35张跨战役地图实战 (驻防前哨AI · 尤摩扬5重校准 · 防塔老兵/救援/信标)"]')
    lines.append('    G -->|"真胜负回传"| H["成对正负战利品3选1 & 远征勋章传承"]')
    lines.append("    H --> B")
    lines.append("```")
    lines.append("")
    lines.append("### 1.3 关键数值与 P0~P2 新增核心机制")
    lines.append("")
    lines.append("- **统一全池刷新与单层买次配额**：基础刷新 `70` 军费（远征殿堂「星区情报暗线」每级 `-5`，黑市总管半价）。每次进图推进步数重置 **单层购买配额（常规 2 次/层、黑市总管 3 次/层）**；支持锁定至多 `2` 个槽位，并可选定 `1` 名已解锁精锐开启 **定向专注**（`60%` 空投权重 + `3×` 天赋池出现权重）。")
    lines.append("- **三星晋升与全溅射归因**：门槛下调至 **`800`（★老兵）→ `2000`（★★精英）→ `3800`（★★★皇家王牌）**，仅 `3★` 额外 `+1` 护甲；`14` 码共享经验且 **英雄不抢分精锐经验**，脚本范围溅射通过 `EE_CV_SCRIPT_KILL` 精确归因击杀。")
    lines.append("- **敌军护甲 `+4` 封顶溢出血量**：所有敌方战斗单位总额外护甲严格封顶 `+4`（`EE_EnemyArmorCap`），超出部分按每点 `+8%` 生命折算至 `EE_EnemyArmorOverflowHP`（至高 12 层），杜绝护甲叠满后轻武器刮痧。")
    lines.append("- **续航生命、首次战败限制与负面卸压**：远征生命依进阶分为 `3 / 2 / 1 ❤`；同一战斗节点仅首次战败发放折算慰问金，重复挑战不再刷钱；自由练兵严格不计入路线与军费；商店与营地支持花费/免费卸除已叠加的负面负担。")
    lines.append("- **P2 新增四项战局机制**：**防御建筑老兵升级**（我方与联军防塔/地堡/要塞/光子炮台击杀 `3/8/16` 晋升 `★/★★/★★★`）、**动态前移前进哨站**（联军前哨肃清外围后向中场推进构筑前进地堡+防空塔）、**遇袭前哨营救事件**（`140s+` 生成限时 `90s` 遇袭前哨，解围可获精锐倒戈与全军士气爆发）、**可摧毁灾难反制信标**（高危灾难局生成 `GhostAcademy` 灾难信标，摧毁永久停灾并奖 `+160矿/+80气/+300XP`）。")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 二、流派体系：学派、羁绊、融合、专精锻造与编队连携")
    lines.append("")
    lines.append("### 2.1 开局远征学派（4 选 1）")
    lines.append("")
    lines.append("| 学派名称 | 流派定位 | 起步军费 / 刷新 | 正面配置 | 负面代价 | 核心被动与流派基数 |")
    lines.append("| :--- | :--- | :---: | :--- | :--- | :--- |")
    for d in catalog.COMMANDER_DOCTRINES:
        lines.append(
            f"| **{d['icon']} {d['name']}** | {d['subtitle']} | `{d['startCredits']}` 军费 / `{d['startFreeRerolls']}` 次 | "
            f"{d['loadoutSummary']} | {d['drawbackSummary']} | {d['passiveDesc']} |"
        )
    lines.append("")
    lines.append("![六大流派羁绊与融合网络](assets/diagrams/synergy.svg)")
    lines.append("")
    lines.append("### 2.2 六大核心构筑流派（2 / 4 / 6 阶羁绊共鸣）")
    lines.append("")
    lines.append("| 流派名称 | 全库标签源 | 2 件 · 初阶激活 | 4 件 · 核心质变 | 6 件 · 宗师领域 |")
    lines.append("| :--- | :---: | :--- | :--- | :--- |")
    for s in catalog.SYNERGIES:
        t2, t4, t6 = s["tiers"]
        tot = stats[s["id"]]["total"]
        lines.append(
            f"| **{s['icon']} {s['name']}** | `{tot}` 处 | **{t2['title']}**：{t2['desc']} | "
            f"**{t4['title']}**：{t4['desc']} | **{t6['title']}**：{t6['desc']} |"
        )
    lines.append("")
    lines.append("### 2.3 四大跨流派融合技（双流派 ≥ 2 自动解锁）")
    lines.append("")
    lines.append("| 融合技名称 | 触发条件 | 实战融合效果 |")
    lines.append("| :--- | :--- | :--- |")
    for h in catalog.HYBRID_SYNERGIES:
        lines.append(f"| **{h['icon']} {h['name']}** | `{h['reqLabel']}` | {h['desc']} |")
    lines.append("")
    lines.append("### 2.4 各流派标签在全系统中的供给分布")
    lines.append("")
    lines.append("| 流派 | 学派 | 精锐专属天赋 | 通用战法 | 英雄技能树 | 常规军备/改造 | 遗物 | 总标签源 |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for s in catalog.SYNERGIES:
        st = stats[s["id"]]
        lines.append(
            f"| **{s['icon']} {s['name']}** | {st['doc']} | {st['uperk']} | {st['dperk']} | "
            f"{st['hero']} | {st['reg']} | {st['rel']} | **{st['total']}** |"
        )
    lines.append("")
    lines.append("### 2.5 八条专精锻造轨道（`+` 精炼卡按主标签累计 · 每轨上限 7 层）")
    lines.append("")
    lines.append("| 轨道 | 每层效果 | 战术定位 |")
    lines.append("| :--- | :--- | :--- |")
    for ft in catalog.FORGE_TRACKS:
        lines.append(f"| **{ft['icon']} {ft['name']}** | {ft['perStack']} | {ft['desc']} |")
    lines.append("")
    lines.append("### 2.6 五组多兵种编队连携（同时解锁指定精锐自动生效）")
    lines.append("")
    unit_name_map = {u["id"]: u["name"] for u in catalog.UNITS}
    lines.append("| 编队连携 | 所需精锐兵种 | 激活效果 |")
    lines.append("| :--- | :--- | :--- |")
    for cb in catalog.SQUAD_COMBOS:
        req = " + ".join(unit_name_map.get(uid, uid) for uid in cb["requiredUnits"])
        lines.append(f"| **{cb['icon']} {cb['name']}** | {req} | {cb['desc']} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 三、13 种克哈皇家精锐、通用战法与双远征英雄")
    lines.append("")
    lines.append("### 3.1 克哈皇家精锐兵种档案（13 精锐 · 39 项专属天赋 · `800 / 2000 / 3800` XP 三星）")
    lines.append("")
    for u in catalog.UNITS:
        ico_file = UNIT_ICONS[u["id"]]
        unlock = "开局自带" if u.get("defaultUnlocked") else f"招募 `{u['unlockCost']}` 军费"
        lines.append(
            f"#### <img src=\"assets/icons/{ico_file}\" width=\"42\" height=\"42\" align=\"absmiddle\" /> "
            f"{u['name']}（{u['subtitle']}）"
        )
        lines.append("")
        lines.append(f"- **定位与造价**：{u['role']} ｜ `{u['inGameCost']}` ｜ {u['baseStats']} ｜ **{unlock}**")
        if u.get("activeSkill"):
            ask = u["activeSkill"]
            lines.append(f"- **主动技能 · {ask['name']}**（CD `{ask['cooldown']}`）：{ask['desc']}")
        lines.append("- **三星晋升**：" + " ｜ ".join(f"**{r['star']} {r['name']}**：{r['desc']}" for r in u["rankSkills"]))
        lines.append("")
        lines.append("| 专属天赋（3 选 2） | 军费 | 流派标签 | 效果说明 |")
        lines.append("| :--- | :---: | :--- | :--- |")
        for pk in u["perks"]:
            lines.append(f"| **{pk['name']}** | `{pk['cost']}` | {_tag_badges_md(pk['tags'])} | {pk['desc']} |")
        lines.append("")

    lines.append(f"### 3.2 通用精锐战法库（{len(catalog.DOCTRINE_PERKS)} 项 · 占用战术核心槽位）")
    lines.append("")
    lines.append("| 战法名称 | 适用范围 | 军费 | 流派标签 | 效果说明 |")
    lines.append("| :--- | :---: | :---: | :--- | :--- |")
    for dp in catalog.DOCTRINE_PERKS:
        lines.append(f"| **{dp['name']}** | {dp['unitName']} | `{dp['cost']}` | {_tag_badges_md(dp['tags'])} | {dp['desc']} |")
    lines.append("")

    lines.append("### 3.3 双远征英雄与 0.25s 主动指挥呼叫体系")
    lines.append("")
    hc = catalog.HERO_CONFIG
    lines.append(f"- **成长机制**：{hc['baseStats']} ｜ 升级曲线：`{' → '.join(str(x) for x in hc['levelCosts'])}` 军费 ｜ {hc['perLevelDesc']}")
    lines.append("- **指挥官战区呼叫技（Q / W / E · 0.25s 响应）**：")
    for cd in hc["commanderCalldowns"]:
        lines.append(f"  - **`[{cd['hotkey']}]` {cd['name']}**（CD `{cd['cooldown']}`）：{cd['desc']}")
    lines.append("")
    lines.append("| 英雄原型 | 定位与基础面板 | 专属主动技 |")
    lines.append("| :--- | :--- | :--- |")
    for ar in hc["archetypes"]:
        sks = "；".join(f"**[{a['hotkey']}] {a['name']}**（CD `{a['cooldown']}`）：{a['desc']}" for a in ar["activeSkills"])
        lines.append(
            f"| **{ar['icon']} {ar['name']}** (`{ar['unitType']}`) | "
            f"{ar['role']} · `{ar['baseLife']}血 / {ar['baseShield']}盾 / {ar['baseArmor']}甲` | {sks} |"
        )
    lines.append("")
    lines.append("| 阶位 | 选项 1 | 选项 2 | 选项 3 |")
    lines.append("| :---: | :--- | :--- | :--- |")
    for tier in hc["tiers"]:
        cells = []
        for sk in tier["skills"]:
            cells.append(f"{sk['icon']} **{sk['name']}** ({_tag_badges_md(sk['tags'])}): {sk['desc']}")
        lines.append(f"| **Lv.{tier['unlockLevel']} · {tier['title']}** | {' | '.join(cells)} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 四、常规军备与肉鸽遗物库")
    lines.append("")
    lines.append(f"### 4.1 常规军团军备与科技库（{len(catalog.REGULAR_UPGRADES)} 项 · 分 5 大类别）")
    lines.append("")
    lines.append("| 类别 | 名称 | 军费 | 流派标签 | 效果说明 |")
    lines.append("| :---: | :--- | :---: | :--- | :--- |")
    for rg in catalog.REGULAR_UPGRADES:
        lines.append(f"| {rg['categoryLabel']} | **{rg['name']}** | `{rg['cost']}` | {_tag_badges_md(rg['tags'])} | {rg['desc']} |")
    lines.append("")
    lines.append(f"### 4.2 肉鸽遗物图鉴（{len(catalog.RELICS)} 件 · 每持 2 件额外 +1 战术槽位）")
    lines.append("")
    lines.append("| 稀有度 | 遗物名称 | 流派标签 | 效果说明 |")
    lines.append("| :---: | :--- | :--- | :--- |")
    for rel in catalog.RELICS:
        lines.append(
            f"| `{RARITY_LABELS[rel['rarity']]}` | {rel['icon']} **{rel['name']}** | "
            f"{_tag_badges_md(rel['tags'])} | {rel['desc']} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 五、负面负担、诅咒、契约、突变、进阶 A0~A10 与尤摩扬校准")
    lines.append("")
    lines.append(f"### 5.1 远征负面负担（{len(catalog.DRAWBACKS)} 种 · 一正一负成对抉择可叠加代价）")
    lines.append("")
    lines.append("| 负担名称 | 叠层上限 | 单层代价 | 详细机制（含商店/营地卸压） |")
    lines.append("| :--- | :---: | :--- | :--- |")
    for db in catalog.DRAWBACKS:
        lines.append(f"| {db['icon']} **{db['name']}** | `{db['maxStacks']} 层` | {db['perStack']} | {db['desc']} |")
    lines.append("")
    lines.append(f"### 5.2 持续诅咒（{len(catalog.CURSES)} 种）与自选高风险契约（{len(catalog.CONTRACTS)} 项）")
    lines.append("")
    lines.append("| 诅咒名称 | 持续负面效果（可在商店或营地净化） |")
    lines.append("| :--- | :--- |")
    for cs in catalog.CURSES:
        lines.append(f"| {cs['icon']} **{cs['name']}** | {cs['desc']} |")
    lines.append("")
    lines.append("| 战区契约 | 军费加成 | 额外挑战规则 |")
    lines.append("| :--- | :---: | :--- |")
    for ct in catalog.CONTRACTS:
        lines.append(f"| **{ct['name']}** | `+{ct['bonusPct']}%` | {ct['desc']} |")
    lines.append("")
    lines.append(f"### 5.3 随机战场突变因子（{len(catalog.MUTATORS)} 种）与八层威胁递进")
    lines.append("")
    lines.append("| 突变因子 | 类型 | 赏金加成 | 局内规则效果 |")
    lines.append("| :--- | :---: | :---: | :--- |")
    for mut in catalog.MUTATORS:
        lines.append(f"| **{mut['name']}** | {POL_LABELS[mut['polarity']]} | `+{mut['bonusPct']}%` | {mut['desc']} |")
    lines.append("")
    lines.append("| 威胁层级 | 名称 | 属性与反扑压力说明 |")
    lines.append("| :---: | :--- | :--- |")
    for th in catalog.THREAT_TIERS:
        lines.append(f"| **Lv.{th['level']}** | {th['label']} | {th['desc']} |")
    lines.append("")
    lines.append("### 5.4 进阶难度等级（A0 ~ A10）")
    lines.append("")
    lines.append("| 进阶 | 名称 | 续航生命 | 通关勋章加奖 | 规则变化 |")
    lines.append("| :---: | :--- | :---: | :---: | :--- |")
    for asc in catalog.ASCENSION_TIERS:
        lines.append(
            f"| **A{asc['level']}** | {asc['name']} | `{asc['maxLives']} ❤` | "
            f"`+{asc['medalBonus']}` | {asc['desc']} |"
        )
    lines.append("")
    lines.append("### 5.5 《尤摩扬狂潮 v1.30》27 关五重敌军强度校准")
    lines.append("")
    lines.append("1. **SC2 原生难度降一档**：`EE_ApplyDifficultyAndSpeed` 自动将残酷→困难、困难→普通、普通→简单，中和尤摩扬原版翻倍建筑血量与密集波次。")
    lines.append("2. **威胁与进阶增益折半 + 血量上限封顶**：`EE_ApplyEnemyContractsAndMutators` 对尤摩扬地图折半威胁与进阶乘法系数，严格锁定 `hpMult <= 2.4`。")
    lines.append("3. **早期柔化护航**：在简单或早期低难度对尤摩扬敌军挂载 `EE_Umojan_EnemySoften`（-8% 生命 / -10% 伤害 / -5% 攻速）。")
    lines.append("4. **暗黑魔将降温**：暗影魔将生命倍率下调至 `1.45x`。")
    lines.append("5. **抑制额外空袭波次**：Lv.5+ 威胁额外反扑小队关闭，奇袭冷却延长至 `200s`。")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 六、战区机制、驻防前哨 AI、事件营地、传承与 35 张远征地图")
    lines.append("")
    lines.append("### 6.1 联军驻防前哨 AI（3 模式）与 P2 战局演化")
    lines.append("")
    lines.append("| 模式 | 代码 | 覆盖范围与部署机制 |")
    lines.append("| :--- | :---: | :--- |")
    for am in catalog.AI_ALLY_MODES:
        lines.append(f"| **{am['label']}** | `Word29={am['code']}` | {am['desc']} |")
    lines.append("")
    lines.append("- **前哨协同与重建**：地形净空选址避开矿区气矿；SCV 零矿损抢修；同步玩家攻防科技与 ShieldWall/震撼弹；主防基地并每 110~135s 派半兵力试探推进；105s 单建筑安全重建。")
    lines.append("- **P2 动态前移前进哨站**：游戏 `180s` 后若我方主力推进至距基地 ≥26 码且外围 `16` 码无敌，前哨自动在推进侧加筑前进碉堡 + 防空导弹塔（至多 2 座）与护卫分队。")
    lines.append("")
    lines.append(f"### 6.2 通用战区机制（{len(catalog.MECHANICS)} 种）与特色地图专属机制（{len(catalog.SPECIAL_MECHANICS)} 种）")
    lines.append("")
    lines.append("| 通用机制 | 适用/类型 | 效果说明 |")
    lines.append("| :--- | :---: | :--- |")
    for mc in catalog.MECHANICS:
        tag = "友军专属" if mc.get("allyOnly") else MECH_POL.get(mc.get("polarity", ""), "常规增益")
        lines.append(f"| **{mc['name']}** | {tag} | {mc['desc']} |")
    lines.append("")
    mname_map = {m["id"]: m["name"] for m in catalog.MISSIONS}
    lines.append("| 专属机制 | 适用关卡 | 效果说明 |")
    lines.append("| :--- | :--- | :--- |")
    for sm in catalog.SPECIAL_MECHANICS:
        mnames = "、".join(mname_map.get(mid, mid) for mid in sm["missionIds"])
        lines.append(f"| **{sm['name']}** | {mnames} | {sm['desc']} |")
    lines.append("")
    lines.append(f"### 6.3 战术事件（{len(catalog.TACTICAL_EVENTS)} 种）与整备营地（{len(catalog.CAMP_ACTIONS)} 种）")
    lines.append("")
    for ev in catalog.TACTICAL_EVENTS.values():
        lines.append(f"- **{ev['title']}**：{ev['desc']}")
        for ch in ev["choices"]:
            lines.append(f"  - {ch['label']}")
    lines.append("")
    lines.append("| 营地行动 | 费用 | 效果说明 |")
    lines.append("| :--- | :---: | :--- |")
    for ca in catalog.CAMP_ACTIONS:
        cstr = "免费" if ca["cost"] == 0 else f"`{ca['cost']}` 军费"
        lines.append(f"| **{ca['title']}** | {cstr} | {ca['desc']} |")
    lines.append("")
    lines.append(f"### 6.4 远征殿堂 · 局外永久传承（{len(catalog.META_UPGRADES)} 项）")
    lines.append("")
    lines.append("| 传承项目 | 最高级 | 勋章阶梯消耗 | 单级与满级效果 |")
    lines.append("| :--- | :---: | :---: | :--- |")
    for mu in catalog.META_UPGRADES:
        lines.append(f"| {mu['icon']} **{mu['name']}** | Lv.{mu['maxLevel']} | `{_meta_cost_seq(mu)}` | {mu['desc']} |")
    lines.append("")
    lines.append(f"### 6.5 跨三大战役 {len(catalog.MISSIONS)} 张远征地图总表（{umojan_cnt} 尤摩扬重制 + 4 虫心 + 4 虚空）")
    lines.append("")
    lines.append("| 层级 | 关卡名 | 战役 / 版本 | 友军与机制特征 | 难度 | 基础赏金 | 战区简报 |")
    lines.append("| :---: | :--- | :--- | :--- | :---: | :---: | :--- |")
    for m in catalog.MISSIONS:
        ed = "尤摩扬重制" if m.get("mapEdition") == "umojan" else "原版泰伦换装"
        ally = f"友军({m['allyDesc']})" if m.get("hasAlly") else "孤军(可启驻防AI)"
        stars = "★" * int(m.get("difficultyStars", 2))
        lines.append(
            f"| Tier {m['tier']} | **{m['name']}** ({m['enName']}) | {m['campaign']}·{ed} | "
            f"{ally} | {stars} | `{m['baseReward']}` | {m['summary']} |"
        )
    lines.append("")
    return "\n".join(lines) + "\n"


def build_html(stats: dict[str, dict[str, int]]) -> str:
    total_perks = sum(len(u["perks"]) for u in catalog.UNITS)
    umojan_cnt = sum(1 for m in catalog.MISSIONS if m.get("mapEdition") == "umojan")
    ally_cnt = sum(1 for m in catalog.MISSIONS if m.get("hasAlly"))
    solo_cnt = len(catalog.MISSIONS) - ally_cnt
    arch_svg = _read_diagram_svg("architecture.svg")
    syn_svg = _read_diagram_svg("synergy.svg")
    spire_svg = _read_diagram_svg("spire.svg")

    filter_btns = ['<button class="filter-btn active" data-tag="all">全部流派</button>']
    for s in catalog.SYNERGIES:
        cnt = stats[s["id"]]["total"]
        filter_btns.append(
            f'<button class="filter-btn" data-tag="{_esc(s["id"])}" style="--accent:{_esc(s["color"])}">'
            f'{s["icon"]} {_esc(s["name"])} <span class="cnt">{cnt}</span></button>'
        )

    doctrine_cards = []
    for d in catalog.COMMANDER_DOCTRINES:
        tags_str = " ".join(d.get("bonusTags", []))
        doctrine_cards.append(
            f'<article class="card filterable" data-tags="{_esc(tags_str)}">'
            f'<div class="card-head"><div class="doc-title"><span class="big-ico">{d["icon"]}</span>'
            f'<div><h3>{_esc(d["name"])}</h3><div class="sub">{_esc(d["subtitle"])}</div></div></div>'
            f'<div class="pill-row"><span class="mini-pill gold">{d["startCredits"]} 军费</span>'
            f'<span class="mini-pill cyan">{d["startFreeRerolls"]} 刷新</span></div></div>'
            f'<div class="tag-line">{_tag_chips_html(d.get("bonusTags", []))}</div>'
            f'<p class="desc"><strong>正面：</strong>{_esc(d["loadoutSummary"])}</p>'
            f'<p class="desc" style="color:#fca5a5"><strong>代价：</strong>{_esc(d["drawbackSummary"])}</p>'
            f'<p class="muted" style="margin-top:6px">{_esc(d["passiveDesc"])}</p></article>'
        )

    synergy_cards = []
    for s in catalog.SYNERGIES:
        tier_rows = "".join(
            f'<div class="tier-item"><span class="tier-badge" style="border-color:{_esc(s["color"])};color:{_esc(s["color"])}">'
            f'{t["count"]}件</span><div><strong>{_esc(t["title"])}</strong><div class="muted">{_esc(t["desc"])}</div></div></div>'
            for t in s["tiers"]
        )
        synergy_cards.append(
            f'<article class="card filterable" data-tags="{_esc(s["id"])}">'
            f'<div class="card-head"><h3>{s["icon"]} {_esc(s["name"])}</h3>'
            f'<span class="mini-pill">共 {stats[s["id"]]["total"]} 源</span></div>'
            f'<div class="tier-list">{tier_rows}</div></article>'
        )

    hybrid_cards = []
    for h in catalog.HYBRID_SYNERGIES:
        req_tags = " ".join(h["requires"].keys())
        hybrid_cards.append(
            f'<article class="card mini-card filterable" data-tags="{_esc(req_tags)}">'
            f'<div class="card-head"><strong>{h["icon"]} {_esc(h["name"])}</strong>'
            f'<span class="mini-pill purple">{_esc(h["reqLabel"])}</span></div>'
            f'<p class="desc">{_esc(h["desc"])}</p></article>'
        )

    max_tot = max((v["total"] for v in stats.values()), default=1)
    supply_rows = []
    for s in catalog.SYNERGIES:
        st = stats[s["id"]]
        segs = []
        for cls_name, cnt in (
            ("seg-doc", st["doc"]),
            ("seg-uperk", st["uperk"]),
            ("seg-dperk", st["dperk"]),
            ("seg-hero", st["hero"]),
            ("seg-reg", st["reg"]),
            ("seg-rel", st["rel"]),
        ):
            if cnt > 0:
                w = round(cnt / max_tot * 100, 2)
                segs.append(f'<div class="{cls_name}" style="width:{w}%" title="{cnt}"></div>')
        supply_rows.append(
            f'<div class="supply-row"><div class="supply-label">{s["icon"]} {_esc(s["name"])}</div>'
            f'<div class="supply-track">{"".join(segs)}</div>'
            f'<div class="supply-num">{st["total"]} 处</div></div>'
        )

    forge_cards = "".join(
        f'<article class="card mini-card filterable" data-tags="">'
        f'<div class="card-head"><strong>{ft["icon"]} {_esc(ft["name"])}</strong>'
        f'<span class="mini-pill cyan">{_esc(ft["perStack"])}</span></div>'
        f'<p class="desc">{_esc(ft["desc"])}</p></article>'
        for ft in catalog.FORGE_TRACKS
    )

    unit_name_map = {u["id"]: u["name"] for u in catalog.UNITS}
    combo_cards = "".join(
        f'<article class="card mini-card filterable" data-tags="">'
        f'<div class="card-head"><strong>{cb["icon"]} {_esc(cb["name"])}</strong>'
        f'<span class="mini-pill gold">{" + ".join(_esc(unit_name_map.get(uid, uid)) for uid in cb["requiredUnits"])}</span></div>'
        f'<p class="desc">{_esc(cb["desc"])}</p></article>'
        for cb in catalog.SQUAD_COMBOS
    )

    unit_cards = []
    for u in catalog.UNITS:
        utags = sorted({t for pk in u["perks"] for t in pk.get("tags", [])})
        badge = '<span class="mini-pill green">开局自带</span>' if u.get("defaultUnlocked") else f'<span class="mini-pill gold">招募 {u["unlockCost"]} 军费</span>'
        active_html = ""
        if u.get("activeSkill"):
            ask = u["activeSkill"]
            active_html = (
                f'<div class="callout-box gold" style="margin:6px 0 0;padding:7px 10px;font-size:12px">'
                f'<strong>主动技 · {_esc(ask["name"])}</strong>（CD {_esc(ask["cooldown"])}）：{_esc(ask["desc"])}</div>'
            )
        rank_html = "".join(
            f'<div class="rank-row"><span class="star-pill">{_esc(r["star"])}</span>'
            f'<strong>{_esc(r["name"])}</strong><span class="muted">{_esc(r["desc"])}</span></div>'
            for r in u["rankSkills"]
        )
        perk_html = "".join(
            f'<div class="perk-box filterable-sub" data-tags="{_esc(" ".join(pk.get("tags", [])))}">'
            f'<div class="perk-top"><strong>{_esc(pk["name"])}</strong><span class="cost-tag">{pk["cost"]} 军费</span></div>'
            f'<div class="tag-line">{_tag_chips_html(pk.get("tags", []))}</div>'
            f'<div class="muted">{_esc(pk["desc"])}</div></div>'
            for pk in u["perks"]
        )
        unit_cards.append(
            f'<article class="card unit-card filterable" data-tags="{_esc(" ".join(utags))}">'
            f'<div class="unit-header"><img class="unit-icon" src="{_icon_data_uri(u["id"])}" alt="{_esc(u["name"])}" />'
            f'<div class="unit-meta"><div class="unit-title-row"><h3>{_esc(u["name"])}</h3>{badge}</div>'
            f'<div class="sub">{_esc(u["subtitle"])}</div>'
            f'<div class="pill-row"><span class="mini-pill cyan">{_esc(u["role"])}</span>'
            f'<span class="mini-pill">{_esc(u["inGameCost"])}</span>'
            f'<span class="mini-pill">{_esc(u["baseStats"])}</span></div>{active_html}</div></div>'
            f'<div class="unit-body"><div class="rank-panel"><div class="panel-cap">三星晋升（800 / 2000 / 3800 XP）</div>{rank_html}</div>'
            f'<div class="perk-panel"><div class="panel-cap">专属天赋（3 选 2 装配）</div>{perk_html}</div></div></article>'
        )

    doc_perk_cards = "".join(
        f'<article class="card mini-card filterable" data-tags="{_esc(" ".join(dp.get("tags", [])))}">'
        f'<div class="card-head"><strong>{_esc(dp["name"])}</strong><span class="cost-tag">{dp["cost"]} 军费</span></div>'
        f'<div class="tag-line"><span class="cat-badge doctrine">{_esc(dp["unitName"])}</span>{_tag_chips_html(dp.get("tags", []))}</div>'
        f'<p class="desc">{_esc(dp["desc"])}</p></article>'
        for dp in catalog.DOCTRINE_PERKS
    )

    hc = catalog.HERO_CONFIG
    hero_calls = "".join(
        f'<div class="perk-box"><div class="perk-top"><strong>[{_esc(cd["hotkey"])}] {_esc(cd["name"])}</strong>'
        f'<span class="mini-pill cyan">CD {_esc(cd["cooldown"])}</span></div>'
        f'<div class="muted">{_esc(cd["desc"])}</div></div>'
        for cd in hc["commanderCalldowns"]
    )
    hero_archetypes = "".join(
        f'<div class="perk-box"><div class="perk-top"><strong>{ar["icon"]} {_esc(ar["name"])}</strong>'
        f'<span class="mini-pill gold">{ar["baseLife"]}血 / {ar["baseShield"]}盾 / {ar["baseArmor"]}甲</span></div>'
        f'<div class="muted" style="margin-bottom:4px">{_esc(ar["subtitle"])}</div>'
        + "".join(f'<div class="muted">• <strong>[{_esc(a["hotkey"])}] {_esc(a["name"])}</strong> ({_esc(a["cooldown"])}): {_esc(a["desc"])}</div>' for a in ar["activeSkills"])
        + "</div>"
        for ar in hc["archetypes"]
    )
    hero_tiers = "".join(
        f'<div class="rank-row"><span class="star-pill">Lv.{t["unlockLevel"]}</span><strong>{_esc(t["title"])}</strong>'
        + "".join(f'<div class="muted">• {sk["icon"]} <strong>{_esc(sk["name"])}</strong>：{_esc(sk["desc"])}</div>' for sk in t["skills"])
        + "</div>"
        for t in hc["tiers"]
    )
    hero_card = (
        f'<article class="card unit-card filterable" data-tags="ace blast frenzy shield ally drop" style="margin-top:14px">'
        f'<div class="unit-header"><div class="logo" style="width:64px;height:64px;font-size:24px">英雄</div>'
        f'<div class="unit-meta"><div class="unit-title-row"><h3>{_esc(hc["name"])}（双英雄自由切换）</h3>'
        f'<span class="mini-pill green">全 35 关 0 人口参战</span></div>'
        f'<div class="sub">{_esc(hc["baseStats"])} · {_esc(hc["perLevelDesc"])}</div>'
        f'<div class="pill-row"><span class="mini-pill gold">升级曲线：{" → ".join(str(x) for x in hc["levelCosts"])}</span></div></div></div>'
        f'<div class="unit-body"><div class="rank-panel"><div class="panel-cap">双英雄原型与 Q/W/E 呼叫技</div>{hero_calls}{hero_archetypes}</div>'
        f'<div class="perk-panel"><div class="panel-cap">5 阶 × 3 选 1 技能树</div>{hero_tiers}</div></div></article>'
    )

    cat_counts: dict[str, int] = {}
    for rg in catalog.REGULAR_UPGRADES:
        cat_counts[rg["category"]] = cat_counts.get(rg["category"], 0) + 1
    reg_cards = "".join(
        f'<article class="card mini-card filterable reg-item" data-cat="{_esc(rg["category"])}" data-tags="{_esc(" ".join(rg.get("tags", [])))}">'
        f'<div class="card-head"><strong>{_esc(rg["name"])}</strong><span class="cost-tag">{rg["cost"]} 军费</span></div>'
        f'<div class="tag-line"><span class="cat-badge {_esc(rg["category"])}">{_esc(rg["categoryLabel"])}</span>{_tag_chips_html(rg.get("tags", []))}</div>'
        f'<p class="desc">{_esc(rg["desc"])}</p></article>'
        for rg in catalog.REGULAR_UPGRADES
    )

    relic_cards = "".join(
        f'<article class="card mini-card filterable relic-{_esc(rel["rarity"])}" data-tags="{_esc(" ".join(rel.get("tags", [])))}">'
        f'<div class="card-head"><strong>{rel["icon"]} {_esc(rel["name"])}</strong>'
        f'<span class="rarity-badge {_esc(rel["rarity"])}">{RARITY_LABELS[rel["rarity"]]}</span></div>'
        f'<div class="tag-line">{_tag_chips_html(rel.get("tags", []))}</div>'
        f'<p class="desc">{_esc(rel["desc"])}</p></article>'
        for rel in catalog.RELICS
    )

    drawback_cards = "".join(
        f'<article class="card mini-card curse-card filterable" data-tags="">'
        f'<div class="card-head"><strong>{db["icon"]} {_esc(db["name"])}</strong>'
        f'<span class="mini-pill red">上限 {db["maxStacks"]} 层</span></div>'
        f'<div class="muted">{_esc(db["perStack"])}</div><p class="desc">{_esc(db["desc"])}</p></article>'
        for db in catalog.DRAWBACKS
    )
    curse_cards = "".join(
        f'<article class="card mini-card curse-card filterable" data-tags="">'
        f'<div class="card-head"><strong>{cs["icon"]} {_esc(cs["name"])}</strong><span class="mini-pill red">持续诅咒</span></div>'
        f'<p class="desc">{_esc(cs["desc"])}</p></article>'
        for cs in catalog.CURSES
    )
    contract_cards = "".join(
        f'<article class="card mini-card contract-card filterable" data-tags="">'
        f'<div class="card-head"><strong>{_esc(ct["name"])}</strong><span class="mini-pill gold">+{ct["bonusPct"]}% 军费</span></div>'
        f'<p class="desc">{_esc(ct["desc"])}</p></article>'
        for ct in catalog.CONTRACTS
    )
    mut_rows = "".join(
        f'<tr class="filterable-row"><td><strong>{_esc(m["name"])}</strong></td>'
        f'<td><span class="pol-badge {_esc(m["polarity"])}">{POL_LABELS[m["polarity"]]}</span></td>'
        f'<td><code>+{m["bonusPct"]}%</code></td><td>{_esc(m["desc"])}</td></tr>'
        for m in catalog.MUTATORS
    )
    asc_rows = "".join(
        f'<tr class="filterable-row"><td><strong>A{a["level"]}</strong> · {_esc(a["name"])}</td>'
        f'<td><code>{a["maxLives"]} ❤</code></td><td><code>+{a["medalBonus"]}</code></td><td>{_esc(a["desc"])}</td></tr>'
        for a in catalog.ASCENSION_TIERS
    )

    mech_rows = "".join(
        f'<tr class="filterable-row"><td><strong>{_esc(mc["name"])}</strong></td>'
        f'<td><span class="pol-badge {"positive" if mc.get("allyOnly") else ("challenge" if mc.get("polarity")=="hazard" else "mixed")}">'
        f'{"友军专属" if mc.get("allyOnly") else MECH_POL.get(mc.get("polarity",""), "常规增益")}</span></td>'
        f'<td>{_esc(mc["desc"])}</td></tr>'
        for mc in catalog.MECHANICS
    )
    mname_map = {m["id"]: m["name"] for m in catalog.MISSIONS}
    smech_rows = "".join(
        f'<tr class="filterable-row"><td><strong>{_esc(sm["name"])}</strong></td>'
        f'<td>{_esc("、".join(mname_map.get(mid, mid) for mid in sm["missionIds"]))}</td>'
        f'<td>{_esc(sm["desc"])}</td></tr>'
        for sm in catalog.SPECIAL_MECHANICS
    )

    event_cards = "".join(
        f'<article class="card mini-card filterable" data-tags=""><h4>{_esc(ev["title"])}</h4>'
        f'<p class="muted">{_esc(ev["desc"])}</p><ul class="ev-list">'
        + "".join(f'<li>{_esc(ch["label"])}{"<span class=curse-tag>+诅咒</span>" if ch.get("addsCurse") else ""}</li>' for ch in ev["choices"])
        + "</ul></article>"
        for ev in catalog.TACTICAL_EVENTS.values()
    )
    camp_cards = "".join(
        f'<article class="card mini-card filterable" data-tags=""><div class="card-head"><strong>{_esc(ca["title"])}</strong>'
        f'<span class="cost-tag">{"免费" if ca["cost"] == 0 else str(ca["cost"]) + " 军费"}</span></div>'
        f'<p class="desc">{_esc(ca["desc"])}</p></article>'
        for ca in catalog.CAMP_ACTIONS
    )
    meta_cards = "".join(
        f'<article class="card mini-card filterable" data-tags=""><div class="card-head"><strong>{mu["icon"]} {_esc(mu["name"])}</strong>'
        f'<span class="mini-pill gold">Lv.{mu["maxLevel"]}</span></div>'
        f'<div class="muted" style="margin:4px 0">勋章阶梯：{_esc(_meta_cost_seq(mu))} ｜ {_esc(mu["perLevelDesc"])}</div>'
        f'<p class="desc">{_esc(mu["desc"])}</p></article>'
        for mu in catalog.META_UPGRADES
    )
    ally_mode_cards = "".join(
        f'<article class="card mini-card filterable" data-tags="ally"><div class="card-head"><strong>{_esc(am["label"])}</strong>'
        f'<span class="mini-pill green">Word29={am["code"]}</span></div>'
        f'<p class="desc">{_esc(am["desc"])}</p></article>'
        for am in catalog.AI_ALLY_MODES
    )

    mission_rows = []
    for m in catalog.MISSIONS:
        ed = "尤摩扬重制" if m.get("mapEdition") == "umojan" else "原版泰伦换装"
        ally = f"友军({m['allyDesc']})" if m.get("hasAlly") else "孤军(可启驻防AI)"
        stars = "★" * int(m.get("difficultyStars", 2))
        hl = f'<div class="muted" style="margin-top:2px">✨ {_esc(m["umojanHighlights"])}</div>' if m.get("umojanHighlights") else ""
        mission_rows.append(
            f'<tr class="filterable-row"><td>Tier {m["tier"]}</td>'
            f'<td><strong>{_esc(m["name"])}</strong> <span class="muted">({_esc(m["enName"])})</span></td>'
            f'<td>{_esc(m["campaign"])} · {_esc(ed)}</td><td>{_esc(ally)}</td>'
            f'<td><span class="gold-txt">{stars}</span></td><td><code>{m["baseReward"]}</code></td>'
            f'<td>{_esc(m["summary"])}{hl}</td></tr>'
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>《精锐纪元》v0.3.2-dev 全系统图文百科</title>
<style>
  :root {{
    --bg: #070b14; --card: rgba(15, 24, 43, 0.92); --card2: #0d1629;
    --border: rgba(94, 155, 255, 0.22); --text: #e2ecf9; --muted: #93a8c9;
    --cyan: #38bdf8; --gold: #facc15; --purple: #c084fc; --green: #34d399;
    --red: #f87171; --orange: #fb923c;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0; color: var(--text); line-height: 1.55;
    font-family: "PingFang SC", "Microsoft YaHei UI", "Segoe UI", sans-serif;
    background: radial-gradient(circle at 18% 0%, #112447 0%, #070b14 55%, #04070d 100%);
  }}
  .hero {{ padding: 28px 28px 20px; border-bottom: 1px solid var(--border); background: linear-gradient(180deg, rgba(16,34,65,0.85), rgba(7,11,20,0.95)); }}
  .hero-inner {{ max-width: 1320px; margin: 0 auto; }}
  .hero-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .logo {{ width: 48px; height: 48px; border-radius: 12px; display: grid; place-items: center; background: linear-gradient(135deg, #0284c7, #38bdf8 55%, #facc15); color: #06101f; font-weight: 900; font-size: 19px; box-shadow: 0 0 22px rgba(56,189,248,0.45); flex-shrink: 0; }}
  h1 {{ margin: 0; font-size: 24px; letter-spacing: 0.4px; }}
  .sub-hero {{ color: var(--muted); font-size: 13px; margin-top: 4px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 10px; margin-top: 18px; }}
  .kpi {{ background: rgba(12, 22, 42, 0.9); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; }}
  .kpi .num {{ font-size: 21px; font-weight: 800; color: var(--cyan); }}
  .kpi .lbl {{ font-size: 12px; color: var(--muted); }}
  .sticky-bar {{ position: sticky; top: 0; z-index: 30; backdrop-filter: blur(12px); background: rgba(7, 11, 20, 0.94); border-bottom: 1px solid var(--border); padding: 10px 28px; }}
  .sticky-inner {{ max-width: 1320px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }}
  .nav-search-row {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }}
  .nav-links {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  .nav-links a {{ color: var(--muted); text-decoration: none; font-size: 13px; padding: 5px 10px; border-radius: 8px; border: 1px solid transparent; transition: 0.15s; }}
  .nav-links a:hover {{ color: var(--text); background: rgba(56,189,248,0.12); border-color: rgba(56,189,248,0.35); }}
  .search-input {{ background: #0b1426; border: 1px solid var(--border); color: var(--text); padding: 7px 12px; border-radius: 8px; min-width: 260px; font-size: 13px; outline: none; }}
  .search-input:focus {{ border-color: var(--cyan); box-shadow: 0 0 0 2px rgba(56,189,248,0.2); }}
  .filter-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .filter-label {{ font-size: 12px; color: var(--muted); }}
  .filter-btn {{ background: rgba(15, 25, 45, 0.9); border: 1px solid var(--border); color: var(--text); padding: 5px 11px; border-radius: 999px; font-size: 12px; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }}
  .filter-btn .cnt {{ background: rgba(255,255,255,0.08); padding: 1px 6px; border-radius: 999px; font-size: 11px; }}
  .filter-btn.active {{ border-color: var(--accent, var(--cyan)); background: rgba(56,189,248,0.18); font-weight: 700; }}
  main {{ max-width: 1320px; margin: 0 auto; padding: 22px 28px 60px; }}
  section {{ margin-bottom: 42px; scroll-margin-top: 112px; }}
  .sec-head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 8px; flex-wrap: wrap; }}
  .sec-head h2 {{ margin: 0; font-size: 20px; color: var(--cyan); }}
  .sec-head .hint {{ font-size: 12.5px; color: var(--muted); }}
  h3.subsec {{ margin: 22px 0 12px; font-size: 16px; color: #bae6fd; }}
  .diagram-wrap {{ background: #070e1c; border: 1px solid var(--border); border-radius: 14px; padding: 12px; overflow-x: auto; margin-bottom: 18px; text-align: center; }}
  .diagram-wrap svg {{ max-width: 100%; height: auto; display: block; margin: 0 auto; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 14px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 12px; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 8px; }}
  .card h3, .card h4 {{ margin: 0; font-size: 15.5px; }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .desc {{ margin: 8px 0 0; font-size: 13px; color: #d5e2f5; }}
  .muted {{ font-size: 12.5px; color: var(--muted); }}
  .doc-title {{ display: flex; align-items: center; gap: 10px; }}
  .big-ico {{ font-size: 26px; }}
  .pill-row {{ display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }}
  .mini-pill {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; border: 1px solid var(--border); background: rgba(15, 25, 45, 0.9); color: var(--text); white-space: nowrap; }}
  .mini-pill.gold {{ border-color: rgba(250,204,21,0.45); color: #fef08a; }}
  .mini-pill.cyan {{ border-color: rgba(56,189,248,0.45); color: #bae6fd; }}
  .mini-pill.green {{ border-color: rgba(52,211,153,0.45); color: #a7f3d0; }}
  .mini-pill.purple {{ border-color: rgba(192,132,252,0.45); color: #e9d5ff; }}
  .mini-pill.red {{ border-color: rgba(248,113,113,0.5); color: #fecaca; background: rgba(127,29,29,0.35); }}
  .tag-line {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin: 6px 0; }}
  .tag-chip {{ font-size: 11px; padding: 1px 7px; border-radius: 999px; border: 1px solid; background: rgba(7,11,20,0.7); }}
  .cost-tag {{ font-size: 11.5px; color: var(--gold); font-weight: 700; white-space: nowrap; }}
  .tier-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 8px; }}
  .tier-item {{ display: flex; gap: 10px; align-items: flex-start; font-size: 12.5px; background: rgba(7,11,20,0.45); padding: 7px 9px; border-radius: 8px; }}
  .tier-badge {{ font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 6px; border: 1px solid; white-space: nowrap; }}
  .supply-chart {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; margin-top: 14px; }}
  .supply-legend {{ display: flex; gap: 14px; flex-wrap: wrap; font-size: 11.5px; color: var(--muted); margin-bottom: 10px; }}
  .supply-legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: middle; }}
  .supply-row {{ display: grid; grid-template-columns: 120px 1fr 58px; align-items: center; gap: 12px; margin: 7px 0; }}
  .supply-label {{ font-size: 13px; font-weight: 700; }}
  .supply-track {{ display: flex; height: 14px; border-radius: 7px; overflow: hidden; background: #0a1222; border: 1px solid rgba(255,255,255,0.06); }}
  .seg-doc {{ background: #facc15; }} .seg-uperk {{ background: #38bdf8; }} .seg-dperk {{ background: #c084fc; }} .seg-hero {{ background: #f472b6; }} .seg-reg {{ background: #34d399; }} .seg-rel {{ background: #fb923c; }}
  .supply-num {{ font-size: 12px; text-align: right; color: var(--muted); }}
  .unit-card {{ display: flex; flex-direction: column; gap: 12px; }}
  .unit-header {{ display: flex; gap: 14px; align-items: center; }}
  .unit-icon {{ width: 64px; height: 64px; border-radius: 10px; border: 1px solid rgba(250,204,21,0.5); flex-shrink: 0; background: #081020; }}
  .unit-title-row {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
  .unit-body {{ display: grid; grid-template-columns: 1fr 1.15fr; gap: 12px; }}
  @media (max-width: 900px) {{ .unit-body {{ grid-template-columns: 1fr; }} }}
  .rank-panel, .perk-panel {{ background: rgba(7, 12, 24, 0.6); border: 1px solid rgba(94,155,255,0.14); border-radius: 10px; padding: 10px; display: flex; flex-direction: column; gap: 7px; }}
  .panel-cap {{ font-size: 11.5px; color: var(--cyan); font-weight: 700; border-bottom: 1px solid rgba(94,155,255,0.14); padding-bottom: 4px; }}
  .rank-row {{ display: flex; flex-direction: column; gap: 2px; font-size: 12px; padding-bottom: 4px; border-bottom: 1px dashed rgba(255,255,255,0.06); }}
  .rank-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
  .star-pill {{ color: var(--gold); font-weight: 800; font-size: 11px; margin-right: 4px; }}
  .perk-box {{ background: rgba(15, 24, 43, 0.75); border: 1px solid rgba(94,155,255,0.16); border-radius: 8px; padding: 8px; }}
  .perk-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 12.5px; }}
  .cat-badge {{ font-size: 11px; padding: 1px 7px; border-radius: 5px; font-weight: 700; }}
  .cat-badge.armory {{ background: rgba(250,204,21,0.16); color: #fef08a; }}
  .cat-badge.lab {{ background: rgba(56,189,248,0.16); color: #bae6fd; }}
  .cat-badge.special {{ background: rgba(192,132,252,0.18); color: #e9d5ff; }}
  .cat-badge.unit_mod {{ background: rgba(251,146,60,0.18); color: #fed7aa; }}
  .cat-badge.coalition {{ background: rgba(52,211,153,0.18); color: #a7f3d0; }}
  .cat-badge.doctrine {{ background: rgba(250,204,21,0.18); color: #fde047; }}
  .subtabs {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }}
  .subtab {{ background: #0d1629; border: 1px solid var(--border); color: var(--muted); padding: 5px 11px; border-radius: 8px; font-size: 12px; cursor: pointer; }}
  .subtab.active {{ color: var(--text); border-color: var(--cyan); background: rgba(56,189,248,0.16); font-weight: 700; }}
  .rarity-badge {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; font-weight: 700; }}
  .rarity-badge.epic {{ background: rgba(192,132,252,0.22); color: #e9d5ff; border: 1px solid rgba(192,132,252,0.5); }}
  .rarity-badge.rare {{ background: rgba(56,189,248,0.2); color: #bae6fd; border: 1px solid rgba(56,189,248,0.45); }}
  .rarity-badge.common {{ background: rgba(148,163,184,0.16); color: #cbd5e1; border: 1px solid rgba(148,163,184,0.35); }}
  .relic-epic {{ border-color: rgba(192,132,252,0.45); }}
  .relic-rare {{ border-color: rgba(56,189,248,0.4); }}
  .curse-card {{ border-color: rgba(248,113,113,0.45); background: linear-gradient(180deg, rgba(45,15,24,0.8), rgba(15,24,43,0.92)); }}
  .contract-card {{ border-color: rgba(251,146,60,0.4); }}
  .callout-box {{ background: rgba(15, 25, 45, 0.85); border-left: 4px solid var(--red); border-radius: 8px; padding: 12px 14px; margin-bottom: 14px; font-size: 13px; }}
  .callout-box.gold {{ border-left-color: var(--gold); }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; font-size: 12.5px; }}
  th, td {{ padding: 9px 11px; border-bottom: 1px solid rgba(94,155,255,0.14); text-align: left; vertical-align: top; }}
  th {{ background: rgba(10, 19, 36, 0.95); color: var(--cyan); font-weight: 700; }}
  tr:last-child td {{ border-bottom: none; }}
  .pol-badge {{ font-size: 11px; padding: 2px 7px; border-radius: 6px; white-space: nowrap; }}
  .pol-badge.positive {{ background: rgba(52,211,153,0.18); color: #6ee7b7; }}
  .pol-badge.mixed {{ background: rgba(56,189,248,0.18); color: #7dd3fc; }}
  .pol-badge.challenge {{ background: rgba(248,113,113,0.2); color: #fca5a5; }}
  .ev-list {{ margin: 8px 0 0; padding-left: 18px; font-size: 12px; color: #d5e2f5; }}
  .ev-list li {{ margin-bottom: 4px; }}
  .curse-tag {{ margin-left: 6px; font-size: 10.5px; padding: 1px 5px; border-radius: 4px; background: rgba(248,113,113,0.25); color: #fecaca; }}
  .gold-txt {{ color: var(--gold); }}
  code {{ background: rgba(255,255,255,0.08); padding: 1px 5px; border-radius: 4px; font-size: 11.5px; color: #fde047; }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<header class="hero">
  <div class="hero-inner">
    <div class="hero-top">
      <div class="brand">
        <div class="logo">EE</div>
        <div>
          <h1>《精锐纪元》（EliteEpoch v0.3.2-dev）全系统图文百科</h1>
          <div class="sub-hero">13 皇家精锐 · 双远征英雄 · A0~A10 · 8 条锻造 · 5 组连携 · 驻防前哨 AI · 35 张远征地图（含 27 张尤摩扬狂潮重制）</div>
        </div>
      </div>
      <div class="pill-row">
        <span class="mini-pill gold">三星晋升：800 / 2000 / 3800 XP</span>
        <span class="mini-pill cyan">敌甲封顶：+4（溢出转血）</span>
        <span class="mini-pill purple">进阶 A0~A10 · 续航 3/2/1 ❤</span>
      </div>
    </div>
    <div class="kpi-grid">
      <div class="kpi"><div class="num">{len(catalog.COMMANDER_DOCTRINES)} + {len(catalog.SYNERGIES)} + {len(catalog.HYBRID_SYNERGIES)}</div><div class="lbl">学派 / 流派 / 融合技</div></div>
      <div class="kpi"><div class="num">{len(catalog.UNITS)} / {total_perks}</div><div class="lbl">克哈精锐与专属天赋</div></div>
      <div class="kpi"><div class="num">2 + 11</div><div class="lbl">双远征英雄与通用战法</div></div>
      <div class="kpi"><div class="num">{len(catalog.FORGE_TRACKS)} + {len(catalog.SQUAD_COMBOS)}</div><div class="lbl">专精锻造与编队连携</div></div>
      <div class="kpi"><div class="num">{len(catalog.REGULAR_UPGRADES)} + {len(catalog.RELICS)}</div><div class="lbl">常规军备与肉鸽遗物</div></div>
      <div class="kpi"><div class="num">A0 ~ A10</div><div class="lbl">11 档进阶与续航配额</div></div>
      <div class="kpi"><div class="num">{len(catalog.MUTATORS)} + {len(catalog.MECHANICS)+len(catalog.SPECIAL_MECHANICS)}</div><div class="lbl">战场突变与战区机制</div></div>
      <div class="kpi"><div class="num">{len(catalog.MISSIONS)}</div><div class="lbl">跨战役地图（{umojan_cnt} 尤摩扬）</div></div>
    </div>
  </div>
</header>

<div class="sticky-bar">
  <div class="sticky-inner">
    <div class="nav-search-row">
      <nav class="nav-links">
        <a href="#sec-arch">全景架构</a>
        <a href="#sec-synergy">流派/锻造/连携</a>
        <a href="#sec-units">13精锐与双英雄</a>
        <a href="#sec-armory">常规军备</a>
        <a href="#sec-relics">肉鸽遗物</a>
        <a href="#sec-curses">诅咒/A0~A10</a>
        <a href="#sec-world">机制/驻防AI/35图</a>
      </nav>
      <input id="searchInput" class="search-input" type="search" placeholder="搜索流派、兵种、英雄、锻造、遗物或地图..." />
    </div>
    <div class="filter-row">
      <span class="filter-label">按流派筛选联动卡牌：</span>
      {"".join(filter_btns)}
    </div>
  </div>
</div>

<main>
  <section id="sec-arch">
    <div class="sec-head">
      <h2>一、系统构筑与远征对抗全景</h2>
      <span class="hint">0.25s 高频主动技 · 敌甲 +4 封顶 · 定向专注 60%/3× · P2 防塔老兵/前进哨站/遇袭营救/灾难反制信标</span>
    </div>
    <div class="callout-box gold">
      <strong>v0.3.2-dev + P2 核心演进：</strong> 三星经验门槛优化为 <code>800 / 2000 / 3800</code> XP（仅 3★ +1 甲）并支持全溅射精确归因；自由之翼 <code>27</code> 关全面接入《尤摩扬狂潮 v1.30》并实施 5 重敌军校准；无原生友军 <code>{solo_cnt}</code> 关配备 <code>off / light / heavy</code> 三档驻防前哨 AI；新增 <strong>防御建筑老兵升级</strong>、<strong>动态前进哨站</strong>、<strong>遇袭前哨营救事件</strong> 与 <strong>可摧毁灾难反制信标</strong>。
    </div>
    <div class="diagram-wrap">{arch_svg}</div>
  </section>

  <section id="sec-synergy">
    <div class="sec-head">
      <h2>二、学派、流派羁绊、融合技、专精锻造与编队连携</h2>
      <span class="hint">4 开局学派 · 6 大流派 · 4 融合技 · 8 条专精锻造 · 5 组编队连携</span>
    </div>
    <h3 class="subsec">2.1 开局远征学派（4 选 1）</h3>
    <div class="grid-2">{"".join(doctrine_cards)}</div>
    <h3 class="subsec">2.2 六大流派羁绊与融合关系网络</h3>
    <div class="diagram-wrap">{syn_svg}</div>
    <div class="grid-3">{"".join(synergy_cards)}</div>
    <h3 class="subsec">2.3 四大跨流派融合技</h3>
    <div class="grid-2">{"".join(hybrid_cards)}</div>
    <div class="supply-chart">
      <div class="supply-legend">
        <strong>全系统流派标签供给分布：</strong>
        <span><i class="seg-doc"></i>学派</span>
        <span><i class="seg-uperk"></i>精锐天赋</span>
        <span><i class="seg-dperk"></i>通用战法</span>
        <span><i class="seg-hero"></i>英雄技能树</span>
        <span><i class="seg-reg"></i>常规军备</span>
        <span><i class="seg-rel"></i>遗物</span>
      </div>
      {"".join(supply_rows)}
    </div>
    <h3 class="subsec">2.4 八条专精锻造方向（+ 卡牌）与五组多兵种编队连携</h3>
    <div class="grid-4" style="margin-bottom:14px">{forge_cards}</div>
    <div class="grid-3">{combo_cards}</div>
  </section>

  <section id="sec-units">
    <div class="sec-head">
      <h2>三、{len(catalog.UNITS)} 种克哈皇家精锐、{len(catalog.DOCTRINE_PERKS)} 项通用战法与双远征英雄</h2>
      <span class="hint">4 名新精锐与双英雄均配置独立主动技能（0.25s 触发器实时响应）</span>
    </div>
    <div class="grid-2">{"".join(unit_cards)}</div>
    <h3 class="subsec">3.2 通用精锐战法库（{len(catalog.DOCTRINE_PERKS)} 项 · 占用战术核心槽位）</h3>
    <div class="grid-3">{doc_perk_cards}</div>
    <h3 class="subsec">3.3 双远征英雄与指挥官 Q / W / E 战区呼叫技</h3>
    {hero_card}
  </section>

  <section id="sec-armory">
    <div class="sec-head">
      <h2>四、常规军团军备库（{len(catalog.REGULAR_UPGRADES)} 项）</h2>
      <span class="hint">原版军械库 / 休伯利安实验室 / 特别机制 / 兵种改造 / 联军协同</span>
    </div>
    <div class="subtabs" id="regCatTabs">
      <button class="subtab active" data-cat="all">全部 ({len(catalog.REGULAR_UPGRADES)})</button>
      <button class="subtab" data-cat="armory">原版军械库 ({cat_counts.get("armory",0)})</button>
      <button class="subtab" data-cat="lab">休伯利安实验室 ({cat_counts.get("lab",0)})</button>
      <button class="subtab" data-cat="special">特别机制 ({cat_counts.get("special",0)})</button>
      <button class="subtab" data-cat="unit_mod">兵种改造 ({cat_counts.get("unit_mod",0)})</button>
      <button class="subtab" data-cat="coalition">联军协同 ({cat_counts.get("coalition",0)})</button>
    </div>
    <div class="grid-3" id="regGrid">{reg_cards}</div>
  </section>

  <section id="sec-relics">
    <div class="sec-head">
      <h2>五、肉鸽遗物图鉴（{len(catalog.RELICS)} 件）</h2>
      <span class="hint">普通(6) · 稀有(9) · 史诗(5)｜每持 2 件遗物额外 +1 战术核心槽位</span>
    </div>
    <div class="grid-3">{relic_cards}</div>
  </section>

  <section id="sec-curses">
    <div class="sec-head">
      <h2>六、负面负担、诅咒、契约、突变与进阶 A0~A10</h2>
      <span class="hint">成对正负抉择 · 敌军总护甲 +4 封顶溢出血量 · 尤摩扬 5 重敌军校准</span>
    </div>
    <h3 class="subsec">6.1 远征负面负担（{len(catalog.DRAWBACKS)} 种）与持续诅咒（{len(catalog.CURSES)} 种）</h3>
    <div class="grid-4" style="margin-bottom:14px">{drawback_cards}</div>
    <div class="grid-3" style="margin-bottom:14px">{curse_cards}</div>
    <h3 class="subsec">6.2 高风险战区契约（{len(catalog.CONTRACTS)} 项）</h3>
    <div class="grid-4" style="margin-bottom:14px">{contract_cards}</div>
    <h3 class="subsec">6.3 进阶难度等级（A0 ~ A10）与随机战场突变（{len(catalog.MUTATORS)} 种）</h3>
    <div class="grid-2">
      <table><thead><tr><th>进阶等级</th><th>续航生命</th><th>通关勋章</th><th>规则变化</th></tr></thead><tbody>{asc_rows}</tbody></table>
      <table><thead><tr><th>突变因子</th><th>类型</th><th>赏金</th><th>效果说明</th></tr></thead><tbody>{mut_rows}</tbody></table>
    </div>
  </section>

  <section id="sec-world">
    <div class="sec-head">
      <h2>七、战区机制、驻防前哨 AI、事件营地与 {len(catalog.MISSIONS)} 张远征地图</h2>
      <span class="hint">8 层 22 节点爬塔星图 · 每层必带斜边 · 同一远征 0 重复关卡</span>
    </div>
    <div class="diagram-wrap">{spire_svg}</div>
    <h3 class="subsec">7.1 联军驻防前哨 AI 模式（3 档）与 P2 前进哨站 / 遇袭营救 / 灾难信标</h3>
    <div class="grid-3" style="margin-bottom:14px">{ally_mode_cards}</div>
    <h3 class="subsec">7.2 通用战区机制（{len(catalog.MECHANICS)} 种）与专属机制（{len(catalog.SPECIAL_MECHANICS)} 种）</h3>
    <div class="grid-2">
      <table><thead><tr><th style="width:150px">通用机制</th><th style="width:95px">类型</th><th>效果说明</th></tr></thead><tbody>{mech_rows}</tbody></table>
      <table><thead><tr><th style="width:140px">专属机制</th><th style="width:160px">适用关卡</th><th>效果说明</th></tr></thead><tbody>{smech_rows}</tbody></table>
    </div>
    <h3 class="subsec">7.3 高抉择战术事件（{len(catalog.TACTICAL_EVENTS)} 种）</h3>
    <div class="grid-3">{event_cards}</div>
    <h3 class="subsec">7.4 整备营地行动（{len(catalog.CAMP_ACTIONS)} 种）与远征殿堂传承（{len(catalog.META_UPGRADES)} 项）</h3>
    <div class="grid-4" style="margin-bottom:14px">{camp_cards}</div>
    <div class="grid-4" style="margin-bottom:14px">{meta_cards}</div>
    <h3 class="subsec">7.5 跨三大战役 {len(catalog.MISSIONS)} 张远征地图（{umojan_cnt} 尤摩扬重制 + 4 虫心 + 4 虚空 · {ally_cnt} 友军 / {solo_cnt} 孤军）</h3>
    <table>
      <thead><tr><th>层级</th><th>关卡名</th><th>战役/版本</th><th>友军状态</th><th>难度</th><th>赏金</th><th>战区简报与尤摩扬亮点</th></tr></thead>
      <tbody>{"".join(mission_rows)}</tbody>
    </table>
  </section>
</main>

<script>
(function() {{
  let activeTag = "all";
  let activeRegCat = "all";
  let searchQuery = "";
  const filterBtns = document.querySelectorAll(".filter-btn");
  const subTabs = document.querySelectorAll("#regCatTabs .subtab");
  const searchInput = document.getElementById("searchInput");
  function applyFilters() {{
    const q = searchQuery.trim().toLowerCase();
    document.querySelectorAll(".filterable").forEach((el) => {{
      const tags = (el.dataset.tags || "").split(/\\s+/).filter(Boolean);
      const tagOk = activeTag === "all" || tags.includes(activeTag);
      let catOk = true;
      if (el.classList.contains("reg-item") && activeRegCat !== "all") {{
        catOk = el.dataset.cat === activeRegCat;
      }}
      const txtOk = !q || el.textContent.toLowerCase().includes(q);
      el.classList.toggle("hidden", !(tagOk && catOk && txtOk));
    }});
    document.querySelectorAll(".filterable-row").forEach((tr) => {{
      const txtOk = !q || tr.textContent.toLowerCase().includes(q);
      tr.classList.toggle("hidden", !txtOk);
    }});
  }}
  filterBtns.forEach((btn) => {{
    btn.addEventListener("click", () => {{
      activeTag = btn.dataset.tag || "all";
      filterBtns.forEach((b) => b.classList.toggle("active", b === btn));
      applyFilters();
    }});
  }});
  subTabs.forEach((tab) => {{
    tab.addEventListener("click", () => {{
      activeRegCat = tab.dataset.cat || "all";
      subTabs.forEach((t) => t.classList.toggle("active", t === tab));
      applyFilters();
    }});
  }});
  searchInput.addEventListener("input", (e) => {{
    searchQuery = e.target.value || "";
    applyFilters();
  }});
}})();
</script>
</body>
</html>
"""


def main() -> int:
    stats = _compute_supply_stats()
    md_out = DOCS_DIR / "系统百科全书.md"
    html_out = DOCS_DIR / "系统百科全书.html"
    md_out.write_text(build_markdown(stats), encoding="utf-8")
    html_out.write_text(build_html(stats), encoding="utf-8")
    print(f"[OK] 已同步生成 {md_out.relative_to(ROOT)} 与 {html_out.relative_to(ROOT)}")
    print(f"     统计: {len(catalog.UNITS)} 精锐 / {sum(len(u['perks']) for u in catalog.UNITS)} 专属天赋 / {len(catalog.MISSIONS)} 关卡")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
