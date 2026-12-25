# 第 19 期分镜 · 引子（o1–o5）+ 片名 + 01 涨价的不是桥（p1–p10）
def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('o1', '河上有一座桥', '一九二九年', '花了两千', '它不归政府', '车开过去')
    if t < m1:
        shot(cv, t, 'am_aer', t0, m1, z=(1.02, 1.10)); a, b = on(t, WT('o1', '底特律') - 0.1), on(t, WT('o1', '加拿大') - 0.1)
        for s, sub, x, y, k in (('底特律', '美国', P(240, 520), P(1000, 640), a), ('温莎', '加拿大', P(800, 1380), P(560, 330), b)): big(cv, s, x, y, P(84, 88), k, WHITE); label(cv, sub, x, y + P(78, 80), P(42, 42), GOLD, k, 'sans_black')
        return
    if t < m2: shot(cv, t, 'am_a', m1, m2, z=(1.02, 1.10)); low(cv, t, m1 + 0.1, '大使桥', '底特律河上'); return
    if t < m3: shot(cv, t, 'am_1929', m2, m3, z=(1.02, 1.10)); num(cv, P(56, 96), P(1186, 744), '1929', '年通车', on(t, m2 + 0.05), P(150, 160), anchor='l'); return
    if t < m4: shot(cv, t, 'am_r2', m3, m4, z=(1.02, 1.09)); num(cv, P(56, 96), P(1186, 744), '2350', '万美元', on(t, m3 + 0.05), P(150, 160), anchor='l', pre='造价 '); return
    if t < m5: shot(cv, t, 'am_sign', m4, m5, z=(1.02, 1.10)); low(cv, t, m4 + 0.1, '一座私人的桥'); return
    shot(cv, t, 'am_cus', m5, t1, z=(1.02, 1.10)); low(cv, t, m5 + 0.1, '过一次，交一次钱', col=GOLD)


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('o2', '花了大约', '三十多年以后', '大约有六千万', '就算把这些', '不到两年的'); mb = _r3info('years_' + _o); te = mb['base'] + mb['n'] / FPS if mb else m3
    if t < te:
        r3d(cv, t, 'years', shade=0.75); k = ease(lin(t, m2, WT('o2', '一年收的') + 0.1)); yr = int(round(1979 + 33 * k)); a = on(t, t0 + 0.25); big(cv, str(yr), CX, P(370, 270), P(170, 180), a, GOLD, GOLDG)
        label(cv, '卡车老板买下这座桥', CX, P(500, 396), P(54, 52), WHITE, fade(t, WT('o2', '把它买了') - 0.1, m2, 0.3, 0.25), 'sans_black'); num(cv, P(56, 640), P(1190, 800), '3000', '万美元', fade(t, m1 + 0.1, m2, 0.3, 0.25), P(140, 150), anchor='l', pre='约 '); return
    bgshot(cv, t, 'am_trk', te, t1, 0.12); a = on(t, te, 0.25); X0, X1, YB, HM = P(80, 420), P(1000, 1500), P(1150, 790), P(640, 460); xa, xb = X0 + (X1 - X0) * 0.27, X0 + (X1 - X0) * 0.73; w = P(270, 290); vmax = 12000.0
    title(cv, '当年的买价，和一年收的过桥费', fade(t, te, m4, 0.25, 0.25), WHITE, P(320, 190), P(58, 62)); title(cv, '扣掉物价上涨，再比一次', on(t, m4 + 0.05), GOLD, P(320, 190), P(62, 66)); k1 = ease(lin(t, m4 + 0.2, m4 + 1.2)); v1 = 3000 + 6500 * k1; q = ease(lin(t, m5, m5 + 0.8)); hh = lambda v: HM * v / vmax
    L = layer(); rect(L, xa - w / 2, YB - hh(v1), xa + w / 2, YB, r=10); fill(cv, L, (0.46, 0.52, 0.62), a); L = layer(); rect(L, xb - w / 2, YB - hh(6000), xb + w / 2, YB, r=10); fill(cv, L, GOLD, a)
    if q > 0.01: L = layer(); rect(L, xb - w / 2, YB - hh(6000) - 8 - hh(6000) * q + 8, xb + w / 2, YB - hh(6000) - 8, r=10); fill(cv, L, mix(GOLD, INK, 0.45), a)
    L = layer(); line(L, (X0, YB), (X1, YB), 4); stroke_layer(cv, L, LINE, a); label(cv, '当年买价', xa, YB + 50, P(46, 46), WHITE, a, 'sans_black'); label(cv, '一年的过桥费', xb, YB + 50, P(46, 46), WHITE, a, 'sans_black')
    u0, u1 = xfade(t, m4 + 0.65, 0.5); big(cv, '约 3000 万', xa, YB - hh(3000) - P(50, 46), P(56, 56), a * u0 * (1 if k1 < 0.4 else 0), WHITE); big(cv, '约 9500 万', xa, YB - hh(v1) - P(50, 46), P(56, 56), a * on(t, m4 + 1.15), WHITE)
    big(cv, '约 6000 万', xb, YB - hh(6000) / 2, P(52, 56), a, (0.12, 0.08, 0.03)); label(cv, '第二年', xb, YB - hh(6000) * 1.5, P(50, 52), (0.12, 0.08, 0.03), a * on(t, m5 + 0.7), 'sans_black', shadow=0)
    source(cv, '单位：美元。过桥费是收入，不是利润，约 2012 年；买价按美国物价指数折算；《彭博商业周刊》', a)


