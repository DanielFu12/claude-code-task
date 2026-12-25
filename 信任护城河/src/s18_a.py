# 第 18 期分镜 · 引子（o1–o6）+ 片名 + 01 一把雨伞，一具降落伞（p1–p8）
def M(lid, *ws): return [WT(lid, w) - 0.1 for w in ws]
def tagpt(cv, nm, k, s, a, col=GOLD, dy=None, dark=False, size=None): x, y = pt(nm, k); tag(cv, s, x, y + (dy if dy is not None else P(190, 170)), a, col, size or P(54, 58), dark=dark)


def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('o1', '得自己挑', '店里有两具', '一具贵', '一具便宜', '你问店员', '你买哪一具')
    if t < m1: shot(cv, t, 'sky_plane', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.55, '假如你要去跳伞'); return
    if t < m2: shot(cv, t, 'rg_line', m1, m2, z=(1.02, 1.07)); low(cv, t, m1 + 0.1, '得自己挑一具降落伞'); return
    if t < m5:
        zoomst(cv, t, 'shopc', m2, m5, z=(1.0, 1.07)); x = P(CX, 960); label(cv, '看上去一模一样', x, P(330, 210), P(68, 68), WHITE, fade(t, m2 + 0.25, m3, 0.3, 0.2), 'sans_black')
        tagpt(cv, 'shopc', 'a', '贵', on(t, m3 + 0.1), GOLD, size=P(66, 66)); tagpt(cv, 'shopc', 'b', '便宜一半', on(t, m4 + 0.1), TEAL, size=P(58, 66)); return
    if t < m6:
        r3d(cv, t, 'ask'); a1 = WT('o1', '便宜的这具') - 0.1; a2 = WT('o1', '应该能') - 0.08
        label(cv, '便宜的这具，能打开吧？', P(CX, 1330), P(330, 300), P(68, 64), WHITE, fade(t, a1, a2 - 0.5, 0.3, 0.25), 'sans_black'); z = pop(t, a2); big(cv, '“应该能。”', P(CX, 1330), P(330, 330), P(128, 140), z[1], GOLD, GOLDG, scale=z[0]); return
    zoomst(cv, t, 'shopc', m6 - 1.5, t1, z=(1.05, 1.10)); big(cv, '你买哪一具？', CX, P(330, 220), P(110, 116), on(t, m6), WHITE); tagpt(cv, 'shopc', 'a', '贵', on(t, m6), GOLD, size=P(66, 66)); tagpt(cv, 'shopc', 'b', '便宜一半', on(t, m6), TEAL, size=P(58, 66))


ITEMS = (('washer', '玻璃水', 0.0), ('umbrella', '雨伞', 0.10), ('pad', '刹车片', 0.62), ('chute', '降落伞', 0.98))
def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o2', '去赌', '照这个道理', '大家就越不敢', '牌子也就越')
    if t < m2:
        shot(cv, t, 'sky_field', t0, m2, z=(1.02, 1.08), shade=1.0); low(cv, t, t0 + 0.3, '省一半的钱', te=m1); z = pop(t, m1); a = z[1]
        if a > 0: _shade(cv, P(120, 420), P(560, 330), P(960, 1500), P(860, 640), 0.55 * a); big(cv, '赌一个“应该”', CX, P(710, 480), P(124, 150), a, GOLD, GOLDG, scale=z[0])
        return
    skyb(cv, t, m2); a = on(t, m2, 0.3); f = ruler(cv, a, ease(lin(t, m2 + 0.1, m2 + 1.5)), top='要命', bot='不要紧'); ms = [m2 + 0.7, m2 + 1.4]
    onruler(cv, f, 0.0, 'umbrella', P(420, 640), P(210, 190), on(t, ms[0]) * a, '雨伞', dash=False); onruler(cv, f, 0.66, 'chute', P(420, 640), P(290, 250), on(t, ms[1]) * a, '降落伞')
    k = on(t, m3); x = P(880, 1360); garrow(cv, (x, f(0.05)), (x, f(P(0.70, 0.88))), ease(lin(t, m3, m3 + 0.9)), k * a, GOLD, 12, 40); label(cv, '越不敢买便宜的', P(650, 1580), f(0.42), P(54, 56), WHITE, k * a, 'sans_black'); label(cv, '牌子越值钱？', P(800, 1360), f(0.99), P(62, 70), GOLD, on(t, m4) * a, 'sans_black')


