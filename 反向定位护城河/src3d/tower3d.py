"""母题“积木塔”的三维镜头（Blender 5.3 Python 模块 bpy，Cycles CPU + 降噪）。
PYTHONPATH=<bpy 安装目录> python3 src3d/tower3d.py 镜头名 输出目录 [f0 f1]     逐帧 PNG（1920×1080；竖版取中间部分）
镜头不动、积木动：没有变化的帧直接复制上一张，只渲染真正在动的帧；推近在合成时做。"""
import bpy, sys, os, math, random, shutil, json
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', 'fonts', 'sans_black.ttf')
FPS = 30; BL, BW, BH = 3.0, 0.98, 0.62           # 积木：长、宽、厚（一层三根并排，约 3×3）
C = bpy.context; D = bpy.data


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = C.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.environ.get('SPP', '8')); s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 2; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 1; s.cycles.denoising_prefilter = 'FAST'; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.04
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = 1080, 1080; s.render.resolution_percentage = int(os.environ.get('PCT', '80')); s.render.fps = FPS; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THR', '4'))
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.0105, 0.0165, 0.032, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return s


def wood(name, base, dark, rough=0.42, scale=1.0, spec=0.35, metallic=0.0):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new
    tc = N('ShaderNodeTexCoord'); oi = N('ShaderNodeObjectInfo'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.30 * scale, 2.4 * scale, 3.4 * scale)
    ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'; mu = N('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs[0].default_value = (13.7, 7.3, 5.1)
    nt.links.new(oi.outputs['Random'], mu.inputs['Scale']); nt.links.new(tc.outputs['Object'], ad.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], mp.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = 0.5; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.36; r.color_ramp.elements[0].color = (*dark, 1); r.color_ramp.elements[1].position = 0.66; r.color_ramp.elements[1].color = (*base, 1); nt.links.new(n.outputs[0], r.inputs[0])
    hs = N('ShaderNodeHueSaturation'); mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.80; mr.inputs['To Max'].default_value = 1.12; nt.links.new(oi.outputs['Random'], mr.inputs[0]); nt.links.new(mr.outputs[0], hs.inputs['Value']); nt.links.new(r.outputs[0], hs.inputs['Color'])
    nt.links.new(hs.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic; b.inputs['Specular IOR Level'].default_value = spec
    return m


def flat(name, col, rough=0.5, emit=0.0, metallic=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m


MAT = {}; GL = {}; BG = (0.0105, 0.0165, 0.032)
def mats():
    MAT.update(wood=wood('wood', (0.62, 0.40, 0.20), (0.40, 0.225, 0.095)), gold=wood('gold', (0.95, 0.55, 0.10), (0.72, 0.34, 0.04), 0.30, spec=0.6), blue=wood('blue', (0.10, 0.34, 0.72), (0.05, 0.20, 0.48), 0.34), teal=wood('teal', (0.08, 0.50, 0.40), (0.03, 0.30, 0.24), 0.34),
               red=wood('red', (0.72, 0.13, 0.09), (0.48, 0.06, 0.04), 0.34), table=wood('table', (0.060, 0.034, 0.020), (0.022, 0.012, 0.008), 0.30, 0.30), ink=flat('ink', (0.045, 0.022, 0.010), 0.7), white=flat('white', (0.92, 0.90, 0.84), 0.55), peg=flat('peg', (0.80, 0.70, 0.55), 0.4), pegr=flat('pegr', (0.75, 0.10, 0.07), 0.35), pegb=flat('pegb', (0.06, 0.22, 0.55), 0.35))
    for k, c in dict(goldg=(1.0, 0.50, 0.06), redg=(1.0, 0.10, 0.05)).items():
        m = wood(k, (0.95, 0.55, 0.10) if k == 'goldg' else (0.72, 0.13, 0.09), (0.72, 0.34, 0.04) if k == 'goldg' else (0.48, 0.06, 0.04), 0.30, spec=0.6); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 0; MAT[k] = m; GL[k] = b.inputs['Emission Strength']
    # 桌面：离中心越远越融进背景色，看不到地平线
    nt = MAT['table'].node_tree; N = nt.nodes.new; out = nt.nodes['Material Output']; bs = nt.nodes['Principled BSDF']; ge = N('ShaderNodeNewGeometry'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = 5.0; mr.inputs['From Max'].default_value = 17.0; em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*BG, 1); mx = N('ShaderNodeMixShader')
    nt.links.new(ge.outputs['Position'], ln.inputs[0]); nt.links.new(ln.outputs['Value'], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])


_mesh = {}
def bmesh_block(l, w, h, bev=0.045):
    k = (l, w, h)
    if k not in _mesh:
        bpy.ops.mesh.primitive_cube_add(size=1); o = C.object; o.scale = (l, w, h); bpy.ops.object.transform_apply(scale=True); m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = 3; bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth(); _mesh[k] = o.data; _mesh[k].use_fake_user = True; D.objects.remove(o)
    return _mesh[k].copy()


class Blk:
    """一根积木：基准位置 p、朝向 yaw；off 位移、rot 额外旋转、sc 缩放由动画函数每帧设置"""
    def __init__(s, p, yaw=0, mat='wood', label=None, size=None, lcol='ink', dims=(BL, BW, BH), lsize=0.40, back=False):
        me = bmesh_block(*dims); me.materials.clear(); me.materials.append(MAT[mat]); s.o = D.objects.new('b', me); C.collection.objects.link(s.o); s.p = Vector(p); s.yaw = yaw; s.mat = mat; s.layer = 0; s.t = None
        if label:
            c = D.curves.new('t', 'FONT'); c.body = label; c.font = FNT(); c.size = lsize * 1.55; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.006; c.materials.append(MAT[lcol]); t = D.objects.new('t', c); C.collection.objects.link(t); t.parent = s.o
            t.location = (0, -dims[1] / 2 - 0.004, 0); t.rotation_euler = (math.pi / 2, 0, 0); s.t = t
        s.set()

    def set(s, M=None, off=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), hide=False):
        """M：整座塔的倾斜矩阵（世界坐标）；off 在 M 之前"""
        L = Matrix.Translation(s.p + Vector(off)) @ Euler((rot[0], rot[1], rot[2] + s.yaw)).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1))
        s.o.matrix_world = (M @ L) if M is not None else L; s.o.hide_render = hide
        if s.t: s.t.hide_render = hide


