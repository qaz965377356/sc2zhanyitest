# 《精锐纪元》（EliteEpoch v0.3.1）

《精锐纪元》是一款面向 **星际争霸 II（5.0.17+）** 与 **弥音启动器（Companion v1 / format 3）** 的《杀戮尖塔》风格 **泰伦皇家精锐远征肉鸽战役 MOD**。

---

## 核心玩法与特性

1. **8 层 × 3 泳道爬塔星图（22 节点）**：
   - 包含常规战区、高危精英、遗物密匣、黑市商店、整备营地、8 种高抉择战术事件与终极 Boss。
   - **同一轮远征绝不重复关卡**，每张战斗地图均会从池中随机挂载 **战场 BUFF（8 种）** 与 **战区机制（10 种通用机制 + 16 种特色地图专属机制）**。
2. **18 张跨三大战役纯净底图 + 全泰伦远征换装**：
   - **自由之翼 × 10**：《亡命之徒》《大撤离》《大爆发》《恶魔游乐场》《零点行动》《火车大劫案》《强行夺取》《挖宝行动》《媒体轰炸》《地狱之门》
   - **虫群之心 × 4**：《收割悲鸣》《拦截信使》《幕后真凶》《最终审判》
   - **虚空之遗 × 4**：《为了艾尔》《埃蒙之触》《天空之盾》《战火兄弟》
   - 所有底图均由 `tools/extract_casc_maps.py` 从本地 SC2 `CASC` 离线提取，**0 第三方 MOD 依赖**；虫心与虚空关卡自动将开局英雄（`EE_TerranCommander`，带穿透弹 `T` 技能与完整激光束特效）、基地、农民与部队全面替换为泰伦体系。
3. **克哈皇家卫队精锐军团 & 蒙斯克式升星**：
   - 专属空降建筑「皇家精锐征召站」（`EE_EliteHub`）可征召 **9 种克哈皇家精锐**：战狼卫队、壁垒卫士、塞塔皇家急救队、普罗米修斯连队、冲击分队、布瓦克连队、天空之怒、夜狼中队、奥古斯特格勒的骄傲（结合暴雪 CASC 蒙斯克模型与 40 个克哈皇家卫队 `.m3/.dds` 资产）。
   - 采用 **`1000 / 2600 / 5200` XP 三星晋升曲线**（★ 老兵 → ★★ 精英 → ★★★ 皇家王牌）与 **14 码战场共享经验**；仅在 3★ 皇家王牌给予 `+1` 护甲，防止前期滚雪球与多源护甲过度膨胀。
4. **统一全池肉鸽构筑（1 次刷新刷新全部 3 池）**：
   - 星图每推进 1 步获得 **`+1` 次统一免费刷新**（也可花费军费手动全池刷新），一次性刷新全部三大补给池：
     - **精锐招募池**（9 种克哈皇家精锐解锁，默认解锁战狼卫队）
     - **精锐天赋池**（27 项兵种专属词条 + 6 项通用精锐战法）
     - **常规军团科技池**（6 项自由之翼原版军械库 + 6 项休伯利安实验室 + 6 项《精锐纪元》特别机制）
   - 另配有 **16 件肉鸽遗物**（遗物 3 选 1 / 商店购买）与 **4 项战区高风险契约**。
5. **轻量直连、全屏窗口与真胜负回传**：
   - 移除沉重的 Archipelago 多世界服务器，采用 Python 本地控制桥 + `sc2api` Protobuf 直连拉起，自动读取本机 `Variables.txt` 以 **无边框窗口全屏（`displaymode=1`）或独占全屏（`2`）** 启动，支持正常边缘滚屏与锁鼠。
   - 通过 **三层防误退机制**（全 18 图 `EndCampaignMission` 真胜负挂钩 + 隐藏主目标锚点 + `MissionOutcome` 轮询）彻底消除阶段性目标清空时的 SC2API 虚假 `Victory` 误退。

---

## 目录结构

- `metadata.json` / `package.json`：弥音启动器 Companion v1（`format: 3`）清单
- `Mods/EliteEpoch.SC2Mod/`：纯文本文件夹式 SC2Mod（XML 数据 + `EliteEpoch.galaxy` 引擎 + `Assets/` 下 40 个克哈 `.m3/.dds`）
- `Maps/EliteEpoch/`：独立注入 `EliteEpoch.SC2Mod` 依赖与脚本钩子的 18 张单文件 MPQ 战役地图
- `raw_maps/`：从本机 SC2 `CASC` 离线提取的 18 张纯净暴雪原版底图
- `launcher/server/`：Python 本地控制桥（HTTP REST + SC2 Protobuf 直连 + 状态机/星图/存档管理）
- `launcher/ui/dist/`：零构建依赖的深色星际战术风 Web 控制台（`index.html` / `app.css` / `app.js`）
- `tools/`：离线提图、克哈资产导入、MPQ 打包挂载、本地部署、弥音发版打包、自动化门禁自检
- `docs/开发复盘与工作量.md`：研发工作量统计、16 个底层大坑复盘与注意事项
- `.miyin-data/`：运行期存档与日志（覆盖更新不丢档）

