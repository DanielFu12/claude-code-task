# 第 21 期全部三维镜头，都是“母带”：返回 (0, 时长, 逐帧函数)，动作写在固定的帧上，分镜里按旁白重新对时间（s21_base.am()）。
PTS = {}
def mark(tag, p): PTS[tag] = uv(p)
SH = {}; Q = os.environ.get('PTSONLY')
CK = os.path.join(WORK, 'sim3d_c'); os.makedirs(CK, exist_ok=True)
def sims(tag, act, pas, n, **kw):
    """刚体结果存盘：竖横两版、重渲都用同一次计算"""
    p = os.path.join(CK, tag + '.json')
    if os.path.exists(p):
        d = json.load(open(p)); 
        for o in act: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        return {o: [(Vector(a), __import__('mathutils').Quaternion(b)) for a, b in q] for o, q in zip(act, d)}
    S = simulate(act, pas, n, **kw); json.dump([[(tuple(a), tuple(b)) for a, b in S[o]] for o in act], open(p, 'w')); return S
def man(h=0.46, mat=None, rob=None, fine=False):
    """小人：头、身子、两条腿两只胳膊。walk(相位) 迈步"""
    r = D.objects.new('Man', None); C.collection.objects.link(r); m = mat or M['pawn']; k = h / 1.72
    hd = par(ball(0.115 * k, m), r); hd.location = (0, 0, 1.60 * k); hd.scale = (0.92, 1, 1.12); bd = par(lathe([(0, 0.80 * k), (0.135 * k, 0.82 * k), (0.150 * k, 0.95 * k), (0.165 * k, 1.20 * k), (0.185 * k, 1.36 * k), (0.12 * k, 1.44 * k), (0.05 * k, 1.47 * k), (0.05 * k, 1.52 * k), (0, 1.52 * k)], m, 20), r) if not fine else par(lathe([(0, 0.70 * k), (0.150 * k, 0.71 * k), (0.152 * k, 0.86 * k), (0.146 * k, 1.02 * k), (0.160 * k, 1.20 * k), (0.178 * k, 1.31 * k), (0.176 * k, 1.36 * k), (0.150 * k, 1.405 * k), (0.105 * k, 1.440 * k), (0.066 * k, 1.462 * k), (0.052 * k, 1.485 * k), (0.050 * k, 1.53 * k), (0, 1.53 * k)], m, 40), r); bd.scale = (0.66, 1, 1); lg = []
    for sg in (1, -1):
        l = par(lathe([(0, -0.84 * k), (0.050 * k, -0.84 * k), (0.060 * k, -0.45 * k), (0.085 * k, 0), (0, 0.02)], m, 12), r); l.location = (0, sg * 0.075 * k, 0.86 * k); ft = par(box(0.20 * k, 0.085 * k, 0.06 * k, m, 0.008 * k), l); ft.location = (0.05 * k, 0, -0.83 * k); a = par(lathe([(0, -0.62 * k), (0.032 * k, -0.62 * k), (0.045 * k, -0.30 * k), (0.052 * k, 0), (0, 0.01)] if not fine else [(0, -0.655 * k), (0.022 * k, -0.645 * k), (0.034 * k, -0.60 * k), (0.030 * k, -0.54 * k), (0.041 * k, -0.30 * k), (0.052 * k, -0.08 * k), (0.050 * k, -0.02 * k), (0.036 * k, 0.018 * k), (0.015 * k, 0.034 * k), (0, 0.036 * k)], m, 24), r); a.location = (0, sg * (0.168 if fine else 0.180) * k, 1.36 * k); lg.append((l, a, sg))
    def walk(ph, amp=0.46):
        q = math.sin(ph)
        for l, a, sg in lg: l.rotation_euler = (0, -sg * q * amp, 0); a.rotation_euler = (0, sg * q * amp * 0.8, 0)
        hd.location.z = (1.60 - 0.02 * q * q) * k
    walk(0, 0.0); r['h'] = h; return r, walk


PILE = [(-0.62, 0.10), (0.05, 0.22), (0.66, 0.05), (-0.30, -0.42), (0.36, -0.40), (-0.20, -0.02), (0.28, 0.02), (0.02, -0.18), (0.0, 0.05)]
def pile(n=9, at=(0, 0), key=None):
    """一堆散石：从低处一块一块落下来，自己堆成的样子。返回 (石头, 每帧位置)"""
    A = Arch(piers=False, lit=False, base=False, key=key); st = A.st; r = random.Random(8)
    for i, o in enumerate(st): o.location = (PILE[i][0] * 0.8, PILE[i][1] * 0.8, 0.45 + 0.66 * i); o.rotation_euler = (r.uniform(-.3, .3), r.uniform(0, 6.28), r.uniform(-.5, .5))
    C.view_layer.update(); f = box(12, 12, 0.4, M['slab'], 0); f.location = (0, 0, -0.2); W_ = []      # 四周一圈看不见的挡板，石头才堆得起来
    for k in range(10): a = 2 * math.pi * k / 10; q = box(0.2, 1.1, 1.4, M['slab'], 0); q.location = (1.24 * math.cos(a), 1.02 * math.sin(a), 0.62); q.rotation_euler = (0, 0.22, a); W_.append(q)
    C.view_layer.update(); S = sims('pile', st, [f] + W_, 130, fr=0.95, sub=20, mass=60); play(S, 129)
    for q in W_: q.location.z = -9
    C.view_layer.update(); S2 = sims('pile2', st, [f], 150, fr=0.95, sub=20, mass=60); S = {o: S[o] + S2[o] for o in st}
    for q in [f] + W_: q.hide_render = True
    S = {o: [(p + Vector((at[0], at[1], 0)), q) for p, q in T] for o, T in S.items()}; return st, S
