"""时间轴：72 BPM，一小节约 3.33 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 72
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])
SECTIONS = [
    ('title', 1, 2),       # 片名：最后的礼物（直接开场）
    ('grow', 3, 6),        # 01 成长永远不嫌晚
    ('heroes', 7, 11),     # 02 选择你的英雄（含巴菲特原声）
    ('obit', 12, 16),      # 03 过值得被铭记的人生（诺贝尔）
    ('great', 17, 20),     # 04 重新定义伟大
    ('compound', 21, 26),  # 05 善意的复利（全片高潮：2025 → 2026）
    ('pass', 27, 30),      # 06 让善意继续复利
    ('close', 31, 35),     # 课堂影像 + 原声“……好了，下课。”
    ('finale', 36, 41),    # 终章：信的最后一句 → 纪念语 → 1930—2026（光与金色微粒，全片最亮的一页）
    ('end', 42, 42),       # 品牌片尾
]
END_BAR = 42
DURATION = (END_BAR - 1) * BAR + 6.5                      # 片尾和弦多留 1 秒余韵

# 巴菲特原声的播放时刻（秒）
VOICE_AT = {
    'blessed': (7 - 1) * BAR + 5.2,
    'lucky': (31 - 1) * BAR + 1.0,
}
CHAPTERS = ['grow', 'heroes', 'obit', 'great', 'compound', 'pass']


def bar_t(i):
    return (i - 1) * BAR


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
