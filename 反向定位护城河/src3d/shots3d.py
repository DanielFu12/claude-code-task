# 三维镜头表（由 tower3d.py exec 载入）。每个镜头：t=0 是对应句子的场景起点（与 video.py 的 gap0 一致），动作时刻绑旁白里的词。
sys.path.insert(0, os.path.join(HERE, '..', 'src')); sys.argv, _av = [sys.argv[0], os.path.join(HERE, '..', 'work')], sys.argv
from timeline import TL
sys.argv = _av; tl = TL(os.path.join(HERE, '..', 'work')); _ids = [s['id'] for s in tl.d['segs']]; _pv = dict(zip(_ids[1:], _ids)); _nx = dict(zip(_ids, _ids[1:]))
HITS = json.load(open(os.path.join(HERE, '..', 'work', 'hits.json'))) if os.path.exists(os.path.join(HERE, '..', 'work', 'hits.json')) else {}
def g0(l): return (tl.E(_pv[l]) + tl.T(l)) / 2
def span(l, last=None): z = last or l; return ((g0(_nx[z]) if z in _nx else tl.E(z) + 3) - g0(l)) + 0.1
def wt(l, w, nth=0, base=None): return tl.WT(l, w, nth=nth) - g0(base or l)


def drop(t, t0, h=4.2, d=0.42):
    """从上面落下来：返回 (z 位移, 是否隐藏)"""
    if t < t0: return h, True
    u = (t - t0) / d
    if u < 1: return h * (1 - u * u), False
    v = t - t0 - d; return 0.10 * abs(math.sin(9 * v)) * math.exp(-6 * v), False


def pose(T_, x, th, skip=(), tilt=0.0, piv=0.0, fall=None):
    for b in T_:
        if b not in skip: b.set(lean(x, 0, th, b.p.z, tilt, piv))


def find(T_, k, j=0): return next(b for b in T_ if b.layer == k and b.j == j)
def people(xs, mat='peg'): return [peg(p, m) for p, m in xs]
def pegset(o, p, hide=False, s=1.0, rz=0.0):
    o.location = p; o.scale = (s, s, s); o.rotation_euler = (rz, 0, 0); o.hide_render = hide
    for c in o.children: c.hide_render = hide


def pull(t, t0, dist, d=1.3): return -dist * ez(t, t0, t0 + d)


# ── 片名：高塔，塔底金色那块被抽出一半，塔身轻晃 ──
def sh_title():
    stage(cam=(6.5, -18.5, 4.2), tgt=(0.1, 0, 3.0), lens=80); T_ = tower(0.9, 0, 10, labels={}, seed=5); b = find(T_, 0); b.o.data.materials[0] = MAT['goldg']
    def an(t):
        GL['goldg'].default_value = 0.25 * ez(t, 0.3, 1.2); th = -0.022 * ez(t, 0.5, 1.8) + wob(t, 1.6, 0.014, 1.0, 0.7); pose(T_, 0.9, th, (b,), piv=BH); b.set(off=(pull(t, 0.4, 1.7, 1.5), 0, 0))
    return 3.6, an


