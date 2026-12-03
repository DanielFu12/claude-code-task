"""时间轴：76 BPM，一小节约 3.16 秒；没有冷开场，直接从片名开始；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 76
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])；十条按原话写下的年份排列。有原声的四条多一小节
SECTIONS = [
    ('title', 1, 2),       # 片名
    ('hold', 3, 7),       # 01 买股票就是买企业（原声：买进好企业，然后坐着不动）
    ('market', 8, 12),    # 02 市场先生（原声：股票不知道你持有它）
    ('fear', 13, 16),      # 03 别人贪婪时恐惧
    ('margin', 17, 20),    # 04 安全边际
    ('circle', 21, 24),    # 05 能力圈
    ('moat', 25, 28),      # 06 护城河
    ('wonderful', 29, 33), # 07 以合理价格买好公司（原声：芒格让我转向好公司）
    ('manage', 34, 38),    # 08 重视管理层与资本配置（原声：最糟糕的错误是没把人看透）
    ('naked', 39, 42),     # 09 别做裸泳的人
    ('index', 43, 46),     # 10 低成本指数基金
    ('close', 47, 50),     # 结尾原声：长期做明智的决定，得到合理的回报
    ('end', 51, 51),       # 品牌片尾
]
END_BAR = 51
DURATION = (END_BAR - 1) * BAR + 5.5


def bar_t(i):
    return (i - 1) * BAR


# 巴菲特原声的播放时刻（秒）
VOICE_AT = {
    'sit': bar_t(3) + 1.8,
    'stock': bar_t(8) + 1.8,
    'charlie': bar_t(29) + 1.4,
    'mistake': bar_t(34) + 1.8,
    'partners': bar_t(47) + 0.8,
}


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
