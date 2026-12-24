# 第 16 期分镜 · 02 第一问（a1–a9）+ 03 第二问（b1–b9）
BOT = P(1290, 856)      # 乐团 / 三维镜头下方一行大字的位置


def under(cv, s, a, col=WHITE, size=None, y=None): label(cv, s, CX, y or BOT, size or P(66, 68), col, a, 'sans_black')
def tops(cv, s, a, col=WHITE, size=None): label(cv, s, P(CX, 1366), P(392, 322), size or 76 if VERT else min(70, 636 / len(s)), col, a, 'sans_black')      # 三维流水线：竖版字放在横梁上方；横版放在两根立柱之间的空处
def dimcv(cv, k): cv *= 1 - k


def ask(cv, t, i, a=1.0):
    """章首：三张问题卡，亮第 i 张"""
    deep(cv, t); y0, g = P(420, 250), P(190, 186); three(cv, t, a, [1.0 if j < i else on(t, HIT['gate_' + 'abc'[i] + '1'] + 0.05, 0.4) if j == i else 0.0 for j in range(3)], title_='三个问题')


def s_a1(cv, t, t0, t1):
    m1, m2, m3 = [WT('a1', w) - 0.1 for w in ('平时', '真出了问题', '才看得出')]
    if t < m1: ask(cv, t, 0); return
    if t < m2: shot(cv, t, 'mt_big', m1, m2); low(cv, t, m1 + 0.1, '漂亮话，谁都会说', '平时'); return
    u = lin(t, m2, t1); hk = ease(lin(t, m2 + 0.2, m2 + 0.6)); o = Orc(P(1.45, 1.12) + 0.06 * u, P(-60, -110), P(-50, 40)); o.draw(cv, 'full', 1.0, 0.9); waves(cv, t, o, 1.0, 1.0, 1.1, slip=((2, 8), 1 - hk, 0.0)); under(cv, '要停工、要花钱的时候', fade(t, WT('a1', '要停工') - 0.1, m3 - 0.02, 0.25, 0.2), PINK); under(cv, '才看得出，真正的习惯', on(t, m3 + 0.1), GOLD)


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('a2', w) - 0.1 for w in ('流水线，', '工人看见', '工会的', '你就会被')]
    if t < m1: shot(cv, t, 'm_top', t0, m1); low(cv, t, t0 + 0.3, '通用的老工厂', '一条人人都知道的规矩'); return
    if t < m3: line3(cv, t, 'a2'); tops(cv, '流水线，永远不能停', fade(t, m1 + 0.1, m2 - 0.02, 0.3, 0.2), WHITE, P(84, 74)); tops(cv, '装错了，也让它往下走', on(t, WT('a2', '只能让它') - 0.1), PINK, P(78, 72)); return
    shot(cv, t, 'm_body', m3, t1, gain=0.36, cap=False); quote(cv, P(60, 330), P(470, 270), P(1020, 1590), P(['“你要是发现问题，', '把线停下来，', '你就会被开除。”'], ['“你要是发现问题，把线停下来，', '你就会被开除。”']), [], '通用老工厂的工会负责人，《美国生活》第 403 期', on(t, m3, 0.3), t, m3, size=P(84, 88), hl=(P(2, 1),))


def s_a3(cv, t, t0, t1):
    m = [WT('a3', w) - 0.1 for w in ('挂了一根', '谁发现', '绳子一拉', '组长马上', '不是来骂人', '要是一时', '整条线', '修好再走')]; line3(cv, t, 'a3')
    S = [(m[0], m[1], '丰田：挂一根绳子', GOLD), (m[1], m[2], '谁都可以拉', WHITE), (m[2], m[3], '绳子一拉，音乐响', GOLD), (m[3], m[4], '组长马上赶过来', WHITE), (m[4], m[5], '来帮忙，不是来骂人', GOLD), (m[5], m[6], '一时解决不了？', WHITE), (m[6], m[7], '整条线停下来', PINK), (m[7], t1 + 1, '修好，再走', GOLD)]
    for a_, b_, s, c in S: tops(cv, s, fade(t, a_ + 0.08, b_ - 0.04, 0.28, 0.2), c, P(78, 72))
    ts = HIT['pull']
    if ts < t < ts + 2.6:      # 音乐声：从灯箱旁散开
        xs, ys = P((709, 572), (1457, 206)); sound(cv, t, xs, ys, ts, 1 - on(t, ts + 2.0, 0.5), 3, P(130, 84))


