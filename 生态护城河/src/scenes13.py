# 第 13 期分镜（由 video.py exec 载入，共用其全部函数）。P(竖, 横) 给出两种画幅的坐标。
CX = W / 2; AY = P(780, 500)          # 动画区中心
APPS = [('短信', 'chat_bubble', WXC), ('日历', 'calendar_month', (0.86, 0.34, 0.32)), ('照片', 'photo_library', (0.95, 0.66, 0.26)), ('相机', 'photo_camera', (0.44, 0.48, 0.55)),
        ('视频', 'smart_display', (0.40, 0.44, 0.52)), ('股票', 'show_chart', (0.22, 0.36, 0.58)), ('地图', 'map', (0.42, 0.68, 0.46)), ('天气', 'partly_cloudy_day', (0.30, 0.58, 0.90)),
        ('时钟', 'schedule', (0.34, 0.37, 0.44)), ('计算器', 'calculate', (0.86, 0.52, 0.22)), ('备忘录', 'sticky_note_2', (0.88, 0.72, 0.30)), ('设置', 'settings', (0.48, 0.51, 0.57)),
        ('电话', 'call', WXC), ('邮件', 'mail', (0.30, 0.56, 0.92)), ('浏览器', 'explore', (0.28, 0.52, 0.86)), ('音乐', 'music_note', (0.92, 0.52, 0.24))]
MORE = ['shopping_cart', 'local_taxi', 'restaurant', 'flight', 'movie', 'sports_esports', 'fitness_center', 'school', 'local_hospital', 'account_balance', 'directions_bike', 'photo_filter',
        'translate', 'pets', 'home', 'store', 'local_shipping', 'headphones', 'brush', 'menu_book', 'hotel', 'celebration', 'videocam', 'wallet', 'casino', 'child_care', 'coffee', 'spa']
MCOL = [(0.86, 0.42, 0.34), (0.34, 0.60, 0.92), (0.90, 0.64, 0.26), (0.34, 0.74, 0.54), (0.62, 0.48, 0.88), (0.24, 0.66, 0.78), (0.90, 0.46, 0.62)]


def phone(cv, cx, cy, h, a, edge=APPLE, scr=(0.035, 0.04, 0.06)):
    """手机外框，返回屏幕区域"""
    w = h * 0.52; _e.rec_box('card', cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, '', a); L = layer(); rect(L, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r=w * 0.15); fill(cv, L, (0.11, 0.12, 0.15), a)
    m = w * 0.045; L = layer(); rect(L, cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m, r=w * 0.12); fill(cv, L, scr, a)
    L = layer(); rect(L, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill=False, w=3, r=w * 0.15); stroke_layer(cv, L, edge, 0.8 * a, glow=0.3)
    return cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m


def ring_lamps(cv, x, y, R, n, on, a, t, s=0.55, r0=1.28, icons=None, spin=0.05, col=LAMP):
    """围着星球转的灯；on 可为 0..n 的小数（已亮几盏）"""
    for i in range(n):
        an = i / n * 2 * math.pi + t * spin - math.pi / 2; k = clamp(on - i); lx, ly = x + R * r0 * math.cos(an), y + R * r0 * math.sin(an)
        if k > 0.01: lamp(cv, lx, ly, s * (0.7 + 0.3 * eback(k)), k, a * min(1, k * 2), col, False, icons[i % len(icons)] if icons else None)


def vs(cv, x, y, a, s='对', size=40): label(cv, s, x, y, size, MUTE, a, 'sans_black')


# ───────────────── 开场 ─────────────────
def s_o1(cv, t, t0, t1):
    g = WT('o1', '屏幕上只有') - 0.25
    if t < g:
        a = 1 - ease(lin(t, g - 0.2, g)); cut(cv, t, [(0, 'iphone_mw2', dict(z=(1.0, 1.10))), (WT('o1', '第一代') - 0.05, 'iphone1_b', dict(z=(1.02, 1.12)))], g)
        k = ease(lin(t, WT('o1', '二零') - 0.1, WT('o1', '二零') + 0.35)) if False else ease(lin(t, 1.45, 1.8)); lower(cv, k, '第一代 iPhone 开卖', '2007 年 6 月'); cv *= a if a < 1 else 1; return
    bgshot(cv, t, 'iphone_mw3', g, t1, 0.16); a = ease(lin(t, g, g + 0.25)); cx, cy, h = P(CX, 620), P(700, 500), P(880, 720)
    x0, y0, x1, y1 = phone(cv, cx, cy, h, a); w = x1 - x0; s = w * 0.092; gx = w / 4; n = WT('o1', '十六个')
    for i, (nm, ic, c) in enumerate(APPS):
        r, q = divmod(i, 4); px = x0 + gx * (q + 0.5); py = y0 + h * 0.10 + r * h * 0.158 if r < 3 else y1 - h * 0.13
        ts = g + 0.10 + i * (n + 0.5 - g) / 16; sc, k = pop(t, ts, 0.3); tile(cv, px, py, s * sc, ic, c, a * k, 1.0)
    cnt = sum(1 for i in range(16) if t >= g + 0.10 + i * (n + 0.5 - g) / 16); tx, ty = P(CX, 1270), P(1236, 400)
    if VERT: num(cv, CX, 1236, str(cnt), '个应用', a, 120)
    else: num(cv, tx, ty, str(cnt), '个应用', a, 170)
    b = reveal(t, 'o1', '都是出厂'); e = reveal(t, 'o1', '那时候'); f = 1 - ease(lin(t, WT('o1', '那时候') - 0.4, WT('o1', '那时候') - 0.15))
    yy = P(1340, 560); label(cv, '出厂时就全部装好', tx if not VERT else CX, yy, P(38, 46), WHITE, b * f, 'sans_bold'); label(cv, '还没有应用商店', tx if not VERT else CX, yy, P(38, 46), GOLD, e, 'sans_black')


