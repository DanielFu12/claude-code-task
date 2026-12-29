# 第 21 期分镜 · 04 第三问（c1–c9）+ 05 小超市（g1–g7）
def s_c1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c1', '拱有一个要命', '平时，这是', '可要是最要紧', '也会跟着')
    if t < m1: ask(cv, t, 2, 1.0, t0 + .3); return
    r3d(cv, t, 'fall', at=am(t, [(m1, 0), (m3, 8), (m3 + 1.6, 44), (m4 - .1, 50), (m4 + 2.6, 149)])); say(cv, t, m1 + .1, ['谁也', '离不开谁'], WHITE, te=m2 - .02); say(cv, t, m2 + .05, ['平时', '这是力量'], te=m3 - .02); say(cv, t, m3 + .05, ['最要紧的那块', '没了'], PINK, te=m4 - .02); say(cv, t, m4 + .05, ['别的再好', '也一起往下掉'], PINK)


GE4 = ('生意/稳', '信用/最高', '借钱/便宜', '放贷/买飞机')
def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c2', '它造发动机', '所以信用', '因为信用好', '借来便宜', '那些飞机上', '到二零零七年', '有四成多'); m1b, m2b, m4b, m4c = M('c2', '造发电机', '三个A', '可以买飞机', '发动机的生意')
    if t < m2: cutlow(cv, t, [(t0, 'ge_3', '美国通用电气', '曾经，一座漂亮的拱'), (m1, 'cfm3', '造发动机', '通用电气'), (m1b, 'ge_gen2', '造发电机', '通用电气')], m2); return
    if t < m3: shot(cv, t, 'ge_snow', m2, m3, gain=.45); a = on(t, m2, .25); label(cv, '信用评级', CX, P(500, 330), P(64, 66), WHITE, a, 'sans_black'); q = pop(t, m2b - .1); big(cv, 'AAA', CX, P(740, 540), P(260, 280), q[1], GOLD, GOLDG); label(cv, '最高的一级', CX, P(970, 740), P(58, 60), WHITE, on(t, m2b + .3), 'sans_black'); return
    if m4b <= t < m6: cut(cv, t, [(m4b, 'air_land', {}), (m5, 'cfm2', {})], m6); low(cv, t, m4b + .05, '买飞机，租给航空公司', '借来便宜的钱', te=m5 - .02); low(cv, t, m5 + .1, '飞机上，常装着它的发动机', '通用电气', col=GOLD, size=P(70, 84)); return
    deep(cv, t); a = on(t, m3 if t < m4b else m6, .25)
    if t < m4b: arch2(cv, t, list(GE4), [m3 - 1, m3 + .1, m3 + 1.4, m4 + 1.2], a, size=P(56, 58)); label(cv, '一块，顶着一块', CX, P(330, 180), P(74, 78), WHITE, a, 'sans_black'); return
    cx, cy, R = P(CX, 960), P(760, 555), P(290, 228); k = ease(lin(t, m7 - .3, m7 + .7)); title(cv, '2007 年，各部门利润', a, WHITE, P(330, 170), P(72, 74))
    for f0, f1, c in ((0, .43 * k, GOLD), (.43 * k, 1, (0.28, 0.32, 0.40))): pts = [(cx + R * math.sin(2 * math.pi * (f0 + (f1 - f0) * j / 60)), cy - R * math.cos(2 * math.pi * (f0 + (f1 - f0) * j / 60))) for j in range(61)]; path(cv, pts, c, a, 1.0, P(66, 60), .12)
    q = pop(t, m7); big(cv, '四成多', cx, cy - 34, P(110, 100), q[1], GOLD, GOLDG); label(cv, '来自金融', cx, cy + P(66, 62), P(56, 54), WHITE, q[1], 'sans_black'); source(cv, '通用电气 2007 年年报：各业务部门利润', a)


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c3', '只是，每一块', '别人信得过', '光是那种', '常常要靠')
    if t < m1: deep(cv, t); a = on(t, t0, .25); arch2(cv, t, list(GE4), [t0 - 1] * 4, a, size=P(56, 58), loop=t0, lsp=.4); label(cv, '顶住了，顶了很多年', CX, P(330, 180), P(74, 78), WHITE, a, 'sans_black'); return
    if t < m3: r3d(cv, t, 'key', at=am(t, [(m1, 0), (m2, 40), (m3, 42)]), dx=0, dy=P(0, 100)); say(cv, t, m1 + .1, ['每一块石头', '都靠着同一样东西'], WHITE, te=m2 - .02, top=True); say(cv, t, m2 + .05, ['别人', '一直肯借钱给它'], top=True); return
    if t < WT('c3', '大约一千亿') - .1: docs(cv, t, 'gecp', m3, WT('c3', '大约一千亿') - .1, m3 + .5, None, None, w=P(.70, .80), cx=P(None, .40), cap='通用电气 2008 年报，致股东信'); return
    if t < m4: q = pop(t, WT('c3', '大约一千亿')); shot(cv, t, 'usd_cnt', WT('c3', '大约一千亿') - .1, m4, gain=.7); nlab(cv, '几个月就要还的短期借款', q[1]); num(cv, NX, NY, '1000', '亿美元', q[1], NS, anchor='l', pre='约 '); return
    deep(cv, t); a = on(t, m4, .25); label(cv, '借新的，还旧的', CX, P(330, 180), P(78, 84), WHITE, a, 'sans_black'); C, R = P((540, 780), (960, 572)), P(300, 245); u = (t - m4) * .35
    path(cv, [(C[0] + R * math.cos(2 * math.pi * j / 80), C[1] + R * math.sin(2 * math.pi * j / 80)) for j in range(81)], LINE, a, 1.0, 5, .2)
    for i in range(6): th = 2 * math.pi * (i / 6 + u); x, y = C[0] + R * math.cos(th), C[1] + R * math.sin(th); new = math.cos(th) > 0; stamp(cv, '新债' if new else '旧债', x, y, a, (0.20, 0.46, 0.62) if new else (0.42, 0.36, 0.34), P(48, 48))


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('c4', '一夜之间', '通用电气的发动机', '可是最要紧', '十月一日', '一年要付')
    if t < m2: cut(cv, t, [(t0, 'leh', {}), (m1, 'ws_b', {})], m2); low(cv, t, t0 + .15, '雷曼兄弟，倒了', '2008 年 9 月', te=m1 - .02); low(cv, t, m1 + .05, '谁也不敢把钱借给谁', '2008 年 9 月', col=PINK); return
    if t < m3: shot(cv, t, 'cfm4', m2, m3); low(cv, t, m2 + .1, '发动机，一台也没坏', '通用电气'); return
    if t < m4: r3d(cv, t, 'key', at=am(t, [(m3, 40), (m4, 104)]), dx=0, dy=P(0, 100)); say(cv, t, m3 + .1, ['最要紧的那块', '松了'], PINK, top=True); return
    deep(cv, t); a = on(t, m4, .25); label(cv, '2008 年 10 月 1 日', CX, P(340, 190), P(60, 62), GOLD, a, 'sans_black'); y = P(640, 460); w = P(400, 480); xs = P((270, 810), (500, 1420))
    for x, s, c, k in ((xs[0], '通用电气', 'ge_3', a), (xs[1], '伯克希尔', 'brk_hq', a)): panel(cv, c, t, x - w / 2, y - P(150, 160), x + w / 2, y + P(150, 160), a, m4, t1, edge=LINE); label(cv, s, x, y + P(210, 220), P(56, 58), WHITE, a, 'sans_black')
    k = on(t, m4 + 1.2); yy = P(960, 790); garrow(cv, (xs[1] - 60, yy), (xs[0] + 60, yy), k, k, GOLD, 9, 30); q = pop(t, WT('c4', '三十亿') - .1); label(cv, '30 亿美元，买优先股', CX, yy + P(80, 62), P(62, 62), GOLD, q[1], 'sans_black'); label(cv, '一年付 10% 的股息', CX, yy + P(210, 0) if VERT else 900, P(62, 50), PINK, on(t, m5 + .1), 'sans_black') if VERT else label(cv, '一年付 10% 的股息', CX, 740, 58, PINK, on(t, m5 + .1), 'sans_black')


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c5', '保持了五十多年', '也丢了', '再后来', '最后，分成')
    if t < m1:
        deep(cv, t); a = on(t, t0, .25); title(cv, '通用电气，每股每季度的股息', a, WHITE, P(330, 170), P(66, 72)); k2 = ease(lin(t, t0 + 1.2, t0 + 1.9)); bars(cv, [(31, '31 美分', '2009 年初', TEAL, ease(lin(t, t0 + .1, t0 + .7))), (10, '10 美分', '2009 年下半年', RED, k2)], P(130, 520), P(950, 1400), P(1130, 760), P(560, 400), 31, a, size=P(84, 86), lsize=P(48, 48), w=.5)
        label(cv, '1938 年以来，头一次削减', P(745, 1250), P(650, 330), P(46, 56), PINK, on(t, WT('c5', '一九三八') - .1) , 'sans_black'); source(cv, '通用电气公告，2009 年 2 月 27 日', a); return
    if t < m3:
        deep(cv, t); a = on(t, m1, .25); k = ease(lin(t, m2, m2 + .6)); label(cv, '保持了五十多年', CX, P(420, 280), P(66, 70), WHITE, a, 'sans_black'); Y = P(760, 540); big(cv, 'AAA', CX, Y - 40 * k, P(270, 290), a * max(0, 1 - 2 * k), GOLD, GOLDG); big(cv, 'AA+', CX, Y + 40 * (1 - k), P(270, 290), a * max(0, 2.2 * k - 1.2), (0.70, 0.74, 0.80)); label(cv, '丢了', CX, P(1010, 760), P(74, 78), PINK, on(t, m2 + .3), 'sans_black'); return
    if t < m4: shot(cv, t, 'ge_snow', m3, m4); low(cv, t, m3 + .1, '卖掉了大部分金融业务', '再后来'); return
    deep(cv, t); a = on(t, m4, .25); label(cv, '最后，分成三家公司', CX, P(330, 190), P(74, 80), WHITE, a, 'sans_black'); yb = P(1150, 800); L = layer(); line(L, (P(60, 200), yb), (P(1020, 1720), yb), 5); stroke_layer(cv, L, LINE, a); u = ease(lin(t, m4 + .1, m4 + 1.2))
    for i, s in enumerate(('航空', '能源', '医疗')): x = CX + (i - 1) * P(230, 300) + (i - 1) * P(90, 180) * u; stone(cv, rblock(P(250, 320), P(260, 300), 31 + i), x, yb - P(124, 146), s, P(74, 86), a, 0, seed=31 + i)


