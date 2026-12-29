# 第 21 期分镜 · 引子（o1–o5）+ 片名 + 01 一座石拱（p1–p12）
NX, NY, NS = P(56, 96), P(1186, 744), P(150, 160)          # 实拍上左下大数字的位置
SEARS5 = ('商场', '财产/保险', '房产/中介', '证券/公司', '信用卡')
def pile5(t, ts, a=1.0, cv=None, **kw):
    """西尔斯的五块石头，散放在地上"""
    if VERT: B = [(270, 1130, 330, 220, 2), (660, 1140, 330, 210, -3), (445, 905, 320, 220, 4), (815, 925, 300, 205, 7), (640, 690, 300, 205, -5)]
    else: B = [(420, 780, 330, 200, 2), (800, 790, 320, 195, -3), (1180, 782, 330, 205, 3), (610, 575, 310, 200, -5), (1000, 580, 310, 195, 6)]
    L = layer(); line(L, (P(60, 200), P(1262, 902)), (P(1020, 1720), P(1262, 902)), 5); stroke_layer(cv, L, LINE, a); blocks(cv, t, [(s, x, y, w, h, r_, z) for s, (x, y, w, h, r_), z in zip(SEARS5, B, ts)], a, P(62, 60), **kw); return B


def s_o1(cv, t, t0, t1):
    m0, m1, m2, m3, m4, m5, m6 = M('o1', '是美国的西尔斯', '它总部的那座楼', '它手里的好东西', '全美国第二大', '最大的房产中介', '一家老牌的证券', '还有一张自己')
    if t < m0: shot(cv, t, 'sv_1', 0, m0, z=(1.0, 1.0), shade=0.8); low(cv, t, 1.5, '全世界最大的零售商', '1980 年代', te=m0 - 0.02); return
    if t < m1: cut(cv, t, [(m0, 'dp_in2', {}), (m0 + (m1 - m0) * .5, 'sh_reg2', {})], m1); low(cv, t, m0 + 0.05, '西尔斯', '美国 · Sears'); return
    if t < m2: cut(cv, t, [(m1, 'st_up', dict(c0=(.5, .75), c1=(.5, .30), z=(1.25, 1.12))), (m1 + (m2 - m1) * .42, 'st_fly', {})], m2); low(cv, t, m1 + 0.1, '当时，世界第一高楼', '西尔斯大厦 · 芝加哥'); return
    deep(cv, t); a = on(t, m2, 0.25); title(cv, '西尔斯手里的好东西', a, WHITE, P(330, 190), P(72, 76)); ts = [m2 + 0.35, m3 + 0.5, m4 + 0.5, m5 + 0.5, m6 + 0.6]; pile5(t, ts, a, cv)
    nm = [('第二大', m3 + 0.75), ('最大', m4 + 0.75)]; q = pop(t, nm[0][1]) if t < m4 else (1, 1 - on(t, m4, 0.2)); q2 = pop(t, nm[1][1]); q2 = (q2[0], q2[1] * (1 - on(t, m5, 0.2)))
    label(cv, '全美国 第二大', CX, P(500, 340), P(58, 60), SKY, q[1], 'sans_black'); label(cv, '全美国 最大', CX, P(500, 340), P(58, 60), SKY, q2[1] if t >= m4 else 0, 'sans_black'); label(cv, '五样，样样拿得出手', CX, P(500, 340), P(58, 60), GOLD, on(t, m6 + 0.9), 'sans_black')


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('o2', '一间大仓库', '整箱整箱', '想进门', '连这套办法', '照着一家更早', 'Price')
    cutlow(cv, t, [(t0, 'co_shop', 'Costco 第一家店', '1983 年 · 西雅图'), (m1, 'costco_int2', '一间大仓库', 'Costco'), (m2, 'co_kin', '货，整箱整箱地堆', 'Costco'), (m3, 'co_card', '进门，先交会费', 'Costco'), (m4, 'co_kan', '连办法都不是它发明的', None), (m6, 'co_monc', '照着 Price Club 学来的', '一家更早的会员店', dict(col=GOLD))], t1)


