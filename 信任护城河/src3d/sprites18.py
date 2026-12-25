# 透明底小道具：每个返回 (机位, 目标点, 镜头)，由 chute3d.py 载入
def _bottle(r, h, body, cap, band):
    lathe([(0, 0), (r * 0.92, 0), (r, 0.03), (r, h * 0.74), (r * 0.62, h * 0.86), (r * 0.60, h * 0.90)], body, 40); lathe([(r * 0.70, h * 0.88), (r * 0.72, h * 0.89), (r * 0.72, h * 1.04), (r * 0.66, h * 1.06), (0, h * 1.06)], cap, 40)
    lathe([(r * 1.006, h * 0.16), (r * 1.012, h * 0.17), (r * 1.012, h * 0.62), (r * 1.006, h * 0.63)], band, 40)
def sp_drug_a(): _bottle(0.34, 0.95, flat('b', (0.93, 0.93, 0.94), 0.3), flat('c', (0.80, 0.50, 0.05), 0.35), flat('l', (0.88, 0.56, 0.08), 0.45)); return (0.0, -4.2, 1.25), (0, 0, 0.50), 100
def sp_drug_b(): _bottle(0.34, 0.95, flat('b', (0.93, 0.93, 0.94), 0.3), flat('c', (0.55, 0.60, 0.68), 0.35), flat('l', (0.42, 0.50, 0.62), 0.45)); return (0.0, -4.2, 1.25), (0, 0, 0.50), 100
def sp_stent():
    """支架：一圈圈锯齿形金属环，用短杆连起来"""
    m = flat('st', (0.78, 0.80, 0.86), 0.18, metallic=1.0); R = 0.30; n = 8
    for k in range(9):
        x = -1.0 + k * 0.25; tube([(x + (0.085 if i % 2 else -0.085), R * math.cos(2 * math.pi * (i + (k % 2)) / (2 * n)), R * math.sin(2 * math.pi * (i + (k % 2)) / (2 * n))) for i in range(2 * n + 1)], 0.024, m)
        if k < 8:
            for j in range(0, n, 2): a = 2 * math.pi * (2 * j + 1 + (k % 2)) / (2 * n); tube([(x + 0.085, R * math.cos(a), R * math.sin(a)), (x + 0.165, R * math.cos(a + 2 * math.pi / (2 * n) * 0), R * math.sin(a))], 0.017, m)
    return (-1.4, -5.4, 1.6), (0, 0, 0), 82
def sp_inflator():
    """气体发生器：圆饼形金属罐，侧面一圈出气孔"""
    m = flat('i', (0.60, 0.63, 0.68), 0.25, metallic=0.95); lathe([(0, 0), (0.40, 0), (0.44, 0.04), (0.44, 0.13), (0.62, 0.14), (0.62, 0.175), (0.44, 0.185), (0.44, 0.36), (0.40, 0.42), (0.16, 0.42), (0.15, 0.47), (0, 0.47)], m, 64, smooth=False)
    for i in range(18): a = 2 * math.pi * i / 18; at(ball(0.026, M['ink']), 0.436 * math.cos(a), 0.436 * math.sin(a), 0.28)
    for i in range(4): a = 2 * math.pi * i / 4 + 0.6; q = lathe([(0, 0), (0.035, 0), (0.035, 0.006)], M['ink'], 16); at(q, 0.56 * math.cos(a), 0.56 * math.sin(a), 0.172)
    at(box(0.12, 0.10, 0.05, M['handle'], 0.01), 0, 0, 0.49); return (0.4, -4.0, 2.5), (0, 0, 0.19), 95
