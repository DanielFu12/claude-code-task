# 第 20 期全部三维镜头。每个 sh_xxx(竖版?) 返回 (全片起始时刻, 时长, 逐帧函数)。
# melt / layers / pump 是“母带”：分镜按冰的高度（或相位）任意取帧，不绑死时刻；其余镜头的动作时刻取旁白里某个词的发声时刻。
from timeline import TL
tl = TL(WORK); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids)); _nx = dict(zip(_ids, _ids[1:])); PTS = {}
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def g1(l): return (tl.E(l) + tl.T(_nx[l])) / 2
def wt(l, w, nth=0, end=False): return tl.WT(l, w, nth=nth, end=end)
def mark(tag, p): PTS[tag] = uv(p)
SH = {}


class Drips:
    """冰面上往下淌、滴落的水珠"""
    def __init__(s, w, d, at, n=5, seed=2):
        r = random.Random(seed); s.D = [(r.uniform(-.44, .44) * w + at[0], at[1] - d / 2 * r.uniform(1.0, 1.05) - 0.015, r.random(), r.uniform(1.5, 2.4), r.uniform(0.022, 0.036)) for _ in range(n)]; s.z0 = at[2]; s.o = [ball(q[4], M['water'], 'dr') for q in s.D]
    def set(s, t, h, on=1.0):
        for q, o in zip(s.D, s.o):
            u = (t / q[3] + q[2]) % 1; z = h * (1 - 0.10) * (1 - u ** 1.8); o.hide_render = on < 0.5 or h < 0.15 or z < 0.03; k = 1.0 + 0.7 * u; o.location = (q[0], q[1], s.z0 + z + 0.02); o.scale = (0.9, 0.7, 1.1 * k)


def _basic(v, h0=1.7, w=2.0, d=1.4, x=-0.32, seed=4, layers=0, crack=5, core=True):
    s, L = stage(v); I = Ice(w, d, h0, (x, 0, 0), seed, layers=layers, crack=crack, core=core); R = Ruler((1.12, -0.35, 0), 2.2); cam(v); return s, L, I, R


def sh_melt(v):
    """母带：冰从 1.7 化到只剩一摊水（150 帧）；第 i 帧高度 = 1.7·(1-i/149)"""
    s, L, I, R = _basic(v); W_ = Pool((-0.32, -0.05, 0), 3); dr = Drips(2.0, 1.4, (-0.32, 0, 0)); n = 150
    for i, h in enumerate((1.7, 1.2, 0.8, 0.4)): mark('h%d' % i, (0.55, -0.4, h))
    mark('top', (-0.32, -0.7, 1.7)); mark('mid', (-0.32, -0.7, 0.8)); mark('rt', (1.12, -0.35, 2.2)); mark('foot', (-0.32, -0.9, 0))
    def an(t):
        u = t * FPS / (n - 1); h = 1.7 * (1 - u); k = 1 - 0.30 * ez(u, 0.45, 1.0); I.set(h, rnd=0.13 + 0.30 * u, wob=0.03 + 0.05 * u, foot=0.75 * ez(u, 0.05, 0.9), sx=k); R.set(max(h, 0.0)); W_.set(0 if u < 0.02 else 1.12 + 0.62 * ez(u, 0, 1)); dr.set(t, h, 1 if u > 0.03 else 0); L['warm'].data.energy = 40 + 190 * ez(u, 0, 0.35)
    return 0, n / FPS, an
SH['melt'] = sh_melt


def sh_layers(v):
    """母带：一年结一层，0.5 → 1.75，共 7 层（7 段，每段 20 帧长高 + 停）"""
    s, L, I, R = _basic(v, h0=1.75, layers=8, crack=3, core=False); n = 147; H0 = 0.35; Z = [H0 + 0.2 * i for i in range(8)]
    for i, z in enumerate(Z): mark('y%d' % i, (-1.34, -0.72, z + 0.10)); mark('z%d' % i, (0.68, -0.72, z + 0.10))
    mark('rt', (1.12, -0.35, 2.2)); mark('foot', (-0.32, -0.9, 0))
    def an(t):
        f = t * FPS / 21; i = int(f); h = H0 + 0.2 * (min(7, i) + ez(f - i, 0.05, 0.75) if i < 7 else 7); I.set(h, wob=0.022, lay=[z for z in Z if z < h - 0.05]); R.set(h)
    return 0, n / FPS, an
