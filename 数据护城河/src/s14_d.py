# 第 14 期分镜 · 面包店、三种停转、清单、答案（由 scenes14.py 载入）
CRO = (0.93, 0.66, 0.34)
@functools.lru_cache(8)
def _crois(s, col):
    """自绘牛角包：弯月形，中间粗、两头尖，一节一节的，上亮下暗"""
    q = 4; n = int(s * q); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n; cx, cy, R_ = 0.5, 0.86, 0.42
    phi = np.arctan2(xx - cx, cy - yy); rho = np.hypot(xx - cx, cy - yy); u = phi / 1.42; g = u * 3.5 + 0.0; fr = np.abs(g - np.round(g)) * 2   # 7 节
    hw = 0.225 * np.clip(1 - np.abs(u) ** 1.9, 0, 1) ** 0.75 * (1 - 0.13 * fr ** 3); v = (rho - R_) / np.maximum(hw, 1e-4); al = ((np.abs(v) < 1) & (np.abs(u) < 1)).astype(np.float32)
    sh = 0.80 + 0.26 * np.exp(-((v - 0.32) / 0.42) ** 2) - 0.30 * np.clip(-v, 0, 1) ** 1.5 - 0.42 * np.clip((fr - 0.80) / 0.20, 0, 1); c = np.array(col, np.float32); hi = np.exp(-((v - 0.38) / 0.22) ** 2) * (1 - fr) * 0.16
    rgb = np.clip(c[None, None] * sh[..., None] * np.array([1.0, 0.94, 0.86], np.float32) + hi[..., None], 0, 1); m = cv2.resize(al, (int(s), int(s)), interpolation=cv2.INTER_AREA); rgb = cv2.resize(rgb * al[..., None], (int(s), int(s)), interpolation=cv2.INTER_AREA) / np.maximum(m, 1e-3)[..., None]
    return np.clip(rgb, 0, 1), m


def tray(cv, x, y, n, a, cols=5, s=70, k=None, dim=0, col=CRO, plate=True, rows=None):
    """一盘牛角包：n 个；dim：最后几个变灰（卖不掉）"""
    rows = rows or math.ceil(n / cols); w, h = cols * s + 40, rows * s + 40
    if plate: card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.17, 0.19, 0.24), 0.95 * a, (0.34, 0.38, 0.46), r=20, glow=0.1)
    for i in range(n):
        r_, c = divmod(i, cols); q = a * (1 if k is None else ease(clamp(k * n - i))); rgb, al = _crois(int(s * 0.94), col if i < n - dim else (0.42, 0.44, 0.50)); q > 0.003 and blit(cv, rgb, al, x + (c - (cols - 1) / 2) * s, y + (r_ - (rows - 1) / 2) * s, 'c', q)


def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g1', '每天晚上') - 0.12, WT('g1', '烤多了') - 0.12, WT('g1', '烤少了') - 0.1, WT('g1', '这也是') - 0.12
    if t < m2: cut(cv, t, [(t0, 'bake_xm', dict(z=(1.02, 1.12))), (m1, 'bk_shape', {}), (WT('g1', '明天烤') - 0.05, 'bk_past', {})], m2); lower(cv, fade(t, t0 + 0.4, m1, 0.3, 0.12), '楼下的面包店'); lower(cv, ease(lin(t, WT('g1', '明天烤'), WT('g1', '明天烤') + 0.3)), '明天，烤多少个？', '每天晚上都要决定'); return
    bgshot(cv, t, 'bk_past', m2, t1, 0.22); a, b = xfade(t, m4 + 0.1, 0.36); en = ease(lin(t, m2, m2 + 0.25)); xs, ys = P((CX, CX), (540, 1380)), P((456, 940), (400, 400))
    if a > 0.003:
        s = P(112, 116); tray(cv, xs[0], ys[0], 20, a * en, 5, s, None, int(6 * ease(lin(t, m2 + 0.4, m2 + 1.0)))); k = ease(lin(t, m3, m3 + 0.3)); tray(cv, xs[1], ys[1], 10, a * k, 5, s, rows=2) if VERT else tray(cv, xs[1], ys[1], 10, a * k, 5, s, rows=4)
        label(cv, '烤多了：要扔掉', xs[0], P(756, 740), P(56, 56), WHITE, a * en, 'sans_black'); label(cv, '烤少了：有人白跑一趟', xs[1], P(1268, 740), P(56, 56), WHITE, a * k, 'sans_black')
        if VERT: [icon(cv, 'person', CX + (i - 1) * 130, 1152, 92, MUTE, a * k * ease(lin(t, m3 + 0.5 + i * 0.15, m3 + 0.8 + i * 0.15))) for i in range(3)]
        else: [icon(cv, 'person', xs[1] + (i - 1) * 150, 520, 110, MUTE, a * k * ease(lin(t, m3 + 0.5 + i * 0.15, m3 + 0.8 + i * 0.15))) for i in range(3)]
    if b > 0.003:
        label(cv, '一道预测题，同样三个问题', CX, P(300, 190), P(62, 64), WHITE, b, 'sans_black')
        for i in range(3): yq = P(500 + i * 200, 350 + i * 158); qcard(cv, i, P(80, 420), yq - P(76, 62), P(1000, 1500), yq + P(76, 62), b * ease(lin(t, m4 + 0.15 + i * 0.15, m4 + 0.45 + i * 0.15)), 1.0, P(56, 54))


def receipt(cv, x, y, w, h, a, k=1.0, n=5):
    if a <= 0.003 or k <= 0.02: return
    card(cv, x - w / 2, y, x + w / 2, y + h * k, PAPER, a, None, r=6); L = layer(); r = np.random.default_rng(3)
    for i in range(n):
        yy = y + 46 + i * 46
        if yy + 20 < y + h * k: rect(L, x - w / 2 + 26, yy, x - w / 2 + 26 + (w * 0.44) * r.uniform(0.6, 1), yy + 15, r=5); rect(L, x + w / 2 - 26 - w * 0.18, yy, x + w / 2 - 26, yy + 15, r=5)
    fill(cv, L, (0.52, 0.55, 0.62), a)


