# 第 20 期分镜 · 引子（o1–o5）+ 片名 + 01 一湖的冰（p1–p9）
NX, NY, NS = P(56, 96), P(1186, 744), P(150, 160)          # 实拍上左下大数字的位置
def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o1', '一家在丹麦', '叫乐高', '那一年', '连自己的')
    if t < m2: cut(cv, t, [(0, 'lb_e', dict(off=1.0)), (m1, 'lb_boy', {})], m2); low(cv, t, 1.3, '北欧，有两家公司', '2004 年', te=m1 - 0.02); low(cv, t, m1 + 0.05, '一家做积木', '丹麦'); return
    if t < m3: shot(cv, t, 'lg_st1', m2, m3, z=(1.03, 1.09)); low(cv, t, m2 + 0.05, '乐高', '丹麦'); return
    if t < m4: shot(cv, t, 'lg_pile', m3, m4, gain=0.8); q = pop(t, WT('o1', '亏了大约') - 0.05); nlab(cv, '2004 年，净亏损', q[1]); num(cv, NX, NY, '−18', '亿丹麦克朗', q[1], NS, anchor='l', grad=REDG, col=PINK, pre='约 '); return
    shot(cv, t, 'lgl_in', m4, t1); low(cv, t, m4 + 0.1, '连乐高乐园，都准备卖掉')


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('o2', '叫诺基亚', '同一年', '到了二零零七', '差不多就有四部', '美国的', '标题问道', '还有谁')
    if t < m1: shot(cv, t, 'nk_mid', t0, m1); low(cv, t, t0 + 0.2, '一家做手机', '芬兰'); return
    if t < m2: shot(cv, t, 'nk_3310', m1, m2, z=(1.02, 1.12)); low(cv, t, m1 + 0.05, '诺基亚', '芬兰'); return
    if t < m3: shot(cv, t, 'nk_evo', m2, m3); q = pop(t, WT('o2', '三十二亿') - 0.05); num(cv, NX, NY, '32', '亿欧元', q[1], NS, anchor='l', pre='净赚 '); return
    if t < m5:
        deep(cv, t); a = on(t, m3 + 0.05, 0.3) * (1 - on(t, m5 - 0.25, 0.22)); title(cv, '全世界每卖出十部手机', a, WHITE, P(330, 200), P(66, 72)); k = [on(t, m4 + 0.05 + 0.16 * i) if i < 4 else 0 for i in range(10)]; cols, dx, h, y0, dy = P(5, 10), P(184, 158), P(300, 290), P(590, 470), P(350, 0)
        for i in range(10): r_, c = divmod(i, cols); barphone(cv, CX + (c - (cols - 1) / 2) * dx, y0 + r_ * dy, h, k[i], a * on(t, m3 + 0.15 + 0.05 * i))
        q = pop(t, m4 + 0.6); label(cv, '约四部，是诺基亚', CX, P(1200, 730), P(78, 80), SKY, a * q[1], 'sans_black'); source(cv, '2007 年第四季度，公司估计的全球份额约 40%；诺基亚业绩公告', a); return
    if t < m6: shot(cv, t, 'n95_all', m5, m6); low(cv, t, m5 + 0.1, '上了《福布斯》封面', '2007 年 11 月'); return
    shot(cv, t, 'n95_f', m6, t1, gain=0.30, cap=False); a = on(t, m6, 0.3); title(cv, '《福布斯》封面标题', a, GOLD, P(400, 250), P(50, 50)); Y = P(600, 400); q = pop(t, m7)
    big(cv, '十亿用户，', CX, Y, P(130, 140), a, WHITE)
    if VERT: big(cv, '还有谁追得上', CX, Y + 180, 130, q[1], GOLD, GOLDG); big(cv, '这位手机之王？', CX, Y + 340, 130, q[1] * on(t, HIT['king'] - 0.2), GOLD, GOLDG)
    else: big(cv, '还有谁追得上这位手机之王？', CX, Y + 180, 120, q[1], GOLD, GOLDG)
    label(cv, 'One billion customers—can anyone catch the cell phone king?', CX, P(1130, 720), P(36, 42), (0.78, 0.81, 0.86), a * on(t, m6 + 0.5), 'corm_med'); source(cv, '封面文字，2007 年 11 月 12 日；此处用排版重现', a)


