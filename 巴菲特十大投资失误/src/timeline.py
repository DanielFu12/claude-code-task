"""时间轴：80 BPM，一小节 3 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 80
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])；十个案例按时间顺序
SECTIONS = [
    ('open', 1, 5),        # 冷开场：巴菲特原声“年报不是推销文件”（2017 年 HBO 采访影像）
    ('title', 6, 7),       # 片名
    ('textile', 8, 11),
    ('salomon', 12, 16),   # 含 1991 年国会听证会原声与影像
    ('dexter', 17, 20), ('efh', 21, 24), ('conoco', 25, 28), ('tesco', 29, 32), ('khc', 33, 36),
    ('pcc', 37, 40), ('airlines', 41, 44), ('paramount', 45, 48),
    ('close', 49, 53),     # 结尾原声“情绪进了决策，就会做很多蠢事”
    ('end', 54, 54),       # 品牌片尾
]
END_BAR = 54
DURATION = (END_BAR - 1) * BAR + 5.5

# 巴菲特原声的播放时刻（秒）
VOICE_AT = {
    'report': 0.8,
    'ruthless': (12 - 1) * BAR + 2.0,
    'emotion': (49 - 1) * BAR + 0.8,
}


def bar_t(i):
    return (i - 1) * BAR


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
