# 第 14 期分镜 · 第一问、第二问、第三问（由 scenes14.py 载入）
def qopen(cv, t, t0, t1, i, lid, word, bg, extra=None):
    """每一问的题板：实拍虚化垫底 + 一圈光 + 大号数字 + 问题"""
    bgshot(cv, t, bg, t0, t1, 0.22); a = ease(lin(t, t0, t0 + 0.3)); x, y, R = P(CX, 500), P(590, 470), P(250, 262); c = QCOL[i]
    ring(cv, x, y, R, 0.42 * (t - t0), a, 0.55, col=mix(c, (0.36, 0.66, 1.0), 0.25)); s, k = pop(t, t0 + 0.1); big(cv, str(i + 1), x, y - P(10, 10), P(260, 270), k, c, scale=s)
    k = reveal(t, lid, word, 0.4, 0.2); lines = {0: ('有没有', '真实的反馈？'), 1: ('再多一份，', '还有用吗？'), 2: ('别人能不能', '绕开你？')}[i]; xl, yl, sz = P(CX, 1240), P(1000, 398), P(104, 116)
    if VERT: big(cv, lines[0], xl, yl, sz, k); big(cv, lines[1], xl, yl + sz * 1.3, sz, k, c)
    else: big(cv, lines[0], 860, yl, sz, k, anchor='l'); big(cv, lines[1], 860, yl + sz * 1.3, sz, k, c, anchor='l')
    return a


def axisline(cv, x0, x1, y, a, col=LINE, w=5): L = layer(); line(L, (x0, y), (x1, y), w); stroke_layer(cv, L, col, a)


@functools.lru_cache(4)
def _flu(n=60):
    u = np.linspace(0, 1, n); return u, 0.16 + 0.62 * np.exp(-((u - 0.30) / 0.085) ** 2) + 0.70 * np.exp(-((u - 0.80) / 0.075) ** 2) + 0.03 * np.sin(u * 40)


def curve(x0, y0, x1, y1, v, k=1.0): u, _ = _flu(); n = max(2, int(len(u) * k)); return [(x0 + (x1 - x0) * u[i], y1 - (y1 - y0) * v[i]) for i in range(n)]


def grid(cv, x0, y0, x1, y1, a, lab=None, xl=None):
    L = layer()
    for i in range(5): yy = y1 - (y1 - y0) * i / 4; line(L, (x0, yy), (x1, yy), 2)
    g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.20, 0.23, 0.30), a); _e.GMASK = g
    if lab: label(cv, lab, x0 - 9, y0 - 44, 30, MUTE, a, 'sans_bold', 'l')


# ───────────────── 02 第一问 ─────────────────
def s_a1(cv, t, t0, t1): qopen(cv, t, t0, t1, 0, 'a1', '会不会留下', 'ph_silh')


def s_a2(cv, t, t0, t1):
    m1, m2, m3 = WT('a2', '短视频十几秒') - 0.12, WT('a2', '刷上一个') - 0.12, WT('a2', '它要猜的') - 0.12
    if t < m1: cut(cv, t, [(t0, 'ph_bed', {}), (WT('a2', '一部两个') - 0.05, 'cin_aud', dict(z=(1.02, 1.1))), (WT('a2', '很可能') - 0.1, 'cin_scr', {})], m1); kn = WT('a2', '很可能'); label(cv, '还没有人评价', CX, 420, 76, (0.30, 0.32, 0.36), 0.0 if VERT else ease(lin(t, kn + 0.2, kn + 0.6)), 'sans_black', shadow=0); lower(cv, fade(t, WT('a2', '一部两个') + 0.1, P(m1, kn - 0.12), 0.3, 0.2), '一部电影，两个小时', '评价：很可能一条也没有', size=P(68, 80)); return
    if t < m2: cut(cv, t, [(m1, P('ph_woman', 'ph_cafe'), {}), (WT('a2', '马上就是') - 0.6, 'ph_night', {})], m2); k = reveal(t, 'a2', '看完') * (1 - ease(lin(t, m2 - 0.25, m2 - 0.05))); lower(cv, k, '看完，还是划走', '十几秒，一个回答'); return
    bgshot(cv, t, 'ph_bed', m2, t1, 0.18); a = ease(lin(t, m2, m2 + 0.25)); x0, x1 = P(90, 220), P(990, 1700); ya, yb = P(530, 340), P(870, 620); n = int(240 * ease(lin(t, m2 + 0.1, WT('a2', '上百个', end=True) + 0.2)))
    label(cv, '同样是一个小时', CX, P(330, 166), P(60, 58), WHITE, a, 'sans_black'); icon(cv, 'movie', x0 + 26, ya - P(74, 70), P(60, 58), MUTE, a); label(cv, '看电影：还没看完', x0 + 74, ya - P(74, 70), P(44, 42), MUTE, a, 'sans_black', 'l'); axisline(cv, x0, x1, ya, a, w=8)
    icon(cv, 'smartphone', x0 + 26, yb - P(74, 70), P(60, 58), GOLD, a); label(cv, '刷短视频：上百个回答', x0 + 74, yb - P(74, 70), P(44, 42), GOLD, a, 'sans_black', 'l'); L1, L2 = layer(), layer(); rr = np.random.default_rng(5).random(240)
    for i in range(n): xx = x0 + (x1 - x0) * (i + 0.5) / 240; hh_ = P(34, 34); line(L1 if rr[i] < 0.42 else L2, (xx, yb), (xx, yb + hh_ * (1.6 if rr[i] < 0.42 else 1)), P(2, 3))
    stroke_layer(cv, L1, GRN, a, glow=0.7); stroke_layer(cv, L2, (0.92, 0.42, 0.38), a, glow=0.4); kk = a * ease(lin(t, m2 + 0.5, m2 + 0.8)); yk = yb + P(128, 112); label(cv, '长线：看完    短线：划走', x0 - 10, yk, P(32, 30), MUTE, kk, 'sans_bold', 'l')
    k = ease(lin(t, m3, m3 + 0.35)); label(cv, '它要猜的：你爱看什么', CX, P(1100, 806) if VERT else 806, P(56, 54), WHITE, k, 'sans_black') if t >= m3 else None
    k = reveal(t, 'a2', '正好对得上'); label(cv, '这个回答，正好对得上题', CX, 1190, 56, GRN, k, 'sans_black') if VERT else None
    source(cv, '按 15 秒一条估算，一小时约 240 条；TikTok 官方说明：把较长的视频看完，是强信号', a * k)


