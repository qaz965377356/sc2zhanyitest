# 《精锐纪元》（EliteEpoch v0.3.1）

《精锐纪元》是一款面向 **星际争霸 II（5.0.17+）** 与 **弥音启动器（Companion v1 / format 3）** 的《杀戮尖塔》风格 **泰伦皇家精锐远征肉鸽战役 MOD**。

---

## 核心玩法与特性

1. **8 层 × 3 泳道爬塔星图（22 节点） & 进阶 A0~A10 + 远征续航机制**：
   - 包含常规战区、高危精英、遗物密匣、黑市商店、整备营地、战术事件与终极 Boss；每层转换必带非交叉斜边分支。
   - **同一轮远征绝不重复关卡**，明确区分 **24 张真实有友军关**（含尤摩扬重制版各路民兵/莫比斯/霍纳/托什/米拉·汉/星灵 AI）与 **11 张无原生友军关**；护送关自动排除「自毁程序」。
   - **联军驻防前哨 AI（可切换 `关闭 / 轻量防线 / 重装基地`）**：在无原生友军建造关的基地侧翼自动构筑前哨建筑与防线，同步玩家攻防科技与ShieldWall/震撼弹，AI 维修工兵免费抢修、主防基地并偶发半数兵力试探推进（切为「关闭」即可还原纯 `【孤军】` 规则）。
   - **自由之翼全 27 张非纯 RPG RTS 关全面引入《尤摩扬狂潮 v1.30》重制底图与自动强度校准**：6 个尤摩扬依赖 Mod、27 张底图源码（`umojan_maps/`）与已打包 `.SC2Map` 均已直接内置在项目目录内（**无需外部引用原压缩包**），并自动降档原版过密波次、折半威胁/进阶倍率。
   - 引入 **远征续航生命（`3 / 2 / 1 ❤`）** 与 **进阶等级 A0~A10**：首次战败可获折算慰问金并消耗 1 点生命，重复挑战同一失败节点不再刷钱；自由练兵严格以「练习模式」运行不计入攀登进度。
2. **35 张跨三大战役重制+纯净底图 + 全泰伦远征换装**：
   - **自由之翼·尤摩扬重制 × 27**：包含原版可用全 27 张 RTS 关卡（涵盖《欢迎来到丛林》《拯救海文》《海文的陷落》《博弈》《毁灭引擎》《营救》《莫比斯代理人》《超新星》《揭露黑幕》《虚空巨口》《野兽之腹》《天崩地坼》《背水一战》以及《末日密语》《恶兆》《未来回响》《究极黑暗》等已由 RPG 重制为基地大决战的经典战役，仅排除纯过场/街机/单兵潜行关）。
   - **虫群之心 × 4**：《收割悲鸣》《拦截信使》《幕后真凶》《最终审判》
   - **虚空之遗 × 4**：《为了艾尔》《埃蒙之触》《天空之盾》《战火兄弟》
   - 虫心与虚空关卡由 `tools/extract_casc_maps.py` 从本地 SC2 `CASC` 离线提取并全自动泰伦换装；全部 6 个尤摩扬依赖资产已直接并入 `Mods/`，部署到 SC2 时会一并增量同步。
3. **13 种克哈皇家精锐、主动指挥技能与蒙斯克式升星**：
   - 专属空降建筑「皇家精锐征召站」（`EE_EliteHub`）可征召 **13 种克哈皇家精锐**（9 种经典卫队 + 黑衣行动医疗兵 / 尤摩扬突袭机甲 / 盖赫纳战列巡航舰 / 皇家战犬机甲），4 名新精锐均配独立军衔被动与主动技能。
   - 指挥官英雄额外配有 **3 项战区呼叫技（Q 轨道轰炸 / W 轨道空投 / E 战术超频）** 与原型主动技（雷诺 `D/F`、混元体 `Z/X/C`），由 0.25s 高频触发器实时响应。
   - 采用 **`800 / 2000 / 3800` XP 三星晋升曲线**、**14 码战场共享经验**（英雄不抢分精锐经验）与 **全溅射击杀信标归因**（修复脚本击杀经验/悬赏黑洞）；敌军总护甲严格封顶 `+4`（溢出自动折算为生命值）。
