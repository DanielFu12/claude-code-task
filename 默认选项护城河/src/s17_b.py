# 第 17 期分镜 · 02 第一问（a1–a8）+ 03 第二问（b1–b9）
def s_a1(cv, t, t0, t1):
    m = WT('a1', '也就是说') - 0.1; slope(cv, t, 'a1', snow=0.2); lower(cv, fade(t, HIT['gate_a1'], m, 0.3, 0.2), '雪橇，是谁摆的？', '第一个问题', size=P(96, 100), grad=GOLDG, col=GOLD, **sky(990)); low(cv, t, m + 0.2, '入口，在谁手里？', '也就是说', size=P(92, 100), **sky(990))


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('a2', w) - 0.1 for w in ('苹果自己', '却能从', '因为手机', '雪橇摆在')]
    if t < m4: cut(cv, t, [(t0, 'ap_1', dict(z=(1.02, 1.08))), (m1, 'iphone_mw2', dict(z=(1.02, 1.12))), (m2, 'coins', {}), (m3, 'iphone1_b', dict(z=(1.02, 1.12)))], m4); low(cv, t, t0 + 0.2, '先看坡的主人', te=m1); low(cv, t, m1 + 0.05, '自己没有网页搜索', '苹果', te=m2); label(cv, '从搜索里，一年拿走', P(56, 96) - 12, P(1050, 620), P(44, 46), GOLD_HI, fade(t, m2 + 0.05, m3, 0.3, 0.2), 'sans_black', 'l', shadow=0.9); num(cv, P(56, 96), P(1186, 744), '200', '亿美元', fade(t, HIT['r200'] - 0.1, m3, 0.3, 0.2), P(150, 150), anchor='l', pre='大约'); low(cv, t, m3 + 0.05, '手机是它的'); return
    slope(cv, 1e9, 'a1', snow=0.0); snowfall(cv, t, 0.2); lower(cv, on(t, m4 + 0.05), '它说了算', '雪橇摆在哪儿', size=P(120, 132), grad=GOLDG, col=GOLD, **sky(1040))


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('a3', w) - 0.1 for w in ('它一边付', '做安卓', '做Chrome', '在自己的坡')]
    if t < m4: cut(cv, t, [(t0, 'g_welcome', dict(z=(1.02, 1.09))), (m1, 'coins', dict(off=5)), (WT('a3', '一边也给') - 0.1, 'g_cam', dict(z=(1.02, 1.09))), (m2, pick('and_g', 'and_s', 'g_and'), {}), (m3, 'type_fast', {})], m4); low(cv, t, t0 + 0.3, '是来租位置的', '谷歌，在苹果的坡上', te=m1); low(cv, t, m1 + 0.05, '一边付租金', te=WT('a3', '一边也给') - 0.12); low(cv, t, WT('a3', '一边也给') - 0.05, '一边自己修坡', te=m2, grad=GOLDG, col=GOLD); low(cv, t, m2 + 0.05, '安卓系统', '自己的坡', te=m3); low(cv, t, m3 + 0.05, 'Chrome 浏览器', '自己的坡'); return
    zoomst(cv, t, 'p3', m4, t1, z=(1.0, 1.05), snow=0.25); lower(cv, on(t, m4 + 0.1), '不用全看别人脸色', '在自己的坡上')