BR3 = ('先收/保费', '拿去买/好公司', '赚钱/很稳', '敢接/大保单')
def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c6', '它也是一座拱', '它的保险公司', '中间这笔钱', '买来的公司', '凑在一起', '有它们撑腰', '它又敢接', '保费，也就')
    if t < m1: shot(cv, t, 'brk_hq', t0, m1); low(cv, t, t0 + .2, '伯克希尔，为什么拿得出钱？', '同一个秋天', size=P(68, 84)); return
    if m4 <= t < m5: d = (m5 - m4) / 4; cutlow(cv, t, [(m4, 'rl_freight', '铁路', '买来的公司'), (m4 + d, 'sees_in', '糖果', '买来的公司'), (m4 + 2 * d, 'pyl2', '电力', '买来的公司'), (m4 + 3 * d, 'gk_hq', '保险', '买来的公司')], m5); return
    deep(cv, t); a = on(t, m1 if t < m4 else m5, .25); arch2(cv, t, list(BR3), [m2 + .4, m3 + 1.2, m5 + .7, m7 + .7], a, size=P(52, 56), loop=m8 + .2, lsp=.42); hs = [('它也是一座拱', m1, m2), ('先收保费，以后才赔', m2, m3), ('中间这笔钱，拿去买公司', m3, m4), ('凑在一起，赚钱很稳', m5, m6), ('敢接别人不敢接的大保单', m6, m8), ('保费，也就收得更多', m8, None)]
    for s, x, y in hs: label(cv, s, CX, P(330, 180), P(68, 74), GOLD if y is None else WHITE, on(t, x + .02) if y is None else fade(t, x + .02, y - .02, .3, .2), 'sans_black')


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c7', '他在信里写过', '它在，谁也', '它没了', '所以他有个习惯', '正因为平时', '二零零八年', '送去')
    if t < m1: shot(cv, t, 'buffett_2015', t0, m1); low(cv, t, t0 + .3, '他知道哪一块最要命', '沃伦·巴菲特'); return
    if t < m2: docs(cv, t, 'oxy', m1, m2, m1 + .8, ['现金对于公司，', '就像氧气对于人'], m1 + 1.2, w=P(.72, .80), cap='巴菲特 2014 年致股东信'); return
    if t < m4: shot(cv, t, 'buf1', m2, m4, gain=.26, cap=False); a = on(t, m2, .25); label(cv, '它在，谁也不会想起它；', CX, P(620, 420), P(76, 90), WHITE, a, 'sans_black'); label(cv, '它没了，', CX, P(780, 580), P(76, 90), GOLD, on(t, m3), 'sans_black'); label(cv, '脑子里就只剩下它。', CX, P(900, 710), P(84, 90), GOLD, on(t, m3 + .5), 'sans_black'); label(cv, '巴菲特 2014 年致股东信（大意）', CX, P(1060, 830), P(34, 34), MUTE, a, 'sans_bold'); return
    if t < m5: docs(cv, t, 'b20', m4, m5, WT('c7', '至少留着') - .1, ['手边，至少留着', '200 亿美元'], w=P(.72, .80), cap='巴菲特 2014 年致股东信'); return
    if t < m7: cut(cv, t, [(m5, 'brk_hq', dict(z=(1.09, 1.02))), (m6, 'nyc', dict(off=6.0))], m7); low(cv, t, m5 + .1, '正因为平时留着', '伯克希尔', te=m6 - .02); low(cv, t, m6 + .05, '前后大约三个星期', '2008 年的那个秋天'); return
    shot(cv, t, 'usd_100', m7, t1); q = pop(t, WT('c7', '一百五十六亿') - .1); nlab(cv, '送去美国的公司', q[1]); num(cv, NX, NY, '156', '亿美元', q[1], NS, anchor='l')