def s_o3(cv, t, t0, t1):
    m1, m2, m3 = M('o3', '让你选一家', '赌它', '你会选谁'); deep(cv, t); a = on(t, t0 + 0.05, 0.3); B = [(50, 300, 1030, 760), (50, 850, 1030, 1310)] if VERT else [(90, 180, 900, 800), (1020, 180, 1830, 800)]
    for (x0, y0, x1, y1), k, s, sb, c in zip(B, ('lg_pile', 'nk_4'), ('乐高', '诺基亚'), ('正亏着钱', '正是手机之王'), (GOLD, SKY)):
        panel(cv, k, t, x0, y0, x1, y1, a, t0, t1, edge=c, r=24); L = layer(); rect(L, x0, y0, x1, y1, r=24); fill(cv, L, (0, 0, 0), a * 0.42); big(cv, s, (x0 + x1) / 2, (y0 + y1) / 2 - 30, P(110, 120), a, WHITE); label(cv, sb, (x0 + x1) / 2, (y0 + y1) / 2 + P(80, 90), P(50, 52), c, a, 'sans_black')
    q = pop(t, m3); X, Y = CX, P(805, 490); L = layer(); circle(L, (X, Y), P(66, 78) * q[0], fill=True); fill(cv, L, INK, q[1]); L = layer(); circle(L, (X, Y), P(66, 78) * q[0], 5); stroke_layer(cv, L, GOLD, q[1], glow=0.8); big(cv, '?', X, Y - 2, P(90, 104), q[1], GOLD, GOLDG)


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('o4', '二零一三年', '卖给微软', '而乐高', '是二零零四年的', '营业利润')
    if t < m3: cut(cv, t, [(t0, 'nk_hand', {}), (m1, 'nk_mid', {}), (m2, 'ms_center', {})], m3); low(cv, t, m1 + 0.1, '诺基亚，卖掉了手机业务', '2013 年 9 月宣布', te=m2 - 0.02); low(cv, t, m2 + 0.03, '买家：微软'); return
    if t < m3 + 1.1: shot(cv, t, 'lg_st2', m3, m3 + 1.1); low(cv, t, m3 + 0.05, '而乐高'); return
    if t < m5:
        s0 = m3 + 1.1; bgshot(cv, t, 'lg_col', s0, m5, 0.10); a = on(t, s0, 0.25); title(cv, '乐高一年的收入', a, WHITE, P(330, 190), P(66, 70)); k = ease(lin(t, m4 - 0.2, m4 + 1.1))
        bars(cv, [(62.95, '63 亿', '2004 年', (0.62, 0.66, 0.74), on(t, s0 + 0.15)), (835.3, '835 亿', '2025 年', GOLD, k)], P(120, 520), P(960, 1400), P(1180, 780), P(600, 440), 835.3, a, size=P(76, 78), lsize=P(50, 50)); q = pop(t, WT('o4', '十三倍') - 0.05); stamp(cv, '13 倍', P(350, 740), P(720, 440), q[1], (0.80, 0.52, 0.16), P(92, 96)); source(cv, '单位：丹麦克朗；乐高集团 2008、2025 年年报', a); return
    shot(cv, t, 'lg_win', m5, t1); q = on(t, m5 + 0.2); nlab(cv, '2025 年，营业利润', q); num(cv, NX, NY, '220', '亿丹麦克朗', q, NS, anchor='l')


def s_o5(cv, t, t0, t1):
    w = M('o5', '有牌子', '有工厂', '有卖到'); m4, m5, m6 = M('o5', '哪一样看上去', '昨天的护城河', '我们又能不能')
    if t < m4:
        cut(cv, t, [(t0, 'nk_prog', {}), (w[0], 'nk_phone', {}), (w[1], 'mach1', {}), (w[2], 'port_m', {})], m4)
        for i, s in enumerate(('有牌子', '有工厂', '有卖到全世界的渠道')): low(cv, t, w[i] + 0.03, s, '当年的诺基亚', te=(w + [m4])[i + 1] - 0.02)
        return
    if t < m5:
        deep(cv, t); a = on(t, m4, 0.25); title(cv, '哪一样，都像是护城河', a, WHITE, P(350, 210), P(70, 76)); rows3(cv, t, [('verified', '牌子', m4 - 1, SKY), ('factory', '工厂', m4 - 1, SKY), ('public', '全世界的渠道', m4 - 1, SKY)], P(560, 370)); return
    shot(cv, t, 'imelt', m5, t1, off=9.0, z=(1.0, 1.06)); low(cv, t, m5 + 0.1, '为什么今天失效了？', '昨天的护城河', te=m6 - 0.02); low(cv, t, m6 + 0.05, '能不能早一点看出来？', col=GOLD)


