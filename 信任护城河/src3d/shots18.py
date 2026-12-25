# 本期全部三维镜头。每个 sh_xxx(竖版?) 返回 (全片起始时刻, 时长, 逐帧函数)；动作时刻一律取旁白里某个词的发声时刻。
from timeline import TL
tl = TL(WORK); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids)); _nx = dict(zip(_ids, _ids[1:])); PTS = {}
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def wt(l, w, nth=0, end=False): return tl.WT(l, w, nth=nth, end=end)
def mark(tag, p): PTS[tag] = uv(p)
still = lambda t: None


# ── 店里：柜台上两具一模一样的伞包 ──
def _shop(v, close=False, keeper=True, packs=2):
    new(v); room(((-1.05, 0.0, 2.75), (1.05, 0.0, 2.75)) if packs == 2 else ((0, 0, 2.8),)); h = counter(3.3)
    for i in range(3): Pack(0.55, True).g.location = (-2.7 + 0.9 * i, 2.34, 1.575)
    for i in range(2): q = Pack(0.55, True); q.g.location = (1.5 + 0.9 * i, 2.34, 1.575)
    for i in range(4): at(box(0.5, 0.3, 0.30 + 0.05 * (i % 2), M[('teal', 'grey', 'blue', 'cream')[i]], 0.03), -2.4 + 1.5 * i, 2.34, 2.43)
    P_ = []
    for x in (-0.62, 0.62)[:packs]: q = Pack(0.92, True, True); at(q.g, x, -0.08, h, (0, 0, -0.08 if x < 0 else 0.08)); P_.append(q)
    m = Man('teal', 'gold', 1.18).put(0.0, 1.05, 0, 0.0) if keeper else None
    if close: c = cam(v, ((0.0, -4.7, 1.75), (0, 0, 1.12), 84), ((0.0, -4.2, 1.65), (0.0, 0, 1.40), 62))
    else: c = cam(v, ((0.0, -6.6, 1.95), (0, 0.2, 1.16), 104), ((0.30, -6.0, 1.95), (0.70, 0.2, 1.38), 52))
    mark('a', (-0.62, -0.3, h + 0.92 * 0.40)); mark('b', (0.62, -0.3, h + 0.92 * 0.40)); mark('man', (0, 1.0, 1.75)); return h, P_, m
def sh_shop(v): _shop(v); return g0('p1'), 1 / 30, still
def sh_shopc(v): _shop(v, True, False); return g0('p1'), 1 / 30, still
def sh_ask(v):
    """店员想了想：头歪一下，往便宜的那具看一眼，再转回来"""
    h, P_, m = _shop(v); t0 = wt('o1', '你问店员') - 0.1; a, b = wt('o1', '他想了想') - 0.1, wt('o1', '应该能') - 0.25
    def an(t): t += t0; k = ez(t, a, a + 0.5) - ez(t, b, b + 0.4); m.put(0, 1.05, 0, 0.62 * k, 0, 0.09 * k)
    return t0, tl.E('o1') + 0.6 - t0, an


