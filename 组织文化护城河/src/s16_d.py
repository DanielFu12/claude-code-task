# 第 16 期分镜 · 06 看不见的东西，也会丢（f1–f6）+ 07 清单（v1–v6）+ 08 答案（z1–z4）
def s_f1(cv, t, t0, t1):
    m1, m2 = WT('f1', '丢的时候') - 0.1, WT('f1', '常见的丢法') - 0.1; k = ease(lin(t, m1 - 0.4, t1 - 0.4)); o = orch_plain(cv, t, t0, t1, 'full', 0.95 - 0.25 * k, (1.0, 1.06)); waves(cv, t, o, 1 - 0.93 * k, 1.0 - 0.6 * k, 1.1 * (1 - 0.4 * k)); under(cv, '丢的时候，也看不见', fade(t, m1, m2 - 0.02, 0.3, 0.2), PINK, P(84, 96)); under(cv, '常见的丢法，有两种', on(t, m2 + 0.08), WHITE, P(76, 88))


def s_f2(cv, t, t0, t1):
    m1, m2 = WT('f2', '一支乐团') - 0.1, WT('f2', '合奏先散') - 0.1; g = ease(lin(t, HIT['flood'] - 0.4, HIT['flood'] + 0.9)); o = orch_plain(cv, t, t0, t1, [('full', 1 - g), ('flood', g)], 1.0, (1.08, 0.97)); sy = 1 - ease(lin(t, HIT['flood'] + 0.2, HIT['scat'] + 0.3)); waves(cv, t, o, 1.0, sy, 1.15); q = seq(t, [HIT['flood'] - 0.15, WT('f2', '乐谱没变') - 0.05, m2 + 0.05], 0.34)
    for s, c, k in zip(('第一种：长得太快', '一下子来了一大批新人', '乐谱没变', '合奏，先散了'), (GOLD, WHITE, WHITE, PINK), (q[0] * on(t, t0 + 0.15), q[1], q[2], q[3])): under(cv, s, k, c, P(80, 92))


def book(cv, x, y, w, h, a, lines, col, sub='', tc=WHITE, size=60):
    card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, a, mix(col, WHITE, 0.45), r=8, w=3, glow=0.2); L = layer(); rect(L, x - w / 2 + 18, y - h / 2 + 6, x - w / 2 + 24, y + h / 2 - 6); fill(cv, L, mix(col, INK, 0.4), a); n = len(lines)
    for i, s in enumerate(lines): label(cv, s, x + 10, y + (i - (n - 1) / 2) * size * 1.4 - 30, size, tc, a, 'sans_black')
    label(cv, sub or '封面为自绘示意', x + 10, y + h / 2 - 34, 24, (0.9, 0.85, 0.8), a, 'sans_med')


