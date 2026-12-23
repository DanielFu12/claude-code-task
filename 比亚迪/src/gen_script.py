"""由定稿 research/make_script.py 生成 src/script.py，旁白逐字一致（SAY 里只改“怎么念”，不改字幕）。python3 src/gen_script.py"""
import re, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(f'{R}/research/make_script.py').read(); i = src.find("ch('开场"); j = src.find('\n', src.rfind("\ns('p3'") + 2)
C = []
def ch(t): C.append((t, []))
def s(*a): C[-1][1].append(a)
exec(src[i:j])
SAY = {   # 朗读文本里需要另写的读法：(字幕里的写法, 念法)
    'c1d': [('250 万元', '二百五十万元')],
    'c3g': [],
    'c3k': [('F3', 'F 三')],
    'c4j': [('Costco', 'Costco')],
    'c6g': [('bZ3', 'b Z 三')],
}
keys = ['hook', 'ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7', 'ch8', 'pre']
CHN = [None, ('电池厂里的人', 'THE BATTERY MAKER'), ('机场边的小旅馆', 'A MOTEL BY THE AIRPORT'), ('千万别干这种傻事', "DON'T DO THIS DUMB THING"), ('三次推荐', 'THREE PITCHES'),
       ('涨到八十八，跌到十一', 'UP TO 88, DOWN TO 11'), ('自己造', 'MAKE IT YOURSELF'), ('一股不留', 'NOT ONE SHARE LEFT'), ('带走什么', 'WHAT TO TAKE AWAY')]
o = ['"""《不听劝的人——芒格、巴菲特与比亚迪》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。',
     '', '定稿见 视频脚本.md（用户 2026-12-23 确认开工）；本文件由 src/gen_script.py 从 research/make_script.py 逐行取出，两边一字不差。',
     '本期没有原声：大师原话只用屏幕引语卡（英文原句 + 中文翻译 + 出处）。旁白只用豆包刘飞音色，按章整录，不用 AI 模仿任何真实人物的声音。',
     'say 为 None 且字幕含数字时，朗读文本由 cnnum.to_reading 自动生成；WT 词锚点按朗读文本写。', '"""',
     'import os, sys, re', 'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))', 'from cnnum import to_reading', '',
     "TITLE = ('不听劝的人', '芒格、巴菲特与比亚迪')", "TITLE_EN = 'THE MAN WHO WOULD NOT LISTEN'", "SEASON = ''", 'CHAPTERS = [', "    ('hook', None, None),"]
o += [f'    ({k!r}, {n[0]!r}, {n[1]!r}),' for k, n in zip(keys[1:9], CHN[1:])] + [']', '', '# 每条：(id, 章节, 字幕文本, 朗读文本或 None, 情绪提示, 出处)', 'LINES = [']
for k, (t, L) in zip(keys, C):
    for a in L:
        if a[0] == '—': continue
        say = None
        if a[0] in SAY and SAY[a[0]]:
            say = a[1]
            for x, y in SAY[a[0]]: assert x in say, (a[0], x); say = say.replace(x, y)
        o.append(f'    ({a[0]!r}, {k if k != "pre" else "ch8"!r}, {a[1]!r},\n     {say!r}, \'\', {a[5]!r}),'.replace(f' {k},', f' {k!r},') if k != 'pre' else f"    ({a[0]!r}, 'ch8', {a[1]!r},\n     {say!r}, '', {a[5]!r}),")
tail = open(f'{R}/../怡安/src/script.py').read(); tail = tail[tail.index('for _k, _l in enumerate(LINES):'):]
tail = tail.replace("('行业', '航业')", "('行业', '航业'), ('这一行', '这一航')")
o += [']', '', tail]
open(f'{R}/src/script.py', 'w').write('\n'.join(o))
