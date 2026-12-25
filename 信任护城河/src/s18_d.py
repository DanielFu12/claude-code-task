# 第 18 期分镜 · 06 这份放心，是怎么丢的（f1–f6）+ 07 验证清单（v1–v6）+ 08 答案（z1–z5）
def s_f1(cv, t, t0, t1):
    zoomst(cv, t, 'tri', t0, t1, z=(1.0, 1.06)); big(cv, '三种丢法', CX, P(330, 215), P(120, 124), on(t, WT('f1', '常见的有') - 0.1), GOLD, GOLDG)
    [tagpt(cv, 'tri', 'abc'[i], '第%s种' % '一二三'[i], on(t, WT('f1', '三种丢法') + 0.25 * i), SKY, size=P(46, 50)) for i in range(3)]


def head(cv, t, t0, n, s, te=None):
    """第几种丢法：小标题"""
    a = on(t, t0) if te is None else fade(t, t0, te, 0.3, 0.2); label(cv, n, CX, P(300, 180), P(46, 46), MUTE, a, 'sans_black'); label(cv, s, CX, P(380, 256), P(68, 72), GOLD, a, 'sans_black')


def s_f2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('f2', '开头的心脏', '飞机零件也有', '美国有一家', '专门研究', '这些零件，经过', '卖得却比', '二零二五财', '放心还在', '有一部分，搬')
    if t < m1:
        zoomst(cv, t, 'tri', t0, m1, z=(1.04, 1.0), gain=0.8); head(cv, t, t0 + 0.1, '第一种', '有人替大家，全验过了'); return
    if t < m2: stentshot(cv, t, m1, m2, '心脏支架，就是这样', 'cath5'); return
    if t < m4:
        if t < m3: shot(cv, t, 'air_mech', m2, m3); low(cv, t, m2 + 0.1, '飞机零件，也有类似的事'); return
        shot(cv, t, 'blade1' if has('blade1') else 'air_eng2', m3, m4, z=(1.02, 1.09)); low(cv, t, WT('f2', '叫海科') - 0.1, '海科（HEICO）', '美国公司'); return
    if t < m5: shot(cv, t, 'cfm4' if has('cfm4') else 'cfm1', m4, m5, z=(1.02, 1.09)); low(cv, t, m4 + 0.1, '功能一样的，自己做', '研究原厂的零件'); return
    if t < m6: shot(cv, t, 'cfm3' if has('cfm3') else 'air_eng2', m5, m6, z=(1.02, 1.1)); low(cv, t, m5 + 0.1, '美国联邦航空局，批准'); return
    if t < m7: doc(cv, t, 'heico', m6, m7, m6 + 0.1, dur=1.0, cap='海科 2025 年年报'); low(cv, t, m6 + 0.1, '比原厂便宜一大截', col=GOLD); return
    if t < m8:
        bgshot(cv, t, 'air_mech', m7, m8, 0.13); a = on(t, m7); title(cv, '海科，2025 财年', a, WHITE, P(330, 190), P(62, 64)); num(cv, CX, P(520, 330), '45', '亿美元', on(t, WT('f2', '近四十五') - 0.1), P(200, 200), P(84, 90), pre='近'); x0, x1, y = P(90, 360), P(990, 1560), P(840, 600); k = ease(lin(t, WT('f2', '七成左右') - 0.1, WT('f2', '七成左右') + 0.7)); box(cv, x0, y - 60, x1, y + 60, (0.22, 0.25, 0.32), a, 18)
        if k > 0.01: box(cv, x0, y - 60, x0 + (x1 - x0) * 0.70 * k, y + 60, TEAL, a, 18); label(cv, '约七成', x0 + (x1 - x0) * 0.35, y, P(56, 58), WHITE, on(t, WT('f2', '七成左右') + 0.3), 'sans_black')
        label(cv, '来自跟飞机零件有关的业务', CX, y + P(140, 130), P(54, 56), WHITE, on(t, WT('f2', '来自跟') - 0.1), 'sans_black'); source(cv, '海科 2025 年年报', a); return
    skyb(cv, t, m8, 0.22); a = on(t, m8); title(cv, '放心，还在', a, WHITE, P(330, 200), P(72, 76)); xa, xb = P(290, 560), P(790, 1360); y = P(720, 470); R = P(190, 190); k = ease(lin(t, m9, m9 + 1.0))
    for x, ic, s_, c, on_ in ((xa, 'sell', '原厂的牌子', GOLD, 1 - 0.55 * k), (xb, 'verified', '一张批准书', TEAL, 0.25 + 0.75 * k)):
        L = layer(); circle(L, (x, y), R, fill=True); fill(cv, L, mix(INK, c, 0.10 + 0.22 * on_), a); L = layer(); circle(L, (x, y), R, 5); stroke_layer(cv, L, mix(LINE, c, on_), a, glow=0.7 * on_); icon(cv, ic, x, y, P(170, 180), mix(LINE, WHITE, on_), a); label(cv, s_, x, y + R + P(70, 66), P(54, 58), mix(MUTE, WHITE, on_), a, 'sans_black')
    pts = bez((xa + R * 0.7, y - R * 0.8), (CX, y - R * P(1.9, 0.95)), (xb - R * 0.7, y - R * 0.8)); path(cv, pts, TEAL, a, k, 6, 0.6); flow(cv, pts, t, WHITE, a * k, 5, 0.35, 7); label(cv, '一部分，搬过去了', CX, y + R + P(230, 190), P(66, 70), TEAL, on(t, m9 + 0.2), 'sans_black')


