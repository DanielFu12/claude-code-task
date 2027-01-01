# 第 01 期新增镜头（定稿重做版）：五盏灯、梯形小锁包、两只一样的包、独酌变宴席、送礼、心里的名字
def kbag(s=1.0, mat='leather'):
    """梯形、一根提手、正面挂小锁的包（不带任何标志）"""
    e = D.objects.new('kbag', None); C.collection.objects.link(e); m, m2 = M[mat], M['leather2']
    def block(f, off, seg):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector(f(v.co))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=off, segments=seg, affect='EDGES', profile=0.6); me = D.meshes.new('b'); bm.to_mesh(me); bm.free(); return me
    par(link('body', block(lambda c: (c.x * (1.06 if c.z > 0 else 1.70), c.y * (0.20 if c.z > 0 else 0.62), 0.58 + c.z * 1.16), 0.045, 4), m), e)
    par(link('flap', block(lambda c: (c.x * (1.10 if c.z > 0 else 1.33), (-0.118 if c.z > 0 else -0.215) + c.y * 0.045, 0.915 + c.z * 0.50), 0.018, 3), m), e)
    q = par(box(1.10, 0.30, 0.045, m, 0.018, seg=3), e); q.location = (0, 0.0, 1.170)
    q = par(box(1.34, 0.032, 0.070, m2, 0.010), e); q.location = (0, -0.262, 0.735); q.rotation_euler = (-0.185, 0, 0)
    for x in (-0.47, 0.47):
        q = par(box(0.10, 0.040, 0.105, M['gold'], 0.012), e); q.location = (x, -0.275, 0.735); q.rotation_euler = (-0.185, 0, 0)
    q = par(lathe([(0, 0), (0.060, 0), (0.060, 0.045), (0.036, 0.058), (0, 0.058)], M['gold'], 28), e); q.rotation_euler = (math.pi / 2 - 0.185, 0, 0); q.location = (0, -0.275, 0.735)
    q = par(box(0.155, 0.065, 0.175, M['gold'], 0.022, seg=3), e); q.location = (0, -0.345, 0.520)                       # 小锁
    par(tube([(-0.046, -0.345, 0.600), (-0.046, -0.345, 0.672), (-0.024, -0.345, 0.706), (0.024, -0.345, 0.706), (0.046, -0.345, 0.672), (0.046, -0.345, 0.600)], 0.0125, M['gold'], smooth=True), e)
    pts = [(-0.30, 0, 1.16)] + [(0.30 * -math.cos(a), 0, 1.24 + 0.33 * math.sin(a) ** 0.75) for a in np.linspace(0.10, math.pi - 0.10, 15)] + [(0.30, 0, 1.16)]; par(tube(pts, 0.040, m2, smooth=True), e)
    for x in (-0.30, 0.30): q = par(box(0.11, 0.07, 0.10, M['gold'], 0.02), e); q.location = (x, 0, 1.205)
    for x in (-0.62, -0.22, 0.22, 0.62): q = par(ball(0.026, M['gold']), e); q.location = (x, -0.20, 0.0)
    e.scale = (s,) * 3; return e


def emblem(r=0.17):
    """大家认得的标志：一枚金色圆章（圆环 + 菱形，自拟图形）"""
    e = D.objects.new('emb', None); C.collection.objects.link(e); mg = flat('embm', (1.0, 0.72, 0.26), 0.30, metallic=0.5, emit=0.10)
    par(lathe([(r * 0.80, 0), (r, 0), (r, 0.030), (r * 0.80, 0.030)], mg, 48), e); q = par(box(r * 0.80, r * 0.80, 0.030, mg, 0.006), e); q.rotation_euler = (0, 0, math.pi / 4); q.location = (0, 0, 0.015); return e


def cup(s=1.0):
    return lathe([(0, 0), (0.085 * s, 0), (0.075 * s, 0.02 * s), (0.035 * s, 0.05 * s), (0.035 * s, 0.09 * s), (0.10 * s, 0.17 * s), (0.125 * s, 0.27 * s), (0.115 * s, 0.27 * s), (0.09 * s, 0.18 * s), (0, 0.13 * s)], M['porc'], 40)


def gbox(s=1.0):
    """系着金色缎带的礼盒"""
    e = D.objects.new('gbox', None); C.collection.objects.link(e); mb = flat('gb', (0.040, 0.150, 0.330), 0.45, spec=0.4); ml = flat('gl', (0.055, 0.190, 0.400), 0.42, spec=0.4); q = par(box(1.10, 0.80, 0.56, mb, 0.02, seg=3), e); q.location = (0, 0, 0.28); q = par(box(1.16, 0.86, 0.16, ml, 0.02, seg=3), e); q.location = (0, 0, 0.60)
    for dx, dy, dz, z in ((0.13, 0.83, 0.57, 0.28), (1.13, 0.13, 0.57, 0.28), (0.13, 0.89, 0.17, 0.60), (1.19, 0.13, 0.17, 0.60)): q = par(box(dx, dy, dz, M['gold'], 0.004), e); q.location = (0, 0, z)
    for sg in (-1, 1):
        pts = [(0, 0, 0.69)] + [(sg * (0.05 + 0.25 * math.sin(a)), 0, 0.70 + 0.13 * (1 - math.cos(a)) * (1 if a < math.pi else 1)) for a in np.linspace(0.3, math.pi * 1.55, 14)] + [(0, 0, 0.71)]; par(tube(pts, 0.030, M['gold'], smooth=True), e)
    e.scale = (s,) * 3; return e


