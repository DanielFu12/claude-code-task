"""三维镜头“流水线和那根绳子”：玩具车身在传送带上走；头顶一根黄绳，一拉就亮灯，组长跑来。动作时刻绑旁白里的词。
PYTHONPATH=<bpy> python3 src3d/line3d.py <镜头> <v|h> [起帧 止帧] → work/r3/<镜头>_<v|h>/%05d.jpg；STEP=15 只渲预览帧（写到 work/r3p）"""
from base3d import *
sys.path.insert(0, os.path.join(HERE, '..', 'src')); from timeline import TL
tl = TL(WORK); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids))
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def wt(l, w, nth=0, end=False): return tl.WT(l, w, nth=nth, end=end)


M = {}
def mats():
    M.clear(); M['floor'] = flat('floor', (0.030, 0.038, 0.055), 0.36, spec=0.4); M['wall'] = flat('wall', (0.030, 0.040, 0.062), 0.8); M['belt'] = flat('belt', (0.035, 0.037, 0.042), 0.55); M['rail'] = flat('rail', (0.30, 0.32, 0.36), 0.35, metallic=0.9); M['slat'] = flat('slat', (0.10, 0.105, 0.118), 0.5)
    M['steel'] = flat('steel', (0.10, 0.13, 0.18), 0.45); M['car'] = flat('car', (0.60, 0.62, 0.65), 0.28, spec=0.6); M['car2'] = flat('car2', (0.12, 0.28, 0.50), 0.28, spec=0.6); M['glass'] = flat('glass', (0.02, 0.03, 0.045), 0.12, spec=0.8); M['tyre'] = flat('tyre', (0.014, 0.014, 0.016), 0.7); M['hub'] = flat('hub', (0.62, 0.64, 0.68), 0.3, metallic=0.9)
    M['hole'] = flat('hole', (0.95, 0.10, 0.06), 0.5, 0.9); M['skin'] = wood('skin', (0.80, 0.60, 0.40), (0.68, 0.47, 0.29), 0.42, (1.2, 1.2, 3)); M['work'] = flat('work', (0.10, 0.20, 0.36), 0.6); M['lead'] = flat('lead', (0.86, 0.50, 0.10), 0.55); M['help'] = flat('help', (0.06, 0.36, 0.28), 0.55); M['bad'] = flat('bad', (0.55, 0.07, 0.05), 0.55)
    M['rope'] = flat('rope', (0.98, 0.70, 0.06), 0.55, 0.35); M['knob'] = flat('knob', (0.90, 0.12, 0.07), 0.4, 0.3); M['board'] = flat('board', (0.02, 0.022, 0.028), 0.5)
    for k, c in (('lg', (0.10, 0.85, 0.35)), ('ly', (1.0, 0.62, 0.05)), ('lr', (1.0, 0.09, 0.05))): M[k] = flat(k, c, 0.4, 0.0)


def glow(k, v): M[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v; M[k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c * (0.12 + 0.88 * min(1, v)) for c in BASE[k]], 1)
BASE = dict(lg=(0.10, 0.85, 0.35), ly=(1.0, 0.62, 0.05), lr=(1.0, 0.09, 0.05))