def s_a4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('a4', w) - 0.1 for w in ('你们要给', '丰田的回答', '不，', '停线的义务')]
    bgshot(cv, t, 'm_shaft', t0, t1, 0.24); X0, X1 = P((60, 1020), (180, 1740)); wb = P(860, 900); size = P(68, 70)
    for i, (who, ls, c, ts, xx) in enumerate((('通用的人', ['给这些工人，', '停线的权利？'], SKY, m1, X0), ('丰田', ['不，是停线的', '义务'], GOLD, m2, X1 - wb))):
        y0 = P(380, 210) + i * P(470, 340); k = on(t, t0 + 0.15 if i == 0 else ts); h = P(390, 290); card(cv, xx, y0, xx + wb, y0 + h, mix(c, INK, 0.86), 0.95 * k, c, r=28, w=3, glow=0.4); label(cv, who, xx + 44, y0 + P(66, 56), P(44, 42), c, k, 'sans_black', 'l')
        k = on(t, ts)
        if i == 0: label(cv, ls[0], xx + 30, y0 + P(180, 142), size, WHITE, k, 'sans_black', 'l'); label(cv, '停线的', xx + 30, y0 + P(290, 230), size, WHITE, k, 'sans_black', 'l'); big(cv, '权利？', xx + 30 + size * 3.05, y0 + P(290, 230), size * 1.25, on(t, WT('a4', '停线的权利') - 0.05), SKY_HI if 'SKY_HI' in globals() else SKY, None, 'l')
        else:
            q = on(t, m3); label(cv, '不，', xx + 30, y0 + P(180, 142), size, WHITE, q, 'sans_black', 'l'); label(cv, '是停线的', xx + 30, y0 + P(290, 230), size, WHITE, on(t, WT('a4', '是要给') - 0.1), 'sans_black', 'l'); big(cv, '义务。', xx + 30 + size * 4.05, y0 + P(290, 230), size * 1.45, on(t, m4 + 0.25), GOLD, GOLDG, 'l')
    source(cv, '据舒克，《麻省理工斯隆管理评论》2010', on(t, t0 + 0.2))


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = WT('a5', '看上去') - 0.1, WT('a5', '可有的厂') - 0.1, WT('a5', '有的厂', nth=1) - 0.1, WT('a5', '还有一家') - 0.1, WT('a5', '因为他们') - 0.1
    if t < m2: line3(cv, t0, 'a5a', at=0.0); tops(cv, '通用，也挂上了绳子', fade(t, t0 + 0.4, m1, 0.3, 0.2), WHITE, P(78, 72)); tops(cv, '看上去，没什么两样', on(t, m1 + 0.1), GOLD, P(78, 72)); return
    if t < m3: line3(cv, t, 'a5a'); tops(cv, '一拉，就挨骂', on(t, WT('a5', '工人一拉') - 0.05), PINK, P(88, 76)); return
    if t < m4: line3(cv, t, 'a5'); big(cv, '干脆剪了', P(CX, 1400), P(400, 330), P(112, 128), on(t, HIT['snip'] + 0.05), PINK); return
    if t < m5: shot(cv, t, 'cad_trans', m4, m5, z=(1.03, 1.1)); low(cv, t, m4 + 0.1, '有些经理反对停线', '还有一家通用的工厂'); return
    bgshot(cv, t, 'm_line', m5, t1, 0.24); a = on(t, m5, 0.2); n = lin(t, WT('a5', '要看造了') - 0.2, t1 - 0.4); c_ = P(4, 8); s = P(130, 130); dx, dy = P((220, 190), (190, 190)); x0 = CX - (c_ - 1) * dx / 2; y0 = P(640, 400); N_ = P(12, 16); m = n * N_
    title(cv, '经理的奖金，看什么？', a, WHITE, P(400, 210), P(66, 70)); folks(cv, x0, y0, c_, N_, dx, dy, s, a, lambda i: (mix(GDIM, GOLD, clamp(m - i)), 1), 'directions_car'); label(cv, '造了多少辆车', CX, P(1200, 760), P(80, 88), GOLD, on(t, WT('a5', '要看造了') - 0.05), 'sans_black')


def s_a6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('a6', w) - 0.1 for w in ('才是合奏', '工人敢拉', '这种信任', '可只要骂', '下次可能')]
    if t < m2:
        deep(cv, t); a = on(t, t0, 0.3); y1, y2 = P(560, 340), P(960, 640); k1, k2 = on(t, t0 + 0.4), on(t, m1 - 0.9)
        for y, ic, s1, s2, c, k in ((y1, 'library_music', '绳子', '是乐谱', SKY, k1), (y2, 'diversity_3', '拉了以后，大家怎么反应', '才是合奏', GOLD, k2)):
            card(cv, P(80, 330), y - P(150, 115), P(1000, 1590), y + P(150, 115), mix(c, INK, 0.85), 0.95 * k, c, r=26, w=3, glow=0.5); icon(cv, ic, P(190, 460), y, P(120, 120), c, k); label(cv, s1, P(290, 580), y - P(48, 44), P(54, 56), WHITE, k, 'sans_black', 'l'); label(cv, s2, P(290, 580), y + P(50, 46), P(72, 72), c, on(t, m1) if y == y2 else k, 'sans_black', 'l')
        return
    deep(cv, t); C_, R_ = P((6, 5), (10, 3)); N_ = C_ * R_; dx, dy = P((158, 150), (150, 168)); x0 = CX - (C_ - 1) * dx / 2; y0 = P(520, 330); g = lin(t, m2 + 0.3, m4 - 0.3) * N_; tb = HIT['yell'] + 0.02; b = lin(t, tb, tb + 0.5); cx, cy = x0 + (C_ - 1) * dx * 0.55, y0 + (R_ - 1) * dy * 0.5
    for i in range(N_):
        r_, c = divmod(i, C_); x, y = x0 + c * dx, y0 + r_ * dy; k = clamp(g - i); d = math.hypot(x - cx, y - cy) / 420.0; off = ease(clamp((b * 2.2 - d) * 3)); keep = (i % 11 == 5); v = k * (1 - off * (0.45 if keep else 1.0)); icon(cv, 'person', x, y, P(104, 104), mix(GDIM, GOLD, v), 1.0)
        if v > 0.02: g0_ = _e.GMASK; _e.GMASK = None; mote(cv, x, y - 6, 15, 0.30 * v, GOLD, 0); _e.GMASK = g0_
    fl = max(0, 1 - abs(t - tb) / 0.25) if t > tb else 0
    if fl: cv += np.asarray(RED, np.float32) * 0.22 * fl
    title(cv, '敢拉绳子的人', on(t, m2), WHITE, P(370, 210), P(62, 64)); y = P(1250, 800)
    q = seq(t, [WT('a6', '以前拉过') - 0.1, m3, m4 + 0.05, m5 + 0.05], 0.36)
    for s, c, k in zip(('', '没挨骂，还有人来帮忙', '信任，一次一次攒出来', '只要骂上一次', '下次，可能没人拉了'), (WHITE, WHITE, GOLD, PINK, PINK), q):
        if s: label(cv, s, CX, y, P(72, 76), c, k, 'sans_black')


