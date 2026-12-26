"""叠层：数字、名字卡、引语卡、图表。每个叠层 = (起, 止, 画法, 底部压暗方式, 数据出处)。
局部版块：竖版在画面下三分之一（LX=72，底线 1390），横版在左下（LX=118，底线 915）；整幅图表两版各自给坐标（HV(竖, 横)）。"""
import math
from kit import *
LX, LB, LW = HV(72, 118), HV(1392, 912), HV(936, 1010)
OV = []                                              # dict(t0,t1,fn,scr,src)
def add(t0, t1, fn, scr='low', src=None, fi=.3, fo=.25, name=''):
    o = dict(t0=t0, t1=t1, fn=fn, scr=scr, src=src, fi=fi, fo=fo, name=name); OV.append(o); return o
def need(s): n = len(re.sub(r'[\s，。、：；“”]', '', s)); return min(.7 + (.045 if s.isascii() else .10) * n, 3.0) + .45
def late(at, o, s, t0): return min(at, max(t0 + .15, o['t1'] - need(s)))     # 出得太晚读不完：提前到读得完为止
def hold(ends, most=1.6):
    """句子说完后让字多留一会儿：留到下一个叠层出现之前，最多 most 秒，不跨章、不压原声"""
    Q = sorted(OV, key=lambda o: o['t0'])
    for a, b in zip(Q, Q[1:] + [None]):
        lim = min([e for e in ends if e > a['t0'] + .5] + [1e9]) - .12; a['t1'] = max(a['t1'], min(a['t1'] + most, lim, (b['t0'] - .04) if b else 1e9))
        if a.get('cap'): a['t1'] = min(a['t1'], a['cap'])
def fit(s, fnt, sz, w, tr=0):
    while sz > 20 and tw(s, fnt, sz, tr) > w: sz -= 2
    return sz
def on(t, at, d=.35): return eo((t - at) / d) if t > at else 0.0
NOB = '，。、：；！？”’）》…—·%'; NOE = '“‘（《$'
BR = ()
def wrap_zh(s, fnt, sz, w):
    if '\n' in s: return [q for l in s.split('\n') for q in wrap_zh(l, fnt, sz, w)]
    if tw(s, fnt, sz) <= w: return [s]
    n = math.ceil(tw(s, fnt, sz) / w); best = None
    for q in BR:
        i = s.find(q.replace('|', ''))
        if i >= 0: i += q.index('|'); return [s[:i].strip(), s[i:].strip()]
    # 尽量等长，优先在标点后断
    def cost(a, b): return abs(tw(a, fnt, sz) - tw(b, fnt, sz))
    if n == 2:
        for i in range(3, len(s) - 2):
            a, b = s[:i], s[i:]
            if b[0] in NOB or a[-1] in NOE or (a[-1].isascii() and b[0].isascii() and a[-1] != ' '): continue
            if max(tw(a, fnt, sz), tw(b, fnt, sz)) > w: continue
            c = cost(a, b) - (sz * 4.5 if a[-1] in '，。；：、—' else 0)
            if best is None or c < best[0]: best = (c, [a.strip(), b.strip()])
        if best: return best[1]
    out, cur = [], ''; lim = min(w, tw(s, fnt, sz) / n * 1.12)
    for i, c in enumerate(s):
        if cur and tw(cur + c, fnt, sz) > w or (tw(cur, fnt, sz) > lim * .72 and cur[-1:] in '，。；：' and len(s) - i > 3):
            if c in NOB: cur += c; continue
            out.append(cur.strip()); cur = ''
        cur += c
    return out + [cur.strip()] if cur.strip() else out
def wrap_en(s, fnt, sz, w):
    n = max(1, math.ceil(tw(s, fnt, sz) / w)); W0 = s.split(' ')
    for k in range(n, n + 3):
        lim = tw(s, fnt, sz) / k * 1.0
        for f in (1.02, 1.08, 1.15, 1.25, 1.4):
            L, cur = [], ''
            for q in W0:
                z = (cur + ' ' + q).strip()
                if cur and tw(z, fnt, sz) > min(w, lim * f): L.append(cur); cur = q
                else: cur = z
            L.append(cur)
            if len(L) <= k: return L
    return L
