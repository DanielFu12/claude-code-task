# 第 18 期分镜 · 04 叠伞的人，自己敢不敢跳（c1–c9）+ 05 小区门口的修车铺（g1–g8）
def s_c1(cv, t, t0, t1):
    m1, m2, m3 = M('c1', '还剩下最后', '该信谁', '这就是第三个')
    if t < m1: shot(cv, t, 'rg_2' if has('rg_2') else 'rg_1', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.2, '知道了会摔得多重', te=WT('c1', '也知道了') - 0.1); low(cv, t, WT('c1', '也知道了') - 0.05, '也知道了伞的差别'); return
    if t < m3: zoomst(cv, t, 'rig', m1, m3, z=(1.0, 1.05)); label(cv, '还剩最后一件事', CX, P(310, 176), P(62, 66), WHITE, on(t, m1 + 0.1) * (1 if VERT else 1 - on(t, m2 - 0.35, 0.3)), 'sans_black'); big(cv, '该信谁？', CX, P(430, 166), P(120, 112), on(t, m2), GOLD, GOLDG); return
    ask(cv, t, 2, on(t, m3), WT('c1', '叠伞的人') - 0.1)


def s_c2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('c2', '他们自己也', '按照传统', '背上任何', '跳下去', '他们的格言', '我保证，永远')
    if t < m1:
        k = 'rg_fold' if t < t0 + (m1 - t0) * 0.55 else 'rg_1'; shot(cv, t, k, t0 if k == 'rg_fold' else t0 + (m1 - t0) * 0.55, m1); low(cv, t, t0 + 0.3, '专门叠降落伞的兵', '美国陆军'); return
    if t < m2: shot(cv, t, 'rg_line' if has('rg_line') else 'rg_3', m1, m2, off=6.0); low(cv, t, m1 + 0.1, '自己也必须会跳伞'); return
    if t < m3: shot(cv, t, 'rg_pack' if has('rg_pack') else 'rg_3', m2, m3); low(cv, t, m2 + 0.2, '随时准备好', '按照传统'); return
    if t < m4: shot(cv, t, 'rg_pledge', m3, m4, z=P((1.0, 1.04), (1.0, 1.02)), c0=P(None, (0.5, 0.93)), shade=0.7, cap=False); cv[P(H, 645):] *= 1 - 0.9 * np.clip((np.arange(P(0, H - 645), dtype=np.float32)) / 50, 0, 1)[:, None, None]; caption(cv, 'rg_pledge', 1.0); low(cv, t, m3 + 0.05, '背上任何一位同行叠的伞', size=P(74, 84)); return
    if t < m5: shot(cv, t, 'rg_jump', m4, m5); low(cv, t, WT('c2', '连是谁叠的') - 0.1, '连是谁叠的，都不去查', col=GOLD); return
    shot(cv, t, 'rg_pledge2', m5, t1, z=(1.0, 1.05), shade=0.7); low(cv, t, m6, '我保证，永远保证', 'I will be sure — always', col=GOLD, size=P(100, 110))


def s_c3(cv, t, t0, t1):
    m1, m2, m3, m4 = M('c3', '人人都说', '只有出了事', '是自己先扛', '还是让客户')
    r3d(cv, t, 'c3', shade=0.45)
    if not VERT:      # 横版：两盏吊灯只在章节栏下露出半截，盖成墙色（右边那盏在伞撑开之前就淡掉）
        for x0, g_ in ((400, 1.0), (1330, 1 - lin(t, m2 + 1.0, m2 + 1.35))):
            if g_ > 0: m = g_ * (np.clip((130 - np.arange(130, dtype=np.float32)) / 24, 0, 1)[:, None] * np.clip(np.minimum(np.arange(190), 189 - np.arange(190)) / 30, 0, 1)[None].astype(np.float32))[..., None]; w_ = cv[131:132, x0:x0 + 190].copy(); cv[:130, x0:x0 + 190] = cv[:130, x0:x0 + 190] * (1 - m) + w_ * m * 0.75
    u = 1 - on(t, m2 - 0.3, 0.3); n = 3 if VERT else 5
    for i in range(n): x, y = pt('c3', 'p%d' % i); tag(cv, '“可靠”', x, y + P(170, 118), on(t, m1 + 0.12 * i) * u, TEAL, P(44, 44))
    label(cv, '平时，听不出真假', CX, P(310, 190), P(66, 70), WHITE, on(t, m1 + 0.4) * (1 - on(t, m2 - 0.35, 0.3)), 'sans_black'); X = P(CX, 520); label(cv, '出了事，才看得出来', X, P(1170, 220), P(66, 66), GOLD, on(t, m2 + 0.05) * (1 - on(t, m3 - 0.35, 0.3) if VERT else 1), 'sans_black')      # 竖版放台面上：上面要留给撑开的伞
    if t > m3: label(cv, '自己先扛？', P(290, 520), P(1170, 340), P(62, 64), WHITE, on(t, m3), 'sans_black'); label(cv, '还是让客户摔？', P(760, 520), P(1170, 440), P(62, 64), WHITE, on(t, m4), 'sans_black')