def s_o3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('o3', '四川长虹', '规划总投资', '七年以后', '六成多的', '只作价')
    if t < m1: shot(cv, t, 'fac1', t0, m1); low(cv, t, t0 + 0.2, '再看一座厂'); return
    if t < m2: x = WT('o3', '等离子屏幕') - 0.1; cut(cv, t, [(m1, 'mach1', {}), (x, 'pdp_103', dict(z=(1.02, 1.1)))], m2); low(cv, t, m1 + 0.1, '四川长虹', '2007 年', te=x); low(cv, t, x + 0.05, '等离子屏幕', '一种大尺寸的平板电视'); return
    if t < m3: shot(cv, t, 'site3', m2, m3); num(cv, P(56, 96), P(1186, 744), '6.75', '亿美元', on(t, m2 + 0.05), P(150, 160), anchor='l', pre='规划总投资 ' if not VERT else '规划投资 '); return
    bgshot(cv, t, 'pdp_wall', m3, t1, 0.12); a = on(t, m3, 0.3); title(cv, '七年以后', a, GOLD, P(330, 200), P(70, 74)); X, Y, R = P(CX, 560), P(660, 520), P(220, 220); k = ease(lin(t, m4 - 0.3, m4 + 0.7))
    L = layer(); circle(L, (X, Y), R, 58); stroke_layer(cv, L, (0.34, 0.37, 0.44), a); L = layer(); k <= 0.01 or cv2.ellipse(L, (int(X), int(Y)), (int(R), int(R)), -90, 0, 360 * 0.6148 * k, 1.0, 58, cv2.LINE_AA); stroke_layer(cv, L, SKY, a, glow=0.4); label(cv, '转让股权', X, Y - 46, P(44, 44), WHITE, a, 'sans_black'); big(cv, '61.48%', X, Y + 30, P(76, 80), on(t, m4 + 0.2), SKY, BLUEG)
    z = pop(t, m5); X2 = P(CX, 1310); label(cv, '只作价', X2, P(990, 400), P(56, 60), WHITE, z[1], 'sans_black'); big(cv, '6420 万元', X2, P(1090, 520), P(120, 136), z[1], GOLD, GOLDG, scale=z[0]); label(cv, '人民币', X2, P(1190, 630), P(50, 52), GOLD, z[1], 'sans_black'); source(cv, '公司公告，2014 年 11 月，《每日经济新闻》。这家屏幕厂当时连年亏损', a)


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('o4', '又大又重', '一座桥', '后来越来越', '一座厂', '就卖不出'); deep(cv, t); a = on(t, t0, 0.3); B = [(50, 300, 1030, 780), (50, 830, 1030, 1310)] if VERT else [(80, 180, 940, 850), (980, 180, 1840, 850)]
    for i, ((x0, y0, x1, y1), k, c, ts, s1, tu, s2) in enumerate(zip(B, ('am_f', 'mach1'), (GOLD, PINK), (m2, m4), ('五十岁才转手', '前后才七年'), (m3, m5), ('越来越能挣钱', '卖不出什么价钱'))):
        dim = 0.55 * (on(t, m2) - on(t, m4)) if i == 1 else 0.55 * on(t, m4) * (1 - on(t, m5 + 0.6)); panel(cv, k, t, x0, y0, x1, y1, a, t0, t1, edge=mix(LINE, c, on(t, ts)), r=24); L = layer(); rect(L, x0, y0, x1, y1, r=24); fill(cv, L, (0, 0, 0), a * (0.42 * on(t, ts) + dim * 0.6))
        w = '又大又重，搬不走'; label(cv, w, (x0 + x1) / 2, y1 - P(60, 70), P(56, 56), WHITE, a * fade(t, m1, m2 - 0.05, 0.3, 0.25), 'sans_black'); yc = (y0 + y1) / 2
        big(cv, s1, (x0 + x1) / 2, yc - P(80, 80), P(84, 84), a * on(t, ts), WHITE); label(cv, s2, (x0 + x1) / 2 - P(40, 40), yc + P(60, 60), P(72, 72), c, a * on(t, tu), 'sans_black'); q = ease(lin(t, tu + 0.2, tu + 1.0)); X = (x0 + x1) / 2 + P(300, 320); d = 60 if i == 0 else -60
        garrow(cv, (X, yc + P(60, 60) + d), (X, yc + P(60, 60) - d), q, a * on(t, tu), c, 12, 40)


