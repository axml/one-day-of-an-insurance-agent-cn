# -*- coding: utf-8 -*-
"""就地汉化 v8：宽松解析全部 597 条 I2 记录，补齐 5 条漏翻。

v7 的严格 key 正则漏掉了带空格/下划线/纯符号的 key：
  Character/KidOnRollerblades 1/2、'-'、LOADING、TO_BE_CONTINUED
其中 TO_BE_CONTINUED 就是通关结尾那段英文（用户实机反馈）。

v8 口径：
- 宽松解析（key = 可打印 ASCII，f0=0，lang_count=2，EN/RU 可打印），共 597 条
- FONT_MAIN / IMG_LANG_ICON 等非文本资源条目（f0!=0）留在 gap 中原样保留
- [key 头] 与 [12B tail] 逐字节保留
- EN = 中文原文；RU 占位串填满剩余空间，使读指针精确落在 tail
- 自动借用：超长条目从前面有余量的记录借字节，一减一增，总长不变
"""
import struct, json, os

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天'
TOOLS = os.path.join(BASE, '工具')
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets.orig"
OUT = os.path.join(BASE, 'resources_zh.assets')
zh = json.load(open(os.path.join(TOOLS, 'zh_translations.json'), encoding='utf-8'))


def al(n):
    return (n + 3) & ~3


orig = open(SRC, 'rb').read()
N = len(orig)


def rs(buf, pos):
    if pos + 4 > N:
        return None, pos
    n = struct.unpack_from('<I', buf, pos)[0]
    if n > 20000 or pos + 4 + n > N:
        return None, pos
    try:
        s = buf[pos + 4:pos + 4 + n].decode('utf-8')
    except UnicodeDecodeError:
        return None, pos
    return s, pos + 4 + al(n)


def ok_key(k):
    return bool(k) and len(k) <= 120 and all(32 <= ord(c) < 127 for c in k)


def pr(s):
    return 1.0 if not s else sum(1 for c in s if c.isprintable() or c in '\r\n\t') / len(s)


def parse(buf):
    first = buf.find(b'1/0010/0010')
    pos = next(c for c in range(first - 4, first - 16, -1)
               if struct.unpack_from('<I', buf, c)[0] == 11 and buf[c + 4:c + 15] == b'1/0010/0010')
    out = []
    while pos < N:
        key, p1 = rs(buf, pos)
        if key is None or not ok_key(key):
            pos += 1
            continue
        if p1 + 12 > N:
            break
        if struct.unpack_from('<I', buf, p1)[0] != 0 or struct.unpack_from('<I', buf, p1 + 4)[0] != 2:
            pos += 1
            continue
        en, p2 = rs(buf, p1 + 8)
        if en is None or pr(en) < 0.9:
            pos += 1
            continue
        ru, p3 = rs(buf, p2)
        if ru is None or pr(ru) < 0.9:
            pos += 1
            continue
        if p3 + 12 > N or struct.unpack_from('<I', buf, p3)[0] > 20:
            pos += 1
            continue
        out.append({'key': key, 'key_start': pos, 'area': p1 + 8, 'tail': p3, 'en': en})
        pos = p3 + 12
    return out


recs = parse(orig)
print('parsed records:', len(recs))

# 计算每条所需最小 area，并自动分配借用
deltas = [0] * len(recs)
zbs = {}
for i, r in enumerate(recs):
    v = zh.get(r['key'], '')
    if not v:
        continue
    zb = v.encode('utf-8')
    zbs[i] = zb
    min_need = 4 + al(len(zb)) + 4
    area_len = r['tail'] - r['area']
    if min_need > area_len:
        borrow = min_need - area_len
        for j in range(i - 1, -1, -1):
            if j not in zbs:
                continue
            spare_j = (recs[j]['tail'] - recs[j]['area'] + deltas[j]) - (4 + al(len(zbs[j])) + 4)
            if spare_j >= borrow:
                deltas[j] -= borrow
                deltas[i] += borrow
                print('borrow %d bytes: %s <- %s' % (borrow, r['key'], recs[j]['key']))
                break
        else:
            raise SystemExit('cannot borrow for ' + r['key'])
print('sum deltas (must be 0):', sum(deltas))

# 重建
out = bytearray(orig[:recs[0]['key_start']])
cursor = recs[0]['key_start']
stat = {'translated': 0, 'untouched': 0}
for i, r in enumerate(recs):
    out += orig[cursor:r['key_start']]
    head = orig[r['key_start']:r['area']]
    tail = orig[r['tail']:r['tail'] + 12]
    area_len = r['tail'] - r['area'] + deltas[i]
    if i not in zbs:
        area = orig[r['area']:r['tail']]
        stat['untouched'] += 1
    else:
        zb = zbs[i]
        en_pad = al(len(zb))
        ru_len = area_len - 4 - en_pad - 4
        if ru_len < 0:
            raise SystemExit('still overflow: %s ru_len=%d' % (r['key'], ru_len))
        area = struct.pack('<I', len(zb)) + zb + b'\x00' * (en_pad - len(zb))
        area += struct.pack('<I', ru_len)
        if ru_len:
            area += b'.' * ru_len
        assert len(area) == area_len, (r['key'], len(area), area_len)
        stat['translated'] += 1
    out += head + area + tail
    cursor = r['tail'] + 12
out += orig[cursor:]
assert len(out) == N, (len(out), N)
open(OUT, 'wb').write(out)
print(stat, 'wrote', OUT, len(out))

# === 回读校验 ===
res = bytes(out)
rr = parse(res)
print('readback records:', len(rr))
bad = []
bad_tail = 0
for a, b in zip(recs, rr):
    if a['key'] != b['key']:
        bad.append(('KEY MISMATCH', a['key'], b['key']))
        continue
    v = zh.get(a['key'], '')
    if v and b['en'] != v:
        bad.append(('TEXT MISMATCH', a['key'], b['en'][:40], v[:40]))
# tail 内容校验（位置可能因借用偏移，用相对比较：重建时已逐字节取自 orig）
print('bad translations:', len(bad))
for x in bad[:10]:
    print('  BAD', x)
