# 第 01 期分镜 · 自绘小图与实拍配字（由 scenes01.py 载入）
NX, NY, NS = P(56, 96), P(1186, 744), P(150, 160)          # 实拍上左下大数字的位置
SAYY = 1172
def say3(cv, t, ts, lines, col=GOLD, te=None, size=None, y=None):
    """灯下三维画面配字：竖版放在东西下面的暗处，横版放右侧"""
    n = 1 if isinstance(lines, str) else len(lines); say(cv, t, ts, lines, col, te, size or P(78, 72), (y or SAYY + (50 if n == 1 else 0)) if VERT else (y or 430))


def saytop(cv, t, ts, lines, col=GOLD, te=None):
    """满幅人群镜头的配字：竖版同 say3，横版并成一行放在上方空处"""
    say3(cv, t, ts, lines, col, te) if VERT else say(cv, t, ts, [('，' if lines[0] in ('想法一变',) else '').join(lines)], col, te, top=True)
def saymid(cv, t, ts, lines, col=GOLD, te=None):
    """左右各一件东西的镜头：横版把字放在两件东西中间"""
    if VERT: say3(cv, t, ts, lines, col, te); return
    a = on(t, ts) if te is None else fade(t, ts, te, .3, .2); sz = int(min(70, 470 / max(text_w(s, 'sans_black', 100) / 100 for s in lines))); [label(cv, s, CX, 330 + i * sz * 1.5, sz, col if i == len(lines) - 1 else WHITE, a, 'sans_black') for i, s in enumerate(lines)]