def fly(p0, q0, p1, q1, u, up=0.8):
    e = ez(u, 0, 1); p = p0.lerp(p1, e); p.z += up * math.sin(math.pi * min(1, e)) * (1 - 0.35 * e); return p, q0.slerp(q1, e)
def put(o, p, q): o.rotation_mode = 'QUATERNION'; o.location = p; o.rotation_quaternion = q
QI = __import__('mathutils').Quaternion((1, 0, 0, 0))


def sh_loop(v):
    """母带：光沿石拱走一圈（120 帧，首尾相接）"""
    s, L, G = stage(v); A = Arch(); R = Runner(A); cam(v); n = 120
    for i in range(A.n): mark('s%d' % i, A.P(i)); mark('o%d' % i, A.P(i, 1.25))
    for i in range(A.n + 1): mark('j%d' % i, A.P(i - 0.5))
    mark('top', A.P(4, 1.0)); mark('foot', (0, -0.7, 0)); mark('in', (0, -0.4, 0.9))
    def an(t): u = t * FPS / n; A.pulse(u); R.set(u)
    return 0, n / FPS, an
SH['loop'] = sh_loop


def sh_loop5(v):
    """母带：五块大石头的拱，光走一圈（90 帧，循环）"""
    s, L, G = stage(v); A = Arch(n=5, seed=5); R = Runner(A); cam(v); n = 90
    for i in range(5): mark('s%d' % i, A.P(i)); mark('o%d' % i, A.P(i, 1.35))
    mark('foot', (0, -0.7, 0))
    def an(t): u = t * FPS / n; A.pulse(u, w=0.10); R.set(u)
    return 0, n / FPS, an
SH['loop5'] = sh_loop5


def sh_lean(v):
    """p2：左右两半各往中间倒，倒到一起，就顶住了（0–8 斜着；8–38 倒下；38 顶上；到 90 帧）"""
    s, L, G = stage(v); A = Arch(n=8); cam(v); H_ = []
    for sg, ids in ((1, range(4)), (-1, range(4, 8))):
        e = D.objects.new('half', None); C.collection.objects.link(e); e.location = (sg * A.R, 0, A.h0); C.view_layer.update()
        for i in ids:
            for o in [A.st[i]]: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = mw
        A.J[4].hide_render = True; js = [j for k, j in enumerate(A.J) if (k in (1, 2, 3) if sg > 0 else k in (5, 6, 7))]
        for o in js: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = mw
        H_.append((e, sg))
    d = ball(0.02, M['pawn']); d.hide_render = True
    mark('top', A.P(3.5, 1.0)); mark('mid', A.P(3.5, 0.5)); mark('l', A.P(5.5, 0.5)); mark('r', A.P(1.5, 0.5)); mark('lo', A.P(5.5, 1.3)); mark('ro', A.P(1.5, 1.3)); mark('foot', (0, -0.7, 0))
    def an(t):
        f = t * FPS; u = cl((f - 8) / 30); w = (1 - u * u) if u < 1 else 0.0; b = 0.05 * math.exp(-(f - 38) / 5) * math.sin((f - 38) * 0.9) if f > 38 else 0
        for e, sg in H_: e.rotation_euler = (0, sg * (0.23 * w + max(0, b) * 0.3), 0)
        A.J[4].hide_render = f < 38; A.lit(0); k = math.exp(-((f - 40) / 9) ** 2) * 7 + (1.6 * cl((f - 38) / 14) if f > 38 else 0)
        for i, m in enumerate(A.jm): setg(m, k * (1.4 if i == 4 else 0.8) if f > 37 else 0.0)
    return 0, 3.0, an
SH['lean'] = sh_lean


def sh_pile(v):
    """一堆散石被一块块搬走（150 帧：0–8 停；之后每 22 帧搬走一块，共 6 块）"""
    s, L, G = stage(v); st, S = pile(); cam(v, ((1.2, -7.6, 3.0), (0.12, 0, 0.45), 62), ((1.2, -7.6, 2.8), (0, 0, 0.62), 62)); play(S, 279); C.view_layer.update(); z = {o: (o.location.copy(), o.rotation_quaternion.copy()) for o in st}; od = sorted(st, key=lambda o: -o.location.z)[:6]
    for i, o in enumerate(od): mark('t%d' % i, o.location + Vector((0, 0, 0.3)))
    mark('top', (0, 0, 1.35)); mark('foot', (0, -1.2, 0))
    def an(t):
        f = t * FPS
        for o in st: put(o, *z[o])
        for i, o in enumerate(od):
            u = cl((f - 8 - 22 * i) / 34); p, q = z[o]; e = u * u * (3 - 2 * u); sg = 1 if i % 2 == 0 else -1; put(o, p + Vector((sg * 3.4 * e ** 1.5, -0.3 * e, 1.15 * math.sin(math.pi * min(1, e * 1.0)) * (1 - 0.2 * e) + 0.25 * e)), q @ Euler((0, 0.5 * e * sg, 0)).to_quaternion())
    return 0, 5.0, an
SH['pile'] = sh_pile


