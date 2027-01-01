# 第 01 期镜头表（由 lamp3d.py 载入）。SH[名字](竖版?) → (起点, 时长, 逐帧动作)；动作时刻写成母带里的秒数，画面里再按旁白对时
SH = {}; PTS = {}
def shot(f): SH[f.__name__[2:]] = f; return f
def cam(v, V, H_, dof=None):
    """V / H_ = (相机, 看向, 焦距[, 平移])"""
    q = V if v else H_; return camera(q[0], q[1], q[2], q[3] if len(q) > 3 else (0, 0), fstop=dof or 0)
def flick(cs, t, on=1.0):
    for i, (o, l, f, e) in enumerate(cs): k = (1 + 0.10 * math.sin(t * 9.1 + i * 2.1) + 0.07 * math.sin(t * 14.7 + i)) * (on if not callable(on) else on(i)); l.data.energy = e * k; f.scale = (max(0.01, min(1, k * 1.5)),) * 2 + (max(0.01, 0.92 * k + 0.08),)
def ss(t, a, b): u = max(0, min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def mv(o, a, b, u): o.location = [x + (y - x) * u for x, y in zip(a, b)]
V1 = ((0, -7.6, 1.75), (0, 0, 0.92), 84); H1 = ((0, -7.6, 1.75), (0, 0, 1.14), 46)          # 单件物品的标准机位（竖 / 横）
def push(c, v, t, d=0.05): c.location.y = (V1 if v else H1)[0][1] + d * t
def hero(v, mk, z=0.0, rot=0.0, d=0.32, sw=0.10, **lk):
    """灯下的一件东西，缓缓摆动"""
    room(v); tabletop(5.2, 12.0, 2.0); o = mk(); o.location = (0, 0, z); r0 = o.rotation_euler.copy(); L = Lamp(**lk); c = cam(v, V1, H1); PTS['c'] = uv((0, 0, z + 0.6)); PTS['top'] = uv((0, 0, 2.0))
    def an(t): o.rotation_euler = (r0[0], r0[1], rot + sw * math.sin(t * 0.55)); push(c, v, t)
    return L, o, c, an


@shot
def s_pine(v):
    """灯下、银盘上的一个菠萝，缓缓转动；第 4.0 秒关灯，6.5 秒再亮"""
    room(v); tabletop(5.2, 12.0, 2.0); dish(0.66); p = pineapple(0.94); p.location = (0, 0, 0.31); L = Lamp(); c = cam(v, V1, H1); PTS['c'] = uv((0, 0, 0.8)); PTS['top'] = uv((0, 0, 1.9))
    def an(t): p.rotation_euler = (0, 0, 0.22 * t); push(c, v, t); L.set(1 - 0.985 * ss(t, 4.0, 4.16) + 0.985 * ss(t, 6.5, 6.8))
    return 0, 8, an


@shot
def s_offbag(v):
    """皮包：第 2.5 秒关灯，5.5 秒再亮"""
    L, o, c, an0 = hero(v, lambda: bag(0.92), rot=0.30, sw=0.08)
    def an(t): an0(t); L.set(1 - 0.985 * ss(t, 2.5, 2.66) + 0.985 * ss(t, 5.5, 5.8))
    return 0, 7, an


@shot
def s_table(v):
    """长餐桌、烛光、客人；菠萝在正中间。0–9 秒慢推；9–11.5 秒菠萝被端走，灯暗下去"""
    room(v, moon=0.8, fill=0.35); tabletop(4.0, 13.0, 3.6, cloth=True); dish(0.60); p = pineapple(0.90); p.location = (0, 0, 0.30); L = Lamp(z=3.0, e=760, spot=70); cs = [candle(x, y, e=13) for x, y in ((-0.98, -0.1), (0.98, -0.1), (-0.8, 3.2), (0.8, 3.2), (0, 6.2))]
    for y in (0.4, 2.2, 4.0, 5.8, 7.6):
        for x in (-1, 1): g = guest(x * 2.62, y, -0.62, 1.22); g.rotation_euler = (0, -x * 0.07, 0); plate_(x * 1.48, y, 0.36)
    c = cam(v, ((0, -9.4, 2.7), (0, 1.0, 0.85), 72), ((0, -8.2, 2.25), (0, 0.8, 1.22), 46)); y0, z0 = c.location.y, c.location.z; PTS['p'] = uv((0, 0, 1.0))
    def an(t): u = t / 12; c.location.y = y0 + 1.7 * u; c.location.z = z0 - 0.25 * u; q = ss(t, 9, 11.2); p.location = (6.4 * ss(t, 9.5, 11.6), -0.7 * q, 0.30 + 1.45 * ss(t, 9, 10.1)); p.rotation_euler = (0, 0, 0.12 * t); L.set(1 - 0.75 * ss(t, 9.6, 11.6)); flick(cs, t, 1 - 0.55 * ss(t, 9.8, 11.8))
    return 0, 12, an


@shot
def s_pair(v):
    """菠萝和皮包各一盏灯；3–5 秒菠萝那边暗下去"""
    room(v); tabletop(8.0, 12.0, 2.0); X = 1.02 if v else 1.45; dish(0.58).location = (-X, 0, 0); p = pineapple(0.84); p.location = (-X, 0, 0.30); b = bag(0.78 if v else 0.86); b.location = (X, 0, 0); b.rotation_euler = (0, 0, 0.16); A, B = Lamp(-X, spot=54, e=1000), Lamp(X, spot=54, e=1000)
    c = cam(v, ((0, -9.4, 1.95), (0, 0, 0.95), 74), ((0, -8.2, 1.85), (0, 0, 1.14), 48)); y0 = c.location.y; PTS['p'] = uv((-X, 0, 0.8)); PTS['b'] = uv((X, 0, 0.6))
    def an(t): p.rotation_euler = (0, 0, 0.16 * t); b.rotation_euler = (0, 0, 0.16 + 0.07 * math.sin(t * .6)); c.location.y = y0 + 0.05 * t; A.set(1 - 0.93 * ss(t, 3, 5)); B.set(1 + 0.12 * ss(t, 3, 5))
    return 0, 7, an


@shot
def s_guests(v):
    """菠萝落到桌子正中（0.4–1.6 秒），两边的客人探身来看（1.8–2.8 秒），灯更亮；5–6.5 秒桌上再多出一个租来的牌子由二维画"""
    room(v, fill=0.35); tabletop(4.4, 12.0, 2.4, cloth=True); dish(0.60); p = pineapple(0.90); L = Lamp(z=3.0); G = []; r = np.random.default_rng(4)
    for y in (-0.2, 1.7, 3.6):
        for x in (-1, 1): g = guest(x * 2.45, y, -0.55, 1.20); G.append((g, x, y)); plate_(x * 1.50, y, 0.34)
    cs = [candle(x, 2.4, e=11) for x in (-0.75, 0.75)]; c = cam(v, ((0, -8.6, 2.35), (0, 0.5, 0.95), 66), ((0, -8.0, 2.0), (0, 0.4, 1.20), 48)); y0 = c.location.y; PTS['p'] = uv((0, 0, 0.9))
    def an(t):
        u = 1 - (1 - max(0, min(1, (t - 0.4) / 1.2))) ** 3; p.location = (0, 0, 0.30 + 2.6 * (1 - u)); p.rotation_euler = (0, 0, 0.9 * (1 - u) + 0.10 * t); L.set(0.55 + 0.45 * ss(t, 1.2, 1.9)); flick(cs, t); c.location.y = y0 + 0.09 * t
        for i, (g, x, y) in enumerate(G): q = ss(t, 1.7 + 0.10 * i, 2.6 + 0.10 * i); g.rotation_euler = (0.10 * q * (1 if y < 0 else -1) * (abs(y) > .1), -x * (0.03 + 0.24 * q), 0); g.location.x = x * (2.45 - 0.10 * q)
    return 0, 7, an


@shot
def s_flood(v):
    """一个菠萝变成满桌菠萝，灯光被摊薄"""
    room(v); tabletop(8.4, 12.0, 3.4); p = pineapple(0.86); p.location = (0, 0, 0.0); lo = pineapple(0.86, hi=False, seed=5); lo.location = (0, 0, -30); L = Lamp(z=3.6, e=1500, spot=70, key=150, tz=0.8); r = np.random.default_rng(12); P_ = []
    for j, y in enumerate((-1.1, 0.0, 1.1, 2.2, 3.3, 4.4, 5.5)):
        for i in range(-4, 5):
            x = i * 0.92 + (0.46 if j % 2 else 0) + float(r.uniform(-.06, .06))
            if (abs(x) < 0.5 and j == 1) or abs(x) > 3.9: continue
            o = D.objects.new('pp', lo.data); C.collection.objects.link(o); q = D.objects.new('cc', lo.children[0].data); C.collection.objects.link(q); par(q, o); o.rotation_euler = (0, 0, float(r.uniform(0, 6))); o.location = (x, y, 20); P_.append((o, x, y, math.hypot(x, y * 0.8) + float(r.uniform(-.25, .25))))
    P_.sort(key=lambda q: q[3]); n = len(P_); c = cam(v, ((0, -8.6, 3.5), (0, 0.6, 0.75), 60), ((0, -8.4, 2.9), (0, 0.6, 1.25), 42)); z0, y0 = c.location.z, c.location.y
    def an(t):
        for i, (o, x, y, _) in enumerate(P_):
            a = 1.0 + 3.2 * (i / n) ** 0.72; u = max(0, min(1, (t - a) / 0.55)); o.location = (x, y, 4.6 * (1 - u * u) if u > 0 else 30)
        k = ss(t, 1.2, 4.6); L.set(1 - 0.76 * k, 1 - 0.62 * k); L.width(1 + 0.45 * k); c.location.y = y0 - 0.9 * ss(t, 0.8, 5); c.location.z = z0 + 0.5 * ss(t, 0.8, 5); p.rotation_euler = (0, 0, 0.1 * t)
    return 0, 6.5, an


@shot
def s_sweep(v):
    """灯从手机扫到皮包；床垫一直在暗处（7–8 秒灯停在皮包上）"""
    room(v, moon=1.3); tabletop(10, 12.0, 2.6); X = 1.05 if v else 1.7; f = phone(0.92, 'orange'); f.location = (-X, 0, 0.0); st = stand(f, 0.7); st.location = (-X, 0.02, 0.05); b = bag(0.80); b.location = (X, 0, 0); b.rotation_euler = (0, 0, 0.18); m = bed(0.95); m.location = ((0.0 if v else 0.0), 2.9, 0); m.rotation_euler = (0, 0, 0.28); L = Lamp(spot=52, e=1050)
    c = cam(v, ((0, -9.4, 2.5), (0, 0.5, 0.95), 70), ((0, -8.6, 2.2), (0, 0.4, 1.14), 47)); y0 = c.location.y; PTS['f'] = uv((-X, 0, 0.7)); PTS['b'] = uv((X, 0, 0.6)); PTS['bed'] = uv((0, 2.9, 0.5))
    def an(t): u = ss(t, 3.0, 5.0); L.o.location.x = -X - 1.6 * (1 - ss(t, 0.2, 1.8)) + 2 * X * u; c.location.y = y0 + 0.05 * t
    return 0, 7.5, an


@shot
def s_bags(v):
    """一个皮包 → 一排 → 一屋子，灯光越摊越薄"""
    room(v); tabletop(10, 14.0, 4.2); b = bag(0.80); L = Lamp(z=3.2, e=1200, key=130); P_ = []; src = [b] + list(b.children)
    for j, y in enumerate((0.0, 1.5, 3.0, 4.5, 6.0, 7.5)):
        for i in range(-3, 4):
            if j == 0 and i == 0: continue
            e = D.objects.new('bb', None); C.collection.objects.link(e); e.scale = (0.80,) * 3
            for ch in b.children: q = D.objects.new('bq', ch.data); C.collection.objects.link(q); q.parent = e; q.location = ch.location; q.rotation_euler = ch.rotation_euler; q.scale = ch.scale
            P_.append((e, i * 1.62 + (0.81 if j % 2 else 0), y, j * 1.0 + abs(i) * 0.55))
    P_.sort(key=lambda q: q[3]); n = len(P_); c = cam(v, ((0, -8.4, 2.7), (0, 0.6, 0.80), 66), ((0, -8.2, 2.5), (0, 0.6, 1.15), 45)); y0, z0 = c.location.y, c.location.z
    def an(t):
        for i, (e, x, y, _) in enumerate(P_): a = 1.4 + 3.8 * (i / n) ** 0.8; u = max(0, min(1, (t - a) / 0.5)); e.location = (x, y, 3.8 * (1 - u) ** 2 if u > 0 else 40)
        k = ss(t, 1.8, 5.4); L.set(1 - 0.74 * k, 1 - 0.66 * k); L.width(1 + 0.5 * k); c.location.y = y0 - 1.3 * ss(t, 1, 5.5); c.location.z = z0 + 0.9 * ss(t, 1, 5.5)
    return 0, 7, an


ITEMS = ('pine', 'bag', 'phone', 'card', 'bottle', 'gift')
@shot
def s_wheel(v):
    """转盘：依次把 菠萝 / 皮包 / 手机 / 会员卡 / 酒瓶 / 水果礼盒 送到灯下；每件停 2.0 秒，转 0.9 秒"""
    room(v); D_ = 2.45; hub = D.objects.new('hub', None); C.collection.objects.link(hub); hub.location = (0, D_, 0); q = lathe([(0, 0), (3.72, 0), (3.78, -0.05), (3.78, -0.16), (0, -0.16)], M['table'], 128); par(q, hub); q = lathe([(3.55, 0.004), (3.58, 0.008), (3.61, 0.004)], M['gold'], 128); par(q, hub)
    g = box(24, 24, 0.1, M['iron'], 0); g.location = (0, 4, -0.9); O = []
    for i in range(6):
        a = i * math.pi / 3; e = D.objects.new('it', None); C.collection.objects.link(e); e.location = (-D_ * math.sin(a), -D_ * math.cos(a), 0); par(e, hub); e.rotation_euler = (0, 0, -a)
        if i == 0: x = par(dish(0.58), e); o = pineapple(0.84); o.location = (0, 0, 0.30)
        elif i == 1: o = bag(0.82)
        elif i == 2: o = phone(0.95); par(stand(o, 0.7), e)
        elif i == 3: o = mcard(0.92); par(stand(o, 1.0), e)
        elif i == 4: o = bottle(1.12)
        else: o = gift(0.86); o.location = (0, 0.06, 0)
        par(o, e); O.append((o, o.rotation_euler.copy(), e))
    L = Lamp(e=1000, spot=58); c = cam(v, V1, H1); PTS['c'] = uv((0, 0, 0.7))
    def an(t):
        k = min(5, int(t / 2.9)); u = ss(t - k * 2.9, 2.0, 2.9) if k < 5 else 0; s = k + u; hub.rotation_euler = (0, 0, s * math.pi / 3); L.set(1 - 0.35 * math.sin(math.pi * u))
        for i, (o, r0, e) in enumerate(O): far = abs((i - s + 3) % 6 - 3); e.location.z = -9 if far > 2.55 else 0; o.rotation_euler = (r0[0], r0[1], 0.16 * math.sin((t - i * 2.9) * 0.9) + (0.2 if i in (1, 5) else 0))
    return 0, 16.5, an


@shot
def s_card(v):
    """会员卡：1–2.5 秒灯暗下去，4–5.5 秒恢复到八成"""
    room(v); tabletop(5.2, 12.0, 2.0); o = mcard(1.0); stand(o, 1.1); L = Lamp(); c = cam(v, V1, H1); r0 = o.rotation_euler.copy()
    def an(t): o.rotation_euler = (r0[0], r0[1], 0.16 * math.sin(t * .6)); push(c, v, t); L.set(1 - 0.86 * ss(t, 1, 2.5) + 0.66 * ss(t, 4, 5.5))
    return 0, 6.5, an


@shot
def s_bottle(v):
    """白瓷酒瓶：3–4.6 秒光柱收窄变暗，6–7.4 秒稍稍恢复"""
    L, o, c, an0 = hero(v, lambda: bottle(1.22), sw=0.14, spot=74)
    def an(t): an0(t); k = ss(t, 3, 4.6) - 0.42 * ss(t, 6, 7.4); L.width(1 - 0.46 * k); L.set(1 - 0.36 * k)
    return 0, 8.5, an


@shot
def s_gift(v):
    """水果礼盒，盒身贴着“老陈”标签；2–3 秒灯变亮"""
    L, o, c, an0 = hero(v, lambda: gift(1.0), rot=0.12, sw=0.12)
    def an(t): an0(t); L.set(0.55 + 0.50 * ss(t, 1.6, 2.8))
    return 0, 6, an


@shot
def s_leave(v):
    """长桌上摆着酒瓶，客人一对一对离席，蜡烛熄灭，灯暗下去"""
    room(v, moon=0.9, fill=0.35); tabletop(4.0, 13.0, 3.6, cloth=True); b = bottle(1.05); L = Lamp(z=3.0, e=900, spot=70); cs = [candle(x, y, e=13) for x, y in ((-0.9, 0.2), (0.9, 0.2), (-0.8, 3.2), (0.8, 3.2))]; G = []
    for j, y in enumerate((0.2, 2.0, 3.8, 5.6, 7.4)):
        for x in (-1, 1): g = guest(x * 2.62, y, -0.62, 1.22); G.append((g, x, y, 1.0 + (4 - j) * 0.55 + (0.28 if x > 0 else 0))); plate_(x * 1.48, y, 0.36)
    c = cam(v, ((0, -8.8, 2.6), (0, 0.9, 0.88), 68), ((0, -8.0, 2.2), (0, 0.8, 1.20), 46)); y0 = c.location.y
    def an(t):
        for g, x, y, a in G: u = ss(t, a, a + 1.6); g.location = (x * (2.62 + 5.2 * u), y + 0.8 * u, -0.62 + 0.05 * abs(math.sin(u * 14))); g.rotation_euler = (0, -x * 0.06 * (1 - u), x * 0.7 * u)
        L.set(1 - 0.66 * ss(t, 2.0, 5.2)); flick(cs, t, lambda i: 1 - ss(t, 2.2 + 0.7 * (i % 2) + 0.9 * (i < 2), 2.7 + 0.7 * (i % 2) + 0.9 * (i < 2))); c.location.y = y0 - 0.08 * t
    return 0, 7, an


@shot
def s_mood(v):
    """东西没有变，灯光一会儿亮、一会儿暗（1.5–3 秒变冷变暗，4.5–6 秒恢复）"""
    L, o, c, an0 = hero(v, lambda: bag(0.92), rot=0.26, sw=0.03)
    def an(t): an0(t); k = ss(t, 1.5, 3) - ss(t, 4.5, 6); L.set(1 - 0.80 * k); L.l.data.color = L.kl.data.color = (1.0 - 0.45 * k, 0.76 - 0.04 * k, 0.48 + 0.50 * k)
    return 0, 7, an


@shot
def s_envy(v):
    """别人有的，自己没有：两个人并排坐，灯只照着左边那位和他面前的皮包；右边那位面前是空的，1.0–2.0 秒转身探过去看，3.2–4.0 秒又缩回来"""
    room(v, moon=1.5, fill=0.8); X = 1.02 if v else 1.45; tabletop(9.0, 8.0, -3.2); b = bag(0.60 if v else 0.66); b.location = (-X - 0.26, -0.15, 0); b.rotation_euler = (0, 0, 0.14); L = Lamp(-X, spot=60, e=1000, key=110); G = [guest(x, 1.25, -0.52, 1.46, m) for x, m in ((-X + 0.30, 'pawn2'), (X, 'pawn2'))]
    c = cam(v, ((0, -9.4, 2.15), (0, 0.4, 0.98), 77), ((0, -8.2, 1.95), (0, 0.4, 1.12), 50)); y0 = c.location.y; PTS['b'] = uv((-X, 0, 0.6)); PTS['e'] = uv((X, 0, 0.3))
    def an(t):
        q = ss(t, 1.0, 2.0) - 0.75 * ss(t, 3.2, 4.0); d = ss(t, 3.2, 4.1); G[1].rotation_euler = (0.05 * q + 0.16 * d, -0.30 * q, 0); G[1].location = (X - 0.10 * q, 1.25, -0.52 - 0.26 * d); G[0].rotation_euler = (-0.05 * ss(t, 0.3, 1.0), 0, 0); L.set(0.35 + 0.65 * ss(t, 0.1, 0.7)); b.rotation_euler = (0, 0, 0.14 + 0.05 * math.sin(t * .8)); c.location.y = y0 + 0.07 * t
    return 0, 4.8, an


@shot
def s_final(v):
    """夜里的房间：窗外是城市灯火；一个人站在桌边，5.0 秒拉下灯绳，灯灭，月光还在"""
    s, R = room(v, moon=1.0); tabletop(5.0, 3.4, 0.5); dish(0.60); p = pineapple(0.88); p.location = (0, 0, 0.30); L = Lamp(cord=6); wall = flat('wall', (0.055, 0.06, 0.085), 0.9); r = np.random.default_rng(8)
    Y = 5.6; W0, W1, Z0, Z1 = -2.7, 2.7, 0.2, 4.4
    for dx, dz, x, z in ((20, 6, 0, Z0 - 3), (20, 6, 0, Z1 + 3), (10, 12, W0 - 5, 2), (10, 12, W1 + 5, 2)): q = box(dx, 0.2, dz, wall, 0); q.location = (x, Y, z)
    fr = flat('frame', (0.16, 0.13, 0.10), 0.5)
    for dx, dz, x, z in ((0.12, Z1 - Z0, 0, (Z0 + Z1) / 2), (W1 - W0, 0.10, 0, 2.5), (W1 - W0 + .3, 0.16, 0, Z0), (W1 - W0 + .3, 0.16, 0, Z1), (0.16, Z1 - Z0, W0, (Z0 + Z1) / 2), (0.16, Z1 - Z0, W1, (Z0 + Z1) / 2)): q = box(dx, 0.26, dz, fr, 0.01); q.location = (x, Y - 0.06, z)
    sky = glow('sky', (0.030, 0.050, 0.115), 0.45); q = box(40, 0.1, 24, sky, 0); q.location = (0, 26, 6); bl = flat('bl', (0.012, 0.016, 0.030), 0.9); lit = [glow('w%d' % i, c_, e_) for i, (c_, e_) in enumerate((((1.0, 0.62, 0.26), 1.7), ((1.0, 0.76, 0.44), 1.2), ((0.50, 0.72, 1.0), 0.8)))]
    for i in range(26):
        x = -9.5 + i * 0.76 + float(r.uniform(-.2, .2)); h = float(r.uniform(2.2, 6.2)); y = 18 + float(r.uniform(0, 4)); w = float(r.uniform(.7, 1.2)); q = box(w, 0.6, h + 4, bl, 0); q.location = (x, y, h / 2 - 2)
        for zz in np.arange(-0.6, h - .3, 0.34):
            for xx in np.arange(-w / 2 + .14, w / 2 - .06, 0.20):
                if r.random() < 0.34: q = box(0.09, 0.02, 0.13, lit[int(r.integers(0, 3))], 0); q.location = (x + float(xx), y - 0.32, float(zz))
    mo = light((-1.6, 5.2, 4.0), (0.2, 0, 0.7), 170, 2.6, (0.50, 0.66, 1.0), gloss=False); X = 1.45 if v else 1.75; g = guest(X, 0.35, -0.75, 1.62, 'pawn'); hand = tube([(0, 0, 0), (0, 0, -1.15)], 0.010, M['paper']); hand.location = (0.62, -0.1, 2.72); kn = ball(0.045, M['gold']); kn.location = (0.62, -0.1, 1.55); arm = tube([(0, 0, 0), (0, 0, 1)], 0.075, M['pawn'])
    c = cam(v, ((0, -8.6, 2.0), (0.10, 0, 1.0), 72), ((0, -8.2, 1.8), (0.1, 0, 1.16), 48), dof=0.62); y0 = c.location.y
    def an(t):
        u = ss(t, 3.4, 4.6) - ss(t, 5.4, 6.6); d = 0.16 * (ss(t, 4.7, 5.0) - ss(t, 5.0, 5.3)); g.rotation_euler = (0, -0.10 * u, 0); hand.location.z = 2.72 - d; kn.location.z = 1.55 - d
        a = Vector((X - 0.22 - 0.1 * u, 0.2, 0.62)); b_ = Vector((X - 0.36, -0.15, -0.05)).lerp(Vector((0.70, -0.12, 1.50 - d)), u); w = b_ - a; arm.location = a; arm.scale = (1, 1, w.length); arm.rotation_euler = w.to_track_quat('Z', 'Y').to_euler(); L.set(1 - 0.99 * ss(t, 5.0, 5.12)); p.rotation_euler = (0, 0, 0.08 * t); c.location.y = y0 - 0.06 * t
    return 0, 10, an


exec(compile(open(os.path.join(HERE, 'shots01b.py'), encoding='utf-8').read(), 'shots01b.py', 'exec'))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'pts':
    out = {}
    for nm in (sys.argv[2].split(',') if len(sys.argv) > 2 else SH):
        for o in 'vh': PTS.clear(); SH[nm](o == 'v'); out[nm + '_' + o] = dict(PTS)
    p = os.path.join(WORK, 'r3pts.json'); q = json.load(open(p)) if os.path.exists(p) else {}; q.update(out); json.dump(q, open(p, 'w'), indent=1); print('pts ok'); sys.exit()
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; PTS.clear(); A, dur, an = SH[nm](o == 'v'); n = max(1, int(round(dur * FPS))); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 3 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    for f in ([int(float(x) * FPS) for x in st.split(',')] if st else [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(f0, min(f1, n), step)):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        an(f / FPS); C.view_layer.update(); shoot(p)
    print('ok', nm, o, f0, f1, flush=True)
