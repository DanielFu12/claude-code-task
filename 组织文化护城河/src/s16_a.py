# 第 16 期分镜 · 引子 + 01 乐谱买得到，合奏买不到
SRC_TAL = '资料：《美国生活》第 403 期'
SRC_SH = '据当年负责培训的丰田员工约翰·舒克，《麻省理工斯隆管理评论》2010'


def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('o1', w) - 0.1 for w in ('四十多年前', '是通用出了名', '平均每五个', '有人在车间', '有的车装错', '只能从流水线', '一九八二年')]
    if t < m1: cut(cv, t, [(0, 'fre_line', dict(z=(1.02, 1.12))), (WT('o1', '今天属于') - 0.1, 'fre_ext1', dict(z=(1.02, 1.09)))], m1); low(cv, t, 0.6, '弗里蒙特', '美国加州', te=WT('o1', '今天属于') - 0.1); low(cv, t, WT('o1', '今天属于'), '今天：特斯拉工厂', te=m1); return
    if t < m3: cut(cv, t, [(m1, 'cad_trans', dict(z=(1.02, 1.10))), (m2, 'm_line', {})], m3); low(cv, t, m1 + 0.1, '当年：通用汽车', '四十多年前', te=m2); low(cv, t, m2 + 0.1, '出了名的差工厂', '通用内部', te=m3); return
    if t < m4:
        bgshot(cv, t, 'm_line', m3, m4, 0.30); a = on(t, m3, 0.2); k = on(t, WT('o1', '就有一个') - 0.1, 0.4); s = P(190, 230); dx = P(196, 250); x0 = CX - 2 * dx; y = P(720, 440)
        folks(cv, x0, y, 5, 5, dx, 0, s, a, lambda i: (mix(WHITE, GDIM, k) if i == 3 else WHITE, 1)); x3 = x0 + 3 * dx
        if k > 0: L = layer(); circle(L, (x3, y), s * 0.62, 6); stroke_layer(cv, L, RED, a * k, glow=0.6)
        label(cv, '没来上班', x3, y + s * 0.62 + 56, P(48, 50), PINK, a * k, 'sans_black'); title(cv, '每 5 个工人里', a, WHITE, P(470, 210), P(66, 68)); source(cv, SRC_TAL, a); return
    if t < m7: cut(cv, t, [(m4, 'cad_axle', dict(z=(1.03, 1.12))), (m5, 'm_body2', {}), (WT('o1', '打不着火') - 0.1, 'm_drop', {}), (m6, 'm_car', dict(z=(1.02, 1.08)))], m7); low(cv, t, m4 + 0.1, '上班时间，喝酒', te=m5); low(cv, t, m5 + 0.1, '开不走的新车', te=m6); low(cv, t, m6 + 0.1, '先拖走，再返修'); return
    shot(cv, t, 'gm_dora', m7, t1, z=(1.02, 1.12), gain=0.85); k = on(t, m7 + 0.1); low(cv, t, m7 + 0.05, '停产，关门', '1982 年', size=P(100, 120))


def s_o2(cv, t, t0, t1):
    m1, m2, m3 = WT('o2', '这一次') - 0.1, WT('o2', '按丰田的') - 0.1, WT('o2', '招来的工人') - 0.1
    if t < m1: shot(cv, t, 'fre_pano', t0, m1, z=(1.02, 1.08)); low(cv, t, WT('o2', '又开门了') - 0.25, '重新开工', '1984 年', size=P(100, 120)); return
    if t < m3:
        bgshot(cv, t, 'fre_pano', m1, m3, 0.24); a = on(t, m1, 0.2); k2 = on(t, WT('o2', '丰田合办') - 0.1); k3 = on(t, m2); w, h = P(400, 440), P(230, 230); xa, xb = P((270, 810), (610, 1310)); y = P(560, 330)
        for x, s, c, k in ((xa, '通用', SKY, on(t, WT('o2', '通用和') - 0.1)), (xb, '丰田', GOLD, k2)): card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(c, INK, 0.80), 0.95 * k, c, r=26, w=4, glow=0.5); label(cv, s, x, y, P(100, 110), WHITE, k, 'sans_black')
        label(cv, '＋', CX, y, 90, WHITE, k2, 'sans_black'); y2 = P(960, 660); garrow(cv, (CX, y + h / 2 + 10), (CX, y2 - P(150, 130)), k3, k3, LINE, 6, 22); card(cv, CX - P(400, 420), y2 - 110, CX + P(400, 420), y2 + 110, mix(GOLD, INK, 0.86), 0.95 * k3, GOLD, r=26, w=4, glow=0.6); label(cv, '合资工厂', CX, y2 - 38, P(72, 74), WHITE, k3, 'sans_black'); label(cv, '按丰田的办法造车', CX, y2 + 50, P(44, 44), GOLD_HI, k3, 'sans_bold'); return
    bgshot(cv, t, 'm_line', m3, t1, 0.24); a = on(t, m3, 0.2); k = lin(t, m3 + 0.4, WT('o2', '百分之八十五') + 0.35); c_, n = P(10, 20), 100; dx, dy = P((92, 70), (62, 78)); x0 = CX - (c_ - 1) * dx / 2; y0 = P(560, 440); nn = 85 * ease(k)
    folks(cv, x0, y0, c_, n, dx, dy, P(66, 66), a, lambda i: (mix(GDIM, GOLD, clamp(nn - i)), 1)); yt = P(400, 270); num(cv, CX, yt, '%d' % round(nn), '%', a, P(170, 170), pre='超过'); label(cv, '是原来那批工人', CX, P(1290, 838), P(56, 54), WHITE, a * on(t, WT('o2', '还是原来') - 0.1), 'sans_black'); source(cv, SRC_TAL, a, P(1362, 896))


