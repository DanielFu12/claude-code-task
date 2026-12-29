"""涂层：刀片串在转架上，灰色的硬质合金表面慢慢变成金色"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); M = []; g0 = insert('T', m=None, n=288); R = []; pole = steel(.3)
for a in range(5):
    p = lathe([(0, -9), (.2, -9), (.2, 9), (0, 9)], pole, 'p', 32); E = bpy.data.objects.new('E', None); bpy.context.scene.collection.objects.link(E); th = math.radians(-90 + (a - 2) * 40); E.location = (7 * math.cos(th), 7 * math.sin(th) + 7, 0); p.parent = E; R.append(E)
    for k in range(-5, 6):
        m = M[(a * 3 + k) % 4] if len(M) == 4 else mat('ct', GREYC, 1, .36, .05, 120); 
        if len(M) < 4: M.append(m)
        o = bpy.data.objects.new('i', g0.data.copy()); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); o.location = (0, 0, k * 1.45); o.rotation_euler = (0, 0, k * .5 + a); o.parent = E
g0.hide_render = True; rig((0, 0, 0), .8, 1.3); P = area((0, 9, 0), (0, 0, 0), 10, 0, (.62, .30, 1), 14); P2 = area((-6, -3, -6), (0, 0, 0), 4, 0, (.7, .35, 1), 6); C = cam((3, -10.5, 3.2), (0, 0, 0), 58, 6)
def step(t):
    k = ramp(t, .7, 3.4)
    for i, m in enumerate(M): q = max(0, min(1, k * 1.5 - i * .12)); bsdf(m).inputs['Base Color'].default_value = (*[lerp(a, b, q) for a, b in zip(GREYC, GOLDC)], 1); bsdf(m).inputs['Roughness'].default_value = lerp(.40, .26, q)
    for i, E in enumerate(R): E.rotation_euler = (0, 0, t * .9 * (1 if i % 2 else -1) + i)
    f = .75 + .15 * math.sin(t * 9) * math.sin(t * 23); P.data.energy = 2600 * f * (1 - .5 * ramp(t, 3.4, 4.2)); P2.data.energy = 500 * f; u = t / 4.4; C.location = (3.2 - 1.6 * u, -10.8 + .8 * u, 3.4 - .8 * u); look(C, (0, 0, HV(-.6, 0)))
run('coat', 4.4, step)
