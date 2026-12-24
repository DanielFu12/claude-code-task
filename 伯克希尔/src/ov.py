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
def hold(ends, most=1.6, cuts=()):
    """句子说完后让字多留一会儿：留到下一个叠层出现之前，最多 most 秒，不跨章、不压原声"""
    Q = sorted(OV, key=lambda o: o['t0'])
    for a, b in zip(Q, Q[1:] + [None]):
        lim = min([e for e in ends if e > a['t0'] + .5] + [1e9]) - .12; a['t9'] = a['t1']; a['t1'] = max(a['t1'], min(a['t1'] + most, lim, (b['t0'] - .04) if b else 1e9))
        c = [x for x, first in cuts if x > max(a['t9'] - (.8 if first else .15), a['t0'] + 1.0)]      # 字只属于它那张画面：到下一句的第一个镜头（或下一次切镜头）为止
        if c: a['t1'] = min(a['t1'], c[0] + .1)
def fit(s, fnt, sz, w, tr=0):
    while sz > 20 and tw(s, fnt, sz, tr) > w: sz -= 2
    return sz
def on(t, at, d=.35): return eo((t - at) / d) if t > at else 0.0
NOB = '，。、：；！？”’）》…—·%'; NOE = '“‘（《$'
BR = ('公司多半裁员、合并|卖给同行',)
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
    sz0 = sz or HV(112, 112); ba0 = bigat or t0 + .12; na0 = max(noteat or 0, ba0 + .35)
    fin = big(1e9) if callable(big) else big; z = fit(fin, fnt, sz0, LW)
    dy = 0 if note else HV(56, 50)
    ys, yb, yn = LB - HV(316, 300) + dy, LB - HV(196, 188) + dy, LB - HV(80, 82)
    if note: yb = min(yb, yn - z * (.62 if fnt == 'oswald' else .55) - 22)
    ys = min(ys, yb - z * (.64 if fnt == 'oswald' else .56) - 22)
    def f(cv, t, a):
        ba = late(ba0, o, fin, t0); na = max(late(na0, o, note, t0), ba + .3) if note else 1e9; k = on(t, t0, .5); bh = 52 + (yb + z * .48 - ys - 26) * on(t, ba, .45) + (yn - yb - z * .48 + 24 if note else 0) * on(t, na, .4); bar_v(cv, LX, ys - 26, ys - 26 + bh * k, a, col)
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
def quote(t0, t1, en, zh, src, zhat=None, enz=None, zhz=None, face=False):
    x = HV(84, 130 if face else 260); w = HV(912, 860 if face else 1400); ez, zz = enz or HV(64, 62), zhz or HV(50, 46)
    L = wrap_en(en, 'corm_med', ez, w); Z = wrap_zh(zh, 'serif_semi', zz, w); el, zl = ez * 1.18, zz * 1.5; za0 = zhat or t0 + .55
    hh = len(L) * el + 44 + len(Z) * zl + 66; y0 = HV(1000 if face else 800, 490) - hh / 2
    def f(cv, t, a):
        za = min(za0, max(t0 + .25, o['t1'] - need2(zh))); sa = min(za + .3, max(t0 + .25, o['t1'] - need2(src)))
        k = on(t, t0, .6); cv.text('“', x - 6, y0 - HV(30, 26), HV(210, 190), 'playfair', GOLD, a * k * .85, 'l', shadow=.4)
        yy = y0 + el / 2 + 34
        for j, s in enumerate(L): q = on(t, t0 + .12 + .1 * j, .5); cv.text(s, x, yy + j * el + 10 * (1 - q), ez, 'corm_med', WHITE, a * q, 'l')
        yy += len(L) * el - el / 2 + 32; cv.box(x, yy - 6, x + 90 * on(t, za, .5), yy - 3, GOLD, a)
        yy += zl / 2 + 8
        for j, s in enumerate(Z): q = on(t, za + .1 * j, .5); cv.text(s, x, yy + j * zl, zz, 'serif_semi', GOLD2, a * q, 'l')
        cv.text('—— ' + src, x, yy + len(Z) * zl + 6, HV(34, 32), 'sans_med', GREY, a * on(t, sa, .5), 'l')
    o = add(t0, t1, f, 'full', fi=.35, name='引语')
