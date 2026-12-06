"""《精锐纪元》v0.3.0 静态目录：18张跨战役地图、9泰伦精锐+6通用战法、18项军械库/实验室/特别常规强化、16遗物、8突变与8层3泳道爬塔星图。"""
from __future__ import annotations

import random
from typing import Any

# 18 张经本地 CASC 审计无卡关纯净战役底图（WoL×10 + HotS×4 + LotV×4，异族关全自动泰伦换装）
MISSIONS: list[dict[str, Any]] = [
    # ===== Tier 1 前期开局战区 (7 关) =====
    {
        "id": "wol_outlaws", "name": "亡命之徒", "enName": "The Outlaws",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_outlaws.SC2Map",
        "vanillaFile": "traynor02.SC2Map", "difficultyStars": 2, "baseReward": 260,
        "summary": "玛·萨拉叛军突围战：唤醒精锐征召站，以精锐步兵小队击溃帝国前哨。",
    },
    {
        "id": "wol_evacuation", "name": "大撤离", "enName": "The Evacuation",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "殖民车队与护卫",
        "mapRelPath": "EliteEpoch/ee_wol_evacuation.SC2Map",
        "vanillaFile": "thanson01.SC2Map", "difficultyStars": 2, "baseReward": 270,
        "summary": "护送殖民车队穿越虫群封锁：机动步兵与重装火力的经典护航试炼。",
    },
    {
        "id": "wol_outbreak", "name": "大爆发", "enName": "Outbreak",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_outbreak.SC2Map",
        "vanillaFile": "thanson02.SC2Map", "difficultyStars": 2, "baseReward": 290,
        "summary": "昼守夜攻清剿感染城区：白天推进焚毁感染建筑，黑夜构筑防线抵御尸潮。",
    },
    {
        "id": "wol_devils_playground", "name": "恶魔游乐场", "enName": "The Devil's Playground",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_devils_playground.SC2Map",
        "vanillaFile": "ttosh01.SC2Map", "difficultyStars": 2, "baseReward": 290,
        "summary": "岩浆周期涨落的红石峡谷采矿战：避开岩浆爆发并收编失散矿工与精锐。",
    },
    {
        "id": "hots_harvest_of_screams", "name": "收割悲鸣", "enName": "Harvest of Screams",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 1,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_hots_harvest_of_screams.SC2Map",
        "vanillaFile": "zexpedition01.SC2Map", "difficultyStars": 2, "baseReward": 310,
        "summary": "【泰伦远征换装】卡迪尔寒冰风暴突袭：泰伦指挥官率领陆战小队唤醒前线基地。",
    },
    {
        "id": "hots_shoot_the_messenger", "name": "拦截信使", "enName": "Shoot the Messenger",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 1,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_hots_shoot_the_messenger.SC2Map",
        "vanillaFile": "zexpedition02.SC2Map", "difficultyStars": 3, "baseReward": 320,
        "summary": "【泰伦远征换装】极寒星区截杀星灵穿梭机：全套泰伦空地防空阵线迎战黄金舰队。",
    },
    {
        "id": "lotv_for_aiur", "name": "为了艾尔", "enName": "For Aiur!",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 1,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "星灵黄金舰队友军",
        "mapRelPath": "EliteEpoch/ee_lotv_for_aiur.SC2Map",
        "vanillaFile": "paiur01.SC2Map", "difficultyStars": 2, "baseReward": 300,
        "summary": "【泰伦远征换装】无基地特种强攻关：星灵部队全员换装泰伦皇家精锐撕碎虫巢防线。",
    },

    # ===== Tier 2 中段主力/精英战区 (6 关) =====
    {
        "id": "wol_zero_hour", "name": "零点行动", "enName": "Zero Hour",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_zero_hour.SC2Map",
        "vanillaFile": "traynor03.SC2Map", "difficultyStars": 3, "baseReward": 360,
        "summary": "死守20分钟等待休伯利安号撤离：防线抗压与反推虫巢的经典铁血试炼。",
    },
    {
        "id": "wol_train_robbery", "name": "火车大劫案", "enName": "The Great Train Robbery",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_train_robbery.SC2Map",
        "vanillaFile": "thorner01.SC2Map", "difficultyStars": 3, "baseReward": 370,
        "summary": "塔桑尼斯机动伏击战：利用高速火力拦截帝国武装补给列车并反制掠夺者追兵。",
    },
    {
        "id": "wol_smash_and_grab", "name": "强行夺取", "enName": "Smash and Grab",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_smash_and_grab.SC2Map",
        "vanillaFile": "ttychus01.SC2Map", "difficultyStars": 3, "baseReward": 390,
        "summary": "蒙里斯抢夺萨尔纳加神器：正面强攻塔达林重兵把守的神庙并抗住虫群夹击。",
    },
    {
        "id": "wol_the_dig", "name": "挖宝行动", "enName": "The Dig",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_the_dig.SC2Map",
        "vanillaFile": "ttychus02.SC2Map", "difficultyStars": 4, "baseReward": 410,
        "summary": "希尔高地激光钻机攻防战：操控激光钻机轰穿神庙大门，死守高地阵线。",
    },
    {
        "id": "lotv_amons_reach", "name": "埃蒙之触", "enName": "Amon's Reach",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 2,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "萨古拉斯星灵守军",
        "mapRelPath": "EliteEpoch/ee_lotv_amons_reach.SC2Map",
        "vanillaFile": "pshakuras01.SC2Map", "difficultyStars": 3, "baseReward": 390,
        "summary": "【泰伦远征换装】萨古拉斯异虫清剿战：以泰伦重火力夺回折跃导管与发射台。",
    },
    {
        "id": "lotv_sky_shield", "name": "天空之盾", "enName": "Sky Shield",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 2,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "雷诺帝国联军",
        "mapRelPath": "EliteEpoch/ee_lotv_sky_shield.SC2Map",
        "vanillaFile": "pkorhal01.SC2Map", "difficultyStars": 4, "baseReward": 420,
        "summary": "【泰伦远征换装】克哈高空轨道平台攻坚：配合帝国友军修复坠落边缘的天空之盾。",
    },

    # ===== Tier 3 高危先锋 / 终极决战 Boss (5 关) =====
    {
        "id": "wol_media_blitz", "name": "媒体轰炸", "enName": "Media Blitz",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_wol_media_blitz.SC2Map",
        "vanillaFile": "thorner04.SC2Map", "difficultyStars": 4, "baseReward": 470,
        "summary": "克哈帝国首都突袭战：先导突击撕开帝国腹地，同时控制三座广播塔揭露真相。",
    },
    {
        "id": "wol_gates_of_hell", "name": "地狱之门", "enName": "Gates of Hell",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "terranSwapped": False, "hasAlly": True, "allyDesc": "沃菲尔德帝国军团",
        "mapRelPath": "EliteEpoch/ee_wol_gates_of_hell.SC2Map",
        "vanillaFile": "tvalerian01.SC2Map", "difficultyStars": 5, "baseReward": 520,
        "summary": "查尔登陆决战：解救空降溃散的帝国军团，顶住坑道虫潮与虫巢守卫强攻。",
    },
    {
        "id": "hots_hand_of_darkness", "name": "幕后真凶", "enName": "Hand of Darkness",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 3,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "帝国联军协防特遣队", "syntheticAlly": True,
        "mapRelPath": "EliteEpoch/ee_hots_hand_of_darkness.SC2Map",
        "vanillaFile": "zhybrid02.SC2Map", "difficultyStars": 4, "baseReward": 480,
        "summary": "【泰伦远征换装】秘密混合体实验室毁灭战：泰伦远征指挥官带队直面强化混合体。",
    },
    {
        "id": "hots_the_reckoning", "name": "最终审判", "enName": "The Reckoning",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 3,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "休伯利安号与游骑兵",
        "mapRelPath": "EliteEpoch/ee_hots_the_reckoning.SC2Map",
        "vanillaFile": "zkorhal03.SC2Map", "difficultyStars": 5, "baseReward": 560,
        "summary": "【泰伦远征换装】奥古斯特格勒皇宫决战：配合休伯利安号全面攻破蒙斯克末日防线。",
    },
    {
        "id": "lotv_brothers_in_arms", "name": "战火兄弟", "enName": "Brothers in Arms",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 3,
        "terranSwapped": True, "hasAlly": True, "allyDesc": "雷诺与瓦伦里安联军",
        "mapRelPath": "EliteEpoch/ee_lotv_brothers_in_arms.SC2Map",
        "vanillaFile": "pkorhal02.SC2Map", "difficultyStars": 5, "baseReward": 540,
        "summary": "【泰伦远征换装】克哈星区联军总攻：协助雷诺和瓦伦里安夺回萨尔纳加基石。",
    },
]


