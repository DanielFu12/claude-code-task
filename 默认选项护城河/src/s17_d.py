# 第 17 期分镜 · 06 印子是怎么没的（f1–f7）+ 07 验证清单（v1–v6）+ 08 答案（z1–z5）
def s_f1(cv, t, t0, t1):
    zoomst(cv, t, 'f1', t0, t1 + 0.4, z=(1.0, 1.05), snow=0.35, shade=0.35); I = _r3info('f1_' + _o)['pts']; low(cv, t, t0 + 0.2, '三种丢法', '靠默认和习惯得来的优势', size=P(108, 124), grad=GOLDG, col=GOLD)
    for i, c in enumerate(QCOL): x, y = I['k%d' % i][0] * W, I['k%d' % i][1] * H; z_ = pop(t, WT('f1', '三种丢法') - 0.1 + 0.18 * i); L = layer(); circle(L, (x, y), 40 * z_[0], fill=True); fill(cv, L, c, z_[1]); label(cv, str(i + 1), x, y - 1, 50 * z_[0], INK, z_[1], 'sans_black', shadow=0)


def wchip(cv, i, s, a):
    """第几种丢法：左上角小牌"""
    if a <= 0: return
    c = QCOL[i]; x, y = P(60, 110), P(250, 190); w = text_w(s, 'sans_black', 46) + 130; card(cv, x, y - 46, x + w, y + 46, mix(c, INK, 0.82), 0.95 * a, c, r=46, w=3, glow=0.4); L = layer(); circle(L, (x + 48, y), 30, fill=True); fill(cv, L, c, a); label(cv, str(i + 1), x + 48, y - 1, 38, INK, a, 'sans_black', shadow=0); label(cv, s, x + 96 - 16, y, 46, WHITE, a, 'sans_black', 'l')


def s_f2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('f2', w) - 0.1 for w in ('二零二四年', '违反了', '后来的判决', '每份默认', '也就是说', '谷歌不服', '它说')]; mm = WT('f2', '谷歌靠这些') - 0.1
    if t < m1: shot(cv, t, 'sl_fly', t0, m1, z=(1.04, 1.1), gain=0.8); low(cv, t, HIT['w1'] - 0.1, '摆雪橇的规矩，变了', '第一种'); return
    if t < m3: cut(cv, t, [(m1, 'court1', dict(z=(1.02, 1.08))), (mm, 'court3', dict(z=(1.02, 1.1))), (m2, 'judge', {})], m3); wchip(cv, 0, '规矩变了', 1.0); low(cv, t, m1 + 0.05, '法院判定', '2024 年，美国', te=mm); low(cv, t, mm + 0.05, '靠默认协议，维持垄断', '谷歌', te=m2); low(cv, t, m2 + 0.05, '违反了反垄断法', '谷歌', col=PINK); return
    if t < m5: doc(cv, t, 'year', m3, m5, HIT['yr1'] - 0.7, cap='美国联邦法院最终判决书，2025 年 9 月 · 公有领域' if 0 else '美国联邦法院最终判决书，2025 年 · 公有领域'); wchip(cv, 0, '规矩变了', 1.0); low(cv, t, m3 + 0.2, '没有禁止它付钱', '后来的判决', te=m4, y=P(1186, 744)); low(cv, t, HIT['yr1'] - 0.45, '最长，只能签一年', '每份默认协议', y=P(1186, 744), size=P(100, 116), grad=GOLDG, col=GOLD); return
    if t < m6: shot(cv, t, 'g_sign', m5, m6, z=(1.04, 1.1)); wchip(cv, 0, '规矩变了', 1.0); low(cv, t, m5 + 0.6, '年年都要重新谈', '这个位置'); return
    if t < m7: shot(cv, t, 'g_open', m6, m7, z=(1.02, 1.07)); wchip(cv, 0, '规矩变了', 1.0); low(cv, t, m6 + 0.1, '谷歌不服，已经上诉'); return
    shot(cv, t, 'g_open', m7, t1, gain=0.40, cap=False, z=(1.07, 1.12)); quote(cv, P(60, 260), P(560, 330), P(1020, 1660), P(['“人们用谷歌，是因为想用，', '不是因为被迫。”'], ['“人们用谷歌，是因为想用，不是因为被迫。”']), P(['People use Google because they want to,', 'not because they’re forced to.'], ['People use Google because they want to, not because they’re forced to.']), '谷歌官方博客', on(t, m7, 0.3), t, m7, size=P(68, 66), esize=P(44, 46), hl=(0,))