def s_o3(cv, t, t0, t1):
    m1 = WT('o3', '一家', nth=1) - 0.1; deep(cv, t); a = on(t, t0 + 0.05, 0.3); B = [(50, 300, 1030, 770), (50, 850, 1030, 1320)] if VERT else [(90, 190, 920, 800), (1000, 190, 1830, 800)]
    for (x0, y0, x1, y1), k, s, sb, c, ts in zip(B, ('dp_in2', 'co_kin'), ('要什么有什么', '哪一样都不稀奇'), ('西尔斯', 'Costco'), (SKY, GOLD), (t0, m1)):
        q = a * on(t, ts, 0.3); panel(cv, k, t, x0, y0, x1, y1, q, t0, t1, edge=c, r=24); L = layer(); rect(L, x0, y0, x1, y1, r=24); fill(cv, L, (0, 0, 0), q * 0.50); label(cv, sb, (x0 + x1) / 2, (y0 + y1) / 2 - P(80, 90), P(52, 54), c, q, 'sans_black'); big(cv, s, (x0 + x1) / 2, (y0 + y1) / 2 + 20, P(104, 104), q, WHITE)


def s_o4(cv, t, t0, t1):
    m1, m2, m3 = M('o4', '而Costco', '到二零二六', '卖出了')
    if t < m1: cut(cv, t, [(t0, 'se_shut2', {}), (WT('o4', '申请了') - .1, 'se_shut', {})], m1); low(cv, t, t0 + 0.2, '西尔斯，申请破产保护', '2018 年 10 月'); return
    if t < m3: cut(cv, t, [(m1, 'co_tus', {}), (m2 + .8, 'co_kca', {})], m3); low(cv, t, m1 + 0.1, '而 Costco', '到 2026 年 8 月底为止的一年'); return
    shot(cv, t, 'co_cart', m3, t1); q = pop(t, WT('o4', '将近三千亿') - 0.05); nlab(cv, '一年，卖出', q[1]); num(cv, NX, NY, '3000', '亿美元', q[1], NS, anchor='l', pre='近 ')


def s_o5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('o5', '另一家', '为什么学得成', '这是《企业', '我们把前面讲过', '问最后一个', '最坚固的护城河')
    if t < m3: cut(cv, t, [(t0, 'st_h', dict(gain=.85)), (m1, 'co_ent', {}), (m2, 'co_hq', {})], m3); low(cv, t, t0 + 0.2, '优势那么多，怎么反而倒了？', '西尔斯', te=m1 - 0.02, size=P(68, 84)); low(cv, t, m1 + 0.05, '每一样，都摆在明面上', 'Costco', te=m2 - 0.02); low(cv, t, m2 + 0.05, '学成的，为什么没几家？', 'Costco', col=GOLD); return
    deep(cv, t); a = on(t, m3, 0.25)
    if t < m6:
        title(cv, '《企业的护城河》', a, GOLD, P(265, 140), P(66, 58)); wall(cv, t, a, lambda i: on(t, m3 + 0.35 + 0.16 * i, 0.3), y0=P(345, 200), h=P(960, 690)); q = fade(t, m5, m6, 0.3, 0.2)
        return
    big(cv, '最坚固的护城河，', CX, P(600, 400), P(112, 130), on(t, m6), WHITE); big(cv, '为什么不止一条？', CX, P(790, 590), P(112, 130), on(t, WT('o5', '为什么不止') - 0.1), GOLD, GOLDG)


def s_title(cv, t, t0, t1):
    shot(cv, t, 'sg_7', t0, t1, z=(1.03, 1.12), cap=False, shade=0.6, gain=0.52, c0=(.42, .5)); u = lin(t, t0, t0 + 0.5); a = fade(t, t0 - 0.2, t1, 0.25, 0.4); s = 1.10 - 0.10 * eout(u); X, Y = CX, P(600, 390); _shade(cv, P(60, 330), Y - 110, P(1020, 1590), Y + P(400, 380), 0.45 * a)
    big(cv, '最坚固的护城河', X, Y, P(136, 150), a, WHITE, scale=s); big(cv, '为什么不止一条？', X, Y + P(176, 190), P(122, 150), a, GOLD, GOLDG, scale=s, glow=0.5); label(cv, '护城河叠加与正反馈闭环', X, Y + P(330, 346), P(56, 58), WHITE, a * on(t, t0 + 0.5, 0.5), 'serif_semi', track=0.04)
    if t < t0 + 0.35: cv += 0.30 * (1 - ease(lin(t, t0, t0 + 0.35)))