def s_a7(cv, t, t0, t1):
    m1, m2, m3 = [WT('a7', w) - 0.1 for w in ('是一条举报', '可有几名', '银行回应')]
    if t < m2: cut(cv, t, [(t0, 'wf_sun', dict(z=(1.02, 1.1))), (m1, 'phone_boy', {})], m2); low(cv, t, t0 + 0.2, '也有一根绳子', '富国银行', te=m1); low(cv, t, m1 + 0.05, '举报热线', '打电话，说出问题', size=P(104, 124)); return
    bgshot(cv, t, 'wf_sun', m2, t1, 0.20); w, h = P(920, 850), P(400, 520); B = P([(80, 370), (80, 840)], [(90, 240), (980, 240)]); fired = on(t, WT('a7', '后来就被') - 0.1)
    for i, ((x, y), who, ls, c, ts) in enumerate(((B[0], '几名前员工', ['反映了问题，', '后来就被开除了'], SKY, m2), (B[1], '银行回应', ['不容忍任何人，', '报复善意举报的员工'], GOLD, m3))):
        k = on(t, ts); card(cv, x, y, x + w, y + h, mix(c, INK, 0.87), 0.95 * k, c, r=26, w=3, glow=0.35); label(cv, who, x + w / 2, y + P(82, 100), P(50, 52), c, k, 'sans_black'); y2 = y + P(200, 250); g = P(100, 110)
        label(cv, ls[0], x + w / 2, y2, P(66, 66), WHITE, on(t, WT('a7', '自己反映') - 0.1) if i == 0 else on(t, WT('a7', '不容忍') - 0.1), 'sans_black'); label(cv, ls[1], x + w / 2, y2 + g, P(66, 66), WHITE, fired if i == 0 else on(t, WT('a7', '报复') - 0.1), 'sans_black')
    source(cv, '资料：CNN Money，2016 年 9 月 21 日；大意，非逐字引述', on(t, m2))


def s_a8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('a8', w) - 0.1 for w in ('永辉从', '到二零二六', '换货架', '第一家试点', '可顾客', '自己做错', '这些看不见')]
    if t < m2: cut(cv, t, [(t0, 'dl_city', dict(z=(1.02, 1.1))), (m1, 'dl_shelf', dict(z=(1.02, 1.1)))], m2); low(cv, t, t0 + 0.2, '都在学胖东来', '国内很多超市', te=m1); low(cv, t, m1 + 0.1, '永辉，跟着学', '2024 年起', size=P(92, 108)); return
    if t < m3: shot(cv, t, 'yh_wd', m2, m3, z=(1.02, 1.1), gain=0.6); k = on(t, m2 + 0.05); n = 338 * ease(lin(t, m2 + 0.2, WT('a8', '三百三十八') + 0.15)); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(800, 900), y + 100, 0.5 * k); label(cv, '到 2026 年 9 月底，改造好', P(56, 96) - 13, y - P(124, 140), P(42, 44), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '%d' % round(n), '家店', k, P(190, 210), anchor='l'); return
    bgshot(cv, t, 'yh_wd', m3, t1, 0.20); w, h = P(940, 840), P(430, 560); BA, BB = P(((70, 340), (70, 820)), ((90, 220), (990, 220))); ka, kb = on(t, m3), on(t, m5)
    x, y = BA; card(cv, x, y, x + w, y + h, mix(TEAL, INK, 0.88), 0.95 * ka, TEAL, r=26, w=3, glow=0.35); label(cv, '看得见的', x + 40, y + 62, P(48, 48), TEAL, ka, 'sans_black', 'l'); S = ('换货架', '换商品', '涨工资')
    for i, (s, ts) in enumerate(zip(S, (m3, WT('a8', '换商品') - 0.1, WT('a8', '涨工资') - 0.1))):
        xx, yy = P((x + 76 + 298 * i, y + 178), (x + 84, y + 180 + 108 * i)); k = on(t, ts); L = layer(); circle(L, (xx, yy), 32, fill=True); fill(cv, L, TEAL, k); icon(cv, 'check', xx, yy, 48, INK, k); label(cv, s, xx + P(40, 46), yy, P(52, 62), WHITE, k, 'sans_black', 'l')
    k = on(t, m4); d = 19 * ease(lin(t, WT('a8', '关门十九天') - 0.4, WT('a8', '关门十九天') + 0.5))
    if VERT: label(cv, '第一家试点店，关门', x + 40, y + 312, 48, WHITE, k, 'sans_black', 'l'); num(cv, x + 550, y + 312, '%d' % round(d), '天，重开', k, 110, 46, anchor='l')
    else: label(cv, '第一家试点店，关门', x + 600, y + 200, 40, WHITE, k, 'sans_black', 'c'); num(cv, x + 600, y + 320, '%d' % round(d), '天', k, 170); label(cv, '就重新开张', x + 600, y + 440, 44, WHITE, k, 'sans_black')
    x, y = BB; card(cv, x, y, x + w, y + h, (0.07, 0.08, 0.11), 0.95 * kb, GOLD, r=26, w=3, glow=0.35); label(cv, '看不见的', x + 40, y + 62, P(48, 48), GOLD, kb, 'sans_black', 'l')
    for i, (s, ts) in enumerate((('客人投诉，敢自己拿主意吗？', m5), ('自己做错了，敢说出来吗？', m6))): yy = y + P(176, 200) + i * P(106, 130); k = on(t, ts + 0.1); L = layer(); circle(L, (x + 76, yy), 32, 4); stroke_layer(cv, L, GOLD, k); label(cv, '？', x + 76, yy, 44, GOLD, k, 'sans_black'); label(cv, s, x + P(122, 126), yy, P(56, 52), WHITE, k, 'sans_black', 'l')
    label(cv, '学没学到，还要再看几年', x + w / 2, y + h - P(52, 80), P(46, 54), GOLD, on(t, m7 + 0.1), 'sans_black')