def share(cv, t, a, items, vmax, unit='%', ttl=None, src=None, x0=None, x1=None):
    if ttl: title(cv, ttl, a, WHITE, P(320, 190), P(60, 62))
    bars(cv, [(v, '%s%s' % (s, unit), n, c, ease(lin(t, ts, ts + 0.8))) for v, s, n, c, ts in items], x0 or P(100, 380), x1 or P(980, 1540), P(1130, 780), P(560, 410), vmax, a, size=P(92, 96), lsize=P(44, 46))
    if src: source(cv, src, a)


def s_c4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('c4', '有七个人', '是有人在', '凶手到今天', '泰诺在止痛药', '掉到了')
    if t < m1: shot(cv, t, 'chi1', t0, m1, z=(1.02, 1.1)); low(cv, t, t0 + 0.3, '芝加哥一带', '美国，1982 年'); return
    if t < m2: shot(cv, t, 'tyl1', m1, m2, z=(1.02, 1.08)); low(cv, t, m1 + 0.2, '七个人，不幸去世', '吃了泰诺牌止痛胶囊以后'); return
    if t < m4: shot(cv, t, 'pill_line', m2, min(m4, m2 + 5.6), gain=0.7); low(cv, t, m2 + 0.05, '有人在胶囊里投了毒', te=m3); low(cv, t, m3 + 0.05, '凶手，至今没有找到'); return
    bgshot(cv, t, 'vs_med', m4, t1, 0.12); share(cv, t, on(t, m4, 0.25), [(35, '35', '出事以前', (0.46, 0.56, 0.70), m4 + 0.2), (7, '7', '出事以后', RED, m5)], 35, ttl='泰诺在止痛药市场的份额', src='《时代》周刊，1983 年 10 月')


def seals(cv, t, a, ts):
    """三层密封：封口的盒子、瓶颈的塑料圈、瓶口的铝膜"""
    xs = P((230, 540, 850), (520, 960, 1400)); y = P(700, 440)
    for i, (ic, s1) in enumerate((('inventory_2', '粘死的纸盒'), ('album', '瓶颈塑料圈'), ('verified_user', '瓶口铝膜'))):
        k = on(t, ts + 0.45 * i); card(cv, xs[i] - P(140, 190), y - P(170, 170), xs[i] + P(140, 190), y + P(200, 190), (0.07, 0.085, 0.12), 0.94 * a * k, TEAL, r=24, w=3, glow=0.3); big(cv, str(i + 1), xs[i], y - P(100, 104), P(54, 56), a * k, TEAL); icon(cv, ic, xs[i], y + 10, P(120, 130), WHITE, a * k); label(cv, s1, xs[i], y + P(130, 128), P(42, 46), WHITE, a * k, 'sans_black')


