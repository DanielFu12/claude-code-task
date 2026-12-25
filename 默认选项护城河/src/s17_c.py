# 第 17 期分镜 · 04 第三问（c1–c7）+ 05 一楼的咖啡店（g1–g8）
def s_c1(cv, t, t0, t1):
    m1, m2, m3 = [WT('c1', w) - 0.1 for w in ('这场雪', '它一来', '也不算数')]
    if t < m1: slope(cv, t, 'c1', snow=0.35 + 0.65 * ease(lin(t, WT('c1', '下一场') - 0.3, WT('c1', '都盖住')))); lower(cv, on(t, HIT['gate_c1']), '人往哪边走？', '第三个问题：下一场大雪以后', size=P(112, 124), grad=GOLDG, col=GOLD); return
    cut(cv, t, [(m1, 'sn_pine', {}), (WT('c1', '新的用法') - 0.08, 'sn_car', {}), (m2, 'sn_path', dict(off=3))], t1); snowfall(cv, t, 0.6); low(cv, t, m1 + 0.4, '新的设备、新的用法', '这场雪，就是', te=m2, grad=GOLDG, col=GOLD); low(cv, t, m2 + 0.1, '原来的槽，不算数了', '它一来')


def ARC0(f): return (0, 360 * f)
def donut(cv, x, y, r, f, a, col, w=46):
    L = layer(); circle(L, (x, y), r, w); stroke_layer(cv, L, (0.16, 0.18, 0.23), a)
    if f > 0.003: L = layer(); arc(L, (x, y), r, *ARC0(f), w); stroke_layer(cv, L, col, a, glow=0.3)


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('c2', w) - 0.1 for w in ('它跟着', '装进了', '二零零三年', '在那面坡', '槽也是')]
    if t < m3: cut(cv, t, [(t0, 'ms_center', dict(z=(1.02, 1.1))), (m1, 'kb_old', {}), (m2, 'thinkpads', dict(z=(1.02, 1.12)))], m3); low(cv, t, t0 + 0.2, '微软的 IE 浏览器', te=m1); low(cv, t, m1 + 0.05, '跟着 Windows 系统', te=m2); low(cv, t, m2 + 0.05, '装进一台又一台电脑'); return
    if t < m4:
        bgshot(cv, t, 'kb_old', m3, m4, 0.12); a = on(t, m3, 0.25); d = HIT['p95'] - 0.1; f = 0.95 * ease(lin(t, d - 1.4, d + 0.35)); X, Y, R_ = P(CX, 620), P(760, 545), P(290, 235); title(cv, '2003 年前后，全世界的人上网', a, WHITE, P(350, 190), P(60, 62)); donut(cv, X, Y, R_, f, a, SKY, P(76, 66)); label(cv, '用的是 IE', *P((CX, Y + 90), (1240, 680)), P(52, 74), SKY, on(t, d), 'sans_black'); num(cv, *P((CX, Y - 26), (1240, 510)), '95', '%', on(t, d), P(170, 220), pre=P('', '大约')); label(cv, '大约', CX, Y - 140, 40, MUTE, on(t, d), 'sans_bold') if VERT else None; source(cv, '按当时的统计；桌面电脑时代', a); return
    zoomst(cv, t, 'p3', m4, t1, snow=0.2); low(cv, t, m4 + 0.1, '雪橇是它的', '在那面坡上', te=m5); low(cv, t, m5 + 0.08, '槽，也是它的', '在那面坡上')


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = [WT('c3', w) - 0.1 for w in ('这中间', '再后来', '很多人开始', '雪还没有', '接着，雪越', '上网这件事', '而大多数人', '用的不是')]
    if t < m1:
        bgshot(cv, t, 'kb_old', t0, m1, 0.12); a = on(t, t0, 0.25); x0, x1 = P(130, 260), P(950, 1660); y = P(760, 500); u = ease(lin(t, WT('c3', '第六版') + 0.2, WT('c3', '到二零零六') + 0.7)); title(cv, 'IE 浏览器的大版本', a, WHITE, P(420, 210), P(66, 70)); L = layer(); line(L, (x0, y), (x0 + (x1 - x0) * u, y), 10); stroke_layer(cv, L, SKY, a, glow=0.6)
        for x, yr, v, k in ((x0, '2001', '第六版', on(t, WT('c3', '二零零一') - 0.1)), (x1, '2006', '第七版', on(t, WT('c3', '到二零零六') + 0.45))): L = layer(); circle(L, (x, y), 24, fill=True); fill(cv, L, SKY, k); label(cv, yr, x, y - P(90, 96), P(72, 84), WHITE, k, 'sans_black'); label(cv, v, x, y + P(84, 90), P(50, 56), SKY, k, 'sans_black')
        z_ = pop(t, HIT['y5'] - 0.05); big(cv, '隔了五年多', CX, P(1060, 740), P(120, 124), z_[1], GOLD, GOLDG, scale=z_[0]); return
    cut(cv, t, [(m1, pick('moz_3', 'type_code'), dict(z=(1.22, 1.30))), (m2, 'pic_1', dict(z=(1.04, 1.12))), (m3, 'type_fast', dict(off=3)), (m4, 'sn_two', {}), (m5, 'sn_road', {}), (m6, 'type_desk', dict(off=1)), (WT('c3', '搬到了手机') - 0.1, 'ph_blue', {}), (m7, 'phone_boy', dict(off=5)), (m8, 'wp7_street', dict(z=(1.02, 1.1)))], t1); 
    if m4 <= t < m6: snowfall(cv, t, 0.25 + 0.75 * ease(lin(t, m5, m5 + 1)))
    low(cv, t, HIT['ff'] - 0.2, '火狐来了', '这中间', te=m2); low(cv, t, HIT['cr'] - 0.2, 'Chrome 也来了', '再后来', te=m3); low(cv, t, m3 + 0.05, '自己动手，另装一个', '很多人', te=m4); low(cv, t, m4 + 0.05, '人就已经开始走了', '雪还没有下大', te=m5); low(cv, t, m5 + 0.05, '雪越下越大', te=m6, size=P(100, 116)); low(cv, t, m6 + 0.05, '上网，从电脑', te=WT('c3', '搬到了手机') - 0.12); low(cv, t, WT('c3', '搬到了手机') - 0.05, '搬到了手机', te=m7, grad=GOLDG, col=GOLD, size=P(100, 116)); low(cv, t, m7 + 0.05, '大多数人的手机', te=m8); low(cv, t, m8 + 0.05, '不是微软的系统')


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c4', w) - 0.1 for w in ('二零二二年', '一个占到过', '原因不止', '老坡上的')]; me = WT('c4', '人却没有') - 0.1
    if t < m1:
        bgshot(cv, t, 'laptop', t0, m1, 0.11); a = on(t, t0, 0.25); X0, X1, Y0_, Y1_ = P(120, 330), P(960, 1590), P(500, 300), P(1130, 780); k = ease(lin(t, t0 + 0.6, HIT['cross'] + 0.9)); f = lambda x, y: (X0 + (X1 - X0) * x, Y1_ - (Y1_ - Y0_) * y); title(cv, '两条线，在 2012 年交叉', a, WHITE, P(350, 190), P(62, 66)); L = layer(); line(L, (X0, Y1_), (X1, Y1_), 4); stroke_layer(cv, L, LINE, a)
        A_ = bez(f(0, 0.95), f(0.5, 0.55), f(1.0, 0.20), 40); B_ = bez(f(0.417, 0.0), f(0.60, 0.20), f(1.0, 0.64), 40); path(cv, A_, SKY, a, k, 9, 0.9); path(cv, B_, GOLD, a, ease(lin(k, 0.40, 1.0)), 9, 0.9); d = HIT['cross']; z_ = pop(t, d); xg = np.linspace(f(0.5, 0)[0], X1, 400); ya, yb = [np.interp(xg, [p[0] for p in Z], [p[1] for p in Z]) for Z in (A_, B_)]; q = int(np.argmin(np.abs(ya - yb))); xc, yc = float(xg[q]), float(ya[q])
        label(cv, 'IE', X0 + P(180, 230), f(0.16, 0.95)[1], P(60, 62), SKY, a, 'sans_black'); label(cv, 'Chrome', X1 - P(90, 60), f(1.0, 0.64)[1] - P(60, 56), P(60, 62), GOLD, a * on(t, d + 0.3), 'sans_black'); L = layer(); circle(L, (xc, yc), 26 * z_[0], 6); stroke_layer(cv, L, WHITE, z_[1], glow=0.8)
        for x, z, kk in ((0.0, '2003', a), (0.417, '2008', a), ((xc - X0) / (X1 - X0), '2012 年', z_[1])): label(cv, z, X0 + (X1 - X0) * x, Y1_ + P(56, 46), P(46, 44), WHITE if '年' in z else MUTE, kk, 'sans_black')
        source(cv, '曲线为示意；交叉时间据 StatCounter', a); return
    if t < m3:
        shot(cv, t, 'tv_old', m1, m3, gain=1.0 - 0.75 * ease(lin(t, HIT['end'], HIT['end'] + 0.6)), off=0.0, z=(1.05, 1.16)); low(cv, t, m1 + 0.1, '正式停止支持 IE', '2022 年，微软', te=m2); low(cv, t, m2 + 0.1, '占到过 95% 的默认', te=HIT['end'] - 0.15); low(cv, t, HIT['end'] - 0.1, '走到了头', size=P(116, 132), col=PINK); return
    if t < m4: shot(cv, t, 'sn_mtn', m3, m4); low(cv, t, m3 + 0.1, '原因，不止一个'); return
    zoomst(cv, t, 'p3', m4, t1, z=(1.0, 1.07), snow=0.45); low(cv, t, m4 + 0.1, '雪橇，一直在它手里', '老坡上', te=me); low(cv, t, me + 0.08, '人，却没有留下来', '老坡上', grad=GOLDG, col=GOLD, size=P(92, 108))


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('c5', w) - 0.1 for w in ('早在二零', '它就买下', '苹果那边', '后来呢', '二零零九年')]; q = [WT('c5', w) - 0.1 for w in ('二零零九年', '二零二零年', '在手机上')]
    if t < m4: cut(cv, t, [(t0, 'gplex_hq', dict(z=(1.02, 1.09))), (m1, pick('and_g', 'g_and'), {}), (m2, pick('g1_ev', 'and_s', 'g_and'), dict(gain=0.78)), (m3, 'ap_2', {})], m4); low(cv, t, t0 + 0.2, '谷歌是怎么过的？', '同一场雪', te=m1); low(cv, t, m1 + 0.05, '智能手机还没流行', '2005 年', te=m2); low(cv, t, m2 + 0.05, '它就买下了安卓', grad=GOLDG, col=GOLD, te=m3); low(cv, t, m3 + 0.05, '照样付租金', '苹果那边'); return
    bgshot(cv, t, 'gplex_hq', m4, t1, 0.09); a = on(t, m4, 0.25); title(cv, '美国的搜索，谷歌占多少', a, WHITE, P(330, 184), P(64, 66)); bars(cv, [(80, '80%', '2009 年', mix(SKY, INK, 0.25), ease(lin(t, q[0], q[0] + 0.7))), (89.2, '89%', '2020 年', SKY, ease(lin(t, q[1], q[1] + 0.7))), (94.9, '95%', '2020 手机上' if VERT else '2020 年，手机上', GOLD, ease(lin(t, q[2], q[2] + 0.7)))], P(90, 380), P(990, 1540), P(1180, 800), P(600, 430), 100, a, size=P(80, 84), lsize=P(42, 44)); source(cv, '按搜索次数；见判决书第 23–24 段', a)


