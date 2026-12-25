# 第 19 期分镜 · 02 第一问：还能再造一座吗（a1–a7）+ 03 第二问：往后还有人走吗（b1–b8）
def s_a1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('a1', '巴菲特执掌', '叫BNSF', '它有三万', '一万三千', '九十九条', '在账本上', '可是巴菲特在', '至少得', '还要花上')
    if t < m1: ask(cv, t, 0, on(t, t0 + 0.05), t0 + 0.25); return
    if t < m3: cut(cv, t, [(m1, 'rail1', {}), (m2, 'bn_d', dict(z=(1.04, 1.10)))], m3); low(cv, t, m1 + 0.3, '伯克希尔旗下的铁路', '巴菲特执掌多年', te=m2 - 0.02); low(cv, t, m2 + 0.05, 'BNSF 铁路', '伯克希尔旗下'); return
    if t < m6:
        cut(cv, t, [(m3, 'bn_b', dict(z=(1.02, 1.08))), (m4, 'rl_bridge', {}), (m5, 'rl_tunnel', {})], m6)
        for ts, te, n, u, pre in ((m3, m4, '3.8', '万公里干线', ''), (m4, m5, '1.3', '万多座桥', ''), (m5, m6, '99', '条隧道', '')):
            if ts <= t < te: num(cv, P(56, 96), P(1186, 744), n, u, on(t, ts + 0.03), P(150, 160), anchor='l', pre=pre)
        return
    if t < m7: doc(cv, t, 'brk0', m6, m7, m6 + 0.5, w=P(0.90, 0.93), cap='伯克希尔 2023 年股东信'); low(cv, t, m6 + 0.9, '账本上：700 亿美元', col=SKY); return
    if t < m8: doc(cv, t, 'brk', m7, m8, m8 - 1.3, w=P(0.90, 0.93), cap='伯克希尔 2023 年股东信'); low(cv, t, m7 + 0.5, '照样再造一套，要多少？', '巴菲特的估计'); return
    bgshot(cv, t, 'rl_freight', m8, t1, 0.12); a = on(t, m8, 0.25); title(cv, '再造一套，要花多少？', a, WHITE, P(320, 190), P(62, 64)); bars(cv, [(700, '700 亿', '账面', (0.46, 0.52, 0.62), 1.0), (5000, '至少 5000 亿', '照样再造', GOLD, ease(lin(t, m8 + 0.1, m8 + 1.0)))], P(60, 360), P(1020, 1180), P(1170, 800), P(640, 470), 5000, a, size=P(64, 64), lsize=P(46, 46), w=0.5)
    z = pop(t, m9 + 0.1); label(cv, '还要花上', P(290, 1470), P(560, 420), P(50, 56), WHITE, z[1], 'sans_black'); big(cv, '几十年', P(290, 1470), P(670, 530), P(110, 130), z[1], GOLD, GOLDG, scale=z[0]); source(cv, '单位：美元。伯克希尔 2023 年股东信', a)


