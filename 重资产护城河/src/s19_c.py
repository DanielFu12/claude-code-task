# 第 19 期分镜 · 04 第三问：养得起吗（c1–c8）+ 05 斜对面的停车场（g1–g7）
def s_c1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c1', '那座老桥', '一九二九年十一月', '美国股市', '第二年', '收费比桥', '碰上大萧条'); b = _r3info('thin_' + _o); te = b['base'] if b else m6
    if t < m1: ask(cv, t, 2, on(t, t0 + 0.05), t0 + 0.2); return
    if t < m2: shot(cv, t, 'am_ont' if VERT else 'am_two', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.2, '头十五年，就是一个提醒', '那座老桥自己', size=P(74, 88)); return
    if t < m3: zoomst(cv, t, 'old29', m2, m3); num(cv, P(56, 96), P(1186, 744), '1929', '年 11 月', on(t, m2 + 0.1), P(150, 160), anchor='l'); return
    if t < m4: shot(cv, t, 'ny_sky', m3, m4); low(cv, t, m3 + 0.05, '股市刚刚崩盘'); return
    if t < te: cut(cv, t, [(m4, 'ar_tunin', {}), (WT('c1', '公路隧道') - 0.1, 'ar_tun', {})], te); low(cv, t, m4 + 0.2, '河底，开通了公路隧道', '第二年，1930 年', te=m5 - 0.02, size=P(74, 88)); low(cv, t, m5 + 0.03, '收费，比桥便宜'); return
    r3d(cv, t, 'thin', shade=0.75); low(cv, t, m6 + 0.2, '过桥的车，一年比一年少', '大萧条头几年', size=P(74, 88))


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c2', '通车才两年', '债主们', '一直等到', '一九四四年', '这时候', '十五年了'); b = _r3info('jc2_' + _o); s0 = b['base'] if b else m3
    if t < m1: shot(cv, t, 'am_post', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '造桥的钱，一大笔是借的'); return
    if t < s0:
        bgshot(cv, t, 'am_post', m1, s0, 0.16); a = on(t, m1, 0.3); title(cv, '头十五年', a, WHITE, P(340, 200)); None if VERT else tline(cv, t, a, [(0.02, '1929', '通车', m1, WHITE), (0.02 + 0.96 * 2 / 15, '1931', ['付不起利息', '通车才两年'], WT('c2', '付不起') - 0.1, PINK), (0.02 + 0.96 * 10 / 15, '1939', ['债券', '换成股票'], m2 + 0.2, SKY), (0.98, '1944', '', t1 + 9, GOLD)], x0=260, x1=1660, y=480, k=ease(lin(t, m1, m1 + 0.8)), size=62)
        if VERT:
            x = 200; Y0, Y1 = 500, 1240; L = layer(); line(L, (x, Y0), (x, Y0 + (Y1 - Y0) * ease(lin(t, m1, m1 + 0.8))), 7); stroke_layer(cv, L, LINE, a)
            for u, yr, s, ts, c in ((0, '1929', '通车', m1, WHITE), (0.30, '1931', '付不起利息了', WT('c2', '付不起') - 0.1, PINK), (0.72, '1939', '债券，换成了股票', m2 + 0.2, SKY)):
                q = on(t, ts); y = Y0 + (Y1 - Y0) * u
                if q > 0.003: L = layer(); circle(L, (x, y), 17, fill=True); fill(cv, L, c, a * q); big(cv, yr, x + 60, y - 6, 88, a * q, c, None, 'l'); label(cv, s, x + 60, y + 78, 54, WHITE, a * q, 'sans_black', 'l')
        return
    r3d(cv, t, 'jc2', shade=0.75); a = on(t, s0 + 0.1); C = (SKY, TEAL, GOLD)
    for i, s in enumerate(('还债', '修桥', '分红')): x, y = pt('jc2', 'b%d' % i); label(cv, s, x, y + P(66, 26), P(52, 54), C[i], a, 'sans_black')
    q = on(t, m4); f1, f2 = xfade(t, m5, 0.4); big(cv, '1944', CX, P(380, 200), P(170, 124), q * f1, GOLD, GOLDG); label(cv, '股东第一次分到红利', CX, P(510, 294), P(60, 50), WHITE, q * f1, 'sans_black'); label(cv, '已经通车', CX, P(350, 178), P(60, 50), WHITE, f2, 'sans_black'); big(cv, '15 年', CX, P(480, 266), P(150, 110), f2 * on(t, m6 - 0.3), GOLD, GOLDG)


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c3', '最难的那些年', '重资产最难', '往往是年轻', '钱一下子', '要很多年', '熬不过去')
    if t < m1: shot(cv, t, 'am_e', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '1979 年接手的老板'); return
    if t < m2: zoomst(cv, t, 'old29', m1, m2, z=(1.12, 1.18), gain=0.8); low(cv, t, m1 + 0.1, '前面的人，已经熬过去了', '最难的那些年', size=P(74, 88)); return
    if t >= m6: shot(cv, t, 'bb_walk', m6, t1); low(cv, t, m6 + 0.1, '熬不过去', te=WT('c3', '越老越值钱') - 0.15); low(cv, t, WT('c3', '越老越值钱') - 0.1, '就等不到越老越值钱', col=GOLD); return
    deep(cv, t); a = on(t, m2, 0.3); title(cv, '重资产，难在年轻的时候', a, WHITE, P(330, 190), P(66, 70)); x0, x1 = P(90, 240), P(990, 1680); yz = P(700, 440); H1 = P(430, 340); r = lambda u: (-u / 0.10 if u < 0.10 else -1 + 1.0 * ((u - 0.10) / 0.62) ** 1.18 if u < 0.72 else 0.62 * ((u - 0.72) / 0.28) ** 1.1)
    L = layer(); line(L, (x0, yz), (x1, yz), 4); stroke_layer(cv, L, LINE, a); label(cv, '不赚不亏', x0 - 14, yz - P(38, 34), P(38, 40), MUTE, a, 'sans_black', 'l'); k = 0.10 * ease(lin(t, m4 - 0.1, m4 + 0.8)) + 0.90 * ease(lin(t, m5 - 0.1, m6 - 0.5)); N = 200; P1 = [(x0 + (x1 - x0) * u, yz - H1 * r(u)) for u in np.linspace(0, max(k, 0.001), max(2, int(N * k)))]
    for seg, c in ((lambda u: u <= 0.721, PINK), (lambda u: u >= 0.719, GOLD)):
        Q = [p for p in P1 if seg((p[0] - x0) / (x1 - x0))]
        if len(Q) > 1: path(cv, Q, c, a, 1.0, 9, 0.6)
    if k > 0.001: L = layer(); circle(L, P1[-1], 15, fill=True); stroke_layer(cv, L, GOLD if k > 0.72 else PINK, a, glow=0.9)
    label(cv, '钱，一下子花出去', x0 + P(150, 150), yz + H1 + P(56, 50), P(46, 48), PINK, on(t, m4 + 0.3), 'sans_black', 'l'); label(cv, '很多年，才收得回来', x0 + (x1 - x0) * 0.60, yz + H1 * P(0.24, 0.60), P(42, 48), WHITE, on(t, m5 + 0.5), 'sans_black', 'r' if VERT else 'l') if not VERT else label(cv, '很多年，才收得回来', x1, yz + H1 * 0.74, 46, WHITE, on(t, m5 + 0.5), 'sans_black', 'r')
    label(cv, '示意', x1, yz + H1 + P(130, 50), 24, MUTE, a, 'sans_med', 'r')


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c4', '还是那家', '买下它的', '比账上提的', '一共多出了')
    if t < m1: shot(cv, t, 'rl_tie', t0, m1); low(cv, t, t0 + 0.4, '熬过来了，也不能坐着收钱', size=P(72, 88)); return
    if t < m2: cut(cv, t, [(m1, 'bn_c', dict(z=(1.02, 1.08))), (WT('c4', '巴菲特') + 0.2, 'rl_freight', {})], m2); low(cv, t, m1 + 0.1, 'BNSF 铁路', '伯克希尔旗下', te=WT('c4', '巴菲特') + 0.18); low(cv, t, WT('c4', '巴菲特') + 0.25, '巴菲特的年度信', '2023 年'); return
    if t < m4: doc(cv, t, 'brk22', m2, m4, m3 - 0.2, w=P(0.90, 0.93), cap='伯克希尔 2023 年股东信'); low(cv, t, m2 + 0.3, '买下它的 14 年', te=m3 - 0.02); low(cv, t, m3 + 0.03, '花的钱，比折旧多出'); return
    shot(cv, t, 'rl_crane', m4, t1); num(cv, P(56, 96), P(1186, 744), '220', '亿美元', on(t, WT('c4', '两百二十') - 0.1), P(160, 170), anchor='l', pre='多出 ')


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c5', '麻烦就', '账上摊的', '换铁轨', '付的却是', '东西总的来说', '所以老资产')
    if t < m1:
        deep(cv, t); a = on(t, t0, 0.3); title(cv, '折旧', a, GOLD, P(340, 200), P(96, 96)); x0, x1 = P(90, 300), P(990, 1620); y = P(620, 420); k = ease(lin(t, WT('c5', '一年一年') - 0.2, m1 - 0.5)); label(cv, '当年买设备的钱', CX, y - P(110, 96), P(56, 58), WHITE, a, 'sans_black'); n = 10; u = (x1 - x0) / n
        for i in range(n):
            q = ease(clamp(k * (n + 2) / 1.0 - i, 0, 1.6) / 1.6); xa = x0 + i * u; yy = y + P(330, 260) * q; L = layer(); rect(L, xa + 4 * q + 0, yy - 34, xa + u - 4 * q, yy + 34, r=max(2, 8 * q)); fill(cv, L, mix(SKY, GOLD, q), a)
        label(cv, '一年摊一份，算进成本', CX, y + P(330, 260) + P(120, 106), P(56, 58), GOLD, on(t, WT('c5', '一年一年') + 0.4), 'sans_black'); return
    if t < m3: shot(cv, t, 'calc1', m1, m3); low(cv, t, m2 + 0.05, '账上，按当年的价钱', col=SKY); return
    if t < m5: cut(cv, t, [(m3, 'rl_rail', dict(off=3.5)), (WT('c5', '换车头') - 0.05, 'rl_train', {}), (m4, 'steel1', {})], m5); low(cv, t, m3 + 0.05, '换铁轨，换车头', te=m4 - 0.02); low(cv, t, m4 + 0.03, '付的，是今天的价钱', col=PINK); return
    deep(cv, t); a = on(t, m5, 0.3); title(cv, '同样一段铁轨（示意）', a, WHITE, P(330, 190), P(62, 64)); k = ease(lin(t, m5 + 0.2, m5 + 1.4)); X0, X1, YB, HM = P(110, 330), P(970, 1130), P(1120, 780), P(560, 420); xa, xb = X0 + (X1 - X0) * 0.25, X0 + (X1 - X0) * 0.75; w = P(230, 230); h1 = HM * 0.40; h2 = HM * (0.40 + 0.52 * k)
    for x, h, c, s, v in ((xa, h1, SKY, '当年的价钱', '账上摊的'), (xb, h2, PINK, '今天的价钱', '真正要付的')): L = layer(); rect(L, x - w / 2, YB - h, x + w / 2, YB, r=10); fill(cv, L, c, a); label(cv, v, x, YB - h - P(44, 40), P(48, 50), c, a, 'sans_black'); label(cv, s, x, YB + P(50, 48), P(46, 48), WHITE, a, 'sans_black')
    L = layer(); line(L, (X0, YB), (X1, YB), 4); stroke_layer(cv, L, LINE, a); q = on(t, m6)
    if VERT: label(cv, '账面利润，比真能拿走的多', CX, 1270, 62, GOLD, on(t, WT('c5', '往往比') - 0.1), 'sans_black')
    else: label(cv, '账面利润', 1500, 420, 74, WHITE, q, 'sans_black'); label(cv, '比真能拿走的多', 1500, 530, 74, GOLD, on(t, WT('c5', '往往比') - 0.1), 'sans_black')


