# 第 01 期分镜 · 03 认得出（a1–a4）+ 04 仿不了（b1–b5）
def rrpath(cv, x0, y0, x1, y1, r, col, a, w=3): L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=w, r=r); stroke_layer(cv, L, col, a, glow=.2)


def backphone(cv, x, y, h, col, a=1.0, glow=0.0):
    """手机背面（自绘，不带任何标志）：圆角机身 + 三枚镜头"""
    if a <= .003: return
    w = h * .49; r = h * .075
    if glow > .01: L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=r); cv += cv2.GaussianBlur(L, (0, 0), h * .10)[..., None] * np.asarray(col, np.float32) * .55 * glow * a
    box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(col, WHITE, .10), a, r); box(cv, x - w / 2 + 3, y - h / 2 + 3, x + w / 2 - 3, y + h / 2 - 3, col, a, r - 3); box(cv, x - w * .43, y - h * .46, x + w * .43, y - h * .235, mix(col, (0, 0, 0), .16), a, r * .8)
    for dx, dy in ((-.27, -.405), (-.27, -.290), (-.05, -.348)): L = layer(); circle(L, (x + dx * w, y + dy * h), h * .047, fill=True); fill(cv, L, (0.07, 0.075, 0.09), a); L = layer(); circle(L, (x + dx * w, y + dy * h), h * .030, fill=True); fill(cv, L, (0.16, 0.18, 0.24), a)
    L = layer(); circle(L, (x + .29 * w, y - .39 * h), h * .017, fill=True); fill(cv, L, (0.95, 0.92, 0.82), a)