def s_g2(cv, t, t0, t1):
    m1, m2, m3 = WT('g2', '收银机里') - 0.12, WT('g2', '可它少了') - 0.12, WT('g2', '它只记') - 0.12
    if t < m1: bgshot(cv, t, 'bk_shop', t0, m1, 0.24); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 0, P(80, 420), P(560, 370), P(1000, 1500), P(760, 540), a, 1.0, P(60, 66)); return
    if t < m3: cut(cv, t, [(m1, 'pay', {}), (m2, 'bk_disp', {})], m3); lower(cv, fade(t, m1 + 0.2, m2, 0.3, 0.12), '三年的销售记录', '收银机里'); lower(cv, ease(lin(t, m2 + 0.15, m2 + 0.45)), '少了最要紧的一条'); return
    bgshot(cv, t, 'bk_disp', m3, t1, 0.24); a = ease(lin(t, m3, m3 + 0.25)); k2 = ease(lin(t, WT('g2', '不记空手') - 0.1, WT('g2', '不记空手') + 0.3)); xs, y = P((290, 790), (560, 1360)), P(430, 270)
    icon(cv, 'shopping_bag', xs[0] + P(80, 90), y + 60, P(90, 96), GOLD, a); icon(cv, 'person', xs[0] - P(40, 40), y, P(200, 210), WHITE, a); receipt(cv, xs[0], y + P(180, 170), P(300, 320), P(320, 290), a, eout(lin(t, m3 + 0.2, m3 + 0.9))); label(cv, '买到的人：记下了', xs[0], y + P(580, 530), P(46, 50), GRN, a, 'sans_black')
    icon(cv, 'person', xs[1], y, P(200, 210), mix(WHITE, MUTE, 0.5), a * k2); L = layer(); w, h = P(300, 320), P(320, 290); x0, y0 = xs[1] - w / 2, y + P(180, 170)
    for q in range(20):
        u0, u1 = q / 20, (q + 0.55) / 20; per = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)]; line(L, ppos(per, u0), ppos(per, u1), 4)
    stroke_layer(cv, L, MUTE, a * k2 * 0.8); label(cv, '没有记录', xs[1], y0 + h / 2, P(46, 48), MUTE, a * k2, 'sans_black'); label(cv, '空手走的：没记', xs[1], y + P(580, 530), P(46, 50), RED, a * k2, 'sans_black')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g3', '是刚好') - 0.12, WT('g3', '有学者') - 0.12, WT('g3', '所以，老板') - 0.12, WT('g3', '几点卖光') - 0.12
    if m2 <= t < WT('g3', '东西一') - 0.12: cut(cv, t, [(m2, 'bk_slice', {})], WT('g3', '东西一') - 0.12); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)), '有学者研究过一家面包店', 'arXiv 1502.04243', size=P(64, 80)); return
    if t < m3:
        s0 = t0 if t < m2 else WT('g3', '东西一') - 0.12; bgshot(cv, t, 'bk_disp', s0, m3, 0.2); a = ease(lin(t, s0, s0 + 0.25)); yb, h50 = P(1090, 740), P(480, 390); xs = [P(200 + i * 170, 480 + i * 240) for i in range(5)]; bw = P(112, 150); v = [42, 38, 47, 50, 50]; D = ['周二', '周三', '周四', '周五', '昨天']; ex = [0, 0, 0, 13, 17]; k = ease(lin(t, m1 + 0.1, m1 + 0.8)) if t < m2 else 1; ln = yb - h50
        label(cv, '每天卖出几个', CX, P(310, 176), P(54, 54), WHITE, a, 'sans_black'); L = layer(); line(L, (xs[0] - bw, yb), (xs[-1] + bw, yb), 5); stroke_layer(cv, L, LINE, a)
        for i, x in enumerate(xs):
            u = eout(lin(t, s0 + i * 0.08, s0 + 0.6 + i * 0.08)) if t < m2 else 1; h = h50 * v[i] / 50 * u; L = layer(); rect(L, x - bw / 2, yb - h, x + bw / 2, yb, r=8); fill(cv, L, GOLD if i == 4 else (0.62, 0.50, 0.34), a); label(cv, D[i], x, yb + 44, P(36, 38), WHITE if i == 4 else MUTE, a, 'sans_black'); label(cv, str(v[i]), x, yb - h + P(40, 42), P(44, 48), INK, a * lin(u, 0.7, 1), 'sans_black', shadow=0)
            if ex[i]:
                H2 = h50 * ex[i] / 50; per = [(x - bw / 2 + 2, ln - 6), (x - bw / 2 + 2, ln - 6 - H2), (x + bw / 2 - 2, ln - 6 - H2), (x + bw / 2 - 2, ln - 6)]; path(cv, per, RED, a * k, 1, 4, 0.4, 10); label(cv, '？', x, ln - 6 - H2 / 2, P(54, 58), RED, a * k, 'sans_black')
        label(cv, '烤了 50，卖了 50：还是有人没买到？' if t < m2 else '一卖光，记录就看不出真实需求', CX, P(1216, 852), P(54, 52), WHITE if t < m2 else GOLD, a * k, 'sans_black'); source(cv, '数字为举例', a); return
    bgshot(cv, t, 'note', m3, t1, 0.22); a = ease(lin(t, m3, m3 + 0.25)); x0, y0, x1, y1 = P((110, 290, 970, 1090), (480, 150, 1440, 730)); card(cv, x0, y0, x1, y1, (0.97, 0.95, 0.88), a, None, r=14); L = layer(); lh = (y1 - y0 - 130) / 4
    for i in range(5): line(L, (x0 + 40, y0 + 118 + i * lh), (x1 - 40, y0 + 118 + i * lh), 2)
    g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.66, 0.70, 0.78), a * 0.8); _e.GMASK = g_; label(cv, '今天的小本子', x0 + 44, y0 + 62, P(46, 44), INKD, a, 'sans_black', 'l', shadow=0)
    for i, (s, ts, c) in enumerate((('烤了 50 个', m3 + 0.2, INKD), ('卖了 50 个', m3 + 0.4, INKD), ('下午 4 点卖光', m4, (0.74, 0.20, 0.16)), ('后来还有 6 个人来问', WT('g3', '后来还有') - 0.1, (0.74, 0.20, 0.16)))): label(cv, s, x0 + 54, y0 + 118 + (i + 0.5) * lh, P(56, 54), c, a * ease(lin(t, ts, ts + 0.35)), 'serif_semi', 'l', shadow=0)
    k = reveal(t, 'g3', '就是答案'); label(cv, '这一笔，就是答案', CX, P(1210, 820), P(68, 66), GOLD, a * k, 'sans_black'); source(cv, '数字为举例', a)


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g4', '记上一年') - 0.12, WT('g4', '再记几年') - 0.12, WT('g4', '可要是') - 0.12, WT('g4', '又要重新') - 0.12
    if t < m1: bgshot(cv, t, 'cal', t0, m1, 0.16); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 1, P(80, 420), P(560, 370), P(1000, 1500), P(760, 540), a, 1.0, P(60, 66)); return
    bgshot(cv, t, 'cal', m1, t1, 0.13); a = ease(lin(t, m1, m1 + 0.25)); x0, y0, x1, y1 = P((110, 440, 990, 1040), (260, 230, 1660, 720)); L = layer(); line(L, (x0, y0), (x0, y1), 4); line(L, (x0, y1), (x1, y1), 4); stroke_layer(cv, L, LINE, a); label(cv, '猜得有多准', x0 + 4, y0 - 44, P(36, 36), MUTE, a, 'sans_bold', 'l'); X = lambda u: x0 + (x1 - x0) * u; Y = lambda v: y1 - (y1 - y0) * v
    f1 = lambda u: 0.10 + 0.74 * (1 - math.exp(-u * 13)) + 0.05 * u; us = np.linspace(0, 0.66, 60); p1 = [(X(u), Y(f1(u))) for u in us]; k = 0.36 * ease(lin(t, m1 + 0.1, WT('g4', '大致就') + 0.4)) + 0.64 * ease(lin(t, m2, m3 - 0.3)); path(cv, p1, GOLD, a, k, 9, 0.8); u2 = np.linspace(0, 0.32, 40); p2 = [(X(0.66), Y(f1(0.66))), (X(0.675), Y(0.30))] + [(X(0.675 + u), Y(0.30 + 0.52 * (1 - math.exp(-u * 12)))) for u in u2]; dp = plen(p2); drop = dp[1] / dp[-1]; k2 = drop * ease(lin(t, m3 + 0.6, m3 + 1.0)) + (1 - drop) * ease(lin(t, m4, m4 + 1.4)); path(cv, p2, SKY, a, k2, 9, 0.8)
    for i in range(4): xx = X(0.02 + i * 0.213); label(cv, '第 %d 年' % (i + 1), xx + P(80, 130), y1 + 42, P(34, 34), MUTE, a * (1 if i < 3 else 1), 'sans_bold') if i < 4 else None
    kk = ease(lin(t, m3, m3 + 0.35)); xs_ = X(0.675); L = layer(); [line(L, (xs_, y0 + q * 30), (xs_, y0 + q * 30 + 16), 3) for q in range(int((y1 - y0) / 30))]; g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, SKY, a * kk * 0.7); _e.GMASK = g_; icon(cv, 'school', xs_, y0 - P(70, 62), P(92, 86), SKY, a * kk, 0.3)
    q = seq(t, [m2 + 0.1, m3 + 0.1], 0.34); yk = P(1190, 830); label(cv, '一年：周末、冬夏，大致清楚了', CX, yk, P(56, 54), WHITE, a * q[0], 'sans_black') if q[0] > 0.003 else None; label(cv, '再记几年：也准不了多少了', CX, yk, P(56, 54), WHITE, q[1], 'sans_black'); label(cv, '旁边开了新学校：又要重新记', CX, yk, P(56, 54), SKY, q[2], 'sans_black'); source(cv, '曲线为示意', a)