FQ = ['发烧怎么办', '流感症状', '嗓子疼 咳嗽', '退烧药', '浑身酸痛', '流感会传染吗', '发冷 头疼', '多少度算发烧']
def s_a3(cv, t, t0, t1):
    m1, m2, m3 = WT('a3', '还是谷歌') - 0.1, WT('a3', '用大家的搜索') - 0.12, WT('a3', '道理不难懂') - 0.12
    if t < m1:
        deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); x, y, R = P(CX, CX), P(600, 420), P(250, 235); k = ease(lin(t, WT('a3', '反馈接不上') - 0.1, WT('a3', '反馈接不上') + 0.35)); ring(cv, x, y, R, 0.245 if k > 0.3 else 0.5 * (t - t0), a, 1 - 0.7 * k, (1, 1 - k, 1, 1)); rlabels(cv, x, y, R, 1, a, P(46, 46), cols={1: mix(WHITE, RED, k)})
        label(cv, '反馈接不上，可能跑偏', CX, P(1060, 790), P(64, 60), RED, a * reveal(t, 'a3', '数据再多也'), 'sans_black'); return
    if t < m2: shot(cv, t, 'g_sign', m1, m2, z=(1.02, 1.1)); lower(cv, ease(lin(t, WT('a3', '二零零八') - 0.1, WT('a3', '二零零八') + 0.25)), '谷歌流感趋势', '2008 年推出'); return
    if t >= m3: cut(cv, t, [(m3, 'sick_blanket', dict(z=(1.02, 1.08))), (WT('a3', '常常会先') - 0.1, 'sick_phone', dict(z=(1.02, 1.08)))], t1); lower(cv, ease(lin(t, WT('a3', '常常会先') + 0.1, WT('a3', '常常会先') + 0.4)), '不舒服，先上网查一查', '示意'); return
    bgshot(cv, t, 'sick_phone', m2, m3, 0.14); a = ease(lin(t, m2, m2 + 0.25)); x0, y0, x1, y1 = P((90, 760, 990, 1190), (860, 210, 1780, 790)); grid(cv, x0, y0, x1, y1, a, '估计的流感严重程度（示意）'); u, v = _flu(); path(cv, curve(x0, y0, x1, y1, v), SKY, a, lin(t, m2 + 0.3, m3 - 0.4), 7, 0.9)
    for i, s in enumerate(FQ):
        k = ease(lin(t, m2 + i * 0.10, m2 + 0.3 + i * 0.10)) * a; r_, c = divmod(i, 2); x, y = P(290 + c * 500, 330), P(310 + r_ * 100, 190 + i * 84); chip(cv, s, x, y, k, (0.78, 0.84, 0.94), P(36, 34), (0.09, 0.11, 0.16))
        if not VERT: continue
    if not VERT: S0, S1 = (560, 480), (800, 480); garrow(cv, S0, S1, ease(lin(t, m2 + 0.4, m2 + 0.8)), a, SKY, 7, 24); flow(cv, [S0, S1], t, GOLD_HI, a, 4, 0.9)


def s_a4(cv, t, t0, t1):
    m1, m2, m3 = WT('a4', '可到了') - 0.12, WT('a4', '它估出来') - 0.1, WT('a4', '是美国疾控') - 0.1
    if t < m1:
        deep(cv, t); a = ease(lin(t, t0, t0 + 0.25)); num(cv, CX, P(330, 210), '5000', '万个常用搜索词', a, P(150, 150), P(54, 56)); u = ease(lin(t, WT('a4', '挑出') - 0.1, WT('a4', '最像的一批') + 0.4)); r = np.random.default_rng(7); n = P(620, 760); L, L2 = layer(), layer(); x0, x1, y0, y1 = P((80, 1000, 460, 860), (140, 1780, 330, 600)); tx, ty = CX, P(1080, 740)
        for i in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); sel = i % 14 == 0
            if sel: q = u; x, y = x + (tx + (i // 14 % 11 - 5) * 26 - x) * q, y + (ty + (i // 14 // 11 - 2) * 26 - y) * q; circle(L2, (x, y), 5 + 3 * q, fill=True)
            else: circle(L, (x, y), 4, v=0.75 - 0.5 * u, fill=True)
        g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.44, 0.58, 0.82), a, glow=0.2); stroke_layer(cv, L2, mix((0.44, 0.58, 0.82), GOLD_HI, u), a, glow=0.9 * u); _e.GMASK = g; label(cv, '挑出和流感走势最像的一批', CX, P(1216, 848), P(54, 48), GOLD, a * u, 'sans_black'); return
    if t < m2: cut(cv, t, [(m1, 'cdc1', dict(z=(1.02, 1.1)))], m2); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), '2013 年初', '美国疾控中心（CDC）'); return
    bgshot(cv, t, 'cdc1', m2, t1, 0.18); a = ease(lin(t, m2, m2 + 0.25)); base_ = P(1130, 760); h1 = P(300, 230); xs, bw = P((330, 750), (640, 1280)), P(210, 230); label(cv, '流感样病例的就诊比例', CX, P(290, 172), P(48, 48), WHITE, a, 'sans_black')
    for x, h_, c, nm, ts in ((xs[0], h1, (0.50, 0.60, 0.74), '疾控中心', m2 + 0.15), (xs[1], h1 * 2.12, RED, '谷歌的估计', m2 + 0.35)):
        u = eout(lin(t, ts, ts + 0.9)); L = layer(); rect(L, x - bw / 2, base_ - h_ * u, x + bw / 2, base_, r=10); fill(cv, L, c, a); label(cv, nm, x, base_ + P(56, 46), P(46, 42), WHITE, a, 'sans_black')
    axisline(cv, xs[0] - bw, xs[1] + bw, base_, a); k = reveal(t, 'a4', '两倍还多'); big(cv, '2 倍多', xs[1], base_ - h1 * 1.06, P(66, 72), k, WHITE) if k > 0 else None; source(cv, '《自然》2013 年报道，转引自 Lazer 等，《科学》2014 年；柱高为示意', a)


def s_a5(cv, t, t0, t1):
    bgshot(cv, t, 'sick_nose', t0, t1, 0.16); a = ease(lin(t, t0, t0 + 0.3)); m = t0 + 0.35; mr = WT('a5', '有一百周') - 0.1; e = WT('a5', '估高了', end=True); cols = P(12, 18); rows = 108 // cols; s = P(66, 66); g = P(10, 8); w = cols * s + (cols - 1) * g; x0 = CX - w / 2; y0 = P(430, 250); low = {3, 19, 41, 42, 66, 77, 95, 104}; n1, n2 = 108 * lin(t, m, m + 1.6), 108 * lin(t, mr, max(mr + 0.6, e - 0.2)); A, B, C = layer(), layer(), layer()
    for i in range(108):
        r_, c = divmod(i, cols); x, y = x0 + c * (s + g), y0 + r_ * (s + g); kr = clamp(n2 - i) if i not in low else 0; ka = clamp(n1 - i)
        rect(A, x, y, x + s, y + s, r=9, v=ka * (1 - kr))
        if kr > 0: rect(B, x, y, x + s, y + s, r=9, v=kr)
    fill(cv, A, (0.28, 0.33, 0.42), a); stroke_layer(cv, B, (0.86, 0.26, 0.22), a, glow=0.25); cnt = sum(1 for i in range(108) if i not in low and i < n2)
    ty, by = P(300, 180), P(1210, 780); label(cv, '108 周，一格是一周', CX, ty, P(52, 50), WHITE, a, 'sans_black'); k = ease(lin(t, mr, mr + 0.3)); num(cv, CX, by, '%d' % cnt, '周估高了', k, P(140, 112), grad=REDG, col=RED); source(cv, 'Lazer 等，《科学》2014 年；没变红的 8 格，位置为示意', a)


def s_a6(cv, t, t0, t1):
    m1, m2, m3 = WT('a6', '搜索框只') - 0.12, WT('a6', '也许') - 0.12, WT('a6', '不知道你')
    if t < m1: cut(cv, t, [(t0, 'sick_tea', dict(z=(1.02, 1.08)))], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '为什么会估高？', '原因不止一个'); return
    if t >= m2: cut(cv, t, [(m2, 'news_tab', dict(z=(1.02, 1.08)))], t1); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)), '也许，只是看了条新闻', '同样会去搜', size=P(68, 80)); return
    deep(cv, t); a = ease(lin(t, m1, m1 + 0.25)); y = P(370, 230); x0, x1 = P(140, 560), P(940, 1360); sbar(cv, x0, x1, y, P(124, 116), '流感', a, size=P(56, 54)); k = ease(lin(t, m3 - 0.3, m3 + 0.1)); xs = P((290, 790), (600, 1320)); w, h = P(420, 560), P(430, 370); yt = P(640, 400)
    for x, ic, s, key, c, tt in ((xs[0], 'sick', '真的病了', 'sick_nose', RED, 0), (xs[1], 'news', '只是看了新闻', 'news_tab2', SKY, 0.2)):
        kk = ease(lin(t, m3 - 0.3 + tt, m3 + 0.1 + tt)) * a; garrow(cv, (CX + (x - CX) * 0.42, y + P(84, 76)), (x, yt - 22), kk, kk, LINE, 5, 20); panel(cv, key, t, x - w / 2, yt, x + w / 2, yt + h, kk, m1, t1, c); label(cv, s, x, yt + h + P(58, 50), P(48, 46), c, kk, 'sans_black')


