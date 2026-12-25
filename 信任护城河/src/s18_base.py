# 第 18 期分镜 · 通用件（由 scenes18.py 载入）。P(竖, 横) 给出两种画幅的坐标。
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


# ── 三维镜头（src3d/shots18.py，竖横各渲一套，满幅） ──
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
def r3d(cv, t, nm, z=(1.0, 1.0), gain=1.0, at=None, shade=0.62):
    """满幅三维镜头；at：固定取第几秒（定格）"""
    k = '%s_%s' % (nm, _o); f_ = _r3info(k)
    if not f_: MISS.add(k); return
    b = f_['base']; n = f_['n']; x = clamp(((t - b) if at is None else at) * FPS, 0, n - 1); i = int(round(x)); f = _r3frame(k, i)
    if f is None: return
    u = clamp((t - (b if n > 1 else 0)) / max(1, n / FPS)) if n > 1 else 0; zz = z[0] + (z[1] - z[0]) * u
    if zz > 1.001: f = cv2.warpAffine(f, np.float32([[zz, 0, CX * (1 - zz)], [0, zz, H * 0.42 * (1 - zz)]]), (W, H), flags=cv2.INTER_LINEAR)
    cv[:] = f * gain * (1 - shade * _VY) * (1 - 0.40 * _VT)
    cv *= _VB
    if nm in ('ask', 'shop', 'b4', 'z4') and VERT: cv[:400] *= np.clip((np.arange(400, dtype=np.float32) - 200) / 200, 0, 1)[:, None, None]      # 顶上的吊灯只露半截
    if nm in ('ask', 'z4', 'shopc') and VERT: n = 400 if nm == 'shopc' else 500; cv[:n + 60] *= 0.22 + 0.78 * _smooth(np.clip((np.arange(n + 60, dtype=np.float32) - n + 40) / 100, 0, 1))[:, None, None]      # 货架顶层压进暗处，标题后面不留亮盒子


def stentshot(cv, t, t0, t1, txt, bg='cath3', cap='支架为示意图'):
    """心脏支架特写：导管室实拍虚化打底，前面一枚金属网支架慢慢推近"""
    bgshot(cv, t, bg, t0, t1, 0.24); u = lin(t, t0, t1); a = on(t, t0, 0.3); s = P(900, 980) * (0.94 + 0.10 * u); spr(cv, 'stent', CX, P(720, 420) - 6 * math.sin(u * 3), s, a); label(cv, cap, P(60, W - 60), P(1330, 900), P(26, 24), MUTE, a * 0.9, 'sans_med', P('l', 'r')); low(cv, t, t0 + 0.05, txt)


def zoomst(cv, t, nm, t0, t1, z=(1.0, 1.06), **kw):
    """静帧慢推"""
    u = lin(t, t0, t1); zz = z[0] + (z[1] - z[0]) * u; r3d(cv, t, nm, z=(zz, zz), at=0.0, **kw)
    if (nm in ('tri', 'z3') or (nm in ('rig', 'two') and kw.get('gain', 1) < 0.5)) and VERT: n = 500 if nm == 'rig' else 370 if nm == 'z3' else 420; cv[:n] *= np.clip((np.arange(n, dtype=np.float32) - (n - 160)) / 160, 0, 1)[:, None, None]      # 顶上的吊灯只露半截，压到纯黑


# ── 文件原页：推近 + 荧光笔 ──
DOCB = json.load(open(os.path.join(MEDIA, 'doc', 'boxes.json')))
def doc(cv, t, k, t0, t1, th, col=(1.0, 0.86, 0.30), w=None, cap='', dur=0.9):
    """满幅原文页，要紧的那句被荧光笔划过；th：从哪一秒开始划"""
    im = load_img('doc/%s.jpg' % k, 2200); h_, w_ = im.shape[:2]; B = DOCB[k]['lines']; u = ease(lin(t, t0, t1)); fw = (w or P(0.85, 0.82)) * (1.0 - 0.05 * u); im = im.copy(); tot = sum(b[2] - b[0] for b in B); q = ease(lin(t, th, th + dur)) * tot
    for x0, y0, x1, y1 in B:
        d = min(q, x1 - x0); q -= d
        if d > 0: X0, Y0_, X1, Y1_ = int((x0 - 0.004) * w_), int((y0 - 0.001) * h_), int((x0 + d + 0.004) * w_), int((y1 + 0.001) * h_); im[Y0_:Y1_, X0:X1] *= np.asarray(col, np.float32)
    cy = (B[0][1] + B[-1][3]) / 2 * h_; sc = W / (fw * w_); x0 = (0.5 - fw / 2) * w_; yc = P(720, 400)
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, yc - cy * sc]]); f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); yy = _fy[:, None, None]
    v = 1 - 0.62 * _smooth(np.clip(np.abs(yy - yc) / P(620, 460) - 0.10, 0, 1)); cv[:] = f * np.array([0.93, 0.91, 0.86], np.float32) * 0.94 * v * _smooth(np.clip((yy - P(130, 100)) / P(130, 70), 0, 1)) * (1 - 1.0 * _smooth(np.clip((yy - P(930, 520)) / P(170, 90), 0, 1)))
    # 放大条：把划过的那几行原样放大，贴在下面，手机上也看得清
    k_ = pop(t, th + dur * 0.75)
    if VERT and k_[1] > 0.003:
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


