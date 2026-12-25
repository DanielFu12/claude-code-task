# 第 17 期分镜 · 引子（o1–o6）+ 片名 + 01 雪坡上的第一道印（p1–p10）
def srch(cv, r, t, ty, res, q='今天天气', a=1.0):
    """手机里的浏览器：地址栏打字 → 出现结果页。ty=(开始打字, 打完)，res=结果出现"""
    x0, y0, x1, y1, s = r; w = x1 - x0; m = 34 * s; k = on(t, res, 0.3) * a; n = int(clamp((t - ty[0]) / max(.1, ty[1] - ty[0])) * len(q) + 0.001)
    yb = y0 + 112 * s; box(cv, x0 + m, yb - 36 * s, x1 - m, yb + 36 * s, (0.88, 0.89, 0.91), a, 20 * s)
    if n > 0: ink(cv, q[:n], x0 + m + 26 * s, yb, 34 * s, a)
    elif t < ty[0]: ink(cv, '输入网址或搜索', x0 + m + 26 * s, yb, 30 * s, a, (0.52, 0.55, 0.60))
    if t < res and n < len(q) and (t * 2.2) % 1 < 0.55: xc = x0 + m + 30 * s + text_w(q[:n], 'sans_bold', 34 * s) * (n > 0); box(cv, xc, yb - 20 * s, xc + 3, yb + 20 * s, (0.2, 0.45, 0.95), a, 1)
    if k > 0.003:
        ink(cv, 'Google', (x0 + x1) / 2, y0 + 212 * s, 56 * s, k, (0.26, 0.52, 0.96), 'c', 'sans_black')
        for i in range(4):
            y = y0 + (300 + i * 158) * s; box(cv, x0 + m, y, x0 + m + (w - 2 * m) * (0.42, 0.55, 0.36, 0.48)[i], y + 18 * s, (0.72, 0.76, 0.82), k, 8 * s); box(cv, x0 + m, y + 36 * s, x0 + m + (w - 2 * m) * (0.88, 0.76, 0.94, 0.82)[i], y + 64 * s, (0.30, 0.46, 0.80), k, 8 * s)
            for j, v in enumerate((0.96, 0.70)): box(cv, x0 + m, y + (80 + j * 24) * s, x0 + m + (w - 2 * m) * v, y + (94 + j * 24) * s, GRY, k, 6 * s)


PHX, PHY, PHH = P(540, 1395), P(712, 505), P(970, 800)      # 手机的位置：竖版居中，横版靠右
def side(cv, t, items, x=None, y=None, size=None):
    """手机旁边的大字（竖版在手机下方，横版在左侧）：items=[(文字, 起, 止, 颜色)]，同位换字"""
    x = x or P(CX, 640); y = y or P(1280, 500); size = size or P(76, 92)
    for s, a_, b_, c in items: label(cv, s, x, y, size, c, fade(t, a_, b_, 0.3, 0.2), 'sans_black')


