# 第 21 期分镜 · 02 第一问（a1–a10）+ 03 第二问（b1–b9）
CO4 = ('种类/少', '每种/卖得多', '进价/低', '卖得/便宜')
def loopfig(cv, t, items, ts, a, hd=None, hcol=WHITE, inn=None, icol=GOLD, **kw):
    """石拱图 + 顶上一行字 + 拱洞里一个词"""
    arch2(cv, t, list(items), ts, a, **kw); cx, yb, r, R = kw.get('geo') or GEO
    if hd: label(cv, hd, CX, P(330, 180), P(70, 74), hcol, a, 'sans_black')
    if inn: q = pop(t, inn[1]); big(cv, inn[0], cx, yb - r * 0.36, inn[2] if len(inn) > 2 else P(76, 76), a * q[1], icol, GOLDG if icol == GOLD else None)


def gapwords(cv, t, a, k1, k2, s1='一条优势', s2='另一条优势', ok=None, tint=None):
    """两块石头，中间一条缝，“因为”“所以”落进去"""
    if VERT: w, h, y1, y2 = 700, 230, 580, 1090; stone(cv, rblock(w, h, 5), CX, y1, s1, 78, a, 0, seed=5); stone(cv, rblock(w, h, 6), CX, y2, s2, 78, a, 0, seed=6); pos = ((CX - 130, 835), (CX + 130, 835))
    else: w, h = 560, 300; stone(cv, rblock(w, h, 5), 450, 500, s1, 80, a, 0, seed=5); stone(cv, rblock(w, h, 6), 1470, 500, s2, 80, a, 0, seed=6); pos = ((960, 440), (960, 570))
    for (x, y), s, k, c in zip(pos, ('因为', '所以'), (k1, k2), (SKY, GOLD)): z = ease(lin(t, k - .1, k + .35)); big(cv, s, x, y - (90 if VERT or s == '因为' else -90) * (1 - z), P(92, 96), a * z, c)


def s_a1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a1', '有个笨办法', '拿出它的两条', '“因为”', '把它们连起来')
    if t < m1: ask(cv, t, 0, 1.0, t0 + .3); return
    deep(cv, t); a = on(t, m1, .25); label(cv, '一个笨办法，很好用', CX, P(300, 190), P(70, 76), WHITE, fade(t, m1, m3 - .1, .3, .2), 'sans_black'); label(cv, '试着把它们连起来', CX, P(300, 190), P(70, 76), GOLD, on(t, m3), 'sans_black'); gapwords(cv, t, on(t, m2, .3), m3, WT('a1', '“所以”') - .1)


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a2', '一家大超市', 'Costco的一家店', '因为种类少', '都卖得特别多', '因为每一种', '所以进价')
    if t < m1: shot(cv, t, 'co_ext', t0, m1); low(cv, t, t0 + .3, '先看 Costco'); return
    if t < m2: shot(cv, t, 'mk_cart', m1, m2); q = pop(t, WT('a2', '十几万') - .05); nlab(cv, '一家大超市，货架上', q[1]); num(cv, NX, NY, '10', '多万种', q[1], NS, anchor='l'); return
    if t < m3: shot(cv, t, 'co_kan2', m2, m3); q = pop(t, WT('a2', '不到四千') - .05); nlab(cv, 'Costco 一家店', q[1]); num(cv, NX, NY, '4000', '种', q[1], NS, anchor='l', pre='不到 '); return
    deep(cv, t); a = on(t, m3, .25); arch2(cv, t, list(CO4), [m3 + .5, m4 + .3, m6 + .4, 1e9], a, size=P(56, 58)); q = on(t, m5 - .05); s = (('种类少', '每种卖得特别多', m3, m4), ('每种卖得多', '进价压得低', m5, m6)); i = int(t >= m5 - .2); cause(cv, t, a * (1 - on(t, m5 - .42, .2) if i == 0 else 1), s[i][0], s[i][1], s[i][2], s[i][3], y=P(300, 200))


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a3', '在进价上', '因为便宜', '愿意每年交', '来换一张')
    if t < m1: deep(cv, t); a = on(t, t0, .25); arch2(cv, t, list(CO4), [t0 - 1] * 3 + [WT('a3', '所以卖得') + .3], a, size=P(56, 58)); cause(cv, t, a, '进价低', '卖得便宜', t0 + .1, WT('a3', '所以卖得') - .1, y=P(300, 200)); return
    if t < m2: shot(cv, t, 'co_bake', m1, m2); q = pop(t, WT('a3', '一成多') - .05); nlab(cv, '在进价上，平均只加', q[1]); num(cv, NX, NY, '1', '成多', q[1], NS, anchor='l'); return
    cutlow(cv, t, [(m2, 'co_cart', '因为便宜', 'Costco'), (m3, 'co_ent', '所以愿意交会费', '每年一次', dict(col=GOLD)), (m4, 'co_card', '换一张进门的卡', '会员卡')], t1)