def s_c5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('c5', '就决定从', '召回三千', '十个星期', '一年以后', '丢掉的客户', '论成分', '让人放心的')
    if t < m1: shot(cv, t, 'tyl2' if has('tyl2') else 'mt_big', t0, m1, z=(1.02, 1.08)); low(cv, t, WT('c5', '没有等着') - 0.1, '没有等着查清楚', '泰诺的母公司，强生'); return
    if t < m3: 
        if t < m2: shot(cv, t, 'vs_med', m1, m2); low(cv, t, m1 + 0.1, '全国的货架'); return
        shot(cv, t, 'px_belt', m2, m3); num(cv, P(56, 96), P(1186, 744), '3100', '万瓶', on(t, m2 + 0.1), P(160, 170), P(72, 80), anchor='l', pre='召回'); return
    if t < m4: bgshot(cv, t, 'pill_fac', m3, m4, 0.12); a = on(t, m3); title(cv, '十个星期以后，重新上架', a, WHITE, P(360, 190), P(66, 68)); seals(cv, t, a, WT('c5', '三层密封') - 0.2); label(cv, '三层密封的新包装', CX, P(1060, 760), P(64, 66), TEAL, on(t, WT('c5', '三层密封') - 0.1), 'sans_black'); return
    if t < m6: bgshot(cv, t, 'vs_med', m4, m6, 0.12); share(cv, t, on(t, m4, 0.25), [(35, '35', '出事以前', (0.46, 0.56, 0.70), m4 - 2), (7, '7', '出事以后', RED, m4 - 2), (29, '29', '一年以后', TEAL, WT('c5', '回到了') - 0.1)], 35, ttl='丢掉的客户，大多又回来了' if t > m5 else '泰诺的份额', src='《时代》周刊，1983 年 10 月（28.6%）', x0=P(60, 330), x1=P(1020, 1590)); return
    shot(cv, t, 'pill_blis' if t < m7 else 'family_call', m6 if t < m7 else m7, m7 if t < m7 else t1); low(cv, t, m6 + 0.1, '论成分，没有多大差别', te=m7 - 0.02); low(cv, t, m7 + 0.05, '是出事时候的做法', '让人放心的', col=GOLD)


def chuteopen(cv, t, t0, t1):
    """航天局降落伞试验：伞从收着到完全撑开，整具伞连同飞船都放进画面，四周接同色的天空"""
    off = 7.0; f = frame_of('nasa_open', t, t0, off + clamp(3.6 - (t1 - t0), -0.6, 0.4)); h_, w_ = f.shape[:2]; u = lin(t, t0, t1); s = P(0.55, 0.52) * (0.98 + 0.05 * u); ch, cw = int(h_ * s), int(w_ * s); im = cv2.resize(f, (cw, ch), interpolation=cv2.INTER_AREA)
    sky = cv2.GaussianBlur(np.concatenate([im[:, :6], im[:, -6:]], 1).mean(1, keepdims=True), (1, 0), 1, sigmaY=40); x0 = P(650, 1330) - cw // 2; y0 = P(215, 62); yy = np.clip(np.arange(H) - y0, 0, ch - 1); out = np.repeat(sky[yy], W, 1)
    yb = min(H, y0 + ch); n = yb - y0; ex = np.clip(np.minimum(np.arange(cw), cw - 1 - np.arange(cw)) / 60, 0, 1); ey = np.clip(np.minimum(np.arange(n) / 14 if y0 > 0 else 1, (ch - 1 - np.arange(n)) / 60), 0, 1); m = _smooth(ex[None] * ey[:, None])[..., None].astype(np.float32)
    out[y0:yb, x0:x0 + cw] = out[y0:yb, x0:x0 + cw] * (1 - m) + im[:n] * m
    if VERT: m = FEATH; out = out * m + out * 0.10 * (1 - m)
    cv[:] = out * (1 - SHADE); caption(cv, 'nasa_open', 1.0)


