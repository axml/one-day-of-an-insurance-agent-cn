# -*- coding: utf-8 -*-
"""就地汉化 v7（历史版本，已由 v8 取代）。

v7 用严格 key 正则只解析出 593 条，漏掉了 5 条 key 带空格/下划线/纯符号的条目
（TO_BE_CONTINUED 通关文本、LOADING、'-'、Character/KidOnRollerblades 1/2），
用户实机反馈通关结尾未翻译。最终版请用 patch_assets_v8.py。

综合口径：
- 逐条重建 I2 记录区，总文件长度保持不变
- [key + int + lang_count] 与 [12-byte tail] 逐字节保留
- EN = 中文原汁原文；RU = 填满剩余空间的非空占位串（ru_len 可为 0，原版存在 RU=0 的条目）
- 唯一超长条目 Minigames/Test/STR_OBJECT_FOUND 由前一条 STR_TIP_SUDOKU
  借 4 字节 RU 空间，两者一减一增，后续记录绝对偏移完全复原
"""
import struct, json, os, re

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天\过程文件'
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets.orig"
OUT = os.path.join(BASE, 'resources_zh.assets')
zh = json.load(open(os.path.join(BASE, 'zh_translations.json'), encoding='utf-8'))

KEY = re.compile(r'^(?:\d+/\d+[\w/]*|STR_[A-Z0-9_]+|[A-Za-z][A-Za-z0-9 ]*(?:/[A-Za-z0-9_/]+)*)$')


def al(n):
    return (n + 3) & ~3


orig = open(SRC, 'rb').read()
N = len(orig)


def rs(pos):
    if pos + 4 > N:
        return None, pos
    n = struct.unpack_from('<I', orig, pos)[0]
    if n > 20000 or pos + 4 + n > N:
        return None, pos
    try:
        s = orig[pos + 4:pos + 4 + n].decode('utf-8')
    except UnicodeDecodeError:
        return None, pos
    return s, pos + 4 + al(n)


def pr(s):
    return 1.0 if not s else sum(1 for c in s if c.isprintable() or c in '\r\n\t') / len(s)


first = orig.find(b'1/0010/0010')
key_start = next(c for c in range(first - 4, first - 16, -1)
                 if struct.unpack_from('<I', orig, c)[0] == 11 and orig[c + 4:c + 15] == b'1/0010/0010')

recs = []
pos = key_start
while pos < N:
    key, p1 = rs(pos)
    if key is None or not KEY.match(key or ''):
        pos += 1
        continue
    if p1 + 12 > N:
        break
    if struct.unpack_from('<I', orig, p1 + 4)[0] != 2:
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
    recs.append({'key': key, 'key_start': pos, 'area_start': p1 + 8, 'tail_start': p3})
    pos = p3 + 12

last_end = recs[-1]['tail_start'] + 12

# 借用方案
DONOR = 'Minigames/STR_TIP_SUDOKU'
BORROWER = 'Minigames/Test/STR_OBJECT_FOUND'
delta = {DONOR: -4, BORROWER: +4}
assert any(r['key'] == DONOR for r in recs) and any(r['key'] == BORROWER for r in recs)

out = bytearray(orig[:key_start])
cursor = key_start
stat = {'translated': 0, 'skipped': 0, 'untranslated': 0}
for r in recs:
    k = r['key']
    # 严格解析器在部分记录间跳过的字节必须原样保留
    out += orig[cursor:r['key_start']]
    head = orig[r['key_start']:r['area_start']]
    tail = orig[r['tail_start']:r['tail_start'] + 12]
    area_len = r['tail_start'] - r['area_start'] + delta.get(k, 0)
    if k not in zh or not zh[k]:
        area = orig[r['area_start']:r['tail_start']]
        stat['untranslated'] += 1
    else:
        zb = zh[k].encode('utf-8')
        en_pad = al(len(zb))
        ru_len = area_len - 4 - en_pad - 4
        if ru_len < 0:
            raise SystemExit('still overflow: %s need %d' % (k, -ru_len))
        area = struct.pack('<I', len(zb)) + zb + b'\x00' * (en_pad - len(zb))
        area += struct.pack('<I', ru_len)
        if ru_len:
            area += b'.' * ru_len
        assert len(area) == area_len, (k, len(area), area_len)
        stat['translated'] += 1
    out += head + area + tail
    cursor = r['tail_start'] + 12

out += orig[cursor:]
assert len(out) == N, (len(out), N)
open(OUT, 'wb').write(out)
print('recs', len(recs), stat, 'wrote', OUT, len(out))

# 回读：严格解析输出，确认条目数、译文、尾部
res = bytes(out)


def rrs(pos):
    if pos + 4 > N:
        return None, pos
    n = struct.unpack_from('<I', res, pos)[0]
    if n > 20000 or pos + 4 + n > N:
        return None, pos
    try:
        s = res[pos + 4:pos + 4 + n].decode('utf-8')
    except UnicodeDecodeError:
        return None, pos
    return s, pos + 4 + al(n)


pos = key_start
n_rec = 0
bad = []
while pos < N:
    key, p1 = rrs(pos)
    if key is None or not KEY.match(key or ''):
        pos += 1
        continue
    if p1 + 12 > N:
        break
    if struct.unpack_from('<I', res, p1 + 4)[0] != 2:
        pos += 1
        continue
    en, p2 = rrs(p1 + 8)
    if en is None or pr(en) < 0.9:
        pos += 1
        continue
    ru, p3 = rrs(p2)
    if ru is None or pr(ru) < 0.9:
        pos += 1
        continue
    if key in zh and zh[key] and en != zh[key]:
        bad.append((key, en[:30], zh[key][:30]))
    n_rec += 1
    pos = p3 + 12

print('readback records', n_rec, 'bad', len(bad))
for b in bad[:10]:
    print('BAD', b)
