"""母题“合奏”：微缩乐团（木头小人 + 椅子 + 谱架 + 乐器）。每种状态按竖、横两种画幅各渲一张高清静帧，光波在合成时由 src/ensemble.py 按座位坐标画上去。
PYTHONPATH=<bpy> python3 src3d/orch3d.py <状态…> → work/orch/<状态>_<v|h>.jpg 和 seats_<v|h>.json（每个座位的屏幕坐标、深度比例）"""
from base3d import *
from bpy_extras.object_utils import world_to_camera_view
OUT = os.path.join(WORK, 'orch'); os.makedirs(OUT, exist_ok=True)
# 一排排弧形座位：(半径, 人数, 台阶高, 半张角)
ROWS = [(2.75, 9, 0.0, 74), (4.15, 12, 0.0, 70), (5.55, 13, 0.32, 62), (6.95, 13, 0.70, 56)]


def layout(rows=ROWS):
    S_ = []
    for j, (r, n, z, sp) in enumerate(rows):
        for i in range(n): a = math.radians(-sp + 2 * sp * i / (n - 1)); S_.append((j, i, n, r * math.sin(a), r * math.cos(a), z, a))
    return S_


def kind(j, i, n):
    u = i / (n - 1)
    if j == 0: return 'violin' if u < 0.62 else 'cello'
    if j == 1: return 'violin' if u < 0.55 else 'viola' if u < 0.72 else 'cello' if u < 0.9 else 'bass'
    if j == 2: return 'flute' if u < 0.38 else 'clar' if u < 0.72 else 'bassoon'
    return 'timp' if u < 0.16 else 'horn' if u < 0.52 else 'trump'


def mats():
    M = {}; M['floor'] = wood('floor', (0.42, 0.235, 0.105), (0.27, 0.135, 0.055), 0.24, (0.25, 3.2, 1), 0.5); M['riser'] = wood('riser', (0.34, 0.185, 0.085), (0.21, 0.105, 0.045), 0.34, (0.3, 3.0, 1)); M['hall'] = flat('hall', (0.020, 0.024, 0.040), 0.8)
    M['body'] = flat('body', (0.030, 0.033, 0.045), 0.42); M['head'] = wood('head', (0.80, 0.60, 0.40), (0.68, 0.47, 0.29), 0.42, (1.2, 1.2, 3)); M['new'] = flat('new', (0.075, 0.24, 0.52), 0.42); M['red'] = flat('red', (0.55, 0.07, 0.05), 0.42); M['green'] = flat('green', (0.05, 0.32, 0.24), 0.42)
    M['chair'] = flat('chair', (0.11, 0.07, 0.045), 0.5); M['seat'] = flat('seat', (0.40, 0.05, 0.05), 0.7); M['grey'] = flat('grey', (0.17, 0.18, 0.20), 0.75); M['metal'] = flat('metal', (0.16, 0.16, 0.17), 0.35, metallic=0.9); M['paper'] = flat('paper', (0.90, 0.86, 0.74), 0.7, 0.10); M['ink'] = flat('ink', (0.03, 0.03, 0.03), 0.9)
    M['fiddle'] = wood('fiddle', (0.52, 0.17, 0.045), (0.32, 0.085, 0.02), 0.22, (1.5, 1.5, 6), 0.6); M['brass'] = flat('brass', (0.92, 0.60, 0.20), 0.24, metallic=1.0); M['copper'] = flat('copper', (0.80, 0.33, 0.16), 0.28, metallic=1.0); M['wind'] = flat('wind', (0.02, 0.02, 0.022), 0.25); M['silver'] = flat('silver', (0.75, 0.77, 0.8), 0.2, metallic=1.0); M['white'] = flat('white', (0.86, 0.85, 0.80), 0.6); return M