_PL = [(i, j) for j in range(9) for i in range(9)]
def landmap(cv, t, a, kl, gap=0.0, fillk=0.0, block=0.0, box_=None):
    """一片地：铁路要连成一条线；gap = 中间断开；fillk = 房子盖满；block = 线被挡住"""
    X0, Y0_, X1, Y1_ = box_ or P((70, 440, 1010, 1240), (360, 230, 1560, 830)); nx, ny = P(8, 12), P(7, 6); dx, dy = (X1 - X0) / nx, (Y1_ - Y0_) / ny; card(cv, X0 - 14, Y0_ - 14, X1 + 14, Y1_ + 14, (0.07, 0.085, 0.10), 0.95 * a, LINE, r=20, w=3, glow=0.1); r = np.random.default_rng(3); row = lambda i: int(round((ny - 1) * (0.72 - 0.42 * i / (nx - 1) + 0.12 * math.sin(i * 1.3))))
    old = {(int(q[0] * nx), int(q[1] * ny)) for q in r.random((P(6, 8), 2))}; od = r.permutation(nx * ny)
    for n in range(nx * ny):
        i, j = n % nx, n // nx; x, y = X0 + (i + .5) * dx, Y0_ + (j + .5) * dy; on_l = abs(j - row(i)) < 0.5; k = 1.0 if ((i, j) in old and not on_l) else clamp(fillk * (nx * ny + 8) / 8 - od[n] / 8)
        L = layer(); rect(L, x - dx / 2 + 4, y - dy / 2 + 4, x + dx / 2 - 4, y + dy / 2 - 4, r=8); fill(cv, L, (0.115, 0.165, 0.135), a)
        if k > 0.01 and not (on_l and block <= 0): g = _e.GMASK; _e.GMASK = None; icon(cv, 'home', x, y, P(64, 62), mix((0.60, 0.66, 0.76), RED, 0.75 if on_l and block > 0 else 0), a * k * (0.95 if on_l else 0.62)); _e.GMASK = g
    pts = [(X0 - 10, Y0_ + (row(0) + .5) * dy)] + [(X0 + (i + .5) * dx, Y0_ + (row(i) + .5) * dy) for i in range(nx)] + [(X1 + 10, Y0_ + (row(nx - 1) + .5) * dy)]
    if block <= 0:
        if gap <= 0.01: path(cv, pts, GOLD, a, kl, 13, 0.7)
        else:
            path(cv, pts, GOLD, a, 0.47, 13, 0.5); path(cv, pts[::-1], GOLD, a, 0.41, 13, 0.5); x, y = ppos(pts, 0.53); L = layer(); circle(L, (x, y), P(52, 48), 8); line(L, (x - 26, y - 26), (x + 26, y + 26), 9); line(L, (x - 26, y + 26), (x + 26, y - 26), 9); stroke_layer(cv, L, RED, a * gap, glow=0.8)
    else: path(cv, pts, GOLD, a * 0.85 * block, 1.0, 6, 0.3, dash=22)


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a2', '铁路要的', '中间断', '一百多年前', '今天，就算', '也很难再')
    if t < m1: shot(cv, t, 'rl_grade2', t0, m1); low(cv, t, t0 + 0.2, '钱，还不是最难的'); return
    if t < m3 or t >= m4:
        deep(cv, t)
        if t < m3: a = on(t, m1, 0.25); landmap(cv, t, a, ease(lin(t, m1 + 0.2, m2 - 0.1)), gap=on(t, m2)); f1, f2 = xfade(t, m2, 0.4); title(cv, '一条连着一条的地', a * f1, WHITE, P(330, 180)); title(cv, '断一截，都不行', a * f2, PINK, P(330, 180))
        else: a = on(t, m4, 0.25); landmap(cv, t, a, 1.0, fillk=ease(lin(t, m4, m4 + 1.5)), block=1.0); f1, f2 = xfade(t, m5, 0.4); title(cv, '今天', a * f1, WHITE, P(330, 180)); title(cv, '再也拼不出这样一条线', a * f2, GOLD, P(330, 180))
        return
    cut(cv, t, [(m3, 'rl_work', {}), (WT('a2', '还没有盖') - 0.3, 'rl_sand', {})], m4); low(cv, t, m3 + 0.1, '沿线很多地方，还空着', '一百多年前', size=P(72, 84))


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a3', '底特律河上', '老桥的主人', '又是打官司', '又是花了', '推动一次', '结果，官司', '公投也没有')
    if t < m1: shot(cv, t, 'cal' if has('cal') else 'dusk1', t0, m1); low(cv, t, t0 + 0.2, '再看要花多少年'); return
    if t < m2: shot(cv, t, 'am_e', m1, m2, z=(1.02, 1.08)); num(cv, P(56, 96), P(1186, 744), '2000', '年前后', on(t, WT('a3', '二零零零') - 0.1), P(150, 160), anchor='l'); label(cv, '有人提出：再造一座桥', P(56, 96) - 14, P(1080, 640), P(48, 50), WHITE, on(t, WT('a3', '二零零零') - 0.1), 'sans_black', 'l'); return
    if t < m3: shot(cv, t, 'am_sign', m2, m3, z=(1.04, 1.12)); low(cv, t, m2 + 0.1, '老桥的主人，不答应'); return
    if t < m4: shot(cv, t, 'judge', m3, m4); low(cv, t, m3 + 0.05, '打官司'); return
    if t < m5: shot(cv, t, 'usd_mac', m4, m5); num(cv, P(56, 96), P(1186, 744), '3000', '多万美元', on(t, m4 + 0.05), P(150, 160), anchor='l'); return
    deep(cv, t); a = on(t, m5, 0.3); title(cv, '拦第二座桥', a, WHITE, P(330, 200), P(68, 72)); B = [(80, 440, 1000, 800), (80, 870, 1000, 1230)] if VERT else [(180, 300, 920, 800), (1000, 300, 1740, 800)]
    for (x0, y0, x1, y1), ic, s, s2, ts, c in zip(B, ('gavel', 'how_to_vote'), ('打官司', '全州公投'), ('密歇根州，2012 年', '密歇根州，2012 年'), (m6, m7), (SKY, TEAL)):
        k = on(t, ts); card(cv, x0, y0, x1, y1, (0.06, 0.07, 0.095), 0.94 * a, mix(LINE, RED, k), r=26, w=4, glow=0.3 * k); xc = (x0 + x1) / 2; yi = P(y0 + 180, y0 + 150); xi = P(x0 + 170, xc); icon(cv, ic, xi, yi, P(170, 170), mix(c, MUTE, 0.6 * k), a); X = P(x0 + 590, xc); label(cv, s, X, P(y0 + 120, y0 + 300), P(68, 66), WHITE, a, 'sans_black')
        z = pop(t, ts + 0.15); y = P(y0 + 240, y0 + 410)
        if z[1] > 0: stamp(cv, '没打赢' if ic == 'gavel' else '没通过', X, y, z[1], RED, int(P(64, 64) * z[0]))
    source(cv, '密歇根州 2012 年公投；桥主方面花费约 3300 万美元', a)


