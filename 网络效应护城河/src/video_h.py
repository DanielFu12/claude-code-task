"""《为什么人越多，产品反而越有价值？｜网络效应》横版分镜（1920×1080 · 30fps）。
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


def prem_nav_h(cv, active, a, y=190, done=()):
    for i, (n, _) in enumerate(PREMS):
        x = W / 2 - 400 + i * 400; on = i == active; ok = i in done; c = PCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 170, y - 32, x + 170, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 32 if on else 28, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def pct_bar_h(cv, y, name, v, col, a, k=1.0, x0=1080, x1=1640, lo=-6, hi=6, lx=960, rx=1830):
    xm = x0 + (x1 - x0) * (-lo) / (hi - lo)
    label(cv, name, lx, y, 36, WHITE, a, 'sans_black', anchor='l')
    L = layer(); line(L, (xm, y - 34), (xm, y + 34), 2); stroke_layer(cv, L, GREY, 0.6 * a)
    vv = v * k; xe = xm + (x1 - x0) * vv / (hi - lo)
    if abs(xe - xm) > 2:
        L = layer(); rect(L, min(xm, xe), y - 22, max(xm, xe), y + 22, r=8); fill(cv, L, col, 0.95 * a)
    label(cv, '%+.1f%%' % v if abs(v) > 0.05 else '持平', rx, y, 38, col, a * ease(k), 'oswald' if abs(v) > 0.05 else 'sans_black', anchor='r')


def scorecard_h(cv, t, x0, y0, rows, a, w=1100, mx=330):
    card(cv, x0, y0, x0 + w, y0 + 50 + 96 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 74 + i * 96; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 40, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 52, y, 28, GREY, o, 'sans_med', anchor='l')


# ═══════════════════════ 引子 · 两样上亿人在用的东西 ═══════════════════════
def sc_intro(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    label(cv, '2017 年', W / 2, 200, 38, GREY, a, 'sans_bold')
    big(cv, '两样东西，都有上亿人在用', W / 2, 280, 56, a=a, color=WHITE, glow=0.2)
    for i, (n, key, num, unit, note_, col, hk) in enumerate((
            ('共享单车', '共享单车', '2.21', '亿', '用户（行业）', BIKE, 'bike_users'),
            ('微信', '微信', '≈10', '亿', '每月在用', WXG, 'wx_users'))):
        x0 = 140 + i * 860; o = ease(lin(t, WT('o1', key) - 0.3, WT('o1', key) + 0.3)) * a
        if i == 0: pic(cv, 'bikes3', x0, 380, x0 + 420, 760, o, 1.0, edge=BIKE, sat=0.85, gain=0.85)
        else:
            card(cv, x0, 380, x0 + 420, 760, (0.07, 0.09, 0.08), 0.9 * o, WXG, glow=0.3)
            web(cv, x0 + 210, 570, 180, 160, int(10 + 70 * ease(lin(t, WT('o1', '微信'), HIT['wx_users'] + 0.5))), o)
        xs = x0 + 610
        label(cv, n, xs, 440, 46, col, o, 'sans_black')
        s, on = pop(t, HIT[hk] - 0.4, 0.5)
        stat(cv, xs, 580, num, unit, on * o, col=col, size=100, usize=46)
        label(cv, note_, xs, 680, 28, GREY, on * o, 'sans_med')
    source(cv, 'CNNIC 第 41 次报告（2017 年 12 月，共享单车用户规模）；腾讯 2017 年四季度业绩（微信月活 9.886 亿）', a)
    cred(cv, ['bikes3'], a)


# ═══════════════════════ 引子 · 共享单车 ═══════════════════════
def sc_bikes(cv, t):
    bg(cv, t, (0.07, 0.06, 0.05))
    a = ease(lin(t, T('o2') - 0.3, T('o2') + 0.4))
    pic(cv, 'bikes2', LX0, PY0, LX1, PY1, a, 1.0 + 0.06 * ease(lin(t, T('o2'), T('o4'))), cy=0.45, edge=BIKE, sat=0.85, gain=0.85)
    x3 = ease(lin(t, T('o3') - 0.8, T('o3') - 0.3))
    o2 = a * fo(x3)
    if o2 > 0.003:
        big(cv, '多一个骑车的人，', RX, 300, 58, a=o2, color=WHITE, glow=0.2)
        big(cv, '别人并不会骑得更方便', RX, 390, 58, a=o2, color=BIKE, glow=0.3)
        for i, (n, key) in enumerate((('一辆一辆地买车', '买车'), ('一趟一趟地搬车', '搬车'))):
            chip(cv, n, RX, 540 + i * 110, ease(lin(t, WT('o2', key) - 0.3, WT('o2', key) + 0.2)) * o2, BIKE, 34)
    o3 = a * fi(x3)
    if o3 > 0.003:
        s, om = pop(t, HIT['mobike'] - 0.4, 0.5)
        chip(cv, '2018 · 美团 27 亿美元买下摩拜', RX, 240, om * o3, GOLD, 34)
        s, ol = pop(t, HIT['loss'] - 0.4, 0.5)
        stat(cv, RX, 400, '−45.5', '亿元', ol * o3, col=RED, size=120, usize=50, grad=REDG)
        label(cv, '并表后九个月，摩拜贡献的亏损', RX, 500, 30, WHITE, ol * o3, 'sans_bold')
        s, oo = pop(t, HIT['ofo'] - 0.6, 0.5)
        v = 11190000 * ease(lin(t, HIT['ofo'] - 0.6, HIT['ofo'] + 1.6))
        label(cv, counter(v), RX, 660, 90, GOLD_HI, oo * o3, 'oswald')
        label(cv, '同年年底 · 排队等着退 ofo 押金的人', RX, 760, 30, WHITE, oo * o3, 'sans_bold')
        source(cv, '美团 2018 年年报（自 2018-04-04 并表）；澎湃、浙江在线（2018-12）', o3)
    cred(cv, ['bikes2'], a)


# ═══════════════════════ 引子 · 微信 ═══════════════════════
def sc_wechat(cv, t):
    bg(cv, t, (0.05, 0.07, 0.06))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    k = ease(lin(t, T('o4'), WT('o4', '大多数人')))
    web(cv, 520, 480, 400, 300, int(8 + 82 * k), a)
    chip(cv, '你', 520, 480 + 52, a, GOLD_HI, 26)
    big(cv, '微信', RX, 230, 84, a=a, color=WXG, glow=0.4)
    label(cv, '你认识的人每多一个在用，', RX, 330, 32, WHITE, a, 'sans_bold')
    label(cv, '你能找到的人就多一个', RX, 380, 32, WHITE, a, 'sans_bold')
    for i, n in enumerate(('家人', '同事', '客户')):
        chip(cv, n, RX - 260 + i * 260, 480, ease(lin(t, WT('o4', n) - 0.2, WT('o4', n) + 0.3)) * a, WXG, 32)
    for i, (yr, v, ts) in enumerate((('2017 年底', 9.886, T('o4')), ('2026 年 9 月', 14.49, HIT['wx_now'] - 0.2))):
        yy = 620 + i * 90; kk = ease(lin(t, ts - 0.2, ts + 0.6))
        label(cv, yr, 1010, yy, 28, GREY, a, 'sans_bold', anchor='l')
        bar(cv, 1210, yy, 1640, v / 15 * kk, WXG if i else mix(WXG, GREY, 0.5), a, 34)
        label(cv, '%.2f 亿' % v if i else '9.89 亿', 1840, yy, 34, WXG, a * kk, 'sans_black', anchor='r')
    source(cv, '腾讯 2017 年四季度、2026 年三季度业绩：微信及 WeChat 合并月活', a)


# ═══════════════════════ 引子 · 对照 ═══════════════════════
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    for i, (n, d, col, ts) in enumerate((('共享单车', '人越多，越要往里砸钱', BIKE, WT('o5', '越要往里')),
                                           ('微信', '人越多，越离不开', WXG, HIT['contrast']))):
        x0 = 120 + i * 860; o = ease(lin(t, ts - 0.5, ts + 0.1)) * a
        card(cv, x0, 200, x0 + 820, 740, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, x0 + 410, 270, 48, col, o, 'sans_black')
        label(cv, d, x0 + 410, 350, 38, WHITE, o, 'sans_bold')
        axes(cv, x0 + 90, 430, x0 + 730, 680, o, '人数', '成本' if i == 0 else '价值')
        curve(cv, x0 + 90, 440, x0 + 710, 672, (lambda u: u) if i == 0 else (lambda u: u ** 1.8), ease(lin(t, ts - 0.2, ts + 1.2)), col, o)
    o6 = ease(lin(t, T('o6') - 0.2, T('o6') + 0.3))
    big(cv, '差别在哪？', W / 2, 850, 60, a=o6, grad=GOLDG, glow=0.5)


# ═══════════════════════ 片名 ═══════════════════════
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.34)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 700 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    k = ease(lin(u, 0.0, 1.0))
    L = layer(); rect(L, W / 2 - 720, CY - 300, W / 2 + 720, CY + 330, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '为什么人越多，产品反而越有价值？', W / 2, CY - 120, 76, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '网络效应', W / 2, CY + 60, 78, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.25)
    label(cv, 'NETWORK EFFECTS', W / 2, CY + 160, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 06 期', W / 2, CY + 220, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════ 01 · 一部电话 ═══════════════════════
def sc_phone(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    xB = ease(lin(t, T('p4') - 0.8, T('p4') - 0.3))
    if xB < 0.999:
        oA = a * fo(xB)
        n = 1; kk = 1.0
        for key, m in (('two', 2), ('ten', 10), ('hundred', 100)):
            if t >= HIT[key] - 0.15: n = m; kk = ease(lin(t, HIT[key] - 0.15, HIT[key] + (0.4 if m < 50 else 1.4)))
        phone_net(cv, n, 560, 500, 320, oA, kk)
        lines = n * (n - 1) // 2
        big(cv, '%d 部电话' % n, RX, 280, 64, a=oA, color=WHITE, glow=0.2)
        stat(cv, RX, 440, '{:,}'.format(int(round(lines * kk))), '条线', oA, col=GOLD, size=110, usize=48)
        if n == 1: label(cv, '一点用都没有：找不到人可以打', RX, 600, 36, GREY, oA * ease(lin(t, HIT['one'] - 0.4, HIT['one'] + 0.2)), 'sans_bold')
        o3 = ease(lin(t, T('p3') - 0.2, T('p3') + 0.3)) * oA
        label(cv, '电话的价值，不在听筒里，', RX, 640, 40, GOLD_HI, o3, 'sans_black')
        label(cv, '在另一头的人', RX, 710, 40, GOLD_HI, o3, 'sans_black')
        source(cv, '两两相连的线数 = n(n−1)/2', oA * ease(lin(t, HIT['two'], HIT['two'] + 0.5)))
        if xB <= 0.001: return
    oB = a * fi(xB) * (1 - ease(lin(t, T('p7') - 0.8, T('p7') - 0.3)))
    if oB > 0.003:
        label(cv, '网络效应的第一性原理', W / 2, 190, 32, GREY, oB, 'sans_bold')
        big(cv, '你得到的价值', W / 2 - 560, 300, 56, a=oB, color=WHITE, glow=0.2)
        label(cv, '=', W / 2 - 330, 300, 56, WHITE, oB, 'sans_black')
        card(cv, 720, 240, 1150, 360, mix(BLUE, INK, 0.85), 0.92 * oB, BLUE, glow=0.3)
        label(cv, '产品本身', 935, 300, 42, BLUE, oB, 'sans_black')
        label(cv, '+', 1200, 300, 56, WHITE, oB, 'sans_black')
        card(cv, 1250, 240, 1680, 360, mix(GOLD, INK, 0.85), 0.92 * oB, GOLD, glow=0.5)
        label(cv, '另一头的人', 1465, 300, 42, GOLD, oB, 'sans_black')
        o5 = ease(lin(t, T('p5') - 0.2, T('p5') + 0.3)) * oB
        for i, (n, f1, ts) in enumerate((('单车 · 手电筒', 0.92, T('p5')), ('电话 · 微信', 0.08, WT('p5', '电话')))):
            yy = 450 + i * 100; oo = ease(lin(t, ts - 0.2, ts + 0.4)) * o5
            label(cv, n, 420, yy, 34, WHITE, oo, 'sans_black', anchor='l')
            L = layer(); rect(L, 720, yy - 26, 720 + 960 * f1, yy + 26, r=8); fill(cv, L, BLUE, 0.95 * oo)
            L = layer(); rect(L, 720 + 960 * f1 + 4, yy - 26, 1680, yy + 26, r=8); fill(cv, L, GOLD, 0.95 * oo)
        ok_ = ease(lin(t, WT('p5', '网络效应') - 0.3, WT('p5', '网络效应') + 0.3)) * oB
        label(cv, '网络效应：多来一个人，里面的人得到的就多一点', W / 2, 660, 34, GOLD_HI, ok_, 'sans_bold')
        s, o6 = pop(t, HIT['not_users'] - 0.4, 0.5)
        big(cv, '用户多 ≠ 网络效应', W / 2 - 300, 790, 62, a=o6 * oB, grad=GOLDG, glow=0.5)
        label(cv, '新来的人对老用户有用，这才是网络效应', W / 2 + 420, 790, 34, WHITE, o6 * oB * ease(lin(t, WT('p6', '新来的人') - 0.3, WT('p6', '新来的人') + 0.2)), 'sans_bold')
        source(cv, '对应经济学里的“独立价值 + 网络价值”（Katz & Shapiro, 1985）；公式与三个前提为本片的归纳', oB)
    oC = a * ease(lin(t, T('p7') - 0.25, T('p7') + 0.1))
    if oC <= 0.003: return
    label(cv, '网络效应成为护城河的三个前提', W / 2, 200, 40, WHITE, oC, 'sans_black')
    for i, (n, d) in enumerate(PREMS):
        s, o = pop(t, HIT['prem%d' % i] - 0.3, 0.5); x = W / 2 - 600 + i * 600; c = PCOL[i]
        card(cv, x - 270, 290, x + 270, 640, mix(c, INK, 0.85), 0.92 * o * oC, c, glow=0.5)
        label(cv, '①②③'[i], x, 380, 60, c, o * oC, 'sans_black')
        label(cv, n, x, 480, 46, c, o * oC, 'sans_black')
        label(cv, d, x, 560, 28, WHITE, o * oC, 'sans_med')
    o8 = ease(lin(t, T('p8') - 0.2, T('p8') + 0.3)) * oC
    label(cv, '只是用户多：一个都保证不了', W / 2, 770, 42, GOLD_HI, o8, 'sans_black')


# ═══════════════════════ 02 · 平方，还是没那么多？ ═══════════════════════
CHH = (1060, 300, 1800, 800)


def sc_metcalfe(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('q1') - 0.3, T('q1') + 0.4))
    x2 = ease(lin(t, T('q2') - 0.8, T('q2') - 0.3)); x3 = ease(lin(t, T('q3') - 0.8, T('q3') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        pic(cv, 'metcalfe', 90, 200, 400, 560, o1, 1.0, cy=0.35, edge=GOLD, sat=0.8, gain=0.9)
        xt = 440 if has('metcalfe') else 120
        label(cv, '梅特卡夫定律', xt, 240, 50, GOLD, o1, 'serif_black', anchor='l')
        label(cv, '罗伯特·梅特卡夫', xt, 330, 34, WHITE, o1, 'sans_bold', anchor='l')
        label(cv, '以太网的发明人之一', xt, 385, 28, GREY, o1, 'sans_med', anchor='l')
        s, o = pop(t, HIT['metcalfe'] - 0.4, 0.5)
        label(cv, '网络的价值 ∝ 用户数²', xt, 480, 40, GOLD_HI, o * o1, 'sans_black', anchor='l')
        s, o4 = pop(t, HIT['four'] - 0.4, 0.5)
        chip(cv, '用户 ×2 → 价值 ×4', xt + 170, 580, o4 * o1, GOLD, 32)
        source(cv, '约 1980 年为推销以太网所作；“定律”一名来自 George Gilder（Forbes ASAP, 1993）', o1)
        cred(cv, ['metcalfe'], o1)
    o2 = a * fi(x2) * fo(x3)
    if o2 > 0.003:
        card(cv, 90, 200, 960, 420, (0.08, 0.08, 0.10), 0.92 * o2, TEAL, glow=0.3)
        label(cv, '2006 · IEEE Spectrum', 130, 250, 26, TEAL, o2, 'sans_bold', anchor='l')
        label(cv, '《梅特卡夫定律是错的》', 130, 320, 48, WHITE, o2, 'serif_black', anchor='l')
        label(cv, 'Briscoe · Odlyzko（数学家）· Tilly', 130, 380, 26, GREY, o2, 'sans_med', anchor='l')
        of = ease(lin(t, HIT['family'] - 0.3, HIT['family'] + 0.3)) * o2
        ox = ease(lin(t, WT('q2', '陌生人') - 0.3, WT('q2', '陌生人') + 0.3)) * o2
        for i, (n, w_, oo) in enumerate((('你 — 家人', 12, of), ('你 — 陌生人', 2, ox))):
            yy = 520 + i * 100
            label(cv, n, 120, yy, 34, WHITE, oo, 'sans_black', anchor='l')
            L = layer(); line(L, (440, yy), (940, yy), w_); stroke_layer(cv, L, GOLD, oo, glow=0.6)
        source(cv, 'Briscoe, Odlyzko, Tilly,《Metcalfe’s Law is Wrong》, IEEE Spectrum, 2006-07：价值约按 n·log n 增长；举例为本片的说明', o2)
    oc = a * fo(x3)
    if oc > 0.003:
        axes(cv, *CHH, oc)
        curve(cv, CHH[0], CHH[1], CHH[2] - 20, CHH[3] - 10, lambda u: u * u, ease(lin(t, HIT['metcalfe'] - 0.2, HIT['metcalfe'] + 1.4)), GOLD, oc)
        label(cv, 'n²', CHH[2] + 4, CHH[1] + 10, 34, GOLD, oc * ease(lin(t, HIT['metcalfe'] + 0.8, HIT['metcalfe'] + 1.4)), 'oswald')
        ks = ease(lin(t, HIT['slower'] - 1.2, HIT['slower'] + 0.4))
        curve(cv, CHH[0], CHH[1], CHH[2] - 20, CHH[3] - 10, lambda u: u * (1 + math.log(1 + 9 * u)) / (1 + math.log(10)) * 0.55, ks, TEAL, oc * fi(x2))
        label(cv, 'n·log n', CHH[2] + 4, CHH[3] - 330, 28, TEAL, oc * fi(x2) * ease(lin(t, HIT['slower'], HIT['slower'] + 0.4)), 'oswald')
    o3 = a * fi(x3)
    if o3 > 0.003:
        big(cv, '两边并不矛盾', W / 2, 230, 60, a=o3, color=WHITE, glow=0.2)
        label(cv, '人多，确实能让网络更值钱', 560, 400, 38, WHITE, o3, 'sans_bold')
        s, o = pop(t, HIT['reconcile'] - 0.4, 0.5)
        big(cv, '值钱的，是你在乎的那些线', 560, 520, 56, a=o * o3, grad=GOLDG, glow=0.5)
        web(cv, 1440, 480, 320, 200, 40, o3 * 0.9, GOLD)
        o4 = ease(lin(t, WT('q3', '所以') - 0.3, WT('q3', '所以') + 0.3)) * o3
        label(cv, '看一张网：不只看有多少人，要看人和人之间有没有往来', W / 2, 800, 34, GOLD_HI, o4, 'sans_bold')


# ═══════════════════════ 03 · 前提一：互相有用 ═══════════════════════
def sc_mutual(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    prem_nav_h(cv, 0, a)
    x3 = ease(lin(t, T('a3') - 0.8, T('a3') - 0.3)); x5 = ease(lin(t, T('a5') - 0.8, T('a5') - 0.3))
    o1 = a * fo(x3)
    if o1 > 0.003:
        big(cv, 'Visa 和万事达：刷卡这张网，有两头', W / 2, 300, 52, a=o1, grad=GOLDG, glow=0.4)
        ol = ease(lin(t, WT('a2', '拿卡的人') - 0.3, WT('a2', '拿卡的人') + 0.3)) * o1
        orr = ease(lin(t, WT('a2', '收卡的商户') - 0.3, WT('a2', '收卡的商户') + 0.3)) * o1
        label(cv, '拿卡的人', 460, 400, 40, GOLD, ol, 'sans_black')
        dots(cv, 290, 470, 8, 5, 48, 40, ol, on=GOLD)
        label(cv, '收卡的商户', 1460, 400, 40, TEAL, orr, 'sans_black')
        dots(cv, 1290, 470, 8, 5, 48, 40, orr, on=TEAL)
        oa = ease(lin(t, WT('a2', '商户越要') - 0.3, WT('a2', '商户越要') + 0.3)) * o1
        ob = ease(lin(t, WT('a2', '这张卡越好用') - 0.6, WT('a2', '这张卡越好用'))) * o1
        L = layer(); arrow(L, (760, 520), (1160, 520), 5, 20); stroke_layer(cv, L, GOLD, oa, glow=0.8)
        L = layer(); arrow(L, (1160, 620), (760, 620), 5, 20); stroke_layer(cv, L, TEAL, ob, glow=0.8)
        s, o2 = pop(t, HIT['two_sided'] - 0.4, 0.5)
        label(cv, '两头的人互不认识，却在互相拉动', W / 2, 800, 40, GOLD_HI, o2 * o1, 'sans_black')
    o3 = a * fi(x3) * fo(x5)
    if o3 > 0.003:
        label(cv, 'Visa · 2026 财年', 520, 290, 40, WHITE, o3, 'serif_black')
        s, ov = pop(t, HIT['visa'] - 0.4, 0.5)
        kv(cv, '支付凭证', ('52', '亿张卡'), 430, ov * o3, col=GOLD, vsize=72, x=300)
        s, om = pop(t, WT('a3', '两亿多个') - 0.4, 0.5)
        kv(cv, '可以刷的商户网点', ('2', '亿多个'), 430, om * o3, col=TEAL, vsize=72, x=740)
        s, oi = pop(t, WT('a3', '净收入') - 0.3, 0.5)
        kv(cv, '净收入', ('459', '亿美元'), 620, oi * o3, col=WHITE, vsize=66, x=300)
        s, on = pop(t, WT('a3', '净利润') - 0.3, 0.5)
        kv(cv, '净利润（GAAP）', ('235', '亿美元'), 620, on * o3, col=WHITE, vsize=66, x=740)
        s, og = pop(t, HIT['margin'] - 0.5, 0.5)
        label(cv, '每收 100 美元，净赚 51 美元', 520, 790, 42, GOLD_HI, og * o3, 'sans_black')
        o4 = ease(lin(t, T('a4') - 0.2, T('a4') + 0.3)) * o3
        card(cv, 1060, 330, 1830, 760, (0.08, 0.08, 0.10), 0.92 * o4, RED, glow=0.3)
        label(cv, '新对手：两头都要从零开始', 1445, 420, 38, WHITE, o4, 'sans_black')
        oc = ease(lin(t, HIT['chicken'] - 0.6, HIT['chicken'] + 0.2)) * o4
        label(cv, '没有商户收 → 没人愿意办卡', 1445, 540, 34, GREY, o4, 'sans_bold')
        label(cv, '没人办卡 → 商户也不会收', 1445, 640, 34, GREY, oc, 'sans_bold')
        source(cv, 'Visa 2026 财年业绩（SEC 8-K，2026-10-27）及业绩会；235 ÷ 459 ≈ 51%（自算）', o3)
    o5 = a * fi(x5)
    if o5 > 0.003:
        pic(cv, 'bikes3', LX0, 270, LX1, 780, o5, 1.0, edge=BIKE, sat=0.8, gain=0.8)
        s, on = pop(t, HIT['nobody'] - 0.4, 0.5)
        label(cv, '另一头没有人，只有公司的车', RX, 320, 42, BIKE, on * o5, 'sans_black')
        o6 = ease(lin(t, T('a6') - 0.2, T('a6') + 0.3)) * o5
        axes(cv, 1000, 420, 1480, 680, o6, '用户数', '成本')
        curve(cv, 1000, 440, 1460, 670, lambda u: u, ease(lin(t, T('a6'), HIT['cost'] + 0.3)), RED, o6)
        for i, n in enumerate(('买车', '修车', '搬车')):
            chip(cv, n, 1680, 450 + i * 90, ease(lin(t, WT('a6', n) - 0.2, WT('a6', n) + 0.2)) * o6, BIKE, 30)
        s, oo = pop(t, HIT['is_net'] - 0.5, 0.5)
        label(cv, '人多，只是各用各的；互相有用，才是一张网', RX, 790, 36, GOLD_HI, oo * o5, 'sans_black')
        cred(cv, ['bikes3'], o5)


# ═══════════════════════ 04 · 前提二：圈子够密 ═══════════════════════
def sc_dense(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    prem_nav_h(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.8, T('b2') - 0.3)); x4 = ease(lin(t, T('b4') - 0.8, T('b4') - 0.3)); x6 = ease(lin(t, T('b6') - 0.8, T('b6') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        L = layer(); rr = np.random.default_rng(3)
        for x, y in zip(rr.uniform(120, 1000, 140), rr.uniform(300, 820, 140)): circle(L, (x, y), 6, fill=True)
        fill(cv, L, (0.36, 0.38, 0.42), 0.8 * o1)
        oc = o1 * ease(lin(t, WT('b1', '你在乎的人') - 0.3, WT('b1', '你在乎的人') + 0.3))
        L = layer(); circle(L, (560, 560), 150, 4); stroke_layer(cv, L, GOLD, oc, glow=1.0)
        for p in ring_pts(8, 560, 560, 95):
            L = layer(); circle(L, p, 12, fill=True); fill(cv, L, GOLD_HI, oc)
        label(cv, '你', 560, 560, 34, GOLD_HI, o1, 'sans_black')
        big(cv, '有用的，是你在乎的人', RX, 480, 56, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '不是网里一共有多少人', RX, 580, 36, WHITE, o1, 'sans_bold')
    o2 = a * fi(x2) * fo(x4)
    if o2 > 0.003:
        pic(cv, 'harvard', LX0, 270, LX1, 780, o2, 1.0, edge=GOLD, sat=0.85, gain=0.85)
        big(cv, 'Facebook · 2004', RX, 300, 54, a=o2, color=WHITE, glow=0.2)
        for i, (d, n, ts) in enumerate((('2004.2', '哈佛', HIT['harvard']), ('2004.3', '斯坦福 · 哥伦比亚 · 耶鲁', WT('b2', '斯坦福')),
                                         ('2004.5', '已到 32 所大学', HIT['schools']))):
            yy = 400 + i * 75; oo = ease(lin(t, ts - 0.3, ts + 0.3)) * o2
            label(cv, d, 1000, yy, 32, GOLD, oo, 'oswald', anchor='l')
            label(cv, n, 1180, yy, 32, WHITE, oo, 'sans_bold', anchor='l')
        s, oh = pop(t, HIT['half'] - 0.4, 0.5)
        chip(cv, '上线一个月：哈佛一半以上的本科生注册', RX, 670, oh * o2, GOLD, 30)
        ok_ = ease(lin(t, WT('b3', '先在') - 0.3, WT('b3', '先在') + 0.3)) * o2
        label(cv, '先在小圈子里做密，再一圈一圈往外扩', RX, 780, 32, GOLD_HI, ok_, 'sans_black')
        source(cv, '《哈佛深红报》2004；Harvard Magazine；2004 年 5 月已覆盖 32 所大学', o2)
        cred(cv, ['harvard'], o2)
    o4 = a * fi(x4) * fo(x6)
    if o4 > 0.003:
        s, od = pop(t, HIT['date'] - 0.4, 0.5)
        label(cv, '2019.1.15', 500, 300, 80, GOLD, od * o4, 'oswald')
        label(cv, '三款聊天软件同一天发布', 500, 390, 34, WHITE, od * o4, 'sans_bold')
        for i, (n, who) in enumerate(APPS):
            x = 230 + i * 270
            chip(cv, n, x, 490, o4 * od, GOLD if i == 0 else GREY, 30)
            label(cv, who, x, 555, 24, GREY, o4 * od, 'sans_med')
        s, oy = pop(t, HIT['douyin'] - 0.4, 0.5)
        label(cv, '多闪背后：抖音日活 2.5 亿', 500, 650, 36, GOLD_HI, oy * o4, 'sans_black')
        o5 = ease(lin(t, T('b5') - 0.2, T('b5') + 0.3)) * o4
        card(cv, 1000, 250, 1380, 700, (0.08, 0.08, 0.10), 0.92 * o5, GOLD, glow=0.2)
        label(cv, '多闪', 1190, 300, 30, GOLD, o5, 'sans_black')
        oe = ease(lin(t, HIT['empty'] - 0.6, HIT['empty'])) * o5
        label(cv, '另一头', 1190, 450, 30, GREY, oe, 'sans_med'); label(cv, '没有你要找的人', 1190, 500, 30, GREY, oe, 'sans_bold')
        card(cv, 1440, 250, 1820, 700, (0.07, 0.09, 0.08), 0.92 * o5, WXG, glow=0.4)
        label(cv, '微信', 1630, 300, 30, WXG, o5, 'sans_black')
        for i, n in enumerate(('家人', '同事', '客户')):
            chip(cv, n, 1630, 410 + i * 85, ease(lin(t, WT('b5', n) - 0.2, WT('b5', n) + 0.2)) * o5, WXG, 26)
        o11 = ease(lin(t, WT('b5', '同一年') - 0.3, WT('b5', '同一年') + 0.3)) * o4
        label(cv, '2019.11：多闪改成专给抖音好友聊天的应用', 1410, 790, 30, WHITE, o11, 'sans_bold')
        source(cv, '每日经济新闻、新京报（2019-01-15）；36 氪', o4)
    o6 = a * fi(x6)
    if o6 > 0.003:
        big(cv, '人多 ≠ 密', 560, 450, 96, a=o6, grad=GOLDG, glow=0.6)
        s, o = pop(t, HIT['dense'] - 0.4, 0.5)
        label(cv, '网络的价值，是一个圈子一个圈子算的', 560, 620, 38, WHITE, o * o6, 'sans_black')
        for i, (cx, cy) in enumerate(((1200, 420), (1560, 470), (1380, 700))):
            L = layer(); circle(L, (cx, cy), 120, 3); stroke_layer(cv, L, PCOL[1], 0.8 * o * o6, glow=0.6)
            for p in ring_pts(7, cx, cy, 75, 20 * i):
                L = layer(); circle(L, p, 10, fill=True); fill(cv, L, mix(PCOL[1], WHITE, 0.3), o * o6)


# ═══════════════════════ 05 · 前提三：很难两头用 ═══════════════════════
def sc_multi(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    prem_nav_h(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.8, T('c4') - 0.3)); x7 = ease(lin(t, T('c7') - 0.8, T('c7') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        out = ease(lin(t, WT('c2', '一个人走不了') - 0.4, WT('c2', '一个人走不了') + 0.6)) * (1 - ease(lin(t, WT('c2', '一群人') - 0.2, WT('c2', '一群人') + 0.4)))
        pts = ring_pts(12, 470, 530, 190)
        L = layer(); circle(L, (470, 530), 190, 2); stroke_layer(cv, L, WXG, 0.5 * o1)
        L = layer(); L2 = layer()
        for i, p in enumerate(pts):
            if i == 3: circle(L2, (p[0] + 200 * out, p[1] - 40 * out), 16, fill=True)
            else: circle(L, p, 16, fill=True)
        fill(cv, L, WXG, 0.95 * o1); fill(cv, L2, mix(WXG, GREY, out), 0.95 * o1)
        label(cv, '你', 470, 530, 34, GOLD_HI, o1, 'sans_black')
        big(cv, '想换掉微信？', RX, 290, 58, a=o1, color=WHITE, glow=0.2)
        for i, n in enumerate(('工作群', '家长群', '亲戚群')):
            chip(cv, n, RX - 280 + i * 280, 390, ease(lin(t, WT('c2', n) - 0.2, WT('c2', n) + 0.2)) * o1, WXG, 30)
        s, oc = pop(t, HIT['circle'] - 0.5, 0.5)
        label(cv, '对手撬走一个人没有用，要撬走一整圈', RX, 490, 34, GOLD_HI, oc * o1, 'sans_black')
        o3 = ease(lin(t, T('c3') - 0.2, T('c3') + 0.3)) * o1
        card(cv, 1000, 570, 1820, 800, (0.08, 0.08, 0.10), 0.92 * o3, GOLD, glow=0.2)
        label(cv, '2013 · 阿里巴巴“来往”', 1040, 625, 32, GOLD, o3, 'sans_black', anchor='l')
        label(cv, '据报道：每位员工拉 100 个外部用户', 1040, 690, 28, WHITE, o3 * ease(lin(t, HIT['laiwang'] - 0.6, HIT['laiwang'])), 'sans_bold', anchor='l')
        label(cv, '没能撬动微信 · 两年后改名', 1040, 748, 26, GREY, o3 * ease(lin(t, HIT['renamed'] - 0.6, HIT['renamed'])), 'sans_med', anchor='l')
        source(cv, '《中国企业家》、前瞻网转述（2013）；科技日报（2015-11，更名点点虫）', o3)
    o4 = a * fi(x4) * fo(x7)
    if o4 > 0.003:
        ov = ease(lin(t, HIT['delivery'] - 0.4, HIT['delivery'] + 0.4)) * o4
        venn(cv, 520, 560, 170, ('美团', '饿了么', '京东'), (GOLD, BLUE, RED), ov)
        s, on = pop(t, HIT['overlap'] - 0.5, 0.5)
        card(cv, 340, 530, 700, 630, (0.06, 0.06, 0.08), 0.97 * min(1, 2 * on) * o4, GOLD_HI, r=20, glow=0.3)
        stat(cv, 520, 580, '7761', '万', on * o4, col=GOLD_HI, size=64, usize=30)
        big(cv, '外卖：每一头都能用好几家', RX, 300, 50, a=o4, color=WHITE, glow=0.2)
        label(cv, '2025 年 · 三个 App 同时在用的人', RX, 420, 32, WHITE, on * o4, 'sans_bold')
        label(cv, '7761 万 · 一年 +32.4%', RX, 480, 34, GOLD_HI, on * o4, 'sans_black')
        label(cv, '商家也一样：很多店同时开在几个平台上', RX, 580, 30, GREY, ease(lin(t, WT('c5', '商家也一样') - 0.3, WT('c5', '商家也一样') + 0.2)) * o4, 'sans_med')
        s, os_ = pop(t, HIT['subsidy'] - 0.5, 0.5)
        label(cv, '对手拿着补贴，一个一个地拉', RX, 720, 38, GOLD_HI, os_ * o4, 'sans_black')
        source(cv, 'QuestMobile《2025 即时零售行业流量竞争分析报告》（2025-07）', o4)
    o7 = a * fi(x7)
    if o7 > 0.003:
        for i, (h, d, col) in enumerate((('用户走不开', '对手就要撬一整圈', TEAL), ('大家都能两头用', '护城河就有了缺口', RED))):
            x0 = 160 + i * 820; s, o = pop(t, (T('c7') if i == 0 else HIT['gap']) - 0.4, 0.5)
            card(cv, x0, 330, x0 + 780, 700, mix(col, INK, 0.86), 0.92 * o * o7, col, glow=0.4)
            label(cv, h, x0 + 390, 450, 50, col, o * o7, 'sans_black')
            label(cv, '→ ' + d, x0 + 390, 570, 40, WHITE, o * o7, 'sans_bold')


# ═══════════════════════ 06 · 中国考题 ═══════════════════════
def sc_china(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('g5') - 0.3:
        o1 = ease(lin(t, T('g1') - 0.3, T('g1') + 0.3)) * (1 - ease(lin(t, T('g2') - 0.3, T('g2'))))
        big(cv, '带着三个前提，看两家中国公司', W / 2, CY - 60, 58, a=o1, color=WHITE, glow=0.2)
        for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), W / 2 - 400 + i * 400, CY + 80, o1, PCOL[i], 30)
        o2 = ease(lin(t, T('g2') - 0.2, T('g2') + 0.3))
        if t < T('g4') - 0.2:
            pic(cv, 'yiwu_gate', LX0, PY0, LX1, PY1, o2, 1.0, edge=GOLD, sat=0.85, gain=0.85)
            big(cv, '小商品城', RX, 220, 76, a=o2, grad=GOLDG, glow=0.4)
            for i, (num, unit, n, key) in enumerate((('8', '万多', '商位', '八万多个商位'), ('210', '多万', '种商品', '二百一十多万'), ('233', '个', '国家和地区', '二百三十三'))):
                x = RX - 300 + i * 300; s, o = pop(t, WT('g2', key) - 0.3, 0.5)
                stat(cv, x, 340, num, unit, o * o2, col=GOLD, size=66, usize=30)
                label(cv, n, x, 410, 26, GREY, o * o2, 'sans_med')
            o3 = ease(lin(t, T('g3') - 0.2, T('g3') + 0.3))
            label(cv, '采购商', RX - 280, 510, 34, GOLD, o3, 'sans_black'); label(cv, '商户', RX + 280, 510, 34, TEAL, o3, 'sans_black')
            L = layer(); arrow(L, (RX - 160, 495), (RX + 180, 495), 4, 16); arrow(L, (RX + 180, 530), (RX - 160, 530), 4, 16); stroke_layer(cv, L, GOLD_HI, o3, glow=0.6)
            s, ost = pop(t, HIT['stall'] - 0.4, 0.5)
            label(cv, '商户付摊位钱，买的就是这张网', RX, 620, 32, WHITE, ost * o3, 'sans_bold')
            s, om = pop(t, HIT['yiwu_margin'] - 0.6, 0.5)
            label(cv, '2025 年 · 市场经营收入 52.55 亿元', RX, 710, 32, GOLD_HI, om, 'sans_black')
            label(cv, '毛利率 82.93%', RX, 770, 32, GOLD_HI, om, 'sans_black')
            source(cv, '中国新闻网（2026-06）；小商品城 2025 年年报；233 个国家和地区为义乌市口径', o2)
            cred(cv, ['yiwu_gate'], o2)
            return
        o4 = ease(lin(t, T('g4') - 0.2, T('g4') + 0.3))
        big(cv, '小商品城', W / 2, 200, 70, a=o4, grad=GOLDG, glow=0.4)
        rows = (('互相有用', '✓', '采购商和商户互相拉动', WT('g4', '互相有用')),
                ('圈子够密', '✓', '几万家商户挤在同一个地方', WT('g4', '圈子够密')),
                ('很难两头用', '?', '也可以同时在网上成交', HIT['yiwu_q']))
        scorecard_h(cv, t, 90, 290, rows, o4, w=1020, mx=320)
        s, ob = pop(t, WT('g4', '十五点二八亿元') - 0.4, 0.5)
        label(cv, '把这张网搬到线上', 1500, 350, 34, WHITE, ob, 'sans_bold')
        stat(cv, 1500, 470, '15.28', '亿元', ob, col=TEAL, size=96, usize=44)
        label(cv, '2025 年 · 以 Chinagoods 为主的贸易服务', 1500, 570, 26, GREY, ob, 'sans_med')
        label(cv, '收入 +107%', 1500, 620, 26, GREY, ob, 'sans_med')
        source(cv, '小商品城 2025 年年报（同比 +106.83%）', o4)
        return
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    big(cv, '携程', W / 2, 200, 80, a=a, grad=GOLDG, glow=0.4)
    if t < T('g7') - 0.2:
        label(cv, '住客 ⇄ 酒店：也是一张两头的网', 520, 330, 34, WHITE, a, 'sans_bold')
        s, oc = pop(t, HIT['ctrip'] - 0.4, 0.5)
        stat(cv, 520, 470, '261', '亿元', oc, col=GOLD, size=110, usize=48)
        label(cv, '2025 年 · 住宿预订收入', 520, 570, 28, GREY, oc, 'sans_med')
        label(cv, '最大的一块生意', 520, 620, 28, GREY, oc, 'sans_med')
        o6 = ease(lin(t, T('g6') - 0.2, T('g6') + 0.3))
        card(cv, 980, 280, 1830, 830, (0.09, 0.07, 0.07), 0.92 * o6, RED, glow=0.3)
        label(cv, '2026.7 · 市场监管总局认定', 1405, 340, 30, RED, o6, 'sans_black')
        for i, (n, key) in enumerate((('要求部分酒店和它独家合作', '独家合作'), ('强制一些酒店给它“全网最低价”', '全网最低价'))):
            label(cv, n, 1405, 420 + i * 62, 32, WHITE, ease(lin(t, WT('g6', key) - 0.3, WT('g6', key) + 0.2)) * o6, 'sans_bold')
        s, of = pop(t, HIT['fine'] - 0.4, 0.5)
        stat(cv, 1405, 610, '51.79', '亿元', of * o6, col=RED, size=90, usize=40, grad=REDG)
        label(cv, '罚没', 1405, 680, 26, GREY, of * o6, 'sans_med')
        s, orp = pop(t, HIT['reply'] - 0.6, 0.5)
        label(cv, '携程：诚恳接受、坚决服从', 1405, 740, 28, GOLD_HI, orp * o6, 'sans_bold')
        label(cv, '整改首项：下线独家合作模式', 1405, 790, 28, GOLD_HI, orp * o6, 'sans_bold')
        source(cv, '携程 2025 年全年业绩；市场监管总局通报、携程回应（2026-07-25）', a)
        return
    o7 = ease(lin(t, T('g7') - 0.2, T('g7') + 0.3))
    rows = (('互相有用', '✓', '住客多，酒店越要上', T('g7')),
            ('圈子够密', '✓', '酒店多，住客越能挑', T('g7') + 0.4),
            ('很难两头用', '?', '酒店能同时上好几个平台', T('g7') + 0.8))
    scorecard_h(cv, t, 90, 290, rows, o7, w=1020, mx=320)
    s, orr = pop(t, HIT['risk'] - 0.5, 0.5)
    card(cv, 1170, 300, 1830, 640, mix(RED, INK, 0.86), 0.92 * orr, RED, glow=0.4)
    label(cv, '要靠规定拦着', 1500, 380, 40, WHITE, orr, 'sans_black')
    label(cv, '就不是护城河，而是风险', 1500, 470, 44, RED, orr, 'serif_black')
    label(cv, '不拦了以后守不守得住？', 1500, 555, 28, GREY, orr * ease(lin(t, WT('g7', '不拦了') - 0.3, WT('g7', '不拦了') + 0.2)), 'sans_med')
    label(cv, '还要再看几年', 1500, 600, 28, GREY, orr * ease(lin(t, WT('g7', '不拦了') - 0.3, WT('g7', '不拦了') + 0.2)), 'sans_med')


# ═══════════════════════ 07 · 网络效应也会失效 ═══════════════════════
def sc_fade(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    act = -1
    for i, (_, hk) in enumerate(FAILS):
        if t >= HIT[hk] - 0.4: act = i
    for i, (n, hk) in enumerate(FAILS):
        on = i == act; c = (1.0, 0.62, 0.55); x = W / 2 - 520 + i * 520
        o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.1)) * a
        card(cv, x - 220, 165, x + 220, 235, mix(c, INK, 0.84) if on else (0.09, 0.09, 0.11), 0.92 * max(o, 0.35 * a), c if on else GREY, r=35, glow=0.6 if on else 0)
        label(cv, '%d %s' % (i + 1, n), x, 200, 30, c if on else GREY, max(o, 0.5 * a), 'sans_black' if on else 'sans_bold')
    x4 = ease(lin(t, T('f4') - 0.8, T('f4') - 0.3)); x5 = ease(lin(t, T('f5') - 0.8, T('f5') - 0.3))
    o2 = a * fo(x4)
    if o2 > 0.003:
        label(cv, '报纸：读者 ⇄ 广告', 480, 320, 40, WHITE, o2 * ease(lin(t, T('f2') - 0.2, T('f2') + 0.3)), 'sans_black')
        for i, n in enumerate(('招聘', '租房', '打折')):
            chip(cv, n, 260 + i * 220, 420, ease(lin(t, WT('f2', n) - 0.2, WT('f2', n) + 0.2)) * o2, GOLD, 30)
        o3 = ease(lin(t, T('f3') - 0.2, T('f3') + 0.3)) * o2
        pic(cv, 'buffett_2015', 140, 500, 420, 820, o3, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.9)
        quote_card(cv, '巴菲特 · 2019 年雅虎财经访谈', wrap('对读者来说，广告曾经是报纸里最重要的内容。', 13), 1000, 290, 1830, o3, 38,
                   reveal=ease(lin(t, T('f3'), WT('f3', '后来') - 0.1)))
        s, ot = pop(t, HIT['toast'] - 0.4, 0.5)
        label(cv, '广告搬到了网上 → 大多数报纸“完了”（toast）', 1415, 620, 32, RED, ot * o2, 'sans_black')
        s, os_ = pop(t, HIT['sold'] - 0.4, 0.5)
        chip(cv, '2020 · 伯克希尔以 1.4 亿美元卖掉旗下报纸', 1415, 730, os_ * o2, GOLD, 30)
        source(cv, '雅虎财经访谈（2019-04-23）；路透（2020-01-29，出售给 Lee Enterprises）', o3)
        cred(cv, ['buffett_2015'], o3)
    o4 = a * fi(x4) * fo(x5)
    if o4 > 0.003:
        big(cv, 'Skype', W / 2, 330, 96, a=o4, color=(0.45, 0.72, 0.98), fname='oswald', glow=0.3)
        L = layer(); line(L, (460, 540), (1460, 540), 4); stroke_layer(cv, L, GREY, 0.7 * o4)
        for i, (d, n, ts) in enumerate((('2011', '微软 85 亿美元买下', WT('f4', '二零一一年')), ('2025.5', '关停', HIT['skype']))):
            x = 520 + i * 880; oo = ease(lin(t, ts - 0.3, ts + 0.3)) * o4
            L = layer(); circle(L, (x, 540), 14, fill=True); fill(cv, L, GOLD if i == 0 else RED, oo)
            label(cv, d, x, 470, 40, GOLD if i == 0 else RED, oo, 'oswald')
            label(cv, n, x, 610, 30, WHITE, oo, 'sans_bold')
        om = ease(lin(t, WT('f4', '手机时代') - 0.3, WT('f4', '手机时代') + 0.3)) * o4
        label(cv, '到了手机时代，人们的联系，越来越多地搬到了别的应用里', W / 2, 760, 36, WHITE, om, 'sans_bold')
        source(cv, '微软 2011 年收购；2025-05-05 停止服务，用户转到 Teams', o4)
    o5 = a * fi(x5)
    if o5 > 0.003:
        label(cv, '网里的一头被收得太多 → 想办法两头用，或者请监管出面', W / 2, 320, 36, WHITE, o5, 'sans_bold')
        s, oe = pop(t, HIT['eu'] - 0.5, 0.5)
        label(cv, '2015 · 欧盟给刷卡交换费封顶', W / 2, 430, 40, GOLD, oe * o5, 'sans_black')
        for i, (n, v, key) in enumerate((('借记卡', '0.2', '借记卡'), ('信用卡', '0.3', '信用卡'))):
            x = W / 2 - 360 + i * 720; s, o = pop(t, WT('f5', key) - 0.3, 0.5)
            stat(cv, x, 610, v, '%', o * o5, col=GOLD_HI, size=140, usize=64)
            label(cv, n + ' · 上限', x, 730, 32, WHITE, o * o5, 'sans_bold')
        source(cv, '欧盟 2015/751 号条例（上限自 2015-12-09 起适用）；交换费由发卡行收取', o5)


# ═══════════════════════ 08 · 验证清单 ═══════════════════════
def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '网络效应验证清单', W / 2, 190, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个前提 + 一个风险', W / 2, 270, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); x = 120 + (i % 2) * 860; y = 340 + (i // 2) * 250
        card(cv, x, y, x + 820, y + 210, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x + 60, y + 60, 46, c, o, 'oswald')
        label(cv, n, x + 120, y + 60, 42, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 24), x + 60, y + 130, 28, o, 'sans_med', WHITE, 1.35)


# ═══════════════════════ 09 · 答案 ═══════════════════════
def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    label(cv, '为什么人越多，产品反而越有价值？', W / 2, 210, 40, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    big(cv, '因为新来的人，对已经在里面的人有用', W / 2, 330, 58, a=o1 * ease(lin(t, WT('z1', '因为') - 0.3, HIT['answer'])), color=WHITE, glow=0.2)
    label(cv, '用户多，只是人多', W / 2, 440, 38, (0.75, 0.76, 0.80), ease(lin(t, T('z2') - 0.3, T('z2') + 0.2)), 'sans_bold')
    for i, (n, _) in enumerate(PREMS):
        chip(cv, n, W / 2 - 400 + i * 400, 550, ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2)), PCOL[i], 38)
    big(cv, FINAL_LINE, W / 2, 720, 80, a=ease(lin(t, WT('z2', '三样都有') - 0.3, WT('z2', '三样都有') + 0.2)), grad=GOLDG, glow=0.7)



def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))

CLIPS = V.CLIPS


def load_clips():
    pass


SC = [
    (0.0, T('o2') - 0.3, sc_intro), (T('o2') - 0.3, T('o4') - 0.3, sc_bikes), (T('o4') - 0.3, T('o5') - 0.3, sc_wechat),
    (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('q1') - 0.3, sc_phone), (T('q1') - 0.3, T('a1') - 0.3, sc_metcalfe),
    (T('a1') - 0.3, T('b1') - 0.3, sc_mutual), (T('b1') - 0.3, T('c1') - 0.3, sc_dense), (T('c1') - 0.3, T('g1') - 0.3, sc_multi),
    (T('g1') - 0.3, T('f1') - 0.3, sc_china), (T('f1') - 0.3, T('k1') - 0.3, sc_fade), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist),
    (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]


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