def s_c6(cv, t, t0, t1):
    m1, m2 = M('c6', '光是为了', '不是什么好事'); doc(cv, t, 'brkm', t0, t1, m1 + 0.4, w=P(0.90, 0.93), cap='伯克希尔 2023 年股东信', dur=2.4); low(cv, t, m1 + 0.2, '光维持，就得比折旧多花', te=m2 - 0.12, size=P(76, 90)); low(cv, t, m2 - 0.08, '对股东，不是好事', col=PINK)


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('c7', '修桥的钱', '过桥费也得', '过老桥', '二零二一年', '到了二零二六', '河底的隧道', '旁边又没有', '不想交', '就得绕')
    if t < m1: shot(cv, t, 'am_c', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '那怎么，才养得起？'); return
    if t < m3: cut(cv, t, [(m1, 'bb_cable', {}), (m2, 'am_cus', dict(z=(1.02, 1.08)))], m3); low(cv, t, m1 + 0.05, '修桥的钱，在涨', te=m2 - 0.02); low(cv, t, m2 + 0.03, '过桥费，也得涨得上去', size=P(78, 92)); return
    if t < m6:
        bgshot(cv, t, 'am_trk', m3, m6, 0.14); a = on(t, m3, 0.3); title(cv, '大卡车，按车轴收费', a, WHITE, P(330, 190)); truck(cv, CX, P(710, 486), P(760, 640), a, lit=5 * ease(lin(t, WT('c7', '按车轴') - 0.1, WT('c7', '按车轴') + 1.0)))
        k = ease(lin(t, m5 + 0.2, WT('c7', '也要十五') + 0.1)); q1, q2 = on(t, m4), on(t, WT('c7', '也要十五') - 0.05); xa, xb = P(270, 560), P(790, 1360); y = P(900, 640); label(cv, '2021 年', xa, y, P(52, 54), MUTE, q1, 'sans_black'); big(cv, '5 美元', xa, y + P(130, 110), P(120, 120), on(t, WT('c7', '只收五') - 0.1), WHITE); label(cv, '2026 年初，办了卡', xb, y, P(48, 54), MUTE, on(t, m5), 'sans_black'); z = pop(t, WT('c7', '十五美元') - 0.1); big(cv, '15 美元', xb, y + P(130, 110), P(130, 130), z[1], GOLD, GOLDG, scale=z[0]); garrow(cv, (P(462, 790), y + P(130, 110)), (P(545, 1090), y + P(130, 110)), on(t, m5 + 0.2), a, LINE, 8, 28); label(cv, '一个车轴，过一次', CX, y + P(270, 224), P(46, 46), WHITE, q1, 'sans_black'); source(cv, '老桥卡车过桥费，《底特律新闻》2026 年 3 月', a, y=P(1318, None)); return
    if t < m7:
        deep(cv, t); a = on(t, m6, 0.3); title(cv, '河底隧道，限高 3.8 米', a, WHITE, P(330, 190)); X, Yb = P(CX, 1200), P(1060, 800); H_ = P(420, 380); hw = P(300, 330); L = layer(); cv2.ellipse(L, (int(X), int(Yb - H_ + hw * 0.55)), (int(hw), int(hw * 0.55)), 0, 180, 360, 1.0, -1); rect(L, X - hw, Yb - H_ + hw * 0.55, X + hw, Yb); fill(cv, L, (0.02, 0.022, 0.03), a); L = layer(); cv2.ellipse(L, (int(X), int(Yb - H_ + hw * 0.55)), (int(hw), int(hw * 0.55)), 0, 180, 360, 1.0, 16); line(L, (X - hw, Yb), (X - hw, Yb - H_ + hw * 0.55), 16); line(L, (X + hw, Yb), (X + hw, Yb - H_ + hw * 0.55), 16); stroke_layer(cv, L, (0.55, 0.59, 0.67), a, glow=0.1); L = layer(); line(L, (P(60, 200), Yb + 6), (P(1020, 1720), Yb + 6), 8); stroke_layer(cv, L, LINE, a)
        ks = ease(lin(t, m6 + 0.2, m6 + 2.0)); yh = Yb - P(300, 270); z_ = 0.55 + 0.45 * ks; ht = P(338, 304) * z_; wt_ = ht * 0.62; hot = clamp((ht - (Yb - yh)) / 20.0); aa = a * on(t, m6 + 0.2); G = _e.GMASK; _e.GMASK = None
        box(cv, X - wt_ / 2, Yb - ht, X + wt_ / 2, Yb - 0.10 * ht, (0.72, 0.76, 0.82), aa, 12); box(cv, X - wt_ * .40, Yb - ht * .52, X + wt_ * .40, Yb - ht * .28, (0.12, 0.15, 0.20), aa, 8); [box(cv, X + d * wt_ - 0.13 * wt_, Yb - 0.16 * ht, X + d * wt_ + 0.13 * wt_, Yb, (0.06, 0.065, 0.08), aa, 8) for d in (-0.34, 0.34)]; [box(cv, X + d * wt_ - 12, Yb - 0.22 * ht, X + d * wt_ + 12, Yb - 0.17 * ht, LAMP, aa, 4) for d in (-0.36, 0.36)]
        if hot > 0.01: box(cv, X - wt_ / 2, Yb - ht, X + wt_ / 2, yh, RED, aa * hot, 10)
        L = layer(); line(L, (X - hw, yh), (X + hw, yh), 7); stroke_layer(cv, L, RED, a * on(t, m6 + 0.4), glow=0.9); _e.GMASK = G; z = pop(t, WT('c7', '进不去') - 0.1); label(cv, '高一点的，进不去', *P((CX, 1190), (560, 540)), P(66, 70), PINK, z[1], 'sans_black'); source(cv, '示意。隧道公布的卡车限高：12 英尺 8 英寸', a); return
    if t < m8: zoomst(cv, t, 'q0', m7, m8); low(cv, t, m7 + 0.1, '旁边，又没有第二座'); return
    shot(cv, t, 'road_n', m8, t1); low(cv, t, m8 + 0.05, '不想交？', te=m9 - 0.02); low(cv, t, m9 + 0.03, '就得绕远路')


