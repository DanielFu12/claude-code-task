"""母题“一座老桥”的三维镜头（Blender 5.3 Python 模块 bpy，Cycles CPU + 降噪）。同一个机位看近一百年：两岸长出楼群，桥上换了几代车，桥身生锈、补漆，旁边那座桥先是虚线、再一格一格造实。
桥是自制示意模型，不是大使桥的复原。动作时刻绑旁白里的词。
PYTHONPATH=<bpy> python3 src3d/bridge3d.py <镜头> <v|h> [起帧 止帧] → work/r3/<镜头>_<v|h>/%05d.jpg；STEP=2 隔帧渲；STILL=1.2 只渲这一秒（写 work/r3p）"""
from base3d import *
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
from bpy_extras.object_utils import world_to_camera_view
M = {}; AGE = []      # AGE：全桥共用的“锈”数值节点


def steel(name, col, rust=(0.150, 0.052, 0.022)):
    """桥身钢材：漆面 + 按噪声阈值爬出来的锈；age 0→1 锈越来越多"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = 0.62; L(tc.outputs['Object'], n.inputs['Vector'])
    v = N('ShaderNodeValue'); v.outputs[0].default_value = 0.0; AGE.append(v.outputs[0]); a = N('ShaderNodeMath'); a.operation = 'ADD'; L(n.outputs[0], a.inputs[0]); L(v.outputs[0], a.inputs[1]); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = 0.98; r.inputs[2].default_value = 1.08; L(a.outputs[0], r.inputs[0])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (*rust, 1); L(r.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs['Base Color']); ro = N('ShaderNodeMapRange'); ro.inputs[3].default_value = 0.42; ro.inputs[4].default_value = 0.85; L(r.outputs[0], ro.inputs[0]); L(ro.outputs[0], b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = 0.35; return m


def steelw(name, col, rust=(0.120, 0.040, 0.018)):
    """特写用钢材：锈的程度 AGE2，front 高度以上已经补过漆"""
    m = steel(name, col, rust); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; mp = [n for n in nt.nodes if n.type == 'MAP_RANGE'][0]; mx = [n for n in nt.nodes if n.type == 'MIX'][0]; tc = [n for n in nt.nodes if n.type == 'TEX_NOISE'][0]; tc.inputs['Scale'].default_value = 1.7; ge = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Position'], sp.inputs[0]); v = N('ShaderNodeValue'); v.outputs[0].default_value = 99; M['_front'] = v.outputs[0]
    lt = N('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L(sp.outputs[2], lt.inputs[0]); L(v.outputs[0], lt.inputs[1]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(mp.outputs[0], mu.inputs[0]); L(lt.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); return m


def facade(name, wall, lit=0.35, seed=0.0, em=2.6, sx=0.115, sz=0.15):
    """楼面：按物体坐标排窗格，一部分亮灯"""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']
    def mt(op, a, c=None, d=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, z in enumerate((a, c, d)):
            if z is None: continue
            if isinstance(z, (int, float)): q.inputs[i].default_value = z
            else: L(z, q.inputs[i])
        return q.outputs[0]
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0]); u = mt('DIVIDE', mt('ADD', sp.outputs[0], sp.outputs[1]), sx); w = mt('DIVIDE', sp.outputs[2], sz); fu, fw = mt('FRACT', u), mt('FRACT', w)
    win = mt('MULTIPLY', mt('MULTIPLY', mt('GREATER_THAN', fu, 0.30), mt('LESS_THAN', fu, 0.78)), mt('MULTIPLY', mt('GREATER_THAN', fw, 0.32), mt('LESS_THAN', fw, 0.76))); ge = N('ShaderNodeNewGeometry'); s2 = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'], s2.inputs[0]); win = mt('MULTIPLY', win, mt('LESS_THAN', s2.outputs[2], 0.5))
    wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '4D'; cb = N('ShaderNodeCombineXYZ'); L(mt('FLOOR', u), cb.inputs[0]); L(mt('FLOOR', w), cb.inputs[1]); oi = N('ShaderNodeObjectInfo'); L(cb.outputs[0], wn.inputs['Vector']); L(mt('ADD', mt('MULTIPLY', oi.outputs['Random'], 50.0), seed), wn.inputs['W']); on = mt('MULTIPLY', win, mt('LESS_THAN', wn.outputs[0], lit))
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*wall, 1); x.inputs[7].default_value = (0.012, 0.018, 0.032, 1); L(win, x.inputs[0]); L(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7; b.inputs['Specular IOR Level'].default_value = 0.2
    b.inputs['Emission Color'].default_value = (1.0, 0.62, 0.26, 1); L(mt('MULTIPLY', on, em), b.inputs['Emission Strength']); return m


def water():
    m = D.materials.new('water'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.010, 0.030, 0.050, 1); b.inputs['Roughness'].default_value = 0.16; b.inputs['Specular IOR Level'].default_value = 0.6
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 0.55, 1); n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 3; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.30; bp.inputs['Distance'].default_value = 0.10
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); M['water'] = m; M['_flow'] = mp.inputs['Location']; M['_wave'] = n.inputs['W']; return m


def mats():
    M.clear(); AGE.clear(); M['steel'] = steel('steel', (0.085, 0.26, 0.30)); M['steel2'] = steel('steel2', (0.10, 0.31, 0.36)); M['cable'] = flat('cable', (0.30, 0.34, 0.38), 0.5, metallic=0.3); M['road'] = flat('road', (0.055, 0.060, 0.070), 0.85, spec=0.1); M['mark'] = flat('mark', (0.75, 0.70, 0.55), 0.7, 0.10); M['stone'] = flat('stone', (0.34, 0.32, 0.29), 0.85)
    M['land'] = flat('land', (0.050, 0.075, 0.050), 0.95, spec=0.05); M['pave'] = flat('pave', (0.075, 0.080, 0.090), 0.9, spec=0.1); M['tree'] = flat('tree', (0.045, 0.105, 0.045), 0.9, spec=0.05); M['trunk'] = flat('trunk', (0.12, 0.07, 0.04), 0.9)
    M['f0'] = facade('f0', (0.20, 0.225, 0.27), 0.34, 1); M['f1'] = facade('f1', (0.27, 0.205, 0.165), 0.30, 2); M['f2'] = facade('f2', (0.13, 0.165, 0.22), 0.42, 3, 2.6, 0.10, 0.13); M['f3'] = facade('f3', (0.31, 0.28, 0.235), 0.26, 4); M['roof'] = flat('roof', (0.20, 0.075, 0.050), 0.85); M['roof2'] = flat('roof2', (0.11, 0.115, 0.13), 0.85)
    M['lamp'] = flat('lamp', (1.0, 0.66, 0.30), 0.4, 26.0); M['head'] = flat('head', (1.0, 0.90, 0.70), 0.4, 14.0); M['tail'] = flat('tail', (1.0, 0.06, 0.03), 0.4, 7.0); M['ghost'] = flat('ghost', (0.30, 0.66, 1.0), 0.4, 3.6); M['new'] = flat('new', (0.78, 0.82, 0.88), 0.45); M['newglow'] = flat('newglow', (0.62, 0.80, 1.0), 0.45, 0.55)
    for k, c in dict(blk=(0.018, 0.020, 0.026), red=(0.56, 0.045, 0.030), cream=(0.76, 0.66, 0.48), blue=(0.05, 0.17, 0.44), white=(0.80, 0.82, 0.85), silver=(0.42, 0.45, 0.50), orange=(0.86, 0.29, 0.04), teal=(0.03, 0.30, 0.28), gold=(0.95, 0.52, 0.08), glass=(0.03, 0.05, 0.08), rub=(0.012, 0.012, 0.014), ink=(0.02, 0.025, 0.035)).items(): M[k] = flat(k, c, 0.38 if k not in ('rub', 'ink') else 0.8)
    M['haze'] = flat('haze', (0.075, 0.075, 0.135), 1.0, 0.50, spec=0); M['haze2'] = flat('haze2', (0.10, 0.09, 0.15), 1.0, 0.55, spec=0); M['hull'] = flat('hull', (0.045, 0.10, 0.20), 0.5); M['skin'] = flat('skin', (0.78, 0.55, 0.38), 0.6); water()


def empty(): g = D.objects.new('g', None); C.collection.objects.link(g); return g
def at(o, x, y, z, r=(0, 0, 0)): o.location = (x, y, z); o.rotation_euler = r; return o
def inst(o): q = D.objects.new(o.name, o.data); C.collection.objects.link(q); return q
def hide(o, h):
    o.hide_render = h
    for c in o.children_recursive: c.hide_render = h


def world(stops, st=1.0):
    w = C.scene.world; nt = w.node_tree; N = nt.nodes.new; b = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); mp = N('ShaderNodeMapRange'); mp.inputs[1].default_value = -0.35; mp.inputs[2].default_value = 0.75; r = N('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0])
    e = r.color_ramp.elements; e[0].position = stops[0][0]; e[0].color = (*stops[0][1], 1); e[1].position = stops[-1][0]; e[1].color = (*stops[-1][1], 1)
    for p, c in stops[1:-1]: e.new(p).color = (*c, 1)
    b.inputs[1].default_value = st
DUSK = [(0.0, (0.020, 0.030, 0.075)), (0.26, (0.085, 0.100, 0.20)), (0.335, (0.36, 0.20, 0.17)), (0.42, (0.13, 0.14, 0.28)), (0.75, (0.022, 0.040, 0.115)), (1.0, (0.008, 0.016, 0.055))]


def sun(rot, e, col, ang=0.05): s = D.lights.new('sun', 'SUN'); s.energy = e; s.color = col; s.angle = ang; o = D.objects.new('sun', s); C.collection.objects.link(o); o.rotation_euler = Vector(rot).to_track_quat('-Z', 'Y').to_euler(); return o
def new(v, spp=8, bounces=3): clear(*((760, 1352) if v else (1344, 756)), int(os.environ.get('SPP', str(spp))), bounces); mats()
def cam(v, a, b): c = a if v else b; return camera(c[0], c[1], c[2], c[3] if len(c) > 3 else (0, 0))
def uv(p): C.view_layer.update(); q = world_to_camera_view(C.scene, C.scene.camera, Vector(p)); return [round(q.x, 4), round(1 - q.y, 4)]
def setcam(a, b, k):
    c = C.scene.camera; m = [tuple(x + (y - x) * k for x, y in zip(p, q)) for p, q in zip(a[:2], b[:2])]; c.location = m[0]; c.rotation_euler = (Vector(m[1]) - Vector(m[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = a[2] + (b[2] - a[2]) * k


def rods(segs, r, mat, name='rods'):
    """很多根直杆合成一个物体"""
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 1; c.materials.append(mat)
    for p in segs:
        s = c.splines.new('POLY'); s.points.add(len(p) - 1)
        for a, b in zip(s.points, p): a.co = (*b, 1)
    o = D.objects.new(name, c); C.collection.objects.link(o); return o


# ── 尺寸：x 沿桥，y 垂直于桥，河面在 |x| < RV ──
RV = 5.2; GZ = 0.32; DZ = 1.25; TX = 3.9; TH = 3.75; HW = 0.40
PXE = 4.6 + 7 * 0.62
def deckz(x):
    a = abs(x); return DZ + 0.10 * (1 - min(1, a / 5.2) ** 2) if a <= 5.2 else DZ - (DZ - GZ - 0.05) * ez(a, 5.6, 9.6)


class Bridge:
    """老桥：两座钢塔、悬索、桁架桥面、路灯"""
    def __init__(s, y=0.0, lamps=True):
        s.g = g = empty(); xs = [i * 0.4 for i in range(-26, 27)]
        for a, b in zip(xs, xs[1:]):
            za, zb = deckz(a), deckz(b); L = math.hypot(b - a, zb - za); par(at(box(L + 0.012, 2 * HW + 0.10, 0.045, M['road'], 0), (a + b) / 2, 0, (za + zb) / 2, (0, -math.atan2(zb - za, b - a), 0)), g)
            for d in (-1, 1): par(at(box(L + 0.012, 0.035, 0.075, M['steel2'], 0), (a + b) / 2, d * (HW + 0.06), (za + zb) / 2 + 0.035, (0, -math.atan2(zb - za, b - a), 0)), g)
        k = [i for i in range(-13, 14)]; tr = []
        for d in (-1, 1):
            for i in k[:-1]:
                a, b = i * 0.4, (i + 1) * 0.4; m = (a + b) / 2; tr += [[(a, d * HW, deckz(a) - 0.05), (m, d * HW, deckz(m) - 0.33), (b, d * HW, deckz(b) - 0.05)]]
            tr += [[(i * 0.4 + 0.2, d * HW, deckz(i * 0.4 + 0.2) - 0.33) for i in k[:-1]]]
        par(rods(tr, 0.020, M['steel']), g); par(rods([[(i * 0.8, -0.0, deckz(i * 0.8) + 0.026), (i * 0.8 + 0.34, 0, deckz(i * 0.8 + 0.34) + 0.026)] for i in range(-12, 12)], 0.008, M['mark']), g)
        for sx in (-1, 1):
            x = sx * TX; par(at(box(0.75, 1.35, 0.95, M['stone'], 0.05), x, 0, 0.15), g)
            for d in (-1, 1): par(at(box(0.20, 0.15, TH - 0.55, M['steel'], 0.012), x, d * (HW + 0.13), 0.55 + (TH - 0.55) / 2), g); par(at(box(0.27, 0.21, 0.12, M['steel2'], 0.015), x, d * (HW + 0.13), TH + 0.03), g)
            for z in (TH - 0.10, 2.55, DZ + 0.72): par(at(box(0.15, 2 * HW + 0.24, 0.13, M['steel'], 0.01), x, 0, z), g)
            q = HW + 0.10; par(rods([[(x, -q, a), (x, q, b)] for a, b in ((TH - 0.16, 2.62), (2.62, TH - 0.16), (2.48, DZ + 0.79), (DZ + 0.79, 2.48))], 0.026, M['steel']), g)
            for px in (6.0, 7.2, 8.4): par(at(box(0.16, 0.62, deckz(px) - 0.05, M['stone'], 0.01), sx * px, 0, (deckz(px) - 0.05) / 2), g)
            par(at(box(0.62, 1.15, 0.80, M['stone'], 0.04), sx * 7.7, 0, 0.55), g)
        cz = lambda x: 1.62 + (TH + 0.06 - 1.62) * (x / TX) ** 2; ca = []; hg = []
        for d in (-1, 1):
            y_ = d * (HW + 0.13); ca.append([(x, y_, cz(x)) for x in np.linspace(-TX, TX, 41)])
            for sx in (-1, 1): ca.append([(sx * TX, y_, TH + 0.06), (sx * 5.8, y_, 2.34), (sx * 7.7, y_, 0.92)])
            for i in range(-9, 10):
                x = i * 0.4; hg.append([(x, y_, cz(x)), (x, y_, deckz(x))])
            for sx in (-1, 1):
                for i in range(1, 9): x = TX + i * 0.4; z = (TH + 0.06) + (2.34 - TH - 0.06) * (x - TX) / (5.8 - TX) if x < 5.8 else 2.34 + (0.92 - 2.34) * (x - 5.8) / 1.9; hg.append([(sx * x, y_, z), (sx * x, y_, deckz(x))])
        par(rods(ca, 0.036, M['cable']), g); par(rods(hg, 0.011, M['cable']), g); s.lamps = []
        if lamps:
            po = []
            for i in range(-11, 12):
                for d in (-1, 1): x = i * 0.8 + (0.4 if d > 0 else 0); z = deckz(x); po.append([(x, d * (HW + 0.02), z), (x, d * (HW + 0.02), z + 0.36), (x, d * (HW - 0.10), z + 0.39)]); o = par(at(ball(0.030, M['lamp']), x, d * (HW - 0.10), z + 0.375), g); s.lamps.append((x, o))
            par(rods(po, 0.009, M['cable']), g)
        g.location = (0, y, 0)


class Ghost:
    """旁边那座桥（斜拉桥）：先是蓝色虚线，造一段实一段"""
    def __init__(s, y=4.4):
        s.g = empty(); s.P = []; HT = 4.5; Z = DZ + 0.12; PX = 4.6; seg = []      # (次序, 点列, 半径, 类型)
        for sx in (-1, 1):
            for j in range(5):
                a, b = j / 5, (j + 1) / 5; w = lambda u: 0.80 - 0.74 * max(0, (u - 0.25) / 0.75); seg.append((0.02 + 0.075 * j + (0.02 if sx > 0 else 0), [[(sx * PX, d * w(a), 0.2 + HT * a), (sx * PX, d * w(b), 0.2 + HT * b)] for d in (-1, 1)], 0.085, 't'))
            for i in range(1, 8):
                for e in (-1, 1):
                    x = sx * PX + e * i * 0.62
                    if e * sx < 0 and abs(x) < 0.29: continue
                    zt = 0.2 + HT * (0.60 + 0.052 * i); o = 0.44 + 0.060 * i; x0 = x - e * 0.62; seg.append((o, [[(x0, 0, Z), (x, 0, Z)]], 0, 'd')); seg.append((o + 0.03, [[(sx * PX, 0, zt), (x, d * 0.44, Z)] for d in (-1, 1)], 0.012, 's'))
        seg.append((0.97, [[(-0.90, 0, Z), (0.90, 0, Z)]], 0, 'd'))
        for sx in (-1, 1): seg.append((0.90, [[(sx * (PX + 7 * 0.62), 0, Z), (sx * 11, 0, GZ + 0.05)]], 0, 'd'))
        for o, ls, r, k in seg:
            da = []
            for l in ls:
                if k == 'd': (x0, _, z0), (x1, _, z1) = l; l2 = [[(x0, d * 0.44, z0), (x1, d * 0.44, z1)] for d in (-1, 1)]
                else: l2 = [l]
                for (p, q) in l2:
                    L = math.dist(p, q); n = max(1, int(L / 0.20)); p, q = Vector(p), Vector(q); da += [[tuple(p.lerp(q, (i + 0.12) / n)), tuple(p.lerp(q, (i + 0.68) / n))] for i in range(n)]
            dash = par(rods(da, 0.013 if k == 's' else 0.021, M['ghost']), s.g)
            if k == 'd': (x0, _, z0), (x1, _, z1) = ls[0]; sol = par(at(box(math.hypot(x1 - x0, z1 - z0) + 0.02, 0.98, 0.10, M['new'], 0), (x0 + x1) / 2, 0, (z0 + z1) / 2, (0, -math.atan2(z1 - z0, x1 - x0), 0)), s.g)
            else: sol = par(rods(ls, r, M['new']), s.g)
            dash.visible_glossy = False; dash.visible_diffuse = False; s.P.append((o, dash, sol))
        s.g.location = (0, y, 0); s.set(0)

    def set(s, p, vis=1.0):
        for o, a, b in s.P: a.hide_render = not (vis > 0 and p < o); b.hide_render = not (vis > 0 and p >= o)


# ── 车 ──
def car(kind, col):
    g = empty(); w = lambda x, y: par(at(ball(0.034, M['rub']), x, y, 0.034), g)
    if kind == 'old':
        par(at(box(0.30, 0.13, 0.075, M[col], 0.015), 0, 0, 0.085), g); par(at(box(0.15, 0.125, 0.10, M[col], 0.012), -0.045, 0, 0.165), g); par(at(box(0.10, 0.130, 0.055, M['glass'], 0.004), -0.045, 0, 0.170), g); hx, L = 0.152, 0.11
    elif kind == 'car':
        par(at(box(0.34, 0.15, 0.070, M[col], 0.022), 0, 0, 0.075), g); par(at(box(0.19, 0.135, 0.065, M['glass'], 0.022), -0.015, 0, 0.135), g); par(at(box(0.13, 0.125, 0.012, M[col], 0.004), -0.02, 0, 0.170), g); hx, L = 0.171, 0.115
    else:
        par(at(box(0.17, 0.17, 0.20, M[col], 0.018), 0.40, 0, 0.145), g); par(at(box(0.05, 0.155, 0.065, M['glass'], 0.004), 0.463, 0, 0.185), g); par(at(box(0.68, 0.18, 0.24, M['white' if col != 'white' else 'silver'], 0.008), -0.06, 0, 0.190), g); hx, L = 0.488, 0.40
        for x in (-0.33, -0.25, 0.20): [w(x, d * 0.075) for d in (-1, 1)]
    for d in (-1, 1): w(-L * 0.9, d * 0.065); w(L, d * 0.065); par(at(ball(0.016, M['head']), hx, d * 0.050, 0.080), g); par(at(box(0.008, 0.030, 0.016, M['tail'], 0), -hx if kind != 'truck' else -0.402, d * 0.055, 0.085), g)
    return g


class Traffic:
    """两条车道；era 决定车型，dens 决定多少；speed 单位 / 秒"""
    def __init__(s, n=12, span=9.8, y=0.0, sp=0.95, z=None, eras=('old', 'mid', 'new'), seed=5, trucks=0.5):
        s.n, s.span, s.y, s.sp, s.z = n, span, y, sp, z or deckz; r = random.Random(seed); s.V = {}; cs = dict(old=('blk', 'teal', 'blk', 'red', 'cream'), mid=('red', 'blue', 'cream', 'teal', 'orange'), new=('white', 'silver', 'red', 'blue', 'blk'))
        for e in eras:
            for i in range(n):
                k = 'old' if e == 'old' else 'truck' if r.random() < (0.25 if e == 'mid' else trucks) else 'car'; s.V[e, i] = (car(k, cs[e][i % 5]), 1 if i % 2 else -1, (i + 0.35 * r.random()) / n, r.random())

    def set(s, t, w, dens=1.0):
        """w：{era: 0/1}"""
        for (e, i), (g, d, ph, q) in s.V.items():
            on = w.get(e, 0) > 0.5 and (i * 0.618) % 1.0 < dens; u = (ph + d * t * s.sp / (2 * s.span)) % 1.0; x = -s.span + 2 * s.span * u; hide(g, not on)
            if on: z = s.z(x); sl = (s.z(x + 0.1) - s.z(x - 0.1)) / 0.2; at(g, x, s.y - d * HW * 0.52, z + 0.022, (0, -math.atan(sl) * d, 0 if d > 0 else math.pi))


# ── 两岸 ──
def house(w, d, h, m='f3', r='roof'):
    g = empty(); par(at(box(w, d, h, M[m], 0.004), 0, 0, h / 2), g); me = D.meshes.new('rf'); a, b, z = w / 2 + 0.03, d / 2 + 0.03, h; me.from_pydata([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z), (-a, 0, z + d * 0.42), (a, 0, z + d * 0.42)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); par(link('rf', me, M[r], False), g); return g


def tree(s=1.0): g = empty(); par(at(box(0.03, 0.03, 0.16, M['trunk'], 0), 0, 0, 0.08), g); o = par(ball(0.13, M['tree']), g); o.location = (0, 0, 0.23); o.scale = (1, 1, 1.15); g.scale = (s,) * 3; return g


class City:
    """两岸：1929 年是矮房和树，后来长出楼群。每栋有自己的“出生年”"""
    def __init__(s, seed=7, keep=(0.0, 4.4), y0=-6.0, nl=None, y1=15.0, x1=17.0, big=1.0):
        s.B = []; r = random.Random(seed)
        for sx in (-1, 1):
            at(box(60, 260, GZ + 2, M['land'], 0), sx * (RV + 30), 100, GZ - (GZ + 2) / 2); at(box(0.10, 260, GZ + 0.10, M['stone'], 0), sx * RV, 100, (GZ + 0.10) / 2 - 0.02); at(box(0.55, 260, 0.012, M['pave'], 0), sx * (RV + 0.55), 100, GZ + 0.006)
            y = nl if nl is not None and sx < 0 else y0
            while y < y1:
                x = RV + 1.35
                while x < x1:
                    w = r.uniform(0.55, 1.0); d = r.uniform(0.6, 0.95); cx, cy = sx * (x + w / 2), y + d / 2
                    if all(abs(cy - k) > 0.60 + d / 2 + 0.12 for k in keep):
                        far = min(1, (x - RV) / 6); h = r.uniform(0.7, 1.7) + (r.random() ** 2.2) * 3.4 * big * (0.45 + 0.55 * far); yr = r.uniform(1945, 2010) - 14 * far; o = at(box(w, d, h, M['f%d' % r.randrange(4)], 0.008), cx, cy, 0); top = at(box(w * 0.4, d * 0.4, 0.14, M['roof2'], 0), 0, 0, h / 2 + 0.07); par(top, o); s.B.append(('t', yr, o, cx, cy, h))
                        for k in range(r.choice((1, 1, 2))):
                            if r.random() < 0.62: q = at(house(r.uniform(0.24, 0.36), r.uniform(0.22, 0.30), r.uniform(0.16, 0.24), r.choice(('f1', 'f3')), r.choice(('roof', 'roof2', 'roof'))), cx + r.uniform(-0.25, 0.25), cy + r.uniform(-0.25, 0.25), GZ, (0, 0, r.choice((0, math.pi / 2)))); s.B.append(('h', yr - 1.5, q, cx, cy, 0.4))
                            else: q = at(tree(r.uniform(0.8, 1.4)), cx + r.uniform(-0.3, 0.3), cy + r.uniform(-0.3, 0.3), GZ); s.B.append(('h', yr - 1.5, q, cx, cy, 0.4))
                    x += w + r.uniform(0.10, 0.34)
                y += 1.12
            for i in range(26): q = at(tree(r.uniform(0.6, 0.95)), sx * (RV + 0.95), y0 + i * 0.85 + r.uniform(-0.15, 0.15), GZ); (hide(q, True) if any(abs(q.location.y - k) < 0.75 for k in keep) else None)

    def set(s, yr):
        for k, y, o, x, y_, h in s.B:
            if k == 't': u = ez(yr, y - 3, y + 3); o.location = (x, y_, GZ - h / 2 - 0.2 + (h + 0.2) * u); hide(o, u <= 0)
            else: hide(o, yr >= y - 1)


class Man:
    """棋子小人（工人、老板）"""
    def __init__(s, coat='blue', hat='gold', sc=1.0):
        s.g = empty(); s.sc = sc
        for prof, m in (([(0, 0), (0.17, 0), (0.185, 0.03), (0.16, 0.36), (0.20, 0.72), (0.165, 0.95), (0.08, 1.03), (0, 1.04)], coat), ([(0.24, 1.25), (0.21, 1.27), (0.19, 1.30), (0.17, 1.40), (0.10, 1.47), (0, 1.49)], hat)): par(lathe(prof, M[m], 24), s.g)
        par(at(ball(0.18, M['skin']), 0, 0, 1.18), s.g)
        for d in (-1, 1): par(at(ball(0.020, M['ink']), 0.062 * d, -0.170, 1.185), s.g)

    def put(s, x, y, z=0.0, rz=0.0, lean=0.0, roll=0.0): s.g.scale = (s.sc,) * 3; at(s.g, x, y, z, (lean, roll, rz)); return s


HILLS = [(-150 + 26 * i + 9 * ((i * 7) % 3), 100 + 16 * (i % 3), 15 + 6 * ((i * 5) % 4)) for i in range(18)]
def hill(r, m): o = ball(r, m); o.scale = (2.6, 0.5, 0.15 + 0.03 * (int(r) % 3)); return o


def stage(v, seed=7, ghost=False, traffic=True, night=0.0, city=True, both=False, **kw):
    """河、两岸、老桥、车。返回一个可以按年份拨动的场面"""
    new(v); world(DUSK, 1.15 - 0.6 * night); sun((0.75, 0.55, -0.34), 2.6 * (1 - 0.8 * night), (1.0, 0.62, 0.36), 0.03); sun((-0.4, 0.7, -0.8), 0.55, (0.50, 0.68, 1.0), 0.6); at(box(60, 400, 0.02, M['water'], 0), 0, 160, -0.01); [at(hill(r_, M['haze' if i % 2 else 'haze2']), x_, y_, -1.2) for i, (x_, y_, r_) in enumerate(HILLS)]
    class S: pass
    s = S(); s.city = City(seed, **kw) if city else None; s.b = Bridge(); s.gh = Ghost() if ghost else None; s.tr = Traffic() if traffic else None; s.tr2 = Traffic(12, 9.8, 4.4, 0.95, lambda x: DZ + 0.17 if abs(x) <= PXE else DZ + 0.17 - (DZ + 0.12 - GZ - 0.05) * (abs(x) - PXE) / (11 - PXE), ('new',), 9) if both else None
    def setall(t, yr=2012, rust=0.0, dens=1.0, gp=None, vis=1.0, d2=0.5):
        if s.city: s.city.set(yr)
        for a in AGE: a.default_value = 0.10 + 0.50 * rust
        if s.tr: s.tr.set(t, {'old': yr < 1946, 'mid': 1946 <= yr < 1982, 'new': yr >= 1982}, dens)
        if s.tr2: s.tr2.set(t, {'new': 1}, d2)
        if s.gh and gp is not None: s.gh.set(gp, vis)
        M['_flow'].default_value[1] = -0.10 * t; M['_wave'].default_value = 0.16 * t
    s.set = setall; return s


# ── 硬币罐 ──
def glass():
    m = D.materials.new('glass_'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (0.90, 0.95, 0.97, 1); g = N('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (0.75, 0.86, 1.0, 1); g.inputs[1].default_value = 0.08; f = N('ShaderNodeFresnel'); f.inputs[0].default_value = 1.35; a = N('ShaderNodeMath'); a.operation = 'ADD'; a.inputs[1].default_value = 0.05; x = N('ShaderNodeMixShader')
    nt.links.new(f.outputs[0], a.inputs[0]); nt.links.new(a.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m


class Jar:
    """玻璃罐 + 硬币：drops=[每枚落进来的时刻]"""
    def __init__(s, x, z, drops, seed=1, R=0.34, H=0.98):
        g = s.g = empty(); par(lathe([(R * 0.9, 0.0), (R, 0.03), (R, H * 0.80), (R * 0.86, H * 0.92), (R * 0.86, H), (R * 0.90, H + 0.015)], M['jar'], 48), g); par(at(lathe([(R * 0.90, 0), (R * 0.965, 0), (R * 0.965, 0.035), (R * 0.90, 0.035)], M['rim'], 48), 0, 0, H), g); at(g, x, 0, z); r = random.Random(seed); s.C = []; base = lathe([(0, 0), (0.108, 0), (0.116, 0.007), (0.116, 0.043), (0.108, 0.050), (0, 0.050)], M['coin'], 28); base.hide_render = True
        for i, ts in enumerate(sorted(drops)):
            k, j = divmod(i, 7); a = j * math.pi / 3 + 0.45 * k; q = 0 if j == 6 else 0.215; c = inst(base); par(c, g); z1 = 0.035 + k * 0.058 + r.uniform(0, 0.008); s.C.append((ts, c, q * math.cos(a), q * math.sin(a), z1, r.uniform(-0.10, 0.10), r.uniform(-0.10, 0.10)))

    def set(s, t):
        for ts, c, x, y, z, a, b in s.C:
            c.hide_render = t < ts - 0.42; u = cl((t - ts + 0.42) / 0.42); f = 1 - u * u; sp = (1 - u) * 5; at(c, x * (0.3 + 0.7 * u), y * (0.3 + 0.7 * u), z + 1.15 * f, (a + sp, b, 0))


def jars(v, plan, lens=None):
    new(v, bounces=5); M['jar'] = glass(); M['rim'] = flat('rim', (0.60, 0.66, 0.74), 0.25, metallic=0.6); M['coin'] = flat('coin', (0.98, 0.62, 0.17), 0.26, metallic=0.92); M['wood'] = wood('wood', (0.36, 0.19, 0.085), (0.20, 0.10, 0.04), 0.38, (0.4, 3.0, 3.0)); M['wall'] = flat('wall', (0.030, 0.046, 0.085), 0.9); s = 1.0
    at(box(14, 3.0, 0.60, M['wood'], 0.02), 0, 0.1, -0.30); at(box(20, 0.1, 9, M['wall'], 0), 0, 2.2, 2); light((-2.8, -3.2, 3.6), (0, 0, 0.4), 190, 1.6, (1.0, 0.80, 0.56)); light((3.6, -2.0, 2.4), (0, 0, 0.4), 90, 2.2, (0.50, 0.70, 1.0)); light((0, 1.2, 3.4), (0, 0, 0.5), 80, 1.2, (1.0, 0.72, 0.42), gloss=False); r = random.Random(3)
    for i in range(16): at(ball(r.uniform(0.02, 0.05), M['lamp']), r.uniform(-3.6, 3.6), 2.05, r.uniform(0.6, 3.4))
    XS = [(i - (len(plan) - 1) / 2) * (0.92 if v else 1.35) for i in range(len(plan))]; J = [Jar(x, 0, p, 7 + i) for i, (x, p) in enumerate(zip(XS, plan))]
    cam(v, ((0, -6.1, 2.35), (0, 0, 0.62), 74), ((0, -6.6, 2.1), (0, 0, 0.62), 58), ); return J, XS


# ── 医院斜对面的停车场 ──
class Lot:
    """二十来个车位，两排相对，中间一条车道；四周的楼有自己的出生年"""
    def __init__(s, v, seed=4):
        new(v); world(DUSK, 1.25); sun((0.65, 0.60, -0.42), 2.8, (1.0, 0.70, 0.45), 0.04); sun((-0.5, 0.6, -0.9), 0.9, (0.55, 0.70, 1.0), 0.6); M['asph'] = flat('asph', (0.085, 0.090, 0.100), 0.92, spec=0.1); M['ln'] = flat('ln', (0.80, 0.80, 0.78), 0.7, 0.12); M['hosp'] = facade('hosp', (0.62, 0.65, 0.68), 0.62, 9, 2.2, 0.16, 0.20); M['sign'] = flat('sign', (0.25, 0.75, 1.0), 0.4, 1.6)
        at(box(60, 60, 0.1, M['pave'], 0), 0, 8, -0.06); at(box(60, 1.5, 0.02, M['road'], 0), 0, 3.0, 0.0); [at(box(0.34, 0.03, 0.01, M['mark'], 0), -9 + 0.8 * i, 3.0, 0.016) for i in range(24)]
        s.NX = 12; s.DX = 0.305; s.lot = at(box(4.1, 3.5, 0.03, M['asph'], 0.01), 0, 0.2, 0.012); s.SL = []; r = random.Random(seed)
        for row, y in ((-1, -0.95), (1, 1.35)):
            for i in range(s.NX + 1): at(box(0.025, 0.72, 0.006, M['ln'], 0), (i - s.NX / 2) * s.DX, y, 0.032)
            at(box(s.NX * s.DX, 0.025, 0.006, M['ln'], 0), 0, y + row * 0.36, 0.032)
            for i in range(s.NX): s.SL.append(((i - (s.NX - 1) / 2) * s.DX, y, row))
        for x0, y0, x1, y1 in ((-2.05, -1.55, 2.05, -1.55), (2.05, -1.55, 2.05, 1.95), (-2.05, -1.55, -2.05, -0.25), (-2.05, 0.65, -2.05, 1.95), (-2.05, 1.95, 2.05, 1.95)): at(box(max(0.05, abs(x1 - x0)), max(0.05, abs(y1 - y0)), 0.13, M['stone'], 0.01), (x0 + x1) / 2, (y0 + y1) / 2, 0.07)
        at(house(0.26, 0.26, 0.30, 'f3', 'roof2'), -2.30, 0.85, 0); s.bar = at(box(0.03, 0.80, 0.03, M['red'], 0), -2.05, 0.62, 0.55, (1.25, 0, 0)); cs = ('white', 'silver', 'blue', 'red', 'blk', 'cream', 'teal'); s.cars = [(car('car', cs[(i * 3 + i // 7) % 7]), p, r.random()) for i, p in enumerate(s.SL)]
        h = at(box(3.6, 1.3, 3.1, M['hosp'], 0.02), 3.1, 5.1, 1.55); at(box(1.5, 1.0, 1.2, M['hosp'], 0.02), 0.65, 5.0, 0.6); s.sign = at(words('医院', 1.15, M['sign'], 0.004), 2.55, 4.36, 2.30, (math.pi / 2, 0, 0)); s.signb = at(box(1.60, 0.08, 0.84, M['ink'], 0.02), 2.55, 4.42, 2.30); s.B = []
        for k, (x, y) in enumerate([(x, y) for y in (5.2, 6.9, 8.8, 10.8, -3.0, -4.6, 0.4, 2.0 - 3.4) for x in (-9.5, -8.0, -6.4, -4.9 - 1.0 * (y < 3), -3.2, -1.7, 3.3, 4.8, 6.3, 7.9, 9.4)]):
            if (y < 2.3 and -5.2 < x < 2.6) or (y < 6 and -1.9 < x < 5.6 and y > 3) or (y < -2 and abs(x) < 7 and not v): continue
            if y < -2 and x > -7: continue
            w, d = r.uniform(0.95, 1.30), r.uniform(0.85, 1.15); H_ = r.uniform(1.6, 4.6) * (0.55 if y < 2.3 else 1.0); yr = r.uniform(2009, 2023); o = at(box(w, d, H_, M['f%d' % (k % 4)], 0.01), x, y, 0); par(at(box(w * 0.4, d * 0.4, 0.16, M['roof2'], 0), 0, 0, H_ / 2 + 0.08), o); s.B.append(('t', yr, o, x, y, H_))
            for j in range(2): q = at(house(0.42, 0.34, 0.24, r.choice(('f1', 'f3')), r.choice(('roof', 'roof2'))) if r.random() < 0.6 else tree(1.6), x + r.uniform(-0.4, 0.4), y + r.uniform(-0.35, 0.35), 0); s.B.append(('h', yr - 0.4, q, x, y, 0))
        for i in range(12): at(tree(1.25), -2.6 + 0.62 * i, 2.2, 0)

    def city(s, yr):
        for k, y, o, x, y_, h in s.B:
            if k == 't': u = ez(yr, y - 1.3, y + 1.3); o.location = (x, y_, -h / 2 - 0.2 + (h + 0.2) * u); hide(o, u <= 0)
            else: hide(o, yr >= y)

    def tg(s, i): return 0.3 + (s.cars[i][1][0] + 2.05) / 6.0      # 从车位开到出入口要几秒：按过门的时刻排队，车道上不会叠车
    def park(s, i, tau, out=False):
        """tau ≤ 0：停在位上；tau > 0：离车位还有 / 已经走了几秒（开进来时倒着数）。out：车头朝出口"""
        g, (x, y, row), _ = s.cars[i]; a = 1 - ez(tau, 0.0, 0.45); X = x - 6.0 * max(0, tau - 0.3); hide(g, X < -9.2)
        if X < -9.2: return
        rz = row * (math.pi / 2 + (1 - a) * math.pi / 2) if out else row * math.pi / 2 * a; at(g, X, 0.20 + (y - 0.20) * a, 0.03, (0, 0, rz))


# ── 集装箱船 ──
def ship(solid=True, seed=1):
    g = empty(); L, W_, H_ = 5.0, 0.86, 0.46; pts = [(-L / 2, -W_ / 2), (L * 0.34, -W_ / 2), (L * 0.46, -W_ * 0.28), (L / 2, 0), (L * 0.46, W_ * 0.28), (L * 0.34, W_ / 2), (-L / 2, W_ / 2)]
    if solid:
        n = len(pts); me = D.meshes.new('hull'); me.from_pydata([(x * 0.985, y * 0.90, -0.1) for x, y in pts] + [(x, y, H_) for x, y in pts], [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]); par(link('hull', me, M['hull'], False), g); par(at(box(0.30, W_ * 0.92, 0.95, M['white'], 0.02), -1.35, 0, H_ + 0.45), g); par(at(box(0.32, W_ * 0.96, 0.06, M['glass'], 0), -1.34, 0, H_ + 0.82), g); par(at(box(0.16, 0.2, 0.5, M['orange'], 0.02), -1.72, 0, H_ + 0.55), g); r = random.Random(seed); cs = ('red', 'blue', 'teal', 'orange', 'silver', 'white', 'red', 'blue')
        for i in range(11):
            x = -2.22 + 0.385 * i
            if -1.75 < x < -1.05: continue
            for j in range(5):
                for k in range(r.choice((3, 4, 4))): par(at(box(0.365, 0.150, 0.130, M[r.choice(cs)], 0), x, (j - 2) * 0.158, H_ + 0.07 + k * 0.134), g)
    else:
        ls = []; T_ = [(x, y, z) for z in (0.05, H_) for x, y in pts + pts[:1]]; n = len(pts) + 1
        for q in (T_[:n], T_[n:]): ls += list(zip(q, q[1:]))
        ls += [(T_[i], T_[i + n]) for i in range(n - 1)]; b = [(-2.4, -0.4), (1.7, -0.4), (1.7, 0.4), (-2.4, 0.4), (-2.4, -0.4)]; ls += [((x0, y0, H_ + 0.54), (x1, y1, H_ + 0.54)) for (x0, y0), (x1, y1) in zip(b, b[1:])] + [((x, y, H_), (x, y, H_ + 0.54)) for x, y in b[:-1]]; da = []
        for p, q in ls: L_ = math.dist(p, q); k = max(1, int(L_ / 0.17)); p, q = Vector(p), Vector(q); da += [[tuple(p.lerp(q, (i + 0.15) / k)), tuple(p.lerp(q, (i + 0.68) / k))] for i in range(k)]
        o = par(rods(da, 0.014, M['ghost']), g); o.visible_glossy = o.visible_diffuse = False
    return g


exec(compile(open(os.path.join(HERE, 'shots19.py'), encoding='utf-8').read(), 'shots19.py', 'exec'))
if __name__ == '__main__':
    nm, o = sys.argv[1], sys.argv[2]; A, dur, an = SH[nm](o == 'v'); n = max(1, int(round(dur * FPS))); step = int(os.environ.get('STEP', '1')); f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n); st = os.environ.get('STILL')
    out = os.path.join(WORK, 'r3p' if step > 3 or st else 'r3', '%s_%s' % (nm, o)); os.makedirs(out, exist_ok=True); json.dump(dict(base=A, n=n, pts=PTS), open(os.path.join(out, 'info.json'), 'w')); print(nm, o, 'base %.3f dur %.2f n %d' % (A, dur, n), flush=True)
    def sig():
        h = [round(v_, 4) for r_ in C.scene.camera.matrix_basis for v_ in r_] + [round(C.scene.camera.data.lens, 3)] + [round(a.default_value, 4) for a in AGE] + [round(x_, 4) for x_ in M['_flow'].default_value]
        for q in D.objects: h += [q.hide_render] + ([] if q.hide_render else [round(v_, 4) for r_ in q.matrix_basis for v_ in r_])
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
