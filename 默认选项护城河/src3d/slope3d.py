"""母题“雪坡与印子”的三维镜头（Blender 5.3 Python 模块 bpy，Cycles CPU + 降噪）。
雪面是一张高度网格：印子越滑越深、大雪填平、脚印一步步踩出来，都是直接改网格高度，不是贴图。动作时刻绑旁白里的词。
PYTHONPATH=<bpy> python3 src3d/slope3d.py <镜头> <v|h> [起帧 止帧] → work/r3/<镜头>_<v|h>/%05d.jpg；STEP=15 只渲预览帧（写到 work/r3p）；STILL=1.2 只渲这一秒"""
from base3d import *
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
from bpy_extras.object_utils import world_to_camera_view


# ── 雪面 ──
def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
XS = np.unique(np.concatenate([-3.6 - np.geomspace(0.03, 24, 60)[::-1], np.arange(-3.6, 3.6, 0.030), 3.6 + np.geomspace(0.03, 24, 60)])); YS = np.unique(np.concatenate([np.arange(-8.5, 7.2, 0.040), 7.2 + np.geomspace(0.04, 28, 60)]))
GX, GY = np.meshgrid(XS, YS); TOPZ = 3.3
_rng = np.random.default_rng(5)
def _noise(x, y, f, n=7, seed=0):
    r = np.random.default_rng(seed); z = 0
    for i in range(n): a = r.uniform(0, 6.28); k = f * r.uniform(0.6, 1.5); z = z + np.sin(x * k * math.cos(a) + y * k * math.sin(a) + r.uniform(0, 6.28))
    return z / n


def base(x, y):
    """没有印子的坡：下面平、中间陡、坡顶平；两边微微隆起"""
    s = smooth((y + 4.6) / 10.4); side = np.maximum(0, np.abs(x) - 2.8); return TOPZ * s + 0.16 * (np.sqrt(1 + (side / 2.4) ** 2) - 1) * 2.4 * 0.75 + 0.10 * _noise(x, y, 0.55, 7, 1) + 0.022 * _noise(x, y, 1.9, 8, 2) - 0.35 * smooth((y - 9) / 14) * 3
BZ = base(GX, GY)


def path(y, k=0):
    """印子的走向：k=0 主槽，1 = 右边，-1 = 左边"""
    return k * 1.75 + (0.62 - 0.22 * abs(k)) * np.sin((y + 1.2) * 0.62 + 0.9 * k) * smooth((6.6 - y) / 4.0)


def groove(D, y0=-7.6, y1=5.6, k=0, w=0.23, gap=None):
    """一道槽：D 深度；从坡顶 y1 印到 y0（y0 > 坡底时表示还没滑到底）。gap=(中心, 半宽, 0..1)：中间断开一截"""
    if D <= 0: return 0
    d = np.abs(GX - path(GY, k)); w_ = w + 0.10 * min(1, D / 0.34); band = np.exp(-(d / w_) ** 4); run = np.exp(-((d - 0.17) / 0.035) ** 2) * min(D, 0.05) * 0.8; rim = np.exp(-((d - w_ * 1.30) / (w_ * 0.30)) ** 2) * 0.24
    m = smooth((GY - y0) / 0.30) * smooth((y1 - GY) / 0.5) * smooth((GY + 8.2) / 1.2)
    if gap: m = m * (1 - gap[2] * smooth((gap[1] - np.abs(GY - gap[0])) / 0.35 + 0.5))
    lum = 1 + 0.10 * _noise(GX, GY, 5.0, 6, 9) * min(1, D / 0.2); return (-D * band * lum - run + D * rim * lum) * m


def prints(steps, dep=0.085):
    """脚印：steps=[(x, y, 朝向, 0..1 踩下的程度)]"""
    z = np.zeros_like(GX)
    for x, y, a, k in steps:
        if k <= 0: continue
        j0, j1 = np.searchsorted(XS, (x - .32, x + .32)); i0, i1 = np.searchsorted(YS, (y - .32, y + .32)); X = GX[i0:i1, j0:j1] - x; Y = GY[i0:i1, j0:j1] - y; u = X * math.cos(a) + Y * math.sin(a); v = -X * math.sin(a) + Y * math.cos(a)
        r = np.sqrt((u / 0.085) ** 2 + (v / 0.15) ** 2); z[i0:i1, j0:j1] += k * (-dep * np.exp(-r ** 4) + dep * 0.30 * np.exp(-((r - 1.45) / 0.32) ** 2))
    return z