def need2(s): return need(s) + .25
def rows(t0, t1, R, title=None, src=None, step=None, vsz=None, col2=None):
    """逐行：R = [(at, 左侧词, 右侧话, 颜色, 记号 'tick'/'q'/'x'/None)]"""
    st = step or HV(112, 104); y0 = LB - 70 - (len(R) - 1) * st; c2 = col2 or max(tw(r[1], 'serif_black', HV(56, 52)) for r in R) + 44
    def f(cv, t, a):
        if title: cv.text(title, LX, y0 - st * .95, HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, l, v, col, mk) in enumerate(R):
            at = min(at, max(t0 + .1, o['t1'] - need2(max(l, v, key=len))))
            if t < at: continue
            k = on(t, at, .45); y = y0 + j * st; x = LX - 24 * (1 - k); cv.text(l, x, y, HV(56, 52), 'serif_black', col, a * k, 'l')
            if v: cv.text(v, x + c2, y, fit(v, 'sans_med', HV(46, 42), LW - c2), 'sans_med', CREAM, a * k, 'l')
            if mk == 'tick': tick(cv, x + c2 + (tw(v, 'sans_med', HV(46, 42)) + 50 if v else 24), y, HV(50, 46), GREEN, a, cl((t - at - .25) / .4))
            if mk == 'x': cross(cv, x + c2 + (tw(v, 'sans_med', HV(46, 42)) + 50 if v else 24), y, HV(50, 46), RED, a, cl((t - at - .25) / .4))
            if mk == 'q': cv.text('？', x + c2 + 6, y, HV(62, 58), 'serif_black', GOLD2, a * k, 'l')
            if j < len(R) - 1 and t > R[j + 1][0]: cv.box(LX, y + st / 2 - 1, LX + LW * on(t, R[j + 1][0], .5), y + st / 2 + 1, CREAM, a * .22)
    o = add(t0, t1, f, 'low' if len(R) < 3 else 'mid', src, name=R[0][1])
def bars(t0, t1, B, title, note=None, src=None, noteat=None):
    """按真实比例的横条：B = [(at, 名称, 数值文字, 数值, 颜色)]"""
    M = max(abs(b[3]) for b in B); st = HV(152, 142); y0 = LB - (112 if note else 46) - (len(B) - 1) * st
    def f(cv, t, a):
        cv.text(title, LX, y0 - HV(142, 132), fit(title, 'sans_med', HV(42, 38), LW), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, l, vs, v, col) in enumerate(B):
            at = min(at, max(t0 + .2, o['t1'] - need2(max(l, vs, key=len))))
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
        if title: cv.text(title, cx, HV(300, 110), HV(42, 38), 'sans_med', CREAM, a * on(t, t0))
        for j in range(n):                      # 弧线（节点框之间的可见段）
            at = N[(j + 1) % n][0] if j < n - 1 else ctr[0]; k = on(t, at, .6)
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
def beam(t0, t1, short, surplus, foot):
    """天平：左盘保费，右盘赔款 + 费用；先不够（右沉），后有剩（左沉）"""
    cx, cy, R = HV(540, 960), HV(600, 300), HV(330, 440); dr = HV(210, 190)
    def f(cv, t, a):
        th = 9 * eio((t - short) / .9) - 18 * eio((t - surplus) / 1.0); r = math.radians(th); k = on(t, t0, .6)
        cv.poly([(cx, cy), (cx, cy + HV(430, 390))], CREAM, a * k * .8, 7); cv.box(cx - 110, cy + HV(430, 390), cx + 110, cy + HV(438, 398), CREAM, a * k * .8, 4)
        A = (cx - R * math.cos(r), cy - R * math.sin(r)); B = (cx + R * math.cos(r), cy + R * math.sin(r)); cv.poly([A, B], GOLD, a * k, 9); cv.dot(cx, cy, 14, GOLD2, a * k)
        for (x, y), s, col, amt in ((A, '保费', GOLD, 1), (B, '赔款 + 费用', BLUE, 1)):
            for s2 in (-1, 1): cv.poly([(x, y), (x + s2 * 116, y + dr)], CREAM, a * k * .55, 2, rec=False)
            cv.poly([(x + 128 * math.cos(u), y + dr + 34 * math.sin(u)) for u in np.linspace(0, math.pi, 24)], CREAM, a * k * .85, fill=True)
            cv.box(x - 92, y + dr - 66, x + 92, y + dr, col, a * k * .92, 8); cv.text(s, x, y + dr - 33, fit(s, 'sans_bold', HV(40, 38), 172), 'sans_bold', (16, 18, 24), a * k, shadow=0)
        y = HV(1180, 812)
        if short < t: q = on(t, short + .4, .4) * (1 - cl((t - surplus + .1) / .3)); cv.text(foot[0], cx, y, HV(62, 60), 'serif_black', RED, a * q)
        if surplus < t: cv.text(foot[1], cx, y, HV(62, 60), 'serif_black', GOLD2, a * on(t, surplus + .5, .4))
    add(t0, t1, f, 'full', name='天平')
