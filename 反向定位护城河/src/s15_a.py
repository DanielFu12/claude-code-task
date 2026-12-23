# 第 15 期分镜 · 通用件 + 引子 + 01（由 scenes15.py 载入）。P(竖, 横) 给出两种画幅的坐标。
CX = W / 2; AY = P(700, 480)
PAPER = (0.93, 0.935, 0.95); INKD = (0.13, 0.15, 0.19); GRN = (0.30, 0.78, 0.50); NFR = (0.90, 0.24, 0.22); BBB = (0.36, 0.58, 0.98)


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


# ── 三维积木塔：src3d/ 渲好的方形画面，边缘渐隐融进深蓝底 ──
R3 = os.path.join(WORK, 'r3'); TB = (0.055, 0.068, 0.098)
@functools.lru_cache(8)
def _tmask(s, fx, fy):
    u = np.arange(s, dtype=np.float32) / s; e = lambda f: _smooth(np.clip(u / f, 0, 1)) * _smooth(np.clip((1 - u) / f, 0, 1)); return (e(fy)[:, None] * e(fx)[None])[..., None]


@functools.lru_cache(4)
def _tframe(nm, i):
    d = os.path.join(R3, nm); pv = os.environ.get('R3P')      # R3P：低清预览帧目录（每 15 帧一张），正片没渲完时先看构图
    if pv and nm not in PVOK: d = os.path.join(pv, nm); i = i // 15 * 15
    im = cv2.imread(os.path.join(d, '%05d.jpg' % i))
    return None if im is None else im[..., ::-1].astype(np.float32) / 255


@functools.lru_cache(32)
def _tedge(nm):
    """镜头首帧左右两边的颜色（竖直方向抹匀）：用来把墙和桌面向画面外延伸，看不出方图的边"""
    f = _tframe(nm, 0); r = np.percentile(f, 12, axis=1)[:, None]; k = f.shape[1] / 864.0; out = []      # r：每一行墙 / 桌面的颜色（积木比它亮）
    for c in (f[:, int(4 * k):int(40 * k)], f[:, int(-40 * k):int(-4 * k)]):
        e = c.mean(1, keepdims=True); bad = (e.sum(2) > 1.7 * r.sum(2) + 0.02).astype(np.float32); bad = np.clip(cv2.dilate(bad, np.ones((int(41 * k) | 1, 1), np.uint8)), 0, 1)
        bad = cv2.GaussianBlur(bad, (0, 0), 1.0, sigmaY=max(1.0, 10 * k)).reshape(-1, 1, 1); e = e * (1 - bad) + r * bad; out.append(cv2.GaussianBlur(np.ascontiguousarray(e), (0, 0), 1.0, sigmaY=max(1.0, 5 * k)))
    return out


@functools.lru_cache(2)
def _tvig(k):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx / W - 0.5) / P(0.95, 0.72)) ** 2 + ((yy / H - P(0.44, 0.5)) / P(0.52, 0.80)) ** 2); return (1.0 - 0.62 * _smooth(np.clip((d - 0.35) / 0.75, 0, 1)))[..., None]


def _text(nm, y0, s1, xm, g):
    """延伸底：每一行用该行的墙 / 桌面颜色"""
    L, R = _tedge(nm); yy = np.clip((np.arange(H, dtype=np.float32) - y0) / s1 * L.shape[0], 0, L.shape[0] - 1); m = np.zeros_like(yy); c = [cv2.remap(e, m[:, None], yy[:, None], cv2.INTER_LINEAR).reshape(H, 1, 3) for e in (L, R)]; u = _smooth(np.clip((_gx - xm) / (s1 * 0.9) + 0.5, 0, 1))[None, :, None]
    return (c[0] * (1 - u) + c[1] * u) * g * _tvig(0)


_TN = {}; MISS = set(); PVOK = set(os.environ.get('R3OK', '').split())
def tower(cv, t, nm, base, a=1.0, x=None, y=None, s=None, dx=0.0, zoom=(1.0, 1.04), dur=None, gain=1.14, top=None):
    """把三维镜头 nm 贴进画面：base 是该镜头 t=0 对应的全片时刻；(x, y) 方图中心，s 边长"""
    if a <= 0.003: return
    a = min(1.0, a * 5)      # 接在实拍后面时直接切进来，不留一段空底
    if nm not in _TN: _TN[nm] = len(os.listdir(os.path.join(R3, nm))) if os.path.isdir(os.path.join(R3, nm)) else 0
    n = _TN[nm]
    if os.environ.get('R3P') and nm not in PVOK: n = 15 * len(os.listdir(os.path.join(os.environ['R3P'], nm)))
    if not n: MISS.add(nm); return
    i = int(clamp(round((t - base) * FPS), 0, n - 1)); f = _tframe(nm, i)
    if f is None: return
    u = lin(t, base, base + (dur or n / FPS)); z = zoom[0] + (zoom[1] - zoom[0]) * u; two = x is None; s = s or P(1080, 1060 if two else 1000); x = CX + dx if two else x; y = P(790, 640 if two else 604) if y is None else y
    s1 = int(s * z); x0, y0 = int(round(x - s1 / 2)), int(round(y - s1 * 0.56)); cv *= 1 - a; cv += _text(nm, y0, s1, x, gain) * a
    im = cv2.resize(f, (s1, s1), interpolation=cv2.INTER_CUBIC if s1 > f.shape[0] else cv2.INTER_AREA) * gain; m = _tmask(s1, P(0.03, 0.12), P(0.10, 0.03)) * a; ax, ay, bx, by = max(0, x0), max(0, y0), min(W, x0 + s1), min(H, y0 + s1)
    if bx <= ax or by <= ay: return
    if top is not None: m = m * np.clip((np.arange(s1, dtype=np.float32) + y0 - top) / 36, 0, 1).reshape((-1,) + (1,) * (m.ndim - 1))      # 标题下方的“幕线”：下落的积木从这里才淡入，不擦过文字
    sl = np.s_[ay - y0:by - y0, ax - x0:bx - x0]; reg = cv[ay:by, ax:bx]; reg *= 1 - m[sl]; reg += im[sl] * m[sl] * _tvig(0)[ay:by, ax:bx]