def s_a4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a4', '所以它不用', '货一直便宜', '会员越多', '你看', '又顶了回来')
    if t < m1:
        shot(cv, t, 'co_cart', t0, m1, gain=.26, cap=False); a = on(t, t0, .25); cx, cy, R = P(CX, 560), P(700, 530), P(270, 245); k = ease(lin(t, t0 + .3, t0 + 1.5)); title(cv, 'Costco 的营业利润', a, WHITE, P(330, 170), P(70, 72))
        for f0, f1, c in ((0, .5 * k, GOLD), (.5 * k, 1, (0.28, 0.32, 0.40))):
            pts = [(cx + R * math.sin(2 * math.pi * (f0 + (f1 - f0) * j / 60)), cy - R * math.cos(2 * math.pi * (f0 + (f1 - f0) * j / 60))) for j in range(61)]; path(cv, pts, c, a, 1.0, P(64, 60), 0.12)
        q = pop(t, WT('a4', '一半') - .1); big(cv, '约一半', *P((cx, cy), (cx, cy)), P(96, 92), q[1], GOLD, GOLDG); label(cv, '来自会费', *P((CX, 1090), (1260, 440)), P(76, 100), WHITE, q[1], 'sans_black'); label(cv, '不用在货上多赚', *P((CX, 1200), (1260, 590)), P(54, 60), MUTE, on(t, m1 - .8), 'sans_black'); source(cv, 'Costco 2026 财年业绩：会费收入与营业利润之比', a); return
    if t < m3: cut(cv, t, [(m1, 'co_haul', {}), (m2, 'co_kca', dict(z=(1.12, 1.02)))], m3); low(cv, t, m1 + .1, '不用在货上，多赚你的钱', 'Costco', te=m2 - .02, size=P(70, 84)); low(cv, t, m2 + .05, '会员，越来越多', 'Costco', col=GOLD); return
    deep(cv, t); a = on(t, m3, .25); CO5 = CO4 + ('会员/多',); sq = 1 + .0 * t; arch2(cv, t, list(CO5), [t0 - 1] * 4 + [m3 + .1], a, size=P(50, 54), loop=m4 - .1, lsp=.36); label(cv, '会员越多，每种卖得更多', CX, P(330, 180), P(70, 74), WHITE, fade(t, m3, m4 + .1, .3, .2), 'sans_black'); label(cv, '绕一圈，又顶了回来', CX, P(330, 180), P(70, 74), GOLD, on(t, m4 + .35), 'sans_black')


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a5', '可以算一下', '光是店面', '就要花掉', '而Costco', '一共只赚', '开销要是', '就会卖得越多')
    if t < m1: shot(cv, t, 'mk_cold', t0, m1); low(cv, t, t0 + .2, '只学它的便宜，行吗？', '一家普通超市'); return
    deep(cv, t); a = on(t, m1, .25)
    if t < m6:
        title(cv, '每卖 100 块钱的货', a, WHITE, P(320, 180), P(72, 76)); k1, k2 = ease(lin(t, m3 + .2, m3 + 1.0)), ease(lin(t, m5 + .2, m5 + 1.0)); bars(cv, [(20.9, '21 块', '沃尔玛的开销', RED, k1), (11, '11 块', 'Costco 的差价', TEAL, k2)], P(110, 470), P(970, 1450), P(1130, 760), P(600, 400), 20.9, a, size=P(100, 96), lsize=P(50, 50), w=.56); q0 = fade(t, m1 + .1, m3 + .1, .35, .25); icon(cv, 'shopping_cart', CX, P(650, 440), P(230, 220), WHITE, a * q0); big(cv, '100 块', CX, P(890, 640), P(150, 150), a * q0, GOLD, GOLDG); source(cv, '沃尔玛 2026 财年年报（销售、一般及管理费用占净销售额）；Costco 2026 财年业绩（毛利率）', a); return
    label(cv, '开销降不下来，照它的价钱卖', CX, P(320, 180), P(66, 74), WHITE, a, 'sans_black'); u = lin(t, m6 + .3, t1 - .5); n = int(1 + 15 * ease(u)); cols = P(4, 8); s = P(150, 150); dx, dy = P(210, 180), P(200, 200); x0 = CX - (cols - 1) * dx / 2
    for i in range(16):
        r_, c = divmod(i, cols); k = on(t, m6 + .3 + i * (t1 - m6 - 1.2) / 16, .25); icon(cv, 'shopping_cart', x0 + c * dx, P(520, 400) + r_ * dy, P(120, 116), mix(WHITE, PINK, k), a * k)
    q = pop(t, m7); big(cv, '卖得越多，亏得越多', CX, P(1270, 780) if not VERT else 1250, P(96, 110), q[1], RED, REDG)