SH['layers'] = sh_layers


# ── 冷冻底座 + 电表 ──
class Meter:
    def __init__(s, at, sc=1.0):
        s.r = D.objects.new('Me', None); C.collection.objects.link(s.r); s.r.location = at; s.r.scale = (sc,) * 3; s.b = par(box(0.72, 0.34, 0.98, M['dark2'], 0.05), s.r); s.b.location = (0, 0, 0.49); f = par(box(0.60, 0.02, 0.86, flat('panel', (0.10, 0.12, 0.16), 0.4), 0.02), s.r); f.location = (0, -0.18, 0.49); s.dial = par(lathe([(0, 0), (0.235, 0), (0.235, 0.02), (0, 0.02)], flat('dial', (0.85, 0.84, 0.78), 0.4, 0.25), 48), s.r); s.dial.rotation_euler = (math.pi / 2, 0, 0); s.dial.location = (0, -0.19, 0.60)
        rg = par(lathe([(0.235, 0), (0.27, 0), (0.27, 0.05), (0.235, 0.05)], M['brass'], 48), s.r); rg.rotation_euler = (math.pi / 2, 0, 0); rg.location = (0, -0.185, 0.60); s.nd = D.objects.new('nd', None); C.collection.objects.link(s.nd); s.nd.parent = s.r; s.nd.location = (0, -0.222, 0.60); a = par(box(0.018, 0.012, 0.20, M['red'], 0), s.nd); a.location = (0, 0, 0.085); c = par(ball(0.026, M['dark2']), s.nd)
        for i in range(10): q = par(box(0.010, 0.006, 0.035, M['tick'], 0), s.r); an_ = i * math.pi / 5; q.location = (0.20 * math.sin(an_), -0.213, 0.60 + 0.20 * math.cos(an_)); q.rotation_euler = (0, an_, 0)
        s.lamp = [par(box(0.075, 0.012, 0.115, M['led'], 0.008), s.r) for _ in range(5)]
        for i, q in enumerate(s.lamp): q.location = (-0.20 + 0.10 * i, -0.196, 0.20)
        sl = par(box(0.30, 0.05, 0.012, M['gold'], 0.004), s.r); sl.location = (0, -0.03, 0.985)
    def set(s, ang): s.nd.rotation_euler = (0, ang, 0)


def _rig(v, x=-0.32, w=2.0, d=1.4, mx=1.35, msc=1.0, my=-0.45):
    M['dark2'] = flat('dark2', (0.055, 0.065, 0.085), 0.35, metallic=0.4); M['led'] = flat('led', (1.0, 0.25, 0.12), 0.4, 2.2); M['coil'] = flat('coil', (0.25, 0.75, 1.0), 0.4, 3.0)
    pl = box(w + 0.40, d + 0.36, 0.14, M['steel'], 0.03); pl.location = (x, 0, 0.09); co = [box(w + 0.42, 0.012, 0.018, M['coil'], 0) for _ in range(2)]
    for i, c in enumerate(co): c.location = (x, -(d + 0.36) / 2 - 0.004, 0.06 + 0.05 * i)
    m = Meter((mx, my, 0), msc); cb = tube([(x + w / 2 + 0.15, -0.35, 0.09), (x + w / 2 + 0.25, -0.75, 0.03), (mx - 0.25, my - 0.35, 0.03), (mx - 0.05, my - 0.16, 0.10)], 0.028, flat('cable', (0.02, 0.02, 0.025), 0.45), smooth=True); return pl, co, m, cb