# ── 小图：菠萝、马车 ──
@functools.lru_cache(16)
def _pine2(s, dim):
    """菠萝小图（返回 rgb、alpha）；s 为总高"""
    q = 4; h = int(s * q); w = int(s * .62 * q); im = np.zeros((h, w, 3), np.float32); m = np.zeros((h, w), np.float32); cx = w / 2; by = h * .66; rx, ry = w * .40, h * .32
    for ring, (n, L_, wd, c) in enumerate(((7, .40, .075, (0.16, 0.36, 0.20)), (6, .34, .080, (0.24, 0.50, 0.27)), (5, .25, .078, (0.36, 0.63, 0.35)))):
        for j in range(n):
            an = math.radians(-90 + (j - (n - 1) / 2) * (30 - ring * 5)); tip = (cx + math.cos(an) * h * L_ * (.62 + .2 * abs(math.cos(an))), by - ry * .86 + math.sin(an) * h * L_); bs = (cx + math.cos(an) * w * .09, by - ry * .84); nx, ny = -math.sin(an) * w * wd, math.cos(an) * w * wd
            mid = ((bs[0] + tip[0]) / 2, (bs[1] + tip[1]) / 2); pts = np.int32([[bs[0] - nx, bs[1] - ny], [mid[0] - nx * .9, mid[1] - ny * .9], tip, [mid[0] + nx * .9, mid[1] + ny * .9], [bs[0] + nx, bs[1] + ny]]); g = 0.86 + 0.28 * ((j * 7 + ring) % 3) / 2; cv2.fillPoly(im, [pts], tuple(v * g for v in c), cv2.LINE_AA); cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA)
    B = np.zeros((h, w), np.float32); cv2.ellipse(B, (int(cx), int(by)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1, cv2.LINE_AA); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (xx - cx) / rx, (yy - by) / ry; z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1)); d = w * .105
    a1, a2 = (xx - cx) / np.maximum(.35, .55 + .45 * z) * .86 + (yy - by) * .62, -(xx - cx) / np.maximum(.35, .55 + .45 * z) * .86 + (yy - by) * .62; g = np.minimum(np.abs((a1 / d) % 1 - .5), np.abs((a2 / d) % 1 - .5)); cell = np.clip((.5 - np.maximum(np.abs((a1 / d) % 1 - .5), np.abs((a2 / d) % 1 - .5))) * 7, 0, 1)
    lit = np.clip(.42 + .50 * z - .30 * u - .26 * v, .18, 1.15); col = np.asarray((0.93, 0.62, 0.20), np.float32) * (0.55 + 0.45 * cell[..., None]) * lit[..., None]; eye = np.exp(-(((a1 / d) % 1 - .5) ** 2 + ((a2 / d) % 1 - .5) ** 2) * 60)[..., None]; col = col * (1 - .45 * eye) + np.asarray((0.50, 0.38, 0.14), np.float32) * .45 * eye
    im = im * (1 - B[..., None]) + col * B[..., None]; m = np.maximum(m, B); W2, H2 = max(2, w // q), max(2, h // q); im = cv2.resize(im, (W2, H2), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (W2, H2), interpolation=cv2.INTER_AREA); return im * (1 - .66 * dim), m
def pine2(cv, x, y, s, a=1.0, dim=0.0):
    if a > .003: im, m = _pine2(int(s), round(dim, 1)); blit(cv, im, m, x, y, 'c', a)


@functools.lru_cache(4)
def _coach(s):
    """十八世纪四轮马车侧影（自绘）；s 为总宽"""
    q = 3; w = int(s * q); h = int(s * .66 * q); im = np.zeros((h, w, 3), np.float32); m = np.zeros((h, w), np.float32); U = w / 1000.0
    def pol(p, c): p = np.int32([[x * U, y * U] for x, y in p]); cv2.fillPoly(im, [p], c, cv2.LINE_AA); cv2.fillPoly(m, [p], 1.0, cv2.LINE_AA)
    def ln(p, c, k): p = np.int32([[x * U, y * U] for x, y in p]); cv2.polylines(im, [p], False, c, max(1, int(k * U)), cv2.LINE_AA); cv2.polylines(m, [p], False, 1.0, max(1, int(k * U)), cv2.LINE_AA)
    def cir(x, y, r, c, k): cv2.circle(im, (int(x * U), int(y * U)), int(r * U), c, max(1, int(k * U)) if k > 0 else -1, cv2.LINE_AA); cv2.circle(m, (int(x * U), int(y * U)), int(r * U), 1.0, max(1, int(k * U)) if k > 0 else -1, cv2.LINE_AA)
    G, D, R_ = (0.93, 0.72, 0.36), (0.20, 0.13, 0.10), (0.52, 0.13, 0.12); BZ = lambda a, b, c: bez(a, b, c, 24)
    ln(BZ((90, 400), (500, 520), (900, 400)), D, 22); ln(BZ((90, 400), (500, 520), (900, 400)), (0.42, 0.28, 0.18), 10)                      # 车架
    ln([(150, 470), (110, 330), (150, 200)], (0.42, 0.28, 0.18), 14); ln([(850, 470), (890, 330), (850, 260)], (0.42, 0.28, 0.18), 14)      # 弹簧臂
    body = [(270, 110)] + BZ((270, 110), (520, 60), (730, 110)) + BZ((730, 110), (770, 300), (690, 360)) + BZ((690, 360), (500, 440), (340, 360)) + BZ((340, 360), (250, 300), (270, 110)); pol(body, R_); ln(body, G, 9)
    pol([(420, 140), (590, 140), (590, 262), (420, 262)], (0.98, 0.84, 0.55)); ln([(420, 140), (590, 140), (590, 262), (420, 262), (420, 140)], G, 8); ln([(505, 140), (505, 262)], G, 5); ln([(420, 290), (590, 290), (580, 380), (430, 380), (420, 290)], G, 6); [pol(p, (0.92, 0.80, 0.55)) for p in ([(305, 150), (385, 145), (385, 262), (318, 262)], [(625, 145), (708, 150), (700, 262), (625, 262)])]
    pol(BZ((240, 112), (520, 36), (760, 112)) + [(760, 128), (240, 128)], D); ln(BZ((240, 112), (520, 36), (760, 112)), G, 8); pol([(800, 250), (930, 240), (940, 275), (810, 290)], R_); ln([(850, 290), (860, 400)], (0.42, 0.28, 0.18), 12); ln([(150, 205), (270, 230)], G, 7); cir(292, 205, 0, G, 0); [pol([(x - 13, 168), (x + 13, 168), (x + 17, 212), (x - 17, 212)], (1.0, 0.86, 0.50)) for x in (246, 778)]
    for x, y, r in ((235, 480, 158), (800, 515, 124)):
        cir(x, y, r, (0.10, 0.08, 0.07), 22); cir(x, y, r - 9, G, 7); [ln([(x + 26 * math.cos(k * math.pi / 6), y + 26 * math.sin(k * math.pi / 6)), (x + (r - 12) * math.cos(k * math.pi / 6), y + (r - 12) * math.sin(k * math.pi / 6))], (0.62, 0.42, 0.22), 11) for k in range(12)]; cir(x, y, 30, (0.42, 0.28, 0.18), 0); cir(x, y, 14, G, 0)
    s_ = (int(s), int(s * .66)); return cv2.resize(im, s_, interpolation=cv2.INTER_AREA), cv2.resize(m, s_, interpolation=cv2.INTER_AREA)
def coach(cv, x, y, s, a=1.0):
    if a > .003: im, m = _coach(int(s)); blit(cv, im, m, x, y, 'c', a)


def glowlamp(cv, x, y, w, h, on_, a=1.0):
    """二维的“一盏灯”：顶上一点光 + 一束锥光 + 桌面光斑；on_ 是亮度"""
    if on_ * a <= .003: return
    X0, X1, Y0_, Y1_ = int(max(0, x - w * 1.8)), int(min(W, x + w * 1.8)), int(max(0, y - 30)), int(min(H, y + h + w * .6)); yy, xx = np.mgrid[Y0_:Y1_, X0:X1].astype(np.float32); u = np.clip((yy - y) / h, 0, 1.0); half = w * (.10 + .74 * u); c = np.exp(-((xx - x) / half) ** 2 * 2.2) * np.clip((yy - y) / (h * .10), 0, 1) * (.72 - .30 * u) * np.clip((y + h * 1.02 - yy) / (h * .16), 0, 1)
    p = np.exp(-(((xx - x) / (w * .78)) ** 2 + ((yy - y - h) / (w * .20)) ** 2) * 1.6) * .8; cv[Y0_:Y1_, X0:X1] += ((c * .36 + p * .42) * on_ * a)[..., None] * np.asarray((1.0, 0.76, 0.42), np.float32)


def rrpath(cv, x0, y0, x1, y1, r, col, a, w=3): L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=w, r=r); stroke_layer(cv, L, col, a, glow=.2)