def s_a7(cv, t, t0, t1):
    m1, m2 = WT('a7', '那篇论文') - 0.12, WT('a7', '不断校准') - 0.1
    if t < m1: cut(cv, t, [(t0, 'doc_note', dict(z=(1.02, 1.08))), (WT('a7', '疾控中心') - 0.05, P('cdc2', 'cdc1'), dict(z=(1.10, 1.02))), (WT('a7', '会定期') - 0.1, 'doc_bed', dict(z=(1.02, 1.08)))], m1); lower(cv, ease(lin(t, WT('a7', '疾控中心') + 0.1, WT('a7', '疾控中心') + 0.4)), '疾控中心，定期公布', '更可靠的答案'); return
    bgshot(cv, t, 'cdc1', m1, t1, 0.12); a = ease(lin(t, m1, m1 + 0.25)); x0, y0, x1, y1 = P((90, 430, 990, 1040), (240, 250, 1680, 740)); grid(cv, x0, y0, x1, y1, a); u, v = _flu(); v = v * 0.74; q = ease(lin(t, m2, WT('a7', '改过来', end=True) - 0.2)); hv = v * (1 + 0.42 * (1 - q * 0.86)) + 0.04 * (1 - q)
    fy = np.clip(hv, 0, 1.0); path(cv, curve(x0, y0, x1, y1, v), GRN, a, lin(t, m1, m1 + 0.7), 7, 0.6); path(cv, curve(x0, y0, x1, y1, fy), mix(RED, GOLD, q), a, lin(t, m1, m1 + 0.7), 7, 0.6)
    pts = curve(x0, y0, x1, y1, v); o = curve(x0, y0, x1, y1, fy); L = layer(); kk = ease(lin(t, m2 - 0.3, m2)) * (1 - q)
    for i in range(3, len(pts), 4): arrow(L, (o[i][0], o[i][1] + 8), (o[i][0], o[i][1] + max(12, (pts[i][1] - o[i][1]) * 0.7)), 4, 10)
    g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, WHITE, a * kk * 0.8); _e.GMASK = g
    ly = P(330, 172); chip(cv, '疾控中心的数据', P(290, 560), ly, a, GRN, P(36, 36)); chip(cv, '谷歌的估计', P(770, 960), ly, a, mix(RED, GOLD, q), P(36, 36)); label(cv, '拿来对答案，偏差就能大幅缩小', CX, P(1160, 822), P(54, 52), WHITE, a * ease(lin(t, m2, m2 + 0.35)), 'sans_black'); source(cv, '曲线为示意；依据：Lazer 等，《科学》2014 年', a)


def s_a8(cv, t, t0, t1):
    m1 = WT('a8', '二零一五') - 0.12
    if t >= m1: cut(cv, t, [(m1, 'g_bay' if not VERT else 'g_logo1', dict(z=(1.02, 1.1))), (WT('a8', '改为把') - 0.1, 'doc_note', dict(off=3.0))], t1); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), '不再公开发布', '2015 年 · 谷歌流感趋势'); return
    deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); x, y, R = P(CX, 700), P(580, 440), P(250, 260); u = lin(t, t0, m1); ring(cv, x, y, R, 0.243, a, 0.25, (1, 0.0, 1, 1)); rlabels(cv, x, y, R, 1, a * 0.95, P(44, 44), cols={1: RED}); r = np.random.default_rng(4); L = layer(); n = int(150 * u); px, py = pt(x, y, R, 0.25)
    for i in range(n): q = clamp((u * 150 - i) / 12); rr = (i ** 0.5) * P(8.5, 9.5); an = i * 2.4; fx_, fy_ = px + P(10, 30) + rr * math.cos(an) * 0.95, py - (1 - q) * 160 + rr * math.sin(an) * 0.8; circle(L, (fx_, fy_), 6, v=q, fill=True)
    g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, GOLD_HI, a, glow=0.5); _e.GMASK = g
    k = reveal(t, 'a8', '却没有'); label(cv, '数据越堆越多，答案没有一直拿来对', CX, P(1080, 806), P(52, 52), RED, k, 'sans_black')


def s_a9(cv, t, t0, t1):
    m1, m2, m3 = WT('a9', '地图把') - 0.12, WT('a9', '谷歌幽默') - 0.12, WT('a9', '小拖车嘛') - 0.1
    if t < m1:
        ax0, ay0, aw, ah = P((60, 176, 960, 520), (80, 136, 860, 660)); bx0, by0, bw, bh = P((60, 744, 960, 500), (980, 136, 860, 660)); deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); im = street(aw, ah, t, P(0.72, 0.86), 99, 40, P(0.30, 0.27), fx=0.5, fy=P(0.62, 0.46), turn=VERT); paste(cv, im, ax0, ay0, a, edge=LINE); mp, g = mapwin(bw, bh, P(0.92, 0.95), 1.0, 900, 880, 0.47, spread=6); kb = ease(lin(t, WT('a9', '数据说的') - 0.2, WT('a9', '数据说的') + 0.1)); paste(cv, mp, bx0, by0, a * (0.35 + 0.65 * kb), edge=LINE)
        chip(cv, '真正发生的', ax0 + 24, ay0 + 52, a * reveal(t, 'a9', '真正发生'), GRN, P(38, 38), (0.05, 0.06, 0.08), 'l'); chip(cv, '数据说的', bx0 + 24, by0 + 52, a * kb, RED, P(38, 38), (0.05, 0.06, 0.08), 'l'); label(cv, '不是一回事', CX, P(1308, 860) if VERT else 860, P(60, 60), GOLD, a * reveal(t, 'a9', '不是一回事'), 'sans_black'); return
    if t < m2:
        deep(cv, t); a = ease(lin(t, m1, m1 + 0.25)); w, h = P(900, 780), P(400, 520); xs, ys = P((90, 90), (120, 1020)), P((230, 790), (190, 190)); k2 = ease(lin(t, WT('a9', '当成了') - 0.1, WT('a9', '当成了') + 0.25))
        im = street(w, h, t, P(0.95, 1.0), 99, 36, P(0.40, 0.36), fx=0.5, fy=0.55, turn=True); paste(cv, im, xs[0], ys[0], a, edge=LINE); label(cv, '其实：手机慢慢挪', xs[0] + w / 2, ys[0] + h + P(56, 60), P(48, 48), GRN, a, 'sans_black')
        im = road(h, w, 0, 0, P(0.40, 0.36)); hh_, ww_ = im.shape[:2]
        for i in range(12):
            ln = i % 2; yy = (i // 2) * P(150, 134) + 60 + ln * 40 + 6 * math.sin(t * 0.8 + i); xx = ww_ / 2 + (ln * 2 - 1) * ww_ * P(0.19, 0.17); c = [(0.75, 0.76, 0.78), (0.55, 0.14, 0.13), (0.20, 0.32, 0.52), (0.13, 0.14, 0.16)][i * 7 % 4]; L = pl(im); rect(L, xx - 33, yy - 60, xx + 33, yy + 60, r=16); pfill(im, L, c); L = pl(im); rect(L, xx - 25, yy - 28, xx + 25, yy - 8, r=6); rect(L, xx - 24, yy + 26, xx + 24, yy + 42, r=6); pfill(im, L, (0.07, 0.09, 0.12)); L = pl(im); rect(L, xx - 30, yy + 53, xx - 15, yy + 60, r=2); rect(L, xx + 15, yy + 53, xx + 30, yy + 60, r=2); pfill(im, L, (1.0, 0.22, 0.16))
        paste(cv, np.ascontiguousarray(np.rot90(im, -1)), xs[1], ys[1], a * k2, edge=RED); label(cv, '地图以为：车堵在路上', xs[1] + w / 2, ys[1] + h + P(56, 60), P(48, 48), RED, a * k2, 'sans_black'); return
    if t < WT('a9', '汽车和') - 0.15: shot(cv, t, 'g_mapcar', m2, WT('a9', '汽车和') - 0.15, z=(1.02, 1.08)); return
    m4 = WT('a9', '汽车和') - 0.15; bgshot(cv, t, 'g_mapcar', m4, t1, 0.20); quote(cv, P(56, 280), P(400, 210), P(1024, 1640), ['“汽车和摩托车，我们在一些国家', '已经分得清了……小拖车嘛，', '还没完全搞定。”'], ['“We’ve launched the ability to distinguish between', 'cars and motorcycles in several countries… though', 'we haven’t quite cracked traveling by wagon.”'], '谷歌的回应，9to5Google 2020 年刊载', ease(lin(t, m4, m4 + 0.3)), t, m4 + 0.1, size=P(56, 58), esize=P(38, 40), hl=(1, 2))


def concl(cv, t, t0, i, l1, l2, k1, k2, tint=(0.05, 0.075, 0.135), y=None):
    """每一问的结论：圈合上、光跑起来，两行大字"""
    deep(cv, t, tint); a = ease(lin(t, t0, t0 + 0.3)); y = y or P(690, 490); R = P(420, 390); ring(cv, CX, y, R, 0.5 * (t - t0), a, 0.25 + 0.75 * k2, w=P(18, 16)); cv *= 1 - 0.60 * a * np.exp(-((_fy - y) / P(210, 170)) ** 4)[:, None, None]
    L2 = l2 if isinstance(l2, tuple) else (l2,); n = len(L2); y0 = y - P(66, 72) - (n - 1) * 56
    big(cv, l1, CX, y0, P(84, 92), a * k1, WHITE)
    for j, q in enumerate(L2): big(cv, q, CX, y0 + P(130, 146) + j * 112, P(84, 88), a * k2, QCOL[i])


def s_a10(cv, t, t0, t1): concl(cv, t, t0, 0, '不看数据有多少', ('看做错的时候，', '有没有人告诉它'), reveal(t, 'a10', '看的不是'), reveal(t, 'a10', '而是产品'))


# ───────────────── 03 第二问 ─────────────────
def s_b1(cv, t, t0, t1):
    m = WT('b1', '第二个问题') - 0.1
    if t < m: deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); R = P(250, 245); y = P(590, 440); ring(cv, CX, y, R, 0.55 * (t - t0), a, 1.0); rlabels(cv, CX, y, R, 1, a, P(46, 46)); label(cv, '圈，转起来了', CX, P(1040, 800), P(64, 60), GOLD, a, 'sans_black'); return
    qopen(cv, t, m, t1, 1, 'b1', '再多一份', 'tr_city')