def s_f3(cv, t, t0, t1):
    m0, m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('f3', '还是那个泰诺', '二零零九年', '里有黑色' if False else '有黑色的小点', '工厂后来', '却还接着', '从接到投诉', '二零一五年', '检方和公司', '同一个牌子', '这一次')
    if t < m0: zoomst(cv, t, 'tri', t0, m0, z=(1.0, 1.04), gain=0.8); head(cv, t, t0 + 0.1, '第二种', '自己把信用花掉了'); return
    if t < m1: shot(cv, t, 'tyl3' if has('tyl3') else 'tyl1', m0, m1, z=(1.02, 1.08)); low(cv, t, m0 + 0.05, '还是那个泰诺'); return
    if t < m3: shot(cv, t, 'baby_mom', m1, m3); low(cv, t, m1 + 0.2, '一位顾客，来投诉', '2009 年', te=m2); low(cv, t, m2 + 0.05, '婴儿药水里，有黑色小点'); return
    if t < m5: shot(cv, t, 'pill_fac' if t < m4 else 'pill_mac', m3 if t < m4 else m4, m4 if t < m4 else m5); low(cv, t, WT('f3', '查出了金属') - 0.1, '查出了金属碎屑', '工厂', te=m4 - 0.02); low(cv, t, m4 + 0.05, '又接着生产了几个月', col=GOLD); return
    if t < m6:
        bgshot(cv, t, 'cal', m5, m6, 0.12); a = on(t, m5); x0, x1, y = P(120, 320), P(960, 1600), P(760, 480); k = ease(lin(t, m5 + 0.4, WT('f3', '隔了将近') + 0.3)); L = layer(); line(L, (x0, y), (x1, y), 6); stroke_layer(cv, L, LINE, a); path(cv, [(x0, y), (x1, y)], RED, a, k, 12, 0.6); [(icon(cv, 'circle', x, y, 40, c, a * q), label(cv, s_, x + d, y + 84, P(54, 58), WHITE, a * q, 'sans_black')) for x, s_, q, c, d in ((x0, '接到投诉', 1, WHITE, P(40, 0)), (x1, '全部召回', on(t, WT('f3', '到全部召回') - 0.1), RED, P(-40, 0)))]; big(cv, '将近一年', CX, y - P(140, 120), P(110, 120), on(t, WT('f3', '隔了将近') - 0.1), PINK); return
    if t < m7: shot(cv, t, 'judge', m6, m7, off=2.0); low(cv, t, m6 + 0.1, '这家子公司，认罪', '2015 年', te=WT('f3', '同意交') - 0.1); label(cv, '同意交', P(46, 86), P(1050, 620), P(44, 46), GOLD, on(t, WT('f3', '同意交') - 0.05), 'sans_bold', 'l', shadow=0.9); num(cv, P(56, 96), P(1186, 744), '2500', '万美元', on(t, WT('f3', '同意交') - 0.05), P(150, 160), anchor='l'); return
    if t < m8: shot(cv, t, 'scales', m7, m8); low(cv, t, m7 + 0.1, '没有人因此受伤', '检方和公司都说'); return
    deep(cv, t); a = 1.0; B = [(70, 330, 1010, 730), (70, 800, 1010, 1200)] if VERT else [(120, 250, 920, 790), (1000, 250, 1800, 790)]
    for (x0, y0, x1, y1), ts, yr, s1, s2, c in zip(B, (m8, m9), ('1982', '2009'), ('被人投了毒', '问题出在自己手里'), ('把客户，找了回来', '把信用，花掉了'), (TEAL, RED)):
        k = on(t, ts); card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.86), k), 0.94, mix(LINE, c, k), r=26, w=4, glow=0.4 * k); xc = (x0 + x1) / 2; big(cv, yr, xc, y0 + P(92, 120), P(96, 120), k, c); label(cv, s1, xc, y0 + P(208, 280), P(60, 62), WHITE, on(t, ts + 0.6), 'sans_black'); label(cv, s2, xc, y0 + P(306, 400), P(60, 62), c, on(t, WT('f3', '它把客户') - 0.1 if yr == '1982' else WT('f3', '问题出在') + 0.7), 'sans_black')


