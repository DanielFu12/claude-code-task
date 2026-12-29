"""第 01 期三维布景：灯下的一个菠萝。灯光 = 别人的目光；灯下的东西 = 客人多付钱买的东西；关灯 = 没有人知道。
Blender 5.3 Python 模块 bpy，Cycles CPU。PYTHONPATH 指向 bpy；python3 src3d/lamp3d.py <镜头> <v|h> [起帧 止帧]；环境变量 STEP / STILL / FRAMES / FORCE / SPP / PCT。镜头表在 shots01.py。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base3d import *
from bpy_extras.object_utils import world_to_camera_view
VO = not (len(sys.argv) > 2 and sys.argv[2] == 'h'); M = {}; WARM = (1.0, 0.74, 0.44)


def uv(p):
    C.view_layer.update(); q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return round(q.x, 4), round(1 - q.y, 4)


def glow(name, col, e): m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.02, 0.015, 0.01, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e; return m
def setg(m, e): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e


def bumpy(name, col, rough=0.5, scale=60, strength=0.25, spec=0.4, dist=0.01, var=0.0, coat=0.0):
    """带细纹的材质：皮革、布"""
    m = flat(name, col, rough, spec=spec); nt = m.node_tree; N = nt.nodes.new; K = nt.links.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = scale; K(tc.outputs['Object'], n.inputs['Vector']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist; K(n.outputs['Distance'], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    return m


def vcol(name, rough=0.5, spec=0.35, sub=0.0):
    """用顶点色上色的材质"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if sub: b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (0.06, 0.03, 0.01)
    return m


def mats():
    M['table'] = wood('table', (0.200, 0.085, 0.036), (0.075, 0.030, 0.014), 0.30, (5.5, 0.35, 3), 0.5); M['wood2'] = wood('wood2', (0.30, 0.155, 0.070), (0.11, 0.050, 0.022), 0.45, (3, 0.6, 3)); M['cloth'] = bumpy('cloth', (0.72, 0.69, 0.63), 0.85, 240, 0.10, 0.1)
    M['silver'] = flat('silver', (0.80, 0.81, 0.84), 0.34, metallic=0.72); M['gold'] = flat('gold', (0.95, 0.66, 0.25), 0.36, metallic=0.55); M['goldt'] = flat('goldt', (0.95, 0.66, 0.22), 0.5, emit=0.25); M['iron'] = flat('iron', (0.045, 0.048, 0.056), 0.38, metallic=0.5); M['wax'] = flat('wax', (0.86, 0.79, 0.64), 0.6); M['flame'] = glow('flame', (1.0, 0.60, 0.20), 26); M['bulb'] = glow('bulb', (1.0, 0.80, 0.52), 22)
    M['pine'] = vcol('pine', 0.42, 0.45, 0.10); M['leaf'] = vcol('leaf', 0.45, 0.35); M['leather'] = bumpy('leather', (0.56, 0.175, 0.040), 0.42, 95, 0.32, 0.45, 0.006, coat=0.25); M['leather2'] = bumpy('leather2', (0.36, 0.10, 0.028), 0.42, 95, 0.30, 0.45, 0.006, coat=0.25)
    M['pawn'] = flat('pawn', (0.115, 0.135, 0.185), 0.42, spec=0.5); M['pawn2'] = flat('pawn2', (0.30, 0.32, 0.36), 0.42, spec=0.5); M['black'] = flat('black', (0.012, 0.013, 0.016), 0.16, spec=0.6); M['orange'] = flat('orange', (0.86, 0.23, 0.035), 0.34, metallic=0.55); M['lens'] = flat('lens', (0.01, 0.012, 0.018), 0.08, spec=0.9)
    M['porc'] = flat('porc', (0.86, 0.85, 0.82), 0.20, spec=0.6); M['red'] = flat('red', (0.62, 0.020, 0.018), 0.38); M['redd'] = flat('redd', (0.40, 0.012, 0.012), 0.55); M['cardm'] = flat('cardm', (0.035, 0.155, 0.42), 0.26, spec=0.6); M['white'] = flat('white', (0.88, 0.88, 0.86), 0.45); M['ink'] = flat('ink', (0.03, 0.03, 0.035), 0.6); M['glass'] = flat('glass', (0.75, 0.80, 0.85), 0.05, spec=0.9)
    M['peel'] = bumpy('peel', (0.95, 0.36, 0.030), 0.40, 46, 0.35, 0.5, 0.010); M['apple'] = flat('apple', (0.60, 0.035, 0.028), 0.24, spec=0.6); M['paper'] = flat('paper', (0.90, 0.87, 0.78), 0.8); M['green'] = flat('green', (0.10, 0.26, 0.05), 0.5); M['bed'] = bumpy('bed', (0.34, 0.35, 0.39), 0.9, 30, 0.12, 0.1)
    g = M['glass'].node_tree.nodes['Principled BSDF']; g.inputs['Transmission Weight'].default_value = 0.94; g.inputs['Alpha'].default_value = 0.35


