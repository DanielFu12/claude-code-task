"""时间轴：76 BPM，一小节约 3.16 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 76
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])；十条按原话写下的年份排列。有原声的四条多一小节
SECTIONS = [
    ('open', 1, 4),        # 冷开场：巴菲特原声谈写致股东信（2015 年 HBO 采访影像）
    ('title', 5, 6),       # 片名
    ('fear', 7, 10),
    ('market', 11, 15),    # 原声：股票不知道你持有它
    ('wonderful', 16, 20), # 原声：芒格让我转向好公司
    ('margin', 21, 24), ('circle', 25, 28),
    ('hold', 29, 33),      # 原声：买进好企业，然后坐着不动
    ('naked', 34, 37), ('moat', 38, 41), ('index', 42, 45),
    ('america', 46, 50),   # 原声：美国对我好得难以置信
    ('close', 51, 54),     # 结尾原声：长期做明智的决定，得到合理的回报
    ('end', 55, 55),       # 品牌片尾
]
END_BAR = 55
DURATION = (END_BAR - 1) * BAR + 5.5


def bar_t(i):
    return (i - 1) * BAR


# 巴菲特原声的播放时刻（秒）
VOICE_AT = {
    'letter': 0.8,
    'stock': bar_t(11) + 1.8,
    'charlie': bar_t(16) + 1.4,
    'sit': bar_t(29) + 1.8,
    'america': bar_t(46) + 1.8,
    'partners': bar_t(51) + 0.8,
}


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