def s_f4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('f4', '二零零八年', '当时全国查了', '二十二家', '其他八十七', '可是四年多', '宁愿托人', '二零一三年', '每人离境')
    if t < m1: shot(cv, t, 'mk_cold', t0, m1); low(cv, t, t0 + 0.2, '还会连累没出事的同行', '信用坏了'); return
    if t < m2: shot(cv, t, 'milk_gl', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.1, '三聚氰胺事件', '2008 年，国产奶粉'); return
    if t < m5:
        deep(cv, t); a = on(t, m2, 0.25); cols, rows = P(10, 22), P(11, 5); dx, dy = P(92, 74), P(68, 92); x0 = CX - (cols - 1) * dx / 2; y0 = P(430, 300); q, g = on(t, m3), on(t, m4); title(cv, '全国查了 109 家奶粉厂', a, WHITE, P(320, 190), P(64, 66))
        folks(cv, x0, y0, cols, 109, dx, dy, P(60, 66), a, lambda i: (mix((0.56, 0.62, 0.72), RED, q), 1.0) if i < 22 else (mix((0.56, 0.62, 0.72), TEAL, g), 1.0), 'factory')
        ya = P(1230, 800); label(cv, '22 家检出问题', P(290, 600), ya, P(56, 60), PINK, q, 'sans_black'); label(cv, '87 家没有检出', P(780, 1320), ya, P(56, 60), TEAL, g, 'sans_black'); source(cv, '国家质检总局，2008 年 9 月 16 日公布', a); return
    if t < m6: shot(cv, t, 'milk_sw' if False else 'baby_milk', m5, m6); low(cv, t, m5 + 0.1, '四年多以后'); return
    if t < m7: d = (m7 - m6) / 2; j = min(1, int((t - m6) / d)); shot(cv, t, ('mp1', 'lowu1')[j], m6 + j * d, m6 + (j + 1) * d, z=(1.02, 1.07)); low(cv, t, m6 + 0.05, '托人，从香港带奶粉', '很多内地的家长'); return
    shot(cv, t, 'mp2', m7, t1, z=(1.0, 1.10)); low(cv, t, m7 + 0.1, '香港开始规定', '2013 年 3 月', te=m8 - 0.02); low(cv, t, m8 + 0.02, '每人最多，只能带两罐', '离境的时候', col=GOLD)


