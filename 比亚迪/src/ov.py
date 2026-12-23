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
        c = [x for x in cuts if x > max(a['t9'] - .12, a['t0'] + .5)]      # 字只属于它那张画面：到下一次切镜头为止
        if c: a['t1'] = min(a['t1'], max(a['t9'], c[0] + .12))
def fit(s, fnt, sz, w, tr=0):
    while sz > 20 and tw(s, fnt, sz, tr) > w: sz -= 2
    return sz
def on(t, at, d=.35): return eo((t - at) / d) if t > at else 0.0
NOB = '，。、：；！？”’）》…—·%'; NOE = '“‘（《$'
BR = ('这个人不想卖掉|自己的公司', '五年、十年以后|这些汽车公司')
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
    if note: yb = min(yb, yn - z * (.62 if fnt == 'oswald' else .55) - 22)
    ys = min(ys, yb - z * (.64 if fnt == 'oswald' else .56) - 22)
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
def years(t0, t1, lit, lab, amt=None, big=None):
    """1951 · 1976 · 1996：lit/amt 各三个时刻"""
    cw = LW / 3; y = LB - HV(230, 214)
    def f(cv, t, a):
        for j, Y in enumerate(('1951', '1976', '1996')):
            k = on(t, lit[j], .4); x = LX + j * cw; hot = math.exp(-max(t - lit[j], 0) * 2.2) if t > lit[j] else 0
            cv.box(x, y - 76, x + (cw - 34) * k, y - 71, GOLD, a)
            cv.text(Y, x, y, HV(104, 104) * (1 + .06 * hot), 'oswald', GOLD2 if k > .3 else GREY, a * (.30 + .70 * k), 'l')
            if k: cv.text(lab[j], x, y + HV(92, 88), HV(42, 38), 'sans_med', CREAM, a * k, 'l')
            if amt and t > amt[0][j]: q = on(t, amt[0][j], .4); cv.text(amt[1][j], x, y + HV(166, 158), fit(amt[1][j], 'serif_black', HV(60, 58), cw - 20), 'serif_black', GOLD2, a * q, 'l')
        if big and t > big[0]: q = on(t, big[0], .3); cv.text(big[1], LX, y - HV(190, 180), HV(120, 116), 'serif_black', WHITE, a * q, 'l')
    add(t0, t1, f, 'mid', name='三个年份')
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
def lamps(t0, t1, L):
    """两盏灯：[(at, 字, 状态 on/q)]"""
    cx = (LX + LW * .25, LX + LW * .75) if not HZ else (LX + 230, LX + 720); y = LB - HV(250, 236)
    def f(cv, t, a):
        for x, (at, s, st) in zip(cx, L):
            k = on(t, at, .5); g = GOLD2 if st == 'on' else GREY
            if st == 'on' and k:
                for r, q in ((120, .06), (86, .10), (62, .16)): cv.dot(x, y, r, GOLD, a * k * q)
            cv.dot(x, y, 40, g, a * (.18 + .82 * k if st == 'on' else .35 * max(k, .4))); cv.arc(x, y, 50, 0, 360, g, a * (.4 + .6 * k), 4)
            if k: cv.text(s, x, y + HV(120, 112), HV(68, 64), 'serif_black', CREAM, a * k); (tick(cv, x, y, 44, (30, 24, 14), a, cl((t - at - .3) / .4)) if st == 'on' else cv.text('？', x + 12, y, 60, 'serif_black', WHITE, a * k))
    add(t0, t1, f, 'low', name=L[0][1])