def s_g5(cv, t, t0, t1):
    m1, m2 = WT('g5', '客人更爱') - 0.12, WT('g5', '你看，一家') - 0.12
    if t < m2: cut(cv, t, [(t0, 'bk_split', {}), (m1, 'bk_shop', dict(off=5.0))], m2); lower(cv, ease(lin(t, t0 + 0.25, t0 + 0.5)) if t < m1 else fade(t, m1, m2, 0.25, 0.1), '更新鲜，扔得更少' if t < m1 else '客人更爱来'); return
    bgshot(cv, t, 'bk_oven', m2, t1, 0.24); a = ease(lin(t, m2, m2 + 0.25)); x, y, R = P(CX, CX), P(600, 440), P(240, 250); global RL; old = RL; RL = [('客人来买', 'person'), ('记下需求', 'forum'), ('烤得更准', 'bakery_dining'), ('客人更多', 'groups')]; ring(cv, x, y, R, 0.55 * (t - m2), a, 1.0, col=mix(CRO, (0.36, 0.66, 1.0), 0.35)); rlabels(cv, x, y, R, 1, a, P(46, 50)); RL = old; icon(cv, 'storefront', x, y, R * 0.8, WHITE, a, 0.3); label(cv, '一个小小的飞轮', CX, P(1070, 826), P(72, 64), GOLD, a * reveal(t, 'g5', '一个小小'), 'sans_black')


