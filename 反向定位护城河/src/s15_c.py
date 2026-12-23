# 第 15 期分镜 · 04 谁会反对 + 05 楼下的快剪店
def s_c1(cv, t, t0, t1): qtower(cv, t, t0, 2, 'c1', '谁会站', 'c1', '公司里，', '谁会反对？', 640, 1080); k = reveal(t, 'c1', '不是一个人'); label(cv, '一家公司，不是一个人', P(CX, 120 - 20), P(1348, 800), P(54, 52), GOLD, k, 'sans_black', P('c', 'l'))


def s_c2(cv, t, t0, t1):
    m1, m2, m3 = WT('c2', '可直营店') - 0.1, WT('c2', '美国一千多家') - 0.1, WT('c2', '加盟店是别人') - 0.1
    if t < m2: cut(cv, t, [(t0, 'mt_big', dict(off=5.0)), (m1, 'blk_78', dict(z=(1.02, 1.10)))], m2); low(cv, t, WT('c2', 'CEO') - 0.1, '安蒂奥科，下了决心', '百视达 CEO', te=m1, size=P(76, 92)); low(cv, t, m1 + 0.1, '直营店取消滞纳金', '2005 年 1 月 1 日', size=P(76, 92)); return
    if t < m3:
        deep(cv, t); a = on(t, m2, 0.2); n = 220; cols = P(17, 34); dx, dy = P(56, 49), P(58, 58); rows = math.ceil(n / cols); xa = CX - (cols - 1) * dx / 2; ya = P(440, 320); u = lin(t, WT('c2', '只有大约') - 0.1, WT('c2', '五百五十') + 0.4); r = np.random.default_rng(3).permutation(n); lit = set(r[:int(110 * u)]); kd = on(t, WT('c2', '五百五十'), 0.6)
        for i in range(n): r_, c = divmod(i, cols); icon(cv, 'storefront', xa + c * dx, ya + r_ * dy, P(46, 42), GRN if i in lit else mix((0.62, 0.65, 0.70), (0.34, 0.37, 0.43), kd), a)
        if VERT: label(cv, '美国 1,095 家加盟店', CX, 262, 56, WHITE, a, 'sans_black'); num(cv, CX, 1290, '550', '家跟着取消', on(t, WT('c2', '五百五十') - 0.1), 110, 56, pre='约'); label(cv, '一格 = 5 家', 1040, 1384, 28, MUTE, a, 'sans_bold', 'r')
        else: label(cv, '美国 1,095 家加盟店', 110 + 30, 170, 58, WHITE, a, 'sans_black', 'l'); num(cv, CX, 800, '550', '家跟着取消', on(t, WT('c2', '五百五十') - 0.1), 120, 60, pre='约'); label(cv, '一格 = 5 家', 1780, 800, 30, MUTE, a, 'sans_bold', 'r')
        return
    cut(cv, t, [(m3, 'blk_front', dict(z=(1.06, 1.14))), (WT('c2', '愿不愿意') - 0.1, 'shop_counter', {})], t1); low(cv, t, m3 + 0.1, '别人出钱开的店', '加盟店', te=WT('c2', '愿不愿意') - 0.1); low(cv, t, WT('c2', '百视达说了') - 0.1, '百视达说了不算')


def s_c3(cv, t, t0, t1):
    m1, m2 = WT('c3', '网上租的') - 0.1, WT('c3', '原本是') - 0.1
    if t < m1: shot(cv, t, 'blk_int', t0, m1, z=(1.04, 1.10)); low(cv, t, t0 + 0.3, '又出一招狠的', '2006 年 11 月', size=P(84, 100)); return
    if t < m2:
        bgshot(cv, t, 'blk_int', m1, m2, 0.20); a = on(t, m1, 0.2); IT = [('home', '网上租的碟', m1), ('storefront', '拿到店里还', WT('c3', '可以拿') - 0.1), ('redeem', '免费再租一张', WT('c3', '当场') - 0.1)]; ps = [(CX, 440 + i * 310) for i in range(3)] if VERT else [(380 + i * 580, 430) for i in range(3)]
        for i, ((ic, s, ts), (x, y)) in enumerate(zip(IT, ps)):
            k = on(t, ts); c = GOLD if i == 2 else BBB; wd, hd = P(330, 230), P(112, 190); card(cv, x - wd, y - hd, x + wd, y + hd, mix(c, INK, 0.85), 0.95 * k, c, r=26, w=3, glow=0.4)
            if VERT: icon(cv, ic, x - 220, y, 120, WHITE, k); label(cv, s, x - 125, y, 60, WHITE, k, 'sans_black', 'l')
            else: icon(cv, ic, x, y - 50, 140, WHITE, k); label(cv, s, x, y + 100, 56, WHITE, k, 'sans_black')
            if i: p, q = ps[i - 1], ps[i]; garrow(cv, P((CX, p[1] + 122), (p[0] + 244, y)), P((CX, q[1] - 126), (q[0] - 248, y)), k, k, GOLD, 6, 20)
        label(cv, '百视达“Total Access”', CX, P(252, 162), P(50, 52), GOLD, a, 'sans_black'); return
    cut(cv, t, [(m2, 'blk_ext', dict(z=(1.10, 1.02))), (WT('c3', '一下子') - 0.1, 'blk_80', dict(z=(1.02, 1.12)))], t1); low(cv, t, m2 + 0.1, '门店：原本是包袱', te=WT('c3', '一下子') - 0.1); low(cv, t, WT('c3', '一下子') + 0.05, '变成了武器', '网飞没有的', grad=GOLDG, col=GOLD, size=P(96, 116))


