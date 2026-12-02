"""时间轴：90 BPM，一小节约 2.67 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 90
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])
SECTIONS = [
    ('open', 1, 4),        # 冷开场：巴菲特原声“好球区”
    ('title', 5, 6),       # 片名
    ('geico', 7, 10), ('amex', 11, 14), ('nico', 15, 18), ('sees', 19, 22), ('wapo', 23, 26),
    ('coke', 27, 31),      # 含巴菲特原声
    ('byd', 32, 36),       # 含巴菲特原声与真实影像
    ('gs', 37, 40), ('bnsf', 41, 44), ('apple', 45, 48),
    ('close', 49, 53),     # 结尾原声“能力圈”
    ('end', 54, 54),       # 品牌片尾
]
END_BAR = 54
DURATION = (END_BAR - 1) * BAR + 5.5

# 巴菲特原声的播放时刻（秒）：片段名 -> 开始时间
VOICE_AT = {
    'sweet': 0.6,
    'coke': (27 - 1) * BAR + 3.0,
    'byd': (32 - 1) * BAR + 2.4,
    'circle': (49 - 1) * BAR + 0.5,
}


def bar_t(i):
    return (i - 1) * BAR


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
