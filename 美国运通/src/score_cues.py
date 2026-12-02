"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代 score.py 的程序作曲。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
《银行赚 13%，它凭什么赚 30%？——巴菲特持有三十年的美国运通》（第一季收官，按第二季标准重做）曲目与卡点见 plan()。
每个 cue 的响度先按曲段自身积分响度对齐到 −20 LUFS，再加 db（能量曲线的相对起伏），不同曲子之间不会忽大忽小。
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
    'interloper': ('Interloper.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'armies': ('Five Armies.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'vigil': ('Night Vigil.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'hope': ('Lasting Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'vale': ('Ascending the Vale.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'movement': ('Movement Proposition.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'deliberate': ('Deliberate Thought.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'agenda': ('Hidden Agenda.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'undaunted': ('Undaunted.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'bossa': ('Bossa Antigua.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'investigations': ('Investigations.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'heroic': ('Heroic Age.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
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
    so0, so1 = S('sot_open') - SEG['sot_open']['lead'], E('sot_open')
    st0, st1 = S('sot_trick') - SEG['sot_trick']['lead'], E('sot_trick')
    # ======== 开场：Interloper（暗涌、逐步加厚）。h1 轻起 → 巴菲特原声下只留铺底 → h2 从曲子的收薄处重新起势 →
    #   “百分之二十二点一”落在 53.1 s 的乐队全开 → 两个问题一路推高 → 片名前抽空，片名落在 Five Armies 14.2 s 的齐奏
    t22 = WT('h3', '百分之二十二点一')
    #   （巴菲特去世后）开场第一句是伯克希尔的公告：只留 Lasting Hope 开头很轻的钢琴，h1 起 Interloper 再进入
    cue('hope', S('h0') - 0.8, S('h1') + 0.3, (S('h0') - 0.8, 0.0), fi=1.2, fo=0.8, db=-9.0)
    cue('interloper', S('h1') - 0.4, so1 - 5.6, (S('h1') - 0.4, 1.8), fi=0.6, fo=3.0, db=-5.0)    # 原声最后几秒抽空，h2 再起
    cue('interloper', S('h2') - 0.3, t22 - G, (t22, 53.1), fi=0.8, fo=0.10, db=-3.0)
    cue('interloper', t22 - 0.02, title - G, (t22, 53.1), fi=0.01, fo=0.10, db=0.5, hit=True)
    cue('armies', title - 0.02, ch('ch1') + 0.6, (title, 14.2), fi=0.01, fo=0.9, db=2.0, hit=True)
    # ======== 第一章 色拉油里的信任：Night Vigil（悬疑）。章卡落在曲首 2.9 s 的强起；“三十七美元”前抽空 → 75.6 s 的重音（股价崩）；
    #   “照用不误”抽空后换 Lasting Hope（信任没丢，暖起来），一直铺到 2023 年信的引语卡与章末设问
    t37 = WT('c1e', '三十七美元'); tok = WT('c1g', '照用不误')
    #   曲子 28–40 s 是一段近乎无声的过门：开头两句用曲首 2.9 s 的强起，c1c 起从 41 s 之后接上，跳过这段空洞
    cue('vigil', ch('ch1') - 0.02, S('c1c') + 0.2, (ch('ch1'), 2.9), fi=0.01, fo=0.4, db=-1.0, hit=True)
    cue('vigil', S('c1c') - 0.2, t37 - G, (t37, 75.6), fi=0.4, fo=0.10, db=-1.0)
    cue('vigil', t37 - 0.02, tok - G, (t37, 75.6), fi=0.01, fo=0.12, db=1.0, hit=True)
    cue('hope', tok - 0.02, ch('ch2') + 0.3, (tok, 38.9), fi=0.05, fo=1.0, db=-3.0, hit=True)
    # ======== 第二章 一个闭环：Ascending the Vale（明亮、逐步展开）。章卡落在 17.8 s；“闭环”落在 48.2 s 的进入
    tloop = WT('c2c', '闭环')
    cue2('vale', ch('ch2') - 0.02, tloop - G, (ch('ch2') + 0.6, 17.8), (tloop, 48.2), fi=0.3, fo=0.10, db=-2.0, hit=True)
    VA = ((ch('ch2') + 0.6, 17.8), (tloop, 48.2))
    cue2('vale', tloop - 0.02, S('c2f') + 0.2, *VA, fi=0.01, fo=0.4, db=0.0, hit=True)
    cue2('vale', S('c2f') - 0.2, ch('ch3') + 0.3, *VA, fi=0.4, fo=1.0, db=-3.5)      # 飞轮一段收轻，留给第三章开头的重拍
    # ======== 第三章 账本：Movement Proposition。章卡落在 2.0 s，“分水岭”一带经过 39.4 / 47.0 s 的两次加厚；
    #   “三点八美元”前抽空 → 116.2 s 的全曲最强进入；“风险呢？”起换 Deliberate Thought（冷静下来看风险与成本）
    t38 = WT('c3e', '三点八美元'); tcost = S('c3h')
    #   前半段做三档起伏（打破平直）：拆收入时轻 → “净利息收入”再收一点 → “分水岭”抬起来
    MV = (ch('ch3'), 2.0)
    cue('movement', ch('ch3') - 0.02, S('c3b') + 0.2, MV, fi=0.01, fo=0.4, db=0.0, hit=True)
    cue('movement', S('c3b') - 0.2, S('c3c') + 0.2, MV, fi=0.4, fo=0.4, db=-3.0)
    cue('movement', S('c3c') - 0.2, S('c3d') + 0.2, MV, fi=0.4, fo=0.4, db=-6.0)
    cue('movement', S('c3d') - 0.2, t38 - G, MV, fi=0.4, fo=0.10, db=0.0)
    cue('movement', t38 - 0.02, S('c3g') + 0.3, (t38, 116.2), fi=0.01, fo=1.0, db=1.5, hit=True)
    cue('deliberate', S('c3g') - 0.3, ch('ch4') + 0.3, (S('c3g') - 0.3, 0.0), fi=0.5, fo=1.0, db=-4.0)
    # ======== 第四章 Costco 走了以后：Hidden Agenda（谈判的暗流）。章卡落在 22.3 s；“不再续约”前抽空 → 58.7 s 的重音；
    #   “失去 Costco 以后”换 Undaunted（重新出发），“差不多三倍”落在 80.9 s 的进入
    tcut = WT('c4c', '不再续约'); t3x = WT('c4g', '差不多三倍')
    cue('agenda', ch('ch4') - 0.02, tcut - G, (ch('ch4'), 22.3), fi=0.01, fo=0.10, db=-2.0, hit=True)
    cue('agenda', tcut - 0.02, S('c4f') - 0.5, (tcut, 58.7), fi=0.01, fo=0.6, db=0.0, hit=True)
    cue('undaunted', S('c4f') - 0.6, t3x - G, (t3x, 80.9), fi=0.6, fo=0.10, db=-1.0)
    cue('undaunted', t3x - 0.02, ch('ch5') + 0.3, (t3x, 80.9), fi=0.01, fo=1.0, db=1.0, hit=True)
    # ======== 第五章 面子与里子：Bossa Antigua（贵宾厅里的从容）。章卡落在 19.9 s；“面子……里子”的转折处抽空，
    #   “里子把人留下来”落在 156.5 s 的进入
    tkeep = WT('c5k', '里子把人留下来')
    cue('bossa', ch('ch5') - 0.02, S('c5f') - 0.35, (ch('ch5'), 19.9), fi=0.01, fo=0.3, db=-2.0, hit=True)
    cue('bossa', S('c5f') - 0.1, tkeep - G, (tkeep, 156.5), fi=0.4, fo=0.10, db=-1.0)
    cue('bossa', tkeep - 0.02, ch('ch6') + 0.3, (tkeep, 156.5), fi=0.01, fo=1.0, db=1.0, hit=True)
    # ======== 第六章 要盯住的四件事：Investigations（冷静的悬疑）。章卡落在 7.6 s；“三个数”一句落在 61.2 s 的进入
    cue2('investigations', ch('ch6') - 0.02, ch('ch7') + 0.3, (ch('ch6'), 7.6), (S('c6f'), 61.2), fi=0.01, fo=1.0, db=-1.0, hit=True)
    # ======== 第七章 三家公司，一个答案：Heroic Age。章卡落在 4.2 s；巴菲特原声下换 Clean Soul 开头的钢琴铺底；
    #   “六十年”一句从 40 s 的再起势接上，logo 落在 52.7 s 的齐奏
    cue('heroic', ch('ch7') - 0.02, st0 + 0.3, (ch('ch7'), 4.2), fi=0.01, fo=1.0, db=0.0, hit=True)
    cue('cleansoul', st0 - 0.4, st1 + 0.6, (st0 - 0.4, 1.0), fi=0.8, fo=0.8, db=-6.0)
    HA = (logo, 52.7)
    cue('heroic', S('c7d') - 0.6, S('c7e') + 0.2, HA, fi=0.8, fo=0.6, db=1.0)
    cue('heroic', S('c7e') - 0.2, logo - G, HA, fi=0.6, fo=0.10, db=-4.0)            # “如今他走了”：收下来
    cue('heroic', logo - 0.02, TL['total'] + 0.5, HA, fi=0.01, fo=3.0, db=1.0)
    HITS.extend([round(x, 3) for x in (t22, t37, tloop, t38, tcut, t3x, tkeep, logo)])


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