def s_f3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, m10 = [WT('f3', w) - 0.1 for w in ('可二零二零年', '到了二零二一年', '这里面有', '可公司在', '还列了几条', '优秀的店经理', '企业文化建设', '那一年，它亏了', '第二年', '店开得太快')]
    if t < m1:
        bgshot(cv, t, 'hdl_tab', t0, m1, 0.30); a = on(t, t0 + 0.1); x, y = P((CX, 700), (560, 470)); book(cv, x, y, P(560, 440), P(740, 600), a, ['海底捞', '你学不会'], (0.62, 0.12, 0.10), size=P(98, 78))
        if not VERT: label(cv, '有一本书，', 1270, 390, 66, WHITE, a, 'sans_black'); big(cv, '专讲它有多难学', 1270, 500, 96, on(t, WT('f3', '海底捞你学不会') - 0.1), GOLD, GOLDG)
        return
    if t < m4:
        bgshot(cv, t, 'hdl_gr', m1, m4, 0.22); a = on(t, m1, 0.2); C_, R_ = P((26, 21), (43, 13)); dx, dy = P((36.5, 35.5), (36, 35)); x0 = CX - (C_ - 1) * dx / 2; y0 = P(500, 350); n = 544 * ease(lin(t, m1 + 0.3, HIT['h544'] + 0.5)); off = 300 * ease(lin(t, WT('f3', '年底前') - 0.1, HIT['h300'] + 0.7)); od = np.random.default_rng(7).permutation(544); rk = np.empty(544, int); rk[od] = np.arange(544); on_ = layer(); dk = layer(); r = P(11, 11)
        for i in range(544):
            r_, c = divmod(i, C_)
            if i < n: circle(dk if rk[i] < off else on_, (x0 + c * dx, y0 + r_ * dy), r, fill=True)
        fill(cv, dk, (0.30, 0.20, 0.20), a); fill(cv, on_, GOLD, a); q = xfade(t, m2 + 0.05); yt = P(390, 230); num(cv, CX, yt, '%d' % round(n), '家店', a * q[0], P(140, 130), pre='2020 年新开'); num(cv, CX, yt, '%d' % (10 * round(off / 10)), '家左右', q[1] * on(t, WT('f3', '年底前') - 0.1), P(140, 130), pre='要关停', grad=REDG, col=PINK)
        label(cv, '也有疫情的影响', CX, P(1286, 842), P(48, 48), WHITE, on(t, m3), 'sans_black'); source(cv, '资料：界面新闻、中新网，2021 年 11 月；图为数量示意', a, P(1362, 896)); return
    if t < m8:
        bgshot(cv, t, 'hdl_dsh', m4, m8, 0.22); a = on(t, m4, 0.2); x0, x1 = P((70, 1010), (300, 1620)); y0, y1 = P((340, 1250), (190, 850)); card(cv, x0, y0, x1, y1, (0.94, 0.93, 0.90), a, None, r=10); xc = (x0 + x1) / 2; label(cv, '海底捞公开信（摘录大意）', xc, y0 + P(84, 72), P(44, 42), (0.55, 0.12, 0.10), a, 'sans_black', shadow=0); label(cv, '主要原因：', xc, y0 + P(210, 178), P(50, 50), INKD, on(t, WT('f3', '把主要原因') - 0.1), 'sans_bold', shadow=0); big(cv, '自己扩张太快', xc, y0 + P(320, 278), P(104, 104), on(t, WT('f3', '归结为') - 0.1), (0.70, 0.12, 0.10), None, glow=0)
        for i, (s, ts) in enumerate((('优秀的店经理不够', m6), ('企业文化建设不足', m7))): k = on(t, ts); yy = y0 + P(530, 432) + i * P(150, 118); L = layer(); circle(L, (xc - P(330, 330), yy), 13, fill=True); fill(cv, L, (0.70, 0.12, 0.10), k); label(cv, s, xc - P(296, 296), yy, P(70, 68), INKD, k, 'sans_black', 'l', shadow=0)
        source(cv, '资料：海底捞 2021 年 11 月公开信，界面新闻、中新网转载', a, P(1338, 896)); return
    if t < m10: shot(cv, t, P('hdl_sz', 'hdl_dsh'), m8, m10, z=(1.02, 1.1), gain=P(0.9, 0.62)); k = on(t, m8 + 0.05); q = xfade(t, m9 + 0.05); y = P(1180, 720); _shade(cv, P(30, 60), y - 160, P(900, 1000), y + 100, 0.5 * k); label(cv, '2021 年 · 亏损', P(56, 96) - 13, y - P(124, 140), P(42, 44), GOLD, k * q[0], 'sans_bold', 'l'); num(cv, P(56, 96), y, '41.6', '亿元', k * q[0], P(180, 200), anchor='l', grad=REDG, col=PINK); lower(cv, q[1], '重新赚钱', '2022 年', size=P(100, 124)); return
    shot(cv, t, 'hdl_gr', m10, t1, z=(1.03, 1.1), gain=0.55); y = P(620, 420); big(cv, '连海底捞，都来不及', CX, y, P(100, 128), on(t, WT('f3', '连海底捞') - 0.1), WHITE); big(cv, '学会海底捞', CX, y + P(160, 180), P(148, 176), on(t, HIT['hh'] - 0.2), GOLD, GOLDG)