def sh_rise(v):
    """石头先一块块落成一堆（0–70），再一块块立起来，砌成拱（85–200），石缝亮起（200–230）"""
    s, L, G = stage(v); A = Arch(); st, S = pile(at=(0, -0.1)); cam(v); C.view_layer.update(); E = [o.location.copy() for o in A.st]; T0 = [S[o][279] for o in st]; od = [0, 8, 1, 7, 2, 6, 3, 5, 4]
    for o in A.st: o.hide_render = True
    src = sorted(range(9), key=lambda i: -T0[i][0].z)      # 从最上面的石头开始搬
    slot = {st[src[k]]: od[k] for k in range(9)}; rk = {st[src[k]]: k for k in range(9)}
    # 石头换成拱上那块的外形：飞的时候就用拱石自己
    QT = {A.st[slot[o]]: (S[o], rk[o]) for o in st}
    for o in st: o.hide_render = True
    for o in A.st: o.hide_render = False
    for i in range(9): mark('s%d' % i, A.P(i))
    mark('top', A.P(4, 1.0)); mark('foot', (0, -0.9, 0)); mark('pt', (0, 0, 1.35))
    def an(t):
        f = t * FPS
        for i, o in enumerate(A.st):
            T, k = QT[o]; x = cl(f * 3.4, 0, 279); j = int(x); p0, q0 = T[j]; a = 85 + 12 * k; u = cl((f - a) / 24)
            if u <= 0: put(o, p0, q0)
            else: p, q = fly(T[279][0], T[279][1], E[i], QI, u, 0.75); put(o, p - A.at * 0, q)
        kp = cl((f - 70) / 14)
        for q in A.pier: q.location.z = q.get('z0', q.location.z) if 'z0' in q else q.location.z; q['z0'] = q['z0'] if 'z0' in q else q.location.z; q.location.z = q['z0'] - 0.72 * (1 - ez(kp, 0, 1)); q.hide_render = kp <= 0
        e = cl((f - 198) / 14); A.lit(e * 1.6 + 5 * math.exp(-((f - 206) / 8) ** 2))
        for o in A.J: o.hide_render = f < 190
        A.bl.hide_render = f < 190
    return 0, 230 / FPS, an
SH['rise'] = sh_rise


def sh_load(v):
    """石拱压得越重，石缝咬得越紧（0–15 停；15–40 放上第一块；55–80 第二块；到 110 帧）"""
    s, L, G = stage(v); A = Arch(); cam(v, ((1.5, -9.6, 3.0), (0, 0, 1.18), 88), ((1.6, -9.8, 2.6), (0, 0, 1.30), 56)); W1 = box(0.92, 0.70, 0.26, M['iron'], 0.03, seg=3); W2 = box(0.70, 0.58, 0.24, M['iron'], 0.03, seg=3); z1 = A.h0 + A.R + 0.125; z2 = z1 + 0.255
    for i in range(9): mark('s%d' % i, A.P(i))
    mark('w1', (0, -0.36, z1)); mark('w2', (0, -0.36, z2)); mark('top', (0, 0, z2 + 0.2)); mark('foot', (0, -0.7, 0)); sad = [par(box(0.10, 0.66, 0.05, M['iron'], 0.01), W1) for _ in range(2)]
    for q, x in zip(sad, (-0.36, 0.36)): q.location = (x, 0, -0.145)
    def drop(f, a): u = cl((f - a) / 25); return 1.7 * (1 - u) ** 2 * (1 + 0.0 * u)
    def an(t):
        f = t * FPS; W1.location = (0, 0, z1 + drop(f, 15)); W2.location = (0, 0, z2 + drop(f, 55)); W1.hide_render = f < 12; W2.hide_render = f < 52; k = 0.7 + 1.5 * cl((f - 38) / 8) + 5 * math.exp(-((f - 42) / 6) ** 2) + 1.8 * cl((f - 78) / 8) + 6 * math.exp(-((f - 82) / 6) ** 2); A.lit(k)
        for o, r0 in zip(A.st, A.rest): sq = 0.012 * (math.exp(-((f - 41) / 3) ** 2) + math.exp(-((f - 81) / 3) ** 2)); o.location = (r0.x, 0, r0.z - sq)
    return 0, 110 / FPS, an
SH['load'] = sh_load


def sh_five(v):
    """五块石头一块块落在地上排成一排（每 24 帧一块，0–120），再飞起来砌成拱（135–205），石缝亮（205–225）"""
    s, L, G = stage(v); A = Arch(n=5, seed=5); cam(v); C.view_layer.update(); E = [o.location.copy() for o in A.st]; X = (0.60, 0.60); r = random.Random(2); W_ = 0.52 if v else 0.94; O_ = [4, 3, 2, 1, 0]; R0 = []
    for k, i in enumerate(O_): am = math.pi * (i + 0.5) / 5; R0.append((Vector(((k - 2) * W_, -1.10 if not v else (-1.15 if k % 2 == 0 else -0.30), 0.31)), Euler((0, am - math.pi / 2, 0)).to_quaternion()))
    for k in range(5): mark('g%d' % k, R0[k][0] + Vector((0, -0.4, 0.0))); mark('gt%d' % k, R0[k][0] + Vector((0, 0, 0.42)))
    for i in range(5): mark('s%d' % i, A.P(i)); mark('o%d' % i, A.P(i, 1.35))
    mark('foot', (0, -0.9, 0)); z0 = [q.location.z for q in A.pier]
    def an(t):
        f = t * FPS
        for k, i in enumerate(O_):
            o = A.st[i]; a = 24 * k; u = cl((f - a) / 12); p, q = R0[k]; b = 0.05 * max(0, math.sin((f - a - 12) * 0.5)) * math.exp(-(f - a - 12) / 5) if f > a + 12 else 0; o.hide_render = f < a; w = cl((f - 135 - 9 * k) / 32)
            if w <= 0: put(o, p + Vector((0, 0, 2.6 * (1 - u * u) + b)), q)
            else: put(o, *fly(p, q, E[i], QI, w, 0.6))
        kp = cl((f - 122) / 14)
        for q, z in zip(A.pier, z0): q.location.z = z - 0.72 * (1 - ez(kp, 0, 1)); q.hide_render = kp <= 0
        e = cl((f - 204) / 10); A.lit(e * 1.6 + 5 * math.exp(-((f - 211) / 7) ** 2))
        for o in A.J: o.hide_render = f < 202
        A.bl.hide_render = f < 202
    return 0, 225 / FPS, an
