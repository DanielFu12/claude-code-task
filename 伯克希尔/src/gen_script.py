"""由定稿 research/make_script2.py 生成 src/script.py，旁白逐字一致（SAY 里只改“怎么念”，不改字幕）。python3 src/gen_script.py"""
import re, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(f'{R}/research/make_script2.py').read(); i = src.find("ch('开场"); j = src.find('\nSOT = {')
C = []
def ch(t): C.append((t, []))
def s(*a): C[-1][1].append(a)
exec(src[i:j])
SAY = {}   # 朗读文本里需要另写的读法：id → [(字幕里的写法, 念法)]
CHN = [('便宜', 'CHEAP'), ('图纸', 'THE BLUEPRINT'), ('机器', 'THE MACHINE'), ('一句话', 'A MAN’S WORD'), ('眼睛和大脑', 'EYES AND BRAIN'), ('一个 D', 'A “D”'),
       ('圈子', 'THE CIRCLE'), ('成绩单', 'THE SCORECARD'), ('下一块钱，由谁决定', 'THE NEXT DOLLAR'), ('四个小时', 'FOUR HOURS')]
keys = ['hook'] + [f'ch{k}' for k in range(1, 11)]; assert len(C) == 11
NAME = {'SOT1': 'lousy', 'SOT2': 'pricing', 'SOT9': 'good', 'SOT3': 'mcoke', 'SOT4': 'attacks', 'SOT5': 'sexy', 'SOT8': 'trick', 'SOT6': 'decider', 'SOT7': 'davy'}
o = ['"""《八分之一美元——巴菲特、芒格与伯克希尔》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。',
     '', '定稿见 视频脚本_新结构.md（用户 2026-12-24 确认开工）；本文件由 src/gen_script.py 从 research/make_script2.py 逐行取出，两边一字不差。',
     '旁白只用豆包刘飞音色，不用 AI 模仿任何真实人物的声音；九段真实原声见 SOTS。', '"""',
     'import os, sys, re', 'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))', 'from cnnum import to_reading', '',
     "TITLE = ('八分之一美元', '巴菲特、芒格与伯克希尔')", "TITLE_EN = 'ONE EIGHTH OF A DOLLAR'", 'CHAPTERS = [', "    ('hook', None, None),"]
o += [f'    ({k!r}, {n[0]!r}, {n[1]!r}),' for k, n in zip(keys[1:], CHN)] + [']', '', '# 每条：(id, 章节, 字幕文本, 朗读文本或 None, 情绪提示, 出处)', 'LINES = [']
AFTER = {}
for k, (t, L) in zip(keys, C):
    for a in L:
        if a[0] == '—': continue
        if a[0].startswith('SOT'): AFTER[NAME[a[0]]] = (last, k); continue
        last = a[0]; say = None
        if a[0] in SAY:
            say = a[1]
            for x, y in SAY[a[0]]: assert x in say, (a[0], x); say = say.replace(x, y)
        o.append(f"    ({a[0]!r}, {k!r}, {a[1]!r},\n     {say!r}, '', {a[5]!r}),")