BODY = [(0, 0.34), (0.19, 0.34), (0.215, 0.40), (0.20, 0.62), (0.165, 0.82), (0.10, 0.92), (0.0, 0.94)]
def fiddle(M, L, th):
    """提琴：两个扁球 + 琴颈"""
    g = D.objects.new('f', None); C.collection.objects.link(g)
    for z, r in ((0.0, 0.25), (0.33, 0.19)):
        b = ball(1, M['fiddle']); b.scale = (r * L, th * L, r * L * 1.05); b.location = (0, 0, z * L); par(b, g)
    n = box(0.05 * L, 0.05 * L, 0.62 * L, M['ink'], 0); n.location = (0, -0.03 * L, 0.72 * L); par(n, g); return g


def instrument(M, k, body):
    if k in ('violin', 'viola'):
        f = fiddle(M, 0.46 if k == 'violin' else 0.52, 0.16); f.location = (0.13, -0.27, 0.80); f.rotation_euler = (math.radians(-62), math.radians(20), math.radians(28)); par(f, body); b = tube([(-0.34, -0.40, 0.70), (0.30, -0.36, 0.98)], 0.010, M['paper']); par(b, body)
    elif k in ('cello', 'bass'):
        f = fiddle(M, 0.92 if k == 'cello' else 1.25, 0.20); f.location = (0.0, -0.34, 0.33 if k == 'cello' else 0.40); f.rotation_euler = (math.radians(14), 0, 0); par(f, body); b = tube([(-0.42, -0.52, 0.55), (0.36, -0.50, 0.62)], 0.012, M['paper']); par(b, body)
    elif k == 'flute': b = tube([(-0.12, -0.24, 0.98), (0.44, -0.30, 0.93)], 0.018, M['silver']); par(b, body)
    elif k in ('clar', 'bassoon'):
        L = 1 if k == 'clar' else 1.4; b = tube([(0, -0.20, 0.98), (0.02, -0.42 * L, 0.98 - 0.46 * L)], 0.024 * L, M['wind'] if k == 'clar' else M['fiddle']); par(b, body)
    elif k == 'horn':
        bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.028); o = C.object; o.data.materials.append(M['brass']); o.location = (0.12, -0.26, 0.66); o.rotation_euler = (math.pi / 2, 0, 0.3); par(o, body); c = lathe([(0.02, 0), (0.05, 0.10), (0.15, 0.17)], M['brass']); c.location = (0.22, -0.20, 0.58); c.rotation_euler = (0, math.radians(110), 0.3); par(c, body)
    elif k == 'trump':
        b = tube([(0, -0.20, 0.96), (0.0, -0.62, 0.92)], 0.020, M['brass']); par(b, body); c = lathe([(0.02, 0), (0.035, 0.07), (0.10, 0.14)], M['brass']); c.location = (0, -0.60, 0.92); c.rotation_euler = (math.radians(95), 0, 0); par(c, body)
    elif k == 'timp':
        c = lathe([(0, 0.06), (0.16, 0.10), (0.30, 0.28), (0.33, 0.50), (0.33, 0.52), (0.0, 0.52)], M['copper']); c.location = (0, -0.56, 0); par(c, body); w = lathe([(0, 0.525), (0.31, 0.525)], M['white']); w.location = (0, -0.56, 0); par(w, body)
        for d in (-1, 1): b = tube([(0.16 * d, -0.18, 0.74), (0.10 * d, -0.52, 0.60)], 0.012, M['paper']); par(b, body)


