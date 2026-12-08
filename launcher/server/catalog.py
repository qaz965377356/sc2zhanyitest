"""《精锐纪元》v0.3.1 静态目录：35张跨战役地图（尤摩扬重制WoL×27 + HotS×4 + LotV×4）、13泰伦精锐、天赋/科技/遗物/突变/进阶。"""
from __future__ import annotations

import random
from typing import Any

# 35 张经本地审计无卡关战役底图（自由之翼尤摩扬重制×27 + 虫群之心×4 + 虚空之遗×4）
MISSIONS: list[dict[str, Any]] = [
    # ===== Tier 1 前期开局战区 (9 关) =====
    {
        "id": "wol_outlaws", "name": "亡命之徒", "enName": "The Outlaws",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "伸缩桥机关 · 塔达林伏兵 · 矿区守卫 · 尤摩扬科技底盘",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_outlaws.SC2Map",
        "vanillaFile": "traynor02.SC2Map", "difficultyStars": 2, "baseReward": 260,
        "summary": "玛·萨拉叛军突围战（尤摩扬重制）：打通可控伸缩桥并突破塔达林伏兵与矿区守卫，击溃帝国前哨。",
    },
    {
        "id": "wol_evacuation", "name": "大撤离", "enName": "The Evacuation",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "escort", "mapStyleLabel": "护送推进", "mapEdition": "umojan",
        "umojanHighlights": "左右双民兵AI阵线(153单位) · 坑道虫与利维坦虫群",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "左右双民兵AI阵线与车队",
        "mapRelPath": "EliteEpoch/ee_wol_evacuation.SC2Map",
        "vanillaFile": "thanson01.SC2Map", "difficultyStars": 2, "baseReward": 270,
        "summary": "护送殖民车队穿越虫群封锁（尤摩扬重制）：与左右两路民兵 AI 阵线并肩突破坑道虫与虫群封锁。",
    },
    {
        "id": "wol_outbreak", "name": "大爆发", "enName": "Outbreak",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "P7民兵AI基地(清区自动推进布防) · 感染暴君与潜地怪",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "民兵AI前哨(清区推进)",
        "mapRelPath": "EliteEpoch/ee_wol_outbreak.SC2Map",
        "vanillaFile": "thanson02.SC2Map", "difficultyStars": 2, "baseReward": 290,
        "summary": "昼守夜攻清剿感染城区（尤摩扬重制）：保护并协同 P7 民兵 AI 基地，每清理一片感染区民兵将自动前移布防。",
    },
    {
        "id": "wol_devils_playground", "name": "恶魔游乐场", "enName": "The Devil's Playground",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "resource", "mapStyleLabel": "资源抢夺", "mapEdition": "umojan",
        "umojanHighlights": "7座可控伸缩桥 · 132矿扩容 · 巨型灰烬虫Boss · 凯莫瑞安哨站",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_devils_playground.SC2Map",
        "vanillaFile": "ttosh01.SC2Map", "difficultyStars": 2, "baseReward": 290,
        "summary": "红石峡谷采矿战（尤摩扬重制）：地形大幅扩容并新增 7 座可控伸缩桥、凯莫瑞安哨站与巨型灰烬虫 Boss。",
    },
    {
        "id": "hots_harvest_of_screams", "name": "收割悲鸣", "enName": "Harvest of Screams",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 1,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_hots_harvest_of_screams.SC2Map",
        "vanillaFile": "zexpedition01.SC2Map", "difficultyStars": 2, "baseReward": 310,
        "summary": "【泰伦远征换装】卡迪尔寒冰风暴突袭：泰伦指挥官率领陆战小队唤醒前线基地。",
    },
    {
        "id": "hots_shoot_the_messenger", "name": "拦截信使", "enName": "Shoot the Messenger",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 1,
        "mapStyle": "intercept", "mapStyleLabel": "机动拦截", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_hots_shoot_the_messenger.SC2Map",
        "vanillaFile": "zexpedition02.SC2Map", "difficultyStars": 3, "baseReward": 320,
        "summary": "【泰伦远征换装】极寒星区截杀星灵穿梭机：全套泰伦空地防空阵线迎战黄金舰队。",
    },
    {
        "id": "lotv_for_aiur", "name": "为了艾尔", "enName": "For Aiur!",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 1,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": True, "allyDesc": "星灵黄金舰队友军",
        "mapRelPath": "EliteEpoch/ee_lotv_for_aiur.SC2Map",
        "vanillaFile": "paiur01.SC2Map", "difficultyStars": 2, "baseReward": 300,
        "summary": "【泰伦远征换装】无基地特种强攻关：星灵部队全员换装泰伦皇家精锐撕碎虫巢防线。",
    },
    {
        "id": "wol_welcome_to_the_jungle", "name": "欢迎来到丛林", "enName": "Welcome to the Jungle",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "resource", "mapStyleLabel": "资源抢夺", "mapEdition": "umojan",
        "umojanHighlights": "托什双分矿幽魂AI协战 · 61矿扩容 · 塔达林地嗪护卫",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "托什双分矿幽魂AI",
        "mapRelPath": "EliteEpoch/ee_wol_welcome_to_the_jungle.SC2Map",
        "vanillaFile": "ttosh02.SC2Map", "difficultyStars": 2, "baseReward": 300,
        "summary": "拜舍尔抢采地嗪战（尤摩扬重制）：托什建立双分矿幽魂 AI 底座为你掩护推进，与塔达林护卫争夺高能地嗪。",
    },
    {
        "id": "wol_whispers_of_doom", "name": "末日密语", "enName": "Whispers of Doom",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 1,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "RPG重制为完整尤摩扬基地关 · 泽拉图与卡拉斯星灵AI并肩突围",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "卡拉斯星灵AI盟友",
        "mapRelPath": "EliteEpoch/ee_wol_whispers_of_doom.SC2Map",
        "vanillaFile": "tzeratul01.SC2Map", "difficultyStars": 2, "baseReward": 300,
        "summary": "奥拉之行尤摩扬重制版：原版纯潜行 RPG 重制为完整尤摩扬基地推进战，泽拉图联手卡拉斯星灵 AI 硬撼萨古拉斯虫巢。",
    },

    # ===== Tier 2 中段主力/精英战区 (15 关) =====
    {
        "id": "wol_zero_hour", "name": "零点行动", "enName": "Zero Hour",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "87矿3气扩容 · 四路超大规模虫群 · 6波可救起义军",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_zero_hour.SC2Map",
        "vanillaFile": "traynor03.SC2Map", "difficultyStars": 3, "baseReward": 360,
        "summary": "死守20分钟等待休伯利安号撤离（尤摩扬重制）：主副矿扩容至87矿3气，顶住四路重甲虫潮与潜地奇袭并营救6路起义军。",
    },
    {
        "id": "wol_train_robbery", "name": "火车大劫案", "enName": "The Great Train Robbery",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "intercept", "mapStyleLabel": "机动拦截", "mapEdition": "umojan",
        "umojanHighlights": "4路帝国列车守军 + 3路潜伏者虫巢混战",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_train_robbery.SC2Map",
        "vanillaFile": "thorner01.SC2Map", "difficultyStars": 3, "baseReward": 370,
        "summary": "塔桑尼斯机动伏击战（尤摩扬重制）：三方势力混战，在三路虫群骚扰下拦截 4 路重兵护航的帝国补给列车。",
    },
    {
        "id": "wol_smash_and_grab", "name": "强行夺取", "enName": "Smash and Grab",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "timed", "mapStyleLabel": "限时突袭", "mapEdition": "umojan",
        "umojanHighlights": "3座可控伸缩桥 · 护盾电池塔达林 · 虫群夹击",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_smash_and_grab.SC2Map",
        "vanillaFile": "ttychus01.SC2Map", "difficultyStars": 3, "baseReward": 390,
        "summary": "蒙里斯抢夺萨尔纳加神器（尤摩扬重制）：夺取 3 座伸缩桥通道，击穿带护盾电池加护的塔达林重兵防线。",
    },
    {
        "id": "wol_the_dig", "name": "挖宝行动", "enName": "The Dig",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "击杀执政官解救莫比斯远征队转为永久AI盟友 · 7路星灵舰队",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战(可救莫比斯盟友)",
        "mapRelPath": "EliteEpoch/ee_wol_the_dig.SC2Map",
        "vanillaFile": "ttychus02.SC2Map", "difficultyStars": 4, "baseReward": 410,
        "summary": "希尔高地激光钻机攻防战（尤摩扬重制）：优先击杀高台执政官可解救莫比斯远征队（80单位）转为永久无限重建 AI 盟友，协防 7 路星灵重兵。",
    },
    {
        "id": "lotv_amons_reach", "name": "埃蒙之触", "enName": "Amon's Reach",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 2,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": True, "allyDesc": "萨古拉斯星灵守军",
        "mapRelPath": "EliteEpoch/ee_lotv_amons_reach.SC2Map",
        "vanillaFile": "pshakuras01.SC2Map", "difficultyStars": 3, "baseReward": 390,
        "summary": "【泰伦远征换装】萨古拉斯异虫清剿战：以泰伦重火力夺回折跃导管与发射台。",
    },
    {
        "id": "lotv_sky_shield", "name": "天空之盾", "enName": "Sky Shield",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 2,
        "mapStyle": "escort", "mapStyleLabel": "护送推进", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": True, "allyDesc": "雷诺帝国联军",
        "mapRelPath": "EliteEpoch/ee_lotv_sky_shield.SC2Map",
        "vanillaFile": "pkorhal01.SC2Map", "difficultyStars": 4, "baseReward": 420,
        "summary": "【泰伦远征换装】克哈高空轨道平台攻坚：配合帝国友军修复坠落边缘的天空之盾。",
    },
    {
        "id": "wol_safe_haven", "name": "拯救海文", "enName": "Safe Haven",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "三路殖民军团AI防线 · 净化者母舰Boss(漩涡/净化光束)",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "殖民军团陆空三路AI",
        "mapRelPath": "EliteEpoch/ee_wol_safe_haven.SC2Map",
        "vanillaFile": "thanson03a.SC2Map", "difficultyStars": 3, "baseReward": 400,
        "summary": "海文星保卫战（尤摩扬重制）：与三路殖民陆空 AI 军团联防前哨，拆毁星灵枢纽并击落净化者母舰 Boss。",
    },
    {
        "id": "wol_havens_fall", "name": "海文的陷落", "enName": "Haven's Fall",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "塞兰迪斯星灵巡逻舰队协防 · 感染星区与利维坦虫群",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "塞兰迪斯星灵舰队AI",
        "mapRelPath": "EliteEpoch/ee_wol_havens_fall.SC2Map",
        "vanillaFile": "thanson03b.SC2Map", "difficultyStars": 3, "baseReward": 400,
        "summary": "海文星净化战（尤摩扬重制）：在塞兰迪斯黄金舰队 AI 巡航掩护下逐片焚毁感染定居点与利维坦增援。",
    },
    {
        "id": "wol_cutthroat", "name": "博弈", "enName": "Cutthroat",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "resource", "mapStyleLabel": "资源抢夺", "mapEdition": "umojan",
        "umojanHighlights": "米拉·汉四分矿扩张与打击战机AI · 废料抢矿竞速",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "米拉·汉四矿攻势AI",
        "mapRelPath": "EliteEpoch/ee_wol_cutthroat.SC2Map",
        "vanillaFile": "thorner02.SC2Map", "difficultyStars": 3, "baseReward": 390,
        "summary": "亡者港废料竞速战（尤摩扬重制）：抢集 6000 废料雇佣米拉·汉四矿大军及打击战机 AI 碾平奥兰上校要塞。",
    },
    {
        "id": "wol_engine_of_destruction", "name": "毁灭引擎", "enName": "Engine of Destruction",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "escort", "mapStyleLabel": "护送推进", "mapEdition": "umojan",
        "umojanHighlights": "护航奥丁扫荡帝国基地 · 200废料5阶强化奥丁 + 伸缩桥机关",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_engine_of_destruction.SC2Map",
        "vanillaFile": "thorner03.SC2Map", "difficultyStars": 3, "baseReward": 400,
        "summary": "瓦尔哈拉毁灭引擎（尤摩扬重制）：搜集战地废料将奥丁一路强化至 5 阶，打通伸缩桥护航奥丁踏平五座帝国基地。",
    },
    {
        "id": "wol_breakout", "name": "营救", "enName": "Breakout",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "RPG重制为完整基地关 · 托什配合雷诺四路纵队AI总攻监狱",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "雷诺四路纵队AI",
        "mapRelPath": "EliteEpoch/ee_wol_breakout.SC2Map",
        "vanillaFile": "ttosh03a.SC2Map", "difficultyStars": 4, "baseReward": 420,
        "summary": "新福尔松劫狱战（尤摩扬重制）：原版单英雄潜行重制为完整基地攻防，指挥托什协同雷诺四路 AI 部队解放监区。",
    },
    {
        "id": "wol_moebius_factor", "name": "莫比斯代理人", "enName": "The Moebius Factor",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "timed", "mapStyleLabel": "限时突袭", "mapEdition": "umojan",
        "umojanHighlights": "5组可控伸缩桥 + 莫比斯协防AI · 抢在凯瑞甘前销毁数据核心",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "莫比斯陆空协防AI",
        "mapRelPath": "EliteEpoch/ee_wol_moebius_factor.SC2Map",
        "vanillaFile": "ttychus03.SC2Map", "difficultyStars": 4, "baseReward": 420,
        "summary": "暴君星数据核心突袭（尤摩扬重制）：多组可控伸缩桥打通前线，与莫比斯残部 AI 协防并抢在凯瑞甘前爆破三座核心。",
    },
    {
        "id": "wol_supernova", "name": "超新星", "enName": "Supernova",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "timed", "mapStyleLabel": "限时突袭", "mapEdition": "umojan",
        "umojanHighlights": "烈焰火墙推进中拆毁死神舰队 · 尤摩扬机动空地攻坚",
        "terranSwapped": False, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_wol_supernova.SC2Map",
        "vanillaFile": "ttychus04.SC2Map", "difficultyStars": 4, "baseReward": 430,
        "summary": "泰拉多尔九号行星超新星（尤摩扬重制）：在周期逼近的恒星火墙前反复起降迁基地，击溃死神舰队夺取神器。",
    },
    {
        "id": "wol_a_sinister_turn", "name": "恶兆", "enName": "A Sinister Turn",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "尤摩扬基地攻坚 · 解放圣堂/机械/星门三路星灵AI迎战混合体Boss",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "可解放三路星灵AI",
        "mapRelPath": "EliteEpoch/ee_wol_a_sinister_turn.SC2Map",
        "vanillaFile": "tzeratul02.SC2Map", "difficultyStars": 4, "baseReward": 410,
        "summary": "萨古拉斯预言神庙（尤摩扬重制）：尤摩扬基地迎战混合体霸主，打破圣堂、机械与星门囚牢即可唤醒三路星灵 AI 参战。",
    },
    {
        "id": "wol_echoes_of_the_future", "name": "未来回响", "enName": "Echoes of the Future",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 2,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "夺取主宰触须 · 尤摩扬基地配合星灵守护者抗衡利维坦虫潮",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "星灵守护者AI",
        "mapRelPath": "EliteEpoch/ee_wol_echoes_of_the_future.SC2Map",
        "vanillaFile": "tzeratul03.SC2Map", "difficultyStars": 4, "baseReward": 420,
        "summary": "艾尔主宰遗骸（尤摩扬重制）：配合星灵守护者 AI 抢通艾尔折跃网络并击退利维坦虫潮，读取主宰最后记忆。",
    },

    # ===== Tier 3 高危先锋 / 终极决战 Boss (11 关) =====
    {
        "id": "wol_media_blitz", "name": "媒体轰炸", "enName": "Media Blitz",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "霍纳独立AI基地 · 拆毁幽灵核弹学院/舰队港反制敌方大招",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "霍纳独立AI基地",
        "mapRelPath": "EliteEpoch/ee_wol_media_blitz.SC2Map",
        "vanillaFile": "thorner04.SC2Map", "difficultyStars": 4, "baseReward": 470,
        "summary": "克哈帝国首都突袭战（尤摩扬重制）：霍纳 AI 基地辅助推进，摧毁地图上 16 座幽灵核弹学院与帝国舰队港即可彻底反制敌军核弹与舰队打击。",
    },
    {
        "id": "wol_gates_of_hell", "name": "地狱之门", "enName": "Gates of Hell",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "沃菲尔德/莫比斯/渡鸦/祖鲁四路独立AI友军 · 扎加拉Boss + 无限坑道虫",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "沃菲尔德与四路帝国AI",
        "mapRelPath": "EliteEpoch/ee_wol_gates_of_hell.SC2Map",
        "vanillaFile": "tvalerian01.SC2Map", "difficultyStars": 5, "baseReward": 520,
        "summary": "查尔登陆决战（尤摩扬重制）：配合沃菲尔德、莫比斯、渡鸦与祖鲁四路 AI 盟友全线反攻，直面扎加拉 Boss 与无限坑道虫潮。",
    },
    {
        "id": "hots_hand_of_darkness", "name": "幕后真凶", "enName": "Hand of Darkness",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": False, "allyDesc": "孤军独立作战",
        "mapRelPath": "EliteEpoch/ee_hots_hand_of_darkness.SC2Map",
        "vanillaFile": "zhybrid02.SC2Map", "difficultyStars": 4, "baseReward": 480,
        "summary": "【泰伦远征换装】秘密混合体实验室毁灭战：泰伦远征指挥官带队直面强化混合体。",
    },
    {
        "id": "hots_the_reckoning", "name": "最终审判", "enName": "The Reckoning",
        "campaign": "虫群之心", "campaignCode": "HotS", "race": "zerg", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": True, "allyDesc": "休伯利安号与游骑兵",
        "mapRelPath": "EliteEpoch/ee_hots_the_reckoning.SC2Map",
        "vanillaFile": "zkorhal03.SC2Map", "difficultyStars": 5, "baseReward": 560,
        "summary": "【泰伦远征换装】奥古斯特格勒皇宫决战：配合休伯利安号全面攻破蒙斯克末日防线。",
    },
    {
        "id": "lotv_brothers_in_arms", "name": "战火兄弟", "enName": "Brothers in Arms",
        "campaign": "虚空之遗", "campaignCode": "LotV", "race": "protoss", "tier": 3,
        "mapStyle": "escort", "mapStyleLabel": "护送推进", "mapEdition": "vanilla",
        "terranSwapped": True, "hasAlly": True, "allyDesc": "雷诺与瓦伦里安联军",
        "mapRelPath": "EliteEpoch/ee_lotv_brothers_in_arms.SC2Map",
        "vanillaFile": "pkorhal02.SC2Map", "difficultyStars": 5, "baseReward": 540,
        "summary": "【泰伦远征换装】克哈星区联军总攻：协助雷诺和瓦伦里安夺回萨尔纳加基石。",
    },
    {
        "id": "wol_piercing_the_shroud", "name": "揭露黑幕", "enName": "Piercing the Shroud",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "RPG重制为完整基地推进关 · 毁灭光束混合体Boss + 双路星灵AI",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "卡莱与奈拉齐姆双路AI",
        "mapRelPath": "EliteEpoch/ee_wol_piercing_the_shroud.SC2Map",
        "vanillaFile": "thorner05s.SC2Map", "difficultyStars": 4, "baseReward": 490,
        "summary": "卡斯蒂纳实验室秘密关卡（尤摩扬重制）：从纯 RPG 重制为完整基地大决战，携卡莱与奈拉齐姆 AI 攻破混合体反应堆与暴君 Boss。",
    },
    {
        "id": "wol_maw_of_the_void", "name": "虚空巨口", "enName": "Maw of the Void",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "撕裂场攻坚 · 4座囚牢释放 + 星灵母舰虫洞Boss + 双路AI盟友",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国与奈拉齐姆双路AI",
        "mapRelPath": "EliteEpoch/ee_wol_maw_of_the_void.SC2Map",
        "vanillaFile": "ttychus05.SC2Map", "difficultyStars": 5, "baseReward": 530,
        "summary": "撕裂场虚空航道（尤摩扬重制）：在时空撕裂场护盾侵蚀中解救四座囚牢，携手帝国与奈拉齐姆 AI 击落虚空母舰 Boss。",
    },
    {
        "id": "wol_belly_of_the_beast", "name": "野兽之腹", "enName": "Belly of the Beast",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "RPG重制为查尔地底完整基地关 · 帝国三路AI前压清剿虫巢",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国三路前压AI",
        "mapRelPath": "EliteEpoch/ee_wol_belly_of_the_beast.SC2Map",
        "vanillaFile": "tvalerian02a.SC2Map", "difficultyStars": 4, "baseReward": 500,
        "summary": "查尔地下熔岩洞窟（尤摩扬重制）：原版小队 RPG 重制为完整地下基地总攻，配合帝国三路 AI 前压销毁虫族孵化洞窟。",
    },
    {
        "id": "wol_shatter_the_sky", "name": "天崩地坼", "enName": "Shatter the Sky",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "assault", "mapStyleLabel": "强攻突破", "mapEdition": "umojan",
        "umojanHighlights": "查尔轨道平台97矿扩容 · 4座冷却塔爆破 + 利维坦Boss + 帝国舰队AI",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国空军舰队AI",
        "mapRelPath": "EliteEpoch/ee_wol_shatter_the_sky.SC2Map",
        "vanillaFile": "tvalerian02b.SC2Map", "difficultyStars": 5, "baseReward": 520,
        "summary": "查尔轨道星站平台（尤摩扬重制）：97 矿超大图空战平台，配合帝国舰队 AI 逐座爆破冷却塔并斩杀巡航利维坦 Boss。",
    },
    {
        "id": "wol_all_in", "name": "背水一战", "enName": "All In",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "查尔终极守城决战 · 三路AI盟友协防神器新星 + 凯瑞甘与利维坦总攻",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "帝国前线/莫比斯/舰队三路AI",
        "mapRelPath": "EliteEpoch/ee_wol_all_in.SC2Map",
        "vanillaFile": "tvalerian03.SC2Map", "difficultyStars": 5, "baseReward": 560,
        "summary": "查尔终极决战（尤摩扬重制）：联动帝国前线、莫比斯军团与帝国舰队三路 AI 盟友，死守萨尔纳加神器直至 100% 充能。",
    },
    {
        "id": "wol_in_utter_darkness", "name": "究极黑暗", "enName": "In Utter Darkness",
        "campaign": "自由之翼", "campaignCode": "WoL", "race": "terran", "tier": 3,
        "mapStyle": "defense", "mapStyleLabel": "阵地守防", "mapEdition": "umojan",
        "umojanHighlights": "尤摩扬+星灵四路英雄AI末日档案馆大决战 · 伸缩桥防线死守",
        "terranSwapped": False, "hasAlly": True, "allyDesc": "阿塔尼斯/凯拉克斯/沃拉尊四路AI",
        "mapRelPath": "EliteEpoch/ee_wol_in_utter_darkness.SC2Map",
        "vanillaFile": "tzeratul04.SC2Map", "difficultyStars": 5, "baseReward": 550,
        "summary": "末日档案馆终焉之战（尤摩扬重制）：尤摩扬基地协同阿塔尼斯、凯拉克斯、沃拉尊与援军四路星灵 AI 死守黑暗海啸。",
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
            {"star": "★1", "name": "激光瞄准系统", "desc": "射程 +1.0、视野 +2、移动速度 +10%"},
            {"star": "★★2", "name": "穿甲爆裂弹幕", "desc": "每次击杀触发 1.8 码 20 点穿甲溅射并回复 12 点生命"},
            {"star": "★★★3", "name": "帝王之荣耀", "desc": "常驻获 60 护盾与 +20% 攻速，击杀叠狂暴；血≤30% 激活 +80 应急盾并回 60 血"},
        ],
        "perks": [
            {"id": "t_marine_stim", "bit": 0, "maskGroup": "A", "name": "过载强化剂", "cost": 150, "tags": ["frenzy", "drop"], "desc": "常驻 +20% 攻速、+15% 移速，每次击杀回复 12 点生命。"},
            {"id": "t_marine_gauss", "bit": 1, "maskGroup": "A", "name": "高斯穿甲弹", "cost": 180, "tags": ["blast"], "desc": "射程 +1.5、伤害 +18%，击杀触发 12 点范围穿甲溅射。"},
            {"id": "t_marine_shield", "bit": 2, "maskGroup": "A", "name": "防暴能量盾", "cost": 170, "tags": ["shield"], "desc": "配备 40 点可回复护盾与 +1 护盾护甲，显著提升正面换血能力。"},
        ],
    },
    {
        "id": "t_marauder", "race": "terran", "unlockBit": 1, "unlockCost": 210, "defaultUnlocked": False,
        "name": "壁垒卫士", "subtitle": "克哈皇家精锐劫掠者 · 蒙斯克模型",
        "inGameCost": "225矿 / 75气 / 3人口", "role": "重甲克星 / 阵地前排",
        "baseStats": "280血 · 2甲 · 重装破甲",
        "rankSkills": [
            {"star": "★1", "name": "失能震荡弹", "desc": "射程 +1.0，击杀在目标点引发 2.2 码 24 点震荡冲击波"},
            {"star": "★★2", "name": "壁垒能量屏障", "desc": "生命 ≤ 60% 时自动激活 140 点重型防御屏障（16秒冷却）"},
            {"star": "★★★3", "name": "烧蚀重甲过载", "desc": "攻击速度 +30%、武器与溅射伤害 +25%，并每秒自修 +4 生命"},
        ],
        "perks": [
            {"id": "t_marauder_concuss", "bit": 3, "maskGroup": "A", "name": "聚能震荡弹", "cost": 190, "tags": ["blast"], "desc": "攻速 +15%、伤害 +12%，击杀触发 18 点范围震荡爆破。"},
            {"id": "t_marauder_nano", "bit": 4, "maskGroup": "A", "name": "纳米自修装甲", "cost": 200, "tags": ["shield"], "desc": "最大生命 +40、护甲 +1，每秒自动修复 4 点生命。"},
            {"id": "t_marauder_siege", "bit": 5, "maskGroup": "A", "name": "反装甲重炮", "cost": 220, "tags": ["blast"], "desc": "射程 +1.2、武器伤害 +25%，专克敌方重甲与工事。"},
        ],
    },
    {
        "id": "t_medic", "race": "terran", "unlockBit": 2, "unlockCost": 220, "defaultUnlocked": False,
        "name": "塞塔皇家急救队", "subtitle": "克哈精锐支援医疗兵 · 皇家卫队模型",
        "inGameCost": "140矿 / 90气 / 2人口", "role": "光环续航 / 急救护盾",
        "baseStats": "165血 · 40盾 · 2甲",
        "rankSkills": [
            {"star": "★1", "name": "卡度休斯反应堆", "desc": "移动速度 +15%、能量回复 +3/秒"},
            {"star": "★★2", "name": "XM-77 曙光矩阵光环", "desc": "持续赋予 6.5 码内我方与友军 +1 护甲与 +4 生命回复/秒"},
            {"star": "★★★3", "name": "战场纳米复苏脉冲", "desc": "每 6 秒为 8 码内我方与友军群体回复 35 点生命与 35 点护盾"},
        ],
        "perks": [
            {"id": "t_medic_aura", "bit": 6, "maskGroup": "A", "name": "纳米强化光环", "cost": 200, "tags": ["shield", "ally"], "desc": "持续为 6.5 码内友军微幅回血并赋予 +12% 攻速与每秒 3 点生命回复光环。"},
            {"id": "t_medic_shield", "bit": 7, "maskGroup": "A", "name": "急救护盾注射", "cost": 220, "tags": ["shield"], "desc": "自动为血量低于 45% 的友军注入 35 点急救护盾（9秒冷却）。"},
            {"id": "t_medic_energy", "bit": 8, "maskGroup": "A", "name": "高能核心", "cost": 170, "tags": ["ace", "shield"], "desc": "能量回复大幅加速，并额外提供 +35 最大生命。"},
        ],
    },
    {
        "id": "t_firebat", "race": "terran", "unlockBit": 3, "unlockCost": 210, "defaultUnlocked": False,
        "name": "普罗米修斯连队", "subtitle": "克哈皇家精锐火蝠 · 皇家卫队模型",
        "inGameCost": "160矿 / 60气 / 2人口", "role": "近战清场 / 抗线铁壁",
        "baseStats": "260血 · 3甲 · 2.5移速",
        "rankSkills": [
            {"star": "★1", "name": "焚烧臂铠", "desc": "喷火射程 +0.8、最大生命 +60，且每 2 秒灼烧 2.8 码敌军 12 伤"},
            {"star": "★★2", "name": "闪焰爆裂", "desc": "每次击杀触发 2.4 码 30 点烈焰爆炸并回复 25 点生命"},
            {"star": "★★★3", "name": "铁人装甲紧急过载", "desc": "生命 ≤ 30% 回 180 血 + 140 盾并引爆 3.2 码 45 点烈焰冲击（25秒冷却）"},
        ],
        "perks": [
            {"id": "t_firebat_napalm", "bit": 9, "maskGroup": "A", "name": "白磷烈焰燃料", "cost": 180, "tags": ["blast"], "desc": "喷火射程 +0.8、远程与溅射伤害 +22%，大幅扩大清场覆盖。"},
            {"id": "t_firebat_juggernaut", "bit": 10, "maskGroup": "A", "name": "主宰重型隔热甲", "cost": 200, "tags": ["shield"], "desc": "最大生命 +60、护甲 +1，每秒自动回复 3 点生命。"},
            {"id": "t_firebat_inferno", "bit": 11, "maskGroup": "A", "name": "地狱狂热助推", "cost": 190, "tags": ["frenzy"], "desc": "攻速 +25%、移速 +18%，每次击杀回复 20 生命并叠加狂暴。"},
        ],
    },
    {
        "id": "t_tank", "race": "terran", "unlockBit": 4, "unlockCost": 330, "defaultUnlocked": False,
        "name": "冲击分队", "subtitle": "克哈皇家精锐攻城坦克 · 蒙斯克模型",
        "inGameCost": "350矿 / 200气 / 5人口", "role": "远程重炮 / 阵地主宰",
        "baseStats": "360血 · 2甲 · 攻城重炮",
        "rankSkills": [
            {"star": "★1", "name": "液压火炮稳定器", "desc": "射程 +1.5，攻城部署与攻速加快 35%"},
            {"star": "★★2", "name": "凝固汽油弹幕", "desc": "击杀在目标点引爆 2.8 码 38 点大范围燃烧溅射"},
            {"star": "★★★3", "name": "轨道轰炸校准", "desc": "每 11 秒自动锁定 15 码内敌群召唤 3.5 码 85 点高爆打击"},
        ],
        "perks": [
            {"id": "t_tank_mobility", "bit": 12, "maskGroup": "A", "name": "推进器履带", "cost": 220, "tags": ["blast", "frenzy"], "desc": "移速 +25%、攻速 +15%，并加快架起/收起部署速度。"},
            {"id": "t_tank_barrel", "bit": 13, "maskGroup": "A", "name": "皇家重型炮管", "cost": 250, "tags": ["blast"], "desc": "射程 +2、伤害 +22%，火力覆盖纵深战场。"},
            {"id": "t_tank_reactive", "bit": 14, "maskGroup": "A", "name": "反应装甲护盾", "cost": 230, "tags": ["shield"], "desc": "获得 75 点重型护盾、+1 生命/护盾护甲与每秒 3 点自动维修。"},
        ],
    },
    {
        "id": "t_goliath", "race": "terran", "unlockBit": 5, "unlockCost": 280, "defaultUnlocked": False,
        "name": "布瓦克连队", "subtitle": "克哈皇家精锐歌利亚 · 皇家卫队模型",
        "inGameCost": "275矿 / 125气 / 4人口", "role": "空地压制 / 狂暴弹幕",
        "baseStats": "320血 · 2甲 · 2.95移速",
        "rankSkills": [
            {"star": "★1", "name": "阿瑞斯瞄准系统", "desc": "全武器射程 +2.0、攻击速度 +15%"},
            {"star": "★★2", "name": "智能火力自修装甲", "desc": "生命低于 60% 时每秒自修 4% 最大生命并额外获 +1 护甲"},
            {"star": "★★★3", "name": "锁定飞弹齐射", "desc": "每次击杀触发 2.5 码 35 点飞弹爆破并自动叠加狂暴"},
        ],
        "perks": [
            {"id": "t_goliath_fire", "bit": 15, "maskGroup": "A", "name": "双联装火控", "cost": 210, "tags": ["blast"], "desc": "攻速 +20%、射程 +1.5，空地火力双重压制。"},
            {"id": "t_goliath_heavy", "bit": 16, "maskGroup": "A", "name": "重型步战装甲", "cost": 200, "tags": ["shield"], "desc": "最大生命 +50、护甲 +1、移速 +12%。"},
            {"id": "t_goliath_frenzy", "bit": 17, "maskGroup": "A", "name": "击杀超载弹幕", "cost": 230, "tags": ["frenzy"], "desc": "每次击杀叠加 4 秒狂暴（最多 3 层：每层 +15% 攻速、+10% 伤害）。"},
        ],
    },
    {
        "id": "t_viking", "race": "terran", "unlockBit": 6, "unlockCost": 280, "defaultUnlocked": False,
        "name": "天空之怒", "subtitle": "克哈皇家精锐维京战机 · 蒙斯克模型",
        "inGameCost": "275矿 / 150气 / 4人口", "role": "制空王牌 / 游击突袭",
        "baseStats": "310血 · 2甲 · 变形制空",
        "rankSkills": [
            {"star": "★1", "name": "亚萨涡轮与矢量雷达", "desc": "射程 +1.5、移动速度 +22%"},
            {"star": "★★2", "name": "激波巴利俄斯飞弹", "desc": "击杀引发 2.6 码 35 点导弹爆破并回复 25 点机体生命"},
            {"star": "★★★3", "name": "不死鸟重生协议", "desc": "生命 ≤ 30% 时瞬间修复 180 生命并获 140 护盾（26秒冷却）"},
        ],
        "perks": [
            {"id": "t_viking_radar", "bit": 18, "maskGroup": "A", "name": "王牌空优雷达", "cost": 210, "tags": ["blast"], "desc": "射程 +2、移速 +20%、伤害 +18%。"},
            {"id": "t_viking_anvil", "bit": 19, "maskGroup": "A", "name": "铁砧着陆装甲", "cost": 190, "tags": ["shield"], "desc": "最大生命 +45、护甲 +1，每秒自动修复 3 点生命。"},
            {"id": "t_viking_salvo", "bit": 20, "maskGroup": "A", "name": "导弹齐射模组", "cost": 220, "tags": ["drop", "frenzy"], "desc": "攻速 +22%，每次击杀修复 22 点机体耐久。"},
        ],
    },
    {
        "id": "t_banshee", "race": "terran", "unlockBit": 7, "unlockCost": 310, "defaultUnlocked": False,
        "name": "夜狼中队", "subtitle": "克哈皇家精锐隐形女妖 · 皇家卫队模型",
        "inGameCost": "300矿 / 175气 / 4人口", "role": "隐形刺杀 / 对地扫荡",
        "baseStats": "300血 · 2甲 · 隐形突袭",
        "rankSkills": [
            {"star": "★1", "name": "幽灵隐形电容", "desc": "移动速度 +20%、能量回复 +4/秒"},
            {"star": "★★2", "name": "冲击波导弹模式", "desc": "射程 +1.5，击杀引发 2.6 码 38 点范围震荡爆破"},
            {"star": "★★★3", "name": "迷宫式超级隐形与重载弹仓", "desc": "生命 ≤ 45% 开启 120 护盾与 +30% 移速（20秒冷却），击杀回 35 血"},
        ],
        "perks": [
            {"id": "t_banshee_cloak", "bit": 21, "maskGroup": "A", "name": "幽灵隐形电容", "cost": 210, "tags": ["ace"], "desc": "最大生命 +35，能量回复 +4/秒，大幅延长隐身作战时间。"},
            {"id": "t_banshee_shockwave", "bit": 22, "maskGroup": "A", "name": "冲击波火箭巢", "cost": 240, "tags": ["blast"], "desc": "射程 +1.5、对地伤害 +22%，击杀触发 22 点范围溅射。"},
            {"id": "t_banshee_thruster", "bit": 23, "maskGroup": "A", "name": "矢量推进涡轮", "cost": 210, "tags": ["ace", "frenzy"], "desc": "移速 +25%、攻速 +20%，高速游击无伤点杀关键目标。"},
        ],
    },
    {
        "id": "t_bc", "race": "terran", "unlockBit": 8, "unlockCost": 420, "defaultUnlocked": False,
        "name": "奥古斯特格勒的骄傲", "subtitle": "克哈皇家精锐战列巡洋舰 · 蒙斯克模型",
        "inGameCost": "650矿 / 450气 / 8人口", "role": "终极旗舰 / 空天压制",
        "baseStats": "1100血 · 4甲 · 旗舰统帅",
        "rankSkills": [
            {"star": "★1", "name": "战场辅助瞄准光环", "desc": "8.5 码内所有我方与友军获得 +15% 攻速、+15% 伤害与 +1 射程"},
            {"star": "★★2", "name": "飓风战术导弹舱", "desc": "每 8 秒自动对 12 码内敌群齐射 3.2 码 70 点范围导弹"},
            {"star": "★★★3", "name": "皇家防御矩阵", "desc": "射程 +2、伤害 +25%，生命 ≤ 55% 自动开启 320 点重型护盾矩阵"},
        ],
        "perks": [
            {"id": "t_bc_yamato", "bit": 24, "maskGroup": "A", "name": "超载大和反应堆", "cost": 260, "tags": ["blast", "ace"], "desc": "能量回复 +5/秒、射程 +1.5、伤害 +20%。"},
            {"id": "t_bc_aegis", "bit": 25, "maskGroup": "A", "name": "帝国宙斯盾矩阵", "cost": 280, "tags": ["shield"], "desc": "获得 180 点战舰护盾、+1 生命/护盾护甲与每秒 8 点护盾充能。"},
            {"id": "t_bc_flagship", "bit": 26, "maskGroup": "A", "name": "旗舰全频齐射", "cost": 270, "tags": ["frenzy", "ace"], "desc": "攻速 +22%、移速 +20%，每次击杀修复 45 生命与 45 护盾。"},
        ],
    },
    {
        "id": "t_blackops_medic", "race": "terran", "unlockBit": 9, "unlockCost": 220, "defaultUnlocked": False,
        "name": "黑衣行动战斗医疗兵", "subtitle": "诺娃特种全能战斗医疗兵 · 定制模型",
        "inGameCost": "165矿 / 100气 / 2人口", "role": "战地医疗 / 武装自卫",
        "baseStats": "195血 · 60盾 · 2甲 · 配备自卫步枪",
        "activeSkill": {"name": "战术纳米兴奋剂 (T)", "cooldown": "18s", "desc": "为自身与 8 码内最多 6 名友军注入兴奋剂 (+35% 攻速/+25% 移速/+5 回血 8s) 并治疗 45 生命。"},
        "rankSkills": [
            {"star": "★1", "name": "潜行医疗核心", "desc": "射程 +1.0、移速 +15%、能量回复 +3/秒"},
            {"star": "★★2", "name": "战术协同光环", "desc": "周围 7 码内我方与友军获得 +12% 攻速与 +10% 伤害光环"},
            {"star": "★★★3", "name": "战地纳米复苏", "desc": "每 5 秒为 8 码内全体友军回复 35 点生命与 35 点护盾"},
        ],
        "perks": [
            {"id": "t_blackops_stim", "bit": 11, "maskGroup": "B", "name": "黑衣战术兴奋剂", "cost": 180, "tags": ["frenzy"], "desc": "攻速 +22%、移速 +15%、步枪伤害 +25%，每次击杀回复 15 生命。"},
            {"id": "t_blackops_aegis", "bit": 12, "maskGroup": "B", "name": "特战护盾矩阵", "cost": 190, "tags": ["shield"], "desc": "额外获得 70 点可充能护盾、+1 盾甲与每秒 +3.5 护盾充能。"},
            {"id": "t_blackops_aura", "bit": 13, "maskGroup": "B", "name": "战地急救共鸣", "cost": 200, "tags": ["ally", "shield"], "desc": "同步开启皇家纳米急救光环，每 2 秒自动治疗周边受伤友军。"},
        ],
    },
    {
        "id": "t_umojan_gorka", "race": "terran", "unlockBit": 10, "unlockCost": 260, "defaultUnlocked": False,
        "name": "尤摩扬突袭机甲", "subtitle": "尤摩扬护国军高机动护盾战甲 · 定制模型",
        "inGameCost": "240矿 / 110气 / 3人口", "role": "机动突击 / 护盾反甲",
        "baseStats": "290血 · 110盾 · 2甲 · 3.1移速",
        "activeSkill": {"name": "EMP 破盾脉冲炮 (R)", "cooldown": "18s", "desc": "轰击 3.6 码敌群造成 75 点技能伤害、削减护盾并降低 28% 攻速与移速持续 5 秒。"},
        "rankSkills": [
            {"star": "★1", "name": "尤摩扬推进器", "desc": "射程 +1.0、移动速度 +12%"},
            {"star": "★★2", "name": "磁轨破甲溅射", "desc": "每次击杀触发 2.4 码 30 点高爆溅射"},
            {"star": "★★★3", "name": "相位过载屏障", "desc": "生命 ≤ 50% 自动开启 140 点护盾，且每 12 秒自动发射 55 点能量炮"},
        ],
        "perks": [
            {"id": "t_gorka_overdrive", "bit": 14, "maskGroup": "B", "name": "尤摩扬超频核心", "cost": 190, "tags": ["frenzy", "drop"], "desc": "攻击速度 +20%、移动速度 +15%，持续游击拉扯防线。"},
            {"id": "t_gorka_shield", "bit": 15, "maskGroup": "B", "name": "重型偏导护盾", "cost": 210, "tags": ["shield"], "desc": "额外获得 90 点能量护盾、+2 盾甲与每秒 +5 护盾充能。"},
            {"id": "t_gorka_railgun", "bit": 16, "maskGroup": "B", "name": "高频磁轨校准", "cost": 220, "tags": ["blast"], "desc": "射程 +1.5、伤害 +22%，击杀额外引发 2.2 码 24 点爆破溅射。"},
        ],
    },
    {
        "id": "t_gehenna_bc", "race": "terran", "unlockBit": 11, "unlockCost": 460, "defaultUnlocked": False,
        "name": "盖赫纳巨型战列巡航舰", "subtitle": "超重型泰伦帝国轨道移动堡垒 · 定制模型",
        "inGameCost": "800矿 / 550气 / 10人口", "role": "巨型旗舰 / 全域毁灭",
        "baseStats": "1450血 · 300盾 · 4甲 · 10人口",
        "activeSkill": {"name": "宙斯盾防护矩阵 (R)", "cooldown": "22s", "desc": "激活 +300 护盾与 +3 护甲矩阵持续 7 秒，同时向 9 码周边战舰辐射舰队护盾光环。"},
        "rankSkills": [
            {"star": "★1", "name": "盖赫纳超级统御", "desc": "9 码内所有我方与友军获得 +18% 攻速、+18% 伤害与 +1 护甲"},
            {"star": "★★2", "name": "盖赫纳齐射阵列", "desc": "每 7 秒自动对 13 码内敌群倾泻 3.5 码 85 点高爆轨道齐射"},
            {"star": "★★★3", "name": "350点量子堡垒护盾", "desc": "射程 +2、伤害 +25%，生命 ≤ 55% 自动开启 350 点量子重甲护盾"},
        ],
        "perks": [
            {"id": "t_gehenna_hull", "bit": 17, "maskGroup": "B", "name": "泰坦级强化船壳", "cost": 270, "tags": ["shield"], "desc": "最大生命 +400、生命护甲 +2、每秒自动修复 +8 点生命。"},
            {"id": "t_gehenna_plasma", "bit": 18, "maskGroup": "B", "name": "过载等离子炮组", "cost": 280, "tags": ["blast", "frenzy"], "desc": "攻速 +20%、伤害 +20%，击杀引爆 2.8 码 35 点离子溅射并回 40 盾。"},
            {"id": "t_gehenna_aegis", "bit": 19, "maskGroup": "B", "name": "量子偏导力场", "cost": 280, "tags": ["shield", "ace"], "desc": "额外获得 250 点护盾、+2 护盾护甲与每秒 +8 护盾充能。"},
        ],
    },
    {
        "id": "t_royal_warhound", "race": "terran", "unlockBit": 12, "unlockCost": 310, "defaultUnlocked": False,
        "name": "克哈皇家战犬机甲", "subtitle": "克哈皇家重型反装甲突击机甲 · 定制模型",
        "inGameCost": "300矿 / 150气 / 4人口", "role": "重装反甲 / 防空破阵",
        "baseStats": "380血 · 60盾 · 3甲 · 索尔重炮+标枪导弹",
        "activeSkill": {"name": "干扰飞弹齐射 (R)", "cooldown": "16s", "desc": "对 3.2 码敌群倾泻电磁干扰弹幕造成 110 点伤害（对机械追加破甲齐射）并削减 25% 火力。"},
        "rankSkills": [
            {"star": "★1", "name": "喷气突击与双联火控", "desc": "射程 +1.2、攻击速度 +15%、移动速度 +12%"},
            {"star": "★★2", "name": "恐惧震慑电磁弹", "desc": "每次击杀触发 2.6 码 35 点电磁爆破并回复 25 点生命"},
            {"star": "★★★3", "name": "核爆过载协议", "desc": "残血开 160 盾、每 10 秒 70 磁轨齐射；阵亡引爆 4.0 码 140 战术核爆！"},
        ],
        "perks": [
            {"id": "t_warhound_cannon", "bit": 20, "maskGroup": "B", "name": "重型双联磁轨炮", "cost": 230, "tags": ["blast", "ace"], "desc": "射程 +1.2、攻速 +18%、伤害 +20%。"},
            {"id": "t_warhound_plating", "bit": 21, "maskGroup": "B", "name": "克哈复合重装甲", "cost": 220, "tags": ["shield"], "desc": "最大生命 +110、护甲 +2、每秒自动修复 +4 点生命。"},
            {"id": "t_warhound_haywire", "bit": 22, "maskGroup": "B", "name": "干戈高频干扰弹", "cost": 220, "tags": ["frenzy", "blast"], "desc": "移动速度 +15%、技能伤 +20%，每次击杀触发 2.4 码 24 点电磁溅射。"},
        ],
    },
]