def s_a4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('a4', '新桥也直到', '二零二六年夏', '造桥，用了', '动工之前', '用了将近', '难再造的', '而是地', '是时间'); b = _r3info('build_' + _o); te = min(m3, b['base'] + b['n'] / FPS) if b else m3
    if t < te:
        r3d(cv, t, 'build', shade=0.75); k = ease(lin(t, m1, m1 + 0.8)) ; a = on(t, t0 + 0.2); f1, f2 = xfade(t, WT('a4', '才动工') + 0.1, 0.4); u = lin(t, WT('a4', '才动工'), WT('a4', '才通车') + 0.4); yr = 2018 + int(round(8 * u)); X, Y = CX, P(360, 260)
        big(cv, str(2000 + int(round(18 * ease(lin(t, t0, WT('a4', '才动工') - 0.2))))) if t < WT('a4', '才动工') else str(yr), X, Y, P(160, 170), a, GOLD, GOLDG); label(cv, '一直是图纸', X, Y + P(125, 126), P(56, 54), WHITE, a * f1, 'sans_black'); label(cv, '动工了' if yr < 2026 else '通车', X, Y + P(125, 126), P(56, 54), TEAL, f2, 'sans_black'); return
    if t < m6:
        bgshot(cv, t, 'gh_sup', te, m6, 0.14); a = on(t, te, 0.25); title(cv, '第二座桥，等了多少年？', a, WHITE, P(330, 200), P(64, 66)); x0, x1 = P(80, 260), P(1000, 1660); u = (x1 - x0) / 18.0
        for y, n, c, ts, s1, s2 in ((P(640, 400), 8, TEAL, m3, '造桥', '8 年'), (P(960, 640), 18, GOLD, m4, '动工之前：研究、审批、征地、官司', '将近 18 年')):
            k = ease(lin(t, ts, ts + (0.8 if n == 8 else m5 - m4 + 0.3))); q = on(t, ts); label(cv, s1, x0 - 14, y - P(72, 70), P(50, 52), WHITE, q, 'sans_black', 'l'); card(cv, x0, y - 32, x1, y + 32, (0.075, 0.085, 0.11), 0.9 * a, LINE, r=14, w=2, glow=0.1)
            for i in range(n):
                w = clamp(k * n - i)
                if w > 0.02: L = layer(); rect(L, x0 + i * u + 5, y - 24, x0 + i * u + 5 + (u - 10) * w, y + 24, r=7); fill(cv, L, c, a)
            big(cv, s2, x1, y + P(100, 96), P(84, 88), on(t, ts + (0.3 if n == 8 else m5 - m4)), c, None, 'r')
        return
    if t < m7: shot(cv, t, 'gh_24', m6, m7, z=(1.02, 1.08)); low(cv, t, m6 + 0.1, '难的，常常不是钢铁'); return
    shot(cv, t, 'gh_26', m7, t1, z=(1.02, 1.08), gain=0.45)
    for i, (s, ts) in enumerate((('地', m7), ('许可', WT('a4', '是许可') - 0.1), ('时间', m8))): z = pop(t, ts); big(cv, s, P(CX, 480 + 480 * i), P(520 + 250 * i, 470), P(170, 180), z[1], (SKY, TEAL, GOLD)[i], scale=z[0])


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a5', '集装箱船', '最大的船', '能用二十', '人工智能', '照字面看', '可是，它守')
    if t < m2: cut(cv, t, [(t0, 'port2', {}), (m1, 'ship4', dict(gain=0.85))], m2); low(cv, t, t0 + 0.3, '也很重，也不容易过时', te=m1 - 0.02, size=P(72, 84)); low(cv, t, m1 + 0.05, '集装箱船'); return
    if t < m4:
        shot(cv, t, 'ship4', m1, m4, gain=0.85); a = on(t, m2 + 0.1); f1, f2 = xfade(t, m3, 0.4); num(cv, P(56, 96), P(1186, 744), '400', '米长', a * f1, P(160, 170), anchor='l'); num(cv, P(56, 96), P(1186, 744), '20', '多年', a * f2, P(160, 170), anchor='l', pre='能用 '); return
    if t < m5: shot(cv, t, 'port1', m4, m5); low(cv, t, m4 + 0.2, '人工智能，运不了箱子', size=P(72, 84)); return
    bgshot(cv, t, 'port2', m5, t1, 0.13); a = on(t, m5, 0.3); title(cv, '照字面看，它也是 HALO', a, WHITE, P(340, 210), P(64, 68)); rows3(cv, t, [('check_circle', '资产重', m5 + 0.3, TEAL), ('check_circle', '不容易过时', WT('a5', '它也算得上') + 0.1, TEAL)], P(560, 380), P(230, 180)); z = pop(t, m6); big(cv, '守得住吗？', CX, P(1060, 760), P(130, 130), z[1], GOLD, GOLDG, scale=z[0])