def pricefall(cv, t, a, ts, x0, x1, y1, hmax, v0, v1, s0, s1, n0, n1, k2, col=RED):
    """一根旧价柱、一根新价柱"""
    bars(cv, [(v0, s0, n0, (0.46, 0.52, 0.62), ease(lin(t, ts, ts + 0.7))), (v1, s1, n1, col, k2)], x0, x1, y1, hmax, v0, a, size=P(76, 80), lsize=P(44, 44))


def s_o3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('o3', '心脏支架', '用来撑开', '二零二零年', '两千四百多家', '支架的平均价格', '降到了', '同一家公司')
    if t < m1: shot(cv, t, 'or_hall', t0, m1); low(cv, t, t0 + 0.4, '可是，不是这样'); return
    if t < m2: shot(cv, t, 'stent2', m1, m2, z=(1.02, 1.10)); low(cv, t, m1 + 0.1, '心脏支架'); return
    if t < m3: shot(cv, t, 'or_mon2', m2, m3); low(cv, t, m2 + 0.2, '撑开心脏的血管'); return
    if t < m4: shot(cv, t, 'mt_big', m3, m4); low(cv, t, m3 + 0.2, '国家出面，一起采购', '2020 年'); return
    if t < m5: shot(cv, t, 'or_mon3', m4, m5); num(cv, P(56, 96), P(1186, 744), '2400', '多家医院', on(t, m4 + 0.05), P(150, 160), anchor='l'); return
    bgshot(cv, t, 'or_mon2', m5, t1, 0.10); a = on(t, m5, 0.25); title(cv, '一个支架的平均价格', a, WHITE, P(320, 190)); k2 = ease(lin(t, m6, m6 + 0.6))
    pricefall(cv, t, a, m5 + 0.05, P(90, 330), P(760, 1130), P(1160, 800), P(620, 420), 13000, 700, '1.3 万元', '700 元', '采购前', '采购后', k2, GOLD)
    z = pop(t, m7 + 0.4); x = P(840, 1480); label(cv, '同公司、同一种', P(810, x), P(500, 380), P(48, 56), WHITE, on(t, m7), 'sans_black'); label(cv, '平均降价', P(810, x), P(600, 466), P(48, 56), WHITE, on(t, WT('o3', '平均降了') - 0.1), 'sans_black'); z = pop(t, WT('o3', '百分之九十三') - 0.1); big(cv, '93%', P(810, x), P(730, 600), P(150, 190), z[1], PINK, REDG, scale=z[0]); source(cv, '国家组织冠脉支架集中带量采购，2020 年 11 月开标；中新网', a)