def s_o5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('o5', '手机', '汽车', '家电', '为什么有些', '一家公司', '算不算有')
    L_ = [(t0, 'pay', {}), (m1, 'ph_scroll', {}), (m2, 'junk1', {}), (m3, 'tv_old', {}), (m4, 'bn_d', dict(z=(1.04, 1.10))), (WT('o5', '反而') - 0.1, 'pyl3', {}), (m5, 'ref1', {}), (m6, 'steelbr', {})]
    cut(cv, t, L_, t1); low(cv, t, m1, '越用越不值钱', '手机、汽车、家电', te=m4 - 0.02); low(cv, t, WT('o5', '反而') - 0.05, '反而越老越值钱？', '有些资产', te=m5 - 0.02); low(cv, t, m5 + 0.15, '守着又重又老的家当', '一家公司', te=m6 - 0.02); low(cv, t, m6 + 0.03, '算不算有护城河？', col=GOLD)


def s_title(cv, t, t0, t1):
    shot(cv, t, P('am_eve', 'am_sun'), t0, t1, z=(1.02, 1.08), cap=False, shade=0.6, gain=P(0.75, 0.55)); u = lin(t, t0, t0 + 0.5); a = fade(t, t0 - 0.2, t1, 0.25, 0.4); s = 1.10 - 0.10 * eout(u); X, Y = P(CX, 960), P(560, 380); _shade(cv, P(60, 380), Y - 110, P(1020, 1540), Y + P(400, 400), P(0.5, 0.15) * a)
    big(cv, '为什么有些资产', X, Y, P(118, 128), a, WHITE, scale=s); big(cv, '越老越值钱？', X, Y + P(170, 176), P(150, 160), a, GOLD, GOLDG, scale=s, glow=0.5); label(cv, 'HALO 资产与物理壁垒', X, Y + P(320, 330), P(58, 60), WHITE, a * on(t, t0 + 0.5, 0.5), 'serif_semi', track=0.04)
    if t < t0 + 0.35: cv += 0.30 * (1 - ease(lin(t, t0, t0 + 0.35)))


