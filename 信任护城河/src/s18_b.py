# 第 18 期分镜 · 02 从多高往下跳，摔的是谁（a1–a7）+ 03 伞和伞，真的有差别吗（b1–b9）
def person(cv, x, y, s, col, a): icon(cv, 'person', x, y, s, col, a)


def s_a1(cv, t, t0, t1):
    m1, m2, m3 = M('a1', '先看高度', '别看零件', '要看它坏了')
    if t < m1: ask(cv, t, 0, on(t, t0 + 0.05), WT('a1', '从多高') - 0.1); return
    skyb(cv, t, m1); a = on(t, m1); f = ruler(cv, a, ease(lin(t, m1, m1 + 0.9)), top='赔上命', bot='几块钱'); h = 0.05 + P(0.69, 0.80) * ease(lin(t, m3 + 0.2, m3 + 1.5)); y = f(h); s = P(230, 200); x = P(470, 760)
    onruler(cv, f, h, 'inflator', x, s, on(t, m2) * a, glow=0.8 * on(t, m3 + 0.6), col=GOLD); X = P(860, 1330)
    label(cv, '零件值多少钱？', P(850, X), f(0.10), P(54, 62), mix(WHITE, MUTE, on(t, m3)), on(t, m2 + 0.1) * (1 - 0.35 * on(t, m3)), 'sans_black'); label(cv, '坏了，会赔进去什么？', P(CX + 20, X), P(330, f(1) + 10), P(66, 68), GOLD, on(t, m3 + 0.3), 'sans_black')


def wheel(cv, x, y, r, k, a):
    """方向盘剖面：中间的气体发生器点火（k 0→1），气囊鼓起来"""
    q = eout(k); g0_ = _e.GMASK; _e.GMASK = None
    if q > 0.01: L = layer(); cv2.ellipse(L, (int(x), int(y - r * 0.30 * q)), (max(2, int(r * 1.30 * q)), max(2, int(r * 1.02 * q))), 0, 0, 360, 1.0, -1, cv2.LINE_AA); fill(cv, L, (0.86, 0.88, 0.91), 0.96 * a); L = layer(); [cv2.ellipse(L, (int(x), int(y - r * 0.30 * q)), (max(2, int(r * 1.30 * q * u)), max(2, int(r * 1.02 * q))), 0, 0, 360, 1.0, 3, cv2.LINE_AA) for u in (0.33, 0.66, 1.0)]; stroke_layer(cv, L, (0.62, 0.66, 0.72), a, glow=0)
    _e.GMASK = g0_


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a2', '里面有一个', '撞车的那一刻', '把气囊充满', '你可能开一辈子', '它就是你的')
    if t < m1: shot(cv, t, 'dr_dash', t0, m1); low(cv, t, t0 + 0.2, '汽车里的安全气囊'); return
    if t < m2:
        bgshot(cv, t, 'cr_dum', m1, m2, 0.12); a = on(t, m1); s = P(560, 520); spr(cv, 'inflator', P(CX, 620), P(720, 470), s * (0.94 + 0.06 * eout(lin(t, m1, m1 + 0.7))), a, glow=0.9); big(cv, '气体发生器', P(CX, 1330), P(1120, 440), P(104, 110), on(t, WT('a2', '叫气体') - 0.1), GOLD, GOLDG); label(cv, '气囊里要紧的零件', P(CX, 1330), P(330, 320), P(56, 56), WHITE, a, 'sans_black'); return
    if t < m3 - 0.6: shot(cv, t, 'cr_side', m2, m3, z=(1.02, 1.06), off=0.5); low(cv, t, m2 + 0.1, '比眨眼还短', '撞车的那一刻'); return
    if t < m4: shot(cv, t, 'cr_bag', m3 - 0.6, m4, z=(1.02, 1.07), off=0.4); low(cv, t, m3, '把气囊充满'); return
    if t < m5: shot(cv, t, 'dr_road2', m4, m5, z=(1.02, 1.08)); low(cv, t, m4 + 0.1, '也许一辈子用不上', te=WT('a2', '可真要用上') - 0.1); low(cv, t, WT('a2', '可真要用上') - 0.05, '真要用上的那一次'); return
    shot(cv, t, 'nasa_three', m5, t1, z=(1.02, 1.08)); low(cv, t, m5 + 0.05, '它，就是你的降落伞', col=GOLD)


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a3', '日本的高田', '据《纽约', '美国的通用', '你们要是', '能便宜多少', '一套最多', '也就是几美元')
    if t < m1: shot(cv, t, 'fc_arm', t0, m1); low(cv, t, t0 + 0.2, '上世纪九十年代末'); return
    if t < m2: shot(cv, t, 'bagd1', m1, m2, z=(1.02, 1.10)); low(cv, t, m1 + 0.1, '便宜得多的气囊', '日本，高田公司'); return
    if t < m3: shot(cv, t, 'news_paper', m2, m3); low(cv, t, m2 + 0.05, '《纽约时报》2016 年报道'); return
    if t < m4: shot(cv, t, 'gm1', m3, m4, z=(1.02, 1.12)); low(cv, t, m3 + 0.1, '通用汽车', '买气囊的', te=WT('a3', '找到自己') - 0.1); low(cv, t, WT('a3', '找到自己') - 0.05, '找到供应商奥托立夫', '通用汽车'); return
    if t < m5:
        shot(cv, t, 'mt_big', m4, m5, z=(1.03, 1.08), off=3.0); a = on(t, m4); y = P(820, 420); _shade(cv, P(60, 260), y - 120, P(1020, 1660), y + 230, 0.6 * a); label(cv, '“拿不出更便宜的，', CX, y, P(80, 84), WHITE, a, 'serif_semi'); label(cv, '我们就去买高田的。”', CX, y + P(120, 120), P(80, 84), GOLD, on(t, WT('a3', '我们就去买') - 0.1), 'serif_semi'); label(cv, '报道转述的大意', CX, y + P(210, 206), P(32, 32), MUTE, a, 'sans_bold'); return
    bgshot(cv, t, 'usd_flip', m5, t1, 0.14); a = on(t, m5); title(cv, '一套气囊，能便宜多少？', a, WHITE, P(330, 200), P(64, 66)); k = ease(lin(t, m6, m6 + 0.8)); X, Y = P(CX, 600), P(620, 540); R = P(210, 200)
    L = layer(); circle(L, (X, Y), R, 46); stroke_layer(cv, L, (0.34, 0.37, 0.44), a); L = layer(); cv2.ellipse(L, (int(X), int(Y)), (int(R), int(R)), -90, 0, 360 * 0.30 * k, 1.0, 46, cv2.LINE_AA); stroke_layer(cv, L, GOLD, a, glow=0.5); label(cv, '最多', X, Y - 62, P(42, 44), MUTE, on(t, m6), 'sans_black'); big(cv, '三成', X, Y + 26, P(108, 116), on(t, m6 + 0.2), GOLD, GOLDG)
    kk = on(t, m7); label(cv, '也就是', P(CX, 1320), P(960, 380), P(54, 58), WHITE, kk, 'sans_black'); z = pop(t, m7 + 0.15); big(cv, '几美元', P(CX, 1320), P(1090, 530), P(150, 190), z[1], TEAL, TEALG, scale=z[0]); source(cv, '奥托立夫前科学家的说法，《纽约时报》2016 年 8 月', a)


