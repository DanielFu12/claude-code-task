# 第 16 期分镜 · 04 第三问（c1–c7）+ 05 楼下的包子铺（g1–g8）
def s_c1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('c1', w) - 0.1 for w in ('文化好', '可要算', '它得让', '或者做得', '而且年年')]
    if t < m1: ask(cv, t, 2); return
    if t < m2: shot(cv, t, 'mt_big', m1, m2, off=5); low(cv, t, m1 + 0.15, '员工开心，是好事', size=P(84, 100)); return
    bgshot(cv, t, 'coins', m2, t1, 0.24); a = on(t, m2, 0.2); title(cv, '要算护城河，还得：', a, WHITE, P(360, 200), P(66, 72)); rows3(cv, t, (('savings', '比对手更省', WT('c1', '比对手更省') - 0.1, TEAL), ('thumb_up', '或者，做得更好', m4, SKY), ('event_repeat', '年年都能做到', m5, GOLD)), P(560, 360), P(240, 180), size=P(72, 72), isz=88)


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('c2', w) - 0.1 for w in ('一家叫', '员工人人', '哈佛商学院', '可它长得', '欠了一身', '大航空公司', '一九八七年')]
    if t < m2:
        if t < m1: shot(cv, t, 'ap1', t0, m1); low(cv, t, t0 + 0.2, '两家低票价航空公司', '都以企业文化出名', size=P(76, 92)); return
        shot(cv, t, 'pe_747', m1, m2 + 3, z=(1.03, 1.10)); low(cv, t, m1 + 0.1, '人民捷运', '美国 · 1981 年首航', size=P(110, 130)); return
    if t < m4: cut(cv, t, [(m2, 'pe_747', dict(z=(1.25, 1.32), c0=P((0.66, 0.5), (0.62, 0.42)))), (m3, 'st_write', dict(off=4))], m4); low(cv, t, m2 + 0.1, '员工人人都是股东', te=m3, size=P(82, 100)); low(cv, t, m3 + 0.1, '哈佛的教学案例', size=P(82, 100)); return
    if t < m6:
        bgshot(cv, t, 'pe_747', m4, m6, 0.26); a = on(t, m4, 0.2); y = P(600, 370); big_ = 1 + 0.12 * ease(lin(t, HIT['buy3'], HIT['buy3'] + 0.7)); R = P([(-330, 0), (0, 0), (330, 0)], [(-520, 0), (0, 0), (520, 0)]); xm, ym = CX, P(560, 430); g = [ease(lin(t, WT('c2', '买下三家') - 0.3 + 0.28 * i, WT('c2', '买下三家') + 0.35 + 0.28 * i)) for i in range(3)]
        title(cv, '几个月，买下三家航空公司', on(t, WT('c2', '几个月里') - 0.1), WHITE, P(340, 190), P(62, 68))
        for i in range(3):
            x0, yy = xm + P(360, 640) * (i - 1), ym + P(330, 0 if i != 1 else 0) + P(0, 270 if i == 1 else 0); k = clamp(t - WT('c2', '几个月里') + 0.1 - 0.12 * i) ; e = g[i]; x = x0 + (xm - x0) * e; yv = yy + (ym - yy) * e; icon(cv, 'flight', x, yv, P(150, 160), SKY, min(1, k * 3) * (1 - e ** 3) * a)
        icon(cv, 'flight', xm, ym, P(230, 230) * (1 + 0.14 * sum(g)), GOLD, a); k = on(t, m5); h = P(330, 230) * ease(lin(t, m5, m5 + 0.45)); yb = P(1240, 830); w = P(640, 900); L = layer(); rect(L, CX - w / 2, yb - h * 0.62, CX + w / 2, yb, r=16); fill(cv, L, (0.62, 0.17, 0.15), 0.92 * k)
        if h > 60: label(cv, '一身的债', CX, yb - h * 0.31, P(76, 78), WHITE, on(t, m5 + 0.12, 0.25), 'sans_black')
        return
    if t < m7: shot(cv, t, 'ap2', m6, m7); low(cv, t, m6 + 0.1, '大公司，也拼起低价', '对手学会了', size=P(82, 98), col=PINK); return
    g = 1 - 0.72 * ease(lin(t, WT('c2', '它就被并进') - 0.1, t1)); shot(cv, t, 'pe_747', m7, t1, z=(1.03, 1.08), gain=g); low(cv, t, m7 + 0.05, '并入别的航空公司', '1987 年 2 月 · 还不到六年', te=HIT['gone'] - 0.05, size=P(84, 100)); low(cv, t, HIT['gone'] + 0.05, '牌子，没了', '人民捷运', size=P(110, 130), col=PINK)


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = [WT('c3', w) - 0.1 for w in ('一九七二年', '只好卖掉', '可原来的', '飞机只有', '那时候', '它逼着', '搬行李', '有时候')]
    if t < m2: shot(cv, t, 'sw_85', t0, m2, z=(1.02, 1.10)); low(cv, t, t0 + 0.2, '西南航空', '另一家', te=WT('c3', '它才飞了') - 0.1, size=P(120, 140)); low(cv, t, WT('c3', '它才飞了') - 0.05, '飞了一年，亏了一大笔', '1972 年', size=P(78, 96), col=PINK); return
    if t < m4:
        bgshot(cv, t, 'sw_85', m2, m4, 0.24); a = on(t, m2, 0.2); y = P(600, 380); dx = P(230, 330); k = ease(lin(t, WT('c3', '卖掉一架') - 0.1, WT('c3', '卖掉一架') + 0.8))
        for i in range(4): sell = i == 3; x = CX + (i - 1.5) * dx + (P(200, 380) * k if sell else dx / 2 * k); icon(cv, 'flight', x, y - (120 * k if sell else 0), P(180, 220), GOLD if not sell else mix(GOLD, RED, k), a * (1 - k if sell else 1))
        q = xfade(t, WT('c3', '剩下三架') + 0.05); label(cv, '4 架飞机', CX, y + P(180, 190), P(72, 80), WHITE, a * q[0], 'sans_black'); label(cv, '只剩 3 架', CX, y + P(180, 190), P(72, 80), PINK, a * q[1], 'sans_black'); k2 = on(t, m3); label(cv, '原来的航班，一班也不想少', CX, P(980, 760), P(64, 72), GOLD, k2, 'sans_black'); return
    if t < m5:
        cut(cv, t, [(m4, 'sw_retro', dict(z=(1.02, 1.10))), (WT('c3', '那就少在') - 0.1, 'sw_ramp', dict(z=(1.02, 1.08)))], m5); low(cv, t, m4 + 0.1, '在天上，才赚钱', te=WT('c3', '那就少在') - 0.1, size=P(92, 110)); low(cv, t, WT('c3', '那就少在'), '少在地上停', size=P(104, 124), grad=GOLDG, col=GOLD); return
    if t < m7:
        bgshot(cv, t, 'sw_ramp', m5, m7, 0.24); a = on(t, m5, 0.2); xc, yc, r = P((CX, 720, 270), (560, 500, 250)); u = ease(lin(t, m6 + 0.1, HIT['ten'] + 0.35)); v = ease(lin(t, m5 + 0.2, WT('c3', '将近一个小时') + 0.6)) * 58 / 60; f = v + (10 / 60 - v) * u if t > m6 else v; L = layer(); circle(L, (xc, yc), r, 34); fill(cv, L, (0.14, 0.16, 0.21), a); L = layer(); arc(L, (xc, yc), r, -90, -90 + 360 * max(0.004, f), 34); stroke_layer(cv, L, mix(PINK, GOLD, u), a, glow=0.6)
        for i in range(12): q = math.radians(i * 30); L = layer(); line(L, (xc + (r - 46) * math.cos(q), yc + (r - 46) * math.sin(q)), (xc + (r - 32) * math.cos(q), yc + (r - 32) * math.sin(q)), 5); stroke_layer(cv, L, LINE, a)
        num(cv, xc, yc, '%d' % round(f * 60), '分钟', a, P(170, 160), 48, col=mix(PINK, GOLD, u), grad=GOLDG if u > 0.5 else REDG); q = xfade(t, m6 + 0.1); x2, y2 = P((CX, 1130), (1310, 430)); label(cv, '当时：停将近一小时', x2, y2, P(68, 72), WHITE, a * q[0], 'sans_black'); label(cv, '逼着自己：', x2, y2 - P(0, 0), P(60, 64), WHITE, q[1], 'sans_black'); label(cv, '10 分钟，再起飞', x2, y2 + P(106, 120), P(80, 88), GOLD, on(t, WT('c3', '十分钟') - 0.1), 'sans_black'); return
    bgshot(cv, t, 'bag_las', m7, t1, 0.24); a = on(t, m7, 0.2); title(cv, '几拨人，同时开工', on(t, WT('c3', '几拨人') - 0.1), GOLD, P(360, 200), P(70, 76)); items = (('luggage', '搬行李', m7), ('delete', '倒垃圾', WT('c3', '倒垃圾') - 0.1), ('fastfood', '补零食', WT('c3', '补零食') - 0.1), ('airline_seat_recline_normal', '飞行员：收拾机舱', m8)); go = lin(t, WT('c3', '几拨人') - 0.1, t1)
    for i, (ic, s, ts) in enumerate(items):
        k = on(t, ts); xx, yy = P((90, 540 + i * 185), (260, 340 + i * 132)); c = (SKY, TEAL, ORANGE, GOLD)[i]; x1 = P(990, 1660); w0 = P(560, 640); card(cv, xx, yy - P(74, 54), x1, yy + P(74, 54), (0.06, 0.07, 0.10), 0.92, mix(LINE, c, k), r=20, w=3); L = layer(); p = clamp(lin(t, ts, t1 + 0.6)); rect(L, xx + 4, yy + P(56, 38), xx + 4 + (x1 - xx - 8) * p, yy + P(70, 50), r=6); fill(cv, L, c, k); icon(cv, ic, xx + 80, yy - 8, P(90, 80), mix(GDIM, c, k), 1); label(cv, s, xx + 150, yy - 8, P(60, 60), WHITE, k, 'sans_black', 'l')


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c4', w) - 0.1 for w in ('有学者', '急着查清', '而西南航空', '我们要是')]
    if t < m1: shot(cv, t, 'sw_ramp', t0, m1, z=(1.08, 1.14)); low(cv, t, t0 + 0.1, '要是晚点了呢？', size=P(100, 120)); return
    if t < m3:
        bgshot(cv, t, 'ap1', m1, m3, 0.24); a = on(t, m1, 0.2); q = on(t, m2); xc, yc, R = P((CX, 760, 290), (960, 560, 240)); N = (('luggage', '行李'), ('confirmation_number', '登机口'), ('build', '维修'), ('person', '机组')); S = [(xc + P(330, 560) * dx, yc + P(270, 190) * dy) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        title(cv, '有的公司：晚点了，怎么办？', a * (1 - q), WHITE, P(304, 200), P(62, 70)) if q < 0.02 else title(cv, '急着查：是哪个部门的错？', q, PINK, P(304, 200), P(66, 74))
        for i, ((ic, s), (x, y)) in enumerate(zip(N, S)):
            card(cv, x - P(150, 180), y - P(110, 88), x + P(150, 180), y + P(110, 88), mix(SKY, INK, 0.85), 0.95 * a, mix(LINE, SKY, a), r=22, w=3); icon(cv, ic, x, y - P(30, 24), P(96, 84), SKY, a); label(cv, s, x, y + P(66, 54), P(44, 42), WHITE, a, 'sans_black')
        for i in range(4):
            j = (i + 1 + int((t - m2) * 1.6)) % 4
            if j == i: continue
            (x0, y0), (x1, y1) = S[i], S[j]; d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d; g = P(190, 210); garrow(cv, (x0 + ux * g - uy * 22, y0 + uy * g + ux * 22), (x1 - ux * g - uy * 22, y1 - uy * g + ux * 22), 1.0, q * 0.9, RED, 5, 22)
        source(cv, '资料：吉特尔，布兰迪斯大学，对几家航空公司的比较研究', a); return
    if t < m4: shot(cv, t, 'sw_front', m3, m4, z=(1.02, 1.1)); low(cv, t, m3 + 0.1, '一位站长说', '西南航空', size=P(100, 120)); return
    shot(cv, t, 'sw_front', m4, t1, z=(1.06, 1.1), gain=0.32, cap=False); quote(cv, P(60, 330), P(480, 280), P(1020, 1590), P(['“我们要是对着人吼，', '就不会知道，', '飞机为什么晚了。”'], ['“我们要是冲着人吼，', '就不会知道，飞机为什么晚了。”']), P(['“If we’re screaming, we', 'won’t know why it was late.”'], ['“If we’re screaming, we won’t know why it was late.”']), '西南航空一位站长；吉特尔，布兰迪斯大学', on(t, m4, 0.3), t, m4, size=P(76, 80), esize=P(50, 54), hl=(P(2, 1),))


CHN = ('不怕说真话', '问题改得快', '飞机停得短', '一天多飞几趟', '每张票成本更低')
def chain(cv, t, S, ks, cols=None, y0=None, gap=None, w=None, h=None, size=None, x=None, brk=None):
    """竖着的因果链（竖版）/ 折行的因果链（横版）"""
    n = len(S); x = x or CX; y0 = y0 or P(440, 250); gap = gap or P(186, 132); w = w or P(820, 900); h = h or P(122, 92); size = size or P(64, 60)
    for i, s in enumerate(S):
        k = ks[i]; c = (cols or [SKY, SKY, SKY, SKY, GOLD])[i]; y = y0 + i * gap; card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix((0.05, 0.06, 0.085), mix(c, INK, 0.80), k), 0.94, mix(LINE, c, k), r=22, w=3, glow=0.45 * k); label(cv, s, x, y, size, WHITE if i < n - 1 or c is not GOLD else GOLD_HI, k, 'sans_black')
        if i < n - 1 and ks[i + 1] > 0: garrow(cv, (x, y + h / 2 + 4), (x, y + gap - h / 2 - 4), ks[i + 1], ks[i + 1], RED if brk == i else LINE, 6, 20)