def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p1', '不是古董', '也不是老酒', '古董摆着', '一座桥要是断了', '再老，', '我们说的')
    cutlow(cv, t, [(t0, P('vase1', 'vase1_h'), '不是古董', '先说清楚'), (m2, 'wine1', '也不是老酒', '先说清楚'), (m3, P('vase2', 'vase2_h'), '摆着不动，也有人收藏', '古董'), (m4, 'gh_sup', '桥要是断了'), (m5, 'am_cus2', '再老，也没人交过桥费'), (m6, 'am_drive', '还在干活的老东西', '我们说的，是', dict(col=GOLD))][0 if True else 0:], t1)


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p2', '钢会生锈', '路面会磨坏', '过上几十年', '那么，涨价'); b = _r3info('rust_' + _o); s0 = b['base'] if b else m1
    if t < s0: shot(cv, t, 'am_base', t0, s0, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '桥，不会越变越好'); return
    if t < m4: r3d(cv, t, 'rust', shade=0.75); low(cv, t, m1, '钢会生锈', te=m2 - 0.03); low(cv, t, m2, '路面会磨坏', te=m3 - 0.03); low(cv, t, m3, '它只会更旧'); return
    zoomst(cv, t, 'q0', m4, t1, gain=0.55); head2(cv, '那么，涨价的', '到底是什么？', on(t, m4 + 0.1), on(t, WT('p2', '到底是') - 0.1), P(380, 260), P(96, 104))


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('p3', '人工贵了', '材料贵了', '河两岸', '二零二六年', '合同造价', '新桥更大', '两个数不能', '就算扣掉', '还是老桥的')
    if t < m1: zoomst(cv, t, 'gst', t0, m1); z = pop(t, t0 + 0.15); big(cv, '是“再造一座”', CX, P(340, 220), P(116, 120), z[1], GOLD, GOLDG, scale=z[0]); return
    if t < m4: cutlow(cv, t, [(m1, 'weld3', '人工贵了'), (m2, 'steel1', '材料贵了'), (m3, 'dt_city', '两岸早就盖满了房子', None, dict(z=(1.02, 1.06)))], m4); return
    if t < m5: shot(cv, t, 'gh_jul', m4, m5, z=(1.02, 1.12)); low(cv, t, m4 + 0.2, '第二座桥，真的有了', '2026 年'); return
    if t < m6: shot(cv, t, 'gh_c', m5, m6, z=(1.02, 1.08)); num(cv, P(56, 96), P(1080, 640), '64', '亿加元', on(t, m5 + 0.05), P(150, 160), anchor='l'); num(cv, P(56, 96), P(1236, 790), '45', '亿美元', on(t, WT('p3', '约合') - 0.05), P(110, 120), anchor='l', pre='约合 ', col=WHITE, grad=None); return
    if t < m8: shot(cv, t, 'gh_aer', m6, m8, z=(1.02, 1.10)); low(cv, t, m6 + 0.05, '新桥更大，配套更全', te=m7 - 0.03); low(cv, t, m7, '两个数，不能硬比'); return
    bgshot(cv, t, 'gh_c', m8, t1, 0.12); a = on(t, m8, 0.3); title(cv, '扣掉近一百年的物价上涨', a, WHITE, P(320, 190), P(62, 64)); bars(cv, [(4.6, '约 4.6 亿', '老桥（折到 2026 年）', SKY, ease(lin(t, m8 + 0.2, m8 + 0.9))), (45, '约 45 亿', '新桥', GOLD, ease(lin(t, m8 + 0.7, m9)))], P(60, 360), P(1020, 1180), P(1170, 800), P(640, 470), 45, a, size=P(60, 60), lsize=P(42, 42), w=0.5)
    z = pop(t, m9 + 0.15); big(cv, '约 10 倍', P(300, 1470), P(560, 480), P(108, 140), z[1], GOLD, GOLDG, scale=z[0]); source(cv, '单位：美元。新桥造价含两岸口岸等配套；按美国物价指数折算', a)


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p4', '旁边就一直', '所以，老桥', '过桥费反倒', '这才是', '至于第二座')
    if t >= m5: shot(cv, t, 'gh_nite', m5, t1, z=(1.02, 1.09)); low(cv, t, m5 + 0.2, '第二座桥通了车，会怎样？', '后面再说', size=P(72, 84)); return
    zoomst(cv, t, 'gst', t0, m5, gain=0.40, z=(1.0, 1.05)); u = 1 - ease(lin(t, m4 - 0.35, m4 - 0.1))
    if u > 0:
        S_ = [('construction', '再造一座，越来越贵、越难', t0 + 0.2, SKY), ('location_on', '旁边一直没有第二座', m1, TEAL), ('trending_up', '过桥费，越涨越高', m3, GOLD)]; y0, gap, h = P(480, 300), P(270, 210), P(170, 140); x0, x1 = P(60, 420), P(1020, 1500)
        for i, (ic, s, ts, c) in enumerate(S_):
            k = on(t, ts); y = y0 + i * gap; card(cv, x0, y - h / 2, x1, y + h / 2, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k), 0.92 * u, mix(LINE, c, k), r=24, w=3, glow=0.4 * k); icon(cv, ic, x0 + 90, y, 76, mix(GDIM, c, k), u); label(cv, s, x0 + 150, y, P(56, 62), WHITE, k * u, 'sans_black', 'l')
            if i < 2: garrow(cv, (CX, y + h / 2 + 14), (CX, y + gap - h / 2 - 14), ease(lin(t, S_[i + 1][2] - 0.35, S_[i + 1][2])), u, GOLD, 8, 26)
    else: head2(cv, '老桥越老越值钱', '是因为难再造一座', on(t, m4), on(t, m4 + 0.8), P(400, 280), P(100, 108))


