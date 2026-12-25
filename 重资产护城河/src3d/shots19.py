# 第 19 期全部三维镜头。每个 sh_xxx(竖版?) 返回 (全片起始时刻, 时长, 逐帧函数)；动作时刻一律取旁白里某个词的发声时刻。
from timeline import TL
tl = TL(WORK); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids)); _nx = dict(zip(_ids, _ids[1:])); PTS = {}
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def g1(l): return (tl.E(l) + tl.T(_nx[l])) / 2
def wt(l, w, nth=0, end=False): return tl.WT(l, w, nth=nth, end=end)
def mark(tag, p): PTS[tag] = uv(p)
CV = ((-8.9, -6.6, 5.6), (0.0, 1.0, 1.05), 37); CH = ((-3.2, -16.5, 5.0), (0.2, 0.6, 1.75), 44)      # 全片同一个机位（竖 / 横）
CVG = ((-11.6, -6.2, 7.4), (-0.6, 2.35, 1.10), 41); CHG = ((-3.0, -17.5, 6.4), (0.2, 1.2, 1.75), 44)      # 两座桥都要看得到时
def base(v, ghost=False, g=False, **kw): s = stage(v, ghost=ghost, nl=-1.6 if v else -6.0, **kw); cam(v, CVG if g else CV, CHG if g else CH); return s
def marks():
    for k, p in dict(old=(0, 0, 1.9), tow=(-TX, 0, TH), new=(0, 4.4, 1.6), newt=(4.6, 4.4, 4.6), newl=(-4.6, 4.4, 4.6), far=(8.5, 1.5, 0.6), mid=(0, 0, 1.35), deck=(-1.5, 0, 1.35)).items(): mark(k, p)


def sh_years(v):
    """老桥同一机位：1979 → 2012，两岸长出楼群，桥上的车换代"""
    s = base(v); marks(); t0 = g0('o2'); a, b = wt('o2', '买了下来') + 0.1, wt('o2', '一年收的') + 0.2
    def an(t): t += t0; k = ez(t, a, b); s.set(t, 1955 + 24 * ez(t, t0, a) + 33 * k, 0.25 + 0.45 * k, 0.6 + 0.4 * k)
    return t0, wt('o2', '大约有六千万') - 0.15 - t0, an
def sh_q0(v): s = base(v); marks(); return 0, 1 / 30, lambda t: s.set(3.0, 2020, 0.35, 0.8)
def sh_old29(v): s = base(v); marks(); return 0, 1 / 30, lambda t: s.set(2.0, 1929.5, 0.0, 0.8)
def sh_gst(v): s = base(v, True, True); marks(); return 0, 1 / 30, lambda t: s.set(3.0, 2016, 0.55, 0.9, 0.0)
def sh_both(v): s = base(v, True, True, both=True); marks(); return 0, 1 / 30, lambda t: s.set(3.0, 2026, 0.35, 0.6, 1.1)
def sh_build(v):
    """第二座桥：十八年一直是虚线，2018 年动工以后一格一格造实"""
    s = base(v, True, True); marks(); t0 = g0('a4'); a, b = wt('a4', '才动工'), wt('a4', '才通车') + 0.5
    def an(t): t += t0; s.set(t, 2018, 0.45, 0.8, 1.05 * cl((t - a) / (b - a)))
    return t0, b + 0.9 - t0, an
def sh_open(v):
    """第二座桥最后一段合龙、通车，车开始走上去"""
    s = base(v, True, True, both=True); marks(); t0 = wt('f1', '第一件') - 0.2; a, b = wt('f1', '真的造出来') - 0.3, wt('f1', '新桥通车') - 0.2
    def an(t): t += t0; s.set(t, 2022, 0.35, 0.8, 0.86 + 0.20 * ez(t, a, a + 1.4), d2=0.5 * ez(t, b, b + 1.5))
    return t0, wt('f1', '大卡车') - 0.1 - t0, an
def sh_shift(v):
    s = base(v, True, True, both=True); marks(); t0 = g0('f2'); a = wt('f2', '走了新桥') - 0.4
    def an(t): t += t0; k = ez(t, a - 1.6, a + 1.0); s.set(t, 2022, 0.35, 0.9 - 0.3 * k, 1.1, d2=0.25 + 0.35 * k)
    return t0, wt('f2', '到了十一月') - 0.1 - t0, an
