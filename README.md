# One Day of an Insurance Agent 简体中文汉化

Steam 游戏 [One Day of an Insurance Agent](https://store.steampowered.com/app/1593250/)（保险代理人的一天）的简体中文补丁。
游戏官方版本只有 English / Russian 两种语言，本补丁把**全部 597 条**游戏文本替换为简体中文。

> 状态：**v1.0 已完成并经实机通关验收**（2026-12-06）。

---

## 一、项目情况

| 项目 | 内容 |
|---|---|
| 游戏 | One Day of an Insurance Agent / 保险代理人的一天 |
| Steam AppID | 1593250 |
| 开发商 | Games For Girls |
| 引擎 | Unity 2020.1.10f1，Mono，Windows x64 |
| 本地化插件 | I2 Localization（`I2Languages` 数据源） |
| 文本位置 | `One Day of an Insurance Agent_Data/resources.assets`，280,288 字节 |
| 原始语言 | English + Russian（每个 Term 两个语言槽） |
| 汉化条目 | **597 条**，全部翻译，0 漏翻 |
| 补丁形式 | 二进制差异补丁 + 一键应用脚本（**不含游戏本体文件**） |
| 是否需要改语言设置 | 不需要，游戏默认 English 槽直接显示中文 |
| 是否需要注入 / 插件 | 不需要，纯资源文件修改 |

### 汉化范围

- 全部剧情对白、章节标题、菜单与按钮
- 小游戏提示与说明、角色显示名
- 法律/数据收集说明、加载提示
- 通关结尾的「Early Access 版本结束」说明（v8 补翻）

译文遵循「原汁原文」原则：**不为适配长度做任何删字、压缩或改写**。字数装不下时改技术方案（分区借用空间），不动译文。

---

## 二、下载与安装

### 下载

在 **Releases** 页面下载 `OneDayOfAnInsuranceAgent_CN_Patch_v1.0.zip`，解压后得到：

```
★一键应用汉化补丁.bat      双击运行
★一键应用汉化补丁.ps1      实际逻辑（Windows 自带 PowerShell，无需 Python）
★一键还原原版.bat          还原用
汉化补丁.ihp              二进制差异补丁（190,485 字节）
使用说明.txt
校验值.txt
```

### 安装

1. 确认已通过 Steam 安装正版游戏，并**完全退出游戏**。
2. 双击 `★一键应用汉化补丁.bat`。
3. 脚本自动完成：备份原版 → 校验补丁完整性 → 应用差异 → 校验生成结果 → 写回。
4. 看到「汉化完成」后从 Steam 启动游戏。

非默认安装路径可把 Data 目录作为参数传入：

```
★一键应用汉化补丁.bat "D:\Games\...\One Day of an Insurance Agent_Data"
```

### 还原

双击 `★一键还原原版.bat`，或直接在 Steam 里「验证游戏文件完整性」。

### Steam 更新后

Steam 校验或更新会覆盖 `resources.assets` 导致汉化失效，重新运行一次安装脚本即可（脚本会识别当前状态，已是汉化版时不会重复应用）。

---

## 三、校验值

| 文件 | SHA256 |
|---|---|
| 原版 `resources.assets` | `ed29bb15cd6f88cd6ffcbd84ffeed17c275885054baa51cd349dacf3eb3a49b8` |
| 汉化版 `resources.assets` | `19326ec649204b8a344f4595c1ce49ffb6766e2d40e7219d826ed76e28d5e101` |
| `汉化补丁.ihp` | `0b85c3e682d89c5d7cfd140bbeadb651ed104769ad5ccbb31cbdf466ead43a75` |

应用脚本在写回前会做 SHA256 校验，任何不匹配都会中止且不会破坏游戏文件。

---

## 四、技术方案

### 为什么不用 BepInEx 插件

最初计划是 BepInEx 运行时 hook `LocalizationManager.GetTranslation` 并动态替换中文字体（不改动原文件）。实测 BepInEx 5.4.21 / 5.4.22 / 5.4.23.6 / 6.0.0-pre.2 **全部**在 Doorstop 注入阶段崩溃（`0xc0000005`），连空插件也崩，且与 Program Files 权限无关。该路线判死，改为直接修改资源文件。

### I2 记录结构

`resources.assets` 中每个 Term 的序列化布局：

```
[key string] [int 0] [int 语言数=2] [EN string] [RU string] [12 字节尾部]
string = 4 字节小端长度 + UTF-8 数据 + 补零到 4 字节对齐
```

### 三个关键坑（都是实机崩溃换来的）

1. **RU 后的 12 字节不是 padding**：592 条为 `02 00 00 00` + 8 个零，另有 `07 00 00 00 LOADING`。清零即导致启动崩溃。
2. **读指针必须精确落在尾部**：Unity 按字符串自身长度推进读指针。写完 EN 中文后，RU 槽（占位串）必须刚好填满到原 12 字节尾部起点，中间补零会让后续所有字段错位崩溃。原版本身存在 RU 为空的条目，所以「RU 空」不是问题，「读指针错位」才是。
3. **key 正则不能靠猜格式**：第一版用正则筛 key，静默漏掉了 `TO_BE_CONTINUED`、`LOADING`、`-`、`Character/KidOnRollerblades 1/2` 共 5 条（用户实机通关时才发现结尾仍是英文）。最终改为以**记录结构**为主判据（f0=0 / 语言数=2 / 两个可打印字符串 / 尾部首 int ≤ 20），key 只做可打印性检查，扫出完整 597 条。

### 空间不足的处理

中文译文可能比英文长。脚本保证文件总长不变：EN 写中文，RU 写填满剩余空间的占位串；个别条目仍超长时，**从前面有余量的记录借字节**（一减一增，总和为 0，后续记录绝对偏移完全复原）。v1.0 共两处借用：`Minigames/Test/STR_OBJECT_FOUND` ← `Minigames/STR_TIP_SUDOKU`（4B）、`-` ← `StartingScreen/GAME_TITLE`（4B）。

`FONT_MAIN` / `IMG_LANG_ICON` 是字体与图标资源名（值为 `UbuntuMedium SDF` / `EN` / `RU`），不是文本，作为间隙原样保留。

---

## 五、仓库内容

```
README.md                       项目说明（本文件）
发布包/                         Release 下载包的内容
工具/
  patch_assets_v8.py            v1.0 补丁生成脚本（当前版）
  make_diff_patch.py            二进制差异补丁生成
  scan_all_records.py          宽松 I2 记录扫描
  check_v8_capacity.py         译文覆盖/容量检查
  add_missing_translations.py   漏翻条目补译
  find_missing_text.py          定位未翻译文本
  verify_and_export.py          回读验收 + 导出对照表
  publish_release.py            GitHub Release 发布脚本（token 从环境变量读取）
  patch_assets_v7.py            历史版本（已被 v8 取代）
  zh_translations.json          598 条译文表（含 1 个历史占位 key）
  InsuranceAgent_full_terms_597.csv   597 条 EN/RU/中文对照表
实机截图/                       标题画面、章节弹窗、v8 验收截图
```

工具脚本默认读取游戏安装目录下的 `resources.assets.orig`（首次安装时由脚本自动备份），重新生成补丁时需要该原版备份。

---

## 六、版本记录

| 版本 | 说明 |
|---|---|
| v1.0 (2026-12-06) | 597 条全量汉化；补翻通关结尾等 5 条；二进制差异补丁发布；实机通关验收通过 |

---

## 七、版权与免责

- 本补丁是**非官方玩家汉化**，与游戏开发商 / 发行商无关。
- 仓库与下载包**不包含任何游戏本体文件**，只有二进制差异补丁和应用脚本；使用前需自行持有 Steam 正版游戏。
- 汉化文本仅用于个人学习与非商业使用，原作文本版权归原权利人所有。
- 补丁会修改游戏目录下的 `resources.assets`，脚本会自动备份为 `resources.assets.orig`；如出现任何问题可一键还原或用 Steam 校验恢复。
