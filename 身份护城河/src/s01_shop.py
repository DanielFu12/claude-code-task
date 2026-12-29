# 老陈水果店：自绘店面、礼盒、标签（局部坐标：x −700…700，y 0 店顶 … 700 地面）
_SS = 2; _SX, _SY = 720, 840
class _Cv:
    def __init__(s): s.im = np.zeros((_SY * _SS, 2 * _SX * _SS, 3), np.uint8); s.m = np.zeros((_SY * _SS, 2 * _SX * _SS), np.uint8)
    def _p(s, pts): return np.int32([[(x + _SX) * _SS * 16, y * _SS * 16] for x, y in pts])
    def poly(s, pts, c): q = s._p(pts); c = [int(255 * clamp(v)) for v in c]; cv2.fillPoly(s.im, [q], c, cv2.LINE_AA, 4); cv2.fillPoly(s.m, [q], 255, cv2.LINE_AA, 4)
    def rect(s, x0, y0, x1, y1, c, r=0):
        if r <= 0: return s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2); s.poly([(cx + r * math.cos(math.radians(g)), cy + r * math.sin(math.radians(g))) for cx, cy, g0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)) for g in range(g0, g0 + 91, 15)], c)
    def circ(s, x, y, r, c): s.poly([(x + r * math.cos(k * math.pi / 16), y + r * math.sin(k * math.pi / 16)) for k in range(32)], c)
    def line(s, p, q, w, c): a = math.atan2(q[1] - p[1], q[0] - p[0]); dx, dy = -math.sin(a) * w / 2, math.cos(a) * w / 2; s.poly([(p[0] + dx, p[1] + dy), (q[0] + dx, q[1] + dy), (q[0] - dx, q[1] - dy), (p[0] - dx, p[1] - dy)], c); s.circ(*p, w / 2, c); s.circ(*q, w / 2, c)
OR1, OR2, APL, GRP, BAN = (0.96, 0.55, 0.14), (0.99, 0.70, 0.30), (0.80, 0.16, 0.14), (0.42, 0.24, 0.52), (0.95, 0.80, 0.28)
def _fruit(k, x, y, r, c): k.circ(x, y, r, tuple(v * .82 for v in c)); k.circ(x - r * .08, y - r * .08, r * .88, c); k.circ(x - r * .34, y - r * .36, r * .22, tuple(min(1, v * .5 + .5) for v in c))
def _crate(k, x, y, w, n, c, r=17):
    """一筐水果：y 是筐口"""
    for row in range(3):
        m = n - row
        for j in range(m): _fruit(k, x + (j - (m - 1) / 2) * r * 1.86, y - 2 - row * r * 1.45, r, c)
    k.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 7, y + 60), (x - w / 2 + 7, y + 60)], (0.60, 0.42, 0.25)); [k.rect(x - w / 2 + 5, y + q, x + w / 2 - 5, y + q + 4, (0.44, 0.29, 0.16)) for q in (18, 38)]
def _gift(k, x, y, w, h):
    """小礼盒：红盒、开窗、提手"""
    k.line((x - w * .16, y - h), (x - w * .10, y - h * 1.18), 5, (0.86, 0.70, 0.36)); k.line((x + w * .16, y - h), (x + w * .10, y - h * 1.18), 5, (0.86, 0.70, 0.36)); k.line((x - w * .10, y - h * 1.18), (x + w * .10, y - h * 1.18), 5, (0.86, 0.70, 0.36)); k.rect(x - w / 2, y - h, x + w / 2, y, (0.74, 0.14, 0.12), 5); k.rect(x - w * .38, y - h * .84, x + w * .38, y - h * .34, (0.98, 0.90, 0.74), 4)
    for j in range(3): _fruit(k, x + (j - 1) * w * .235, y - h * .56, w * .115, OR1)
    k.rect(x - w / 2, y - h * .24, x + w / 2, y - h * .14, (0.90, 0.72, 0.36))