def s_a4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('a4', w) - 0.1 for w in ('看看雅虎', '二零一四年', '雅虎为这个', '答应一年')]
    if t < m1: slope(cv, t0, 'a6', at=0.0, snow=0.0); snowfall(cv, t, 0.2); low(cv, t, t0 + 0.2, '能不能把人留住？', '租来的位置', **sky(1100)); return
    if t < m2: shot(cv, t, 'yh_3', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.05, '看看雅虎'); return
    if t < m3:
        bgshot(cv, t, pick('moz_1', 'moz_2', 'lap_home'), m2, t1, 0.12); a = on(t, m2, 0.25); w = P(430, 460); y0, y1 = P(600, 330), P(1080, 700); s0 = HIT['swap'] - 0.1; x = CX; card(cv, P(80, 380), y0, P(1000, 1540), y1, (0.06, 0.07, 0.10), 0.94 * a, ORANGE, r=30, w=3, glow=0.4); title(cv, '2014 年，火狐浏览器', a, WHITE, P(420, 220), P(66, 68)); label(cv, '默认的搜索', CX, y0 + P(110, 86), P(50, 48), MUTE, a, 'sans_bold')
        k0, k1 = xfade(t, s0 + 0.35, 0.5); y = y0 + P(280, 230); big(cv, '谷歌', CX, y, P(170, 170), a * k0, SKY); big(cv, '雅虎', CX, y, P(170, 170), a * k1, LAV); return
    shot(cv, t, 'yh_2', m3, t1, z=(1.05, 1.14)); _shade(cv, 0, P(985, 555), P(640, 760), P(1270, 830), 0.66 * on(t, m3 + 0.05)); label(cv, '雅虎一年至少付', P(56, 96) - 12, P(1050, 620), P(44, 46), GOLD_HI, on(t, m3 + 0.1), 'sans_black', 'l', shadow=0.9); num(cv, P(56, 96), P(1186, 744), '3.75', '亿美元', on(t, HIT['n375'] - 0.35), P(150, 150), anchor='l')


def _yline(cv, t, a, k):
    """雅虎在火狐上的份额：一成左右 → 三成 → 掉回去（示意曲线，端点按判决书）"""
    X0, X1, Y0_, Y1_ = P(130, 420), P(980, 1500), P(560, 330), P(1130, 770); f = lambda v: Y1_ - (Y1_ - Y0_) * v / 36.0; g = lambda y: X0 + (X1 - X0) * (y - 2014) / 5.0
    L = layer(); line(L, (X0, Y1_), (X1, Y1_), 4); line(L, (X0, Y0_ - 30), (X0, Y1_), 4); stroke_layer(cv, L, LINE, a)
    for y, s in ((2014.9, '2014 年底'), (2017.85, '2017 年底')): L = layer(); [line(L, (g(y), y2), (g(y), y2 + 12), 3) for y2 in range(int(Y0_) - 20, int(Y1_), 26)]; stroke_layer(cv, L, (0.30, 0.34, 0.42), a); label(cv, s, g(y), Y1_ + 44, P(36, 36), MUTE, a, 'sans_bold')
    P_ = [(g(2014), f(10)), (g(2014.9), f(10))] + bez((g(2014.9), f(10)), (g(2015.15), f(29)), (g(2015.8), f(30)), 16) + [(g(2017.85), f(30))] + bez((g(2017.85), f(30)), (g(2018.1), f(11)), (g(2018.8), f(10)), 16); path(cv, P_, LAV, a, k, 9, 1.0); return g, f