def sh_p4():
    """左边空桌：放一块多一块；右边高塔：抽两块，塔晃"""
    stage(cam=(2.6, -21.5, 6.2), tgt=(0, 0, 3.0), lens=66); X = 2.75; T_ = tower(X, 0, 10, labels={0: ('老收入', 'gold', 0.52), 2: ('老客人', 'gold', 0.52)}, seed=3)
    N_ = [Blk((-2.9, 0, (k + .5) * BH), 0.02 * (-1) ** k, 'blue', '新做法' if k == 0 else None, lcol='white', lsize=0.52) for k in range(2)]
    a, b = find(T_, 0), find(T_, 2); t1, t2 = wt('p4', '放上一块'), wt('p4', '就多一块'); q0, q1, q2, w = wt('p4', '抽掉几块'), wt('p4', '少收一笔'), wt('p4', '少来一批'), wt('p4', '老塔先晃')
    def an(t):
        for k, tt in enumerate((t1, t2)): z, h = drop(t, tt - 0.1); N_[k].set(off=(0, 0, z), hide=h)
        th = -0.018 * ez(t, q1, q1 + 1) - 0.020 * ez(t, q2, q2 + 1) + wob(t, q1 + 0.5, 0.010) + wob(t, q2 + 0.5, 0.014) + wob(t, w, 0.045, 0.85, 0.35)
        pose(T_, X, th, (a, b), piv=BH); a.set(off=(pull(t, q1, 2.0), -0.15 * ez(t, q1, q1 + .6), 0)); b.set(lean(X, 0, th, b.p.z, 0, BH), off=(pull(t, q2, 1.45), -0.1 * ez(t, q2, q2 + .6), 0))
    return span('p4'), an


def sh_p8():
    """塔 + 三处依次亮：金色底块发光 → 抽出一截 → 小人跑来按住"""
    stage(tgt=(0.1, 0, 2.95), lens=78); X = 1.0; T_ = tower(X, 0, 10, seed=7); b = find(T_, 0); b.o.data.materials[0] = MAT['goldg']; p_ = peg((-4, -2.2, 0), 'pegr', 1.5)
    q = [wt('p8', '会碰到'), wt('p8', '丢不丢'), wt('p8', '谁会站')]
    def an(t):
        GL['goldg'].default_value = 0.35 * ez(t, q[0], q[0] + .5) * (0.75 + 0.25 * math.cos((min(t, q[2] + 2) - q[0]) * 3)) if t > q[0] else 0
        pl_ = -1.35 * ez(t, q[1], q[1] + 1.1) + 0.9 * ez(t, q[2] + .7, q[2] + 1.3); th = -0.02 * ez(t, q[1] + .2, q[1] + 1.2) + 0.012 * ez(t, q[2] + .7, q[2] + 1.4) + wob(t, q[1] + .6, 0.012); pose(T_, X, th, (b,), piv=BH); b.set(off=(pl_, 0, 0))
        k = ez(t, q[2] - .1, q[2] + .8); x = -4.6 + 1.75 * k + 0.0; pegset(p_, (x + (0.9 * ez(t, q[2] + .7, q[2] + 1.3)) , -0.4, 0.10 * abs(math.sin(k * 9)) * (1 - k)), t < q[2] - .1)
    return span('p8'), an


def sh_a1():
    """低机位近看塔底，金色块发光"""
    stage(cam=(5.0, -12.0, 1.9), tgt=(0.5, 0, 1.75), lens=62); X = 0.8; T_ = tower(X, 0, 10, seed=7); b = find(T_, 0); b.o.data.materials[0] = MAT['goldg']; w = wt('a1', '会碰到')
    def an(t):
        GL['goldg'].default_value = 0.45 * ez(t, w - .2, w + .4); pose(T_, X, 0, (b,)); b.set(off=(-0.5 * ez(t, w, w + 1.0), 0, 0))
    return span('a1'), an


def sh_a2():
    """Instagram 的塔：塔顶加一块"""
    stage(tgt=(0, 0, 3.25), lens=78); X = 0.0; T_ = tower(X, 0, 9, labels={8: ('照片', 'wood', 0.5), 6: ('广告', 'wood', 0.5), 4: None, 2: None}, seed=11)
    n = Blk((X, -0.98, 9.5 * (BH + .004)), 0.015, 'blue', '快拍', lcol='white', lsize=0.5); w = wt('a2', '又加了一块')
    def an(t):
        z, h = drop(t, w - .25, 3.0, 0.5); n.set(off=(0, 0, z), hide=h); th = wob(t, w + .25, 0.003, 2.2, 3); pose(T_, X, th)
    return span('a2'), an


