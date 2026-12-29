# 老周的小超市：自绘的店面，包裹、菜摊、杂项、客人都能按旁白动（局部坐标：x −700…700，y 0 店顶 … 700 地面 … 830）
_SS = 2; _SX, _SY = 720, 840
class _Cv:
    def __init__(s): s.im = np.zeros((_SY * _SS, 2 * _SX * _SS, 3), np.uint8); s.m = np.zeros((_SY * _SS, 2 * _SX * _SS), np.uint8)
    def _p(s, pts): return np.int32([[(x + _SX) * _SS * 16, y * _SS * 16] for x, y in pts])
    def poly(s, pts, c): q = s._p(pts); cv2.fillPoly(s.im, [q], [int(255 * v) for v in c], cv2.LINE_AA, 4); cv2.fillPoly(s.m, [q], 255, cv2.LINE_AA, 4)
    def rect(s, x0, y0, x1, y1, c, r=0):
        if r <= 0: return s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2); s.poly([(cx + r * math.cos(math.radians(g)), cy + r * math.sin(math.radians(g))) for cx, cy, g0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)) for g in range(g0, g0 + 91, 15)], c)
    def circ(s, x, y, r, c): s.poly([(x + r * math.cos(k * math.pi / 16), y + r * math.sin(k * math.pi / 16)) for k in range(32)], c)
    def line(s, p, q, w, c): a = math.atan2(q[1] - p[1], q[0] - p[0]); dx, dy = -math.sin(a) * w / 2, math.cos(a) * w / 2; s.poly([(p[0] + dx, p[1] + dy), (q[0] + dx, q[1] + dy), (q[0] - dx, q[1] - dy), (p[0] - dx, p[1] - dy)], c); s.circ(*p, w / 2, c); s.circ(*q, w / 2, c)


@functools.lru_cache(2)
def _shopbg(dusk=1):
    """不动的部分：店面、灯光、货架"""
    k = _Cv(); r = np.random.default_rng(8); k.rect(-500, 0, 500, 700, (0.20, 0.17, 0.17), 10); k.rect(-470, 160, 470, 652, (0.93, 0.76, 0.47))
    for i in range(40): k.rect(-470, 160 + i * 12.3, 470, 160 + (i + 1) * 12.3 + .5, tuple(np.array((0.98, 0.84, 0.58)) * (1 - .012 * i)))
    for x in (-310, 0, 310): k.rect(x - 60, 160, x + 60, 170, (1.0, 0.97, 0.86), 4)
    PAL = [(0.76, 0.30, 0.24), (0.26, 0.46, 0.66), (0.86, 0.62, 0.22), (0.34, 0.56, 0.38), (0.88, 0.86, 0.80), (0.50, 0.34, 0.54), (0.24, 0.26, 0.32)]
    for j, y in enumerate((292, 384, 476)):
        k.rect(-142, y, 142, y + 9, (0.46, 0.32, 0.20)); x = -136
        while x < 116:                                    # 瓶子、罐头、盒子，三样混着摆
            kd = r.integers(3); col = tuple(np.array(PAL[r.integers(7)]) * .92); lab = (0.94, 0.92, 0.85)
            if kd == 0: w, h = 17, r.uniform(44, 54); k.rect(x, y - h, x + w, y, col, 5); k.rect(x + 5, y - h - 14, x + w - 5, y - h + 4, col, 2); k.rect(x + 4, y - h - 18, x + w - 4, y - h - 12, (0.86, 0.80, 0.62), 1); k.rect(x, y - h * .62, x + w, y - h * .28, lab)
            elif kd == 1: w, h = 22, r.uniform(28, 34); [(k.rect(x, y - h * (j_ + 1) + 1, x + w, y - h * j_, col, 3), k.rect(x, y - h * (j_ + .72), x + w, y - h * (j_ + .34), lab)) for j_ in range(2)]
            else: w, h = r.uniform(26, 32), r.uniform(46, 62); k.rect(x, y - h, x + w, y, col, 2); k.rect(x + 5, y - h + 8, x + w - 5, y - h + 20, lab)
            x += w + r.uniform(4, 8)
    for x in (-160, 160): k.rect(x - 6, 160, x + 6, 652, (0.24, 0.20, 0.18))
    for y in (330, 450, 570): k.rect(-455, y, -178, y + 10, (0.42, 0.44, 0.48))
    for x in (-455, -186): k.rect(x, 200, x + 9, 652, (0.42, 0.44, 0.48))
    k.rect(-470, 640, 470, 654, (0.36, 0.28, 0.22)); k.rect(-540, 654, 540, 704, (0.30, 0.31, 0.35), 6); k.rect(-700, 700, 700, 706, (0.36, 0.40, 0.48))
    k.rect(-486, 10, 486, 146, (0.86, 0.66, 0.36), 10); k.rect(-479, 17, 479, 139, (0.62, 0.13, 0.10), 8); return k.im, k.m


