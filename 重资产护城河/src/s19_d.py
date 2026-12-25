# 第 19 期分镜 · 06 它会怎样丢掉（f1–f9）+ 07 清单（v1–v5）+ 08 答案（z1–z4）
def s_f1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('f1', '第一件', '二零二六年七月', '大卡车', '老桥，不办卡', '办了卡', '新桥收'); b = _r3info('open_' + _o); s0 = b['base'] if b else m1; te = b['base'] + b['n'] / FPS if b else m3
    if t < s0: zoomst(cv, t, 'lotf', t0, s0, gain=0.7, shade=0.8); low(cv, t, t0 + 0.4, '大公司，一样会碰上'); return
    if t < te: r3d(cv, t, 'open', shade=0.8); label(cv, '第二座桥，真的造出来了', CX, P(340, 210), P(72, 78), WHITE, fade(t, m1 + 0.3, m2 + 0.2, 0.3, 0.25), 'sans_black'); q = on(t, m2 + 0.5); big(cv, '2026.7.27', CX, P(340, 210), P(110, 116), q, GOLD, GOLDG); label(cv, '新桥通车', CX, P(460, 330), P(60, 62), WHITE, q, 'sans_black'); return
    bgshot(cv, t, 'gh_nite', te, t1, 0.12); a = on(t, te, 0.3); title(cv, '大卡车，一个车轴过一次', a, WHITE, P(330, 190), P(66, 70)); B = [('新桥', '8.75 美元', '', TEAL, m6), ('老桥 · 不办卡', '20 美元', '', PINK, m4), ('老桥 · 办了卡', '15 美元', '', GOLD, m5)]; x0, x1 = P(80, 340), P(1000, 1580); y0, g, h = P(460, 290), P(270, 190), P(200, 146)
    for i, (s, v, _, c, ts) in enumerate(B): k = on(t, ts); y = y0 + i * g; card(cv, x0, y, x1, y + h, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k), 0.94 * a, mix(LINE, c, k), r=24, w=3, glow=0.4 * k); label(cv, s, x0 + 40, y + h / 2, P(56, 62), WHITE, a, 'sans_black', 'l'); big(cv, v, x1 - 44, y + h / 2, P(76, 84), k * a, c, None, 'r')
    source(cv, '两座桥公布的过桥费，2026 年', a)


def s_f2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('f2', '四分之一', '到了十一月', '比上一年', '小客车，少了', '两国之间', '可是有一件事', '老桥就先', '降到了'); b = _r3info('shift_' + _o); te = b['base'] + b['n'] / FPS if b else m2
    if t < te: r3d(cv, t, 'shift', shade=0.8); z = pop(t, m1); big(cv, '1/4', CX, P(370, 236), P(170, 170), z[1], TEAL, scale=z[0]); label(cv, '的卡车，走了新桥', CX, P(510, 366), P(60, 62), WHITE, on(t, m1 + 0.2), 'sans_black'); source(cv, '新桥开通后四个月，密歇根州与安大略省之间', on(t, t0 + 0.4)); return
    if t < m5:
        bgshot(cv, t, 'am_lane', te, m5, 0.12); a = on(t, te, 0.3); title(cv, '老桥上的车，比上一年同月', a, WHITE, P(330, 190), P(62, 66)); x0, x1 = P(90, 340), P(990, 1580); G = _e.GMASK
        for i, (ic, s, v, ts, c) in enumerate((('local_shipping', '卡车', 0.08, WT('f2', '少了百分之八') - 0.1, GOLD), ('directions_car', '小客车', 0.44, m4, PINK))):
            y = P(590, 400) + i * P(330, 230); label(cv, s, x0 - 14, y - P(78, 74), P(56, 58), WHITE, a, 'sans_black', 'l'); q = ease(lin(t, ts, ts + 0.8)); w = x1 - x0; L = layer(); rect(L, x0, y - 30, x1, y + 50, r=14); fill(cv, L, (0.13, 0.15, 0.20), a); L = layer(); rect(L, x0, y - 30, x0 + w * (1 - v * q), y + 50, r=14); fill(cv, L, c, a); big(cv, '−%d%%' % round(v * 100), x1, y - P(84, 78), P(84, 88), on(t, ts + 0.2), c, None, 'r')
        source(cv, '老桥 2026 年 11 月车流，对比 2025 年 11 月', a); return
    if t < m6: shot(cv, t, 'trk_hw', m5, m6); low(cv, t, m5 + 0.1, '本来，也在变少', '两国之间的卡车', te=WT('f2', '这些不能') - 0.12); low(cv, t, WT('f2', '这些不能') - 0.08, '不能全算在新桥头上'); source(cv, '2000 年以来，两国之间的卡车总量少了约 35%', on(t, m5 + 0.2), y=P(560, 1010) if False else None) if False else None; return
    if t < m7: shot(cv, t, 'gh_morn', m6, m7, z=(1.02, 1.09)); low(cv, t, WT('f2', '新桥还没有') - 0.1, '新桥，还没有开通'); return
    bgshot(cv, t, 'am_cus2', m7, t1, 0.13); a = on(t, m7, 0.3); label(cv, '老桥，先降价了', CX, P(400, 240), P(84, 88), WHITE, a, 'sans_black'); label(cv, '办了卡的小客车，过一次', CX, P(530, 350), P(52, 54), MUTE, a, 'sans_black'); q = on(t, WT('f2', '从十美元') - 0.1); k = ease(lin(t, m8 - 0.2, m8 + 0.3)); xa, xb = P(CX, 560), P(CX, 1360); ya, yb = P(720, 560), P(1010, 560); big(cv, '10 美元', xa, ya, P(130, 140), q * (1 - 0.4 * k), WHITE); strike(cv, xa, ya, text_w('10 美元', 'sans_black', P(130, 140)) + 30, k, 1.0); garrow(cv, *(((CX, ya + 100), (CX, yb - 110)) if VERT else ((860, ya), (1060, ya))), k, 1.0, LINE, 9, 30); z = pop(t, WT('f2', '五块五') - 0.1); big(cv, '5.5 美元', xb, yb, P(150, 160), z[1], TEAL, scale=z[0])