def s_c4(cv, t, t0, t1):
    m1 = WT('c4', '二零零七年') - 0.1
    if t < m1: shot(cv, t, 'nf_env', t0, m1, z=(1.04, 1.14)); low(cv, t, t0 + 0.2, '真的打疼了网飞'); return
    deep(cv, t); a = on(t, m1, 0.25); label(cv, '2007 年第二季度', CX, P(262, 160), P(56, 58), GOLD, a, 'sans_black'); B = [(70, 330, 1010, 700), (70, 750, 1010, 1300)] if VERT else [(110, 240, 900, 800), (1020, 240, 1810, 800)]; k1, k2 = 0.35 * a + 0.65 * on(t, WT('c4', '网飞的用户') - 0.1), 0.35 * a + 0.65 * on(t, WT('c4', '同一时间') - 0.1)
    x0, y0, x1, y1 = B[0]; card(cv, x0, y0, x1, y1, mix(NFR, INK, 0.88), 0.95 * k1, NFR, r=26, w=3, glow=0.3); xm = (x0 + x1) / 2; label(cv, '网飞用户', xm, y0 + 66, 50, WHITE, k1, 'sans_black'); num(cv, xm, y0 + P(196, 280), '−5.5', '万', on(t, WT('c4', '五万五千') - 0.2), P(140, 170), grad=REDG, col=RED); icon(cv, 'trending_down', xm, y0 + P(308, 450), P(86, 130), RED, on(t, WT('c4', '五万五千') - 0.1))
    x0, y0, x1, y1 = B[1]; card(cv, x0, y0, x1, y1, mix(BBB, INK, 0.88), 0.95 * k2, BBB, r=26, w=3, glow=0.3); xm = (x0 + x1) / 2; label(cv, '百视达网上用户', xm, y0 + 66, 50, WHITE, k2, 'sans_black'); q1, q2 = ease(lin(t, WT('c4', '涨到了') - 0.1, WT('c4', '三百六十') + 0.4)), on(t, WT('c4', '一年前') - 0.1)
    bars(cv, [(140, '140 万', '一年前', (0.46, 0.54, 0.68), q2), (360, '360 万', '这个季度', BBB, q1)], x0 + 90, x1 - 90, y1 - 90, P(250, 270), 360, on(t, WT('c4', '同一时间') - 0.1), P(54, 58), P(38, 38), 0.52)


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c5', w) - 0.1 for w in ('免费换碟', '公司内部', '安蒂奥科后来', '二零零七年')]
    if t < m1: shot(cv, t, 'blk_76', t0, m1, z=(1.02, 1.10)); low(cv, t, t0 + 0.2, '自己也疼', '每一拳打出去'); return
    if t < m2:
        bgshot(cv, t, 'pos', m1, m2, 0.20); a = on(t, m1, 0.2); y = P(660, 440); fr = xfade(t, WT('c5', '这个季度') - 0.05, 0.3); label(cv, '免费换碟', CX, y - P(70, 80), P(96, 112), WHITE, a * fr[0], 'sans_black'); label(cv, '每换一张，都是成本', CX, y + P(60, 70), P(54, 58), GOLD, a * fr[0], 'sans_black'); label(cv, '这个季度，百视达', CX, y - P(180, 190), P(56, 60), WHITE, fr[1], 'sans_black'); k = on(t, WT('c5', '营业亏损') - 0.1); num(cv, CX, y, '1,370 万', '美元', k, P(170, 210), P(76, 88), REDG, RED); label(cv, '营业亏损', CX, y + P(180, 200), P(70, 76), RED, k, 'sans_black'); return
    cut(cv, t, [(m2, 'mt_sil', dict(off=6.0)), (m3, 'mt_screen', {}), (m4, 'hall', {})], t1); low(cv, t, m2 + 0.1, '早有分歧', '公司内部', te=m3); low(cv, t, WT('c5', '董事会想') - 0.1, '董事会想恢复滞纳金', '据安蒂奥科 2011 年撰文', te=m4, size=P(70, 88)); low(cv, t, WT('c5', '奖金') - 0.1, '奖金，谈不拢', '2007 年', te=WT('c5', '离开了') - 0.2); low(cv, t, WT('c5', '离开了') - 0.15, '安蒂奥科，离开', '2007 年', size=P(88, 104))