def s_b2(cv, t, t0, t1):
    m1, m2, m3 = WT('b2', '再多一辆') - 0.12, WT('b2', '可一条小路') - 0.12, WT('b2', '来了头几') + 0.95
    if t < m1: cut(cv, t, [(t0, 'tr_city', {}), (WT('b2', '主干道上') + 1.2, 'tr_sun', {})], m1); lower(cv, ease(lin(t, WT('b2', '已经有') - 0.1, WT('b2', '已经有') + 0.25)), '几百辆车，都在报路况'); return
    if m2 <= t < m3: shot(cv, t, 'rd_lone', m2, m3, off=1.95 - (WT('b2', '来了头几') - m2)); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)) * (1 - ease(lin(t, m3 - 1.2, m3 - 0.95))), '一条小路，一辆都没有', size=P(68, 80)); return
    a = ease(lin(t, m1 if t < m2 else m3, (m1 if t < m2 else m3) + 0.25)); r = np.random.default_rng(6)
    if t < m2:
        im, g = cm.view(W, H, 900, 860, P(1.5, 1.35)); z = P(1.5, 1.35); cm.traffic(im, g, z, cm.GREEN, 20); cv[:] = im * np.float32([0.27, 0.35, 0.50]) * a + np.asarray(INK, np.float32) * 0.2; L = layer(); L2 = layer()
        for i in range(260): f = r.random(); p, an = cm.mpos((f + 0.006 * (t - m1)) % 1); d = r.normal(0, 6); x, y = g((p[0] - d * math.sin(an), p[1] + d * math.cos(an))); circle(L, (x, y), 8, fill=True)
        gm = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.36, 0.62, 1.0), a, glow=0.4); u = eout(lin(t, m1 + 0.25, m1 + 0.9)); p, an = cm.mpos(0.52); x, y = g(p); yy = y - 260 * (1 - u); circle(L2, (x, yy), 15, fill=True); stroke_layer(cv, L2, GOLD_HI, a, glow=1.2); _e.GMASK = gm
        yk = P(1080, 760); _shade(cv, CX - 330, yk - 80, CX + 330, yk + 80, 0.7 * a); label(cv, '再多 1 辆：几乎没变化', CX, yk, P(64, 62), WHITE, a * ease(lin(t, m1 + 0.7, m1 + 1.0)), 'sans_black')
    else:
        k = ease(lin(t, WT('b2', '就从') - 0.1, WT('b2', '变成了') + 0.5)); im, g = cm.view(W, H, 640, 330, P(1.7, 1.5)); z = P(1.7, 1.5); cv[:] = im * np.float32([0.27, 0.35, 0.50]) * a + np.asarray(INK, np.float32) * 0.2; Pp = np.array([g(q) for q in cm.smooth(cm.OTH[0])]); n = len(Pp); mid = int(n * 0.45); pts = [tuple(q) for q in Pp[n // 12:-n // 4]]; path(cv, pts, (0.55, 0.57, 0.62), a * (1 - k), 1, P(24, 22), 0, 22); path(cv, pts, cm.GREEN, a * (k > 0), k, P(24, 22), 0.6); L = layer(); us = [lin(t, m3 + i * 0.35, m3 + i * 0.35 + 2.6) for i in range(3)]
        for u in us:
            if u > 0: circle(L, ppos(pts, 0.05 + 0.75 * u), 16, fill=True)
        gm = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, GOLD_HI, a, glow=1.2); _e.GMASK = gm
        ky = xfade(t, WT('b2', '变成了') + 0.1, 0.3); yk = P(1070, 600); _shade(cv, CX - 330, yk - 80, CX + 330, yk + 80, 0.7 * a); label(cv, '不知道', CX, yk, P(80, 80), MUTE, a * ky[0], 'sans_black'); label(cv, '知道了：这条路很通畅', CX, yk, P(66, 66), GRN, a * ky[1], 'sans_black')
    label(cv, '自绘示意', W - 46, P(1338, 896), 24, (0.7, 0.72, 0.76), a, 'sans_med', 'r')


def steps(cv, x0, x1, yb, hs, t, ts, a, lab=True, col=SKY, gap=0.16):
    """一级一级往上的台阶：每级是一份同样大小的数据，高出来的部分是进步"""
    n = len(hs); w = (x1 - x0) / n; acc = 0; top = []
    for i, h in enumerate(hs):
        k = eout(lin(t, ts + i * gap, ts + i * gap + 0.4)); y0 = yb - acc; y1 = y0 - h * k; x = x0 + i * w
        L = layer(); rect(L, x + 3, y0, x + w - 3, yb, r=2); fill(cv, L, (0.13, 0.18, 0.28), a * (k > 0)) if acc > 0 else None
        L = layer(); rect(L, x + 3, y1, x + w - 3, y0, r=5); fill(cv, L, mix(GOLD, col, i / max(1, n - 1)), a * clamp(k * 3)); acc += h; top.append((x + w / 2, yb - acc))
    return top


def s_b3(cv, t, t0, t1):
    bgshot(cv, t, 'tr_sun', t0, t1, 0.12); a = ease(lin(t, t0, t0 + 0.3)); x0, x1, yb = P((110, 970, 1110), (330, 1590, 770)); H0 = P(230, 150); hs = [H0 * 0.66 ** i for i in range(9)]; steps(cv, x0, x1, yb, hs, t, t0 + 0.35, a, gap=0.22); axisline(cv, x0 - 10, x1 + 10, yb, a); label(cv, '数据，一份一份加上去', CX, yb + P(56, 46), P(42, 38), MUTE, a, 'sans_bold')
    k = reveal(t, 'b3', '进步就越小'); label(cv, '每一份带来的进步', x0 - 12, P(330, 200), P(42, 42), GOLD, a, 'sans_black', 'l'); k = reveal(t, 'b3', '边际递减', 0.35); big(cv, '边际递减', P(CX, CX), P(1286, 0) if VERT else 0, 96, k, WHITE) if VERT else big(cv, '边际递减', 1330, 236, 108, k, WHITE)


def s_b4(cv, t, t0, t1):
    m1, m2, m3 = WT('b4', '用亚马逊的') - 0.05, WT('b4', '同一件') - 0.12, WT('b4', '而同一类') - 0.1
    if t < m2: cut(cv, t, [(t0, 'wh_worker', {}), (m1, 'wh_fork', {})], m2); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.4)), '用自己的数据，研究销量预测', '亚马逊', size=P(62, 76)); return
    bgshot(cv, t, 'wh_fork', m2, t1, 0.14); a = ease(lin(t, m2, m2 + 0.25)); bx = [P((90, 250, 990, 640), (140, 230, 900, 740)), P((90, 810, 990, 1200), (1020, 230, 1780, 740))]
    for j, (x0, y0, x1, y1) in enumerate(bx):
        k = a * (1 if j == 0 else ease(lin(t, m3, m3 + 0.3))); L = layer(); line(L, (x0, y0), (x0, y1), 4); line(L, (x0, y1), (x1, y1), 4); stroke_layer(cv, L, LINE, k); u = np.linspace(0, 1, 50); v = 0.12 + 0.76 * (1 - np.exp(-u * 4.2)) if j == 0 else 0.42 + 0.02 * np.sin(u * 9); pts = [(x0 + (x1 - x0) * a_, y1 - (y1 - y0) * b_) for a_, b_ in zip(u, v)]; path(cv, pts, (GOLD, SKY)[j], k, lin(t, (m2 if j == 0 else m3) + 0.3, (m2 if j == 0 else m3) + 1.8), 8, 0.8)
        label(cv, ('同一件商品，卖得越久', '同一类商品，种类再多')[j], x0 + 24, y0 + P(-10, -34) if not VERT else y0 - 8, P(46, 46), (GOLD, SKY)[j], k, 'sans_black', 'l'); label(cv, ('先快后慢，越来越准', '基本没有变准')[j], x1 - 10, y1 - P(60, 70), P(44, 44), WHITE, k * reveal(t, 'b4', ('进步越来越小', '基本没有')[j]), 'sans_black', 'r'); label(cv, '预测准不准', x0 + 24, y0 + P(56, 30), P(28, 28), MUTE, k, 'sans_bold', 'l')
        label(cv, ('卖的时间', '商品种类')[j], x1, y1 + 34, P(30, 28), MUTE, k, 'sans_bold', 'r')
    source(cv, 'Bajari 等，NBER 工作论文 24334；曲线形状为示意', a)


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('b5', '有些数据会') - 0.12, WT('b5', '要靠此刻') - 0.12, WT('b5', '二零二六') - 0.12, WT('b5', '天天有人') - 0.12
    if t < m1: cut(cv, t, [(t0, 'tr_hw', {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '攒够了，新数据就没用了？', size=P(66, 80)); return
    if m2 <= t < m3: cut(cv, t, [(m2, 'tr_cab', {}), (WT('b5', '还在路上') - 0.1, P('tr_v', 'tr_rain'), {})], m3); lower(cv, fade(t, m2 + 0.15, m3, 0.3, 0.2), '靠此刻还在路上的人'); return
    if m3 <= t < m4: shot(cv, t, 'tr_night', m3, m4, gain=1.25, cap=False); a = ease(lin(t, WT('b5', '光是高德') - 0.1, WT('b5', '光是高德') + 0.25)); x, y = P(CX, CX), P(760, 470); _shade(cv, x - P(420, 480), y - 200, x + P(420, 480), y + 170, 0.62 * a); label(cv, '高德 · 2026 年 10 月 1 日', x, y - P(140, 146), P(46, 48), WHITE, a, 'sans_black'); num(cv, x, y, '3.7', '亿日活跃用户', a * reveal(t, 'b5', '接近三点七'), P(210, 230), P(60, 70), pre='接近'); source(cv, '高德 2026-10-02 公布 · 画面：Mixkit 实拍（示意）'); return
    im, g = cm.view(W, H, 900, 860, P(1.5, 1.35)); z = P(1.5, 1.35); s0 = m1 if t < m2 else m4; a = ease(lin(t, s0, s0 + 0.25)); cv[:] = im * np.float32([0.25, 0.33, 0.48]) * a + np.asarray(INK, np.float32) * 0.2; r = np.random.default_rng(9); L, L2 = layer(), layer()
    for i in range(420):
        q = r.integers(0, 6); f = r.random(); d = r.random(); P_ = cm.MP if q == 5 else cm.smooth(cm.OTH[q], 24); p = P_[int(f * (len(P_) - 1))]; x, y = g(p)
        if t < m2: v = 1 - ease(lin(t, m1 + 0.5 + d * 2.0, m1 + 1.0 + d * 2.0)); circle(L, (x, y), 9, v=0.10 + 0.9 * v, fill=True)
        else: v = 0.5 + 0.5 * math.sin((t * 0.45 + d) * 2 * math.pi); circle(L2, (x, y), 9, v=v, fill=True)
    gm = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.62, 0.68, 0.78), a, glow=0.3); stroke_layer(cv, L2, GOLD_HI, a, glow=0.7); _e.GMASK = gm; yk = P(1080, 740); _shade(cv, CX - 360, yk - 80, CX + 360, yk + 80, 0.72 * a); label(cv, '昨天的路况，正在过期' if t < m2 else '天天有人用，才天天有新数据', CX, yk, P(62, 64), WHITE if t < m2 else GOLD, a, 'sans_black'); label(cv, '自绘示意', W - 46, P(1338, 896), 24, (0.7, 0.72, 0.76), a, 'sans_med', 'r')


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('b6', '难的是') - 0.1, WT('b6', '美国诉谷歌') - 0.12, WT('b6', '分析了') - 0.12, WT('b6', '这些题') - 0.12
    if t < m1: shot(cv, t, 'ph_type', t0, m1); lower(cv, ease(lin(t, WT('b6', '常见的') - 0.1, WT('b6', '常见的') + 0.25)), '常见的问题，都答得不错', size=P(66, 80)); return
    if t < m2:
        bgshot(cv, t, 'ph_type', m1, m2, 0.24); a = ease(lin(t, m1, m1 + 0.25)); x0, x1 = P(60, 330), P(1020, 1590); sbar(cv, x0, x1, P(620, 420), P(124, 124), P('1998 年产的老式面包机换皮带', '1998 年产的老式面包机，怎么换皮带'), a, size=P(50, 56)); label(cv, '难的是：很少有人问过', CX, P(830, 620), P(64, 66), GOLD, a, 'sans_black'); return
    if t < m3: shot(cv, t, 'court3', m2, m3, z=(1.02, 1.1)); lower(cv, ease(lin(t, m2 + 0.15, m2 + 0.45)), '政府一方的专家', '美国诉谷歌案'); return
    deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); num(cv, CX, P(290, 200), '370', '万种搜索词', a, P(130, 130), P(52, 54)); u = ease(lin(t, WT('b6', '有百分之') - 0.1, WT('b6', '只在谷歌') + 0.4)); cols, rows = P(25, 40), P(16, 10); s = P(36, 37); x0, y0 = CX - cols * s / 2 + s / 2, P(430, 318); A, B, C = layer(), layer(), layer(); n = cols * rows; o = np.random.default_rng(3).permutation(n)
    for i in range(n):
        r_, c = divmod(i, cols); q = o[i] / n; L = A if q < 0.93 else B if q < 0.952 else C; circle(L, (x0 + c * s, y0 + r_ * s), P(12, 12), fill=True)
    base_ = (0.36, 0.42, 0.52); fill(cv, A, mix(base_, GOLD, u), a); fill(cv, B, mix(base_, (0.75, 0.78, 0.84), u), a); fill(cv, C, mix(base_, (0.36, 0.72, 0.92), u), a); yb = y0 + rows * s + P(80, 70); num(cv, P(300, 560), yb, '93%', '', a * u, P(120, 110)); label(cv, '只在谷歌出现过', P(450, 690), yb, P(50, 52), GOLD, a * u, 'sans_black', 'l')
    k = ease(lin(t, m4, m4 + 0.35)); label(cv, '必应连见都没见过', P(450, 1130), yb + P(100, 0), P(50, 52), WHITE, a * k, 'sans_black', 'l'); source(cv, '判决书第 89 段，原告方专家的分析；另有 4.8% 只在必应出现，其余两边都有', a * u)