def s_title(cv, t, t0, t1):
    shot(cv, t, 'crackv', t0, t1, z=(1.02, 1.10), cap=False, shade=0.6, gain=0.50); u = lin(t, t0, t0 + 0.5); a = fade(t, t0 - 0.2, t1, 0.25, 0.4); s = 1.10 - 0.10 * eout(u); X, Y = CX, P(600, 390); _shade(cv, P(60, 330), Y - 110, P(1020, 1590), Y + P(400, 380), 0.45 * a)
    big(cv, '昨天的护城河', X, Y, P(136, 140), a, WHITE, scale=s); big(cv, '为什么今天失效了？', X, Y + P(176, 180), P(112, 150), a, GOLD, GOLDG, scale=s, glow=0.5); label(cv, '创造性破坏与优势衰减', X, Y + P(330, 336), P(58, 60), WHITE, a * on(t, t0 + 0.5, 0.5), 'serif_semi', track=0.04)
    if t < t0 + 0.35: cv += 0.30 * (1 - ease(lin(t, t0, t0 + 0.35)))


def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p1', '十九世纪初', '冬天，美国', '会结很厚', '有个商人', '雇人把冰', '裹上锯末', '装上船', '卖到热的')
    cutlow(cv, t, [(t0, 'lc_field', '一桩老生意', '两百年前'), (m1, 'wagon38', '家里，还没有电冰箱', '十九世纪初'), (m2, 'ic_pond', '波士顿附近的湖', '美国'), (m3, 'ic_rule', '冬天，会结很厚的冰'), (m4, 'tudor_m', '有个商人，叫图德', '弗雷德里克·图德', dict(fit=not VERT, z=(1.02, 1.08))), (m5, 'ic_saw', '锯成大块'), (m5 + 1.15, 'lc_saw', '锯成大块', None, dict(d=-1)), (m6, 'inside71', '裹上锯末，少化一点'), (m7, 'norway', '装上船'), (m8, 'dk_full', '卖到热的地方去', None, dict(col=GOLD))], t1)


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p2', '把一船冰', '船走了', '两次穿过', '出发的时候', '到岸的时候', '住在当地', '三天之内', '盖一座冰库')
    if t < m1: shot(cv, t, 'trophy', t0, m1, fit=not VERT, z=(1.02, 1.10), c0=(0.5, 0.40)); num(cv, NX, NY, '1833', '年', on(t, t0 + 0.3), NS, anchor='l'); return
    if t < m4:
        a = on(t, m1 - 0.02, 0.25); worldmap(cv, t, a); R = _route(0); u = ease(lin(t, m1 + 0.5, m4 - 0.5)); yq = mxy(0, 0)[1]; e = on(t, m3 - 0.1); path(cv, [(0, yq), (W, yq)], PINK, a * (0.25 + 0.65 * e), 1.0, 3, 0.3, dash=12); label(cv, '赤道', P(130, 200), yq - 36, P(40, 40), PINK, a * (0.3 + 0.7 * e), 'sans_black')
        path(cv, R, (0.42, 0.52, 0.66), a * 0.7, 1.0, 3, 0.1, dash=9); path(cv, R, (0.70, 0.90, 1.0), a, max(0.004, u), 8, 0.9); p = ppos(R, max(0.004, u)); L = layer(); circle(L, p, 17, fill=True); fill(cv, L, WHITE, a); L = layer(); circle(L, p, 30, 4); stroke_layer(cv, L, SKY, a, glow=1.0)
        for lon, lat, s, d, k in ((-70.9, 42.3, '波士顿', P((-10, -62), (-110, 4)), 1.0), (88.4, 22.4, '加尔各答', P((-86, -64), (40, -56)), on(t, HIT['calc'] - 0.2))): x, y = mxy(lon, lat); L = layer(); circle(L, (x, y), 13, fill=True); fill(cv, L, GOLD, a * k); label(cv, s, x + d[0] + P(60, 0), y + d[1], P(52, 52), WHITE, a * k, 'sans_black')
        for lab_, ts, te in (('1833 年，一船冰，从波士顿运往印度', m1, m2 - 0.05), ('约四个月', m2, m3 - 0.05), ('两次穿过赤道', m3, m4)): f_ = fade(t, ts, te, 0.25, 0.2) if te < m4 else on(t, ts); title(cv, lab_, a * f_, WHITE if ts != m3 else GOLD, P(300, 180), P(56, 64) if len(lab_) > 8 else P(76, 80))
        source(cv, '航线为示意；地图：Natural Earth', a); return
    if t < m6:
        bgshot(cv, t, 'dk_side', m4, m6, 0.10); a = on(t, m4, 0.25); title(cv, '船上的冰', a, WHITE, P(330, 190), P(66, 70)); x0, x1, yb, hh = P(250, 620), P(830, 1300), P(1170, 780), P(700, 480); k = 1 - 0.36 * ease(lin(t, m5 - 0.5, m5 + 1.1)); icefill(cv, x0, yb - hh * k, x1, yb, a, t); path(cv, [(x0 - 60, yb - hh), (x1 + 60, yb - hh)], (0.7, 0.78, 0.9), a, 1.0, 3, 0.2, dash=10)
        u0, u1 = xfade(t, m5 - 0.1); yc = yb - hh * k / 2; _shade(cv, x0 + 60, yc - 90, x1 - 60, yc + 90, 0.5 * a); label(cv, '出发时', (x0 + x1) / 2, yc - P(76, 72), P(50, 50), WHITE, a * u0, 'sans_black'); big(cv, '约 180 吨', (x0 + x1) / 2, yc + 20, P(110, 104), a * u0, WHITE); label(cv, '到岸时', (x0 + x1) / 2, yc - P(76, 72), P(50, 50), WHITE, a * u1, 'sans_black'); big(cv, '还剩一多半', (x0 + x1) / 2, yc + 20, P(104, 104), a * u1, GOLD, GOLDG); source(cv, '图德日记，转引自《美国遗产》杂志；另有约 100 吨的说法', a); return
    cutlow(cv, t, [(m6, 'cc_st1', '当地的英国人，高兴坏了', '加尔各答'), (m7, 'cc_st3', '三天，就凑够了钱'), (m8, 'inside71', '专门盖一座冰库', None, dict(col=GOLD))], t1)


