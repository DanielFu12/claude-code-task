# 第 01 期分镜 · 通用件（由 scenes01.py 载入）。P(竖, 横) 给出两种画幅的坐标。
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


# ── 三维镜头（src3d/shots01.py，竖横各渲一套，满幅） ──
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
R3DX = {k: 0 for k in 'pair guests flood sweep bags leave table final minds twob'.split()}          # 横版默认把画面往左挪一点，右边留出写字的地方；满幅镜头不挪
R3DX['give'] = -270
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
def r3d(cv, t, nm, z=(1.0, 1.0), gain=1.0, at=None, shade=0.62, dx=None, dy=P(-84, 0), snap=False, clr=None):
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
    if zz > 1.001 or d_ or dy: f = cv2.warpAffine(f, np.float32([[zz, 0, CX * (1 - zz) + d_], [0, zz, H * 0.42 * (1 - zz) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if abs(d_) > 150 else cv2.BORDER_REFLECT_101)
    if clr:                                                      # 标题区清空：上面那一条换成同一行的底色，掉下来的小球从标题下方才出现
        m_ = np.clip((clr[1] - np.arange(H, dtype=np.float32)) / (clr[1] - clr[0]), 0, 1)[:, None, None] * (clr[2] if len(clr) > 2 else 1); f = f * (1 - m_) + np.median(f, axis=1, keepdims=True) * m_
    cv[:] = f * gain * (1 - shade * _VY) * (1 - P(0.40, 0.93) * _VT)
    cv *= _VB


def zoomst(cv, t, nm, t0, t1, z=(1.0, 1.06), **kw):
    """静帧慢推"""
    u = lin(t, t0, t1); zz = z[0] + (z[1] - z[0]) * u; r3d(cv, t, nm, z=(zz, zz), at=0.0, **kw)


# ── 文件原页：推近 + 荧光笔 ──
_p = os.path.join(MEDIA, 'doc', 'boxes.json'); DOCB = json.load(open(_p)) if os.path.exists(_p) else {}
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
    deep(cv, t); three(cv, t, a, [1.0 if j < i else on(t, ts, 0.4) if j == i else 0.0 for j in range(3)], title_='三道关', size=P(52, 60))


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


def check3(cv, t, a, ks, hd='三道关，都过了', tick=None):
    """三个问题 + 右侧对勾"""
    title(cv, hd, a, GOLD); y0, g, h = P(470, 280), P(236, 190), P(180, 150); x0, x1 = P(50, 380), P(1030, 1540)
    for i in range(3):
        qcard(cv, i, x0, y0 + i * g, x1, y0 + i * g + h, a, ks[i], P(52, 58)); k = pop(t, tick[i]) if tick else (1, 0)
        if k[1] > 0: icon(cv, 'check_circle', x1 - P(58, 66), y0 + i * g + h / 2, P(72, 80) * k[0], TEAL, a * k[1], glow=0.5)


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
        w_ = max(text_w(s, 'sans_black', sz) for s in L_); _shade(cv, 1300 - 50, y - sz * .9, 1300 + w_ + 20, y + (len(L_) - 1) * sz * 1.46 + sz * .9, .50 * a)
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
