# 第 20 期分镜 · 04 第二问：养着它要花多少（b1–b8）+ 05 第三问：还剩什么（c1–c8）
def brick(cv, x, y, w, c, a=1.0, n=4):
    """一块积木（侧面示意）：n 个圆柱头"""
    if a <= 0.003: return
    h = w * 0.36; L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=max(2, w * 0.02)); s = w / n
    for i in range(n): cx = x - w / 2 + s * (i + .5); rect(L, cx - s * .30, y - h / 2 - s * 0.30, cx + s * .30, y - h / 2 + 2, r=max(1, s * .06))
    fill(cv, L, c, a); L = layer(); rect(L, x - w / 2 + 2, y - h / 2 + 2, x + w / 2 - 2, y - h / 2 + h * 0.14, r=2); fill(cv, L, mix(c, WHITE, 0.45), a * 0.6)


def s_b1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b1', '冰薄了', '可以花钱', '可是同样', '有两种花法')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), HIT['gate_b1'] - 0.1); return
    pump(cv, t, m1); sayp(cv, t, m1, ['冰薄了', '可以花钱再冻'], te=m3 - 0.05); sayp(cv, t, m3, ['同样是花钱', '有两种花法'])


def s_b2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('b2', '回到诺基亚', '在手机研发上', '差不多是同行', '钱花得这么多', '份额还在掉')
    if t < m1: pump(cv, t, t0 - 1); sayp(cv, t, HIT['fill'] - 0.05, ['第一种', '叫「补冰」']); return
    if t < m2: x = WT('b2', '据伯恩斯坦') - 0.1; cut(cv, t, [(m1, 'n97_c', {}), (x, 'pcb2', {})], m2); low(cv, t, m1 + 0.1, '回到诺基亚', '2010 年', te=x - 0.02); low(cv, t, x + 0.05, '手机研发，花了多少？'); return
    if t < m4:
        deep(cv, t); a = on(t, m2, 0.3); title(cv, '2010 年，手机研发花的钱', a, WHITE, P(330, 180), P(64, 70)); bars(cv, [(39, '约 39 亿', '诺基亚', SKY, on(t, HIT['n39'] - 0.4, 0.7)), (13.4, '约三分之一', '同行平均', (0.62, 0.66, 0.74), on(t, m3, 0.6))], P(120, 520), P(960, 1400), P(1180, 780), P(600, 400), 39, a, size=P(74, 76), lsize=P(52, 52)); source(cv, '单位：美元；伯恩斯坦公司估计，IT Pro 2011 年报道', a); return
    shot(cv, t, 'nk_prog', m4, t1, gain=0.8); low(cv, t, m4 + 0.05, '钱花了这么多', te=m5 - 0.02); low(cv, t, m5 + 0.02, '份额，还在掉', col=PINK)


def s_b3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('b3', '埃洛普在', '老系统塞班', '想用来翻身', '到二零一一', '钱不停地花', '冰，却化得')
    if t < m1: pump(cv, t, t0 - 0.5); sayp(cv, t, t0 + 0.25, ['花了这么多', '冰，为什么没变厚？'] if VERT else ['花了这么多', '为什么没变厚？']); return
    if t < m3: docs(cv, t, 'elop3', m1, m3, m2 + 0.2, '塞班，开发起来越来越难', m2, w=P(1.0, 0.98), cap='埃洛普致员工信，2011 年 2 月', col=WHITE); return
    if t < m5: docs(cv, t, 'elop2', m3, m5, m4, ['到 2011 年年底，新系统的手机', '可能只有一款'], m4 - 0.1, w=P(1.0, 0.98), cap='埃洛普致员工信，2011 年 2 月', col=PINK); return
    if t < m6: shot(cv, t, 'usd_100', m5, m6); low(cv, t, m5 + 0.02, '钱，不停地花'); return
    ice(cv, t, 1.1 - 0.55 * ease(lin(t, m6, t1))); say(cv, t, m6, ['冰，却化得', '更快'], PINK)