def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c6', w) - 0.1 for w in ('大雪还没有', '只有雪橇', '东西再好', '两样都有')]; m1 -= 0.05
    if t < m1: shot(cv, t, 'sn_treev' if VERT else 'sn_fly', t0, m1); snowfall(cv, t, 0.3); low(cv, t, t0 + 0.15, '它做对了两件事'); return
    if t < m2: slope(cv, t, 'c6', snow=0.3); low(cv, t, m1 + 0.1, '先把雪橇摆好', '大雪还没来，先到新坡上', te=WT('c6', '人坐上去') - 0.1, **sky()); low(cv, t, WT('c6', '东西也确实') - 0.1, '东西，也确实好用', '坐上去一试', **sky()); return
    if t < m4:
        deep(cv, t); snowfall(cv, t, 0.25, 0.4); k1, k2 = on(t, m2 + 0.05), on(t, m3 + 0.05); B = P([(70, 380, 1010, 740), (70, 830, 1010, 1190)], [(120, 270, 930, 780), (990, 270, 1800, 780)])
        for (x0, y0, x1, y1), s1, s2, r_, c, k, ts in zip(B, ('有雪橇', '没有雪橇'), ('东西不好用', '东西好用'), ('人会走', '人碰不到'), (SKY, TEAL), (k1, k2), (WT('c6', '人会走') - 0.1, WT('c6', '人又碰不到') - 0.1)):
            card(cv, x0, y0, x1, y1, mix(c, INK, 0.86), 0.94 * k, c, r=28, w=3, glow=0.4); xm = (x0 + x1) / 2; label(cv, s1 + '，' + s2, xm, y0 + P(120, 150), P(72, 72), WHITE, k, 'sans_black'); z_ = pop(t, ts); big(cv, r_, xm, y0 + P(252, 350), P(110, 124), z_[1], PINK, scale=z_[0])
        return
    slope(cv, t, 'c6b', snow=0.35); low(cv, t, m4 + 0.1, '两样都有', te=WT('c6', '新的印子') - 0.1, size=P(100, 116), **sky()); low(cv, t, WT('c6', '新的印子') - 0.05, '新印子，又从它那里开始', size=P(76, 70), grad=GOLDG, col=GOLD, **sky())