def sh_a4():
    """百视达的塔：滞纳金那块被抽出来"""
    stage(tgt=(0.1, 0, 2.95), lens=78); X = 1.0; T_ = tower(X, 0, 10, labels={0: ('滞纳金', 'gold', 0.52), 2: ('租金', 'wood', 0.5)}, seed=13); b = find(T_, 0); q, w = wt('a4', '光是取消'), wt('a4', '就要少')
    def an(t):
        th = -0.040 * ez(t, q + .4, q + 1.8) + wob(t, q + 1.0, 0.022, 0.9, 0.5) + wob(t, w, 0.020, 0.9, 0.5); pose(T_, X, th, (b,), piv=BH); b.set(off=(pull(t, q, 3.35, 1.5), -0.25 * ez(t, q, q + 1), 0))
    return span('a4'), an


def sh_a6():
    """两座塔：左塔顶加一块；右塔底抽一块（两块各代表收入、门店）"""
    stage(cam=(2.4, -21.5, 6.2), tgt=(0, 0, 3.0), lens=64); XA, XB = -2.75, 2.9; A = tower(XA, 0, 9, seed=11); B = tower(XB, 0, 9, labels={0: ('滞纳金', 'gold', 0.52), 2: ('门店', 'gold', 0.52)}, seed=13)
    n = Blk((XA, -0.98, 9.5 * (BH + .004)), 0.015, 'blue', '新做法', lcol='white', lsize=0.5); a, b = find(B, 0), find(B, 2); q0, q1, u, v = wt('a6', '一个碰到'), wt('a6', '一个碰到', 1), wt('a6', '塔顶加一块'), wt('a6', '塔底抽一块')
    def an(t):
        z, h = drop(t, u - .1, 3.0, 0.5); n.set(off=(0, 0, z), hide=h); pose(A, XA, wob(t, u + .4, 0.003, 2.2, 3))
        th = -0.036 * ez(t, v, v + 1.2) + wob(t, v + .5, 0.030, 0.9, 0.35); pose(B, XB, th, (a, b), piv=BH)
        a.set(off=(-0.45 * ez(t, q0, q0 + .7) + pull(t, v - .1, 1.5, 1.0), 0, 0)); b.set(lean(XB, 0, th, b.p.z, 0, BH), off=(-0.45 * ez(t, q1, q1 + .7), 0, 0))
    return span('a6'), an


def sh_b1():
    """抽出一半、停住、又推回去：丢不丢得起"""
    stage(cam=(5.0, -14.5, 3.0), tgt=(0.2, 0, 2.0), lens=66); X = 1.0; T_ = tower(X, 0, 10, seed=7); b = find(T_, 0); b.o.data.materials[0] = MAT['goldg']; q, w = wt('b1', '不能抽'), wt('b1', '丢不丢')
    def an(t):
        GL['goldg'].default_value = 0.18 + 0.15 * ez(t, w, w + .4); x = -1.7 * ez(t, q - .3, q + .9) + 0.9 * ez(t, w - .4, w + .3) - 0.9 * ez(t, w + .4, w + 1.2); th = 0.016 * x + wob(t, q + .5, 0.012); pose(T_, X, th, (b,), piv=BH); b.set(off=(x, 0, 0))
    return span('b1'), an


