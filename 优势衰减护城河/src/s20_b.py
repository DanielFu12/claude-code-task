# 第 20 期分镜 · 02 冰是怎么没的（m1–m8）+ 03 第一问：变厚还是变薄（a1–a11）
def badge(cv, t, ts, n, s, sub, te=None):
    """“第几种”章节小牌：左下大字 + 序号"""
    low(cv, t, ts, s, '第%s种' % n, sub, te=te, col=GOLD, size=P(120, 130), y=P(1184, 760))


def s_m1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('m1', '常见的有', '第一种', '你卖的东西', '一九九零年', '三十二大本', '一年卖了', '靠的是')
    if t < m2: ice(cv, t, 1.55); say(cv, t, m1 - 0.3, ['冰没了', '有三种样子']); return
    if t < m4: shot(cv, t, 'imelt', m2, m4, off=4.0, z=(1.0, 1.04)); badge(cv, t, m2 + 0.1, '一', '化掉了', '整个，被新东西替了下来'); return
    if t < m5: shot(cv, t, 'eb_15', m4, m5); low(cv, t, m4 + 0.1, '大英百科全书', '1990 年，卖得最好的一年'); return
    if t < m6: shot(cv, t, 'eb_bk', m5, m6, gain=0.62); nlab(cv, '32 大本，一套', on(t, m5 + 0.05)); num(cv, NX, NY, '1500', '美元起', on(t, WT('m1', '一套一千五') - 0.1), NS, anchor='l'); return
    if t < m7: shot(cv, t, 'mb_stack', m6, m7); nlab(cv, '一年卖出', on(t, m6 + 0.05)); num(cv, NX, NY, '11', '万多套', on(t, m6 + 0.3), NS, anchor='l'); return
    x = WT('m1', '挨家挨户') - 0.1; cut(cv, t, [(m7, 'sl_car', {}), (x, 'sl_knock', {})], t1); low(cv, t, m7 + 0.1, '两千多名推销员', te=x - 0.02); low(cv, t, x + 0.02, '挨家挨户地卖')


def s_m2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('m2', '推出了一张', '叫恩卡塔', '后来，不到', '很多电脑', '到一九九六年', '再后来', '连微软的', '二零一二年', '不再印了')
    if t < m1: shot(cv, t, 'ms_sign', t0, m1); low(cv, t, t0 + 0.2, '微软', '1993 年'); return
    if t < m5 and not m4 <= t:
        deep(cv, t); a = on(t, m1, 0.3); X, Y, R = P(CX, 620), P(660, 480), P(300, 300); z = pop(t, m1); disc(cv, X, Y, R * (0.9 + 0.1 * z[0]), a, t * 0.5); u0, u1 = xfade(t, m3 - 0.05); X2 = P(CX, 1330)
        label(cv, '一张光盘，装下一部百科', X2, P(1060, 380), P(66, 62), WHITE, a * u0, 'sans_black'); big(cv, 'Encarta', X2, P(1180, 510), P(104, 116), on(t, m2) * u0, GOLD, GOLDG); label(cv, '后来的价钱', X2, P(1060, 380), P(60, 60), WHITE, u1, 'sans_black'); tag(cv, '不到 100 美元', X2, P(1190, 520), pop(t, m3 + 0.2)[1], GOLD, P(84, 86)); return
    if t < m5: shot(cv, t, 'floppy', m4, m5); low(cv, t, m4 + 0.05, '很多电脑，还白送一张'); return
    if t < m6:
        bgshot(cv, t, 'books2', m5, m6, 0.16); a = on(t, m5, 0.25); title(cv, '大英百科，一年卖出', a, WHITE, P(330, 190), P(66, 70)); bars(cv, [(11.7, '11 万多套', '1990 年', SKY, 1.0), (4, '约 4 万套', '1996 年', PINK, ease(lin(t, HIT['n4'] - 0.7, HIT['n4'] + 0.3)))], P(120, 520), P(960, 1400), P(1180, 780), P(620, 400), 11.7, a, size=P(70, 72), lsize=P(50, 50)); source(cv, '斯塔克商学院案例；《The Reference Wars》', a); return
    x = WT('m2', '也在二零零九') - 0.1
    if t < m8: cut(cv, t, [(m6, 'lap_home', {}), (m7, 'kb_old', {})], m8); low(cv, t, m6 + 0.1, '免费的维基百科', '网上有了', te=m7 - 0.02); low(cv, t, m7 + 0.05, '连 Encarta，也停了', '2009 年'); return
    y = WT('m2', '出了两百四十四') - 0.1; cut(cv, t, [(m8, 'eb_mic', {}), (y, 'mb_press', {}), (m9, 'mb_final', dict(off=0.1))], t1); low(cv, t, m8 + 0.1, '大英百科宣布', '2012 年', te=y - 0.02); low(cv, t, y + 0.02, '出了 244 年的纸质版', te=m9 - 0.02); low(cv, t, m9 + 0.02, '不再印了', col=PINK)