def ring(t0, t1, a13, a12, lab):
    cx, cy, R = HV(540, 960), HV(720, 430), HV(250, 235)
    def f(cv, t, a):
        k = on(t, t0, .6); fr = eio((t - a13) / 1.0) / 3 + eio((t - a12) / 2.0) / 6
        cv.arc(cx, cy, R, 0, 360, CREAM, a * k * .22, 46); cv.arc(cx, cy, R, 0, 360 * fr, GOLD, a, 46)
        if t > a13: s = '1/3' if t < a12 + 1.2 else '约 1/2'; ht = a13 if t < a12 + 1.2 else a12 + 1.2; cv.text(s, cx, cy - 16, HV(130, 124), 'oswald', GOLD2, a * on(t, ht)); cv.text('GEICO 股份', cx, cy + 74, HV(38, 36), 'sans_med', CREAM, a * k)
        y = HV(1110, 790)
        for at, en, s in lab:
            if at < t < en: q = min(on(t, at), cl((en - t) / .25)); cv.text(s, cx, y, HV(58, 56), 'serif_black', CREAM, a * q)
    add(t0, t1, f, 'full', '资料：伯克希尔致股东信（1980、2018）', name='圆环')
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
NX, NY, NW, NH = HV((192, 540, 888), (400, 960, 1520)), HV(760, 480), HV(276, 340), HV(128, 132)
ND = dict(c=0, b=1, i=2)
def rel(t0, t1, at, ev, title=None, foot=None, src=None, hot=(), names=('客户', '经纪公司', '保险公司'), off=(), tagc=None):
    """关系图：客户 — 经纪公司 — 保险公司。at 三个节点出现时刻；ev = [(时刻, 'cb'/'bi'/'ib' 上弧, 'ic' 绕过中间的下弧, 字, 颜色[, 结束])]；hot = [(时刻, 节点, 颜色)]；off = [(时刻, 节点)] 淡掉"""
    def curve(p):
        a, b = NX[ND[p[0]]], NX[ND[p[1]]]; s = 1 if b > a else -1; dn = p in ('ic', 'ci'); q = .24 * NW
        x0, x1 = a + s * q, b - s * q; y = NY + (NH / 2 + 12) * (1 if dn else -1); h = HV(150, 150) if dn else -HV(112, 116); u = np.linspace(0, 1, 60)
        return np.stack([x0 + (x1 - x0) * u, y + h * 4 * u * (1 - u) * (1.0)], 1), y + h
    def f(cv, t, a):
        if title: cv.text(title, W / 2, HV(420, 158), fit(title, 'sans_bold', HV(46, 44), HV(940, 1400)), 'sans_bold', CREAM, a * on(t, t0))
        for e in ev:
            ta, p, s, col = e[:4]; te = e[4] if len(e) > 4 else 1e9; k = eo((t - ta) / .6) if t > ta else 0; q = a * cl((te - t) / .3)
            if not k or q <= 0: continue
            P, yl = curve(p); n = max(3, int(60 * k)); cv.poly(P[:n], col, q, 5); u, v = P[n - 3], P[n - 1]; L = math.hypot(*(v - u)) or 1; d = (v - u) / L; m = np.array([-d[1], d[0]])
            cv.poly([v + d * 16, v - d * 10 + m * 13, v - d * 10 - m * 13], col, q, fill=True)
            if k > .95:
                for j in range(3): w = ((t - ta) * .55 + j / 3) % 1; c = P[int(w * 59)]; cv.dot(c[0], c[1], 8, WHITE, q * .85 * cl(w * 6) * cl((1 - w) * 6))
            mid = (P[0][0] + P[-1][0]) / 2; cv.text(s, mid, yl + (HV(46, 44) if p in ('ic', 'ci') else -HV(42, 40)), HV(46, 44), 'serif_black', col, q * on(t, ta + .15))
        for j, x in enumerate(NX):
            k = on(t, at[j], .45); z = 1 - .72 * max([on(t, o[0], .6) for o in off if o[1] == j] + [0]); hc = [h for h in hot if h[1] == j and t > h[0]]; col = hc[-1][2] if hc else GOLD; hk = on(t, hc[-1][0], .4) if hc else 0
            if not k: continue
            cv.box(x - NW / 2, NY - NH / 2, x + NW / 2, NY + NH / 2, (18, 22, 30), a * .86 * k, 14)
            if hk: cv.box(x - NW / 2, NY - NH / 2, x + NW / 2, NY + NH / 2, col, a * .30 * hk * z, 14)
            cv.frame(x - NW / 2, NY - NH / 2, x + NW / 2, NY + NH / 2, col, a * k * z, 14, 3 + int(2 * hk)); cv.text(names[j], x, NY, fit(names[j], 'serif_black', HV(52, 56), NW - 24), 'serif_black', CREAM, a * k * z)
        for F in (foot or []):
            fa, s, col = F[:3]; fe = F[3] if len(F) > 3 else 1e9
            if fa < t < fe: cv.text(s, W / 2, HV(1180, 806), fit(s, 'serif_black', HV(60, 60), HV(950, 1500)), 'serif_black', col, a * min(on(t, fa), cl((fe - t) / .25)))
    return add(t0, t1, f, 'full', src, name='关系图')