def s_c6(cv, t, t0, t1):
    m1, m2 = WT('c6', '一个季度') - 0.1, WT('c6', '百视达的解释') - 0.1
    if t < m1: shot(cv, t, 'blk_77', t0, m1, z=(1.02, 1.10)); low(cv, t, WT('c6', '涨价') - 0.1, '涨价，少做宣传', '新 CEO 上任'); return
    deep(cv, t); a = on(t, m1, 0.2); q = xfade(t, m2 + 0.3, 0.3)
    if q[0] > 0.003: u = ease(lin(t, WT('c6', '三百六十') + 0.6, WT('c6', '三百一十') + 0.05)); y = P(620, 440); label(cv, '百视达网上用户', CX, y - P(200, 210), P(58, 60), WHITE, a * q[0], 'sans_black'); num(cv, CX, y, '%d' % round(360 - 50 * u), '万', a * q[0], P(230, 260), None, REDG if u > 0.05 else GOLDG, RED if u > 0.05 else GOLD); label(cv, '一个季度，少了 50 万', CX, y + P(210, 220), P(62, 64), RED, q[0] * on(t, WT('c6', '三百一十') - 0.05), 'sans_black')
    if q[1] > 0.003:
        IT = [('百视达说', ('减掉的，主要是', '不赚钱的用户'), BBB, m2), ('网飞说', ('对手涨价、少宣传，', '帮我们增长加快了'), NFR, WT('c6', '网飞却在') - 0.1)]
        for i, (u, ss, c, ts) in enumerate(IT): k = on(t, ts + (0.1 if i == 0 else 0)) * (q[1] if i == 0 else 1); x0, y0, x1, y1 = (70, 300 + i * 500, 1010, 740 + i * 500) if VERT else (110 + i * 880, 220, 930 + i * 880, 740); card(cv, x0, y0, x1, y1, mix(c, INK, 0.87), 0.95 * k, c, r=26, w=3, glow=0.3); label(cv, u, x0 + 60 - 18, y0 + P(90, 110), 52, mix(c, WHITE, 0.35), k, 'sans_black', 'l'); [label(cv, s, x0 + 60 - 23, y0 + P(216, 260) + j * P(104, 110), P(70, 68), WHITE, k, 'sans_black', 'l') for j, s in enumerate(ss)]
        source(cv, '意译自百视达 2007 年三季度公告、网飞 2007 年年报', a * q[1], P(1338, 850))


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c7', w) - 0.1 for w in ('它身上', '街边又', '当年和', '要是没有')]
    if t < m4: 
        cut(cv, t, [(t0, 'blk_24', dict(z=(1.08, 1.02))), (m1, 'blk_75', dict(z=(1.04, 1.12))), (m2, 'rb_1', dict(z=(1.02, 1.10))), (WT('c7', '自动租碟机') - 0.1, 'rb_3', dict(z=(1.02, 1.10))), (m3, 'mt_sil', dict(off=1.0))], m4); low(cv, t, t0 + 0.3, '不只是这一件事', te=m1); k = on(t, m1 + 0.2); 
        low(cv, t, m1 + 0.2, '近 10 亿美元的债', '身上背着', te=m2); low(cv, t, m2 + 0.2, '便宜的自动租碟机', '街边冒出了', te=m3); low(cv, t, m3 + 0.1, '伊坎', '当年和安蒂奥科争执的大股东'); return
    shot(cv, t, 'blk_24', m4, t1, z=(1.02, 1.10), gain=0.34, cap=False); quote(cv, P(56, 300), P(420, 210), P(1024, 1620), ['“要是没有那场奖金风波，', '让安蒂奥科接着做下去，', '结果会怎样？', '我到今天也不知道。”'], [], '卡尔·伊坎，2011 年（意译）', on(t, m4), t, m4, size=P(68, 80), hl=(3,))


