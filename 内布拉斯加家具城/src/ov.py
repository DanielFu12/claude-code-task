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
BR = ('用合理的价格买一家优秀的公司，|远远胜过用便宜的价格买一家普通的公司。', '只要你的价钱最低，就算把店开在河底，|顾客也会找上门来。')          # 引语与大字的指定断点：'前半|后半'
def wrap_zh(s, fnt, sz, w):
    if '\n' in s: return [q for l in s.split('\n') for q in wrap_zh(l, fnt, sz, w)]
    if tw(s, fnt, sz) <= w: return [s]
    n = math.ceil(tw(s, fnt, sz) / w); best = None
    for q in BR:
        i = s.find(q.replace('|', ''))
        if i >= 0 and max(tw(z, fnt, sz) for z in q.split('|')) <= w: i += q.index('|'); return [s[:i].strip(), s[i:].strip()]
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
    sz0 = sz or HV(112, 112); ba0 = bigat or t0 + .12; na0 = max(noteat or t0 + .4, ba0 + .35)      # 注一定在大字之后出，不先冒出来空着一行
    fin = big(1e9) if callable(big) else big; z = fit(fin, fnt, sz0, LW)
    dy = 0 if note else HV(56, 50)
    ys, yb, yn = LB - HV(316, 300) + dy, LB - HV(196, 188) + dy, LB - HV(80, 82)
    def f(cv, t, a):
        ba = late(ba0, o, fin, t0); na = max(late(na0, o, note, t0), ba + .25) if note else 1e9; k = on(t, t0, .5); bh = 52 + (yb + z * .48 - ys - 26) * on(t, ba, .45) + (yn - yb - z * .48 + 24 if note else 0) * on(t, na, .4); bar_v(cv, LX, ys - 26, ys - 26 + bh * k, a, col)
        dx = -26 * (1 - k); x = LX + 30
        cv.text(small, x + dx, ys - (16 if fnt == 'oswald' else 0), HV(44, 40), 'sans_med', scol, a * k, 'l')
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
def quote(t0, t1, en, zh, src, zhat=None, enz=None, zhz=None, cy=None, ww=None):
    x = HV(84, 260); w = HV(912, ww or 1400); ez, zz = enz or HV(64, 62), zhz or HV(50, 46)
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
    add(t0, t1, f, 'full', fi=.35, name='引语')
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
            if j and k > 0 and not red: cv.arrow(x - gap + 6, y, x - 6, y, C, a, 4, k, 13)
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
            at = N[(j + 1) % n][0] if j < n - 1 else ctr[0]; k = on(t, at, .6)
            if k <= 0: continue
            A = np.linspace(2 * math.pi * j / n, 2 * math.pi * (j + 1) / n, 60); Q = [(cx + rx * math.sin(u), cy - ry * math.cos(u)) for u in A]
            out = lambda p, c: abs(p[0] - c[0]) > bw / 2 + 12 or abs(p[1] - c[1]) > bh / 2 + 12
            Q = [p for p in Q if out(p, P[j]) and out(p, P[(j + 1) % n])]; Q = Q[:max(2, int(len(Q) * k))]
            if len(Q) > 3: cv.poly(Q, col, a, 4); (u, v), (p, q) = Q[-3], Q[-1]; L = math.hypot(p - u, q - v) or 1; du, dv = (p - u) / L, (q - v) / L; cv.poly([(p + du * 14, q + dv * 14), (p - du * 8 - dv * 11, q - dv * 8 + du * 11), (p - du * 8 + dv * 11, q - dv * 8 - du * 11)], col, a, fill=True)
        for j, (at, s) in enumerate(N):
            k = on(t, at, .4); x, y = P[j]
            if k: cv.box(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, (18, 22, 30), a * .8 * k, 14); cv.frame(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, col, a * k, 14, 3); cv.text(s, x, y, fit(s, 'serif_black', HV(48, 46), bw - 26), 'serif_black', CREAM, a * k)
        if t > ctr[0]: k = on(t, ctr[0], .5); cv.text(ctr[1], cx, cy - (28 if ctr[2] else 0), fit(ctr[1], 'serif_black', HV(76, 80), HV(290, 600)), 'serif_black', GOLD2 if col == GOLD else col, a * k); ctr[2] and cv.text(ctr[2], cx, cy + 48, fit(ctr[2], 'sans_med', HV(38, 36), HV(290, 600)), 'sans_med', CREAM, a * k)
    add(t0, t1, f, 'full', src, name=N[0][1])
