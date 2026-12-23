"""包子：一笼好的、一笼皮皱了的（个头小一点），以及从“皱得厉害”到“只皱一点点”的一排。静帧。
PYTHONPATH=<bpy> python3 src3d/bun3d.py good bad row_v row_h → work/bun/*.jpg"""
from base3d import *
from mathutils import noise
OUT = os.path.join(WORK, 'bun'); os.makedirs(OUT, exist_ok=True)


def mats():
    M = {}; m = flat('dough', (0.90, 0.85, 0.75), 0.55, spec=0.25); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (0.10, 0.07, 0.04); b.inputs['Subsurface Scale'].default_value = 0.35; M['dough'] = m
    m = flat('dough2', (0.80, 0.72, 0.58), 0.42, spec=0.35); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.10, 0.07, 0.04); b.inputs['Subsurface Scale'].default_value = 0.3; M['dough2'] = m
    M['bam'] = wood('bam', (0.68, 0.46, 0.22), (0.50, 0.31, 0.13), 0.45, (0.4, 0.4, 7)); M['slat'] = wood('slat', (0.62, 0.43, 0.21), (0.44, 0.28, 0.12), 0.5, (0.4, 6, 2)); M['table'] = wood('table', (0.16, 0.085, 0.045), (0.09, 0.045, 0.022), 0.35, (0.25, 2.6, 1)); M['paper'] = flat('paper', (0.82, 0.78, 0.68), 0.8); return M


def bun(M, r=0.62, wr=0.0, seed=1, folds=18):
    """wr：0 光滑，1 皱得厉害（皮起皱、塌一点、个头小、色发暗）"""
    n, m = 220, 90; vs = []; fs = []; sd = seed * 7.31; rr = r * (1 - 0.20 * wr); hh = 0.74 * (1 - 0.26 * wr)
    for j in range(m + 1):
        u = j / m; ph = u * math.pi / 2; R0 = math.cos(ph) ** 0.80; Z0 = math.sin(ph) ** 0.92
        for i in range(n):
            th = 2 * math.pi * i / n; tw = th + 1.5 * u ** 3; pl = max(0.0, (u - 0.42) / 0.58) ** 1.2 * (1 - max(0, (u - 0.93) / 0.07)); R_ = R0 * (1 + 0.075 * pl * math.cos(folds * tw)); z = Z0 + 0.035 * pl * math.cos(folds * tw) - 0.075 * math.exp(-((1 - u) / 0.055) ** 2)
            x, y = R_ * math.cos(th), R_ * math.sin(th); v = Vector((x, y, z))
            if wr > 0:
                q = v * 2.3 + Vector((sd, sd * .7, 0)); w = Vector((noise.noise(q), noise.noise(q + Vector((5, 1, 2))), noise.noise(q + Vector((1, 7, 3))))) * 0.9; f = noise.noise(v * 5.2 + w * 2.0 + Vector((sd, 0, 3))); g = noise.noise(v * 11 + w * 2.6 + Vector((0, sd, 1))); rid = (1 - abs(f) * 2.4); rg = (1 - abs(g) * 2.4); d = 0.075 * wr * (rid - 0.5) + 0.030 * wr * (rg - 0.5) - 0.05 * wr * max(0, noise.noise(v * 1.7 + Vector((sd, 4, 4))))
                v = v * (1 + d)
            vs.append((v.x * rr, v.y * rr, max(0, v.z) * rr * hh / 0.74 * 0.92))
    for j in range(m):
        for i in range(n): k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    fs.append(tuple(m * n + i for i in range(n))); me = D.meshes.new('bun'); me.from_pydata(vs, [], fs); return link('bun', me, M['dough2'] if wr > 0.55 else M['dough'])


def basket(M, R=2.25, h=0.62):
    for r0, z0, z1, t in ((R, 0, h, 0.09), (R + 0.075, 0.03, 0.17, 0.05), (R + 0.075, h - 0.20, h - 0.04, 0.05)):
        o = lathe([(r0, z0), (r0 + t, z0), (r0 + t, z1), (r0, z1), (r0, z0)], M['bam'], 96); [setattr(q, 'use_smooth', False) for q in o.data.polygons]
    for i in range(23):
        y = -R + (i + .5) * 2 * R / 23; L = 2 * math.sqrt(max(0.01, R * R - y * y)); s = box(L, 2 * R / 23 * 0.72, 0.05, M['slat'], 0.01); s.location = (0, y, 0.16)


def main(st):
    row = st.startswith('row'); rx, ry = dict(row_v=(1080, 900), row_h=(1800, 620)).get(st, (1200, 1000)); s = clear(rx, ry, int(os.environ.get('SPP', '32')), 4, int(os.environ.get('PCT', '100'))); M = mats(); t = box(60, 60, 0.1, M['table'], 0); t.location = (0, 0, -0.05); R = random.Random(3)
    if row:
        W_ = (0.95, 0.72, 0.50, 0.30, 0.16, 0.0)
        for i, w in enumerate(W_):
            if st == 'row_h': x, y = (i - 2.5) * 1.56, 0
            else: x, y = (i % 3 - 1) * 1.62, 1.05 - 2.0 * (i // 3)
            p = box(1.18, 1.18, 0.012, M['paper'], 0); p.location = (x, y, 0.006); p.rotation_euler = (0, 0, R.uniform(-.1, .1)); b = bun(M, 0.60, w, i + 3); b.location = (x, y, 0.012); b.rotation_euler = (0, 0, R.uniform(0, 6))
        if st == 'row_h': camera((0, -9.5, 6.2), (0, 0, 0.12), 39.5)
        else: camera((0, -8.4, 7.8), (0, 0.05, 0.10), 80)
        light((-6, -3, 7), (0, 0, 0), 700, 2.4, (1.0, 0.88, 0.72)); light((5, 6, 5), (0, 0, 0.3), 420, 3, (0.55, 0.72, 1.0), gloss=False)
    else:
        basket(M); bad = st == 'bad'; pos = [(0, 0)] + [(1.40 * math.cos(math.pi / 3 * k + .3), 1.40 * math.sin(math.pi / 3 * k + .3)) for k in range(6)]
        for i, (x, y) in enumerate(pos): b = bun(M, 0.66, (0.30 + 0.12 * R.random()) if bad else 0.0, i + 1); b.location = (x, y, 0.185); b.rotation_euler = (0, 0, R.uniform(0, 6))
        camera((0, -6.6, 6.4), (0, 0.02, 0.25), 56); light((-5, -2, 6), (0, 0, 0.3), 560, 1.8, (1.0, 0.88, 0.72)); light((4.5, 5, 4.5), (0, 0, 0.3), 380, 2.5, (0.60, 0.76, 1.0), gloss=False)
    shoot(os.path.join(OUT, st + '.jpg')); print('done', st, flush=True)


if __name__ == '__main__':
    for st in sys.argv[1:]: main(st)