def s_c8(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('c8', w) - 0.1 for w in ('它正是', '一九九九年', '那客户', '网上来的')]
    if t < m4: cut(cv, t, [(t0, 'all_store', dict(z=(1.02, 1.10))), (m1, 'counter_w', dict(off=0.5)), (m2, 'laptop', dict(off=5.0)), (WT('c8', '代理人也') - 0.1, 'all_broome', dict(z=(1.02, 1.08))), (m3, 'ph_scroll', {}), (WT('c8', '代理人怎么办') - 0.1, 'think', {})], m4); low(cv, t, WT('c8', '美国的') - 0.1, '好事达保险', 'Allstate · 美国', te=m1); low(cv, t, m1 + 0.1, '靠代理人卖车险', te=m2); low(cv, t, m2 + 0.1, '网上、电话，直接卖', '1999 年宣布', te=WT('c8', '代理人也') - 0.1, size=P(78, 94)); low(cv, t, WT('c8', '代理人也') + 0.05, '代理人，也留着', te=m3); low(cv, t, m3 + 0.1, '客户自己上网买了', te=WT('c8', '代理人怎么办') - 0.1); low(cv, t, WT('c8', '代理人怎么办') + 0.02, '代理人怎么办？'); return
    deep(cv, t); a = on(t, m4, 0.25); title(cv, '代理人能拿多少佣金？', a, WHITE, P(290, 160), P(60, 62)); k1, k2 = 0.35 * a + 0.65 * on(t, WT('c8', '网上来的') - 0.1), 0.35 * a + 0.65 * on(t, WT('c8', '代理人自己') - 0.1); g1, g2 = ease(lin(t, WT('c8', '百分之二') - 0.2, WT('c8', '百分之二') + 0.4)), ease(lin(t, WT('c8', '百分之十') - 0.2, WT('c8', '百分之十') + 0.6)); xs = P((300, 780), (620, 1300)); yb = P(1120, 750); w = P(300, 340)
    for x, k, g, h, s, nm, c in ((xs[0], k1, g1, P(110, 84), '2%', ('网上来的', '单子'), RED), (xs[1], k2, g2, P(550, 420), '10% 以上', ('自己谈来的', '单子'), GRN)):
        L = layer(); rect(L, x - w / 2, yb - h * g, x + w / 2, yb, r=12); fill(cv, L, c, min(1, 4 * g)); label(cv, nm[0] + (nm[1] if not VERT else ''), x, yb + 58, P(48, 48), WHITE, k, 'sans_black'); (label(cv, nm[1], x, yb + 120, 48, WHITE, k, 'sans_black') if VERT else None); big(cv, s, x, yb - h * g - P(72, 70), P(92, 96), min(1, 2 * g), c)
    L = layer(); line(L, (P(110, 380), yb), (P(970, 1540), yb), 4); stroke_layer(cv, L, LINE, a); source(cv, '来源：Computerworld，2001 年', a)


def s_c9(cv, t, t0, t1):
    m1, m2, m3 = WT('c9', '芒格提醒过') - 0.1, WT('c9', '该想激励') - 0.1, WT('c9', '说白了') - 0.1
    if not VERT and m1 <= t < m3:      # 横版：完整人像放右边，原话放左边，不裁脸
        bgshot(cv, t, 'munger', m1, m3, 0.22); panel(cv, 'munger', t, 1200, 130, 1770, 850, 1.0, m1, m3, LINE, c=(0.5, 0.30)); caption(cv, 'munger', 1.0); low(cv, t, m1 + 0.1, '查理·芒格', '提醒过', te=m2)
        quote(cv, 96, 190, 1130, ['“该想激励的时候，', '千万别去想别的。”'], ['“Never, ever, think about something else when', 'you should be thinking about the', 'power of incentives.”'], '查理·芒格《人类误判心理学》', on(t, m2), t, m2, size=94, esize=46, hl=(1,)); return
    if t < m2: cut(cv, t, [(t0, 'of_woman', {}), (WT('c9', '你会一心') - 0.1, 'laptop', dict(off=1.0)), (m1, 'munger', dict(z=(1.02, 1.08)))], m2); low(cv, t, WT('c9', '你会一心') - 0.0, '盼着网上卖得更好？', '换成你是代理人', te=m1, size=P(76, 92)); low(cv, t, m1 + 0.1, '查理·芒格', '提醒过'); return
    if t < m3: shot(cv, t, 'munger', m1, m3, z=(1.02, 1.10), gain=0.36, cap=False); quote(cv, P(56, 340), P(430, 220), P(1024, 1610), ['“该想激励的时候，', '千万别去想别的。”'], ['“Never, ever, think about something else when', 'you should be thinking about the', 'power of incentives.”'], '查理·芒格《人类误判心理学》', on(t, m2), t, m2, size=P(82, 94), esize=P(42, 48), hl=(1,)); return
    shot(cv, t, 'shop_pay', m3, t1, gain=0.62); low(cv, t, m3 + 0.1, '先看他能得到什么', '想让人使劲', size=P(82, 100), grad=GOLDG, col=GOLD)


def s_c10(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'c10', t0, 1.0, x=P(CX, 1330), y=P(694, 536), s=P(1240, 1000)); k1, k2 = reveal(t, 'c10', '谁的收入'), reveal(t, 'c10', '这个人')
    if VERT: label(cv, '谁的收入会变少？', CX, 1160, 72, WHITE, k1, 'sans_black'); label(cv, '他说话，管不管用？', CX, 1290, 68, GOLD, k2, 'sans_black')
    else: label(cv, '谁的收入', 110 - 32, 340, 92, WHITE, k1, 'sans_black', 'l'); label(cv, '会变少？', 110 - 32, 460, 92, WHITE, k1, 'sans_black', 'l'); label(cv, '他说话，', 110 - 30, 640, 84, GOLD, k2, 'sans_black', 'l'); label(cv, '管不管用？', 110 - 30, 750, 84, GOLD, k2, 'sans_black', 'l')