sn_ = None
class Snow:
    def __init__(s):
        global sn_; sn_ = s
        ny, nx = GX.shape; me = D.meshes.new('snow'); co = np.stack([GX, GY, BZ], -1).reshape(-1, 3).astype(np.float32); idx = np.arange(ny * nx).reshape(ny, nx); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4)); me.update(calc_edges=True)
        s.me = me; s.co = co; s.o = link('snow', me, M['snow']); s.z = BZ

    def set(s, *dz):
        z = BZ.copy()
        for d in dz: z = z + d
        s.z = z; s.co[:, 2] = z.ravel(); s.me.vertices.foreach_set('co', s.co.ravel()); s.me.update()

    def h(s, x, y):
        j = int(np.clip(np.searchsorted(XS, x) - 1, 0, len(XS) - 2)); i = int(np.clip(np.searchsorted(YS, y) - 1, 0, len(YS) - 2)); u = (x - XS[j]) / (XS[j + 1] - XS[j]); v = (y - YS[i]) / (YS[i + 1] - YS[i]); z = s.z
        return float((z[i, j] * (1 - u) + z[i, j + 1] * u) * (1 - v) + (z[i + 1, j] * (1 - u) + z[i + 1, j + 1] * u) * v)


# ── 材质 ──
M = {}
def mats():
    M.clear(); m = flat('snow', (0.80, 0.86, 0.95), 0.55, spec=0.25); M['snow'] = m; nt = m.node_tree; N = nt.nodes.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 34; n.inputs['Detail'].default_value = 3; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.05
    nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    M['wood'] = wood('wood', (0.72, 0.42, 0.17), (0.48, 0.25, 0.08), 0.38, (3.0, 0.4, 3.0)); M['run'] = flat('run', (0.62, 0.07, 0.045), 0.3, metallic=0.2); M['rope'] = flat('rope', (0.85, 0.66, 0.36), 0.8); M['tree'] = flat('tree', (0.018, 0.055, 0.050), 0.85); M['cap'] = flat('cap', (0.62, 0.72, 0.88), 0.7); M['bark'] = flat('bark', (0.05, 0.032, 0.022), 0.9)
    M['post'] = flat('post', (0.045, 0.040, 0.040), 0.6); M['lamp'] = flat('lamp', (1.0, 0.62, 0.20), 0.4, 9.0); M['skin'] = wood('skin', (0.84, 0.62, 0.42), (0.72, 0.50, 0.31), 0.42, (1.2, 1.2, 3))
    for k, c in dict(blue=(0.10, 0.26, 0.55), gold=(0.95, 0.52, 0.08), red=(0.62, 0.08, 0.05), grey=(0.20, 0.23, 0.29), teal=(0.05, 0.38, 0.32), cream=(0.80, 0.70, 0.52), dark=(0.035, 0.045, 0.07)).items(): M[k] = flat(k, c, 0.6)


# ── 物件 ──
class Sled:
    """木雪橇：两条红色滑板（前端翘起）+ 木条面 + 一段拉绳"""
    def __init__(s, sc=1.0):
        s.g = D.objects.new('sled', None); C.collection.objects.link(s.g)
        for d in (-1, 1):
            r = tube([(0.17 * d, 0.52, 0.03), (0.17 * d, 0.2, 0.0), (0.17 * d, -0.35, 0.0), (0.17 * d, -0.56, 0.05), (0.17 * d, -0.68, 0.19), (0.17 * d, -0.62, 0.30), (0.17 * d, -0.50, 0.27)], 0.022, M['run'], smooth=True); par(r, s.g)
            for y in (-0.28, 0.08, 0.40): q = box(0.035, 0.05, 0.17, M['wood'], 0.006); q.location = (0.17 * d, y, 0.10); par(q, s.g)
        for i in range(5): q = box(0.088, 1.02, 0.028, M['wood'], 0.010); q.location = (-0.21 + 0.105 * i, 0.0, 0.20); par(q, s.g)
        for y in (-0.28, 0.40): q = box(0.50, 0.07, 0.03, M['wood'], 0.008); q.location = (0, y, 0.172); par(q, s.g)
        r = tube([(-0.17, -0.60, 0.26), (-0.10, -0.80, 0.12), (0, -0.86, 0.05), (0.10, -0.80, 0.12), (0.17, -0.60, 0.26)], 0.013, M['rope'], smooth=True); par(r, s.g); s.g.scale = (sc,) * 3; s.sc = sc; s.parts = list(s.g.children)

    def hide(s, h):
        for o in s.parts: o.hide_render = h

    def put(s, sn, x, y, rz=0.0, lift=0.0, roll=0.0):
        e = 0.35 * s.sc; dx, dy = math.sin(rz), -math.cos(rz); a, b = sn.h(x + dx * e, y + dy * e), sn.h(x - dx * e, y - dy * e); s.g.location = (x, y, (a + b) / 2 + 0.02 + lift); s.g.rotation_euler = Euler((math.atan2(b - a, 2 * e), roll, rz), 'XYZ')


