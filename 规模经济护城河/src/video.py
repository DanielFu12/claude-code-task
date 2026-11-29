"""《规模大，为什么还不赚钱？｜规模经济》全部分镜（1080×1920 · 30fps）。
python3 src/video.py WORK still t1 t2 ...    → WORK/still_<t>.png（抽帧检查）
python3 src/video.py WORK chunk f0 f1 out.mp4 → 渲染 [f0,f1) 帧
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'brand'))
from engine import *
from timeline import TL, BEAT
from brand import Hud, load_logo

WORK = sys.argv[1]; tl = TL(WORK); HIT = json.load(open(os.path.join(WORK, 'hits.json')))
T, E, SP, SE, WT = tl.T, tl.E, tl.S, tl.SE, tl.WT
TOTAL = tl.total; NF = int(round(TOTAL * FPS))
HUD = Hud(scale=1.0, frame_w=W)
CY = 790          # 画面主体中心
SUB_Y = 1470      # 字幕基线中心
DUST = Dust(80, 1); DUST2 = Dust(40, 9)
CREDIT = json.load(open(os.path.join(MEDIA, 'credits.json')))


def credit(cv, key, a=1.0, y=1330):
    c = CREDIT.get(key)
    if not c: return
    s = ('视频' if key.startswith('v_') else '图') + '：%s · %s · Wikimedia Commons' % (c.get('artist', '')[:34], c.get('license', ''))
    text(cv, s, 56, y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


def photo(cv, name, t, t0, t1, z0=1.04, z1=1.14, cx0=0.5, cx1=0.5, cy0=0.5, cy1=0.5, a=1.0, **g):
    k = ease(lin(t, t0, t1))
    img = graded(name, **g)
    fr = cover(img, W, H, z0 + (z1 - z0) * k, cx0 + (cx1 - cx0) * k, cy0 + (cy1 - cy0) * k)
    if a >= 0.999: cv[:] = fr
    else: cv *= (1 - a); cv += fr * a


def clipframe(cv, clip, t, t0, z0=1.0, z1=1.08, dur=6.0, a=1.0, sat=0.8, warm=0.25, contrast=1.1, gain=0.95):
    f = clip.get(t - t0)
    f = grade(f, sat=sat, warm=warm, contrast=contrast, gain=gain)
    k = ease(lin(t, t0, t0 + dur)); fr = cover(f, W, H, z0 + (z1 - z0) * k)
    if a >= 0.999: cv[:] = fr
    else: cv *= (1 - a); cv += fr * a


def shade(cv, top=0.35, bottom=0.85, mid=0.15):
    """上下压暗，给标题和字幕留出可读性"""
    y = np.linspace(0, 1, H, dtype=np.float32)
    m = top * np.clip(1 - y / 0.22, 0, 1) + bottom * np.clip((y - 0.55) / 0.45, 0, 1) ** 1.3 + mid
    cv *= (1 - np.clip(m, 0, 0.95))[:, None, None]


def counter(v, fmt='{:,.0f}'): return fmt.format(v)


def label(cv, s, x, y, size=34, color=WHITE, a=1.0, fname='sans_med', anchor='c', **kw):
    return text(cv, s, x, y, fname, size, color, anchor=anchor, alpha=a, shadow=0.6, **kw)


def big(cv, s, x, y, size=120, color=GOLD, a=1.0, fname='serif_black', scale=1.0, glow=0.5, grad=None, track=0.02):
    return text(cv, s, x, y, fname, size, color, alpha=a, scale=scale, shadow=0.7, glow=glow, grad=grad, track=track)


GOLDG = ((1.0, 0.93, 0.72), (0.90, 0.62, 0.26))
REDG = ((1.0, 0.55, 0.48), (0.78, 0.18, 0.16))


def pop(t, t0, d=0.45): return eback(lin(t, t0, t0 + d)), ease(lin(t, t0, t0 + d * 0.6))


# ═══════════════════════════ 场景 ═══════════════════════════
GOLDG = ((1.0, 0.93, 0.72), (0.90, 0.62, 0.26))
REDG = ((1.0, 0.55, 0.48), (0.78, 0.18, 0.16))
TEALG = ((0.70, 0.98, 0.90), (0.30, 0.72, 0.64))


def card(cv, x0, y0, x1, y1, col=(0.12, 0.13, 0.16), a=1.0, edge=None, r=16, glow=0.6):
    import engine as _e; _e.rec_box('card', x0, y0, x1, y1, '', a)
    L = layer(); rect(L, x0, y0, x1, y1, r=r); fill(cv, L, col, a)
    if edge is not None:
        L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=2, r=r); stroke_layer(cv, L, edge, a, glow=glow)


def wrap(s, n):
    out, cur = [], ''
    for ch in s:
        cur += ch
        if len(cur) >= n and ch in '，。；：、？！”' or len(cur) >= n + 3: out.append(cur); cur = ''
    if cur: out.append(cur)
    return out


def quote_block(cv, lines, x, y, size, a, fname='serif_semi', color=WHITE, lh=1.45, anchor='l', reveal=1.0):
    tot = sum(len(l) for l in lines); n = int(tot * reveal + 0.999)
    for i, l in enumerate(lines):
        k = max(0, min(len(l), n)); n -= len(l)
        if k > 0: text(cv, l[:k], x, y + i * size * lh, fname, size, color, anchor=anchor, alpha=a, shadow=0.5)


def check(cv, x, y, kind, a, size=44):
    col = {'✓': TEAL, '✗': RED, '?': (0.98, 0.78, 0.35)}[kind]
    L = layer(); circle(L, (x, y), size * 0.62, fill=True); fill(cv, L, col, 0.9 * a)
    label(cv, {'✗': '×'}.get(kind, kind), x, y, size * (0.95 if kind == '✗' else 0.8), INK, a, 'sans_black')



# ── 通用小部件 ──
def panel(cv, name, x0, y0, x1, y1, a=1.0, zoom=1.0, cx=0.5, cy=0.5, edge=None, **g):
    """图片放进一个矩形框（cover 裁切）"""
    if a <= 0.003: return
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    fr = cover(graded(name, **g), x1 - x0, y1 - y0, zoom, cx, cy)
    sub = cv[y0:y1, x0:x1]; sub *= (1 - a); sub += fr * a
    if edge is not None:
        L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=2); stroke_layer(cv, L, edge, 0.75 * a, glow=0.4)


def vpanel(cv, clip, t, t0, x0, y0, x1, y1, a=1.0, zoom=1.0, z1=None, dur=6.0, edge=GOLD, **g):
    """视频片段放进矩形框"""
    if a <= 0.003: return
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    f = grade(clip.get(t - t0), **g); zz = zoom if z1 is None else zoom + (z1 - zoom) * ease(lin(t, t0, t0 + dur))
    fr = cover(f, x1 - x0, y1 - y0, zz)
    sub = cv[y0:y1, x0:x1]; sub *= (1 - a); sub += fr * a
    if edge is not None:
        L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=2); stroke_layer(cv, L, edge, 0.75 * a, glow=0.4)


def vframe(cv, clip, t, t0, y0, a=1.0, z0=1.0, z1=1.06, dur=6.0, **g):
    """横屏视频竖排：背后铺同一画面的虚化放大版，中间放 16:9 清晰画面（不放大低清素材）"""
    if a <= 0.003: return
    f = grade(clip.get(t - t0), **g); zz = z0 + (z1 - z0) * ease(lin(t, t0, t0 + dur))
    small = cover(f, W // 6, H // 6, 1.0)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR) * 0.42
    cv *= (1 - a); cv += bg * a
    h = int(round(W * f.shape[0] / f.shape[1])); fr = cover(f, W, h, zz)
    sub = cv[y0:y0 + h]; sub *= (1 - a); sub += fr * a
    L = layer(); L[max(0, y0 - 1):y0 + 1] = 1; L[y0 + h - 1:y0 + h + 1] = 1
    stroke_layer(cv, L, GOLD, 0.35 * a)


def source(cv, s, a=1.0, y=1330):
    text(cv, s, 56, y, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)


def stat(cv, x, y, num, unit, a, col=GOLD, size=150, usize=56, fname='oswald', grad=None):
    """数字 + 单位分开渲染（Oswald 没有中文）"""
    if a <= 0.003: return
    gap = 0.35 * (size - usize) + 0.08 * size; wn = text_w(num, fname, size); wu = text_w(unit, 'sans_black', usize) if unit else 0
    x0 = x - (wn + wu + gap) / 2
    text(cv, num, x0, y, fname, size, col, anchor='l', alpha=a, shadow=0.6, glow=0.4, grad=grad)
    if unit: text(cv, unit, x0 + wn + gap, y + size * 0.18, 'sans_black', usize, col, anchor='l', alpha=a, shadow=0.6)


def gates(cv, t, a, active=-1, y=300, done=()):
    """三道关：三座拱门，active 高亮，done 已通过"""
    names = ('认得出', '仿不了', '稀释不了')
    for i, n in enumerate(names):
        x = 210 + i * 330; on = i == active; ok = i in done
        col = GOLD if on else (TEAL if ok else (0.42, 0.44, 0.50))
        L = layer(); arc(L, (x, y), 62, -90, 90, 4); line(L, (x - 62, y), (x - 62, y + 70), 4); line(L, (x + 62, y), (x + 62, y + 70), 4)
        stroke_layer(cv, L, col, a * (1.0 if on or ok else 0.6), glow=1.2 if on else 0.2)
        label(cv, n, x, y + 118, 36 if on else 30, col, a * (1.0 if on or ok else 0.7), 'sans_black' if on else 'sans_med')


def chip(cv, s, x, y, a, col=GOLD, size=36, fill_=(0.10, 0.10, 0.12), anchor='c'):
    if a <= 0.003: return
    w = text_w(s, 'sans_bold', size) + 48; h = size + 34
    x0 = x - w / 2 if anchor == 'c' else x if anchor == 'l' else x - w
    card(cv, x0, y - h / 2, x0 + w, y + h / 2, fill_, 0.92 * a, col, r=h / 2, glow=0.3)
    label(cv, s, x0 + w / 2, y, size, col, a, 'sans_bold')


def arrow(lay, p0, p1, w=4, head=18):
    line(lay, p0, p1, w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for d in (2.6, -2.6):
        line(lay, p1, (p1[0] + head * math.cos(ang + d), p1[1] + head * math.sin(ang + d)), w)


ORANGE = (1.0, 0.52, 0.18); ORANGEG = ((1.0, 0.74, 0.45), (0.95, 0.40, 0.12))
COLD = (0.62, 0.70, 0.82)


def has(k): return os.path.exists(os.path.join(MEDIA, k + '.jpg'))


def pic(cv, k, x0, y0, x1, y1, a, zoom=1.0, cx=0.5, cy=0.5, edge=None, **g):
    """有素材就贴图，没有就留空（不拿不相干的图顶替）"""
    if has(k): panel(cv, k + '.jpg', x0, y0, x1, y1, a, zoom, cx, cy, edge=edge, **g)


def full(cv, k, t, t0, t1, a=1.0, z0=1.04, z1=1.14, cy=0.5, **g):
    if has(k): photo(cv, k + '.jpg', t, t0, t1, z0, z1, 0.5, 0.5, cy, cy, a=a, **g)


def cred(cv, keys, a, y=1380):
    ks = [k for k in keys if k in CREDIT and (has(k) or k.startswith('v_'))]
    if not ks: return
    pre = '图' if not ks[0].startswith('v_') else '视频'
    for i, k in enumerate(ks):   # 多张图各占一行，避免出界
        s_ = '%s：%s · %s · Wikimedia Commons' % (pre, CREDIT[k].get('artist', '')[:28], CREDIT[k].get('license', ''))
        text(cv, s_, 56, y - 30 * (len(ks) - 1 - i), 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


def spoke(L, c, p, gap=70, w=3):
    """从中心连到节点，两端都留出空隙（线不钻到文字底下）"""
    dx, dy = p[0] - c[0], p[1] - c[1]; d = math.hypot(dx, dy) or 1
    line(L, (c[0] + dx * gap / d, c[1] + dy * gap / d), (p[0] - dx * gap / d, p[1] - dy * gap / d), w)


def dots(cv, x0, y0, cols, rows, gap, n_on, a, on=GOLD, off=(0.30, 0.32, 0.36), r=None):
    r = r or gap * 0.32; L1 = layer(); L2 = layer()
    for i in range(cols * rows):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap
        circle(L1 if i < n_on else L2, (x, y), r, fill=True)
    fill(cv, L2, off, 0.85 * a); fill(cv, L1, on, 0.95 * a)


def bar(cv, x0, y, x1, frac, col, a, h=40, bgc=(0.20, 0.21, 0.24)):
    L = layer(); rect(L, x0, y - h / 2, x1, y + h / 2, r=h / 2); fill(cv, L, bgc, 0.9 * a)
    if frac > 0.002:
        L = layer(); rect(L, x0, y - h / 2, x0 + (x1 - x0) * frac, y + h / 2, r=h / 2); fill(cv, L, col, 0.95 * a)


def ring(cv, c, r, frac, col, a, w=16):
    L = layer(); circle(L, c, r, w); stroke_layer(cv, L, (0.20, 0.21, 0.24), a)
    if frac > 0.002:
        L = layer(); arc(L, c, r, 0, 360 * frac, w); stroke_layer(cv, L, col, a, glow=1.0)


def strike(cv, x, y, w, k, a, col=RED):
    if k <= 0: return
    L = layer(); line(L, (x - w / 2, y), (x - w / 2 + w * k, y), 5); stroke_layer(cv, L, col, a, glow=0.5)


# ═══════════════════════════ 第 04 期 · 规模经济 · 竖版分镜 ═══════════════════════════
# 由 video.py 内联执行（exec），共用其中的工具函数与时间线。

PREMS = (('摊得薄', '固定成本占大头'), ('比对手大', '大家一样大，就没人更便宜'), ('对手追不上', '追平的代价高到不划算'))
PCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)


def prem_nav(cv, active, a, y=250, done=()):
    """三个前提的固定导航条（03–05 段顶部）"""
    for i, (n, _) in enumerate(PREMS):
        x = 200 + i * 340; on = i == active; ok = i in done; c = PCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 150, y - 32, x + 150, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 32 if on else 28, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def seats(cv, cx, cy, n_on, a, cols=30, rows=6, gap=26, on=TEAL, off=(0.26, 0.28, 0.32)):
    """客舱座位图：rows×cols，中间留过道"""
    L1 = layer(); L2 = layer(); x0 = cx - (cols - 1) * gap / 2
    for i in range(cols * rows):
        c, r = i // rows, i % rows
        y = cy + (r - (rows - 1) / 2) * gap + (14 if r >= rows // 2 else -14)
        rect(L1 if i < n_on else L2, x0 + c * gap - 9, y - 9, x0 + c * gap + 9, y + 9, r=4)
    fill(cv, L2, off, 0.8 * a); fill(cv, L1, on, 0.95 * a)


def plane_icon(L, x, y, s=1.0):
    """简笔客机（俯视），描边"""
    pts = [(x - 46 * s, y), (x + 46 * s, y)]
    line(L, pts[0], pts[1], max(2, int(5 * s)))
    poly(L, [(x - 6 * s, y), (x - 24 * s, y - 34 * s), (x - 14 * s, y - 34 * s), (x + 12 * s, y)], max(2, int(3 * s)))
    poly(L, [(x - 6 * s, y), (x - 24 * s, y + 34 * s), (x - 14 * s, y + 34 * s), (x + 12 * s, y)], max(2, int(3 * s)))
    line(L, (x - 40 * s, y), (x - 50 * s, y - 14 * s), max(2, int(3 * s))); line(L, (x - 40 * s, y), (x - 50 * s, y + 14 * s), max(2, int(3 * s)))


def quote_card(cv, who, lines, x0, y0, x1, a, size=40, col=GOLD, reveal=1.0):
    h = 90 + len(lines) * size * 1.5
    card(cv, x0, y0, x1, y0 + h, (0.08, 0.08, 0.10), 0.9 * a, col, glow=0.3)
    label(cv, who, x0 + 36, y0 + 44, 26, col, a, 'sans_bold', anchor='l')
    quote_block(cv, lines, x0 + 36, y0 + 92 + size * 0.5, size, a, 'serif_semi', WHITE, 1.5, reveal=reveal)
    return y0 + h


# ── 引子 · 航空 ──
FLEET = (('国航', 0.964), ('东航', 0.833), ('南航', 0.972))


def sc_air(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, 0.0, 0.8))
    k3 = ease(lin(t, T('o3') - 0.4, T('o3') + 0.4))
    full(cv, 'csa_park', t, 0.0, T('o3'), a * (1 - k3), sat=0.7, warm=0.05, gain=0.55)
    full(cv, 'spring', t, T('o3') - 0.4, T('o5'), a * k3, sat=0.75, warm=0.1, gain=0.55)
    shade(cv, 0.4, 0.85, 0.12)
    if t < T('o2') - 0.1:
        s, o = pop(t, HIT['record'] - 0.6, 0.6)
        stat(cv, W / 2, 1000, '7.7', '亿人次', o, size=200, usize=64, grad=GOLDG)
        label(cv, '2025 年 · 中国民航旅客运输量 · 创新高', W / 2, 1150, 34, WHITE, o, 'sans_bold')
        source(cv, '民航局 2026 年 1 月发布', o); cred(cv, ['csa_park'], a)
        return
    o2 = ease(lin(t, T('o2') - 0.2, T('o2') + 0.4)); dim(cv, 1 - 0.8 * o2)
    label(cv, '机队规模', 120, 350, 40, WHITE, o2, 'serif_black', anchor='l')
    label(cv, '营收均创新高 · 两家亏损', 960, 350, 28, (1.0, 0.70, 0.62), ease(lin(t, WT('o2', '营收') - 0.2, WT('o2', '营收') + 0.3)) * o2, 'sans_bold', anchor='r')
    for i, (n, v) in enumerate(FLEET):
        y = 470 + i * 110; k = ease(lin(t, WT('o2', n) - 0.2, WT('o2', n) + 0.5))
        label(cv, n, 120, y, 38, WHITE, o2, 'sans_black', anchor='l')
        bar(cv, 250, y, 870, v * k, (0.78, 0.42, 0.38), o2, 44)
    ol = ease(lin(t, HIT['loss3'] - 0.4, HIT['loss3'] + 0.2))
    L = layer(); line(L, (900, 430), (918, 430), 3); line(L, (918, 430), (918, 730), 3); line(L, (900, 730), (918, 730), 3)
    stroke_layer(cv, L, RED, 0.8 * ol)
    stat(cv, 280, 1010, '−25', '亿元', ol, col=RED, size=110, usize=44, grad=REDG)
    label(cv, '三大航合计', 280, 1100, 30, WHITE, ol, 'sans_bold')
    if t > T('o3') - 0.2:
        o3 = ease(lin(t, T('o3') - 0.1, T('o3') + 0.4)); y = 470 + 3 * 110 + 40
        kk = ease(lin(t, WT('o3', '一百三十四架') - 0.3, WT('o3', '一百三十四架') + 0.4))
        label(cv, '春秋', 120, y, 38, TEAL, o3, 'sans_black', anchor='l')
        bar(cv, 250, y, 870, 0.134 * kk, TEAL, o3, 44)
        label(cv, '134 架', 250 + 620 * 0.134 + 24, y, 30, TEAL, o3 * kk, 'sans_bold', anchor='l')
        os_ = ease(lin(t, HIT['spring'] - 0.4, HIT['spring'] + 0.2))
        stat(cv, 800, 1010, '+23', '亿元', os_, col=TEAL, size=110, usize=44, grad=TEALG)
        label(cv, '春秋航空', 800, 1100, 30, WHITE, os_, 'sans_bold')
    if t > T('o4') - 0.2:
        o4 = ease(lin(t, T('o4') - 0.1, T('o4') + 0.4))
        big(cv, '大得多的，反而赚不过小的', W / 2, 1230, 58, a=o4, grad=GOLDG, glow=0.4)
    source(cv, '民航局；三大航、春秋航空 2025 年年报', o2, y=1330)
    cred(cv, ['spring' if t > T('o3') else 'csa_park'], a, y=1380)


# ── 引子 · 芯片代工 ──
def sc_fab(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.5))
    full(cv, 'tsmc_fab', t, T('o5') - 0.3, T('o7'), a, sat=0.55, warm=-0.15, contrast=1.1, gain=0.42)
    shade(cv, 0.45, 0.85, 0.15)
    o = ease(lin(t, WT('o5', '台积电') - 0.3, WT('o5', '台积电') + 0.2))
    label(cv, '换一个行业', W / 2, 300, 36, GREY, a, 'sans_bold')
    big(cv, '台积电', W / 2, 400, 110, a=o, grad=GOLDG, glow=0.5)
    ok = ease(lin(t, HIT['tsmc'] - 0.6, HIT['tsmc'] + 0.4))
    ring(cv, (300, 720), 170, 0.725 * ok, GOLD, o, 22)
    label(cv, '72.5%', 300, 720, 64, GOLD_HI, o * ok, 'oswald')
    label(cv, '全球晶圆代工收入份额', 300, 940, 28, WHITE, o * ok, 'sans_bold')
    label(cv, '2026 年二季度 · 集邦咨询', 300, 985, 24, GREY, o * ok, 'sans_med')
    op = ease(lin(t, WT('o5', '净赚') - 0.3, WT('o5', '净赚') + 0.2))
    label(cv, '2025 全年 · 每收入 100 元', 780, 580, 28, WHITE, op, 'sans_bold')
    oh = ease(lin(t, HIT['profit'] - 0.4, HIT['profit'] + 0.2))
    stat(cv, 780, 720, '45', '元', oh, size=170, usize=60, grad=GOLDG)
    label(cv, '是净利润', 780, 850, 34, GOLD_HI, oh, 'sans_black')
    label(cv, '净赚 552 亿美元', 780, 905, 26, GREY, op, 'sans_med')
    if t > T('o6') - 0.2:
        oi = ease(lin(t, HIT['intel'] - 0.5, HIT['intel'] + 0.2))
        card(cv, 90, 1060, 990, 1260, (0.10, 0.06, 0.06), 0.88 * oi, RED, glow=0.3)
        label(cv, '同一年 · 想追上来的英特尔', W / 2, 1105, 30, WHITE, oi, 'sans_bold')
        stat(cv, W / 2, 1195, '−103', '亿美元', oi, col=RED, size=96, usize=40, grad=REDG)
    source(cv, '台积电：2025 全年净利润；英特尔：2025 财年 10-K 代工部门经营亏损', a, y=1330)
    cred(cv, ['tsmc_fab'], a, y=1380)


# ── 引子 · 反差 → 问题 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.07, 0.06, 0.08))
    a = ease(lin(t, T('o7') - 0.3, T('o7') + 0.4))
    q = ease(lin(t, WT('o7', '差别在哪') - 0.35, WT('o7', '差别在哪') + 0.2)); qs = ease(lin(t, WT('o7', '差别在哪') - 0.8, WT('o7', '差别在哪') - 0.4))
    pic(cv, 'csa_park', 0, 160, W // 2 - 4, 1260, a * (1 - 0.7 * q), 1.25, sat=0.5, warm=0.0, gain=0.42)
    pic(cv, 'tsmc_12b', W // 2 + 4, 160, W, 1260, a * (1 - 0.7 * q), 1.25, sat=0.6, warm=0.1, gain=0.42)
    L = layer(); line(L, (W / 2, 160), (W / 2, 1260), 3); stroke_layer(cv, L, GOLD, 0.8 * a * (1 - qs), glow=1.2)
    o1 = ease(lin(t, WT('o7', '在航空业') - 0.2, WT('o7', '在航空业') + 0.3)) * (1 - qs)
    label(cv, '航空', W / 4, 520, 60, WHITE, o1, 'serif_black')
    label(cv, '做大规模', W / 4, 640, 36, GREY, o1, 'sans_bold')
    label(cv, '没换来利润', W / 4, 710, 44, (1.0, 0.62, 0.55), o1, 'sans_black')
    o2 = ease(lin(t, WT('o7', '在芯片代工') - 0.2, WT('o7', '在芯片代工') + 0.3)) * (1 - qs)
    label(cv, '芯片代工', W * 3 / 4, 520, 60, WHITE, o2, 'serif_black')
    label(cv, '做大规模', W * 3 / 4, 640, 36, GREY, o2, 'sans_bold')
    label(cv, '成了护城河', W * 3 / 4, 710, 44, GOLD, o2, 'sans_black')
    big(cv, '差别在哪？', W / 2, CY - 40, 110, a=q, grad=GOLDG, glow=0.5)
    oq = ease(lin(t, WT('o7', '规模大') - 0.3, WT('o7', '规模大') + 0.2))
    label(cv, '这一期，我们就来回答', W / 2, CY + 110, 40, GREY, oq, 'serif_semi', track=0.1)
    cred(cv, ['csa_park', 'tsmc_12b'], a * (1 - q))


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.35)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 720 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    k = ease(lin(u, 0.0, 1.0))
    L = layer(); rect(L, W / 2 - 475, CY - 420, W / 2 + 475, CY + 340, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '规模大，', W / 2, CY - 230, 110, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '为什么还不赚钱？', W / 2, CY - 80, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '规模经济', W / 2, CY + 110, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'ECONOMIES OF SCALE', W / 2, CY + 195, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 04 期', W / 2, CY + 255, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 一碗面的账 ──
def sc_noodle(cv, t):
    bg(cv, t, (0.08, 0.07, 0.06))
    a = ease(lin(t, T('p1') - 0.3, T('p1') + 0.5))
    if t < T('p4') - 0.1:
        x3 = 1 - ease(lin(t, T('p3') - 0.3, T('p3') + 0.1)); po = a * x3
        pic(cv, 'noodle', 90, 230, 990, 700, po, 1.1, cy=0.45, edge=GOLD, sat=0.9, warm=0.2, gain=0.8)
        of = ease(lin(t, WT('p2', '房租') - 0.3, WT('p2', '房租') + 0.2)) * x3
        label(cv, '固定的', 300, 780, 34, GOLD, of, 'sans_black')
        for i, n in enumerate(('房租', '装修', '厨房设备')): chip(cv, n, 300, 860 + i * 90, ease(lin(t, WT('p2', n) - 0.2, WT('p2', n) + 0.2)) * x3, GOLD, 32)
        ov = ease(lin(t, WT('p2', '面条') - 0.3, WT('p2', '面条') + 0.2)) * x3
        label(cv, '卖一碗，花一碗', 780, 780, 34, BLUE, ov, 'sans_black')
        for i, n in enumerate(('面条', '肉', '汤料')): chip(cv, n, 780, 860 + i * 90, ease(lin(t, WT('p2', n) - 0.2, WT('p2', n) + 0.2)) * x3, BLUE, 32)
        cred(cv, ['noodle'], a * x3)
        if t < T('p3') - 0.1: return
        o3 = ease(lin(t, T('p3') - 0.1, T('p3') + 0.3))
        label(cv, '一个月的房租', W / 2, 360, 36, WHITE, o3, 'sans_bold')
        n = 100 if t < HIT['bowl1000'] - 0.2 else 1000
        kk = ease(lin(t, HIT['bowl100'] - 0.3, HIT['bowl100'] + 0.6)) if n == 100 else 1.0
        L = layer(); rect(L, 140, 430, 940, 640, r=12); fill(cv, L, mix(GOLD, INK, 0.25), 0.95 * o3)
        L = layer()
        for i in range(1, int(n * (kk if n == 100 else 1))):
            x = 140 + 800 * i / n; line(L, (x, 434), (x, 636), 1 if n == 1000 else 2)
        stroke_layer(cv, L, INK, (0.9 if n == 100 else 0.32) * o3)
        for j, (nn, s_, ts) in enumerate(((100, '卖 100 碗：每碗摊 1 份', HIT['bowl100']), (1000, '卖 1000 碗：每碗只剩 1/10', HIT['bowl1000']))):
            oo = ease(lin(t, ts - 0.3, ts + 0.2)) * o3
            label(cv, s_, W / 2, 760 + j * 100, 44 if j else 40, GOLD_HI if j else WHITE, oo, 'sans_black' if j else 'sans_bold')
        return
    of = ease(lin(t, T('p4') - 0.2, T('p4') + 0.4))
    up = ease(lin(t, T('p5') - 0.4, T('p5') + 0.4)); y = 520 - 220 * up; sz = 56 - 10 * up
    label(cv, '规模经济的第一性原理', W / 2, y - 110, 34, GREY, of * (1 - up), 'serif_semi', track=0.1)
    hf = ease(lin(t, WT('p4', '固定成本摊得越薄') - 0.3, WT('p4', '固定成本摊得越薄') + 0.3))
    hv = ease(lin(t, WT('p4', '采购价') - 0.3, WT('p4', '采购价') + 0.3))
    w1 = text_w('单位成本 = ', 'serif_black', sz); w2 = text_w('固定成本 ÷ 产量', 'serif_black', sz); w3 = text_w(' + 变动成本', 'serif_black', sz)
    x0 = W / 2 - (w1 + w2 + w3) / 2
    text(cv, '单位成本 = ', x0, y, 'serif_black', sz, WHITE, anchor='l', alpha=of, shadow=0.6)
    text(cv, '固定成本 ÷ 产量', x0 + w1, y, 'serif_black', sz, mix(WHITE, GOLD, hf), anchor='l', alpha=of, shadow=0.6, glow=0.4 * hf)
    text(cv, ' + 变动成本', x0 + w1 + w2, y, 'serif_black', sz, mix(WHITE, BLUE, hv), anchor='l', alpha=of, shadow=0.6)
    if t < T('p5') - 0.1:
        label(cv, '卖得越多，固定成本摊得越薄', W / 2, y + 130, 38, GOLD_HI, hf, 'sans_black')
        label(cv, '进货量大，采购价压低，变动成本也降', W / 2, y + 210, 34, BLUE, hv, 'sans_bold')
        return
    o5 = ease(lin(t, T('p5') - 0.1, T('p5') + 0.4))
    label(cv, '要变成护城河，还藏着三个前提', W / 2, 420, 38, WHITE, o5, 'sans_bold')
    for i, (n, d) in enumerate(PREMS):
        s, o = pop(t, HIT['prem%d' % i] - 0.15, 0.45); yy = 560 + i * 170; c = PCOL[i]
        card(cv, 90, yy - 66, 990, yy + 66, mix(c, INK, 0.86), 0.92 * o, c, r=16, glow=0.5)
        label(cv, '①②③'[i], 160, yy, 52, c, o, 'sans_black')
        label(cv, n, 230, yy - 22, 46, c, o, 'serif_black', anchor='l')
        label(cv, d, 230, yy + 30, 28, WHITE, o, 'sans_med', anchor='l')
    o7 = ease(lin(t, T('p7') - 0.2, T('p7') + 0.3))
    big(cv, '少一个，规模就只是“大”', W / 2, 1130, 56, a=o7, color=WHITE, glow=0.2)
    label(cv, '变不成便宜，更变不成护城河', W / 2, 1220, 36, GOLD, o7, 'sans_bold')
    source(cv, '三个前提为本片归纳（综合 Greenwald、Helmer 的规模经济研究）', o5, y=1330)


# ── 02 · 芒格与巴菲特 ──
def sc_masters(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('q1') - 0.3, T('q1') + 0.4))
    om = ease(lin(t, WT('q1', '芒格') - 0.3, WT('q1', '芒格') + 0.2))
    ob = ease(lin(t, WT('q2', '巴菲特') - 0.3, WT('q2', '巴菲特') + 0.2))
    q3 = ease(lin(t, T('q3') - 0.2, T('q3') + 0.4))
    pic(cv, 'munger', 90, 230, 525, 650, om * (1 - q3), 1.0, cy=0.35, edge=GOLD, sat=0.7, gain=0.85)
    pic(cv, 'buffett_2015', 555, 230, 990, 650, ob * (1 - q3), 1.15, cy=0.3, edge=GOLD, sat=0.7, gain=0.85)
    label(cv, '芒格 · 1994 · 南加州大学', 307, 690, 26, GOLD, om, 'sans_bold')
    label(cv, '巴菲特 · 2007 · 股东信', 772, 690, 26, GOLD, ob, 'sans_bold')
    if t < T('q3') - 0.1:
        oq = ease(lin(t, HIT['munger'] - 0.6, HIT['munger'] + 0.2))
        quote_card(cv, '芒格谈规模优势', ['“我觉得连锁店', '　特别有意思。”'], 90, 760, 525, oq, 36)
        quote_card(cv, '巴菲特', ['“最糟糕的生意：', '　增长很快、需要', '　大量资本，却几乎', '　不赚钱。”'], 555, 760, 990, ob, 34,
                   reveal=lin(t, WT('q2', '最糟糕') - 0.2, WT('q2', '几乎不赚钱', end=True)))
        oa = ease(lin(t, HIT['airlines'] - 0.4, HIT['airlines'] + 0.2))
        big(cv, '“想想航空业。”', 772, 1180, 54, a=oa, grad=REDG, glow=0.3)
        cred(cv, ['munger', 'buffett_2015'], a)
        return
    big(cv, '两人并不矛盾', W / 2, 800, 72, a=q3, color=WHITE, glow=0.2)
    oh = ease(lin(t, HIT['reconcile'] - 0.4, HIT['reconcile'] + 0.2))
    label(cv, '规模是不是优势，要看三个前提', W / 2, 920, 40, GOLD, oh, 'sans_black')
    for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), 200 + i * 340, 1060, oh, PCOL[i], 32)
    cred(cv, ['munger', 'buffett_2015'], a * (1 - q3))


# ── 03 · 前提一：摊得薄 ──
def sc_spread(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    prem_nav(cv, 0, a)
    if t < T('a3') - 0.1:      # 一班飞机：座位坐满，每座成本下降
        pa = ease(lin(t, T('a1') - 0.2, T('a1') + 0.4))
        pic(cv, 'csa_park', 90, 330, 990, 620, pa, 1.15, cy=0.55, edge=GOLD, sat=0.6, gain=0.6)
        o2 = ease(lin(t, T('a2') - 0.2, T('a2') + 0.3))
        label(cv, '一班飞机：飞机、机组、航油基本定了', W / 2, 690, 34, WHITE, o2, 'sans_bold')
        k = lin(t, WT('a2', '坐一百人') - 0.2, WT('a2', '坐得越满', end=True))
        n = int(round(40 + 140 * ease(k)))
        seats(cv, W / 2, 830, n, o2)
        label(cv, '坐了 %d 人' % (100 if n < 130 and k < 0.55 else n), 120, 960, 30, TEAL, o2, 'sans_bold', anchor='l')
        label(cv, '每座分摊的成本', 120, 1040, 30, WHITE, o2, 'sans_bold', anchor='l')
        bar(cv, 360, 1040, 960, 40 / max(40, n), GOLD, o2, 40)
        label(cv, '坐得越满，每个座位摊得越薄', W / 2, 1160, 40, GOLD_HI, ease(lin(t, WT('a2', '坐得越满') - 0.3, WT('a2', '坐得越满') + 0.2)), 'sans_black')
        cred(cv, ['csa_park'], pa)
        return
    if t < T('a3b') - 0.1:     # 机队翻倍，成本也翻倍
        o3 = ease(lin(t, T('a3') - 0.2, T('a3') + 0.3))
        label(cv, '可公司要变大', W / 2, 380, 44, WHITE, o3, 'serif_black')
        k2 = ease(lin(t, WT('a3', '多买飞机') - 0.2, WT('a3', '多烧航油', end=True)))
        L = layer()
        for i in range(8):
            if i < 4 or k2 > (i - 3) / 5: plane_icon(L, 170 + (i % 4) * 245, 520 + (i // 4) * 120, 1.0)
        stroke_layer(cv, L, (0.75, 0.80, 0.90), o3, glow=0.3)
        rows = (('飞机', 0.45), ('机组', 0.30), ('航油', 0.55))
        kd = ease(lin(t, WT('a3', '机队翻一倍') - 0.2, WT('a3', '机队翻一倍') + 0.8))
        for i, (n, v) in enumerate(rows):
            y = 790 + i * 90
            label(cv, n, 120, y, 34, WHITE, o3, 'sans_bold', anchor='l')
            bar(cv, 230, y, 960, v * (1 + kd), (0.80, 0.48, 0.42), o3, 38)
        of = ease(lin(t, HIT['fuel'] - 0.4, HIT['fuel'] + 0.2))
        label(cv, '航油 ≈ 国航 2025 年收入的 29%', 120, 1080, 30, (1.0, 0.70, 0.62), of, 'sans_bold', anchor='l')
        big(cv, '机队 ×2，成本也差不多 ×2', W / 2, 1200, 50, a=kd, color=WHITE, glow=0.2)
        source(cv, '国航 2025 年年报：航油成本 500.41 亿元 ÷ 营业收入 1714.85 亿元', of, y=1330)
        return
    if t < T('a4b') - 0.1:     # 研究结论：密 + 巴菲特
        ob = ease(lin(t, T('a3b') - 0.2, T('a3b') + 0.4)); o4 = ease(lin(t, T('a4') - 0.2, T('a4') + 0.4))
        card(cv, 90, 340, 990, 760, (0.08, 0.09, 0.11), 0.9 * ob * (1 - 0.7 * o4), BLUE, glow=0.3)
        label(cv, '美国航空公司成本研究 · 1984', W / 2, 400, 30, BLUE, ob, 'sans_bold')
        k1 = ease(lin(t, WT('a3b', '跟公司大小') - 0.3, WT('a3b', '跟公司大小') + 0.2))
        label(cv, '成本高低  ≠  公司大小', W / 2, 500, 48, WHITE, ob * k1, 'serif_black')
        strike(cv, W / 2 + 140, 500, 220, ease(lin(t, WT('a3b', '几乎没有关系') - 0.1, WT('a3b', '几乎没有关系') + 0.4)), ob * k1)
        kd = ease(lin(t, HIT['dense1'] - 0.4, HIT['dense1'] + 0.2))
        label(cv, '=  航线上的客流密度', W / 2, 610, 48, GOLD, ob * kd, 'serif_black')
        s, o = pop(t, WT('a3b', '这个') - 0.2, 0.6)
        big(cv, '密', 860, 680, 120, a=o * ob * (1 - o4), scale=0.8 + 0.2 * s, grad=GOLDG, glow=1.0)
        source(cv, 'Caves, Christensen & Tretheway (1984), RAND Journal of Economics', ob * (1 - o4), y=1330)
        if t > T('a4') - 0.2:
            quote_card(cv, '巴菲特 · 2007 年股东信', ['“从莱特兄弟那天起，', '　持久的竞争优势，在这个', '　行业里就一直可望而不可及。”'], 90, 820, 990, o4, 40,
                       reveal=lin(t, T('a4') + 0.2, WT('a4', '可望而不可及', end=True)))
        return
    if t < T('a5') - 0.1:     # 春秋
        o = ease(lin(t, T('a4b') - 0.2, T('a4b') + 0.4))
        pic(cv, 'spring', 90, 330, 990, 760, o, 1.1, edge=TEAL, sat=0.8, warm=0.1, gain=0.8)
        label(cv, '那春秋航空凭什么赚钱？', W / 2, 840, 44, WHITE, o, 'serif_black')
        chip(cv, '一 · 只飞一种机型（A320）', W / 2, 950, ease(lin(t, WT('a4b', '一是') - 0.2, WT('a4b', '一是') + 0.3)), BLUE, 34)
        chip(cv, '二 · 密：客座率 91.5%', W / 2, 1050, ease(lin(t, WT('a4b', '二靠') - 0.2, WT('a4b', '二靠') + 0.3)), GOLD, 34)
        big(cv, '靠每一班坐得满，不靠公司大', W / 2, 1180, 50, a=ease(lin(t, WT('a4b', '它赚钱') - 0.3, WT('a4b', '它赚钱') + 0.2)), grad=GOLDG, glow=0.4)
        source(cv, '春秋航空 2025 年年报：A320 系列 134 架，客座率 91.53%', o, y=1330)
        cred(cv, ['spring'], o)
        return
    o = ease(lin(t, T('a5') - 0.2, T('a5') + 0.4))     # 台积电：巨额固定投入摊在最多的晶圆上
    pic(cv, 'tsmc_12b', 90, 330, 990, 680, o, 1.1, edge=GOLD, sat=0.7, warm=0.1, gain=0.75)
    label(cv, '台积电正好相反', W / 2, 750, 44, WHITE, o, 'serif_black')
    chip(cv, '一座先进晶圆厂：动辄上百亿美元', W / 2, 840, ease(lin(t, HIT['fab'] - 0.5, HIT['fab'] + 0.2)), GOLD, 32)
    oc = ease(lin(t, HIT['capex'] - 0.5, HIT['capex'] + 0.2))
    stat(cv, 300, 1000, '409', '亿美元', oc, size=96, usize=38, grad=GOLDG)
    label(cv, '2025 年资本开支', 300, 1080, 28, WHITE, oc, 'sans_bold')
    kw = ease(lin(t, WT('a6', '摊在') - 0.3, WT('a6', '分到的就最少', end=True)))
    dots(cv, 610, 930, 12, 5, 30, int(60 * kw), o, on=GOLD, r=10)
    label(cv, '摊在全球最多的代工晶圆上', W / 2, 1200, 40, GOLD_HI, kw, 'sans_black')
    source(cv, '台积电 2025 年第四季度法说会', oc, y=1330)
    cred(cv, ['tsmc_12b'], o)


# ── 04 · 前提二：比对手大 ──
def dc_map(cv, t, t0, t1, cx, cy, a, scale=1.0):
    """沃尔玛：门店围着配送中心一圈圈铺开（第二、三个配送中心依次长出来）"""
    k = lin(t, t0, t1); rng = np.random.default_rng(4)
    dcs = [(cx - 160 * scale, cy - 40 * scale), (cx + 170 * scale, cy - 120 * scale), (cx + 60 * scale, cy + 170 * scale)]
    Ls = layer(); Ld = layer(); Lr = layer()
    for j, (x, y) in enumerate(dcs):
        kj = clamp((k - j * 0.28) / 0.45)
        if kj <= 0: continue
        rect(Ld, x - 14, y - 14, x + 14, y + 14, r=3)
        n = int(26 * kj)
        for i in range(n):
            ang = rng.uniform(0, 2 * math.pi); rr = rng.uniform(40, 150) * scale
            p = (x + rr * math.cos(ang), y + rr * math.sin(ang)); circle(Ls, p, 6, fill=True)
            if i % 3 == 0: line(Lr, (x, y), p, 1)
        rng = np.random.default_rng(10 + j)
    stroke_layer(cv, Lr, GOLD, 0.35 * a); fill(cv, Ls, GOLD_HI, 0.9 * a); fill(cv, Ld, WHITE, 0.95 * a)


def sc_bigger(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    prem_nav(cv, 1, a, done=(0,))
    if t < T('b4') - 0.1:      # 光伏
        o = ease(lin(t, T('b2') - 0.2, T('b2') + 0.4))
        pic(cv, 'solar_wall', 90, 330, 990, 600, o, 1.2, edge=GOLD, sat=0.8, gain=0.8)
        names = ('隆基', '通威', '晶科', '天合')
        for i, n in enumerate(names):
            x = 220 + i * 213; k = ease(lin(t, WT('b2', n) - 0.2, WT('b2', n) + 0.5))
            L = layer(); rect(L, x - 60, 1010 - 300 * k, x + 60, 1010, r=8); fill(cv, L, (0.60, 0.66, 0.78), 0.9 * o)
            label(cv, n, x, 1050, 32, WHITE, o, 'sans_bold')
        label(cv, '谁也没比谁大出一截', W / 2, 650, 40, WHITE, ease(lin(t, WT('b2', '谁也没比谁') - 0.3, WT('b2', '谁也没比谁') + 0.2)), 'sans_black')
        oc = ease(lin(t, WT('b2', '产能远远超过需求') - 0.3, WT('b2', '产能远远超过需求') + 0.2)) * (1 - ease(lin(t, T('b3') - 0.2, T('b3') + 0.2)))
        chip(cv, '产品同质 · 一起扩产 · 产能 > 需求', W / 2, 1140, oc, (1.0, 0.65, 0.58), 32)
        om = ease(lin(t, WT('b2', '工信部') - 0.3, WT('b2', '工信部') + 0.2)) * (1 - ease(lin(t, T('b3') - 0.2, T('b3') + 0.2)))
        label(cv, '2025.7 工信部座谈：治理低价无序竞争', W / 2, 1230, 30, GOLD_HI, om, 'sans_bold')
        if t > T('b3') - 0.2:
            ol = ease(lin(t, HIT['solarloss'] - 0.5, HIT['solarloss'] + 0.2))
            label(cv, '都很大，就等于都不大', W / 2, 1140, 44, WHITE, ease(lin(t, T('b3') - 0.1, T('b3') + 0.3)), 'serif_black')
            stat(cv, W / 2, 1240, '≈ −298', '亿元', ol, col=RED, size=80, usize=36, grad=REDG)
        source(cv, '通威、隆基、天合 2025 年年报，晶科业绩快报；工信部 2025-07 座谈会', o, y=1330)
        cred(cv, ['solar_wall'], o, y=1380) if 'solar_wall' in CREDIT else None
        return
    if t < T('b7') - 0.1:      # 沃尔玛
        o = ease(lin(t, T('b4') - 0.2, T('b4') + 0.4))
        pic(cv, 'wmt_dc', 90, 330, 990, 560, o * 0.9, 1.15, edge=GOLD, sat=0.7, gain=0.7)
        label(cv, '沃尔玛：围着配送中心，一圈一圈往外铺', W / 2, 610, 32, WHITE, o, 'sans_bold')
        dc_map(cv, t, WT('b4', '小镇') - 0.3, WT('b4', '一圈一圈', end=True) + 1.5, W / 2, 800, o, 0.85)
        od = ease(lin(t, HIT['dense2'] - 0.4, HIT['dense2'] + 0.2)) * (1 - ease(lin(t, T('b6') - 0.3, T('b6'))))
        label(cv, '卡车一趟、一条广告：钱是固定的', W / 2, 1115, 32, WHITE, od, 'sans_bold')
        label(cv, '店越密，摊到每家店上越少', W / 2, 1185, 38, GOLD_HI, od, 'sans_black')
        big(cv, '密', 900, 760, 110, a=od, grad=GOLDG, glow=1.0)
        if t > T('b6') - 0.3:
            o6 = ease(lin(t, T('b6') - 0.2, T('b6') + 0.3)); kx = ease(lin(t, HIT['overtake'] - 0.8, HIT['overtake'] + 0.2))
            for j, (n, c) in enumerate((('西尔斯 · 全国规模更大', GREY), ('沃尔玛 · 区域里更密', GOLD))):
                y = 1080 + (j - kx * (1 if j else -1) * 1.0) * 0 + j * 80
                yy = 1115 + 70 * (j if kx < 0.5 else 1 - j)
                label(cv, n, W / 2, yy, 36, c, o6, 'sans_black')
            label(cv, '1990 年前后，沃尔玛成为全美第一', W / 2, 1265, 32, GOLD_HI, kx, 'sans_bold')
        source(cv, 'Holmes (2011) Econometrica；大英百科（1990 年沃尔玛超过西尔斯）', o, y=1330)
        cred(cv, ['wmt_dc'], o, y=1380)
        return
    o = ease(lin(t, T('b7') - 0.2, T('b7') + 0.4))
    label(cv, '规模要比的', W / 2, 520, 40, GREY, o, 'sans_bold')
    big(cv, '不是谁的总量最大', W / 2, 640, 64, a=o, color=WHITE, glow=0.1)
    strike(cv, W / 2, 640, 560, ease(lin(t, WT('b7', '而是') - 0.2, WT('b7', '而是') + 0.3)), o)
    ok = ease(lin(t, WT('b7', '客户所在') - 0.3, WT('b7', '客户所在') + 0.2))
    label(cv, '而是在客户所在的那个市场里', W / 2, 800, 40, WHITE, ok, 'sans_bold')
    big(cv, '比对手大、比对手密', W / 2, 930, 76, a=ease(lin(t, HIT['relative'] - 0.5, HIT['relative'] + 0.2)), grad=GOLDG, glow=0.6)


# ── 05 · 前提三：对手追不上 ──
def sc_catch(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    prem_nav(cv, 2, a, done=(0, 1))
    if t < T('c3') - 0.1:      # 航空：飞机能租
        o = ease(lin(t, T('c2') - 0.2, T('c2') + 0.4))
        pic(cv, 'csa_park', 90, 330, 990, 680, o, 1.25, cx=0.6, edge=GOLD, sat=0.6, gain=0.65)
        ol = ease(lin(t, HIT['lease'] - 0.5, HIT['lease'] + 0.2))
        stat(cv, W / 2, 800, '≈ 50%', '', ol, size=120, grad=GOLDG)
        label(cv, '全世界的客机，大约一半是租来的', W / 2, 900, 34, WHITE, ol, 'sans_bold')
        chip(cv, '飞机可以租', 330, 1010, ease(lin(t, WT('c2', '飞机可以租') - 0.2, WT('c2', '飞机可以租') + 0.3)), BLUE, 34)
        chip(cv, '机组可以招', 750, 1010, ease(lin(t, WT('c2', '机组可以招') - 0.2, WT('c2', '机组可以招') + 0.3)), BLUE, 34)
        big(cv, '规模来得快，也就挡不住谁', W / 2, 1160, 52, a=ease(lin(t, WT('c2', '规模来得快') - 0.3, WT('c2', '规模来得快') + 0.2)), color=WHITE, glow=0.2)
        source(cv, 'CAPA：全球商用飞机约 53% 为租赁（2024 年 2 月）', ol, y=1330)
        cred(cv, ['csa_park'], o)
        return
    if t < T('c5') - 0.1:      # 台积电对手 + 门槛
        o = ease(lin(t, T('c3') - 0.2, T('c3') + 0.4)); o4 = ease(lin(t, T('c4') - 0.2, T('c4') + 0.4)); x4 = ease(lin(t, T('c4') - 0.55, T('c4') - 0.2))
        label(cv, '全球晶圆代工收入份额 · 2026 年二季度', W / 2, 360, 30, WHITE, o * (1 - x4), 'sans_bold')
        rows = (('台积电', 0.725, GOLD), ('三星', 0.059, (0.70, 0.74, 0.82)), ('中芯国际', 0.054, (0.70, 0.74, 0.82)))
        for i, (n, v, c) in enumerate(rows):
            y = 450 + i * 90; k = ease(lin(t, T('c3') + 0.1 * i, T('c3') + 0.8 + 0.1 * i))
            label(cv, n, 120, y, 34, c, o * (1 - x4), 'sans_black', anchor='l')
            bar(cv, 290, y, 900, v / 0.8 * k, c, o * (1 - x4), 40)
            label(cv, '%.1f%%' % (v * 100), 960, y, 30, c, o * k * (1 - x4), 'oswald', anchor='r')
        oi = ease(lin(t, HIT['notyet'] - 0.6, HIT['notyet'] + 0.2)) * (1 - x4)
        label(cv, '英特尔：一年亏掉 103 亿美元，还没追上', W / 2, 760, 34, (1.0, 0.65, 0.58), oi, 'sans_black')
        oe = ease(lin(t, WT('c3', '工艺经验') - 0.3, WT('c3', '工艺经验') + 0.2)) * (1 - x4)
        chip(cv, '还有工艺经验 → 第 07 期', W / 2, 870, oe, TEAL, 30)
        if t > T('c4') - 0.2:
            L = layer(); rect(L, 180, 330, 900, 700, fill=False, w=6, r=10); stroke_layer(cv, L, GOLD, o4, glow=1.0)
            label(cv, '技术 + 资本的门槛', W / 2, 470, 48, GOLD, o4, 'serif_black')
            label(cv, '对手拿着钱，也一时追不上', W / 2, 560, 34, WHITE, o4, 'sans_bold')
            on = ease(lin(t, WT('c4', '没有这道门槛') - 0.3, WT('c4', '没有这道门槛') + 0.2))
            label(cv, '没有这道门槛的生意：', W / 2, 800, 36, (1.0, 0.65, 0.58), on, 'sans_black')
            steps = (('规模的好处全变成高利润', '全变成'), ('别人一看有钱赚', '有钱赚'), ('砸钱扩产', '扩产'), ('很快把规模追平', '追平'))
            for i, (s_, key) in enumerate(steps):
                oo = ease(lin(t, WT('c4', key) - 0.3, WT('c4', key) + 0.2)) * on; yy = 890 + i * 100
                chip(cv, s_, W / 2, yy, oo, (1.0, 0.65, 0.58), 30)
                if i and oo > 0:
                    L = layer(); arrow(L, (W / 2, yy - 68), (W / 2, yy - 38), 3, 9); stroke_layer(cv, L, GREY, oo)
        source(cv, '集邦咨询 TrendForce 2026 年二季度；英特尔 2025 财年 10-K', o * (1 - o4), y=1330)
        return
    if t < T('c8') - 0.1:      # Costco
        o = ease(lin(t, T('c5') - 0.2, T('c5') + 0.4))
        pic(cv, 'costco_int2', 90, 330, 990, 620, o, 1.1, edge=TEAL, sat=0.8, warm=0.1, gain=0.75)
        label(cv, 'Costco：省下的钱，大部分让给会员', W / 2, 670, 34, WHITE, o, 'sans_bold')
        o5 = ease(lin(t, WT('c5', '不到四千种') - 0.3, WT('c5', '不到四千种') + 0.2)) * (1 - ease(lin(t, T('c6') - 0.3, T('c6'))))
        stat(cv, 300, 820, '< 4000', '种', o5, size=80, usize=34, grad=TEALG, col=TEAL)
        label(cv, '每家店的商品', 300, 870, 26, GREY, o5, 'sans_med')
        oc = ease(lin(t, HIT['costco'] - 0.5, HIT['costco'] + 0.2)) * (1 - ease(lin(t, T('c6') - 0.3, T('c6'))))
        stat(cv, 780, 800, '≈ 11%', '', oc, size=80, grad=TEALG, col=TEAL)
        label(cv, '毛利率 · 2025 财年', 780, 870, 26, GREY, oc, 'sans_med')
        if t > T('c6') - 0.3:
            o6 = ease(lin(t, T('c6') - 0.3, T('c6') + 0.3)); c = (W / 2, 955)
            nodes = ('会员更多', '进货量更大', '采购价更低', '价格更低')
            L = layer(); circle(L, c, 150, 3); stroke_layer(cv, L, TEAL, 0.6 * o6)
            rot = (t - T('c6')) * 0.6
            for i, n in enumerate(nodes):
                ang = -math.pi / 2 + i * math.pi / 2
                oo = ease(lin(t, T('c6') + 0.6 * i, T('c6') + 0.6 * i + 0.4)) * o6
                chip(cv, n, c[0] + 300 * math.cos(ang), c[1] + 205 * math.sin(ang), oo, TEAL, 28)
            L = layer(); arc(L, c, 150, math.degrees(rot), math.degrees(rot) + 60, 6); stroke_layer(cv, L, GOLD_HI, o6, glow=1.2)
            label(cv, '规模经济分享', W / 2, 955, 30, GOLD, ease(lin(t, HIT['shared'] - 0.5, HIT['shared'] + 0.2)), 'sans_black')
            if t > T('c7') - 0.2:
                ow = ease(lin(t, HIT['wall'] - 0.5, HIT['wall'] + 0.2))
                big(cv, '追的代价太高 → 城墙', W / 2, 1258, 56, a=ow, grad=GOLDG, glow=0.7)
        source(cv, 'Costco 2025 财年 10-K；“规模经济分享”出自 Nick Sleep', o, y=1330)
        cred(cv, ['costco_int2'], o)
        return
    o = ease(lin(t, T('c8') - 0.2, T('c8') + 0.4))
    big(cv, '规模要守得住，通常有两条路', W / 2, 420, 54, a=o, color=WHITE, glow=0.2)
    for i, (n, d, c, key) in enumerate((('台积电', '门槛高到有钱也追不上', GOLD, '要么像台积电'), ('Costco', '省下的钱让给客户，对手追起来不划算', TEAL, '要么像Costco'))):
        y = 620 + i * 280; oo = ease(lin(t, WT('c8', key) - 0.3, WT('c8', key) + 0.2))
        card(cv, 110, y - 100, 970, y + 100, mix(c, INK, 0.85), 0.92 * oo, c, glow=0.5)
        label(cv, n, 170, y - 30, 48, c, oo, 'serif_black', anchor='l')
        label(cv, d, 170, y + 40, 32, WHITE, oo, 'sans_bold', anchor='l')


# ── 06 · 规模也会反过来伤人 ──
def sc_hurt(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    big(cv, '规模也会失效', W / 2, 330, 72, a=a, grad=REDG, glow=0.3)
    items = (('组织变慢', '芒格：规模最大的缺陷，是一变大，就有了官僚主义', 'f2', HIT['fail1']),
             ('需求一缩', '晶圆厂折旧照提，开工率一掉，每片成本往上走', 'f3', HIT['fail2']),
             ('技术换代', '新工艺、新渠道，绕开你的规模（电商绕开门店）', 'f4', HIT['fail3']))
    for i, (n, d, lid, th) in enumerate(items):
        s, o = pop(t, th - 0.4, 0.5); y = 540 + i * 250
        on = T(lid) - 0.2 <= t < (T(items[i + 1][2]) - 0.2 if i < 2 else 1e9)
        card(cv, 90, y - 100, 990, y + 100, (0.12, 0.07, 0.07) if on else (0.09, 0.09, 0.10), 0.92 * o, RED if on else GREY, glow=0.5 if on else 0.0)
        label(cv, '①②③'[i], 160, y - 30, 52, RED if on else GREY, o, 'sans_black')
        label(cv, n, 230, y - 30, 46, WHITE, o, 'serif_black', anchor='l')
        quote_block(cv, wrap(d, 22), 160, y + 36, 28, o * (1.0 if on else 0.7), 'sans_med', (0.88, 0.88, 0.90), 1.35)
    of = ease(lin(t, WT('f3', '固定成本越重') - 0.3, WT('f3', '固定成本越重') + 0.2)) * (1 - ease(lin(t, T('f4') - 0.3, T('f4'))))
    label(cv, '固定成本越重：好处越大，下滑时伤得也越重', W / 2, 1290, 32, GOLD_HI, of, 'sans_bold')


def scorecard(cv, t, x0, y0, rows, a, w=940, mx=300):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 27, GREY, o, 'sans_med', anchor='l')


# ── 07 · 中国考题 ──
def sc_china(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('g7') - 0.3:
        a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
        big(cv, '美团', W / 2, 300, 90, a=a, grad=GOLDG, glow=0.4)
        if t < T('g4') - 0.1:
            o = ease(lin(t, T('g2') - 0.2, T('g2') + 0.4))
            pic(cv, 'rider', 90, 400, 990, 800, o, 1.15, cy=0.45, edge=GOLD, sat=0.8, warm=0.15, gain=0.75)
            label(cv, '上一期的问题：留住美团的，会不会是规模？', W / 2, 860, 32, WHITE, o, 'sans_bold')
            o3 = ease(lin(t, T('g3') - 0.2, T('g3') + 0.3))
            chip(cv, '固定投入：调度系统 · 配送站点', W / 2, 970, ease(lin(t, WT('g3', '一笔是') - 0.2, WT('g3', '一笔是') + 0.3)), BLUE, 30)
            chip(cv, '密：订单越密，一趟顺路多送几单', W / 2, 1070, ease(lin(t, WT('g3', '另一笔') - 0.2, WT('g3', '另一笔') + 0.3)), GOLD, 30)
            big(cv, '密', 900, 470, 100, a=ease(lin(t, HIT['dense3'] - 0.4, HIT['dense3'] + 0.2)) * o3, grad=GOLDG, glow=1.0)
            cred(cv, ['rider'], o)
            return
        if t < T('g5') - 0.1:
            o = ease(lin(t, T('g4') - 0.2, T('g4') + 0.4))
            label(cv, '外卖份额', W / 2, 420, 40, WHITE, o, 'serif_black')
            k = ease(lin(t, WT('g4', '可补贴一来') - 0.2, WT('g4', '四十三')))
            for i, (n, v0, v1, c) in enumerate((('美团', 0.70, 0.43, GOLD), ('淘宝闪购', 0.20, 0.42, (1.0, 0.55, 0.35)))):
                y = 540 + i * 120; v = v0 + (v1 - v0) * k
                label(cv, n, 120, y, 36, c, o, 'sans_black', anchor='l')
                bar(cv, 330, y, 900, v, c, o, 44)
                label(cv, ('约 %d 成' % round(v * 10)) if k < 0.5 else '%d%%' % round(v * 100), 960, y, 30, c, o * (1.0 if (k > 0.5 or i == 0) else 0), 'sans_bold' if k < 0.5 else 'oswald', anchor='r')
            label(cv, '大战前：第三方按 GMV 估算' if k < 0.5 else '2026 年二季度：艾瑞咨询口径', W / 2, 800, 28, GREY, o, 'sans_med')
            oo = ease(lin(t, WT('g4', '其他机构') - 0.3, WT('g4', '其他机构') + 0.2))
            chip(cv, '其他机构：美团领先 8–11 个百分点（高盛 49/41 · 国信 52/41）', W / 2, 920, oo, GREY, 26)
            source(cv, '艾瑞咨询《2026 上半年外卖市场情况扫描报告》；雷峰网；高盛、国信证券估算', o, y=1330)
            return
        o = ease(lin(t, T('g5') - 0.2, T('g5') + 0.4))
        rows = (('摊得薄', '✓', '固定投入 + 订单密度在降成本', HIT['mt_q']),
                ('比对手大', '?', '差距被大大缩小', WT('g5', '比对手大')),
                ('对手追不上', '?', '只要肯花钱，规模短期能买到', HIT['buyable']))
        scorecard(cv, t, 70, 400, rows, o, w=940, mx=290)
        og = ease(lin(t, HIT['mt_profit'] - 0.5, HIT['mt_profit'] + 0.2))
        stat(cv, W / 2, 900, '+56.7', '亿元', og, size=100, usize=40, grad=TEALG, col=TEAL)
        label(cv, '2026 年二季度核心本地商业经营利润', W / 2, 985, 28, WHITE, og, 'sans_bold')
        label(cv, '公司表述：行业竞争趋于理性', W / 2, 1035, 26, GREY, og, 'sans_med')
        ok = ease(lin(t, WT('g6', '要看美团') - 0.3, WT('g6', '要看美团') + 0.2))
        big(cv, '守不守得住：局部的密度能否重新拉开', W / 2, 1170, 44, a=ok, grad=GOLDG, glow=0.3)
        source(cv, '美团 2026 年中期业绩（2026-08-28）', og, y=1330)
        return
    a = ease(lin(t, T('g7') - 0.3, T('g7') + 0.4))
    big(cv, '比亚迪', W / 2, 300, 90, a=a, grad=GOLDG, glow=0.4)
    if t < T('g9') - 0.1:
        pic(cv, 'byd_seal', 90, 390, 990, 700, a, 1.1, edge=GOLD, sat=0.8, gain=0.8)
        label(cv, '2025 年国内乘用车零售量', W / 2, 760, 30, WHITE, a, 'sans_bold')
        for i, (n, v, c) in enumerate((('比亚迪', 348.5, GOLD), ('吉利（第二）', 260.6, (0.70, 0.74, 0.82)))):
            y = 850 + i * 90; k = ease(lin(t, WT('g7', '三百四十八点五') - 0.3 + 0.4 * i, WT('g7', '三百四十八点五') + 0.5 + 0.4 * i))
            label(cv, n, 120, y, 32, c, a, 'sans_black', anchor='l')
            bar(cv, 330, y, 820, v / 360 * k, c, a, 40)
            label(cv, '%.1f 万' % v, 960, y, 28, c, a * k, 'sans_bold', anchor='r')
        o8 = ease(lin(t, T('g8') - 0.2, T('g8') + 0.3))
        chip(cv, '电池、芯片自己造：量撑得起，自建工厂才摊得薄', W / 2, 1060, o8, BLUE, 28)
        og = ease(lin(t, WT('g8', '放到全球') - 0.3, WT('g8', '放到全球') + 0.2))
        label(cv, '中国市场：前两个前提基本占着　·　全球：排在丰田、大众之后', W / 2, 1160, 26, GREY, og, 'sans_med')
        source(cv, '乘联会 2025 年厂商零售排名；2025 年全球车企销量（丰田 1132.5 万、大众约 898 万）', a, y=1330)
        cred(cv, ['byd_seal'], a)
        return
    o = ease(lin(t, T('g9') - 0.2, T('g9') + 0.4))
    rows = (('摊得薄', '✓', '销量撑起自建工厂的固定成本', T('g9')),
            ('比对手大', '✓', '中国市场：比第二名多近 90 万辆', T('g9') + 0.3),
            ('对手追不上', '?', '对手还在扩产，价格战还没停', HIT['byd_q']))
    scorecard(cv, t, 70, 420, rows, o, w=940, mx=290)
    big(cv, '这份成本优势，守得住吗？', W / 2, 960, 56, a=ease(lin(t, HIT['byd_q'] - 0.5, HIT['byd_q'] + 0.2)), color=WHITE, glow=0.2)


# ── 08 · 验证清单 ──
CHECKS = (('摊得薄', '固定成本占多大？产量翻倍，单位成本降多少？', GOLD),
          ('比对手大', '客户所在的市场里，比第二名大多少、成本低多少？', (0.55, 0.78, 0.98)),
          ('对手追不上', '最低有效规模占市场多少？省下的钱去了哪里？', TEAL),
          ('规模不经济', '管理变慢了吗？需求一缩，固定成本扛得住吗？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '规模经济验证清单', W / 2, 300, 72, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个前提 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 530 + i * 175
        card(cv, 70, y - 70, 1010, y + 70, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 24, 40, c, o, 'sans_black', anchor='l')
        label(cv, d, 190, y + 28, 26, WHITE, o, 'sans_med', anchor='l')
    ok = ease(lin(t, WT('k3', '最低有效规模') - 0.3, WT('k3', '最低有效规模') + 0.2)) * (1 - ease(lin(t, T('k4') - 0.3, T('k4'))))
    label(cv, '最低有效规模：单位成本降到最低，至少要做到的规模', W / 2, 1250, 26, GOLD_HI, ok, 'sans_bold')


# ── 09 · 答案 ──
FINAL_LINE = '三样都有，规模才是护城河'
FINAL_Y = (860, 990)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    label(cv, '规模大，为什么还不赚钱？', W / 2, 400, 40, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    big(cv, '规模大 ≠ 单位成本低', W / 2, 530, 64, a=o1, color=WHITE, glow=0.2)
    o2 = ease(lin(t, WT('z1', '单位成本低，也') - 0.3, WT('z1', '单位成本低，也') + 0.2))
    big(cv, '单位成本低 ≠ 护城河', W / 2, 640, 64, a=o2, color=(0.85, 0.85, 0.88), glow=0.1)
    for i, (n, _) in enumerate(PREMS):
        oo = ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2))
        chip(cv, n, 200 + i * 340, 760, oo, PCOL[i], 36)
    big(cv, FINAL_LINE, W / 2, FINAL_Y[1], 80, a=ease(lin(t, WT('z2', '三样都有') - 0.3, WT('z2', '三样都有') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))


TEALG = ((0.70, 0.98, 0.90), (0.30, 0.72, 0.64))


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)



# ═══════════════════════════ 编排 ═══════════════════════════
CLIPS = {}


def load_clips():
    pass


SC = [  # (start, end, fn)
    (0.0, T('o5') - 0.3, sc_air), (T('o5') - 0.3, T('o7') - 0.3, sc_fab), (T('o7') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('q1') - 0.3, sc_noodle), (T('q1') - 0.3, T('a1') - 0.3, sc_masters),
    (T('a1') - 0.3, T('b1') - 0.3, sc_spread), (T('b1') - 0.3, T('c1') - 0.3, sc_bigger), (T('c1') - 0.3, T('f1') - 0.3, sc_catch),
    (T('f1') - 0.3, T('g1') - 0.3, sc_hurt), (T('g1') - 0.3, T('k1') - 0.3, sc_china), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist),
    (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]
XF = 0.45   # 场景间交叉溶解
XF_END = 1.0
HARD = {HIT['title']}  # 硬切


def chapter_tag(cv, t):
    chs = tl.d['chapters']; cur = None
    for c in chs:
        if c['name'] and t >= c['start'] - 0.2: cur = c
    if not cur or t > HIT['logo'] - 0.3: return
    nxt = [c['start'] for c in chs if c['start'] > cur['start']] + [HIT['logo']]
    a = fade(t, cur['start'] - 0.2, nxt[0] - 0.2, 0.5, 0.4)
    label(cv, cur['name'], 56, 78, 32, GOLD, a, 'serif_semi', anchor='l')
    label(cv, cur['en'], 58, 122, 20, GREY, a * 0.85, 'corm_med', anchor='l', track=0.3)


# 字幕：按标点切成不超过 15 字的短句，按逐字时间戳显示
NOSUB = {'z2'}
PUN = '，。：；？！、'


def build_subs():
    out = []
    for s in tl.d['segs']:
        if s['id'] in NOSUB: continue
        tts, sub = s['text'], s['sub'].rstrip('。')
        def clauses(x):
            res = []; cur = ''
            for ch in x:
                cur += ch
                if ch in PUN: res.append(cur); cur = ''
            if cur: res.append(cur)
            return res
        cs, ss = clauses(tts), clauses(sub)
        if len(cs) == len(ss):
            pos = 0; starts = []
            for c in cs: starts.append(pos); pos += len(c)
            pairs = list(zip(ss, starts))
        else:
            pos = 0; pairs = []
            for c in ss: pairs.append((c, int(pos / len(sub) * len(tts)))); pos += len(c)
        # 合并短句
        def ln(x): return sum(0.55 if ch.isdigit() or ch in '.%' else 1 for ch in x.strip(PUN))
        merged = []; carry = None
        for i, (c, k) in enumerate(pairs):
            if carry: c, k = carry[0] + c, carry[1]; carry = None
            n1 = ln(c); n0 = ln(merged[-1][0]) if merged else 99
            sent_end = (not merged) or merged[-1][0][-1] in '。？！：'
            if n1 <= 4 and i + 1 < len(pairs) and sent_end and c[-1] in '，、':
                carry = (c, k); continue          # 句首短语：并到后一句
            if merged and not sent_end and ((n0 + n1 <= 14) or (n1 <= 3 and n0 + n1 <= 18)):
                merged[-1] = (merged[-1][0] + c, merged[-1][1])
            elif merged and n1 <= 3 and n0 + n1 <= 18:
                merged[-1] = (merged[-1][0] + c, merged[-1][1])
            else: merged.append((c, k))
        if carry: merged.append(carry)
        for i, (c, k) in enumerate(merged):
            t0 = s['start'] + s['chars'][min(k, len(s['chars']) - 1)][1] - 0.08
            t1 = (s['start'] + s['chars'][merged[i + 1][1]][1] - 0.1) if i + 1 < len(merged) else s['start'] + s['speech'][1] + 0.25
            txt = c.strip('，。：；、 ')
            if txt: out.append((t0, t1, txt))
    for i in range(len(out) - 1):  # 不重叠
        if out[i][1] > out[i + 1][0] - 0.05: out[i] = (out[i][0], out[i + 1][0] - 0.05, out[i][2])
    return out


SUBS = build_subs()


def subtitle(cv, t):
    for t0, t1, s in SUBS:
        if t0 - 0.04 <= t <= t1:
            a = ease(lin(t, t0 - 0.04, t0 + 0.1)) * (1 - ease(lin(t, t1 - 0.1, t1)))
            n = sum(0.55 if ch.isdigit() or ch in '.%' else 1 for ch in s)
            size = 52 if n <= 16 else int(52 * 16 / n)
            w = text_w(s, 'sans_bold', size) + 70
            L = layer(); rect(L, W / 2 - w / 2, SUB_Y - 46, W / 2 + w / 2, SUB_Y + 46, r=14); fill(cv, L, (0, 0, 0), 0.42 * a)
            text(cv, s, W / 2, SUB_Y, 'sans_bold', size, WHITE, alpha=a, shadow=0.5)


def render(fi):
    t = fi / FPS; cv = np.zeros((H, W, 3), np.float32)
    act = []
    for s0, s1, fn in SC:
        xf0 = XF_END if s0 == HIT['logo'] else XF; xf1 = XF_END if s1 == HIT['logo'] else XF
        lead = 0 if s0 in HARD else xf0 / 2; tail = 0 if s1 in HARD else xf1 / 2
        if s0 - lead <= t < s1 + tail:
            w = 1.0
            if t < s0 + lead and lead: w = min(w, ease((t - (s0 - lead)) / (2 * lead)))
            if t > s1 - tail and tail: w = min(w, 1 - ease((t - (s1 - tail)) / (2 * tail)))
            act.append((w, fn))
    tot = sum(w for w, _ in act) or 1
    import engine as _e
    for w, fn in act:
        _e.CUR_W = w / tot if len(act) > 1 else w
        if _e.REC is not None: _e.SCENE_START = [len(_e.REC), len(_e.TXT_INK)]
        tmp = np.zeros_like(cv); fn(tmp, t); cv += tmp * _e.CUR_W
    _e.CUR_W = 1.0
    chapter_tag(cv, t)
    finish(cv, fi)
    subtitle(cv, t)
    if t < HIT['logo'] - 0.2: HUD.draw(cv, t)
    if t < 0.35: cv *= ease(t / 0.35)
    return cv


def to8(cv): return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[2]; load_clips()
    if mode == 'still':
        for x in sys.argv[3:]:
            t = float(x)
            try: cv2.imwrite(os.path.join(WORK, 'still_%06.2f.png' % t), to8(render(int(round(t * FPS))))[..., ::-1]); print('still', t)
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
    elif mode == 'audit':   # python3 src/video.py WORK audit t0 t1 step out.json：记录版面，找重叠
        import engine as _e
        t0, t1, step, out = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]; res = []
        for t in np.arange(t0, t1, step):
            _e.REC = []; _e.GMASK = np.zeros((H, W), np.float32); _e.TXT_INK = []
            render(int(round(t * FPS)))
            hits = []
            for s_, x0, y0, m, a in _e.TXT_INK:      # 文字字形落在描边图形上的像素
                h, w = m.shape; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
                if xb <= xa or yb <= ya: continue
                mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; g = _e.GMASK[ya:yb, xa:xb] > 0.3
                n = int((mm & g).sum()); tot = int(mm.sum())
                if a >= 0.35 and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