def s_c5(cv, t, t0, t1):
    m1, m2, m3 = [WT('c5', w) - 0.1 for w in ('当然', '从一九七三年', '直到二零二零年')]
    if t < m1: bgshot(cv, t, 'sw_retro', t0, m1, 0.22); chain(cv, t, CHN, [on(t, HIT['ch%d' % i] - 0.1) for i in range(5)]); source(cv, '因果链为本片根据公开资料所做的归纳', on(t, t0 + 0.3)); return
    if t < m2: shot(cv, t, 'sw_gag', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.15, '省钱的办法，不止这一个', size=P(74, 92)); return
    bgshot(cv, t, 'sw_gag', m2, t1, 0.22); a = on(t, m2, 0.2); C_ = P(8, 16); N_ = 48; dx, dy = P((116, 108), (100, 120)); x0 = CX - (C_ - 1) * dx / 2; y0 = P(600, 460); g = 47 * ease(lin(t, m2 + 0.1, HIT['y47'] + 0.2)); e = on(t, m3); s = P(48, 42); num(cv, CX, P(410, 280), '%d' % round(g), '年', a, P(190, 180), pre='连续赚钱'); yr = P(1262, 838)
    for i in range(N_):
        r_, c = divmod(i, C_); x, y = x0 + c * dx, y0 + r_ * dy; k = clamp(g - i) if i < 47 else 0; cc = mix((0.12, 0.14, 0.18), GOLD, k)
        if i == 47: cc = mix(cc, RED, e)
        L = layer(); rect(L, x - s, y - s * 0.9, x + s, y + s * 0.9, r=9); fill(cv, L, cc, a); yy = 1973 + i; label(cv, "%d" % yy, x, y, P(30, 28), mix((0.35, 0.38, 0.45), INK, k) if i < 47 else mix((0.35, 0.38, 0.45), WHITE, e), a, 'sans_black', shadow=0)
    label(cv, '2020 年疫情，才断了', CX, yr, P(58, 60), PINK, e, 'sans_black')