def adpage(cv, t, x0, y0, x1, y1, a, n):
    """搜索结果页：广告一条条插进来，把真正的结果挤下去"""
    w = x1 - x0; box(cv, x0, y0, x1, y1, SCR, a, 26); h = y1 - y0; u = h / 10.0; box(cv, x0 + 0.05 * w, y0 + 0.30 * u, x1 - 0.05 * w, y0 + 1.15 * u, (0.88, 0.89, 0.91), a, 14); ink(cv, '跑步鞋', x0 + 0.09 * w, y0 + 0.72 * u, 0.42 * u, a); y = y0 + 1.6 * u; it = [('ad', clamp(n - i)) for i in range(4)] + [('r', 1.0)] * 5
    for kd, k in it:
        hh = 1.55 * u * k
        if k < 0.03: continue
        if y + hh > y1 - 0.1 * u: break
        if kd == 'ad': box(cv, x0 + 0.05 * w, y, x1 - 0.05 * w, y + hh - 0.16 * u, (1.0, 0.90, 0.62), a, 12); 
        if k > 0.75:
            q = a * (k - 0.75) * 4; xx = x0 + 0.09 * w
            if kd == 'ad': ink(cv, '广告', xx, y + 0.40 * u, 0.38 * u, q, (0.70, 0.42, 0.05), f='sans_black'); xx += 1.25 * u
            box(cv, xx, y + 0.26 * u, xx + 0.46 * w, y + 0.52 * u, (0.30, 0.46, 0.80), q, 6); box(cv, x0 + 0.09 * w, y + 0.80 * u, x0 + 0.86 * w, y + 0.94 * u, GRY, q, 5); box(cv, x0 + 0.09 * w, y + 1.08 * u, x0 + 0.70 * w, y + 1.22 * u, GRY, q, 5)
        y += hh


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('a5', w) - 0.1 for w in ('涨到了三成', '可要把', '放了更多', '二零一七年', '雅虎多出来')]
    if t < m2 or t >= m4:
        bgshot(cv, t, 'yh_2', t0, t1, 0.10); a = on(t, t0 if t < m4 else m4, 0.25); title(cv, '雅虎在火狐上的搜索份额', a, WHITE, P(360, 200), P(64, 66)); k = 0.18 + 0.30 * ease(lin(t, m1 - 1.6, m1 + 0.7)) if t < m2 else 0.62 + 0.38 * ease(lin(t, HIT['back'] - 0.3, HIT['gone'])); g, f = _yline(cv, t, a, k)
        label(cv, '约一成', g(2014.38) + P(4, 10), f(10) - 52, P(40, 42), WHITE, a * on(t, WT('a5', '从一成') - 0.1), 'sans_black'); z_ = pop(t, HIT['up30'] - 0.05); big(cv, '三成', g(2016.6), f(30) - 66, P(84, 84), a * z_[1], GOLD, GOLDG, scale=z_[0])
        if t >= m4: label(cv, '又换回谷歌', g(P(2016.35, 2016.7)), f(P(19, 19)), P(54, 56), SKY, on(t, HIT['back'] - 0.2), 'sans_black'); label(cv, '多出来的，没了', CX, P(1262, 852) if VERT else 852, P(66, 60), PINK, on(t, HIT['gone'] - 0.5), 'sans_black') if VERT else label(cv, '没了', g(2018.95), f(26), 76, PINK, on(t, HIT['gone'] - 0.3), 'sans_black')
        source(cv, '曲线为示意；份额见判决书第 337–339 段', a); return
    bgshot(cv, t, 'sk_man', m2, m4, 0.14); a = on(t, m2, 0.25); n = 4 * ease(lin(t, m3, m3 + 2.2)); x0, y0, x1, y1 = P((210, 330, 870, 1160), (1080, 170, 1700, 870)); adpage(cv, t, x0, y0, x1, y1, a, n); side(cv, t, [('要把租金挣回来', m2 + 0.15, m3, WHITE), ('放了更多广告', m3 + 0.02, WT('a5', '用起来') - 0.05, GOLD), ('越来越不舒服', WT('a5', '用起来') + 0.3, m4 + 1, PINK)], x=P(CX, 600), size=P(80, 92))


def s_a6(cv, t, t0, t1):
    m1, m2 = WT('a6', '可雪橇') - 0.1, WT('a6', '人就跟着') - 0.1; slope(cv, t, 'a6', snow=0.15); low(cv, t, t0 + 0.4, '槽，也滑得不浅了', '三年下来', te=m1, **sky(1100)); low(cv, t, m1 + 0.1, '雪橇一挪走', te=m2, **sky(1100)); low(cv, t, m2 + 0.05, '人就跟着走了', grad=GOLDG, col=GOLD, size=P(100, 100), **sky(1180))