def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p1', '城里有一座', '最高的地方', '它用了两万', '石头和石头之间', '中间有一段', '可是大半座')
    if t < m2: cut(cv, t, [(t0, 'sg_24', {}), (m1, 'sg_fr2', dict(z=(1.02, 1.10)))], m2); low(cv, t, t0 + 0.35, '塞哥维亚', '西班牙', te=m1 - 0.02); low(cv, t, m1 + 0.05, '古罗马人留下的水道桥', '塞哥维亚'); return
    if t < m3: shot(cv, t, 'sg_18', m2, m3, z=(1.0, 1.04), c0=(.5, .85), c1=(.5, .15)); q = pop(t, WT('p1', '二十八米') - 0.05); nlab(cv, '最高的地方，约九层楼高', q[1]); num(cv, NX, NY, '28', '米', q[1], NS, anchor='l'); return
    if t < m4: shot(cv, t, 'sg_16', m3, m4); q = pop(t, m3 + 0.3); num(cv, NX, NY, '20,000', '多块花岗岩', q[1], P(130, 160), anchor='l'); return
    if t < m5: cut(cv, t, [(m4, 'sg_jt', dict(z=(1.05, 1.18), c0=(.45, .35)))], m5); low(cv, t, m4 + 0.9, '石缝里，没有一点灰浆', col=GOLD); return
    if t < m6: shot(cv, t, 'sg_9', m5, m6); low(cv, t, m5 + 0.1, '中间一段，后来重修过'); return
    shot(cv, t, 'sg_7', m6, t1, z=(1.02, 1.09), c0=(.42, .5)); q = pop(t, WT('p1', '将近两千年') - 0.05); nlab(cv, '大半座桥，立了', q[1]); num(cv, NX, NY, '2000', '年', q[1], NS, anchor='l', pre='近 ')


def tri(cv, x, y, ang, s, col, a):
    """粗箭头：ang 0=右 90=下"""
    if a <= 0.01: return
    c, n = math.cos(math.radians(ang)), math.sin(math.radians(ang)); garrow(cv, (x - c * s, y - n * s), (x + c * s, y + n * s), 1.0, a, col, 9, 30)


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p2', '秘密在拱上', '每一块都想', '左边的往下掉', '右边的往下掉', '互相一顶', '谁也掉不下来')
    if t < m1: shot(cv, t, 'sg_fr', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.25, '没有东西粘着，为什么不塌？'if not VERT else '为什么不塌？', None if not VERT else '没有东西粘着'); return
    r3d(cv, t, 'lean', at=am(t, [(m1, 0), (m2 + .3, 8), (m3 + 1.6, 30), (m5 - .3, 34), (m5 + .5, 40), (t1, 88)])); a = on(t, m1, 0.3)
    say(cv, t, m1 + 0.05, ['秘密', '在拱上'], te=m2 - 0.02); say(cv, t, m2 + 0.05, ['每一块', '都想往下掉'], SKY, te=m3 - 0.02); say(cv, t, m3 + 0.05, ['左边的往下掉', '顶住右边'], ORANGE, te=m4 - 0.02); say(cv, t, m4 + 0.05, ['右边的往下掉', '顶住左边'], ORANGE, te=m5 - 0.02); say(cv, t, m5 + 0.05, ['互相一顶', '谁也掉不下来'], GOLD)
    kd = fade(t, m2, m5 - .1, .3, .2); lx, ly = pt('lean', 'l'); rx, ry = pt('lean', 'r'); s_ = P(62, 70); kl, kr = on(t, m3) * (1 - on(t, m4)), on(t, m4)
    tri(cv, lx, ly + 10, 90, s_, SKY, kd * (1 - on(t, m3))); tri(cv, rx, ry + 10, 90, s_, SKY, kd * (1 - on(t, m3))); tri(cv, lx + 20, ly - 10, 25, s_ * 1.2, ORANGE, kd * kl); tri(cv, rx - 20, ry - 10, 155, s_ * 1.2, ORANGE, kd * kr)
    if t > m5: mx, my = pt('lean', 'mid'); q = pop(t, m5 + 0.2)[1]; tri(cv, mx - P(120, 130), my - 6, 0, P(56, 62), GOLD, q); tri(cv, mx + P(120, 130), my - 6, 180, P(56, 62), GOLD, q)