def s_c6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('c6', '也就是保险公司', '钱今天交出去', '赔款可能要', '他在二零零二', '有一家几乎', '所以他说', '是傻瓜才做', '保单买的时候', '到了要赔钱')
    if t < m1: shot(cv, t, 'buf2' if has('buf2') else 'buf1', t0, m1, z=(1.02, 1.08)); low(cv, t, t0 + 0.3, '一门卖放心的生意', '沃伦·巴菲特'); return
    if t < m2: shot(cv, t, 'hur1' if has('hur1') else 'st_tree', m1, m2, z=(1.02, 1.09)); low(cv, t, m1 - 0.3 + 0.35, '保险公司的保险', '再保险'); return
    if t < m4:
        bgshot(cv, t, 'st_wave', m2, m4, 0.16); a = on(t, m2); x0, x1, y = P(130, 300), P(950, 1620), P(760, 480); k = ease(lin(t, m3, m3 + 1.2)); garrow(cv, (x0, y), (x1, y), 0.06 + 0.94 * k, a, SKY, 9, 34); icon(cv, 'payments', x0 + 60, y - P(130, 130), P(130, 140), TEAL, a); label(cv, '今天交钱', x0 + P(100, 90), y + P(90, 84), P(56, 60), WHITE, a, 'sans_black'); q = on(t, m3 + 0.5); icon(cv, 'umbrella', x1 - 60, y - P(130, 130), P(130, 140), GOLD, q); label(cv, '赔款', x1 - P(100, 90), y + P(90, 84), P(56, 60), WHITE, q, 'sans_black'); label(cv, '一二十年', CX, y - P(70, 60), P(64, 66), GOLD, q, 'sans_black'); return
    if t < m6:
        doc(cv, t, 'brk2', m4, m6, WT('c6', '连该赔的') - 1.6, dur=1.8, cap='伯克希尔股东信，2002 年'); low(cv, t, m4 + 0.2, '写给股东的信', '2002 年', te=m5); low(cv, t, m5 + 0.05, '连该赔的，也不赔', '有一家大公司'); return
    if t < m8: doc(cv, t, 'brk', m6, m8, m6 + 0.5, dur=1.0, cap='伯克希尔股东信，2002 年'); low(cv, t, m6 + 0.2, '便宜的再保险', te=m7 - 0.02); low(cv, t, m7, '是傻瓜才做的买卖', '便宜的再保险', col=GOLD); return
    if t < m9: shot(cv, t, 'sg_pen', m8, m9, off=6.0); low(cv, t, m8 + 0.1, '买的时候，看上去都一样'); return
    chuteopen(cv, t, m9, t1); low(cv, t, WT('c6', '才知道伞') - 0.1, '才知道伞打不打得开', '到了要赔钱的那天', col=GOLD, size=P(76, 84))


def s_c7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('c7', '高田的气囊', '这种气囊', '一亿个', '三十多人', '二零一七年')
    if t < m1: shot(cv, t, 'dr_top', t0, m1); low(cv, t, t0 + 0.2, '两家公司，后来呢？'); return
    if t < m2: shot(cv, t, 'dr_night', m1, m2, z=(1.02, 1.08)); cv[P(1120, 860):P(1290, 960), P(480, 880):P(720, 1060)] *= 0.12; low(cv, t, m1 + 0.2, '有一些，炸开了', '高田的气囊'); return
    if t < m4 - 0.1: bgshot(cv, t, 'dr_night', m2, m4, 0.20); a = on(t, m2); label(cv, '全世界召回', CX, P(560, 330), P(72, 76), WHITE, a, 'sans_black'); num(cv, CX, P(760, 500), '1', '亿个', on(t, WT('c7', '全世界召回') + 0.25), P(260, 270), P(120, 130), pre='约'); source(cv, '美联社报道', a); return
    if t < m5: shot(cv, t, 'st_sea', m4 - 0.1, m5, gain=0.7); low(cv, t, m4, '三十多人，因此丧生'); return
    shot(cv, t, 'judge', m5, t1, off=8.0); low(cv, t, m5 + 0.1, '高田，申请破产', '2017 年')


def s_c8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('c8', '按它年报', '一九九七年', '二零二五年', '过去十年', '只有百分之三', '份额变大', '可是这张成绩单', '花钱买不来')
    if t < m1: shot(cv, t, 'autoliv2' if has('autoliv2') else 'autoliv1', t0, m1, z=(1.02, 1.1)); low(cv, t, t0 + 0.2, '说了“不行”的奥托立夫', '当年冒着丢订单的风险', size=P(74, 84)); return
    if t < m4:
        if t < m2 - 0.1: doc(cv, t, 'alv', m1, m2, m1 + 0.4, dur=1.0, cap='奥托立夫 2025 年年报', w=P(0.98, 0.98)); low(cv, t, m1 + 0.2, '气囊和安全带，全球市场', '它在年报里写的份额', size=P(72, 84)); return
        bgshot(cv, t, 'fc_many', m2 - 0.1, m4, 0.13); share(cv, t, on(t, m2 - 0.1, 0.25), [(27, '27', '1997 年', (0.46, 0.56, 0.70), m2 + 0.2), (44, '44', '2025 年', TEAL, m3 + 0.4)], 44, ttl='奥托立夫的全球份额', src='奥托立夫 2025 年年报，公司自己的估计'); return
    if t < m6:
        bgshot(cv, t, 'fc_arm', m4, m6, 0.13); a = on(t, m4); title(cv, '过去十年，整个行业的召回', a, WHITE, P(330, 200), P(64, 66)); X, Y, R = CX, P(740, 520), P(270, 205); L = layer(); circle(L, (X, Y), R, 60); stroke_layer(cv, L, (0.42, 0.46, 0.55), a); k = on(t, m5); L = layer(); cv2.ellipse(L, (int(X), int(Y)), (int(R), int(R)), -90, 0, 360 * 0.03 * k, 1.0, 64, cv2.LINE_AA); stroke_layer(cv, L, TEAL, a * k, glow=0.8)
        num(cv, X, Y, '3', '%', k, P(170, 160), P(80, 76), TEALG, TEAL); label(cv, '跟它有关的，只有约 3%', CX, P(1130, 810), P(60, 58), TEAL, k, 'sans_black'); source(cv, '奥托立夫 2025 年年报', a); return
    shot(cv, t, 'fc_top' if t < m7 else 'fc_hand', m6 if t < m7 else m7, m7 if t < m7 else t1); low(cv, t, m6 + 0.1, '份额变大，原因不止一个', te=m7 - 0.02); low(cv, t, m7 + 0.05, '一天一天，攒出来的', '这张成绩单', te=m8 - 0.02); low(cv, t, m8 + 0.02, '花钱买不来', '这张成绩单', col=GOLD)


