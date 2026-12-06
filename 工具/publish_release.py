"""创建 GitHub Release v1.0 并上传汉化补丁 zip。

token 只从环境变量 GH_TOKEN 读取，不写入任何文件。
网络请求全部交给 curl 子进程（本机 Python 直连 HTTPS 会被代理拒绝）。
"""
import json
import os
import subprocess
import sys
import urllib.parse

TOKEN = os.environ.get('GH_TOKEN')
if not TOKEN:
    sys.exit('GH_TOKEN not set')

REPO = 'axml/one-day-of-an-insurance-agent-cn'
API = 'https://api.github.com'
HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.dirname(HERE)
ZIP = os.path.join(ARCHIVE, 'GitHub归档', 'OneDayOfAnInsuranceAgent_CN_Patch_v1.0.zip')
ASSET_NAME = 'OneDayOfAnInsuranceAgent_CN_Patch_v1.0.zip'


def curl(args, data=None):
    cmd = [
        'curl', '-sS', '--max-time', '180',
        '-H', 'Authorization: Bearer ' + TOKEN,
        '-H', 'Accept: application/vnd.github+json',
    ] + args
    r = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = r.stdout.decode('utf-8', 'replace')
    err = r.stderr.decode('utf-8', 'replace')
    if r.returncode != 0:
        raise RuntimeError('curl failed: ' + err.strip())
    return out


BODY = """## v1.0 · 简体中文汉化补丁

Steam 游戏 **One Day of an Insurance Agent**（保险代理人的一天，AppID 1593250）的非官方简体中文补丁。官方仅有 English / Russian，本补丁把**全部 597 条**游戏文本替换为简体中文，并经实机通关验收。

### 下载

- `OneDayOfAnInsuranceAgent_CN_Patch_v1.0.zip`（47.8 KB，简体中文汉化补丁包）：一键应用 / 还原脚本 + 二进制差异补丁 + 使用说明

### 安装

1. 通过 Steam 安装正版游戏，并**完全退出游戏**。
2. 解压 zip，双击 `★一键应用汉化补丁.bat`。
3. 脚本自动完成：备份原版 → 校验补丁 → 应用差异 → 校验生成结果 → 写回。
4. 看到「汉化完成」后从 Steam 启动游戏。

非默认安装路径：

```
★一键应用汉化补丁.bat "D:\\Games\\...\\One Day of an Insurance Agent_Data"
```

还原：双击 `★一键还原原版.bat`，或用 Steam「验证游戏文件完整性」。Steam 更新导致汉化失效时，重新运行一次安装脚本即可。

### 校验值（SHA256）

| 文件 | SHA256 |
|---|---|
| 原版 `resources.assets` | `ed29bb15cd6f88cd6ffcbd84ffeed17c275885054baa51cd349dacf3eb3a49b8` |
| 汉化版 `resources.assets` | `19326ec649204b8a344f4595c1ce49ffb6766e2d40e7219d826ed76e28d5e101` |
| `汉化补丁.ihp` | `0b85c3e682d89c5d7cfd140bbeadb651ed104769ad5ccbb31cbdf466ead43a75` |
| 本 zip | `9826646307c5597109d156ad472f6bd0212bb3cdb460ebae8366beba17eb0985` |

### 技术说明

- Unity 2020.1.10f1 / Mono x64；文本位于 `resources.assets` 中 I2 Localization 的 `I2Languages` 数据源，明文 UTF-8。
- **BepInEx 路线判死**：5.4.21 / 5.4.22 / 5.4.23.6 / 6.0.0-pre.2 均在 Doorstop 注入阶段崩溃（`0xc0000005`），连空插件也崩，与插件代码和安装目录权限无关。最终改为直接就地修改资源文件。
- 就地改写的三个坑：RU 字段后的 12 字节不是 padding，清零即崩；Unity 按字符串自身长度推进读指针，占位串必须刚好填满到尾部起点；第一版 key 正则写窄，静默漏翻 `TO_BE_CONTINUED` 等 5 条（v8 改为按记录结构扫描修复）。
- 译文遵循「原汁原文」，不为适配长度做任何删字 / 压缩 / 改写；个别超长条目从前一条借字节，一减一增，文件总长恒为 280,288 字节。
- 不需要改语言设置、不需要注入或第三方插件，游戏默认 English 槽直接显示中文。

完整项目说明见仓库 [README.md](https://github.com/axml/one-day-of-an-insurance-agent-cn#readme)，仓库内另有补丁生成工具与 597 条 EN/RU/中文对照表。

### 版权与免责

非官方玩家汉化，与游戏开发商 / 发行商无关。**下载包与仓库均不含任何游戏本体文件**，只有二进制差异补丁和应用脚本，使用前需自行持有 Steam 正版游戏。汉化文本仅供个人学习与非商业使用，原作文本版权归原权利人所有。
"""

payload = json.dumps({
    'tag_name': 'v1.0',
    'target_commitish': 'main',
    'name': 'v1.0 简体中文汉化补丁（597 条全量）',
    'body': BODY,
    'draft': False,
    'prerelease': False,
}, ensure_ascii=False).encode('utf-8')

REL_ID = os.environ.get('REL_ID')
if REL_ID:
    # Release 已创建，更新说明并补传 asset
    out = curl([API + '/repos/' + REPO + '/releases/' + REL_ID])
    rel = json.loads(out)
    patch = json.dumps({
        'name': 'v1.0 简体中文汉化补丁（597 条全量）',
        'body': BODY,
    }, ensure_ascii=False).encode('utf-8')
    curl(['-X', 'PATCH', '-H', 'Content-Type: application/json',
          '--data-binary', '@-',
          API + '/repos/' + REPO + '/releases/' + REL_ID], data=patch)
else:
    out = curl([
        '-X', 'POST',
        '-H', 'Content-Type: application/json',
        '--data-binary', '@-',
        API + '/repos/' + REPO + '/releases',
    ], data=payload)
    rel = json.loads(out)
if 'id' not in rel:
    sys.exit('create/fetch release failed: ' + out[:500])
rel_id = rel['id']
upload_url = rel['upload_url'].split('{')[0]
print('release_id =', rel_id)
print('release_url =', rel.get('html_url'))
print('tag =', rel.get('tag_name'))

with open(ZIP, 'rb') as f:
    zip_bytes = f.read()
print('zip bytes =', len(zip_bytes))

enc = urllib.parse.quote(ASSET_NAME)
out = curl([
    '-X', 'POST',
    '-H', 'Content-Type: application/zip',
    '--data-binary', '@-',
    upload_url + '?name=' + enc,
], data=zip_bytes)
asset = json.loads(out)
if 'browser_download_url' not in asset:
    sys.exit('upload asset failed: ' + out[:500])
print('asset_name =', asset.get('name'))
print('asset_size =', asset.get('size'))
print('download_url =', asset.get('browser_download_url'))
