"""配乐第二版（2026-12-25 用户：“接着重做GEICO配乐”；第一版短段拼接作废。做法同 怡安/src/score2.py、比亚迪/src/score2.py、伯克希尔/src/score2.py）
原则：一章一首完整的曲子，从头进、按故事推，用乐曲自己的段落收尾；全片 9 段、8 首。
· 曲目：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0；源文件在 work/music_sb/，不入库。八首在前三期里都没有用过。
· 锚点 (片中时刻 T, 曲中时刻 m)：乐曲自己的段落点（加厚、全奏、落空）落在故事的转折上；两个锚点之间如果长度对不上，就整小节地跳过或重复，
  转接点由程序在小节线上找：前后各 4 拍的和声、音色、力度都最接近的那一对；剩下的零头用变速不变调吸收。
· 主题动机：In Dreams。片名卡上它的全奏扬起来一次；第七章整章只用这一首，“七十五年前的那个星期六”同一句全奏回来，片尾 logo 落在它最后一个重拍上。
· 小节网格用 src/grid_fit.py 核过，再用和声循环周期核对。
python3 src/score2.py plan       → 只排位置；不带参数 → work/music/score_raw.wav、cues2.json、beats.json
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mus
from kit import S, E, WT, CH, TL
SR = 48000
# 曲：(曲名, 每拍秒, 小节拍数, 某个小节线的曲中时刻)
G = {'inbound': ('Inbound', .54547, 4, .012), 'in-dreams': ('In Dreams', .78930, 4, .686), 'life-in-silico': ('Life in Silico', .66653, 4, .624), 'castles-in-the-sky': ('Castles in the Sky', .90004, 4, .452), 'theory-of-machines': ('Theory of Machines', 1.00005, 4, 1.016),
     'a-new-year': ('A New Year', 1.26324, 4, 1.267), 'extrapolation': ('Extrapolation', .62060, 4, 1.577), 'effervescence': ('Effervescence', .6, 4, .637)}
c = lambda k: CH[k][0]; B = lambda k, n: G[k][3] + n * G[k][1] * G[k][2]          # 第 n 条小节线
LOGO = c('end') + 2.0; FIN = S('c7i') - .03        # 片尾 logo 出现；“七十五年前的那个星期六”开口
def cues():
    """曲, 起音淡入, 结尾淡出, 锚点 [(T, m, 说明)…]；第一个是进、最后一个是出；说明以 * 开头的是卡点"""
    return [
    ('inbound', .05, 1.8, [(.03, B('inbound', 1), '去华盛顿的火车'), (S('h7') - .03, B('inbound', 54), '*故事没有就此结束', 'wide'), (WT('h8', '凭什么') - .03, B('inbound', 99), '凭什么：退下来', 'wide'), (c('title') + .1, None, '')]),
    ('in-dreams', 1.0, .6, [(c('title') - 1.6, None, '动机：吸一口气'), (c('title'), B('in-dreams', 48), '*片名：全奏'), (c('ch1') + .12, None, '')]),
    ('life-in-silico', .05, 2.0, [(c('ch1') + .1, B('life-in-silico', 2), '那四个小时'), (S('c1m') - .03, B('life-in-silico', 60), '*回顾：三家的低成本', 'wide'), (c('ch2') + .5, None, '')]),
    ('castles-in-the-sky', .05, 2.0, [(c('ch2') + .03, B('castles-in-the-sky', 0), '第一次'), (WT('c2f', '可后来') - .03, B('castles-in-the-sky', 26), '可后来的二十年里：落空', 'wide'), (WT('c2i', '快要破产') - .03, B('castles-in-the-sky', 58), '快要破产：乐曲自己的尾声', 'wide'), (c('ch3') + .5, None, '')]),
    ('theory-of-machines', .05, 2.0, [(c('ch3') + .03, B('theory-of-machines', 0), '快破产的公司'), (S('c3g') - .03, B('theory-of-machines', 17), '*伯恩临危受命', 'wide'), (S('c3n') - .03, B('theory-of-machines', 45), '*命保住了：退下来', 'wide'), (c('ch4') + .5, None, '')]),
    ('a-new-year', .3, 2.2, [(c('ch4') + .03, B('a-new-year', 10), '近五十倍的价钱'), (S('c4e') - .03, B('a-new-year', 18), '*和 1951 年一模一样', 'wide'), (S('c4k') - .03, B('a-new-year', 48), '看不出来的：退下来', 'wide'), (c('ch5') + .2, None, '')]),
    ('extrapolation', .05, 2.0, [(c('ch5') + .03, B('extrapolation', 16), '别人的钱'), (WT('c5c', '叫浮存金') - .03, B('extrapolation', 26), '*叫浮存金', 'wide'), (S('c5k') - .03, B('extrapolation', 91), '不过：退下来', 'wide'), (c('ch6') + .5, None, '')]),
    ('effervescence', .05, 2.0, [(c('ch6') + .03, B('effervescence', 35), '追上来的人'), (S('c6j') - .03, B('effervescence', 122), '*涨价见了效', 'wide'), (S('c6n') - .03, B('effervescence', 161), '护城河：退下来', 'wide'), (c('ch7') + .5, None, '')]),
    ('in-dreams', .3, 3.0, [(c('ch7') + .03, B('in-dreams', 8), '动机回来：凭什么买三次', 'wide'), (FIN, B('in-dreams', 48), '*七十五年前的那个星期六：全奏', 'wide'), (LOGO, B('in-dreams', 72), '*片尾：最后一句全奏', 'wide'), (TL['total'] - .05, None, '')])]
SNAP = [('h3', '巴菲特上了楼'), ('h5', '可到了'), ('h6', '涨到了'), ('c1b', '为什么能'), ('c1e', '不要代理人'), ('c1g', '三成'), ('c1h', '却剩下'), ('c1i', '可还有'), ('c1j', '却没有一家'), ('c1l', '格雷厄姆当上'), ('c2b', '他自己买'), ('c2c', '等于白送'), ('c2d', '可到了'), ('c2g', '认了'),
        ('c3b', '算少了'), ('c3e', '是因为算错'), ('c3f', '最低'), ('c3h', '大举买进'), ('c3j', '它的根本'), ('c3m', '三分之一'), ('c4b', '亿美元'), ('c4c', '还有人'), ('c4f', '成本又'), ('c4h', '九亿'), ('c4i', '低成本不是'), ('c4j', '做到了第二'),
        ('c5b', '在保险公司'), ('c5d', '浮存金'), ('c5f', '倒过来'), ('c5h', '涨到了'), ('c5i', '负数'), ('c5l', '花得少'), ('c6b', '前进保险'), ('c6d', '小设备'), ('c6e', '没有任何'), ('c6f', '赔款却'), ('c6h', '亏损'), ('c6h2', '超过了'), ('c6i', '修补'), ('c6j', '亿美元'), ('c6l', '全美第一'),
        ('c7b', '看懂了'), ('c7c', '分得清'), ('c7d', '记住了'), ('c7e', '再好的'), ('c7f', '要不是')]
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