# ── 菠萝：果眼按黄金角排布，表面高低与颜色由“离最近两个果眼的距离”算出 ──
def _body(z):          # 归一化高度 0–1 → 半径比例
    return (np.clip(np.sin(np.pi * np.clip(z * 0.90 + 0.065, 0, 1)), 0, 1) ** 0.44)
def pineapple(s=1.0, hi=True, seed=3, n_eye=150):
    nt_, nz = (420, 260) if hi else (130, 80); R, Hh = 0.40, 1.02; th = np.linspace(0, 2 * np.pi, nt_, endpoint=False); z = np.linspace(0, 1, nz); TH, Z = np.meshgrid(th, z); i = np.arange(n_eye); et = (i * math.pi * (3 - math.sqrt(5))) % (2 * np.pi); ez_ = (i + 0.5) / n_eye * 0.985 + 0.005; r_ = R * _body(Z)
    d1 = np.full(TH.shape, 9.0); d2 = d1.copy(); dz = d1.copy(); idx = np.zeros(TH.shape, int)
    for k in range(n_eye):
        dt = np.abs(TH - et[k]); dt = np.minimum(dt, 2 * np.pi - dt); d = np.sqrt((dt * np.maximum(r_, 0.12)) ** 2 + ((Z - ez_[k]) * Hh) ** 2); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); dz = np.where(m, (Z - ez_[k]) * Hh, dz); idx = np.where(m, k, idx); d1 = np.where(m, d, d1)
    e = np.clip((d2 - d1) / 0.050, 0, 1); dome = e * e * (3 - 2 * e); tip = np.exp(-(d1 / 0.013) ** 2); ring = np.exp(-((d1 - 0.026) / 0.008) ** 2); h = 0.026 * dome + 0.020 * tip - 0.006 * ring; rr = r_ + h * np.clip(r_ / 0.2, 0, 1)
    rng = np.random.default_rng(seed); ev = rng.uniform(0.82, 1.14, n_eye)[idx]; X, Y, Zz = rr * np.cos(TH), rr * np.sin(TH), Z * Hh
    groove = np.array([0.105, 0.080, 0.022]); low, top = np.array([0.80, 0.40, 0.055]), np.array([0.42, 0.33, 0.070]); g = np.clip(Z * 1.15 - 0.12, 0, 1)[..., None]; base = (low * (1 - g) + top * g) * ev[..., None]; col = groove * (1 - dome[..., None]) + base * dome[..., None]; col = col * (1 - 0.70 * ring[..., None]) + np.array([0.24, 0.13, 0.05]) * 0.70 * ring[..., None]; col = col * (1 - 0.85 * tip[..., None]) + np.array([0.55, 0.36, 0.17]) * 0.85 * tip[..., None]
    vs = np.stack([X, Y, Zz], -1).reshape(-1, 3) * s; a = np.arange(nz * nt_).reshape(nz, nt_); b = np.roll(a, -1, 1); fs = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4); me = D.meshes.new('pine'); me.from_pydata(vs.tolist(), [], fs.tolist()); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([col.reshape(-1, 3), np.ones((nz * nt_, 1))], 1).astype(np.float32).ravel()); o = link('pine', me, M['pine'])
    vs, fs, cs = [], [], []; nl = 62 if hi else 34; ns = 12 if hi else 6
    for k in range(nl):                  # 冠芽：外圈短而外翻，里圈长而直立
        u = k / nl; an = k * math.pi * (3 - math.sqrt(5)); L_ = (0.30 + 0.62 * u ** 0.8) * rng.uniform(0.88, 1.1); w = 0.052 * (1 - 0.35 * u); lean = 1.22 * (1 - u) ** 0.9 + 0.10; curl = 1.15 * (1 - u) + 0.32 + rng.uniform(-0.1, 0.1); r0 = 0.085 * (1 - u) + 0.012; x, y_ = r0, 0.0; zz = 0.985 + 0.10 * u; ang = math.pi / 2 - lean * 0.72; b0 = len(vs)
        for j in range(ns + 1):
            t = j / ns; ww = w * (1 - t ** 2.2) * (0.72 + 0.28 * min(1, t * 5)) + 0.0015; dep = 0.42 * ww * (1 - t)
            for c_, zoff, br in ((-1, 0, 1.0), (0, -dep, 0.72), (1, 0, 1.0)):
                px, py = x + (-math.sin(ang)) * zoff, c_ * ww; pz = zz + math.cos(ang) * zoff; vs.append(((px * math.cos(an) - py * math.sin(an)) * s, (px * math.sin(an) + py * math.cos(an)) * s, pz * s)); gcol = np.array([0.060, 0.155, 0.055]) * (1 - t) + np.array([0.155, 0.250, 0.085]) * t; gcol = gcol * br * rng.uniform(0.92, 1.05); cs.append((*gcol, 1.0))
            x += L_ / ns * math.cos(ang); zz += L_ / ns * math.sin(ang); ang -= curl / ns * (0.4 + 1.3 * t)
        for j in range(ns): q = b0 + 3 * j; fs += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4)]
    me = D.meshes.new('crown'); me.from_pydata(vs, [], fs); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.asarray(cs, np.float32).ravel()); c = link('crown', me, M['leaf']); par(c, o); return o