def s_a6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('a6', '运一个大箱子', '平均要一万', '船公司赚了', '纷纷去订', '到了二零二三', '港口不堵', '平均只要', '跌了八成'); m9 = WT('a6', '而之前') - 0.1
    if t < m1: cut(cv, t, [(t0, 'port6', {}), (WT('a6', '很多港口') - 0.1, 'port8', {})], m1); low(cv, t, t0 + 0.4, '很多港口都在堵', '2021 年'); return
    if t < m3: shot(cv, t, 'cont1', m1, m3); num(cv, P(56, 96), P(1186, 744), '1', '万多美元', on(t, m2 + 0.05), P(150, 160), anchor='l', pre='平均要 '); label(cv, '运一个大箱子，最贵的时候', P(56, 96) - 14, P(1080, 640), P(48, 50), WHITE, on(t, m1 + 0.2), 'sans_black', 'l'); return
    if t < m5: cut(cv, t, [(m3, 'usd_mac', dict(off=3.0)), (m4, 'weld5', {})], m5); low(cv, t, m3 + 0.05, '船公司赚了大钱', te=m4 - 0.02); low(cv, t, m4 + 0.05, '纷纷去订新船'); return
    if t < m9:
        bgshot(cv, t, 'port5', m5, m9, 0.12); a = on(t, m5, 0.3); title(cv, '运一个大箱子，平均要多少？', a, WHITE, P(320, 190), P(60, 64)); bars(cv, [(10377, '约 1.04 万', '2021 年 9 月', PINK, 1.0), (1719, '约 1700', '2023 年 5 月', SKY, ease(lin(t, m7, m7 + 0.6)))], P(60, 360), P(1020, 1180), P(1170, 800), P(620, 460), 10377, a, size=P(64, 64), lsize=P(46, 46), w=0.5)
        z = pop(t, m8); X = P(770, 1470); label(cv, '跌了', X, P(620, 430), P(56, 58), WHITE, z[1], 'sans_black'); big(cv, '八成多', X, P(730, 540), P(110, 120), z[1], SKY, BLUEG, scale=z[0]); source(cv, '单位：美元，40 英尺箱平均运价。德鲁里世界集装箱运价指数', a); return
    shot(cv, t, 'port7', m9, t1); low(cv, t, m9 + 0.1, '新船，还在一条条交货', col=GOLD, size=P(72, 84))


def s_a7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a7', '可是船厂', '谁有钱', '所以，第一问', '能不能很快', '花钱就能'); b = _r3info('ships_' + _o); s0 = b['base'] if b else m1; te = b['base'] + b['n'] / FPS if b else m3
    if t < s0: shot(cv, t, 'ship4', t0, s0, off=9.0); low(cv, t, t0 + 0.2, '还是那么大，那么重'); return
    if t < te: r3d(cv, t, 'ships', shade=0.8); head2(cv, '船厂开着门', '谁有钱，谁都能订', on(t, m1 + 0.05), on(t, m2), P(330, 210), P(72, 74), x=P(CX, 1480)); return
    if t < m5: zoomst(cv, t, 'gst', te, m5, z=(1.0, 1.05), shade=0.8); head2(cv, '不光是贵不贵', '还有：能不能很快再放一个？', on(t, WT('a7', '不光是') - 0.1), on(t, WT('a7', '还有别人') - 0.05), P(330, 764), P(68, 76)); return
    shot(cv, t, 'port4', m5, t1); low(cv, t, m5 + 0.05, '花钱就能买到的', te=WT('a7', '也拦不住') - 0.12); low(cv, t, WT('a7', '也拦不住') - 0.08, '再重，也拦不住人', col=GOLD)