def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('o1', w) - 0.1 for w in ('打开自带', '在地址栏', '出来的', '你没有选过', '是手机替你', '这就叫')]
    if t < m1: shot(cv, t, 'ph_bed', t0, m1, z=(1.02, 1.10), off=0.6, c0=P((0.80, 0.5), (0.5, 0.5))); low(cv, t, t0 + 0.5, '拿起一部苹果手机', '在美国'); return
    bgshot(cv, t, 'ph_bed', m1, t1, 0.17); D = HIT['def']; q = on(t, D - 0.25, 0.4); r = phone(cv, PHX, PHY, PHH); srch(cv, r, t, (m2 + 0.15, m3 - 0.35), m3 + 0.05)
    side(cv, t, [('自带的浏览器', m1 + 0.2, m2, WHITE), ('输几个字', m2 + 0.02, m3, WHITE), ('出来的，是谷歌', m3 + 0.05, m4, SKY), ('你没有选过它', m4 + 0.02, m5, WHITE), ('手机替你设好了', m5 + 0.02, D - 0.35, WHITE)])
    if q > 0: z_ = pop(t, D - 0.06); big(cv, '默认选项', P(CX, 640), P(1280, 500), P(132, 168), z_[1], GOLD, GOLDG, scale=z_[0])


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('o2', w) - 0.1 for w in ('美国法院', '二零二一年', '差不多是', '光是苹果', '估计')]
    if t < m1: shot(cv, t, 'g_sign', t0, m1, z=(1.02, 1.10)); low(cv, t, HIT['pay'] - 0.05, '谷歌要付钱', '为了当这个默认选项'); return
    if t < m2: shot(cv, t, 'court3', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.1, '判决书里写着', '美国联邦法院'); return
    if t < m3:
        doc(cv, t, 'pay', m2, m3, WT('o2', '付给手机') - 0.1, dur=3.6); a = on(t, HIT['n263'] - 0.1); y = P(1186, 744); k = fade(t, m2 + 0.1, HIT['n263'] - 0.15, 0.3, 0.2)
        lower(cv, k, '付给手机厂商、运营商……', '2021 年，谷歌的分成', y=y, size=P(68, 72)); num(cv, P(56, 96), y, '263', '亿美元', a, P(150, 150), anchor='l', pre='一共'); return
    if t < m4:
        bgshot(cv, t, 'court3', m3, t1, 0.12); a = on(t, m3, 0.25); k = ease(lin(t, m3 + 0.1, m3 + 0.9)); k2 = ease(lin(t, WT('o2', '其他成本') - 0.2, WT('o2', '其他成本') + 0.4)); title(cv, '2021 年，谷歌在搜索上的花费', a, WHITE, P(320, 190), P(58, 58))
        bars(cv, [(263, '263 亿', '买默认位置', GOLD, k), (67, '其他成本加起来', '', (0.42, 0.50, 0.64), k2)], P(120, 420), P(960, 1500), P(1160, 800), P(620, 440), 263, a, size=P(72, 72), lsize=P(46, 46)); z_ = pop(t, HIT['x4'] - 0.05); big(cv, '差不多 4 倍', P(735, 1230), P(720, 410), P(84, 100), z_[1], GOLD, GOLDG, scale=z_[0]); source(cv, '美国联邦法院判决书第 289 段', a); return
    shot(cv, t, 'ap_2', m4, t1, z=(1.02, 1.12)); low(cv, t, m4 + 0.1, '光是苹果一家', te=m5); label(cv, '2022 年，付给苹果', P(56, 96) - 12, P(1050, 620), P(44, 46), GOLD_HI, on(t, m5 + 0.05), 'sans_black', 'l', shadow=0.9); num(cv, P(56, 96), P(1186, 744), '200', '亿美元', on(t, HIT['n200'] - 0.1), P(150, 150), anchor='l', pre='约')


def setpage(cv, r, t, taps, a=1.0):
    """设置页：设置 → 搜索引擎 → 换成别人。taps=(点“搜索引擎”, 点“必应”)"""
    x0, y0, x1, y1, s = r; m = 30 * s; k = on(t, taps[0] + 0.12, 0.25); u = 1 - k
    if u > 0.003:
        ink(cv, '设置', x0 + m, y0 + 110 * s, 52 * s, a * u, f='sans_black')
        for i, (ic, nm, v, c) in enumerate((('wifi', '网络', '', SKY), ('notifications', '通知', '', RED), ('search', '搜索引擎', '谷歌', (0.35, 0.55, 0.95)), ('lock', '隐私', '', TEAL), ('battery_full', '电池', '', GRN), ('info', '关于本机', '', (0.55, 0.58, 0.64)))):
            y = y0 + (225 + i * 112) * s; hl = i == 2; box(cv, x0 + m * 0.6, y - 48 * s, x1 - m * 0.6, y + 48 * s, (1.0, 0.95, 0.80) if hl else (1, 1, 1), a * u, 14 * s); box(cv, x0 + m, y - 26 * s, x0 + m + 52 * s, y + 26 * s, c, a * u, 12 * s); icon(cv, ic, x0 + m + 26 * s, y, 36 * s, WHITE, a * u); ink(cv, nm, x0 + m + 76 * s, y, 32 * s, a * u)
            if v: ink(cv, v, x1 - m - 60 * s, y, 30 * s, a * u, (0.45, 0.48, 0.54), 'r')
            icon(cv, 'chevron_right', x1 - m - 16 * s, y, 34 * s, (0.62, 0.65, 0.70), a * u)
        tapdot(cv, x0 + (x1 - x0) * 0.62, y0 + 449 * s, t, taps[0], r=34 * s)
    if k > 0.003:
        ink(cv, '搜索引擎', x0 + m, y0 + 110 * s, 52 * s, a * k, f='sans_black'); sw = on(t, taps[1] + 0.08, 0.2)
        for i, nm in enumerate(('谷歌', '雅虎', '必应', 'DuckDuckGo', 'Ecosia')):
            y = y0 + (235 + i * 116) * s; box(cv, x0 + m * 0.6, y - 50 * s, x1 - m * 0.6, y + 50 * s, (1, 1, 1), a * k, 14 * s); ink(cv, nm, x0 + m + 14 * s, y, 36 * s, a * k); c = (1 - sw) if i == 0 else sw if i == 2 else 0; icon(cv, 'check', x1 - m - 34 * s, y, 48 * s, (0.15, 0.45, 0.95), a * k * c)
        tapdot(cv, x0 + (x1 - x0) * 0.55, y0 + 467 * s, t, taps[1], r=34 * s)