def s_c7(cv, t, t0, t1):
    deep(cv, t); snowfall(cv, t, 0.3, 0.4); a = on(t, t0, 0.3); two(cv, t, a, (('how_to_reg', P('又被人重新选了一次？', '在新设备上，又被人重新选了一次？'), HIT['again'] - 0.5), ('history', P('只剩老地方的那些人？', '还是只剩下老地方的那些人？'), WT('c7', '还是只剩') - 0.1)), hd='第三问：再下大雪，人往哪边走？', col=TEAL, size=P(66, 66))


# ───────────────── 05 一楼的咖啡店 ─────────────────
def qchip(cv, t, i, ts, te):
    """咖啡店一章：左上角亮出正在问第几问"""
    a = fade(t, ts, te, 0.3, 0.3)
    if a <= 0: return
    c = QCOL[i]; s = ('① 雪橇是谁摆的？', '② 挪开，人还来不来？', '③ 再下大雪呢？')[i][2:]; x, y = P(60, 110), P(250, 190); w = text_w(s, 'sans_black', 46) + 130; card(cv, x, y - 46, x + w, y + 46, mix(c, INK, 0.82), 0.95 * a, c, r=46, w=3, glow=0.4); L = layer(); circle(L, (x + 48, y), 30, fill=True); fill(cv, L, c, a); label(cv, str(i + 1), x + 48, y - 1, 38, INK, a, 'sans_black', shadow=0); label(cv, s, x + 96 - 16, y, 46, WHITE, a, 'sans_black', 'l')