def car(x, miss=False, mat='car'):
    """玩具车身：底盘 + 车厢 + 玻璃 + 轮子；miss：靠镜头这一侧少装一只前轮，露出红色轮毂座"""
    g = D.objects.new('car', None); C.collection.objects.link(g); b = box(2.35, 1.02, 0.44, M[mat], 0.12, seg=4); b.location = (0, 0, 0.42); par(b, g)
    c = box(1.28, 0.90, 0.46, M[mat], 0.15, seg=4); c.location = (-0.12, 0, 0.80); par(c, g); w = box(1.10, 0.915, 0.26, M['glass'], 0.05); w.location = (-0.12, 0, 0.84); par(w, g); p = box(0.09, 0.93, 0.30, M[mat], 0.01); p.location = (-0.14, 0, 0.84); par(p, g)
    for d in (-1, 1): l = box(0.05, 0.20, 0.10, M['hub'], 0.02); l.location = (1.165, 0.34 * d, 0.46); par(l, g)
    for wx in (-0.72, 0.74):
        for d in (-1, 1):
            if miss and wx > 0 and d < 0:
                h = lathe([(0, 0), (0.17, 0), (0.17, 0.03), (0, 0.03)], M['hole'], 24); h.rotation_euler = (math.pi / 2, 0, 0); h.location = (wx, -0.515, 0.27); par(h, g); continue
            t = lathe([(0, -0.09), (0.20, -0.09), (0.255, -0.05), (0.255, 0.05), (0.20, 0.09), (0, 0.09)], M['tyre'], 28); t.rotation_euler = (math.pi / 2, 0, 0); t.location = (wx, 0.47 * d, 0.27); par(t, g); h = lathe([(0, -0.10), (0.13, -0.10), (0.13, 0.10), (0, 0.10)], M['hub'], 20); h.rotation_euler = (math.pi / 2, 0, 0); h.location = (wx, 0.475 * d, 0.27); par(h, g)
    g.location = (x, 0.35, 0.36); return g


class Man:
    def __init__(s, x, y, mat):
        s.g = D.objects.new('m', None); C.collection.objects.link(s.g); b = lathe([(0, 0), (0.17, 0), (0.18, 0.03), (0.155, 0.40), (0.205, 0.86), (0.165, 1.12), (0.08, 1.22), (0, 1.23)], M[mat]); par(b, s.g); h = ball(0.175, M['skin']); h.location = (0, 0, 1.38); par(h, s.g); cap = lathe([(0.18, 0), (0.178, 0.04), (0.13, 0.115), (0, 0.14)], M[mat]); cap.location = (0, 0, 1.42); par(cap, s.g)
        s.arm = []
        for d in (-1, 1): a = lathe([(0, 0), (0.05, 0.01), (0.048, 0.98), (0, 1)], M[mat], 16); hd = ball(0.062, M['skin']); par(a, s.g); par(hd, s.g); s.arm.append((d, a, hd))
        s.parts = [o for o in s.g.children]; s.at(x, y)

    def at(s, x, y, rz=0.0, hop=0.0, hide=False):
        s.g.location = (x, y, hop); s.g.rotation_euler = (0, 0, rz)
        for o in s.parts: o.hide_render = hide

    def hand(s, i, p):
        """i=0 左手 / 1 右手；p 是相对身体的手的位置"""
        d, a, h = s.arm[i]; S0 = Vector((0.17 * d, 0, 1.06)); v = Vector(p) - S0; a.location = S0; a.rotation_mode = 'QUATERNION'; a.rotation_quaternion = v.to_track_quat('Z', 'Y'); a.scale = (1, 1, v.length); h.location = p


REST = ((-0.25, -0.05, 0.62), (0.25, -0.05, 0.62))
ROPEZ = 2.12; ROPEY = -1.02
class Rope:
    N = 60
    def __init__(s, x0=-7.2, x1=7.2):
        s.x0, s.x1 = x0, x1; s.c = tube([(x0 + (x1 - x0) * i / s.N, ROPEY, ROPEZ) for i in range(s.N + 1)], 0.030, M['rope']); s.k = lathe([(0, 0), (0.055, 0.0), (0.075, 0.05), (0.055, 0.20), (0, 0.21)], M['knob'], 20); s.set()

    def set(s, px=0.0, dip=0.0, sway=0.0, cut=None):
        """px 处被拉下 dip；cut：剪断后左半段绕左端点荡下去的角度（弧度）"""
        for i, p in enumerate(s.c.data.splines[0].points):
            x = s.x0 + (s.x1 - s.x0) * i / s.N; u = (x - s.x0) % 3.6 / 3.6; z = ROPEZ + 0.10 - 0.30 * 4 * u * (1 - u) * 0.5; w = abs(x - px); z -= dip * math.exp(-w / 0.55); y = ROPEY + sway * 4 * u * (1 - u); p.co = (x, y, z, 1)
        u = (px - s.x0) % 3.6 / 3.6; s.k.location = (px, ROPEY + sway * 4 * u * (1 - u), ROPEZ + 0.10 - 0.6 * u * (1 - u) - dip - 0.20); s.hz = s.k.location.z


