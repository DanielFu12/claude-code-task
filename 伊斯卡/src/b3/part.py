"""切断：窄刀从侧面伸进旋转的长棒，把加工好的一段切下来"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); R = 2.3; w = .34
ms = mat('bar', (.52, .54, .57), 1, .24, .25, 8, (14, .05, .05)); mf = mat('face', (.60, .62, .65), 1, .20, .30, 10, (.05, 6, 6))
def cyl(x0, x1, r): c = .06; return lathe([(0, x0), (r - c, x0), (r, x0 + c), (r, x1 - c), (r - c, x1), (0, x1)], ms, 'c', 144, 'x')
bar = cyl(-24, -w / 2, R); end = cyl(w / 2, 3.1, R); core = lathe([(1, -w / 2 - .01), (1, w / 2 + .01)], ms, 'core', 96, 'x'); hole = None
B = prism([(-.5, -1.9), (.0, -1.9), (.0, .0), (-.5, .0)], -.1, .1, None, 'tmp', 0); bpy.data.objects.remove(B)
# 刀：竖直的薄板（厚度沿 x），刀尖一小片金色刀片，略宽于刀板
T = bpy.data.objects.new('T', None); bpy.context.scene.collection.objects.link(T)
bl = prism([(-14, -2.4), (-.25, -2.4), (-.55, -.42), (-.95, -.30), (-1.9, -.30), (-1.9, .10), (-.7, .10), (-1.1, .55), (-14, .55)], -w * .36, w * .36, dark(), 'blade', .02, 'x')
ins = prism([(0, 0), (-.12, -.42), (-1.85, -.29), (-1.85, .09), (-.62, .09), (-.40, -.03), (-.18, -.06)], -w * .5, w * .5, gold(), 'ins', .018, 'x'); bl.parent = ins.parent = T
hot = bpy.data.lights.new('hot', 'POINT'); hot.color = (1, .36, .08); hot.shadow_soft_size = .1; ho = bpy.data.objects.new('hot', hot); bpy.context.scene.collection.objects.link(ho)
cm = mat('chip', (.52, .40, .28), 1, .25, .2, 12); ch = [None]; floor(-6.5)
rig((0, 0, 0), 1.05, 1.35); C = cam((7, -11, 7), (0, 0, 0), 60, 8)
def step(t):
    d = min(1, max(0, (t - .5) / 4.2)); r = R * (1 - d) + .02; core.scale = (1, r, r); core.hide_render = d >= .995; T.location = (0, -r - (1 - eo(t / .5)) * 2.5 if t < .5 else -r, .0)
    if d >= 1: T.location = (0, -.02 - 2.0 * eio((t - 5.1) / 1.0), 0)
    a = t * 20; bar.rotation_euler = core.rotation_euler = (a, 0, 0); f = max(0, t - 4.72); end.rotation_euler = (4.72 * 20 + (a - 4.72 * 20) * .5 if f else a, 0, 0); end.location = (.55 * f, 0, -9.0 * f * f)
    if f: end.rotation_euler[1] = .5 * f
    if ch[0]: bpy.data.objects.remove(ch[0]); ch[0] = None
    if 0 < d < 1:
        n = int(30 + 240 * d); V, F = [], []
        for k in range(n):
            th = k * .16; q = .10 + .0062 * k; x0 = 0; y, z = q * math.cos(th + a * .4), q * math.sin(th + a * .4)
            for s in (-1, 1): V.append((x0 + s * w * .44, y, z))
            if k: b = 2 * k; F.append((b - 2, b - 1, b + 1, b))
        o = obj('chip', V, F, cm); rr = .10 + .0062 * n * .62; o.location = (0, -r - .30 - rr * .45, .42 + rr * .66); o.scale = (1, .62, .62); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .035; ch[0] = o
    ho.location = (0, -r - .05, .12); hot.energy = (15 + 5 * math.sin(t * 31)) if 0 < d < 1 else 0
    u = t / 7; C.location = (HV(5.6, 7.0) - 1.0 * u, -11.5 + .8 * u, HV(7.6, 6.0)); look(C, (HV(.35, .0), -.5, HV(-1.2, -.3)))
run('part', 7, step)
