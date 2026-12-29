"""磨削：镶金刚石的砂轮端面贴着刀片侧面磨"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); a = mat('abr', (.36, .33, .27), .35, .62, 1.0, 60); nt = a.node_tree; v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 26; tc = nt.nodes.new('ShaderNodeTexCoord'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .02; r.inputs['From Max'].default_value = .13; r.inputs['To Min'].default_value = .85; r.inputs['To Max'].default_value = .0; nt.links.new(tc.outputs['Object'], v.inputs['Vector']); nt.links.new(v.outputs['Distance'], r.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.34, .29, .20, 1); mx.inputs[7].default_value = (.95, .97, 1, 1); nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], bsdf(a).inputs['Base Color'])
W = bpy.data.objects.new('W', None); bpy.context.scene.collection.objects.link(W); rim = lathe([(3.6, -.9), (3.6, 0), (5.2, 0), (5.2, -.9)], a, 'rim', 160, 'y'); cup = lathe([(0, -2.6), (4.6, -2.6), (5.15, -.9), (3.5, -.9), (3.2, -2.0), (0, -2.0)], steel(.28), 'cup', 160, 'y')
for o in (rim, cup): o.parent = W; o.scale = (1, -1, 1)
W.location = (0, 0, 4.4); g = insert('S', m=carbide()); g.rotation_euler = (math.radians(90), 0, 0); T = bpy.data.objects.new('T', None); bpy.context.scene.collection.objects.link(T); g.parent = T
g.rotation_euler = (0, math.radians(0), 0); jaw = [prism([(-.42, -9), (.42, -9), (.42, -.62), (-.42, -.62)], .42, 1.3, dark(), 'j1', .06), prism([(-.42, -9), (.42, -9), (.42, -.62), (-.42, -.62)], -1.3, -.42, dark(), 'j2', .06)]
for o in jaw: o.parent = T
hot = bpy.data.lights.new('hot', 'POINT'); hot.color = (1, .45, .12); hot.shadow_soft_size = .3; ho = bpy.data.objects.new('hot', hot); bpy.context.scene.collection.objects.link(ho); ho.location = (0, -.12, .1)
rig((0, -1, 0), 1.15, 1.3); area((4, -7, -3), (0, 0, 0), 4, 420, (1, .92, .82)); C = cam((7.5, -8.5, 4.4), (0, -.6, .2), 58, 8)
def step(t):
    W.rotation_euler = (0, t * 23, 0); T.location = (.55 * math.sin(t * 1.9), -1.02 - 1.5 * (1 - eo(t / .8)), 0); hot.energy = (22 + 8 * math.sin(t * 37)) * (t > .75); u = t / 4; C.location = (-8.2 + 1.0 * u, -6.6 + .5 * u, 3.4 - .4 * u); look(C, (0, -.55, HV(-.1, .25)))
run('grind', 3.6, step)