def s_a4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a4', '真要跳的', '省下的几美元', '摔下去的风险', '而且可能是', '挑伞的人，要是', '再高的地方', '至于这件事')
    if t < m1: zoomst(cv, t, 'a4', t0, m1, z=(1.0, 1.06)); label(cv, '挑伞的：汽车厂', CX, P(320, 210), P(80, 88), GOLD, on(t, WT('a4', '挑伞的') - 0.05), 'sans_black'); return
    if t < m2: zoomst(cv, t, 'door', m1, m2, z=(1.03, 1.08)); label(cv, '真要跳的：', P(CX, 1400), P(300, 330), P(66, 70), WHITE, on(t, m1 + 0.1), 'sans_black'); label(cv, '坐在车里的人', P(CX, 1400), P(410, 450), P(86, 92), GOLD, on(t, WT('a4', '是坐在') - 0.1), 'sans_black'); return
    if t < m5:
        deep(cv, t); a = on(t, m2); x0, x1 = P(110, 260), P(970, 1660); y = P(780, 500); k = ease(lin(t, m4 - 0.2, m4 + 1.2)); title(cv, '一笔账，分给了两个人', a, WHITE, P(330, 200), P(62, 64)); garrow(cv, (x0, y), (x1, y), 0.25 + 0.75 * k, a, LINE, 7, 26)
        u = on(t, m2 + 0.1); spr(cv, 'buyer', x0 + P(120, 170), y - P(190, 160), P(300, 270), u); label(cv, '汽车厂', x0 + P(120, 170), y + 62, P(48, 50), WHITE, u, 'sans_black'); label(cv, '马上省几美元', x0 + P(150, 170), y + P(136, 138), P(50, 52), TEAL, on(t, WT('a4', '马上就能') - 0.1), 'sans_black'); label(cv, '今天', x0 + P(120, 170), P(500, 290) - P(20, 40) + P(0, 0), P(40, 40), MUTE, 0, 'sans_black')
        q = on(t, m3); X = x1 - P(170, 200); spr(cv, 'jumper', X, y - P(190, 160), P(300, 270), q); label(cv, '车里的人', X, y + 62, P(48, 50), WHITE, q, 'sans_black'); label(cv, '风险落在他身上', X - P(30, 0), y + P(136, 138), P(50, 52), PINK, on(t, WT('a4', '却先落在') - 0.1), 'sans_black'); label(cv, '很多年以后', P(CX, 960), y - P(330, 40) if VERT else y - 46, P(56, 54), GOLD, on(t, m4 + 0.2), 'sans_black'); return
    if t < m7:
        if t < m6: shot(cv, t, 'sg_pen', m5, m6); low(cv, t, m5 + 0.2, '要是觉得自己不会疼', '挑伞的人'); return
        shot(cv, t, 'kn_can' if has('kn_can') else 'nasa_open', m6, m7); low(cv, t, m6 + 0.1, '再高，也会挑便宜的', col=GOLD); return
    shot(cv, t, 'gm2', m7, t1, z=(1.02, 1.12)); a = on(t, m7 + 0.4); quote(cv, P(60, 180), P(700, 320), P(1020, 1300), ['那是二十年前，重组以前的', '通用和供应商之间的事，', '不适合由它来评论。'], None, '通用汽车的回应（大意），据《纽约时报》2016 年 8 月', a, t, m7 + 0.4, size=P(54, 54), col=SKY)