def s_b1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b1', '昆明郊外', '一九一二年', '是中国大陆', '最早的两台', '从德国买来', '其中一台', '重新装进')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), WT('b1', '往后，还得') - 0.1); return
    if t < m4: cut(cv, t, [(m1, 'slb_4', dict(z=(1.02, 1.08))), (m2, 'slb_1', dict(z=(1.02, 1.08)))], m4); low(cv, t, m1 + 0.1, '石龙坝水电站', '昆明郊外', te=m2 - 0.02); num(cv, P(56, 96), P(1186, 744), '1912', '年开始发电', on(t, m2 + 0.05), P(140, 150), anchor='l'); label(cv, '中国大陆第一座水电站', P(56, 96) - 14, P(1078, 640), P(50, 52), WHITE, on(t, m3), 'sans_black', 'l'); return
    cut(cv, t, [(m4, 'slb_u', dict(z=(1.02, 1.10))), (m6, 'slb_3', dict(z=(1.02, 1.07))), (m7, 'slb_u', dict(z=(1.18, 1.26), c0=P((0.70, 0.5), (0.66, 0.55))))], t1); low(cv, t, m4 + 0.1, '两台德国发电机', '最早的', te=m6 - 0.02); low(cv, t, m6 + 0.05, '拆走，又被找了回来', '其中一台', te=m7 - 0.02); low(cv, t, m7 + 0.03, '重新装进老厂房', '其中一台', col=GOLD)