def s_o3(cv, t, t0, t1):
    m0, m1, m2, m3 = WT('o3', '工人大多') - 0.1, WT('o3', '可缺勤的人') - 0.1, WT('o3', '造出来的车') - 0.1, WT('o3', '变成了通用质量') - 0.1
    if t < m1: cut(cv, t, [(t0, 'fre_empty', dict(z=(1.02, 1.10))), (m0, 'cad_wire', dict(z=(1.02, 1.1)))], m1); low(cv, t, t0 + 0.3, '还是那座厂房', '一年以后', te=m0); low(cv, t, m0 + 0.1, '大多还是那批工人', te=m1); return
    if t < m2:
        bgshot(cv, t, 'cad_wire', m1, m2, 0.22); a = on(t, m1, 0.2); c_, dx, dy = P((10, 92, 108), (10, 118, 104)); x0 = CX - (c_ - 1) * dx / 2; y0 = P(560, 330); k = ease(lin(t, WT('o3', '每五个里') - 0.1, WT('o3', '每五个里') + 0.5)); f = lin(t, WT('o3', '变成了每五十') - 0.1, WT('o3', '五十个里') + 0.6); off = [i for i in range(50) if (i * 7 + 3) % 5 == 0]; keep = off[6]
        folks(cv, x0, y0, c_, 50, dx, dy, P(84, 84), a, lambda i: (mix(WHITE, RED, k * (1 - (0 if i == keep else ease(clamp(f * 10 - off.index(i) * 0.9))))) if i in off else WHITE, 1))
        q = xfade(t, WT('o3', '变成了每五十') + 0.1); yt = P(400, 200); label(cv, '缺勤：每 5 个里有 1 个', CX, yt, P(68, 72), PINK, a * k * q[0], 'sans_black'); label(cv, '缺勤：每 50 个里才有 1 个', CX, yt, P(68, 72), GOLD, a * q[1], 'sans_black'); source(cv, SRC_SH, a); return
    q = xfade(t, m3 + 0.12); shot(cv, t, 'nova', m2, t1, z=(1.02, 1.10)); lower(cv, q[0] * on(t, m2 + 0.1), '通用质量最差', '以前'); lower(cv, q[1], '通用质量最好', '一年以后', size=P(100, 120), grad=GOLDG, col=GOLD)


WALL = ['m_line', 'ford_kc', 'cad_trans', 'geely', 'm_axle', 'cad_axles', 'm_shaft', 'cad_wire', 'fre_empty', 'm_drop', 'cad_axle', 'nova']
def wall(cv, t, ts, a=1.0, gap=0.26, dim_=1.0, hole=True, z=1.0, hide=0.0):
    """拍下来的照片铺满墙；中间空出一块"""
    C_, R_ = P((3, 5), (5, 3)); w, h = P((330, 214), (344, 222)); gx, gy = P((348, 232), (364, 240)); x0 = CX - (C_ - 1) * gx / 2; y0 = P(720, 494) - (R_ - 1) * gy / 2; cells = [(c, r) for r in range(R_) for c in range(C_)]; mid = [(c, r) for c, r in cells if P(r == 2, r == 1 and 0 < c < 4)]; cells = [q for q in cells if not (hole and q in mid)]; order = np.random.default_rng(4).permutation(len(cells))
    for n, i in enumerate(order):
        c, r = cells[i]; s = ts + n * gap; k = clamp((t - s) / 0.12) * a * (1 - hide * (P(0 < r < 4, 0 < c < 4)))      # hide：引语框出现时，框后面的照片先退掉
        if k <= 0.01: continue
        x, y = x0 + c * gx, y0 + r * gy; e = 1.12 - 0.12 * eout(lin(t, s, s + 0.22)); ww, hh = w * e, h * e; card(cv, x - ww / 2 - 7, y - hh / 2 - 7, x + ww / 2 + 7, y + hh / 2 + 7, mix(INK, (0.93, 0.93, 0.91), dim_), k, None, r=4); panel(cv, WALL[n % len(WALL)], min(t, ts + 0.02), x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2, k, ts, ts + 12, r=2)
        if dim_ < 1: L = layer(); rect(L, x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2, r=2); fill(cv, L, INK, k * (1 - dim_))
        fl = max(0, 1 - (t - s) / 0.22)
        if fl > 0: L = layer(); rect(L, x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2, r=2); fill(cv, L, WHITE, 0.55 * fl * a)
    if a > 0.5: label(cv, '照片为示意', P(1010, 1850), P(1352, 906), 24, MUTE, on(t, ts + 1) * dim_ ** 0.3, 'sans_med', 'r')
    return x0, y0, gx, gy, w, h


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('o4', w) - 0.1 for w in ('通用的经理', '通用的一位高层', '带上相机', '我们的厂')]
    if t < m3: cut(cv, t, [(t0, 'toy_moto', dict(z=(1.02, 1.09))), (m1, 'mt_sil', {}), (WT('o4', '丰田让他们') - 0.1, 'mt_talk', {}), (m2, 'gm_hq1', dict(z=(1.02, 1.12)))], m3); low(cv, t, WT('o4', '几乎什么') - 0.1, '几乎什么都不藏', '丰田', te=m1); low(cv, t, m1 + 0.1, '通用的经理来了', '参观、上班', te=WT('o4', '丰田让他们') - 0.1); low(cv, t, WT('o4', '丰田让他们'), '随便看，随便问', te=m2, size=P(92, 110)); low(cv, t, m2 + 0.2, '一道命令', '通用的一位高层'); return
    deep(cv, t); wall(cv, t, m3 + 0.35, gap=0.25); s = [('每一寸，', '都拍下来'), ('做得跟它', '一模一样')]; q = xfade(t, m4 + 0.1); a = on(t, WT('o4', '每一寸') - 0.15)
    for (u, v), k in zip(s, (a * q[0], q[1])):
        if VERT: big(cv, u + v, CX, 720, 88, k, GOLD, GOLDG)
        else: big(cv, u + v, CX, 470, 96, k, GOLD, GOLDG)


