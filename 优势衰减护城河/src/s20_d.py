# 第 20 期分镜 · 06 老街上的照相馆（g1–g8）+ 07 清单（v1–v5）+ 08 答案（z1–z4）
def eg(cv, a=1.0): label(cv, '为说明道理设的例子', P(1034, 1880), P(1298, 846), P(30, 28), MUTE, 0.9 * a, 'sans_bold', 'r')


GN = ('冲胶卷', '证件照', '全家福')
def blocks3(cv, t, a, hs, hi=None, notes=(None, None, None), nk=(0, 0, 0)):
    """三门手艺 = 三块冰；hs：剩下的厚度 0–1"""
    xs = P((208, 540, 872), (480, 960, 1440)); w = P(250, 330); yb, hm = P(1080, 710), P(520, 400)
    for i, x in enumerate(xs):
        cur = hi is None or hi == i; k = a * (1.0 if cur else 0.45); L = layer(); rect(L, x - w / 2, yb - hm, x + w / 2, yb, fill=False, w=3, r=14); stroke_layer(cv, L, LINE, k * 0.8); h = hm * hs[i]
        if h > 8: icefill(cv, x - w / 2 + 4, yb - h, x + w / 2 - 4, yb - 4, k, t)
        label(cv, GN[i], x, yb + P(58, 54), P(60, 62), WHITE if cur else MUTE, k, 'sans_black')
        if notes[i] and nk[i] > 0.01: big(cv, notes[i], x, yb - hm / 2, P(74, 84), nk[i] * a, (PINK, PINK, GOLD)[i])


