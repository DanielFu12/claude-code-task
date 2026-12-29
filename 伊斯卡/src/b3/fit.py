"""标准刀片：各家刀杆的槽都放得进；专用刀片：只嵌得进自家的刀杆"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); X = HV((-4.7, 0, 4.7), (-5.4, 0, 5.4)); tints = [(.13, .14, .16), (.10, .16, .20), (.20, .15, .11)]; Hs = []
MODE = os.environ.get('MODE', 'std')
for k in range(3): h = holder(mat(f'h{k}', tints[k], .9, .36, .07, 80), 'X' if (MODE == 'own' and k == 1) else 'C', rot=45 if not (MODE == 'own' and k == 1) else 15, clear=.05); h.location = (X[k], 0, 0); Hs.append(h)
G = insert('C' if MODE == 'std' else 'X', m=gold()); s = area((0, -1, 9), (0, 1, 0), 3, 0, (1, .85, .6)); rig((0, 0, 0), 1.3, 1.9); C = cam((0, -10, 15.5), (0, .4, 0), HV(62, 47), 11)
def step(t):
    if MODE == 'std':
        K = [(0, 0), (.95, 0), (1.55, 1), (2.45, 1), (3.05, 2), (9, 2)]; a = next(i for i in range(5) if K[i][0] <= t < K[i + 1][0]); u = eio((t - K[a][0]) / (K[a + 1][0] - K[a][0])); p = lerp(K[a][1], K[a + 1][1], u); x = lerp(X[0], X[2], p / 2); mv = K[a][1] != K[a + 1][1]; z = 2.4 * math.sin(math.pi * u) if mv else 0
        if t < .5: z = 2.6 * (1 - eo(t / .5))
        rot = 45
    else:                                                           # 在通用槽上比一比，嵌不进；到自家刀杆，一下就位
        x = lerp(X[0], X[1], ramp(t, 1.75, 2.5)); z = 1.05 + 1.8 * (1 - eo(t / .6)) - .10 * abs(math.sin((t - .7) * 9)) * (.7 < t < 1.6); z = z if t < 2.5 else 1.05 * (1 - eo((t - 2.55) / .35)) if t > 2.55 else 1.05; rot = lerp(45, 15, ramp(t, 1.75, 2.5)) + 10 * math.sin((t - .7) * 9) * (.7 < t < 1.6)
    G.location = (x + IC.x, IC.y, IC.z + z); G.rotation_euler = (0, 0, math.radians(rot)); s.location = (x + 1.5, -1, 9); s.data.energy = 260; u = t / 4.4; C.location = (HV(.9, 1.2) - .5 * u, HV(-13, -10.5) + .6 * u, HV(24, 15.5) - .6 * u); look(C, (HV(1.3, 1.2), HV(-2.4, -1.2), 0))
run('fit_' + MODE, 4.6, step)