def pool(t0, t1, inat, outat, labat):
    x0, x1, y0, y1 = HV(150, 500), HV(930, 1420), HV(640, 330), HV(1130, 780)
    def f(cv, t, a):
        k = on(t, t0, .6); lv = y0 + 110 + 10 * math.sin(t * .9); lv = y1 - (y1 - lv) * eio((t - inat) / 1.6) if t > inat else y1
        X = np.linspace(x0 + 5, x1 - 5, 50); wv = [(x, lv + 6 * math.sin(x * .018 + t * 2.1) + 4 * math.sin(x * .031 - t * 1.6)) for x in X]
        if t > inat: cv.poly(wv + [(x1 - 5, y1 - 4), (x0 + 5, y1 - 4)], (74, 128, 176), a * k * .78, fill=True); cv.poly(wv, (170, 210, 240), a * k, 4, rec=False)
        cv.poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], CREAM, a * k, 5)
        if t > inat:
            q = on(t, inat); xi = x0 + 90
            for j in range(5): u = (t * .9 + j / 5) % 1; yy = y0 - 150 + (lv - y0 + 150) * u * u; cv.dot(xi, yy, 13, GOLD2, a * q * cl(u * 6) * cl((1 - u) * 8))
            cv.text('新客户交保费', xi + 40, y0 - HV(96, 80), HV(44, 40), 'sans_bold', GOLD2, a * q, 'l')
        if t > outat:
            q = on(t, outat); yo = y1 - 60; cv.box(x1 - 3, yo - 16, x1 + 26, yo + 16, CREAM, a * q)
            for j in range(4): u = (t * .8 + j / 4) % 1; cv.dot(x1 + 34 + 60 * u, yo + 170 * u * u, 12, BLUE, a * q * cl(u * 6) * cl((1 - u) * 6))
            cv.text('老客户领赔款', x1 - 14, y1 + HV(64, 58), HV(44, 40), 'sans_bold', BLUE, a * q, 'r')
        if t > labat: q = on(t, labat, .5); cv.text('浮存金', (x0 + x1) / 2, HV(890, 560), HV(120, 116), 'serif_black', WHITE, a * q); cv.text('Float', (x0 + x1) / 2, HV(990, 656), HV(64, 60), 'corm_med', GOLD2, a * q)
    add(t0, t1, f, 'full', name='水池')
def cols(t0, t1, C, title, unit, src=None, note=None, zero=True):
    """竖柱（可有负值）：C = [(at, 年, 数值文字, 数值, 颜色)]"""
    M = max(max(c[3] for c in C), 0); m = min(min(c[3] for c in C), 0); n = len(C); x0, w = HV(130, 420), HV(820, 1080); yt, yb = HV(520, 270), HV(1180, 752); sc = (yb - yt) / (M - m); zy = yb + m * sc; bw = min(w / n * .5, 190)
    def f(cv, t, a):
        cv.text(title, HV(540, 960), HV(350, 130), HV(50, 46), 'sans_bold', CREAM, a * on(t, t0)); cv.box(x0, zy - 1, x0 + w, zy + 2, CREAM, a * .5)
        for j, (at, l, vs, v, col) in enumerate(C):
            x = x0 + w * (j + .5) / n; cv.text(l, x, (zy + 44) if v >= 0 else zy - 44, HV(42, 38), 'sans_med', CREAM, a * on(t, t0 + .1 * j))
            if t > at:
                k = eo((t - at) / .8); y = zy - v * sc * k; cv.box(x - bw / 2, min(y, zy), x + bw / 2, max(y, zy), col, a, 6); cv.text(vs, x, y + (-52 if v >= 0 else 52), HV(68 if n < 4 else 60, 72), 'oswald', col, a * on(t, at))
        if note: cv.text(note, HV(540, 960), HV(1300, 876), fit(note, 'sans_med', HV(38, 34), HV(960, 1500)), 'sans_med', GOLD2, a * on(t, C[-1][0] + .6))
    add(t0, t1, f, 'full', src, name=title)