def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b2', '机器换过', '厂房修过', '可是有两件', '河水', '城里的人'); cut(cv, t, [(t0, 'slb_25', dict(z=(1.02, 1.08))), (m1, 'slb_2', dict(z=(1.02, 1.05))), (m3, 'dusk1', {}), (m4, 'water2', {}), (m5, 'city_n', {})], t1)
    low(cv, t, WT('b2', '到二零二五') - 0.1, '还在发电', '一百多年后，2025 年', te=m1 - 0.02); low(cv, t, m1 + 0.03, '机器换过', te=m2 - 0.02); low(cv, t, m2 + 0.03, '厂房修过', te=m3 - 0.02); low(cv, t, m3 + 0.1, '有两件事，一直没变', te=m4 - 0.02); low(cv, t, m4 + 0.03, '水，往低处流', '没变的，一', te=m5 - 0.02); low(cv, t, m5 + 0.03, '城里的人，要用电', '没变的，二', col=GOLD)


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b3', '它的厂房', '可是电视', '买等离子的人', '最后，连供应', '从二零一一', '不到四年', '亏了二十一')
    if t < m1: shot(cv, t, 'pdp_evo' if False else 'pdp_pz', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '再看那座屏幕厂'); return
    if t < m2: shot(cv, t, 'mach1', m1, m2, off=3.0); low(cv, t, m1 + 0.1, '厂房和机器，都不算旧'); return
    if t < m4:
        bgshot(cv, t, 'pdp_wall', m2, m4, 0.12); a = on(t, m2, 0.3); title(cv, '电视行业，换了方向', a, WHITE, P(320, 190), P(66, 68)); cols, n = P(5, 9), P(25, 27); dx, dy = P(184, 150), P(150, 170); x0 = CX - (cols - 1) * dx / 2; y0 = P(500, 370); od = np.random.default_rng(5).permutation(n); u = ease(lin(t, WT('b3', '液晶') - 0.2, m4 - 0.5)) * (n - 1)
        for i in range(n):
            k = clamp(u - od[i]); x, y = x0 + (i % cols) * dx, y0 + (i // cols) * dy; icon(cv, 'tv', x, y, P(140, 126), mix(PINK, SKY, k), a)
        for i, (s, c) in enumerate((('等离子', PINK), ('液晶', SKY))): x = CX + (-190 if i == 0 else 110); y = P(1250, 832); L = layer(); rect(L, x - 46, y - 18, x - 10, y + 18, r=6); fill(cv, L, c, a); label(cv, s, x - 4, y, P(48, 46), WHITE, a, 'sans_black', 'l')
        label(cv, '示意', P(1020, 1800), P(1338, 896), 24, MUTE, a, 'sans_med', 'r'); return
    if t < m5: shot(cv, t, 'garage2', m4, m5, gain=0.8); low(cv, t, m4 + 0.05, '供应零件的厂家，不做了', size=P(70, 84)); return
    shot(cv, t, 'pdp_wall', m5, t1, z=(1.04, 1.10), gain=0.62); label(cv, '2011 年—2014 年 8 月', P(56, 96) - 14, P(1078, 632), P(50, 52), WHITE, on(t, m5 + 0.1), 'sans_black', 'l'); num(cv, P(56, 96), P(1186, 744), '21', '亿多元', on(t, m7), P(160, 170), anchor='l', pre='亏损 ', col=PINK, grad=REDG)


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b4', '过河这件事', '今天的人也', '等离子屏幕', '这种屏幕', '东西结不结实', '它背后的那件', '是另一回事')
    if t >= m5: shot(cv, t, 'am_sun', m5, t1, z=(1.02, 1.08), gain=0.5, cap=False); neq(cv, t, '结不结实', '会不会过时', m5 + 0.1, m6 + 0.2, WT('b4', '会不会过时') - 0.1, sz=P(140, 130)); return
    deep(cv, t); B = [(50, 300, 1030, 780), (50, 830, 1030, 1310)] if VERT else [(80, 180, 940, 850), (980, 180, 1840, 850)]
    for i, ((x0, y0, x1, y1), k, c, ts, s1, tu, s2) in enumerate(zip(B, ('am_drive', 'pdp_wall'), (GOLD, PINK), (t0 + 0.1, m3), ('桥 → 过河', '屏幕 → 一种电视'), (m2, m4), ('一百年前要，今天也要', '电视还在，它没人要了'))):
        a = on(t, ts); panel(cv, k, t, x0, y0, x1, y1, a, t0, t1, edge=c, r=24, c=(0.5, 0.60) if i == 0 else None); L = layer(); rect(L, x0, y0, x1, y1, r=24); fill(cv, L, (0, 0, 0), a * 0.50); xc, yc = (x0 + x1) / 2, (y0 + y1) / 2; big(cv, s1, xc, yc - 60, P(92, 88), a, WHITE); label(cv, s2, xc, yc + 80, P(66, 62), c, on(t, tu), 'sans_black')


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b5', '亚马逊', '数据中心，能用', '里面的芯片', '只能用五', '因为人工', '它还把', '从六年')
    if t < m1: shot(cv, t, 'site2', t0, m1); low(cv, t, t0 + 0.3, '同一个院子里'); return
    if t < m2 + 0.4: doc(cv, t, 'amz30', m1, m2 + 0.4, m1 + 1.2, w=P(0.62, 0.74), cap='亚马逊 2025 年年报', cx=P(0.70, 0.60)); return
    if t < m5:
        bgshot(cv, t, 'srv4', m2, m5, 0.14); a = on(t, m2 + 0.4, 0.3); x0, x1 = P(90, 300), P(990, 1620); u = (x1 - x0) / 30.0; T_ = [(P(560, 330), '数据中心的房子', '30 年以上', GOLD, m2 + 0.4), (P(930, 620), '里面的芯片和服务器', '5—6 年', SKY, m3)]; title(cv, '能用多少年？', a, WHITE, P(330, 190))
        y, s, s2, c, ts = T_[0]; label(cv, s, x0 - 14, y - 66, P(50, 52), WHITE, a, 'sans_black', 'l'); big(cv, s2, x1, y - 66, P(64, 66), a, c, None, 'r'); k = ease(lin(t, ts, ts + 1.2)); L = layer(); rect(L, x0, y - 20, x0 + (x1 - x0) * max(0.02, k), y + 44, r=12); fill(cv, L, c, a)
        y, s, s2, c, ts = T_[1]; q = on(t, ts); label(cv, s, x0 - 14, y - 66, P(50, 52), WHITE, q, 'sans_black', 'l'); big(cv, s2, x1, P(y + 130, y - 66), P(84, 66), on(t, m4), c, None, 'r'); k = ease(lin(t, ts + 0.3, m5 - 0.3)) * 5.4
        for i in range(6):
            w = clamp(k - i); L_ = 5.5 * u if i < 5 else 2.5 * u
            if w > 0.02: L = layer(); rect(L, x0 + i * 5.5 * u + 4, y - 20, x0 + i * 5.5 * u + 4 + (L_ - 8) * w, y + 44, r=10); fill(cv, L, mix(c, INK, 0.14 * (i % 2) * 2), q)
        if VERT: label(cv, '换了一批，又一批', x0 - 14, y + 130, 48, MUTE, on(t, ts + 1.5), 'sans_black', 'l')
        source(cv, '亚马逊 2025 年年报', a); return
    if t < m6: shot(cv, t, 'sv_run', m5, m6); low(cv, t, m5 + 0.05, '技术，变得太快'); return
    doc(cv, t, 'amz5', m6, t1, m6 + 0.3, w=P(0.88, 0.90), cap='亚马逊 2025 年年报', dur=1.4); label(cv, '一部分服务器，预计能用', P(56, 96) - 14, P(1090, 640), P(48, 50), WHITE, on(t, m6 + 0.5), 'sans_black', 'l'); q = on(t, m7); num(cv, P(56, 96), P(1210, 760), '6', '年', q, P(140, 150), anchor='l', col=MUTE, grad=None); k = on(t, WT('b5', '缩短到') - 0.1); garrow(cv, (P(330, 390), P(1215, 765)), (P(480, 560), P(1215, 765)), k, 1.0, WHITE, 9, 30); num(cv, P(530, 620), P(1210, 760), '5', '年', on(t, WT('b5', '缩短到') + 0.1), P(150, 160), anchor='l')


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b6', '林迪效应', '写《反脆弱》', '一本书', '就可以指望', '照这么说')
    if t < m1: shot(cv, t, 'books1', t0, m1); low(cv, t, t0 + 0.3, '有人会提起一个词'); return
    if t < m2: shot(cv, t, 'books2', m1, m2, gain=0.6); z = pop(t, m1); big(cv, '林迪效应', CX, P(700, 470), P(190, 230), z[1], GOLD, GOLDG, scale=z[0]); return
    if t < m3: shot(cv, t, 'books3', m2, m3); low(cv, t, m2 + 0.1, '塔勒布的比方', '《反脆弱》作者'); return
    if t < m5:
        bgshot(cv, t, 'books4', m3, m5, 0.15); a = on(t, m3, 0.3); x0, x1 = P(100, 320), P(980, 1600); xm = (x0 + x1) / 2; y = P(800, 540); icon(cv, 'menu_book', CX, P(480, 290), P(220, 200), LAMP, a); k1 = ease(lin(t, WT('b6', '已经印了') - 0.2, WT('b6', '四十年') + 0.4)); k2 = ease(lin(t, m4 + 0.2, m4 + 1.4)); h = P(50, 46)
        card(cv, x0, y - h, x1, y + h, (0.075, 0.085, 0.11), 0.9 * a, LINE, r=18, w=3, glow=0.1)
        if k1 > 0.02: L = layer(); rect(L, x0 + 8, y - h + 8, x0 + 8 + (xm - x0 - 12) * k1, y + h - 8, r=12); fill(cv, L, (0.55, 0.60, 0.70), a)
        if k2 > 0.02: L = layer(); rect(L, xm + 4, y - h + 8, xm + 4 + (x1 - xm - 12) * k2, y + h - 8, r=12); fill(cv, L, GOLD, a)
        for X, s, n, c, k in (((x0 + xm) / 2, '已经印了', '40 年', WHITE, on(t, WT('b6', '已经印了') - 0.1)), ((xm + x1) / 2, '还能再印', '40 年', GOLD, on(t, m4))): label(cv, s, X, y + P(120, 110), P(48, 48), c, k * a, 'sans_black'); big(cv, n, X, y + P(210, 200), P(96, 100), k * a, c)
        source(cv, '塔勒布《反脆弱》；说法最早见于 1964 年的一篇文章', a); return
    shot(cv, t, 'lib1', m5, t1); low(cv, t, m5 + 0.2, '老东西，越老越靠得住？')


def s_b7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b7', '只适用于', '音乐', '这些不会', '钢铁不在', '桥身会老', '一直不过时')
    if t < m4: cut(cv, t, [(t0, 'book_r', {}), (m2, 'cel1', {}), (WT('b7', '想法') - 0.05, 'st_lamp', {}), (m3, 'books4', {})], m4); low(cv, t, m1 + 0.05, '只适用于', '书、音乐、想法', te=m3 - 0.02) if False else low(cv, t, m1 + 0.05, '书、音乐、想法', '这个说法，只适用于', te=m3 - 0.02); low(cv, t, m3 + 0.03, '不会磨坏的东西', '这个说法，只适用于'); return
    if t < m5: shot(cv, t, 'rust1', m4, m5); low(cv, t, m4 + 0.05, '钢铁，会锈', col=PINK); return
    zoomst(cv, t, 'q0', m5, t1, z=(1.0, 1.08), shade=0.7, gain=0.85); label(cv, '桥身会老', CX, P(278, 180), P(62, 64), MUTE, on(t, m5 + 0.05), 'sans_black'); label(cv, '一直不过时的，是', CX, P(372, 274), P(62, 64), WHITE, on(t, m6 + 0.05), 'sans_black'); z = pop(t, WT('b7', '过河') - 0.1); big(cv, '“过河”', CX, P(510, 414), P(150, 160), z[1], GOLD, GOLDG, scale=z[0])


def _rails():
    """示意的铁路网：在一块近似美国本土的轮廓里撒站点，每站连最近的几站"""
    X0, Y0_, X1, Y1_ = P((70, 470, 1010, 1040), (260, 250, 1400, 800)); O = np.array([(0.02, .05), (.25, .06), (.55, .06), (.68, .16), (.80, .20), (.97, .05), (.95, .28), (.88, .45), (.86, .62), (.92, .95), (.86, .92), (.80, .74), (.62, .78), (.52, .98), (.42, .80), (.25, .72), (.10, .62), (.03, .35)], np.float32); r = np.random.default_rng(12); N = []
    for _ in range(9000):
        if len(N) >= P(72, 84): break
        q = r.random(2) * (1, 1); q[0] = q[0] ** 0.82
        if cv2.pointPolygonTest(O, (float(q[0]), float(q[1])), False) < 0: continue
        if all(math.hypot((q[0] - n[0]) * 1.65, q[1] - n[1]) > P(0.105, 0.098) for n in N): N.append(q)
    E = set(); D = lambda a, b: math.hypot((a[0] - b[0]) * 1.65, a[1] - b[1])
    for i, a in enumerate(N):
        for j in sorted(range(len(N)), key=lambda j: D(a, N[j]))[1:4]: E.add((min(i, j), max(i, j)))
    pt_ = lambda n: (X0 + (X1 - X0) * n[0], Y0_ + (Y1_ - Y0_) * n[1]); return [(pt_(N[i]), pt_(N[j])) for i, j in sorted(E)]
_RL = None
def s_b8(cv, t, t0, t1):
    global _RL
    m1, m2, m3, m4, m5, m6, m7 = M('b8', '今天还在跑', '可是美国', '到了二零一一', '那些停掉', '就以为', '其实，不是', '是一直有用')
    if t < m2: cut(cv, t, [(t0, 'road_n' if False else 'rl_snow', {}), (m1, 'bn_c', dict(z=(1.02, 1.10)))], m2); low(cv, t, t0 + 0.3, '眼睛会骗人', te=m1 - 0.02); low(cv, t, m1 + 0.2, '看上去，都很了不起', '今天还在跑的老铁路'); return
    if t < m4:
        deep(cv, t); a = on(t, m2, 0.3); _RL = _RL or _rails(); n = len(_RL); od = np.random.default_rng(4).permutation(n); u = ease(lin(t, m3, m3 + 2.4)) * 0.45 * n; ke = ease(lin(t, m2, m2 + 1.0)); title(cv, '美国的铁路', a, WHITE, P(330, 180))
        G = _e.GMASK; _e.GMASK = None; L1, L2 = layer(), layer()
        for i, (p, q) in enumerate(_RL):
            d = clamp(u - od[i]); e = (p[0] + (q[0] - p[0]) * ke, p[1] + (q[1] - p[1]) * ke)
            if d < 1: line(L1, p, e, 7, 1 - d)
            if d > 0: line(L2, p, q, 4, d)
        stroke_layer(cv, L2, (0.27, 0.30, 0.36), a, glow=0); stroke_layer(cv, L1, GOLD, a, glow=0.6); _e.GMASK = G; Y = P(1160, 480)
        for i, (yr, v, c, ts) in enumerate((('1916 年', '40 万公里出头', GOLD, m2 + 0.6), ('2011 年', '22 万公里出头', SKY, m3 + 0.2))): x = P(290 + 500 * i, 1610); y = P(Y, 340 + 260 * i); k = on(t, ts); label(cv, yr, x, y - P(60, 56), P(46, 48), MUTE, k, 'sans_black'); label(cv, v, x, y + P(14, 20), P(56, 56), c, k, 'sans_black')
        source(cv, '线路图为示意，熄灭的比例按里程', a); return
    if t < m6: cut(cv, t, [(m4, 'hl_walk', dict(z=(1.02, 1.07))), (m5, 'am_two', dict(z=(1.02, 1.08)))], m6); low(cv, t, m4 + 0.1, '停掉的、拆掉的，看不见', size=P(72, 84), te=m5 - 0.02); low(cv, t, m5 + 0.05, '就以为，老的都值钱'); return
    shot(cv, t, 'bn_b', m6, t1, gain=0.45, cap=False, z=(1.02, 1.08)); label(cv, '不是老了就值钱', CX, P(620, 400), P(96, 104), MUTE, on(t, m6 + 0.1), 'sans_black'); label(cv, '一直有用的', CX, P(800, 550), P(120, 124), GOLD, on(t, m7 + 0.05), 'sans_black'); label(cv, '才活到今天', CX, P(950, 700), P(120, 124), GOLD, on(t, WT('b8', '才活到') - 0.1), 'sans_black')