def sh_b4():
    """只靠一块撑着的塔：抽掉就塌（刚体模拟）"""
    stage(cam=(4.6, -20.5, 5.6), tgt=(0, 0, 2.9), lens=70); X = -0.9; T_ = tower(X, 0, 9, z0=BH + .004, seed=17); b = Blk((X, 0, BH / 2), 0, 'gold', '卖软件的钱', lsize=0.50, dims=(BL, 1.5, BH)); q = wt('b4', '免费，就') + 0.1; s = C.scene
    bpy.ops.rigidbody.world_add(); s.rigidbody_world.substeps_per_frame = 20; s.rigidbody_world.solver_iterations = 30; col = D.collections.new('rb'); s.rigidbody_world.collection = col; s.frame_end = 400; s.rigidbody_world.point_cache.frame_end = 400
    g = next(o for o in D.objects if o.type == 'MESH' and o.dimensions.x > 100)
    for x in T_: x.set()
    b.set(); C.view_layer.update()
    for o, k in [(g, 'PASSIVE'), (b.o, 'PASSIVE')] + [(x.o, 'ACTIVE') for x in T_]:
        col.objects.link(o); r = o.rigid_body; r.type = k; r.collision_shape = 'BOX'; r.friction = 0.62; r.restitution = 0.05; r.mass = 0.4; r.collision_margin = 0.002; r.use_margin = True
    b.o.rigid_body.kinematic = True; b.o.rigid_body.friction = 0.05; F = 34
    for f, x in ((1, 0), (3, 0), (3 + F, -3.0), (400, -3.0)): b.o.location = (X + x, 0, BH / 2); b.o.keyframe_insert('location', frame=f)
    M = []
    for f in range(1, 170): s.frame_set(f); dg = C.evaluated_depsgraph_get(); M.append([x.o.evaluated_get(dg).matrix_world.copy() for x in T_] + [b.o.evaluated_get(dg).matrix_world.copy()])
    for x in T_ + [b]: s.rigidbody_world.collection.objects.unlink(x.o)
    b.o.animation_data_clear(); bpy.ops.rigidbody.world_remove()
    def an(t):
        i = int(max(0, min(len(M) - 1, round((t - q) * FPS))))
        for x, m in zip(T_ + [b], M[i]): x.o.matrix_world = m
    return span('b4'), an


def sh_b9():
    """左：360 抽掉“代卖”，“广告”“游戏”补上来，塔站稳；右：主要靠卖软件的塔，抽走后没东西补"""
    stage(cam=(2.4, -21.5, 6.2), tgt=(0, 0, 3.0), lens=64); XA, XB = -2.4, 3.0; A = tower(XA, 0, 8, labels={0: ('代卖软件', 'gold', 0.5)}, seed=21); B = tower(XB, 0, 8, labels={0: ('卖软件', 'gold', 0.52)}, seed=22); a, b = find(A, 0), find(B, 0)
    n = [Blk((XA, -0.98, BH / 2), 0, 'blue', '广告＋游戏', lcol='white', lsize=0.5)]; q0, q1, q2 = wt('b9', '抽掉一块'), wt('b9', '有广告'), wt('b9', '拿什么')
    def an(t):
        h = ez(t, q0, q0 + .8); a.set(off=(0, -5.5 * h, 0), hide=h > 0.98); k = eo(t, q1, q1 + .8); n[0].set(off=(-5.2 * (1 - k), 0, 0), hide=t < q1)
        pose(A, XA, -0.014 * (ez(t, q0 + .2, q0 + .9) - ez(t, q1 + .4, q1 + 1.0)) + wob(t, q1 + .7, 0.004, 2, 3), (a,), piv=BH); th = -0.045 * ez(t, q2 - 1.0, q2 + .3) + wob(t, q2 - .3, 0.03, 0.85, 0.25); pose(B, XB, th, (b,), piv=BH); b.set(off=(-2.0 * ez(t, q2 - 1.2, q2 - .1), -0.3 * ez(t, q2 - 1.2, q2 - .1), 0))
    return span('b9'), an


def sh_b10():
    """一年一层：左边蓝色小塔长起来，右边老塔不动"""
    stage(cam=(2.4, -21.5, 6.2), tgt=(0, 0, 3.0), lens=64); XA, XB = -2.7, 2.9; A = tower(XA, 0, 9, seed=31); B = tower(XB, 0, 8, seed=22); pose(B, XB, 0)
    for x in A: x.o.data.materials[0] = MAT['blue']
    q, e = wt('b10', '所以每一年'), wt('b10', '新来的已经') + 0.5
    def an(t):
        for x in A: z, h = drop(t, (0.4 if x.layer == 0 else q + (e - q) * (x.layer - 1) / 7.6) + x.j * 0.10, 2.2, 0.32); x.set(off=(0, 0, z), hide=h)
    return span('b10'), an