# ---------------------------------------------------------------- 比亚迪一期专用
from datetime import date
RAW = json.load(open('work/data/raw.json')); SPLIT = '2025-06-10'                       # 2025-06-10 起一股拆三股：之后的价格 ×3，统一成拆股以前的口径
PX = [(date.fromisoformat(d).toordinal(), v[1] * (3 if d >= SPLIT else 1), v[2] * (3 if d >= SPLIT else 1), v[3] * (3 if d >= SPLIT else 1)) for d, v in RAW]
def day(s): return date.fromisoformat(s).toordinal()
def price(t0, t1, d0, d1, ta, tb, ymax, marks, xs, title, src='资料：港交所行情，收盘价与盘中高低价', hline=None, foot=None, ymin=0, box=None):
    """股价线：ta→tb 之间从左画到右。marks = [(at, 日期, 价格, 文字, 'l/r/a/b', 颜色)]；xs = [(日期, 横轴字)]；hline = (at, 价格, 文字)"""
    Q = [q for q in PX if day(d0) <= q[0] <= day(d1)]; st = max(1, len(Q) // 420); K = {day(m[1]) for m in marks}; Q = [q for j, q in enumerate(Q) if j % st == 0 or q[0] in K or j == len(Q) - 1]
    x0, x1, y0, y1 = box or HV((96, 984, 500, 1150), (220, 1700, 250, 760)); D0, D1 = day(d0), day(d1)
    X = lambda d: x0 + (x1 - x0) * (d - D0) / (D1 - D0); Y = lambda v: y1 - (y1 - y0) * (v - ymin) / (ymax - ymin)
    P = []; md = {day(m[1]): m[2] for m in marks}
    for q in Q: P.append((X(q[0]), Y(md.get(q[0], q[1]))))
    P = np.array(P)
    def f(cv, t, a):
        k = on(t, t0, .5); u = eio((t - ta) / (tb - ta)) if tb > ta else 1; n = max(2, int(round(len(P) * u)))
        cv.text(title, W / 2, HV(372, 158), fit(title, 'sans_bold', HV(48, 46), HV(940, 1400)), 'sans_bold', CREAM, a * k)
        cv.box(x0, y1, x1, y1 + 2, CREAM, a * .5 * k)
        for d, s in xs: cv.text(s, X(day(d)), y1 + HV(42, 38), HV(36, 32), 'oswald', GREY, a * k)
        if hline and t > hline[0]:
            q = on(t, hline[0], .6); yh = Y(hline[1])
            for j in range(int((x1 - x0) * q / 26)): cv.box(x0 + j * 26, yh - 2, x0 + j * 26 + 14, yh + 1, GOLD2, a * .9)
            cv.text(hline[2], x0 + 8, yh - HV(34, 32), HV(38, 34), 'sans_bold', GOLD2, a * q, 'l')
        if t > ta:
            G = P[:n]; cv.poly(np.vstack([G, [(G[-1][0], y1), (G[0][0], y1)]]), GOLD, a * .13, fill=True); cv.poly(G, GOLD, a, HV(5, 5)); hot = G[-1]
            if u < 1: cv.dot(hot[0], hot[1], 9, WHITE, a)
        for at, d, v, s, pos, col in marks:
            if t < at: continue
            q = on(t, at, .35); x, y = X(day(d)), Y(v); z = HV(72, 72); pu = max(0, 1 - (t - at) / .6); cv.dot(x, y, 11 + 16 * pu, col, a * (1 - .6 * pu)); g = 26
            if pos == 'r': cv.text(s, x + g, y, z, 'oswald', col, a * q, 'l')
            elif pos == 'l': cv.text(s, x - g, y, z, 'oswald', col, a * q, 'r')
            elif pos == 'a': cv.text(s, x, y - 62, z, 'oswald', col, a * q)
            elif pos == 'br': cv.text(s, x - 8, y + 66, z, 'oswald', col, a * q, 'l')
            elif pos == 'al': cv.text(s, x + 14, y - 62, z, 'oswald', col, a * q, 'r')
            else: cv.text(s, x, y + 62, z, 'oswald', col, a * q)
        for F in foot or []:
            fa, s, col = F[:3]; fe = F[3] if len(F) > 3 else 1e9
            if fa < t < fe: cv.text(s, W / 2, HV(1296, 878), fit(s, 'serif_black', HV(60, 54), HV(950, 1500)), 'serif_black', col, a * min(on(t, fa), cl((fe - t) / .2)))
    return add(t0, t1, f, 'full', src, name=title)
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
def loop4(t0, t1, at, ed, off=None, ctr=None, foot=None, sub=('比亚迪创始人', '投资人', '伯克希尔副董事长', '伯克希尔董事长')):
    """四个人：左上王传福 → 右上李录 → 右下芒格 → 左下巴菲特；ed = [(时刻, 起, 止, 字)]；off = 时刻：芒格、巴菲特淡下去"""
    cx, cy = HV((540, 850), (960, 500)); dx, dy = HV((290, 330), (520, 215)); bw, bh = HV((330, 160), (360, 150)); C = [(cx - dx, cy - dy), (cx + dx, cy - dy), (cx + dx, cy + dy), (cx - dx, cy + dy)]
    def f(cv, t, a):
        for ta, i, j, s in ed:
            k = eo((t - ta) / .6) if t > ta else 0
            if not k: continue
            (x0, y0), (x1, y1) = C[i], C[j]; q = a * (.45 if off and t > off else 1)
            if abs(y0 - y1) < 2: sg = 1 if x1 > x0 else -1; A, B = (x0 + sg * (bw / 2 + 12), y0), (x1 - sg * (bw / 2 + 14), y1); cv.arrow(*A, *B, GOLD, q, 5, k, 18); cv.text(s, (A[0] + B[0]) / 2, y0 + (HV(-46, -46) if y0 < cy else HV(46, 46)), fit(s, 'sans_bold', HV(38, 42), abs(B[0] - A[0]) + HV(60, 0)), 'sans_bold', GOLD2, q * k)
            elif abs(x0 - x1) < 2: sg = 1 if y1 > y0 else -1; A, B = (x0, y0 + sg * (bh / 2 + 12)), (x1, y1 - sg * (bh / 2 + 14)); cv.arrow(*A, *B, GOLD, q, 5, k, 18); cv.text(s, x0 + (-1 if x0 > cx else 1) * 26, cy + (1 if x0 > cx else -1) * HV(105, 38), HV(38, 42), 'sans_bold', GOLD2, q * k, 'r' if x0 > cx else 'l')
            else:                                    # 对角线：一场讲座，虚线，中间让出文字
                u0, u1 = HV((.30, .70), (.24, .76)); n = 26
                for m in range(int(n * k)):
                    g = u0 + (u1 - u0) * m / n
                    if HV(.42, .40) < g < HV(.58, .60): continue
                    cv.poly([(x0 + (x1 - x0) * g, y0 + (y1 - y0) * g), (x0 + (x1 - x0) * (g + .010), y0 + (y1 - y0) * (g + .010))], BLUE, q, 5, rec=False)
                if k > .95: L = math.hypot(x1 - x0, y1 - y0); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); m = np.array([-d[1], d[0]]); e = np.array([x0 + (x1 - x0) * (u1 + .02), y0 + (y1 - y0) * (u1 + .02)]); cv.poly([e + d * 18, e - d * 8 + m * 13, e - d * 8 - m * 13], BLUE, q, fill=True)
                cv.text(s, cx, cy, HV(44, 48), 'serif_black', BLUE, q * on(t, ta + .2))
        for j, (x, y) in enumerate(C):
            k = on(t, at[j], .45); z = 1 - (.72 * eio((t - off) / 1.6) if off and j > 1 and t > off else 0)
            if not k: continue
            pu = max(0, 1 - (t - at[j]) / .7); cv.box(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, (18, 22, 30), a * .9 * k, 16); cv.box(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, GOLD, a * .35 * pu, 16); cv.frame(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, GOLD, a * k * z, 16, 3)
            cv.text(NM[j], x, y - 22, HV(62, 62), 'serif_black', CREAM, a * k * z); cv.text(sub[j], x, y + 42, fit(sub[j], 'sans_med', 32, bw - 20), 'sans_med', GREY, a * k * z)
        for F in foot or []:
            fa, s, col = F[:3]; fe = F[3] if len(F) > 3 else 1e9
            if fa < t < fe: cv.text(s, W / 2, HV(1330, 858), fit(s, 'serif_black', HV(56, 54), HV(950, 1500)), 'serif_black', col, a * min(on(t, fa), cl((fe - t) / .25)))
    add(t0, t1, f, 'full', name='四个人')