SH['five'] = sh_five


def sh_steal(v):
    """p11：照着拱上的一块，搬回自己家：放在空地上，歪倒了（0–15 停；15–70 搬；70–100 歪倒；到 120 帧）"""
    s, L, G = stage(v); A = Arch(at=(-0.35 if v else -0.95, 0.5, 0)); A.lit(1.5); i = 2; o = wedge(A.r, A.R, A.ang[i], A.ang[i + 1], A.d, M['stone'], 302); q0 = QI; p0 = A.P(i) + Vector((0, A.d / 2, 0)); p1 = Vector((0.80, -2.15, 0.30)) if v else Vector((2.05, -0.75, 0.30)); am = math.pi * (i + 0.5) / 9; q1 = Euler((0, am - math.pi / 2, 0)).to_quaternion(); cam(v, ((1.5, -9.6, 3.1), (0.10, -0.2, 0.66), 80), ((1.6, -9.6, 2.7), (0.25, 0, 0.98), 54))
    mark('one', p1 + Vector((0, -0.3, 0.45))); mark('gnd', p1 + Vector((0, -0.6, -0.3))); mark('top', A.P(4, 1.0)); mark('from', A.P(i)); mark('foot', (0, -1.6, 0))
    def an(t):
        f = t * FPS; u = cl((f - 15) / 55); e = ez(u, 0, 1); pm = Vector((p0.x + 0.2, p0.y - 1.3, p0.z + 0.15))
        a = min(1, e * 2.2); p = p0.lerp(pm, ez(a, 0, 1)); b = cl((e - 0.42) / 0.58); p = p.lerp(p1, b * b * (3 - 2 * b)); p.z += 0.35 * math.sin(math.pi * b); q = q0.slerp(q1, b); o.hide_render = f < 14
        w = cl((f - 72) / 22); w = w * w * (1 if w < 1 else 1); wob = 0.05 * math.exp(-(f - 94) / 6) * math.sin((f - 94) * 0.8) if f > 94 else 0; th = 0.66 * w + wob; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Euler((0, th, 0)).to_quaternion() @ q; o.location = p + Vector((0.20 * math.sin(th), 0, 0.03 * math.sin(th)))
    return 0, 4.0, an
SH['steal'] = sh_steal


def sh_gap(v):
    """两块石头，中间一条缝：慢慢合上，顶住（0–20 开着；20–50 合上；到 75 帧）"""
    s, L, G = stage(v); a = box(1.72, 1.0, 1.0, M['stone'], 0.045, seg=4); b = box(1.72, 1.0, 1.0, M['stone'], 0.045, seg=4); m = glow('jg'); j = box(0.016, 0.93, 0.93, m, 0); cam(v, ((0.5, -8.4, 1.7), (0, 0, 0.55), 66), ((0.5, -8.4, 1.6), (0, 0, 0.60), 56)); lp = light((0, -0.9, 0.7), (0, 0, 0.6), 0, 0.2, (1.0, 0.55, 0.2), 'POINT', gloss=False)
    for o, sg in ((a, -1), (b, 1)): o.scale = (0.86 if v else 1.0,) * 3
    k = 0.86 if v else 1.0; Z = 0.50 * k + 0.02; mark('gap', (0, -0.5, Z)); mark('a', (-1.0 * k, -0.5, Z)); mark('b', (1.0 * k, -0.5, Z)); mark('at', (-1.0 * k, -0.2, 2 * Z + 0.1)); mark('foot', (0, -0.7, 0))
    # 用平顶的方石更稳：楔形旋到直立
    def an(t):
        f = t * FPS; u = ez(f, 20, 48); g = (0.46 if v else 0.62) * (1 - u) + 0.012; a.location = (-(0.86 * k) - g / 2, 0, Z); b.location = (0.86 * k + g / 2, 0, Z); hit = math.exp(-((f - 50) / 6) ** 2); e = 2.2 * cl((f - 46) / 6) + 7 * hit; setg(m, e); j.hide_render = f < 45; j.location = (0, 0, Z); j.scale = (1, k, k); lp.data.energy = 26 * hit + 6 * cl((f - 46) / 6)
    return 0, 2.5, an
SH['gap'] = sh_gap


def sh_scatter(v):
    """石堆散开：每一块都完好，各自滚走（100 帧）"""
    s, L, G = stage(v); st, S = pile(); cam(v, ((1.2, -7.8, 3.2), (0.12, 0, 0.40), 58), ((1.2, -7.8, 2.9), (0, 0, 0.55), 58)); play(S, 279); C.view_layer.update(); f = box(14, 14, 0.4, M['slab'], 0); f.location = (0, 0, -0.2); C.view_layer.update(); kk = []
    for i, o in enumerate(st): d = Vector((o.location.x, o.location.y * 0.6, 0)); d = (d if d.length > 0.1 else Vector((0.1 * (-1) ** i, -0.05, 0))).normalized(); kk.append((o, (2 + 2 * (i % 4), 9 + 2 * (i % 4)), (d.x * 0.26, d.y * 0.15, 0.06), (0, 0.45 * (1 if d.x > 0 else -1), 0.3 * (-1) ** i)))
    T = sims('scatter', st, [f], 100, fr=0.8, kick=kk); f.hide_render = True; mark('foot', (0, -1.4, 0)); mark('top', (0, 0, 1.2))
    for i, o in enumerate(st): mark('e%d' % i, T[o][-1][0])
    return 0, 100 / FPS, lambda t: play(T, t * FPS)
