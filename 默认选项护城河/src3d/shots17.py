# 本期全部三维镜头。每个 sh_xxx(竖版?) 返回 (全片起始时刻, 时长, 逐帧函数)；动作时刻一律取旁白里某个词的发声时刻。
from timeline import TL
tl = TL(WORK); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids)); _nx = dict(zip(_ids, _ids[1:])); PTS = {}
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def wt(l, w, nth=0, end=False): return tl.WT(l, w, nth=nth, end=end)
def pts(k=0, tag='path', n=40, y0=-7.4, y1=5.4):
    """槽的中心线在画面上的坐标（给二维标注用）"""
    ys = np.linspace(y1, y0, n); PTS[tag] = [uv((path(y, k), y, float(base(np.float64(path(y, k)), np.float64(y))) + 0.02)) for y in ys]
def mark(tag, p): PTS[tag] = uv(p)


def drop(t, t0, h=1.5):
    """雪橇落地：t0 触地，轻轻弹一下"""
    if t < t0: u = cl((t0 - t) / 0.42); return h * u * u
    u = (t - t0) / 0.20; return 0.05 * max(0, 1 - (2 * u - 1) ** 2) if u < 1 else 0
def arc(t, t0, t1, a, b, h=0.9):
    """被拎起来挪到另一处：(x, y, 离地)"""
    u = ez(t, t0, t1); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, h * math.sin(math.pi * min(1, max(0, u))) ** 0.8 if 0 < u < 1 else 0


class Walk:
    """一个人走一段路，身后留下脚印。way=[(x, y), …]；t0 出发，每步 0.30 秒"""
    def __init__(s, man, way, t0, step=0.40, dt=0.30, foot=True, dep=0.10):
        s.m = man; s.way = [np.array(p, float) for p in way]; s.t0 = t0; s.dt = dt; s.foot = foot; s.dep = dep; d = [0.0]
        for a, b in zip(s.way, s.way[1:]): d.append(d[-1] + float(np.hypot(*(b - a))))
        s.d = d; s.n = max(1, int(round(d[-1] / step))); s.T1 = t0 + s.n * dt; s.st = [(*s.at((i + 0.5) / s.n), i) for i in range(s.n)]

    def at(s, u):
        L = s.d[-1] * cl(u)
        for i in range(len(s.way) - 1):
            if s.d[i + 1] >= L - 1e-9: k = (L - s.d[i]) / max(1e-6, s.d[i + 1] - s.d[i]); a, b = s.way[i], s.way[i + 1]; return a + (b - a) * k, (b - a) / max(1e-6, np.hypot(*(b - a)))
        return s.way[-1], np.array((0, -1.0))

    def prints(s, t):
        if not s.foot: return []
        out = []; f = (t - s.t0) / s.dt
        for p, d, i in s.st:
            k = cl((f - i) / 0.45)
            if k > 0: sd = 0.105 * (1 if i % 2 else -1); out.append((p[0] - d[1] * sd, p[1] + d[0] * sd, math.atan2(-d[0], d[1]), k))
        return out

    def put(s, sn, t, rest=None):
        """rest：走到以后转身面对的方向（弧度）"""
        f = (t - s.t0) / s.dt; u = f / s.n; p, d = s.at(u); rz = math.atan2(d[0], -d[1]); mv = 0 < u < 1
        if u >= 1 and rest is not None: k = ez(t, s.T1, s.T1 + 0.35); rz = rz + ((rest - rz + math.pi) % (2 * math.pi) - math.pi) * k
        s.m.put(sn, p[0], p[1], rz, 0.055 * abs(math.sin(math.pi * f)) if mv else 0, 0); s.m.g.rotation_euler.y = 0.05 * math.sin(math.pi * f) if mv else 0