# ---------------------------------------------------------------- 本期专用
MK = json.load(open('work/doc_marks.json')) if os.path.exists('work/doc_marks.json') else {}
def doc(t0, t1, n, at, en, zh, src, zhat=None, who=None, ez=None, zz=None, sel=None):
    """文件原页：标亮扫过，原句大字与译文放在留空的那一侧（竖版下方、横版左侧）"""
    R = MK[n]['h' if HZ else 'v']; R = R if sel is None else [R[k] for k in sel]; x, w = HV(60, 72), HV(960, 690); ez, zz = ez or HV(54, 50), zz or HV(48, 44)
    L = wrap_en(en, 'corm_med', ez, w) if en else []; Z = wrap_zh(zh, 'serif_semi', zz, w); hh = len(L) * ez * 1.16 + (34 if L else 0) + len(Z) * zz * 1.44 + (58 if who else 0); y0 = HV(1160, 500) - hh / 2; za = zhat or at + .5
    def f(cv, t, a):
        for j, r in enumerate(R):
            k = cl((t - at - .42 * j) / .42)
            if k and cv.im is not None:
                X1 = int(r[0] + (r[2] - r[0]) * k); q = cv.im[r[1]:r[3], r[0]:X1]
                if q.size: q[:] = (q * (1 - a) + q * np.array([1.0, .86, .36]) * a).astype(np.uint8)
        y = y0 + ez / 2
        for j, l in enumerate(L): cv.text(l, x, y + j * ez * 1.16, ez, 'corm_med', WHITE, a * on(t, at + .1 + .08 * j, .4), 'l')
        y = y0 + len(L) * ez * 1.16 + (34 if L else 0) + zz / 2; k = on(t, za, .5)
        if L: cv.box(x, y - zz / 2 - 24, x + 84 * k, y - zz / 2 - 20, GOLD, a)
        for j, l in enumerate(Z): cv.text(l, x, y + j * zz * 1.44, zz, 'serif_semi', GOLD2, a * on(t, za + .08 * j, .4), 'l')
        if who: cv.text(who, x, y + len(Z) * zz * 1.44 + 8, HV(34, 30), 'sans_med', (206, 204, 198), a * on(t, za + .3), 'l')
    o = add(t0, t1, f, 'doc', src, name='文件'); return o
def words(t0, t1, L, title=None, src=None, sz=None, strike=None):
    """一行词逐个亮起；strike = 时刻：逐个划掉"""
    n = len(L); y = LB - HV(120, 110); cw = LW / n
    def f(cv, t, a):
        if title: cv.text(title, LX, y - HV(104, 96), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, s) in enumerate(L):
            at = min(at, max(t0 + .2, o['t1'] - need2(s))); k = on(t, at, .35); z = fit(s, 'serif_black', sz or HV(68, 66), cw - 24)
            if k:
                cv.box(LX + j * cw, y + HV(54, 50), LX + j * cw + (cw - 24) * k, y + HV(58, 54), GOLD, a); cv.text(s, LX + j * cw, y + 10 * (1 - k), z, 'serif_black', CREAM, a * k, 'l')
                if strike and t > strike + .25 * j: q = on(t, strike + .25 * j, .35); cv.line((LX + j * cw - 6, y + 2), (LX + j * cw - 6 + (tw(s, 'serif_black', z) + 12) * q, y + 2), RED, a, 7, rec=False)
    o = add(t0, t1, f, 'low', src, name=L[0][1])