def s_c8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c8', '看看中国的赵州桥', '它的大拱', '一道挨着一道', '明朝末年', '清朝乾隆', '因为每一道', '所以整座桥', '塌掉的那几道')
    if t < m2: cut(cv, t, [(t0, 'az_v', {}), (m1, 'az_a', {})], m2); low(cv, t, t0 + .2, '还有一个老办法', None, te=m1 - .02); low(cv, t, m1 + .05, '赵州桥', '河北赵县 · 建于隋代'); return
    if t < m4: cut(cv, t, [(m2, 'az_c', dict(z=(1.05, 1.22)))], m4); q = pop(t, WT('c8', '二十八道') - .1); nlab(cv, '一道挨着一道，并排砌', q[1]); num(cv, NX, NY, '28', '道窄拱', q[1], NS, anchor='l'); return
    if t < m6 or m8 <= t: r3d(cv, t, 'vaults', at=am(t, [(m4, 0), (m4 + .7, 30), (m5 - .1, 88), (m5 + 1.0, 100), (m6, 145), (m8, 150), (m8 + .4, 165), (t1 - .3, 200)]), dx=0, dy=P(0, 130))
    if t < m5: say(cv, t, m4 + .1, ['明朝末年', '西边塌了 5 道'], ORANGE, top=True); return
    if t < m6: say(cv, t, m5 + .05, ['清朝乾隆年间', '东边又塌 3 道'], ORANGE, top=True); return
    if t < m8: cut(cv, t, [(m6, 'az_b', {}), (m7, 'az_w', dict(z=(1.02, 1.1)))], m8); low(cv, t, m6 + .1, '每一道，都能自己站住', None, te=m7 - .02); low(cv, t, m7 + .05, '所以，整座桥没有倒', '赵州桥', col=GOLD); return
    say(cv, t, m8 + .1, ['塌掉的', '后来又补了回去'], top=True)