def line_scene(vert, cars, tgt=None, cam=None, lens=None, people=True):
    s = clear(*((760, 1352) if vert else (1344, 756)), int(os.environ.get('SPP', '8')), 3); mats()
    f = box(60, 40, 0.1, M['floor'], 0); f.location = (0, 6, -0.05); w = box(60, 0.2, 14, M['wall'], 0); w.location = (0, 6.4, 7)
    b = box(40, 1.5, 0.30, M['belt'], 0.02); b.location = (0, 0.35, 0.17)
    for d in (-1, 1): r = box(40, 0.10, 0.36, M['rail'], 0.02); r.location = (0, 0.35 + 0.80 * d, 0.18); 
    S_ = []
    for i in range(60): q = box(0.05, 1.46, 0.012, M['slat'], 0); q.location = (-15 + i * 0.5, 0.35, 0.327); S_.append(q)
    for x in (-7.2, -3.6, 0.0, 3.6, 7.2):      # 立柱在线后面，横臂伸到前面挂绳子
        p = box(0.12, 0.12, 3.3, M['steel'], 0.01); p.location = (x, 1.75, 1.65); a = box(0.09, 2.9, 0.09, M['steel'], 0.01); a.location = (x, 0.35, 2.62); h = box(0.03, 0.03, 0.44, M['steel'], 0); h.location = (x, ROPEY, 2.42)
    be = box(40, 0.14, 0.16, M['steel'], 0.01); be.location = (0, 1.75, 3.25)
    for x in (-9, -3, 3, 9): p = box(0.35, 0.35, 12, M['wall'], 0.02); p.location = (x, 5.2, 6)
    bx = 0.95 if vert else 2.7; bd = box(1.62, 0.16, 0.62, M['board'], 0.04); bd.location = (bx, 1.55, 3.30); L_ = {}
    for k, dx in (('lg', -0.5), ('ly', 0), ('lr', 0.5)): o = lathe([(0, 0), (0.19, 0), (0.19, 0.05), (0, 0.07)], M[k], 28); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (bx + dx, 1.46, 3.30); 
    l = D.lights.new('pl', 'POINT'); l.energy = 0; l.shadow_soft_size = 0.4; o = D.objects.new('pl', l); C.collection.objects.link(o); o.location = (bx, 0.9, 3.2)
    light((-5, -4, 9), (0, 0.3, 0.5), 900, 3, (1.0, 0.90, 0.76)); light((6, 5.5, 7), (0, 0.5, 0.5), 620, 3, (0.42, 0.62, 1.0), gloss=False); light((3, -9, 4), (0, 0, 1), 170, 5, (0.70, 0.80, 1.0), gloss=False)
    for x in (-6, 0, 6): light((x, 1.5, 6.2), (x, 0.6, 0), 130, 1.4, (1.0, 0.94, 0.84), 'SPOT', 70, 0.8)
    if vert: camera(cam or (1.4, -11.0, 4.6), tgt or (0, 0, 1.25), lens or 78, (0, 0.03))
    else: camera(cam or (1.6, -11.8, 3.9), tgt or (0, 0, 1.45), lens or 48)
    return S_, o


def lamps(pl, g, y, r):
    glow('lg', g); glow('ly', y); glow('lr', r); m = max(g, y, r); pl.data.color = (0.3, 1.0, 0.5) if g >= m else (1.0, 0.66, 0.15) if y >= m else (1.0, 0.16, 0.10); pl.data.energy = 90 * m


