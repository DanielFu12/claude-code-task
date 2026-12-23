# 第 15 期分镜 · 06 会过期 + 07 清单 + 08 答案
def s_f1(cv, t, t0, t1):
    deep(cv, t); a = on(t, t0, 0.3); big(cv, '反向定位，有保质期', CX, P(400, 250), P(96, 112), a); k = reveal(t, 'f1', '有三种')
    for i in range(3): x, y = P((CX, 640 + i * 230), (420 + i * 540, 560)); card(cv, x - P(400, 220), y - P(90, 130), x + P(400, 220), y + P(90, 130), mix(LINE, INK, 0.86), 0.95 * a, LINE, r=26, w=3); icon(cv, 'hourglass_empty', x - P(250, 0), y - P(0, 34), P(100, 110), GOLD, a * ease(clamp(k * 3 - i))); label(cv, '第%s种' % '一二三'[i], x + P(60, 0), y + P(0, 78), P(64, 52), WHITE, a * ease(clamp(k * 3 - i)), 'sans_black')


def way(cv, t, a, i, s): chip(cv, '第%s种过期' % '一二三'[i], P(CX, 110), P(256, 250), a, GOLD, P(42, 46), anchor=P('c', 'l')); label(cv, s, P(CX, 110 - 24), P(362, 370), P(62, 62), WHITE, a, 'sans_black', P('c', 'l'))


def s_f2(cv, t, t0, t1):
    m1, m2, m3 = WT('f2', '二零一五年') - 0.1, WT('f2', '老牌券商') - 0.1, WT('f2', '到二零一九') - 0.1
    if t < m1: shot(cv, t, 'jenga', t0, m1, off=9.0, z=(1.04, 1.12)); low(cv, t, t0 + 0.2, '那块积木，变小了', '第一种过期'); return
    cut(cv, t, [(m1, 'sk_hand', {}), (WT('f2', '买卖股票') - 0.1, 'ph_blue', {}), (m2, 'sch_nassau', dict(z=(1.02, 1.12))), (m3, 'sk_tab', {})], t1); low(cv, t, m1 + 0.2, '罗宾汉', '2015 年 · 美国炒股应用', te=WT('f2', '买卖股票') - 0.1); low(cv, t, WT('f2', '买卖股票') + 0.05, '买卖股票，不收佣金', te=m2, size=P(76, 96)); low(cv, t, m2 + 0.2, '嘉信：没马上跟', '老牌券商', te=m3); k = on(t, WT('f2', '还要交') - 0.1); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(860, 1020), y + 100, 0.55 * k); label(cv, '2019 年，在嘉信网上买卖一次', P(56, 96) - 13, y - P(116, 128), P(40, 42), GOLD, on(t, m3 + 0.2), 'sans_bold', 'l'); num(cv, P(56, 96), y, '4.95', '美元', k, P(170, 190), P(72, 80), anchor='l')