def s_g6(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g6', '对面新开') - 0.12, WT('g6', '而客人过') - 0.12, WT('g6', '两条路') - 0.1, WT('g6', '所以这个') - 0.12
    if t < m1: bgshot(cv, t, 'bake_sz', t0, m1, 0.22); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 2, P(80, 420), P(560, 370), P(1000, 1500), P(760, 540), a, 1.0, P(60, 66)); return
    if t < m1 + 2.0: cut(cv, t, [(m1, 'bake_sz', dict(z=(1.02, 1.08)))], m1 + 2.0); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), '对面，新开了一家'); return
    s0 = m1 + 2.0
    if t < m4:
        im = road(W, H, 0, 0, P(0.15, 0.10)) if VERT else road(W, H, 0, 0, 0.11); cv[:] = im * 0.55; a = ease(lin(t, s0, s0 + 0.25)); cv *= a; y, xs, R = P(620, 456), P((250, 830), (500, 1420)), P(170, 196); ky = lin(t, s0, m2); c2 = (0.62, 0.72, 0.95)
        L = layer(); [rect(L, xs[0] + R * 1.3 + 40, y + P(240, 250) - 80 + q * 34, xs[1] - R * 1.3 - 40, y + P(240, 250) - 62 + q * 34) for q in range(0)]; 
        for x, k, c, s, l_ in ((xs[0], 1, CRO, '你的店', 1.0), (xs[1], 1, c2, '对面的店', 0.1 + 0.9 * ky)): _shade(cv, x - R, y - R, x + R, y + R + 120, 0.6 * a); ring(cv, x, y, R, (0.5 * (t - s0)) if x == xs[0] else 0.5 * (t - s0) * ky, a, l_, (1, 1, 1, 1), col=c); icon(cv, 'storefront', x, y, R * 0.8, WHITE, a); label(cv, s, x, y + R + P(70, 64), P(50, 52), WHITE, a, 'sans_black')
        for i in range(5):
            u = ease(lin(t, m2 + 0.2 + i * 0.35, m2 + 1.6 + i * 0.35)); yy = y + P(420, 350); xa, xb = xs[0] + (i - 2) * P(54, 64), xs[1] + (i - 2) * P(54, 64); icon(cv, 'person', xa + (xb - xa) * u, yy - 30 * math.sin(math.pi * u), P(76, 80), WHITE, a * ease(lin(t, m2 - 0.1, m2 + 0.2)))
        k1, k2 = ease(lin(t, WT('g6', '也能摸清') - 0.1, WT('g6', '也能摸清') + 0.3)), ease(lin(t, WT('g6', '就能换一家') - 0.1, WT('g6', '就能换一家') + 0.3)); yk = P(1170, 876)
        if VERT: label(cv, '① 自己做出来：走得通', CX, 1180, 50, TEAL, a * k1, 'sans_black'); label(cv, '② 客户换一家：走得通', CX, 1264, 50, VIO, a * k2, 'sans_black')
        else: _shade(cv, 260, 180, 1660, 230, 0.6 * a); label(cv, '① 自己做出来：走得通', 500, 176, 48, TEAL, a * k1, 'sans_black'); label(cv, '② 客户换一家：走得通', 1420, 176, 48, VIO, a * k2, 'sans_black')
        return
    cut(cv, t, [(m4, 'bk_dough', {}), (WT('g6', '却挡不住') - 0.1, 'bake_max', dict(z=(1.02, 1.08)))], t1); k = WT('g6', '却挡不住') - 0.1; lower(cv, fade(t, m4 + 0.15, k, 0.3, 0.12), '能让老板多赚点钱'); lower(cv, ease(lin(t, k + 0.12, k + 0.4)), '却挡不住别人来开店')


def s_g7(cv, t, t0, t1):
    m1, m2 = WT('g7', '如果你也') - 0.12, WT('g7', '客人想要') - 0.12
    if m1 <= t < m2: cut(cv, t, [(m1, 'diary', dict(off=5.0))], m2); lower(cv, ease(lin(t, m1 + 0.2, m1 + 0.5)), '今天就可以，多记一样东西', size=P(66, 80)); return
    if t >= m2: bgshot(cv, t, 'diary', m2, t1, 0.24, off=8.0); a = ease(lin(t, m2, m2 + 0.25)); big(cv, '客人想要，', CX, P(560, 340), P(120, 128), a, WHITE); big(cv, '你却没有的，', CX, P(730, 510), P(120, 128), a * reveal(t, 'g7', '你却没有的'), WHITE); big(cv, '是什么？', CX, P(900, 680), P(120, 128), a * reveal(t, 'g7', '是什么'), GOLD, GOLDG); return
    mg = WT('g7', '让你变好') - 0.15
    if t < mg: cut(cv, t, [(t0, 'bake_ym', dict(z=(1.02, 1.07)))], mg); return
    bgshot(cv, t, 'bake_ym', t0, m1, 0.24); a = ease(lin(t, mg, mg + 0.25)); bx = [P((90, 300, 990, 690), (160, 220, 920, 720)), P((90, 760, 990, 1150), (1000, 220, 1760, 720))]
    for (x0, y0, x1, y1), s1, s2, c, w, ic in ((bx[0], '让你变好', '的数据', GOLD, '让你变好', 'trending_up'), (bx[1], '让别人追不上', '的数据', TEAL, '和让别人', 'shield')): k = a * reveal(t, 'g7', w); xc = (x0 + x1) / 2; card(cv, x0, y0, x1, y1, mix(c, INK, 0.86), 0.95 * k, c, r=26, w=3, glow=0.4); icon(cv, ic, xc, y0 + P(100, 140), P(110, 130), c, k); label(cv, s1, xc, y0 + P(224, 290), P(72, 74), WHITE, k, 'sans_black'); label(cv, s2, xc, y0 + P(316, 390), P(52, 54), MUTE, k, 'sans_black')
    label(cv, '是两回事', CX, P(1245, 820), P(70, 68), WHITE, a * reveal(t, 'g7', '是两回事'), 'sans_black')


# ───────────────── 07 飞轮也会停 ─────────────────
FN = [('源头被人关上', 'water_drop'), ('法院要求分出来', 'gavel'), ('大家换了用法', 'smartphone')]
def s_f1(cv, t, t0, t1):
    deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); m = WT('f1', '常见的') - 0.12; p, q = xfade(t, m + 0.1, 0.36); spin = 0.9 * (t - t0) - 0.10 * (t - t0) ** 2
    if p > 0.003: u = lin(t, t0, m); ring(cv, CX, P(640, 440), P(270, 260), spin, a * p, 1 - 0.8 * u); label(cv, '飞轮，也会停下来', CX, P(1060, 810), P(72, 70), WHITE, a * p, 'sans_black')
    if q > 0.003:
        for i, (s, ic) in enumerate(FN): k = q * ease(lin(t, m + 0.1 + i * 0.22, m + 0.4 + i * 0.22)); x0, y0, x1, y1 = P((90, 330 + i * 270, 990, 560 + i * 270), (150 + i * 560, 260, 650 + i * 560, 660)); card(cv, x0, y0, x1, y1, mix(RED, INK, 0.88), 0.95 * k, mix(RED, LINE, 0.4), r=24, glow=0.3); xc = (x0 + x1) / 2; icon(cv, ic, *P((x0 + 110, (y0 + y1) / 2), (xc, y0 + 140)), P(110, 130), WHITE, k); label(cv, s, *P((x0 + 200, (y0 + y1) / 2), (xc, y0 + 300)), P(62, 54), WHITE, k, 'sans_black', P('l', 'c'))