COINN = 4
class Coins:
    """硬币一枚枚落进投币口（周期循环）"""
    def __init__(s, at, n=3, top=1.05, h=1.25): s.o = [lathe([(0, 0), (0.125, 0), (0.13, 0.012), (0.125, 0.026), (0, 0.026)], M['coin'], 40) for _ in range(n)]; s.at, s.top, s.h, s.n = at, top, h, n
    def set(s, ph, on=True):
        for i, o in enumerate(s.o):
            u = (ph + i / s.n) % 1; z = s.h * (1 - u ** 1.7); o.rotation_euler = (math.pi / 2, 0.0, 0); o.location = (s.at[0], s.at[1] + 0.012, s.at[2] + s.top - 0.13 + z); o.hide_render = not on or u > 0.985


def sh_pump(v):
    """母带（循环 4 秒）：一边化一边补，厚度原地打转，电表飞转，硬币不停地投"""
    s, L = stage(v); I = Ice(1.85, 1.3, 1.25, (-0.42, 0, 0.16), 6); pl, co, m, cb = _rig(v, -0.42, 1.85, 1.3); W_ = Pool((-0.42, -0.1, 0), 5); W_.set(1.45); dr = Drips(1.85, 1.3, (-0.42, 0, 0.16), 7, 5); cn = Coins((1.35, -0.48, 0)); cam(v, ((0.9, -6.9, 3.2), (0.20, 0, 0.74), 56)); L['warm'].data.energy = 150
    for q in dr.D: pass
    dr.D = [(a, b, c, (2.0, 4 / 3, 2.0, 4 / 3)[i % 4], e) for i, (a, b, c, _, e) in enumerate(dr.D)]
    mark('ice', (-0.42, -0.65, 1.42)); mark('dial', (1.35, -0.65, 0.60)); mark('met', (1.35, -0.45, 0.99)); mark('foot', (-0.42, -0.9, 0))
    def an(t): h = 1.20 + 0.055 * math.sin(2 * math.pi * t / 2); I.set(h, rnd=0.17, wob=0.035, foot=0.15); dr.set(t, h); m.set(2 * math.pi * t * 2.0); cn.set(t / 1.0 % 1)
    return 0, 4.0, an
SH['pump'] = sh_pump


def sh_pair(v):
    """p7：天气一样暖，左边化得快，右边化得慢"""
    s, L = stage(v); x = 0.82 if v else 1.15; w = 1.25 if v else 1.6; A = Ice(w, 1.2, 1.5, (-x, 0, 0), 2); B = Ice(w, 1.2, 1.5, (x, 0, 0), 11); pa = Pool((-x, -0.05, 0), 2); pb = Pool((x, -0.05, 0), 6); da = Drips(w, 1.2, (-x, 0, 0), 6, 3); db = Drips(w, 1.2, (x, 0, 0), 2, 8); cam(v, ((0.2, -7.6, 3.3), (0, 0, 0.60), 67), ((0.3, -7.4, 2.7), (0, 0, 0.62), 48)); t0 = g0('p7') if False else wt('p7', '有的冰') - 0.3; t1 = wt('p7', '上一期') - 0.2; d = t1 - t0; L['warm'].data.energy = 160
    for k, q in (('a', -x), ('b', x)): mark(k, (q, -0.6, 1.5)); mark(k + 'f', (q, -0.8, 0))
    def an(t):
        u = ez(t, 0.4, d - 0.3); ha = 1.5 - 1.22 * u; hb = 1.5 - 0.10 * u; A.set(ha, 0.13 + 0.26 * u, 0.03 + 0.05 * u, 0.7 * u, 1 - 0.18 * u); B.set(hb, 0.13 + 0.03 * u, 0.03, 0.08 * u); pa.set(0.75 + 0.45 * u if u > 0.02 else 0); pb.set(0.73 if u > 0.5 else 0); da.set(t, ha); db.set(t, hb)
    return t0, d, an
SH['pair'] = sh_pair