def s_f4(cv, t, t0, t1):
    m1, m2, m3 = [WT('f4', w) - 0.1 for w in ('二零一零年', '社长丰田章男', '我们追求')]
    if t < m2: cut(cv, t, [(t0, 'toy_moto', dict(z=(1.04, 1.1))), (m1, 'toy_hq', dict(z=(1.02, 1.1)))], m2); low(cv, t, t0 + 0.1, '连丰田，也丢过', te=m1, size=P(100, 120)); low(cv, t, m1 + 0.1, '召回几百万辆车', '2010 年 · 安全问题', size=P(96, 114), col=PINK); return
    if t < m3: bgshot(cv, t, 'toy_hq', m2, m3, 0.24); a = on(t, m2, 0.3); y = P(620, 400); big(cv, '丰田章男', CX, y, P(150, 176), a, WHITE); label(cv, '丰田社长，在美国国会', CX, y + P(150, 160), P(56, 60), GOLD, on(t, WT('f4', '在美国国会') - 0.1), 'sans_bold'); return
    shot(cv, t, 'toy_hq', m3, t1, gain=0.30, cap=False); quote(cv, P(60, 300), P(420, 230), P(1020, 1650), P(['“我们追求增长的速度，', '超过了我们培养', '人和组织的速度。”'], ['“我们追求增长的速度，', '超过了我们培养人和组织的速度。”']), P(['“We pursued growth over the', 'speed at which we were able to', 'develop our people and our', 'organization.”'], ['“We pursued growth over the speed at which we were able', 'to develop our people and our organization.”']), '丰田章男，美国国会证词，2010 年 2 月 24 日', on(t, m3, 0.3), t, m3, size=P(74, 80), esize=P(46, 52), hl=(P(2, 1),))


def s_f5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('f5', w) - 0.1 for w in ('二零二二年', '别的航空公司', '西南航空却', '原因之一', '排不过来')]
    if t < m1: line3(cv, t, 'f5'); q = seq(t, [WT('f5', '绳子还挂着') - 0.05, WT('f5', '可有人拉了') - 0.0, WT('f5', '却没人') - 0.05], 0.3); [tops(cv, s, k, c, P(84, 74)) for s, c, k in zip(('第二种', '绳子还挂着', '有人拉了', '没人赶过来'), (GOLD, WHITE, WHITE, PINK), (q[0] * on(t, t0 + 0.1), q[1], q[2], q[3]))]; return
    if t < m3: cut(cv, t, [(m1, 'snow', {}), (m2, 'ap1', dict(off=10))], m3); low(cv, t, m1 + 0.1, '一场冬季风暴', '2022 年圣诞节前后', te=m2, size=P(96, 114)); low(cv, t, m2 + 0.05, '别的公司，很快恢复了', size=P(76, 94)); return
    if t < m4: shot(cv, t, 'sw_gag', m3, m4, z=(1.04, 1.12), gain=0.5); k = on(t, m3 + 0.05); n = 16900 * ease(lin(t, m3 + 0.3, HIT['c169'] + 0.6)); y = P(1180, 720); label(cv, '西南航空，取消航班', P(56, 96) - 13, y - P(124, 140), P(42, 44), GOLD, k, 'sans_bold', 'l'); num(cv, P(56, 96), y, '{:,}'.format(int(round(n / 100) * 100)), '趟', k, P(180, 210), anchor='l', grad=REDG, col=PINK); return
    shot(cv, t, 'typing_phone' if False else 'office_night', m4, t1, gain=0.9); low(cv, t, m4 + 0.05, '排班软件，太旧了', '原因之一', te=m5, size=P(90, 108)); low(cv, t, m5 + 0.05, '排不过来了', size=P(104, 124), col=PINK)