def s_f3(cv, t, t0, t1):
    m1, m2 = WT('f3', '几个小时') - 0.1, WT('f3', '罗宾汉最') - 0.1
    if t < m1:
        tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'f3', t0, 1.0, x=P(CX, 1370), y=P(716, 604)); k1, k2, k3 = reveal(t, 'f3', '利息'), on(t, WT('f3', '百分之四') - 0.2), on(t, WT('f3', '降到零') - 0.15); q = xfade(t, WT('f3', '二零一九年十月') + 0.1, 0.36)
        if VERT: label(cv, '嘉信赚钱，主要靠利息和管理费', CX, 1172, 54, WHITE, a * k1 * q[0], 'sans_black'); label(cv, '佣金，不到收入的 4%', CX, 1288, 66, GOLD, k2 * q[0], 'sans_black'); label(cv, '2019 年 10 月，嘉信宣布', CX, 1172, 54, WHITE, q[1], 'sans_black'); label(cv, '佣金，降到 0', CX, 1288, 92, GOLD, k3, 'sans_black')
        else: label(cv, '嘉信赚钱，主要靠', 90, 330, 56, WHITE, k1 * q[0], 'sans_black', 'l'); label(cv, '利息和资产管理费', 88, 416, 64, WHITE, k1 * q[0], 'sans_black', 'l'); label(cv, '佣金，不到', 88, 570, 64, GOLD, k2 * q[0], 'sans_black', 'l'); label(cv, '总收入的 4%', 82, 670, 82, GOLD, k2 * q[0], 'sans_black', 'l'); label(cv, '2019 年 10 月，嘉信宣布', 90, 400, 54, WHITE, q[1], 'sans_black', 'l'); label(cv, '佣金，降到 0', 78, 530, 104, GOLD, k3, 'sans_black', 'l')
        return
    cut(cv, t, [(m1, 'sk_board', {}), (m2, 'ph_night', {})], t1); low(cv, t, m1 + 0.1, '另一家，也降到 0', '几个小时后', te=m2); low(cv, t, WT('f3', '转眼') - 0.1, '转眼，不稀奇了', '最响亮的卖点')


def s_f4(cv, t, t0, t1):
    m1, m2 = WT('f4', '满街的') - 0.1, WT('f4', '所以，趁') - 0.1
    if t < m2: cut(cv, t, [(t0, 'shibuya', dict(off=1.0)), (m1, 'cn_gd', dict(z=(1.03, 1.12))), (WT('f4', '却挡不住') - 0.1, 'qb_just', dict(z=(1.03, 1.12)))], m2); low(cv, t, t0 + 0.2, '一样的新人，越来越多', '第二种过期', te=m1, size=P(74, 94)); low(cv, t, m1 + 0.4, '挡得住老巨头', te=WT('f4', '却挡不住') - 0.1); low(cv, t, WT('f4', '却挡不住') + 0.05, '挡不住彼此'); return
    tbg(cv, t); a = on(t, m2, 0.25); tower(cv, t, 'f4', t0, 1.0, y=P(780, 540), top=P(430, 246)); label(cv, '趁大公司没还手', CX, P(272, 120), P(60, 56), WHITE, a, 'sans_black'); k = reveal(t, 'f4', '攒下别的'); label(cv, '攒下别的本事', CX, P(376, 200), P(76, 70), GOLD, k, 'sans_black')


def s_f5(cv, t, t0, t1):
    m1, m2, m3 = WT('f5', '网飞后来') - 0.1, WT('f5', '二零零七年') - 0.1, WT('f5', '可它的') - 0.1
    cut(cv, t, [(t0, 'jenga', dict(off=3.0, z=(1.10, 1.02))), (m1, 'city_night_v' if VERT else 'city_aerial', {}), (m2, 'remote', {}), (m3, 'mail_man', dict(off=5.0))], t1); low(cv, t, t0 + 0.2, '你，也长成了高塔', '第三种过期', te=m1); low(cv, t, m1 + 0.2, '网飞，坐到了那个位子', '后来', te=m2, size=P(74, 94)); low(cv, t, m2 + 0.1, '开始做在线看片', '2007 年', te=m3); low(cv, t, m3 + 0.1, '老本行：寄影碟')


def s_f6(cv, t, t0, t1):
    m1, m2 = WT('f6', '我最怕') - 0.1, WT('f6', '大多数') - 0.1
    if t < m1: shot(cv, t, 'rh_10', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '里德·哈斯廷斯', '2011 年 · 网飞 CEO 写信给用户'); return
    shot(cv, t, 'rh_10', t0, t1, z=(1.02, 1.12), gain=0.34, cap=False); a = on(t, m1)
    q = xfade(t, m2 + 0.1, 0.36); Q = lambda zh, en, hl, k, ts, s: quote(cv, P(56, 300), P(400, 190), P(1024, 1640), zh, en, '哈斯廷斯致用户的信，2011 年 9 月（意译）', k, t, ts, size=s, esize=P(40, 46), hl=hl)
    if q[0] > 0.003: Q(['“我最怕的，', '是网飞跨不过', '从影碟到在线的这一步。”'], [], (2,), a * q[0], m1, P(76, 88))
    if q[1] > 0.003: Q(['“擅长做某件事的公司，', '大多没能做好', '人们想要的新东西，', '因为害怕伤到原来的生意。”'], ['“…because they are afraid to hurt', 'their initial business.”'], (3,), q[1], m2 - 0.1, P(66, 74))