class Man:
    """棋子小人：围巾 + 毛线帽。hat / coat 是材质名"""
    def __init__(s, coat='blue', hat='red', sc=1.0):
        s.g = D.objects.new('m', None); C.collection.objects.link(s.g); s.sc = sc
        for prof, m in (([(0, 0), (0.17, 0), (0.185, 0.03), (0.16, 0.36), (0.20, 0.72), (0.165, 0.95), (0.08, 1.03), (0, 1.04)], coat), ([(0.09, 0.96), (0.155, 0.97), (0.17, 1.02), (0.155, 1.07), (0.09, 1.08)], hat), ([(0.188, 1.26), (0.205, 1.28), (0.205, 1.34), (0.185, 1.36), (0.17, 1.45), (0.10, 1.54), (0, 1.56)], hat)): par(lathe(prof, M[m], 28), s.g)
        h = ball(0.18, M['skin']); h.location = (0, 0, 1.21); par(h, s.g); p = ball(0.055, M['cream']); p.location = (0, 0, 1.59); par(p, s.g); t = box(0.075, 0.035, 0.30, M[hat], 0.012); t.location = (0.07, -0.185, 0.88); t.rotation_euler = (0.12, 0, 0); par(t, s.g); s.parts = list(s.g.children); s.g.scale = (sc,) * 3

    def hide(s, h):
        for o in s.parts: o.hide_render = h

    def put(s, sn, x, y, rz=0.0, hop=0.0, lean=0.0, sit=False):
        s.g.scale = (s.sc, s.sc, s.sc * (0.80 if sit else 1)); s.g.location = (x, y, sn.h(x, y) + hop - 0.02); s.g.rotation_euler = Euler((lean, 0, rz), 'XYZ')

    def ride(s, sl, back=0.10):
        """坐在雪橇上"""
        m = sl.g.matrix_world if False else Matrix.LocRotScale(sl.g.location, sl.g.rotation_euler, sl.g.scale); p = m @ Vector((0, back, 0.21)); s.g.location = p; s.g.rotation_euler = sl.g.rotation_euler.copy(); s.g.rotation_euler.x += 0.10; s.g.scale = (s.sc, s.sc, s.sc * 0.78)


def tree(x, y, s, z, rz=0.0):
    g = D.objects.new('t', None); C.collection.objects.link(g); r = random.Random(int(x * 97 + y * 31)); par(lathe([(0.09, -0.3), (0.07, 0.6)], M['bark'], 10), g)
    for i in range(5):
        k = 1 - i * 0.17; z0 = 0.35 + i * 0.52; c = lathe([(0, z0 + 0.95 * k + 0.05), (0.30 * k, z0 + 0.42 * k), (0.80 * k, z0), (0.74 * k, z0 - 0.03), (0, z0 + 0.06)], M['tree'], 11, smooth=False); par(c, g); c.rotation_euler = (r.uniform(-.05, .05), r.uniform(-.05, .05), r.uniform(0, 6))
        q = lathe([(0, z0 + 0.95 * k + 0.09), (0.30 * k, z0 + 0.45 * k), (0.60 * k, z0 + 0.185 * k + 0.025), (0.56 * k, z0 + 0.17 * k), (0, z0 + 0.6 * k)], M['cap'], 11, smooth=False); par(q, g); q.rotation_euler = c.rotation_euler
    g.location = (x, y, z - 0.1); g.scale = (s, s, s * r.uniform(1.0, 1.22)); g.rotation_euler = (0, 0, rz); return g


def lantern(x, y, z, on=True):
    p = tube([(0, 0, -0.2), (0, 0, 1.75), (0.0, -0.10, 1.90), (0, -0.34, 1.92)], 0.028, M['post']); p.location = (x, y, z); a = box(0.17, 0.17, 0.23, M['lamp'], 0.03); a.location = (x, y - 0.34, z + 1.70); b = lathe([(0, 0.12), (0.15, 0.0), (0.15, -0.02), (0, -0.02)], M['post'], 8); b.location = (x, y - 0.34, z + 1.82)
    l = D.lights.new('pl', 'POINT'); l.energy = 95 if on else 0; l.color = (1.0, 0.60, 0.26); l.shadow_soft_size = 0.12; o = D.objects.new('pl', l); C.collection.objects.link(o); o.location = (x, y - 0.34, z + 1.45); return l