SH['scatter'] = sh_scatter


def sh_center(v):
    """b1：先搭木架；石头从两边往上砌（0–96）；最后一块落下（104–130）；木架落下、抽走（150–205）；拱自己站住（到 225 帧）"""
    s, L, G = stage(v); A = Arch(); K = Center(A); cam(v); C.view_layer.update(); E = [o.location.copy() for o in A.st]; od = {0: 0, 8: 0, 1: 1, 7: 1, 2: 2, 6: 2, 3: 3, 5: 3}; mark('top', A.P(4, 1.0)); mark('key', A.P(4)); mark('wood', (0, -0.45, 0.95)); mark('foot', (0, -0.7, 0)); r = A.at.copy()
    def an(t):
        f = t * FPS
        for i, o in enumerate(A.st):
            a = 104 if i == 4 else 4 + 24 * od[i]; u = cl((f - a) / (26 if i == 4 else 20)); sg = 1 if i < 4 else -1; e = 1 - (1 - u) ** 2 if i != 4 else ez(u, 0, 1); o.location = E[i] + Vector((0 if i == 4 else sg * 0.5 * (1 - e), 0, 1.15 * (1 - e))); o.hide_render = f < a
        w = ez(f, 150, 166); x = ez(f, 166, 205); K.root.location = r + Vector((0, -2.0 * x * 0 + 2.6 * x, -0.09 * w)); K.root.scale = (1, 1, 1)
        for q in K.all: q.hide_render = f > 203
        k = 5.5 * math.exp(-((f - 131) / 7) ** 2) + (1.2 * cl((f - 130) / 8) if f > 130 else 0) + 2.5 * math.exp(-((f - 168) / 10) ** 2); A.lit(k)
        for o in A.J: o.hide_render = f < 129
        A.bl.hide_render = f < 129
    return 0, 7.5, an
SH['center'] = sh_center


def sh_bend(v):
    """b3–b4：石头各躺各的，全靠木架托着；人越来越多，木架越压越弯（20–100），断了，全塌（100–170）"""
    s, L, G = stage(v); A = Arch(n=5, seed=5, gap=0.16, lit=False, base=False); K = Center(A); cam(v); C.view_layer.update(); W_ = [box(0.15, 0.15, 0.15, M['pawn'], 0.03) for _ in range(12)]; r = random.Random(4)
    # 人：一颗颗暖色的小球落在石头上
    for q in W_: q.hide_render = True
    N = 14; B = []
    for i in range(N): a = math.pi * (0.24 + 0.52 * ((i * 0.618) % 1)); B.append((ball(0.075, M['pawn']), Vector(((A.R + 0.07) * math.cos(a), r.uniform(-.28, .28), A.h0 + (A.R + 0.07) * math.sin(a)))))
    for i in range(5): mark('s%d' % i, A.P(i)); mark('o%d' % i, A.P(i, 1.35))
    mark('wood', (0, -0.42, 0.86)); mark('foot', (0, -0.7, 0)); mark('top', A.P(2, 1.0)); fl = box(12, 12, 0.4, M['slab'], 0); fl.location = (0, 0, -0.2); C.view_layer.update()
    F0 = 100; act = A.st + K.all + [b for b, _ in B]
    for b, p in B: b.location = p
    # 断的那一刻：立柱往外撇
    C.view_layer.update(); kk = [(o, (1, 5), (0.16 * (1 if o.location.x > 0 else -1), 0, -0.02), (0, 0.55 * (1 if o.location.x > 0 else -1), 0)) for o in K.leg]; T = sims('bend', act, A.pier + [fl], 74, fr=0.6, kick=kk, mass=30, solo=K.all); fl.hide_render = True; z0 = {o: T[o][0] for o in act}
    def an(t):
        f = t * FPS
        if f >= F0: play(T, (f - F0) * 1.0); [setattr(b, 'hide_render', False) for b, _ in B]; return
        g = 0.085 * ez(f, 20, 98) ** 1.4; sh = 0.012 * math.sin(f * 0.9) * cl((f - 60) / 30)
        for o in act:
            p, q = z0[o]; d = g * (1 - min(1, abs(p.x) / 1.15) ** 2) * (0.35 if p.z < 0.6 else 1.0); put(o, p + Vector((sh * p.z, 0, -d)), q)
        for i, (b, p) in enumerate(B): a = 10 + 5.6 * i; u = cl((f - a) / 12); b.hide_render = f < a; b.location = b.location + Vector((0, 0, 1.6 * (1 - u * u)))
    return 0, 174 / FPS, an
SH['bend'] = sh_bend


def sh_fall(v):
    """c1：抽掉一块，整座拱垮下来（0–14 停；14–44 抽出来；之后塌，慢放；到 150 帧）"""
    s, L, G = stage(v); A = Arch(key=3, lit=True); cam(v); C.view_layer.update(); fl = box(12, 12, 0.4, M['slab'], 0); fl.location = (0, 0, -0.2); C.view_layer.update(); k = A.st[3]
    for i in range(9): mark('s%d' % i, A.P(i))
    mark('foot', (0, -0.7, 0)); mark('top', A.P(4, 1.0)); mark('out', A.P(3) + Vector((0.45, -1.7, 0.3))); hold = {o: 10 for o in A.st if o is not k}
    T = sims('fall', A.st, A.pier + [fl], 80, fr=0.5, hold=hold, kick=[(k, (1, 12), (0.10, -1.35, 0.05), (0.15, 0, 0))]); fl.hide_render = True
    def an(t):
        f = t * FPS; x = 0 if f < 14 else (f - 14) / 30 * 10 if f < 44 else 10 + (f - 44) * 0.60; play(T, x); e = 1.5 * (1 - cl((f - 16) / 14)); A.lit(e)
        for o in A.J: o.hide_render = f > 30
    return 0, 5.0, an