def cols(t0, t1, C, title, unit, src=None, note=None, zero=True):
    """竖柱（可有负值）：C = [(at, 年, 数值文字, 数值, 颜色)]"""
    M = max(max(c[3] for c in C), 0); m = min(min(c[3] for c in C), 0); n = len(C); x0, w = HV(130, 420), HV(820, 1080); yt, yb = HV(520, 300), HV(1180, 730 if m < 0 else 780); sc = (yb - yt) / (M - m); zy = yb + m * sc; bw = min(w / n * .5, 190)
    def f(cv, t, a):
        cv.text(title, HV(540, 960), HV(350, 164), HV(50, 46), 'sans_bold', CREAM, a * on(t, t0)); cv.box(x0, zy - 1, x0 + w, zy + 2, CREAM, a * .5)
        for j, (at, l, vs, v, col) in enumerate(C):
            x = x0 + w * (j + .5) / n; cv.text(l, x, (zy + 44) if v >= 0 else zy - 44, HV(42, 38), 'sans_med', CREAM, a * on(t, t0 + .1 * j))
            if t > at:
                k = eo((t - at) / .8); y = zy - v * sc * k; cv.box(x - bw / 2, min(y, zy), x + bw / 2, max(y, zy), col, a, 6); cv.text(vs, x, y + (-52 if v >= 0 else 52), HV(76, 72), 'oswald', col, a * on(t, at))
        if note: cv.text(note, HV(540, 960), HV(1310, 880), fit(note, 'sans_med', HV(38, 34), HV(960, 1500)), 'sans_med', GOLD2, a * on(t, C[-1][0] + .6))
    add(t0, t1, f, 'full', src, name=title)

# ---------------------------------------------------------------- 股东信原页、逐词
MK = json.load(open('work/doc_marks.json')) if os.path.exists('work/doc_marks.json') else {}
def doc(t0, t1, n, at, en, zh, src, zhat=None, who=None, ez=None, zz=None, sel=None):
    """文件原页：标亮扫过，原句大字与译文放在留空的那一侧（竖版下方、横版左侧）"""
    R = MK[n]['h' if HZ else 'v']; R = R if sel is None else [R[k] for k in sel]; x, w = HV(60, 72), HV(960, 690); ez, zz = ez or HV(54, 50), zz or HV(48, 44)
    L = wrap_en(en, 'corm_med', ez, w) if en else []; Z = wrap_zh(zh, 'serif_semi', zz, w); hh = len(L) * ez * 1.16 + (34 if L else 0) + len(Z) * zz * 1.44 + (58 if who else 0); y0 = max(HV(1160, 500) - hh / 2, HV(960, 0)); za = zhat or at + .5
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
            at = min(at, max(t0 + .2, o['t1'] - need(s))); k = on(t, at, .35); z = fit(s, 'serif_black', sz or HV(68, 66), cw - 24)
            if k:
                cv.box(LX + j * cw, y + HV(54, 50), LX + j * cw + (cw - 24) * k, y + HV(58, 54), GOLD, a); cv.text(s, LX + j * cw, y + 10 * (1 - k), z, 'serif_black', CREAM, a * k, 'l')
                if strike and t > strike + .25 * j: q = on(t, strike + .25 * j, .35); cv.line((LX + j * cw - 6, y + 2), (LX + j * cw - 6 + (tw(s, 'serif_black', z) + 12) * q, y + 2), RED, a, 7, rec=False)
    o = add(t0, t1, f, 'low', src, name=L[0][1])