def s_a7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('a7', w) - 0.1 for w in ('谷歌的一位', '做了一个搜索', '二零二三年', '两位创始人', '说服普通人')]
    if t < m2: cut(cv, t, [(t0, 'office_night', {}), (m1, 'of_top', {})], m2); low(cv, t, t0 + 0.2, '连位置都租不到', '还有人', te=m1); low(cv, t, m1 + 0.05, '谷歌前高管，去创业'); return
    if t < m4:
        bgshot(cv, t, 'of_top', m2, m4, 0.14); a = on(t, m2, 0.25); d = HIT['shut'] - 0.05; q = ease(lin(t, d, d + 0.5)); hh = P(330, 300); w = P(900, 1040); yc = P(720, 450); card(cv, CX - w / 2, yc - hh / 2, CX + w / 2, yc + hh / 2, mix((0.90, 0.93, 0.98), (0.11, 0.12, 0.15), q), a, None, r=40); k = on(t, WT('a7', 'Neeva') - 0.1); label(cv, 'Neeva', CX, yc - 34, P(150, 150), mix((0.16, 0.28, 0.62), (0.40, 0.42, 0.47), q), k, 'sans_black', shadow=0); label(cv, '一个没有广告的搜索引擎', CX, yc + P(92, 88), P(48, 46), mix((0.35, 0.40, 0.50), (0.36, 0.38, 0.42), q), on(t, WT('a7', '主打') - 0.1), 'sans_bold', shadow=0)
        z_ = pop(t, d); big(cv, '2023 年，关掉了', CX, P(1050, 730), P(104, 100), z_[1], PINK, scale=z_[0]); return
    bgshot(cv, t, 'of_top', m4, t1, 0.14); quote(cv, P(60, 230), P(500, 250), P(1020, 1690), P(['“做出一个搜索引擎，', '是一回事；', '说服普通人换过来，', '完全是另一回事。”'], ['“做出一个搜索引擎，是一回事；', '说服普通人换过来，完全是另一回事。”']), P(['It is one thing to build a search engine, and', 'an entirely different thing to convince', 'regular users of the need to switch…'], ['It is one thing to build a search engine, and an entirely', 'different thing to convince regular users of the need to switch…']), 'Neeva 创始人的告别信，2023 年 5 月', on(t, m4, 0.3), t, WT('a7', '做出一个') - 0.1, size=P(72, 70), esize=P(40, 42), hl=P((2, 3), (1,)))


def s_a8(cv, t, t0, t1):
    deep(cv, t); a = on(t, t0, 0.3); two(cv, t, a, (('key', P('自己的，还是租来的？', '入口，是自己的，还是租来的？'), WT('a8', '入口是自己') - 0.1), ('payments', P('付完租金，还剩多少？', '要是租来的，付完租金，还剩多少？'), WT('a8', '付完租金') - 0.1)), hd='第一问：雪橇，是谁摆的？', col=GOLD, size=P(66, 58))


# ───────────────── 03 把雪橇挪开，人还来不来 ─────────────────
def s_b1(cv, t, t0, t1):
    m1, m2, m3 = [WT('b1', w) - 0.1 for w in ('入口能证明', '证明不了', '想知道答案')]
    if t < m1: slope(cv, t, 'b1', snow=0.15); lower(cv, on(t, HIT['gate_b1']), '人还来不来？', '第二个问题：把雪橇挪开', size=P(112, 110), grad=GOLDG, col=GOLD, **sky(1100)); return
    if t < m3: cut(cv, t, [(m1, 'station', dict(off=2)), (m2, 'hall', {})], m3); low(cv, t, m1 + 0.05, '有人路过', '入口能证明', te=m2); low(cv, t, m2 + 0.05, '有人想来', '入口证明不了', col=PINK); return
    bgshot(cv, t, 'hall', m3, t1, 0.12); a = on(t, m3, 0.25); y = P(700, 440); C_ = P(5, 10); q = ease(lin(t, WT('b1', '看看还剩') - 0.3, WT('b1', '看看还剩') + 0.7)); dx, dy = P((180, 190), (150, 190)); x0 = CX - (C_ - 1) * dx / 2; title(cv, '把默认拿走，看看还剩多少人', a, WHITE, P(440, 230), P(66, 72)); folks(cv, x0, y, C_, 10, dx, dy, P(140, 130), a, lambda i: (mix(SKY, (GDIM if (i * 7) % 10 > 5 else GOLD), q), 1)) if not VERT else folks(cv, x0, y, C_, 10, dx, dy, 140, a, lambda i: (mix(SKY, (GDIM if (i * 7) % 10 > 5 else GOLD), q), 1)); label(cv, '？', CX, P(1130, 700), P(150, 150), GOLD, q, 'sans_black')