def s_p3(cv, t, t0, t1):
    w = M('p3', '要有湖', '要有船', '要懂得', '还要在热的'); m5, m6, m7 = M('p3', '图德被人', '往加尔各答', '一做就是')
    if t < w[0]: shot(cv, t, 'lc_canal', t0, w[0]); low(cv, t, t0 + 0.2, '这门生意，很难抢'); return
    if t < m5:
        deep(cv, t); a = on(t, w[0] - 0.05, 0.2); X = [(40, 300, 530, 770), (550, 300, 1040, 770), (40, 800, 530, 1270), (550, 800, 1040, 1270)] if VERT else [(110, 170, 940, 500), (980, 170, 1810, 500), (110, 530, 940, 860), (980, 530, 1810, 860)]
        for (x0, y0, x1, y1), k, s, ts in zip(X, ('ic_pond2', 'dk_side', 'lc_house', 'inside71'), ('要有湖', '要有船', '会让冰少化', '热的地方有冰库'), w): q = on(t, ts); card(cv, x0, y0, x1, y1, DARKC, a, LINE, r=20); panel(cv, k, t, x0, y0, x1, y1, a * q, ts, m5, edge=SKY, r=20); _shade(cv, x0 + 30, y1 - P(110, 96), x1 - 30, y1 - 24, 0.6 * a * q); label(cv, s, (x0 + x1) / 2, y1 - P(66, 58), P(56, 58), WHITE, a * q, 'sans_black')
        return
    if t < m6: shot(cv, t, 'ny_ice', m5, m6, fit=not VERT, z=(1.02, 1.10)); low(cv, t, m5 + 0.15, '人称「冰王」', '图德', col=GOLD); return
    cut(cv, t, [(m6, 'cc_tram', {}), (m7, 'dk_bow', {})], t1); low(cv, t, m6 + 0.1, '往加尔各答卖冰', te=m7 - 0.02); low(cv, t, m7 + 0.02, '一做，就是几十年', col=GOLD)


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p4', '机器来了', '一八七八年', '机器一开', '不用等冬天', '又过了几年', '从美国来的冰', '就在那里')
    if t < m2: shot(cv, t, 'icemach', t0, m2, z=(1.02, 1.12)); low(cv, t, m1, '机器来了', '可是', col=GOLD); return
    if t < m3: cut(cv, t, [(m2, 'cc_port', {}), (WT('p4', '成立了') - 0.1, 'icemach', dict(z=(1.25, 1.32), c0=(0.30, 0.40)))], m3); nlab(cv, '加尔各答，有了造冰公司', on(t, m2 + 0.6)); num(cv, NX, NY, '1878', '年', on(t, m2 + 0.05), NS, anchor='l'); return
    cutlow(cv, t, [(m3, 'icube', '当地，就能出冰'), (m4, 'ic_road', '不用等冬天'), (WT('p4', '也不用等船') - 0.1, 'dk_mast', '也不用等船'), (m5, 'cc_ox', '又过了几年'), (m6, 'lc_ship2', '从美国来的冰'), (m7, 'imelt', '卖不动了', None, dict(off=17.0, col=PINK))], t1)