@shot
def s_five(v):
    """五盏灯照着同一只包：第 1、2、3、4、5 秒依次亮起，问一个就看清一点"""
    room(v, moon=0.9); tabletop(9.0, 12.0, 2.6); b = kbag(1.04); b.rotation_euler = (0, 0, 0.16); X = 0.66 if v else 1.02; Ls = []
    for i in range(5):
        x = (i - 2) * X; L = Lamp(x, 0.0, z=2.95 + (0.0 if i % 2 == 0 else 0.20), zh=2.34 + (0.0 if i % 2 == 0 else 0.10), e=330, spot=40, r=0.25 if v else 0.30, key=34, beam=0.085, cz=1.46); h = L.o.location.z - 0.45; L.o.rotation_euler = (0, math.atan2(x, h) * 0.92, 0); Ls.append(L)
    c = cam(v, ((0, -9.6, 1.95), (0, 0, 1.02), 78), ((0, -8.0, 1.80), (0, 0, 1.16), 46)); y0 = c.location.y; PTS['c'] = uv((0, 0, 0.5))
    def an(t):
        for i, L in enumerate(Ls): L.set(0.985 * ss(t, 1.0 + i, 1.22 + i))
        b.rotation_euler = (0, 0, 0.16 + 0.10 * math.sin(t * 0.5)); c.location.y = y0 + 0.05 * t
    return 0, 8, an


@shot
def s_kelly(v):
    """梯形小锁包：前面立着牌子；1.6–2.4 秒牌子倒扣下去，4–5.2 秒光收窄到小锁一带"""
    L, o, c, an0 = hero(v, lambda: kbag(0.98), rot=0.10, sw=0.13); e = D.objects.new('pl', None); C.collection.objects.link(e); q = par(box(0.86, 0.030, 0.34, M['gold'], 0.012), e); q.location = (0, 0, 0.17); w = par(words('牌子', 0.25, M['ink'], 0.003), e); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, -0.022, 0.17); e.location = (0, -1.05, 0.0)
    def an(t): an0(t); e.rotation_euler = (1.52 * ss(t, 1.6, 2.3), 0, 0); e.location.z = 0.012; k = ss(t, 4.0, 5.2); L.width(1 - 0.40 * k); L.set(1 - 0.12 * k)
    return 0, 7.5, an


@shot
def s_twob(v):
    """两只一模一样的包，右边那只多一枚标志；第 3.0 秒关灯，6.0 秒再亮"""
    room(v); tabletop(8.0, 12.0, 2.0); X = 0.98 if v else 1.42; A, B = bag(0.80), bag(0.80); A.location = (-X, 0, 0); B.location = (X, 0, 0); A.rotation_euler = B.rotation_euler = (0, 0, 0.10); m = emblem(0.15); par(m, B); m.rotation_euler = (math.pi / 2 - 0.19, 0, 0); m.location = (0.0, -0.395, 0.335)
    LA, LB = Lamp(-X, spot=54, e=950), Lamp(X, spot=54, e=950); c = cam(v, ((0, -9.4, 1.95), (0, 0, 0.95), 74), ((0, -8.2, 1.85), (0, 0, 1.14), 48)); y0 = c.location.y; PTS['a'] = uv((-X, 0, 0.5)); PTS['b'] = uv((X, 0, 0.5))
    def an(t):
        k = 1 - 0.985 * ss(t, 3.0, 3.16) + 0.985 * ss(t, 6.0, 6.3); r = 0.10 + 0.08 * math.sin(t * .6); A.rotation_euler = B.rotation_euler = (0, 0, r); LA.set(k); LB.set(k); c.location.y = y0 + 0.05 * t
    return 0, 7.5, an


@shot
def s_solo(v):
    """一瓶酒、一只杯子，窄窄一束光；2.6–4.6 秒光铺开，客人从暗处入席，变成一桌宴席"""
    room(v, moon=0.9, fill=0.35); tabletop(4.0, 13.0, 3.6, cloth=True); b = bottle(0.98); b.location = (-0.20, 0.10, 0); q = cup(1.0); q.location = (0.46, -0.20, 0); L = Lamp(z=3.0, e=860, spot=72); G = []; Cs = []
    for j, y in enumerate((0.3, 2.0, 3.7, 5.4)):
        for x in (-1, 1): g = guest(x * 2.45, y, -0.60, 1.22); G.append((g, x, y, 2.7 + j * 0.30 + (0.12 if x > 0 else 0))); pl = plate_(x * 1.46, y, 0.34); k = cup(0.9); k.location = (x * 1.02, y + 0.02, 0); Cs += [(pl, x, y, j), (k, x, y, j)]
    cs = [candle(x, y, e=12) for x, y in ((-0.72, 2.6), (0.72, 2.6))]; c = cam(v, ((0, -8.8, 2.35), (0, 0.5, 0.92), 68), ((0, -8.0, 2.05), (0, 0.5, 1.18), 47)); y0, z0 = c.location.y, c.location.z
    def an(t):
        k = ss(t, 2.6, 4.6); L.width(0.50 + 0.50 * k); L.set(0.62 + 0.38 * k); flick(cs, t, k); c.location.y = y0 - 0.55 * k + 0.05 * t; c.location.z = z0 + 0.25 * k
        for g, x, y, a in G: u = ss(t, a, a + 1.3); g.location = (x * (2.45 + 3.6 * (1 - u)), y, -0.60 + 0.04 * abs(math.sin(u * 12))); g.rotation_euler = (0, -x * 0.10 * u, 0)
        for o, x, y, j in Cs: o.location.z = -6 * (1 - ss(t, 3.1 + j * 0.30, 3.14 + j * 0.30))
    return 0, 7.5, an


