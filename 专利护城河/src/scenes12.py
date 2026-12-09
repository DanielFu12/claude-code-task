# ═══════════════════════════ 第 12 期 · 专利与知识产权 · 分镜（竖版 / 横版同一套，按画幅排版）═══════════════════════════
# 本文件由 video.py 在全局命名空间里 exec（共用 video.py 的工具函数），不单独运行。
# 画面母题：围栏与到期日——一项技术画成一颗发光的“芯”（六边形），专利是围住它的一圈围栏（立柱 + 两道横栏），
# 围栏上挂一块倒计时牌。对手画成一群小点：被围栏挡回去 / 换一条路绕过去 / 等倒计时归零围栏倒下 / 翻进来，再被请出去。
# 秘密画成一只上了锁的保险柜：没有倒计时牌，可也没有围栏——被人带走、被人倒推出来，就收不回来。不用城墙、护城河。
# 这个动画让观众看见：谁都能用的技术，利润会被抹平；围栏挡住的只是“这一条路”“这些年”“你守得住的时候”。

TECH = (0.52, 0.84, 1.0)        # 技术
FENCE = GOLD                     # 专利围栏
RIVAL = (0.86, 0.50, 0.46)       # 对手
SECRET = (0.74, 0.64, 0.98)      # 秘密
KOD = (0.98, 0.80, 0.28)         # 柯达
QCB = (0.46, 0.64, 1.0)          # 高通
DRUG = (0.52, 0.86, 0.64)        # 药
SKY = (0.55, 0.78, 0.98)
AMBER = (0.98, 0.78, 0.35)
QCOL = (GOLD, SKY, TEAL)
QS = ('绕得开吗？', '还能围多久？', '守得住吗？')
PURPG = ((0.88, 0.82, 1.0), (0.58, 0.46, 0.92))
TECHG = ((0.82, 0.95, 1.0), (0.36, 0.66, 0.96))


def C(v, h): return P(v, h)


# ── 母题部件 ──
def hexpts(c, r, rot=0.0):
    return [(c[0] + r * math.cos(math.radians(60 * i + rot + 30)), c[1] + r * math.sin(math.radians(60 * i + rot + 30))) for i in range(6)]


def core(cv, c, r, a, col=TECH, t=0.0, pulse=True):
    """一项技术：发光的六边形芯（外框 + 内圈 + 六根电路线）"""
    if a <= 0.003: return
    k = 1 + (0.035 * math.sin(t * 2.2) if pulse else 0)
    L = layer(); fpoly(L, hexpts(c, r * k)); fill(cv, L, mix(col, INK, 0.72), 0.95 * a)
    L = layer(); poly(L, hexpts(c, r * k), 3, closed=True); circle(L, c, r * 0.34, 3)
    hi, ho = hexpts(c, r * 0.36), hexpts(c, r * 0.80)
    for p, q in zip(hi, ho): line(L, p, q, 2)
    for q in ho: circle(L, q, 4, fill=True)
    stroke_layer(cv, L, col, a, glow=0.9)


def rect_pts(box):
    x0, y0, x1, y1 = box; return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def fence(cv, box, a, k=1.0, col=FENCE, fall=0.0, gap=None, step=44, glow=0.5):
    """专利围栏：两道横栏 + 方形立柱，沿周长按 k 画出。fall：倒下（变暗变红，立柱下沉）；gap=(f0, f1)：周长上留缺口"""
    if a <= 0.003 or k <= 0.002: return
    c = mix(col, (0.55, 0.26, 0.22), fall); al = a * (1 - 0.6 * fall)
    def ok(f): return not (gap and gap[0] <= f <= gap[1])
    L = layer()
    for off in (-7, 7):
        x0, y0, x1, y1 = box; pts = rect_pts((x0 - off, y0 - off, x1 + off, y1 + off)); n = 160
        prev = None
        for i in range(n + 1):
            f = i / n
            if f > k or not ok(f): prev = None; continue
            p = ppos(pts, f)
            if prev is not None: line(L, prev, p, 3)
            prev = p
    pts = rect_pts(box); tot = plen(pts)[-1]; n = max(8, int(tot / step))
    for i in range(n):
        f = i / n
        if f > k or not ok(f): continue
        x, y = ppos(pts, f); dy = fall * 26 * (0.6 + 0.4 * ((i * 37) % 7) / 6)
        rect(L, x - 7, y - 16 + dy, x + 7, y + 16 + dy, r=3)
    stroke_layer(cv, L, c, al, glow=glow * (1 - fall))


def sign(cv, x, y, l1, l2, a, col=FENCE, w=None, s=1.0):
    """倒计时牌：两根吊绳 + 牌面（两行字）"""
    if a <= 0.003: return
    w = w or max(text_w(l1, 'sans_bold', 24 * s), text_w(l2, 'oswald', 46 * s) if l2.replace(' ', '').isascii() else text_w(l2, 'sans_black', 40 * s)) + 60
    h = 116 * s
    L = layer(); line(L, (x - w * 0.3, y - h / 2 - 30), (x - w * 0.3, y - h / 2), 2); line(L, (x + w * 0.3, y - h / 2 - 30), (x + w * 0.3, y - h / 2), 2)
    stroke_layer(cv, L, col, 0.8 * a)
    card(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(col, INK, 0.86), 0.95 * a, col, r=12, glow=0.5)
    label(cv, l1, x, y - 28 * s, int(24 * s), GREY, a, 'sans_bold')
    if l2.replace(' ', '').isascii(): label(cv, l2, x, y + 22 * s, int(46 * s), col, a, 'oswald')
    else: label(cv, l2, x, y + 22 * s, int(40 * s), col, a, 'sans_black')


def bounce(cv, t, starts, stops, col, a, r=10, speed=0.32):
    """对手的小点：冲向围栏、被挡回去（来回往返）"""
    if a <= 0.003: return
    L = layer()
    for j, (s, e) in enumerate(zip(starts, stops)):
        u = (t * speed + j * 0.137) % 1.0; k = 0.5 - 0.5 * math.cos(2 * math.pi * u)
        k = k ** 0.7
        circle(L, (s[0] + (e[0] - s[0]) * k, s[1] + (e[1] - s[1]) * k), r, fill=True)
    fill(cv, L, col, 0.92 * a)


def ring_pts(c, R, n, rot=0.0):
    return [(c[0] + R * math.cos(2 * math.pi * i / n + rot), c[1] + R * math.sin(2 * math.pi * i / n + rot)) for i in range(n)]


def toward(p, c, d):
    """从 p 朝 c 走到距 c 还有 d 的位置"""
    dx, dy = c[0] - p[0], c[1] - p[1]; L_ = math.hypot(dx, dy) or 1
    return (c[0] - dx / L_ * d, c[1] - dy / L_ * d)


def phone(cv, x, y, s, col, a, coin_=False):
    """一部手机（轮廓 + 屏幕）"""
    if a <= 0.003: return
    w, h = 34 * s, 62 * s
    L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=7 * s); fill(cv, L, mix(col, INK, 0.65), 0.95 * a)
    L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=False, w=2, r=7 * s)
    rect(L, x - w / 2 + 5 * s, y - h / 2 + 8 * s, x + w / 2 - 5 * s, y + h / 2 - 12 * s, fill=False, w=1, r=2)
    stroke_layer(cv, L, col, a, glow=0.3)


def lock(cv, c, s, col, a, opened=0.0):
    """保险柜的锁：锁体 + 锁梁（opened 时锁梁抬起）"""
    if a <= 0.003: return
    x, y = c
    L = layer(); rect(L, x - 70 * s, y - 20 * s, x + 70 * s, y + 90 * s, r=14 * s); fill(cv, L, mix(col, INK, 0.7), 0.95 * a)
    L = layer(); rect(L, x - 70 * s, y - 20 * s, x + 70 * s, y + 90 * s, fill=False, w=3, r=14 * s)
    dy = -26 * s * opened
    arc(L, (x, y - 20 * s + dy), 46 * s, 180, 360, 6); line(L, (x - 46 * s, y - 20 * s + dy), (x - 46 * s, y - 8 * s + dy * 0.2), 6)
    line(L, (x + 46 * s, y - 20 * s + dy), (x + 46 * s, y - 20 * s), 6)
    circle(L, (x, y + 28 * s), 12 * s, fill=True); line(L, (x, y + 34 * s), (x, y + 62 * s), 6)
    stroke_layer(cv, L, col, a, glow=0.8)


def q_nav(cv, active, a, done=()):
    """三个问题的固定导航条（02–04 段顶部）"""
    if VERT: xs, y, hw = [200 + i * 340 for i in range(3)], 250, 162
    else: xs, y, hw = [980 + i * 300 for i in range(3)], 120, 140
    for i, n in enumerate(QS):
        x = xs[i]; on = i == active; ok = i in done; c = QCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - hw, y - 30, x + hw, y + 30, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=30, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n.rstrip('？')), x, y, (27 if on else 23) if VERT else (24 if on else 21), col,
              a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def head(cv, s, a, col=WHITE, y=None, size=None, sub=None, x=None):
    """场景标题行（竖版居中；横版默认放在右栏）"""
    x = (W / 2 if VERT else GXC) if x is None else x
    label(cv, s, x, TY if y is None else y, size or P(40, 38), col, a, 'sans_black')
    if sub: label(cv, sub, x, (TY if y is None else y) + P(56, 52), 26, GREY, a, 'sans_bold')


def vbar(cv, x, ybase, w, h, col, a, lab=None, val=None, vcol=None, vsize=52, usize=24, unit='亿美元'):
    """竖直柱：柱底标签、柱顶数值"""
    if a <= 0.003: return
    L = layer(); rect(L, x - w / 2, ybase - max(4, h), x + w / 2, ybase, r=6); fill(cv, L, mix(col, INK, 0.2), 0.92 * a)
    if lab: label(cv, lab, x, ybase + 38, 28, WHITE, a, 'sans_black')
    if val: stat(cv, x, ybase - h - 44, val, unit, a, col=vcol or col, size=vsize, usize=usize)


def tline(cv, items, x0, y0, a, gap=None, size=30, dsize=24, col=GOLD, w=None):
    """竖向时间线：items = [(年份, 说明, 出现时刻, 颜色)]"""
    gap = gap or P(108, 104)
    n = len(items); oo = [ease(lin(0, 0, 1))]
    L = layer(); vis = [i for i, it in enumerate(items) if it[2] > 0.003]
    if len(vis) > 1: line(L, (x0, y0 + 20), (x0, y0 + vis[-1] * gap - 20), 2)
    stroke_layer(cv, L, (0.40, 0.42, 0.48), 0.9 * a)
    for i, (yr, d, o, c) in enumerate(items):
        if o <= 0.003: continue
        y = y0 + i * gap
        L = layer(); circle(L, (x0, y), 9, fill=True); fill(cv, L, c or col, a * o)
        label(cv, yr, x0 + 34, y - 20, dsize + 2, c or col, a * o, 'sans_black', anchor='l')
        label(cv, d, x0 + 34, y + 20, dsize, WHITE, a * o, 'sans_med', anchor='l')


# ═══════════════════════════ 引子 ═══════════════════════════
def sc_sasson(cv, t):
    """o1：1975 年，萨松的数码相机：三公斤多 / 一万像素 / 存一张 23 秒 → 公认的世界上第一台数码相机"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, 0.0, 0.9))
    head(cv, '1975 年 12 月 · 柯达的实验室', a * reveal(t, 'o1', '柯达的工程师'), KOD)
    kk = media_box(cv, t, 0.0, None, ('sasson', 'sasson2', 'kodak_tower'), a, box=P((150, 360, 930, 900), (80, 160, 900, 800)), edge=KOD,
                   sat=0.9, gain=0.97)
    cred(cv, [kk], a)
    cards = (('重量', '3.6', '公斤', '三公斤多'), ('照片', '1', '万像素', '一万个像素'), ('存一张', '23', '秒', '二十三秒'))
    for i, (k_, n, u, w_) in enumerate(cards):
        s_, o = pop(t, WT('o1', w_) - 0.15, 0.45)
        if VERT: x0 = 90 + i * 305; y0 = 945; x1, y1 = x0 + 285, y0 + 190
        else: x0 = 1000; y0 = 235 + i * 170; x1, y1 = 1780, y0 + 150
        stat_card(cv, x0, y0, x1, y1, k_, n, u, o * a, KOD, P(66, 70))
    of = reveal(t, 'o1', '公认的')
    if VERT: big(cv, '公认的世界上第一台数码相机', W / 2, 1215, 46, a=of * a, grad=GOLDG, glow=0.4)
    else: big(cv, '公认的世界上第一台数码相机', 1390, 800, 44, a=of * a, grad=GOLDG, glow=0.4)
    source(cv, 'IEEE 里程碑“手持数码相机，1975”；IEEE Spectrum（约 8 磅、100×100 像素、写入磁带 23 秒）', a)


def sc_kodak(cv, t):
    """o2：领先者 → 数码冲垮自己的胶卷 → 2012 年破产保护"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('o2') - 0.3, T('o2') + 0.4))
    head(cv, '柯达：这项技术的领先者', a, KOD)
    kk = media_box(cv, t, T('o2') - 0.3, None, ('kodak_film', 'kodak_tower', 'kodak_film2'), a, box=P((90, 360, 990, 780), MB), edge=KOD,
                   sat=0.9, gain=0.96)
    cred(cv, [kk], a)
    o1 = reveal(t, 'o2', '数码相机冲垮的')
    o2 = reveal(t, 'o2', '自己的胶卷生意')
    if VERT: ya, xa, xb = 900, 280, 790
    else: ya, xa, xb = 330, 1180, 1620
    chip(cv, '数码相机', xa, ya, o1 * a, TECH, 36)
    chip(cv, '柯达的胶卷生意', xb, ya, o2 * a, KOD, 36)
    if o1 > 0.003:
        L = layer(); arrow(L, (xa + 115, ya), (xb - 160, ya), 4, 16); stroke_layer(cv, L, RED, o1 * a, glow=0.5)
    strike(cv, xb, ya, text_w('柯达的胶卷生意', 'sans_bold', 36) + 30, ease(lin(t, WT('o2', '胶卷生意'), WT('o2', '胶卷生意') + 0.6)), o2 * a)
    s_, ob = pop(t, WT('o2', '破产保护') - 0.25, 0.5)
    if VERT: card(cv, 190, 1030, 890, 1200, (0.12, 0.06, 0.06), 0.92 * ob * a, RED, glow=0.4); yy = 1115
    else: card(cv, 1030, 500, 1770, 680, (0.12, 0.06, 0.06), 0.92 * ob * a, RED, glow=0.4); yy = 590
    label(cv, '2012 年 1 月', GXC, yy - 36, 30, GREY, ob * a, 'sans_bold')
    label(cv, '柯达申请破产保护', GXC, yy + 24, 46, RED, ob * a, 'sans_black')
    source(cv, '柯达公告（2012-01-19，申请美国破产法第 11 章保护）', a)