def split_line(t0, t1, sp, hand, jig):
    """一整条自动化产线 → 拆成一道一道手工工序"""
    n = 6; x0, w = HV((90, 900), (260, 1400)); y0, h = HV((640, 230), (330, 210)); cw = w / n
    def f(cv, t, a):
        k = on(t, t0, .5); g = HV(14, 22) * eo((t - sp) / .7); s = '整条自动化生产线' if t < sp else '拆成一道一道工序'
        cv.text(s, W / 2, y0 - HV(110, 92), HV(64, 60), 'serif_black', CREAM, a * k)
        for j in range(n):
            x = x0 + j * cw + g * (j - (n - 1) / 2); q = on(t, sp + .12 * j, .35); r = 0 if t < sp else 12
            cv.box(x, y0, x + cw + (0 if t < sp else -4), y0 + h, (58, 74, 96), a * k * .92, r)
            if t < sp: u = ((t - t0) * .5 + j * .37) % 1; cv.box(x0 + j * cw + cw * u * .8, y0 + h / 2 - 26, x0 + j * cw + cw * u * .8 + cw * .18, y0 + h / 2 + 26, GOLD2, a * k * .85, 5)
            else: cv.frame(x, y0, x + cw - 4, y0 + h, GOLD, a * q, 12, 3); cv.text(str(j + 1), x + cw / 2 - 2, y0 + h * .36, HV(76, 84), 'oswald', GOLD2, a * q); cv.text('人工', x + cw / 2 - 2, y0 + h * .76, HV(38, 40), 'sans_bold', CREAM, a * on(t, hand + .12 * j)); t > jig and cv.box(x + 14, y0 + h + 14, x + cw - 18, y0 + h + 22, BLUE, a * on(t, jig + .08 * j), 4)
        yy = y0 + h + HV(130, 100)
        if t < sp: cv.text('买不起', W / 2, yy, HV(84, 78), 'serif_black', RED, a * on(t, WT('c1e', '可他买不起')))
        elif t > hand: cv.text('改用人来做' if t < jig else '再配上自己做的夹具', W / 2, yy, HV(60, 58), 'serif_black', GOLD2 if t < jig else BLUE, a * on(t, hand if t < jig else jig))
    add(t0, t1, f, 'full', name='拆产线')