def s_f7(cv, t, t0, t1):
    m1, m2, m3 = WT('f7', '一个季度') - 0.1, WT('f7', '这个数字') - 0.1, WT('f7', '这一步走') - 0.1
    if t < m1:
        bgshot(cv, t, 'couple_tv', t0, m1, 0.24); a = on(t, t0, 0.3); q = ease(lin(t, WT('f7', '涨到十六') - 0.1, WT('f7', '涨到十六') + 0.5)); y = P(700, 460); fr = xfade(t, WT('f7', '两样都要') - 0.05, 0.3); k = on(t, WT('f7', '月费从') - 0.1); label(cv, '影碟、在线，分开收费', CX, y - P(270, 250), P(66, 66), WHITE, a * fr[0], 'sans_black'); label(cv, '影碟 ＋ 在线，两样都要', CX, y - P(220, 220), P(58, 62), WHITE, fr[1], 'sans_black')
        for i, (u, ic) in enumerate((('影碟', 'album'), ('在线', 'smart_display'))): sx = P(150, 190) * (-1 + 2 * i) + P(90, 130) * ease(lin(t, WT('f7', '分开收费') - 0.2, WT('f7', '分开收费') + 0.5)) * (-1 + 2 * i); card(cv, CX + sx - P(140, 180), y - 140, CX + sx + P(140, 180), y + 160, mix(BBB if i == 0 else NFR, INK, 0.86), 0.95 * a * fr[0], BBB if i == 0 else NFR, r=26, w=4, glow=0.3); icon(cv, ic, CX + sx, y - 40, 120, WHITE, a * fr[0]); label(cv, u, CX + sx, y + 90, 60, WHITE, a * fr[0], 'sans_black')
        num(cv, P(290, 640), y, '10', '美元', k, P(150, 190), P(60, 70), ((0.86, 0.88, 0.92), (0.62, 0.66, 0.74)), WHITE); garrow(cv, (P(500, 900), y), (P(585, 1010), y), q, k, RED, 7, 24); num(cv, P(795, 1290), y, '16', '美元', q, P(190, 230), P(70, 80), REDG, RED); label(cv, '每月（精确为 9.99 → 15.98 美元）', CX, y + P(210, 210), P(38, 38), MUTE, k, 'sans_bold'); return
    if t < m3:
        cut(cv, t, [(m1, 'remote', dict(off=6.0, gain=0.42, cap=False)), (m2, 'sk_fall', dict(gain=0.62))], m3); y = P(660, 460)
        if t < m2: k = on(t, WT('f7', '美国用户') - 0.1); label(cv, '一个季度，美国用户', CX, y - P(180, 200), P(58, 64), WHITE, on(t, m1 + 0.1), 'sans_black'); num(cv, CX, y, '−80', '万', k, P(230, 280), None, REDG, RED)
        else: k = on(t, WT('f7', '跌了') - 0.1); label(cv, '公布第二天，股价', CX, y - P(180, 200), P(58, 64), WHITE, on(t, m2 + 0.1), 'sans_black'); num(cv, CX, y, '−35', '%', k, P(230, 280), None, REDG, RED)
        return
    shot(cv, t, 'rh_15', m3, t1, z=(1.02, 1.08), gain=1.0 if t < WT('f7', '哈斯廷斯自己') - 0.1 else 0.40, cap=t < WT('f7', '哈斯廷斯自己') - 0.1); m4 = WT('f7', '哈斯廷斯自己') - 0.1; low(cv, t, m3 + 0.1, '走得并不漂亮', te=m4)
    if t >= m4: quote(cv, P(90, 420), P(620, 320), P(990, 1500), ['“我搞砸了。”'], ['“I messed up.”'], '哈斯廷斯，2011 年 9 月', on(t, m4, 0.25), t, m4, size=P(110, 120), esize=P(60, 66), hl=(0,))