def s_p5(cv, t, t0, t1):
    m1, m2, m3 = M('p5', '没有。', '到了冬天', '变了的')
    cutlow(cv, t, [(t0, 'ic_line', '湖，做错了什么？'), (m1, 'ic_pond', '没有'), (m2, 'ic_horse', '到了冬天，照样结冰'), (m3, 'cc_st2', '变了的，是那座城', '几个月船程以外', dict(col=GOLD))], t1)


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p6', '一样东西', '还因为客人', '优势，是一段', '就是你和', '哪怕你', '只要第二', '照样会没')
    if t < m1: shot(cv, t, 'imelt2', t0, m1); low(cv, t, t0 + 0.2, '优势，到底是什么？'); return
    if t < m2: cut(cv, t, [(m1, 'pay', {}), (WT('p6', '不光是因为') - 0.1, 'coins', dict(off=4.0))], m2); low(cv, t, m1 + 0.1, '能让你多赚钱', te=WT('p6', '不光是因为') - 0.12); low(cv, t, WT('p6', '不光是因为') - 0.05, '不光因为它好'); return
    deep(cv, t); a = on(t, m2, 0.3); up = ease(lin(t, m6, m7 + 0.5)); v2 = 0.34 + 0.61 * up; k1, k2 = ease(lin(t, m2 + 0.1, m2 + 0.8)), ease(lin(t, m2 + 0.6, m2 + 1.4)); xa, xb, y1, y2, w_ = gapfig(cv, t, a, 0.95, v2, k1, k2, on(t, m3))
    S = [('离了你，找不到差不多的', WHITE), ('优势，是一段差距', GOLD), ('你一步都没有退', WHITE), ('第二选择，追上来了', ORANGE), ('这段差距，没了', PINK)]
    for (s, c), f_ in zip(S, seq(t, [m3, m5, m6, m7 + 0.4])): title(cv, s, a * f_, c, P(330, 180), P(74, 76))


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p7', '差得越多', '天气，就是', '天气一变暖', '有的冰', '上一期讲的', '人们还是', '它的冰')
    te = _r3info('pair_' + _o)['base']
    if t < m2: k = ease(lin(t, m1 - 0.1, m2 - 0.4)); grow(cv, t, 1.5 + 5.5 * k); say(cv, t, HIT['ice'] - 0.05, ['一段差距', '= 一块冰'], te=m1 - 0.05); say(cv, t, m1, ['差得越多', '冰越厚']); return
    if t < te:
        k = ease(lin(t, m3, te + 0.6)); ice(cv, t, 1.7 - 0.85 * k); a = on(t, m2); u0, u1 = xfade(t, m3 - 0.05); X = P(CX, 1610); icon(cv, 'device_thermostat', X, P(330, 330), P(110, 130), mix(SKY, RED, k), a)
        for u, L_, c in ((u0, ('天气 = 技术', '和客人的习惯'), WHITE), (u1, ('天气一变暖', '冰就会变薄'), PINK)): [label(cv, s, X, P(440, 460) + i * P(92, 100), P(66, 68), c, a * u, 'sans_black') for i, s in enumerate(L_)]
        return
    if t < m5:
        r3d(cv, t, 'pair'); a = on(t, te + 0.15); title(cv, '有的冰', a if VERT else 0, WHITE, 380, 60)
        for k_, s, c, ts in (('a', '化得快', PINK, te), ('b', '化得慢', SKY, WT('p7', '有的化得慢') - 0.1)): x, y = pt('pair', k_); label(cv, s, x + P(0, 10), y - 110 if VERT else 156, P(64, 68), c, on(t, ts), 'sans_black')
        return
    shot(cv, t, P('br19_v', 'br19_h'), m5, t1, z=(1.0, 1.07)); low(cv, t, m5 + 0.2, '快一百年了，人们还要过河', '第 19 期的老桥', te=m7 - 0.02, size=P(70, 84)); low(cv, t, m7 + 0.02, '它的冰，化得很慢', col=GOLD)


