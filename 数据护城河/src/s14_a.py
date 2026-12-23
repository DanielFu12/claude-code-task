# 第 14 期分镜 · 通用件 + 引子 + 01（由 scenes14.py 载入）。P(竖, 横) 给出两种画幅的坐标。
CX = W / 2; AY = P(700, 480)
RL = [('有人用', 'person'), ('留下反馈', 'forum'), ('改好产品', 'build'), ('更多人用', 'groups')]
PAPER = (0.93, 0.935, 0.95); INKD = (0.13, 0.15, 0.19); GRN = (0.30, 0.78, 0.50)


@functools.lru_cache(8)
def _deep(tint):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W * 0.5) / (W * P(0.80, 0.60))) ** 2 + ((yy - H * P(0.36, 0.44)) / (H * P(0.40, 0.62))) ** 2) * 1.5)[..., None]
    n = cv2.resize(cv2.GaussianBlur(np.random.default_rng(8).standard_normal((H // 20, W // 20)).astype(np.float32), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC); n = (n / n.std())[..., None]
    return np.asarray(INK, np.float32) * 0.9 + np.asarray(tint, np.float32) * (g * (1.0 + 0.16 * n)) * 1.9


_dst = Dust(P(46, 46), 5)
def deep(cv, t, tint=(0.05, 0.075, 0.135)):
    """深蓝底 + 很淡的浮光"""
    cv[:] = _deep(tuple(tint)); _dst.draw(cv, t, (0.55, 0.72, 1.0), 0.16)


def paste(cv, im, x0, y0, a=1.0, r=18, edge=None, w=3):
    """把一块画面贴成圆角窗口"""
    if a <= 0.003: return
    x0, y0 = int(x0), int(y0); h, w_ = im.shape[:2]; m = _rmask(w_, h, r)[..., None] * a; reg = cv[y0:y0 + h, x0:x0 + w_]; reg *= 1 - m; reg += im * m
    if _e.GMASK is not None and a * _e.CUR_W > 0.6: _e.GMASK[y0:y0 + h, x0:x0 + w_] *= 1 - m[..., 0]
    if edge is not None: L = layer(); rect(L, x0, y0, x0 + w_, y0 + h, fill=False, w=w, r=r); stroke_layer(cv, L, edge, 0.9 * a, glow=0.25)


@functools.lru_cache(32)
def _rmask(w, h, r):
    m = np.zeros((h, w), np.float32); rect(m, 0, 0, w - 1, h - 1, r=r); return np.clip(m, 0, 1)


def pl(im): return np.zeros(im.shape[:2], np.float32)
def pfill(im, L, col, a=1.0): al = np.clip(L, 0, 1)[..., None] * a; im *= 1 - al; im += np.asarray(col, np.float32) * al


@functools.lru_cache(16)
def _phone_tile(w, h, on, rot):
    s = 4; im = Image.new('RGB', (w * s, h * s), (30, 33, 40)); d = ImageDraw.Draw(im); d.rounded_rectangle([s, s, w * s - s, h * s - s], radius=2 * s, fill=(226, 232, 238) if on else (46, 50, 60))
    if on: cx, cy = w * s / 2, h * s / 2; q = w * s * 0.26; d.polygon([(cx, cy - q * 1.25), (cx + q, cy + q), (cx, cy + q * 0.45), (cx - q, cy + q)], fill=(38, 116, 240))
    im = im.resize((w, h), Image.LANCZOS); return np.asarray(im, np.float32) / 255


def cart(im, x, y, s, t, lit=99, walk=True):
    """俯视的小拖车（朝上走）：9 × 11 = 99 部手机；前面有人拉着"""
    gw, gh = 13 * s, 20 * s; w, h = gw * 9 + 12 * s, gh * 11 + 12 * s; x0, y0 = x - w / 2, y - h / 2
    L = pl(im); rect(L, x0 + 10 * s, y0 + 12 * s, x0 + w + 12 * s, y0 + h + 14 * s, r=8 * s); L = cv2.GaussianBlur(L, (0, 0), 7 * s); pfill(im, L, (0, 0, 0), 0.55)
    px, py = x, y0 - 78 * s; sw = math.sin(t * 5.2) if walk else 0
    L = pl(im); line(L, (x - 26 * s, y0 + 4 * s), (px - 12 * s, py + 12 * s), 4 * s); line(L, (x + 26 * s, y0 + 4 * s), (px + 12 * s, py + 12 * s), 4 * s); pfill(im, L, (0.30, 0.32, 0.36))
    for d in (-1, 1):
        L = pl(im); rect(L, x + d * (w / 2 + 3 * s) - 5 * s, y0 + 22 * s, x + d * (w / 2 + 3 * s) + 5 * s, y0 + 62 * s, r=4 * s); rect(L, x + d * (w / 2 + 3 * s) - 5 * s, y0 + h - 62 * s, x + d * (w / 2 + 3 * s) + 5 * s, y0 + h - 22 * s, r=4 * s); pfill(im, L, (0.07, 0.07, 0.08))
        L = pl(im); circle(L, (px + d * 11 * s, py - d * sw * 11 * s + 4 * s), 8 * s, fill=True); pfill(im, L, (0.12, 0.13, 0.16))             # 迈步的脚
    L = pl(im); rect(L, x0, y0, x0 + w, y0 + h, r=9 * s); pfill(im, L, (0.72, 0.16, 0.14)); L = pl(im); rect(L, x0 + 4 * s, y0 + 4 * s, x0 + w - 4 * s, y0 + h - 4 * s, r=7 * s); pfill(im, L, (0.20, 0.05, 0.05))
    L = pl(im); cv2.ellipse(L, (S(px), S(py)), (S(27 * s), S(15 * s)), sw * 5, 0, 360, 1.0, -1, cv2.LINE_AA, 4); pfill(im, L, (0.20, 0.36, 0.58)); L = pl(im); circle(L, (px, py - 1 * s), 11 * s, fill=True); pfill(im, L, (0.34, 0.24, 0.17))
    pw, ph_ = int(round(10.6 * s)), int(round(17.4 * s)); H_, W_ = im.shape[:2]
    for i in range(99):
        r_, c = divmod(i, 9); xx, yy = int(round(x0 + 6 * s + (c + 0.5) * gw - pw / 2)), int(round(y0 + 6 * s + (r_ + 0.5) * gh - ph_ / 2)); k = clamp(lit - (i * 37 % 99))
        if xx < 0 or yy < 0 or xx + pw > W_ or yy + ph_ > H_: continue
        tl_ = _phone_tile(pw, ph_, True, 0) * k + _phone_tile(pw, ph_, False, 0) * (1 - k) if 0 < k < 1 else _phone_tile(pw, ph_, k >= 1, 0); im[yy:yy + ph_, xx:xx + pw] = tl_
    if lit > 0: L = pl(im); rect(L, x0, y0, x0 + w, y0 + h, r=9 * s); im += cv2.GaussianBlur(L, (0, 0), 16 * s)[..., None] * np.float32([0.10, 0.17, 0.30]) * min(1, lit / 99)


def road(w, h, t, v=60.0, half=0.30, cars=()):
    """俯视的街道（朝上走时路面往下滚）；竖直方向。half：路面半宽占比"""
    im = cm.asphalt(w, h).copy(); hw = w * half; sc = (t * v)
    for sd in (-1, 1):
        xa = 0 if sd < 0 else int(w / 2 + hw); xb = int(w / 2 - hw) if sd < 0 else w; im[:, xa:xb] = im[:, xa:xb] * 0.6 + np.float32([0.155, 0.155, 0.150]); e = int(w / 2 + sd * hw); im[:, max(0, e - 3):e + 3] = (0.42, 0.43, 0.44)
        for k in range(-1, int(h / 96) + 2):                        # 地砖缝
            y = int((k * 96 + sc) % (h + 96) - 48)
            if 0 <= y < h - 2: im[y:y + 2, xa:xb] *= 0.82
        for k in range(int(h / 430) + 2):                           # 行道树
            y = (k * 430 + sc + (0 if sd < 0 else 210)) % (h + 430) - 200; x = w / 2 + sd * (hw + (w / 2 - hw) * 0.55); R_ = min(w * 0.12, (w / 2 - hw) * 0.72)
            for q, (dx, dy, rr) in enumerate(((0.12, 0.16, 1.05), (0, 0, 1.0), (-0.3, -0.2, 0.55), (0.28, -0.26, 0.5))): L = pl(im); circle(L, (x + dx * R_, y + dy * R_), R_ * rr, fill=True); L = cv2.GaussianBlur(L, (0, 0), 7 if q == 0 else 3); pfill(im, L, (0, 0, 0) if q == 0 else ((0.10, 0.20, 0.13) if q == 1 else (0.14, 0.27, 0.17)), 0.5 if q == 0 else 0.95)
    for k in range(int(h / 150) + 2):                               # 中线
        y = int((k * 150 + sc) % (h + 150) - 75); ya, yb = max(0, y), min(h, y + 76)
        if yb > ya: im[ya:yb, w // 2 - 4:w // 2 + 4] = (0.62, 0.63, 0.62)
    return im


def street(w, h, t, s=1.0, lit=99, v=60.0, half=0.30, fx=0.5, fy=0.55, turn=False):
    """带小拖车的街道画面；turn=True：横过来（往右走）"""
    a, b = (h, w) if turn else (w, h); im = road(int(a), int(b), t, v, half); cart(im, a * fx, b * fy, s, t, lit); return np.ascontiguousarray(np.rot90(im, -1)) if turn else im


def mapwin(w, h, zoom, k=0.0, cx=900, cy=900, f=0.5, n=99, spread=0.0, dots=True, t=0.0, others=True):
    """地图窗口：k=0 主街绿，k=1 主街红；一团蓝点是那些手机"""
    im, g = cm.view(w, h, cx, cy, zoom)
    if others:
        for P_ in cm.OTH[1:4]:
            L = pl(im); poly(L, [g(p) for p in cm.smooth(P_)], max(2, 9 * zoom)); pfill(im, L, cm.GREEN, 0.9)
    col = mix(cm.GREEN, cm.REDC, ease(k)) if k < 0.5 else mix(cm.ORG, cm.REDC, ease(2 * k - 1)) if k < 1 else cm.REDC
    cm.traffic(im, g, zoom, cm.GREEN); cm.traffic(im, g, zoom, col, f0=max(0, f - 0.62 * k), f1=min(1, f + 0.5 * k)) if k > 0.01 else None
    if dots:
        r = np.random.default_rng(3); p0, an = cm.mpos(f)
        for i in range(n):
            u, v_ = r.normal(0, 17 + spread), r.normal(0, 7); q = g((p0[0] + u * math.cos(an) - v_ * math.sin(an), p0[1] + u * math.sin(an) + v_ * math.cos(an))); L = None
            x, y = q; rr = max(3.0, 5.2 * zoom); X0, Y0_ = int(x - rr - 3), int(y - rr - 3); n_ = int(2 * rr + 7)
            if X0 < 0 or Y0_ < 0 or X0 + n_ >= w or Y0_ + n_ >= h: continue
            L = np.zeros((n_, n_), np.float32); circle(L, (x - X0, y - Y0_), rr + 1.6, fill=True); sub = im[Y0_:Y0_ + n_, X0:X0 + n_]; pfill(sub, L, (1, 1, 1)); L = np.zeros((n_, n_), np.float32); circle(L, (x - X0, y - Y0_), rr, fill=True); pfill(sub, L, cm.PHB)
    return im, g


def sbar(cv, x0, x1, y, h, s, a, size=None, caret=0, bad=None, icon_='search', col=PAPER):
    """自绘搜索框"""
    if a <= 0.003: return
    size = size or h * 0.42; card(cv, x0, y - h / 2, x1, y + h / 2, col, a, None, r=h / 2); icon(cv, icon_, x0 + h * 0.55, y, h * 0.46, (0.36, 0.40, 0.48), a)
    if s: text(cv, s, x0 + h * 0.98 - size * 0.35, y, 'sans_bold', size, INKD, anchor='l', alpha=a)
    xx = x0 + h * 0.98
    if bad:
        i = s.index(bad); w0 = text_w(s[:i], 'sans_bold', int(size)); w1 = text_w(bad, 'sans_bold', int(size)); g = _e.GMASK; _e.GMASK = None; L = layer(); poly(L, [(xx + w0 + q * w1 / 8, y + size * 0.66 + (5 if q % 2 else -3)) for q in range(9)], 4); stroke_layer(cv, L, (0.86, 0.20, 0.18), a); _e.GMASK = g
    if caret: w0 = text_w(s, 'sans_bold', int(size)) if s else 0; L = layer(); line(L, (xx + w0 + 8, y - size * 0.55), (xx + w0 + 8, y + size * 0.55), 4); _g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.20, 0.42, 0.90), a * caret); _e.GMASK = _g


def rlabels(cv, x, y, R, ks, a=1.0, size=44, pad=None, icons=True, cols=None):
    """四段弧线旁的文字"""
    pad = pad or R * 0.17 + 14
    for i, (s, ic) in enumerate(RL):
        k = (ks[i] if hasattr(ks, '__len__') else ks) * a
        if k <= 0.003: continue
        an = math.radians(45 + 90 * i); px, py = x + (R + pad) * math.sin(an), y - (R + pad) * math.cos(an) + (-14 if i in (0, 3) else 14); right = i < 2; c = (cols or {}).get(i, WHITE)
        if icons: icon(cv, ic, px + (24 if right else -24), py, size * 1.15, c, k); px += (24 + size * 0.75) * (1 if right else -1)
        label(cv, s, px - (size * 0.35 if right else -size * 0.35), py, size, c, k, 'sans_black', 'l' if right else 'r')


def title(cv, s, a, col=WHITE, y=None, size=None): label(cv, s, CX, y or P(262, 172), size or P(54, 54), col, a, 'sans_black')


# ───────────────── 引子 ─────────────────
def s_o1(cv, t, t0, t1):
    m1, m2, m3 = WT('o1', '他拉着') - 0.1, WT('o1', '车里装的') - 0.1, WT('o1', '每一部') - 0.1
    if t < m1:
        cut(cv, t, [(0, 'ber_low', dict(z=(1.02, 1.12))), (WT('o1', '一位艺术家') - 0.05, 'ber_sky', dict(z=(1.10, 1.02)))], m1); lower(cv, ease(lin(t, 0.9, 1.3)), '柏林', '2020 年初', size=P(110, 120)); return
    a = ease(lin(t, m1, m1 + 0.25)); lit = 99 * ease(lin(t, m2 + 0.4, WT('o1', '九十九部', end=True) + 0.2)); u = ease(lin(t, m2 - 0.3, m2 + 0.5)); s = P(1.7, 1.3) + P(1.5, 1.35) * u
    im = street(W, H, t, s, lit, v=46 * s, half=P(0.36, 0.34), fy=P(0.415, 0.47 + 0.05 * u) if VERT else 0.50, fx=0.5 if VERT else 0.52, turn=not VERT); cv[:] = im * a
    cv *= 1 - SHADE * 0.9; k = ease(lin(t, m1 + 0.3, m1 + 0.6)) * (1 - ease(lin(t, m2 - 0.3, m2))); lower(cv, k, '拉着小拖车，慢慢走', '自绘示意')
    k2 = ease(lin(t, m2 + 0.3, m2 + 0.6))
    if k2 > 0:
        x, y = P(CX, CX), P(1252, 806); _shade(cv, x - P(330, 330), y - 90, x + P(330, 330), y + 80, 0.6 * k2); num(cv, x, y, '%d' % round(lit), '部手机', k2 * (1 - ease(lin(t, m3 - 0.2, m3 + 0.1))), P(150, 130)); label(cv, '每一部，都开着地图导航', x, y, P(58, 58), WHITE, ease(lin(t, m3 + 0.12, m3 + 0.42)), 'sans_black')
    label(cv, '西蒙·韦克特《Google Maps Hacks》，2020 年 · 画面为自绘示意', P(46, W / 2), P(1356, 906), 24, (0.86, 0.87, 0.88), a * k2, 'sans_med', P('l', 'c'), shadow=0.9)


def s_o2(cv, t, t0, t1):
    m1, m2 = WT('o2', '在地图上') - 0.15, WT('o2', '数据多了') - 0.1; a, b = xfade(t, m2 + 0.15, 0.4); deep(cv, t)
    ax0, ay0, aw, ah = P((60, 176, 960, 520), (80, 136, 860, 730)); bx0, by0, bw, bh = P((60, 744, 960, 560), (980, 136, 860, 730)); en = ease(lin(t, t0, t0 + 0.35))
    k = lin(t, WT('o2', '从绿色') - 0.1, WT('o2', '变成了红色') + 0.35); f = 0.40 + 0.0125 * (t - t0); kb = ease(lin(t, m1 - 0.2, m1 + 0.2))
    if a > 0.003:
        im = street(aw, ah, t, P(0.72, 0.86), 99, 40, P(0.30, 0.27), fx=0.5, fy=P(0.62, 0.40), turn=VERT); paste(cv, im, ax0, ay0, en * a, edge=LINE)
        mp, g = mapwin(bw, bh, P(0.92, 0.95), k, 900 + 60 * (f - .4), 880, f, spread=6); paste(cv, mp, bx0, by0, kb * a, edge=LINE)
        k1 = ease(lin(t, WT('o2', '可街上') - 0.1, WT('o2', '可街上') + 0.25)); chip(cv, '街上：几乎没有车' if k1 > 0.5 else '街上', ax0 + 24, ay0 + 52, en * a * (1 - 4 * k1 * (1 - k1)), GOLD, P(38, 38), anchor='l', bgc=(0.05, 0.06, 0.08))
        kr = ease(lin(t, WT('o2', '也就是堵车') - 0.1, WT('o2', '也就是堵车') + 0.25)); chip(cv, '地图上：堵车' if kr > 0.5 else '地图上', bx0 + 24, by0 + 52, kb * a * (1 - 4 * kr * (1 - kr)), RED if kr > 0.5 else GRN, P(38, 38), anchor='l', bgc=(0.05, 0.06, 0.08))
        label(cv, '自绘示意', bx0 + bw - 16, by0 + bh - 26, 24, (0.30, 0.33, 0.38), kb * a, 'sans_med', 'r', shadow=0)
    if b > 0.003:
        mp, g = mapwin(W, H, P(1.5, 1.35), 1.0, 900, 860, 0.5, spread=8); cv[:] = cv * (1 - b) + mp * np.float32([0.22, 0.27, 0.36]) * b; y = P(640, 430); num(cv, CX, y, '+99', '份数据', b, P(230, 250), P(84, 90)); big(cv, '地图反而看错了', CX, y + P(210, 210), P(100, 104), b * reveal(t, 'o2', '地图反而'), RED, REDG)


TYPO = ['天汽预报', '添气预报', '天气予报', '天起预报', '天气预抱', '天器预报', '田气预报', '天气玉报', '天气预爆', '天期预报']
def typos(cv, t, a, ks, y0=None, right='天气预报', kr=1.0, bx=None):
    """十种错法，光汇到同一个对的词。ks(i) 给出第 i 个出现的进度"""
    n = len(TYPO); cw, ch = P(400, 330), P(96, 84); tx, ty = P(CX, 1400), P(1150, 480)
    for i, s in enumerate(TYPO):
        r_, c = divmod(i, 2); x, y = P(280 + c * 520, 330 + c * 370), P(290 + r_ * 124, 240 + r_ * 122); k = ks(i) * a
        if k <= 0.003: continue
        card(cv, x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2, (0.10, 0.12, 0.16), 0.95 * k, (0.42, 0.28, 0.28), r=ch / 2, glow=0.1); label(cv, s, x, y, P(46, 42), (0.96, 0.72, 0.68), k, 'sans_black', shadow=0)
    if kr > 0.003:
        w, h = P(560, 440), P(136, 128); card(cv, tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2, mix(GRN, INK, 0.80), kr * a, GRN, r=h / 2, w=4, glow=0.6); label(cv, right, tx, ty, P(76, 70), WHITE, kr * a, 'sans_black')
        S0, S1 = P(((CX, 860), (CX, 1070)), ((900, 480), (1165, 480))); garrow(cv, S0, S1, kr, a, GRN, 7, 24); flow(cv, [S0, S1], t, GOLD_HI, a * kr, 4, 0.9)


def s_o3(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('o3', '在谷歌里') - 0.1, WT('o3', '可它常常') - 0.12, WT('o3', '这个本事') - 0.12, WT('o3', '谷歌一份') - 0.12; m5 = WT('o3', '办法是') - 0.1
    if t < m2: cut(cv, t, [(t0, 'g_logo1', dict(z=(1.02, 1.12))), (m1, P('type_v', 'type_code'), {})], m2); lower(cv, fade(t, t0 + 0.2, m1, 0.3, 0.2), '还是这家公司，另一件事'); return
    if t < m3:
        bgshot(cv, t, 'code_html', m2, m3, 0.34); a = ease(lin(t, m2, m2 + 0.25)); y = P(560, 380); x0, x1 = P(70, 380), P(1010, 1540); n = int(clamp((t - m2) / 0.7) * 6); sbar(cv, x0, x1, y, P(130, 124), '明天天汽预报'[:n], a, caret=0.5 + 0.5 * math.cos(t * 7) if n < 6 else 0, bad='汽' if n >= 4 else None, size=P(56, 56))
        k = reveal(t, 'o3', '你想找什么', 0.35, 0.35); label(cv, '你想找的，是不是', x0 + 30, y + P(150, 140), P(40, 40), MUTE, a * k, 'sans_bold', 'l'); label(cv, '明天', x0 + 30 - 8, y + P(250, 236), P(88, 88), WHITE, a * k, 'sans_black', 'l'); label(cv, '天气', x0 + 30 - 8 + P(176, 176), y + P(250, 236), P(88, 88), GRN, a * k, 'sans_black', 'l'); label(cv, '预报', x0 + 30 - 8 + P(352, 352), y + P(250, 236), P(88, 88), WHITE, a * k, 'sans_black', 'l'); label(cv, '自绘示意', x1 - 20, y + P(110, 104), 24, MUTE, a, 'sans_med', 'r'); return
    if t < m4: deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); typos(cv, t, a, lambda i: ease(lin(t, m3 + i * 0.045, m3 + 0.25 + i * 0.045)), kr=ease(lin(t, m4 - 1.1, m4 - 0.75))); return
    if t < m5: shot(cv, t, 'court1', m4, m5, z=(1.02, 1.1)); lower(cv, ease(lin(t, m4 + 0.2, m4 + 0.5)), '法庭上公开的谷歌文件', '美国诉谷歌案'); return
    bgshot(cv, t, 'court1', m5, t1, 0.20); quote(cv, P(56, 280), P(420, 236), P(1024, 1640), ['“看人们在搜索和网页里，', '用哪些方式把字打错，', '再用这些，猜出你真正的意思。”'], ['“…all the ways in which people mis-spell words', 'in queries and text all over the web, and us[ing]', 'that to predict what you actually mean”'], '谷歌内部文件，引自美国诉谷歌案判决书第 93 段（2024 年）', ease(lin(t, m5, m5 + 0.3)), t, m5 + 0.1, size=P(54, 58), esize=P(38, 40), hl=(2,))


def s_o4(cv, t, t0, t1):
    m1, m2 = WT('o4', '地图上多了') - 0.1, WT('o4', '同样是') - 0.12; deep(cv, t); a, b = xfade(t, m2 + 0.12, 0.4); en = ease(lin(t, t0, t0 + 0.35)); R = P(170, 200); xl, yl = P(CX, 520), P(400, 420); u = lin(t, t0, m1)
    if a > 0.003:
        ring(cv, xl, yl, R, 0.55 * (t - t0), en * a, 0.15 + 0.85 * u, seg=(1, 1, 1, 1)); icon(cv, 'search', xl, yl, R * 0.8, WHITE, en * a, 0.3); label(cv, '见过的错字越多，越会改错字', xl, yl + R + P(74, 84), P(48, 44), SKY, en * a, 'sans_black')
        k = ease(lin(t, m1, m1 + 0.3)); w, h = P(840, 720), P(420, 470); mp, g = mapwin(w, h, P(0.9, 0.86), k, 900, 880, 0.5, n=int(99 * k), spread=6); x0, y0 = P(120, 1040), P(770, 180); paste(cv, mp, x0, y0, (0.45 + 0.55 * k) * en * a, edge=mix(LINE, RED, k)); label(cv, '多了 99 部手机，却看错了路', x0 + w / 2, y0 + h + P(64, 60), P(48, 44), RED, k * a, 'sans_black')
    if b > 0.003:
        big(cv, '同样是数据变多', CX, P(420, 250), P(108, 108), b, WHITE); k1, k2 = 0.22 + 0.78 * reveal(t, 'o4', '一个越来越准'), 0.22 + 0.78 * reveal(t, 'o4', '一个反而'); h1, h2 = reveal(t, 'o4', '一个越来越准'), reveal(t, 'o4', '一个反而'); x1, x2 = P(290, 580), P(790, 1340); y = P(780, 560); r_ = P(150, 160)
        ring(cv, x1, y, r_, 0.55 * (t - t0), b * k1, 1.0); icon(cv, 'check', x1, y, r_ * 1.0, GRN, b * h1, 0.3); icon(cv, 'search', x1, y, r_ * 0.8, WHITE, b * 0.55 * (1 - h1) * (h1 < 0.02)); icon(cv, 'map', x2, y, r_ * 0.8, WHITE, b * 0.55 * (h2 < 0.02)); label(cv, '越来越准', x1, y + r_ + 70, P(56, 56), GRN, b * h1, 'sans_black'); ring(cv, x2, y, r_, 0.55 * (t - t0), b * k2, 0.35, col=(0.92, 0.32, 0.28), hot=(1.0, 0.5, 0.42)); icon(cv, 'close', x2, y, r_ * 1.0, RED, b * h2, 0.3); label(cv, '反而错了', x2, y + r_ + 70, P(56, 56), RED, b * h2, 'sans_black')


def two(cv, t, a, y=None, R=None, lit=1.0, xs=None, names=True, ph=None, seg=(1, 1, 1, 1), size=None, ks=(1, 1), spd=0.45):
    """两家公司的圈：大小、亮度、转速完全对等"""
    R = R or P(180, 210); y = y or P(620, 430); xs = xs or P((290, 790), (560, 1360)); ph = t * spd if ph is None else ph
    for x, nm, c, k in zip(xs, ('OpenAI', 'Anthropic'), (OAC, ANC), ks):
        ring(cv, x, y, R, ph, a * k, lit, seg, col=c)
        if names: label(cv, nm, x, y, size or P(50, 58) * R / P(180, 210), WHITE, a * k, 'sans_black')
    return xs, y, R


def s_o5(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('o5', '谁的数据多') - 0.1, WT('o5', '那像') - 0.12, WT('o5', '是不是就没人') - 0.1, WT('o5', '数据越多，') - 0.12
    if t < m2: cut(cv, t, [(t0, 'sv_run', dict(off=3.0)), (m1, 'shibuya', dict(off=2.0))], m2); lower(cv, fade(t, m1 + 0.1, m2, 0.25, 0.15), '谁的数据多，谁就厉害？', 'AI 时代'); return
    deep(cv, t); a, b = xfade(t, m4 + 0.1, 0.35)
    if a > 0.003:
        en = ease(lin(t, m2, m2 + 0.3)); n = lin(t, WT('o5', '用户越来越多') - 0.2, WT('o5', '数据越来越多') + 0.8); xs, y, R = two(cv, t, a * en, ks=(1, ease(lin(t, WT('o5', 'Anthropic') - 0.15, WT('o5', 'Anthropic') + 0.2))), lit=0.35 + 0.65 * n, y=P(560, 400))
        for j, x in enumerate(xs):                       # 圈下的人越来越多
            for i in range(24):
                r_, c = divmod(i, 8); k = clamp(n * 24 - (i * 7 % 24)); icon(cv, 'person', x + (c - 3.5) * P(46, 52), y + R + P(86, 74) + r_ * P(58, 58), P(50, 52), (OAC, ANC)[j], a * k)
        kq = a * ease(lin(t, m3, m3 + 0.3))
        if VERT: label(cv, '就没人追得上了吗？', CX, 1110, 66, WHITE, kq, 'sans_black')
        else: label(cv, '就没人', CX, 372, 46, WHITE, kq, 'sans_black'); label(cv, '追得上了吗？', CX, 438, 46, WHITE, kq, 'sans_black')
    if b > 0.003:
        ring(cv, CX, P(690, 490), P(420, 390), t * 0.35, b * 0.55, 0.35, w=P(20, 18))
        if VERT: big(cv, '数据越多，', CX, 620, 132, b); big(cv, 'AI 就越强吗？', CX, 780, 112, b * reveal(t, 'o5', 'AI就越强'), GOLD, GOLDG)
        else: big(cv, '数据越多，', CX, 420, 124, b); big(cv, 'AI 就越强吗？', CX, 572, 106, b * reveal(t, 'o5', 'AI就越强'), GOLD, GOLDG)


def s_title(cv, t, t0, t1):
    deep(cv, t, (0.06, 0.095, 0.17)); u = lin(t, t0, t1); y = P(690, 490); R = P(430, 400) * (1 + 0.05 * (1 - eout(u * 1.6))); ring(cv, CX, y, R, 0.1 + 0.42 * (t - t0), 1.0, 0.25 + 0.75 * ease(lin(t, t0, t0 + 1.4)), w=P(26, 22), head=True)
    cv *= 1 - 0.62 * np.exp(-((_fy - y - 10) / P(230, 200)) ** 4)[:, None, None]; k = ease(lin(t, t0 + 0.02, t0 + 0.25)); label(cv, '企业的护城河 · 第 14 期', CX, y - P(200, 190), P(40, 40), GOLD_HI, k, 'sans_bold')
    big(cv, '数据越多，', CX, y - P(64, 62), P(140, 128), k); big(cv, 'AI 就越强吗？', CX, y + P(104, 92), P(124, 112), k, GOLD, GOLDG)
    label(cv, '数据飞轮与模型壁垒', CX, y + P(236, 212), P(46, 44), WHITE, ease(lin(t, t0 + 0.5, t0 + 0.9)), 'sans_black')


# ───────────────── 01 刷题，还要对答案 ─────────────────
def s_p1(cv, t, t0, t1):
    m1, m2, m3 = WT('p1', '拿学生') - 0.1, WT('p1', '刷了一千') - 0.12, WT('p1', '关键要看') - 0.1
    if t < m2: cut(cv, t, [(t0, 'st_desk', dict(z=(1.02, 1.10))), (m1, 'st_book', dict(z=(1.02, 1.10)))], m2); lower(cv, fade(t, m1 + 0.2, m2, 0.3, 0.2), '好比学生刷题'); return
    if t >= m3: shot(cv, t, 'st_teach', m3, t1, z=(1.04, 1.12)); cv *= 0.6; k = reveal(t, 'p1', '有没有对答案', 0.35); big(cv, '有没有对答案？', CX, P(700, 470), P(124, 140), k, GOLD, GOLDG); return
    bgshot(cv, t, 'st_book', m2, m3, 0.18); a = ease(lin(t, m2, m2 + 0.25)); u = ease(lin(t, m2, m2 + 1.5)); n = int(26 * u); x, yb = P(CX, 640), P(1180, 830); r = np.random.default_rng(2)
    for i in range(n):
        w, h = P(470, 430), P(24, 20); dx = r.uniform(-16, 16); y = yb - i * P(25, 21); L = layer(); rect(L, x + dx - w / 2, y - h, x + dx + w / 2, y, r=3); fill(cv, L, mix(PAPER, (0.70, 0.74, 0.82), 0.5 * (i % 2)), a)
    if VERT: num(cv, CX, 380, '{:,}'.format(int(1000 * u)), '道题', a, 170); label(cv, '成绩会不会变好？', CX, 1262, 54, WHITE, a * reveal(t, 'p1', '成绩会不会'), 'sans_black')
    else: num(cv, 1290, 420, '{:,}'.format(int(1000 * u)), '道题', a, 190); label(cv, '成绩会不会变好？', 1290, 600, 60, WHITE, a * reveal(t, 'p1', '成绩会不会'), 'sans_black')


def s_p2(cv, t, t0, t1):
    m1, m2, m3 = WT('p2', '错的还是错') - 0.12, WT('p2', '对了答案') - 0.1, WT('p2', '下次才') - 0.1
    if t < m1: shot(cv, t, 'st_sheet', t0, m1, off=6.0, z=(1.0, 1.06)); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '只刷题，不对答案'); return
    bgshot(cv, t, 'st_sheet2', m1, t1, 0.16, off=4.0); a = ease(lin(t, m1, m1 + 0.25)); x0, x1 = P(90, 470), P(990, 1450); h = P(150, 118); y0 = P(330, 190); ts = [m1 + 0.1, WT('p2', '甚至会') - 0.1, WT('p2', '越错越顺手') - 0.05, m3]
    for i, (q, s) in enumerate((('第 1 次', '7 × 8 = 54'), ('第 2 次', '7 × 8 = 54'), ('第 3 次', '7 × 8 = 54'), ('对过答案', '7 × 8 = 56'))):
        ok = i == 3; k = ease(lin(t, ts[i], ts[i] + 0.28)) * a; y = y0 + i * (h + P(34, 26)) + (P(56, 40) if ok else 0); c = GRN if ok else RED
        if k <= 0.003: continue
        card(cv, x0, y, x1, y + h, mix(c, INK, 0.84 - 0.05 * min(i, 2) * (not ok)), 0.96 * k, mix(c, INK, 0.25), glow=0.25); label(cv, q, x0 + P(36, 36), y + h / 2, P(38, 36), MUTE if not ok else GRN, k, 'sans_bold', 'l'); label(cv, s, x0 + P(265, 300), y + h / 2, P(72, 64), WHITE, k, 'sans_black', 'l'); icon(cv, 'check' if ok else 'close', x1 - P(86, 80), y + h / 2, P(100, 88), c, k, 0.3)
    kk = ease(lin(t, m2, m2 + 0.3)) * (1 - ease(lin(t, m3 - 0.3, m3 - 0.05))); label(cv, '答案：56，错在这里', CX, y0 + 3 * (h + P(34, 26)) + P(56, 40) + h / 2, P(60, 54), GOLD, kk * a, 'sans_black')


def results(cv, x0, y0, x1, y1, a, sel=None, back=0.0, stay=0.0, q='牛角包怎么做', rows=4, size=30):
    """自绘的一页搜索结果。第 2 条：点开又退回（变暗）；第 3 条：留下来看（变亮）"""
    if a <= 0.003: hh = P(92, 84); top = y0 + hh + 56; return top, (y1 - top - 14) / rows   # 看不见也要返回版面位置，调用处会解包
    card(cv, x0, y0, x1, y1, PAPER, a, None, r=22); w = x1 - x0; hh = P(92, 84); sbar(cv, x0 + 26, x1 - 26, y0 + 26 + hh / 2, hh, q, a, size=hh * 0.44, col=(0.84, 0.86, 0.90)); top = y0 + hh + 56; rh = (y1 - top - 14) / rows; r = np.random.default_rng(4)
    for i in range(rows):
        ya = top + i * rh; c = (0.20, 0.38, 0.74); k = 1.0
        if i == 1: L = layer(); rect(L, x0 + 18, ya, x1 - 18, ya + rh - 12, r=12); fill(cv, L, (0.95, 0.72, 0.70), a * back); k = 1 - 0.45 * back
        if i == 2: L = layer(); rect(L, x0 + 18, ya, x1 - 18, ya + rh - 12, r=12); fill(cv, L, (0.66, 0.90, 0.74), a * stay)
        L = layer(); rect(L, x0 + 40, ya + rh * 0.20, x0 + 40 + w * r.uniform(0.48, 0.62), ya + rh * 0.20 + P(22, 20), r=6); fill(cv, L, c, a * k)
        for j in range(2): L = layer(); rect(L, x0 + 40, ya + rh * (0.48 + 0.20 * j), x0 + 40 + w * (0.80 if j == 0 else r.uniform(0.4, 0.66)), ya + rh * (0.48 + 0.20 * j) + P(12, 11), r=5); fill(cv, L, (0.64, 0.67, 0.73), a * k)
    return top, rh


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('p3', '搜索引擎') - 0.1, WT('p3', '你点了') - 0.4, WT('p3', '都是在帮') - 0.1, WT('p3', '这种能') - 0.12
    if t < m2: cut(cv, t, [(t0, 'ph_blue', {}), (m1, P('ph_cafe', 'ph_silh'), {})], m2); lower(cv, fade(t, m1 + 0.3, m2, 0.3, 0.2), '每一页结果，都是一道题'); return
    a, b = xfade(t, m4 + 0.1, 0.4); bgshot(cv, t, 'ph_silh', m2, t1, 0.16)
    if a > 0.003:
        en = ease(lin(t, m2, m2 + 0.25)); x0, y0, x1, y1 = P((110, 210, 970, 1150), (330, 140, 1130, 850)); k1 = WT('p3', '你点了'); k2 = WT('p3', '是不是刚'); bk = ease(lin(t, WT('p3', '退了回来') - 0.1, WT('p3', '退了回来') + 0.3)); st = ease(lin(t, m3, m3 + 0.4)); top, rh = results(cv, x0, y0, x1, y1, en * a, back=bk, stay=st)
        yy = top + rh * 1.6; y3 = top + rh * 2.6; u = ease(lin(t, m3 - 0.4, m3)); px, py = x1 - 120, yy + (y3 - yy) * u; icon(cv, 'touch_app', px, py + 14 * (1 - ease(lin(t, k1 - 0.2, k1 + 0.1))), P(110, 100), INKD, en * a * ease(lin(t, k1 - 0.3, k1)))
        lx, l1, l2 = P(CX, 1480), P(1210, top + rh * 1.42), P(1284, top + rh * 2.42)
        if VERT: label(cv, '点开又退回：不对题', CX, 1222, 50, RED, a * bk * (1 - st), 'sans_black'); label(cv, '留下来看：对题了', CX, 1222, 50, GRN, a * ease(lin(t, m3 + 0.42, m3 + 0.7)), 'sans_black')
        else: label(cv, '点开又退回：不对题', lx, l1, 46, RED, a * bk, 'sans_black'); label(cv, '留下来看：对题了', lx, l2, 46, GRN, a * st, 'sans_black')
        label(cv, '自绘示意', x1 - 20, y1 + 28 if VERT else y1 - 24, 24, MUTE if VERT else (0.4, 0.43, 0.5), en * a, 'sans_med', 'r', shadow=0)
    if b > 0.003: k = reveal(t, 'p3', '就叫反馈', 0.35, 0.05); label(cv, '能告诉产品，做得对不对', CX, P(560, 360), P(62, 62), WHITE, b, 'sans_black'); big(cv, '反馈', CX, P(780, 560), P(230, 230), k, GOLD, GOLDG)


def s_p4(cv, t, t0, t1):
    m1, m2 = WT('p4', '说得很直白') - 0.1, WT('p4', '一个网页') - 0.2
    if t < m2: cut(cv, t, [(t0, 'g_welcome', dict(z=(1.02, 1.1))), (m1, 'gplex_hq', dict(z=(1.10, 1.02)))], m2); lower(cv, fade(t, t0 + 0.2, m2, 0.3, 0.2), '谷歌内部的一份材料'); return
    bgshot(cv, t, 'gplex_hq', m2, t1, 0.24); quote(cv, P(56, 280), P(330, 166), P(1024, 1640), ['“大家反应好，我们就认为它是好的；', '反应不好，它多半就不好。', '粗略地说，这就是谷歌魔力的来源。”'], ['“If a document gets a positive reaction,', 'we figure it is good. If the reaction is negative,', 'it is probably bad. Grossly simplified, this is', 'the source of Google’s magic.”'], '谷歌内部文件，引自美国诉谷歌案判决书第 86 段', ease(lin(t, m2, m2 + 0.3)), t, m2 + 0.1, size=P(52, 58), esize=P(40, 42), hl=(2,))


def s_p5(cv, t, t0, t1):
    deep(cv, t); W4 = ['有人用', '留下反馈', '把产品改好', '来的人更多']; ks = [ease(lin(t, WT('p5', w) - 0.15, WT('p5', w) + 0.55)) for w in W4]; full = WT('p5', '一圈推着') - 0.1; x, y, R = P(CX, CX), P(640, 440), P(250, 262); a = ease(lin(t, t0, t0 + 0.3))
    if t < full: ph = min(sum(ks) / 4 - 0.002, 0.998)
    else: u = t - full; ph = 1.0 + 0.30 * u + 0.10 * u * u * (u < 3) + (0.9 + 0.9 * (u - 3)) * (u >= 3)
    ring(cv, x, y, R, 0, a * 0.5 * (1 - lin(t, full - 0.6, full)), 0.0, comet=0)      # 先亮出一圈暗环，再一段段接上
    ring(cv, x, y, R, ph, a, 0.12 + 0.2 * sum(ks) / 4 + 0.68 * lin(t, full, full + 2.5), ks); rlabels(cv, x, y, R, [ease(lin(t, WT('p5', w) - 0.1, WT('p5', w) + 0.25)) for w in W4], a, P(46, 50))
    k = reveal(t, 'p5', '数据飞轮', 0.35)
    if VERT: big(cv, '数据飞轮', x, 1150, 128, k, GOLD, GOLDG)
    else: big(cv, '数据', x, y - 40, 92, k, GOLD, GOLDG); big(cv, '飞轮', x, y + 62, 92, k, GOLD, GOLDG)


def s_p6(cv, t, t0, t1):
    deep(cv, t); m1, m2, m3 = WT('p6', '就算转起来') - 0.4, WT('p6', '别人追不上') - 0.1, WT('p6', '要问三个') - 0.12; a, b = xfade(t, m3 + 0.1, 0.4); x, y, R = P(CX, CX), P(560, 430), P(230, 240)
    if a > 0.003:
        cutk = ease(lin(t, WT('p6', '少了哪一段') - 0.1, WT('p6', '少了哪一段') + 0.3)); back = ease(lin(t, m1, m1 + 0.4)); s1 = 1 - cutk + cutk * back; mv = ease(lin(t, m1, m1 + 0.6)); xx = x + (P(290, 560) - x) * mv; RR = R + (P(170, 200) - R) * mv; yy = y + P(60, 0) * mv
        ph = 0.5 * (t - t0) if t < WT('p6', '少了哪一段') else (0.245 if t < m1 else 0.245 + 0.5 * (t - m1)); ring(cv, xx, yy, RR, ph, a * ease(lin(t, t0, t0 + 0.3)), 0.35 + 0.65 * s1 * (1 - cutk * (1 - back)), (1, s1, 1, 1)); rlabels(cv, x, y, R, 1 - ease(lin(t, m1 - 0.25, m1 + 0.02)), a * ease(lin(t, t0, t0 + 0.3)), P(46, 48), cols={1: mix(WHITE, RED, cutk)})
        label(cv, '少一段，就转不起来', CX, P(1060, 812), P(60, 58), RED, a * cutk * (1 - ease(lin(t, m1 - 0.25, m1))), 'sans_black')
        k2 = ease(lin(t, m1 + 0.4, m1 + 0.8)); ring(cv, P(790, 1360), yy, RR, 0.5 * (t - m1) + 0.3, a * k2, 0.8, col=(0.72, 0.76, 0.86)); label(cv, '你', xx, yy, P(60, 62), WHITE, a * mv, 'sans_black'); label(cv, '对手', P(790, 1360), yy, P(60, 62), WHITE, a * k2, 'sans_black')
        kk = xfade(t, m2 + 0.1, 0.3); label(cv, '转起来，只说明产品会变好', CX, P(1010, 790), P(58, 56), WHITE, a * k2 * kk[0], 'sans_black'); label(cv, '别人追不上，才算护城河', CX, P(1010, 790), P(66, 64), GOLD, a * kk[1] * (t > m2 - 0.3), 'sans_black')
    if b > 0.003:
        title(cv, '三个问题', b, WHITE); ts = [m3 + 0.25, WT('p6', '前两个') - 0.1, WT('p6', '第三个') - 0.1]
        for i in range(3): sc, k = pop(t, m3 + 0.2 + i * 0.28); yq = P(420 + i * 200, 320 + i * 158); qcard(cv, i, P(80, 420), yq - P(76, 62), P(1000, 1500), yq + P(76, 62), b * k, 1.0, P(56, 54))
        k1, k2 = reveal(t, 'p6', '看它转不转'), reveal(t, 'p6', '看别人追不')
        if VERT: label(cv, '①②  看圈转不转得动', CX, 1030, 50, GOLD, b * k1, 'sans_black'); label(cv, '③  看别人追不追得上', CX, 1120, 50, TEAL, b * k2, 'sans_black')
        else: label(cv, '①②  看圈转不转得动', 700, 800, 48, GOLD, b * k1, 'sans_black'); label(cv, '③  看别人追不追得上', 1240, 800, 48, TEAL, b * k2, 'sans_black')