def sh_c1():
    """塔上塔下站着一圈人"""
    stage(tgt=(0, 0, 3.2), lens=74); X = 0.0; T_ = tower(X, 0, 8, seed=7); pose(T_, X, 0); top = 8 * (BH + .004); q, w = wt('c1', '谁会站'), wt('c1', '不是一个人')
    ps = [((-2.5, -1.6, 0), 'peg'), ((2.6, -1.9, 0), 'pegb'), ((0.0, -3.0, 0), 'pegr'), ((-0.9, -0.5, top), 'peg'), ((0.2, 0.2, top), 'pegb'), ((1.1, -0.6, top), 'peg')]; os_ = people(ps)
    def an(t):
        for i, (o, (p, m)) in enumerate(zip(os_, ps)):
            t0 = q if i == 2 else w - 0.9 + 0.22 * (i if i < 2 else i - 1); z, h = drop(t, t0, 1.6, 0.34); pegset(o, (p[0], p[1], p[2] + z), h, 1.35)
    return span('c1'), an


def sh_c10():
    """金色块要出来，红色小人按住"""
    stage(cam=(5.0, -14.5, 3.4), tgt=(-0.1, 0, 1.95), lens=62); X = 1.2; T_ = tower(X, 0, 10, labels={0: ('谁的收入', 'gold', 0.5)}, seed=13); b = find(T_, 0); p_ = peg((0, 0, 0), 'pegr', 1.7); q, w = wt('c10', '谁的收入'), wt('c10', '这个人')
    def an(t):
        x = -1.6 * ez(t, q, q + 1.0) + 1.1 * ez(t, w, w + .6) - 0.35 * ez(t, w + 1.0, w + 1.3) + 0.35 * ez(t, w + 1.4, w + 1.8); th = 0.014 * x + wob(t, q + .5, 0.012); pose(T_, X, th, (b,), piv=BH); b.set(off=(x, 0, 0))
        k = ez(t, w - 1.0, w - .05); f = X + x - BL / 2 - 0.42; pegset(p_, (-5 + (f + 5) * k, -0.98, 0.12 * abs(math.sin(k * 9)) * (1 - k)), t < w - 1.0)
    return span('c10'), an


def sh_g3():
    """大理发店的塔：塔顶“剪发”，塔底“办卡”“烫染”"""
    stage(tgt=(0.1, 0, 3.05), lens=78); X = 0.9; T_ = tower(X, 0, 9, labels={8: ('剪发', 'teal', 0.5), 2: ('烫染', 'gold', 0.52), 0: ('办卡', 'gold', 0.52)}, seed=41); a, b = find(T_, 0), find(T_, 2); q, w, z_ = wt('g3', '办卡和烫染，才'), wt('g3', '不办卡'), wt('g3', '剪头发是把')
    def an(t):
        x = -0.55 * ez(t, q, q + .6); y = -1.2 * ez(t, w, w + 1.0); th = -0.030 * ez(t, w + .2, w + 1.4) + wob(t, w + .8, 0.018); pose(T_, X, th, (a, b), piv=BH); a.set(off=(x + y, 0, 0)); b.set(lean(X, 0, th, b.p.z, 0, BH), off=(x, 0, 0))
        T_top = find(T_, 8); T_top.set(lean(X, 0, th, T_top.p.z, 0, BH), off=(0, -0.25 * ez(t, z_, z_ + .5), 0))
    return span('g3'), an