def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('p8', '热的地方', '就越有人去', '新东西', '经济学家', '把这叫作', '他在一九四二', '这种竞争', '不是老公司', '而是它们')
    if t < m1: ice(cv, t, 1.7 - 0.5 * lin(t, t0 + 2, m1)); say(cv, t, t0 + 0.3, ['冰越厚，越有人', '想让它化掉']); return
    if t < m3: cutlow(cv, t, [(m1, 'cc_man', '冰，卖得越好'), (m2, 'icemach', '越有人琢磨造冰的机器')], m3); return
    if t < m4: x = WT('p8', '把旧东西') - 0.1; cut(cv, t, [(m3, 'tv_old', {}), (m3 + 0.9, 'mb_type', {}), (x + 0.3, 'phone_boy', {})], m4); low(cv, t, m3 + 0.05, '新的，把旧的顶下去'); return
    if t < m6: shot(cv, t, 'schump', m4, m6, fit=not VERT, z=(1.02, 1.08), c0=(0.5, 0.42), gain=P(0.9, 1.0)); low(cv, t, m4 + 0.1, '熊彼特', '经济学家', te=m5 - 0.02); low(cv, t, m5 + 0.05, '创造性破坏', '熊彼特的说法', col=GOLD, size=P(120, 130)); return
    doc(cv, t, 'schum', m6, m7 + 8, m7 + 0.1, w=P(0.80, 0.62), cap='熊彼特《资本主义、社会主义与民主》第七章，1942 年', dur=1.8); q0 = fade(t, WT('p8', '真正要紧') - 0.05, m8 - 0.04, 0.25, 0.2); q1, q2 = on(t, m8), on(t, m9)
    label(cv, '真正要紧的竞争', CX, P(1090, 690), P(58, 66), (0.80, 0.83, 0.88), q0, 'sans_black'); label(cv, '来自新产品、新技术', CX, P(1190, 790), P(76, 88), WHITE, q0 * on(t, WT('p8', '来自新产品') - 0.1), 'sans_black')
    label(cv, '打击的，不是利润的边角', CX, P(1090, 690), P(58, 66), (0.80, 0.83, 0.88), q1, 'sans_black'); label(cv, '而是它们的根基和性命', CX, P(1190, 790), P(76, 88), GOLD, q2, 'sans_black')


def s_p9(cv, t, t0, t1):
    m1, m2, m3 = M('p9', '是不够的', '我们先看看', '再学三个问题')
    if t < m2: shot(cv, t, 'icube', t0, m2, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '只知道昨天有多强，不够'); return
    shot(cv, t, 'imelt', m2, t1, off=5.0, z=(1.0, 1.05), gain=0.62); a = on(t, m2, 0.3)
    for i, (s, ts, c) in enumerate((('先看：冰，是怎么没的', m2, WHITE), ('再学：三个问题，早点看出来', m3, GOLD))): label(cv, s, CX, P(1070, 640) + i * P(120, 124), P(66, 80), c, on(t, ts), 'sans_black')