def s_a9(cv, t, t0, t1):
    m1, m2 = WT('a9', '第一个说真话') - 0.1, WT('a9', '后来怎么样') - 0.1
    if t < m1: shot(cv, t, 'hall', t0, m1, gain=0.55); k = on(t, WT('a9', '墙上写了') - 0.1); y = P(640, 430); w = text_w('墙上写了什么', 'sans_black', P(104, 124)); big(cv, '墙上写了什么', CX, y, P(104, 124), k, WHITE); strike(cv, CX, y, w + 20, lin(t, WT('a9', '不重要') - 0.1, WT('a9', '不重要') + 0.3), k); return
    o = Orc(1.0, 0, P(-60, -30)); o.draw(cv, 'full', 1.0, 0.36); s_ = _ROW[2][5]; x, y = o.p(s_['x'], s_['y'] - 30); mote(cv, x, y, 26, on(t, m1, 0.6), GOLD); yy = P(1010, 660); dimcv(cv, 0.0); _shade(cv, P(40, 300), yy - 110, P(1040, 1620), yy + P(230, 230), 0.6 * on(t, m1)); big(cv, '第一个说真话的人，', CX, yy, P(100, 120), on(t, m1 + 0.05), WHITE); big(cv, '后来怎么样了？', CX, yy + P(146, 156), P(116, 136), on(t, m2 + 0.05), GOLD, GOLDG)