@functools.lru_cache(2)
def _fbg(n=1):
    k = _Cv(); k.rect(-500, 0, 500, 700, (0.20, 0.17, 0.17), 10)
    for i in range(40): k.rect(-470, 160 + i * 12.3, 470, 160 + (i + 1) * 12.3 + .5, tuple(np.array((0.98, 0.85, 0.60)) * (1 - .012 * i)))
    for x in (-310, 0, 310): k.rect(x - 60, 172, x + 60, 182, (1.0, 0.97, 0.86), 4)
    for y in (330, 452):                                   # 后墙货架：礼盒
        k.rect(-440, y, 440, y + 10, (0.46, 0.32, 0.20)); [_gift(k, -384 + 110 * j, y, 82, 74) for j in range(8) if not 2 < j < 5]
    k.rect(-470, 640, 470, 654, (0.36, 0.28, 0.22)); k.rect(-540, 654, 540, 704, (0.30, 0.31, 0.35), 6); k.rect(-700, 700, 700, 706, (0.36, 0.40, 0.48))
    for j in range(20): k.poly([(-500 + 50 * j, 146), (-450 + 50 * j, 146), (-456 + 51 * j, 196), (-508 + 51 * j, 196)], (0.93, 0.90, 0.82) if j % 2 else (0.20, 0.50, 0.32)); k.circ(-482 + 51 * j, 196, 25.5, (0.93, 0.90, 0.82) if j % 2 else (0.20, 0.50, 0.32))      # 遮阳棚
    k.rect(-486, 10, 486, 146, (0.86, 0.66, 0.36), 10); k.rect(-479, 17, 479, 139, (0.12, 0.36, 0.24), 8); return k.im, k.m
COATS = [(0.24, 0.40, 0.62), (0.72, 0.36, 0.28), (0.36, 0.52, 0.44), (0.66, 0.54, 0.30), (0.46, 0.36, 0.58), (0.30, 0.52, 0.60), (0.62, 0.62, 0.66), (0.58, 0.30, 0.40)]
def _man(k, x, y, c, ph=0.0, carry='', dr=1, walk=1.0, s=1.0):
    """一个人；carry：g 礼盒 / o 一袋橙子"""
    c = COATS[c % len(COATS)] if isinstance(c, int) else c; b = abs(math.sin(ph)) * 5 * walk; Y = y - b; sw = math.sin(ph) * 34 * walk * s
    for q, cc in ((sw, (0.17, 0.19, 0.25)), (-sw, (0.22, 0.24, 0.31))): k.line((x, Y - 128 * s), (x + q, y - 8 * s), 26 * s, cc); k.rect(x + q - 15 * s + 5 * dr, y - 14 * s, x + q + 19 * s + 5 * dr, y, (0.12, 0.12, 0.15), 6 * s)
    k.rect(x - 41 * s, Y - 268 * s, x + 41 * s, Y - 112 * s, c, 30 * s); k.rect(x - 11 * s, Y - 284 * s, x + 11 * s, Y - 258 * s, (0.90, 0.72, 0.58)); k.circ(x, Y - 306 * s, 32 * s, (0.92, 0.75, 0.61)); k.poly([(x + 34 * s * math.cos(math.radians(g)), Y - 308 * s + 34 * s * math.sin(math.radians(g))) for g in (range(360, 179, -15) if dr < 0 else range(180, 361, 15))] + [(x + 31 * dr * s, Y - 319 * s), (x - 8 * dr * s, Y - 316 * s), (x - 18 * dr * s, Y - 292 * s), (x - 33 * dr * s, Y - 292 * s)], (0.16, 0.13, 0.13)); k.circ(x + 14 * dr * s, Y - 303 * s, 3.4 * s, (0.16, 0.13, 0.13))
    hx, hy = x + 40 * dr * s, Y - 160 * s
    if 'g' in carry: _gift(k, hx + 4 * dr, Y - 62 * s, 96 * s, 84 * s)
    if 'o' in carry: k.poly([(hx - 30 * s, hy + 24 * s), (hx + 30 * s, hy + 24 * s), (hx + 26 * s, hy + 94 * s), (hx - 26 * s, hy + 94 * s)], (0.92, 0.93, 0.95)); [_fruit(k, hx + dx * s, hy + dy * s, 13 * s, OR1) for dx, dy in ((-12, 76), (13, 78), (0, 56))]; k.line((hx - 16 * s, hy + 24 * s), (hx, hy), 4 * s, (0.92, 0.93, 0.95)); k.line((hx + 16 * s, hy + 24 * s), (hx, hy), 4 * s, (0.92, 0.93, 0.95))
    k.line((x + 6 * dr * s, Y - 242 * s), (hx, hy), 21 * s, tuple(v * .84 for v in c)); k.circ(hx, hy, 11 * s, (0.92, 0.75, 0.61))