@functools.lru_cache(2)
def _tbg(k):
    """三维镜头四周的底色：取镜头四角的颜色铺满，接缝看不出来"""
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; g = np.exp(-((yy - 0.62) / 0.42) ** 2); return np.broadcast_to(np.asarray(TB, np.float32) * (0.72 + 0.42 * g), (H, W, 3)).copy()


def tbg(cv, t): cv[:] = _tbg(0)


# ── 常用小件 ──
def disc(cv, x, y, r, a=1.0, rot=0.0, col=(0.80, 0.83, 0.88)):
    """一张影碟"""
    if a <= 0.003: return
    L = layer(); circle(L, (x, y), r, fill=True); fill(cv, L, mix(col, INK, 0.18), a); L = layer()
    for d in (0, math.pi): arc(L, (x, y), r * 0.72, rot + d, rot + d + 0.9, r * 0.36)
    fill(cv, L, (0.95, 0.97, 1.0), 0.55 * a); L = layer(); circle(L, (x, y), r * 0.30, fill=True); fill(cv, L, mix(col, INK, 0.45), a); L = layer(); circle(L, (x, y), r * 0.12, fill=True); fill(cv, L, INK, a)


def bars(cv, items, x0, x1, yb, hmax, vmax, a, size=60, lsize=40, w=0.62, unit=''):
    """柱子：items=[(值, 数字文字, 名字, 颜色, 生长进度)]"""
    n = len(items); step = (x1 - x0) / n
    for i, (v, s, nm, c, k) in enumerate(items):
        if k <= 0.003: continue
        x = x0 + (i + .5) * step; h = max(6, hmax * v / vmax * k); L = layer(); rect(L, x - step * w / 2, yb - h, x + step * w / 2, yb, r=10); fill(cv, L, c, a); label(cv, nm, x, yb + lsize * 1.1, lsize, WHITE, a * min(1, k * 3), 'sans_black'); big(cv, s, x, yb - h - size * 0.72, size, a * min(1, k * 2), WHITE)
    L = layer(); line(L, (x0, yb), (x1, yb), 4); stroke_layer(cv, L, LINE, a)


def phone(cv, x, y, h, a, draw=None, col=(0.05, 0.055, 0.07)):
    """手机外框；返回屏幕区域"""
    w = h * 0.49; r = h * 0.055; card(cv, x - w / 2 - 12, y - h / 2 - 12, x + w / 2 + 12, y + h / 2 + 12, (0.02, 0.022, 0.028), a, (0.42, 0.45, 0.52), r=r + 10, glow=0.2, w=3); L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=r); fill(cv, L, col, a); return x - w / 2, y - h / 2, x + w / 2, y + h / 2


IGC = [(0.98, 0.62, 0.30), (0.93, 0.36, 0.45), (0.74, 0.34, 0.78), (0.40, 0.46, 0.95), (0.30, 0.74, 0.72)]
PICS = ('nyc', 'tr_hw', 'shibuya', 'cafe')
def feed(cv, t, x, y, h, a, kr, k24=0.0, picsoff=None):
    """自绘示意的照片应用首页：顶上一排小圆圈（kr 逐个亮起），下面是照片流"""
    x0, y0, x1, y1 = phone(cv, x, y, h, a, col=(0.965, 0.968, 0.975)); w = x1 - x0; rr = w * 0.098; yt = y0 + h * 0.055; g = _e.GMASK; _e.GMASK = None
    L = layer(); rect(L, x - w * 0.13, y0 + 12, x + w * 0.13, y0 + 26, r=7); fill(cv, L, (0.02, 0.022, 0.028), a); icon(cv, 'photo_camera', x0 + w * 0.09, yt + h * 0.012, w * 0.10, INKD, a); icon(cv, 'favorite', x1 - w * 0.09, yt + h * 0.012, w * 0.085, INKD, a)
    yr = yt + h * 0.095
    for i in range(4):
        k = clamp(kr * 4 - i) * a; cx = x0 + w * (0.145 + i * 0.237)
        if k <= 0.01: continue
        s_ = 0.7 + 0.3 * eback(min(1, k)); L = layer(); circle(L, (cx, yr), rr * s_, fill=True); fill(cv, L, IGC[i], k); L = layer(); circle(L, (cx, yr), rr * s_ * 0.86, fill=True); fill(cv, L, (0.97, 0.97, 0.98), k); L = layer(); circle(L, (cx, yr), rr * s_ * 0.76, fill=True); fill(cv, L, mix(IGC[i], WHITE, 0.45), k); icon(cv, 'person', cx, yr, rr * 1.0, WHITE, k)
    yp = yr + rr + h * 0.03; hp = (y1 - yp - h * 0.02) / 2
    for i in range(2):
        ya = yp + i * hp; f = frame_of(PICS[i], t, t - (t % 6), None, True); im = cover(f, int(w - 8), int(hp * 0.86), 1.05); a_ = a; xa, ya_ = int(x0 + 4), int(ya); m = a_; reg = cv[ya_:ya_ + im.shape[0], xa:xa + im.shape[1]]; reg *= 1 - m; reg += im * m
        for j, ic in enumerate(('favorite', 'chat')): icon(cv, ic, x0 + w * (0.08 + 0.11 * j), ya + hp * 0.93, w * 0.075, (0.90, 0.30, 0.34) if j == 0 else INKD, a)
    _e.GMASK = g; return x0, y0, x1, y1, yr, rr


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