def _wall(cv, z, a, t, cy, nmax=None):
    """应用墙：以 16 个图标为中心往外拉远；z 为单格尺寸"""
    n = 0; s = z * 0.36; cols = int(W / z) + 3; rows = int((P(1240, 880)) / z) + 3; items = []
    for r in range(-rows // 2, rows // 2 + 1):
        for c in range(-cols // 2, cols // 2 + 1): items.append((max(abs(r + 0.5), abs(c + 0.5)), r, c))
    items.sort(); yb0, yb1 = P(170, 200), P(1300, 880)      # 横版停在字幕上方
    for j, (d, r, c) in enumerate(items):
        if nmax is not None and j >= nmax: break
        x, y = CX + (c + 0.5) * z, cy + (r + 0.5) * z
        if x < -s or x > W + s or y < yb0 - s or y > yb1 + s: continue
        h_ = (r * 7 + c * 13) % 97; ic = APPS[j % 16][1] if j < 16 else MORE[h_ % len(MORE)]; col = APPS[j % 16][2] if j < 16 else MCOL[h_ % 7]
        fa = a * clamp((y - yb0) / 90 + 0.3) * clamp((yb1 - y) / 90 + 0.3)
        if s > 11: tile(cv, x, y, s, ic, mix(col, INK, 0.12), fa)
        else: tile(cv, x, y, s, None, mix(col, INK, 0.12), fa)


def s_o2(cv, t, t0, t1):
    m = WT('o2', '苹果发布的') - 0.1; a, b = xfade(t, m + 0.2, 0.5)
    if a > 0.003:
        space(cv, t); k = ease(lin(t, WT('o2', '应用商店上线') - 0.2, WT('o2', '五百个') + 0.9)); z = P(200, 170) * (1 - k) + P(66, 62) * k
        nmax = int(16 + 484 * ease(lin(t, WT('o2', '外面的') - 0.2, WT('o2', '五百个') + 0.5))); _wall(cv, z, a * ease(lin(t, t0, t0 + 0.4)), t, P(700, 500), nmax)
        cv *= 1 - 0.86 * a * ease(lin(t, WT('o2', '应用商店上线') - 0.4, WT('o2', '应用商店上线') + 0.05)) * np.exp(-((_fy - P(700, 500)) / P(270, 240)) ** 4)[:, None, None]
        q, r = xfade(t, WT('o2', '一开始有') + 0.1); w1 = reveal(t, 'o2', '应用商店上线')
        big(cv, '应用商店上线', CX, P(680, 480), P(118, 124), a * q * w1); label(cv, '2008 年 7 月', CX, P(570, 366), 42, GOLD, a * w1 * q, 'sans_bold')
        num(cv, CX, P(690, 490), str(nmax), '个应用', a * r, P(170, 180)); label(cv, '外面的开发者，也能来做了', CX, P(850, 650), 42, WHITE, a * r, 'sans_bold')
    if b > 0.003:
        i = cut(cv, t, [(m, 'nasa_us', dict(z=(1.22, 1.3), c0=(0.5, 1.0))), (WT('o2', '围绕应用商店') + 0.05, 'nasa_asia', dict(off=0.0, z=(1.22, 1.3), c0=(0.5, 1.0))), (WT('o2', '全球加起来') - 0.11, 'nasa_eu', dict(off=0.0, z=(1.22, 1.3), c0=(0.5, 1.0)))], t1, 1.0); cv *= b      # 靠下取景，裁掉原片顶上的英文标签和台标；三段都在素材自带的切点之前换镜头
        k = reveal(t, 'o2', '围绕应用商店'); y = P(1060, 610); cv *= 1 - 0.62 * k * np.exp(-((_fy - y) / P(260, 250)) ** 4)[:, None, None]
        if t < WT('o2', '超过') - 0.45: pass
        kk = reveal(t, 'o2', '超过', 0.35); label(cv, '2025 年，围绕苹果应用商店发生的生意', CX, y - P(150, 150), P(42, 46), WHITE, k, 'sans_bold', shadow=0.9)
        num(cv, CX, y, '1.4', '万亿美元', kk, P(190, 210), P(76, 84), pre='超过'); label(cv, '苹果委托 Analysis Group 的研究，2026 年 6 月发布', CX, y + P(150, 160), 28, (0.80, 0.82, 0.86), kk, 'sans_med', shadow=0.9)


def s_o3(cv, t, t0, t1):
    a1, a2, a3, a4, a5 = WT('o3', '它不缺钱') - 0.05, WT('o3', '全世界') - 0.05, WT('o3', '二零一零') - 0.1, WT('o3', '二零一三') - 0.1, WT('o3', '前后花了') - 0.1
    cut(cv, t, [(t0, 'ms_92', dict(z=(1.02, 1.08))), (a1, 'ms_air', dict(z=(1.05, 1.15))), (a2, 'office2', {}), (a3, 'wp7_street', dict(z=(1.03, 1.12))), (a4, 'lumia_hand', dict(z=(1.0, 1.08))), (a5, 'lumia_black', dict(z=(1.05, 1.14)))], t1)
    lower(cv, fade(t, t0 + 0.2, a1, 0.3, 0.2), '微软也做过手机系统', y=P(1090, 690)); lower(cv, fade(t, a1, a2, 0.3, 0.2), '不缺钱，不缺名气')
    lower(cv, fade(t, a2 + 0.3, a3, 0.3, 0.2), 'Windows', '全世界大多数电脑，装的都是'); lower(cv, fade(t, a3 + 0.1, a4, 0.3, 0.2), 'Windows Phone', '2010 年推出'); lower(cv, fade(t, a4 + 0.1, a5, 0.3, 0.2), '收购诺基亚手机业务', '2013 年宣布')
    k = reveal(t, 'o3', '七十九', 0.35)
    if t > a5: num(cv, P(56, 96), P(1190, 750), '79', '亿美元', k, P(170, 180), anchor='l', pre='约'); label(cv, '微软 2015 财年年报口径：扣除随公司带来的现金', P(45, 85), P(1296, 860), 28, (0.86, 0.87, 0.88), k, 'sans_med', 'l', shadow=0.9)


def s_o4(cv, t, t0, t1):
    m = WT('o4', '二零一七') - 0.1; a, b = xfade(t, m + 0.15, 0.5)
    if a > 0.003:
        bgshot(cv, t, 'lumia_front', t0, m, 0.15); x0, x1 = P(110, 330), P(970, 1590); y = P(560, 400); h = P(150, 130); w = x1 - x0; en = a * ease(lin(t, t0, t0 + 0.4))
        label(cv, '收购花了约', x0 - 12, y - h / 2 - 46, 40, WHITE, en, 'sans_bold', 'l'); label(cv, '79 亿美元', x1 + 12, y - h / 2 - 48, 50, GOLD, en, 'sans_black', 'r')
        card(cv, x0, y - h / 2, x1, y + h / 2, mix(GOLD, INK, 0.25), en, None, r=14)
        k = ease(lin(t, WT('o4', '亏掉了') - 0.2, WT('o4', '七十五') + 0.5)); w2 = w * 75 / 79 * k
        if k > 0.01: L = layer(); rect(L, x0, y - h / 2, x0 + w2, y + h / 2, r=min(14, w2 / 2)); fill(cv, L, (0.52, 0.13, 0.12), en)
        if k > 0.3: L = layer(); [line(L, (x0 + i, y + h / 2 - 6), (x0 + i + h - 12, y - h / 2 + 6), 3) for i in range(10, int(w2 - h), 34)]; _g = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, (0.75, 0.24, 0.20), 0.45 * en * lin(k, 0.3, 0.6)); _e.GMASK = _g
        kk = reveal(t, 'o4', '七十五', 0.35); num(cv, CX, y + P(280, 230), '75', '亿美元', a * kk, P(180, 170), grad=REDG, col=RED, pre='亏掉约')
        label(cv, '约为收购成本的 95%', CX, y + P(430, 370), P(48, 48), WHITE, a * ease(lin(t, WT('o4', '七十五') + 0.75, WT('o4', '七十五') + 1.1)), 'sans_black'); source(cv, '微软 2015 财年年报（收购成本已扣除随公司带来的现金）', a)
    if b > 0.003:
        shot(cv, t, 'belfiore', m, t1, 1.0, (1.0, 1.06)); cv *= b; t2 = WT('o4', '我们给开发者') - 0.1
        quote(cv, P(56, 96), P(764, 440), P(1024, 1130), ['我们给开发者付过钱，', '也替他们写过应用，', '可用户太少，大多数公司', '觉得不值得投入。'], ['“Paid money.. wrote apps 4 them.. but volume', 'of users is too low for most companies to invest.”'], '微软副总裁 乔·贝尔菲奥雷，2017 年 10 月（推文）', b * ease(lin(t, t2 - 0.5, t2)), t, t2, size=P(46, 40), esize=P(33, 28), hl=(2,))


def s_o5(cv, t, t0, t1):
    q = WT('o5', '一件产品') - 0.15; space(cv, t); f = 1 - 0.0; k1 = ease(lin(t, t0 + 0.1, WT('o5', '变成了') + 0.8)); k2 = reveal(t, 'o5', '另一部', 0.5)
    ax, ay, R = P(CX, 560), P(520, 430), P(225, 235); bx, by = P(CX, 1360), P(1130, 430); dk = 1 - ease(lin(t, q - 0.35, q)); ap = ease(lin(t, t0, t0 + 0.5)); mv = ease(lin(t, q - 0.2, q + 0.7))
    if t < q:
        planet(cv, ax, ay, R, t * 0.05, 0.06 + 0.94 * k1, ap * dk, (0.40, 0.60, 0.95), t=t); ring_lamps(cv, ax, ay, R, 12, 12 * k1, ap * dk, t, 0.62, 1.30, [APPS[i][1] for i in (0, 2, 6, 15)] + MORE[:8])
        planet(cv, bx, by, R * P(0.70, 1), t * 0.05, 0.04, k2 * dk, (0.45, 0.48, 0.56), seed=9, t=t)
        ka = reveal(t, 'o5', '变成了一个', 0.3) * dk; kb = k2 * dk
        label(cv, '一部手机，变成了一个世界', ax, ay + R + P(140, 150), P(44, 42), GOLD, ap * ka, 'sans_black'); label(cv, '背后站着微软，却一直冷冷清清', bx, by + R * P(0.70, 1) + P(56, 150), P(42, 40), MUTE, kb, 'sans_black')
    else:
        planet(cv, CX, P(700, 500), P(330, 330), t * 0.05, 0.10 + 0.35 * lin(t, q, t1), ease(lin(t, q, q + 0.4)), (0.40, 0.60, 0.95), t=t)
        k = ease(lin(t, q + 0.05, q + 0.4))
        if VERT: big(cv, '一件产品，', CX, 620, 118, k); big(cv, '如何变成一个世界？', CX, 780, 100, reveal(t, 'o5', '如何变成'), GOLD, GOLDG)
        else: big(cv, '一件产品，如何变成一个世界？', CX, 500, 116, k, WHITE)


def s_title(cv, t, t0, t1):
    space(cv, t); u = lin(t, t0, t1); sc = 1 + 0.10 * (1 - eout(u * 1.6)); lit = ease(lin(t, t0, t0 + 1.6)); out = 1 - ease(lin(t, t1 - 0.35, t1 - 0.05)) if False else 1.0
    planet(cv, CX, P(690, 470), P(400, 380) * sc, 0.6 + t * 0.05, 0.25 + 0.75 * lit, out, (0.40, 0.60, 0.95), t=t)
    cv *= 1 - 0.60 * np.exp(-((_fy - P(740, 520)) / P(230, 190)) ** 2)[:, None, None]
    k = ease(lin(t, t0 + 0.02, t0 + 0.25)); label(cv, '企业的护城河 · 第 13 期', CX, P(530, 330), P(40, 42), GOLD_HI, k, 'sans_bold')
    if VERT: big(cv, '一件产品，', CX, 660, 132, k); big(cv, '如何变成一个世界？', CX, 822, 110, k, GOLD, GOLDG)
    else: big(cv, '一件产品，如何变成一个世界？', CX, 490, 124, k, GOLD, GOLDG)
    label(cv, '生 态 与 标 准', CX, P(966, 640), P(48, 48), WHITE, ease(lin(t, t0 + 0.5, t0 + 0.9)), 'sans_black')


# ───────────────── 01 世界，是别人造出来的 ─────────────────
def s_p1(cv, t, t0, t1):
    m = WT('p1', '一部分，是手机') - 0.15; a, b = xfade(t, m + 0.1, 0.4)
    if a > 0.003: cut(cv, t, [(t0, 'phone_boy', {})], m); cv *= a; lower(cv, a * reveal(t, 'p1', '买到的是什么'), '你买到的，是什么？')
    if b > 0.003:
        bgshot(cv, t, 'wp_various', m, t1, 0.15); py, ph = P(560, 430), P(560, 540); px = P(CX, 960 - 440 * ease(lin(t, WT('p1', '另一部分') - 0.5, WT('p1', '另一部分') + 0.1))); phone(cv, px, py, ph, b); label(cv, '9:41', px, py - ph * 0.26, P(76, 72), WHITE, b, 'sans_light', shadow=0); L = layer(); rect(L, px - ph * 0.07, py + ph * 0.44, px + ph * 0.07, py + ph * 0.44 + 6, r=3); fill(cv, L, MUTE, b)
        label(cv, '手机本身', px, py + ph / 2 + 50, 44, WHITE, b, 'sans_black'); its = [('应用', 'apps', '应用', SKY), ('配件', 'headphones', '配件', TEAL), ('服务', 'support_agent', '各种服务', GOLD)]
        k0 = reveal(t, 'p1', '另一部分')
        if VERT: label(cv, '＋', CX, 965, 60, GOLD, b * k0, 'sans_black'); label(cv, '别人为它做的东西', CX, 1312, 50, GOLD, b * k0, 'sans_black')
        else: label(cv, '＋', 860, 430, 70, GOLD, b * k0, 'sans_black'); label(cv, '别人为它做的东西', 1310, py + ph / 2 + 50, 44, GOLD, b * k0, 'sans_black')
        for i, (s, ic, w, c) in enumerate(its):
            sc, k = pop(t, WT('p1', w) - 0.1); x, y = P(CX + (i - 1) * 290, 1310), P(1100, 215 + i * 188)
            if VERT: tile(cv, x, y, 70 * sc, ic, mix(c, INK, 0.25), b * k)
            else: tile(cv, 1130, y, 70 * sc, ic, mix(c, INK, 0.25), b * k)
            label(cv, s, x if VERT else 1240, y + P(0, 0) if not VERT else 1100, 48, WHITE, 0 if VERT else b * k, 'sans_black', 'l')
            if VERT: label(cv, s, x, 1212, 42, WHITE, b * k, 'sans_black')


def s_p2(cv, t, t0, t1):
    space(cv, t); ap = ease(lin(t, t0, t0 + 0.4)); x, y, R = P(CX, 620), P(760, 500), P(250, 240); n0 = WT('p2', '互补品越多') - 0.1; on = 4 * ease(lin(t, t0, t0 + 1.0)) + 10 * ease(lin(t, n0, n0 + 2.2)); lit = 0.10 + 0.9 * on / 14
    planet(cv, x, y, R, t * 0.06, lit, ap, t=t); ring_lamps(cv, x, y, R, 14, on, ap, t, 0.66, 1.34, [APPS[2][1], 'headphones', 'shopping_cart', 'movie', 'map', 'sports_esports', 'music_note', 'restaurant', 'local_taxi', 'menu_book', 'watch', 'wallet', 'flight', 'school'])
    k = reveal(t, 'p2', '互补品'); k2 = ease(lin(t, n0, n0 + 0.4))
    if VERT: big(cv, '互补品', CX, 290, 104, k, GOLD, GOLDG); label(cv, '别人造的灯越多，这颗星球越亮', CX, 1270, 44, WHITE, k2, 'sans_black')
    else: big(cv, '互补品', 1350, 380, 128, k, GOLD, GOLDG); label(cv, '别人造的灯越多，', 1350, 540, 52, WHITE, k2, 'sans_black'); label(cv, '这颗星球越亮', 1350, 616, 52, WHITE, k2, 'sans_black')


def s_p3(cv, t, t0, t1):
    a1, a2, a3 = WT('p3', '一九七五') - 0.1, WT('p3', '第二年') - 0.1, WT('p3', '两种录像带') - 0.1
    k0 = 'vhs_play' if has('vhs_play') else 'tv_old'
    cut(cv, t, [(t0, 'tv_old', dict(off=0.2)), (a1, 'beta_vcr', dict(z=(1.03, 1.12))), (a2, 'jvc_vcr', dict(z=(1.03, 1.12))), (a3, 'vhs_beta', dict(z=(1.0, 1.04)))], t1)
    lower(cv, fade(t, t0 + 0.3, a1, 0.3, 0.2), '五十年前的录像机大战'); lower(cv, fade(t, a1 + 0.1, a2, 0.3, 0.2), 'Betamax', '1975 年 · 索尼'); lower(cv, fade(t, a2 + 0.1, a3, 0.3, 0.2), 'VHS', '1976 年 · JVC')
    b = fade(t, a3 + 0.2, t1, 0.3, 0.1)
    if t > a3:
        if VERT: chip(cv, '上：Betamax', 604, 262, b, GOLD, 40); chip(cv, '下：VHS', 604, 1296, b, SKY, 40)
        else: chip(cv, 'Betamax', 420, 300, b, GOLD, 40); chip(cv, 'VHS', 420, 640, b, SKY, 40)


def s_p4(cv, t, t0, t1):
    m1, m2, m3 = WT('p4', '几年下来') - 0.1, WT('p4', '更关键的') - 0.1, WT('p4', '一九八四') - 0.45; a, b, d, c = seq(t, [m1 + 0.15, m2 + 0.15, m3 + 0.15])
    if a > 0.003:
        cut(cv, t, [(t0, 'beta_vcr', dict(z=(1.12, 1.04))), (WT('p4', 'VHS') - 0.1, 'jvc_vcr', dict(z=(1.12, 1.03)))], m1); cv *= a; w = WT('p4', 'VHS')
        lower(cv, a * fade(t, t0 + 0.2, w - 0.1, 0.3, 0.2), '起步早，一开始画质也更好', '索尼 Betamax', size=P(70, 80)); lower(cv, a * ease(lin(t, w, w + 0.3)), '录得更久', 'JVC VHS')
    if b > 0.003:
        bgshot(cv, t, 'beta_prod', m1, m2, 0.16); x0, x1, yb = P(110, 330), P(970, 1590), P(1000, 760); u = ease(lin(t, m1, m2 - 0.1)); A, B = [], []
        for i in range(61):
            s = i / 60; x = x0 + (x1 - x0) * s; base = yb - P(560, 460) * (0.12 + 0.80 * s); w_ = 26 * math.sin(s * 15); A.append((x, base - w_ - 8)); B.append((x, base + w_ + 8))
        L = layer(); line(L, (x0, yb), (x1, yb), 2); line(L, (x0, yb), (x0, yb - P(620, 520)), 2); stroke_layer(cv, L, LINE, b); path(cv, A, GOLD, b, u, 7); path(cv, B, SKY, b, u, 7)
        chip(cv, 'Betamax', x0 + 170, yb - P(480, 400), b, GOLD, 34); chip(cv, 'VHS', x0 + 362, yb - P(480, 400), b, SKY, 34) if not VERT else chip(cv, 'VHS', x0 + 362, yb - 480, b, SKY, 34)
        label(cv, '两边的技术，互有领先', CX, yb + 70, P(48, 50), WHITE, b, 'sans_black'); label(cv, '示意', x1, yb - 30, 26, MUTE, b, anchor='r')
    if d > 0.003: shot(cv, t, 'vhs_play', m2, m3, 1.0, off=6.0); cv *= d; lower(cv, d * ease(lin(t, m2 + 0.35, m2 + 0.7)), '一起做、一起卖的公司', '伙伴', size=P(74, 84))
    if c > 0.003:
        bgshot(cv, t, 'jvc_vcr', m3, t1, 0.15); label(cv, '1984 年，谁的伙伴多？', CX, P(260, 170), P(52, 54), WHITE, c, 'sans_black'); k = lin(t, WT('p4', '一九八四') - 0.1, WT('p4', '四十') + 0.6); k2 = lin(t, WT('p4', '十来') - 0.4, WT('p4', '十来') + 0.3)
        def fac(x, y, s, col, aa):
            L = layer(); rect(L, x - s, y - s * 0.3, x + s, y + s); fpoly(L, [(x - s, y - s * 0.3), (x - s, y - s), (x - s * 0.3, y - s * 0.3), (x - s * 0.3, y - s), (x + s * 0.4, y - s * 0.3), (x + s * 0.4, y - s), (x + s, y - s * 0.3)]); fill(cv, L, col, aa)
        for i in range(40):
            r, q = divmod(i, P(8, 10)); x, y = P(155 + q * 110, 210 + q * 74), P(508 + r * 94, 430 + r * 92); kk = clamp(k * 40 - i); fac(x, y + 6 * (1 - kk), P(32, 26), SKY, c * kk)
        for i in range(12):
            r, q = divmod(i, P(8, 6)); x, y = P(155 + q * 110, 1190 + q * 74), P(1140 + r * 96, 430 + r * 92); kk = clamp(k2 * 12 - i); fac(x, y + 6 * (1 - kk), P(32, 26), GOLD, c * kk)
        num(cv, P(140, 180), P(390, 310), '%d' % round(40 * k), '家公司', c * ease(lin(k, 0.05, 0.2)), P(92, 100), anchor='l', grad=BLUEG, col=SKY, pre='VHS '); num(cv, P(140, 1160), P(1050, 310), '12', '家', c * ease(lin(k2, 0.2, 0.6)), P(92, 100), anchor='l', pre='Betamax ')
        source(cv, '纽约大学斯特恩商学院案例', c)


def s_p5(cv, t, t0, t1):
    m = WT('p5', '一九八八') - 0.15; a, b = xfade(t, m + 0.1, 0.4)
    if a > 0.003:
        bgshot(cv, t, 'rental_sc', t0, m, 0.16); N = [('厂家多', None, '厂家多了', 'factory'), ('录像机多', 'jvc_vcr', '录像机就多', None), ('电影多', 'rental_sc', '就多进', None), ('买的人多', 'rental_bw', '就更愿意', None)]
        pw, ph = P(400, 430), P(330, 262); pos = [(P(290, 480), P(440, 290)), (P(790, 1440), P(440, 290)), (P(790, 1440), P(1010, 704)), (P(290, 480), P(1010, 704))]
        for i, (s, im, w, ic) in enumerate(N):
            sc, k = pop(t, WT('p5', w) - 0.12); x, y = pos[i]; k *= a; yy = y - P(26, 24)
            if im: panel(cv, im, t, x - pw / 2, yy - ph / 2, x + pw / 2, yy + ph / 2, k, t0, m, mix(GOLD, INK, 0.3))
            else: card(cv, x - pw / 2, yy - ph / 2, x + pw / 2, yy + ph / 2, (0.09, 0.11, 0.15), k, mix(GOLD, INK, 0.3)); icon(cv, ic, x, yy, 150, SKY, k)
            label(cv, s, x, yy + ph / 2 + 40, 44, WHITE, k, 'sans_black')
        cxs = [((pos[0][0] + pw / 2 + 14, pos[0][1] - 24), (pos[1][0] - pw / 2 - 14, pos[1][1] - 24)), ((pos[1][0], pos[1][1] + ph / 2 + P(58, 60)), (pos[2][0], pos[2][1] - ph / 2 - P(44, 36))), ((pos[2][0] - pw / 2 - 14, pos[2][1] - 24), (pos[3][0] + pw / 2 + 14, pos[3][1] - 24)), ((pos[3][0], pos[3][1] - ph / 2 - P(44, 36)), (pos[0][0], pos[0][1] + ph / 2 + P(58, 60)))]
        ws = [WT('p5', '录像机就多') - 0.4, WT('p5', '就多进') - 0.4, WT('p5', '电影多了') - 0.1, WT('p5', '就更愿意') + 0.7]
        for (p0, p1), tt in zip(cxs, ws): garrow(cv, p0, p1, ease(lin(t, tt, tt + 0.4)), a, GOLD, 6, 20)
        big(cv, 'VHS', P(CX, 960), P(712, 480), P(76, 100), a * reveal(t, 'p5', '就更愿意'), GOLD, GOLDG) if not VERT else None
        if VERT: caption(cv, 'rental_sc', a)
        else: caption(cv, 'rental_sc', a)
    if b > 0.003:
        bgshot(cv, t, 'beta_vcr', m, t1, 0.16); y = P(860, 580); xl, xr = P(270, 480), P(810, 1440); sc = P(2.2, 2.3); u = ease(lin(t, WT('p5', '连索尼') + 0.2, WT('p5', '也开始') + 0.6)); label(cv, '1988 年', CX, P(300, 170), P(56, 54), GOLD, b, 'sans_black')
        for x, nm, c in ((xl, 'Betamax', GOLD), (xr, 'VHS', SKY)): outlet(cv, x, y, sc, b, c); label(cv, nm, x, y + P(120, 116), P(56, 56), c, b, 'sans_black')
        lx = xl + (xr - xl) * u; ly = y - (34 + 29) * sc - 6 - P(210, 140) * math.sin(math.pi * u); lamp(cv, lx, ly, sc, 1 - 0.8 * math.sin(math.pi * u), b, ic=None); label(cv, '索尼', lx, ly, 34 * sc * 0.62, INK, b, 'sans_black', shadow=0)
        label(cv, 'Betamax 的东家，也加入了 VHS', CX, P(1130, 830), P(54, 54), WHITE, b * ease(lin(u, 0.7, 1)), 'sans_black')


def sockets(cv, y, xs, s, a, col=SKY): [outlet(cv, x, y, s, a, col) for x in xs]


def s_p6(cv, t, t0, t1):
    m = WT('p6', '做机器的') - 0.15; bgshot(cv, t, 'pcb2', t0, t1, 0.13); ap = ease(lin(t, t0, t0 + 0.4)); yb = P(960, 660); xs = [P(200, 420) + i * P(340, 540) for i in range(3)]; k1 = reveal(t, 'p6', '同一套规格')
    card(cv, P(70, 200), yb - P(84, 80), P(1010, 1720), yb + P(84, 80), (0.07, 0.10, 0.15), ap * k1, SKY, r=24)
    for i, x in enumerate(xs): outlet(cv, x, yb, P(1.9, 1.75), ap * k1, SKY, gap=6 * P(2.4, 2.2))
    k2 = reveal(t, 'p6', '标准'); label(cv, '同一套规格 ＝ 标准', CX, yb + P(150, 136), P(54, 54), SKY, ap * k2, 'sans_black')
    for i, (s, ic, w, c) in enumerate((('做机器的', 'factory', '做机器的', LAMP), ('出电影的', 'movie', '出电影的', LAMP), ('开店的', 'storefront', '开店的', LAMP))):
        ts = WT('p6', w) - 0.2; k = eout(lin(t, ts, ts + 0.45)); sc = P(2.4, 2.2); ly = yb - (34 + 29) * sc - 10 - 260 * (1 - k); on = ease(lin(t, ts + 0.4, ts + 0.65))
        lamp(cv, xs[i], ly, sc, on, ap * min(1, k * 2), c, True, ic); label(cv, s, xs[i], ly - 34 * sc - 44, 44, WHITE, ap * on, 'sans_black')
    k3 = reveal(t, 'p6', '互相带动'); 
    for i in range(2): path(cv, bez((xs[i] + 70, yb - P(330, 300)), ((xs[i] + xs[i + 1]) / 2, yb - P(430, 380)), (xs[i + 1] - 70, yb - P(330, 300))), GOLD, 0) 
    big(cv, '这就是生态', CX, P(330, 190), P(96, 92), reveal(t, 'p6', '这就是生态'), GOLD, GOLDG)


def ppl(cv, x, y, s, col, a): icon(cv, 'person', x, y, s, col, a)


def s_p7(cv, t, t0, t1):
    space(cv, t); m = WT('p7', '生态多了') - 0.15; ap = ease(lin(t, t0, t0 + 0.4)); y1, y2 = P(500, 310), P(980, 680); xl, xr = P(230, 480), P(850, 1440)
    label(cv, '第 06 期 · 网络效应', P(CX, 960), y1 - P(150, 130), 40, SKY, ap, 'sans_bold'); ppl(cv, xl, y1, P(170, 160), WHITE, ap); ppl(cv, xr, y1, P(170, 160), WHITE, ap); L0 = [(xl + 110, y1 - 22), (xr - 110, y1 - 22)]; L1 = [(xr - 110, y1 + 22), (xl + 110, y1 + 22)]
    k = reveal(t, 'p7', '人带来人'); path(cv, L0, SKY, ap, k, 5); path(cv, L1, SKY, ap, k, 5); flow(cv, L0, t, WHITE, ap * k, 4); flow(cv, L1, t, WHITE, ap * k, 4)
    label(cv, '人带来人', CX, y1 + 84, 52, WHITE, ap * k, 'sans_black')
    b = ease(lin(t, m, m + 0.4)); label(cv, '这一期 · 生态', CX, y2 - P(210, 170), 40, GOLD, b, 'sans_bold'); ppl(cv, xl, y2, P(170, 160), WHITE, b); ppl(cv, xr, y2, P(170, 160), WHITE, b); k1 = reveal(t, 'p7', '人带来东西'); k2 = reveal(t, 'p7', '东西再带来')
    lamp(cv, CX, y2 - 10, P(2.3, 2.1), k1, b, plug=False, ic='apps'); A = [(xl + 110, y2), (CX - 100, y2)]; B = [(CX + 100, y2), (xr - 110, y2)]
    garrow(cv, *A, k1, b, GOLD, 6); garrow(cv, *B, k2, b, GOLD, 6); flow(cv, A, t, GOLD_HI, b * k1, 3); flow(cv, B, t, GOLD_HI, b * k2, 3)
    label(cv, '人带来东西，东西再带来人', CX, y2 + P(170, 146), 52, GOLD, b * k2, 'sans_black')


def s_p8(cv, t, t0, t1):
    space(cv, t); ap = ease(lin(t, t0, t0 + 0.4)); m = WT('p8', '而是看') - 0.1; k = ease(lin(t, m, m + 0.4)); xl, xr = P(CX, 520), P(CX, 1400); y1, y2 = P(420, 430), P(1010, 430); R = P(170, 210)
    planet(cv, xl, y1, R, t * 0.05, 0.05, ap, (0.45, 0.48, 0.56), seed=9, t=t); [tile(cv, xl + (i - 2) * P(84, 96), y1, P(34, 40), 'inventory_2', (0.34, 0.37, 0.44), ap * ease(lin(t, WT('p8', '你自己做了') + i * 0.15, WT('p8', '你自己做了') + i * 0.15 + 0.25))) for i in range(5)]
    label(cv, '你自己做了多少样', xl, y1 + R + P(54, 80), 46, MUTE, ap, 'sans_black'); strike(cv, xl, y1 + R + P(54, 80), P(400, 400), ease(lin(t, m - 0.3, m + 0.1)), ap)
    planet(cv, xr, y2, R, t * 0.05, 0.1 + 0.9 * lin(t, m, m + 1.8), k, t=t); ring_lamps(cv, xr, y2, R, 10, 10 * lin(t, m + 0.2, m + 2.2), k, t, P(0.62, 0.72), 1.36, MORE); label(cv, '别人愿不愿意，在上面做东西', xr, y2 + R + P(142, 160), P(50, 48), GOLD, k, 'sans_black')


SEVEN = [('视频', 'movie'), ('电视', 'tv'), ('手机', 'call'), ('体育', 'sports_soccer'), ('汽车', 'directions_car'), ('云', 'cloud'), ('金融', 'account_balance')]
def s_p9(cv, t, t0, t1):
    m0, m = WT('p9', '当年的') - 0.1, WT('p9', '从视频') - 0.2; a, b = xfade(t, m + 0.1, 0.4)
    if a > 0.003: cut(cv, t, [(t0, 'leeco1', dict(z=(1.02, 1.12))), (m0, 'leeco_tv', dict(z=(1.02, 1.10)))], m); cv *= a; lower(cv, a * fade(t, t0 + 0.2, m0, 0.3, 0.2), '最容易看错的一点')      # 发布会照片上本来就有字，不再压标题
    if b > 0.003:
        bgshot(cv, t, 'leeco_sp', m, t1, 0.17); x, y, R = CX, P(720, 470), P(210, 190); planet(cv, x, y, R, t * 0.04, 0.22, b, (0.75, 0.42, 0.42), seed=9, t=t); big(cv, '乐视', x, y, P(80, 76), b)
        ks = ['视频', '电视', '手机', '体育', '汽车']; tw = [WT('p9', k_) for k_ in ks] + [WT('p9', '七个'), WT('p9', '七个') + 0.25]; st = WT('p9', '大多是自己') - 0.05
        for i, (s, ic) in enumerate(SEVEN):
            an = -math.pi / 2 + i / 7 * 2 * math.pi; rr = P((350, 420), (560, 290)); lx, ly = x + rr[0] * math.cos(an), y + rr[1] * math.sin(an); sc, k = pop(t, tw[i] - 0.1)
            L = layer(); p0 = (x + (R + 12) * math.cos(an), y + (R + 12) * math.sin(an)); 
            tile(cv, lx, ly - 14, P(62, 54) * sc, ic, (0.52, 0.22, 0.22), b * k, 1.0); label(cv, s, lx, ly + P(76, 66), 38, WHITE, b * k, 'sans_black')
        label(cv, '七个“子生态”，大多是自己的业务', CX, P(1290, 884), P(48, 48), GOLD, b * ease(lin(t, st, st + 0.4)), 'sans_black')


def s_p10(cv, t, t0, t1):
    m1, m2, m3 = WT('p10', '二零二零') - 0.12, WT('p10', '乐视的失败') - 0.12, WT('p10', '东西主要靠') - 0.12
    if t < m1:
        mq = WT('p10', '资金跟不上') - 0.35; qa, qb = xfade(t, mq + 0.1, 0.4)
        if qa > 0.003: shot(cv, t, 'leeco1', t0, mq, 1.0, (1.62, 1.45), c0=P((0.24, 0.42), (0.3, 0.42))); cv *= qa; lower(cv, qa * ease(lin(t, t0 + 0.3, t0 + 0.6)), '一封内部信', '2016 年 11 月')
        if qb > 0.003: bgshot(cv, t, 'leeco_sp', mq, m1, 0.24); cv *= qb; quote(cv, P(70, 300), P(560, 280), P(1010, 1620), ['资金跟不上，各个业务各跑各的，', '“没有形成真正的生态化反”。'], [], '贾跃亭内部信，2016 年 11 月（前半句为转述）', qb, t, mq + 0.3, RED, P(54, 60), hl=(1,))
        return
    if t < m2: shot(cv, t, 'szse_bell', m1, m2, 1.0, (1.04, 1.12)); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.5)), '乐视网从深交所摘牌', '2020 年 7 月', size=P(74, 84)); return
    a = ease(lin(t, m2, m2 + 0.35)); space(cv, t); k3 = ease(lin(t, m3, m3 + 0.4)); xl, xr, y, R = P(CX, 540), P(CX, 1380), P((420, 1010), (420, 420)), P(180, 215); f0 = 1 - ease(lin(t, m3 - 0.35, m3 - 0.05))
    big(cv, '失败的原因，不止一个', CX, P(620, 420), P(80, 92), a * f0); label(cv, '可有一点很清楚', CX, P(770, 560), 48, GOLD, reveal(t, 'p10', '可有一点') * f0, 'sans_black')
    if k3 > 0.003:
        planet(cv, xl, y[0], R, t * 0.05, 0.12, k3, (0.75, 0.42, 0.42), seed=9, t=t)
        for i in range(7): tile(cv, xl + (i - 3) * P(112, 96), y[0] + (i % 2) * 34 - 17, P(42, 36), SEVEN[i][1], (0.52, 0.22, 0.22), k3)
        kk = reveal(t, 'p10', '那是摊子大'); label(cv, '自己造的：摊子大', xl, y[0] + R + 60, 50, RED, k3 * kk, 'sans_black'); kb = reveal(t, 'p10', '不是生态')
        planet(cv, xr, y[1], R, t * 0.05, 0.1 + 0.9 * kb, k3 * max(0.25, kb), t=t); ring_lamps(cv, xr, y[1], R, 10, 10 * lin(t, WT('p10', '不是生态') - 0.2, WT('p10', '不是生态') + 0.6), k3, t, 0.66, 1.36, MORE); label(cv, '别人造的：才是生态', xr, y[1] + R + P(146, 160), 50, GOLD, k3 * kb, 'sans_black')


