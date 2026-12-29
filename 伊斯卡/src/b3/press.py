"""压制：模具剖开一半，上冲头把松散的粉末压成刀片的形状"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib import _pc
reset(8); st = steel(.34); ch = mat('powder', (.12, .12, .125), 0, .95, 1.0, 22); _pc['C', 288] = polar('C', 288); A, R = _pc['C', 288]
out = [(r * math.cos(a), r * math.sin(a)) for a, r in zip(A[::2], R[::2])]
die = prism([(3.4 * math.cos(a), 3.4 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)], -2.4, 1.6, st, 'die', .05)
hole_ = prism([(x * 1.012, y * 1.012) for x, y in out], -5, 5, None, 'h', 0); cut(die, hole_); half = prism([(-6, -6), (6, -6), (6, 0), (-6, 0)], -5, 5, None, 'hf', 0); cut(die, half); bake(die); bpy.data.objects.remove(hole_); bpy.data.objects.remove(half)
up = prism([(x * .99, y * .99) for x, y in out], 0, 7, steel(.22), 'up', .03); lo = prism([(x * .99, y * .99) for x, y in out], -7, 0, steel(.22), 'lo', .03)
rng = np.random.default_rng(3); n2 = len(out); V = [(x * k, y * k, 1) for k in np.linspace(1, .02, 26) for x, y in out]; F = [(k * n2 + i, k * n2 + (i + 1) % n2, (k + 1) * n2 + (i + 1) % n2, (k + 1) * n2 + i) for k in range(25) for i in range(n2)]; m0 = len(V); V += [(x, y, 0) for x, y in out]; F += [(i, m0 + i, m0 + (i + 1) % n2, (i + 1) % n2) for i in range(n2)]; pw = obj('pw', V, F, ch); nz = rng.normal(0, .035, len(V)); X = np.array(V)[:, :2]; hump = .16 * np.sin(X[:, 0] * 2.1 + 1) * np.cos(X[:, 1] * 2.7)
g = insert('C', m=ch, h=.42, hole=.36); g.hide_render = True
rig((0, 0, .5), 1.0, 1.25); area((0, -9, 1.2), (0, 0, -.2), 4, 420, (1, .93, .84)); C = cam((3.6, -11, 5.2), (0, 0, .3), 62, 9); floor(-2.4)
def step(t):
    d = eio((t - .4) / 1.7); topz = lerp(1.15, 0.0, d); base = -.84; h = topz - base; Z = np.r_[np.full(m0, 0.) + topz + (nz[:m0] + hump[:m0]) * (1 - min(1, max(0, (t - .55) / .5))), np.full(n2, base)]; me = pw.data; co = np.c_[X, Z]; me.vertices.foreach_set('co', co.ravel().astype(np.float32)); me.update()
    zu = lerp(4.2, 1.27, eio((t - .1) / .6)) if t < .7 else topz + .02; zu += 4.2 * eio((t - 2.35) / .8); up.location = (0, 0, zu if t >= .7 else max(zu, topz + .1)); e = 2.55 * eio((t - 2.7) / .9); lo.location = (0, 0, base + e)
    fin = t > 2.3; g.hide_render = not fin; pw.hide_render = fin; g.location = (0, 0, base + .42 + e); u = t / 4; C.location = (3.8 - .8 * u, -11 + .5 * u, 5.4 - .4 * u); look(C, (0, 0, HV(.45, .95)))
run('press', 4.4, step)
