"""《守住所有人的必经之路｜渠道与关键节点》横版分镜（1920×1080 · 30fps）。
与竖版共用旁白、配乐、时间线、字幕切分和片尾粒子；每个场景按 16:9 重新构图。
python3 src/video_h.py work still t1 t2 ... / chunk f0 f1 out.mp4 / nf / audit t0 t1 step out.json
直接读竖版 work/ 里的时间线和 hits.json；抽帧输出为 work/hstill_*.png。
"""
import os, sys
os.environ['ORIENT'] = 'h'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video as V
from video import *          # 引擎、时间线函数、通用小部件（W, H 已是 1920×1080）
import engine as _e

CY = 470          # 画面主体中心
SUB_Y = 960       # 字幕中心
SRC_Y, CRED_Y = 1032, 1062
CX2 = 1440        # 右栏中心


def credit(cv, key, a=1.0, y=None):
    c = CREDIT.get(key)
    if not c: return
    s = ('视频' if key.startswith('v_') else '图') + '：%s · %s · Wikimedia Commons' % (c.get('artist', '')[:34], c.get('license', ''))
    text(cv, s, 56, CRED_Y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


def source(cv, s, a=1.0, y=None):
    text(cv, s, 56, SRC_Y, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)


def side_fade(cv, x1, a0=0.55):
    """左侧人物照片的右缘渐隐到底色"""
    x = np.linspace(0, 1, x1, dtype=np.float32)[None, :, None]
    cv[:, :x1] *= (1 - 0.92 * np.clip((x - a0) / (1 - a0), 0, 1))


def vframe_h(cv, clip, t, t0, x0, y0, w, a=1.0, z0=1.0, z1=1.06, dur=6.0, edge=GOLD, **g):
    """视频放进 16:9 窗口，背后铺同一画面的虚化放大版"""
    if a <= 0.003: return
    f = grade(clip.get(t - t0), **g); zz = z0 + (z1 - z0) * ease(lin(t, t0, t0 + dur))
    small = cover(f, W // 6, H // 6, 1.0)
    bgi = cv2.resize(cv2.GaussianBlur(small, (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR) * 0.38
    cv *= (1 - a); cv += bgi * a
    h = int(round(w * 9 / 16)); x0, y0 = int(x0), int(y0)
    fr = cover(f, w, h, zz)
    sub = cv[y0:y0 + h, x0:x0 + w]; sub *= (1 - a); sub += fr * a
    if edge is not None:
        L = layer(); rect(L, x0, y0, x0 + w, y0 + h, fill=False, w=2); stroke_layer(cv, L, edge, 0.45 * a, glow=0.3)



def cred(cv, keys, a):
    ks = [k for k in keys if k in CREDIT and (has(k) or k.startswith('v_'))]
    if not ks: return
    parts = ['%s · %s' % (CREDIT[k].get('artist', '')[:24], CREDIT[k].get('license', '')) for k in ks]
    text(cv, ('图' if not ks[0].startswith('v_') else '视频') + '：' + ' ／ '.join(parts) + ' · Wikimedia Commons', 56, CRED_Y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


RX = 1400       # 右栏中心
LX0, LX1, PY0, PY1 = 90, 860, 200, 760   # 左栏照片框




def scorecard_h(cv, t, x0, y0, rows, a, w=1100, mx=330):
    card(cv, x0, y0, x0 + w, y0 + 50 + 96 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 74 + i * 96; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 40, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 52, y, 28, GREY, o, 'sans_med', anchor='l')


def quote_card_h(cv, who, lines, x0, y0, x1, a, size=40, col=GOLD, reveal=1.0):
    h = 90 + len(lines) * size * 1.5
    card(cv, x0, y0, x1, y0 + h, (0.08, 0.08, 0.10), 0.9 * a, col, glow=0.3)
    label(cv, who, x0 + 36, y0 + 44, 26, col, a, 'sans_bold', anchor='l')
    quote_block(cv, lines, x0 + 36, y0 + 92 + size * 0.5, size, a, 'serif_semi', WHITE, 1.5, reveal=reveal)


# ═══════════════════════ 第 09 期 · 牌照与特许经营 · 横版分镜 ═══════════════════════
# 左栏素材（16:9 窗口 90..890 × 190..640），右栏文字与图形（中心 RX）；机制动画用全幅。
MX0, MY0, MX1, MY1 = 90, 190, 890, 640



# ═══════════════════════ 第 10 期 · 渠道与关键节点 · 横版分镜 ═══════════════════════
# 左栏素材（16:9 窗口），右栏文字与图形（中心 RX）；路网、地图、沙漏等机制动画按 16:9 重新排布。
MX0, MY0, MX1, MY1 = 90, 190, 890, 640


def lmedia(cv, t, t0, vkey, pkeys, a, y0=MY0, y1=MY1, **g):
    return media(cv, t, t0, vkey, pkeys, MX0, y0, MX1, y1, a, **g)


def q_nav_h(cv, active, a, y=180, done=()):
    for i, (n, _) in enumerate(QS):
        x = W / 2 - 440 + i * 440; on = i == active; ok = i in done; c = QCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 195, y - 32, x + 195, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n.rstrip('？')), x, y, 30 if on else 26, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


# ── 引子 · 汽车经销商 ──
def sc_dealer(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.6, T('o2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '都说', W / 2, 200, 40, GREY, o1, 'sans_bold')
        big(cv, '中间商赚差价', W / 2, 300, 88, a=o1, grad=GOLDG, glow=0.4)
        pts = [(560, 560), (960, 560), (1360, 560)]
        for i, (n, c) in enumerate((('厂家', COLD), ('中间商', GOLD), ('顾客', WHITE))):
            o = o1 * ease(lin(t, 0.6 + 0.25 * i, 1.0 + 0.25 * i))
            node(cv, pts[i][0], pts[i][1], 46 if i == 1 else 36, c, o)
            label(cv, n, pts[i][0], 660, 32, c, o, 'sans_black')
        path(cv, [(606, 560), (914, 560)], GREY, o1, ease(lin(t, 1.2, 1.8)), 3, 0.2)
        path(cv, [(1006, 560), (1324, 560)], GREY, o1, ease(lin(t, 1.4, 2.0)), 3, 0.2)
        ob = reveal(t, 'o1', '日子很不好过')
        label(cv, '可这两年，有一大批中间商，日子很不好过', W / 2, 800, 40, WHITE, ob * o1, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '汽车经销商', MX0, 150, 40, WHITE, o2, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('o2') - 0.3, vpick('dealer_v'), ('dealer', 'dealer2', 'lot'), o2, edge=DEAL, sat=0.85, gain=0.95)
    s_, oh = pop(t, HIT['dealer'] - 0.3, 0.5)
    chip(cv, '全国 32,432 家 4S 店（2025 年底）', RX, 230, oh * o2, DEAL, 32)
    ks = ease(lin(t, HIT['loss'] - 0.8, HIT['loss'] + 0.4)) * o2
    if ks > 0.003:
        label(cv, '2025 年 · 经销商盈亏（协会调查）', RX, 320, 28, GREY, ks, 'sans_bold')
        X0, X1, y = 1000, 1800, 390; acc = X0
        for v, c, n in ((55.7, RED, '亏损 55.7%'), (20.8, GREY, '持平 20.8%'), (23.5, TEAL, '盈利 23.5%')):
            w_ = (X1 - X0) * v / 100 * ks
            L = layer(); rect(L, acc + 2, y - 32, acc + w_ - 2, y + 32, r=8); fill(cv, L, c, 0.9 * o2)
            if ks > 0.95: label(cv, n, acc + w_ / 2, y + 66, 28, c, o2, 'sans_black')
            acc += w_
    s_, on_ = pop(t, HIT['newcar'] - 0.4, 0.5)
    chip(cv, '新车业务：整体是亏的', RX, 540, on_ * o2, RED, 32)
    s_, og = pop(t, HIT['gh'] - 0.3, 0.5)
    label(cv, '广汇汽车：曾有 695 家 4S 店', RX, 660, 34, WHITE, og * o2, 'sans_black')
    label(cv, '2024 年 8 月从 A 股退市', RX, 715, 34, RED, ease(lin(t, HIT['delist'] - 0.4, HIT['delist'])) * o2, 'sans_black')
    source(cv, '中国汽车流通协会《2025 年全国汽车经销商生存状况调查》；广汇汽车公告', o2)
    cred(cv, [kk] if kk else [], o2)


# ── 引子 · App Store ──
def sc_app(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    label(cv, '另一个中间商，就在你的手机里', MX0, 150, 40, WHITE, a, 'sans_black', anchor='l')
    xi = ease(lin(t, WT('o4', '基本只能经过') - 0.9, WT('o4', '基本只能经过') - 0.3))
    if not (vid('phone_v') or has('phone') or has('phone2')): xi = 1.0   # 没有手机实景就直接进图解
    oi = a * fo(xi)
    if oi > 0.003:
        kk = lmedia(cv, t, T('o4') - 0.3, vpick('phone_v'), ('phone', 'phone2'), oi, edge=SKY, sat=0.85, gain=0.95)
        cred(cv, [kk] if kk else [], oi)
    ob = a * fi(xi)
    if ob > 0.003:
        box = phone(cv, 490, 560, 300, 620, ob)
        apps(cv, box, ob, 12, 3, lambda i: ease(lin(t, WT('o4', '基本只能经过') + 0.08 * i, WT('o4', '基本只能经过') + 0.4 + 0.08 * i)))
        L = layer(); rect(L, 400, 238, 580, 284, r=12); fill(cv, L, mix(SKY, INK, 0.5), 0.95 * ob)
        label(cv, 'App Store', 490, 261, 26, WHITE, ob, 'sans_black')
        label(cv, '中国大陆：装应用基本只能经过它', 490, 905, 26, GREY, ob, 'sans_bold')
    oc = reveal(t, 'o4', '要从中抽成') * a
    label(cv, '应用内买会员、买道具 · 苹果抽成（标准）', RX, 300, 32, WHITE, oc, 'sans_bold')
    s_, o25 = pop(t, HIT['cut25'] - 0.3, 0.5)
    stat(cv, RX, 450, '25', '%', o25 * a, col=SKY, size=170, usize=80, grad=BLUEG)
    o30 = reveal(t, 'o4', '以前是百分之三十') * a
    label(cv, '2026 年 3 月以前：30%', RX, 610, 34, GREY, o30, 'sans_bold')
    strike(cv, RX, 610, 380, ease(lin(t, WT('o4', '以前是百分之三十') + 0.4, WT('o4', '以前是百分之三十') + 0.9)), o30, GREY)
    label(cv, '小企业等：12%（此前 15%）', RX, 680, 28, GREY, o30, 'sans_med')
    source(cv, 'Apple 开发者新闻（2026-03-13）：中国内地 App Store 佣金调整，3 月 15 日起', a)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    label(cv, '同样站在卖家和买家中间', W / 2, 170, 36, GREY, a, 'sans_bold')
    rows = (('汽车经销商', '卖出一辆新车，常常赚不到钱', DEAL, WT('o5', '一个卖出一辆新车'), ('dealer2', 'dealer', 'lot')),
            ('App Store', '自己不做应用，按标准分走四分之一', SKY, WT('o5', '一个自己不做'), ('phone', 'phone2')))
    for i, (n, d, col, ts, ks) in enumerate(rows):
        x0 = 120 + i * 860; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, x0, 220, x0 + 820, 640, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        thumb(cv, ks, x0 + 24, 244, x0 + 796, 470, o, edge=col)
        label(cv, n, x0 + 410, 530, 42, WHITE, o, 'sans_black')
        label(cv, d, x0 + 410, 600, 32, col, o, 'sans_black')
    o7 = ease(lin(t, HIT['why'] - 0.9, HIT['why'] - 0.3))
    big(cv, '中间商的钱，到底凭什么收？', W / 2, 790, 70, a=o7, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2)); c = (W / 2, 560)
    for side in (-1, 1):
        for j in range(7):
            p = (W / 2 + side * 640, 380 + j * 60)
            node(cv, p[0], p[1], 9, GOLD if side < 0 else WHITE, 0.8 * k, glow=0.3)
            path(cv, [p, (c[0] + side * 30, c[1])], GOLD, 0.4 * k, ease(lin(u, 0.2 + 0.05 * j, 1.0 + 0.05 * j)), 2, 0.3)
    node(cv, c[0], c[1], 28, GOLD, k, glow=1.2)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '守住所有人的必经之路', W / 2, 250, 104, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '渠道与关键节点', W / 2, 760, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'CHANNELS & CHOKEPOINTS', W / 2, 845, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 10 期', W / 2, 900, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 钱沿着路往回分 ──
CHAIN_H = [(330, 600), (750, 600), (1170, 600), (1590, 600)]


def sc_chain(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x2 = ease(lin(t, T('p2') - 0.5, T('p2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '先看钱是怎么分的', W / 2, 190, 60, a=o1, grad=GOLDG, glow=0.4)
        names = ('做出来', '一道手', '又一道手', '交到你手里')
        TH = (('factory', 'factory2'), ('truck', 'truck2'), ('shelf', 'dealer2', 'dealer'), ('buyer',))
        for i, (p, n) in enumerate(zip(CHAIN_H, names)):
            o = o1 * ease(lin(t, HIT['chain'] - 0.8 + 0.2 * i, HIT['chain'] - 0.4 + 0.2 * i))
            thumb(cv, TH[i], p[0] - 150, 280, p[0] + 150, 470, o, edge=GREY)
            node(cv, p[0], p[1], 34, GOLD if 0 < i < 3 else (COLD if i == 0 else WHITE), o)
            label(cv, n, p[0], p[1] + 120, 30, GREY, o, 'sans_bold')
            if i: path(cv, [(CHAIN_H[i - 1][0] + 40, p[1]), (p[0] - 40, p[1])], GREY, o, 1.0, 3, 0.2)
        kb = lin(t, HIT['back'] - 0.3, HIT['back'] + 3.0)
        if kb > 0:
            pos = ppos([CHAIN_H[3], CHAIN_H[0]], kb); coin(cv, pos[0], pos[1] + 62, o1, GOLD, 20)
            for i in (2, 1, 0):
                got = ease(lin(kb, (3 - i) / 3 - 0.18, (3 - i) / 3 + 0.02)); hh = 70 * got * (0.6 if i else 0.9)
                L = layer(); rect(L, CHAIN_H[i][0] + 50, 600 - hh, CHAIN_H[i][0] + 90, 600, r=6); fill(cv, L, GOLD, 0.85 * o1 * (got > 0.01))
        ob = reveal(t, 'p1', '一段一段往回分') * o1
        label(cv, '你付的每一块钱，一段一段往回分', W / 2, 830, 38, WHITE, ob, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '每一段能分多少，不看它经手多少钱', 620, 180, 36, WHITE, o2, 'sans_black')
    label(cv, '看别人绕开它有多难', 620, 240, 42, GOLD, o2 * reveal(t, 'p2', '看别人绕开它'), 'sans_black')
    y = 620; L0 = (110, y); R0 = (1130, y); c = (620, y)
    path(cv, [L0, (580, y)], GOLD, o2, 1.0, 5, 0.4); path(cv, [(660, y), R0], GOLD, o2, 1.0, 5, 0.4)
    node(cv, c[0], c[1], 38, GOLD, o2, glow=0.9)
    kd = ease(lin(t, WT('p2', '绕开它') - 0.2, WT('p2', '绕开它') + 0.8))
    path(cv, bez((260, y - 10), (620, y - 420), (980, y - 10), 30), GREY, o2, kd, 4, 0.2, dash=14)
    label(cv, '绕路', 270, y - 150, 30, GREY, o2 * kd, 'sans_black')
    flow(cv, [L0, c, R0], t, WHITE, o2, 4, 0.12, 7)
    kc = ease(lin(t, HIT['cap'] - 0.6, HIT['cap'] + 0.4))
    tbars(cv, 1500, 760, 380, 0.55 + 0.37 * kc, 0.92, o2 * reveal(t, 'p2', '能收多少过路费'), cap=kc > 0.3)
    s_, ocap = pop(t, HIT['detour'] - 0.3, 0.5)
    big(cv, '过路费的上限 = 绕路的代价', 1500, 260, 46, a=ocap * o2, grad=GOLDG, glow=0.4)


# ── 01 · 两条路 ──
def sc_twoways(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p3') - 0.3, T('p3') + 0.4))
    label(cv, '一辆车', 120, 170, 36, DEAL, a, 'sans_black', anchor='l')
    maker = (180, 460); buyer = (820, 460)
    node(cv, *maker, 36, COLD, a); label(cv, '车企', maker[0], 395, 28, COLD, a, 'sans_bold')
    node(cv, *buyer, 36, WHITE, a); label(cv, '买车的人', buyer[0], 395, 28, WHITE, a, 'sans_bold')
    for j in range(4):
        p = (500, 300 + j * 100); o = a * ease(lin(t, T('p3') + 0.2 * j, T('p3') + 0.4 + 0.2 * j))
        node(cv, p[0], p[1], 20, DEAL, o, glow=0.3)
        path(cv, [(maker[0] + 40, maker[1]), (p[0] - 26, p[1])], GREY, 0.7 * o, 1.0, 2, 0.1)
        path(cv, [(p[0] + 26, p[1]), (buyer[0] - 40, buyer[1])], GREY, 0.7 * o, 1.0, 2, 0.1)
    label(cv, '4S 店', 500, 240, 26, DEAL, a, 'sans_bold')
    kd = ease(lin(t, HIT['direct'] - 0.4, HIT['direct'] + 0.8))
    path(cv, bez((maker[0], maker[1] + 40), (500, 780), (buyer[0], buyer[1] + 40), 30), TEAL, a, kd, 4, 0.5)
    label(cv, '直营店 · 网上卖', 500, 700, 26, TEAL, a * kd, 'sans_bold')
    kq = reveal(t, 'p3', '比完附近每一家店') * a
    if kq > 0.003: label(cv, '哪家便宜去哪家', buyer[0], 345, 26, WHITE, kq, 'sans_bold')
    s_, oe = pop(t, HIT['easy'] - 0.4, 0.5)
    chip(cv, '绕开任何一家店，都不难', 500, 830, oe * a, DEAL, 32)
    ob = ease(lin(t, T('p4') - 0.3, T('p4') + 0.3)) * a
    if ob <= 0.003: return
    L = layer(); line(L, (980, 220), (980, 860), 2); stroke_layer(cv, L, GREY, 0.3 * ob)
    box = phone(cv, 1200, 520, 260, 480, ob, SKY)
    apps(cv, box, ob, 12, 3)
    L = layer(); rect(L, 1125, 228, 1275, 268, r=10); fill(cv, L, mix(SKY, INK, 0.5), 0.95 * ob)
    label(cv, 'App Store', 1200, 248, 22, WHITE, ob, 'sans_black')
    s_, oo = pop(t, HIT['only'] - 0.4, 0.5)
    label(cv, '在中国大陆', 1600, 360, 30, GREY, oo * ob, 'sans_bold')
    label(cv, '只有这一条路', 1600, 430, 48, SKY, oo * ob, 'sans_black')
    s_, ow = pop(t, HIT['built'] - 0.4, 0.5)
    label(cv, '路是苹果自己修的：', 1600, 560, 32, WHITE, ow * ob, 'sans_bold')
    label(cv, '手机是它的，', 1600, 615, 32, WHITE, ow * ob, 'sans_bold')
    label(cv, '系统也是它的', 1600, 665, 32, WHITE, ow * ob, 'sans_bold')


# ── 01 · 渠道广 vs 必经之路；波特；三个问题 ──
def sc_wide(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p5') - 0.3, T('p5') + 0.4))
    x6 = ease(lin(t, T('p6') - 0.6, T('p6') - 0.1)); x7 = ease(lin(t, T('p7') - 0.6, T('p7') - 0.1))
    o1 = a * fo(x6)
    if o1 > 0.003:
        big(cv, '要分清两件事', W / 2, 170, 56, a=o1, grad=GOLDG, glow=0.4)
        ow = reveal(t, 'p5', '渠道广') * o1; om = reveal(t, 'p5', '必经之路，是') * o1
        for i, (o, col, n, d, f, xx) in enumerate(((ow, DEAL, '渠道广', '能碰到多少顾客', net_wide, 140), (om, GOLD, '必经之路', '不经过你，就碰不到顾客', net_must, 1000))):
            card(cv, xx, 240, xx + 780, 860, (0.08, 0.08, 0.10), 0.9 * o, col, glow=0.3)
            label(cv, n, xx + 390, 300, 42, col, o, 'sans_black')
            f(cv, xx + 140, 350, 500, 330, o, t)
            label(cv, d, xx + 390, 730, 30, WHITE, o, 'sans_bold')
        s_, op = pop(t, HIT['pu'] - 0.3, 0.5); s_, os_ = pop(t, HIT['shou'] - 0.3, 0.5)
        big(cv, '靠铺', 530, 800, 46, a=op * o1, color=DEAL, glow=0.2)
        big(cv, '靠守', 1390, 800, 46, a=os_ * o1, grad=GOLDG, glow=0.5)
    o2 = a * fi(x6) * fo(x7)
    if o2 > 0.003:
        card(cv, 110, 230, 880, 560, (0.08, 0.08, 0.10), 0.9 * o2, GOLD, glow=0.3)
        big(cv, '波', 260, 395, 160, a=o2, grad=GOLDG, glow=0.5, fname='serif_black')
        label(cv, '迈克尔·波特', 390, 340, 46, WHITE, o2, 'sans_black', anchor='l')
        label(cv, 'Michael E. Porter', 390, 400, 26, GREY, o2, 'sans_med', anchor='l')
        label(cv, '哈佛商学院教授', 390, 440, 26, GREY, o2, 'sans_med', anchor='l')
        label(cv, '五力框架：产业链上谁说了算', 390, 500, 28, GOLD, o2, 'sans_bold', anchor='l')
        for i, n in enumerate(('越集中', '越没有替代品', '对方换掉它越难')):
            s_, o = pop(t, HIT['cond%d' % i] - 0.3, 0.5); y = 280 + i * 125
            card(cv, 980, y - 48, 1810, y + 48, mix(GOLD, INK, 0.86), 0.92 * o * o2, GOLD, glow=0.3)
            label(cv, '一方' + n, 1030, y, 36, WHITE, o * o2, 'sans_black', anchor='l')
        ok_ = reveal(t, 'p6', '话语权就越大') * o2
        big(cv, '→ 话语权就越大', 1395, 690, 50, a=ok_, grad=GOLDG, glow=0.4)
        label(cv, '据波特五力框架（转述）', 495, 620, 24, GREY, o2, 'sans_med')
    o3 = a * fi(x7)
    if o3 <= 0.003: return
    big(cv, '一个中间位置要成为护城河，要回答三个问题', W / 2, 220, 52, a=o3, grad=GOLDG, glow=0.4)
    for i, (n, d) in enumerate(QS):
        s_, o = pop(t, HIT['ask%d' % i] - 0.2, 0.5); x = 380 + i * 580
        card(cv, x - 260, 340, x + 260, 720, mix(QCOL[i], INK, 0.86), 0.92 * o * o3, QCOL[i], glow=0.4)
        label(cv, '①②③'[i], x, 430, 60, QCOL[i], o * o3, 'sans_black')
        label(cv, n, x, 550, 44, QCOL[i], o * o3, 'sans_black')
        label(cv, d, x, 640, 26, WHITE, o * o3, 'sans_med')


# ── 02 · 第一问：苏伊士运河 ──
MAPBOX_H = (980, 300, 620, 400)


def sc_suez(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    q_nav_h(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '绕得过去吗？', W / 2, 380, 96, a=o1, grad=GOLDG, glow=0.5)
        for i, s_ in enumerate(('两头的人不经过你，能不能直接见面？', '绕路，要多花多少钱、多少时间？')):
            label(cv, s_, W / 2, 560 + i * 80, 38, WHITE, o1 * reveal(t, 'a1', ('能不能直接见面', '要多花多少钱')[i]), 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kk = lmedia(cv, t, T('a2') - 0.3, vpick('suez_v'), ('suez2', 'suez3', 'suez1'), o2, 250, 700, edge=SEA, sat=0.85, gain=0.95)
    ks = ease(lin(t, HIT['suez'] - 0.3, HIT['suez'] + 1.2)); kc = ease(lin(t, HIT['cape'] - 0.3, HIT['cape'] + 1.6))
    world(cv, MAPBOX_H, o2, ks, kc, 0.0, t, ks, 0.0)
    label(cv, '苏伊士运河', *mp(MAPBOX_H, (0.535, -0.075)), 26, SEA, o2 * ks, 'sans_black')
    path(cv, [mp(MAPBOX_H, (0.535, -0.025)), mp(MAPBOX_H, (0.535, 0.235))], SEA, o2 * ks, 1.0, 2, 0.2)
    label(cv, '好望角', *mp(MAPBOX_H, (0.27, 1.06)), 26, GREY, o2 * kc, 'sans_bold')
    s_, ow = pop(t, HIT['week'] - 0.4, 0.5)
    label(cv, '绕路：多几千海里，多一到两个星期', 1290, 770, 32, WHITE, ow * o2, 'sans_black')
    x3 = ease(lin(t, HIT['rev102'] - 0.8, HIT['rev102'] - 0.3))
    s_, o12 = pop(t, HIT['p12'] - 0.3, 0.5); o12 = o12 * o2 * (1 - x3)
    if o12 > 0.003:
        stat(cv, 1740, 400, '12', '%', o12, col=SEA, size=90, usize=40)
        label(cv, '全球贸易', 1740, 480, 24, GREY, o12, 'sans_bold')
        label(cv, '2023 年以前', 1740, 518, 22, GREY, o12, 'sans_med')
    if x3 > 0.003:
        stat(cv, 1740, 400, '102', '亿美元', x3 * o2, col=GOLD, size=72, usize=26, grad=GOLDG)
        label(cv, '2023 年收入', 1740, 480, 24, GREY, x3 * o2, 'sans_bold')
        label(cv, '创历史纪录', 1740, 518, 22, GOLD, x3 * o2, 'sans_bold')
    source(cv, '世界经济论坛；新西兰外交贸易部；苏伊士运河管理局（日历年，经 AFP）；地图为示意', o2)
    cred(cv, [kk] if kk else [], o2)


# ── 02 · 第一问：机票代理 ──
def sc_agent(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    q_nav_h(cv, 0, a)
    label(cv, '反过来：机票代理', MX0, 260, 38, WHITE, a, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('a4') - 0.3, vpick('airport_v'), ('airport', 'airport2'), a, 300, 750, edge=COLD, sat=0.85, gain=0.95)
    air = (1040, 560); pax = [(1790, 400 + 70 * j) for j in range(5)]; ags = [(1420, 400 + 70 * j) for j in range(5)]
    node(cv, *air, 38, COLD, a); label(cv, '航空公司', air[0], 635, 26, COLD, a, 'sans_bold')
    kz = ease(lin(t, HIT['zero'] - 0.4, HIT['zero'] + 0.6)); kp = reveal(t, 'a5', '那几个平台', 0.6)
    for j, p in enumerate(ags):
        keep = j == 2; o = a * (1 - kz * (0.0 if keep else 0.85))
        col = mix(GOLD, (0.40, 0.42, 0.48), kz) if not keep else mix(GOLD, SKY, kp)
        r = 18 + (12 * kp if keep else 0)
        path(cv, [(air[0] + 42, air[1]), (p[0] - r - 4, p[1])], GREY, 0.6 * o, 1.0, 2, 0.1)
        for q in pax: path(cv, [(p[0] + r + 4, p[1]), (q[0] - 24, q[1])], GREY, 0.25 * o, 1.0, 2, 0.0)
        node(cv, p[0], p[1], r, col, o, glow=0.3)
    for q in pax: node(cv, q[0], q[1], 18, WHITE, a, glow=0.2)
    label(cv, '乘客', 1790, 345, 26, WHITE, a, 'sans_bold')
    oc = a * (1 - kz) * reveal(t, 'a4', '给代理佣金')
    label(cv, '代理 · 按票价拿佣金', 1420, 730, 26, GOLD, oc, 'sans_bold')
    kr = ease(lin(t, HIT['ownroad'] - 0.3, HIT['ownroad'] + 1.0))
    path(cv, bez((air[0], air[1] - 42), (1360, 230), (pax[0][0] - 22, pax[0][1] - 12), 30), TEAL, a, kr, 5, 0.6)
    label(cv, '官网 · App 直接卖', 1060, 300, 26, TEAL, a * kr, 'sans_black', anchor='l')
    s_, oz = pop(t, HIT['zero'] - 0.3, 0.5)
    ox = reveal(t, 'a5', '有没有本事') * a
    chip(cv, '2015 年起 · 国内机票代理佣金：0%', 1420, 800, oz * a * (1 - ox), RED, 30)
    label(cv, '能留下来的：顾客本来就愿意先打开的平台', 1420, 870, 26, SKY, kp * a * (1 - ox), 'sans_bold')
    label(cv, '看对方能不能自己修一条路', 1420, 820, 38, GOLD, ox, 'sans_black')
    source(cv, '界面、虎嗅（2015-06：南航、厦航、国航、东航先后降到零）；民航局通知（2016-02）', a)
    cred(cv, [kk] if kk else [], a)


# ── 03 · 第二问：沙漏 ──
def sc_hour(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    q_nav_h(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.6, T('b2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '谁离不开谁？', W / 2, 400, 96, a=o1, grad=BLUEG, glow=0.5)
        label(cv, '绕不过去还不够，还要看两头有多分散', W / 2, 600, 40, WHITE, o1 * reveal(t, 'b1', '两头有多分散'), 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    cx = 520
    od = reveal(t, 'b2', '数不清的开发者') * o2; ou = reveal(t, 'b2', '上亿的') * o2; oo = ease(lin(t, HIT['one'] - 0.4, HIT['one'])) * o2
    hourglass(cv, cx, 290, 560, 830, 620, 620, 90, SKY, o2)
    crowd(cv, cx, 300, 560, 100, 90, APPCOL[0], od, 6, 3, 340)
    label(cv, '数不清的开发者', cx, 255, 28, WHITE, od, 'sans_black')
    crowd(cv, cx, 720, 340, 100, 140, WHITE, ou, 5, 5, 560)
    label(cv, '上亿的 iPhone 用户', cx, 870, 28, WHITE, ou, 'sans_black')
    node(cv, cx, 560, 62, SKY, oo, glow=1.0)
    label(cv, '苹果一家', cx, 560, 24, WHITE, oo, 'sans_black')
    x3 = ease(lin(t, HIT['giant'] - 0.8, HIT['giant'] - 0.3))
    kd_ = thumb(cv, ('devs', 'devs2'), 1000, 250, 1840, 520, od * (1 - x3), edge=SKY)
    kg_ = thumb(cv, ('gamefair2', 'gamefair'), 1000, 250, 1840, 520, x3 * o2, edge=(0.40, 0.80, 0.50))
    cred(cv, [kd_] if (kd_ and x3 < 0.5) else ([kg_] if kg_ else []), o2)
    oa = reveal(t, 'b2', '离开它') * o2 * (1 - x3)
    label(cv, '普通开发者：离开它，就碰不到这些用户', RX, 620, 32, WHITE, oa, 'sans_black')
    ob = reveal(t, 'b2', '对它来说') * o2 * (1 - x3)
    label(cv, '对它来说：少了哪一个，都不要紧', RX, 700, 32, SKY, ob, 'sans_black')
    if x3 > 0.003:
        og = x3 * o2
        L = layer(); rect(L, cx - 90, 310, cx + 90, 400, r=18); fill(cv, L, (0.40, 0.80, 0.50), 0.95 * og)
        label(cv, '微信', cx, 355, 34, INK, og, 'sans_black')
        label(cv, '另一头出现一个巨人', RX, 580, 32, (0.40, 0.80, 0.50), og, 'sans_black')
        s_, o15 = pop(t, HIT['p15'] - 0.3, 0.5)
        stat(cv, 1220, 700, '15', '%', o15 * o2, col=SKY, size=96, usize=44, grad=BLUEG)
        label(cv, '2025-11 · 小程序类交易抽成', 1220, 780, 24, GREY, o15 * o2, 'sans_bold')
        oc = ease(lin(t, HIT['canpay'] - 0.4, HIT['canpay'] + 0.1)) * o2
        label(cv, '微信随后宣布：', 1620, 660, 28, GREY, oc, 'sans_bold')
        label(cv, 'iPhone 上的小游戏', 1620, 710, 30, WHITE, oc, 'sans_black')
        label(cv, '也能付费了', 1620, 755, 30, WHITE, oc, 'sans_black')
        source(cv, 'Apple Mini Apps Partner Program（2025-11-13）；微信公开课；此前 iOS 小游戏不提供虚拟支付', og)


# ── 03 · 第二问：汽车经销商 ──
def sc_dealer2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b4') - 0.3, T('b4') + 0.4))
    q_nav_h(cv, 1, a, done=(0,))
    x6 = ease(lin(t, T('b6') - 0.6, T('b6') - 0.1))
    o1 = a * fo(x6)
    if o1 > 0.003:
        label(cv, '汽车经销商：正好站在反面', MX0, 260, 36, DEAL, o1, 'sans_black', anchor='l')
        kk = lmedia(cv, t, T('b4') - 0.3, vpick('lot_v', 'dealer_v'), ('lot', 'lot2', 'dealer2', 'dealer'), o1, 300, 750, edge=DEAL, sat=0.85, gain=0.95)
        cred(cv, [kk] if kk else [], o1)
        ot = reveal(t, 'b4', '上游的车企') * o1
        for j in range(4):
            x = 1090 + j * 220; L = layer(); rect(L, x - 80, 270, x + 80, 340, r=14); fill(cv, L, mix(COLD, INK, 0.3), 0.92 * ot)
        label(cv, '车企：少得多，也大得多', 1420, 375, 28, COLD, ot, 'sans_black')
        kq = ease(lin(t, HIT['squeeze'] - 0.6, HIT['squeeze'] + 0.4)); om = reveal(t, 'b4', '只卖一个品牌') * o1
        for j in range(9):
            x = 1020 + j * 100; y = 500; col = mix(DEAL, RED, kq)
            L = layer(); rect(L, x - 34, y - 34 + 10 * kq, x + 34, y + 34 - 10 * kq, r=8); fill(cv, L, mix(col, INK, 0.4), 0.92 * om)
        label(cv, '4S 店：多数只卖一个品牌', 1420, 562, 28, DEAL, om, 'sans_black')
        crowd(cv, 1420, 650, 800, 40, 110, WHITE, om, 5, 7)
        label(cv, '买车的人', 1420, 720, 26, WHITE, om, 'sans_bold')
        ow = ease(lin(t, HIT['war'] - 0.4, HIT['war'] + 0.2)) * o1
        if ow > 0.003:
            ph = (t * 1.2) % 1.0; L = layer()
            for x in (1100, 1360, 1620):
                arrow(L, (x, 405 + 10 * ph), (x, 445 + 10 * ph), 4, 14); arrow(L, (x, 640 - 10 * ph), (x, 595 - 10 * ph), 4, 14)
            stroke_layer(cv, L, RED, ow, glow=0.4)
            label(cv, '降价、压库存', 1840, 425, 24, RED, ow, 'sans_bold', anchor='r')
        s_, oq = pop(t, HIT['squeeze'] - 0.3, 0.5)
        chip(cv, '两头的压力，很大一部分挤到了中间', 1420, 795, oq * o1, RED, 30)
        ox = reveal(t, 'b5', '一个重要原因') * o1
        label(cv, '开头那么多经销商亏损的一个重要原因', 1420, 860, 28, WHITE, ox, 'sans_bold')
        source(cv, '中国汽车流通协会：价格倒挂与库存压力是经销商最大的困难', o1)
    o2 = a * fi(x6)
    if o2 <= 0.003: return
    big(cv, '一个中间位置值多少钱，要看两头', W / 2, 330, 58, a=o2, grad=GOLDG, glow=0.4)
    for i, (s_, col, w_) in enumerate((('两头越分散，你越说了算', SKY, '两头越分散'), ('有一头比你还集中，被挤压的就可能是你', RED, '比你还集中'))):
        o = reveal(t, 'b6', w_) * o2; x0 = 110 + i * 860
        card(cv, x0, 480, x0 + 830, 700, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, s_, x0 + 415, 590, 34, col, o, 'sans_black')


# ── 04 · 第三问：两根柱子；运河打折 ──
def sc_toll(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    q_nav_h(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '收得有没有分寸？', 560, 380, 76, a=o1, grad=TEALG, glow=0.5)
        kr = ease(lin(t, HIT['limit'] - 0.4, HIT['build2'] - 0.2))
        tbars(cv, 1300, 820, 480, 0.45 + 0.47 * kr, 0.95, o1)
        label(cv, '上限', 1560, 820 - 480 * 0.95, 26, WHITE, o1, 'sans_bold', anchor='l')
        kb = ease(lin(t, HIT['build2'] - 0.3, HIT['build2'] + 1.2))
        path(cv, bez((1600, 760), (1880, 560), (1680, 380), 30), TEAL, o1, kb, 5, 0.6)
        label(cv, '有人开始修路', 1720, 330, 28, TEAL, o1 * kb, 'sans_black')
        label(cv, '收得太贴近上限，', 560, 540, 36, WHITE, o1 * kb, 'sans_black')
        label(cv, '就等于在劝别人去修路', 560, 600, 36, WHITE, o1 * kb, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kk = lmedia(cv, t, T('c2') - 0.3, vpick('ship_v'), ('ship', 'ship2', 'suez2'), o2, 250, 700, edge=SEA, sat=0.85, gain=0.95)
    label(cv, '苏伊士运河：一直盯着绕路的价格', RX, 260, 34, SEA, o2, 'sans_black')
    kf = ease(lin(t, HIT['fuel'] - 0.3, HIT['fuel'] + 1.0)); kd = ease(lin(t, HIT['discount'] - 0.3, HIT['discount'] + 0.8))
    tbars(cv, RX, 720, 300, 0.80 - 0.32 * kd, 0.95 - 0.30 * kf, o2, ('运河的收费', '绕好望角的成本'), (SEA, GREY))
    label(cv, '燃油便宜 → 绕路变便宜', 1660, 340, 24, GREY, o2 * kf, 'sans_bold')
    s_, od = pop(t, HIT['discount'] - 0.3, 0.5)
    chip(cv, '运河打折，把船留下', 1140, 340, od * o2, SEA, 26)
    oe = reveal(t, 'c2', '比如从美国东海岸') * o2
    label(cv, '例：美国东海岸 → 亚洲的集装箱船', RX, 850, 30, WHITE, oe, 'sans_bold')
    source(cv, 'Seatrade Maritime：苏伊士运河管理局对美东—亚洲集装箱船的回扣（低油价时期）', o2)
    cred(cv, [kk] if kk else [], o2)


# ── 04 · 第三问：安卓游戏渠道 ──
def sc_android(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    q_nav_h(cv, 2, a, done=(0, 1))
    x5 = ease(lin(t, T('c5') - 0.6, T('c5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        label(cv, '国内安卓手机上的游戏', MX0, 260, 36, WHITE, o1, 'sans_black', anchor='l')
        xg = ease(lin(t, HIT['ownway'] - 0.9, HIT['ownway'] - 0.3))
        if xg > 0.003:
            kk = lmedia(cv, t, HIT['ownway'] - 0.6, vpick('game_v'), ('gamefair2', 'gamefair'), o1 * xg, 300, 750, edge=AMBER, sat=0.85, gain=0.95)
            cred(cv, [kk] if kk else [], o1 * xg)
        for i, (n, v, col, ts) in enumerate((('手机厂商的应用商店', 0.5, RED, HIT['fifty']), ('苹果（同一时期）', 0.3, SKY, HIT['thirty']))):
            y = 420 + i * 170; o = ease(lin(t, ts - 0.5, ts + 0.1)) * o1 * (1 - xg)
            label(cv, n, 110, y - 50, 30, col, o, 'sans_black', anchor='l')
            bar(cv, 110, y + 10, 740, v / 0.5 * 0.9, col, o, 52)
            label(cv, ('五五分成', '三成')[i], 880, y + 10, 34, col, o, 'sans_black', anchor='r')
        ok_ = ease(lin(t, HIT['ownway'] - 0.4, HIT['ownway'] + 1.0)); oy = o1 * ease(lin(t, HIT['ownway'] - 0.8, HIT['ownway'] - 0.3))
        g, s_, p = (1060, 560), (1420, 560), (1780, 560)
        node(cv, *g, 34, AMBER, oy); label(cv, '大游戏', g[0], 630, 26, AMBER, oy, 'sans_bold')
        node(cv, *s_, 30, RED, oy * (1 - 0.6 * ok_)); label(cv, '厂商商店', s_[0], 630, 26, RED, oy * (1 - 0.6 * ok_), 'sans_bold')
        node(cv, *p, 34, WHITE, oy); label(cv, '玩家', p[0], 630, 26, WHITE, oy, 'sans_bold')
        path(cv, [(g[0] + 38, g[1]), (s_[0] - 34, s_[1])], GREY, oy * (1 - 0.6 * ok_), 1.0, 3, 0.1)
        path(cv, [(s_[0] + 34, s_[1]), (p[0] - 38, p[1])], GREY, oy * (1 - 0.6 * ok_), 1.0, 3, 0.1)
        path(cv, bez((g[0], g[1] - 40), (1420, 330), (p[0], p[1] - 40), 30), TEAL, oy, ok_, 5, 0.6)
        label(cv, '官网下载', 1420, 395, 26, TEAL, oy * ok_, 'sans_black')
        s_, og = pop(t, HIT['gs'] - 0.3, 0.5)
        chip(cv, '2020 · 《原神》上线时没有上华为、小米等商店', 1420, 750, og * o1, AMBER, 26)
        om = reveal(t, 'c4', '越来越多的大游戏') * o1
        label(cv, '后来：越来越多的大游戏撤出或绕开这些商店', 1420, 830, 26, WHITE, om, 'sans_bold')
        source(cv, '虎嗅、每经（2021-01）；第一财经、界面、蓝鲸新闻（2023–2025）', o1)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    label(cv, '安卓手机本来就能从官网装游戏', 600, 360, 36, WHITE, o2, 'sans_black')
    big(cv, '收得越多，绕的人越多', 600, 470, 60, a=o2 * reveal(t, 'c5', '收得越多'), grad=REDG, glow=0.4)
    kd = reveal(t, 'c5', '还留着多大的距离', 0.8) * o2
    tbars(cv, 1400, 820, 500, 0.55, 0.92, o2, ('你收的钱', '对方绕路的代价'), (GOLD, GREY), cap=False)
    if kd > 0.003:
        x = 1400 - 45 - 150 / 2; y0, y1 = 820 - 500 * 0.92, 820 - 500 * 0.55
        L = layer(); arrow(L, (x - 110, y1 - 8), (x - 110, y0 + 8), 3, 12); arrow(L, (x - 110, y0 + 8), (x - 110, y1 - 8), 3, 12)
        stroke_layer(cv, L, TEAL, kd)
        label(cv, '分寸', x - 140, (y0 + y1) / 2, 34, TEAL, kd, 'sans_black', anchor='r')
        label(cv, '你收的钱，离对方绕路的代价，还留着多大的距离', 600, 640, 30, TEAL, kd, 'sans_bold')


# ── 05 · 中国考题 ──
def sc_wenxuan(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三个问题，做个体检', MX0, 150, 34, GREY, a, 'sans_bold', anchor='l')
    kk = lmedia(cv, t, T('g1') - 0.3, None, ('xhbook', 'xhbook2', 'books_x'), a, edge=GOLD, sat=0.85, gain=0.95)
    big(cv, '新华文轩', RX, 210, 60, a=a * reveal(t, 'g1', '新华文轩'), grad=GOLDG, glow=0.4)
    label(cv, '四川义务教育免费教科书 · 多年来由它供应', RX, 290, 28, WHITE, a * reveal(t, 'g1', '免费教科书'), 'sans_bold')
    s_, o13 = pop(t, HIT['wx13'] - 0.4, 0.5)
    label(cv, '最新一学年合同：预估约 13 亿元', RX, 340, 30, GOLD, o13 * a, 'sans_black')
    rows = (('① 绕得过去吗', '✓', '单一来源：全省只找它一家', HIT['pass0']),
            ('② 谁离不开谁', '?', '掏钱的是政府，按“微利”定价', HIT['q0']),
            ('③ 有没有分寸', '✓', '价格不高；分寸多由买方定', HIT['pass1']))
    scorecard_h(cv, t, 960, 400, rows, a, w=880, mx=330)
    od = ease(lin(t, HIT['down48'] - 0.4, HIT['down48'])) * a
    label(cv, '2025 年收入 −4.8%：教材教辅卖得少了，是原因之一', MX0, 700, 28, AMBER, od, 'sans_bold', anchor='l')
    source(cv, '新华文轩公告（2024-09 单一来源采购；2026-09 预估 13.11 亿元）；2025 年年报；西南证券', a)
    cred(cv, [kk] if kk else [], a)


def sc_nari(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    x9 = ease(lin(t, T('g9') - 0.6, T('g9') - 0.1))
    o1 = a * fo(x9)
    if o1 > 0.003:
        kk = lmedia(cv, t, T('g5') - 0.3, vpick('grid_v'), ('grid', 'grid2'), o1, edge=TEAL, sat=0.85, gain=0.95)
        big(cv, '国电南瑞', RX, 210, 60, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '电网的调度、控制、保护系统：电网的“神经系统”', RX, 290, 28, WHITE, o1 * reveal(t, 'g5', '神经系统'), 'sans_bold')
        rows = (('① 绕得过去吗', '✓', '出错可能大面积停电，换家风险高', HIT['pass2']),
                ('② 谁离不开谁', '?', '很大一块卖给国家电网（控股股东）', HIT['q1']),
                ('③ 有没有分寸', '✓', '每收入 100 元净赚约 12.5 元', HIT['pass3']))
        scorecard_h(cv, t, 960, 400, rows, a * o1, w=880, mx=330)
        om = ease(lin(t, HIT['margin'] - 0.4, HIT['margin'])) * o1
        label(cv, '2025 年：收入 662 亿元，净利润 83 亿元', MX0, 700, 30, GOLD, om, 'sans_black', anchor='l')
        source(cv, '国电南瑞 2025 年年报；日常关联交易公告（临 2026-018）；12.5% 为自算（82.79 ÷ 662.29）', o1)
        cred(cv, [kk] if kk else [], o1)
    o2 = a * fi(x9)
    if o2 <= 0.003: return
    big(cv, '体检结果', W / 2, 200, 64, a=o2, grad=GOLDG, glow=0.4)
    for i, n in enumerate(('新华文轩', '国电南瑞')):
        x = 560 + i * 800
        label(cv, n, x - 160, 340, 42, WHITE, o2, 'sans_black', anchor='l')
        for j, m in enumerate('✓ ? ✓'.split()): check(cv, x + 100 + j * 90, 340, m, o2, 40)
    label(cv, '两家都站在不容易绕开的位置上', W / 2, 480, 40, WHITE, reveal(t, 'g9', '不容易绕开的位置') * o2, 'sans_black')
    label(cv, '可买单的一头都很集中', W / 2, 560, 40, AMBER, reveal(t, 'g9', '买单的一头都很集中') * o2, 'sans_black')
    big(cv, '收多少，很大程度上不由自己定', W / 2, 690, 54, a=reveal(t, 'g9', '不由自己定') * o2, grad=GOLDG, glow=0.3)
    label(cv, '我们只陈述事实，判断留给你', W / 2, 800, 30, GREY, reveal(t, 'g9', '判断留给你') * o2, 'sans_med')


# ── 06 · 失守：苏伊士运河 ──
def sc_redsea(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x2 = ease(lin(t, T('f2') - 0.6, T('f2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '必经之路，也会失守', W / 2, 220, 64, a=o1, grad=REDG, glow=0.4)
        for i, (n, d) in enumerate((('账算反了', '走你这条路变贵了，或者绕路变便宜了'), ('规则把路拆开了', '发规则的人，让别人也能走'))):
            s_, o = pop(t, HIT['fail%d' % (i + 1)] - 0.3, 0.5); x0 = 110 + i * 860
            card(cv, x0, 360, x0 + 830, 640, mix(RED, INK, 0.88), 0.92 * o * o1, RED, glow=0.4)
            label(cv, '①②'[i] + ' ' + n, x0 + 415, 450, 44, WHITE, o * o1, 'sans_black')
            label(cv, d, x0 + 415, 550, 30, (1.0, 0.70, 0.62), o * o1, 'sans_bold')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kr = ease(lin(t, HIT['attack'] - 0.3, HIT['attack'] + 0.6)); kc = ease(lin(t, HIT['reroute'] - 0.8, HIT['reroute'] + 0.6))
    kx = ease(lin(t, HIT['reroute'] - 1.2, HIT['reroute'] - 0.4)) if (has('cape') or has('cape2')) else 0.0
    kk = lmedia(cv, t, T('f2') - 0.3, vpick('redsea_v'), ('redsea', 'suez1', 'suez3', 'suez2'), o2 * (1 - kx), edge=RED, sat=0.8, gain=0.9)
    if kx > 0.003:
        k2 = lmedia(cv, t, HIT['reroute'] - 1.2, None, ('cape', 'cape2'), o2 * kx, edge=GREY, sat=0.85, gain=0.95)
        if kx > 0.5: kk = k2
    RB = (980, 190, 600, 400)
    world(cv, RB, o2, 1.0, kc, kr, t, 1 - kc, kc)
    label(cv, '红海', *mp(RB, (0.68, 0.46)), 22, RED, o2 * kr, 'sans_bold')
    label(cv, '绕好望角', *mp(RB, (0.27, 1.06)), 24, GREY, o2 * kc, 'sans_bold')
    kh = ease(lin(t, HIT['half'] - 0.5, HIT['half'] + 0.2))
    if kh > 0.003:
        for i, (yr, v, c) in enumerate((('2023', 102.5, GOLD), ('2024', 40, RED))):
            x0 = 1660 + i * 100; hh = 220 * v / 102.5 * (1.0 if i == 0 else ease(lin(t, HIT['rev40'] - 0.6, HIT['rev40'] + 0.2)))
            L = layer(); rect(L, x0, 560 - hh, x0 + 70, 560, r=6); fill(cv, L, c, 0.9 * o2 * kh)
            label(cv, yr, x0 + 35, 592, 22, GREY, o2 * kh, 'sans_bold')
    s_, oh = pop(t, HIT['half'] - 0.3, 0.5)
    label(cv, '2024 年：过运河的船少了一半', 1300, 700, 32, WHITE, oh * o2, 'sans_black')
    s_, o4 = pop(t, HIT['rev40'] - 0.3, 0.5)
    label(cv, '收入：102 亿 → 约 40 亿美元', 1300, 760, 32, RED, o4 * o2, 'sans_black')
    on_ = ease(lin(t, HIT['notback'] - 0.5, HIT['notback'])) * o2
    label(cv, '后来船开始回来，到 2026 年仍低于危机前', 1300, 830, 26, GREY, on_, 'sans_bold')
    source(cv, '苏伊士运河管理局（日历年，经 AFP、Middle East Eye）；Ahram Online、Kuehne+Nagel（2026）；地图为示意', o2)
    cred(cv, [kk] if kk else [], o2)


# ── 06 · 失守：规则拆路 ──
def sc_rules(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f4') - 0.3, T('f4') + 0.4))
    label(cv, '规则拆路：看苹果', W / 2, 170, 42, WHITE, a, 'sans_black')
    RK = (('eu', 'eu2'), ('jp', 'jp2'), ('us', 'us2'), ('cn', 'cn2')); used = []
    for i, (n, d0, d1) in enumerate(REGS):
        s_, o = pop(t, HIT['reg%d' % i] - 0.3, 0.5); x0 = 90 + (i % 2) * 890; y = 330 + (i // 2) * 220
        k_ = thumb(cv, RK[i], x0, y - 90, x0 + 250, y + 90, o * a, edge=SKY)
        if k_ and o > 0.5: used.append(k_)
        cx0 = x0 + 270 if k_ else x0
        card(cv, cx0, y - 90, x0 + 850, y + 90, mix(SKY, INK, 0.88), 0.92 * o * a, SKY, glow=0.3)
        label(cv, n, cx0 + 36, y - 30, 36, SKY, o * a, 'sans_black', anchor='l')
        label(cv, d0, cx0 + 130, y - 30, 26, GREY, o * a, 'sans_bold', anchor='l')
        label(cv, d1, cx0 + 36, y + 30, 26, WHITE, o * a, 'sans_bold', anchor='l')
    oc = reveal(t, 'f5', '根据与监管部门的沟通') * a
    label(cv, '苹果：“根据与中国监管部门的沟通”', W / 2, 770, 28, GREY, oc, 'sans_bold')
    s_, on_ = pop(t, HIT['notall'] - 0.4, 0.5)
    big(cv, '收多少，已经不全由守路的人说了算', W / 2, 860, 48, a=on_ * a, grad=GOLDG, glow=0.4)
    source(cv, '欧盟《数字市场法》；Apple Newsroom（2025-12-17）；美国第九巡回法院（2025-12-11）；Apple 开发者新闻（2026-03-13）', a)
    cred(cv, used, a)


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '中间位置验证清单', W / 2, 190, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个问题 + 一个风险', W / 2, 270, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); x0 = 90 + (i % 2) * 885; y = 420 + (i // 2) * 250
        card(cv, x0, y - 100, x0 + 855, y + 100, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x0 + 60, y - 40, 44, c, o, 'oswald')
        label(cv, n, x0 + 120, y - 40, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 26), x0 + 60, y + 25, 26, o, 'sans_med', WHITE, 1.3)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '中间商的钱，凭什么收？', W / 2, 180, 44, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        rows = (('4S 店：铺遍了全国', '车企能自己卖，买车的人随时能换一家', DEAL, '铺遍了全国', ('dealer', 'dealer2')),
                ('App Store：只有一家', '在中国大陆，想装进 iPhone，谁也绕不开它', SKY, 'App Store只有一家', ('phone', 'phone2')))
        for i, (n, d, col, w_, ks) in enumerate(rows):
            x0 = 110 + i * 860; o = reveal(t, 'z1', w_) * o1
            card(cv, x0, 260, x0 + 830, 720, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
            thumb(cv, ks, x0 + 24, 284, x0 + 806, 520, o, edge=col)
            label(cv, n, x0 + 415, 590, 42, WHITE, o, 'sans_black')
            label(cv, d, x0 + 415, 665, 30, col, o, 'sans_black')
    o2 = fi(x2)
    if o2 <= 0.003: return
    big(cv, '渠道铺得再广，别人能绕开，钱就留不住', W / 2, 300, 48, a=o2 * reveal(t, 'z2', '渠道铺得再广'), color=WHITE, glow=0.2)
    for i, (n, w_) in enumerate((('绕不过去', '绕不过去'), ('两头都离不开你', '两头都离不开你'), ('收得又让人不想绕路', '收得又让人不想绕路'))):
        chip(cv, n, W / 2 - 520 + i * 520, 450, reveal(t, 'z2', w_) * o2, QCOL[i], 36)
    big(cv, FINAL_LINE, W / 2, 680, 72, a=reveal(t, 'z2', '守住所有人的必经之路') * o2, grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))


CLIPS = V.CLIPS
load_clips = V.load_clips


SC = [
    (0.0, T('o4') - 0.3, sc_dealer), (T('o4') - 0.3, T('o5') - 0.3, sc_app), (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p3') - 0.3, sc_chain), (T('p3') - 0.3, T('p5') - 0.3, sc_twoways),
    (T('p5') - 0.3, T('a1') - 0.3, sc_wide), (T('a1') - 0.3, T('a4') - 0.3, sc_suez), (T('a4') - 0.3, T('b1') - 0.3, sc_agent),
    (T('b1') - 0.3, T('b4') - 0.3, sc_hour), (T('b4') - 0.3, T('c1') - 0.3, sc_dealer2), (T('c1') - 0.3, T('c3') - 0.3, sc_toll),
    (T('c3') - 0.3, T('g1') - 0.3, sc_android), (T('g1') - 0.3, T('g5') - 0.3, sc_wenxuan), (T('g5') - 0.3, T('f1') - 0.3, sc_nari),
    (T('f1') - 0.3, T('f4') - 0.3, sc_redsea), (T('f4') - 0.3, T('k1') - 0.3, sc_rules),
    (T('k1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]


def subtitle(cv, t):
    for t0, t1, s in SUBS:
        if t0 - 0.04 <= t <= t1:
            a = ease(lin(t, t0 - 0.04, t0 + 0.1)) * (1 - ease(lin(t, t1 - 0.1, t1)))
            n = sum(0.55 if ch.isdigit() or ch in '.%' else 1 for ch in s)
            size = 50 if n <= 24 else int(50 * 24 / n)
            w = text_w(s, 'sans_bold', size) + 70
            L = layer(); rect(L, W / 2 - w / 2, SUB_Y - 44, W / 2 + w / 2, SUB_Y + 44, r=14); fill(cv, L, (0, 0, 0), 0.42 * a)
            text(cv, s, W / 2, SUB_Y, 'sans_bold', size, WHITE, alpha=a, shadow=0.5)


def render(fi):
    t = fi / FPS; cv = np.zeros((H, W, 3), np.float32)
    act = []
    for s0, s1, fn in SC:
        xf0 = V.XF_END if s0 == HIT['logo'] else V.XF; xf1 = V.XF_END if s1 == HIT['logo'] else V.XF
        lead = 0 if s0 in V.HARD else xf0 / 2; tail = 0 if s1 in V.HARD else xf1 / 2
        if s0 - lead <= t < s1 + tail:
            w = 1.0
            if t < s0 + lead and lead: w = min(w, ease((t - (s0 - lead)) / (2 * lead)))
            if t > s1 - tail and tail: w = min(w, 1 - ease((t - (s1 - tail)) / (2 * tail)))
            act.append((w, fn))
    tot = sum(w for w, _ in act) or 1
    for w, fn in act:
        _e.CUR_W = w / tot if len(act) > 1 else w
        if _e.REC is not None: _e.SCENE_START = [len(_e.REC), len(_e.TXT_INK)]
        tmp = np.zeros_like(cv); fn(tmp, t); cv += tmp * _e.CUR_W
    _e.CUR_W = 1.0
    V.chapter_tag(cv, t)
    finish(cv, fi)
    subtitle(cv, t)
    if t < HIT['logo'] - 0.2: HUD.draw(cv, t)
    if t < 0.35: cv *= ease(t / 0.35)
    return cv


if __name__ == '__main__':
    mode = sys.argv[2]; load_clips()
    if mode == 'still':
        for x in sys.argv[3:]:
            t = float(x)
            try: cv2.imwrite(os.path.join(WORK, 'hstill_%06.2f.png' % t), to8(render(int(round(t * FPS))))[..., ::-1]); print('still', t)
            except Exception as e: print('ERR', t, repr(e), flush=True)
    elif mode == 'chunk':
        f0, f1, out = int(sys.argv[3]), min(int(sys.argv[4]), NF), sys.argv[5]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fr in range(f0, f1):
            p.stdin.write(to8(render(fr)).tobytes())
            if (fr - f0) % 150 == 0: print("chunk", f0, fr, flush=True)
        p.stdin.close(); p.wait()
    elif mode == 'nf': print(NF)
    elif mode == 'audit':
        t0, t1, step, out = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]; res = []
        for t in np.arange(t0, t1, step):
            _e.REC = []; _e.GMASK = np.zeros((H, W), np.float32); _e.TXT_INK = []
            render(int(round(t * FPS)))
            hits = []
            for s_, x0, y0, m, a in _e.TXT_INK:
                h, w = m.shape; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
                if xb <= xa or yb <= ya: continue
                mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; g = _e.GMASK[ya:yb, xa:xb] > 0.3
                n = int((mm & g).sum()); tot = int(mm.sum())
                if a >= 0.35 and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