def s_p11(cv, t, t0, t1):
    space(cv, t); m = WT('p11', '还要问') - 0.1; a, b = xfade(t, m + 0.1, 0.4); planet(cv, CX, P(1500, 1180), P(560, 640), t * 0.03, 0.75, 1.0, t=t, gain=0.8)
    if VERT: big(cv, '有了生态，', CX, 560, 108, a * ease(lin(t, t0 + 0.2, t0 + 0.6))); big(cv, '就有了护城河吗？', CX, 710, 108, a * reveal(t, 'p11', '就有了'), GOLD, GOLDG)
    else: big(cv, '有了生态，就有了护城河吗？', CX, 400, 108, a * ease(lin(t, t0 + 0.2, t0 + 0.6)), GOLD, GOLDG)
    label(cv, '还要问三个问题', CX, P(270, 170), P(56, 54), WHITE, b, 'sans_black')
    for i, w in enumerate(('别人愿意', '造好的东西', '钱，')):
        sc, k = pop(t, WT('p11', w) - 0.12); y = P(440 + i * 190, 310 + i * 168); qcard(cv, i, P(90, 470), y - P(72, 64), P(990, 1450), y + P(72, 64), b * k, 1.0, P(58, 56))



# ───────────────── 02 第一问：别人愿意来造吗？ ─────────────────
def qhead(cv, i, t, t0, a=1.0, y=None):
    """问题章开头：大号问题"""
    k = ease(lin(t, t0, t0 + 0.4)) * a; y = y or P(560, 400); c = QCOL[i]; L = layer(); r = P(60, 56); circle(L, (CX, y - P(170, 150)), r, fill=True); fill(cv, L, c, k)
    label(cv, str(i + 1), CX, y - P(172, 152), r * 1.25, INK, k, 'sans_black', shadow=0); s = QS[i]
    if VERT and len(s) > 7 and i != 1:
        a_, b_ = ('别人愿意', '来造吗？') if i == 0 else ('钱，', '留在谁手里？'); big(cv, a_, CX, y, 116, k); big(cv, b_, CX, y + 146, 116, k)
    else: big(cv, s, CX, y + P(40, 10), P(116, 116), k)


def recap(cv, i, items, t, a, y=None, size=None):
    """章末小结：两条标准"""
    y = y or P(560, 360); size = size or P(50, 54); label(cv, '第%s问，看什么' % '一二三'[i], CX, y - P(150, 130), P(42, 42), QCOL[i], a, 'sans_black')
    for j, (s, ts) in enumerate(items):
        k = ease(lin(t, ts - 0.1, ts + 0.3)) * a; yy = y + j * P(170, 160); w = P(930, 1040); card(cv, CX - w / 2, yy - P(64, 62), CX + w / 2, yy + P(64, 62), mix(QCOL[i], INK, 0.93), 0.8 * a * (1 - k), mix(QCOL[i], INK, 0.55), glow=0); card(cv, CX - w / 2, yy - P(64, 62), CX + w / 2, yy + P(64, 62), mix(QCOL[i], INK, 0.86), 0.92 * k, QCOL[i], glow=0.4)
        icon(cv, 'check_circle', CX - w / 2 + 62, yy, 60, QCOL[i], k); label(cv, s, CX - w / 2 + 116 - size * 0.35, yy, size, WHITE, k, 'sans_black', 'l')


def s_a1(cv, t, t0, t1):
    m = WT('a1', '开发者') - 0.1
    if t < m: shot(cv, t, 'code_js', t0, m); cv *= 0.42; qhead(cv, 0, t, t0 + 0.25, 1 - ease(lin(t, m - 0.2, m)) * 0); return
    m2 = WT('a1', '先要算一笔账') - 0.1; cut(cv, t, [(m, 'code_back2', {}), (m2, 'code_note', {})], t1); lower(cv, fade(t, m + 0.1, m2, 0.3, 0.2), '大多不是来帮忙，是来做生意', size=P(70, 84))
    cv *= 1 - 0.35 * ease(lin(t, m2, m2 + 0.3)); y = P(560, 380); ticks(cv, P(150, 620), y, [('有没有人用？', WT('a1', '做出来') - 0.1), ('能不能赚到钱？', WT('a1', '有人用能不能') + 0.35)], t, 1.0, P(68, 72), P(170, 160), GOLD, 'question_mark')
    label(cv, '开发者先算的账', P(CX, CX), y - P(160, 130), 42, GOLD, ease(lin(t, m2 + 0.1, m2 + 0.4)), 'sans_black')


def s_a2(cv, t, t0, t1):
    a1, a2, m, m2 = WT('a2', '那一点四') - 0.1, WT('a2', '外卖') - 0.1, WT('a2', '九成以上') - 0.25, WT('a2', '第十期') - 0.1; m3 = WT('a2', '别人有钱赚') - 0.1
    if t < m:
        cut(cv, t, [(t0, 'iphone1_b', dict(z=(1.05, 1.14))), (a1, 'shop_phone', {}), (WT('a2', '网购') + 0.35, 'parcel_ring', dict(off=2.6)), (a2, 'parcel_load', dict(off=0.6)), (WT('a2', '出行') - 0.05, 'shibuya', dict(off=1.0))], m)
        lower(cv, fade(t, t0 + 0.2, a1, 0.3, 0.2), '这笔账，算得过来', '苹果应用商店'); lower(cv, fade(t, a1 + 0.1, m, 0.3, 0.1), '网购、外卖、出行', '1.4 万亿美元里的大头'); return
    if t >= m3: shot(cv, t, 'coins', m3, t1, off=1.0); lower(cv, ease(lin(t, m3 + 0.1, m3 + 0.4)), '有钱赚，才愿意一直来'); return
    bgshot(cv, t, 'shop_phone', m, m3, 0.15); a = ease(lin(t, m, m + 0.3)); k = lin(t, WT('a2', '九成以上') - 0.1, WT('a2', '佣金') + 0.1); n = 100; x0, y0, d = P(150, 260), P(400, 215), P(80, 60)
    for i in range(n):
        r, q = divmod(i, 10); x, y = x0 + (q + 0.5) * d, y0 + (r + 0.5) * d; kk = clamp(k * 100 - i); g = i < 90; L = layer(); s = d * 0.38; rect(L, x - s, y - s, x + s, y + s, r=8)
        fill(cv, L, mix((0.13, 0.14, 0.18), GOLD if g else (0.44, 0.24, 0.24), kk), a)
    x, y = P(CX, 1330), P(1240, 0)
    if VERT: num(cv, CX, 300, '90%', '以上', a, 130); label(cv, '的金额，苹果没有抽佣金', CX, 1250, 48, WHITE, a, 'sans_black'); source(cv, '苹果委托 Analysis Group 的研究，2026 年 6 月', a)
    else: num(cv, 1330, 370, '90%', '以上', a, 170); label(cv, '的金额，苹果没有抽佣金', 1330, 520, 50, WHITE, a, 'sans_black'); source(cv, '苹果委托 Analysis Group 的研究，2026 年 6 月', a)
    k2 = ease(lin(t, m2, m2 + 0.4)); label(cv, '抽成主要针对数字商品（见第 10 期）', P(CX, 1330), P(1296, 640) if not VERT else 1310 - 0, 34, (0.95, 0.62, 0.56), k2 * a if not VERT else 0, 'sans_bold')


def s_a3(cv, t, t0, t1):
    m1, m2, m3 = WT('a3', '它上市时') - 0.1, WT('a3', '用户少') - 0.12, WT('a3', '当时很火') - 0.12; a, b, c, d = seq(t, [m1 + 0.1, m2 + 0.1, m3 + 0.1], 0.4)
    if a > 0.003: cut(cv, t, [(t0, 'wp7_street', dict(z=(1.12, 1.03)))], m1); cv *= a; lower(cv, a * ease(lin(t, t0 + 0.2, t0 + 0.5)), '这笔账，却算不过来', 'Windows Phone')
    if b > 0.003:
        bgshot(cv, t, 'wp_htc', m1, m2, 0.16); x0, x1, y = P(130, 380), P(950, 1540), P(700, 470); k = ease(lin(t, m1 + 0.2, m1 + 1.7)); L = layer(); line(L, (x0, y), (x1, y), 4); stroke_layer(cv, L, LINE, b); path(cv, [(x0, y), (x1, y)], GOLD, b, k, 8)
        for x, s, s2, kk, col in ((x0, '2008 年 7 月', '苹果应用商店', 1, APPLE), (x1, '2010 年 10 月', 'Windows Phone', ease(lin(k, 0.85, 1)), WINC)):
            L = layer(); circle(L, (x, y), 16, fill=True); fill(cv, L, col, b * kk); an = 'l' if x == x0 else 'r'; dx = -12 if an == 'l' else 12; label(cv, s2, x + dx - (16 if an == 'l' else -16), y - 84, P(42, 46), WHITE, b * kk, 'sans_black', an); label(cv, s, x + dx - (16 if an == 'l' else -16), y + 66, 36, MUTE, b * kk, 'sans_bold', an)
        num(cv, CX, y + P(230, 200), '2', '年多', b * ease(lin(k, 0.8, 1)), P(150, 150), pre='晚了')
    if c > 0.003:
        space(cv, t); x, y, r = CX, P(700, 480), P(300, 265); A, B = (x, y - r), (x, y + r); kk = [reveal(t, 'a3', '用户少'), reveal(t, 'a3', '开发者不愿意来'), reveal(t, 'a3', '应用少'), reveal(t, 'a3', '用户更不', pre=0.35)]
        planet(cv, x, y, P(125, 140), t * 0.05, 0.05, c, (0.45, 0.48, 0.56), seed=9, t=t); w = P(215, 230)
        pts = lambda a0, a1: [(x + P(1.15, 1.7) * r * math.sin(math.radians(q)), y - r * math.cos(math.radians(q))) for q in np.linspace(a0, a1, 30)]
        path(cv, pts(P(42, 35), P(138, 145)), RED, c, kk[1], 6); path(cv, pts(P(222, 215), P(318, 325)), RED, c, kk[3], 6)
        for (px, py), s, k_ in ((A, '用户少', max(kk[0], 0)), (B, '应用少', kk[2])): card(cv, px - 150, py - 52, px + 150, py + 52, (0.16, 0.07, 0.08), c * k_, RED, r=52); label(cv, s, px, py, 52, WHITE, c * k_, 'sans_black')
        xa = P(1.15, 1.7) * r
        for (u, v), sd, kq in ((('开发者', '不愿意来'), 1, kk[1]), (('用户', '更不愿意来'), -1, kk[3])):
            for j_, w_ in enumerate((u, v)): label(cv, w_, x + sd * (xa + P(-24, 40)), y - 30 + 54 * j_, P(34, 38), WHITE, c * kq, 'sans_black', P('r', 'l') if sd > 0 else P('l', 'r'))
    if d > 0.003:
        shot(cv, t, 'wp_ru', m3, t1, 1.0, (1.04, 1.12)); cv *= 0.55 * d; x, y = CX, P(560, 330); sc, k = pop(t, m3 + 0.1); tile(cv, x, y, P(92, 84) * sc, 'photo_camera', (0.80, 0.32, 0.52), d * k); label(cv, 'Instagram', x, y + P(150, 140), P(62, 64), WHITE, d * k, 'sans_black')
        chip(cv, '测试版', x + P(150, 140), y - P(96, 90), d * reveal(t, 'a3', '才给它'), GOLD, 34, solid=True); label(cv, '2013 年 11 月，才上 Windows Phone', x, y + P(250, 240), P(46, 48), GOLD, d * reveal(t, 'a3', '到二零一三'), 'sans_black')


