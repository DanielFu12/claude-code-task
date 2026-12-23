"""由定稿 research/make_script.py 生成 src/script.py，旁白逐字一致（SAY 里只改“怎么念”，不改字幕）。python3 src/gen_script.py"""
import re, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(f'{R}/research/make_script.py').read(); i = src.find("ch('开场"); j = src.find("\nif __name__")
C = []
def ch(t): C.append((t, []))
def s(*a): C[-1][1].append(a)
exec(src[i:j])
SAY = {}   # 朗读文本里需要另写的读法：id → [(字幕里的写法, 念法)]
CHN = [('最后一口烟', 'THE LAST PUFF'), ('漏水的船', 'A LEAKING BOAT'), ('查理的图纸', "CHARLIE'S BLUEPRINT"), ('下一块钱', 'THE NEXT DOLLAR'), ('永远的家', 'A PERMANENT HOME'), ('四个条件', 'FOUR TESTS'),
       ('抢不走的生意', 'THE MOAT'), ('靠得住的人', 'PEOPLE'), ('看得懂的边界', 'THE CIRCLE'), ('单子上没写的事', 'NOT ON THE LIST'), ('普通人带得走什么', 'WHAT WE CAN KEEP'), ('那个星期六', 'THAT SATURDAY')]
keys = ['hook'] + [f'ch{k}' for k in range(1, 13)]; assert len(C) == 13
o = ['"""《八分之一美元——巴菲特、芒格与伯克希尔》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。',
     '', '定稿见 视频脚本.md（用户 2026-12-23 确认开工）；本文件由 src/gen_script.py 从 research/make_script.py 逐行取出，两边一字不差。',
     '旁白只用豆包刘飞音色，不用 AI 模仿任何真实人物的声音；三段真实原声见 SOTS。', '"""',
     'import os, sys, re', 'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))', 'from cnnum import to_reading', '',
     "TITLE = ('八分之一美元', '巴菲特、芒格与伯克希尔')", "TITLE_EN = 'ONE EIGHTH OF A DOLLAR'", 'CHAPTERS = [', "    ('hook', None, None),"]
o += [f'    ({k!r}, {n[0]!r}, {n[1]!r}),' for k, n in zip(keys[1:], CHN)] + [']', '', '# 每条：(id, 章节, 字幕文本, 朗读文本或 None, 情绪提示, 出处)', 'LINES = [']
for k, (t, L) in zip(keys, C):
    for a in L:
        if a[0] == '—' or a[0].startswith('SOT'): continue
        say = None
        if a[0] in SAY:
            say = a[1]
            for x, y in SAY[a[0]]: assert x in say, (a[0], x); say = say.replace(x, y)
        o.append(f"    ({a[0]!r}, {k!r}, {a[1]!r},\n     {say!r}, '', {a[5]!r}),")
tail = open(f'{R}/../比亚迪/src/script.py').read(); tail = tail[tail.index('for _k, _l in enumerate(LINES):'):tail.index('DROPPED = ')]
sots = '''
HBO = 'Kunhardt Film Foundation / HBO《Becoming Warren Buffett》'
SOTS = {
    'pricing': dict(after='c3h', ch='ch3', **{'in': 171.05, 'out': 184.66}, span=0.12, who='buffett', src='fcic', audio_only=True, cuts=[5.95, 11.5], srcname='美国金融危机调查委员会访谈录音，2010 年', name='沃伦·巴菲特 · 原声',
                    ph=[('You’ve got the power to raise prices without losing business to a competitor, and you’ve got a very good business.', '能涨价，又不会把生意丢给对手，那就是很好的生意。'),
                        ('And if you have to have a prayer session before raising the price by a tenth of a cent, then you’ve got a terrible business.', '要是只涨十分之一分钱，都得先开个祈祷会，那就是糟糕的生意。'),
                        ('I’ve been in both and I know the difference.', '两种我都做过，知道差别在哪。')]),
    'mcoke': dict(after='c7b', ch='ch7', **{'in': 761.45, 'out': 774.62}, span=0.05, who='munger', src='hbo', audio_only=True, srcname=HBO + '芒格访谈', name='查理·芒格 · 原声',
                  ph=[('It just was eye-opening how important these brands were.', '这让我们大开眼界：原来品牌这么重要。'),
                      ('I don’t think that Warren would have made all the money that Berkshire made in Coca-Cola if he hadn’t bought See’s.', '我认为，要不是买了喜诗，沃伦不会在可口可乐上，为伯克希尔赚到那么多钱。')]),
    'davy': dict(after='e5', ch='ch12', **{'in': 1326.2, 'out': 1335.38}, span=0.1, who='buffett', src='kun', audio_only=True, srcname='Kunhardt Film Foundation 巴菲特访谈', name='沃伦·巴菲特 · 原声',
                 ph=[('He spent four hours with me giving me an education that literally did change my life,', '他花了四个小时陪我，给我上了一课，那真的改变了我的一生。'),
                     ('and you’re very, very fortunate in life when you run into people like that.', '人这辈子能遇上这样的人，是非常、非常幸运的。')]),
}
'''
open(f'{R}/src/script.py', 'w').write('\n'.join(o + [']', '', tail, sots]))