def po(cv, x0, y0, x1, y1, a, who, col, bad=0.0):
    """一张采购单"""
    if a <= 0.003: return
    box(cv, x0, y0, x1, y1, PAPER, a, 14); box(cv, x0, y0, x1, y0 + 74, mix(col, INK, 0.25), a, 14); label(cv, '采购单', x0 + 90, y0 + 37, 36, WHITE, a, 'sans_black', shadow=0); ink(cv, '大型电脑', x0 + 36, y0 + 128, P(38, 38), a, (0.40, 0.43, 0.50)); label(cv, who, (x0 + x1) / 2, y0 + P(214, 220), P(68, 70), INKD, a, 'sans_black', shadow=0)
    for i in range(2): box(cv, x0 + 36, y0 + P(290, 300) + i * 34, x0 + 36 + (x1 - x0 - 72) * (0.9, 0.6)[i], y0 + P(302, 312) + i * 34, GRY, a, 5)
    if bad > 0.003: stamp(cv, '出了毛病', (x0 + x1) / 2, y1 - 62, bad * a, RED, P(42, 44))


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('a5', '他就会挑', '美国的公司里', '从来没有人', '买了IBM的', '老板会说', '可要是买了', '老板就会问', '当初是谁')
    if t < m2: shot(cv, t, 'mt_sil', t0, m2); low(cv, t, t0 + 0.2, '挑伞的人，自己也怕摔', te=m1); low(cv, t, m1 + 0.05, '就会挑最稳妥的', col=GOLD); return
    if t < m3: shot(cv, t, 'ib_hq', m2, m3); low(cv, t, m2 + 0.2, '一句流传过的老话', '美国公司里'); return
    if t < m4:
        shot(cv, t, 'ib_room', m3, m4, z=(1.02, 1.08)); a = on(t, m3); y = P(1130, 640); _shade(cv, P(60, 160), y - 90, P(1020, 1300), y + 180, 0.62 * a); label(cv, '从来没有人', P(70, 110), y, P(76, 84), WHITE, a, 'serif_semi', 'l'); label(cv, '因为买了 IBM 而被开除', P(70, 110), y + P(106, 116), P(76, 84), GOLD, on(t, WT('a5', '因为买了') - 0.1), 'serif_semi', 'l'); return
    if t < m4 + 1.7: shot(cv, t, 'ib_reel', m4, m4 + 1.7); low(cv, t, m4 + 0.05, '买了 IBM 的大型电脑'); return
    bgshot(cv, t, 'ib_room', m4 + 1.7, t1, 0.10); B = [(70, 330, 500, 760), (580, 330, 1010, 760)] if VERT else [(200, 180, 720, 610), (1200, 180, 1720, 610)]; kb = on(t, m6)
    po(cv, *B[0], on(t, m4 + 1.7), 'IBM', BLUE, on(t, WT('a5', '出了毛病') - 0.1)); po(cv, *B[1], kb, '没听过的', (0.5, 0.42, 0.36), on(t, WT('a5', '出了毛病', nth=1) - 0.1)); xa, xb = (B[0][0] + B[0][2]) / 2, (B[1][0] + B[1][2]) / 2; y = P(880, 690); label(cv, '老板：', xa - P(100, 0), y, P(42, 42), MUTE, on(t, m5), 'sans_bold')
    for i, s in enumerate(('“连 IBM 都这样，', '那没办法。”')): label(cv, s, xa + P(20, 0), y + P(80, 72) + i * P(76, 66), P(52, 56), WHITE, on(t, m5 + 0.2 + 0.5 * i), 'serif_semi')
    label(cv, '老板：', xb - P(100, 0), y, P(42, 42), MUTE, on(t, m7), 'sans_bold'); z = pop(t, m8); label(cv, '“当初是', xb, y + P(80, 72), P(66, 70), PINK, z[1], 'serif_semi'); label(cv, '谁选的？”', xb, y + P(164, 150), P(66, 70), PINK, z[1], 'serif_semi')


