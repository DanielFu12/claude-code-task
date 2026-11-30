"""《规模大，为什么还不赚钱？｜规模经济》横版分镜（1920×1080 · 30fps）。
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


# ═══════════════════════ 引子 · 航空 ═══════════════════════
def sc_air(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, 0.0, 0.8))
    k3 = ease(lin(t, T('o3') - 0.4, T('o3') + 0.4))
    full(cv, 'csa_park', t, 0.0, T('o3'), a * (1 - k3), sat=0.7, warm=0.05, gain=0.55)
    full(cv, 'spring', t, T('o3') - 0.4, T('o5'), a * k3, sat=0.75, warm=0.1, gain=0.55)
    shade(cv, 0.35, 0.8, 0.15)
    if t < T('o2') - 0.1:
        s, o = pop(t, HIT['record'] - 0.6, 0.6)
        stat(cv, W / 2, CY + 40, '7.7', '亿人次', o, size=200, usize=64, grad=GOLDG)
        label(cv, '2025 年 · 中国民航旅客运输量 · 创新高', W / 2, CY + 190, 36, WHITE, o, 'sans_bold')
        source(cv, '民航局 2026 年 1 月发布', o); cred(cv, ['csa_park'], a)
        return
    o2 = ease(lin(t, T('o2') - 0.2, T('o2') + 0.4)); dim(cv, 1 - 0.8 * o2)
    label(cv, '机队规模', 120, 220, 42, WHITE, o2, 'serif_black', anchor='l')
    label(cv, '营收均创新高 · 两家亏损', 1100, 220, 30, (1.0, 0.70, 0.62), ease(lin(t, WT('o2', '营收') - 0.2, WT('o2', '营收') + 0.3)) * o2, 'sans_bold', anchor='r')
    for i, (n, v) in enumerate(FLEET):
        y = 330 + i * 110; k = ease(lin(t, WT('o2', n) - 0.2, WT('o2', n) + 0.5))
        label(cv, n, 120, y, 40, WHITE, o2, 'sans_black', anchor='l')
        bar(cv, 260, y, 1100, v * k, (0.78, 0.42, 0.38), o2, 46)
    ol = ease(lin(t, HIT['loss3'] - 0.4, HIT['loss3'] + 0.2))
    stat(cv, 1520, 360, '−25', '亿元', ol, col=RED, size=130, usize=50, grad=REDG)
    label(cv, '三大航合计', 1520, 470, 32, WHITE, ol, 'sans_bold')
    if t > T('o3') - 0.2:
        o3 = ease(lin(t, T('o3') - 0.1, T('o3') + 0.4)); y = 330 + 3 * 110 + 30
        kk = ease(lin(t, WT('o3', '一百三十四架') - 0.3, WT('o3', '一百三十四架') + 0.4))
        label(cv, '春秋', 120, y, 40, TEAL, o3, 'sans_black', anchor='l')
        bar(cv, 260, y, 1100, 0.134 * kk, TEAL, o3, 46)
        label(cv, '134 架', 260 + 840 * 0.134 + 26, y, 32, TEAL, o3 * kk, 'sans_bold', anchor='l')
        os_ = ease(lin(t, HIT['spring'] - 0.4, HIT['spring'] + 0.2))
        stat(cv, 1520, 620, '+23', '亿元', os_, col=TEAL, size=130, usize=50, grad=TEALG)
        label(cv, '春秋航空', 1520, 730, 32, WHITE, os_, 'sans_bold')
    if t > T('o4') - 0.2:
        big(cv, '大得多的，反而赚不过小的', W / 2, 850, 60, a=ease(lin(t, T('o4') - 0.1, T('o4') + 0.4)), grad=GOLDG, glow=0.4)
    source(cv, '民航局；三大航、春秋航空 2025 年年报', o2)
    cred(cv, ['spring' if t > T('o3') else 'csa_park'], a)


# ═══════════════════════ 引子 · 芯片代工 ═══════════════════════
def sc_fab(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.5))
    full(cv, 'tsmc_fab', t, T('o5') - 0.3, T('o7'), a, sat=0.55, warm=-0.15, contrast=1.1, gain=0.42)
    shade(cv, 0.35, 0.8, 0.2)
    o = ease(lin(t, WT('o5', '台积电') - 0.3, WT('o5', '台积电') + 0.2))
    label(cv, '换一个行业', W / 2, 190, 34, GREY, a, 'sans_bold')
    big(cv, '台积电', W / 2, 290, 110, a=o, grad=GOLDG, glow=0.5)
    ok = ease(lin(t, HIT['tsmc'] - 0.6, HIT['tsmc'] + 0.4))
    ring(cv, (420, 560), 160, 0.725 * ok, GOLD, o, 22)
    label(cv, '72.5%', 420, 560, 62, GOLD_HI, o * ok, 'oswald')
    label(cv, '全球晶圆代工收入份额', 420, 770, 28, WHITE, o * ok, 'sans_bold')
    label(cv, '2026 年二季度 · 集邦咨询', 420, 815, 24, GREY, o * ok, 'sans_med')
    op = ease(lin(t, WT('o5', '净赚') - 0.3, WT('o5', '净赚') + 0.2))
    label(cv, '2025 全年 · 每收入 100 元', 960, 430, 28, WHITE, op, 'sans_bold')
    oh = ease(lin(t, HIT['profit'] - 0.4, HIT['profit'] + 0.2))
    stat(cv, 960, 560, '45', '元', oh, size=160, usize=56, grad=GOLDG)
    label(cv, '是净利润', 960, 680, 34, GOLD_HI, oh, 'sans_black')
    label(cv, '净赚 552 亿美元', 960, 735, 26, GREY, op, 'sans_med')
    if t > T('o6') - 0.2:
        oi = ease(lin(t, HIT['intel'] - 0.5, HIT['intel'] + 0.2))
        card(cv, 1290, 420, 1830, 760, (0.10, 0.06, 0.06), 0.88 * oi, RED, glow=0.3)
        label(cv, '同一年', 1560, 480, 30, WHITE, oi, 'sans_bold')
        label(cv, '想追上来的英特尔', 1560, 530, 30, WHITE, oi, 'sans_bold')
        stat(cv, 1560, 640, '−103', '亿美元', oi, col=RED, size=100, usize=40, grad=REDG)
    source(cv, '台积电：2025 全年净利润；英特尔：2025 财年 10-K 代工部门经营亏损', a)
    cred(cv, ['tsmc_fab'], a)


def sc_contrast(cv, t):
    bg(cv, t, (0.07, 0.06, 0.08))
    a = ease(lin(t, T('o7') - 0.3, T('o7') + 0.4))
    q = ease(lin(t, WT('o7', '差别在哪') - 0.35, WT('o7', '差别在哪') + 0.2)); qs = ease(lin(t, WT('o7', '差别在哪') - 0.8, WT('o7', '差别在哪') - 0.4))
    pic(cv, 'csa_park', 0, 0, W // 2 - 4, H, a * (1 - 0.75 * q), 1.05, sat=0.5, gain=0.42)
    pic(cv, 'tsmc_12b', W // 2 + 4, 0, W, H, a * (1 - 0.75 * q), 1.05, sat=0.6, warm=0.1, gain=0.42)
    L = layer(); line(L, (W / 2, 140), (W / 2, 880), 3); stroke_layer(cv, L, GOLD, 0.8 * a * (1 - qs), glow=1.2)
    o1 = ease(lin(t, WT('o7', '在航空业') - 0.2, WT('o7', '在航空业') + 0.3)) * (1 - qs)
    label(cv, '航空', W / 4, 330, 72, WHITE, o1, 'serif_black')
    label(cv, '做大规模', W / 4, 460, 38, GREY, o1, 'sans_bold')
    label(cv, '没换来利润', W / 4, 540, 52, (1.0, 0.62, 0.55), o1, 'sans_black')
    o2 = ease(lin(t, WT('o7', '在芯片代工') - 0.2, WT('o7', '在芯片代工') + 0.3)) * (1 - qs)
    label(cv, '芯片代工', W * 3 / 4, 330, 72, WHITE, o2, 'serif_black')
    label(cv, '做大规模', W * 3 / 4, 460, 38, GREY, o2, 'sans_bold')
    label(cv, '成了护城河', W * 3 / 4, 540, 52, GOLD, o2, 'sans_black')
    big(cv, '差别在哪？', W / 2, CY - 30, 120, a=q, grad=GOLDG, glow=0.5)
    oq = ease(lin(t, WT('o7', '规模大') - 0.3, WT('o7', '规模大') + 0.2))
    label(cv, '这一期，我们就来回答', W / 2, CY + 110, 40, GREY, oq, 'serif_semi', track=0.1)
    cred(cv, ['csa_park', 'tsmc_12b'], a * (1 - q))


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.35)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 760 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    k = ease(lin(u, 0.0, 0.8)); L = layer(); rect(L, W / 2 - 700, CY - 330, W / 2 + 700, CY + 330, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '规模大，为什么还不赚钱？', W / 2, CY - 120, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '规模经济', W / 2, CY + 60, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'ECONOMIES OF SCALE', W / 2, CY + 150, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 04 期', W / 2, CY + 210, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════ 01 · 一碗面的账 ═══════════════════════
def sc_noodle(cv, t):
    bg(cv, t, (0.08, 0.07, 0.06))
    a = ease(lin(t, T('p1') - 0.3, T('p1') + 0.5))
    if t < T('p4') - 0.1:
        x3 = 1 - ease(lin(t, T('p3') - 0.3, T('p3') + 0.1))
        pic(cv, 'noodle', LX0, PY0, LX1, PY1, a, 1.05, cy=0.45, edge=GOLD, sat=0.9, warm=0.2, gain=0.8)
        of = ease(lin(t, WT('p2', '房租') - 0.3, WT('p2', '房租') + 0.2)) * x3
        label(cv, '固定的', 1180, 260, 36, GOLD, of, 'sans_black')
        for i, n in enumerate(('房租', '装修', '厨房设备')): chip(cv, n, 1180, 360 + i * 100, ease(lin(t, WT('p2', n) - 0.2, WT('p2', n) + 0.2)) * x3, GOLD, 34)
        ov = ease(lin(t, WT('p2', '面条') - 0.3, WT('p2', '面条') + 0.2)) * x3
        label(cv, '卖一碗，花一碗', 1600, 260, 36, BLUE, ov, 'sans_black')
        for i, n in enumerate(('面条', '肉', '汤料')): chip(cv, n, 1600, 360 + i * 100, ease(lin(t, WT('p2', n) - 0.2, WT('p2', n) + 0.2)) * x3, BLUE, 34)
        cred(cv, ['noodle'], a)
        if t < T('p3') - 0.1: return
        o3 = ease(lin(t, T('p3') - 0.1, T('p3') + 0.3))
        label(cv, '一个月的房租', RX, 250, 36, WHITE, o3, 'sans_bold')
        n = 100 if t < HIT['bowl1000'] - 0.2 else 1000
        kk = ease(lin(t, HIT['bowl100'] - 0.3, HIT['bowl100'] + 0.6)) if n == 100 else 1.0
        L = layer(); rect(L, 1000, 310, 1800, 500, r=12); fill(cv, L, mix(GOLD, INK, 0.25), 0.95 * o3)
        L = layer()
        for i in range(1, int(n * (kk if n == 100 else 1))):
            x = 1000 + 800 * i / n; line(L, (x, 314), (x, 496), 1 if n == 1000 else 2)
        stroke_layer(cv, L, INK, (0.9 if n == 100 else 0.32) * o3)
        for j, (s_, ts) in enumerate((('卖 100 碗：每碗摊 1 份', HIT['bowl100']), ('卖 1000 碗：每碗只剩 1/10', HIT['bowl1000']))):
            label(cv, s_, RX, 600 + j * 100, 44 if j else 40, GOLD_HI if j else WHITE, ease(lin(t, ts - 0.3, ts + 0.2)) * o3, 'sans_black' if j else 'sans_bold')
        return
    of = ease(lin(t, T('p4') - 0.2, T('p4') + 0.4))
    up = ease(lin(t, T('p5') - 0.4, T('p5') + 0.4)); y = 380 - 160 * up; sz = 64 - 14 * up
    label(cv, '规模经济的第一性原理', W / 2, y - 110, 36, GREY, of * (1 - up), 'serif_semi', track=0.1)
    hf = ease(lin(t, WT('p4', '固定成本摊得越薄') - 0.3, WT('p4', '固定成本摊得越薄') + 0.3))
    hv = ease(lin(t, WT('p4', '采购价') - 0.3, WT('p4', '采购价') + 0.3))
    w1 = text_w('单位成本 = ', 'serif_black', sz); w2 = text_w('固定成本 ÷ 产量', 'serif_black', sz); w3 = text_w(' + 变动成本', 'serif_black', sz)
    x0 = W / 2 - (w1 + w2 + w3) / 2
    text(cv, '单位成本 = ', x0, y, 'serif_black', sz, WHITE, anchor='l', alpha=of, shadow=0.6)
    text(cv, '固定成本 ÷ 产量', x0 + w1, y, 'serif_black', sz, mix(WHITE, GOLD, hf), anchor='l', alpha=of, shadow=0.6, glow=0.4 * hf)
    text(cv, ' + 变动成本', x0 + w1 + w2, y, 'serif_black', sz, mix(WHITE, BLUE, hv), anchor='l', alpha=of, shadow=0.6)
    if t < T('p5') - 0.1:
        label(cv, '卖得越多，固定成本摊得越薄', W / 2, y + 150, 42, GOLD_HI, hf, 'sans_black')
        label(cv, '进货量大，采购价压低，变动成本也降', W / 2, y + 240, 36, BLUE, hv, 'sans_bold')
        return
    o5 = ease(lin(t, T('p5') - 0.1, T('p5') + 0.4))
    label(cv, '要变成护城河，还藏着三个前提', W / 2, 320, 38, WHITE, o5, 'sans_bold')
    for i, (n, d) in enumerate(PREMS):
        s, o = pop(t, HIT['prem%d' % i] - 0.15, 0.45); x = W / 2 - 590 + i * 590; c = PCOL[i]
        card(cv, x - 270, 400, x + 270, 640, mix(c, INK, 0.86), 0.92 * o, c, r=16, glow=0.5)
        label(cv, '①②③'[i], x, 450, 52, c, o, 'sans_black')
        label(cv, n, x, 530, 50, c, o, 'serif_black')
        label(cv, d, x, 600, 28, WHITE, o, 'sans_med')
    o7 = ease(lin(t, T('p7') - 0.2, T('p7') + 0.3))
    big(cv, '少一个，规模就只是“大”', W / 2, 750, 56, a=o7, color=WHITE, glow=0.2)
    label(cv, '变不成便宜，更变不成护城河', W / 2, 840, 36, GOLD, o7, 'sans_bold')
    source(cv, '三个前提为本片归纳（综合 Greenwald、Helmer 的规模经济研究）', o5)


# ═══════════════════════ 02 · 芒格与巴菲特 ═══════════════════════
def sc_masters(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('q1') - 0.3, T('q1') + 0.4))
    om = ease(lin(t, WT('q1', '芒格') - 0.3, WT('q1', '芒格') + 0.2))
    ob = ease(lin(t, WT('q2', '巴菲特') - 0.3, WT('q2', '巴菲特') + 0.2))
    q3 = ease(lin(t, T('q3') - 0.2, T('q3') + 0.4))
    pic(cv, 'munger', 90, 190, 430, 560, om * (1 - q3), 1.0, cy=0.35, edge=GOLD, sat=0.7, gain=0.85)
    pic(cv, 'buffett_2015', 990, 190, 1330, 560, ob * (1 - q3), 1.15, cy=0.3, edge=GOLD, sat=0.7, gain=0.85)
    if t < T('q3') - 0.1:
        label(cv, '芒格 · 1994 · 南加州大学', 260, 600, 26, GOLD, om, 'sans_bold')
        label(cv, '巴菲特 · 2007 · 股东信', 1160, 600, 26, GOLD, ob, 'sans_bold')
        oq = ease(lin(t, HIT['munger'] - 0.6, HIT['munger'] + 0.2))
        quote_card(cv, '芒格谈规模优势', ['“我觉得连锁店', '　特别有意思。”'], 460, 230, 930, oq, 38)
        quote_card(cv, '巴菲特', ['“最糟糕的生意：增长很快、', '　需要大量资本，', '　却几乎不赚钱。”'], 1360, 230, 1840, ob, 34,
                   reveal=lin(t, WT('q2', '最糟糕') - 0.2, WT('q2', '几乎不赚钱', end=True)))
        oa = ease(lin(t, HIT['airlines'] - 0.4, HIT['airlines'] + 0.2))
        big(cv, '“想想航空业。”', 1600, 640, 54, a=oa, grad=REDG, glow=0.3)
        cred(cv, ['munger', 'buffett_2015'], a)
        return
    big(cv, '两人并不矛盾', W / 2, 360, 80, a=q3, color=WHITE, glow=0.2)
    oh = ease(lin(t, HIT['reconcile'] - 0.4, HIT['reconcile'] + 0.2))
    label(cv, '规模是不是优势，要看三个前提', W / 2, 500, 42, GOLD, oh, 'sans_black')
    for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), W / 2 - 400 + i * 400, 650, oh, PCOL[i], 34)


# ═══════════════════════ 03 · 前提一：摊得薄 ═══════════════════════
def sc_spread(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    prem_nav_h(cv, 0, a)
    if t < T('a3') - 0.1:
        pa = ease(lin(t, T('a1') - 0.2, T('a1') + 0.4))
        pic(cv, 'csa_park', LX0, 280, LX1, 820, pa, 1.05, edge=GOLD, sat=0.6, gain=0.6)
        o2 = ease(lin(t, T('a2') - 0.2, T('a2') + 0.3))
        label(cv, '一班飞机：飞机、机组、航油基本定了', RX, 310, 32, WHITE, o2, 'sans_bold')
        k = lin(t, WT('a2', '坐一百人') - 0.2, WT('a2', '坐得越满', end=True))
        n = int(round(40 + 140 * ease(k)))
        seats(cv, RX, 460, n, o2, gap=24)
        label(cv, '坐了 %d 人' % (100 if n < 130 and k < 0.55 else n), 1000, 590, 30, TEAL, o2, 'sans_bold', anchor='l')
        label(cv, '每座分摊的成本', 1000, 670, 30, WHITE, o2, 'sans_bold', anchor='l')
        bar(cv, 1240, 670, 1800, 40 / max(40, n), GOLD, o2, 40)
        label(cv, '坐得越满，每个座位摊得越薄', RX, 790, 40, GOLD_HI, ease(lin(t, WT('a2', '坐得越满') - 0.3, WT('a2', '坐得越满') + 0.2)), 'sans_black')
        cred(cv, ['csa_park'], pa)
        return
    if t < T('a3b') - 0.1:
        o3 = ease(lin(t, T('a3') - 0.2, T('a3') + 0.3))
        label(cv, '可公司要变大', 480, 300, 46, WHITE, o3, 'serif_black')
        k2 = ease(lin(t, WT('a3', '多买飞机') - 0.2, WT('a3', '多烧航油', end=True)))
        L = layer()
        for i in range(8):
            if i < 4 or k2 > (i - 3) / 5: plane_icon(L, 180 + (i % 4) * 200, 440 + (i // 4) * 140, 1.0)
        stroke_layer(cv, L, (0.75, 0.80, 0.90), o3, glow=0.3)
        kd = ease(lin(t, WT('a3', '机队翻一倍') - 0.2, WT('a3', '机队翻一倍') + 0.8))
        for i, (n, v) in enumerate((('飞机', 0.45), ('机组', 0.30), ('航油', 0.55))):
            y = 320 + i * 100
            label(cv, n, 1000, y, 34, WHITE, o3, 'sans_bold', anchor='l')
            bar(cv, 1100, y, 1820, v * (1 + kd), (0.80, 0.48, 0.42), o3, 40)
        of = ease(lin(t, HIT['fuel'] - 0.4, HIT['fuel'] + 0.2))
        label(cv, '航油 ≈ 国航 2025 年收入的 29%', 1000, 640, 32, (1.0, 0.70, 0.62), of, 'sans_bold', anchor='l')
        big(cv, '机队 ×2，成本也差不多 ×2', W / 2, 820, 54, a=kd, color=WHITE, glow=0.2)
        source(cv, '国航 2025 年年报：航油成本 500.41 亿元 ÷ 营业收入 1714.85 亿元', of)
        return
    if t < T('a4b') - 0.1:
        ob = ease(lin(t, T('a3b') - 0.2, T('a3b') + 0.4)); o4 = ease(lin(t, T('a4') - 0.2, T('a4') + 0.4))
        card(cv, 90, 280, 930, 720, (0.08, 0.09, 0.11), 0.9 * ob, BLUE, glow=0.3)
        label(cv, '美国航空公司成本研究 · 1984', 510, 340, 30, BLUE, ob, 'sans_bold')
        k1 = ease(lin(t, WT('a3b', '跟公司大小') - 0.3, WT('a3b', '跟公司大小') + 0.2))
        label(cv, '成本高低  ≠  公司大小', 510, 450, 48, WHITE, ob * k1, 'serif_black')
        strike(cv, 510 + 140, 450, 220, ease(lin(t, WT('a3b', '几乎没有关系') - 0.1, WT('a3b', '几乎没有关系') + 0.4)), ob * k1)
        kd = ease(lin(t, HIT['dense1'] - 0.4, HIT['dense1'] + 0.2))
        label(cv, '=  航线上的客流密度', 510, 570, 48, GOLD, ob * kd, 'serif_black')
        s, o = pop(t, WT('a3b', '这个') - 0.2, 0.6)
        big(cv, '密', 830, 660, 100, a=o * ob, scale=0.8 + 0.2 * s, grad=GOLDG, glow=1.0)
        source(cv, 'Caves, Christensen & Tretheway (1984), RAND Journal of Economics', ob)
        if t > T('a4') - 0.2:
            quote_card(cv, '巴菲特 · 2007 年股东信', ['“从莱特兄弟那天起，', '　持久的竞争优势，在这个', '　行业里就一直可望而不可及。”'], 1000, 300, 1830, o4, 40,
                       reveal=lin(t, T('a4') + 0.2, WT('a4', '可望而不可及', end=True)))
        return
    if t < T('a5') - 0.1:
        o = ease(lin(t, T('a4b') - 0.2, T('a4b') + 0.4))
        pic(cv, 'spring', LX0, 280, LX1, 820, o, 1.05, edge=TEAL, sat=0.8, warm=0.1, gain=0.8)
        label(cv, '那春秋航空凭什么赚钱？', RX, 330, 46, WHITE, o, 'serif_black')
        chip(cv, '一 · 只飞一种机型（A320）', RX, 450, ease(lin(t, WT('a4b', '一是') - 0.2, WT('a4b', '一是') + 0.3)), BLUE, 34)
        chip(cv, '二 · 密：客座率 91.5%', RX, 560, ease(lin(t, WT('a4b', '二靠') - 0.2, WT('a4b', '二靠') + 0.3)), GOLD, 34)
        big(cv, '靠每一班坐得满', RX, 700, 56, a=ease(lin(t, WT('a4b', '它赚钱') - 0.3, WT('a4b', '它赚钱') + 0.2)), grad=GOLDG, glow=0.4)
        label(cv, '不靠公司大', RX, 790, 40, WHITE, ease(lin(t, WT('a4b', '它赚钱') - 0.3, WT('a4b', '它赚钱') + 0.2)), 'sans_black')
        source(cv, '春秋航空 2025 年年报：A320 系列 134 架，客座率 91.53%', o)
        cred(cv, ['spring'], o)
        return
    o = ease(lin(t, T('a5') - 0.2, T('a5') + 0.4))
    pic(cv, 'tsmc_12b', LX0, 280, LX1, 820, o, 1.05, edge=GOLD, sat=0.7, warm=0.1, gain=0.75)
    label(cv, '台积电正好相反', RX, 320, 46, WHITE, o, 'serif_black')
    chip(cv, '一座先进晶圆厂：动辄上百亿美元', RX, 420, ease(lin(t, HIT['fab'] - 0.5, HIT['fab'] + 0.2)), GOLD, 32)
    oc = ease(lin(t, HIT['capex'] - 0.5, HIT['capex'] + 0.2))
    stat(cv, 1150, 580, '409', '亿美元', oc, size=96, usize=38, grad=GOLDG)
    label(cv, '2025 年资本开支', 1150, 660, 28, WHITE, oc, 'sans_bold')
    kw = ease(lin(t, WT('a6', '摊在') - 0.3, WT('a6', '分到的就最少', end=True)))
    dots(cv, 1420, 520, 12, 5, 30, int(60 * kw), o, on=GOLD, r=10)
    label(cv, '摊在全球最多的代工晶圆上', RX, 790, 40, GOLD_HI, kw, 'sans_black')
    source(cv, '台积电 2025 年第四季度法说会', oc)
    cred(cv, ['tsmc_12b'], o)


# ═══════════════════════ 04 · 前提二：比对手大 ═══════════════════════
def sc_bigger(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    prem_nav_h(cv, 1, a, done=(0,))
    if t < T('b4') - 0.1:
        o = ease(lin(t, T('b2') - 0.2, T('b2') + 0.4))
        pic(cv, 'solar_wall', LX0, 280, LX1, 820, o, 1.05, edge=GOLD, sat=0.8, gain=0.8)
        for i, n in enumerate(('隆基', '通威', '晶科', '天合')):
            x = 1080 + i * 200; k = ease(lin(t, WT('b2', n) - 0.2, WT('b2', n) + 0.5))
            L = layer(); rect(L, x - 60, 640 - 260 * k, x + 60, 640, r=8); fill(cv, L, (0.60, 0.66, 0.78), 0.9 * o)
            label(cv, n, x, 680, 32, WHITE, o, 'sans_bold')
        label(cv, '谁也没比谁大出一截', 1380, 310, 40, WHITE, ease(lin(t, WT('b2', '谁也没比谁') - 0.3, WT('b2', '谁也没比谁') + 0.2)), 'sans_black')
        x3 = 1 - ease(lin(t, T('b3') - 0.2, T('b3') + 0.2))
        chip(cv, '产品同质 · 一起扩产 · 产能 > 需求', 1380, 770, ease(lin(t, WT('b2', '产能远远超过需求') - 0.3, WT('b2', '产能远远超过需求') + 0.2)) * x3, (1.0, 0.65, 0.58), 30)
        label(cv, '2025.7 工信部座谈：治理低价无序竞争', 1380, 850, 30, GOLD_HI, ease(lin(t, WT('b2', '工信部') - 0.3, WT('b2', '工信部') + 0.2)) * x3, 'sans_bold')
        if t > T('b3') - 0.2:
            label(cv, '都很大，就等于都不大', 1380, 770, 42, WHITE, ease(lin(t, T('b3') - 0.1, T('b3') + 0.3)), 'serif_black')
            stat(cv, 1380, 860, '≈ −298', '亿元', ease(lin(t, HIT['solarloss'] - 0.5, HIT['solarloss'] + 0.2)), col=RED, size=76, usize=34, grad=REDG)
        source(cv, '通威、隆基、天合 2025 年年报，晶科业绩快报；工信部 2025-07 座谈会', o)
        cred(cv, ['solar_wall'], o)
        return
    if t < T('b7') - 0.1:
        o = ease(lin(t, T('b4') - 0.2, T('b4') + 0.4))
        pic(cv, 'wmt_dc', LX0, 280, LX1, 820, o, 1.05, edge=GOLD, sat=0.7, gain=0.7)
        label(cv, '围着配送中心，一圈一圈往外铺', RX, 300, 34, WHITE, o, 'sans_bold')
        dc_map(cv, t, WT('b4', '小镇') - 0.3, WT('b4', '一圈一圈', end=True) + 1.5, RX, 520, o * (1 - ease(lin(t, T('b6') - 0.4, T('b6') + 0.1))), 0.9)
        od = ease(lin(t, HIT['dense2'] - 0.4, HIT['dense2'] + 0.2)) * (1 - ease(lin(t, T('b6') - 0.3, T('b6'))))
        label(cv, '卡车一趟、一条广告：钱是固定的', RX, 760, 32, WHITE, od, 'sans_bold')
        label(cv, '店越密，摊到每家店上越少', RX, 830, 38, GOLD_HI, od, 'sans_black')
        big(cv, '密', 1800, 430, 100, a=od, grad=GOLDG, glow=1.0)
        if t > T('b6') - 0.3:
            o6 = ease(lin(t, T('b6') - 0.2, T('b6') + 0.3)); kx = ease(lin(t, HIT['overtake'] - 0.8, HIT['overtake'] + 0.2))
            for j, (n, c) in enumerate((('西尔斯 · 全国规模更大', GREY), ('沃尔玛 · 区域里更密', GOLD))):
                label(cv, n, RX, 520 + 90 * (j if kx < 0.5 else 1 - j), 44, c, o6, 'sans_black')
            label(cv, '1990 年前后，沃尔玛成为全美第一', RX, 760, 36, GOLD_HI, kx, 'sans_bold')
        source(cv, 'Holmes (2011) Econometrica；大英百科（1990 年沃尔玛超过西尔斯）', o)
        cred(cv, ['wmt_dc'], o)
        return
    o = ease(lin(t, T('b7') - 0.2, T('b7') + 0.4))
    label(cv, '规模要比的', W / 2, 320, 40, GREY, o, 'sans_bold')
    big(cv, '不是谁的总量最大', W / 2, 430, 64, a=o, color=WHITE, glow=0.1)
    strike(cv, W / 2, 430, 560, ease(lin(t, WT('b7', '而是') - 0.2, WT('b7', '而是') + 0.3)), o)
    label(cv, '而是在客户所在的那个市场里', W / 2, 570, 42, WHITE, ease(lin(t, WT('b7', '客户所在') - 0.3, WT('b7', '客户所在') + 0.2)), 'sans_bold')
    big(cv, '比对手大、比对手密', W / 2, 700, 84, a=ease(lin(t, HIT['relative'] - 0.5, HIT['relative'] + 0.2)), grad=GOLDG, glow=0.6)


# ═══════════════════════ 05 · 前提三：对手追不上 ═══════════════════════
def sc_catch(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    prem_nav_h(cv, 2, a, done=(0, 1))
    if t < T('c3') - 0.1:
        o = ease(lin(t, T('c2') - 0.2, T('c2') + 0.4))
        pic(cv, 'csa_park', LX0, 280, LX1, 820, o, 1.1, cx=0.6, edge=GOLD, sat=0.6, gain=0.65)
        ol = ease(lin(t, HIT['lease'] - 0.5, HIT['lease'] + 0.2))
        stat(cv, RX, 380, '≈ 50%', '', ol, size=120, grad=GOLDG)
        label(cv, '全世界的客机，大约一半是租来的', RX, 480, 34, WHITE, ol, 'sans_bold')
        chip(cv, '飞机可以租', RX - 200, 600, ease(lin(t, WT('c2', '飞机可以租') - 0.2, WT('c2', '飞机可以租') + 0.3)), BLUE, 34)
        chip(cv, '机组可以招', RX + 200, 600, ease(lin(t, WT('c2', '机组可以招') - 0.2, WT('c2', '机组可以招') + 0.3)), BLUE, 34)
        big(cv, '规模来得快，也就挡不住谁', RX, 760, 50, a=ease(lin(t, WT('c2', '规模来得快') - 0.3, WT('c2', '规模来得快') + 0.2)), color=WHITE, glow=0.2)
        source(cv, 'CAPA：全球商用飞机约 53% 为租赁（2024 年 2 月）', ol)
        cred(cv, ['csa_park'], o)
        return
    if t < T('c5') - 0.1:
        o = ease(lin(t, T('c3') - 0.2, T('c3') + 0.4)); o4 = ease(lin(t, T('c4') - 0.2, T('c4') + 0.4))
        label(cv, '全球晶圆代工收入份额 · 2026 年二季度', 520, 300, 30, WHITE, o, 'sans_bold')
        for i, (n, v, c) in enumerate((('台积电', 0.725, GOLD), ('三星', 0.059, (0.70, 0.74, 0.82)), ('中芯国际', 0.054, (0.70, 0.74, 0.82)))):
            y = 400 + i * 90; k = ease(lin(t, T('c3') + 0.1 * i, T('c3') + 0.8 + 0.1 * i))
            label(cv, n, 100, y, 34, c, o, 'sans_black', anchor='l')
            bar(cv, 270, y, 820, v / 0.8 * k, c, o, 40)
            label(cv, '%.1f%%' % (v * 100), 940, y, 30, c, o * k, 'oswald', anchor='r')
        label(cv, '英特尔：一年亏掉 103 亿美元，还没追上', 520, 700, 32, (1.0, 0.65, 0.58), ease(lin(t, HIT['notyet'] - 0.6, HIT['notyet'] + 0.2)), 'sans_black')
        chip(cv, '还有工艺经验 → 第 07 期', 520, 800, ease(lin(t, WT('c3', '工艺经验') - 0.3, WT('c3', '工艺经验') + 0.2)), TEAL, 30)
        if t > T('c4') - 0.2:
            L = layer(); rect(L, 1060, 260, 1820, 470, fill=False, w=6, r=10); stroke_layer(cv, L, GOLD, o4, glow=1.0)
            label(cv, '技术 + 资本的门槛', 1440, 330, 46, GOLD, o4, 'serif_black')
            label(cv, '对手拿着钱，也一时追不上', 1440, 410, 32, WHITE, o4, 'sans_bold')
            on = ease(lin(t, WT('c4', '没有这道门槛') - 0.3, WT('c4', '没有这道门槛') + 0.2))
            label(cv, '没有这道门槛的生意：', 1440, 540, 34, (1.0, 0.65, 0.58), on, 'sans_black')
            steps = (('高利润', '全变成'), ('引来对手', '有钱赚'), ('砸钱扩产', '扩产'), ('规模被追平', '追平'))
            shown = [s_ for s_, key in steps if t > WT('c4', key) - 0.3]
            if shown and on > 0: label(cv, '  →  '.join(shown), 1440, 650, 34, (1.0, 0.65, 0.58), on, 'sans_black')
        source(cv, '集邦咨询 TrendForce 2026 年二季度；英特尔 2025 财年 10-K', o)
        return
    if t < T('c8') - 0.1:
        o = ease(lin(t, T('c5') - 0.2, T('c5') + 0.4))
        pic(cv, 'costco_int2', LX0, 280, LX1, 820, o, 1.05, edge=TEAL, sat=0.8, warm=0.1, gain=0.75)
        label(cv, '省下的钱，大部分让给会员', RX, 300, 34, WHITE, o, 'sans_bold')
        x6 = 1 - ease(lin(t, T('c6') - 0.3, T('c6')))
        o5 = ease(lin(t, WT('c5', '不到四千种') - 0.3, WT('c5', '不到四千种') + 0.2)) * x6
        stat(cv, 1180, 470, '< 4000', '种', o5, size=80, usize=34, grad=TEALG, col=TEAL)
        label(cv, '每家店的商品', 1180, 545, 26, GREY, o5, 'sans_med')
        oc = ease(lin(t, HIT['costco'] - 0.5, HIT['costco'] + 0.2)) * x6
        stat(cv, 1620, 470, '≈ 11%', '', oc, size=80, grad=TEALG, col=TEAL)
        label(cv, '毛利率 · 2025 财年', 1620, 545, 26, GREY, oc, 'sans_med')
        if t > T('c6') - 0.3:
            o6 = ease(lin(t, T('c6') - 0.3, T('c6') + 0.3)); c = (RX, 560)
            L = layer(); circle(L, c, 130, 3); stroke_layer(cv, L, TEAL, 0.6 * o6)
            rot = (t - T('c6')) * 0.6
            for i, n in enumerate(('会员更多', '进货量更大', '采购价更低', '价格更低')):
                ang = -math.pi / 2 + i * math.pi / 2
                chip(cv, n, c[0] + 300 * math.cos(ang), c[1] + 185 * math.sin(ang), ease(lin(t, T('c6') + 0.6 * i, T('c6') + 0.6 * i + 0.4)) * o6, TEAL, 28)
            L = layer(); arc(L, c, 130, math.degrees(rot), math.degrees(rot) + 60, 6); stroke_layer(cv, L, GOLD_HI, o6, glow=1.2)
            label(cv, '规模经济分享', RX, 560, 30, GOLD, ease(lin(t, HIT['shared'] - 0.5, HIT['shared'] + 0.2)), 'sans_black')
            if t > T('c7') - 0.2:
                big(cv, '追的代价太高 → 城墙', W / 2, 880, 54, a=ease(lin(t, HIT['wall'] - 0.5, HIT['wall'] + 0.2)), grad=GOLDG, glow=0.7)
        source(cv, 'Costco 2025 财年 10-K；“规模经济分享”出自 Nick Sleep', o)
        cred(cv, ['costco_int2'], o)
        return
    o = ease(lin(t, T('c8') - 0.2, T('c8') + 0.4))
    big(cv, '规模要守得住，通常有两条路', W / 2, 320, 60, a=o, color=WHITE, glow=0.2)
    for i, (n, d, c, key) in enumerate((('台积电', '门槛高到有钱也追不上', GOLD, '要么像台积电'), ('Costco', '省下的钱让给客户，对手追起来不划算', TEAL, '要么像Costco'))):
        x = W / 2 - 430 + i * 860; oo = ease(lin(t, WT('c8', key) - 0.3, WT('c8', key) + 0.2))
        card(cv, x - 400, 440, x + 400, 700, mix(c, INK, 0.85), 0.92 * oo, c, glow=0.5)
        label(cv, n, x, 530, 54, c, oo, 'serif_black')
        label(cv, d, x, 620, 32, WHITE, oo, 'sans_bold')


# ═══════════════════════ 06 · 规模也会反过来伤人 ═══════════════════════
def sc_hurt(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    big(cv, '规模也会失效', W / 2, 230, 72, a=a, grad=REDG, glow=0.3)
    items = (('组织变慢', '芒格：规模最大的缺陷，是一变大，就有了官僚主义', 'f2', HIT['fail1']),
             ('需求一缩', '晶圆厂折旧照提，开工率一掉，每片成本往上走', 'f3', HIT['fail2']),
             ('技术换代', '新工艺、新渠道，绕开你的规模（电商绕开门店）', 'f4', HIT['fail3']))
    for i, (n, d, lid, th) in enumerate(items):
        s, o = pop(t, th - 0.4, 0.5); x = W / 2 - 600 + i * 600
        on = T(lid) - 0.2 <= t < (T(items[i + 1][2]) - 0.2 if i < 2 else 1e9)
        card(cv, x - 280, 340, x + 280, 740, (0.12, 0.07, 0.07) if on else (0.09, 0.09, 0.10), 0.92 * o, RED if on else GREY, glow=0.5 if on else 0.0)
        label(cv, '①②③'[i], x, 410, 56, RED if on else GREY, o, 'sans_black')
        label(cv, n, x, 500, 48, WHITE, o, 'serif_black')
        for j, l in enumerate(wrap(d, 14)): label(cv, l, x, 590 + j * 44, 28, (0.88, 0.88, 0.90), o * (1.0 if on else 0.7), 'sans_med')
    of = ease(lin(t, WT('f3', '固定成本越重') - 0.3, WT('f3', '固定成本越重') + 0.2)) * (1 - ease(lin(t, T('f4') - 0.3, T('f4'))))
    label(cv, '固定成本越重：好处越大，下滑时伤得也越重', W / 2, 830, 34, GOLD_HI, of, 'sans_bold')


# ═══════════════════════ 07 · 中国考题 ═══════════════════════
def sc_china(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('g7') - 0.3:
        a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
        if t < T('g4') - 0.1:
            o = ease(lin(t, T('g2') - 0.2, T('g2') + 0.4))
            pic(cv, 'rider', LX0, 200, LX1, 820, o, 1.05, cy=0.45, edge=GOLD, sat=0.8, warm=0.15, gain=0.75)
            big(cv, '美团', RX, 240, 90, a=a, grad=GOLDG, glow=0.4)
            label(cv, '上一期的问题：留住美团的，会不会是规模？', RX, 370, 32, WHITE, o, 'sans_bold')
            o3 = ease(lin(t, T('g3') - 0.2, T('g3') + 0.3))
            chip(cv, '固定投入：调度系统 · 配送站点', RX, 510, ease(lin(t, WT('g3', '一笔是') - 0.2, WT('g3', '一笔是') + 0.3)), BLUE, 32)
            chip(cv, '密：订单越密，一趟顺路多送几单', RX, 630, ease(lin(t, WT('g3', '另一笔') - 0.2, WT('g3', '另一笔') + 0.3)), GOLD, 32)
            big(cv, '密', RX, 780, 100, a=ease(lin(t, HIT['dense3'] - 0.4, HIT['dense3'] + 0.2)) * o3, grad=GOLDG, glow=1.0)
            cred(cv, ['rider'], o)
            return
        big(cv, '美团', W / 2, 220, 80, a=a, grad=GOLDG, glow=0.4)
        if t < T('g5') - 0.1:
            o = ease(lin(t, T('g4') - 0.2, T('g4') + 0.4))
            label(cv, '外卖份额', W / 2, 330, 40, WHITE, o, 'serif_black')
            k = ease(lin(t, WT('g4', '可补贴一来') - 0.2, WT('g4', '四十三')))
            for i, (n, v0, v1, c) in enumerate((('美团', 0.70, 0.43, GOLD), ('淘宝闪购', 0.20, 0.42, (1.0, 0.55, 0.35)))):
                y = 450 + i * 120; v = v0 + (v1 - v0) * k
                label(cv, n, 420, y, 38, c, o, 'sans_black', anchor='l')
                bar(cv, 640, y, 1400, v, c, o, 46)
                label(cv, ('约 %d 成' % round(v * 10)) if k < 0.5 else '%d%%' % round(v * 100), 1500, y, 32, c, o * (1.0 if (k > 0.5 or i == 0) else 0), 'sans_bold' if k < 0.5 else 'oswald', anchor='r')
            label(cv, '大战前：第三方按 GMV 估算' if k < 0.5 else '2026 年二季度：艾瑞咨询口径', W / 2, 690, 28, GREY, o, 'sans_med')
            chip(cv, '其他机构：美团领先 8–11 个百分点（高盛 49/41 · 国信 52/41）', W / 2, 800, ease(lin(t, WT('g4', '其他机构') - 0.3, WT('g4', '其他机构') + 0.2)), GREY, 28)
            source(cv, '艾瑞咨询《2026 上半年外卖市场情况扫描报告》；雷峰网；高盛、国信证券估算', o)
            return
        o = ease(lin(t, T('g5') - 0.2, T('g5') + 0.4))
        rows = (('摊得薄', '✓', '固定投入 + 订单密度在降成本', HIT['mt_q']),
                ('比对手大', '?', '差距被大大缩小', WT('g5', '比对手大')),
                ('对手追不上', '?', '只要肯花钱，规模短期能买到', HIT['buyable']))
        scorecard(cv, t, 100, 300, rows, o, w=900, mx=290)
        og = ease(lin(t, HIT['mt_profit'] - 0.5, HIT['mt_profit'] + 0.2))
        stat(cv, 1450, 420, '+56.7', '亿元', og, size=100, usize=40, grad=TEALG, col=TEAL)
        label(cv, '2026 年二季度核心本地商业经营利润', 1450, 510, 28, WHITE, og, 'sans_bold')
        label(cv, '公司表述：行业竞争趋于理性', 1450, 560, 26, GREY, og, 'sans_med')
        big(cv, '守不守得住：局部的密度能否重新拉开', W / 2, 800, 46, a=ease(lin(t, WT('g6', '要看美团') - 0.3, WT('g6', '要看美团') + 0.2)), grad=GOLDG, glow=0.3)
        source(cv, '美团 2026 年中期业绩（2026-08-28）', og)
        return
    a = ease(lin(t, T('g7') - 0.3, T('g7') + 0.4))
    if t < T('g9') - 0.1:
        pic(cv, 'byd_seal', LX0, 200, LX1, 820, a, 1.05, edge=GOLD, sat=0.8, gain=0.8)
        big(cv, '比亚迪', RX, 240, 90, a=a, grad=GOLDG, glow=0.4)
        label(cv, '2025 年国内乘用车零售量', RX, 350, 30, WHITE, a, 'sans_bold')
        for i, (n, v, c) in enumerate((('比亚迪', 348.5, GOLD), ('吉利（第二）', 260.6, (0.70, 0.74, 0.82)))):
            y = 440 + i * 90; k = ease(lin(t, WT('g7', '三百四十八点五') - 0.3 + 0.4 * i, WT('g7', '三百四十八点五') + 0.5 + 0.4 * i))
            label(cv, n, 960, y, 32, c, a, 'sans_black', anchor='l')
            bar(cv, 1170, y, 1680, v / 360 * k, c, a, 40)
            label(cv, '%.1f 万' % v, 1840, y, 28, c, a * k, 'sans_bold', anchor='r')
        chip(cv, '电池、芯片自己造：量撑得起，自建工厂才摊得薄', RX, 640, ease(lin(t, T('g8') - 0.2, T('g8') + 0.3)), BLUE, 28)
        og = ease(lin(t, WT('g8', '放到全球') - 0.3, WT('g8', '放到全球') + 0.2))
        label(cv, '中国市场：前两个前提基本占着', RX, 750, 28, GREY, og, 'sans_med')
        label(cv, '全球：排在丰田、大众之后', RX, 800, 28, GREY, og, 'sans_med')
        source(cv, '乘联会 2025 年厂商零售排名；2025 年全球车企销量（丰田 1132.5 万、大众约 898 万）', a)
        cred(cv, ['byd_seal'], a)
        return
    o = ease(lin(t, T('g9') - 0.2, T('g9') + 0.4))
    big(cv, '比亚迪', W / 2, 220, 80, a=a, grad=GOLDG, glow=0.4)
    rows = (('摊得薄', '✓', '销量撑起自建工厂的固定成本', T('g9')),
            ('比对手大', '✓', '中国市场：比第二名多近 90 万辆', T('g9') + 0.3),
            ('对手追不上', '?', '对手还在扩产，价格战还没停', HIT['byd_q']))
    scorecard(cv, t, W / 2 - 470, 300, rows, o, w=940, mx=290)
    big(cv, '这份成本优势，守得住吗？', W / 2, 760, 56, a=ease(lin(t, HIT['byd_q'] - 0.5, HIT['byd_q'] + 0.2)), color=WHITE, glow=0.2)


# ═══════════════════════ 08 · 验证清单 ═══════════════════════
def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '规模经济验证清单', W / 2, 200, 70, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个前提 + 一个风险', W / 2, 280, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); x = 120 + (i % 2) * 860; y = 420 + (i // 2) * 200
        card(cv, x, y - 75, x + 820, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x + 60, y, 46, c, o, 'oswald')
        label(cv, n, x + 120, y - 26, 40, c, o, 'sans_black', anchor='l')
        label(cv, d, x + 120, y + 30, 26, WHITE, o, 'sans_med', anchor='l')
    ok = ease(lin(t, WT('k3', '最低有效规模') - 0.3, WT('k3', '最低有效规模') + 0.2)) * (1 - ease(lin(t, T('k4') - 0.3, T('k4'))))
    label(cv, '最低有效规模：单位成本降到最低，至少要做到的规模', W / 2, 850, 28, GOLD_HI, ok, 'sans_bold')


# ═══════════════════════ 09 · 答案 ═══════════════════════
def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    label(cv, '规模大，为什么还不赚钱？', W / 2, 220, 40, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    big(cv, '规模大 ≠ 单位成本低', W / 2 - 440, 340, 60, a=ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2)), color=WHITE, glow=0.2)
    big(cv, '单位成本低 ≠ 护城河', W / 2 + 440, 340, 60, a=ease(lin(t, WT('z1', '单位成本低，也') - 0.3, WT('z1', '单位成本低，也') + 0.2)), color=(0.85, 0.85, 0.88), glow=0.1)
    for i, (n, _) in enumerate(PREMS):
        chip(cv, n, W / 2 - 400 + i * 400, 500, ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2)), PCOL[i], 38)
    big(cv, FINAL_LINE, W / 2, 680, 86, a=ease(lin(t, WT('z2', '三样都有') - 0.3, WT('z2', '三样都有') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))

CLIPS = V.CLIPS


def load_clips():
    pass


SC = [
    (0.0, T('o5') - 0.3, sc_air), (T('o5') - 0.3, T('o7') - 0.3, sc_fab), (T('o7') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('q1') - 0.3, sc_noodle), (T('q1') - 0.3, T('a1') - 0.3, sc_masters),
    (T('a1') - 0.3, T('b1') - 0.3, sc_spread), (T('b1') - 0.3, T('c1') - 0.3, sc_bigger), (T('c1') - 0.3, T('f1') - 0.3, sc_catch),
    (T('f1') - 0.3, T('g1') - 0.3, sc_hurt), (T('g1') - 0.3, T('k1') - 0.3, sc_china), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist),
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
        for fi in range(f0, f1):
            p.stdin.write(to8(render(fi)).tobytes())
            if (fi - f0) % 150 == 0: print('chunk', f0, fi, flush=True)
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