def s_f3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('f3', '走它的卡车', '只是从今', '就得先看', '那些官司', '不是永远')
    if t < m1: shot(cv, t, 'am_e', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '老桥，并没有倒'); return
    if t < m2: shot(cv, t, 'am_trk', m1, m2, z=(1.02, 1.09)); low(cv, t, m1 + 0.1, '走它的卡车，还是更多', '到 11 月', size=P(74, 90)); return
    if t < m4: shot(cv, t, 'am_r1', m2, m4, z=(1.02, 1.12)); low(cv, t, m2 + 0.2, '从今往后，想涨价', te=m3 - 0.04); low(cv, t, m3, '得先看一眼旁边', col=GOLD); return
    zoomst(cv, t, 'both', m4, t1, gain=0.42); label(cv, '官司和公投，拦来的', CX, P(560, 380), P(70, 76), WHITE, on(t, m4 + 0.05), 'sans_black'); z = pop(t, WT('f3', '是时间') - 0.05); big(cv, '是时间', CX, P(740, 540), P(170, 180), z[1], GOLD, GOLDG, scale=z[0]); label(cv, '不是永远', CX, P(930, 720), P(100, 104), WHITE, on(t, m5), 'sans_black')


def hook(cv, t, x, y, s, a, wear):
    """铁塔上的吊钩与孔板剖面：钩身被磨细（示意）"""
    G = _e.GMASK; _e.GMASK = None; ir = (0.62, 0.66, 0.73); D = 74 * s
    box(cv, x - 210 * s, y - 330 * s, x + 210 * s, y - 60 * s, (0.30, 0.33, 0.39), a, 26 * s); L = layer(); circle(L, (x, y - 170 * s), 92 * s, fill=True); fill(cv, L, (0.045, 0.05, 0.065), a)
    P1 = [(x - 0 * s, y - 128 * s)] ; L = layer(); cv2.ellipse(L, (int(x), int(y + 20 * s)), (int(150 * s), int(190 * s)), 0, 200, 340, 1.0, int(D)); line(L, (x - 141 * s, y - 40 * s), (x - 110 * s, y + 330 * s), int(D)); line(L, (x + 141 * s, y - 40 * s), (x + 110 * s, y + 330 * s), int(D)); fill(cv, L, ir, a)
    d = D * 0.90 * wear
    if d > 2: L = layer(); cv2.ellipse(L, (int(x), int(y - 170 * s + D * 0.5 + d / 2 - D * 0.62 + 34 * s)), (int(62 * s), int(d * 0.62)), 0, 0, 360, 1.0, -1); fill(cv, L, (0.045, 0.05, 0.065), a)
    _e.GMASK = G