def s_a6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a6', '当年也是照着', '会费，仓库', '所以，只抄', '没有用', '想抄', '都抄过去')
    if t < m2: cut(cv, t, [(t0, 'sams_sz', {}), (m1, 'sams_bj', {})], m2); low(cv, t, t0 + .4, '山姆会员店', '沃尔玛自己办的', te=m1 - .02); low(cv, t, m1 + .1, '也照着 Price Club 学', '整整一套'); return
    if t < m3: w = M('a6', '会费，', '仓库，', '整箱的货'); cutlow(cv, t, [(w[0], 'co_ken', '会费', '一样不少'), (w[1], 'wh_worker', '仓库', '一样不少'), (w[2], 'wh_fork', '整箱的货', '一样不少')], m3); return
    deep(cv, t); a = on(t, m3, .25); lab = ('会费', '仓库', '整箱', '便宜')
    if t < m5: q = m3 + .3; poly, _, _ = wedge(1, 4, P(180, 180), P(400, 400)); L = layer(); yb = P(1130, 760); line(L, (P(120, 460), yb + 8), (P(960, 1460), yb + 8), 5); stroke_layer(cv, L, LINE, a); k = ease(lin(t, m4, m4 + .7)); stone(cv, rblock(P(420, 420), P(300, 270), 4), CX + 60 * k, yb - P(140, 125) + 6 * k, '便宜', P(110, 110), a, -11 * k, seed=9, dim=.5 * k); label(cv, '只抄一块石头，没有用', CX, P(340, 200), P(74, 80), WHITE, a, 'sans_black'); return
    g1, g2 = P((540, 700, 120, 300), (520, 800, 170, 390)), P((540, 1180, 120, 300), (1400, 800, 170, 390)); arch2(cv, t, list(lab), [m5 - 1] * 4, a, geo=g1, size=P(48, 54), a0=0); arch2(cv, t, list(lab), [m6 - .5 + .18 * i for i in range(4)], a, geo=g2, size=P(48, 54), loop=m6 + .6); label(cv, '想抄，就得抄走整座拱', CX, P(300, 190), P(74, 80), GOLD, a, 'sans_black')


def s_a7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a7', '它的想法', '来买洗衣机', '顺手就能买份', '开个股票', '再看看房子', '于是', '开起了金融')
    if t < m1: shot(cv, t, 'sr_cat', t0, m1); low(cv, t, t0 + .2, '再看西尔斯'); return
    if t < m6: cutlow(cv, t, [(m1, 'dp_in2b', '想法，听上去也有道理', '西尔斯'), (m2, 'ym_w2', '来买洗衣机的', '那么多人信得过我'), (m3, 'sg_pen', '顺手买份保险', '来买洗衣机的'), (m4, 'ny_pit', '开个股票账户', '来买洗衣机的'), (m5, 'door_key', '再看看房子', '来买洗衣机的')], m6); return
    deep(cv, t, (0.03, 0.06, 0.115)); a = on(t, m6, .25); k = lin(t, m6 + .2, m7 + 1.2); P0 = USPTS; n = int(len(P0) * k); r = P(4.6, 6.0); L = layer()
    usoutline(cv, a)
    for x, y in P0[:n]: X, Y = usxy(x, y); circle(L, (X, Y), r, fill=True)
    fill(cv, L, GOLD, a); q = pop(t, WT('a7', '三百多家') - .1); num(cv, CX, P(330, 190), '300', '多家店', q[1], P(130, 130)); label(cv, '开起了金融柜台', CX, P(1200, 850), P(66, 60), WHITE, on(t, m7), 'sans_black'); source(cv, '门店位置为示意；数量见《财富》杂志', a, y=P(1338, 896))