# ── 03 认得出 ──
def s_a1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a1', '既然钱是', '东西就得让人', '还得让人看得懂', '如果放在', '东西再贵')
    if t < m1: ask(cv, t, 0, on(t, t0, .25), HIT['gate_a1'] - .1); return
    r3d(cv, t, 'sweep', at=am(t, [(m1, 0), (m2, 6), (m3, 58), (m4, 88), (m4 + 2.2, 156), (t1, 222)])); S3 = (lambda ts, l, c=GOLD, te=None: say3(cv, t, ts, l, c, te)) if VERT else (lambda ts, l, c=GOLD, te=None: say(cv, t, ts, l, c, te, top=True))
    S3(m2 + .1, ['要让人看得见'], GOLD, m3 - .02); S3(m3 + .05, ['还要看得懂'], GOLD, m4 - .02); S3(m5 - .3, ['灯照不到的地方', '再贵也没人知道'], WHITE)


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a2', '一张好床垫', '但是它放在', '所以很少有人', '手机就不一样', '你用的是哪一款')
    if t < m1: shot(cv, t, 'news_paper', t0, m1); low(cv, t, t0 + .3, '比如，床垫'); return
    if t < m2:
        deep(cv, t); a = on(t, m1, .2); yb, X, hx = P(960, 640), P((300, 780), (620, 1300)), P(330, 300); title(cv, '一张好床垫，可能更贵', a, WHITE, P(420, 230), P(72, 76)); k1, k2 = pop(t, m1 + .2), pop(t, WT('a2', '一部手机') - .1)
        w, h = P(400, 470), P(110, 120); y = yb - h
        if k1[1] > .003: box(cv, X[0] - w / 2, y, X[0] + w / 2, yb, (0.90, 0.88, 0.84), k1[1], 26); box(cv, X[0] - w / 2, y + h * .42, X[0] + w / 2, y + h * .54, (0.66, 0.70, 0.80), k1[1], 4); [box(cv, X[0] - w / 2 + 22 + j * (w - 60) / 6, y + 10, X[0] - w / 2 + 40 + j * (w - 60) / 6, y + 20, (0.74, 0.74, 0.76), k1[1], 5) for j in range(7)]
        backphone(cv, X[1], yb - P(125, 130), P(250, 260), (0.30, 0.33, 0.40), k2[1]); [label(cv, s, x, yb + P(76, 76), P(58, 60), WHITE, k[1], 'sans_black') for s, x, k in (('床垫', X[0], k1), ('手机', X[1], k2))]; big(cv, '>', (X[0] + X[1]) / 2 + P(28, 0), yb - 80, P(120, 130), k2[1], GOLD); return
    if t < m4: cut(cv, t, [(m2, 'fam_bed', {}), (m3, 'dd_mir' if False else 'news_paper', dict(off=5.0))], m4); low(cv, t, m2 + .05, '放在卧室，客人看不见', te=m3 - .02); low(cv, t, m3 + .05, '很少有人为了面子买它'); return
    if t < m5: cut(cv, t, [(m4, 'typing_phone', {}), (WT('a2', '每天都拿') - .1, 'phone_boy', {})], m5); low(cv, t, m4 + .05, '手机，每天拿在手上', col=GOLD); return
    shot(cv, t, 'ph_woman', m5, t1); low(cv, t, m5 + .1, '哪一款，旁边的人看得出')


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a3', '二零二五年秋天', '网友把这个', '它为什么', '原因之一'); m5 = WT('a3', '别人一看') - .1
    if t < m1: shot(cv, t, 'iphone_line', t0, m1); low(cv, t, t0 + .3, '比如，手机的颜色'); return
    if t < m2: shot(cv, t, 'iphone_orange', m1, m2, z=(1.0, 1.08), c0=P((.5, .35), (.5, .22))); low(cv, t, m1 + .1, '橙色的 iPhone Pro', '2025 年秋天'); return
    if t < m3:
        deep(cv, t); a = on(t, m2, .2); B = P([(60, 300, 1020, 760), (60, 800, 1020, 1240)], [(110, 170, 930, 710), (990, 170, 1810, 710)]); panel(cv, 'iphone_back', t, *B[0], a, m2, m3, edge=ORANGE, r=24, c=(.5, .30)); panel(cv, 'hm_ostrich', t, *B[1], on(t, m2 + .4), m2, m3, edge=ORANGE, r=24, c=(.5, .45)); q = pop(t, WT('a3', '爱马仕橙') - .1); x, y = P((CX, 1290), (CX, 480)); (big(cv, '网友叫它“爱马仕橙”', CX, 1295, 72, q[1], ORANGE) if VERT else big(cv, '网友叫它“爱马仕橙”', CX, 795, 92, q[1], ORANGE)); return
    if t < m4: shot(cv, t, 'ip17a' if has('ip17a') else 'ap_2', m3, m4); low(cv, t, m3 + .05, '为什么这么火？'); return
    deep(cv, t); a = on(t, m4, .2); n, sx, sy, h_ = P(4, 7), P(230, 230), P(300, 310), P(262, 270); rows = P(3, 2); x0 = CX - (n - 1) * sx / 2; y0 = P(500, 300); G = [(0.24, 0.26, 0.31), (0.55, 0.57, 0.61), (0.18, 0.20, 0.25), (0.42, 0.46, 0.55), (0.70, 0.70, 0.68)]; hot = P(6, 10); q = on(t, HIT['easy'] - .1)
    title(cv, '太好认了', a, WHITE, P(275, 122) + P(0, 20), P(72, 56)) if VERT else None
    for i in range(n * rows): r_, c = divmod(i, n); x, y = x0 + c * sx, y0 + r_ * sy; o = i == hot; backphone(cv, x, y, h_ * (1 + .05 * q * o), (0.95, 0.47, 0.17) if o else mix(G[(i * 3 + r_) % 5], INK, .35 * q), a * (1 if o else 1 - .35 * q), glow=q * o)
    if VERT: low(cv, t, m5, '一看就知道：是新款', None, col=ORANGE, y=1296) if False else label(cv, '一看就知道：是新款', CX, 1310, 74, ORANGE, on(t, m5), 'sans_black')
    else: label(cv, '一看就知道：是新款', CX, 818, 66, ORANGE, on(t, m5), 'sans_black')


