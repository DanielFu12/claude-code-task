"""母题“降落伞”的三维镜头（Blender 5.3 Python 模块 bpy，Cycles CPU + 降噪）。
伞面、雨伞是同一个参数曲面（伞瓣数和张开程度不同），开伞是真的改网格形状，不是贴图；动作时刻绑旁白里的词。
PYTHONPATH=<bpy> python3 src3d/chute3d.py <镜头> <v|h> [起帧 止帧] → work/r3/<镜头>_<v|h>/%05d.jpg；STEP=15 只渲预览（写 work/r3p）；STILL=1.2 只渲这一秒
PYTHONPATH=<bpy> python3 src3d/chute3d.py sprite <名字…> → media/sp/<名字>.png（透明底小道具，供二维画面叠加）"""
from base3d import *
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
from bpy_extras.object_utils import world_to_camera_view
M = {}


def cloth(name, col, tr=0.45, rough=0.8):
    """伞布：一半漫反射、一半透光，太阳在后面时会亮"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*col, 1); t = N('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*[min(1, c * 1.15) for c in col], 1)
    x = N('ShaderNodeMixShader'); x.inputs[0].default_value = tr; nt.links.new(d.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m


def canvas(name, col, bump=0.25, scale=90):
    m = flat(name, col, 0.85, spec=0.15); nt = m.node_tree; N = nt.nodes.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 2; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m


def mats():
    M.clear(); M['pack'] = canvas('pack', (0.40, 0.29, 0.13)); M['flap'] = canvas('flap', (0.47, 0.345, 0.16)); M['strap'] = canvas('strap', (0.06, 0.075, 0.10), 0.2, 160); M['steel'] = flat('steel', (0.62, 0.65, 0.70), 0.28, metallic=0.9); M['handle'] = flat('handle', (0.75, 0.05, 0.03), 0.35)
    M['gore1'] = cloth('gore1', (0.95, 0.50, 0.13)); M['gore2'] = cloth('gore2', (0.96, 0.90, 0.78)); M['umb1'] = cloth('umb1', (0.10, 0.30, 0.62), 0.3); M['umb2'] = cloth('umb2', (0.13, 0.36, 0.70), 0.3); M['line'] = flat('line', (0.85, 0.82, 0.74), 0.7)
    M['skin'] = wood('skin', (0.84, 0.62, 0.42), (0.72, 0.50, 0.31), 0.42, (1.2, 1.2, 3)); M['wood'] = wood('wood', (0.50, 0.27, 0.11), (0.30, 0.15, 0.055), 0.36, (0.4, 3.0, 3.0)); M['wood2'] = wood('wood2', (0.26, 0.145, 0.07), (0.16, 0.085, 0.04), 0.5, (0.4, 3.0, 3.0))
    M['cloud'] = flat('cloud', (0.90, 0.92, 0.97), 1.0, spec=0.0); M['tag'] = flat('tag', (0.92, 0.88, 0.78), 0.7); M['white'] = flat('white', (0.90, 0.91, 0.93), 0.4); M['ink'] = flat('ink', (0.03, 0.035, 0.05), 0.5); M['bulb'] = flat('bulb', (1.0, 0.70, 0.34), 0.4, 14.0); M['green'] = flat('green', (0.10, 0.95, 0.35), 0.4, 6.0)
    M['stamp'] = flat('stamp', (0.95, 0.55, 0.10), 0.45, 0.35); M['orange'] = flat('orange', (0.88, 0.30, 0.04), 0.32); M['floor'] = flat('floor', (0.040, 0.050, 0.075), 0.35, spec=0.5); M['wall'] = flat('wall', (0.045, 0.062, 0.105), 0.85); M['metal'] = flat('metal', (0.20, 0.23, 0.28), 0.45, metallic=0.6)
    for k, c in dict(blue=(0.10, 0.26, 0.55), gold=(0.95, 0.52, 0.08), red=(0.62, 0.08, 0.05), grey=(0.20, 0.23, 0.29), teal=(0.05, 0.38, 0.32), cream=(0.80, 0.70, 0.52), dark=(0.035, 0.045, 0.07)).items(): M[k] = flat(k, c, 0.6)


def empty(): g = D.objects.new('g', None); C.collection.objects.link(g); return g
def at(o, x, y, z, r=(0, 0, 0)): o.location = (x, y, z); o.rotation_euler = r; return o


# ── 伞面：N 瓣，u = 张开程度 0..1 ──
class Canopy:
    def __init__(s, N=24, R=2.2, H=1.25, mats_=('gore1', 'gore2'), sub=6, rings=18, lines=True, drop=3.6, lr=0.006, vent=0.03, scal=0.05, bul=0.035):
        s.N, s.R, s.H, s.sub, s.rings, s.drop, s.vent, s.scal, s.bul = N, R, H, sub, rings, drop, vent, scal, bul; s.n = N * sub; s.g = empty(); me = D.meshes.new('can'); fs = []
        for j in range(rings - 1):
            for i in range(s.n): k = (i + 1) % s.n; fs.append((j * s.n + i, j * s.n + k, (j + 1) * s.n + k, (j + 1) * s.n + i))
        me.from_pydata(s.verts(1.0).tolist(), [], fs); s.o = D.objects.new('can', me); C.collection.objects.link(s.o); s.o.parent = s.g; [me.materials.append(M[m]) for m in mats_]; me.update()
        for q in me.polygons: q.material_index = ((q.index % s.n) // sub) % 2; q.use_smooth = True
        s.me = me; s.ln = None
        if lines:
            c = D.curves.new('ln', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = lr; c.bevel_resolution = 1; c.materials.append(M['line'])
            for i in range(N): sp = c.splines.new('POLY'); sp.points.add(1)
            s.ln = D.objects.new('ln', c); C.collection.objects.link(s.ln); s.ln.parent = s.g; s.set(1.0)

    def verts(s, u, wob=0.0, ph=0.0):
        th = np.arange(s.n) * 2 * math.pi / s.n; q = np.linspace(s.vent, 1, s.rings)[:, None]; seam = np.abs(np.sin(s.N / 2 * th))[None]; w = 1 - u
        r = np.sin(q * math.pi / 2 * 0.985) * (1 + s.bul * seam * q) * (0.075 + 0.925 * u ** 0.85) * (1 - 0.62 * w * q ** 1.6 * (u < 1)); r = r * (1 + 0.30 * w ** 1.5 * np.cos(s.N / 2 * th)[None] * q) * (1 + wob * np.sin(3 * th + ph)[None] * q)
        z = np.cos(q * math.pi / 2 * 0.985) * (1 + 1.15 * w); z = z + s.scal * seam * q ** 6 * u + wob * 0.8 * np.sin(2 * th + ph * 1.3)[None] * q ** 2
        return np.stack([r * np.cos(th)[None] * s.R, r * np.sin(th)[None] * s.R, z * s.H], -1).reshape(-1, 3)

    def set(s, u, wob=0.0, ph=0.0):
        v = s.verts(u, wob, ph); s.me.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.me.update()
        if s.ln:
            k = (s.rings - 1) * s.n
            for i, sp in enumerate(s.ln.data.splines): p = v[k + i * s.sub]; sd = 0.10 if p[0] > 0 else -0.10; sp.points[0].co = (*p, 1); sp.points[1].co = (sd * s.R / 2.2, 0, -s.drop, 1)


class Umbrella:
    def __init__(s, sc=1.0):
        s.c = Canopy(8, 0.95, 0.42, ('umb1', 'umb2'), sub=8, rings=12, lines=False, vent=0.0, scal=-0.16, bul=-0.06); s.g = s.c.g; par(at(tube([(0, 0, 0.46), (0, 0, -0.85)], 0.016, M['steel']), 0, 0, 0), s.g); par(tube([(0, 0, -0.80), (0, 0, -0.93), (0.05, 0, -1.0), (0.12, 0, -0.97), (0.13, 0, -0.90)], 0.028, M['wood'], smooth=True), s.g); par(at(ball(0.03, M['steel']), 0, 0, 0.47), s.g); s.g.scale = (sc,) * 3
        for i in range(8): a = 2 * math.pi * i / 8; par(tube([(0, 0, 0.05), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.36)], 0.006, M['steel']), s.g)


class Pack:
    """伞包：帆布主体、四片包布、封包销、红色拉环、背带"""
    def __init__(s, sc=1.0, straps=True, tag=False, opened=False):
        g = s.g = empty(); par(at(box(0.62, 0.30, 0.80, M['pack'], 0.075, seg=4), 0, 0, 0.40), g)
        if not opened:
            par(at(box(0.40, 0.05, 0.60, M['flap'], 0.02, seg=3), 0, -0.150, 0.40), g); par(at(box(0.012, 0.012, 0.58, M['ink'], 0), 0, -0.176, 0.40), g)
            for z in (0.24, 0.40, 0.56): par(at(box(0.13, 0.020, 0.022, M['steel'], 0.006), 0, -0.182, z), g); r = ball(0.022, M['steel']); par(at(r, 0.0, -0.190, z), g)
        for x in (-0.255, 0.255): par(at(box(0.055, 0.32, 0.82, M['strap'], 0.012), x, 0, 0.40), g); par(at(box(0.075, 0.02, 0.06, M['steel'], 0.008), x, -0.164, 0.17), g)
        par(at(box(0.64, 0.315, 0.05, M['strap'], 0.012), 0, 0, 0.13), g)
        h = tube([(0.325, -0.06, 0.60), (0.40, -0.07, 0.60), (0.43, -0.07, 0.53), (0.40, -0.07, 0.46), (0.325, -0.06, 0.46)], 0.018, M['handle'], smooth=False); par(h, g)
        if straps: t = tube([(-0.13, 0.04, 0.80), (-0.12, 0.02, 0.93), (0, 0.01, 0.965), (0.12, 0.02, 0.93), (0.13, 0.04, 0.80)], 0.026, M['strap'], smooth=True); par(t, g)
        if tag: par(tube([(0.10, -0.02, 0.93), (0.20, -0.17, 0.82), (0.23, -0.20, 0.74)], 0.004, M['line'], smooth=True), g); q = box(0.21, 0.010, 0.28, M['tag'], 0.01); par(at(q, 0.235, -0.215, 0.60, (0.05, 0.10, -0.06)), g)
        if opened:      # 打开给人看：包布翻开，里面是叠好的伞布
            for i in range(5): par(at(box(0.44 - 0.02 * i, 0.03, 0.085, M['gore1' if i % 2 else 'gore2'], 0.014, seg=3), 0, -0.155 - 0.006 * (i % 2), 0.19 + i * 0.098), g)
            for d in (-1, 1): par(at(box(0.27, 0.022, 0.60, M['flap'], 0.01), 0.42 * d, -0.23, 0.40, (0, 0, -0.62 * d)), g)
        g.scale = (sc,) * 3; s.sc = sc


class Man:
    """棋子小人：围巾 + 帽子。pack=True：背上有伞包，胸前两条背带"""
    def __init__(s, coat='blue', hat='red', sc=1.0, pack=False):
        s.g = empty(); s.sc = sc
        for prof, m in (([(0, 0), (0.17, 0), (0.185, 0.03), (0.16, 0.36), (0.20, 0.72), (0.165, 0.95), (0.08, 1.03), (0, 1.04)], coat), ([(0.09, 0.96), (0.155, 0.97), (0.17, 1.02), (0.155, 1.07), (0.09, 1.08)], hat), ([(0.188, 1.26), (0.205, 1.28), (0.205, 1.34), (0.185, 1.36), (0.17, 1.45), (0.10, 1.54), (0, 1.56)], hat)): par(lathe(prof, M[m], 32), s.g)
        par(at(ball(0.18, M['skin']), 0, 0, 1.21), s.g); s.pk = None
        for d in (-1, 1): par(at(ball(0.020, M['ink']), 0.062 * d, -0.170, 1.215), s.g)      # 两只眼睛：看得出朝哪边
        if pack: s.wear()

    def wear(s):
        s.pk = Pack(0.70, False); par(s.pk.g, s.g); at(s.pk.g, 0, 0.27, 0.36, (0, 0, math.pi)); s.st = []
        for d in (-1, 1): q = tube([(0.10 * d, 0.17, 0.95), (0.12 * d, 0.02, 1.03), (0.12 * d, -0.175, 0.90), (0.13 * d, -0.205, 0.70), (0.12 * d, -0.19, 0.48), (0.16 * d, -0.02, 0.40)], 0.024, M['strap'], smooth=True); par(q, s.g); s.st.append(q)
        q = tube([(-0.13, -0.205, 0.72), (0, -0.222, 0.71), (0.13, -0.205, 0.72)], 0.020, M['strap'], smooth=True); par(q, s.g); b = box(0.07, 0.02, 0.05, M['steel'], 0.006); par(at(b, 0, -0.232, 0.71), s.g); s.st += [q, b]

    def put(s, x, y, z=0.0, rz=0.0, lean=0.0, roll=0.0): s.g.scale = (s.sc,) * 3; at(s.g, x, y, z, (lean, roll, rz)); return s


def walk(m, t, t0, a, b, dt=0.42, step=0.42, z=0.0, end=None):
    """从 a 走到 b；返回走到的时刻"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step)); f = cl((t - t0) / dt, 0, n); u = f / n; rz = math.atan2(b[0] - a[0], -(b[1] - a[1])); mv = 0 < f < n
    if f >= n and end is not None: k = ez(t, t0 + n * dt, t0 + n * dt + 0.35); rz += ((end - rz + math.pi) % (2 * math.pi) - math.pi) * k
    m.put(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z + (0.05 * abs(math.sin(math.pi * f)) if mv else 0), rz, 0, 0.05 * math.sin(math.pi * f) if mv else 0); return t0 + n * dt