def backphone(cv, x, y, h, col, a=1.0, glow=0.0):
    """手机背面（自绘，不带任何标志）：圆角机身 + 三枚镜头"""
    if a <= .003: return
    w = h * .49; r = h * .075
    if glow > .01: L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=r); cv += cv2.GaussianBlur(L, (0, 0), h * .10)[..., None] * np.asarray(col, np.float32) * .55 * glow * a
    box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(col, WHITE, .10), a, r); box(cv, x - w / 2 + 3, y - h / 2 + 3, x + w / 2 - 3, y + h / 2 - 3, col, a, r - 3); box(cv, x - w * .43, y - h * .46, x + w * .43, y - h * .235, mix(col, (0, 0, 0), .16), a, r * .8)
    for dx, dy in ((-.27, -.405), (-.27, -.290), (-.05, -.348)): L = layer(); circle(L, (x + dx * w, y + dy * h), h * .047, fill=True); fill(cv, L, (0.07, 0.075, 0.09), a); L = layer(); circle(L, (x + dx * w, y + dy * h), h * .030, fill=True); fill(cv, L, (0.16, 0.18, 0.24), a)
    L = layer(); circle(L, (x + .29 * w, y - .39 * h), h * .017, fill=True); fill(cv, L, (0.95, 0.92, 0.82), a)