def s_f6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('f6', w) - 0.1 for w in ('后来，在', '我们搞砸了', '这家公司', '可光有人', '还要有人听')]
    m2 = WT('f6', '承认') - 0.12      # 原话只有一秒，画面提前到“承认”两个字
    if t < m2: cut(cv, t, [(t0, 'sw_equip', dict(z=(1.03, 1.1))), (m1, 'sen_bld', dict(z=(1.02, 1.08))), (WT('f6', '西南航空的首席') - 0.1, 'sen_com', dict(z=(1.02, 1.1)))], m2); low(cv, t, t0 + 0.1, '工会：提醒了很多年', te=m1, size=P(84, 104)); low(cv, t, m1 + 0.1, '美国参议院听证会', '2023 年 2 月', size=P(84, 104)); return
    if t < m3: shot(cv, t, 'sen_com', m2, m3, z=(1.10, 1.14), gain=0.30, cap=False); quote(cv, P(90, 420), P(480, 340), P(990, 1590), ['“我们搞砸了。”'], P(['“Let me be clear:', 'we messed up.”'], ['“Let me be clear: we messed up.”']), '西南航空首席运营官，参议院听证会，2023 年', on(t, m2, 0.2), t, m2 - 0.25, size=P(104, 112), esize=P(56, 60), hl=(0,)); return
    if t < m4: shot(cv, t, 'sw_85', m3, m4, z=(1.08, 1.14)); low(cv, t, m3 + 0.1, '不怕说真话', '当年靠的，就是', size=P(104, 124), grad=GOLDG, col=GOLD); return
    deep(cv, t); y = P(640, 430); big(cv, '光有人说，还不够', CX, y, P(108, 130), on(t, m4 + 0.05), WHITE); big(cv, '还要有人听', CX, y + P(180, 190), P(150, 180), on(t, HIT['hear'] - 0.15), GOLD, GOLDG); g = on(t, HIT['hear'] - 0.1, 0.6); band(cv, t, P(60, 260), P(1020, 1660), P(1080, 810), P(80, 40), on(t, m4 + 0.05), g, 3, GOLD, 4)


# ───────────────── 07 清单 ─────────────────
def s_v1(cv, t, t0, t1):
    """v1–v6 同一张清单：先亮空框，再逐条填"""
    mv = tl.T('v6') - 0.3
    if t >= mv:
        m = [WT('v6', w) - 0.1 for w in ('但可以找', '员工走得', '主管是', '再看看')]; bgshot(cv, t, 'penny', mv, t1, 0.24); a = on(t, mv + 0.05, 0.25); title(cv, '财报里不会直接写，找线索', a, WHITE, P(360, 200), P(66, 72)); rows3(cv, t, (('directions_walk', P('员工走得多不多？', '员工走得多不多？'), m[1], SKY), ('school', P('主管：自己培养，还是外请？', '主管：自己培养，还是外面请？'), m[2], TEAL), ('trending_down', P('难的那几年，怎么待人？', '生意不好那几年，怎么待员工和客户？'), m[3], GOLD)), P(560, 360), P(240, 180), size=P(56, 60), x0=P(60, 330), x1=P(1020, 1590)); return
    deep(cv, t); a = on(t, t0, 0.3); title(cv, '它说“我们靠的是文化”？', a, GOLD, P(290, 178), P(62, 62)); ks = [HIT['check0'], HIT['check1'], HIT['check2'], HIT['risk0'], HIT['risk1']]
    A_ = (('出了问题，它怎么做？', '第一个说真话的人，后来怎么样？', WT('v2', '第一个说真话') - 0.1), ('换了人，还在不在？', '换过 CEO 和骨干，成绩变了没？', WT('v3', '换过') - 0.1), ('有没有变成钱？', '省在哪？好在哪？对手还差多少？', WT('v4', '它让公司') - 0.1), ('长得太快？', '新人多得带不过来', WT('v5', '新人多得') - 0.1), ('说了真话，', '现在还有没有人听？', WT('v5', '现在还有') - 0.1))
    if VERT: B = [(60, 370 + i * 182, 1020, 370 + i * 182 + 162) for i in range(3)] + [(60, 960, 530, 1240), (550, 960, 1020, 1240)]
    else: B = [(170, 250 + i * 146, 1140, 250 + i * 146 + 130) for i in range(3)] + [(1180, 250, 1750, 461), (1180, 477, 1750, 688)]
    label(cv, '两个风险', P(CX, 1465), P(1284, 742), P(38, 40), PINK, on(t, WT('v5', '再看两个') - 0.1), 'sans_bold')
    for i, ((x0, y0, x1, y1), (s, sb, ts)) in enumerate(zip(B, A_)):
        k = on(t, ks[i] - 0.05); c = QCOL[i] if i < 3 else PINK; k0 = on(t, t0 + 0.4 + 0.12 * i); card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.84), k), 0.93 * k0, mix(LINE, c, k), r=20, w=3, glow=0.4 * k); kb = on(t, ts)
        if i < 3: yc = (y0 + y1) / 2; L = layer(); circle(L, (x0 + 62, yc), 34, fill=True); fill(cv, L, mix(GDIM, c, k), k0); label(cv, str(i + 1), x0 + 62, yc - 1, 42, INK, k0, 'sans_black', shadow=0); label(cv, s, x0 + 122 - 19, y0 + P(54, 44), P(54, 50), WHITE, k, 'sans_black', 'l'); label(cv, sb, x0 + 122 - 14, y1 - P(44, 34), P(40, 38), c, kb, 'sans_bold', 'l')
        else: xc = (x0 + x1) / 2; icon(cv, ('speed', 'hearing')[i - 3], xc if VERT else x0 + 84, y0 + P(66, 105), P(76, 90), mix(GDIM, c, k), k0); label(cv, s, xc if VERT else xc + 60, y0 + P(158, 72), P(54, 54), WHITE, k, 'sans_black'); label(cv, sb, xc if VERT else xc + 60, y0 + P(228, 146), P(40, 40), c, kb, 'sans_bold')