def s_a6(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a6', '自己没法交代', '钱是公司出的', '有一部分', '公司、医院')
    if t < m2: shot(cv, t, 'office_night', t0, m2, z=(1.02, 1.1)); low(cv, t, t0 + 0.4, '怕的，不只是电脑坏了', te=m1); low(cv, t, m1, '怕自己没法交代', col=GOLD); return
    if t < m4:
        bgshot(cv, t, 'sg_pen', m2, m4, 0.12); a = on(t, m2); title(cv, '公司付的这笔钱', a, WHITE, P(360, 220), P(68, 70)); x0, x1 = P(70, 260), P(1010, 1660); y0, y1 = P(620, 380), P(860, 610); k = on(t, m3 + 0.1, 0.5); xm = x0 + (x1 - x0) * 0.68; g = 14 * k
        box(cv, x0, y0, xm - g, y1, (0.26, 0.42, 0.62), a, 22); label(cv, '买电脑', (x0 + xm) / 2, (y0 + y1) / 2, P(76, 84), WHITE, a, 'sans_black'); box(cv, xm + g, y0, x1, y1, mix((0.26, 0.42, 0.62), (0.78, 0.55, 0.20), k), a, 22); label(cv, '他的', (xm + x1) / 2 + 8, (y0 + y1) / 2 - P(48, 50), P(64, 72), WHITE, k, 'sans_black'); label(cv, '安心', (xm + x1) / 2 + 8, (y0 + y1) / 2 + P(42, 46), P(64, 72), WHITE, k, 'sans_black'); return
    cut(cv, t, [(m4, 'of_open', {}), (WT('a6', '医院、') - 0.05, 'clinic', {}), (WT('a6', '学校') - 0.05, 'st_lib', {})], t1); low(cv, t, m4 + 0.1, '公司、医院、学校买东西'), low(cv, t, m4 + 9, '')


def s_a7(cv, t, t0, t1):
    m1, m2 = M('a7', '买错了，损失', '这个损失'); zoomst(cv, t, 'wide', t0, t1, z=(1.05, 1.0), gain=0.30); two(cv, t, on(t, t0 + 0.05), [('height', '损失，比省下的钱大多少？', m1), ('person', '做决定的人，自己疼不疼？', m2)], hd='第一问，看两件事')


def s_b1(cv, t, t0, t1):
    m1, m2, m3 = M('b1', '还是说', '只是你不知道', '真的有差别')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), WT('b1', '伞和伞') - 0.1); return
    zoomst(cv, t, 'two', m1, t1, z=(1.0, 1.06)); label(cv, '其实没有差别？', CX, P(320, 210), P(84, 92), WHITE, on(t, m1 + 0.2), 'sans_black'); label(cv, '只是你不知道？', CX, P(440, 330), P(84, 92), GOLD, on(t, m2), 'sans_black')