def sh_cut(v):
    """b8：同时断电。左：靠机器冻着的，一停就化；右：一层层结厚的，大半还在"""
    s, L = stage(v); x = 0.86 if v else 1.25; w = 1.15 if v else 1.6; A = Ice(w, 1.1, 1.3, (-x, 0, 0.16), 2); B = Ice(w, 1.1, 1.5, (x, 0, 0), 11, layers=7, crack=2, core=False); pl, co, m, cb = _rig(v, -x, w, 1.1, mx=-x, my=-1.35, msc=0.62); cb.hide_render = True
    c2 = tube([(-x + 0.22, -1.35, 0.06), (-x + 0.42, -1.05, 0.03), (-x + 0.30, -0.76, 0.09)], 0.022, flat('cb2', (0.02, 0.02, 0.025), 0.45), smooth=True); pa = Pool((-x, -0.1, 0), 2); da = Drips(w, 1.1, (-x, 0, 0.16), 6, 3); cam(v, ((0.2, -7.9, 3.4), (-0.03, -0.2, 0.56), 65), ((0.3, -7.6, 2.8), (0, -0.2, 0.60), 48)); t0 = wt('b8', '补冰的') - 0.6; te = g1('b8'); d = te - t0; ts = wt('b8', '一停') - t0; tb = wt('b8', '停一年', 1) - t0; Z = [0.2 * i for i in range(1, 7)]; wm = L['warm'].data
    for k, q in (('a', -x), ('b', x)): mark(k, (q, -0.6, 1.5)); mark(k + 'f', (q, -0.8, 0))
    mark('met', (-x, -1.5, 0.6)); st = [0.0]
    def an(t):
        u = ez(t, ts + 0.25, ts + 2.6); r_ = min(t, ts); ang = 2 * math.pi * 1.6 * r_ + (0 if t < ts else 1.2 * (1 - math.exp(-(t - ts) * 3))); m.set(ang); on_ = t < ts
        for q in (M['led'], M['coil']): q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.6 if on_ else 0.0
        ha = 1.3 - 1.12 * u; hb = 1.5 - 0.07 * ez(t, tb, tb + 2.0); A.set(ha, 0.15 + 0.25 * u, 0.035 + 0.04 * u, 0.6 * u, 1 - 0.14 * u); B.set(hb, wob=0.022, lay=Z); pa.set(1.05 + 0.5 * u); da.set(t, ha); wm.energy = 70 + 130 * ez(t, ts, ts + 1)
    return t0, d, an
SH['cut'] = sh_cut


def sh_arch(v):
    """m4：冰门还在，来的人改道绕过去了（人 = 暖色的光点）"""
    s, L = stage(v); P1 = Ice(0.62, 0.9, 1.35, (-0.86, 0, 0), 3, crack=2, bub=30); P2 = Ice(0.62, 0.9, 1.35, (0.86, 0, 0), 8, crack=2, bub=30); T_ = Ice(2.5, 0.98, 0.42, (0, 0, 1.33), 5, crack=2, bub=40); P1.set(1.35, 0.10, 0.02); P2.set(1.35, 0.10, 0.02); T_.set(0.42, 0.10, 0.02); cam(v, ((1.7, -7.6, 4.4), (0.42, 0.1, 0.50), 58), ((1.6, -7.4, 4.0), (0.6, 0.1, 0.62), 44))
    t0 = wt('m4', '绕开了') - 0.35; d = wt('m4', '十几年前') - 0.15 - t0; tb = wt('m4', '大家不从') - t0; pe = flat('pe', (1.0, 0.62, 0.22), 0.4, 3.5); n = 26; O = [ball(0.075, pe) for _ in range(n)]; r = random.Random(4); J = [(r.uniform(-.16, .16), r.uniform(0, 1)) for _ in range(n)]
    lp = [light((0, -2.0, 0.3), (0, 0, 0), 14, 0.2, (1, .6, .25), 'POINT', gloss=False)]
    mark('gate', (0, -0.5, 1.75)); mark('side', (2.3, -0.4, 0.2)); mark('foot', (0, -1, 0))
    def pos(y, j, k):      # k：绕开的程度；门在 y=0
        x = j + k * (1.95 + j) * math.exp(-((y - 0.0) / 1.45) ** 2); return x
    def an(t):
        for i, o in enumerate(O):
            V_ = 0.25; s_ = ((t * V_ + i / n) % 1); y = -3.6 + 7.6 * s_; tp = t - (y + 2.7) / (7.6 * V_); k = 1.0 if tp > tb - 1.3 and i % 13 != 5 else 0.0      # 走到岔口时才决定：老路穿门，新路绕门，不在半路横着挪
            o.location = (pos(y, J[i][0], k), y, 0.075 + 0.035 * abs(math.sin(t * 6 + i))); o.hide_render = not 0.02 < s_ < 0.98
        lp[0].location = (2.0 * ez(t, tb - .6, tb + .8), -1.0, 0.5)
    return t0, d, an