WIDE = lambda v: ((0.35, -13.2, 6.1), (0.0, 0.0, 1.62), 66) if v else ((-5.4, -13.4, 6.0), (0.25, 1.6, 2.35), 45)
ACT = lambda v: ((0.55, -5.6, 9.2), (0.42, 3.75, 3.15), 56) if v else ((0.6, -7.2, 8.2), (0.7, 3.55, 3.05), 40)        # 人群的机位：俯看坡顶一片
MID = lambda v: ((0.5, -7.0, 6.6), (0.15, 4.0, 3.25), 68) if v else ((-3.3, -8.2, 6.4), (0.25, 3.4, 3.1), 44)              # 坡顶摆雪橇、坐上去
def ck(a): return dict(cam=a[0], tgt=a[1], lens=a[2])
def setcam(a, b, k):
    """机位 a → b（k = 0..1）"""
    c = C.scene.camera; m = [tuple(x + (y - x) * k for x, y in zip(p, q)) for p, q in zip(a[:2], b[:2])]; c.location = m[0]; c.rotation_euler = (Vector(m[1]) - Vector(m[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = a[2] + (b[2] - a[2]) * k


OWN = (-0.62, 5.75)       # 坡顶站着的那个人（雪橇是他摆的）
def owner(sn, m, dz=0): m.put(sn, OWN[0], OWN[1], 0.35, dz)
SL0 = (path(5.35), 5.35)


def sh_p1(v):
    """空坡 → 有人摆上一架雪橇 → 你坐上去，滑下来 → 留下第一道浅印"""
    A = g0('p1') + 0.15; E_ = g0('p2') + 0.1; w = lambda s: wt('p1', s) - A; som, put, sit, go, leave = w('有人在坡顶'), w('一架雪橇'), w('你坐上去'), w('滑下来'), w('留下了')
    sn = scene(v); sl = Sled(1.25); m = Man('blue', 'red', 0.95); o = Man('dark', 'gold', 0.95); wo = Walk(o, [(2.4, 7.4), (0.9, 6.3), OWN], som - 1.0, foot=False, dt=0.24); wm = Walk(m, [(3.4, 4.9), (1.0, 5.1)], sit - 1.5, foot=False, dt=0.24); pts(); t0 = go + 0.05
    def an(t):
        setcam(WIDE(v), MID(v), ez(t, som - 1.6, put - 0.4) - ez(t, sit + 0.3, t0 + 1.7))
        y = slide_y(t, t0, 2.5, yb=-9.0); o.hide(t < som - 1.0); wo.put(sn, t, 0.35); sn.set(groove(0.075, y + 0.1, 5.5) if t > t0 else 0); sl.hide(t < put - 0.42); sl.put(sn, path(y), y, heading(y), drop(t, put)); m.hide(t < sit - 1.5 or y < -8.4)
        if y < -8.4: sl.hide(True)
        h = ez(t, sit - .05, sit + .35)
        if h <= 0: wm.put(sn, t, -math.pi / 2)
        elif t < sit + .35: a = Vector((1.0, 5.1, sn.h(1.0, 5.1))); m.ride(sl); b = m.g.location.copy(); m.g.location = a.lerp(b, h) + Vector((0, 0, 0.45 * math.sin(math.pi * h))); m.g.rotation_euler = (0, 0, -math.pi / 2 * (1 - h) + heading(5.35) * h)
        else: m.ride(sl)
    return A, E_ - A, an


def sh_p2(v):
    """又顺着它滑下去 → 一百次，印子变成深槽 → 雪橇想往更好的路上去，一出发还是滑进槽里"""
    A = g0('p2') - 0.1; E_ = g0('p3') + 0.1; w = lambda s: wt('p2', s) - A; sn = scene(v); sl = Sled(1.25); m = Man('blue', 'red', 0.95); o = Man('dark', 'gold', 0.95); pts(); pts(1, 'better'); go, hun, deep, side, off = w('又顺着它'), w('滑上一百次'), w('一道深槽'), w('哪怕旁边'), w('雪橇一出发')
    runs = [(go - 0.1, 1.9), (go + 1.9, 1.15), (go + 3.1, 0.95), (go + 4.1, 0.85)]; runs = [r for r in runs if r[0] + r[1] < side - 0.2]; D0, D1 = 0.075, 0.36
    def an(t):
        owner(sn, o); D_ = D0 + 0.05 * ez(t, go, go + 1.6) + (D1 - D0 - 0.05) * ez(t, hun - 0.2, deep + 0.9); r = next((r for r in runs if r[0] <= t < r[0] + r[1]), None); L = t >= off
        if L: y = slide_y(t, off, 2.1, yb=-9.0)
        elif r: y = slide_y(t, r[0], r[1], yb=-9.0)
        else: y = 5.35
        sn.set(groove(D_)); aim = ez(t, side + 0.1, side + 0.9); k = smooth(np.float64((5.35 - y) / 2.6)) if L else 0; x = path(y) + 0.75 * aim * (1 - k) * (1 if t < off or L else 0); hd = heading(y) + (0.42 * aim * (1 - k)); sl.put(sn, x, y, hd); m.ride(sl); gone = y < -8.4; sl.hide(gone); m.hide(gone)
    return A, E_ - A, an


def sh_p3(v):
    """静帧：坡顶的雪橇 + 深槽（标注用；片名、片尾也用它）"""
    sn = scene(v); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); pts(); mark('sled', (SL0[0], 5.35, sn.h(*SL0) + 0.3)); mark('own', (*OWN, sn.h(*OWN) + 1.6))
    def an(t): sn.set(groove(0.36)); sl.put(sn, SL0[0], 5.35, heading(5.35)); owner(sn, o)
    return 0.0, 1 / FPS, an


def sh_empty(v):
    """静帧：什么都没有的雪坡"""
    sn = scene(v); pts()
    def an(t): sn.set()
    return 0.0, 1 / FPS, an


def sh_p6(v):
    """那道槽，断了"""
    A = wt('p6', '不是爆米花') - 0.15; E_ = g0('p7') + 0.1; brk = wt('p6', '断了') - A; sn = scene(v); sl = Sled(1.25); m = Man('blue', 'red', 0.95); o = Man('dark', 'gold', 0.95); st = brk - 1.0
    def an(t):
        g = ez(t, brk - .35, brk + .15); owner(sn, o); sn.set(groove(0.36, gap=(-0.6, 1.5, g) if v else (0.9, 1.25, g))); u = cl((t - st) / 1.35); y = 5.35 + ((1.35 if v else 2.75) - 5.35) * (1 - (1 - u) ** 1.6) * smooth(np.float64(u * 2.2)); sl.put(sn, path(y), y, heading(y)); m.ride(sl)
    return A, E_ - A, an


def top_cam(v): return dict(cam=(0.9, -1.6, 5.3), tgt=(-0.05, 5.5, 3.98), lens=40) if v else dict(cam=(-1.9, -1.2, 5.1), tgt=(0.35, 5.6, 4.10), lens=42)


def sh_a1(v):
    """坡顶近景：雪橇旁边，走来摆它的那个人"""
    A = g0('a1') - 0.1; E_ = g0('a2') + 0.1; who = wt('a1', '也就是说') - A; sn = scene(v, **top_cam(v)); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); wo = Walk(o, [(-3.2, 7.2), (-1.5, 6.3), OWN], who - 0.9, foot=True, dt=0.26); mark('sled', (SL0[0], 5.35, sn.h(*SL0) + 0.3)); mark('own', (*OWN, sn.h(*OWN) + 1.6))
    def an(t): sn.set(groove(0.30), prints(wo.prints(t))); sl.put(sn, SL0[0], 5.35, heading(5.35)); o.hide(t < who - 0.9); wo.put(sn, t, 0.35)
    return A, E_ - A, an


SL1 = (path(5.0) + 2.05, 4.75)      # 雪橇挪过去的位置
def crowd(n, coats=('blue', 'teal', 'grey', 'blue', 'cream', 'teal'), hats=('red',), sc=0.80): return [Man(coats[i % len(coats)], hats[i % len(hats)], sc * (1 + 0.05 * ((i * 7) % 3 - 1))) for i in range(n)]
LQ = [(path(y) - 0.85 - 0.72 * c, y - 0.10 * c) for y in (4.6, 3.65, 2.7, 1.75) for c in (0, 1, 2)]; LQ = [LQ[i] for i in (0, 3, 1, 4, 6, 7, 2, 9, 5, 10)]        # 老槽左边等着的人
RQ = [(SL1[0] + 0.95 * c - 0.35, SL1[1] - 1.05 - 0.92 * r + 0.12 * c) for r in (0, 1, 2, 3) for c in (0, 1)] + [(SL1[0] + 1.35, SL1[1] + 0.1), (SL1[0] + 1.2, SL1[1] + 1.0)]


def sh_a6(v):
    """槽还在；雪橇一挪走，人就跟着雪橇走了"""
    A = g0('a6') - 0.1; E_ = g0('a7') + 0.1; mv = wt('a6', '雪橇一挪走') - A; fo = wt('a6', '人就跟着') - A; sn = scene(v, **ck(ACT(v))); sl = Sled(1.25); ps = crowd(7); W_ = [Walk(p, [LQ[i], (0.2 + 0.1 * i, LQ[i][1] - 0.5), RQ[i]], fo - 0.25 + 0.10 * i, dt=0.15, step=0.42, dep=0.07) for i, p in enumerate(ps)]
    def an(t):
        x, y, h = arc(t, mv - 0.1, mv + 0.9, SL0, SL1); steps = [q for w_ in W_ for q in w_.prints(t)]; sn.set(groove(0.27), prints(steps, 0.07)); sl.put(sn, x, y, heading(5.35) * (1 - ez(t, mv, mv + .9)), h)
        for w_ in W_:
            if t < w_.t0: w_.m.put(sn, *w_.way[0], 0.55)
            else: w_.put(sn, t, -0.9)
    return A, E_ - A, an


def sh_b1(v):
    """第二问：把雪橇挪开（整个拎走），人站在原地"""
    A = g0('b1') - 0.1; E_ = wt('b1', '入口能证明') - 0.12; mv = wt('b1', '把雪橇挪开') - A; sn = scene(v, **ck(ACT(v))); sl = Sled(1.25); ps = crowd(6)
    def an(t):
        x, y, h = arc(t, mv - .05, mv + 1.0, SL0, SL1, 1.1); sn.set(groove(0.32)); sl.put(sn, x, y, heading(5.35) * (1 - ez(t, mv, mv + 1)), h); k = ez(t, mv + .5, mv + 1.2)
        for i, p in enumerate(ps): p.put(sn, *LQ[i], 0.55 + 0.85 * k, 0.05 * abs(math.sin(5 * (t - mv))) * (0 < t - mv - .4 - .1 * i < .6))
    return A, E_ - A, an


def sh_b2(v):
    """雪橇在右边，大多数人自己踩着雪走回老地方"""
    A = wt('b2', '可大多数') - 0.12; E_ = g0('b3') + 0.1; go = wt('b2', '还是回到') - A; sn = scene(v, **ck(ACT(v))); sl = Sled(1.25); ps = crowd(10, hats=('gold', 'gold', 'red', 'gold', 'gold', 'red', 'gold', 'gold', 'red', 'gold')); W_ = []
    for i, p in enumerate(ps):
        if p and i in (2, 5, 8): W_.append(None)
        else: W_.append(Walk(p, [RQ[i], ((RQ[i][0] + LQ[i][0]) / 2, RQ[i][1] - 0.5), LQ[i]], go - 0.75 + 0.09 * i, dt=0.19, step=0.42))
    def an(t):
        sn.set(groove(0.30), prints([q for w_ in W_ if w_ for q in w_.prints(t)], 0.075)); sl.put(sn, *SL1, 0)
        for i, (p, w_) in enumerate(zip(ps, W_)):
            if w_ is None or t < w_.t0: p.put(sn, *RQ[i], -0.9)
            else: w_.put(sn, t, 0.7)
    return A, E_ - A, an


def sh_b5(v):
    """两种人：一种留在雪橇那边；一种转身，踩着雪走过来"""
    A = wt('b5', '可它留得住') - 0.12; E_ = g0('b6') + 0.1; go = wt('b5', '留不住的') - A; sn = scene(v, **ck(ACT(v))); sl = Sled(1.25); easy = crowd(5, ('grey', 'blue', 'teal'), ('red',)); fans = crowd(3, ('blue', 'dark', 'cream'), ('gold',), 0.95); FX = [(1.35, 3.0), (1.75, 2.2), (1.25, 4.0)]; TO = [(-1.25, 1.3), (0.05, 0.2), (-0.55, 2.6)] if v else [(-1.75, 2.0), (-0.45, 1.35), (-0.95, 3.1)]
    EA = [(2.55, 3.75), (3.35, 4.0), (2.9, 2.9), (3.7, 3.1), (3.4, 5.0)]; W_ = [Walk(p, [FX[i], ((FX[i][0] + TO[i][0]) / 2 + 0.25, (FX[i][1] + TO[i][1]) / 2), TO[i]], go - 0.2 + 0.22 * i, dt=0.27, step=0.44) for i, p in enumerate(fans)]; mark('easy', (3.0, 3.6, 4.6)); mark('fan', (-0.5, 1.4, 2.9))
    def an(t):
        sn.set(groove(0.24), prints([q for w_ in W_ for q in w_.prints(t)], 0.10)); sl.put(sn, *SL1, 0)
        for p, q in zip(easy, EA): p.put(sn, *q, -0.8)
        for p, q, w_ in zip(fans, FX, W_):
            if t < w_.t0: p.put(sn, *q, -0.8 * (1 - ez(t, w_.t0 - .4, w_.t0)))
            else: w_.put(sn, t, 0.0)
    return A, E_ - A, an


def sh_c1(v):
    """一场大雪，把印子一点点填平"""
    A = g0('c1') - 0.1; E_ = wt('c1', '这场雪') - 0.1; a, b = wt('c1', '下一场大雪') - A, wt('c1', '都盖住') - A; sn = scene(v); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); pts()
    def an(t):
        k = ez(t, a - 0.3, b + 0.5); owner(sn, o); sn.set(groove(0.36 * (1 - k) ** 1.2 if k < 1 else 0)); sl.put(sn, SL0[0], 5.35, heading(5.35), -0.33 * k); o.put(sn, *OWN, 0.35, -0.20 * k)
    return A, E_ - A, an