def s_b7(cv, t, t0, t1):
    m1, m2, m3 = WT('b7', '谷歌请的') - 0.12, WT('b7', '把训练') - 0.12, WT('b7', '他的结论') - 0.12
    if t < m2: cut(cv, t, [(t0, 'sv_hall', {}), (m1, 'sv_team', {})], m2); lower(cv, fade(t, t0 + 0.2, m1, 0.3, 0.12) if t < m1 else ease(lin(t, m1 + 0.12, m1 + 0.4)), '数据多，能拉开多大差距？' if t < m1 else '谷歌请的专家，做了个实验', size=P(66, 80)); return
    if t < m3:
        bgshot(cv, t, 'sv_team', m2, m3, 0.16); a = ease(lin(t, m2, m2 + 0.25)); u = ease(lin(t, WT('b7', '减到') - 0.1, WT('b7', '一样多') + 0.2)); base_ = P(1060, 700); x1, x2 = P(320, 640), P(760, 1280); bw = P(240, 260); Hh = P(620, 430); hb = Hh * 0.09; h_ = Hh + (hb - Hh) * u
        L = layer(); rect(L, x1 - bw / 2, base_ - Hh, x1 + bw / 2, base_, fill=False, w=3, r=8); stroke_layer(cv, L, LINE, a); L = layer(); rect(L, x1 - bw / 2, base_ - h_, x1 + bw / 2, base_, r=8); fill(cv, L, GOLD, a); L = layer(); rect(L, x2 - bw / 2, base_ - hb, x2 + bw / 2, base_, r=8); fill(cv, L, (0.36, 0.72, 0.92), a); axisline(cv, x1 - bw, x2 + bw, base_, a); label(cv, '谷歌（减掉大部分）', x1, base_ + P(54, 46), P(40, 40), GOLD, a, 'sans_black'); label(cv, '必应', x2, base_ + P(54, 46), P(40, 40), (0.36, 0.72, 0.92), a, 'sans_black'); label(cv, '训练用的数据量', CX, P(300, 180), P(52, 52), WHITE, a, 'sans_black'); label(cv, '搜索会变差多少？', CX, P(1240, 850) if VERT else 850, P(56, 54), WHITE, a * reveal(t, 'b7', '再看搜索'), 'sans_black'); source(cv, '柱高为示意', a); return
    bgshot(cv, t, 'court2', m3, t1, 0.20); a = ease(lin(t, m3, m3 + 0.25)); label(cv, '两家的质量差距里，来自用户数据量的', CX, P(430, 260), P(50, 58), WHITE, a, 'sans_black'); k = reveal(t, 'b7', '只有百分之', 0.35, 0.1); num(cv, CX, P(660, 460), '2.9%', '', k, P(260, 260), pre=''); x0, x1, y = P(90, 360), P(990, 1560), P(900, 660); L = layer(); rect(L, x0, y, x1, y + P(54, 50), r=10); fill(cv, L, (0.26, 0.29, 0.36), a); L = layer(); rect(L, x0, y, x0 + (x1 - x0) * 0.029 * 1.0 + 4, y + P(54, 50), r=4); stroke_layer(cv, L, GOLD_HI, k, glow=0.8); label(cv, '其余 97.1%：专家认为来自别的原因', x1, y + P(100, 94), P(38, 38), MUTE, k, 'sans_bold', 'r'); label(cv, '这是谷歌方专家的结论', CX, P(1180, 812), P(46, 44), WHITE, k, 'sans_black'); source(cv, '美国诉谷歌案判决书第 234 页', a)