def bar_v(cv, x, y0, y1, a, col=GOLD): cv.box(x, y0, x + 5, y1, col, a)
def tick(cv, x, y, s, col, a, k=1.0):
    """对勾（字体里没有这个字形，直接画）"""
    P = [(x - s * .5, y), (x - s * .12, y + s * .38), (x + s * .55, y - s * .42)]
    if k < .4: cv.poly([P[0], (P[0][0] + (P[1][0] - P[0][0]) * k / .4, P[0][1] + (P[1][1] - P[0][1]) * k / .4)], col, a, max(4, int(s * .16)), rec=False)
    else:
        u = (k - .4) / .6; cv.poly([P[0], P[1], (P[1][0] + (P[2][0] - P[1][0]) * u, P[1][1] + (P[2][1] - P[1][1]) * u)], col, a, max(4, int(s * .16)), rec=False)
def cross(cv, x, y, s, col, a, k=1.0):
    th = max(4, int(s * .14)); d = s * .42
    cv.poly([(x - d, y - d), (x - d + 2 * d * cl(k * 2), y - d + 2 * d * cl(k * 2))], col, a, th, rec=False)
    if k > .5: cv.poly([(x + d, y - d), (x + d - 2 * d * cl(k * 2 - 1), y - d + 2 * d * cl(k * 2 - 1))], col, a, th, rec=False)

# ---------------------------------------------------------------- 基本块
def low(t0, t1, small, big, note=None, col=GOLD2, sz=None, fnt='serif_black', bigat=None, noteat=None, src=None, cnt=None, scol=CREAM):
    """小字 + 大字 + 注：big 可为 t→文字（数字滚动）"""
    sz0 = sz or HV(112, 112); ba0, na0 = bigat or t0 + .12, noteat or t0 + .4
    fin = big(1e9) if callable(big) else big; z = fit(fin, fnt, sz0, LW)
    dy = 0 if note else HV(56, 50)
    ys, yb, yn = LB - HV(316, 300) + dy, LB - HV(196, 188) + dy, LB - HV(80, 82)
    def f(cv, t, a):
        ba, na = late(ba0, o, fin, t0), late(na0, o, note or '', t0) if note else 1e9; k = on(t, t0, .5); bh = 52 + (yb + z * .48 - ys - 26) * on(t, ba, .45) + (yn - yb - z * .48 + 24 if note else 0) * on(t, na, .4); bar_v(cv, LX, ys - 26, ys - 26 + bh * k, a, col)
        dx = -26 * (1 - k); x = LX + 30
        cv.text(small, x + dx, ys, HV(44, 40), 'sans_med', scol, a * k, 'l')
        if t > ba:
            q = on(t, ba, .4); cv.text(big(t) if callable(big) else big, x + dx, yb, z, fnt, col, a * q, 'l')
        if note and t > na: cv.text(note, x, yn, fit(note, 'sans_med', HV(40, 36), LW - 20), 'sans_med', CREAM, a * on(t, na), 'l')
    o = add(t0, t1, f, 'low', src, name=small)
def tag(t0, t1, small, big):
    """短标签：回顾 / 地点"""
    y = LB - HV(120, 110)
    def f(cv, t, a):
        k = on(t, t0, .45); x = LX - 20 * (1 - k); w = tw(small, 'sans_bold', HV(36, 32))
        cv.box(x, y - HV(34, 30), x + w + 40, y + HV(34, 30), GOLD, a * k, 8); cv.text(small, x + 20, y, HV(36, 32), 'sans_bold', (22, 18, 12), a * k, 'l', shadow=0)
        cv.text(big, x + w + 66, y, fit(big, 'serif_black', HV(64, 58), LW - w - 66), 'serif_black', CREAM, a * k, 'l')
    add(t0, t1, f, 'low', name=big)
