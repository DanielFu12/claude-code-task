"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代 score.py 的程序作曲。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
本期（伊斯卡）曲目与卡点见 plan()。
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
    'delib': ('Deliberate Thought.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'despair': ('Despair and Triumph.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'lightless': ('Lightless Dawn.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'dreamy': ('Dreamy Flashback.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'majestic': ('Majestic Hills.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'heartw': ('Heartwarming.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'clean': ('Clean Soul.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'dreams': ('Dreams Become Real.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'atlantean': ('Atlantean Twilight.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'floating': ('Floating Cities.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'eternal': ('Eternal Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'interloper': ('Interloper.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'mesmerize': ('Mesmerize.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'pamgaea': ('Pamgaea.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'bluef': ('Blue Feather.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'invest': ('Investigations.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'firesong': ('Firesong.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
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
    # ======== 开场：一封信 → 40 亿 → 战火 → 设问
    #   Deliberate Thought（思索的钢琴脉动）从第一拍进入，旁白两拍后开口；“40 亿美元”前抽空 → Despair and Triumph 163.9 s 的全奏；
    #   “以色列和黎巴嫩”换 Lightless Dawn 173.6 s 的低沉进入（战火）；设问一句换“来信主题” Dreamy Flashback（全片反复出现）；
    #   片名落在 Majestic Hills 5.4 s 的齐奏上
    t40 = WT('h3', '四十亿美元'); twar = WT('h4', '以色列和黎巴嫩')
    cue('delib', 0.0, t40 - G, (0.0, 0.6), fi=0.02, fo=0.10, lufs=-19)
    cue('despair', t40 - 0.02, twar - 0.05, (t40, 163.86), fi=0.01, fo=0.9, hit=True, lufs=-17)
    cue('lightless', twar - 0.02, S('h5') - 0.3, (twar, 173.64), fi=0.01, fo=0.8, hit=True, lufs=-20)
    cue('dreamy', S('h5') - 0.6, title - G, (S('h5') - 0.6, 0.07), fi=0.8, fo=0.10, lufs=-22)
    cue('majestic', title - 0.02, S('c1b') - 0.2, (title, 5.41), fi=0.01, fo=1.4, hit=True, lufs=-18)
    # ======== 第一章 一封来信：Heartwarming（家族的打算、理想的归宿）→“为什么是伯克希尔”落在 Clean Soul 37.0 s 的进入
    #   → 引语卡“跃然纸上”下只留来信主题的铺底 → 奥马哈见面起 Dreams Become Real 慢慢铺开，44.5 s 的进入落在“7 月 5 日交割”
    t75 = WT('c1h', '七月五日')
    cue('heartw', S('c1b') - 0.5, S('c1d') - G, (S('c1b') - 0.5, 0.37), fi=0.6, fo=0.10, lufs=-21)
    cue('clean', S('c1d') - 0.02, S('c1e') - 0.3, (S('c1d'), 36.99), fi=0.01, fo=0.8, hit=True, lufs=-20)
    cue('dreamy', S('c1e') - 0.5, S('c1f') - 0.2, (S('c1e') - 0.5, 17.51), fi=0.6, fo=0.5, lufs=-23)   # 引语卡“跃然纸上”：来信主题的铺底
    cue('dreams', S('c1f') - 0.3, ch('ch2') - G, (t75, 44.54), fi=0.6, fo=0.10, lufs=-20)
    HITS.append(round(t75, 3))
    # ======== 第二章 一家什么样的公司：Atlantean Twilight（竖琴，往事：1926 → 1952 → 1982）
    #   → 走向世界、刀片：Floating Cities（明亮的律动）→“全球三大”落在 Majestic Hills 93.6 s 的进入，延续到第三章的设问
    t3 = WT('c2i', '全球三大')
    cue('atlantean', ch('ch2') - 0.02, S('c2d') - G, (ch('ch2'), 10.82), fi=0.01, fo=0.10, hit=True, lufs=-21)
    cue('floating', S('c2d') - 0.02, t3 - G, (S('c2d'), 8.06), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('majestic', t3 - 0.02, S('c3b') - 0.2, (t3, 93.58), fi=0.01, fo=0.8, hit=True, lufs=-19)
    # ======== 第三章 护城河：客户怎么算账 Deliberate Thought 后段 → 两样东西 Eternal Hope（推进）
    #   → 2009 年低谷 Lightless Dawn 前段（低沉）→“159%”前抽空，落在 Eternal Hope 242.2 s 的高潮
    #   → 第二关 Interloper（低音推进，引语卡“魔法来自人”下面回落）→ 结论 Heartwarming 33.7 s 回暖
    t159 = WT('c3i', '百分之一百五十九')
    cue('delib', S('c3b') - 0.3, S('c3f') - G, (S('c3b') - 0.3, 112.66), fi=0.5, fo=0.10, lufs=-21)
    cue('eternal', S('c3f') - 0.02, S('c3h') - G, (S('c3f'), 159.27), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('lightless', S('c3h') - 0.02, t159 - G, (S('c3h'), 13.58), fi=0.01, fo=0.10, hit=True, lufs=-21)
    cue('eternal', t159 - 0.02, S('c3j') - 0.2, (t159, 242.18), fi=0.01, fo=0.6, hit=True, lufs=-18)
    cue('interloper', S('c3j') - 0.3, S('c3l') - G, (S('c3j') - 0.3, 18.51), fi=0.3, fo=0.10, lufs=-21)
    cue('heartw', S('c3l') - 0.02, ch('ch4') - G, (S('c3l'), 33.74), fi=0.01, fo=0.10, hit=True, lufs=-21)
    # ======== 第四章 战火与危机：Lightless Dawn 240.2 s（紧张）→“停火”前抽空，Dreams Become Real 164.9 s 的进入（参观、佩服）
    #   → 扩张 Floating Cities 108.1 s → 2008 年崩塌 Despair and Triumph 的“绝望”段 →“什么都挡不住”前抽空，落在 182.9 s 的“胜利”全奏
    #   → 海啸 Mesmerize 的薄铺底
    tstop = WT('c4i', '什么都挡不住')
    cue('lightless', ch('ch4') - 0.02, S('c4c') - G, (ch('ch4'), 240.23), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('dreams', S('c4c') - 0.02, S('c4f') - G, (S('c4c'), 164.88), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('floating', S('c4f') - 0.02, S('c4h') - G, (S('c4f'), 108.07), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('despair', S('c4h') - 0.1, tstop - G, (S('c4h') - 0.1, 87.0), fi=0.3, fo=0.10, lufs=-22)
    cue('despair', tstop - 0.02, S('c4j') - 0.2, (tstop, 182.95), fi=0.01, fo=0.8, hit=True, lufs=-18)
    cue('mesmerize', S('c4j') - 0.4, ch('ch5') - G, (S('c4j') - 0.4, 8.48), fi=0.6, fo=0.10, lufs=-23)
    # ======== 第五章 这笔账：Pamgaea（明亮的律动，20.5 s 落在章节卡；41.6 s 的进入约落在“五家的利润都创了新高”）
    #   → 卖出期权 Majestic Hills 124.1 s（收住）→“约 102.5 亿”前抽空，落在 155.0 s 的高潮 → 第三笔 Pamgaea 102.2 s
    t102 = WT('c5d', '一百零二点五亿')
    cue('pamgaea', ch('ch5') - 0.02, S('c5c') - 0.3, (ch('ch5'), 20.5), fi=0.01, fo=0.5, hit=True, lufs=-20)
    cue('majestic', S('c5c') - 0.2, t102 - G, (S('c5c') - 0.2, 124.09), fi=0.4, fo=0.10, lufs=-21)
    cue('majestic', t102 - 0.02, S('c5f') - 0.3, (t102, 155.02), fi=0.01, fo=0.8, hit=True, lufs=-18)
    cue('pamgaea', S('c5f') - 0.3, ch('ch6') - G, (S('c5f'), 102.19), fi=0.3, fo=0.10, lufs=-20)
    # ======== 第六章 为什么是它：Clean Soul（钢琴，三个理由）→ 埃坦的承诺 Eternal Hope 141.5 s
    #   →“写信的埃坦”前抽空，只剩“来信主题”Dreamy Flashback 的钢琴（三人去世），收到特芬今天
    cue('clean', ch('ch6') - 0.02, S('c6e') - 0.3, (ch('ch6'), 91.39), fi=0.01, fo=0.5, hit=True, lufs=-21)
    cue('eternal', S('c6e') - 0.4, S('c6f') - G, (S('c6e') - 0.4, 141.48), fi=0.5, fo=0.10, lufs=-21)
    cue('dreamy', S('c6f') - 0.3, ch('ch7') - G, (S('c6f') - 0.3, 43.7), fi=0.6, fo=0.10, lufs=-22)
    # ======== 第七章 带走什么：Blue Feather（138.7 s 的进入落在章节卡）→ 收束句回到“来信主题”的尾段
    #   → 下期预告 Investigations（拨弦，好奇）→ logo 前抽空，Firesong 5.5 s 的重拍落在 logo 上
    logo = TL['logo']
    cue('bluef', ch('ch7') - 0.02, S('c7e') - 0.4, (ch('ch7'), 138.74), fi=0.01, fo=0.6, hit=True, lufs=-20)
    cue('dreamy', S('c7e') - 0.5, S('p1') - 0.3, (S('c7e') - 0.5, 104.79), fi=0.5, fo=0.6, lufs=-20)
    cue('invest', S('p1') - 0.4, logo - G, (S('p1') - 0.4, 42.05), fi=0.4, fo=0.10, lufs=-21)
    cue('firesong', logo - 0.02, TL['total'] + 0.8, (logo, 5.5), fi=0.01, fo=2.5, hit=True, lufs=-17)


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