def s_f5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('f5', '你敢不敢', '很多人敢', '因为按照', '七天之内', '买错了，摔不疼', '大家就敢试试', '这时候，牌子')
    if t < m1:
        skyb(cv, t, t0, 0.24); head(cv, t, t0 + 0.1, '第三种', '地上，铺了一层垫子'); k = eback(lin(t, t0 + 1.0, t0 + 1.6), 1.0); spr(cv, 'mat', CX, P(1080, 700), P(330, 330) * max(0.02, k), on(t, t0 + 1.0)); return
    if t < m2: shot(cv, t, 'shop_phone' if VERT else 'typing_phone', m1, m2); low(cv, t, m1 + 0.1, '没听过牌子的衣服，敢买吗？', size=P(66, 84)); return
    if t < m3: shot(cv, t, 'px_tape', m2, m3); low(cv, t, m2, '很多人敢', col=GOLD); return
    if t < m5: doc(cv, t, 'law', m3, m5, m4, dur=2.2, cap='《消费者权益保护法》第二十五条 · 中国政府网', w=P(0.80, 0.80)); low(cv, t, m4 + 0.1, '七天之内，无理由退货', '网上买的大多数东西', col=GOLD, size=P(72, 84)); return
    if t < m6:
        skyb(cv, t, m5, 0.24); label(cv, '买错了，摔不疼', CX, P(340, 215), P(92, 100), GOLD, on(t, m5), 'sans_black'); yb = P(1080, 720); spr(cv, 'mat', CX, yb, P(330, 330), 1.0); u = lin(t, m5 + 0.1, m5 + 1.3); hop = abs(math.cos(min(1.0, u * 1.35) * math.pi * 1.5)) * (1 - u) ** 0.9; spr(cv, 'buyer', CX, yb - P(230, 230) - P(330, 220) * hop, P(260, 230), 1.0); return
    if t < m7: shot(cv, t, 'cl_try', m6, m7); low(cv, t, m6 + 0.05, '敢试便宜的、没名气的'); return
    shot(cv, t, 'cl_rack', m7, t1); low(cv, t, m7 + 0.1, '牌子能多卖的钱，也少了', '摔不疼了')


def s_f6(cv, t, t0, t1):
    m1, m2, m3, m4 = M('f6', '信用被花掉', '摔下来不疼', '这三件事', '原来那份'); zoomst(cv, t, 'tri', t0, t1, z=(1.05, 1.0), gain=0.30); a = on(t, t0)
    rows3(cv, t, [('verified', '差别，被验平了', t0 + 0.1, TEAL), ('money_off', '信用，被花掉了', m1, RED), ('layers', '摔下来，不疼了', m2, SKY)], P(480, 290), P(230, 175), P(180, 146)); label(cv, '发生一件，“不敢”就贬值', CX, P(1190, 800), P(70, 76), GOLD, on(t, m4), 'sans_black')


