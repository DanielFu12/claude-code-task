# 第 15 期分镜 · 02 碰到哪一块 + 03 丢不丢得起
def qtower(cv, t, t0, i, lid, word, nm, s1, s2, vy=694, vs=1240):
    """三问的开场：题号 + 大字问题 + 塔"""
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, nm, t0, 1.0, x=P(CX - 50, 1290), y=P(vy, 536), s=P(vs, 1000)); k = reveal(t, lid, word); c = QCOL[i]
    if VERT: chip(cv, '第%s问' % '一二三'[i], CX, 1116, a, c, 44); big(cv, s1 + s2, CX, 1232, P(100, 100) if len(s1 + s2) < 9 else 92, k, WHITE)
    else: chip(cv, '第%s问' % '一二三'[i], 120, 330, a, c, 48, anchor='l'); big(cv, s1, 120 - 42, 480, 120, k, WHITE, anchor='l'); big(cv, s2, 120 - 42, 640, 120, k, WHITE, anchor='l')


def s_a1(cv, t, t0, t1): qtower(cv, t, t0, 0, 'a1', '会碰到', 'a1', '会碰到它', '哪一块？')


def s_a2(cv, t, t0, t1):
    m1, m2, m3 = WT('a2', '原来的照片') - 0.1, WT('a2', '五个月后') - 0.1, WT('a2', '它几乎') - 0.1
    if t < m3:
        deep(cv, t); a = on(t, t0, 0.3); h = P(960, 760); x, y = P(CX, 620), P(640, 505); kr = lin(t, WT('a2', '多加了') - 0.1, WT('a2', '小圆圈') + 0.3); x0, y0, x1, y1, yr, rr = feed(cv, t, x, y, h, a, kr)
        kh = fade(t, WT('a2', '多加了') + 0.3, m1 + 0.6, 0.3, 0.3); g = _e.GMASK; _e.GMASK = None; L = layer(); rect(L, x0 - 8, yr - rr - 14, x1 + 8, yr + rr + 14, fill=False, w=6, r=20); stroke_layer(cv, L, GOLD, a * kh, glow=0.8); _e.GMASK = g
        IT = [('add', '最上面，多一排小圆圈', GOLD, WT('a2', '多加了')), ('check', '照片照发，广告照卖', GRN, m1), ('check', '5 个月后，快拍里也有了广告', GRN, m2)]
        if VERT: q = seq(t, [m1 + 0.05, m2 + 0.05], 0.3); [label(cv, s, CX, 1256, 54 if i < 2 else 50, c if i else GOLD, a * q[i] * (on(t, ts) if i == 0 else 1), 'sans_black') for i, (ic, s, c, ts) in enumerate(IT)]
        else: label(cv, 'Instagram 首页', 900 - 16, 260, 46, MUTE, a, 'sans_black', 'l'); [(icon(cv, ic, 930, 400 + i * 140, 64, c, on(t, ts)), label(cv, s, 990, 400 + i * 140, 56, WHITE, on(t, ts), 'sans_black', 'l')) for i, (ic, s, c, ts) in enumerate(IT)]
        label(cv, '自绘示意', P(1040, 900 - 8), P(1370, 830), 24, MUTE, a, 'sans_med', P('r', 'l')); return
    tbg(cv, t); a = on(t, m3, 0.25); tower(cv, t, 'a2', t0, 1.0, x=P(CX, 1330), y=P(730, 604)); k = reveal(t, 'a2', '只是在塔顶')
    if VERT: label(cv, '几乎不用抽积木', CX, 1180, 60, WHITE, a, 'sans_black'); label(cv, '只在塔顶，加一块', CX, 1294, 68, GOLD, k, 'sans_black')
    else: label(cv, '几乎不用抽积木', 110 - 24, 420, 68, WHITE, a, 'sans_black', 'l'); label(cv, '只在塔顶，', 110 - 32, 560, 92, GOLD, k, 'sans_black', 'l'); label(cv, '加一块', 110 - 32, 680, 92, GOLD, k, 'sans_black', 'l')