def sh_z4(v):
    """回到开头的店：店员拿起便宜的那具，背到自己身上，走到柜台前面来"""
    h, P_, m = _shop(v); t0 = g0('z4'); a = wt('z4', '要是他说') - 0.2; b = wt('z4', '我背着它') - 0.35; m.wear(); parts = [m.pk.g] + m.st; [setattr(o, 'hide_render', True) for o in m.st]; kids = list(m.pk.g.children)
    A, B = ((0.0, -6.6, 1.95), (0, 0.2, 1.16), 104) if v else ((0.30, -6.0, 1.95), (0.70, 0.2, 1.38), 52), ((0.35, -6.0, 1.55), (0.42, -0.3, 0.78), 78) if v else ((1.7, -5.6, 1.6), (1.15, -0.3, 1.05), 52)
    q = P_[1].g; p0 = Vector(q.location); tag = [o for o in q.children][-2:]; WAY = [(0, 1.05), (1.95, 1.05), (1.95, -0.75), (0.75, -1.25)]
    def an(t):
        t += t0; u = ez(t, a, a + 1.0); on_ = t >= a + 1.0; mv = b
        q.location = p0 + Vector((-0.35 * u, 0.85 * u, 0.42 * math.sin(math.pi * min(1, u)) + 0.02 * u)); q.scale = (0.92 - 0.12 * u,) * 3; [setattr(o, 'hide_render', on_) for o in q.children]; [setattr(o, 'hide_render', not on_) for o in kids + m.st]
        dts = 0.26; tt = mv; done = False
        for i in range(3):
            pa, pb = WAY[i], WAY[i + 1]; L = max(1, round(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / 0.42)) * dts
            if t < tt + L or i == 2:
                if t < mv: m.put(0, 1.05, 0, 0.55 * ez(t, a - 0.5, a) * (1 - ez(t, a + 0.8, a + 1.2)))
                else: walk(m, t, tt, pa, pb, dts, 0.42, end=0.10 if i == 2 else None)
                break
            tt += L
        k = ez(t, mv + 0.3, mv + 2.6); setcam(A, B, k)
    return t0, tl.E('z4') + 0.45 - t0, an


# ── 两具伞包 / 三具 / 五具 ──
def _table(v, xs, sc=1.0, **kw):
    new(v); room(((-1.2, 0, 2.9), (1.2, 0, 2.9)), shelves=False); h = counter(max(3.0, 2 * max(map(abs, xs)) + 1.3), 1.0); P_ = [Pack(sc, True, **kw) for _ in xs]
    for x, q in zip(xs, P_): at(q.g, x, -0.05, h, (0, 0, 0))
    return h, P_
def sh_two(v): h, P_ = _table(v, (-0.62, 0.62), 0.95); cam(v, ((0, -4.9, 1.70), (0, 0, 1.12), 84), ((0, -5.0, 1.7), (0, 0, 1.42), 60)); mark('a', (-0.62, -0.2, h + 0.4)); mark('b', (0.62, -0.2, h + 0.4)); return g0('b1'), 1 / 30, still
def sh_tri(v): h, P_ = _table(v, (-1.0, 0, 1.0), 0.92); cam(v, ((0, -5.6, 1.8), (0, 0, 1.12), 74), ((0, -5.4, 1.75), (0, 0, 1.42), 56)); [mark('abc'[i], (x, -0.2, h + 0.4)) for i, x in enumerate((-1.0, 0, 1.0))]; return g0('f1'), 1 / 30, still
def sh_z3(v):
    """左：贴满警示条、不让看的伞包；右：打开给人看的伞包"""
    h, P_ = _table(v, (-0.72,), 0.95); q = Pack(0.95, True, opened=True); at(q.g, 0.72, -0.05, h); r = random.Random(4)
    for i in range(5): z = box(0.66, 0.012, 0.085, M[('handle', 'gold')[i % 2]], 0.004); at(z, -0.72, -0.255, h + 0.16 + 0.145 * i, (0, r.uniform(-0.5, 0.5), 0))
    cam(v, ((0, -5.3, 1.70), (0, 0, 1.10), 72), ((0, -5.0, 1.7), (0, 0, 1.42), 60)); mark('a', (-0.72, -0.2, h + 0.4)); mark('b', (0.72, -0.2, h + 0.4)); return g0('z3'), 1 / 30, still