def belt(S_, off):
    for i, q in enumerate(S_): q.location.x = -15 + (i * 0.5 + off) % 30


def run_in(m, t, t0, t1, x0, x1, y, rz):
    """小跑进场"""
    u = cl((t - t0) / (t1 - t0)); e = 1 - (1 - u) ** 1.7; x = x0 + (x1 - x0) * e; mv = 1 if u < 1 else 0; m.at(x, y, rz, 0.09 * abs(math.sin((t - t0) * 11)) * mv * min(1, 3 * (1 - u)), t < t0); s_ = math.sin((t - t0) * 11) * mv * min(1, 3 * (1 - u)); return u, s_


V0 = 0.95      # 流水线速度
def sh_a2(v):
    """老规矩：线不能停。少一只轮子的车，照样从工人面前走远"""
    A = wt('a2', '流水线，') - 0.1; B = wt('a2', '工会的') - 0.1; S_, pl = line_scene(v, 0); cs = [(car(0, i == 3, 'car' if i != 3 else 'car2'), (i - 3) * 3.4) for i in range(6)]; W_ = Man(-0.2 if v else 0.2, -1.05, 'work'); wx = -0.2 if v else 0.2; see = wt('a2', '装错了') - A; let = wt('a2', '只能让它') - A
    for z in D.objects:
        if z.name.startswith('kn'): z.hide_render = True
    def an(t):
        off = V0 * 0.95 * (t - see) - 0.75 + wx; belt(S_, off + 12)
        for c, x in cs: c.location.x = x + off
        k = ez(t, see - .25, see + .15) * (1 - ez(t, let + .5, let + 1.2)); W_.at(wx, -1.05, -0.5 * k + math.pi * 0); W_.hand(1, tuple(np.array(REST[1]) * (1 - k) + np.array((0.42, 0.42, 1.12)) * k)); W_.hand(0, REST[0]); lamps(pl, 0.0, 0.0, 0.0)
    return A, B - A, an