def say(t0, t1, zh, src, at=None, sz=None, scr='low'):
    """中文原话：引号大字 + 出处（没有英文原文的话）"""
    z = sz or HV(66, 62); L = wrap_zh(zh, 'serif_black', z, LW); lh = z * 1.42; at = at or t0; y0 = LB - 96 - (len(L) - 1) * lh
    def f(cv, t, a):
        bar_v(cv, LX, y0 - z * .7, y0 - z * .7 + (len(L) * lh + 70) * on(t, at - .1, .5), a)
        for j, l in enumerate(L): k = on(t, at + .12 * j, .45); cv.text(l, LX + 32 - 20 * (1 - k), y0 + j * lh, z, 'serif_black', GOLD2, a * k, 'l')
        cv.text('—— ' + src, LX + 32, y0 + (len(L) - 1) * lh + z * .62 + 36, HV(36, 32), 'sans_med', (206, 204, 198), a * on(t, at + .35), 'l')
    add(t0, t1, f, scr, name='原话')
def tline(t0, t1, P, title=None, src=None, note=None):
    """时间轴：P = [(at, 年, 一行, 二行, 颜色)]"""
    n = len(P); x0, x1 = HV((185, 895), (400, 1520)); y = HV(860, 470); X = [x0 + (x1 - x0) * (j / (n - 1) if n > 1 else .5) for j in range(n)]
    def f(cv, t, a):
        if title: cv.text(title, W / 2, HV(420, 170), HV(48, 46), 'sans_bold', CREAM, a * on(t, t0))
        cv.box(X[0] - 60, y - 2, X[0] - 60 + (X[-1] - X[0] + 120) * on(t, t0, .8), y + 2, CREAM, a * .4)
        for j, (at, Y, l1, l2, col) in enumerate(P):
            k = on(t, at, .4)
            if not k: continue
            pu = max(0, 1 - (t - at) / .7); cv.dot(X[j], y, 16 + 22 * pu, col, a * (1 - .5 * pu)); w = (X[1] - X[0]) - 24 if n > 1 else 900
            cv.text(Y, X[j], y - HV(96, 92), fit(Y, 'oswald', HV(82, 88), w), 'oswald', col, a * k); cv.text(l1, X[j], y + HV(82, 78), fit(l1, 'serif_black', HV(54, 54), w), 'serif_black', CREAM, a * k); l2 and cv.text(l2, X[j], y + HV(150, 144), fit(l2, 'sans_med', HV(38, 36), w), 'sans_med', GREY, a * k)
        if note and t > note[0]: cv.text(note[1], W / 2, HV(1200, 790), fit(note[1], 'serif_black', HV(60, 58), HV(940, 1500)), 'serif_black', GOLD2, a * on(t, note[0]))
    add(t0, t1, f, 'full', src, name=title or P[0][2])
NM = ('王传福', '李录', '芒格', '巴菲特')
def two(t0, t1, A, B, src=None):
    """两张并排的卡：A/B = (at, 小标题, 大字, 颜色)；大字为空则留白"""
    cw, ch = HV((430, 430), (640, 380)); X = HV((310, 770), (600, 1320)); cy = HV(800, 470)
    def f(cv, t, a):
        for x, (at, s, b, col) in zip(X, (A, B)):
            k = on(t, at, .45)
            if not k: continue
            cv.box(x - cw / 2, cy - ch / 2, x + cw / 2, cy + ch / 2, (20, 25, 34), a * .88 * k, 18); cv.frame(x - cw / 2, cy - ch / 2, x + cw / 2, cy + ch / 2, col, a * k * .9, 18, 3); cv.text(s, x, cy - ch / 2 + 64, fit(s, 'sans_bold', HV(42, 42), cw - 40), 'sans_bold', CREAM, a * k); L = b.split('\n') if b else []; z = min(fit(l, 'serif_black', HV(62, 66), cw - 50) for l in L) if L else 0
            for j, l in enumerate(L): cv.text(l, x, cy + 40 + (j - (len(L) - 1) / 2) * z * 1.45, z, 'serif_black', col, a * on(t, at + .25 + .1 * j))
    add(t0, t1, f, 'full', src, name=A[1])
