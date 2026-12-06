# -*- coding: utf-8 -*-
"""宽松扫描 resources.assets 中全部 I2 记录，找出被严格正则漏掉的 key。"""
import struct, re

SRC = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets.orig"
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
    if not k or len(k) > 120:
        return False
    return all(32 <= ord(c) < 127 for c in k)


def pr(s):
    return 1.0 if not s else sum(1 for c in s if c.isprintable() or c in '\r\n\t') / len(s)


first = d.find(b'1/0010/0010')
pos = next(c for c in range(first - 4, first - 16, -1)
           if struct.unpack_from('<I', d, c)[0] == 11 and d[c + 4:c + 15] == b'1/0010/0010')

recs = []
gaps = []
prev_end = pos
while pos < N:
    key, p1 = rs(pos)
    if key is None or not ok_key(key):
        pos += 1
        continue
    if p1 + 12 > N:
        break
    f0 = struct.unpack_from('<I', d, p1)[0]
    lc = struct.unpack_from('<I', d, p1 + 4)[0]
    if f0 != 0 or lc != 2:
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
    if p3 + 12 > N:
        pos += 1
        continue
    tail0 = struct.unpack_from('<I', d, p3)[0]
    if tail0 > 20:
        pos += 1
        continue
    if pos > prev_end:
        gaps.append((prev_end, pos, d[prev_end:pos]))
    recs.append({'key': key, 'start': pos, 'area': p1 + 8, 'tail': p3,
                 'en_len': len(en.encode('utf-8')), 'ru_len': len(ru.encode('utf-8')),
                 'en': en, 'ru': ru})
    pos = p3 + 12
    prev_end = pos

print('total records:', len(recs))
print('gaps:', len(gaps), 'total gap bytes:', sum(b - a for a, b, _ in gaps))
for a, b, g in gaps[:20]:
    print('  GAP', hex(a), hex(b), b - a, repr(g[:80]))
print('trailing', hex(prev_end), hex(N), N - prev_end, repr(d[prev_end:prev_end + 80]))

# 与严格正则对比，列出漏掉的 key
STRICT = re.compile(r'^(?:\d+/\d+[\w/]*|STR_[A-Z0-9_]+|[A-Za-z][A-Za-z0-9 ]*(?:/[A-Za-z0-9_/]+)*)$')
missed = [r for r in recs if not STRICT.match(r['key'])]
print('\nMISSED by strict regex:', len(missed))
for r in missed:
    print('  ', hex(r['start']), repr(r['key']), '| EN:', repr(r['en'][:120]))