# ───────────────── 05 楼下的快剪店 ─────────────────
def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g1', w) - 0.1 for w in ('这两年', '十块', '附近的大', '为什么不')]
    if t < m2: cut(cv, t, [(t0, 'cn_cq', dict(z=(1.04, 1.14))), (m1, 'cn_gd', dict(z=(1.02, 1.10)))], m2); low(cv, t, t0 + 0.3, '再看看你家楼下', te=m1); low(cv, t, m1 + 0.1, '快剪店', '这两年，很多地方都有'); return
    if t < m3:
        bgshot(cv, t, 'bar_clip2', m2, m3, 0.30); a = on(t, m2, 0.2); x0, x1 = P(110, 480), P(970, 1440); y0, y1 = P(300, 150), P(1240, 850); card(cv, x0, y0, x1, y1, (0.95, 0.93, 0.88), a, (0.85, 0.35, 0.28), r=24, w=8, glow=0.2); label(cv, '快 剪', CX, y0 + P(100, 84), P(92, 80), (0.80, 0.22, 0.18), a, 'sans_black', shadow=0); num(cv, CX, y0 + P(270, 226), '10～15', '元', a, P(170, 150), P(76, 70), ((0.86, 0.20, 0.16), (0.70, 0.12, 0.10)), (0.8, 0.2, 0.16))
        for i, (s, w_) in enumerate((('十来分钟剪完', '十来分钟'), ('不洗头', '不洗头'), ('不办卡', '不办卡'), ('不推销', '不推销'))): k = reveal(t, 'g1', w_, 0.25); y = y0 + P(450, 368) + i * P(120, 86); icon(cv, 'check', CX - P(230, 220), y, P(64, 58), (0.16, 0.56, 0.32), k); label(cv, s, CX - P(180, 175), y, P(62, 56), INKD, k, 'sans_black', 'l', shadow=0)
        label(cv, '价牌为自绘示意', x1 - 24, y1 - 32, 24, (0.45, 0.45, 0.45), a, 'sans_med', 'r', shadow=0); return
    cut(cv, t, [(m3, 'sal_stylist', {}), (m4, 'sal_dry', {})], t1); low(cv, t, m3 + 0.1, '看得清清楚楚', '附近的大理发店', te=m4); low(cv, t, m4 + 0.05, '为什么不跟着做？', size=P(84, 104))


def s_g2(cv, t, t0, t1):
    m1, m2 = WT('g2', '做惯了') - 0.1, WT('g2', '那我们') - 0.1
    if t < m2: cut(cv, t, [(t0, 'cn_sz', dict(z=(1.04, 1.14))), (m1, 'bar_side', {})], m2); low(cv, t, t0 + 0.1, '学得会吗？', te=WT('g2', '当然会') - 0.05); low(cv, t, WT('g2', '当然会') + 0.02, '当然会'); return
    bgshot(cv, t, 'bar_sc', m2, t1, 0.20); a = on(t, m2, 0.25); three(cv, t, a, [on(t, m2 + 0.35 + 0.35 * i) for i in range(3)], P(470, 300), None)


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('g3', w) - 0.1 for w in ('有媒体', '提成又主要', '对这样的店', '不办卡')]
    if t < m1: shot(cv, t, 'bar_chairs', t0, m1, gain=0.75); k = on(t, t0 + 0.15); chip(cv, '第一问', CX, P(560, 380), k, GOLD, P(48, 50)); big(cv, '碰到哪一块？', CX, P(690, 520), P(124, 140), k); return
    if t < m3:
        bgshot(cv, t, 'bar_tools', m1, m3, 0.16); a = on(t, m1, 0.2); x0, x1 = P(90, 300), P(990, 1620); y = P(550, 340); h = P(140, 120); wd = x1 - x0; label(cv, '传统理发店，发型师的收入', CX, P(400, 172), P(56, 58), WHITE, a, 'sans_black'); k1, k2, k3 = reveal(t, 'g3', '底薪'), reveal(t, 'g3', '其余靠'), on(t, m2); f = 0.15
        L = layer(); rect(L, x0, y, x1, y + h); fill(cv, L, (0.46, 0.54, 0.68), 0.22 * a); L = layer(); rect(L, x0, y, x0 + wd * f * k1, y + h); fill(cv, L, (0.46, 0.54, 0.68), a); L = layer(); rect(L, x0 + wd * f, y, x0 + wd * (f + (1 - f) * k2), y + h); fill(cv, L, GOLD, a * (k2 > 0.01)); label(cv, '底薪', x0 + wd * f / 2, y + h + 50, P(44, 44), (0.72, 0.78, 0.90), k1, 'sans_black'); label(cv, '一两成', x0 + wd * f / 2 + P(8, 0), y + h + 108, P(44, 44), (0.72, 0.78, 0.90), k1, 'sans_black'); label(cv, '提成', x0 + wd * (f + (1 - f) / 2), y + h / 2, P(68, 66), INK, k2, 'sans_black', shadow=0)
        ys = P(1040, 690)
        for i, (s, w_, c) in enumerate((('办卡、烫染', '办卡和', GOLD), ('剪头发', '剪头发本身', MUTE))): k = reveal(t, 'g3', w_); x = P((330, 790), (800, 1330))[i]; hh = P((150, 96), (110, 74))[i]; ww = P((210, 180), (270, 220))[i]; card(cv, x - ww, ys - hh, x + ww, ys + hh, mix(c, INK, 0.86), 0.95 * k, c, r=24, w=3, glow=0.3); label(cv, s, x, ys - P(34, 26), P((68, 54), (68, 52))[i], WHITE, k, 'sans_black'); label(cv, '提成主要来自这里' if i == 0 else '提成不多', x, ys + P((60, 36), (50, 36))[i], P(38, 38), c, k, 'sans_bold')
        source(cv, '据凤凰网 2026 年 11 月报道，单一媒体来源', a); return
    tbg(cv, t); a = on(t, m3, 0.25); tower(cv, t, 'g3', t0, 1.0, x=P(CX, 1370), y=P(716, 604)); k1, k2, k3 = reveal(t, 'g3', '剪头发是把'), reveal(t, 'g3', '才是塔底'), on(t, m4); q = xfade(t, WT('g3', '而快剪店') + 0.1, 0.36)
    if VERT: label(cv, '剪头发：把客人请进门', CX, 1172, 58, TEAL, k1 * q[0], 'sans_black'); label(cv, '办卡、烫染：才是塔底', CX, 1288, 62, GOLD, k2 * q[0], 'sans_black'); label(cv, '快剪店的卖点，恰恰是', CX, 1172, 58, WHITE, q[1], 'sans_black'); label(cv, '不办卡，不推销', CX, 1288, 80, GOLD, k3, 'sans_black')
    else: label(cv, '剪头发：', 88, 330, 60, TEAL, k1 * q[0], 'sans_black', 'l'); label(cv, '把客人请进门', 85, 415, 68, WHITE, k1 * q[0], 'sans_black', 'l'); label(cv, '办卡、烫染：', 88, 560, 60, GOLD, k2 * q[0], 'sans_black', 'l'); label(cv, '才是塔底', 85, 650, 72, WHITE, k2 * q[0], 'sans_black', 'l'); label(cv, '快剪店的卖点，恰恰是', 88, 380, 56, WHITE, q[1], 'sans_black', 'l'); label(cv, '不办卡，', 78, 510, 92, GOLD, k3, 'sans_black', 'l'); label(cv, '不推销', 78, 630, 92, GOLD, k3, 'sans_black', 'l')


