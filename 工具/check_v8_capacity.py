# -*- coding: utf-8 -*-
"""检查 597 条记录的译文覆盖与容量，为 v8 补丁做准备。"""
import struct, json, re

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天\工具'
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets.orig"
zh = json.load(open(BASE + r'\zh_translations.json', encoding='utf-8'))
d = open(SRC, 'rb').read()
N = len(d)


def al(n):
    return (n + 3) & ~3


def rs(pos):
    if pos + 4 > N:
        return None, pos
    n = struct.unpack_from('<I', d, pos)[0]
    if n > 20000 or pos + 4 + n > N:
        return None, pos
    try:
        s = d[pos + 4:pos + 4 + n].decode('utf-8')
    except UnicodeDecodeError:
        return None, pos
    return s, pos + 4 + al(n)


def ok_key(k):
    return bool(k) and len(k) <= 120 and all(32 <= ord(c) < 127 for c in k)


def pr(s):
    return 1.0 if not s else sum(1 for c in s if c.isprintable() or c in '\r\n\t') / len(s)


first = d.find(b'1/0010/0010')
pos = next(c for c in range(first - 4, first - 16, -1)
           if struct.unpack_from('<I', d, c)[0] == 11 and d[c + 4:c + 15] == b'1/0010/0010')
recs = []
while pos < N:
    key, p1 = rs(pos)
    if key is None or not ok_key(key):
        pos += 1
        continue
    if p1 + 12 > N:
        break
    if struct.unpack_from('<I', d, p1)[0] != 0 or struct.unpack_from('<I', d, p1 + 4)[0] != 2:
        pos += 1
        continue
    en, p2 = rs(p1 + 8)
    if en is None or pr(en) < 0.9:
        pos += 1
        continue
    ru, p3 = rs(p2)
    if ru is None or pr(ru) < 0.9:
        pos += 1
        continue
    if p3 + 12 > N or struct.unpack_from('<I', d, p3)[0] > 20:
        pos += 1
        continue
    recs.append((key, pos, p1 + 8, p3, en))
    pos = p3 + 12

print('records', len(recs))
missing = [r for r in recs if r[0] not in zh]
print('missing translations:', len(missing))
for k, s, a, t, en in missing:
    print('   ', hex(s), repr(k), '| EN:', repr(en[:150]))

empty = [r for r in recs if r[0] in zh and not zh[r[0]]]
print('empty translations:', len(empty), [r[0] for r in empty])

need_borrow = []
for k, s, a, t, en in recs:
    v = zh.get(k, '')
    if not v:
        continue
    zb = v.encode('utf-8')
    spare = (t - a) - 4 - al(len(zb)) - 4
    if spare < 0:
        need_borrow.append((k, -spare, t - a, len(zb)))
print('need borrow:', need_borrow)