def s_p5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p5', '一九八六年', '照他的估计', '大概要', '结果，一共', '其中有一批', '五千美元', '最后当', '二十六美元')
    if t < m1: shot(cv, t, 'tx_loomw', t0, m1); low(cv, t, t0 + 0.4, '光是“再造很贵”，还不够'); return
    if t < m2: shot(cv, t, 'tx_hall', m1, m2); low(cv, t, m1 + 0.2, '巴菲特拍卖纺织厂的机器', '1986 年年初', size=P(70, 84)); return
    if t < m4: doc(cv, t, 'tex1', m2, m4, m2 + 0.6, w=P(1.0, 0.94), cap='伯克希尔 1985 年股东信'); num(cv, P(56, 96), P(1220, 760), '3000 万—5000', '万美元', on(t, m3 - 0.05), P(94, 110), anchor='l', pre=''); label(cv, '全部换成新的，大概要', P(56, 96) - 14, P(1110, 660), P(48, 50), WHITE, on(t, m2 + 0.9), 'sans_black', 'l'); return
    if t < m5: doc(cv, t, 'tex2', m4, m5, m4 + 0.3, w=P(1.0, 0.94), cap='伯克希尔 1985 年股东信'); num(cv, P(56, 96), P(1220, 760), '16', '万多美元', on(t, WT('p5', '十六万') - 0.1), P(140, 150), anchor='l', pre='一共只卖了 '); return
    if t < m6: shot(cv, t, 'tx_loom2', m5, m6); low(cv, t, m5 + 0.1, '其中一批织布机'); return
    bgshot(cv, t, 'tx_loom2', m6, t1, 0.13); a = on(t, m6, 0.25); label(cv, '一台织布机', CX, P(340, 210), P(62, 66), WHITE, a, 'sans_black'); k = on(t, m8); xa, xb = P(CX, 560), P(CX, 1360); ya, yb = P(560, 460), P(960, 460)
    label(cv, '五年前买来', xa, ya, P(52, 54), MUTE, a, 'sans_black'); big(cv, '5000 美元', xa, ya + P(110, 116), P(124, 128), a * (1 - 0.4 * k), WHITE); q = on(t, m7); label(cv, '当废品卖掉', xb, yb, P(52, 54), MUTE, q, 'sans_black'); z = pop(t, m8); big(cv, '26 美元', xb, yb + P(116, 116), P(150, 150), z[1], PINK, REDG, scale=z[0])
    garrow(cv, *(((CX, ya + 210), (CX, yb - 70)) if VERT else ((880, ya + 80), (1060, ya + 80))), ease(lin(t, m7, m7 + 0.4)), a, LINE, 8, 28); source(cv, '伯克希尔 1985 年股东信', a)


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p6', '可是靠它们', '所以，一件', '要看两个数', '一个是', '另一个是', '哪个小')
    if t < m1: shot(cv, t, 'tx_gear', t0, m1); low(cv, t, t0 + 0.3, '再造它们，要几千万'); return
    if t < m2: shot(cv, t, 'tx_man', m1, m2); low(cv, t, m1 + 0.1, '靠它们，挣不到钱了', col=PINK); return
    zoomst(cv, t, 'q0', m2, t1, gain=0.30); a = on(t, m2, 0.3); label(cv, '一件还在干活的老东西', CX, P(340, 200), P(62, 66), WHITE, a, 'sans_black'); label(cv, '今天值多少？', CX, P(440, 294), P(76, 78), GOLD, on(t, WT('p6', '今天值多少') - 0.1), 'sans_black'); pk = on(t, m6)
    two_gauge(cv, t, a, P(80, 380), P(1000, 1540), P(620, 440), 0.92 * ease(lin(t, m4, m4 + 1.0)), 0.42 * ease(lin(t, m5, m5 + 1.0)), k1=max(0.35, on(t, m4)) * on(t, m3), k2=max(0.35, on(t, m5)) * on(t, m3), pick=pk if t > m6 else 0, sz=P(54, 58), h=P(92, 84), dy=P(250, 200)); label(cv, '哪个小，就听哪个的', CX, P(1190, 846), P(72, 70), GOLD, pk, 'sans_black')


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p7', '织布机', '第二个数，几乎', '一样东西', '所以，重资产')
    if t >= m4: shot(cv, t, 'steelbr', m4, t1, gain=0.42, cap=False, z=(1.02, 1.08)); neq(cv, t, '重资产', '护城河', m4 + 0.25, WT('p7', '不等于') - 0.05, WT('p7', '护城河') - 0.1); return
    deep(cv, t); a = on(t, t0, 0.3); k2 = on(t, m1); hl = on(t, m3); x = P(80, 110); W1 = P(1000, 900); x2 = P(80, 1020); X2 = P(1000, 1810)
    two_gauge(cv, t, a, x, W1, P(430, 380), 0.90 * ease(lin(t, t0 + 0.2, t0 + 1.0)), 0.58 * ease(lin(t, t0 + 0.4, t0 + 1.2)), hd='老桥', sz=P(44, 46), h=P(66, 74), dy=P(165, 180)); two_gauge(cv, t, a * k2, x2, X2, P(930, 380), 0.80 * ease(lin(t, WT('p7', '只有第一个') - 0.1, WT('p7', '只有第一个') + 0.7)), 0.018 * on(t, m2), hd='织布机', sz=P(44, 46), h=P(66, 74), dy=P(165, 180))
    label(cv, '几乎是零', x2 + 60, P(930, 380) + P(165, 180) + P(44, 46) * 0.8 + P(33, 37), P(44, 46), PINK, on(t, m2 + 0.1) * a, 'sans_black', 'l'); label(cv, '又大又重，只说明第一个数大', CX, P(1262, 800), P(58, 66), GOLD, hl, 'sans_black')