def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('g1', '老街上', '假设老板', '早些年', '拍证件照', '拍全家福', '会打光', '冲印的机器', '这条街上')
    C = [(t0, 'ps_g1', {}), (m2, 'ps_g4', {}), (m3, 'pg_tray', dict(off=4.0)), (m4, 'pg_girl', {}), (m5, 'pg_fam', {}), (m6, 'pg_light', {}), (m7, 'ml_fr', {}), (m8, 'ps_g2', {})]; cut(cv, t, C, t1)
    for ts, te, s, k_, c in ((m1, m2, '老街上，有一家照相馆', None, WHITE), (m2, m3, '老秦的店，开了三十年', '假设老板姓秦', WHITE), (m3, m4, '冲胶卷', '街坊都来他这里', WHITE), (m4, m5, '拍证件照', '街坊都来他这里', WHITE), (m5, m6, '拍全家福', '街坊都来他这里', WHITE), (m6, m7, '会打光的人，少', None, WHITE), (m7, m8, '冲印的机器，又贵', None, WHITE), (m8, None, '这条街上，只有他一家', None, GOLD)): low(cv, t, ts + 0.02, s, k_, te=None if te is None else te - 0.02, col=c, size=P(78, 90))
    eg(cv, on(t, t0 + 0.3))


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g2', '冲胶卷', '平常人家', '证件照', '照片还是', '可是很多人', '换个底色', '就不进'); h1 = 1 - ease(lin(t, WT('g2', '化掉了') - 0.3, WT('g2', '化掉了') + 0.8)); h2 = 1 - 0.8 * ease(lin(t, WT('g2', '绕开了') - 0.45, WT('g2', '绕开了') + 0.35)); m4 += 0.75
    if t < m2 or m3 <= t < m4:
        deep(cv, t); a = on(t, t0 + 0.05, 0.3) if t < m2 else on(t, m3, 0.3); title(cv, '老秦的三块冰', a, WHITE, P(360, 190), P(70, 76)); blocks3(cv, t, a, (h1 if t >= m1 else 1, h2, 1), None if t < m1 else 0 if t < m3 else 1, ('化掉了', '绕开了', None), (on(t, WT('g2', '化掉了')), on(t, WT('g2', '绕开了') + 0.12), 0)); eg(cv, a); return
    if t < m3: shot(cv, t, 'pg_neg', m2, m3, off=2.2); low(cv, t, m2 + 0.02, '平常人家，早不用胶卷了', size=P(74, 84)); eg(cv); return
    if t < m5: shot(cv, t, 'printer', m4, m5); low(cv, t, m4 + 0.02, '照片，还是要用'); eg(cv); return
    # 手机上给一张剪影证件照换底色
    deep(cv, t); a = on(t, m5, 0.3); X = P(CX, 640); x0, y0, x1, y1, s = phone(cv, X, P(790, 500), P(880, 730), a); ink(cv, '证件照', x0 + 34 * s, y0 + 90 * s, 46 * s, a); q = ease(lin(t, m6 + 0.1, m6 + 0.5)); bg = mix((0.93, 0.93, 0.92), (0.25, 0.52, 0.86), q); ax0, ax1 = x0 + 74 * s, x1 - 74 * s; ay0 = y0 + 150 * s; ay1 = ay0 + (ax1 - ax0) * 1.36
    L = layer(); rect(L, ax0, ay0, ax1, ay1, r=8); fill(cv, L, bg, a); mk = L.copy(); xm = (ax0 + ax1) / 2; r = (ax1 - ax0) * 0.19; L = layer(); cv2.ellipse(L, (int(xm), int(ay1 + r * 0.2)), (int(r * 2.05), int(r * 3.72)), 0, 0, 360, 1.0, -1, cv2.LINE_AA); fill(cv, L * mk, (0.16, 0.20, 0.28), a); L = layer(); rect(L, xm - r * .42, ay0 + r * 2.6, xm + r * .42, ay0 + r * 3.7, r=10); fill(cv, L, (0.80, 0.62, 0.50), a); L = layer(); cv2.ellipse(L, (int(xm), int(ay0 + r * 2.05)), (int(r * 0.86), int(r * 1.08)), 0, 0, 360, 1.0, -1, cv2.LINE_AA); fill(cv, L, (0.90, 0.72, 0.60), a); L = layer(); cv2.ellipse(L, (int(xm), int(ay0 + r * 1.62)), (int(r * 0.94), int(r * 0.86)), 0, 180, 360, 1.0, -1, cv2.LINE_AA); fill(cv, L, (0.10, 0.10, 0.12), a)
    for i, c in enumerate(((0.93, 0.93, 0.92), (0.25, 0.52, 0.86), (0.82, 0.22, 0.20))):
        cx, cy = x0 + (x1 - x0) * (0.26 + 0.24 * i), ay1 + 84 * s; L = layer(); circle(L, (cx, cy), 34 * s, fill=True); fill(cv, L, c, a); on_ = (1 - q) if i == 0 else q if i == 1 else 0; L = layer(); circle(L, (cx, cy), 43 * s, w=5); stroke_layer(cv, L, GOLD if on_ > .5 else (0.72, 0.74, 0.78), a)
    box(cv, x0 + 74 * s, y1 - 150 * s, x1 - 74 * s, y1 - 62 * s, (0.20, 0.72, 0.42), a, 40 * s); ink(cv, '保存', (x0 + x1) / 2, y1 - 106 * s, 40 * s, a, (1, 1, 1), 'c')
    tapdot(cv, x0 + (x1 - x0) * 0.50, ay1 + 84 * s, t, m6 + 0.1)
    if VERT: S_ = seq(t, [m6, m7]); [title(cv, s_, a * f, c, 270, 66) for (s_, c), f in zip((('拿手机一拍', WHITE), ('换个底色', GOLD), ('就不进他的店门了', PINK)), S_)]
    else: [label(cv, s_, 1290, 380 + 130 * i, 76, c, on(t, ts), 'sans_black') for i, (s_, c, ts) in enumerate((('拿手机一拍', WHITE, m5 + 0.1), ('换个底色', GOLD, m6), ('就不进他的店门了', PINK, m7)))]
    eg(cv, a)


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g3', '拍照，如今', '手机里', '最值钱', '不再是', '而是有人', '再让板着', '笑出来')
    if t < m1: deep(cv, t); a = on(t, t0 + 0.05, 0.3); title(cv, '拍全家福呢？', a, WHITE, P(360, 190), P(70, 76)); blocks3(cv, t, a, (0, 0.2, 1), 2); eg(cv, a); return
    if t < m3: cut(cv, t, [(m1, 'cakeph', {}), (m2, 'family_call', {})], m3); low(cv, t, m1 + 0.02, '拍照，人人都会', te=m2 - 0.02); low(cv, t, m2 + 0.02, '手机里，存着几千张'); eg(cv); return
    if t < m4: deep(cv, t); a = on(t, m3, 0.3); u = ease(lin(t, WT('g3', '搬走了') - 0.6, WT('g3', '搬走了') + 0.4)); xs = P((280, 800), (600, 1320)); y = P(800, 500); title(cv, '最值钱的那一块，搬走了', a, GOLD, P(380, 200), P(70, 78)); s = P(230, 230)
    if t < m4:
        for x, ic, s_, k in ((xs[0], 'photo_camera', '把人拍下来', 1 - u), (xs[1], 'groups', '把一家人安排好', u)): icon(cv, ic, x, y, s, mix((0.40, 0.44, 0.52), WHITE, k), a); label(cv, s_, x, y + P(200, 180), P(52, 58), mix(MUTE, WHITE, k), a, 'sans_black')
        gx, gy = xs[0] + (xs[1] - xs[0]) * u, y - P(150, 0) * math.sin(math.pi * u) * P(1.4, 0) - P(0, 120) * math.sin(math.pi * u); L = layer(); circle(L, (gx, gy), P(150, 150), w=6); stroke_layer(cv, L, GOLD, a, glow=1.2); eg(cv, a); return
    cut(cv, t, [(m4, 'cm_big', {}), (m5, 'fam_tab', {}), (m6, 'alb_old', {}), (m7, 'fam_tab', dict(off=3.4))], t1); low(cv, t, m4 + 0.02, '不再是，把人拍下来', te=m5 - 0.02); low(cv, t, m5 + 0.02, '把一家老小，安排妥当', te=m6 - 0.02); low(cv, t, m6 + 0.02, '让板着脸的爷爷', te=m7 - 0.02); low(cv, t, m7 + 0.02, '笑出来', col=GOLD, size=P(110, 120)); eg(cv)