4. **统一全池肉鸽构筑、定向专注、专精锻造与编队连携**：
   - 星图每推进 1 步获得 **`+1` 次统一免费刷新**并重置本层 **补给池买次配额（2次/层，走私贩 3次）**，支持将已解锁精锐设为 **定向专注（60% 空投概率 + 3 倍天赋池权重）**。
   - 支持 **8 条专精锻造方向（`+` 卡牌）**、**5 组多兵种编队连携**、黑市/营地负面负担卸压与战损生命恢复。
   - 三大补给池包含：13 种皇家精锐、39 项兵种专属词条 + 11 项通用精锐战法、26 项军械库/实验室/联军/兵种改造/特别机制、20 件遗物、6 大流派羁绊与 4 项跨流派融合技。
5. **轻量直连、全屏窗口与真胜负回传**：
   - 移除沉重的 Archipelago 多世界服务器，采用 Python 本地控制桥 + `sc2api` Protobuf 直连拉起，自动读取本机 `Variables.txt` 以 **无边框窗口全屏（`displaymode=1`）或独占全屏（`2`）** 启动，支持正常边缘滚屏与锁鼠。
   - 通过 **三层防误退机制**（全 35 图 `EndCampaignMission` 真胜负挂钩 + 隐藏主目标锚点 + `MissionOutcome` 轮询）彻底消除阶段性目标清空时的 SC2API 虚假 `Victory` 误退。

---

## 目录结构

- `metadata.json` / `package.json`：弥音启动器 Companion v1（`format: 3`）清单
- `Mods/EliteEpoch.SC2Mod/`：核心游戏引擎 MOD（XML 数据 + `EliteEpoch.galaxy` 引擎 + `Assets/` 下 40 个克哈 `.m3/.dds`）
- `Mods/RevolutionOverdrive_Umojan.SC2Mod` 等 6 个尤摩扬资产目录/Mod：已直接纳入 Git 仓库 `Mods/` 内（经 `.gitattributes` `binary` 保护跨平台字节一致，无需 Git LFS）
- `umojan_maps/`：27 张尤摩扬重制自由之翼底图源码（已直接纳入 Git 仓库）
- `Maps/EliteEpoch/`：独立注入 `EliteEpoch.SC2Mod` 依赖与脚本钩子的 35 张单文件 MPQ 战役地图（构建产物，`.gitignore` 排除）
- `raw_maps/`：从本机 SC2 `CASC` 离线提取的虫心/虚空及原版纯净底图
- `launcher/server/`：Python 本地控制桥（HTTP REST + SC2 Protobuf 直连 + 状态机/星图/存档管理）
- `launcher/ui/dist/`：零构建依赖的深色星际战术风 Web 控制台（`index.html` / `app.css` / `app.js`）
- `tools/`：离线提图、克哈资产导入、MPQ 打包挂载、本地部署、弥音发版打包、自动化门禁自检
- `docs/开发复盘与工作量.md`：研发工作量统计、20 个底层大坑复盘与遗留工作清单
- `.miyin-data/`：运行期存档与日志（覆盖更新不丢档）

---

## 快速开始

> 下述命令在 **Windows PowerShell 5.1** 中执行多步串联时请使用分号 `;` 检查 `$LASTEXITCODE`，**不要使用 `&&`**。

1. （首次或重提虫心/虚空纯净底图时）从本机 SC2 `CASC` 离线提取官方原版底图（27 张尤摩扬 WoL 底图与 6 个尤摩扬 Mod 已内置在 `umojan_maps/` 与 `Mods/`，可直接打包）：
   ```powershell
   Runtime\Python\python.exe -B tools\extract_casc_maps.py --sc2-root "E:\wfzw\StarCraft II"
   ```
2. （可选）从《帝国之翼皇家兵工厂》重新导入克哈 `.m3/.dds` 资产并校验贴图闭包：
   ```powershell
   Runtime\Python\python.exe -B tools\import_korhal_assets.py
   ```
