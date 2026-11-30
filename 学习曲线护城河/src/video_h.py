"""《有些东西，花钱也买不来｜学习曲线与时间压缩不经济》横版分镜（1920×1080 · 30fps）。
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
SUPH = ring_pts(36, 1400, 530, 255, rot=-80)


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


# ═══════════════════════ 引子 · 第一场：液晶屏 ═══════════════════════
LCDH_X = (960, 1820); LCDH_Y = (300, 620)


def _lcdh(P): return [(yr_x(y, *LCD_YR, *LCDH_X), LCDH_Y[1] - (LCDH_Y[1] - LCDH_Y[0]) * v) for y, v in P]


def sc_race_lcd(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.8, T('o2') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '过去二十年', W / 2, 220, 40, GREY, o1, 'sans_bold')
        big(cv, '两场用钱追的比赛', W / 2, 320, 76, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, d, ts) in enumerate((('第一场', '液晶屏', WT('o1', '两场') + 0.2), ('第二场', '芯片代工', WT('o1', '两场') + 0.6))):
            o = ease(lin(t, ts, ts + 0.4)) * o1; x = W / 2 + (-380 if i == 0 else 380)
            card(cv, x - 330, 430, x + 330, 590, (0.08, 0.08, 0.10), 0.9 * o, (KR, TS)[i], glow=0.3)
            label(cv, n, x, 470, 30, GREY, o, 'sans_bold')
            label(cv, d, x, 540, 48, WHITE, o, 'sans_black')
        ok_ = ease(lin(t, WT('o1', '追的一方') - 0.3, WT('o1', '追的一方') + 0.3)) * o1
        label(cv, '追的一方：都不缺钱，也都买得到最好的机器', W / 2, 720, 36, GOLD_HI, ok_, 'sans_bold')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    if has('boe'): pic(cv, 'boe', LX0, PY0, LX1, PY1, o2, 1.0, edge=CN, sat=0.8, gain=0.8)
    label(cv, '第一场 · 液晶屏', RX, 190, 44, WHITE, o2, 'sans_black')
    L = layer(); line(L, (LCDH_X[0], LCDH_Y[1]), (LCDH_X[1], LCDH_Y[1]), 3); stroke_layer(cv, L, GREY, 0.7 * o2)
    for yy in (1995, 2005, 2015, 2025): label(cv, str(yy), yr_x(yy, *LCD_YR, *LCDH_X), LCDH_Y[1] + 30, 24, GREY, o2, 'oswald')
    kk = ease(lin(t, WT('o2', '韩国') - 0.3, WT('o2', '三十年') + 0.6))
    kc = ease(lin(t, WT('o2', '中国大陆') - 0.2, HIT['caught'] + 0.6))
    series(cv, _lcdh(KR_PTS), kk if kc < 0.01 else 0.62 + 0.38 * kc, KR, o2)
    series(cv, _lcdh(CN_PTS), kc, CN, o2)
    label(cv, '韩国：三星、LG', 960, 250, 28, KR, o2 * kk, 'sans_black', anchor='l')
    label(cv, '中国大陆面板厂', 1830, 250, 28, CN, o2 * kc, 'sans_black', anchor='r')
    for i, (yr, s, hk) in enumerate(((2022, '三星显示停掉最后一条液晶产线', 'sdc_exit'), (2025, 'LG 显示最后一座大尺寸液晶厂卖给 TCL 华星', 'lgd_sell'))):
        s_, o = pop(t, HIT[hk] - 0.4, 0.5); y = 700 + i * 60
        label(cv, str(yr), 960, y, 34, KR, o * o2, 'oswald', anchor='l')
        label(cv, s, 1060, y, 28, WHITE, o * o2, 'sans_bold', anchor='l')
    s_, o8 = pop(t, HIT['eighty'] - 0.4, 0.5)
    card(cv, LX0, 640, LX1, 760, (0.06, 0.06, 0.08), 0.88 * o8 * o2, CN, glow=0.3)
    stat(cv, 260, 700, '≈80%', '', o8 * o2, col=CN, size=80, usize=30)
    label(cv, '全球液晶面板产能在中国大陆', 620, 700, 30, WHITE, o8 * o2, 'sans_bold')
    source(cv, '曲线为产能示意；Omdia（产能口径，2026）；三星显示（2022-06）、LG 显示与 TCL 华星公告（2025）', o2)
    if has('boe'): cred(cv, ['boe'], o2)


# ═══════════════════════ 引子 · 第二场：3 纳米 ═══════════════════════
def sc_race_chip(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    xq = ease(lin(t, WT('o5', '二零二四年') - 0.8, WT('o5', '二零二四年') - 0.3))
    kch = media(cv, t, T('o4') - 0.3, 'euv_anim', ('cleanroom',), LX0, PY0, LX1, PY1, a * fo(xq), off=12, sat=0.95, gain=1.0)
    s_, oe = pop(t, HIT['euv'] - 0.5, 0.5)
    chip(cv, '同一种机器：ASML 极紫外光刻机 · 一台一亿多欧元', (LX0 + LX1) / 2, PY1 - 50, oe * a * fo(xq), GOLD, 26)
    oq = a * fi(xq)
    if oq > 0.003:
        if has('samsung_pt'): pic(cv, 'samsung_pt', LX0, PY0, LX1, 440, oq, 1.0, edge=SS, sat=0.7, gain=0.75)
        quote_card_h(cv, '三星芯片业务负责人 全永铉 · 2024-10 · 公开致歉', ['“我们引起了外界', '对我们技术竞争力的担忧。”'], LX0, 470, LX1, oq, 40, SS)
    label(cv, '第二场 · 芯片代工 · 3 纳米', RX, 190, 44, WHITE, a, 'sans_black')
    ot = ease(lin(t, WT('o4', '六月三十日') - 0.4, WT('o4', '六月三十日') + 0.2)) * a
    X0, X1, Y = 1000, 1800, 400
    L = layer(); line(L, (X0, Y), (X1, Y), 3); stroke_layer(cv, L, GREY, 0.7 * ot)
    label(cv, '2022.01', X0, Y + 34, 24, GREY, ot, 'oswald'); label(cv, '2022.12', X1, Y + 34, 24, GREY, ot, 'oswald')
    for i, (n, frac, col, ts, yy) in enumerate((('三星 · 6 月 30 日宣布量产', 0.49, SS, WT('o4', '六月三十日'), Y - 60),
                                                  ('台积电 · 12 月 29 日', 0.99, TS, HIT['first3'] - 0.2, Y + 90))):
        o = ease(lin(t, ts - 0.2, ts + 0.3)) * ot; x = X0 + (X1 - X0) * frac
        L = layer(); circle(L, (x, Y), 12, fill=True); fill(cv, L, col, o)
        label(cv, n, min(max(x, 1130), 1680), yy, 30, col, o, 'sans_black')
    s_, of = pop(t, HIT['first3'] - 0.4, 0.5)
    label(cv, '早了半年', 1590, Y + 40, 26, SS, of * ot, 'sans_black')
    label(cv, '全球芯片代工收入份额 · 2026 年第二季度', RX, 580, 26, GREY, a * ease(lin(t, HIT['share'] - 0.4, HIT['share'])), 'sans_bold')
    for i, (n, v, txt, col, hk) in enumerate((('台积电', 72.5, '72.5%', TS, 'share'), ('三星', 5.9, '5.9%', SS, 'samsung6'))):
        o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * a; kb = ease(lin(t, HIT[hk] - 0.3, HIT[hk] + 0.9)); y = 650 + i * 80
        label(cv, n, 960, y, 34, col, o, 'sans_black', anchor='l')
        bar(cv, 1110, y, 1660, v / 80 * kb, col, o, 40)
        label(cv, txt, 1830, y, 36, col, o * kb, 'oswald', anchor='r')
    source(cv, '三星（2022-06-30）、台积电（2022-12-29）公告；集邦咨询；彭博、韩国中央日报（2024-10-08）', a)
    if oq > 0.003 and has('samsung_pt'): cred(cv, ['samsung_pt'], oq)
    else: cred(cv, [kch], a * fo(xq))


# ═══════════════════════ 引子 · 对照 ═══════════════════════
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o6') - 0.3, T('o6') + 0.3))
    label(cv, '同样是砸钱、买机器去追', W / 2, 200, 36, GREY, a, 'sans_bold')
    for i, (n, d, mk, col, ts) in enumerate((('液晶屏', '追上了', '✓', TEAL, WT('o6', '一场追上了')),
                                             ('3 纳米芯片代工', '怎么也追不上', '✗', RED, HIT['contrast']))):
        x0 = 140 + i * 860; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, x0, 280, x0 + 780, 560, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, x0 + 60, 360, 42, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, x0 + 60, 470, 50, col, o, 'sans_black', anchor='l')
        check(cv, x0 + 680, 420, mk, o, 64)
    o6 = ease(lin(t, WT('o6', '差在哪') - 0.3, WT('o6', '差在哪') + 0.2))
    big(cv, '差在哪？', W / 2, 720, 84, a=o6, grad=GOLDG, glow=0.5)


# ═══════════════════════ 片名 ═══════════════════════
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2)); yl = 560
    L = layer(); line(L, (W / 2 - 640 * k, yl), (W / 2 + 640 * k, yl), 3); stroke_layer(cv, L, GOLD, 0.7 * k, glow=1.2, add=True)
    L = layer()
    for i in range(33):
        x = W / 2 - 640 + i * 40
        if abs(x - W / 2) <= 640 * k: line(L, (x, yl), (x, yl - (16 if i % 5 == 0 else 8)), 2)
    stroke_layer(cv, L, GOLD, 0.6 * k)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '有些东西，花钱也买不来', W / 2, 420, 104, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '学习曲线与时间压缩不经济', W / 2, 660, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.12)
    label(cv, 'LEARNING CURVES & TIME COMPRESSION', W / 2, 745, 26, GOLD, o2 * 0.85, 'corm_med', track=0.2)
    label(cv, '《企业的护城河》第 07 期', W / 2, 805, 28, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════ 01 · 学习曲线：赖特 → 自由轮 ═══════════════════════
def sc_curve(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x2 = ease(lin(t, T('p2') - 0.8, T('p2') - 0.3)); x3 = ease(lin(t, T('p3') - 0.8, T('p3') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '1936 · 飞机工程师 T. P. 赖特', 470, 230, 34, GREY, o1, 'sans_bold')
        big(cv, '累计产量每翻一番', 470, 340, 62, a=o1, color=WHITE, glow=0.2)
        big(cv, '每架工时降掉一截', 470, 440, 62, a=o1 * ease(lin(t, HIT['wright'] - 0.4, HIT['wright'])), grad=GOLDG, glow=0.4)
        s_, o = pop(t, HIT['twenty'] - 0.4, 0.5)
        label(cv, '后来常用的数字：', 470, 590, 32, GREY, o * o1, 'sans_bold')
        label(cv, '每翻一番，降两成左右', 470, 650, 40, GOLD_HI, o * o1, 'sans_black')
        X0, YB, HB = 1000, 800, 520
        L = layer(); line(L, (X0 - 30, YB), (1840, YB), 3); stroke_layer(cv, L, GREY, 0.7 * o1)
        for i, n in enumerate((1, 2, 4, 8, 16, 32, 64)):
            x = X0 + 30 + i * 125; v = 0.8 ** i; ki = ease(lin(t, HIT['wright'] - 0.6 + i * 0.22, HIT['wright'] - 0.2 + i * 0.22))
            L = layer(); rect(L, x - 42, YB - HB * v * ki, x + 42, YB, r=6); fill(cv, L, mix(GOLD, WATER, i / 7), 0.9 * o1 * ki)
            label(cv, str(n), x, YB + 32, 26, GREY, o1 * ki, 'oswald')
            label(cv, '%d%%' % round(100 * v), x, YB - HB * v - 28, 24, WHITE, o1 * ki * ease(lin(t, HIT['twenty'] - 0.4, HIT['twenty'])), 'oswald')
        label(cv, '累计产量（架）', 1840, YB + 70, 26, GREY, o1, 'sans_med', anchor='r')
        label(cv, '每架工时', X0 - 30, YB - HB - 60, 26, GREY, o1, 'sans_med', anchor='l')
        source(cv, 'Wright, “Factors Affecting the Cost of Airplanes”, 1936；“约 20%”为后来的通行经验数；柱高为示意', o1)
    o2 = a * fi(x2) * fo(x3)
    if o2 > 0.003:
        kl = pick('liberty_ways', 'liberty_loc', 'liberty_launch')
        pic(cv, kl, LX0, PY0, LX1, PY1, o2, 1.0, edge=GOLD, sat=0.6, gain=0.9)
        s_, ol = pop(t, HIT['liberty'] - 0.4, 0.5)
        label(cv, '二战“自由轮”', RX, 250, 52, GOLD, ol * o2, 'serif_black')
        label(cv, '同一套图纸 · 2,700 多艘', RX, 330, 34, WHITE, ol * o2, 'sans_bold')
        label(cv, '造一艘船要多少天', RX, 450, 28, GREY, o2 * ease(lin(t, HIT['l200'] - 0.5, HIT['l200'])), 'sans_med')
        for i, (n, d, v, col, hk) in enumerate((('最早的几艘', '200 多天', 230, RED, 'l200'), ('1943 年', '40 天左右', 40, TEAL, 'l40'))):
            o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * o2; kb = ease(lin(t, HIT[hk] - 0.3, HIT[hk] + 0.8)); y = 540 + i * 110
            label(cv, n, 960, y, 32, WHITE, o, 'sans_black', anchor='l')
            bar(cv, 1170, y, 1640, v / 240 * kb, col, o, 44)
            label(cv, d, 1830, y, 32, col, o, 'sans_black', anchor='r')
        source(cv, '1941–1945 年共 2,710 艘；首批约 230 天，1943 年中位数 39 天（维基百科、史密森学会）', o2)
        cred(cv, [kl], o2)
    o3 = a * fi(x3)
    if o3 > 0.003:
        kk_ = media(cv, t, T('p3') - 0.6, 'liberty_rivet', ('liberty_keel', 'liberty_launch', 'liberty_loc'), LX0, PY0, LX1, PY1, o3, sat=0.6, gain=0.85)
        if kk_ == 'v_liberty_rivet': label(cv, '示意：今天修复中的自由轮“约翰·W·布朗号”', LX0 + 30, PY0 + 35, 24, WHITE, o3, 'sans_bold', anchor='l')
        s_, o = pop(t, HIT['curve'] - 0.4, 0.5)
        big(cv, '学习曲线', RX, 260, 96, a=o * o3, grad=GOLDG, glow=0.6)
        for i, n in enumerate(('工人更熟练', '工装更顺手', '返工更少')):
            chip(cv, n, RX - 300 + i * 300, 420, ease(lin(t, WT('p3', n) - 0.3, WT('p3', n) + 0.2)) * o3, WATER, 30)
        oo = ease(lin(t, WT('p3', '经验不是') - 0.3, WT('p3', '经验不是') + 0.3)) * o3
        label(cv, '经验不是想出来的，', RX, 580, 44, WHITE, oo, 'sans_black')
        label(cv, '是一件一件做出来的', RX, 660, 44, GOLD_HI, oo * ease(lin(t, WT('p3', '做出来的') - 0.5, WT('p3', '做出来的'))), 'sans_black')
        cred(cv, [kk_], o3)


# ═══════════════════════ 01 · 浴缸；巴菲特 ═══════════════════════
def sc_tub(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, T('p5') - 0.8, T('p5') - 0.3))
    o1 = a * fo(x5)
    if o1 > 0.003:
        label(cv, '1989 · 战略学者 迪里克斯 & 库尔', 520, 200, 32, GREY, o1, 'sans_bold')
        ot = ease(lin(t, HIT['tub'] - 0.6, HIT['tub'])) * o1
        ts_ = HIT['splash'] - 1.5; hard = ease(lin(t, ts_, ts_ + 0.8))
        lvl = 0.12 + 0.34 * ease(lin(t, HIT['tub'] - 0.5, ts_)) + 0.16 * ease(lin(t, ts_, T('p5')))
        tub(cv, 520, 560, 640, 280, lvl, ot, t, tap=0.25 + 0.75 * hard, splash=hard)
        big(cv, '优势像浴缸里的水', RX, 260, 60, a=ot, color=WHITE, glow=0.2)
        for i, (n, ts, col) in enumerate((('钱 = 水龙头', HIT['tub'] + 0.6, GREY), ('拧得越猛，溅出去的越多', HIT['splash'] - 0.3, RED))):
            label(cv, n, RX, 380 + i * 70, 34, col, ease(lin(t, ts - 0.3, ts + 0.2)) * o1, 'sans_bold')
        oi = ease(lin(t, WT('p4', '投入翻一倍') - 0.3, WT('p4', '投入翻一倍') + 0.2)) * o1
        label(cv, '投入 ×2  →  攒下的经验 远不到 ×2', RX, 540, 34, WHITE, oi, 'sans_black')
        s_, oc = pop(t, HIT['tcd'] - 0.5, 0.5)
        big(cv, '时间压缩不经济', RX, 680, 70, a=oc * o1, grad=GOLDG, glow=0.5)
        label(cv, 'TIME COMPRESSION DISECONOMIES', RX, 760, 24, GOLD, oc * o1 * 0.85, 'corm_med', track=0.15)
        source(cv, 'Dierickx & Cool, Management Science, 1989；“溅出去”是本片的形象说法', o1)
    o2 = a * fi(x5)
    if o2 > 0.003:
        pic(cv, 'buffett_2015', 0, 0, 860, H, o2, 1.0, cy=0.3, sat=0.8, gain=0.85); side_fade(cv, 860)
        rv = ease(lin(t, T('p5') + 0.8, WT('p5', '一个孩子', end=True)))
        quote_card_h(cv, '巴菲特 · 1985 年致股东信', ['不管多有才华、多努力，', '有些事就是需要时间：', '你没法让九个女人同时怀孕，', '一个月就生出一个孩子。'],
                     920, 220, 1830, o2, 44, GOLD, reveal=rv)
        source(cv, '伯克希尔 1985 年致股东信（原语境：对大都会收购 ABC 要有耐心）', o2)
        cred(cv, ['buffett_2015'], o2)


# ═══════════════════════ 01 · 公式 → 三星 → 三关 ═══════════════════════
def sc_formula(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p6') - 0.3, T('p6') + 0.4))
    x8 = ease(lin(t, T('p8') - 0.8, T('p8') - 0.3))
    o1 = a * fo(x8)
    if o1 > 0.003:
        label(cv, '这一期的第一性原理', W / 2, 190, 32, GREY, o1, 'sans_bold')
        big(cv, '对手要追上你，要补两样', W / 2, 270, 56, a=o1, color=WHITE, glow=0.2)
        only = ease(lin(t, HIT['only'] - 0.4, HIT['only'] + 0.2))
        for i, (n, d, col, hk) in enumerate((('钱买得到的', '机器 · 厂房 · 技术授权', TEAL, 'buy'), ('只能一年一年攒的', '经验', GOLD, 'earn'))):
            s_, o = pop(t, HIT[hk] - 0.4, 0.5); x0 = 120 + i * 880; dimk = 1 - 0.55 * only if i == 0 else 1.0
            card(cv, x0, 340, x0 + 800, 540, mix(col, INK, 0.86), 0.92 * o * o1 * dimk, col, glow=0.3 + 0.6 * only * i)
            label(cv, n, x0 + 50, 405, 44, col, o * o1 * dimk, 'sans_black', anchor='l')
            label(cv, d, x0 + 50, 480, 34, WHITE, o * o1 * dimk, 'sans_bold', anchor='l')
            if i == 1: tub(cv, x0 + 640, 445, 170, 90, 0.55, o * o1, t, edge=GOLD)
        label(cv, '+', W / 2, 440, 56, WHITE, o1 * ease(lin(t, HIT['earn'] - 0.4, HIT['earn'])), 'sans_black')
        label(cv, '时间能不能成为护城河，只看这一项', 1400, 600, 32, GOLD_HI, only * o1, 'sans_black')
        o7 = ease(lin(t, T('p7') - 0.3, T('p7') + 0.2)) * o1
        if o7 > 0.003:
            label(cv, '三星', 140, 720, 38, SS, o7, 'sans_black', anchor='l')
            bar(cv, 300, 720, 900, 1.0, TEAL, o7, 40); label(cv, '买得到的：补齐了', 600, 780, 26, TEAL, o7, 'sans_bold')
            kg = ease(lin(t, HIT['samsung_gap'] - 0.4, HIT['samsung_gap'] + 0.3))
            bar(cv, 1000, 720, 1780, 0.35, GOLD, o7, 40)
            L = layer(); rect(L, 1000 + 780 * 0.35 + 6, 700, 1780, 740, fill=False, w=3, r=20); stroke_layer(cv, L, RED, o7 * kg, glow=0.6)
            label(cv, '只能攒的：差距全在这里', 1390, 780, 26, RED, o7 * kg, 'sans_bold')
        source(cv, '“买得到的 + 只能攒的”与三关为本片的归纳；依据 Dierickx & Cool（1989）、Helmer《7 Powers》', o1)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    s_, oh = pop(t, HIT['not_history'] - 0.5, 0.5)
    big(cv, '历史悠久 ≠ 时间壁垒', W / 2, 220, 72, a=oh * o2, grad=GOLDG, glow=0.5)
    label(cv, '你做了很久，不代表对手也要熬很久', W / 2, 315, 34, WHITE, oh * o2, 'sans_bold')
    label(cv, '时间成为护城河，要过三关', W / 2, 410, 36, WHITE, o2 * ease(lin(t, WT('p8', '三关') - 0.3, WT('p8', '三关') + 0.2)), 'sans_black')
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.3, 0.5); x = W / 2 - 600 + i * 600; c = GCOL[i]
        card(cv, x - 270, 490, x + 270, 760, mix(c, INK, 0.85), 0.92 * o * o2, c, glow=0.5)
        label(cv, '①②③'[i], x, 560, 56, c, o * o2, 'sans_black')
        label(cv, n, x, 640, 46, c, o * o2, 'sans_black')
        label(cv, d, x, 710, 26, WHITE, o * o2, 'sans_med')


# ═══════════════════════ 02 · 第一关 ═══════════════════════
def sc_gate1(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav_h(cv, 0, a)
    x3 = ease(lin(t, T('a3') - 0.8, T('a3') - 0.3)); x4 = ease(lin(t, T('a4') - 0.8, T('a4') - 0.3)); x5 = ease(lin(t, T('a5') - 0.8, T('a5') - 0.3))
    o1 = a * fo(x3)
    if o1 > 0.003:
        s_, oy = pop(t, HIT['yield'] - 0.4, 0.5)
        big(cv, '良率', 360, 330, 80, a=oy * o1, grad=GOLDG, glow=0.4)
        label(cv, '一片晶圆上做出来的芯片，', 360, 430, 30, WHITE, oy * o1, 'sans_bold')
        label(cv, '能用的占多少', 360, 480, 30, WHITE, oy * o1, 'sans_bold')
        o2 = ease(lin(t, T('a2') - 0.3, T('a2') + 0.3)) * o1
        label(cv, '几百上千道工序、前后几个月', 360, 580, 28, GREY, o2, 'sans_med')
        label(cv, '哪一道差一点，整颗都可能报废', 360, 630, 28, GREY, o2, 'sans_med')
        two = ease(lin(t, WT('a2', '同样一片晶圆') - 0.4, WT('a2', '同样一片晶圆') + 0.3))
        for i, (yl, n, col) in enumerate(((0.9, '良率 90%', TEAL), (0.45, '良率 45%', RED))):
            if i == 1 and two < 0.01: continue
            cx = 1300 + (-240 if i == 0 else 240) * two; oo = o1 if i == 0 else o1 * two
            wafer(cv, cx, 450, 200, yl, oo, ease(lin(t, T('a1') + 0.5 + i * 0.6, T('a2') + 1.5 + i * 0.6)), seed=3 + i, good=GOLD)
            label(cv, n, cx, 690, 32, col, oo * two if i == 0 else oo, 'sans_black')
        s_, od = pop(t, HIT['double'] - 0.5, 0.5)
        label(cv, '每颗好芯片的成本', 360, 740, 28, GREY, od * o1, 'sans_bold')
        for i, (n, v, col) in enumerate((('×1', 0.45, TEAL), ('×2', 0.9, RED))):
            x = 1060 + i * 480
            bar(cv, x - 170, 780, x + 170, v, col, od * o1, 34)
            label(cv, n, x + 220, 780, 34, col, od * o1, 'oswald')
        source(cv, '示意：每颗好芯片成本 = 晶圆成本 ÷ 好芯片数（晶圆成本相同）；工序数为行业通行量级', o1)
    o3 = a * fi(x3) * fo(x4)
    if o3 > 0.003:
        ktf = media(cv, t, T('a3') - 0.3, 'euv_anim', ('tsmc_fab',), LX0, 260, LX1, 800, o3, off=79, sat=0.9, gain=0.95)
        s_, oq = pop(t, HIT['qualcomm'] - 0.5, 0.5)
        chip(cv, '2022 · 高通一款旗舰芯片：三星 → 台积电', RX, 300, oq * o3, GOLD, 30)
        label(cv, '据当时多家媒体报道：主要原因是良率', RX, 370, 28, GREY, oq * o3, 'sans_med')
        s_, og = pop(t, HIT['gm'] - 0.5, 0.5)
        stat(cv, RX, 510, '59.9%', '', og * o3, col=GOLD, size=130, usize=40, grad=GOLDG)
        label(cv, '台积电 2025 年毛利率：每卖 100 元，毛利将近 60 元', RX, 620, 30, WHITE, og * o3, 'sans_bold')
        oc = ease(lin(t, WT('a3', '客户肯为') - 0.3, WT('a3', '客户肯为') + 0.2)) * o3
        label(cv, '客户肯为这份经验付钱', RX, 730, 44, GOLD_HI, oc, 'sans_black')
        source(cv, 'GSMArena、PhoneArena（2022，据报道）；台积电 2025 年全年业绩（2026-01-15）', o3)
        cred(cv, [ktf], o3)
    o4 = a * fi(x4) * fo(x5)
    if o4 > 0.003:
        kc_ = pick('chang')
        if kc_: pic(cv, kc_, LX0, 260, 500, 800, o4, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.9)
        else:
            card(cv, LX0, 260, 500, 800, (0.10, 0.09, 0.08), 0.92 * o4, GOLD, glow=0.3)
            big(cv, '张', 295, 500, 170, a=o4, grad=GOLDG, glow=0.4, fname='serif_black')
            label(cv, 'Morris Chang', 295, 680, 28, GOLD, o4, 'corm_med')
        label(cv, '张忠谋', 560, 300, 50, GOLD, o4, 'serif_black', anchor='l')
        label(cv, '台积电创始人 · 1958 年进德州仪器', 560, 370, 30, WHITE, o4, 'sans_bold', anchor='l')
        label(cv, '晶体管生产线的良率', 560, 450, 28, WHITE, o4 * ease(lin(t, WT('a4', '良率几乎为零') - 0.3, WT('a4', '良率几乎为零'))), 'sans_med', anchor='l')
        ky = ease(lin(t, WT('a4', '良率几乎为零'), HIT['yield30'] + 0.3))
        bar(cv, 560, 510, 1000, 0.28 * ky / 0.3 * 0.9, GOLD, o4, 36)
        label(cv, '%d%%' % round(27.5 * ky) if ky < 0.99 else '25–30%', 1010, 510, 34, GOLD, o4 * ky, 'oswald', anchor='l')
        op = ease(lin(t, HIT['pricing'] - 0.4, HIT['pricing'] + 0.3)) * o4
        if op > 0.003:
            label(cv, '把学习曲线用到了定价上', 1450, 300, 36, WHITE, op, 'sans_black')
            CX0, CX1, CY0, CY1 = 1180, 1800, 380, 720
            L = layer(); arrow(L, (CX0, CY1), (CX1 + 20, CY1), 3, 14); arrow(L, (CX0, CY1), (CX0, CY0 - 10), 3, 14); stroke_layer(cv, L, GREY, 0.8 * op)
            label(cv, '累计产量', CX1, CY1 + 34, 24, GREY, op, 'sans_med', anchor='r')
            curve(cv, CX0 + 10, CY0 + 10, CX1, CY1 - 10, lambda u: 0.95 * (1 - u) ** 2.2 + 0.08, ease(lin(t, HIT['pricing'], HIT['pricing'] + 1.6)), RED, op)
            ol = ease(lin(t, WT('a4', '低价') - 0.3, WT('a4', '低价') + 0.2))
            L = layer(); line(L, (CX0 + 10, CY1 - 150), (CX1, CY1 - 150), 4); stroke_layer(cv, L, GOLD, op * ol, glow=0.6)
            label(cv, '成本', CX0 + 40, CY0 + 20, 26, RED, op, 'sans_bold', anchor='l')
            label(cv, '报价：按量产以后的成本', CX1, CY1 - 190, 26, GOLD, op * ol, 'sans_bold', anchor='r')
        source(cv, '张忠谋口述史（计算机历史博物馆，2007）；“按未来成本曲线定价”（斯坦福工程学院人物介绍）', o4)
        if kc_: cred(cv, [kc_], o4)
    o5 = a * fi(x5)
    if o5 > 0.003:
        label(cv, '反面：开头的液晶屏', 520, 270, 40, CN, o5, 'sans_black')
        ob = ease(lin(t, WT('a5', '写进了设备') - 0.4, WT('a5', '写进了设备') + 0.3)) * o5
        card(cv, 380, 330, 660, 450, (0.12, 0.13, 0.16), 0.95 * ob, GREY, r=10)
        label(cv, '设备 + 材料', 520, 390, 32, WHITE, ob, 'sans_black')
        kf = ease(lin(t, HIT['equip'] - 0.6, T('a6') + 1.2))
        for i in range(3):
            cx = 230 + i * 290
            L = layer(); line(L, (520, 450), (cx, 520), 4); stroke_layer(cv, L, WATER, 0.6 * ob * kf, glow=0.5)
            tub(cv, cx, 610, 220, 120, 0.12 + 0.68 * kf, ob, t, edge=WHITE)
        label(cv, '新面板厂', 520, 730, 28, GREY, ob, 'sans_bold')
        oq = ease(lin(t, WT('a5', '研究液晶产业') - 0.3, WT('a5', '研究液晶产业') + 0.3)) * o5
        quote_block(cv, ['开新厂所需的关键经验，', '相当一部分装在设备和材料里'], RX, 300, 36, oq, 'serif_semi', WHITE, 1.4, anchor='c')
        s_, os_ = pop(t, HIT['sdc_share'] - 1.2, 0.5)
        label(cv, '三星的液晶电视面板份额', RX, 470, 28, GREY, os_ * o5, 'sans_bold')
        kd = ease(lin(t, HIT['sdc_share'] - 1.0, HIT['sdc_share'] + 0.2))
        for i, (yr, v) in enumerate(((2014, 22.0), (2022, 2.0))):
            y = 530 + i * 64; oo = os_ * o5 * (1 if i == 0 else kd)
            label(cv, str(yr), 960, y, 30, GREY, oo, 'oswald', anchor='l')
            bar(cv, 1080, y, 1700, v / 25, KR, oo, 30)
            label(cv, '%d%%' % v, 1830, y, 30, KR, oo, 'oswald', anchor='r')
        on = ease(lin(t, HIT['no_money'] - 0.6, HIT['no_money'])) * o5
        label(cv, '做了三十年，经验拉不开差距，', RX, 720, 34, GOLD_HI, on, 'sans_black')
        label(cv, '就换不来钱', RX, 775, 34, GOLD_HI, on, 'sans_black')
        source(cv, 'RIETI 讨论稿 07-E-029（2007）；韩国中央日报（2022-06）', o5)


# ═══════════════════════ 03 · 第二关 ═══════════════════════
def sc_gate2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    x4 = ease(lin(t, T('b4') - 0.8, T('b4') - 0.3)); x6 = ease(lin(t, T('b6') - 0.8, T('b6') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        ob = ease(lin(t, T('b2') - 0.3, T('b2') + 0.4)) * o1
        s_, o20 = pop(t, HIT['twenty_y'] - 0.5, 0.5)
        label(cv, 'ASML 极紫外光刻机', 480, 290, 48, GOLD, ob, 'sans_black')
        label(cv, '1997 欧洲开始产业化研究', 480, 380, 30, WHITE, o20 * ob, 'sans_bold')
        label(cv, '2019 进入芯片厂大规模量产', 480, 430, 30, WHITE, o20 * ob, 'sans_bold')
        stat(cv, 480, 540, '20', '年', o20 * ob, col=GOLD, size=110, usize=50, grad=GOLDG)
        card(cv, 1250, 460, 1550, 600, (0.10, 0.10, 0.12), 0.95 * ob, GOLD, glow=0.5)
        label(cv, 'ASML', 1400, 505, 44, GOLD, ob, 'oswald'); label(cv, '极紫外光刻机', 1400, 560, 28, WHITE, ob, 'sans_black')
        kn = ease(lin(t, WT('b2', '几百家') - 0.4, WT('b2', '几百家') + 1.4))
        L = layer(); Ld = layer()
        for i, p in enumerate(SUPH):
            if i / len(SUPH) > kn: break
            dx, dy = p[0] - 1400, p[1] - 530; d = math.hypot(dx, dy)
            line(L, (1400 + dx * 0.62, 530 + dy * 0.62), (p[0] - dx * 18 / d, p[1] - dy * 18 / d), 2)
            circle(Ld, p, 9, fill=True)
        stroke_layer(cv, L, WATER, 0.45 * ob, glow=0.3); fill(cv, Ld, WATER, 0.9 * ob)
        oz = ease(lin(t, HIT['zeiss'] - 0.4, HIT['zeiss'] + 0.2)) * ob
        chip(cv, '蔡司：反射镜', 1700, 820, oz, GOLD, 26)
        label(cv, '约 790 家产品供应商', 480, 650, 30, WATER, ob * kn, 'sans_bold')
        s_, oc = pop(t, HIT['cant_strip'] - 0.6, 0.5)
        big(cv, '拆开机器，也拆不出那 20 年', W / 2, 850, 52, a=oc * o1, grad=GOLDG, glow=0.4)
        source(cv, 'ASML 2019 年年报（“20 年的研发历程”，约 790 家产品相关供应商）', o1)
    o2 = a * fi(x4) * fo(x6)
    if o2 > 0.003:
        k_az = pick('tsmc_az', 'tsmc_12b')
        pic(cv, k_az, LX0, 260, LX1, 800, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        label(cv, '台积电 · 美国亚利桑那', RX, 280, 36, WHITE, o2, 'sans_black')
        for i, (n, key) in enumerate((('缺有经验的技术工人', '缺有经验'), ('投产推迟', '投产推迟了'), ('从中国台湾派人去带', '派人过去带'))):
            chip(cv, n, RX - 330 + i * 330, 370, ease(lin(t, WT('b4', key) - 0.3, WT('b4', key) + 0.2)) * o2, (0.98, 0.78, 0.35), 26)
        s_, ol = pop(t, HIT['local'] - 0.6, 0.5)
        label(cv, '张忠谋 · 2023 · 麻省理工学院', RX, 520, 30, GREY, ol * o2, 'sans_bold')
        big(cv, '“学习是本地的。”', RX, 630, 76, a=ol * o2, grad=GOLDG, glow=0.5)
        label(cv, 'Learning is local.', RX, 720, 28, GOLD, ol * o2 * 0.85, 'corm_med')
        source(cv, '台积电 2023-07 法说会；MIT News（2023-10）；2024 年底投产，公司称良率与台湾地区工厂相当', o2)
        cred(cv, [k_az], o2)
    o3 = a * fi(x6)
    if o3 > 0.003:
        label(cv, '反过来：经验要是只在几个人身上', W / 2, 252, 38, CN, o3, 'sans_black')
        osk = ease(lin(t, WT('b6', '肖克利') - 0.3, WT('b6', '肖克利') + 0.3)) * o3
        sold = ease(lin(t, HIT['sold60'] - 0.4, HIT['sold60'] + 0.3))
        ksh = pick('shockley', 'shockley_bldg')
        if ksh: pic(cv, ksh, 140, 340, 620, 640, osk * (1 - 0.6 * sold), 1.0, edge=GREY, sat=0.5, gain=0.8)
        else: card(cv, 140, 340, 620, 640, (0.10, 0.10, 0.12), 0.92 * osk * (1 - 0.6 * sold), GREY, r=12)
        label(cv, '肖克利半导体 · 1956', 380, 690, 32, WHITE, osk * (1 - 0.5 * sold), 'sans_black')
        oe = ease(lin(t, HIT['eight'] - 0.5, HIT['eight'] + 0.2)) * o3
        kmove = ease(lin(t, HIT['eight'] - 0.3, HIT['fairchild'] + 0.3))
        L = layer()
        for i in range(8):
            x = 380 + (1080 - 380) * kmove + (i % 4 - 1.5) * 46; y = 490 + (i // 4 - 0.5) * 52
            circle(L, (x, y), 16, fill=True)
        fill(cv, L, GOLD_HI, oe)
        label(cv, '八位年轻科学家 · 1957', 730, 315, 28, GOLD, oe, 'sans_bold')
        of = ease(lin(t, HIT['fairchild'] - 0.4, HIT['fairchild'] + 0.3)) * o3
        if has('fairchild'): pic(cv, 'fairchild', 840, 340, 1320, 640, of, 1.0, edge=GOLD, sat=0.6, gain=0.85)
        else: card(cv, 840, 340, 1320, 640, mix(GOLD, INK, 0.85), 0.92 * of, GOLD, r=12, glow=0.5)
        label(cv, '仙童半导体 · 1957', 1080, 690, 32, GOLD, of, 'sans_black')
        os6 = ease(lin(t, HIT['sold60'] - 0.4, HIT['sold60'] + 0.3)) * o3
        chip(cv, '1960 · 亏本卖掉', 380, 760, os6, RED, 28)
        for i, (n, yr) in enumerate((('英特尔', '1968'), ('AMD', '1969'))):
            oo = ease(lin(t, HIT['intel_amd'] - 0.8 + i * 0.3, HIT['intel_amd'] - 0.3 + i * 0.3)) * o3; y = 420 + i * 150
            L = layer(); line(L, (1330, 490), (1450, y), 3); stroke_layer(cv, L, GOLD, 0.7 * oo)
            chip(cv, '%s %s' % (n, yr), 1600, y, oo, GOLD, 30)
        s_, okb = pop(t, HIT['bucket'] - 0.5, 0.5)
        label(cv, '人一走，水就被拎走了一大桶', 1600, 760, 32, GOLD_HI, okb * o3, 'sans_black')
        ot = ease(lin(t, WT('b7', '真正带不走') - 0.3, WT('b7', '真正带不走') + 0.2)) * o3
        label(cv, '真正带不走的：散在整个组织、整条供应链里的经验', W / 2, 850, 34, WHITE, ot, 'sans_bold')
        source(cv, '计算机历史博物馆、PBS、大英百科：1957 年“八人”离职创立仙童；肖克利公司从未盈利，1960 年出售', o3)
        cred(cv, [k for k in (ksh, 'fairchild') if k and has(k)], o3)


# ═══════════════════════ 04 · 第三关 ═══════════════════════
def sc_gate3(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav_h(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.8, T('c4') - 0.3)); x5 = ease(lin(t, T('c5') - 0.8, T('c5') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        oc = ease(lin(t, T('c2') - 0.3, T('c2') + 0.4)) * o1
        kcf = pick('cfm56', 'cfm56_museum')
        xs = ease(lin(t, HIT['forty'] - 1.2, HIT['forty'] - 0.4)) if vid('engine_test') else 1.0
        if xs < 0.999:
            vpanel(cv, CLIPS['engine_test'], t, T('c2') - 20, LX0, 260, LX1, 680, oc * (1 - xs), 1.0, 1.05, 25, edge=GOLD, sat=0.8, gain=0.95)
            label(cv, '示意：喷气发动机试车', LX0 + 30, 300, 24, WHITE, oc * (1 - xs), 'sans_bold', anchor='l')
        if xs > 0.001: pic(cv, kcf, LX0, 260, LX1, 680, oc * xs, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        if xs < 0.5: kcf = 'v_engine_test'
        label(cv, 'CFM56 · 航空史上卖得最多的客机发动机', (LX0 + LX1) / 2, 730, 28, WHITE, oc, 'sans_black')
        label(cv, '通用电气 × 赛峰（当年的斯奈克玛）', (LX0 + LX1) / 2, 775, 24, GREY, oc, 'sans_med')
        X0, X1, Y = 960, 1830, 480; YR = (1974, 2026)
        L = layer(); line(L, (X0, Y), (X1, Y), 3); stroke_layer(cv, L, GREY, 0.6 * oc)
        for yy, hk in ((1974, 'cfm74'), (1979, 'twoweeks'), (1982, 'cfm82'), (2026, 'forty')):
            oo = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * oc; x = yr_x(yy, *YR, X0, X1)
            L = layer(); circle(L, (x, Y), 10, fill=True); fill(cv, L, WHITE, oo)
            if yy in (1974, 2026): label(cv, str(yy), x, Y + 40, 24, GREY, oo, 'oswald')
        kr = ease(lin(t, HIT['noorder'] - 0.6, HIT['noorder'] + 0.6))
        x74 = yr_x(1974, *YR, X0, X1)
        L = layer(); rect(L, x74, Y - 14, x74 + (yr_x(1979.2, *YR, X0, X1) - x74) * kr, Y + 14, r=6); fill(cv, L, RED, 0.9 * oc)
        label(cv, '五年多 · 一张订单都没有', 960, 400, 30, RED, oc * kr, 'sans_bold', anchor='l')
        ow = ease(lin(t, HIT['twoweeks'] - 0.4, HIT['twoweeks'] + 0.2)) * oc
        label(cv, '1979 · 离散伙只差两个星期', 960, 590, 28, (0.98, 0.78, 0.35), ow, 'sans_bold', anchor='l')
        o82 = ease(lin(t, HIT['cfm82'] - 0.4, HIT['cfm82'] + 0.2)) * oc
        label(cv, '1982 · 第一次载客飞行', 960, 640, 28, TEAL, o82, 'sans_bold', anchor='l')
        x82 = yr_x(1982, *YR, X0, X1); kg = ease(lin(t, HIT['cfm82'], HIT['forty'] + 0.8))
        L = layer(); rect(L, x82, Y - 14, x82 + (X1 - x82) * kg, Y + 14, r=6); fill(cv, L, GOLD, 0.9 * oc)
        s_, of = pop(t, HIT['forty'] - 0.4, 0.5)
        label(cv, '+ 接班的 LEAP：四十多年的飞行经验', 1830, 400, 28, GOLD, of * oc, 'sans_bold', anchor='r')
        ok_ = ease(lin(t, WT('c3', '后来者') - 0.3, WT('c3', '后来者') + 0.2)) * oc
        label(cv, '后来者再有钱，也很难把这些年头压缩掉', RX, 760, 32, GOLD_HI, ok_, 'sans_black')
        source(cv, '通用电气 2012 年新闻稿；CFM 官网；赛峰', oc)
        cred(cv, [kcf], oc)
    o2 = a * fi(x4) * fo(x5)
    if o2 > 0.003:
        kmr = pick('mrj', 'mrj_hangar')
        pic(cv, kmr, LX0, 260, LX1, 680, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        label(cv, '三菱重工 · 支线客机 · 2008 年开始研制', (LX0 + LX1) / 2, 730, 28, WHITE, o2, 'sans_black')
        ks = ease(lin(t, HIT['six'] - 1.6, HIT['six'] + 0.2))
        label(cv, '首架交付', 960, 300, 28, GREY, o2 * ks, 'sans_bold', anchor='l')
        for i in range(6):
            oo = ease(lin(t, HIT['six'] - 1.6 + i * 0.25, HIT['six'] - 1.4 + i * 0.25)) * o2
            x = 1135 + i * 95
            L = layer(); rect(L, x - 36, 270, x + 36, 330, fill=False, w=3, r=8); stroke_layer(cv, L, GREY, oo)
            L = layer(); line(L, (x - 22, 278), (x + 22, 322), 4); line(L, (x + 22, 278), (x - 22, 322), 4); stroke_layer(cv, L, RED, oo, glow=0.4)
        label(cv, '推迟 ×6', 1830, 300, 30, RED, o2 * ease(lin(t, HIT['six'] - 0.3, HIT['six'])), 'sans_black', anchor='r')
        s_, otr = pop(t, HIT['trillion'] - 0.5, 0.5)
        stat(cv, RX, 450, '≈1', '万亿日元', otr * o2, col=RED, size=110, usize=50, grad=REDG)
        label(cv, '2023 年宣布放弃 · 日本媒体估计的累计投入', RX, 540, 28, WHITE, otr * o2, 'sans_bold')
        ol = ease(lin(t, HIT['lesson'] - 1.0, HIT['lesson'] - 0.3)) * o2
        card(cv, 960, 620, 1830, 760, (0.08, 0.08, 0.10), 0.92 * ol, GOLD, glow=0.3)
        label(cv, '三菱总结的第一条教训', 1000, 660, 24, GOLD, ol, 'sans_bold', anchor='l')
        label(cv, '对复杂的适航取证流程理解不足', 1000, 715, 36, WHITE, ol, 'sans_black', anchor='l')
        source(cv, '三菱重工 2023-02-07 说明会；Aviation Week；ニュースイッチ、J-CAST（“约 1 万亿日元”为媒体估计）', o2)
        cred(cv, [kmr], o2)
    o3 = a * fi(x5)
    if o3 > 0.003:
        label(cv, '反面：领先者停下了脚步', 480, 290, 42, CN, o3, 'sans_black')
        oc6 = ease(lin(t, T('c6') - 0.3, T('c6') + 0.3)) * o3
        label(cv, '台积电自己，当年也是追赶者', 480, 400, 32, WHITE, oc6, 'sans_bold')
        s_, ocu = pop(t, HIT['catchup'] - 0.5, 0.5)
        big(cv, '领先者一停，', 480, 520, 56, a=ocu * o3, grad=GOLDG, glow=0.5)
        big(cv, '追赶者就追上来', 480, 600, 56, a=ocu * o3, grad=GOLDG, glow=0.5)
        ow = ease(lin(t, WT('c6', '时间壁垒') - 0.3, WT('c6', '时间壁垒') + 0.2)) * o3
        label(cv, '时间壁垒要守住，领先的人要一直往前走', 480, 720, 28, GOLD_HI, ow, 'sans_bold')
        X0, X1, Y0, Y1 = 980, 1800, 280, 740; YR = (2014, 2020.5)
        L = layer(); arrow(L, (X0, Y1), (X1 + 20, Y1), 3, 14); stroke_layer(cv, L, GREY, 0.8 * o3)
        for yy in range(2014, 2021): label(cv, str(yy), yr_x(yy, *YR, X0, X1), Y1 + 32, 24, GREY, o3, 'oswald')
        label(cv, '工艺越先进 ↑', X0, Y0 - 30, 26, GREY, o3, 'sans_med', anchor='l')
        lev = lambda g: Y1 - 60 - (Y1 - Y0 - 80) * g
        intel = [(2014, 0.25), (2019, 0.25), (2019, 0.62), (2020.5, 0.62)]
        tsmc = [(2015, 0.12), (2017, 0.42), (2018.3, 0.62), (2020.3, 0.88)]
        ki = ease(lin(t, T('c5') - 0.2, HIT['intel10'] + 1.6)); kt = ease(lin(t, WT('c5', '台积电') - 0.4, HIT['tsmc7'] + 0.8))
        series(cv, [(yr_x(y, *YR, X0, X1), lev(g)) for y, g in intel], ki, KR, o3, w=7)
        series(cv, [(yr_x(y, *YR, X0, X1), lev(g)) for y, g in tsmc], kt, TS, o3, w=7)
        label(cv, '英特尔', X0 + 20, lev(0.25) - 40, 30, KR, o3 * ki, 'sans_black', anchor='l')
        label(cv, '10 纳米：计划 2016 → 实际 2019', yr_x(2017.8, *YR, X0, X1), lev(0.25) + 44, 26, KR, o3 * ease(lin(t, HIT['intel10'] - 0.4, HIT['intel10'] + 0.2)), 'sans_bold')
        label(cv, '台积电 7 纳米 · 2018', yr_x(2018.3, *YR, X0, X1) - 20, lev(0.62) - 50, 28, TS, o3 * ease(lin(t, HIT['tsmc7'] - 0.4, HIT['tsmc7'] + 0.2)), 'sans_black', anchor='r')
        source(cv, '英特尔 2018-04 财报会；台积电年报；英特尔 10 纳米与台积电 7 纳米晶体管密度相近，通常视为同一代；图为示意', o3)


# ═══════════════════════ 05 · 中国考题 ═══════════════════════
def sc_china(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    x5 = ease(lin(t, T('g5') - 0.8, T('g5') - 0.3))
    label(cv, '带着三关，看两家中国公司', W / 2, 170, 30, GREY, a, 'sans_bold')
    o1 = a * fo(x5)
    if o1 > 0.003:
        oc = ease(lin(t, HIT['catl'] - 0.4, HIT['catl'] + 0.3)) * o1
        kct = media(cv, t, T('g2') - 0.6, 'battery', ('catl',), LX0, 220, LX1, 520, oc, sat=0.8, gain=0.85)
        big(cv, '宁德时代', (LX0 + LX1) / 2, 590 if has('catl') else 300, 60, a=oc, grad=GOLDG, glow=0.4)
        for i, (k_, v, hk) in enumerate((('毛利率', ('26', '%'), 'catl_gm'), ('净利润', ('722', '亿元'), 'catl_gm'), ('全球装车份额', ('39.2', '%'), 'forty_pct'))):
            s_, o = pop(t, HIT[hk] - 0.4 + (0.6 if i == 1 else 0), 0.5)
            kv(cv, k_, v, 730, o * o1, col=GOLD, vsize=50, x=200 + i * 270)
        X0, X1, Y0, Y1 = 1000, 1820, 260, 480
        ob = ease(lin(t, WT('g2', '锂电池') - 0.3, WT('g2', '锂电池') + 0.3)) * o1
        L = layer(); arrow(L, (X0, Y1), (X1 + 20, Y1), 3, 14); stroke_layer(cv, L, GREY, 0.8 * ob)
        label(cv, '2010', X0, Y1 + 30, 22, GREY, ob, 'oswald'); label(cv, '2025', X1, Y1 + 30, 22, GREY, ob, 'oswald')
        label(cv, '全球锂电池包均价（美元/千瓦时，不变价）', X0, Y0 - 30, 22, GREY, ob, 'sans_med', anchor='l')
        P = [(2010, 1474), (2012, 940), (2014, 690), (2016, 420), (2018, 240), (2020, 180), (2022, 175), (2024, 117), (2025, 108)]
        series(cv, [(yr_x(y, 2010, 2025, X0, X1), Y1 - (Y1 - Y0) * v / 1500) for y, v in P], ease(lin(t, WT('g2', '据彭博') - 0.2, HIT['b93'] + 0.3)), WATER, ob)
        label(cv, '1,474', X0 - 12, Y0 + 14, 24, WATER, ob, 'oswald', anchor='r')
        s_, o93 = pop(t, HIT['b93'] - 0.4, 0.5)
        label(cv, '108', X1, Y1 - 46, 26, WATER, o93 * o1, 'oswald', anchor='r')
        chip(cv, '−93%', 1600, 330, o93 * o1, WATER, 38)
        rows = (('经验真值钱', '✓', '从利润看，做到了', WT('g3', '第一关')),
                ('经验带不走', '?', '产线设备大多买得到', HIT['catl_q']),
                ('对手追不上', '?', '固态等新路线可能重新起跑', WT('g4', '第三关')))
        scorecard_h(cv, t, 960, 560, rows, o1 * ease(lin(t, WT('g3', '第一关') - 0.4, WT('g3', '第一关'))), w=870, mx=300)
        source(cv, '彭博新能源财经（2025-12）；宁德时代 2025 年年报；SNE Research（2026-02）', o1)
        if kct: cred(cv, [kct], oc)
    o2 = a * fi(x5)
    if o2 > 0.003:
        kj = pick('jiao', 'jiao2', 'jiao3')
        if kj: pic(cv, kj, LX0, 220, LX1, 560, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        big(cv, '泸州老窖', (LX0 + LX1) / 2, 620 if kj else 300, 60, a=o2, grad=GOLDG, glow=0.4)
        oy = ease(lin(t, HIT['y450'] - 0.6, HIT['y450'] + 0.3)) * o2
        X0, X1, yy0 = 140, 810, 720
        L = layer(); line(L, (X0, yy0), (X0 + (X1 - X0) * oy, yy0), 6); stroke_layer(cv, L, GOLD, o2, glow=0.6)
        label(cv, '1573', X0, yy0 + 36, 26, GOLD, o2, 'oswald'); label(cv, '今天 · 450 多年', X1, yy0 + 36, 26, GOLD, oy, 'sans_bold', anchor='r')
        o96 = ease(lin(t, WT('g5', '一九九六年') - 0.3, WT('g5', '一九九六年') + 0.2)) * o2
        chip(cv, '1996 · 全国重点文物保护单位', RX, 230, o96, GOLD, 28)
        label(cv, '一口窖池连续用了 450 多年（据公司介绍）', RX, 300, 28, WHITE, oy, 'sans_bold')
        rows = (('经验真值钱', '✓', '毛利率 86.6%（也有品牌的功劳）', HIT['jgm']),
                ('经验带不走', '✓', '窖池搬不走', WT('g6', '窖池也搬不走')),
                ('对手追不上', '✓', '造不出四百多年的老窖', HIT['cant_buy']))
        so = ease(lin(t, HIT['cant_buy'] - 0.5, HIT['cant_buy'])) * o2 * (1 - ease(lin(t, T('g7') - 0.6, T('g7') - 0.1)))
        scorecard_h(cv, t, 960, 360, rows, so, w=870, mx=290)
        og = ease(lin(t, T('g7') - 0.3, T('g7') + 0.2)) * o2
        if og > 0.003:
            label(cv, '可同一年，白酒行业调整', RX, 400, 32, WHITE, og, 'sans_bold')
            kd = ease(lin(t, HIT['jdown'] - 1.0, HIT['jdown'] + 0.2))
            for i, (yr, v, col) in enumerate(((2024, 311.96, GREY), (2025, 257.31, RED))):
                y = 480 + i * 66; oo = og * (1 if i == 0 else kd)
                label(cv, str(yr), 960, y, 30, GREY, oo, 'oswald', anchor='l')
                bar(cv, 1070, y, 1650, v / 330, col, oo, 32)
                label(cv, '%.0f 亿' % v, 1830, y, 30, col, oo, 'sans_black', anchor='r')
            label(cv, '收入 −17.5%', RX, 620, 32, RED, og * kd, 'sans_black')
            s_, od = pop(t, HIT['demand'] - 0.6, 0.5)
            big(cv, '挡得住对手，挡不住需求的变化', RX, 740, 46, a=od * o2, grad=GOLDG, glow=0.4)
        source(cv, '泸州老窖 2025 年年报（2026-04-28）；国务院第四批全国重点文物保护单位（1996）', o2)
        if kj: cred(cv, [kj], o2)


# ═══════════════════════ 06 · 时间壁垒也会失效 ═══════════════════════
def sc_fade(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x4 = ease(lin(t, T('f4') - 0.8, T('f4') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        big(cv, '时间壁垒也会失效', W / 2, 190, 56, a=o1, color=WHITE, glow=0.2)
        s_, of = pop(t, HIT['fail1'] - 0.4, 0.5)
        chip(cv, '① 路换了', 480, 280, of * o1, RED, 34)
        ok = ease(lin(t, WT('f2', '到了电动车') - 0.4, WT('f2', '到了电动车') + 1.2))
        tub(cv, 260, 520, 320, 160, 0.85, of * o1, t, name='燃油车的经验', edge=GREY, col=mix(WATER, GREY, 0.5))
        tub(cv, 700, 520, 320, 160, 0.05 + 0.10 * ok, of * o1 * ok, t, name='电动车：很多要重新攒', edge=WHITE)
        for i, n in enumerate(('电池', '电机', '软件')):
            chip(cv, n, 590 + i * 110, 380, ease(lin(t, WT('f2', n) - 0.3, WT('f2', n) + 0.2)) * o1, WATER, 24)
        o3 = ease(lin(t, T('f3') - 0.3, T('f3') + 0.3)) * o1
        s_, on = pop(t, HIT['nev'] - 0.5, 0.5)
        label(cv, '2025 年中国乘用车零售', RX, 300, 30, GREY, on * o3, 'sans_bold')
        label(cv, '新能源车占 53.9%', RX, 360, 44, WHITE, on * o3, 'sans_black')
        label(cv, '12 月 · 卖的车里新能源车的占比', RX, 470, 26, GREY, o3 * ease(lin(t, WT('f3', '到十二月') - 0.3, WT('f3', '到十二月'))), 'sans_bold')
        for i, (n, v, col, ts) in enumerate((('自主品牌', 80.9, TEAL, WT('f3', '自主品牌')), ('主流合资品牌', 8.2, RED, HIT['jv']))):
            oo = ease(lin(t, ts - 0.4, ts + 0.2)) * o3; kb = ease(lin(t, ts - 0.3, ts + 0.8)); y = 550 + i * 90
            label(cv, n, 960, y, 30, col, oo, 'sans_black', anchor='l')
            bar(cv, 1170, y, 1680, v / 100 * kb, col, oo, 38)
            label(cv, '%.1f%%' % v, 1830, y, 30, col, oo * kb, 'oswald', anchor='r')
        source(cv, '乘联分会（2026-01-09）：零售渗透率', o3)
    o2 = a * fi(x4)
    if o2 > 0.003:
        kv_ = media(cv, t, T('f4') - 0.6, 'vogtle_tl', ('vogtle', 'vogtle2'), LX0, 220, LX1, 760, o2, sat=0.8, gain=0.85)
        s_, of = pop(t, HIT['fail2'] - 0.4, 0.5)
        chip(cv, '② 经验断了', RX, 210, of * o2, RED, 34)
        label(cv, '美国佐治亚州 · 沃格特勒核电站 3、4 号机组', RX, 290, 30, WHITE, o2, 'sans_black')
        label(cv, '美国三十多年来第一次从头建成新核电机组', RX, 340, 26, GREY, o2, 'sans_med')
        kc = ease(lin(t, HIT['vog'] - 1.6, HIT['vog'] + 0.2))
        for i, (n, v, col, oo) in enumerate((('原计划造价', 140, GREY, o2), ('实际', 350, RED, o2 * ease(lin(t, HIT['vog'] - 1.6, HIT['vog'] - 1.2))))):
            y = 430 + i * 76
            label(cv, n, 960, y, 30, col, oo, 'sans_black', anchor='l')
            bar(cv, 1150, y, 1620, v / 360 * (1 if i == 0 else kc), col, oo, 34)
            label(cv, '%d 亿美元' % v if i == 0 else '≈%d 亿美元' % round(140 + 210 * kc), 1830, y, 28, col, oo, 'sans_black', anchor='r')
        o7 = ease(lin(t, WT('f4', '大约七年') - 0.3, WT('f4', '大约七年') + 0.2)) * o2
        chip(cv, '比原计划晚了大约七年', RX, 600, o7, (0.98, 0.78, 0.35), 28)
        ol = ease(lin(t, T('f5') - 0.3, T('f5') + 0.3)) * o2
        label(cv, '原因之一：很多环节的人，都是第一次做', RX, 680, 30, WHITE, ol, 'sans_bold')
        s_, olk = pop(t, HIT['leak'] - 0.6, 0.5)
        label(cv, '浴缸不注水，水会一点一点漏光', RX, 760, 36, GOLD_HI, olk * o2, 'sans_black')
        source(cv, '美联社、AJC、标普；哥伦比亚大学能源政策中心（2026-11）；造价含融资成本，各来源 340 亿–360 亿美元', o2)
        if kv_: cred(cv, [kv_], o2)


# ═══════════════════════ 07 · 验证清单 ═══════════════════════
def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '时间壁垒验证清单', W / 2, 190, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 270, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); x = 120 + (i % 2) * 860; y = 340 + (i // 2) * 250
        card(cv, x, y, x + 820, y + 210, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x + 60, y + 60, 46, c, o, 'oswald')
        label(cv, n, x + 120, y + 60, 42, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 24), x + 60, y + 130, 28, o, 'sans_med', WHITE, 1.35)


# ═══════════════════════ 08 · 答案 ═══════════════════════
def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '有些东西，为什么花钱也买不来？', W / 2, 210, 40, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    big(cv, '经验只能一件一件做出来，钱买不来时间', W / 2, 330, 58, a=o1 * ease(lin(t, WT('z1', '因为') - 0.3, HIT['answer'])), color=WHITE, glow=0.2)
    label(cv, '历史悠久，只是做得久', W / 2, 440, 38, (0.75, 0.76, 0.80), ease(lin(t, T('z2') - 0.3, T('z2') + 0.2)), 'sans_bold')
    for i, (n, _) in enumerate(GATES):
        key = ('经验真值钱', '带不走', '对手追不上')[i]
        chip(cv, n, W / 2 - 400 + i * 400, 550, ease(lin(t, WT('z2', key) - 0.3, WT('z2', key) + 0.2)), GCOL[i], 38)
    big(cv, FINAL_LINE, W / 2, 720, 80, a=ease(lin(t, WT('z2', '三关都过') - 0.3, WT('z2', '三关都过') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))

CLIPS = V.CLIPS
load_clips = V.load_clips


SC = [
    (0.0, T('o4') - 0.3, sc_race_lcd), (T('o4') - 0.3, T('o6') - 0.3, sc_race_chip), (T('o6') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p4') - 0.3, sc_curve), (T('p4') - 0.3, T('p6') - 0.3, sc_tub),
    (T('p6') - 0.3, T('a1') - 0.3, sc_formula), (T('a1') - 0.3, T('b1') - 0.3, sc_gate1), (T('b1') - 0.3, T('c1') - 0.3, sc_gate2),
    (T('c1') - 0.3, T('g1') - 0.3, sc_gate3), (T('g1') - 0.3, T('f1') - 0.3, sc_china), (T('f1') - 0.3, T('k1') - 0.3, sc_fade),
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