def s_a4(cv, t, t0, t1):
    space(cv, t); ap = ease(lin(t, t0, t0 + 0.4)); m = WT('a4', '造不出') - 0.2; x, y, R = P(CX, 600), P(560, 450), P(220, 225); on = ease(lin(t, WT('a4', '花钱') - 0.1, WT('a4', '花钱') + 0.5)) * (1 - 0.94 * ease(lin(t, m, m + 1.0)))
    planet(cv, x, y, R, t * 0.05, 0.05 + 0.25 * on, ap, (0.40, 0.55, 0.85), seed=9, t=t)
    for i in range(5):
        an = -math.pi / 2 + (i - 2) * 0.62; lx, ly = x + R * 1.34 * math.cos(an), y + R * 1.34 * math.sin(an); lamp(cv, lx, ly, P(0.95, 0.95), on * (0.8 + 0.2 * math.sin(t * 9 + i * 2) * (1 if t > m else 0)), ap, plug=False, ic=MORE[i])
    label(cv, '花钱请来几个应用', P(CX, 1330), P(1010, 390), P(56, 58), GOLD, ap * reveal(t, 'a4', '花钱'), 'sans_black'); k = ease(lin(t, m, m + 0.4))
    label(cv, '造不出一门', P(CX, 1330), P(1130, 530), P(56, 58), WHITE, ap * k, 'sans_black'); label(cv, '值得长期做的生意', P(CX, 1330), P(1216, 614), P(56, 58), WHITE, ap * k, 'sans_black')


def s_a5(cv, t, t0, t1):
    m0, m = WT('a5', 'Unity') - 0.1, WT('a5', '从第二年') - 0.15
    if t < m:
        cut(cv, t, [(t0, 'gamer_kb', {}), (m0, 'gdc1', dict(z=(1.03, 1.12))), (WT('a5', '二零二三') - 0.1, 'gdc2', dict(z=(1.12, 1.04)))], m); lower(cv, fade(t, t0 + 0.2, m0, 0.3, 0.2), '来了，也可能被气走')
        lower(cv, fade(t, m0 + 0.1, WT('a5', '二零二三') - 0.1, 0.3, 0.2), 'Unity', '游戏引擎'); lower(cv, ease(lin(t, WT('a5', '二零二三'), WT('a5', '二零二三') + 0.3)), 'Unity 突然宣布', '2023 年 9 月'); return
    bgshot(cv, t, 'code_back', m, t1, 0.18); a = ease(lin(t, m, m + 0.3)); ks = WT('a5', '每多一次') - 0.2; n = int(max(0, (t - ks) * 9)); y = P(440, 330)
    label(cv, '达到一定规模后', CX, P(290, 180), 46, WHITE, a, 'sans_black'); xl, xr = P(290, 560), P(790, 1360); pw, ph = P(400, 460), P(420, 370); yc = P(640, 455)
    card(cv, xl - pw / 2, yc - ph / 2, xl + pw / 2, yc + ph / 2, (0.08, 0.10, 0.14), a, SKY); icon(cv, 'download', xl, yc - P(90, 76), 120, SKY, a); label(cv, '游戏多一次安装', xl, yc + P(30, 24), 40, WHITE, a, 'sans_black'); num(cv, xl, yc + P(130, 112), '+%d' % n, '次', a * ease(lin(t, ks, ks + 0.3)), 76, grad=BLUEG, col=SKY)
    k2 = ease(lin(t, WT('a5', '开发者就要') - 0.2, WT('a5', '开发者就要') + 0.2)); card(cv, xr - pw / 2, yc - ph / 2, xr + pw / 2, yc + ph / 2, (0.15, 0.08, 0.08), a * k2, RED); icon(cv, 'receipt_long', xr, yc - P(90, 76), 120, RED, a * k2); label(cv, '开发者多交一笔钱', xr, yc + P(30, 24), 40, WHITE, a * k2, 'sans_black'); num(cv, xr, yc + P(130, 112), '+%d' % n, '笔', a * k2, 76, grad=REDG, col=RED)
    garrow(cv, (xl + pw / 2 + 12, yc), (xr - pw / 2 - 12, yc), k2, a, RED, 6); source(cv, 'Unity 公司公告，2023 年 9 月 12 日', a)


def s_a6(cv, t, t0, t1):
    space(cv, t); ap = ease(lin(t, t0, t0 + 0.35)); x, y, R = P(CX, 560), P(560, 450), P(230, 230); go = lin(t, t0 + 0.3, WT('a6', '首席') + 0.4); planet(cv, x, y, R, t * 0.05, 0.95 - 0.8 * go, ap, t=t)
    for i in range(12):
        u = ease(lin(go * 1.5, i * 0.08, i * 0.08 + 0.6)); an = i / 12 * 2 * math.pi + 0.05 * t; rr = R * (1.32 + 1.0 * u); a_ = ap * (1 - ease(lin(u, 0.55, 1.0))); lamp(cv, x + rr * math.cos(an), y + rr * math.sin(an), P(0.7, 0.7), 1 - 0.7 * u, a_ * (1 - ease(lin(y + rr * math.sin(an), y + R * 1.40, y + R * 1.55))) * ease(lin(y + rr * math.sin(an), P(150, 110), P(210, 170))), plug=True, ic=MORE[i])
    label(cv, 'Unity 游戏引擎', P(CX, 560), P(960, 840), P(54, 46), WHITE, ap, 'sans_black'); E_ = [('2023.9.12', '宣布收费', t0 + 0.2, MUTE), ('2023.10.9', '首席执行官离任', WT('a6', '首席') - 0.1, RED), ('2024.9.12', '收费彻底取消', WT('a6', '第二年') - 0.1, TEAL)]
    for i, (d, s, ts, c) in enumerate(E_):
        k = ease(lin(t, ts, ts + 0.35)) * ap; yy = P(1085 + i * 96, 300 + i * 160); xx = P(150, 1080); L = layer(); circle(L, (xx, yy), 12, fill=True); fill(cv, L, c, k); label(cv, d, xx + 24, yy, P(38, 42), c, k, 'sans_bold', 'l'); label(cv, s, xx + P(270, 310), yy, P(46, 54), WHITE, k, 'sans_black', 'l')


def s_a7(cv, t, t0, t1): bgshot(cv, t, 'gdc2', t0, t1, 0.24); recap(cv, 0, [('别人能不能赚到钱', WT('a7', '别人在你')), ('规矩会不会说变就变', WT('a7', '你定的规矩'))], t, ease(lin(t, t0, t0 + 0.35)))


# ───────────────── 03 第二问：容易搬走吗？ ─────────────────
def move_lamps(cv, t, u, a, y=None, n=6, dim2=False):
    """灯从左边星球拔下，插到右边星球照样亮"""
    y = y or P(700, 470); R = P(165, 185); xl, xr = P(260, 480), P(820, 1440); planet(cv, xl, y, R, t * 0.05, 0.9 - 0.8 * u, a, t=t); planet(cv, xr, y, R, t * 0.05, 0.08 + 0.85 * u, a, (0.55, 0.50, 0.85), seed=9, t=t)
    for i in range(n):
        an = -math.pi / 2 + (i - (n - 1) / 2) * 0.46; f = ease(lin(u * 1.35, (n - 1 - i) * 0.06, (n - 1 - i) * 0.06 + 0.7)); p0 = (xl + R * 1.42 * math.cos(an), y + R * 1.42 * math.sin(an)); p2 = (xr + R * 1.42 * math.cos(an), y + R * 1.42 * math.sin(an))
        px, py = bez(p0, ((p0[0] + p2[0]) / 2, min(p0[1], p2[1]) - P(170, 130)), p2, 41)[int(f * 40)]; lamp(cv, px, py, P(0.78, 0.8), 1 - 0.75 * math.sin(math.pi * f), a, plug=False, ic=MORE[i])
    return xl, xr, y, R


def s_b1(cv, t, t0, t1):
    m1, m2 = WT('b1', '接着是') - 0.1, WT('b1', '要是换个') - 0.1
    if t < m1: cut(cv, t, [(t0, 'office1', {}), (WT('b1', '东西也造好') - 0.1, 'code_back2', {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '人来了，东西也造好了'); return
    if t < m2: shot(cv, t, 'moving', m1, m2, off=0.6); cv *= 0.42; qhead(cv, 1, t, m1 + 0.1); return
    space(cv, t); a = ease(lin(t, m2, m2 + 0.35)); u = lin(t, WT('b1', '换个地方'), WT('b1', '东西再多') + 0.1); move_lamps(cv, t, u, a); label(cv, '换个地方照样亮，就留不住人', CX, P(1090, 800), P(54, 54), WHITE, a * reveal(t, 'b1', '照样能用'), 'sans_black')


def s_b2(cv, t, t0, t1):
    m1, m2, m3 = WT('b2', '难搬的') - 0.12, WT('b2', '苹果手表') - 0.1, WT('b2', '在苹果商店') - 0.12; a, b, c = seq(t, [m1 + 0.1, m3 + 0.1], 0.4)
    def two(aa, l, r_): 
        for x, s, cc in ((P(270, 560), '苹果手机', APPLE), (P(810, 1360), '安卓手机', TEAL)): phone(cv, x, P(640, 440), P(620, 560), aa, cc); label(cv, s, x, P(1000, 762), 44, WHITE, aa, 'sans_black')
    if a > 0.003:
        bgshot(cv, t, 'phone_boy', t0, m1, 0.15); two(a, 0, 0); k = reveal(t, 'b2', '安卓和苹果')
        for x, kk in ((P(270, 560), ease(lin(t, WT('b2', '微信') - 0.1, WT('b2', '微信') + 0.3))), (P(810, 1360), k)): tile(cv, x, P(530, 350), P(66, 60), 'chat', WXC, a * kk, lab='微信', lsize=32); tile(cv, x, P(760, 540), P(66, 60), 'music_note', (0.20, 0.22, 0.28), a * kk, lab='抖音', lsize=32)
        label(cv, '搬得走', CX, P(1130, 850), P(62, 60), TEAL, a * reveal(t, 'b2', '照样能用'), 'sans_black')
    if b > 0.003:
        cut(cv, t, [(m1, 'watch1', dict(z=(1.0, 1.08))), (m2 + 0.2, 'watch_ip', dict(z=(1.05, 1.13)))], m3); cv *= b; lower(cv, b * fade(t, m1 + 0.1, m2 + 0.1, 0.3, 0.2), '难搬的，是另一些'); lower(cv, b * ease(lin(t, m2 + 0.3, m2 + 0.6)), '要配 iPhone 才能用', '苹果手表')
    if c > 0.003:
        bgshot(cv, t, 'iphone1_b', m3, t1, 0.15); two(c, 0, 0); xl, xr = P(270, 560), P(810, 1360); u = ease(lin(t, WT('b2', '换到安卓') - 0.1, WT('b2', '换到安卓') + 0.7)); y = P(610, 430)
        tile(cv, xl, y, P(76, 70), 'menu_book', (0.90, 0.64, 0.26), c); label(cv, '已付费', xl, y + P(130, 116), 38, GOLD, c, 'sans_black'); k = reveal(t, 'b2', '一般要重新买')
        garrow(cv, (P(425, 740), y), (P(655, 1180), y), u, c, RED, 6); tile(cv, xr, y, P(76, 70), 'menu_book', (0.90, 0.64, 0.26), c * ease(lin(u, 0.7, 1)), 0.0); label(cv, '重新买', xr, y + P(130, 116), 42, RED, c * k, 'sans_black'); label(cv, '搬不走', CX, P(1130, 850), P(62, 60), RED, c * k, 'sans_black')


def s_b3(cv, t, t0, t1):
    m = WT('b3', '这里面') - 0.12; a, b = xfade(t, m + 0.1, 0.4)
    if a > 0.003:
        shot(cv, t, 'buffett_2015', t0, m, 1.0, (1.0, 1.07), c0=(0.48, 0.3), fit=not VERT); cv *= a; t2 = WT('b3', '给一个') - 0.1
        quote(cv, P(56, 1130), P(872, 230), P(1024, 1860), ['给一个苹果用户 1 万美元，', '条件是收走他的 iPhone，以后再也不能买，', '他是不会答应的。'] if VERT else ['给一个苹果用户 1 万美元，', '条件是收走他的 iPhone，', '以后再也不能买，', '他是不会答应的。'], ['“If you’re an Apple user and somebody offers', 'you $10,000 … you’re not going to take it.”'], '巴菲特，2023 年 4 月接受 CNBC 采访（大意）', a * ease(lin(t, t2 - 0.4, t2 + 0.1)), t, t2, size=P(44, 46), esize=P(32, 32), hl=(2,) if VERT else (3,))
    if b > 0.003:
        bgshot(cv, t, 'moving', m, t1, 0.24); y = P(560, 380)
        for i, (s, w, ic, c) in enumerate((('产品好用', '有产品好用', 'thumb_up', TEAL), ('搬家太麻烦', '也有搬家', 'local_shipping', GOLD))):
            sc, k = pop(t, WT('b3', w) - 0.1); xx, yy = P(CX, CX + (i * 2 - 1) * 330), P(480 + i * 400, 440); icon(cv, ic, xx, yy, P(170, 180) * sc, c, b * k); label(cv, s, xx, yy + P(150, 170), P(58, 60), WHITE, b * k, 'sans_black')


def s_b4(cv, t, t0, t1):
    m0, m, m2 = WT('b4', '二零零六') - 0.1, WT('b4', '有了它') - 0.12, WT('b4', '不过') - 0.12
    if t < m: cut(cv, t, [(t0, 'nv_ces', dict(z=(1.02, 1.10))), (m0, 'nv_card2', dict(z=(1.04, 1.14)))], m); lower(cv, fade(t, t0 + 0.15, m0, 0.3, 0.2), '英伟达'); lower(cv, ease(lin(t, m0 + 0.1, m0 + 0.4)), 'CUDA', '2006 年推出的开发工具', size=P(110, 120), grad=GOLDG, col=GOLD); return
    bgshot(cv, t, 'nv_card2', m, t1, 0.17); a = ease(lin(t, m, m + 0.3)); xs = P((CX, CX, CX), (400, 960, 1520)); y0 = P(420, 440); card(cv, CX - P(200, 190), P(600, 340), CX + P(200, 190), P(780, 540), mix(NVC, INK, 0.72), a, NVC); label(cv, '显卡', CX, P(690, 440), P(68, 72), WHITE, a, 'sans_black')
    k1 = reveal(t, 'b4', '画游戏画面'); k2 = reveal(t, 'b4', '科学计算'); xl, yl = P(230, 380), P(1010, 440); xr, yr = P(850, 1540), P(1010, 440); icon(cv, 'sports_esports', xl, yl, 150, SKY, a * k1); label(cv, '游戏画面', xl, yl + 120, 46, WHITE, a * k1, 'sans_black'); icon(cv, 'science', xr, yr, 150, GOLD, a * k2); label(cv, '科学计算', xr, yr + 120, 46, WHITE, a * k2, 'sans_black')
    if VERT: garrow(cv, (450, 800), (290, 900), k1, a, SKY, 6); garrow(cv, (630, 800), (790, 900), k2, a, GOLD, 6)
    else: garrow(cv, (750, 440), (500, 440), k1, a, SKY, 6); garrow(cv, (1170, 440), (1420, 440), k2, a, GOLD, 6)
    chip(cv, 'CUDA', P(CX, 1290), P(900, 370), a * k2, GOLD, 40); k3 = ease(lin(t, m2, m2 + 0.4)); label(cv, '只给英伟达自己的芯片用', CX, P(1240, 740), P(54, 56), NVC, a * k3, 'sans_black'); label(cv, '一套工具，打开新用途', CX, P(430, 200), P(50, 50), WHITE, a, 'sans_black')


def s_b5(cv, t, t0, t1):
    m1, m2, m3 = WT('b5', '用两块') - 0.1, WT('b5', '在一场') - 0.12, WT('b5', '他们写') - 0.12
    if t < m2: cut(cv, t, [(t0, 'uoft', dict(z=(1.02, 1.12))), (WT('b5', '三位') - 0.1, 'hinton2', dict(z=(1.0, 1.06))), (m1, 'nv_card1', dict(z=(1.05, 1.14)))], m2); lower(cv, fade(t, t0 + 0.2, WT('b5', '三位') - 0.1, 0.3, 0.2), '多伦多大学', '2012 年'); lower(cv, fade(t, WT('b5', '三位'), m1, 0.3, 0.2), '三位研究者', '克里热夫斯基、苏茨克维尔、辛顿（图）', size=P(76, 84)); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.4)), '两块游戏显卡', '训练出认图片的神经网络'); return
    bgshot(cv, t, 'hinton1', m2, t1, 0.15); a = ease(lin(t, m2, m2 + 0.3)); label(cv, '2012 年识图比赛（ImageNet）错误率', CX, P(330, 190), P(46, 48), WHITE, a, 'sans_black'); x0, x1 = P(120, 380), P(960, 1540); f = (x1 - x0) / 30
    for i, (s, v, c, ts) in enumerate((('他们的神经网络', 15.3, GOLD, m2 + 0.2), ('第二名', 26.2, (0.42, 0.46, 0.54), WT('b5', '远远甩开') - 0.2))):
        y = P(540 + i * 270, 340 + i * 200); k = ease(lin(t, ts, ts + 0.8)); label(cv, s, x0 - 14, y - P(80, 66), 42, WHITE, a * ease(lin(t, ts, ts + 0.3)), 'sans_black', 'l'); L = layer(); rect(L, x0, y - 34, x0 + max(8, f * v * k), y + 34, r=8); fill(cv, L, c, a); num(cv, x0 + f * v * k + 24, y, '%.1f' % (v * k), '%', a * ease(lin(k, 0.05, 0.3)), 62, 42, anchor='l', grad=None if i else GOLDG, col=WHITE if i else GOLD)
    label(cv, '越低越好', x1, P(420, 262), 32, MUTE, a, 'sans_bold', 'r'); k3 = ease(lin(t, m3, m3 + 0.35)); label(cv, '写程序用的，就是 CUDA', CX, P(1090, 720), P(60, 62), GOLD, a * k3, 'sans_black'); source(cv, 'Krizhevsky 等，NeurIPS 2012；IEEE Spectrum', a)