def s_o3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = [WT('o3', w) - 0.1 for w in ('打开设置', '点几下', '一分钱', '那谷歌', '因为它自己')]
    if t < m4:
        bgshot(cv, t, 'ph_blue', t0, m4, 0.16); r = phone(cv, PHX, PHY, PHH); setpage(cv, r, t, (m1 + 0.75, m2 + 0.85))
        side(cv, t, [('这个设置，谁都能改', t0 + 0.4, m1, WHITE), ('打开设置，点几下', m1 + 0.02, WT('o3', '就换掉了') - 0.1, WHITE), ('就换掉了', WT('o3', '就换掉了') - 0.05, m3, GOLD), ('一分钱也不花', m3 + 0.02, m4 + 1, GOLD)], size=P(76, 84)); return
    if t < m5: shot(cv, t, 'g_logo1', m4, m5, z=(1.04, 1.12)); low(cv, t, HIT['why'] - 0.15, '还肯花这么多钱？', '那谷歌为什么'); return
    bgshot(cv, t, 'g_logo1', m5, t1, 0.12); a = on(t, m5, 0.25); d = HIT['n68']; q = WT('o3', '要是苹果') - 0.1; title(cv, '谷歌在苹果手机上的搜索量', a, WHITE, P(340, 190), P(60, 60)); ks = on(t, q); f = lin(t, d - 1.5, d + 0.1)
    X, Y0_, Y1_, w = P(300, 640), P(440, 280), P(1190, 830), P(320, 300)
    def cf(i):       # 十格：上面六格掉光，再两格是“六到八成”的不确定部分
        if i < 2: return GOLD, 1.0
        k = ease(clamp(f * 2.2 - (9 - i) * 0.14)); return (mix(GOLD, (0.30, 0.33, 0.39), k) if i >= 4 else mix(GOLD, (0.56, 0.50, 0.36), k)), 1.0 - 0.55 * k * (i >= 4)
    hotbar(cv, X, Y0_, Y1_, w, 10, a, cf); label(cv, '默认换成别人以后', P(735, 1130), P(560, 380), P(50, 56), WHITE, ks, 'sans_black'); z_ = pop(t, d - 0.15); label(cv, '少掉', P(735, 1130), P(700, 500), P(64, 66), WHITE, on(t, WT('o3', '会少掉') - 0.15), 'sans_black'); big(cv, '六到八成', P(735, 1130), P(830, 636), P(118, 150), z_[1], PINK, scale=z_[0]); source(cv, '谷歌 2020 年内部测算；见判决书第 72、75 段', a)


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('o4', w) - 0.1 for w in ('Windows', '浏览器里默认', '结果呢', '大约八成')]
    if t < m1: shot(cv, t, 'type_desk', t0, m1); low(cv, t, HIT['dull'] - 0.9, '同样是默认', '换一个地方'); return
    if t < m2: shot(cv, t, 'ms_92', m1, m2, z=(1.02, 1.09)); low(cv, t, m1 + 0.1, '自带微软的浏览器', 'Windows 电脑'); return
    bgshot(cv, t, 'ms_92', m2, t1, 0.11); a = on(t, m2, 0.25); mv = HIT['res'] + 0.35; n = 10
    if VERT: A_, B_ = (80, 330, 1000, 660), (80, 800, 1000, 1130)
    else: A_, B_ = (120, 250, 910, 700), (1010, 250, 1800, 700)
    kb = on(t, m3)
    for (x0, y0, x1, y1), s1, s2, c, k in ((A_, '必应', '微软自己的 · 默认', TEAL, a), (B_, '谷歌', '', SKY, kb)):
        card(cv, x0, y0, x1, y1, mix(c, INK, 0.87), 0.94 * k, c, r=26, w=3, glow=0.4); label(cv, s1, x0 + 44, y0 + 62, P(58, 62), WHITE, k, 'sans_black', 'l')
        if s2: label(cv, s2, x1 - 36, y0 + 62, P(40, 40), c, k, 'sans_bold', 'r')
    dx = P(84, 72)
    for i in range(n):
        xa, ya = A_[0] + P(82, 72) + i * dx, A_[1] + P(215, 280); go = i < 8; j = i; xb, yb = B_[0] + P(82, 72) + j * dx, B_[1] + P(215, 280); u = ease(lin(t, mv + 0.09 * i, mv + 0.09 * i + 0.75)) if go else 0; x, y = xa + (xb - xa) * u, ya + (yb - ya) * u - (P(0, 90) * math.sin(math.pi * u)); icon(cv, 'person', x, y, P(92, 84), mix(TEAL, SKY, u), a)
    z_ = pop(t, HIT['p80'] - 0.05); label(cv, '大约八成的搜索，还是去了谷歌', CX, P(1230, 800), P(62, 70), GOLD, z_[1], 'sans_black'); source(cv, '美国的 Windows 电脑；见判决书第 82–84 段', a)