def s_o5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('o5', w) - 0.1 for w in ('员工的干劲', '工会和管理层', '这些东西', '你连照片')]
    if t < m3:
        deep(cv, t); wall(cv, t, -20, dim_=0.32 + 0.25 * (1 - on(t, m1))); a = 1 - on(t, m1 - 0.3, 0.25)
        if VERT: label(cv, '杰弗里·莱克', CX, 690, 76, WHITE, a * on(t, t0 + 0.2), 'sans_black'); label(cv, '密歇根大学教授', CX, 770, 42, GOLD, a * on(t, t0 + 0.2), 'sans_bold')
        else: label(cv, '杰弗里·莱克', CX, 440, 80, WHITE, a * on(t, t0 + 0.2), 'sans_black'); label(cv, '密歇根大学教授', CX, 526, 44, GOLD, a * on(t, t0 + 0.2), 'sans_bold')
        for i, (s, ts) in enumerate((('员工的干劲', m1), ('工会和管理层的好关系', m2))):
            k = on(t, ts); x0, x1, y0, y1 = P((90, 990, 612 + 118 * i, 712 + 118 * i), (430, 1490, 372 + 106 * i, 462 + 106 * i)); L = layer()
            for u in np.arange(x0, x1 - 10, 34): line(L, (u, y0), (min(u + 18, x1), y0), 4); line(L, (u, y1), (min(u + 18, x1), y1), 4)
            for u in np.arange(y0, y1 - 8, 34): line(L, (x0, u), (x0, min(u + 18, y1)), 4); line(L, (x1, u), (x1, min(u + 18, y1)), 4)
            stroke_layer(cv, L, GOLD, k, glow=0.5); label(cv, s, x0 + P(56, 60), (y0 + y1) / 2, P(56, 58), WHITE, k, 'sans_black', 'l'); label(cv, '抄不来', x1 - 24, (y0 + y1) / 2, P(46, 48), PINK, on(t, WT('o5', '抄不来', nth=i) - 0.1), 'sans_black', 'r')
        return
    deep(cv, t); wall(cv, t, -20, dim_=0.30, hide=on(t, m3, 0.3)); quote(cv, P(60, 440), P(510, 280), P(1020, 1480), ['“这些东西，', '你连照片都拍不下来。”'], ['“You can’t even take a photograph of it.”'], '杰弗里·莱克，《美国生活》第 403 期', on(t, m3 + 0.25, 0.3), t, m3 + 0.25, size=P(72, 80), esize=P(46, 52), hl=(1,))


def s_o6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('o6', w) - 0.1 for w in ('还把每一个', '这座工厂', '那通用自己', '二零零九', '原因当然', '可研究过')]
    if t < m2: cut(cv, t, [(t0, 'toy_hq', dict(z=(1.02, 1.1))), (m1, 'toy_kami', dict(z=(1.02, 1.1)))], m2); low(cv, t, t0 + 0.2, '丰田亲自来带', te=m1); low(cv, t, WT('o6', '日本的工厂') - 0.1, '去日本，跟着干', '每个带班的人，两周以上'); return
    if t < m4:
        bgshot(cv, t, 'gm_hq2', m2, m4, 0.22); a = on(t, m2, 0.2); x0, x1 = P(110, 340), P(970, 1580); full = x1 - x0; k1 = ease(lin(t, m2 + 0.1, WT('o6', '变了样') + 0.2)); k2 = ease(lin(t, WT('o6', '大约过了') - 0.1, WT('o6', '扎根') + 0.2)); title(cv, '学会，要多久？', a, WHITE)
        for i, (s, n, u, c, k, f, ts) in enumerate((('丰田亲自来带', '1', '年', GOLD, k1, 1 / 15, m2), ('通用自己学', '15', '年', SKY, k2, 1.0, m3))):
            y = P(600, 380) + i * P(380, 270); q = on(t, ts); label(cv, s, x0 - 18, y - P(92, 84), P(60, 60), WHITE, a * q, 'sans_black', 'l'); L = layer(); rect(L, x0, y - 34, x1, y + 34, r=14); fill(cv, L, (0.13, 0.15, 0.20), 0.9 * a * q); L = layer(); rect(L, x0, y - 34, x0 + max(20, full * f * k), y + 34, r=14); fill(cv, L, c, a * q * min(1, k * 8)); num(cv, x1, y + P(116, 108), n if i == 0 else '%d' % max(1, round(15 * k)), u, a * q * min(1, k * 4), P(110, 110), col=c, grad=GOLDG if i == 0 else BLUEG, anchor='r', pre='' if i == 0 else '大约')
        source(cv, '通用：指变化开始在它的美国工厂里扎根；' + SRC_TAL, a * on(t, m3)); return
    cut(cv, t, [(m4, 'gm_hq2', dict(z=(1.02, 1.10))), (m6, 'gm_hq1', dict(z=(1.05, 1.14)))], t1); low(cv, t, m4 + 0.1, '申请破产保护', '2009 年 · 通用汽车', te=m6, col=PINK, size=P(92, 110)); low(cv, t, WT('o6', '它学得太晚') - 0.1, '“学得太晚了”', '一位研究过它的专家', size=P(92, 110))


