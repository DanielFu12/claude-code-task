# 第 01 期分镜 · 05 稀释不了（c1–c7）+ 06 茅台（m1–m7）
def ntag(cv, t, ts, lab, n, unit, pre='', te=None, size=None, col=GOLD):
    """实拍左下：说明 + 大数字"""
    q = pop(t, ts); a = q[1] * (1 if te is None else 1 - on(t, te - .15, .15)); nlab(cv, lab, a); num(cv, NX, NY, n, unit, a, size or NS, anchor='l', pre=pre) if pre else num(cv, NX, NY, n, unit, a, size or NS, anchor='l')
def word(cv, t, ts, s, col=GOLD):
    """实拍左下：一个关键词"""
    q = pop(t, ts)
    if q[1] > .003: _shade(cv, NX - 40, NY - 100, NX + text_w(s, 'sans_black', P(150, 156)) + 60, NY + 95, .5 * q[1]); big(cv, s, NX - 30, NY, P(150, 156), q[1], col, anchor='l')
def S3D(cv, t, ts, l, col=GOLD, te=None): (say3(cv, t, ts, l, col, te) if VERT else say(cv, t, ts, l, col, te, top=True))


# ── 05 稀释不了 ──
def s_c1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c1', '后面还有第三关', '用的人越多，认识', '可是它也可能', '所以要看的是'); b1, b2 = WT('c1', '是更想买了') - .1, WT('c1', '还是更不想') - .1
    if t < m1: shot(cv, t, 'hm_ny', t0, m1, z=(1.0, 1.06)); low(cv, t, t0 + .3, '过了两关，就放心了？', te=WT('c1', '还不行') - .12); low(cv, t, WT('c1', '还不行') - .05, '还不行', col=PINK); return
    if t < m2: ask(cv, t, 2, on(t, m1, .25), HIT['gate_c1'] - .1); return
    if t < m4: r3d(cv, t, 'bags', at=am(t, [(m2, 0), (m2 + 1.0, 42), (m4 - .5, 166), (m4, 176)]), clr=P(None, (252, 350, on(t, m2 + .3)))); S3D(cv, t, m2 + .4, ['用的人多了', '认识它的人也多了'], WHITE, m3 - .05); S3D(cv, t, m3 + .05, ['可是', '也越来越不稀奇'], PINK); return
    deep(cv, t); a = on(t, m4, .25); title(cv, '用的人多了，其他人是……', a, WHITE, P(420, 250), P(68, 76)); g = .30 * on(t, m4 + .4)
    for (x, y), s, ic, c, ts in zip(P([(CX, 660), (CX, 960)], [(520, 540), (1400, 540)]), ('更想买了？', '更不想买了？'), ('trending_up', 'trending_down'), (TEAL, PINK), (b1, b2)): k = pop(t, ts); w, h = P(840, 760), P(230, 300); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(c, INK, .82), .94 * max(k[1], g), c, r=28, w=4, glow=.4 * k[1]); icon(cv, ic, x - w / 2 + 130, y, P(130, 150), c, max(k[1], g)); label(cv, s, x + P(70, 85), y, P(82, 74), WHITE, k[1], 'sans_black')


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c2', '先看爱马仕', '它靠的是地位', '它的办法', '香水和丝巾', '最抢手的皮包', '这样一来', '买得到这些')
    if t < m1:
        deep(cv, t); a = on(t, t0, .25); K = (('birkin', '爱马仕', GOLD), ('iphone_back', '苹果', SKY), ('sams_bj', '山姆', TEAL)); title(cv, '三个例子', a, WHITE, P(300, 178), P(72, 70))
        for i, (k, s, c) in enumerate(K): q = on(t, t0 + .25 + .2 * i); x0, y0, x1, y1 = P((60, 400 + 300 * i, 640, 670 + 300 * i), (110 + 580 * i, 280, 650 + 580 * i, 660)); panel(cv, k, t, x0, y0, x1, y1, q, t0, m1, edge=c, r=20); label(cv, s, *P((830, 535 + 300 * i), (380 + 580 * i, 750)), P(76, 74), c, q, 'sans_black')
        return
    if t < m3: cut(cv, t, [(m1, 'hm_ams', {}), (m2, 'birkin2', dict(z=(1.04, 1.12)))], m3); low(cv, t, m1 + .1, '先看，爱马仕', te=m2 - .02); low(cv, t, m2 + .05, '靠地位，最怕人人都有'); return
    if t < m6:
        deep(cv, t); a = on(t, m3, .25); title(cv, '分成几层来卖', a, WHITE, P(290, 170), P(74, 72)); k1, k2 = pop(t, m4), pop(t, m5); g = .30 * on(t, m3 + .4)
        A, B = P([(60, 850, 1020, 1270), (260, 400, 820, 800)], [(150, 520, 1130, 880), (1200, 260, 1770, 880)]); c1, c2 = TEAL, GOLD
        for (x0, y0, x1, y1), k, im, s, s2, c, pw in ((A, k1, 'hm_scarf', '香水、丝巾', '比较容易买到', c1, .46), (B, k2, 'birkin_croc', '最抢手的皮包', '要等很久', c2, 0)):
            ka = max(k[1], g); card(cv, x0, y0, x1, y1, mix(c, INK, .86), .95 * ka, c, r=24, w=4, glow=.35 * k[1]); hh = y1 - y0
            if pw: panel(cv, im, t, x0 + 18, y0 + 18, x0 + (x1 - x0) * pw, y1 - 18, ka, m4, m6, edge=None, r=16); xx = x0 + (x1 - x0) * (pw + (1 - pw) / 2); label(cv, s, xx, y0 + hh * .38, P(68, 66), WHITE, k[1], 'sans_black'); label(cv, s2, xx, y0 + hh * .64, P(52, 52), c, k[1], 'sans_black')
            else: panel(cv, im, t, x0 + 16, y0 + 16, x1 - 16, y1 - P(150, 190), ka, m5, m6, edge=None, r=16, c=(.5, .5)); label(cv, s, (x0 + x1) / 2, y1 - P(102, 132), P(56, 60), WHITE, k[1], 'sans_black'); label(cv, s2, (x0 + x1) / 2, y1 - P(42, 56), P(46, 50), c, k[1], 'sans_black')
        return
    deep(cv, t); a = on(t, m6, .25); q = on(t, m7, .5); r = np.random.default_rng(7); hot = {P(34, 47), P(67, 72)}; hund(cv, a, lambda i: ((GOLD, 1.0) if i in hot and q > .02 else (mix((0.62, 0.70, 0.82), GDIM, .75 * q), 1.0 if i / 100 < on(t, m6, 1.2) * 1.01 else 0.15)), y0=P(420, 290)); (label(cv, '知道的人：很多', CX, P(300, 178), P(72, 70), WHITE, xfade(t, m7)[0], 'sans_black'), label(cv, '买得到的人：很少', CX, P(300, 178), P(72, 70), GOLD, xfade(t, m7)[1], 'sans_black')); source(cv, '人数比例为示意', a)