def s_g1(cv, t, t0, t1):
    m = [WT('g1', w) - 0.1 for w in ('一栋写字楼', '一楼电梯口', '有一家咖啡店', '每天早上', '店员抬头', '老样子', '扫码', '拿走', '一年下来')]
    if t < m[8]:
        cut(cv, t, [(t0, 'nyc', {}), (m[0], 'office1', {}), (m[1], 'hall', dict(off=3)), (m[2], 'cafe', {}), (m[3], 'station', dict(off=5)), (m[4], pick('bar_3', 'counter_w'), dict(z=(1.02, 1.1))), (m[5], 'cf_latte', dict(off=3)), (m[6], 'card_pay', {}), (m[7], 'cf_art', dict(off=9))], m[8]); low(cv, t, t0 + 0.2, '一家天天路过的店', te=m[0])
        low(cv, t, m[0] + 0.05, '一栋写字楼', te=m[1]); low(cv, t, m[1] + 0.05, '一楼，电梯口', te=m[2]); low(cv, t, m[2] + 0.05, '有一家咖啡店', te=m[3], grad=GOLDG, col=GOLD); low(cv, t, m[3] + 0.05, '每天早上，走到门口', te=m[4]); low(cv, t, m[4] + 0.05, '一看是你，就问', te=HIT['usual'] - 0.12); low(cv, t, HIT['usual'] - 0.05, '“老样子？”', size=P(130, 150), grad=GOLDG, col=GOLD, te=m[6]); low(cv, t, m[6] + 0.05, '点点头，扫码，拿走'); return
    bgshot(cv, t, 'cf_table', m[8], t1, 0.13); a = on(t, m[8], 0.2); c_ = P(12, 24); n = 220; g = lin(t, m[8], t1 - 0.5) * n; dx, dy = P((76, 47), (68, 66)); x0 = CX - (c_ - 1) * dx / 2; y0 = P(330, 210)
    for i in range(n):
        r_, c = divmod(i, c_); k = clamp(g - i)
        if k > 0: icon(cv, 'local_cafe', x0 + c * dx, y0 + r_ * dy, P(46, 56), GOLD if i % 2 else GOLD_HI, k * a)
    label(cv, '一年，两百多杯', CX, P(1262, 868), P(84, 76), WHITE, on(t, HIT['cups'] - 0.3), 'sans_black')


def crowd100(cv, a, colf, y0=None, x0=None, s=None): hund(cv, a, colf, y0=y0 or P(400, 290), x0=x0, s=s)


