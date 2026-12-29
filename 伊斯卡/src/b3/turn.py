"""车削：轴在转，刀杆在走；整台机床里，真正碰到金属的只有刀尖这一小片"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); D = dark(); H = holder(D); G = insert('C', m=gold()); S = screw(steel(.25), .50); hot = bpy.data.lights.new('hot', 'POINT'); hot.color = (1, .36, .08); hot.shadow_soft_size = .12; ho = bpy.data.objects.new('hot', hot); bpy.context.scene.collection.objects.link(ho)
E0 = bpy.data.objects.new('T', None); bpy.context.scene.collection.objects.link(E0)
for o in (H, G, S): o.parent = E0
G.location = IC; G.rotation_euler = (0, 0, math.radians(45)); S.location = IC + Vector((0, 0, .40)); tip = IC + Vector((1.10, 1.10, .40))
# 工件：左段已车小（光洁）、右段未车（粗糙）；刀从右往左……这里刀尖在右上角，工件轴线沿 x，刀向 -x 走
R1, R2 = 4.2, 4.6; ax = tip.y + R1
ms = mat('turned', (.55, .57, .60), 1, .22, .28, 8, (14, .05, .05)); mr = mat('raw', (.20, .19, .185), .75, .55, .35, 5)
fin = lathe([(0, 0), (R1, 0), (R1, 30), (0, 30)], ms, 'fin', 160, 'x'); raw = lathe([(0, -30), (R2, -30), (R2, -.10), (R1, 0), (0, 0)], mr, 'raw', 160, 'x')
W = bpy.data.objects.new('W', None); bpy.context.scene.collection.objects.link(W); W.location = (0, ax, tip.z)
for o in (fin, raw): o.parent = W
# 切屑：一条卷曲的薄带，从刀尖往上卷出来
def chip(n, tw=0):
    V, F = [], []
    for k in range(n):
        s = k * .10; a = s * 1.35 + tw; r = .55 + .012 * k; x, y, z = tip.x - .1 - .5 * s * .55, tip.y - .35 - r * math.sin(a) * .7 - .10 * s, tip.z + .15 + r * (1 - math.cos(a)) * .8 + .10 * s
        for w in (-.17, .17): V.append((x + w, y + .05 * w, z + .3 * w))
        if k: b = 2 * k; F.append((b - 2, b - 1, b + 1, b))
    return V, F
cm = mat('chip', (.50, .36, .22), 1, .25, .2, 12); bsdf(cm).inputs['Emission Color'].default_value = (1, .30, .05, 1); chips = [None]
rig((tip.x, tip.y, 0), 1.25, 1.25); area((12, -7, 5), (4, 5, 0), 6, 900, (1, .92, .8)); C = cam((9, -9, 11), tip, HV(60, 62), 8)
def step(t):
    x = -1.6 + 1.1 * (2.5 - t) * .5; E0.location = (x, 0, 0); W.rotation_euler = (t * 21, 0, 0); fin.location = (x + tip.x, 0, 0); raw.location = (x + tip.x, 0, 0)
    if chips[0]: bpy.data.objects.remove(chips[0])
    V, F = chip(70 + int(6 * math.sin(t * 7)), .25 * math.sin(t * 5)); c = obj('chip', V, F, cm); c.location = (x, 0, 0); q = c.modifiers.new('s', 'SOLIDIFY'); q.thickness = .05; chips[0] = c
    ho.location = (x + tip.x - .12, tip.y - .1, tip.z + .16); hot.energy = 16 + 5 * math.sin(t * 31); u = t / 5; C.location = (6.4 - 1.4 * u, -8.6 + 1.2 * u, 9.6 - 1.4 * u); look(C, (x * .75 + tip.x - .35, tip.y - .2, HV(-.6, -.35)))
run('turn', 6, step)