def dish(r=0.72, foot=True):
    """高脚银盘"""
    pr = [(0.0, 0.0), (0.34, 0.0), (0.34, 0.03), (0.12, 0.07), (0.075, 0.16), (0.10, 0.24), (0.20, 0.285), (r * 0.80, 0.30), (r, 0.345), (r + 0.015, 0.352), (r, 0.362), (r * 0.78, 0.322), (0.0, 0.318)] if foot else [(0, 0), (r * 0.6, 0), (r, 0.045), (r + 0.01, 0.055), (r * 0.98, 0.06), (r * 0.6, 0.02), (0, 0.02)]
    return lathe(pr, M['silver'], 64)


# ── 皮包：通用造型，不带任何标志 ──
def bag(s=1.0, mat='leather'):
    e = D.objects.new('bag', None); C.collection.objects.link(e); m = M[mat]; m2 = M['leather2'] if mat == 'leather' else M[mat]
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: t = v.co.z > 0; v.co = Vector((v.co.x * (1.34 if t else 1.62), v.co.y * (0.30 if t else 0.72), 0.5 * 1.10 + v.co.z * 1.10))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.055, segments=4, affect='EDGES', profile=0.6); me = D.meshes.new('body'); bm.to_mesh(me); bm.free(); par(link('body', me, m), e)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)            # 翻盖
    for v in bm.verts: t = v.co.z > 0; v.co = Vector((v.co.x * (1.40 if t else 1.47), (-0.17 if t else -0.268) + (v.co.y) * 0.05, 0.86 + v.co.z * 0.52))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.02, segments=3, affect='EDGES'); me = D.meshes.new('flap'); bm.to_mesh(me); bm.free(); par(link('flap', me, m), e); q = par(box(1.40, 0.42, 0.05, m, 0.02, seg=3), e); q.location = (0, 0.02, 1.115)
    q = par(box(1.56, 0.035, 0.085, m2, 0.012), e); q.location = (0, -0.325, 0.705); q.rotation_euler = (-0.19, 0, 0)
    for x in (-0.36, 0.36): q = par(box(0.13, 0.045, 0.13, M['gold'], 0.012), e); q.location = (x, -0.335, 0.705); q.rotation_euler = (-0.19, 0, 0)
    q = par(lathe([(0, 0), (0.055, 0), (0.055, 0.05), (0.035, 0.062), (0, 0.062)], M['gold'], 24), e); q.rotation_euler = (math.pi / 2 - 0.19, 0, 0); q.location = (0, -0.335, 0.705); q = par(box(0.13, 0.05, 0.15, M['gold'], 0.02, seg=3), e); q.location = (0, -0.385, 0.555)
    par(tube([(-0.038, -0.385, 0.62), (-0.038, -0.385, 0.70), (0.038, -0.385, 0.70), (0.038, -0.385, 0.62)], 0.011, M['gold']), e)
    for y, off in ((-0.215, 0), (0.17, 0.02)):                       # 两根圆提手
        pts = [(-0.36, y - 0.03, 0.98)] + [(0.36 * -math.cos(a) * (1.0), y, 1.10 + 0.50 * math.sin(a) ** 0.8) for a in np.linspace(0.12, math.pi - 0.12, 15)] + [(0.36, y - 0.03, 0.98)]; par(tube(pts, 0.036, m2, smooth=True), e)
        for x in (-0.36, 0.36): q = par(box(0.10, 0.03, 0.20, m2, 0.012), e); q.location = (x, y - 0.03, 0.99)
    for y in (-0.352, 0.352):
        for x in (-0.66, 0.66): q = par(ball(0.035, M['gold']), e); q.location = (x, y * 0.8, 0.0)
    for zz, yy in ((0.62, -0.300),):                               # 缝线
        for x in np.arange(-0.70, 0.71, 0.045): q = par(box(0.026, 0.008, 0.010, M['paper'], 0), e); q.location = (x, yy - 0.012, zz); q.rotation_euler = (-0.19, 0, 0)
    e.scale = (s,) * 3; return e


