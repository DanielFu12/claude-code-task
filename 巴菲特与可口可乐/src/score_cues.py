"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代第一版 Lyria 生成配乐的剪辑方案。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
《38年，一股未卖——巴菲特与可口可乐》第二版（按第二季标准重做，取代 Lyria 生成配乐）曲目与卡点见 plan()。
每个 cue 的响度先按曲段自身积分响度对齐到 −20 LUFS，再加 db（能量曲线的相对起伏），不同曲子之间不会忽大忽小。
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import VO_LINES as LINES, spoken as _spoken
from cnnum import to_reading

WORK = sys.argv[1] if len(sys.argv) > 1 else 'work'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(WORK, 'music_src')
SR = 48000
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
SEG = {s['id']: s for s in TL['segs']}
CH = TL['chapters']
_SAY = {l[0]: _spoken(l) for l in LINES}

TRACKS = {   # 简称: (文件名, 作者, 授权, 链接)
    'impact': ('Impact Prelude.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'armies': ('Five Armies.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'inspired': ('Inspired.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'rising': ('Rising Game.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'chasm': ('Crossing the Chasm.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'dark': ('Dark Times.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'undaunted': ('Undaunted.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'cleansoul': ('Clean Soul.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
}
URL = 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/'      # 曲源：python3 src/score_cues.py WORK --fetch


def fetch():
    import urllib.parse, urllib.request
    os.makedirs(SRC, exist_ok=True)
    for f, *_ in TRACKS.values():
        p = os.path.join(SRC, f)
        if not os.path.exists(p): urllib.request.urlretrieve(URL + urllib.parse.quote(f), p); print('fetched', f)


def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']


def WT(i, sub):
    k = _SAY[i].find(sub)
    if k < 0: k = _SAY[i].find(to_reading(sub))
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


def cue(name, Ta, Tb, anchor, rate=1.0, fi=0.08, fo=0.25, db=0.0, hit=False):
    """anchor = (T, τ)：曲子 τ 处落在时间线 T；rate 为变速"""
    T0, t0 = anchor
    ta = t0 + (Ta - T0) * rate; tb = t0 + (Tb - T0) * rate
    CUES.append(dict(name=name, Ta=Ta, Tb=Tb, ta=ta, tb=tb, rate=rate, fi=fi, fo=fo, db=db))
    if hit: HITS.append(round(T0, 3))


def cue2(name, Ta, Tb, a1, a2, **kw):
    """两个锚点 (T1, τ1)、(T2, τ2)：按两点定变速，保证两个重拍都对齐"""
    (T1, t1), (T2, t2) = a1, a2
    cue(name, Ta, Tb, a1, rate=(t2 - t1) / (T2 - T1), **kw)


def plan():
    title = CH['title'][0]; ch = lambda k: CH[k][0]; logo = TL['logo']
    G = 0.42                                              # 重拍前的静默（抽空再重拍）
    # ======== 开场（第三版）：Impact Prelude 急促加压，“一百美元”落在 5.3 s 的进入；“巴菲特安详离世”前收住，
    #   这一句下只留 Clean Soul 开头的钢琴（很轻）；“他留下的投资里”从 Impact Prelude 29.3 s 的进入重新起势；
    #   “为什么？”之后整段静默 → 片名落在 Five Armies 14.2 s 的齐奏
    t100 = WT('s01', '一百美元'); twhy = WT('s05', '为什么')
    cue('impact', 0.2, S('s02') - 0.2, (t100, 5.3), fi=0.4, fo=0.9, db=-1.0, hit=True)
    cue('cleansoul', S('s02') - 0.5, S('s03') + 0.4, (S('s02') - 0.5, 0.5), fi=1.0, fo=0.8, db=-9.0)
    cue('impact', S('s03') - 0.1, twhy + 0.45, (S('s03') - 0.1, 29.3), fi=0.6, fo=0.35, db=-2.0)
    cue('armies', title - 0.02, ch('ch1') + 0.7, (title, 14.2), fi=0.01, fo=1.0, db=2.0, hit=True)
    # ======== 第一章 迟到52年的买入：Inspired（温暖、怀旧的钢琴与弦乐）。童年 → 引语 → 数字，三档逐级抬起
    I0 = (ch('ch1'), 2.0)
    cue('inspired', ch('ch1') - 0.02, S('s09') + 0.2, I0, fi=0.3, fo=0.4, db=-4.0, hit=True)
    cue('inspired', S('s09') - 0.2, S('s11') + 0.2, I0, fi=0.4, fo=0.4, db=-1.5)
    cue('inspired', S('s11') - 0.2, ch('ch2') + 0.3, I0, fi=0.4, fo=1.0, db=0.5)
    # ======== 第二章 一瓶糖水的护城河：Rising Game（一路加厚的渐强）。七要素逐条推进，“多因素合奏效应”落在 64 s 的全奏
    tlol = WT('s17d', '多因素合奏效应')
    #   七要素逐条点亮，配乐也一级一级抬（每条要素换一档）；高潮之后按句子起伏：装瓶伙伴收、糖浆点题、护城河收束
    R = (tlol, 64.0)
    steps = [(ch('ch2') - 0.02, S('s16'), -3.0), (S('s16'), S('s17a'), -5.5), (S('s17a'), S('s17b'), -4.0),
             (S('s17b'), S('s17c'), -2.5), (S('s17c'), tlol - G, -1.0)]
    for k_, (a_, b_, d_) in enumerate(steps):
        cue('rising', a_ - 0.2 if k_ else a_, b_ + (0.2 if k_ < len(steps) - 1 else 0), R, fi=0.3 if k_ else 0.3, fo=0.3 if k_ < len(steps) - 1 else 0.10, db=d_, hit=(k_ == 0))
    post = [(tlol - 0.02, S('s19'), 1.5), (S('s19'), S('s20'), -3.0), (S('s20'), S('s22'), 0.5), (S('s22'), S('s23'), -3.5), (S('s23'), ch('ch3') + 0.3, -0.5)]
    for k_, (a_, b_, d_) in enumerate(post):
        cue('rising', a_ - (0.2 if k_ else 0), b_ + 0.2, R, fi=0.01 if k_ == 0 else 0.3, fo=0.3 if k_ < len(post) - 1 else 1.0, db=d_, hit=(k_ == 0))
    # ======== 第三章 38年复利账本：Crossing the Chasm（宏大、复利般推进）。“398 亿”前抽空 → 133.9 s 的全曲最大进入（全片最高潮）；
    #   随后用 6 秒慢慢退下，交给第四章
    t398 = WT('s28', '398')
    cue('chasm', ch('ch3') - 0.02, t398 - G, (t398, 133.9), fi=0.3, fo=0.10, db=-1.5, hit=True)
    cue('chasm', t398 - 0.02, ch('ch4') + 0.3, (t398, 133.9), fi=0.01, fo=6.0, db=2.0, hit=True)
    # ======== 第四章 他为什么不卖：Dark Times（低沉、破碎：泡沫与机会成本）；“那他为什么还不卖？”之后抽空，
    #   “因为生意没有变坏”换 Undaunted，坚定地回来（80.9 s 的进入）
    tok = WT('s40', '因为生意没有变坏')
    cue('dark', ch('ch4') - 0.02, tok - G, (ch('ch4'), 23.6), fi=0.3, fo=0.10, db=-2.0, hit=True)
    cue('undaunted', tok - 0.02, ch('ch5') + 0.3, (tok, 80.9), fi=0.01, fo=1.0, db=0.5, hit=True)
    # ======== 第五章 真正可以复制的：Clean Soul（钢琴的反思）。反过来想 → 逐条警示较轻；主题句“伟大企业”落在 73.7 s 的大进入；
    #   “时间，是优秀企业的朋友”与下期预告退成铺底；片尾 logo 落在 Five Armies 27.0 s 的齐奏（与片名首尾呼应）
    tgreat = WT('s47', '伟大企业')
    C0 = (tgreat, 73.7)
    cue('cleansoul', ch('ch5') - 0.02, S('s46') + 0.2, C0, fi=0.3, fo=0.4, db=-3.0, hit=True)
    cue('cleansoul', S('s46') - 0.2, tgreat - G, C0, fi=0.4, fo=0.10, db=-0.5)
    cue('cleansoul', tgreat - 0.02, S('s49') + 0.2, C0, fi=0.01, fo=0.6, db=2.0, hit=True)
    cue('cleansoul', S('s49') - 0.2, S('tease') + 0.3, C0, fi=0.6, fo=1.2, db=-4.0)          # “如今他走了”：收下来
    cue('cleansoul', S('tease') - 0.4, logo - G, C0, fi=0.6, fo=0.10, db=-8.0)
    cue('armies', logo - 0.02, TL['total'] + 0.5, (logo, 27.0), fi=0.01, fo=3.0, db=1.0, hit=True)
    HITS.extend([round(x, 3) for x in (t100, tlol, t398, tok, tgreat, logo)])


def render(t_from=0.0, t_to=None):
    plan()
    total = TL['total'] + 1.0
    N = int(total * SR); out = np.zeros((N, 2), np.float32)
    for c in CUES:
        if t_to is not None and c['Ta'] > t_to: continue
        x = load(c['name'], c['ta'], c['tb'], c['rate'])
        n = min(len(x), int((c['Tb'] - c['Ta']) * SR))
        x = x[:n].copy()
        if n > SR * 2:                                     # 曲段自身响度对齐到 −20 LUFS，再按能量曲线加 db
            import pyloudnorm as pyln
            lu = pyln.Meter(SR).integrated_loudness(x)
            if np.isfinite(lu): x *= 10 ** ((-20.0 - lu) / 20)
        x *= 10 ** (c['db'] / 20)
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
    if '--fetch' in sys.argv: fetch(); sys.exit()
    a, b = (map(float, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0.0, None))
    render(a, b)
