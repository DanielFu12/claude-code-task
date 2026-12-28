# 第 21 期分镜 · 通用件（由 scenes21.py 载入）。P(竖, 横) 给出两种画幅的坐标。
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


# ── 三维镜头（src3d/shots21.py，竖横各渲一套，满幅） ──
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


_VY = _smooth(np.clip((_fy - P(980, 560)) / P(420, 400), 0, 1))[:, None, None]; _VT = _smooth(np.clip((P(260, 165) - _fy) / P(260, 75), 0, 1))[:, None, None]
_VB = 1 - 0.96 * np.clip((np.arange(H, dtype=np.float32) - P(1290, 885)) / P(130, 80), 0, 1)[:, None, None] ** 0.8      # 字幕那一条压到近黑：走下来、滑下来的人先隐进去，不从字幕后面穿过
R3DX = {k: 0 for k in ('pva',)}          # 横版默认把石拱往左挪一点，右边留出写字的地方
def rdx(nm): return 0 if VERT else R3DX.get(nm, -200)
_DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
@functools.lru_cache(2)
def _flow(k, i):
    a, b = [cv2.cvtColor((np.clip(cv2.resize(_r3frame(k, j), (W // 2, H // 2), interpolation=cv2.INTER_AREA), 0, 1) ** 0.6 * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) for j in (i, i + 1)]
    return [cv2.resize(_DIS.calc(x, y, None), (W, H)) * 2 for x, y in ((a, b), (b, a))]
def _between(k, i, a, b, q):
    f, g = _flow(k, i); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); R = lambda im, fl, m: cv2.remap(im, xx - m * fl[..., 0], yy - m * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return R(a, f, q) * (1 - q) + R(b, g, 1 - q) * q
AML = {}
if os.environ.get('AMLOG'): import atexit; atexit.register(lambda: print('\n'.join('%s %.2f @%.1f' % (k[0], k[1], v) for k, v in sorted(AML.items()))))
def r3d(cv, t, nm, z=(1.0, 1.0), gain=1.0, at=None, shade=0.62, dx=None, dy=0, snap=False, clr=None):
    """满幅三维镜头；at：固定取第几秒（定格）"""
    k = '%s_%s' % (nm, _o); f_ = _r3info(k)
    if not f_: MISS.add(k); return
    b = f_['base']; n = f_['n']; x = clamp(((t - b) if at is None else at) * FPS, 0, n - 1); i = int(round(x)); f = _r3frame(k, i)
    if os.environ.get('AMLOG') and at is not None: AML.setdefault((nm, round(getattr(at, 'r', 1), 2)), round(t, 1))
    if at is not None and f is not None and n > 1 and not snap and getattr(at, 'r', 1) < 0.95:   # 放慢时，两帧之间按运动方向补位（直接叠加会成双影）；接近原速就取整帧
        i = min(int(x), n - 2); q_ = x - i; f = _r3frame(k, i)
        if q_ > 0.02:
            f2 = _r3frame(k, i + 1); f = f if f2 is None else _between(k, i, f, f2, q_)
    if f is None: return
    u = clamp((t - (b if n > 1 else 0)) / max(1, n / FPS)) if n > 1 else 0; zz = z[0] + (z[1] - z[0]) * u
    d_ = rdx(nm) if dx is None else dx
    if zz > 1.001 or d_ or dy: f = cv2.warpAffine(f, np.float32([[zz, 0, CX * (1 - zz) + d_], [0, zz, H * 0.42 * (1 - zz) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if clr:                                                      # 标题区清空：上面那一条换成同一行的底色，掉下来的小球从标题下方才出现
        m_ = np.clip((clr[1] - np.arange(H, dtype=np.float32)) / (clr[1] - clr[0]), 0, 1)[:, None, None]; f = f * (1 - m_) + np.median(f, axis=1, keepdims=True) * m_
    cv[:] = f * gain * (1 - shade * _VY) * (1 - P(0.40, 0.93) * _VT)
    cv *= _VB


def zoomst(cv, t, nm, t0, t1, z=(1.0, 1.06), **kw):
    """静帧慢推"""
    u = lin(t, t0, t1); zz = z[0] + (z[1] - z[0]) * u; r3d(cv, t, nm, z=(zz, zz), at=0.0, **kw)


# ── 文件原页：推近 + 荧光笔 ──
DOCB = json.load(open(os.path.join(MEDIA, 'doc', 'boxes.json')))
def doc(cv, t, k, t0, t1, th, col=(1.0, 0.86, 0.30), w=None, cap="", dur=0.9, cx=None, bar=True, oy=0, dn=0):
    """满幅原文页，要紧的那句被荧光笔划过；th：从哪一秒开始划"""
    im = load_img('doc/%s.jpg' % k, 2200); h_, w_ = im.shape[:2]; B = DOCB[k]['lines']; u = ease(lin(t, t0, t1)); fw = (w or P(0.85, 0.82)) * (1.0 - 0.05 * u); im = im.copy(); tot = sum(b[2] - b[0] for b in B); q = ease(lin(t, th, th + dur)) * tot
    for x0, y0, x1, y1 in B:
        d = min(q, x1 - x0); q -= d
        if d > 0: X0, Y0_, X1, Y1_ = int((x0 - 0.004) * w_), int((y0 - 0.001) * h_), int((x0 + d + 0.004) * w_), int((y1 + 0.001) * h_); im[Y0_:Y1_, X0:X1] *= np.asarray(col, np.float32)
    cy = (B[0][1] + B[-1][3]) / 2 * h_; sc = W / (fw * w_); x0 = ((0.5 if cx is None else min(max(cx, fw / 2), 1 - fw / 2)) - fw / 2) * w_; yc = P(720, 400) - oy
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, yc - cy * sc]]); f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); yy = _fy[:, None, None]
    v = 1 - 0.62 * _smooth(np.clip(np.abs(yy - yc) / P(620, 460) - 0.10, 0, 1)); cv[:] = f * np.array([0.93, 0.91, 0.86], np.float32) * 0.94 * v * _smooth(np.clip((yy - P(130, 100)) / P(130, 70), 0, 1)) * (1 - 1.0 * _smooth(np.clip((yy - P(930, 520) - dn) / P(170, 90), 0, 1)))
    # 放大条：把划过的那几行原样放大，贴在下面，手机上也看得清
    k_ = pop(t, th + dur * 0.75)
    if VERT and bar and k_[1] > 0.003:
        C = [load_img('doc/%s.jpg' % k, 2200)[int((b[1] - 0.0006) * h_):int((b[3] + 0.0006) * h_), int(max(0, b[0] - 0.002) * w_):int(min(1, b[2] + 0.003) * w_)] for b in B][:3]; s_ = min(P(930, 1180) / max(c.shape[1] for c in C), P(2.6, 2.4)); C = [cv2.resize(c, None, fx=s_, fy=s_, interpolation=cv2.INTER_CUBIC) * np.asarray(col, np.float32) for c in C]
        hh = sum(c.shape[0] for c in C) + 36; ww = max(c.shape[1] for c in C) + 44; xc, yy0 = W // 2, P(905, 560) - hh // 2; _e.rec_box('card', xc - ww / 2, yy0, xc + ww / 2, yy0 + hh, '', k_[1]); card(cv, xc - ww / 2, yy0, xc + ww / 2, yy0 + hh, (0.97, 0.95, 0.90), 0.98 * k_[1], GOLD, r=14, w=4, glow=0.5); y_ = yy0 + 18
        for c in C: xx = xc - c.shape[1] // 2; cv[y_:y_ + c.shape[0], xx:xx + c.shape[1]] = cv[y_:y_ + c.shape[0], xx:xx + c.shape[1]] * (1 - k_[1]) + c * k_[1]; y_ += c.shape[0]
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


def ask(cv, t, i, a=1.0, ts=None):
    """章首：三张问题卡，亮第 i 张"""
    deep(cv, t); three(cv, t, a, [1.0 if j < i else on(t, ts, 0.4) if j == i else 0.0 for j in range(3)], title_='三个问题', size=P(52, 60))


def two(cv, t, a, items, y0=None, gap=None, h=None, hd=None, col=GOLD, x0=None, x1=None, size=None):
    """小结卡：标题 + 两行要点；items=[(图标, 文字, 时刻)]"""
    if hd: title(cv, hd, a, col, P(400, 230), P(64, 68))
    rows3(cv, t, [(ic, s, ts, col) for ic, s, ts in items], y0 or P(620, 430), gap or P(270, 220), h or P(210, 170), x0 or P(70, 350), x1 or P(1010, 1570), size or P(58, 64))


def tag(cv, s, x, y, a=1.0, col=GOLD, size=52, scale=1.0, dark=False):
    """价签：圆角纸片 + 孔"""
    if a <= 0.003: return
    size = int(size * scale); w = text_w(s, 'sans_black', size) + size * 1.5; h = size * 1.62; x0 = x - w / 2; _e.rec_box('card', x0, y - h / 2, x0 + w, y + h / 2, '', a)
    L = layer(); rect(L, x0, y - h / 2, x0 + w, y + h / 2, r=h * 0.26); fill(cv, L, (0.17, 0.19, 0.24) if dark else mix(col, PAPER, 0.80), a); L = layer(); rect(L, x0, y - h / 2, x0 + w, y + h / 2, fill=False, w=3, r=h * 0.26); stroke_layer(cv, L, col, a, glow=0.25)
    L = layer(); circle(L, (x0 + size * 0.46, y), size * 0.14, fill=True); fill(cv, L, INK, a); label(cv, s, x + size * 0.24, y, size, WHITE if dark else mix(col, (0.07, 0.05, 0.03), 0.70), a, 'sans_black', shadow=0)


R3PT = json.load(open(os.path.join(WORK, 'r3pts.json')))
def pt(nm, k):
    p = R3PT['%s_%s' % (nm, _o)][k]; return p[0] * W + rdx(nm), p[1] * H



# ── 本期部件 ──
def M(lid, *ws): return [WT(lid, w) - 0.1 for w in ws]
def cutlow(cv, t, items, t1):
    """一串“镜头 + 左下大字”：items=[(起点, 素材, 大字, 小标题, 参数)]，大字随镜头换"""
    i = max(k for k, q in enumerate(items) if t >= q[0] or k == 0); q = items[i]; te = items[i + 1][0] if i + 1 < len(items) else t1; kw = dict(q[4]) if len(q) > 4 else {}; col = kw.pop('col', WHITE); d = kw.pop('d', 0.12)
    shot(cv, t, q[1], q[0], te, **kw)
    if q[2]: low(cv, t, q[0] + d, q[2], q[3] if len(q) > 3 else None, col=col)


def two_gauge(cv, t, a, x0, x1, y, v1, v2, hd=None, k1=1.0, k2=1.0, pick=0.0, sz=None, h=None, dy=None, t1='你', t2='客人的第二选择'):
    """两个数，两根横条；pick>0 时小的那根亮起来，大的变灰"""
    sz = sz or P(46, 46); h = h or P(74, 66); dy = dy or P(178, 160)
    if hd: label(cv, hd, x0 - 14, y - P(96, 84), P(56, 56), WHITE, a, 'sans_black', 'l')
    for i, (s, v, k, c) in enumerate(((t1, v1, k1, SKY), (t2, v2, k2, GOLD))):
        yy = y + i * dy; low_ = (v1 <= v2) if i == 0 else (v2 < v1); d = pick * (0 if low_ else 0.62); c2 = mix(c, (0.30, 0.33, 0.39), d); label(cv, s, x0 - sz * 0.35, yy, sz, mix(WHITE, MUTE, d), a * k, 'sans_black', 'l')
        card(cv, x0, yy + sz * 0.80, x1, yy + sz * 0.80 + h, (0.075, 0.085, 0.11), 0.95 * a * k, mix(LINE, c2, 0.5 + 0.5 * pick if low_ else 0.4), r=h * 0.28, w=3, glow=0.6 * pick if low_ else 0.1)
        w_ = (x1 - x0 - 16) * v
        if k > 0.02 and w_ > 6: L = layer(); rect(L, x0 + 8, yy + sz * 0.80 + 8, x0 + 8 + w_, yy + sz * 0.80 + h - 8, r=min(h * 0.2, w_ / 2)); fill(cv, L, c2, a * k)


def tline(cv, t, a, ys, x0=None, x1=None, y=None, k=1.0, size=None):
    """时间轴：ys=[(位置 0–1, 年份, 说明, 时刻, 颜色)]；说明上下错开"""
    x0 = x0 or P(110, 220); x1 = x1 or P(970, 1700); y = y or P(760, 500); size = size or P(56, 64); L = layer(); line(L, (x0, y), (x0 + (x1 - x0) * k, y), 7); stroke_layer(cv, L, LINE, a)
    for i, (u, yr, s, ts, c) in enumerate(ys):
        q = on(t, ts); x = x0 + (x1 - x0) * u
        if q <= 0.003: continue
        L = layer(); circle(L, (x, y), P(17, 17) * (0.6 + 0.4 * q), fill=True); fill(cv, L, c, a * q); big(cv, yr, x, y - P(70, 74), size, a * q, c)
        for j, z in enumerate(s if isinstance(s, (list, tuple)) else [s]):
            if z: label(cv, z, x, y + P(62, 66) + j * P(54, 56), P(40, 42), WHITE, a * q, 'sans_black')


def vline_dash(cv, x, y0, y1, a, col=LINE): path(cv, [(x, y0), (x, y1)], col, a, 1.0, 3, 0.1, dash=10)


def pricetag2(cv, x, y, s1, s2, k, a, size=None, c1=(0.60, 0.65, 0.74), c2=GOLD):
    """旧价划掉，右边写新价"""
    sz = size or P(84, 96); w = text_w(s1, 'sans_black', sz); big(cv, s1, x, y, sz, a, mix(WHITE, MUTE, k)); strike(cv, x, y, w + 24, k, a)
    if k > 0.4: big(cv, s2, x, y + sz * 1.7, int(sz * 1.35), a * on(k, 0.4, 0.5), c2)


def spot(cv, x, y, s, a, col=GOLD, size=None, dx=0, dy=-120, sub=None):
    """三维画面上的标注：小圆点 + 引线 + 字"""
    if a <= 0.003: return
    size = size or P(52, 54); X, Y = x + dx, y + dy; L = layer(); circle(L, (x, y), 10, fill=True); line(L, (x, y), (X, Y + (size * 0.8 if dy < 0 else -size * 0.8)), 4); stroke_layer(cv, L, col, a, glow=0.6); w = text_w(s, 'sans_black', size); _shade(cv, X - w / 2 - 20, Y - size * 0.7, X + w / 2 + 20, Y + size * 0.7, 0.55 * a); label(cv, s, X, Y, size, WHITE, a, 'sans_black')
def spt(cv, nm, k, s, a, **kw): x, y = pt(nm, k); spot(cv, x, y, s, a, **kw)


def plate(cv, x0, y0, x1, y1, a):
    """字压在灯火楼群上时垫的深色底板"""
    if a > 0.003: L = layer(); rect(L, x0, y0, x1, y1, r=16); fill(cv, L, (0.03, 0.04, 0.07), 0.80 * a)
def head2(cv, s1, s2, a1, a2, y=None, sz=None, c1=WHITE, c2=GOLD, x=None):
    """画面上部两行大字"""
    y = y or P(330, 200); sz = sz or P(74, 76); label(cv, s1, x or CX, y, sz, c1, a1, 'sans_black'); label(cv, s2, x or CX, y + sz * 1.42, sz, c2, a2, 'sans_black')


def neq(cv, t, s1, s2, k1, k2, k3, c1=WHITE, c2=GOLD, sz=None, op='≠', g=GOLDG):
    """大字金句：甲 ≠ 乙（竖版三行，横版一行）"""
    sz = sz or P(150, 150); z = pop(t, k2)
    if VERT: big(cv, s1, CX, 560, sz, on(t, k1), c1); big(cv, op, CX, 765, 160, z[1], RED, scale=z[0]); big(cv, s2, CX, 965, sz, on(t, k3), c2, g)
    else:
        w1, w0, w2 = text_w(s1, 'sans_black', sz), text_w(op, 'sans_black', 180), text_w(s2, 'sans_black', sz); g_ = 70; x = 960 - (w1 + w0 + w2 + 2 * g_) / 2
        big(cv, s1, x + w1 / 2, 480, sz, on(t, k1), c1); big(cv, op, x + w1 + g_ + w0 / 2, 480, 180, z[1], RED, scale=z[0]); big(cv, s2, x + w1 + w0 + 2 * g_ + w2 / 2, 480, sz, on(t, k3), c2, g)


def check3(cv, t, a, ks, hd='三个问题，都过了', tick=None):
    """三个问题 + 右侧对勾"""
    title(cv, hd, a, GOLD); y0, g, h = P(470, 280), P(236, 190), P(180, 150); x0, x1 = P(50, 380), P(1030, 1540)
    for i in range(3):
        qcard(cv, i, x0, y0 + i * g, x1, y0 + i * g + h, a, ks[i], P(52, 58)); k = pop(t, tick[i]) if tick else (1, 0)
        if k[1] > 0: icon(cv, 'check_circle', x1 - P(58, 66), y0 + i * g + h / 2, P(72, 80) * k[0], TEAL, a * k[1], glow=0.5)


# ── 世界地图（Natural Earth 1:5000 万，公有领域） ──
LAND = json.load(open(os.path.join(MEDIA, 'land.json')))
MAPB = P((-88, 112, 74, -62), (-135, 165, 66, -52))
def mxy(lon, lat):
    l0, l1, a1, a0 = MAPB; s = (l1 - l0); my = lambda q: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(q) / 2))); k = W / s; yc = (my(a1) + my(a0)) / 2; return (lon - l0) * k, P(740, 460) - (my(lat) - yc) * k * P(1.0, 0.94)
@functools.lru_cache(2)
def _landimg(_):
    S = 2; L = np.zeros((H * S, W * S), np.uint8)
    for r in LAND: cv2.fillPoly(L, [np.int32([[p[0] * S, p[1] * S] for p in (mxy(x, max(-75, min(80, y))) for x, y in r)])], 255, cv2.LINE_AA)
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; e = np.clip(cv2.GaussianBlur(L, (0, 0), 5) - 0, 0, 1) * (1 - L); return L, e
def worldmap(cv, t, a=1.0):
    deep(cv, t, (0.03, 0.065, 0.12)); L, e = _landimg(0); cv[:] = cv * (1 - 0.92 * L[..., None] * a) + np.array([0.17, 0.215, 0.28], np.float32) * L[..., None] * a; cv += e[..., None] * np.array([0.10, 0.22, 0.34], np.float32) * a

def say(cv, t, ts, lines, col=GOLD, te=None, size=None, y=None, top=False):
    """三维画面配字：竖版居中叠在上方，横版左对齐放在右侧空处；每行横版 ≤7 字"""
    a = on(t, ts) if te is None else fade(t, ts, te, 0.3, 0.2); L_ = [lines] if isinstance(lines, str) else lines
    if a <= 0.003: return
    if VERT:
        sz = size or 78; y = y or 330
        for i, s in enumerate(L_): label(cv, s, CX, y + i * sz * 1.36, sz, col if i == len(L_) - 1 else WHITE, a, 'sans_black')
    else:
        if top: s = '，'.join(L_); label(cv, s, CX, 205, min(76, int(1500 / (text_w(s, 'sans_black', 100) / 100))), col, a, 'sans_black'); return      # 拱太宽、右边没地方时，字并成一行放在上方
        sz = size or 72; y = y or 430; sz = int(min(sz, 540 / max(text_w(s, 'sans_black', 100) / 100 for s in L_)))
        for i, s in enumerate(L_): label(cv, s, 1300, y + i * sz * 1.46, sz, col if i == len(L_) - 1 else WHITE, a, 'sans_black', 'l')


def docs(cv, t, k, t0, t1, th, main=None, ts=None, col=GOLD, **kw):
    """原页 + 下面一行中文大意"""
    doc(cv, t, k, t0, t1, th, **kw)
    if main: q = on(t, ts or th); ls = main if isinstance(main, (list, tuple)) else [main]; [label(cv, s, CX, P(1130, 740) + kw.get('dn', 0) * 0.42 + i * P(100, 96), P(66, 74), col if i == len(ls) - 1 else WHITE, q, 'sans_black') for i, s in enumerate(ls)]


def nlab(cv, s, a):
    """实拍上大数字头顶的一行说明；连同数字一起垫一层柔和暗影"""
    x, y = P(56, 96), P(1186, 744) - P(130, 136); _shade(cv, x - 40, y - 50, x + max(P(620, 700), text_w(s, 'sans_black', P(46, 48)) + 40), y + P(220, 230), 0.52 * a); label(cv, s, x - 12, y, P(46, 48), WHITE, a, 'sans_black', 'l')


class At(float): r = 1.0          # 带着放慢的倍数：1 = 原速
def am(t, pts):
    """旁白时刻 → 母带秒：pts=[(片中时刻, 母带第几帧)]，分段线性"""
    if t <= pts[0][0]: return At(pts[0][1] / FPS)
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b: q = At((x + (y - x) * (t - a) / max(1e-6, b - a)) / FPS); q.r = (y - x) / max(1e-6, b - a) / FPS; return q
    return At(pts[-1][1] / FPS)
def loop3(cv, t, t0, nm='loop', sp=1.0, **kw): r3d(cv, t, nm, at=((t - t0) * sp) % ((_r3info('%s_%s' % (nm, _o)) or dict(n=120))['n'] / FPS), snap=True, **kw)


# ── 二维石头：带花岗岩纹理、写着字的石块。可以散在地上，也可以砌成一座拱 ──
@functools.lru_cache(1)
def _granite():
    """花岗岩纹理（程序生成，亮度约 0.3，字压在上面也清楚）"""
    r = np.random.default_rng(21); n = np.zeros((900, 900), np.float32)
    for s_, w_ in ((1.1, 0.42), (3.0, 0.55), (9, 0.55), (34, 0.75)): q = cv2.GaussianBlur(r.standard_normal((900, 900)).astype(np.float32), (0, 0), s_); n += w_ * q / q.std()
    n /= n.std(); sp = (cv2.GaussianBlur(r.standard_normal((900, 900)).astype(np.float32), (0, 0), 1.3) > 0.55).astype(np.float32); sp = cv2.GaussianBlur(sp, (0, 0), 0.8)
    v = 0.33 + 0.050 * np.clip(n, -2.2, 2.2) - 0.085 * sp; return np.stack([v * 1.04, v * 0.965, v * 0.86], -1)


@functools.lru_cache(256)
def _stonepatch(poly, txt, size, tint, seed, tcol):
    """一块石头的贴片：多边形（相对重心）→ rgb, alpha, 字的 alpha, 边长"""
    P_ = np.array(poly, np.float32); q = 16; x0, y0 = P_.min(0) - q; x1, y1 = P_.max(0) + q; w, h = int(x1 - x0) + 2, int(y1 - y0) + 2; S = 3; m = np.zeros((h * S, w * S), np.uint8); cv2.fillPoly(m, [np.int32((P_ - [x0, y0]) * S)], 255, cv2.LINE_AA); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m = np.clip((cv2.GaussianBlur(m, (0, 0), 4.5) - 0.5) * 5 + 0.5, 0, 1)            # 棱角磨圆
    G = _granite(); r = np.random.default_rng(seed); oy, ox = r.integers(0, max(1, 900 - h)), r.integers(0, max(1, 900 - w)); g = np.resize(G, (max(900, h), max(900, w), 3)) if h > 900 or w > 900 else G; im = g[oy:oy + h, ox:ox + w].copy()
    d = cv2.GaussianBlur(m, (0, 0), 9); gy, gx = np.gradient(d); im *= (1 + np.clip(-(gx * 0.55 + gy * 1.0) * -13, -0.42, 0.62))[..., None]; im *= (0.80 + 0.26 * np.clip(1 - np.arange(h) / h, 0, 1))[:, None, None]; im = im * (1 - tint[3]) + im * np.asarray(tint[:3], np.float32) * 3.0 * tint[3]
    ta = np.zeros((h, w), np.float32); L_ = txt.split('/') if txt else []; k = len(L_)
    for i, s in enumerate(L_):
        _, al = text_patch(s, 'sans_black', size); th, tw = al.shape; cx, cy = -x0, -y0 + (i - (k - 1) / 2) * size * 1.22; X, Y = int(round(cx - tw / 2)), int(round(cy - th / 2)); ax, ay, bx, by = max(0, X), max(0, Y), min(w, X + tw), min(h, Y + th)
        if bx > ax and by > ay: ta[ay:by, ax:bx] = np.maximum(ta[ay:by, ax:bx], al[ay - Y:by - Y, ax - X:bx - X])
    sh = np.clip(cv2.GaussianBlur(ta, (0, 0), size * 0.13) * 1.5, 0, 1); im *= (1 - 0.72 * sh)[..., None]; im = im * (1 - ta[..., None]) + np.asarray(tcol, np.float32) * ta[..., None]
    return im, m, ta, (x0, y0)


def stone(cv, poly, x, y, txt='', size=46, a=1.0, rot=0.0, tint=(0.6, 0.6, 0.6, 0.0), seed=1, glow=0.0, gcol=GOLD, dim=0.0, tcol=WHITE):
    """画一块石头：重心放在 (x, y)，转 rot 度；glow：边缘发亮；dim：压暗"""
    if a <= 0.004: return
    im, m, ta, (x0, y0) = _stonepatch(tuple(map(tuple, poly)), txt, int(size), tuple(tint), seed, tuple(tcol)); h, w = m.shape; cx, cy = -x0, -y0
    if abs(rot) > 0.15:
        R = int(math.hypot(w, h)) + 4; M_ = cv2.getRotationMatrix2D((cx, cy), rot, 1.0); M_[0, 2] += R / 2 - cx; M_[1, 2] += R / 2 - cy; im = cv2.warpAffine(im, M_, (R, R), flags=cv2.INTER_LINEAR); m = cv2.warpAffine(m, M_, (R, R), flags=cv2.INTER_LINEAR); ta = cv2.warpAffine(ta, M_, (R, R), flags=cv2.INTER_LINEAR); h = w = R; cx = cy = R / 2
    X, Y = int(round(x - cx)), int(round(y - cy)); ax, ay, bx, by = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if bx <= ax or by <= ay: return
    sl = (slice(ay - Y, by - Y), slice(ax - X, bx - X)); reg = cv[ay:by, ax:bx]; M1 = m[sl][..., None] * a; reg *= 1 - M1; reg += im[sl] * M1 * (1 - 0.62 * dim)
    if glow > 0.01:
        e = np.clip(cv2.GaussianBlur(m, (0, 0), 7) - cv2.erode(m, np.ones((7, 7), np.uint8)) * 0.72, 0, 1)[sl]; reg += e[..., None] * np.asarray(gcol, np.float32) * glow * a * 0.95
    if txt:
        np.maximum(TMASK[ay:by, ax:bx], ta[sl] * a, out=TMASK[ay:by, ax:bx])
        if _e.REC is not None and a * _e.CUR_W >= _e.AUD_MIN:
            ys, xs = np.nonzero(ta > 0.3)
            if len(xs): _e.rec_box('text', X + xs.min(), Y + ys.min(), X + xs.max(), Y + ys.max(), txt.replace('/', ''), a)


def wedge(i, n, r, R, gap=5, a0=0.0):
    """第 i 块拱石（从左脚数起）：返回 (相对重心的多边形, 重心 x, 重心 y)，圆心在原点"""
    th0, th1 = math.pi - (math.pi - 2 * a0) * i / n - a0, math.pi - (math.pi - 2 * a0) * (i + 1) / n - a0; q = []
    for rr, (u, v) in ((R, (th0, th1)), (r, (th1, th0))):
        e = gap / rr * (1 if u > v else -1); q += [(rr * math.cos(u - e + (v - u + 2 * e) * j / 10), -rr * math.sin(u - e + (v - u + 2 * e) * j / 10)) for j in range(11)]
    m_ = (th0 + th1) / 2; rm = (r + R) / 2; cx, cy = rm * math.cos(m_), -rm * math.sin(m_); return [(round(x - cx, 2), round(y - cy, 2)) for x, y in q], cx, cy


GEO = P((540, 1090, 225, 490), (960, 800, 210, 470))           # 圆心 x、地面 y、内半径、外半径
def arch2(cv, t, items, ts, a=1.0, geo=None, size=None, a0=0.0, drop=0.5, loop=None, lsp=0.5, tints=None, hot=-1, hotk=0.0, dims=None, fall=None, ground=True, gone=None, rev=False, lcol=GOLD, lw=1.0):
    """写着字的石头砌成拱：items=['文字/第二行', …]（左 → 右）；ts[i] 第 i 块落定的时刻；loop：从哪一秒起有光沿着拱走一圈再从地面回到起点；
    fall=(时刻, [(x, y, rot), …])：散落到地上的位置；gone={i: (时刻, dx, dy)}：第 i 块被抽走"""
    cx, yb, r, R = geo or GEO; n = len(items); size = size or P(46, 46); done = [ease(lin(t, x - drop, x)) for x in ts]
    if ground: L = layer(); line(L, (cx - R - P(26, 120), yb + 8), (cx + R + P(26, 120), yb + 8), 5); stroke_layer(cv, L, mix(LINE, lcol, 0.5 if loop and t > loop else 0), a)
    for i, s in enumerate(items):
        k = done[i]
        if k <= 0.003: continue
        poly, dx, dy = wedge(i, n, r, R, a0=a0); x, y = cx + dx, yb + dy - 150 * (1 - k) ** 1.6; rot = (1 - k) * (8 if i % 2 else -8); al = a * min(1, k * 2.2); gl = 1.1 * max(0, 1 - abs(t - ts[i]) / 0.5) if t >= ts[i] - 0.02 else 0
        if loop is not None and t > loop: u = ((t - loop) * lsp) % 1.0; u = 1 - u if rev else u; d_ = abs(u / 0.72 - (i + .5) / n); gl += 0.9 * max(0, 1 - d_ * n * 0.9)
        if fall:
            q = lin(t, fall[0] + 0.05 * i, fall[0] + 0.05 * i + 0.8); fx, fy, fr = fall[1][i]; x += (fx - x) * q; y += (fy - y) * q * q; rot += fr * ease(q)
        if gone and i in gone: q = ease(lin(t, gone[i][0], gone[i][0] + 0.9)); x += gone[i][1] * q; y += gone[i][2] * q; al *= 1 - 0.0 * q
        tn = (tints or {}).get(i, (0.6, 0.6, 0.6, 0.0)); stone(cv, poly, x, y, s, size, al, rot, tn, seed=3 + i, glow=gl + (hotk if i == hot else 0), gcol=RED if (i == hot and hotk > 0 and lcol == RED) else lcol, dim=(dims or {}).get(i, 0))
    if loop is not None and t > loop - 0.4 and not fall: looplight(cv, t, loop, a * on(t, loop - 0.4, 0.4), cx, yb, R + P(26, 28), lsp, rev, lcol, lw)


def looplight(cv, t, t0, a, cx, yb, R, sp=0.5, rev=False, col=GOLD, lw=1.0):
    """沿拱外缘走一圈、再从地面绕回来的光"""
    pts = [(cx + R * math.cos(math.pi * (1 - j / 40)), yb - R * math.sin(math.pi * (1 - j / 40))) for j in range(41)] + [(cx + R, yb + 26), (cx - R, yb + 26), (cx - R, yb)]
    if rev: pts = pts[::-1]
    path(cv, pts, mix(LINE, col, 0.55), a * 0.9, 1.0, 4, 0.25); u = ((t - t0) * sp) % 1.0 if t > t0 else 0
    for j in range(14): q = u - j * 0.011; x, y = ppos(pts, q % 1.0) if (q > 0 or t - t0 > 1 / sp) else (None, None); L = layer(); x is not None and (circle(L, (x, y), max(2, (11 - j * 0.65) * lw), fill=True), fill(cv, L, mix(WHITE, col, min(1, 0.2 + j * 0.09)), a * (1 - j / 15)))
    x, y = ppos(pts, u); g = _e.GMASK; _e.GMASK = None; L = layer(); circle(L, (x, y), 8, fill=True); stroke_layer(cv, L, col, a, glow=2.6); _e.GMASK = g


def rblock(w, h, seed=1):
    """不太规则的方石块（四角各偏一点），给散在地上的石头用"""
    r = np.random.default_rng(seed); j = lambda: float(r.uniform(-0.05, 0.05)); return [(round(-w / 2 + j() * w, 1), round(-h / 2 + j() * h, 1)), (round(w / 2 + j() * w, 1), round(-h / 2 + j() * h, 1)), (round(w / 2 + j() * w, 1), round(h / 2 + j() * h * .4, 1)), (round(-w / 2 + j() * w, 1), round(h / 2 + j() * h * .4, 1))]


def blocks(cv, t, items, a=1.0, size=None, drop=0.45, tint=None, dims=None):
    """散放的石块：items=[(文字, x, y, w, h, 转角, 落定时刻)]"""
    for i, (s, x, y, w, h, rot, ts) in enumerate(items):
        k = ease(lin(t, ts - drop, ts))
        if k <= 0.003: continue
        gl = 1.1 * max(0, 1 - abs(t - ts) / 0.5) if t >= ts - 0.02 else 0; stone(cv, rblock(w, h, 11 + i), x, y - 170 * (1 - k) ** 1.6, s, size or P(52, 52), a * min(1, k * 2.2), rot * k, (tint or {}).get(i, (0.6, 0.6, 0.6, 0.0)), 20 + i, glow=gl, dim=(dims or {}).get(i, 0))


def cause(cv, t, a, s1, s2, k1, k2, x=None, y=None, sz=None):
    """“因为……，所以……”一行（竖版两行）"""
    sz = sz or P(60, 58); y = y or P(1140, 236); g1, g2 = on(t, k1), on(t, k2)
    if VERT:
        for yy, h_, s, g, c in ((y, '因为', s1, g1, SKY), (y + sz * 1.42, '所以', s2, g2, GOLD)): w1 = text_w(h_, 'sans_black', sz * .8) + 24; w2 = text_w(s, 'sans_black', sz); xx = CX - (w1 + w2) / 2; label(cv, h_, xx - sz * .28, yy, int(sz * .8), c, a * g, 'sans_black', 'l'); label(cv, s, xx + w1 - sz * .35, yy, sz, WHITE, a * g, 'sans_black', 'l')
    else:
        W_1 = [text_w('因为', 'sans_black', sz * .8) + 18, text_w(s1, 'sans_black', sz) + 50, text_w('所以', 'sans_black', sz * .8) + 18, text_w(s2, 'sans_black', sz)]; xx = (x or CX) - sum(W_1) / 2
        for s, w_, g, c, z in zip(('因为', s1, '所以', s2), W_1, (g1, g1, g2, g2), (SKY, WHITE, GOLD, WHITE), (.8, 1, .8, 1)): label(cv, s, xx - sz * z * .35, y, int(sz * z), c, a * g, 'sans_black', 'l'); xx += w_


# ── 前 20 期的一面墙：每期一格画面 ──
def wall(cv, t, a, lit, x0=None, y0=None, w=None, h=None, cols=None, g=None, zoom=0.0):
    """lit(i) → 0–1 点亮程度；格子图在 media/ep/01.jpg…20.jpg"""
    cols = cols or P(4, 5); rows = 20 // cols; g = g or P(14, 14); x0 = P(40, 180) if x0 is None else x0; y0 = P(250, 150) if y0 is None else y0; w = w or P(1000, 1560); h = h or P(1090, 760); cw, ch = (w - g * (cols - 1)) / cols, (h - g * (rows - 1)) / rows
    for i in range(20):
        r_, c = divmod(i, cols); X, Y = x0 + c * (cw + g), y0 + r_ * (ch + g); k = lit(i)
        if a * k > 0.01: _tile(cv, 'ep/%02d.jpg' % (i + 1), X, Y, cw, ch, a * (0.12 + 0.88 * k), k)


def _tile(cv, k, x0, y0, w, h, a, br=1.0):
    im = _tileimg(k, int(w), int(h)); m = _rmask(int(w), int(h), 12)[..., None] * a; X, Y = int(x0), int(y0); reg = cv[Y:Y + int(h), X:X + int(w)]; reg *= 1 - m; reg += im * m * (0.35 + 0.65 * br)
@functools.lru_cache(64)
def _tileimg(k, w, h): return cover(load_img(k), w, h, 1.0)


# ── 美国本土示意图（海岸线取自 land.json，边界线手绘近似） ──
USB = [(-130, 48.4), (-123.2, 48.3), (-123, 49), (-95.2, 49), (-94.6, 48.7), (-92, 48.3), (-89.6, 48), (-88.4, 48.3), (-84.8, 46.8), (-84.5, 46.4), (-82.5, 45.3), (-82.4, 43), (-83.1, 42.1), (-82.7, 41.7), (-79, 42.7), (-79, 43.3), (-76.8, 43.6), (-75, 45), (-71.5, 45), (-70.3, 46.2), (-69.2, 47.4), (-68.3, 47.3), (-67.8, 45.7), (-67, 44.8), (-60, 44), (-60, 24.3), (-90, 24.3), (-97.1, 25.9), (-99.5, 27.5), (-101.4, 29.8), (-103, 29), (-104.5, 29.6), (-106.5, 31.8), (-108.2, 31.8), (-108.2, 31.3), (-111, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-130, 32.5)]
def usxy(lon, lat): k = P(16.6, 22.0); return CX + (lon + 96) * k, P(790, 562) - (lat - 38) * k * 1.27
@functools.lru_cache(1)
def _usmask():
    S = 2; L = np.zeros((H * S, W * S), np.uint8); B = L.copy()
    for r in LAND:
        q = [p for p in r if -170 < p[0] < -40 and 5 < p[1] < 84]
        if len(q) > 20: cv2.fillPoly(L, [np.int32([[c * S for c in usxy(*p)] for p in r])], 255)
    cv2.fillPoly(B, [np.int32([[c * S for c in usxy(*p)] for p in USB])], 255); return cv2.resize(cv2.GaussianBlur(cv2.bitwise_and(L, B), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def usoutline(cv, a):
    m = _usmask(); e = np.clip(cv2.GaussianBlur(m, (0, 0), 4) * 1.6, 0, 1) * (1 - m); cv[:] = cv * (1 - 0.9 * m[..., None] * a) + np.array([0.15, 0.20, 0.28], np.float32) * m[..., None] * a; cv += e[..., None] * np.array([0.10, 0.22, 0.36], np.float32) * a
def _uspts(n=312):
    C = [(-87.7, 41.9, 9), (-74, 40.8, 11), (-118.2, 34, 11), (-122.3, 37.7, 7), (-95.4, 29.8, 6), (-96.8, 32.8, 6), (-84.4, 33.8, 5), (-80.3, 25.9, 5), (-82.4, 28, 4), (-83.1, 42.4, 4), (-75.2, 40, 6), (-77, 38.9, 5), (-71.2, 42.3, 4), (-93.2, 45, 3), (-90.2, 38.6, 3), (-104.9, 39.7, 3), (-112, 33.5, 3), (-122.3, 47.5, 3), (-81.6, 41.4, 3), (-83, 40, 3), (-86.2, 39.8, 2), (-94.6, 39.1, 2), (-90, 35.1, 2), (-80.8, 35.2, 3), (-117.1, 32.9, 3), (-79.9, 40.4, 2), (-122.7, 45.5, 2), (-111.9, 40.7, 1), (-98.5, 29.5, 2), (-90.1, 30, 1), (-86.8, 36.1, 2), (-97.5, 35.5, 2), (-96, 41.2, 1), (-106.6, 35.1, 1), (-115.1, 36.2, 1), (-78.6, 35.8, 2), (-81.4, 28.5, 3), (-76.2, 43, 2), (-87.9, 43, 2)]
    r = np.random.default_rng(5); w = np.array([c[2] for c in C], float); w /= w.sum(); out = []
    while len(out) < n:
        c = C[r.choice(len(C), p=w)]; x, y = c[0] + r.normal(0, 1.5), c[1] + r.normal(0, 1.1); X, Y = usxy(x, y)
        if 0 <= int(X) < W and 0 <= int(Y) < H and _usmask()[int(Y), int(X)] > 0.9: out.append((x, y))
    return out
USPTS = _uspts()