def s_c9(cv, t, t0, t1):
    m1, m2, m3 = M('c9', '要看的是', '自己最怕丢', '有没有早早')
    if t < m1: loop3(cv, t, t0); say(cv, t, t0 + .15, ['没有弱点的拱', '没有'], WHITE); return
    r3d(cv, t, 'spare', at=am(t, [(m1, 0), (m3, 34), (m3 + 1.4, 70), (t1, 89)])); say(cv, t, m1 + .1, ['知不知道', '最怕丢哪一块？'], te=m3 - .02); say(cv, t, m3 + .05, ['有没有', '留一手？'], GOLD)


# ── 小超市 ──
SIGN = ('代收快递', '打印复印', '代收干洗', '配钥匙', '抓娃娃机')
def signboard(cv, t, a, ks, y0=None, off=None, hd='老周超市', add=()):
    """一块门头招牌：上面一行店名，下面一条条加上去的字"""
    x0, x1 = P(70, 330), P(1010, 1590); y0 = y0 or P(330, 190); h = P(210, 180); card(cv, x0, y0, x1, y0 + h, (0.55, 0.13, 0.10), a, (0.90, 0.70, 0.40), r=14, w=5, glow=.3); label(cv, hd, CX, y0 + h / 2, P(120, 110), (1.0, 0.94, 0.82), a, 'sans_black', track=.06); rh = P(126, 122); gap = P(142, 134); n = len(ks)
    for i, (s, k) in enumerate(ks):
        if k <= .003: continue
        c = GOLD if s in add else (0.70, 0.74, 0.80)
        if VERT: X0, X1, Y = x0 + 40, x1 - 40, y0 + h + 44 + i * gap
        else: r_, cc = divmod(i, 2); wd = (x1 - x0 - 30) / 2; X0 = x0 + cc * (wd + 30); X1 = X0 + wd; Y = y0 + h + 36 + r_ * gap
        if not VERT and n % 2 and i == n - 1: X0, X1 = CX - wd / 2, CX + wd / 2
        z = -50 * (1 - k); card(cv, X0, Y + z, X1, Y + rh + z, (0.10, 0.12, 0.16), .95 * a * k, c, r=12, w=3, glow=.35 if s in add else .1); label(cv, s, (X0 + X1) / 2, Y + rh / 2 + z, P(66, 66), mix(WHITE, c, .35 if s in add else 0), a * k, 'sans_black')


