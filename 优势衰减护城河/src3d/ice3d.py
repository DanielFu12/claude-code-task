"""第 20 期三维布景：一块冰 + 刻度尺（冰有多厚 = 优势有多大）。Blender 5.3 Python 模块 bpy，Cycles CPU。
PYTHONPATH 指向 bpy；python3 src3d/ice3d.py <镜头> <v|h> [起帧 止帧]；环境变量 STEP / STILL / FRAMES / FORCE / SPP。镜头表在 shots20.py。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from base3d import *
from bpy_extras.object_utils import world_to_camera_view
M = {}; AN = []


def uv(p):
    C.view_layer.update()          # 不更新的话相机矩阵还是旧的，标注点全错
    q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return round(q.x, 4), round(1 - q.y, 4)


# ── 冰：一块圆角方冰，网格逐帧按“高 / 圆角 / 化的程度”重算 ──
N1 = 22
def _cube():
    g = np.linspace(-1, 1, N1 + 1); ix = {}; V = []; F = []
    def vid(p):
        k = tuple(np.round(p, 5))
        if k not in ix: ix[k] = len(V); V.append(k)
        return ix[k]
    for ax in range(3):
        for s in (-1, 1):
            b, c = [(1, 2), (2, 0), (0, 1)][ax]
            for i in range(N1):
                for j in range(N1):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): p = [0, 0, 0]; p[ax] = s; p[b] = g[i + di]; p[c] = g[j + dj]; q.append(vid(p))
                    F.append(q if s > 0 else q[::-1])
    return np.array(V, np.float64), F
CV_, CF_ = _cube()


def _noise(p, f, seed):
    """几层正弦叠成的平滑起伏"""
    r = np.random.default_rng(seed); o = np.zeros(len(p))
    for k in range(5):
        d = r.normal(size=3); d /= np.linalg.norm(d); o += np.sin(p @ d * f * (1 + 0.55 * k) + r.uniform(0, 6.28)) / (1 + 0.6 * k)
    return o / 2.6


def ice_pts(w, d, h, rnd=0.12, wob=0.02, seed=1, foot=0.0):
    """w×d 见方、高 h；rnd 圆角半径；wob 表面起伏；foot 越大越往下塌（化）"""
    H3 = np.array([w / 2, d / 2, h / 2]); r = min(rnd, h * 0.48); u = np.sign(CV_) * (1 - (1 - np.abs(CV_)) ** 1.35); p = u * H3; q = np.clip(p, -(H3 - r), H3 - r); e = p - q; L = np.linalg.norm(e, axis=1, keepdims=True); m = np.max(np.abs(e), axis=1, keepdims=True)
    p = q + np.where(L > 1e-9, e / np.maximum(L, 1e-9) * np.where(m > 0, r * (m / np.maximum(r, 1e-9)) ** 1.0, 0), 0); n = np.where(L > 1e-9, e / np.maximum(L, 1e-9), 0)
    z01 = (p[:, 2] / h + 0.5); p[:, 2] += h / 2; k = _noise(p * [1, 1, 1.0], 3.2, seed) * 0.62 + _noise(p, 8.5, seed + 9) * 0.26; nn = CV_ / np.linalg.norm(CV_, axis=1, keepdims=True)
    p += nn * (wob * k * np.minimum(1, z01 * 4 + 0.05))[:, None]; s = 1 + foot * (1 - z01) ** 2 * 0.22 - foot * z01 ** 2 * 0.10; p[:, 0] *= s; p[:, 1] *= s; p[:, 2] = np.maximum(p[:, 2], 0.004)
    q_ = min(0.96, 0.12 + 1.5 * max(0, rnd - 0.13) + 0.55 * max(0, 1 - h / 0.5)); X, Y = p[:, 0] / (w / 2), p[:, 1] / (d / 2); p[:, 0] = p[:, 0] * np.sqrt(np.maximum(0.2, 1 - q_ * np.minimum(1, Y * Y) / 2)); p[:, 1] = p[:, 1] * np.sqrt(np.maximum(0.2, 1 - q_ * np.minimum(1, X * X) / 2)); return p


def ice_mat(name='ice', tint=(0.80, 0.93, 1.0), glow=0.0, gcol=(1.0, 0.72, 0.30)):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.29; b.inputs['Roughness'].default_value = 0.035
    tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 5; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.10; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    # 表面有的地方清透、有的地方起霜；棱角处更白
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.7; n2.inputs['Detail'].default_value = 8; n2.inputs['Roughness'].default_value = 0.65; nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .47; e[0].color = (0.03,) * 3 + (1,); e[1].position = .72; e[1].color = (0.42,) * 3 + (1,); nt.links.new(n2.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.22; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; nt.links.new(lw.outputs['Facing'], pw.inputs[0]); ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 0.42; nt.links.new(pw.outputs[0], ml.inputs[0])
    df = N('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0.85, 0.95, 1, 1); ms = N('ShaderNodeMixShader'); nt.links.new(ml.outputs[0], ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(df.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    if glow: b.inputs['Emission Color'].default_value = (*gcol, 1); b.inputs['Emission Strength'].default_value = glow
    return m


def frost_mat(name='frost', col=(0.86, 0.95, 1.0), dens=0.55, emit=0.0, scale=3.0):
    """冰里的白雾 / 裂面：有噪声的半透明白"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.6; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = 0.72; r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.46; e[0].color = (0, 0, 0, 1); e[1].position = 0.78; e[1].color = (dens,) * 3 + (1,)
    nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha']); return m