def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('b2', w) - 0.1 for w in ('默认变成雅虎', '掉到了', '掉了一大块', '可大多数', '这一部分')]
    if t < m1: shot(cv, t, pick('moz_2', 'moz_1', 'laptop'), t0, m1); low(cv, t, t0 + 0.2, '也试出了谷歌的底子', '火狐换默认的那一次'); return
    if t < m4:
        bgshot(cv, t, 'lap_home', m1, m4, 0.12); a = on(t, m1, 0.25); d = HIT['drop67'] - 0.1; u = ease(lin(t, d, d + 0.6)); title(cv, '谷歌在火狐上的份额', a, WHITE, P(340, 190), P(64, 66)); X = P(300, 660); w = P(330, 320); Y0_, Y1_ = P(440, 280), P(1190, 830)
        def cf(i):
            if i == 9: return (0.13, 0.15, 0.19), 0.9
            if i == 8: return mix(mix(SKY, INK, 0.45), (0.13, 0.15, 0.19), u), 0.95
            if i == 7: return mix(SKY, (0.13, 0.15, 0.19), u), 0.95
            if i == 6: return mix(SKY, mix(SKY, INK, 0.45), u), 0.95
            return SKY, 1.0
        hotbar(cv, X, Y0_, Y1_, w, 10, a, cf); xt = P(735, 1180); k0 = on(t, WT('b2', '从八九成') - 0.1); label(cv, '默认是谷歌时', xt, P(560, 370), P(44, 46), MUTE, k0, 'sans_bold'); big(cv, '八九成', xt, P(660, 456), P(100, 104), k0, WHITE); label(cv, '默认变成雅虎后', xt, P(840, 590), P(44, 46), MUTE, on(t, d), 'sans_bold'); big(cv, '六七成', xt, P(940, 676), P(100, 104), on(t, d), GOLD, GOLDG); label(cv, '默认，真的有用', xt, P(1120, 800), P(56, 58), PINK, on(t, WT('b2', '说明默认') - 0.1), 'sans_black'); source(cv, '美国联邦法院判决书第 338 段', a); return
    slope(cv, t, 'b2', snow=0.15)
    if P(True, False): low(cv, t, m4 + 0.1, '还是回到了谷歌', '大多数的搜索', te=m5, **sky()); low(cv, t, m5 + 0.1, '是它自己挣来的', '这一部分', grad=GOLDG, col=GOLD, size=92, **sky()); return
    for ls, kc, ts, te, kw in ((('还是回到了', '谷歌那里'), '大多数的搜索', m4 + 0.1, m5, {}), (('是它自己', '挣来的'), '这一部分', m5 + 0.1, None, dict(grad=GOLDG, col=GOLD, size=100))):      # 横版：人在左边和中间走，字放右边两行
        low(cv, t, ts, ls[0], kc, te=te, y=560, dx=1340, **kw); low(cv, t, ts, ls[1], te=te, y=560 + 1.2 * kw.get('size', 84), dx=1340, **kw)