def sc_qcom(cv, t):
    """o3–o4：高通不做手机 → 全世界的手机都给它交钱（钱从一部部手机流向高通）"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('o3') - 0.3, T('o3') + 0.4))
    o1, o2 = xfade(t, T('o4') - 0.05, 0.7); o1 *= a; o2 *= a
    if o1 > 0.003:
        head(cv, '高通：开发出手机通信的关键技术', o1, QCB)
        kk = media_box(cv, t, T('o3') - 0.3, vpick('qcom_v'), ('qcom_hq', 'qcom_chip', 'qcom_hq2'), o1, box=P((90, 360, 990, 830), MB), edge=QCB)
        cred(cv, [kk], o1)
        s_, oy = pop(t, WT('o3', '一九九九年底') - 0.2, 0.45)
        cx, cy = (W / 2, 1010) if VERT else (1390, 420)
        card(cv, cx - 380, cy - 90, cx + 380, cy + 90, (0.08, 0.09, 0.12), 0.92 * oy * o1, QCB, glow=0.3)
        label(cv, '1999 年底', cx, cy - 40, 28, GREY, oy * o1, 'sans_bold')
        label(cv, '卖掉手机业务', cx, cy + 22, 46, WHITE, oy * o1, 'sans_black')
        on = reveal(t, 'o3', '不再自己做手机')
        label(cv, '从此不再自己做手机', cx, cy + P(150, 160), 34, QCB, on * o1, 'sans_black')
        source(cv, '高通公告：手机业务售予京瓷（1999-12 签约，2000-02 完成）', o1)
    if o2 <= 0.003: return
    # 一部部手机（各家厂商）→ 每卖一部，就有一笔钱流向高通
    if VERT: hub = (540, 900); ph = [(150 + 156 * (i % 6), 420 + 150 * (i // 6)) for i in range(12)]
    else: hub = (1000, 520); ph = [(150 + 130 * (i % 5), 240 + 140 * (i // 5)) for i in range(15)]
    cols = (SKY, (0.80, 0.80, 0.86), TEAL, (0.95, 0.66, 0.50), (0.70, 0.66, 0.96), AMBER)
    head(cv, '全世界的手机厂商，大多还要交专利费', o2 * reveal(t, 'o4', '全世界的手机厂商'), WHITE, y=P(300, 150) if VERT else 150)
    for i, p in enumerate(ph):
        oi = ease(lin(t, T('o4') + 0.15 * i - 0.3, T('o4') + 0.15 * i)) * o2
        phone(cv, p[0], p[1], 1.25 if VERT else 1.1, cols[i % len(cols)], oi)
        if oi > 0.5:
            flow(cv, [(p[0], p[1] + 45), hub], t + i * 0.37, GOLD, (oi - 0.5) * 2 * 0.9, n=2, speed=0.45, r=6)
    node(cv, hub[0], hub[1], 74, QCB, o2, glow=0.9)
    label(cv, '高通', hub[0], hub[1], 40, WHITE, o2, 'sans_black')
    s_, os_ = pop(t, WT('o4', '五十六亿美元') - 0.2, 0.5)
    s2, op = pop(t, WT('o4', '百分之七十二') - 0.2, 0.5)
    if VERT:
        stat_card(cv, 90, 1030, 530, 1250, '2025 财年 · 专利授权收入', '56', '亿美元', os_ * o2, GOLD, 80, GOLDG)
        stat_card(cv, 550, 1030, 990, 1250, '税前利润率', '72', '%', op * o2, GOLD, 80, GOLDG)
    else:
        stat_card(cv, 1260, 250, 1800, 500, '2025 财年 · 专利授权收入', '56', '亿美元', os_ * o2, GOLD, 86, GOLDG)
        stat_card(cv, 1260, 540, 1800, 790, '税前利润率', '72', '%', op * o2, GOLD, 86, GOLDG)
    source(cv, '高通 2025 财年年报（QTL 分部：收入 55.82 亿美元，税前利润率 72%）', o2)


def sc_why(cv, t):
    """o5：一个发明了技术、没守住生意；一个不做手机、一直在收钱 → 技术领先，为什么不等于护城河？"""
    bg(cv, t, (0.065, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.4))
    rows = ((KOD, '柯达', '发明了技术', '却没守住自己的生意', ('sasson', 'kodak_tower'), '发明了技术', RED),
            (QCB, '高通', '连手机都不做', '却一直在收钱', ('qcom_hq', 'qcom_chip'), '连手机都不做', TEAL))
    for i, (col, n, l1, l2, ks, w_, c2) in enumerate(rows):
        o = reveal(t, 'o5', w_, 0.5) * a
        if VERT: x0 = 90 + i * 460; y0 = 330; x1, y1 = x0 + 440, 950
        else: x0 = 110 + i * 870; y0 = 150; x1, y1 = x0 + 830, 680
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        k = thumb(cv, ks, x0 + 16, y0 + 16, x1 - 16, y0 + P(330, 300), o, edge=col)
        cx = (x0 + x1) / 2
        label(cv, n, cx, y0 + P(390, 360), 44, col, o, 'sans_black')
        label(cv, l1, cx, y0 + P(460, 420), 30, WHITE, o, 'sans_bold')
        o2 = reveal(t, 'o5', '却没守住' if i == 0 else '却一直从别人') * o
        label(cv, l2, cx, y0 + P(520, 470), 30, c2, o2, 'sans_black')
    oq = reveal(t, 'o5', '技术领先') * a
    if VERT:
        big(cv, '技术领先，', W / 2, 1080, 70, a=oq, color=WHITE, glow=0.3)
        big(cv, '为什么不等于护城河？', W / 2, 1190, 70, a=oq, grad=GOLDG, glow=0.6)
    else:
        big(cv, '技术领先，为什么不等于护城河？', W / 2, 780, 72, a=oq, grad=GOLDG, glow=0.6)


def sc_title(cv, t):
    bg(cv, t, (0.07, 0.075, 0.09)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.30)
    c = P((540, 1180), (960, 760)); box = P((330, 1040, 750, 1320), (760, 660, 1160, 860))
    core(cv, c, P(70, 52), ease(lin(u, 0.2, 0.9)), TECH, t)
    fence(cv, box, 1.0, k=ease(lin(u, 0.6, 2.2)), glow=0.8)
    starts = ring_pts(c, P(420, 520), 10, 0.3)
    stops = [toward(p, c, P(250, 230)) for p in starts]
    bounce(cv, t, starts, stops, RIVAL, 0.85 * ease(lin(u, 1.8, 2.6)), r=P(11, 9))
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    if VERT:
        big(cv, '技术领先，', W / 2, 400, 96, a=o, scale=sc_, color=WHITE, glow=0.3)
        big(cv, '为什么不等于', W / 2, 530, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
        big(cv, '护城河？', W / 2, 660, 110, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    else:
        big(cv, '技术领先，为什么不等于护城河？', W / 2, 230, 90, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    yy = P(820, 380)
    big(cv, '专利与知识产权', W / 2, yy, 60, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.16)
    label(cv, 'PATENTS & TRADE SECRETS', W / 2, yy + 76, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 12 期', W / 2, yy + 130, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════════ 01 · 技术本身不收钱 ═══════════════════════════
def sc_copy(cv, t):
    """p1–p2：一项技术，只要别人也能用 → 大家做出一样的东西 → 比价 → 多赚的那部分被价格战吃掉"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    big(cv, '一项技术，怎样才能', W / 2 if VERT else 560, P(250, 190), P(52, 46), a=a, color=WHITE, glow=0.2)
    big(cv, '一直替你赚钱？', W / 2 if VERT else 560, P(330, 262), P(60, 54), a=a, grad=GOLDG, glow=0.5)
    c = P((540, 700), (560, 610)); R = P(250, 230)
    core(cv, c, P(76, 66), a, TECH, t)
    pts = ring_pts(c, R, 8, -math.pi / 2 + math.pi / 8)
    for j, p in enumerate(pts):
        oj = ease(lin(t, WT('p2', '别人也能用') + 0.08 * j - 0.3, WT('p2', '别人也能用') + 0.08 * j + 0.2)) * a
        if oj <= 0.003: continue
        L = layer(); spoke(L, c, p, gap=P(96, 86), w=2); stroke_layer(cv, L, TECH, 0.35 * oj)
        core(cv, p, P(32, 30), oj, mix(TECH, RIVAL, 0.5), t + j, pulse=False)
    o3 = reveal(t, 'p2', '一样的东西')
    k = ease(lin(t, WT('p2', '比谁更便宜'), WT('p2', '吃掉了', end=True)))
    fo_, fi_ = xfade(t, WT('p2', '吃掉了'), 0.6)
    ly = c[1] + R + P(70, 64)
    label(cv, '大家做出一样的东西', c[0], ly, 34, WHITE, o3 * (fo_ if VERT else 1) * a, 'sans_black')
    op = reveal(t, 'p2', '比谁更便宜')
    PRICE = mix(GOLD, INK, 0.25); COST = (0.30, 0.32, 0.38)
    if op > 0.003:
        if VERT:
            x0, x1, yb = 290, 910, 1130
            hbar(cv, x0, yb, x1, 1.0 - 0.55 * k, PRICE, op * a, 40)
            hbar(cv, x0, yb + 64, x1, 0.45, COST, op * a, 40, bgc=(0.12, 0.12, 0.14))
            label(cv, '价格', x0 - 30, yb, 28, GOLD, op * a, 'sans_black', anchor='r')
            label(cv, '成本', x0 - 30, yb + 64, 28, GREY, op * a, 'sans_black', anchor='r')
            om = op * (1 - k)
            if om > 0.02:
                xm = x0 + (x1 - x0) * (0.45 + 0.55 * (1 - k) / 2)
                label(cv, '多赚的部分', xm, yb - 48, 24, GOLD, om * a, 'sans_bold')
        else:
            x0, y0, x1, y1 = 1060, 340, 1780, 760
            label(cv, '比谁更便宜', (x0 + x1) / 2, y0 - 10, 34, WHITE, op * a, 'sans_black')
            yb = y1; hp = (y1 - y0 - 100) * (1.0 - 0.55 * k); hc = (y1 - y0 - 100) * 0.45
            xp, xc = (x0 + x1) / 2 - 130, (x0 + x1) / 2 + 130
            L = layer(); rect(L, xp - 100, yb - hp, xp + 100, yb, r=8); fill(cv, L, PRICE, 0.92 * op * a)
            L = layer(); rect(L, xc - 100, yb - hc, xc + 100, yb, r=8); fill(cv, L, COST, op * a)
            L = layer(); line(L, (xp - 100, yb - hc), (xc + 100, yb - hc), 2); stroke_layer(cv, L, GREY, 0.5 * op * a)
            label(cv, '价格', xp, yb + 36, 28, GOLD, op * a, 'sans_black')
            label(cv, '成本', xc, yb + 36, 28, GREY, op * a, 'sans_black')
            om = op * (1 - k)
            if om > 0.02: label(cv, '多赚的部分', xp - 120, yb - (hp + hc) / 2, 24, GOLD, om * a, 'sans_bold', anchor='r')
    oe = fi_ * reveal(t, 'p2', '吃掉了', 0.3, 0.0)
    if VERT: label(cv, '多赚的那部分，被价格战吃掉了', W / 2, ly, 34, RED, oe * a, 'sans_black')
    else: label(cv, '多赚的那部分，被价格战吃掉了', 1420, 860, 32, RED, oe * a, 'sans_black')