def basket(cv, x, y, s, a, hi=0.0, col=GOLD):
    """一次购物：一个小圆圈里的药瓶"""
    L = layer(); circle(L, (x, y), s * 0.62, fill=True); fill(cv, L, mix((0.09, 0.10, 0.135), mix(col, INK, 0.72), hi), a); L = layer(); circle(L, (x, y), s * 0.62, 4); stroke_layer(cv, L, mix(LINE, col, hi), a, glow=0.5 * hi); spr(cv, 'drug_a' if hi > 0.5 else 'drug_b', x, y, s * 0.86, a * (1 if hi in (0, 1) else abs(2 * hi - 1)))


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('o4', '二零一三年', '一百片拜耳', '卖六美元', '药店自己的', '一百片只卖', '可是买头疼药', '大约每四次')
    if t < m1: shot(cv, t, 'pill_pour', t0, m1); low(cv, t, t0 + 0.3, '再看一片头疼药'); return
    if t < m2: shot(cv, t, 'cvs1', m1, m2, z=(1.02, 1.10)); low(cv, t, m1 + 0.1, '一家连锁药店', '美国，2013 年'); return
    if t < m6:
        bgshot(cv, t, 'vs_drug', m2, m6, 0.13); a = 1.0; xa, xb = P(290, 560), P(790, 1360); y = P(720, 450); h = P(460, 420); kb = on(t, m4); title(cv, '阿司匹林，一百片', on(t, m2 + 0.1), WHITE, P(330, 190))
        spr(cv, 'drug_a', xa, y, h, on(t, m2 + 0.1), glow=0.6); label(cv, '拜耳牌', xa, y + h / 2 + 50, P(52, 50), WHITE, on(t, m2 + 0.1), 'sans_black'); tag(cv, '6.29 美元', xa, y + h / 2 + P(150, 138), on(t, m3 + 0.05), GOLD, P(60, 60))
        spr(cv, 'drug_b', xb, y, h, kb); label(cv, '药店自己的牌子', xb, y + h / 2 + 50, P(52, 50), WHITE, kb, 'sans_black'); tag(cv, '1.99 美元', xb, y + h / 2 + P(150, 138), on(t, m5 + 0.4), TEAL, P(60, 60))
        k = on(t, WT('o4', '成分一样') - 0.1); label(cv, '成分一样，剂量一样', CX, P(420, 262), P(46, 44), TEAL, k, 'sans_black'); source(cv, '布朗嫩伯格等四位经济学家的论文，2013 年', a); return
    if t < m7: shot(cv, t, 'pill_hand' if t < m6 + 2.2 else 'rx_pay', m6 if t < m6 + 2.2 else m6 + 2.2, m6 + 2.2 if t < m6 + 2.2 else m7); low(cv, t, m6 + 0.2, '可是，真去买的时候'); return
    bgshot(cv, t, 'vs_drug', m7, t1, 0.12); hi = on(t, WT('o4', '就有一次') - 0.1); a = on(t, m7, 0.3); label(cv, '普通人买头疼药，大约每四次', CX, P(380, 230), P(58, 60), WHITE, a, 'sans_black')
    for i in range(4): x, y = P(300 + 480 * (i % 2), 420 + 360 * i), P(620 + 360 * (i // 2), 470); basket(cv, x, y, P(230, 230), on(t, m7 + 0.12 * i), hi if i == 3 else 0.0)
    label(cv, '有一次，选了贵的名牌', CX, P(1210, 730), P(68, 76), GOLD, on(t, WT('o4', '就有一次') - 0.1), 'sans_black')


def s_o5(cv, t, t0, t1):
    m1, m2, m3 = M('o5', '治头疼的', '看来', '还解释不了'); deep(cv, t); u = 1 - ease(lin(t, m2 - 0.35, m2 - 0.1))
    if u > 0:
        B = [(60, 320, 1020, 740), (60, 800, 1020, 1220)] if VERT else [(100, 200, 930, 800), (990, 200, 1820, 800)]
        for (x0, y0, x1, y1), k, nm, s1, s2, c, up in zip(B, (on(t, t0 + 0.15), on(t, m1)), ('stent', 'drug_a'), ('救命的', '治头疼的'), ('掉了九成多', '多付两倍多'), (SKY, GOLD), (0, 1)):
            card(cv, x0, y0, x1, y1, (0.06, 0.07, 0.10), 0.92 * u * k, mix(c, INK, 0.3), r=26, w=3); xc = x0 + P(230, 415); yc = P((y0 + y1) / 2, y0 + 190); spr(cv, nm, xc, yc, P(250, 250), u * k); X = P(x0 + 640, 0) or xc; label(cv, s1, P(X, xc), P(y0 + 110, y0 + 385), P(56, 56), WHITE, u * k, 'sans_black'); big(cv, s2, P(X - 20, xc - 40), P(y0 + 230, y0 + 490), P(80, 90), u * k, c)
            ax = P(X - 20, xc + 330); ay = P(y0 + 345, y0 + 490); q = ease(lin(t, (t0 if not up else m1) + 0.5, (t0 if not up else m1) + 1.1))
            if VERT: garrow(cv, (ax - 150, ay - 22 if not up else ay + 22), (ax + 150, ay + 22 if not up else ay - 22), q, u * k, c, 9, 30)
            else: garrow(cv, (ax, ay - 70 if not up else ay + 70), (ax, ay + 70 if not up else ay - 70), q, u * k, c, 10, 34)
        return
    big(cv, '“重要”', CX, P(640, 390), P(170, 190), on(t, m2), WHITE); label(cv, '解释不了价钱', CX, P(860, 610), P(90, 100), GOLD, on(t, m3 - 0.6), 'sans_black')


def s_o6(cv, t, t0, t1):
    m1, m2, m3 = M('o6', '我们不敢', '一家公司', '算不算有'); L_ = [(t0, 'baby_milk', {}), (t0 + 0.95, 'dr_road', {}), (m1, 'pill_doc', {}), (m1 + 1.15, 'air_dusk', {}), (m2, 'sg_shake', {})]
    cut(cv, t, L_, t1); low(cv, t, m1, '不敢买便宜的', te=m2); low(cv, t, m2 + 0.2, '靠这份“不敢”赚钱', '一家公司', te=m3 - 0.05); low(cv, t, m3 + 0.05, '算不算有护城河？', col=GOLD)


def s_title(cv, t, t0, t1):
    zoomst(cv, t, 'airst', t0, t1, z=(1.0, 1.05), shade=0.35); u = lin(t, t0, t0 + 0.5); a = fade(t, t0 - 0.2, t1, 0.25, 0.4); s = 1.10 - 0.10 * eout(u)
    if VERT:
        big(cv, '为什么有些东西', CX, 1010, 118, a, WHITE, scale=s); big(cv, '我们不敢买便宜的？', CX, 1160, 104, a, GOLD, GOLDG, scale=s, glow=0.5); label(cv, '信任与降落伞效应', CX, 1290, 54, WHITE, a * on(t, t0 + 0.5, 0.5), 'serif_semi', track=0.06)
    else:
        big(cv, '为什么有些东西', 600, 380, 118, a, WHITE, scale=s); big(cv, '我们不敢买便宜的？', 600, 540, 118, a, GOLD, GOLDG, scale=s, glow=0.5); label(cv, '信任与降落伞效应', 600, 680, 58, WHITE, a * on(t, t0 + 0.5, 0.5), 'serif_semi', track=0.06)
    if t < t0 + 0.35: cv += 0.30 * (1 - ease(lin(t, t0, t0 + 0.35)))


def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p1', '便宜的雨伞', '可是翻了', '最多淋', '所以便宜')
    cut(cv, t, [(t0, 'rain_two', {}), (m1, 'umbw1' if has('umbw1') else 'rain_walk', {}), (m2, 'rain_girl', {}), (m3, 'rain_pud', {}), (m4, 'umb_fun', {})], t1)
    low(cv, t, WT('p1', '是雨伞') - 0.4, '雨伞', '第一把', te=m1); low(cv, t, m1 + 0.2, '风一吹，就翻过去了', te=m2); low(cv, t, m3 + 0.05, '最多淋一身雨', te=WT('p1', '回家换') - 0.1); low(cv, t, WT('p1', '回家换') - 0.05, '回家换件衣服', te=m4); low(cv, t, m4 + 0.15, '买得很痛快')


def s_p2(cv, t, t0, t1):
    m0, m1, m2, m3 = M('p2', '它要是', '都是撑开', '因为你离地面', '高度')
    if t < m1:
        r3d(cv, t, 'p2'); label(cv, '第二把：降落伞', P(CX, 560), P(300, 330), P(74, 84), WHITE, fade(t, WT('p2', '是降落伞') + 0.3, m0 + 0.35, 0.3, 0.2), 'sans_black'); a = on(t, m0 + 0.4); label(cv, '打不开，就没有', P(CX, 560), P(300, 330), P(74, 84), WHITE, a, 'sans_black'); label(cv, '“回家换衣服”这回事', P(CX, 560), P(400, 450), P(62, 70), GOLD, a, 'sans_black'); return
    zoomst(cv, t, 'wide', m1, t1, z=(1.0, 1.03), shade=0.4); xg, yg = pt('wide', 'g'); xt, yt = pt('wide', 'top'); X = P(900, 1010); a = on(t, m1 + 0.15); spr(cv, 'umbrella', xg, yg - P(75, 46), P(200, 176), on(t, WT('p2', '为什么雨伞') - 0.15), glow=0.8)
    label(cv, '敢买便宜的', X - P(70, 0), yg - P(20, 70), P(56, 64), WHITE, on(t, WT('p2', '为什么雨伞') - 0.05), 'sans_black'); label(cv, '不敢', P(X, X), yt + 40, P(64, 72), WHITE, on(t, WT('p2', '降落伞就不敢') + 0.2), 'sans_black')
    k = ease(lin(t, m2 + 0.1, m2 + 1.6)); x = P(150, 1360)
    if k > 0.01:
        L = layer(); y0, y1 = yg + 40, yt - 20; line(L, (x, y0), (x, y0 + (y1 - y0) * k), 9); [line(L, (x, y0 + (y1 - y0) * i / 12), (x + (44 if i % 4 == 0 else 24), y0 + (y1 - y0) * i / 12), 5) for i in range(13) if i / 12 <= k]; stroke_layer(cv, L, GOLD, 1.0, glow=0.6)
        q = on(t, m3 + 0.05); big(cv, '高度', P(306, 1540), P((y0 + y1) / 2 - 215, (y0 + y1) / 2 - 50), P(84, 110), q, GOLD, GOLDG); label(cv, '不一样', P(306, 1540), P((y0 + y1) / 2 - 112, (y0 + y1) / 2 + 70), P(56, 66), WHITE, on(t, WT('p2', '不一样') - 0.1), 'sans_black')


def gum(cv, x, y, w, a, col, name, known=True):
    """一片口香糖：已知的有名字，不了解的是问号"""
    h = w * 0.36; box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, a, 12); box(cv, x - w / 2 + 16, y - h / 2 + 14, x + w / 2 - 16, y + h / 2 - 14, mix(col, WHITE, 0.82), a, 8); label(cv, name, x, y, h * 0.46, mix(col, (0.05, 0.05, 0.05), 0.35), a, 'sans_black', shadow=0)
    for d in (-1, 1): box(cv, x + d * (w / 2 + 12) - 14, y - h / 2 + 4, x + d * (w / 2 + 12) + 14, y + h / 2 - 4, (0.70, 0.73, 0.78), a, 6)


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p3', '假如我到', '看见箭牌', '旁边摆着', '一个卖四十', '难道我会', '把一个不了解')
    if t < m1: shot(cv, t, 'munger', t0, m1); lower(cv, on(t, t0 + 0.4), '口香糖的例子', '查理·芒格讲过'); return
    if t < m2: shot(cv, t, 'station', m1, m2); low(cv, t, m1 + 0.2, '一个很远的地方'); return
    if t < m3: shot(cv, t, 'wri1', m2, m3, z=(1.02, 1.1)); low(cv, t, m2 + 0.1, '箭牌口香糖'); return
    if t < m5:
        bgshot(cv, t, 'mk_cold', m3, m5, 0.12); kb = on(t, m3 + 0.1); y1, y2 = P(520, 300), P(860, 560); w = P(560, 620); x = P(410, 700); xt = P(860, 1330)
        gum(cv, x, y1, w, 1.0, (0.20, 0.55, 0.30), '箭牌'); gum(cv, x, y2, w, kb, (0.45, 0.48, 0.55), '不了解'); tag(cv, '40 美分', xt, y1, on(t, m4 + 0.1), GOLD, P(58, 70)); tag(cv, '30 美分', xt, y2, on(t, WT('p3', '一个卖三十') - 0.05), TEAL, P(58, 70)); label(cv, '芒格的原话里，就是这两个价', CX, P(1090, 770), P(40, 42), MUTE, on(t, m4 + 0.6), 'sans_bold'); return
    shot(cv, t, 'munger', m5, t1, z=(1.04, 1.10), cap=False); a = on(t, m5 + 0.1)
    quote(cv, P(60, 100), P(800, 330), P(1020, 1130), ['为了省下区区十美分，', '把一个不了解的东西，', '放进自己嘴里吗？'], ['…take something I don’t know and put', 'it in my mouth … for a lousy dime?'], '查理·芒格，1994 年南加州大学演讲（节选）', a, t, m5 + 0.1, hl=(1,), size=P(54, 52))


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p4', '是不用担心', '我们把这种', '要是买错', '比省下的', '人就宁愿')
    if t < m2: shot(cv, t, 'dime1' if has('dime1') else 'dime2', t0, m2, z=(1.02, 1.10)); low(cv, t, t0 + 0.4, '不是更甜', '多付的十美分，买的', te=m1); low(cv, t, m1 + 0.05, '是不用担心', '多付的十美分，买的', col=GOLD); return
    if t < m3 + 1.2 and _r3info('open_' + _o):
        r3d(cv, t, 'open', shade=0.3); z = pop(t, WT('p4', '降落伞效应') - 0.05); big(cv, '降落伞效应', P(CX, 560), P(1180, 440), P(150, 160), z[1] * (1 - on(t, m3 + 0.85, 0.3)), GOLD, GOLDG, scale=z[0]); return
    bgshot(cv, t, 'glider2', m3, t1, 0.13); a = on(t, m3 + 1.2, 0.3); X = P((300, 780), (620, 1300)); Yb = P(1080, 760); L = layer(); line(L, (P(90, 330), Yb), (P(990, 1590), Yb), 5); stroke_layer(cv, L, LINE, a)
    for i, (s, hh, c, ts) in enumerate((('买错的损失', P(560, 440), RED, m3 + 1.2), ('省下的钱', P(46, 36), TEAL, m4))): k = ease(lin(t, ts, ts + 0.7)); L = layer(); rect(L, X[i] - P(130, 150), Yb - hh * k, X[i] + P(130, 150), Yb - 3, r=12); fill(cv, L, c, a * min(1, 4 * k)); label(cv, s, X[i], Yb + 52, P(52, 52), WHITE, a * on(t, ts), 'sans_black')
    label(cv, '宁愿多付一点，图个放心', CX, P(340, 200), P(66, 72), GOLD, on(t, m5), 'sans_black')


def s_p5(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p5', '是给别人看的', '降落伞不是', '跳伞的时候', '你自己在意')
    if t < m2: shot(cv, t, 'shop_counter', t0, m2); low(cv, t, t0 + 0.4, '有些多付的钱', '第 01 期讲过', te=m1); low(cv, t, m1 + 0.05, '是给别人看的', '第 01 期讲过'); return
    if t < m4: shot(cv, t, 'kn_door' if has('kn_door') else 'rg_door', m2, m4); low(cv, t, m2 + 0.1, '降落伞不是', te=m3); low(cv, t, m3 + 0.2, '没人在意是什么牌子'); return
    zoomst(cv, t, 'door', m4, t1, z=(1.0, 1.07)); label(cv, '只在意一件事', P(CX, 1400), P(300, 330), P(56, 62), WHITE, on(t, m4 + 0.1), 'sans_black'); big(cv, '能不能打开？', P(CX, 1400), P(420, 460), P(108, 112), on(t, WT('p5', '它能不能') - 0.1), GOLD, GOLDG)


def s_p6(cv, t, t0, t1):
    m1, m2, m3 = M('p6', '第一样', '第二样', '出事的可能'); bgshot(cv, t, 'glider2', t0, t1, 0.12); a = on(t, t0 + 0.1); title(cv, '为了放心，愿意多付多少钱？', a, WHITE, P(320, 190), P(62, 66))
    B = [(60, 420, 1020, 800), (60, 870, 1020, 1250)] if VERT else [(110, 280, 930, 830), (990, 280, 1810, 830)]
    for i, ((x0, y0, x1, y1), k, s1, s2, c) in enumerate(zip(B, (on(t, m1), on(t, m2)), ('第一样', '第二样'), ('买错了，摔得多重', '贵的和便宜的，差多少'), (RED, GOLD))):
        card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.86), k), 0.94 * a, mix(LINE, c, k), r=26, w=4, glow=0.4 * k); label(cv, s1, P(x0 + 46, x0 + 40), y0 + 58, P(44, 44), mix(LINE, c, k), a, 'sans_black', 'l')
        label(cv, s2, (x0 + x1) / 2, y1 - 66, P(62, 62), WHITE, a * k, 'sans_black'); yc = (y0 + y1) / 2 - 10
        if i == 0: xs = P((300, 780), (300, 640)); spr(cv, 'umbrella', x0 + xs[0] - 60, yc + 45, 120, a * k); q = ease(lin(t, m1 + 0.4, m1 + 1.3)); spr(cv, 'jumper', x0 + xs[1] - 60, yc + P(16, 60) - P(54, 130) * q, P(180, 220), a * k); garrow(cv, (x0 + xs[1] + 90, yc + 100), (x0 + xs[1] + 90, yc + 100 - P(190, 250) * q), 1.0, a * k * min(1, q * 3), c, 7, 24)
        else: spr(cv, 'pack', x0 + P(320, 225), yc - P(8, -10), P(184, 240), a * k); spr(cv, 'pack', x0 + P(660, 595), yc - P(8, -10), P(184, 240), a * k); label(cv, '？', (x0 + x1) / 2 + P(8, 0), yc + 10, P(110, 130), c, a * on(t, m3 - 0.3), 'sans_black')
    if not VERT: pass


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p7', '只要有一样', '东西重要', '要是第二样', '再重要的', '产品重要'); u = 1 - ease(lin(t, m5 - 0.4, m5 - 0.12))
    if u > 0:
        deep(cv, t); a = on(t, t0 + 0.05) * u; z = on(t, m1, 0.5) * (1 - on(t, m2 - 0.1, 0.5)); d = on(t, m3 + 0.3, 0.7); v1 = 0.55 + 0.40 * on(t, m2 + 0.6, 0.6); v2 = 0.62 * (1 - max(z, d)); title(cv, '这两样，是乘在一起的', a, GOLD, P(310, 180), P(62, 60)); formula(cv, t, a, v1=v1, v2=v2, vr=v1 * v2 * 1.25, y=P(440, 280)); return
    shot(cv, t, 'dr_fog', m5 - 0.12, t1, z=(1.02, 1.08), cap=False, gain=0.7); k = on(t, m5); k2 = pop(t, WT('p7', '不等于') - 0.05); big(cv, '产品重要', P(CX, 520), P(560, 480), P(140, 140), k, WHITE); big(cv, '≠', P(CX, 960), P(750, 480), P(170, 190), k2[1], RED, scale=k2[0]); big(cv, '牌子值钱', P(CX, 1400), P(950, 480), P(140, 140), on(t, WT('p7', '牌子值钱') - 0.1), GOLD, GOLDG)


def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p8', '就问三个', '从多高', '伞和伞', '叠伞的人')
    if t < m1: shot(cv, t, 'rg_try' if has('rg_try') else 'rg_1', t0, m1); low(cv, t, t0 + 0.4, '靠的是不是真本事？', '要看清一家公司'); return
    zoomst(cv, t, 'tri', m1, t1, z=(1.0, 1.04), gain=0.42); three(cv, t, on(t, m1), [on(t, m) for m in (m2, m3, m4)], title_='三个问题', size=P(56, 62))