def s_p3(cv, t, t0, t1):
    m1, m2 = M('p3', '写过一句话', '拱，就是')
    if t < m2: cut(cv, t, [(t0, 'leo_self', {} if VERT else dict(c0=(.5, .36))), (m1, 'leo_f2', dict(z=(1.02, 1.12)))], m2); low(cv, t, t0 + 0.2, '达·芬奇的笔记'); return
    shot(cv, t, 'leo_f3', m2, t1, gain=0.24, cap=False); a = on(t, m2, 0.25); big(cv, '拱，就是两处软弱，', CX, P(560, 380), P(100, 118), a, WHITE); big(cv, '合成的一股力量。', CX, P(740, 560), P(108, 126), on(t, WT('p3', '合成的') - 0.1), GOLD, GOLDG)
    q = on(t, m2 + 0.5)
    for i, s in enumerate(('The arch is nothing else than a force', 'originated by two weaknesses.') if VERT else ('The arch is nothing else than a force originated by two weaknesses.',)): label(cv, s, CX, P(920, 710) + i * 54, P(42, 46), (0.80, 0.83, 0.88), q, 'corm_med')
    label(cv, '达·芬奇笔记，里希特英译本第 779 条', CX, P(1070, 790), P(34, 34), GOLD, q, 'sans_bold')


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p4', '别人就能', '砌成了拱', '上面越重', '石头，还是', '堆在一起')
    if t < m2: r3d(cv, t, 'pile', at=am(t, [(t0, 0), (m1, 14), (m2, 14 + 30 * (m2 - m1) * 0.95)]), dx=P(0, -120)); say(cv, t, t0 + 0.3, ['堆在地上'], te=m1 - 0.02); say(cv, t, m1 + 0.05, ['别人', '一块一块搬走'], PINK); return
    if t < m4: r3d(cv, t, 'load', at=am(t, [(m2, 0), (m3 - .5, 14), (m3 + .5, 41), (m3 + 1.3, 54), (m3 + 2.2, 82), (m4, 108)]), clr=P((420, 560), (100, 170))); say(cv, t, m2 + 0.1, ['砌成了拱'], te=m3 - P(.75, .02)); say(cv, t, m3 + P(.55, .05), ['上面越重', '挤得越紧']); return
    r3d(cv, t, 'pva', at=((t - m4) % 3.0), snap=True); q1, q2 = pop(t, m5), pop(t, WT('p4', '顶在一起') - .1); m6 = WT('p4', '差别只在于')
    if VERT: label(cv, '石头，还是那些石头', CX, 300, 72, WHITE, fade(t, m4, m6, .3, .2), 'sans_black'); xa, ya = pt('pva', 'arch'); _, yp = pt('pva', 'pf'); big(cv, '顶在一起', CX, 440, 100, q2[1], GOLD, GOLDG); big(cv, '堆在一起', CX, 1330, 92, q1[1], WHITE)
    else: label(cv, '石头，还是那些石头', CX, 190, 78, WHITE, fade(t, m4, m6, .3, .2), 'sans_black'); xp, _ = pt('pva', 'pile'); xa, _ = pt('pva', 'arch'); big(cv, '堆在一起', xp, 200, 100, q1[1], WHITE); big(cv, '顶在一起', xa, 200, 100, q2[1], GOLD, GOLDG)


