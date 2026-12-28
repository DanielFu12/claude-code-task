# 第 21 期分镜 · 06 怎么塌（d1–d6）+ 07 一张图（q1–q6）+ 08 最后一问（z1–z7）
def way(cv, t, i, a, t0=None):
    """三种塌法：三张卡，亮第 i 张"""
    title(cv, '石拱的三种塌法', a, WHITE, P(330, 190), P(72, 76)); S = ('转着转着，倒着转了', '法律，抽走一块石头', '脚下的地，动了'); C = (GOLD, SKY, TEAL); x0, x1 = P(60, 400), P(1020, 1520)
    for j, s in enumerate(S):
        k = 1.0 if j < i else (on(t, t0, .35) if j == i else 0); y = P(560, 360) + j * P(250, 200); c = C[j]; card(cv, x0, y - P(95, 80), x1, y + P(95, 80), mix(mix(LINE, c, k), INK, .86), .95 * a, mix(LINE, c, k), r=22, w=3, glow=.6 * k); L = layer(); circle(L, (x0 + 74, y), 36, fill=True); fill(cv, L, mix(LINE, c, k), a); label(cv, str(j + 1), x0 + 74, y - 1, 46, INK, a, 'sans_black', shadow=0); label(cv, s if k > .02 or j <= i else '', x0 + 136, y, P(60, 64), mix(MUTE, WHITE, k), a * (1 if j <= i else 0), 'sans_black', 'l')


def s_d1(cv, t, t0, t1):
    m1, m2, m3 = M('d1', '第一种，', '倒着转了', '看看英特尔'); deep(cv, t); a = on(t, t0, .3)
    if t < m3: way(cv, t, 0, a, m2 - .6); return
    shot(cv, t, 'intel_d1x', m3, t1); low(cv, t, m3 + .1, '英特尔')


IN4 = ('卖得/多', '盖先进/工厂', '芯片/更好')
def s_d2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('d2', '因为卖得多', '第一代iPhone', '可是苹果肯出', '当时的CEO', '几年以后', '当初成本估错', '是所有人预计'); mb = WT('d2', '因为工厂先进') - .1; mc = WT('d2', '所以芯片更好') - .1
    if t < m1: cut(cv, t, [(t0, 'cleanroom', {}), ((t0 + m1) / 2 + .1, 'wafer', {})], m1); low(cv, t, t0 + .2, '自己设计，自己造', '英特尔 · 几十年里'); return
    if t < m2: deep(cv, t); a = on(t, m1, .25); arch2(cv, t, list(IN4), [m1 + .4, mb - .6, mc + .3], a, size=P(58, 62), loop=mc + 1.0, lsp=.5); label(cv, '一圈，越转越顺', CX, P(330, 180), P(74, 78), WHITE, a, 'sans_black'); return
    if t < m5: cut(cv, t, [(m2, 'iphone_mw2', {}), (m3, 'iphone1_b', {}), (m4, 'intel_d1x', dict(z=(1.1, 1.02)))], m5); low(cv, t, m2 + .1, '苹果，看上过它的芯片', '第一代 iPhone 发布前', te=m3 - .02, size=P(74, 84)); low(cv, t, m3 + .05, '出价，比它估的成本还低', '苹果', te=m4 - .02, size=P(74, 84)); low(cv, t, m4 + .05, '没有接', '当时的 CEO 欧德宁', col=PINK); return
    shot(cv, t, 'wafer', m5, t1, gain=.24, cap=False); a = on(t, m5, .25); label(cv, '几年以后，欧德宁说', CX, P(470, 300), P(54, 56), GOLD, a, 'sans_black'); big(cv, '当初成本估错了，', CX, P(650, 450), P(100, 110), on(t, m6), WHITE); big(cv, '真正的销量，', CX, P(820, 600), P(100, 110), on(t, WT('d2', '而真正的') - .1), WHITE); big(cv, '是所有人预计的 100 倍', CX, P(990, 760), P(88, 116), on(t, m7), GOLD, GOLDG); label(cv, '2013 年《大西洋月刊》访谈（大意）', CX, P(1120, 878), P(34, 32), MUTE, a, 'sans_bold')