LIST = (('v2', '第一，', '从多高往下跳，摔的是谁？', '损失多大？做决定的人疼不疼？', RED), ('v3', '第二，', '伞和伞，真的有差别吗？', '懂行的客户，还愿不愿意多付？', GOLD), ('v4', '第三，', '叠伞的人，自己敢不敢跳？', '出过什么事？谁先扛？', TEAL))
def s_v1(cv, t, t0, t1):
    mv5, mr1, mr2, m6, m6b, m6c = WT('v5', '再看两个') - 0.1, WT('v5', '是不是只因为') - 0.1, WT('v5', '会不会有一天') - 0.1, tl.T('v6'), WT('v6', '翻一翻年报') - 0.1, WT('v6', '再找一个') - 0.1; mk = WT('v1', '先别急着') - 0.1; m0 = tl.T('v2') - 0.4
    if t < m0 - 0.1: shot(cv, t, 'mt_talk', t0, m0); low(cv, t, t0 + 0.5, '“客户离不开我们”', '下次听到一家公司说', te=mk - 0.02); low(cv, t, mk + 0.02, '先别急着点头', col=GOLD); return
    if t < m6 - 0.15:
        zoomst(cv, t, 'rig', m0, m6, z=(1.0, 1.04), gain=0.26); a = on(t, m0 - 0.05); title(cv, '验证清单', a, GOLD, P(290, 168), P(66, 64)); x0, x1 = P(50, 230), P(1030, 1690); h = P(196, 118); g = P(216, 128); y0 = P(360, 218)
        for i, (lid, w, s1, s2, c) in enumerate(LIST):
            ts = WT(lid, w) - 0.1; k = on(t, ts); y = y0 + i * g; card(cv, x0, y, x1, y + h, mix((0.05, 0.06, 0.085), mix(c, INK, 0.86), k), 0.94 * a, mix(LINE, c, k), r=22, w=3, glow=0.35 * k); L = layer(); circle(L, (x0 + 62, y + h / 2), 34, fill=True); fill(cv, L, mix(GDIM, c, k), a); label(cv, str(i + 1), x0 + 62, y + h / 2 - 1, 42, INK, a, 'sans_black', shadow=0)
            if VERT: label(cv, s1, x0 + 106, y + 64, 58, WHITE, k, 'sans_black', 'l'); label(cv, s2, x0 + 112, y + 138, 42, mix(c, WHITE, 0.45), on(t, ts + 1.6), 'sans_bold', 'l')
            else: label(cv, s1, x0 + 106, y + h / 2, 50, WHITE, k, 'sans_black', 'l'); label(cv, s2, x1 - 34, y + h / 2, 38, mix(c, WHITE, 0.45), on(t, ts + 1.6), 'sans_bold', 'r')
        kr = on(t, mv5)
        for j, (ts, s1) in enumerate(((mr1, '多付的钱，只因为不知道？'), (mr2, '会不会有一天，伞都被验一遍？'))): y = y0 + 3 * g + P(16, 14) + j * P(136, 116); k = on(t, ts); card(cv, x0, y, x1, y + P(116, 100), mix((0.05, 0.06, 0.085), mix(ORANGE, INK, 0.86), k), 0.94 * a, mix(LINE, ORANGE, k), r=20, w=3, glow=0.3 * k); icon(cv, 'warning', x0 + 62, y + P(58, 50), 58, mix(GDIM, ORANGE, max(kr * 0.6, k)), a); label(cv, s1, x0 + 106, y + P(58, 50), P(56, 48), WHITE, k, 'sans_black', 'l')
        return
    if t < m6b: 
        mx = WT('v6', '看看同一个') - 0.1; shot(cv, t, 'type_desk' if t < mx else 'news_tab', m6 - 0.15 if t < mx else mx, mx if t < mx else m6b); low(cv, t, WT('v6', '查一查') - 0.1, '查召回公告', '线索一', te=mx - 0.02); low(cv, t, mx + 0.02, '谁家多，谁家少', '同一个行业里', te=WT('v6', '别忘了') - 0.1); low(cv, t, WT('v6', '别忘了') - 0.05, '跟各家的销量比一比', '别忘了'); return
    if t < m6c: shot(cv, t, 'sg_pile', m6b, m6c, off=6.0); low(cv, t, m6b + 0.1, '翻年报', '线索二', te=WT('v6', '看看它涨价') - 0.1); low(cv, t, WT('v6', '看看它涨价') - 0.05, '涨价以后，大客户还在不在', '线索二', size=P(68, 84)); return
    shot(cv, t, 'sg_shake', m6c, t1, gain=0.75); u = WT('v6', '你自己家里') - 0.1; low(cv, t, m6c + 0.05, '再找一个行内人', '线索三', te=u - 0.02); low(cv, t, u + 0.02, '你自己家里，用哪一种？', '问他一句', col=GOLD)