@shot
def s_give(v):
    """送礼：礼盒从左边这位面前推到右边那位面前（0.8–2.2 秒），右边那位低头来看，灯变亮；4.6–6.2 秒灯慢慢变暗"""
    room(v, moon=1.5, fill=0.8); X = 1.10 if v else 1.55; tabletop(9.0, 8.0, -3.2); g = gbox(0.66 if v else 0.74); L = Lamp(0, spot=66, e=950, key=110); A, B = guest(-X, 1.2, -0.52, 1.46, 'pawn2'), guest(X, 1.2, -0.52, 1.46, 'pawn2'); c = cam(v, ((0, -9.4, 2.15), (0, 0.4, 0.98), 77), ((0, -8.2, 1.95), (0, 0.4, 1.12), 50)); y0 = c.location.y
    def an(t):
        u = ss(t, 0.8, 2.2); g.location = (-X * 0.62 + (X * 1.02) * u, -0.10, 0); g.rotation_euler = (0, 0, -0.14 + 0.22 * u); A.rotation_euler = (0.16 * (ss(t, 0.5, 1.2) - ss(t, 2.2, 3.0)), 0.10 * (ss(t, 0.5, 1.2) - ss(t, 2.2, 3.0)), 0); q = ss(t, 1.9, 2.8); B.rotation_euler = (0.20 * q, -0.06 * q, 0)
        L.o.location.x = -X * 0.5 + X * 0.9 * u; L.set(0.45 + 0.55 * ss(t, 1.8, 2.8) - 0.72 * ss(t, 4.6, 6.2)); c.location.y = y0 + 0.05 * t
    return 0, 7, an


@shot
def s_minds(v):
    """一群人，头顶慢慢浮出同一只小包（1.0–4.2 秒，越来越多）；5.4–7.6 秒一只只消失"""
    room(v, moon=1.5, fill=0.7); tabletop(16, 16.0, 4.0); gm = flat('gb2', (1.0, 0.47, 0.09), 0.4, emit=0.55); src = bag(1.0); src.location = (0, 0, -40); P_ = []; r = np.random.default_rng(6); XN = 2 if v else 3
    for j, y in enumerate((-0.6, 1.1, 2.8, 4.5, 6.2, 7.9)):
        for i in range(-XN - 1, XN + 2):
            x = i * 1.22 + (0.61 if j % 2 else 0) + float(r.uniform(-.06, .06)); g = guest(x, y, 0, 0.84, 'pawn2'); e = D.objects.new('mb', None); C.collection.objects.link(e)
            for ch in src.children: m_ = ch.data.copy(); m_.materials.clear(); m_.materials.append(gm); o = D.objects.new('mq', m_); C.collection.objects.link(o); o.parent = e; o.location = ch.location; o.rotation_euler = ch.rotation_euler; o.scale = ch.scale; o.visible_shadow = False
            P_.append((e, x, y, math.hypot(x, y * 0.55) + float(r.uniform(-.3, .3)), float(r.uniform(0, 6)), g))
    P_.sort(key=lambda q: q[3]); n = len(P_); light((0, 1.5, 7.5), (0, 2.2, 0), 520, 3.2, (1.0, 0.78, 0.52)); c = cam(v, ((0, -8.8, 4.3), (0, 1.6, 1.15), 62), ((0, -8.4, 3.7), (0, 1.5, 1.30), 42)); y0 = c.location.y; r2 = np.random.default_rng(3); ordr = r2.permutation(n)
    def an(t):
        for i, (e, x, y, _, ph, g) in enumerate(P_):
            a = 1.0 + 3.0 * (i / n) ** 0.75; d = 5.4 + 2.0 * (ordr[i] / n); u = ss(t, a, a + 0.45) - ss(t, d, d + 0.45); e.scale = (0.25 * max(u, 0.0001),) * 3; e.location = (x, y, 1.50 + 0.05 * math.sin(t * 1.6 + ph) + (0 if u > 0.002 else 40)); e.rotation_euler = (0, 0, 0.35 * math.sin(t * 0.8 + ph)); g.rotation_euler = (0, 0, 0)
        c.location.y = y0 + 0.16 * t
    return 0, 8.5, an