# 9 种暴雪官方模型泰伦皇家精锐（开局仅解锁 t_marine，其余进入肉鸽随机招募池）
UNITS: list[dict[str, Any]] = [
    {
        "id": "t_marine", "race": "terran", "unlockBit": 0, "unlockCost": 0, "defaultUnlocked": True,
        "name": "战狼卫队", "subtitle": "克哈皇家精锐陆战队 · 皇家卫队模型",
        "inGameCost": "125矿 / 25气 / 2人口", "role": "主力核心 / 高频输出",
        "baseStats": "115血 · 2甲 · 2.6移速",
        "rankSkills": [
            {"star": "★1", "name": "高速穿甲步枪", "desc": "射程 +1.0、移动速度 +10%"},
            {"star": "★★2", "name": "爆裂穿甲弹", "desc": "每次击杀触发 1.8 码 18 点穿甲溅射并回复 10 点生命"},
            {"star": "★★★3", "name": "护盾与超载突击", "desc": "获 50 点可充能护盾、攻速 +20%，且击杀自动叠加狂暴"},
        ],
        "perks": [
            {"id": "t_marine_stim", "bit": 0, "maskGroup": "A", "name": "过载强化剂", "cost": 150, "desc": "常驻 +20% 攻速、+15% 移速，每次击杀回复 12 点生命。"},
            {"id": "t_marine_gauss", "bit": 1, "maskGroup": "A", "name": "高斯穿甲弹", "cost": 180, "desc": "射程 +1.5、伤害 +18%，击杀触发 12 点范围穿甲溅射。"},
            {"id": "t_marine_shield", "bit": 2, "maskGroup": "A", "name": "防暴能量盾", "cost": 170, "desc": "配备 40 点可回复护盾与 +1 护盾护甲，显著提升正面换血能力。"},
        ],
    },
    {
        "id": "t_marauder", "race": "terran", "unlockBit": 1, "unlockCost": 210, "defaultUnlocked": False,
        "name": "壁垒卫士", "subtitle": "克哈皇家精锐劫掠者 · 蒙斯克模型",
        "inGameCost": "225矿 / 75气 / 3人口", "role": "重甲克星 / 阵地前排",
        "baseStats": "280血 · 2甲 · 重装破甲",
        "rankSkills": [
            {"star": "★1", "name": "脉冲震荡弹", "desc": "射程 +1.0，击杀在目标点引发 2.2 码 24 点震荡冲击波"},
            {"star": "★★2", "name": "壁垒能量屏障", "desc": "生命 ≤ 60% 时自动激活 120 点重型防御屏障（16秒冷却）"},
            {"star": "★★★3", "name": "双联装重炮过载", "desc": "攻击速度 +30%、武器与溅射伤害 +25%"},
        ],
        "perks": [
            {"id": "t_marauder_concuss", "bit": 3, "maskGroup": "A", "name": "聚能震荡弹", "cost": 190, "desc": "攻速 +15%、伤害 +12%，击杀触发 18 点范围震荡爆破。"},
            {"id": "t_marauder_nano", "bit": 4, "maskGroup": "A", "name": "纳米自修装甲", "cost": 200, "desc": "最大生命 +40、护甲 +1，每秒自动修复 4 点生命。"},
            {"id": "t_marauder_siege", "bit": 5, "maskGroup": "A", "name": "反装甲重炮", "cost": 220, "desc": "射程 +1.2、武器伤害 +25%，专克敌方重甲与工事。"},
        ],
    },
    {
        "id": "t_medic", "race": "terran", "unlockBit": 2, "unlockCost": 220, "defaultUnlocked": False,
        "name": "塞塔皇家急救队", "subtitle": "克哈精锐支援医疗兵 · 皇家卫队模型",
        "inGameCost": "140矿 / 90气 / 2人口", "role": "光环续航 / 急救护盾",
        "baseStats": "165血 · 40盾 · 2甲",
        "rankSkills": [
            {"star": "★1", "name": "卡度休斯反应炉", "desc": "移动速度 +15%、能量回复 +3/秒"},
            {"star": "★★2", "name": "曙光护甲光环", "desc": "持续赋予 6.5 码内我方与友军 +1 护甲与 +4 生命回复/秒"},
            {"star": "★★★3", "name": "战场复苏脉冲", "desc": "每 6 秒为 8 码内我方与友军群体回复 30 点生命与 30 点护盾"},
        ],
        "perks": [
            {"id": "t_medic_aura", "bit": 6, "maskGroup": "A", "name": "纳米强化光环", "cost": 200, "desc": "持续为 6.5 码内友军微幅回血并赋予 +12% 攻速与每秒 3 点生命回复光环。"},
            {"id": "t_medic_shield", "bit": 7, "maskGroup": "A", "name": "急救护盾注射", "cost": 220, "desc": "自动为血量低于 45% 的友军注入 35 点急救护盾（9秒冷却）。"},
            {"id": "t_medic_energy", "bit": 8, "maskGroup": "A", "name": "高能核心", "cost": 170, "desc": "能量回复大幅加速，并额外提供 +35 最大生命。"},
        ],
    },
    {
        "id": "t_firebat", "race": "terran", "unlockBit": 3, "unlockCost": 210, "defaultUnlocked": False,
        "name": "普罗米修斯连队", "subtitle": "克哈皇家精锐火蝠 · 皇家卫队模型",
        "inGameCost": "160矿 / 60气 / 2人口", "role": "近战清场 / 抗线铁壁",
        "baseStats": "260血 · 3甲 · 2.5移速",
        "rankSkills": [
            {"star": "★1", "name": "加压火焰喷射器", "desc": "喷火射程 +0.8、最大生命额外 +60"},
            {"star": "★★2", "name": "焦土烈焰爆发", "desc": "每次击杀触发 2.4 码 28 点烈焰爆炸并回复 25 点生命"},
            {"star": "★★★3", "name": "紧急护甲过载", "desc": "生命 ≤ 30% 时瞬间回复 160 生命并获 120 点过载护盾（25秒冷却）"},
        ],
        "perks": [
            {"id": "t_firebat_napalm", "bit": 9, "maskGroup": "A", "name": "白磷烈焰燃料", "cost": 180, "desc": "喷火射程 +0.8、远程与溅射伤害 +22%，大幅扩大清场覆盖。"},
            {"id": "t_firebat_juggernaut", "bit": 10, "maskGroup": "A", "name": "主宰重型隔热甲", "cost": 200, "desc": "最大生命 +60、护甲 +1，每秒自动回复 3 点生命。"},
            {"id": "t_firebat_inferno", "bit": 11, "maskGroup": "A", "name": "地狱狂热助推", "cost": 190, "desc": "攻速 +25%、移速 +18%，每次击杀回复 20 生命并叠加狂暴。"},
        ],
    },
    {
        "id": "t_tank", "race": "terran", "unlockBit": 4, "unlockCost": 330, "defaultUnlocked": False,
        "name": "冲击分队", "subtitle": "克哈皇家精锐攻城坦克 · 蒙斯克模型",
        "inGameCost": "350矿 / 200气 / 5人口", "role": "远程重炮 / 阵地主宰",
        "baseStats": "360血 · 2甲 · 攻城重炮",
        "rankSkills": [
            {"star": "★1", "name": "快速液压部署", "desc": "射程 +1.5，攻城部署与攻速加快 35%"},
            {"star": "★★2", "name": "燃烧汽油弹溅射", "desc": "击杀在目标点引爆 2.8 码 35 点大范围燃烧溅射"},
            {"star": "★★★3", "name": "自动轨道重炮覆盖", "desc": "每 12 秒自动锁定 15 码内敌群召唤 3.5 码 75 点高爆打击"},
        ],
        "perks": [
            {"id": "t_tank_mobility", "bit": 12, "maskGroup": "A", "name": "推进器履带", "cost": 220, "desc": "移速 +25%、攻速 +15%，并加快架起/收起部署速度。"},
            {"id": "t_tank_barrel", "bit": 13, "maskGroup": "A", "name": "皇家重型炮管", "cost": 250, "desc": "射程 +2、伤害 +22%，火力覆盖纵深战场。"},
            {"id": "t_tank_reactive", "bit": 14, "maskGroup": "A", "name": "反应装甲护盾", "cost": 230, "desc": "获得 75 点重型护盾、+1 生命/护盾护甲与每秒 3 点自动维修。"},
        ],
    },
    {
        "id": "t_goliath", "race": "terran", "unlockBit": 5, "unlockCost": 280, "defaultUnlocked": False,
        "name": "布瓦克连队", "subtitle": "克哈皇家精锐歌利亚 · 皇家卫队模型",
        "inGameCost": "275矿 / 125气 / 4人口", "role": "空地压制 / 狂暴弹幕",
        "baseStats": "320血 · 2甲 · 2.95移速",
        "rankSkills": [
            {"star": "★1", "name": "双线火控雷达", "desc": "全武器射程 +1.5、攻击速度 +15%"},
            {"star": "★★2", "name": "智能自修装甲", "desc": "生命低于 60% 时每秒自修 4% 最大生命并额外获 +1 护甲"},
            {"star": "★★★3", "name": "导弹齐射爆破", "desc": "每次击杀触发 2.4 码 30 点飞弹爆破并自动叠加狂暴"},
        ],
        "perks": [
            {"id": "t_goliath_fire", "bit": 15, "maskGroup": "A", "name": "双联装火控", "cost": 210, "desc": "攻速 +20%、射程 +1.5，空地火力双重压制。"},
            {"id": "t_goliath_heavy", "bit": 16, "maskGroup": "A", "name": "重型步战装甲", "cost": 200, "desc": "最大生命 +50、护甲 +1、移速 +12%。"},
            {"id": "t_goliath_frenzy", "bit": 17, "maskGroup": "A", "name": "击杀超载弹幕", "cost": 230, "desc": "每次击杀叠加 4 秒狂暴（最多 3 层：每层 +15% 攻速、+10% 伤害）。"},
        ],
    },
    {
        "id": "t_viking", "race": "terran", "unlockBit": 6, "unlockCost": 280, "defaultUnlocked": False,
        "name": "天空之怒", "subtitle": "克哈皇家精锐维京战机 · 蒙斯克模型",
        "inGameCost": "275矿 / 150气 / 4人口", "role": "制空王牌 / 游击突袭",
        "baseStats": "310血 · 2甲 · 变形制空",
        "rankSkills": [
            {"star": "★1", "name": "战术矢量雷达", "desc": "射程 +1.5、移动速度 +18%"},
            {"star": "★★2", "name": "巴利俄斯飞弹舱", "desc": "击杀引发 2.6 码 32 点导弹爆破并回复 25 点机体生命"},
            {"star": "★★★3", "name": "不死鸟紧急协议", "desc": "生命 ≤ 30% 时瞬间修复 180 生命并获 120 护盾（28秒冷却）"},
        ],
        "perks": [
            {"id": "t_viking_radar", "bit": 18, "maskGroup": "A", "name": "王牌空优雷达", "cost": 210, "desc": "射程 +2、移速 +20%、伤害 +18%。"},
            {"id": "t_viking_anvil", "bit": 19, "maskGroup": "A", "name": "铁砧着陆装甲", "cost": 190, "desc": "最大生命 +45、护甲 +1，每秒自动修复 3 点生命。"},
            {"id": "t_viking_salvo", "bit": 20, "maskGroup": "A", "name": "导弹齐射模组", "cost": 220, "desc": "攻速 +22%，每次击杀修复 22 点机体耐久。"},
        ],
    },
    {
        "id": "t_banshee", "race": "terran", "unlockBit": 7, "unlockCost": 310, "defaultUnlocked": False,
        "name": "夜狼中队", "subtitle": "克哈皇家精锐隐形女妖 · 皇家卫队模型",
        "inGameCost": "300矿 / 175气 / 4人口", "role": "隐形刺杀 / 对地扫荡",
        "baseStats": "300血 · 2甲 · 隐形突袭",
        "rankSkills": [
            {"star": "★1", "name": "幽灵隐形电容", "desc": "移动速度 +18%、能量回复 +4/秒"},
            {"star": "★★2", "name": "冲击波火箭巢", "desc": "射程 +1.5，击杀引发 2.6 码 36 点范围震荡爆破"},
            {"star": "★★★3", "name": "超级隐形防御力场", "desc": "生命 ≤ 45% 开启 100 护盾与 +30% 移速（20秒冷却），击杀回 35 血"},
        ],
        "perks": [
            {"id": "t_banshee_cloak", "bit": 21, "maskGroup": "A", "name": "幽灵隐形电容", "cost": 210, "desc": "最大生命 +35，能量回复 +4/秒，大幅延长隐身作战时间。"},
            {"id": "t_banshee_shockwave", "bit": 22, "maskGroup": "A", "name": "冲击波火箭巢", "cost": 240, "desc": "射程 +1.5、对地伤害 +22%，击杀触发 22 点范围溅射。"},
            {"id": "t_banshee_thruster", "bit": 23, "maskGroup": "A", "name": "矢量推进涡轮", "cost": 210, "desc": "移速 +25%、攻速 +20%，高速游击无伤点杀关键目标。"},
        ],
    },
    {
        "id": "t_bc", "race": "terran", "unlockBit": 8, "unlockCost": 420, "defaultUnlocked": False,
        "name": "奥古斯特格勒的骄傲", "subtitle": "克哈皇家精锐战列巡洋舰 · 蒙斯克模型",
        "inGameCost": "650矿 / 450气 / 8人口", "role": "终极旗舰 / 空天压制",
        "baseStats": "1100血 · 4甲 · 旗舰统帅",
        "rankSkills": [
            {"star": "★1", "name": "旗舰统帅光环", "desc": "8.5 码内所有我方与友军获得 +15% 攻速与 +15% 伤害"},
            {"star": "★★2", "name": "飓风自动导弹舱", "desc": "每 8 秒自动对 12 码内敌群齐射 3.2 码 65 点范围导弹"},
            {"star": "★★★3", "name": "300点防御矩阵", "desc": "射程 +2、伤害 +25%，生命 ≤ 55% 自动开启 300 点重型护盾矩阵"},
        ],
        "perks": [
            {"id": "t_bc_yamato", "bit": 24, "maskGroup": "A", "name": "超载大和反应堆", "cost": 260, "desc": "能量回复 +5/秒、射程 +1.5、伤害 +20%。"},
            {"id": "t_bc_aegis", "bit": 25, "maskGroup": "A", "name": "帝国宙斯盾矩阵", "cost": 280, "desc": "获得 180 点战舰护盾、+1 生命/护盾护甲与每秒 8 点护盾充能。"},
            {"id": "t_bc_flagship", "bit": 26, "maskGroup": "A", "name": "旗舰全频齐射", "cost": 270, "desc": "攻速 +22%、移速 +20%，每次击杀修复 45 生命与 45 护盾。"},
        ],
    },
]