def _box(k, x, y, w, h, c=(0.74, 0.55, 0.34)): k.rect(x - w / 2, y - h, x + w / 2, y, c, 3); k.rect(x - w * .07, y - h, x + w * .07, y, tuple(v * .80 for v in c)); k.rect(x + w * .14, y - h * .42, x + w * .40, y - h * .16, (0.93, 0.92, 0.88))
def _veg(k, x, y, s, r):
    for j in range(5): g = r.uniform(.8, 1.1); x_ = x + (j - 2) * s * .26; k.poly([(x_, y), (x_ - s * .20, y - s * .62), (x_ + r.uniform(-.1, .1) * s, y - s * (.92 + .16 * r.random())), (x_ + s * .20, y - s * .60)], (0.24 * g, 0.55 * g, 0.24 * g)); k.poly([(x_ - s * .06, y), (x_, y - s * .5), (x_ + s * .06, y)], (0.86, 0.92, 0.76))
COATS = [(0.24, 0.40, 0.62), (0.72, 0.36, 0.28), (0.36, 0.52, 0.44), (0.66, 0.54, 0.30), (0.46, 0.36, 0.58), (0.30, 0.52, 0.60), (0.62, 0.62, 0.66), (0.58, 0.30, 0.40)]
def _man(k, x, y, c, ph=0.0, carry='', dr=1, walk=1.0, s=1.0):
    """一位客人：头、外套、两条腿；carry = b 包裹 / v 菜 / bv 都拿 / e 鸡蛋"""
    c = COATS[c % len(COATS)] if isinstance(c, int) else c; b = abs(math.sin(ph)) * 5 * walk; Y = y - b; sw = math.sin(ph) * 34 * walk * s
    for q, cc in ((sw, (0.17, 0.19, 0.25)), (-sw, (0.22, 0.24, 0.31))): k.line((x, Y - 128 * s), (x + q, y - 8 * s), 26 * s, cc); k.rect(x + q - 15 * s + 5 * dr, y - 14 * s, x + q + 19 * s + 5 * dr, y, (0.12, 0.12, 0.15), 6 * s)
    k.rect(x - 41 * s, Y - 268 * s, x + 41 * s, Y - 112 * s, c, 30 * s); k.rect(x - 11 * s, Y - 284 * s, x + 11 * s, Y - 258 * s, (0.90, 0.72, 0.58)); k.circ(x, Y - 306 * s, 32 * s, (0.92, 0.75, 0.61)); k.poly([(x + 34 * s * math.cos(math.radians(g)), Y - 308 * s + 34 * s * math.sin(math.radians(g))) for g in (range(360, 179, -15) if dr < 0 else range(180, 361, 15))] + [(x + 31 * dr * s, Y - 319 * s), (x - 8 * dr * s, Y - 316 * s), (x - 18 * dr * s, Y - 292 * s), (x - 33 * dr * s, Y - 292 * s)], (0.16, 0.13, 0.13)); k.circ(x + 14 * dr * s, Y - 303 * s, 3.4 * s, (0.16, 0.13, 0.13))
    hx, hy = x + 40 * dr * s, Y - 172 * s
    if 'b' in carry: _box(k, x + 34 * dr * s, Y - 146 * s, 84 * s, 66 * s)
    if 'v' in carry: vx = x - 40 * dr * s if 'b' in carry else hx + 8 * dr; r = np.random.default_rng(3); _veg(k, vx, Y - 124 * s, 44 * s, r); k.poly([(vx - 28 * s, Y - 130 * s), (vx + 28 * s, Y - 130 * s), (vx + 23 * s, Y - 70 * s), (vx - 23 * s, Y - 70 * s)], (0.93, 0.93, 0.95)); k.line((vx - 14 * s, Y - 130 * s), (vx, Y - 160 * s), 4 * s, (0.93, 0.93, 0.95)); k.line((vx + 14 * s, Y - 130 * s), (vx, Y - 160 * s), 4 * s, (0.93, 0.93, 0.95))
    k.line((x + 6 * dr * s, Y - 242 * s), (hx, hy), 21 * s, tuple(v * .84 for v in c)); k.circ(hx, hy, 11 * s, (0.92, 0.75, 0.61))