_f = []
def FNT():
    if not _f: _f.append(D.fonts.load(FONT))
    return _f[0]


def peg(p, mat='peg', h=1.0):
    """棋子小人：圆底 + 圆头"""
    prof = [(0, 0), (0.30, 0), (0.31, 0.06), (0.25, 0.16), (0.17, 0.50), (0.15, 0.72), (0.0, 0.72)]
    me = D.meshes.new('peg'); vs = []; fs = []; n = 28
    for r, z in prof:
        for i in range(n): a = 2 * math.pi * i / n; vs.append((r * h * math.cos(a), r * h * math.sin(a), z * h))
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    me.from_pydata(vs, [], fs); me.materials.append(MAT[mat]); o = D.objects.new('peg', me); C.collection.objects.link(o)
    for q in me.polygons: q.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.235 * h, segments=28, ring_count=18, location=(0, 0, 0.88 * h)); hd = C.object; bpy.ops.object.shade_smooth(); hd.data.materials.append(MAT[mat]); hd.parent = o; o.location = p; return o


def tower(x, y, n, z0=0.0, labels=None, seed=1, mats_=None):
    """n 层；偶数层积木长边朝镜头（可写字），奇数层横过来。labels：{层: (文字, 材质)}（写在最前面一根的正面）"""
    r = random.Random(seed); out = []; labels = labels or {}
    for k in range(n):
        for j in range(3):
            d = (j - 1) * (BW + 0.012); jx, jy, ja = r.uniform(-.03, .03), r.uniform(-.018, .018), r.uniform(-.006, .006); z = z0 + (k + 0.5) * (BH + 0.004)
            lab = labels.get(k) if (k % 2 == 0 and j == 0) else None
            b = Blk((x + jx, y + d + jy, z) if k % 2 == 0 else (x + d + jy, y + jx, z), (0 if k % 2 == 0 else math.pi / 2) + ja, lab[1] if lab else 'wood', lab[0] if lab else None, lcol='white' if lab and lab[1] in ('blue', 'red', 'teal') else 'ink', lsize=lab[2] if lab and len(lab) > 2 else 0.40); b.layer = k; b.j = j; out.append(b)
    return out