def s_b6(cv, t, t0, t1):
    m = WT('b6', '程序库') - 0.12; m2 = WT('b6', '想换成') - 0.12; k0 = 'wmf' if has('wmf') else 'code_back'
    if t < m: shot(cv, t, k0, t0, m); lower(cv, ease(lin(t, t0 + 0.3, t0 + 0.6)), '越来越多研究，建在它上面', size=P(72, 84)); return
    space(cv, t); a = ease(lin(t, m, m + 0.3)); x, yb = P(CX, 620), P(1080, 790); w0 = P(860, 760); card(cv, x - w0 / 2, yb - 60, x + w0 / 2, yb + 60, mix(GOLD, INK, 0.3), a, GOLD); label(cv, 'CUDA', x, yb, 62, WHITE, a, 'sans_black')
    LY = [('程序库', WT('b6', '程序库') - 0.1, 0.9), ('教程', WT('b6', '教程') - 0.1, 0.78), ('会用它的人', WT('b6', '会用它的人') - 0.1, 0.66)]; up = ease(lin(t, WT('b6', '一年比一年') - 0.1, WT('b6', '一年比一年') + 1.2)); hh = P(100, 92)
    sh = 14 * math.sin(t * 22) * math.exp(-max(0, t - m2) * 1.8) if t > m2 else 0
    for i, (s, ts, f) in enumerate(LY):
        k = eout(lin(t, ts, ts + 0.4)); y = yb - 60 - (i + 0.5) * (hh + 12) - 6 - 60 * (1 - k); ww = w0 * f; card(cv, x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2, mix(SKY, INK, 0.72), a * k, SKY); label(cv, s, x, y, 46, WHITE, a * k, 'sans_black')
    for j in range(16):
        k = clamp(up * 16 - j); r, q = divmod(j, 8); lamp(cv, x + (q - 3.5) * P(78, 66), yb - 60 - 3 * (hh + 12) - 60 - r * P(86, 78), P(0.62, 0.55), k, a * k, plug=False)
    k2 = ease(lin(t, m2, m2 + 0.4)); X, Y = P(CX, 1400), P(1230, 360)
    if VERT: label(cv, '换芯片：代码要改，结果要重验', CX, 1230, 52, RED, a * k2, 'sans_black')
    else: label(cv, '换成别家的芯片', X, Y, 52, WHITE, a * k2, 'sans_black'); ticks(cv, 1200, Y + 130, [('不少代码要改', WT('b6', '不少代码')), ('结果要重新验证', WT('b6', '结果还要'))], t, a, 48, 110, RED, 'close')


def s_b7(cv, t, t0, t1):
    m = WT('b7', '英伟达的芯片') - 0.12; a, b = xfade(t, m + 0.12, 0.3)
    if a > 0.003: shot(cv, t, 'gh200v', t0, m); cv *= 0.40 * a; k = lin(t, WT('b7', '用库达') - 0.1, WT('b7', '用库达') + 0.9); label(cv, '用 CUDA 的开发者', CX, P(560, 330), P(50, 52), WHITE, a, 'sans_black'); num(cv, CX, P(740, 500), '{:,}'.format(int(1100 * ease(k))), '万', a * ease(lin(k, 0.0, 0.12)), P(200, 220), P(84, 90), pre='超过'); label(cv, '英伟达公布，2026 年 11 月', CX, P(918, 690), 30, (0.82, 0.84, 0.86), a, 'sans_med')
    if b > 0.003:
        bgshot(cv, t, 'gh200v', m, t1, 0.17); k1, k2 = reveal(t, 'b7', '芯片本身够强'), reveal(t, 'b7', '可有了'); label(cv, '芯片好卖，靠什么？', CX, P(270, 166), P(56, 54), WHITE, b, 'sans_black')
        for i, (h, s, ic, c, k) in enumerate((('首先', '芯片本身够强', 'memory', NVC, k1), ('再加上', '有 CUDA，更难换走', 'lock', GOLD, k2))):
            y = P(470 + i * 340, 330 + i * 250); w = P(920, 1120); card(cv, CX - w / 2, y - P(120, 96), CX + w / 2, y + P(120, 96), mix(c, INK, 0.85), b * k, c); icon(cv, ic, CX - w / 2 + 110, y, 120, c, b * k); label(cv, h, CX - w / 2 + 200, y - 48, 36, c, b * k, 'sans_black', 'l'); label(cv, s, CX - w / 2 + 194, y + 24, P(62, 66), WHITE, b * k, 'sans_black', 'l')
        source(cv, '英伟达 2026 财年：收入 2,159 亿美元，毛利率 71.1%', b)


def s_b8(cv, t, t0, t1):
    m0, m1, m2 = WT('b8', '过去') - 0.1, WT('b8', '二零一八') - 0.1, WT('b8', '有了它') - 0.12
    if t < m2: cut(cv, t, [(t0, 'moving', dict(off=2.2)), (m0, 'gamer_kb', {}), (WT('b8', '只为') - 0.1, 'gamer', dict(off=8.6)) if False else (m0 + 1.8, 'gamer_mouse', dict(off=1.0)), (m1, 'valve_lobby', dict(z=(1.03, 1.14)))], m2); lower(cv, fade(t, t0 + 0.1, m0, 0.3, 0.2), '难搬，不等于搬不走'); lower(cv, fade(t, m0 + 0.2, m1, 0.3, 0.2), '只为 Windows 做', '过去，大多数电脑游戏'); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.4)), 'Valve 推出一个工具', '2018 年'); return
    space(cv, t); a = ease(lin(t, m2, m2 + 0.35)); y = P(800, 560); xl, xr = P(250, 420), P(830, 1500); u = ease(lin(t, WT('b8', '不用重新') - 0.1, WT('b8', '就能在') + 0.6)); s = P(2.0, 2.1)
    for x, nm, c in ((xl, 'Windows', WINC), (xr, 'Linux', TEAL)): outlet(cv, x, y, s, a, c); label(cv, nm, x, y + P(110, 110), 52, c, a, 'sans_black')
    lx = xl + (xr - xl) * u; ly = y - (34 + 29) * s - 6 - P(230, 110) * math.sin(math.pi * u); lamp(cv, lx, ly, s, 1 - 0.8 * math.sin(math.pi * u), a, ic='sports_esports'); pass
    label(cv, 'Windows 游戏，不用重做', CX, P(330, 170), P(54, 54), WHITE, a, 'sans_black'); label(cv, '就能在 Linux 上运行', CX, P(1080, 800), P(54, 54), TEAL, a * ease(lin(u, 0.8, 1)), 'sans_black')


def s_b9(cv, t, t0, t1):
    m = WT('b9', '绝大多数') - 0.12; m2 = WT('b9', '可这道门') - 0.1
    if t < m: shot(cv, t, 'deck3', t0, m, 1.0, (1.03, 1.12)); k = reveal(t, 'b9', '将近九成', 0.35); num(cv, P(56, 96), P(1130, 690), '90%', '', k, P(190, 200), anchor='l', pre='将近'); label(cv, '的 Windows 游戏，能在 Linux 上启动', P(45, 85), P(1262, 834), P(42, 44), WHITE, k, 'sans_black', 'l', shadow=0.9); return
    space(cv, t, (0.03, 0.04, 0.07)); a = ease(lin(t, m, m + 0.35)); k = ease(lin(t, m2, m2 + 1.0)); x, y = CX, P(700, 470); w, h = P(230, 210), P(620, 540); gap = 34 * k
    g = np.exp(-((_gx - x) / (18 + 90 * k)) ** 2)[None, :, None] * np.clip(1 - np.abs(_fy - y) / (h * 0.75), 0, 1)[:, None, None]; cv += g * np.array([1.0, 0.82, 0.5], np.float32) * 0.9 * k * a
    for d in (-1, 1): x0, x1 = (x - gap / 2 - w, x - gap / 2) if d < 0 else (x + gap / 2, x + gap / 2 + w); card(cv, x0, y - h / 2, x1, y + h / 2, (0.08, 0.11, 0.17), a, WINC, r=6); L = layer(); circle(L, ((x1 - 30) if d < 0 else (x0 + 30), y), 10, fill=True); fill(cv, L, GOLD, a)
    label(cv, 'Steam 玩家：约 93% 用 Windows', CX, P(290, 158), P(48, 46), WHITE, a, 'sans_black'); label(cv, '门，开了一条缝', CX, P(1110, 830), P(56, 54), GOLD, a * k, 'sans_black')


def s_b10(cv, t, t0, t1):
    m0, m1, m2, m3 = WT('b10', '对手AMD') - 0.1, WT('b10', '帮人把') - 0.12, WT('b10', '二零二六') - 0.12, WT('b10', '让很多') - 0.12; a, b, c, d = seq(t, [m1 + 0.1, m2 + 0.1, m3 + 0.1], 0.4)
    def codes(aa, L_, tt, y0, hl):
        w = P(930, 1080); h = P(94, 88)
        for i, (p, q) in enumerate(L_):
            y = y0 + i * (h + 22); k = ease(lin(t, tt + i * 0.45, tt + i * 0.45 + 0.35)); s = q if k > 0.5 else p; ka = abs(2 * k - 1); card(cv, CX - w / 2, y - h / 2, CX + w / 2, y + h / 2, (0.05, 0.06, 0.09), aa, hl if k > 0.5 else LINE, r=12); text(cv, s, CX - w / 2 + 30, y, 'mono' if os.path.exists(os.path.join(FONTS, 'mono.ttf')) else 'sans_bold', P(44, 44), mix(WHITE, hl, k), anchor='l', alpha=aa * ka)
    if a > 0.003: cut(cv, t, [(t0, 'code_js', dict(off=8.0)), (m0, 'mi300', dict(z=(1.03, 1.12)))], m1); cv *= a; lower(cv, a * fade(t, t0 + 0.1, m0, 0.3, 0.2), '也正冲着 CUDA 来'); lower(cv, a * ease(lin(t, m0 + 0.1, m0 + 0.4)), 'AMD 做了转换工具')
    if b > 0.003: bgshot(cv, t, 'mi300', m1, m2, 0.18); label(cv, '把 CUDA 的代码，改到 AMD 芯片上用', CX, P(400, 230), P(48, 52), WHITE, b, 'sans_black'); codes(b, [('cudaMalloc', 'hipMalloc'), ('cudaMemcpy', 'hipMemcpy'), ('cudaFree', 'hipFree')], WT('b10', '改到') - 0.6, P(580, 390), RED if False else (0.96, 0.52, 0.34)); source(cv, 'AMD HIPIFY 文档中的对应函数（示意）', b)
    if c > 0.003: shot(cv, t, pick('tpu3', 'pcb3'), m2, m3, 1.0, (1.03, 1.12)); cv *= c; lower(cv, c * ease(lin(t, m2 + 0.2, m2 + 0.5)), '谷歌公开一套免费软件', '2026 年 10 月', size=P(74, 84))
    if d > 0.003:
        space(cv, t); y = P(800, 560); xl, xr = P(250, 420), P(830, 1500); u = ease(lin(t, WT('b10', '改几行') - 0.2, WT('b10', '就能在谷歌') + 0.7)); s = P(2.0, 2.1)
        for x, nm, cc in ((xl, '英伟达芯片', NVC), (xr, '谷歌芯片', SKY)): outlet(cv, x, y, s, d, cc); label(cv, nm, x, y + 110, 48, cc, d, 'sans_black')
        for j in range(3): v = ease(lin(u * 1.4, j * 0.2, j * 0.2 + 1.0)); lamp(cv, xl + (xr - xl) * v + (j - 1) * 0, y - (34 + 29) * s - 6 - P(230, 110) * math.sin(math.pi * v), s, 1 - 0.8 * math.sin(math.pi * v), d * (1 if j == 0 else 0), ic='smart_toy')
        label(cv, '改几行代码，就能搬过去', CX, P(330, 170), P(56, 56), WHITE, d * reveal(t, 'b10', '改几行'), 'sans_black'); source(cv, '谷歌开发者博客，2026 年 10 月；要跑到最快，仍需专门优化', d)


def s_b11(cv, t, t0, t1):
    m1, m = WT('b11', '生态要搬') - 0.1, WT('b11', '所以第二') - 0.12; a, b = xfade(t, m + 0.1, 0.4)
    if a > 0.003: cut(cv, t, [(t0, 'moving', dict(off=0.8)), (m1, 'station', {})], m); cv *= a; lower(cv, a * fade(t, t0 + 0.2, m1, 0.3, 0.2), '客户自己搬家', '第 03 期 · 转换成本'); lower(cv, a * ease(lin(t, m1 + 0.1, m1 + 0.4)), '一大群人做的东西', '生态要搬的，是')
    if b > 0.003: bgshot(cv, t, 'code_back2', m, t1, 0.24); recap(cv, 1, [('换个地方，要重做多少', WT('b11', '换个地方')), ('有没有人在造搬家的工具', WT('b11', '有没有人'))], t, b)


# ───────────────── 04 第三问：钱，留在谁手里？ ─────────────────
def s_c1(cv, t, t0, t1):
    m1, m2 = WT('c1', '生态做大') - 0.1, WT('c1', '一个典型') - 0.1
    if t < m1: shot(cv, t, 'card_pay', t0, m1); cv *= 0.42; qhead(cv, 2, t, t0 + 0.25); return
    cut(cv, t, [(m1, 'coins', dict(off=2.0)), (m2, 'ibm_ms1', dict(z=(1.02, 1.12)))], t1); lower(cv, fade(t, m1 + 0.1, m2, 0.3, 0.2), '钱不一定归带头的人'); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)), 'IBM', '一个典型的例子', size=P(110, 120))


def s_c2(cv, t, t0, t1):
    m, m2, m3 = WT('c2', '为了赶时间') - 0.1, WT('c2', '处理器') - 0.12, WT('c2', '它还公开') - 0.12
    if t < m2: cut(cv, t, [(t0, 'ibm2', dict(z=(1.0, 1.06))), (m, 'ibm_mb', dict(z=(1.05, 1.2)))], m2); lower(cv, fade(t, t0 + 0.2, m, 0.3, 0.2), 'IBM 个人电脑', '1981 年'); lower(cv, ease(lin(t, m + 0.1, m + 0.4)), '用了很多现成的零件'); return
    a, b = xfade(t, m3 + 0.1, 0.4)
    if a > 0.003:
        bgshot(cv, t, 'ibm_mb', m2, m3, 0.18); label(cv, 'IBM 个人电脑', CX, P(330, 190), P(50, 52), WHITE, a, 'sans_black')
        for i, (h, s, w, ic, c) in enumerate((('处理器', '来自英特尔', '处理器', 'memory', SKY), ('操作系统', '来自微软', '操作系统', 'terminal', GOLD))):
            sc, k = pop(t, WT('c2', w) - 0.1); x, y = P(CX, CX + (2 * i - 1) * 330), P(600 + i * 360, 480); w_, h_ = P(780, 560), P(290, 380); card(cv, x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2, mix(c, INK, 0.84), a * k, c)
            if VERT: icon(cv, ic, x - 260, y, 150, c, a * k); label(cv, h, x - 130, y - 48, 50, WHITE, a * k, 'sans_black', 'l'); label(cv, s, x - 130, y + 40, 56, c, a * k, 'sans_black', 'l')
            else: icon(cv, ic, x, y - 86, 140, c, a * k); label(cv, h, x, y + 40, 50, WHITE, a * k, 'sans_black'); label(cv, s, x, y + 116, 54, c, a * k, 'sans_black')
    if b > 0.003: shot(cv, t, 'ibm_fd', m3, t1, 1.0, (1.04, 1.14)); cv *= b; lower(cv, b * fade(t, m3 + 0.2, WT('c2', '外面的公司') - 0.05, 0.3, 0.2), '公开技术资料'); lower(cv, b * ease(lin(t, WT('c2', '外面的公司'), WT('c2', '外面的公司') + 0.3)), '别人做出大量软件和配件', size=P(72, 84))