def s_c9(cv, t, t0, t1):
    m1, m2 = M('c9', '它有没有出过事', '出事的时候'); zoomst(cv, t, 'rig', t0, t1, z=(1.05, 1.0), gain=0.30); two(cv, t, on(t, t0 + 0.05), [('report', '它有没有出过事？', m1), ('front_hand', '先护着的，是客户还是自己？', m2)], hd='第三问，看出事的时候')


# ── 05 修车铺 ──
def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g1', '小区门口', '你去买一壶', '哪家便宜', '可是有一天', '要换刹车片', '你就不敢')
    if t < m1: shot(cv, t, 'gr_front' if t < t0 + 2.2 else 'city_aerial', t0 if t < t0 + 2.2 else t0 + 2.2, m1); low(cv, t, t0 + 0.3, '一家你天天路过的店', '三个问题，走一遍'); return
    if t < m2: shot(cv, t, 'fix_lift', m1, m2); low(cv, t, WT('g1', '有一家修车铺') - 0.1, '有一家修车铺', '小区门口', col=GOLD); return
    if t < m4: shot(cv, t, 'wsh1' if has('wsh1') else 'fix_hood', m2, m4, z=(1.02, 1.1)); low(cv, t, m2 + 0.1, '买一壶玻璃水', te=m3); low(cv, t, m3 + 0.05, '哪家便宜，就在哪家买'); return
    if t < m5: shot(cv, t, 'dr_top', m4, m5, off=8.0); low(cv, t, WT('g1', '你一踩刹车') - 0.1, '一踩刹车，吱吱响'); return
    shot(cv, t, 'bpad2' if has('bpad2') else 'gr_brake', m5, t1, z=(1.02, 1.1)); low(cv, t, m5 + 0.05, '要换刹车片了', te=m6); low(cv, t, m6 + 0.05, '不敢只问价钱了', col=GOLD)


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4 = M('g2', '玻璃水买错', '刹车片买错', '车里坐着的', '同一家店')
    if m3 <= t < m4: shot(cv, t, 'fam_walk', m3, m4, gain=1.35); low(cv, t, m3 + 0.05, '是你，还有家里人', '车里坐着的'); return
    skyb(cv, t, t0); a = on(t, t0 + 0.05); f = ruler(cv, a, ease(lin(t, t0 + 0.1, t0 + 1.3)), top='天上', bot='地上'); title(cv, '从多高往下跳，摔的是谁？', a, GOLD, P(300, 176), P(58, 60)) if t < m4 else label(cv, '同一家店，同一个你', CX, P(300, 176), P(64, 66), GOLD, on(t, m4), 'sans_black')
    s = P(230, 200); onruler(cv, f, 0.0, 'washer', P(420, 700), s, on(t, m1) * a, '玻璃水', dash=False, size=P(56, 56)); label(cv, '最多玻璃擦不干净', P(700, 1290), f(0.0) + 44, P(44, 44), MUTE, on(t, WT('g2', '多半也就是') - 0.1), 'sans_black'); onruler(cv, f, P(0.66, 0.52), 'pad', P(400, 700), P(200, 220), on(t, m2) * a, glow=0.6 * on(t, m2)); label(cv, '刹车片', P(580, 860), f(P(0.66, 0.52)) - P(100, 110), P(56, 56), WHITE, on(t, m2) * a, 'sans_black', 'l')