def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('c6', w) - 0.1 for w in ('一九九四年', '同样的机型', '看得见的', '刚开始', '可到了', '二零零一年')]
    if t < m1: shot(cv, t, 'sw_nose', t0, m1, z=(1.03, 1.1)); low(cv, t, t0 + 0.15, '对手，也学过', size=P(100, 120)); return
    if t < m4:
        bgshot(cv, t, 'ap2', m1, m4, 0.24); a = on(t, m1, 0.2); label(cv, '1994 年 · 美联航', CX, P(330, 190), P(48, 48), GOLD, a, 'sans_bold'); title(cv, '照着它，办一个短途品牌', a, WHITE, P(410, 262), P(66, 66)); r = [on(t, x) for x in (m2, WT('c6', '同样的低价') - 0.1, WT('c6', '落地以后') - 0.1)]
        for i, (ic, s) in enumerate((('flight', '同样的机型'), ('sell', '同样的低价'), ('bolt', '落地，很快再起飞'))):
            y = P(590, 400) + i * P(200, 150); x0, x1 = P((90, 990), (420, 1500)); k = r[i]; h = P(80, 60); card(cv, x0, y - h, x1, y + h, mix((0.05, 0.06, 0.085), mix(SKY, INK, 0.82), k), 0.94, mix(LINE, SKY, k), r=22, w=3); icon(cv, ic, x0 + 84, y, P(88, 80), mix(GDIM, SKY, k), 1); label(cv, s, x0 + 150, y, P(64, 62), WHITE, k, 'sans_black', 'l'); L = layer(); circle(L, (x1 - 74, y), 34, fill=True); fill(cv, L, TEAL, k); icon(cv, 'check', x1 - 74, y, 50, INK, k)
        label(cv, '看得见的，几乎都学了', CX, P(1230, 836), P(66, 62), GOLD, on(t, m3), 'sans_black'); return
    if t < m6:
        bgshot(cv, t, 'sw_gag', m4, m6, 0.22); a = on(t, m4, 0.2); x0, x1 = P((130, 950), (300, 1620)); y0, y1 = P((560, 1080), (330, 740)); title(cv, '西南航空在加州的份额', a, WHITE, P(400, 220), P(62, 66)); L = layer(); line(L, (x0, y1), (x1, y1), 4); line(L, (x0, y1), (x0, y0 - 20), 4); stroke_layer(cv, L, LINE, a)
        base = y0 + (y1 - y0) * 0.42; pts = [(0, 0), (0.12, 0), (0.34, 0.30), (0.52, 0.32), (0.80, -0.30), (1.0, -0.40)]; kf = np.linspace(0, 1, 90); yy = np.interp(kf, [p[0] for p in pts], [p[1] for p in pts]); w_ = np.hanning(17); w_ /= w_.sum(); yy = np.convolve(np.pad(yy, 8, 'edge'), w_, 'valid'); P_ = [(x0 + (x1 - x0 - 40) * f, base + v * (y1 - y0)) for f, v in zip(kf, yy)]; g = 0.10 + 0.42 * ease(lin(t, WT('c6', '丢了大约') - 0.3, WT('c6', '丢了大约') + 0.8)) + 0.48 * ease(lin(t, WT('c6', '不但抢了') - 0.2, WT('c6', '不但抢了') + 1.8)); L = layer()
        for u in np.arange(x0, x1 - 40, 30): line(L, (u, base), (u + 15, base), 3)
        stroke_layer(cv, L, MUTE, a * 0.7); path(cv, P_, GOLD, a, g, 8, 0.8); px, py = P_[min(89, int(g * 89))]; mote(cv, px, py, 22, a, GOLD)
        label(cv, '1994', x0 + 60, y1 + 44, P(40, 40), MUTE, a, 'sans_bold'); label(cv, '1996 年春', x0 + (x1 - x0) * 0.80, y1 + 44, P(40, 40), MUTE, on(t, m5), 'sans_bold'); q = xfade(t, WT('c6', '不但抢了') - 0.1); label(cv, '有些航线，丢了大约一成', CX, P(1240, 838), P(62, 58), PINK, on(t, WT('c6', '丢了大约') - 0.1) * q[0], 'sans_black'); label(cv, '抢回来，还比原来更大', CX, P(1240, 838), P(62, 58), GOLD, q[1], 'sans_black'); source(cv, '走势为示意；资料：西南航空历史网站（公司自己的记述）', a, P(1362, 896)); return
    shot(cv, t, 'ap2', m6, t1, off=8, gain=0.8); low(cv, t, m6 + 0.1, '美联航停掉了它', '2001 年 · 911 之后', size=P(92, 110))


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('c7', w) - 0.1 for w in ('西南航空的', '人民捷运的', '可光有热情', '所以第三问', '说不清')]
    if t < m1: cut(cv, t, [(t0, 'sw_85', dict(z=(1.06, 1.12))), ((t0 + m1) / 2, 'pe_747', dict(z=(1.03, 1.08)))], m1); low(cv, t, t0 + 0.2, '结局，为什么差这么多？', size=P(76, 96)); return
    if t < m4:
        bgshot(cv, t, 'sw_ramp', m1, m4, 0.20); B = P([(80, 300, 1000, 790), (80, 830, 1000, 1320)], [(90, 180, 930, 850), (990, 180, 1830, 850)]); k1, k2 = on(t, m1), on(t, m2)
        S1 = (('它的习惯', m1 + 0.3), ('天天帮它省钱', WT('c7', '天天在帮') - 0.1), ('对手降价，也扛得住', WT('c7', '对手降价') - 0.1)); S2 = (('热情，也是真的', WT('c7', '热情也是') - 0.1), ('光有热情，不够', m3), ('挡不住债，和对手降价', WT('c7', '挡不住') - 0.1))
        for (x0, y0, x1, y1), nm, c, k, S in ((B[0], '西南航空', GOLD, k1, S1), (B[1], '人民捷运', PINK, k2, S2)):
            card(cv, x0, y0, x1, y1, (0.045, 0.055, 0.08), 0.9 * k, c, r=26, w=3, glow=0.35); label(cv, nm, (x0 + x1) / 2, y0 + P(58, 72), P(48, 56), c, k, 'sans_black'); xs = (x0 + x1) / 2; gy = P(130, 176); ys = y0 + P(164, 210)
            for i, (s, ts) in enumerate(S):
                kk = on(t, ts); y = ys + i * gy; bad = c is PINK and i > 0; cc = (GOLD if c is GOLD else SKY) if not bad else RED; w = P(760, 700); hh = P(42, 58); card(cv, xs - w / 2, y - hh, xs + w / 2, y + hh, mix(cc, INK, 0.80), 0.95 * kk, cc, r=16, w=3); label(cv, s, xs, y, P(54, 58), WHITE, kk, 'sans_black')
                if i < 2: k3 = on(t, S[i + 1][1]); garrow(cv, (xs, y + hh + 3), (xs, y + gy - hh - 3), k3, k3, LINE if not (c is PINK) else RED, 5, 16)
        return
    if t < m5: deep(cv, t); y = P(560, 380); label(cv, '第三问', CX, y - P(150, 140), P(56, 58), GOLD, on(t, m4), 'sans_black'); big(cv, '这个习惯，怎么', CX, y, P(112, 130), on(t, m4 + 0.3), WHITE); big(cv, '一步一步，变成钱？', CX, y + P(160, 170), P(104, 130), on(t, HIT['how'] - 0.1), GOLD, GOLDG); band(cv, t, P(60, 260), P(1020, 1660), P(1010, 760), P(90, 60), on(t, m4 + 0.3), 1.0, 3, GOLD, 4); return
    deep(cv, t); y = P(660, 420); label(cv, '说不清？', CX, y - P(170, 160), P(72, 80), WHITE, on(t, m5), 'sans_black'); big(cv, '可能只是好文化，', CX, y, P(112, 130), on(t, WT('c7', '它可能只是') - 0.1), WHITE); big(cv, '还不是护城河', CX, y + P(160, 170), P(120, 142), on(t, WT('c7', '还不是护城河') - 0.1), PINK)