def s_p5(cv, t, t0, t1):
    w = M('p5', '讲品牌', '讲规模', '讲牌照', '讲转换成本'); m1, m2, m3, m4, m5, m6 = M('p5', '差不多每一期', '单独一块', '可是最难对付', '是把几块石头', '一条优势', '又回过头来')
    if t < m1: cutlow(cv, t, [(t0, 'pop20', None, None)] if False else [(w[0], 'coke_pepsi', '品牌', '前面二十期', dict(gain=.85)), (w[1], 'tsmc_fab', '规模', '前面二十期', dict(gain=.85)), (w[2], 'toll', '牌照', '前面二十期', dict(gain=.85)), (w[3], 'servers2', '转换成本', '前面二十期', dict(gain=.85))], m1) if t >= w[0] else (deep(cv, t), wall(cv, t, on(t, t0, .2), lambda i: 1.0, y0=P(290, 170), h=P(1020, 730))); return
    if t < m3:
        deep(cv, t); a = on(t, m1, .25); yb = P(1180, 830); L = layer(); line(L, (P(60, 200), yb), (P(1020, 1720), yb), 5); stroke_layer(cv, L, LINE, a); title(cv, '每一期，讲一块石头', a * (1 - on(t, m2 - .25, .22)), WHITE, P(330, 200), P(72, 78)); title(cv, '单独一块，也能挡住人', on(t, m2 + .02), GOLD, P(330, 200), P(72, 78)); q = ease(lin(t, m2, m2 + .5)); s4 = ('品牌', '规模', '牌照', '转换/成本'); X = P((230, 430, 650, 850), (520, 810, 1110, 1400)); r = 0
        B = [(s, x, yb - h / 2, w_, h, r_, z) for s, x, w_, h, r_, z in ((s4[0], P(240, 480), P(300, 300), P(240, 240), -2, m1 + .35), (s4[1], P(560, 810), P(280, 290), P(230, 250), 2, m1 + .6), (s4[2], P(860, 1130), P(270, 290), P(240, 235), -1, m1 + .85))]; blocks(cv, t, B + [(s4[3], P(400, 1450), yb - P(240, 0) - P(118, 125), P(300, 300), P(236, 250), 3, m1 + 1.1)], a, P(66, 66), dims={i: 0.75 * q for i in (0, 2, 3)}); return
    if t < m5: r3d(cv, t, 'rise', at=am(t, [(m3, 60), (m4, 84), (m5 - .2, 200), (m5, 206)])); say(cv, t, m3 + .1, ['最难对付的公司'if not VERT else '最难对付的公司，'], te=m4 - .02, col=WHITE); say(cv, t, m4 + .05, ['把几块石头', '砌成一座拱']); return
    deep(cv, t); a = on(t, m5, .25); arch2(cv, t, ['优势/甲', '优势/乙', '优势/丙', '优势/丁'], [m5 - 1] * 4, a, loop=m5 + .4, lsp=0.42, size=P(58, 58)); label(cv, '一条，让另一条更强', CX, P(330, 190), P(72, 76), WHITE, fade(t, m5, m6 + .1, .3, .2), 'sans_black'); label(cv, '另一条，又让它更强', CX, P(330, 190), P(72, 76), GOLD, on(t, m6 + .3), 'sans_black')


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p6', '管这种效果', '这个英文词', '他说，真正', '往往只有靠')
    if t < m1: shot(cv, t, 'munger', t0, m1); low(cv, t, t0 + .25, '查理·芒格', '巴菲特的老搭档'); return
    if t < m3:
        deep(cv, t); a = on(t, m1, .25); label(cv, '芒格说的', CX, P(470, 300), P(54, 54), MUTE, a, 'sans_black'); big(cv, 'Lollapalooza', CX, P(640, 460), P(150, 220), pop(t, WT('p6', 'Lolla') - .1)[1], GOLD, GOLDG); big(cv, '效应', CX, P(810, 650), P(110, 110), pop(t, WT('p6', 'Lolla') - .1)[1], WHITE); label(cv, '大得出奇，好得出奇', CX, P(990, 790), P(62, 62), SKY, on(t, m2 + .5), 'sans_black'); return
    docs(cv, t, 'mg_big', m3, t1, m4, ['真正巨大的效果，', '要很多因素合在一起'], m4 + .1, cap='芒格 1996 年演讲《关于现实思维的现实思考》')