def s_f3(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('f3', w) - 0.1 for w in ('三位美国', '银行卡换新', '退订会员', '按他们的')]; mf = WT('f3', '因为有人忘') - 0.1
    if t < m2: cut(cv, t, [(t0, 'penny', {'off': 2.3}), (m1, 'cardph', {})], m2); low(cv, t, HIT['w2'] - 0.1, '赚的，是人忘了退的钱', '第二种', te=m1); wchip(cv, 1, '靠人忘了退', on(t, m1)); low(cv, t, m1 + 0.05, '查过银行卡的数据', '三位美国经济学家'); return
    if t < m4:
        bgshot(cv, t, 'cardph', m2, m4, 0.13); a = on(t, m2, 0.25); wchip(cv, 1, '靠人忘了退', 1.0); title(cv, '每个月，有多少人退订', a, WHITE, P(410, 300), P(62, 60)); n = 13; X0, X1, yb = P(90, 400), P(990, 1520), P(1100, 780); dx = (X1 - X0) / n; j = 6; hs = [0.20, 0.17, 0.19, 0.16, 0.18, 0.17, 0.92, 0.36, 0.24, 0.19, 0.17, 0.18, 0.16]; hm = P(520, 380); g = lin(t, m2 + 0.05, m2 + 1.0) * n
        for i in range(n):
            k = ease(clamp(g - i)) if i != j else ease(lin(t, HIT['newc'] + 0.0, HIT['newc'] + 0.6)); q = ease(lin(t, HIT['newc'] + 0.15, HIT['newc'] + 0.75)); h = max(8, hm * ((0.17 * k + (hs[i] - 0.17) * q) if i in (j + 1, j + 2) else hs[i] * (k if i != j else 0.18 * ease(clamp(g - i)) + 0.82 * k))); L = layer(); rect(L, X0 + i * dx + 8, yb - h, X0 + (i + 1) * dx - 8, yb, r=8); fill(cv, L, GOLD if i == j else (0.42, 0.50, 0.64), a * clamp(g - i))
        L = layer(); line(L, (X0, yb), (X1, yb), 4); stroke_layer(cv, L, LINE, a); label(cv, '换卡那个月', X0 + (j + .5) * dx, yb + P(54, 46), P(48, 46), GOLD, on(t, m2 + 0.3), 'sans_black'); label(cv, '退订的人，明显变多', CX, P(1240, 868) if VERT else P(0, 868), P(66, 0) or 1, WHITE, on(t, HIT['newc']), 'sans_black') if VERT else label(cv, '明显变多', X0 + (j + 2.6) * dx, yb - hm * 0.80, 62, WHITE, on(t, HIT['newc'] + 0.2), 'sans_black'); source(cv, '埃纳夫等，2025 年；柱高为示意', a); return
    deep(cv, t); a = on(t, m4, 0.25); wchip(cv, 1, '靠人忘了退', 1.0); title(cv, '在研究的那些订阅里', a, WHITE, P(410, 300), P(60, 60)); k = ease(lin(t, m4 + 0.2, m4 + 0.8)); k2 = ease(lin(t, mf, HIT['dbl'] + 0.1)); x1, x2 = P(320, 700), P(760, 1220); w = P(280, 260); yb = P(1130, 790); h = P(290, 200)
    for x, kk, s in ((x1, k, '没人忘了退'), (x2, k, '有人忘了退')): L = layer(); rect(L, x - w / 2, yb - h * kk, x + w / 2, yb, r=10); fill(cv, L, (0.42, 0.50, 0.64), a); label(cv, s, x, yb + P(56, 46), P(50, 48), WHITE, a, 'sans_black')
    L = layer(); rect(L, x2 - w / 2, yb - h - 8 - h * k2, x2 + w / 2, yb - h - 8, r=10); fill(cv, L, GOLD, a * (k2 > 0.02)); label(cv, '商家的收入', x1, yb - h - P(48, 40), P(42, 40), MUTE, a, 'sans_bold'); z_ = pop(t, HIT['dbl'] - 0.05); big(cv, '约 2 倍', x1, yb - h * P(1.75, 1.72), P(110, 104), z_[1], GOLD, GOLDG, scale=z_[0]); source(cv, '埃纳夫等，《美国经济评论》2025 年；平均估算', a)