def pbox(cv, x, y, w, a, s, col, sub=''):
    """刹车片的盒子（自绘，不用真实品牌）"""
    if a <= 0.003: return
    h = w * 0.62; box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(col, INK, 0.25), a, 14); box(cv, x - w / 2, y - h / 2, x + w / 2, y - h / 2 + h * 0.30, col, a, 14); label(cv, '刹车片', x, y - h * 0.35, h * 0.20, WHITE, a, 'sans_black', shadow=0); label(cv, s, x, y + h * 0.13, h * 0.22, WHITE, a, 'sans_black', shadow=0.4)


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('g3', '老板拿出两盒', '一盒印着汽车', '一盒印着刹车片', '两盒是同一家', '标准也一样', '便宜的这盒', '你又在手机', '他摇摇头', '是谁做的')
    if t < m1: ask(cv, t, 1, on(t, t0 + 0.05), t0 + 0.5); return
    if t < m2 - 0.05: shot(cv, t, 'gr_sign', m1, m2, off=2.6); low(cv, t, m1 + 0.05, '拿出两盒刹车片', '老板'); return
    if t < m7:
        bgshot(cv, t, 'fix_glove', m1, m7, 0.13); a = on(t, m2 - 0.05); xa, xb = P(285, 600), P(795, 1320); y = P(560, 380); w = P(420, 470); pbox(cv, xa, y, w, on(t, m2), '汽车的牌子', (0.25, 0.42, 0.66)); pbox(cv, xb, y, w, on(t, m3), '刹车片厂的牌子', (0.62, 0.46, 0.22)); tag(cv, '贵', xa, y + P(200, 200), on(t, m2 + 0.5), GOLD, P(54, 54)); tag(cv, '便宜', xb, y + P(200, 200), on(t, m3 + 0.5), TEAL, P(54, 54))
        k = ease(lin(t, m4, m4 + 0.7)); yf = P(960, 740); [path(cv, bez((x, y + P(250, 246)), (x, yf - 60), (CX, yf - 62)), TEAL, a, k, 6, 0.6) for x in (xa, xb)]; q = on(t, m4 + 0.5); icon(cv, 'factory', CX, yf, P(120, 110), TEAL, q); label(cv, '同一家厂，标准也一样' if t > m5 else '同一家厂', CX, yf + P(108, 96), P(56, 54), WHITE, q, 'sans_black') if t < m6 else label(cv, '便宜的这盒，够用了', CX, yf + P(108, 96), P(64, 60), GOLD, on(t, m6), 'sans_black'); return
    bgshot(cv, t, 'typing_phone', m7, t1, 0.13); r = phone(cv, P(CX, 640), P(700, 490), P(860, 720), on(t, m7)); x0, y0, x1, y1, s = r; a = on(t, m7); xm = (x0 + x1) / 2; no = on(t, m8 + 0.1); ink(cv, '刹车片 · 更便宜', x0 + 34 * s, y0 + 100 * s, 38 * s, a); pbox(cv, xm, y0 + 330 * s, (x1 - x0) * 0.78, a, '？？？', (0.52, 0.55, 0.62))
    ink(cv, '厂家：说不清', x0 + 34 * s, y0 + 580 * s, 40 * s, on(t, m9), (0.75, 0.24, 0.20)); ink(cv, '价格：最低', x0 + 34 * s, y0 + 660 * s, 40 * s, a); box(cv, x0 + 40 * s, y1 - 150 * s, x1 - 40 * s, y1 - 60 * s, mix((0.90, 0.45, 0.18), (0.62, 0.64, 0.68), no), a, 20); label(cv, '下单', xm, y1 - 105 * s, 44 * s, WHITE, a, 'sans_black', shadow=0)
    X = P(CX, 1330); label(cv, '这种行不行？', X, P(1210, 330), P(68, 76), WHITE, fade(t, WT('g3', '问他行不行') - 0.1, m8 - 0.02, 0.25, 0.2) if VERT else on(t, WT('g3', '问他行不行') - 0.1), 'sans_black'); label(cv, '“我不敢给你装。”', X, P(1210, 500), P(80, 92), GOLD, on(t, WT('g3', '我不敢') - 0.1), 'serif_semi')