class Ice:
    """一块冰：外形网格 + 里面的裂面、气泡、（可选）年层。set(h, …) 逐帧改"""
    def __init__(s, w, d, h0, at=(0, 0, 0), seed=1, mat=None, layers=0, crack=5, bub=90, core=True):
        s.w, s.d, s.h0, s.seed, s.at = w, d, h0, seed, at; s.root = D.objects.new('R', None); C.collection.objects.link(s.root); s.root.location = at; me = D.meshes.new('ice'); me.from_pydata(ice_pts(w, d, h0).tolist(), [], CF_); s.me = me; s.o = par(link('ice', me, mat or M['ice']), s.root); s.inn = D.objects.new('In', None); C.collection.objects.link(s.inn); s.inn.parent = s.root
        r = random.Random(seed * 7 + 3); s.lay = []
        for i in range(crack):      # 斜裂面
            q = _sheet(w * r.uniform(0.25, 0.55), h0 * r.uniform(0.25, 0.5), M['frost'], seed * 31 + i); par(q, s.inn); q.location = (r.uniform(-.26, .26) * w, r.uniform(-.22, .22) * d, h0 * r.uniform(0.3, 0.68)); q.rotation_euler = (r.uniform(0.9, 1.9), r.uniform(-0.5, 0.5), r.uniform(-0.9, 0.9))
        if core:
            for i in range(3): q = _sheet(w * 0.74, d * 0.70, M['core'], seed * 53 + i); par(q, s.inn); q.location = (0, 0, h0 * (0.36 + 0.10 * i)); q.rotation_euler = (r.uniform(-.06, .06), r.uniform(-.06, .06), i)
        bm = bmesh.new()
        for i in range(bub):
            z = r.random(); x, y = r.gauss(0, .17) * w, r.gauss(0, .17) * d; rr = r.uniform(0.004, 0.013) * (1.6 if r.random() < .12 else 1); g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr); [setattr(v, 'co', v.co * 1 + Vector((x, y, h0 * (0.12 + 0.76 * z)))) for v in g['verts']]
        me2 = D.meshes.new('bub'); bm.to_mesh(me2); bm.free(); par(link('bub', me2, M['bub']), s.inn)
        for i in range(layers):      # 年层：贴着侧面一圈白线 + 里面一层薄霜
            c_ = []; r_ = 0.16; W2, D2 = w / 2 * 1.004, d / 2 * 1.004
            for sx_, sy_, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)): c_ += [(sx_ * (W2 - r_) + r_ * math.cos(math.radians(a0 + a)), sy_ * (D2 - r_) + r_ * math.sin(math.radians(a0 + a)), 0) for a in range(0, 91, 15)]
            o_ = np.array([_noise(np.array([p]) * 3, 3.0, seed * 5 + i)[0] for p in c_]) * 0.010; c_ = [(x, y, z + k) for (x, y, z), k in zip(c_, o_)]
            q = tube(c_ + [c_[0]], 0.0085, M['ring']); par(q, s.root); q.hide_render = True; q2 = par(_sheet(w * 0.90, d * 0.90, M['year'], seed * 11 + i, wob=0.012), q); s.lay.append(q)
        s.h = h0

    def set(s, h, rnd=0.13, wob=0.03, foot=0.0, sx=1.0, sy=None, lay=None):
        s.h = h; p = ice_pts(s.w * sx, s.d * (sy or sx), max(h, 0.012), rnd, wob * min(1, h * 1.5 + .2), s.seed, foot); s.me.vertices.foreach_set('co', p.astype(np.float32).ravel()); s.me.update(); s.o.hide_render = h < 0.015
        k = h / s.h0; s.inn.scale = (sx * (1 - 0.12 * foot), (sy or sx) * (1 - 0.12 * foot), k * 0.97)
        for q in s.inn.children: q.hide_render = h < 0.05
        for i, q in enumerate(s.lay):
            z = (lay or [])[i] if lay and i < len(lay) else None; q.hide_render = z is None or z > h - 0.02; q.children[0].hide_render = q.hide_render
            if z is not None: q.location.z = z
        return s