# ---------------------------------------------------------------- 本期专用
def price(t0, t1, R, title, note=None, src=None, noteat=None, mark=None):
    """一件货的价钱拆成几段，全部按同一把尺子画（满格 = 100 美元）。
    R = [(at, 名称, 右侧大字, 颜色, [(at, 段长, 段色, 段名)…])]；mark = (at, 位置, 文字)：竖线"""
    st = HV(196, 178); y0 = LB - (HV(158, 146) if note else 60) - (len(R) - 1) * st; u = LW / 100; bh = HV(58, 52)
    def f(cv, t, a):
        cv.text(title, LX, y0 - HV(156, 142), fit(title, 'sans_med', HV(42, 38), LW), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, l, vs, col, P) in enumerate(R):
            if t < at: continue
            y = y0 + j * st; q = on(t, at); cv.text(l, LX, y - HV(72, 66), HV(46, 42), 'sans_bold', CREAM, a * q, 'l'); va, vt = vs if isinstance(vs, tuple) else (at, vs); vt and cv.text(vt, LX + LW, y - HV(76, 70), HV(66, 62), 'serif_black', col, a * on(t, va), 'r'); cv.box(LX, y - bh / 2, LX + LW, y + bh / 2, CREAM, a * .10 * q, 4); x = LX
            for (pa, n, c, s) in P:
                k = eo((t - pa) / .8)
                if k > 0:
                    cv.box(x, y - bh / 2, x + max(n * u * k - 2, 1), y + bh / 2, c, a, 3)
                    if s: cv.text(s, x + 8, y + bh / 2 + HV(28, 26), HV(34, 31), 'sans_med', CREAM, a * on(t, pa + .2), 'l')
                x += n * u
        if mark and t > mark[0]:
            q = on(t, mark[0], .4); x = LX + mark[1] * u; [cv.line((x, y0 + j * st - bh / 2 - 12), (x, y0 + j * st + bh / 2 + 12), GOLD2, a * q, 5, rec=False) for j in range(len(R)) if t > R[j][0] or j == 0]
        if note: cv.text(note, LX, LB - 22, fit(note, 'sans_med', HV(42, 38), LW), 'sans_med', GOLD2, a * on(t, late(noteat or R[-1][0] + .6, o, note, t0)), 'l')
    o = add(t0, t1, f, 'mid', src, name=title); return o
def gap(t0, t1, L, title, src=None, note=None, noteat=None):
    """两家两年的开销：L = [(年份, 出现时刻, NFM, NFM 字, 莱维茨, 莱维茨字)]，两组竖柱"""
    x0, w = HV(120, 420), HV(840, 1080); yb = HV(1170, 770); sc = HV(15.5, 11.5); bw = HV(150, 150)
    def f(cv, t, a):
        cv.text(title, W / 2, HV(330, 156), HV(50, 46), 'sans_bold', CREAM, a * on(t, t0)); cv.box(x0, yb - 1, x0 + w, yb + 2, CREAM, a * .5)
        for j, (yr, at, n, ns, m, ms) in enumerate(L):
            cx = x0 + w * (.25 + .5 * j); q = on(t, at[0]); cv.text(yr, cx, yb + HV(52, 44), HV(46, 42), 'sans_bold', CREAM, a * q)
            for dx, v, s, nm, col, ta in ((-bw * .58, n, ns, '家具城', GOLD2, at[1]), (bw * .58, m, ms, '莱维茨', GREY, at[2])):
                if t < ta: continue
                k = eo((t - ta) / .9); y = yb - v * sc * k; cv.box(cx + dx - bw / 2, y, cx + dx + bw / 2, yb, col, a, 5); cv.text(s, cx + dx, y - HV(94, 84), HV(76, 72), 'oswald', (222, 220, 212) if col == GREY else col, a * on(t, ta)); cv.text(nm, cx + dx, y - HV(32, 30), HV(36, 34), 'sans_med', CREAM, a * on(t, ta))
        if note: cv.text(note, W / 2, HV(1290, 878), HV(44, 40), 'sans_med', GOLD2, a * on(t, noteat))
    add(t0, t1, f, 'full', src, name=title)