def s_o5(cv, t, t0, t1):
    U = HIT['use']; B = P([(40, 240, 1040, 770), (40, 800, 1040, 1330)], [(60, 160, 945, 860), (975, 160, 1860, 860)]); qa = fade(t, t0, U - 0.35, 0.25, 0.25); q = on(t, U - 0.1, 0.35); dm = 1 - 0.95 * ease(lin(t, U - 0.55, U - 0.15)); deep(cv, t)
    for i, ((x0, y0, x1, y1), k, s1, s2, ts, c) in enumerate(zip(B, ('g_logo1', 'ms_sign'), ('花 263 亿美元', '默认就在自己手里'), ('去买一个默认的位置', '人却走了'), (t0 + 0.05, HIT['sideB'] - 0.35), (GOLD, TEAL))):
        k_ = on(t, ts, 0.3); panel(cv, k, t, x0, y0, x1, y1, k_, t0, t1, edge=c if t < U - 0.2 else None, z=(1.02, 1.12)); 
        if k_ > 0: h = y1 - y0; cv[int(y0):int(y1), int(x0):int(x1)] *= 1 - 0.80 * k_ * _smooth(np.clip((np.arange(int(y0), int(y1), dtype=np.float32) - y0 - h * 0.42) / (h * 0.4), 0, 1))[:, None, None]
        a2 = k_ * (1 - ease(lin(t, U - 0.55, U - 0.25))); label(cv, s1, x0 + 40, y1 - P(142, 150), P(50, 52), c, a2, 'sans_black', 'l'); label(cv, s2, x0 + 40, y1 - P(68, 70), P(70, 72), WHITE, a2 * on(t, ts + (1.6 if i == 0 else 2.0)), 'sans_black', 'l')
    cv *= dm; big(cv, '默认，', P(CX, CX), P(690, 420), P(150, 160), q, WHITE); big(cv, '到底有没有用？', CX, P(870, 620), P(136, 170), on(t, U + 0.15), GOLD, GOLDG)


def s_o6(cv, t, t0, t1):
    m = [WT('o6', w) - 0.08 for w in ('每天早上', '每天打开', '我们为什么总', '是因为它好', '还是因为', '我们根本', '一家公司', '算不算')]
    cut(cv, t, [(t0, 'station', {}), (m[0], 'cf_latte', {}), (m[1], 'phone_boy', {}), (m[2], 'hall', {}), (m[3], 'cf_art', dict(off=6)), (m[4], 'feet', {}), (m[6], 'of_open', {}), (m[7], 'tr_city', {})], t1)
    for a_, b_, s in ((t0 + 0.15, m[0], '再往大一点问'), (m[0] + 0.05, m[1], '每天买的咖啡'), (m[1] + 0.05, m[2], '每天打开的软件'), (m[2] + 0.05, m[3], '为什么总是同一个？'), (m[3] + 0.05, m[4], '是因为它好？'), (m[6] + 0.05, m[7], '一家公司靠这个赚钱')): lower(cv, fade(t, a_, b_ - 0.03, 0.2, 0.12), s)
    lower(cv, fade(t, HIT['notsel'] - 0.1, m[6] - 0.03, 0.2, 0.12), '根本没有在选？', '还是因为，我们', size=P(104, 116), grad=GOLDG, col=GOLD); lower(cv, on(t, m[7] + 0.08), '算不算有护城河？', size=P(100, 116), grad=GOLDG, col=GOLD)


