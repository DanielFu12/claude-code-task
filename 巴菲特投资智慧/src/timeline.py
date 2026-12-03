"""时间轴：76 BPM，一小节约 3.16 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 76
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])；十条按原话写下的年份排列。有原声的四条多一小节
SECTIONS = [
    ('open', 1, 4),        # 冷开场：巴菲特原声谈写致股东信（2015 年 HBO 采访影像）
    ('title', 5, 6),       # 片名
    # 十条按投资理念的逻辑排列；有原声的四条多一小节
    ('hold', 7, 11),       # 01 买股票就是买企业（原声：买进好企业，然后坐着不动）
    ('market', 12, 16),    # 02 市场先生（原声：股票不知道你持有它）
    ('fear', 17, 20),      # 03 别人贪婪时恐惧
    ('margin', 21, 24),    # 04 安全边际
    ('circle', 25, 28),    # 05 能力圈
    ('moat', 29, 32),      # 06 护城河
    ('wonderful', 33, 37), # 07 以合理价格买好公司（原声：芒格让我转向好公司）
    ('manage', 38, 42),    # 08 重视管理层与资本配置（原声：最糟糕的错误是没把人看透）
    ('naked', 43, 46),     # 09 别做裸泳的人
    ('index', 47, 50),     # 10 低成本指数基金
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
    'sit': bar_t(7) + 1.8,
    'stock': bar_t(12) + 1.8,
    'charlie': bar_t(33) + 1.4,
    'mistake': bar_t(38) + 1.8,
    'partners': bar_t(51) + 0.8,
}


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