def sh_a3(v):
    A = g0('a3'); E_ = g0('a4'); S_, pl = line_scene(v, 0); R_ = Rope(); wx = -0.95 if v else -1.6; w = lambda s, **k: wt('a3', s, **k) - A
    hang, see, pull, mus, run, helpr, stop, fix = w('挂了一根'), w('谁发现'), w('绳子一拉'), w('会响起'), w('组长马上'), w('是来帮忙'), w('整条线'), w('修好再走'); n0 = stop + 0.15; n1 = fix + 0.75
    cs = [(car(0, i == 2, 'car' if i != 2 else 'car2'), (i - 2) * 3.4) for i in range(5)]; good = car(0, False, 'car2'); W_ = Man(wx, -1.05, 'work'); L_ = Man(6, -1.2, 'lead'); wh = lathe([(0, -0.09), (0.20, -0.09), (0.255, -0.05), (0.255, 0.05), (0.20, 0.09), (0, 0.09)], M['tyre'], 28); wh.rotation_euler = (math.pi / 2, 0, 0)
    xs = (0.10 if v else -0.55); lx = xs + 1.35
    tr = lambda t: min(t, n0) + (0.5 * (1 - (1 - cl((t - n0) / 0.8)) ** 2) * 0.8 if t > n0 else 0) + (max(0, t - n1) if t > n1 else 0)      # 走过的时间
    Tn = tr(n1); 
    def an(t):
        sp = 0.42; off = xs - sp * (Tn - tr(t)); belt(S_, off + 6); fixed = t > fix + 0.25
        for i, (c, x) in enumerate(cs):
            c.location.x = x + off
            if i == 2:
                for o in c.children: o.hide_render = fixed
        good.location.x = off
        for o in good.children: o.hide_render = not fixed
        dr = ez(t, hang - .15, hang + .55); d = 0.34 * (ez(t, pull - .35, pull) - ez(t, pull + .55, pull + .95)); sw = 0.12 * math.sin(3.2 * (t - hang)) * math.exp(-1.1 * max(0, t - hang)) if t > hang else 0
        R_.set(wx + 0.32, d, sw); R_.c.location.z = R_.k.location.z * 0 + 1.9 * (1 - dr); R_.k.location.z += 1.9 * (1 - dr); hid = t < hang - .15; R_.c.hide_render = R_.k.hide_render = hid
        see_k = ez(t, see - .1, see + .3); up = ez(t, pull - .75, pull - .3) * (1 - ez(t, pull + .55, pull + 1.0)); h = np.array((0.32, 0.03, R_.hz + 0.02)); W_.at(wx, -1.05, -0.25 * see_k * (1 - up)); W_.hand(1, tuple(np.array(REST[1]) * (1 - up) + h * up)); W_.hand(0, REST[0])
        u, s_ = run_in(L_, t, run - .25, run + 1.35, 5.2 if v else 7.5, lx, -1.12, 0.35); k = ez(t, helpr - .1, helpr + .4) * (1 - ez(t, fix + .5, fix + 1.0)); a = np.array(REST[0]); p = np.array((-0.44, 0.24, 0.66)); L_.hand(0, tuple(a * (1 - k) + p * k + np.array((0, -0.2 * s_, 0.12 * abs(s_))) * (1 - k))); L_.hand(1, tuple(np.array(REST[1]) + np.array((0, 0.2 * s_, 0.12 * abs(s_)))))
        wh.hide_render = not (helpr < t < fix + 0.25); kk = ez(t, fix - .5, fix + .2); wh.location = tuple(np.array((lx - 0.44, -0.78, 0.70)) * (1 - kk) + np.array((off + 0.74, -0.14, 0.63)) * kk)
        y = (t > pull) * (0.65 + 0.35 * math.cos((t - pull) * 6.0)) * (t < n0); r = float(n0 <= t < n1); lamps(pl, 1.0 if t < pull or t >= n1 else 0.0, y if t < n0 else 0, r)
    return A, E_ - A + 0.05, an


def sh_a5(v):
    """同一根绳子，被剪断：两截荡下去"""
    A = wt('a5', '有的厂', nth=1) - 0.1; E_ = wt('a5', '还有一家') - 0.1; cutt = wt('a5', '剪了') - A; S_, pl = line_scene(v, 0, cam=(1.0, -9.2, 3.0) if v else (1.4, -8.8, 2.9), tgt=(0, 0, 1.75) if v else (0, 0, 1.85)); cs = [(car(0, False), (i - 2) * 3.4 + 0.3) for i in range(5)]; H = 1.62
    # 中间一跨绳子（立柱 -1.8 与 1.8 之间）分成左右两截；其余两边照旧
    X = 0.35; Lx, Rx = -2.6, 3.0; nL = tube([(0, 0, 0)] * 25, 0.030, M['rope']); nR = tube([(0, 0, 0)] * 25, 0.030, M['rope']); kn = lathe([(0, 0), (0.055, 0), (0.075, 0.05), (0.055, 0.20), (0, 0.21)], M['knob'], 20)
    for x in (Lx, Rx): h = box(0.05, 0.05, 1.3, M['steel'], 0); h.location = (x, ROPEY, 2.95); 
    for a, b in ((-9, Lx), (Rx, 9)): tube([(a + (b - a) * i / 20, ROPEY, 2.32 - 0.12 * 4 * (i / 20) * (1 - i / 20)) for i in range(21)], 0.030, M['rope'])
    def half(o, ax, sgn, L, t):
        u = max(0, t - cutt); th = 0.13 if u == 0 else math.pi / 2 - (math.pi / 2 - 0.13) * math.exp(-1.0 * u) * math.cos(4.2 * u) * 1.0
        for i, p in enumerate(o.data.splines[0].points): f = i / 24; bend = 0.16 * math.sin(math.pi * f) * (1 - min(1, u * 1.5)) if u else 0.10 * math.sin(math.pi * f); lag = th - (0.35 * f * math.sin(4.2 * u + 0.6) * math.exp(-0.9 * u) if u else 0); r = L * f; p.co = (ax + sgn * r * math.cos(lag), ROPEY, 2.32 - r * math.sin(lag) - bend * 0.4, 1)
        return o.data.splines[0].points[-1].co
    def an(t):
        belt(S_, V0 * t); [setattr(c.location, 'x', x + V0 * t * 0.8 - 1) for c, x in cs]; half(nL, Lx, 1, X - Lx, t); e = half(nR, Rx, -1, Rx - X, t); kn.location = (e[0], ROPEY, e[2] - 0.20); lamps(pl, 0, 0, 0)
    return A, E_ - A, an