def s_c8(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('c8', '还完债', '修完东西', '还剩下多少', '剩得下', '剩不下'); b = _r3info('jc8_' + _o); s0 = b['base'] if b else t0
    if t < s0: shot(cv, t, 'coins', t0, s0); return
    r3d(cv, t, 'jc8', shade=0.75); a = on(t, s0 + 0.1); C = (SKY, TEAL, GOLD)
    for i, (s, m) in enumerate((('还债', m1), ('修桥', m2), ('剩下', m3))): x, y = pt('jc8', 'b%d' % i); label(cv, s, x, y + P(66, 26), P(56, 58), mix(MUTE, C[i], on(t, m)), a, 'sans_black')
    f = fade(t, s0 + 0.2, m4, 0.3, 0.3); title(cv, '收来的钱，养得起它吗？', f, WHITE, P(350, 210), P(70, 74)); label(cv, '剩得下，老是本钱', CX, P(350, 210), P(78, 80), GOLD, fade(t, m4 + 0.1, m5, 0.3, 0.3), 'sans_black'); label(cv, '剩不下，老是包袱', CX, P(350, 210), P(78, 80), PINK, on(t, m5 + 0.1), 'sans_black')


def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('g1', '医院的斜对面', '假设老板', '场地是', '不用再交')
    if t < m1: shot(cv, t, 'clinic', t0, m1); low(cv, t, WT('g1', '城里有') - 0.1, '城里，有一家医院'); return
    if t < m2: shot(cv, t, 'lot1', m1, m2); low(cv, t, m1 + 0.1, '一块露天停车场', '医院斜对面'); return
    zoomst(cv, t, 'lotf', m2, t1, z=(1.0, 1.06), shade=0.8); low(cv, t, m2 + 0.05, '老板，姓周', '假设', te=m3 - 0.02); low(cv, t, m3 + 0.03, '场地早就置下了', '手续齐全', te=m4 - 0.02); low(cv, t, m4 + 0.03, '不用再交租金', '手续齐全'); source(cv, '为说明道理设的例子', on(t, m2 + 0.1))


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g2', '路边随便停', '今天', '早上八点', '停一次车', '车位自己', '没有，地上', '还磨淡了'); b = _r3info('lot_' + _o); te = b['base'] + b['n'] / FPS if b else m4
    if t < te: r3d(cv, t, 'lot', shade=0.8); f1, f2 = xfade(t, m2, 0.4); A = on(t, t0 + 0.1); q1 = fade(t, m1, m2 - 0.05, 0.3, 0.2); q2 = on(t, m3 + 0.1); X = P(60, 100); Y = P(262, 142); plate(cv, X, Y, X + P(404, 500), Y + P(148, 158) + P(80, 86) * max(on(t, m1 - 0.3), 0) * A, A); label(cv, '20 年前', X + 30, Y + 76, P(84, 96), WHITE, f1 * on(t, t0 + 0.1), 'sans_black', 'l'); label(cv, '今天', X + 30, Y + 76, P(84, 96), GOLD, f2, 'sans_black', 'l'); label(cv, '没有人当回事', X + 30, Y + P(176, 186), P(42, 50), WHITE, q1, 'sans_black', 'l'); label(cv, '不到八点，就停满', X + 30, Y + P(176, 186), P(42, 50), WHITE, q2, 'sans_black', 'l'); return
    if t < m5: shot(cv, t, 'pay', te, m5); low(cv, t, te + 0.05, '停一次，也贵多了'); return
    zoomst(cv, t, 'lotf', m5, t1, z=(1.15, 1.35), shade=0.6); low(cv, t, m5 + 0.05, '车位，自己变好了吗？', te=m6 - 0.05); low(cv, t, m6 + 0.05, '地上的线，还磨淡了')


def s_g3(cv, t, t0, t1):
    m1, m2 = M('g3', '四周早就', '得先拆')
    if t < m1: ask(cv, t, 0, on(t, t0 + 0.05), t0 + 0.15); return
    if t < m2: shot(cv, t, 'top1', m1, m2); low(cv, t, m1 + 0.1, '四周，早就盖满了楼'); return
    shot(cv, t, 'dig1', m2, t1); low(cv, t, m2 + 0.05, '得先拆房子', col=GOLD)


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('g4', '收费的办法', '从手写', '到刷卡', '再到扫码', '车，也从', '慢慢换成', '可是不管')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), t0 + 0.15); return
    if t < m7: cut(cv, t, [(m1, 'sign1', {}), (m3, 'pay', dict(off=3.0)), (m4, 'ph_scroll', {}), (m5, 'gas1', {}), (m6, 'ev1', {})], m7); low(cv, t, m1 + 0.05, '手写小票', '收费的办法', te=m3 - 0.02); low(cv, t, m3 + 0.02, '刷卡', '收费的办法', te=m4 - 0.02); low(cv, t, m4 + 0.02, '扫码', '收费的办法', te=m5 - 0.02); low(cv, t, m5 + 0.03, '烧油的', '来停的车', te=m6 - 0.02); low(cv, t, m6 + 0.03, '用电的', '来停的车'); return
    shot(cv, t, 'cars1', m7, t1); low(cv, t, m7 + 0.1, '总得找个地方停', '到了医院门口', col=GOLD)


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g5', '隔几年', '占不了', '三个问题', '这块水泥地', '真的是越老'); b = _r3info('jg5_' + _o); s0 = b['base'] if b else m1; te = b['base'] + b['n'] / FPS if b else m3
    if t < s0: ask(cv, t, 2, on(t, t0 + 0.05), t0 + 0.15); return
    if t < te:
        r3d(cv, t, 'jg5', shade=0.75); a = on(t, s0 + 0.1)
        for i, (s, c) in enumerate((('养它的钱', SKY), ('剩下的', GOLD))): x, y = pt('jg5', 'b%d' % i); label(cv, s, x, y + P(66, 26), P(56, 58), c, a, 'sans_black')
        title(cv, '停车场，一年的账', a, WHITE, P(350, 210), P(70, 74)); label(cv, '示意', P(1020, 1800), P(1338, 846), 24, MUTE, a, 'sans_med', 'r'); return
    if t < m4: deep(cv, t); T = [te + 0.05, te + 0.35, te + 0.65]; check3(cv, t, on(t, te, 0.25), [1, 1, 1], tick=T); return
    zoomst(cv, t, 'lotf', m4, t1, z=(1.0, 1.06), gain=0.7); low(cv, t, m4 + 0.05, '这块水泥地', te=m5 - 0.05); low(cv, t, m5, '真的，越老越值钱', col=GOLD, size=P(84, 100))