def canister(cv, x, y, h, a):
    """一卷胶卷（示意）"""
    if a <= 0.003: return
    w = h * 0.72; L = layer(); rect(L, x - w * .5, y - h * .40, x + w * .5, y + h * .42, r=4); fill(cv, L, (0.95, 0.74, 0.22), a); L = layer(); rect(L, x - w * .5, y - h * .02, x + w * .5, y + h * .22); fill(cv, L, (0.80, 0.22, 0.16), a); L = layer(); rect(L, x - w * .56, y - h * .50, x + w * .56, y - h * .36, r=2); rect(L, x - w * .56, y + h * .38, x + w * .56, y + h * .52, r=2); rect(L, x - w * .16, y - h * .68, x + w * .16, y - h * .48, r=2); fill(cv, L, (0.16, 0.17, 0.20), a); L = layer(); rect(L, x - w * .56, y - h * .50, x + w * .56, y - h * .36, fill=False, w=1, r=2); stroke_layer(cv, L, (0.6, 0.6, 0.65), a)


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g4', '倒回去', '附近的学校', '老秦数钱', '可是柜台', '已经连着', '收入没有', '胶卷告诉')
    if t < m1: ask(cv, t, 0, on(t, t0 + 0.05), t0 - 1); return
    if t < m3: cut(cv, t, [(m1, 'ps_g1', dict(z=(1.12, 1.2))), (m2, 'pg_cam', {})], m3); low(cv, t, m1 + 0.05, '生意最好的那一年', te=m2 - 0.02); low(cv, t, m2 + 0.02, '学校，都来拍毕业照'); eg(cv); return
    deep(cv, t); a = on(t, m3, 0.3); X0, X1 = P(90, 400), P(990, 1520); yb, hm = P(780, 480), P(320, 190); u = (X1 - X0) / 5; y2 = P(960, 620); kf = on(t, m4)
    for i, v in enumerate((0.52, 0.60, 0.70, 0.84, 1.0)):
        q = ease(lin(t, m3 + 0.14 * i, m3 + 0.5 + 0.14 * i)); x = X0 + u * (i + .5); L = layer(); rect(L, x - u * .30, yb - hm * v * q, x + u * .30, yb, r=8); fill(cv, L, GOLD, a * (1 - 0.35 * kf)); n = (9, 8, 6, 4, 3)[i]; k = ease(lin(t, m4 + 0.2 + 0.28 * i, m4 + 0.5 + 0.28 * i))
        for j in range(n):
            xx, yy = x + (j % 3 - 1) * P(42, 50), y2 + P(186, 154) - (j // 3) * P(56, 52); canister(cv, xx, yy, P(44, 40), a * k)
    L = layer(); line(L, (X0, yb), (X1, yb), 4); line(L, (X0, y2 + P(214, 180)), (X1, y2 + P(214, 180)), 4); stroke_layer(cv, L, LINE, a); label(cv, '一年的收入 ↑', X0 - 14, yb - hm - P(30, 24), P(48, 48), GOLD, a, 'sans_black', 'l'); label(cv, '柜台上等着冲洗的胶卷 ↓', X0 - 14, y2 - P(40, 46), P(48, 48), SKY, a * kf, 'sans_black', 'l')
    for (s, c), f in zip((('老秦数钱，数得高兴', WHITE), ('收入没有告诉他的事', WHITE), ('胶卷，告诉他了', SKY)), seq(t, [m6, m7])): title(cv, s, a * f, c, P(330, 160), P(70, 74))
    eg(cv, a)


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4 = M('g5', '他先花大钱', '机器是好机器', '可是要冲', '这是补冰')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), t0 - 1); return
    if t < m4: cut(cv, t, [(m1, 'ml_nor', {}), (m2, 'fj_lab', {}), (m3, 'pg_view', {})], m4); low(cv, t, m1 + 0.05, '花大钱，换一台冲印机', te=m2 - 0.02); low(cv, t, m2 + 0.02, '机器，是好机器', te=m3 - 0.02); low(cv, t, m3 + 0.02, '要冲的胶卷，越来越少', col=PINK); eg(cv); return
    pump(cv, t, m4); sayp(cv, t, m4, ['这是', '「补冰」'])


def fig(cv, x, yb, h, col, a, bend=0.0, hair=None, skirt=False):
    """一个站着的人（剪影玩偶，不是真人）"""
    r = h * 0.105; w = h * 0.155; hx = x + bend * h; hy = yb - h + r; L = layer(); cv2.fillPoly(L, [np.int32([(x - w * .62 + bend * h * .7, yb - h + r * 2.35), (x + w * .62 + bend * h * .7, yb - h + r * 2.35), (x + w * (1.05 if skirt else .72), yb - h * (0.18 if skirt else 0.40)), (x - w * (1.05 if skirt else .72), yb - h * (0.18 if skirt else 0.40))])], 1.0, cv2.LINE_AA); rect(L, x - w * .60, yb - h * .45, x - w * .08, yb, r=6); rect(L, x + w * .08, yb - h * .45, x + w * .60, yb, r=6); fill(cv, L, col, a); L = layer(); circle(L, (hx, hy), r, fill=True); fill(cv, L, (0.93, 0.77, 0.64), a)
    if hair: L = layer(); cv2.ellipse(L, (int(hx), int(hy - r * .18)), (int(r * 1.08), int(r * 0.98)), 0, 180, 360, 1.0, -1, cv2.LINE_AA); fill(cv, L, hair, a)