def s_c3(cv, t, t0, t1):
    m1, m2, m3 = WT('c3', '可是') - 0.12, WT('c3', '一九八二') - 0.12, WT('c3', '为IBM电脑') - 0.12
    if t < m1: shot(cv, t, 'ibm_ms3', t0, m1, 1.0, (1.0, 1.07)); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '成了行业标准', 'IBM 的电脑'); return
    if t < m2:
        space(cv, t); a = ease(lin(t, m1, m1 + 0.35)); x, y = P(CX, 520), P(400, 440); lab = P((250, 1000), (1000, 1000)); card(cv, x - 190, y - 90, x + 190, y + 90, mix(GOLD, INK, 0.75), a, GOLD); label(cv, '微软', x, y - 30, 46, GOLD, a, 'sans_black'); label(cv, '操作系统', x, y + 34, 50, WHITE, a, 'sans_black'); k = ease(lin(t, WT('c3', '操作系统') - 0.1, WT('c3', '也可以卖给') + 0.3))
        T_ = [('IBM', IBMC, 1.0)] + [('别的公司', TEAL, k)] * 3
        for i, (s, c, kk) in enumerate(T_):
            if VERT: px, py = 165 + i * 250, 850; p0, p1 = (x + (i - 1.5) * 70, y + 100), (px, py - 74)
            else: px, py = 1330, 190 + i * 172; p0, p1 = (x + 200, y + (i - 1.5) * 40), (px - 176, py)
            card(cv, px - P(112, 165), py - 58, px + P(112, 165), py + 58, mix(c, INK, 0.8), a * kk, c); label(cv, s, px, py, P(42, 46), WHITE, a * kk, 'sans_black'); path(cv, [p0, p1], GOLD, a, kk, 4); flow(cv, [p0, p1], t, GOLD_HI, a * kk, 3, 0.4, 5)
        label(cv, '微软保留的权利：可以卖给别人', P(CX, CX), P(1080, 860) if VERT else 860, P(52, 48), GOLD, a * k, 'sans_black'); return
    cut(cv, t, [(m2, 'compaq1', dict(z=(1.0, 1.08))), (m3, 'compaq_dos', dict(z=(1.06, 1.14))), (WT('c3', '拿过来') - 0.1, 'compaq3', dict(z=(1.05, 1.14)))], t1); lower(cv, fade(t, m2 + 0.15, m3, 0.3, 0.2), '康柏的兼容机', '1982 年底'); lower(cv, ease(lin(t, m3 + 0.1, m3 + 0.4)), '拿过来就能用', '为 IBM 电脑写的常用软件')


def s_c4(cv, t, t0, t1):
    m = WT('c4', '二零零五') - 0.12
    if t >= m: cut(cv, t, [(m, 'thinkpads', dict(z=(1.04, 1.12))), (WT('c4', '卖给了') - 0.1, 'lenovo_hq', dict(z=(1.0, 1.05), fit=VERT))], t1); lower(cv, fade(t, m + 0.15, WT('c4', '卖给了') - 0.1, 0.35, 0.2), 'IBM 卖掉个人电脑业务', '2005 年 · 连同债务约 17.5 亿美元'); return
    mc = WT('c4', 'IBM在') - 0.12
    if t < mc:
        bgshot(cv, t, 'compaq3', t0, mc, 0.12); a = ease(lin(t, t0, t0 + 0.2)); C, R_ = P(5, 9), P(5, 4); gx, gy = P(176, 176), P(150, 160); q = lin(t, t0 + 0.15, mc - 0.35) ** 1.5 * (C * R_ - 1)
        for i in range(C * R_):
            r, c = divmod(i, C); k = 1.0 if i == 0 else clamp(q - i + 1.4); icon(cv, 'computer', CX + (c - (C - 1) / 2) * gx, P(420, 230) + r * gy, P(118, 118), IBMC if i == 0 else TEAL, a * k)
        L_ = P(1190, 870); label(cv, '■ IBM', CX - 210, L_, P(48, 48), IBMC, a, 'sans_black'); label(cv, '■ 做兼容机的公司', CX + 150, L_, P(48, 48), TEAL, a, 'sans_black'); source(cv, '示意：一个图标代表一家公司', a); return
    bgshot(cv, t, 'compaq3', mc, m, 0.13); a = ease(lin(t, mc, mc + 0.35)); x0, x1, y0, yb = P(170, 380), P(940, 1540), P(480, 270), P(1090, 740); label(cv, 'IBM 在个人电脑市场的份额', CX, P(330, 175), P(48, 48), WHITE, a, 'sans_black'); L = layer(); line(L, (x0, yb), (x1 + 30, yb), 3); stroke_layer(cv, L, LINE, a)
    f = lambda v: yb - (yb - y0) * v / 100; pts = [(x0 + (x1 - x0) * u, f(80 - 60 * (u ** 0.85))) for u in np.linspace(0, 1, 40)]; k = ease(lin(t, WT('c4', '从八成') - 0.1, WT('c4', '十年后') + 0.5)); path(cv, pts, IBMC, a, k, 9); p = ppos(pts, k); L = layer(); circle(L, p, 13, fill=True); fill(cv, L, WHITE, a)
    num(cv, x0 + 110, f(80) - P(80, 72), '80%', '', a, P(84, 84), grad=BLUEG, col=SKY, pre='约'); ka = a * ease(lin(k, 0.93, 1)); num(cv, x1 - P(90, 110), f(20) + P(66, 50), '20%', '', ka, P(84, 84), grad=REDG, col=RED, pre='约'); label(cv, '1982—1983 年', x0 + 70, yb + 44, 32, MUTE, a, 'sans_bold'); label(cv, '十年后', x1, yb + 44, 32, MUTE, a, 'sans_bold'); source(cv, 'IEEE Spectrum；曲线为示意', a)


def s_c5(cv, t, t0, t1):
    m = WT('c5', '因为') - 0.12
    if t < m: shot(cv, t, 'pcb3', t0, m); cv *= 0.5; k = ease(lin(t, t0 + 0.1, t0 + 0.4)); big(cv, '标准赢了', CX, P(620, 400), P(118, 124), k, GOLD, GOLDG); big(cv, 'IBM 却没有赢', CX, P(780, 570), P(100, 104), reveal(t, 'c5', 'IBM却没有'), WHITE); return
    bgshot(cv, t, 'pcb1', m, t1, 0.15); a = ease(lin(t, m, m + 0.3)); names = ['IBM', '康柏', '其他品牌']; k2 = reveal(t, 'c5', '微软的系统'); k3 = reveal(t, 'c5', '英特尔的处理器'); ke = reveal(t, 'c5', '真正绕不开'); 
    for i, nm in enumerate(names):
        x = P(200 + i * 340, 480 + i * 480); y = P(640, 420); w, h = P(310, 420), P(470, 430); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.09, 0.10, 0.13), a * (1 - 0.45 * ke), LINE); label(cv, nm, x, y - h / 2 + 54, P(42, 46), mix(WHITE, MUTE, ke), a, 'sans_black')
        for j, (s, c, kk) in enumerate((('微软系统', GOLD, k2), ('英特尔芯片', SKY, k3))): yy = y - h / 2 + P(180, 170) + j * P(160, 148); card(cv, x - w / 2 + 20, yy - 58, x + w / 2 - 20, yy + 58, mix(c, INK, 0.78 - 0.25 * ke), a * kk, c, glow=0.4 + ke); label(cv, s, x, yy, P(44, 46), WHITE, a * kk, 'sans_black')
    label(cv, '牌子换来换去，绕不开的是这两块', CX, P(1050, 760), P(54, 54), GOLD, a * ke, 'sans_black'); label(cv, '不管贴哪家的牌子', CX, P(320, 150), P(46, 44), WHITE, a, 'sans_black')


def s_c6(cv, t, t0, t1):
    m = WT('c6', '苹果握着') - 0.12
    if t < m: cut(cv, t, [(t0, 'iphone_mw3', dict(z=(1.1, 1.02))), (WT('c6', '和英伟达') + 0.1, 'gh200v', dict(off=6.3))], m); lower(cv, ease(lin(t, WT('c6', '让别人来造') - 0.1, WT('c6', '让别人来造') + 0.3)), '让别人来造，', size=P(70, 72), y=P(1080, 660)); lower(cv, reveal(t, 'c6', '握在自己手里'), '最要紧的握在自己手里', size=P(76, 84), grad=GOLDG, col=GOLD, y=P(1200, 770)); return
    space(cv, t); a = ease(lin(t, m, m + 0.35)); D = [('苹果', APPLE, ['系统', '应用商店'], '苹果握着', (0.40, 0.60, 0.95)), ('英伟达', NVC, ['芯片设计', 'CUDA'], '英伟达握着', (0.40, 0.75, 0.42))]
    for i, (nm, c, it, w, tint) in enumerate(D):
        k = a * ease(lin(t, WT('c6', w) - 0.15, WT('c6', w) + 0.3)); x, y, R = P(CX, 500 + i * 920), P(400 + i * 540, 360), P(150, 190); planet(cv, x, y, R, t * 0.05, 1.0, k, tint, seed=5 + 4 * i, t=t); ring_lamps(cv, x, y, R, 10, 10, k, t, 0.55, 1.34, MORE); big(cv, nm, x, y, P(60, 66), k)
        for j, s in enumerate(it): chip(cv, s, x + (2 * j - 1) * P(150, 160), y + R + P(110, 150), k, GOLD, 42, solid=True)


def s_c7(cv, t, t0, t1): bgshot(cv, t, 'pcb1', t0, t1, 0.26); recap(cv, 2, [('哪一块大家都绕不开', WT('c7', '哪一块')), ('这一块，在不在你手里', WT('c7', '在不在你'))], t, ease(lin(t, t0, t0 + 0.35)))


# ───────────────── 05 一张点餐码 ─────────────────
_qr = np.random.default_rng(13).integers(0, 2, (21, 21))
def qrcode(cv, x, y, s, a, col=(0.08, 0.09, 0.10), broken=True):
    """装饰用的码（随机图案，扫不出内容）"""
    if a <= 0.003: return
    L = layer(); rect(L, x - s, y - s, x + s, y + s, r=s * 0.10); fill(cv, L, (0.96, 0.97, 0.96), a); d = s * 1.76 / 21; x0, y0 = x - d * 10.5, y - d * 10.5; L = layer()
    for r in range(21):
        for c in range(21):
            if (r < 8 and c < 8) or (r < 8 and c > 12) or (r > 12 and c < 8): continue
            if _qr[r, c]: rect(L, x0 + c * d, y0 + r * d, x0 + (c + 1) * d - 0.6, y0 + (r + 1) * d - 0.6)
    fill(cv, L, col, a)
    for r, c in ((0, 0), (0, 14), (14, 0)):
        L = layer(); rect(L, x0 + c * d, y0 + r * d, x0 + (c + 7) * d, y0 + (r + 7) * d, r=d * 1.4); fill(cv, L, col, a); L = layer(); rect(L, x0 + (c + 1) * d, y0 + (r + 1) * d, x0 + (c + 6) * d, y0 + (r + 6) * d, r=d); fill(cv, L, (0.96, 0.97, 0.96), a); L = layer(); circle(L, (x0 + (c + 3.5) * d, y0 + (r + 3.5) * d), d * 1.6, fill=True); fill(cv, L, col, a)