def s_a4(cv, t, t0, t1):
    m1, m2, m3 = M('a4', '首先是因为', '并不是为了', '不过，也确实')
    if t < m2: cut(cv, t, [(t0, 'ph_woman' if not VERT and False else 'shibuya', dict(off=12.3)), (m1, 'iphone1_b', {})], m2); low(cv, t, m1 + .05, '首先，是因为好用', '很多人买 iPhone'); return
    deep(cv, t); a = on(t, m2, .25); title(cv, '买一部手机的钱，买了什么？', a, WHITE, P(420, 250), P(66, 72)); X0, X1, Y, h = P(80, 260), P(1000, 1660), P(780, 520), P(170, 150); g = ease(lin(t, m2 + .1, m2 + 1.0)); q = on(t, m3 + .2); x = X0
    for s, u, c in (('好用', .56, SKY), ('习惯', .28, TEAL), ('面子', .16, GOLD)):
        w = (X1 - X0) * u * g; hot = s == '面子'; dy = -P(24, 22) * q if hot else 0
        if w > 8: box(cv, x + 4, Y - h / 2 + dy, x + w - 4, Y + h / 2 + dy, mix(c, INK, 0 if hot else .20 + .30 * q), a, 16); label(cv, s, x + w / 2, Y + dy, P(62, 66) if not hot else P(54, 62), INK if hot else WHITE, a * on(g, .75, .2), 'sans_black', shadow=0)
        x += w
    label(cv, '为了让别人看见', X0 + (X1 - X0) * P(.70, .88), Y + P(180, 170), P(62, 64), GOLD, q, 'sans_black'); source(cv, '比例仅为示意，不代表实际数字', a)


# ── 04 仿不了 ──
def s_b1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b1', '如果谁都能', '所以还有第二关', '菠萝就输', '它当年卖得贵', '等到商人们', '它的价格')
    if t < m1: shot(cv, t, 'walk_n', t0, m1); low(cv, t, t0 + .3, '认得出，还不够'); return
    if t < m2: shot(cv, t, 'bot_line', m1, m2); low(cv, t, m1 + .05, '谁都能做，就卖不贵'); return
    if t < m3: ask(cv, t, 1, on(t, m2, .25), HIT['gate_b1'] - .1); return
    if t < m4: r3d(cv, t, 'pine', at=am(t, [(m3, 0), (m4, 60)])); q = pop(t, HIT['lost'] - .1); say3(cv, t, m3 + .1, ['菠萝', '输在这一关'], PINK); return
    if t < m5: shot(cv, t, 'dunm', m4, m5, z=(1.10, 1.02)); low(cv, t, m4 + .1, '因为，在英国很难种', '当年卖得贵'); return
    if t < m6: shot(cv, t, 'af_load', m5, m6, off=5.4); low(cv, t, m5 + .1, '等到成批地运进来'); return
    r3d(cv, t, 'flood', at=am(t, [(m6, 40), (t1, 150)]), snap=True, clr=P((200, 300), (252, 350, on(t, m6 - .1)))); (say3 if VERT else lambda *z: say(*z, top=True))(cv, t, m6 + .1, ['价格', '就掉下去了'], PINK)