def ntag(cv, t, ts, lab, n, unit, pre='', te=None, size=None, col=GOLD):
    """实拍左下：说明 + 大数字"""
    q = pop(t, ts); a = q[1] * (1 if te is None else 1 - on(t, te - .15, .15)); nlab(cv, lab, a); num(cv, NX, NY, n, unit, a, size or NS, anchor='l', pre=pre) if pre else num(cv, NX, NY, n, unit, a, size or NS, anchor='l')
def word(cv, t, ts, s, col=GOLD):
    """实拍左下：一个关键词"""
    q = pop(t, ts)
    if q[1] > .003: _shade(cv, NX - 40, NY - 100, NX + text_w(s, 'sans_black', P(150, 156)) + 60, NY + 95, .5 * q[1]); big(cv, s, NX - 30, NY, P(150, 156), q[1], col, anchor='l')
def S3D(cv, t, ts, l, col=GOLD, te=None): (say3(cv, t, ts, l, col, te) if VERT else say(cv, t, ts, l, col, te, top=True))


def crowd_dots(cv, cx, cy, R, n, a, colf, seed=3):
    r = np.random.default_rng(seed); P_ = []
    for i in range(n): ang = i * 2.39996; rr = R * math.sqrt((i + .5) / n); P_.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    for i, (x, y) in enumerate(P_):
        c, k = colf(i, math.hypot(x - cx, y - cy) / R)
        if k > .01: L = layer(); circle(L, (x, y), R * .068, fill=True); fill(cv, L, c, a * k)
def bubble(cv, x0, y0, w, s, a, col=(0.95, 0.955, 0.965), sz=None):
    sz = sz or P(52, 52); h = sz * 2.0; box(cv, x0 + h * 1.15, y0, x0 + w, y0 + h, col, a, 22); L = layer(); circle(L, (x0 + h * .5, y0 + h * .5), h * .42, fill=True); fill(cv, L, (0.50, 0.56, 0.66), a); icon(cv, 'person', x0 + h * .5, y0 + h * .5, h * .62, WHITE, a); ink(cv, s, x0 + h * 1.15 + 34, y0 + h * .5, sz, a)
def warm(cv, t): deep(cv, t, (0.085, 0.064, 0.042))


def nametag(cv, x, y, w, a, dim=0.0):
    """皮尔·卡丹的授权标签（自绘文字，不用商标图形）"""
    if a <= .003: return
    h = w * .34; g = 1 - .72 * dim; box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.97, 0.95, 0.90), a * (1 - .45 * dim), 10); ink(cv, '皮尔·卡丹', x, y, int(w * .155), a * (1 - .78 * dim), (0.10, 0.12, 0.20), 'c', 'sans_black')
def goods(cv, k, x, y, s, a):
    """床单、平底锅、毛巾、打火机、钟、领带……（自绘小图）"""
    if a <= .003: return
    c = [(0.44, 0.55, 0.72), (0.30, 0.32, 0.37), (0.80, 0.52, 0.44), (0.56, 0.66, 0.54), (0.72, 0.60, 0.40), (0.52, 0.42, 0.62)][k % 6]
    if k == 0: box(cv, x - s * .5, y - s * .30, x + s * .5, y + s * .34, c, a, s * .05); box(cv, x - s * .44, y - s * .40, x - s * .04, y - s * .18, (0.90, 0.91, 0.94), a, s * .06); box(cv, x + s * .04, y - s * .40, x + s * .44, y - s * .18, (0.90, 0.91, 0.94), a, s * .06); box(cv, x - s * .5, y - s * .10, x + s * .5, y - s * .05, mix(c, WHITE, .4), a, 2)
    elif k == 1:
        box(cv, x + s * .22, y - s * .045, x + s * .66, y + s * .045, (0.20, 0.21, 0.25), a, s * .04)
        for r_, cc in ((.36, c), (.30, mix(c, (0, 0, 0), .35))): L = layer(); circle(L, (x - s * .10, y), s * r_, fill=True); fill(cv, L, cc, a)
    elif k == 2: [box(cv, x - s * .38, y - s * .30 + j * s * .22, x + s * .38, y - s * .11 + j * s * .22, mix(c, WHITE, .16 * j), a, s * .05) for j in range(3)]
    elif k == 3: L = layer(); circle(L, (x, y), s * .36, fill=True); fill(cv, L, c, a); L = layer(); circle(L, (x, y), s * .29, fill=True); fill(cv, L, (0.95, 0.95, 0.93), a); L = layer(); line(L, (x, y), (x, y - s * .2), 7); line(L, (x, y), (x + s * .13, y + s * .06), 7); fill(cv, L, INK, a)
    elif k == 4: poly_(cv, [(x - s * .11, y - s * .40), (x + s * .11, y - s * .40), (x + s * .06, y - s * .26), (x - s * .06, y - s * .26)], c, a); poly_(cv, [(x - s * .06, y - s * .25), (x + s * .06, y - s * .25), (x + s * .15, y + s * .26), (x, y + s * .42), (x - s * .15, y + s * .26)], c, a)
    else: box(cv, x - s * .20, y - s * .20, x + s * .20, y + s * .38, c, a, s * .05); box(cv, x - s * .10, y - s * .38, x + s * .10, y - s * .20, (0.80, 0.78, 0.70), a, s * .03)