def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b2', '几位经济学家', '里面有一群', '普通人买头疼药', '药剂师，只有', '天天跟药', '两个瓶子')
    if t < m1: shot(cv, t, 'pill_mix', t0, m1); low(cv, t, t0 + 0.2, '回到那片头疼药'); return
    if t < m2: shot(cv, t, 'mk_two', m1, m2); num(cv, P(56, 96), P(1130, 690), '12', '万多户家庭', on(t, WT('b2', '十二万') - 0.1), P(150, 160), P(64, 70), anchor='l'); label(cv, '购物记录，一笔一笔查', P(46, 86), P(1250, 810), P(46, 46), WHITE, on(t, WT('b2', '购物记录') - 0.1), 'sans_black', 'l', shadow=0.9); return
    if t < m3:
        if t < m2 + 1.6: shot(cv, t, 'ds_mix', m2, m2 + 1.6); low(cv, t, m2 + 0.1, '一群很特别的人'); return
        shot(cv, t, 'ds_rx', m2 + 1.6, m3); low(cv, t, WT('b2', '药剂师。') - 0.1, '药剂师', col=GOLD); return
    if t < m5:
        deep(cv, t); a = on(t, m3, 0.25); k = lin(t, m3 + 0.3, m3 + 2.1); q = lin(t, m4 + 0.2, m4 + 1.2)
        title(cv, '买头疼药，选名牌的时候', a, WHITE, P(310, 186), P(60, 62))
        for j, (nm, n, u, c, ts) in enumerate((('普通人', 26, k, PINK, m3 + 0.2), ('药剂师', 9, q, TEAL, m4))):
            aj = on(t, ts); X = P(70, 140 + 880 * j); Y = P(420 + 440 * j, 330); s = P(60, 64); dx, dy = P(62, 72), P(72, 78)
            folks(cv, X + P(30, 30), Y + P(110, 130), P(10, 10), 50, dx, dy * P(0.80, 1), P(56, 66), 0, lambda i: None)
            for i in range(100):
                if i >= 100: break
                r_, c_ = divmod(i, P(20, 20)); on_ = i < n * u + 1e-6 and u > 0; L_ = P(47, 39); x = X + 20 + c_ * L_; y = Y + P(80, 100) + r_ * P(56, 62); icon(cv, 'medication', x, y, P(42, 38), c if on_ else (0.27, 0.30, 0.36), aj * (1.0 if on_ else 0.8))
            label(cv, nm, X, Y, P(54, 56), WHITE, aj, 'sans_black', 'l'); num(cv, P(1010, X + 780), Y - 4, str(int(round(n * u))), '%', aj * on(t, ts + 0.2), P(104, 120), anchor='r', grad=None, col=c)
        source(cv, '布朗嫩伯格等，《经济学季刊》2015 年；每格代表一次购买的百分之一', a); return
    if t < m6: shot(cv, t, 'rx_counter', m5, m6); low(cv, t, m5 + 0.1, '天天跟药打交道的人'); return
    bgshot(cv, t, 'ds_mix', m6, t1, 0.12); a = on(t, m6, 0.25); xa, xb = P(290, 600), P(790, 1320); y = P(720, 440); s = P(440, 420); spr(cv, 'drug_a', xa, y, s, a); spr(cv, 'drug_b', xb, y, s, a); big(cv, '＝', CX, y, P(130, 170), on(t, WT('b2', '是一回事') - 0.15), TEAL); label(cv, '两个瓶子里的药，是一回事', CX, P(1100, 760), P(66, 70), WHITE, on(t, WT('b2', '是一回事') - 0.1), 'sans_black')


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b3', '靠的不是', '是买的人不知道', '这样的钱', '多一个明白人')
    if t < m1: shot(cv, t, 'vs_cash', t0, m1, z=(1.02, 1.07)); low(cv, t, t0 + 0.3, '头疼药多卖的那些钱'); return
    if t < m3: shot(cv, t, 'think', m1, m3); low(cv, t, m1 + 0.05, '不是真有差别', te=m2, size=P(80, 88)); low(cv, t, m2 + 0.05, '是不知道没有差别', col=GOLD, size=P(80, 88)); return
    bgshot(cv, t, 'vs_cash', m3, t1, 0.10); a = on(t, m3); cols, rows = P(6, 10), P(4, 2); n = cols * rows; dx, dy = P(150, 150), P(150, 210); x0 = CX - (cols - 1) * dx / 2; y0 = P(620, 510); title(cv, '赚得到，可是站不稳', a, WHITE, P(330, 200), P(72, 74)); order = np.random.default_rng(6).permutation(n); u = lin(t, m4 - 0.1, t1 - 0.5) * (n * 0.70)
    lit = 0
    for i in range(n):
        r_, c_ = divmod(i, cols); k = ease(clamp(u - float(np.nonzero(order == i)[0][0]))); lit += k; x, y = x0 + c_ * dx, y0 + r_ * dy; icon(cv, 'person', x, y, P(110, 120), mix(GOLD, (0.40, 0.46, 0.55), k), a); icon(cv, 'lightbulb', x + 44, y - 52, P(50, 52), LAMP, a * k, glow=0.8 * k); icon(cv, 'paid', x + 44, y + 40, P(44, 46), GOLD, a * (1 - k))
    label(cv, '多一个明白人，少赚一份钱', CX, P(430, 306), P(60, 62), GOLD, on(t, m4), 'sans_black')


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('b4', '病人自己', '可是由国家', '能摆到一起', '用的金属', '这样一来', '别人的不放心', '当然', '中间环节')
    if t < m1: shot(cv, t, 'stent4' if has('stent4') else 'stent1', t0, m1, z=(1.02, 1.1)); low(cv, t, t0 + 0.3, '心脏支架，另一种情形'); return
    if t < m2: shot(cv, t, 'doc_bed', m1, m2); low(cv, t, m1 + 0.1, '病人自己，没法比较'); return
    if t < m3: shot(cv, t, 'cath3' if has('cath3') else 'or_mon1', m2, m3, z=(1.02, 1.08)); low(cv, t, m2 + 0.1, '国家出面采购的时候'); return
    if t < m5 - 0.1:
        r3d(cv, t, 'b4', shade=0.35); label(cv, '都是国家批准过的', CX, P(320, 200), P(76, 80), GOLD, fade(t, WT('b4', '都是国家批准') - 0.05, m4 - 0.02, 0.3, 0.2), 'sans_black'); label(cv, '金属，是同一类', P(CX, 620), P(300, 200), P(72, 74), WHITE, on(t, m4 + 0.02), 'sans_black'); label(cv, '药，也是同一类', P(CX, 1300), P(410, 200), P(72, 74), WHITE, on(t, WT('b4', '涂的药') - 0.05), 'sans_black'); return
    if t < m7: shot(cv, t, 'sg_deal', m5, m7); low(cv, t, m6, '“别人的不放心”', '这句话，很难再说出口', sub=None); return
    bgshot(cv, t, 'cath3' if has('cath3') else 'or_mon1', m7, t1, 0.10); a = on(t, m7); title(cv, '价钱掉这么多，原因不止一个', a, WHITE, P(380, 220), P(62, 66)); rows3(cv, t, [('verified', '差别被验平了', m7 + 0.5, TEAL), ('inventory_2', '订单一下子变大', WT('b4', '订单一下') - 0.1, SKY), ('compress', '中间费用被挤掉', m8, GOLD)], P(580, 370), P(230, 175), P(180, 146))


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b5', '后来有一项', '前后九万多', '手术以后', '没有变多', '便宜的，和原来', '所以，东西再')
    if t < m1: shot(cv, t, 'or_ecg', t0, m1); low(cv, t, t0 + 0.2, '质量，变差了吗？'); return
    if t < m3: shot(cv, t, 'doc_note' if t < m2 else 'cath5', m1 if t < m2 else m2, m2 if t < m2 else m3, z=(1.02, 1.08)); lower(cv, fade(t, m1 + 0.3, m2, 0.3, 0.2), '八家医院', '后来的一项研究'); num(cv, P(56, 96), P(1186, 744), '9', '万多位病人', on(t, m2), P(160, 170), P(68, 76), anchor='l'); return
    if t < m5:
        deep(cv, t); a = on(t, m3, 0.25); title(cv, '手术以后两年里', a, WHITE, P(320, 190), P(64, 66)); B = P([(70, 470), (70, 860)], [(150, 340), (1010, 340)])
        for j, ((x, y), nm, va, vb, w) in enumerate(zip(B, ('心肌梗死', '支架里形成血栓'), (1.8, 0.3), (1.6, 0.2), ('心肌梗死', '支架里'))):
            k = on(t, WT('b5', w) - 0.1); Wd = P(940, 760); label(cv, nm, x - 14, y, P(54, 56), WHITE, k, 'sans_black', 'l')
            for i, (lab, v, c) in enumerate((('采购前', va, (0.50, 0.56, 0.66)), ('采购后', vb, TEAL))):
                yy = y + P(90, 110) + i * P(92, 110); label(cv, lab, x - 10, yy, P(42, 42), MUTE, k, 'sans_bold', 'l'); L = layer(); ln = (Wd - P(420, 380)) * v / 1.8 * ease(lin(t, WT('b5', w) + 0.2 + i * 0.5, WT('b5', w) + 0.8 + i * 0.5)); rect(L, x + P(160, 160), yy - 26, x + P(160, 160) + max(8, ln), yy + 26, r=10); fill(cv, L, c, k); big(cv, '%.1f%%' % v, x + P(160, 160) + ln + P(110, 104), yy, P(60, 62), k, c)
        z = pop(t, m4); big(cv, '没有变多', CX, P(1230, 780), P(96, 104), z[1], GOLD, GOLDG, scale=z[0]); source(cv, '多中心研究，2026 年 5 月公布；统计学上没有差异', a); return
    if t < m6: zoomst(cv, t, 'two', m5, m6, z=(1.0, 1.05)); label(cv, '验下来，没有差别', CX, P(320, 210), P(84, 92), GOLD, on(t, WT('b5', '验下来') - 0.1), 'sans_black'); tagpt(cv, 'two', 'a', '原来贵的', on(t, m5), GOLD, size=P(54, 58)); tagpt(cv, 'two', 'b', '便宜的', on(t, m5), TEAL, size=P(54, 58)); return
    shot(cv, t, 'or_tools', m6, t1); low(cv, t, m6 + 0.1, '东西再要命', te=WT('b5', '光靠牌子') - 0.1); low(cv, t, WT('b5', '光靠牌子') - 0.05, '光靠牌子，卖不出高价', col=GOLD)


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b6', '还是那个便宜', '奥托立夫的', '一样一样', '里面用的是', '这种东西')
    if t < m1: shot(cv, t, 'fix_glove', t0, m1); low(cv, t, t0 + 0.2, '真有差别的时候呢？'); return
    if t < m2: shot(cv, t, 'cr_dum', m1, m2); low(cv, t, m1 + 0.1, '那个便宜几美元的气囊'); return
    if t < m4 - 0.8:
        if t < m3: shot(cv, t, 'lab_tubes', m2, m3); low(cv, t, m2 + 0.1, '把高田的产品拆开', '奥托立夫的科学家'); return
        shot(cv, t, 'lab_man', m3, m4 - 0.8); low(cv, t, m3 + 0.05, '一样一样地化验'); return
    bgshot(cv, t, 'lab_flask', m4 - 0.8, t1, 0.13); a = on(t, m4 - 0.8); k = on(t, m4 + 0.2); X, Y = P(CX, 560), P(600, 480); s = P(480, 500); spr(cv, 'inflator', X, Y, s, a, glow=0.5 + 0.5 * k, col=mix(GOLD, RED, on(t, m5 + 1.6))); big(cv, '硝酸铵', P(CX, 1310), P(960, 330), P(130, 140), on(t, WT('b6', '硝酸铵') - 0.1), GOLD, GOLDG); label(cv, 'NH₄NO₃' if False else '里面用的', P(CX, 1310), P(300, 215), P(50, 50), MUTE, k, 'sans_black')
    for i, (w, ic, s_) in enumerate((('常年受热', 'device_thermostat', '受热'), ('受潮以后', 'water_drop', '受潮'))): q = on(t, WT('b6', w) - 0.1); x = P(300 + 480 * i, 1130 + 360 * i); y = P(1120, 500); icon(cv, ic, x - 60, y, P(80, 84), (PINK, SKY)[i], q); label(cv, s_, x + 50, y, P(60, 62), WHITE, q, 'sans_black')
    label(cv, '会变得很不稳定', P(CX, 1310), P(1240, 660), P(72, 78), PINK, on(t, WT('b6', '会变得') - 0.1), 'sans_black')