def s_a8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a8', '因为你家的', '所以我在你', '结果', '生意还不如', '当年给它', '这些生意')
    if t < m3:
        deep(cv, t); a = on(t, t0, .25); q = ease(lin(t, m2 + 1.5, m2 + 2.3)); label(cv, '放进去，就连不上了', CX, P(300, 190), P(70, 76), WHITE, a * (1 if VERT else 1), 'sans_black')
        if VERT: Y1, Y2 = 580, 1090; stone(cv, rblock(760, 230, 5), CX, Y1, '你家洗衣机好', 80, a, seed=5); stone(cv, rblock(760, 230, 6), CX, Y2, '我在你这买股票', 80, a, seed=6); pos = ((CX - 130, 835), (CX + 130, 835)); fy = 1310
        else: stone(cv, rblock(600, 300, 5), 440, 500, '你家/洗衣机好', 80, a, seed=5); stone(cv, rblock(600, 300, 6), 1480, 500, '我在你这/买股票', 80, a, seed=6); pos = ((960, 440), (960, 570)); fy = 900
        for i, ((x, y), s, k, c) in enumerate(zip(pos, ('因为', '所以'), (m1, m2), (SKY, GOLD))): z = ease(lin(t, k, k + .4)); big(cv, s, x + (-1 if i == 0 else 1) * 60 * q, y - (90 if VERT or i == 0 else -90) * (1 - z) + (fy - y) * q * q, P(92, 96), a * z * (1 - q), c)
        z = pop(t, m2 + 2.2); big(cv, '？', CX, P(835, 500), P(180, 200), z[1], RED, REDG); return
    if t < m5: cut(cv, t, [(m3, 'ny_board', {}), (m4, 'ny_cert', {})], m5); low(cv, t, m3 + .1, '店里的证券柜台', '结果', te=m4 - .02); low(cv, t, m4 + .05, '还不如开在外面的', '店里的证券柜台', col=GOLD); return
    shot(cv, t, 'st_v', m5, t1, gain=.26, cap=False); a = on(t, m5, .25); y1 = quote(cv, P(60, 330), P(430, 300), P(1020, 1590), ['“这些生意之间，', '几乎没有互相帮上忙。”'] if VERT else ['“这些生意之间，几乎没有互相帮上忙。”'], None, '当年给西尔斯做过顾问的人（转述大意）', a, t, m6 - .1, size=P(72, 66))