def player(M, x, y, z, a, k, mat='body', chair='chair', person=True, stand=True, seatm='seat', jit=0.0):
    """一个座位：椅子 + 人 + 乐器 + 谱架。a：朝向指挥（原点）"""
    g = D.objects.new('g', None); C.collection.objects.link(g)
    s = box(0.44, 0.42, 0.05, M[seatm], 0.015); s.location = (0, 0, 0.31); par(s, g); b = box(0.44, 0.04, 0.40, M[seatm], 0.015); b.location = (0, 0.21, 0.58); par(b, g)
    for dx in (-0.18, 0.18):
        for dy in (-0.17, 0.17): l = box(0.03, 0.03, 0.30, M[chair], 0); l.location = (dx, dy, 0.15); par(l, g)
    if person:
        p = D.objects.new('p', None); C.collection.objects.link(p); par(p, g); b = lathe(BODY, M[mat], 28); par(b, p); h = ball(0.165, M['head']); h.location = (0, -0.015, 1.05); par(h, p); lap = ball(1, M[mat]); lap.scale = (0.20, 0.24, 0.085); lap.location = (0, -0.16, 0.41); par(lap, p); instrument(M, k, p); p.rotation_euler = (0, 0, jit)
    if stand and k != 'timp':
        q = D.objects.new('q', None); C.collection.objects.link(q); par(q, g); q.location = (0, -0.80, 0); t = tube([(0, 0, 0), (0, 0, 0.66)], 0.012, M['metal']); par(t, q); f = lathe([(0, 0), (0.13, 0.0), (0.02, 0.05), (0, 0.05)], M['metal'], 16); par(f, q)
        pl = box(0.44, 0.012, 0.30, M['metal'], 0); pl.location = (0, 0.01, 0.72); pl.rotation_euler = (math.radians(-38), 0, 0); par(pl, q); pp = box(0.38, 0.006, 0.25, M['paper'], 0); pp.location = (0, 0.022, 0.73); pp.rotation_euler = (math.radians(-38), 0, 0); par(pp, q)
    g.location = (x, y, z); g.rotation_euler = (0, 0, -a); return g


def conductor(M, mat='body', person=True):
    pod = lathe([(0, 0), (0.62, 0), (0.62, 0.20), (0.60, 0.22), (0, 0.22)], M['riser'], 40); pod.location = (0, 0.1, 0)
    if not person: return
    g = D.objects.new('c', None); C.collection.objects.link(g); b = lathe([(0, 0), (0.17, 0), (0.18, 0.03), (0.15, 0.40), (0.20, 0.86), (0.16, 1.14), (0.08, 1.24), (0, 1.25)], M[mat]); par(b, g); h = ball(0.165, M['head']); h.location = (0, 0, 1.38); par(h, g)
    for d, e in ((-1, (-0.46, 0.30, 1.42)), (1, (0.50, 0.34, 1.56))): a = tube([(0.15 * d, 0, 1.08), (0.36 * d, 0.12, 1.10), e], 0.050, M[mat]); par(a, g); k = ball(0.058, M['head']); k.location = e; par(k, g)
    w = tube([(0.50, 0.34, 1.56), (0.66, 0.62, 1.86)], 0.010, M['white']); par(w, g); g.location = (0, 0.1, 0.22)