def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p8', '叫HALO', '它是四个', '资产重', '不容易过时', '提出它的', '他想找的', '也顶替不了')
    if t < m1: shot(cv, t, 'chart1', t0, m1); low(cv, t, t0 + 0.2, '投资圈流行起一个词', '2026 年'); return
    if t < m2: shot(cv, t, 'pyl3', m1, m2, gain=0.55, off=6.0); z = pop(t, m1); big(cv, 'HALO', CX, P(720, 470), P(290, 340), z[1], GOLD, GOLDG, scale=z[0]); return
    if t < m5:
        deep(cv, t); a = on(t, m2, 0.3); xL = P(230, 560)
        for i, (c0, en, zh, ts) in enumerate((('H', 'eavy', '', 0), ('A', 'ssets', '资产重', m3), ('L', 'ow', '', 0), ('O', 'bsolescence', '不容易过时', m4))):
            y = P(430, 250) + i * P(200, 150); k = on(t, m2 + 0.25 * i); s = P(150, 140); big(cv, c0, xL, y, s, a * k, GOLD, GOLDG, 'r'); big(cv, en, xL - s * 0.62 + 6, y + 12, P(88, 88), a * k, WHITE, None, 'l'); 
            if zh: label(cv, zh, P(960, 1560), y - P(100, 75), P(62, 66), SKY, a * on(t, ts), 'sans_black', 'r' if VERT else 'c')
        return
    if t < m6: doc(cv, t, 'halo', m5, m6, WT('p8', '乔什') - 0.3, w=P(1.0, 0.94), cap='布朗的原文，2026 年 2 月 8 日'); low(cv, t, WT('p8', '乔什') - 0.1, '乔什·布朗', '美国的财富管理人'); return
    cut(cv, t, [(m6, 'ref1', dict(off=5.0)), (WT('p8', '人工智能') - 0.1, 'rail1', {}), (m7, 'pyl4', {})], t1); low(cv, t, WT('p8', '人工智能') - 0.05, '人工智能，顶替不了', '他想找的公司', col=GOLD)