def hd(cv, t, L, t1):
    """店面动画顶上的一行字，随旁白换"""
    for i, (ts, s, c) in enumerate(L): label(cv, s, CX, P(350, 176), P(68, 74), c, fade(t, ts, (L[i + 1][0] if i + 1 < len(L) else t1 + 1) - .03, .28, .18), 'sans_black')


def lockers(cv, t, a, t0):
    """一排快递柜：柜门格子，隔一会儿开一扇"""
    cols, rows = P(5, 9), P(6, 4); w, h = P(176, 148), P(128, 138); x0, y0 = CX - cols * w / 2, P(490, 270); L = layer(); rect(L, x0 - 22, y0 - 22, x0 + cols * w + 22, y0 + rows * h + 30, r=16); fill(cv, L, (0.13, 0.17, 0.23), a); u = ease(lin(t, t0, t0 + .9)); r = np.random.default_rng(2)
    F = layer(); H_ = layer(); S_ = layer()
    for i in range(cols * rows):
        r_, c = divmod(i, cols); x, y = x0 + c * w, y0 + r_ * h; k = clamp(u * (cols + 2) - c)
        if k <= 0: continue
        rect(F, x + 5, y + 5, x + w - 5, y + h - 5, v=k * (.86 + .14 * r.random()), r=8); rect(H_, x + w - 30, y + h / 2 - 16, x + w - 20, y + h / 2 + 16, v=k, r=4)
    fill(cv, F, (0.30, 0.44, 0.58), a); fill(cv, H_, (0.82, 0.86, 0.90), a); m = P(12, 13); r_, c = divmod(m, cols); x, y = x0 + c * w, y0 + r_ * h; rect(S_, x + 5, y + 5, x + w - 5, y + h - 5, r=8); fill(cv, S_, (0.05, 0.07, 0.10), a * u); icon(cv, 'inventory_2', x + w / 2, y + h / 2, 74, (0.86, 0.66, 0.42), a * on(t, t0 + .9))