SH['fall'] = sh_fall


def sh_key(v):
    """c3–c4：拱顶那块最要紧的石头（金色）。0–40 稳着；40–110 往下松，石缝一条条暗下去（到 120 帧）"""
    s, L, G = stage(v); A = Arch(key=4); cam(v, ((0.9, -8.6, 2.6), (0, 0, 1.36), 104), ((0.9, -8.6, 2.5), (0, 0, 1.46), 84)); mark('key', A.P(4)); mark('kt', A.P(4, 1.0)); mark('ku', A.P(4, 0.0)); [mark('s%d' % i, A.P(i)) for i in range(9)]; mark('foot', (0, -0.7, 0.4)); r = random.Random(3); G_ = [(ball(r.uniform(0.008, 0.022), M['stone']), r.uniform(-.25, .25), r.uniform(-.4, .1), r.uniform(48, 104)) for _ in range(16)]
    def an(t):
        f = t * FPS; u = ez(f, 42, 104); sh = 0.004 * math.sin(f * 2.3) * cl((f - 40) / 8); o = A.st[4]; r0 = A.rest[4]; o.location = (r0.x + sh, 0, r0.z - 0.155 * u); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0.05 * u + sh, 0)
        for i in range(9):
            if i != 4: q = A.rest[i]; d = 0.030 * u * (1 if i < 4 else -1) * math.exp(-abs(i - 4) / 2); A.st[i].location = (q.x + d, 0, q.z)
        for i, m in enumerate(A.jm): d = min(abs(i - 4), abs(i - 5)); setg(m, 1.8 * (1 - cl((f - 46 - 9 * d) / 14)))
        setg(A.bm, 0.8 * (1 - cl((f - 80) / 16)))
        for b, x, y, a in G_: w = (f - a) / 30; b.hide_render = not 0 < w < 0.7; b.location = (x, y, A.h0 + A.r + 0.05 - 4.9 * w * w)
    return 0, 4.0, an
SH['key'] = sh_key


def sh_spare(v):
    """c9 / g6：最要紧的那块标成金色（0–25）；旁边的地上，早早备好了一块（35–75；到 90 帧）"""
    s, L, G = stage(v); A = Arch(key=4, at=(-0.30 if v else -0.9, 0.35, 0)); A.lit(1.5); o = wedge(A.r, A.R, A.ang[4], A.ang[5], A.d, M['keyst'], 304); p1 = Vector((0.75, -2.15, 0.27)) if v else Vector((1.75, -0.65, 0.27)); cam(v, ((1.5, -9.6, 3.1), (0.10, -0.2, 0.66), 80), ((1.6, -9.6, 2.7), (0.25, 0, 0.98), 54)); lk = light(A.P(4) + Vector((0.2, -1.4, 0.8)), A.P(4), 0, 0.4, (1.0, 0.75, 0.4), gloss=False)
    mark('key', A.P(4)); mark('kt', A.P(4, 1.0)); mark('sp', p1 + Vector((0, -0.4, 0.3))); mark('spb', p1 + Vector((0, -0.6, -0.27))); mark('foot', (0, -1.6, 0))
    def an(t): f = t * FPS; u = cl((f - 35) / 34); e = 1 - (1 - u) ** 2; o.hide_render = f < 34; o.location = p1 + Vector((0.0, 0, 1.6 * (1 - e) ** 1.0)); lk.data.energy = 34 * ez(f, 0, 22) * (1 - 0.6 * ez(f, 35, 60))
    return 0, 3.0, an
SH['spare'] = sh_spare