def s_b4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b4', '一条需要不停', '到头来', '换成这块冰', '赚来的钱')
    if t < m1: shot(cv, t, 'buffett_2015', t0, m1, z=(1.10, 1.16)); low(cv, t, t0 + 0.2, '一句很重的话', '巴菲特，2007 年的信'); return
    if t < m3: docs(cv, t, 'moat07', m1, m3, m1 + 0.4, ['一条需要不停重建的护城河', '等于没有护城河'], m1 + 0.1, w=P(0.80, 0.92), cap='巴菲特 2007 年致股东信', dur=2.6); return
    pump(cv, t, m3); sayp(cv, t, m3 + 0.1, ['要是天天', '重新冻一遍'], WHITE, te=m4 - 0.05); sayp(cv, t, m4, ['赚来的钱', '都交了电费'])


def s_b5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('b5', '看看乐高', '积木的专利', '别人做兼容', '官司一直打到', '打到欧盟', '都没有赢', '直到今天', '常常还更')
    if t < m1: grow(cv, t, 2.0 + 3.4 * ease(lin(t, t0, m1 + 0.4))); say(cv, t, HIT['thick'] - 0.05, ['第二种', '叫「加厚」']); return
    if t < m4: cut(cv, t, [(m1, 'lg_tek', {}), (m2, 'lb_d', {}), (m3, 'lg_grb', {})], m4); low(cv, t, m1 + 0.02, '看看乐高', te=m2 - 0.02); low(cv, t, m2 + 0.05, '专利，早就到期了', te=m3 - 0.02); low(cv, t, m3 + 0.05, '想用商标，拦住兼容积木', size=P(74, 84)); return
    if t < m7:
        shot(cv, t, 'scc', m4, m7, gain=0.55 if t >= m5 else 0.9); y0 = P(860, 520); q = on(t, m6)
        for i, (s, y_, ts) in enumerate((('加拿大最高法院', '2005 年', m4), ('欧盟法院', '2010 年', m5))):
            k = on(t, ts + 0.05); x0, x1 = P(60, 330), P(1020, 1590); y = y0 + i * P(180, 150); card(cv, x0, y - P(76, 62), x1, y + P(76, 62), (0.05, 0.06, 0.085), 0.88 * k, LINE, r=20, w=3); label(cv, y_, x0 + 40, y, P(44, 46), GOLD, k, 'sans_black', 'l'); label(cv, s, x0 + P(220, 260), y, P(56, 60), WHITE, k, 'sans_black', 'l'); stamp(cv, '没赢', x1 - P(110, 120), y, q, (0.78, 0.26, 0.20), P(48, 50))
        return
    cut(cv, t, [(m7, 'lb_c', {}), (m8, 'lg_col', {})], t1); low(cv, t, m7 + 0.05, '别人，照样能做', '直到今天', te=m8 - 0.02); low(cv, t, m8 + 0.02, '常常，还更便宜')