def sh_thin(v):
    """1930 年代头几年：过桥的车一年比一年少"""
    s = base(v); marks(); t0 = wt('c1', '碰上大萧条') - 0.15; a, b = wt('c1', '头几年') - 0.3, wt('c1', '一年比一年少', end=True)
    def an(t): t += t0; s.set(t, 1930, 0.05, 1.0 - 0.78 * ez(t, a, b))
    return t0, g1('c1') - t0, an
def sh_fin(v):
    """尾声：天黑下来，桥上的灯从近到远一盏盏亮起，车流不断，镜头慢慢推近"""
    s = base(v, night=0.75); marks(); t0 = g0('z4'); a, b = wt('z4', '能让一座老桥') - 0.4, wt('z4', '再造一座', end=True); A, B = (CV, ((-7.9, -5.6, 4.7), (0.1, 0.9, 1.25), 37)) if v else (CH, ((-2.6, -14.0, 4.4), (0.2, 0.6, 1.85), 44))
    dur = tl.total - 9.0 - t0
    def an(t):
        k = ez(t, 0, dur * 1.15); setcam(A, B, k); t += t0; s.set(t, 2020, 0.35, 1.0)
        for x, o in s.b.lamps: o.hide_render = t < a + (b - a) * (x + 9) / 18
    return t0, dur, an


# ── 钢塔特写：锈爬开；工人吊着平台一路补漆 ──
def _tower(v, man):
    new(v); world(DUSK, 1.2); sun((0.60, 0.62, -0.42), 3.0, (1.0, 0.72, 0.48), 0.04); sun((-0.5, 0.7, -0.5), 0.9, (0.55, 0.72, 1.0), 0.5); at(box(80, 200, 0.02, M['water'], 0), 0, 90, -4); m = M['tw'] = steelw('tw', (0.085, 0.27, 0.31))
    for x in (-1.25, 1.25): at(box(0.62, 0.50, 12, m, 0.02), x, 0, 1.0); [at(box(0.70, 0.56, 0.10, m, 0.01), x, 0, -3 + 1.5 * i) for i in range(7)]
    for z in (-1.6, 1.4, 4.4): at(box(2.0, 0.30, 0.34, m, 0.01), 0, 0, z)
    for z in (-1.6, 1.4): L = math.hypot(1.9, 2.66); [at(box(L, 0.16, 0.20, m, 0.01), 0, 0.02 * d, z + 1.5, (0, d * math.atan2(2.66, 1.9), 0)) for d in (-1, 1)]
    r = random.Random(2); [at(ball(0.030, m), x + dx, -0.255, -3.2 + 0.25 * i) for x in (-1.25, 1.25) for dx in (-0.24, 0.24) for i in range(36)]; [at(box(1.0, 1.0, h, M['f%d' % (i % 4)], 0), -13 + 1.5 * i, 26 + (i * 7) % 5, h / 2 - 4) for i, h in enumerate([r.uniform(2.5, 6.0) for _ in range(20)])]
    g = None
    if man:
        g = empty(); par(at(box(1.15, 0.52, 0.06, M['orange'], 0.01), 0, 0, 0), g); par(rods([[(-0.55, -0.24, 0), (-0.55, -0.24, 0.55)], [(0.55, -0.24, 0), (0.55, -0.24, 0.55)], [(-0.55, -0.24, 0.55), (0.55, -0.24, 0.55)], [(-0.55, -0.24, 0.28), (0.55, -0.24, 0.28)]], 0.018, M['orange']), g); par(rods([[(d * 0.55, 0.05, 0), (d * 0.55, 0.05, 9)] for d in (-1, 1)], 0.012, M['cable']), g); w = Man('blue', 'gold', 0.72); par(w.g, g); at(w.g, 0.12, -0.02, 0.03, (0, 0, math.pi)); w.g.scale = (0.72,) * 3; arm = empty(); par(arm, g); par(rods([[(0, 0, 0), (0, 0.42, 0.34)]], 0.018, M['cable']), arm); par(at(lathe([(0, -0.16), (0.055, -0.16), (0.055, 0.16), (0, 0.16)], M['white'], 20), 0, 0.42, 0.34, (0, math.pi / 2, 0)), arm); at(arm, 0.02, 0.12, 0.62); _tower.arm = arm
    cam(v, ((-1.9, -8.6, 1.4), (0.0, 0, 1.15), 62), ((-2.6, -8.2, 1.9), (0.0, 0, 1.35), 44)); mark('leg', (-1.25, -0.3, 1.0)); return g