def s_p7(cv, t, t0, t1):
    m0, m1, m2, m3, m4, m5, m6 = M('p7', '出过一道题', '假如回到', '手里有两百万', '让它一百五十年后', '那一期', '条件反射', '其实他的答案')
    if t < m1: cut(cv, t, [(t0, 'mun_2', {}), (m0, 'coke_ad', {})], m1); low(cv, t, t0 + .3, '芒格拿可口可乐，出了一道题' if not VERT else '一道可口可乐的题', '1996 年 · 查理·芒格'); return
    if t < m4:
        shot(cv, t, 'co84', m1, m4, gain=0.42); a = on(t, m1, .25); label(cv, '假如回到 1884 年', CX, P(360, 200), P(72, 76), WHITE, a, 'sans_black'); Y = P(610, 400); q = pop(t, m2 + .4); q2 = pop(t, WT('p7', '两万亿') - .05)
        num(cv, CX, Y, '200', '万美元', q[1], P(150, 160), pre='', grad=BLUEG, col=SKY); garrow(cv, (CX, Y + P(110, 105)), (CX, Y + P(270, 230)), on(t, m3), on(t, m3), GOLD, 8, 30); label(cv, '150 年', CX + P(130, 140), Y + P(190, 168), P(56, 56), WHITE, on(t, m3 + .2), 'sans_black'); num(cv, CX, Y + P(400, 345), '2', '万亿美元', q2[1], P(190, 190), scale=q2[0] if False else 1.0); return
    if t < m6: shot(cv, t, 'coolers', m4, m6, gain=.75); low(cv, t, m4 + .1, '第 05 期，只讲了一条', None, te=m5 - .02); low(cv, t, m5 + .03, '条件反射', '第 05 期讲过'); return
    shot(cv, t, 'ck_take', m6, t1, off=7.0); low(cv, t, m6 + .1, '其实，好几样一起上', col=GOLD)


CK5 = ('喝着/舒服', '想起/开心', '看见/别人', '到处/买到', '神秘/配方')
def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p8', '第二样', '第三样', '再加上', '配方要保密', '好让它显得'); a1, a2, a3, a4 = M('p8', '冰凉', '喝着舒服', '让它总跟', '别的饮料'); b1 = WT('p8', '还要大张') - .1
    S = [(t0, 'ck_dr2', '有糖，有咖啡因', '第一样'), (a1, 'ck_kid', '冰凉，好喝', '第一样'), (a2, 'ck_up', '喝着舒服，还想喝', '第一样', dict(col=GOLD)), (m1, 'ck_take0', '做广告', '第二样'), (a3, 'ck_two', '跟开心的事连在一起', '第二样', dict(col=GOLD)), (m2, 'ck_stand', '看见别人在喝，自己也想喝' if not VERT else '看见别人喝，也想喝', '第三样', dict(col=GOLD)), (m2 + 1.6, 'ck_up', '看见别人喝，也想喝', '第三样', dict(col=GOLD, off=5.75)), (m3, 'ck_home', '走到哪里都买得到', '第四样', dict(col=GOLD)), (a4, 'ck_take', '别的饮料，插不进来', '第四样'), (m4, 'coke_vault2', '配方要保密', '第五样'), (b1, 'coke_hq', '还要让人知道是秘密', '第五样', dict(col=GOLD))]
    cutlow(cv, t, S, t1); n = sum(t >= x for x in (t0, m1, m2, m3, m4))
    for i in range(5): k = pop(t, (t0 + .3, m1, m2, m3, m4)[i]); L = layer(); x = CX + (i - 2) * P(84, 84); rect(L, x - 32, P(262, 122) - 7, x + 32, P(262, 122) + 7, r=7); fill(cv, L, mix((0.30, 0.32, 0.36), GOLD, k[1]), 0.95)