def s_b7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('b7', '我们就说', '这个差别', '可是开车的人', '没过几年', '直到二零一七', '承认从', '交给自己的')
    if t < m1: shot(cv, t, 'lab_man2', t0, m1); low(cv, t, t0 + 0.2, '首席化学家', '奥托立夫，当时的'); return
    if t < m2:
        shot(cv, t, 'lab_glass', m1, m2, z=(1.02, 1.07), cap=False); quote(cv, P(60, 860), P(560, 300), P(1020, 1840), ['“我们就说，不行，', '我们不能做，', '我们不会用它。”'], ['“We just said, ‘No, we can’t do it.', 'We’re not going to use it.’”'] if False else None, '奥托立夫当时的首席化学家，《纽约时报》2016 年 8 月', on(t, m1), t, m1, size=P(72, 72), hl=(2,)); return
    if t < m3: shot(cv, t, 'lab_scope', m2, m3); low(cv, t, m2 + 0.1, '懂行的人，一拆就看出来'); return
    if t < m4: shot(cv, t, 'dr_mir', m3, m4); low(cv, t, m3 + 0.05, '开车的人，看不出来', col=GOLD); return
    if t < m5: shot(cv, t, 'gm4' if has('gm4') else 'gm3', m4, m5, z=(1.02, 1.10)); low(cv, t, m4 + 0.2, '好几家汽车厂，用上了', '没过几年'); return
    if t < m6: shot(cv, t, 'judge', m5, m6); low(cv, t, m5 + 0.1, '高田认罪', '2017 年'); return
    doc(cv, t, 'takata', m6, t1, WT('b7', '一直拿') - 0.1, dur=1.8, cap='美国司法部公告，2017 年 2 月 · 公有领域'); low(cv, t, m6 + 0.1, '假的、改过的测试数据', '2000 年到 2015 年', y=P(1130, 700)); label(cv, '本田 2016 年说：当时业内并不知道硝酸铵有风险', P(46, 86), P(1250, 806), P(34, 32), (0.80, 0.82, 0.86), on(t, m7 - 0.3), 'sans_bold', 'l', shadow=0.8)


