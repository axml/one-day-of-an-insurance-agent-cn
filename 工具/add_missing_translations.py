# -*- coding: utf-8 -*-
"""补齐 5 条漏翻条目（原汁原文，不做压缩）。"""
import json, os

BASE = r'C:\Users\axmls\WorkBuddy\汉化\05_保险代理人一天\工具'
p = os.path.join(BASE, 'zh_translations.json')
zh = json.load(open(p, encoding='utf-8'))

add = {
    # 通关结尾（用户实机反馈）
    'TO_BE_CONTINUED':
        '你已经玩到了抢先体验版的结尾。如果你喜欢这款游戏，并且对后续章节有一些建议或愿望，'
        '请把它们写进评测，或者通过电子邮件联系我们。谢谢！',
    # 加载提示
    'LOADING': '加载中...',
    # 角色显示名
    'Character/KidOnRollerblades 1': '踩轮滑的孩子 1',
    'Character/KidOnRollerblades 2': '踩轮滑的孩子 2',
    # I2 默认占位项（Term 为 "-"），保持忠实直译
    '-': '文本',
}

for k, v in add.items():
    if k in zh and zh[k]:
        print('SKIP already translated:', k, repr(zh[k]))
    else:
        zh[k] = v
        print('ADD', k, '->', repr(v), 'utf8bytes', len(v.encode('utf-8')))

json.dump(zh, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total keys', len(zh))