def poly_(cv, p, c, a): L = layer(); cv2.fillPoly(L, [np.int32(np.round(p))], 1.0, cv2.LINE_AA); fill(cv, L, c, a)
PAPERC = np.array([0.90, 0.885, 0.84], np.float32); PEN = (0.13, 0.16, 0.24); OCH = (0.72, 0.42, 0.10)
@functools.lru_cache(1)
def _paper():
    n = cv2.GaussianBlur(np.random.default_rng(4).standard_normal((H, W)).astype(np.float32), (0, 0), 1.2); n /= n.std(); b = cv2.resize(cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H // 16, W // 16)).astype(np.float32), (0, 0), 8), (W, H)); b /= b.std(); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - .22 * (((xx - W / 2) / W) ** 2 + ((yy - H * .42) / H) ** 2) * 2; return (PAPERC * (v + .010 * n + .012 * b)[..., None]).astype(np.float32)
PX0, PY0, PX1, PY1 = P((40, 250, 1040, 1300), (250, 130, 1670, 905))
def paper(cv, t, a=1.0): deep(cv, t); m = _rmask(PX1 - PX0, PY1 - PY0, 14)[..., None] * a; reg = cv[PY0:PY1, PX0:PX1]; reg *= 1 - m; reg += _paper()[PY0:PY1, PX0:PX1] * m


# ── 五个问题 ──
Q5 = ('认得出吗？', '会高看吗？', '是为了让人高看吗？', '换得掉吗？', '留得下吗？'); C5 = (GOLD, SKY, TEAL, ORANGE, LAV)
def q5(cv, t, a, ks, hd=None, n=5, tick=None, cross=None, hdc=GOLD, size=None):
    """问题卡一列：ks[i] 点亮；tick / cross：第 i 张右侧打勾 / 打叉的时刻"""
    if hd: title(cv, hd, a, hdc, P(290, 168), P(66, 62))
    y0, g, h = P({5: 385, 3: 470}[n], {5: 232, 3: 270}[n]), P({5: 176, 3: 236}[n], {5: 124, 3: 184}[n]), P({5: 144, 3: 184}[n], {5: 104, 3: 150}[n]); x0, x1 = P(60, 420), P(1020, 1500); sz = size or P({5: 58, 3: 64}[n], {5: 54, 3: 62}[n])
    for i in range(n):
        y = y0 + i * g; c = mix(LINE, C5[i], ks[i]); card(cv, x0, y, x1, y + h, mix(c, INK, .85), .95 * a, c, r=22, w=3, glow=.6 * ks[i]); r = h * .27; cy = y + h / 2; L = layer(); circle(L, (x0 + 36 + r, cy), r, fill=True); fill(cv, L, c, a); label(cv, str(i + 1), x0 + 36 + r, cy - 1, r * 1.3, INK, a, 'sans_black', shadow=0); label(cv, Q5[i], x0 + 36 + 2 * r + 26 - sz * .35, cy, sz, mix(MUTE, WHITE, ks[i]), a, 'sans_black', 'l')
        for tt, ic, cc in ((tick, 'check_circle', TEAL), (cross, 'cancel', PINK)):
            if tt: k = pop(t, tt[i]); k[1] > .003 and icon(cv, ic, x1 - P(62, 66), cy, h * .46 * k[0], cc, a * k[1], glow=.4)
def q5at(t, ts, i): return [1.0 if j < i else on(t, ts, .4) if j == i else 0.0 for j in range(5)]


# ── 四种理由 ──
R4 = (('thumb_up', '东西好', SKY), ('favorite', '自己喜欢', TEAL), ('groups', '别人怎么想', GOLD), ('savings', '以后能卖', LAV))
def quad(cv, t, a, ks, y=None, hd=None, hot=None):
    """四种付钱的理由：竖版 2×2，横版一排"""
    if hd: title(cv, hd, a, WHITE, P(330, 210), P(70, 72))
    for i, (ic, s, c) in enumerate(R4):
        x, yy = P((300 + 480 * (i % 2), 600 + 370 * (i // 2)), (330 + 420 * i, 480)); k = ks[i] if isinstance(ks[i], tuple) else (1.0, ks[i]); d = 0 if hot is None or i in hot else .72; r = P(112, 116); L = layer(); circle(L, (x, yy), r * (.94 + .06 * k[1]), fill=True); fill(cv, L, mix(mix(c, INK, .74), INK, d), a * max(.25, k[1])); icon(cv, ic, x, yy, P(118, 122) * max(k[0], .9), mix(c, INK, d), a * k[1]); label(cv, s, x, yy + P(168, 180), P(58, 58), mix(WHITE, MUTE, d), a * k[1], 'sans_black')


def jersey(cv, x, y, s, col, a=1.0, n='7', glow=0.0):
    """一件球衣（自绘，不带队徽）"""
    if a <= .003: return
    p = [(-.20, -.48), (-.30, -.44), (-.58, -.20), (-.42, .02), (-.30, -.08), (-.30, .50), (.30, .50), (.30, -.08), (.42, .02), (.58, -.20), (.30, -.44), (.20, -.48), (.10, -.38), (0, -.35), (-.10, -.38)]; L = layer(); cv2.fillPoly(L, [np.int32([[x + u * s, y + v * s] for u, v in p])], 1.0, cv2.LINE_AA)
    if glow > .01: cv += cv2.GaussianBlur(L, (0, 0), s * .12)[..., None] * np.asarray(col, np.float32) * .6 * glow * a
    fill(cv, L, col, a); box(cv, x - s * .30, y + s * .30, x + s * .30, y + s * .36, mix(col, WHITE, .55), a, 2); label(cv, n, x, y + s * .04, s * .40, mix(col, WHITE, .78), a, 'sans_black', shadow=0)


def vbar(cv, x, yb, w, h, col, a, s=None, sz=None, lab=None, lsz=None):
    """一根柱子 + 顶上的数"""
    if h > 5: box(cv, x - w / 2, yb - h, x + w / 2, yb, col, a, min(14, h / 2))
    if s: big(cv, s, x, yb - h - (sz or 60) * .72, sz or 60, a, WHITE)
    if lab: label(cv, lab, x, yb + (lsz or 44) * 1.15, lsz or 44, WHITE, a, 'sans_black')


def hseg(cv, x0, x1, y, h, col, a, s=None, sz=50, tc=INK):
    """横条里的一段"""
    if x1 - x0 < 8 or a <= .003: return
    box(cv, x0 + 4, y - h / 2, x1 - 4, y + h / 2, col, a, 16)
    if s and x1 - x0 > text_w(s, 'sans_black', sz) + 16: label(cv, s, (x0 + x1) / 2, y, sz, tc, a, 'sans_black', shadow=0)