# ───────────────── 03 换了人，还在不在？ ─────────────────
def s_b1(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b1', w) - 0.1 for w in ('要是一个人', '那是他的', '真正属于', '别人挖走')]
    if t < m1: ask(cv, t, 1); return
    if t < m3:
        go = ease(lin(t, WT('b1', '本事就跟着') - 0.3, WT('b1', '本事就跟着') + 0.9)); o = orch_plain(cv, t, m1, m3, [('full', 1 - go), ('one', go)], 0.55 - 0.15 * go); s_ = _ROW[1][4]; x, y = o.p(s_['x'], s_['y'] - 34); x += P(420, 700) * go ** 1.6; y -= P(420, 330) * go; mote(cv, x, y, 30, 1 - 0.95 * go ** 3, GOLD); under(cv, '人走了，本事也走了', fade(t, m1 + 0.2, m2 - 0.02, 0.3, 0.2), WHITE, P(76, 84)); under(cv, '那是他的本事', on(t, m2 + 0.08), PINK, P(84, 92)); return
    o = Orc(1.0 + 0.05 * lin(t, m3, t1)); g = ease(lin(t, WT('b1', '就算走了') - 0.1, WT('b1', '就算走了') + 0.6)); o.draw(cv, [('full', 1 - g), ('one', g)]); waves(cv, t, o, 1.0, 1.0, 1.1, k0=ease(lin(t, m3, m3 + 1.2)) * 1.02, slip=((1, 4), 1 - 0.55 * math.sin(math.pi * lin(t, WT('b1', '就算走了') - 0.1, WT('b1', '就算走了') + 1.6)), 0.0)); under(cv, '公司的本事：走一两个，还在', fade(t, WT('b1', '公司的本事', 1) - 0.1, m4 - 0.02, 0.3, 0.2), GOLD, P(70, 80)); under(cv, '挖走一两个，也带不走', on(t, m4 + 0.08), GOLD, P(76, 84))


def orch_plain(cv, t, t0, t1, st, gain, z=(1.0, 1.05), dx=0, dy=0): u = lin(t, t0, t1); o = Orc(z[0] + (z[1] - z[0]) * u, dx, dy); o.draw(cv, st, 1.0, gain); return o


def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = [WT('b2', w) - 0.1 for w in ('派去帮忙', '盼着他们', '可据其中', '你们学到了', '他干了两年', '就算有人', '也像是', '带不来')]
    if t < m3:
        bgshot(cv, t, 'fre_pano', t0, m3, 0.26); a = on(t, t0 + 0.1); (ax, ay), (bx, by) = P(((CX, 440), (CX, 1090)), ((420, 480), (1500, 480))); w, h = P(560, 460), P(190, 220); back = on(t, m2 + 0.2)
        for x, y, s, sb, c, k in ((ax, ay, '通用', '挑 16 名骨干', SKY, a), (bx, by, '合资工厂', '帮忙建厂，学本事', GOLD, on(t, m1))): card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(c, INK, 0.82), 0.95 * k, c, r=26, w=4, glow=0.5); label(cv, s, x, y - 34, P(70, 72), WHITE, k, 'sans_black'); label(cv, sb, x, y + 48, P(38, 38), c, k, 'sans_bold')
        for i in range(16):
            u = lin(t, m1 - 0.6 + 0.10 * i, m1 + 0.5 + 0.10 * i); k = on(t, WT('b2', '挑了十六') - 0.1 + 0.05 * i, 0.25); r_, c = divmod(i, 8); xs, ys = P((CX - 252 + 72 * c, ay + 150 + 62 * r_), (420 - 252 + 72 * c, 650 + 62 * r_)); xe, ye = P((CX - 252 + 72 * c, by - 212 + 62 * r_), (1500 - 252 + 72 * c, 650 + 62 * r_)); e = ease(u); x = xs + (xe - xs) * e; y = ys + (ye - ys) * e - P(0, -80) * math.sin(math.pi * e); mote(cv, x, y, 17, k, GOLD)
        yt = P(1262, 850)
        if VERT:
            if back > 0: garrow(cv, (170, 1010), (170, 560), back, back, GOLD, 6, 26); label(cv, '学会了，回来改造通用', CX + 40, 770, 56, GOLD, back, 'sans_black')
        elif back > 0: garrow(cv, (1240, 330), (680, 330), back, back, GOLD, 6, 26); label(cv, '学会了，回来改造通用', 960, 262, 52, GOLD, back, 'sans_black')
        return
    if t < m5: shot(cv, t, 'mt_sil', m3, m5, gain=0.34, cap=False); quote(cv, P(60, 330), P(470, 280), P(1020, 1590), P(['“从来没有人，', '问过我们这个问题。”'], ['“从来没有人，问过我们这个问题。”']), ['“No one ever asked us that question.”'], '十六人之一，《美国生活》第 403 期', on(t, m3 + 0.1, 0.3), t, WT('b2', '从来没有人') - 0.1, size=P(80, 80), esize=P(50, 54), hl=(P(1, 0),)); a = on(t, m4); label(cv, '学到了什么？', CX, P(1090, 722), P(70, 72), WHITE, a, 'sans_black'); label(cv, '公司该怎么用？', CX, P(1190, 822), P(70, 72), WHITE, on(t, WT('b2', '公司该怎么') - 0.1), 'sans_black'); return
    if t < m6: shot(cv, t, 'hall', m5, m6, off=4); low(cv, t, m5 + 0.1, '干了两年，辞职了', size=P(92, 108)); return
    if t < m7: shot(cv, t, 'cad_wire', m6, m7, z=(1.03, 1.1)); low(cv, t, m6 + 0.1, '就算有人回来了'); return
    o = orch_plain(cv, t, m7, t1, 'grey1', 0.85, (1.0, 1.10)); s_ = _ROW[1][4]; x, y = o.p(s_['x'], s_['y'] - 34); fl = eout(lin(t, m7, m7 + 0.9)); x -= P(500, 800) * (1 - fl); y -= P(260, 240) * (1 - fl); dim_ = 1 - 0.8 * ease(lin(t, m8, t1 - 0.2)); mote(cv, x, y, 30, dim_, GOLD); under(cv, '请来一位乐手', fade(t, m7 + 0.1, WT('b2', '他带得来') - 0.12, 0.3, 0.2), WHITE, P(76, 84)); under(cv, '带得来自己的琴', fade(t, WT('b2', '他带得来') - 0.05, m8 - 0.02, 0.3, 0.2), GOLD, P(76, 84)); under(cv, '带不来整支乐团', on(t, m8 + 0.1), PINK, P(84, 92))


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b3', w) - 0.1 for w in ('看看丹纳赫', '上世纪', '变成了自己', '后来每买下')]
    if t < m1: g = ease(lin(t, WT('b3', '只是换了') - 0.2, WT('b3', '只是换了') + 0.6)); o = orch_plain(cv, t, t0, m1, [('full', 1 - g), ('baton', g)], 1.0); waves(cv, t, o, 1.0, 1.0, 1.1); under(cv, '整支乐团都在，只换指挥？', on(t, WT('b3', '只是换了') - 0.1), WHITE, P(72, 84)); return
    if t < m4: cut(cv, t, [(m1, 'bc_hq', dict(z=(1.02, 1.1))), (m2, 'toy_kami', dict(z=(1.04, 1.12))), (m3, 'geely', dict(z=(1.04, 1.1)))], m4); low(cv, t, m1 + 0.1, '丹纳赫', '美国公司', te=m2, size=P(110, 130)); low(cv, t, m2 + 0.1, '开始学丰田', '20 世纪 80 年代后期', te=m3); low(cv, t, m3 + 0.05, '变成自己的一套做法', size=P(80, 96), grad=GOLDG, col=GOLD); return
    o = orch_plain(cv, t, m4, t1, 'full', 0.95, (1.06, 1.0)); g = lin(t, m4 + 0.2, t1 - 1.0) * 4.2; waves(cv, t, o, 1.0, 1.0, 1.1, alive=lambda j, i: 0.0 if j >= 4 else ease(clamp(g - j - 0.10 * i / 3)) if True else 1); under(cv, '每买下一家，都教它这么干', on(t, m4 + 0.2), GOLD, P(72, 84))