def s_f4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('f4', '美国加州', '一九二一年', '二零一八年', '磨断了', '引发了', '检察官', '已经磨了')
    if t < m1: shot(cv, t, 'pyl4', t0, m1); low(cv, t, t0 + 0.5, '该修的，没有修', '第二件'); return
    if t < m3: shot(cv, t, 'pyl3', m1, m3); num(cv, P(56, 96), P(1186, 744), '1921', '年投入使用', on(t, m2), P(140, 150), anchor='l'); label(cv, '加州的一条输电线', P(56, 96) - 14, P(1078, 640), P(50, 52), WHITE, on(t, m1 + 0.1), 'sans_black', 'l'); return
    if t < m5:
        deep(cv, t); a = on(t, m3, 0.3); title(cv, '吊着电线的铁钩', a, WHITE, P(330, 190)); X, Y = P(CX, 640), P(720, 500); s = P(0.86, 0.72); w = ease(lin(t, WT('f4', '一个铁钩') if False else WT('f4', '铁钩') - 0.6, m4)); L = layer(); circle(L, (X, Y + 6), P(330, 290), fill=True); fill(cv, L, (0.07, 0.085, 0.115), a); L = layer(); circle(L, (X, Y + 6), P(330, 290), 6); stroke_layer(cv, L, mix(LINE, RED, w), a, glow=0.4); hx = X; hy = Y - 10; r = P(330, 290)
        # 剖面：孔板 + 圆钢，圆钢被磨成月牙
        G = _e.GMASK; _e.GMASK = None; R = r * 0.42; L = layer(); circle(L, (X, Y + 6), R, fill=True); fill(cv, L, (0.66, 0.70, 0.77), a); cy = Y + 6 - R * 2.0 + R * 1.75 * w * 1.0; L = layer(); circle(L, (X, cy), R * 1.02, fill=True); L2 = layer(); circle(L2, (X, Y + 6), R + 1, fill=True); L = L * np.clip(L2, 0, 1); fill(cv, L, (0.07, 0.085, 0.115), a); L = layer(); cv2.ellipse(L, (int(X), int(Y + 6)), (int(R), int(R)), 0, 0, 360, 1.0, 3, cv2.LINE_AA); stroke_layer(cv, L, (0.55, 0.60, 0.70), 0.7 * a, glow=0); _e.GMASK = G
        q = on(t, WT('f4', '铁钩') - 0.4); yl = P(1190, 0); 
        if VERT: label(cv, '钩身的剖面：磨掉约八分之七', CX, 1170, 56, GOLD, on(t, m4 - 0.4), 'sans_black')
        else: label(cv, '钩身的剖面', 1400, 420, 60, WHITE, q, 'sans_black'); label(cv, '磨掉约八分之七', 1400, 530, 76, GOLD, on(t, m4 - 0.4), 'sans_black')
        source(cv, '示意图。比尤特县检察官调查报告，2020 年 6 月', a); return
    if t < m6: shot(cv, t, 'dusk1', m5, m6, gain=0.55, cap=False); low(cv, t, m5 + 0.1, '加州伤亡最重的山火', '2018 年 11 月，坎普山火'); return
    doc(cv, t, 'da97', m6, t1, m7 - 0.1, w=P(0.88, 0.90), cap='检察官调查报告，2020 年 6 月'); num(cv, P(56, 96), P(1210, 760), '97', '年', on(t, WT('f4', '九十七') - 0.1), P(160, 170), anchor='l', pre='磨了大约 ')


def s_f5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('f5', '一九三零年', '可是报告说', '背着前后', '第二年', '老东西还能', '不等于')
    if t < m1: shot(cv, t, 'grid1', t0, m1); low(cv, t, WT('f5', 'PG and') - 0.1, 'PG&E', '太平洋煤气与电力公司'); return
    if t < m2: shot(cv, t, 'pyl1', m1, m2); low(cv, t, m1 + 0.1, '1930 年，就买下了它'); return
    if t < m3: doc(cv, t, 'dano', m2, m3, WT('f5', '几乎没有') - 0.3, w=P(0.88, 0.90), cap='检察官调查报告，2020 年 6 月'); low(cv, t, m2 + 0.4, '这个钩子，几乎没有资料', size=P(76, 90)); return
    if t < m5: cut(cv, t, [(m3, 'just1', {}), (m4, 'judge', {})], m5); low(cv, t, m3 + 0.2, '申请破产保护', '2019 年 1 月', te=m4 - 0.02); low(cv, t, m4 + 0.1, '在法庭上，认了罪', '第二年'); return
    shot(cv, t, 'pyl2', m5, t1, gain=0.8); low(cv, t, m5 + 0.05, '还能用', te=m6 - 0.1); low(cv, t, m6 - 0.05, '不等于，可以不管它', col=GOLD, size=P(80, 92))