# ───────────────── 08 答案 ─────────────────
def tag(cv, x, y, s, a, col=GOLD, size=56):
    if a <= 0.003: return
    w = text_w(s, 'sans_black', size) + size * 1.5; h = size * 0.95; card(cv, x, y - h, x + w, y + h, (0.94, 0.90, 0.80), a, None, r=12); L = layer(); circle(L, (x + size * 0.45, y), size * 0.16, fill=True); fill(cv, L, INK, a); label(cv, s, x + size * 0.72, y, size, INKD, a, 'sans_black', 'l', shadow=0)


def s_z1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('z1', w) - 0.1 for w in ('二零一零年', '看得见的', '大部分厂房', '设备，', '只有那份', '它没有标价')]
    if t < m1: shot(cv, t, 'fre_pano', t0, m1, z=(1.05, 1.12)); low(cv, t, t0 + 0.1, '回到弗里蒙特', te=WT('z1', '通用破产以后') - 0.1, size=P(110, 130)); low(cv, t, WT('z1', '通用破产以后'), '通用：退出合作', '破产以后', size=P(92, 112)); return
    if t < m3: shot(cv, t, 'fre_empty', m1, m3, z=(1.02, 1.1)); low(cv, t, m1 + 0.05, '丰田也停了产', '2010 年', te=m2, size=P(92, 112)); low(cv, t, m2 + 0.05, '看得见的，都有价钱', size=P(84, 104), grad=GOLDG, col=GOLD); return
    if t < m5 - 0.05:
        deep(cv, t); B = P([(60, 340, 1020, 790), (60, 830, 1020, 1280)], [(110, 200, 940, 830), (980, 200, 1810, 830)]); k1, k2 = on(t, m3), on(t, m4); panel(cv, 'fre_ext1', t, *B[0], k1, m3, m5, GOLD); panel(cv, 'fre_work', t, *B[1], k2, m3, m5, LINE)
        for b, s, k in ((B[0], '厂房和土地', k1), (B[1], '设备', k2)): _shade(cv, b[0] + 20, b[3] - 130, b[0] + 420, b[3] - 20, 0.6 * k); label(cv, s, b[0] + 30, b[3] - 62, P(58, 60), WHITE, k, 'sans_black', 'l')
        tag(cv, B[0][2] - P(470, 480), B[0][1] + 84, '4,200 万美元', on(t, WT('z1', '四千二百万') - 0.1), size=P(52, 54)); tag(cv, B[1][2] - P(420, 430), B[1][1] + 84, '搬走 / 拍卖', on(t, WT('z1', '有的搬走') - 0.1), size=P(52, 54)); return
    line3(cv, t, 'z1'); q = seq(t, [WT('z1', '绳子一拉') - 0.05, m6 + 0.05, WT('z1', '也没有人买得走') - 0.05], 0.34)
    for s, c, k in zip(('只有那份默契', '绳子一拉，就有人赶过来', '没有标价', '也没有人，买得走'), (WHITE, GOLD, WHITE, GOLD), (q[0] * on(t, m5 + 0.1), q[1], q[2], q[3])): tops(cv, s, k, c, P(80, 72))


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('z2', w) - 0.1 for w in ('它不在厂房', '不在手册', '也不在哪一个', '它在人和人', '出了问题')]
    if t < m4:
        deep(cv, t); a = on(t, t0 + 0.05); y = P(470, 250); big(cv, '最难复制的东西，', CX, y, P(112, 118), a, WHITE); big(cv, '看不见', CX, y + P(170, 160), P(168, 160), on(t, HIT['see'] - 0.1), GOLD, GOLDG); y2 = P(960, 700); dx = P(320, 420)
        for i, (ic, s, ts) in enumerate((('factory', '厂房', m1), ('menu_book', '手册', m2), ('person', '哪一个人', m3))):
            x = CX + (i - 1) * dx; k = on(t, ts); off = on(t, ts + 0.55); c = mix(SKY, GDIM, off); w = P(140, 170); card(cv, x - w, y2 - 130, x + w, y2 + 130, mix(c, INK, 0.86), 0.95 * k, c, r=24, w=3, glow=0.3 * (1 - off)); icon(cv, ic, x, y2 - 34, 116, c, k); label(cv, s, x, y2 + 76, P(48, 50), mix(WHITE, MUTE, off), k, 'sans_black'); strike(cv, x, y2 + 76, w * 1.3, lin(t, ts + 0.45, ts + 0.8), k)
        return
    k = ease(lin(t, m4, m4 + 1.0)); o = orch_plain(cv, t, m4, t1, 'full', 1.0, (1.12, 1.0)); waves(cv, t, o, 1.0, 1.0, 1.15, k0=1.02 * k); under(cv, '它在人和人之间', fade(t, m4 + 0.15, m5 - 0.05, 0.3, 0.2), GOLD, P(92, 104)); under(cv, '出了问题，不用谁下命令', fade(t, m5 + 0.05, WT('z2', '大家就知道') - 0.12, 0.3, 0.2), WHITE, P(76, 88)); under(cv, '大家就知道，该怎么做', on(t, WT('z2', '大家就知道')), GOLD, P(80, 92))