def s_g2(cv, t, t0, t1):
    m1, m2 = WT('g2', '老板心里想') - 0.1, HIT['really'] - 0.1; bgshot(cv, t, 'cf_table', t0, t1, 0.09); a = on(t, t0, 0.3); g = lin(t, t0 + 0.2, m1 - 0.2) * 100; q = on(t, m1); title(cv, '假设：每天一百位熟客', a, WHITE, P(300, 184), P(64, 66)); crowd100(cv, a, lambda i: (mix(SKY, GOLD, q), clamp(g - i))); label(cv, '“大家都喜欢我的咖啡”', CX, P(1262, 850), P(68, 72), GOLD, fade(t, m1, m2, 0.3, 0.2), 'sans_black'); label(cv, '真的是这样吗？', CX, P(1262, 850), P(84, 84), PINK, on(t, m2 + 0.02), 'sans_black')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('g3', w) - 0.1 for w in ('店开在电梯口', '可电梯口', '租约到期', '熟客越多', '老板这才', '有一部分')]
    if t < m3: cut(cv, t, [(t0, 'cf_grind', {}), (m1, 'hall', dict(off=6)), (m2, 'tr_city', dict(off=4))], m3); qchip(cv, t, 0, HIT['gq_g3'], m3); low(cv, t, m1 + 0.05, '人人都要路过', '电梯口', te=m2); low(cv, t, m2 + 0.05, '电梯口，是房东的', grad=GOLDG, col=GOLD); return
    if t < m5:
        shot(cv, t, 'of_top', m3, m5, gain=0.40, cap=False, off=3); a = on(t, m3, 0.3); w, h = P(720, 640), P(760, 620); x0, y0 = CX - w / 2, P(330, 150); u = 1 - ease(lin(t, m3, m3 + 0.45)); y0 += 40 * u; box(cv, x0, y0, x0 + w, y0 + h, (0.95, 0.94, 0.90), a, 10); ink(cv, '租约到期通知', CX, y0 + P(100, 84), P(64, 58), a, TXT, 'c', 'sans_black'); L = layer(); line(L, (x0 + 60, y0 + P(168, 140)), (x0 + w - 60, y0 + P(168, 140)), 3); fill(cv, L, (0.55, 0.55, 0.52), a)
        ink(cv, '位置：一楼电梯口', x0 + 70, y0 + P(246, 208), P(44, 40), a); [box(cv, x0 + 70, y0 + P(306, 258) + i * P(44, 36), x0 + w - 70 - i * 90, y0 + P(322, 272) + i * P(44, 36), (0.78, 0.77, 0.73), a, 6) for i in range(3)]; z_ = pop(t, HIT['half'] - 0.1); ink(cv, '新租金', x0 + 70, y0 + P(560, 460), P(48, 44), a * on(t, WT('g3', '房东说') - 0.1)); big(cv, '涨一半', x0 + w - P(230, 210), y0 + P(566, 462), P(130, 116), z_[1], (0.80, 0.16, 0.12), scale=z_[0], glow=0); label(cv, P('熟客越多，位置越值钱', '熟客越多，这个位置就越值钱'), CX, P(1200, 846), P(72, 70), GOLD, on(t, m4 + 0.1), 'sans_black'); return
    deep(cv, t); a = on(t, m5, 0.3); X, Y = P(CX, 640), P(720, 530); s = P(1.0, 0.86); k = ease(lin(t, m6, m6 + 0.6)); title(cv, '每天挣的钱里', a, WHITE, P(370, 186), P(68, 70)); wt_, wb, hh = 210 * s, 150 * s, 440 * s; g0_ = _e.GMASK; _e.GMASK = None; L = layer(); yt, yb = Y - hh / 2, Y + hh / 2; fpoly(L, [(X - wt_, yt), (X + wt_, yt), (X + wb, yb), (X - wb, yb)]); fill(cv, L, (0.34, 0.22, 0.14), a); f = 0.42 * k; xw = lambda q: wt_ + (wb - wt_) * q
    L = layer(); fpoly(L, [(X - wt_, yt), (X + wt_, yt), (X + xw(f), yt + hh * f), (X - xw(f), yt + hh * f)]); fill(cv, L, SKY, 0.95 * a * (f > 0.003)); L = layer(); poly(L, [(X - wt_, yt), (X + wt_, yt), (X + wb, yb), (X - wb, yb)], 7, closed=True); rect(L, X - wt_ - 16, yt - 34, X + wt_ + 16, yt, fill=False, w=7, r=12); stroke_layer(cv, L, WHITE, a); _e.GMASK = g0_
    label(cv, '咖啡挣的', X if VERT else X, Y + hh * 0.24, P(58, 52), WHITE, a, 'sans_black'); label(cv, '位置挣的', X, yt + hh * 0.21, P(58, 52), INKD, on(t, HIT['slot'] - 0.2), 'sans_black', shadow=0); label(cv, '有一部分，是位置替他挣的', *P((CX, 1150), (1310, 530)), P(66, 62), GOLD, on(t, HIT['slot'] - 0.2), 'sans_black')