_ST = json.load(open('assets/geo/us_states.json'))
def usmap(t0, t1, win, P, A=(), lit=(), title=None, src=None, big=None, box=None, names=()):
    """美国州界图（Natural Earth 1:110m，公有领域）。win = (西, 东, 南, 北)；P = [(at, 经, 纬, 名, 方位, 颜色)]；A = [(at, 起, 终, 文字)]；lit = 点亮的州；names = [(经, 纬, 州名)]"""
    x0, y0, w, h = box or HV((40, 400, 1000, 660), (300, 190, 1320, 570)); lo0, lo1, la0, la1 = win; R = 1 / math.cos(math.radians((la0 + la1) / 2)); sc = min(w / (lo1 - lo0), h / (la1 - la0) / R); ox, oy = x0 + (w - sc * (lo1 - lo0)) / 2, y0 + (h - sc * R * (la1 - la0)) / 2
    XY = lambda lo, la: (ox + (lo - lo0) * sc, oy + (la1 - la) * sc * R); X0, Y0, X1, Y1 = map(int, (ox, oy, ox + sc * (lo1 - lo0), oy + sc * R * (la1 - la0))); C = {}
    def base():
        if 'm' not in C:
            f_, l_ = np.zeros((Y1 - Y0, X1 - X0), np.uint8), np.zeros((Y1 - Y0, X1 - X0), np.uint8); g_ = f_.copy()
            for s, L in _ST.items():
                for p in L:
                    Q = [np.round((np.array([XY(*q) for q in p]) - (X0, Y0)) * 8).astype(np.int32)]; cv2.fillPoly(f_, Q, 255, cv2.LINE_AA, 3); cv2.polylines(l_, Q, True, 255, 2, cv2.LINE_AA, 3)
                    if s in lit: cv2.fillPoly(g_, Q, 255, cv2.LINE_AA, 3)
            e = np.ones_like(f_, np.float32); m = 60; r = np.linspace(0, 1, m); e[:m] *= r[:, None]; e[-m:] *= r[::-1, None]; e[:, :m] *= r; e[:, -m:] *= r[::-1]; C['m'] = [(z * e).astype(np.uint8) for z in (f_, g_, l_)]
        return C['m']
    def f(cv, t, a):
        k = on(t, t0, .6); m = base(); cv.paint(X0, Y0, m[0], (40, 50, 66), a * k * .92); cv.paint(X0, Y0, m[1], (92, 78, 46), a * k * .9); cv.paint(X0, Y0, m[2], (150, 160, 176), a * k * .7)
        if title: cv.text(title, W / 2, y0 - HV(52, 26), HV(46, 42), 'sans_bold', CREAM, a * k)
        for lo, la, s in names: cv.text(s, *XY(lo, la), HV(34, 32), 'sans_med', (170, 176, 188), a * k, tr=.1)
        for at, p, q, s in A:
            v = eio((t - at) / 1.0)
            if v <= 0: continue
            (xa, ya), (xb, yb) = XY(*p), XY(*q); cv.line((xa, ya), (xa + (xb - xa) * v, ya + (yb - ya) * v), GOLD, a, 5, rec=False)
            if s: cv.text(s, (xa + xb) / 2, max(ya, yb) + HV(62, 54), HV(44, 40), 'sans_bold', GOLD2, a * on(t, at + .7))
        for at, lo, la, s, d, col in P:
            k = on(t, at, .4)
            if not k: continue
            x, y = XY(lo, la); pu = (t - at) % 1.8 / 1.8; cv.dot(x, y, 10 + 26 * pu, col, a * .30 * (1 - pu)); cv.dot(x, y, 11, col, a * k)
            z = HV(42, 38); dx, dy, an = {'r': (26, 0, 'l'), 'l': (-26, 0, 'r'), 't': (0, -46, 'm'), 'b': (0, 48, 'm')}[d]
            for j, q in enumerate(s.split('\n')): cv.text(q, x + dx, y + dy + j * z * 1.15, z if j == 0 else z * .8, 'sans_bold' if j == 0 else 'sans_med', CREAM if j == 0 else GOLD2, a * k, an)
        if big and t > big[0]:
            q = on(t, big[0], .4); y = HV(1186, 800); cv.text(big[1], W / 2, y, fit(big[1], 'serif_black', HV(74, 64), HV(960, 1560)), 'serif_black', GOLD2, a * q)
            if big[2]: cv.text(big[2], W / 2, y + HV(88, 70), fit(big[2], 'sans_med', HV(40, 34), HV(960, 1500)), 'sans_med', CREAM, a * q)
    add(t0, t1, f, 'full', src, name='州界图')