CEO = (('谢尔曼', 1990), ('卡尔普', 2001), ('乔伊斯', 2014), ('布莱尔', 2020), ('蒙哥马利', 2026))
def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b4', w) - 0.1 for w in ('公司的高管', '每年都要', '当然', '一直在董事会')]
    if t < m1:
        bgshot(cv, t, 'bc_hq', t0, m1, 0.20); a = on(t, t0 + 0.1); title(cv, '丹纳赫：1990 年到现在', a, WHITE, P(380, 210), P(66, 72)); x0, x1 = P(90, 180), P(990, 1740); f = lambda y: x0 + (x1 - x0) * (y - 1990) / 38.0; g = 1990 + 38 * lin(t, t0 + 0.3, WT('b4', '换到了第五位') + 0.6); CC = (SKY, TEAL, LAV if 'LAV' in globals() else (0.72, 0.62, 0.95), ORANGE if 'ORANGE' in globals() else (0.95, 0.62, 0.35), GOLD)
        for i, (n, y) in enumerate(CEO):
            ye = CEO[i + 1][1] if i < 4 else 2028; k = clamp((g - y) * 2)
            if k <= 0: continue
            yy = P(520, 320) + i * P(120, 78); L = layer(); rect(L, f(y), yy - P(26, 22), max(f(y) + 30, f(min(ye, g)) - 4), yy + P(26, 22), r=10); fill(cv, L, CC[i], a * k); right = i < 2
            label(cv, '%s  %d' % (n, y), (f(ye) + 14) if right else (f(y) - 26), yy, P(42, 42), WHITE, a * k, 'sans_black', 'l' if right else 'r')
        k = on(t, WT('b4', '这套做法') - 0.1); band(cv, t, x0, x1, P(1180, 760), P(34, 30), k, 1.0, 3, GOLD, 4, k=ease(lin(t, WT('b4', '这套做法') - 0.1, WT('b4', '这套做法') + 0.8))); label(cv, '这套做法，一直没丢', CX, P(1270, 838), P(60, 60), GOLD, k, 'sans_black'); return
    if t < m2:
        bgshot(cv, t, 'st_teach', m1, m2, 0.24); a = on(t, m1); n = 25 * lin(t, WT('b4', '最上面的') - 0.1, WT('b4', '二十五个人') + 0.5); num(cv, CX, P(440, 270), '25', '个人', a * on(t, WT('b4', '最上面的') - 0.1), P(150, 150), pre='最上面'); C_ = P(5, 9); dx, dy = P((170, 128), (156, 150)); folks(cv, CX - (C_ - 1) * dx / 2, P(640, 430), C_, 25, dx, dy, P(100, 100), a, lambda i: (GOLD if i == 0 and t > WT('b4', '包括') - 0.1 else mix(GDIM, WHITE, clamp(n - i)), 1)); label(cv, '包括 CEO', CX, P(1262, 838), P(56, 54), GOLD, on(t, WT('b4', '包括') - 0.1), 'sans_black'); return
    if t < m3: shot(cv, t, 'st_teach', m2, m3); low(cv, t, m2 + 0.1, '亲自教课，两周以上', '每年', size=P(80, 100), grad=GOLDG, col=GOLD); return
    shot(cv, t, 'meeting' if has('meeting') else 'mt_big', m3, t1); low(cv, t, m4 - 1.2 if m4 - 1.2 > m3 else m3 + 0.1, '两位创始人，还守在董事会', '丹纳赫', size=P(72, 88))


def stock(cv, t, n, a, x0, y0, c_=6, r_=4, dx=140, dy=128, s=112, col=(0.86, 0.62, 0.34)):
    """仓库里的货：一箱 = 5 天的量"""
    for i in range(c_ * r_):
        r, c = divmod(i, c_); r = r_ - 1 - r; k = clamp(n - i); x, y = x0 + c * dx, y0 + r * dy; icon(cv, 'inventory_2', x, y, s, mix(GDIM, col, k), a * (0.35 + 0.65 * k))
    L = layer()
    for r in range(r_): line(L, (x0 - dx * 0.55, y0 + r * dy + s * 0.50), (x0 + (c_ - 0.45) * dx, y0 + r * dy + s * 0.50), 5)
    stroke_layer(cv, L, (0.42, 0.47, 0.56), a)


