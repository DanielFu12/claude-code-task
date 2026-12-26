"""《一块五的热狗》配乐第二版（2026-12-26 用户：“重做Costco这一期的横版视频，修改配乐”；旧版程序作曲作废。做法同家具城、GEICO、怡安、比亚迪、伯克希尔的 src/score2.py）
原则：一章一首完整的曲子，从头进、按故事推，用乐曲自己的段落收尾；全片 9 段、8 首，前五期都没有用过。
· 曲目：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0；源文件在 work/music_sb/，不入库。
· 锚点 (片中时刻 T, 曲中时刻 m)：乐曲自己的段落点（加厚、全奏、落空）落在故事的转折上；对不上的长度整小节地跳过或重复，转接点由程序在小节线上找，零头用变速不变调吸收。
· 主题动机：The Miracle of Flight。片名卡上它的全奏扬起来一次；第七章整章只用这一首，从安静处一路升上去，“一盒年年涨价的糖，一根四十年不涨价的热狗”全奏回来，片尾 logo 落在它最后一次重拍上。
· 小节网格用 src/grid_fit.py 核过，再用和声循环周期核对（每首的和声周期都是小节的 2、4 或 8 倍）。
python3 src/score2.py plan       → 只排位置；不带参数 → work/music/score_raw.wav、cues2.json、beats.json
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mus
from kit import S, E, WT, CH, TL
SR = 48000
# 曲：(曲名, 每拍秒, 小节拍数, 某个小节线的曲中时刻)
G = {'clarion': ('Clarion', .56255, 4, 1.058), 'the-miracle-of-flight': ('The Miracle of Flight', .75648, 4, .714), 'felicity': ('Felicity', .75008, 4, .683), 'soar': ('Soar', .56260, 4, 1.153),
     'golden-hour': ('Golden Hour', .60033, 4, 1.676), 'helios': ('Helios', .81828, 4, 1.117), 'ride-the-wind': ('Ride the Wind', .92342, 4, 1.295), 'solace': ('Solace', .59997, 4, 1.123)}
c = lambda k: CH[k][0]; B = lambda k, n: G[k][3] + n * G[k][1] * G[k][2]          # 第 n 条小节线
LOGO = c('end') + 2.0; FIN = S('c7g') - .03; MF = 'the-miracle-of-flight'        # 片尾 logo 出现；“一盒年年涨价的糖”开口
def cues():
    """曲, 起音淡入, 结尾淡出, 锚点 [(T, m, 说明)…]；第一个是进、最后一个是出；说明以 * 开头的是卡点"""
    return [
    ('clarion', .05, 1.6, [(.03, B('clarion', 0), '被劫持的飞机'), (S('h4') - .03, B('clarion', 12), '*走的却是相反的路：加厚', 'wide'), (c('title') - .9, None, '')]),
    (MF, 1.0, .5, [(c('title') - 1.6, None, '动机：吸一口气'), (c('title'), B(MF, 47), '*片名：全奏'), (c('ch1') + .1, None, '')]),
    ('felicity', .05, 1.6, [(c('ch1') + .1, B('felicity', 0), '一块五的热狗'), (S('c1b') - .03, B('felicity', 4), '*物价涨到三倍：加厚', 'wide'), (c('ch2') + .1, None, '')]),
    ('soar', .1, 1.6, [(c('ch2') + .03, B('soar', 10), '圣地亚哥'), (S('c2h') - .03, B('soar', 40), '*徒弟和师傅走到一起：全奏', 'wide'), (c('ch3') + .05, None, '')]),
    ('golden-hour', .05, 1.8, [(c('ch3') + .03, B('golden-hour', 37), '省下来的钱'), (S('c3f') - .03, B('golden-hour', 62), '反面的例子：退下来', 'wide'), (S('c3h') - .03, B('golden-hour', 90), '*规模经济共享：全奏', 'wide'), (c('ch4') + .4, None, '')]),
    ('helios', .05, 1.8, [(c('ch4') + .03, B('helios', 0), '算一笔账'), (c('ch5') + .3, None, '')]),
    ('ride-the-wind', .05, 1.8, [(c('ch5') + .03, B('ride-the-wind', 0), '谁在这里买东西'), (S('c5f') - .03, B('ride-the-wind', 19), '*到了中国，反了过来：加厚', 'wide'), (S('c5l') - .03, B('ride-the-wind', 50), '*回头再看 Costco：全奏', 'wide'), (c('ch6') + .4, None, '')]),
    ('solace', .1, 2.0, [(c('ch6') + .03, B('solace', 104), '回到芒格'), (S('c6e') - .03, B('solace', 128), '一股没卖：乐曲自己的尾声', 'wide'), (c('ch7') + .3, None, '')]),
    (MF, .3, 3.0, [(c('ch7') + .03, B(MF, 12), '动机回来：从安静处起', 'wide'), (FIN, B(MF, 47), '*一盒糖，一根热狗：全奏', 'wide'), (LOGO, B(MF, 64), '*片尾：最后一次重拍', 'wide'), (TL['total'] - .05, None, '')])]
SNAP = [('h1', '劫持了'), ('h2', '那就先'), ('h3', '一直到'), ('h4', '商品毛利率'), ('h5', '九十二亿'), ('c1a', '一块五'), ('c1c', '我就宰'), ('c1d', '自己建厂'), ('c1e', '四点五亿'), ('c1f', '两只'), ('c1g', '从哪来'),
        ('c2a', '索尔'), ('c2b', '他叫'), ('c2c', '挤出'), ('c2d', '旧飞机库'), ('c2e', '马路对面'), ('c2f', '第一家'), ('c2g', '借'), ('c2i', '归谁'), ('c3a', '三万'), ('c3b', '进价'), ('c3d', '百分之十四'), ('c3e', '实际的'), ('c3f', '不灵'), ('c3g', '自己主动'),
        ('c4a', '算一笔'), ('c4b', '五十八亿'), ('c4c', '净利润'), ('c4d', '一半'), ('c4e', '续费率'), ('c4f', '九个'), ('c4g', '已经卖掉'), ('c4h', '九百三十九'), ('c5a', '并不穷'), ('c5b', '一次拿'), ('c5c', '一笔算得清'), ('c5d', '三点三亿'), ('c5e', '百分之二十八'), ('c5f', '七十家'), ('c5g', '二十二万'), ('c5h', '说不续'), ('c5i', '七月'), ('c5j', '十家'), ('c5k', '一百三十一'),
        ('c6a', '推荐了'), ('c6b', '一头栽'), ('c6c', '三年后'), ('c7d', '四十多倍'), ('c7e', '三件事')]
def snap(k, pc):
    """把 SNAP 里的词对到小节线（不够近就用第三拍、最后才用弱拍），两侧变速都不超过 ±3.3%；锚点和转接点不动"""
    name, L, nb, ph = G[k]; on = mus.analyse(k)['on']; q95 = np.percentile(on, 97); out = []
    for i, w in SNAP:
        T = WT(i, w) - .03
        for n, (a, b, m, r) in enumerate(pc):
            if not a + 4 < T < b - 2: continue
            best = None; mT = m + (T - a) * r; me = m + (b - a) * r; free = n == len(pc) - 1
            for h in np.arange(np.floor((mT - 4 - ph) / (L * nb)) * nb, np.ceil((mT + 4 - ph) / (L * nb)) * nb + 1):
                x = ph + h * L; r1 = (x - m) / (T - a); r2 = r if free else (me - x) / (b - T)
                if max(abs(r1 - 1), abs(r2 - 1)) > .035: continue
                v = min(on[max(int((x - .06) * mus.FR), 0):int((x + .1) * mus.FR)].max() / q95, 1.2) - (0 if h % nb == 0 else .15 if h % nb == nb / 2 else .5) - 500 * ((r1 - 1) ** 2 + (r2 - 1) ** 2)
                if best is None or v > best[0]: best = (v, x, r1, r2)
            if best: pc[n:n + 1] = [[a, T, m, best[2]], [T, b, best[1], best[3]]]; out.append((T, best[1], w))
            else: print('  未对上', name, i, w)
            break
    return out
_dm = {}
def dmat(k):
    """每两条小节线 a、b 之间的转接差异：a 处切走、接到 b 处，前后各 4 拍的和声（占大头）、音色、力度都要像"""
    if k in _dm: return _dm[k]
    name, L, nb, ph = G[k]; A = mus.analyse(k); D = A['D']; F = mus.FR / 4; q = A['ch'][:, :A['ch'].shape[1] // 4 * 4].reshape(12, -1, 4).sum(2); b0 = ph - np.floor(ph / L) * L; n = int((A['dur'] - b0) / L) - 1
    ix = [slice(int((b0 + i * L) * F), max(int((b0 + (i + 1) * L) * F), int((b0 + i * L) * F) + 1)) for i in range(n)]; c_ = np.stack([q[:, x].sum(1) for x in ix]); c_ /= np.linalg.norm(c_, axis=1)[:, None] + 1e-9; d_ = np.stack([D[:, x].mean(1) for x in ix])
    X = (1 - c_ @ c_.T) * 2.2 + np.abs(d_[:, None] - d_[None]).mean(2) / 14; o = int(round((ph - b0) / L)) % nb; bi = np.arange(o, n, nb); Y = np.full((len(bi), len(bi)), 9.)
    for i, x in enumerate(bi):
        for j, y in enumerate(bi):
            if min(x, y) >= 4 and max(x, y) + 4 <= n: Y[i, j] = np.mean([X[x + v, y + v] for v in range(-4, 4)])
    _dm[k] = (b0 + bi * L, Y, L * nb); return _dm[k]
def route(k, an):
    """→ 连续片段 [(T0, T1, m0, rate)]，接点 [(T, 从 m, 到 m, 差异)]；锚点之间最多转接两次，只在小节线上"""
    t, Y, bar = dmat(k); an = [list(a) for a in an]; pc = []; J = []; rates = []; fx = [i for i, a in enumerate(an) if a[1] is not None]
    for i, j in zip(fx, fx[1:]):
        (T0, m0), (T1, m1) = an[i][:2], an[j][:2]; opt = an[j][3] if len(an[j]) > 3 else None; dT, dm = T1 - T0, m1 - m0; best = (9e9,)
        if opt == 'cut': pc.append([T0, T1, m0, 1.0]); J.append((T1, m0 + dT, m1, 0.0)); rates.append(1.0); continue
        for n in range(-24, 200):
            r = (dm - n * bar) / dT
            if not (.955 if opt == 'wide' else .967) < r < (1.045 if opt == 'wide' else 1.03): continue
            p = 400 * (r - 1) ** 2; at = lambda a, sk: T0 + (a - sk - m0) / r                        # sk：到这一刻为止已经跳过的曲中长度
            if n == 0: best = min(best, (p * .5, r, []), key=lambda z: z[0]); continue
            ok = lambda T: (T0 + 7.5 < T < T1 - 2.5) if opt in (None, 'wide') else opt[0] < T < opt[1]
            for x in range(len(t)):
                if not ok(at(t[x], 0)): continue
                if 0 <= x + n < len(t) and p + Y[x, x + n] ** 2 < best[0]: best = (p + Y[x, x + n] ** 2, r, [(t[x], t[x + n], Y[x, x + n])])
                if opt not in (None, 'wide'): continue
                for y in range(len(t)):                                                                 # 第一跳 x→y，第二跳在 z 处补足
                    n1 = y - x; n2 = n - n1; c1 = p + Y[x, y] ** 2 + .1
                    if n1 == 0 or n2 == 0 or c1 >= best[0]: continue
                    z = np.arange(y + 4, len(t)); z = z[(z + n2 >= 0) & (z + n2 < len(t))]; z = z[[ok(at(t[q], n1 * bar)) for q in z]] if len(z) else z
                    if len(z):
                        v = Y[z, z + n2]; w = int(v.argmin()); s_ = c1 + v[w] ** 2
                        if s_ < best[0]: q = z[w]; best = (s_, r, [(t[x], t[y], Y[x, y]), (t[q], t[q + n2], v[w])])
        assert best[0] < 5, (k, T0, T1, best); _, r, js = best; rates.append(r); T, m = T0, m0
        for a, b, v in js: Tj = T + (a - m) / r; pc.append([T, Tj, m, r]); J.append((float(Tj), float(a), float(b), round(float(v), 2))); T, m = Tj, b
        pc.append([T, T1, m, r])
    if len(fx) == 1: T, m = an[fx[0]][:2]; rates = [1.0]; pc = [[T, an[-1][0], m, 1.0]]; an[-1][1] = 0 if an[-1][1] is None else an[-1][1]
    if an[0][1] is None: d = pc[0][0] - an[0][0]; m = pc[0][2] - d * pc[0][3]; assert m > 0, (k, m); pc[0] = [an[0][0], pc[0][1], m, pc[0][3]]
    if an[-1][1] is None: T1 = pc[-1][1]; pc.append([T1, an[-1][0], pc[-1][2] + (T1 - pc[-1][0]) * pc[-1][3], 1.0])
    return pc, J, rates
_w = {}
def src(k): _w.setdefault(k, None); _w[k] = mus.dec(f'work/music_sb/{k}.mp3', SR, 2) if _w[k] is None else _w[k]; return _w[k]
def piece(k, T0, T1, m0, r, pre, post):
    """取一段（前后多取 pre / post 秒用来交叉淡化），变速不变调"""
    x = src(k); a, b = m0 - pre * r, m0 + (T1 - T0 + post) * r; pad = .5; i0, i1 = int(round((a - pad) * SR)), int(round((b + pad) * SR)); z = np.zeros((i1 - i0, 2), np.float32); s = max(i0, 0); e = min(i1, len(x)); z[s - i0:e - i0] = x[s:e]
    if abs(r - 1) > 5e-4:
        y = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', f'rubberband=tempo={r:.6f}:transients=smooth:detector=soft:window=standard:channels=together:pitchq=quality', '-f', 'f32le', '-'], input=z.tobytes(), capture_output=True, check=True).stdout; z = np.frombuffer(y, np.float32).reshape(-1, 2)
    q = int(round(pad / r * SR)); n = int(round((T1 - T0 + pre + post) * SR)); y = z[q:q + n]; return np.pad(y, ((0, n - len(y)), (0, 0)))
def build(cue):
    k, fi, fo, an = cue; pc, J, rates = route(k, an); sn = snap(k, pc); T0, T1 = pc[0][0], pc[-1][1]; N = int(round((T1 - T0) * SR)); out = np.zeros((N + SR, 2), np.float32); jt = {round(j[0], 3) for j in J}; L = G[k][1]
    for i, (a, b, m, r) in enumerate(pc):
        xa = 0 if i == 0 else (min(L * .8, .6) if round(a, 3) in jt else .02); xb = 0 if i == len(pc) - 1 else (min(L * .8, .6) if round(b, 3) in jt else .02)
        pa, pb = (xa * .9, xb * .1); y = piece(k, a, b, m, r, pa, pb).copy(); na, nb_ = int(xa * SR), int(xb * SR)          # 交叉淡化放在小节线之前收完，重拍本身是干净的
        if na: y[:na] *= np.sin(np.linspace(0, np.pi / 2, na))[:, None]
        if nb_: y[-nb_:] *= np.cos(np.linspace(0, np.pi / 2, nb_))[:, None]
        p = int(round((a - pa - T0) * SR)); s = max(-p, 0); e = min(len(out), p + len(y)); out[p + s:e] += y[s:e - p]
    out = out[:N]; f = max(int(fi * SR), 64); out[:f] *= (np.linspace(0, 1, f) ** 1.3)[:, None]; f = int(fo * SR); out[-f:] *= (np.linspace(1, 0, f) ** 1.4)[:, None]
    return dict(k=k, T0=T0, T1=T1, pc=pc, J=J, rates=[p[3] for p in pc], an=an, sn=sn), out
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    C = cues(); TT = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'
    if len(sys.argv) > 1 and sys.argv[1] == 'plan':
        for q in C: pc, J, r = route(q[0], q[3]); sn = snap(q[0], pc); r = [p[3] for p in pc]; print([(round(a[0], 1), a[2]) for a in sn], '|', G[q[0]][0], '|', ' '.join(f'{TT(a)}←{TT(m)}' for a, b, m, _ in pc), '| 变速', [round((x - 1) * 100, 1) for x in r], '| 转接', [(TT(j[0]), TT(j[1]) + '→' + TT(j[2]), j[3]) for j in J])
        sys.exit()
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(build, C))
    N = int((TL['total'] + 1) * SR); mix = np.zeros((N, 2), np.float32); import pyloudnorm as pyln; M = pyln.Meter(SR); T = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'
    for d, y in R:
        # 慢速电平：7 秒窗，7 dB 以内的起伏留六成半，更轻的地方才托起来；重拍处不动
        h = SR // 10; e = np.array([np.mean(y[max(j - 35 * h, 0):j + 35 * h] ** 2) for j in range(0, len(y), h)]) + 1e-8; e = 10 * np.log10(e); ref = np.percentile(e, 75); d_ = ref - e; g = np.clip(.35 * np.minimum(d_, 7) + .85 * np.maximum(d_ - 7, 0), -2, 26)
        y = y * (10 ** (np.interp(np.arange(len(y)), np.arange(len(g)) * h, g) / 20)).astype(np.float32)[:, None]; l = M.integrated_loudness(y); y *= 10 ** ((-20 - l) / 20); d['gain'] = round(-20 - l, 1)
        p = int(round(d['T0'] * SR)); mix[p:p + len(y)] += y[:N - p]
        print(f"{G[d['k']][0]:20s} {T(d['T0'])}–{T(d['T1'])} 变速 {[round((r - 1) * 100, 1) for r in d['rates']]}% 转接 {[(T(j[0]), T(j[1]) + '→' + T(j[2]), j[3]) for j in d['J']]}")
    os.makedirs('work/music', exist_ok=True); sf.write('work/music/score_raw.wav', mix, SR, subtype='FLOAT')
    hits = sorted({round(float(a[0]), 3) for d, _ in R for a in d['an'] if a[2].startswith('*')} | {round(float(a[0]), 3) for d, _ in R for a in d['sn']})
    json.dump(dict(beats=[], hits=hits, soft=[]), open('work/music/beats.json', 'w'))
    json.dump([dict(title=G[d['k']][0], T0=d['T0'], T1=d['T1'], pieces=d['pc'], joins=d['J'], anchors=[[float(a[0]), a[1] and float(a[1]), a[2]] for a in d['an']], snaps=[[float(a[0]), float(a[1]), a[2]] for a in d['sn']]) for d, _ in R], open('work/music/cues2.json', 'w'), ensure_ascii=False, indent=1, default=float)
    print('段', len(R), '曲内转接', sum(len(d['J']) for d, _ in R), '卡点', len(hits))