def hotbar(cv, x, y0, y1, w, n, a, colf):
    """十格一列的柱子（从下往上数），colf(i) → (颜色, 不透明度)"""
    h = (y1 - y0) / n
    for i in range(n):
        c, k = colf(i); L = layer(); rect(L, x - w / 2, y1 - (i + 1) * h + 5, x + w / 2, y1 - i * h - 5, r=9); fill(cv, L, c, a * k)


# ── 本期部件：三维小物件贴图、价签、高度尺、乘法算式、柜台标注 ──
@functools.lru_cache(None)
def _spr(nm):
    im = cv2.imread(os.path.join(MEDIA, 'sp', nm + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; ys, xs = np.nonzero(im[..., 3] > 0.03); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; rgb = im[..., 2::-1]; rgb = rgb * 1.32 / (1 + 0.24 * np.maximum(0, rgb - 0.4)); return rgb, im[..., 3]
@functools.lru_cache(96)
def _sprs(nm, h):
    rgb, a = _spr(nm); s = min(h / rgb.shape[0], 1.45 * h / rgb.shape[1]); h = max(2, int(rgb.shape[0] * s)); w = max(2, int(rgb.shape[1] * s)); ip = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC; return cv2.resize(rgb, (w, h), interpolation=ip), np.clip(cv2.resize(a, (w, h), interpolation=ip), 0, 1)
def spr(cv, nm, x, y, h, a=1.0, dim=0.0, glow=0.0, col=GOLD):
    """三维小物件：以 (x, y) 为中心、高 h；dim 压暗；glow 背后的光"""
    if a <= 0.003: return
    rgb, al = _sprs(nm, max(4, int(h / 2) * 2)); H_, W_ = cv.shape[:2]
    if glow > 0:
        q = int(h * 0.80); g = _glow(q); x0, y0 = int(x) - q, int(y) - q; ax, ay, bx, by = max(0, x0), max(0, y0), min(W_, x0 + 2 * q + 1), min(H_, y0 + 2 * q + 1)
        if bx > ax and by > ay: cv[ay:by, ax:bx] += g[ay - y0:by - y0, ax - x0:bx - x0, None] * np.asarray(col, np.float32) * 0.42 * glow * a
    _e.rec_box('card', x - al.shape[1] / 2, y - h / 2, x + al.shape[1] / 2, y + h / 2, '', a); blit(cv, rgb * (1 - 0.72 * dim), al, x, y, 'c', a)


def tag(cv, s, x, y, a=1.0, col=GOLD, size=52, scale=1.0, dark=False):
    """价签：圆角纸片 + 孔"""
    if a <= 0.003: return
    size = int(size * scale); w = text_w(s, 'sans_black', size) + size * 1.5; h = size * 1.62; x0 = x - w / 2; _e.rec_box('card', x0, y - h / 2, x0 + w, y + h / 2, '', a)
    L = layer(); rect(L, x0, y - h / 2, x0 + w, y + h / 2, r=h * 0.26); fill(cv, L, (0.17, 0.19, 0.24) if dark else mix(col, PAPER, 0.80), a); L = layer(); rect(L, x0, y - h / 2, x0 + w, y + h / 2, fill=False, w=3, r=h * 0.26); stroke_layer(cv, L, col, a, glow=0.25)
    L = layer(); circle(L, (x0 + size * 0.46, y), size * 0.14, fill=True); fill(cv, L, INK, a); label(cv, s, x + size * 0.24, y, size, WHITE if dark else mix(col, (0.07, 0.05, 0.03), 0.70), a, 'sans_black', shadow=0)


def pt(nm, k):
    q = _r3info('%s_%s' % (nm, _o)); p = (q or {}).get('pts', {}).get(k, (0.5, 0.5)); return p[0] * W, p[1] * H


SKY0, SKY1 = np.array([0.030, 0.050, 0.100], np.float32), np.array([0.13, 0.16, 0.22], np.float32)
def skyb(cv, t, t0=0.0, gain=0.30):
    """高度尺的底：云海实拍虚化，越往上越蓝越暗"""
    bgshot(cv, t, 'glider2', t0, t0 + 40, gain); u = (_fy / H)[:, None, None]; cv *= 0.75; cv += SKY0 * (1 - u) * 1.2 + SKY1 * u * 0.55


def ruler(cv, a, k=1.0, x=None, y0=None, y1=None, top='高处', bot='地面'):
    """高度尺：从地面往上长。返回 f(h) → y，h 从 0（地面）到 1（最高）"""
    x = x or P(150, 330); y0 = y0 or P(400, 200); y1 = y1 or P(1290, 850); f = lambda h: y1 - (y1 - y0) * h
    if a > 0.003:
        L = layer(); line(L, (x, y1), (x, f(k)), 7); n = 20
        for i in range(n + 1):
            if i / n <= k + 1e-6: w = 34 if i % 5 == 0 else 18; line(L, (x, f(i / n)), (x + w, f(i / n)), 5 if i % 5 == 0 else 3)
        stroke_layer(cv, L, SKY, a, glow=0.4); L = layer(); line(L, (P(60, 200), y1), (P(1020, 1720), y1), 5); stroke_layer(cv, L, LINE, a)
        label(cv, bot, x - P(50, 60), y1 - 30, P(32, 34), MUTE, a, 'sans_black'); label(cv, top, x - P(50, 60), f(1) + 6, P(32, 34), SKY, a * on(k, 0.9, 0.1), 'sans_black')
    return f


def onruler(cv, f, h, nm, x, s, a, name=None, col=WHITE, dash=True, size=None, side=1, glow=0.0, rx=None):
    """尺子上高 h 处的一样东西：贴图 + 名字 + 虚线"""
    if a <= 0.003: return
    y = f(h) - s / 2
    if dash and h > 0.02: path(cv, [((rx or P(150, 330)) + 40, f(h)), (x - s * 0.30, f(h))], LINE, 0.8 * a, 1.0, 3, 0.1, dash=10)
    spr(cv, nm, x, y, s, a, glow=glow)
    if name: label(cv, name, x + side * (s * 0.5 + 20), y + 4, size or P(50, 48), col, a, 'sans_black', 'l' if side > 0 else 'r')


def formula(cv, t, a, k0=1.0, k1=1.0, k2=1.0, v1=1.0, v2=1.0, vr=1.0, y=None, c1=RED, c2=GOLD, hd='为了放心，愿意多付的钱', s1='买错了，摔得多重', s2='贵的和便宜的，差多少'):
    """愿意多付的钱 ＝ 摔得多重 × 差多少：三根液柱式的量条；v 为 0–1 的量，变成 0 时那一格变灰"""
    y = y or P(420, 240); W1 = P(870, 1300); x0 = CX - W1 / 2 + P(28, 0); h = P(120, 100); g = P(232, 178)
    for i, (s, k, v, c, op) in enumerate(((s1, k1, v1, c1, ''), (s2, k2, v2, c2, '×'), (hd, k0, vr, GRN, '＝'))):
        yy = y + i * g; label(cv, s, x0 - 14, yy, P(48, 46), mix(MUTE, WHITE, k), a * k, 'sans_black', 'l')
        if op: label(cv, op, x0 - P(60, 70), yy + 46 + h / 2, P(66, 72), WHITE, a * k, 'sans_black')
        if k > 0.003: card(cv, x0, yy + 46, x0 + W1, yy + 46 + h, (0.075, 0.085, 0.11), 0.95 * a * k, mix(LINE, c, min(1, v * 4)), r=h * 0.28, w=3, glow=0.2)
        if k > 0.5 and v > 0.012: L = layer(); rect(L, x0 + 9, yy + 55, x0 + 9 + (W1 - 18) * v, yy + 46 + h - 9, r=h * 0.20); fill(cv, L, c, a * (2 * k - 1))
        if v <= 0.012: label(cv, '0', x0 + 60, yy + 46 + h / 2, P(76, 70), MUTE, a * k, 'sans_black')


def bg18(cv, t, k=None, t0=0.0, gain=0.16):
    if k: bgshot(cv, t, k, t0, t0 + 30, gain)
    else: deep(cv, t)