# 6 个全精锐通用战法天赋（1 层起即可抽到，确保天赋池始终丰富）
DOCTRINE_PERKS: list[dict[str, Any]] = [
    {"id": "doc_overcharge", "bit": 0, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 嗜血超载", "cost": 180, "tags": ["frenzy"], "desc": "所有皇家精锐击杀敌军时自动叠加狂暴（攻速+15%、伤害+10%，可叠3层）。"},
    {"id": "doc_battle_xp", "bit": 1, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 战场淬炼", "cost": 170, "tags": ["ace"], "desc": "全精锐共享经验获取效率额外 +40%，更快冲上 ★★★ 皇家王牌。"},
    {"id": "doc_ace_aura", "bit": 2, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 王牌统帅光环", "cost": 210, "tags": ["ace"], "desc": "场上任意 ★★★ 皇家王牌为周围 7 码内友军提供 +15% 攻速与 +10% 伤害。"},
    {"id": "doc_tactical_mend", "bit": 3, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 战地急救协议", "cost": 190, "tags": ["shield"], "desc": "精锐生命跌破 35% 时立即触发 40 点急救护盾与 30 点生命急救（20秒冷却）。"},
    {"id": "doc_rapid_recruit", "bit": 4, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 快速征召通道", "cost": 170, "tags": ["drop"], "desc": "皇家精锐征召站训练速度 +25%，且全精锐移动速度 +12%。"},
    {"id": "doc_executioner", "bit": 5, "maskGroup": "B", "unitId": "__all__", "unitName": "全皇家精锐", "name": "战法 · 重装处决弹幕", "cost": 220, "tags": ["blast", "ace"], "desc": "全精锐射程 +1、伤害 +12%；击杀高血量目标触发 20 点范围爆破。"},
    {"id": "doc_allied_command", "bit": 6, "maskGroup": "B", "unitId": "__all__", "unitName": "联军协同", "name": "战法 · 联军联合指挥", "cost": 190, "tags": ["ally"], "desc": "【有友军】全部 AI 友军攻速 +25%、伤害 +25%、护甲 +1，且急救光环/王牌光环同步惠及附近友军；【孤军】改为我方常规兵团攻速 +15%、伤害 +15%。"},
    {"id": "doc_allied_aegis", "bit": 7, "maskGroup": "B", "unitId": "__all__", "unitName": "联军协同", "name": "战法 · 友军战术护航网", "cost": 190, "tags": ["ally", "shield"], "desc": "【有友军】全部 AI 友军（含护送载具/基地）最大生命 +35%、获 40 点自动充能护盾且每秒回血 +4；【孤军】改为开局与每 90 秒在主力旁空降 2 名战地护卫陆战队。"},
    {"id": "doc_hero_lonewolf", "bit": 8, "maskGroup": "B", "unitId": "__all__", "unitName": "英雄核心", "name": "战法 · 英雄孤胆突击", "cost": 190, "tags": ["ace", "frenzy"], "desc": "远征英雄每升 1 级额外获 +4% 伤害与 +3% 攻速（满级 +40% 伤/+30% 攻速），且英雄每次击杀敌军即时奖励 +6 晶体矿。"},
    {"id": "doc_hero_banner", "bit": 9, "maskGroup": "B", "unitId": "__all__", "unitName": "英雄协同", "name": "战法 · 指挥官旗帜共鸣", "cost": 190, "tags": ["ally", "shield"], "desc": "远征英雄最大生命 +150，周边 9 码内我方精锐与友军伤害 +15% 且每 3 秒回复 10 点护盾。"},
    {"id": "doc_hero_drop", "bit": 10, "maskGroup": "B", "unitId": "__all__", "unitName": "英雄空降", "name": "战法 · 英雄前线空降信标", "cost": 200, "tags": ["drop", "blast"], "desc": "每 40 秒以远征英雄位置引导 3.5 码 60 点清场轰炸并空降 2 名陆战队员（英雄 ≥ Lv.5 时额外多空降 1 名皇家精锐）。"},
]

# 18 项常规军团强化：6 原版自由之翼军械库 + 6 休伯利安实验室 + 6 特别机制（彻底淘汰 +12% 数值水词条）
REGULAR_UPGRADES: list[dict[str, Any]] = [
    # 0..5 原版自由之翼军械库科技（游戏内直接 TechTreeUpgradeAddLevel 生效）
    {"id": "arm_stim_shield", "bit": 0, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 战斗盾牌与兴奋剂", "cost": 160, "tags": ["frenzy", "shield"], "desc": "激活自由之翼原版科技：常规陆战队开局自带防弹盾 (+10血) 与兴奋剂技能。"},
    {"id": "arm_medic_master", "bit": 1, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 稳定医疗包与老练医护", "cost": 180, "tags": ["shield"], "desc": "解锁常规医疗兵并激活原版强化：治疗能耗大幅降低且无需科技附件即可征召。"},
    {"id": "arm_marauder_concuss", "bit": 2, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 动能震荡弹与防爆甲", "cost": 190, "tags": ["blast", "shield"], "desc": "激活原版科技：常规劫掠者生命 +25 并解锁范围减速震荡弹。"},
    {"id": "arm_tank_siege", "bit": 3, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 漩涡炮弹与聚能爆破", "cost": 230, "tags": ["blast"], "desc": "解锁常规攻城坦克并激活原版科技：攻城重炮直击 +40 伤且显著降低误伤友军。"},
    {"id": "arm_goliath_ares", "bit": 4, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 阿瑞斯射程与双线锁定", "cost": 210, "tags": ["blast"], "desc": "解锁常规歌利亚并激活原版科技：对地射程 +1、对空 +3 且支持空地同时开火。"},
    {"id": "arm_bunker_fort", "bit": 5, "category": "armory", "categoryLabel": "原版军械库", "name": "军械库 · 伯劳炮台与新钢加固", "cost": 180, "tags": ["shield"], "desc": "激活自由之翼三项碉堡神技：碉堡自带自动机枪塔、+2 载员位与 +150 生命。"},

    # 6..11 原版休伯利安实验室科技
    {"id": "lab_orbital_drop", "bit": 6, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 轨道空投仓部署", "cost": 220, "tags": ["drop"], "desc": "激活原版神技：常规兵营训练的步兵直接通过空投仓高速空降到集结点！"},
    {"id": "lab_depot_drop", "bit": 7, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 轨道补给站空投", "cost": 170, "tags": ["drop"], "desc": "激活原版科技：补给站直接从轨道瞬间空降成型，无需 SCV 到场耗时建造。"},
    {"id": "lab_auto_refinery", "bit": 8, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 自动精炼厂与微过滤", "cost": 200, "tags": ["drop"], "desc": "激活原版科技：自动采气无需农民进驻，且每趟采集瓦斯量额外增加！"},
    {"id": "lab_tech_reactor", "bit": 9, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 科技反应堆合一", "cost": 240, "tags": ["ace"], "desc": "激活原版神技：科技实验室与反应堆合并为科技反应堆，可同时双线造高级兵！"},
    {"id": "lab_biosteel", "bit": 10, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 再生生物钢与灭火系统", "cost": 190, "tags": ["shield"], "desc": "激活原版科技：全部机械单位自动缓慢自修，且着火建筑自动扑灭并自修。"},
    {"id": "lab_fusion_const", "bit": 11, "category": "lab", "categoryLabel": "休伯利安实验室", "name": "实验室 · 双焊枪与协同建造", "cost": 170, "tags": ["ally"], "desc": "激活原版科技：SCV 修理速度翻倍，并允许多名 SCV 零额外耗资协同极速建楼。"},

    # 12..17 《精锐纪元》特别机制强化
    {"id": "spc_field_promote", "bit": 12, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 火线提拔皇家精锐", "cost": 260, "tags": ["ace"], "desc": "任意常规战斗单位累计击杀 5 名敌军后，原地晋升为对应兵种的皇家精锐并获 ★老兵！"},
    {"id": "spc_death_drop", "bit": 13, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 死战轨道救生空投", "cost": 210, "tags": ["drop", "frenzy"], "desc": "常规单位每累计阵亡 6 人，自动在阵亡点空降 2 名陆战队员并造成 35 点震荡清场。"},
    {"id": "spc_medic_nanoshield", "bit": 14, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 战地过量护盾凝胶", "cost": 190, "tags": ["shield"], "desc": "常规医疗兵/医疗艇每秒为周边满血线友军额外注入 30 点临时纳米护盾。"},
    {"id": "spc_bunker_rally", "bit": 15, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 堡垒高地快速集结", "cost": 200, "tags": ["drop", "shield"], "desc": "每建成一座碉堡或防空导弹塔，立刻免费空降 2 名陆战队员并治疗周边友军 30% 生命。"},
    {"id": "spc_scv_combat", "bit": 16, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 武装工程工兵协议", "cost": 170, "tags": ["shield", "ally"], "desc": "所有 SCV 生命 +45、护甲 +1、焊枪攻速 +50%，并每秒自动微修周边 5 码机械友军。"},
    {"id": "spc_salvage_protocol", "bit": 17, "category": "special", "categoryLabel": "特别机制", "name": "特别 · 战场残骸拆解回收", "cost": 190, "tags": ["frenzy"], "desc": "常规单位每击毁 1 个敌方机械单位或建筑，立即回收 +15 晶体矿与 +8 高能瓦斯。"},
    # 18..19 联军协同科技
    {"id": "spc_ally_armory", "bit": 18, "category": "coalition", "categoryLabel": "联军协同", "name": "联军 · 跨军种军械共享", "cost": 180, "tags": ["ally"], "desc": "【有友军】实时同步我方最高武器攻防等级给全部 AI 友军（基础 +10% 伤/+1 护甲/+15% 移速，随攻防升级至高 +40% 伤），友军阵亡每次为我方回收 +15 矿；【孤军】改为我方常规兵团移速 +12%。"},
    {"id": "spc_ally_vanguard", "bit": 19, "category": "coalition", "categoryLabel": "联军协同", "name": "联军 · 友军精锐空投支援", "cost": 210, "tags": ["ally", "drop"], "desc": "每 70 秒在最前线 AI 友军（孤军关改为我方主力）身旁空投 1 名战狼卫队与 1 名劫掠者，并为周边友军施加 30 点范围急救护盾。"},
    # 20..25 非精英常规兵种特色取舍改造天赋
    {"id": "mod_marine_pair", "bit": 20, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 陆战队员双人征兵", "cost": 190, "tags": ["drop", "frenzy"], "desc": "【取舍】常规陆战队员训练成本由 50 矿调至 75 矿，每次训练完成立即额外附赠 1 名陆战队员（一次出 2 人，折合 37.5 矿/人）。"},
    {"id": "mod_marauder_brawler", "bit": 21, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 劫掠者近战霰弹装", "cost": 180, "tags": ["frenzy"], "desc": "【取舍】常规劫掠者攻击距离 -2.0，但获得 +45% 攻击速度、+50 最大生命与 +15% 移动速度，化身贴身破甲绞肉机。"},
    {"id": "mod_firebat_nova", "bit": 22, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 火蝠焦土重燃罐", "cost": 180, "tags": ["blast"], "desc": "【取舍】常规火蝠移速 -15%，但最大生命 +80、喷火射程 +1.2、伤害 +35%，且阵亡引发 2.8 码 45 点烈焰自爆！"},
    {"id": "mod_medic_overdose", "bit": 23, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 医疗兵战地兴奋针", "cost": 170, "tags": ["frenzy", "ally"], "desc": "【取舍】常规医疗兵生命 -15，但移速 +20%、回能 +3/秒，并持续为 5.5 码内我方与友军步兵提供 +18% 攻速光环。"},
    {"id": "mod_tank_rapid", "bit": 24, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 攻城坦克速射炮塔", "cost": 200, "tags": ["blast", "frenzy"], "desc": "【取舍】常规攻城坦克单发伤害 -15%，但攻速 +40%、移速 +25%、部署速度 +50%，极速机动倾泻火力。"},
    {"id": "mod_viking_heavy", "bit": 25, "category": "unit_mod", "categoryLabel": "兵种改造", "name": "改造 · 维京/歌利亚重型导弹巢", "cost": 190, "tags": ["blast", "shield"], "desc": "【取舍】常规维京与歌利亚移速 -12%，但射程 +2.0、伤害 +30%，并配备 40 点自动充能能量护盾。"},
]

# 18 件肉鸽遗物（宝箱 / 精英胜利 / 事件 / 商店获取，局内或经济系统真实生效）
RELICS: list[dict[str, Any]] = [
    {"id": "relic_supply_cache", "bit": 0, "rarity": "common", "icon": "📦", "name": "战前战略空投箱", "tags": ["drop"], "desc": "每场战役开局立刻空投 +250 晶体矿与 +150 高能瓦斯。"},
    {"id": "relic_vanguard", "bit": 1, "rarity": "rare", "icon": "🚀", "name": "轨道先锋空降舱", "tags": ["drop"], "desc": "开局第 8 秒在基地或主力旁免费空降 2 名已解锁的随机皇家精锐。"},
    {"id": "relic_bounty", "bit": 2, "rarity": "common", "icon": "💰", "name": "战地赏金猎手徽章", "tags": ["frenzy"], "desc": "局内每累计歼敌 10 名，即时发放 +40 晶体矿与 +15 高能瓦斯。"},
    {"id": "relic_vampiric", "bit": 3, "rarity": "rare", "icon": "🩸", "name": "生物虹吸模组", "tags": ["frenzy"], "desc": "所有精锐与机械单位击杀敌军时回复 10% 最大生命并叠加击杀狂暴。"},
    {"id": "relic_phase_core", "bit": 4, "rarity": "rare", "icon": "💠", "name": "折跃护盾核心", "tags": ["shield"], "desc": "所有皇家精锐额外获得 30 点快速回复能量护盾（+3/秒）。"},
    {"id": "relic_instructor", "bit": 5, "rarity": "common", "icon": "🎖", "name": "克哈首席教官勋章", "tags": ["ace"], "desc": "所有皇家精锐获取的共享经验值永久提升 +60%。"},
    {"id": "relic_discount", "bit": 6, "rarity": "rare", "icon": "🏷", "name": "黑市贵宾通行证", "tags": ["ace"], "desc": "招募精锐、购买天赋/科技、军费刷新及商店消费全部享受 8 折优惠（-20%）。"},
    {"id": "relic_intel_net", "bit": 7, "rarity": "epic", "icon": "📡", "name": "帝国全频情报网", "tags": ["ace"], "desc": "路线每推进 1 步，全池免费刷新额外再 +1 次（合计每次 +2）。"},
    {"id": "relic_nano_net", "bit": 8, "rarity": "rare", "icon": "🩺", "name": "纳米维修云网", "tags": ["shield"], "desc": "每 2 秒为全图全部我方战斗单位回复 3 点生命与 3 点护盾。"},
    {"id": "relic_mule_drop", "bit": 9, "rarity": "common", "icon": "🤖", "name": "轨道矿螺协议", "tags": ["drop"], "desc": "每 35 秒在主基地旁自动免费空投 1 台矿螺（MULE）采矿。"},
    {"id": "relic_orbital_strike", "bit": 10, "rarity": "epic", "icon": "☄", "name": "超离子轨道支援炮", "tags": ["blast"], "desc": "每 55 秒自动锁定我方附近敌群实施轨道轰炸，造成 50 点范围伤害。"},
    {"id": "relic_ace_nova", "bit": 11, "rarity": "rare", "icon": "💥", "name": "王牌脉冲爆裂器", "tags": ["blast", "ace"], "desc": "任意 ★★★ 皇家王牌击杀敌军时在目标点引发 2.5 码 30 点范围冲击波。"},
    {"id": "relic_ace_revive", "bit": 12, "rarity": "epic", "icon": "🛡", "name": "皇家王牌备用核心", "tags": ["ace", "shield"], "desc": "所有精锐出厂至少自带 400 XP，且每关首次有 ★★/★★★ 精锐阵亡时在基地重构复活！"},
    {"id": "relic_mobilize", "bit": 13, "rarity": "common", "icon": "⚡", "name": "紧急动员令", "tags": ["drop"], "desc": "有效人口上限额外 +15，且皇家精锐征召站生产速度 +30%。"},
    {"id": "relic_forward_bunker", "bit": 14, "rarity": "common", "icon": "🏰", "name": "前线预制空降碉堡", "tags": ["drop", "shield"], "desc": "每关开局 10 秒自动在基地前线空投 1 座满编陆战队员的碉堡。"},
    {"id": "relic_martyr_hymn", "bit": 15, "rarity": "rare", "icon": "🔥", "name": "英灵战歌广播站", "tags": ["frenzy"], "desc": "我方任意战斗单位阵亡时，8 码内全部存活友军立即进入 4 秒狂暴状态。"},
    {"id": "relic_coalition_banner", "bit": 16, "rarity": "rare", "icon": "🚩", "name": "联军统帅战旗", "tags": ["ally"], "desc": "【有友军】所有 AI 友军伤害 +30%、攻速 +20%，且 AI 友军击杀敌军同样为我方皇家精锐提供共享老兵经验（每 5 杀额外奖 +20矿/+10气）；【孤军】改为每 75 秒空降 3 名帝国联军陆战队员。"},
    {"id": "relic_ally_medbay", "bit": 17, "rarity": "epic", "icon": "🏥", "name": "轨道联军急救舱", "tags": ["ally", "shield"], "desc": "【有友军】每 3 秒为全图全部 AI 友军（含护送载具/建筑）回复 8 点生命与 8 点护盾，且每 60 秒在友军旁空投 1 名皇家精锐与 1 名医疗兵；【孤军】改为每 60 秒在我方主力旁空投 1 名医疗兵与 2 名陆战队员。"},
    {"id": "relic_hero_crown", "bit": 18, "rarity": "epic", "icon": "👑", "name": "克哈元帅权杖", "tags": ["ace"], "desc": "局外远征英雄升级费用永久 7 折（-30%），且英雄进图等效等级额外 +2（额外 +100生命/+40护盾/+12%伤/+6%攻速）。"},
    {"id": "relic_hero_reactor", "bit": 19, "rarity": "rare", "icon": "⚡", "name": "英雄高能聚变核", "tags": ["frenzy", "blast"], "desc": "远征英雄移速 +18%、射程 +1.5、周期自动技冷却缩短 25%，每次击杀引爆 2.4 码 26 点能量溅射。"},
]

# 全 18 关通用双远征英雄（可随时切换终极雷诺 / 实验型混元体巨兽，共用等级与 5 阶 × 3 选 1 技能树）
HERO_CONFIG: dict[str, Any] = {
    "id": "ee_commander",
    "name": "克哈远征英雄",
    "subtitle": "全 18 关出场 · 0 人口 · 双英雄自由切换 · 阵亡基地复活",
    "baseStats": "双英雄共享 Lv.1~10 与 5 阶技能树",
    "maxLevel": 10,
    "levelCosts": [80, 100, 120, 150, 180, 210, 250, 290, 340],
    "perLevelDesc": "每级：+50 生命、+20 护盾、+0.8/秒回盾、+6% 伤害、+3% 攻速（Lv.5 / Lv.9 各额外 +1 护甲）",
    "commanderCalldowns": [
        {"id": "cmd_bombard", "hotkey": "Q", "cooldown": "38s", "name": "轨道轰炸支援", "desc": "对指定 4.2 码区域倾泻 150 点技能轰炸并破除 2 点护甲（4.5秒易伤）。"},
        {"id": "cmd_droppod", "hotkey": "W", "cooldown": "65s", "name": "轨道空投仓增援", "desc": "呼叫轨道空降舱空投 1 名权重精锐 + 1 名陆战队员（超人口时转为 22s 限时突击仓）。"},
        {"id": "cmd_overdrive", "hotkey": "E", "cooldown": "36s", "name": "全军战术超频", "desc": "周围 15 码友军获得 +35% 攻速、+20% 移速与 +25% 伤害持续 8 秒。"},
    ],
    "archetypes": [
        {
            "id": "raynor_ultimate",
            "code": 0,
            "icon": "🎖",
            "name": "终极雷诺 · 游骑兵指挥官",
            "unitType": "EE_TerranCommander",
            "role": "远程游击 / 穿透狙击",
            "baseLife": 450,
            "baseShield": 100,
            "baseArmor": 2,
            "subtitle": "终极雷诺重甲模型 · 穿透狙击(T) + 精准轨道打击(D) + 集结旗帜(F)",
            "desc": "身着终极游骑兵动力甲：具备穿透狙击与两项主动指挥技，兼顾远程压制与阵线鼓舞。",
            "activeSkills": [
                {"id": "raynor_orbital", "hotkey": "D", "cooldown": "18s", "name": "精准战术打击", "desc": "轰炸目标 3.5 码区域造成 120 点伤害并减速 35% 持续 4 秒。"},
                {"id": "raynor_rally", "hotkey": "F", "cooldown": "24s", "name": "战区集结旗帜", "desc": "10 码内友军获得 +25% 攻速、+2 护甲、+15% 伤害并回 60 血盾。"},
            ],
        },
        {
            "id": "hybrid_behemoth",
            "code": 1,
            "icon": "👾",
            "name": "实验型强化混元体巨兽",
            "unitType": "EE_HeroHybrid",
            "role": "重装近战 / 灵能震荡",
            "baseLife": 720,
            "baseShield": 280,
            "baseArmor": 3,
            "subtitle": "实验型混元体巨兽模型 · 灵能猛击(Z) + 虚空壁垒(X) + 灵能过载(C)",
            "desc": "超高血盾前排巨兽：自带护甲与自回，拥有 3 项主动灵能战技撕裂敌阵。",
            "activeSkills": [
                {"id": "hybrid_slam", "hotkey": "Z", "cooldown": "14s", "name": "灵能震荡猛击", "desc": "引爆 4.5 码 115 点灵能波减速 50%，同时回复 +120 护盾与 40 生命。"},
                {"id": "hybrid_barrier", "hotkey": "X", "cooldown": "22s", "name": "虚空能量壁垒", "desc": "获得 +250 护盾与 +4 盾甲持续 6 秒，并为周围 8 码友军加护盾。"},
                {"id": "hybrid_surge", "hotkey": "C", "cooldown": "24s", "name": "灵能裂变过载", "desc": "攻速 +45%、伤害 +30% 持续 8 秒，并立即释放高能虚空冲击。"},
            ],
        },
    ],
    "tiers": [
        {
            "tier": 1, "unlockLevel": 3, "title": "第一阶 · 作战风格",
            "skills": [
                {"id": "h_t1_snipe", "slot": 1, "icon": "🎯", "name": "穿甲狙击模组", "tags": ["blast", "ace"], "desc": "英雄射程 +2.0、伤害 +18%，每次击杀在目标点引发 2.2 码 30 点穿甲溅射。"},
                {"id": "h_t1_frenzy", "slot": 2, "icon": "🔥", "name": "肾上腺素突击", "tags": ["frenzy", "drop"], "desc": "英雄攻速 +22%、移速 +18%，每次击杀回复 25 点生命并叠加狂暴。"},
                {"id": "h_t1_aegis", "slot": 3, "icon": "🛡", "name": "皇家重型护盾", "tags": ["shield"], "desc": "英雄额外获 +120 护盾、+1 生命/护盾护甲，且每秒自修 6 点生命与 6 点护盾。"},
            ],
        },
        {
            "tier": 2, "unlockLevel": 5, "title": "第二阶 · 战场光环",
            "skills": [
                {"id": "h_t2_xp_aura", "slot": 1, "icon": "🎖", "name": "首席教官统御", "tags": ["ace"], "desc": "英雄 9 码内我方皇家精锐共享经验额外 +50%，并获 +12% 攻速与 +12% 伤害光环。"},
                {"id": "h_t2_medic_aura", "slot": 2, "icon": "🩺", "name": "纳米战地医疗网", "tags": ["shield", "ally"], "desc": "每 2 秒为英雄 8.5 码内我方与 AI 友军回复 12 点生命与 12 点护盾。"},
                {"id": "h_t2_rally_aura", "slot": 3, "icon": "🚩", "name": "联军突击战吼", "tags": ["ally", "frenzy"], "desc": "持续赋予英雄 9 码内我方常规兵团与 AI 友军 +18% 攻速、+15% 移速与 +15% 伤害。"},
            ],
        },
        {
            "tier": 3, "unlockLevel": 7, "title": "第三阶 · 战术自动技",
            "skills": [
                {"id": "h_t3_orbital", "slot": 1, "icon": "☄", "name": "轨道精准炮击", "tags": ["blast"], "desc": "每 14 秒自动锁定英雄 12 码内敌群呼叫 3.5 码 90 点高爆轰炸（每级英雄额外 +8 伤）。"},
                {"id": "h_t3_drop", "slot": 2, "icon": "🚀", "name": "卫队紧急空降", "tags": ["drop"], "desc": "每 80 秒在英雄旁空降 1 名皇家精锐与 1 名陆战队员，并使周边友军狂暴 4 秒（受全局 40s 被动空投节流）。"},
                {"id": "h_t3_phoenix", "slot": 3, "icon": "💠", "name": "不屈重甲核心", "tags": ["shield", "ace"], "desc": "英雄生命 ≤ 35% 时触发 220 护盾与 180 生命急救（25秒冷却），且阵亡复活时间减半（60s→30s）。"},
            ],
        },
        {
            "tier": 4, "unlockLevel": 9, "title": "第四阶 · 英雄终极技",
            "skills": [
                {"id": "h_t4_nova", "slot": 1, "icon": "⚡", "name": "高能离子脉冲风暴", "tags": ["blast", "frenzy"], "desc": "每 22 秒以英雄为中心引爆 8 码离子风暴，对范围内敌军造成 120 点高爆伤害并回复英雄 150 护盾。"},
                {"id": "h_t4_hyperion", "slot": 2, "icon": "🪂", "name": "帝国精锐空降连队", "tags": ["drop", "ally"], "desc": "每 105 秒在英雄旁空降 1 名自带 ★老兵 (800 XP) 的皇家精锐与 1 名陆战队员，并空投 +100矿/+50气。"},
                {"id": "h_t4_overlord", "slot": 3, "icon": "👑", "name": "元帅全域指挥网络", "tags": ["ace", "shield"], "desc": "全图我方与 AI 友军战斗单位永久获得 +12% 攻速、+12% 伤害与 +30 可充能护盾。"},
            ],
        },
        {
            "tier": 5, "unlockLevel": 10, "title": "第五阶 · 巅峰专精",
            "skills": [
                {"id": "h_t5_executioner", "slot": 1, "icon": "⚔", "name": "孤胆传奇处决者", "tags": ["ace", "blast"], "desc": "英雄自身伤害再 +35%、攻速 +25%、射程 +1.5，击杀回 12% 生命并引爆 3.2 码 55 点处决爆破。"},
                {"id": "h_t5_marshal", "slot": 2, "icon": "🌟", "name": "克哈大元帅光环", "tags": ["ally", "shield"], "desc": "英雄 11 码内全部我方与友军获 +20% 攻速、+20% 伤害、+1 护甲，每 10 秒群体回复 35 血盾。"},
                {"id": "h_t5_logistics", "slot": 3, "icon": "🤖", "name": "帝国战争机器", "tags": ["drop"], "desc": "每 30 秒自动空投 +120矿/+60气 与 1 台矿螺（MULE），且皇家精锐征召站训练速度额外 +35%。"},
            ],
        },
    ],
}

# 6 大肉鸽构筑流派羁绊（装配的天赋、常规科技、遗物与学派自带标签累加触发 2/4/6 阶质变共鸣）
SYNERGIES: list[dict[str, Any]] = [
    {
        "id": "drop", "name": "空投突击", "icon": "🚀", "color": "#38bdf8",
        "tiers": [
            {"count": 2, "bit": 0, "title": "2件 · 轨道突击群", "desc": "每 85 秒（空降师 70 秒）在主力旁空降 2 名陆战队员，并使周边友军进入 4 秒狂暴状态。"},
            {"count": 4, "bit": 1, "title": "4件 · 精准轨道空投炮", "desc": "每 95 秒（空降师 80 秒）空降 1 名随机已解锁皇家精锐，并对落点 3.5 码造成 55 点轨道震荡轰炸！"},
            {"count": 6, "bit": 12, "title": "6件 · 宗师·天降奇兵风暴", "desc": "每 105 秒（空降师 90 秒）空降 1 名 ★老兵皇家精锐 + 1 名陆战队员，同时轰炸落点 4.5 码 90 点伤害！"},
        ],
    },
    {
        "id": "frenzy", "name": "嗜血狂暴", "icon": "🔥", "color": "#fb923c",
        "tiers": [
            {"count": 2, "bit": 2, "title": "2件 · 肾上腺素超频", "desc": "全军基础攻击速度 +10%、移动速度 +8%。"},
            {"count": 4, "bit": 3, "title": "4件 · 无尽狂潮收割", "desc": "任意我方击杀立即回复 8% 最大生命并叠狂暴；每累计 8 杀触发全军 4 秒狂暴脉冲。"},
            {"count": 6, "bit": 13, "title": "6件 · 宗师·血战狂神领域", "desc": "全军攻速再 +12%、伤害 +12%；任意击杀额外回复 6% 生命并使周边 5 码友军叠加狂暴！"},
        ],
    },
    {
        "id": "shield", "name": "铁壁护盾", "icon": "🛡", "color": "#60a5fa",
        "tiers": [
            {"count": 2, "bit": 4, "title": "2件 · 幽能偏导矩阵", "desc": "全部我方战斗单位获得 +20 点可充能护盾（+2.5/秒回复）。"},
            {"count": 4, "bit": 5, "title": "4件 · 不朽铁壁脉冲", "desc": "全军每秒额外回复 4 护盾与 3 生命；精锐生命 ≤ 40% 时自动激活 80 点铁壁护盾脉冲（18秒冷却）。"},
            {"count": 6, "bit": 14, "title": "6件 · 宗师·帝国绝对壁垒", "desc": "全军额外获得 +35 护盾、+1 护盾护甲、+4.5/秒护盾回复与 +10% 全伤害！"},
        ],
    },
    {
        "id": "blast", "name": "重炮爆破", "icon": "💥", "color": "#f87171",
        "tiers": [
            {"count": 2, "bit": 6, "title": "2件 · 重型火控校准", "desc": "全部皇家精锐攻击射程 +0.8、武器伤害 +10%。"},
            {"count": 4, "bit": 7, "title": "4件 · 连锁高爆余波", "desc": "全部皇家精锐击杀敌军时在目标点引爆 2.6 码 32 点连锁高爆溅射！"},
            {"count": 6, "bit": 15, "title": "6件 · 宗师·焦土灭世炮群", "desc": "全部皇家精锐射程再 +1.0、伤害再 +14%，且每 30 秒引导 4.5 码 110 点休伯利安超级轰炸！"},
        ],
    },
    {
        "id": "ace", "name": "王牌单核", "icon": "👑", "color": "#facc15",
        "tiers": [
            {"count": 2, "bit": 8, "title": "2件 · 精锐晋升特快", "desc": "全部精锐共享经验获取 +35%，且出厂至少自带 400 XP。"},
            {"count": 4, "bit": 9, "title": "4件 · 皇家王牌统御", "desc": "场上任意 ★★精英 / ★★★王牌获得王牌超载（攻速 +14%、伤害 +14%、生命上限 +12%）。"},
            {"count": 6, "bit": 16, "title": "6件 · 宗师·皇家传奇降临", "desc": "所有精锐出厂直接为 ★老兵 (800 XP)；场上 ★★★ 王牌获传奇超载（伤害 +18%、攻速 +16%、每秒回 6 血盾）！"},
        ],
    },
    {
        "id": "ally", "name": "联军协同", "icon": "🤝", "color": "#34d399",
        "tiers": [
            {"count": 2, "bit": 10, "title": "2件 · 联合战区协议", "desc": "【有友军】AI 友军伤害 +15%、生命 +20%；【孤军】每 45 秒空投补给 +60矿/+30气。"},
            {"count": 4, "bit": 11, "title": "4件 · 跨军种联合总攻", "desc": "【有友军】AI 友军攻速 +20%、护甲 +1 且每 40 秒空投 1 名精锐协防；【孤军】每 40 秒空降 1 精锐 + 2 陆战队。"},
            {"count": 6, "bit": 17, "title": "6件 · 宗师·银河联军总司令", "desc": "【有友军】AI 友军伤害再 +22%、生命 +25% 且每 30 秒空降 1 名 ★★精英协防；【孤军】每 30 秒空降 1 ★★精英 + 2 陆战队并赠 +80矿/+40气！"},
        ],
    },
]

# 4 种跨流派双羁绊融合技（同时满足两项流派 ≥2 件自动解锁）
HYBRID_SYNERGIES: list[dict[str, Any]] = [
    {
        "id": "hybrid_carpet_bomb", "bit": 18, "icon": "☄",
        "name": "融合 · 轨道地毯轰炸",
        "requires": {"drop": 2, "blast": 2},
        "reqLabel": "空投突击 2 + 重炮爆破 2",
        "desc": "每 38 秒对主力附近敌群连续发动 2 次 3.8 码 65 点高爆轨道轰炸，并空降 2 名陆战队员压制。",
    },
    {
        "id": "hybrid_blood_aegis", "bit": 19, "icon": "⚔",
        "name": "融合 · 嗜血圣盾战神",
        "requires": {"frenzy": 2, "shield": 2},
        "reqLabel": "嗜血狂暴 2 + 铁壁护盾 2",
        "desc": "全军攻速 +8%、伤害 +8%，且全部皇家精锐每次击杀瞬间回复 25 点能量护盾。",
    },
    {
        "id": "hybrid_twin_stars", "bit": 20, "icon": "🌟",
        "name": "融合 · 帝国双星共鸣",
        "requires": {"ace": 2, "ally": 2},
        "reqLabel": "王牌单核 2 + 联军协同 2",
        "desc": "【有友军】AI 友军攻速/伤害 +18% 且友军击杀额外提供 50% 共享老兵经验；【孤军】精锐出厂额外 +400 XP 且每 6 杀奖 +35矿/+15气。",
    },
    {
        "id": "hybrid_coalition_drop", "bit": 21, "icon": "🪂",
        "name": "融合 · 联军空降奇兵",
        "requires": {"drop": 2, "ally": 2},
        "reqLabel": "空投突击 2 + 联军协同 2",
        "desc": "每 42 秒在最前线 AI 友军（孤军改为我方主力）旁空降 1 名战狼卫队与 1 名塞塔皇家急救队协同突击。",
    },
]

# 8 项积少成多的局外永久传承（远征殿堂，通过完全通关获得「远征勋章」升级）
META_UPGRADES: list[dict[str, Any]] = [
    {
        "id": "meta_start_credits", "icon": "💰", "name": "远征军需储备",
        "maxLevel": 10, "baseCost": 1, "costMode": "half_step",
        "perLevelDesc": "+25 初始军费/级",
        "desc": "每次新开远征初始军费永久 +25/级（满级 +250 军费）。",
    },
    {
        "id": "meta_start_minerals", "icon": "⛏", "name": "轨道先遣矿舱",
        "maxLevel": 8, "baseCost": 1, "costMode": "half_step",
        "perLevelDesc": "+20矿/+10气开局/级",
        "desc": "每场战役开局额外空投 +20 晶体矿与 +10 高能瓦斯/级（满级 +160矿/+80气）。",
    },
    {
        "id": "meta_xp_rate", "icon": "🎖", "name": "克哈教官传承",
        "maxLevel": 8, "baseCost": 1, "costMode": "half_step",
        "perLevelDesc": "+4% 精锐共享经验/级",
        "desc": "所有皇家精锐获取的共享经验值永久 +4%/级（满级 +32%）。",
    },
    {
        "id": "meta_unit_hp", "icon": "🛡", "name": "皇家合金镀层",
        "maxLevel": 8, "baseCost": 1, "costMode": "half_step",
        "perLevelDesc": "+2% 全军最大生命/级",
        "desc": "全部我方战斗单位最大生命值永久 +2%/级（满级 +16%）。",
    },
    {
        "id": "meta_unit_dmg", "icon": "🎯", "name": "精密火控校准",
        "maxLevel": 8, "baseCost": 1, "costMode": "half_step",
        "perLevelDesc": "+2% 全军伤害/级",
        "desc": "全部我方战斗单位攻击伤害永久 +2%/级（满级 +16%）。",
    },
    {
        "id": "meta_reroll_discount", "icon": "📡", "name": "星区情报暗线",
        "maxLevel": 5, "baseCost": 2, "costMode": "linear1",
        "perLevelDesc": "-5 刷新军费/级（满级开局+1免费刷）",
        "desc": "统一全池军费刷新价格永久 -5/级（满级 -25），且达到 5 级时每轮开局额外 +1 次免费刷新。",
    },
    {
        "id": "meta_tech_slot", "icon": "🧩", "name": "旗舰战术扩容",
        "maxLevel": 3, "baseCost": 3, "costMode": "linear2",
        "perLevelDesc": "+1 战术核心槽位上限/级",
        "desc": "通用战法与常规科技共享的战术核心槽位上限永久 +1/级（满级 +3 槽位）。",
    },
    {
        "id": "meta_forge_chance", "icon": "⚒", "name": "远古锻炉共鸣",
        "maxLevel": 5, "baseCost": 2, "costMode": "linear1",
        "perLevelDesc": "+5% 精炼掉落 / -10 商店锻造费/级",
        "desc": "战后 3 选 1 掉落「+」精炼版概率永久 +5%/级，且黑市商店精工锻造费用 -10/级。",
    },
]


def meta_upgrade_cost(item: dict[str, Any], current_level: int) -> int:
    mode = item.get("costMode", "half_step")
    base = int(item.get("baseCost", 1))
    lv = max(0, int(current_level))
    if mode == "linear2":
        return base + lv * 2
    if mode == "linear1":
        return base + lv
    return base + (lv // 2)

# 8 种可叠加远征负面负担（正负成对抉择时必选 1 项叠加，随层数持续拉高敌军压迫或我方代价）
DRAWBACKS: list[dict[str, Any]] = [
    {
        "id": "db_enemy_hp", "pack": "A", "slot": 0, "maxStacks": 6, "icon": "🧬",
        "name": "敌军血肉增殖",
        "perStack": "敌军生命 +14%/层",
        "desc": "所有敌军战斗单位最大生命 +14%（可叠加至 6 层，最高 +84%）。",
    },
    {
        "id": "db_enemy_dmg", "pack": "A", "slot": 1, "maxStacks": 6, "icon": "⚔",
        "name": "敌军高能武装",
        "perStack": "敌军伤害 +10%/层",
        "desc": "所有敌军战斗单位武器与技能伤害 +10%（可叠加至 6 层，最高 +60%）。",
    },
    {
        "id": "db_enemy_haste", "pack": "A", "slot": 2, "maxStacks": 6, "icon": "💨",
        "name": "敌军狂热突进",
        "perStack": "敌军攻速 +7% · 移速 +6%/层",
        "desc": "所有敌军战斗单位攻击速度 +7%、移动速度 +6%（可叠加至 6 层，最高 +42%/+36%）。",
    },
    {
        "id": "db_enemy_armor", "pack": "A", "slot": 3, "maxStacks": 2, "icon": "🛡",
        "name": "敌军复合甲壳",
        "perStack": "敌军护甲 +1 · 生命 +5%/层（全源护甲封顶+4）",
        "desc": "所有敌军战斗单位护甲 +1、生命 +5%（可叠加至 2 层；且所有敌军总护甲封顶 +4，溢出护甲自动折算为生命加成）。",
    },
    {
        "id": "db_enemy_shield", "pack": "B", "slot": 0, "maxStacks": 4, "icon": "💠",
        "name": "敌军偏导力场",
        "perStack": "敌军获 +20/+40 护盾/层",
        "desc": "所有敌军轻型单位获 +20 护盾、重型单位获 +40 可充能护盾与 +1 盾甲（可叠加至 4 层）。",
    },
    {
        "id": "db_enemy_regen", "pack": "B", "slot": 1, "maxStacks": 4, "icon": "🧪",
        "name": "敌军再生组织",
        "perStack": "敌军回血 +2.5/秒/层",
        "desc": "所有敌军战斗单位每秒自动回复 +2.5 生命（可叠加至 4 层，最高 +10/秒）。",
    },
    {
        "id": "db_player_tax", "pack": "B", "slot": 2, "maxStacks": 4, "icon": "💸",
        "name": "帝国战时苛税",
        "perStack": "开局 -65矿/-30气 · 物价 +8%/层",
        "desc": "每层每关开局扣除 65 晶体矿（保底 50 矿）与 30 高能瓦斯，且补给池与黑市物价上涨 +8%（最多 4 层）。",
    },
    {
        "id": "db_player_fragile", "pack": "B", "slot": 3, "maxStacks": 4, "icon": "🩸",
        "name": "超载损耗协议",
        "perStack": "我方全军生命 -7%/层",
        "desc": "我方全部战斗单位（含精锐与常规兵团）最大生命 -7%（可叠加至 4 层，最高 -28%）。",
    },
]

# 4 种开局远征学派（新开远征 4 选 1，决定流派基调与起步资源，均含一正一负代价）
COMMANDER_DOCTRINES: list[dict[str, Any]] = [
    {
        "id": "doc_airborne", "bit": 0, "icon": "🪂", "name": "铁卫空降师",
        "subtitle": "高频轨降 · 快速铺场流",
        "bonusTags": ["drop"],
        "startCredits": 340, "startFreeRerolls": 2,
        "startUnits": ["t_marine"], "startRelics": ["relic_vanguard"],
        "startPerks": [], "startCurses": [],
        "startDrawbacks": {"db_player_fragile": 1},
        "supplyMod": 0, "rerollHalf": False, "extraTechSlots": 0,
        "loadoutSummary": "正面：开局 340 军费 · 2 次免费刷新 · 自带遗物「轨道先锋空降舱」",
        "drawbackSummary": "负面代价：轻装空降编制（自带 1 层「超载损耗协议」：全军生命 -7%）",
        "passiveDesc": "局内每 100 秒在主力旁空降 2 名陆战队员，且加速轨道空投流派节奏（含全局 40s 被动空投节流）；「空投突击」羁绊计数 +1。",
    },
    {
        "id": "doc_armored", "bit": 1, "icon": "🛡", "name": "克哈重装师",
        "subtitle": "重甲坦炮 · 高质量核心流",
        "bonusTags": ["blast"],
        "startCredits": 300, "startFreeRerolls": 1,
        "startUnits": ["t_marine", "t_marauder", "t_tank"], "startRelics": [],
        "startPerks": [], "startCurses": [],
        "startDrawbacks": {"db_player_tax": 1},
        "supplyMod": -15, "rerollHalf": False, "extraTechSlots": 0,
        "loadoutSummary": "正面：开局 300 军费 · 1 次免费刷新 · 直接解锁「壁垒卫士」与「冲击分队」",
        "drawbackSummary": "负面代价：重装后勤负担（人口上限 -15，自带 1 层「帝国战时苛税」：开局 -65矿/-30气、物价 +8%）",
        "passiveDesc": "全部皇家精锐与常规攻城坦克生命 +15%、护甲 +1；「重炮爆破」羁绊计数 +1。",
    },
    {
        "id": "doc_coalition", "bit": 2, "icon": "🤝", "name": "星区联军统帅",
        "subtitle": "友军协同 · 战地共荣流",
        "bonusTags": ["ally"],
        "startCredits": 360, "startFreeRerolls": 1,
        "startUnits": ["t_marine"], "startRelics": ["relic_coalition_banner"],
        "startPerks": ["doc_allied_command"], "startCurses": [],
        "startDrawbacks": {"db_enemy_hp": 1},
        "supplyMod": 0, "rerollHalf": False, "extraTechSlots": 0,
        "loadoutSummary": "正面：开局 360 军费 · 自带「联军统帅战旗」与「战法 · 联军联合指挥」",
        "drawbackSummary": "负面代价：多线战区压力（自带 1 层「敌军血肉增殖」：敌军生命 +14%）",
        "passiveDesc": "AI 友军伤害额外 +15% 且每 45 秒群体回复 25 生命/护盾（孤军关改为每 60 秒空降 2 陆战队）；「联军协同」羁绊计数 +1。",
    },
    {
        "id": "doc_smuggler", "bit": 3, "icon": "🎲", "name": "死水黑市总管",
        "subtitle": "高风险高回报 · 刷牌狂潮流",
        "bonusTags": ["frenzy"],
        "startCredits": 520, "startFreeRerolls": 3,
        "startUnits": ["t_marine"], "startRelics": [],
        "startPerks": [], "startCurses": ["curse_enemy_frenzy"],
        "startDrawbacks": {"db_enemy_dmg": 1},
        "supplyMod": 0, "rerollHalf": True, "extraTechSlots": 2,
        "loadoutSummary": "正面：开局 520 军费 · 3 次免费刷新 · 军费刷新半价 · 战术槽位 +2",
        "drawbackSummary": "负面代价：黑市悬赏通缉（自带诅咒「虫群狂躁」+ 1 层「敌军高能武装」：敌军伤害 +10%）",
        "passiveDesc": "拥有海量启动资金与 +2 战术槽位深度构筑；「嗜血狂暴」羁绊计数 +1。",
    },
]

# 6 种持续性远征诅咒（高风险事件或黑市学派带入，可在商店或营地净化移除）
CURSES: list[dict[str, Any]] = [
    {"id": "curse_logistics_tax", "bit": 0, "icon": "💸", "name": "后勤克扣", "desc": "每关开局扣除 100 晶体矿（最低保留 50 矿），直到在商店或营地净化。"},
    {"id": "curse_supply_jam", "bit": 1, "icon": "🚧", "name": "补给线堵塞", "desc": "有效人口上限永久 -10（最低 60），直到在商店或营地净化。"},
    {"id": "curse_enemy_frenzy", "bit": 2, "icon": "🩸", "name": "虫群狂躁", "desc": "所有敌军单位攻击速度与移动速度 +12%，直到在商店或营地净化。"},
    {"id": "curse_armor_plating", "bit": 3, "icon": "🪨", "name": "敌阵强化甲壳", "desc": "所有敌军护甲 +1 且最大生命 +12%，直到在商店或营地净化。"},
    {"id": "curse_market_inflation", "bit": 4, "icon": "📈", "name": "黑市通胀", "desc": "补给池购买、刷新与黑市商店物价上涨 +20%，直到净化。"},
    {"id": "curse_xp_drain", "bit": 5, "icon": "🪫", "name": "老兵倦怠", "desc": "所有皇家精锐获取的共享经验值 -25%，直到在商店或营地净化。"},
]

# 8 种随机战场突变因子（战区节点随机挂载，提供真实规则变化与战后军费加成）
MUTATORS: list[dict[str, Any]] = [
    {"id": "mut_rich_veins", "bit": 0, "polarity": "mixed", "bonusPct": 10, "name": "富饶矿脉", "desc": "我方开局 +300 晶体矿，但所有敌军单位最大生命 +20%。"},
    {"id": "mut_bloodlust", "bit": 1, "polarity": "mixed", "bonusPct": 15, "name": "狂暴血潮", "desc": "敌我双方所有战斗单位攻速 +20%、移动速度 +15%。"},
    {"id": "mut_xp_surge", "bit": 2, "polarity": "mixed", "bonusPct": 15, "name": "高能战区", "desc": "我方精锐获取经验翻倍 (200%)，敌军全员护甲 +2。"},
    {"id": "mut_airdrop", "bit": 3, "polarity": "positive", "bonusPct": 0, "name": "帝国轨道援助", "desc": "每 130 秒在主力旁空投 1 名已解锁的随机皇家精锐增援。"},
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
    {"id": "mech_orbital_supply", "bit": 0, "name": "轨降突击增援", "desc": "每隔 115 秒在主力旁免费空投 1 名随机已解锁皇家精锐与 1 名陆战队员。"},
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
    {"id": "smech_aiur_drop", "code": 3, "missionIds": ["lotv_for_aiur", "lotv_amons_reach"], "name": "艾尔轨道折跃舱", "desc": "【专属】无惧孤军深入：每 95 秒在主力旁强行空降 1 名陆战队员与 1 名皇家精锐。"},
    {"id": "smech_aiur_zeal", "code": 4, "missionIds": ["lotv_for_aiur", "lotv_amons_reach"], "name": "远征狂热冲锋", "desc": "【专属】全军移速 +18%，每次击杀回复 25 生命，每累计 24 杀空投 1 名皇家战地天使。"},
    {"id": "smech_outbreak_napalm", "code": 5, "missionIds": ["wol_outbreak", "wol_evacuation", "wol_havens_fall", "wol_belly_of_the_beast"], "name": "凝固汽油净火", "desc": "【专属】全军攻速 +18%，每次击杀回复 10 生命并对周围 2 码造成 15 点火焰溅射。"},
    {"id": "smech_outbreak_dawn", "code": 6, "missionIds": ["wol_outbreak", "wol_evacuation", "wol_havens_fall", "wol_belly_of_the_beast"], "name": "黎明净化小队", "desc": "【专属】每 110 秒在主力旁空投火焰突击小队协助清剿尸潮。"},
    {"id": "smech_zero_bunker", "code": 7, "missionIds": ["wol_zero_hour", "wol_outlaws", "wol_safe_haven", "wol_whispers_of_doom", "wol_a_sinister_turn"], "name": "帝国预制堡垒网", "desc": "【专属】每 85 秒在基地周边空投 1 座满编陆战队员的防线碉堡。"},
    {"id": "smech_zero_counter", "code": 8, "missionIds": ["wol_zero_hour", "wol_outlaws", "wol_safe_haven", "wol_whispers_of_doom", "wol_a_sinister_turn"], "name": "反攻号角赏金", "desc": "【专属】每 12 杀奖 +60矿/+30气，每 40 杀免费空投 1 名随机皇家精锐。"},
    {"id": "smech_lava_mule", "code": 9, "missionIds": ["wol_devils_playground", "wol_welcome_to_the_jungle", "wol_cutthroat", "wol_supernova"], "name": "耐热矿螺空投", "desc": "【专属】全军移速 +18% 避险，每 30 秒在基地旁免费空投 1 台矿螺抢采高能晶体。"},
    {"id": "smech_lava_surge", "code": 10, "missionIds": ["wol_devils_playground", "wol_welcome_to_the_jungle", "wol_cutthroat", "wol_supernova"], "name": "地热聚能武器", "desc": "【专属】吸收红石峡谷地热：全军伤害 +16%，精锐击杀触发 2.2 码 18 点灼烧溅射。"},
    {"id": "smech_train_ambush", "code": 11, "missionIds": ["wol_train_robbery", "wol_smash_and_grab", "wol_engine_of_destruction", "wol_breakout", "wol_moebius_factor"], "name": "劫掠穿甲伏击", "desc": "【专属】全军移速 +18%，精锐击杀高血目标触发 2.5 码 35 点穿甲爆破。"},
    {"id": "smech_train_loot", "code": 12, "missionIds": ["wol_train_robbery", "wol_smash_and_grab", "wol_engine_of_destruction", "wol_breakout", "wol_moebius_factor"], "name": "列车黑市劫掠", "desc": "【专属】每 12 杀掠夺 +80矿/+40气，同时全军进入 4 秒狂暴状态。"},
    {"id": "smech_dig_overclock", "code": 13, "missionIds": ["wol_the_dig", "lotv_sky_shield", "wol_echoes_of_the_future", "wol_shatter_the_sky"], "name": "高地纳米维修网", "desc": "【专属】每 2 秒全图我方单位回复 4 点生命与 4 点护盾，稳固高地阵线。"},
    {"id": "smech_dig_bastion", "code": 14, "missionIds": ["wol_the_dig", "lotv_sky_shield", "wol_echoes_of_the_future", "wol_shatter_the_sky"], "name": "激光钻机聚焦打击", "desc": "【专属】每 55 秒对接近我方的敌群发动 3.5 码 65 点高能聚焦打击。"},
    {"id": "smech_boss_hyperion", "code": 15, "missionIds": ["wol_media_blitz", "wol_gates_of_hell", "wol_piercing_the_shroud", "wol_maw_of_the_void", "wol_all_in", "wol_in_utter_darkness", "hots_hand_of_darkness", "hots_the_reckoning", "lotv_brothers_in_arms"], "name": "休伯利安终局支援", "desc": "【专属】每 45 秒空投 1 名皇家精锐并发射 60 点伤害轨道主炮轰击敌群。"},
    {"id": "smech_boss_laststand", "code": 16, "missionIds": ["wol_media_blitz", "wol_gates_of_hell", "wol_piercing_the_shroud", "wol_maw_of_the_void", "wol_all_in", "wol_in_utter_darkness", "hots_hand_of_darkness", "hots_the_reckoning", "lotv_brothers_in_arms"], "name": "帝国终局总动员", "desc": "【专属】有效人口上限额外 +20、开局 +400矿/+200气、全精锐出厂直接为 ★老兵！"},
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
    {"level": 2, "label": "警戒提升", "desc": "敌军生命 +12%、伤害 +6%、攻速 +3%"},
    {"level": 3, "label": "重装戒备", "desc": "敌军生命 +24%、伤害 +12%、攻速 +6%"},
    {"level": 4, "label": "精锐集结", "desc": "敌军生命 +38%、伤害 +18%、攻速 +9%、护甲 +1"},
    {"level": 5, "label": "强袭反扑", "desc": "敌军生命 +55%、伤害 +24%、攻速 +12%、护甲 +1，周期派出敌军反扑小队"},
    {"level": 6, "label": "铁壁围剿", "desc": "敌军生命 +75%、伤害 +30%、攻速 +15%、护甲 +1，周期派出敌军反扑小队"},
    {"level": 7, "label": "末日防线", "desc": "敌军生命 +95%、伤害 +36%、攻速 +18%、护甲 +2，周期敌军强袭反扑"},
    {"level": 8, "label": "终极决战", "desc": "敌军生命 +120%、伤害 +42%、攻速 +21%、护甲 +2，周期敌军强袭反扑"},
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
            {"id": "shrine_greed", "label": "强夺凯达林核心：立得 +320 军费与 +1 免费刷新，但获得 1 张随机持续诅咒", "cost": 0, "addsCurse": True},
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
    "forbidden_reliquary": {
        "id": "forbidden_reliquary",
        "title": "禁忌萨尔纳加圣物库",
        "desc": "高能辐射包裹着远古密封箱，强行攫取宝藏会让你背负持续诅咒，也可借圣物之力洗去隐患。",
        "choices": [
            {"id": "reliquary_greed", "label": "强取禁忌圣物：开启「遗物 3 选 1」并 +150 军费，但获得 1 张随机持续诅咒", "cost": 0, "addsCurse": True},
            {"id": "reliquary_cleanse", "label": "启动圣化净化仪：清除 1 张当前诅咒并 +80 军费（无诅咒则直接 +150 军费）", "cost": 0},
            {"id": "reliquary_safe", "label": "封存外围残片：安全获得 +130 军费", "cost": 0},
        ],
    },
    "void_smuggle_bet": {
        "id": "void_smuggle_bet",
        "title": "虚空裂隙黑市熔炉",
        "desc": "走私技师带来了一台来路不明的轨道精炼熔炉，能锻造现役卡牌，也可签下高风险黑市契约。",
        "choices": [
            {"id": "smuggle_bet", "label": "签署走私契约：免费随机解锁 1 名皇家精锐与 1 项天赋，但获得 1 张随机持续诅咒", "cost": 0, "addsCurse": True},
            {"id": "smuggle_forge", "label": "借用虚空熔炉：免费将 1 张已拥有的卡牌锻造为「+」精炼版", "cost": 0, "requiresTarget": "forge"},
            {"id": "smuggle_safe", "label": "转卖星区坐标：安全获得 +140 军费", "cost": 0},
        ],
    },
}

CAMP_ACTIONS: list[dict[str, Any]] = [
    {"id": "train_vet", "title": "战前实弹演练", "cost": 0, "desc": "免费：下一关所有新征召与替换精锐出厂即达 ★老兵 (800 XP)。"},
    {"id": "train_elite", "title": "皇家王牌特训", "cost": 120, "desc": "花费 120 军费：下一关所有精锐出厂直接达到 ★★精英 (2000 XP)。"},
    {"id": "resupply", "title": "后勤休整补给", "cost": 0, "desc": "免费：立即获得 +140 军费，且获得 +1 次全池免费刷新。"},
    {"id": "repair_morale", "title": "战损整备续航（+1 生命）", "cost": 0, "desc": "免费：立即回复 +1 点远征续航生命（不超过当前进阶难度生命上限）。"},
    {"id": "relieve_drawback", "title": "卸除战区负担（-1 层负担）", "cost": 0, "requiresTarget": "drawback", "desc": "免费：选择 1 项已叠加的负面负担减少 1 层，减轻后续高难关压力。"},
    {"id": "coalition_pact", "title": "联军联合战前简报", "cost": 0, "desc": "免费：下一关全部 AI 友军伤害 +35%、最大生命 +35%、每秒回血 +5（孤军关改为开局空投 +250矿/+120气与 2 名陆战队员）。"},
    {"id": "forge_card", "title": "精工锻造台（卡牌 + 专精强化）", "cost": 0, "requiresTarget": "forge", "desc": "免费：选择 1 张已拥有的精锐天赋或常规科技锻造为「+」精炼版（激活对应专精轨道加成，且主羁绊计数翻倍为 2 点）！"},
    {"id": "reforge_card", "title": "战术重构熔炉（拆解换定向3选1）", "cost": 0, "requiresTarget": "reforge", "desc": "免费：拆解 1 张不需要的已拥有天赋或常规科技，立刻回收 +100 军费并触发 1 次主流行派定向 3 选 1！"},
    {"id": "purge_curse", "title": "战地纪律整肃（净化诅咒）", "cost": 0, "requiresTarget": "curse", "desc": "免费：清除 1 张当前携带的持续诅咒，并提振军心获 +60 军费！"},
    {"id": "hero_training", "title": "指挥官极限特训（英雄+1级）", "cost": 0, "desc": "免费：远征英雄立即免费提升 +1 级（若已满 Lv.10，则改为获得 +180 军费且下关英雄自带 ★★精英经验）。"},
]

# 8 条专精锻造方向（每张「+」卡除提供基础微幅全军加成外，更按其方向注入深度机制加成，每方向3位上限7层）
FORGE_TRACKS: list[dict[str, Any]] = [
    {"id": "forge_drop", "index": 0, "icon": "🪂", "name": "轨降速递专精", "perStack": "全军攻速/移速 +3% · 缩短空投冷却", "desc": "缩短空投羁绊与机制冷却；达到 3 层以上每周期自动空投精锐。"},
    {"id": "forge_shield", "index": 1, "icon": "🛡", "name": "偏导护盾专精", "perStack": "全军 +35 护盾上限 · +3.5/s 护盾再生", "desc": "大幅强化全军护盾容错，让高难度持久战不再依靠纯堆伤害硬冲。"},
    {"id": "forge_frenzy", "index": 2, "icon": "🔥", "name": "狂热突袭专精", "perStack": "全军攻速 +4% · 伤害 +3%", "desc": "全面拉升火力输出频率，滚雪球清场效率显著提高。"},
    {"id": "forge_splash", "index": 3, "icon": "💥", "name": "爆裂溅射专精", "perStack": "溅射/技能伤害 +8% · 强化脚本轰炸", "desc": "提升所有范围击杀溅射与主动技能打击伤害，专克虫群密集编队。"},
    {"id": "forge_pen", "index": 4, "icon": "🔩", "name": "重型穿甲专精", "perStack": "近远武器伤害 +5%", "desc": "专注单体精准破甲与持续火力输出，对阵重装/Boss 尤为高效。"},
    {"id": "forge_xp", "index": 5, "icon": "🎖", "name": "王牌淬炼专精", "perStack": "经验获取 +8% · 生命 +4%/伤 +3%", "desc": "加速全军精锐升星至 ★老兵/★★精英/★★★王牌。"},
    {"id": "forge_econ", "index": 6, "icon": "💰", "name": "战略后勤专精", "perStack": "每 45 秒 +12矿/+6气 · 生命 +3%", "desc": "持久作战自动空投资源补给，保障高人口重装部队顺利成型。"},
    {"id": "forge_ally", "index": 7, "icon": "🤝", "name": "联军统筹专精", "perStack": "AI 友军 +4% 攻速/伤害 · +1 护甲", "desc": "全面强化任务 AI 友军与护送目标战力，提升联军协同表现。"},
]

# 5 组多兵种编队连携（同时解锁指定精锐兵种即激活对应战术连携 Buff）
SQUAD_COMBOS: list[dict[str, Any]] = [
    {"id": "combo_bio_ball", "bit": 0, "icon": "🔫", "name": "连携 · 皇家生化铁拳", "requiredUnits": ["t_marine", "t_marauder", "t_medic"], "desc": "同时解锁【战狼卫队 + 壁垒卫士 + 塞塔急救队】：全军攻速 +12%、每秒自动回复 +3 生命。"},
    {"id": "combo_mech_line", "bit": 1, "icon": "⚙", "name": "连携 · 机械化钢铁防线", "requiredUnits": ["t_tank", "t_goliath"], "desc": "同时解锁【冲击分队 + 布瓦克连队】：全军护甲 +1、远程与溅射伤害 +14%。"},
    {"id": "combo_air_superiority", "bit": 2, "icon": "✈", "name": "连携 · 克哈天穹制空", "requiredUnits": ["t_viking", "t_banshee"], "desc": "同时解锁【天空之怒 + 夜狼中队】：全军移动速度 +12%、全部伤害 +15%。"},
    {"id": "combo_spec_ops", "bit": 3, "icon": "🕶", "name": "连携 · 特战暗影突袭", "requiredUnits": ["t_blackops_medic", "t_umojan_gorka"], "desc": "同时解锁【黑衣医疗兵 + 尤摩扬机甲】：全军攻速 +14%、技能伤害 +18%、武器伤害 +10%。"},
    {"id": "combo_imperial_armada", "bit": 4, "icon": "🛸", "name": "连携 · 帝国末日双旗舰", "requiredUnits": ["t_bc", "t_gehenna_bc"], "desc": "同时解锁【奥古斯特格勒的骄傲 + 盖赫纳巨舰】：全军获 +80 护盾、+1 护甲、全伤害 +14%。"},
]

# 进阶难度系统 (Ascension 0..10)
ASCENSION_TIERS: list[dict[str, Any]] = [
    {"level": 0, "name": "A0 标准远征", "maxLives": 3, "medalBonus": 0, "desc": "标准规则 · 3 点远征续航生命，无额外限制。"},
    {"level": 1, "name": "A1 高危哨戒", "maxLives": 3, "medalBonus": 1, "desc": "精英与 Boss 节点额外携带 +1 项挑战突变；敌军攻速/伤害微升；通关额外 +1 勋章。"},
    {"level": 2, "name": "A2 紧缩军费", "maxLives": 3, "medalBonus": 1, "desc": "延续 A1，开局军费 -80（最低保留 100）。"},
    {"level": 3, "name": "A3 钢铁洪流", "maxLives": 3, "medalBonus": 1, "desc": "延续 A2，全部敌军基础护甲与血量随进阶系数提升。"},
    {"level": 4, "name": "A4 孤军奋战", "maxLives": 2, "medalBonus": 2, "desc": "远征续航生命上限降至 2；战损容错大幅下降，通关额外 +2 勋章。"},
    {"level": 5, "name": "A5 装甲堡垒", "maxLives": 2, "medalBonus": 2, "desc": "延续 A4，全部敌军额外获得 +1 基础护甲（仍受 +4 总护甲封顶限制）。"},
    {"level": 6, "name": "A6 黑市通胀", "maxLives": 2, "medalBonus": 2, "desc": "延续 A5，补给池与黑市商店全部价格 +15%。"},
    {"level": 7, "name": "A7 残酷试炼", "maxLives": 2, "medalBonus": 3, "desc": "延续 A6，敌军战斗倍率进一步强化（+7 层 Scale），通关额外 +3 勋章。"},
    {"level": 8, "name": "A8 一命悬崖", "maxLives": 1, "medalBonus": 3, "desc": "远征续航生命降至 1（单局战败即结束本次攀登，不可重试复活）。"},
    {"level": 9, "name": "A9 终极契约", "maxLives": 1, "medalBonus": 4, "desc": "延续 A8，Boss 关最多允许并强压双战区高风险契约，通关额外 +4 勋章。"},
    {"level": 10, "name": "A10 末日征服", "maxLives": 1, "medalBonus": 5, "desc": "全规则极限挑战：开局自带 1 项持续诅咒 + 敌军再 +1 甲 +10 进阶倍率，通关额外 +5 勋章！"},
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

AI_ALLY_MODES: list[dict[str, Any]] = [
    {
        "id": "off",
        "code": 0,
        "label": "关闭 (纯孤军)",
        "desc": "无原生友军的 11 关保持纯孤军规则（触发全【孤军】效果；仅联军流派唤出 7 人随行小队）。",
    },
    {
        "id": "light",
        "code": 1,
        "label": "轻量防线",
        "desc": "全战役生效：建造关在基地侧翼部署联军前哨（兵营 + 双防空导弹塔 + 维修工兵 + 10~14 人生化防线），无基地关改派联军随行护卫小队。",
    },
    {
        "id": "heavy",
        "code": 2,
        "label": "重装基地",
        "desc": "全战役生效：建造关在基地侧翼构筑重装联军基地（行星要塞 + 兵营 + 重工厂 + 双防空 + 16~20 人机步混编与主动推进），无基地关改派重装随行特遣队。",
    },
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
    ascension_level: int = 0,
) -> tuple[list[str], list[str], str]:
    """确保每张战斗/精英/Boss图均必带随机 BUFF 与战区机制（1层温和开局，逐层平滑递增）。"""
    r = rng or random.Random()
    mission = find_mission(mission_id)
    has_ally = bool(mission and mission.get("hasAlly"))
    map_style = str((mission or {}).get("mapStyle") or "")
    ex_muts: set[str] = {"mut_elite_reinforce"} if floor <= 3 else set()
    if map_style == "escort":
        ex_muts.add("mut_self_destruct")

    if boss:
        want = 3 if ascension_level >= 1 else 2
        muts = _pick_mutators(r, want, challenge_only=True, exclude=ex_muts)
    elif elite:
        chal = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts)
        extra_chal = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts | set(chal)) if ascension_level >= 1 else []
        rest = [m["id"] for m in MUTATORS if m["id"] not in chal and m["id"] not in extra_chal and m["id"] not in ex_muts]
        muts = chal + extra_chal + ([r.choice(rest)] if (rest and len(chal + extra_chal) < 3) else [])
    elif floor <= 1:
        non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge" and m["id"] not in ex_muts]
        muts = [r.choice(non_chal)]
    elif floor <= 4:
        if r.random() < 0.45:
            muts = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts)
        else:
            non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge" and m["id"] not in ex_muts]
            muts = [r.choice(non_chal)]
    else:
        chal = _pick_mutators(r, 1, challenge_only=True, exclude=ex_muts)
        non_chal = [m["id"] for m in MUTATORS if m["polarity"] != "challenge" and m["id"] not in ex_muts]
        muts = chal + ([r.choice(non_chal)] if (non_chal and r.random() < 0.35) else [])

    sp_cands = [sm["id"] for sm in SPECIAL_MECHANICS if mission_id in sm["missionIds"]]
    special_mech = r.choice(sp_cands) if sp_cands else ""

    benefit_mechs = [mc["id"] for mc in MECHANICS if mc.get("polarity") != "hazard" and (has_ally or not mc.get("allyOnly"))]
    ally_mechs = [mc["id"] for mc in MECHANICS if mc.get("allyOnly") and mc.get("polarity") != "hazard"] if has_ally else []
    hazard_mechs = [mc["id"] for mc in MECHANICS if mc.get("polarity") == "hazard"]

    mechs: list[str] = []
    if boss:
        if not special_mech and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.28) else r.choice(benefit_mechs))
        if hazard_mechs:
            mechs.append(r.choice(hazard_mechs))
    elif elite:
        if not special_mech and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.28) else r.choice(benefit_mechs))
        if hazard_mechs and r.random() < 0.50:
            mechs.append(r.choice(hazard_mechs))
        if not mechs and benefit_mechs:
            mechs.append(r.choice(benefit_mechs))
    else:
        need_benefit = not special_mech or r.random() < 0.5
        if need_benefit and benefit_mechs:
            mechs.append(r.choice(ally_mechs) if (ally_mechs and r.random() < 0.28) else r.choice(benefit_mechs))
        haz_prob = 0.25 if floor >= 5 else (0.15 if floor >= 2 else 0.0)
        if hazard_mechs and r.random() < haz_prob:
            mechs.append(r.choice(hazard_mechs))
        if not mechs and not special_mech and benefit_mechs:
            mechs.append(r.choice(benefit_mechs))
    return muts, mechs, special_mech


def generate_spire_route(seed: int, ascension_level: int = 0) -> list[dict[str, Any]]:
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
        muts, mechs, special_mech = roll_battle_modifiers(
            mission_id, rng=rng, elite=elite, boss=boss, floor=floor, ascension_level=ascension_level
        )
        return {
            "id": nid, "floor": floor, "lane": lane,
            "type": "boss" if boss else ("elite" if elite else "combat"),
            "missionId": mission_id,
            "title": f"{title_prefix}{m['name']}",
            "eliteRisk": elite or boss,
            "threatLevel": floor,
            "bonusPct": bonus_pct,
            "grantsRelic": grants_relic,
            "dualContract": bool(boss and ascension_level >= 9),
            "mutators": muts,
            "mechanics": mechs,
            "specialMechanic": special_mech,
            "forcedContract": forced_contract,
            "next": [],
            "status": "available" if floor == 1 else "locked",
        }

    nodes: list[dict[str, Any]] = []

    # Floor 1: 3 个不重复 Tier 1 常规战区（100%战斗）
    for lane in range(3):
        mid = pop_mission(t1_pool, t2_pool)
        nodes.append(make_combat(f"n_1_{lane}", 1, lane, mid, bonus_pct=0))

    # Floor 2: 1 战区 + 1 随机事件 + 1 战地商店（偶数层允许非战斗节点）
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

    # Floor 3: 1 高危精英(掉遗物) + 2 常规战区（奇数层 100%战斗，杜绝连续非战斗节点）
    f3_kinds = ["elite", "combat", "combat"]
    rng.shuffle(f3_kinds)
    for lane, kind in enumerate(f3_kinds):
        nid = f"n_3_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 3, lane, pop_mission(t2_pool, t1_pool), elite=True, bonus_pct=40, grants_relic=True, title_prefix="精英 · "))
        else:
            nodes.append(make_combat(nid, 3, lane, pop_mission(t1_pool + t2_pool, t3_pool), bonus_pct=15))

    # Floor 4: 中盘补给整备层 — 1 遗物密匣 + 1 战地整备营地 + 1 随机事件（前后均为必战层）
    f4_kinds = ["chest", "camp", "event"]
    rng.shuffle(f4_kinds)
    for lane, kind in enumerate(f4_kinds):
        nid = f"n_4_{lane}"
        if kind == "chest":
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "chest", "missionId": "", "title": "帝国遗物密匣", "rewardCredits": 160, "grantsRelic": True, "next": [], "status": "locked"})
        elif kind == "camp":
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "camp", "missionId": "", "title": "战地整备营地", "next": [], "status": "locked"})
        else:
            ev_id = ev_keys[1]
            nodes.append({"id": nid, "floor": 4, "lane": lane, "type": "event", "missionId": "", "eventId": ev_id, "title": TACTICAL_EVENTS[ev_id]["title"], "next": [], "status": "locked"})

    # Floor 5: 2 战区(Tier 2) + 1 精英战区(Tier 2, 掉遗物)（奇数层 100%战斗）
    f5_kinds = ["combat", "elite", "combat"]
    rng.shuffle(f5_kinds)
    for lane, kind in enumerate(f5_kinds):
        nid = f"n_5_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 5, lane, pop_mission(t2_pool, t3_pool), elite=True, bonus_pct=45, grants_relic=True, title_prefix="精英 · "))
        else:
            nodes.append(make_combat(nid, 5, lane, pop_mission(t2_pool, t1_pool), bonus_pct=20))

    # Floor 6: 1 高危精英(Tier 2/3, 掉遗物) + 1 战地商店 + 1 总攻前哨营地（偶数层允许非战斗节点）
    f6_kinds = ["elite", "shop", "camp"]
    rng.shuffle(f6_kinds)
    for lane, kind in enumerate(f6_kinds):
        nid = f"n_6_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 6, lane, pop_mission(t2_pool + t3_pool, t1_pool), elite=True, bonus_pct=50, grants_relic=True, title_prefix="高危 · "))
        elif kind == "camp":
            nodes.append({"id": nid, "floor": 6, "lane": lane, "type": "camp", "missionId": "", "title": "总攻前哨营地", "next": [], "status": "locked"})
        else:
            nodes.append({"id": nid, "floor": 6, "lane": lane, "type": "shop", "missionId": "", "title": "皇家黑市旗舰", "next": [], "status": "locked"})

    # Floor 7: 2 Tier 3 先锋攻坚(掉遗物) + 1 Tier 3 高危精英（奇数层 100%战斗，总攻前保底入账军费）
    f7_kinds = ["combat", "combat", "elite"]
    rng.shuffle(f7_kinds)
    for lane, kind in enumerate(f7_kinds):
        nid = f"n_7_{lane}"
        if kind == "elite":
            nodes.append(make_combat(nid, 7, lane, pop_mission(t3_pool, t2_pool), elite=True, bonus_pct=55, grants_relic=True, title_prefix="高危 · "))
        else:
            nodes.append(make_combat(nid, 7, lane, pop_mission(t3_pool, t2_pool), bonus_pct=30, grants_relic=True, title_prefix="先锋 · "))

    # Floor 8: 终极决战 Boss（从 Tier 3 其余关卡抽取）
    boss_mid = pop_mission(t3_pool, t2_pool)
    nodes.append(make_combat("n_8_1", 8, 1, boss_mid, elite=True, boss=True, bonus_pct=60, grants_relic=False, forced_contract="enemy_iron", title_prefix="终极决战 · "))

    # 平面无交叉连线（每层 0..2 -> 下一层 0..2，保证入度>=1、出度>=1、每层至少 1 条斜边且不交叉）
    by_fl = {(n["floor"], n["lane"]): n for n in nodes}
    for f in range(1, 7):
        for l in range(3):
            by_fl[(f, l)]["next"].append(by_fl[(f + 1, l)]["id"])
        left_diag = rng.choice([(0, 1), (1, 0), None])
        right_diag = rng.choice([(1, 2), (2, 1), None])
        if left_diag is None and right_diag is None:
            forced = rng.choice([(0, 1), (1, 0), (1, 2), (2, 1)])
            if forced in ((0, 1), (1, 0)):
                left_diag = forced
            else:
                right_diag = forced
        for diag in (left_diag, right_diag):
            if diag:
                s, t = diag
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


def synergy_index() -> dict[str, dict[str, Any]]:
    return {s["id"]: s for s in SYNERGIES}


def doctrine_index() -> dict[str, dict[str, Any]]:
    return {d["id"]: d for d in COMMANDER_DOCTRINES}


def curse_index() -> dict[str, dict[str, Any]]:
    return {c["id"]: c for c in CURSES}


def drawback_index() -> dict[str, dict[str, Any]]:
    return {d["id"]: d for d in DRAWBACKS}


def hybrid_synergy_index() -> dict[str, dict[str, Any]]:
    return {h["id"]: h for h in HYBRID_SYNERGIES}


def meta_upgrade_index() -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in META_UPGRADES}


def hero_skill_index() -> dict[str, dict[str, Any]]:
    idx: dict[str, dict[str, Any]] = {}
    for tier_cfg in HERO_CONFIG["tiers"]:
        for sk in tier_cfg["skills"]:
            idx[sk["id"]] = {**sk, "tier": tier_cfg["tier"], "unlockLevel": tier_cfg["unlockLevel"]}
    return idx


def hero_archetype_index() -> dict[str, dict[str, Any]]:
    return {a["id"]: a for a in HERO_CONFIG.get("archetypes", [])}


def forge_track_index() -> dict[str, dict[str, Any]]:
    return {t["id"]: t for t in FORGE_TRACKS}


def squad_combo_index() -> dict[str, dict[str, Any]]:
    return {c["id"]: c for c in SQUAD_COMBOS}


def ascension_tier_index() -> dict[int, dict[str, Any]]:
    return {a["level"]: a for a in ASCENSION_TIERS}


def ai_ally_mode_index() -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in AI_ALLY_MODES}


_FORGE_TAG_TO_TRACK = {
    "drop": "forge_drop",
    "shield": "forge_shield",
    "frenzy": "forge_frenzy",
    "blast": "forge_splash",
    "ace": "forge_xp",
    "ally": "forge_ally",
}

_FORGE_EXPLICIT_TRACKS = {
    "t_marauder_siege": "forge_pen",
    "t_tank_barrel": "forge_pen",
    "t_goliath_fire": "forge_pen",
    "t_warhound_cannon": "forge_pen",
    "t_marine_gauss": "forge_pen",
    "doc_executioner": "forge_pen",
    "arm_goliath_ares": "forge_pen",
    "mod_marauder_brawler": "forge_pen",
    "lab_auto_refinery": "forge_econ",
    "spc_salvage_protocol": "forge_econ",
    "mod_marine_pair": "forge_econ",
    "doc_hero_lonewolf": "forge_econ",
}


def _populate_forge_metadata() -> None:
    tmap = forge_track_index()
    cards: list[dict[str, Any]] = []
    for u in UNITS:
        cards.extend(u["perks"])
    cards.extend(DOCTRINE_PERKS)
    cards.extend(REGULAR_UPGRADES)
    for card in cards:
        cid = card["id"]
        tid = _FORGE_EXPLICIT_TRACKS.get(cid)
        if not tid:
            tags = card.get("tags", [])
            tid = _FORGE_TAG_TO_TRACK.get(tags[0], "forge_frenzy") if tags else "forge_frenzy"
        tr = tmap[tid]
        card["forgeTrack"] = tid
        card["forgeDesc"] = f"锻造+ [{tr['name']}]：{tr['perStack']}"


_populate_forge_metadata()