def sp_pad():
    """刹车片：钢背 + 摩擦材料，两片一前一后"""
    for d, (x, y, r) in enumerate(((0.10, 0.34, 0.10), (-0.10, 0, -0.06))):
        g = empty()
        for w, h, t, m, yy in ((1.25, 0.56, 0.05, M['steel'], 0.05), (1.05, 0.46, 0.13, flat('fr%d' % d, (0.075, 0.075, 0.085), 0.9), -0.04)):
            bm = bmesh.new(); N = 24; f = []
            for i in range(N + 1): a = math.radians(-28 + 56 * i / N); f.append(((2.0 - h / 2 + h) * math.sin(a) * w / 1.9, (2.0 + h / 2) * math.cos(a) - 2.0))
            for i in range(N + 1): a = math.radians(28 - 56 * i / N); f.append(((2.0 - h / 2) * math.sin(a) * w / 1.9, (2.0 - h / 2) * math.cos(a) - 2.0))
            vs = [bm.verts.new((px, yy - t / 2, pz)) for px, pz in f]; fc = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[fc]); bmesh.ops.translate(bm, vec=(0, t, 0), verts=[e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.008, segments=1, affect='EDGES'); me = D.meshes.new('p'); bm.to_mesh(me); bm.free(); par(link('p', me, m, False), g)
        s_ = box(0.02, 0.02, 0.44, M['ink'], 0); par(at(s_, 0, -0.106, 0.0), g); at(g, x, y, 0.35, (0, 0, r))
    return (0.9, -4.0, 1.5), (0, 0.1, 0.36), 82
def sp_washer():
    """一壶玻璃水"""
    b = flat('jug', (0.10, 0.42, 0.85), 0.12, spec=0.6); at(box(0.62, 0.36, 0.84, b, 0.09, seg=4), 0, 0, 0.42); at(lathe([(0.12, 0), (0.11, 0.12)], b, 24), 0.16, 0, 0.82); at(lathe([(0.14, 0), (0.14, 0.13), (0.12, 0.15), (0, 0.15)], M['white'], 24), 0.16, 0, 0.91); tube([(-0.24, 0, 0.80), (-0.24, 0, 1.0), (-0.12, 0, 1.06), (0.08, 0, 0.98)], 0.045, b, smooth=True)
    at(box(0.50, 0.01, 0.42, M['white'], 0.0), 0, -0.182, 0.40); at(box(0.50, 0.012, 0.10, flat('lb', (0.10, 0.42, 0.85), 0.4), 0), 0, -0.184, 0.53); return (1.1, -4.0, 1.5), (0, 0, 0.52), 95
def sp_pack(): Pack(1.0); return (-0.9, -4.0, 1.35), (0.03, 0, 0.46), 105
def sp_packopen(): Pack(1.0, opened=True); return (-0.5, -4.0, 1.25), (0, 0, 0.44), 88
def sp_chute():
    c = Canopy(); c.set(1.0, 0.01, 1.0); at(c.g, 0, 0, 3.55); Man('blue', 'red', 0.62, True).put(0, 0.0, -0.92, 0.25); return (1.6, -13, 1.4), (0, 0, 2.05), 68
def sp_umbrella(): u = Umbrella(1.0); at(u.g, 0, 0, 1.0, (0.10, 0.22, 0)); return (0.6, -5.0, 1.0), (0.02, 0, 0.98), 72
def sp_jumper(): Man('blue', 'red', 1.0, True).put(0, 0, 0, -0.75); return (0, -5, 1.4), (0, 0, 0.80), 88
def sp_rigger(): Man('teal', 'gold', 1.0, False).put(0, 0, 0, 0.35); return (0, -5, 1.4), (0, 0, 0.80), 88
def sp_buyer(): Man('grey', 'cream', 1.0, False).put(0, 0, 0, 0.3); return (0, -5, 1.4), (0, 0, 0.80), 88
def sp_mat():
    for i in range(3): at(box(2.4, 1.3, 0.15, M[('blue', 'umb2', 'blue')[i]], 0.05, seg=4), 0, 0, 0.08 + i * 0.155)
    return (1.0, -5.5, 1.7), (0, 0, 0.2), 62


def sprite(k):
    clear(900, 900, 48, 4); mats(); s = C.scene; s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.world.node_tree.nodes['Background'].inputs[0].default_value = (0.10, 0.12, 0.17, 1)
    a, b, l = globals()['sp_' + k](); camera(a, b, l); light((-3.5, -3.5, 4.5), b, 420, 2.2, (1.0, 0.90, 0.78)); light((3.6, 1.8, 3.0), b, 380, 1.6, (0.55, 0.74, 1.0)); light((2.5, -4.5, 0.8), b, 60, 3)
    p = os.path.join(HERE, '..', 'media', 'sp', k + '.png'); shoot(p); print('sprite', k, flush=True)
