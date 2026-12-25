"""配乐第二版（2026-12-25 用户：“重做比亚迪配乐”；第一版 41 首曲子切成短段、重拍前硬挖静音，作废。做法同 伯克希尔/src/score2.py）
原则：一章一首完整的曲子，从头进、按故事推，用乐曲自己的段落收尾；全片 10 段、9 首。
· 曲目：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0；源文件在 work/music_sb/，不入库。九首都没有在下一期（伯克希尔）用过。
· 锚点 (片中时刻 T, 曲中时刻 m)：乐曲自己的段落点（加厚、全奏、落空）落在故事的转折上；两个锚点之间如果长度对不上，就整小节地跳过或重复，
  转接点由程序在小节线上找：前后各 4 拍的和声、音色、力度都最接近的那一对；剩下的零头用 ±3.3% 以内的变速不变调吸收。
· 主题动机：The Climb（往上爬的人）。开场六问时它屏住气，片名卡上全奏一次；最后一章从头到片尾只用这一首，又是两个问题时屏住气，说出答案时全奏。
python3 src/score2.py plan       → 只排位置；不带参数 → work/music/score_raw.wav、cues2.json、beats.json
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mus
from kit import S, E, WT, CH, TL
SR = 48000
# 曲：(曲名, 每拍秒, 小节拍数, 某个小节线的曲中时刻)
G = {'convergence': ('Convergence', .66667, 4, .687), 'the-climb': ('The Climb', 1.0, 4, 105.264), 'there-was-a-time': ('There Was a Time', .70588, 4, .6), 'discovery': ('Discovery', 1.0002, 4, 1.14), 'filaments': ('Filaments', .63158, 4, 1.6),
     'chasing-daylight': ('Chasing Daylight', .56259, 6, .69), 'falling-together': ('Falling Together', .98995, 4, 3.81), 'ascension': ('Ascension', .75, 4, .74), 'this-too-shall-pass': ('This Too Shall Pass', 1.01695, 4, 1.29)}
c = lambda k: CH[k][0]
def cues():
    """曲, 起音淡入, 结尾淡出, 锚点 [(T, m, 说明)…]；第一个是进、最后一个是出；说明以 * 开头的是卡点"""
    return [
    ('convergence', .05, 1.3, [(.03, .66, '一家电池公司要买车厂'), (WT('h2', '两天跌掉') - .03, 11.36, '*两天跌掉近三成', 'wide'), (WT('h5', '一股不剩') - .03, 54.02, '一股不剩：落空'), (S('h6') + .1, None, '')]),
    ('the-climb', .8, 1.7, [(S('h6') - .5, None, '动机：两个问题，屏住气'), (c('title'), 105.264, '*片名：全奏'), (c('ch1') + .8, None, '')]),
    ('there-was-a-time', .05, 2.0, [(c('ch1') + .1, .59, '1966 年'), (WT('c1d', '就是比亚迪') - .03, 45.774, '*这家公司，就是比亚迪'), (WT('c1e', '只有日本') - .03, 62.69, '*十五分之一'), (E('c1g') + .05, 229.31, '后面的故事，都从这里来：落下来', (157., 158.7)), (c('ch2') + 1.0, None, '')]),
    ('discovery', .05, 2.0, [(c('ch2') + .03, 1.14, '大洋对岸'), (WT('c2f', '只是一家') - .03, 81.16, '还只是一家电池公司：落下来'), (c('ch3') + 1.0, None, '')]),
    ('filaments', .05, 2.0, [(c('ch3') + .03, 1.6, '闯进另一个行业'), (S('c3k') - .1, 158.23, '*F3 上市'), (c('ch4') + 1.0, None, '')]),
    ('chasing-daylight', .05, 2.0, [(c('ch4') + .03, .69, '三次推荐'), (WT('c4g', '四成多') - .03, 108.704, '*涨了四成多'), (WT('c4j', '大对特对') - .03, 162.71, '大对特对', 'wide'), (c('ch5') + .8, None, '')]),
    ('falling-together', .1, 1.8, [(c('ch5') + .03, 19.6, '过山车'), (WT('c5f', '突然') - .03, 94.9, '盘中突然大跌：落空'), (c('ch6') + .8, None, '')]),
    ('ascension', .05, 1.8, [(c('ch6') + .03, .74, '转机'), (WT('c6d', '自己造') - .03, 120.74, '*自己造'), (WT('c6i', '净利润却') - .03, 192.74, '净利润却少了：退下来'), (c('ch7') + .45, None, '')]),
    ('this-too-shall-pass', .6, 1.8, [(c('ch7') + .03, 17.56, '一批一批地卖'), (c('ch8') + .3, None, '')]),
    ('the-climb', .8, 3.0, [(c('ch8') + .03, 29.264, '动机回来：带走什么'), (FIN, 105.264, '*第一个问题的答案：全奏'), (LOGO, 297.24, '*片尾：最后一个重拍'), (TL['total'] - .05, None, '')])]
FIN, LOGO = 1039.09, c('end') + 2.0                                                        # “第一个问题的答案”镜头切入的那一帧；片尾 logo 出现的那一刻（相隔正好 8 小节，和声走满两轮）
SNAP = [('h4', '大约九十亿'), ('c1f', '摩托罗拉'), ('c1g', '就拆开'), ('c2c', '直接把'), ('c2d', '几个小时'), ('c2e', '百分之十五'), ('c3a', '两天'), ('c3c', '出路'), ('c3d', '坟场'), ('c3g', '八千八百'), ('c3h', '太难了'), ('c3i', '砍了'),
        ('c3j', '现在'), ('c3k', '卖得最好'), ('c4c', '亨利'), ('c4c', '爱迪生'), ('c4c', '比尔'), ('c4d', '了不起'), ('c4f', '好兆头'), ('c4g', '每股'), ('c4h', '奇迹'), ('c4i', '点了头'), ('c4i', '又被送'), ('c4j', '买，买'), ('c6a', '二十四天'), ('c6b', '四百二十七'),
        ('c6e', '四分之三'), ('c6f', '才算'), ('c6g', '很难'), ('c6g', '十一万'), ('c7a', '三十五倍'), ('c7b', '已经是零'), ('c7e', '五十倍'), ('c7g', '太难了'), ('c7i', '将近四成'), ('c7j', '都还在'), ('c8a', '事实变了'), ('c8b', '莽撞'), ('c8c', '为什么又'), ('c8e', '两个问题')]      # 要紧的数字与转折：落到最近、最有力的小节重拍上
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