def famshot(cv, x0, y0, x1, y1, n, a, lab=True):
    """第 n 年的全家福：同一块背景布，孩子长高、老人变老"""
    if a <= 0.003: return
    u = (n - 1) / 9; w, h = x1 - x0, y1 - y0; e = max(3, w * 0.03); box(cv, x0 - e, y0 - e, x1 + e, y1 + e * 3.4, (0.95, 0.94, 0.90), a, 4); L = layer(); rect(L, x0, y0, x1, y1); fill(cv, L, (0.46, 0.14, 0.16), a)
    for i in range(9): xx = x0 + w * (i + .5) / 9; L = layer(); rect(L, xx - w * .018, y0, xx + w * .018, y0 + h * .86); fill(cv, L, (0.34, 0.09, 0.11), a * 0.8)
    L = layer(); rect(L, x0, y0 + h * .84, x1, y1); fill(cv, L, (0.30, 0.22, 0.17), a); yb = y0 + h * 0.95; G = mix((0.30, 0.30, 0.32), (0.93, 0.93, 0.93), u); H_ = h * .72
    fig(cv, x0 + w * .16, yb, H_ * (0.86 - .07 * u), (0.30, 0.36, 0.44), a, 0.035 * u, G); fig(cv, x0 + w * .84, yb, H_ * (0.80 - .06 * u), (0.46, 0.34, 0.50), a, -0.035 * u, G, True); fig(cv, x0 + w * .36, yb, H_ * 0.94, (0.18, 0.34, 0.56), a, 0, (0.12, 0.11, 0.12)); fig(cv, x0 + w * .64, yb, H_ * 0.88, (0.78, 0.44, 0.24), a, 0, (0.16, 0.11, 0.09), True); fig(cv, x0 + w * .50, yb + h * .012, H_ * (0.34 + .54 * u), (0.94, 0.76, 0.28), a, 0, (0.12, 0.10, 0.10))
    if lab: ink(cv, '第 %d 年' % n, (x0 + x1) / 2, y1 + e * 1.7, max(16, e * 1.9), a, (0.20, 0.18, 0.16), 'c')


def s_g6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('g6', '谁家来拍', '请他们明年', '还站在', '孩子一年', '老人一年', '有的人家', '就舍不得', '这是加厚')
    if t < m1: shot(cv, t, 'cm_big', t0, m1, off=4.0); low(cv, t, t0 + 0.3, '后来，他做了一件小事', '没花多少钱'); eg(cv); return
    if t < m2: shot(cv, t, 'pg_ret', m1, m2); low(cv, t, m1 + 0.05, '留一张底', '谁家来拍全家福'); eg(cv); return
    if t < m8:
        deep(cv, t); a = on(t, m2, 0.3); G_ = (m4 - 0.05, HIT['y10']); n = 1 + 9 * lin(t, G_[0] + 0.4, G_[1] + 0.1); i = int(n + 1e-6); i = min(10, max(1, i)); z = ease(lin(t, m7 - 0.1, m7 + 0.7)); X, Y, w, h = CX, P(760, 505), P(800, 690), P(600, 460)
        cols = P(2, 5); gw, gh = P(300, 250), P(136, 168)
        if z < 0.5: f = 1 - 2 * z; famshot(cv, X - w / 2, Y - h / 2, X + w / 2, Y + h / 2, i, a * f)
        else:
            f = 2 * z - 1
            for j in range(10):
                c, r = j % cols, j // cols; xx, yy = X + (c - (cols - 1) / 2) * P(430, 318), P(466, 400) + r * P(174, 262); famshot(cv, xx - gw / 2, yy - gh / 2, xx + gw / 2, yy + gh / 2, j + 1, f, not VERT)
        fl = 0 if t < G_[0] else max(0, 1 - ((n % 1) * (G_[1] - G_[0]) / 9) / 0.10) * (1 if 1 < i and n < 10 else 0)
        if fl > 0: L = layer(); rect(L, X - w / 2, Y - h / 2, X + w / 2, Y + h / 2); fill(cv, L, (1, 1, 1), 0.45 * fl * a)
        for (s, c), q in zip((('请他们明年再来', WHITE), ('还是同一块背景布', GOLD), ('孩子，一年比一年高', WHITE), ('老人，一年比一年老', WHITE), ('拍到第十年', GOLD), ('就舍不得换地方了', GOLD)), seq(t, [m3, m4, m5, m6, m7])): title(cv, s, a * q, c, P(330, 160), P(70, 74))
        eg(cv, a); return
    grow(cv, t, 5.2 + 1.8 * ease(lin(t, m8 - 0.1, t1))); say(cv, t, m8, ['这是', '「加厚」'])


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('g7', '冲印机', '当废铁', '剩下的', '会逗人笑', '还有一柜子', '和认得', '这些', '换一种', '照样')
    if t < m1: ask(cv, t, 2, on(t, t0 + 0.05), t0 - 1); return
    if t < m3: shot(cv, t, 'ml_nor', m1, m3, gain=0.8); low(cv, t, m1 + 0.05, '冲印机', te=m2 - 0.02); low(cv, t, m2 + 0.02, '当废铁，卖了', col=PINK); eg(cv); return
    if t < m7: cut(cv, t, [(m3, 'st_red', {}), (m4, 'ki_end', dict(off=3.0)), (m5, 'pg_neg', dict(off=3.5)), (m6, 'hs_door', {})], m7); low(cv, t, m3 + 0.05, '会打光', '剩下的', te=m4 - 0.02); low(cv, t, m4 + 0.02, '会逗人笑', '剩下的', te=m5 - 0.02); low(cv, t, m5 + 0.02, '一柜子老底片', '剩下的', te=m6 - 0.02); low(cv, t, m6 + 0.02, '认得他的街坊', '剩下的'); eg(cv); return
    deep(cv, t); a = on(t, m7, 0.3); its = (('light_mode', '会打光', GOLD), ('sentiment_satisfied', '会逗人笑', ORANGE), ('photo_library', '一柜子老底片', SKY), ('groups', '认得他的街坊', TEAL)); u0, u1 = xfade(t, m9, 0.35); title(cv, '换一种相机', a * u0, WHITE, P(340, 180), P(72, 76)); title(cv, '照样，有人要', u1, GOLD, P(340, 180), P(80, 84)); rows3(cv, t, [(ic, s, m7 + 0.1 * i, c) for i, (ic, s, c) in enumerate(its)], P(520, 320), gap=P(186, 142), h=P(150, 118), size=P(62, 62)); eg(cv, a)