def shops(cv, x0, y0, cols, rows, dx, dy, n, a, colf, s):
    """一片小店图标：colf(i) → (颜色, 不透明度)"""
    for i in range(n):
        r_, c = divmod(i, cols); q = colf(i)
        if q is None or q[1] <= 0.01: continue
        icon(cv, 'storefront', x0 + c * dx, y0 + r_ * dy, s, q[0], a * q[1])


def three(cv, t, a, ks, y0=None, title_=None, size=None, x0=None, x1=None, h=None, gap=None):
    """三个问题的卡片：ks[i] 点亮"""
    y0 = y0 or P(420, 250); h = h or P(150, 150); gap = gap or P(190, 186); x0 = x0 or P(80, 420); x1 = x1 or P(1000, 1500)
    if title_: title(cv, title_, a, GOLD)
    for i in range(3): qcard(cv, i, x0, y0 + i * gap, x1, y0 + i * gap + h, a, ks[i], size or P(58, 62))


# ───────────────── 引子 ─────────────────
def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('o1', w) - 0.1 for w in ('常常要', '去店里', '最大的', '到二零零四', '可它有', '就要交')]; m1 -= 0.8
    if t < m3: cut(cv, t, [(0, 'girls_tv', dict(off=2.0, z=(1.02, 1.12))), (m1, 'tr_hw', {}), (m2, 'rental_sc', dict(z=(1.03, 1.14)))], m3); low(cv, t, 0.6, '想看电影？去店里租', '二十多年前，美国', te=m3); return
    if t < m5:
        cut(cv, t, [(m3, 'blk_mn', dict(z=(1.02, 1.10))), (m4, 'blk_ext', dict(z=(1.04, 1.12)))], m5)
        if t < m4: low(cv, t, m3 + 0.2, '百视达', 'Blockbuster', te=m4)
        else:
            k = on(t, m4 + 0.1); n = 9094 * ease(lin(t, m4 + 0.2, WT('o1', '九千多') + 0.1)); y = P(1180, 720); _shade(cv, P(30, 60), y - 150, P(760, 980), y + 100, 0.5 * k); num(cv, P(56, 96), y, '{:,}'.format(int(n)), '家店', k, P(150, 170), anchor='l'); label(cv, '2004 年底，全球', P(56, 96) - 13, y - P(116, 128), P(38, 38), GOLD, k, 'sans_bold', 'l')
        return
    if t < m6: cut(cv, t, [(m5, 'blk_card', dict(z=(1.02, 1.1))), (WT('o1', '影碟归还') - 0.1, 'blk_disc', dict(z=(1.04, 1.14)))], m6); return
    bgshot(cv, t, 'blk_disc', m6, t1, 0.20); a = on(t, m6, 0.2); x, y = CX, P(720, 470); w, h = P(720, 760), P(760, 640); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, PAPER, a, None, r=10); yy = y - h / 2
    label(cv, '逾期归还通知', x, yy + 90, 56, INKD, a, 'sans_black', shadow=0); g = _e.GMASK; _e.GMASK = None; L = layer(); [line(L, (x - w / 2 + 50 + i * 26, yy + 150), (x - w / 2 + 64 + i * 26, yy + 150), 3) for i in range(int((w - 100) / 26))]; stroke_layer(cv, L, (0.6, 0.62, 0.66), a); _e.GMASK = g
    for i, (u, v) in enumerate((('影碟', '1 张'), ('归还', '晚了'))): label(cv, u, x - w / 2 + 60 - 14, yy + P(230, 215) + i * P(100, 84), 44, (0.42, 0.45, 0.50), a, 'sans_bold', 'l', shadow=0); label(cv, v, x + w / 2 - 60 + 14, yy + P(230, 215) + i * P(100, 84), 44, INKD, a, 'sans_black', 'r', shadow=0)
    s_, k = pop(t, m6 + 0.15); big(cv, '滞纳金', x, yy + P(520, 440), P(150, 140) * 1, k, (0.84, 0.16, 0.14), scale=s_, glow=0); label(cv, '自绘示意', x + w / 2 - 34, y + h / 2 - 40, 24, (0.5, 0.52, 0.56), a, 'sans_med', 'r', shadow=0)


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('o2', w) - 0.1 for w in ('影碟寄到', '每月交', '二零零零年', '据他们', '百视达没有买')]
    if t < m2: cut(cv, t, [(t0, 'nf_ad', dict(z=(1.02, 1.10))), (m1, 'mail_man', {})], m2); low(cv, t, t0 + 0.3, '网飞', 'Netflix', te=m1); low(cv, t, m1 + 0.1, '影碟寄到家', te=m2); return
    if t < m3:
        bgshot(cv, t, 'nf_ad', m2, m3, 0.26); a = on(t, m2, 0.25); IT = [('calendar_month', '每月一笔固定的钱', m2), ('movie', '想看多久看多久', WT('o2', '想看多久') - 0.1), ('block', '没有滞纳金', WT('o2', '没有滞纳') - 0.1)]; x0, x1 = P(80, 460), P(1000, 1460)
        for i, (ic, s, ts) in enumerate(IT): k = on(t, ts); y = P(470, 280) + i * P(230, 200); card(cv, x0, y - P(90, 78), x1, y + P(90, 78), (0.12, 0.05, 0.06), 0.95 * k, NFR, r=24, w=3, glow=0.4); icon(cv, ic, x0 + 100, y, 92, GOLD_HI, k); label(cv, s, x0 + 180, y, P(68, 72), WHITE, k, 'sans_black', 'l')
        return
    if t < m4:
        bgshot(cv, t, 'nf_env', m3, m4, 0.16); a = on(t, m3, 0.25); B = [(60, 300, 1020, 740), (60, 780, 1020, 1220)] if VERT else [(120, 150, 930, 800), (990, 150, 1800, 800)]
        for (k, nm), b, d in zip((('rh_05', '里德·哈斯廷斯'), ('mr_2', '马克·伦道夫')), B, (0, 0.18)): q = on(t, m3 + d); panel(cv, k, t, *b, q, m3, m4 + 1, LINE); _shade(cv, b[0] + 10, b[3] - 110, b[0] + 520, b[3] - 20, 0.55 * q); label(cv, nm, b[0] + 26, b[3] - 66, 52, WHITE, q, 'sans_black', 'l')
        label(cv, '网飞的两位创始人 · 2000 年去找百视达', CX, P(1284, 842), P(44, 40), GOLD, a, 'sans_black'); return
    if t < m5: shot(cv, t, 'nf_env', m4, m5, z=(1.05, 1.18), gain=0.5, cap=False); k = on(t, WT('o2', '五千万') - 0.2); y = P(700, 460); label(cv, '开价', CX, y - P(170, 180), P(60, 60), WHITE, on(t, m4 + 0.2), 'sans_black'); num(cv, CX, y, '5,000 万', '美元', k, P(190, 230), P(84, 96)); label(cv, '据两位创始人回忆', CX, y + P(160, 180), P(38, 38), MUTE, on(t, m4 + 0.2), 'sans_bold'); return
    shot(cv, t, 'blk_front', m5, t1, z=(1.02, 1.08)); low(cv, t, m5 + 0.05, '百视达：没有买', size=P(92, 110))