def s_m3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('m3', '比不上大英', '它够用了', '打败你的', '再便宜', '方便一大截', '客人的第二', '就追上来了')
    if t < m1 - 0.9: cut(cv, t, [(t0, 'hs_lib', {}), (WT('m3', '都觉得') - 0.1, 'hs_book', {})], m1 - 0.9); low(cv, t, t0 + 0.3, '论内容'); return
    s0 = m1 - 0.9; deep(cv, t); a = on(t, s0, 0.3); x0, x1, yb, hm = P(110, 470), P(970, 1450), P(1170, 770), P(620, 480); w = (x1 - x0) * 0.36; xa, xb = x0 + (x1 - x0) * 0.22, x0 + (x1 - x0) * 0.70; f = P(1, 1)
    def blk(x, ya, h, c, s, k, fs=P(50, 50)):
        if k <= 0.01: return
        yy = ya - h * k; L = layer(); rect(L, x - w / 2, yy, x + w / 2, ya - 4, r=10); fill(cv, L, mix(c, INK, 0.34), a * k); L = layer(); rect(L, x - w / 2, yy, x + w / 2, ya - 4, fill=False, w=3, r=10); stroke_layer(cv, L, c, a * k); label(cv, s, x, (yy + ya) / 2, fs, WHITE, a * max(0, 2 * k - 1), 'sans_black')
    H1, H2 = hm * 0.92, hm * 0.42; blk(xa, yb, H1, SKY, '内容', 1.0, P(64, 66)); blk(xb, yb, H2, ORANGE, '内容', 1.0, P(60, 60)); q = on(t, m2); ye = yb - hm * 0.36
    if q > 0.01: path(cv, [(x0 - 20, ye), (x1 + 20, ye)], TEAL, a * q, 1.0, 5, 0.6, dash=16); label(cv, '够用线', P(x1 - 30, x1 + 100), ye + P(-34, 0), P(42, 44), TEAL, a * q, 'sans_black')
    k1, k2 = ease(lin(t, m4, m4 + 0.6)), ease(lin(t, m5, m5 + 0.6)); blk(xb, yb - H2, hm * 0.25, GOLD, '便宜', k1); blk(xb, yb - H2 - hm * 0.25 * k1, hm * 0.25, GOLD, '方便', k2)
    for x, s in ((xa, '大英百科'), (xb, '那张光盘')): label(cv, s, x, yb + P(54, 52), P(50, 50), WHITE, a, 'sans_black')
    L = layer(); line(L, (x0 - 10, yb), (x1 + 10, yb), 4); stroke_layer(cv, L, LINE, a); S = [('光盘的内容，比不上大英百科', WHITE), ('可是，它够用了', TEAL), ('打败你的，不一定比你好', GOLD), ('第二选择，追上来了', ORANGE)]
    for (s, c), f_ in zip(S, seq(t, [m2, m3, m6])): title(cv, s, a * f_, c, P(330, 170), P(68, 74))


def s_m4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('m4', '你守的那道', '只是大家不从', '十几年前', '一条一毛钱', '后来，大家', '光是二零一四', '就从四百'); 
    if t < m3: r3d(cv, t, 'arch') if t >= _r3info('arch_' + _o)['base'] else r3d(cv, t, 'arch', at=0.0); say(cv, t, HIT['round_'] - 0.05, ['第二种', '绕开了'], te=m1 - 0.05); say(cv, t, m1, ['门还在', '路，也有人走'], WHITE, te=m2 - 0.05); say(cv, t, m2, ['只是不从', '这道门过了']); return
    if t < m6: x = WT('m4', '发拜年短信') - 0.1; cut(cv, t, [(m3, 'bj_night', {}), (x, 'nk_phone', {}), (m5, 'ty_b', {})], m6); low(cv, t, m3 + 0.05, '十几年前，过年', te=x - 0.02); low(cv, t, x + 0.02, '发拜年短信', te=m4 - 0.02); low(cv, t, m4 + 0.02, '一条，一毛钱', '拜年短信', col=GOLD, te=m5 - 0.02); low(cv, t, m5 + 0.05, '大家，改用微信'); return
    docs(cv, t, 'cmcc', m6, t1, m7 + 0.3, None, cap='中国移动 2014 年业绩材料', dur=2.6, w=P(0.56, 0.62), cx=0.72, bar=False); a = on(t, m6 + 0.2); label(cv, '中国移动，短信和彩信收入', CX, P(1070, 700), P(56, 60), WHITE, a, 'sans_black'); q1, q2 = on(t, m7), on(t, HIT['n348'] - 0.2); xx = P(290, 420); big(cv, '413 亿', CX - xx, P(1190, 806), P(100, 104), q1, WHITE); garrow(cv, (CX - P(70, 90), P(1190, 806)), (CX + P(80, 90), P(1190, 806)), q2, q2, PINK, 10, 34); big(cv, '348 亿', CX + xx, P(1190, 806), P(100, 104), q2, PINK, REDG)


def _road(cv, t, a, m2, m3):
    """同一条路：小信封走收费门，绿色气泡从旁边过去"""
    X0, X1, Y = P(40, 140), P(1040, 1780), P(800, 520); L = layer(); rect(L, X0, Y - P(150, 130), X1, Y + P(150, 130), r=24); fill(cv, L, (0.075, 0.09, 0.125), a); L = layer(); rect(L, X0, Y - P(150, 130), X1, Y + P(150, 130), fill=False, w=3, r=24); stroke_layer(cv, L, LINE, a)
    for x, s in ((X0 + P(76, 100), '你'), (X1 - P(76, 100), '朋友')): icon(cv, 'person', x, Y - 20, P(100, 110), SKY, a); label(cv, s, x, Y + P(66, 70), P(44, 44), WHITE, a, 'sans_black')
    gx = CX; ga, gb = Y - P(120, 104), Y - P(8, 8); L = layer(); rect(L, gx - 9, ga, gx + 9, gb, r=6); fill(cv, L, GOLD, a); L = layer(); rect(L, gx - P(120, 130), ga - P(76, 74), gx + P(120, 130), ga - 4, r=14); fill(cv, L, mix(GOLD, INK, 0.75), a); label(cv, '收 1 毛', gx, ga - P(40, 38), P(46, 46), GOLD, a, 'sans_black')
    xa, xb = X0 + P(170, 220), X1 - P(170, 220); y1, y2 = Y - P(66, 58), Y + P(70, 60); n1 = 5; few = on(t, m3, 1.4)
    for i in range(n1):
        u = (t * 0.17 + i / n1) % 1; k = min(1, u * 8, (1 - u) * 8) * (1 - few * (0 if i == 0 else 1))
        if k > 0.01: icon(cv, 'mail', xa + (xb - xa) * u, y1, P(58, 64), (0.94, 0.95, 0.98), a * k)
    g_ = on(t, m2, 0.8)
    for i in range(8):
        u = (t * 0.26 + i / 8) % 1; k = min(1, u * 8, (1 - u) * 8) * g_
        if k > 0.01: icon(cv, 'chat_bubble', xa + (xb - xa) * u, y2, P(56, 60), GRN, a * k)


