"""配乐第三版（2026-12-24 用户：“衔接的很烂，而且也不卡点！最后也没有升华！”，原版 200 段碎片作废）
原则：一章一首完整的曲子，从头进、按故事推、用乐曲自己的收尾结束；全片 15 段。
· 曲目：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0；源文件在 work/music_sb/，不入库。
· 锚点 (片中时刻 T, 曲中时刻 m)：乐曲自己的段落点（全奏、落空、重拍）落在故事的转折上；两个锚点之间如果长度对不上，就整小节地跳过或重复，
  转接点由程序在小节线上找：前后各 4 拍的和声、音色、力度都最接近的那一对；剩下的零头用 ±2.5% 以内的变速不变调吸收。
· 主题动机：Shoulders of Giants 在第三章“照着图纸施工”轻轻出现一次，尾声再回来，从 27:54 起一条乐句不剪断，推到片尾。
python3 src/score2.py            → work/music/score_raw.wav、cues.json、beats.json
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mus
from kit import S, E, WT, CH, TL
SR = 48000
# 曲：(曲名, 每拍秒, 小节拍数, 某个小节线的曲中时刻)
G = {'emergent': ('Emergent', .75, 4, 190.5), 'time-and-space': ('Time and Space', .92340, 4, 127.649), 'undertow': ('Undertow', .75, 4, .616), 'the-long-way-home': ('The Long Way Home', 1.0084, 4, .2),
     'shoulders-of-giants': ('Shoulders of Giants', .6, 4, 318.4), 'echoes-of-home': ('Echoes of Home', .42857, 4, 54.814), 'horizons': ('Horizons', .56259, 4, 1.133), 'chasing-daylight': ('Chasing Daylight', .56259, 4, .688),
     'signal-to-noise': ('Signal to Noise', .44994, 4, .979), 'luminance': ('Luminance', .65646, 4, 1.858), 'home-was-you': ('Home Was You', .6, 4, .609), 'sanctuary': ('Sanctuary', .6, 4, 1.186), 'wildflowers': ('Wildflowers', .58055, 4, .821), 'resolutions': ('Resolutions', .6, 4, 206.14)}
c = lambda k: CH[k][0]
M0 = c('mont') + .2 - 308.8                                                                # 蒙太奇第一小节 = 曲中 308.8 秒；全奏 318.4、落空 349.6 都由它推出
def cues():
    """曲, 起音淡入, 结尾淡出, 锚点 [(T, m, 说明)…]；第一个是进、最后一个是出；说明以 * 开头的是卡点"""
    return [
    ('emergent', .6, 5.0, [(.1, 1.97, '暗线推进'), (26.53, 160.514, '*巴菲特火了', 'cut'), (WT('h5', '一点三万亿') - .03, 190.499, '*一点三万亿美元'), (64.9, None, '')]),
    ('time-and-space', 3.0, 1.5, [(63.6, None, '两个人都走了'), (c('title'), 127.649, '*片名：全奏'), (WT('c1e', '偏偏') - .75, 186.74, '*偏偏：乐队停下，只剩钢琴'), (190.6, None, '')]),
    ('undertow', .5, 2.5, [(c('ch2') + .1, .616, '漏水的船'), (S('c2i') + .1, 216.609, '机器拿去拍卖：退潮'), (316.2, None, '')]),
    ('the-long-way-home', .4, 2.5, [(c('ch3') + .1, .2, '两个少年'), (347.0, None, '')]),
    ('shoulders-of-giants', 2.0, 3.0, [(S('c3c') - 1.0, 88.0, '动机：照着图纸施工'), (379.4, None, '')]),
    ('echoes-of-home', 1.5, 2.5, [(S('c3e') - .6, None, '包工头的老毛病'), (S('c3f') - .02, 54.814, '*一盒糖'), (WT('c3g', '一共赚') - .03, 147.394, '*十九亿美元'), (E('c3i') + .3, 277.24, '该送到哪儿去？', (S('sot_pricing') + .5, E('sot_pricing') - .3)), (462.5, None, '')]),
    ('horizons', .05, 1.6, [(c('ch4') + .03, 1.133, '机器启动'), (S('c4f') - .1, 110.27, '一股一股，汇到奥马哈'), (WT('c4j', '六万一千') - .03, 196.92, '*六万一千美元'), (E('c4l') + .15, 272.3, '错就是错'), (c('ch5') + 1.1, None, '')]),
    ('chasing-daylight', .05, 1.5, [(c('ch5') + .03, .688, '为什么没有第二个'), (E('c5h') + .1, 163.28, '几十年攒下的信誉，买不到'), (E('c5k') + .1, 255.67, '1977 年的一封信'), (c('ch6') + .8, None, '')]),
    ('signal-to-noise', .05, 2.0, [(c('ch6') + .03, .979, '四个条件'), (E('c6f') + .3, 147.21, '敢下重手'), (S('c6i') - .02, 202.52, '*到了晚年'), (E('c6j') + .2, 319.99, '先过前面三关'), (1053.0, None, '')]),
    ('luminance', .05, 1.5, [(c('ch7') + .03, 1.858, '抢不走'), (WT('c7c', '八亿一千六百万') - .03, 169.879, '*八亿一千六百万'), (E('c7g') + .1, 265.1, '时间，是好生意的朋友'), (c('ch8') + 1.0, None, '')]),
    ('home-was-you', .05, 2.5, [(c('ch8') + .03, None, '人'), (WT('c8c', '大约九十亿') - .03, 67.819, '*大约九十亿美元'), (E('c8e') + .2, 202.81, '三个里头，两个是人'), (1270.5, None, '')]),
    ('sanctuary', .05, 1.5, [(c('ch9') + .03, 1.186, '边界'), (E('c9d') + .1, 118.19, '我不喜欢它的位置'), (E('c9f') + .2, 214.79, '还是个零售商'), (c('ch10') + .9, None, '')]),
    ('wildflowers', .05, 1.7, [(c('ch10') + .03, .821, '买完以后'), (WT('c10g', '鲜花') - .03, 244.665, '*鲜花盛开'), (E('c10j') + .1, 293.42, '就认，就改'), (c('ch11') + 1.0, None, '')]),
    ('resolutions', 1.2, 3.5, [(c('ch11') + .03, None, '带得走什么'), (E('c11e') + .1, 275.74, '下一块钱，该放到哪儿去？'), (1652.0, None, '')]),
    ('shoulders-of-giants', .8, 5.0, [(c('ch12') + .1, .8, '动机回来：真正的建筑师'), (S('sot_davy') + 5.4, S('sot_davy') + 5.4 - M0, '一条乐句到底'), (M0 + 260.8, 260.8, '*最后一封信'), (M0 + 308.8, 308.8, '*蒙太奇'), (M0 + 318.4, 318.4, '*全奏'), (M0 + 342.4, 342.4, '*两个人'), (M0 + 349.6, 349.6, '*片尾：落空'), (TL['total'] - .05, None, '')])]
SNAP = [('c2f', '三十亿'), ('c2h', '终于认输'), ('c4a', '十五分钟'), ('c4d', '一千七百'), ('c4i', '一百八十九'), ('c5c', '四十亿'), ('c5e', '一百五十六'), ('c5g', '几十年'), ('c5j', '有四次'), ('c6e', '四成'), ('c6f', '全押'), ('c6i', '三百五十四'), ('c7d', '一百二十六'), ('c7g', '时间'),
        ('c8b', '真的'), ('c9b', '是我'), ('c9c', '十亿多股'), ('c9e', '全部清空'), ('c10b', '四十七倍'), ('c10d', '五十七亿'), ('c10f', '五百亿'), ('c11b', '指数基金赚了'), ('c11d', '等得起')]      # 要紧的数字与转折：落到最近、最有力的小节重拍上
def snap(k, pc):
    """把 SNAP 里的词对到小节线（不够近就用第三拍、最后才用弱拍），两侧变速都不超过 ±3.3%；锚点和转接点不动"""
    name, L, nb, ph = G[k]; on = mus.analyse(k)['on']; q95 = np.percentile(on, 97); out = []
    for i, w in SNAP:
        T = WT(i, w) - .03
        for n, (a, b, m, r) in enumerate(pc):
            if not a + 4 < T < b - 2: continue
            best = None; mT = m + (T - a) * r; me = m + (b - a) * r; free = n == len(pc) - 1
            for h in np.arange(np.floor((mT - 4 - ph) / (L * nb)) * 4, np.ceil((mT + 4 - ph) / (L * nb)) * 4 + 1):
                x = ph + h * L * nb / 4; r1 = (x - m) / (T - a); r2 = r if free else (me - x) / (b - T)
                if max(abs(r1 - 1), abs(r2 - 1)) > .033: continue
                v = min(on[max(int((x - .06) * mus.FR), 0):int((x + .1) * mus.FR)].max() / q95, 1.2) - (0, .5, .15, .5)[int(h) % 4] - 500 * ((r1 - 1) ** 2 + (r2 - 1) ** 2)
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
            if not .967 < r < 1.03: continue
            p = 400 * (r - 1) ** 2; at = lambda a, sk: T0 + (a - sk - m0) / r                        # sk：到这一刻为止已经跳过的曲中长度
            if n == 0: best = min(best, (p * .5, r, []), key=lambda z: z[0]); continue
            ok = lambda T: (T0 + 7.5 < T < T1 - 2.5) if opt is None else opt[0] < T < opt[1]
            for x in range(len(t)):
                if not ok(at(t[x], 0)): continue
                if 0 <= x + n < len(t) and p + Y[x, x + n] ** 2 < best[0]: best = (p + Y[x, x + n] ** 2, r, [(t[x], t[x + n], Y[x, x + n])])
                if opt is not None: continue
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