def cert(cv, x0, y0, x1, y1, a, br=0.0):
    """一张零件合格证；br：盖章处碎开、作废"""
    if a <= 0.003: return
    w = x1 - x0; box(cv, x0, y0, x1, y1, PAPER, a, 12); L = layer(); rect(L, x0 + 16, y0 + 16, x1 - 16, y1 - 16, fill=False, w=3, r=8); fill(cv, L, (0.35, 0.45, 0.62), a); label(cv, '零件合格证明', (x0 + x1) / 2, y0 + 80, P(58, 56), INKD, a, 'sans_black', shadow=0)
    for i, (k_, v) in enumerate((('零件', '涡轮叶片'), ('适用', '客机发动机'), ('检验', '合格'))): y = y0 + 170 + i * 74; ink(cv, k_, x0 + 60, y, P(38, 38), a, (0.45, 0.48, 0.55)); ink(cv, v, x0 + 190, y, P(42, 42), a); L = layer(); line(L, (x0 + 180, y + 32), (x1 - 60, y + 32), 2); fill(cv, L, GRY, a)
    if br > 0: stamp(cv, '伪造', x1 - P(150, 160), y1 - P(96, 96), a * br, RED, P(64, 66))
    else: L = layer(); circle(L, (x1 - 150, y1 - 100), 62, 6); stroke_layer(cv, L, (0.75, 0.20, 0.20), a, glow=0); label(cv, '合格', x1 - 150, y1 - 100, 40, (0.75, 0.20, 0.20), a, 'sans_black', shadow=0)