def share20(t0, t1, cut, sp):
    """王传福的股份：切下约 15%，再分成二十来份"""
    x0, w = HV((96, 888), (300, 1320)); y0, h = HV((760, 130), (400, 120)); c = w * .15
    def f(cv, t, a):
        k = on(t, t0, .5); q = eio((t - cut) / .7); z = eio((t - sp) / .8); cv.text('王传福自己的股份', W / 2, y0 - HV(130, 110), HV(56, 52), 'serif_black', CREAM, a * k)
        cv.box(x0, y0, x0 + w - c - 10 * q, y0 + h, (78, 92, 112), a * k * .95, 8); X = x0 + w - c; Y = y0 + HV(250, 200) * z; Wd = c + (w - c) * z; X = X + (x0 - X) * z
        if z < .02: cv.box(X, Y, X + c, Y + h, GOLD if q else (78, 92, 112), a * k, 8)
        else:
            u = Wd / 20
            for j in range(20): e = on(t, sp + .45 + .04 * j, .3); cv.box(X + j * u + 2, Y, X + (j + 1) * u - 2, Y + h * (1 - .25 * z), GOLD, a * (.55 + .45 * e), 5)
        if q: cv.text('约 15%', x0 + w, y0 + h + HV(66, 56), HV(76, 70), 'oswald', GOLD2, a * q * (1 - z), 'r')
        if t > sp: cv.text('分给二十来位高管和工程师', W / 2, Y + h + HV(90, 70), HV(58, 54), 'serif_black', GOLD2, a * on(t, sp + .5))
    add(t0, t1, f, 'full', '资料：《财富》，2009 年 4 月', name='分股份')