def gmap(cv, t, a, moved, u30, back=False, t30=None, lab=True):
    """写字楼、街道、街对面：一百个人从电梯口出来"""
    if VERT: bl = (60, 300, 1020, 720); st = (0, 770, W, 900); sh = (560, 950, 1020, 1190); old = (300, 640)
    else: bl = (90, 190, 1010, 800); st = (1070, 130, 1230, 860); sh = (1330, 360, 1830, 640); old = (0, 0)
    card(cv, *bl, (0.07, 0.085, 0.125), 0.95 * a, LINE, r=20, w=3); label(cv, '写字楼 · 一楼电梯口', bl[0] + 36, bl[1] + 52, P(42, 42), MUTE, a, 'sans_bold', 'l'); box(cv, *st, (0.115, 0.125, 0.15), a, 0); L = layer()
    if VERT: [line(L, (x, 835), (x + 60, 835), 5) for x in range(20, W, 130)]
    else: [line(L, (1150, y), (1150, y + 50), 5) for y in range(150, 850, 110)]
    fill(cv, L, (0.42, 0.44, 0.48), a); return bl, st, sh


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g4', w) - 0.1 for w in ('老板没有续租', '电梯口，换成', '新店开门', '走过来的')]; mb = WT('g4', '把店搬到') - 0.1
    if t < m1: shot(cv, t, 'cf_espv' if VERT else 'cf_tamp', t0, m1); qchip(cv, t, 1, HIT['gq_g4'], m1 + 1); return
    if t < mb: shot(cv, t, 'moving', m1, mb, off=1.0); low(cv, t, m1 + 0.1, '老板没有续租'); return
    bgshot(cv, t, 'walk_n', mb, t1, 0.06); a = on(t, mb, 0.3); bl, st, sh = gmap(cv, t, a, 0, 0); k = on(t, mb + 1.0, 0.4); k2 = on(t, m2); u = ease(lin(t, m4 - 0.3, HIT['n30'] + 0.5)); kc = on(t, m3, 0.5)
    card(cv, *sh, mix(GOLD, INK, 0.84), 0.95 * k, GOLD, r=20, w=4, glow=0.5); mu = ease(lin(t, mb + 0.45, mb + 1.35)); xs, ys = P((CX, 520), (550, 500)); xe, ye = sh[0] + 76, sh[1] + 66; xi, yi = xs + (xe - xs) * mu, ys + (ye - ys) * mu - P(0, 90) * math.sin(math.pi * mu); icon(cv, 'storefront', xi, yi, P(170, 180) + (78 - P(170, 180)) * mu, GOLD, a); label(cv, '他的店', xs, ys + P(130, 140), P(52, 54), GOLD, a * (1 - ease(lin(t, mb + 0.35, mb + 0.6))), 'sans_black')
    kp = lin(t, WT('g4', '要多走') - 0.1, WT('g4', '要多走') + 0.9); pa = P(bez((CX, 640), (CX, 860), (790, 940), 24), bez((900, 640), (1150, 700), (1320, 500), 24)); path(cv, pa, GOLD, on(t, WT('g4', '要多走') - 0.1) * (1 - ease(lin(t, m3 - 0.4, m3))), kp, 7, 0.9, dash=22)
    label(cv, '他的新店', sh[0] + 130 - 18, sh[1] + 66, P(52, 54), WHITE, k, 'sans_black', 'l')
    ox, oy = P((800, 352), (780, 242)); label(cv, '另一家咖啡店', bl[2] - 36, bl[1] + 52, P(42, 42), TEAL, k2, 'sans_black', 'r')
    label(cv, '街对面，多走三分钟', *P((300, 1020), (1580, 300)), P(44, 48), GOLD, on(t, WT('g4', '要多走') - 0.1), 'sans_black') if not VERT else [label(cv, z, 300, 1010 + i * 70, 50, GOLD, on(t, WT('g4', '要多走') - 0.1), 'sans_black') for i, z in enumerate(('街对面，', '多走三分钟'))]
    C_, dx, dy = P((20, 46, 58), (20, 44, 92)); xa, ya = P((CX - 9.5 * 46, 440), (550 - 9.5 * 44, 340)); go = [i for i in range(100) if (i * 37 + 11) % 100 < 30]; rk = {i: j for j, i in enumerate(go)}; s = P(46, 48)
    for i in range(100):
        r_, c = divmod(i, C_); x, y = xa + c * dx, ya + r_ * dy
        if i in rk:
            j = rk[i]; cx, rr = j % 10, j // 10; tx, ty = P((sh[0] + 38 + cx * 43, sh[1] + 136 + rr * 40), (sh[0] + 42 + cx * 46, sh[1] + 140 + rr * 52)); v = ease(clamp(u * 1.6 - j * 0.02)); x, y = x + (tx - x) * v, y + (ty - y) * v; icon(cv, 'person', x, y, s * (1 - P(0.14, 0.0) * v), mix(SKY, GOLD, v), a * kc)
        else: icon(cv, 'person', x, y, s, SKY, a * kc)
    z_ = pop(t, HIT['n30'] - 0.05); label(cv, '一百位里，走过来三十位', *P((CX, 1262), (1130, 846)), P(68, 0) or 62, WHITE, z_[1], 'sans_black') if VERT else label(cv, '走过来的，三十位', 1580, 730, 56, WHITE, z_[1], 'sans_black')


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g5', w) - 0.1 for w in ('他们买的', '走过来的这', '买的，才是', '在店搬走')]; bgshot(cv, t, 'cf_table', t0, t1, 0.08); a = on(t, t0, 0.3); k1, k2 = on(t, m1), on(t, m2); q = on(t, m4, 0.5)
    y0 = P(330, 290); j_ = lambda i: i >= 70; C_ = P(10, 20)
    sep = P(54, 0); dy, dx = P((76, 94), (112, 82)); x0 = CX - (C_ - 1) * dx / 2; s = P(72, 84)
    if VERT: rows = lambda i: (x0 + (i % 10) * dx, y0 + (i // 10) * dy + (sep if j_(i) else 0) * (1 - q)); y7, y3 = y0 + 6.5 * dy + 40, 0
    else: rows = lambda i: ((CX - 850 + (i % 14) * 76 + 0) if not j_(i) else CX + 330 + ((i - 70) % 6) * 88, 330 + (i // 14 if not j_(i) else (i - 70) // 6) * 92)
    for i in range(100):
        x, y = rows(i); c = mix(mix(SKY, SKY if not j_(i) else GOLD, on(t, t0 + 0.2) if not j_(i) else k2), SKY, q); icon(cv, 'person', x, y, s if VERT else 74, c, a * (1 if not j_(i) or 1 else 1))
    if VERT:
        b1 = a * (1 - q); y_ = 1155; e = xfade(t, m2, 0.4); label(cv, '那七十位，买的是顺路', CX, y_ + 95, 72, SKY, k1 * e[0] * (1 - q), 'sans_black'); label(cv, '这三十位，买的是他的咖啡', CX, y_ + 95, 70, GOLD, e[1] * (1 - on(t, m4 - 0.3, 0.3)), 'sans_black'); label(cv, '搬走之前，根本分不出来', CX, y_ + 95, 72, WHITE, on(t, m4 + 0.25), 'sans_black')
    else: f = 1 - on(t, m4 - 0.3, 0.3); label(cv, '七十位：买的是顺路', 604, 210, 60, SKY, k1 * f, 'sans_black'); label(cv, '三十位：买的是他的咖啡', 1490, 210, 54, GOLD, k2 * f, 'sans_black'); label(cv, '在店搬走之前，老板分不出来', CX, 846, 72, WHITE, on(t, m4 + 0.05), 'sans_black')


def s_g6(cv, t, t0, t1):
    m = [WT('g6', w) - 0.1 for w in ('楼上的公司', '大家又开始', '让人送上楼', '这时候', '电梯口也好', '都没有那么', '还会不会', '专门在手机')]
    if t < m[3]: cut(cv, t, [(t0, 'sn_treev' if VERT else 'sn_car', {}), (m[0], pick('vend', 'cf_drip'), {}), (m[1], 'shop_phone' if VERT else 'ph_cafe', {}), (m[2], 'parcel_load', {})], m[3]); snowfall(cv, t, 0.7 * (1 - lin(t, m[0] - 0.4, m[0]))); qchip(cv, t, 2, HIT['gq_g6'], m[3]); low(cv, t, m[0] + 0.05, '免费的咖啡机', '茶水间里，来了一台', te=m[1]); low(cv, t, m[1] + 0.05, '在手机上点单', te=m[2]); low(cv, t, m[2] + 0.05, '让人送上楼'); return
    if t < m[6]:
        bgshot(cv, t, 'sn_pine', m[3], m[6], 0.08); a = on(t, m[3], 0.25); k = ease(lin(t, m[5] - 0.6, HIT['far'] + 0.3)); B = P([(60, 470, 525, 900), (555, 470, 1020, 900)], [(330, 300, 910, 700), (1010, 300, 1590, 700)]); title(cv, '买咖啡，不用下楼了', a, WHITE, P(370, 200), P(74, 74))
        for (x0, y0, x1, y1), s, c, ts in zip(B, ('电梯口', '街对面'), (TEAL, GOLD), (m[4], WT('g6', '街对面也好') - 0.1)): q = on(t, ts); cc = mix(c, (0.42, 0.45, 0.50), k); card(cv, x0, y0, x1, y1, mix(cc, INK, 0.85), 0.94 * a, cc, r=26, w=4, glow=0.4 * (1 - k)); icon(cv, 'storefront', (x0 + x1) / 2, y0 + P(170, 160), P(190, 180), cc, a); label(cv, s, (x0 + x1) / 2, y1 - P(80, 76), P(64, 66), mix(WHITE, MUTE, k), a, 'sans_black')
        big(cv, '都没那么要紧了', CX, P(1110, 810), P(96, 92), on(t, m[5]), GOLD, GOLDG); snowfall(cv, t, 0.3 + 0.7 * k); return
    bgshot(cv, t, 'ph_cafe', m[6], t1, 0.15); r = phone(cv, PHX, PHY, PHH); x0, y0, x1, y1, s = r; w = x1 - x0; box(cv, x0 + 28 * s, y0 + 76 * s, x1 - 28 * s, y0 + 146 * s, (0.88, 0.89, 0.91), 1, 20 * s); d = HIT['find']; n = int(clamp((t - d + 1.0) / 0.8) * 5); ink(cv, '他家的咖啡'[:n] if n else '搜店名、商品', x0 + 56 * s, y0 + 111 * s, 32 * s, 1, TXT if n else (0.55, 0.58, 0.63)); q = on(t, d + 0.05)
    for i, (nm, c) in enumerate((('连锁咖啡，满减', (0.75, 0.55, 0.42)), ('附近的奶茶', (0.86, 0.66, 0.74)), ('便利店咖啡', (0.60, 0.74, 0.62)), ('他的咖啡店', GOLD), ('免费咖啡机，茶水间', (0.62, 0.70, 0.84)))):
        y = y0 + (180 + i * 152) * s; hl = q if i == 3 else 0; box(cv, x0 + 24 * s, y, x1 - 24 * s, y + 134 * s, mix((1, 1, 1), (1.0, 0.93, 0.74), hl), 1, 16 * s); box(cv, x0 + 40 * s, y + 18 * s, x0 + 138 * s, y + 116 * s, c, 1, 14 * s); icon(cv, 'local_cafe', x0 + 89 * s, y + 67 * s, 60 * s, WHITE); ink(cv, nm, x0 + 158 * s, y + 46 * s, 30 * s); box(cv, x0 + 158 * s, y + 82 * s, x0 + 158 * s + w * 0.36, y + 96 * s, GRY, 1, 6 * s)
    side(cv, t, [('还会不会有人', m[6] + 0.1, m[7], WHITE), (P('专门找他这一家？', '专门找他这一家？'), m[7] + 0.1, t1 + 1, GOLD)], size=P(80, 92))


def s_g7(cv, t, t0, t1):
    m = [WT('g7', w) - 0.1 for w in ('可老板更该', '是让那三十', '豆子烘得', '谁不加糖', '他都记在', '位置，能把', '可要把人', '就要给他')]
    if t < m[1]: cut(cv, t, [(t0, 'office1', dict(off=8)), (m[0], pick('bar_2', 'cf_tamp'), dict(z=(1.02, 1.1)))], m[1]); low(cv, t, t0 + 0.2, '好位置，当然要争取', te=m[0]); low(cv, t, m[0] + 0.05, '老板更该花力气的'); return
    if t < m[2]:
        bgshot(cv, t, 'cf_table', m[1], m[2], 0.09); a = on(t, m[1], 0.2); n = 30 + 10 * ease(lin(t, HIT['n40'] - 0.3, HIT['n40'] + 0.15)) + 10 * ease(lin(t, HIT['n50'] - 0.15, HIT['n50'] + 0.3)); crowd100(cv, a, lambda i: (mix(GDIM, GOLD, clamp(n - i)), 1), y0=P(440, 300)); title(cv, '专门走过来的人', a, WHITE, P(330, 190), P(66, 68)); num(cv, CX, P(1270, 846) - 8, '%d' % round(n), '人', a, P(120, 104)); return
    cut(cv, t, [(m[2], 'beans', {}), (WT('g7', '比别家好') - 0.1, 'cup_pour', {}), (m[3], 'cf_milk', {}), (WT('g7', '谁要浓') - 0.08, 'cup_b', {}), (m[4], 'cf_art', dict(off=2)), (m[5], 'hall', dict(off=1)), (m[6], 'cafe_w', dict(off=3))], t1)
    low(cv, t, m[2] + 0.05, '豆子，烘得比别家好', te=m[3]); low(cv, t, m[3] + 0.05, '谁不加糖，谁要浓', te=m[4]); low(cv, t, m[4] + 0.05, '他都记在心里', te=m[5]); low(cv, t, m[5] + 0.05, '能把人带来', '位置', te=m[6]); low(cv, t, m[6] + 0.05, '把人留下', '可要', te=m[7]); lower(cv, on(t, m[7] + 0.05), '多走三分钟的理由', '要给他一个', size=P(100, 124), grad=GOLDG, col=GOLD)


def s_g8(cv, t, t0, t1):
    m1, m2, m3 = [WT('g8', w) - 0.1 for w in ('打开手机', '一个一个', '要是不会')]; d = HIT['ask'] - 0.15
    if t < m1: shot(cv, t, 'ph_silh', t0, m1, off=4); low(cv, t, t0 + 0.2, '你自己也能用', '这个办法'); return
    if t < m3:
        bgshot(cv, t, 'ph_silh', m1, m3, 0.14); r = phone(cv, PHX, PHY, PHH); x0, y0, x1, y1, s = r; ink(cv, '自动续费', x0 + 34 * s, y0 + 112 * s, 52 * s, f='sans_black'); IT = (('movie', '视频会员', (0.92, 0.40, 0.36), 1), ('music_note', '音乐会员', (0.36, 0.72, 0.52), 1), ('cloud', '云盘会员', (0.40, 0.62, 0.95), 0), ('fitness_center', '健身软件', (0.95, 0.62, 0.30), 0), ('menu_book', '读书会员', (0.62, 0.52, 0.90), 1), ('local_shipping', '外卖会员', (0.95, 0.76, 0.30), 0))
        for i, (ic, nm, c, ok) in enumerate(IT):
            y = y0 + (225 + i * 122) * s; ts = m2 + 0.35 + i * (m3 - m2 - 1.0) / 6; k = on(t, ts, 0.25); box(cv, x0 + 22 * s, y - 52 * s, x1 - 22 * s, y + 52 * s, mix((1, 1, 1), (0.90, 0.97, 0.92) if ok else (0.93, 0.93, 0.945), k), 1, 16 * s); box(cv, x0 + 42 * s, y - 34 * s, x0 + 110 * s, y + 34 * s, mix(c, (0.72, 0.74, 0.78), 0 if ok else k), 1, 16 * s); icon(cv, ic, x0 + 76 * s, y, 46 * s, WHITE); ink(cv, nm, x0 + 132 * s, y, 34 * s, 1, mix(TXT, (0.55, 0.57, 0.62), 0 if ok else k)); icon(cv, 'check_circle' if ok else 'cancel', x1 - 66 * s, y, 52 * s, (0.20, 0.66, 0.40) if ok else (0.80, 0.36, 0.34), k)
        if VERT: side(cv, t, [('翻一翻自动续费', m1 + 0.2, d - 0.05, WHITE)], size=80); q = on(t, d); label(cv, '要是今天没有它，', CX, 1250, 60, WHITE, q, 'sans_black'); label(cv, '我还会去买吗？', CX, 1330, 72, GOLD, q, 'sans_black')
        else: side(cv, t, [('翻一翻自动续费', m1 + 0.2, d - 0.05, WHITE)]); q = on(t, d); label(cv, '要是今天没有它，', 640, 440, 84, WHITE, q, 'sans_black'); big(cv, '我还会去买吗？', 640, 570, 104, q, GOLD, GOLDG)
        return
    bgshot(cv, t, 'cf_table', m3, t1, 0.09); a = on(t, m3, 0.25); j = P(34, 47); u = on(t, WT('g8', '你就是那') - 0.05); crowd100(cv, a, lambda i: (mix(SKY if i < 70 else mix(GOLD, INK, 0.5), PINK if i == j else SKY if i < 70 else mix(GOLD, INK, 0.5), u), 1), y0=P(420, 290)); title(cv, '要是不会', a, WHITE, P(310, 184), P(72, 72)); label(cv, '你就是那七十个人里的一个', CX, P(1262, 850), P(68, 72), PINK, u, 'sans_black')