def s_d3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('d3', '从二零一四年', '量，是造芯片', '量越大', '台积电这一圈', '英特尔那一圈', '新工艺一拖')
    if t < m2: cut(cv, t, [(t0, 'iphone1_b', {}), (m1, 'tsmc_fab', {}), (WT('d3', '开始交给') - .1, 'tsmc_12b', {})], m2); low(cv, t, t0 + .1, '这一大块量，去了别人那里', '手机芯片', te=m1 - .02, size=P(70, 84)); low(cv, t, m1 + .05, 'iPhone 芯片，交给台积电造', '2014 年起', size=P(70, 84)); return
    if t < m4: cut(cv, t, [(m2, 'wafer', {}), (m3, 'cleanroom', {})], m4); low(cv, t, m2 + .1, '量，是最要紧的一块石头', '造芯片', te=m3 - .02, size=P(74, 84)); low(cv, t, m3 + .05, '摊得起工厂，练得出手艺', '量越大', col=GOLD, size=P(74, 84)); return
    deep(cv, t); a = on(t, m4, .25); g1, g2 = P((540, 690, 120, 290), (500, 800, 180, 400)), P((540, 1190, 120, 290), (1420, 800, 180, 400)); k = on(t, m5); L3 = ['量/更大', '工厂/更新', '手艺/更好']; L4 = ['量/变少', '工艺/拖后', '花费/更重'] if t > m5 + .3 else ['卖得/多', '工厂/先进', '芯片/更好']
    arch2(cv, t, L3, [t0] * 3, a, geo=g1, size=P(50, 60), loop=m4, lsp=.55, lcol=TEAL); arch2(cv, t, L4, [t0] * 3, a, geo=g2, size=P(50, 60), loop=m5 + .2 if t > m5 else None, lsp=.22, rev=True, lcol=RED, dims={i: .35 * k for i in range(3)}); label(cv, '台积电：越转越快', *P((CX, 300), (500, 250)), P(64, 62), TEAL, a, 'sans_black'); label(cv, '英特尔：慢慢倒转', *P((CX, 822), (1420, 250)), P(64, 62), PINK, k, 'sans_black')


def s_d4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('d4', '不再用', '二零二四年', '二零二六年', '可是它的造芯片', '走到这一步', '正着转', '芒格也说', '也有坏的'); m6b = WT('d4', '倒着转就有') - .1
    if t < m2: docs(cv, t, 'mac20', t0, m2, t0 + 1.2, ['苹果电脑，', '也改用自己的芯片'], t0 + 1.6, cap='苹果公告，2020 年 6 月 22 日') if 'mac20' in DOCB else (cut(cv, t, [(t0, 'laptop', {}), (m1, 'ap_2', {})], m2), low(cv, t, t0 + .2, '电脑，也改用自己的芯片', '2020 年 · 苹果', size=P(74, 84))); return
    if t < m3: shot(cv, t, 'intel_d1x', m2, m3, gain=.6); q = pop(t, WT('d4', '一百八十八亿') - .3); nlab(cv, '2024 年，英特尔亏损', q[1]); num(cv, NX, NY, '188', '亿美元', q[1], NS, anchor='l', grad=REDG, col=PINK); return
    if t < m5: cut(cv, t, [(m3, 'servers2', {}), (m4, 'cleanroom', dict(gain=.7))], m5); low(cv, t, m3 + .1, '服务器芯片，又好卖了', '2026 年', te=m4 - .02); q = pop(t, WT('d4', '就亏了') - .1); nlab(cv, '造芯片业务，三季度亏损', q[1]); num(cv, NX, NY, '18', '亿多美元', q[1], NS, anchor='l', grad=REDG, col=PINK); return
    if t < m7: deep(cv, t); a = on(t, m5, .25); r_ = t >= m6b - .1; k = on(t, m6b); arch2(cv, t, list(IN4), [t0] * 3, a, size=P(58, 62), loop=m5 - 2, lsp=.45, rev=r_, lcol=RED if r_ else GOLD); label(cv, '原因不止一个', CX, P(330, 180), P(72, 76), WHITE, fade(t, m5, m6 - .3, .3, .2), 'sans_black'); label(cv, '正着转，有多省力', CX, P(330, 180), P(76, 80), GOLD, fade(t, m6 - .05, m6b - .05, .3, .2), 'sans_black'); label(cv, '倒着转，就有多费力', CX, P(330, 180), P(76, 80), PINK, k, 'sans_black'); return
    docs(cv, t, 'mg_neg', m7, t1, m7 + .6, ['Lollapalooza 效应，', '有好的，也有坏的'], m7 + 1.0, cap='芒格 1996 年演讲《关于现实思维的现实思考》')