def ratio(cv, y, s1, c1, n, s2, c2, a, k, x0=None, x1=None, tag='', sz=None):
    """十个人：前 n 个涂 c1，其余涂 c2"""
    x0 = x0 or P(110, 360); x1 = x1 or P(970, 1560); dx = (x1 - x0) / 9; sz = sz or P(96, 122)
    for i in range(10): icon(cv, 'person', x0 + i * dx, y, sz, mix(GDIM, c1 if i < n else c2, clamp(k * 12 - i)), a)


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('b3', w) - 0.1 for w in ('很多人宁可', '再用谷歌', '法院的看法', '要是大家心里', '默认的力气', '可变小')]
    if t < m3: cut(cv, t, [(t0, 'ms_sign', dict(z=(1.02, 1.1))), (m1, 'type_code', {}), (m2, 'cf_lap', {})], m3); low(cv, t, t0 + 0.2, '为什么留不住人？', '微软的默认', te=m1); low(cv, t, m1 + 0.05, '宁可自己动手', '很多人', te=HIT['inst'] - 0.12); low(cv, t, HIT['inst'] - 0.08, '另外装一个 Chrome', te=m2); low(cv, t, m2 + 0.05, '再用谷歌搜索'); return
    if t < m6:
        if t < m4: shot(cv, t, 'court2', m3, m4, z=(1.02, 1.07)); low(cv, t, m3 + 0.1, '法院的看法'); return
        bgshot(cv, t, 'court2', m4, m6, 0.12); a = on(t, m4, 0.25); k1, k2, k3 = on(t, m4 + 0.05), on(t, WT('b3', '那个东西又') - 0.1), on(t, HIT['weak'] - 0.35); y = P((500, 730, 1050), (330, 510, 740)); hh = P(180, 146); x0, x1 = P(70, 340), P(1010, 1580)
        for yy, ic, s, c, k in ((y[0], 'favorite', '心里认准了别的牌子', PINK, k1), (y[1], 'thumb_up', '那个东西，又确实好', TEAL, k2)): card(cv, x0, yy - hh / 2, x1, yy + hh / 2, mix(c, INK, 0.85), 0.94 * k, c, r=24, w=3, glow=0.4); icon(cv, ic, x0 + 96, yy, 84, c, k); label(cv, s, x0 + 176 - 22, yy, P(66, 66), WHITE, k, 'sans_black', 'l')
        L = layer(); garrow(cv, (CX, y[1] + hh / 2 + 24), (CX, y[2] - P(100, 84)), k3, 1.0, GOLD, 6, 24); big(cv, '默认的力气，会变小', CX, y[2], P(92, 100), k3, GOLD, GOLDG); return
    deep(cv, t); a = on(t, m6, 0.25); k2 = on(t, WT('b3', '留在微软') - 0.1); g2 = lin(t, HIT['not0'] + 1.3, HIT['not0'] + 2.4); y1, y2 = P(640, 400), P(1030, 690); title(cv, '变小，不等于没有', a, GOLD, P(380, 190), P(74, 76)); label(cv, '所有 Windows 电脑：约八成用谷歌', CX, y1 - P(110, 92), P(50, 48), SKY, a, 'sans_black'); ratio(cv, y1, '', SKY, 8, '', GDIM, a, lin(t, m6 + 0.1, m6 + 1.0)); label(cv, '只看微软浏览器里：约八成用必应', CX, y2 - P(110, 92), P(50, 48), TEAL, k2, 'sans_black'); ratio(cv, y2, '', TEAL, 8, '', GDIM, k2, g2); source(cv, '美国；判决书第 82–84 段', a)


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b4', w) - 0.1 for w in ('谷歌自己估算', '在苹果电脑上', '在苹果手机上', '一个重要')]
    if t < m1: shot(cv, t, 'ph_silh', t0, m1); low(cv, t, t0 + 0.2, '换起来麻不麻烦', '还要看'); return
    if t >= m4: shot(cv, t, 'ph_type', m4, t1); low(cv, t, m4 + 0.6, '改起来更费事', '在手机上', size=P(104, 120), grad=GOLDG, col=GOLD); return
    deep(cv, t); a = on(t, m1, 0.25); title(cv, '丢了苹果的默认，能找回多少？', a, WHITE, P(330, 184), P(62, 66)); B = P([(60, 420, 1020, 800), (60, 840, 1020, 1220)], [(110, 270, 930, 830), (990, 270, 1810, 830)])
    for (x0, y0, x1, y1), s, n, c, ts, h_ in zip(B, ('苹果电脑', '苹果手机'), (7, 3), (GOLD, PINK), (m2, m3), (HIT['b70'], HIT['b30'])):
        k = on(t, ts); card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.86), k), 0.94 * a, mix(LINE, c, k), r=26, w=3, glow=0.4 * k); icon(cv, ('laptop_mac', 'smartphone')[s == '苹果手机'], x0 + 84, y0 + 84, 80, mix(GDIM, WHITE, k), a); label(cv, s, x0 + 150 - 20, y0 + 84, P(58, 60), WHITE, a * (0.35 + 0.65 * k), 'sans_black', 'l'); z_ = pop(t, h_ - 0.05); big(cv, '%s成' % ('七' if n == 7 else '三'), x1 - P(170, 184), y0 + P(100, 100), P(108, 116), z_[1], c, scale=z_[0]); g = lin(t, h_ - 0.5, h_ + 0.4) * n
        if VERT: folks(cv, x0 + 84, y0 + 275, 10, 10, 88, 0, 96, a, lambda i: (mix(GDIM, c, clamp(g - i)), 1))
        else: folks(cv, x0 + 130, y0 + 270, 5, 10, 140, 170, 132, a, lambda i: (mix(GDIM, c, clamp(g - i)), 1))
    source(cv, '谷歌 2016 年内部估算；见判决书第 72 段', a)


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('b5', w) - 0.1 for w in ('默认，有用', '换起来越', '可它留得住', '留不住的')]
    if t < m3:
        shot(cv, t, 'feet', t0, m3, off=6, gain=0.42, cap=False); label(cv, '默认，到底有没有用？', CX, P(560, 340), P(66, 66), MUTE, on(t, t0 + 0.2), 'sans_black'); z_ = pop(t, HIT['yes'] - 0.1); big(cv, '有用', CX, P(760, 530), P(220, 230), z_[1], GOLD, GOLDG, scale=z_[0]); k = on(t, m2); label(cv, P('换起来越麻烦，', '换起来越麻烦，留住的人就越多'), CX, P(990, 750), P(74, 74), WHITE, k, 'sans_black'); label(cv, '留住的人就越多', CX, 1090, 74, WHITE, k, 'sans_black') if VERT else None; return
    slope(cv, t, 'b5', snow=0.15); low(cv, t, m3 + 0.1, '觉得差不多就行的人', '留得住的', te=m4, col=(0.80, 0.84, 0.90), **sky()); low(cv, t, m4 + 0.1, '非它不可的人', '留不住的', grad=GOLDG, col=GOLD, size=P(104, 100), **sky(1030, 800))


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('b6', w) - 0.1 for w in ('斯坦福', '麻省理工', '宾夕法尼亚', '他们请', '改选必应', '看上去')]
    if t < m4: cut(cv, t, [(t0, 'type_desk', dict(off=4)), (m1, pick('stan', 'stan2', 'st_lib'), {}), (m2, pick('mit', 'st_book'), {}), (m3, pick('penn', 'st_lib'), {})], m4); low(cv, t, t0 + 0.2, '都是非它不可吗？', '用谷歌的人', te=m1); low(cv, t, m1 + 0.02, '斯坦福大学', te=m2); low(cv, t, m2 + 0.02, '麻省理工学院', te=m3); low(cv, t, m3 + 0.02, '宾夕法尼亚大学', '三所大学的经济学家'); return
    deep(cv, t); a = on(t, m4, 0.25); q = HIT['p12'] - 0.15; u = on(t, q); title(cv, '平时用谷歌的人，重新选一次', a, WHITE, P(310, 184), P(62, 64)); g = lin(t, m4 + 0.1, m4 + 1.6) * 100; j = P(56, 53); hund(cv, a, lambda i: (mix(SKY, GOLD, u) if i == j else SKY, clamp(g - i)), y0=P(420, 300)); k6 = on(t, m6)
    if VERT: y = 1262; k5 = fade(t, q, m6, 0.3, 0.2); num(cv, CX, y, '1.2', '%', k5, 120, pre='改选必应的只有'); label(cv, '看上去，都认准了谷歌', CX, y, 72, SKY, k6, 'sans_black')
    else: k5 = fade(t, q, m6, 0.3, 0.2); num(cv, CX, 862, '1.2', '%', k5, 110, pre='改选必应的，只有'); label(cv, '看上去，人人都认准了谷歌', CX, 862, 72, SKY, k6, 'sans_black')
    if VERT: return
    source(cv, '奥尔科特等，2026 年', a)