def s_b8(cv, t, t0, t1):
    m1 = WT('b8', '判决书') - 0.12
    if t < m1: shot(cv, t, 'judge', t0, m1); lower(cv, ease(lin(t, t0 + 0.15, t0 + 0.45)), '法官没有被说服', '示意'); return
    bgshot(cv, t, 'judge', m1, t1, 0.18); quote(cv, P(56, 260), P(380, 200), P(1024, 1660), ['“如果结论是对的，谷歌就不需要收集、', '保存它手里这么海量的用户数据，', '来维持自己对必应的质量优势。”'], ['“If the DRE’s conclusions are correct, Google', 'would not need to collect and store the incredible', 'volumes of user data it retains to maintain', 'its quality advantage over Bing.”'], '美国诉谷歌案判决书第 234 页（2024 年 8 月）', ease(lin(t, m1, m1 + 0.3)), t, m1 + 0.1, size=P(49, 60), esize=P(38, 42), hl=(0, 1))


def s_b9(cv, t, t0, t1):
    m0, m1, m2, m3 = WT('b9', '把数据砍掉') - 0.12, WT('b9', '变差很多') - 0.1, WT('b9', '几乎不变') - 0.1, WT('b9', '再多也只') - 0.1
    if t < m0: cut(cv, t, [(t0, 'scales', {})], m0); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '一个好问题'); return
    deep(cv, t); a = ease(lin(t, m0, m0 + 0.25)); u = ease(lin(t, m0 + 0.35, m0 + 0.95)); big(cv, '把数据砍掉一半', CX, P(320, 200), P(96, 96), a, WHITE); xs, y, R = P((290, 790), (560, 1360)), P(680, 470), P(180, 170); k1, k2 = ease(lin(t, m1, m1 + 0.35)), ease(lin(t, m2, m2 + 0.35)); cutx = P(CX, CX)
    ring(cv, xs[0], y, R, 0.45 * t if k1 < 0.05 else 0.45 * m1 + 0.05 * (t - m1), a, 1 - 0.85 * k1 - 0.0 * u); ring(cv, xs[1], y, R, 0.45 * t, a, 1.0)
    for j, x in enumerate(xs):                                    # 数据堆：被砍掉一半
        w, h = P(300, 300), P(26, 24); yb = y + R + P(150, 118)
        for i in range(12): r_, c = divmod(i, 6); gone = c >= 3; L = layer(); xx = x - w / 2 + c * w / 6 + (u * 60 * (c - 2) if gone else 0); rect(L, xx + 4, yb + r_ * (h + 8), xx + w / 6 - 4, yb + r_ * (h + 8) + h, r=5); fill(cv, L, GOLD if not gone else MUTE, a * (1 - u * gone))
        L = layer(); line(L, (x, yb - 24), (x, yb - 24 + (2 * h + 56) * clamp(u * 1.6)), 5); stroke_layer(cv, L, RED, a * fade(t, m0 + 0.3, m0 + 1.5, 0.1, 0.4), glow=0.8)
    ky = y + R + P(280, 226); label(cv, '变差很多', xs[0], y, P(52, 50), RED, a * k1, 'sans_black'); label(cv, '几乎不变', xs[1], y, P(52, 50), GRN, a * k2, 'sans_black'); label(cv, '数据是真本钱', xs[0], ky, P(56, 56), GOLD, a * reveal(t, 'b9', '数据才是'), 'sans_black'); label(cv, '只是占地方', xs[1], ky, P(56, 56), MUTE, a * ease(lin(t, m3, m3 + 0.35)), 'sans_black')