def s_g1(cv, t, t0, t1):
    m1, m2, m3 = M('g1', '假设小区门口', '这几年生意', '就想，多加'); w = M('g1', '代收快递', '打印复印', '代收干洗', '配钥匙', '抓娃娃机')
    if t < m3:
        deep(cv, t); a = on(t, t0, .35); shop(cv, t, a, men=walkers(t, [(t0 - 1.6, -760, 700, 6, '', 0, 1, ''), (m1 - .4, 760, -30, 2, '', .7, -1, ''), (m2 + .9, -760, 740, 4, '', 0, 1, '')])); hd(cv, t, [(t0 + .3, '再看看，你家楼下', WHITE), (m1 + .1, '小区门口，一家小超市', WHITE), (m2 + .05, '这几年，生意淡了', PINK)], t1); return
    deep(cv, t); a = on(t, m3, .25); signboard(cv, t, a, [(s, on(t, x + .1, .3)) for s, x in zip(SIGN, w)])


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('g2', '取快递的', '包裹占掉', '想买瓶酱油', '这就跟西尔斯')
    if t < m4: cutlow(cv, t, [(t0, 'calc1', '忙了半年，没多赚几个钱', '老周', dict()), ], m1) if t < m1 else (deep(cv, t), shop(cv, t, on(t, m1, .25), boxes=12 + 16 * ease(lin(t, m2, m2 + 1.6)), stuff=1, men=walkers(t, [(m1 - 1.9, 620, -300, 1, '', .5, 1, 'b'), (m1 + .3, -720, -330, 3, '', .4, -1, 'b'), (m2 - 1.0, 760, -250, 5, '', .3, 1, 'b'), (m3 - 1.5, 760, 235, 7, '', 1.3, 1, '')])), hd(cv, t, [(m1 + .1, '取快递的，拿了就走', WHITE), (m2 + .05, '包裹，占掉两排货架', WHITE), (m3 + .05, '买酱油的，挤不进去', PINK)], m4)); return
    deep(cv, t); a = on(t, m4, .25); B = P([(270, 1130, 340, 200, 2), (700, 1140, 340, 200, -3), (450, 915, 330, 200, 4), (830, 920, 290, 190, 7), (640, 700, 330, 190, -5)], [(430, 780, 340, 190, 2), (820, 790, 330, 185, -3), (1210, 782, 340, 195, 3), (630, 580, 320, 190, -5), (1020, 585, 320, 185, 6)]); L = layer(); yy = P(1262, 902); line(L, (P(60, 200), yy), (P(1020, 1720), yy), 5); stroke_layer(cv, L, LINE, a)
    blocks(cv, t, [(s, x, y, w, h, r_, m4 - 1) for s, (x, y, w, h, r_) in zip(('代收/快递', '打印/复印', '代收/干洗', '配钥匙', '抓娃娃机'), B)], a, P(58, 56)); label(cv, '跟西尔斯一样', CX, P(330, 190), P(74, 78), WHITE, a * (1 - on(t, WT('g2', '可是谁也') - .3, .22)), 'sans_black'); label(cv, '谁也没帮上谁', CX, P(330, 190), P(74, 78), PINK, on(t, WT('g2', '可是谁也') - .05), 'sans_black')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g3', '来取快递的', '刚下班', '今晚吃什么', '于是，他把', '都撤了', '摆上了当天', '豆腐')
    if t < m2: deep(cv, t); shop(cv, t, on(t, t0, .25), boxes=16 - 2 * lin(t, m1, m2), stuff=1, men=walkers(t, [(t0 - 1.0, -760, 760, 6, '', 0, 1, ''), (m1 - 1.7, 760, -230, 0, '', .5, 1, 'b'), (m1 - .6, 760, -330, 4, '', .4, -1, 'b'), (m1 + .5, 760, -150, 2, '', .6, 1, 'b')])); hd(cv, t, [(t0 + .2, '坐在柜台后面，看了几天', WHITE), (m1 + .05, '取快递的，大多是傍晚', GOLD)], m2); return
    if t < m3: shot(cv, t, 'crowd_wh', m2, m3); low(cv, t, m2 + .05, '刚下班，两手空空', '心里正想着一件事'); return
    if t < m4: shot(cv, t, 'crowd_wh', m3, m4, off=6.0, gain=.35); q = pop(t, m3); big(cv, '今晚吃什么？', CX, P(740, 500), P(150, 180), q[1], GOLD, GOLDG); return
    if t < m6: deep(cv, t); a = on(t, m4, .25); signboard(cv, t, a, [(s, 1 if s == '代收快递' else 1 - on(t, m5 + .1 * i, .3)) for i, s in enumerate(SIGN)], add=('代收快递',)); return
    w = M('g3', '青菜', '豆腐', '鸡蛋'); deep(cv, t); shop(cv, t, on(t, m6, .25), boxes=14, veg=lin(t, m6 + .3, m6 + 1.0), men=walkers(t, [(w[0] - .8, 760, 330, 4, '', 3, 1, 'v')])); hd(cv, t, [(m6 + .1, '快递架旁边，摆上了菜', WHITE), (w[0] + .25, '青菜、豆腐、鸡蛋，都是当天的', GOLD)], t1)