def s_f2(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('f2', '脸书的') - 0.12, WT('f2', '广告投得准') - 0.12, WT('f2', '二零二一') - 0.12, WT('f2', '一个应用想') - 0.12
    if t < m1: cut(cv, t, [(t0, 'faucet_hand', dict(off=7.2))], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '源头，被人关上了', '第一种'); return
    if t < m2: cut(cv, t, [(m1, 'meta1', dict(z=P((1.45, 1.6), (1.8, 2.0))))], m2); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), 'Meta：靠广告赚钱', '脸书的母公司'); return
    if t < m3:
        bgshot(cv, t, 'ph_cafe', m2, m3, 0.2); a = ease(lin(t, m2, m2 + 0.25)); xs = P((170, 416, 664, 910), (330, 330, 330, 330)); ics = [('shopping_cart', '购物'), ('sports_esports', '游戏'), ('directions_run', '运动'), ('newspaper', '新闻')]; tx, ty = P(CX, 1400), P(950, 440)
        for i, (ic, s) in enumerate(ics): x, y = P(xs[i], 190 + 0 * i + 160), P(400, 200 + i * 165); tile(cv, x, y, P(76, 56), ic, (0.30, 0.42, 0.62), a, 1.0, s, 32) if VERT else (tile(cv, x, y, 56, ic, (0.30, 0.42, 0.62), a, 1.0), label(cv, s, x + 90, y, 38, WHITE, a, 'sans_black', 'l')); A, B = P(((x, y + 160), (tx + (x - tx) * 0.25, ty - 140)), ((x + 220, y), (tx - 190, ty + (y - ty) * 0.3))); path(cv, [A, B], LINE, a, ease(lin(t, m2 + 0.3, m2 + 0.9)), 4, 0); flow(cv, [A, B], t + i * 0.3, GOLD_HI, a * ease(lin(t, m2 + 0.8, m2 + 1.1)), 4, 0.5)
        ring(cv, tx, ty, P(120, 150), 0.5 * t, a, 1.0); label(cv, '广告', tx, ty, P(56, 64), WHITE, a, 'sans_black'); label(cv, '你在别的应用里做了什么', CX, P(1200, 820), P(58, 56), WHITE, a * reveal(t, 'f2', '知道你在别的'), 'sans_black'); return
    if t < m4: cut(cv, t, [(m3, 'watch_ip', dict(z=P((1.02, 1.08), (1.1, 1.18))))], m4); lower(cv, ease(lin(t, m3 + 0.15, m3 + 0.45)), '苹果改了规则', '2021 年'); return
    bgshot(cv, t, 'ph_blue', m4, t1, 0.26); a = ease(lin(t, m4, m4 + 0.25)); s, k = pop(t, m4 + 0.05); w, h = P(760, 760), P(620, 560); x0, y0 = CX - w / 2, P(420, 200); card(cv, x0, y0, x0 + w, y0 + h, PAPER, k, None, r=44); label(cv, '允许“某个应用”跟踪', CX, y0 + P(110, 100), P(54, 54), INKD, k, 'sans_black', shadow=0); label(cv, '你在其他应用里的活动吗？', CX, y0 + P(188, 176), P(54, 54), INKD, k, 'sans_black', shadow=0); tap = ease(lin(t, WT('f2', '同不同意') - 0.1, WT('f2', '同不同意') + 0.3))
    for i, (s_, c) in enumerate((('要求应用不跟踪', (0.16, 0.42, 0.86)), ('允许', (0.16, 0.42, 0.86)))): yy = y0 + P(290 + i * 140, 262 + i * 124); hh = P(112, 100); card(cv, x0 + 40, yy, x0 + w - 40, yy + hh, mix((0.86, 0.88, 0.92), (0.62, 0.76, 0.98), tap * (i == 0)), k, None, r=24); label(cv, s_, CX, yy + hh / 2, P(48, 46), c, k, 'sans_black', shadow=0)
    label(cv, '自绘示意', CX, y0 + h - P(28, 28), 24, (0.45, 0.48, 0.55), k, 'sans_med', shadow=0); label(cv, '先问你，同不同意', CX, P(1190, 832), P(64, 62), WHITE, a * reveal(t, 'f2', '要先问你'), 'sans_black')


def s_f3(cv, t, t0, t1):
    m1 = WT('f3', '数据是它在用') - 0.12
    if t >= m1: cut(cv, t, [(m1, 'faucet_run', dict(off=6.0)), (WT('f3', '水龙头却') - 0.1, 'faucet_off', dict(off=11.2))], t1); lower(cv, ease(lin(t, WT('f3', '水龙头却') + 0.05, WT('f3', '水龙头却') + 0.35)), '水龙头，在别人手里'); return
    mm = WT('f3', '苹果的改动') - 0.12
    if t < mm: cut(cv, t, [(t0, 'meta1', dict(z=P((1.05, 1.0), (1.3, 1.2)), c0=P((0.78, 0.6), (0.80, 0.66))))], mm); lower(cv, ease(lin(t, t0 + 0.25, t0 + 0.55)), '改动，值多少钱？', '2022 年初'); return
    bgshot(cv, t, 'meta1', t0, m1, 0.20); a = ease(lin(t, mm, mm + 0.25)); label(cv, 'Meta 估计：2022 年少收入', CX, P(520, 320), P(58, 62), WHITE, a * reveal(t, 'f3', '苹果的改动'), 'sans_black'); num(cv, CX, P(740, 500), '100', '亿美元', reveal(t, 'f3', '大约一百亿', 0.35), P(230, 250), P(80, 88), grad=REDG, col=RED, pre='约'); source(cv, 'Meta 财务负责人，2022 年 2 月业绩电话会', a)