# ───────────────── 05 楼下的包子铺 ─────────────────
def bunshop(cv, x, y, s, a, name_, lit=1.0, steam=0.0, t=0.0, people=0, pcol=WHITE):
    """一间包子铺（自绘）：(x,y) 是门脸底边中点，s=1 时宽 420"""
    if a <= 0.003: return
    w, h = 420 * s, 330 * s; x0, x1 = x - w / 2, x + w / 2; yt = y - h; dk = 0.45 + 0.55 * lit; q = lambda c: tuple(v * dk for v in c)
    def R(ax, ay, bx, by, c, al=1.0, r=4): L = layer(); rect(L, ax, ay, bx, by, r=r); fill(cv, L, q(c), a * al)
    g0_ = _e.GMASK; _e.GMASK = None
    R(x0, yt + 70 * s, x1, y, (0.42, 0.33, 0.27)); R(x0 + 22 * s, yt + 140 * s, x1 - 130 * s, y - 70 * s, (1.0, 0.86, 0.58)); R(x1 - 108 * s, yt + 140 * s, x1 - 22 * s, y, (0.24, 0.18, 0.15)); R(x0 + 10 * s, y - 72 * s, x1 - 122 * s, y - 52 * s, (0.62, 0.48, 0.36))
    for i in range(2):
        for j in range(3 - i): bx = x0 + (90 + 130 * i) * s; by = y - (92 + 30 * j) * s; R(bx - 52 * s, by - 13 * s, bx + 52 * s, by + 13 * s, (0.80, 0.58, 0.34), r=6)
    n = 8
    for i in range(n): ax = x0 - 14 * s + i * (w + 28 * s) / n; R(ax, yt + 84 * s, ax + (w + 28 * s) / n, yt + 128 * s, (0.86, 0.24, 0.18) if i % 2 == 0 else (0.95, 0.92, 0.86), r=2)
    _e.GMASK = g0_; R(x0 - 14 * s, yt, x1 + 14 * s, yt + 84 * s, (0.70, 0.15, 0.11), r=10); label(cv, name_, x, yt + 41 * s, 48 * s, (1.0, 0.93, 0.78), a * dk, 'sans_black')
    if steam > 0:
        g0_ = _e.GMASK; _e.GMASK = None
        for i in range(2):
            for j in range(3): u = (t * 0.28 + j / 3 + i * 0.17) % 1; mote(cv, x0 + (90 + 130 * i) * s + 14 * math.sin(u * 5 + i), y - (170 - 34 * i) * s - 130 * s * u, 12 * s * (1 + 2 * u), 0.30 * steam * (1 - u) * a * min(1, u * 5), WHITE, 0)
        _e.GMASK = g0_