def sh_b4(v):
    """一排伞包，检验章一个一个盖上去"""
    xs = (-0.80, 0, 0.80) if v else (-1.36, -0.68, 0, 0.68, 1.36); n = len(xs); sc = 0.80 if v else 0.66; h, P_ = _table(v, xs, sc); t0 = wt('b4', '能摆到一起') - 0.3; ts = [wt('b4', '都是国家批准') + 0.15 + (0.70 if v else 0.42) * i for i in range(n)]
    cam(v, ((0.0, -6.2, 1.95), (0, 0, 1.05), 84), ((0, -5.4, 1.75), (0, 0, 1.36), 55)); st = empty(); par(at(lathe([(0, 0), (0.17, 0), (0.17, 0.06), (0.07, 0.10), (0.055, 0.24), (0.09, 0.30), (0.09, 0.36), (0, 0.38)], M['wood'], 32), 0, 0, 0, (math.pi / 2, 0, 0)), st); MK = []
    for x in xs: g = empty(); par(lathe([(0.105, -0.004), (0.130, -0.004), (0.130, 0.004), (0.105, 0.004)], M['stamp'], 40), g); w = words('检', 0.15, M['stamp'], 0.004); par(w, g); at(g, x, -0.05 - sc * 0.20, h + sc * 0.42, (math.pi / 2, 0, 0.10)); MK.append(g)
    for i, x in enumerate(xs): mark('p%d' % i, (x, -0.2, h + 0.3))
    def an(t):
        t += t0
        for g, s_ in zip(MK, ts): [setattr(o, 'hide_render', t < s_) for o in g.children]
        i = min(range(n), key=lambda j: abs(t - ts[j])); d = t - ts[i]; X = [-2.6] + list(xs) + [3.2]; T_ = [ts[0] - 0.5] + ts + [ts[-1] + 0.6]; j = max(0, min(n, sum(t >= z for z in T_) - 1)); u = ez(t, T_[j] + 0.06, T_[j + 1] - 0.06) if j <= n else 1
        x = X[j] + (X[j + 1] - X[j]) * u; hop = 0.62 * math.sin(math.pi * cl((t - T_[j]) / (T_[j + 1] - T_[j]))) ** 0.7 if 0 < j < n else 0.62 * (1 - ez(t, T_[0], T_[1])) if j == 0 else 0.62 * ez(t, T_[n], T_[n + 1]); st.location = (x, -0.20 - hop, h + sc * 0.42 + 0.25 * hop)
        [setattr(o, 'hide_render', t < T_[0] or t > T_[n + 1]) for o in st.children]
    return t0, ts[-1] + 0.9 - t0, an


def sh_c3(v):
    """一排一样的伞包；风起来，只有一具真的打开"""
    xs = (-0.85, 0, 0.85) if v else (-1.5, -0.75, 0, 0.75, 1.5); jo = 1 if v else 3; xo = xs[jo]; h, P_ = _table(v, xs, 0.76 if v else 0.72); t0 = g0('c3'); k0 = wt('c3', '才看得出来') - 0.1
    cam(v, ((0.0, -7.6, 1.9), (0, 0, 1.30), 98), ((0, -6.6, 1.7), (0, 0, 1.75), 48)); c = Canopy(16, 0.80, 0.46, sub=6, rings=14, drop=0.95, lr=0.004); at(c.g, xo, -0.05, h)
    for i, x in enumerate(xs): mark('p%d' % i, (x, -0.2, h + 0.3)); mark('t%d' % i, (x, -0.2, h + 0.86))
    def an(t):
        t += t0; w = ez(t, k0 - 0.6, k0) ; u = cl((t - k0) / 0.9); e = 1 - (1 - u) ** 3
        for i, z in enumerate(P_): s_ = w * 0.05 * math.sin(t * 13 + i * 1.7) * (1 - 0.5 * ez(t, k0 + 1.0, k0 + 2.5)); z.g.rotation_euler = (0, s_, 0.6 * s_)
        vis = t >= k0; [setattr(o, 'hide_render', not vis) for o in (c.o, c.ln)]; c.g.location = (xo, -0.05, h + 0.55 + 1.12 * e); c.g.scale = (0.35 + 0.65 * e,) * 3; c.set(max(0.03, cl((t - k0 - 0.12) / 0.75) ** 0.8), 0.020 * (0.4 + math.exp(-(t - k0) * 1.2)) if vis else 0, t * 3.2)
    return t0, wt('c3', '还是让客户') + 0.4 - t0, an