def s_f6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('f6', '纽约有一条', '一九三四年', '后来，货', '到一九七八', '两节车皮', '一九八零年', '拉的是')
    if t < m1: shot(cv, t, 'bos1', t0, m1); low(cv, t, t0 + 0.4, '对岸，没有人要去了', '第三件'); return
    if t < m3: shot(cv, t, 'hl_36', m1, m3, z=(1.02, 1.12)); num(cv, P(56, 96), P(1186, 744), '1934', '年启用', on(t, m2), P(150, 160), anchor='l'); label(cv, '架在半空的货运铁路', P(56, 96) - 14, P(1078, 640), P(50, 52), WHITE, on(t, m1 + 0.2), 'sans_black', 'l'); return
    if t < m4: cut(cv, t, [(m3, 'ar_hw', {}), (m3 + 1.4, 'tb_truck2', {})], m4); low(cv, t, m3 + 0.1, '货，慢慢改走公路'); return
    if t < m6:
        bgshot(cv, t, 'hl_ab', m4, m6, 0.14); a = on(t, m4, 0.3); big(cv, '1978 年', CX, P(400, 240), P(110, 110), a, WHITE); label(cv, '一个星期，只剩下', CX, P(550, 370), P(62, 64), MUTE, on(t, WT('f6', '一个星期') - 0.1), 'sans_black'); q = on(t, m5); y = P(800, 560); L = layer(); line(L, (P(80, 400), y + 92), (P(1000, 1520), y + 92), 8); stroke_layer(cv, L, LINE, a)
        for i in range(2): x = CX + (i - 0.5) * P(420, 460) + 260 * (1 - ease(lin(t, m5 - 0.2 + 0.2 * i, m5 + 0.6 + 0.2 * i))); G = _e.GMASK; _e.GMASK = None; box(cv, x - 180, y - 90, x + 180, y + 50, (0.55, 0.32, 0.26), q, 10); box(cv, x - 46, y - 74, x + 46, y + 44, (0.42, 0.24, 0.20), q, 4); [box(cv, x + d - 26, y + 50, x + d + 26, y + 88, (0.16, 0.17, 0.20), q, 18) for d in (-120, 120)]; _e.GMASK = G
        big(cv, '两节车皮的货', CX, P(1040, 760), P(100, 104), on(t, m5 + 0.2), PINK); source(cv, '示意。高线公园官网资料', a); return
    shot(cv, t, 'ws_88' if False else 'rl_yard', m6, t1); low(cv, t, m6 + 0.1, '最后一趟车', '1980 年', te=m7 - 0.04); low(cv, t, m7, '拉的是，冷冻火鸡', '1980 年')


def s_f7(cv, t, t0, t1):
    m1, m2, m3, m4 = M('f7', '叫高线公园', '留下来的', '上面人来', '只是再也'); cut(cv, t, [(t0, 'hl_e', dict(z=(1.02, 1.07))), (m1, 'hl_sw', dict(z=(1.02, 1.07))), (m2, 'hl_ab', dict(z=(1.02, 1.07))), (m3, 'hl_a', dict(z=(1.02, 1.07))), (m4, 'hl_tr', dict(z=(1.02, 1.07)))], t1)
    low(cv, t, t0 + 0.4, '很有名的一座空中公园', '今天', te=m1 - 0.02, size=P(76, 90)); low(cv, t, m1 + 0.05, '高线公园', '纽约', te=m2 - 0.02); low(cv, t, m2 + 0.05, '钢架子，还稳稳立着', te=m3 - 0.02); low(cv, t, m4 + 0.05, '收不到一分钱运费了', col=PINK)


