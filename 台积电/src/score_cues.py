"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代 score.py 的程序作曲。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
第二季第三期（台积电）曲目与卡点见 plan()。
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
    'volatile': ('Volatile Reaction.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'ice': ('Ice Flow.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'atlantean': ('Atlantean Twilight.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'floating': ('Floating Cities.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'ethervox': ('Ether Vox.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'lightless': ('Lightless Dawn.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'darkling': ('Darkling.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'cleansoul': ('Clean Soul.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'mesmerize': ('Mesmerize.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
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
    title = CH['title'][0]; ch = lambda k: CH[k][0]
    G = 0.42                                              # 重拍前的静默
    # ======== 开场：Volatile Reaction（152 拍，电子脉冲）
    #   h1 进入；“百分之八十六”落在曲中 17.08 s 的重音；“一股不剩”抽空（只剩旁白）；
    #   h3 夸奖时轻轻回来；“两百一十九亿”落在 81.72 s 乐队全开段；曲子 94–96 s 自然收薄，正好落在片名前，片名落在 132.83 s 的终段进入
    t86 = WT('h2', '百分之八十六'); t0 = WT('h2', '一股不剩'); t219 = WT('h4', '两百一十九亿')
    cue('volatile', S('h1') - 0.1, t0 - 0.3, (t86, 17.08), fi=0.6, fo=0.3, db=-2.0)
    HITS.append(round(t86, 3))
    cue('volatile', S('h3') - 0.1, t219 - G, (S('h3') - 0.1, 21.72), fi=0.6, fo=0.10, db=-4.0)
    cue('volatile', t219 - 0.02, title - 0.05, (t219, 81.72), fi=0.01, fo=0.10, db=0.0, hit=True)
    cue('volatile', title - 0.02, ch('ch1') + 1.6, (title, 132.83), fi=0.01, fo=1.2, db=2.0, hit=True)
    # ======== 第一章 快进快出：Ice Flow（144 拍，冷峻的拨奏）；章卡落在 0.89 s；“我不喜欢”前静默 → 43.76 s 的重音
    tl = WT('c1e', '我不喜欢')
    cue2('ice', ch('ch1') - 0.02, tl - G, (ch('ch1'), 0.89), (tl, 43.76), fi=0.01, fo=0.10, db=-2.0, hit=True)
    cue2('ice', tl - 0.02, ch('ch2') + 0.3, (ch('ch1'), 0.89), (tl, 43.76), fi=0.01, fo=1.0, db=0.0)
    HITS.append(round(tl, 3))
    # ======== 第二章 台积电从哪来：Atlantean Twilight（空灵、慢慢展开）；“二纳米”前静默 → 98.88 s 的乐队进入
    t2n = WT('c2e', '二纳米')
    cue('atlantean', ch('ch2') - 0.02, t2n - G, (ch('ch2'), 10.80), fi=0.3, fo=0.10, db=11.0, hit=True)
    cue('atlantean', t2n - 0.02, ch('ch3') + 0.3, (t2n, 98.88), fi=0.01, fo=1.0, db=6.0, hit=True)
    # ======== 第三章 它怎么赚钱：Floating Cities（明亮的合成器琶音）；“三十五元”落在 70.05 s 的重音；
    #   “代价是不停地砸钱”换成 Ether Vox 的低沉脉冲
    t35 = WT('c3g', '三十五元')
    #   分四段起伏：开头较轻 → “它卖的是晶圆”抬高 → “钱从哪来？”前抽空、压低 → “三十五元”前抽空再重拍（打破平直）
    tm3 = S('c3e'); F1, F2 = (ch('ch3'), 4.05), (t35, 70.05)
    cue2('floating', ch('ch3') - 0.02, S('c3c') + 0.2, F1, F2, fi=0.01, fo=0.4, db=-2.5, hit=True)
    cue2('floating', S('c3c') - 0.2, tm3 - 0.4, F1, F2, fi=0.4, fo=0.15, db=1.5)
    cue2('floating', tm3 - 0.02, S('c3f') + 0.2, F1, F2, fi=0.05, fo=0.4, db=-3.0)
    cue2('floating', S('c3f') - 0.2, t35 - G, F1, F2, fi=0.4, fo=0.10, db=0.5)
    cue2('floating', t35 - 0.02, S('c3h') - 0.1, F1, F2, fi=0.01, fo=0.6, db=3.0)
    HITS.extend([round(t35, 3), round(tm3, 3)])
    cue('ethervox', S('c3h') - 0.3, ch('ch4') + 0.3, (S('c3h') - 0.3, 0.06), fi=0.4, fo=1.0, db=-3.0)
    # ======== 第四章 护城河：Lightless Dawn 的展开段（慢起、越来越宏大）；章卡落在 169.49 s，“百分之七十二点五”落在 188.30 s；
    #   “跟不起的”前静默 → 218.95 s 的进入；设问“问题是”之前收掉
    t72 = WT('c4b', '百分之七十二点五'); tq = WT('c4e', '跟不起'); tw = WT('c4j', '问题是')
    cue2('lightless', ch('ch4') - 0.02, tq - G, (ch('ch4'), 169.49), (t72, 188.30), fi=0.01, fo=0.10, db=1.0, hit=True)
    HITS.append(round(t72, 3))
    #   第二道坎、第三道坎：每道坎前抽空 0.3 秒，一级比一级响（同一锚点，不重复段落）
    k2b, k3b = S('c4f'), S('c4g'); LA = (tq, 218.95)
    cue('lightless', tq - 0.02, k2b - 0.3, LA, fi=0.01, fo=0.12, db=1.0, hit=True)
    cue('lightless', k2b - 0.02, k3b - 0.3, LA, fi=0.05, fo=0.12, db=3.0)
    cue('lightless', k3b - 0.02, tw - 0.3, LA, fi=0.05, fo=0.5, db=4.5)
    HITS.extend([round(k2b, 3), round(k3b, 3)])
    # ======== 第五章 护城河外面：Darkling（低沉、悬疑）；章卡落在 58.33 s；回顾日本商社换 Clean Soul 的钢琴；
    #   “护城河挡得住”落在 Darkling 140.62 s；台积电在分散时，第三章的 Floating Cities 回来（主题再现）
    tm = WT('c5f', '护城河挡得住')
    cue('darkling', ch('ch5') - 0.02, S('c5e') - 0.1, (ch('ch5'), 58.33), fi=0.01, fo=0.6, db=-1.0, hit=True)
    cue('cleansoul', S('c5e') - 0.4, tm - G, (S('c5e') - 0.4, 0.36), fi=0.05, fo=0.12, db=12.0)
    cue('darkling', tm - 0.02, S('c5g') - 0.1, (tm, 140.62), fi=0.01, fo=0.8, db=0.0, hit=True)
    cue('floating', S('c5g') - 0.4, ch('ch6') + 0.3, (S('c5g') - 0.4, 108.04), fi=0.4, fo=1.0, db=0.0)
    # ======== 第六章 卖飞了吗：Mesmerize（电子 + 弦乐）；章卡落在 103.44 s，“两百一十九亿”落在 112.09 s
    t219b = WT('c6a', '两百一十九亿')
    cue2('mesmerize', ch('ch6') - 0.02, ch('ch7') + 0.3, (ch('ch6'), 103.44), (t219b, 112.09), fi=0.01, fo=1.0, db=3.0, hit=True)
    HITS.append(round(t219b, 3))
    # ======== 第七章 带走什么：Clean Soul；“三件事”做成三级台阶（第一 −7、第二 −4、第三 −1 dB），“再好的公司”落在 36.98 s 的大进入
    k2, k3, te = S('c7c'), S('c7d'), WT('c7e', '再好的公司')
    A1, A2 = (ch('ch7'), 9.00), (te, 36.98)
    cue2('cleansoul', ch('ch7') - 0.02, k2 + 0.15, A1, A2, fi=0.02, fo=0.3, db=6.0, hit=True)
    cue2('cleansoul', k2 - 0.15, k3 + 0.15, A1, A2, fi=0.3, fo=0.3, db=9.0)
    cue2('cleansoul', k3 - 0.15, te - G, A1, A2, fi=0.3, fo=0.10, db=12.0)
    cue2('cleansoul', te - 0.02, S('p1') - 0.2, A1, A2, fi=0.01, fo=0.6, db=6.0)
    HITS.extend([round(k2, 3), round(k3, 3), round(te, 3)])
    # ======== 下期预告：第一章的 Ice Flow 回来；logo 落在 89.18 s 的重新进入
    logo = TL['logo']
    cue2('ice', S('p1') - 0.3, TL['total'] + 0.5, (S('p1') - 0.3, 68.61), (logo, 89.18), fi=0.5, fo=3.0, db=0.0)
    HITS.append(round(logo, 3))


def render(t_from=0.0, t_to=None):
    plan()
    total = TL['total'] + 1.0
    N = int(total * SR); out = np.zeros((N, 2), np.float32)
    for c in CUES:
        if t_to is not None and c['Ta'] > t_to: continue
        x = load(c['name'], c['ta'], c['tb'], c['rate'])
        n = min(len(x), int((c['Tb'] - c['Ta']) * SR))
        x = x[:n] * 10 ** (c['db'] / 20)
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
