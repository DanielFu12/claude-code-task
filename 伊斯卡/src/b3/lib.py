"""三维示意动画的公用件（Blender 的 Python 模块 bpy + Cycles 软件渲染）：刀片、刀杆、材质、布光、渲染。
刀片几何按可转位刀片的通用形状建模（菱形、三角、方、圆、凸三角），不对应任何一家的具体型号。单位：刀片内切圆半径 = 1。"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Euler, Matrix
HZ = os.environ.get('ORIENT', 'h') == 'h'
def HV(v, h): return h if HZ else v
FPS = 30
def reset(spp=12, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('SPP', spp)); c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.adaptive_min_samples = 6
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 0; c.sample_clamp_indirect = 3; c.caustics_reflective = False; c.caustics_refractive = False
    s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('TH', 4)); s.render.fps = FPS
    k = float(os.environ.get('RS', 1)); s.render.resolution_x, s.render.resolution_y = HV((int(768 * k), int(1046 * k)), (int(1280 * k), int(720 * k))); s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.0035, .0048, .0085, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1; return s
# ------------------------------------------------ 材质
def mat(name, col, metal=1.0, rough=.3, noise=0, nscale=30, stretch=None, emit=None, es=0, coat=0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if noise:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); n = nt.nodes.new('ShaderNodeTexNoise'); bp = nt.nodes.new('ShaderNodeBump'); n.inputs['Scale'].default_value = nscale; n.inputs['Detail'].default_value = 3
        if stretch: mp.inputs['Scale'].default_value = stretch
        bp.inputs['Strength'].default_value = noise; bp.inputs['Distance'].default_value = .02; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def bsdf(m): return m.node_tree.nodes['Principled BSDF']
GOLDC, BLACKC, GREYC, STEELC = (.95, .60, .17), (.055, .050, .062), (.30, .31, .33), (.42, .44, .47)
def gold(): return mat('gold', GOLDC, 1, .27, .045, 150)
def black(): return mat('black', (.16, .145, .19), .9, .30, .045, 150)
def carbide(): return mat('carbide', GREYC, 1, .40, .06, 150)
def steel(r=.30): return mat('steel', STEELC, 1, r, .05, 90)
def dark(): return mat('dark', (.11, .118, .135), .9, .36, .07, 80)          # 发黑处理的刀杆
def chalk(): return mat('chalk', (.17, .17, .18), 0, .9, .5, 50)
# ------------------------------------------------ 网格
def obj(name, V, F, m=None, smooth=True, ang=32):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(q) for q in f) for f in F]); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(ang))
    if m: me.materials.append(m)
    return o
def rounded(P, r, n=14):
    """凸多边形倒圆角 → 密集轮廓点（逆时针）"""
    P = np.asarray(P, float); N = len(P); out = []
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]; u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); th = math.acos(np.clip(u @ v, -1, 1)); d = r / math.tan(th / 2); C = b + (u + v) / np.linalg.norm(u + v) * r / math.sin(th / 2)
        p, q = b + u * d - C, b + v * d - C; a0, a1 = math.atan2(p[1], p[0]), math.atan2(q[1], q[0]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [C + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)]) for k in range(n + 1)]
    return np.array(out)
def shape(kind):
    """内切圆半径为 1 的刀片外形顶点"""
    d = math.radians
    if kind == 'C' or kind == 'D' or kind == 'V': a = d({'C': 40, 'D': 27.5, 'V': 17.5}[kind]); L, S = 1 / math.sin(a), 1 / math.cos(a); return [(L, 0), (0, S), (-L, 0), (0, -S)], .16
    if kind == 'S': q = 1.0; return [(q, q), (-q, q), (-q, -q), (q, -q)], .16
    if kind == 'T': return [(2 * math.cos(d(90 + 120 * k)), 2 * math.sin(d(90 + 120 * k))) for k in range(3)], .16
    if kind == 'W': return sum([[(1.5 * math.cos(d(90 + 120 * k)), 1.5 * math.sin(d(90 + 120 * k))), (1.05 * math.cos(d(150 + 120 * k)), 1.05 * math.sin(d(150 + 120 * k)))] for k in range(3)], []), .14
    if kind == 'H': return [(1.155 * math.cos(d(60 * k)), 1.155 * math.sin(d(60 * k))) for k in range(6)], .12
    if kind == 'O': return [(1.082 * math.cos(d(45 * k)), 1.082 * math.sin(d(45 * k))) for k in range(8)], .1
def polar(kind, n=576):
    A = np.linspace(0, 2 * math.pi, n, endpoint=False)
    if kind == 'R': return A, np.ones(n)
    if kind == 'X':                                                  # 专用外形：三瓣，带凹槽
        return A, 1.12 + .26 * np.cos(3 * A) + .07 * np.cos(6 * A)
    P, r = shape(kind); Q = rounded(P, r); E = np.roll(Q, -1, 0) - Q; R = np.zeros(n)
    for i, a in enumerate(A):
        u = np.array([math.cos(a), math.sin(a)]); den = u[0] * E[:, 1] - u[1] * E[:, 0]; ok = np.abs(den) > 1e-9; t = np.full(len(Q), np.inf); s = np.zeros(len(Q))
        t[ok] = (Q[ok, 0] * E[ok, 1] - Q[ok, 1] * E[ok, 0]) / den[ok]; s[ok] = (Q[ok, 0] * u[1] - Q[ok, 1] * u[0]) / den[ok]; g = (t > 0) & (s > -1e-6) & (s < 1 + 1e-6); R[i] = t[g].min()
    return A, R
_pc = {}
def insert(kind='C', h=.40, hole=.36, m=None, m2=None, name='ins', relief=0.0, groove=.055, n=576):
    """可转位刀片：刃带、断屑槽、中间凸台、沉孔；m 前刀面与周边，m2 可给侧面另一种颜色"""
    if (kind, n) not in _pc: _pc[kind, n] = polar(kind, n)
    A, R = _pc[kind, n]; U = np.stack([np.cos(A), np.sin(A)], 1)
    Rm = np.minimum(R, 1.02)                                        # 中间凸台：靠近内切圆形状
    top = [(R - .012, h - .012 if 0 else h - .014), (R - .018, h), (R - .045, h), (R - .13, h - groove * .8), (R - .20, h - groove), (R - .28, h - groove * .55), (np.minimum(R - .33, Rm * .80), h - .012), (np.minimum(R - .36, Rm * .77), h + .004)]
    if hole: top += [(np.full(len(A), hole + .17), h + .004), (np.full(len(A), hole + .13), h - .03), (np.full(len(A), hole), h - .26)]
    else: top += [(np.full(len(A), .02), h + .004)]
    rings = [(r * (1 if z > 0 else 1), z) for r, z in top]; low = [(r - relief if i < 8 else r, -z) for i, (r, z) in enumerate(top)]
    side = [(R, h - .03), (R - relief, -h + .03)]
    # 从顶面孔口 → 外缘 → 侧面 → 底面外缘 → 底面孔口 → 孔内壁
    seq = rings[::-1] + side + low; N = len(A); V = np.concatenate([np.c_[U * r[:, None], np.full(N, z)] for r, z in [(np.asarray(r), z) for r, z in seq]]); F = []; M = []; K = len(seq); ks = len(rings)
    for k in range(K - (0 if hole else 1)):
        a, b = k * N, ((k + 1) % K) * N
        for i in range(N): j = (i + 1) % N; F.append((a + i, a + j, b + j, b + i)); M.append(1 if ks - 1 <= k <= ks + 1 else 0)
    o = obj(name, V, F, m)
    if m2: o.data.materials.append(m2); o.data.polygons.foreach_set('material_index', M)
    return o
def prism(P, z0, z1, m=None, name='pr', bev=.03, ax='z'):
    """多边形拉伸 + 小倒角（用修改器）"""
    P = np.asarray(P, float); N = len(P); V = [(*p, z0) for p in P] + [(*p, z1) for p in P]; F = [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
    if ax == 'y': V = [(x, z, y) for x, y, z in V]
    if ax == 'x': V = [(z, x, y) for x, y, z in V]
    o = obj(name, V, F, m, ang=25)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(25); q.harden_normals = False
    return o
def lathe(prof, m=None, name='rev', n=128, ax='z'):
    """母线 [(r, z)] 绕轴一圈"""
    A = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []; F = []
    for r, z in prof: V += [(r * math.cos(a), r * math.sin(a), z) for a in A]
    for k in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if ax == 'x': V = [(z, x, y) for x, y, z in V]
    if ax == 'y': V = [(x, z, y) for x, y, z in V]
    return obj(name, V, F, m)
def cut(o, tool):
    q = o.modifiers.new('cut', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = tool; q.solver = 'EXACT'; tool.hide_render = True; tool.hide_viewport = False; tool.display_type = 'WIRE'
    while o.modifiers[0].name != 'cut' and o.modifiers.find('cut') > 0: bpy.context.view_layer.objects.active = o; o.modifiers.move(o.modifiers.find('cut'), 0)
def bake(o, ang=25):
    """把修改器烘成网格，后面逐帧渲染不再重算"""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(ang)); return o
def screw(m, r=.52):
    """沉头梅花螺丝"""
    s = lathe([(0, .0), (r * .9, .0), (r, -.03), (r, -.07), (r * .62, -.40), (r * .62, -1.6), (0, -1.6)], m, 'screw', 72); A = np.linspace(0, 2 * math.pi, 72, endpoint=False); q = [((.27 + .055 * math.cos(6 * a)) * math.cos(a), (.27 + .055 * math.cos(6 * a)) * math.sin(a)) for a in A]
    t = prism(q, -.22, .2, None, 'torx', 0); cut(s, t); bake(s); bpy.data.objects.remove(t); return s
HEAD = [(-2, -4.2), (2, -4.2), (2.2, -.1), (2.42, 2.42), (-.2, 2.18), (-1.5, 1.6), (-2, .8)]
IC = Vector((1.5, 1.5, -.32))                                          # 刀片中心在刀杆上的位置（顶面略高出刀头）
def holder(m, kind='C', shank=16, name='holder', rot=45, h=.40, clear=.035):
    o = prism(HEAD, -4, 0, m, name, 0); s = prism([(-2, -4.2 - shank), (2, -4.2 - shank), (2, -4.1), (-2, -4.1)], -4, 0, m, name + '_s', .05)
    if (kind, 576) not in _pc: _pc[kind, 576] = polar(kind, 576)
    A, R = _pc[kind, 576]; R = R + clear; a = math.radians(rot); t = prism([(r * math.cos(x + a) + IC.x, r * math.sin(x + a) + IC.y) for x, r in zip(A[::4], R[::4])], IC.z - h, 1, None, 'pk', 0); cut(o, t); q = o.modifiers.new('b', 'BEVEL'); q.width = .05; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(40); bake(o, 9); bpy.data.objects.remove(t)
    h2 = lathe([(.0, 0), (.33, 0), (.33, -1.2), (0, -1.2)], None, 'x', 24); bpy.data.objects.remove(h2); s.parent = o; return o
# ------------------------------------------------ 灯光、相机
def look(o, t, roll=0): d = Vector(t) - o.location; q = d.to_track_quat('-Z', 'Y'); o.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler()
def area(loc, tgt, size, power, col=(1, 1, 1), sy=None, name='L'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; look(o, tgt); return o
def rig(t=(0, 0, 0), k=1.0, s=1.0):
    """主光（暖、大面积）+ 冷色轮廓光 + 顶部长条柔光：金属靠反射长条灯出质感"""
    t = Vector(t); f = lambda v: t + Vector(v) * s
    return [area(f((-5, -6, 7)), t, 4 * s, 520 * k * s * s, (1, .90, .76)), area(f((7, 3, 4)), t, 2.2 * s, 460 * k * s * s, (.62, .78, 1), 7 * s), area(f((0, 6, 6.5)), t, 9 * s, 420 * k * s * s, (1, .97, .92), 1.2 * s), area(f((-7, 2, 1.5)), t, 1.0 * s, 120 * k * s * s, (.55, .72, 1), 6 * s)]
def cam(loc, tgt, lens=70, fstop=None, focus=None):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_fit = 'VERTICAL' if not HZ else 'HORIZONTAL'; c.sensor_width = 36; c.sensor_height = 36 * 1.12; c.lens = lens; o.location = loc; look(o, tgt)
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
    return o
def floor(z=0, col=(.012, .015, .022), rough=.35): m = mat('floor', col, 0, rough, .05, 6); return obj('floor', [(-60, -60, z), (60, -60, z), (60, 60, z), (-60, 60, z)], [(0, 1, 2, 3)], m)
def eio(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def eo(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def ramp(t, a, b): return eio((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def run(name, dur, step):
    """step(t) 摆好这一刻；F=帧号列表只出静帧，否则 A..B 帧写 png 序列"""
    s = bpy.context.scene; o = os.environ.get('OUT', '/dev/shm/isc/b3'); tag = f'{name}_{"h" if HZ else "v"}'; os.makedirs(f'{o}/{tag}', exist_ok=True); N = int(dur * FPS); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
    fr = [int(x) for x in os.environ['F'].split(',')] if os.environ.get('F') else range(int(os.environ.get('A', 0)), min(N, int(os.environ.get('B', N))), int(os.environ.get('ST', 1)))
    for i in fr:
        p = f'{o}/{tag}/{i:04d}.jpg'
        if os.path.exists(p) and not os.environ.get('F'): continue
        step(i / FPS); s.frame_current = i + 1; s.render.filepath = p + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.jpg', p)