def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g1', '中午') - 0.1, WT('g1', '桌上贴着') - 0.1, WT('g1', '打开微信') - 0.12, WT('g1', '点菜') - 0.1
    if t < m3:
        cut(cv, t, [(t0, 'stall_worker', {}), (m1, 'noodle_pot', dict(z=(1.0, 1.08))), (m2, 'chajl', dict(z=(1.0, 1.25), c0=P((0.5, 0.42), (0.5, 0.42)), c1=P((0.70, 0.12), (0.75, 0.14))))], m3); lower(cv, fade(t, t0 + 0.4, m1, 0.3, 0.2), '三个问题，走一遍', '一门身边的小生意'); lower(cv, fade(t, m1 + 0.15, m2, 0.3, 0.2), '楼下的小饭馆', '中午'); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)), '一张点餐码'); return
    bgshot(cv, t, 'noodle_pot', m3, t1, 0.18); a = ease(lin(t, m3, m3 + 0.3)); cx, cy, h = P(CX, 640), P(730, 490), P(960, 740); x0, y0, x1, y1 = phone(cv, cx, cy, h, a, (0.7, 0.75, 0.8), (0.955, 0.96, 0.955)); w = x1 - x0; o = WT('g1', '菜单就出来') - 0.1; qa, qb = xfade(t, o + 0.1, 0.4)
    if qa > 0.003:
        L = layer(); rect(L, x0, y0, x1, y1, r=w * 0.12); fill(cv, L, (0.07, 0.08, 0.09), a * qa); qrcode(cv, cx, cy, w * 0.30, a * qa); yy = cy - w * 0.36 + w * 0.72 * (0.5 - 0.5 * math.cos((t - m3) * 3)); L = layer(); line(L, (cx - w * 0.38, yy), (cx + w * 0.38, yy), 5); g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, WXC, a * qa, glow=1.0); _e.GMASK = g_; label(cv, '微信扫一扫', cx, y0 + h * 0.13, 40, WHITE, a * qa, 'sans_black')
    if qb > 0.003:
        k = a * qb; L = layer(); rect(L, x0, y0, x1, y0 + h * 0.13, r=w * 0.12); rect(L, x0, y0 + h * 0.07, x1, y0 + h * 0.13); fill(cv, L, WXC, k); label(cv, '楼下小饭馆', cx, y0 + h * 0.075, 36, WHITE, k, 'sans_black', shadow=0)
        for i, (s, p, c) in enumerate((('番茄鸡蛋面', '16', (0.88, 0.36, 0.26)), ('青椒肉丝饭', '22', (0.42, 0.62, 0.30)), ('酸辣土豆丝', '14', (0.90, 0.70, 0.30)), ('酸梅汤', '6', (0.50, 0.24, 0.30)))):
            y = y0 + h * (0.215 + i * 0.135); L = layer(); circle(L, (x0 + w * 0.15, y), h * 0.042, fill=True); fill(cv, L, c, k); label(cv, s, x0 + w * 0.27 - 10, y - 18, P(32, 27), (0.15, 0.16, 0.18), k, 'sans_black', 'l', shadow=0); label(cv, p + ' 元', x0 + w * 0.27 - 10, y + 22, P(28, 24), (0.86, 0.36, 0.22), k, 'sans_black', 'l', shadow=0)
            kk = ease(lin(t, WT('g1', '点菜') + (i // 2) * 0.35, WT('g1', '点菜') + 0.25 + (i // 2) * 0.35)) if i in (0, 3) else 0; L = layer(); circle(L, (x1 - w * 0.13, y), h * 0.024, fill=True); fill(cv, L, mix((0.80, 0.82, 0.82), WXC, kk), k); icon(cv, 'check' if kk > 0.5 else 'add', x1 - w * 0.13, y, h * 0.034, WHITE, k)
        kp = ease(lin(t, WT('g1', '付钱') - 0.1, WT('g1', '付钱') + 0.2)); L = layer(); rect(L, x0 + w * 0.08, y1 - h * 0.15, x1 - w * 0.08, y1 - h * 0.07, r=h * 0.04); fill(cv, L, mix((0.70, 0.74, 0.72), WXC, kp), k); label(cv, '付款 22 元', cx, y1 - h * 0.11, P(34, 30), WHITE, k, 'sans_black', shadow=0)
    ke = reveal(t, 'g1', '都不用再装'); 
    if VERT: label(cv, '不用再装别的应用', CX, 1290, 54, GOLD, a * ke, 'sans_black')
    else: label(cv, '点菜、付钱，', 1290, 420, 62, WHITE, a * ease(lin(t, m4, m4 + 0.3)), 'sans_black'); label(cv, '不用再装别的应用', 1290, 520, 62, GOLD, a * ke, 'sans_black')
    label(cv, '界面为示意', P(CX, 640) if not VERT else CX, P(1350, 886), 24, MUTE, a)


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g2', '微信刚推出') - 0.12, WT('g2', '二零一七') - 0.12, WT('g2', '那天早上') - 0.12, WT('g2', '正好十年') - 0.12
    if t < m1:
        space(cv, t); a = ease(lin(t, t0, t0 + 0.35)); x, y = CX, P(640, 420); planet(cv, x, y, P(240, 230), t * 0.05, 0.75, a, (0.30, 0.72, 0.45), t=t); big(cv, '微信', x, y, P(88, 88), a); an = -0.6; qx, qy = x + P(330, 440), y - P(250, 180); path(cv, [(x + P(170, 190), y - P(130, 100)), (qx - 60, qy + 50)], GOLD, a, reveal(t, 'g2', '小程序'), 5); qrcode(cv, qx, qy, 84, a); label(cv, '码打开的，是微信里的小程序', CX, P(1060, 780), P(54, 54), WHITE, a * reveal(t, 'g2', '小程序'), 'sans_black'); return
    if t < m2: shot(cv, t, 'typing_phone', m1, m2); lower(cv, ease(lin(t, m1 + 0.2, m1 + 0.5)), '主要用来聊天', '微信刚推出时'); return
    if t < m3: cut(cv, t, [(m2, 'tencent1' if VERT else 'tencent2', dict(z=(1.0, 1.05))), (WT('g2', '从此') - 0.1, 'tencent1', dict(z=(1.02, 1.10)))][:1 if VERT else 2], m3); lower(cv, fade(t, m2 + 0.2, WT('g2', '从此') - 0.05, 0.3, 0.2), '小程序正式上线', '2017 年 1 月 9 日'); lower(cv, ease(lin(t, WT('g2', '从此'), WT('g2', '从此') + 0.3)), '别人可以来做小应用', '在微信里'); return
    if t < m4:
        bgshot(cv, t, 'tencent2', m3, m4, 0.22); a = ease(lin(t, m3, m3 + 0.35)); w, h = P(860, 980), P(420, 380); x, y = CX, P(640, 420); card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.95, 0.955, 0.95), a, None, r=26); L = layer(); rect(L, x - w / 2 + 50, y - h / 2 + 56, x - w / 2 + 150, y - h / 2 + 156, r=16); fill(cv, L, WXC, a); icon(cv, 'person', x - w / 2 + 100, y - h / 2 + 106, 76, WHITE, a)
        label(cv, '张小龙', x - w / 2 + 170, y - h / 2 + 84, 44, (0.24, 0.34, 0.52), a, 'sans_black', 'l', shadow=0); s = '2007.1.9'; n = int(lin(t, WT('g2', '二零零七') - 0.15, WT('g2', '二零零七') + 0.9) * len(s) + 0.01); 
        if n > 0: text(cv, s[:n], x - w / 2 + 160 - 30, y + 46, 'sans_black', P(110, 110), (0.10, 0.11, 0.12), anchor='l', alpha=a)
        label(cv, '2017 年 1 月 9 日早上', x - w / 2 + 172, y + h / 2 - 50, 28, (0.50, 0.52, 0.54), a, 'sans_med', 'l', shadow=0); label(cv, '朋友圈只写了一个日期', CX, y - h / 2 - 70, 48, WHITE, a, 'sans_black'); source(cv, '投资界 2017 年 1 月 9 日报道；画面为示意，非原帖截图', a); return
    shot(cv, t, 'jobs_iphone', m4, t1, 1.0, (1.02, 1.08), fit=VERT); lower(cv, ease(lin(t, WT('g2', '第一代') - 0.1, WT('g2', '第一代') + 0.3)), '第一代 iPhone 发布', '2007 年 1 月 9 日 · 1 月发布，6 月开卖')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = WT('g3', '来吃饭的') - 0.12, WT('g3', '自己不会') - 0.12, WT('g3', '不光是饭馆') - 0.12, WT('g3', '微信自己') - 0.12, WT('g3', '小饭馆的老板') - 0.12
    if t < m5: shot(cv, t, 'yonghe', t0, m5, 1.0, (1.03, 1.1)); cv *= 0.42; k = ease(lin(t, t0 + 0.15, t0 + 0.5)); chip(cv, '第一问', CX, P(560, 370), k, QCOL[0], 40); big(cv, '别人愿意来造吗？', CX, P(720, 510), P(108, 116), k); return
    if t < m2:
        cut(cv, t, [(m5, 'noodle_pot', dict(z=(1.1, 1.02))), (m1, 'ziguang', dict(z=(1.02, 1.12)))], m2); lower(cv, fade(t, m5 + 0.1, m1, 0.3, 0.2), '小饭馆老板的账'); q = ease(lin(t, m1, m1 + 0.4)); cv *= 1 - 0.45 * q
        ticks(cv, P(130, 560), P(560, 290), [('客人大多有微信', m1 + 0.1), ('不用教，也不用装', WT('g3', '不用教') - 0.1), ('忙时省下点菜的人手', WT('g3', '忙的时候') + 0.4)], t, 1.0, P(62, 64), P(150, 140)); return
    if t < m3: shot(cv, t, 'code_back', m2, m3); lower(cv, ease(lin(t, m2 + 0.3, m2 + 0.6)), '有专门的公司替他做', '不会写程序？'); return
    if t < m4: cut(cv, t, [(m3, 'chajl', dict(z=(1.3, 1.2), c0=(0.2, 0.15))), (WT('g3', '理发店') - 0.08, 'barber1', dict(off=3.0)), (WT('g3', '医院') - 0.08, 'hospital', dict(off=1.0))], m4); lower(cv, fade(t, m3 + 0.1, WT('g3', '理发店') - 0.08, 0.2, 0.08), '奶茶店'); lower(cv, fade(t, WT('g3', '理发店') - 0.05, WT('g3', '医院') - 0.08, 0.12, 0.08), '理发店'); lower(cv, ease(lin(t, WT('g3', '医院') - 0.05, WT('g3', '医院') + 0.1)), '医院'); return
    space(cv, t); a = ease(lin(t, m4, m4 + 0.35)); x, y, R = CX, P(690, 450), P(230, 210); on = 14 * ease(lin(t, m4 + 0.1, WT('g3', '大多是') + 0.2)); planet(cv, x, y, R, t * 0.05, 0.2 + 0.8 * on / 14, a, (0.30, 0.72, 0.45), t=t); big(cv, '微信', x, y, 84, a); ring_lamps(cv, x, y, R, 14, on, a, t, P(0.72, 0.68), 1.36, ['restaurant', 'local_cafe', 'content_cut', 'local_hospital', 'storefront', 'directions_bike', 'shopping_cart', 'school', 'movie', 'local_taxi', 'hotel', 'pets', 'fitness_center', 'cake']); label(cv, '这些小程序，大多是别人做的', CX, P(1130, 830), P(54, 52), GOLD, a * reveal(t, 'g3', '大多是别人'), 'sans_black')


def crowd(cv, x, y, n, s, col, a, seed=3, spread=(1, 1)):
    r = np.random.default_rng(seed)
    for i in range(n): q = r.random(2) - 0.5; icon(cv, 'person', x + q[0] * spread[0], y + q[1] * spread[1], s, mix(col, WHITE, r.random() * 0.4), a)


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g4', '单看') - 0.12, WT('g4', '可码') - 0.12, WT('g4', '第六期') - 0.12, WT('g4', '人还在') - 0.12
    if t < m1: shot(cv, t, 'chajl', t0, m1, 1.0, (1.15, 1.22), c0=(0.7, 0.15)); cv *= 0.42; k = ease(lin(t, t0 + 0.15, t0 + 0.5)); chip(cv, '第二问', CX, P(560, 370), k, QCOL[1], 40); big(cv, '容易搬走吗？', CX, P(720, 510), P(108, 116), k); return
    if m3 <= t < m4: cut(cv, t, [(m3, 'family_call', {}), (WT('g4', '一个人很难') - 0.1, 'crowd_gz', {})], m4); lower(cv, fade(t, m3 + 0.2, WT('g4', '一个人很难') - 0.1, 0.3, 0.2), '亲戚、同事、客户都在', '第 06 期 · 网络效应', size=P(74, 84)); lower(cv, ease(lin(t, WT('g4', '一个人很难'), WT('g4', '一个人很难') + 0.3)), '一个人很难说走就走', size=P(76, 84)); return
    space(cv, t); s0 = m1 if t < m3 else m4; a = ease(lin(t, s0, s0 + 0.3)); y, R = P(620, 450), P(190, 210); xl, xr = P(275, 480), P(805, 1440); u = ease(lin(t, WT('g4', '换个平台') - 0.1, WT('g4', '再做一个') + 0.5)) if t < m3 else 0.0
    planet(cv, xl, y, R, t * 0.05, 0.95, a, (0.30, 0.72, 0.45), t=t); planet(cv, xr, y, R, t * 0.05, 0.12, a, (0.45, 0.52, 0.85), seed=9, t=t); label(cv, '微信', xl, y - R - P(64, 54), 46, WXC, a, 'sans_black'); label(cv, '别的平台', xr, y - R - P(64, 54), 46, SKY, a, 'sans_black')
    q0, q1 = (xl, y - 10), (xr, y - 10); qrcode(cv, *q0, P(70, 74), a)
    if u > 0.01: px, py = bez(q0, (CX, y - P(330, 290)), q1, 41)[int(u * 40)]; qrcode(cv, px, py, P(70, 74), a * min(1, u * 5))
    k2 = ease(lin(t, m2, m2 + 0.4)) if t < m3 else 1.0
    for i in range(10): icon(cv, 'person', xl + (i % 5 - 2) * P(76, 74), y + R + P(76, 66) + (i // 5) * P(80, 76), P(66, 64), mix(WXC, WHITE, 0.5), a * max(k2, 0))
    if t < m2: label(cv, '码不难搬：换个平台，再做一个', CX, P(1130, 850), P(52, 48), TEAL, a * reveal(t, 'g4', '换个平台'), 'sans_black')
    elif t < m3: label(cv, '人，不一定跟过去', CX, P(1130, 850), P(56, 50), GOLD, k2 * reveal(t, 'g4', '人不一定'), 'sans_black')
    else: label(cv, '人在这里，店就舍不得走', CX, P(1130, 850), P(56, 50), GOLD, a, 'sans_black')


def s_g5(cv, t, t0, t1):
    m1, m2, m3 = WT('g5', '你付的') - 0.12, WT('g5', '单看一顿') - 0.12, WT('g5', '可数不清') - 0.1
    if t < m1: shot(cv, t, 'wxpay_sz', t0, m1, 1.0, (1.05, 1.12)); cv *= 0.42; k = ease(lin(t, t0 + 0.1, t0 + 0.45)); chip(cv, '第三问', CX, P(560, 370), k, QCOL[2], 40); big(cv, '钱，留在谁手里？', CX, P(720, 510), P(108, 116), k); return
    if t < m2:
        bgshot(cv, t, 'yonghe', m1, m2, 0.18); a = ease(lin(t, m1, m1 + 0.3)); x0, x1, y = P(110, 330), P(970, 1590), P(640, 400); w = x1 - x0; k = ease(lin(t, WT('g5', '绝大部分') - 0.3, WT('g5', '绝大部分') + 0.5)); label(cv, '一顿饭钱', CX, y - P(150, 130), 50, WHITE, a, 'sans_black'); cutx = x0 + w * 0.965
        card(cv, x0, y - 66, cutx - 6, y + 66, mix(GOLD, INK, 0.22), a, None, r=14); label(cv, '归小饭馆（绝大部分）', (x0 + cutx) / 2, y, 50, INK, a * k, 'sans_black', shadow=0); L = layer(); rect(L, cutx + 2, y - 66, x1, y + 66, r=8); fill(cv, L, WXC, a)
        its = [('付款手续费', '付款时的一点手续费', 'payments'), ('另有商家广告费', '还有商家来打', 'campaign')]; kq = reveal(t, 'g5', '微信收的'); label(cv, '微信收的', P(CX, CX), y + P(190, 150), 46, WXC, a * kq, 'sans_black'); path(cv, [((cutx + x1) / 2, y + 76), ((cutx + x1) / 2, y + P(190, 150)), (CX + 140, y + P(190, 150))], WXC, a, kq, 4)
        for i, (s, wd, ic) in enumerate(its): sc, kk = pop(t, WT('g5', wd) - 0.1); xx, yy = CX + (2 * i - 1) * P(235, 290), y + P(360, 300); ww = P(215, 260); card(cv, xx - ww, yy - 80, xx + ww, yy + 80, mix(WXC, INK, 0.82), a * kk, WXC); icon(cv, ic, xx - ww + 66, yy, 80, WXC, a * kk); label(cv, s, xx - ww + 116 - 14, yy, P(42, 48), WHITE, a * kk, 'sans_black', 'l')
        label(cv, '比例为示意', P(970, 1590), y - 96, 26, MUTE, a, anchor='r'); return
    space(cv, t); a = ease(lin(t, m2, m2 + 0.35)); x, y = CX, P(700, 470); L = layer(); dw, dh = P(150, 140), P(300, 260); card(cv, x - dw, y - dh, x + dw, y + dh, mix(WXC, INK, 0.75), a, WXC, r=20, glow=1.0, w=5); big(cv, '微信', x, y - P(40, 34), 80, a); label(cv, '这扇门', x, y + 50, 44, WHITE, a, 'sans_black'); n = int(2 + 58 * ease(lin(t, m3, m3 + 2.2))); r = np.random.default_rng(5)
    sp = []
    for i in range(60):
        sd = -1 if i % 2 else 1; q = r.random(2); cc, rr_ = divmod((i // 2) * 7 % 30, P(10, 6)); px, py = x + sd * (dw + P(66, 130) + (cc + 0.5 + (q[0] - 0.5) * 0.26) * P(96, 112)), y + (rr_ - P(4.5, 2.5) + (q[1] - 0.5) * 0.26) * P(88, 106); sp.append((sd, px, py, (cc * 2 + rr_ + i % 2) % 5))
    for i in range(n): sd, px, py, _ = sp[i]; flow(cv, [(px - sd * 30, py), (x + sd * (dw + 10), y + (py - y) * 0.35)], t + i * 0.37, GOLD, 0.8 * a, 1, 0.55, 5)      # 先画光点，再画店铺，光点不压在图标上
    for i in range(n): sd, px, py, ic = sp[i]; tile(cv, px, py, P(30, 33), ['restaurant', 'local_cafe', 'content_cut', 'local_hospital', 'storefront'][ic], mix(MCOL[i % 7], INK, 0.2), a)
    label(cv, '一次很少，加在一起就不少', CX, P(1220, 850), P(54, 50), GOLD, a * reveal(t, 'g5', '加在一起'), 'sans_black')


def s_g6(cv, t, t0, t1):
    m1, m2 = WT('g6', '乐视大多') - 0.12, WT('g6', '同样想做') - 0.12
    if t < m1: shot(cv, t, 'leeco_sp', t0, m1, 1.0, (1.03, 1.1)); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '再回头看乐视'); return
    space(cv, t); a = ease(lin(t, m1, m1 + 0.35)); k2 = ease(lin(t, WT('g6', '微信呢') - 0.15, WT('g6', '微信呢') + 0.3)); D = P([(CX, 400), (CX, 960)], [(480, 400), (1440, 400)]); R = P(165, 195)
    x, y = D[0]; planet(cv, x, y, R, t * 0.05, 0.12, a, (0.75, 0.42, 0.42), seed=9, t=t); [tile(cv, x + (i - 3) * P(112, 94), y + (i % 2) * 34 - 17, P(42, 36), SEVEN[i][1], (0.52, 0.22, 0.22), a) for i in range(7)]; label(cv, '乐视：大多靠自己做', x, y + R + P(56, 90), 50, (1.0, 0.62, 0.56), a, 'sans_black')
    x, y = D[1]; on = lin(t, WT('g6', '再把门打开') - 0.1, WT('g6', '再把门打开') + 1.2); planet(cv, x, y, R, t * 0.05, 0.25 + 0.75 * on, a * k2, (0.30, 0.72, 0.45), t=t); big(cv, '微信', x, y, 72, a * k2); ring_lamps(cv, x, y, R, 12, 12 * on, a * k2, t, 0.62, 1.36, MORE)
    label(cv, '微信：让别人来做，自己守住门', x, y + R + P(130, 150), P(50, 48), GOLD, a * reveal(t, 'g6', '自己守住'), 'sans_black')


def s_g7(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('g7', '码可以换') - 0.12, WT('g7', '客人为什么') - 0.12, WT('g7', '所以') - 0.12, WT('g7', '菜好吃') - 0.12
    if t < m1: shot(cv, t, 'ziguang', t0, m1, 1.0, (1.12, 1.03)); lower(cv, ease(lin(t, WT('g7', '在别人的世界') - 0.3, WT('g7', '在别人的世界') + 0.1)), '在别人的世界里做生意', '小饭馆这一边', size=P(74, 84)); return
    if t < m2: shot(cv, t, 'yonghe', m1, m2, 1.0, (1.12, 1.03)); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.4)), '码可以换，平台也可以换', size=P(72, 84)); return
    if t < m3:
        cut(cv, t, [(m2, 'noodle_eat', dict(off=0.2)), (m4, 'stall_bowls', {})], m3); lower(cv, fade(t, m2 + 0.2, m4, 0.3, 0.2), '客人为什么愿意来？'); k = ease(lin(t, m4, m4 + 0.3)); cv *= 1 - 0.5 * k; ticks(cv, P(280, 740), P(560, 330), [('菜好吃', m4 + 0.05), ('价钱公道', WT('g7', '价钱公道') - 0.05), ('离家近', WT('g7', '离家近') - 0.05)], t, 1.0, P(72, 76), P(150, 140)); return
    bgshot(cv, t, 'crowd_wh', m3, t1, 0.32); a = ease(lin(t, m3, m3 + 0.35)); label(cv, '在别人的平台上做生意，先问自己', CX, P(520, 300), P(46, 50), WHITE, a, 'sans_black'); k = reveal(t, 'g7', '离开这里')
    if VERT: big(cv, '离开这里，', CX, 700, 122, k, GOLD, GOLDG); big(cv, '客人还会不会来？', CX, 860, 108, k, GOLD, GOLDG)
    else: big(cv, '离开这里，客人还会不会来？', CX, 480, 116, k, GOLD, GOLDG)


# ───────────────── 06 世界也会变 ─────────────────
FAILS = [('自己把人气走', 'person_remove', '自己把人气走'), ('别人造出搬家工具', 'handyman', '别人造出'), ('大家换了地方', 'moving', None), ('规矩被改了', 'gavel', None)]
def s_f1(cv, t, t0, t1):
    m1, m2 = WT('f1', '生态明天') - 0.12, WT('f1', '前面已经') - 0.12
    if t < m2:
        space(cv, t); a = ease(lin(t, t0, t0 + 0.35)); x, y, R = CX, P(680, 440), P(290, 260); u = ease(lin(t, m1 + 0.3, m1 + 1.5)); planet(cv, x, y, R, t * 0.05, 1.0 - 0.9 * u, a, t=t); ring_lamps(cv, x, y, R, 14, 14 * (1 - u), a, t, 0.7, 1.30, MORE)
        label(cv, '三个问题都过了关，也可能失效', CX, P(1190, 860), P(54, 50), WHITE, a * ease(lin(t, m1, m1 + 0.4)), 'sans_black'); return
    bgshot(cv, t, 'city_aerial', m2, t1, 0.4); cv *= 0.8; a = ease(lin(t, m2, m2 + 0.35)); label(cv, '生态失效的四种情形', CX, P(290, 170), P(52, 52), WHITE, a, 'sans_black'); ko = reveal(t, 'f1', '还有两种')
    for i, (s, ic, w) in enumerate(FAILS):
        k = ease(lin(t, WT('f1', w) - 0.1, WT('f1', w) + 0.3)) if w else ko; r, q = divmod(i, 2); x, y = P(CX, CX + (2 * q - 1) * 390), P(450 + i * 205, 350 + r * 270); ww, hh = P(440, 365), P(84, 110); c = RED if i < 2 else (0.96, 0.62, 0.36); card(cv, x - ww, y - hh, x + ww, y + hh, mix(c, INK, 0.86), 0.94 * a * k, c); icon(cv, ic if ic in _ICP else 'groups', x - ww + 90, y, 96, c, a * k); label(cv, s if i < 2 or t > ko * 0 + WT('f1', '来自外面') + 9 else '？？？', x - ww + 160, y - 22, P(54, 54), WHITE, a * k, 'sans_black', 'l'); label(cv, '来自内部' if i == 0 else '来自对手' if i == 1 else '来自外面', x - ww + 168, y + 40, 32, MUTE, a * k, 'sans_bold', 'l')


def s_f2(cv, t, t0, t1):
    m1, m2, m3 = WT('f2', '微软在电脑') - 0.12, WT('f2', '因为') - 0.12, WT('f2', '电脑上的那个') - 0.12
    if t < m1: shot(cv, t, 'crowd_wh', t0, m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '大家换了地方', '失效之三'); return
    if t < m2: cut(cv, t, [(m1, 'office2', {}), (WT('f2', '怎么到了') - 0.1, 'lumia_front', dict(z=(1.05, 1.13)))], m2); lower(cv, fade(t, m1 + 0.1, WT('f2', '怎么到了') - 0.1, 0.3, 0.2), '电脑上那么强'); lower(cv, ease(lin(t, WT('f2', '怎么到了'), WT('f2', '怎么到了') + 0.3)), '到了手机上，就不管用'); return
    space(cv, t); a = ease(lin(t, m2, m2 + 0.3)); y, R = P(600, 440), P(190, 210); xl, xr = P(275, 480), P(805, 1440); u = ease(lin(t, m3 + 0.6, WT('f2', '放到了手机上') + 0.6)); planet(cv, xl, y, R, t * 0.05, 0.95 - 0.35 * u, a, (0.40, 0.55, 0.95), t=t); planet(cv, xr, y, R, t * 0.05, 0.25 + 0.75 * u, a, (0.55, 0.62, 0.80), seed=9, t=t); label(cv, '电脑', xl, y, 66, WHITE, a, 'sans_black'); label(cv, '手机', xr, y, 66, WHITE, a, 'sans_black')
    q0, q1 = seq(t, [m3 + 0.1], 0.4)
    if q0 > 0.003: x0, x1 = xl + R + 30, xr - R - 30; k = ease(lin(t, m2 + 0.3, m2 + 1.0)); garrow(cv, (x0, y), (x1, y), k, a * q0, RED, 7, 22); xx = (x0 + x1) / 2; kk = ease(lin(t, WT('f2', '不能直接') - 0.1, WT('f2', '不能直接') + 0.2)); L = layer(); line(L, (xx - 34, y - 34), (xx + 34, y + 34), 10); line(L, (xx - 34, y + 34), (xx + 34, y - 34), 10); stroke_layer(cv, L, RED, a * q0 * kk, glow=0.5); label(cv, '给电脑做的软件，不能直接搬过来', CX, P(1050, 800), P(50, 50), WHITE, a * q0 * kk, 'sans_black')
    if q1 > 0.003:
        for i in range(27):
            d = (8 - i % 9) * 0.1; st = ease(lin(u * 1.6, d, d + 1.0)); stay = i % 9 < 2; f = 0 if stay else st; gx, gy = ((i % 9) - 4) * P(50, 54), y + R + P(78, 58) + (i // 9) * P(58, 48); p0, p1 = (xl + gx, gy), (xr + gx, gy); px, py = bez(p0, (CX, gy + P(30, 14)), p1, 301)[int(f * 300)]; icon(cv, 'person', px, py, P(48, 42), LAMP if not stay else SKY, a * q1)
        kz = reveal(t, 'f2', '微软几乎'); label(cv, '用户和开发者，把心思放到了手机上' if t < WT('f2', '在那里') - 0.1 else '在那里，微软几乎从零开始', CX, P(1130, 868), P(48, 48), WHITE if t < WT('f2', '在那里') - 0.1 else GOLD, a * q1 * (fade(t, WT('f2', '可用户和') - 0.1, WT('f2', '在那里') - 0.1, 0.3, 0.2) if t < WT('f2', '在那里') - 0.1 else ease(lin(t, WT('f2', '在那里') - 0.05, WT('f2', '在那里') + 0.3))), 'sans_black')


def s_f3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = WT('f3', '从二零一二') - 0.12, WT('f3', '别的厂家') - 0.12, WT('f3', '后来欧盟') - 0.12, WT('f3', '苹果提前') - 0.12, WT('f3', '苹果自己说') - 0.12
    if t < m3: cut(cv, t, [(t0, 'berlaymont', dict(z=(1.02, 1.08))), (m1, 'lightning1', dict(z=(1.0, 1.08))), (m2, 'lightning2', dict(z=(1.03, 1.12)))], m3); lower(cv, fade(t, t0 + 0.2, m1, 0.3, 0.2), '规矩被改了', '失效之四'); lower(cv, fade(t, m1 + 0.2, m2, 0.3, 0.2), '苹果自己的 Lightning', '2012 年起', size=P(74, 84)); lower(cv, ease(lin(t, m2 + 0.2, m2 + 0.5)), '做认证配件，先要授权', size=P(74, 84)); return
    if t < m4: cut(cv, t, [(m3, 'berl_flags', dict(z=(1.03, 1.12))), (WT('f3', '在欧盟新上市') - 0.1, 'europe', {}), (WT('f3', '充电接口要') - 0.1, 'usbc1', dict(z=(1.02, 1.12)))], m4); lower(cv, ease(lin(t, m3 + 0.4, m3 + 0.7)), '统一用 USB-C', '2024 年底起 · 在欧盟新上市的手机'); return
    space(cv, t); a = ease(lin(t, m4, m4 + 0.3)); q0, q1 = xfade(t, m5 + 0.1, 0.4)
    if q0 > 0.003:
        x0, x1, y = P(140, 380), P(940, 1540), P(660, 440); L = layer(); line(L, (x0, y), (x1, y), 5); stroke_layer(cv, L, LINE, a * q0); xm = x0 + (x1 - x0) * 0.30; path(cv, [(xm, y), (x1 - (x1 - x0) * 0.12, y)], GOLD, a * q0, ease(lin(t, m4 + 0.3, m4 + 1.2)), 9)
        for x, d, s, c, an in ((xm, '2023 年 9 月', 'iPhone 15 换成 USB-C', APPLE, 1), (x1 - (x1 - x0) * 0.12, '2024 年 12 月 28 日', '欧盟规定生效', SKY, 0)): L = layer(); circle(L, (x, y), 17, fill=True); fill(cv, L, c, a * q0); yy = y - P(150, 130) if an else y + P(80, 80); label(cv, s, clamp(x, P(330, 0), P(790, 1920)), yy, P(46, 48), WHITE, a * q0, 'sans_black'); label(cv, d, clamp(x, P(330, 0), P(790, 1920)), yy + 56, 34, MUTE, a * q0, 'sans_bold')
        label(cv, '提前一年多', (xm + x1 - (x1 - x0) * 0.12) / 2, y - 52, 42, GOLD, a * q0 * ease(lin(t, m4 + 0.9, m4 + 1.2)), 'sans_black')
    if q1 > 0.003:
        k = ease(lin(t, WT('f3', '变成了') - 0.2, WT('f3', '变成了') + 0.4)); D = P([(CX, 460), (CX, 1000)], [(520, 430), (1400, 430)]); D2 = [('苹果自己说了算', 'Lightning', APPLE, 'lock', 1), ('大家共用', 'USB-C', TEAL, 'lock_open', k)]
        for i, (s, nm, c, ic, kk) in enumerate(D2): x, y = D[i]; outlet(cv, x, y, P(2.6, 2.8), a * q1 * kk, c); label(cv, nm, x, y + P(120, 130), 56, c, a * q1 * kk, 'sans_black'); label(cv, s, x, y + P(196, 212), 46, WHITE, a * q1 * kk, 'sans_black'); icon(cv, ic, x, y - P(130, 140), 90, c, a * q1 * kk)
        if VERT: garrow(cv, (CX, 712), (CX, 780), k, a * q1, GOLD, 6)
        else: garrow(cv, (820, 430), (1100, 430), k, a * q1, GOLD, 7)


def s_f4(cv, t, t0, t1): shot(cv, t, P('city_night_v', 'tokyo_night'), t0, t1, 1.0, (1.0, 1.06), shade=0.6); cv *= 0.8; k = ease(lin(t, t0 + 0.1, t0 + 0.5)); (big(cv, '昨天的世界', CX, 640, 110, k), big(cv, '不会自动变成明天的世界', CX, 780, 86, reveal(t, 'f4', '也不会'), GOLD, GOLDG)) if VERT else (big(cv, '昨天的世界，不会自动变成明天的世界', CX, 470, 92, k, GOLD, GOLDG))


# ───────────────── 07 验证清单 ─────────────────
VQ = [('v2', '别人愿意来造吗？', '开发者能不能赚到钱？没补贴还来不来？'), ('v3', '容易搬走吗？', '要重做多少？有没有现成的搬家工具？'), ('v4', '钱，留在谁手里？', '最绕不开的那一块，是不是你的？')]
def s_v1(cv, t, t0, t1):
    space(cv, t, (0.04, 0.055, 0.09)); a = ease(lin(t, t0, t0 + 0.35)); label(cv, '生态与标准 · 验证清单', P(CX, CX), P(210, 158), P(54, 50), GOLD, a, 'sans_black'); x0, x1 = P(56, 200), P(1024, 1720); h = P(176, 138); y0 = P(270, 205); act = max([i for i, q in enumerate(VQ) if t >= tl.T(q[0]) - 0.15] + [-1]); big3 = tl.T('v5') - 0.15
    for i, (lid, q, sub) in enumerate(VQ):
        k = ease(lin(t, tl.T(lid) - 0.2, tl.T(lid) + 0.15)); y = y0 + i * (h + P(18, 14)); card(cv, x0, y, x1, y + h, (0.07, 0.085, 0.12), 0.8 * a * (1 - k), (0.22, 0.26, 0.34), glow=0); label(cv, '？', x0 + 62, y + h / 2, 46, (0.36, 0.42, 0.52), a * (1 - ease(lin(t, tl.T(lid) - 0.35, tl.T(lid) - 0.15))), 'sans_black'); on = 1.0 if (act == i and t < big3) else 0.0; c = QCOL[i]; card(cv, x0, y, x1, y + h, mix(c, INK, 0.86 - 0.05 * on), 0.94 * a * k, c, glow=0.2 + 0.6 * on, w=3); r = P(34, 34); L = layer(); circle(L, (x0 + 62, y + h / 2), r, fill=True); fill(cv, L, c, a * k); label(cv, str(i + 1), x0 + 62, y + h / 2 - 1, 44, INK, a * k, 'sans_black', shadow=0)
        label(cv, q, x0 + 118 - 18, y + h * 0.35, P(50, 50), WHITE, a * k, 'sans_black', 'l'); ks = ease(lin(t, tl.T(lid) + 1.1, tl.T(lid) + 1.5)); label(cv, sub, x0 + 118 - 12, y + h * 0.73, P(38, 36), (0.80, 0.83, 0.88), a * k * ks, 'sans_bold', 'l')
    yr = y0 + 3 * (h + P(18, 14)) + P(24, 14); R_ = [('用户换地方', '用户会不会'), ('规矩被改', '规矩会不会'), ('自己把人气走', '自己会不会')]; kr = ease(lin(t, big3, big3 + 0.3)); label(cv, '三个风险', x0 - 14, yr + P(28, 60), P(40, 42), RED, a * kr, 'sans_black', 'l')
    for i, (s, w) in enumerate(R_):
        k = ease(lin(t, WT('v5', w) - 0.1, WT('v5', w) + 0.25)); w_ = P(312, 400); xx = P(x0 + i * 328, 440 + i * 430); yy = yr + P(70, 14); card(cv, xx, yy, xx + w_, yy + P(104, 92), (0.07, 0.085, 0.12), 0.8 * a * (1 - k), (0.22, 0.26, 0.34), r=16, glow=0); card(cv, xx, yy, xx + w_, yy + P(104, 92), (0.17, 0.08, 0.09), a * k, RED, r=16); label(cv, s, xx + w_ / 2, yy + P(52, 46), P(44, 46), WHITE, a * k, 'sans_black')
    k6 = ease(lin(t, tl.T('v6') - 0.1, tl.T('v6') + 0.3)); yy = yr + P(206, 122); card(cv, x0, yy, x1, yy + P(150, 100), (0.07, 0.085, 0.12), 0.8 * a * (1 - k6), (0.22, 0.26, 0.34), glow=0); card(cv, x0, yy, x1, yy + P(150, 100), mix(GOLD, INK, 0.80), a * k6, GOLD); kk = reveal(t, 'v6', '离开这里')
    if VERT: label(cv, '在别人的平台上做生意，问自己', x0 + 40 - 12, yy + 46, 36, GOLD, a * k6, 'sans_black', 'l'); label(cv, '离开这里，客人还会不会来？', x0 + 40 - 16, yy + 102, 48, WHITE, a * kk, 'sans_black', 'l')
    else: label(cv, '在别人的平台上：', x0 + 30, yy + 50, 42, GOLD, a * k6, 'sans_black', 'l'); label(cv, '离开这里，客人还会不会来？', x0 + 420, yy + 50, 52, WHITE, a * kk, 'sans_black', 'l')


# ───────────────── 08 答案 ─────────────────
def s_z1(cv, t, t0, t1):
    m1, m2, m3 = WT('z1', '靠的不是') - 0.12, WT('z1', '而是让') - 0.12, WT('z1', '东西越多') - 0.12
    if t < m1: shot(cv, t, 'iphone1_b', t0, m1, 1.0, (1.0, 1.08)); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.6)), '如何变成一个世界？', '一件产品', size=P(86, 104)); return
    space(cv, t); a = ease(lin(t, m1, m1 + 0.35)); q0, q1 = xfade(t, m3 + 0.1, 0.4); g = ease(lin(t, m2, m3)); x, y, R = CX, P(680, 440), P(250, 230); lit = 0.10 + 0.5 * g + 0.4 * ease(lin(t, m3, t1 - 0.5)); planet(cv, x, y, R, t * 0.06, lit, a, t=t); ring_lamps(cv, x, y, R, 16, 9 * g + 7 * ease(lin(t, m3, t1 - 1.0)), a, t, P(0.74, 0.72), 1.34, MORE)
    label(cv, '不是自己多做几样', CX, P(250, 0), 48, MUTE, 0); s = '让别人愿意来，在它上面造东西'
    if t < m2: label(cv, '不是自己多做几样产品', CX, P(1130, 846), P(54, 52), MUTE, a * fade(t, m1 + 0.1, m2, 0.3, 0.2), 'sans_black')
    else: label(cv, s, CX, P(1130, 846), P(54, 52), GOLD, q0 * ease(lin(t, m2 + 0.05, m2 + 0.4)), 'sans_black')
    if q1 > 0.003:
        k1, k2 = reveal(t, 'z1', '东西越多'), reveal(t, 'z1', '人越多')
        if VERT: label(cv, '东西越多 → 人越多', CX, 1120, 58, WHITE, q1 * k1, 'sans_black'); label(cv, '人越多 → 来造的人越多', CX, 1210, 58, GOLD, q1 * k2, 'sans_black')
        else: label(cv, '东西越多', 330, 400, 66, WHITE, q1 * k1, 'sans_black'); label(cv, '来的人越多', 330, 490, 50, MUTE, q1 * k1, 'sans_black'); label(cv, '人越多', 1590, 400, 66, WHITE, q1 * k2, 'sans_black'); label(cv, '愿意来造的人越多', 1590, 490, 50, GOLD, q1 * k2, 'sans_black')


