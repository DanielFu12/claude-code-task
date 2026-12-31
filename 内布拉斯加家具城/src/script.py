"""《一张支票，换一个承诺——巴菲特与内布拉斯加家具城》旁白脚本。

唯一事实来源是 research/script_v6.py（视频脚本.md 也由它生成，用户 2026-12-31 确认）；这里只把它变成 LINES：
(id, 章节, 字幕文本, 朗读文本, '', 出处)。字幕照原文；朗读文本把数字转成读法，个别多音字换成同音字。
大师原话：巴菲特真实原声 3 段（原速、不改词、不拼接）；信件与文字稿里的原话由旁白用中文念，屏幕给英文原句、译文和出处。
旁白只用豆包刘飞音色，不模仿任何真实人物的声音。
"""
import os, sys, re
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research')]
sys.dont_write_bytecode = True
from cnnum import to_reading
import script_v6 as _D

TITLE = ('一张支票，换一个承诺', '巴菲特与内布拉斯加家具城')
SEASON = ''
CHAPTERS = [('hook', None), ('ch1', '五百美元'), ('ch2', '凭什么便宜'), ('ch3', '一张支票'), ('ch4', '开到隔壁'),
            ('ch5', '走出奥马哈'), ('ch6', '还能好多久'), ('ch7', '一个承诺')]
SAYS = [('GEICO', '盖可'), ('Costco', '开市客'), ('“', ''), ('”', ''), ('《', ''), ('》', '')]
# 多音字与易误读处：朗读文本用同音字
POLY = [('同行', '同航'), ('这一行', '这一航'), ('分不少地还上了', '分不少地环上了'), ('该还的日子', '该环的日子'), ('把账还清', '把账环清'), ('就数他们', '就属他们'), ('正好应了', '正好映了')]


def reading(x):
    y = re.sub(r'(?<=[零一二三四五六七八九十百点亿万千]) (?=[\u4e00-\u9fff])|(?<=[\u4e00-\u9fff，。：；]) (?=[零一二三四五六七八九十])', '', to_reading(x))
    for a, b in SAYS + POLY: y = y.replace(a, b)
    return re.sub(r' +', ' ', y)


LINES, SOTAT, _prev = [], {}, None
SOTID = {'SOT1': 'good', 'SOT2': 'blumkins', 'SOT3': 'attacks'}
for _k, (_t, _n, _m, _rows) in enumerate(_D.CH):
    _c = 'hook' if _k == 0 else f'ch{min(_k, 7)}'        # 下期预告并在第七章之后，不单列章节
    for _r in _rows:
        if _r[0].startswith('SOT'): SOTAT[SOTID[_r[0]]] = (_prev, _c); continue
        if _r[0] == '片尾': continue
        LINES.append((_r[0], _c, _r[1], reading(_r[1]), '', _r[4])); _prev = _r[0]
QT = {q[0]: q for q in _D.Q}                              # 念出来的原话：id → (id, 谁, 出处, [英文…])

SOT_SRC = 'CNBC Squawk Box 专访 · 2026 年 7 月 15 日'
AGM94 = '1994 年伯克希尔·哈撒韦股东大会录像'
SOTS = {
    'good': dict(**{'in': 117.84, 'out': 123.98}, mute=123.68, span=0.0, fade=0.05, who='buffett', src='cnbc', srcname=SOT_SRC, ts='1:58',      # 123.74 起是主持人的“Okay”，静音掉
                 cuts=[2.7],
                 en='The important thing is to buy a good business and to buy it on the right terms and they get the right person to run it.',
                 ph=[('The important thing is to buy a good business', '重要的是，买一门好生意，'),
                     ('and to buy it on the right terms and they get the right person to run it.', '价钱和条件都要合适，再找对经营的人。')]),
    'blumkins': dict(**{'in': 510.30, 'out': 521.0}, span=0.1, who='buffett94', src='agm94', srcname=AGM94, ts='8:30',
                     cuts=[4.25, 5.55],
                     en='First of all, from the Nebraska Furniture Mart … Louie, Ron and Irv Blumkin. I’m not sure who’s here, but would you stand, please, any of the Blumkins that are present?',
                     ph=[('First of all, from the Nebraska Furniture Mart …', '首先，是内布拉斯加家具城的……'),
                         ('Louie, Ron and Irv Blumkin.', '路易、罗恩和欧文·布鲁姆金。'),
                         ('I’m not sure who’s here, but would you stand, please, any of the Blumkins that are present?', '不知道谁来了。布鲁姆金家到场的，请站起来一下好吗？')]),
    'attacks': dict(**{'in': 676.85, 'out': 687.3}, span=0.08, who='buffett', src='cnbc', srcname=SOT_SRC, ts='11:17',
                    cuts=[1.91, 3.9, 7.45],
                    en='If you have a wonderful business, you are going to be subject to attacks. So it’s not a question of whether it was wonderful yesterday. The question is how long is it going to be wonderful?',
                    ph=[('If you have a wonderful business,', '一门生意做得出色，'),
                        ('you are going to be subject to attacks.', '就一定会有人来抢。'),
                        ('So it’s not a question of whether it was wonderful yesterday.', '所以，问题不在于它昨天好不好，'),
                        ('The question is how long is it going to be wonderful?', '而在于它还能好多久。')]),
}
for _s, (_a, _c) in SOTAT.items(): SOTS[_s].update(after=_a, ch=_c)
QUOTES = {}
if __name__ == '__main__':
    for l in LINES: print(l[0], l[1], l[3])