def s_f8(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('f8', w) - 0.1 for w in ('二零二三年', '它从自己', '百视达没能', '开头说的')]
    if t < m2: cut(cv, t, [(t0, 'couple_tv', dict(off=2.6, z=(1.02, 1.08))), (m1, 'nf_ad', dict(z=(1.12, 1.02)))], m2); low(cv, t, t0 + 0.2, '方向，没有变', te=m1); low(cv, t, m1 + 0.1, '寄出最后一张影碟', '2023 年 9 月', size=P(80, 98)); return
    if t < m4:
        tbg(cv, t); a = on(t, m2, 0.25); tower(cv, t, 'f8', t0, 1.0, x=P(CX, 1370), y=P(716, 604)); q = xfade(t, m3 + 0.1, 0.36); k = reveal(t, 'f8', '最早的'); k2 = reveal(t, 'f8', '网飞对自己')
        if VERT: label(cv, '从自己的塔里', CX, 1172, 58, WHITE, a * q[0], 'sans_black'); label(cv, '抽掉最早的那一块', CX, 1288, 72, GOLD, a * k * q[0], 'sans_black'); label(cv, '百视达没能做到底', CX, 1172, 58, WHITE, q[1], 'sans_black'); label(cv, '网飞，做到底了', CX, 1288, 76, GOLD, k2, 'sans_black')
        else: label(cv, '从自己的塔里', 88, 420, 62, WHITE, a * q[0], 'sans_black', 'l'); label(cv, '抽掉最早的', 82, 540, 84, GOLD, k * q[0], 'sans_black', 'l'); label(cv, '那一块', 82, 645, 84, GOLD, k * q[0], 'sans_black', 'l'); label(cv, '百视达没能做到底', 88, 430, 62, WHITE, q[1], 'sans_black', 'l'); label(cv, '网飞，做到底了', 82, 560, 84, GOLD, k2, 'sans_black', 'l')
        return
    shot(cv, t, 'nf_stream', m4, t1, z=(1.06, 1.14)); k = on(t, m4 + 0.2); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(860, 1000), y + 100, 0.55 * k); label(cv, '付费会员，靠的是在线看片', P(56, 96) - 13, y - P(116, 128), P(40, 42), GOLD, on(t, WT('f8', '靠的就是') - 0.1), 'sans_bold', 'l'); num(cv, P(56, 96), y, '3.25', '亿', k, P(180, 200), anchor='l', pre='超过')