def s_g8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g8', '可是它靠', '已经换过', '所以，看一家', '先问一句', '今天的客人', '图的是')
    if t < m5: x = WT('g8', '不用先问') - 0.1; cut(cv, t, [(t0, 'ps_g1', {}), (m1, 'pos', {}), (m3, 'ps_g4', dict(z=(1.1, 1.18))), (m4, 'ps_g5', {})], m5); low(cv, t, t0 + 0.1, '店，还是那家店', te=m1 - 0.02); low(cv, t, m1 + 0.02, '靠什么挣钱', te=m2 - 0.02); low(cv, t, m2 + 0.02, '已经换过一遍了', col=GOLD, te=m3 - 0.02); low(cv, t, m3 + 0.02, '看一家老店', te=x - 0.02); low(cv, t, x + 0.02, '不用先问，开了多少年', size=P(76, 86), te=m4 - 0.02); low(cv, t, m4 + 0.02, '先问一句'); eg(cv, fade(t, t0, m3, 0.1, 0.2)); return
    shot(cv, t, 'door_key', m5, t1, gain=0.5); label(cv, '今天的客人推门进来', CX, P(660, 440), P(84, 92), WHITE, on(t, m5), 'sans_black'); z = pop(t, HIT['door8'] - 0.1); big(cv, '图的是什么？', CX, P(830, 600), P(140, 156), z[1], GOLD, GOLDG, scale=z[0])


# ── 清单 ──
CHK = ('看变化：份额和回报', '看替代：有人在用别的吗', '看养护：钱花多了还是少了', '想最坏：还剩下什么')
CHK = ('看变化', '看替代', '看养护', '想最坏'); CSUB = ('份额、回报，五年排一排', '多少客人，在用别的办法', '花的钱，占收入多少', '剩下的，还有没有人要')
def chk(cv, t, i, a, ts):
    """清单页：四条一直在，讲到哪条哪条亮"""
    title(cv, '看一家老牌强者，照着四条查', a, WHITE, P(320, 160), P(60, 66)); y0, g, h = P(420, 240), P(206, 160), P(176, 136); x0, x1 = P(50, 340), P(1030, 1580)
    for j, s in enumerate(CHK):
        k = 1.0 if j < i else on(t, ts) if j == i else 0.0; y = y0 + j * g; c = (SKY, ORANGE, TEAL, GOLD)[j]; cur = 1.0 if j == i else 0.45; card(cv, x0, y, x1, y + h, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k * cur), 0.94 * a, mix(LINE, c, k * cur), r=24, w=3, glow=0.4 * k * (j == i)); big(cv, str(j + 1), x0 + 62, y + h / 2, P(80, 80), a, mix(GDIM, c, k)); al = a * k * (1 if j == i else 0.6); label(cv, s, x0 + 124, y + h / 2, P(60, 62), WHITE, al, 'sans_black', 'l'); label(cv, CSUB[j], x0 + P(340, 380), y + h / 2 + 4, P(44, 46), mix(WHITE, c, 0.4), al, 'sans_bold', 'l')


