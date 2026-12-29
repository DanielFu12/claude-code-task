"""切削出来的两样零件：一个齿轮，再横移到一个四缸发动机缸体。通用外形，不对应任何厂家"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(10)
S = mat('s', (.52, .54, .57), 1, .31, .06, 60, (1, 1, 1)); W = mat('w', (.20, .21, .225), .9, .42, .12, 60); CI = mat('ci', (.115, .12, .13), .75, .55, .45, 26); DK = mat('dk', (.62, .64, .67), 1, .20, .05, 70, (1, 14, 1)); BR = mat('br', (.70, .71, .74), 1, .16, .05, 60, (1, 1, 14))
# ---- 齿轮（轴向 = y，正面朝镜头）
Z = 30; R0, R1 = 2.35, 2.78; P = []
for k in range(Z):
    a = 2 * math.pi * k / Z; p = 2 * math.pi / Z
    for f, r in ((-.33, R0), (-.27, R0 + .05), (-.20, (R0 + R1) / 2), (-.125, R1 - .02), (-.10, R1), (.10, R1), (.125, R1 - .02), (.20, (R0 + R1) / 2), (.27, R0 + .05), (.33, R0)): P.append((r * math.cos(a + f * p), r * math.sin(a + f * p)))
gr = prism(P, -.62, .62, S, 'gear', 0, 'y')
for s in (-1, 1):
    t = lathe([(1.0, .34 * s), (2.02, .34 * s), (2.08, 1.2 * s), (.94, 1.2 * s), (1.0, .34 * s)], None, 't', 96, 'y'); cut(gr, t); bake(gr); bpy.data.objects.remove(t)
t = lathe([(0, -2), (.58, -2), (.58, 2), (0, 2)], None, 't', 64, 'y'); cut(gr, t); bake(gr); bpy.data.objects.remove(t)
t = prism([(-.14, .3), (.14, .3), (.14, .74), (-.14, .74)], -2, 2, None, 't', 0, 'y'); cut(gr, t); bake(gr); bpy.data.objects.remove(t)
for k in range(5):
    a = 2 * math.pi * k / 5; t = lathe([(0, -2), (.27, -2), (.27, 2), (0, 2)], None, 't', 40, 'y'); t.location = (1.52 * math.cos(a), 0, 1.52 * math.sin(a)); bpy.context.view_layer.update(); cut(gr, t); bake(gr); bpy.data.objects.remove(t)
q = gr.modifiers.new('b', 'BEVEL'); q.width = .035; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(40); bake(gr, 24); gr.location = (0, 0, 0)
# ---- 缸体（长向 = x），原点在 X0
X0 = 11.2; ex = []
bl = prism([(-3.7, -1.35), (3.7, -1.35), (3.7, 1.35), (-3.7, 1.35)], -2.35, 1.5, CI, 'block', .10); bl.data.materials.append(DK); bl.data.materials.append(BR); bake(bl)
for p in bl.data.polygons:
    if p.normal.z > .95 and p.center.z > 1.4: p.material_index = 1
tools = []
for k in range(4):
    x = -2.61 + 1.74 * k; t = lathe([(0, -3), (.72, -3), (.72, 1.42), (.78, 1.52), (.78, 3), (0, 3)], BR, 't', 72); t.location = (x, 0, 0); tools.append(t)
for k in range(5):
    for y in (-1.08, 1.08): t = lathe([(0, .2), (.115, .2), (.115, 1.44), (.15, 1.52), (.15, 3), (0, 3)], CI, 't', 28); t.location = (-3.48 + 1.74 * k, y, 0); tools.append(t)
for k in range(4):
    for y in (-.98, .98): t = prism([(-.32, -.055), (-.2, -.10), (.2, -.10), (.32, -.055), (.32, .055), (.2, .10), (-.2, .10), (-.32, .055)], .6, 3, CI, 't', 0); t.location = (-2.61 + 1.74 * k, y, 0); tools.append(t)
for t in tools:
    bpy.context.view_layer.update(); cut(bl, t); bl.modifiers[0].material_mode = 'TRANSFER' if hasattr(bl.modifiers[0], 'material_mode') else None; bake(bl, 22); bpy.data.objects.remove(t)
ex.append(prism([(-3.85, -1.62), (3.85, -1.62), (3.85, 1.62), (-3.85, 1.62)], -2.62, -2.28, CI, 'fl', .07))
for k in range(5): ex.append(prism([(-.11, -1.58), (.11, -1.58), (.11, -1.30), (-.11, -1.30)], -2.4, 1.05, CI, 'rib', .05)); ex[-1].location.x = -3.48 + 1.74 * k
for k in range(4): ex.append(lathe([(0, 0), (.36, 0), (.36, .13), (.30, .17), (.26, .17), (.24, .09), (0, .09)], BR, 'plug', 48)); ex[-1].rotation_euler = (math.radians(90), 0, 0); ex[-1].location = (-2.61 + 1.74 * k, -1.33, -.55)
for k in range(8): ex.append(lathe([(0, 0), (.13, 0), (.13, .12), (0, .12)], BR, 'bolt', 6)); ex[-1].location = (-3.4 + 6.8 * k / 7, -1.47, -2.28)
for o in ex: o.parent = bl
bl.rotation_euler = (0, 0, math.radians(-26)); bl.location = (X0, 0, 0)
floor(-2.75, (.010, .013, .02), .30)
rig((0, 0, 0), 1.5, 1.5); rig((X0, 0, 0), 1.35, 1.5); area((X0 - 2, 5, 7.5), (X0, 0, 1.4), 2.5, 900, (1, .95, .88), 9); area((8.5, -10.5, .2), (0, 0, 0), 5.5, 430, (1, .93, .84), 5); area((-6, -9, 4), (0, 0, 0), 2, 500, (.70, .82, 1), 6)
C = cam((0, -15, 4), (0, 0, 0), HV(58, 49), 9)
def step(t):
    gr.rotation_euler = (math.radians(4), .35 * t, 0); gr.rotation_euler = (Matrix.Rotation(math.radians(24), 3, 'Z') @ Matrix.Rotation(.32 * t, 3, 'Y')).to_euler()
    u = eio((t - .95) / .85); x = X0 * u; C.location = (x + 1.6 - .5 * t, -15 - .9 * u, 3.4 + 4.4 * u); bl.rotation_euler = (0, 0, math.radians(-30 + 3.2 * t))
    look(C, (x + HV(0, -2.0 + .55 * u), 0, HV(-1.6, -.75) + HV(-.25, -.05) * u)); C.data.dof.focus_distance = (Vector((x, 0, 0)) - C.location).length
run('parts', 3.7, step)