def s_m5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('m5', '走的还是', '流量费', '只是收一毛钱', '短信今天', '可是打开', '多半是')
    if t < m1: shot(cv, t, 'bst', t0, m1); low(cv, t, t0 + 0.2, '有意思的是'); return
    if t < m4:
        deep(cv, t); a = on(t, m1, 0.3); _road(cv, t, a, m1 + 0.2, m3); S = [('微信的消息，走的还是它的路', WHITE), ('流量费，它照样收', GREEN if 'GREEN' in globals() else GRN), ('只是那道门，越来越没人过', PINK)]
        for (s, c), f_ in zip(S, seq(t, [m2, m3])): title(cv, s, a * f_, c, P(400, 210), P(68, 76))
        label(cv, '同一条路：运营商的网络', CX, P(1030, 730), P(48, 48), MUTE, a, 'sans_black'); return
    if t < m5: shot(cv, t, 'ph_night', m4, m5); low(cv, t, m4 + 0.1, '短信，没有消失', '今天'); return
    deep(cv, t); a = on(t, m5, 0.3); X = P(CX, 700); x0, y0, x1, y1, s = phone(cv, X, P(770, 500), P(940, 730), a); ink(cv, '收件箱', x0 + 34 * s, y0 + 90 * s, 46 * s, a)
    for i, (h, b, c) in enumerate((('验证码', '您的验证码是 ******', SKY), ('快递通知', '您的包裹，放在了门口', GOLD), ('验证码', '本次登录验证码 ******', SKY), ('银行通知', '您的账户，有一笔支出', TEAL), ('验证码', '请勿告诉他人 ******', SKY))):
        q = on(t, m5 + 0.25 + 0.28 * i); yy = y0 + (170 + 148 * i) * s
        if q > 0.01: box(cv, x0 + 24 * s, yy, x1 - 24 * s, yy + 130 * s, (1, 1, 1), a * q, 16 * s); L = layer(); circle(L, (x0 + 76 * s, yy + 65 * s), 30 * s, fill=True); fill(cv, L, c, a * q); ink(cv, h, x0 + 128 * s, yy + 42 * s, 34 * s, a * q); ink(cv, b, x0 + 128 * s, yy + 92 * s, 25 * s, a * q, (0.42, 0.45, 0.50), f='sans_med')
    q = on(t, m6); label(cv, '多半是', P(CX, 1290), P(1270, 380) if not VERT else 260, P(1, 66), WHITE, 0 if VERT else q, 'sans_black'); big(cv, '验证码和通知', P(CX, 1290), P(262, 500), P(66, 92), q, GOLD, GOLDG)


def s_m6(cv, t, t0, t1):
    b = _r3info('glow_' + _o)['base']; m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('m6', '最值钱的那', '回到诺基亚', '把手机做得', '省电', '品种又多', '卖到世界', '可是iPhone', '屏幕里面', '能装多少')
    if t < m2: r3d(cv, t, 'glow') if t >= b else r3d(cv, t, 'glow', at=0.0); say(cv, t, HIT['moved'] - 0.05, ['第三种', '搬走了'], te=m1 - 0.05, y=P(330, 130) if VERT else 120) if VERT else title(cv, '第三种：搬走了', fade(t, HIT['moved'] - 0.05, m1 - 0.05), GOLD, 170, 80); say(cv, t, m1, ['最值钱的那一块', '换了地方']) if VERT else title(cv, '最值钱的那一块，换了地方', on(t, m1), GOLD, 170, 76); return
    if t < m7:
        cut(cv, t, [(m2, 'nk_4', {}), (m3, 'nk_hand', {}), (m4, 'nk_dis', {}), (m5, 'nk_evo', {}), (m6, 'port_m', {})], m7)
        for s, ts, te in (('做得结实', m3, m4), ('省电', m4, m5), ('品种又多', m5, m6), ('卖到世界各地', m6, m7)): low(cv, t, ts + 0.02, s, '诺基亚拿手的', te=te - 0.02)
        return
    if t < m8: x = WT('m6', '客人挑手机') - 0.1; cut(cv, t, [(m7, 'iphone_mw3', {}), (x, 'iphone1_b', {})], m8); low(cv, t, m7 + 0.1, 'iPhone 出来以后', '2007 年', te=x - 0.02); low(cv, t, x + 0.05, '客人越来越看重的'); return
    deep(cv, t); a = on(t, m8, 0.3); X = P(CX, 640); x0, y0, x1, y1, s = phone(cv, X, P(790, 500), P(880, 730), a, (0.10, 0.13, 0.20)); I = ('photo_camera', 'music_note', 'map', 'sports_esports', 'chat_bubble', 'shopping_cart', 'movie', 'directions_car', 'restaurant', 'flight', 'school', 'account_balance', 'fitness_center', 'menu_book', 'mail', 'cloud'); C = (SKY, GOLD, TEAL, ORANGE, GRN, PINK, LAV)
    for i, ic in enumerate(I): z = pop(t, m8 + 0.25 + 0.13 * i); c = i % 4; r_ = i // 4; xx = x0 + (x1 - x0) * (0.14 + 0.24 * c); yy = y0 + (180 + 180 * r_) * s; r = 46 * s * z[0]; box(cv, xx - r, yy - r, xx + r, yy + r, mix(C[i % 7], INK, 0.25), a * z[1], r * 0.45); icon(cv, ic, xx, yy, 56 * s, WHITE, a * z[1])
    u0, u1 = xfade(t, m9, 0.4); q = on(t, m8)
    if VERT: title(cv, '屏幕里面：软件，好不好用', q * u0, WHITE, 270, 62); title(cv, '能装多少应用', u1, GOLD, 270, 70)
    else: label(cv, '越来越看重', 1290, 380, 60, WHITE, q, 'sans_black'); big(cv, '屏幕里面', 1290, 500, 120, q, GOLD, GOLDG); label(cv, '软件，好不好用', 1290, 640, 60, WHITE, on(t, WT('m6', '软件好不好') - 0.1), 'sans_black'); label(cv, '能装多少应用', 1290, 730, 60, WHITE, on(t, m9), 'sans_black')