def sc_two(cv, t):
    """p3：值钱的不只是“我会”，更是“别人不能用” → 两种办法：法律不许 / 别人不知道"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('p3') - 0.3, T('p3') + 0.4))
    o1 = reveal(t, 'p3', '我会'); o2 = reveal(t, 'p3', '别人不能用')
    if VERT:
        label(cv, '不只是', 300, 380, 30, GREY, o1 * a, 'sans_bold'); big(cv, '“我会”', 300, 470, 72, a=o1 * a, color=WHITE, glow=0.2)
        label(cv, '更是', 780, 380, 30, GREY, o2 * a, 'sans_bold'); big(cv, '“别人不能用”', 780, 470, 72, a=o2 * a, grad=GOLDG, glow=0.6)
    else:
        label(cv, '不只是', 560, 200, 30, GREY, o1 * a, 'sans_bold'); big(cv, '“我会”', 560, 285, 76, a=o1 * a, color=WHITE, glow=0.2)
        label(cv, '更是', 1360, 200, 30, GREY, o2 * a, 'sans_bold'); big(cv, '“别人不能用”', 1360, 285, 76, a=o2 * a, grad=GOLDG, glow=0.6)
    ow = reveal(t, 'p3', '有两种办法')
    label(cv, '让别人不能用，有两种办法', W / 2, P(620, 410), 36, WHITE, ow * a, 'sans_black')
    for i, (n, d, w_, col) in enumerate((('法律不许', '专利', '法律不许', GOLD), ('别人不知道', '技术秘密', '别人不知道', SECRET))):
        o = reveal(t, 'p3', w_, 0.5) * a
        if VERT: x0 = 90 + i * 460; y0 = 700; x1, y1 = x0 + 440, 1200
        else: x0 = 330 + i * 660; y0 = 470; x1, y1 = x0 + 600, 860
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        cx = (x0 + x1) / 2; cy = y0 + P(170, 140)
        if i == 0:
            core(cv, (cx, cy), P(46, 40), o, TECH, t)
            fence(cv, (cx - P(100, 90), cy - P(90, 80), cx + P(100, 90), cy + P(90, 80)), o, 1.0, step=34)
        else:
            lock(cv, (cx, cy - 20), P(0.9, 0.8), SECRET, o)
        label(cv, n, cx, y1 - P(150, 120), 44, col, o, 'sans_black')
        label(cv, d, cx, y1 - P(80, 60), 30, GREY, o, 'sans_bold')


def sc_deal(cv, t):
    """p4–p5：专利是一笔交易：你公开发明 ↔ 国家给你一段独占期（中国发明专利 20 年，从申请日算）；两个代价"""
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    head(cv, '专利，其实是一笔交易', a * reveal(t, 'p4', '一笔交易'), GOLD)
    o1, o2 = xfade(t, T('p5') - 0.05, 0.7); o1 *= a; o2 *= a
    # 交易：你 → 公开发明 → 全社会；国家 → 一段时间的独占 → 你
    if VERT: you, soc = (220, 560), (860, 560); doc = (90, 380, 990, 760)
    else: you, soc = (200, 440), (840, 440); doc = (80, 200, 940, 680)
    if o1 > 0.003:
        ou = reveal(t, 'p4', '你把发明写清楚')
        node(cv, you[0], you[1], 66, GOLD, ou * o1); label(cv, '你', you[0], you[1], 40, WHITE, ou * o1, 'sans_black')
        og = reveal(t, 'p4', '公开给全社会')
        node(cv, soc[0], soc[1], 66, SKY, og * o1); label(cv, '全社会', soc[0], soc[1], 30, WHITE, og * o1, 'sans_black')
        mx = (you[0] + soc[0]) / 2
        k = pick('patent_dwg', 'patent_dwg2')
        if k:
            pw, ph_ = P(150, 140), P(190, 180)
            pic(cv, k, mx - pw / 2, you[1] - ph_ - 40, mx + pw / 2, you[1] - 40, ou * o1, 1.0, edge=GOLD, sat=0.0, gain=1.0)
        L = layer(); arrow(L, (you[0] + 80, you[1] + 10), (soc[0] - 80, you[1] + 10), 4, 16); stroke_layer(cv, L, GOLD, og * o1, glow=0.5)
        label(cv, '把发明写清楚、公开', mx, you[1] + 50, 26, GOLD, og * o1, 'sans_bold')
        os_ = reveal(t, 'p4', '国家给你一段时间')
        L = layer(); arrow(L, (soc[0] - 80, you[1] + 120), (you[0] + 80, you[1] + 120), 4, 16); stroke_layer(cv, L, TEAL, os_ * o1, glow=0.5)
        label(cv, '国家给你一段独占期', mx, you[1] + 160, 26, TEAL, os_ * o1, 'sans_bold')
        label(cv, '别人不经你同意，不能拿它做生意', mx, you[1] + 205, 26, WHITE, reveal(t, 'p4', '不能拿它做生意') * o1, 'sans_med')
        if k: cred(cv, [k], ou * o1)
    if o2 > 0.003:
        for i, (n, d, w_) in enumerate((('代价一', '有期限', '一是有期限'), ('代价二', '发明已经公开', '二是发明已经公开'))):
            o = reveal(t, 'p5', w_, 0.5) * o2
            if VERT: x0 = 90 + i * 460; y0 = 400; x1, y1 = x0 + 440, 680
            else: x0 = 110 + i * 430; y0 = 260; x1, y1 = x0 + 400, 560
            card(cv, x0, y0, x1, y1, (0.10, 0.08, 0.08), 0.92 * o, RED, glow=0.3)
            label(cv, n, (x0 + x1) / 2, y0 + 70, 28, GREY, o, 'sans_bold')
            label(cv, d, (x0 + x1) / 2, y0 + 160, 40, WHITE, o, 'sans_black')
    # 期限条：申请日 → 20 年 → 到期，谁都可以照着做
    oc = reveal(t, 'p4', '在中国')
    if VERT: x0, x1, y = 130, 950, 1010
    else: x0, x1, y = 1030, 1790, 460
    if oc > 0.003:
        kk = ease(lin(t, WT('p4', '二十年') - 0.3, WT('p4', '算起', end=True)))
        hbar(cv, x0, y, x1, kk, GOLD, oc * a, 46)
        label(cv, '申请日', x0, y + 62, 26, GREY, oc * a, 'sans_bold', anchor='l')
        label(cv, '到期', x1, y + 62, 26, GREY, oc * a, 'sans_bold', anchor='r')
        stat(cv, (x0 + x1) / 2, y - 80, '20', '年', oc * a * ease(lin(kk, 0.3, 0.8)), col=GOLD, size=70, usize=32)
        label(cv, '中国 · 发明专利', (x0 + x1) / 2, y - P(150, 150), 26, GREY, oc * a, 'sans_bold')
    oe = reveal(t, 'p5', '谁都可以照着做')
    if oe > 0.003:
        if VERT: label(cv, '期限一到，谁都可以照着做', W / 2, 1180, 36, RED, oe * a, 'sans_black')
        else: label(cv, '期限一到，谁都可以照着做', 1410, 700, 36, RED, oe * a, 'sans_black')
    source(cv, '《中华人民共和国专利法》第 42 条：发明专利权的期限为二十年，自申请日起计算', a * oc)


def sc_secret(cv, t):
    """p6：技术秘密：不公开、没有期限；法律只管偷，不管自己研究出来、不管从产品倒推出来"""
    bg(cv, t, (0.07, 0.065, 0.09))
    a = ease(lin(t, T('p6') - 0.3, T('p6') + 0.4))
    head(cv, '别人不知道：技术秘密', a, SECRET)
    c = P((540, 620), (520, 480))
    lock(cv, c, P(1.25, 1.2), SECRET, a)
    ol = reveal(t, 'p6', '也没有期限')
    if VERT: chip(cv, '不用公开 · 没有期限', 540, 870, ol * a, SECRET, 34)
    else: chip(cv, '不用公开 · 没有期限', 520, 740, ol * a, SECRET, 34)
    rows = (('偷来的', '法律管', '✓', '偷来的'), ('别人自己研究出来的', '法律不管', '✗', '自己研究出来的'), ('从你卖出去的产品里倒推出来的', '法律不管', '✗', '倒推出来的'))
    for i, (n, d, mk, w_) in enumerate(rows):
        o = reveal(t, 'p6', w_, 0.5) * a
        if VERT: x0, y = 90, 990 + i * 100; x1 = 990
        else: x0, y = 960, 300 + i * 150; x1 = 1800
        card(cv, x0, y - 40, x1, y + 40, (0.09, 0.09, 0.11), 0.9 * o, mix(SECRET, GREY, 0.4), r=12, glow=0.2)
        label(cv, n, x0 + 30, y, 30, WHITE, o, 'sans_bold', anchor='l')
        check(cv, x1 - 190, y, mk, o, 34)
        label(cv, d, x1 - 150, y, 28, TEAL if mk == '✓' else RED, o, 'sans_black', anchor='l')
    source(cv, '最高法侵犯商业秘密司法解释（法释〔2020〕7 号）第 14 条：反向工程、自行研发不构成侵权', a * reveal(t, 'p6', '自己研究出来的'))


def runner(cv, box, t, a, gap, col1=TECH, col2=RIVAL):
    """领先者与追赶者：两个点在跑道上跑，gap 是两者的距离（0..1）"""
    x0, y0, x1, y1 = box; ym = (y0 + y1) / 2
    L = layer(); line(L, (x0, ym + 26), (x1, ym + 26), 2); stroke_layer(cv, L, (0.36, 0.38, 0.44), 0.9 * a)
    xl = x0 + (x1 - x0) * (0.55 + 0.35 * ((t * 0.12) % 1.0) * 0)
    xl = x0 + (x1 - x0) * 0.78; xc = xl - (x1 - x0) * 0.6 * gap
    L = layer(); circle(L, (xl, ym), 15, fill=True); fill(cv, L, col1, 0.95 * a)
    L = layer(); circle(L, (xc, ym), 15, fill=True); fill(cv, L, col2, 0.95 * a)


def sc_four(cv, t):
    """p7：常被当成护城河的另外两样：技术领先（只是跑在前面）、做生意的本事（挡不住别人用同样的技术）"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('p7') - 0.3, T('p7') + 0.4))
    head(cv, '还有两样东西，常被当成护城河', a, WHITE)
    items = (('技术领先', '只是跑在前面', '别人迟早追得上', TECH, '技术领先'),
             ('法律排他', '专利', '法律不许', GOLD, None),
             ('技术秘密', '不公开', '别人不知道', SECRET, None),
             ('做生意的本事', '产品、渠道、管理', '挡不住别人用同样的技术', AMBER, '把技术做成生意的本事'))
    for i, (n, d1, d2, col, w_) in enumerate(items):
        o = (reveal(t, 'p7', w_, 0.5) if w_ else 0.55) * a
        if VERT: x0 = 90 + (i % 2) * 460; y0 = 380 + (i // 2) * 440; x1, y1 = x0 + 440, y0 + 410
        else: x0 = 110 + i * 430; y0 = 230; x1, y1 = x0 + 400, 820
        cx = (x0 + x1) / 2
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4 if w_ else 0.0)
        label(cv, n, cx, y0 + 60, 38, col, o, 'sans_black')
        if i == 0:
            g = 1.0 - 0.85 * ease(lin(t, WT('p7', '别人迟早追得上') - 0.4, WT('p7', '别人迟早追得上') + 1.2))
            runner(cv, (x0 + 40, y0 + P(150, 220), x1 - 40, y0 + P(210, 280)), t, o, g)
            label(cv, '领先者', x0 + 40 + (x1 - x0 - 80) * 0.78, y0 + P(140, 210) - 10, 22, TECH, o, 'sans_bold')
            o3 = reveal(t, 'p7', '数码相机后来') * o
            if not VERT: thumb(cv, ('digicam', 'digicams'), x0 + 20, y0 + 340, x1 - 20, y0 + 470, o3, edge=TECH)
        elif i == 1:
            core(cv, (cx, y0 + P(190, 300)), P(34, 40), o, TECH, t)
            fence(cv, (cx - P(74, 86), y0 + P(190, 300) - P(64, 76), cx + P(74, 86), y0 + P(190, 300) + P(64, 76)), o, 1.0, step=30)
        elif i == 2:
            lock(cv, (cx, y0 + P(180, 290)), P(0.62, 0.75), SECRET, o)
        else:
            core(cv, (cx, y0 + P(190, 300)), P(34, 40), o, TECH, t)
            for j, p in enumerate(ring_pts((cx, y0 + P(190, 300)), P(80, 104), 6, 0.4)):
                core(cv, p, P(16, 18), o * reveal(t, 'p7', '挡不住别人'), RIVAL, t, pulse=False)
        label(cv, d1, cx, y1 - P(110, 150), 28, WHITE, o, 'sans_bold')
        if i in (0, 3):
            cc = RED if i == 0 else RED
            ow = reveal(t, 'p7', '别人迟早追得上' if i == 0 else '挡不住别人') * o
            quote_block(cv, wrap(d2, 9 if VERT else 9), cx, y1 - P(60, 95), 26, ow, 'sans_black', cc, 1.3, anchor='c')
        else:
            label(cv, d2, cx, y1 - P(60, 95), 26, GREY, o, 'sans_bold')
    source(cv, '本片的归纳：技术领先、法律排他、技术秘密、商业化能力是四件事', a)


def sc_fence(cv, t):
    """p8–p9：专利像一道围栏，围住一项技术；对手进不来 → 三个弱点：绕得开吗 / 立多久 / 守得住吗"""
    bg(cv, t, (0.07, 0.07, 0.08)); dust(cv, t, GOLD, 0.22)
    a = ease(lin(t, T('p8') - 0.3, T('p8') + 0.4))
    head(cv, '专利，像一道围栏', a, GOLD)
    c = P((540, 690), (960, 470)); box = P((300, 470, 780, 910), (700, 260, 1220, 680))
    core(cv, c, P(80, 76), a, TECH, t)
    fence(cv, box, a, ease(lin(t, WT('p8', '一道围栏') - 0.3, WT('p8', '围住一项技术', end=True) + 0.3)), glow=0.8)
    ob = reveal(t, 'p8', '别人不能进来用') * (1 - reveal(t, 'p9', '绕得开吗'))
    starts = ring_pts(c, P(470, 470), 9, 0.2)
    if not VERT: starts = [(c[0] + (p[0] - c[0]) * 1.1, c[1] + (p[1] - c[1]) * 0.68) for p in starts]
    stops = [toward(p, c, P(290, 300)) for p in starts]
    bounce(cv, t, starts, stops, RIVAL, ob * a, r=11)
    # p9：三个弱点
    o1 = reveal(t, 'p9', '绕得开吗'); o2 = reveal(t, 'p9', '还能立多久'); o3 = reveal(t, 'p9', '你守得住吗')
    if o1 > 0.003:
        p0 = (box[0] - P(220, 300), c[1]); p2 = (box[2] + P(220, 300), c[1])
        pts = bez(p0, (c[0], box[3] + P(240, 220)), p2, 30)
        path(cv, pts, RIVAL, o1 * a, 1.0, 4, 0.4, dash=14)
        flow(cv, pts, t, RIVAL, o1 * a, n=4, speed=0.22, r=9)
    if o2 > 0.003: sign(cv, c[0], box[1] - 60, '还剩', '7 年', o2 * a, s=0.8)
    if o3 > 0.003:
        u = ((t - WT('p9', '你守得住吗')) * 0.6) % 1.0
        px = box[0] - 60 + (c[0] - 90 - box[0] + 60) * u; py = c[1] - 120 * math.sin(math.pi * min(1, u * 1.2))
        L = layer(); circle(L, (px, py), 12, fill=True); fill(cv, L, RED, o3 * a)
    for i, (n, w_) in enumerate(zip(QS, ('绕得开吗', '还能立多久', '你守得住吗'))):
        o = reveal(t, 'p9', w_) * a
        if VERT: chip(cv, '%s %s' % ('①②③'[i], n), 200 + i * 340, 1180, o, QCOL[i], 30)
        else: chip(cv, '%s %s' % ('①②③'[i], n), 560 + i * 400, 830, o, QCOL[i], 30)


# ═══════════════════════════ 02 · 第一个问题：绕得开吗？ ═══════════════════════════
def roads(cv, t, box, a, alt=0.0, dimf=0.0, col=GOLD):
    """左边一群对手、右边是市场；上路被围栏挡住，下路（另一种办法）绕过去"""
    x0, y0, x1, y1 = box; ym = (y0 + y1) / 2
    src, dst = (x0 + 40, ym), (x1 - 40, ym)
    s2, d2 = (src[0] + 56, ym), (dst[0] - 56, ym)
    up = bez(s2, ((x0 + x1) / 2, y0 - 60), d2, 30); dn = bez(s2, ((x0 + x1) / 2, y1 + 60), d2, 30)
    path(cv, up, (0.42, 0.44, 0.50), a, 1.0, 4, 0.2)
    c = ppos(up, 0.5); fb = (c[0] - 90, c[1] - 70, c[0] + 90, c[1] + 70)
    core(cv, c, 38, a, TECH, t)
    fence(cv, fb, a * (1 - 0.6 * dimf), 1.0, col, step=32)
    node(cv, dst[0], dst[1], 50, TEAL, a); label(cv, '市场', dst[0], dst[1], 26, WHITE, a, 'sans_black')
    node(cv, src[0], src[1], 50, RIVAL, a); label(cv, '对手', src[0], src[1], 26, WHITE, a, 'sans_black')
    if alt > 0.003:
        path(cv, dn, RIVAL, a * alt, alt, 4, 0.4)
        flow(cv, dn, t, RIVAL, a * alt, n=5, speed=0.2, r=9)
        cd = ppos(dn, 0.5); core(cv, cd, 30, a * alt, mix(TECH, RIVAL, 0.5), t, pulse=False)
    return up, dn, c, fb