def sh_g6():
    """小店：桌上一块“快剪”；大店：塔底“办卡”抽不动"""
    stage(cam=(2.4, -21.5, 6.2), tgt=(0, 0, 3.0), lens=64); XB = 2.8; B = tower(XB, 0, 9, labels={8: ('造型', 'teal', 0.5), 2: ('烫染', 'gold', 0.52), 0: ('办卡', 'gold', 0.52)}, seed=41); n = Blk((-2.8, 0, BH / 2), 0.02, 'blue', '快剪', lcol='white', lsize=0.55); a = find(B, 0); q, w = wt('g6', '小店只要'), wt('g6', '会心疼')
    def an(t):
        z, h = drop(t, q, 3, 0.45); n.set(off=(0, 0, z), hide=h); x = -0.9 * ez(t, w - .5, w + .2) + 0.9 * ez(t, w + .5, w + 1.0); pose(B, XB, 0.02 * x + wob(t, w, 0.016), (a,), piv=BH); a.set(off=(x, 0, 0))
    return span('g6'), an


def sh_g7():
    """一张空桌变一排：各搭各的小塔"""
    stage(cam=(0.0, -20.5, 9.2), tgt=(0, 1.0, 0.7), lens=55); q, w = wt('g7', '隔壁新来的'), wt('g7', '全国的快剪'); S_ = []
    for i, (x, y) in enumerate(((0, -1.6), (4.0, -1.6), (-4.0, -1.6), (-4.4, 3.2), (0, 3.2), (4.4, 3.2), (-4.8, 8), (0, 8), (4.8, 8))):
        for k in range((3, 2, 3, 2, 3, 2, 3, 2, 3)[i]): b = Blk((x, y, (k + .5) * BH), 0.03 * (-1) ** (k + i), 'blue' if i == 0 else 'wood' if i % 2 else 'teal', '快剪' if k == 0 and i < 3 else None, lcol='white' if i in (0, 2) else 'ink', lsize=0.52); S_.append((b, 0.3 + .15 * k if i == 0 else q + 0.2 + .16 * k if i == 1 else w + 0.32 * (i - 2) + .14 * k))
    def an(t):
        for b, t0 in S_: z, h = drop(t, t0, 3, 0.36); b.set(off=(0, 0, z), hide=h)
    return span('g7'), an


def sh_f3():
    """塔底“佣金”缩成一小片，轻轻一抽，塔纹丝不动"""
    stage(tgt=(0.1, 0, 2.95), lens=78); X = 1.0; T_ = tower(X, 0, 10, labels={0: ('佣金', 'gold', 0.52), 2: ('利息', 'wood', 0.5), 4: ('管理费', 'wood', 0.5)}, seed=51); b = find(T_, 0); b2 = Blk((X, -0.02, BH / 2), 0, 'wood', dims=(BL, BW, BH)); q, w = wt('f3', '不到总收入'), wt('f3', '一下子降到零')
    def an(t):
        k = ez(t, q - .6, q + .7); s_ = 1 - 0.80 * k; x = pull(t, w - .1, 2.6, 0.9); b.set(off=(-(BL / 2) * (1 - s_) * 1.0 + x, -0.06, 0), sc=(s_, 1, 1)); b.t.hide_render = k > 0.12; pose(T_, X, 0, (b,)); b2.set(off=((BL / 2) * s_ , 0, 0), sc=(max(0.02, k * 0.80), 0.97, 1), hide=k < 0.03)
    return span('f3'), an


def sh_f4():
    """一排小塔里，中间这座加固：成本、口碑、舍不得走"""
    stage(cam=(1.6, -20.5, 7.4), tgt=(0, 0.6, 2.0), lens=58); q = [wt('f4', '更低的成本'), wt('f4', '更好的口碑'), wt('f4', '舍不得走')]; S_ = []
    for i, (x, y) in enumerate(((-4.3, 0.6), (4.3, 0.6), (-4.6, 5), (4.6, 5), (0, 5.4))):
        for k in range(3): S_.append(Blk((x, y, (k + .5) * BH), 0.03 * (-1) ** (k + i), 'wood'))
    M_ = [Blk((0, -1.2, (k + .5) * BH), 0.015 * (-1) ** k, 'blue', '快剪' if k == 0 else None, lcol='white', lsize=0.52) for k in range(2)]; N_ = [Blk((0, -1.2, (2 + k + .5) * BH), 0.012 * (-1) ** k, 'gold', s_, lsize=0.48) for k, s_ in enumerate(('更低的成本', '更好的口碑', '舍不得走'))]
    for b in S_ + M_: b.set()
    def an(t):
        for b, t0 in zip(N_, q): z, h = drop(t, t0, 3, 0.4); b.set(off=(0, 0, z), hide=h)
    return span('f4'), an


