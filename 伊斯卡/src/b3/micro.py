"""显微示意：棱角分明的碳化钨颗粒，由钴粘结在一起"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); rng = np.random.default_rng(7); wc = mat('wc', (.36, .38, .42), 1, .34, .10, 14); co = mat('co', (.80, .36, .10), 1, .34, .30, 9)
for i in range(330):
    x, y = rng.uniform(-9, 9), rng.uniform(-7, 11); s = rng.choice([.55, .8, 1.1], p=[.45, .38, .17]); h = rng.uniform(.5, .9) * s; L = s * rng.uniform(.9, 1.5); k = rng.uniform(.25, .5) * s
    tri = [(L * math.cos(a) + k * math.cos(a + 1.2 * q), L * math.sin(a) + k * math.sin(a + 1.2 * q)) for a in (0, 2.094, 4.189) for q in (-1, 1)]; o = prism(tri, -h, h, wc, 'g', .035 * s); o.location = (x, y, rng.uniform(-.7, .25)); o.rotation_euler = (rng.normal(0, .45), rng.normal(0, .45), rng.uniform(0, 6.3))
N = 160; X = np.linspace(-14, 14, N); Y = np.linspace(-12, 18, N); V = [(x, y, .02 + .22 * math.sin(x * 1.9 + 1.3 * math.sin(y)) * math.cos(y * 1.6)) for y in Y for x in X]; F = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(N - 1) for i in range(N - 1)]; obj('co', V, F, co)
rig((0, 0, 0), 1.0, 1.2); C = cam((0, -9, 7), (0, 0, 0), 52, 4.5)
def step(t): u = t / 5.5; C.location = (-2.4 + 3.4 * u, -9 + 1.5 * u, 6.6 - 1.4 * u); look(C, (-.6 + 1.2 * u, .3, HV(-.5, 0)))
run('micro', 5.5, step)