def sh_c6(v):
    """新的坡：先把雪橇摆好，人坐上去一试"""
    A = wt('c6', '大雪还没有来') - 0.15; E_ = wt('c6', '只有雪橇') - 0.1; put, sit = wt('c6', '把雪橇摆好') - A, wt('c6', '人坐上去') - A; sn = scene(v); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); m = Man('blue', 'red', 0.95); go = sit + 0.75
    def an(t):
        setcam(MID(v), WIDE(v), ez(t, sit + 0.35, go + 1.6))
        y = slide_y(t, go, 2.2, yb=-9.0); owner(sn, o); sn.set(groove(0.08, y + .1, 5.5) if t > go else 0); sl.put(sn, path(y), y, heading(y), drop(t, put + .2)); sl.hide(t < put - .22 or y < -8.4); m.hide(t < sit - 0.1 or y < -8.4); h = ez(t, sit - .1, sit + .45); m.ride(sl)
        if h < 1: b = m.g.location.copy(); a = Vector((1.3, 5.0, sn.h(1.3, 5.0))); m.g.location = a.lerp(b, h) + Vector((0, 0, 0.55 * math.sin(math.pi * h))); m.g.rotation_euler = (0, 0, -math.pi / 2 * (1 - h) + heading(5.35) * h)
    return A, E_ - A, an


