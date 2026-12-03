"""时间轴：72 BPM，一小节约 3.33 秒；画面切换都在小节线上（配乐、原声、画面共用这一份）。"""
BPM = 72
BEAT = 60.0 / BPM
BAR = BEAT * 4
FPS = 30

# 段落：(名称, 起始小节, 结束小节[含])
SECTIONS = [
    ('open', 1, 5),        # 最后两封感恩节信：2025 年“我要安静下来了”
    ('title', 6, 7),       # 片名：最后的礼物
    ('grow', 8, 11),       # 01 成长永远不嫌晚
    ('heroes', 12, 16),    # 02 选择你的英雄（含巴菲特原声）
    ('obit', 17, 21),      # 03 过值得被铭记的人生（诺贝尔）
    ('great', 22, 25),     # 04 重新定义伟大
    ('compound', 26, 31),  # 05 善意的复利（全片高潮：2025 → 2026）
    ('pass', 32, 35),      # 06 让善意继续复利
    ('close', 36, 40),     # 课堂影像 + 原声“……好了，下课。”
    ('finale', 41, 46),    # 终章：信的最后一句 → 纪念语 → 1930—2026（光与金色微粒，全片最亮的一页）
    ('end', 47, 47),       # 品牌片尾
]
END_BAR = 47
DURATION = (END_BAR - 1) * BAR + 5.5

# 巴菲特原声的播放时刻（秒）
VOICE_AT = {
    'blessed': (12 - 1) * BAR + 5.2,
    'lucky': (36 - 1) * BAR + 1.0,
}
CHAPTERS = ['grow', 'heroes', 'obit', 'great', 'compound', 'pass']


def bar_t(i):
    return (i - 1) * BAR


def section(name):
    for n, a, b in SECTIONS:
        if n == name: return bar_t(a), (DURATION if n == 'end' else bar_t(b + 1))
    raise KeyError(name)