SH['arch'] = sh_arch


def sh_glow(v):
    """m6：最值钱的那团光，从左边这块冰搬到右边那块"""
    s, L = stage(v); x = 0.88 if v else 1.35; w = 1.3 if v else 1.7; A = Ice(w, 1.2, 1.4, (-x, 0, 0), 4, crack=2, bub=30, core=False); B = Ice(w, 1.2, 1.4, (x, 0, 0), 9, crack=2, bub=30, core=False); A.set(1.4); B.set(1.4); cam(v, ((0.2, -7.9, 3.3), (0, 0, 0.68), 68), ((0.3, -7.6, 2.7), (0, 0, 0.72), 48))
    g = ball(0.20, flat('sun', (1.0, 0.50, 0.10), 0.5, 2.4)); p_ = light((0, 0, 0), (0, 0, 1), 65, 0.2, (1.0, 0.62, 0.26), 'POINT', gloss=False); t0 = wt('m6', '搬走了') - 0.35; d = g1('m6') - t0 if False else wt('m6', '回到诺基亚') - 0.15 - t0; tm = wt('m6', '换了地方') - t0
    for k, q in (('a', -x), ('b', x)): mark(k, (q, -0.6, 1.4)); mark(k + 'f', (q, -0.8, 0))
    for q in ('rim', 'top', 'key'): L[q].data.energy *= 0.55
    def an(t): u = ez(t, tm - 0.95, tm + 0.35); X = -x + 2 * x * u; z = 0.72 + 1.25 * math.sin(math.pi * u); g.location = (X, 0, z); p_.location = (X, -0.25, z)
    return t0, d, an
SH['glow'] = sh_glow


