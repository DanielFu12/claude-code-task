# 母题“合奏”：微缩乐团静帧（src3d/orch3d.py → work/orch/）+ 人与人之间的光波（由 scenes16.py exec 载入）。
# 光波 = 大家听着彼此：合得上，几排光波同起同落、连成一片金色；合不上，每一段各抖各的、发灰、断开。
ORC = os.path.join(WORK, 'orch'); _o = P('v', 'h')
SEAT = json.load(open(os.path.join(ORC, 'seats_%s.json' % _o)))
_ROW = {}
for _s in SEAT['seats']: _ROW.setdefault(_s['row'], []).append(_s)
OCY = P(830, 420)      # 乐团中心（推镜头以它为中心）


@functools.lru_cache(10)
def _plate(st):
    im = cv2.imread(os.path.join(ORC, '%s_%s.jpg' % (st, _o))); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) if im.shape[1] != W else im
    f = im[..., ::-1].astype(np.float32) / 255; yy = np.arange(H, dtype=np.float32)[:, None, None]      # 前景地板往下压暗，字幕更清楚
    if not VERT: xx = np.abs(np.arange(W, dtype=np.float32) - W / 2)[None, :, None]; f = f * (1 - 0.85 * _smooth(np.clip((xx - 780) / 180, 0, 1)))
    return f * (1 - 0.72 * _smooth(np.clip((yy - P(1120, 760)) / P(420, 260), 0, 1)))