def sc_around(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    q_nav(cv, 0, a)
    box = P((110, 520, 970, 1020), (300, 330, 1620, 720))
    alt = ease(lin(t, WT('a1', '换一个办法') - 0.2, WT('a1', '同样的事', end=True)))
    dimf = reveal(t, 'a1', '只是摆设')
    up, dn, c, fb = roads(cv, t, box, a, alt, dimf)
    starts = [(box[0] + 90, (box[1] + box[3]) / 2 - 20 + 0 * j) for j in range(3)]
    bounce(cv, t, [ppos(up, 0.08 + 0.04 * j) for j in range(3)], [ppos(up, 0.36) for j in range(3)], RIVAL, a * (1 - alt), r=9)
    o = reveal(t, 'a1', '换一个办法')
    label(cv, '换一个办法，也能做到同样的事', W / 2 if VERT else 960, P(1140, 820), 32, RIVAL, o * a, 'sans_black')
    od = reveal(t, 'a1', '只是摆设')
    label(cv, '围栏就只是摆设', c[0], fb[1] - 40, 30, RED, od * a, 'sans_black')


def sc_sep(cv, t):
    """a2：技术写进通信标准 → 手机要联网就要按标准来 → 每一部都要经过高通的围栏（标准必要专利）"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('a2') - 0.3, T('a2') + 0.4))
    q_nav(cv, 0, a)
    kk = media_box(cv, t, T('a2') - 0.3, vpick('tower_v', 'phone_v'), ('tower', 'tower2', 'qcom_chip'), a, box=P((90, 330, 990, 650), (80, 200, 900, 760)), edge=QCB)
    cred(cv, [kk], a)
    if VERT: x0, x1, yr, gx = 110, 970, 960, 600
    else: x0, x1, yr, gx = 1000, 1800, 470, 1420
    os_ = reveal(t, 'a2', '通信标准')
    # 一条“标准”的路：所有手机都要走
    L = layer(); rect(L, x0, yr - 34, x1, yr + 34, r=34); fill(cv, L, mix(QCB, INK, 0.75), 0.9 * os_ * a)
    label(cv, '通信标准 · 3G / 4G / 5G', (x0 + gx) / 2 - 20, yr - P(90, 90), 28, QCB, os_ * a, 'sans_black')
    og = reveal(t, 'a2', '绕不开这些专利')
    fence(cv, (gx - 26, yr - 120, gx + 26, yr - 46), og * a, 1.0, step=24)
    fence(cv, (gx - 26, yr + 46, gx + 26, yr + 120), og * a, 1.0, step=24)
    ph = reveal(t, 'a2', '手机要联网')
    if ph > 0.003:
        for j in range(5):
            u = (t * 0.16 + j / 5) % 1.0; x = x0 + 40 + (x1 - x0 - 80) * u
            phone(cv, x, yr, 0.75, SKY, ph * a * min(1, 8 * u, 8 * (1 - u)))
            if og > 0.003 and x > gx:
                cu = clamp((x - gx) / 140)
                if cu < 1: coin(cv, gx + 10, yr + 70 + 110 * cu, og * a * (1 - cu) * min(1, 8 * u, 8 * (1 - u)), GOLD, 10)
        node(cv, gx, yr + P(230, 230), 46, QCB, og * a); label(cv, '高通', gx, yr + P(230, 230), 24, WHITE, og * a, 'sans_black')
    s_, oe = pop(t, WT('a2', '标准必要专利') - 0.2, 0.5)
    if VERT: chip(cv, '标准必要专利', 300, 1210, oe * a, GOLD, 34)
    else: chip(cv, '标准必要专利', 1170, 760, oe * a, GOLD, 34)
    source(cv, '标准必要专利（SEP）：实施某项技术标准时必然用到的专利', a * oe)


def sc_royalty(cv, t):
    """a3：不按芯片算，按整部手机的售价收比例；5G 多模 3.25%，售价最多按 500 美元算 → 一部最多 16.25 美元"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('a3') - 0.3, T('a3') + 0.4))
    q_nav(cv, 0, a)
    o1 = reveal(t, 'a3', '不按芯片算'); o2 = reveal(t, 'a3', '按整部手机的售价')
    if VERT: y = 380; xa, xb = 290, 760
    else: y = 230; xa, xb = 520, 1100
    chip(cv, '按芯片算', xa, y, o1 * a, GREY, 32)
    strike(cv, xa, y, text_w('按芯片算', 'sans_bold', 32) + 40, ease(lin(t, WT('a3', '不按芯片算') + 0.2, WT('a3', '不按芯片算') + 0.6)), o1 * a)
    chip(cv, '按整部手机的售价收一个比例', xb, y, o2 * a, GOLD, 32)
    ob = reveal(t, 'a3', '五G收费标准')
    if VERT: base, xs, bw, hk = 1160, (230, 540, 850), 150, 0.62
    else: base, xs, bw, hk = 790, (520, 820, 1120), 170, 0.36
    cap = reveal(t, 'a3', '最多按五百美元算')
    yc = base - 500 * hk
    for i, pr in enumerate((300, 500, 1000)):
        o = ease(lin(t, WT('a3', '五G收费标准') + 0.25 * i - 0.2, WT('a3', '五G收费标准') + 0.25 * i + 0.3)) * a
        if o <= 0.003: continue
        x = xs[i]; h = pr * hk; hb = min(pr, 500) * hk if cap > 0.003 else h
        L = layer(); rect(L, x - bw / 2, base - h, x + bw / 2, base, r=8); fill(cv, L, (0.26, 0.28, 0.33), 0.9 * o)
        L = layer(); rect(L, x - bw / 2, base - hb, x + bw / 2, base, r=8); fill(cv, L, mix(SKY, INK, 0.45), 0.92 * o)
        fee = min(pr, 500) * 0.0325 if cap > 0.003 else pr * 0.0325
        hf = max(6, 0.0325 * min(pr, 500) * hk * 2.4)
        of = reveal(t, 'a3', '百分之三点二五') * o
        L = layer(); rect(L, x - bw / 2, base - hf, x + bw / 2, base, r=6); fill(cv, L, GOLD, 0.95 * of)
        label(cv, '售价 %d 美元' % pr, x, base + 40, 26, WHITE, o, 'sans_bold')
        stat(cv, x, base + 96, '%.2f' % fee, '美元', of, col=GOLD, size=40, usize=22)
    if cap > 0.003:
        L = layer(); xx = xs[0] - bw / 2 - 30
        while xx < xs[2] + bw / 2 + 30: line(L, (xx, yc), (min(xs[2] + bw / 2 + 30, xx + 14), yc), 3); xx += 26
        stroke_layer(cv, L, RED, cap * a, glow=0.4)
        if VERT: label(cv, '计费售价上限 500 美元', xs[2] - bw / 2 - 20, yc - 34, 26, RED, cap * a, 'sans_black', anchor='r')
        else: label(cv, '计费售价上限', xs[2] + bw / 2 + 50, yc - 20, 26, RED, cap * a, 'sans_black', anchor='l'); label(cv, '500 美元', xs[2] + bw / 2 + 50, yc + 20, 26, RED, cap * a, 'sans_black', anchor='l')
    om = reveal(t, 'a3', '最多收十六美元多')
    if VERT: label(cv, '5G 多模手机 · 收售价的 3.25% · 一部最多约 16.25 美元', W / 2, 1345, 26, GOLD, om * a, 'sans_bold')
    else: label(cv, '5G 多模手机：收售价的 3.25%', 1560, 360, 28, GOLD, om * a, 'sans_black'); label(cv, '一部最多约 16.25 美元', 1560, 410, 28, GOLD, om * a, 'sans_black')
    if not VERT: source(cv, '高通 5G NR 专利许可条款（2017-11）；图中售价为示例', a * ob)


def sc_film(cv, t):
    """a4–a5：柯达的胶卷被数码绕开；它的数码专利卖了 5.25 亿美元——专利护住的是收费权，不是原来的生意"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    q_nav(cv, 0, a)
    o1, o2 = xfade(t, T('a5') - 0.05, 0.7); o1 *= a; o2 *= a
    if o1 > 0.003:
        kk = media_box(cv, t, T('a4') - 0.3, None, ('kodak_film', 'kodak_film2', 'kodak_tower'), o1, box=P((90, 330, 990, 680), MB), edge=KOD)
        cred(cv, [kk], o1)
        if VERT: x0, x1, ya, yb = 110, 970, 860, 1100
        else: x0, x1, ya, yb = 1000, 1800, 330, 620
        oh = reveal(t, 'a4', '这一行的霸主')
        label(cv, '胶卷时代的霸主', (x0 + x1) / 2, ya - P(110, 110), 30, KOD, oh * o1, 'sans_black')
        # 上：胶卷路（柯达围栏）；下：数码路（不用胶卷）
        L = layer(); line(L, (x0, ya), (x1, ya), 4); stroke_layer(cv, L, (0.42, 0.44, 0.50), o1)
        cx = (x0 + x1) / 2
        core(cv, (cx, ya), 34, o1, KOD, t)
        fence(cv, (cx - 70, ya - 58, cx + 70, ya + 58), o1, 1.0, KOD, step=28)
        label(cv, '胶卷', x0, ya - 44, 26, KOD, o1, 'sans_black', anchor='l')
        od = reveal(t, 'a4', '根本不用胶卷')
        path(cv, [(x0, ya + 30), (x0 + 120, yb), (x1 - 120, yb), (x1, ya + 30)], TECH, od * o1, od, 4, 0.5)
        label(cv, '数码相机：根本不用胶卷', cx, yb + 46, 28, TECH, od * o1, 'sans_black')
        ow = reveal(t, 'a4', '别人换了一条路')
        flow(cv, [(x0, ya + 30), (x0 + 120, yb), (x1 - 120, yb), (x1, ya + 30)], t, TECH, ow * o1, n=6, speed=0.18, r=9)
        olost = reveal(t, 'a4', '也拦不住')
        label(cv, '胶卷上的技术再领先，也拦不住', cx, P(1210, 760), 30, RED, olost * o1, 'sans_black')
    if o2 > 0.003:
        s_, os_ = pop(t, WT('a5', '五点二五亿美元') - 0.2, 0.5)
        if VERT: cx, y = 540, 450
        else: cx, y = 520, 500
        label(cv, '柯达的数码影像专利 · 破产后出售', cx, y - 90, 28, GREY, o2 * reveal(t, 'a5', '数码影像的专利'), 'sans_bold')
        stat(cv, cx, y, '5.25', '亿美元', os_ * o2, col=KOD, size=96, usize=40)
        label(cv, '约 1,100 项 · 2012 年 12 月', cx, y + 80, 24, GREY, os_ * o2, 'sans_med')
        rows = (('专利护住的', '别人用这项技术时要交的钱', TEAL, '✓', '别人用这项技术'), ('护不住的', '你原来的生意', RED, '✗', '不是你原来的生意'))
        for i, (k_, d, col, mk, w_) in enumerate(rows):
            o = reveal(t, 'a5', w_, 0.5) * o2
            if VERT: x0, y0, x1, y1 = 110, 640 + i * 270, 970, 870 + i * 270
            else: x0, y0, x1, y1 = 1000, 200 + i * 310, 1800, 470 + i * 310
            card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.3)
            check(cv, x0 + 80, (y0 + y1) / 2, mk, o, 48)
            label(cv, k_, x0 + 150, y0 + 70, 28, GREY, o, 'sans_bold', anchor='l')
            label(cv, d, x0 + 150, y0 + 150, 38, col, o, 'sans_black', anchor='l')
        source(cv, '柯达数码影像专利出售（2012-12，高智发明、RPX 牵头的财团）', o2)


def sc_arm(cv, t):
    """a6–a7：ARM：芯片按它的指令集设计，软件照着它写 → 换它要连软件一起换；26 亿美元版税；转换成本 + RISC-V"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('a6') - 0.3, T('a6') + 0.4))
    q_nav(cv, 0, a)
    kk = media_box(cv, t, T('a6') - 0.3, None, ('arm_chip', 'arm_chip2', 'qcom_chip'), a, box=P((90, 330, 990, 620), (80, 200, 900, 560)), edge=SKY)
    cred(cv, [kk], a)
    if VERT: x0, x1, y0 = 140, 940, 680
    else: x0, x1, y0 = 80, 900, 610
    lh = P(92, 80)
    layers = (('软件（应用、系统）', SKY, '软件也都照着它来写'), ('ARM 指令集', GOLD, '按它的指令集来设计'), ('手机芯片', (0.62, 0.64, 0.70), '全世界的手机芯片'))
    hi = reveal(t, 'a6', '连软件一起换')
    for i, (n, col, w_) in enumerate(layers):
        o = reveal(t, 'a6', w_, 0.5) * a
        y = y0 + i * (lh + 12)
        cc = col if not (i == 0 and hi > 0.5) else mix(col, WHITE, 0.2)
        card(cv, x0, y, x1, y + lh, mix(cc, INK, 0.80), 0.92 * o, cc, r=10, glow=0.6 if (i == 0 and hi > 0.3) else 0.2)
        label(cv, n, (x0 + x1) / 2, y + lh / 2, 32, cc, o, 'sans_black')
    if VERT:
        label(cv, '想换掉它，就要连软件一起换', W / 2, y0 + 3 * (lh + 12) + 40, 30, RED, hi * a, 'sans_black')
    o1, o2 = xfade(t, T('a7') - 0.05, 0.6)
    s_, oy = pop(t, WT('a6', '二十六亿美元') - 0.2, 0.5)
    if VERT: sx, sy = 540, 1210
    else: sx, sy = 1390, 300
    if not VERT: label(cv, '想换掉它，就要连软件一起换', 1390, 680, 30, RED, hi * a, 'sans_black')
    label(cv, '2026 财年 · 版税收入', sx, sy - P(70, 90), 26, GREY, oy * o1 * a, 'sans_bold')
    stat(cv, sx, sy, '26', '亿美元', oy * o1 * a, col=GOLD, size=P(72, 96), usize=P(32, 40))
    if o2 > 0.003:
        oa = reveal(t, 'a7', '转换成本'); ob = reveal(t, 'a7', '免费开放的')
        if VERT:
            chip(cv, '+ 转换成本（第 03 期）', 540, 1150, oa * o2 * a, TEAL, 30)
            chip(cv, 'RISC-V：免费开放，试着绕开', 540, 1240, ob * o2 * a, RIVAL, 30)
        else:
            chip(cv, '+ 转换成本（第 03 期）', 1390, 300, oa * o2 * a, TEAL, 34)
            chip(cv, 'RISC-V：免费开放，试着绕开', 1390, 420, ob * o2 * a, RIVAL, 34)
    if not VERT: source(cv, 'ARM 2026 财年业绩（截至 2026-03，版税收入 26.1 亿美元）', a * oy)


def sc_a8(cv, t):
    """a8：你围住的，是一条大家必须走的路，还是一条可以换掉的路？"""
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('a8') - 0.3, T('a8') + 0.4))
    q_nav(cv, 0, a)
    for i, (n, col, w_) in enumerate((('大家必须走的路', TEAL, '大家必须走的路'), ('可以换掉的路', RED, '可以换掉的路'))):
        o = reveal(t, 'a8', w_, 0.5) * a
        if VERT: x0, y0, x1, y1 = 110, 350 + i * 480, 970, 800 + i * 480
        else: x0, y0, x1, y1 = 110 + i * 870, 240, 940 + i * 870, 820
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.9), 0.92 * o, col, glow=0.3)
        label(cv, n, (x0 + x1) / 2, y0 + 60, 38, col, o, 'sans_black')
        yy = (y0 + y1) / 2 + P(30, 40); xm = (x0 + x1) / 2
        if i == 0:
            pts = [(x0 + 50, yy), (x1 - 50, yy)]
            path(cv, pts, (0.42, 0.44, 0.50), o, 1, 4, 0.2)
            fence(cv, (xm - 22, yy - 110, xm + 22, yy - 40), o, 1.0, step=22); fence(cv, (xm - 22, yy + 40, xm + 22, yy + 110), o, 1.0, step=22)
            flow(cv, pts, t, SKY, o, n=6, speed=0.16, r=9)
            label(cv, '每一个都要经过你', xm, y1 - 36, 26, WHITE, o, 'sans_bold')
        else:
            up = bez((x0 + 50, yy), (xm, yy - 150), (x1 - 50, yy), 24); dn = bez((x0 + 50, yy), (xm, yy + 150), (x1 - 50, yy), 24)
            path(cv, up, (0.42, 0.44, 0.50), o, 1, 4, 0.2); path(cv, dn, RIVAL, o, 1, 4, 0.3)
            cu = ppos(up, 0.5); fence(cv, (cu[0] - 50, cu[1] - 40, cu[0] + 50, cu[1] + 40), o * 0.6, 1.0, step=22)
            flow(cv, dn, t, RIVAL, o, n=6, speed=0.16, r=9)
            label(cv, '别人从旁边过去了', xm, y1 - 36, 26, WHITE, o, 'sans_bold')