def batts(t0, t1, more):
    """一部大哥大配两三块电池轮换"""
    cy = HV(820, 480); X = HV((210, 480, 680, 880), (560, 880, 1110, 1340)); bw, bh = HV((130, 190), (140, 200))
    def f(cv, t, a):
        k = on(t, t0, .5); x = X[0]; cv.box(x - 70, cy - 190, x + 70, cy + 190, (64, 74, 90), a * k, 22); cv.frame(x - 70, cy - 190, x + 70, cy + 190, CREAM, a * k * .8, 22, 3); cv.box(x + 34, cy - 290, x + 52, cy - 188, CREAM, a * k * .8, 6); cv.box(x - 46, cy - 150, x + 46, cy - 80, (150, 178, 160), a * k * .85, 6)
        for r in range(4):
            for c in range(3): cv.box(x - 44 + c * 34, cy - 44 + r * 44, x - 44 + c * 34 + 24, cy - 44 + r * 44 + 26, CREAM, a * k * .55, 5)
        cv.text('大哥大', x, cy + 250, HV(46, 44), 'sans_bold', CREAM, a * k)
        for j, xx in enumerate(X[1:]):
            q = on(t, t0 + .5 if j == 0 else more + .35 * (j - 1), .4)
            if not q: continue
            cv.box(xx - bw / 2, cy - bh / 2, xx + bw / 2, cy + bh / 2, GOLD if j == 0 else (150, 130, 92), a * q, 12); cv.box(xx - 24, cy - bh / 2 - 16, xx + 24, cy - bh / 2, GOLD if j == 0 else (150, 130, 92), a * q, 4); lv = (.25 + .75 * ((t - t0) * .35 % 1)) if j else 1 - .6 * cl((t - t0) / 6)
            cv.box(xx - bw / 2 + 16, cy + bh / 2 - 16 - (bh - 32) * lv, xx + bw / 2 - 16, cy + bh / 2 - 16, (30, 34, 42), a * q * .55, 6); cv.text('用着' if j == 0 else '备用', xx, cy + 250, HV(46, 44), 'sans_bold', GOLD2 if j == 0 else CREAM, a * q)
    add(t0, t1, f, 'full', name='大哥大与电池')