def s_v1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('v1', '第一，看变化', '把最近', '市场份额', '投进去', '能赚回来', '跟同行比', '差距是在')
    if t < m1: cut(cv, t, [(t0, 'city_n', {}), (WT('v1', '可以照着') - 0.1, 'st_write', {})], m1); low(cv, t, t0 + 0.2, '再看一家老牌的强者', te=WT('v1', '可以照着') - 0.12); low(cv, t, WT('v1', '可以照着') - 0.08, '照着四条，查一遍', col=GOLD); return
    if t < m2: deep(cv, t); chk(cv, t, 0, on(t, m1, 0.3), m1 + 0.1); return
    deep(cv, t); f0, f1 = (1, 0) if t < m4 else (0, 1); a = on(t, m2, 0.3) if t < m4 else on(t, m4, 0.3); X0, X1 = P(110, 380), P(970, 1540); yb, hm = P(1090, 720), P(560, 420); u = (X1 - X0) / 5
    for i in range(5): label(cv, '第%s年' % '一二三四五'[i], X0 + u * (i + .5), yb + P(50, 48), P(38, 42), MUTE, a, 'sans_black')
    L = layer(); line(L, (X0 - 10, yb), (X1 + 10, yb), 4); stroke_layer(cv, L, LINE, a)
    if t < m4:
        title(cv, '最近五年，排成一排', a * xfade(t, m3, 0.35)[0], WHITE, P(330, 170), P(68, 74)); title(cv, '市场份额，升了还是降了？', xfade(t, m3, 0.35)[1], GOLD, P(330, 170), P(68, 74))
        for i, v in enumerate((0.90, 0.86, 0.80, 0.70, 0.58)): q = ease(lin(t, m2 + 0.2 + 0.22 * i, m2 + 0.6 + 0.22 * i)); x = X0 + u * (i + .5); L = layer(); rect(L, x - u * .32, yb - hm * v * q, x + u * .32, yb, r=8); fill(cv, L, mix(SKY, PINK, on(t, m3 + 0.6) * i / 4), a)
    else:
        for (s, c), q in zip((('投进去的每一块钱', WHITE), ('能赚回来多少？', WHITE), ('跟同行比，差距', WHITE), ('在拉大，还是缩小？', GOLD)), seq(t, [m5, m6, m7])): title(cv, s, a * q, c, P(330, 170), P(70, 76))
        k = ease(lin(t, m4 + 0.2, m5 + 0.9)); A, B = (0.92, 0.88, 0.78, 0.66, 0.55), (0.34, 0.36, 0.38, 0.40, 0.42); pa = [(X0 + u * (i + .5), yb - hm * v) for i, v in enumerate(A)]; pb = [(X0 + u * (i + .5), yb - hm * v) for i, v in enumerate(B)]; kb = ease(lin(t, m6, m6 + 0.8)); g = on(t, m7)
        if g > 0.01:
            L = layer(); cv2.fillPoly(L, [np.int32(pa + pb[::-1])], 1.0, cv2.LINE_AA); fill(cv, L, (0.55, 0.80, 0.98), 0.22 * a * g); label(cv, '差距', pa[1][0], (pa[1][1] + pb[1][1]) / 2, P(56, 60), WHITE, a * g, 'sans_black')
        path(cv, pa, GOLD, a, max(k, .01), 9, 0.6); path(cv, pb, MUTE, a, max(kb, .01), 8, 0.3); label(cv, '它', pa[0][0], pa[0][1] - P(54, 50), P(50, 50), GOLD, a * on(t, m4 + 0.4), 'sans_black'); label(cv, '同行', pb[0][0], pb[0][1] + P(56, 52), P(50, 50), WHITE, a * on(t, m6 + 0.2), 'sans_black')
    source(cv, '示意图，不对应具体公司', a)


def s_v2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('v2', '它的客人里', '哪怕那种', '今天还很', '只要用的人', '就要当真')
    if t < m1: deep(cv, t); chk(cv, t, 1, on(t, t0, 0.2), t0 + 0.1); return
    deep(cv, t); a = on(t, m1, 0.3)
    for (s, c), q in zip((('有多少人，在用别的办法？', WHITE), ('哪怕它，今天还很粗糙', WHITE), ('用的人，一年比一年多', ORANGE), ('就要当真', GOLD)), seq(t, [m2, m4, m5])): title(cv, s, a * q, c, P(312, 160), P(68, 74))
    n = 4 + 30 * ease(lin(t, m4, m5 + 0.6)) if t >= m4 else 4 * on(t, m1 + 0.7, 0.6); rk = np.random.default_rng(5).permutation(100)
    hund(cv, a, lambda i: (mix((0.40, 0.45, 0.54), ORANGE, clamp(n - int(rk[i]))), 1.0)); label(cv, '用别的办法的客人', CX, P(1240, 860), P(48, 48), ORANGE, a, 'sans_black'); source(cv, '示意图，不对应具体公司', a)