# 6 个全精锐通用战法天赋（1 层起即可抽到，确保天赋池始终丰富）
DOCTRINE_PERKS: list[dict[str, Any]] = [
    {"id": "doc_overcharge", "bit": 0, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 嗜血超载", "cost": 180, "desc": "所有皇家精锐击杀敌军时自动叠加狂暴（攻速+15%、伤害+10%，可叠3层）。"},
    {"id": "doc_battle_xp", "bit": 1, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 战场淬炼", "cost": 170, "desc": "全精锐共享经验获取效率额外 +40%，更快冲上 ★★★ 皇家王牌。"},
    {"id": "doc_ace_aura", "bit": 2, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 王牌统帅光环", "cost": 210, "desc": "场上任意 ★★★ 皇家王牌为周围 7 码内友军提供 +15% 攻速与 +10% 伤害。"},
    {"id": "doc_tactical_mend", "bit": 3, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 战地急救协议", "cost": 190, "desc": "精锐生命跌破 35% 时立即触发 40 点急救护盾与 30 点生命急救（20秒冷却）。"},
    {"id": "doc_rapid_recruit", "bit": 4, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 快速征召通道", "cost": 170, "desc": "皇家精锐征召站训练速度 +25%，且全精锐移动速度 +12%。"},
    {"id": "doc_executioner", "bit": 5, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 重装处决弹幕", "cost": 220, "desc": "全精锐射程 +1、伤害 +12%；击杀高血量目标触发 20 点范围爆破。"},
    {"id": "doc_allied_command", "bit": 6, "maskGroup": "B", "unitId": "__all__", "unitName": "联军协同", "name": "战法 · 联军联合指挥", "cost": 190, "desc": "【有友军】全部 AI 友军攻速 +25%、伤害 +25%、护甲 +1，且急救光环/王牌光环同步惠及附近友军；【孤军】改为我方常规兵团攻速 +15%、伤害 +15%。"},
    {"id": "doc_allied_aegis", "bit": 7, "maskGroup": "B", "unitId": "__all__", "unitName": "联军协同", "name": "战法 · 友军战术护航网", "cost": 190, "desc": "【有友军】全部 AI 友军（含护送载具/基地）最大生命 +35%、获 40 点自动充能护盾且每秒回血 +4；【孤军】改为开局与每 90 秒在主力旁空降 2 名战地护卫陆战队。"},
]

# 18 项常规军团强化：6 原版自由之翼军械库 + 6 休伯利安实验室 + 6 特别机制（彻底淘汰 +12% 数值水词条）
REGULAR_UPGRADES: list[dict[str, Any]] = [
    # 0..5 原版自由之翼军械库科技（游戏内直接 TechTreeUpgradeAddLevel 生效）
    {"id": "arm_stim_shield", "bit": 0, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 战斗盾牌与兴奋剂", "cost": 160, "desc": "激活自由之翼原版科技：常规陆战队开局自带防弹盾 (+10血) 与兴奋剂技能。"},
    {"id": "arm_medic_master", "bit": 1, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 稳定医疗包与老练医护", "cost": 180, "desc": "解锁常规医疗兵并激活原版强化：治疗能耗大幅降低且无需科技附件即可征召。"},
    {"id": "arm_marauder_concuss", "bit": 2, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 动能震荡弹与防爆甲", "cost": 190, "desc": "激活原版科技：常规劫掠者生命 +25 并解锁范围减速震荡弹。"},
    {"id": "arm_tank_siege", "bit": 3, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 漩涡炮弹与聚能爆破", "cost": 230, "desc": "解锁常规攻城坦克并激活原版科技：攻城重炮直击 +40 伤且显著降低误伤友军。"},
    {"id": "arm_goliath_ares", "bit": 4, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 阿瑞斯射程与双线锁定", "cost": 210, "desc": "解锁常规歌利亚并激活原版科技：对地射程 +1、对空 +3 且支持空地同时开火。"},
    {"id": "arm_bunker_fort", "bit": 5, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 伯劳炮台与新钢加固", "cost": 180, "desc": "激活自由之翼三项碉堡神技：碉堡自带自动机枪塔、+2 载员位与 +150 生命。"},

    # 6..11 原版休伯利安实验室科技
    {"id": "lab_orbital_drop", "bit": 6, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 轨道空投仓部署", "cost": 220, "desc": "激活原版神技：常规兵营训练的步兵直接通过空投仓高速空降到集结点！"},
    {"id": "lab_depot_drop", "bit": 7, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 轨道补给站空投", "cost": 170, "desc": "激活原版科技：补给站直接从轨道瞬间空降成型，无需 SCV 到场耗时建造。"},
    {"id": "lab_auto_refinery", "bit": 8, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 自动精炼厂与微过滤", "cost": 200, "desc": "激活原版科技：自动采气无需农民进驻，且每趟采集瓦斯量额外增加！"},
    {"id": "lab_tech_reactor", "bit": 9, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 科技反应堆合一", "cost": 240, "desc": "激活原版神技：科技实验室与反应堆合并为科技反应堆，可同时双线造高级兵！"},
    {"id": "lab_biosteel", "bit": 10, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 再生生物钢与灭火系统", "cost": 190, "desc": "激活原版科技：全部机械单位自动缓慢自修，且着火建筑自动扑灭并自修。"},
    {"id": "lab_fusion_const", "bit": 11, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 双焊枪与协同建造", "cost": 170, "desc": "激活原版科技：SCV 修理速度翻倍，并允许多名 SCV 零额外耗资协同极速建楼。"},

    # 12..17 《精锐纪元》特别机制强化
    {"id": "spc_field_promote", "bit": 12, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 火线提拔皇家精锐", "cost": 260, "desc": "任意常规战斗单位累计击杀 5 名敌军后，原地晋升为对应兵种的皇家精锐并获 ★老兵！"},
    {"id": "spc_death_drop", "bit": 13, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 死战轨道救生空投", "cost": 210, "desc": "常规单位每累计阵亡 6 人，自动在阵亡点空降 2 名陆战队员并造成 35 点震荡清场。"},
    {"id": "spc_medic_nanoshield", "bit": 14, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 战地过量护盾凝胶", "cost": 190, "desc": "常规医疗兵/医疗艇每秒为周边满血线友军额外注入 30 点临时纳米护盾。"},
    {"id": "spc_bunker_rally", "bit": 15, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 堡垒高地快速集结", "cost": 200, "desc": "每建成一座碉堡或防空导弹塔，立刻免费空降 2 名陆战队员并治疗周边友军 30% 生命。"},
    {"id": "spc_scv_combat", "bit": 16, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 武装工程工兵协议", "cost": 170, "desc": "所有 SCV 生命 +45、护甲 +1、焊枪攻速 +50%，并每秒自动微修周边 5 码机械友军。"},
    {"id": "spc_salvage_protocol", "bit": 17, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 战场残骸拆解回收", "cost": 190, "desc": "常规单位每击毁 1 个敌方机械单位或建筑，立即回收 +15 晶体矿与 +8 高能瓦斯。"},
    # 18..19 联军协同科技
    {"id": "spc_ally_armory", "bit": 18, "category": "coalition", "categoryLabel": "联军协同", "name": "联军 · 跨军种军械共享", "cost": 180, "desc": "【有友军】实时同步我方最高武器攻防等级给全部 AI 友军（基础 +10% 伤/+1 护甲/+15% 移速，随攻防升级至高 +40% 伤），友军阵亡每次为我方回收 +15 矿；【孤军】改为我方常规兵团移速 +12%。"},
    {"id": "spc_ally_vanguard", "bit": 19, "category": "coalition", "categoryLabel": "联军协同", "name": "联军 · 友军精锐空投支援", "cost": 210, "desc": "每 70 秒在最前线 AI 友军（孤军关改为我方主力）身旁空投 1 名战狼卫队与 1 名劫掠者，并为周边友军施加 30 点范围急救护盾。"},
    # 20..25 非精英常规兵种特色取舍改造天赋
    {"id": "mod_marine_pair", "bit": 20, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 陆战队员双人征兵", "cost": 190, "desc": "【取舍】常规陆战队员训练成本由 50 矿调至 75 矿，每次训练完成立即额外附赠 1 名陆战队员（一次出 2 人，折合 37.5 矿/人）。"},
    {"id": "mod_marauder_brawler", "bit": 21, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 劫掠者近战霰弹装", "cost": 180, "desc": "【取舍】常规劫掠者攻击距离 -2.0，但获得 +45% 攻击速度、+50 最大生命与 +15% 移动速度，化身贴身破甲绞肉机。"},
    {"id": "mod_firebat_nova", "bit": 22, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 火蝠焦土重燃罐", "cost": 180, "desc": "【取舍】常规火蝠移速 -15%，但最大生命 +80、喷火射程 +1.2、伤害 +35%，且阵亡引发 2.8 码 45 点烈焰自爆！"},
    {"id": "mod_medic_overdose", "bit": 23, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 医疗兵战地兴奋针", "cost": 170, "desc": "【取舍】常规医疗兵生命 -15，但移速 +20%、回能 +3/秒，并持续为 5.5 码内我方与友军步兵提供 +18% 攻速光环。"},
    {"id": "mod_tank_rapid", "bit": 24, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 攻城坦克速射炮塔", "cost": 200, "desc": "【取舍】常规攻城坦克单发伤害 -15%，但攻速 +40%、移速 +25%、部署速度 +50%，极速机动倾泻火力。"},
    {"id": "mod_viking_heavy", "bit": 25, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 维京/歌利亚重型导弹巢", "cost": 190, "desc": "【取舍】常规维京与歌利亚移速 -12%，但射程 +2.0、伤害 +30%，并配备 40 点自动充能能量护盾。"},
]

# 16 件肉鸽遗物（宝箱 / 精英胜利 / 事件 / 商店获取，局内或经济系统真实生效）
RELICS: list[dict[str, Any]] = [
    {"id": "relic_supply_cache", "bit": 0, "rarity": "common", "icon": "📦", "name": "战前战略空投箱", "desc": "每场战役开局立刻空投 +250 晶体矿与 +150 高能瓦斯。"},
    {"id": "relic_vanguard", "bit": 1, "rarity": "rare", "icon": "🚀", "name": "轨道先锋空降舱", "desc": "开局第 8 秒在基地或主力旁免费空降 2 名已解锁的随机皇家精锐。"},
    {"id": "relic_bounty", "bit": 2, "rarity": "common", "icon": "💰", "name": "战地赏金猎手徽章", "desc": "局内每累计歼敌 10 名，即时发放 +40 晶体矿与 +15 高能瓦斯。"},
    {"id": "relic_vampiric", "bit": 3, "rarity": "rare", "icon": "🩸", "name": "生物虹吸模组", "desc": "所有精锐与机械单位击杀敌军时回复 10% 最大生命并叠加击杀狂暴。"},
    {"id": "relic_phase_core", "bit": 4, "rarity": "rare", "icon": "💠", "name": "折跃护盾核心", "desc": "所有皇家精锐额外获得 30 点快速回复能量护盾（+3/秒）。"},
    {"id": "relic_instructor", "bit": 5, "rarity": "common", "icon": "🎖", "name": "克哈首席教官勋章", "desc": "所有皇家精锐获取的共享经验值永久提升 +60%。"},
    {"id": "relic_discount", "bit": 6, "rarity": "rare", "icon": "🏷", "name": "黑市贵宾通行证", "desc": "招募精锐、购买天赋/科技、军费刷新及商店消费全部享受 8 折优惠（-20%）。"},
    {"id": "relic_intel_net", "bit": 7, "rarity": "epic", "icon": "📡", "name": "帝国全频情报网", "desc": "路线每推进 1 步，全池免费刷新额外再 +1 次（合计每次 +2）。"},
    {"id": "relic_nano_net", "bit": 8, "rarity": "rare", "icon": "🩺", "name": "纳米维修云网", "desc": "每 2 秒为全图全部我方战斗单位回复 3 点生命与 3 点护盾。"},
    {"id": "relic_mule_drop", "bit": 9, "rarity": "common", "icon": "🤖", "name": "轨道矿螺协议", "desc": "每 35 秒在主基地旁自动免费空投 1 台矿螺（MULE）采矿。"},
    {"id": "relic_orbital_strike", "bit": 10, "rarity": "epic", "icon": "☄", "name": "超离子轨道支援炮", "desc": "每 55 秒自动锁定我方附近敌群实施轨道轰炸，造成 50 点范围伤害。"},
    {"id": "relic_ace_nova", "bit": 11, "rarity": "rare", "icon": "💥", "name": "王牌脉冲爆裂器", "desc": "任意 ★★★ 皇家王牌击杀敌军时在目标点引发 2.5 码 30 点范围冲击波。"},
    {"id": "relic_ace_revive", "bit": 12, "rarity": "epic", "icon": "🛡", "name": "皇家王牌备用核心", "desc": "所有精锐出厂至少自带 400 XP，且每关首次有 ★★/★★★ 精锐阵亡时在基地重构复活！"},
    {"id": "relic_mobilize", "bit": 13, "rarity": "common", "icon": "⚡", "name": "紧急动员令", "desc": "有效人口上限额外 +15，且皇家精锐征召站生产速度 +30%。"},
    {"id": "relic_forward_bunker", "bit": 14, "rarity": "common", "icon": "🏰", "name": "前线预制空降碉堡", "desc": "每关开局 10 秒自动在基地前线空投 1 座满编陆战队员的碉堡。"},
    {"id": "relic_martyr_hymn", "bit": 15, "rarity": "rare", "icon": "🔥", "name": "英灵战歌广播站", "desc": "我方任意战斗单位阵亡时，8 码内全部存活友军立即进入 4 秒狂暴状态。"},
    {"id": "relic_coalition_banner", "bit": 16, "rarity": "rare", "icon": "🚩", "name": "联军统帅战旗", "desc": "【有友军】所有 AI 友军伤害 +30%、攻速 +20%，且 AI 友军击杀敌军同样为我方皇家精锐提供共享老兵经验（每 5 杀额外奖 +20矿/+10气）；【孤军】改为每 75 秒空降 3 名帝国联军陆战队员。"},
    {"id": "relic_ally_medbay", "bit": 17, "rarity": "epic", "icon": "🏥", "name": "轨道联军急救舱", "desc": "【有友军】每 3 秒为全图全部 AI 友军（含护送载具/建筑）回复 8 点生命与 8 点护盾，且每 60 秒在友军旁空投 1 名皇家精锐与 1 名医疗兵；【孤军】改为每 60 秒在我方主力旁空投 1 名医疗兵与 2 名陆战队员。"},
]

# 8 种随机战场突变因子（战区节点随机挂载，提供真实规则变化与战后军费加成）
MUTATORS: list[dict[str, Any]] = [
    {"id": "mut_rich_veins", "bit": 0, "polarity": "mixed", "bonusPct": 10, "name": "富饶矿脉", "desc": "我方开局 +300 晶体矿，但所有敌军单位最大生命 +20%。"},
    {"id": "mut_bloodlust", "bit": 1, "polarity": "mixed", "bonusPct": 15, "name": "狂暴血潮", "desc": "敌我双方所有战斗单位攻速 +20%、移动速度 +15%。"},
    {"id": "mut_xp_surge", "bit": 2, "polarity": "mixed", "bonusPct": 15, "name": "高能战区", "desc": "我方精锐获取经验翻倍 (200%)，敌军全员护甲 +2。"},
    {"id": "mut_airdrop", "bit": 3, "polarity": "positive", "bonusPct": 0, "name": "帝国轨道援助", "desc": "每 85 秒在主力旁空投 1 名已解锁的随机皇家精锐增援。"},
    {"id": "mut_bounty_hunt", "bit": 4, "polarity": "positive", "bonusPct": 20, "name": "战地悬赏通缉", "desc": "局内每 15 杀 +30矿/+15气，且战后结算军费额外 +20%。"},
    {"id": "mut_iron_tide", "bit": 5, "polarity": "challenge", "bonusPct": 25, "name": "钢铁洪流", "desc": "【高危】敌军最大生命 +25%、伤害 +20%（战后军费 +25%）。"},
    {"id": "mut_rapid_swarm", "bit": 6, "polarity": "challenge", "bonusPct": 25, "name": "极速突进", "desc": "【高危】敌军攻击速度与移动速度 +25%（战后军费 +25%）。"},
    {"id": "mut_regen_shell", "bit": 7, "polarity": "challenge", "bonusPct": 20, "name": "再生甲壳", "desc": "【高危】敌军护甲 +2 且每秒自动回复 3 点生命（战后军费 +20%）。"},
    {"id": "mut_avenger", "bit": 8, "polarity": "challenge", "bonusPct": 25, "name": "复仇战士", "desc": "【高危】敌方战斗单位阵亡时强化 5 码内至多 2 名存活敌军（每层攻速/伤害 +12%、移速 +8% 并回血 15%，最多 3 层）。"},
    {"id": "mut_barrier", "bit": 9, "polarity": "challenge", "bonusPct": 20, "name": "战术护盾矩阵", "desc": "【高危】全部敌军战斗单位获得能量护盾（轻型 15 / 重型 60 +1 盾甲）并缓慢充能。"},
    {"id": "mut_self_destruct", "bit": 10, "polarity": "challenge", "bonusPct": 25, "name": "自毁程序", "desc": "【高危】敌军战斗单位阵亡时自爆，对 2.5 码内我方与友军造成 10% 自身生命（8~28 点）溅射伤害。"},
    {"id": "mut_vampiric_foe", "bit": 11, "polarity": "challenge", "bonusPct": 20, "name": "吸血嗜血敌军", "desc": "【高危】敌军伤害 +12%，每次击杀我方或友军回复 20% 最大生命并进入 5 秒嗜血狂暴。"},
    {"id": "mut_long_range", "bit": 12, "polarity": "challenge", "bonusPct": 25, "name": "远程火力压制", "desc": "【高危】敌军战斗单位与防御建筑射程 +1.5、武器伤害 +15%。"},
    {"id": "mut_elite_reinforce", "bit": 13, "polarity": "challenge", "bonusPct": 30, "name": "敌方空降奇袭", "desc": "【高危】第 150 秒起每 150 秒从敌方前线派出一支分级突袭小队（随层数递增兵力）直扑我方主力。"},
]

# 10 种通用战区机制（所有战斗节点随机抽取，确保每关都有丰富规则变化）
MECHANICS: list[dict[str, Any]] = [
    {"id": "mech_orbital_supply", "bit": 0, "name": "轨降突击增援", "desc": "每隔 65 秒在主力旁免费空投 1 名随机已解锁皇家精锐与 2 名陆战队员。"},
    {"id": "mech_emp_storm", "bit": 1, "name": "EMP 磁暴脉冲", "desc": "每 50 秒剥除全图敌军 50% 当前护盾，并使我方精锐攻速 +30%（持续 8 秒）。"},
    {"id": "mech_bounty_elite", "bit": 2, "name": "战场悬赏首领", "desc": "每 75 秒随机标记 1 名强力敌军为悬赏首领；击杀即奖 +120矿/+60气 与全精锐 +250 XP。"},
    {"id": "mech_chrono_field", "bit": 3, "name": "时空超频窗口", "desc": "每 45 秒全图友军开启 12 秒超频（攻速 +35%、移动速度 +20%）。"},
    {"id": "mech_volatile_foes", "bit": 4, "name": "爆裂能量余波", "desc": "敌军阵亡有 35% 概率炸出 20 点范围余波，击杀者回复 15% 最大生命并进入狂暴。"},
    {"id": "mech_scrap_storm", "bit": 5, "name": "战场废铁风暴", "desc": "击杀任意敌军有 35% 概率立刻回收 +20 晶体矿与 +10 高能瓦斯。"},
    {"id": "mech_ace_trial", "bit": 6, "name": "王牌晋升试炼", "desc": "本关所有精锐共享经验翻倍 (200%)，且每当精锐晋升至 ★★★ 王牌时全军瞬间回满血盾。"},
    {"id": "mech_siege_barrage", "bit": 7, "name": "休伯利安主炮覆盖", "desc": "每 55 秒休伯利安号锁定我方附近敌群轰击 3.8 码造成 55 点高爆伤害。"},
    {"id": "mech_forward_beacon", "bit": 8, "name": "战术信标机降", "desc": "第 15 秒及每 90 秒在主力旁空投 2 座自动机枪塔与 1 名战地医疗兵。"},
    {"id": "mech_adrenaline_rush", "bit": 9, "name": "绝境肾上腺素", "desc": "我方单位生命跌破 50% 时自动爆发攻速 +25% 与 25 点临时护盾（18秒冷却）。"},
    {"id": "mech_ally_surge", "bit": 10, "allyOnly": True, "name": "联军总攻号角", "desc": "【友军战区专属】每 50 秒全图 AI 友军与我方部队同时进入 12 秒联军狂暴（攻速 +35%、伤害 +25%、移速 +20%）并回复 20% 生命。"},
    {"id": "mech_ally_fortify", "bit": 11, "allyOnly": True, "name": "友军前线医疗网", "desc": "【友军战区专属】全部 AI 友军最大生命 +30% 且每秒回复 5 点生命，友军击杀敌军有 30% 概率为我方空投 +20矿/+10气。"},
    {"id": "mech_enemy_barrage", "bit": 12, "polarity": "hazard", "name": "敌军轨道火力压制", "desc": "【高危机制】第 70 秒起每 90 秒红标预警 4 秒后轨道轰炸（3.2 码 28 伤害）；规避后全军获 6 秒反击狂暴。"},
    {"id": "mech_dark_champion", "bit": 13, "polarity": "hazard", "name": "暗影魔将降临", "desc": "【高危机制】第 80 秒起每 110 秒强化 1 名敌军为「暗影魔将」（生命×1.8、伤害+25%、100护盾）；斩杀奖 +180矿/+90气 与全精锐 +400 XP！"},
    {"id": "mech_attrition_field", "bit": 14, "polarity": "hazard", "name": "辐射腐化风暴", "desc": "【双刃机制】每 55 秒爆发 10 秒辐射风暴：敌我双方攻速 +30%，但敌军额外获 +25% 伤害与 40 护盾；风暴结束我方回复 15% 生命。"},
]

# 16 种特色地图专属机制（特定战役关卡每局必从中随机抽取 1 项专属机制）
SPECIAL_MECHANICS: list[dict[str, Any]] = [
    {"id": "smech_kadir_thaw", "code": 1, "missionIds": ["hots_harvest_of_screams", "hots_shoot_the_messenger"], "name": "卡迪尔热能空投", "desc": "【专属】每 40 秒抵御极寒空投 +120矿/+60气 并为全图友军回复 25 点生命与护盾。"},
    {"id": "smech_kadir_frostbite", "code": 2, "missionIds": ["hots_harvest_of_screams", "hots_shoot_the_messenger"], "name": "冰川碎裂冲击", "desc": "【专属】我方精锐每次击杀均触发 2.5 码 25 点寒冰溅射伤害。"},
    {"id": "smech_aiur_drop", "code": 3, "missionIds": ["lotv_for_aiur", "lotv_amons_reach"], "name": "艾尔轨道折跃舱", "desc": "【专属】无惧孤军深入：每 35 秒在主力旁强行空降 2 名陆战队员与 1 名皇家精锐。"},
    {"id": "smech_aiur_zeal", "code": 4, "missionIds": ["lotv_for_aiur", "lotv_amons_reach"], "name": "远征狂热冲锋", "desc": "【专属】全军移速 +18%，每次击杀回复 25 生命，每累计 18 杀空投 1 名皇家战地天使。"},
    {"id": "smech_outbreak_napalm", "code": 5, "missionIds": ["wol_outbreak", "wol_evacuation"], "name": "凝固汽油净火", "desc": "【专属】全军攻速 +18%，每次击杀回复 10 生命并对周围 2 码造成 15 点火焰溅射。"},
    {"id": "smech_outbreak_dawn", "code": 6, "missionIds": ["wol_outbreak", "wol_evacuation"], "name": "黎明净化小队", "desc": "【专属】每 65 秒在主力旁空投 2 名重装火焰突击兵协助清剿尸潮。"},
    {"id": "smech_zero_bunker", "code": 7, "missionIds": ["wol_zero_hour", "wol_outlaws"], "name": "帝国预制堡垒网", "desc": "【专属】每 85 秒在基地周边空投 1 座满编陆战队员的防线碉堡。"},
    {"id": "smech_zero_counter", "code": 8, "missionIds": ["wol_zero_hour", "wol_outlaws"], "name": "反攻号角赏金", "desc": "【专属】每 12 杀奖 +60矿/+30气，每 40 杀免费空投 1 名随机皇家精锐。"},
    {"id": "smech_lava_mule", "code": 9, "missionIds": ["wol_devils_playground"], "name": "耐热矿螺空投", "desc": "【专属】全军移速 +18% 避险，每 30 秒在基地旁免费空投 1 台矿螺抢采高能晶体。"},
    {"id": "smech_lava_surge", "code": 10, "missionIds": ["wol_devils_playground"], "name": "地热聚能武器", "desc": "【专属】吸收红石峡谷地热：全军伤害 +16%，精锐击杀触发 2.2 码 18 点灼烧溅射。"},
    {"id": "smech_train_ambush", "code": 11, "missionIds": ["wol_train_robbery", "wol_smash_and_grab"], "name": "劫掠穿甲伏击", "desc": "【专属】全军移速 +18%，精锐击杀高血目标触发 2.5 码 35 点穿甲爆破。"},
    {"id": "smech_train_loot", "code": 12, "missionIds": ["wol_train_robbery", "wol_smash_and_grab"], "name": "列车黑市劫掠", "desc": "【专属】每 12 杀掠夺 +80矿/+40气，同时全军进入 4 秒狂暴状态。"},
    {"id": "smech_dig_overclock", "code": 13, "missionIds": ["wol_the_dig", "lotv_sky_shield"], "name": "高地纳米维修网", "desc": "【专属】每 2 秒全图我方单位回复 4 点生命与 4 点护盾，稳固高地阵线。"},
    {"id": "smech_dig_bastion", "code": 14, "missionIds": ["wol_the_dig", "lotv_sky_shield"], "name": "激光钻机聚焦打击", "desc": "【专属】每 55 秒对接近我方的敌群发动 3.5 码 65 点高能聚焦打击。"},
    {"id": "smech_boss_hyperion", "code": 15, "missionIds": ["wol_media_blitz", "wol_gates_of_hell", "hots_hand_of_darkness", "hots_the_reckoning", "lotv_brothers_in_arms"], "name": "休伯利安终局支援", "desc": "【专属】每 45 秒空投 1 名皇家精锐并发射 60 点伤害轨道主炮轰击敌群。"},
    {"id": "smech_boss_laststand", "code": 16, "missionIds": ["wol_media_blitz", "wol_gates_of_hell", "hots_hand_of_darkness", "hots_the_reckoning", "lotv_brothers_in_arms"], "name": "帝国终局总动员", "desc": "【专属】有效人口上限额外 +20、开局 +400矿/+200气、全精锐出厂直接为 ★老兵！"},
]

CONTRACTS: list[dict[str, Any]] = [
    {"id": "enemy_iron", "bit": 0, "name": "铁血敌军", "bonusPct": 30, "desc": "所有敌军战斗单位获得 +30% 生命与 +20% 伤害。"},
    {"id": "enemy_haste", "bit": 1, "name": "疾风狂潮", "bonusPct": 30, "desc": "所有敌军单位移速与攻速 +25%。"},
    {"id": "low_supply", "bit": 2, "name": "极限精锐配给", "bonusPct": 40, "desc": "玩家人口上限再削减 20（最低 60），极致精锐考验！"},
    {"id": "enemy_armor", "bit": 3, "name": "敌军重甲再生", "bonusPct": 25, "desc": "所有敌军护甲 +2，且每秒回复 2 点生命。"},
    {"id": "enemy_shield", "bit": 4, "name": "能量偏导敌阵", "bonusPct": 30, "desc": "所有敌军战斗单位配备可充能能量护盾（轻型 15 / 重型 60 +1 盾甲）。"},
    {"id": "enemy_avenger", "bit": 5, "name": "死战复仇协议", "bonusPct": 35, "desc": "激活敌军「复仇战士」阵亡叠加效应，且重型/英雄敌军生命额外 +40%。"},
    {"id": "enemy_ambush", "bit": 6, "name": "全境追猎奇袭", "bonusPct": 35, "desc": "第 140 秒起每 140 秒派出一支分级敌军突袭小队主动突袭我方主力或基地！"},
]

THREAT_TIERS: list[dict[str, Any]] = [
    {"level": 1, "label": "标准防线", "desc": "敌军保持原版基础属性"},
    {"level": 2, "label": "警戒提升", "desc": "敌军生命 +6%、伤害 +4%、攻速 +2%"},
    {"level": 3, "label": "重装戒备", "desc": "敌军生命 +12%、伤害 +8%、攻速 +4%"},
    {"level": 4, "label": "精锐集结", "desc": "敌军生命 +20%、伤害 +12%、攻速 +6%"},
    {"level": 5, "label": "强袭反扑", "desc": "敌军生命 +28%、伤害 +16%、攻速 +8%"},
    {"level": 6, "label": "铁壁围剿", "desc": "敌军生命 +36%、伤害 +20%、攻速 +10%、护甲 +1，周期派出敌军反扑小队"},
    {"level": 7, "label": "末日防线", "desc": "敌军生命 +45%、伤害 +25%、攻速 +12%、护甲 +1，周期敌军反扑"},
    {"level": 8, "label": "终极决战", "desc": "敌军生命 +55%、伤害 +30%、攻速 +15%、护甲 +1，周期敌军反扑"},
]

# 8 种高抉择随机肉鸽事件
TACTICAL_EVENTS: dict[str, dict[str, Any]] = {
    "drill_instructor": {
        "id": "drill_instructor",
        "title": "皇家教官特训营",
        "desc": "克哈资深教官可为你的下场战役进行紧急特训，或者把闲置军备变现。",
        "choices": [
            {"id": "vet_boost", "label": "支付 90 军费特训：下一关所有精锐出厂直接为 ★老兵 (800 XP)", "cost": 90},
            {"id": "take_funds", "label": "变卖冗余弹药：直接获得 +130 军费与全池 +1 免费刷新", "cost": 0},
        ],
    },
    "black_market": {
        "id": "black_market",
        "title": "星际黑市军火船",
        "desc": "一艘无旗号走私船发送加密信号，愿意以超值条件交易稀缺蓝图或情报。",
        "choices": [
            {"id": "free_unit", "label": "免费随机解锁 1 个未解锁的皇家精锐兵种（全满则改得 +240 军费）", "cost": 0},
            {"id": "black_relic", "label": "支付 140 军费购买走私密封箱：开启「遗物 3 选 1」", "cost": 140},
            {"id": "sell_intel", "label": "出售敌后情报：安全获得 +170 军费", "cost": 0},
        ],
    },
    "orbital_salvage": {
        "id": "orbital_salvage",
        "title": "轨道战场残骸打捞",
        "desc": "探测器发现一片完整反应堆残骸，强行拆解会引来附近帝国重兵。",
        "choices": [
            {"id": "risky_salvage", "label": "强行拆解核心：立得 +280 军费，但下一关强制附加「铁血敌军」", "cost": 0},
            {"id": "safe_salvage", "label": "稳妥回收外围物资：获得 +140 军费", "cost": 0},
        ],
    },
    "field_logistics": {
        "id": "field_logistics",
        "title": "后勤补给舰会合",
        "desc": "帝国补给舰群穿过跃迁点抵达，可选择实装实验科技或全军整备。",
        "choices": [
            {"id": "free_reg", "label": "免费随机解锁 1 项「常规军团科技」（全满则改得 +180 军费）", "cost": 0},
            {"id": "reroll_surge", "label": "接管舰队补给清单：立即获得 +2 次全池免费刷新", "cost": 0},
        ],
    },
    "ancient_vault": {
        "id": "ancient_vault",
        "title": "萨尔纳加遗物密室",
        "desc": "地下神庙中封存着远古遗物核心，但强行突破能量场会暴露行踪。",
        "choices": [
            {"id": "vault_relic", "label": "开启遗物 3 选 1（下一关强制附加「疾风狂潮」契约）", "cost": 0},
            {"id": "vault_perk", "label": "提取战术数据晶核：随机解锁 1 项已解锁兵种或通用天赋", "cost": 0},
        ],
    },
    "hyperion_lab": {
        "id": "hyperion_lab",
        "title": "休伯利安移动实验室",
        "desc": "斯旺和施泰特曼正在进行前线科研测试，需要战地指挥官选择实验方向。",
        "choices": [
            {"id": "lab_tech", "label": "支付 110 军费资助研发：随机获得 1 项原版军械库或实验室科技", "cost": 110},
            {"id": "lab_xp", "label": "使用模拟演习舱：下一关所有精锐出厂直接为 ★老兵 (800 XP)", "cost": 0},
        ],
    },
    "mercenary_bar": {
        "id": "mercenary_bar",
        "title": "死水空间站酒馆",
        "desc": "几位经验老到的雇佣兵小队长正在寻觅出价合理的指挥官。",
        "choices": [
            {"id": "hire_ace", "label": "支付 150 军费雇佣王牌教官团：下一关精锐出厂即为 ★★精英 (2000 XP)", "cost": 150},
            {"id": "bar_rumor", "label": "打听黑市情报：获得 +1 次全池免费刷新与 +90 军费", "cost": 0},
        ],
    },
    "xelnaga_shrine": {
        "id": "xelnaga_shrine",
        "title": "残破星灵折跃祭坛",
        "desc": "祭坛残留的能量既可用来强化遗物共鸣，也能换取大笔黑市军费。",
        "choices": [
            {"id": "shrine_relic", "label": "献祭 100 军费激活共鸣：开启「遗物 3 选 1」", "cost": 100},
            {"id": "shrine_credits", "label": "拆解凯达林水晶出售：直接获得 +200 军费", "cost": 0},
        ],
    },
    "coalition_liaison": {
        "id": "coalition_liaison",
        "title": "联军前线联络官",
        "desc": "来自帝国、星灵与游骑兵联军的联络官请求协同调度战区资源与重装增援。",
        "choices": [
            {"id": "ally_overdrive", "label": "支付 100 军费调拨重装支援：下一关 AI 友军伤害 +50%、生命 +50%、攻速 +20%、护甲 +1（孤军关改为开局 +200矿 与 2 名精锐）", "cost": 100},
            {"id": "ally_relic", "label": "接受联军军需赠礼：直接获得 1 件「联军遗物」（全满则开启遗物 3 选 1）", "cost": 0},
            {"id": "ally_funds", "label": "交换战区补给配额：立即获得 +150 军费与 +1 次全池免费刷新", "cost": 0},
        ],
    },
}

CAMP_ACTIONS: list[dict[str, Any]] = [
    {"id": "train_vet", "title": "战前实弹演练", "cost": 0, "desc": "免费：下一关所有新征召与替换精锐出厂即达 ★老兵 (800 XP)。"},
    {"id": "train_elite", "title": "皇家王牌特训", "cost": 120, "desc": "花费 120 军费：下一关所有精锐出厂直接达到 ★★精英 (2000 XP)。"},
    {"id": "resupply", "title": "后勤休整补给", "cost": 0, "desc": "免费：立即获得 +140 军费，且获得 +1 次全池免费刷新。"},
    {"id": "coalition_pact", "title": "联军联合战前简报", "cost": 0, "desc": "免费：下一关全部 AI 友军伤害 +35%、最大生命 +35%、每秒回血 +5（孤军关改为开局空投 +250矿/+120气与 2 名陆战队员）。"},
]

DIFFICULTIES = [
    {"id": 1, "label": "简单"},
    {"id": 2, "label": "普通"},
    {"id": 3, "label": "困难"},
    {"id": 4, "label": "残酷"},
]

GAME_SPEEDS = [
    {"id": 0, "label": "默认"},
    {"id": 3, "label": "标准"},
    {"id": 4, "label": "快"},
    {"id": 5, "label": "极快"},
]


def _pick_mutators(rng: random.Random, count: int, challenge_only: bool = False, exclude: set[str] | None = None) -> list[str]:
    ex = exclude or set()
    pool = [m["id"] for m in MUTATORS if m["id"] not in ex and (not challenge_only or m["polarity"] == "challenge")]
    if count <= 0 or not pool:
        return []
    return rng.sample(pool, k=min(count, len(pool)))


def roll_battle_modifiers(
    mission_id: str,
    rng: random.Random | None = None,
    elite: bool = False,
    boss: bool = False,
    floor: int = 1,
) -> tuple[list[str], list[str], str]:
    """确保每张战斗/精英/Boss图均必带随机 BUFF 与战区机制（1层温和开局，逐层平滑递增）。"""
    r = rng or random.Random()
    mission = find_mission(mission_id)
    has_ally = bool(mission and mission.get("hasAlly"))
    ex_muts = {"mut_elite_reinforce"} if floor <= 3 else set()

    if boss:
        muts = _pick_mutators(r, 2, challenge_only=True)
    elif elite:
        chal = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts)
        rest = [m["id"] for m in MUTATORS if m["id"] not in chal and m["id"] not in ex_muts]
        muts = chal + ([r.choice(rest)] if rest else [])
    elif floor <= 1:
        non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge"]
        muts = [r.choice(non_chal)]
    elif floor <= 4:
        if r.random() < 0.45:
            muts = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts)
        else:
            non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge"]
            muts = [r.choice(non_chal)]
    else:
        chal = _pick_mutators(r, 1, challenge_only=True)
        non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge"]
        muts = chal + ([r.choice(non_chal)] if (non_chal and r.random() < 0.35) else [])

    sp_cands = [sm["id"] for sm in SPECIAL_MECHANICS if mission_id in sm["missionIds"]]
    special_mech = r.choice(sp_cands) if sp_cands else ""

    benefit_mechs = [mc["id"] for mc in MECHANICS if mc.get("polarity") != "hazard" and (has_ally or not mc.get("allyOnly"))]
    ally_mechs = [mc["id"] for mc in MECHANICS if mc.get("allyOnly") and mc.get("polarity") != "hazard"] if has_ally else []
    hazard_mechs = [mc["id"] for mc in MECHANICS if mc.get("polarity") == "hazard"]

    mechs: list[str] = []
    if boss:
        if not special_mech and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.55) else r.choice(benefit_mechs))
        if hazard_mechs:
            mechs.append(r.choice(hazard_mechs))
    elif elite:
        if not special_mech and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.55) else r.choice(benefit_mechs))
        if hazard_mechs and r.random() < 0.50:
            mechs.append(r.choice(hazard_mechs))
        if not mechs and benefit_mechs:
            mechs.append(r.choice(benefit_mechs))
    else:
        need_benefit = not special_mech or r.random() < 0.5
        if need_benefit and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.55) else r.choice(benefit_mechs))
        haz_prob = 0.25 if floor >= 5 else (0.15 if floor >= 2 else 0.0)
        if hazard_mechs and r.random() < haz_prob:
            mechs.append(r.choice(hazard_mechs))
        if not mechs and not special_mech and benefit_mechs:
            mechs.append(r.choice(benefit_mechs))
    return muts, mechs, special_mech


def generate_spire_route(seed: int) -> list[dict[str, Any]]:
    """生成 8 层 × 3 泳道无交叉平面有向无环图（22 节点，同一远征绝不重复关卡，每关必带随机BUFF与机制）。"""
    rng = random.Random(seed)
    t1_pool = [m["id"] for m in MISSIONS if m["tier"] == 1]
    t2_pool = [m["id"] for m in MISSIONS if m["tier"] == 2]
    t3_pool = [m["id"] for m in MISSIONS if m["tier"] == 3]
    rng.shuffle(t1_pool)
    rng.shuffle(t2_pool)
    rng.shuffle(t3_pool)

    ev_keys = list(TACTICAL_EVENTS.keys())
    rng.shuffle(ev_keys)

    # 无重复抽取各层关卡
    used: set[str] = set()

    def pop_mission(primary: list[str], fallback: list[str]) -> str:
        for mid in primary + fallback:
            if mid not in used:
                used.add(mid)
                return mid
        return primary[0]

    def make_combat(nid: str, floor: int, lane: int, mission_id: str, elite: bool = False,
                    boss: bool = False, bonus_pct: int = 0, grants_relic: bool = False,
                    forced_contract: str = "", title_prefix: str = "") -> dict[str, Any]:
        m = find_mission(mission_id)
        muts, mechs, special_mech = roll_battle_modifiers(mission_id, rng=rng, elite=elite, boss=boss, floor=floor)
        return {
            "id": nid, "floor": floor, "lane": lane,
            "type": "boss" if boss else ("elite" if elite else "combat"),
            "missionId": mission_id,
            "title": f"{title_prefix}{m['name']}",
            "eliteRisk": elite or boss,
            "threatLevel": floor,
            "bonusPct": bonus_pct,
            "grantsRelic": grants_relic,
            "mutators": muts,
            "mechanics": mechs,
            "specialMechanic": special_mech,
            "forcedContract": forced_contract,
            "next": [],
            "status": "available" if floor == 1 else "locked",
        }

    nodes: list[dict[str, Any]] = []

    # Floor 1: 3 个不重复 Tier 1 常规战区
    for lane in range(3):
        mid = pop_mission(t1_pool, t2_pool)
        nodes.append(make_combat(f"n_1_{lane}", 1, lane, mid, bonus_pct=0))

    # Floor 2: 1 战区 + 1 随机事件 + 1 战地商店
    f2_kinds = ["combat", "event", "shop"]
    rng.shuffle(f2_kinds)
    for lane, kind in enumerate(f2_kinds):
        nid = f"n_2_{lane}"
        if kind == "combat":
            nodes.append(make_combat(nid, 2, lane, pop_mission(t1_pool, t2_pool), bonus_pct=10))
        elif kind == "event":
            ev_id = ev_keys[0]
            nodes.append({"id": nid, "floor": 2, "lane": lane, "type": "event", "missionId": "", "eventId": ev_id, "title": TACTICAL_EVENTS[ev_id]["title"], "next": [], "status": "locked"})
        else:
            nodes.append({"id": nid, "floor": 2, "lane": lane, "type": "shop", "missionId": "", "title": "前线黑市军械站", "next": [], "status": "locked"})

    # Floor 3: 1 高危精英(掉遗物) + 1 常规战区 + 1 整备营地
    f3_kinds = ["elite", "combat", "camp"]
    rng.shuffle(f3_kinds)
    for lane, kind in enumerate(f3_kinds):
        nid = f"n_3_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 3, lane, pop_mission(t2_pool, t1_pool), elite=True, bonus_pct=40, grants_relic=True, title_prefix="精英 · "))
        elif kind == "combat":
            nodes.append(make_combat(nid, 3, lane, pop_mission(t1_pool + t2_pool, t3_pool), bonus_pct=15))
        else:
            nodes.append({"id": nid, "floor": 3, "lane": lane, "type": "camp", "missionId": "", "title": "战地整备营地", "next": [], "status": "locked"})

    # Floor 4: 1 遗物密匣 + 1 战地商店 + 1 随机事件
    f4_kinds = ["chest", "shop", "event"]
    rng.shuffle(f4_kinds)
    for lane, kind in enumerate(f4_kinds):
        nid = f"n_4_{lane}"
        if kind == "chest":
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "chest", "missionId": "", "title": "帝国遗物密匣", "rewardCredits": 160, "grantsRelic": True, "next": [], "status": "locked"})
        elif kind == "shop":
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "shop", "missionId": "", "title": "走私军火商船", "next": [], "status": "locked"})
        else:
            ev_id = ev_keys[1]
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "event", "missionId": "", "eventId": ev_id, "title": TACTICAL_EVENTS[ev_id]["title"], "next": [], "status": "locked"})

    # Floor 5: 2 战区(Tier 2) + 1 精英战区(Tier 2, 掉遗物)
    f5_kinds = ["combat", "elite", "combat"]
    rng.shuffle(f5_kinds)
    for lane, kind in enumerate(f5_kinds):
        nid = f"n_5_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 5, lane, pop_mission(t2_pool, t3_pool), elite=True, bonus_pct=45, grants_relic=True, title_prefix="精英 · "))
        else:
            nodes.append(make_combat(nid, 5, lane, pop_mission(t2_pool, t1_pool), bonus_pct=20))

    # Floor 6: 1 高危精英(Tier 2/3, 掉遗物) + 1 整备营地 + 1 战地商店
    f6_kinds = ["elite", "camp", "shop"]
    rng.shuffle(f6_kinds)
    for lane, kind in enumerate(f6_kinds):
        nid = f"n_6_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 6, lane, pop_mission(t2_pool + t3_pool, t1_pool), elite=True, bonus_pct=50, grants_relic=True, title_prefix="高危 · "))
        elif kind == "camp":
            nodes.append({"id": nid, "floor": 6, "lane": lane, "type": "camp", "missionId": "", "title": "总攻前哨营地", "next": [], "status": "locked"})
        else:
            nodes.append({"id": nid, "floor": 6, "lane": lane, "type": "shop", "missionId": "", "title": "皇家黑市旗舰", "next": [], "status": "locked"})

    # Floor 7: 1 整备营地 + 1 战前事件 + 1 Tier 3 先锋攻坚(掉遗物)
    f7_kinds = ["camp", "event", "combat"]
    rng.shuffle(f7_kinds)
    for lane, kind in enumerate(f7_kinds):
        nid = f"n_7_{lane}"
        if kind == "camp":
            nodes.append({"id": nid, "floor": 7, "lane": lane, "type": "camp", "missionId": "", "title": "决战前夜整备营", "next": [], "status": "locked"})
        elif kind == "event":
            ev_id = ev_keys[2]
            nodes.append({"id": nid, "floor": 7, "lane": lane, "type": "event", "missionId": "", "eventId": ev_id, "title": TACTICAL_EVENTS[ev_id]["title"], "next": [], "status": "locked"})
        else:
            nodes.append(make_combat(nid, 7, lane, pop_mission(t3_pool, t2_pool), bonus_pct=30, grants_relic=True, title_prefix="先锋 · "))

    # Floor 8: 终极决战 Boss（从 Tier 3 其余关卡抽取）
    boss_mid = pop_mission(t3_pool, t2_pool)
    nodes.append(make_combat("n_8_1", 8, 1, boss_mid, elite=True, boss=True, bonus_pct=60, grants_relic=False, forced_contract="enemy_iron", title_prefix="终极决战 · "))

    # 平面无交叉连线（每层 0..2 -> 下一层 0..2，保证入度>=1 且不交叉）
    by_fl = {(n["floor"], n["lane"]): n for n in nodes}
    for f in range(1, 7):
        # 始终保留直连 l -> l，确保所有节点可达且出度>=1
        for l in range(3):
            by_fl[(f, l)]["next"].append(by_fl[(f + 1, l)]["id"])
        # 左侧交叉口 (0<->1) 与 右侧交叉口 (1<->2) 各随机选一条单向斜边
        left_diag = rng.choice([(0, 1), (1, 0), None])
        if left_diag:
            s, t = left_diag
            tid = by_fl[(f + 1, t)]["id"]
            if tid not in by_fl[(f, s)]["next"]:
                by_fl[(f, s)]["next"].append(tid)
        right_diag = rng.choice([(1, 2), (2, 1), None])
        if right_diag:
            s, t = right_diag
            tid = by_fl[(f + 1, t)]["id"]
            if tid not in by_fl[(f, s)]["next"]:
                by_fl[(f, s)]["next"].append(tid)

    # 第 7 层全部汇入第 8 层 Boss
    for l in range(3):
        by_fl[(7, l)]["next"] = ["n_8_1"]

    return nodes


def find_mission(mission_id: str) -> dict[str, Any] | None:
    for m in MISSIONS:
        if m["id"] == mission_id:
            return m
    return None


def unit_index() -> dict[str, dict[str, Any]]:
    return {u["id"]: u for u in UNITS}


def perk_index() -> dict[str, dict[str, Any]]:
    idx: dict[str, dict[str, Any]] = {}
    for u in UNITS:
        for p in u["perks"]:
            idx[p["id"]] = {**p, "unitId": u["id"], "unitName": u["name"], "race": u["race"]}
    for dp in DOCTRINE_PERKS:
        idx[dp["id"]] = {**dp, "race": "terran"}
    return idx


def regular_index() -> dict[str, dict[str, Any]]:
    return {r["id"]: r for r in REGULAR_UPGRADES}


def relic_index() -> dict[str, dict[str, Any]]:
    return {r["id"]: r for r in RELICS}


def mutator_index() -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in MUTATORS}


def mechanic_index() -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in MECHANICS}


def special_mechanic_index() -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in SPECIAL_MECHANICS}


def contract_index() -> dict[str, dict[str, Any]]:
    return {c["id"]: c for c in CONTRACTS}