def s_g4(cv, t, t0, t1):
    m1, m2, m3 = M('g4', '不是什么都', '没有差别的地方', '有差别的地方，他替你守')
    if t < m2: shot(cv, t, 'gr_cust', t0, m2); low(cv, t, m1, '不是什么都劝你买贵的', '懂行的人'); return
    zoomst(cv, t, 'two', m2, t1, z=(1.0, 1.06), gain=0.34); rows = ((m2, '没有差别的地方', '他替你省', TEAL), (m3, '有差别的地方', '他替你守', GOLD))
    for i, (ts, s1, s2, c) in enumerate(rows): y = P(520 + 420 * i, 330 + 290 * i); k = on(t, ts); label(cv, s1, CX, y, P(62, 66), WHITE, k, 'sans_black'); z = pop(t, WT('g4', s2) - 0.1); big(cv, s2, CX, y + P(140, 130), P(132, 136), z[1], c, scale=z[0])


def s_g5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g5', '刹车片装好', '他自己先', '慢慢地踩', '试了好几遍', '行了，你')
    if t < m1: ask(cv, t, 2, on(t, t0 + 0.05), t0 + 0.5); return
    cut(cv, t, [(m1, 'gr_brk2', {}), (m2, 'gr_boys' if False else 'dr_dash', dict(off=6.0)), (m3, 'dr_road', dict(off=6.0)), (m4, 'dr_mir', dict(off=2.0)), (m5, 'door_key', {})], t1)
    low(cv, t, m1 + 0.1, '没有马上把钥匙给你', '装好了', te=m2 - 0.02); low(cv, t, m2 + 0.05, '自己先坐进去，开出去', te=m3 - 0.02); low(cv, t, m3 + 0.05, '慢慢踩，用力踩', te=m4 - 0.02); low(cv, t, m4 + 0.05, '试了好几遍', te=m5 - 0.02); low(cv, t, m5 + 0.05, '“行了，你开走吧。”', col=GOLD)