def bunpic(cv, k, x0, y0, x1, y1, a, edge=None, z=1.0): panel(cv, k, 0, x0, y0, x1, y1, a, 0, 10, edge, (z, z), r=22)


def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g1', w) - 0.1 for w in ('早上总排队', '揉面', '老板生意好', '可老客人')]
    if t < m3:
        c = [(t0, 'nj_street', {}), (m1, 'bz_shop', dict(z=(1.02, 1.1))), (m2, 'bk_knead', {}), (WT('g1', '包馅') - 0.05, 'bk_shape', {}), (WT('g1', '上笼') - 0.1, 'bz_sd', dict(z=(1.03, 1.12)))]; cut(cv, t, c, m3); low(cv, t, t0 + 0.2, '看看你家楼下', te=m1, size=P(96, 116)); low(cv, t, m1 + 0.1, '总在排队的包子铺', te=m2, size=P(84, 100)); low(cv, t, WT('g1', '隔着玻璃') - 0.1, '看得清清楚楚', '隔着玻璃', size=P(96, 116)); return
    deep(cv, t); (ax, ay), (bx, by) = P(((CX + 90, 810), (CX + 90, 1260)), ((520, 640), (1400, 640))); s = P(1.12, 1.45); k2 = on(t, WT('g1', '开了第二家') - 0.1); bunshop(cv, ax, ay, s, on(t, m3), '包子铺', 1, 1, t); bunshop(cv, bx, by, s, k2, '包子铺', 1, 1, t + 1)
    q = [on(t, WT('g1', w) - 0.1) for w in ('同样的招牌', '同样的方子', '同样的蒸笼')]; f = 1 - on(t, m4 - 0.1, 0.25)
    if VERT:
        label(cv, '老店', 110, ay - 180, 52, GOLD, on(t, m3), 'sans_black'); label(cv, '新店', 110, by - 180, 52, SKY, k2, 'sans_black')
        for i, (w, k) in enumerate(zip(('招牌', '方子', '蒸笼'), q)): label(cv, '同样的' + w, CX + (i - 1) * 320, 350, 50, WHITE, k * f, 'sans_black')
        label(cv, '老客人：总觉得差了一点', CX, 350, 70, PINK, on(t, WT('g1', '总觉得') - 0.1), 'sans_black')
    else:
        label(cv, '老店', ax, ay + 66, 54, GOLD, on(t, m3), 'sans_black'); label(cv, '新店', bx, by + 66, 54, SKY, k2, 'sans_black')
        for i, (w, k) in enumerate(zip(('招牌', '方子', '蒸笼'), q)): label(cv, '同样的' + w, CX + (i - 1) * 360, 840, 54, WHITE, k * f, 'sans_black')
        label(cv, '老客人：总觉得差了一点', CX, 840, 66, PINK, on(t, WT('g1', '总觉得') - 0.1), 'sans_black')