def s_m7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('m7', '给员工写了', '信里说', '已经变成', '手机，还是', '可是最值钱')
    if t < m2: cut(cv, t, [(t0, 'nk_mid', {}), (m1, 'type_fast', {})], m2); low(cv, t, t0 + 0.2, '诺基亚的新 CEO，埃洛普', '2011 年 2 月', te=m1 - 0.02, size=P(70, 84)); low(cv, t, m1 + 0.05, '给员工，写了一封信'); return
    if t < m4: docs(cv, t, 'elop1', m2, m4, m2 + 0.5, ['设备之间的战斗，已经变成', '生态系统之间的战争'], m3 - 0.8, w=P(1.0, 0.98), cap='埃洛普致员工信，2011 年 2 月，多家媒体刊出全文'); return
    cut(cv, t, [(m4, 'n97_a', {}), (m5, 'iphone1_b', {})], t1); low(cv, t, m4 + 0.05, '手机，还是手机', te=m5 - 0.02); low(cv, t, m5 + 0.05, '最值钱的那一块，搬走了', col=GOLD, size=P(74, 84))


def s_m8(cv, t, t0, t1):
    w = M('m8', '化掉了', '绕开了', '搬走了'); m4, m5, m6, m7, m8 = M('m8', '有时候会', '冰很少是', '在大家都看见', '怎么才能', '这就要问')
    if t < m5: deep(cv, t); a = on(t, t0 + 0.05, 0.3); title(cv, '冰没了的三种样子', a, WHITE, P(340, 200), P(66, 72)); rows3(cv, t, [('water_drop', '化掉了：整个被替掉', w[0], SKY), ('alt_route', '绕开了：门还在，人不走', w[1], TEAL), ('move_up', '搬走了：值钱的换了地方', w[2], GOLD)], P(560, 370), size=P(62, 64)); label(cv, '有时候，会一起来', CX, P(1260, 850), P(56, 54), PINK, on(t, m4), 'sans_black'); return
    if t < m7: ice(cv, t, 1.55 - 0.65 * ease(lin(t, m5 + 0.8, m7))); say(cv, t, m5, ['很少是', '一夜之间没的'], te=m6 - 0.05); say(cv, t, m6, ['看见以前', '已经悄悄变薄']); return
    deep(cv, t); a = on(t, m7, 0.3); title(cv, '怎么早一点看出来？', a, WHITE, P(330, 170), P(68, 72)); three(cv, t, on(t, m8 - 0.1), [on(t, m8 + 0.1 + 0.3 * i) for i in range(3)], size=P(52, 60))


# ── 第一问 ──
def s_a1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a1', '很多人看一家', '利润当然', '可是坏消息', '最后一个')
    if t < m1: ask(cv, t, 0, on(t, t0 + 0.05), HIT['gate_a1'] - 0.1); return
    if t < m2: shot(cv, t, 'calc1', m1, m2); low(cv, t, m1 + 0.2, '先看利润'); return
    deep(cv, t); a = on(t, m2, 0.3); x0, x1, yt, yb = P(110, 330), P(970, 1590), P(480, 290), P(1130, 780); L = layer(); line(L, (x0, yb), (x1, yb), 4); line(L, (x0, yt), (x0, yb), 4); stroke_layer(cv, L, LINE, a); label(cv, '时间 →', x1 - 60, yb + 44, P(40, 40), MUTE, a, 'sans_black')
    f1 = lambda u: 0.88 - 0.62 * _smooth(clamp((u - 0.20) / 0.72)); f2 = lambda u: 0.52 + 0.10 * min(u, .70) / .70 - 0.46 * _smooth(clamp((u - 0.70) / 0.26)); k = ease(lin(t, m2 + 0.1, m4 + 0.9)); N = 120; pts = lambda f: [(x0 + (x1 - x0) * i / N, yb - (yb - yt) * f(i / N)) for i in range(N + 1)]
    path(cv, pts(f1), SKY, a, max(k, 0.01), 9, 0.6); path(cv, pts(f2), GOLD, a, max(k, 0.01), 9, 0.6); label(cv, '冰的厚度', x0 + P(180, 200), yb - (yb - yt) * f1(0.05) - P(52, 50), P(48, 50), SKY, a, 'sans_black'); label(cv, '利润', x0 + P(120, 140), yb - (yb - yt) * f2(0.08) + P(64, 62), P(48, 50), GOLD, a, 'sans_black')
    u0, u1 = xfade(t, m3, 0.4); title(cv, '利润，当然要看', a * u0, WHITE, P(340, 180), P(68, 74)); title(cv, '可是坏消息，它最后才知道', a * u1, PINK, P(340, 180), P(68, 74)); source(cv, '示意图，不对应具体公司', a)