def heads(cv, x, y, n, s, a, col, dx): [icon(cv, 'person', x + (i - (n - 1) / 2) * dx, y, s, col if not isinstance(col, list) else col[i], a) for i in range(n)]
def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('g4', w) - 0.1 for w in ('假如大店', '以前来一个人', '可附近', '就算换个', '抢走的')]
    if t < m1: shot(cv, t, 'bar_comb', t0, m1, gain=0.75); k = on(t, t0 + 0.15); chip(cv, '第二问', CX, P(560, 380), k, SKY, P(48, 50)); big(cv, '丢不丢得起？', CX, P(690, 520), P(124, 140), k); return
    if t < m2:
        bgshot(cv, t, 'sal_stylist', m1, m2, 0.20); a = on(t, m1, 0.2); k2 = reveal(t, 'g4', '现在门口'); k3 = ease(lin(t, WT('g4', '最先坐过来') - 0.1, WT('g4', '老客人') + 0.2)); B = [(80, 300, 1000, 700), (80, 860, 1000, 1260)] if VERT else [(130, 200, 900, 740), (1020, 200, 1790, 740)]; pc = []
        for (x0, y0, x1, y1), k, s, n, c in zip(B, (a, k2), ('大店，剪一次', '门口，新挂的快剪'), ('68', '15'), (GOLD, SKY)): card(cv, x0, y0, x1, y1, mix(c, INK, 0.87), 0.95 * k, c, r=26, w=3, glow=0.3); xm = P(x0 + 290, (x0 + x1) / 2); label(cv, s, xm, y0 + P(100, 90), P(50, 54), WHITE, k, 'sans_black'); num(cv, xm, y0 + P(240, 230), n, '元', k, P(150, 170)); pc.append((P(x0 + 740, (x0 + x1) / 2), P((y0 + y1) / 2 + 10, y1 - 110)))
        for i in range(3): u = ease(clamp(k3 * 2 - i * 0.5)); p, q = pc; ox = (i - 1) * P(84, 96); X, Y = p[0] + (q[0] - p[0]) * u + ox, p[1] + (q[1] - p[1]) * u - P(0, 60) * math.sin(u * math.pi); g = _e.GMASK; _e.GMASK = None; icon(cv, 'person', X, Y, P(110, 120), mix(GOLD_HI, WHITE, u), a); _e.GMASK = g
        label(cv, '假设的例子', P(980, 1770), P(1310, 790), 28, MUTE, a, 'sans_bold', 'r'); return
    if t < m3:
        deep(cv, t); a = on(t, m2, 0.2); k = reveal(t, 'g4', '现在要来'); y1, y2 = P((500, 900), (300, 600)); xl = P(CX, 560)
        label(cv, '以前', P(CX, 330), P(y1 - 130, y1), P(52, 56), MUTE, a, 'sans_black'); icon(cv, 'person', P(330, 640), y1, P(170, 170), GOLD, a); num(cv, P(690, 1200), y1, '68', '元', a, P(150, 150)); label(cv, '现在', P(CX, 330), P(y2 - 130, y2), P(52, 56), MUTE, k, 'sans_black'); heads(cv, P(330, 640), y2, 5, P(100, 104), k, [SKY, SKY, SKY, SKY, mix(SKY, INK, 0.55)], P(82, 88)); num(cv, P(800, 1240), y2, '15×4.5', '元', k, P(98, 130)); L = layer(); line(L, (P(110, 260), P(710, 450)), (P(970, 1660), P(710, 450)), 3); stroke_layer(cv, L, LINE, a); label(cv, '要来四五个人，才收得回来', CX, P(1140, 780), P(62, 64), GOLD, on(t, WT('g4', '四五个') - 0.1), 'sans_black'); return
    if not VERT and t >= m5: bgshot(cv, t, 'bar_face', m5, t1, 0.22); panel(cv, 'bar_face', t, 1200, 130, 1770, 850, 1.0, m5, t1, LINE, c=(0.5, 0.40)); caption(cv, 'bar_face', 1.0); low(cv, t, m5 + 0.15, '抢走的是自己的客人', '很可能', size=P(76, 96)); return
    cut(cv, t, [(m3, 'nj_street', dict(off=2.0)), (WT('g4', '头发也不会') - 0.1, 'sal_comb', {}), (m4, 'qb_hk', dict(z=(1.02, 1.10))), (m5, 'bar_face', {})], t1); low(cv, t, m3 + 0.1, '附近，就这么多人', te=WT('g4', '头发也不会') - 0.1); low(cv, t, WT('g4', '头发也不会') + 0.05, '头发不会长得更快', te=m4, size=P(82, 104)); low(cv, t, m4 + 0.1, '另开一家快剪？', '换个招牌，在附近', te=m5); low(cv, t, m5 + 0.15, '抢走的是自己的客人', '很可能', size=P(76, 96))