def phone(s=1.0, mat='orange'):
    """手机背面：三枚镜头，通用造型"""
    e = D.objects.new('phone', None); C.collection.objects.link(e); q = par(box(0.72, 0.085, 1.50, M[mat], 0.040, seg=5), e); q.location = (0, 0, 0.75); q = par(box(0.66, 0.02, 0.36, M[mat], 0.008, seg=3), e); q.location = (0, -0.050, 1.26)
    for x, z in ((-0.20, 1.35), (-0.20, 1.17), (-0.02, 1.26)):
        o = par(lathe([(0, 0), (0.082, 0), (0.082, 0.030), (0.070, 0.036), (0.066, 0.026), (0, 0.026)], M['iron'], 32), e); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, -0.058, z); o = par(lathe([(0, 0), (0.060, 0), (0.050, 0.010), (0, 0.014)], M['lens'], 32), e); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, -0.082, z)
    o = par(ball(0.030, M['white']), e); o.scale = (1, 0.3, 1); o.location = (0.22, -0.062, 1.34); e.scale = (s,) * 3; e.rotation_euler = (-0.10, 0, 0); return e


def stand(e, w=0.8, d=0.30):
    q = box(w, d, 0.10, M['iron'], 0.02, seg=3); q.location = (0, 0.05, 0.05); return q


def mcard(s=1.0, txt='会员卡'):
    e = D.objects.new('card', None); C.collection.objects.link(e); q = par(box(1.62, 0.030, 1.02, M['cardm'], 0.014, seg=3), e); q.location = (0, 0, 0.60); w = par(words(txt, 0.30, M['white']), e); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (-0.24, -0.022, 0.84); q = par(box(0.24, 0.02, 0.18, M['gold'], 0.01), e); q.location = (-0.56, -0.012, 0.52)
    for x in np.arange(-0.62, 0.45, 0.085): q = par(box(0.05, 0.010, 0.050, M['white'], 0), e); q.location = (x, -0.014, 0.28)
    e.scale = (s,) * 3; e.rotation_euler = (-0.14, 0, 0); return e