# ── 高度：从地上的雨伞升到天上的降落伞 ──
def _street():
    at(box(600, 600, 0.1, M['floor'], 0), 0, 200, -0.05); r = random.Random(3)
    for i in range(26): x = r.uniform(-15, 15); y = r.uniform(7, 16); hh = r.uniform(1.6, 5.2); b_ = box(r.uniform(1.4, 2.4), 1.6, hh, M['wall'], 0.02); at(b_, x, y, hh / 2); [at(box(0.16, 0.02, 0.20, M['bulb'] if r.random() < 0.4 else M['ink'], 0), x + dx, y - 0.82, 0.5 + 0.55 * j) for j in range(int((hh - 0.6) / 0.55)) for dx in (-0.45, 0, 0.45)]
    pole = lathe([(0.05, 0), (0.035, 2.6)], M['ink'], 12); at(pole, -1.5, 0.8, 0); at(ball(0.13, M['bulb']), -1.5, 0.8, 2.68); light((-1.5, 0.7, 2.6), (0, 0, 0.6), 130, 0.3, (1.0, 0.72, 0.40), 'POINT')
TOPH = 17.0
def _rise(v, TOPH=TOPH, cl=((8.5, 9), (11.0, 7))):
    new(v); world(DUSK); _street(); u = Umbrella(1.05); at(u.g, 0.10, -0.02, 1.98, (0.05, 0.12, 0.3)); Man('grey', 'cream', 1.0).put(0, 0, 0, 0.25); cloudsea(cl[0][0], 2.0, 12, 7, cl[0][1], 5, (0.9, 1.6)); cloudsea(cl[1][0], 4, 14, 9, cl[1][1], 8, (1.0, 1.8)); c = Canopy(); at(c.g, 0, 0, TOPH + 3.3); m = Man('blue', 'red', 0.62, True); m.put(0, 0, TOPH - 1.2, 0.25)
    light((3, -5, 5), (0, 0, 1), 220, 3, (0.6, 0.75, 1.0), gloss=False); sun((0.75, 0.55, -0.30), 3.2, (1.0, 0.62, 0.36)); light((-4, -9, TOPH + 1), (0, 0, TOPH + 1), 800, 4, (0.65, 0.80, 1.0), gloss=False); return c, m
def sh_p2(v):
    c, m = _rise(v); t0 = g0('p2'); t1 = wt('p2', '都是撑开') - 0.15; a, b = wt('p2', '是降落伞') - 0.55, wt('p2', '它要是') + 0.9
    A = ((0.4, -7.6, 1.55), (0, 0, 1.35), 62) if v else ((0.6, -7.2, 1.5), (-0.6, 0, 1.45), 44); B = ((0.5, -13.0, TOPH + 0.4), (0, 0, TOPH + 1.25), 62) if v else ((0.6, -13.0, TOPH + 0.6), (-2.4, 0, TOPH + 1.75), 37); camera(*A)
    def an(t): t += t0; k = ez(t, a, b); setcam(A, B, k); c.set(1.0, 0.012, t * 2.0); w = 0.03 * math.sin(t * 1.3); c.g.rotation_euler = (0, w, 0)
    return t0, t1 - t0, an
def sh_wide(v):
    """一张全景：地面、云、天上的伞（标尺的底图）"""
    th = TOPH if v else 9.4; _rise(v, th, ((8.5, 9), (11.0, 7)) if v else ((5.6, 8), (6.8, 6))); cam(v, ((2.6, -31, 8.6), (0, 0, 9.7), 50), ((-3.0, -27, 5.4), (5.4, 0, 6.9), 33)); mark('g', (0, 0, 1.2)); mark('top', (0, 0, th + 2.0)); mark('mid', (0, 0, th / 2 + 1)); return g0('p2'), 1 / 30, still


# ── 天上开伞 ──
def _air(v, dawn, u=1.0):
    new(v); world(DAWN if dawn else DUSK, 1.0 if dawn else 1.0); cloudsea(-7.0, 6, 46, 26, 24, 11, (2.0, 4.2)); c = Canopy(); at(c.g, 0, 0, 2.6); m = Man('teal' if dawn else 'blue', 'gold' if dawn else 'red', 0.72, True); m.put(0, 0.0, -1.95, 0.4)
    if dawn: sun((0.62, 0.40, -0.34), 2.2, (1.0, 0.78, 0.52)); sun((-0.35, -0.80, -0.20), 1.8, (1.0, 0.66, 0.36))
    else: sun((0.70, -0.42, -0.26), 3.0, (1.0, 0.58, 0.32)); light((-4, -9, 2), (0, 0, 1), 700, 4, (0.62, 0.78, 1.0), gloss=False)
    return c, m