def s_a2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a2', '从二零零九', '二零一二年，将近', '可是平均到', '从一千零三', '总数还在涨', '摊到每个')
    if t < m1: shot(cv, t, 'ty_a', t0, m1); low(cv, t, t0 + 0.1, '先看短信'); return
    if m5 <= t < m6: shot(cv, t, 'crowd_gz', m5, m6); low(cv, t, m5 + 0.2, '是因为用手机的人多了', '总数还在涨'); return
    deep(cv, t); a = on(t, m1, 0.3) if t < m5 else on(t, m6, 0.3)
    if t < m3:
        title(cv, '全国一年发出的短信', a, WHITE, P(330, 180), P(66, 72)); D_ = ((7726.5, '7727', '2009'), (8277.5, '8278', '2010'), (8787.6, '8788', '2011'), (8973.1, '8973', '2012')); bars(cv, [(v, s, y, GOLD if i == 3 else SKY, on(t, m1 + 0.3 + 0.5 * i, 0.6)) for i, (v, s, y) in enumerate(D_)], P(70, 420), P(1010, 1500), P(1160, 780), P(560, 350), 8973.1, a, size=P(60, 64), lsize=P(44, 46)); label(cv, '将近 9000 亿条', CX, P(440, 280), P(70, 70), GOLD, on(t, m2), 'sans_black'); source(cv, '单位：亿条；工信部数据', a); return
    u = ease(lin(t, m4 + 0.3, HIT['per'] + 0.1)) if t < m5 else 1.0; v = 1034 - 227 * u; title(cv, '平均每个手机用户，一年发', a, WHITE, P(330, 180), P(64, 72)); X = P(CX, 640); big(cv, '%d' % round(v), P(CX, 620), P(540, 420), P(210, 220), a, mix(WHITE, PINK, u)); label(cv, '条', P(CX + 330, 960), P(570, 450), P(70, 72), WHITE, a, 'sans_black')
    bars(cv, [(1034, '1034', '2009 年', SKY, 1.0), (807, '807', '2012 年', PINK, u)], P(190, 1080), P(890, 1720), P(1170, 780), P(380, 400), 1034, a, size=P(58, 60), lsize=P(44, 46)) if t < m5 else (label(cv, '摊到每个人头上', CX if VERT else 1400, P(840, 420), P(76, 76), WHITE, a, 'sans_black'), label(cv, '已经在少发了', CX if VERT else 1400, P(960, 550), P(90, 88), PINK, on(t, m6 + 0.6), 'sans_black')); source(cv, '工信部口径，按全年短信量折算到每户', a)


def s_a3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a3', '二零一零年', '比上一年同期', '可是同一时间', '多卖了七成', '一年之间')
    if t < m2: shot(cv, t, 'n8_f', t0, m2); low(cv, t, t0 + 0.2, '诺基亚，也是这样', te=m1 - 0.02); low(cv, t, m1 + 0.05, '智能手机，卖得怎么样？', '2010 年最后三个月', size=P(74, 84)); return
    deep(cv, t); a = on(t, m2, 0.3)
    if t < m5:
        title(cv, '和上一年同期比，多卖了', a, WHITE, P(330, 190), P(66, 72)); bars(cv, [(36, '+36%', '诺基亚', SKY, on(t, HIT['p36'] - 0.5, 0.7)), (73, '+73%', '整个市场', GOLD, on(t, m4, 0.8))], P(120, 520), P(960, 1400), P(1180, 780), P(600, 390), 73, a, size=P(88, 92), lsize=P(52, 52)); source(cv, '智能手机，2010 年第四季度；诺基亚业绩公告', a); return
    u = ease(lin(t, HIT['p31'] - 1.4, HIT['p31'] + 0.1)); v = 40 - 9 * u; a = on(t, m5, 0.3); title(cv, '诺基亚的智能手机份额', a, WHITE, P(330, 170), P(66, 72)); X, Y, R = CX, P(790, 500), P(270, 230); L = layer(); circle(L, (X, Y), R, P(76, 68)); stroke_layer(cv, L, (0.26, 0.29, 0.36), a); L = layer(); cv2.ellipse(L, (int(X), int(Y)), (R, R), -90, 0, 360 * v / 100, 1.0, P(76, 68), cv2.LINE_AA); stroke_layer(cv, L, mix(SKY, PINK, u), a, glow=0.5)
    big(cv, '%d%%' % round(v), X, Y - 6, P(150, 140), a, WHITE); label(cv, '一年前：40%', CX if VERT else 1430, P(1190, 500), P(54, 58), MUTE, a * on(t, HIT['p31'] - 1.2), 'sans_black'); source(cv, '公司估计，2009、2010 年第四季度；诺基亚业绩公告', a)