def s_a9(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a9', '它本来是桩', '我凭什么', '等西尔斯', '它反而做得', '那家保险公司', '早就分了', '光是二零二五')
    if t < m3: cutlow(cv, t, [(t0, 'cardph', '最能说明问题的', '西尔斯的信用卡'), (m1, 'pos', '本来是桩好生意', '发现卡 · Discover'), (m1 + 1.9, 'fl_pay', '可是别的商店会想', '发现卡 · Discover'), (m2, 'fl_can', '凭什么帮对手的卡赚钱？', '别的商店', dict(col=PINK) if not VERT else dict(col=PINK))], m3); return
    if t < m5:
        deep(cv, t); a = on(t, m3, .25); yb = P(1180, 830); L = layer(); line(L, (P(60, 200), yb), (P(1020, 1720), yb), 5); stroke_layer(cv, L, LINE, a); q = ease(lin(t, m3 + .3, m3 + 1.4)); g = on(t, m4); stone(cv, rblock(P(300, 330), P(210, 200), 11), P(200, 420), yb - P(100, 96), '商场', P(62, 62), a, 2, seed=20, dim=.45); stone(cv, rblock(P(290, 320), P(200, 195), 13), P(185, 440), yb - P(300, 290), '房产/中介', P(56, 56), a, -5, seed=22, dim=.45); stone(cv, rblock(P(300, 330), P(210, 200), 14), P(500, 790), yb - P(100, 96), '证券/公司', P(56, 56), a, -2, seed=23, dim=.45)
        x = P(520, 820) + P(310, 600) * q; y = yb - P(300, 290) + P(200, 194) * q - 90 * math.sin(math.pi * q); stone(cv, rblock(P(300, 330), P(210, 200), 15), x, y, '信用卡', P(66, 66), a, 6 * (1 - q), seed=24, glow=1.0 * g); label(cv, '分出去以后', CX, P(330, 190), P(72, 76), WHITE, a * (1 - on(t, m4 - .25, .22)), 'sans_black'); label(cv, '它，反而做得更好', CX, P(330, 190), P(72, 76), GOLD, on(t, m4 + .02), 'sans_black'); return
    cut(cv, t, [(m5, 'all_store', {}), (m7, 'all_city', {})], t1); low(cv, t, m5 + .1, '好事达保险，早就分了出去', None, te=m7 - .02, size=P(70, 84)); q = pop(t, WT('a9', '一百多亿') - .1); nlab(cv, '2025 年，净赚', q[1]); num(cv, NX, NY, '100', '多亿美元', q[1], NS, anchor='l')


def s_a10(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a10', '只是放在一起', '摊子铺得', '到了九十年代', '零售老大', '它后来倒下', '可是当年')
    if t < m2:
        deep(cv, t); a = on(t, t0, .25); bump = max(0, 1 - abs(t - WT('a10', '互相碍事') - .1) / .5); pile5(t, [t0 - 1] * 5, a, cv); label(cv, '是真的好石头', CX, P(330, 190), P(74, 78), WHITE, fade(t, t0, m1, .3, .2), 'sans_black'); label(cv, '可是，没有顶住', CX, P(330, 190), P(74, 78), PINK, on(t, m1 + .05), 'sans_black'); return
    if t < m3: cut(cv, t, [(m2, 'dp_park', {}), (WT('a10', '零售上') - .1, 'sb_carts', {})], m3); low(cv, t, m2 + .1, '摊子太大，零售分了心', '西尔斯', size=P(74, 84)); return
    if t < m4: r3d(cv, t, 'scatter', at=am(t, [(m3, 0), (m4, 99)])); say(cv, t, m3 + .1, ['一块一块', '分了出去'], y=P(330, 275)); return
    if t < m5: shot(cv, t, 'wmt_dc2', m4, m5); low(cv, t, m4 + .1, '零售老大，让给了沃尔玛', '九十年代初', size=P(70, 84)); return
    cut(cv, t, [(m5, 'se_shut2', dict(gain=.8)), (m6, 'se_shut', dict(gain=.8))], t1); low(cv, t, m5 + .1, '倒下，原因不止一个', '西尔斯', te=m6 - .02); low(cv, t, m6 + .05, '那堆好石头，没有托住它', '西尔斯', col=GOLD, size=P(74, 84))


def s_b1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b1', '砌一座拱', '它自己是', '要先搭', '做生意也是', '发点补贴', '那就是木架', '木架拆掉')
    if t < m1: ask(cv, t, 1, 1.0, t0 + .3); return
    if t < m4: r3d(cv, t, 'center', at=am(t, [(m1, 20), (m2, 94), (m4, 96)]), clr=P((500, 620), (100, 170))); say(cv, t, m1 + .1, ['最后一块', '放上去以前'], te=m2 - .02, col=WHITE); say(cv, t, m2 + .05, ['它自己', '站不住'], PINK, te=m3 - .02); say(cv, t, m3 + .05, ['先搭木架', '在底下托着']); return
    if t < m6: cut(cv, t, [(m4, 'bk_shop', {}), (m5, 'coins', {})], m6); low(cv, t, m4 + .1, '开头，花点钱', '做生意也一样', te=m5 - .02); low(cv, t, m5 + .05, '发点补贴，把人请来', '做生意也一样'); return
    r3d(cv, t, 'center', at=am(t, [(m6, 95), (m6 + 1.15, 96), (m7 - .15, 134), (m7 + .5, 148), (t1, 212)]), clr=P((500, 620), (100, 170))); say(cv, t, m6 + .05, ['这就是', '木架'], te=m6 + 1.1); say(cv, t, m7 + .05, ['拆掉以后', '会怎么样？'])


def seats(cv, x, y, n, k, a, s=70, dx=84, col=GOLD): [icon(cv, 'confirmation_number', x + i * dx, y, s, mix(GDIM, col, 1 if i < k else 0), a) for i in range(n)]
def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b2', '二零一七年', '一个月九', '每天都能', '可是你每看', '当时一张', '也就是说', '它就亏了')
    if t < m2: cut(cv, t, [(t0, 'vm_d', {}), (m1, 'vm_f', {})], m2); low(cv, t, t0 + .3, 'MoviePass', '美国', te=m1 - .02); low(cv, t, m1 + .1, '推出一种电影月票', '2017 年 8 月'); return
    if t < m4: cut(cv, t, [(m2, 'cin_aud', {}), (m3, 'cin_scr', dict(gain=.62))], m4); q = pop(t, m2 + .1); nlab(cv, '一个月', q[1] * (1 - on(t, m3 - .2, .18))); nlab(cv, '一个月，每天都能去看一场', on(t, m3 + .02)); num(cv, NX, NY, '9.95', '美元', q[1], NS, anchor='l'); return
    if t < m6: cut(cv, t, [(m4, 'vm_e', {}), (m5, 'vm_b', dict(off=3.95))], m6); low(cv, t, m4 + .1, '票钱，它按原价付给影院', 'MoviePass', te=m5 - .02, size=P(74, 84)); q = pop(t, WT('b2', '将近九美元') - .1); nlab(cv, '当时一张票，平均', q[1]); num(cv, NX, NY, '9', '美元', q[1], NS, anchor='l', pre='近 '); return
    deep(cv, t); a = on(t, m6, .25); title(cv, '一位会员，一个月', a, WHITE, P(320, 180), P(72, 76)); w2 = WT('b2', '第二场') - .1; k = 1 if t < w2 else 1 + ease(lin(t, w2, w2 + .5)); x0, x1 = P(100, 420), P(980, 1500); Y = P(560, 380); hb = P(110, 110); full = 20.0; X = lambda v: x0 + (x1 - x0) * v / full
    for y, s, v, c, sv in ((Y, '收你', 9.95, TEAL, '9.95'), (Y + P(320, 230), '付出去', 8.97 * k, RED if k > 1.12 else ORANGE, '%.1f' % (8.97 * k) if k > 1.5 else '约 9')): label(cv, s, x0 - 14, y - P(92, 86), P(52, 52), WHITE, a, 'sans_black', 'l'); L = layer(); rect(L, x0, y - hb / 2, X(v), y + hb / 2, r=12); fill(cv, L, c, a); big(cv, {'约 9': '约 9', '9.95': '9.95'}.get(sv, '约 18'), X(v) - 20, y, P(66, 66), a, INK, anchor='r')
    q = pop(t, m7 - .1); big(cv, '看第二场，就亏了', CX, P(1160, 790), P(100, 112), q[1], RED, REDG); source(cv, '单位：美元；2017 年美国平均票价 8.97 美元（全美影院业主协会）', a)


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b3', '人多了，就知道', '知道大家爱看什么，就能', '每一步', '一块石头'); m0 = WT('b3', '先把人引来') - .1; deep(cv, t); a = on(t, t0, .25)
    arch2(cv, t, ['人/多', '知道爱/看什么', '帮片子/打广告'], [m0 + .5, m1 + .7, m2 + .7], a, size=P(54, 58)); wood(cv, a * on(t, t0 + .1), *GEO[:3]); label(cv, '它的算盘', CX, P(330, 180), P(74, 78), WHITE, a * (1 - on(t, m3 - .25, .22)), 'sans_black'); label(cv, '每一步，都像块石头', CX, P(330, 180), P(74, 78), GOLD, on(t, m3 + .02), 'sans_black'); cx, yb, r, R = GEO; label(cv, '补贴', cx, yb - r * .30, P(76, 76), ORANGE, a * on(t, t0 + .5), 'sans_black')


WOODC = (0.62, 0.42, 0.22)
def wood(cv, a, cx, yb, r, sag=0.0, broke=0.0):
    """拱洞里的木架：横梁、立柱、弧形托板"""
    if a <= 0.003: return
    r = r - 9; L = layer(); pts = [(cx + r * math.cos(math.pi * (1 - j / 24)), yb - r * math.sin(math.pi * (1 - j / 24)) + sag * 46 * math.sin(math.pi * j / 24)) for j in range(25)]
    for p, q in zip(pts, pts[1:]): line(L, p, q, 15)
    yb_ = yb - r * .52 + sag * 40; line(L, (cx - r * .80, yb_), (cx - r * .1 * broke, yb_ + broke * 60), 14); line(L, (cx + r * .1 * broke, yb_ + broke * 60), (cx + r * .80, yb_), 14)
    for x in (-.80, .80): line(L, (cx + r * x, yb - r * .52), (cx + r * x * (1 + .10 * sag), yb), 15)
    fill(cv, L, WOODC, a); _e.GMASK = _e.GMASK


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b4', '不到一年', '可是会员每多', '到二零一八', '七月底', '借来五百万', '又撑了', '二零一九')
    if t < m2: cut(cv, t, [(t0, 'hw_nite', {}), (m1, 'cin_aud', dict(off=5.0))], m2); low(cv, t, t0 + .1, '人，真的来了', 'MoviePass', te=m1 - .02); q = pop(t, WT('b4', '三百万') - .1); nlab(cv, '不到一年，会员', q[1]); num(cv, NX, NY, '300', '万人', q[1], NS, anchor='l', pre='约 '); return
    if t < m3: r3d(cv, t, 'bend', at=am(t, [(m2, 0), (m3, 84)]), clr=P((450, 580), (100, 170)), snap=True); say(cv, t, m2 + .1, ['会员每多一个', '担子就重一分'], PINK); return
    if t < m4: shot(cv, t, 'usd_mac', m3, m4); q = pop(t, WT('b4', '大约四千万') - .1); nlab(cv, '2018 年 5 月，一个月烧掉', q[1]); num(cv, NX, NY, '4000', '万美元', q[1], NS, anchor='l', grad=REDG, col=PINK, pre='约 '); return
    if t < m6: r3d(cv, t, 'bend', at=am(t, [(m4, 84), (m4 + .8, 100), (m4 + 2.4, 173)]), clr=P((450, 580), (100, 170)), snap=True); say(cv, t, m4 + .1, ['7 月底', '钱用光了'], PINK, te=m5 - .02, y=P(330, 275)); say(cv, t, m5 + .05, ['借来 500 万美元', '才重新开门'], WHITE, y=P(330, 275)); return
    cut(cv, t, [(m6, 'cin_b', dict(gain=.8)), (m7, 'cin_a', dict(gain=.8))], t1); low(cv, t, m6 + .1, '又撑了一年多', 'MoviePass', te=m7 - .02); low(cv, t, m7 + .05, '这门生意，停了', '2019 年 9 月', col=PINK)


def rain(cv, u, a, n=26):
    """红包雨"""
    r = np.random.default_rng(12)
    for i in range(n): x, y0, v, s = r.uniform(.03, .97) * W, r.uniform(0, 1), r.uniform(.16, .30), r.uniform(P(62, 60), P(130, 124)); y = (y0 + v * u) % 1.0; hongbao(cv, x + 14 * math.sin(u * 2 + i), P(270, 130) + y * P(1040, 760), s, a * min(1, 7 * y, 7 * (1 - y)) * .92)


def hongbao(cv, x, y, s, a, rot=0.0):
    """一个红包（自绘，不带任何标识）"""
    if a <= 0.01: return
    w, h = s * .72, s; L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=s * .09); fill(cv, L, (0.80, 0.16, 0.12), a); L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y - h * .16, r=s * .09); fill(cv, L, (0.66, 0.10, 0.08), a); L = layer(); circle(L, (x, y - h * .16), s * .13, fill=True); fill(cv, L, (0.96, 0.78, 0.40), a)


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b5', '二零一四年', '发红包', '有八百多万人', '那这些红包', '主要是用户', '你发给我')
    if t < m3: cut(cv, t, [(t0, 'fam_din', {}), (m1, 'fam_din', dict(off=4.0, z=(1.10, 1.18))), (m2, 'phone_boy', {})], m3); low(cv, t, t0 + .1, '再看微信红包', None, te=m1 - .02); low(cv, t, m1 + .05, '微信多了个小功能', '2014 年春节', te=m2 - .02); low(cv, t, m2 + .03, '发红包', '2014 年春节', col=GOLD); return
    if t < m4: deep(cv, t, (0.10, 0.03, 0.035)); a = on(t, m3, .2); rain(cv, t - m3, a); q = pop(t, WT('b5', '八百多万') - .05); _shade(cv, P(120, 480), P(560, 350), P(960, 1440), P(980, 720), .6 * q[1]); label(cv, '除夕到初八，玩红包的人', CX, P(630, 420), P(58, 60), WHITE, q[1], 'sans_black'); num(cv, CX, P(830, 590), '800', '多万', q[1], P(190, 210)); return
    deep(cv, t); a = on(t, m4, .25); label(cv, '红包里的钱，谁出的？', CX, P(320, 180), P(74, 78), WHITE, a * (1 - on(t, m5 - .25, .22)), 'sans_black'); label(cv, '主要是，用户自己', CX, P(320, 180), P(74, 78), GOLD, on(t, m5 + .02), 'sans_black'); C, R = P((540, 830), (960, 560)), P(385, 235); N = 8; Q = [(C[0] + R * P(1, 1.7) * math.cos(-math.pi / 2 + 2 * math.pi * i / N), C[1] + R * math.sin(-math.pi / 2 + 2 * math.pi * i / N)) for i in range(N)]
    for i, (x, y) in enumerate(Q): icon(cv, 'person', x, y, P(120, 120), SKY, a)
    k = on(t, m5 + .1)
    for j, (p, q_) in enumerate(((0, 3), (3, 6), (6, 1), (1, 4), (4, 7), (7, 2), (2, 5), (5, 0))): u = ((t - m5) * .62 + j * .27) % 1.0; e = ease(u); hongbao(cv, Q[p][0] + (Q[q_][0] - Q[p][0]) * e, Q[p][1] + (Q[q_][1] - Q[p][1]) * e, P(78, 80), a * k * min(1, 6 * u, 6 * (1 - u)))