# ═══════════════════════════ 03 · 第二个问题：还能围多久？ ═══════════════════════════
def sc_clock(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08)); dust(cv, t, GOLD, 0.2)
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    c = P((540, 690), (960, 450)); box = P((310, 480, 770, 900), (720, 260, 1200, 640))
    core(cv, c, P(80, 72), a, TECH, t)
    fence(cv, box, a, 1.0, glow=0.7)
    k = ease(lin(t, WT('b1', '从立起来那天起') - 0.2, WT('b1', '倒计时', end=True) + 0.4))
    n = int(round(20 - 17 * k))
    sign(cv, c[0], box[3] + P(120, 110), '这道围栏还剩', '%d 年' % n, a * reveal(t, 'b1', '从立起来那天起'), s=1.0)


def sc_lipitor(cv, t):
    """b2–b3：立普妥累计约 1,000 亿美元；2011-11-30 美国独占期结束 → 第二年全球收入 95.8 → 39.5 亿美元"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('b2') - 0.3, T('b2') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    kk = media_box(cv, t, T('b2') - 0.3, vpick('pill_v'), ('lipitor', 'lipitor2', 'pfizer'), a, box=P((90, 330, 990, 680), MB), edge=DRUG)
    cred(cv, [kk], a)
    o1, o2 = xfade(t, T('b3') - 0.05, 0.6); o1 *= a; o2 *= a
    if VERT: cx, cy = 540, 900
    else: cx, cy = 1390, 300
    label(cv, '辉瑞 · 降胆固醇药立普妥', cx, cy - P(150, 120), 30, DRUG, o1, 'sans_black')
    s_, os_ = pop(t, WT('b2', '一千亿美元') - 0.2, 0.5)
    label(cv, '上市以来累计销售', cx, cy - 60, 26, GREY, o1 * os_, 'sans_bold')
    stat(cv, cx, cy + 30, '1,000', '亿美元', os_ * o1, col=DRUG, size=100, usize=40)
    label(cv, '约', cx - P(250, 250), cy + 30, 36, DRUG, os_ * o1, 'sans_black')
    if o2 > 0.003:
        od = reveal(t, 'b3', '独占期结束')
        if VERT: chip(cv, '2011 年 11 月 30 日 · 美国独占期结束', 540, 760, od * o2, RED, 30)
        else: chip(cv, '2011-11-30 · 美国独占期结束', 1390, 220, od * o2, RED, 30)
        if VERT: base, xa, xb, hk = 1170, 340, 740, 3.2
        else: base, xa, xb, hk = 760, 1200, 1580, 4.0
        oa = reveal(t, 'b3', '九十五点八亿美元'); ob = reveal(t, 'b3', '三十九点五亿美元')
        vbar(cv, xa, base, 170, 95.8 * hk * oa, DRUG, oa * o2, '2011 年', '95.8')
        vbar(cv, xb, base, 170, 39.5 * hk * ob, RED, ob * o2, '2012 年', '39.5')
        s_, on = pop(t, WT('b3', '少了近六成') - 0.2, 0.5)
        if VERT: chip(cv, '−59%', 740, 860, on * o2, RED, 40)
        else: chip(cv, '−59%', 1760, 400, on * o2, RED, 36)
        if not VERT: label(cv, '全球收入（亿美元）', 1040, base + 90, 24, GREY, oa * o2, 'sans_bold', anchor='l')
    source(cv, '辉瑞 2012 年年报（立普妥全球收入 2011 年 95.77 亿、2012 年 39.48 亿美元）', a)


def cliff_chart(cv, box, a, k, col=DRUG):
    """专利悬崖：收入一路上升，独占期一结束陡然掉下去"""
    x0, y0, x1, y1 = box
    pts = [(0, 0.15), (0.12, 0.30), (0.25, 0.48), (0.38, 0.66), (0.5, 0.80), (0.6, 0.86), (0.64, 0.86), (0.68, 0.36), (0.80, 0.24), (1.0, 0.18)]
    P_ = [(x0 + (x1 - x0) * p, y1 - (y1 - y0) * v) for p, v in pts]
    L = layer(); line(L, (x0, y1), (x1, y1), 2); stroke_layer(cv, L, (0.42, 0.44, 0.50), a)
    path(cv, P_, col, a, k, 5, 0.8)
    xe = x0 + (x1 - x0) * 0.64
    L = layer(); yy = y0 - 10
    while yy < y1: line(L, (xe, yy), (xe, min(y1, yy + 12)), 2); yy += 24
    stroke_layer(cv, L, RED, a * ease(lin(k, 0.55, 0.65)))
    return xe


def sc_cliff(cv, t):
    """b4：专利悬崖；可瑞达 2025 年约 317 亿美元，核心化合物专利 2028 年底在美国到期"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('b4') - 0.3, T('b4') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    oc = reveal(t, 'b4', '专利悬崖')
    box = P((160, 440, 920, 720), (120, 300, 860, 700))
    big(cv, '专利悬崖', P(540, 490), P(370, 230), 54, a=oc * a, grad=GOLDG, glow=0.4)
    xe = cliff_chart(cv, box, oc * a, ease(lin(t, WT('b4', '专利悬崖') - 0.3, WT('b4', '专利悬崖') + 1.6)))
    label(cv, '独占期结束', xe + 14, box[1] + 10, 24, RED, oc * a, 'sans_bold', anchor='l')
    label(cv, '收入', box[0], box[1] - 10, 24, GREY, oc * a, 'sans_bold', anchor='l')
    ok = reveal(t, 'b4', '默沙东的抗癌药可瑞达')
    if VERT: x0, y0, x1, y1 = 90, 800, 990, 1250
    else: x0, y0, x1, y1 = 980, 190, 1800, 850
    card(cv, x0, y0, x1, y1, mix(DRUG, INK, 0.9), 0.92 * ok * a, DRUG, glow=0.3)
    if VERT: tb = (x0 + 20, y0 + 20, x0 + 400, y1 - 20)
    else: tb = (x0 + 20, y0 + 20, x1 - 20, y0 + 250)
    k = thumb(cv, ('keytruda', 'keytruda2', 'merck'), *tb, ok * a, edge=DRUG)
    cx = P((x0 + 420 + x1) / 2, (x0 + x1) / 2); cy0 = P(y0 + 60, y0 + 300)
    label(cv, '默沙东 · 可瑞达', cx, cy0, 30, DRUG, ok * a, 'sans_black')
    s_, os_ = pop(t, WT('b4', '三百一十七亿美元') - 0.2, 0.5)
    label(cv, '2025 年销售额', cx, cy0 + 60, 24, GREY, os_ * ok * a, 'sans_bold')
    stat(cv, cx, cy0 + 130, '317', '亿美元', os_ * ok * a, col=DRUG, size=70, usize=30)
    od = reveal(t, 'b4', '二零二八年底')
    sign(cv, cx, cy0 + P(310, 275), '核心化合物专利 · 美国', '2028 年底到期', od * ok * a, DRUG, s=P(0.82, 0.9))
    cred(cv, [k], ok * a)
    source(cv, '默沙东 2025 年业绩；2025 年四季度电话会（化合物专利 2028-12 到期，另有两项延至 2029 年）', ok * a)


def sc_humira(cv, t):
    """b5–b6：修美乐：核心专利 2016 年到期，又拿到一百多项后续专利，把同类药挡到 2023 年 → 各方说法 → 收入 212 → 144 亿美元"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('b5') - 0.3, T('b5') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    tb6 = WT('b6', '可二零二三年')
    oA, oB = xfade(t, tb6 - 0.1, 0.7)
    kk = media_box(cv, t, T('b5') - 0.3, None, ('humira', 'humira2', 'abbvie'), a, box=P((90, 330, 990, 600), (80, 200, 900, 520)), edge=DRUG)
    cred(cv, [kk], a)
    # 时间轴：2010 → 2025；核心专利的围栏到 2016，后续专利一根根接上去，延到 2023
    if VERT: x0, x1, yt = 130, 950, 760
    else: x0, x1, yt = 100, 880, 700
    def X(y): return x0 + (x1 - x0) * (y - 2010) / 15.0
    L = layer(); line(L, (x0, yt), (x1, yt), 2); stroke_layer(cv, L, (0.42, 0.44, 0.50), a)
    for yr in (2010, 2016, 2023, 2025):
        label(cv, str(yr), X(yr), yt + 40, 24, GREY, a, 'oswald')
    om = reveal(t, 'b5', '最核心的专利')
    L = layer(); rect(L, X(2010), yt - 70, X(2016), yt - 22, r=6); fill(cv, L, mix(GOLD, INK, 0.3), 0.92 * om * a)
    label(cv, '核心专利', (X(2010) + X(2016)) / 2, yt - 46, 24, INK, om * a, 'sans_black')
    ok = ease(lin(t, WT('b5', '一百多项后续专利') - 0.3, WT('b5', '二零二三年', end=True)))
    if ok > 0.003:
        n = 40; xe = X(2016) + (X(2023) - X(2016)) * ok
        L = layer()
        for i in range(n):
            xx = X(2016) + 4 + (X(2023) - X(2016) - 8) * i / (n - 1)
            if xx > xe: break
            hh = 24 + 22 * ((i * 53) % 9) / 8
            rect(L, xx - 3, yt - 22 - hh, xx + 3, yt - 22, r=2)
        fill(cv, L, GOLD, 0.85 * a)
        label(cv, '一百多项后续专利', (X(2016) + X(2023)) / 2, yt - P(110, 110), 26, GOLD, a * reveal(t, 'b5', '一百多项后续专利'), 'sans_black')
    ow = reveal(t, 'b5', '便宜的同类药')
    if ow > 0.003:
        xw = X(2023) + 30
        for j in range(4):
            L = layer(); circle(L, (xw + 36 * j, yt - 46), 11, fill=True); fill(cv, L, RIVAL, ow * a)
        label(cv, '便宜的同类药', X(2023) + 80, yt - 100, 24, RIVAL, ow * a, 'sans_bold')
    # 右 / 下：各方说法 → 收入
    if VERT: bx0, by0, bx1 = 90, 880, 990
    else: bx0, by0, bx1 = 1000, 200, 1800
    rows = (('批评的人', '在制造“专利丛林”', RIVAL, '批评的人说'), ('艾伯维', '都是真实的研发成果', DRUG, '艾伯维说'), ('美国法院', '驳回相关的反垄断诉讼', SKY, '美国法院'))
    for i, (who, d, col, w_) in enumerate(rows):
        o = reveal(t, 'b6', w_, 0.4) * oA * a
        y = by0 + i * P(110, 140)
        card(cv, bx0, y, bx1, y + P(92, 112), (0.09, 0.09, 0.11), 0.9 * o, col, r=12, glow=0.2)
        label(cv, who, bx0 + 30, y + P(46, 56), 26, col, o, 'sans_black', anchor='l')
        label(cv, d, bx0 + P(200, 220), y + P(46, 56), 30, WHITE, o, 'sans_bold', anchor='l')
    if oB > 0.003:
        if VERT: base, xa, xb, hk = 1180, 340, 740, 1.3
        else: base, xa, xb, hk = 740, 1200, 1600, 2.0
        o1 = reveal(t, 'b6', '二百一十二亿美元'); o2 = reveal(t, 'b6', '一百四十四亿美元')
        vbar(cv, xa, base, 170, 212 * hk * o1, DRUG, o1 * oB * a, '2022 年', '212')
        vbar(cv, xb, base, 170, 144 * hk * o2, RED, o2 * oB * a, '2023 年', '144')
        if not VERT: label(cv, '修美乐全球收入（亿美元）', 1040, 200, 24, GREY, o1 * oB * a, 'sans_bold', anchor='l')
    source(cv, 'STAT、BioPharma Dive（132 项后续专利）；第七巡回法院 2022-08 判决；艾伯维 2023 年业绩', a)


def sc_b7(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('b7') - 0.3, T('b7') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    head(cv, '第二个问题，要看两件事', a, SKY, y=P(380, 230))
    for i, (n, w_) in enumerate((('围栏还剩几年', '围栏还剩几年'), ('到期那天，收入会掉多少', '收入会掉多少'))):
        o = reveal(t, 'b7', w_, 0.5) * a
        if VERT: x0, y0, x1, y1 = 110, 470 + i * 400, 970, 830 + i * 400
        else: x0, y0, x1, y1 = 110 + i * 870, 320, 940 + i * 870, 820
        card(cv, x0, y0, x1, y1, mix(SKY, INK, 0.9), 0.92 * o, SKY, glow=0.3)
        label(cv, n, (x0 + x1) / 2, y0 + 60, 38, WHITE, o, 'sans_black')
        cx = (x0 + x1) / 2
        if i == 0: sign(cv, cx, (y0 + y1) / 2 + P(50, 60), '还剩', '? 年', o, s=1.0)
        else: cliff_chart(cv, (x0 + 80, y0 + 120, x1 - 80, y1 - 40), o, 1.0)


# ═══════════════════════════ 04 · 第三个问题：守得住吗？ ═══════════════════════════
def sc_guard(cv, t):
    """c1：围栏不会自己赶人；有人闯进来，要靠打官司把他请出去"""
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    c = P((540, 690), (960, 450)); box = P((310, 480, 770, 900), (720, 260, 1200, 640))
    core(cv, c, P(80, 72), a, TECH, t)
    fence(cv, box, a, 1.0, glow=0.7)
    ti = WT('c1', '有人闯进来'); tc = WT('c1', '要靠打官司')
    u_in = ease(lin(t, ti - 0.2, ti + 0.8)); u_out = ease(lin(t, tc + 0.3, tc + 1.4))
    p_out = (box[0] - 160, c[1] + 40); p_in = (c[0] - 120, c[1] + 70)
    k = u_in * (1 - u_out)
    px = p_out[0] + (p_in[0] - p_out[0]) * k; py = p_out[1] + (p_in[1] - p_out[1]) * k - 120 * math.sin(math.pi * k) * (1 - u_out)
    L = layer(); circle(L, (px, py), 14, fill=True); fill(cv, L, RED, a * reveal(t, 'c1', '有人闯进来'))
    o1 = reveal(t, 'c1', '不会自己赶人')
    fo_, fi_ = xfade(t, WT('c1', '要靠打官司'), 0.6)
    label(cv, '围栏立在那儿，不会自己赶人', W / 2 if VERT else 960, P(1060, 770), 32, WHITE, o1 * a * fo_, 'sans_black')
    o2 = fi_
    if o2 > 0.003:
        chip(cv, '要靠打官司，把他请出去', W / 2 if VERT else 960, P(1060, 770), o2 * a, GOLD, 34)


def sc_polaroid(cv, t):
    """c2–c3：宝丽来诉柯达：1976 柯达推出即时成像相机 → 1985 判侵犯 7 项专利 → 1986 退出 → 1991 付 9.25 亿美元"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('c2') - 0.3, T('c2') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    if VERT: b1, b2 = (90, 330, 530, 700), (550, 330, 990, 700)
    else: b1, b2 = (80, 200, 480, 640), (500, 200, 900, 640)
    o1 = a; o2 = reveal(t, 'c2', '即时成像相机') * a
    k1 = media(cv, t, T('c2'), None, ('sx70', 'polaroid', 'polaroid2'), *b1, o1, edge=GOLD)
    k2 = media(cv, t, T('c2'), None, ('ek6', 'ek4', 'kodak_instant'), *b2, o2, edge=KOD)
    label(cv, '宝丽来', (b1[0] + b1[2]) / 2, b1[3] + 40, 30, GOLD, o1, 'sans_black')
    label(cv, '柯达的即时成像相机', (b2[0] + b2[2]) / 2, b2[3] + 40, 30, KOD, o2, 'sans_black')
    cred(cv, [k1, k2], a)
    items = [('1976 年 4 月', '柯达推出即时成像相机，宝丽来起诉', reveal(t, 'c2', '宝丽来随即起诉'), KOD),
             ('1985 年', '法院判柯达侵犯宝丽来 7 项专利', reveal(t, 'c3', '一九八五年'), GOLD),
             ('1986 年 1 月', '柯达彻底退出即时成像市场', reveal(t, 'c3', '一九八六年一月'), RED),
             ('1991 年', '柯达付了 9.25 亿美元，官司结束', reveal(t, 'c3', '一九九一年'), RED)]
    if VERT: tline(cv, items, 150, 830, a, gap=112)
    else: tline(cv, items, 1010, 250, a, gap=150, size=32, dsize=28)
    source(cv, 'Polaroid v. Eastman Kodak（1985-09 判决、1986-01 禁令）；UPI 1991-07-15（9.25 亿美元了结）', a)