def s_g6(cv, t, t0, t1):
    m0, m1, m2, m3, m4, m5 = M('g6', '他怕三件事', '第一件', '第二件', '磕坏了', '赔的钱', '第三件')
    if t < m1: zoomst(cv, t, 'lotf', t0, m1, z=(1.06, 1.12), gain=0.6); low(cv, t, t0 + 0.2, '老周，怕什么呢？', te=m0 - 0.02); low(cv, t, m0 + 0.05, '他怕三件事', col=GOLD); return
    if t < m2: cut(cv, t, [(m1, 'dig1', dict(off=2.0)), (WT('g6', '地下车库') - 0.1, 'garage1', {})], m2); low(cv, t, m1 + 0.4, '医院自己挖了车库', '第一怕'); return
    if t < m5: cut(cv, t, [(m2, 'tb_wheel', {}), (m3, 'fix_lift', {}), (m4, 'cash1', dict(off=2.6))], m5); low(cv, t, m2 + 0.3, '舍不得修', '第二怕', te=m3 - 0.02); low(cv, t, m3 + 0.03, '磕坏了人家的车', '第二怕', te=m4 - 0.02); low(cv, t, m4 + 0.03, '赔的，比修的还多', '第二怕'); return
    shot(cv, t, 'hosp2', m5, t1); low(cv, t, m5 + 0.3, '医院，搬走了', '第三怕', col=PINK)


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g7', '车位一个也', '只是没有', '所以，值钱', '一是四周', '二是每天'); b = _r3info('gone_' + _o); te = max(m3, 0) if b else m3
    if t < te: r3d(cv, t, 'gone', shade=0.8); X = P(60, 100); Y = P(262, 142); plate(cv, X, Y, X + P(404, 500), Y + P(116, 132), on(t, m1 + 0.05)); g1_, g2_ = xfade(t, m2, 0.4); label(cv, '车位，一个没少', X + 30, Y + P(58, 66), P(50, 60), WHITE, g1_ * on(t, m1 + 0.05), 'sans_black', 'l'); label(cv, '没有人来了', X + 30, Y + P(58, 66), P(50, 60), PINK, g2_, 'sans_black', 'l'); return
    bgshot(cv, t, 'cars1', te, t1, 0.13); a = on(t, te, 0.3); title(cv, '值钱的，不光是水泥地', a, WHITE, P(350, 220), P(72, 76)); rows3(cv, t, [('location_on', '很难，再腾出第二块地', m4, TEAL), ('directions_walk', '每天，都有人来看病', m5, GOLD)], P(560, 400), P(280, 230), size=P(64, 70))