def quote(t0, t1, en, zh, src, zhat=None, enz=None, zhz=None, cy=None, w=None, scr='full'):
    x = HV(84, 260 if not w else 130); w = w or HV(912, 1400); ez, zz = enz or HV(64, 62), zhz or HV(50, 46)          # w：人像在右时把引语收窄，不压脸
    L = wrap_en(en, 'corm_med', ez, w); Z = wrap_zh(zh, 'serif_semi', zz, w); el, zl = ez * 1.18, zz * 1.5; za = zhat or t0 + .55
    hh = len(L) * el + 44 + len(Z) * zl + 66; y0 = HV(cy or 800, 490) - hh / 2      # cy：竖版压在人像上时下移，不压脸
    def f(cv, t, a):
        k = on(t, t0, .6); cv.text('“', x - 6, y0 - HV(30, 26), HV(210, 190), 'playfair', GOLD, a * k * .85, 'l', shadow=.4)
        yy = y0 + el / 2 + 34
        for j, s in enumerate(L): q = on(t, t0 + .12 + .1 * j, .5); cv.text(s, x, yy + j * el + 10 * (1 - q), ez, 'corm_med', WHITE, a * q, 'l')
        yy += len(L) * el - el / 2 + 32; cv.box(x, yy - 6, x + 90 * on(t, za, .5), yy - 3, GOLD, a)
        yy += zl / 2 + 8
        for j, s in enumerate(Z): q = on(t, za + .1 * j, .5); cv.text(s, x, yy + j * zl, zz, 'serif_semi', GOLD2, a * q, 'l')
        cv.text('—— ' + src, x, yy + len(Z) * zl + 6, HV(34, 32), 'sans_med', GREY, a * on(t, za + .3, .5), 'l')
    add(t0, t1, f, scr, fi=.35, name='引语')
def rows(t0, t1, R, title=None, src=None, step=None, vsz=None, col2=None):
    """逐行：R = [(at, 左侧词, 右侧话, 颜色, 记号 'tick'/'q'/'x'/None)]"""
    st = step or HV(112, 104); y0 = LB - 70 - (len(R) - 1) * st; c2 = col2 or max(tw(r[1], 'serif_black', HV(56, 52)) for r in R) + 44
    def f(cv, t, a):
        if title: cv.text(title, LX, y0 - st * .95, HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, l, v, col, mk) in enumerate(R):
            if t < at: continue
            k = on(t, at, .45); y = y0 + j * st; x = LX - 24 * (1 - k); cv.text(l, x, y, HV(56, 52), 'serif_black', col, a * k, 'l')
            if v: cv.text(v, x + c2, y, fit(v, 'sans_med', HV(46, 42), LW - c2), 'sans_med', CREAM, a * k, 'l')
            if mk == 'tick': tick(cv, x + c2 + (tw(v, 'sans_med', HV(46, 42)) + 50 if v else 24), y, HV(50, 46), GREEN, a, cl((t - at - .25) / .4))
            if mk == 'x': cross(cv, x + c2 + (tw(v, 'sans_med', HV(46, 42)) + 50 if v else 24), y, HV(50, 46), RED, a, cl((t - at - .25) / .4))
            if mk == 'q': cv.text('？', x + c2 + 6, y, HV(62, 58), 'serif_black', GOLD2, a * k, 'l')
            if j < len(R) - 1 and t > R[j + 1][0]: cv.box(LX, y + st / 2 - 1, LX + LW * on(t, R[j + 1][0], .5), y + st / 2 + 1, CREAM, a * .22)
    add(t0, t1, f, 'low' if len(R) < 3 else 'mid', src, name=R[0][1])