def s_b8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('b8', '飞机发动机的', '每一个都要', '二零一九年', '在自己家里', '卖出去六万', '事情败露', '损失估计', '零件看上去'); m9 = WT('b8', '真有差别，自己') - 0.1
    if t < m1: shot(cv, t, 'sg_pile', t0, m1); low(cv, t, t0 + 0.2, '只能去信一张纸', '差别看不出来的时候'); return
    if t < m2: shot(cv, t, 'cfm1', m1, m2, z=(1.02, 1.10)); low(cv, t, m1 + 0.1, '飞机发动机的零件'); return
    if t < m3: bgshot(cv, t, 'air_mech', m2, m3, 0.14); k = pop(t, m2); cert(cv, *P((130, 460, 950, 1010), (560, 210, 1360, 760)), k[1]); return
    if t < m4: shot(cv, t, 'air_under', m3, m4); low(cv, t, m3 + 0.1, '英国，有一个人', '2019 年到 2023 年'); return
    if t < m5: shot(cv, t, 'kb_old', m4, m5); low(cv, t, m4 + 0.1, '在家里伪造合格证明'); return
    if t < m6:
        doc(cv, t, 'sfo', m5, m6, m5 + 0.1, dur=1.4, cap='英国反重大欺诈局公告，2026 年 2 月'); num(cv, P(56, 96), P(1186, 744), '6', '万多个零件', on(t, m5 + 0.1), P(160, 170), P(68, 76), anchor='l'); return
    if t < m7: shot(cv, t, 'air_gate', m6, m7); low(cv, t, WT('b8', '世界各地') - 0.1, '世界各地，停飞检查'); return
    if t < m8: shot(cv, t, 'air_land', m7, m8, off=5.0); num(cv, P(56, 96), P(1186, 744), '3900', '多万英镑', on(t, m7 + 0.3), P(140, 160), P(60, 70), anchor='l'); return
    if t < m9:
        bgshot(cv, t, 'cfm2' if has('cfm2') else 'cfm1', m8, m9, 0.13); q = on(t, WT('b8', '可证明是假') - 0.05); cert(cv, *P((130, 400, 950, 950), (200, 210, 960, 760)), on(t, m8), q); label(cv, '零件，看上去没有两样', P(CX, 1420), P(1050, 400), P(58, 58), WHITE, on(t, m8), 'sans_black'); label(cv, '证明是假的，没人敢飞', P(CX, 1420), P(1150, 520), P(64, 62), PINK, on(t, WT('b8', '就没有人敢') - 0.1), 'sans_black'); return
    shot(cv, t, 'air_wing', m9, t1, z=(1.02, 1.09)); u = WT('b8', '一个靠得住') - 0.1; low(cv, t, m9 + 0.1, '真有差别，又看不出来', te=u - 0.02); low(cv, t, u + 0.02, '靠得住的名字，才值钱', col=GOLD)


def s_b9(cv, t, t0, t1):
    m1, m2, m3 = M('b9', '懂行的人看过', '愿意，这个', '不愿意，那'); zoomst(cv, t, 'two', t0, t1, z=(1.05, 1.0), gain=0.30); a = on(t, t0 + 0.05); title(cv, '第二问，看懂行的人', a, GOLD, P(380, 220), P(68, 70)); label(cv, '看过以后，还愿不愿意多付？', CX, P(490, 320), P(62, 64), WHITE, on(t, m1), 'sans_black')
    rows3(cv, t, [('thumb_up', '愿意：差别多半是真的', m2, TEAL), ('visibility_off', '不愿意：赚的是“不知道”', m3, PINK)], P(720, 500), P(260, 210), P(200, 164), P(70, 360), P(1010, 1560), P(60, 64))
