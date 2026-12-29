"""各种形状、各种颜色的刀片排成一片，镜头缓缓掠过"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); K = ['C', 'W', 'T', 'S', 'R', 'D', 'O', 'X', 'V', 'H']; ms = [gold(), black(), carbide(), mat('cu', (.62, .25, .10), 1, .3, .05, 150), mat('vio', (.16, .11, .30), 1, .27, .05, 150)]; flo = floor(0, (.010, .012, .018), .28); rng = np.random.default_rng(5); base = {}
for j in range(-3, 9):
    for i in range(-5, 6):
        k = K[(i * 3 + j * 7) % 10]; a = ms[(i * 2 + j * 3) % 5]; b = ms[(i + j) % 2 + 1] if (i + 2 * j) % 3 == 0 else a; q = (k, a.name, b.name)
        if q not in base: o = insert(k, m=a, m2=b if b is not a else None, n=288, hole=0 if (i + j) % 7 == 0 else .36); base[q] = o.data
        else: o = bpy.data.objects.new('x', base[q]); bpy.context.scene.collection.objects.link(o)
        s = {'V': .62, 'D': .82}.get(k, .95); o.scale = (s, s, s); o.location = (i * 2.9 + (j % 2) * 1.45, j * 2.6, .41 * s); o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
rig((0, 1, 0), 1.1, 1.5); C = cam((0, -10, 7), (0, 0, 0), 52, 4)
def step(t): u = t / 7; x = -4.2 + 8.4 * u; C.location = (x, -9.8, 6.6 + .4 * math.sin(u * 3)); look(C, (x * .82, HV(-.2, .8), 0))
run('array', 7, step)
