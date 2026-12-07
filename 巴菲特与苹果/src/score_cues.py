"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代第一版 Lyria 生成配乐的剪辑方案。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
《十年苹果——巴菲特为什么卖掉了大半》第二版（按第二季标准重做，取代第一版 Lyria 生成配乐）曲目与卡点见 plan()。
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
    'move': ('Movement Proposition.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'cleansoul': ('Clean Soul.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'armies': ('Five Armies.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'floating': ('Floating Cities.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'shiny': ('Shiny Tech.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'plans': ('Plans in Motion.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'heroic': ('Heroic Age.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'decisions': ('Decisions.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'deliberate': ('Deliberate Thought.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'unans': ('Unanswered Questions.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'hope': ('Eternal Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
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
    # ======== 开场：Movement Proposition 的脉冲直接起势（“创下历史新高”）；巴菲特去世的公告一句收住，只留 Clean Soul 开头的钢琴；
    #   “最新的持仓报告”从 Movement Proposition 94 s 起的低处重新蓄力，116.2 s 的全奏落在“假如一股不卖”；“卖错了吗？”之后静默 → 片名落在 Five Armies 14.2 s 的齐奏
    tif = WT('h4', '假如'); twrong = WT('h6', '卖错了吗')
    cue('move', 0.2, S('h2') - 0.25, (S('h1') - 0.15, 2.0), fi=0.6, fo=0.9, db=-2.0, hit=True)
    cue('cleansoul', S('h2') - 0.5, S('h3') + 0.4, (S('h2') - 0.5, 0.5), fi=1.0, fo=0.8, db=-9.0)
    cue('move', S('h3') - 0.3, tif - G, (tif, 116.2), fi=0.8, fo=0.10, db=-3.0)
    cue('move', tif - 0.02, twrong + 0.9, (tif, 116.2), fi=0.01, fo=0.5, db=-0.5, hit=True)
    cue('armies', title - 0.02, ch('ch1') + 0.7, (title, 14.2), fi=0.01, fo=1.0, db=2.0, hit=True)
    # ======== 第一章 看懂一部手机：段永平一线用 Floating Cities（明亮、好奇）；伯克希尔买入起换 Shiny Tech（科技感、逐级推进），
    #   “苹果，成了它的第一大持仓”前抽空，落在 Shiny Tech 125.2 s 的全曲高点；段永平晚餐与“翻盖手机退役”随高点后的回落收住
    #   能量自检（docs/配乐能量曲线.png）发现两段 20 秒平直：段永平登场到拍下午餐抬一档、讲回晚餐前回落；
    #   “被看淡”与冰雪皇后、家具城两件小事退一档、“大举买入”抬一档，“统觉团”起再推回去（同一锚点，交叉淡化，曲子不断）
    F0 = (ch('ch1'), 2.25)
    cue('floating', ch('ch1') - 0.02, S('c1d') + 0.2, F0, fi=0.4, fo=1.0, db=-3.5, hit=True)
    cue('floating', S('c1d') - 0.8, S('c1g') + 0.4, F0, fi=1.0, fo=1.2, db=-0.5)
    cue('floating', S('c1g') - 0.8, S('c1j') - 0.3, F0, fi=1.2, fo=1.2, db=-3.0)
    tfirst = WT('c1p', '苹果，成了')
    S0 = (S('c1j') - 0.2, 5.97)
    cue('shiny', S('c1j') - 0.5, S('c1o') + 0.3, S0, fi=0.5, fo=1.0, db=-2.0, hit=True)
    cue('shiny', S('c1o') - 0.7, S('c1k') + 0.3, S0, fi=1.0, fo=1.0, db=-5.0)         # “正被市场看淡”
    cue('shiny', S('c1k') - 0.7, S('c1l') + 0.3, S0, fi=1.0, fo=1.0, db=-0.5)         # “亲自出手，大举买入”
    cue('shiny', S('c1l') - 0.7, S('c1n') + 0.3, S0, fi=1.0, fo=1.2, db=-5.0)         # 冰雪皇后、家具城两件小事
    cue('shiny', S('c1n') - 0.9, tfirst - G, S0, fi=1.2, fo=0.10, db=-1.5)
    cue('shiny', tfirst - 0.02, ch('ch2') + 0.3, (tfirst, 125.2), fi=0.01, fo=1.0, db=0.5, hit=True)
    # ======== 第二章 买的是生意：Plans in Motion（稳步推进的弦乐脉动）。前半（三大生意、最好的生意）较轻；
    #   股息与透视盈余抬一档；“回购还有一个效果”再抬一档
    P0 = (ch('ch2'), 1.79)
    cue('plans', ch('ch2') - 0.02, S('c2f') + 0.2, P0, fi=0.05, fo=0.4, db=-3.5, hit=True)
    cue('plans', S('c2f') - 0.2, S('c2k') + 0.2, P0, fi=0.4, fo=0.4, db=-1.5)
    cue('plans', S('c2k') - 0.2, ch('ch3') + 0.3, P0, fi=0.4, fo=1.0, db=0.0)
    # ======== 第三章 十年账本：Heroic Age 开篇（市值近半）；“真正的减持来了”换 Decisions 的急促弦乐；
    #   “算算总账”回到 Heroic Age 的低谷蓄力，52.5 s 的全奏落在“合计约 2320 亿美元”（全片最高潮），年化对比随之推进
    tsum = WT('c3h', '合计')
    cue('heroic', ch('ch3') - 0.02, S('c3d') - 0.25, (ch('ch3'), 4.0), fi=0.05, fo=0.6, db=-2.0, hit=True)
    cue('decisions', S('c3d') - 0.35, S('c3g') - 0.2, (S('c3d') - 0.35, 2.0), fi=0.2, fo=0.6, db=-3.5)
    cue('heroic', S('c3g') - 0.4, tsum - G, (tsum, 52.5), fi=0.6, fo=0.10, db=-3.0)
    cue('heroic', tsum - 0.02, ch('ch4') + 0.3, (tsum, 52.5), fi=0.01, fo=5.0, db=1.5, hit=True)
    # ======== 第四章 他为什么卖：Deliberate Thought（沉思）；“那么，卖错了吗？”之后用 Unanswered Questions 41–44 s 的空拍抽空，
    #   45.2 s 的进入落在“2023 年第四季度以来卖出的……”
    twr = WT('c4h', '二零二三年')
    cue('deliberate', ch('ch4') - 0.02, S('c4h') - 0.3, (ch('ch4'), 1.0), fi=0.3, fo=0.6, db=-3.0, hit=True)
    cue('unans', S('c4h') - 0.3, ch('ch5') + 0.3, (twr, 45.2), fi=0.3, fo=1.0, db=-2.0, hit=True)
    # ======== 第五章 卖与不卖：Eternal Hope 的钢琴独奏铺底（可口可乐回顾、段永平、库克）；82.7 s 弦乐全奏进入落在
    #   “这十年，留下了四条朴素的道理”；主题句之后收下来，“如今，他走了”只留很轻的铺底；片尾 logo 落在 Five Armies 27.0 s 的齐奏（与片名首尾呼应）
    tten = WT('c5f', '这十年')
    H0 = (tten, 82.7)
    cue('hope', ch('ch5') - 0.02, tten - G, H0, fi=0.4, fo=0.10, db=-1.0, hit=True)
    cue('hope', tten - 0.02, S('c5m') + 0.2, H0, fi=0.01, fo=0.8, db=1.0, hit=True)
    cue('hope', S('c5m') - 0.2, S('tease') + 0.3, H0, fi=0.6, fo=1.2, db=-6.0)
    cue('hope', S('tease') - 0.4, logo - G, H0, fi=0.6, fo=0.10, db=-8.0)
    cue('armies', logo - 0.02, TL['total'] + 0.5, (logo, 27.0), fi=0.01, fo=3.0, db=1.0, hit=True)
    HITS.extend([round(x, 3) for x in (tif, tfirst, tsum, twr, tten, logo)])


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