def bars(t0, t1, B, title, note=None, src=None, noteat=None):
    """按真实比例的横条：B = [(at, 名称, 数值文字, 数值, 颜色)]"""
    M = max(abs(b[3]) for b in B); st = HV(152, 142); y0 = LB - (112 if note else 46) - (len(B) - 1) * st
    def f(cv, t, a):
        cv.text(title, LX, y0 - HV(142, 132), fit(title, 'sans_med', HV(42, 38), LW), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, l, vs, v, col) in enumerate(B):
            if t < at: continue
            y = y0 + j * st; k = eo((t - at) / .9); q = on(t, at)
            cv.text(l, LX, y - HV(52, 48), HV(44, 40), 'sans_bold', CREAM, a * q, 'l'); cv.text(vs, LX + LW, y - HV(58, 54), HV(78, 72), 'oswald', (222, 220, 212) if col == GREY else col, a * q, 'r')
            cv.box(LX, y - 9, LX + LW, y + 13, CREAM, a * .13, 6); cv.box(LX, y - 9, LX + max(LW * abs(v) / M * k, 5), y + 13, col, a, 6)
        if note: cv.text(note, LX, LB - 30, fit(note, 'sans_med', HV(38, 34), LW), 'sans_med', GOLD2, a * on(t, late(noteat or B[-1][0] + .6, o, note, t0)), 'l')
    o = add(t0, t1, f, 'mid', src, name=title)