def _opening(c, m, t, k0, fall=2.2):
    """k0 打开的那一刻：伞衣从背后抽出、鼓起；人往上一顿，然后轻轻晃"""
    u = cl((t - k0) / 1.05); e = max(0.02, u ** 1.35 * (1 + 0.16 * math.sin(math.pi * cl((u - 0.75) / 0.25)))); l = ez(t, k0 - 0.5, k0 + 0.25); vis = t > k0 - 0.5; [setattr(o, 'hide_render', not vis) for o in (c.o, c.ln)]; dz = fall * (1 - ez(t, k0 - 0.2, k0 + 1.0)); sw = 0.07 * math.exp(-max(0, t - k0 - 0.8) * 0.35) * math.sin((t - k0) * 1.9) * ez(t, k0, k0 + 0.8)
    m.put(4.5 * math.sin(sw), 0, -1.95 + dz, 0.4, 0.35 * (1 - ez(t, k0, k0 + 0.6)), -sw); c.g.location = (0, 0, -1.0 + dz + 3.6 * l); c.g.rotation_euler = (0, -sw * 0.6, 0); c.g.scale = (0.25 + 0.75 * l,) * 3; c.set(min(1.05, e), 0.05 * math.exp(-max(0, t - k0 - 0.5) * 1.1) + 0.010, t * 2.6)
_AV, _AH = ((0.6, -15.5, 0.2), (0, 0, 0.35), 92), ((0.6, -14.6, 0.4), (-3.4, 0, 1.15), 40)
def sh_open(v): c, m = _air(v, False); camera(*(_AV if v else _AH)); k0 = wt('p4', '降落伞效应') - 0.12; t0 = wt('p4', '我们把这种') - 0.15; return t0, wt('p4', '要是买错') + 1.4 - t0, lambda t: _opening(c, m, t + t0, k0)
def sh_z5(v):
    c, m = _air(v, True); camera(*(_AV if v else ((0.6, -14.6, 0.4), (0, 0, 1.05), 39))); t0 = wt('z5', '第一个跳下去') + 0.35; k0 = wt('z5', '第一个跳下去', end=True) - 0.15
    return t0, 7.0, lambda t: _opening(c, m, t + t0, k0, 3.4)
def sh_airst(v): c, m = _air(v, False); camera(*(((0.9, -24.0, -1.9), (0, 0, -2.45), 92) if v else ((0.6, -17.6, 0.2), (-4.3, 0, 0.55), 40))); return HIT_T, 1 / 30, still
HIT_T = tl.E('o6')


# ── 舱门 ──
def _cabin(v, coat='blue', hat='red', dawn=False):
    """机舱里往外看：门洞外是云海"""
    new(v); world(DAWN if dawn else DUSK, 1.0 if dawn else 1.15); cloudsea(-5.5, 10, 50, 30, 22, 13, (2.2, 4.4)); at(box(14, 5.2, 0.12, M['metal'], 0), 0, -0.6, -0.06)
    X, ZT = 0.92, 2.25; wl = flat('cab', (0.085, 0.10, 0.135), 0.7)
    for x, w, z, hh in ((-X - 3.0, 6.0, 4.0, 8.4), (X + 3.0, 6.0, 4.0, 8.4), (0, 2 * X, ZT + 3.2, 6.4)): at(box(w, 0.16, hh, wl, 0.0), x, 2.0, z)
    for z in (0.0, ZT): at(box(2 * X + 0.20, 0.22, 0.09, M['metal'], 0.02), 0, 1.93, z)
    for d in (-1, 1): at(box(0.09, 0.22, ZT + 0.1, M['metal'], 0.02), d * (X + 0.05), 1.93, ZT / 2)
    for x in (-4.4, -3.2, -2.0, 2.0, 3.2, 4.4): at(box(0.07, 0.10, 8.2, M['metal'], 0.01), x, 1.88, 4.0)
    for x in (-2.6, 2.6): at(box(1.7, 0.55, 0.08, M['pack'], 0.02), x, 1.55, 0.55); at(box(1.7, 0.08, 0.7, M['pack'], 0.02), x, 1.84, 0.95)
    at(ball(0.075, M['green']), X + 0.42, 1.88, 1.80); light((X + 0.42, 1.6, 1.8), (0, 0.5, 0.9), 14, 0.1, (0.2, 1.0, 0.45), 'POINT'); light((0.2, 5.5, 3.2), (0, -1.5, 0.3), 700 if dawn else 520, 2.4, (1.0, 0.80, 0.58) if dawn else (1.0, 0.66, 0.42)); light((-2.5, -4.5, 3.4), (0, 0.5, 0.8), 70, 2.5, (0.55, 0.72, 1.0), gloss=False); return Man(coat, hat, 1.12, True)