def s_v3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('v3', '研发', '广告', '补贴', '加起来', '要是钱', '份额却', '那就很可能')
    if t < m1: deep(cv, t); chk(cv, t, 2, on(t, t0, 0.2), t0 + 0.1); return
    if t < m5:
        deep(cv, t); a = on(t, m1, 0.2); x0, x1 = P(90, 380), P(990, 1540); w = x1 - x0; y, h = P(700, 440), P(170, 160); title(cv, '养着它，占收入的多少？', on(t, m4), GOLD, P(400, 230), P(72, 78)); L = layer(); rect(L, x0, y, x1, y + h, r=14); fill(cv, L, (0.17, 0.20, 0.26), a); label(cv, '一年的收入', x0 - 14, y - P(50, 46), P(50, 50), WHITE, a, 'sans_black', 'l'); x = x0
        for s, v, c, ts in (('研发', .17, SKY, m1), ('广告', .13, ORANGE, m2), ('补贴', .12, TEAL, m3)): q = on(t, ts); L = layer(); rect(L, x + 3, y, x + w * v * q - 3 + 1, y + h, r=8); fill(cv, L, c, a * q); label(cv, s, x + w * v / 2, y + h / 2, P(46, 50), (0.08, 0.08, 0.08), a * q, 'sans_black', shadow=0); x += w * v
        q = on(t, m4 + 0.2); L = layer(); line(L, (x0, y + h + 30), (x, y + h + 30), 5); line(L, (x0, y + h + 14), (x0, y + h + 46), 5); line(L, (x, y + h + 14), (x, y + h + 46), 5); stroke_layer(cv, L, GOLD, a * q); label(cv, '养冰的钱', (x0 + x) / 2, y + h + P(90, 86), P(54, 56), GOLD, a * q, 'sans_black'); source(cv, '示意图，不对应具体公司', a); return
    if t < m7:
        deep(cv, t); a = on(t, m5, 0.3); X0, X1 = P(130, 430), P(950, 1490); yb, hm = P(1090, 720), P(560, 420); L = layer(); line(L, (X0, yb), (X1, yb), 4); line(L, (X0, yb), (X0, yb - hm - 20), 4); stroke_layer(cv, L, LINE, a); f = lambda u: 0.22 + 0.62 * u ** 1.3; g = lambda u: 0.80 - 0.56 * u ** 1.2; k1, k2 = ease(lin(t, m5 + 0.1, m5 + 1.1)), ease(lin(t, m6 + 0.05, m6 + 1.0)); pts = lambda F: [(X0 + (X1 - X0) * i / 60, yb - hm * F(i / 60)) for i in range(61)]
        path(cv, pts(f), GOLD, a, max(k1, .01), 10, 0.6); path(cv, pts(g), PINK, a, max(k2, .01), 10, 0.6); label(cv, '花的钱', X0 + P(150, 190), yb - hm * f(.12) + P(60, 56), P(52, 54), GOLD, a * k1, 'sans_black'); label(cv, '份额', X0 + P(110, 140), yb - hm * g(.05) - P(56, 52), P(52, 54), PINK, a * k2, 'sans_black'); u0, u1 = xfade(t, m6, 0.35); title(cv, '钱，越花越多', a * u0, GOLD, P(340, 170), P(74, 78)); title(cv, '份额，却越来越小', a * u1, PINK, P(340, 170), P(74, 78)); source(cv, '示意图，不对应具体公司', a); return
    pump(cv, t, m7); sayp(cv, t, m7, ['很可能', '是在「补冰」'])


def s_v4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('v4', '天气真的', '它手里', '有没有哪一样', '最后，别忘了', '要是按冰', '你买到的', '可能只是')
    if t < m1: deep(cv, t); chk(cv, t, 3, on(t, t0, 0.2), t0 + 0.1); return
    if t < m4: ice(cv, t, 1.3 - 1.1 * ease(lin(t, m1, m3 + 0.5))); say(cv, t, m1, ['天气，', '真的变了'], WHITE, te=m2 - 0.05); say(cv, t, m2, ['手里剩下的', '别人还肯出钱要吗']) if VERT else say(cv, t, m2, ['手里剩下的', '还有人要吗？']); return
    h = 1.7 - 1.1 * ease(lin(t, m6 - 0.3, t1 - 0.4)); 
    if t < m5: deep(cv, t); label(cv, '最后', CX, P(560, 330), P(66, 70), MUTE, on(t, m4), 'sans_black'); z = pop(t, WT('v4', '价钱') - 0.1); big(cv, '别忘了价钱', CX, P(760, 510), P(150, 170), z[1], GOLD, GOLDG, scale=z[0]); return
    ice(cv, t, h); q = pop(t, HIT['price'] - 0.1)
    tag(cv, '最厚那年的价', P(CX, 1640), P(330, 330), q[1], GOLD, P(66, 60)); label(cv, '你买到的，可能只是', P(CX, 1640), P(470, 480), P(58, 50), WHITE, on(t, m6), 'sans_black'); big(cv, '它的昨天', P(CX, 1640), P(580, 590), P(100, 100), on(t, HIT['yest'] - 0.3), PINK, REDG)


def s_v5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('v5', '你最拿得出手', '是一年比一年值钱', '还是一年比一年容易', '你每天花', '是在补', '还是在往上', '要是真有', '换个地方')
    C = [(t0, 'office_night', {}), (m1, 'weld3', {}), (m2, 'sew', {}), (m3, 'cut_cloth', {}), (m4, 'bk_knead', {}), (m5, 'type_v', {}), (m6, 'teach1', {}), (m7, 'st_lamp', {}), (m8, 'barber1', {})]; cut(cv, t, C, t1)
    for ts, te, s, k_, c in ((HIT['self'] - 0.8, m1, '也可以，问问自己', None, WHITE), (m1, m2, '你最拿得出手的本事', '第一问', WHITE), (m2, m3, '一年比一年值钱？', '第一问', GOLD), (m3, m4, '还是，越来越容易被替下来？', '第一问', PINK), (m4, m5, '你每天花的力气', '第二问', WHITE), (m5, m6, '在补昨天的冰？', '第二问', PINK), (m6, m7, '还是，往上加一层？', '第二问', GOLD), (m7, m8, '要是真有一天，用不上了', '第三问', WHITE), (m8, None, '换个地方，还有人要吗？', '第三问', GOLD)): low(cv, t, ts + 0.02, s, k_, te=None if te is None else te - 0.02, col=c, size=P(70 if len(s) > 12 else 78, 88))