def chain(t0, t1, N, title=None, src=None, note=None, noteat=None, red=False):
    """一排节点依次点亮：N = [(at, 字, 是否划掉)]"""
    n = len(N); gap = HV(56, 60) if n < 4 else HV(36, 44); w = (LW - gap * (n - 1)) / n; h = HV(108, 100); y = LB - (190 if note else 110); C = RED if red else GOLD
    def f(cv, t, a):
        if title: cv.text(title, LX, y - HV(118, 108), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, nd in enumerate(N):
            at, s = nd[0], nd[1]; k = on(t, at, .4); x = LX + j * (w + gap)
            if j and k > 0: cv.arrow(x - gap + 6, y, x - 6, y, C, a, 4, k, 13)
            cv.box(x, y - h / 2, x + w, y + h / 2, (18, 22, 30), a * .72 * max(k, .0), 12)
            if k: cv.frame(x, y - h / 2, x + w, y + h / 2, C, a * k, 12, 3); cv.text(s, x + w / 2, y, fit(s, 'serif_black', HV(48, 46), w - 24), 'serif_black', CREAM, a * k)
            if len(nd) > 2 and t > nd[2]: cv.line((x + 10, y + h / 2 - 12), (x + 10 + (w - 20) * on(t, nd[2], .4), y + h / 2 - 12 - (h - 24) * on(t, nd[2], .4)), RED, a, 7, rec=False)
        if note: cv.text(note, LX, LB - 70, fit(note, 'sans_med', HV(42, 38), LW), 'sans_med', GOLD2, a * on(t, late(noteat or N[-1][0] + .5, o, note, t0)), 'l')
    o = add(t0, t1, f, 'mid', src, name=N[0][1])
def cyc(t0, t1, N, ctr, col, title=None, src=None):
    """环形：N = [(at, 字)]，节点依次点亮，箭头沿椭圆走；ctr = (at, 大字, 小字)"""
    cx, cy = HV(540, 800), HV(960, 500); cx, cy = (960, 480) if HZ else (540, 800); rx, ry = HV(300, 520), HV(380, 270); n = len(N); bw, bh = HV(270, 290), HV(104, 96)
    P = [(cx + rx * math.sin(2 * math.pi * j / n), cy - ry * math.cos(2 * math.pi * j / n)) for j in range(n)]
    def f(cv, t, a):
        if title: cv.text(title, cx, HV(312, 128), HV(42, 38), 'sans_med', CREAM, a * on(t, t0))
        for j in range(n):                      # 弧线（节点框之间的可见段）
            at = N[(j + 1) % n][0] if j < n - 1 else ctr[3] if len(ctr) > 3 else ctr[0]; k = on(t, at, .6)
            if k <= 0: continue
            A = np.linspace(2 * math.pi * j / n, 2 * math.pi * (j + 1) / n, 60); Q = [(cx + rx * math.sin(u), cy - ry * math.cos(u)) for u in A]
            out = lambda p, c: abs(p[0] - c[0]) > bw / 2 + 12 or abs(p[1] - c[1]) > bh / 2 + 12
            Q = [p for p in Q if out(p, P[j]) and out(p, P[(j + 1) % n])]; Q = Q[:max(2, int(len(Q) * k))]
            if len(Q) > 3: cv.poly(Q, col, a, 4); (u, v), (p, q) = Q[-3], Q[-1]; L = math.hypot(p - u, q - v) or 1; du, dv = (p - u) / L, (q - v) / L; cv.poly([(p + du * 14, q + dv * 14), (p - du * 8 - dv * 11, q - dv * 8 + du * 11), (p - du * 8 + dv * 11, q - dv * 8 - du * 11)], col, a, fill=True)
        for j, (at, s) in enumerate(N):
            k = on(t, at, .4); x, y = P[j]
            if k: cv.box(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, (18, 22, 30), a * .8 * k, 14); cv.frame(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, col, a * k, 14, 3); cv.text(s, x, y, fit(s, 'serif_black', HV(48, 46), bw - 26), 'serif_black', CREAM, a * k)
        if t > ctr[0]: k = on(t, ctr[0], .5); cv.text(ctr[1], cx, cy - (28 if ctr[2] else 0), fit(ctr[1], 'serif_black', HV(76, 80), HV(420, 600)), 'serif_black', GOLD2 if col == GOLD else col, a * k); ctr[2] and cv.text(ctr[2], cx, cy + 48, HV(38, 36), 'sans_med', CREAM, a * k)
    add(t0, t1, f, 'full', src, name=N[0][1])

# ---------------------------------------------------------------- 本期图表（横版坐标）
CPI = [(1985, 107.6), (1990, 130.7), (1995, 152.4), (2000, 172.2), (2005, 195.3), (2010, 218.1), (2015, 237.0), (2020, 258.8), (2025, 321.9)]      # 美国 CPI-U 年均
def prices(t0, t1, flat, rise, src):
    """1985 = 1：热狗一条平线，物价一条上坡"""
    x0, x1, y0, y1 = 210, 1400, 300, 800; X = lambda y: x0 + (x1 - x0) * (y - 1985) / 40; Y = lambda v: y1 - (y1 - y0) * (v - .6) / 2.6
    def f(cv, t, a):
        k = on(t, t0, .6); cv.text('以 1985 年为 1', x0, 190, 38, 'sans_med', CREAM, a * k, 'l'); cv.box(x0, y1, x0 + (x1 - x0) * k, y1 + 2, CREAM, a * .45)
        for y in (1985, 1995, 2005, 2015, 2025): cv.text(str(y), X(y), y1 + 42, 34, 'sans_med', GREY, a * k)
        u = eio((t - flat) / 1.6)
        if u: cv.poly([(X(1985), Y(1)), (X(1985) + (x1 - x0) * u, Y(1))], GOLD2, a, 9)
        if u > .9: q = cl((u - .9) * 10); cv.text('热狗套餐', x1 + 34, Y(1) - 34, 40, 'sans_bold', CREAM, a * q, 'l'); cv.text('$1.50', x1 + 34, Y(1) + 30, 76, 'oswald', GOLD2, a * q, 'l')
        v = eio((t - rise) / 2.0)
        if v:
            g = 1985 + 40 * v; q = [(X(y), Y(c / 107.6)) for y, c in CPI if y <= g]; y, z = g, np.interp(g, [c[0] for c in CPI], [c[1] for c in CPI]) / 107.6; cv.poly(q + [(X(y), Y(z))], RED, a, 9); cv.dot(X(y), Y(z), 11, RED, a)
        if v > .85: q = cl((v - .85) * 7); cv.text('美国物价', x1 + 34, Y(2.99) - 34, 40, 'sans_bold', CREAM, a * q, 'l'); cv.text('约 3 倍', x1 + 34, Y(2.99) + 30, 70, 'serif_black', RED, a * q, 'l')
    add(t0, t1, f, 'full', src, name='物价')
def equation(t0, t1, T, src):
    """加价率 ≠ 毛利率：进价 100 + 14 → 卖 114；14 ÷ 114"""
    a0, a1, a2, a3, a4 = T; x0, w = 300, 1320; y = 400
    def f(cv, t, a):
        cv.text('加价率', x0, 210, 64, 'serif_black', CREAM, a * on(t, t0), 'l'); cv.text('≠', x0 + 240, 210, 70, 'sans_bold', RED, a * on(t, t0 + .3)); cv.text('毛利率', x0 + 290, 210, 64, 'serif_black', GOLD2, a * on(t, t0 + .5), 'l')
        u, v = w * 100 / 114 * eo((t - a0) / .8), w * 14 / 114 * eo((t - a1) / .6)
        if t > a0: cv.box(x0, y - 60, x0 + u, y + 60, (120, 126, 138), a, 6); cv.text('进价 $100', x0 + w * 50 / 114, y, 58, 'sans_bold', WHITE, a * on(t, a0 + .3))
        if t > a1: cv.box(x0 + w * 100 / 114 + 4, y - 60, x0 + w * 100 / 114 + 4 + v, y + 60, GOLD, a, 6); cv.text('$14', x0 + w * 107 / 114 + 2, y, 58, 'oswald', (22, 18, 12), a * on(t, a1 + .3), shadow=0); cv.text('加价 14%', x0 + w * 107 / 114, y - 104, 42, 'sans_bold', GOLD2, a * on(t, a1 + .2))
        if t > a2: k = on(t, a2, .5); cv.box(x0, y + 88, x0 + w * k, y + 92, CREAM, a * .8); cv.text('卖 $114', x0 + w / 2, y + 140, 50, 'sans_bold', CREAM, a * k)
        if t > a3: q = on(t, a3); cv.text('14 ÷ 114', x0, 690, 60, 'oswald', CREAM, a * q, 'l'); cv.text('毛利率约 12.3%', x0 + 300, 690, 64, 'serif_black', GOLD2, a * q, 'l')
        if t > a4: q = on(t, a4); cv.text('Costco 2026 财年，实际', x0, 820, 48, 'sans_med', CREAM, a * q, 'l'); cv.text('11.09%', x0 + 560, 812, 110, 'oswald', GOLD2, a * q, 'l')
    add(t0, t1, f, 'full', src, name='加价率')
def pnl(t0, t1, T, src):
    """一年的账，一层一层：毛利 − 费用 = 卖货的结余；+ 会员费 = 营业利润"""
    x0, k_ = 560, 830 / 330; X = lambda v: x0 + v * k_; g, c, r, m, o, n, h = T
    R = [(g, 226, '商品毛利', 0, 330, '$330 亿', GOLD), (c, 336, '销售和管理费用', 0, 272, '−$272 亿', (150, 152, 160)), (r, 446, '卖货剩下', 272, 330, '约 $58 亿', GREEN), (m, 556, '会员费', 330, 389, '$59 亿', BLUE), (o, 666, '营业利润', 272, 389, '约 $117 亿', GOLD2)]
    def f(cv, t, a):
        cv.text('Costco 2026 财年，卖货收入 $2,972 亿', x0, 146, 42, 'sans_med', CREAM, a * on(t, t0), 'l')
        for at, y, l, v0, v1, s, col in R:
            if t < at: continue
            q = on(t, at); u = eo((t - at) / .8); f_ = 1 if t < h or l in ('卖货剩下', '会员费', '营业利润') else 1 - .6 * on(t, h, .5)
            cv.text(l, x0 - 40, y, 46, 'serif_black', CREAM, a * q * f_, 'r'); cv.box(X(v0), y - 34, X(v0) + (v1 - v0) * k_ * u, y + 34, col, a * f_, 5); cv.text(s, X(v1) + 26, y, 54, 'oswald' if s[0] == '$' or s[0] == '−' else 'serif_black', col if col != (150, 152, 160) else CREAM, a * q * f_, 'l')
        if t > r: q = on(t, r) * .5 * a; [cv.box(X(v) - 1, y, X(v) + 1, y1, CREAM, q) for v, y, y1 in ((272, 370, 412), (330, 260, 412))]
        if t > n and t < h: q = on(t, n) * cl((h - t) / .3); cv.text('交完税，净利润', x0 - 40, 800, 46, 'serif_black', CREAM, a * q, 'r'); cv.text('$92 亿', x0, 796, 92, 'oswald', GOLD2, a * q, 'l')
        if t > h: q = on(t, h, .5); cv.text('会员费，大约占营业利润的一半', x0, 800, 58, 'serif_black', GOLD2, a * q, 'l')
    add(t0, t1, f, 'full', src, name='一年的账')
def ten(t0, t1, at, src):
    """十张会员卡，九张续费"""
    x0, y0, w, h, g = 130, 560, 128, 84, 26
    def f(cv, t, a):
        for j in range(10):
            k = on(t, at + .08 * j, .3); x, y = x0 + (j % 5) * (w + g), y0 + (j // 5) * (h + g); lit = j < 9; q = on(t, at + 1.0 + .05 * j)
            if not k: continue
            c = tuple(int(u + (v - u) * (q if lit else 0)) for u, v in zip((96, 100, 110), GOLD)); cv.box(x, y, x + w, y + h, c, a * k * (1 if lit else .75), 10); cv.box(x + 14, y + 16, x + w * .58, y + 25, (20, 18, 14), a * k * .55, 3); cv.box(x + 14, y + h - 26, x + w - 14, y + h - 20, (20, 18, 14), a * k * .35, 2)
            if lit and q: tick(cv, x + w - 28, y + 24, 24, (20, 18, 14), a * q)
        q = on(t, at + 1.2); cv.text('十个会员，九个续费', x0, y0 + 2 * h + g + 62, 60, 'serif_black', GOLD2, a * q, 'l')
    add(t0, t1, f, 'mid', src, name='十个会员')
def versus(t0, t1, R, src, cat=None):
    """Costco 对山姆：R = [(at, 项目, 左值, 右值)]"""
    xl, xr, y0 = 900, 1430, 330
    def f(cv, t, a):
        k = on(t, t0, .5); cv.text('Costco', xl, 200, 72, 'serif_black', GOLD2, a * k); cv.text('山姆会员店', xr, 200, 66, 'serif_black', (150, 196, 236), a * k); cv.box(260, 262, 260 + 1420 * k, 264, CREAM, a * .4)
        for j, (at, l, u, v) in enumerate(R):
            if t < at: continue
            q = on(t, at); y = y0 + 40 + j * 190; cv.text(l, 260, y, 44, 'sans_med', CREAM, a * q, 'l'); cv.text(u, xl, y, fit(u, 'serif_black', 84, 480), 'serif_black', GOLD2, a * q)
            q2 = on(t, at + .9 if not isinstance(v, tuple) else v[1]); v_ = v[0] if isinstance(v, tuple) else v; cv.text(v_, xr, y, fit(v_, 'serif_black', 84, 460), 'serif_black', (150, 196, 236), a * q2)
            if j < len(R) - 1: cv.box(260, y + 94, 260 + 1420 * q, y + 95, CREAM, a * .2)
    add(t0, t1, f, 'full', src, name='对比')
def twin(t0, t1, A, B, src=None, vs=''):
    """左右两栏：A/B = (at, 大字, 小字, 颜色)"""
    def f(cv, t, a):
        for x, (at, big, small, col) in ((560, A), (1360, B)):
            q = on(t, at, .5)
            if q: cv.text(big, x, 430 + 14 * (1 - q), fit(big, 'serif_black', 128, 700), 'serif_black', col, a * q); cv.box(x - 60 * q, 526, x + 60 * q, 530, col, a * q); cv.text(small, x, 596, fit(small, 'sans_med', 46, 740), 'sans_med', CREAM, a * q)
        q = on(t, B[0]); cv.box(959, 340, 961, 340 + 300 * q, CREAM, a * .35)
    add(t0, t1, f, 'full', src, name=A[1])