_DV, _DH = ((0.55, -5.6, 1.75), (0.05, 1.2, 0.98), 86), ((-1.5, -5.4, 1.75), (-0.55, 1.2, 1.25), 44)
def sh_door(v): m = _cabin(v); m.put(0.0, 1.45, 0, math.pi - 0.35); camera(*(_DV if v else _DH)); return g0('p5'), 1 / 30, still
def sh_z5a(v):
    """叠伞的人背着伞，走向舱门，迈出去"""
    m = _cabin(v, 'teal', 'gold', True); camera(*(_DV if v else ((-0.9, -5.4, 1.75), (0.0, 1.2, 1.25), 44))); t0 = wt('z5', '可真正的护城河') - 0.1; t1 = wt('z5', '第一个跳下去') + 0.35; a = wt('z5', '是叠伞的人') - 0.2; b = wt('z5', '第一个跳下去') - 0.25
    def an(t):
        t += t0; T1 = walk(m, t, a, (-0.30, -1.3) if v else (-0.5, -1.0), (0.0, 1.35), 0.44, 0.42, end=math.pi)
        if t > b: u = cl((t - b) / 0.55); m.put(0, 1.35 + 1.6 * u, 0.10 * math.sin(math.pi * min(1, u * 1.6)) - 3.2 * max(0, u - 0.35) ** 2, math.pi, -0.25 * u)
    return t0, t1 - t0, an
def sh_rig(v):
    """叠伞台：一具叠了一半的伞、旁边是包好的伞包，叠伞的人站在台后"""
    new(v); room(((-1.2, 0.0, 2.8), (1.2, 0.0, 2.8)), shelves=False); h = counter(4.6, 1.1); Man('teal', 'gold', 1.18).put(-0.35, 0.95, 0, 0.12)
    for i in range(9): at(box(0.34, 0.62 - 0.03 * abs(i - 4), 0.055, M['gore1' if i % 2 else 'gore2'], 0.024, seg=3), -1.45 + 0.22 * i, -0.05, h + 0.05 + 0.012 * (i % 2), (0, -0.16, 0.0))
    q = Pack(0.86, True); at(q.g, 1.02, 0.0, h, (0, 0, 0.16)); cam(v, ((0.1, -6.2, 2.35), (-0.05, 0, 1.12), 78), ((0.5, -5.4, 2.15), (0.35, 0, 1.30), 50)); return g0('c1'), 1 / 30, still
def sh_a4(v):
    """挑伞的人：站在桌边，两具伞包，手边是账本"""
    h, P_ = _table(v, (-0.55, 0.55), 0.80); Man('grey', 'cream', 1.18).put(0.0, 0.95, 0, -0.35); at(box(0.42, 0.30, 0.03, M['tag'], 0.004), 0.0, -0.34, h + 0.015, (0, 0, 0.2)); cam(v, ((0.0, -5.6, 1.9), (0, 0, 1.15), 92), ((0, -5.2, 1.85), (0, 0, 1.42), 55)); mark('a', (-0.55, -0.2, h + 0.3)); mark('b', (0.55, -0.2, h + 0.3)); mark('man', (0, 0.9, 1.8)); return g0('a4'), 1 / 30, still


SH = {k[3:]: v for k, v in list(globals().items()) if k.startswith('sh_')}