def s_p9(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p9', '可是，它说的', '没有说这门', '得站到桥头', '问三个问题'); zoomst(cv, t, 'q0', t0, t1, z=(1.0, 1.12), gain=0.85, shade=0.8); f = fade(t, t0 + 0.05, m2 + 0.3, 0.3, 0.6); big(cv, 'HALO', CX, P(400, 260), P(220, 220), f, GOLD, GOLDG); label(cv, '说的，是资产的样子', CX, P(560, 410), P(64, 66), WHITE, fade(t, m1 + 0.1, m2 + 0.3, 0.3, 0.6), 'sans_black')
    q = m2 + 0.95; label(cv, '这门生意，守得住吗？', CX, P(400, 830), P(88, 96), WHITE, fade(t, q, m3, 0.35, 0.25), 'sans_black'); low(cv, t, m3 + 0.2, '到桥头，问三个问题', col=GOLD)


def s_p10(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p10', '这一问', '往后的人', '收来的', '这两问'); zoomst(cv, t, 'gst', t0, t1, gain=0.26, z=(1.0, 1.05)); a = on(t, t0, 0.3); x0, x1 = P(50, 300), P(1030, 1330); y0, g, h = P(430, 250), P(290, 200), P(150, 140); ks = [on(t, m) for m in (t0 + 0.1, m2, m3)]
    title(cv, '三个问题', a, GOLD, P(310, 170))
    for i in range(3): qcard(cv, i, x0, y0 + i * g, x1, y0 + i * g + h, a, ks[i], P(56, 60))
    k1, k2 = on(t, WT('p10', '看的是再造') - 0.1), on(t, WT('p10', '看的是往后') - 0.1)
    if VERT:
        label(cv, '看：再造要花多少', x1 - 20, y0 + h + 62, 54, SKY, k1, 'sans_black', 'r'); label(cv, '看：往后能挣回来多少', x1 - 20, y0 + 2 * g + h + 62, 54, GOLD, k2, 'sans_black', 'r')
        L = layer(); line(L, (x0 + 60, y0 + g + h), (x0 + 60, y0 + 2 * g), 6); stroke_layer(cv, L, GOLD, k2, glow=0.5)
    else:
        for y, s1, s2, c, k in ((y0 + h / 2, '再造要', '花多少', SKY, k1), (y0 + 1.5 * g + h / 2, '往后能', '挣多少', GOLD, k2)): label(cv, s1, 1570, y - 36, 58, c, k, 'sans_black'); label(cv, s2, 1570, y + 38, 58, c, k, 'sans_black')
        L = layer(); line(L, (1376, y0 + g + 10), (1376, y0 + 2 * g + h - 10), 6); line(L, (1376, y0 + 10), (1376, y0 + h - 10), 6); stroke_layer(cv, L, WHITE, k2 * 0.6)