def s_z2(cv, t, t0, t1):
    space(cv, t); a = ease(lin(t, t0, t0 + 0.4)); m1, ml = WT('z2', '别人愿意来造') - 0.12, WT('z2', '这样的世界') - 0.12; q0, q1 = xfade(t, m1 + 0.05, 0.4); kl = ease(lin(t, WT('z2', '才是护城河') - 0.1, WT('z2', '才是护城河') + 0.4)); planet(cv, CX, P(1560, 1230), P(720, 780), t * 0.03, 0.5 + 0.5 * lin(t, m1, WT('z2', '才是护城河') + 0.3), a, t=t)
    if VERT: big(cv, '世界大，', CX, 560, 118, a * q0 * ease(lin(t, t0 + 0.1, t0 + 0.4))); big(cv, '不等于护城河深', CX, 716, 118, a * q0 * reveal(t, 'z2', '不等于'), GOLD, GOLDG)
    else: big(cv, '世界大，不等于护城河深', CX, 380, 118, a * q0 * ease(lin(t, t0 + 0.1, t0 + 0.4)), WHITE)
    for i, (s, w) in enumerate((('别人愿意来造', '别人愿意来造'), ('造好的东西，不容易搬走', '造好的东西'), ('最绕不开的那一块，在自己手里', '最绕不开'))):
        k = ease(lin(t, WT('z2', w) - 0.15, WT('z2', w) + 0.25)) * q1; y = P(330 + i * 150, 190 + i * 116); L = layer(); xx = P(110, 560); circle(L, (xx, y), 30, fill=True); fill(cv, L, QCOL[i], a * k); icon(cv, 'check', xx, y, 46, INK, a * k); label(cv, s, xx + 56 - 18, y, P(54, 54), WHITE, a * k, 'sans_black', 'l')
    y = P(930, 640); big(cv, '这样的世界，才是护城河', CX, y, P(88, 116), a * ease(lin(t, ml, ml + 0.3)), GOLD, GOLDG, scale=1.0 + 0.04 * (1 - kl), glow=0.25 + 0.4 * kl)
    # 结尾字幕由画面大字承担


SC = []
def add(fn, s0): SC.append([s0, None, fn])
def gap0(lid): return (tl.E(PREV[lid]) + tl.T(lid)) / 2
_ids = [s['id'] for s in tl.d['segs']]; PREV = {b: a for a, b in zip(_ids, _ids[1:])}
for _i in _ids:
    _f = globals().get('s_' + _i)
    if _f is None: continue          # v2–v6 与 v1 同一张清单
    add(_f, 0.0 if _i == 'o1' else HIT['title'] + 3.4 if _i == 'p1' else gap0(_i))
SC.insert(5, [HIT['title'], None, s_title]); SC.sort(key=lambda s: s[0])
SC = [(s[0], (SC[i + 1][0] if i + 1 < len(SC) else TOTAL), s[2]) for i, s in enumerate(SC)]