WX4 = ('亲友/都在', '绑了/银行卡', '到处/能付', '更/离不开')
def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('b6', '因为亲戚', '因为抢到了', '所以很多人', '因为卡绑好', '路边的小店', '因为到处', '所以大家', '更离不开')
    if t < m1: deep(cv, t); a = on(t, t0, .25); label(cv, '放进去，试试', CX, P(300, 190), P(70, 76), WHITE, a, 'sans_black'); gapwords(cv, t, a, t0 + .2, WT('b6', '“所以”') - .1, '亲友都在微信', '红包发得出去'); return
    if t < m3: cutlow(cv, t, [(m1, 'fam_sil', '亲戚朋友，都在微信里', '因为', dict(col=WHITE)), (WT('b6', '所以红包') - .1, 'ph_silh', '红包，发得出去', '所以', dict(col=GOLD)), (m2, 'emoji', '抢到了钱，想取出来', '因为')], m3); return
    if t < m4: shot(cv, t, 'card_pay', m3, m4); low(cv, t, m3 + .1, '很多人，绑上了银行卡', '所以', col=GOLD, size=P(74, 84)); return
    if t < m6: cut(cv, t, [(m4, 'ph_cafe', {}), (m5, 'wxpay_sz', {})], m6); low(cv, t, m4 + .1, '买东西，也能用它付', '卡绑好了', te=m5 - .02); low(cv, t, m5 + .05, '小店贴出了收款码', '所以', col=GOLD); return
    deep(cv, t); a = on(t, m6, .25); arch2(cv, t, list(WX4), [t0 - 1] * 3 + [m7 + .5], a, size=P(56, 58), loop=m8 + .3, lsp=.42); label(cv, '到处都能付', CX, P(330, 180), P(74, 78), WHITE, fade(t, m6, m7, .3, .2), 'sans_black'); label(cv, '更离不开微信了', CX, P(330, 180), P(74, 78), GOLD, on(t, m7 + .05), 'sans_black')