def s_f8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('f8', '美国的三里岛', '一九七九年', '一号后来', '到二零一九', '五年以后', '微软签下', '它又准备', '目标是', '数据中心')
    if t < m1: shot(cv, t, 'am_drive', t0, m1, z=(1.02, 1.08)) if False else shot(cv, t, 'corner1', t0, m1); low(cv, t, t0 + 0.2, '人，有时候也会回来'); return
    if t < m3: cut(cv, t, [(m1, 'tmi_d', dict(z=(1.02, 1.08))), (m2, 'tmi_f', dict(z=(1.03, 1.10)))], m3); low(cv, t, m1 + 0.1, '三里岛核电站', '两座反应堆', te=m2 - 0.02); low(cv, t, m2 + 0.05, '出事故的，是二号', '1979 年'); return
    if t < m5:
        cut(cv, t, [(m3, 'tmi_b', dict(z=(1.02, 1.08))), (m4, 'tmi_a', dict(z=(1.02, 1.08)))], m5); low(cv, t, m3 + 0.05, '一号，后来恢复了发电', te=m4 - 0.02, size=P(78, 92)); low(cv, t, m4 + 0.1, '不赚钱，关掉了', '2019 年', col=PINK); return
    if t < m6: cut(cv, t, [(m5, 'srv3', {}), (WT('f8', '到处找电') - 0.1, 'sv_hall', {})], m6); low(cv, t, m5 + 0.1, '数据中心，到处找电', '2024 年'); return
    bgshot(cv, t, 'tmi_a', m6, t1, 0.13); a = on(t, m6, 0.3); title(cv, '一号反应堆', a, WHITE, P(330, 190), P(70, 72)); T = [('1974', '投入发电', m6 + 0.1, WHITE), ('2019', '不赚钱，关掉', m6 + 0.3, PINK), ('2024', '微软签下 20 年购电合同', m6 + 0.6, SKY), ('2027', '计划重新发电', m8, GOLD)]
    if VERT:
        x = 170; Y0, dy = 480, 222; L = layer(); line(L, (x, Y0), (x, Y0 + 3 * dy * ease(lin(t, m6, m6 + 0.8))), 7); stroke_layer(cv, L, LINE, a)
        for i, (yr, s, ts, c) in enumerate(T):
            q = on(t, ts); y = Y0 + i * dy
            if q > 0.003: L = layer(); circle(L, (x, y), 17, fill=True); fill(cv, L, c, a * q); big(cv, yr, x + 56, y - 8, 84, a * q, c, None, 'l'); label(cv, s, x + 56, y + 74, 52, WHITE, a * q, 'sans_black', 'l')
    else: tline(cv, t, a, [(0.03 + 0.313 * i, yr, {'微软签下 20 年购电合同': ['微软签下', '20 年购电合同']}.get(s, s), ts, c) for i, (yr, s, ts, c) in enumerate(T)], x0=240, x1=1680, y=480, k=ease(lin(t, m6, m6 + 0.8)), size=84)
    source(cv, '截至 2026 年 12 月，尚未重新发电', on(t, m8 + 0.2) * a)


def s_f9(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('f9', '五年前是', '五年后', '变的是', '所以，看一样', '还得看旁边', '看对岸', '看有没有人', '不能只盯'); b = _r3info('paint_' + _o); s0 = b['base'] if b else m7
    if t < m4: cut(cv, t, [(t0, 'tmi_h', dict(z=(1.02, 1.07))), (m1, 'tmi_a', dict(z=(1.16, 1.24))), (m3, 'city_n', {})], m4); low(cv, t, t0 + 0.1, '还是那一座反应堆', te=m1 - 0.02); low(cv, t, m1 + 0.05, '五年前，是包袱', te=m2 - 0.05); low(cv, t, m2, '五年后，有人签 20 年', te=m3 - 0.02, col=SKY, size=P(78, 92)); low(cv, t, m3 + 0.05, '变的，是要用电的人', col=GOLD); return
    if t < s0:
        zoomst(cv, t, 'both', m4, s0, z=(1.0, 1.0), shade=0.7, gain=0.75); label(cv, '看一样老资产', CX, P(340, 210), P(72, 78), WHITE, on(t, m4 + 0.05), 'sans_black')
        for (fx, fy), s, ts, dy in ((P((0.60, 0.545), (0.42, 0.59)), '桥身', m8, P(150, 130)), (P((0.25, 0.505), (0.42, 0.465)), '旁边', m5, P(-320, -130)), (P((0.62, 0.34), (0.87, 0.37)), '对岸', m6, P(-140, -140))): spot(cv, fx * W, fy * H, s, on(t, ts), col=GOLD if s != '桥身' else MUTE, dy=dy)
        return
    r3d(cv, t, 'paint', shade=0.75); low(cv, t, m7, '有没有人，在修它', col=GOLD, dx=P(0, 1300), size=P(76, 60))


CHK = ('再造一个，要多少钱、多少年？', '它背后那件事，会不会过时？', '养它，要花多少？')
def chk(cv, t, i, a, ts, sub=None):
    """清单页：三条一直在，讲到哪条哪条亮"""
    title(cv, '遇到重资产，先问三句', a, WHITE, P(320, 180), P(64, 66)); y0, g, h = P(470, 280), P(236, 190), P(180, 150); x0, x1 = P(50, 340), P(1030, 1580)
    for j, s in enumerate(CHK):
        k = 1.0 if j < i else on(t, ts) if j == i else 0.0; y = y0 + j * g; c = (SKY, TEAL, GOLD)[j]; cur = 1.0 if j == i else 0.45; card(cv, x0, y, x1, y + h, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k * cur), 0.94 * a, mix(LINE, c, k * cur), r=24, w=3, glow=0.4 * k * (j == i)); big(cv, str(j + 1), x0 + 66, y + h / 2, P(84, 84), a, mix(GDIM, c, k)); label(cv, s, x0 + 128, y + h / 2, P(54, 60), mix(MUTE, WHITE, k), a * (0.0 if j > i else 1.0) * (k if j == i else 1), 'sans_black', 'l')