def s_o3(cv, t, t0, t1):
    m1 = WT('o3', '而网飞') - 0.1
    if t < m1: shot(cv, t, 'blk_wise', t0, m1, z=(1.02, 1.10)); low(cv, t, WT('o3', '百视达') - 0.1, '申请破产保护', '2010 年 9 月 · 百视达', col=(1.0, 0.72, 0.68)); return
    shot(cv, t, 'nf_stream', m1, t1, z=(1.02, 1.09)); k = on(t, WT('o3', '付费会员') - 0.1); u = ease(lin(t, WT('o3', '付费会员') - 0.1, WT('o3', '三亿') + 0.3)); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(900, 1080), y + 100, 0.55 * k); label(cv, '2025 年底 · 网飞付费会员', P(56, 96) - 13, y - P(120, 132), P(38, 40), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '%.2f' % (3.25 * u), '亿', k, P(180, 200), anchor='l', pre='超过')


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('o4', w) - 0.1 for w in ('可也有', '二零一六年', '它推出了', '发出去的', '这和规模', 'Instagram的创始人', '功劳')]
    if t < m2: cut(cv, t, [(t0, 'mt_sil', {}), (m1, 'ph_type', {})], m2); low(cv, t, WT('o4', '反应慢') - 0.15, '反应慢？', '大公司嘛', te=m1); low(cv, t, m1 + 0.1, '也有反应很快的', te=m2); return
    if t < m3: shot(cv, t, 'meta2', m2, m3, z=(1.25, 1.38)); k = on(t, WT('o4', '已经有') - 0.1); low(cv, t, m2 + 0.2, 'Instagram', '2016 年 8 月 · Facebook 旗下', te=WT('o4', '已经有') - 0.1); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(760, 900), y + 100, 0.5 * k); label(cv, 'Instagram 月活跃用户', P(56, 96) - 13, y - P(116, 128), P(38, 40), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '5', '亿', k, P(180, 200), anchor='l', pre='超过'); return
    if t < m5:
        deep(cv, t); a = on(t, m3, 0.25); h = P(960, 800); x, y = P(CX, 620), P(760, 475); kr = lin(t, WT('o4', '快拍') - 0.6, WT('o4', '快拍') + 0.4); q1, q2 = xfade(t, m4 + 0.1, 0.36); k = 0.0
        if q1 > 0.003: feed(cv, t, x, y, h, a * q1, kr)
        if q2 > 0.003:
            x0, y0, x1, y1 = phone(cv, x, y, h, a * q2); k = lin(t, WT('o4', '二十四小时') - 0.2, WT('o4', '自动消失') + 0.35); f = cover(frame_of('nyc', t, m4), int(x1 - x0) - 8, int(y1 - y0) - 8, 1.08); m = _rmask(int(x1 - x0) - 8, int(y1 - y0) - 8, int(h * 0.05))[..., None] * a * q2 * (1 - ease(lin(k, 0.72, 1.0))); xa, ya = int(x0) + 4, int(y0) + 4; reg = cv[ya:ya + f.shape[0], xa:xa + f.shape[1]]; reg *= 1 - m; reg += f * m; g = _e.GMASK; _e.GMASK = None
            L = layer(); rect(L, x0 + 26, y0 + 34, x1 - 26, y0 + 42, r=4); fill(cv, L, (0.5, 0.52, 0.56), 0.6 * a * q2); L = layer(); rect(L, x0 + 26, y0 + 34, x0 + 26 + (x1 - x0 - 52) * k, y0 + 42, r=4); fill(cv, L, WHITE, a * q2); _e.GMASK = g; kk = clamp((k - 0.72) / 0.28); label(cv, '已消失', x, y, 62, MUTE, a * q2 * ease(clamp(kk * 2 - 1)), 'sans_black')
        if VERT: label(cv, '新功能：快拍', CX, 216, 60, GOLD, 0, 'sans_black'); q = seq(t, [m4 + 0.1], 0.36); label(cv, '首页多了一排小圆圈：快拍', CX, 1306, 50, GOLD, a * q[0] * ease(lin(kr, 0.1, 0.5)), 'sans_black'); hr = 24 * lin(k, 0, 0.9) if q2 > 0.003 else 0; label(cv, '%d 小时后，自动消失' % max(1, round(hr)) if k > 0.05 else '发出去的照片', CX, 1306, 50, WHITE, a * q[1], 'sans_black')
        else:
            q = seq(t, [m4 + 0.1], 0.36); X = 1330; label(cv, 'Instagram · 快拍', X, 330, 46, GOLD, a, 'sans_black'); label(cv, '首页最上面', X, 440, 76, WHITE, a * q[0], 'sans_black'); label(cv, '多了一排小圆圈', X, 545, 76, WHITE, a * q[0], 'sans_black')
            if q[1] > 0.003: num(cv, X, 470, '%d' % round(24 * lin(k, 0, 0.9)), '小时', a * q[1], 190); label(cv, '后，照片自动消失', X, 630, 62, WHITE, a * q[1], 'sans_black')
            label(cv, '自绘示意', X, 800, 26, MUTE, a, 'sans_med')
        if VERT: label(cv, '自绘示意', 1040, 1370, 24, MUTE, a, 'sans_med', 'r')
        return
    if t < m6:
        if VERT: shot(cv, t, 'es_1', m5, m6, z=(1.02, 1.10))
        else: bgshot(cv, t, 'es_1', m5, m6, 0.30); panel(cv, 'es_1', t, 1130, 130, 1720, 850, 1.0, m5, m6, LINE, c=(0.5, 0.35)); caption(cv, 'es_1', 1.0)
        low(cv, t, m5 + 0.2, 'Snapchat：先做出来的', '创始人埃文·斯皮格尔', size=P(66, 84)); return
    if t < m7: shot(cv, t, 'ks_1', m6, m7, z=(1.02, 1.08)); low(cv, t, m6 + 0.15, '凯文·斯特罗姆', 'Instagram 创始人、时任 CEO'); return
    shot(cv, t, 'ks_1', m6, t1, z=(1.02, 1.08), gain=0.42, cap=False); quote(cv, P(70, 380), P(560, 300), P(1010, 1540), ['“功劳都该归他们。”'], ['“They deserve all the credit.”'], '凯文·斯特罗姆，2016 年 8 月接受 TechCrunch 采访', on(t, m7, 0.3), t, m7, size=P(84, 96), esize=P(52, 60), hl=(0,))