def bottle(s=1.0):
    """白瓷酒瓶：通用造型，标签只写一个“酒”字"""
    e = D.objects.new('bottle', None); C.collection.objects.link(e); par(lathe([(0, 0), (0.27, 0), (0.29, 0.02), (0.29, 0.86), (0.275, 0.93), (0.20, 1.02), (0.125, 1.09), (0.105, 1.16), (0.105, 1.26), (0, 1.26)], M['porc'], 64), e); q = par(lathe([(0, 0), (0.128, 0), (0.128, 0.24), (0.115, 0.26), (0, 0.26)], M['red'], 48), e); q.location = (0, 0, 1.18)
    for z, h in ((1.06, 0.03),): q = par(lathe([(0.148, 0), (0.156, 0.0), (0.156, h), (0.140, h)], M['red'], 48), e); q.location = (0, 0, z)
    for x, r in ((-0.055, 0.10), (0.050, -0.07)): q = par(box(0.055, 0.008, 0.36, M['red'], 0.002), e); q.location = (x, -0.235, 0.92); q.rotation_euler = (0.30, r, 0)
    vs, fs = [], []; n = 24                                            # 弧形标签
    for a in np.linspace(-0.95, 0.95, n): vs += [(0.2935 * math.sin(a), -0.2935 * math.cos(a), 0.22), (0.2935 * math.sin(a), -0.2935 * math.cos(a), 0.72)]
    for i in range(n - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = D.meshes.new('lab'); me.from_pydata(vs, [], fs); par(link('lab', me, M['redd']), e); w = par(words('酒', 0.36, M['goldt'], 0.004), e); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, -0.300, 0.47); e.scale = (s,) * 3; return e


def gift(s=1.0, seed=2, tagtxt='老陈'):
    """水果礼盒：打开的盒子，里面是橙子和苹果，盒身贴着标签"""
    e = D.objects.new('gift', None); C.collection.objects.link(e); W_, D_, H_ = 1.62, 1.0, 0.44; r = np.random.default_rng(seed)
    for dx, dy, dz, x, y, z in ((W_, D_, 0.04, 0, 0, 0.02), (W_, 0.04, H_, 0, -D_ / 2, H_ / 2), (W_, 0.04, H_, 0, D_ / 2, H_ / 2), (0.04, D_, H_, -W_ / 2, 0, H_ / 2), (0.04, D_, H_, W_ / 2, 0, H_ / 2)): q = par(box(dx, dy, dz, M['red'], 0.008), e); q.location = (x, y, z)
    q = par(box(W_, 0.04, D_, M['red'], 0.01), e); q.location = (0, D_ / 2 + 0.17, H_ + 0.44); q.rotation_euler = (-0.32, 0, 0); q = par(box(W_ - 0.16, 0.02, D_ - 0.16, M['paper'], 0.01), e); q.location = (0, D_ / 2 + 0.142, H_ + 0.43); q.rotation_euler = (-0.32, 0, 0)
    for j, y in enumerate((-0.29, 0.03, 0.33)):
        for i in range(5):
            x = -0.62 + i * 0.31; ap = (i + j) % 3 == 1; q = par(ball(0.165, M['apple' if ap else 'peel']), e); q.scale = (1, 1, 0.92); q.location = (x, y, 0.34 + 0.05 * (j == 1) + float(r.uniform(-.01, .01)))
            q = par(lathe([(0, 0), (0.012, 0), (0.010, 0.035), (0, 0.035)], M['wood2'], 8), e); q.location = (x, y, 0.47 + 0.05 * (j == 1))
    if tagtxt: q = par(box(0.80, 0.012, 0.34, M['paper'], 0.004), e); q.location = (0, -D_ / 2 - 0.028, H_ * 0.52); w = par(words(tagtxt, 0.27, M['ink'], 0.003), e); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, -D_ / 2 - 0.036, H_ * 0.52)
    e.scale = (s,) * 3; return e