def sh_a5a(v):
    """同一根绳子：一拉，来的人是来吼的"""
    A = wt('a5', '可有的厂') - 0.1; E_ = wt('a5', '有的厂', nth=1) - 0.1; pull = wt('a5', '一拉') + .1 - A; yl = wt('a5', '挨骂') - A; S_, pl = line_scene(v, 0); R_ = Rope(); wx = -0.95 if v else -1.6; W_ = Man(wx, -1.05, 'work'); L_ = Man(6, -1.2, 'bad'); cs = [(car(0, i == 2, 'car' if i != 2 else 'car2'), (i - 2) * 3.4) for i in range(5)]
    def an(t):
        off = (0.1 if v else -0.55) + 0.42 * (t - pull); belt(S_, off + 12); [setattr(c.location, 'x', x + off) for c, x in cs]; d = 0.34 * (ez(t, pull - .3, pull) - ez(t, pull + .3, pull + .6)); R_.set(wx + 0.32, d, 0.04 * math.sin(3 * t)); up = ez(t, pull - .8, pull - .35) * (1 - ez(t, pull + .3, pull + .6)); k = ez(t, yl, yl + .3)
        W_.at(wx - 0.10 * k, -1.05, -0.5 * k); W_.hand(1, tuple(np.array(REST[1]) * (1 - up) + np.array((0.32, 0.03, R_.hz + 0.02)) * up)); W_.hand(0, REST[0]); u, s_ = run_in(L_, t, pull - .1, pull + 1.0, 4.2 if v else 6.0, wx + 1.05, -1.15, 1.0); q = ez(t, yl - .2, yl); sh = 0.10 * math.sin(t * 17) * q
        L_.hand(0, tuple(np.array(REST[0]) * (1 - q) + np.array((-0.50, -0.05, 1.32 + sh)) * q)); L_.hand(1, tuple(np.array(REST[1]) * (1 - q) + np.array((0.30, 0.20, 1.55 - sh)) * q)); lamps(pl, 1.0 if t < pull else 0, 0, 1.0 if t >= pull else 0)
    return A, E_ - A, an


def sh_f5(v):
    """绳子还挂着，有人拉了，灯一直闪，没人来"""
    A = g0('f5'); E_ = wt('f5', '二零二二年') - 0.1; pull = wt('f5', '有人拉了') - A; S_, pl = line_scene(v, 0); R_ = Rope(); wx = -0.95 if v else -1.6; W_ = Man(wx, -1.05, 'work'); cs = [(car(0, i == 2, 'car' if i != 2 else 'car2'), (i - 2) * 3.4) for i in range(5)]
    def an(t):
        off = -0.6 + 0.42 * t; belt(S_, off + 6); [setattr(c.location, 'x', x + off) for c, x in cs]; p2 = pull + 1.45; d = 0.34 * (ez(t, pull - .3, pull) - ez(t, pull + .35, pull + .65)) + 0.40 * (ez(t, p2 - .25, p2) - ez(t, p2 + .4, p2 + .7)); R_.set(wx + 0.32, d, 0.05 * math.sin(2.6 * t)); up = ez(t, pull - .7, pull - .3); W_.at(wx, -1.05, -0.9 * (ez(t, pull + .6, pull + .95) - ez(t, p2 - .5, p2 - .2)) + 0.9 * (ez(t, p2 + .8, p2 + 1.2)) * 0.6)
        up *= 1 - ez(t, p2 + .6, p2 + 1.1); W_.hand(1, tuple(np.array(REST[1]) * (1 - up) + np.array((0.32, 0.03, R_.hz + 0.02)) * up)); W_.hand(0, REST[0]); lamps(pl, 1.0 if t < pull else 0, (0.55 + 0.45 * math.cos((t - pull) * 7)) if t >= pull else 0, 0)
    return A, E_ - A, an