def s_o5(cv, t, t0, t1):
    m0 = WT('o5', '每天用') + 0.45
    if t < m0: shot(cv, t, 'ph_silh', t0, m0, z=(1.02, 1.08)); low(cv, t, t0 + 0.1, '八个月后', size=P(110, 130), grad=GOLDG, col=GOLD); return
    bgshot(cv, t, 'ph_silh', t0, t1, 0.30); a = on(t, m0, 0.2); k1 = ease(lin(t, m0, WT('o5', '两亿') + 0.25)); k2 = ease(lin(t, WT('o5', 'Snapchat') - 0.1, WT('o5', '全部日活') + 0.4)); title(cv, '每天有多少人在用？', a, WHITE); s = '日活跃用户，2017 年 4 月报道；Snapchat 为其当时最新公布的数字'
    bars(cv, [(2.0, '超过 2 亿', 'Instagram 快拍', (0.93, 0.44, 0.50), k1), (1.61, '1.61 亿', 'Snapchat 全部', (0.92, 0.78, 0.26), k2)], P(120, 480), P(960, 1440), P(1140, 780), P(620, 420), 2.0, a, P(76, 76), P(44, 46), 0.56); source(cv, s, a, P(1338, 896))


def s_o6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('o6', w) - 0.1 for w in ('一个八个月', '一个十年', '百视达难道', '它看见了', '只是没能', '巨头明明')]
    if t < m3:
        cv[:] = np.asarray(INK, np.float32); a = 1; B = [(0, 228, 1080, 800), (0, 812, 1080, 1384)] if VERT else [(0, 0, 954, 1080), (966, 0, 1920, 1080)]
        for i, (k, s1, s2, ts, c) in enumerate((('meta2', '8 个月', '追了上来', m1, GRN), ('blk_wise', '10 年', '走进破产法院', m2, RED))):
            x0, y0, x1, y1 = B[i]; q = on(t, ts); panel(cv, k, t, x0, y0, x1, y1, 1.0, t0, m3, None, c=(P(1.0, 0.825), P(0.72, 1.0)) if i == 0 else None, z=((P(1.9, 1.7), P(2.0, 1.8)) if i == 0 else (1.02, 1.10)), r=0); cv[y0:y1, x0:x1] *= 1 - 0.30 - 0.28 * q; xm = (x0 + x1) / 2; ym = P((y0 + y1) / 2 + 62, 640)
            label(cv, ('Instagram', '百视达')[i], xm, ym - P(160, 190), P(44, 48), WHITE, 1, 'sans_black'); num(cv, xm, ym - P(20, 20), *s1.split(' '), q, P(170, 200)); label(cv, s2, xm, ym + P(124, 150), P(62, 68), c, q, 'sans_black')
        return
    if t < m6: cut(cv, t, [(m3, 'blk_80', dict(z=(1.02, 1.10))), (m4, 'blk_int', dict(z=(1.03, 1.12))), (m5, 'blk_24', dict(z=(1.02, 1.08)))], m6); low(cv, t, m3 + 0.1, '难道没看见？', '百视达', te=m4); low(cv, t, WT('o6', '真的反击') - 0.1, '看见了，也反击过', te=m5); low(cv, t, m5 + 0.1, '没能坚持到底'); return
    deep(cv, t); a = on(t, m6, 0.25); y = P(620, 440); q = on(t, WT('o6', '这一期') - 0.1)
    if VERT: big(cv, '巨头明明看见了，', CX, 560, 116, a); big(cv, '为什么', CX, 730, 116, a * reveal(t, 'o6', '为什么'), GOLD, GOLDG); big(cv, '无法反击？', CX, 890, 150, a * reveal(t, 'o6', '无法反击'), GOLD, GOLDG)
    else: big(cv, '巨头明明看见了，', CX, 360, 128, a); big(cv, '为什么无法反击？', CX, 550, 150, a * reveal(t, 'o6', '为什么'), GOLD, GOLDG)