# ───────────────── 07 验证清单（v1–v6 同一张） ─────────────────
def s_v1(cv, t, t0, t1):
    m1 = WT('v1', '先别急') - 0.1; m2 = WT('v1', '照这张') - 0.1
    if t < m2: cut(cv, t, [(t0, 'mt_screen', dict(off=4.0)), (m1, 'think', dict(off=2.0))], m2); low(cv, t, WT('v1', '我们的模式') - 0.1, '“巨头学不了”', '“我们的模式很新”', te=m1); low(cv, t, m1 + 0.1, '先别急着信'); return
    deep(cv, t); a = on(t, m2, 0.3); IT = [('客户真的觉得更好吗？', None, 'v2', '客户是不是', None, WHITE), ('要抽掉它的哪一块？', '一块都不用抽，很快就会来', 'v3', '大公司想学', '要是一块', GOLD), ('丢掉的，占多少？', '换回来的，补不补得上？', 'v4', '丢掉的', '换回来的', SKY), ('谁的收入会变少？', '他说话，管不管用？', 'v5', '谁的收入', '他说话', TEAL)]
    RK = [('那一块，越来越小', '舍不得的那一块'), ('一样的新人，越来越多', '做法相同'), ('自己，也长成了高塔', '这家新公司')]; kr = reveal(t, 'v6', '三个风险')
    if VERT: B = [(60, 236, 1020, 356)] + [(60, 376 + i * 186, 1020, 546 + i * 186) for i in range(3)]; RB = [(60, 1010 + i * 118, 1020, 1112 + i * 118) for i in range(3)]
    else: B = [(110, 160, 1070, 290)] + [(110, 312 + i * 192, 1070, 486 + i * 192) for i in range(3)]; RB = [(1130, 312 + i * 192, 1810, 486 + i * 192) for i in range(3)]
    for i, ((s1, s2, lid, w, w2, c), (x0, y0, x1, y1)) in enumerate(zip(IT, B)):
        k = reveal(t, lid, w); col = mix(LINE, c, k); card(cv, x0, y0, x1, y1, mix(col, INK, 0.86), 0.95 * a, col, r=20, w=3, glow=0.4 * k); yc = (y0 + y1) / 2; L = layer(); circle(L, (x0 + 66, yc), 38, fill=True); fill(cv, L, col, a)
        label(cv, str(i) if i else '前', x0 + 66, yc - 1, 46 if i else 40, INK, a, 'sans_black', shadow=0); sz = P(56, 56); label(cv, s1, x0 + 130 - 20, yc if not s2 else y0 + P(58, 60), sz, WHITE, a * k, 'sans_black', 'l')
        if s2: label(cv, s2, x0 + 130 - 14, y0 + P(124, 128), P(42, 42), mix(c, WHITE, 0.5), a * reveal(t, lid, w2), 'sans_black', 'l')
    if not VERT: label(cv, '再看三个风险', 1130 + 8, 232, 46, RED, a * kr, 'sans_black', 'l')
    else: label(cv, '再看三个风险', 60 + 8, 966, 44, RED, a * kr, 'sans_black', 'l')
    for i, ((s, w), (x0, y0, x1, y1)) in enumerate(zip(RK, RB)): k = reveal(t, 'v6', w); col = mix(LINE, RED, k); card(cv, x0, y0, x1, y1, mix(col, INK, 0.87), 0.95 * a, col, r=20, w=3, glow=0.3 * k); yc = (y0 + y1) / 2; icon(cv, 'hourglass_empty', x0 + 62, yc, 58, col, a); label(cv, s, x0 + 116, yc, P(50, 50), WHITE, a * k, 'sans_black', 'l')


# ───────────────── 08 答案 ─────────────────
def s_z1(cv, t, t0, t1):
    tbg(cv, t); a = on(t, t0, 0.3); tower(cv, t, 'z1', t0, 1.0, top=P(338, 195)); xl, xr = P((280, 820), (690, 1240)); y = P(290, 150); k1, k2 = reveal(t, 'z1', 'Instagram'), reveal(t, 'z1', '百视达学'); label(cv, 'Instagram', xl, y, P(58, 58), SKY, k1, 'sans_black'); label(cv, '百视达', xr, y, P(62, 60), GOLD, k2, 'sans_black'); u, v = reveal(t, 'z1', '所以学得快'), reveal(t, 'z1', '塔就晃'); w = reveal(t, 'z1', '伸手拦')
    if VERT: label(cv, '加一块，学得快', xl - 10, 1262, 54, SKY, u, 'sans_black'); q = xfade(t, WT('z1', '塔里的人') + 0.1, 0.36); label(cv, '抽一下，晃一下', xr - 10, 1262, 54, GOLD, v * q[0], 'sans_black'); label(cv, '还有人伸手拦', xr - 10, 1262, 54, GOLD, w * q[1], 'sans_black')
    else: label(cv, '加一块，', 250, 500, 64, SKY, u, 'sans_black'); label(cv, '学得快', 250, 595, 64, SKY, u, 'sans_black'); label(cv, '抽一下，', 1680, 440, 60, GOLD, v, 'sans_black'); label(cv, '晃一下', 1680, 530, 60, GOLD, v, 'sans_black'); label(cv, '还有人拦', 1680, 650, 60, RED, w, 'sans_black')


