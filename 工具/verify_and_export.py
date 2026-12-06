# -*- coding: utf-8 -*-
"""验收游戏目录实际资源文件 + 导出 597 条完整术语对照表。"""
import struct, json, os, csv

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天'
TOOLS = os.path.join(BASE, '工具')
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data\resources.assets"
ORIG = GAME + '.orig'
zh = json.load(open(os.path.join(TOOLS, 'zh_translations.json'), encoding='utf-8'))

cur = open(GAME, 'rb').read()
orig = open(ORIG, 'rb').read()
print('game resources.assets size', len(cur), 'orig size', len(orig))
print('identical to orig?', cur == orig)

# 直接找中文通关文本
needle = '你已经玩到了抢先体验版的结尾'.encode('utf-8')
i = cur.find(needle)
print('TO_BE_CONTINUED Chinese found at', hex(i) if i >= 0 else 'NOT FOUND')
print('context:', repr(cur[i - 40:i + 260]) if i >= 0 else '')

# 英文原文是否还在
en_needle = b"You've reached the end of the Early Access version"
print('old English still present?', cur.find(en_needle) >= 0)


def al(n):
    return (n + 3) & ~3


def rs(buf, pos, N):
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
    N = len(buf)
    first = buf.find(b'1/0010/0010')
    pos = next(c for c in range(first - 4, first - 16, -1)
               if struct.unpack_from('<I', buf, c)[0] == 11 and buf[c + 4:c + 15] == b'1/0010/0010')
    out = []
    while pos < N:
        key, p1 = rs(buf, pos, N)
        if key is None or not ok_key(key):
            pos += 1
            continue
        if p1 + 12 > N:
            break
        if struct.unpack_from('<I', buf, p1)[0] != 0 or struct.unpack_from('<I', buf, p1 + 4)[0] != 2:
            pos += 1
            continue
        en, p2 = rs(buf, p1 + 8, N)
        if en is None or pr(en) < 0.9:
            pos += 1
            continue
        ru, p3 = rs(buf, p2, N)
        if ru is None or pr(ru) < 0.9:
            pos += 1
            continue
        if p3 + 12 > N or struct.unpack_from('<I', buf, p3)[0] > 20:
            pos += 1
            continue
        out.append((key, pos, en, ru))
        pos = p3 + 12
    return out


cur_recs = parse(cur)
orig_recs = parse(orig)
print('current records', len(cur_recs), 'orig records', len(orig_recs))
bad = [(k, e[:40], zh.get(k, '')[:40]) for k, _, e, _ in cur_recs if zh.get(k) and e != zh[k]]
print('mismatched translations:', len(bad))
for b in bad[:10]:
    print('  ', b)

# 检查是否还有残留英文（EN 槽里包含大量 ASCII 字母的条目）
leftover = [(k, e[:80]) for k, _, e, _ in cur_recs
            if sum(1 for c in e if 'A' <= c <= 'Z' or 'a' <= c <= 'z') > 10]
print('entries still mostly ASCII:', len(leftover))
for l in leftover[:20]:
    print('  ', l)

# 导出完整对照表
out_csv = os.path.join(TOOLS, 'InsuranceAgent_full_terms_597.csv')
with open(out_csv, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['key', 'english', 'russian', 'chinese', 'offset'])
    for k, off, e, r in orig_recs:
        w.writerow([k, e, r, zh.get(k, ''), hex(off)])
print('exported', out_csv)