def sh_f8():
    """网飞自己抽掉最早那块“寄影碟”，“在线看片”已经撑住"""
    stage(tgt=(0.1, 0, 2.95), lens=78); X = 1.0; T_ = tower(X, 0, 10, labels={0: ('寄影碟', 'red', 0.52), 2: ('在线看片', 'gold', 0.5), 4: ('在线看片', 'gold', 0.5), 6: ('在线看片', 'gold', 0.5)}, seed=61); b = find(T_, 0); q, w = wt('f8', '它从自己'), wt('f8', '抽掉了')
    def an(t):
        x = pull(t, w - .3, 3.35, 1.5); th = wob(t, w + .7, 0.009, 1.2, 1.0); pose(T_, X, th, (b,), piv=BH); b.set(off=(x, -0.25 * ez(t, w, w + 1), 0))
    return span('f8'), an


def sh_z1():
    """开头两家重现：左塔顶加“快拍”；右塔底抽“滞纳金”，塔里的人伸手拦"""
    stage(cam=(2.4, -21.5, 6.2), tgt=(0, 0, 3.0), lens=64); XA, XB = -2.9, 2.9; A = tower(XA, 0, 9, seed=11); B = tower(XB, 0, 9, labels={0: ('滞纳金', 'gold', 0.52)}, seed=13); n = Blk((XA, -0.98, 9.5 * (BH + .004)), 0.015, 'blue', '快拍', lcol='white', lsize=0.5); b = find(B, 0); p_ = peg((0, 0, 0), 'pegr', 1.4)
    q, u, v, w = wt('z1', '塔顶加一块'), wt('z1', '塔底抽一块'), wt('z1', '塔就晃'), wt('z1', '塔里的人')
    def an(t):
        z, h = drop(t, q - .1, 3.0, 0.5); n.set(off=(0, 0, z), hide=h); pose(A, XA, wob(t, q + .4, 0.003, 2.2, 3)); x = -1.35 * ez(t, u, u + 1.0) + 0.85 * ez(t, w + .7, w + 1.2)
        th = 0.022 * x + wob(t, v - .1, 0.032, 0.9, 0.4) * (1 - 0.7 * ez(t, w + .7, w + 1.4)); pose(B, XB, th, (b,), piv=BH); b.set(off=(x, 0, 0)); k = ez(t, w - .1, w + .65); f = XB + x - BL / 2 - 0.36; pegset(p_, (-1.1 + (f + 1.1) * k, -0.98 - 1.6 * (1 - k), 0.10 * abs(math.sin(k * 9)) * (1 - k)), t < w - .1)
    return span('z1'), an


def sh_z2():
    """低机位：塔底金色块发光、慢慢抽"""
    stage(cam=(5.6, -13.0, 2.0), tgt=(0.3, 0, 2.1), lens=58); X = 0.9; T_ = tower(X, 0, 11, seed=5); b = find(T_, 0); b.o.data.materials[0] = MAT['goldg']; q, w = wt('z2', '正好是'), wt('z2', '要先抽')
    def an(t):
        GL['goldg'].default_value = 0.40 * ez(t, q, q + .6); x = -1.5 * ez(t, w, w + 1.2); th = 0.016 * x + wob(t, w + .6, 0.016); pose(T_, X, th, (b,), piv=BH); b.set(off=(x, 0, 0))
    return span('z2'), an


SHOTS = {k[3:]: v for k, v in list(globals().items()) if k.startswith('sh_')}