def s_b7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b7', '二零一五年', '抢的是', '加起来', '可是后来', '比如，把', '从二零一六年', '就要收手续费')
    if t < m1: r3d(cv, t, 'center', at=134 / FPS); say(cv, t, t0 + .1, ['它也搭过', '木架']); return
    if t < m4:
        deep(cv, t); a = on(t, m1, .25); label(cv, '2015 年春晚，摇一摇', CX, P(320, 180), P(74, 78), WHITE, a * (1 - on(t, m2 - .25, .22)), 'sans_black'); label(cv, '红包，是赞助商出的钱', CX, P(320, 180), P(74, 78), GOLD, on(t, m2 + .02), 'sans_black'); q = pop(t, m3 + .1); num(cv, CX, P(1210, 855), '5', '亿多元', q[1], P(160, 120))
        for i in range(P(3, 5)): X = CX + (i - (P(3, 5) - 1) / 2) * P(310, 300) + 22 * math.sin(t * 17 + i * .3) * on(t, m1 + .4); Y = P(760, 505); x0, y0, x1, y1, s = phone(cv, X, Y, P(560, 500), a, (0.30, 0.06, 0.05)); hongbao(cv, X, Y + 10 * math.sin(t * 9 + i), P(170, 180), a)
        return
    if t < m5: r3d(cv, t, 'center', at=am(t, [(m4, 146), (m5, 212)])); say(cv, t, m4 + .1, ['后来，木架', '一点一点拆了']); return
    deep(cv, t); a = on(t, m5, .25); title(cv, '把微信的钱，提到银行卡', a, WHITE, P(320, 180), P(66, 74)); k = on(t, m6); x0, x1 = P(90, 420), P(990, 1500); y = P(620, 400); h = P(230, 200)
    for i, (hd, s, c, kk) in enumerate((('原来', '免费', TEAL, 1.0), ('2016 年 3 月起', '超过 1000 元的部分，收 0.1%', ORANGE, on(t, m7 - 1.2)))): yy = y + i * P(330, 260); card(cv, x0, yy - h / 2, x1, yy + h / 2, mix(c, INK, .86), .95 * a * kk, c, r=22, w=4, glow=.4); label(cv, hd, x0 + 30, yy - h * .24, P(42, 42), c, a * kk, 'sans_bold', 'l'); label(cv, s, x0 + 26, yy + h * .16, P(60, 66), WHITE, a * kk, 'sans_black', 'l')
    source(cv, '微信支付公告，2016 年 2 月；1000 元为每人累计免费额度', a)