SHX, SHY, SHS = P((540, 470, 1.0), (960, 238, 0.90))
def shop(cv, t, a=1.0, boxes=0.0, veg=0.0, stuff=0.0, men=(), sign='老周超市', boss=1, eggs=0.0, tagtxt=None):
    """boxes 0–18 个包裹；veg 0–1 菜摊；stuff 0–1 打印机 / 干洗架 / 娃娃机；men=[(x, 外套号, 步伐相位, 拿什么, 朝向, 走不走, 大小)]"""
    if a <= .003: return
    im, m = _shopbg(); k = _Cv(); k.im[:] = im; k.m[:] = m; r = np.random.default_rng(5)
    # 包裹架
    for i in range(18):
        q = clamp(boxes - i)
        if q <= 0: break
        row, c = divmod(i, 6); y = (570, 450, 330)[row]; w, h = 40 + (i * 7) % 9, 46 + (i * 13) % 34; _box(k, -430 + c * 45.5, y - 60 * (1 - q), w, h * (0.6 + .4 * q), (0.74 - .05 * (i % 3), 0.55 - .04 * (i % 3), 0.34))
    for i in range(int(max(0, boxes - 18))): _box(k, -430 + (i % 5) * 56, 645 - 62 * (i // 5), 54, 60)
    # 右边：杂项 或 菜摊
    if stuff > .003:
        z = 40 * (1 - ease(stuff)); y = 645 + z; k.rect(185, y - 330, 300, y, (0.80, 0.42, 0.52), 8); k.rect(196, y - 312, 289, y - 130, (0.72, 0.88, 0.94), 6); [k.circ(214 + 28 * (j % 3), y - 146 - 24 * (j // 3), 15, COATS[j % 8]) for j in range(6)]; k.line((242, y - 312), (242, y - 250), 5, (0.4, 0.4, 0.45)); k.rect(206, y - 106, 279, y - 78, (0.98, 0.86, 0.40), 5)
        k.rect(322, y - 170, 452, y - 70, (0.88, 0.89, 0.91), 8); k.rect(340, y - 152, 434, y - 118, (0.28, 0.32, 0.40), 4); k.rect(348, y - 100, 426, y - 92, (1, 1, 1)); k.rect(332, y - 70, 442, y, (0.44, 0.46, 0.52), 4); k.line((318, y - 392), (456, y - 392), 7, (0.5, 0.5, 0.54)); [k.poly([(330 + 34 * j, y - 388), (344 + 34 * j, y - 360), (346 + 34 * j, y - 262), (314 + 34 * j, y - 262), (316 + 34 * j, y - 360)], tuple(.9 * v + .08 for v in COATS[(j + 2) % 8])) for j in range(4)]
    if veg > .003:
        z = 40 * (1 - ease(veg)); y = 645 + z
        for lv in range(2):
            Y = y - 90 - lv * 112
            for j in range(3):
                x0 = 182 + j * 93
                kind = ('v', 'v', 'e') if lv == 0 else ('v', 't', 'v')
                if kind[j] == 'v': [_veg(k, x0 + 22 + 25 * q, Y - 34, 50, r) for q in range(3)]
                elif kind[j] == 'e': [k.circ(x0 + 14 + 15 * (q % 5), Y - 38 - 13 * (q // 5), 9.5, (0.92, 0.74, 0.56)) for q in range(15)]
                else: k.rect(x0 + 8, Y - 78, x0 + 78, Y - 30, (0.97, 0.95, 0.88), 4); [k.line((x0 + 8, Y - 78 + 16 * q), (x0 + 78, Y - 78 + 16 * q), 1.6, (0.84, 0.81, 0.72)) for q in (1, 2)]
                k.poly([(x0, Y - 42), (x0 + 87, Y - 42), (x0 + 83, Y + 8), (x0 + 4, Y + 8)], (0.56, 0.38, 0.22)); k.rect(x0 + 4, Y - 26, x0 + 83, Y - 21, (0.44, 0.29, 0.16))
        k.rect(182, y - 82, 456, y, (0.40, 0.28, 0.18), 4)
    if boss: _man(k, 0, 646, (0.20, 0.46, 0.44), 0, '', 1, 0, .92); k.rect(-104, 520, 104, 652, (0.50, 0.33, 0.20), 6); k.rect(-114, 508, 114, 526, (0.64, 0.45, 0.28), 5)
    for q in men: _man(k, q[0], 742 + (q[7] if len(q) > 7 else 0), q[1], q[2], q[3], q[4], q[5], q[6] if len(q) > 6 else .98)
    s = SHS; w, h = int(2 * _SX * s), int(_SY * s); I = cv2.resize(k.im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; A = cv2.resize(k.m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * a
    if not VERT: A = A * np.clip((_SX - np.abs(np.arange(w) / s - _SX)) / 120, 0, 1).astype(np.float32)[None, :, None]      # 横版两侧羽化，客人走进来不被硬边切开
    x0, y0 = int(SHX - w / 2), int(SHY); xa, xb, yb = max(0, x0), min(W, x0 + w), min(H, y0 + h); I = I[:yb - y0, xa - x0:xb - x0]; A = A[:yb - y0, xa - x0:xb - x0]; reg = cv[y0:yb, xa:xb]
    gx, gy = np.meshgrid((np.arange(xa, xb) - SHX) / s, (np.arange(y0, yb) - y0) / s); cv[y0:yb, xa:xb] = reg * (1 - A) + I * .90 * A; cv[y0:yb, xa:xb] += (np.exp(-((gx / 420) ** 2 + ((gy - 720) / 90) ** 2)) * .16 * a)[..., None] * np.array((1.0, 0.78, 0.46), np.float32)
    if sign: label(cv, sign, SHX, SHY + 78 * s, int(94 * s), (1.0, 0.93, 0.80), a, 'sans_black', track=.08)
    if tagtxt: x, y = SHX + 318 * s, SHY + 214 * s; stamp(cv, tagtxt[0], x, y, a * tagtxt[1], RED, P(50, 44))


def walkers(t, L):
    """L=[(进场时刻, 起点x, 停在x, 外套, 去时拿, 停多久, 离开方向(±1/0 不走), 离开时拿)] → men"""
    out = []
    for i, (ts, x0, xs, c, c0, st_, gd, c1) in enumerate(L):
        v = 260.0; d = (xs - x0); T = abs(d) / v; u = t - ts
        if u < 0: continue
        dr = 1 if d > 0 else -1
        if u < T: out.append((x0 + v * dr * u, c, u * 8.5, c0, dr, 1.0, .98, (i % 3) * 14))
        elif u < T + st_ or gd == 0: out.append((xs, c, 0, c0 if u < T + st_ * .5 else c1, dr, 0.0, .98, (i % 3) * 14))
        else: x = xs + v * gd * (u - T - st_); abs(x) < 760 and out.append((x, c, (u - T - st_) * 8.5, c1, gd, 1.0, .98, (i % 3) * 14))
    return out