def ask(t0, t1, Q, src=None):
    """问题逐条浮出，居中：Q = [(at, 字, 颜色)]"""
    st = HV(190, 170); y0 = HV(840, 480) - (len(Q) - 1) * st / 2
    def f(cv, t, a):
        for j, (at, s, col) in enumerate(Q):
            k = on(t, at, .6); cv.text(s, W / 2, y0 + j * st + 12 * (1 - k), fit(s, 'serif_black', HV(84, 88), HV(960, 1500)), 'serif_black', col, a * k)
            if j and k: cv.box(W / 2 - 60 * k, y0 + (j - .5) * st - 1, W / 2 + 60 * k, y0 + (j - .5) * st + 1, GOLD, a * .8)
    add(t0, t1, f, 'full', src, name=Q[0][1])

FOUR = ('看得懂', '前景好', '人可靠', '价格诱人')
def crit(t0, t1, hot=(), ats=None, sub=None, title=None, all_=None, src=None, big=False):
    """贯穿全片的那张单子：四个条件。hot = 亮着的条；ats = 各条出现的时刻；all_ = 依次打勾的时刻；big = 居中整屏"""
    cw = (HV(936, 1010) if not big else HV(936, 1500)) / 4; x0 = LX if not big else HV(72, 210); y = LB - HV(170, 160) if not big else HV(800, 500); h = HV(200, 170) if not big else HV(250, 250)
    def f(cv, t, a):
        if title: cv.text(title, x0, y - h / 2 - HV(62, 54), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, s in enumerate(FOUR):
            at = ats[j] if ats else t0 + .08 * j; k = on(t, at, .45); hi = j in hot; x = x0 + j * cw; w = cw - HV(16, 20); g = GOLD if hi else CREAM; q = a * k * (1 if hi or not hot else .42)
            if not k: continue
            cv.box(x, y - h / 2, x + w, y + h / 2, (34, 29, 18) if hi else (18, 22, 30), a * k * .86, 14); cv.frame(x, y - h / 2, x + w, y + h / 2, g, q, 14, 4 if hi else 2)
            cv.text(str(j + 1), x + w / 2, y - h * .22, HV(56, 52) if not big else HV(66, 72), 'oswald', GOLD2 if hi or not hot else GREY, q); z = fit(s, 'serif_black', HV(54, 50) if not big else HV(56, 66), w - 18); cv.text(s, x + w / 2, y + h * .19, z, 'serif_black', CREAM, q)
            if all_ and t > all_ + .22 * j: tick(cv, x + w - 30, y - h / 2 + 32, 34, GREEN, a, cl((t - all_ - .22 * j) / .35))
        if sub: cv.text(sub[1], x0, y + h / 2 + HV(66, 56), fit(sub[1], 'serif_black', HV(54, 50), cw * 4), 'serif_black', GOLD2, a * on(t, sub[0]), 'l')
    o = add(t0, t1, f, 'mid' if not big else 'full', src, name='四个条件'); return o
def flow(t0, t1, ins, hub, outs=None, askat=None, q='下一块钱，放到哪儿？', src=None):
    """钱的流向：左边（上边）各家公司 → 奥马哈 → 右边（下边）新去处"""
    n = len(ins); m = len(outs or [])
    if HZ: PI = [(330, 270 + 150 * (j + .5) * 4 / n) for j in range(n)]; C = (960, 570); PO = [(1590, 270 + 150 * (j + .5) * 4 / m) for j in range(m)] if m else []
    else: PI = [(72 + 936 * (j + .5) / n, 470) for j in range(n)]; C = (540, 800); PO = [(72 + 936 * (j + .5) / m, 1130) for j in range(m)] if m else []
    bw, bh = HV(936 / max(n, 1) - 18, 300), HV(110, 92); bo = HV(936 / max(m, 1) - 18, 300); hw, hh = HV(330, 340), HV(130, 140)
    def link(cv, t, at, A, B, a, col):
        k = on(t, at, .6)
        if not k: return
        if HZ: P0, P1 = (A[0] + bw / 2 + 8, A[1]), (B[0] - (hw / 2 if B is C else bo / 2) - 10, B[1])
        else: P0, P1 = (A[0], A[1] + bh / 2 + 8 if A is not C else A[1] + hh / 2 + 8), (B[0], B[1] - (hh if B is C else bh) / 2 - 10)
        if A is C and HZ: P0 = (C[0] + hw / 2 + 8, C[1])
        def bz(u):
            c0, c1 = (((P0[0] + P1[0]) / 2, P0[1]), ((P0[0] + P1[0]) / 2, P1[1])) if HZ else ((P0[0], (P0[1] + P1[1]) / 2), (P1[0], (P0[1] + P1[1]) / 2)); v = 1 - u
            return tuple(v ** 3 * P0[i] + 3 * v * v * u * c0[i] + 3 * v * u * u * c1[i] + u ** 3 * P1[i] for i in (0, 1))
        Q = [bz(u) for u in np.linspace(0, k, 30)]; cv.poly(Q, col, a * .55, 3)
        for i in range(3):
            u = (t * .45 + i / 3 + A[1] * .013) % 1
            if u < k: x, y = bz(u); cv.dot(x, y, 9, GOLD2, a * min(1, u * 6, (1 - u) * 6))
    def f(cv, t, a):
        for (at, s), P in zip(ins, PI):
            k = on(t, at, .4); link(cv, t, at + .25, P, C, a, GOLD)
            if k: cv.box(P[0] - bw / 2, P[1] - bh / 2, P[0] + bw / 2, P[1] + bh / 2, (18, 22, 30), a * .88 * k, 12); cv.frame(P[0] - bw / 2, P[1] - bh / 2, P[0] + bw / 2, P[1] + bh / 2, CREAM, a * .6 * k, 12, 2); cv.text(s, *P, fit(s, 'serif_black', HV(46, 46), bw - 18), 'serif_black', CREAM, a * k)
        for (at, s), P in zip(outs or [], PO):
            k = on(t, at, .4); link(cv, t, at - .15, C, P, a, GOLD2)
            if k: cv.box(P[0] - bo / 2, P[1] - bh / 2, P[0] + bo / 2, P[1] + bh / 2, (34, 29, 18), a * .9 * k, 12); cv.frame(P[0] - bo / 2, P[1] - bh / 2, P[0] + bo / 2, P[1] + bh / 2, GOLD, a * k, 12, 3); cv.text(s, *P, fit(s, 'serif_black', HV(46, 46), bo - 18), 'serif_black', GOLD2, a * k)
        k = on(t, hub, .5)
        if k: cv.box(C[0] - hw / 2, C[1] - hh / 2, C[0] + hw / 2, C[1] + hh / 2, (40, 33, 18), a * .95 * k, 18); cv.frame(C[0] - hw / 2, C[1] - hh / 2, C[0] + hw / 2, C[1] + hh / 2, GOLD2, a * k, 18, 4); cv.text('奥马哈', C[0], C[1] - HV(22, 24), HV(62, 62), 'serif_black', GOLD2, a * k); cv.text('伯克希尔', C[0], C[1] + HV(38, 38), HV(34, 32), 'sans_med', CREAM, a * k)
        if askat and t > askat: cv.text(q, *HV((540, 1130), (1500, 570)), fit(q, 'serif_black', HV(80, 62), HV(940, 600)), 'serif_black', WHITE, a * on(t, askat))
    o = add(t0, t1, f, 'full', src, name='钱的流向'); return o
def _perf():
    import re as R; T = open('research/raw/ltr2025.txt').read(); B, P = [], []
    for y in range(1965, 2026):
        m = R.search(rf'^\s*{y} [. ]+\s+(\(?[\d.]+\)?)%?\s+(\(?[\d.]+\)?)', T, R.M); g = [(-1 if '(' in v else 1) * float(v.strip('()')) / 100 for v in m.groups()]; B.append(g[0]); P.append(g[1])
    return np.cumprod([1] + [1 + x for x in B]), np.cumprod([1] + [1 + x for x in P])
def race(t0, t1, go, end, lab, src):
    """一美元，从 1964 年底滚到 2025 年底：按年报逐年涨幅画，同一把尺子"""
    B, P = _perf(); B = B * 60994 / B[-1]; P = P * 461 / P[-1]; x0, x1, y0, y1 = HV((110, 772, 560, 1130), (240, 1400, 230, 790)); X = np.linspace(x0, x1, 62); fy = lambda v: y1 - (y1 - y0) * v / 61000
    def f(cv, t, a):
        cv.text('1964 年底的一美元', HV(540, 960), HV(400, 150), HV(54, 50), 'serif_black', CREAM, a * on(t, t0)); cv.box(x0, y1 + 3, x1, y1 + 5, CREAM, a * .5)
        for Y in (1965, 1985, 2005, 2025): cv.text(str(Y), X[Y - 1964], y1 + HV(48, 42), HV(38, 34), 'oswald', GREY, a * on(t, t0 + .2))
        u = eio((t - go) / (end - go)) * 61; n = int(u)
        def tip(A): return A[n] + (A[min(n + 1, 61)] - A[n]) * (u - n)
        for A, col, th in ((P, BLUE, 5), (B, GOLD2, 7)):
            Q = [(X[j], fy(A[j])) for j in range(n + 1)]
            if u > n: Q.append((X[n] + (X[min(n + 1, 61)] - X[n]) * (u - n), fy(tip(A))))
            if len(Q) > 1: cv.poly(Q, col, a, th); cv.dot(*Q[-1], 10, col, a)
        if t > lab[0]: cv.text('标普 500', x1 + 22, y1 - HV(76, 62), HV(36, 34), 'sans_bold', BLUE, a * on(t, lab[0]), 'l'); cv.text('约 $460', x1 + 22, y1 - HV(22, 14), HV(58, 58), 'oswald', BLUE, a * on(t, lab[0]), 'l')
        if t > lab[1]: cv.text('伯克希尔', x1 + 22, y0 + 6, HV(36, 34), 'sans_bold', GOLD2, a * on(t, lab[1]), 'l'); cv.text('约 $61,000', x1 + 22, y0 + HV(66, 66), fit('约 $61,000', 'oswald', HV(66, 72), HV(245, 460)), 'oswald', GOLD2, a * on(t, lab[1]), 'l')
    o = add(t0, t1, f, 'full', src, name='一美元'); return o
def donut(t0, t1, A, B, title, src):
    """两份：A/B = (at, 占比, 数字, 说明, 颜色)"""
    cx, cy, R = HV((540, 800, 230), (700, 480, 215))
    def f(cv, t, a):
        k = on(t, t0, .5); cv.arc(cx, cy, R, 0, 360, CREAM, a * k * .18, 74); q = eio((t - A[0]) / .6); r = eio((t - B[0]) / .8); cv.arc(cx, cy, R, 0, 360 * A[1] * q, A[4], a, 74); cv.arc(cx, cy, R, 360 * A[1] + 2, 360 * A[1] + 2 + (360 * B[1] - 4) * r, B[4], a, 74)
        for i, z in enumerate(title.split('|')): cv.text(z, cx, cy + (i - .5) * HV(56, 52), HV(44, 40), 'serif_black', CREAM, a * k)
        for z, (x, y) in ((A, HV((90, 1170), (1050, 380))), (B, HV((560, 1170), (1050, 590)))):
            if t > z[0]: cv.text(z[2], x, y, HV(96, 96), 'oswald', z[4], a * on(t, z[0]), 'l'); cv.text(z[3], x, y + HV(84, 78), HV(38, 38), 'sans_bold', CREAM, a * on(t, z[0] + .15), 'l')
    o = add(t0, t1, f, 'full', src, name=title); return o
def dates(t0, t1, L, at2=None):
    """生卒年：两行，居中偏下"""
    def f(cv, t, a):
        for j, (at, n, y) in enumerate(L):
            k = on(t, at, .9); X = HV((285, 795), (480, 1440))[j]; Y = HV(1220, 822); cv.text(n, X, Y, HV(52, 56), 'serif_black', CREAM, a * k); cv.text(y, X, Y + HV(72, 72), HV(50, 50), 'oswald', GOLD2, a * k, tr=.04)
    o = add(t0, t1, f, 'dates', name='生卒年'); return o