def s_b8(cv, t, t0, t1):
    m1, m2, m3, m4, w1, w2, w3, w4 = M('b8', '那一年十二月', '付钱的次数', '因为到了', '很多钱', '买菜', '打车', '交电费', '直接就花')
    if t < m1: r3d(cv, t, 'crowd2', at=am(t, [(t0, 60), (m1, 120)])); say(cv, t, t0 + .1, ['人', '没有走']); return
    if t < m2: docs(cv, t, 'tx6', m1, m2, WT('b8', '一个月超过') - .1, ['一个月，用过的账户', '超过 6 亿个'], cap='腾讯 2016 年第四季度及全年业绩公告'); return
    if t < m3: shot(cv, t, 'pay', m2, m3); q = pop(t, WT('b8', '一天超过') - .05); nlab(cv, '2016 年 12 月，日均付钱', q[1]); num(cv, NX, NY, '6', '亿多笔', q[1], NS, anchor='l'); return
    cutlow(cv, t, [(m3, 'wx_sz', '很多钱，不用取出来了', None, dict() if not VERT else dict()), (w1, 'mk_fruit', '买菜', '直接花掉'), (w2, 'taxi2', '打车', '直接花掉'), (w3, 'shop_phone', '交电费', '直接花掉'), (w4, 'wx_palm', '直接就花掉了', None, dict(col=GOLD))], t1)


def s_b9(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b9', '另一个，每多', '所以第二问', '补贴停了', '客人越来越多', '还是越来越省力')
    if t < m2:
        if t < m1: r3d(cv, t, 'bend', at=am(t, [(t0, 10), (m1, 92)]), clr=P((450, 580), (100, 170)), snap=True); say(cv, t, t0 + .1, ['每多一位客人', '多一份负担'], PINK)
        else: r3d(cv, t, 'crowd2', at=am(t, [(m1, 40), (m2, 260)])); say(cv, t, m1 + .1, ['每多一位客人', '多一份力气'])
        return
    deep(cv, t); a = on(t, m2, .25); two(cv, t, a, [('redeem', '补贴停了，客人还来不来？', m3), ('fitness_center', '人越多，更吃力还是更省力？', m4)], hd='第二问，看两件事', size=P(56, 62))