def sh_rust(v):
    """钢梁上的锈慢慢爬开"""
    _tower(v, False); t0 = g0('p2') if v is None else wt('p2', '钢会生锈') - 0.5; a = wt('p2', '钢会生锈') - 0.3; b = wt('p2', '只会更旧', end=True)
    def an(t): t += t0; [setattr(x, 'default_value', 0.18 + 0.33 * ez(t, a, b)) for x in AGE]
    return t0, wt('p2', '那么') - 0.1 - t0, an
def _paint(v, t0, dur, z0=2.75, sp=0.34):
    g = _tower(v, True); mark('man', (-1.25, -0.6, 1.8)); [setattr(x, 'default_value', 0.52) for x in AGE]
    def an(t): z = z0 - sp * t; at(g, -1.25, -0.66, z - 1.02); s = 0.13 * math.sin(t * 5.2); _tower.arm.location = (0.02 + 0.15 * math.sin(t * 1.7), 0.10, 0.62 + s); M['_front'].default_value = z + 0.02
    return t0, dur, an
def sh_paint(v): t0 = wt('f9', '看有没有人在修') - 0.15; return _paint(v, t0, g1('f9') - t0)
def sh_paint2(v): t0 = wt('z2', '也是一直有人') - 0.15; return _paint(v, t0, g1('z2') - t0, 2.3)


# ── 硬币罐：还债 / 修桥 / 剩下 ──
def spread(a, b, n): return [a + (b - a) * (i + 0.5) / n for i in range(n)]
def jr(v, plan, t0, t1):
    J, X = jars(v, plan); [mark('j%d' % i, (x, 0, 1.08)) for i, x in enumerate(X)]; [mark('b%d' % i, (x, -0.35, 0.0)) for i, x in enumerate(X)]
    def an(t): [j.set(t + t0) for j in J]
    return t0, t1 - t0, an
def sh_jc2(v):
    """头十五年：收来的钱先填债，分红的罐子一直空着，1944 年才落进第一枚"""
    t0 = wt('c2', '一直等到') - 0.2; a = wt('c2', '才第一次') - 0.05; pre = [t0 - 1] * 30
    return jr(v, [pre + spread(t0 + 0.3, a, 5), [t0 - 1] * 6, [a + 0.35, a + 0.75, a + 1.1]], t0, g1('c2'))
def sh_jc8(v):
    t0 = wt('c8', '收来的钱') - 0.35; a, b, c, d = wt('c8', '还完债') - 0.1, wt('c8', '修完东西') - 0.1, wt('c8', '还剩下多少') - 0.1, wt('c8', '剩得下') + 0.2
    return jr(v, [spread(a, b, 14), spread(b, c, 16), spread(c + 0.3, d + 1.0, 30)], t0, g1('c8'))
def sh_jg5(v):
    t0 = wt('g5', '隔几年') - 0.2; a, b, c = wt('g5', '画一次线') - 0.2, wt('g5', '交点电费') - 0.1, wt('g5', '占不了') - 0.1
    return jr(v, [[t0 + 0.4, a + 0.1, a + 0.4, b - 0.5, b, b + 0.3], spread(t0 + 0.3, wt('g5', '占不了收入', end=True) + 0.6, 56)], t0, wt('g5', '三个问题') - 0.1)