def donut(cv, x, y, r, f, a, col=GOLD, w=None, base=(0.22, 0.26, 0.34)):
    if a <= 0.003: return
    w = w or r * 0.34; L = layer(); arc(L, (x, y), r, 0, 360, w); stroke_layer(cv, L, base, a)
    if f > 0.002: L = layer(); arc(L, (x, y), r, 0, 360 * f, w); stroke_layer(cv, L, col, a, glow=0.5)


def s_a3(cv, t, t0, t1):
    m1, m2 = WT('a3', '网飞的第一个') - 0.1, WT('a3', '可在') - 0.1
    if t < m2: cut(cv, t, [(t0, 'blk_75', dict(z=(1.02, 1.08))), (m1, 'nf_ad', dict(z=(1.06, 1.14)))], m2); low(cv, t, t0 + 0.2, '百视达，不一样', te=m1); low(cv, t, m1 + 0.2, '没有滞纳金', '网飞的第一个卖点'); return
    bgshot(cv, t, 'blk_card', m2, t1, 0.16); a = on(t, m2, 0.25); k = ease(lin(t, WT('a3', '滞纳金占了') - 0.1, WT('a3', '百分之十六') + 0.3)); x, y = P(CX, 620), P(680, 460); R = P(270, 250); donut(cv, x, y, R, 0.16 * k, a); num(cv, x, y, '%d' % round(16 * k), '%', a, P(150, 140))
    if VERT: label(cv, '2000 年，百视达的收入里', CX, 300, 52, WHITE, a, 'sans_black'); label(cv, '滞纳金，占 16%', CX, 1130, 76, GOLD, on(t, WT('a3', '百分之十六')), 'sans_black')
    else: label(cv, '2000 年，百视达的收入里', 1000, 360, 52, WHITE, a, 'sans_black', 'l'); label(cv, '滞纳金，占 16%', 990, 490, 88, GOLD, on(t, WT('a3', '百分之十六')), 'sans_black', 'l')
    source(cv, '来源：合众国际社 2003 年引《华盛顿邮报》', on(t, WT('a3', '这是')))


def s_a4(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'a4', t0, 1.0, x=P(CX, 1370), y=P(716, 604)); k = on(t, WT('a4', '就要少') - 0.1); u = 1.0
    if VERT: label(cv, '取消滞纳金，2005 年营业利润', CX, 1130, 50, WHITE, on(t, WT('a4', '光是') - 0.1), 'sans_black'); num(cv, CX, 1244, '2.5 亿～3 亿', '美元', k, 118, 56, REDG, RED, pre='少'); label(cv, '百视达自己的估算', CX, 1350, 38, MUTE, a, 'sans_bold')
    else: label(cv, '取消滞纳金，', 110 - 20, 330, 58, WHITE, on(t, WT('a4', '光是') - 0.1), 'sans_black', 'l'); label(cv, '2005 年营业利润，要少', 110 - 20, 420, 58, WHITE, on(t, WT('a4', '二零零五年') - 0.1), 'sans_black', 'l'); num(cv, 110, 580, '2.5 亿～3 亿', '美元', k, 118, 54, REDG, RED, 'l'); label(cv, '百视达自己的估算', 110 - 13, 720, 38, MUTE, a, 'sans_bold', 'l')