SH4 = ('取快递', '顺手/带把菜', '天天/新鲜', '来的人/更多')
def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('g4', '因为来取', '所以顺手', '因为菜卖', '因为菜新鲜', '有人网上', '包裹多了', '两样都', '顶在了一起')
    if t < m1: deep(cv, t); three(cv, t, on(t, t0, .25), [1, 0, 0], title_='拿三个问题问一遍', size=P(52, 60)); return
    if t < m3:
        deep(cv, t); u = t - m2; men = walkers(t, [(m1 - 1.6, 620, -290, 0, '', .5, 0, 'b')]) if u < 0 else [(min(330, -290 + 300 * u), 0, u * 8.5, 'b', 1, 1.0 if u < 2.07 else 0.0, .98, 0)] if u < 2.4 else [(330 + 260 * (u - 2.4), 0, u * 8.5, 'bv', 1, 1.0, .98, 0)]
        shop(cv, t, on(t, m1, .25), boxes=13, veg=1, men=men); hd(cv, t, [(m1 + .05, '因为，来取快递', WHITE), (m2 + .05, '所以，顺手带把菜', GOLD)], m3); return
    if t < m4: shot(cv, t, 'mk_fruit', m3, m4); low(cv, t, m3 + .05, '菜卖得快，天天都新鲜', '因为'); return
    if t < m5: deep(cv, t); shop(cv, t, on(t, m4, .2), boxes=12, veg=1, men=walkers(t, [(m4 - 1.2, 760, 290, 1, '', .6, 1, 'v'), (m4 - .5, 760, 200, 7, '', .5, -1, 'v'), (m4 - .2, -760, 390, 5, '', .4, 1, 'v'), (m4 + .5, 760, 300, 2, '', .4, 1, 'v')])); hd(cv, t, [(m4 + .05, '没有快递的人，也会来', GOLD)], m5); return
    if t < m6: shot(cv, t, 'ph_scroll', m5, m6); low(cv, t, m5 + .05, '收货地址，写成他的店', '有人干脆'); return
    deep(cv, t); a = on(t, m6, .25); arch2(cv, t, list(SH4), [m6 + .1 + .25 * i for i in range(4)], a, size=P(54, 56), loop=m6 + 1.4, lsp=.42); label(cv, '来的人，又多了', CX, P(330, 180), P(74, 78), WHITE, fade(t, m6, m7, .3, .2), 'sans_black'); label(cv, '不起眼的生意，顶在了一起', CX, P(330, 180), P(68, 78), GOLD, on(t, m7 + .05), 'sans_black')


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g5', '刚摆菜', '卖一斤', '门口天天', '特价一停', '可是剩下', '还是天天来', '这一半，才是')
    if t < m1: deep(cv, t); three(cv, t, on(t, t0, .25), [1, 1, 0], title_='拿三个问题问一遍', size=P(52, 60)); return
    if t < m4:
        n = 2 + int(6 * lin(t, m2, m3 + .6)); Q = [(300 - i * P(112, 128), (i * 3 + 1) % 8, 0, 'e' if i == 0 else '', 1, 0.0, .96, (i % 2) * 12) for i in range(n) if 300 - i * 112 > -760]; deep(cv, t); shop(cv, t, on(t, m1, .25), boxes=10, veg=1, men=Q[::-1], tagtxt=('鸡蛋特价', on(t, m1 + .2))); hd(cv, t, [(m1 + .1, '刚摆菜那个月，鸡蛋做特价', WHITE), (m2, '卖一斤，亏五毛', PINK), (m3 + .02, '门口，天天排队', GOLD)], m4); return
    deep(cv, t); a = on(t, m4, .25); k = ease(lin(t, m4 + .2, m4 + 1.3)); half = lambda i: (i * 7) % 20 < 10
    folks(cv, *P((160, 560), (330, 400)), P(5, 10), 20, P(190, 140), P(170, 230), P(130, 130), a, lambda i: (mix(SKY, GOLD, on(t, m5)) if half(i) else (0.45, 0.48, 0.55), 1.0 if half(i) else 1 - .86 * k))
    label(cv, '特价一停，散了一半', CX, P(330, 190), P(74, 78), WHITE, fade(t, m4, m5, .3, .2), 'sans_black'); label(cv, '剩下的，还是天天来', CX, P(330, 190), P(74, 78), GOLD, fade(t, m5, m7, .3, .2), 'sans_black'); label(cv, '这一半，才是真正的客人', CX, P(330, 190), P(70, 78), GOLD, on(t, m7 + .02), 'sans_black')