def light(kind, loc, tgt, e, size, col=(1, 1, 1)):
    l = D.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = D.objects.new('l', l); C.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def stage(cam=(5.2, -19.0, 6.4), tgt=(0, 0, 2.95), lens=80, fstop=0, focus=None):
    bpy.ops.mesh.primitive_plane_add(size=120); g = C.object; g.data.materials.append(MAT['table'])
    c = D.cameras.new('c'); c.lens = lens; co = D.objects.new('c', c); C.collection.objects.link(co); co.location = cam; co.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); C.scene.camera = co
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(tgt) - Vector(cam)).length
    light('key', (-8, -9, 15), (0, 0, 3), 2500, 3.5, (1.0, 0.88, 0.72)); light('rim', (9, 9, 11), (0, 0, 4), 1300, 4, (0.42, 0.62, 1.0)).visible_glossy = False; light('fill', (10, -14, 6), (0, 0, 3), 520, 8, (0.66, 0.78, 1.0)).visible_glossy = False; return co


def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ez(t, a, b): u = cl((t - a) / max(1e-6, b - a)); return u * u * (3 - 2 * u)
def eo(t, a, b): u = cl((t - a) / max(1e-6, b - a)); return 1 - (1 - u) ** 3
def wob(t, t0, amp, f=1.15, d=0.9): return 0 if t < t0 else amp * math.sin(2 * math.pi * f * (t - t0)) * math.exp(-d * (t - t0)) * cl((t - t0) / 0.12)


def lean(x, y, th, z, tilt=0.0, pivot=0.0):
    """整塔像弹簧一样弯：越高的层偏得越多。th 弧度（顶部）"""
    k = th * max(0.0, z - pivot); return Matrix.Translation((x + k * 0.5 * (z / 6), y + tilt * z, 0)) @ Matrix.Rotation(k * 0.16, 4, 'Y') @ Matrix.Translation((-x, -y, 0))


DN = []
def render(name, out, dur, anim, f0=0, f1=None):
    os.makedirs(out, exist_ok=True); n = int(round(dur * FPS)); prev = None; pf = None; f1 = min(n, f1 or n); step = int(os.environ.get('STEP', '1'))
    for f in range(f0, f1, step):
        anim(f / FPS); C.view_layer.update()
        sig = (np.array([v for o in D.objects if o.type in ('MESH', 'LIGHT', 'FONT', 'CURVE') for r in o.matrix_world for v in r] + [v.default_value * 0.2 for v in GL.values()]), tuple(o.hide_render for o in D.objects))
        p = os.path.join(out, '%05d.jpg' % f)
        if os.environ.get('DRY'):
            if prev is None or sig[1] != prev[1] or np.abs(sig[0] - prev[0]).max() >= 0.0022: prev = sig; DN.append(f)
            continue
        if prev is not None and sig[1] == prev[1] and np.abs(sig[0] - prev[0]).max() < 0.0022:      # 位移不到 0.2 像素：沿用上一张
            if not os.path.exists(p): os.link(pf, p)
            continue
        if not os.path.exists(p): C.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
        prev, pf = sig, p
    print('done', name, f0, f1, len(DN) or '', flush=True)


if __name__ == '__main__':
    exec(compile(open(os.path.join(HERE, 'shots3d.py'), encoding='utf-8').read(), 'shots3d.py', 'exec'))
    a = sys.argv       # 镜头名 输出目录 [帧 帧 …（只出这几帧，看样）]
    clear(); mats(); dur, anim = SHOTS[a[1]](); fs = [int(float(x) * FPS) for x in a[3:]]
    if fs:
        os.makedirs(a[2], exist_ok=True)
        for f in fs: anim(f / FPS); C.view_layer.update(); C.scene.render.filepath = os.path.join(a[2], '%s_%05d.jpg' % (a[1], f)); bpy.ops.render.render(write_still=True)
    else: render(a[1], a[2], dur, anim)