def s_title(cv, t, t0, t1):
    tbg(cv, t); tower(cv, t, 'title', t0, x=P(CX, 1285), y=P(1160, 580), s=P(920, 1020), zoom=(1.0, 1.08)); k = on(t, t0 + 0.02, 0.23)
    if VERT:
        label(cv, '企业的护城河 · 第 15 期', CX, 262, 40, GOLD_HI, k, 'sans_bold'); big(cv, '巨头明明看见了，', CX, 372, 104, k); big(cv, '为什么无法反击？', CX, 508, 112, k, GOLD, GOLDG); label(cv, '反向定位', CX, 632, 56, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black')
    else:
        label(cv, '企业的护城河 · 第 15 期', 110 - 14, 276, 42, GOLD_HI, k, 'sans_bold', 'l'); big(cv, '巨头明明看见了，', 110 - 36, 408, 104, k, anchor='l'); big(cv, '为什么无法反击？', 110 - 39, 556, 112, k, GOLD, GOLDG, 'l'); label(cv, '反向定位', 110 - 20, 700, 58, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black', 'l')


# ───────────────── 01 桌上的积木塔 ─────────────────
def s_p1(cv, t, t0, t1):
    m1, m2 = WT('p1', '大公司跟不跟') - 0.1, WT('p1', '很多人') - 0.1
    if t < m2: cut(cv, t, [(t0, 'mt_talk', {}), (m1, 'mt_big', {})], m2); low(cv, t, m1 + 0.1, '跟，还是不跟？', '小公司做出了新东西，大公司'); return
    deep(cv, t); a = on(t, m2, 0.25); twobox(cv, a, on(t, WT('p1', '它学不学') - 0.15), 0, '学得会吗？', '', op='＋')


def s_p2(cv, t, t0, t1):
    m1, m2, m3 = WT('p2', '二零零四年') - 0.1, WT('p2', '二零零五年') - 0.1, WT('p2', '网飞最出名') - 0.1
    if t < m3: cut(cv, t, [(t0, 'blk_23', dict(z=(1.02, 1.08))), (m1, 'laptop', {}), (m2, 'blk_74', dict(z=(1.02, 1.10)))], m3); low(cv, t, t0 + 0.4, '缺的，不是本事', '百视达', te=m1); low(cv, t, m1 + 0.1, '自己也开了网上租碟', '2004 年', te=m2, size=P(74, 90)); low(cv, t, m2 + 0.1, '直营店取消滞纳金', '2005 年 1 月 1 日 · 美国', size=P(76, 92)); return
    bgshot(cv, t, 'blk_int', m3, t1, 0.24); a = on(t, m3, 0.25); title(cv, '网飞最出名的两招', a, GOLD, P(420, 250), P(60, 62))
    for i, (s, ic) in enumerate((('网上租，寄到家', 'local_shipping'), ('没有滞纳金', 'block'))):
        y = P(620, 410) + i * P(220, 190); x0, x1 = P(80, 480), P(1000, 1440); card(cv, x0, y - 84, x1, y + 84, mix(BBB, INK, 0.84), 0.95 * a, BBB, r=22, w=3, glow=0.3); icon(cv, ic, x0 + 90, y, 84, WHITE, a); label(cv, s, x0 + 160, y, P(64, 66), WHITE, a, 'sans_black', 'l'); s_, k = pop(t, WT('p2', '它都学了') - 0.1 + 0.18 * i); L = layer(); circle(L, (x1 - 80, y), 44 * s_, fill=True); fill(cv, L, GRN, k); icon(cv, 'check', x1 - 80, y, 66, INK, k)


def s_p3(cv, t, t0, t1): deep(cv, t); a = on(t, t0, 0.3); twobox(cv, a, 1, on(t, WT('p3', '它自己') - 0.35), '学得会吗？', ('学了以后，', '自己会不会受伤？'), op='＋')


def s_p4(cv, t, t0, t1):
    m = WT('p4', '新公司的桌子') - 0.1
    if t < m: shot(cv, t, 'jenga', t0, m, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '打个比方：积木塔'); return
    tbg(cv, t); tower(cv, t, 'p4', t0, 1.0, top=P(338, 195)); a = on(t, m, 0.3); k = reveal(t, 'p4', '大公司的'); xl, xr = P((250, 800), (640, 1250)); y = P(286, 150); label(cv, '新公司', xl, y, P(62, 60), SKY, a, 'sans_black'); label(cv, '大公司', xr, y, P(62, 60), GOLD, k, 'sans_black'); q = seq(t, [WT('p4', '大公司的') - 0.05, WT('p4', '它想学') - 0.05, WT('p4', '新塔还没') - 0.05], 0.3); yb = P(1270, 0)
    if VERT:
        for s, u in zip(('放一块，就多一块', '已经有一座高塔', '想学，先从自己的塔里抽', '新塔没起来，老塔先晃了'), q): label(cv, s, CX, yb, 56, WHITE, u * a, 'sans_black')
    else:
        label(cv, '放一块，多一块', 250, 520, 46, WHITE, a * q[0], 'sans_black'); k1, k2 = reveal(t, 'p4', '少收一笔'), reveal(t, 'p4', '少来一批'); label(cv, '少收一笔老钱', 1660, 660, 44, GOLD_HI, k1, 'sans_black'); label(cv, '少来一批老客人', 1660, 560, 44, GOLD_HI, k2, 'sans_black')


def s_p5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p5', w) - 0.1 for w in ('叫反向定位', '意思是', '对新公司来说', '在他的书')]
    if t < m1:
        bgshot(cv, t, 'st_book', t0, m1, 0.30); a = on(t, t0 + 0.1); k = on(t, t0 + 0.25); x, y = P(CX, 640), P(640, 450); w, h = P(460, 400), P(640, 560); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.09, 0.16, 0.30), k, (0.55, 0.64, 0.82), r=8, w=3, glow=0.2); big(cv, '7', x, y - P(130, 110), P(210, 190), k, GOLD, GOLDG); label(cv, 'POWERS', x, y + P(30, 24), P(72, 64), WHITE, k, 'sans_black'); label(cv, 'Hamilton Helmer', x, y + P(230, 200), P(40, 36), (0.80, 0.85, 0.95), k, 'sans_bold'); label(cv, '封面为自绘示意', x, y + h / 2 - 24, 24, (0.6, 0.66, 0.78), k, 'sans_med')
        if VERT: label(cv, '汉密尔顿·赫尔默', CX, 1070, 64, WHITE, a, 'sans_black'); label(cv, '商业战略专家', CX, 1150, 42, GOLD, a, 'sans_bold')
        else: label(cv, '汉密尔顿·赫尔默', 1290, 400, 76, WHITE, a, 'sans_black'); label(cv, '商业战略专家', 1290, 500, 46, GOLD, a, 'sans_bold')
        return
    deep(cv, t); a = on(t, m1, 0.25); q = seq(t, [m2 + 0.1, m3 + 0.1], 0.36); y = P(680, 440); e_ = P(56, 60)
    if q[0] > 0: big(cv, '反向定位', CX, y, P(210, 250), a * q[0], GOLD, GOLDG); label(cv, 'Counter-Positioning', CX, y + P(180, 200), e_, WHITE, a * q[0], 'corm_med')
    if q[1] > 0:
        IT = [('新公司', '用了更好的做法', SKY, '新来的'), ('老公司', '看得见，却不跟', WHITE, '老公司却'), ('因为', '跟了，会伤到自己', RED, '因为跟')]
        for i, (u, s, c, w_) in enumerate(IT): k = q[1] * reveal(t, 'p5', w_); yy = P(460 + i * 250, 270 + i * 190); x0, x1 = P(80, 400), P(1000, 1520); card(cv, x0, yy - P(96, 78), x1, yy + P(96, 78), mix(c, INK, 0.87), 0.95 * k, mix(c, INK, 0.25), r=22, w=3, glow=0.3); label(cv, u, x0 + P(120, 130), yy, P(50, 52), c, k, 'sans_black'); label(cv, s, x0 + P(236, 260), yy, P(66, 70), WHITE, k, 'sans_black', 'l')
        for i in range(2): k = q[1] * reveal(t, 'p5', IT[i + 1][3]); garrow(cv, (CX, P(566 + i * 250, 354 + i * 190)), (CX, P(604 + i * 250, 378 + i * 190)), k, k, LINE, 5, 14)
    if q[2] > 0: y = P(600, 400); label(cv, '对新公司来说，', CX, y - P(120, 120), P(58, 60), WHITE, q[2], 'sans_black'); big(cv, '专门挡住老巨头', CX, y + 20, P(124, 150), q[2], GOLD, GOLDG); big(cv, '的护城河', CX, y + P(180, 200), P(124, 150), q[2] * reveal(t, 'p5', '挡住老巨头'), GOLD, GOLDG)