def sh_c6b(v):
    """两样都有：新的印子又从它那里开始（越来越深）"""
    A = wt('c6', '两样都有') - 0.12; E_ = g0('c7') + 0.1; go = wt('c6', '新的印子') - A; sn = scene(v); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); m = Man('teal', 'red', 0.95)
    def an(t):
        y = slide_y(t, go - 0.35, 2.2, yb=-9.0); owner(sn, o); sn.set(groove(0.08 + 0.16 * ez(t, go, go + 2.4))); sl.put(sn, path(y), y, heading(y)); m.ride(sl); sl.hide(y < -8.4); m.hide(y < -8.4)
    return A, E_ - A, an


def sh_f1(v):
    """静帧：三道印子"""
    sn = scene(v); [mark('k%d' % i, (path(1.2, k), 1.2, float(base(np.float64(path(1.2, k)), np.float64(1.2))))) for i, k in enumerate((-1, 0, 1))]
    def an(t): sn.set(groove(0.30, k=-1), groove(0.34), groove(0.30, k=1))
    return 0.0, 1 / FPS, an


def sh_f5(v):
    """坡顶摆雪橇的人，换成了另一个"""
    A = g0('f5') - 0.1; E_ = wt('f5', '以前，') - 0.1; ch = wt('f5', '换成了') - A; sn = scene(v, **top_cam(v)); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); n = Man('teal', 'cream', 0.95); w1 = Walk(o, [OWN, (-1.7, 6.4), (-4.6, 7.6)], ch - 1.35, dt=0.22); w2 = Walk(n, [(4.2, 7.2), (2.0, 6.5), (0.7, 6.25), OWN], ch - 1.75, dt=0.175); mark('own', (*OWN, sn.h(*OWN) + 1.6))
    def an(t): sn.set(groove(0.30), prints(w1.prints(t) + w2.prints(t))); sl.put(sn, SL0[0], 5.35, heading(5.35)); n.hide(t < w2.t0); w2.put(sn, t, 0.35); (w1.put(sn, t) if t > w1.t0 else o.put(sn, *OWN, 0.35)); o.hide(t > w1.T1)
    return A, E_ - A, an