def s_g2(cv, t, t0, t1):
    m1, m2 = WT('g2', '老板自己') - 0.1, WT('g2', '就用那') - 0.1
    if t < m2: deep(cv, t); y = P(620, 420); label(cv, '别人抄不走，也就算了', CX, y - P(150, 150) * on(t, m1 - 0.35, 0.5), P(62, 66) + P(26, 34) * (1 - on(t, m1 - 0.35, 0.5)), WHITE, on(t, t0 + 0.1), 'sans_black'); big(cv, '老板自己抄自己，', CX, y, P(116, 140), on(t, m1), WHITE); big(cv, '也抄不走？', CX, y + P(160, 180), P(140, 168), on(t, HIT['self'] - 0.05), GOLD, GOLDG); return
    deep(cv, t); three(cv, t, on(t, m2, 0.2), [on(t, m2 + 0.15 + 0.18 * i) for i in range(3)], title_='用三个问题，问一问')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('g3', w) - 0.1 for w in ('早上七点半', '偏偏有一笼', '皮皱了', '在老店', '在分店', '倒掉', '要是上次')]
    if t < m2:
        if t < m1: deep(cv, t); three(cv, t, 1, [1, 0, 0]); return
        shot(cv, t, 'bz_shop', m1, m2, z=(1.12, 1.18)); low(cv, t, m1 + 0.1, '门口排着 20 个人', '早上七点半', size=P(88, 108)); return
    if t < m4: shot(cv, t, 'bun_good' if t < m3 - 0.6 else 'bun_bad', m2 if t < m3 - 0.6 else m3 - 0.6, m4, z=(1.0, 1.06), cap=False); k = 'x'; low(cv, t, m2 + 0.15, '偏偏有一笼……', te=m3 - 0.6, size=P(92, 110)); low(cv, t, m3 + 0.05, '皮皱了，个头也缩了', size=P(84, 104), col=PINK); return
    if t < m5:
        deep(cv, t); bunshop(cv, CX if VERT else 520, P(700, 760), P(1.25, 1.7), 1, '老店', 1, 1, t); q = on(t, WT('g3', '这一笼就不卖') - 0.1); x, y = P((CX, 900), (1370, 400)); label(cv, '老板看一眼：', x, y, P(66, 72), WHITE, on(t, WT('g3', '老板看一眼') - 0.1), 'sans_black'); big(cv, '这一笼，不卖了', x, y + P(140, 150), P(112, 124), q, GOLD, GOLDG); label(cv, '“请等下一笼。”', x, y + P(270, 290), P(60, 66), GOLD_HI, on(t, WT('g3', '请等下') - 0.1), 'sans_black'); return
    deep(cv, t); gone = on(t, m7); bunshop(cv, CX if VERT else 520, P(700, 760), P(1.25, 1.7), 1, '分店', 1 - 0.35 * gone, 1, t); x, y = P((CX, 900), (1370, 380)); q = xfade(t, m7 + 0.05); label(cv, '老板不在，店员自己拿主意', x, y, P(60, 58), WHITE, on(t, m5 + 0.1) * q[0], 'sans_black'); big(cv, '“倒掉，会不会', x, y + P(150, 150), P(92, 104), on(t, m6) * q[0], GOLD); big(cv, '扣我的钱？”', x, y + P(280, 290), P(92, 104), on(t, HIT['wage'] - 0.1) * q[0], GOLD); label(cv, '上次有人倒了，挨了骂', x, y, P(64, 66), PINK, q[1], 'sans_black'); big(cv, '今天这一笼，', x, y + P(150, 150), P(96, 110), on(t, WT('g3', '那今天') - 0.1), WHITE); big(cv, '多半就卖出去了', x, y + P(280, 290), P(96, 110), on(t, HIT['sold2'] - 0.1), PINK)