def s_f4(cv, t, t0, t1):
    m = [WT('f4', w) - 0.1 for w in ('二零二五年', '亚马逊同意', '美国的监管', '它没有经过', '当时想取消', '亚马逊没有', '它说')]
    if t < m[0]: shot(cv, t, 'coins', t0, m[0], off=3); wchip(cv, 1, '靠人忘了退', 1.0); low(cv, t, t0 + 0.2, '不牢靠', '这样赚来的钱', size=P(110, 124), col=PINK); return
    if t < m[2]: shot(cv, t, 'az_3', m[0], m[2], z=(1.02, 1.1)); wchip(cv, 1, '靠人忘了退', 1.0); label(cv, '亚马逊，2025 年和解', P(56, 96) - 12, P(1050, 620), P(44, 46), GOLD_HI, on(t, m[1]), 'sans_black', 'l', shadow=0.9); num(cv, P(56, 96), P(1186, 744), '25', '亿美元', on(t, HIT['n25'] - 0.1), P(150, 150), anchor='l'); return
    if t < m[4]: shot(cv, t, pick('ftc', 'court2'), m[2], m[4], z=P((1.42, 1.50), (1.18, 1.26))); wchip(cv, 1, '靠人忘了退', 1.0); low(cv, t, m[2] + 0.1, '监管部门说', '美国', te=m[3]); low(cv, t, m[3] + 0.05, '没有明确同意，就开通了', '一些用户', size=P(72, 88)); return
    if t < m[5]:
        bgshot(cv, t, 'of_type', m[4], m[5], 0.13); a = on(t, m[4], 0.25); wchip(cv, 1, '靠人忘了退', 1.0); title(cv, '当时，想取消会员', a, WHITE, P(410, 300), P(62, 60)); tp, tc = WT('f4', '要过四个') - 0.15, WT('f4', '点六次') - 0.1
        B = P([(110 + (i % 2) * 450, 500 + (i // 2) * 310, 110 + (i % 2) * 450 + 390, 500 + (i // 2) * 310 + 250) for i in range(4)], [(190 + i * 395, 390, 190 + i * 395 + 340, 700) for i in range(4)]); cl_ = [(0, .70), (1, .30), (1, .72), (2, .70), (3, .30), (3, .72)]
        for i, (x0, y0, x1, y1) in enumerate(B): k = on(t, tp + 0.13 * i, 0.25); box(cv, x0, y0, x1, y1, SCR, k, 18); ink(cv, '第 %d 页' % (i + 1), x0 + 30, y0 + 48, 40, k, f='sans_black'); [box(cv, x0 + 30, y0 + 90 + j * 28, x1 - 40 - j * 60, y0 + 104 + j * 28, GRY, k, 6) for j in range(2)]
        for j, (p, fx) in enumerate(cl_): x0, y0, x1, y1 = B[p]; ts = tc + 0.10 * j; k = on(t, ts, 0.2); xc, yc = x0 + (x1 - x0) * fx, y1 - 56; L = layer(); circle(L, (xc, yc), 32, fill=True); fill(cv, L, RED, k); label(cv, str(j + 1), xc, yc - 1, 38, WHITE, k, 'sans_black', shadow=0)
        label(cv, '四个页面，六次点击', CX, P(1200, 810), P(76, 80), PINK, on(t, tc + 0.3), 'sans_black'); source(cv, '据美国联邦贸易委员会；页面为示意', a); return
    shot(cv, t, 'az_3', m[5], t1, gain=0.42, cap=False, z=(1.1, 1.15)); a = on(t, m[5], 0.3); label(cv, '亚马逊没有承认违法', CX, P(500, 290), P(72, 78), WHITE, a, 'sans_black'); quote(cv, P(60, 330), P(640, 420), P(1020, 1590), P(['“亚马逊和公司高管，', '一直都遵守法律。”'], ['“亚马逊和公司高管，一直都遵守法律。”']), P(['Amazon and our executives', 'have always followed the law.'], ['Amazon and our executives have always followed the law.']), '亚马逊的声明，2025 年 9 月', on(t, m[6], 0.3), t, m[6], size=P(76, 68), esize=P(50, 48))


def s_f5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('f5', w) - 0.1 for w in ('以前，', '往后，', '你说一句话', '它直接', '或者替你')]
    if t < m1: slope(cv, t, 'f5', snow=0.35); low(cv, t, HIT['w3'] - 0.1, '替你选的，换了人', '第三种', grad=GOLDG, col=GOLD, size=P(92, 92), **sky(1030, 800)); return
    if t < m2: cut(cv, t, [(m1, 'ph_blue', {}), (WT('f5', '是浏览器') - 0.08, 'lap_home', {})], m2); wchip(cv, 2, '换了人来选', on(t, m1)); low(cv, t, m1 + 0.1, '是手机', '以前，替你摆雪橇的', te=WT('f5', '是浏览器') - 0.1); low(cv, t, WT('f5', '是浏览器') - 0.05, '是浏览器', '以前，替你摆雪橇的'); return
    bgshot(cv, t, 'ph_blue', m2, t1, 0.14); wchip(cv, 2, '换了人来选', 1.0) if not VERT else None; r = phone(cv, PHX, PHY, PHH, 1.0, (0.07, 0.08, 0.11)); x0, y0, x1, y1, s = r; w = x1 - x0; g = _e.GMASK; _e.GMASK = None; cx, cy = x0 + w / 2, y1 - 150 * s
    for j in range(3): L = layer(); circle(L, (cx, cy), (54 + j * 22 + 8 * math.sin(t * 5 + j)) * s, 4); stroke_layer(cv, L, LAV, 0.7 - 0.2 * j, glow=0.6)
    L = layer(); circle(L, (cx, cy), 46 * s, fill=True); fill(cv, L, LAV, 1.0); _e.GMASK = g; icon(cv, 'mic', cx, cy, 50 * s, INK); ink(cv, 'AI 助手', cx, y0 + 116 * s, 44 * s, 1, WHITE, 'c', 'sans_black')
    k1, k2, k3 = on(t, m3), on(t, m4), on(t, m5); box(cv, x0 + 110 * s, y0 + 190 * s, x1 - 28 * s, y0 + 282 * s, (0.24, 0.44, 0.86), k1, 26 * s); ink(cv, '附近哪家咖啡好？', x0 + 134 * s, y0 + 236 * s, 32 * s, k1, WHITE)
    box(cv, x0 + 28 * s, y0 + 320 * s, x1 - 70 * s, y0 + 470 * s, (0.17, 0.19, 0.24), k2, 26 * s); [box(cv, x0 + 56 * s, y0 + (356 + j * 32) * s, x1 - (110 + j * 60) * s, y0 + (370 + j * 32) * s, (0.62, 0.66, 0.74), k2, 6 * s) for j in range(3)]
    box(cv, x0 + 28 * s, y0 + 505 * s, x1 - 70 * s, y0 + 655 * s, (0.17, 0.19, 0.24), k3, 26 * s); icon(cv, 'storefront', x0 + 90 * s, y0 + 580 * s, 74 * s, GOLD, k3); ink(cv, '替你挑好了', x0 + 150 * s, y0 + 556 * s, 32 * s, k3, WHITE); ink(cv, '就这一家', x0 + 150 * s, y0 + 606 * s, 28 * s, k3, GOLD)
    side(cv, t, [('可能是一个 AI 助手', m2 + 0.2, m3, WHITE), ('你说一句话', m3 + 0.02, m4, WHITE), ('直接给答案', m4 + 0.02, m5, GOLD), ('或者替你挑好一家', m5 + 0.02, t1 + 1, GOLD)], size=P(76, 88))


def s_f6(cv, t, t0, t1):
    m = [WT('f6', w) - 0.1 for w in ('就在上个月', '第一次下降', '他认为', '谷歌当天', '到二零二六年', '还多了')]
    if t < m[3]: cut(cv, t, [(t0, 'cue_1', dict(z=(1.02, 1.08))), (m[0], 'cue_1', dict(z=(1.10, 1.16)))], m[3]); wchip(cv, 2, '换了人来选', 1.0) if 0 else None; low(cv, t, t0 + 0.3, '苹果高管，在法庭上说', '2025 年 5 月', te=m[0], size=P(72, 84)); low(cv, t, m[0] + 0.05, '自家浏览器的搜索量', '就在上个月', te=m[1]); low(cv, t, m[1] + 0.05, '二十多年来，第一次下降', '自家浏览器的搜索量', te=m[2], size=P(76, 92), col=PINK); low(cv, t, m[2] + 0.05, '因为大家去用了 AI', '他认为'); return
    if t < m[4]:
        shot(cv, t, 'gplex_hq', m[3], m[4], gain=0.42, cap=False, z=(1.02, 1.08)); a = on(t, m[3], 0.3); title(cv, '谷歌当天回应', a, SKY, P(420, 230), P(72, 74)); rows3(cv, t, (('trending_up', '搜索的总量，还在增长', WT('f6', '搜索的总量') - 0.1, SKY), ('smartphone', '来自苹果设备的，也在增长', WT('f6', '来自苹果') - 0.1, SKY)), P(640, 430), P(260, 220), P(200, 170), P(60, 350), P(1020, 1570), P(62, 68)); return
    bgshot(cv, t, 'gplex_hq', m[4], t1, 0.10); a = on(t, m[4], 0.25); title(cv, '谷歌的搜索收入', a, WHITE, P(370, 200), P(66, 68)); q = ease(lin(t, m[5] - 0.2, HIT['p12b'])); bars(cv, [(565.7, '566 亿', '2025 三季度', (0.42, 0.50, 0.64), ease(lin(t, m[4] + 0.2, m[4] + 0.9))), (633.5, '634 亿', '2026 三季度', GOLD, ease(lin(t, WT('f6', '谷歌的搜索') - 0.1, WT('f6', '谷歌的搜索') + 0.7)))], P(120, 380), P(960, 1200), P(1150, 790), P(520, 400), 633.5, a, size=P(76, 72), lsize=P(46, 44)); z_ = pop(t, HIT['p12b'] - 0.05)
    if VERT: big(cv, '+12%', CX, 470, 88, z_[1], GOLD, GOLDG, scale=z_[0])
    else: label(cv, '比上一年同期', 1480, 440, 50, WHITE, on(t, WT('f6', '比上一年') - 0.1), 'sans_bold'); big(cv, '+12%', 1480, 570, 170, z_[1], GOLD, GOLDG, scale=z_[0])
    source(cv, 'Alphabet 2026 年第三季度业绩；美元', a)


def s_f7(cv, t, t0, t1):
    m1, m2, m3 = [WT('f7', w) - 0.1 for w in ('这一场雪', '能确定的', '也要重新')]; slope(cv, t, 'f7', snow=0.5 + 0.5 * lin(t, t0, t1)); low(cv, t, t0 + 0.2, '雪，正在下', te=m1, size=P(108, 124)); low(cv, t, m1 + 0.05, '会盖住谁？说不准', '这一场雪', te=m2); low(cv, t, m2 + 0.05, '再大的公司', '每下一场雪', te=m3); low(cv, t, m3 + 0.05, '重新回答第三个问题', '都要', grad=GOLDG, col=GOLD, size=P(84, 104))


# ───────────────── 07 验证清单 ─────────────────
def s_v1(cv, t, t0, t1):
    """v1–v6 同一张清单：先亮空框，再逐条填"""
    mv = tl.T('v6') - 0.3
    if t >= mv:
        m = [WT('v6', w) - 0.1 for w in ('翻一翻年报', '付给渠道', '拉新用户', '是不是涨得', '风险提示', '主要靠某', '再找几个', '要是明天', '你会去找', '还是随便')]
        if t < m[0]: shot(cv, t, 'book_fl', mv, m[0]); low(cv, t, mv + 0.3, '去哪里找线索？'); return
        if t < m[6]:
            bgshot(cv, t, 'book_fl2', m[0], m[6], 0.16); a = on(t, m[0], 0.25); title(cv, '翻一翻年报', a, WHITE, P(370, 200), P(72, 74)); w = P(940, 1180); x0 = CX - w / 2
            for (y0, h), hd, ls, ts, tt, c in zip(P(((480, 370), (890, 330)), ((280, 290), (600, 240))), ('费用', '风险提示'), (('付给渠道的钱', '拉新用户的钱'), ('用户主要靠某一个平台带来？',)), (m[1], m[4]), ((m[1], m[2]), (m[5],)), (GOLD, SKY)):
                k = on(t, ts); card(cv, x0, y0, x0 + w, y0 + h, mix(c, INK, 0.87), 0.94 * a, mix(LINE, c, k), r=22, w=3, glow=0.4 * k); label(cv, hd, x0 + 44, y0 + P(58, 50), P(44, 42), mix(MUTE, c, k), a, 'sans_black', 'l')
                for i, (z, q) in enumerate(zip(ls, tt)): label(cv, z, x0 + 44, y0 + P(142, 118) + i * P(78, 66), P(56, 56), WHITE, on(t, q), 'sans_black', 'l')
                if hd == '费用': label(cv, P('比收入涨得还快？', '涨得比收入还快？'), x0 + (44 if VERT else w - 44), y0 + P(310, 236 - 84), P(56, 56), PINK, on(t, m[3]), 'sans_black', 'l' if VERT else 'r')
            return
        cut(cv, t, [(m[6], 'cafe', dict(off=4)), (m[7], 'ph_bed', dict(off=5))], t1); low(cv, t, m[6] + 0.1, '问天天用它的人一句', '再找几个', te=m[7]); low(cv, t, m[7] + 0.1, '明天它消失了', '要是', te=m[8]); low(cv, t, m[8] + 0.05, '你会去找它？', te=m[9], size=P(104, 120), grad=GOLDG, col=GOLD); low(cv, t, HIT['lost'] + 0.3 if HIT['lost'] > m[9] else m[9] + 0.05, '还是，随便换一个？', size=P(92, 112), grad=GOLDG, col=GOLD); return
    mc = WT('v1', '先别急') - 0.1
    if t < mc: shot(cv, t, 'ph_scroll' if VERT else 'ph_cafe', t0, mc, off=2); low(cv, t, t0 + 0.4, '“用户天天都在用”', '一家公司告诉你', size=P(92, 116)); return
    deep(cv, t); a = on(t, mc, 0.3); title(cv, '它说“用户天天都在用”？', a, GOLD, P(290, 178), P(62, 62)); ks = [HIT['check0'], HIT['check1'], HIT['check2'], HIT['risk0'], HIT['risk1']]
    A_ = (('雪橇，是谁摆的？', '自己的，还是租来的？租金多贵？', WT('v2', '默认的入口') - 0.1), ('把雪橇挪开，还来吗？', '多少人找回来？多少人还留下？', WT('v3', '默认拿走') - 0.1), ('再下大雪，往哪边走？', '在新入口上，又被选中了吗？', WT('v4', '在新的设备') - 0.1), ('用得多，', '就当成离不开？', WT('v5', '当成了离') - 0.1), ('靠人忘了退', '在赚钱？', WT('v5', '在赚钱') - 0.1))
    if VERT: B = [(60, 370 + i * 190, 1020, 370 + i * 190 + 170) for i in range(3)] + [(60, 1000, 530, 1280), (550, 1000, 1020, 1280)]
    else: B = [(170, 250 + i * 172, 1140, 250 + i * 172 + 154) for i in range(3)] + [(1180, 250, 1750, 490), (1180, 508, 1750, 748)]
    label(cv, '两个风险', P(CX, 1465), P(1318, 800), P(40, 40), PINK, on(t, WT('v5', '再看两个') - 0.1), 'sans_bold')
    for i, ((x0, y0, x1, y1), (s, sb, ts)) in enumerate(zip(B, A_)):
        k = on(t, ks[i] - 0.05); c = QCOL[i] if i < 3 else PINK; k0 = on(t, mc + 0.2 + 0.10 * i); card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k), 0.93 * k0, mix(LINE, c, k), r=20, w=3, glow=0.4 * k); kb = on(t, ts)
        if i < 3: yc = (y0 + y1) / 2; L = layer(); circle(L, (x0 + 62, yc), 34, fill=True); fill(cv, L, mix(GDIM, c, k), k0); label(cv, str(i + 1), x0 + 62, yc - 1, 42, INK, k0, 'sans_black', shadow=0); label(cv, s, x0 + 122 - 19, y0 + P(56, 50), P(56, 54), WHITE, k, 'sans_black', 'l'); label(cv, sb, x0 + 122 - 14, y1 - P(46, 42), P(44, 42), c, kb, 'sans_bold', 'l')
        else: xc = (x0 + x1) / 2; icon(cv, ('repeat', 'autorenew')[i - 3], xc if VERT else x0 + 84, y0 + P(66, 120), P(76, 90), mix(GDIM, c, k), k0); label(cv, s, xc if VERT else xc + 60, y0 + P(158, 82), P(56, 54), WHITE, k, 'sans_black'); label(cv, sb, xc if VERT else xc + 60, y0 + P(228, 162), P(48, 46), c, kb, 'sans_bold')


# ───────────────── 08 答案 ─────────────────
def s_z1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('z1', w) - 0.1 for w in ('三个问题', '这面坡上', '在火狐上', '上一场', '这一场')]
    if t < m1: shot(cv, t, 'ph_bed', t0, m1, off=0.6, z=(1.04, 1.1), c0=P((0.80, 0.5), (0.5, 0.5))); low(cv, t, t0 + 0.3, '回到那部苹果手机', '开头'); return
    deep(cv, t); a = on(t, m1, 0.25); q = on(t, HIT['noans'] - 0.2); snowfall(cv, t, 0.15 + 0.85 * on(t, m5, 0.6), 0.5); title(cv, '三个问题，谷歌答得怎么样？', a, WHITE, P(330, 190), P(64, 68)); IT = (('雪橇，是谁摆的？', '在苹果这面坡上，是租来的', m2, QCOL[0]), ('把雪橇挪开，还来吗？', '在火狐上，大多数搜索回来了', m3, QCOL[1]), ('上一场大雪', '走过来了', m4, QCOL[2]), ('这一场雪', '还没有答案', m5, LAV)); x0, x1 = P(60, 380), P(1020, 1540); h, g = P(180, 150), P(206, 168); y0 = P(420, 262)
    for i, (s, r_, ts, c) in enumerate(IT):
        y = y0 + i * g; k = on(t, ts); tr = [WT('z1', w) - 0.1 for w in ('是它租来的', '大多数的搜索', '它走过来了', '还没有答案')][i]; kr = on(t, tr); card(cv, x0, y, x1, y + h, mix((0.05, 0.06, 0.085), mix(c, INK, 0.85), k), 0.93 * a, mix(LINE, c, k), r=22, w=3, glow=0.4 * k); label(cv, s, x0 + 40, y + P(52, 40), P(44, 38), mix(MUTE, c, k), a, 'sans_bold', 'l'); label(cv, r_, x0 + 40, y + P(122, 102), P(64, 58), WHITE if i < 3 else LAV, kr, 'sans_black', 'l')


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('z2', w) - 0.1 for w in ('买的，就是', '一个人的', '那么多人', '加在一起')]
    if t < m1: shot(cv, t, 'g_logo1', t0, m1, z=(1.05, 1.12)); low(cv, t, t0 + 0.3, '买的，到底是什么？', '一年两百多亿美元'); return
    if t < m2: shot(cv, t, 'typing_phone', m1, m2, gain=0.55, cap=False); label(cv, '我们懒得选的', CX, P(640, 420), P(84, 92), WHITE, on(t, m1 + 0.1), 'sans_black'); z_ = pop(t, HIT['sec1'] - 0.1); big(cv, '那一秒钟', CX, P(830, 610), P(190, 220), z_[1], GOLD, GOLDG, scale=z_[0]); return
    cv[:] = _deep((0.03, 0.045, 0.085)); g = _e.GMASK; _e.GMASK = None; N_ = P(1500, 1700); u = ease(lin(t, m3, m4 + 0.4)); r_ = np.random.default_rng(7); xy = r_.random((N_, 3)); L = layer(); R = 0.02 + 1.25 * u; cx, cy = CX, P(700, 440); a1 = on(t, m2 + 0.05)
    for i in range(N_):
        x, y = xy[i, 0] * W, P(180, 90) + xy[i, 1] * P(1130, 760); d = math.hypot((x - cx) / W, (y - cy) / H * P(1.6, 0.6)); k = clamp((R - d) * 6) * (u > 0)
        if k > 0.02: circle(L, (x, y), 2.2 + 3.4 * xy[i, 2], v=k * (0.45 + 0.55 * abs(math.sin(t * 1.5 + i))), fill=True)
    circle(L, (cx, cy), 13 + 2 * math.sin(t * 4), v=a1 * (1 - on(t, m3 - 0.05, 0.4)), fill=True); stroke_layer(cv, L, LAMP, 1.0, glow=1.0); _e.GMASK = g; label(cv, '一个人的一秒钟', CX, P(900, 610), P(68, 72), WHITE, fade(t, m2 + 0.1, m3 - 0.05, 0.3, 0.25), 'sans_black'); label(cv, '不值什么钱', CX, P(1000, 710), P(68, 72), MUTE, fade(t, WT('z2', '不值什么') - 0.1, m3 - 0.05, 0.3, 0.25), 'sans_black'); f = fade(t, m3 + 0.1, m4 - 0.05, 0.3, 0.25); e = on(t, m4 + 0.2)
    if max(f, e) > 0: _shade(cv, CX - P(480, 700), P(560, 340), CX + P(480, 700), P(860, 580), 0.75 * max(f, e))
    label(cv, '那么多人，每天省下一秒', CX, P(710, 460), P(72, 84), WHITE, f, 'sans_black'); label(cv, '加在一起，就值', CX, P(620, 380), P(60, 60), WHITE, e, 'sans_black'); big(cv, '两百多亿美元', CX, P(760, 510), P(128, 150), on(t, HIT['n200b'] - 0.25), GOLD, GOLDG)