HO3 = ('自己/拍片', '自己/发行', '自己/开影院')
def s_d5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, m10 = M('d5', '上世纪四十', '自己拍片', '自己发行', '还自己开', '因为有影院', '因为有片子', '在美国的大城市', '至少七成', '一九四八年', '后来的十来年'); m11 = WT('d5', '石头没有坏') - .1
    if t < m1: deep(cv, t); way(cv, t, 1, on(t, t0, .25), t0 + .3); return
    if t < m5: cutlow(cv, t, [(m1, 'hw_gr', '好莱坞五大电影公司', '1940 年代'), (m2, 'al_cam', '自己拍片', '1940 年代'), (m3, 'al_reel', '自己发行', '1940 年代'), (m4, 'al_marq', '自己开影院', '1940 年代', dict(col=GOLD))], m5); return
    if t < m7: deep(cv, t); a = on(t, m5, .25); arch2(cv, t, list(HO3), [t0] * 3, a, size=P(58, 62), loop=m5 + .5, lsp=.5); label(cv, '有影院，片子不愁没地方放', CX, P(330, 180), P(68, 76), WHITE, fade(t, m5, m6, .3, .2), 'sans_black'); label(cv, '有片子，影院不愁没东西放', CX, P(330, 180), P(68, 76), WHITE, on(t, m6 + .02), 'sans_black'); return
    if t < m9: cut(cv, t, [(m7, 'hw_sign', {}), (m8 - .6, 'hw_nite', {})], m9); q = pop(t, m8 + .2); nlab(cv, '大城市头轮影院，跟五家有关', q[1]); num(cv, NX, NY, '至少七成', '', q[1], P(130, 150), anchor='l') if False else big(cv, '至少七成', NX - 30, NY, P(140, 150), q[1], GOLD, GOLDG, anchor='l'); return
    if t < m10: docs(cv, t, 'para70', m9, m10, m9 + 1.6, ['1948 年，最高法院：', '违反了反垄断法'], m9 + 2.0, cap='美国诉派拉蒙影业案判决书，334 U.S. 131（1948）'); return
    r3d(cv, t, 'movie3', at=am(t, [(m10, 0), (m10 + .8, 20), (m10 + 3.4, 64), (t1, 109)])); say(cv, t, m10 + .1, ['影院', '被分了出去'], ORANGE, te=m11 - .02); say(cv, t, m11 + .05, ['石头没坏，', '法律不许再这样砌'], WHITE)


def s_d6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('d6', '石拱再结实', '这块地，就是', '上一期讲过', '可是客人想要', '地一动', '也救不了')
    if t < m1: deep(cv, t); way(cv, t, 2, on(t, t0, .25), t0 + .3); return
    if t < m3: r3d(cv, t, 'shift', at=am(t, [(m1, 0), (m3, 14)])); say(cv, t, m1 + .1, ['再结实', '也站在地上'], te=m2 - .02, col=WHITE); say(cv, t, m2 + .05, ['这块地，就是', '客人想要什么']); return
    if t < m5: cut(cv, t, [(m3, 'nk_hand', {}), ((m3 + m4) / 2 + .4, 'nk_mid', {}), (m4, 'iphone_mw3', {})], m5); low(cv, t, m3 + .1, '牌子、工厂、渠道，都在', '诺基亚', te=m4 - .02, size=P(74, 84)); low(cv, t, m4 + .05, '客人想要的，搬到了别处', '诺基亚', col=PINK, size=P(74, 84)); return
    r3d(cv, t, 'shift', at=am(t, [(m5, 14), (m5 + 1.0, 50), (t1, 149)]), dx=0, dy=P(0, 60)); say(cv, t, m5 + .05, ['地一动', '拱再巧也没用'], PINK, top=True)


# ── 一张图：纸上画方块和线 ──
PAPERC = np.array([0.90, 0.885, 0.84], np.float32); PEN = (0.13, 0.16, 0.24)
@functools.lru_cache(1)
def _paper():
    n = cv2.GaussianBlur(np.random.default_rng(4).standard_normal((H, W)).astype(np.float32), (0, 0), 1.2); n /= n.std(); b = cv2.resize(cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H // 16, W // 16)).astype(np.float32), (0, 0), 8), (W, H)); b /= b.std(); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - .22 * (((xx - W / 2) / W) ** 2 + ((yy - H * .42) / H) ** 2) * 2; return (PAPERC * (v + .010 * n + .012 * b)[..., None]).astype(np.float32)
PX0, PY0, PX1, PY1 = P((40, 250, 1040, 1270), (250, 130, 1670, 905))
def paper(cv, t, a=1.0):
    deep(cv, t); m = _rmask(PX1 - PX0, PY1 - PY0, 14)[..., None] * a; reg = cv[PY0:PY1, PX0:PX1]; reg *= 1 - m; reg += _paper()[PY0:PY1, PX0:PX1] * m
def pbox(cv, x, y, s, k, a=1.0, w=None, h=None, col=PEN, sz=None, dim=0.0, fillc=None):
    """手绘方块：四条边逐笔画出，再写字"""
    if k <= .003: return
    w = w or P(270, 300); h = h or P(130, 120); c = mix(col, (0.66, 0.66, 0.66), dim); q = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2 + 3), (x + w / 2 - 2, y + h / 2), (x - w / 2 + 2, y + h / 2 - 2), (x - w / 2, y - h / 2)]
    if fillc is not None: L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=4); fill(cv, L, fillc, a * k * .55)
    path(cv, q, c, a, min(1, k * 1.4), 6, 0.0); sz = sz or P(48, 48); label(cv, s, x, y, sz, c, a * clamp(k * 2.5 - 1.5), 'sans_black', shadow=0)
