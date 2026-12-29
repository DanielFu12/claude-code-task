"""护城河：沙盘式的古堡与环绕的水。MODE=full 水面平稳，镜头缓推；MODE=dry 水位慢慢退下去"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
K = os.environ.get('MODE', 'full'); reset(10, 1.2); ST_ = mat('stone', (.30, .26, .21), 0, .82, .55, 9); RF = mat('roof', (.10, .055, .045), 0, .6, .3, 20); GR = mat('ground', (.045, .055, .032), 0, .95, .9, 5); MD = mat('mud', (.10, .075, .052), 0, .75, .9, 4)
def ringq(r0, r1, z0, z1, m, n=128, sq=.72):          # 方中带圆的环形坡面
    A = np.linspace(0, 2 * math.pi, n, endpoint=False); f = lambda a, r: (r * np.sign(math.cos(a)) * abs(math.cos(a)) ** sq, r * np.sign(math.sin(a)) * abs(math.sin(a)) ** sq); V = [(*f(a, r0), z0) for a in A] + [(*f(a, r1), z1) for a in A]; return obj('rq', V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
ringq(0.01, 4.6, 0, 0, GR); ringq(4.6, 5.3, 0, -1.5, MD); ringq(5.3, 7.6, -1.5, -1.5, MD); ringq(7.6, 8.4, -1.5, .05, MD); ringq(8.4, 60, .05, .4, GR)
def tower(x, y, r, h):
    lathe([(r * 1.10, 0), (r, .4), (r, h), (r * 1.16, h + .12), (r * 1.16, h + .42), (r * .9, h + .42), (r * .9, h + .2), (0, h + .2)], ST_, 'tw', 40).location = (x, y, 0)
    for k in range(8): a = 2 * math.pi * (k + .5) / 8; b = prism([(-.13 * r / .6, -.10), (.13 * r / .6, -.10), (.13 * r / .6, .10), (-.13 * r / .6, .10)], h + .40, h + .66, ST_, 'cr', .02); b.location = (x + r * 1.04 * math.cos(a), y + r * 1.04 * math.sin(a), 0); b.rotation_euler = (0, 0, a + math.pi / 2)
def wall(x0, y0, x1, y1, h):
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); g = [prism([(0, -.17), (L, -.17), (L, .17), (0, .17)], 0, h, ST_, 'w', .02)] + [prism([(x, -.17), (x + .24, -.17), (x + .24, -.02), (x, -.02)], h - .01, h + .24, ST_, 'c', .02) for x in np.arange(.3, L - .3, .48)]
    for o in g: o.location = (x0, y0, 0); o.rotation_euler = (0, 0, a)
q = 2.9
for s in ((-q, -q), (q, -q), (q, q), (-q, q)): tower(*s, .72, 2.7)
for a, b in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))): wall(*a, *b, 1.9)
for x in (-.75, .75): tower(x, -q - .15, .42, 2.5)
prism([(-1.5, .1), (1.3, .1), (1.3, 2.1), (-1.5, 2.1)], 0, 3.0, ST_, 'keep', .03); r = obj('rf', [(-1.6, 0, 3), (1.4, 0, 3), (1.4, 2.2, 3), (-1.6, 2.2, 3), (-1.0, 1.1, 4.2), (.8, 1.1, 4.2)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], RF, False)
gt = prism([(-.36, 0), (.36, 0), (.36, 1.0), (.25, 1.25), (0, 1.36), (-.25, 1.25), (-.36, 1.0)], -q - .45, -q - .12, mat('gate', (.02, .015, .012), 0, .8), 'gt', 0, 'y')
prism([(-.42, -8.5), (.42, -8.5), (.42, -3.0), (-.42, -3.0)], .10, .24, mat('wood', (.12, .07, .04), 0, .7, .6, 6, (1, 8, 1)), 'br', .02)
WM = mat('water', (.012, .030, .042), 0, .06, .10, 2.2, spec=.8); wn = WM.node_tree.nodes.new; mp = [n for n in WM.node_tree.nodes if n.type == 'MAPPING'][0]; W0 = obj('water', [(-8.6, -8.6, 0), (8.6, -8.6, 0), (8.6, 8.6, 0), (-8.6, 8.6, 0)], [(0, 1, 2, 3)], WM, False)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.color = (1, .70, .42); sun.angle = .05; so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(66), 0, math.radians(-52))
bg = bpy.context.scene.world.node_tree; nd = bg.nodes; tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); cr = nd.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .0; e[0].color = (.16, .085, .055, 1); e[1].position = .30; e[1].color = (.022, .045, .10, 1); bg.links.new(tc.outputs['Generated'], sx.inputs[0]); bg.links.new(sx.outputs[2], cr.inputs[0]); bg.links.new(cr.outputs[0], nd['Background'].inputs[0]); nd['Background'].inputs[1].default_value = .75
C = cam((12, -16, 8), (0, 0, 0), HV(56, 43))
def step(t):
    D = 5.5; u = t / D; W0.location = (0, 0, -.34 if K == 'full' else lerp(-.34, -1.36, ramp(t, .4, D - .3))); mp.inputs['Location'].default_value = (.12 * t, .08 * t, .10 * t)
    a = math.radians((-62 if K == 'full' else -50) + 9 * u); R = 21 - 1.8 * u; C.location = (R * math.cos(a), R * math.sin(a), 8.6 - .5 * u); look(C, (0, -.6, HV(.5, 1.2)))
run('moat_' + K, 5.5, step)