def s_z3(cv, t, t0, t1):
    m1, m2, m3 = [WT('z3', w) - 0.1 for w in ('要看它每天', '三个问题', '答不上')]
    if t < m2:
        shot(cv, t, 'm_hand' if t >= m1 else 'mt_big', m1 if t >= m1 else t0, m2 if t >= m1 else m1, gain=0.5, off=None if t >= m1 else 2); y = P(620, 420); f = 1; label(cv, '别只听它说，信什么', CX, y, P(76, 88), WHITE, fade(t, WT('z3', '别只听') - 0.1, m1 - 0.02, 0.3, 0.2), 'sans_black'); big(cv, '看它每天，', CX, y - 30, P(120, 140), on(t, m1 + 0.05), WHITE); big(cv, '重复做什么', CX, y + P(130, 140), P(140, 164), on(t, HIT['does'] - 0.1), GOLD, GOLDG); return
    deep(cv, t); g = 1 - on(t, m3, 0.5); three(cv, t, 1, [on(t, m2 + 0.1 + 0.2 * i) * (0.0 + g) for i in range(3)], y0=P(380, 210)); y = P(1130, 832); q = xfade(t, m3 + 0.05); big(cv, '算得上护城河', CX, y, P(108, 104), on(t, HIT['moat'] - 0.25) * q[0], GOLD, GOLDG); big(cv, '只是一句好听的话', CX, y, P(96, 96), q[1], PINK)


def s_z4(cv, t, t0, t1):
    m1, m2 = WT('z4', '合奏') - 0.1, WT('z4', '一起练') - 0.1; k = ease(lin(t, t0 + 0.2, m2 + 0.4)); o = orch_plain(cv, t, t0, t0 + 9, 'full', 1.0, (1.0, 1.08)); waves(cv, t, o, 1.0, 1.0, 1.0 + 0.5 * k, k0=1.02, glow=1.0 + 0.35 * k); y = P(1190, 752); g = P(118, 108); label(cv, '乐谱，谁都买得到', CX, y, P(80, 84), WHITE, on(t, t0 + 0.15), 'sans_black'); big(cv, '合奏，只能一起练出来', CX, y + g, P(92, 100), on(t, m1), GOLD, GOLDG)
