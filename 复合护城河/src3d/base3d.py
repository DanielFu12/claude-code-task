"""三维公共件（Blender 5.3 Python 模块 bpy，Cycles CPU + 降噪）：材质、灯光、相机、棋子小人、逐帧渲染。"""
import bpy, bmesh, sys, os, math, random, shutil, json
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', 'fonts', 'sans_black.ttf'); WORK = os.path.join(HERE, '..', 'work')
FPS = 30; C = bpy.context; D = bpy.data
BG = (0.0105, 0.0165, 0.032)


def clear(rx, ry, spp, bounces=3, pct=100):
    bounces = int(os.environ.get('BNC', bounces))
    bpy.ops.wm.read_factory_settings(use_empty=True); s = C.scene; s.render.engine = 'CYCLES'; y = s.cycles; y.device = 'CPU'; y.samples = spp; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_prefilter = 'FAST'
    y.max_bounces = bounces; y.diffuse_bounces = min(2, bounces); y.glossy_bounces = 2; y.use_adaptive_sampling = True; y.adaptive_threshold = 0.03; y.caustics_reflective = y.caustics_refractive = False; s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = rx, ry; s.render.resolution_percentage = int(os.environ.get('PCT', pct)); s.render.fps = FPS; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THR', '4'))
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*BG, 1); b.inputs[1].default_value = 1.0; return s


def flat(name, col, rough=0.5, emit=0.0, metallic=0.0, spec=0.4):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic; b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit; return m


def wood(name, base, dark, rough=0.42, scale=(0.3, 2.4, 3.4), spec=0.35, coord='Object'):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs[coord], mp.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 4; n.inputs['Distortion'].default_value = 0.5; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.34; e[0].color = (*dark, 1); e[1].position = 0.68; e[1].color = (*base, 1); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m


def link(name, me, mat, smooth=True):
    o = D.objects.new(name, me); C.collection.objects.link(o); me.materials.clear(); me.materials.append(mat)
    for q in me.polygons: q.use_smooth = smooth
    return o


def lathe(prof, mat, n=32, name='l', smooth=True):
    """旋转体：prof=[(半径, 高)]"""
    me = D.meshes.new(name); vs = []; fs = []
    for r, z in prof:
        for i in range(n): a = 2 * math.pi * i / n; vs.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    me.from_pydata(vs, [], fs); return link(name, me, mat, smooth)


def box(dx, dy, dz, mat, bev=0.02, name='b', seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(dx, dy, dz), verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=0.6)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, mat, False)


def ball(r, mat, name='s'):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=r); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, mat)


def tube(pts, r, mat, name='t', smooth=False):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('NURBS' if smooth else 'POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    if smooth: s.use_endpoint_u = True; s.order_u = 3
    c.materials.append(mat); o = D.objects.new(name, c); C.collection.objects.link(o); return o


def words(s, size, mat, ext=0.006, name='w'):
    c = D.curves.new(name, 'FONT'); c.body = s; c.font = D.fonts.get('f_') or D.fonts.load(FONT); c.size = size; c.align_x = c.align_y = 'CENTER'; c.extrude = ext; c.materials.append(mat); o = D.objects.new(name, c); C.collection.objects.link(o); return o


def par(ch, o): ch.parent = o; return ch


def light(loc, tgt, e, size, col=(1, 1, 1), kind='AREA', spot=60, blend=0.6, gloss=True):
    l = D.lights.new('l', kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    elif kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.shadow_soft_size = size
    o = D.objects.new('l', l); C.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = gloss; return o


def camera(cam, tgt, lens, shift=(0, 0), fstop=0, focus=None):
    c = D.cameras.new('c'); c.lens = lens; c.shift_x, c.shift_y = shift; c.sensor_fit = 'HORIZONTAL'; o = D.objects.new('c', c); C.collection.objects.link(o); o.location = cam; o.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); C.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(tgt) - Vector(cam)).length
    return o


def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ez(t, a, b): u = cl((t - a) / max(1e-6, b - a)); return u * u * (3 - 2 * u)
def shoot(path): C.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