def s_p9(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p9', '可是合到一起', '看见的人越多', '芒格打过', '自己会推着', '所以，光是', '要紧的是', '同一个方向')
    if m3 <= t < m5:
        if t < m4: shot(cv, t, 'al_fl', m3, m4); low(cv, t, m3 + .1, '像化学里的自催化反应', '芒格打的比方'); return
        shot(cv, t, 'al_react2', m4, m5); low(cv, t, m4 + .05, '自己推着自己，越来越快', '芒格打的比方', col=GOLD, size=P(70, 84)); return
    deep(cv, t); a = on(t, t0 if t < m3 else m5, .25)
    if t < m3:
        arch2(cv, t, list(CK5), [t0 - 1 + .0 * i for i in range(5)], a, size=P(50, 52), loop=m1 + .3, lsp=0.30 + 0.05 * max(0, t - m1 - .3)); label(cv, '单拿一样，都不稀奇', CX, P(330, 180), P(70, 74), WHITE, fade(t, t0, m1, .3, .2), 'sans_black'); q = on(t, m1 + .1) * (1 - on(t, m2 - .2, .2)); label(cv, '喝的人越多，看见的人越多', CX, P(330, 180), P(70, 74), WHITE, q, 'sans_black'); label(cv, '看见的人越多，喝的人更多', CX, P(330, 180), P(70, 74), GOLD, on(t, m2 + .05), 'sans_black'); return
    arch2(cv, t, list(CK5), [t0] * 5, a, size=P(50, 52), loop=t0, lsp=0.55); label(cv, '光是样数多，还不够', CX, P(330, 180), P(74, 78), WHITE, fade(t, m5, m6, .3, .2), 'sans_black'); label(cv, '要朝着同一个方向使劲', CX, P(330, 180), P(74, 78), GOLD, on(t, m6 + .1), 'sans_black')


def s_p10(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('p10', '哈佛商学院', '假如你有', '那么两样', '四样都学会', '照这样乘', '要十样都学会')
    if t < m1: loop3(cv, t, t0); say(cv, t, t0 + .2, ['这样的拱', '为什么难对付？']); return
    if t < m2: cut(cv, t, [(m1, 'harvard', {})], WT('p10', '打比方') - .1) if t < WT('p10', '打比方') - .1 else docs(cv, t, 'port81', WT('p10', '打比方') - .1, m2, WT('p10', '算过一笔') - .3, ['0.9 × 0.9 = 0.81', '再乘两次，0.66'], WT('p10', '算过一笔'), w=P(.44, .72), cx=P(.47, .56), cap='波特《什么是战略》，《哈佛商业评论》1996 年'); low(cv, t, m1 + .1, '迈克尔·波特', '哈佛商学院', te=WT('p10', '打比方') - .12); return
    deep(cv, t); a = on(t, m2, .25); title(cv, '对手全部学会的把握', a, WHITE, P(320, 180), P(72, 74)); n9 = WT('p10', '都是九成') - .1
    bars(cv, [(90, '90%', '一样', TEAL, ease(lin(t, n9 - .3, n9 + .4))), (81, '81%', '两样', SKY, ease(lin(t, m3 + .5, m3 + 1.1))), (66, '66%', '四样', GOLD, ease(lin(t, m4 + .5, m4 + 1.1))), (35, '35%', '十样', RED, ease(lin(t, m6 + .5, m6 + 1.2)))], P(90, 420), P(990, 1500), P(1130, 760), P(560, 375), 90, a, size=P(76, 74), lsize=P(50, 50)); label(cv, '每样九成，一路乘下去', CX, P(420, 254), P(48, 42), MUTE, on(t, m5) * a, 'sans_black'); source(cv, '前三个数见波特原文；十样是按同一算法推算（0.9 的十次方）', a)


def s_p11(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p11', '还可能变差', '道理也不难', '原来旁边', '对手搬回家')
    if t < m2: docs(cv, t, 'portdec', t0, m2, t0 + .7, ['只学其中几样，', '还可能变差'], m1 - .4, w=P(.44, .72), cx=P(.76, .64), cap='波特《什么是战略》，《哈佛商业评论》1996 年'); return
    if t < m4: loop3(cv, t, m2, sp=.8); say(cv, t, m3, ['每一样，旁边', '都有别的托着']); return
    r3d(cv, t, 'steal', at=am(t, [(m4, 12), (m4 + 1.9, 72), (m4 + 2.6, 95), (t1, 118)])); say(cv, t, m4 + .1, ['搬回家的', '只是孤零零的石头'])


def s_p12(cv, t, t0, t1):
    m1, m2, m3 = M('p12', '还要看', '怎么看', '问三个问题')
    if t < m2: r3d(cv, t, 'pva', at=((t - t0) % 3.0), snap=True); y = P(300, 190); label(cv, '光数有几块，不够', CX, y, P(78, 82), WHITE, fade(t, t0, m1, .3, .2), 'sans_black'); label(cv, '要看有没有顶在一起', CX, y, P(78, 82), GOLD, on(t, m1 + .05), 'sans_black'); return
    deep(cv, t); three(cv, t, on(t, m2, .3), [on(t, m3 + .1 + .35 * i) for i in range(3)], title_='三个问题', size=P(56, 62))