def _sheet(w, h, mat, seed, wob=0.05, n=14):
    vs = []; fs = []; P_ = np.array([[(i / n - .5), (j / n - .5), 0] for j in range(n + 1) for i in range(n + 1)]); z = _noise(P_ * 2.2, 3.0, seed) * wob
    for (x, y, _), q in zip(P_, z): vs.append((x * w, y * h, q))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = D.meshes.new('sh'); me.from_pydata(vs, [], fs); return link('sh', me, mat)


class Pool:
    """化出来的水：贴地的一摊，r 逐帧变大"""
    def __init__(s, at=(0, 0, 0), seed=3, asp=0.72):
        n = 72; s.n = n; s.asp = asp; a = np.linspace(0, 2 * np.pi, n, endpoint=False); s.a = a; s.k = 1 + 0.10 * np.sin(2 * a + seed) + 0.07 * np.sin(3 * a + seed * 2.1) + 0.035 * np.sin(5 * a + seed * 3.3); vs = [(0, 0, 0.016)] + [(0, 0, 0)] * (3 * n); fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for q in range(2): fs += [(1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + (i + 1) % n, 1 + q * n + (i + 1) % n) for i in range(n)]
        s.me = D.meshes.new('pool'); s.me.from_pydata(vs, [], fs); s.o = link('pool', s.me, M['water']); s.o.location = at; s.set(0)

    def set(s, r):
        s.o.hide_render = r < 0.05; e = s.k * r; pts = [[0, 0, 0.016]]
        for q, z in ((1 - 0.10 / max(r, .11), 0.016), (1 - 0.035 / max(r, .11), 0.011), (1.0, 0.0005)): pts += [[x, y, z] for x, y in zip(np.cos(s.a) * e * q, np.sin(s.a) * e * q * s.asp)]
        s.me.vertices.foreach_set('co', np.array(pts, np.float32).ravel()); s.me.update()