def s_z2(cv, t, t0, t1):
    m1, m2 = WT('z2', '很多时候') - 0.1, WT('z2', '而是新公司') - 0.1
    if t < m2: cut(cv, t, [(t0, 'blk_mn', dict(z=(1.02, 1.10))), (m1, 'blk_front', dict(z=(1.10, 1.02)))], m2); low(cv, t, t0 + 0.2, '为什么无法反击？', '巨头明明看见了', te=m1); low(cv, t, m1 + 0.2, '不是看不懂', te=WT('z2', '也不是') - 0.05); low(cv, t, WT('z2', '也不是') + 0.02, '也不是学不会'); return
    tbg(cv, t); a = on(t, m2, 0.25); tower(cv, t, 'z2', t0, 1.0, x=P(CX, 1330), y=P(694, 536), s=P(1240, 1000)); q = xfade(t, WT('z2', '想反击') + 0.05, 0.36); k = reveal(t, 'z2', '正好是')
    if VERT: label(cv, '新公司赢得客户的地方', CX, 1172, 58, WHITE, a * q[0], 'sans_black'); label(cv, '正好是它的塔底', CX, 1288, 78, GOLD, k * q[0], 'sans_black'); label(cv, '想反击，就要', CX, 1172, 58, WHITE, q[1], 'sans_black'); label(cv, '先抽自己的积木', CX, 1288, 78, GOLD, q[1], 'sans_black')
    else: label(cv, '新公司赢得客户的地方', 90, 400, 54, WHITE, a * q[0], 'sans_black', 'l'); label(cv, '正好是', 80, 530, 88, GOLD, k * q[0], 'sans_black', 'l'); label(cv, '它的塔底', 80, 645, 88, GOLD, k * q[0], 'sans_black', 'l'); label(cv, '想反击，就要', 88, 400, 60, WHITE, q[1], 'sans_black', 'l'); label(cv, '先抽自己的', 80, 530, 88, GOLD, q[1], 'sans_black', 'l'); label(cv, '积木', 80, 645, 88, GOLD, q[1], 'sans_black', 'l')


def s_z3(cv, t, t0, t1):
    deep(cv, t); a = on(t, t0, 0.3); k1, k2, k3 = reveal(t, 'z3', '别只问'), reveal(t, 'z3', '巨头想学'), reveal(t, 'z3', '什么代价'); y = P(520, 300); fr = 1 - on(t, WT('z3', '别只问') - 0.5, 0.3); big(cv, '看一个新模式', CX, y + P(180, 170), P(130, 150), a * fr, WHITE); label(cv, '别只问：新不新', CX, y, P(70, 76), MUTE, k1, 'sans_black'); label(cv, '要问：巨头想学', CX, y + P(200, 190), P(84, 92), WHITE, k2, 'sans_black'); big(cv, '要付出什么代价？', CX, y + P(350, 350), P(120, 150), k3, GOLD, GOLDG)


def s_z4(cv, t, t0, t1):
    m = WT('z4', '真正挡住') - 0.1; tbg(cv, t); a = on(t, t0, 0.3); k0, k1, k2 = on(t, t0 + 0.1), on(t, m), reveal(t, 'z4', '那份心疼'); y = P(560, 340); label(cv, '新做法，谁都看得见', CX, y, P(70, 74), WHITE, k0, 'sans_black'); label(cv, '真正挡住巨头的', CX, y + P(180, 170), P(76, 84), WHITE, k1, 'sans_black'); big(cv, '是那份心疼', CX, y + P(350, 350), P(170, 190), k2, GOLD, GOLDG)