def s_z1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('z1', '心脏支架', '可是差别被', '光靠牌子', '头疼药', '差别也几乎', '多付的那些', '是因为不知道', '重要，和值钱')
    if t >= m8 - 0.12: shot(cv, t, 'eagle', m8 - 0.12, t1, z=P((1.02, 1.08), (1.30, 1.34)), c0=P(None, (0.5, 0.36)), cap=False, gain=0.8); big(cv, '重要', P(CX, 560), P(620, 330), P(170, 180), on(t, m8), WHITE); big(cv, '≠', P(CX, 960), P(800, 330), P(150, 180), on(t, WT('z1', '本来就是') - 0.1), RED); big(cv, '值钱', P(CX, 1360), P(980, 330), P(170, 180), on(t, WT('z1', '值钱，') - 0.1), GOLD, GOLDG); return
    deep(cv, t); u = 1 - ease(lin(t, m8 - 0.4, m8 - 0.14)); title(cv, '回到开头的两样东西', on(t, t0 + 0.05) * u, GOLD, P(310, 184), P(62, 62)); B = [(60, 390, 1020, 790), (60, 840, 1020, 1240)] if VERT else [(100, 250, 930, 830), (990, 250, 1820, 830)]
    for (x0, y0, x1, y1), nm, s_, ts, h, kd, te, res, c in zip(B, ('stent', 'drug_a'), ('心脏支架', '头疼药'), (m1, m4), (0.95, 0.22), (m2, m5), (m3, m6), ('很难卖高价', '多付，因为不知道'), (SKY, PINK)):
        k = on(t, ts) * u; kk = max(on(t, ts), 0.55 * on(t, WT('z1', '两样东西') - 0.2)) * u; card(cv, x0, y0, x1, y1, (0.06, 0.07, 0.10), 0.94 * u * on(t, t0 + 0.1), mix(LINE, c, on(t, ts)), r=26, w=3); spr(cv, nm, x0 + P(170, 170), y0 + P(170, 190), (P(186, 200) if nm == 'stent' else P(230, 250)), kk); label(cv, s_, x0 + P(170, 170), y1 - P(66, 200), P(50, 52), WHITE, kk, 'sans_black'); X0, X1 = x0 + P(340, 340), x1 - 50
        for j, (nm2, v0, v1, tk, c2) in enumerate((('摔得多重', h, h, ts, RED), ('差多少', 0.7, 0.03, kd, GOLD))):
            yy = y0 + P(70, 90) + j * P(120, 150); label(cv, nm2, X0 - 12, yy, P(42, 44), WHITE, k, 'sans_black', 'l'); q = ease(lin(t, tk + 0.1, tk + 0.9)); v = v0 * q if j == 0 else v0 + (v1 - v0) * q; L = layer(); rect(L, X0, yy + 34, X1, yy + 68, r=14); fill(cv, L, (0.15, 0.17, 0.21), k); L = layer(); rect(L, X0, yy + 34, X0 + max(12, (X1 - X0) * v), yy + 68, r=14); fill(cv, L, c2, k)
        label(cv, res, P((X0 + X1) / 2, (x0 + x1) / 2), y1 - P(66, 80), P(54, 64), c, on(t, te) * u, 'sans_black')


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('z2', '因为买错了', '又因为', '我们自己看不出来', '于是只好', '去找一个信得过')
    if t < m1:
        zoomst(cv, t, 'airst', t0, m1, z=(1.04, 1.08), shade=0.35); q = on(t, WT('z2', '为什么有些') - 0.1); X = P(CX, 600)
        big(cv, '为什么有些东西', X, P(1010, 400), P(110, 112), q, WHITE); big(cv, '我们不敢买便宜的？', X, P(1150, 550), P(100, 108), q, GOLD, GOLDG); return
    if t < m2: shot(cv, t, 'glider1', m1, m2); low(cv, t, m1 + 0.05, '因为，我们摔不起'); return
    if t < m4:
        zoomst(cv, t, 'shopc', m2, m4, z=(1.0, 1.06))
        fa, fb = fade(t, m2 + 0.2, m3, 0.3, 0.2), on(t, m3 + 0.02)
        if VERT: label(cv, '哪一具，更可靠？', CX, 320, 84, WHITE, fa, 'sans_black'); label(cv, '我们自己，看不出来', CX, 320, 84, GOLD, fb, 'sans_black')
        else:      # 横版：两行放在两具伞包中间的空墙上，不压伞包
            for a, b, c, f in (('哪一具', '更可靠？', WHITE, fa), ('我们自己', '看不出来', GOLD, fb)): label(cv, a, 1000, 510, 84, c, f, 'sans_black'); label(cv, b, 1000, 624, 84, c, f, 'sans_black')
        return
    if t < m5: shot(cv, t, 'usd_cnt', m4, m5); low(cv, t, m4 + 0.1, '只好多付一点钱'); return
    shot(cv, t, 'sg_deal', m5, t1, off=6.0); low(cv, t, m5 + 0.05, '找一个信得过的人', col=GOLD)