def s_g5(cv, t, t0, t1):
    m1, m2, m3 = WT('g5', '师傅先') - 0.1, WT('g5', '充过卡') - 0.1, WT('g5', '门口剪') - 0.1
    if t < m3:
        cut(cv, t, [(t0, 'bar_sc', dict(gain=0.75)), (m1, 'sal_iron', {}), (m2, 'card_pay', {})], m3)
        if t < m1: k = on(t, t0 + 0.15); chip(cv, '第三问', CX, P(560, 380), k, TEAL, P(48, 50)); big(cv, '谁会反对？', CX, P(690, 520), P(140, 156), k)
        low(cv, t, m1 + 0.05, '提成，就少了', '师傅：办卡和烫染少了', te=m2); low(cv, t, m2 + 0.1, '充过卡的老客人'); return
    bgshot(cv, t, 'bar_comb', m3, t1, 0.20); a = on(t, m3, 0.2); w, h = P(840, 800), P(500, 470); x, y = CX, P(600, 390); L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=34); fill(cv, L, (0.46, 0.15, 0.22), a); L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=False, w=4, r=34); stroke_layer(cv, L, (0.93, 0.72, 0.50), a, glow=0.3); label(cv, '会员储值卡', x - w / 2 + 60 - 18, y - h / 2 + 80, 54, GOLD_HI, a, 'sans_black', 'l'); label(cv, '自绘示意', x + w / 2 - 40, y - h / 2 + 80, 26, (0.86, 0.72, 0.66), a, 'sans_med', 'r'); k = reveal(t, 'g5', '我卡里'); label(cv, '剪一次，扣', x - w / 2 + 60 - 17, y + 40, 48, WHITE, a * k, 'sans_bold', 'l'); num(cv, x + w / 2 - 60, y + P(90, 80), '68', '元', a * k, P(170, 170), anchor='r')
    label(cv, '门口剪一次，才 15 元', CX, P(950, 706), P(64, 60), SKY, a, 'sans_black'); label(cv, '凭什么还扣我 68？', CX, P(1080, 810), P(84, 80), WHITE, reveal(t, 'g5', '凭什么'), 'sans_black')


def s_g6(cv, t, t0, t1):
    m1, m2, m3 = WT('g6', '这就是反向') - 0.1, WT('g6', '小店不用') - 0.1, WT('g6', '小店只要') - 0.1
    if t < m1: shot(cv, t, 'sal_stylist', t0, m1, off=4.5); low(cv, t, t0 + 0.2, '不是没看见', te=WT('g6', '是看见') - 0.05); low(cv, t, WT('g6', '是看见') + 0.02, '看见了，也很难跟'); return
    if t < m2: deep(cv, t); k = on(t, m1, 0.25); big(cv, '反向定位', CX, P(680, 460), P(200, 240), k, GOLD, GOLDG); return
    if t < m3: cut(cv, t, [(m2, 'bar_clip', {}), (WT('g6', '想烫染') - 0.1, 'sal_dry', dict(off=5.0))], m3); low(cv, t, m2 + 0.1, '小店，不用样样强', te=WT('g6', '想烫染') - 0.1); low(cv, t, WT('g6', '想烫染') + 0.05, '照样会去大店', '想烫染、做造型的人'); return
    tbg(cv, t); a = on(t, m3, 0.25); tower(cv, t, 'g6', t0, 1.0); k1, k2 = reveal(t, 'g6', '客人喜欢'), reveal(t, 'g6', '而大店'); xl, xr = P((280, 800), (260, 1670))
    if VERT: label(cv, '只做好一样', CX, 262, 56, WHITE, a, 'sans_black'); label(cv, '客人喜欢', xl, 370, 66, SKY, k1, 'sans_black'); label(cv, '大店会心疼', xr, 370, 66, GOLD, k2, 'sans_black')
    else: label(cv, '小店，只要做好一样', CX, 160, 60, WHITE, a, 'sans_black'); label(cv, '客人', xl, 500, 80, SKY, k1, 'sans_black'); label(cv, '喜欢', xl, 610, 80, SKY, k1, 'sans_black'); label(cv, '大店', xr, 500, 80, GOLD, k2, 'sans_black'); label(cv, '会心疼', xr, 610, 80, GOLD, k2, 'sans_black')