def s_g4(cv, t, t0, t1):
    m1, m2, m3 = [WT('g4', w) - 0.1 for w in ('可只皱了', '规定写不尽', '老客人觉得')]
    deep(cv, t); a = on(t, t0, 0.3); bx = P((30, 440, 1050, 1290), (110, 290, 1810, 876)); bunpic(cv, 'bun_row_' + _o, *bx, a); w, h = bx[2] - bx[0], bx[3] - bx[1]; zn = lambda x0, y0, x1, y1: (bx[0] + w * x0, bx[1] + h * y0, bx[0] + w * x1, bx[1] + h * y1)
    k = on(t, t0 + 0.4); q = xfade(t, m2 + 0.05); q2 = xfade(t, m3 + 0.05); y = P(350, 220); label(cv, '规定：皮皱了的，不许卖', CX, y, P(72, 76), WHITE, k * q[0], 'sans_black'); label(cv, '规定写不尽，要看人怎么选', CX, y, P(70, 76), GOLD, q[1] * q2[0], 'sans_black'); label(cv, '差的那一点，往往就在这里', CX, y, P(70, 76), GOLD, q2[1], 'sans_black')
    f = on(t, m1)
    for (zx0, zy0, zx1, zy1), s, c, kk, ly in ((P(zn(0.05, 0.225, 0.95, 0.475), zn(0.03, 0.33, 0.495, 0.68)), '不许卖', PINK, k, P(bx[1] + h * 0.225 - 44, bx[1] + h * 0.80)), (P(zn(0.005, 0.505, 0.645, 0.83), zn(0.505, 0.33, 0.805, 0.68)), '皱一点点，算不算？', GOLD, f, P(bx[1] + h * 0.83 + 52, bx[1] + h * 0.80))):
        L = layer(); rect(L, zx0, zy0, zx1, zy1, fill=False, w=6, r=22); stroke_layer(cv, L, c, kk, glow=0.5); label(cv, s, (zx0 + zx1) / 2 if not VERT else CX if c is PINK else (zx0 + zx1) / 2, ly, P(56, 54), c, kk, 'sans_black')
    label(cv, '包子为三维示意', P(1030, 1800), P(1338, 900), 24, MUTE, a, 'sans_med', 'r')


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g5', w) - 0.1 for w in ('管发面的', '要是变了', '要是徒弟', '这本事')]
    if t < m1: deep(cv, t); three(cv, t, 1, [1, 1, 0]); return
    c = [(m1, 'bk_dough', {}), (WT('g5', '包子还是') - 0.1, 'bk_knead', dict(off=5)), (m3, 'bk_flour', {}), (WT('g5', '这盆面不行') - 0.2, 'bk_shape', {})]; cut(cv, t, c, t1); low(cv, t, m1 + 0.1, '师傅，请假三天', '管发面的', te=WT('g5', '包子还是') - 0.1, size=P(92, 110)); low(cv, t, WT('g5', '包子还是'), '还是那个口感吗？', te=m2, size=P(92, 110)); low(cv, t, m2 + 0.05, '变了：长在他一个人手上', te=m3, size=P(72, 90), col=PINK); low(cv, t, m3 + 0.05, '徒弟，也会看面、摸面', te=WT('g5', '这盆面不行') - 0.2, size=P(76, 94)); low(cv, t, WT('g5', '这盆面不行') - 0.1, '“这盆面，不行。”', '徒弟也敢说', te=m4, size=P(92, 110)); low(cv, t, m4 + 0.05, '长在了店里', '这本事', size=P(110, 130), grad=GOLDG, col=GOLD)


def queue(cv, x0, y, n, dx, s, a, col):
    for i in range(12):
        k = clamp(n - i)
        if k > 0: icon(cv, 'person', x0 + i * dx, y - 14 * (1 - k), s, col, a * k)