def sc_rules(cv, t):
    """c4–c5：法律给的，法律也能改：印度对多吉美发强制许可，月药费 280,428 → 8,800 卢比，许可费 6%"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('c4') - 0.3, T('c4') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    o1, o2 = xfade(t, T('c5') - 0.05, 0.7); o1 *= a; o2 *= a
    if o1 > 0.003:
        ok_ = reveal(t, 'c4', '守住了的例子')
        chip(cv, '宝丽来：守住了', W / 2 if VERT else 960, P(440, 260), ok_ * o1, TEAL, 34)
        c = P((540, 790), (960, 560)); box = P((330, 620, 750, 960), (760, 400, 1160, 720))
        core(cv, c, 60, o1, TECH, t)
        fall = reveal(t, 'c4', '法律也能改')
        fence(cv, box, o1, 1.0, fall=0.65 * fall, glow=0.6)
        label(cv, '法律给的，法律也能改', W / 2 if VERT else 960, P(1080, 820), 40, RED, reveal(t, 'c4', '法律给的') * o1, 'sans_black')
    if o2 > 0.003:
        kk = media_box(cv, t, T('c5') - 0.3, None, ('nexavar', 'india_pharm', 'india_pharm2'), o2, box=P((90, 330, 990, 640), MB), edge=DRUG)
        cred(cv, [kk], o2)
        ol = reveal(t, 'c5', '强制许可')
        if VERT: cx, y0 = 540, 720
        else: cx, y0 = 1390, 220
        label(cv, '2012 年 3 月 · 印度专利局 · 强制许可', cx, y0, 28, AMBER, ol * o2, 'sans_black')
        label(cv, '允许本地药厂仿制拜耳的抗癌药多吉美', cx, y0 + 50, 26, WHITE, ol * o2, 'sans_bold')
        if VERT: x0, x1, ya = 140, 950, 900
        else: x0, x1, ya = 1000, 1780, 420
        oa = reveal(t, 'c5', '二十八万多卢比'); ob = reveal(t, 'c5', '八千八百卢比')
        label(cv, '每月药费', x0, ya - 54, 24, GREY, oa * o2, 'sans_bold', anchor='l')
        hbar(cv, x0, ya, x1, oa, mix(DRUG, INK, 0.2), oa * o2, 46)
        label(cv, '拜耳：280,428 卢比', x0 + 20, ya, 26, INK, oa * o2, 'sans_black', anchor='l')
        hbar(cv, x0, ya + 90, x1, 8800 / 280428 * ob, AMBER, ob * o2, 46)
        label(cv, '仿制药：8,800 卢比', x0 + 60, ya + 90, 26, AMBER, ob * o2, 'sans_black', anchor='l')
        s_, on = pop(t, WT('c5', '便宜了九成七') - 0.2, 0.5)
        if VERT: chip(cv, '便宜了约 97%', 330, 1130, on * o2, RED, 32)
        else: chip(cv, '便宜了约 97%', 1180, 620, on * o2, RED, 32)
        orr = reveal(t, 'c5', '百分之六的许可费')
        if VERT: chip(cv, '拜耳只能收 6% 许可费', 760, 1130, orr * o2, GOLD, 32)
        else: chip(cv, '拜耳只能收 6% 许可费', 1580, 620, orr * o2, GOLD, 32)
        source(cv, '印度专利局强制许可决定（2012-03-09）；知识产权上诉委员会 2013 年维持', o2)


def sc_ndrc(cv, t):
    """c6–c7：发改委 2015 年罚高通 60.88 亿元，按手机售价的 65% 计费；第三个问题要看两件事"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('c6') - 0.3, T('c6') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    o1, o2 = xfade(t, T('c7') - 0.05, 0.6); o1 *= a; o2 *= a
    if o1 > 0.003:
        head(cv, '高通也遇到过', o1, QCB, y=P(380, 230))
        label(cv, '2015 年 · 中国国家发改委', W / 2 if VERT else 560, P(460, 330), 28, GREY, o1, 'sans_bold')
        s_, os_ = pop(t, WT('c6', '六十点八八亿元') - 0.2, 0.5)
        if VERT: stat_card(cv, 190, 520, 890, 780, '罚款（2013 年中国市场销售额的 8%）', '60.88', '亿元', os_ * o1, RED, 92, REDG)
        else: stat_card(cv, 150, 380, 970, 700, '罚款（2013 年中国市场销售额的 8%）', '60.88', '亿元', os_ * o1, RED, 100, REDG)
        ob = reveal(t, 'c6', '按手机售价的百分之六十五')
        if VERT: x0, x1, ya = 140, 950, 950
        else: x0, x1, ya = 1080, 1780, 420
        label(cv, '在中国计算专利费的基础', (x0 + x1) / 2, ya - 70, 26, GREY, ob * o1, 'sans_bold')
        hbar(cv, x0, ya, x1, 1.0, (0.32, 0.34, 0.40), ob * o1, 46)
        label(cv, '整机售价 100%', x1 - 20, ya, 24, WHITE, ob * o1, 'sans_black', anchor='r')
        k = ease(lin(t, WT('c6', '百分之六十五') - 0.2, WT('c6', '百分之六十五') + 0.6))
        hbar(cv, x0, ya + 90, x1, 0.65 * k, QCB, ob * o1, 46)
        label(cv, '× 65%', x0 + (x1 - x0) * 0.65 + 20, ya + 90, 28, QCB, ob * o1 * k, 'sans_black', anchor='l')
        source(cv, '国家发改委行政处罚（2015-02）；高通表示接受、不上诉', o1)
    if o2 > 0.003:
        head(cv, '第三个问题，要看', o2, TEAL, y=P(380, 230))
        for i, (n, w_) in enumerate((('官司打不打得赢', '官司打不打得赢'), ('收费的条件，会不会被法律改掉', '会不会被法律改掉'))):
            o = reveal(t, 'c7', w_, 0.5) * o2
            if VERT: x0, y0, x1, y1 = 110, 480 + i * 260, 970, 700 + i * 260
            else: x0, y0, x1, y1 = 110 + i * 870, 330, 940 + i * 870, 620
            card(cv, x0, y0, x1, y1, mix(TEAL, INK, 0.9), 0.92 * o, TEAL, glow=0.3)
            label(cv, n, (x0 + x1) / 2, (y0 + y1) / 2, 36, WHITE, o, 'sans_black')


# ═══════════════════════════ 05 · 另一条路：不公开 ═══════════════════════════
def sc_vault(cv, t):
    """s1–s2：可口可乐配方，一百多年的商业秘密；秘密没有期限，可也没有保险（被带走、被倒推）"""
    bg(cv, t, (0.07, 0.06, 0.08))
    a = ease(lin(t, T('s1') - 0.3, T('s1') + 0.4))
    o1, o2 = xfade(t, T('s2') - 0.05, 0.7); o1 *= a; o2 *= a
    kk = media_box(cv, t, T('s1') - 0.3, None, ('coke_vault', 'coke_vault2', 'coke_hq'), a, box=P((90, 330, 990, 830), MB), edge=SECRET)
    cred(cv, [kk], a)
    if o1 > 0.003:
        if VERT: cx, y = 540, 960
        else: cx, y = 1390, 300
        label(cv, '可口可乐的配方', cx, y, 40, WHITE, o1 * reveal(t, 's1', '可口可乐的配方'), 'sans_black')
        label(cv, '一百多年 · 一直当作商业秘密来守', cx, y + 64, 30, SECRET, o1 * reveal(t, 's1', '一百多年来'), 'sans_bold')
        label(cv, '现在锁在亚特兰大的一个保险库里', cx, y + 120, 30, GREY, o1 * reveal(t, 's1', '锁在亚特兰大'), 'sans_bold')
    if o2 > 0.003:
        if VERT: c = (540, 1040)
        else: c = (1390, 440)
        lock(cv, c, 0.8, SECRET, o2)
        og = reveal(t, 's2', '没有期限')
        if VERT: chip(cv, '没有期限 ∞', 230, 1040, og * o2, TEAL, 30)
        else: chip(cv, '没有期限 ∞', 1390, 230, og * o2, TEAL, 32)
        ob = reveal(t, 's2', '也没有保险')
        for i, (n, w_) in enumerate((('被人带走', '被人带走'), ('被人倒推出来', '被人倒推出来'))):
            o = reveal(t, 's2', w_, 0.4) * o2
            if VERT: p0, p1, lp = (c[0] + 70, c[1] - 20 + i * 80), (c[0] + 230, c[1] - 90 + i * 180), (c[0] + 240, c[1] - 90 + i * 180)
            else: p0, p1, lp = (c[0] + 70, c[1] - 20 + i * 80), (c[0] + 200, c[1] - 90 + i * 180), (c[0] + 210, c[1] - 90 + i * 180)
            L = layer(); arrow(L, p0, p1, 4, 14); stroke_layer(cv, L, RED, o, glow=0.5)
            label(cv, n, lp[0], lp[1], 26, RED, o, 'sans_black', anchor='l')
        label(cv, '收不回来', c[0], c[1] + P(160, 170), 34, RED, reveal(t, 's2', '就收不回来了') * o2, 'sans_black')
    source(cv, '可口可乐公司：配方 1925 年起存于银行保险库，2011 年移至亚特兰大“可口可乐世界”', a)


def sc_waymo(cv, t):
    """s3–s4：Waymo 诉优步：14,000 多份文件 → 被优步收购 → 2018 和解（约 2.45 亿美元股份，优步否认）→ 2020 判刑 18 个月 → 特赦"""
    bg(cv, t, (0.06, 0.065, 0.085))
    a = ease(lin(t, T('s3') - 0.3, T('s3') + 0.4))
    kk = media_box(cv, t, T('s3') - 0.3, vpick('waymo_v'), ('waymo', 'waymo2', 'lidar'), a, box=P((90, 330, 990, 670), MB), edge=SKY)
    cred(cv, [kk], a)
    od = reveal(t, 's3', '一万四千多份')
    k = ease(lin(t, WT('s3', '一万四千多份') - 0.4, WT('s3', '技术文件', end=True)))
    if VERT: cx, cy = 540, 790
    else: cx, cy = 1390, 270
    label(cv, '谷歌指控：离职前下载的技术文件', cx, cy - 60, 26, GREY, od * a, 'sans_bold')
    stat(cv, cx, cy + 10, '{:,}'.format(int(14000 * k)) + '+', '份', od * a, col=SKY, size=70, usize=30)
    items = [('2016 年', '离职，新公司几个月后被优步收购', reveal(t, 's3', '被优步收购'), SKY),
             ('2018 年', '优步拿出约 2.45 亿美元股份和解，一直否认用过这些秘密', reveal(t, 's4', '和解'), GOLD),
             ('2020 年', '莱万多夫斯基因窃取商业秘密被判刑 18 个月', reveal(t, 's4', '被判刑'), RED),
             ('2021 年', '获得特赦', reveal(t, 's4', '获得特赦'), GREY)]
    if VERT: tline(cv, items, 110, 905, a, gap=92, dsize=22)
    else: tline(cv, items, 1000, 410, a, gap=110, dsize=24)
    source(cv, 'NPR、CNBC（和解与优步声明）；美国司法部（2020-08 判决）；2021-01-20 特赦', a)