class Ruler:
    """立着的刻度尺；指针停在冰面高度"""
    def __init__(s, at, top=2.2, w=0.30, arm=0.5, side=-1):
        s.at = at; s.root = D.objects.new('Ru', None); C.collection.objects.link(s.root); s.root.location = at; b = par(box(w, 0.045, top + 0.10, M['ruler'], 0.012), s.root); b.location = (0, 0, (top + 0.10) / 2); f = par(box(w + 0.22, 0.26, 0.05, M['brass'], 0.015), s.root); f.location = (0, 0.02, 0.025); n = int(round(top / 0.05))
        for i in range(1, n + 1):
            L_ = w * (0.62 if i % 10 == 0 else 0.42 if i % 5 == 0 else 0.24); q = par(box(L_, 0.004, 0.012 if i % 5 == 0 else 0.007, M['tick'], 0), s.root); q.location = (-side * -(w / 2 - L_ / 2 - 0.012) if side < 0 else (w / 2 - L_ / 2 - 0.012), -0.025, i * 0.05)
            if side < 0: q.location.x = -(w / 2 - L_ / 2 - 0.012)
            if i % 10 == 0: t = par(words(str(i // 5), 0.15, M['tick'], 0.001), s.root); t.rotation_euler = (math.pi / 2, 0, 0); t.location = (w * 0.27 * (-side), -0.027, i * 0.05 + 0.062)
        s.p = par(box(arm, 0.03, 0.026, M['gold'], 0.006), s.root); s.arm = arm; s.side = side; s.k = par(box(w + 0.05, 0.09, 0.075, M['gold'], 0.02), s.root); s.set(1.0)

    def set(s, h): s.p.location = (s.side * (s.arm / 2 + 0.10), -0.03, h + 0.013); s.k.location = (0, -0.005, h + 0.013)


def mats():
    M['ice'] = ice_mat(); M['frost'] = frost_mat(dens=0.70, scale=2.2); M['core'] = frost_mat('core', dens=0.34, scale=2.4); M['year'] = frost_mat('year', (0.92, 0.98, 1.0), 0.85, 0.05, 5.0); M['ring'] = flat('ring', (0.90, 0.97, 1.0), 0.5, 0.55); M['bub'] = flat('bub', (0.92, 0.97, 1.0), 0.25, 0.10, spec=0.8)
    m = D.materials.new('water'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.85, 0.95, 1, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = 0.0; M['water'] = m
    M['ruler'] = flat('ruler', (0.80, 0.74, 0.60), 0.45, 0.0); M['tick'] = flat('tick', (0.02, 0.022, 0.03), 0.6); M['brass'] = flat('brass', (0.62, 0.42, 0.16), 0.28, metallic=1.0); M['gold'] = flat('gold', (1.0, 0.62, 0.16), 0.3, 1.6); M['coin'] = flat('coin', (1.0, 0.62, 0.16), 0.30, 0.42, metallic=0.8); M['steel'] = flat('steel', (0.55, 0.58, 0.63), 0.24, metallic=1.0); M['dark'] = flat('dark', (0.03, 0.036, 0.05), 0.4); M['red'] = flat('red', (0.75, 0.07, 0.05), 0.35, 0.35)
    # 湿石板台面
    m = D.materials.new('slab'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .35; e[0].color = (0.006, 0.010, 0.020, 1); e[1].position = .75; e[1].color = (0.020, 0.030, 0.052, 1); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    r2 = N('ShaderNodeValToRGB'); e = r2.color_ramp.elements; e[0].position = .30; e[0].color = (0.10,) * 3 + (1,); e[1].position = .80; e[1].color = (0.34,) * 3 + (1,); nt.links.new(n.outputs[0], r2.inputs[0]); nt.links.new(r2.outputs[0], b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = 0.42
    cd = N('ShaderNodeCameraData'); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 8.5; mr.inputs['From Max'].default_value = 17.0; mr.interpolation_type = 'SMOOTHSTEP'; nt.links.new(cd.outputs['View Distance'], mr.inputs['Value']); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*BG, 1); ms = N('ShaderNodeMixShader'); nt.links.new(mr.outputs[0], ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); lp = N('ShaderNodeLightPath'); m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(mr.outputs[0], m2.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], m2.inputs[1]); nt.links.new(m2.outputs[0], ms.inputs[0]); nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface']); M['slab'] = m


def stage(v, spp=None, warm=0.0):
    rx, ry = (760, 1352) if v else (1344, 756); s = clear(rx, ry, int(os.environ.get('SPP', spp or 24)), 8); y = s.cycles; y.max_bounces = 7; y.transmission_bounces = 7; y.glossy_bounces = 3; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 3.0; y.sample_clamp_direct = 12; M.clear(); mats()
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 10, 0)); C.object.data.materials.append(M['slab'])
    # 环境光：贴着地平线一圈冷光（只给冰和反光看，镜头直接看到的是暗底），冰才有通透的层次
    w = C.scene.world; nt = w.node_tree; N = nt.nodes.new; bg = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.004, 0.008, 0.018, 1); e[1].position = 1.0; e[1].color = (0.010, 0.020, 0.045, 1)
    for q, c in ((0.50, (0.10, 0.22, 0.42)), (0.545, (0.42, 0.72, 1.00)), (0.60, (0.16, 0.34, 0.62)), (0.70, (0.022, 0.05, 0.10))): z = e.new(q); z.color = (*c, 1)
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1; nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], r.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; lp = N('ShaderNodeLightPath')
    # 前半圈（镜头这边）压暗，只留背后那一片
    y1 = N('ShaderNodeMapRange'); y1.inputs['From Min'].default_value = -0.25; y1.inputs['From Max'].default_value = 0.75; y1.inputs['To Min'].default_value = 0.10; nt.links.new(sx.outputs['Y'], y1.inputs['Value']); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Factor']); nt.links.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*BG, 1); nt.links.new(mx.outputs[2], bg.inputs[0]); st = N('ShaderNodeMix'); st.data_type = 'FLOAT'; nt.links.new(lp.outputs['Is Camera Ray'], st.inputs['Factor']); ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 1.25; nt.links.new(y1.outputs[0], ml.inputs[0]); nt.links.new(ml.outputs[0], st.inputs[2]); st.inputs[3].default_value = 1.0; nt.links.new(st.outputs[0], bg.inputs[1])
    L = {}
    for x, y, z, e_, sx_, sy_ in ((-1.3, 3.0, 1.5, 34, 0.5, 2.6), (1.5, 3.2, 1.7, 26, 0.35, 2.4), (0.1, 3.6, 0.55, 26, 3.2, 0.22)):      # 只有透过冰才看得见的灯条：冰里的亮线
        l_ = light((x, y, z), (0, 0, 0.7), e_, sx_, (0.66, 0.86, 1.0), gloss=False); l_.data.shape = 'RECTANGLE'; l_.data.size_y = sy_; l_.visible_camera = False
    L['rim'] = light((-3.0, 1.8, 2.4), (0, 0, 0.7), 110, 0.8, (0.62, 0.82, 1.0), gloss=False); L['key'] = light((2.6, -3.2, 4.2), (0, 0, 0.6), 110, 1.6, (1.0, 0.90, 0.78), gloss=False); L['top'] = light((0, 0.6, 5.0), (0, 0, 0), 80, 1.2, (0.75, 0.88, 1.0), gloss=False); L['warm'] = light((2.8, 2.0, 1.0), (0, 0, 0.6), 40, 0.8, (1.0, 0.62, 0.30), gloss=False)
    return s, L