def s_o7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('o7', w) - 0.1 for w in ('机器买得到', '连工人', '那通用抄不走', '这东西', '这一期')]
    if t < m4:
        deep(cv, t); k = ease(lin(t, m3, m3 + 0.7)); B = [(60, 300 + i * 300, 1020, 560 + i * 300) for i in range(3)] if VERT else [(120 + i * 575, 250, 650 + i * 575, 640) for i in range(3)]
        for i, (m, s, ts, b) in enumerate((('fre_empty', '厂房', t0 + 0.1, B[0]), ('fre_bots', '机器', m1, B[1]), ('cad_axle', '工人', m2, B[2]))):
            q = on(t, ts); g = 1 - 0.82 * k; panel(cv, m, t, *b, q * (1 - 0.86 * k), t0, m4, None, c=(0.5, 0.42)); L = layer(); rect(L, *b, fill=False, w=4, r=18); stroke_layer(cv, L, mix(GOLD, LINE, k), q, glow=0.3); X = b[0] + P(40, 30); Y = b[3] - 52
            if k < 0.97: _shade(cv, b[0] + 10, b[3] - 100, b[0] + 330, b[3] - 10, 0.55 * q * (1 - k))
            label(cv, s, X, Y, 60, mix(WHITE, MUTE, k), q * (1 - 0.55 * k), 'sans_black', 'l')
        kk = on(t, WT('o7', '到底是什么') - 0.25)
        if kk > 0:
            if VERT: band(cv, t, 40, 1040, 730, 120, kk, 0.25, 4, GOLD, 4); 
            else: band(cv, t, 80, 1840, 445, 110, kk, 0.25, 4, GOLD, 4)
        label(cv, '抄不走的，到底是什么？', CX, P(1240, 770), P(72, 76), WHITE, on(t, m3 + 0.2), 'sans_black'); return
    deep(cv, t); sy = 0.25 + 0.55 * ease(lin(t, m4, t1)); band(cv, t, P(20, 60), P(1060, 1860), P(690, 430), P(150, 130), 1, sy, 4, GOLD, 4); q = seq(t, [m5 + 0.1], 0.36); big(cv, '看不见的护城河？', CX, P(1060, 730), P(110, 124), q[0] * on(t, WT('o7', '护城河') - 0.4), WHITE); big(cv, '找一找它', CX, P(1060, 730), P(124, 136), q[1], GOLD, GOLDG)