def cup(cv, x, y, s, col, a, lab=None):
    if a <= 0.003: return
    pts = [(x - 60 * s, y - 90 * s), (x + 60 * s, y - 90 * s), (x + 44 * s, y + 90 * s), (x - 44 * s, y + 90 * s)]
    L = layer(); fpoly(L, [(x - 54 * s, y - 40 * s), (x + 54 * s, y - 40 * s), (x + 44 * s, y + 90 * s), (x - 44 * s, y + 90 * s)])
    fill(cv, L, (0.32, 0.14, 0.10), 0.95 * a)
    L = layer(); poly(L, pts, 3, closed=True); stroke_layer(cv, L, col, a, glow=0.4)
    if lab:
        L = layer(); rect(L, x - 46 * s, y + 2 * s, x + 46 * s, y + 46 * s, r=6); fill(cv, L, RED, 0.95 * a)
        label(cv, lab, x, y + 24 * s, int(22 * s), WHITE, a, 'sans_black')


def sc_cola(cv, t):
    """s5–s6：秘密值多少钱，要看别人知道以后你还剩什么：可乐实验（两杯一样，只标一杯）→ 品牌；秘密的三个问题"""
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('s5') - 0.3, T('s5') + 0.4))
    o1, o2 = xfade(t, T('s6') - 0.05, 0.7); o1 *= a; o2 *= a
    if o1 > 0.003:
        head(cv, '别人知道以后，你还剩什么？', o1 * reveal(t, 's5', '别人知道以后'), SECRET, y=P(330, 190), x=W / 2)
        oe = reveal(t, 's5', '第五期讲过一个实验')
        label(cv, '第 05 期：可乐实验（2004 年，贝勒医学院）', W / 2, P(420, 270), 28, GREY, oe * o1, 'sans_bold')
        if VERT: xa, xb, y = 330, 750, 760
        else: xa, xb, y = 700, 1220, 560
        oc = reveal(t, 's5', '两杯一模一样的可乐')
        cup(cv, xa, y, 1.4, WHITE, oc * o1)
        ol = reveal(t, 's5', '标出牌子')
        cup(cv, xb, y, 1.4, WHITE, oc * o1, '可口可乐' if ol > 0.5 else None)
        label(cv, '同一种可乐', (xa + xb) / 2, y + P(190, 180), 28, WHITE, oc * o1, 'sans_bold')
        oy = reveal(t, 's5', '人们的选择就变了')
        if oy > 0.003:
            s_, op = pop(t, WT('s5', '人们的选择就变了') - 0.1, 0.5)
            L = layer(); circle(L, (xb, y - P(190, 170)), 26, fill=True); fill(cv, L, GOLD, op * o1)
            label(cv, '选它的人多了', xb, y - P(250, 230), 26, GOLD, op * o1, 'sans_black')
        om = reveal(t, 's5', '主要是品牌')
        if VERT:
            big(cv, '可口可乐的护城河，主要是品牌', W / 2, 1060, 46, a=om * o1, grad=GOLDG, glow=0.4)
            label(cv, '配方未必是最要紧的那一块', W / 2, 1150, 32, WHITE, reveal(t, 's5', '配方未必') * o1, 'sans_bold')
        else:
            big(cv, '可口可乐的护城河，主要是品牌', W / 2, 805, 46, a=om * o1, grad=GOLDG, glow=0.4)
            label(cv, '配方未必是最要紧的那一块', W / 2, 868, 30, WHITE, reveal(t, 's5', '配方未必') * o1, 'sans_bold')
        source(cv, 'McClure et al., Neuron 44(2), 2004（第二轮实验：两杯同一饮料，只在一杯上标出可口可乐）', o1 * oe)
    if o2 > 0.003:
        head(cv, '所以，秘密要问', o2, SECRET, y=P(380, 230), x=W / 2)
        qs = (('别人能不能从产品里倒推出来？', '倒推出来'), ('知道秘密的人，管不管得住？', '管不管得住'), ('秘密漏了，你还剩什么？', '你还剩什么'))
        for i, (n, w_) in enumerate(qs):
            o = reveal(t, 's6', w_, 0.5) * o2
            if VERT: x0, y0, x1, y1 = 110, 480 + i * 220, 970, 660 + i * 220
            else: x0, y0, x1, y1 = 260, 320 + i * 170, 1660, 460 + i * 170
            card(cv, x0, y0, x1, y1, mix(SECRET, INK, 0.9), 0.92 * o, SECRET, glow=0.3)
            label(cv, n, (x0 + x1) / 2, (y0 + y1) / 2, 36, WHITE, o, 'sans_black')


# ═══════════════════════════ 06 · 中国考题 ═══════════════════════════
def scorecard3(cv, t, x0, y0, rows, a, w=900, mx=300, rh=92, col=GOLD):
    card(cv, x0, y0, x0 + w, y0 + 30 + rh * len(rows), (0.08, 0.09, 0.11), 0.92 * a, col, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 15 + rh / 2 + i * rh; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 34, y, 30, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 38)
            label(cv, note_, x0 + mx + 44, y, 24, GREY, o, 'sans_med', anchor='l')