def s_f4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = WT('f4', '谷歌十三') - 0.12, WT('f4', '美国法院') - 0.12, WT('f4', '二零二五') - 0.12, WT('f4', '谷歌不服') - 0.12, WT('f4', '必应要攒') - 0.1
    if t < m1: cut(cv, t, [(t0, 'judge', dict(off=2.0))], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '法院要求你分出来', '第二种'); return
    if t < m2:
        bgshot(cv, t, 'sv_rack', m1, m2, 0.16); a = ease(lin(t, m1, m1 + 0.25)); label(cv, '攒下同样多的用户数据', CX, P(330, 200), P(58, 60), WHITE, a, 'sans_black'); x0, L_ = P(90, 220), P(900, 1480); ys = P((620, 920), (400, 620)); wg = L_ * 13 / (17.5 * 12); u1, u2 = eout(lin(t, m1 + 0.2, m1 + 0.7)), ease(lin(t, m5, m5 + 1.3)); h = P(92, 84)
        for y, w, c, s, v, k in ((ys[0], wg * u1, GOLD, '谷歌', '13 个月', a), (ys[1], L_ * u2, (0.36, 0.72, 0.92), '必应', '17 年以上', a * ease(lin(t, m5 - 0.1, m5 + 0.2)))): L = layer(); rect(L, x0, y, x0 + max(6, w), y + h, r=8); fill(cv, L, c, k); label(cv, s, x0 - 12, y - 48, P(46, 46), c, k, 'sans_black', 'l'); label(cv, v, x0 + P(130, 130), y - 50, P(56, 56), WHITE, k, 'sans_black', 'l')
        source(cv, '美国诉谷歌案判决书第 96 段', a); return
    if t < m3: cut(cv, t, [(m2, 'court1', dict(z=(1.02, 1.1)))], m3); lower(cv, ease(lin(t, WT('f4', '违法维持') - 0.2, WT('f4', '违法维持') + 0.1)), '认定：违法维持垄断', '2024 年 · 美国法院', size=P(70, 84)); return
    if t >= m4: cut(cv, t, [(m4, 'g_bay' if not VERT else 'g_sign', dict(z=(1.02, 1.08)))], t1); lower(cv, ease(lin(t, m4 + 0.12, m4 + 0.4)), '谷歌不服，已经上诉'); return
    deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); u = ease(lin(t, WT('f4', '把一部分') - 0.1, WT('f4', '提供给') + 0.4)); A = P((CX, 510), (560, 430)); B = [P((230 + i * 310, 1020), (1360, 210 + i * 220)) for i in range(3)]; ring(cv, *A, P(200, 230), 0.4 * t, a, 1.0 - 0.3 * u, col=GOLD); label(cv, '谷歌', *A, P(64, 68), WHITE, a, 'sans_black')
    for i, q in enumerate(B): S0, S1 = P(((A[0] + (q[0] - A[0]) * 0.35, 740), (q[0], q[1] - 112)), ((A[0] + 262, A[1] + (q[1] - A[1]) * 0.35), (q[0] - 116, q[1]))); path(cv, [S0, S1], LINE, a, u, 4, 0); flow(cv, [S0, S1], t + i * 0.21, GOLD_HI, a * (u > 0.95), 5, 0.5, 8); ring(cv, *q, P(76, 78), 0.45 * t, a, 0.15 + 0.75 * u, w=8, col=(0.62, 0.72, 0.95), head=False); label(cv, '对手', *q, P(38, 38), WHITE, a, 'sans_black')
    if VERT: label(cv, '一部分搜索索引和用户数据', CX, 1200, 56, WHITE, a * u, 'sans_black'); label(cv, '提供给符合条件的对手 · 2025 年', CX, 1284, 40, MUTE, a * u, 'sans_bold')
    else: label(cv, '一部分搜索索引和用户数据，提供给符合条件的对手', CX, 830, 52, WHITE, a * u, 'sans_black')