# ── 天空、云 ──
def world(stops, st=1.0):
    w = C.scene.world; nt = w.node_tree; N = nt.nodes.new; b = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); mp = N('ShaderNodeMapRange'); mp.inputs[1].default_value = -0.35; mp.inputs[2].default_value = 0.75; r = N('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0])
    e = r.color_ramp.elements; e[0].position = stops[0][0]; e[0].color = (*stops[0][1], 1); e[1].position = stops[-1][0]; e[1].color = (*stops[-1][1], 1)
    for p, c in stops[1:-1]: e.new(p).color = (*c, 1)
    b.inputs[1].default_value = st
DUSK = [(0.0, (0.020, 0.030, 0.075)), (0.26, (0.075, 0.095, 0.20)), (0.36, (0.30, 0.17, 0.17)), (0.46, (0.12, 0.13, 0.26)), (0.75, (0.022, 0.040, 0.115)), (1.0, (0.008, 0.016, 0.055))]
DAWN = [(0.0, (0.07, 0.13, 0.27)), (0.27, (0.52, 0.27, 0.13)), (0.37, (0.34, 0.27, 0.25)), (0.52, (0.075, 0.18, 0.40)), (1.0, (0.012, 0.055, 0.21))]


def cloud(x, y, z, s=1.0, seed=0, flat_=0.5, n=9):
    mb = D.metaballs.new('mb'); mb.resolution = 0.20; mb.render_resolution = 0.14; r = random.Random(seed)
    for i in range(n): e = mb.elements.new(); a = r.uniform(-1, 1); e.co = (a * 1.7, r.uniform(-0.5, 0.5), r.uniform(0, 0.55) * (1 - abs(a))); e.radius = r.uniform(0.7, 1.15) * (1.15 - 0.55 * abs(a))
    o = D.objects.new('cloud%d' % seed, mb); C.collection.objects.link(o); mb.materials.append(M['cloud']); o.location = (x, y, z); o.scale = (s, s, s * flat_ * 1.4); return o


def cloudsea(z, y0, y1, x, n, seed=3, s=(1.6, 3.0)):
    r = random.Random(seed); return [cloud(r.uniform(-x, x) * (0.4 + 0.6 * (yy - y0) / (y1 - y0 + .01)), yy, z + r.uniform(-0.3, 0.3), r.uniform(*s), seed * 100 + i, 0.42) for i, yy in enumerate(sorted((r.uniform(y0, y1) for _ in range(n)), reverse=True))]


def sun(rot, e, col, ang=0.05): s = D.lights.new('sun', 'SUN'); s.energy = e; s.color = col; s.angle = ang; o = D.objects.new('sun', s); C.collection.objects.link(o); o.rotation_euler = Vector(rot).to_track_quat('-Z', 'Y').to_euler(); return o
def new(v, spp=8, bounces=3): clear(*((760, 1352) if v else (1344, 756)), int(os.environ.get('SPP', str(spp))), bounces); mats()
def cam(v, a, b): c = a if v else b; return camera(c[0], c[1], c[2], c[3] if len(c) > 3 else (0, 0))
def uv(p): C.view_layer.update(); q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return [round(q.x, 4), round(1 - q.y, 4)]
def setcam(a, b, k):
    c = C.scene.camera; m = [tuple(x + (y - x) * k for x, y in zip(p, q)) for p, q in zip(a[:2], b[:2])]; c.location = m[0]; c.rotation_euler = (Vector(m[1]) - Vector(m[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = a[2] + (b[2] - a[2]) * k


def room(lamps=((-1.5, 0.2, 2.75), (1.5, 0.2, 2.75)), shelves=True, wallz=9):
    """小店 / 叠伞间：深蓝墙、木地板、暖色吊灯"""
    f = box(16, 12, 0.1, M['wood2'], 0); at(f, 0, 0, -0.05); w = box(16, 0.1, wallz * 2, M['wall'], 0); at(w, 0, 2.6, 0); light((-4.5, -5, 4.2), (0, 0, 0.8), 230, 3.5, (0.55, 0.70, 1.0), gloss=False); light((3.5, -4, 3.2), (0, 0, 0.9), 95, 2.5, (1.0, 0.82, 0.62), gloss=False)
    for x, y, z in lamps:
        par_ = lathe([(0.03, 0.30), (0.05, 0.26), (0.26, 0.02), (0.27, 0.0), (0.25, 0.0), (0.04, 0.24)], M['dark'], 28); at(par_, x, y, z); at(ball(0.075, M['bulb']), x, y, z + 0.04); tube([(x, y, z + 0.3), (x, y, z + 6)], 0.010, M['ink']); light((x, y, z - 0.02), (x, y, 0), 150, 0.35, (1.0, 0.74, 0.44), 'SPOT', 118, 0.9)
    if shelves:
        for zz in (1.55, 2.25): at(box(7.6, 0.34, 0.05, M['wood'], 0.01), 0, 2.36, zz)


def counter(w=3.6, d=0.95, h=0.92, y=0.0): at(box(w, d, 0.07, M['wood'], 0.02), 0, y, h - 0.035); at(box(w - 0.16, d - 0.16, h - 0.08, M['wood2'], 0.01), 0, y, (h - 0.08) / 2); return h


exec(compile(open(os.path.join(HERE, 'sprites18.py'), encoding='utf-8').read(), 'sprites18.py', 'exec'))
if sys.argv[1] == 'sprite':
    os.makedirs(os.path.join(HERE, '..', 'media', 'sp'), exist_ok=True)
    for k in sys.argv[2:]: sprite(k)
    sys.exit()
exec(compile(open(os.path.join(HERE, 'shots18.py'), encoding='utf-8').read(), 'shots18.py', 'exec'))
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; A, dur, an = SH[nm](o == 'v'); n = max(1, int(round(dur * FPS))); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 2 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    def sig():
        h = [round(v_, 4) for r_ in C.scene.camera.matrix_basis for v_ in r_] + [round(C.scene.camera.data.lens, 3)]
        for q in D.objects:
            h += [round(v_, 4) for r_ in q.matrix_basis for v_ in r_] + [q.hide_render]
            if q.name.startswith('can') and not q.hide_render: h += [round(c_, 4) for v_ in list(q.data.vertices)[::37] for c_ in v_.co]
        return hash(tuple(h))
    last = (None, None)      # 画面没有变化的帧直接硬链接上一张，不重渲
    for f in ([int(float(x[1:]) / 100 * (n - 1)) if x[0] == 'p' else int(float(x) * FPS) for x in st.split(',')] if st else [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(f0, min(f1, n), step)):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        an(f / FPS); C.view_layer.update(); k_ = sig()
        if os.path.exists(p): os.remove(p)      # 可能是硬链接，先删再写
        if k_ == last[0] and not st and os.path.exists(last[1]): os.link(last[1], p)
        else: shoot(p)
        last = (k_, p)
    print('ok', nm, o, f0, f1, flush=True)