---

## 快速开始

> 下述命令在 **Windows PowerShell 5.1** 中执行多步串联时请使用分号 `;` 检查 `$LASTEXITCODE`，**不要使用 `&&`**。

1. （首次或重提底图时）从本机 SC2 `CASC` 离线提取 18 张纯净原版底图：
   ```powershell
   Runtime\Python\python.exe -B tools\extract_casc_maps.py --sc2-root "E:\wfzw\StarCraft II"
   ```
2. （可选）从《帝国之翼皇家兵工厂》重新导入克哈 `.m3/.dds` 资产并校验贴图闭包：
   ```powershell
   Runtime\Python\python.exe -B tools\import_korhal_assets.py
   ```
3. 为 18 张纯净底图挂载 `EliteEpoch.SC2Mod`、打入英雄/胜负钩子并打包为标准 MPQ：
   ```powershell
   Runtime\Python\python.exe -B tools\attach_maps.py --vanilla-dir raw_maps
   ```
4. 部署 MOD 与 18 张地图到本机 SC2 安装目录（部署前请先关闭运行中的 SC2 客户端）：
   ```powershell
   Runtime\Python\python.exe -B tools\deploy_to_sc2.py --sc2-root "E:\wfzw\StarCraft II"
   ```
5. 运行端到端自动化校验门禁（`XML` / `natives.galaxy` 签名 / 18 关 MPQ / HTTP 接口）：
   ```powershell
   Runtime\Python\python.exe -B tools\selftest.py
   ```
6. 双击 `开始游戏.cmd`（或通过弥音启动器加载）打开控制面板 `http://127.0.0.1:18820/` → 在星图选择关卡并点击「启动出击」即可开战。

---

## 使用与开发注意事项

1. **显示模式与边缘滚屏**：启动器会自动读取 `我的文档\StarCraft II\Variables.txt` 中的 `displaymode`（默认 `1` 无边框窗口全屏，支持 `2` 独占全屏；严禁强制 `-displayMode 0` 小窗）。若需切换独占全屏，可在 SC2 游戏内图像设置修改并保存。
2. **部署前先退出游戏**：执行 `tools\deploy_to_sc2.py` 覆盖 `E:\wfzw\StarCraft II\Maps\EliteEpoch` 或 `Mods\EliteEpoch.SC2Mod` 前，务必先退出正在运行的 `SC2_x64.exe`，避免文件句柄占用导致同步失败。
3. **存档与重复启动**：玩家存档与运行日志全部保存在 `.miyin-data/` 目录（不要随意删除）；若重复双击 `开始游戏.cmd` 时端口 `18820` 已被旧进程占用，请先关闭之前的本地桥窗口或直接使用已打开的浏览器页面。
4. **SC2 XML / Galaxy 二次开发红线**（详见 [docs/开发复盘与工作量.md](file:///c:/Users/Administrator/.gemini/antigravity/scratch/elite-epoch/docs/%E5%BC%80%E5%8F%91%E5%A4%8D%E7%9B%98%E4%B8%8E%E5%B7%A5%E4%BD%9C%E9%87%8F.md)）：
   - **严禁在自定义 `<CUnit>` 上使用 `parent=`**，自定义 `<CActorUnit>` / `<CModel>` / `<CActorBeamSimple>` 只允许继承暴雪 `default="1"` 模板（否则游戏内会变成黑白棋盘球）。
   - `EliteEpoch.galaxy` 必须严格遵守 **C89 声明规范**（局部变量放函数顶部、禁用 `++`/`--`/`switch`/`for(int)` 与嵌套 `UnitGroupLoopBegin`），改动后务必运行 `attach_maps.py` → `deploy_to_sc2.py` → `selftest.py`（会自动连接本地 CASC `natives.galaxy` 核验）。
5. **外部定制美术资产注意**：`Mods/EliteEpoch.SC2Mod/Assets/` 中包含 40 个借鉴自本地《帝国之翼皇家兵工厂》（`WoMRoyalGuards.SC2Mod`）的克哈皇家卫队 `.m3`/`.dds` 文件，当前用于个人本地研究与体验；如需公开发布整合包，请确认相关定制模型的授权范围或替换为纯暴雪 CASC 原生资产。