def sh_z1(v):
    """最后一次：绳子一拉，几个人从两边赶过来"""
    A = wt('z1', '只有那份') - 0.15; E_ = g0('z2'); pull = wt('z1', '绳子一拉') + 0.1 - A; run = wt('z1', '就有人') - A; S_, pl = line_scene(v, 0); R_ = Rope(); wx = -0.5 if v else -0.6; W_ = Man(wx, -1.05, 'work'); xs = 0.55 if v else 0.35
    cs = [(car(0, i == 2, 'car' if i != 2 else 'car2'), (i - 2) * 3.4) for i in range(5)]; P_ = [(Man(9, -1.2, 'lead'), 5.5 if v else 7.5, xs + 1.15, -1.15, 0.3, 0.0), (Man(-9, -1.2, 'help'), -5.5 if v else -7.5, wx - 0.75 if v else wx - 0.95, -1.2, -0.35, 0.15), (Man(9, -1.6, 'work'), 6.5 if v else 8.8, xs + (0.55 if v else 2.0), -1.95 if v else -1.35, 0.2, 0.35), (Man(-9, -1.6, 'help'), -6.5 if v else -8.8, wx - (0.35 if v else 1.8), -2.0 if v else -1.5, -0.2, 0.5)]
    st = pull + 0.8
    def an(t):
        d = 0.34 * (ez(t, pull - .3, pull) - ez(t, pull + .5, pull + .9)); R_.set(wx + 0.32, d, 0.03 * math.sin(2.2 * t)); up = ez(t, pull - .7, pull - .3) * (1 - ez(t, pull + .5, pull + 1.0)); W_.at(wx, -1.05, 0); W_.hand(1, tuple(np.array(REST[1]) * (1 - up) + np.array((0.32, 0.03, R_.hz + 0.02)) * up)); W_.hand(0, REST[0])
        off = xs - 0.42 * max(0, st - t); belt(S_, off + 6); [setattr(c.location, 'x', x + off) for c, x in cs]
        for m, x0, x1, y, rz, dl in P_:
            u, s_ = run_in(m, t, run - .35 + dl, run + 1.15 + dl, x0, x1, y, rz)
            for i, sg in ((0, -1), (1, 1)): m.hand(i, tuple(np.array(REST[i]) + np.array((0, 0.2 * s_ * sg, 0.12 * abs(s_)))))
        lamps(pl, 1.0 if t < pull else 0, (0.7 + 0.3 * math.cos((t - pull) * 6)) if t >= pull else 0, 0)
    return A, E_ - A + 0.05, an


SH = {k[3:]: f for k, f in list(globals().items()) if k.startswith('sh_')}
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; A, dur, an = SH[nm](o == 'v'); n = int(round(dur * FPS)); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); out = os.path.join(WORK, 'r3p' if step > 2 else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True)
    json.dump(dict(base=A, n=n), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    for f in range(f0, min(f1, n), step):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        an(f / FPS); C.view_layer.update(); shoot(p)
    print('ok', nm, o, f0, f1, flush=True)