def s_f5(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('f5', '以前找答案') - 0.12, WT('f5', '现在，很多人') - 0.12, WT('f5', '判决书里') - 0.12, WT('f5', '用法一换') - 0.12
    if t < m1: cut(cv, t, [(t0, 'nyc', {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '大家换了一种用法', '第三种'); return
    if t < m3:
        bgshot(cv, t, 'ph_silh', m1, m3, 0.18); a = ease(lin(t, m1, m1 + 0.25)); p, q = xfade(t, m2 + 0.1, 0.4); x0, y0, x1, y1 = P((110, 250, 970, 1100), (480, 150, 1440, 740)); label(cv, '自绘示意', x1 - 20, y1 + 28, 24, MUTE, a, 'sans_med', 'r', shadow=0)
        if p > 0.003: results(cv, x0, y0, x1, y1, a * p, rows=P(5, 4)); label(cv, '以前：在一页链接里挑', CX, P(1200, 832), P(58, 56), WHITE, a * p, 'sans_black')
        if q > 0.003: card(cv, x0, y0, x1, y1, (0.085, 0.095, 0.125), q, LINE, r=26, glow=0.1); bubble(cv, x0 + P(300, 380), y0 + 40, x1 - 36, y0 + 144, '牛角包怎么做？', q, True, P(48, 48)); k = ease(lin(t, m2 + 0.6, m2 + 0.9)) * q; bubble(cv, x0 + 36, y0 + P(200, 184), x1 - P(120, 220), y0 + P(620, 520), '', k); [label(cv, s, x0 + 74, y0 + P(262 + i * 98, 240 + i * 78), P(46, 46), WHITE, k * ease(lin(t, m2 + 0.7 + i * 0.25, m2 + 1.0 + i * 0.25)), 'sans_bold', 'l', shadow=0) for i, s in enumerate(('① 和面，冷藏松弛', '② 裹入黄油，折叠', '③ 切三角，卷起来', '④ 发酵，再烤'))]; label(cv, '现在：直接问 AI', CX, P(1200, 832), P(58, 56), GOLD, q, 'sans_black')
        return
    if t < m4:
        bgshot(cv, t, 'court2', m3, m4, 0.2); a = ease(lin(t, m3, m3 + 0.25)); label(cv, '谷歌当时较新的几个大语言模型', CX, P(400, 240), P(54, 58), WHITE, a, 'sans_black'); N_ = ['LaMDA', 'PaLM', 'PaLM 2']
        for i, s in enumerate(N_): x, y = P(CX, 460 + i * 500), P(560 + i * 150, 420); w, h = P(520, 420), P(116, 130); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(SKY, INK, 0.84), 0.95 * a, SKY, r=h / 2, glow=0.3); label(cv, s, x, y, P(60, 62), WHITE, a, 'sans_black')
        k = reveal(t, 'f5', '并没有用到'); label(cv, '开发时，没有用到用户数据', CX, P(1070, 620), P(62, 66), GOLD, a * k, 'sans_black'); source(cv, '判决书第 100 段：“These systems were not built with user data.”', a); return
    deep(cv, t); a = ease(lin(t, m4, m4 + 0.25)); u = ease(lin(t, m4 + 0.2, t1 - 0.4)); xs, y, R = P((290, 790), (560, 1360)), P(560, 400), P(170, 200); ring(cv, xs[0], y, R, 0.5 * m4 + 0.18 * (1 - (1 - min(1, (t - m4) / 3)) ** 2), a, 1 - 0.85 * u, col=(0.62, 0.68, 0.80)); ring(cv, xs[1], y, R, 0.5 * t, a, 0.3 + 0.7 * u); label(cv, '老用法', xs[0], y, P(54, 58), MUTE, a, 'sans_black'); label(cv, '新用法', xs[1], y, P(54, 58), WHITE, a, 'sans_black')
    for i in range(16): r_, c = divmod(i, 8); q = ease(clamp(u * 2.2 - i * 0.075)); xa, xb = xs[0] + (c - 3.5) * P(46, 54), xs[1] + (c - 3.5) * P(46, 54); yy = y + R + P(90, 80) + r_ * P(62, 66); icon(cv, 'person', xa + (xb - xa) * q, yy, P(52, 56), mix(MUTE, SKY, q), a)
    label(cv, '老数据还值多少，要重新算', CX, P(1090, 824), P(62, 62), GOLD, a * reveal(t, 'f5', '老数据还值'), 'sans_black')


# ───────────────── 08 验证清单 ─────────────────
def s_v1(cv, t, t0, t1):
    m = WT('v1', '先别急') - 0.12; mq = WT('v1', '问它三个') - 0.1
    if t < mq: cut(cv, t, [(t0, 'of_busy', {}), (m, 'think', {})], mq); lower(cv, ease(lin(t, WT('v1', '我们有海量') - 0.1, WT('v1', '我们有海量') + 0.2)), '“我们有海量数据”' if t < m else '先别急着点头', size=P(76, 90)); return
    bgshot(cv, t, 'of_busy', mq, t1, 0.10); a = ease(lin(t, mq, mq + 0.3)); IT = [('产品做错了，谁来告诉它？', '多久能知道？', 'v2', '第一'), ('把数据砍掉一半，', '产品会变差多少？', 'v3', '第二'), ('不用它的数据，别人能不能做得一样好？', '客户想换一家，难不难？', 'v4', '第三')]; RK = [('源头在不在自己手里？', '数据的源头'), ('法院会不会让它分出去？', '法院会不会'), ('用户会不会换一种用法？', '用户会不会')]
    label(cv, '三问，三险', P(CX, CX), P(212, 146), P(56, 54), GOLD, a, 'sans_black')
    if VERT: B = [(60, 280 + i * 206, 1020, 466 + i * 206) for i in range(3)]; RB = [(60, 972 + i * 116, 1020, 1072 + i * 116) for i in range(3)]
    else: B = [(120, 210 + i * 212, 1090, 402 + i * 212) for i in range(3)]; RB = [(1130, 270 + i * 194, 1800, 446 + i * 194) for i in range(3)]
    for i, (s1, s2, lid, w) in enumerate(IT):
        k = ease(lin(t, WT(lid, w) - 0.15, WT(lid, w) + 0.25)); x0, y0, x1, y1 = B[i]; c = QCOL[i]; on = k; card(cv, x0, y0, x1, y1, mix(mix(LINE, c, on), INK, 0.86), 0.95 * a, mix(LINE, c, on), r=20, w=3, glow=0.4 * on); L = layer(); circle(L, (x0 + 66, (y0 + y1) / 2), 36, fill=True); fill(cv, L, mix(LINE, c, on), a); label(cv, str(i + 1), x0 + 66, (y0 + y1) / 2 - 1, 46, INK, a, 'sans_black', shadow=0); sz = P(42, 42)
        label(cv, s1, x0 + 126 - 14, y0 + P(62, 64), sz, WHITE, a * k, 'sans_black', 'l'); k2 = {0: reveal(t, 'v2', '多久能'), 1: reveal(t, 'v3', '产品会变差'), 2: reveal(t, 'v4', '客户想换')}[i]; label(cv, s2, x0 + 126 - 14, y0 + P(126, 130), sz, WHITE if i else (0.86, 0.88, 0.92), a * k * k2, 'sans_black', 'l')
    if VERT: kr = ease(lin(t, WT('v5', '再看三个') - 0.1, WT('v5', '再看三个') + 0.3)); label(cv, '三个风险', 60 + 12, 928, 38, RED, a * kr, 'sans_black', 'l')
    else: kr = ease(lin(t, WT('v5', '再看三个') - 0.1, WT('v5', '再看三个') + 0.3)); label(cv, '三个风险', 1130 + 8, 236, 40, RED, a * kr, 'sans_black', 'l')
    for i, (s, w) in enumerate(RK): k = reveal(t, 'v5', w); x0, y0, x1, y1 = RB[i]; card(cv, x0, y0, x1, y1, mix(mix(LINE, RED, k), INK, 0.88), 0.95 * a, mix(LINE, RED, k), r=20, w=3, glow=0.3 * k); icon(cv, 'warning', x0 + 62, (y0 + y1) / 2, 60, mix(LINE, RED, k), a); label(cv, s, x0 + 118, (y0 + y1) / 2, 42, WHITE, a * k, 'sans_black', 'l')


# ───────────────── 09 答案 ─────────────────
def s_z1(cv, t, t0, t1):
    m1, m2 = WT('z1', '是因为人') - 0.12, WT('z1', '错的后面') - 0.12
    if t < m1: cut(cv, t, [(t0, P('type_v', 'type_code'), {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '搜索，为什么越来越会改错字？', '回到开头的谜题', size=P(58, 78)); return
    deep(cv, t); a = ease(lin(t, m1, m1 + 0.25)); n = 5; ky = ease(lin(t, WT('z1', '常常会自己') - 0.1, WT('z1', '常常会自己') + 0.3))
    for i in range(n):
        y = P(330 + i * 150, 200 + i * 116); k1 = a * ease(lin(t, m1 + i * 0.14, m1 + 0.3 + i * 0.14)); k2 = a * ease(lin(t, WT('z1', '常常会自己') + i * 0.22, WT('z1', '常常会自己') + 0.35 + i * 0.22)); xa, xb = P(275, 600), P(805, 1320); w, h = P(390, 420), P(108, 92); card(cv, xa - w / 2, y - h / 2, xa + w / 2, y + h / 2, (0.14, 0.10, 0.12), 0.95 * k1, (0.62, 0.32, 0.30), r=h / 2, glow=0.2); label(cv, TYPO[i], xa, y, P(52, 48), (0.98, 0.72, 0.68), k1, 'sans_black', shadow=0); garrow(cv, (xa + w / 2 + 20, y), (xb - w / 2 - 20, y), k2, k2, GRN, 6, 20); card(cv, xb - w / 2, y - h / 2, xb + w / 2, y + h / 2, mix(GRN, INK, 0.80), 0.95 * k2, GRN, r=h / 2, glow=0.4); label(cv, '天气预报', xb, y, P(52, 48), WHITE, k2, 'sans_black', shadow=0)
    label(cv, '错的后面，就跟着对的', CX, P(1130, 820), P(68, 64), GOLD, ease(lin(t, m2, m2 + 0.35)), 'sans_black')


def s_z2(cv, t, t0, t1):
    m = WT('z2', '却没有告诉') - 0.12; u = ease(lin(t, m - 0.2, m + 1.6)); s = P(2.0, 1.7) + (P(0.62, 0.62) - P(2.0, 1.7)) * u; a = ease(lin(t, t0, t0 + 0.3)); im = street(W, H, t, s, 99, v=26 + 20 * s, half=P(0.36, 0.34), fx=0.5, fy=P(0.42, 0.45) if VERT else 0.45, turn=not VERT); cv[:] = im * a * 0.9; cv *= 1 - SHADE * 0.8; yk = P(1220, 800); q = xfade(t, m + 0.2, 0.36); _shade(cv, CX - 400, yk - 70, CX + 400, yk + 70, 0.75 * a); label(cv, '它说：我走得很慢', CX, yk, P(64, 62), WHITE, a * q[0] * reveal(t, 'z2', '只告诉'), 'sans_black'); label(cv, '它没说：路上没有车', CX, yk, P(64, 62), GOLD, a * q[1] * reveal(t, 'z2', '路上其实'), 'sans_black'); label(cv, '自绘示意', W - 46, P(1338, 896), 24, (0.7, 0.72, 0.76), a, 'sans_med', 'r')


def s_z3(cv, t, t0, t1):
    deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); m1, m2, m3, m4, m5 = WT('z3', '不一定') - 0.1, WT('z3', '数据只是') - 0.12, WT('z3', '反馈才是') - 0.1, WT('z3', '有了答案') - 0.12, WT('z3', '还要看别人') - 0.15; y, R = P(640, 440), P(290, 270); lit = 0.08 + 0.22 * ease(lin(t, m2, m2 + 0.4)) + 0.3 * ease(lin(t, m3, m3 + 0.4)) + 0.4 * ease(lin(t, m4, m4 + 0.6)); seg2 = ease(lin(t, m3, m3 + 0.5)); ph = 0.24 if t < m3 else 0.24 + 0.32 * (t - m3) + 0.03 * (t - m3) ** 2; o = ease(lin(t, m5, m5 + 1.2))
    ring(cv, CX, y, R, ph, a, lit, (1, seg2, seg2, seg2), w=P(24, 22)); L = layer()
    if o > 0:
        Ro = R + P(92, 80); n = 72; [line(L, pt(CX, y, Ro, i / n), pt(CX, y, Ro, (i + 1) / n), 5) for i in range(int(n * o))]; stroke_layer(cv, L, GOLD, a, glow=0.8)
    q = seq(t, [m1 + 0.05, m2 + 0.1, m3 + 0.1, m4 + 0.1, m5 + 0.1], 0.32); yb = P(1160, 830); S_ = [('越多，就越强？', WHITE), ('不一定', GOLD), ('数据是题目', WHITE), ('反馈是答案', GOLD), ('拿来改进产品', WHITE), ('别人追不上？', GOLD)]; [big(cv, s, CX, y, P(74, 70), a * q[i], c) if len(s) <= 6 else label(cv, s, CX, y, P(62, 60), c, a * q[i], 'sans_black') for i, (s, c) in enumerate(S_)]


def s_z4(cv, t, t0, t1):
    m1, m2, m3 = WT('z4', '别只数') - 0.12, WT('z4', '先看它') - 0.12, WT('z4', '再看这样') - 0.12; deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); two(cv, t, a, y=P(440, 330), R=P(165, 170), lit=0.35 + 0.65 * lin(t, m2, m3), xs=P((290, 790), (600, 1320)), size=P(48, 50)); q = xfade(t, m2 + 0.05, 0.3)
    k0 = ease(lin(t, WT('z4', '同一把') - 0.1, WT('z4', '同一把') + 0.3)); label(cv, '同一把尺子', CX, P(720, 553), P(64, 56), GOLD, a * k0, 'sans_black'); ys = P((880, 1040, 1200), (690, 790, 790))
    IT = [('别只数用户有多少', 'close', MUTE, m1), ('① 数据里，有没有答案？', 'check', GOLD, m2), ('② 这样的数据，别人是不是也有？', 'check', TEAL, m3)]
    for i, (s, ic, c, ts) in enumerate(IT):
        k = a * ease(lin(t, ts, ts + 0.3)); 
        if VERT: w, h = 880, 124; x, yy = CX, 850 + i * 152
        else: w, h = 1000, 92; x, yy = CX, 660 + i * 104 - 6
        card(cv, x - w / 2, yy - h / 2, x + w / 2, yy + h / 2, mix(c, INK, 0.86), 0.95 * k, mix(c, LINE, 0.3), r=h / 2, glow=0.2); label(cv, s, x, yy, P(50, 46), WHITE if i else MUTE, k, 'sans_black')


def s_z5(cv, t, t0, t1):
    deep(cv, t, (0.06, 0.095, 0.17)); a = ease(lin(t, t0, t0 + 0.3)); y, R = P(690, 490), P(445, 402); ring(cv, CX, y, R, 0.4 * (t - t0), a, 0.4 + 0.6 * lin(t, t0, t0 + 3), w=P(24, 20)); cv *= 1 - 0.62 * a * np.exp(-((_fy - y) / P(300, 260)) ** 4)[:, None, None]
    S_ = [('数据能不断换来更好的产品', '数据能', WHITE, P(58, 54), P(-168, -150)), ('别人又绕不开你', '别人又', WHITE, P(58, 54), P(-78, -68)), ('这样的飞轮，', '这样的飞轮', GOLD, P(112, 102), P(58, 48)), ('才是护城河', '才是护城河', GOLD, P(124, 114), P(202, 178))]      # 全部放在圆环里面
    for i, (s, w, c, sz, dy) in enumerate(S_): big(cv, s, CX, y + dy, sz, a * reveal(t, 'z5', w), c, GOLDG if i > 1 else None)