CAMV = ((0.9, -6.6, 3.3), (0.16, 0, 0.72), 58); CAMH = ((0.9, -7.0, 2.9), (0.30, 0, 0.70), 50)
def cam(v, V=None, H_=None):
    q = (V or CAMV) if v else (H_ or CAMH); return camera(q[0], q[1], q[2])


exec(compile(open(os.path.join(HERE, 'shots20.py'), encoding='utf-8').read(), 'shots20.py', 'exec'))
if __name__ == '__main__' and sys.argv[1] == 'pts':      # 只算标注点，不渲染：work/r3pts.json
    out = {}
    for nm in SH:
        for o in 'vh': PTS.clear(); SH[nm](o == 'v'); out[nm + '_' + o] = dict(PTS)
    json.dump(out, open(os.path.join(WORK, 'r3pts.json'), 'w'), indent=1); print('pts ok'); sys.exit()
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; PTS.clear(); A, dur, an = SH[nm](o == 'v'); n = max(1, int(round(dur * FPS))); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 3 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    for f in ([int(float(x[1:]) / 100 * (n - 1)) if x[0] == 'p' else int(float(x) * FPS) for x in st.split(',')] if st else [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(f0, min(f1, n), step)):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        an(f / FPS); C.view_layer.update(); shoot(p)
    print('ok', nm, o, f0, f1, flush=True)