def s_g6(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g6', w) - 0.1 for w in ('倒掉一笼', '要是街坊', '要是老客人', '那只能')]
    if t < m1: deep(cv, t); three(cv, t, 1, [1, 1, 1]); return
    if t < m2: shot(cv, t, 'bun_bad', m1, m2, z=(1.0, 1.05), gain=0.8, cap=False); low(cv, t, m1 + 0.1, '今天，肯定是亏的', '倒掉一笼包子', size=P(92, 110), col=PINK); return
    deep(cv, t); f = on(t, m3); Q = P([(330, 0), (830, 0)], [(180, 0), (520, 0)]); s = P(0.72, 0.68); ka, kb = on(t, m2), on(t, m3); na = 3 + 9 * lin(t, WT('g6', '天天来') - 0.1, HIT['earn'] + 0.2); X = P(790, 470)
    for i, (nm, n, k, ts, r1, r2, c) in enumerate((('街坊信得过你', na, ka, HIT['earn'] - 0.1, '天天来，还带着人来', '这笔钱，挣回来了', GOLD), ('客人没多一个', 3, kb, m4, '说明老板厚道', '还不能说是好生意', PINK))):
        y0 = Q[i][0]; x0, x1 = P((60, 1020), (170, 1750)); h = P(450, 310); card(cv, x0, y0, x1, y0 + h, (0.05, 0.06, 0.09), 0.92 * k, c, r=26, w=3, glow=0.3); 
        if VERT:
            bunshop(cv, 235, y0 + 300, 0.62, k, '包子铺', 1, 1, t); queue(cv, 420, y0 + 246, n, 50, 88, k, mix(c, WHITE, 0.3)); label(cv, nm, 380, y0 + 80, 54, c, k, 'sans_black', 'l'); label(cv, r1 if i == 0 else r1, 380, y0 + 146 if False else y0 + 150, 42, WHITE, on(t, WT('g6', '天天来') - 0.1) if i == 0 else on(t, WT('g6', '老板厚道') - 0.1), 'sans_bold', 'l'); label(cv, r2, CX, y0 + 380, 62, c, on(t, ts) if i == 0 else on(t, WT('g6', '还说明不了') - 0.1), 'sans_black')
        else:
            bunshop(cv, 380, y0 + 275, 0.72, k, '包子铺', 1, 1, t); queue(cv, 610, y0 + 220, n, 48, 96, k, mix(c, WHITE, 0.3)); label(cv, nm, 566, y0 + 84, 60, c, k, 'sans_black', 'l'); label(cv, r1, 1000, y0 + 84, 48, WHITE, on(t, WT('g6', '天天来') - 0.1) if i == 0 else on(t, WT('g6', '老板厚道') - 0.1), 'sans_bold', 'l') ; label(cv, r2, 1715, y0 + 206 if i else y0 + 262, 56 if i else 50, c, on(t, ts) if i == 0 else on(t, WT('g6', '还说明不了') - 0.1), 'sans_black', 'r')


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('g7', w) - 0.1 for w in ('先别急着', '先从第一家', '一个月以后', '说明你的', '这时候')]
    if t < m2: shot(cv, t, 'nj_street', t0, m2, off=5); low(cv, t, t0 + 0.2, '想开第二家店？', te=m1, size=P(100, 120)); low(cv, t, m1 + 0.1, '先别急着找铺面', size=P(92, 110)); return
    deep(cv, t); u = lin(t, m2 + 0.6, m3 + 0.5); d = int(30 * ease(u)); tw = on(t, m5); s = P(1.15, 1.36); ax, ay = P((CX, 830), (960 - 430 * tw, 735)); bx, by = P((CX, 1275), (1390, 735)); bunshop(cv, ax, ay, s, on(t, m2, 0.3), '第一家店', 1, 1, t); c1 = 1 - on(t, m3 - 0.3, 0.25)
    X, Y = P((CX, 1070), (1560, 460)); c0 = on(t, m2 + 0.35) * (1 - on(t, WT('g7', '要是味道') - 0.1, 0.3))
    if c0 > 0: card(cv, X - 150, Y - 160, X + 150, Y + 160, (0.95, 0.94, 0.91), c0, None, r=18); L = layer(); rect(L, X - 150, Y - 160, X + 150, Y - 90, r=18); fill(cv, L, (0.78, 0.18, 0.14), c0); label(cv, '老板不在', X, Y - 126, 40, WHITE, c0, 'sans_black', shadow=0); label(cv, '第 %d 天' % max(1, d), X, Y + 34, 66, INKD, c0, 'sans_black', shadow=0)
    k3 = on(t, WT('g7', '队还在排') - 0.2) * (1 - tw); queue(cv, P(150, 330), P(935, 845), 12 * lin(t, WT('g7', '队还在排') - 0.3, WT('g7', '队还在排') + 0.9), P(71, 114), P(92, 104), k3, GOLD)
    y = P(330, 196); q = seq(t, [WT('g7', '要是味道') - 0.05, m4 + 0.05, m5 + 0.05], 0.36); 
    for ss, c, k in zip(('先消失一个月', '味道没变，队还在排？', '本事，长在了店里', '再开第二家，才带得过去'), (GOLD, WHITE, GOLD, GOLD), (q[0] * on(t, m2 + 0.3), q[1], q[2], q[3])): label(cv, ss, CX, y, P(76, 80), c, k, 'sans_black')
    if tw > 0:
        bunshop(cv, bx, by, s, tw, '第二家店', 1, 1, t + 1); g = ease(lin(t, m5 + 0.2, m5 + 1.3))
        if VERT: band(cv, t, 90, 990, 862, 22, g, 1.0, 3, GOLD, 4, k=g)
        else: band(cv, t, ax - 300, bx + 300, 835, 30, g, 1.0, 3, GOLD, 4, k=g)


def s_g8(cv, t, t0, t1):
    m1 = WT('g8', '挑老板不在') - 0.1
    if t < m1: shot(cv, t, 'diners', t0, m1); low(cv, t, t0 + 0.15, '客人、想投钱的人', '办法更简单', size=P(88, 108)); return
    shot(cv, t, 'bz_sd', m1, t1, z=(1.05, 1.14), gain=0.34, cap=False); y = P(640, 430); big(cv, '挑老板不在的那天，', CX, y, P(106, 136), on(t, m1), WHITE); big(cv, '去吃一次', CX, y + P(170, 190), P(156, 190), on(t, HIT['visit'] - 0.1) if HIT['visit'] > m1 else 1, GOLD, GOLDG)