# ── 答案 ──
def s_z1(cv, t, t0, t1):
    m1, m2 = M('z1', '昨天的护城河', '为什么'); cut(cv, t, [(t0, 'ic_haul', {}), (m1, 'lake1', {})], t1); shade_ = on(t, m1); label(cv, '昨天的护城河', CX, P(660, 430), P(100, 108), WHITE, shade_, 'sans_black'); z = pop(t, m2); big(cv, '为什么今天失效了？', CX, P(820, 580), P(108, 140), z[1], GOLD, GOLDG, scale=z[0])


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('z2', '那一段差距', '湖没有变', '可是加尔各答', '诺基亚的手机', '可是客人', '搬到了', '哪怕你', '还是会没')
    if t < m2 or t >= m7:
        deep(cv, t); a = on(t, t0 + 0.05, 0.3) if t < m2 else on(t, m7, 0.3); v2 = 0.36 if t < m2 else 0.36 + 0.55 * ease(lin(t, m7 + 0.5, HIT['stillz'] + 0.5)); ks = (ease(lin(t, t0 + 0.2, t0 + 0.9)), ease(lin(t, t0 + 0.8, t0 + 1.5)), on(t, m1 - 0.3, 0.5)) if t < m2 else (1, 1, 1); gapfig(cv, t, a, 0.92, v2, *ks, lab='差距')
        if t < m2: title(cv, '护城河，就是这段差距', on(t, m1), GOLD, P(350, 180), P(74, 78))
        else: u0, u1 = xfade(t, m8, 0.35); title(cv, '哪怕你，一步都没有退', a * u0, WHITE, P(350, 180), P(74, 78)); title(cv, '这段差距，还是会没', u1, PINK, P(350, 180), P(74, 78))
        return
    cut(cv, t, [(m2, 'ic_pond', {}), (m3, 'icemach', {}), (m4, 'nk_hand', {}), (m5, 'iphone1_b', {}), (m6, 'ty_c', {})], m7); low(cv, t, m2 + 0.02, '湖，没有变', te=m3 - 0.02); low(cv, t, m3 + 0.02, '加尔各答，有了造冰的机器', size=P(72, 86), te=m4 - 0.02); low(cv, t, m4 + 0.02, '手机，还是那么结实', '诺基亚', te=m5 - 0.02); low(cv, t, m5 + 0.02, '客人想要的', te=m6 - 0.02); low(cv, t, m6 + 0.02, '搬到了屏幕里面', col=GOLD)


def s_z3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z3', '正亏着钱', '它今天的冰', '过去强', '过去弱')
    if t < m2: shot(cv, t, 'lg_pile', t0, m2, gain=0.75); low(cv, t, t0 + 0.1, '乐高，正亏着钱', '2004 年', col=PINK); return
    if t < m3: grow(cv, t, 0.6 + 6.4 * ease(lin(t, m2, m3 - 0.2))); say(cv, t, m2, ['今天的冰，是后来', '一年一年结厚的'] if VERT else ['今天的冰', '一年一年', '慢慢结厚的']); return
    bgshot(cv, t, 'lake2', m3, t1, 0.20); label(cv, '过去强', CX, P(560, 330), P(80, 84), MUTE, on(t, m3), 'sans_black'); big(cv, '≠ 将来强', CX, P(680, 440), P(120, 126), on(t, WT('z3', '不等于') - 0.1), WHITE); label(cv, '过去弱', CX, P(900, 620), P(80, 84), MUTE, on(t, m4), 'sans_black'); big(cv, '≠ 将来一直弱', CX, P(1020, 730), P(120, 126), on(t, WT('z3', '也不等于') - 0.1), GOLD, GOLDG)


def s_z4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('z4', '就不要只问', '昨天有多厚', '要问的是', '它是在化', '还是在结'); r3d(cv, t, 'drop'); X = P(CX, 1420); y = P(1156, 430)
    f = fade(t, m1, m3 - 0.05, 0.35, 0.25); label(cv, '不要只问', X, y, P(64, 64), WHITE, f, 'sans_black'); big(cv, '昨天有多厚', X, y + P(110, 116), P(104, 108), f * on(t, m2), WHITE); label(cv, '要问的是，今天', X, y, P(64, 64), WHITE, on(t, m3 + 0.2), 'sans_black'); w = P(196, 180)
    big(cv, '在化', X - w, y + P(120, 126), P(126, 128), on(t, m4), PINK, REDG); big(cv, '还是在结？' if False else '在结', X + w, y + P(120, 126), P(126, 128), on(t, m5), SKY); label(cv, '还是', X, y + P(126, 132), P(48, 46), MUTE, on(t, m5), 'sans_black')