def bed(s=1.0):
    """一张床垫"""
    e = D.objects.new('bed', None); C.collection.objects.link(e); q = par(box(1.9, 1.3, 0.34, M['bed'], 0.09, seg=5), e); q.location = (0, 0, 0.36); q = par(box(2.0, 1.4, 0.18, M['wood2'], 0.02), e); q.location = (0, 0, 0.10)
    for x in (-0.45, 0.45): q = par(box(0.72, 0.38, 0.16, M['white'], 0.075, seg=5), e); q.location = (x, 0.40, 0.60)
    e.scale = (s,) * 3; return e


# ── 灯、蜡烛、客人 ──
class Lamp:
    """吊灯 + 光柱 + 正面补光（跟着灯一起亮暗）；set(k)：亮度 0–1；width(w)：光柱收窄到几成"""
    def __init__(s, x=0, y=0, z=2.85, zh=2.46, e=900, spot=66, cone=True, cz=0.02, r=0.40, col=WARM, cord=6.0, beam=0.085, key=95, kz=-0.15, ky=-3.0, tz=0.9):
        z = z if VO else z - (2.85 - zh)      # 横版画幅矮，灯挂低一点，灯罩才在画面里
        s.o = D.objects.new('lamp', None); C.collection.objects.link(s.o); s.o.location = (x, y, z); par(lathe([(0.055, 0.30), (0.07, 0.26), (r * 0.55, 0.14), (r, -0.06), (r * 0.985, -0.065), (r * 0.52, 0.12), (0.05, 0.22)], M['iron'], 56), s.o); s.bm = glow('bulb_', (1.0, 0.80, 0.52), 24); q = par(ball(0.105, s.bm), s.o); q.location = (0, 0, 0.03); par(tube([(0, 0, 0.28), (0, 0, cord)], 0.012, M['iron']), s.o)
        s.e = e; s.spot = spot; s.l = light((0, 0, -0.02), (0, 0, -3), e, 0.10, col, 'SPOT', spot, 0.55); par(s.l, s.o); s.cone = None; s.beam = beam; s.key = key; s.kl = light((0, ky, kz), (0, 0, tz - z), key, 0.55, (1.0, 0.80, 0.56), 'SPOT', 40, 0.9, gloss=False); par(s.kl, s.o)
        if cone:                                                # 光柱：加性发光的锥面，越往下越淡
            h = z - cz; R = math.tan(math.radians(spot / 2)) * h * 0.72; m = D.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; K = nt.links.new; out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); tr = N('ShaderNodeBsdfTransparent'); ad = N('ShaderNodeAddShader'); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35; tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sx.inputs[0]); m1 = N('ShaderNodeMath'); m1.operation = 'POWER'; m1.inputs[1].default_value = 1.7; K(sx.outputs['Z'], m1.inputs[0]); inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; K(lw.outputs['Facing'], inv.inputs[1]); p2 = N('ShaderNodeMath'); p2.operation = 'POWER'; p2.inputs[1].default_value = 2.2; K(inv.outputs[0], p2.inputs[0]); m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; K(m1.outputs[0], m2.inputs[0]); K(p2.outputs[0], m2.inputs[1]); s.gain = N('ShaderNodeMath'); s.gain.operation = 'MULTIPLY'; s.gain.inputs[1].default_value = beam; K(m2.outputs[0], s.gain.inputs[0]); K(s.gain.outputs[0], em.inputs[1]); K(em.outputs[0], ad.inputs[0]); K(tr.outputs[0], ad.inputs[1]); K(ad.outputs[0], out.inputs[0])
            c = lathe([(r * 0.90, -0.05), (R, -h)], m, 72, 'beam'); par(c, s.o); c.visible_shadow = c.visible_diffuse = c.visible_glossy = False; s.cone = c
    def set(s, k, kk=None):
        s.l.data.energy = s.e * k; s.kl.data.energy = s.key * (k if kk is None else kk); setg(s.bm, 24 * k + 0.02)
        if s.cone: s.gain.inputs[1].default_value = s.beam * k
    def width(s, w):
        s.l.data.spot_size = math.radians(s.spot * w)
        if s.cone: s.cone.scale = (w, w, 1)