def s_a4(cv, t, t0, t1):
    m1, m2, m3 = M('a4', '还要跟别人比', '大家都在快跑', '就是在往后退'); deep(cv, t); a = on(t, t0 + 0.05, 0.3); X0, X1 = P(50, 170), P(1030, 1750); Y0, dy = P(560, 330), P(170, 125); run_ = max(0, t - t0)
    for i in range(4):
        y = Y0 + i * dy; me = i == 2; L = layer(); rect(L, X0, y - dy * 0.42, X1, y + dy * 0.42, r=16); fill(cv, L, (0.075, 0.09, 0.125) if not me else (0.10, 0.14, 0.21), a); sp = P(240, 330)
        for j in range(8): x = X0 + ((j * (X1 - X0) / 8 - run_ * sp) % (X1 - X0)); L = layer(); line(L, (x, y + dy * 0.34), (min(X1, x + 50), y + dy * 0.34), 4); stroke_layer(cv, L, LINE, a * 0.7)
        g = ease(lin(t, t0 + 0.6, m3 + 0.6)); f_ = 0.42 + (-(0.27) if me else (0.30, 0.38, 0, 0.34)[i]) * g; x = X0 + (X1 - X0) * f_; icon(cv, 'directions_run', x, y - 6 + 5 * abs(math.sin(t * 9 + i * 1.3)), P(120, 100), GOLD if me else (0.62, 0.68, 0.78), a)
        if me: label(cv, '你', x + P(-88, -80), y - 6, P(50, 50), GOLD, a, 'sans_black')
    S = [('不能只跟自己的去年比', WHITE), ('还要跟别人比', WHITE), ('大家快跑，你跑得慢', WHITE), ('就是在往后退', PINK)]
    for (s, c), f_ in zip(S, seq(t, [m1, m2, m3])): title(cv, s, a * f_, c, P(370, 190), P(72, 78))


def s_a5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('a5', '盖可。', '它主要是', '省下了', '二零零七年', '举的第一个')
    if t < m4: cut(cv, t, [(t0, 'gk_hq', {}), (m2, 'callc', {}), (m3, 'gk_kn', {})], m4); low(cv, t, m1 - 0.8, 'GEICO（盖可）', '巴菲特旗下的车险公司', te=m2 - 0.02); low(cv, t, m2 + 0.05, '主要直接卖给客户', te=m3 - 0.02); low(cv, t, m3 + 0.02, '省下代理人佣金，成本低', size=P(74, 84)); return
    docs(cv, t, 'low07', m4, t1, m5, ['讲到护城河，第一个例子', '低成本的，GEICO'], m4 + 0.5, w=P(0.80, 0.92), cap='巴菲特 2007 年致股东信')


def s_a6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('a6', '前进保险很早', '装一个小盒子', '看你开得', '急刹车', '再决定', '这件事', '二零二二年', '前进保险最近', '最大的原因')
    if t < m1: shot(cv, t, 'pg_hq', t0, m1); low(cv, t, t0 + 0.3, '前进保险', '一个老对手'); return
    if t < m6:
        cut(cv, t, [(m1, 'dv_a', {}), (m2, 'dv_b', {}), (m3, 'dr_road', {}), (m4, 'dr_red', dict(off=0.2)), (m5, 'dv_road', {})], m6); low(cv, t, m1 + 0.1, '愿意参加的客户', te=m2 - 0.02); low(cv, t, m2 + 0.02, '车里，装一个小盒子', te=m3 - 0.02); low(cv, t, m5 + 0.02, '再决定，收你多少钱', col=GOLD)
        a = fade(t, m3, m5, 0.25, 0.15)
        if a > 0.003:
            x0, x1, y0, y1 = P(60, 1130), P(1020, 1820), P(890, 520), P(1290, 850); card(cv, x0, y0, x1, y1, (0.04, 0.05, 0.075), 0.90 * a, SKY, r=22, w=3); label(cv, '小盒子的记录（示意）', x0 + 30, y0 + 46, P(38, 36), MUTE, a, 'sans_black', 'l'); ym = (y0 + y1) / 2 + 36; X_ = np.linspace(0, 1, 160); tb = WT('a6', '急刹车') - 0.05
            f = lambda x: 10 * math.sin((x * 9 + t * 2.2)) + 5 * math.sin(x * 31 + t * 5); hd = x0 + 40 + (x1 - x0 - 80) * 0.80; pts = []
            for x in X_ * 0.80: tt = t - (0.80 - x) * 2.2; d = tt - tb - 0.15; pts.append((x0 + 40 + (x1 - x0 - 80) * x, ym - f(x) + (P(104, 88) * math.exp(-(d / 0.10) ** 2))))
            path(cv, pts, TEAL, a, 1.0, 6, 0.6); q = on(t, tb + 0.25); stamp(cv, '急刹车 +1', x1 - P(180, 170), y0 + P(64, 60), a * q, (0.78, 0.26, 0.20), P(44, 42)); label(cv, '开得稳', x1 - P(120, 110), y0 + P(56, 52), P(44, 44), TEAL, a * (1 - on(t, tb - 0.1, 0.2)), 'sans_black')
        return
    if t < m7: shot(cv, t, 'gk_76', m6, m7); low(cv, t, m6 + 0.05, 'GEICO，动手晚了', '这件事'); return
    x = WT('a6', '主管保险') - 0.08
    if t < m8 - 0.1: shot(cv, t, 'brk_25', m7, m8 - 0.1, z=P((1.0, 1.06), (1.32, 1.38)), c0=P((0.28, 0.5), (0.38, 0.62)), c1=P((0.47, 0.5), (0.40, 0.58))); low(cv, t, m7 + 0.1, '伯克希尔股东大会', '2022 年', te=x - 0.02); low(cv, t, x + 0.03, '贾因', '伯克希尔主管保险的副董事长'); return
    bgshot(cv, t, 'brk_25', m8 - 0.1, t1, 0.14); a = on(t, m8 - 0.1, 0.3); title(cv, '2022 年，伯克希尔股东大会', a, WHITE, P(370, 200), P(58, 62)); u0, u1 = on(t, m8), on(t, m9)
    quote(cv, P(50, 330), P(500, 300), P(1030, 1590), ['前进保险最近干得更好；', '对GEICO来说，最大的原因，', '就是这个小盒子。'], ['“…the biggest culprit as far as GEICO is concerned', '…is telematics.”'], '贾因，伯克希尔副董事长，主管保险（大意）', u0, t, m8, size=P(62, 62), esize=P(38, 40), hl=(2,)); source(cv, 'Repairer Driven News，2022 年 5 月 4 日；telematics：车载数据，也就是那个小盒子', a)