def plineq(cv, p, q, k, a=1.0, col=PEN, bend=0.0, w=6, head=True):
    """手绘箭头线"""
    if k <= .003: return
    mx, my = (p[0] + q[0]) / 2 + (q[1] - p[1]) * bend, (p[1] + q[1]) / 2 - (q[0] - p[0]) * bend; pts = [((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * mx + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * my + u * u * q[1]) for u in [j / 26 for j in range(27)]]; path(cv, pts, col, a, k, w, 0.0)
    if head and k > .96: x, y = pts[-1]; x2, y2 = pts[-3]; th = math.atan2(y - y2, x - x2); L = layer(); [line(L, (x, y), (x - 26 * math.cos(th + d), y - 26 * math.sin(th + d)), w) for d in (-.5, .5)]; fill(cv, L, col, a)
QB = P([(300, 560), (780, 560), (780, 960), (300, 960)], [(620, 390), (1160, 390), (1160, 690), (620, 690)]); QN = ('便宜', '人多', '会员费', '进价低'); QL = P((540, 1150), (1480, 540))
def qlines(cv, ks, a=1.0, col=PEN, rev=False):
    w, h = P(270, 300) / 2 + 12, P(130, 120) / 2 + 12; B = QB; E = [((B[0][0] + w, B[0][1]), (B[1][0] - w, B[1][1])), ((B[1][0], B[1][1] + h), (B[2][0], B[2][1] - h)), ((B[2][0] - w, B[2][1]), (B[3][0] + w, B[3][1])), ((B[3][0], B[3][1] - h), (B[0][0], B[0][1] + h))]
    for (p, q), k in zip(E, ks): plineq(cv, q if rev else p, p if rev else q, k, a, col, -.10 if rev else .10)
def qstep(cv, n, s, a, y=None):
    x = PX0 + P(50, 60); y = y or PY0 + P(92, 80); L = layer(); circle(L, (x + 34, y), 40, fill=True); fill(cv, L, (0.72, 0.42, 0.10), a); label(cv, str(n), x + 34, y - 1, 50, (1, 1, 1), a, 'sans_black', shadow=0); label(cv, s, x + 80, y, P(60, 62), PEN, a, 'sans_black', 'l', shadow=0)


def s_q1(cv, t, t0, t1):
    m1, m2, m3 = M('q1', '以后再听到', '你就拿出一张纸', '照着做四步')
    if t < m1: loop3(cv, t, t0); say(cv, t, t0 + .2, ['三个问题', '变成一张图']); return
    if t < m2: shot(cv, t, 'meeting', m1, m2); low(cv, t, m1 + .1, '“我们有好几条护城河”', '下次听到这句话', size=P(74, 84)); return
    if t < m3: shot(cv, t, 'letter', m2, m3); low(cv, t, m2 + .05, '拿出一张纸'); return
    paper(cv, t, on(t, m3, .2)); S = ('画图', '看账', '找要害', '看方向')
    for i, s in enumerate(S): k = on(t, m3 + .1 + .18 * i, .25); x, y = P((CX, 440 + i * 210), (CX, 250 + i * 176)); L = layer(); circle(L, (x - P(200, 200), y), 46, fill=True); fill(cv, L, (0.72, 0.42, 0.10), k); label(cv, str(i + 1), x - P(200, 200), y - 1, 58, (1, 1, 1), k, 'sans_black', shadow=0); label(cv, s, x - P(110, 110), y, P(88, 84), PEN, k, 'sans_black', 'l', shadow=0)


def s_q2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('q2', '一条优势', '两个方块', '才画一根线', '说不通', '最后看一看', '回到起点'); paper(cv, t, on(t, t0, .25)); qstep(cv, 1, '画图', on(t, t0 + .1)); kg = on(t, m4 + .4)
    for i, (x, y) in enumerate(QB): pbox(cv, x, y, QN[i], lin(t, m1 + .2 * i, m1 + .2 * i + .7))
    pbox(cv, *QL, '名气大', lin(t, m1 + .8, m1 + 1.5), dim=kg); label(cv, '说不通，单着', QL[0], QL[1] + P(100, 96) if not VERT else QL[1] - 100, P(38, 38), (0.50, 0.50, 0.50), kg * 1.0, 'sans_black', shadow=0)
    ks = [lin(t, m3, m3 + .5), lin(t, m3 + .5, m3 + 1.0), lin(t, m5 + .1, m5 + .6), lin(t, m5 + .7, m5 + 1.2)]; qlines(cv, ks); q = on(t, m6); cx, cy = (QB[0][0] + QB[1][0]) / 2, (QB[0][1] + QB[2][1]) / 2; label(cv, '绕回起点', cx, cy, P(62, 62), (0.72, 0.42, 0.10), q, 'sans_black', shadow=0)
    if t < m5: label(cv, '因为…所以…', cx, cy, P(52, 52), (0.72, 0.42, 0.10), fade(t, m2 + .3, m5 - .05, .3, .2), 'sans_black', shadow=0)


def s_q3(cv, t, t0, t1):
    m1, m2, m3 = M('q3', '客人变多了', '是降了', '广告和补贴')
    if t < m1: shot(cv, t, 'bill1', t0, m1); low(cv, t, t0 + .2, '翻翻最近五年的年报', '第二步，看账'); return
    paper(cv, t, 1.0); qstep(cv, 2, '看账', 1.0); a1, a2 = (1 - on(t, m3 - .3, .2)), on(t, m3); x0, x1, yb, h = P(150, 480), P(930, 1440), P(1100, 780), P(420, 370)
    L = layer(); line(L, (x0, yb - h - 20), (x0, yb), 5); line(L, (x0, yb), (x1, yb), 5); fill(cv, L, PEN, 1.0); N = 24
    if a1 > .01:
        label(cv, '每位客人头上的成本', (x0 + x1) / 2, P(500, 300), P(56, 56), PEN, a1, 'sans_black', shadow=0); k = lin(t, m1 + .3, m1 + 1.8); f = lambda u: (x0 + (x1 - x0 - 40) * u, yb - h * (.86 - .66 * (1 - math.exp(-2.6 * u)))); g = lambda u: (x0 + (x1 - x0 - 40) * u, yb - h * (.50 + .36 * u * u)); path(cv, [f(j / N) for j in range(N + 1)], (0.08, 0.46, 0.36), a1, k, 9, 0); path(cv, [g(j / N) for j in range(N + 1)], (0.74, 0.18, 0.12), a1, k, 9, 0); label(cv, '降了', x1 - 20, yb - h * .12, P(54, 52), (0.08, 0.46, 0.36), a1 * on(t, m2), 'sans_black', shadow=0); label(cv, '升了', x1 - 20, yb - h * .98, P(54, 52), (0.74, 0.18, 0.12), a1 * on(t, m2 + .4), 'sans_black', shadow=0)
    if a2 > .01:
        label(cv, '广告、补贴少花那一年', (x0 + x1) / 2, P(500, 300), P(56, 56), PEN, a2, 'sans_black', shadow=0); w = (x1 - x0) / 5
        for i, (v, s_) in enumerate(((.62, .50), (.70, .52), (.80, .55), (.60, .16), (.64, .20))): kk = on(t, m3 + .1 + .1 * i, .3); X = x0 + (i + .5) * w; L = layer(); rect(L, X - w * .30, yb - h * v * kk, X - 4, yb, r=4); fill(cv, L, (0.20, 0.36, 0.62) if i != 3 else (0.74, 0.18, 0.12), a2); L = layer(); rect(L, X + 4, yb - h * s_ * kk, X + w * .30, yb, r=4); fill(cv, L, (0.80, 0.56, 0.20), a2)
        for s, c, x in (('收入', (0.20, 0.36, 0.62), (x0 + x1) / 2 - 130), ('补贴', (0.80, 0.56, 0.20), (x0 + x1) / 2 + 130)): label(cv, s, x, yb + P(60, 56), P(46, 44), c, a2, 'sans_black', shadow=0)
        label(cv, '收入掉了多少？', x0 + 3.5 * w, yb - h * .98, P(52, 50), (0.74, 0.18, 0.12), on(t, WT('q3', '收入掉了') - .1), 'sans_black', shadow=0)


def s_q4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('q4', '哪一个方块没了', '整张图', '它是一个', '备好后手'); paper(cv, t, 1.0); qstep(cv, 3, '找要害', on(t, t0, .25)); k = ease(lin(t, m1 + .4, m1 + 1.0)); br = lin(t, m2, m2 + .6); q = on(t, m3 - .1)
    for i, (x, y) in enumerate(QB): pbox(cv, x, y, QN[i], 1.0, max(0, 1 - 2 * k) if i == 1 else 1.0, dim=0 if i == 1 else .6 * br)
    kq = max(0, 2.2 * k - 1.2)
    if kq > .01: x, y = QB[1]; L = layer(); w, h = P(270, 300) / 2, P(130, 120) / 2; d = 2 * w / 13; [line(L, (x - w + j * d * 2, y - h), (x - w + j * d * 2 + d, y - h), 5) or line(L, (x - w + j * d * 2, y + h), (x - w + j * d * 2 + d, y + h), 5) for j in range(7)]; [line(L, (x + sx * w, y - h + j * h / 1.5), (x + sx * w, y - h + j * h / 1.5 + h / 3), 5) or 0 for j in range(3) for sx in (-1, 1)]; fill(cv, L, (0.74, 0.18, 0.12), kq); label(cv, '？', x + 18, y, 80, (0.74, 0.18, 0.12), kq, 'sans_black', shadow=0)
    qlines(cv, [1 - k, 1 - k, 1 - .0 * br, 1 - .0 * br], 1.0, mix(PEN, (0.66, 0.66, 0.66), .6 * br)); w = M('q4', '一个大客户', '一张牌照', '一笔借来'); Y = P(1150, 540)
    if VERT:
        for i, s in enumerate(('大客户？', '牌照？', '借来的钱？')): label(cv, s, 225 + i * 315, Y, 54, (0.72, 0.42, 0.10), on(t, w[i]) * (1 - on(t, m4 - .4, .2)), 'sans_black', shadow=0)
        label(cv, '有没有备好后手？', CX, Y, 66, (0.08, 0.46, 0.36), on(t, m4 - .15), 'sans_black', shadow=0)
    else:
        for i, s in enumerate(('大客户？', '牌照？', '借来的钱？')): label(cv, s, 1470, 380 + i * 110, 54, (0.72, 0.42, 0.10), on(t, w[i]), 'sans_black', shadow=0)
        label(cv, '备好后手了吗？', 960, 830, 58, (0.08, 0.46, 0.36), on(t, m4 - .15), 'sans_black', shadow=0)


def s_q5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('q5', '连成的这一圈', '还是在倒着转', '它的份额', '最后，别忘了', '再好的一座', '也不是一笔')
    if t < m4:
        paper(cv, t, 1.0); qstep(cv, 4, '看方向', on(t, t0, .25)); r = t >= m2 and t < m3; col = (0.74, 0.18, 0.12) if r else (0.08, 0.46, 0.36)
        for i, (x, y) in enumerate(QB): pbox(cv, x, y, QN[i], 1.0)
        qlines(cv, [1] * 4, 1.0, col, rev=r); cx, cy = (QB[0][0] + QB[1][0]) / 2, (QB[0][1] + QB[2][1]) / 2; label(cv, '正转？', cx, cy, P(70, 70), (0.08, 0.46, 0.36), on(t, m1 + .8) * (1 if t < m2 else 0), 'sans_black', shadow=0); label(cv, '倒转？', cx, cy, P(70, 70), col, 1.0 if r else 0, 'sans_black', shadow=0)
        if t >= m3: label(cv, '跟对手比', cx, cy, P(56, 56), (0.72, 0.42, 0.10), on(t, m3), 'sans_black', shadow=0); label(cv, '份额、成本：变好，还是变差？', *P((CX, 1150), (960, 840)), P(56, 52), PEN, on(t, m3 + .3), 'sans_black', shadow=0)
        return
    r3d(cv, t, 'loop', at=((t - m4) % 4.0)); say(cv, t, m4 + .1, ['最后', '别忘了价钱'], te=m5 - .02); say(cv, t, m5 + .05, ['再好的拱，买贵了', '也不是好投资'], PINK); x, y = pt('loop', 'in'); q = pop(t, m5 + .1); tag(cv, '贵', x, y - P(20, 10), q[1], RED, P(96, 96), q[0])


def s_q6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('q6', '会写东西', '懂一个行业', '会跟人打交道', '单拿哪一样', '因为懂行', '因为写得准', '因为会打交道'); m8 = WT('q6', '那么别人') - .1; m9 = WT('q6', '而是一整圈') - .1
    if t < m1: shot(cv, t, 'st_write', t0, m1, off=3.0); low(cv, t, t0 + .2, '也可以，给自己画一张'); return
    if t < m5: cutlow(cv, t, [(m1, 'note', '会写东西', '单拿一样'), (m2, 'of_tab', '懂一个行业', '单拿一样'), (m3, 'sg_shake', '会跟人打交道', '单拿一样'), (m4, 'crowd_wh', '比你强的，有很多', '单拿哪一样')], m5); return
    deep(cv, t); a = on(t, m5, .25); arch2(cv, t, ['懂行', '写得准', '同行/来找你'], [m5 + .3, m5 + 1.5, m6 + 1.4], a, size=P(60, 64), loop=m7 + 1.6, lsp=.5); H_ = [('因为懂行，所以写得准', m5, m6), ('因为写得准，同行来找你', m6, m7), ('因为聊得深，你又更懂行', m7, m8), ('别人要追的，不是一样', m8, m9), ('而是，一整圈', m9, None)]
    for s, x, y in H_: label(cv, s, CX, P(330, 180), P(74, 78), GOLD if y is None else WHITE, on(t, x + .02) if y is None else fade(t, x + .02, y - .02, .3, .2), 'sans_black')


# ── 08 最后一问 ──
def s_z1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z1', '西尔斯的石头', 'Costco的石头', '却一块顶着', '顶了四十多年')
    if t < m1: deep(cv, t); a = on(t, t0, .25); B = [(50, 300, 1030, 770), (50, 850, 1030, 1320)] if VERT else [(90, 190, 920, 800), (1000, 190, 1830, 800)]; [panel(cv, k, t, *b, a, t0, m1, edge=c, r=24) for k, b, c in zip(('st_h', 'co_hq'), B, (SKY, GOLD))]; [(_shade(cv, (b[0] + b[2]) / 2 - 220, (b[1] + b[3]) / 2 - 60, (b[0] + b[2]) / 2 + 220, (b[1] + b[3]) / 2 + 60, .6 * a), big(cv, s, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 110, a, WHITE)) for s, b in zip(('西尔斯', 'Costco'), B)]; return
    r3d(cv, t, 'pva', at=((t - m1) % 3.0), snap=True, dy=P(-172, 0)); q1, q2 = on(t, m1 + .1), on(t, m2 + .1)
    if VERT: label(cv, '西尔斯：堆在一起', CX, 1350, 70, WHITE, q1, 'sans_black'); label(cv, 'Costco：顶着，四十多年' if t >= m4 else 'Costco：一块顶着一块', CX, 285, 72, GOLD, q2, 'sans_black')
    else: label(cv, '西尔斯：堆在一起', pt('pva', 'pile')[0], 200, 68, WHITE, q1, 'sans_black'); label(cv, 'Costco：顶着，四十多年' if t >= m4 else 'Costco：一块顶着一块', pt('pva', 'arch')[0], 200, 68, GOLD, q2, 'sans_black')


def s_z2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('z2', '因为只有一条', '几条互相顶', '对手就要', '而且，每多来', '石头反而', '它不是守在', '它是一边做', '一边变得', '芒格说的')
    if t < m1: shot(cv, t, 'sg_1', t0, m1); low(cv, t, t0 + .15, '为什么不止一条？', '最坚固的护城河', col=GOLD); return
    if t < m2: r3d(cv, t, 'steal', at=am(t, [(m1, 60), (m2, 118)])); say(cv, t, m1 + .1, ['只有一条', '学会这一样就够了'], WHITE); return
    if t < m4: loop3(cv, t, m2); say(cv, t, m2 + .1, ['几条互相顶着', '每一样都得做对']); return
    if t < m6: r3d(cv, t, 'crowd2', at=am(t, [(m4, 0), (m6, 298)])); say(cv, t, m4 + .1, ['每多来一位客人', '多压一份重量'], WHITE, te=m5 - .02); say(cv, t, m5 + .05, ['石头反而', '挤得更紧']); return
    if t < m9: cut(cv, t, [(m6, 'sg_12', {}), (m7, 'co_tus', {}), (m8, 'sg_fr', dict(z=(1.02, 1.1)))], m9); low(cv, t, m6 + .1, '不是守着，等别人来攻', None, te=m7 - .02); low(cv, t, m7 + .05, '一边做生意', None, te=m8 - .02); low(cv, t, m8 + .03, '一边变得更结实', col=GOLD); return
    shot(cv, t, 'mun_3', m9, t1, gain=.8); low(cv, t, m9 + .1, '大得出奇，就是这么来的', '查理·芒格', col=GOLD, size=P(74, 84))


def s_z3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('z3', '要紧的，不是', '是堆在一起', '一块石头，搬得走', '石头和石头之间', '搬不走', '还是顶在一起')
    if t < m1: loop3(cv, t, t0, 'loop5'); say(cv, t, t0 + .1, ['不止一条', '还不够'], WHITE); return
    if t < m3: r3d(cv, t, 'pva', at=((t - m1) % 3.0), snap=True, dy=P(-172, 0)); q1, q2 = pop(t, m2), pop(t, m6); (big(cv, '堆在一起？', CX, 1350, 80, q1[1], WHITE), big(cv, '顶在一起？', CX, 285, 96, q2[1], GOLD, GOLDG)) if VERT else (big(cv, '堆在一起？', pt('pva', 'pile')[0], 200, 96, q1[1], WHITE), big(cv, '顶在一起？', pt('pva', 'arch')[0], 200, 96, q2[1], GOLD, GOLDG)); return
    if t < m4: r3d(cv, t, 'steal', at=am(t, [(m3, 16), (m3 + 1.9, 70), (m4, 74)])); say(cv, t, m3 + .1, ['一块石头', '搬得走'], WHITE); return
    shot(cv, t, 'sg_jt', m4, t1, z=(1.05, 1.22), c0=(.45, .35)); low(cv, t, m4 + .1, '那股互相顶着的劲', '石头和石头之间', te=m5 - .02); low(cv, t, m5 + .02, '搬不走', '那股互相顶着的劲', col=GOLD)


def s_z4(cv, t, t0, t1):
    m0, m1, w1, w2, w3, w4, m2, w5, w6, w7 = M('z4', '到今天', '这一路', '愿意多付钱', '舍不得搬走', '越摊越薄', '绕不过去', '也看过', '学不走的合奏', '磨了近百年', '慢慢化掉'); deep(cv, t); wh = {4: w1, 2: w2, 3: w3, 8: w4, 9: w4 + .3, 15: w5, 18: w6, 19: w7}
    if t < m1:
        a = on(t, t0, .25); title(cv, '《企业的护城河》', a, GOLD, P(236, 150), P(64, 56)); wall(cv, t, a, lambda i: on(t, t0 + .1 + .10 * i, .3), y0=P(310, 205), h=P(1040, 690)); return
    seqs = [(m1, 1, '这一路，我们看过', None), (w1 - .5, 5, '让人愿意多付钱的品牌', '第 05 期'), (w2 - .1, 3, '舍不得搬走的客户', '第 03 期'), (w3 - .1, 4, '越摊越薄的成本', '第 04 期'), (w4 - .1, 9, '绕不过去的关口', '第 09、10 期'), (w5 - .4, 16, '学不走的合奏', '第 16 期'), (w6 - .1, 19, '磨了近百年的老桥', '第 19 期'), (w7 - .8, 20, '一块慢慢化掉的冰', '第 20 期')]
    i = max(k for k, q in enumerate(seqs) if t >= q[0] or k == 0); ts, ep, s, kk = seqs[i]; te = seqs[i + 1][0] if i + 1 < len(seqs) else t1; shot(cv, t, 'ep/%02d' % ep if ep not in EPV else EPV[ep], ts, te, cap=False); low(cv, t, ts + .06, s, kk)
EPV = {5: 'coke_ad', 9: 'toll', 1: 'moutai_bottle'}


def s_z5(cv, t, t0, t1):
    m1, m2 = M('z5', '都是同一句话', '明天，客人'); deep(cv, t); a = on(t, t0, .3); label(cv, '讲来讲去，一直在问', CX, P(520, 330), P(62, 64), MUTE, a, 'sans_black'); big(cv, '明天，客人凭什么，', CX, P(720, 500), P(108, 130), on(t, m2), WHITE); big(cv, '还选它？', CX, P(900, 690), P(150, 170), on(t, WT('z5', '还选它') - .1), GOLD, GOLDG)


def s_z6(cv, t, t0, t1):
    m1, m2, m3 = M('z6', '这才叫护城河', '答不上来', '也只是标签')
    if t < m2: loop3(cv, t, t0); say(cv, t, t0 + .1, ['答得上来', '别人又抢不走'], WHITE, te=m1 - .02); say(cv, t, m1 + .05, ['这才叫', '护城河']); return
    deep(cv, t); a = on(t, m2, .2); S = ('品牌', '规模', '生态', '数据', '技术', '渠道'); r = np.random.default_rng(3)
    for i, s in enumerate(S): c_, r_ = divmod(i, P(3, 2)) if VERT else divmod(i, 2); k = ease(lin(t, m2 + .12 * i, m2 + .12 * i + .5)); x = P(CX + (c_ - .5) * 460, CX + (c_ - 1) * 460); y = P(520, 380) + r_ * P(210, 230); tag(cv, s, x, y - 160 * (1 - k), a * k * (1 - .45 * on(t, m3)), GOLD, P(84, 84), dark=on(t, m3) > .5)
    label(cv, '也只是标签', CX, P(1160, 830), P(90, 90), PINK, on(t, m3), 'sans_black')


def s_z7(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z7', '就拿这句话', '也别忘了', '明天，别人', '还选你')
    if t < m2: cut(cv, t, [(t0, 'crowd_wh', dict(off=2.0)), (m1, 'nyc', dict(off=3.0))], m2); low(cv, t, t0 + .1, '再看到一家公司', None, te=m1 - .02); low(cv, t, m1 + .05, '就拿这句话，问它一遍'); return
    n = (_r3info('dawn_' + _o) or dict(n=300))['n']; r3d(cv, t, 'dawn', at=am(t, [(m2, 0), (t1, n - 1)]), dx=0, dy=P(0, 72), shade=.35); y = P(330, 180); label(cv, '也留一句，给自己', CX, y, P(70, 72), WHITE, fade(t, m2 + .1, m3 - .05, .3, .25), 'sans_black'); lx = CX
    if VERT: big(cv, '明天，别人凭什么，', CX, 330, 104, on(t, m3), WHITE); big(cv, '还选你？', CX, 490, 140, on(t, m4), GOLD, GOLDG)
    else: big(cv, '明天，别人凭什么，', 700, 200, 104, on(t, m3), WHITE); big(cv, '还选你？', 1390, 200, 124, on(t, m4), GOLD, GOLDG)
