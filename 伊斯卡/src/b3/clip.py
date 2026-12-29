"""弹性夹口：刀杆的上颚有弹性，刀片推进去时被撑开一点，推到底就紧紧咬住，不用螺丝"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); w = .30
def arc(cx, cy, r, a0, a1, n=20): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
sl = lambda xs, z0, z1: [(x, z0 + (z1 - z0) * k / (len(xs) - 1)) for k, x in enumerate(xs)]
X = list(np.linspace(-.55, -2.3, 14)); X2 = list(np.linspace(-2.45, -5.0, 22))
low_ = sl(X[::-1], -.36, -.42); up_ = sl(X, .30, .36)
# 逆时针：下颚底 → 刀尖下 → 槽下沿往里 → 细缝 → 圆孔 → 细缝上沿 → 槽上沿往外 → 上颚顶
P = [(-15, -3.4), (-1.1, -3.4), (-.35, -.42)] + low_[::-1] + [(-2.38, -.36)] + [(x, -.05) for x in X2] + arc(-5.35, 0, .38, -8, -352, 40) + [(x, .05) for x in X2[::-1]] + [(-2.38, .36)] + up_[::-1] + [(-.75, 1.05)] + [(x, 1.05 + (-.75 - x) * .16) for x in np.linspace(-1.2, -7, 24)] + [(-15, 2.0)]
P = np.array(P); jaw = np.array([1 if (z > .01 and x > -5.3) else 0 for x, z in P]); tm = steel(.36); blade = prism([(x, z) for x, z in P], -w, w, tm, 'blade', 0, 'y')
me = blade.data; n = len(P); base = np.array([v.co[:] for v in me.vertices]); jj = np.r_[jaw, jaw]; piv = np.array([-5.6, .5])
def bend(a):
    V = base.copy(); k = jj * np.clip((V[:, 0] - piv[0]) / 5.0, 0, 1.2) ** .5; A = a * k; dx, dz = V[:, 0] - piv[0], V[:, 2] - piv[1]; V[:, 0] = np.where(jj > 0, piv[0] + dx * np.cos(A) - dz * np.sin(A), V[:, 0]); V[:, 2] = np.where(jj > 0, piv[1] + dx * np.sin(A) + dz * np.cos(A), V[:, 2]); me.vertices.foreach_set('co', V.ravel().astype(np.float32)); me.update()
Q = [(0, .30), (-.10, -.32)] + [(-.36, -.40)] + sl(list(np.linspace(-.5, -2.28, 10)), -.36, -.42) + sl(list(np.linspace(-2.28, -.72, 10)), .36, .305) + [(-.62, .42), (-.50, .34), (-.36, .20), (-.20, .22)]
ins = prism(Q, -w * 1.32, w * 1.32, gold(), 'ins', .02, 'y'); floor(-6)
rig((-2, 0, 0), 1.0, 1.35); area((-4, -16, 3), (-3, 0, 0), 9, 900, (1, .93, .84), 3); area((3, -9, -5), (-1, 0, 0), 4, 260, (.6, .75, 1)); C = cam((3.6, -13, 4.5), (-2, 0, 0), 60, 9)
def step(t):
    x = 3.6 * (1 - ramp(t, .4, 2.2)); x = x if t < 2.0 else lerp(.0, 1.55, 0) + (1.55 * (1 - ramp(t, 2.2, 3.7)) if t >= 2.2 else 1.55)
    x = lerp(4.4, 1.55, ramp(t, .3, 2.0)) if t < 2.2 else 1.55 * (1 - ramp(t, 2.2, 3.6)); ins.location = (x, 0, 0)
    b = .085 * (ramp(t, 2.2, 2.7) - .72 * ramp(t, 3.35, 3.62)); bend(b)
    u = t / 7; C.location = (HV(4.2, 5.0) - .9 * u, -13 + 1.6 * u, 4.6 - .4 * u); look(C, (HV(-1.4, -1.9), 0, HV(-.7, -.15)))
run('clip', 7, step)