_LAND = {}
def world(t0, t1, win, P, A=(), title=None, src=None, big=None, step=1.5, box=None):
    """点阵地图（Natural Earth 陆地，公有领域）。win = (西, 东, 南, 北)；P = [(at, 经, 纬, 名, 方位 r/l/t/b, 颜色)]；A = [(at, 起点(经,纬), 终点)]；big = (at, 大字, 小字)"""
    x0, y0, w, h = box or HV((40, 420, 1000, 620), (240, 205, 1440, 560)); lo0, lo1, la0, la1 = win; sc = min(w / (lo1 - lo0), h / (la1 - la0) / 1.18); ox, oy = x0 + (w - sc * (lo1 - lo0)) / 2, y0 + (h - sc * 1.18 * (la1 - la0)) / 2
    XY = lambda lo, la: (ox + (lo - lo0) * sc, oy + (la1 - la) * sc * 1.18)
    def land():
        k = (win, step, tuple((x0, y0, w, h)))
        if k not in _LAND:
            from PIL import Image as I; G = np.asarray(I.open('assets/geo/landmask.png').convert('L')); m = np.zeros((int(h) + 20, int(w) + 20), np.uint8)
            for la in np.arange(la0, la1, step):
                for lo in np.arange(lo0, lo1, step):
                    if G[min(int((90 - la) * 2), 359), int((lo + 180) * 2) % 720] > 100: x, y = XY(lo, la); cv2.circle(m, (int((x - x0 + 10) * 8), int((y - y0 + 10) * 8)), int(sc * step * .33 * 8), 255, -1, cv2.LINE_AA, 3)
            _LAND[k] = m
        return _LAND[k]
    def f(cv, t, a):
        cv.paint(x0 - 10, y0 - 10, land(), (150, 160, 176), a * .62 * on(t, t0, .6))
        if title: cv.text(title, W / 2, y0 - HV(64, 28), HV(46, 42), 'sans_bold', CREAM, a * on(t, t0))
        for at, p, q in A:
            k = eio((t - at) / 1.1)
            if k <= 0: continue
            (xa, ya), (xb, yb) = XY(*p), XY(*q); d = math.hypot(xb - xa, yb - ya); C = ((xa + xb) / 2, min(ya, yb) - d * .26); U = np.linspace(0, k, max(int(50 * k), 3)); Q = [((1 - u) ** 2 * xa + 2 * u * (1 - u) * C[0] + u * u * xb, (1 - u) ** 2 * ya + 2 * u * (1 - u) * C[1] + u * u * yb) for u in U]
            cv.poly(Q, GOLD, a * .9, 4, rec=False); cv.dot(*Q[-1], 7, GOLD2, a)
        for at, lo, la, s, d, col in P:
            k = on(t, at, .4)
            if not k: continue
            x, y = XY(lo, la); pu = (t - at) % 1.8 / 1.8; cv.dot(x, y, 10 + 26 * pu, col, a * .30 * (1 - pu)); cv.dot(x, y, 10, col, a * k)
            z = HV(38, 34); dx, dy, an = {'r': (24, 0, 'l'), 'l': (-24, 0, 'r'), 't': (0, -44, 'm'), 'b': (0, 46, 'm')}[d]; cv.text(s, x + dx, y + dy, z, 'sans_bold', CREAM, a * k, an)
        if big and t > big[0]:
            q = on(t, big[0], .4); y = HV(1196, 790); cv.text(big[1], W / 2, y, fit(big[1], 'serif_black', HV(74, 66), HV(960, 1560)), 'serif_black', GOLD2, a * q)
            if big[2]: cv.text(big[2], W / 2, y + HV(88, 72), fit(big[2], 'sans_med', HV(40, 34), HV(960, 1500)), 'sans_med', CREAM, a * q)
    add(t0, t1, f, 'full', src, name='地图')
def three(t0, t1, L, src=None, st=None):
    """三样依次亮起，左侧大号数字：L = [(at, 大字, 小字)]"""
    st = st or HV(168, 150); y0 = LB - 60 - (len(L) - 1) * st; z1 = HV(110, 104) if st > HV(150, 135) else HV(88, 84)
    def f(cv, t, a):
        for j, (at, s, n) in enumerate(L):
            k = on(t, at, .45)
            if not k: continue
            y = y0 + j * st; x = LX - 24 * (1 - k); cv.text(str(j + 1), x + 30, y, z1, 'oswald', GOLD, a * k); cv.text(s, x + 96, y - (24 if n else 0), fit(s, 'serif_black', HV(64, 60), LW - 100), 'serif_black', CREAM, a * k, 'l'); n and cv.text(n, x + 98, y + HV(40, 38), HV(36, 34), 'sans_med', GOLD2, a * k, 'l')
    add(t0, t1, f, 'mid', src, name=L[0][1])

def final(t0, t1, big, small=None):
    """收尾大字：居中，下面一条金线慢慢展开"""
    L = big.split('\n') if not HZ else [big.replace('\n', '')]; z = HV(132, 128); st = z * 1.32; yc = HV(1120, 640)
    def f(cv, t, a):
        for j, s in enumerate(L): k = on(t, t0 + .16 * j, .7); cv.text(s, W / 2, yc + (j - (len(L) - 1) / 2) * st + 14 * (1 - k), fit(s, 'serif_black', z, HV(980, 1500)), 'serif_black', GOLD2, a * k)
        yl = yc + (len(L) - 1) / 2 * st + z * .82; q = eio((t - t0 - .5) / 1.2); w = HV(300, 420) * q; q > 0 and cv.box(W / 2 - w, yl, W / 2 + w, yl + 4, GOLD, a)
    add(t0, t1, f, 'mid', None, fi=.4, fo=.4, name='收尾')