def s_title(cv, t, t0, t1):
    u = lin(t, t0, t1); k = on(t, t0 + 0.02, 0.23)
    if VERT:
        o = Orc(1.0 + 0.06 * u, 0, 345, cy=830); o.draw(cv, 'full', 1.0, 0.92); waves(cv, t, o, 1.0, 1.0, 1.15, k0=ease(lin(t, t0, t0 + 0.8)) * 1.02); yy = _fy[:, None, None]; cv *= 1 - 0.62 * _smooth(np.clip((760 - yy) / 300, 0, 1))
        label(cv, '企业的护城河 · 第 16 期', CX, 262, 40, GOLD_HI, k, 'sans_bold'); big(cv, '最难复制的东西，', CX, 376, 116, k); big(cv, '看不见', CX, 540, 176, k, GOLD, GOLDG); label(cv, '组织文化与流程惯例', CX, 686, 52, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black')
    else:
        o = Orc(1.0 + 0.05 * u, 480, 44); o.draw(cv, 'full', 1.0, 0.92); waves(cv, t, o, 1.0, 1.0, 1.15, k0=ease(lin(t, t0, t0 + 0.8)) * 1.02); cv *= (1 - 0.93 * _smooth(np.clip((1080 - _gx) / 560, 0, 1)))[None, :, None]
        label(cv, '企业的护城河 · 第 16 期', 110 - 14, 276, 42, GOLD_HI, k, 'sans_bold', 'l'); big(cv, '最难复制的东西，', 110 - 38, 404, 110, k, anchor='l'); big(cv, '看不见', 110 - 63, 580, 180, k, GOLD, GOLDG, 'l'); label(cv, '组织文化与流程惯例', 110 - 19, 740, 54, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black', 'l')


# ───────────────── 01 乐谱买得到，合奏买不到 ─────────────────
_HB = P([(0, 236, 1080, 770), (0, 830, 1080, 1364)], [(0, 150, 952, 860), (968, 150, 1920, 860)])
def half(cv, t, i, sync, a=1.0, st='full', gain=1.0, col=GOLD, alive=None, amp=1.2):
    """半屏乐团：i=0 上 / 左，i=1 下 / 右"""
    x0, y0, x1, y1 = _HB[i]; tmp = np.zeros_like(cv); z = P(1.0, 0.0) or 1.0; o = Orc(P(0.98, 1.0), 0, 0, raw=True); o.draw(tmp, st, 1.0, gain); waves(tmp, t + 3 * i, o, 1.0, sync, amp, col=col, alive=alive)
    if VERT: im = tmp[840 - 267:840 + 267, :]
    else: sc = 952 / 1560; M_ = np.float32([[sc, 0, 476 - 960 * sc], [0, sc, 330 - 430 * sc]]); im = cv2.warpAffine(tmp, M_, (952, 710), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    h_ = y1 - y0; e = _smooth(np.clip(np.minimum(np.arange(h_), np.arange(h_)[::-1]) / 70, 0, 1)).astype(np.float32)[:, None, None]; reg = cv[y0:y1, x0:x1]; m = e * a; reg *= 1 - m; reg += im * m


def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p1', w) - 0.1 for w in ('两支乐团', '同一份乐谱', '同样好的', '演出来')]
    if t < m1: shot(cv, t, 'h_orc', t0, m1 + 1, z=(1.02, 1.05)); low(cv, t, t0 + 0.2, '打个比方：乐团', te=m1); return
    cv[:] = np.asarray(INK, np.float32) * 0.8; k = ease(lin(t, m4, m4 + 0.5)); half(cv, t, 0, 0.0, 1.0, gain=0.95 - 0.15 * k, amp=1.2 * k + 0.001); half(cv, t, 1, 1.0, 1.0, amp=1.2 * k + 0.001)
    if VERT:
        q = xfade(t, m4 + 0.12); label(cv, '同一份乐谱', CX - 250, 800, 54, WHITE, on(t, m2) * q[0], 'sans_black'); label(cv, '同样好的乐器', CX + 230, 800, 54, WHITE, on(t, m3) * q[0], 'sans_black'); label(cv, '各拉各的', CX, 712, 64, (0.80, 0.85, 0.92), k * q[1], 'sans_black'); label(cv, '一支乐团', CX, 1310, 64, GOLD, on(t, WT('p1', '两个样子') - 0.2), 'sans_black')
    else:
        q = xfade(t, m4 + 0.12); label(cv, '同一份乐谱', 476, 800, 56, WHITE, on(t, m2) * q[0], 'sans_black'); label(cv, '同样好的乐器', 1444, 800, 56, WHITE, on(t, m3) * q[0], 'sans_black'); label(cv, '各拉各的', 476, 800, 66, (0.80, 0.85, 0.92), q[1], 'sans_black'); label(cv, '一支乐团', 1444, 800, 66, GOLD, q[1] * on(t, WT('p1', '两个样子') - 0.2), 'sans_black')


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = [WT('p2', w) - 0.1 for w in ('看不见的，', '大家看着', '谁稍微慢了', '马上就能', '谱子上写着', '到底弱多少', '这种默契', '是一遍一遍')]
    if t < m1: cut(cv, t, [(t0, 'or_stand', dict(z=(1.03, 1.12))), (WT('p2', '看得见') - 0.1, 'vio1', {})], m1); low(cv, t, t0 + 0.3, '看得见，买得到', '乐谱和乐器', size=P(88, 104)); return
    if t < m5:
        u = lin(t, m1, m5); zf = ease(lin(t, m3 - 0.5, m3 + 0.5)) * (1 - ease(lin(t, m4 + 1.0, m5))); R = _ROW[2][8]; o = Orc(1.0 + 0.05 * u + P(0.55, 0.12) * zf, P(-60, -110) * zf, P(-110, 40) * zf); o.draw(cv, 'full', 1.0, 1.0); hk = ease(lin(t, m3 + 0.1, m3 + 0.5)); bk = ease(lin(t, m4, m4 + 0.5)); waves(cv, t, o, 1.0, 1.0, 1.1, k0=ease(lin(t, WT('p2', '几十个人') - 0.3, WT('p2', '默契') + 0.2)) * 1.02, slip=((2, 8), 1 - hk * (1 - bk), 0.8 * hk * (1 - bk)))
        if t > m2 - 0.2:
            b = o.p(*SEAT['baton']); sound(cv, t, b[0], b[1], m2, on(t, m2) * (1 - on(t, m3 - 0.6)), 3, 190)
        qa = fade(t, WT('p2', '默契') - 0.1, m2 - 0.05, 0.3, 0.25); y = P(330, 850); ya = P(1290, 886); big(cv, '默契', CX, ya, P(130, 120), qa, GOLD, GOLDG); label(cv, '看着指挥，也互相听着', CX, ya, P(64, 66), WHITE, fade(t, m2, m3 - 0.1, 0.3, 0.25), 'sans_black'); label(cv, '有人慢了一点', CX, ya, P(64, 66), PINK, fade(t, m3 + 0.1, m4 - 0.02, 0.25, 0.2), 'sans_black'); label(cv, '旁边的人，马上带上来', CX, ya, P(64, 66), GOLD, on(t, m4 + 0.05), 'sans_black'); return
    if t < m7:
        bgshot(cv, t, 'or_reh2', m5, m7, 0.24); a = on(t, m5, 0.2); x0, y0, x1, y1 = P((90, 380, 990, 800), (110, 220, 960, 800)); sheet_music(cv, x0, y0, x1, y1, a); k = on(t, WT('p2', '弱一点') - 0.1); xp, yp = P((CX, 1000), (1420, 330)); big(cv, 'p', x0 + P(140, 150), y1 - P(94, 94), P(84, 92), k, (0.80, 0.12, 0.10), glow=0, fname='serif_semi'); L = layer(); circle(L, (x0 + P(140, 150), y1 - P(80, 80)), P(58, 62), 6); stroke_layer(cv, L, RED, k, glow=0.3)
        label(cv, '谱子上：弱一点', xp, yp, P(66, 72), WHITE, a * k, 'sans_black'); label(cv, '弱多少？', xp, yp + P(110, 130), P(88, 100), GOLD, on(t, m6), 'sans_black'); label(cv, '要听别人的声音', xp, yp + P(220, 260), P(60, 64), GOLD_HI, on(t, WT('p2', '听别人') - 0.1), 'sans_black'); return
    cut(cv, t, [(m7, 'or_reh1', dict(z=(1.02, 1.12))), (m8, 'or_reh3', dict(z=(1.02, 1.12))), (m8 + 1.6, 'or_wald', dict(z=(1.03, 1.10)))], t1); low(cv, t, m7 + 0.2, '光看谱子，学不会', te=m8); low(cv, t, m8 + 0.1, '一遍一遍，练出来的', size=P(84, 100), grad=GOLDG, col=GOLD)


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p3', w) - 0.1 for w in ('机器，', '流程手册', '大家每天', '才是合奏')]
    if t < m1: shot(cv, t, 'geely', t0, m1, z=(1.02, 1.06)); low(cv, t, t0 + 0.2, '公司也一样'); return
    if t < m3:
        bgshot(cv, t, 'geely', m1, m3, 0.24); a = on(t, m1, 0.2)
        for i, (l_, r_, ts, ts2, ia, ib) in enumerate((('机器', '乐器', m1, WT('p3', '乐器') - 0.15, 'precision_manufacturing', 'music_note'), ('手册、标语', '乐谱', m2, WT('p3', '乐谱') - 0.15, 'menu_book', 'library_music'))):
            y = P(560, 350) + i * P(420, 270); k, k2 = on(t, ts), on(t, ts2); w = P(420, 560); xa, xb = P((290, 790), (560, 1360)); hh = P(150, 105)
            for x, s, ic, c, q in ((xa, l_, ia, SKY, k), (xb, r_, ib, GOLD, k2)): card(cv, x - w / 2, y - hh, x + w / 2, y + hh, mix(c, INK, 0.84), 0.95 * q, c, r=24, w=3, glow=0.4); icon(cv, ic, x - (0 if VERT else 180), y - P(54, 0), P(110, 120), c, q); label(cv, s, x + (0 if VERT else 60), y + P(76, 0), P(56, 64), WHITE, q, 'sans_black')
            label(cv, '＝', (xa + xb) / 2, y, 70, WHITE, k2, 'sans_black')
        return
    shot(cv, t, 'ford_kc', m3, t1, z=(1.03, 1.10), gain=0.62); k = ease(lin(t, m3 + 0.4, m4 + 0.6)); band(cv, t, P(-20, -20), W + 20, P(700, 430), P(100, 100), 1, 1, 3, GOLD, 5, k=k); low(cv, t, m3 + 0.1, '每天真正怎么干活', te=m4); low(cv, t, m4 + 0.05, '才是合奏', size=P(120, 140), grad=GOLDG, col=GOLD)


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('p4', w) - 0.1 for w in ('就是没人盯着', '同一件事', '成了大家', '新来的人', '这就叫惯例')]
    if t < m2:
        shot(cv, t, 'office_night', t0, m2, z=(1.02, 1.10), gain=0.60); a = on(t, m1); y = P(620, 400); label(cv, '企业文化', CX, y - P(150, 150), P(60, 62), GOLD, on(t, t0 + 0.2), 'sans_black'); big(cv, '没人盯着的时候，', CX, y, P(112, 128), a); big(cv, '大家会怎么做', CX, y + P(150, 160), P(112, 128), on(t, WT('p4', '大家会怎么') - 0.1), GOLD, GOLDG); return
    c = [(m2, 'm_wheel', dict(off=5)), (WT('p4', '做上一千遍') - 0.05, 'm_hand', {}), (WT('p4', '一万遍') - 0.05, 'cad_axle', dict(z=(1.05, 1.12))), (m3, 'm_shaft', {}), (m4, 'ford_kc', dict(z=(1.05, 1.13)))]; cut(cv, t, c, t1)
    k = lin(t, WT('p4', '做上一千遍') - 0.2, WT('p4', '一万遍') + 0.5); n = int(10 ** (4 * ease(k))) if k > 0 else 1; q = on(t, m2 + 0.2) * (1 - on(t, m3 - 0.25, 0.2)); y = P(1190, 740); _shade(cv, P(30, 60), y - 110, P(640, 800), y + 90, 0.5 * q); num(cv, P(56, 96), y, '{:,}'.format(n), '遍', q, P(150, 170), anchor='l'); low(cv, t, m3 + 0.05, '共同的习惯', te=m5); low(cv, t, m5 + 0.05, '惯例', '新来的人，也跟着这么做', size=P(150, 170), grad=GOLDG, col=GOLD)


def s_p5(cv, t, t0, t1):
    m = WT('p5', '比规章手册') - 0.1
    if t < m: shot(cv, t, 'buffett_2015', t0, m, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '巴菲特', '2010 年，写给旗下经理人的信', size=P(100, 120)); return
    shot(cv, t, 'buffett_2015', t0, t1, z=(1.02, 1.10), gain=0.36, cap=False); quote(cv, P(60, 300), P(420, 250), P(1020, 1620), P(['“比规章手册，', '更能决定一家公司', '怎么做事的，是文化。”'], ['“比规章手册，更能决定', '一家公司怎么做事的，是文化。”']), P(['Culture, more than rule books,', 'determines how an organization', 'behaves.'], ['Culture, more than rule books,', 'determines how an organization behaves.']), '沃伦·巴菲特，2010 年致经理人备忘录', on(t, m, 0.3), t, m, size=P(76, 80), esize=P(48, 52), hl=(P(2, 1),))


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('p6', w) - 0.1 for w in ('美国的富国银行', '有一本专门', '可它给自己', '有的员工', '二零一六年')]
    if t < m2: cut(cv, t, [(t0, 'st_book', {}), (m1, 'wf_phi', dict(z=(1.02, 1.08)))], m2); low(cv, t, t0 + 0.2, '写得好听 ≠ 做得到', te=m1); low(cv, t, m1 + 0.1, '富国银行', '美国大银行', size=P(100, 120)); return
    if t < m4:
        bgshot(cv, t, 'wf_phi', m2, m4, 0.22); a = on(t, m2, 0.2); xb, yb, w, h = P((CX, 560, 860, 500), (500, 500, 700, 600)); card(cv, xb - w / 2, yb - h / 2, xb + w / 2, yb + h / 2, (0.93, 0.90, 0.83), a, None, r=10); L = layer(); rect(L, xb - w / 2, yb - h / 2, xb - w / 2 + 26, yb + h / 2, r=8); fill(cv, L, (0.70, 0.12, 0.10), a); y = yb - h / 2
        label(cv, '愿景与价值观', xb + 10, y + P(84, 110), P(60, 64), INKD, a, 'sans_black', shadow=0); k = on(t, WT('p6', '客户买得多') - 0.1)
        for i, s in enumerate(('客户买得多，', '是服务得特别好的', '结果。')): label(cv, s, xb + 10, y + P(200, 250) + i * P(72, 82), P(52, 54), (0.62, 0.10, 0.08), k * a, 'serif_semi', shadow=0)
        label(cv, '小册子，自绘示意', xb + w / 2 - 20, y + h - 32, 24, (0.45, 0.42, 0.38), a, 'sans_med', 'r', shadow=0)
        k = on(t, m3); xc, yc = P((CX, 960), (1370, 260)); label(cv, '定的目标：每户人家，平均买', xc, yc, P(50, 48), WHITE, k, 'sans_black'); nn = 8 * lin(t, WT('p6', '平均买它') - 0.1, WT('p6', '八样产品') + 0.3); IC = ('credit_card', 'savings', 'account_balance', 'home', 'directions_car', 'phone_iphone', 'shield', 'payments'); s = P(56, 74); dx = P(122, 180)
        for i in range(8): r_, c = P((0, i), divmod(i, 4)) if VERT else divmod(i, 4); q = clamp(nn - i) * k; tile(cv, xc + (c - P(3.5, 1.5)) * dx, yc + P(110, 150) + r_ * 180, s * (0.8 + 0.2 * eback(q)) if q > 0 else s, IC[i], GOLD if False else (0.78, 0.50, 0.16), q)
        num(cv, xc, yc + P(262, 510), '8', '样产品', on(t, WT('p6', '八样产品') - 0.1), P(130, 150)); source(cv, '资料：富国银行小册子与年报，引自 Public Citizen 报告', a); return
    if t < m5: shot(cv, t, 'laptop', m4, m5); low(cv, t, WT('p6', '私自替') - 0.1, '私自替客户开户', '为了完成任务', size=P(84, 100), col=PINK); return
    shot(cv, t, 'judge', m5, t1, z=(1.03, 1.1), gain=0.7); k = on(t, m5 + 0.1); u = ease(lin(t, m5 + 0.3, WT('p6', '一亿八千') + 0.35)); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(960, 1100), y + 100, 0.55 * k); label(cv, '2016 年 · 罚款', P(56, 96) - 13, y - P(120, 136), P(42, 44), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '%.2f' % (1.85 * u), '亿美元', k, P(180, 200), anchor='l', grad=REDG, col=PINK)


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('p7', w) - 0.1 for w in ('战略专家', '叫作流程优势', '它长在', '能让成本', '对手想靠')]
    if t < m1: orch(cv, t, t0, m1 + 1, gain=0.8); big(cv, '什么时候，才算护城河？', CX, P(1290, 886), P(84, 100), on(t, t0 + 0.2), WHITE); return
    if t < m2:
        bgshot(cv, t, 'st_book', m1, m2, 0.30); a = on(t, m1, 0.2); x, y = P(CX, 640), P(640, 450); w, h = P(460, 400), P(640, 560); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.09, 0.16, 0.30), a, (0.55, 0.64, 0.82), r=8, w=3, glow=0.2); big(cv, '7', x, y - P(130, 110), P(210, 190), a, GOLD, GOLDG); label(cv, 'POWERS', x, y + P(30, 24), P(72, 64), WHITE, a, 'sans_black'); label(cv, 'Hamilton Helmer', x, y + P(230, 200), P(40, 36), (0.80, 0.85, 0.95), a, 'sans_bold'); label(cv, '封面为自绘示意', x, y + h / 2 - 24, 24, (0.6, 0.66, 0.78), a, 'sans_med')
        if VERT: label(cv, '汉密尔顿·赫尔默', CX, 1070, 64, WHITE, a, 'sans_black'); label(cv, '商业战略专家', CX, 1150, 42, GOLD, a, 'sans_bold')
        else: label(cv, '汉密尔顿·赫尔默', 1290, 400, 76, WHITE, a, 'sans_black'); label(cv, '商业战略专家', 1290, 500, 46, GOLD, a, 'sans_bold')
        return
    if t < m3: shot(cv, t, 'toy_moto', m2, m3, z=(1.04, 1.12), gain=0.45); a = on(t, m2, 0.25); y = P(680, 440); big(cv, '流程优势', CX, y, P(200, 240), a, GOLD, GOLDG); label(cv, 'Process Power', CX, y + P(180, 200), P(60, 66), WHITE, a, 'corm_med'); return
    bgshot(cv, t, 'toy_moto', m3, t1, 0.20); a = on(t, m3, 0.2); title(cv, '流程优势', a, GOLD, P(340, 190), P(70, 72)); rows3(cv, t, (('calendar_month', '长在日常里', m3, SKY), ('savings', P('成本更低，或东西更好', '让成本更低，或者东西更好'), m4, TEAL), ('hourglass_bottom', P('想追上，没有近路', '对手想追上，没有近路'), WT('p7', '只能花很长') - 0.1, GOLD)), P(560, 360), P(240, 180), size=P(60, 62))