3. 为全部 35 张地图挂载 `EliteEpoch.SC2Mod`、打入英雄/胜负与尤摩扬开关钩子并打包为标准 MPQ：
   ```powershell
   Runtime\Python\python.exe -B tools\attach_maps.py --vanilla-dir raw_maps --umojan-dir umojan_maps
   ```
4. 部署 MOD 与 35 张地图到本机 SC2 安装目录（自动同步 `EliteEpoch.SC2Mod` 及 6 个尤摩扬依赖 Mod；部署前请先关闭运行中的 SC2 客户端）：
   ```powershell
   Runtime\Python\python.exe -B tools\deploy_to_sc2.py --sc2-root "E:\wfzw\StarCraft II"
   ```
5. 运行端到端自动化校验门禁（`XML` / `natives.galaxy` 签名 / 35 关 MPQ / HTTP 接口）：
   ```powershell
   Runtime\Python\python.exe -B tools\selftest.py
   ```
6. 双击 `开始游戏.cmd`（或通过弥音启动器加载）打开控制面板 `http://127.0.0.1:18820/` → 在星图选择关卡并点击「启动出击」即可开战。

---

## 使用与开发注意事项

1. **显示模式与边缘滚屏**：启动器会自动读取 `我的文档\StarCraft II\Variables.txt` 中的 `displaymode`（默认 `1` 无边框窗口全屏，支持 `2` 独占全屏；严禁强制 `-displayMode 0` 小窗）。若需切换独占全屏，可在 SC2 游戏内图像设置修改并保存。
2. **部署前先退出游戏**：执行 `tools\deploy_to_sc2.py` 覆盖 `E:\wfzw\StarCraft II\Maps\EliteEpoch` 或 `Mods\EliteEpoch.SC2Mod` 前，务必先退出正在运行的 `SC2_x64.exe`，避免文件句柄占用导致同步失败。
3. **存档与重复启动**：玩家存档与运行日志全部保存在 `.miyin-data/` 目录（不要随意删除）；若重复双击 `开始游戏.cmd` 时端口 `18820` 已被旧进程占用，请先关闭之前的本地桥窗口或直接使用已打开的浏览器页面。
4. **SC2 XML / Galaxy 二次开发红线**（详见 [docs/开发复盘与工作量.md](docs/开发复盘与工作量.md)）：
   - **严禁在自定义 `<CUnit>` 上使用 `parent=`**，自定义 `<CActorUnit>` / `<CModel>` / `<CActorBeamSimple>` 只允许继承暴雪 `default="1"` 模板（否则游戏内会变成黑白棋盘球）。
   - `EliteEpoch.galaxy` 必须严格遵守 **C89 声明规范**（局部变量放函数顶部、禁用 `++`/`--`/`switch`/`for(int)` 与嵌套 `UnitGroupLoopBegin`），改动后务必运行 `attach_maps.py` → `deploy_to_sc2.py` → `selftest.py`（会自动连接本地 CASC `natives.galaxy` 核验）。
5. **外部定制美术资产注意**：`Mods/EliteEpoch.SC2Mod/Assets/` 中包含借鉴自本地《帝国之翼皇家兵工厂》（`WoMRoyalGuards.SC2Mod`）等来源的克哈皇家卫队 `.m3`/`.dds` 文件，当前用于个人本地研究与体验；如需公开发布整合包，请确认相关定制模型与尤摩扬 Mod 的授权范围或替换为纯暴雪 CASC 原生资产。
6. **跨机 Git 同步与遗留工作清单**：6 个尤摩扬依赖 Mod 与 27 张 `umojan_maps/` 底图源码已直接纳入 Git 仓库（经 `.gitattributes` `binary` 保护 Windows 检出字节一致、无需安装 Git LFS），在家里 Windows 电脑直接 `git pull` / `git clone` 即可就绪、无需携带原压缩包；仅 `raw_maps/` 与构建产物 `Maps/EliteEpoch/` 不入库，按「快速开始」执行 `extract_casc_maps.py` → `attach_maps.py --vanilla-dir raw_maps --umojan-dir umojan_maps` → `deploy_to_sc2.py` 即可生成全部 35 张地图。完整待实测项与后续迭代规划见 [docs/开发复盘与工作量.md](docs/开发复盘与工作量.md)。