STK = P((190, 640, 6, 4, 140, 140, 116), (240, 330, 6, 4, 140, 136, 116))
def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('b5', w) - 0.1 for w in ('有意思的是', '正是从丹纳赫', '以前，仓库', '九年多以后', '它的故事')]
    if t < m1: shot(cv, t, 'wh_worker', t0, m1); low(cv, t, t0 + 0.2, 'Wiremold', '美国的一家老公司，做电线线槽', size=P(104, 128)); return
    if t < m3:
        bgshot(cv, t, 'wh_rack', m1, m3, 0.24); (ax, y), (bx, y_) = P(((CX, 520), (CX, 980)), ((500, 460), (1420, 460))); w, h = P(640, 620), P(230, 260); k, k2 = on(t, m1 + 0.1), on(t, m2)
        card(cv, ax - w / 2, y - h / 2, ax + w / 2, y + h / 2, mix(SKY, INK, 0.84), 0.95 * k2, SKY, r=26, w=4, glow=0.4); label(cv, '丹纳赫', ax, y, P(80, 88), WHITE, k2, 'sans_black'); card(cv, bx - w / 2, y_ - h / 2, bx + w / 2, y_ + h / 2, mix(GOLD, INK, 0.84), 0.95 * k, GOLD, r=26, w=4, glow=0.4); label(cv, 'Wiremold', bx, y_, P(80, 84), WHITE, k, 'sans_black'); u = ease(lin(t, m2 + 0.1, m2 + 1.1))
        if VERT: x, yy = CX, y + h / 2 + 60 + (y_ - y - h - 120) * u; mote(cv, x, yy, 26, k, GOLD); label(cv, 'CEO 伯恩', x + 60, yy, 60, GOLD, k, 'sans_black', 'l')
        else: x, yy = ax + w / 2 + 70 + (bx - ax - w - 140) * u, y - 40; mote(cv, x, yy, 26, k, GOLD); label(cv, 'CEO 伯恩', CX, y + 190, 52, GOLD, k, 'sans_black')
        return
    if t < m5:
        bgshot(cv, t, 'wh_rack', m3, m5, 0.20); a = on(t, m3); u = ease(lin(t, m4 + 0.2, HIT['w3'] + 0.5)); n = 24 * ease(lin(t, m3, m3 + 0.8)) if t < m4 else 24 - 20 * u; stock(cv, t, n, a, *STK); q = xfade(t, HIT['w3'] - 0.1); S = ((None, '4', '个月左右', q[0] * on(t, HIT['m4'] - 0.1), PINK, REDG), (None, '3', '个星期左右', q[1], GOLD, GOLDG))
        xx, yy = P((CX, 470), (1440, 560)); title(cv, '货在仓库里，要放多久？', a, WHITE, P(320, 190), P(62, 60), P(CX, 590)); label(cv, '周转一遍', P(CX - 250, 1440), P(470, 400), P(54, 56), WHITE, a, 'sans_black'); num(cv, P(CX + 150, 1440), yy, '4', '个月左右', S[0][3], P(120, 190), 50, REDG, PINK); num(cv, P(CX + 150, 1440), yy, '3', '个星期左右', S[1][3], P(120, 190), 50); label(cv, '九年多以后', 1440, 700, 48, GOLD, q[1], 'sans_bold') if not VERT else None
        source(cv, '每箱代表 5 天的货；资料：伯恩，精益企业研究院', a); return
    shot(cv, t, 'st_write', m5, t1); low(cv, t, m5 + 0.1, '学丰田的榜样', '写进了书里', size=P(96, 116), grad=GOLDG, col=GOLD)


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b6', w) - 0.1 for w in ('二零零二年', '新东家', '不到三年', '那本书')]
    if t < m3: cut(cv, t, [(t0, 'of_tab', {}), (m1, 'hall', dict(off=2)), (m2, 'mt_talk', {})], m3); low(cv, t, t0 + 0.2, '卖给一家法国公司', '2000 年', te=m1); low(cv, t, m1 + 0.1, '伯恩和几位高管，陆续退休', '2002 年起', te=m2, size=P(68, 84)); low(cv, t, m2 + 0.05, '换上了自己的人', '新东家'); return
    if t < m4:
        bgshot(cv, t, 'wh_rack', m3, m4, 0.20); a = on(t, m3); u = ease(lin(t, m3 + 0.3, HIT['back'] + 0.6)); stock(cv, t, 4 + 17 * u, a, *STK); title(cv, '不到三年', a, PINK, P(320, 190), P(62, 60), P(CX, 590)); label(cv, '周转一遍', P(CX - 260, 1440), P(470, 400), P(54, 56), WHITE, a, 'sans_black'); num(cv, P(CX + 150, 1440), P(470, 560), '3–4', '个月', on(t, WT('b6', '三四个月') - 0.15), P(130, 190), 50, REDG, PINK); source(cv, '每箱代表 5 天的货；资料：伯恩，精益企业研究院', a); return
    g = WT('b6', '有人以为') - 0.1; shot(cv, t, 'st_write', m4, t1, off=4, gain=0.85 - 0.51 * on(t, g - 0.35, 0.3), cap=t < g - 0.3); low(cv, t, m4 + 0.1, '那本书的作者', '鲍勃·埃米利亚尼', te=g - 0.2); quote(cv, P(60, 300), P(410, 250), P(1020, 1620), P(['“有人以为，做上几年，', '它就会刻进公司的骨子里。', '可它没有。”'], ['“有人以为，做上几年，', '它就会刻进公司的骨子里。可它没有。”']), ['“And guess what? It doesn’t stick.”'], '鲍勃·埃米利亚尼，2007 年访谈', on(t, g - 0.15, 0.3), t, g, size=P(70, 78), esize=P(50, 54), hl=(2,) if VERT else (1,))


def s_b7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('b7', w) - 0.1 for w in ('丹纳赫每次', '别人照旧', 'Wiremold换掉' if False else '换掉的，', '再加上', '新来的人，')]
    cv[:] = np.asarray(INK, np.float32) * 0.8; g1 = ease(lin(t, m1 + 0.2, m1 + 0.8)); g2 = ease(lin(t, m3 + 0.1, m3 + 0.7)); g3 = ease(lin(t, m4 + 0.1, m4 + 0.8)); sy = 1 - ease(lin(t, m5 - 0.3, m5 + 1.0)); lit1 = 1 - 0.45 * on(t, m3 - 0.3) * (1 - 0) * (1 if t < 1e9 else 0); foc = on(t, m1); f2 = on(t, m3 - 0.3)
    A1 = 1 - 0.55 * f2; A2 = 1 - 0.55 * foc * (1 - f2)
    half2(cv, t, 0, 1.0, [('full', 1 - g1), ('baton', g1)], A1); half2(cv, t, 1, sy, [('full', 1 - g2), ('baton', g2 * (1 - g3)), ('front', g2 * g3)], A2)
    y0, y1 = P((774, 1384 - 36), (806, 806)); x0, x1 = P((CX, CX), (476, 1444)); tb = on(t, t0 + 0.2) * (1 - on(t, m1 - 0.3, 0.25)); q = seq(t, [m1 + 0.05, m2 + 0.05], 0.36, m3 - 0.25)
    label(cv, '丹纳赫：留住了', x0, y0, P(56, 58), GOLD, tb, 'sans_black'); label(cv, 'Wiremold：没留住', x1, y1, P(56, 58), PINK, tb, 'sans_black')
    label(cv, '丹纳赫：只换指挥', x0, y0, P(56, 58), WHITE, q[1] if len(q) > 1 else 0, 'sans_black'); label(cv, '别人照旧演，他也信这一套', x0, y0, P(56, 56), GOLD, q[2] if len(q) > 2 else 0, 'sans_black')
    r = seq(t, [m3 + 0.05, m5 + 0.05], 0.36); label(cv, 'Wiremold：指挥 ＋ 一排首席', x1, y1, P(56, 56), WHITE, r[1], 'sans_black'); label(cv, '新来的人，习惯另一种演法', x1, y1, P(56, 56), PINK, r[2], 'sans_black')