def build(state, vert):
    s = clear(*((1080, 1920) if vert else (1920, 1080)), int(os.environ.get('SPP', '48')), 4, int(os.environ.get('PCT', '100'))); M = mats(); R = random.Random(4)
    # 舞台：木地板圆台 + 两级弧形台阶 + 暗厅
    f = lathe([(0, -0.05), (9.2, -0.05), (9.2, 0.0), (0, 0.0)][::-1], M['floor'], 96, smooth=False); f.location = (0, 2.6, 0)
    for r0, z in ((4.86, 0.32), (6.26, 0.70)):
        n = 72; a = np.linspace(math.radians(-80), math.radians(80), n); vs = []; fs = []
        for th in a:
            for r, zz in ((r0, 0), (r0, z), (8.0, z), (8.0, 0)): vs.append((r * math.sin(th), r * math.cos(th), zz))
        for i in range(n - 1):
            for q in range(3): fs.append((i * 4 + q, i * 4 + q + 1, i * 4 + q + 5, i * 4 + q + 4))
        fs += [(0, 1, 2, 3), ((n - 1) * 4 + 3, (n - 1) * 4 + 2, (n - 1) * 4 + 1, (n - 1) * 4)]; me = D.meshes.new('r'); me.from_pydata(vs, [], fs); link('r', me, M['riser'], False)
    g = box(600, 600, 0.1, M['hall'], 0); g.location = (0, 0, -0.55)
    seats = layout(); gone = set(); newm = {}; empty = False; cond = 'body'; condp = True; chairm = 'seat'; extra = []
    if state == 'one': gone = {(1, 4)}                       # 走了一个人
    if state == 'baton': cond = 'new'                         # 只换指挥
    if state == 'front': cond = 'new'; newm = {(0, i): 'new' for i in range(9)}   # 指挥和第一排都换了
    if state == 'empty': empty = True; condp = False           # 只剩椅子
    if state == 'grey': chairm = 'grey'; empty = True; condp = False
    if state == 'grey1': chairm = 'grey'; gone = {(j, i) for j, i, *_ in seats} - {(1, 4)}; condp = False; newm = {(1, 4): 'new'}
    if state == 'flood':                                       # 涌进来一大批新人
        for j, i, *_ in seats:
            if R.random() < 0.55: newm[(j, i)] = 'new'
        for r, n, z, sp in ((3.45, 10, 0.0, 70), (4.72, 7, 0.0, 60), (6.24, 11, 0.70, 52), (7.7, 14, 0.70, 56), (8.6, 9, 0.0, 74)):
            for i in range(n): a = math.radians(-sp + 2 * sp * i / (n - 1) + R.uniform(-3, 3)); rr = r + R.uniform(-.12, .12); extra.append((rr * math.sin(a), rr * math.cos(a), z if r > 4 and r < 8.2 else 0.0, a + R.uniform(-.5, .5), R.choice(['violin', 'flute', 'horn', 'clar', 'cello'])))
    for j, i, n, x, y, z, a in seats:
        ok = not empty and (j, i) not in gone; player(M, x, y, z, a, kind(j, i, n), newm.get((j, i), 'body'), person=ok, seatm=chairm, jit=R.uniform(-.22, .22))
    for x, y, z, a, k in extra: player(M, x, y, z, a, k, 'new', stand=False, jit=R.uniform(-.5, .5))
    conductor(M, cond, condp)
    dim = state in ('grey', 'grey1'); K = 0.35 if dim else 1.0; warm = (0.75, 0.83, 1.0) if dim else (1.0, 0.80, 0.56)
    light((0, 1.0, 13), (0, 3.6, 0), 3000 * K, 2.2, warm, 'SPOT', 66, 0.85); light((-8, -6, 8), (0, 3.5, 0.5), 1000 * K, 3, warm, gloss=False); light((9, 12, 8), (0, 4, 0.6), 1700 * K, 3, (0.36, 0.58, 1.0), gloss=False); light((-8, 13, 7), (0, 5, 0.6), 1100 * K, 3, (0.40, 0.60, 1.0), gloss=False)
    if vert: cam = camera((0, -9.6, 18.6), (0, 3.2, 0.2), 62, (0, -0.10))
    else: cam = camera((0, -13.4, 9.6), (0, 3.4, 0.35), 47, (0, -0.02))
    C.view_layer.update(); J = []
    rx, ry = (1080, 1920) if vert else (1920, 1080)
    for j, i, n, x, y, z, a in seats:
        p = world_to_camera_view(s, cam, Vector((x, y, z + 1.05))); q = world_to_camera_view(s, cam, Vector((x, y, z + 0.0))); J.append(dict(row=j, i=i, n=n, kind=kind(j, i, n), x=p.x * rx, y=(1 - p.y) * ry, yf=(1 - q.y) * ry, d=p.z))
    p = world_to_camera_view(s, cam, Vector((0.50, 0.44, 1.80))); q = world_to_camera_view(s, cam, Vector((0, 0.1, 1.6))); json.dump(dict(seats=J, baton=(p.x * rx, (1 - p.y) * ry), cond=(q.x * rx, (1 - q.y) * ry)), open(os.path.join(OUT, 'seats_%s.json' % ('v' if vert else 'h')), 'w'))


if __name__ == '__main__':
    for st in sys.argv[1:]:
        for v in ((True, False) if not os.environ.get('ONLY') else (os.environ['ONLY'] == 'v',)):
            p = os.path.join(OUT, '%s_%s.jpg' % (st, 'v' if v else 'h')); build(st, v); shoot(p); print('done', p, flush=True)