def candle(x, y, z=0, h=0.62, e=9):
    o = D.objects.new('cd', None); C.collection.objects.link(o); o.location = (x, y, z); par(lathe([(0, 0), (0.15, 0), (0.15, 0.02), (0.05, 0.05), (0.030, 0.12), (0.045, 0.20), (0.028, 0.30), (0.030, h * 0.74), (0.075, h * 0.78), (0.06, h * 0.82), (0, h * 0.82)], M['silver'], 32), o); q = par(lathe([(0, 0), (0.030, 0), (0.028, 0.30), (0, 0.31)], M['wax'], 20), o); q.location = (0, 0, h * 0.80)
    f = par(lathe([(0, 0), (0.014, 0.012), (0.019, 0.035), (0.012, 0.075), (0, 0.115)], M['flame'], 14), o); f.location = (0, 0, h * 0.80 + 0.315); l = light((0, 0, 0), (0, 0, -1), e, 0.05, (1.0, 0.58, 0.24), 'POINT'); par(l, o); l.location = (0, 0, h * 0.80 + 0.40); return o, l, f, e


def guest(x, y, z=0.0, s=1.0, mat='pawn'):
    """棋子一样的客人"""
    o = lathe([(0, 0), (0.36, 0), (0.37, 0.05), (0.30, 0.13), (0.24, 0.40), (0.17, 0.80), (0.145, 0.98), (0.20, 1.02), (0.20, 1.06), (0.12, 1.10), (0, 1.11)], M[mat], 40); h = par(ball(0.235, M[mat]), o); h.location = (0, 0, 1.30); o.location = (x, y, z); o.scale = (s,) * 3; return o


def plate_(x, y, r=0.30): q = lathe([(0, 0), (r * 0.6, 0), (r, 0.03), (r, 0.038), (r * 0.6, 0.012), (0, 0.012)], M['porc'], 44); q.location = (x, y, 0); return q


def room(v, spp=None, moon=1.0, fill=1.0):
    """暗房间：很淡的冷色环境光，桌子以外没入黑暗"""
    rx, ry = (760, 1352) if v else (1344, 756); s = clear(rx, ry, int(os.environ.get('SPP', spp or 16)), 4); y = s.cycles; y.sample_clamp_indirect = 2.5; y.sample_clamp_direct = 12; y.transparent_max_bounces = 8; M.clear(); mats(); s.view_settings.exposure = 0.55; w = C.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value = (0.0055, 0.0090, 0.0185, 1); w.inputs[1].default_value = 1.0
    L = dict(rim=light((-4.2, 5.0, 4.2), (0, 0, 0.6), 300 * moon, 2.2, (0.45, 0.62, 1.0), gloss=False), rim2=light((4.6, 4.0, 3.4), (0, 0, 0.6), 110 * moon, 2.0, (0.50, 0.66, 1.0), gloss=False), fill=light((0, -8, 3.0), (0, 0, 0.8), 34 * moon * fill, 4.0, (0.62, 0.74, 1.0), gloss=False)); return s, L


def tabletop(w=4.6, l=14.0, y=3.0, cloth=False, z=0.0):
    y1 = y + l / 2; l = y1 + 7.4; y = y1 - l / 2      # 桌子近端一直伸到镜头下面，不露前沿
    q = box(w, l, 0.16, M['cloth' if cloth else 'table'], 0.05, seg=4); q.location = (0, y, z - 0.08); return q


exec(compile(open(os.path.join(HERE, 'shots01.py'), encoding='utf-8').read(), 'shots01.py', 'exec'))
