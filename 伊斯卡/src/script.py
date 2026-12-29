"""《切钢的小刀片——巴菲特与伊斯卡》旁白脚本（2026-12-29 新稿）。

唯一事实来源是 research/script_data.py（视频脚本.md 也由它生成）；这里只把它变成 LINES：
(id, 章节, 字幕文本, 朗读文本, '', 出处)。字幕照原文；朗读文本把数字转成读法、拆开英文缩写，个别多音字换成同音字。
大师原话只做屏幕引语卡（QUOTES），不用 AI 模仿任何真实人物的声音；本期没有原声片段。
"""
import os, sys, re
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research')]
from cnnum import to_reading
from script_data import S as DATA

TITLE = ('切钢的小刀片', '巴菲特与伊斯卡')
SEASON = ''
CHAPTERS = [('hook', None), ('ch1', '切钢的刀片'), ('ch2', '从厨房到工业园'), ('ch3', '客户买的是什么'), ('ch4', '护城河'),
            ('ch5', '一封来信'), ('ch6', '战火与危机'), ('ch7', '这笔账'), ('ch8', '带走什么')]
SAYS = [('IMC', 'I M C'), ('BNSF', 'B N S F'), ('“', ''), ('”', '')]
# 多音字与易误读处：朗读文本用同音字（用户要求：“同行”读 tóng háng）
POLY = [('刀杆', '刀赶'), ('同行', '同航'), ('自己这一行里', '自己这一航里')]


def reading(x):
    y = re.sub(r'(?<=[零一二三四五六七八九十百点亿万]) (?=[\u4e00-\u9fff])|(?<=[\u4e00-\u9fff，。：；]) (?=[零一二三四五六七八九十])', '', to_reading(x))
    for a, b in SAYS + POLY: y = y.replace(a, b)
    return re.sub(r' +', ' ', y)


LINES = []
for _k, (_t, _n, _rows) in enumerate(DATA):
    _c = 'hook' if _k == 0 else f'ch{min(_k, 8)}'        # 下期预告并在第八章之后，不单列章节
    for _r in _rows:
        if _r[1] == '—': continue
        _x = _r[1].replace('¶', ''); LINES.append((_r[0], _c, _x, reading(_x), '', _r[4]))
SOTS = {}
QUOTES = {
    'qmoney': ('Iscar makes money because it enables its customers to make more money. There is no better recipe for continued success.',
               '伊斯卡赚钱，是因为它让客户赚到更多的钱。要想长久成功，没有比这更好的办法了。', 'Warren Buffett · 2006 Letter to Shareholders'),
}
if __name__ == '__main__':
    for l in LINES: print(l[0], l[3])