def s_a7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a7', '和看病', '盖可卖车险', '它只好涨价', '也少打了', '到了二零二四', '税前赚了', '只看利润')
    if t < m5: cut(cv, t, [(t0, 'mech2', {}), (m1, 'doc1', {}), (m2, 'cars1', {}), (m3, 'calc1', dict(off=2.5)), (m4, 'tvw', {})], m5); low(cv, t, t0 + 0.2, '修车，越来越贵', '2022 年', te=m1 - 0.02); low(cv, t, m1 + 0.02, '看病，也涨', '2022 年', te=m2 - 0.02); low(cv, t, m2 + 0.02, 'GEICO卖车险，亏了', col=PINK, te=m3 - 0.02); low(cv, t, m3 + 0.02, '只好涨价', te=m4 - 0.02); low(cv, t, m4 + 0.02, '也少打了广告'); return
    if t < m6: docs(cv, t, 'gk24', m5, m6 + 1, m5 + 0.4, None, w=P(0.92, 0.92), cap='伯克希尔 2024 年报，单位：百万美元'); return
    deep(cv, t); a = on(t, m6, 0.3); title(cv, 'GEICO卖车险，税前赚的钱', a * xfade(t, m7, 0.4)[0], WHITE, P(330, 180), P(66, 72)); title(cv, '只看利润，好得不得了', xfade(t, m7, 0.4)[1], GOLD, P(330, 180), P(70, 76)); X0, X1, yz, hm = P(90, 450), P(990, 1470), P(1000, 660), P(480, 310)
    for i, (v, s, y, c, ts) in enumerate(((-18.8, '−19 亿', '2022 年', PINK, m6 + 0.05), (36.35, '36 亿', '2023 年', SKY, m6 + 0.35), (78.13, '78 亿', '2024 年', GOLD, HIT['n78'] - 0.5))):
        k = on(t, ts, 0.7); x = X0 + (X1 - X0) * (i + .5) / 3; w = (X1 - X0) / 3 * 0.60; h = hm * v / 78.13 * k; L = layer(); rect(L, x - w / 2, min(yz, yz - h), x + w / 2, max(yz, yz - h), r=10); fill(cv, L, c, a * min(1, k * 3)); big(cv, s, x, yz - h - P(56, 50) if v > 0 else yz - h + P(54, 48), P(72, 74), a * k, WHITE); label(cv, y, x, (yz + P(52, 46)) if v > 0 else yz - P(46, 44), P(46, 46), WHITE, a * min(1, k * 2), 'sans_black')
    L = layer(); line(L, (X0, yz), (X1, yz), 4); stroke_layer(cv, L, LINE, a); source(cv, '单位：美元；伯克希尔 2024 年报', a)


def s_a8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('a8', '它的保单', '二零二三年', '三年里', '从百分之十四', '降到了', '从全美国', '原来第二的')
    if t < m1: ice(cv, t, 1.5); say(cv, t, HIT['butice'] - 0.1, ['可是', '冰呢？'], PINK); return
    if t < m2: docs(cv, t, 'gk22', m1, m2 + 1, m1 + 0.4, '2022 年，保单 −8.9%', w=P(0.86, 0.92), cap='伯克希尔 2022 年报', col=PINK); return
    if t < m3: docs(cv, t, 'gk23', m2, m3 + 1, m2 + 0.3, '2023 年，保单 −9.8%', w=P(0.86, 0.92), cap='伯克希尔 2023 年报', col=PINK); return
    if t < m6:
        u = ease(lin(t, m4 + 0.6, HIT['third'] - 2.2)) if False else ease(lin(t, m4 + 0.5, m5 + 1.3)); ice(cv, t, 1.5 - 0.29 * u * 1.0); v = 14.4 - 2.8 * u; a = on(t, m3); X = P(CX, 1636); label(cv, 'GEICO的市场份额', X, P(320, 330), P(58, 56), WHITE, a, 'sans_black'); big(cv, '%.1f%%' % v, X, P(440, 470), P(140, 128), a, mix(WHITE, PINK, u)); label(cv, '2021 → 2024 年', X, P(545, 580), P(44, 44), MUTE, a, 'sans_black'); source(cv, '私家车险保费口径；伯克希尔 2022、2024 年报', a); return
    deep(cv, t); a = on(t, m6, 0.3); title(cv, '美国私家车险，排第几', a, WHITE, P(340, 190), P(66, 72)); k1 = ease(lin(t, m6 + 0.6, HIT['third'] + 0.1)); k2 = ease(lin(t, m7 - 0.1, m7 + 0.9)); x0, x1 = P(90, 480), P(990, 1440); Y = [P(600, 370) + i * P(230, 180) for i in range(3)]
    for i, y in enumerate(Y): big(cv, str(i + 1), x0 + P(40, 40), y, P(100, 96), a * 0.9, GOLD if i == 0 else MUTE)
    yk = lambda p: Y[1] + (Y[2] - Y[1]) * p
    for s, y, c, dx in (('GEICO', yk(k1), SKY, P(0, 0)), ('前进保险', yk(1 - k1), ORANGE, 0)):
        al = (1 - _smooth(np.clip((0.5 - abs(k1 - 0.5)) / 0.22, 0, 1))) if s == 'GEICO' else on(t, m6 + 0.2); h = P(170, 134); sw = math.sin(math.pi * k1) * P(46, 60) * (1 if s == 'GEICO' else -0.3); card(cv, x0 + P(130, 130) + sw, y - h / 2, x1 + sw, y + h / 2, mix(c, INK, 0.82), a * al, c, r=22, w=4, glow=0.4 + (0.6 * k2 if s != 'GEICO' else 0)); label(cv, s, (x0 + x1) / 2 + P(65, 65) + sw, y, P(76, 78), WHITE, a * al, 'sans_black')
    card(cv, x0 + P(130, 130), Y[0] - P(85, 67), x1, Y[0] + P(85, 67), DARKC, a * 0.8, LINE, r=22); label(cv, '州立农业保险', (x0 + x1) / 2 + 65, Y[0], P(60, 62), MUTE, a, 'sans_black'); source(cv, '按 2021、2024 年私家车险保费排名；伯克希尔、前进保险年报', a)