def pie(t0, t1, a25, a10):
    cx, cy, R = HV((540, 760, 250), (960, 440, 225))
    def f(cv, t, a):
        k = on(t, t0, .5); fr = .25 * eio((t - a25) / .7); s = eio((t - a10) / .7); fr -= .15 * s
        cv.arc(cx, cy, R, 0, 360, CREAM, a * k * .20, 70); s and cv.arc(cx, cy, R, 36, 90, GOLD, a * .22, 70); cv.arc(cx, cy, R, 0, 360 * fr, GOLD, a, 70)
        v = '25%' if t < a10 else '≤10%'; cv.text(v, cx, cy - 6, HV(120, 112), 'oswald', GOLD2, a * on(t, a25 if t < a10 else a10)); cv.text('伯克希尔想买' if t < a10 else '王传福只肯放出', cx, HV(1160, 800), HV(60, 56), 'serif_black', CREAM, a * on(t, t0 + .1 if t < a10 else a10))
    add(t0, t1, f, 'full', '资料：《财富》，2009 年 4 月', name='25% 与 10%')
def dbl(t0, t1, ta, miss):
    """连着六年翻番：前五次做到，第六次落空（示意）"""
    n = 7; x0, w = HV((96, 888), (300, 1320)); y1, h = HV((1130, 600), (790, 520)); cw = w / n; V = [2 ** j / 64 for j in range(7)]
    def f(cv, t, a):
        cv.text('每年翻一番，连着六年', W / 2, HV(400, 150), HV(56, 52), 'serif_black', CREAM, a * on(t, t0)); cv.box(x0, y1, x0 + w, y1 + 2, CREAM, a * .5)
        for j in range(n):
            x = x0 + (j + .5) * cw; at = t0 + .2 if j == 0 else ta + (miss - ta - .3) * (j - 1) / 5 if j < 6 else miss; k = eo((t - at) / .4) if t > at else 0; b = cw * .32
            if not k: continue
            if j < 6: hh = max(V[j] * h, 6) * k; cv.box(x - b, y1 - hh, x + b, y1, GOLD, a, 5); j and cv.text('×2', x, y1 + HV(48, 42), HV(48, 46), 'oswald', GOLD2, a * k)
            else: cv.frame(x - b, y1 - V[6] * h, x + b, y1, RED, a * k * .9, 6, 3); cv.box(x - b, y1 - V[5] * h * k, x + b, y1, (120, 60, 52), a, 5); cross(cv, x, y1 + HV(48, 42), HV(44, 42), RED, a, cl((t - at) / .4))
    add(t0, t1, f, 'full', '示意图；说法见伯克希尔 2011 年股东会', name='翻番')
def blade(t0, t1, row):
    """刀片电池：一片长薄电芯 → 一片挨一片排进电池包（示意）"""
    x0, x1 = HV((110, 970), (330, 1590)); y0, y1 = HV((560, 1090), (270, 770)); n = 16
    def f(cv, t, a):
        k = on(t, t0, .5); q = eio((t - row) / 1.0); cv.text('刀片电池' if t < row else '一片挨一片，排进电池包', W / 2, HV(420, 160), HV(64, 60), 'serif_black', CREAM, a * k); g = (y1 - y0 - 30) / n
        if q: cv.frame(x0 - 16, y0 - 16, x1 + 16, y1 + 10, CREAM, a * q * .85, 16, 4)
        for j in range(n):
            at = row + .06 * abs(j - 7); z = on(t, at, .4) if j != 7 else 1; th = g - 7 if q else 0; ym = y0 + 8 + j * g; yy = ym if j != 7 else ym
            if j == 7: th = (g - 7) + 16 * (1 - q); cv.box(x0, yy - 8 * (1 - q), x0 + (x1 - x0) * k, yy - 8 * (1 - q) + th, GOLD, a, 5); cv.box(x0 + 4, yy, x0 + 26, yy + th * .5, GOLD2, a * k, 3)
            elif z: cv.box(x0, yy, x1, yy + g - 7, (150, 128, 88) if j % 2 else (176, 150, 100), a * z, 5)
        if t < row: cv.text('电芯：长长的薄片', W / 2, HV(980, 640), HV(48, 46), 'sans_bold', GOLD2, a * on(t, t0 + .4))
    add(t0, t1, f, 'full', '示意图', name='刀片电池')