# ───────────────── 04 第三问 ─────────────────
def bypass(cv, t, a, k1, k2, n1='自己做出来', n2='客户换一家', done1=0.0, y=None, on1=1.0, on2=1.0):
    """你的圈 + 两条绕过去的弧线"""
    if VERT:
        y = y or 700; ring(cv, CX, y, 150, 0.45 * t, a, 0.9); label(cv, '你', CX, y, 66, WHITE, a, 'sans_black'); A, B = (CX, 1130), (CX, 330); p1, p2 = bez(A, (-190, y + 20), B, 40), bez(A, (1270, y + 20), B, 40); L1, L2 = (196, y), (884, y)
    else:
        y = y or 470; ring(cv, CX, y, 150, 0.45 * t, a, 0.9); label(cv, '你', CX, y, 66, WHITE, a, 'sans_black'); A, B = (320, y), (1600, y); p1, p2 = bez(A, (CX, y - 500), B, 40), bez(A, (CX, y + 480), B, 40); L1, L2 = (CX, y - 300), (CX, y + 290)
    icon(cv, 'storefront', A[0], A[1] + P(46, 0), 84, WHITE, a); label(cv, '对手', A[0], A[1] + P(124, 76), P(42, 40), WHITE, a, 'sans_black'); icon(cv, 'groups', B[0], B[1] - P(46, 0), 92, GOLD, a); label(cv, '客户', B[0], B[1] + P(-118, 76), P(42, 40), GOLD, a, 'sans_black')
    for pts, k, c, on in ((p1, k1, TEAL, on1), (p2, k2, (0.86, 0.66, 0.98), on2)):
        if VERT: pts = pts[2:-1]
        path(cv, pts[1:-1], mix(LINE, c, on), a, k, 8, 0.9 * on, 0 if on > 0.5 else 18); flow(cv, pts[1:-1], t, WHITE, a * (k > 0.98) * on, 6, 0.35, 7)
    return L1, L2


def lab2(cv, L1, L2, k1, k2, c2=(0.86, 0.66, 0.98), s1=('自己', '做出来'), s2=('客户', '换一家')):
    for (x, y), k, s, c in ((L1, k1, s1, TEAL), (L2, k2, s2, c2)):
        if VERT: xx = 196 if x < CX else 884; xx = 284 if x < CX else 796; label(cv, s[0], xx, y - 36, 50, c, k, 'sans_black'); label(cv, s[1], xx, y + 32, 50, c, k, 'sans_black')
        else: label(cv, s[0] + s[1], x, y, 50, c, k, 'sans_black')


def s_c1(cv, t, t0, t1):
    m = WT('c1', '绕开的路') - 0.12
    if t < m: qopen(cv, t, t0, m, 2, 'c1', '别人能不能', 'rd_green'); return
    deep(cv, t, (0.045, 0.085, 0.115)); a = ease(lin(t, m, m + 0.25)); k1 = lin(t, WT('c1', '一条是，') - 0.1, WT('c1', '一条是，') + 1.4); k2 = lin(t, WT('c1', '另一条') - 0.1, WT('c1', '另一条') + 1.2); L1, L2 = bypass(cv, t, a, ease(k1), ease(k2)); lab2(cv, L1, L2, ease(lin(k1, 0.1, 0.5)) * a, ease(lin(k2, 0.1, 0.5)) * a)