def half2(cv, t, i, sync, st, gain):
    """半屏乐团（可在两张静帧间换人）"""
    x0, y0, x1, y1 = _HB[i]; tmp = np.zeros_like(cv); o = Orc(P(0.98, 1.0), raw=True); o.draw(tmp, st, 1.0, gain); waves(tmp, t + 3 * i, o, min(1, gain * 1.05), sync, 1.2)
    if VERT: im = tmp[840 - 267:840 + 267, :]
    else: sc = 952 / 1560; im = cv2.warpAffine(tmp, np.float32([[sc, 0, 476 - 960 * sc], [0, sc, 330 - 430 * sc]]), (952, 710), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    h_ = y1 - y0; e = _smooth(np.clip(np.minimum(np.arange(h_), np.arange(h_)[::-1]) / 70, 0, 1)).astype(np.float32)[:, None, None]; reg = cv[y0:y1, x0:x1]; reg *= 1 - e; reg += im * e


def s_b8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('b8', w) - 0.1 for w in ('二零一零年', '是一种别人', '他和芒格', '二零二六年', '他在第一封', '不过', '真正的考验')]
    if t < m1: shot(cv, t, 'brk_25', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '伯克希尔', '也走到了这一关', size=P(110, 130)); return
    if t < m4:
        if t < m2: shot(cv, t, 'buffett_2015', m1, m2, z=(1.02, 1.07)); low(cv, t, m1 + 0.1, '伯克希尔还有一项优势', '巴菲特，2010 年致股东信', size=P(76, 92)); return
        shot(cv, t, 'buffett_2015' if t < m3 else 'munger', m2 if t < m3 else m3, m4, z=(1.04, 1.1), gain=P(0.72, 0.40) if t < m3 else P(0.74, 0.62), cap=False, fit=t >= m3); a = on(t, m2); XC = P(CX, 660); y = P(945, 380)
        if VERT: cv *= 1 - 0.72 * _smooth(np.clip((np.arange(H, dtype=np.float32)[:, None, None] - 760) / 240, 0, 1))      # 字放在脸下面
        big(cv, '别人很难复制的文化', XC, y, P(98, 124), a, GOLD, GOLDG); label(cv, 'hard-to-duplicate culture', XC, y + P(110, 120), P(58, 64), WHITE, a, 'corm_med'); label(cv, '他和芒格离开以后，也会原样留下来', XC, y + P(270, 290), P(56, 66), WHITE, on(t, m3 + 0.05), 'sans_black'); source(cv, '资料：伯克希尔 2010 年致股东信', a); return
    if t < m5: deep(cv, t); a = on(t, m4); y = P(620, 400); label(cv, '2026 年 1 月，接任 CEO', CX, y - P(150, 150), P(52, 54), GOLD, a, 'sans_bold'); big(cv, '格雷格·阿贝尔', CX, y, P(130, 156), a, WHITE); label(cv, 'Greg Abel', CX, y + P(130, 144), P(66, 74), (0.8, 0.84, 0.9), a, 'corm_med'); return
    if t < m6: shot(cv, t, 'brk_hq', m5, m6, gain=0.36, cap=False); quote(cv, P(60, 330), P(480, 300), P(1020, 1590), P(['“文化，是我们', '最珍贵的资产。”'], ['“文化，是我们最珍贵的资产。”']), P(['“Our culture is', 'our most treasured asset.”'], ['“Our culture is our most treasured asset.”']), '格雷格·阿贝尔，2025 年度致股东信', on(t, m5, 0.3), t, WT('b8', '文化是我们') - 0.1, size=P(84, 88), esize=P(54, 58), hl=(P(1, 0),)); return
    if t < m7: shot(cv, t, 'buffett_2015', m6, m7, z=(1.08, 1.13)); low(cv, t, m6 + 0.15, '还是董事长', '巴菲特，现在', size=P(104, 124)); return
    shot(cv, t, 'brk_25', m7, t1, z=(1.12, 1.18), gain=0.62); low(cv, t, m7 + 0.05, '真正的考验，才刚开始', size=P(82, 104), grad=GOLDG, col=GOLD)


def s_b9(cv, t, t0, t1):
    m1, m2 = WT('b9', '是长在一个人') - 0.1, WT('b9', '还是长在') - 0.1; g = ease(lin(t, m2, m2 + 0.7)); o = orch_plain(cv, t, t0, t1, 'full', 0.45 + 0.5 * g, (1.0, 1.05)); s_ = SEAT['baton']; x, y = o.p(s_['x'], s_['y']) if isinstance(s_, dict) else o.p(*s_); mote(cv, x, y - P(20, 14), 34, on(t, t0 + 0.2) * (1 - 0.6 * g), GOLD); waves(cv, t, o, g, 1.0, 1.15, k0=1.02 * g); under(cv, '长在一个人身上？', fade(t, m1, m2 - 0.02, 0.3, 0.2), WHITE, P(88, 100)); under(cv, '还是一群人身上？', on(t, m2 + 0.08), GOLD, P(88, 100))
