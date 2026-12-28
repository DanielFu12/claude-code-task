"""第 21 期三维布景：一座石拱。石头 = 一条条优势；石缝里的光 = 互相帮忙；木架 = 补贴、别人的钱；脚下的地 = 客人想要什么。
Blender 5.3 Python 模块 bpy，Cycles CPU。PYTHONPATH 指向 bpy；python3 src3d/arch3d.py <镜头> <v|h> [起帧 止帧]；环境变量 STEP / STILL / FRAMES / FORCE / SPP。镜头表在 shots21.py。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from base3d import *
from bpy_extras.object_utils import world_to_camera_view
M = {}; OR = (1.0, 0.36, 0.045)          # 石缝里的光：深一点的橙，提亮后才是金色


def uv(p):
    C.view_layer.update()          # 不更新的话相机矩阵还是旧的，标注点全错
    q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return round(q.x, 4), round(1 - q.y, 4)


# ── 材质 ──
def stone_mat(name='stone', a=(0.235, 0.190, 0.145), b=(0.47, 0.395, 0.305), bump=0.62, gold=0.0):
    """花岗岩：大块明暗 + 细颗粒 + 凿痕；每块石头颜色略有不同"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); oi = N('ShaderNodeObjectInfo')
    off = N('ShaderNodeVectorMath'); off.operation = 'ADD'; sc = N('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 37.0; L(oi.outputs['Random'], sc.inputs[0]); L(tc.outputs['Object'], off.inputs[0]); L(sc.outputs[0], off.inputs[1])
    def noise(s, d, r=0.55): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; L(off.outputs[0], n.inputs['Vector']); return n
    n1, n2, n3 = noise(2.6, 5), noise(24, 4, 0.7), noise(7.5, 6, 0.65); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.32; e[0].color = (*a, 1); e[1].position = 0.70; e[1].color = (*b, 1); L(n1.outputs[0], r.inputs[0])
    sp = N('ShaderNodeValToRGB'); e = sp.color_ramp.elements; e[0].position = 0.40; e[0].color = (0.45, 0.43, 0.42, 1); e[1].position = 0.60; e[1].color = (1.18, 1.14, 1.08, 1); L(n2.outputs[0], sp.inputs[0]); mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 0.85; L(r.outputs[0], mu.inputs[6]); L(sp.outputs[0], mu.inputs[7])
    hv = N('ShaderNodeHueSaturation'); mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.72; mr.inputs['To Max'].default_value = 1.22; L(oi.outputs['Random'], mr.inputs['Value']); L(mr.outputs[0], hv.inputs['Value']); L(mu.outputs[2], hv.inputs['Color']); L(hv.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.80; p.inputs['Specular IOR Level'].default_value = 0.30; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.035; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.30; L(n2.outputs[0], ad.inputs[0]); L(n3.outputs[0], ad.inputs[2]); L(ad.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal'])
    if gold: p.inputs['Emission Color'].default_value = (1.0, 0.55, 0.15, 1); p.inputs['Emission Strength'].default_value = gold
    return m


def glow(name, col=OR, e=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.02, 0.015, 0.01, 1); b.inputs['Roughness'].default_value = 0.8; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e; return m
def setg(m, e, col=None):
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = e
    if col: b.inputs['Emission Color'].default_value = (*col, 1)


def ground_mat():
    m = D.materials.new('slab'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; K = nt.links.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 7; K(tc.outputs['Object'], n.inputs['Vector']); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .35; e[0].color = (0.012, 0.014, 0.022, 1); e[1].position = .75; e[1].color = (0.040, 0.042, 0.055, 1); K(n.outputs[0], r.inputs[0]); K(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.42; b.inputs['Specular IOR Level'].default_value = 0.35; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.03; n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 5; K(tc.outputs['Object'], n2.inputs['Vector']); K(n2.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    cd = N('ShaderNodeCameraData'); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 8.5; mr.inputs['From Max'].default_value = 17.0; mr.interpolation_type = 'SMOOTHSTEP'; K(cd.outputs['View Distance'], mr.inputs['Value']); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*BG, 1); ms = N('ShaderNodeMixShader'); lp = N('ShaderNodeLightPath'); m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    K(mr.outputs[0], m2.inputs[0]); K(lp.outputs['Is Camera Ray'], m2.inputs[1]); K(m2.outputs[0], ms.inputs[0]); K(b.outputs[0], ms.inputs[1]); K(em.outputs[0], ms.inputs[2]); K(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m


def mats():
    M['stone'] = stone_mat(); M['pier'] = stone_mat('pier', (0.13, 0.115, 0.10), (0.33, 0.29, 0.24), 0.6); M['keyst'] = stone_mat('keyst', (0.42, 0.25, 0.07), (0.92, 0.60, 0.20), 0.5, 0.10)
    M['wood'] = wood('wood', (0.42, 0.24, 0.11), (0.16, 0.08, 0.035), 0.55, (0.6, 5, 5)); M['iron'] = flat('iron', (0.34, 0.36, 0.40), 0.42, metallic=0.75); M['gold'] = flat('gold', (1.0, 0.60, 0.16), 0.3, 1.8); M['slab'] = ground_mat(); M['man'] = flat('man', (0.05, 0.055, 0.07), 0.6); M['pawn'] = flat('pawn', (1.0, 0.66, 0.30), 0.45, 0.9)


def stage(v, spp=None, dawn=0.0, plane=True):
    rx, ry = (760, 1352) if v else (1344, 756); s = clear(rx, ry, int(os.environ.get('SPP', spp or 24)), 3); y = s.cycles; y.sample_clamp_indirect = 3.0; y.sample_clamp_direct = 14; M.clear(); mats()
    G = None
    if plane: bpy.ops.mesh.primitive_plane_add(size=70, location=(0, 12, 0)); G = C.object; G.data.materials.append(M['slab'])
    w = C.scene.world; nt = w.node_tree; N = nt.nodes.new; K = nt.links.new; bg = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sx.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; r.color_ramp.interpolation = 'EASE'
    e[0].position = 0.0; e[0].color = (*BG, 1); e[1].position = 1.0; e[1].color = (0.010, 0.017, 0.034, 1)
    k = dawn; mix = lambda a, b: tuple(a[i] * (1 - k) + b[i] * k for i in range(3))
    for q, c in ((0.500, mix(BG, (0.95, 0.46, 0.16))), (0.545, mix((0.014, 0.022, 0.044), (0.62, 0.30, 0.17))), (0.62, mix((0.013, 0.021, 0.042), (0.13, 0.13, 0.20))), (0.74, mix((0.011, 0.018, 0.036), (0.028, 0.050, 0.10)))): z = e.new(q); z.color = (*c, 1)
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1; K(sx.outputs['Z'], mr.inputs['Value']); K(mr.outputs[0], r.inputs[0]); K(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    L = dict(key=light((3.2, -4.0, 4.6), (0, 0, 0.9), 330, 1.8, (1.0, 0.86, 0.70), gloss=False), rim=light((-3.6, 2.6, 3.0), (0, 0, 0.9), 260, 1.0, (0.55, 0.74, 1.0), gloss=False), top=light((0.3, 1.4, 5.2), (0, 0, 0.8), 130, 1.4, (0.86, 0.90, 1.0), gloss=False), fill=light((-3.8, -4.5, 1.6), (0, 0, 0.8), 45, 2.4, (0.55, 0.70, 1.0), gloss=False)); return s, L, G


CAMV = ((1.5, -9.4, 2.75), (0.0, 0, 0.90), 90); CAMH = ((1.6, -9.4, 2.5), (0.0, 0, 1.02), 58)
def cam(v, V=None, H_=None):
    q = (V or CAMV) if v else (H_ or CAMH); return camera(q[0], q[1], q[2])


# ── 石拱 ──
def wedge(r, R, a, b, d, mat, seed=0, bev=0.030, k=5, name='st'):
    """拱石：内径 r、外径 R、角度 a→b（弧度，0 = 正右，π = 正左），厚 d。原点放在自己的重心"""
    rd = random.Random(seed); bm = bmesh.new(); f0 = []; f1 = []; j = lambda q: rd.uniform(-q, q); dr, dR = j(0.012), j(0.030); y0 = -d / 2 + j(0.02); y1 = d / 2 + j(0.02)
    pro = [(r + dr, a + (b - a) * i / k) for i in range(k + 1)] + [(R + dR, b + (a - b) * i / k) for i in range(k + 1)]
    xs = [(q * math.cos(t), q * math.sin(t)) for q, t in pro]; m = (a + b) / 2; c = ((r + R) / 2 * math.cos(m), (r + R) / 2 * math.sin(m))
    for x, z in xs: f0.append(bm.verts.new((x - c[0], y0, z - c[1]))); f1.append(bm.verts.new((x - c[0], y1, z - c[1])))
    n = len(xs); bm.faces.new(f0); bm.faces.new(f1[::-1])
    for i in range(n): q = (i + 1) % n; bm.faces.new((f0[q], f0[i], f1[i], f1[q]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    E = [e for e in bm.edges if e.calc_face_angle(0) > 0.6]; bmesh.ops.bevel(bm, geom=E, offset=bev, segments=3, affect='EDGES', profile=0.6)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(name, me, mat, False); o.location = (c[0], 0, c[1]); return o


class Arch:
    """n 块拱石 + 两个桥墩。s.st[i]：从右脚数到左脚；s.J[i]：第 i 与 i+1 块之间的石缝（J[-1] 之外，另有两脚 F[0]、F[1]）"""
    def __init__(s, n=9, r=0.86, R=1.36, d=0.86, h0=0.62, at=(0, 0, 0), piers=True, seed=3, gap=0.010, key=None, base=True, mat=None, lit=True):
        s.n, s.r, s.R, s.d, s.h0, s.at, s.gap = n, r, R, d, h0, Vector(at), gap; s.root = D.objects.new('Arch', None); C.collection.objects.link(s.root); s.root.location = at; s.st = []; s.J = []; s.ang = [math.pi * i / n for i in range(n + 1)]; s.rest = []
        for i in range(n):
            o = par(wedge(r, R, s.ang[i] + gap / 2, s.ang[i + 1] - gap / 2, d, M['keyst'] if i == key else (mat or M['stone']), seed * 100 + i), s.root); o.location = (o.location[0], 0, o.location[2] + h0); s.st.append(o); s.rest.append(o.location.copy())
        s.pier = []; w = R - r
        if piers:
            for sg in (1, -1):
                for q, (hh, ww) in enumerate(((h0 * 0.52, w + 0.20), (h0 * 0.48, w + 0.05))): o = par(box(ww, d + 0.14 - 0.10 * q, hh - 0.008, M['pier'], 0.028, seg=3), s.root); o.location = (sg * (r + R) / 2, 0, hh / 2 + (0 if q == 0 else h0 * 0.52)); s.pier.append(o)
        s.jm = []
        if lit:
            for i in range(n + 1):
                m = glow('j%d' % i); a = s.ang[i]; o = par(box(R - r - 0.035, d - 0.035, 0.012 + r * gap * 0.6, m, 0), s.root); o.rotation_euler = (0, -a, 0); o.location = ((r + R) / 2 * math.cos(a), 0, (r + R) / 2 * math.sin(a) + h0); s.J.append(o); s.jm.append(m)
        s.bm = None
        if base and lit: s.bm = glow('bs'); o = par(box(2 * R + 0.5, 0.030, 0.006, s.bm, 0), s.root); o.location = (0, -d / 2 - 0.17, 0.003); s.bl = o
    def P(s, i, k=0.5, y=-1):          # 第 i 块（可取小数）中心（k=0 内沿，1 外沿）的世界坐标
        a = math.pi * (i + 0.5) / s.n; q = s.r + (s.R - s.r) * k; return s.at + Vector((q * math.cos(a), y * s.d / 2, s.h0 + q * math.sin(a)))
    def pulse(s, u, amp=6.5, base=0.9, w=0.085, back=True, col=OR):
        """光沿石拱走一圈：u∈[0,1)，0 = 右脚，≈0.7 = 左脚，之后从地上那条线回到右脚"""
        f = 0.72 if back else 1.0
        for i, m in enumerate(s.jm): x = i / s.n * f; q = min(abs(u - x), abs(u - x - 1), abs(u - x + 1)); setg(m, base + amp * math.exp(-(q / w) ** 2), col)
        if s.bm: q = min(abs(u - 0.86), abs(u + 0.14)); setg(s.bm, base * 0.7 + amp * 0.35 * math.exp(-(q / 0.10) ** 2), col)
    def lit(s, e, col=OR, base=None):
        for m in s.jm: setg(m, e, col)
        if s.bm: setg(s.bm, e * 0.5 if base is None else base, col)


class Runner:
    """沿石拱跑的光点（带一盏小灯，照亮身边的石头）"""
    def __init__(s, A, e=16, r=0.050): s.A = A; s.b = ball(r, flat('run', (1.0, 0.46, 0.10), 0.5, 9)); s.l = light((0, 0, 0), (0, 0, 1), e, 0.10, (1.0, 0.62, 0.26), 'POINT', gloss=False); s.e = e
    def pos(s, u):
        A = s.A; R = A.R + 0.10; f = 0.72; y = -A.d / 2 - 0.02
        if u < f: a = math.pi * u / f; hh = A.h0; return A.at + Vector((R * math.cos(a), y, hh + R * math.sin(a)))
        k = (u - f) / (1 - f); L_ = A.h0; T = 2 * R + 2 * L_; x = k * T; y2 = y - 0.17
        if x < L_: return A.at + Vector((-R, y + (y2 - y) * x / L_, L_ - x + 0.05 * x / L_))
        if x > T - L_: q = (T - x) / L_; return A.at + Vector((R, y + (y2 - y) * q, L_ * (1 - q) + 0.05 * q))
        return A.at + Vector((-R + (x - L_), y2, 0.05))
    def set(s, u, on=1.0): p = s.pos(u % 1); s.b.location = p; s.l.location = p + Vector((0, -0.10, 0)); s.l.data.energy = s.e * on; s.b.hide_render = on < 0.05; s.b.scale = (max(0.05, on),) * 3


class Center:
    """木架（拱架）：前后两榀弧形木肋 + 横档 + 立柱"""
    def __init__(s, A, k=9, sag=0.0):
        s.A = A; s.root = D.objects.new('Ce', None); C.collection.objects.link(s.root); s.root.location = A.at; r = A.r - 0.075; W_ = M['wood']; s.sl = []; s.leg = []; s.rib = []
        for y in (-A.d * 0.34, A.d * 0.34):
            for i in range(k): a0, a1 = math.pi * i / k, math.pi * (i + 1) / k; am = (a0 + a1) / 2; o = par(box(2 * r * math.sin(math.pi / k / 2) + 0.02, 0.07, 0.12, W_, 0.008), s.root); o.location = ((r - 0.05) * math.cos(am), y, A.h0 + (r - 0.05) * math.sin(am)); o.rotation_euler = (0, math.pi / 2 - am, 0); s.rib.append(o)
            o = par(box(2 * r - 0.04, 0.07, 0.10, W_, 0.008), s.root); o.location = (0, y, A.h0 + 0.02); s.rib.append(o)
            for x in (-0.45, 0, 0.45): z1 = math.sqrt(max(0, (r - 0.10) ** 2 - x * x)); o = par(box(0.07, 0.06, z1, W_, 0.008), s.root); o.location = (x, y, A.h0 + z1 / 2); s.rib.append(o)
            for x in (-r + 0.10, 0, r - 0.10): o = par(box(0.09, 0.09, A.h0 - 0.02, W_, 0.008), s.root); o.location = (x, y, (A.h0 - 0.02) / 2); s.leg.append(o)
        m = 15
        for i in range(m): a = math.pi * (i + 0.5) / m; o = par(box(0.09, A.d * 0.96, 0.035, W_, 0.006), s.root); q = r + 0.030; o.location = (q * math.cos(a), 0, A.h0 + q * math.sin(a)); o.rotation_euler = (0, math.pi / 2 - a, 0); s.sl.append(o)
        s.all = s.sl + s.leg + s.rib


# ── 刚体：先整段算好每一帧的位置，再逐帧渲染（可慢放） ──
def simulate(act, pas, n, sub=12, it=30, mass=40.0, fr=0.75, kick=None, hold=None, solo=()):
    """act：会动的；pas：不动的。hold[o]=第几帧起放开。返回 {o: [(loc, quat)…]}（世界坐标）"""
    s = C.scene; bpy.ops.rigidbody.world_add() if s.rigidbody_world is None else None; rw = s.rigidbody_world; rw.substeps_per_frame = sub; rw.solver_iterations = it; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = n + 2; s.frame_start = 1; s.frame_end = n + 2; C.view_layer.update()
    for o, tp in [(o, 'ACTIVE') for o in act] + [(o, 'PASSIVE') for o in pas]:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; C.view_layer.objects.active = o; [q.select_set(False) for q in C.selected_objects]; o.select_set(True); bpy.ops.rigidbody.object_add(type=tp); b = o.rigid_body; b.collision_shape = 'CONVEX_HULL' if tp == 'ACTIVE' else 'BOX'; b.friction = fr; b.restitution = 0.05; b.mass = mass; b.collision_margin = 0.004; b.linear_damping = 0.06; b.angular_damping = 0.12
        gi = {q: k for k, q in enumerate(solo)}          # solo：彼此不碰撞（木架各部件本来就互相插着，互相碰会炸开）
        b.collision_collections = [True] * 20 if tp == 'PASSIVE' else [k == 1 + gi[o] % 19 for k in range(20)] if o in gi else [k == 0 for k in range(20)]
        if tp == 'ACTIVE' and hold and o in hold: b.kinematic = True; b.keyframe_insert('kinematic', frame=1); b.kinematic = False; b.keyframe_insert('kinematic', frame=hold[o])
    if kick:
        for o, fr0, dl, dr in kick:
            L0 = o.location.copy(); R0 = o.rotation_euler.copy(); b = o.rigid_body; b.kinematic = True; b.keyframe_insert('kinematic', frame=1); o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1); o.keyframe_insert('location', frame=fr0[0]); o.keyframe_insert('rotation_euler', frame=fr0[0]); o.location = L0 + Vector(dl); o.rotation_euler = [R0[i] + dr[i] for i in range(3)]; o.keyframe_insert('location', frame=fr0[1]); o.keyframe_insert('rotation_euler', frame=fr0[1]); b.kinematic = False; b.keyframe_insert('kinematic', frame=fr0[1])
    out = {o: [] for o in act}
    for f in range(1, n + 1):
        s.frame_set(f); dg = C.evaluated_depsgraph_get()
        for o in act: m = o.evaluated_get(dg).matrix_world; out[o].append((m.to_translation().copy(), m.to_quaternion().copy()))
    for o in act + pas:
        o.animation_data_clear(); mw = o.matrix_world.copy(); C.view_layer.objects.active = o; [q.select_set(False) for q in C.selected_objects]; o.select_set(True); bpy.ops.rigidbody.object_remove(); o.matrix_world = mw
    s.frame_set(1); return out


def play(S, x):
    """把算好的第 x 帧（可取小数）摆出来"""
    for o, T in S.items():
        i = int(cl(x, 0, len(T) - 1)); j = min(i + 1, len(T) - 1); w = cl(x, 0, len(T) - 1) - i; o.rotation_mode = 'QUATERNION'; o.location = T[i][0].lerp(T[j][0], w); o.rotation_quaternion = T[i][1].slerp(T[j][1], w)


exec(compile(open(os.path.join(HERE, 'shots21.py'), encoding='utf-8').read(), 'shots21.py', 'exec'))
if __name__ == '__main__' and sys.argv[1] == 'pts':      # 只算标注点，不渲染：work/r3pts.json
    out = {}
    for nm in (sys.argv[2].split(',') if len(sys.argv) > 2 else SH):
        for o in 'vh': PTS.clear(); os.environ['PTSONLY'] = '1'; SH[nm](o == 'v'); out[nm + '_' + o] = dict(PTS)
    p = os.path.join(WORK, 'r3pts.json'); q = json.load(open(p)) if os.path.exists(p) else {}; q.update(out); json.dump(q, open(p, 'w'), indent=1); print('pts ok'); sys.exit()
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; PTS.clear(); A, dur, an = SH[nm](o == 'v'); n = max(1, int(round(dur * FPS))); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 3 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    for f in ([int(float(x[1:]) / 100 * (n - 1)) if x[0] == 'p' else int(float(x) * FPS) for x in st.split(',')] if st else [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(f0, min(f1, n), step)):
        p = os.path.join(out, '%05d.jpg' % f)
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        an(f / FPS); C.view_layer.update(); shoot(p)
    print('ok', nm, o, f0, f1, flush=True)