SHX, SHY, SHS = P((540, 470, 1.0), (960, 200, 0.90))
def shop(cv, t, a=1.0, men=(), sign='老陈水果', boss=1):
    if a <= .003: return
    im, m = _fbg(); k = _Cv(); k.im[:] = im; k.m[:] = m
    if boss: _man(k, 0, 646, (0.20, 0.44, 0.34), 0, '', 1, 0, .92); k.rect(-24, 470, 24, 560, (0.93, 0.92, 0.86), 6)
    for j, (c, x) in enumerate(((OR1, -372), (APL, -232), (BAN, 232), (OR1, 372))): _crate(k, x, 588, 128, 6, c)
    for j, (c, x) in enumerate(((GRP, -372), (OR2, -232), (APL, 232), (GRP, 372))): _crate(k, x, 648 - 6, 134, 6, c) if False else None
    k.rect(-440, 646, -164, 660, (0.40, 0.28, 0.18), 3); k.rect(164, 646, 440, 660, (0.40, 0.28, 0.18), 3); k.rect(-104, 548, 104, 654, (0.50, 0.33, 0.20), 6); k.rect(-114, 536, 114, 554, (0.64, 0.45, 0.28), 5); _gift(k, -52, 537, 70, 58); _fruit(k, 40, 524, 13, OR1); _fruit(k, 66, 524, 13, OR1); _fruit(k, 53, 502, 13, OR1)
    for q in men: _man(k, q[0], 742 + (q[7] if len(q) > 7 else 0), q[1], q[2], q[3], q[4], q[5], q[6] if len(q) > 6 else .98)
    s = SHS; w, h = int(2 * _SX * s), int(_SY * s); I = cv2.resize(k.im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; A = cv2.resize(k.m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * a
    if not VERT: A = A * np.clip((_SX - np.abs(np.arange(w) / s - _SX)) / 120, 0, 1).astype(np.float32)[None, :, None]
    x0, y0 = int(SHX - w / 2), int(SHY); xa, xb, yb = max(0, x0), min(W, x0 + w), min(H, y0 + h); I = I[:yb - y0, xa - x0:xb - x0]; A = A[:yb - y0, xa - x0:xb - x0]; reg = cv[y0:yb, xa:xb]
    gx, gy = np.meshgrid((np.arange(xa, xb) - SHX) / s, (np.arange(y0, yb) - y0) / s); cv[y0:yb, xa:xb] = reg * (1 - A) + I * .92 * A; cv[y0:yb, xa:xb] += (np.exp(-((gx / 420) ** 2 + ((gy - 720) / 90) ** 2)) * .16 * a)[..., None] * np.array((1.0, 0.78, 0.46), np.float32)
    if sign: label(cv, sign, SHX, SHY + 78 * s, int(94 * s), (1.0, 0.93, 0.80), a, 'sans_black', track=.08)
def walkers(t, L):
    """L=[(进场时刻, 起点x, 停在x, 外套, 去时拿, 停多久, 离开方向(±1/0 不走), 离开时拿)] → men"""
    out = []
    for i, (ts, x0, xs, c, c0, st_, gd, c1) in enumerate(L):
        v = 260.0; d = xs - x0; T = abs(d) / v; u = t - ts
        if u < 0: continue
        dr = 1 if d > 0 else -1
        if u < T: out.append((x0 + v * dr * u, c, u * 8.5, c0, dr, 1.0, .98, (i % 3) * 14))
        elif u < T + st_ or gd == 0: out.append((xs, c, 0, c0 if u < T + st_ * .5 else c1, dr, 0, .98, (i % 3) * 14))
        else:
            x = xs + v * gd * (u - T - st_)
            if abs(x) < 760: out.append((x, c, (u - T - st_) * 8.5, c1, gd, 1.0, .98, (i % 3) * 14))
    return out


# ── 大礼盒、散装橙子、手写标签 ──
@functools.lru_cache(12)
def _bigbox(w, col, kind, lab):
    s = w / 330.0; k = _Cv(); X, Y = 0, 560; W_, H_ = 660, 440; k.line((-120, Y - H_), (-84, Y - H_ - 84), 18, (0.86, 0.70, 0.36)); k.line((120, Y - H_), (84, Y - H_ - 84), 18, (0.86, 0.70, 0.36)); k.line((-84, Y - H_ - 84), (84, Y - H_ - 84), 18, (0.86, 0.70, 0.36))
    k.rect(-W_ / 2, Y - H_, W_ / 2, Y, tuple(v * .80 for v in col), 18); k.rect(-W_ / 2, Y - H_, W_ / 2, Y - 14, col, 18); k.rect(-268, Y - H_ + 46, 268, Y - 132, (0.99, 0.93, 0.80), 14)
    for r_ in range(2):
        for j in range(4):
            c = OR1 if kind == 'o' else (APL if (j + r_) % 2 else OR1) if kind == 'm' else (0.80, 0.80, 0.84); x, y = -198 + 132 * j, Y - H_ + 108 + 126 * r_
            if kind == 'x': k.circ(x, y, 56, (0.42, 0.20, 0.40)); [k.line((x + 44 * math.cos(g), y + 44 * math.sin(g)), (x + 72 * math.cos(g + .2), y + 72 * math.sin(g + .2)), 10, (0.50, 0.66, 0.34)) for g in np.arange(0, 6.28, .9)]; k.circ(x - 16, y - 18, 11, (0.70, 0.44, 0.66))
            else: _fruit(k, x, y, 58, c)
    k.rect(-W_ / 2, Y - 96, W_ / 2, Y - 62, (0.90, 0.72, 0.36))
    if lab: k.poly([(96, Y - 176), (318, Y - 190), (326, Y - 66), (104, Y - 52)], (0.70, 0.66, 0.56)); k.poly([(92, Y - 182), (314, Y - 196), (322, Y - 72), (100, Y - 58)], (0.99, 0.97, 0.90))
    q = w / W_; wh = (int(2 * _SX * q), int(_SY * q)); return cv2.resize(k.im, wh, interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.resize(k.m, wh, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def gbox(cv, x, y, w, a=1.0, col=(0.74, 0.14, 0.12), kind='o', lab=0.0, dim=0.0):
    """大礼盒：x 中心、y 底边、w 盒宽"""
    if a <= .003: return
    im, m = _bigbox(int(w), tuple(col), kind, lab > .5); q = w / 660.0; blit(cv, im * .94 * (1 - .6 * dim), m, x, y - 560 * q + im.shape[0] / 2, 'c', a)
    if lab > .5: ink(cv, '老陈水果', x + 206 * q, y - 146 * q, int(48 * q), a, (0.62, 0.12, 0.10), 'c', 'sans_black'); ink(cv, '有坏的，打电话', x + 210 * q, y - 98 * q, int(27 * q), a, (0.22, 0.24, 0.30), 'c') if q > .85 else None
def pile(cv, x, y, w, a=1.0):
    """一堆散装橙子：y 底边"""
    r = w / 9.2
    for row, n in enumerate((5, 4, 3)):
        for j in range(n):
            px, py = x + (j - (n - 1) / 2) * r * 1.84, y - r - row * r * 1.52
            for rr, c, dx in ((r, tuple(v * .80 for v in OR1), 0), (r * .92, OR1, -.05 * r)): L = layer(); circle(L, (px + dx, py + dx), rr, fill=True); fill(cv, L, c, a)
            L = layer(); circle(L, (px - r * .32, py - r * .36), r * .16, fill=True); fill(cv, L, (1.0, 0.86, 0.62), .8 * a)
def ltag(cv, x, y, w, a=1.0, glow=0.0, dim=0.0, tel=1.0, txt=1.0):
    """老陈的手写标签"""
    if a <= .003: return
    h = w * .56
    if glow > .01: L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=12); cv += cv2.GaussianBlur(L, (0, 0), w * .12)[..., None] * np.asarray(GOLD, np.float32) * .75 * glow * a
    g = 1 - .55 * dim; box(cv, x - w / 2 + 6, y - h / 2 + 8, x + w / 2 + 6, y + h / 2 + 8, (0.05, 0.05, 0.06), .5 * a, 12); box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.985 * g, 0.965 * g, 0.90 * g), a, 12); _e.rec_box('card', x - w / 2, y - h / 2, x + w / 2, y + h / 2, '', a); L = layer(); rect(L, x - w / 2 + w * .03, y - h / 2 + w * .03, x + w / 2 - w * .03, y + h / 2 - w * .03, fill=False, w=max(2, w * .006), r=8); fill(cv, L, (0.70 * g, 0.16 * g, 0.12 * g), a)
    if txt <= 0: return
    ink(cv, '老陈水果', x, y - h * .16, int(w * .17), a, (0.66 * g, 0.13 * g, 0.10 * g), 'c', 'serif_black' if False else 'sans_black'); ink(cv, '电话：1× ×××× ××××', x, y + h * .24, int(w * .068), a * tel, (0.20, 0.22, 0.28), 'c')