def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p8', w) - 0.1 for w in ('这一期要补', '通用那座', '攒下来的', '一身坏习惯')]
    if t < m2: shot(cv, t, 'fre_work', t0, m2, z=(1.02, 1.08), gain=0.55); y = P(640, 420); label(cv, '第 07 期：经验，要靠时间来攒', CX, y - P(120, 130), P(54, 60), WHITE, on(t, t0 + 0.2), 'sans_black'); big(cv, '光有时间，还不够', CX, y + P(30, 30), P(112, 140), on(t, WT('p8', '光有时间') - 0.1), GOLD, GOLDG); return
    bgshot(cv, t, 'cad_axles', m2, t1, 0.20); a = on(t, m2, 0.2); n = 19 * lin(t, m2 + 0.2, WT('p8', '将近二十年') + 0.6); g = on(t, m3 + 0.2, 0.6); x0, x1 = P(140, 420), P(940, 1500); yb = P(1230, 800); h = P(38, 26); r_ = np.random.default_rng(2)
    title(cv, '通用那座老工厂', a, WHITE, P(330, 170), P(62, 62)); q = xfade(t, m4 + 0.1)
    for i in range(19):
        k = clamp(n - i)
        if k <= 0: continue
        dl, dr = r_.uniform(-26, 26, 2); y = yb - i * h; c = mix((0.42, 0.50, 0.62), (0.40, 0.33, 0.28), g); c = mix(c, INK, 0.18 * (i % 3)); L = layer(); rect(L, x0 + dl, y - h + 4 - 20 * (1 - k), x1 + dr, y - 2 - 20 * (1 - k), r=8); fill(cv, L, c, a * k)
    yy = 1963 + n; label(cv, '%d' % min(1982, int(round(yy))), x1 - 30, yb - 19 * h - P(60, 44), P(90, 84), GOLD, a, 'sans_black', 'r'); label(cv, '攒了将近 20 年', x0 - 14, yb - 19 * h - P(60, 44), P(56, 56), WHITE, a * q[0], 'sans_black', 'l'); label(cv, '一身坏习惯', x0 - 14, yb - 19 * h - P(60, 44), P(66, 66), PINK, a * q[1], 'sans_black', 'l')
    for i, s in enumerate(('缺勤', '喝酒', '装错了也往下走')): stamp(cv, s, CX + P((-250, 230, 0), (-300, 250, -20))[i], yb - h * (4 + 5.2 * i), on(t, m4 + 0.15 + 0.22 * i), RED, P(54, 50))


def s_p9(cv, t, t0, t1):
    ks = [WT('p9', w) - 0.1 for w in ('出了问题', '换了人', '它有没有变成')]
    if t < WT('p9', '问三个') - 0.1: orch(cv, t, t0, t1, z=(1.0, 1.08), gain=0.72); big(cv, '看不见的本事，怎么看？', CX, P(1290, 886), P(84, 100), on(t, t0 + 0.3), WHITE); return
    deep(cv, t); three(cv, t, on(t, WT('p9', '问三个') - 0.1), [on(t, k) for k in ks], title_='问三个问题')