def s_z3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z3', '有的公司，靠的是让你害怕', '有的公司，靠的是让你不用', '前一种', '后一种')
    if t < m1: shot(cv, t, 'st_wave' if False else 'mt_sil', t0, m1, z=(1.02, 1.08), off=5.0); low(cv, t, t0 + 0.15, '“不敢”，不是护城河', col=GOLD); return
    zoomst(cv, t, 'z3', m1, t1, z=(1.0, 1.05)); xa, xb = P(290, pt('z3', 'a')[0]), P(790, pt('z3', 'b')[0]); y = P(330, 215)
    qa, qb = WT('z3', '怕有人把') - 0.1, WT('z3', '不怕你拆') - 0.1; fa, fb = (1, 1) if VERT else (1 - on(t, qa - 0.3, 0.28), 1 - on(t, qb - 0.3, 0.28))      # 横版伞包占满下半屏：答案换在同一行上
    y = P(330, 168); label(cv, '让你害怕', xa, y, P(78, 78), PINK, on(t, m1 + 0.1) * fa, 'sans_black'); label(cv, '让你不用害怕', xb, y, P(70, 78), TEAL, on(t, m2 + 0.1) * fb, 'sans_black'); ya = P(1118, 168)
    label(cv, '怕有人说破', xa, ya, P(64, 78), P(WHITE, PINK), on(t, qa), 'sans_black'); label(cv, '不怕你拆开看', xb, ya, P(64, 78), P(WHITE, TEAL), on(t, qb), 'sans_black')


def s_z4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z4', '他说：应该能', '要是他说', '我背着它', '你还会只问'); r3d(cv, t, 'z4', shade=0.45); X, Y = P(CX, 1480), P(330, 520)
    label(cv, '他说：“应该能。”', X + P(0, 50), Y, P(84, 72), WHITE, fade(t, m1, m2, 0.3, 0.25), 'sans_black'); k = fade(t, WT('z4', '这具伞是我叠') - 0.1, m4 - 0.02 if VERT else m3 + 0.05, 0.3, 0.25); label(cv, '“这具伞，是我叠的。%s' % P('', '”'), X, P(310, 530), P(76, 72), WHITE, k, 'serif_semi'); label(cv, '我背着它，先跳给你看。”', X, P(420, 336), P(76, 76), GOLD, min(k, on(t, m3)) if VERT else 0, 'serif_semi'); label(cv, '还会只问价钱吗？', X, Y, P(92, 90), GOLD, on(t, m4 + P(0.05, 1.05)), 'sans_black')      # 横版：人从柜台后走到画面中间，走稳了字才出来


def s_z5(cv, t, t0, t1):
    m1, m2, m3 = M('z5', '差别，会让人', '可真正的护城河', '第一个跳下去'); tj = WT('z5', '第一个跳下去') + 0.35
    if t < m1: shot(cv, t, 'rg_wait', t0, m1); low(cv, t, t0 + 0.1, '重要，会让人害怕'); return
    if t < m2: shot(cv, t, 'usd_cnt', m1, m2, off=6.0); low(cv, t, m1 + 0.05, '差别，会让人多付钱'); return
    if t < tj: r3d(cv, t, 'z5a', shade=0.35); label(cv, '真正的护城河', P(CX, 300), P(310, 330), P(92, 84), GOLD, on(t, m2 + 0.05), 'sans_black'); return
    r3d(cv, t, 'z5', shade=0.0)
    if t < tj + 0.25: cv += 0.12 * (1 - lin(t, tj, tj + 0.25))