TREES = [(-4.6, 6.4, 1.25), (-6.2, 3.6, 1.45), (-5.2, 8.6, 1.5), (-7.6, 7.2, 1.7), (4.9, 6.9, 1.3), (6.1, 4.3, 1.5), (5.6, 9.0, 1.5), (7.8, 7.0, 1.75), (-2.9, 9.8, 1.25), (3.0, 10.4, 1.3), (-8.6, 1.4, 1.5), (8.4, 1.6, 1.55), (-9.8, 10, 1.9), (10, 10.6, 1.9), (0.4, 12.6, 1.35), (-11, 5, 1.9), (11, 4.2, 1.8), (-6.8, 12.5, 1.7), (7.2, 13, 1.7)]
def sky():
    """暮色天空：地平线暖一点，往上深蓝"""
    w = C.scene.world; nt = w.node_tree; N = nt.nodes.new; b = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); r = N('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.115, 0.155, 0.27, 1); e[1].position = 0.45; e[1].color = (0.010, 0.020, 0.055, 1); q = e.new(0.12); q.color = (0.050, 0.085, 0.185, 1); b.inputs[1].default_value = 1.0


def scene(vert, cam=None, tgt=None, lens=None, lamp=True, key=1.0, trees=TREES, shift=None):
    clear(*((760, 1352) if vert else (1344, 756)), int(os.environ.get('SPP', '8')), 3); mats(); sky(); sn = Snow()
    for x, y, s_ in trees: tree(x, y, s_, sn.h(x, y))
    if lamp: lantern(-0.95, 6.15, sn.h(-0.95, 6.15))
    s = D.lights.new('sun', 'SUN'); s.energy = 1.15 * key; s.color = (0.50, 0.68, 1.0); s.angle = 0.06; o = D.objects.new('sun', s); C.collection.objects.link(o); o.rotation_euler = Vector((0.86, 0.10, -0.36)).to_track_quat('-Z', 'Y').to_euler()      # 贴着雪面的侧光：印子的明暗最清楚
    light((3.5, -7, 6.5), (0, 1, 1), 62 * key, 3.5, (1.0, 0.80, 0.60), gloss=False)
    if vert: c = camera(cam or (0.35, -13.2, 6.1), tgt or (0.0, 0.0, 1.62), lens or 66, shift or (0, 0.0))
    else: c = camera(cam or (-5.4, -13.4, 6.0), tgt or (0.25, 1.6, 2.35), lens or 45, shift or (0, 0.0))
    C.scene.camera = c; return sn


def uv(p):
    """世界坐标 → 画面归一化坐标（左上原点），供二维标注用"""
    C.view_layer.update(); q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return [round(q.x, 4), round(1 - q.y, 4)]


def slide_y(t, t0, dur, ya=5.35, yb=-7.4):
    u = cl((t - t0) / dur); return ya + (yb - ya) * (u ** 1.75)
def heading(y, k=0): e = 0.05; return math.atan2(path(y - e, k) - path(y + e, k), 2 * e) if True else 0


exec(compile(open(os.path.join(HERE, 'shots17.py'), encoding='utf-8').read(), 'shots17.py', 'exec'))
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; A, dur, an = SH[nm](o == 'v'); n = int(round(dur * FPS)); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 2 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    def sig():
        h = [round(float(sn_.z.sum()), 4), round(float(np.abs(sn_.z - BZ).sum()), 4)]
        for q in D.objects:
            if q.parent is None and q.type in ('EMPTY', 'MESH'): h += [round(v_, 4) for r_ in q.matrix_basis for v_ in r_]
            h.append(q.hide_render)
        return hash(tuple(h))
    last = (None, None)      # 画面没有变化的帧直接硬链接上一张，不重渲
    for f in ([int(float(x[1:]) / 100 * (n - 1)) if x[0] == 'p' else int(float(x) * FPS) for x in st.split(',')] if st else [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(f0, min(f1, n), step)):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        if os.path.exists(p) and os.environ.get('FRAMES'): os.remove(p)      # 可能是硬链接，先删再写
        an(f / FPS); C.view_layer.update(); k_ = sig()
        if k_ == last[0] and not st and os.path.exists(last[1]): os.path.exists(p) and os.remove(p); os.link(last[1], p)
        else: shoot(p)
        last = (k_, p)
    print('ok', nm, o, f0, f1, flush=True)