def s_a5(cv, t, t0, t1):
    m1, m2, m3 = WT('a5', '可百视达在') - 0.1, WT('a5', '开着门') - 0.1, WT('a5', '客人改成') - 0.1
    if t < m1: shot(cv, t, 'parcel_ring', t0, m1); low(cv, t, t0 + 0.3, '不用出门', '网飞的第二个卖点'); return
    if t < m2:
        deep(cv, t); a = on(t, m1, 0.2); k = lin(t, WT('a5', '算上') - 0.2, WT('a5', '五千八百') + 0.5); n = 580; cols = P(20, 40); rows = n // cols + (n % cols > 0); dx, dy = P(47, 38), P(30, 38); xa = CX - (cols - 1) * dx / 2; ya = P(490, 300); N_ = int(n * ease(k)); L = layer(); L2 = layer()
        for i in range(n): r_, c = divmod(i, cols); rect(L if i < N_ else L2, xa + c * dx - 9, ya + r_ * dy - 8, xa + c * dx + 9, ya + r_ * dy + 8, r=3)
        fill(cv, L2, LINE, 0.35 * a); fill(cv, L, BBB, a); num(cv, CX, P(340, 200), '{:,}'.format(int(5803 * ease(k) // 1 if k < 1 else 5803)), '家店', a, P(150, 140), pre='美国'); label(cv, '一格 = 10 家（2004 年底，含加盟店）', CX, P(1400, 900) if False else P(1384, 896), 30, MUTE, a, 'sans_bold'); return
    if t < m3: shot(cv, t, 'blk_int', m2, m3, z=(1.03, 1.10)); low(cv, t, m2 + 0.05, '房租 ＋ 工资', '开着门，就要付'); return
    bgshot(cv, t, 'blk_int', m3, t1, 0.18); a = on(t, m3, 0.25); k = ease(lin(t, WT('a5', '店里就少') - 0.1, WT('a5', '店里就少') + 0.7)); k2 = on(t, WT('a5', '房租却') - 0.1); xs = P((300, 780), (680, 1240)); yb = P(1090, 740); hm = P(560, 420); w = P(270, 300)
    for x, nm, c, h0, h1, kk in ((xs[0], '租碟收入', BBB, 1.0, 0.70, k), (xs[1], '房租', (0.86, 0.42, 0.36), 0.72, 0.72, k2)):
        h = hm * (h0 + (h1 - h0) * kk); L = layer(); rect(L, x - w / 2, yb - h, x + w / 2, yb, r=12); fill(cv, L, c, a); label(cv, nm, x, yb + 56, P(52, 50), WHITE, a, 'sans_black')
        if h1 < h0: g = _e.GMASK; _e.GMASK = None; L = layer(); rect(L, x - w / 2, yb - hm, x + w / 2, yb, fill=False, w=4, r=12); stroke_layer(cv, L, BBB, 0.7 * a * kk); _e.GMASK = g
    label(cv, '少了', xs[0], yb - hm * 1.08 - 26, P(60, 58), WHITE, k, 'sans_black'); label(cv, '一分不少', xs[1], yb - hm * 0.72 - 56, P(60, 58), WHITE, k2, 'sans_black'); title(cv, '客人改在网上租', a, GOLD, P(300, 150)); label(cv, '示意图，非实际比例', CX, P(1240, 880), 28, MUTE, a, 'sans_bold')


def s_a6(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'a6', t0, 1.0, top=P(346, 200)); m = WT('a6', '所以第一问') - 0.1; q = xfade(t, m + 0.1, 0.36); xl, xr = P((280, 810), (690, 1235)); u, v = reveal(t, 'a6', '塔顶加一块'), reveal(t, 'a6', '塔底抽一块')
    label(cv, '网飞的两个卖点，都碰到塔底', CX, P(292, 150), P(56, 58), WHITE, a * q[0], 'sans_black'); label(cv, '塔顶加，还是塔底抽？', CX, P(292, 150), P(72, 68), GOLD, a * q[1], 'sans_black')
    if VERT: label(cv, '塔顶加一块', xl, 1262, 56, SKY, u, 'sans_black'); label(cv, '塔底抽一块', xr, 1262, 56, GOLD, v, 'sans_black')
    else: label(cv, '塔顶', 260, 470, 72, SKY, u, 'sans_black'); label(cv, '加一块', 260, 570, 72, SKY, u, 'sans_black'); label(cv, '塔底', 1660, 470, 72, GOLD, v, 'sans_black'); label(cv, '抽一块', 1660, 570, 72, GOLD, v, 'sans_black')


# ───────────────── 03 第二问：丢不丢得起 ─────────────────
def s_b1(cv, t, t0, t1): qtower(cv, t, t0, 1, 'b1', '这一块', 'b1', '这一块，', '丢不丢得起？')


def scanwin(cv, t, a, x, y, w, h, k):
    """自绘示意的杀毒界面（不仿真实软件）"""
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2; card(cv, x0, y0, x1, y1, (0.09, 0.12, 0.17), a, (0.32, 0.42, 0.56), r=16, w=3, glow=0.2); L = layer(); rect(L, x0 + 3, y0 + 3, x1 - 3, y0 + 62, r=14); fill(cv, L, (0.14, 0.19, 0.27), a); label(cv, '杀毒软件 · 自绘示意', x0 + 24 - 9, y0 + 33, 26, MUTE, a, 'sans_bold', 'l', shadow=0); L = layer(); [circle(L, (x1 - 34 - i * 34, y0 + 33), 9, fill=True) for i in range(3)]; fill(cv, L, (0.42, 0.50, 0.62), a)
    icon(cv, 'security', x, y0 + h * 0.36, h * 0.30, GRN, a, 0.4); yb = y0 + h * 0.60; L = layer(); rect(L, x0 + 60, yb - 12, x1 - 60, yb + 12, r=12); fill(cv, L, (0.18, 0.23, 0.31), a); L = layer(); rect(L, x0 + 60, yb - 12, x0 + 60 + (w - 120) * max(0.03, k), yb + 12, r=12); fill(cv, L, GRN, a)


def s_b2(cv, t, t0, t1):
    m1, m2, m3 = WT('b2', '二零零八年') - 0.1, WT('b2', '要推出') - 0.1, WT('b2', '那时候') - 0.1
    if t < m2: cut(cv, t, [(t0, 'q_hqb', dict(z=(1.02, 1.10))), (m1, pick('zhy_24', 'q_hqa'), dict(z=(1.02, 1.08)))], m2); low(cv, t, t0 + 0.3, '一个国内的例子', te=m1); low(cv, t, m1 + 0.1, '奇虎 360', '2008 年 7 月'); return
    bgshot(cv, t, 'kb_old', m2, t1, 0.22); a = on(t, m2, 0.25); q = xfade(t, m3 + 0.1, 0.36); x, y = CX, P(660, 420); w, h = P(900, 960), P(640, 560); scanwin(cv, t, a, x, y, w, h, lin(t, m2, m3)); yt = y + h * 0.30; big(cv, '永久免费', x, yt, P(120, 104), a * q[0], GRN); k = reveal(t, 'b2', '要花钱买'); label(cv, '正版软件，一般要花钱买', x, yt, P(66, 62), GOLD, a * q[1] * (0.0 + 1.0 * on(t, m3)), 'sans_black'); label(cv, '360 的新做法' if q[0] > 0.5 else '当时的行情', CX, P(1100, 780), P(50, 48), WHITE, a * max(q), 'sans_black')


def s_b3(cv, t, t0, t1):
    m1, m3 = WT('b3', '瑞星只送') - 0.1, WT('b3', '江民当时') - 0.1
    if t < m1: shot(cv, t, 'ks_hq', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '老牌厂商，不愿意跟'); return
    if t < m3:
        bgshot(cv, t, 'ks_hq', m1, m3, 0.16); a = on(t, m1, 0.2); IT = [('瑞星', '只送一年免费', m1), ('金山', '不会免费', WT('b3', '金山') - 0.1), ('江民', '不会免费', WT('b3', '江民') - 0.1)]
        for i, (n, s, ts) in enumerate(IT): k = on(t, ts); y = P(450, 260) + i * P(230, 200); x0, x1 = P(80, 440), P(1000, 1480); card(cv, x0, y - P(92, 80), x1, y + P(92, 80), (0.10, 0.12, 0.16), 0.95 * k, LINE, r=22, w=3, glow=0.2); label(cv, n, x0 + P(150, 160), y, P(76, 78), GOLD, k, 'sans_black'); label(cv, s, x0 + P(300, 330), y, P(66, 70), WHITE, k, 'sans_black', 'l')
        source(cv, '来源：经济观察网，2008 年 7 月 29 日', a); return
    bgshot(cv, t, 'coins', m3, t1, 0.22); quote(cv, P(70, 380), P(540, 320), P(1010, 1540), ['“天下没有免费的午餐。”'], [], '王江民，时任江民科技董事长，2008 年 7 月', on(t, m3), t, m3 + 0.2, size=P(72, 88), hl=(0,))


def s_b4(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'b4', t0, 1.0, x=P(CX, 1270), y=P(740, 604), s=P(1080, 1040)); k = reveal(t, 'b4', '免费，'); k0 = reveal(t, 'b4', '要是主要')
    if VERT: label(cv, '主要靠卖杀毒软件过日子', CX, 1176, 58, WHITE, k0, 'sans_black'); label(cv, '免费 ＝ 自己抽掉塔底', CX, 1292, 72, GOLD, k, 'sans_black')
    else: label(cv, '主要靠卖', 110 - 24, 340, 68, WHITE, k0, 'sans_black', 'l'); label(cv, '杀毒软件过日子', 110 - 24, 430, 68, WHITE, k0, 'sans_black', 'l'); label(cv, '免费，就等于', 110 - 26, 590, 72, GOLD, k, 'sans_black', 'l'); label(cv, '自己抽掉塔底', 110 - 26, 690, 72, GOLD, k, 'sans_black', 'l')


def s_b5(cv, t, t0, t1):
    m1, m2 = WT('b5', '当时它') - 0.1, WT('b5', '招股书') - 0.1
    if t < m2: cut(cv, t, [(t0, 'q_hqa', dict(z=(1.02, 1.08))), (m1, 'floppy', {})], m2); low(cv, t, t0 + 0.2, '360 自己，就没损失？', size=P(74, 92), te=m1); low(cv, t, m1 + 0.1, '替别人卖收费杀毒软件', '360 当时的一门生意', size=P(70, 88)); return
    deep(cv, t); a = on(t, m2, 0.25); k = ease(lin(t, WT('b5', '这一项') - 0.1, WT('b5', '一半') + 0.3)); x, y = P(CX, 620), P(660, 450); R = P(270, 250); donut(cv, x, y, R, 0.504 * k, a); label(cv, '一半', x, y, P(120, 116), GOLD, on(t, WT('b5', '一半') - 0.1), 'sans_black')
    if VERT: label(cv, '2009 年，360 的收入里', CX, 282, 54, WHITE, a, 'sans_black'); label(cv, '代卖别人的杀毒软件', CX, 1100, 62, GOLD, k, 'sans_black'); label(cv, '1,629 万 ÷ 3,230 万美元 ≈ 50%', CX, 1200, 44, WHITE, k, 'sans_bold')
    else: label(cv, '2009 年，360 的收入里', 1000, 300, 54, WHITE, a, 'sans_black', 'l'); label(cv, '代卖别人的杀毒软件', 994, 420, 68, GOLD, k, 'sans_black', 'l'); label(cv, '1,629 万 ÷ 3,230 万美元 ≈ 50%', 1002, 540, 46, WHITE, k, 'sans_bold', 'l')
    source(cv, '来源：奇虎 360 招股书，2011 年 3 月', a)


def s_b6(cv, t, t0, t1):
    m1, m2 = WT('b6', '二零零九年底') - 0.1, WT('b6', '一年之间') - 0.1
    if t < m2: cut(cv, t, [(t0, 'jenga', dict(off=1.8, z=(1.06, 1.12))), (m1, pick('zhy_25', 'zhy_24', 'q_hqb'), dict(z=(1.02, 1.08)))], m2); low(cv, t, t0 + 0.1, '可它，还是抽了', te=m1); low(cv, t, m1 + 0.2, '免费杀毒正式推开', '2009 年底', size=P(78, 96)); return
    deep(cv, t); a = on(t, m2, 0.25); k = ease(lin(t, m2 + 0.1, m2 + 0.8)); k2 = ease(lin(t, WT('b6', '掉到了') - 0.1, WT('b6', '四百万') + 0.2)); title(cv, '代卖软件的收入', a, WHITE, P(290, 170), P(64, 64)); bars(cv, [(1629, '1,629 万', '2009 年', GOLD, k), (388, '388 万', '2010 年', RED, k2)], P(130, 480), P(950, 1440), P(1120, 770), P(600, 420), 1629, a, P(92, 92), P(52, 50), 0.56); source(cv, '单位：美元。来源：奇虎 360 招股书', a)


def s_b7(cv, t, t0, t1):
    m1, m2, m3 = WT('b7', '二零一一年') - 0.1, WT('b7', '人多了') - 0.1, WT('b7', '二零一零年') - 0.1
    if t < m2: cut(cv, t, [(t0, 'nj_street', {}), (m1, 'bj_walk', {})], m2); low(cv, t, t0 + 0.1, '换回来的，是人', te=m1); k = on(t, WT('b7', '一个月') - 0.1); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(860, 1000), y + 100, 0.55 * k); label(cv, '2011 年 1 月，360 杀毒月活跃用户', P(56, 96) - 13, y - P(120, 132), P(38, 40), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '2.48', '亿', k, P(190, 210), anchor='l'); return
    if t < m3:
        bgshot(cv, t, 'ph_desk', m2, m3, 0.26); a = on(t, m2, 0.2)
        for i, (ic, s, w_) in enumerate((('ads_click', '广告', '广告'), ('sports_esports', '网页游戏', '网页游戏'))): k = reveal(t, 'b7', w_); x, y = P((CX, 520 + i * 400), (620 + i * 680, 460)); card(cv, x - P(330, 270), y - P(160, 200), x + P(330, 270), y + P(160, 200), mix(BBB, INK, 0.84), 0.95 * k, BBB, r=26, w=3, glow=0.4); icon(cv, ic, x, y - P(50, 60), P(130, 150), WHITE, k); label(cv, s, x, y + P(84, 100), P(68, 72), WHITE, k, 'sans_black')
        return
    deep(cv, t); a = on(t, m3, 0.25); k = ease(lin(t, m3, m3 + 0.5)); k2 = ease(lin(t, WT('b7', '反而比') - 0.1, WT('b7', '反而比') + 0.8)); title(cv, '360 的总收入', a, WHITE, P(290, 170), P(64, 64)); bars(cv, [(3230, '3,230 万', '2009 年', (0.48, 0.55, 0.66), k), (5767, '5,767 万', '2010 年', GRN, k2)], P(130, 480), P(950, 1440), P(1120, 770), P(600, 420), 5767, a, P(88, 88), P(52, 50), 0.56)
    kk = reveal(t, 'b7', '将近八成'); chip(cv, '多了将近八成', P(335, 720), P(600, 330), kk, GRN, P(50, 50), bgc=(0.05, 0.12, 0.09)); source(cv, '单位：美元。来源：奇虎 360 招股书', a)


def s_b8(cv, t, t0, t1):
    m1, m2 = WT('b8', '金山是') - 0.1, WT('b8', '这时候') - 0.1
    if t < m1: shot(cv, t, 'ks_hq2', t0, m1); low(cv, t, t0 + 0.1, '老牌厂商呢？'); return
    bgshot(cv, t, 'cal2', m1, t1, 0.12); a = on(t, m1, 0.2); IT = [('2008.7', '360 喊出“永久免费”', GRN, m2 + 0.8, 0.0), ('2010.11', '金山宣布免费', GOLD, m1, 28 / 32), ('2011.3', '瑞星个人版全面免费', GOLD, WT('b8', '瑞星') - 0.1, 1.0)]; kk = ease(lin(t, WT('b8', '已经过去') - 0.2, WT('b8', '两年零八个月') + 0.3))
    if VERT:
        x = 250; ya, yb = 400, 1080; ys = [ya, 900, yb]; path(cv, [(x, ya), (x, yb)], LINE, a, 1, 8, 0); path(cv, [(x, ya), (x, yb)], GOLD, a, kk, 10)
        for (d, s, c, ts, u), y in zip(IT, ys): k = on(t, ts); L = layer(); circle(L, (x, y), 20, fill=True); fill(cv, L, mix(LINE, c, k), a); label(cv, d, x + 60 - 20, y - 34, 58, c, k, 'sans_black', 'l'); label(cv, s, x + 60 - 17, y + 34, 50, WHITE, k, 'sans_black', 'l')
        k = on(t, WT('b8', '两年零八个月') - 0.1); label(cv, '晚了', x + 60 - 18, 590, 52, WHITE, k, 'sans_black', 'l'); label(cv, '2 年零 8 个月', x + 60 - 32, 690, 92, RED, k, 'sans_black', 'l'); label(cv, '杀毒软件免费的时间', CX, 270, 56, WHITE, a, 'sans_black')
    else:
        y = 560; xa, xb = 330, 1590; xs = [xa, xa + (xb - xa) * 0.80, xb]; path(cv, [(xa, y), (xb, y)], LINE, a, 1, 8, 0); path(cv, [(xa, y), (xb, y)], GOLD, a, kk, 10); label(cv, '杀毒软件免费的时间', CX, 172, 58, WHITE, a, 'sans_black')
        for j, ((d, s, c, ts, u), x) in enumerate(zip(IT, xs)): k = on(t, ts); up = -1 if j == 1 else 1; L = layer(); circle(L, (x, y), 20, fill=True); fill(cv, L, mix(LINE, c, k), a); label(cv, d, x, y + (70 if up > 0 else -130), 60, c, k, 'sans_black'); label(cv, s, x, y + (138 if up > 0 else -66), 44, WHITE, k, 'sans_black')
        k = on(t, WT('b8', '两年零八个月') - 0.1); label(cv, '晚了 2 年零 8 个月', 830, 380, 80, RED, k, 'sans_black')


def s_b9(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); m = WT('b9', '三六零抽掉') - 0.1; b = on(t, m, 0.3); q = 1 - on(t, m - 0.35, 0.3)
    if q > 0.003:
        label(cv, '丢不丢得起？要看两头', CX, P(300, 170), P(76, 70), WHITE, a * q, 'sans_black'); IT = [('丢掉的', '占你多少？', GOLD, '丢掉的'), ('换回来的', '补不补得上？', GRN, '换回来的')]
        for i, (u, s, c, w_) in enumerate(IT): k = reveal(t, 'b9', w_) * q; kc = 0.4 * a * q + 0.6 * k; x0, y0, x1, y1 = (90, 420 + i * 400, 990, 740 + i * 400) if VERT else (160 + i * 830, 270, 930 + i * 830, 690); card(cv, x0, y0, x1, y1, mix(c, INK, 0.87), 0.95 * kc, c, r=26, w=4, glow=0.4); x = (x0 + x1) / 2; ym = (y0 + y1) / 2; label(cv, u, x, ym - P(60, 76), P(60, 62), c, k, 'sans_black'); label(cv, s, x, ym + P(50, 50), P(90, 94), WHITE, k, 'sans_black')
    if b > 0.003:
        tower(cv, t, 'b9', t0, b); xl, xr = P((300, 830), (700, 1270)); y = P(330, 180); k = reveal(t, 'b9', '主要靠'); label(cv, '360', xl, y, P(66, 62), SKY, b, 'sans_black'); label(cv, '主要靠卖软件的公司' if not VERT else '主要卖软件的', xr, y, P(54, 54), GOLD, k, 'sans_black')
        k1, k2 = reveal(t, 'b9', '有广告'), reveal(t, 'b9', '拿什么')
        if VERT: label(cv, '补上了', xl, 1262, 60, GRN, k1, 'sans_black'); label(cv, '拿什么补？', xr, 1262, 60, RED, k2, 'sans_black')
        else: label(cv, '补上了', 240, 560, 68, GRN, k1, 'sans_black'); label(cv, '拿什么补？', 1690, 560, 62, RED, k2, 'sans_black')


def s_b10(cv, t, t0, t1):
    m1, m2 = WT('b10', '换回来的') - 0.1, WT('b10', '所以每一年') - 0.1
    if t < m2: cut(cv, t, [(t0, 'coins', {}), (m1, 'cal_5', {})], m2); low(cv, t, WT('b10', '丢掉的') - 0.1, '今天，看得见的钱', '丢掉的', te=m1); low(cv, t, m1 + 0.1, '明天，说不准的钱', '换回来的'); return
    tbg(cv, t); a = on(t, m2, 0.25); tower(cv, t, 'b10', t0, 1.0, dx=P(0, -100)); q = xfade(t, WT('b10', '新来的已经') + 0.05, 0.3); y = P(1260, 520); xt = P(CX, 1600); n = 1 + int(clamp(lin(t, m2 + 0.3, WT('b10', '新来的已经'))) * 6.99); label(cv, '“再等一年，更划算”', xt, y, P(66, 62), WHITE, a * q[0], 'sans_black'); label(cv, '新来的，已经长大了', xt, y, P(68, 62), SKY, a * q[1], 'sans_black'); label(cv, '第 %d 年' % n, P(810, 235), P(400, 520), P(84, 100), GOLD, a, 'sans_black')


def s_b11(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b11', w) - 0.1 for w in ('他的结论', '它们听', '把钱投给', '每一步')]
    if t < m1:
        shot(cv, t, 'st_book', t0, m1, z=(1.02, 1.07), gain=0.5, cap=False); a = on(t, t0 + 0.1); x, y = P(CX, 620), P(620, 450); w, h = P(460, 400), P(640, 560); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.42, 0.10, 0.11), a, (0.86, 0.66, 0.52), r=8, w=3, glow=0.2); label(cv, '创新者的', x, y - P(110, 100), P(78, 70), WHITE, a, 'serif_semi'); label(cv, '窘境', x, y + P(10, 10), P(120, 110), GOLD_HI, a, 'serif_semi'); label(cv, '封面为自绘示意', x, y + h / 2 - 30, 24, (0.86, 0.72, 0.66), a, 'sans_med')
        if VERT: label(cv, '克莱顿·克里斯坦森', CX, 1050, 64, WHITE, a, 'sans_black'); label(cv, '哈佛商学院教授', CX, 1130, 42, GOLD, a, 'sans_bold')
        else: label(cv, '克莱顿·克里斯坦森', 1290, 400, 72, WHITE, a, 'sans_black'); label(cv, '哈佛商学院教授', 1290, 500, 46, GOLD, a, 'sans_bold')
        return
    if t < m2: kd = on(t, WT('b11', '很多公司') - 0.15, 0.4); shot(cv, t, 'mt_screen', m1, m2, gain=1.0 - 0.45 * kd, cap=False); low(cv, t, m1 + 0.2, '一个反常识的结论', te=WT('b11', '很多公司') - 0.15); big(cv, '因为管得好，', CX, P(640, 400), P(124, 140), reveal(t, 'b11', '恰恰是'), WHITE); big(cv, '才输的', CX, P(810, 580), P(150, 160), reveal(t, 'b11', '才输的'), GOLD, GOLDG); return
    cut(cv, t, [(m2, 'counter_w', dict(off=5.0)), (m3, 'mt_talk', dict(off=6.0)), (m4, 'office_night', {})], t1); low(cv, t, m2 + 0.1, '听老客户的话', te=m3); low(cv, t, m3 + 0.1, '投给最赚钱的业务', te=m4); low(cv, t, m4 + 0.1, '每一步，都算得对', te=WT('b11', '最后却') - 0.05); low(cv, t, WT('b11', '最后却') + 0.05, '最后，却输了', col=(1.0, 0.72, 0.68))