def tiles(t0, t1, at):
    """一辆车拆成二十格零件，十五格自己做"""
    nx, ny = HV((5, 4), (10, 2)); x0, y0, w, h = HV((150, 560, 780, 560), (330, 300, 1260, 330)); cw, ch = w / nx, h / ny
    def f(cv, t, a):
        k = on(t, t0, .5); cv.text('把一辆比亚迪海豹拆开来算', W / 2, HV(440, 180), HV(54, 52), 'serif_black', CREAM, a * k)
        for j in range(20):
            x, y = x0 + (j % nx) * cw, y0 + (j // nx) * ch; q = on(t, t0 + .03 * j, .3); z = on(t, at + .05 * j, .3) if j < 15 else 0; cv.box(x + 6, y + 6, x + cw - 6, y + ch - 6, (70, 80, 96), a * q * .9, 10); z and cv.box(x + 6, y + 6, x + cw - 6, y + ch - 6, GOLD, a * z, 10)
        cv.text('约 3/4 的零件，自己做', W / 2, y0 + h + HV(90, 90), HV(68, 64), 'serif_black', GOLD2, a * on(t, at + .3))
    add(t0, t1, f, 'full', '资料：瑞银研究，2023 年', name='零件')
def hundred(t0, t1, at, title, part, foot, src):
    """100 元收入里的 3.5 元"""
    x0, w = HV((96, 888), (300, 1320)); y0, h = HV((760, 110), (430, 100))
    def f(cv, t, a):
        k = on(t, t0, .5); q = eio((t - at) / .8); cv.text(title, W / 2, y0 - HV(110, 96), HV(56, 52), 'serif_black', CREAM, a * k); cv.box(x0, y0, x0 + w * k, y0 + h, (78, 92, 112), a * .95, 8); cv.box(x0, y0, x0 + max(w * part / 100 * q, 1), y0 + h, GOLD, a, 4)
        if t > at: cv.text(f'{part}%', x0, y0 + h + HV(90, 80), HV(120, 112), 'oswald', GOLD2, a * on(t, at), 'l'); cv.text(foot, x0 + tw(f'{part}%', 'oswald', HV(120, 112)) + 40, y0 + h + HV(98, 86), HV(48, 46), 'sans_bold', CREAM, a * on(t, at + .3), 'l')
    add(t0, t1, f, 'full', src, name=title)
def gap2(t0, t1, at):
    """股价线在下、心里的价值在上（示意）"""
    x0, x1 = HV((110, 760), (300, 1340)); ya, yb = HV((640, 1040), (300, 700)); X = np.linspace(x0, x1, 70)
    def f(cv, t, a):
        k = eio((t - t0) / 1.0); n = max(2, int(70 * k)); A = [(x, ya + 60 - 60 * (x - x0) / (x1 - x0) + 5 * math.sin(x * .02)) for x in X]; B = [(x, yb - 170 + 170 * eio((x - x0) / (x1 - x0)) + 20 * math.sin(x * .05) + 12 * math.sin(x * .017)) for x in X]
        cv.poly(A[:n] + B[:n][::-1], GOLD, a * .12, fill=True); cv.poly(A[:n], GOLD2, a, 5); cv.poly(B[:n], BLUE, a, 5)
        if k > .95: cv.text('价值', x1 + 24, A[-1][1], HV(68, 66), 'serif_black', GOLD2, a * on(t, t0 + 1), 'l'); cv.text('股价', x1 + 24, B[-1][1], HV(68, 66), 'serif_black', BLUE, a * on(t, t0 + 1), 'l')
        cv.text('李录眼里的比亚迪，2008 年', W / 2, HV(440, 160), HV(50, 48), 'sans_bold', CREAM, a * on(t, t0))
    add(t0, t1, f, 'full', '示意图；说法见李录 2026 年对话实录', name='价值与价格')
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
