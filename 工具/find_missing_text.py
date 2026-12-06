# -*- coding: utf-8 -*-
"""全盘定位通关结尾那段英文的存储位置。
扫描游戏目录下所有文件，查 ASCII / UTF-8 / UTF-16LE / .NET #US 堆形式。
"""
import os, re, sys

GAME = r'C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64'
NEEDLES = [
    b"You've reached the end of the Early Access version",
    b"You've reached the end",
    b"Early Access version",
    b"please write them",
    b"contact us via email",
    b"Thanks!",
]

# 需要排除的大文件（贴图/音频资源，命中概率低且慢）
SKIP_EXT = {'.ress', '.resS', '.png', '.jpg', '.wav', '.mp3', '.ogg', '.mp4'}


def find_all(data, needle):
    out = []
    i = data.find(needle)
    while i >= 0:
        out.append(i)
        i = data.find(needle, i + 1)
    return out


results = []
for root, dirs, files in os.walk(GAME):
    for fn in files:
        p = os.path.join(root, fn)
        try:
            size = os.path.getsize(p)
        except OSError:
            continue
        if size > 200 * 1024 * 1024:
            continue
        try:
            with open(p, 'rb') as f:
                data = f.read()
        except OSError:
            continue
        for needle in NEEDLES:
            hits = find_all(data, needle)
            if hits:
                results.append((p, needle.decode(), [hex(x) for x in hits[:10]]))
        # UTF-16LE 形式
        for needle in NEEDLES[:3]:
            u = needle.decode().encode('utf-16-le')
            hits = find_all(data, u)
            if hits:
                results.append((p, 'UTF16LE:' + needle.decode(), [hex(x) for x in hits[:10]]))

for r in results:
    print(r[0])
    print('   ', r[1], r[2])
print('--- total matches:', len(results))

# 另外：在 resources.assets 里找所有含 "Early Access" 的上下文，
# 以及检查我们的译文表里是否存在相关 key
print('\n=== resources.assets 上下文 ===')
p = os.path.join(GAME, r'One Day of an Insurance Agent_Data\resources.assets')
d = open(p, 'rb').read()
for kw in [b'Early Access', b'end of the', b'Thanks!', b'contact us']:
    for m in re.finditer(re.escape(kw), d):
        s = max(0, m.start() - 80)
        print(kw.decode(), hex(m.start()), repr(d[s:m.start() + 160]))