def board(w, stones=(), lit=None, wood=(0.80, 0.62, 0.38)):
    """自绘棋盘（19 路）"""
    im = np.zeros((w, w, 3), np.float32); n = cv2.resize(np.random.default_rng(3).standard_normal((12, w // 6)).astype(np.float32), (w, w), interpolation=cv2.INTER_CUBIC); im[:] = wood; im *= (1 + 0.035 * n)[..., None]; m = w * 0.055; s = (w - 2 * m) / 18; L = pl(im)
    for i in range(19): line(L, (m, m + i * s), (w - m, m + i * s), 1.6); line(L, (m + i * s, m), (m + i * s, w - m), 1.6)
    for i in (3, 9, 15):
        for j in (3, 9, 15): circle(L, (m + i * s, m + j * s), 4.2, fill=True)
    pfill(im, L, (0.16, 0.11, 0.06), 0.85)
    if len(stones):
        sh, bl, wh, hi = pl(im), pl(im), pl(im), pl(im)
        for q, (i, j, c) in enumerate(stones): x, y = m + i * s, m + j * s; circle(sh, (x + 2, y + 3), s * 0.47, fill=True); circle(bl if c == 0 else wh, (x, y), s * 0.46, fill=True); circle(hi, (x - s * 0.14, y - s * 0.15), s * 0.13, fill=True)
        pfill(im, cv2.GaussianBlur(sh, (0, 0), 2.5), (0, 0, 0), 0.4); pfill(im, bl, (0.07, 0.07, 0.08)); pfill(im, wh, (0.94, 0.94, 0.92)); im += cv2.GaussianBlur(hi, (0, 0), 3)[..., None] * 0.16
    return np.clip(im, 0, 1)


@functools.lru_cache(4)
def _game(seed=11, n=180):
    """看起来像棋的落子次序：总在已有棋子附近"""
    r = np.random.default_rng(seed); occ = {}; out = [(3, 3, 0), (15, 15, 1), (15, 3, 0), (3, 15, 1), (2, 5, 1), (16, 13, 0)]
    for i, j, c in out: occ[i, j] = c
    while len(out) < n:
        i0, j0, _ = out[r.integers(max(0, len(out) - 14), len(out))]; i, j = i0 + int(r.integers(-2, 3)), j0 + int(r.integers(-2, 3))
        if r.random() < 0.06: i, j = int(r.integers(2, 17)), int(r.integers(2, 17))
        if 0 < i < 18 and 0 < j < 18 and (i, j) not in occ: occ[i, j] = 1; out.append((i, j, len(out) % 2))
    return out


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('c2', '二零一六') - 0.1, WT('c2', '李世石') - 0.5, WT('c2', '它学棋') - 0.12, WT('c2', '照这个') - 0.12
    if t < m3: cut(cv, t, [(t0, 'go_b1', dict(z=(1.02, 1.08))), (m1, 'ag_rack', dict(z=(1.04, 1.12))), (m2, 'lee2', dict(z=(1.0, 1.04)))], m3); lower(cv, fade(t, WT('c2', '四比一') - 0.1, m3, 0.3, 0.2), '4 : 1', '2016 年 · 首尔', 'AlphaGo 赢了李世石', size=P(110, 120)); return
    deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); x, y, R = P(CX, 1300), P(960, 470), P(210, 250); ring(cv, x, y, R, 0.5 * (t - m3), a, 0.3 + 0.7 * lin(t, m3, t1)); label(cv, 'AlphaGo', x, y, P(56, 64), WHITE, a, 'sans_black'); w = P(200, 220); r = np.random.default_rng(8)
    for i in range(9):                                            # 棋谱一页页飞进圈里
        q = ((t - m3) * 0.42 + i / 9) % 1.0; sx, sy = P(120 + (i * 0.381 % 1) * 840, 60 + (i * 0.381 % 1) * 420), P(400 + (i * 0.618 % 1) * 200, 330 + (i * 0.618 % 1) * 340); e = ease(q); xx, yy = sx + (x - sx) * e, sy + (y - sy) * e; s_ = int(w * (1 - 0.62 * e)); k = a * min(1, q * 6) * clamp((math.hypot(xx - x, yy - y) - R - s_ * 0.62) / 40)
        if s_ < 20 or k < 0.02 or xx - s_ / 2 < 0 or yy - s_ / 2 < 0 or xx + s_ / 2 >= W or yy + s_ / 2 >= H: continue
        paste(cv, cv2.resize(_kifu(i), (s_, s_), interpolation=cv2.INTER_AREA), xx - s_ / 2, yy - s_ / 2, k, 8)
    label(cv, '第一步：看人类的棋谱', CX if VERT else 480, P(210, 180), P(56, 54), WHITE, a, 'sans_black'); k = ease(lin(t, m4, m4 + 0.3)); label(cv, '谁手里的棋谱多，谁占便宜？', CX, P(1266, 850), P(56, 56), GOLD, k * a, 'sans_black') if t >= m4 else None


@functools.lru_cache(16)
def _kifu(i): return board(220, _game(20 + i, 60 + 8 * i), wood=(0.90, 0.88, 0.82))


def s_c3(cv, t, t0, t1):
    m1, m2, m3 = WT('c3', '自己跟自己') - 0.12, WT('c3', '练了三天') - 0.12, WT('c3', '结果是') - 0.12; bgshot(cv, t, 'go_b1', t0, t1, 0.16); a = ease(lin(t, t0, t0 + 0.3)); A = seq(t, [m2 + 0.15], 0.36)
    if A[0] > 0.003:
        w = P(720, 640); x0, y0 = P(CX - w / 2, 190), P(330, 150); u = t - m1; n = 0 if u < 0 else int(min(180, 2 * u + 9 * u * u)); paste(cv, board(w, _game()[:n]), x0, y0, a * A[0]); xl = P(CX, 1330)
        if VERT: label(cv, 'AlphaGo Zero', CX, 250, 68, WHITE, a * A[0], 'sans_black'); k = xfade(t, m1 + 0.1, 0.3); label(cv, '一盘人类的棋都没看', CX, 1150, 60, GOLD, A[0] * k[0] * reveal(t, 'c3', '一盘人类'), 'sans_black'); label(cv, '自己跟自己下', CX, 1150, 60, GOLD, A[0] * k[1], 'sans_black')
        else: label(cv, 'AlphaGo Zero', xl, 300, 84, WHITE, a * A[0], 'sans_black'); label(cv, '一盘人类的棋都没看', xl, 450, 58, GOLD, A[0] * reveal(t, 'c3', '一盘人类'), 'sans_black'); label(cv, '只知道规则', xl, 550, 58, WHITE, A[0] * reveal(t, 'c3', '只知道规则'), 'sans_black'); label(cv, '自己跟自己下', xl, 650, 58, WHITE, A[0] * ease(lin(t, m1, m1 + 0.3)), 'sans_black')
    if A[1] > 0.003:
        b = A[1]; num(cv, CX, P(330, 220), '3', '天', b, P(170, 170), P(76, 80)); x1, x2, y = P(270, 560), P(810, 1360), P(740, 520); n = 100 * lin(t, WT('c3', '下了一百') - 0.2, WT('c3', '一百比零') + 0.15); k = ease(lin(t, m3, m3 + 0.3))
        big(cv, '%d' % n, x1, y, P(210, 230), b, GOLD, GOLDG); big(cv, ':', CX, y - 12, P(150, 170), b); big(cv, '0', x2, y, P(210, 230), b, MUTE); label(cv, 'AlphaGo Zero', x1, y + P(170, 176), P(50, 50), GOLD, b, 'sans_black'); label(cv, '赢李世石的版本', x2, y + P(170, 176), P(50, 50), MUTE, b, 'sans_black'); source(cv, 'DeepMind，2017 年 10 月 18 日', b)


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('c4', '被绕开了') - 0.15, WT('c4', '规则清楚') - 0.3, WT('c4', '很多生意') - 0.12, WT('c4', '菜好不') - 0.12; m0 = WT('c4', '的围棋经验') - 0.1
    if t < m2: cut(cv, t, [(t0, 'go_old', dict(z=(1.02, 1.10))), (m0, 'go_old2', dict(z=(1.02, 1.10))), (WT('c4', '当然') - 0.1, 'go_b4', dict(z=(1.02, 1.1)))], m2); lower(cv, fade(t, m1, WT('c4', '当然') - 0.1, 0.25, 0.15), '几千年的经验，被绕开了', size=P(66, 80)); return
    if t < m3:
        bgshot(cv, t, 'go_b4', m2, m3, 0.24); a = ease(lin(t, m2, m2 + 0.25)); label(cv, '围棋很特殊', CX, P(420, 250), P(84, 88), WHITE, a, 'sans_black'); x = P(290, 700); ticks(cv, x, P(620, 420), [('规则清楚', WT('c4', '规则清楚') - 0.1), ('输赢分明', WT('c4', '输赢分明') - 0.1), ('机器自己就能对答案', WT('c4', '机器自己') - 0.1)], t, a, P(60, 62), P(150, 130)); return
    cut(cv, t, [(m3, 'cafe', {}), (WT('c4', '药管不管') - 0.1, 'doc_bed', dict(off=2.0)), (m4, 'food_serve', {}), (WT('c4', '还要问') - 0.1, 'bk_shop', {})], t1); lower(cv, ease(lin(t, WT('c4', '还要问') - 0.1, WT('c4', '还要问') + 0.2)), '还要问真实的人'); lower(cv, fade(t, m3 + 0.15, WT('c4', '药管不管') - 0.15, 0.3, 0.15), '很多生意，没有这个条件', size=P(66, 80))


def s_c5(cv, t, t0, t1):
    m1 = WT('c5', '这一条') - 0.12; m2 = WT('c5', '这两条路') - 0.12; a, b = xfade(t, m2 + 0.1, 0.4); deep(cv, t, (0.045, 0.085, 0.115))
    en = ease(lin(t, t0, t0 + 0.3)); c = (0.86, 0.66, 0.98); L1, L2 = bypass(cv, t, en, 1.0, ease(lin(t, t0, t0 + 1.2)), on1=1.0, on2=1.0); lab2(cv, L1, L2, en, en)
    if VERT: label(cv, '拿今天的 AI 公司来看', CX, 1330, 50, WHITE, a * ease(lin(t, m1, m1 + 0.3)), 'sans_black'); label(cv, '走通一条，领先就不牢靠', CX, 1330, 54, GOLD, b, 'sans_black') if t > m2 - 0.3 else None
    else: label(cv, '拿今天的 AI 公司来看', CX, 862, 48, WHITE, a * ease(lin(t, m1, m1 + 0.3)), 'sans_black'); label(cv, '走通一条，领先就不牢靠', CX, 862, 52, GOLD, b, 'sans_black') if t > m2 - 0.3 else None