def s_a9(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a9', '利润有两种', '一种，是', '另一种', '从冰上凿下', '凿冰的那一年', '可是冰，也薄了'); b = _r3info('chisel_' + _o)['base']
    if t < m1: shot(cv, t, 'cars1', t0, m1, off=6.0); low(cv, t, t0 + 0.3, '涨价，当时有不得已的地方', size=P(72, 84)); return
    if t < m2: deep(cv, t); a = on(t, m1, 0.25); big(cv, '利润，有两种', CX, P(740, 480), P(130, 150), a, WHITE); return
    if t < b: grow(cv, t, 2.0 + 4.6 * ease(lin(t, m2, b - 0.3))); say(cv, t, m2 + 0.1, ['一种，冰越来越厚', '自然多赚的'] if VERT else ['一种，自然多赚', '冰，越来越厚']); return
    r3d(cv, t, 'chisel'); say(cv, t, m3 + 0.1, ['另一种，从冰上', '凿下一块，拿去卖'] if VERT else ['另一种', '凿下冰，拿去卖'], te=m5 - 0.05, y=None if VERT else 610); say(cv, t, m5, ['凿冰的那一年', '账会很好看'], te=m6 - 0.05); say(cv, t, m6, ['可是冰', '也薄了一层'], PINK)


def s_a10(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('a10', '贾因也说', '只是客人要走', '再请回来', '那一年', '承保的费用', '多了三成')
    if t < m5: cut(cv, t, [(t0, 'gk_tal', {}), (m1, 'dv_b', dict(off=5.0)), (m2, 'door_key', {}), (m3, 'coins', dict(off=2.0)), (m4, 'corner1', {})], m5); low(cv, t, t0 + 0.3, 'GEICO的保单，又开始增加', '2025 年', te=m1 - 0.02, size=P(74, 84)); low(cv, t, m1 + 0.05, '小盒子这一课，补上了', '贾因', te=m2 - 0.02); low(cv, t, m2 + 0.02, '客人要走，很容易', te=m3 - 0.02); low(cv, t, m3 + 0.02, '再请回来，就要花钱', te=m4 - 0.02, col=GOLD); low(cv, t, m4 + 0.02, '广告和拉客户，加大投入', size=P(74, 84)); return
    docs(cv, t, 'gk25', m5, t1, m5 + 0.2, ['承保的费用，一年多了', '34.2%'], m5 + 0.1, w=P(0.86, 0.92), cap='伯克希尔 2025 年报')


def s_a11(cv, t, t0, t1):
    m1, m2, m3, m4 = M('a11', '我们每一家', '每天都在变', '一天一天', '日子久了')
    if t < m1: shot(cv, t, 'buffett_2015', t0, m1); low(cv, t, t0 + 0.2, '巴菲特，早就讲过', '2005 年的信'); return
    if t < m3: docs(cv, t, 'moat05', m1, m3, m1 + 0.3, ['竞争地位，每天都在变', '不是弱一点，就是强一点'], m2, w=P(0.80, 0.92), cap='巴菲特 2005 年致股东信', dur=2.2); return
    deep(cv, t); a = on(t, m3, 0.3); x0, x1, y0, hh = P(100, 330), P(980, 1590), P(830, 540), P(330, 230); k = 0.10 * ease(lin(t, m3, m4)) + 0.90 * ease(lin(t, m4 - 0.1, m4 + 1.8)); L = layer(); line(L, (x0, y0), (x1, y0), 3); stroke_layer(cv, L, LINE, a); g = lambda u, s: s * (math.exp(2.4 * u) - 1) / (math.exp(2.4) - 1); N = 100
    for s, c, lab_ in ((1, TEAL, '每天强一点'), (-1, PINK, '每天弱一点')): P_ = [(x0 + (x1 - x0) * i / N, y0 - hh * g(i / N, s)) for i in range(N + 1)]; path(cv, P_, c, a, max(k, 0.01), 10, 0.7); label(cv, lab_, x1 - P(150, 200), y0 - s * (hh + P(60, 52)), P(54, 56), c, a * on(t, m4 + 1.2), 'sans_black')
    u0, u1 = xfade(t, m4, 0.4); title(cv, '一天一天，看不出来', a * u0, WHITE, P(350, 160), P(72, 74)); title(cv, '日子久了，影响极大', a * u1, GOLD, P(350, 160), P(72, 74)); source(cv, '示意图', a)
