# -*- coding: utf-8 -*-
"""生成二进制差异补丁（原版 resources.assets -> 汉化版）。

格式：magic 'IHANHUA1'(8B) + count(u32 LE) + [offset(u32), len(u32), data]...
只记录差异区间，不含任何游戏原文件内容。
"""
import struct, os, hashlib

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天'
ORIG = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets.orig"
ZH = os.path.join(BASE, 'resources_zh.assets')
OUT = os.path.join(BASE, '汉化补丁.ihp')

a = open(ORIG, 'rb').read()
b = open(ZH, 'rb').read()
assert len(a) == len(b), (len(a), len(b))

ranges = []
i = 0
n = len(a)
while i < n:
    if a[i] == b[i]:
        i += 1
        continue
    j = i
    while j < n and a[j] != b[j]:
        j += 1
    ranges.append((i, j - i, b[i:j]))
    i = j

out = bytearray(b'IHANHUA1')
out += struct.pack('<I', len(ranges))
for off, ln, data in ranges:
    out += struct.pack('<II', off, ln) + data
open(OUT, 'wb').write(out)

print('diff ranges:', len(ranges))
print('changed bytes:', sum(x[1] for x in ranges))
print('patch size:', len(out), 'bytes')
print('orig sha256:', hashlib.sha256(a).hexdigest())
print('zh   sha256:', hashlib.sha256(b).hexdigest())
print('patch sha256:', hashlib.sha256(bytes(out)).hexdigest())
print('wrote', OUT)