def s_b7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('b7', w) - 0.1 for w in ('每人拿', '先改用', '再重新选', '在真的换', '有三分之一', '原来有些人')]
    if t < m4:
        shot(cv, t, 'lap_home', t0, m4, gain=0.36, cap=False); a = on(t, t0, 0.3); it = (('payments', '每人拿 10 美元', m1, GOLD), ('calendar_month', '先用两个星期必应', m2, TEAL), ('how_to_reg', '再重新选一次', m3 - 0.45, SKY)); title(cv, '另一组人', a, WHITE, P(400, 200), P(76, 76)); rows3(cv, t, it, y0=P(620, 370), size=P(68, 66)); return
    if t < m6:
        deep(cv, t); a = on(t, m4, 0.25); u = on(t, HIT['third'] - 0.1); title(cv, '真的换过去的人里', a, WHITE, P(420, 220), P(70, 72)); dx = P(300, 360); y = P(740, 470)
        for i in range(3): icon(cv, 'person', CX + (i - 1) * dx, y, P(300, 330), mix(mix(SKY, TEAL, 0.4), TEAL if i == 0 else SKY, u), a); label(cv, '留在必应' if i == 0 else '换回谷歌', CX + (i - 1) * dx, y + P(210, 218), P(52, 56), TEAL if i == 0 else SKY, u, 'sans_black')
        z_ = pop(t, HIT['third'] - 0.05); big(cv, '三分之一，留在了必应', CX, P(1180, 826), P(88, 92), z_[1], GOLD, GOLDG, scale=z_[0]); return
    shot(cv, t, 'esc', m6, t1, gain=0.5, off=0.2); k = WT('b7', '而是从来') - 0.1; label(cv, '不是比较以后，选了谷歌', CX, P(690, 420), P(72, 78), (0.80, 0.82, 0.86), on(t, WT('b7', '不是比较') - 0.1), 'sans_black'); big(cv, P('而是从来', '而是从来没有比较过'), CX, P(860, 600), P(140, 140), on(t, k), GOLD, GOLDG); big(cv, '没有比较过', CX, 1020, 150, on(t, k), GOLD, GOLDG) if VERT else None