# ── 停车场 ──
def _lot(v): s = Lot(v); cam(v, ((-2.5, -6.2, 6.6), (0.28, 1.55, 0.10), 52), ((-2.7, -9.6, 5.9), (0.65, 1.55, 0.95), 37)); mark('lot', (0, 0.2, 0)); mark('hos', (2.55, 4.4, 2.3)); mark('gate', (-2.05, 0.2, 0.2)); return s
def sh_lot(v):
    """二十年：四周的矮房换成楼群，车位还是那些，慢慢停满，线磨淡"""
    s = _lot(v); t0 = g0('g2'); a, b, c = wt('g2', '没有人当回事', end=True), wt('g2', '早上八点') - 0.2, wt('g2', '就停满了', end=True); n = len(s.cars); od = sorted(range(n), key=lambda i: s.cars[i][2] * 0.6 + 0.25 * s.cars[i][1][0]); m = wt('g2', '磨淡了') - 0.3; ln = M['ln'].node_tree.nodes['Principled BSDF']
    def an(t):
        t += t0; s.city(2006 + 18 * ez(t, a - 0.6, b + 0.6))
        for k, i in enumerate(od): s.park(i, -1 if k < 2 else a + 0.3 + (c - a - 1.5) * (k - 1) / (n - 2) + s.tg(i) - t)
        ln.inputs['Emission Strength'].default_value = 0.12 - 0.12 * ez(t, a, m + 0.6); ln.inputs['Base Color'].default_value = tuple(0.80 - 0.60 * ez(t, a, m + 0.6) for _ in range(3)) + (1,)
    return t0, c + 0.5 - t0, an
def sh_lotf(v):
    s = _lot(v); ln = M['ln'].node_tree.nodes['Principled BSDF']
    def an(t): s.city(2026); [s.park(i, -1) for i in range(len(s.cars))]; ln.inputs['Emission Strength'].default_value = 0; ln.inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
    return 0, 1 / 30, an
def sh_gone(v):
    """医院搬走：招牌熄灭，车一辆辆开走，车位一个没少"""
    s = _lot(v); t0 = g0('g7'); a = wt('g7', '搬走那一天') - 0.2; b = wt('g7', '没有人来了', end=True); n = len(s.cars); od = sorted(range(n), key=lambda i: s.cars[i][2] * 0.6 + 0.25 * s.cars[i][1][0]); H_ = [o for o in D.objects if o.data and getattr(o.data, 'materials', None) and M['hosp'].name in [q.name for q in o.data.materials if q]]; nt = M['hosp'].node_tree; em = [l for l in nt.links if l.to_socket.name == 'Emission Strength'][0].from_node
    def an(t):
        t += t0; s.city(2026); em.inputs[1].default_value = 2.2 * (1 - ez(t, a, a + 0.6)); s.sign.hide_render = t > a + 0.3
        for k, i in enumerate(od): s.park(i, t - (a + 1.3 + (b - a - 1.5) * k / n - s.tg(i)), True)
    return t0, b + 0.35 - t0, an


def sh_ships(v):
    """船厂开着门：虚线的船，一条接一条变成真船"""
    new(v); world(DUSK, 1.2); sun((0.6, 0.6, -0.45), 3.0, (1.0, 0.70, 0.44), 0.04); sun((-0.5, 0.7, -0.6), 0.8, (0.5, 0.7, 1.0), 0.5); at(box(90, 400, 0.02, M['water'], 0), 0, 150, -0.01); [at(hill(r_, M['haze' if i % 2 else 'haze2']), x_, y_, -1.2) for i, (x_, y_, r_) in enumerate(HILLS)]
    t0 = wt('a7', '可是船厂开着门') - 0.2; ts = [wt('a7', '开着门') + 0.3, wt('a7', '谁有钱') + 0.2, wt('a7', '去订一条') + 0.1]; P_ = []
    for i in range(4): y = 1.75 * i; so = at(ship(True, 3 + i), 0, y, 0); gh = at(ship(False), 0, y, 0) if i else None; P_.append((so, gh))
    cam(v, ((-6.6, -7.2, 6.6), (-0.12, 2.0, -0.55), 51), ((-6.2, -9.5, 5.4), (0.3, 2.3, 0.55), 47))
    def an(t):
        t += t0; M['_flow'].default_value[1] = -0.1 * t
        for i in range(1, 4): u = t >= ts[i - 1]; hide(P_[i][0], not u); hide(P_[i][1], u); P_[i][0].location.z = -0.35 * (1 - ez(t, ts[i - 1], ts[i - 1] + 0.35)) * (1 if u else 0)
    return t0, wt('a7', '所以第一问') - 0.1 - t0 if '所以第一问' in tl.seg['a7']['text'] else wt('a7', '所以') - 0.1 - t0, an


SH = {k[3:]: v for k, v in list(globals().items()) if k.startswith('sh_')}