def crowd_dots(cv, cx, cy, R, n, a, colf, seed=3):
    r = np.random.default_rng(seed); P_ = []
    for i in range(n): ang = i * 2.39996; rr = R * math.sqrt((i + .5) / n); P_.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    for i, (x, y) in enumerate(P_):
        c, k = colf(i, math.hypot(x - cx, y - cy) / R)
        if k > .01: L = layer(); circle(L, (x, y), R * .068, fill=True); fill(cv, L, c, a * k)
def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c3', '二零二五年第四季度', '用的人这么多', '因为在身份', '背名牌包的人', '背的人一多', '用iPhone的人', '身边用的人')[:7] + [0]
    if t < m1: shot(cv, t, 'ap_5', t0, m1); low(cv, t, t0 + .3, '再看苹果：另一条路'); return
    if t < m2:
        deep(cv, t); a = on(t, m1, .25); title(cv, '全世界，每卖出四部智能手机', a, WHITE, P(370, 210), P(66, 68)); q = on(t, HIT['q4'] - .1)
        for i in range(4): x, y = P((330 + 420 * (i % 2), 620 + 360 * (i // 2)), (480 + 320 * i, 510)); h = i == P(3, 3); backphone(cv, x, y, P(300, 400), mix((0.36, 0.40, 0.48), ORANGE, q if h else 0), on(t, m1 + .1 + .12 * i) * (1 if h else 1 - .45 * q), glow=q if h else 0)
        label(cv, '大约有一部，是 iPhone', CX, P(1235, 800), P(70, 72), ORANGE, q, 'sans_black'); source(cv, '2025 年第四季度，Counterpoint 数据', a); return
    if t < m3: shot(cv, t, 'shibuya', m2, m3, off=4.0); low(cv, t, m2 + .05, '这么多人用，没被稀释？'); return
    if t < m4: shot(cv, t, 'crowd_wh', m3, m4, off=1.5); word(cv, t, HIT['herd'] - .1, '从众', SKY); return
    if t < m6: s_ = '我和你们不一样'; hot = GOLD; b0, b1_, b2_ = m4, m5, m6; f = lin(t, m5, m5 + 1.6); colf = lambda i, r: ((GOLD, 1.0) if i == 0 or r < f * 1.05 else ((0.34, 0.38, 0.46), 1.0)); main, sub, c = s_, '背的人一多，就不灵了', PINK; top = '背名牌包的人想说'
    else: b0, b1_ = m6, m7; f = lin(t, m7, m7 + 2.4) * .9 + .10; colf = lambda i, r: ((TEAL, 1.0) if r < f + .1 else (mix((0.34, 0.38, 0.46), TEAL, .28 * clamp(1 - (r - f) * 3)), 1.0)); main, sub, c, top = '我和你们一样', '用的人越多，越想用', TEAL, '用 iPhone 的人想说'
    deep(cv, t); a = on(t, b0, .2) * (1 - on(t, m6 - .2, .18) if t < m6 else 1); X, Y, R = P((CX, 800, 270), (560, 500, 265)); crowd_dots(cv, X, Y, R, 90, a, colf); xt, al = P((CX, 'c'), (960, 'l')); label(cv, top, xt, P(300, 330), P(52, 56), WHITE, a, 'sans_black', al); label(cv, '“%s”' % main, xt - P(0, 40), P(400, 445), P(80, 92), GOLD if t < m6 else TEAL, a * on(t, b0 + .8), 'sans_black', al); label(cv, sub, xt, P(1190, 610), P(70, 72), c, a * on(t, b1_ + .3), 'sans_black', al)


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c4', '在中国', '会员愿意交', '是觉得', '跟外面卖'); m2 += .85          # 「260 元」是上一句最后一个词，多停一秒再切
    if t < m1: shot(cv, t, 'sams_sz', t0, m1); low(cv, t, t0 + .3, '最后看，山姆会员店', te=WT('c4', '它靠的是门槛') - .12); word(cv, t, WT('c4', '它靠的是门槛'), '门槛', TEAL); return
    if t < m2: r3d(cv, t, 'card', at=am(t, [(m1, 0), (m2, 28)])); k = pop(t, HIT['b260'] - .05); x, y = P(CX, 1470), P(1318, 480); num(cv, x, y, '260', '元 / 年', k[1], P(116, 130), scale=k[0]); label(cv, '山姆普通会员', x, P(1204, 350), P(56, 58), WHITE, on(t, m1 + .3), 'sans_black'); return
    if t < m3: shot(cv, t, 'pos', m2, m3); low(cv, t, m2 + .05, '为什么愿意交？'); return
    cut(cv, t, [(m3, 'sams_bj', {}), (m4, 'market2', dict(off=6.0))], t1); low(cv, t, m3 + .05, '东西，都是挑选过的', te=m4 - .02); low(cv, t, m4 + .02, '跟外面卖的不一样', col=GOLD)


def bubble(cv, x0, y0, w, s, a, col=(0.95, 0.955, 0.965), sz=None):
    sz = sz or P(52, 52); h = sz * 2.0; box(cv, x0 + h * 1.15, y0, x0 + w, y0 + h, col, a, 22); L = layer(); circle(L, (x0 + h * .5, y0 + h * .5), h * .42, fill=True); fill(cv, L, (0.50, 0.56, 0.66), a); icon(cv, 'person', x0 + h * .5, y0 + h * .5, h * .62, WHITE, a); ink(cv, s, x0 + h * 1.15 + 34, y0 + h * .5, sz, a)
def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c5', '一些口碑很好', '货架上却摆着', '这种零食', '既然外面也有', '很多人在网上', '后来，山姆', '可见，稀释', '东西变得')
    if t < m1: shot(cv, t, 'sams_sz', t0, m1, z=(1.1, 1.2)); low(cv, t, t0 + .3, '有会员发现，不对劲', '2025 年 7 月'); return
    if t < m2: shot(cv, t, 'mk_two', m1, m2); low(cv, t, m1 + .05, '口碑好的商品，不见了'); return
    if t < m3: shot(cv, t, 'sams_bj', m2, m3, z=(1.2, 1.1)); low(cv, t, m2 + .05, '货架上，摆着好丽友派', col=PINK, size=P(76, 84)); return
    if t < m4: shot(cv, t, 'mk_cart', m3, m4); low(cv, t, m3 + .05, '普通超市，就能买到'); return
    if t < m5: r3d(cv, t, 'card', at=am(t, [(m4, 24), (m4 + 1.4, 78), (m5, 100)])); say3(cv, t, m4 + .1, ['外面也有', '为什么还交会员费？'], PINK, size=P(74, 72)); return
    if t < m6:
        deep(cv, t); a = on(t, m5, .2); title(cv, '很多人在网上批评', a, WHITE, P(420, 240), P(70, 72)); tz = WT('c5', '还有人说要退卡') - .1
        for i, (s, ts) in enumerate((('外面都有，还办卡干嘛？', m5 + .2), ('选品没以前用心了', m5 + .65), ('我要退卡！', tz))): q = pop(t, ts); bubble(cv, P(70, 480) + P(0, 0), P(560, 370) + i * P(180, 150), P(930, 960), s, q[1], (1.0, 0.86, 0.83) if i == 2 else (0.95, 0.955, 0.965), P(54, 52))
        source(cv, '评论内容为概括示意', a); return
    if t < m7: r3d(cv, t, 'card', at=am(t, [(m6, 104), (m7 - .3, 168), (m7, 172)])); say3(cv, t, m6 + .1, ['山姆', '下架了好丽友派']); return
    deep(cv, t); a, b = xfade(t, m8); Y1_, Y2_, Y3_ = P(470, 280), P(610, 410), P(930, 660); n = P(7, 9); sx = P(136, 160); tm, tg = WT('c5', '用的人多了') - .1, m8 + .7
    for i in range(n):                                             # 先是人越来越多；再是特别的那一件，变得和旁边的一模一样
        x = CX + (i - (n - 1) / 2) * sx; k = pop(t, m7 + .3 + abs(i - n // 2) * .42); hot = i == n // 2; g_ = ease(lin(t, tg, tg + 1.0)); icon(cv, 'person', x, Y3_, P(108, 130) * max(k[0], .01), mix((0.45, 0.50, 0.60), GOLD, .75) if hot else (0.45, 0.50, 0.60), k[1] * a); icon(cv, 'package_2', x, Y3_, P(108, 130), mix(GOLD, (0.45, 0.50, 0.60), g_) if hot else (0.45, 0.50, 0.60), b)
    label(cv, '稀释，不只是因为', CX, Y1_, P(80, 84), WHITE, a * on(t, m7 + .1), 'sans_black'); label(cv, '用的人多了', CX, Y2_, P(100, 108), GOLD, a * on(t, WT('c5', '用的人多了') - .1), 'sans_black'); label(cv, '东西跟外面一样了', CX, Y1_, P(88, 96), WHITE, b, 'sans_black'); label(cv, '就不值得多付钱', CX, Y2_, P(96, 108), PINK, b * on(t, WT('c5', '客人也就不愿意') - .1), 'sans_black')


def mulrow(cv, y, w1, w2, hh, s1, s2, c, a, k1=1.0, k2=1.0, x0=None, x1=None, sz=None):
    """乘法图：左块宽 = 人数多少，右块高 = 每人多付多少（示意）"""


def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c6', '一个品牌靠身份', '一个是有多少人', '另一个是每个人', '这两个数乘起来', '三道关守住的', '第二个数')
    if t < m1: deep(cv, t); check3(cv, t, on(t, t0, .25), [1, 1, 1], '三道关，合成一笔账', [t0 + .4, t0 + .7, t0 + 1.0]) if False else three(cv, t, on(t, t0, .25), [1, 1, 1], title_='三道关，合成一笔账', size=P(84, 80)); return
    deep(cv, t); a = on(t, m1, .25); title(cv, '靠身份，多赚多少钱？', a, WHITE, P(300, 178), P(74, 74)); k1, k2, k3 = pop(t, m2), pop(t, m3), pop(t, m4 + .1); h = on(t, m5, .5); lift = P(26, 24) * h; g = .30 * on(t, m1 + .4)
    A, B = P([(80, 440, 1000, 640), (80, 770, 1000, 970)], [(110, 330, 830, 560), (1000, 330, 1810, 560)])
    for (x0, y0, x1, y1), k, s, ic, c, up, d in ((A, k1, '有多少人买', 'groups', SKY, 0, .5 * h), (B, k2, '每人多付多少钱', 'payments', GOLD, 0, 0)): card(cv, x0, y0, x1, y1, mix(c, INK, .82), .95 * max(k[1], g) * (1 - d), c, r=26, w=4 + 3 * h * (c is GOLD), glow=(.3 + .5 * h * (c is GOLD)) * k[1]); icon(cv, ic, x0 + 110, (y0 + y1) / 2, P(110, 120), c, max(k[1], g) * (1 - d)); label(cv, s, (x0 + x1) / 2 + 85, (y0 + y1) / 2, P(72, 72), WHITE, k[1] * (1 - d), 'sans_black')
    big(cv, '×', *P((CX, 705), (915, 445)), P(110, 120), k2[1], WHITE); aa, bb = xfade(t, m5) if t > m5 - 1 else (1, 0)
    big(cv, '= 多赚的钱', CX, P(1110, 730), P(110, 110), k3[1] * aa, GOLD, GOLDG, scale=k3[0])
    if bb > 0:
        for i, s in enumerate(QS): w = P(300, 250); x = P(CX, 1405) + (i - 1) * P(320, 268); y = P(1100, 690); r_ = on(t, m5 + .1 + .15 * i); y += (1 - r_) * 40; card(cv, x - w / 2, y - 58, x + w / 2, y + 58, mix(QCOL[i], INK, .72), r_, QCOL[i], r=18, w=4, glow=.3); label(cv, s, x, y, P(54, 48), WHITE, r_, 'sans_black'); garrow(cv, x, y - 66, x, P(985, 580), QCOL[i], r_, 5) if False else None
        label(cv, '三道关，守住的主要是它', P(CX, 1405), P(1245, 820), P(58, 56), GOLD, on(t, m6), 'sans_black')


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c7', '苹果是买的人多', '这两种办法', '二零二五年，爱马仕', '同一年的第四', '全球智能手机', '当然，这些钱')
    if t < m3:
        deep(cv, t); a = on(t, t0, .25); title(cv, '两种办法，都很赚钱' if False else '两种赚法', a, WHITE, P(300, 178), P(76, 74)); base = P([700, 1180], [755, 755]); XS = P([CX, CX], [500, 1420]); q = on(t, m2 + .1)
        for i, (nm, w, h, ts, c, s1, s2) in enumerate((('爱马仕', P(200, 180), P(260, 400), t0 + .3, GOLD, '人少', '每人多付很多'), ('苹果', P(620, 600), P(110, 150), m1, SKY, '人多', '每人多付一些'))):
            k = ease(lin(t, ts, ts + .7)); x, yb = XS[i], base[i]; ww = w * k; hh = h * k
            if k <= .003: continue
            box(cv, x - ww / 2, yb - hh, x + ww / 2, yb, mix(c, INK, .12), a, 14); L = layer(); line(L, (x - P(400, 380), yb + 4), (x + P(400, 380), yb + 4), 4); stroke_layer(cv, L, LINE, a)
            label(cv, nm, 130 if VERT else x, (yb - h / 2 if i == 0 else yb - 235) if VERT else yb - 480, P(68, 72), c, k, 'sans_black', 'l' if VERT else 'c'); label(cv, s1, x, yb + P(56, 58), P(54, 56), WHITE, k, 'sans_black'); xx = x + w / 2 + (30 if i == 0 else 0); (label(cv, s2, xx, yb - h / 2, P(54, 54), WHITE, k, 'sans_black', 'l') if i == 0 else label(cv, s2, x, yb - h - P(54, 54), P(54, 54), WHITE, k, 'sans_black'))
        source(cv, '面积为示意：人数 × 每人多付的钱', a); return
    if t < m4:
        if t < HIT['b41'] - 1.4: shot(cv, t, 'hermes_ginza', m3, HIT['b41'] - 1.4); low(cv, t, m3 + .05, '爱马仕，2025 年'); return
        docs(cv, t, 'hm41', HIT['b41'] - 1.4, m4, HIT['b41'] - .7, ['每 100 欧元收入', '41 欧元是营业利润'], HIT['b41'] - .1, w=P(.80, .62), cx=.32, cap='爱马仕 2025 年注册文件，第 9 页'); return
    if t < m5: shot(cv, t, 'ip17b' if has('ip17b') else 'iphone_back', m4, m5); low(cv, t, m4 + .05, '苹果，2025 年第四季度'); return
    if t < m6:
        deep(cv, t); a = on(t, m5, .2); X, Y, R = P((CX, 760, 260), (560, 555, 225)); k = ease(lin(t, m5 + .2, HIT['six'] + .2)); title(cv, '全球智能手机的销售收入', a, WHITE, P(330, 190), P(68, 68)); L = layer(); circle(L, (X, Y), R, 74); stroke_layer(cv, L, (0.20, 0.23, 0.30), a, glow=0); pts = [(X + R * math.sin(2 * math.pi * .59 * k * j / 80), Y - R * math.cos(2 * math.pi * .59 * k * j / 80)) for j in range(81)]; path(cv, pts, SKY, a, 1.0, 74, 0.15) if k > .01 else None; q = pop(t, HIT['six'] - .05)
        if VERT: big(cv, '近六成', X, Y - 10, 110, q[1], WHITE, scale=q[0]); label(cv, '归了苹果', X, 1160, 84, SKY, q[1], 'sans_black')
        else: big(cv, '近六成', X, Y - 4, 104, q[1], WHITE, scale=q[0]); label(cv, '归了苹果', 1330, 520, 110, SKY, q[1], 'sans_black')
        source(cv, '2025 年第四季度，Counterpoint 数据', a); return
    shot(cv, t, 'ip17a' if has('ip17a') else 'ap_2', m6, t1, z=(1.08, 1.0)); low(cv, t, m6 + .05, '并不全靠身份', '当然，这些钱')


# ── 06 茅台 ──
def s_m1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('m1', '贵州茅台', '先说结论', '而且很深', '只是在二零二五', '我们一关一关')
    if t < m1: shot(cv, t, 'mt_town', t0, m1); low(cv, t, t0 + .3, '拿一家公司，检验一下'); return
    if t < m2: shot(cv, t, 'moutai_bottle', m1, m2, z=(1.0, 1.06)); low(cv, t, m1 + .05, '贵州茅台', col=GOLD, size=P(110, 120)); return
    if t < m5: r3d(cv, t, 'bottle', at=am(t, [(m2, 0), (m4, 82), (m4 + 1.2, 142), (m5, 160)])); say3(cv, t, HIT['yes'] - .1, ['有身份护城河', '而且很深'], te=m4 - .02); say3(cv, t, m4 + .05, ['2025 年', '变窄了不少'], PINK); return
    deep(cv, t); three(cv, t, on(t, m5, .2), [0, 0, 0], title_='一关一关，看茅台', size=P(84, 80))


def okq(cv, t, i, ts, t1):
    """这一关过了：三张卡，前面打勾"""
    deep(cv, t); check3(cv, t, on(t, ts - .3, .2), [1.0 if j <= i else 0.0 for j in range(3)], '这一关，过了', [-9 if j < i else ts + .1 if j == i else 1e9 for j in range(3)])
def s_m2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('m2', '宴席上摆出', '不用问价钱', '也知道主人', '这一关')
    if t < m1: shot(cv, t, 'moutai_bottle', t0, m1, z=(1.08, 1.0)); low(cv, t, t0 + .3, '第一关：认得出'); return
    if t < m3: cut(cv, t, [(m1, 'banquet', {}), (m2, 'mt_bot2', dict(z=(1.0, 1.08)))], m3); low(cv, t, m1 + .05, '宴席上，摆出一瓶飞天', te=m2 - .02); low(cv, t, m2 + .05, '不用问，就知道不便宜'); return
    if t < m4: r3d(cv, t, 'bottle', at=am(t, [(m3, 8), (m4, 62)])); say3(cv, t, m3 + .05, ['主人', '很看重这顿饭']); return
    okq(cv, t, 0, m4 + .3, t1)


def s_m3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('m3', '一瓶茅台从投料', '更难仿的', '别的酒厂也能', '但是摆上酒桌', '很难有同样', '这一关，茅台')
    if t < m1: shot(cv, t, 'mt_town', t0, m1, z=(1.12, 1.18)); low(cv, t, t0 + .2, '第二关：仿不了'); return
    if t < m2:
        ts = WT('m3', '至少要五年') - .1; k = pick('jiao3', 'jiao')
        if t < ts: shot(cv, t, k, m1, ts); low(cv, t, m1 + .1, '从投料，到出厂', te=ts - .02); return
        deep(cv, t); a = on(t, ts, .2); X0, X1, Y = P(90, 240), P(990, 1680), P(760, 500); n = lin(t, ts, ts + 1.6) * 5; w = (X1 - X0) / 5; title(cv, '至少要五年', a, GOLD, P(520, 280), P(100, 100))
        for i in range(5): q = clamp(n - i); box(cv, X0 + i * w + 6, Y - 60, X0 + (i + 1) * w - 6, Y + 60, (0.14, 0.16, 0.20), a, 16); q > .05 and box(cv, X0 + i * w + 6, Y - 60, X0 + i * w + 6 + (w - 12) * q, Y + 60, mix(GOLD, INK, .10), a, 16); label(cv, '第 %d 年' % (i + 1), X0 + (i + .5) * w, Y, P(44, 56), INK if q > .6 else MUTE, a, 'sans_black', shadow=0)
        label(cv, '别人想仿，也快不了', CX, P(940, 660), P(70, 74), WHITE, on(t, WT('m3', '别人想仿') - .1), 'sans_black'); return
    if t < m3: shot(cv, t, 'mt_auct', m2, m3); low(cv, t, m2 + .05, '更难仿的，是名气', col=GOLD); return
    if t < m6: cut(cv, t, [(m3, 'jiao', {}), (m4, 'hdl_tab', {})], m6); low(cv, t, m3 + .05, '好喝的酱香酒，别家也有', te=m4 - .02, size=P(76, 84)); low(cv, t, m4 + .05, '摆上桌，面子不一样'); return
    okq(cv, t, 1, m6 + .4, t1)


def s_m4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('m4', '也就是买得到', '从二零二六年一月', '买茅台的机会', '官方零售价却还'); 
    if t < m1: deep(cv, t); three(cv, t, on(t, t0, .2), [1, 1, on(t, t0 + .7, .4)], title_='第三关：稀释不了', size=P(52, 60)); return
    if t < m2: shot(cv, t, 'nj_street', m1, m2); low(cv, t, m1 + .05, '买到的人多了，价格呢？'); return
    if t < m4:
        deep(cv, t); a = on(t, m2, .25); X, Y, h_ = P(CX, 560), P(745, 510), P(800, 760); x0, y0, x1, y1, s = phone(cv, X, Y, h_, a, (0.985, 0.975, 0.955)); cx = (x0 + x1) / 2; ink(cv, 'i 茅台', cx, y0 + 90 * s, int(56 * s), a, (0.66, 0.13, 0.10), 'c', 'sans_black'); box(cv, x0 + 40 * s, y0 + 150 * s, x1 - 40 * s, y0 + 560 * s, (0.93, 0.90, 0.84), a, 22 * s); im = load_img('moutai_bottle.jpg', 900); ih, iw = im.shape[:2]; cw = int(iw * .62); panel(cv, 'moutai_bottle', t, x0 + 60 * s, y0 + 168 * s, x1 - 60 * s, y0 + 542 * s, a, m2, m4, edge=None, r=14); ink(cv, '飞天茅台 500ml', x0 + 44 * s, y0 + 610 * s, int(38 * s), a); ink(cv, '官方零售价', x0 + 44 * s, y0 + 672 * s, int(32 * s), a, (0.45, 0.47, 0.52)); ink(cv, '1499 元', x0 + 44 * s, y0 + 736 * s, int(58 * s), a, (0.80, 0.18, 0.12), 'l', 'sans_black'); box(cv, x0 + 40 * s, y0 + 806 * s, x1 - 40 * s, y0 + 902 * s, (0.76, 0.16, 0.12), a, 46 * s); ink(cv, '立即抢购', cx, y0 + 853 * s, int(42 * s), a, (1, 1, 1), 'c', 'sans_black'); tapdot(cv, cx + 60 * s, y0 + 856 * s, t, WT('m4', '抢购') + .2, GOLD)
        lb = lambda s1, s2, ts, te=None: (label(cv, s1, P(CX, 1330), P(278, 440), P(60, 76), WHITE, fade(t, ts, te or 1e9, .3, .2), 'sans_black'), label(cv, s2, P(CX, 1330), P(1240, 570), P(62, 84), GOLD, fade(t, ts, te or 1e9, .3, .2), 'sans_black'))
        lb('2026 年 1 月起', '普通人也能抢', m2 + .1, m3 - .02); lb('买到的机会', '比以前多了', m3 + .05); source(cv, '手机画面为示意', a); return
    deep(cv, t); a = on(t, m4, .2); title(cv, '官方零售价，涨了两次', a, WHITE, P(320, 180), P(74, 74)); k1, km, k2 = pop(t, HIT['p1499'] - .05), pop(t, (HIT['p1499'] + HIT['p1639']) / 2), pop(t, HIT['p1639'] - .05); xs, yb = P((230, 540, 850), (480, 960, 1440)), P(1130, 800); w = P(270, 400)
    for x, k, n, h, c in zip(xs, (k1, km, k2), ('1499', '1539', '1639'), P((330, 410, 610), (220, 275, 400)), ((0.52, 0.57, 0.66), (0.72, 0.62, 0.44), GOLD)): hh = h * ease(k[1]); box(cv, x - w / 2, yb - h, x + w / 2, yb, mix(c, INK, .55), .28 * on(t, m4 + .3) * (1 - k[1]), 14); hh > 8 and box(cv, x - w / 2, yb - hh, x + w / 2, yb, mix(c, INK, .15), a, 14); big(cv, n, x, yb - hh - P(58, 62), P(92, 104), k[1], c)
    label(cv, '元 / 瓶', CX, yb + P(70, 60), P(46, 46), MUTE, k1[1], 'sans_black'); source(cv, '柱子高低为示意，不按比例', a)


def s_m5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('m5', '可以看批发价', '也就是酒商', '因为按官方', '二零二六年十二月', '比一千六百三十九', '这说明', '这一关，茅台')
    if t < m1: shot(cv, t, 'calc1', t0, m1); low(cv, t, t0 + .2, '涨价以后，市场认不认？'); return
    if t < m4:
        deep(cv, t); a = on(t, m1, .2); B = P([(80, 400, 1000, 690), (80, 780, 1000, 1070)], [(110, 270, 910, 600), (1010, 270, 1810, 600)]); q1, q2 = on(t, m3 - .2) if False else on(t, m1 + .1), on(t, m1 + .25); hi = on(t, WT('m5', '批发价反而') - .1); title(cv, '两个价格', a, WHITE, P(290, 176), P(72, 72))
        for (x0, y0, x1, y1), q, s1, s2, c, sub in ((B[0], q1, '官方零售价', '公司定的，不一定抢得到', SKY, on(t, m3)), (B[1], q2, '批发价', '酒商之间，随行就市', GOLD, on(t, m2))): card(cv, x0, y0, x1, y1, mix(c, INK, .84), .95 * q, c, r=26, w=4, glow=.25 + .4 * hi * (c is GOLD)); label(cv, s1, (x0 + x1) / 2, y0 + (y1 - y0) * .36, P(84, 84), WHITE, q, 'sans_black'); label(cv, s2, (x0 + x1) / 2, y0 + (y1 - y0) * .72, P(52, 50), c, sub * q, 'sans_black')
        label(cv, '批发价，反而可能更高', CX, P(1190, 740), P(68, 76), GOLD, hi, 'sans_black'); return
    if t < m6:
        deep(cv, t); a = on(t, m4, .2); k1, k2 = pop(t, HIT['p1700'] - .05), pop(t, m4 + .35); x0, x1 = P(90, 260), P(990, 1660); Y = lambda v: P(900, 640) - (v - 1639) / 61 * P(330, 230); title(cv, '2026 年 12 月中旬', a, WHITE, P(300, 178), P(66, 66))
        for v, n, s, c, k in ((1700, '1700', '批发价（约）', GOLD, k1), (1639, '1639', '官方零售价', SKY, k2)): y = Y(v); L = layer(); line(L, (x0, y), (x0 + (x1 - x0) * k[1], y), 8); stroke_layer(cv, L, c, a, glow=.4); up = v == 1700; yy = y - P(68, 70) if up else y + P(70, 72); big(cv, n, x0, yy, P(104, 112), k[1], c, anchor='l'); label(cv, s, x1, yy + 8, P(56, 60), WHITE, k[1], 'sans_black', 'r')
        q = on(t, m5 + .6); L = layer(); rect(L, x0, Y(1700) + 6, x1, Y(1639) - 6); fill(cv, L, GOLD, .20 * q); label(cv, '市场愿意多付', CX, (Y(1700) + Y(1639)) / 2, P(76, 80), GOLD, q, 'sans_black'); return
    if t < m7: shot(cv, t, 'mt_auct', m6, m7, z=(1.1, 1.0)); low(cv, t, m6 + .05, '仍然愿意，多付钱'); return
    okq(cv, t, 2, m7 + .4, t1)


PH = [(0, 2220), (.10, 2230), (.22, 2180), (.34, 2120), (.44, 1980), (.52, 1860), (.62, 1830), (.72, 1760), (.82, 1660), (.90, 1580), (1.0, 1485)]
def pf(u): return float(np.interp(u, [p[0] for p in PH], [p[1] for p in PH]))
def s_m6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('m6', '为什么说它', '一个重要的原因', '而这一年', '二零二五年五月', '再加上经济', '飞天茅台的批发价', '比当时的官方', '这一年，茅台的', '这在它上市'); m5 += .5          # 「不上酒」多停一会儿再切
    if t < m2: r3d(cv, t, 'bottle', at=am(t, [(t0, 60), (m1, 84), (m1 + 1.6, 142), (m2, 170)])); say3(cv, t, m1 + .3, ['2025 年', '为什么变窄了？'], PINK); return
    if t < m4: cut(cv, t, [(m2, 'banquet', dict(z=(1.1, 1.0))), (WT('m6', '请客和送礼') - .1, 'mt_auct', dict(z=(1.35, 1.25), c0=(.5, .22))), (m3, 'mt_bot2', dict(z=(1.15, 1.05)))], m4); low(cv, t, m2 + .1, '请客、送礼', '茅台，最常用的场合', te=m3 - .02); low(cv, t, m3 + .05, '这样的场合，变少了', col=PINK); return
    if t < m5: docs(cv, t, 'gov', m4, m5, HIT['rule'] - .9, ['公务接待的工作餐', '不上酒'], HIT['rule'] - .1, w=P(.62, .82), cx=P(.60, .5), cap='《党政机关厉行节约反对浪费条例》，2025 年 5 月修订 · 中国政府网'); label(cv, '2025 年 5 月，规定修订了', CX, P(1180, 790), P(70, 78), WHITE, on(t, m4 + .2) * (1 - on(t, HIT['rule'] - .5, .25)), 'sans_black'); return
    if t < m6: shot(cv, t, 'mt_vendor', m5, m6, z=(1.0, 1.1)); low(cv, t, m5 + .05, '还有经济环境、市场供货', size=P(76, 84)); return
    if t < m8:
        deep(cv, t); a = on(t, m6, .2); x0, x1 = P(130, 320), P(960, 1500); y = lambda v: P(1090, 770) - (v - 1350) / 950 * P(640, 440); title(cv, '飞天茅台批发价，2025 年', a, WHITE, P(290, 176), P(66, 66)); u = lin(t, HIT['p2200'] - .1, HIT['p1500'] + .2); L = layer(); line(L, (x0, y(1350)), (x1, y(1350)), 4); stroke_layer(cv, L, LINE, a); N = 80; path(cv, [(x0 + (x1 - x0) * u * j / N, y(pf(u * j / N))) for j in range(N + 1)], GOLD if u < .95 else mix(GOLD, RED, lin(u, .95, 1)), a, 1.0, 10) if u > .01 else None
        k1, k2, k3 = pop(t, HIT['p2200'] - .05), pop(t, HIT['p1500'] - .05), on(t, m6 + .35); L = layer(); circle(L, (x0, y(pf(0))), 13, fill=True); stroke_layer(cv, L, GOLD, on(t, m6 + .7) * (1 - .9 * (u > .03)), glow=.5); big(cv, '2200', x0 + P(120, 140), y(2230) - P(70, 72), P(92, 96), k1[1], GOLD); label(cv, '年初', x0 + 40, y(1350) + P(48, 46), P(44, 44), MUTE, a, 'sans_black'); label(cv, '12 月', x1 - 20, y(1350) + P(48, 46), P(44, 44), MUTE, a, 'sans_black'); vline = y(1499); path(cv, [(x0, vline), (x1, vline)], SKY, a * k3, 1.0, 5 + 3 * on(t, m7), 0.1 + .3 * on(t, m7), dash=14); label(cv, '官方指导价 1499', x0 + P(10, 10), vline - P(44, 44), P(48, 50) * (1 + .12 * on(t, m7)), SKY, k3, 'sans_black', 'l'); label(cv, '跌破 1500', P(780, 1500), P(y(1500) - 345, y(1500) - 200), P(70, 80), RED, k2[1], 'sans_black'); source(cv, '批发价据公开报价整理，曲线为走势示意', a); return
    deep(cv, t); a = on(t, m8, .2); title(cv, '这一年，茅台的', a, WHITE, P(380, 220), P(72, 72))
    for i, s in enumerate(('收入', '净利润')): x = P(300 + 480 * i, 620 + 680 * i); k = pop(t, m8 + .3 + .35 * i); y = P(660, 440); label(cv, s, x, y, P(92, 100), WHITE, k[1], 'sans_black'); icon(cv, 'trending_down', x, y + P(160, 160), P(170, 170) * k[0], RED, k[1], glow=.4)
    label(cv, '上市以来，第一次', CX, P(1080, 770), P(86, 90), PINK, on(t, HIT['first'] - .1), 'sans_black')


def s_m7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('m7', '三道关它都过', '那么，这条护城河', '比二零二五年年底', '但是还没有恢复', '以后想知道')
    if t < m2: deep(cv, t); check3(cv, t, on(t, t0, .2), [1, 1, 1], '有没有身份护城河？', [m1 + .1, m1 + .35, m1 + .6]); return
    if t < m5:
        deep(cv, t); a = on(t, m2, .2); title(cv, '现在，是宽还是窄？', a, WHITE, P(320, 190), P(76, 76)); D = (('2025 年初', 1.0, m2 + .4, MUTE), ('2025 年底', .30, m2 + .7, PINK), ('现在', .52, m3 + .1, GOLD)); x0, x1 = P(80, 640), P(1000, 1560)
        for i, (s, v, ts, c) in enumerate(D): k = ease(lin(t, ts, ts + .7)); y = P(560 + 215 * i, 360 + 165 * i); label(cv, s, x0 - (0 if VERT else 60), y, P(56, 60), WHITE, on(t, ts), 'sans_black', 'l' if VERT else 'r'); yy = y + P(74, 0); hh = P(66, 90); box(cv, x0 + P(20, 0), yy - hh / 2, x0 + P(20, 0) + (x1 - x0 - 20) * v * k, yy + hh / 2, mix(c, INK, .15), k, 14)
        label(cv, '稳了一些，还没恢复', CX, P(1210, 830), P(74, 70), GOLD, on(t, m4), 'sans_black'); source(cv, '长短为示意', a); return
    if t < HIT['watch'] - 1.2: shot(cv, t, 'moutai_bottle', m5, HIT['watch'] - 1.2, z=(1.06, 1.0)); low(cv, t, m5 + .1, '变宽，还是变窄？', '以后，怎么看'); return
    deep(cv, t); ts = HIT['watch'] - 1.2; a = on(t, ts, .2); y1, y2 = P(640, 420), P(900, 620); x0, x1 = P(90, 260), P(990, 1660); w = 14 * math.sin(t * 2.2)
    for y, s, c in ((y1 + w, '批发价', GOLD), (y2, '官方零售价', SKY)): L = layer(); line(L, (x0, y), (x1, y), 8); stroke_layer(cv, L, c, a, glow=.4); label(cv, s, x0, y - P(60, 58) if c is GOLD else y + P(62, 58), P(68, 68), c, a, 'sans_black', 'l')
    L = layer(); rect(L, x0, y1 + w + 6, x1, y2 - 6); fill(cv, L, GOLD, .16 * a); label(cv, '这一段，要一直在', CX, (y1 + y2) / 2, P(76, 78), WHITE, on(t, HIT['watch'] - .2), 'sans_black')
