"""《一个市场，为什么只容得下几家公司？｜有效规模》横版分镜（1920×1080 · 30fps）。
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


def gate_nav_h(cv, active, a, y=180, done=()):
    for i, (n, _) in enumerate(GATES):
        x = W / 2 - 420 + i * 420; on = i == active; ok = i in done; c = GCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 180, y - 32, x + 180, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 32 if on else 28, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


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


# ═══════════════════════ 第 08 期 · 有效规模 · 横版分镜 ═══════════════════════
_R = np.random.default_rng(11)
BLDH = [(150 + (i % 7) * 112 + _R.uniform(-8, 8), 470 + (i // 7) * 135, _R.uniform(56, 76), _R.uniform(70, 110), _R.uniform(0, 1))
        for i in range(21)]


def city_h(cv, t, a, k_xc, k_merge, y_off=0):
    for x, y, w, h, r in BLDH:
        xc = r < 0.38 * k_xc
        building(cv, x, y + y_off, w, h, a, scr=mix(XC, FM, k_merge) if xc else FM)


def sc_lift(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.8, T('o2') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '这些年', W / 2, 300, 40, GREY, o1, 'sans_bold')
        big(cv, '两场砸钱的价格战', W / 2, 410, 84, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, d) in enumerate((('第一场', '电梯广告'), ('第二场', '快递'))):
            ts = WT('o1', '两个行业') + 0.3 * i
            o = ease(lin(t, ts, ts + 0.4)) * o1; x = 560 + i * 800
            card(cv, x - 320, 540, x + 320, 680, (0.08, 0.08, 0.10), 0.9 * o, (FM, XC)[i], glow=0.3)
            label(cv, n, x - 260, 610, 32, GREY, o, 'sans_bold', anchor='l')
            label(cv, d, x - 100, 610, 48, WHITE, o, 'sans_black', anchor='l')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '第一场 · 电梯广告', W / 2, 200, 46, WHITE, o2, 'sans_black')
    k_xc = ease(lin(t, WT('o2', '新潮传媒') - 0.2, WT('o2', '分众传媒') + 0.8))
    k_m = ease(lin(t, HIT['merge'] - 0.8, HIT['merge'] + 0.6))
    city_h(cv, t, o2, k_xc, k_m)
    label(cv, '■ 分众传媒', 120, 820, 28, FM, o2, 'sans_black', anchor='l')
    label(cv, '■ 新潮传媒', 380, 820, 28, XC, o2 * ease(lin(t, WT('o2', '新潮传媒') - 0.3, WT('o2', '新潮传媒'))), 'sans_black', anchor='l')
    label(cv, '一座城的楼宇点位（示意）', 880, 820, 22, GREY, o2, 'sans_med', anchor='r')
    x3 = ease(lin(t, T('o3') - 0.6, T('o3') - 0.1)); x4 = ease(lin(t, T('o4') - 0.6, T('o4') - 0.1))
    oa = o2 * fo(x3)
    if oa > 0.003:
        for i, s in enumerate(('2018 · 百度领投 21 亿元', '2019 · 京东投资')):
            ts = HIT['xc21'] if i == 0 else WT('o2', '京东')
            s_, o = pop(t, ts - 0.4, 0.5)
            chip(cv, s, RX, 340 + i * 100, o * oa, XC, 34)
        oc = ease(lin(t, WT('o2', '挑战行业老大') - 0.3, WT('o2', '挑战行业老大') + 0.2)) * oa
        label(cv, '挑战行业老大', RX, 560, 40, WHITE, oc, 'sans_black')
    ob = o2 * fi(x3) * fo(x4)
    if ob > 0.003:
        label(cv, '两家都打得很疼', RX, 300, 40, WHITE, ob, 'sans_black')
        ox = ease(lin(t, WT('o3', '亏了十亿多') - 0.6, WT('o3', '亏了十亿多') + 0.2)) * ob
        label(cv, '新潮 · 2018', 1000, 390, 30, XC, ox, 'sans_black', anchor='l')
        label(cv, '收入 10.05 亿元 ｜ 净亏损 10.74 亿元', 1830, 390, 28, WHITE, ox, 'sans_bold', anchor='r')
        of = ease(lin(t, WT('o3', '跟着大举扩张') - 0.3, WT('o3', '跟着大举扩张') + 0.2)) * ob
        label(cv, '分众 · 净利润', 1000, 470, 30, FM, of, 'sans_black', anchor='l')
        kd = ease(lin(t, HIT['fm_drop'] - 1.0, HIT['fm_drop'] + 0.3))
        for i, (yr, v) in enumerate(((2018, 58.23), (2019, 18.75))):
            y = 540 + i * 70; oo = of * (1 if i == 0 else kd)
            label(cv, str(yr), 1000, y, 30, GREY, oo, 'oswald', anchor='l')
            bar(cv, 1110, y, 1650, v / 60, FM if i == 0 else RED, oo, 34)
            label(cv, '%.2f 亿' % v, 1830, y, 28, FM if i == 0 else RED, oo, 'sans_black', anchor='r')
        s_, od = pop(t, HIT['fm_drop'] - 0.2, 0.5)
        chip(cv, '−67.8%', 1180, 700, od * ob, RED, 34)
        label(cv, '同期还有扩张成本、广告市场下行', 1830, 700, 24, GREY, od * ob, 'sans_med', anchor='r')
    oc = o2 * fi(x4)
    if oc > 0.003:
        for i, s in enumerate(('2025 · 分众宣布收购新潮', '2026-10 · 市场监管总局附加条件批准')):
            ts = WT('o4', '宣布收购新潮') if i == 0 else WT('o4', '附加条件')
            s_, o = pop(t, ts - 0.4, 0.5)
            chip(cv, s, RX, 340 + i * 100, o * oc, GOLD, 32)
        s_, om = pop(t, HIT['merge'] - 0.4, 0.5)
        big(cv, '行业第一和第二，', RX, 580, 54, a=om * oc, grad=GOLDG, glow=0.4)
        big(cv, '合成了一家', RX, 670, 54, a=om * oc, grad=GOLDG, glow=0.4)
    source(cv, '顾家家居公告（2019）；分众传媒 2018、2019 年年报；市场监管总局（2026-10-10）', o2)


def sc_express(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.4))
    label(cv, '第二场 · 快递', W / 2, 200, 46, WHITE, a, 'sans_black')
    kk = media(cv, t, T('o5') - 0.3, 'kuaidi_v', (), LX0, 270, LX1, 700, a, sat=0.85, gain=0.95)
    if not kk:
        for i in range(8):
            y = 300 + i * 50; oo = a * ease(lin(t, T('o5') + 0.15 * i, T('o5') + 0.15 * i + 0.5))
            L = layer(); line(L, (120, y), (840, y), 4); stroke_layer(cv, L, KD[i], 0.7 * oo)
            for j in range(5):
                x = 120 + ((t * 120 * (1 + 0.1 * i) + j * 150 + i * 37) % 720)
                L = layer(); rect(L, x - 12, y - 10, x + 12, y + 10, r=3); fill(cv, L, KD[i], 0.9 * oo)
        label(cv, '前八名，各有一张全国网（示意）', 480, 720, 24, GREY, a, 'sans_med')
    for i, (s, ts) in enumerate((('2020 · 极兔速递在国内起网，低价抢市场', HIT['jt']), ('2021 · 宣布买下百世快递国内业务', WT('o5', '百世快递')))):
        s_, o = pop(t, ts - 0.4, 0.5)
        chip(cv, s, RX, 320 + i * 92, o * a, XC, 28)
    o6 = ease(lin(t, T('o6') - 0.3, T('o6') + 0.3)) * a
    label(cv, '平均每件快递的收入', RX, 540, 32, WHITE, o6, 'sans_black')
    kd = ease(lin(t, HIT['p751'] - 1.4, HIT['p751'] + 0.2))
    for i, (yr, v, col) in enumerate(((2020, 10.55, GREY), (2025, 7.51, RED))):
        y = 620 + i * 76; oo = o6 * (ease(lin(t, WT('o6', '十块五毛五') - 0.4, WT('o6', '十块五毛五'))) if i == 0 else kd)
        label(cv, str(yr), 1000, y, 32, GREY, oo, 'oswald', anchor='l')
        bar(cv, 1110, y, 1660, v / 11, col, oo, 38)
        label(cv, '%.2f 元' % v, 1830, y, 30, col, oo, 'sans_black', anchor='r')
    s_, ofl = pop(t, HIT['floor'] - 0.4, 0.5)
    chip(cv, '义乌等地：给快递定了价格下限', RX, 820, ofl * a, (0.98, 0.78, 0.35), 28)
    source(cv, '国家邮政局；单票收入 = 快递业务收入 ÷ 业务量；公开报道', o6)
    if kk: cred(cv, [kk], a)


def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o7') - 0.3, T('o7') + 0.3))
    label(cv, '同样是砸钱打价格战', W / 2, 220, 36, GREY, a, 'sans_bold')
    for i, (n, d, col, ts) in enumerate((('电梯广告', '老大把老二收进了门', FM, WT('o7', '老大把老二')),
                                         ('快递', '全国性的快递网还有七八张', XC, HIT['contrast']))):
        x0 = 140 + i * 880; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, x0, 300, x0 + 760, 600, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, x0 + 60, 380, 46, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, x0 + 60, 460, 36, col, o, 'sans_black', anchor='l')
        if i == 0:
            L = layer(); circle(L, (x0 + 80, 540), 22, fill=True); fill(cv, L, FM, o)
            label(cv, '1 家', x0 + 130, 540, 28, FM, o, 'sans_black', anchor='l')
        else:
            for j in range(8):
                L = layer(); circle(L, (x0 + 80 + j * 46, 540), 16, fill=True); fill(cv, L, KD[j], o)
    o7 = ease(lin(t, WT('o7', '差在哪') - 0.3, WT('o7', '差在哪') + 0.2))
    big(cv, '差在哪？', W / 2, 760, 84, a=o7, grad=GOLDG, glow=0.5)


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2))
    strip(cv, W / 2 - 520 * k, 470, W / 2 + 520 * k, 0.8 * k, h=50)
    if k > 0.6: block(cv, W / 2 - 520 * k, W / 2 - 520 * k + 720 * k, 470, GOLD, 0.8 * ease(lin(u, 0.6, 1.2)), h=50)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '一个市场，为什么只容得下几家公司？', W / 2, 340, 80, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '有效规模', W / 2, 610, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.3)
    label(cv, 'EFFICIENT SCALE', W / 2, 700, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 08 期', W / 2, 760, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


def sc_buffalo(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x3 = ease(lin(t, T('p3') - 0.6, T('p3') - 0.1))
    label(cv, '1977 · 美国纽约州布法罗', 480, 200, 32, GREY, a, 'sans_bold')
    kc = ease(lin(t, HIT['close'] - 0.4, HIT['close'] + 0.8))
    for i, (k, n, col) in enumerate((('bn_bldg', '《布法罗晚报》', BN), ('ce_bldg', '《信使快报》', CE))):
        x0 = 90 + i * 410; oo = a * (1 - 0.75 * kc if i == 1 else 1)
        pic(cv, k, x0, 250, x0 + 390, 490, oo, 1.0, edge=col, sat=0.7 if i == 0 else 0.7 * (1 - kc), gain=0.9 - 0.3 * kc * i)
        label(cv, n, x0 + 195, 530, 34, col, oo, 'sans_black')
    s_, ob = pop(t, HIT['bn1977'] - 0.4, 0.5)
    chip(cv, '伯克希尔买下', 285, 595, ob * a, BN, 26)
    if kc > 0.01:
        label(cv, '1982 年 9 月 停刊', 695, 595, 30, RED, a * kc, 'sans_black')
        L = layer(); line(L, (510, 270), (870, 475), 5); stroke_layer(cv, L, RED, a * kc * 0.8)
    ow = a * fo(x3)
    if ow > 0.003:
        oww = ease(lin(t, WT('p1', '各守一块') - 0.4, WT('p1', '各守一块') + 0.3)) * ow
        label(cv, '几十年来：各守一块', RX, 250, 34, WHITE, oww, 'sans_black')
        ks = ease(lin(t, HIT['sunday'] - 0.4, HIT['sunday'] + 0.6))
        week(cv, t, 1100, 360, oww, ks)
        s_, oc_ = pop(t, HIT['court'] - 0.4, 0.5)
        chip(cv, '1977-11 · 《信使快报》起诉', RX, 640, oc_ * ow, RED, 28)
        oh = ease(lin(t, WT('p2', '硬碰硬') - 0.3, WT('p2', '硬碰硬') + 0.2)) * ow
        label(cv, '同一块市场，硬碰硬', RX, 740, 36, (0.98, 0.78, 0.35), oh, 'sans_black')
    op = a * fi(x3)
    if op > 0.003:
        pnl_chart(cv, t, 1000, 1820, 660, op, ease(lin(t, T('p3') - 0.3, HIT['p34'] + 0.3)))
        s_, o19 = pop(t, HIT['p19'] - 0.4, 0.5)
        label(cv, '1983：1,935 万', 1490, 480, 28, TEAL, o19 * op, 'sans_black')
        s_, o34 = pop(t, HIT['p34'] - 0.4, 0.5)
        label(cv, '1986：3,474 万', 1830, 400, 28, TEAL, o34 * op, 'sans_black', anchor='r')
        label(cv, '1978–1982 年年亏损', 1180, 800, 26, RED, op, 'sans_black')
    source(cv, '伯克希尔 1978–1986 年致股东信；441 F. Supp. 628（1977）', a)
    cred(cv, ['bn_bldg', 'ce_bldg'], a)


def sc_divide(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, T('p5') - 0.6, T('p5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        big(cv, '为什么非要打到只剩一家？', W / 2, 210, 56, a=o1, color=WHITE, glow=0.2)
        of = ease(lin(t, HIT['fixed'] - 0.6, HIT['fixed'] + 0.2)) * o1
        for i, n in enumerate(('印刷厂', '发行网', '编辑部')):
            chip(cv, n, 220 + i * 260, 360, ease(lin(t, WT('p4', n) - 0.3, WT('p4', n) + 0.2)) * of, GREY, 32)
        label(cv, '大头是固定成本：', 480, 470, 32, WHITE, of, 'sans_bold')
        label(cv, '读者少一半，成本砍不掉一半', 480, 530, 32, WHITE, of, 'sans_bold')
        k2 = ease(lin(t, WT('p4', '分成两半') - 0.4, WT('p4', '分成两半') + 0.6))
        Y0, CL = 800, 590
        for j, (n, frac, xx) in enumerate((('一家：读者全归它', 1.0, 1200), ('两家：各分一半', 0.5, 1600))):
            oo = of if j == 0 else of * k2
            hgt = 360 * frac; col = TEAL if hgt > Y0 - CL else RED
            for q in ((0,) if j == 0 else (-65, 65)):
                L = layer(); rect(L, xx + q - (100 if j == 0 else 50), Y0 - hgt, xx + q + (100 if j == 0 else 50), Y0, r=8); fill(cv, L, col, 0.85 * oo)
            label(cv, n, xx, Y0 + 40, 28, WHITE, oo, 'sans_bold')
        L = layer()
        for xx in range(1000, 1830, 28): line(L, (xx, CL), (xx + 14, CL), 3)
        stroke_layer(cv, L, (0.98, 0.78, 0.35), of)
        label(cv, '成本线', 1000, CL - 30, 24, (0.98, 0.78, 0.35), of, 'sans_bold', anchor='l')
        oa = ease(lin(t, WT('p4', '广告商') - 0.3, WT('p4', '广告商') + 0.2)) * o1
        label(cv, '广告商更愿意投给读者最多的那一份', 480, 650, 30, GOLD_HI, oa, 'sans_bold')
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    s_, oe = pop(t, HIT['es'] - 0.4, 0.5)
    big(cv, '有效规模', W / 2, 200, 66, a=oe * o2, grad=GOLDG, glow=0.5)
    od = ease(lin(t, HIT['divide'] - 0.3, HIT['divide'] + 0.3)) * o2
    card(cv, 260, 260, 1660, 390, (0.08, 0.08, 0.10), 0.92 * od, GOLD, glow=0.3)
    label(cv, '市场有多大', 560, 325, 42, WHITE, od * ease(lin(t, WT('p5', '市场有多大') - 0.3, WT('p5', '市场有多大'))), 'sans_black')
    label(cv, '÷', 860, 325, 54, GOLD, od, 'sans_black')
    label(cv, '一家至少要做多大', 1180, 325, 42, WHITE, od * ease(lin(t, WT('p5', '至少要做多大') - 0.3, WT('p5', '至少要做多大'))), 'sans_black')
    label(cv, '≈ 装得下几家', 1520, 325, 38, GOLD_HI, od, 'sans_black')
    s_, om = pop(t, HIT['mes'] - 0.4, 0.5)
    chip(cv, '最低有效规模（第 04 期）', 1180, 430, om * o2, GOLD, 26)
    X0, X1, Y = 260, 1660, 600
    strip(cv, X0, Y, X1, o2, 110, '市场（示意）')
    kb = ease(lin(t, WT('p5', '最低有效规模') - 0.2, WT('p5', '最低有效规模') + 0.6))
    k2 = ease(lin(t, WT('p6', '挤进来') - 0.3, WT('p6', '挤进来') + 0.6)); kr = ease(lin(t, HIT['below'] - 0.4, HIT['below'] + 0.2))
    w1 = (X1 - X0) * (0.78 - 0.30 * k2)
    block(cv, X0, X0 + w1, Y, GOLD, o2 * kb, 110, '在位者', 28, ok=kr < 0.5)
    block(cv, X0 + w1, X0 + w1 + (X1 - X0) * 0.48 * k2, Y, XC, o2 * k2, 110, '后来者', 28, ok=kr < 0.5)
    ob = ease(lin(t, HIT['below'] - 0.4, HIT['below'] + 0.2)) * o2 * (1 - ease(lin(t, WT('p6', '干脆不来') - 0.2, WT('p6', '干脆不来') + 0.4)))
    label(cv, '一挤进来：大家都跌到成本线以下', W / 2, 720, 32, RED, ob, 'sans_black')
    oc = ease(lin(t, WT('p6', '干脆不来') + 0.3, WT('p6', '干脆不来') + 0.7)) * o2
    label(cv, '算清这笔账的人，干脆不来', W / 2, 720, 34, GOLD_HI, oc, 'sans_black')
    s_, oms = pop(t, HIT['morningstar'] - 0.5, 0.5)
    label(cv, '晨星：护城河的五种来源', 300, 820, 28, GREY, oms * o2, 'sans_bold')
    for i, n in enumerate(('成本优势', '无形资产', '网络效应', '转换成本', '有效规模')):
        chip(cv, n, 640 + i * 230, 820, oms * o2, GOLD if i == 4 else GREY, 26 if i < 4 else 28)
    source(cv, '晨星经济护城河评级方法；除法为示意', o2)


def sc_quote(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p7') - 0.3, T('p7') + 0.4))
    x8 = ease(lin(t, T('p8') - 0.6, T('p8') - 0.1))
    o1 = a * fo(x8)
    if o1 > 0.003:
        pic(cv, 'buffett_2015', 90, 200, 800, 860, o1, 1.1, cy=0.35, edge=GOLD, sat=0.8, gain=0.9)
        quote_card_h(cv, '巴菲特 · 1984 年致股东信', ['一流报纸的利润很好，', '可三流报纸的利润一样好，甚至更好，', '只要它在本地是独大的那一份。'],
                     880, 300, 1830, o1, 42, GOLD, reveal=ease(lin(t, T('p7'), WT('p7', '独大的那一份') + 0.5)))
        source(cv, '伯克希尔 1984 年致股东信', o1)
        cred(cv, ['buffett_2015'], o1)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    label(cv, '这道除法，只告诉我们装得下几家', W / 2, 230, 34, GREY, o2, 'sans_bold')
    ot = ease(lin(t, WT('p8', '真的不敢来') - 0.4, WT('p8', '真的不敢来') + 0.2)) * o2
    big(cv, '要让后来的人真的不敢来', W / 2, 340, 64, a=ot, grad=GOLDG, glow=0.4)
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.2, 0.5); x = 380 + i * 580
        card(cv, x - 270, 470, x + 270, 720, mix(GCOL[i], INK, 0.86), 0.92 * o * o2, GCOL[i], glow=0.4)
        label(cv, '①②③'[i], x, 530, 52, GCOL[i], o * o2, 'sans_black')
        label(cv, n, x, 610, 40, GCOL[i], o * o2, 'sans_black')
        label(cv, d, x, 670, 26, WHITE, o * o2, 'sans_med')


def sc_gate1(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav_h(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '布法罗的报纸', W / 2, 290, 42, WHITE, o1, 'sans_black')
        X0, X1, Y = 260, 1660, 500
        strip(cv, X0, Y, X1, o1, 130, '分子：一座城的读者和广告')
        k1 = ease(lin(t, WT('a1', '分母') - 0.3, WT('a1', '分母') + 0.4))
        label(cv, '分母：一整套印刷厂和编辑部', X0, Y + 110, 26, GREY, o1 * k1, 'sans_bold', anchor='l')
        kc = ease(lin(t, WT('a1', '一旦争同一块市场') - 0.3, HIT['only1'] + 0.2))
        ks = ease(lin(t, T('a1') + 0.8, T('a1') + 1.5)) * (1 - kc)
        block(cv, X0, X0 + (X1 - X0) * 0.5, Y, CE, o1 * ks, 130, '早报 + 周日' if kc < 0.05 else None, 28)
        block(cv, X0 + (X1 - X0) * 0.5, X1, Y, BN, o1 * ks, 130, '晚报' if kc < 0.05 else None, 28)
        label(cv, '各守一块：相安无事', W / 2, 700, 34, TEAL, o1 * ks, 'sans_black')
        block(cv, X0, X0 + (X1 - X0) * (0.5 + 0.5 * kc), Y, BN, o1 * kc, 130, '一份报纸' if kc > 0.95 else None, 30)
        s_, oo = pop(t, HIT['only1'] - 0.3, 0.5)
        big(cv, '争同一块市场，只装得下一家', W / 2, 790, 52, a=oo * o1, grad=GOLDG, glow=0.4)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '再看开头的快递', W / 2, 280, 40, WHITE, o2, 'sans_black')
    X0, X1, Y = 160, 1760, 450
    strip(cv, X0, Y, X1, o2, 120, '2025 年全国快递量：1,989.5 亿件')
    kb = ease(lin(t, HIT['cr8'] - 0.8, HIT['cr8'] + 0.6))
    shares = (0.19, 0.155, 0.135, 0.13, 0.115, 0.075, 0.035, 0.03)
    x = X0
    for i, s in enumerate(shares):
        w = (X1 - X0) * s * kb
        block(cv, x, x + w, Y, KD[i], o2, 120); x += w
    s8, o8 = pop(t, HIT['cr8'] - 0.3, 0.5)
    label(cv, '前八名合计 86.8%（品牌集中度指数 CR8）', W / 2, 565, 30, WHITE, o8 * o2, 'sans_black')
    x3 = ease(lin(t, T('a3') - 0.5, T('a3')))
    oq = ease(lin(t, WT('a2', '寡头') - 0.3, WT('a2', '寡头') + 0.2)) * o2 * (1 - x3)
    label(cv, '看上去：标准的寡头', W / 2, 640, 32, GREY, oq, 'sans_bold')
    o3 = o2 * x3
    ok3 = ease(lin(t, WT('a3', '好几张全国网') - 0.3, WT('a3', '好几张全国网') + 0.2)) * o2
    label(cv, '一张全国网只占一部分：这个市场，装得下好几张全国网', W / 2, 640, 34, (0.98, 0.78, 0.35), max(o3 * 0.0, ok3), 'sans_black')
    s_, od = pop(t, HIT['down'] - 0.5, 0.5)
    label(cv, '每家都想把网填满 → 价格一路往下走', W / 2, 715, 32, RED, od * o2, 'sans_black')
    s_, orr = pop(t, HIT['rank'] - 0.6, 0.5)
    big(cv, '装得下几家，看的是除法，不是排名', W / 2, 830, 50, a=orr * o2, grad=GOLDG, glow=0.4)
    source(cv, '国家邮政局（2026-01）；各段宽度为示意', o2)


def sc_gate2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    label(cv, '就算市场只装得下一家', 480, 290, 36, WHITE, a, 'sans_black')
    ki = ease(lin(t, WT('b1', '进门不贵') - 0.3, WT('b1', '进门不贵') + 0.6))
    ko = ease(lin(t, WT('b1', '把钱拿回去') - 0.3, WT('b1', '把钱拿回去') + 0.6))
    door(cv, 480, 540, a, ki, ko)
    label(cv, '进门不贵', 220, 380, 30, XC, a * ki, 'sans_black')
    label(cv, '亏了能拿回去', 740, 720, 30, XC, a * ko, 'sans_black')
    og = ease(lin(t, WT('b1', '赌一把') - 0.3, WT('b1', '赌一把') + 0.2)) * a
    label(cv, '后来的人，就会进来赌一把', 480, 810, 34, (0.98, 0.78, 0.35), og, 'sans_black')
    ob = ease(lin(t, HIT['baumol'] - 0.6, HIT['baumol'] + 0.2)) * a
    card(cv, 960, 300, 1830, 680, (0.08, 0.08, 0.10), 0.92 * ob, GOLD, glow=0.3)
    label(cv, '鲍莫尔 · 1982 · “可竞争市场”', 1000, 360, 30, GOLD, ob, 'sans_bold', anchor='l')
    label(cv, '只要进出自由、', 1000, 450, 32, WHITE, ob, 'sans_bold', anchor='l')
    label(cv, '进来的钱随时拿得回去，', 1000, 505, 32, WHITE, ob, 'sans_bold', anchor='l')
    on_ = ease(lin(t, WT('b2', '不敢乱涨价') - 0.3, WT('b2', '不敢乱涨价') + 0.2)) * ob
    label(cv, '哪怕只有一家公司，也不敢乱涨价', 1000, 570, 32, WHITE, on_, 'sans_bold', anchor='l')
    oi = ease(lin(t, WT('b2', '有人进来') - 0.3, WT('b2', '有人进来') + 0.2)) * ob
    label(cv, '——一涨价，就会有人进来', 1000, 630, 28, GREY, oi, 'sans_med', anchor='l')
    source(cv, 'Baumol, “Contestable Markets”, American Economic Review, 1982', ob)


def sc_rail(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b3') - 0.3, T('b3') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    kr = media(cv, t, T('b3') - 0.3, 'bnsf_v', ('up1',), LX0, 260, LX1, 693, a, sat=0.85, gain=0.95)
    k5 = ease(lin(t, T('b5') - 0.8, T('b5') - 0.2))   # 视频 40 秒：b5 起换成照片，不放定格
    if kr.startswith('v_') and k5 > 0.003 and has('up1'): pic(cv, 'up1', LX0, 260, LX1, 693, a * k5, 1.0, edge=GOLD, sat=0.85, gain=0.95)
    if kr.startswith('v_') and k5 > 0.5 and has('up1'): kr = 'up1'
    label(cv, '美国的铁路：正好相反', 475, 750, 36, WHITE, a, 'sans_black')
    s_, oa = pop(t, HIT['allin'] - 0.5, 0.5)
    chip(cv, '2009 · 巴菲特宣布买下 BNSF', RX, 290, oa * a, GOLD, 30)
    label(cv, '“对美国经济未来的一次全押”', RX, 360, 30, GOLD_HI, oa * a, 'sans_bold')
    ow = ease(lin(t, WT('b3', '美国西部') - 0.3, WT('b3', '美国西部') + 0.3)) * a
    label(cv, '美国西部跨州干线，基本只属于两家', RX, 440, 30, WHITE, ow, 'sans_black')
    for i, n in enumerate(('BNSF', '联合太平洋')):
        chip(cv, n, 1250 + i * 320, 505, ow * ease(lin(t, HIT['two'] - 0.4 - (0.8 if i == 0 else 0), HIT['two'] + 0.1)), RAIL, 30)
    x4 = ease(lin(t, T('b4') - 0.3, T('b4') + 0.3)); x5 = ease(lin(t, T('b5') - 0.3, T('b5') + 0.3))
    ob = a * x4 * (1 - x5)
    if ob > 0.003:
        Y = 660
        L = layer(); line(L, (1000, Y - 14), (1830, Y - 14), 4); line(L, (1000, Y + 14), (1830, Y + 14), 4)
        for x in range(1010, 1830, 40): line(L, (x, Y - 24), (x, Y + 24), 3)
        stroke_layer(cv, L, RAIL, ob)
        kb = ease(lin(t, WT('b4', '搬不走') - 0.6, WT('b4', '搬不走') + 0.2))
        for i in range(5): coin(cv, 1100 + i * 160, Y - 70 + 70 * kb, ob * (1 - 0.5 * kb), GOLD, 16)
        label(cv, '钢轨铺下就搬不走：钱埋在了地里', RX, 590, 28, GOLD_HI, ob * kb, 'sans_black')
        kn = ease(lin(t, WT('b4', '旁边再修一条') - 0.3, WT('b4', '几千公里的铁路') + 0.4))
        L = layer()
        for x in range(1000, int(1000 + 830 * kn), 36): line(L, (x, Y + 80), (x + 18, Y + 80), 4)
        stroke_layer(cv, L, XC, ob)
        label(cv, '再修一条？货还是那么多，几家一分，谁都回不了本', RX, Y + 140, 26, XC, ob * ease(lin(t, WT('b4', '回不了本') - 0.6, WT('b4', '回不了本'))), 'sans_bold')
    oc = a * x5
    if oc > 0.003:
        label(cv, '美国铁路总里程（英里）', RX, 580, 28, GREY, oc, 'sans_bold')
        km = ease(lin(t, HIT['miles'] - 1.2, HIT['miles'] + 0.2))
        for i, (n, v, col, oo) in enumerate((('1916 年最高', 254037, GREY, oc), ('如今', 140000, RAIL, oc * km))):
            y = 640 + i * 60
            label(cv, n, 1000, y, 28, col, oo, 'sans_black', anchor='l')
            bar(cv, 1180, y, 1680, v / 260000, col, oo, 30)
            label(cv, '约 %d 万' % round(v / 10000), 1830, y, 28, col, oo, 'sans_black', anchor='r')
        orr = ease(lin(t, WT('b5', '很少有人再修') - 0.3, WT('b5', '很少有人再修') + 0.2)) * oc
        label(cv, '老线拆了不少，很少有人再修新线去抢生意', RX, 765, 26, WHITE, orr, 'sans_bold')
        s_, o23 = pop(t, HIT['bnsf235'] - 0.5, 0.5)
        label(cv, '2025 · BNSF 每收入 100 美元，净赚约 23.5 美元', RX, 830, 28, GOLD_HI, o23 * oc, 'sans_black')
    source(cv, 'BNSF SEC Form 425（2009）；美国铁路协会；伯克希尔 2025 年年报', a)
    cred(cv, [kr], a)


def sc_screen(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b6') - 0.3, T('b6') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    label(cv, '电梯广告就不一样', RX, 290, 42, WHITE, a, 'sans_black')
    ki = ease(lin(t, WT('b6', '装一块屏') - 0.3, WT('b6', '装一块屏') + 0.6))
    kh = ease(lin(t, WT('b6', '换了个主人') - 0.4, WT('b6', '换了个主人') + 0.6))
    building(cv, 480, 820, 280, 460, a, scr=mix(XC, FM, kh), scr_a=ki)
    for i in range(3): coin(cv, 150 + 120 * ki + i * 40, 420, a * ki * (1 - kh), XC, 16)
    for i in range(3): coin(cv, 650 + 160 * kh + i * 40, 420, a * kh, XC, 16)
    label(cv, '装一块屏、签一份物业合同', RX, 380, 32, WHITE, a * ki, 'sans_black')
    label(cv, '比修一条铁路便宜得多', RX, 432, 28, GREY, a * ki, 'sans_bold')
    s_, or_ = pop(t, WT('b6', '重新抢') - 0.4, 0.5)
    chip(cv, '合同到期，点位还能重新抢', RX, 510, or_ * a, XC, 28)
    s_, o78 = pop(t, HIT['xcsold'] - 0.5, 0.5)
    chip(cv, '2025 · 分众以约 78 亿元收购新潮九成股权', RX, 595, o78 * a, GOLD, 28)
    label(cv, '点位和屏幕：换了个主人，接着用', RX, 680, 30, GOLD_HI, a * kh, 'sans_black')
    s_, obl = pop(t, HIT['bleed'] - 0.8, 0.5)
    big(cv, '进来的钱拿得回，后来的人就敢来', RX, 800, 44, a=obl * a, grad=GOLDG, glow=0.4)
    source(cv, '分众传媒公告（2025）：收购新潮 90.02% 股权，对价约 77.94 亿元', a)


def sc_grow(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav_h(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '市场还在快速增长时', W / 2, 300, 40, WHITE, o1, 'sans_black')
        X0, Y = 260, 520
        kg = ease(lin(t, T('c1') + 1.0, WT('c1', '新增的那一块') + 0.6))
        strip(cv, X0, Y, 1060 + 600 * kg, o1, 130, '市场')
        block(cv, X0, 1060, Y, GOLD, o1, 130, '在位者', 30)
        kn = ease(lin(t, WT('c1', '新增的那一块') - 0.3, WT('c1', '新增的那一块') + 0.5))
        block(cv, 1060, 1060 + 600 * kn, Y, XC, o1 * kn, 130, '后来者', 30)
        label(cv, '新增的一块', 1360, Y + 115, 26, XC, o1 * kg, 'sans_bold')
        label(cv, '后来的人不用抢你的客户，接住新增的那一块就够大', W / 2, 760, 32, (0.98, 0.78, 0.35), o1 * kn, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    pic(cv, 'buffalo', LX0, 260, LX1, 700, o2, 1.0, edge=BN, sat=0.75, gain=0.9)
    label(cv, '布法罗：一座不再长大的城', 475, 760, 34, WHITE, o2, 'sans_black')
    label(cv, '伊利县人口', RX, 290, 30, GREY, o2, 'sans_bold')
    for i, (yr, v, col, key) in enumerate(((1970, 111.3, GREY, '一九七零年'), (1980, 101.5, GREY, None), (1988, 96.6, RED, '九十七万'))):
        ts = WT('c2', key) if key else (WT('c2', '一九七零年') + HIT['erie']) / 2
        oo = ease(lin(t, ts - 0.5, ts + 0.1)) * o2; y = 370 + i * 76
        label(cv, str(yr), 1000, y, 32, GREY, oo, 'oswald', anchor='l')
        bar(cv, 1110, y, 1660, v / 115, col, oo, 38)
        label(cv, '%.1f 万' % v, 1830, y, 30, col, oo, 'sans_black', anchor='r')
    s_, oc = pop(t, WT('c2', '不再长大的城') - 0.4, 0.5)
    big(cv, '很难再养出第二份报纸', RX, 700, 52, a=oc * o2, grad=GOLDG, glow=0.4)
    source(cv, '伯克希尔 1989 年致股东信（1988 年为估计数）', o2)
    cred(cv, ['buffalo'], o2)


def sc_airport(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    gate_nav_h(cv, 2, a, done=(0, 1))
    x5 = ease(lin(t, T('c5') - 0.6, T('c5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        kd = ease(lin(t, HIT['daxing'] - 0.5, HIT['daxing'] + 0.4))
        pic(cv, 'pek_t3', 90, 270, 470 if kd > 0.01 else 860, 540, o1, 1.0, edge=GOLD, sat=0.8, gain=0.9)
        if kd > 0.01: pic(cv, pick('daxing', 'daxing2'), 490, 270, 860, 540, o1 * kd, 1.0, edge=BN, sat=0.8, gain=0.9)
        label(cv, '首都机场', 280, 580, 30, GOLD, o1, 'sans_black')
        label(cv, '大兴机场 · 2019 年 9 月投运', 675, 580, 26, BN, o1 * kd, 'sans_black')
        s_, o1y = pop(t, HIT['pek1'] - 0.4, 0.5)
        chip(cv, '2018、2019 年：都超过 1 亿人次', 475, 670, o1y * o1, GOLD, 28)
        label(cv, '一座机场，快装不下了', 475, 750, 30, WHITE, o1y * o1, 'sans_black')
        o4 = ease(lin(t, T('c4') - 0.3, T('c4') + 0.3)) * o1
        label(cv, '首都机场旅客吞吐量', RX, 300, 30, GREY, o4, 'sans_bold')
        k25 = ease(lin(t, WT('c4', '七千多万人次') - 0.5, WT('c4', '少了约三成') + 0.3))
        for i, (yr, v, col, oo) in enumerate(((2019, 10000, GOLD, o4), (2025, 7074, RED, o4 * k25))):
            y = 380 + i * 76
            label(cv, str(yr), 1000, y, 32, GREY, oo, 'oswald', anchor='l')
            bar(cv, 1110, y, 1660, v / 10500, col, oo, 36)
            label(cv, '1 亿多' if i == 0 else '7,074 万', 1830, y, 28, col, oo, 'sans_black', anchor='r')
        s_, ol = pop(t, HIT['pek_loss'] - 0.5, 0.5)
        label(cv, '北京首都机场股份 · 2025 年亏损 6.3 亿元', RX, 580, 32, RED, ol * o1, 'sans_black')
        on_ = ease(lin(t, WT('c4', '不止一个') - 0.3, WT('c4', '不止一个') + 0.2)) * o1
        label(cv, '原因不止一个，大兴分走客流是其中之一', RX, 650, 28, GREY, on_, 'sans_bold')
        source(cv, '民航局机场生产统计公报；北京首都机场股份 2025 年业绩公告', o1)
        cred(cv, ['pek_t3'] + ([pick('daxing', 'daxing2')] if kd > 0.5 else []), o1)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    x6 = ease(lin(t, T('c6') - 0.6, T('c6') - 0.1))
    oa = o2 * fo(x6)
    if oa > 0.003:
        label(cv, '回头看快递 · 全国快递业务量同比增长', W / 2, 290, 34, WHITE, oa, 'sans_black')
        s_, o31 = pop(t, HIT['kd31'] - 0.5, 0.5)
        stat(cv, W / 2, 450, '+31.2%', '', o31 * oa, col=XC, size=160, usize=40)
        label(cv, '2020 年：833.6 亿件', W / 2, 580, 34, WHITE, o31 * oa, 'sans_black')
        oj = ease(lin(t, WT('c5', '极兔') - 0.3, WT('c5', '极兔') + 0.2)) * oa
        chip(cv, '极兔正是在这一年起网的', W / 2, 670, oj, XC, 32)
        ol = ease(lin(t, WT('c5', '落脚') - 0.6, WT('c5', '落脚'))) * oa
        big(cv, '市场增长得快，后来的人就有地方落脚', W / 2, 800, 46, a=ol, grad=GOLDG, glow=0.4)
        source(cv, '国家邮政局 2020 年邮政行业运行情况', oa)
    ob = o2 * fi(x6)
    if ob > 0.003:
        big(cv, '回答开头的问题', W / 2, 280, 54, a=ob, grad=GOLDG, glow=0.4)
        for i, (n, col, rows, ts, end_) in enumerate((
                ('电梯广告', FM, (('只装得下一两家', '✓'), ('进来的钱拿不回', '✗'), ('市场不再长大', '✓')), WT('c6', '电梯广告'), '进得来，赚不到钱，并进了老大'),
                ('快递', XC, (('只装得下一两家', '✗'), ('进来的钱拿不回', '?'), ('市场不再长大', '✗')), WT('c6', '快递'), '装得下好几张网，市场还在长'))):
            o = ease(lin(t, ts - 0.3, ts + 0.3)) * ob; x0 = 140 + i * 880
            card(cv, x0, 350, x0 + 760, 860, mix(col, INK, 0.88), 0.92 * o, col, glow=0.3)
            label(cv, n, x0 + 50, 420, 42, col, o, 'sans_black', anchor='l')
            for j, (g, mk) in enumerate(rows):
                y = 520 + j * 80
                label(cv, g, x0 + 70, y, 32, WHITE, o, 'sans_bold', anchor='l')
                check(cv, x0 + 480, y, mk, o, 40)
            label(cv, end_, x0 + 50, 800, 30, GOLD_HI, o * ease(lin(t, ts + 1.0, ts + 1.6)), 'sans_black', anchor='l')


def sc_focus(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三关，给两家中国公司做个体检', W / 2, 200, 30, GREY, a, 'sans_bold')
    big(cv, '分众传媒', 480, 290, 66, a=a, grad=GOLDG, glow=0.4)
    city_h(cv, t, a, 0, 0, y_off=40)
    og = ease(lin(t, HIT['half'] - 0.5, HIT['half'] + 0.2)) * a
    label(cv, '合并前份额 50%–55%（监管认定，2024）', 480, 830, 28, WHITE, og, 'sans_black')
    rows = (('只装得下一两家', '✓', '一张大网就够；很多楼盘签独家合同', WT('g2', '基本过了')),
            ('进来的钱拿不回', '?', '进门的钱不算多，也拿得回来', HIT['q']),
            ('市场不再长大', '✓', '2025 年收入只增长 4%', WT('g4', '基本过了')))
    scorecard_h(cv, t, 950, 290, rows, a * ease(lin(t, WT('g2', '第一关') - 0.4, WT('g2', '第一关'))), w=880, mx=300)
    s_, op = pop(t, HIT['cap'] - 0.5, 0.5)
    label(cv, '监管条件之一：各城市成交价 5 年内', 1390, 720, 30, (0.98, 0.78, 0.35), op * a, 'sans_black')
    label(cv, '不得高于合并前', 1390, 775, 30, (0.98, 0.78, 0.35), op * a, 'sans_black')
    source(cv, '市场监管总局公告（2026-10-10）；分众传媒 2025 年年报', a)


def sc_tower(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g6') - 0.3, T('g6') + 0.4))
    big(cv, '中国铁塔', RX, 240, 66, a=a, grad=GOLDG, glow=0.4)
    x8 = ease(lin(t, T('g8') - 0.6, T('g8') - 0.1))
    o1 = a * fo(x8)
    kt = pick('tower')
    if o1 > 0.003:
        if kt: pic(cv, kt, LX0, 220, LX1, 720, o1, 1.0, edge=GOLD, sat=0.8, gain=0.9)
        else: tower_icon(cv, 480, 700, 400, o1, ease(lin(t, WT('g6', '运营商的天线') - 0.3, WT('g6', '运营商的天线') + 0.9)))
        label(cv, '一座塔，挂好几家运营商的天线', 475, 790, 30, WHITE, o1, 'sans_black')
        for i, (k_, v, ts) in enumerate((('塔类站址', ('214.9', '万个'), WT('g6', '二百一十多万')), ('平均每座的客户', ('1.79', '家'), HIT['t179']))):
            s_, o = pop(t, ts - 0.4, 0.5)
            kv(cv, k_, v, 380, o * o1, col=GOLD, vsize=60, x=1180 + i * 430)
        rows = (('只装得下一两家', '✓', '一个站址，一座塔就够', WT('g7', '一座塔就够')),
                ('进来的钱拿不回', '✓', '钱埋在塔里', WT('g7', '拿不回')),
                ('市场不再长大', '✓', '站址一年只增加 2.6%', WT('g7', '百分之二点六')))
        scorecard_h(cv, t, 950, 470, rows, o1 * ease(lin(t, T('g7') - 0.4, T('g7'))), w=880, mx=300)
        if kt: cred(cv, [kt], o1)
    o2 = a * fi(x8)
    if o2 > 0.003:
        tower_icon(cv, 480, 690, 400, o2)
        for i, (n, col) in enumerate((('中国移动', (0.45, 0.64, 0.80)), ('中国联通', (0.90, 0.30, 0.27)), ('中国电信', (0.40, 0.80, 0.72)))):
            o = ease(lin(t, WT('g8', n) - 0.3, WT('g8', n) + 0.2)) * o2
            chip(cv, n, 200 + i * 280, 790, o, col, 30)
        os_ = ease(lin(t, WT('g8', '大股东') - 0.3, WT('g8', '大股东') + 0.2)) * o2
        label(cv, '客户只有三家，又都是它的大股东', RX, 360, 34, WHITE, os_, 'sans_black')
        oc = ease(lin(t, WT('g8', '成本加上') - 0.3, WT('g8', '成本加上') + 0.2)) * o2
        chip(cv, '租金按协议：建塔成本 + 一定的加成', RX, 450, oc, GREY, 28)
        s_, o11 = pop(t, HIT['t116'] - 0.5, 0.5)
        label(cv, '2025 · 每收入 100 元，净赚约 11.6 元', RX, 550, 34, GOLD_HI, o11 * o2, 'sans_black')
        s_, ow = pop(t, HIT['who'] - 0.8, 0.5)
        big(cv, '赚多少，还要看价格由谁说了算', RX, 690, 46, a=ow * o2, grad=GOLDG, glow=0.4)
    source(cv, '中国铁塔 2025 年全年业绩公告；中国铁塔招股书（2018）；商务定价协议公告', a)


def sc_fail(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x4 = ease(lin(t, T('f4') - 0.6, T('f4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        big(cv, '有效规模也会失效', W / 2, 200, 56, a=o1, color=WHITE, glow=0.2)
        for i, (n, ts) in enumerate((('① 边界被打开', WT('f1', '边界被打开')), ('② 门槛被拆低', WT('f1', '门槛被拆低')))):
            s_, o = pop(t, ts - 0.3, 0.5)
            chip(cv, n, W / 2 - 260 + i * 520, 290, o * o1, RED, 34)
        kp = media(cv, t, T('f1') - 0.3, V.vpick('press_v', 'press_v2'), ('bn_press', 'bn_1908'), LX0, 350, LX1, 783, o1, edge=BN, sat=0.6, gain=0.85)
        if kp: label(cv, '示意：报纸印刷', LX0 + 20, 375, 22, WHITE, o1 * (1 - ease(lin(t, T('f3') - 0.6, T('f3') - 0.3))), 'sans_bold', anchor='l')
        C = (1400, 590); kb = ease(lin(t, HIT['fail1'] - 0.2, HIT['web'] + 0.6))
        L = layer()
        if kb < 0.02: circle(L, C, 160, 4)
        else:
            for k_ in range(24):
                a0 = k_ * 15; arc(L, C, 160 + 40 * kb, a0, a0 + 15 * (1 - 0.6 * kb), 4)
        o3 = ease(lin(t, T('f3') - 0.3, T('f3') + 0.3)) * o1
        ob_ = ease(lin(t, T('f2') - 0.4, T('f2'))) * o1 * (1 - ease(lin(t, T('f3') - 0.6, T('f3') - 0.3)))
        stroke_layer(cv, L, BN, ob_)
        label(cv, '本地报纸', C[0], C[1], 34, BN, ob_, 'sans_black')
        for i in range(8):
            ang = math.radians(i * 45 + 20); r = 330
            chip(cv, '网站', C[0] + r * math.cos(ang), C[1] + r * 0.78 * math.sin(ang), ob_ * kb, GREY, 22)
        if o3 > 0.003:
            card(cv, 70, 340, 1850, 880, (0.06, 0.06, 0.08), 0.97 * o3, None, glow=0.0)
            label(cv, '报纸的一大块收入：分类广告', W / 2, 400, 36, WHITE, o3, 'sans_black')
            kf = ease(lin(t, WT('f3', '分类广告网站') - 0.3, HIT['free'] + 0.3))
            for i, n in enumerate(('招聘', '租房', '二手货')):
                chip(cv, n, W / 2 - 260 + i * 260, 500 + 120 * kf, o3, GOLD, 34)
            label(cv, '报纸版面', 420, 500, 26, GREY, o3 * (1 - kf), 'sans_med', anchor='l')
            label(cv, '分类广告网站', 420, 620, 26, GREY, o3 * kf, 'sans_med', anchor='l')
            s_, of = pop(t, HIT['free'] - 0.4, 0.5)
            label(cv, '在网上登一条：几乎不要钱', W / 2, 720, 36, RED, of * o3, 'sans_black')
            ob2 = ease(lin(t, WT('f3', '巴菲特说') - 0.3, WT('f3', '巴菲特说') + 0.2)) * o3
            label(cv, '巴菲特：人们曾为这些广告买报纸，如今这个角色被网站接走了', W / 2, 810, 26, GREY, ob2, 'sans_med')
        if kp: cred(cv, [kp], o1 * (1 - o3))
    o2 = a * fi(x4)
    if o2 > 0.003:
        label(cv, '巴菲特 · 2019 · 报纸这门生意的一生', 480, 220, 30, GREY, o2, 'sans_bold')
        steps = (('垄断', WT('f4', '从垄断')), ('特许经营', WT('f4', '特许经营')), ('竞争', WT('f4', '到竞争')), ('完蛋', HIT['toast']))
        for i, (n, ts) in enumerate(steps):
            s_, o = pop(t, ts - 0.3, 0.5); y = 320 + i * 140
            chip(cv, n, 480, y, o * o2, RED if i == 3 else GOLD, 42)
            if i < 3:
                L = layer(); arrow(L, (480, y + 42), (480, y + 95), 4, 12); stroke_layer(cv, L, GREY, o * o2)
        s_, os_ = pop(t, HIT['sold'] - 0.8, 0.5)
        label(cv, '2020 · 31 家日报连同布法罗晚报', RX, 300, 32, BN, os_ * o2, 'sans_black')
        label(cv, '打包卖给李氏企业 · 1.4 亿美元', RX, 355, 32, BN, os_ * o2, 'sans_black')
        of = ease(lin(t, T('f5') - 0.3, T('f5') + 0.3)) * o2
        label(cv, '市场有多大 ÷ 一家至少要做多大', RX, 500, 38, WHITE, of, 'sans_black')
        strike(cv, RX, 500, 620, ease(lin(t, HIT['nodiv'] - 0.6, HIT['nodiv'])), of)
        s_, on_ = pop(t, HIT['nodiv'] - 0.4, 0.5)
        big(cv, '边界一打开，', RX, 640, 50, a=on_ * o2, grad=GOLDG, glow=0.4)
        big(cv, '这道除法就不成立了', RX, 730, 50, a=on_ * o2, grad=GOLDG, glow=0.4)
    source(cv, '伯克希尔 1991 年致股东信；雅虎财经专访（2019-04-23）；CNBC（2020-01-29）', a)


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '有效规模验证清单', W / 2, 200, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 275, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45)
        x0 = 100 + (i % 2) * 870; y0 = 330 + (i // 2) * 280
        card(cv, x0, y0, x0 + 840, y0 + 250, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x0 + 55, y0 + 60, 44, c, o, 'oswald')
        label(cv, n, x0 + 110, y0 + 60, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 28), x0 + 50, y0 + 130, 26, o, 'sans_med', WHITE, 1.35)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '一个市场，为什么只容得下几家公司？', W / 2, 220, 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '不全是因为') - 0.3, WT('z1', '不全是因为') + 0.2))
    big(cv, '不全是因为这几家有多强', W / 2, 340, 56, a=o1, color=WHITE, glow=0.2)
    big(cv, '更是因为市场就这么大', W / 2, 450, 64, a=ease(lin(t, HIT['answer'] - 0.5, HIT['answer'])), grad=GOLDG, glow=0.4)
    for i, (n, _) in enumerate(GATES):
        oo = ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2))
        chip(cv, n, W / 2 - 480 + i * 480, 600, oo, GCOL[i], 36)
    big(cv, FINAL_LINE, W / 2, 760, 66, a=ease(lin(t, WT('z2', '三关都过') - 0.3, WT('z2', '三关都过') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))


CLIPS = V.CLIPS
load_clips = V.load_clips


SC = [
    (0.0, T('o5') - 0.3, sc_lift), (T('o5') - 0.3, T('o7') - 0.3, sc_express), (T('o7') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p4') - 0.3, sc_buffalo), (T('p4') - 0.3, T('p7') - 0.3, sc_divide),
    (T('p7') - 0.3, T('a1') - 0.3, sc_quote), (T('a1') - 0.3, T('b1') - 0.3, sc_gate1), (T('b1') - 0.3, T('b3') - 0.3, sc_gate2),
    (T('b3') - 0.3, T('b6') - 0.3, sc_rail), (T('b6') - 0.3, T('c1') - 0.3, sc_screen), (T('c1') - 0.3, T('c3') - 0.3, sc_grow),
    (T('c3') - 0.3, T('g1') - 0.3, sc_airport), (T('g1') - 0.3, T('g6') - 0.3, sc_focus), (T('g6') - 0.3, T('f1') - 0.3, sc_tower),
    (T('f1') - 0.3, T('k1') - 0.3, sc_fail), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer),
    (HIT['logo'], TOTAL + 1, sc_end)]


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
