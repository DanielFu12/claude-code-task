"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代 score.py 的程序作曲。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
本期（内布拉斯加家具城）曲目与卡点见 plan()。
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

WORK = sys.argv[1] if len(sys.argv) > 1 else 'work'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(WORK, 'music_src')
SR = 48000
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
SEG = {s['id']: s for s in TL['segs']}
CH = TL['chapters']
_SAY = {l[0]: (l[3] or l[2]) for l in LINES}

TRACKS = {   # 简称: (文件名, 作者, 授权, 链接)
    'hidden': ('Hidden Agenda.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'longroad': ('Long Road Ahead.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'lasting': ('Lasting Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'builder': ('The Builder.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'morning': ('Morning.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'wholesome': ('Wholesome.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'unanswered': ('Unanswered Questions.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'heroic': ('Heroic Age.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'achilles': ('Achilles.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'constance': ('Constance.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'thinking': ('Thinking Music.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'awkward': ('Awkward Meeting.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'gymno': ('Gymnopedie No 1.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'rynos': ('Rynos Theme.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'dreams': ('Dreams Become Real.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'eternal': ('Eternal Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'firesong': ('Firesong.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'invest': ('Investigations.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'despair': ('Despair and Triumph.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'darkt': ('Dark Times.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'chasm': ('Crossing the Chasm.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'village': ('Village Consort.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'sovereign': ('Sovereign.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'healing': ('Healing.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'bluef': ('Blue Feather.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'danse': ('Danse Morialta.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'heartw': ('Heartwarming.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'delib': ('Deliberate Thought.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'interloper': ('Interloper.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'lightless': ('Lightless Dawn.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'clean': ('Clean Soul.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'majestic': ('Majestic Hills.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'fivearmies': ('Five Armies.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'ascending': ('Ascending the Vale.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'spacial': ('Spacial Harvest.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'fuzzball': ('Fuzzball Parade.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'inspired': ('Inspired.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
}


def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']


def WT(i, sub):
    k = _SAY[i].find(sub)
    if k < 0: raise KeyError((i, sub))
    for idx, tt in SEG[i].get('ct', []):
        if idx >= k: return S(i) + tt
    return S(i) + SEG[i]['dur'] * k / max(len(_SAY[i]), 1)


_cache = {}
def load(name, ta, tb, rate):
    """取曲子 [ta, tb]，按 rate 变速（rate>1 变快），返回 48k 立体声"""
    key = (name, round(ta, 3), round(tb, 3), round(rate, 5))
    if key not in _cache:
        assert 0.97 <= rate <= 1.03, f'{name} 变速 {rate:.3f} 超过 ±3%'
        f = os.path.join(SRC, TRACKS[name][0])
        af = f'atempo={rate:.5f}' if abs(rate - 1) > 1e-4 else 'anull'
        pre = max(0.0, -ta); ta0 = max(ta, 0.0)              # 起点早于曲子开头：前面补静音
        x = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ta0:.3f}', '-t', f'{tb - ta0:.3f}', '-i', f, '-af', af,
                            '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        y = np.frombuffer(x, np.float32).reshape(-1, 2)
        _cache[key] = np.concatenate([np.zeros((int(pre / rate * SR), 2), np.float32), y])
    return _cache[key]


CUES = []      # dict(name, Ta, Tb, ta, tb, fi, fo, db)
HITS = []      # 重拍时刻（画面闪光、混音时短暂放开闪避）


def cue(name, Ta, Tb, anchor, rate=1.0, fi=0.08, fo=0.25, db=0.0, hit=False, lufs=None):
    """anchor = (T, τ)：曲子 τ 处落在时间线 T；rate 为变速；lufs：把这一段的响度对齐到给定值（第二章起用，代替手调 db）"""
    T0, t0 = anchor
    ta = t0 + (Ta - T0) * rate; tb = t0 + (Tb - T0) * rate
    for c in CUES:                                        # 不循环：同一首曲子的同一段不重复使用
        if c['name'] == name and min(c['tb'], tb) - max(c['ta'], ta) > 0.5:
            raise ValueError(f'{name} 曲中 {ta:.1f}–{tb:.1f} 与已用的 {c["ta"]:.1f}–{c["tb"]:.1f} 重复')
    CUES.append(dict(name=name, Ta=Ta, Tb=Tb, ta=ta, tb=tb, rate=rate, fi=fi, fo=fo, db=db, lufs=lufs))
    if hit: HITS.append(round(T0, 3))


def cue2(name, Ta, Tb, a1, a2, **kw):
    """两个锚点 (T1, τ1)、(T2, τ2)：按两点定变速，保证两个重拍都对齐"""
    (T1, t1), (T2, t2) = a1, a2
    cue(name, Ta, Tb, a1, rate=(t2 - t1) / (T2 - T1), **kw)


def plan():
    title = CH['title'][0]; ch = lambda k: CH[k][0]
    G = 0.42                                              # 重拍前的静默
    # ======== 开场：一张支票 → 没审计 → 89 岁移民一字没改 → 隔壁开店抢生意 → 设问 → 专访 → 三件事 → 片名
    #   Hidden Agenda（拨弦的“暗中盘算”）从第一拍原速进入，不变速就有两处天然卡点：
    #   曲中 20–21 s 的低谷落在“没有审计…”收尾，22.31 s 的进入落在“卖家是一位 89 岁的俄国移民”；
    #   曲中 34–36 s 的低谷 + 36.86 s 的全奏落在“抢生意”。随后抽空，设问一句完全静默。
    t_qiang = WT('h5', '抢生意')
    cue('hidden', 0.39, t_qiang + 1.45, (t_qiang, 36.86), fi=0.02, fo=1.1, hit=True, lufs=-19)
    HITS.append(round(t_qiang - 36.86 + 22.31, 3))
    #   专访 → 原声 → “好生意，好价钱，对的人”：Long Road Ahead 的推进段（原声下只留铺底，由混音再压），
    #   片名落在曲中 101.74 s 的齐奏上（前面抽空 0.42 s）
    cue('longroad', E('h6') + 0.9, title - G, (title, 101.74), fi=1.2, fo=0.10, lufs=-21)
    cue('longroad', title - 0.02, S('c1a') - 0.5, (title, 101.74), fi=0.01, fo=1.6, hit=True, lufs=-17)
    # ======== 第一章 五百美元：移民、旧衣服、1937 年开店 → Lasting Hope（钢琴与弦乐，温暖）
    #   “她只有一招：卖得便宜”：The Builder 的引子从“没有好地段”起渐强，7.60 s 的进入落在“卖得便宜”
    t_cheap = WT('c1d', '卖得便宜')
    cue('lasting', S('c1a') - 0.8, S('c1d') - 0.1, (S('c1a') - 0.8, 0.06), fi=0.9, fo=0.9, lufs=-21)
    cue('builder', S('c1d') - 0.3, S('c1i') - G, (t_cheap, 7.60), fi=0.6, fo=0.10, hit=True, lufs=-20)
    #   二战、1946 年只有 50 美元现金：Gymnopedie No 1（独奏钢琴，克制）
    cue('gymno', S('c1i') - 0.3, S('c1k') - G, (S('c1i') - 0.3, 0.0), fi=0.6, fo=0.10, lufs=-22)
    #   “无价的资产……那就是路易”：主题（Lasting Hope）38.45 s 的进入；引语卡“卖得便宜，说真话”下只留铺底
    cue('lasting', S('c1k') - 0.02, E('c1l') + 0.3, (S('c1k'), 38.45), fi=0.01, fo=0.5, hit=True, lufs=-21)
    cue('lasting', E('c1l') + 0.3, S('c1m') - 0.3, (S('c1k'), 38.45), fi=0.5, fo=0.6, lufs=-25)
    #   《超级金钱》：Thinking Music 的拨弦（好奇）；引语卡下铺底；设问一句静默
    cue('thinking', S('c1m') - 0.4, E('c1m') + 0.3, (S('c1m') - 0.4, 0.0), fi=0.4, fo=0.4, lufs=-22)
    cue('thinking', E('c1m') + 0.3, S('c1n') - 0.25, (S('c1m') - 0.4, 0.0), fi=0.4, fo=0.5, lufs=-25)
    # ======== 第二章 学不来的低成本：Rynos Theme 30.08 s 的全奏落在章节卡（一家店、五条打法、薄利多销）
    cue('rynos', ch('ch2') - 0.02, S('c2d') - G, (ch('ch2'), 30.08), fi=0.01, fo=0.10, hit=True, lufs=-20)
    #   飞轮“越转越快”→ 规模经济分享 → 回顾 Costco：The Builder 后半（64.45 s 的进入落在飞轮第一句）
    cue('builder', S('c2d') - 0.02, S('c2f') - G, (S('c2d'), 64.45), fi=0.01, fo=0.10, hit=True, lufs=-20)
    #   得梅因 130 英里外：Morning（明亮）；引语卡“河底”下铺底
    cue('morning', S('c2f') - 0.3, E('c2g') + 0.3, (S('c2f') - 0.3, 0.08), fi=0.3, fo=0.5, lufs=-21)
    cue('morning', E('c2g') + 0.3, S('c2h') - G, (S('c2f') - 0.3, 0.08), fi=0.5, fo=0.10, lufs=-25)
    #   两关 → Levitz 对账（倒贴十美元）：Hidden Agenda 后半（58.68 s 的进入落在“但要分清”）
    cue('hidden', S('c2h') - 0.02, S('c2m') - G, (S('c2h'), 58.68), fi=0.01, fo=0.10, hit=True, lufs=-21)
    #   第二关“差距反而拉大了”→ 学不来的三个原因：Crossing the Chasm（推进，全章的能量高点）
    t_gap = WT('c2m', '差距没有缩小')
    cue('chasm', S('c2m') - 0.02, S('c2q') - G, (t_gap, 120.05), fi=0.3, fo=0.10, hit=True, lufs=-20)
    #   Dillard's 偏偏不卖家具、干脆绕开奥马哈：Awkward Meeting（诙谐）；引语卡下铺底
    cue('awkward', S('c2q') - 0.3, E('c2q') + 0.3, (S('c2q') - 0.3, 1.24), fi=0.3, fo=0.5, lufs=-21)
    cue('awkward', E('c2q') + 0.3, S('c2s') - G, (S('c2q') - 0.3, 1.24), fi=0.5, fo=0.10, lufs=-23)
    #   结论“护城河不是低价本身”→“愿不愿意跟它竞争？”：Heroic Age（齐奏起）；引语卡“灰熊”下铺底
    cue('heroic', S('c2s') - 0.02, E('c2t') + 0.3, (S('c2s'), 0.98), fi=0.01, fo=0.5, hit=True, lufs=-20)
    cue('heroic', E('c2t') + 0.3, ch('ch3') - G, (S('c2s'), 0.98), fi=0.5, fo=0.10, lufs=-24)
    # ======== 第三章 好价钱：Wholesome（温和，成交）27.96 s 落在章节卡；引语卡“一张支票”下铺底
    cue('wholesome', ch('ch3') - 0.02, E('c3d') + 0.3, (ch('ch3'), 27.96), fi=0.01, fo=0.5, hit=True, lufs=-21)
    cue('wholesome', E('c3d') + 0.3, S('c3e') - 0.3, (ch('ch3'), 27.96), fi=0.5, fo=0.5, lufs=-25)
    #   价钱贵不贵 → “四倍出头”前抽空，落在 Thinking Music 69.03 s 的全奏 → 七年赚回近两倍
    t4x = WT('c3f', '四倍出头')
    cue('thinking', S('c3e') - 0.3, t4x - G, (t4x - G, 68.2), fi=0.5, fo=0.10, lufs=-22)
    cue('thinking', t4x - 0.02, S('c3h') - 0.3, (t4x, 69.03), fi=0.01, fo=0.6, hit=True, lufs=-20)
    #   好生意配合理的价钱，芒格先想明白：Constance（钢琴）；引语卡下铺底
    cue('constance', S('c3h') - 0.4, E('c3h') + 0.3, (S('c3h') - 0.4, 0.0), fi=0.4, fo=0.5, lufs=-22)
    cue('constance', E('c3h') + 0.3, S('c3x') - G, (S('c3h') - 0.4, 0.0), fi=0.5, fo=0.10, lufs=-25)
    #   回顾喜诗糖果：Fuzzball Parade（俏皮）
    cue('fuzzball', S('c3x') - 0.02, S('c3i') - G, (S('c3x'), 9.86), fi=0.01, fo=0.10, hit=True, lufs=-22)
    #   91 岁的 B 太太每周七天：主题 53.68 s 的进入
    cue('lasting', S('c3i') - 0.02, ch('ch4') - G, (S('c3i'), 53.68), fi=0.01, fo=0.10, hit=True, lufs=-22.5)
    # ======== 第四章 开到隔壁：Dark Times（风波）4.12 s 从静默中进入，落在章节卡
    cue('darkt', ch('ch4') - 0.02, S('c4d') - G, (ch('ch4'), 4.12), fi=0.01, fo=0.10, hit=True, lufs=-21)
    #   “在隔壁开了一家新店……卖的还能是什么？”：Awkward Meeting 41.38 s 的进入
    t_new = WT('c4d', '开了一家新店')
    cue('awkward', S('c4d') - 0.3, S('c4e') - G, (t_new, 41.38), fi=0.4, fo=0.10, hit=True, lufs=-21)
    #   少了一条：竞业禁止 → 设问：Unanswered Questions；设问一句后抽空
    cue('unanswered', S('c4e') - 0.02, E('c4f') + 0.1, (S('c4e'), 22.96), fi=0.01, fo=0.5, hit=True, lufs=-22)
    #   “答案是：看得太准”：Heroic Age 45.15 s 的进入；引语卡下铺底；灰熊
    t_ans = WT('c4g', '看得太准')
    cue('heroic', t_ans - 0.02, E('c4g') + 0.3, (t_ans, 45.15), fi=0.01, fo=0.5, hit=True, lufs=-17.5)
    cue('heroic', E('c4g') + 0.3, S('c4h') - 0.3, (t_ans, 45.15), fi=0.5, fo=0.5, lufs=-24)
    cue('heroic', S('c4h') - 0.3, S('c4i') - G, (t_ans, 45.15), fi=0.5, fo=0.10, lufs=-21)
    #   1992 年回来，99 岁签竞业禁止：主题 72.91 s；引语卡“合伙人”下铺底
    cue('lasting', S('c4i') - 0.02, E('c4j') + 0.3, (S('c4i'), 72.91), fi=0.01, fo=0.5, hit=True, lufs=-21)
    cue('lasting', E('c4j') + 0.3, S('c4k') - G, (S('c4i'), 72.91), fi=0.5, fo=0.10, lufs=-25)
    #   100 岁生日、104 岁去世：Gymnopedie 后段
    cue('gymno', S('c4k') - 0.02, ch('ch5') - G, (S('c4k'), 109.92), fi=0.01, fo=0.10, hit=True, lufs=-22)
    # ======== 第五章 越开越大：Long Road Ahead 开头（1994 股东会，原声下铺底）
    cue('longroad', ch('ch5') - 0.02, S('c5c') - G, (ch('ch5'), 1.61), fi=0.01, fo=0.10, hit=True, lufs=-21)
    #   同行推荐同行 → 走出奥马哈 → 堪萨斯城、利润十倍、达拉斯：Five Armies（齐奏推进）
    t95 = WT('c5c', '一九九五年')
    cue('fivearmies', S('c5c') - 0.02, S('c5h') - G, (t95, 14.28), fi=0.3, fo=0.10, hit=True, lufs=-18)
    #   股东周、疫情下创纪录、四个园区 → 33 亿：Rynos Theme 后半（120.04 s 的进入）
    cue('rynos', S('c5h') - 0.02, ch('ch6') - G, (S('c5h'), 105.06), fi=0.01, fo=0.10, hit=True, lufs=-18.5)
    # ======== 第六章 还能好多久：Unanswered Questions 后段（原声下铺底）
    cue('unanswered', ch('ch6') - 0.02, S('c6c') - G, (ch('ch6'), 80.28), fi=0.01, fo=0.10, hit=True, lufs=-24)
    cue('darkt', S('c6c') - 0.02, S('c6e') - G, (S('c6c'), 129.70), fi=0.01, fo=0.10, hit=True, lufs=-24.5)
    cue('constance', S('c6e') - 0.02, ch('ch7') - G, (S('c6e'), 28.56), fi=0.01, fo=0.10, hit=True, lufs=-23.5)
    # ======== 第七章 带走什么：Morning 后段（明亮）→“一张支票，换一句话”前抽空，主题 115.24 s 的高潮
    cue('morning', ch('ch7') - 0.02, S('c7f') - G, (ch('ch7'), 80.57), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('lasting', S('c7f') - 0.02, S('p1') - 0.3, (S('c7f'), 115.24), fi=0.01, fo=0.8, hit=True, lufs=-17.5)
    #   下期预告 GEICO：Thinking Music 后段（拨弦，好奇）→ logo 前抽空，Achilles 7.66 s 的重拍
    logo = TL['logo']
    cue('thinking', S('p1') - 0.4, logo - G, (S('p1') - 0.4, 100.0), fi=0.4, fo=0.10, lufs=-21)
    cue('achilles', logo - 0.02, TL['total'] + 0.8, (logo, 7.66), fi=0.01, fo=2.5, hit=True, lufs=-17)


def render(t_from=0.0, t_to=None):
    plan()
    total = TL['total'] + 1.0
    N = int(total * SR); out = np.zeros((N, 2), np.float32)
    for c in CUES:
        if t_to is not None and c['Ta'] > t_to: continue
        x = load(c['name'], c['ta'], c['tb'], c['rate'])
        n = min(len(x), int((c['Tb'] - c['Ta']) * SR))
        x = x[:n] * 10 ** (c['db'] / 20)
        if c.get('lufs') is not None and n > SR:                  # 本段响度对齐（相对开场小样的 −18 LUFS 基准）
            import pyloudnorm as pyln
            L = pyln.Meter(SR).integrated_loudness(x)
            if np.isfinite(L): x = x * 10 ** ((c['lufs'] - L) / 20)
        fi, fo = int(c['fi'] * SR), int(c['fo'] * SR)
        if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo: x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        p = int(c['Ta'] * SR); e = min(p + n, N)
        out[p:e] += x[:e - p]
    import pyloudnorm as pyln
    seg = out[int(t_from * SR):int((t_to or total) * SR)]
    out *= 10 ** ((-18.0 - pyln.Meter(SR).integrated_loudness(seg)) / 20)
    os.makedirs(os.path.join(WORK, 'music'), exist_ok=True)
    sf.write(os.path.join(WORK, 'music', 'score_raw.wav'), out, SR, subtype='PCM_24')
    # 节拍：取每个 cue 所用曲子的节拍，映射到时间线（画面的节拍脉动用）
    import librosa
    beats = []
    for c in CUES:
        y, sr = librosa.load(os.path.join(SRC, TRACKS[c['name']][0]), sr=22050, offset=max(c['ta'], 0), duration=c['tb'] - c['ta'])
        _, b = librosa.beat.beat_track(y=y, sr=sr)
        beats += [round(c['Ta'] + float(t) / c['rate'], 3) for t in librosa.frames_to_time(b, sr=sr)]
    json.dump(dict(beats=sorted(beats), hits=sorted(HITS), soft=[]), open(os.path.join(WORK, 'music', 'beats.json'), 'w'))
    print('cues', len(CUES), 'hits', sorted(HITS))
    for c in CUES: print(f"  {c['name']:10} T {c['Ta']:7.2f}–{c['Tb']:7.2f}  曲中 {c['ta']:7.2f}–{c['tb']:7.2f}  变速 {c['rate']:.4f}")


if __name__ == '__main__':
    a, b = (map(float, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0.0, None))
    render(a, b)