_bc = [(0.80, 0.16, 0.14), (0.95, 0.74, 0.16), (0.16, 0.42, 0.76), (0.20, 0.58, 0.32), (0.92, 0.92, 0.90), (0.95, 0.52, 0.14), (0.50, 0.30, 0.62), (0.90, 0.52, 0.66), (0.36, 0.66, 0.78), (0.52, 0.36, 0.24), (0.62, 0.72, 0.24), (0.58, 0.60, 0.64)]
_br = np.random.default_rng(12)
_bn = P(9, 15), P(11, 8); _bi = [(int(_br.integers(0, 12)), float(_br.random()), float(_br.random())) for _ in range(_bn[0] * _bn[1])]
def parts(cv, t, a, tin, tcut=None):
    """满屏零件：一块块冒出来；tcut 之后一批批暗掉，剩下的靠拢成几种颜色"""
    nx, ny = _bn; x0, dx, y0, dy = P(104, 180), P(109, 111.5), P(420, 270), P(76, 74)
    for i, (c, r1, r2) in enumerate(_bi):
        x, y = x0 + (i % nx) * dx, y0 + (i // nx) * dy; k = on(t, tin + 1.6 * r1); d = 0.0 if tcut is None or c in (0, 1, 2, 4) and r2 > 0.12 else on(t, tcut + 1.3 * r2, 0.4); brick(cv, x, y, P(88, 90), mix(_bc[c], (0.09, 0.10, 0.13), 0.93 * d), a * k)


def s_b6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('b6', '二零零四年', '它的零件', '颜色一百', '还要管着', '换了新的', '它卖掉了', '砍掉了', '把力气')
    if t < m2: cut(cv, t, [(t0, 'lg_wall', {}), (m1, 'lg_pile', dict(gain=0.75))], m2); low(cv, t, t0 + 0.2, '那它，靠什么？', te=m1 - 0.02); low(cv, t, m1 + 0.05, '差点撑不下去', '2004 年', col=PINK); return
    if t < m4 or m7 <= t < m8:
        deep(cv, t); a = on(t, m2, 0.25) if t < m4 else 1.0; parts(cv, t, a, m2 if t < m4 else m2 - 9, None if t < m4 else m7 + 0.1); u0, u1 = xfade(t, m3, 0.4)
        if t < m4: title(cv, '零件，一万多种', a * u0, GOLD, P(320, 170), P(78, 80)); title(cv, '颜色，一百多种', a * u1, GOLD, P(320, 170), P(78, 80))
        else: title(cv, '砍掉一大批零件和颜色', on(t, m7), GOLD, P(320, 170), P(72, 78))
        return
    if t < m7: cut(cv, t, [(m4, 'lgl_kr', {}), (m5, 'mt_sil', {}), (m6, 'lgl_tw', {})], m7); low(cv, t, m4 + 0.02, '还要管着，好几座乐园', te=m5 - 0.02); low(cv, t, m5 + 0.05, '换了新的掌门人', te=m6 - 0.02); low(cv, t, m6 + 0.05, '卖掉乐园的大部分股权', size=P(74, 84)); return
    shot(cv, t, 'lb_a', m8, t1); low(cv, t, m8 + 0.05, '力气，放回积木上', col=GOLD)


def s_b7(cv, t, t0, t1):
    # 1958 年 / 今天刚买的：横版标签放在积木右侧，不碰章节栏
    m1, m2, m3, m4, m5, m6, m7, m8, m9, m10, m11 = M('b7', '二零二五年', '差不多一半', '连大人', '题材年年换', '可是拼法', '一九五八年', '还能拼在', '今天玩得', '长大以后', '今年花下去', '过了很多年')
    if t < m1: shot(cv, t, 'lb_f', t0, m1); low(cv, t, t0 + 0.2, '让下一盒，更好玩', col=GOLD); return
    if t < m3: docs(cv, t, 'lego868', m1, m3, m1 + 0.6, ['八百多种产品', '差不多一半，是新的'], m1 + 0.2, w=P(0.36, 0.40), cx=0.42, cap='乐高集团 2025 年报', bar=False); return
    if t < m5: cut(cv, t, [(m3, 'lg_st3', {}), (m4, 'lg_col', {})], m5); low(cv, t, m3 + 0.02, '连大人，也有专门的玩法', size=P(74, 84), te=m4 - 0.02); low(cv, t, m4 + 0.02, '题材，年年换'); return
    if t < m8:
        deep(cv, t); a = on(t, m5, 0.3); u0, u1 = xfade(t, m6, 0.4); title(cv, '拼法，六十多年没换', a * u0, GOLD, P(340, 190), P(76, 80)); title(cv, '还能拼在一起', on(t, m7), GOLD, P(340, 190), P(84, 88)); w = P(460, 390); h = w * 0.36; X, Y = P(CX, CX - 190), P(860, 610); xl = X if VERT else X + w / 2 + 110; al = 'c' if VERT else 'l'; k = ease(lin(t, m7 - 0.35, m7 + 0.10)); ti = WT('b7', '和今天刚买') - 0.1; gap = P(230, 200) * (1 - k) + 0.5
        q1, q2 = on(t, m5 + 0.15), on(t, ti); brick(cv, X, Y, w, (0.72, 0.60, 0.42), a * q1); label(cv, '1958 年', xl, P(Y + h * 0.5 + 62, Y), P(56, 62), WHITE, a * on(t, m6 - 0.1), 'sans_black', al); brick(cv, X, Y - h - gap, w, (0.84, 0.15, 0.13), a * q2); label(cv, '今天刚买的', xl, Y - h - gap - P(h * 0.5 + 126, 0), P(56, 62), WHITE, a * q2, 'sans_black', al)
        if t > m7: z = lin(t, m7 + 0.08, m7 + 0.7); L = layer(); rect(L, X - w / 2 - 20 - 60 * z, Y - h * 1.5 - 50 - 14 * z, X + w / 2 + 20 + 60 * z, Y + h * 0.5 + 10 + 10 * z, fill=False, w=5, r=26); stroke_layer(cv, L, GOLD, 0.9 * (1 - z), glow=1.0)
        source(cv, '乐高集团，积木诞生 60 周年文章', a); return
    if t < m10: x = WT('b7', '买给自己的孩子') - 0.1; cut(cv, t, [(m8, 'lb_boy', dict(off=4.0)), (m9, 'fam_bed', {}), (x, 'lb_b', {})], m10); low(cv, t, m8 + 0.05, '今天，玩得高兴的孩子', te=m9 - 0.02); low(cv, t, m9 + 0.02, '长大后，再买给自己', te=x - 0.02); low(cv, t, x + 0.02, '再买给自己的孩子', col=GOLD); return
    grow(cv, t, 1.0 + 5.8 * ease(lin(t, m10, m11 + 1.3))); say(cv, t, m10, ['今年花下去的钱'], WHITE, te=m11 - 0.05); say(cv, t, m11, ['过了很多年', '还在替它干活'])


def cut2(cv, t, s, s2, x, c, ts, tu):
    if VERT: label(cv, s, x, 420, 72, c, on(t, ts), 'sans_black'); label(cv, s2, x, 512, 50, WHITE, on(t, tu), 'sans_black'); return
    w1, w2 = text_w(s, 'sans_black', 62), text_w(s2, 'sans_black', 46); x0 = x - (w1 + 24 + w2) / 2      # 横版排成一行，放在冰块上方
    label(cv, s, x0, 152, 62, c, on(t, ts), 'sans_black', 'l'); label(cv, s2, x0 + w1 + 24, 156, 46, WHITE, on(t, tu), 'sans_black', 'l')


def s_b8(cv, t, t0, t1):
    m1, m2, m3, m4 = M('b8', '要是停一年', '补冰的', '加厚的', '大半还在'); b = _r3info('cut_' + _o)['base']
    if t < b: deep(cv, t); label(cv, '第二问，可以这么问', CX, P(470, 250), P(58, 60), SKY, on(t, t0 + 0.05), 'sans_black'); label(cv, '这笔钱', CX, P(640, 390), P(84, 90), WHITE, on(t, WT('b8', '这笔钱') - 0.1), 'sans_black'); big(cv, '要是停一年' if VERT else '要是停一年，会怎么样？', CX, P(770, 520), P(130, 130), on(t, m1), GOLD, GOLDG); None if not VERT else big(cv, '会怎么样？', CX, 940, 130, on(t, WT('b8', '会怎么样') - 0.1), GOLD, GOLDG); return
    r3d(cv, t, 'cut')
    for k_, s, s2, c, ts, tu in (('a', '补冰的', '一停，马上就化', PINK, m2, WT('b8', '一停，') - 0.1), ('b', '加厚的', '大半还在', GOLD, m3, m4)): x, y = pt('cut', k_); cut2(cv, t, s, s2, x, c, ts, tu)


# ── 第三问 ──
def ring(cv, X, Y, R, th, v, c, a, base=(0.26, 0.29, 0.36)):
    L = layer(); circle(L, (X, Y), R, th); stroke_layer(cv, L, base, a); L = layer(); cv2.ellipse(L, (int(X), int(Y)), (int(R), int(R)), -90, 0, max(0.1, 3.6 * v), 1.0, th, cv2.LINE_AA); stroke_layer(cv, L, c, a, glow=0.5)


def s_c1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c1', '有些冰', '二零零零年前后', '卖到了最高点', '那时候', '一半以上', '到了二零一零', '只剩下')
    if t < m1: ask(cv, t, 2, on(t, t0 + 0.05), HIT['gate_c1'] - 0.1); return
    if t < m2: ice(cv, t, 0.95 - 0.55 * lin(t, m1, m2)); say(cv, t, m1 + 0.05, ['有些冰', '怎么养都留不住'], PINK); return
    if t < m5: cut(cv, t, [(m2, 'pg_shop2', {}), (m3, 'kodak_film', {}), (m4, 'fj_hq', {})], m5); low(cv, t, m2 + 0.05, '彩色胶卷', '2000 年前后，全世界', te=m3 - 0.02); low(cv, t, m3 + 0.02, '卖到了最高点', col=GOLD, te=m4 - 0.02); low(cv, t, m4 + 0.1, '富士胶片', '日本'); return
    if t < m6: deep(cv, t); a = on(t, m5, 0.3); title(cv, '富士那时候的收入', a, WHITE, P(330, 180), P(66, 72)); k = ease(lin(t, m5, m5 + 0.9)); ring(cv, CX, P(790, 510), P(270, 230), P(76, 68), 54 * k, GOLD, a); big(cv, '%d%%' % round(54 * k), CX, P(760, 484), P(140, 130), a, WHITE); label(cv, '靠照相', CX, P(870, 588), P(52, 50), GOLD, a, 'sans_black'); source(cv, '影像业务，2000 财年；富士胶片集团概览', a); return
    deep(cv, t); a = on(t, m6, 0.3); title(cv, '全世界彩色胶卷的需求', a, WHITE, P(330, 180), P(66, 72)); k = ease(lin(t, m7 - 0.2, HIT['tenth'] + 0.15)); X, yb, hm = CX, P(1170, 780), P(660, 500); xs = (X - P(230, 260), X + P(230, 260)); w = P(260, 280)
    for x, v, c, lab_, yr in ((xs[0], 1.0, GOLD, '100', '2000 年前后'), (xs[1], 1 - 0.91 * k, PINK, '不到 10', '2010 年')):
        h = hm * v; L = layer(); rect(L, x - w / 2, yb - h, x + w / 2, yb, r=10); fill(cv, L, mix(c, INK, 0.15), a); label(cv, yr, x, yb + P(52, 50), P(48, 50), WHITE, a, 'sans_black')
        if x == xs[0]: big(cv, lab_, x, yb - h + P(70, 66), P(84, 86), a, (0.14, 0.09, 0.03))
        else: big(cv, lab_, x, yb - h - P(60, 58), P(84, 86), a * on(t, HIT['tenth'] - 0.1), PINK, REDG)
    L = layer(); line(L, (P(110, 420), yb), (P(970, 1500), yb), 4); stroke_layer(cv, L, LINE, a); source(cv, '以 2000 财年为 100；富士胶片集团概览', a)


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c2', '二零一二年', '富士是怎么', '它把自己', '要胶卷的人', '可是做胶卷', '还有谁要')
    if t < m3: cut(cv, t, [(t0, 'kodak_tower', {}), (m2, 'fj_sal', {})], m3); low(cv, t, t0 + 0.2, '柯达', '老对手', te=m1 - 0.02); low(cv, t, m1 + 0.02, '2012 年，申请破产保护', '柯达', te=m2 - 0.02, size=P(74, 84)); low(cv, t, m2 + 0.05, '富士，是怎么过来的？'); return
    if t < m4: docs(cv, t, 'fj4q', m3, m4, m3 + 0.4, ['把手里的技术', '一样一样摊开来看'] if VERT else ['把手里的技术，一样一样摊开来看'], m3 + 0.1, w=P(0.98, 1.0), cap='富士胶片集团概览：技术的四个象限', bar=False, oy=P(0, 215), dn=P(0, 150)); return
    cut(cv, t, [(m4, 'ml_dry', {}), (m5, 'lab_man', {})], t1); low(cv, t, m4 + 0.02, '要胶卷的人，越来越少', te=m5 - 0.02); low(cv, t, m5 + 0.05, '做胶卷练出来的本事', te=m6 - 0.02); low(cv, t, m6 + 0.02, '还有谁要？', '做胶卷练出来的本事', col=GOLD)


def _sheet(cv, x, y, w, h, c, a, lab=None, th=16, hot=0.0, side='r'):
    """一层薄片（斜着看）"""
    if a <= 0.003: return
    k = h * 1.1; Q = np.int32([(x - w / 2 + k, y - h / 2), (x + w / 2 + k * .0 + k, y - h / 2), (x + w / 2 - k, y + h / 2), (x - w / 2 - k, y + h / 2)]); L = layer(); cv2.fillPoly(L, [Q + np.int32([0, th])], 1.0, cv2.LINE_AA); fill(cv, L, mix(c, INK, 0.55), a); L = layer(); cv2.fillPoly(L, [Q], 1.0, cv2.LINE_AA); fill(cv, L, c, a); L = layer(); cv2.polylines(L, [Q], True, 1.0, 4 if hot else 2, cv2.LINE_AA); stroke_layer(cv, L, mix(WHITE, GOLD, hot), a * (0.5 + 0.5 * hot), glow=0.9 * hot)
    if lab: label(cv, lab, x, y + 2, P(42, 42), WHITE if not hot else (0.16, 0.10, 0.02), a, 'sans_black', shadow=0 if hot else 1)


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c3', '有一层透明', '后来，液晶', '正好也要', '胶卷里有', '照片又怕', '后来用进')
    if t < m4:
        deep(cv, t); a = on(t, t0 + 0.05, 0.3); w, h = P(480, 470), P(84, 80); XA, YA = P(CX, 520), P(560, 420); XB, YB = P(CX, 1390), P(1010, 420); q = on(t, m2); d = P(84, 104)
        title(cv, '胶卷', a, WHITE, YA - P(170, 190), P(60, 62), XA); title(cv, '液晶屏幕', q, WHITE, YB - P(210, 190) + P(20, 0), P(60, 62), XB); mv = ease(lin(t, m3 - 0.2, m3 + 0.9)); hot = on(t, m1); cb = (0.93, 0.74, 0.36)
        _sheet(cv, XA, YA - P(40, 40), w, h, (0.45, 0.28, 0.20), a, '感光层'); _sheet(cv, XA, YA + d - P(20, 0), w, h, mix((0.50, 0.56, 0.64), cb, hot), a * (1 - 0.72 * mv), None, hot=hot); label(cv, '片基', XA, YA + d - P(18, -2), P(42, 42), (0.16, 0.10, 0.02) if hot > .5 else WHITE, a * (1 if mv <= 0 else 0.45 * min(1, max(0, (mv - 0.5) / 0.3))), 'sans_black', shadow=0)
        C3 = ((0.26, 0.36, 0.52), '偏光片'), ((0.20, 0.46, 0.56), '玻璃和液晶')
        for i, (c, s) in enumerate(C3): _sheet(cv, XB, YB - P(80, 40) + (i + (0 if i == 0 else 1)) * P(84, 104), w, h, c, q, s)
        if mv > 0:
            y0, y1 = YA + d - P(20, 0), YB - P(80, 40) + P(84, 104); x = XA + (XB - XA) * mv; y = y0 + (y1 - y0) * mv; al = 1.0
            if VERT:      # 竖版：在胶卷那边淡出，到液晶屏幕那边落下，不从标题上穿过去
                y = y0 + 40 * mv / 0.45 if mv < 0.45 else y1 - 14 * (1 - (mv - 0.45) / 0.55); al = max(0.0, 1 - mv / 0.36) if mv < 0.45 else min(1.0, (mv - 0.55) / 0.35) if mv > 0.55 else 0.0
            _sheet(cv, x, y, w, h, cb, a * al, None, hot=1.0); label(cv, '同一类薄膜', x, y + 2, P(42, 42), (0.16, 0.10, 0.02), a * al * min(1, mv / 0.08), 'sans_black', shadow=0)
        source(cv, '示意图，层数已简化；富士胶片官网', a); return
    x = WT('c3', '会褪色') - 0.1; cut(cv, t, [(m4, 'lab_flask', {}), (m5, 'pg_prints', {}), (x, 'alb_old', {}), (m6, 'skin3', {})], t1); low(cv, t, m4 + 0.05, '胶原蛋白', '胶卷里有的', te=m5 - 0.02); low(cv, t, m5 + 0.02, '照片，怕氧化褪色', te=m6 - 0.02); low(cv, t, m6 + 0.02, '后来，用进了护肤品', col=GOLD)


def s_c4(cv, t, t0, t1):
    m1, m2 = M('c4', '不到它收入', '占了差不多'); deep(cv, t); a = on(t, t0 + 0.05, 0.3); title(cv, '富士的收入，从哪里来', a, WHITE, P(330, 190), P(66, 72)); x0, x1 = P(70, 330), P(1010, 1590); w = x1 - x0; Y = (P(560, 350), P(920, 620)); hh = P(150, 130)
    for i, (yr, S) in enumerate((('2000 财年', ((54, '照相 54%', GOLD), (46, '其他', (0.34, 0.38, 0.46)))), ('2025 财年', ((19, '照相', GOLD), (33, '医疗健康', TEAL), (48, '其他', (0.34, 0.38, 0.46)))))):
        k = on(t, t0 + 0.15 + 0.4 * i, 0.6); y = Y[i]; label(cv, yr, x0 - 14, y - P(50, 46), P(50, 50), WHITE, a * k, 'sans_black', 'l'); x = x0
        for v, s, c in S:
            ww = w * v / 100; L = layer(); rect(L, x + 3, y, x + ww * k - 3, y + hh, r=8); fill(cv, L, c, a * k); label(cv, s, x + ww / 2, y + hh / 2, P(40, 46), (0.10, 0.08, 0.05) if c in (GOLD, TEAL) else WHITE, a * on(t, t0 + 0.6 + 0.4 * i), 'sans_black', shadow=0); x += ww
    q1, q2 = on(t, m1), on(t, m2); big(cv, '19%', x0 + w * 0.095, Y[1] + hh + P(66, 60), P(76, 78), q1, GOLD, GOLDG); big(cv, '33%', x0 + w * 0.355, Y[1] + hh + P(66, 60), P(76, 78), q2, TEAL, TEALG); source(cv, '2025 财年截至 2026 年 3 月；富士胶片集团概览', a)


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c5', '富士这家公司', '胶卷那块冰', '它是到别的', '诺基亚也一样', '做的主要', '可是手机', '没有了'); b = _r3info('newice_' + _o)['base']
    if t < m4: r3d(cv, t, 'newice') if t >= b else r3d(cv, t, 'newice', at=0.0); T3 = lambda s, ts, te, c: title(cv, s, fade(t, ts, te, 0.3, 0.2), c, P(360, 165), P(70, 78)); T3('公司，活下来了', m1, m2 - 0.05, WHITE); T3('胶卷那块冰，没有留住', m2, m3 - 0.05, PINK); T3('到别处，重新冻了几块', m3, m4 + 9, GOLD); return
    cut(cv, t, [(m4, 'nn_2', {}), (m5, 'nn_bts', {}), (m6, 'nk_3310', {}), (m7, 'imelt', dict(off=19.0))], t1); low(cv, t, m4 + 0.05, '诺基亚，也一样', '这家公司今天还在', te=m5 - 0.02); low(cv, t, m5 + 0.02, '主要做通信网络设备', te=m6 - 0.02); low(cv, t, m6 + 0.02, '手机那块冰', te=m7 - 0.02); low(cv, t, m7 + 0.02, '没有了', col=PINK)


def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c6', '不等于', '原来的护城河', '要是把', '就容易出错', '因为每变', '谁也不敢')
    if t < m3: bgshot(cv, t, 'fj_hq', t0, m3, 0.16); neq(cv, t, '公司会变', '护城河还在', t0 + 0.15, m1, m2, sz=P(140, 136)); return
    if t < m5: bgshot(cv, t, 'fj_hq', m3, m5, 0.12); a = on(t, m3, 0.3); q = on(t, WT('c6', '当成了') - 0.1); z = on(t, m4); label(cv, '这家公司很会变', CX, P(560, 330), P(84, 90), WHITE, a, 'sans_black'); garrow(cv, (CX, P(660, 405)), (CX, P(800, 510)), q, q, MUTE, 10, 34); label(cv, '它的护城河很牢', CX, P(900, 600), P(84, 90), mix(WHITE, MUTE, z), q, 'sans_black'); strike(cv, CX, P(900, 600), P(640, 680), ease(lin(t, m4, m4 + 0.4)), 1.0); stamp(cv, '容易出错', CX, P(1080, 740), z, (0.78, 0.26, 0.20), P(64, 64)); return
    cut(cv, t, [(m5, 'lab_team', {}), (m6, 'mt_big', {})], t1); low(cv, t, m5 + 0.05, '每变一次，都要重新赢一次', size=P(72, 84), te=m6 - 0.02); low(cv, t, m6 + 0.02, '谁能保证，次次都赢？', col=GOLD)


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c7', '它当年很厉害', '卖出一套书', '推销员能提成', '可是对手', '要是也卖', '都不够付', '一九九六年', '新东家')
    if t < m2: cut(cv, t, [(t0, 'eb_mac', {}), (m1, 'sl_vac', {})], m2); low(cv, t, t0 + 0.2, '再看大英百科', te=m1 - 0.02); low(cv, t, m1 + 0.05, '很厉害的一手：上门推销', size=P(74, 84)); return
    if t < m7:
        bgshot(cv, t, 'sl_form', m2, m7, 0.10); a = on(t, m2, 0.3); X = (P(300, 620), P(780, 1300)); yb, hm = P(1170, 780), P(600, 450); u0, u1 = xfade(t, m5, 0.4); title(cv, '卖一套，推销员的提成', a * u0, WHITE, P(330, 180), P(66, 72)); title(cv, '整张光盘，都不够一次提成', u1, PINK, P(330, 180), P(66, 74)); w = P(280, 300)
        for x, v, c, s, nm, ts in ((X[0], 550, SKY, '500–600 美元', '一次提成', m3), (X[1], 95, PINK, '不到 100 美元', '整张光盘的价', m4)):
            k = on(t, ts, 0.6); h = hm * v / 550 * k; L = layer(); rect(L, x - w / 2, yb - h, x + w / 2, yb, r=10); fill(cv, L, c, a * min(1, 3 * k)); label(cv, nm, x, yb + P(54, 50), P(48, 50), WHITE, a * k, 'sans_black'); big(cv, s, x, yb - h - P(54, 50), P(58, 64), a * k, WHITE)
        L = layer(); line(L, (P(100, 400), yb), (P(980, 1520), yb), 4); stroke_layer(cv, L, LINE, a); source(cv, '斯塔克商学院案例；《The Reference Wars》', a); return
    cut(cv, t, [(m7, 'sg_deal', {}), (m8, 'sl_walk', {})], t1); low(cv, t, m7 + 0.05, '困境里，被卖掉', '1996 年', te=m8 - 0.02); low(cv, t, m8 + 0.05, '上门推销的队伍，解散了', size=P(74, 84), col=PINK)


def s_c8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c8', '做胶卷的技术', '还有人要', '上门推销的', '就用不上了', '所以第三问', '它最值钱的', '这一问', '是最坏的')
    if t < m5:
        deep(cv, t); a = on(t, t0 + 0.05, 0.3); title(cv, '同样是老本事', a, WHITE, P(300, 150), P(62, 66)); B = [(50, 370, 1030, 800), (50, 860, 1030, 1290)] if VERT else [(90, 230, 930, 830), (990, 230, 1830, 830)]
        for (x0, y0, x1, y1), k_, ts, tu, s, s2, c, ic in zip(B, ('lab_scope', 'sl_smile'), (m1, m3), (m2, m4), ('做胶卷的技术', '上门推销的队伍'), ('换了地方，还有人要', '离开那套书，用不上了'), (TEAL, PINK), ('check_circle', 'cancel')):
            q = on(t, ts); card(cv, x0, y0, x1, y1, DARKC, a, LINE, r=24); panel(cv, k_, t, x0, y0, x1, y1, q, ts, m5, edge=mix(LINE, c, on(t, tu)), r=24); L = layer(); rect(L, x0, y0, x1, y1, r=24); fill(cv, L, (0, 0, 0), 0.50 * q); label(cv, s, (x0 + x1) / 2, (y0 + y1) / 2 - P(50, 60), P(74, 76), WHITE, q, 'sans_black'); z = pop(t, tu); label(cv, s2, (x0 + x1) / 2 + 36, (y0 + y1) / 2 + P(64, 70), P(54, 56), c, z[1], 'sans_black'); icon(cv, ic, (x0 + x1) / 2 + 36 - text_w(s2, 'sans_black', P(54, 56)) / 2 - 44, (y0 + y1) / 2 + P(64, 70), P(66, 68) * z[0], c, z[1])
        return
    if t < m7:
        deep(cv, t); a = on(t, m5, 0.3); label(cv, '第三问', CX, P(480, 270), P(60, 62), TEAL, a, 'sans_black')
        for s, ts, y, c in (('它最值钱的本事', m6, P(630, 400), WHITE), ('离开了原来的产品', WT('c8', '离开了原来') - 0.1, P(780, 530), WHITE), ('还有没有人要？', WT('c8', '还有没有人') - 0.1, P(960, 690), GOLD)): big(cv, s, CX, y, P(104, 108) if c == WHITE else P(128, 136), on(t, ts), c, None if c == WHITE else GOLDG)
        return
    ice(cv, t, 1.45 - 1.05 * ease(lin(t, m8 - 0.6, HIT['left'] + 0.4))); say(cv, t, m7, ['量的不是', '冰有多厚'], WHITE, te=m8 - 0.05); say(cv, t, m8, ['是最坏的时候', '还能剩下多少'])