def s_g7(cv, t, t0, t1):
    m0, m1 = WT('g7', '因为隔壁') - 0.1, WT('g7', '快剪店和') - 0.1
    if t < m0: cut(cv, t, [(t0, 'cn_gd', dict(z=(1.10, 1.02))), (WT('g7', '却挡不住') - 0.1, 'qb_10', dict(z=(1.02, 1.12)))], m0); low(cv, t, t0 + 0.2, '挡得住对面的大店', te=WT('g7', '却挡不住') - 0.1); low(cv, t, WT('g7', '却挡不住') + 0.05, '挡不住隔壁的快剪', size=P(82, 104)); return
    if t < m1:
        tbg(cv, t); a = on(t, m0, 0.25); tower(cv, t, 'g7', t0, 1.0, y=P(760, 560), s=P(1080, 1080), zoom=(1.0, 1.0)); q = xfade(t, WT('g7', '有媒体') + 0.1, 0.36); y = P(300, 140); label(cv, '桌子也是空的，不心疼' if VERT else '隔壁新来的，桌子也是空的，一点都不心疼', CX, y, P(66, 58), WHITE, a * q[0], 'sans_black'); k = on(t, WT('g7', '三万两千') - 0.2)
        num(cv, CX, P(1080, 800), '3.2 万', '家', q[1] * k, P(150, 120), pre='超过'); label(cv, '全国快剪连锁店 · 据媒体报道', CX, P(1216, 896), P(40, 34), MUTE, q[1], 'sans_bold'); return
    bgshot(cv, t, 'bar_tools', m1, t1, 0.24); a = on(t, m1, 0.2)
    for i, (s, w_, ic) in enumerate((('手艺', '手艺', 'content_cut'), ('位置', '位置', 'storefront'), ('成本', '成本', 'payments'))): k = reveal(t, 'g7', w_); x, y = P((CX, 470 + i * 270), (450 + i * 510, 470)); card(cv, x - P(330, 200), y - P(110, 190), x + P(330, 200), y + P(110, 190), mix(TEAL, INK, 0.90 - 0.04 * k), 0.95 * a, mix(MUTE, TEAL, k), r=26, w=3, glow=0.3 * k); icon(cv, ic, x - P(170, 0), y - P(0, 60), P(110, 130), WHITE, k); label(cv, s, x + P(80, 0), y + P(0, 90), P(84, 76), WHITE, k, 'sans_black')


def s_g8(cv, t, t0, t1):
    m1, m2, m3 = WT('g8', '你要是也想') - 0.1, WT('g8', '先看一看') - 0.1, WT('g8', '从那里') - 0.1
    if t < m2: cut(cv, t, [(t0, 'cn_sz', dict(z=(1.14, 1.04))), (m1, 'st_night', {}), (WT('g8', '光想着') - 0.1, 'coins', dict(off=4.0))], m2); low(cv, t, m1 + 0.1, '想在大店对面开店？', te=WT('g8', '光想着') - 0.1, size=P(76, 96)); low(cv, t, WT('g8', '光想着') + 0.05, '只比它便宜，不够'); return
    if t < m3:
        bgshot(cv, t, 'st_night', m2, m3, 0.18); a = on(t, m2, 0.2); k1, k2 = reveal(t, 'g8', '它最赚钱'), reveal(t, 'g8', '很多客人'); twobox(cv, a, k1, k2, ('它最赚钱的', '那一块'), ('很多客人', '讨厌的那一块'), op='＝', c1=GOLD, c2=RED, size=P(80, 86), hh=P(330, 380)); label(cv, '是不是同一块？', CX, P(1220, 740), P(76, 80), WHITE, k2, 'sans_black'); return
    shot(cv, t, 'cn_zs', m3, t1, z=(1.03, 1.12)); low(cv, t, m3 + 0.1, '从那里下手', te=WT('g8', '它看见了') - 0.05); low(cv, t, WT('g8', '它看见了') + 0.02, '看见了，也不好跟', grad=GOLDG, col=GOLD, size=P(86, 106))
