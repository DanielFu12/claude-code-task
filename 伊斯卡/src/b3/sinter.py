"""烧结：一盘压好的坯件在炉里烧红，边长缩到约八成，体积就只剩一半左右"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8, .0); m = mat('green', (.10, .10, .105), 0, .85, .4, 40, emit=(1, .25, .03), es=0); tray = mat('graphite', (.03, .03, .033), .2, .6, .3, 20); b = bsdf(m)
G = []; q0 = insert('C', m=m, h=.42, hole=.36, n=288)
for i in range(-3, 4):
    for j in range(-2, 5):
        o = bpy.data.objects.new('g', q0.data); bpy.context.scene.collection.objects.link(o); o.location = (i * 3.3 + (j % 2) * .3, j * 3.0, .43); o.rotation_euler = (0, 0, math.radians(90)); G.append(o)
q0.hide_render = True; t0 = prism([(-14, -9), (14, -9), (14, 15), (-14, 15)], -.5, 0, tray, 'tray', .06); wall = prism([(-16, 15.5), (16, 15.5), (16, 16), (-16, 16)], -2, 14, mat('wall', (.05, .045, .04), 0, .9, emit=(1, .22, .03), es=0), 'wall', 0); wb = bsdf(wall.data.materials[0])
L = area((-9, 7, 6), (0, 1, 0), 7, 0, (1, .36, .08), 7); L2 = area((9, -3, 5), (0, 1, 0), 3, 0, (1, .24, .04), 6); K = area((-8, -8, 9), (0, 0, 0), 5, 900, (.75, .85, 1)); C = cam((5, -10.5, 7.5), (0, 1, 0), 50, 8)
def step(t):
    k = ramp(t, .2, 2.4); cool = ramp(t, 4.6, 5.8); h = k * (1 - cool); s = lerp(1, .80, ramp(t, 2.2, 4.4))
    for o in G: o.scale = (s, s, s); o.location.z = .425 * s
    b.inputs['Emission Strength'].default_value = .30 * h ** 2; b.inputs['Emission Color'].default_value = (1, lerp(.08, .24, h), lerp(.004, .028, h), 1); wb.inputs['Emission Strength'].default_value = .35 * h ** 2; L.data.energy = 5200 * h ** 1.5; L2.data.energy = 1500 * h ** 1.5; K.data.energy = 2600 * (1 - .92 * h)
    b.inputs['Metallic'].default_value = ramp(t, 4, 5.2); b.inputs['Roughness'].default_value = lerp(.85, .42, ramp(t, 4, 5.2)); b.inputs['Base Color'].default_value = (*[lerp(lerp(.16, .55, h), .42, ramp(t, 4, 5.2))] * 3, 1)
    u = t / 6; C.location = (5.2 - 1.2 * u, -10.6 + 1.4 * u, 7.6 - .8 * u); look(C, (HV(.2, 0), HV(-.3, .9), 0))
run('sinter', 6, step)