def s_v1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('v1', '先别急着', '第一，问', '如果下个订单', '那只是贵', '如果还要地', '才算难')
    if t < m2: cut(cv, t, [(t0, 'fac1', dict(off=3.0)), (WT('v1', '多少管线') - 0.1, 'ref1', dict(off=2.5)), (WT('v1', '多少设备') - 0.05, 'mach1', dict(off=5.0)), (m1, 'stack1', {})], m2); low(cv, t, WT('v1', '有多少厂房') - 0.1, '多少厂房、管线、设备', '一家公司', te=m1 - 0.02, size=P(76, 90)); low(cv, t, m1 + 0.05, '先别急着佩服', col=GOLD); return
    if t < m3: deep(cv, t); chk(cv, t, 0, on(t, m2, 0.3), m2 + 0.1); return
    if t < m5: shot(cv, t, 'port7', m3, m5, off=3.0); low(cv, t, m3 + 0.05, '下个订单，就能买到', te=m4 - 0.04); low(cv, t, m4, '那只是贵', col=SKY); return
    shot(cv, t, 'gh_a', m5, t1, z=(1.02, 1.08), gain=0.5)
    for i, (s, ts) in enumerate((('要地', m5), ('要许可', WT('v1', '要许可') - 0.1), ('等几十年', WT('v1', '要等上') - 0.1))): z = pop(t, ts); big(cv, s, P(CX, (416, 836, 1380)[i]), P(480 + 210 * i, 440), P(120, 124), z[1], WHITE, scale=z[0])
    z = pop(t, m6); big(cv, '才算难', CX, P(1140, 680), P(150, 150), z[1], GOLD, GOLDG, scale=z[0])


def s_v2(cv, t, t0, t1):
    m1, m2, m3 = M('v2', '别光看', '想一想', '它的客户')
    if t < m1: deep(cv, t); chk(cv, t, 1, on(t, t0, 0.2), t0 + 0.1); return
    cut(cv, t, [(m1, 'srv2', {}), (m2, 'tokyo_dn', {}), (m3, 'nyc', {})], t1); low(cv, t, m1 + 0.05, '别光看，设备新不新', te=m2 - 0.02); low(cv, t, m2 + 0.05, '再过二十年', te=m3 - 0.02); low(cv, t, m3 + 0.05, '客户，还需不需要它', col=GOLD)


def s_v3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('v3', '打开年报', '购建固定', '再跟当年', '连着看', '如果生意', '花的钱却', '账上的利润')
    if t < m1: deep(cv, t); chk(cv, t, 2, on(t, t0, 0.2), t0 + 0.1); return
    if t < m3:
        shot(cv, t, 'bill1', m1, m3, gain=0.32); a = on(t, m1, 0.3); x0, x1 = P(60, 380), P(1020, 1540); y0 = P(420, 240); card(cv, x0, y0, x1, y0 + P(760, 560), (0.96, 0.95, 0.92), 0.97 * a, LINE, r=18, w=2, glow=0.1); ink(cv, '现金流量表', x0 + 40, y0 + P(80, 64), P(56, 54), a=a); ink(cv, '（示意）', x1 - 40, y0 + P(80, 64), P(34, 34), col=(0.45, 0.45, 0.48), a=a, anchor='r'); q = ease(lin(t, m2 - 0.05, m2 + 0.6))
        for j, s in enumerate(('经营活动：卖货收到的现金', '投资活动：', '购建固定资产支付的现金', '投资支付的现金')):
            y = y0 + P(210, 164) + j * P(150, 112); hi = j == 2
            if hi and q > 0: L = layer(); rect(L, x0 + 30, y - P(48, 42), x0 + 30 + (x1 - x0 - 60) * q, y + P(48, 42), r=8); fill(cv, L, (1.0, 0.84, 0.30), 0.85 * a)
            ink(cv, s, x0 + (40 if j < 2 else 80), y, P(46, 46), col=(0.10, 0.10, 0.13) if hi else (0.42, 0.42, 0.46), a=a)
        return
    deep(cv, t); a = on(t, m3, 0.3); title(cv, '连着看十年（示意）', a, WHITE, P(320, 180)); X0, X1, YB, HM = P(90, 330), P(990, 1590), P(1000, 720), P(480, 380); u = (X1 - X0) / 10; r = np.random.default_rng(2)
    for i in range(10):
        q = ease(lin(t, m4 - 0.6 + 0.13 * i, m4 - 0.1 + 0.13 * i)); x = X0 + (i + .5) * u; h1 = HM * (0.50 + 0.012 * i) * q; h2 = HM * (0.66 + 0.022 * i + r.uniform(-.05, .05)) * q; w = u * 0.36
        if q > 0.01: L = layer(); rect(L, x - w - 1, YB - h1, x - 1, YB, r=5); fill(cv, L, SKY, a); L = layer(); rect(L, x + 1, YB - h2, x + w + 1, YB, r=5); fill(cv, L, PINK, a)
    L = layer(); line(L, (X0 - 10, YB), (X1 + 10, YB), 4); stroke_layer(cv, L, LINE, a)
    for i, (s, c) in enumerate((('当年的折旧', SKY), ('买设备花的现金', PINK))): x = P(90 + 400 * i, 560 + 400 * i); y = P(1062, 772); L = layer(); rect(L, x, y - 18, x + 36, y + 18, r=6); fill(cv, L, c, a); label(cv, s, x + 38, y, P(46, 44), WHITE, a, 'sans_black', 'l')
    f1, f2 = xfade(t, m7, 0.4); label(cv, '生意没变大，花的却总比折旧多', CX, P(1190, 856), P(58, 58), WHITE, on(t, m5 + 0.2) * f1, 'sans_black'); label(cv, '账上的利润，打个折扣再看', CX, P(1190, 856), P(62, 62), GOLD, f2, 'sans_black')


