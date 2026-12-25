# 第 17 期分镜 · 通用件（由 scenes17.py 载入）。P(竖, 横) 给出两种画幅的坐标。
CX = W / 2; PAPER = (0.93, 0.935, 0.95); INKD = (0.13, 0.15, 0.19); GRN = (0.30, 0.78, 0.50); PINK = (1.0, 0.72, 0.68); ORANGE = (0.96, 0.64, 0.36); LAV = (0.74, 0.66, 0.96)
@functools.lru_cache(8)
def _deep(tint):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W * 0.5) / (W * P(0.80, 0.60))) ** 2 + ((yy - H * P(0.36, 0.44)) / (H * P(0.40, 0.62))) ** 2) * 1.5)[..., None]
    n = cv2.resize(cv2.GaussianBlur(np.random.default_rng(8).standard_normal((H // 20, W // 20)).astype(np.float32), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC); n = (n / n.std())[..., None]
    return np.asarray(INK, np.float32) * 0.9 + np.asarray(tint, np.float32) * (g * (1.0 + 0.16 * n)) * 1.9


_dst = Dust(P(46, 46), 5)
def deep(cv, t, tint=(0.05, 0.075, 0.135)):
    """深蓝底 + 很淡的浮光"""
    cv[:] = _deep(tuple(tint)); _dst.draw(cv, t, (0.55, 0.72, 1.0), 0.16)


@functools.lru_cache(32)
def _rmask(w, h, r):
    m = np.zeros((h, w), np.float32); rect(m, 0, 0, w - 1, h - 1, r=r); return np.clip(m, 0, 1)


def title(cv, s, a, col=WHITE, y=None, size=None, x=None): label(cv, s, CX if x is None else x, y or P(300, 178), size or P(58, 58), col, a, 'sans_black')
def on(t, ts, d=0.35): return ease(lin(t, ts, ts + d))
def low(cv, t, ts, main, kick=None, sub=None, te=None, **kw): lower(cv, on(t, ts) if te is None else fade(t, ts, te, 0.3, 0.2), main, kick, sub, **kw)


def tbg(cv, t): deep(cv, t, (0.04, 0.06, 0.11))


def bars(cv, items, x0, x1, yb, hmax, vmax, a, size=60, lsize=40, w=0.62, unit=''):
    """柱子：items=[(值, 数字文字, 名字, 颜色, 生长进度)]"""
    n = len(items); step = (x1 - x0) / n
    for i, (v, s, nm, c, k) in enumerate(items):
        if k <= 0.003: continue
        x = x0 + (i + .5) * step; h = max(6, hmax * v / vmax * k); L = layer(); rect(L, x - step * w / 2, yb - h, x + step * w / 2, yb, r=10); fill(cv, L, c, a); label(cv, nm, x, yb + lsize * 1.1, lsize, WHITE, a * min(1, k * 3), 'sans_black'); big(cv, s, x, yb - h - size * 0.72, size, a * min(1, k * 2), WHITE)
    L = layer(); line(L, (x0, yb), (x1, yb), 4); stroke_layer(cv, L, LINE, a)


def twobox(cv, a, k1, k2, s1, s2, sub1=None, sub2=None, c1=SKY, c2=GOLD, op='＋', y=None, hh=None, size=None):
    """两个并列的框（竖版上下、横版左右）；k 为点亮进度"""
    h_ = hh or P(300, 380); size = size or P(72, 72)
    B = [(70, 330, 1010, 330 + h_), (70, 330 + h_ + 110, 1010, 330 + 2 * h_ + 110)] if VERT else [(110, 240, 900, 240 + h_), (1020, 240, 1810, 240 + h_)]
    for (x0, y0, x1, y1), k, s, sb, c in zip(B, (k1, k2), (s1, s2), (sub1, sub2), (c1, c2)):
        col = mix(LINE, c, k); card(cv, x0, y0, x1, y1, mix(col, INK, 0.86), 0.95 * a, col, r=26, w=4, glow=0.5 * k); L = s if isinstance(s, (list, tuple)) else [s]; n = len(L); yc = (y0 + y1) / 2 - (30 if sb else 0)
        if k < 0.5: label(cv, '？', (x0 + x1) / 2, yc, 120, LINE, a * (1 - 2 * k), 'sans_black')
        for i, z in enumerate(L): label(cv, z, (x0 + x1) / 2, yc + (i - (n - 1) / 2) * size * 1.35, size, WHITE, a * max(0, 2 * k - 1), 'sans_black')
        if sb: label(cv, sb, (x0 + x1) / 2, y1 - 58, P(38, 36), c, a * max(0, 2 * k - 1), 'sans_bold')
    if op: label(cv, op, CX if VERT else 960, P(330 + h_ + 55, 240 + h_ / 2), 76, WHITE, a, 'sans_black')
    return B


def three(cv, t, a, ks, y0=None, title_=None, size=None, x0=None, x1=None, h=None, gap=None):
    """三个问题的卡片：ks[i] 点亮"""
    y0 = y0 or P(470, 260); h = h or P(190, 150); gap = gap or P(236, 190); x0 = x0 or P(60, 420); x1 = x1 or P(1020, 1500)
    if title_: title(cv, title_, a, GOLD)
    for i in range(3): qcard(cv, i, x0, y0 + i * gap, x1, y0 + i * gap + h, a, ks[i], size or P(58, 62))


GDIM = (0.24, 0.26, 0.31)
def folks(cv, x0, y0, cols, n, dx, dy, s, a, colf, ic='person'):
    """一群人（图标阵）：colf(i) → (颜色, 不透明度)"""
    for i in range(n):
        r_, c = divmod(i, cols); q = colf(i)
        if q and q[1] > 0.01: icon(cv, ic, x0 + c * dx, y0 + r_ * dy, s, q[0], a * q[1])


def rows3(cv, t, items, y0=None, gap=None, h=None, x0=None, x1=None, size=None, isz=78):
    """三条要点卡：items=[(图标, 文字, 时刻, 颜色)]，到点从暗框变亮并写字"""
    x0 = x0 or P(80, 400); x1 = x1 or P(1000, 1520); y0 = y0 or P(520, 330); gap = gap or P(230, 180); h = h or P(180, 146); size = size or P(62, 62)
    size = min([size] + [int(size * (x1 - x0 - (178 if ic else 50) - 52) / max(1, text_w(s, 'sans_black', size))) for ic, s, *_ in items])      # 字太长就整组收一点，右边至少留 52 像素
    for i, (ic, s, ts, c) in enumerate(items):
        k = on(t, ts); y = y0 + i * gap; card(cv, x0, y - h / 2, x1, y + h / 2, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k), 0.92, mix(LINE, c, k), r=24, w=3, glow=0.4 * k)
        if ic: icon(cv, ic, x0 + 96, y, isz, mix(GDIM, c, k), 1.0)
        if k > 0: label(cv, s, x0 + (178 if ic else 50) - size * 0.35, y, size, WHITE, k, 'sans_black', 'l')


def stamp(cv, s, x, y, a, col=RED, size=54):
    """印章式小标签"""
    if a <= 0.003: return
    w = text_w(s, 'sans_black', size) + size * 0.9; card(cv, x - w / 2, y - size * 0.86, x + w / 2, y + size * 0.86, mix(col, INK, 0.55), 0.9 * a, col, r=12, w=4, glow=0.4); label(cv, s, x, y, size, WHITE, a, 'sans_black')


# ── 三维雪坡（src3d/shots17.py，竖横各渲一套，满幅） ──
_o = P('v', 'h'); R3 = os.path.join(WORK, 'r3'); R3P = os.path.join(WORK, 'r3p'); MISS = set()
@functools.lru_cache(None)
def _r3info(nm):
    for d in (R3, R3P):
        p = os.path.join(d, nm, 'info.json')
        if os.path.exists(p): return json.load(open(p))
    return None


@functools.lru_cache(3)
def _r3frame(nm, i):
    p = os.path.join(R3, nm, '%05d.jpg' % i); im = cv2.imread(p) if os.path.exists(p) else None
    if im is None:
        MISS.add(nm); d = os.path.join(R3P, nm); L_ = sorted(int(x[:-4]) for x in os.listdir(d) if x.endswith('.jpg')) if os.path.isdir(d) else []
        if not L_: return None
        im = cv2.imread(os.path.join(d, '%05d.jpg' % min(L_, key=lambda x: abs(x - i))))
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype(np.float32) / 255; b = cv2.GaussianBlur(im, (0, 0), 1.6); im = np.clip(im + (im - b) * 0.5, 0, 1.2)
    y = im * 1.42; return y / (1 + 0.30 * np.maximum(0, y - 0.45))          # 提亮，压住灯光处的高光


_VY = _smooth(np.clip((_fy - P(980, 560)) / P(420, 400), 0, 1))[:, None, None]; _VT = _smooth(np.clip((P(260, 170) - _fy) / P(260, 170), 0, 1))[:, None, None]
_VB = 1 - 0.96 * np.clip((np.arange(H, dtype=np.float32) - P(1290, 885)) / P(130, 80), 0, 1)[:, None, None] ** 0.8      # 字幕那一条压到近黑：走下来、滑下来的人先隐进去，不从字幕后面穿过
def sky(dx=0, y=None): return dict(y=300) if _o == 'v' else dict(dx=dx, y=y)      # 三维镜头里人会走动：竖版标题放到天空里；横版可以挪到右边


SKYT = dict(y=P(300, None))      # 竖版：有人滑下来的镜头，标题放到天空里，不挡路


def slope(cv, t, nm, z=(1.0, 1.0), gain=1.0, at=None, snow=0.35, shade=0.62, src=True):
    """满幅三维雪坡；at：固定取第几秒（定格）；snow：飘雪的密度"""
    k = '%s_%s' % (nm, _o); f_ = _r3info(k)
    if not f_: MISS.add(k); return
    b = f_['base']; n = f_['n']; x = clamp(((t - b) if at is None else at) * FPS, 0, n - 1); i = int(round(x)); f = _r3frame(k, i)
    if f is None: return
    u = clamp((t - (b if n > 1 else 0)) / max(1, n / FPS)) if n > 1 else 0; zz = z[0] + (z[1] - z[0]) * u
    if zz > 1.001: f = cv2.warpAffine(f, np.float32([[zz, 0, CX * (1 - zz)], [0, zz, H * 0.42 * (1 - zz)]]), (W, H), flags=cv2.INTER_LINEAR)
    cv[:] = f * gain * (1 - shade * _VY) * (1 - 0.40 * _VT)
    cv *= _VB
    if snow: snowfall(cv, t, snow)


def zoomst(cv, t, nm, t0, t1, z=(1.0, 1.06), **kw):
    """静帧慢推"""
    u = lin(t, t0, t1); zz = z[0] + (z[1] - z[0]) * u; slope(cv, t, nm, z=(zz, zz), at=0.0, **kw)


_fr = np.random.default_rng(21); _FL = [(_fr.random(), _fr.random(), _fr.random(), _fr.random() * 6.28) for _ in range(420)]
def snowfall(cv, t, k=0.5, a=0.8, wind=0.0):
    """二维飘雪：三层远近，越近越大越快。画在字的下面，只加亮、不挡字"""
    L = np.zeros((H // 2, W // 2), np.float32)
    for i, (x, y, d, ph) in enumerate(_FL[:int(420 * clamp(k))]):
        s = 0.5 + 1.0 * d; v = 0.055 + 0.13 * d; yy = (y + t * v) % 1.08 - 0.04; xx = (x + 0.012 * math.sin(t * (0.5 + d) + ph) + wind * t * v) % 1.04 - 0.02
        cv2.circle(L, (S(xx * W / 2), S(yy * H / 2)), S(s * P(1.35, 1.35)), 0.30 + 0.55 * d, -1, cv2.LINE_AA, 4)
    cv += cv2.resize(cv2.GaussianBlur(L, (0, 0), 0.8), (W, H))[..., None] * np.array([0.86, 0.92, 1.0], np.float32) * a * 0.75


# ── 判决书原页：推近 + 荧光笔 ──
DOCB = json.load(open(os.path.join(MEDIA, 'doc', 'boxes.json')))
def doc(cv, t, k, t0, t1, th, col=(1.0, 0.86, 0.30), w=None, cap='美国联邦法院判决书，2024 年 8 月 · 公有领域', dur=0.9):
    """满幅原文页，要紧的那句被荧光笔划过；th：从哪一秒开始划"""
    im = load_img('doc/%s.jpg' % k, 2200); h_, w_ = im.shape[:2]; B = DOCB[k]['lines']; u = ease(lin(t, t0, t1)); fw = (w or P(0.85, 0.82)) * (1.0 - 0.05 * u); im = im.copy(); tot = sum(b[2] - b[0] for b in B); q = ease(lin(t, th, th + dur)) * tot
    for x0, y0, x1, y1 in B:
        d = min(q, x1 - x0); q -= d
        if d > 0: X0, Y0_, X1, Y1_ = int((x0 - 0.004) * w_), int((y0 - 0.001) * h_), int((x0 + d + 0.004) * w_), int((y1 + 0.001) * h_); im[Y0_:Y1_, X0:X1] *= np.asarray(col, np.float32)
    cy = (B[0][1] + B[-1][3]) / 2 * h_; sc = W / (fw * w_); x0 = (0.5 - fw / 2) * w_; yc = P(720, 400)
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, yc - cy * sc]]); f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); yy = _fy[:, None, None]
    v = 1 - 0.62 * _smooth(np.clip(np.abs(yy - yc) / P(620, 460) - 0.10, 0, 1)); cv[:] = f * np.array([0.93, 0.91, 0.86], np.float32) * 0.94 * v * _smooth(np.clip((yy - P(130, 100)) / P(130, 70), 0, 1)) * (1 - 1.0 * _smooth(np.clip((yy - P(930, 520)) / P(170, 90), 0, 1)))
    if cap:
        w2 = text_w(cap, 'sans_med', 24) + 26; x2 = P(36, W - 40 - w2); y2 = P(1338, 896); label(cv, cap, x2 + 5, y2, 24, (0.80, 0.81, 0.83), 0.95, 'sans_med', 'l')


# ── 手机（自绘） ──
SCR = (0.965, 0.968, 0.975); GRY = (0.80, 0.815, 0.84); TXT = (0.13, 0.15, 0.19)
def box(cv, x0, y0, x1, y1, col, a=1.0, r=14):
    if a <= 0.003: return
    L = layer(); rect(L, x0, y0, x1, y1, r=r); fill(cv, L, col, a)
def phone(cv, cx, cy, h, a=1.0, scr=SCR):
    """手机外框，返回屏幕范围和比例 s（屏高 1000 为 1）"""
    w = h * 0.485; r = h * 0.062; b = h * 0.014
    _e.rec_box('card', cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, '', a); box(cv, cx - w / 2 - 3, cy - h / 2 - 3, cx + w / 2 + 3, cy + h / 2 + 3, (0.42, 0.45, 0.51), a, r + 3); box(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, (0.03, 0.035, 0.045), a, r); box(cv, cx - w / 2 + b, cy - h / 2 + b, cx + w / 2 - b, cy + h / 2 - b, scr, a, r - b)
    box(cv, cx - w * 0.14, cy - h / 2 + b + h * 0.010, cx + w * 0.14, cy - h / 2 + b + h * 0.036, (0.03, 0.035, 0.045), a, h * 0.013); return cx - w / 2 + b, cy - h / 2 + b, cx + w / 2 - b, cy + h / 2 - b, h / 1000
def ink(cv, s, x, y, size, a=1.0, col=TXT, anchor='l', f='sans_bold'): label(cv, s, x - (size * 0.35 if anchor == 'l' else 0), y, size, col, a, f, anchor, shadow=0)
def tapdot(cv, x, y, t, ts, col=SKY, r=30):
    """点按：一个圆点落下、扩散"""
    if not ts - 0.25 < t < ts + 0.5: return
    a = ease(lin(t, ts - 0.25, ts - 0.05)) * (1 - ease(lin(t, ts + 0.1, ts + 0.5))); g = _e.GMASK; _e.GMASK = None; L = layer(); circle(L, (x, y), r * 0.62, fill=True); fill(cv, L, col, 0.55 * a); L = layer(); circle(L, (x, y), r * (0.7 + 1.2 * lin(t, ts, ts + 0.5)), 4); stroke_layer(cv, L, col, a); _e.GMASK = g


def grid(cv, x0, y0, cols, n, dx, dy, s, a, colf, ic='person'): folks(cv, x0, y0, cols, n, dx, dy, s, a, colf, ic)
def hund(cv, a, colf, s=None, y0=None, x0=None, dx=None, dy=None, ic='person', cols=None):
    """一百个人：竖版 10×10，横版 20×5"""
    cols = cols or P(10, 20); dx = dx or P(94, 82); dy = dy or P(84, 112); s = s or P(76, 84); x0 = CX - (cols - 1) * dx / 2 if x0 is None else x0; folks(cv, x0, y0 or P(420, 300), cols, 100, dx, dy, s, a, colf, ic)


def bucket(cv, x, y, s, lv, a, col=RED, seed=0):
    """一桶爆米花：lv 是还剩多少（1 = 满）；桶身半透明，看得见剩余高度"""
    if a <= 0.003: return
    _e.rec_box('card', x - 130 * s, y - 210 * s, x + 130 * s, y + 175 * s, '', a); wt_, wb, h0, h1 = 120 * s, 88 * s, y - 140 * s, y + 170 * s; g0_ = _e.GMASK; _e.GMASK = None
    L = layer(); fpoly(L, [(x - wt_, h0), (x + wt_, h0), (x + wb, h1), (x - wb, h1)]); fill(cv, L, (0.16, 0.17, 0.20), 0.92 * a)
    top = h1 - 14 * s - (h1 - h0 - 14 * s) * lv; r_ = np.random.default_rng(seed + 5); L = layer(); L2 = layer(); yy = h1 - 16 * s
    while yy > top - 8 * s:
        f = (h1 - yy) / (h1 - h0); hw = wb + (wt_ - wb) * f - 12 * s; n = int(hw * 2 / (24 * s))
        for i in range(n + 1): px, py = x - hw + 2 * hw * i / n + r_.uniform(-8, 8) * s, yy + r_.uniform(-8, 8) * s; q_ = r_.uniform(9, 13) * s; [circle(L, (px + math.cos(z) * q_ * 0.75, py + math.sin(z) * q_ * 0.75), q_, fill=True) for z in (r_.uniform(0, 2), r_.uniform(2, 4), r_.uniform(4, 6.2))]; circle(L2, (px - 3 * s, py - 4 * s), r_.uniform(4, 8) * s, fill=True)
        yy -= 20 * s
    fill(cv, L, (0.93, 0.80, 0.52), a); fill(cv, L2, (1.0, 0.95, 0.80), a)
    L = layer()
    for i in range(0, 6, 2): u0, u1 = i / 6 + 0.04, (i + 1) / 6 + 0.04; fpoly(L, [(x - wt_ + 2 * wt_ * u0, h0), (x - wt_ + 2 * wt_ * u1, h0), (x - wb + 2 * wb * u1, h1), (x - wb + 2 * wb * u0, h1)])
    fill(cv, L, col, 0.40 * a); L = layer(); poly(L, [(x - wt_, h0), (x + wt_, h0), (x + wb, h1), (x - wb, h1)], 5 * s, closed=True); stroke_layer(cv, L, mix(col, WHITE, 0.35), a); _e.GMASK = g0_


def ask(cv, t, i, a=1.0, ts=None):
    """章首：三张问题卡，亮第 i 张"""
    deep(cv, t); three(cv, t, a, [1.0 if j < i else on(t, ts, 0.4) if j == i else 0.0 for j in range(3)], title_='三个问题', size=P(52, 60))


def two(cv, t, a, items, y0=None, gap=None, h=None, hd=None, col=GOLD, x0=None, x1=None, size=None):
    """小结卡：标题 + 两行要点；items=[(图标, 文字, 时刻)]"""
    if hd: title(cv, hd, a, col, P(400, 230), P(64, 68))
    rows3(cv, t, [(ic, s, ts, col) for ic, s, ts in items], y0 or P(620, 430), gap or P(270, 220), h or P(210, 170), x0 or P(70, 350), x1 or P(1010, 1570), size or P(58, 64))


def hotbar(cv, x, y0, y1, w, n, a, colf):
    """十格一列的柱子（从下往上数），colf(i) → (颜色, 不透明度)"""
    h = (y1 - y0) / n
    for i in range(n):
        c, k = colf(i); L = layer(); rect(L, x - w / 2, y1 - (i + 1) * h + 5, x + w / 2, y1 - i * h - 5, r=9); fill(cv, L, c, a * k)