def sh_f7(v):
    """雪正在下，槽一点点变浅，还没有盖平"""
    A = g0('f7') - 0.1; E_ = g0('v1') + 0.1; L_ = E_ - A; sn = scene(v); sl = Sled(1.25); o = Man('teal', 'cream', 0.95)
    def an(t): t = round(t * 5) / 5; k = cl(t / L_); owner(sn, o); sn.set(groove(0.36 - 0.25 * k)); sl.put(sn, SL0[0], 5.35, heading(5.35), -0.12 * k)      # 变化很慢：每 0.2 秒算一次，中间由合成时叠化
    return A, L_, an


def sh_z4(v):
    """全片最后一个镜头：雪橇挪走 → 印子盖住 → 有人一步一步，朝你走过来"""
    A = wt('z4', '雪橇挪走了') - 0.35; E_ = tl.SE('z5') + 0.9; mv, cov, go = wt('z4', '雪橇挪走了') - A, wt('z4', '印子盖住') - A, wt('z4', '还有人') - A; sn = scene(v); sl = Sled(1.25); o = Man('dark', 'gold', 0.95); m = Man('blue', 'gold', 1.05)
    way = [(1.5, 6.6), (0.7, 4.2), (-0.35, 2.2), (-0.25, -0.2), (0.1, -2.5)] if v else [(1.6, 6.8), (1.3, 4.8), (1.0, 3.0), (0.75, 1.3)]; T_ = wt('z5', '想要，') + 0.2 - A; w0 = Walk(m, way, 0, step=0.43); dt = (T_ - go + 0.3) / w0.n; w_ = Walk(m, way, go - 0.3, step=0.43, dt=dt)
    def an(t):
        k = ez(t, cov - .5, cov + .75); sn.set(groove(0.34 * (1 - k)) if k < 1 else 0, prints(w_.prints(t), 0.11)); u = ez(t, mv - .1, mv + .95); sl.put(sn, SL0[0] - 5.5 * u, 5.35 + 1.2 * u, heading(5.35), 2.2 * math.sin(math.pi / 2 * u) if u else 0); sl.hide(u >= 1); o.put(sn, OWN[0] - 5.0 * u, OWN[1] + 1.3 * u, 0.35 - 1.9 * min(1, u * 3), 0.05 * abs(math.sin(9 * u)) if 0 < u < 1 else 0); o.hide(u >= 1); m.hide(t < w_.t0); w_.put(sn, t, 0.0)
    return A, E_ - A, an


SH = {k[3:]: f for k, f in list(globals().items()) if k.startswith('sh_')}