def s_b8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('b8', w) - 0.1 for w in ('二零一四年', '一部分车站', '很多人只好', '罢工结束', '大约每二十', '天天走，不等于')]
    if t < m4: cut(cv, t, [(t0, 'tube_read', {}), (m1, 'tube_1', dict(z=(1.02, 1.1))), (m2, 'tube_2', dict(z=(1.02, 1.1))), (m3, 'tube_3', dict(z=(1.02, 1.08)))], m4); low(cv, t, t0 + 0.15, '天天走的路', te=m1); low(cv, t, m1 + 0.05, '伦敦地铁罢工', '2014 年 2 月', te=m2); low(cv, t, m2 + 0.05, '一部分车站关了两天', te=m3); low(cv, t, m3 + 0.05, '只好换一条路上班', '很多人'); return
    if t >= m6: shot(cv, t, 'subway', m6, t1, gain=0.8); low(cv, t, m6 + 0.05, '不等于它最好', '天天走', size=P(108, 124), grad=GOLDG, col=GOLD); return
    deep(cv, t); a = on(t, m4, 0.25); u = ease(lin(t, HIT['in20'] - 0.1, HIT['in20'] + 1.4)); title(cv, '罢工以后，受影响的常客', a, WHITE, P(330, 190), P(64, 66))
    C_, R_ = P((4, 5), (10, 2)); dx, dy = P((150, 150), (118, 170)); x0, y0 = P(130, 200), P(450, 370); xn, yn = P(840, 1600), P(780, 455); ax = P(740, 1390); L = layer(); line(L, (ax, P(430, 290)), (ax, P(1100, 640)), 4); stroke_layer(cv, L, LINE, a); label(cv, '走回原来的路', P(355, 730), P(1160, 690), P(46, 48), SKY, a, 'sans_bold'); label(cv, '不换回去', P(880, 1600), P(1160, 690), P(46, 48), GOLD, on(t, HIT['in20'] - 0.1), 'sans_bold'); j = P(7, 9)
    for i in range(20):
        r_, c = divmod(i, C_); x, y = x0 + c * dx, y0 + r_ * dy
        if i == j: x, y = x + (xn - x) * u, y + (yn - y) * u - P(60, 90) * math.sin(math.pi * u); icon(cv, 'directions_walk', x, y, P(120, 124) * (1 + 0.35 * u), mix(SKY, GOLD, u), a)
        else: icon(cv, 'directions_walk', x, y, P(120, 124), SKY, a)
    label(cv, '每 20 个人，约 1 个没换回去', CX, P(1270, 810), P(62, 70), GOLD, on(t, m5 + 1.2), 'sans_black'); source(cv, '拉科姆等，《经济学季刊》2017 年', a, y=P(1338, 896))


def s_b9(cv, t, t0, t1):
    m = WT('b9', '要看默认') - 0.1
    if t < m: shot(cv, t, 'station', t0, m, off=4, gain=0.85); low(cv, t, t0 + 0.6, '多少人天天用', '别只看'); return
    deep(cv, t); a = on(t, m, 0.3); two(cv, t, a, (('undo', P('多少人自己找回来？', '默认拿走以后，多少人自己找回来？'), WT('b9', '有多少人自己') - 0.1), ('thumb_up', P('试过别家，还留下？', '真的试过别家，还有多少人留下？'), WT('b9', '真的试过') - 0.1)), hd=P('第二问：雪橇挪开，还来吗？', '第二问：把雪橇挪开，人还来不来？'), col=SKY, size=P(68, 60))