class Orc:
    """一帧乐团：z 推近倍数，dy 整体上移"""
    def __init__(s, z=1.0, dx=0.0, dy=0.0, cx=None, cy=None, raw=False):
        if not VERT and not raw: z, dy = z * 0.90, dy + 58      # 横版整体缩一点、往下放，最外圈的光波不碰章节条和角标
        s.z, s.dx, s.dy, s.cx, s.cy = z, dx, dy, CX if cx is None else cx, OCY if cy is None else cy
    def p(s, x, y): return (s.cx + (x - s.cx) * s.z + s.dx, s.cy + (y - s.cy) * s.z + s.dy)
    def draw(s, cv, st, a=1.0, gain=1.0):
        """st：状态名，或 [(状态, 权重)…]（同机位的两张静帧之间换人）"""
        f = _plate(st) if isinstance(st, str) else sum(_plate(k) * w for k, w in st if w > 0.002)
        M_ = np.float32([[s.z, 0, s.cx * (1 - s.z) + s.dx], [0, s.z, s.cy * (1 - s.z) + s.dy]]); im = cv2.warpAffine(f, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if a >= 0.999: cv[:] = im * gain
        else: cv *= 1 - a; cv += im * gain * a


_pr = np.random.default_rng(3); _PH = {(j, i): (_pr.uniform(0, 6.28), _pr.uniform(0.65, 1.5), _pr.uniform(0, 6.28)) for j in range(4) for i in range(20)}
def waves(cv, t, o, a=1.0, sync=1.0, amp=1.0, alive=None, col=GOLD, rows=(0, 1, 2, 3), slip=None, glow=1.0, w=4.0, k0=1.0, bead=True, blur=9):
    """sync 1 = 同起同落、连成一片；0 = 各抖各的。alive(row,i)→0..1 该座位的光；slip=((row,i),k) 这一处慢了、断开，k=1 旁边补上；k0：从左到右生长"""
    if a <= 0.003: return
    g0_ = _e.GMASK; _e.GMASK = None; sc = 2; L = np.zeros((H // sc, W // sc), np.float32); LG = np.zeros_like(L); B = np.zeros_like(L)
    for j in rows:
        R_ = _ROW[j]; n = len(R_); xs = np.array([s['x'] for s in R_]); ys = np.array([s['y'] for s in R_]); ds = np.array([s['d'] for s in R_]); unit = np.median(np.hypot(np.diff(xs), np.diff(ys))); A_ = unit * 0.30 * amp * o.z
        N_ = (n - 1) * 14 + 1; u = np.linspace(0, n - 1, N_); X = np.interp(u, np.arange(n), xs); Y = np.interp(u, np.arange(n), ys) - unit * 0.62
        # 平滑折线
        kf = np.hanning(15); kf /= kf.sum(); X = np.convolve(np.pad(X, 7, 'edge'), kf, 'valid'); Y = np.convolve(np.pad(Y, 7, 'edge'), kf, 'valid')
        q = u / (n - 1); same = np.sin(2 * math.pi * (q * 2.5 - t * 0.62) + j * 0.35) * (0.75 + 0.25 * math.sin(t * 1.24))
        i0 = np.clip(u.astype(int), 0, n - 2); fr = _smooth(u - i0); own = np.zeros(N_)
        for d, wt_ in ((0, 1 - fr), (1, fr)):
            ph = np.array([_PH[(j, int(i) + d)] for i in range(n - 1)]); own += wt_ * np.sin(2 * math.pi * t * 0.9 * ph[i0, 1] + ph[i0, 0] + u * 2.2) * (0.6 + 0.6 * np.abs(np.sin(ph[i0, 2] + t * 1.1)))
        dy = same * sync + own * (1 - sync) * 1.25; al = np.ones(N_)
        if alive is not None: v = np.array([alive(j, i) for i in range(n)]); al *= np.interp(u, np.arange(n), v)
        if sync < 0.98: al *= 1 - (1 - sync) * np.clip(0.55 + 0.75 * np.sin(u * 3.1 + ph[i0, 0] + t * 1.7), 0, 1)
        if slip and slip[0][0] == j: d_ = np.abs(u - slip[0][1]); hole = np.exp(-(d_ / 0.75) ** 2) * (1 - slip[1]); al *= 1 - hole; dy = dy + np.exp(-((d_ - 1.5) / 0.8) ** 2) * slip[2]
        al *= np.clip((k0 * 1.15 - q) / 0.12, 0, 1); px, py = o.p(X, Y - A_ * dy); pts = np.stack([px, py], 1) / sc; dw = ds.min() / ds.mean()
        for i in range(N_ - 1):
            v = float(min(al[i], al[i + 1]))
            if v > 0.02: cv2.line(L, (int(pts[i, 0] * 16), int(pts[i, 1] * 16)), (int(pts[i + 1, 0] * 16), int(pts[i + 1, 1] * 16)), v, max(1, int(round(w / sc * o.z))), cv2.LINE_AA, 4)
        if bead:      # 每个人头顶一颗光点
            for i in range(n):
                v = al[min(N_ - 1, i * 14)]
                if v > 0.03: cv2.circle(B, (int(pts[i * 14, 0] * 16), int(pts[i * 14, 1] * 16)), int(max(2.0, 5.2 * o.z / sc) * 16), float(v), -1, cv2.LINE_AA, 4)
    M_ = np.maximum(L, B); G1 = cv2.GaussianBlur(M_, (0, 0), blur / sc); G2 = cv2.GaussianBlur(cv2.resize(M_, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 5); up = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    c = np.asarray(mix((0.62, 0.68, 0.78), col, min(1, sync * 1.1)), np.float32); core = np.asarray(mix(c, WHITE, 0.45), np.float32)
    cv += up(np.minimum(1, M_))[..., None] * core * a * 0.95 + (up(G1) * 1.5 + up(G2) * 1.7)[..., None] * c * a * glow
    _e.GMASK = g0_


def orch(cv, t, t0, t1, st='full', z=(1.0, 1.06), a=1.0, gain=1.0, dy=0.0, dx=0.0, **kw):
    """乐团 + 光波，一步到位；返回机位"""
    u = lin(t, t0, t1); o = Orc(z[0] + (z[1] - z[0]) * _smooth(u) if False else z[0] + (z[1] - z[0]) * u, dx, dy); o.draw(cv, st, 1.0, gain); waves(cv, t, o, a, **kw); return o


def mote(cv, x, y, r, a=1.0, col=GOLD, core=1.0):
    """一个光点（一个人）"""
    if a <= 0.003: return
    q = int(r * 5); g = _glow(q); x0, y0 = int(x) - q, int(y) - q; ax, ay, bx, by = max(0, x0), max(0, y0), min(W, x0 + 2 * q + 1), min(H, y0 + 2 * q + 1)
    if bx > ax and by > ay: s_ = g[ay - y0:by - y0, ax - x0:bx - x0, None]; cv[ay:by, ax:bx] += s_ * np.asarray(col, np.float32) * 0.75 * a + np.clip(s_ * 6 - 4.6, 0, 1) * np.asarray(mix(col, WHITE, 0.6), np.float32) * a * core


def band(cv, t, x0, x1, y, amp, a, sync=1.0, n=3, col=GOLD, w=4, k=1.0, freq=2.0, seed=0, hole=None):
    """一道横着的光波（不带乐团时用）：n 条线；hole=(位置0..1, 宽度0..1, 深度0..1) 断开处"""
    if a <= 0.003 or k <= 0: return
    g0_ = _e.GMASK; _e.GMASK = None; N_ = 220; q = np.linspace(0, 1, N_); L = np.zeros((H, W), np.float32) if False else layer(); r_ = np.random.default_rng(seed + 5)
    env = np.sin(np.pi * np.clip(q * 1.02, 0, 1)) ** 0.5
    for j in range(n):
        f, p0, f2, p2 = r_.uniform(0.7, 1.9), r_.uniform(0, 6.28), r_.uniform(2.2, 4.6), r_.uniform(0, 6.28); same = np.sin(2 * math.pi * (q * freq - t * 0.55)); own = 0.7 * np.sin(2 * math.pi * (q * freq * f - t * 0.6 * f) + p0) + 0.5 * np.sin(2 * math.pi * (q * freq * f2 + t * 0.5) + p2)
        yy = y + (same * sync + own * (1 - sync)) * amp * env * (1 - 0.13 * j * sync) + (j - (n - 1) / 2) * amp * 0.10 * sync; al = np.clip((k * 1.08 - q) / 0.05, 0, 1) * (1 - 0.18 * j)
        if hole: al = al * (1 - hole[2] * np.clip(1.4 - np.abs(q - hole[0]) / hole[1], 0, 1))
        if sync < 0.9: al = al * (1 - (1 - sync) * np.clip(np.sin(q * 23 * f + p0 + t), 0, 1) * 0.8)
        for i in range(N_ - 1):
            if al[i] > 0.02: line(L, (x0 + (x1 - x0) * q[i], yy[i]), (x0 + (x1 - x0) * q[i + 1], yy[i + 1]), w, v=float(al[i]))
    stroke_layer(cv, L, mix((0.55, 0.62, 0.74), col, sync), a, glow=1.1); _e.GMASK = g0_


# ── 三维镜头：流水线与绳子（src3d/line3d.py，竖横各渲一套，满幅） ──
R3 = os.path.join(WORK, 'r3'); R3P = os.path.join(WORK, 'r3p'); MISS = set()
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
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype(np.float32) / 255; b = cv2.GaussianBlur(im, (0, 0), 1.6); return np.clip(im + (im - b) * 0.55, 0, 1.2)


def line3(cv, t, nm, z=(1.0, 1.0), gain=1.12, at=None, base=None):
    """满幅三维镜头；at：固定取哪一秒（定格）"""
    k = '%s_%s' % (nm, _o); f_ = _r3info(k)
    if not f_: MISS.add(k); return
    b = f_['base'] if base is None else base; i = int(clamp(round(((t - b) if at is None else at) * FPS), 0, f_['n'] - 1)); f = _r3frame(k, i)
    if f is None: return
    u = clamp((t - b) / max(1, f_['n'] / FPS)); zz = z[0] + (z[1] - z[0]) * u; yy = np.arange(H, dtype=np.float32)[:, None, None]
    if zz > 1.001: f = cv2.warpAffine(f, np.float32([[zz, 0, CX * (1 - zz)], [0, zz, H * 0.45 * (1 - zz)]]), (W, H), flags=cv2.INTER_LINEAR)
    cv[:] = f * gain * (1 - 0.55 * _smooth(np.clip((yy - P(1180, 800)) / P(300, 200), 0, 1)))


def sound(cv, t, x, y, t0, a=1.0, n=3, r=150, col=GOLD):
    """声音的圈：一圈圈往外"""
    if t < t0: return
    g0_ = _e.GMASK; _e.GMASK = None; L = layer()
    for i in range(n):
        u = ((t - t0) * 0.9 + i / n) % 1.0
        if (t - t0) * 0.9 + i / n >= 1 or i == 0: circle(L, (x, y), 24 + r * u, 4, v=(1 - u) ** 1.5)
    stroke_layer(cv, L, col, a, glow=0.8); _e.GMASK = g0_