def s_g6(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g6', '那天他看了', '还能再跑', '那一次，他', '可是从那天', '就不去别家')
    if t < m1: shot(cv, t, 'cal', t0, m1, gain=0.72); low(cv, t, t0 + 0.2, '半年前，你问过一次'); return
    if t < m3: shot(cv, t, 'fix_glove', m1, m3, off=7.0); low(cv, t, m2, '“还能再跑一万公里”', '他看了看，说', te=WT('g6', '先别换') - 0.1); low(cv, t, WT('g6', '先别换') - 0.05, '“先别换。”', '他看了看，说', col=GOLD); return
    if t < m4:
        bgshot(cv, t, 'diary', m3, m4, 0.14); a = on(t, m3); x0, y0, x1, y1 = P((150, 460, 930, 1060), (560, 210, 1360, 780)); box(cv, x0, y0, x1, y1, PAPER, a, 14); ink(cv, '账本', x0 + 50, y0 + 74, P(54, 54), a, f='sans_black')
        for i, (s_, v) in enumerate((('查刹车片', '0 元'), ('换刹车片', '0 元'))): y = y0 + P(200, 200) + i * P(120, 110); ink(cv, s_, x0 + 50, y, P(52, 52), a); ink(cv, v, x1 - 60, y, P(52, 52), a, (0.45, 0.48, 0.55), 'r'); L = layer(); line(L, (x0 + 40, y + 50), (x1 - 40, y + 50), 2); fill(cv, L, GRY, a)
        z = pop(t, WT('g6', '一分钱') - 0.05); ink(cv, '赚到：0', x0 + 50, y1 - 80, P(72, 72), z[1], (0.80, 0.24, 0.20), f='sans_black'); return
    shot(cv, t, 'gr_cust' if t < m5 else 'fix_hood', m4 if t < m5 else m5, m5 if t < m5 else t1); low(cv, t, m4 + 0.05, '从那天起', te=m5 - 0.02); low(cv, t, m5 + 0.05, '不去别家问价了', col=GOLD)


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g7', '把还能用的', '又正好让', '你不光不在', '信任，是', '可自己把它', '一次就够')
    if t < m1: shot(cv, t, 'fix_eng', t0, m1); low(cv, t, t0 + 0.3, '为了多赚一点', '要是有一天'); return
    if t < m2: shot(cv, t, 'gr_wheel', m1, m2); low(cv, t, m1 + 0.05, '还能用的，说成非换不可'); return
    if t < m3: shot(cv, t, 'fix_lift', m2, m3, off=8.0, gain=0.7); low(cv, t, m2 + 0.05, '又正好让你知道了'); return
    if t < m4: shot(cv, t, 'dr_fog', m3, m4, off=8.0); low(cv, t, WT('g7', '连玻璃水') - 0.1, '连玻璃水，也不来买了'); return
    deep(cv, t); a = 1.0; n = P(14, 12); k = lin(t, m4 + 0.1, WT('g7', '攒起来') + 0.3) * n; d = lin(t, m6 - 0.1, m6 + 0.5); w, h = P(520, 520), P(40, 34); yb = P(1180, 830); label(cv, '一次一次，攒起来', CX, P(330, 200), P(70, 76), WHITE, on(t, m4) * (1 - on(t, m5 - 0.3, 0.3)), 'sans_black'); label(cv, '自己弄丢，一次就够', CX, P(330, 200), P(72, 78), PINK, on(t, m5 + 0.05), 'sans_black')
    rr = np.random.default_rng(3)
    for i in range(n):
        q = ease(clamp(k - i)); r1, r2 = rr.uniform(-1, 1), rr.uniform(0, 1)
        if q <= 0.003: continue
        y = yb - i * (h + 8) - 40 * (1 - q); x = CX + r1 * 14; e = ein(clamp(d * 1.5 - 0.25 * (1 - i / n))); al = q * (1 - e); L = layer(); x2, y2 = x + r1 * 520 * e, y + (260 + 160 * r2) * e; rect(L, x2 - w / 2, y2 - h / 2, x2 + w / 2, y2 + h / 2, r=8); fill(cv, L, mix(GOLD, PAPER, 0.25 + 0.2 * (i % 2)), al)
    L = layer(); line(L, (P(140, 480), yb + h / 2 + 8), (P(940, 1440), yb + h / 2 + 8), 5); stroke_layer(cv, L, LINE, a)


def s_g8(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g8', '先看看高度', '在地上的', '在天上的', '你自己家里', '下次花钱')
    if t < m1: shot(cv, t, 'mk_cart', t0, m1); low(cv, t, t0 + 0.3, '你自己也能用'); return
    if t < m4:
        skyb(cv, t, m1); a = on(t, m1); title(cv, '花钱之前，先看高度', a, WHITE, P(310, 184), P(66, 70)); B = [(60, 400, 1020, 810), (60, 860, 1020, 1270)] if VERT else [(110, 260, 930, 830), (990, 260, 1810, 830)]; B = B[::-1] if VERT else B
        for (x0, y0, x1, y1), ts, hd, sb, its, c in zip(B, (m2, m3), ('在地上的', '在天上的'), ('放心买便宜的', '多问一句'), ((('washer', '玻璃水'), ('umbrella', '雨伞')), (('pad', '刹车片'), ('chute', '降落伞'))), (TEAL, GOLD)):
            k = on(t, ts); card(cv, x0, y0, x1, y1, mix((0.05, 0.06, 0.085), mix(c, INK, 0.86), k), 0.92 * a, mix(LINE, c, k), r=26, w=4, glow=0.4 * k); label(cv, hd, x0 + 40, y0 + 62, P(54, 56), mix(MUTE, c, k), a, 'sans_black', 'l'); label(cv, sb, x1 - 46, y0 + 62, P(50, 52), WHITE, k, 'sans_black', 'r')
            for i, (nm, s_) in enumerate(its): x = x0 + (x1 - x0) * (0.27 + 0.46 * i); spr(cv, nm, x, y0 + P(208, 280), P(170, 230), a, dim=0.6 * (1 - k)); label(cv, s_, x, y1 - P(58, 72), P(44, 48), mix(MUTE, WHITE, k), a, 'sans_black')
        return
    shot(cv, t, 'gr_lift', m4, t1, gain=0.62); y = P(720, 430); label(cv, '“你自己家里，', CX, y, P(92, 104), WHITE, on(t, m4), 'serif_semi'); label(cv, '用的是哪一种？”', CX, y + P(140, 150), P(92, 104), GOLD, on(t, WT('g8', '用的是哪') - 0.1), 'serif_semi')