def s_p6(cv, t, t0, t1):
    m0, m1, m2, m3, m4 = [WT('p6', w) - 0.1 for w in ('第二期', '不靠代理人', '那靠代理人', '巴菲特在', '这种卖法')]
    if t < m4:
        cut(cv, t, [(t0, 'buffett_2015', dict(z=(1.02, 1.10))), (m0, 'geico_hq', dict(z=(1.02, 1.10))), (m2, 'counter_w', {}), (m3, 'buffett_2015', dict(z=(1.08, 1.16)))], m4); low(cv, t, t0 + 0.3, '巴菲特早就见过', te=m0); low(cv, t, m0 + 0.3, 'GEICO', '车险公司 · 第 02 期讲过', te=m1); low(cv, t, m1 + 0.1, '直接卖，成本低一大截', '不靠代理人', te=m2, size=P(74, 88)); low(cv, t, m2 + 0.2, '同行为什么不学？', '靠代理人的保险公司', te=m3); low(cv, t, m3 + 0.1, '1995 年致股东信', '巴菲特'); return
    shot(cv, t, 'buffett_2015', m3, t1, z=(1.08, 1.16), gain=0.36, cap=False); a = on(t, m4, 0.3)
    quote(cv, P(60, 330), P(470, 200), P(1020, 1590), ['“这种卖法，在它们的生意里', '扎得太深，根本不可能放弃。”'], ['“…a form of distribution so ingrained in', 'the business of these insurers that it was', 'impossible for them to give it up”'], '巴菲特，1995 年致股东信（意译）', a, t, m4, size=P(66, 78), esize=P(42, 50), hl=(1,))


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p7', w) - 0.1 for w in ('第一，', '要是不好', '第二，', '要是不疼')]; deep(cv, t); a = on(t, t0, 0.3); k1, k2 = on(t, WT('p7', '它对客户') - 0.2), on(t, WT('p7', '会伤到自己') - 0.35); x1 = fade(t, m2 + 0.1, m3 - 0.1, 0.3, 0.3); x2 = on(t, m4 + 0.1)
    title(cv, '反向定位 ＝ 两样都有', a, GOLD, P(258, 172), P(60, 60)); B = twobox(cv, a, k1, k2, ('对客户', '真的更好'), ('大公司学了，', '会伤到自己'), op='＋', size=P(76, 82), hh=P(330, 400)); yb = P(1240, 756)
    label(cv, '不更好 → 别人不学，只是不值得学', CX, yb, P(52, 56), WHITE, x1, 'sans_black'); label(cv, '不疼 → 多半很快就跟上来', CX, yb, P(56, 56), WHITE, x2, 'sans_black')


def s_p8(cv, t, t0, t1):
    m0 = WT('p8', '难看清') - 0.1
    if t < m0: shot(cv, t, 'phone_boy', t0, m0); low(cv, t, t0 + 0.15, '去问客户，就知道', '第一样：对客户真的更好'); return
    tbg(cv, t); a = on(t, m0, 0.25); tower(cv, t, 'p8', t0, 1.0, x=P(CX, 1440)); ks = [reveal(t, 'p8', w) for w in ('会碰到', '丢不丢', '谁会站')]
    if VERT:
        label(cv, '三个问题，看它疼不疼', CX, 262, 56, WHITE, a, 'sans_black')
        for i in range(3): L_ = ks[i]; q = 1.0 if i == 2 else 1 - on(t, WT('p8', ('丢不丢', '谁会站')[i]) - 0.42, 0.2); qcard(cv, i, 90, 1180, 990, 1320, a * L_ * q, 1.0, 58)
    else: title(cv, '三个问题，看它疼不疼', a, WHITE, 190, 56, 590); three(cv, t, a, ks, 280, None, 58, 110, 1000, 150, 186)