def sc_hengrui(cv, t):
    """g1–g3：两家中国药企：专利的路 / 秘密的路；恒瑞：集采平均降 52% → 转向创新药：163 亿元（58%）+ 授权 34 亿元"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    o1, o2 = xfade(t, T('g2') - 0.05, 0.7); o1 *= a; o2 *= a
    if o1 > 0.003:
        head(cv, '中国考题：两家药企', o1, WHITE, y=P(330, 190))
        for i, (n, d, col, ks, w_) in enumerate((('恒瑞医药', '走专利的路', GOLD, ('hengrui', 'hengrui2', 'pill_line'), '一家走专利的路'),
                                                  ('片仔癀', '走秘密的路', SECRET, ('pzh', 'pzh2', 'pzh3'), '一家走秘密的路'))):
            o = reveal(t, 'g1', w_, 0.5) * o1
            if VERT: x0, y0, x1, y1 = 90 + i * 460, 420, 530 + i * 460, 1180
            else: x0, y0, x1, y1 = 110 + i * 870, 270, 940 + i * 870, 830
            card(cv, x0, y0, x1, y1, mix(col, INK, 0.9), 0.92 * o, col, glow=0.4)
            k = thumb(cv, ks, x0 + 16, y0 + 16, x1 - 16, y0 + P(420, 330), o, edge=col)
            cx = (x0 + x1) / 2
            label(cv, n, cx, y0 + P(500, 410), 46, col, o, 'sans_black')
            label(cv, d, cx, y0 + P(580, 480), 32, WHITE, o, 'sans_bold')
            if i == 0:
                fence(cv, (cx - 60, y0 + P(640, 520), cx + 60, y0 + P(720, 540) + 0), o * 0, 1.0)
    if o2 > 0.003:
        kk = media_box(cv, t, T('g2') - 0.3, vpick('pill_v'), ('hengrui', 'hengrui2', 'pill_line'), o2, box=P((90, 330, 990, 640), MB), edge=GOLD)
        cred(cv, [kk], o2)
        if VERT: cx = 540; y0 = 730
        else: cx = 1390; y0 = 210
        label(cv, '恒瑞医药', cx, y0, 44, GOLD, o2, 'sans_black')
        fo_, fi_ = xfade(t, WT('g3', '恒瑞转向创新药'), 0.6)
        ob = reveal(t, 'g2', '集中带量采购') * fo_
        if ob > 0.003:
            label(cv, '过去主要靠仿制药 · 2018 年起国家集采', cx, y0 + 70, 28, GREY, ob * o2, 'sans_bold')
            s_, os_ = pop(t, WT('g2', '百分之五十二') - 0.2, 0.5)
            stat(cv, cx, y0 + P(210, 220), '−52', '%', os_ * o2 * ob, col=RED, size=96, usize=44, grad=REDG)
            label(cv, '第一批中选药品 · 平均降价', cx, y0 + P(310, 320), 26, GREY, os_ * o2 * ob, 'sans_bold')
        oc = fi_
        if oc > 0.003:
            label(cv, '转向创新药 · 2025 年', cx, y0 + 70, 28, GREY, oc * o2, 'sans_bold')
            s1, oa = pop(t, WT('g3', '一百六十三亿元') - 0.2, 0.5); s2, ob2 = pop(t, WT('g3', '三十四亿元') - 0.2, 0.5)
            if VERT:
                stat_card(cv, 90, 870, 530, 1150, '创新药销售', '163', '亿元', oa * oc * o2, GOLD, 74, GOLDG, sub='占药品销售收入 58%')
                stat_card(cv, 550, 870, 990, 1150, '授权给海外药企', '34', '亿元', ob2 * oc * o2, TEAL, 74, TEALG)
            else:
                stat_card(cv, 1000, 300, 1780, 540, '创新药销售', '163', '亿元', oa * oc * o2, GOLD, 80, GOLDG, sub='占药品销售收入 58%')
                stat_card(cv, 1000, 580, 1780, 800, '授权给海外药企', '34', '亿元', ob2 * oc * o2, TEAL, 80, TEALG)
        source(cv, '国家组织药品集采（2018-12，首批平均降幅 52%）；恒瑞医药 2025 年年报', o2)


def sc_hrcheck(cv, t):
    """g4–g6：恒瑞体检：① 绕得开吗（PD-1 国内已上市 15 款）? ② 还能围多久（24 款一类新药、研发 87 亿元）基本过 ③ 守得住吗（医保谈判平均降 63%）?"""
    bg(cv, t, (0.06, 0.07, 0.07))
    a = ease(lin(t, T('g4') - 0.3, T('g4') + 0.4))
    label(cv, '中国考题 ①', W / 2 if VERT else GXC, P(300, 160), 30, GREY, a, 'sans_bold')
    big(cv, '恒瑞医药', W / 2 if VERT else GXC, P(370, 225), 60, a=a, grad=GOLDG, glow=0.4)
    rows = (('① 绕得开吗', '?', '同一靶点，换个分子也能做', WT('g4', '打个问号')),
            ('② 还能围多久', '✓', '新药一款接一款（前提：研发不停）', WT('g5', '基本过了')),
            ('③ 守得住吗', '?', '医保谈判，价格不全由公司定', WT('g6', '打个问号')))
    if VERT: sx, sy, sw = 90, 450, 900
    else: sx, sy, sw = 980, 300, 860
    scorecard3(cv, t, sx, sy, rows, a, w=sw, mx=P(270, 260), rh=P(88, 96))
    if not VERT:
        kk = media_box(cv, t, T('g4') - 0.3, None, ('hengrui', 'hengrui2', 'pill_line'), a, box=(80, 200, 900, 560), edge=GOLD)
        cred(cv, [kk], a)
    det = ((T('g4'), 'g4'), (T('g5'), 'g5'), (T('g6'), 'g6'), (T('g7'), None))
    if VERT: dy0 = 870; dx = 540
    else: dy0 = 615; dx = 490
    for i in range(3):
        ts, te = det[i][0], det[i + 1][0]
        o = ease(lin(t, ts - 0.1, ts + 0.3)) * (1 - ease(lin(t, te - 0.5, te - 0.1))) * a
        if o <= 0.003: continue
        if i == 0:
            n_on = int(15 * reveal(t, 'g4', '国内已经上市了'))
            label(cv, 'PD-1 类抗癌药 · 截至 2025 年 8 月国内已上市', dx, dy0, 26, GREY, o, 'sans_bold')
            if VERT: dots(cv, 200, dy0 + 90, 8, 2, 96, n_on, o, on=GOLD, r=28)
            else: dots(cv, 200, dy0 + 68, 8, 2, 80, n_on, o, on=GOLD, r=22)
            stat(cv, dx, dy0 + P(330, 245), '15', '款', o * reveal(t, 'g4', '十五款'), col=GOLD, size=70, usize=30)
        elif i == 1:
            label(cv, '国内获批上市的 1 类创新药', dx - P(220, 200), dy0, 24, GREY, o, 'sans_bold')
            stat(cv, dx - P(220, 200), dy0 + 80, '24', '款', o * reveal(t, 'g5', '二十四款'), col=GOLD, size=80, usize=34)
            label(cv, '2025 年研发投入', dx + P(220, 200), dy0, 24, GREY, o, 'sans_bold')
            stat(cv, dx + P(220, 200), dy0 + 80, '87', '亿元', o * reveal(t, 'g5', '八十七亿元'), col=GOLD, size=80, usize=34)
            label(cv, '单看一款药，专利总会到期', dx, dy0 + P(200, 170), 28, WHITE, o, 'sans_black')
        else:
            label(cv, '2024 年 · 谈判进医保的药品', dx, dy0, 26, GREY, o, 'sans_bold')
            stat(cv, dx, dy0 + 90, '−63', '%', o * reveal(t, 'g6', '百分之六十三'), col=RED, size=90, usize=40, grad=REDG)
            label(cv, '平均降价 · 降价换来了销量', dx, dy0 + P(190, 170), 26, WHITE, o * reveal(t, 'g6', '降价换来了销量'), 'sans_bold')
    source(cv, 'IQVIA（2025-08）；恒瑞医药 2025 年年报；国家医保局 2024 年谈判结果', a)


def sc_pzh(cv, t):
    """g7–g9：片仔癀：处方和工艺受国家秘密保护 ✓✓✓ → 2025 年营收 −16.6%、净利润 −27.5%：围栏守住了，围栏里的生意却变小了"""
    bg(cv, t, (0.07, 0.06, 0.08))
    a = ease(lin(t, T('g7') - 0.3, T('g7') + 0.4))
    tg9 = T('g9') - 0.05
    oA, oB = xfade(t, tg9, 0.7)
    aT = a if VERT else a * oA
    label(cv, '中国考题 ②', W / 2 if VERT else GXC, P(300, 160), 30, GREY, aT, 'sans_bold')
    big(cv, '片仔癀', W / 2 if VERT else GXC, P(370, 225), 60, a=aT, grad=PURPG, glow=0.4)
    if oA > 0.003:
        kk = media_box(cv, t, T('g7') - 0.3, None, ('pzh', 'pzh2', 'pzh3'), a * oA, box=P((90, 440, 990, 720), (80, 200, 900, 560)), edge=SECRET)
        cred(cv, [kk], a * oA)
    rows = (('① 绕得开吗', '✓', '别人做不出同一个药', WT('g7', '别人做不出同一个药')),
            ('② 还能围多久', '✓', '秘密没有期限', WT('g7', '秘密没有期限')),
            ('③ 守得住吗', '✓', '没有公开报道说秘密外泄过', WT('g8', '基本过了')))
    if oA > 0.003:
        if VERT:
            o = reveal(t, 'g7', '受国家秘密保护') * oA * a
            label(cv, '年报：处方和工艺受国家秘密保护', 540, 770, 28, SECRET, o, 'sans_black')
            label(cv, '国家一级中药保护品种 · 获准使用天然麝香', 540, 820, 24, GREY, reveal(t, 'g7', '国家一级中药保护品种') * oA * a, 'sans_bold')
            scorecard3(cv, t, 90, 880, rows, oA * a, w=900, mx=270, rh=86, col=SECRET)
        else:
            o = reveal(t, 'g7', '受国家秘密保护') * oA * a
            label(cv, '年报：处方和工艺受国家秘密保护', 490, 630, 28, SECRET, o, 'sans_black')
            label(cv, '国家一级中药保护品种 · 获准使用天然麝香', 490, 690, 24, GREY, reveal(t, 'g7', '国家一级中药保护品种') * oA * a, 'sans_bold')
            scorecard3(cv, t, 980, 300, rows, oA * a, w=860, mx=260, rh=96, col=SECRET)
    if oB > 0.003:
        # 围栏完好，里面的生意（田地）缩小
        if VERT: c = (540, 620); bx = (360, 440, 720, 800)
        else: c = (520, 480); bx = (300, 240, 740, 720)
        k = ease(lin(t, WT('g9', '营业收入降了') - 0.3, WT('g9', '围栏里的生意却变小了', end=True)))
        fence(cv, bx, oB * a, 1.0, SECRET, glow=0.8)
        rr = (bx[2] - bx[0]) / 2 - 30
        r_ = rr * (1 - 0.42 * k)
        L = layer(); rect(L, c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_, r=16); fill(cv, L, mix(GOLD, INK, 0.55), 0.85 * oB * a)
        label(cv, '生意', c[0], c[1], 36, WHITE, oB * a, 'sans_black')
        s1, o1 = pop(t, WT('g9', '百分之十六点六') - 0.2, 0.5); s2, o2 = pop(t, WT('g9', '百分之二十七点五') - 0.2, 0.5)
        if VERT:
            stat_card(cv, 90, 900, 530, 1110, '2025 年营业收入', '−16.6', '%', o1 * oB * a, RED, 70, REDG)
            stat_card(cv, 550, 900, 990, 1110, '2025 年净利润', '−27.5', '%', o2 * oB * a, RED, 70, REDG)
        else:
            stat_card(cv, 1000, 200, 1380, 440, '2025 年营业收入', '−16.6', '%', o1 * oB * a, RED, 70, REDG)
            stat_card(cv, 1420, 200, 1800, 440, '2025 年净利润', '−27.5', '%', o2 * oB * a, RED, 70, REDG)
        ow = reveal(t, 'g9', '原料牛黄的成本高')
        oh = reveal(t, 'g9', '二零二六年上半年')
        if VERT:
            label(cv, '上市以来第一次双双下降 · 牛黄成本高、高价核心产品卖得少', 540, 856, 22, GREY, ow * oB * a, 'sans_bold')
        else:
            label(cv, '上市以来第一次双双下降', 1400, 500, 28, WHITE, ow * oB * a, 'sans_black')
            label(cv, '原料牛黄成本高 · 高价核心产品卖得少', 1400, 550, 26, GREY, ow * oB * a, 'sans_bold')
            label(cv, '2026 年上半年：营收和净利润还在下降', 1400, 610, 26, RED, oh * oB * a, 'sans_bold')
        oe = reveal(t, 'g9', '围栏守住了')
        if VERT:
            label(cv, '2026 年上半年：营收和净利润还在下降', 540, 1150, 24, RED, oh * oB * a, 'sans_bold')
            big(cv, '围栏守住了，围栏里的生意却变小了', W / 2, 1222, 38, a=oe * oB * a, grad=PURPG, glow=0.4)
        else: big(cv, '围栏守住了，围栏里的生意却变小了', 1400, 740, 40, a=oe * oB * a, grad=PURPG, glow=0.4)
    source(cv, '片仔癀 2025 年年报、2026 年半年报' if oB > 0.5 else '片仔癀 2024、2025 年年报', a)


def sc_g10(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('g10') - 0.3, T('g10') + 0.4))
    head(cv, '体检结果', a, WHITE, y=P(330, 190))
    for i, (n, d, col, ks, w_) in enumerate((('恒瑞医药', ('新药能不能一款接一款、', '价格谈不谈得拢'), GOLD, ('hengrui', 'hengrui2'), '恒瑞要看的'),
                                              ('片仔癀', '围栏里的生意本身', SECRET, ('pzh', 'pzh2'), '片仔癀要看的'))):
        o = reveal(t, 'g10', w_, 0.5) * a
        if VERT: x0, y0, x1, y1 = 90, 420 + i * 400, 990, 790 + i * 400
        else: x0, y0, x1, y1 = 110 + i * 870, 280, 940 + i * 870, 780
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.9), 0.92 * o, col, glow=0.3)
        if VERT: k = thumb(cv, ks, x0 + 16, y0 + 16, x0 + 340, y1 - 16, o, edge=col); cx = (x0 + 360 + x1) / 2
        else: k = thumb(cv, ks, x0 + 16, y0 + 16, x1 - 16, y0 + 260, o, edge=col); cx = (x0 + x1) / 2
        label(cv, n, cx, P(y0 + 80, y0 + 320), 40, col, o, 'sans_black')
        label(cv, '要看的', cx, P(y0 + 140, y0 + 380), 26, GREY, o, 'sans_bold')
        quote_block(cv, list(d) if isinstance(d, tuple) else wrap(d, P(10, 13)), cx, P(y0 + 200, y0 + 440), 30, o, 'sans_black', WHITE, 1.35, anchor='c')
    label(cv, '我们只陈述事实，判断留给你', W / 2, P(1250, 850), 30, GREY, reveal(t, 'g10', '我们只陈述事实') * a, 'sans_bold')


# ═══════════════════════════ 07 · 验证清单 ═══════════════════════════
CHECKS = (('绕得开吗', '专利围住的，是不是大家必须走的路？有没有替代技术？', GOLD),
          ('还能围多久', '核心专利还剩几年？到期以后，收入会掉多少？有没有新的专利接上？', SKY),
          ('守得住吗', '官司打不打得赢？会不会被强制许可、反垄断改了条件？秘密会不会泄露？', TEAL))
FAILS = ('到期了', '被绕开了', '规则改了', '秘密漏了')


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('v1') - 0.2, T('v1') + 0.4))
    big(cv, '技术护城河验证清单', W / 2, P(300, 150), 56, a=a, grad=GOLDG, glow=0.4)
    label(cv, '先分清四件事 · 再问三个问题 · 最后看一个风险', W / 2, P(375, 215), 28, GREY, a, 'sans_bold')
    # 四件事
    o4 = reveal(t, 'v2', '先分清')
    four = (('技术领先', TECH), ('法律排他', GOLD), ('技术秘密', SECRET), ('做生意的本事', AMBER))
    hl = reveal(t, 'v2', '只有中间两样')
    for i, (n, col) in enumerate(four):
        mid = i in (1, 2)
        o = o4 * a * (1.0 if mid else 1 - 0.55 * hl)
        if VERT: x = 160 + i * 253; y = 470
        else: x = 420 + i * 360; y = 290
        chip(cv, n, x, y, o, col if (mid or hl < 0.5) else GREY, P(28, 30))
    if hl > 0.003:
        label(cv, '真正能让别人不能用的：中间两样', W / 2, P(545, 350), 26, GOLD, hl * a, 'sans_black')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45)
        if VERT:
            y = 690 + i * 165
            card(cv, 70, y - 70, 1010, y + 70, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
            label(cv, '%d' % (i + 1), 125, y, 44, c, o, 'oswald')
            label(cv, n, 175, y - 30, 36, c, o, 'sans_black', anchor='l')
            quote_block(cv, wrap(d, 30), 175, y + 18, 23, o, 'sans_med', WHITE, 1.3)
        else:
            x0 = 110 + i * 580; y0 = 400
            card(cv, x0, y0, x0 + 540, y0 + 250, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
            label(cv, '%d' % (i + 1), x0 + 50, y0 + 50, 44, c, o, 'oswald')
            label(cv, n, x0 + 100, y0 + 50, 36, c, o, 'sans_black', anchor='l')
            quote_block(cv, wrap(d, 14), x0 + 40, y0 + 115, 24, o, 'sans_med', WHITE, 1.4)
    s, o = pop(t, HIT['check3'] - 0.15, 0.45)
    c = (1.0, 0.62, 0.55)
    if VERT: x0, y0, x1, y1 = 70, 1150, 1010, 1300
    else: x0, y0, x1, y1 = 110, 690, 1810, 850
    card(cv, x0, y0, x1, y1, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
    label(cv, '风险：围栏会倒', x0 + 40, y0 + P(40, 45), 32, c, o, 'sans_black', anchor='l')
    for i, n in enumerate(FAILS):
        oi = reveal(t, 'v6', n, 0.3) * o
        if VERT: chip(cv, n, 190 + i * 233, y0 + 105, oi, c, 26)
        else: chip(cv, n, 680 + i * 290, y0 + 80, oi, c, 30)


# ═══════════════════════════ 08 · 答案 ═══════════════════════════
def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '技术领先，为什么不等于护城河？', W / 2, P(320, 170), 40, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        oa = reveal(t, 'z1', '领先只是跑在前面') * o1
        ob = reveal(t, 'z1', '护城河要的') * o1
        if VERT:
            x0, y0, x1, y1 = 90, 430, 990, 760
            card(cv, x0, y0, x1, y1, mix(TECH, INK, 0.9), 0.92 * oa, TECH, glow=0.3)
            label(cv, '领先：只是跑在前面', 540, y0 + 60, 38, TECH, oa, 'sans_black')
            g = 1 - 0.85 * ease(lin(t, WT('z1', '别人迟早追得上') - 0.3, WT('z1', '别人迟早追得上') + 1.0))
            runner(cv, (x0 + 80, y0 + 150, x1 - 80, y0 + 230), t, oa, g)
            label(cv, '别人迟早追得上', 540, y1 - 50, 28, RED, reveal(t, 'z1', '别人迟早追得上') * o1, 'sans_bold')
            x0, y0, x1, y1 = 90, 800, 990, 1250
            card(cv, x0, y0, x1, y1, mix(GOLD, INK, 0.9), 0.92 * ob, GOLD, glow=0.4)
            label(cv, '护城河：别人不能用', 540, y0 + 60, 40, GOLD, ob, 'sans_black')
            c = (540, 1040); core(cv, c, 52, ob, TECH, t)
            fence(cv, (c[0] - 120, c[1] - 105, c[0] + 120, c[1] + 105), ob, 1.0, glow=0.8)
            st = ring_pts(c, 330, 8, 0.2); stops = [toward(p, c, 180) for p in st]
            st = [(min(960, max(120, p[0])), min(1230, max(880, p[1]))) for p in st]
            stops = [(min(960, max(120, p[0])), min(1230, max(880, p[1]))) for p in stops]
        else:
            x0, y0, x1, y1 = 110, 260, 930, 820
            card(cv, x0, y0, x1, y1, mix(TECH, INK, 0.9), 0.92 * oa, TECH, glow=0.3)
            label(cv, '领先：只是跑在前面', 520, y0 + 70, 40, TECH, oa, 'sans_black')
            g = 1 - 0.85 * ease(lin(t, WT('z1', '别人迟早追得上') - 0.3, WT('z1', '别人迟早追得上') + 1.0))
            runner(cv, (x0 + 80, 470, x1 - 80, 560), t, oa, g)
            label(cv, '别人迟早追得上', 520, y1 - 80, 32, RED, reveal(t, 'z1', '别人迟早追得上') * o1, 'sans_bold')
            x0, y0, x1, y1 = 990, 260, 1810, 820
            card(cv, x0, y0, x1, y1, mix(GOLD, INK, 0.9), 0.92 * ob, GOLD, glow=0.4)
            label(cv, '护城河：别人不能用', 1400, y0 + 70, 40, GOLD, ob, 'sans_black')
            c = (1400, 560); core(cv, c, 56, ob, TECH, t)
            fence(cv, (c[0] - 130, c[1] - 120, c[0] + 130, c[1] + 120), ob, 1.0, glow=0.8)
    o2 = fi(x2)
    if o2 <= 0.003: return
    rows = ((KOD, '柯达', '跑在了最前面，却没守住', ('sasson', 'kodak_tower'), '柯达跑在了最前面'),
            (QCB, '高通', '围住了大家必须走的路，至今还在收费', ('qcom_hq', 'qcom_chip'), '高通围住了'))
    for i, (col, n, d, ks, w_) in enumerate(rows):
        o = reveal(t, 'z2', w_, 0.5) * o2
        if VERT: x0, y0, x1, y1 = 90 + i * 460, 400, 530 + i * 460, 880
        else: x0, y0, x1, y1 = 110 + i * 870, 240, 940 + i * 870, 560
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.9), 0.92 * o, col, glow=0.3)
        if VERT:
            thumb(cv, ks, x0 + 16, y0 + 16, x1 - 16, y0 + 230, o, edge=col)
            label(cv, n, (x0 + x1) / 2, y0 + 290, 40, col, o, 'sans_black')
            quote_block(cv, wrap(d, 8), (x0 + x1) / 2, y0 + 360, 28, o, 'sans_bold', WHITE, 1.35, anchor='c')
        else:
            thumb(cv, ks, x0 + 16, y0 + 16, x0 + 340, y1 - 16, o, edge=col)
            label(cv, n, (x0 + 360 + x1) / 2, y0 + 90, 40, col, o, 'sans_black')
            quote_block(cv, wrap(d, 11), (x0 + 360 + x1) / 2, y0 + 170, 28, o, 'sans_bold', WHITE, 1.35, anchor='c')
    for i, (n, w_) in enumerate((('绕不开', '绕不开'), ('围得久', '围得久'), ('守得住', '守得住'))):
        if VERT: chip(cv, n, 220 + i * 320, 980, reveal(t, 'z2', w_) * o2, QCOL[i], 38)
        else: chip(cv, n, 560 + i * 400, 650, reveal(t, 'z2', w_) * o2, QCOL[i], 36)
    ol = reveal(t, 'z2', '这样的技术') * o2
    if VERT:
        big(cv, '这样的技术，', W / 2, 1110, 64, a=ol, grad=GOLDG, glow=0.7)
        big(cv, '才是护城河', W / 2, 1220, 72, a=ol * reveal(t, 'z2', '才是护城河'), grad=GOLDG, glow=0.7)
    else:
        w1 = text_w('这样的技术，', 'serif_black', 64, 0.02); w2 = text_w('才是护城河', 'serif_black', 68, 0.02)
        x1_ = W / 2 - (w1 + w2) / 2
        big(cv, '这样的技术，', x1_ + w1 / 2, 780, 64, a=ol, grad=GOLDG, glow=0.7)
        big(cv, '才是护城河', x1_ + w1 + w2 / 2, 780, 68, a=ol * reveal(t, 'z2', '才是护城河'), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))