def sh_vaults(v):
    """c8 赵州桥：二十八道窄拱并排（示意）。西边塌五道（30–85），东边塌三道（95–140），桥还站着；最后补回去（165–200）"""
    s, L, G = stage(v); n = 11; a0, a1 = math.radians(38), math.radians(142); r, R = 2.05, 2.36; dy = 0.118; zc = -1.12; mats_ = [M['stone'], M['pier']]; RG = []; w0 = -14 * dy
    for k in range(28):
        row = []
        for i in range(n): b0 = a0 + (a1 - a0) * i / n; b1 = a0 + (a1 - a0) * (i + 1) / n; o = wedge(r, R, b0 + 0.003, b1 - 0.003, dy - 0.012, mats_[0], 700 + k * 20 + i, 0.010, k=2); o.location = (o.location[0], w0 + (k + 0.5) * dy, o.location[2] + zc); row.append(o)
        RG.append(row)
    AB = []
    for sg in (1, -1): o = box(0.95, 28 * dy + 0.30, 0.50, M['pier'], 0.03); o.location = (sg * (2.05 * math.cos(a0) + 0.52), 0, 0.10); AB.append(o); q = box(1.4, 28 * dy + 0.7, 0.2, M['pier'], 0.03); q.location = (sg * (2.05 * math.cos(a0) + 0.75), 0, -0.02); AB.append(q)
    cam(v, ((3.4, -8.2, 4.4), (0.05, 0.05, 0.42), 62), ((3.4, -8.4, 3.9), (0.0, 0.1, 0.50), 54)); mark('w', (0, w0 + 2.5 * dy, r + zc + 0.3)); mark('e', (0, w0 + 26.5 * dy, r + zc + 0.4)); mark('mid', (0, 0, R + zc)); mark('foot', (0, -2.4, 0)); mark('wf', (0, w0 - 0.4, 0)); REST = {o: (o.location.copy(), QI) for row in RG for o in row}; rd = random.Random(6)
    # 塌：每块石头按自己的时刻往下掉，落地后停住（窄拱很轻，用解析式就够）
    FL = {}
    for g, (ks, t0, sd) in enumerate(((range(5), 30, -1), (range(25, 28), 95, 1))):
        for k in ks:
            for i, o in enumerate(RG[k]): d = abs(i - n // 2); kk = k if sd < 0 else 27 - k; FL[o] = (t0 + 3.0 * d + 6 * kk + rd.uniform(0, 4), sd, rd.uniform(0.10, 0.75) + 0.05 * (4 - kk), rd.uniform(-1.6, 1.6), rd.uniform(-.5, .5), rd.uniform(-.25, .25))
    def an(t):
        f = t * FPS; back = ez(f, 165, 198)
        for o, (a, sd, out_, rx, ry, dx) in FL.items():
            p, q = REST[o]; w = max(0, (f - a) / 30); zf = 0.085 + 0.05 * abs(rx); h = p.z - zf; tf = math.sqrt(2 * max(0.02, h) / 6.0); u = min(1, w / tf); e = min(1.0, w / (tf * 1.25)); z = p.z - 3.0 * min(w, tf) ** 2 if w < tf else zf + 0.06 * abs(math.sin((w - tf) * 9)) * math.exp(-(w - tf) * 7)
            P1 = Vector((p.x + dx * e, p.y + sd * out_ * e, z)); R1 = Euler((rx * e, ry * e, 0)).to_quaternion(); put(o, P1.lerp(p, back), R1.slerp(q, back))
    return 0, 7.0, an
SH['vaults'] = sh_vaults


def sh_movie3(v):
    """d5：三块石头的拱（拍片、发行、影院）。法律抽走一块（20–60），另外两块落下来，但没有坏（60–95；到 110 帧）"""
    s, L, G = stage(v); A = Arch(n=3, seed=7); cam(v); C.view_layer.update()
    for i in range(3): mark('s%d' % i, A.P(i)); mark('o%d' % i, A.P(i, 1.35))
    mark('up', A.P(2) + Vector((-0.35, 0, 0.75))); mark('foot', (0, -0.7, 0)); fl = box(12, 12, 0.4, M['slab'], 0); fl.location = (0, 0, -0.2); C.view_layer.update(); act = A.st[:2]; k = A.st[2]; T = sims('movie3', act, A.pier + [fl], 60, fr=0.7, mass=60); fl.hide_render = True; kp = k.matrix_world.to_translation().copy()
    def an(t):
        f = t * FPS; u = ez(f, 20, 60); k.location = kp + Vector((-0.50 * u, -0.25 * u, 0.70 * u)); play(T, max(0, (f - 30) * 0.75)); e = 1.6 * (1 - cl((f - 20) / 10)); A.lit(e)
        for o in A.J: o.hide_render = f > 30
    return 0, 110 / FPS, an
SH['movie3'] = sh_movie3


def sh_shift(v):
    """d6：脚下的地动了：右边那块地慢慢移开，拱跟着塌（0–15 停；15–150 帧）"""
    s, L, G = stage(v, plane=False); A = Arch(at=(0, 0, 0)); cam(v, ((1.7, -9.8, 3.4), (0.1, 0, 0.70), 68), ((1.7, -9.8, 3.1), (0.1, 0, 0.80), 52)); g1 = box(2.6, 3.0, 0.5, M['pier'], 0.05, seg=3); g1.location = (-1.32, 0, -0.25); g2 = box(2.6, 3.0, 0.5, M['pier'], 0.05, seg=3); g2.location = (1.32, 0, -0.25)
    bpy.ops.mesh.primitive_plane_add(size=70, location=(0, 12, -0.62)); C.object.data.materials.append(M['slab']); fl = box(16, 16, 0.4, M['slab'], 0); fl.location = (0, 0, -0.82); C.view_layer.update(); mark('g1', (-1.3, -1.5, -0.1)); mark('g2', (1.3, -1.5, -0.1)); mark('foot', (0, -1.6, -0.5)); mark('top', A.P(4, 1.0)); mark('mid', (0, -1.5, -0.1))
    rp = [q for q in A.pier if q.location.x > 0]; lp_ = [q for q in A.pier if q.location.x < 0]; act = A.st + rp; T = sims('shift', act + [g2], lp_ + [g1, fl], 100, fr=0.8, mass=40, kick=[(g2, (6, 100), (1.15, 0, 0), (0, 0, 0))]); fl.hide_render = True
    def an(t):
        f = t * FPS; play(T, max(0, (f - 15)) * 0.72); e = 1.5 * (1 - cl((f - 30) / 14)); A.lit(e, base=0)
        A.bl.hide_render = True
        for o in A.J: o.hide_render = f > 42
    return 0, 5.0, an
SH['shift'] = sh_shift


def _deck(A):
    """拱上铺平桥面，人能走上去"""
    z = A.h0 + A.R; o = box(4.6, A.d + 0.10, 0.13, M['pier'], 0.02); o.location = (0, A.at.y, z + 0.065); P_ = [o]
    for sg in (1, -1):
        for k, (x, h) in enumerate(((1.30, 1.34), (1.86, 1.95))): q = box(0.52, A.d - 0.02, h - 0.01, M['pier'], 0.02); q.location = (sg * x, A.at.y, z - h / 2); P_.append(q) if False else P_.append(q)
    return z + 0.13, P_


def sh_crowd(v):
    """z2 / b9：客人一个一个走上石拱，石缝越压越紧（0–150 帧）"""
    s, L, G = stage(v); A = Arch(d=0.95); z = A.h0 + A.R; dk = box(3.5, A.d + 0.12, 0.12, M['pier'], 0.02); dk.location = (0, 0, z + 0.055); P0 = z + 0.115
    for sg in (1, -1): q = box(0.46, A.d, z - 0.01, M['pier'], 0.025, seg=3); q.location = (sg * 1.66, 0, z / 2); p = box(0.40, A.d - 0.04, 0.50, M['stone'], 0.025, seg=3); p.location = (sg * 1.28, 0, z - 0.25)
    cam(v, ((1.6, -10.4, 3.4), (0, 0, 1.22), 66), ((1.6, -10.2, 2.9), (0, 0, 1.24), 52)); N = 9; MN = [man(0.60) for _ in range(N)]; X1 = [-0.95 + 1.95 * ((i * 5) % N) / (N - 1) for i in range(N)]; Y1 = [(-0.26, 0.05, 0.26)[i % 3] for i in range(N)]
    for i in range(9): mark('s%d' % i, A.P(i))
    mark('top', (0, 0, P0 + 0.6)); mark('foot', (0, -0.7, 0)); mark('ppl', (0, -0.4, P0 + 0.3))
    def an(t):
        f = t * FPS; k = 0
        for i, (r, w) in enumerate(MN):
            a = 2 + 13 * i; sg = -1 if i % 2 == 0 else 1; x0 = sg * 1.72; T = abs(X1[i] - x0) / 0.028; u = cl((f - a) / T); x = x0 + (X1[i] - x0) * u; r.location = (x, Y1[i], P0); r.rotation_euler = (0, 0, 0 if X1[i] > x0 else math.pi); w((f - a) * 0.42, 0.42 if 0 < u < 1 else 0.0)
            sc = ez(f, a - 6, a + 4); r.scale = (sc,) * 3
            for q in [c for c in r.children_recursive]: q.hide_render = sc < 0.05
            k += cl((f - a - 14) / 14)
        A.lit(0.6 + 0.42 * k)
    return 0, 5.0, an
SH['crowd'] = sh_crowd


def sh_pva(v):
    """石堆和石拱并排（90 帧；石拱的石缝慢慢呼吸一次，首尾相接）"""
    s, L, G = stage(v); ax, ay = (0.25, 1.35) if v else (1.65, 0.0); px, py = (-0.05, -2.75) if v else (-1.75, -0.1); A = Arch(at=(ax, ay, 0)); st, S = pile(at=(px, py)); play(S, 279); cam(v, ((1.0, -10.2, 5.2), (0.05, -0.55, 0.60), 76), ((0.9, -10.6, 2.9), (0, 0, 0.98), 50)); [mark('s%d' % i, A.P(i)) for i in range(9)]
    mark('arch', A.P(4, 1.0)); mark('af', (ax, ay - 0.7, 0)); mark('pile', (px, py, 1.25)); mark('pf', (px, py - 1.0, 0)); mark('foot', (0, -2, 0))
    return 0, 3.0, lambda t: A.lit(1.6 - 0.8 * math.cos(2 * math.pi * t / 3.0))
SH['pva'] = sh_pva


def sh_dawn(v):
    """z6–z7：晨光里一座石拱，一个人从拱下走过，走进光里（300 帧）"""
    s, L, G = stage(v, spp=20, dawn=1.0); A = Arch(r=1.30, R=1.86, d=1.1, h0=1.05, n=11, seed=11, gap=0.008); A.lit(0.5); b = G.data.materials[0].node_tree
    for nd in b.nodes:
        if nd.type == 'EMISSION': nd.inputs[0].default_value = (0.95, 0.46, 0.16, 1)
        if nd.type == 'MAP_RANGE': nd.inputs['From Min'].default_value = 10; nd.inputs['From Max'].default_value = 30
    L['key'].data.energy = 70; L['rim'].data.energy = 120; L['top'].data.energy = 60; L['fill'].data.energy = 60; sun = light((0.6, 9.0, 1.5), (0, 0, 0.4), 1500, 1.2, (1.0, 0.62, 0.30)); sun.visible_camera = False; disc = lathe([(0, 0), (0.95, 0)], flat('sun', (1.0, 0.80, 0.50), 0.5, 3.0), 96); disc.rotation_euler = (math.pi / 2, 0, 0); disc.location = (0.35, 26, 1.75); r, w = man(0.98, M['man'], fine=True); r.rotation_euler = (0, 0, math.pi / 2); c = cam(v, ((0.25, -11.5, 1.15), (0.05, 0, 1.55), 62), ((0.4, -11.5, 1.05), (0, 0, 1.52), 50)); mark('man', (0, 0, 1.0)); mark('top', A.P(5, 1.0)); mark('foot', (0, -1, 0)); c0 = c.location.copy()
    def an(t): f = t * FPS; y = -4.4 + 8.2 * f / 300; r.location = (0.08 + 0.05 * math.sin(y), y, 0); w(f * 0.30, 0.44); c.location = c0 + Vector((-0.10 * f / 300, 0.9 * f / 300, 0.05 * f / 300))
    return 0, 10.0, an
SH['dawn'] = sh_dawn