tail = open(f'{R}/../比亚迪/src/script.py').read(); tail = tail[tail.index('for _k, _l in enumerate(LINES):'):tail.index('DROPPED = ')]
sots = f'''
AFTER = {AFTER!r}
HBO = 'Kunhardt Film Foundation / HBO《Becoming Warren Buffett》'
CN = 'CNBC Squawk Box 专访，2026 年 7 月 15 日'
def _s(sid, a, b, who, src, srcname, ph, **k): return dict(after=AFTER[sid][0], ch=AFTER[sid][1], **{{'in': a, 'out': b}}, who=who, src=src, srcname=srcname, name=('沃伦·巴菲特' if who == 'buffett' else '查理·芒格') + ' · 原声', audio_only=src != 'cnbc', ph=ph, **k)
''' + '''SOTS = {
    'lousy': _s('lousy', 719.35, 740.55, 'munger', 'hbo', HBO + '芒格访谈', [
        ('Remember, Warren had a long history of buying stocks below working capital per share, hugely cheap securities.', '要知道，沃伦长期以来买的，都是价格低于每股营运资本的股票，便宜得不得了。'),
        ('By definition, they were all pretty lousy companies.', '按定义，这些都是相当差劲的公司。'),
        ('And in See’s, we bought a really good company. In its field, it was the best.', '而喜诗，是我们买下的一家真正的好公司。在它那一行，它是最好的。')], span=.08, cuts=[12.3, 15.7]),
    'pricing': _s('pricing', 171.05, 184.66, 'buffett', 'fcic', '美国金融危机调查委员会访谈录音，2010 年', [
        ('You’ve got the power to raise prices without losing business to a competitor, and you’ve got a very good business.', '能涨价，又不会把生意丢给对手，那就是很好的生意。'),
        ('And if you have to have a prayer session before raising the price by a tenth of a cent, then you’ve got a terrible business.', '要是只涨十分之一分钱，都得先开个祈祷会，那就是糟糕的生意。'),
        ('I’ve been in both and I know the difference.', '两种我都做过，知道差别在哪。')], span=.12, cuts=[5.95, 11.5]),
    'good': _s('good', 117.84, 123.98, 'buffett', 'cnbc', CN, [      # 123.74 起是主持人的“Okay”：123.68 之后静音
        ('The important thing is to buy a good business', '重要的是，买一门好生意，'),
        ('and to buy it on the right terms and they get the right person to run it.', '价钱要合适，还要找对经营它的人。')], span=0, fade=.05, mute=123.68, cuts=[2.7]),
    'mcoke': _s('mcoke', 761.45, 774.62, 'munger', 'hbo', HBO + '芒格访谈', [
        ('It just was eye-opening how important these brands were.', '这让我们大开眼界：原来品牌这么重要。'),
        ('I don’t think that Warren would have made all the money that Berkshire made in Coca-Cola if he hadn’t bought See’s.', '我认为，要不是买了喜诗，沃伦不会在可口可乐上，为伯克希尔赚到那么多钱。')], span=.05),
    'attacks': _s('attacks', 676.85, 687.3, 'buffett', 'cnbc', CN, [
        ('If you have a wonderful business,', '如果你有一门了不起的生意，'),
        ('you are going to be subject to attacks.', '就一定会遭到攻击。'),
        ('So it’s not a question of whether it was wonderful yesterday.', '所以问题不在于它昨天好不好，'),
        ('The question is how long is it going to be wonderful?', '而在于它还能好多久。')], span=.08, cuts=[1.91, 4.6, 7.45]),
    'sexy': _s('sexy', 271.9, 288.55, 'buffett', 'cnbc', CN, [
        ('But Charlie … Charlie Munger, my partner for many — for decades,', '可是查理……查理·芒格，我几十年的搭档，'),
        ('he just pounded the idea that it wasn’t a good business', '他反反复复地强调：一门生意，'),
        ('just because it was doing sexy things or whatever it might be.', '并不会因为做了些时髦的事，就成了好生意。')], span=.03, cuts=[5.65, 11.25]),
    'trick': _s('trick', 249.9, 271.86, 'buffett', 'cnbc', CN, [
        ('The trick in life is to find — I mean, investing is to find businesses', '人生的诀窍，就是要找到……我是说，投资，就是要找到那些'),
        ('that are going to earn high returns on capital for an extended period of time.', '能长时间赚取高资本回报的生意。'),
        ('And that’s what happened with Berkshire for a long period of time.', '伯克希尔在很长一段时间里，就是这样。'),
        ('A long period of time gets to be very important, because it doubles later on …', '时间一长，就非常要紧，因为越到后来，每翻一倍，数字就越大。')], span=.03, cuts=[4.2, 10.08, 15.87]),
    'decider': _s('decider', 60.25, 63.6, 'buffett', 'cnbc', CN, [('But he is the decider.', '但拍板的是他。')], span=.06),
    'davy': _s('davy', 1313.7, 1335.38, 'buffett', 'kun', 'Kunhardt Film Foundation 巴菲特访谈', [
        ('I came there on a Saturday and banged on the door of what was then called Government Employees Insurance, now called GEICO,', '那是个星期六，我使劲敲那家公司的门，当时它叫政府雇员保险公司，也就是现在的 GEICO。'),
        ('and a janitor finally let me in, and he was the only one in the office, this Lorimer Davidson,', '看门人终于放我进去。办公室里只有他一个人，洛里默·戴维森。'),
        ('and he spent four hours with me giving me an education that literally did change my life,', '他花了四个小时教我，那堂课，真的改变了我的一生。'),
        ('and you’re very, very fortunate in life when you run into people like that.', '人这一辈子，能遇到这样的人，实在太幸运了。')], span=.1, cuts=[6.56, 12.42, 17.66]),
}
'''
open(f'{R}/src/script.py', 'w').write('\n'.join(o + [']', '', tail, sots]))