def pcol(k): return mix(GRN, RED, k)
def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('b2', '就是把', '泡泡玛特', '二零二五年六月', '一个一米三', '那时候，', '黄牛又大量', '热门款的二手价越炒', '到了六月十八日', '据媒体统计')
    if t < m1: shot(cv, t, 'think', t0, m1); low(cv, t, t0 + .3, '很容易看走眼的地方', '第二关'); return
    if t < m2: deep(cv, t); neq(cv, t, '暂时买不到', '别人仿不了', m1 + .1, WT('b2', '当成') - .1, WT('b2', '别人仿不了') - .1, sz=P(128, 118)); return
    if t < m3: shot(cv, t, 'v_store', m2, m3); low(cv, t, m2 + .1, '拉布布 Labubu', '泡泡玛特'); return
    if t < m5: cut(cv, t, [(m3, 'v_hkl', {}), (m4, 'v_lab', {})], m5); low(cv, t, m3 + .05, '北京，一场拍卖会', '2025 年 6 月', te=m4 - .02); q = pop(t, HIT['b108'] - .05); nlab(cv, '1.3 米高的 Labubu，拍出', q[1]); num(cv, NX, NY, '108', '万元', q[1], NS, anchor='l'); return
    if t < m7: cut(cv, t, [(m5, 'v_shop', {}), (m6, 'v_box', {})], m7); low(cv, t, m5 + .05, '工厂，来不及做', te=m6 - .02); low(cv, t, m6 + .05, '黄牛，大量囤货'); return
    deep(cv, t); a = on(t, m7, .2); x0, x1, yb, h = P(110, 300), P(980, 1400), P(1090, 760), P(560, 480); title(cv, '热门款的二手价', a, WHITE, P(300, 176), P(70, 68)); L = layer(); line(L, (x0, yb), (x1, yb), 4); stroke_layer(cv, L, LINE, a)
    up = lin(t, m7 + .1, m8 - .3); dn = ease(lin(t, HIT['half2'] - .55, HIT['half2'] + .15)); xs = lambda u: x0 + (x1 - x0) * u; f = lambda u: yb - h * (.18 + .74 * (u / .72) ** 2.1) if u <= .72 else yb - h * (.92 - .52 * ease((u - .72) / .10) - .03 * max(0, (u - .82) / .18))
    N = 60; e = .72 * up if dn <= 0 else .72 + .28 * dn; pts = [(xs(e * i / N), f(e * i / N)) for i in range(N + 1)]; path(cv, [p for p in pts if p[0] <= xs(.72) + 1] or pts[:2], GOLD, a, 1.0, 9)
    if dn > 0: path(cv, [(xs(.72), f(.72))] + [p for p in pts if p[0] > xs(.72)], RED, a, 1.0, 10)
    q = on(t, m8 + .1); x = xs(.72); vline_dash(cv, x, yb - h * 1.02, yb, a * q); label(cv, '6 月 18 日，各渠道补货', x - P(0, 0), yb + P(62, 58), P(48, 50), WHITE, q, 'sans_black'); k = pop(t, HIT['half2'] - .05)
    for i in range(8):                                             # 一箱一箱的货补进来
        b_ = pop(t, m8 + .55 + i * .42); r_, c_ = divmod(i, P(8, 4)); b_[1] > .003 and icon(cv, 'package_2', P(155 + c_ * 110, 1500 + c_ * 84), P(1255, 640 + r_ * 88) - 26 * (1 - b_[1]), P(92, 80) * b_[0], (0.86, 0.66, 0.42), b_[1])
    big(cv, '一天跌掉', P(330, 1625), P(500, 380), P(60, 62), k[1], WHITE); big(cv, '一半以上', P(330, 1625), P(600, 480), P(92, 96), k[1], RED); source(cv, '走势为示意；跌幅据媒体统计', a)


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b3', '因为之前的高价', '而缺货的问题', '所以，靠缺货', '算不上')
    if t < m1: shot(cv, t, 'nyc_store', t0, m1); low(cv, t, t0 + .2, '为什么，跌得这么快？'); return
    if t < m2: shot(cv, t, 'no_labubu', m1, m2, z=P((1.0, 1.05), (1.02, 1.10)), c0=P((.76, .55), (.5, .5))); low(cv, t, m1 + .05, '高价，是缺货造成的'); return
    if t < m3: cut(cv, t, [(m2, 'fc_many', {}), (WT('b3', '工厂多生产') - .1, 'fc_top', {})], m3); low(cv, t, m2 + .05, '工厂多做一些，就不缺了'); return
    deep(cv, t); neq(cv, t, '缺货', '护城河', m3 + .1, HIT['nomoat'] - .1, HIT['nomoat'] + .15)


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b4', '但情况不一样', '这些包要靠', '培训一个', '想多做一些', '不是说增加')
    if t < m2: cut(cv, t, [(t0, 'hm_ny', {}), (m1, 'birkin_croc', dict(c0=(.5, .3), z=(1.2, 1.3)))], m2); low(cv, t, t0 + .25, '爱马仕，也经常缺货', te=m1 - .02); low(cv, t, m1 + .05, '但情况不一样', col=GOLD); return
    if t < m3: cut(cv, t, [(m2, 'cut_cloth', {}), (m2 + (m3 - m2) * .5, 'sew', {})], m3); low(cv, t, m2 + .05, '一个一个，靠工匠做', '（示意）') ; return
    deep(cv, t); a = on(t, m3, .2); u = lin(t, HIT['m18'] - .9, HIT['m18'] + .1); x0, y0, dx, dy, s = P(150, 420), P(560, 350), P(156, 216), P(170, 150), P(112, 104); cols = P(6, 6); title(cv, '培训一个新工匠', a, WHITE, P(300, 180), P(72, 70))
    for i in range(18): r_, c = divmod(i, cols); k = clamp(u * 18 - i); x, y = x0 + c * dx, y0 + r_ * dy; box(cv, x - s / 2, y - s / 2, x + s / 2, y + s / 2, mix((0.12, 0.135, 0.17), GOLD, k), a, 16); label(cv, str(i + 1), x, y, P(46, 46), mix(MUTE, INK, k), a, 'sans_black', shadow=0)
    q = pop(t, HIT['m18']); a2 = xfade(t, m5)[0]; big(cv, '要十八个月', CX, P(1130, 795), P(96, 88), q[1] * a2, GOLD, GOLDG); label(cv, '不是说增加，就能增加的', CX, P(1130, 795), P(74, 76), WHITE, xfade(t, m5)[1], 'sans_black')


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b5', '确实有', '但是假货只能', '别的公司就算', '也买不来', '将近一百九十年', '这才是最难')
    if t < m2: shot(cv, t, 'market1', t0, m2); low(cv, t, t0 + .3, '假包那么多，不怕吗？', te=m1 - .02); low(cv, t, m1 + .02, '假包，确实有'); return
    if t < m5:
        deep(cv, t); a = on(t, m2, .2); title(cv, '别人能仿走什么？', a, WHITE, P(330, 190), P(76, 74)); y0, g, h, x0, x1 = P(540, 330), P(230, 175), P(180, 142), P(70, 380), P(1010, 1540)
        for i, (s, ts, r_, c, t2) in enumerate((('样子', m2 + .1, '能仿', MUTE, WT('b5', '它的样子') - .1), ('手艺', m3 + .1, '能慢慢学', SKY, WT('b5', '同样好的工匠') - .1), ('名声', m4 + .1, '买不来', GOLD, m4 + .5))): k = on(t, ts); y = y0 + i * g; card(cv, x0, y - h / 2, x1, y + h / 2, mix(c, INK, .84), .92 * k, c, r=24, w=3, glow=.5 if i == 2 else .1); label(cv, s, x0 + 50, y, P(76, 74), WHITE, k, 'sans_black', 'l'); q = on(t, t2); label(cv, r_, x1 - 50, y, P(66, 66), c, q, 'sans_black', 'r')
        return
    cut(cv, t, [(m5, 'hm_georgev', dict(c0=(.5, .5), z=(1.1, 1.2))), (m6, 'hermes_ginza', dict(z=(1.1, 1.0)))], t1); q = pop(t, m5 + .1); q = (q[0], q[1] * (1 - on(t, m6 - .1, .15))); nlab(cv, '攒了将近', q[1]); num(cv, NX, NY, '190', '年的名声', q[1], P(140, 150), anchor='l'); low(cv, t, m6 + .05, '最难仿的，是名声', col=GOLD)