def sh_chisel(v):
    """a9：从冰上凿下一层，拿去换钱；账好看了，冰薄了"""
    s, L = stage(v); x = -0.45; I = Ice(1.8, 1.3, 1.25, (x, 0, 0), 4); I.set(1.25, rnd=0.10); S_ = Ice(1.8, 1.3, 0.38, (0, 0, 0), 7, crack=3, bub=40); S_.set(0.38, 0.09, 0.02); R = Ruler((0.95, -0.35, 0), 2.2); cam(v, ((0.9, -7.4, 3.6), (0.16, -0.2, 0.60), 60), ((0.9, -7.3, 3.1), (0.45, -0.1, 0.62), 47)); t0 = wt('a9', '另一种') - 0.4; te = g1('a9'); d = te - t0; tc = wt('a9', '凿下') - t0; ts = wt('a9', '拿去') - t0; tm = wt('a9', '账会') - t0
    ch = D.objects.new('ch', None); C.collection.objects.link(ch); b = par(box(0.62, 0.09, 0.07, M['steel'], 0.015), ch); b.location = (0.31, 0, 0); hd = par(lathe([(0, 0), (0.07, 0), (0.08, 0.05), (0.075, 0.42), (0.05, 0.46), (0, 0.46)], flat('hd', (0.42, 0.17, 0.05), 0.45), 24), ch); hd.rotation_euler = (0, math.pi / 2, 0); hd.location = (0.60, 0, 0)
    N = 24; co = [lathe([(0, 0), (0.17, 0), (0.175, 0.018), (0.17, 0.036), (0, 0.036)], M['coin'], 44) for _ in range(N)]; cr = random.Random(5); CP = [(x + 0.15 + (i % 3 - 1) * 0.42 + cr.uniform(-.02, .02), -1.45 + cr.uniform(-.02, .02) + (0.10 if i % 3 == 1 else 0), 0.036 * (i // 3)) for i in range(N)]
    chips = [ball(cr.uniform(0.02, 0.05), M['ice']) for _ in range(12)]; cv_ = [(cr.uniform(0.6, 2.2), cr.uniform(-1.6, -0.2), cr.uniform(0.6, 2.4)) for _ in chips]
    mark('coin', (x + 0.15, -1.45, 0.5)); mark('top', (x, -0.65, 1.62)); mark('low', (x, -0.65, 1.25)); mark('foot', (x, -1.7, 0)); hits = [tc - 0.05, tc + 0.42]
    def an(t):
        z = 1.25; e = 0.0
        for q in hits: e = max(e, max(0, 1 - abs(t - q) / 0.16))
        ox = x + 0.90 + 0.55 * (1 - ez(t, tc - 0.9, tc - 0.25)) + 0.16 * (1 - e) - 0.12 * ez(t, tc, tc + 0.4) + 1.6 * ez(t, ts - 0.1, ts + 0.7); ch.location = (ox, -0.30, z + 0.02); ch.rotation_euler = (0, 0.10, -0.25)
        for q in ch.children: q.hide_render = t > ts + 0.7
        u = ez(t, ts - 0.05, ts + 0.75); sh = 0.05 * ez(t, tc, tc + 0.1); S_.root.location = (x - sh * 0.5 + 0.10 * u, -1.55 * u, z + 0.0 - (z - 0.02) * u * u + 0.015 * ez(t, tc, tc + .05)); S_.root.rotation_euler = (0.55 * math.sin(math.pi * u), 0.02 * ez(t, tc, tc + .1), 0); k = 1 - ez(t, ts + 0.75, ts + 1.35); S_.root.scale = (max(k, .01),) * 3
        for q in [S_.o] + list(S_.inn.children): q.hide_render = k < 0.03
        R.set(1.63 - 0.38 * ez(t, ts + 0.1, ts + 0.8))
        for i, o in enumerate(co): a = ts + 0.75 + 0.045 * i; w_ = cl((t - a) / 0.28); o.hide_render = w_ <= 0; o.location = (CP[i][0], CP[i][1], CP[i][2] + 0.9 * (1 - w_) ** 2)
        for o, q in zip(chips, cv_): y = t - tc; o.hide_render = not 0 < y < 0.9; o.location = (x + 0.9 + q[0] * y, -0.4 + q[1] * y, max(0.03, z + q[2] * y - 4.5 * y * y))
    return t0, d, an
SH['chisel'] = sh_chisel


def sh_newice(v):
    """c5：原来那块化成了水；它到别处重新冻了几块"""
    s, L = stage(v); A = Ice(1.5, 1.1, 1.1, (-0.62 if v else -1.35, -0.3, 0), 4); ax = A.at[0]; pa = Pool((ax, -0.35, 0), 3); NP = [(0.75, 0.55, 0.62), (0.95, -0.75, 0.48), (-0.45, 1.25, 0.70)] if v else [(0.65, 0.35, 0.72), (1.75, -0.25, 0.58), (2.55, 0.65, 0.66)]; B = [Ice(0.85 if v else 0.9, 0.75, h, (X, Y, 0), 20 + i, crack=2, bub=20, core=False) for i, (X, Y, h) in enumerate(NP)]; dr = Drips(1.5, 1.1, A.at, 5, 4); cam(v, ((0.4, -7.7, 3.9), (0.05, 0, 0.40), 65), ((0.4, -7.5, 3.1), (0.45, 0, 0.42), 47)); t0 = g0('c5'); tm = wt('c5', '没有留住') - t0; tn = wt('c5', '重新冻') - t0; d = wt('c5', '诺基亚') - 0.25 - t0
    mark('old', (ax, -0.9, 0.0)); mark('oldt', (ax, -0.8, 1.1)); mark('new', (NP[1][0] - (0 if v else 0.2), NP[1][1], 0.9)); mark('foot', (0, -1.4, 0)); mark('new0', (NP[0][0], NP[0][1], 1.0))
    def an(t):
        u = ez(t, tm - 2.6, tm + 0.7); h = 1.1 * (1 - u); A.set(h, 0.13 + 0.25 * u, 0.03 + 0.05 * u, 0.7 * u, 1 - 0.25 * u); pa.set(0.85 + 0.35 * u if u > 0.01 else 0); dr.set(t, h)
        for i, b in enumerate(B): k = ez(t, tn - 0.5 + 0.30 * i, tn + 0.9 + 0.30 * i); b.set(max(0.0, NP[i][2] * k), 0.10, 0.02, sx=0.75 + 0.25 * k); b.o.hide_render = k < 0.03
    return t0, d, an
SH['newice'] = sh_newice


def sh_drop(v):
    """z4：冰沿上悬着一滴水，可能落下，也可能冻住"""
    s, L = stage(v, spp=20); I = Ice(3.6, 1.6, 0.9, (0, 0.2, 1.62), 4, crack=7, bub=260); I.set(0.9, rnd=0.22, wob=0.10, foot=-0.2); t0 = g0('z4'); d = tl.E('z4') + 2.2 - t0
    ic = lathe([(0.0, -0.62), (0.030, -0.60), (0.05, -0.50), (0.085, -0.30), (0.13, -0.10), (0.18, 0.02), (0.20, 0.16)], M['ice'], 40); ic.location = (0.10, -0.42, 1.60); i2 = lathe([(0.0, -0.30), (0.022, -0.28), (0.05, -0.18), (0.11, -0.02), (0.15, 0.14)], M['ice'], 32); i2.location = (-0.95, -0.40, 1.62); i3 = lathe([(0.0, -0.22), (0.02, -0.20), (0.05, -0.10), (0.12, 0.10)], M['ice'], 32); i3.location = (1.05, -0.35, 1.62)
    dm = lathe([(0.0, 0.17), (0.010, 0.15)] + [(0.078 * math.sin(math.acos(cl(q, -1, 1))) if q < 0.35 else 0.0731 * (1 - (q - 0.35) / 1.9) ** 2.1, -0.040 + 0.078 * q) for q in np.linspace(2.25, -1, 34)], M['water'], 48); pt = Pool((0.1, -0.45, 0), 4); pt.set(1.0); hl = light((-0.9, -2.2, 1.6), (0.1, -0.42, 0.95), 14, 0.25, (0.9, 0.96, 1.0)); w2 = light((1.6, -0.2, 0.7), (0.1, -0.42, 0.95), 22, 0.3, (1.0, 0.66, 0.32)); cam(v, ((0.35, -4.4, 1.05), (0.10, 0, 0.93), 62), ((1.05, -4.9, 1.22), (0.80, 0, 1.16), 64)); c = C.scene.camera; c0 = c.location.copy()
    mark('drop', (0.10, -0.42, 0.93)); td = wt('z4', '在化') - t0; ti = wt('z4', '在结') - t0
    def an(t):
        g = 1.0 + 0.38 * ez(t, 0.5, td + 0.4); sw = 0.02 * math.sin(t * 2.1); f = ez(t, ti, ti + 1.2); dm.location = (0.10 + sw * 0.25 * (1 - f), -0.42, 1.60 - 0.585 - 0.085 * g); dm.scale = (g * (1 + 0.03 * math.sin(t * 4.2) * (1 - f)), g * (1 + 0.03 * math.sin(t * 4.2) * (1 - f)), g * (1.05 - 0.04 * math.sin(t * 4.2) * (1 - f))); c.location = c0 + Vector((0, 0.5 * t / d, 0)); w2.data.energy = 22 + 26 * ez(t, td - .3, td + .4) * (1 - ez(t, ti - .2, ti + .5)); hl.data.energy = 14 + 26 * ez(t, ti - .2, ti + .6)
    return t0, d, an
SH['drop'] = sh_drop