def s_v4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('v4', '那座老桥', '要是花三十', '一年六千万', '就算一分钱', '也要五十年', '再好的桥')
    if t < m1: deep(cv, t); a = on(t, t0, 0.3); label(cv, '三条都过了', CX, P(560, 360), P(76, 80), WHITE, a, 'sans_black'); z = pop(t, WT('v4', '价钱') - 0.1); label(cv, '最后一关', CX, P(700, 480), P(64, 66), MUTE, on(t, WT('v4', '还剩') - 0.1), 'sans_black'); big(cv, '价钱', CX, P(890, 660), P(210, 210), z[1], GOLD, GOLDG, scale=z[0]); return
    if t < m2: shot(cv, t, 'am_e', m1, m2, z=(1.04, 1.1)); num(cv, P(56, 96), P(1186, 744), '3000', '万美元', on(t, WT('v4', '三千万') - 0.1), P(150, 160), anchor='l'); label(cv, '一笔好买卖', P(56, 96) - 14, P(1078, 640), P(54, 56), WHITE, on(t, WT('v4', '是一笔') - 0.1), 'sans_black', 'l'); return
    if t < m6:
        bgshot(cv, t, 'am_e', m2, m6, 0.12); a = on(t, m2, 0.3); label(cv, '要是花 30 亿美元呢？', CX, P(330, 190), P(80, 84), WHITE, a, 'sans_black'); label(cv, '一年 6000 万美元过桥费，一格一年', CX, P(450, 290), P(50, 52), MUTE, on(t, m3), 'sans_black'); cols = P(10, 17); s = P(84, 78); X0 = CX - (cols - 1) * s / 2; Y0 = P(570, 390); k = 50 * ease(lin(t, m3 + 0.4, m5 + 0.2)); G = _e.GMASK; _e.GMASK = None
        for i in range(50): x, y = X0 + (i % cols) * s, Y0 + (i // cols) * s; q = clamp(k - i); box(cv, x - s * .41, y - s * .41, x + s * .41, y + s * .41, mix((0.10, 0.12, 0.16), GOLD, q), a * on(t, m3), 10)
        _e.GMASK = G; z = pop(t, m5); big(cv, '50 年', CX, P(1120, 730), P(150, 160), z[1], GOLD, GOLDG, scale=z[0]); label(cv, '才回本', CX, P(1238, 848), P(54, 54), WHITE, z[1], 'sans_black'); source(cv, '假设的算法：30 亿 ÷ 6000 万，不算维修，也不算涨价', a); return
    shot(cv, t, 'am_d', m6, t1, z=(1.10, 1.18)); low(cv, t, m6 + 0.1, '再好的桥', te=WT('v4', '买贵了') - 0.12); low(cv, t, WT('v4', '买贵了') - 0.08, '买贵了，也不是好投资', col=GOLD, size=P(78, 92))


def s_v5(cv, t, t0, t1):
    m1, m2, m3, m4 = M('v5', '你手里的', '再过二十年', '这些年', '一直在更新'); T = [(t0, 'tools', {}), (m1, 'sew', {}), (WT('v5', '别人要花') - 0.1, 'barber1', {}), (WT('v5', '才学得会') - 0.2, 'fix_eng', {}), (m2, 'teach1', {}), (WT('v5', '还有没有人') + 0.2, 'doc1', {}), (m3, 'bk_knead', {}), (WT('v5', '一直在练') + 0.2, 'st_lamp', {})]; cut(cv, t, T, t1)
    low(cv, t, t0 + 0.2, '也可以，问问自己', te=m1 - 0.02); low(cv, t, m1 + 0.1, '别人，几年学得会？', '你的本事，第一问', te=m2 - 0.02); low(cv, t, m2 + 0.05, '20 年后，有人需要吗？', '第二问', te=m3 - 0.02, size=P(78, 92)); low(cv, t, m3 + 0.05, '你，一直在更新它吗？', '第三问', col=GOLD, size=P(78, 92))


def s_z1(cv, t, t0, t1):
    shot(cv, t, 'am_eve' if VERT else 'am_sun', t0, t1, z=(1.02, 1.08), gain=0.62); m = WT('z1', '为什么') - 0.1; label(cv, '为什么有些资产', CX, P(620, 430), P(96, 104), WHITE, on(t, m), 'sans_black'); big(cv, '越老越值钱？', CX, P(790, 580), P(144, 156), on(t, WT('z1', '越老') - 0.1), GOLD, GOLDG)


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z2', '让它值钱', '要等上', '是河两岸', '也是一直'); b = _r3info('paint2_' + _o); s0 = b['base'] if b else m4
    if t < m1: shot(cv, t, 'am_b', t0, m1, z=(1.02, 1.09)); low(cv, t, t0 + 0.4, '近一百年，一直在变旧'); return
    if t < m3: zoomst(cv, t, 'gst', m1, m3, z=(1.0, 1.06), shade=0.8); low(cv, t, WT('z2', '是别人想') - 0.05, '旁边再造一座', te=m2 - 0.06); low(cv, t, m2, '要等上 20 多年', col=GOLD); return
    if t < s0: cut(cv, t, [(m3, 'am_drive', dict(z=(1.02, 1.08))), (WT('z2', '一直要过来') - 0.05, 'am_cus2', dict(z=(1.02, 1.08)))], s0); low(cv, t, m3 + 0.05, '一直有人，要过来过去', '河两岸', col=GOLD, size=P(78, 92)); return
    r3d(cv, t, 'paint2', shade=0.75); low(cv, t, s0 + 0.1, '一直，有人在修它', col=GOLD, dx=P(0, 1300), size=P(76, 60))


def s_z3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z3', '巴菲特的织布机', '只是没有人', '重，不是', '老，也不是')
    if t < m3: cut(cv, t, [(t0, 'pdp_wall', dict(z=(1.02, 1.08))), (m1, 'tx_hall', {}), (m2, 'tx_beam', dict(gain=0.6))], m3); low(cv, t, t0 + 0.1, '等离子屏幕厂', te=m1 - 0.02); low(cv, t, m1 + 0.05, '巴菲特的织布机', te=m2 - 0.02); low(cv, t, m2 + 0.05, '没有人，再等着用了', col=PINK); return
    deep(cv, t); label(cv, '重，不是护城河', CX, P(680, 420), P(116, 128), WHITE, on(t, m3), 'sans_black'); label(cv, '老，也不是护城河', CX, P(890, 610), P(116, 128), WHITE, on(t, m4 + 0.2), 'sans_black')


def s_z4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z4', '能让一座', '是别人很难', '而对岸', '一直有人'); r3d(cv, t, 'fin', shade=0.78); label(cv, '钢铁，只会越来越旧', CX, P(360, 230), P(80, 88), WHITE, fade(t, t0 + 0.2, m1 - 0.05, 0.4, 0.3), 'sans_black'); label(cv, '能让老桥越来越值钱的', CX, P(360, 230), P(74, 84), WHITE, fade(t, m1 + 0.3, m2 - 0.05, 0.35, 0.25), 'sans_black')
    f = fade(t, m2 + 0.25, m4 + 99, 0.4, 0.1); label(cv, '别人很难再造一座', CX, P(350, 210), P(88, 96), GOLD, f, 'sans_black'); label(cv, '对岸，一直有人要去', CX, P(490, 340), P(88, 96), GOLD, on(t, m3 + 0.05, 0.5), 'sans_black')