def s_title(cv, t, t0, t1):
    k = on(t, t0 + 0.02, 0.23)
    if VERT:
        zoomst(cv, t, 'p3', t0, t1, snow=0.55, shade=0.0); yy = _fy[:, None, None]; cv *= 1 - 0.60 * np.exp(-((yy - 1010) / 300) ** 2)
        label(cv, '企业的护城河 · 第 17 期', CX, 800, 42, GOLD_HI, k, 'sans_bold'); big(cv, '为什么我们总是', CX, 914, 124, k); big(cv, '选择同一个产品？', CX, 1066, 128, k, GOLD, GOLDG); label(cv, '默认选项与行为惯性', CX, 1200, 54, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black')
    else:
        zoomst(cv, t, 'p3', t0, t1, z=(1.0, 1.04), snow=0.55, shade=0.0); cv *= (1 - 0.72 * _smooth(np.clip((1240 - _gx) / 500, 0, 1)))[None, :, None]
        label(cv, '企业的护城河 · 第 17 期', 110 - 14, 410, 42, GOLD_HI, k, 'sans_bold', 'l'); big(cv, '为什么我们总是', 110 - 40, 530, 120, k, anchor='l'); big(cv, '选择同一个产品？', 110 - 42, 684, 124, k, GOLD, GOLDG, 'l'); label(cv, '默认选项与行为惯性', 110 - 19, 820, 54, WHITE, on(t, t0 + 0.5, 0.4), 'sans_black', 'l')


# ───────────────── 01 雪坡上的第一道印 ─────────────────
def s_p1(cv, t, t0, t1):
    m1, m2, m3 = [WT('p1', w) - 0.1 for w in ('有人在坡顶', '你坐上去', '留下了')]; slope(cv, t, 'p1', snow=0.7 * (1 - lin(t, t0 + 2, m1)) + 0.15); low(cv, t, t0 + 0.4, '一面雪坡，没有一道印子', te=m1, **SKYT); low(cv, t, m1 + 0.3, '有人摆了一架雪橇', te=m2, **SKYT); low(cv, t, m3 + 0.05, '一道浅浅的印', '雪地上，留下了', **SKYT)


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p2', w) - 0.1 for w in ('你想都没想', '滑上一百次', '这时候', '雪橇一出发')]
    if t < m1: cut(cv, t, [(t0, 'pl_climb', dict(off=2.0)), (WT('p2', '雪橇还在') - 0.08, 'sl_old', dict(z=(1.04, 1.12), gain=0.86))], m1); low(cv, t, t0 + 0.25, '你又来了', '第二天', te=WT('p2', '雪橇还在') - 0.1); low(cv, t, WT('p2', '雪橇还在'), '雪橇还在老地方'); return
    slope(cv, t, 'p2', snow=0.15); low(cv, t, m1 + 0.1, '又顺着它滑下去', te=m2, **SKYT); low(cv, t, HIT['hun'] + 0.05, '滑成了一道深槽', '一百次以后', te=m3, **SKYT)
    I = _r3info('p2_' + _o)['pts']['better']; k = lin(t, WT('p2', '哪怕旁边') - 0.1, WT('p2', '哪怕旁边') + 1.3); a = fade(t, WT('p2', '哪怕旁边') - 0.1, t1 - 0.5, 0.3, 0.3); pts_ = [(x * W, y * H) for x, y in I]; pts_ = [p for p in pts_ if p[1] < P(1330, 900)]
    path(cv, pts_, GOLD, a, k, 6, 1.0, dash=22); low(cv, t, m3 + 0.6, '旁边有条更好的路', te=m4, **SKYT); low(cv, t, HIT['ingr'] - 0.3, '还是滑进槽里', '雪橇一出发', **SKYT)


def s_p3(cv, t, t0, t1):
    m1, m2, m3 = [WT('p3', w) - 0.1 for w in ('雪橇摆在哪儿', '那道越滑越深', '后面的每一次')]
    if t < m1: cut(cv, t, [(t0, 'ph_cafe', {}), ((t0 + m1) / 2, 'cf_serve', dict(off=3))], m1); low(cv, t, t0 + 0.2, '用一样产品', '我们'); return
    slope(cv, t, 'p3', at=0.0, snow=0.2, shade=0.45); I = _r3info('p3_' + _o)['pts']; sx, sy = I['sled'][0] * W, I['sled'][1] * H; pp = [(x * W, y * H) for x, y in I['path']]; gx, gy = min(pp, key=lambda q: abs(q[1] - P(1190, 620))); k1, k2 = on(t, m1 + 0.05), on(t, m2 + 0.05)
    for (px, py), s1, s2, c, k, kk, (lx, ly), ts in (((sx, sy), '默认选项', '第一次，别人替你选好了', GOLD, k1, 'l', P((560, 470), (820, 330)), WT('p3', '第一次') - 0.1), ((gx, gy), '习惯', '后面每一次，不用再选', SKY, k2, 'l', P((650, 1180), (1210, 600)), m3)):
        if k <= 0.003: continue
        L = layer(); line(L, (px + 24, py), (px + 24 + (lx - 30 - px - 24) * k, py + (ly - py) * k), 4); circle(L, (px, py), 15, 5); stroke_layer(cv, L, c, k, glow=0.5); w_ = P(480, 620); _shade(cv, lx - 20, ly - 60, lx + w_, ly + 110, 0.5 * k); label(cv, s1, lx - 22, ly, P(72, 84), c, k, 'sans_black', 'l'); label(cv, s2, lx - 13, ly + P(72, 80), P(40, 46), WHITE, on(t, ts), 'sans_bold', 'l')


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4 = [WT('p4', w) - 0.1 for w in ('芒格说过', '一天要做', '件件都', '谁也受不了')]
    if t < m1: shot(cv, t, 'cf_drip', t0, m1); low(cv, t, t0 + 0.2, '不用选，也有好处'); return
    if t < m2:
        shot(cv, t, 'munger', m1, m2, fit=not VERT, z=(1.02, 1.08), gain=P(0.62, 0.9)); B = HIT['brain'] - 0.3; quote(cv, P(60, 110), P(860, 300), P(1020, 1180), ['人的大脑为了节省空间，', '不大愿意改变。'], P(['The brain of man conserves programming', 'space by being reluctant to change.'], ['The brain of man conserves programming space', 'by being reluctant to change.']), '查理·芒格，《人类误判心理学》', on(t, B, 0.3), t, B, size=P(56, 62), esize=P(36, 40), hl=(1,)); return
    d = (m3 - m2) / 3; cut(cv, t, [(m2 + i * d, k, dict(off=o)) for i, (k, o) in enumerate((('cf_alarm', 1), ('cup_pour', 5), ('shop_pay', 3)))] + [(m3, 'think', {})], t1); low(cv, t, m2 + 0.1, '那么多件小事', '一天要做', te=m3); low(cv, t, m3 + 0.05, '件件都从头比较？', te=m4 + 0.1); low(cv, t, m4 + 0.12, '谁也受不了', grad=GOLDG, col=GOLD, size=P(100, 112))


def buckets(cv, t, a, lv, ks, y=None, s=None, labs=('新做的', '放了七天的'), gap=None, cx=None):
    y = y or P(720, 470); s = s or P(1.5, 1.12); g = gap or P(250, 330); cx = cx or CX
    for i in range(2): x = cx + (-g if i == 0 else g); bucket(cv, x, y, s, lv[i], a * ks[i], (RED, (0.52, 0.58, 0.68))[i], i); label(cv, labs[i], x, y + P(316, 246), P(56, 54), (GOLD, SKY)[i], a * ks[i], 'sans_black')


def s_p5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = [WT('p5', w) - 0.1 for w in ('美国的几位', '请大家吃', '有的是新做', '放了七天的', '可那些', '两种吃掉', '差不多一样')]; m0 = WT('p5', '在电影院') - 0.1; k7 = HIT['d7'] - 0.15
    if t < m2: cut(cv, t, [(t0, 'lob_walk', dict(off=1.5)), (m1, 'st_lib', {}), (m0, 'cin_aud', {})], m2); low(cv, t, t0 + 0.2, '比我们想的大', '习惯的力气', te=m1); low(cv, t, m1 + 0.05, '几位美国心理学家', te=m0); low(cv, t, m0 + 0.05, '电影院里的实验'); return
    if t < m3: shot(cv, t, 'lob_pop', m2, m3); low(cv, t, m2 + 0.05, '请大家吃爆米花'); return
    if t < m5: cut(cv, t, [(m3, 'pop', dict(z=(1.05, 1.15))), (k7 - 0.9, 'pc_1', dict(gain=0.95)), (WT('p5', '大家都说') - 0.1, 'lob_cust', {})], m5); low(cv, t, m3 + 0.05, '有的，是新做的', te=k7 - 0.9); low(cv, t, k7 - 0.85, '有的，放了七天', te=WT('p5', '大家都说') - 0.12, col=SKY); low(cv, t, WT('p5', '大家都说') - 0.05, '大家都说不喜欢', '放了七天的'); return
    deep(cv, t); a = on(t, m5, 0.25); u = ease(lin(t, m5 + 0.6, m7 + 0.1)); title(cv, '一看电影，就要吃爆米花的人', a, WHITE, P(340, 190), P(62, 62)); buckets(cv, t, a, (1 - 0.63 * u, 1 - 0.60 * u), (1, 1)); label(cv, '吃掉的，差不多一样多', CX, P(1210, 818), P(76, 76), GOLD, on(t, HIT['same'] - 0.4), 'sans_black'); source(cv, '尼尔、伍德等，2011 年；剩余高度为示意', a)


def s_p6(cv, t, t0, t1):
    m1, m2, m3 = [WT('p6', w) - 0.1 for w in ('或者请', '那些不新鲜', '不是爆米花')]; mm = WT('p6', '换到会议室') - 0.1
    if t < m1: shot(cv, t, 'mt_big', t0, m1, z=(1.02, 1.10)); low(cv, t, mm, '换到会议室里'); return
    if t < m3:
        deep(cv, t); a = on(t, m1, 0.25); u = ease(lin(t, m1 + 0.4, HIT['less'])); title(cv, '或者，换一只手拿着吃', a, WHITE, P(340, 190), P(66, 66))
        buckets(cv, t, a, (1 - 0.62 * u, 1 - 0.22 * u), (1, 1)); label(cv, '不新鲜的，明显吃得少了', CX, P(1210, 818), P(72, 76), GOLD, on(t, HIT['less'] - 0.8), 'sans_black'); source(cv, '同一批研究的另外两次实验；剩余高度为示意', a); return
    slope(cv, t, 'p6', snow=0.15); low(cv, t, m3 + 0.1, '不是爆米花变了', te=WT('p6', '是那道槽') - 0.05); low(cv, t, WT('p6', '是那道槽'), '是那道槽，断了', grad=GOLDG, col=GOLD, size=P(92, 104))


def s_p7(cv, t, t0, t1):
    m1, m2 = WT('p7', '二零零五年') - 0.1, HIT['most'] - 0.35
    if t < m1: shot(cv, t, 'mt_talk', t0, m1); low(cv, t, t0 + 0.2, '早就懂这个道理', '做生意的人'); return
    if t < WT('p7', '就有这么一句') - 0.1: shot(cv, t, 'letter', m1, m2); low(cv, t, m1 + 0.1, '谷歌写给微软的信', '2005 年'); return
    q = WT('p7', '就有这么一句') - 0.1; doc(cv, t, 'most', q, t1, m2, dur=1.2); lower(cv, on(t, m2 + 0.25), '大多数用户，不会去改默认', '2005 年，谷歌写给微软', y=P(1186, 744), size=P(74, 92), grad=GOLDG, col=GOLD)


def s_p8(cv, t, t0, t1):
    ms = [WT('p8', w) - 0.1 for w in ('它就摆在', '人已经用', '人是真的')]; m4, m5 = WT('p8', '可从外面') - 0.1, HIT['freq'] - 0.3; deep(cv, t); a = on(t, t0, 0.3); IT = (('sledding', '摆在面前', GOLD), ('footprint', '用顺手了', SKY), ('favorite', '真的想要', PINK)); u = ease(lin(t, m4 + 0.2, m5 - 0.2)); f = 1 - on(t, m4 + 0.1, 0.35)
    title(cv, '天天有人用，三种可能', a * (1 - on(t, m4, 0.3)), WHITE, P(340, 190), P(66, 70)); title(cv, '从外面看，分不出来', on(t, m4 + 0.32), WHITE, P(340, 190), P(66, 70))
    for i, ((ic, s, c), ts) in enumerate(zip(IT, ms)):
        k = on(t, ts); cc = mix(c, GOLD, u)
        if VERT: y = 520 + i * 200 + (560 + i * 160 - 520 - i * 200) * 0; x0, x1 = 80, 1000; y_ = 560 + i * 235; h = 195; xa, xb = x0 + (300 - x0) * u, x1 + (780 - x1) * u; yy = y_ + (1040 - 150 * i - y_) * u; hh = h + (150 - h) * u
        else: x_ = 390 + i * 570; w_ = 510; xa, xb = x_ - w_ / 2 + (740 - x_ + w_ / 2) * u, x_ + w_ / 2 + (1180 - x_ - w_ / 2) * u; yy = 470 + (700 - 120 * i - 470) * u; hh = 300 + (120 - 300) * u
        if k <= 0.003: continue
        g = _e.GMASK; card(cv, xa, yy - hh / 2, xb, yy + hh / 2, mix(cc, INK, 0.84 - 0.70 * u), 0.95 * k, cc, r=24 * (1 - u) + 4, w=3, glow=0.4)
        if VERT: icon(cv, ic, xa + 110, yy, 92, c, k * f); label(cv, s, xa + 210 - 22, yy, 70, WHITE, k * f, 'sans_black', 'l')
        else: icon(cv, ic, (xa + xb) / 2, yy - 52, 110, c, k * f); label(cv, s, (xa + xb) / 2, yy + 70, 66, WHITE, k * f, 'sans_black')
    label(cv, '使用频率高', CX, P(1190, 830), P(92, 92), GOLD, on(t, m5 + 0.1), 'sans_black')


def cc_phone(cv, r, t, ts, a=1.0, swipe=None):
    """手机桌面：一个自带的手电筒亮起，旁边专门装的手电筒软件变灰"""
    x0, y0, x1, y1, s = r; w = x1 - x0; k = on(t, ts, 0.25); APP = (('flashlight_on', '电筒甲'), ('flashlight_on', '电筒乙'), ('flashlight_on', '电筒丙')); d = w / 3.45; y_ = y0 + 520 * s
    ink(cv, '自己装的', x0 + 40 * s, y0 + 400 * s, 36 * s, a, (0.40, 0.43, 0.49))
    for i, (ic, nm) in enumerate(APP):
        x = x0 + w / 2 + (i - 1) * d; u = ease(lin(t, swipe + 0.10 * i, swipe + 0.10 * i + 0.4)) if swipe else 0; tile(cv, x, y_ - 70 * s * u, 52 * s, ic, mix((0.98, 0.62, 0.20), (0.62, 0.64, 0.68), k), a * (1 - u)); ink(cv, nm, x, y_ + 82 * s, 24 * s, a * (1 - u), (0.30, 0.33, 0.39), 'c')
    box(cv, x0 + 30 * s, y0 + 660 * s, x1 - 30 * s, y0 + 910 * s, (0.86, 0.88, 0.91), a * on(t, ts - 0.9), 36 * s); ink(cv, '系统自带', x0 + 60 * s, y0 + 706 * s, 34 * s, a * on(t, ts - 0.9), (0.40, 0.43, 0.49)); L = layer(); xc, yc = x0 + w / 2, y0 + 812 * s; circle(L, (xc, yc), 64 * s, fill=True); fill(cv, L, mix((0.55, 0.58, 0.64), (0.10, 0.45, 0.98), k), a * on(t, ts - 0.9)); icon(cv, 'flashlight_on', xc, yc, 74 * s, WHITE, a * on(t, ts - 0.9))


def s_p9(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = [WT('p9', w) - 0.1 for w in ('智能手机刚', '很多人都', '走夜路', '二零一三年', '从那以后', '用得再多')]
    if t < m1: deep(cv, t); big(cv, '使用频率高', CX, P(640, 400), P(140, 150), on(t, t0 + 0.1)); label(cv, '不等于', CX, P(800, 540), P(70, 70), PINK, on(t, HIT['neq'] - 0.15), 'sans_black'); big(cv, '换不掉', CX, P(970, 700), P(170, 180), on(t, WT('p9', '换不掉') - 0.1), GOLD, GOLDG); return
    if t < m4: cut(cv, t, [(m1, 'iphone_mw3', dict(z=(1.02, 1.1))), (m2, pick('fl_1', 'jobs_iphone'), {}), (m3, 'lampst', {}), (WT('p9', '找东西') - 0.05, 'walk_n', dict(off=1))], m4); low(cv, t, m1 + 0.1, '智能手机刚流行', '那几年', te=m2); low(cv, t, m2 + 0.05, '专门装个手电筒软件', '很多人', te=m3); low(cv, t, m3 + 0.05, '走夜路、找东西'); return
    bgshot(cv, t, 'iphone_mw3', m4, t1, 0.10); r = phone(cv, PHX, PHY, PHH, 1.0, (0.93, 0.94, 0.955)); cc_phone(cv, r, t, HIT['torch'] + 0.1, 1.0, HIT['swipe'] - 0.25); x0, y0, x1, y1, s = r; ink(cv, '2013', (x0 + x1) / 2, y0 + 200 * s, 150 * s, 1.0, (0.24, 0.27, 0.33), 'c', 'sans_black')
    side(cv, t, [('系统自带了手电筒', m4 + 0.9, m5, GOLD), ('不用专门去装了', m5 + 0.05, m6, WHITE), ('用得再多', m6 + 0.02, WT('p9', '换掉它') - 0.05, WHITE), ('手指一滑，就没了', WT('p9', '换掉它'), t1 + 1, GOLD)], size=P(76, 80))


def s_p10(cv, t, t0, t1):
    m1, m2, m3 = [WT('p10', w) - 0.1 for w in ('也能让公司', '只是', '要看清一家')]; q = [WT('p10', w) - 0.1 for w in ('雪橇，是谁', '把雪橇挪开', '再下一场')]
    if t < m3: cut(cv, t, [(t0, 'cafe_w', {}), (m1, 'pos', {}), (m2, 'fp_2', dict(z=(1.02, 1.12)))], m3); low(cv, t, t0 + 0.15, '是真的优势', '默认和习惯', te=m1); low(cv, t, m1 + 0.05, '也能赚到钱', te=m2); low(cv, t, HIT['snowp'] - 0.5, '可它们，印在雪上', grad=GOLDG, col=GOLD, size=P(92, 108)); return
    deep(cv, t); snowfall(cv, t, 0.25, 0.4); three(cv, t, on(t, m3, 0.25), [on(t, x) for x in q], title_='问三个问题', size=P(52, 60))