def s_z3(cv, t, t0, t1):
    m1, m2, m3 = [WT('z3', w) - 0.1 for w in ('因为很多时候', '第一次，是', '后来的每一次')]
    if t < m1: d = (m1 - t0) / 4; cut(cv, t, [(t0 + i * d, k, dict(off=o)) for i, (k, o) in enumerate((('cf_latte', 6), ('phone_boy', 7), ('hall', 7), ('shop_pay', 6)))], m1); low(cv, t, t0 + 0.2, '选择同一个产品？', '为什么我们总是', size=P(92, 112)); return
    if t < m2: shot(cv, t, 'shibuya', m1, m2, off=10, gain=0.6, cap=False); big(cv, '我们没有在选', CX, P(760, 520), P(140, 170), on(t, HIT['nosel'] - 0.35), GOLD, GOLDG); return
    slope(cv, t, 'p3', at=0.0, snow=0.3); low(cv, t, HIT['zdef'] - 0.3, '别人替我们摆好的', '第一次', te=m3); low(cv, t, m3 + 0.1, '习惯替我们决定的', '后来的每一次')


def s_z4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('z4', w) - 0.1 for w in ('它是优势', '雪橇挪走了', '印子盖住', '还有人')]; A = _r3info('z4_' + _o)['base']
    if t < A: shot(cv, t, 'fp_5', t0, A, z=(1.02, 1.10)); low(cv, t, t0 + 0.2, '能赚钱，还能赚很多年', '这样的生意', te=m1, size=P(76, 92)); low(cv, t, m1 + 0.05, '是优势，可它印在雪上'); return
    slope(cv, t, 'z4', snow=0.35 + 0.65 * fade(t, m3 - 0.4, m4 + 0.6, 0.5, 0.8), shade=0.45); y = P(1262, 780); low(cv, t, m2 + 0.3, '雪橇，挪走了', te=m3); low(cv, t, m3 + 0.08, '印子，盖住了', te=m4); low(cv, t, m4 + 0.3, '还有人，朝你走过来', te=HIT['moat'] - 0.45); low(cv, t, HIT['moat'] - 0.4, '那才是护城河', size=P(124, 140), grad=GOLDG, col=GOLD)


def s_z5(cv, t, t0, t1):
    m = [WT('z5', w) - 0.1 for w in ('默认，', '习惯，', '想要，')]; slope(cv, t, 'z4', snow=0.35, shade=0.45); L3 = (('默认，让人第一次用你', WHITE, 0), ('习惯，让人一直用你', WHITE, 0), ('想要，才让人回来找你', GOLD, 1))
    if VERT: x, ys, sz = CX, (240 + 60, 420, 560), 76
    else: x, ys, sz = 480, (530, 655, 795), 76
    for (s, c, g), y, ts in zip(L3, ys, m):
        k = on(t, ts); w = text_w(s, 'sans_black', sz + 10 * g); _shade(cv, x - w / 2 - 30, y - 60, x + w / 2 + 30, y + 60, 0.42 * k); (big(cv, s, x, y, sz + 10 * g, k, GOLD, GOLDG) if g else label(cv, s, x, y, sz, c, k, 'sans_black'))