def s_g6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g6', '老周想了想', '要是哪天', '所以他早早', '今天到了', '这样，就算', '也有人专门')
    if t < m1: deep(cv, t); three(cv, t, on(t, t0, .25), [1, 1, 1], title_='拿三个问题问一遍', size=P(52, 60)); return
    if t < m2: deep(cv, t); a = on(t, m1, .25); q = WT('g6', '是快递') - .1; arch2(cv, t, list(SH4), [m1 - 1] * 4, a, size=P(54, 56), hot=0, hotk=1.6 * on(t, q), lcol=RED if t > q else GOLD); label(cv, '最怕丢的，是快递', CX, P(330, 180), P(74, 78), PINK, on(t, q), 'sans_black'); return
    if t < m3: deep(cv, t); a = on(t, m2, .25); lockers(cv, t, a, m2); hd(cv, t, [(m2 + .15, '哪天，装了一排快递柜？', PINK)], m3); return
    if t < m5:
        deep(cv, t); a = on(t, m3, .25); x0, y0, x1, y1, s = phone(cv, P(CX, 700), P(880, 530), P(930, 820), a, (0.90, 0.91, 0.93)); w = x1 - x0; ink(cv, '老周买菜群', (x0 + x1) / 2, y0 + 92 * s, int(40 * s * 1.0 + 4), a, anchor='c'); msgs = [('老周', '今天到了：上海青、', '老豆腐、土鸡蛋', m4 - 1.0), ('3 栋李姐', '给我留两把青菜', '', m4 - .1), ('5 栋小陈', '下班来拿，谢谢！', '', m4 + .55)]; y = y0 + 158 * s
        for j, nm in enumerate(('3 栋李姐', '5 栋小陈', '2 栋王叔')): ink(cv, nm + ' 加入群聊', (x0 + x1) / 2, y + j * 46 * s, max(24, int(28 * s)), a * on(t, m3 + .5 + .55 * j, .25), (0.55, 0.58, 0.64), anchor='c')
        y += 150 * s
        for nm, l1, l2, ts in msgs:
            k = on(t, ts, .25); h = (150 if l2 else 104) * s; fs = max(24, int(41 * s)); ink(cv, nm, x0 + 30 * s, y, max(24, int(28 * s)), a * k, (0.45, 0.48, 0.54)); box(cv, x0 + 24 * s, y + 24 * s, x1 - 30 * s, y + 24 * s + h, (1, 1, 1), a * k, 16 * s); ink(cv, l1, x0 + 46 * s, y + 24 * s + 50 * s, fs, a * k); l2 and ink(cv, l2, x0 + 46 * s, y + 24 * s + 102 * s, fs, a * k); y += h + 84 * s
        if VERT: label(cv, '早早，拉了个群', CX, 330, 76, WHITE, a, 'sans_black')
        else: label(cv, '早早，拉了个群', 1340, 430, 86, WHITE, a, 'sans_black'); label(cv, '每天说一声，到了什么菜', 1340, 570, 56, GOLD, on(t, m4), 'sans_black')
        return
    deep(cv, t); shop(cv, t, on(t, m5, .25), boxes=0, veg=1, men=walkers(t, [(m6 - 1.7, 760, 300, 3, '', .5, 1, 'v'), (m6 - 1.1, -760, 200, 0, '', .5, -1, 'v'), (m6 - .3, 760, 380, 6, '', .4, 1, 'v'), (m6 + .5, -760, 260, 7, '', .6, 1, 'v')])); hd(cv, t, [(m5 + .1, '就算没有快递', WHITE), (m6 + .05, '也有人，专门为了菜来', GOLD)], t1)


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g7', '而是因为', '留下来的', '所以，想给', '再多问一句', '它来了', '会不会')
    if t < m3: deep(cv, t); a = on(t, t0, .25); signboard(cv, t, a, [('代收快递', 1.0), ('打印复印', 1 - on(t, m1, .3)), ('当天蔬菜', on(t, m1 + .5, .3)), ('抓娃娃机', 1 - on(t, m1 + .15, .3))] if t < m1 + .5 else [('代收快递', 1.0), ('当天蔬菜', on(t, m1 + .5, .3))], add=('代收快递', '当天蔬菜')); label(cv, '每一样，都在帮旁边那样的忙', CX, P(1080, 800), P(62, 74), GOLD, on(t, m2), 'sans_black'); return
    men = walkers(t, [(m3 - 1.4, 760, -290, 0, '', .4, 1, 'b'), (m3 - .3, 760, 300, 4, '', .5, 1, 'v'), (m3 + .8, -760, 250, 7, '', .5, 1, 'bv')])
    if t < m4: deep(cv, t); shop(cv, t, on(t, m3, .25), boxes=14, veg=1, men=men); hd(cv, t, [(m3 + .15, '想添点什么，别只问赚不赚钱', WHITE)], m4); return
    deep(cv, t); label(cv, '再多问一句：', CX, P(520, 330), P(66, 68), WHITE, on(t, m4), 'sans_black'); big(cv, '它来了，', CX, P(690, 480), P(110, 116), on(t, m5), WHITE); big(cv, '原来的那几样，', CX, P(840, 620), P(110, 116), on(t, m5 + .5), WHITE); big(cv, '会不会变得更好？', CX, P(1000, 770), P(110, 120), on(t, m6), GOLD, GOLDG)
