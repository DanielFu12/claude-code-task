"""《人人都知道，为什么没人愿意多付钱？｜品牌护城河》全部分镜（1080×1920 · 30fps）。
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


# ═══════════════════════════ 第 05 期 · 品牌护城河 · 竖版分镜 ═══════════════════════════

PREMS = (('愿意多付', '同样的东西，肯为你多付一点'), ('反复回来', '买得够多，多付才能积少成多'), ('对手抢不走', '维护的钱，远少于对手从零造一份'))
PCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
COKE = (0.92, 0.22, 0.20); PEPSI = (0.30, 0.52, 0.95)


def prem_nav(cv, active, a, y=250, done=()):
    """三个前提的固定导航条（03–05 段顶部）"""
    for i, (n, _) in enumerate(PREMS):
        x = 200 + i * 340; on = i == active; ok = i in done; c = PCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 150, y - 32, x + 150, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 32 if on else 28, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def quote_card(cv, who, lines, x0, y0, x1, a, size=40, col=GOLD, reveal=1.0):
    h = 90 + len(lines) * size * 1.5
    card(cv, x0, y0, x1, y0 + h, (0.08, 0.08, 0.10), 0.9 * a, col, glow=0.3)
    label(cv, who, x0 + 36, y0 + 44, 26, col, a, 'sans_bold', anchor='l')
    quote_block(cv, lines, x0 + 36, y0 + 92 + size * 0.5, size, a, 'serif_semi', WHITE, 1.5, reveal=reveal)
    return y0 + h


def kv(cv, k, v, y, a, col=GOLD, vsize=60, x=W / 2):
    """一行：小标签 + 大数字（数字用 Oswald，单位用黑体）"""
    label(cv, k, x, y - 58, 28, GREY, a, 'sans_bold')
    num, unit = v
    stat(cv, x, y + 8, num, unit, a, col=col, size=vsize, usize=int(vsize * 0.42))


def cup(cv, x, y, a, tagtxt=None, col=WHITE, glow_=0.0):
    """一只简笔杯子，可贴标签"""
    L = layer(); poly(L, [(x - 70, y - 110), (x - 52, y + 110), (x + 52, y + 110), (x + 70, y - 110)], 4)
    stroke_layer(cv, L, (0.85, 0.86, 0.90), a, glow=0.3)
    L = layer(); fpoly(L, [(x - 62, y - 50), (x - 50, y + 104), (x + 50, y + 104), (x + 62, y - 50)]); fill(cv, L, (0.30, 0.13, 0.08), 0.9 * a)
    if tagtxt:
        card(cv, x - 64, y - 6, x + 64, y + 46, col, 0.95 * a, None, r=8)
        label(cv, tagtxt, x, y + 20, 26, WHITE, a, 'sans_black')
        if glow_ > 0:
            L = layer(); circle(L, (x, y), 150, 3); stroke_layer(cv, L, col, glow_ * a, glow=1.4)


def brain(cv, x, y, a, lit=0.0, col=COKE):
    """简笔大脑侧影，海马体位置可点亮"""
    L = layer()
    poly(L, [(x - 150, y + 20), (x - 140, y - 60), (x - 90, y - 115), (x - 10, y - 135), (x + 70, y - 120), (x + 130, y - 80),
             (x + 155, y - 10), (x + 140, y + 60), (x + 90, y + 95), (x + 20, y + 100), (x - 40, y + 120), (x - 110, y + 90)], 4, closed=True)
    arc(L, (x - 30, y - 20), 60, 200, 320, 3); arc(L, (x + 50, y + 10), 50, 160, 300, 3); line(L, (x + 20, y + 100), (x + 30, y + 160), 4)
    stroke_layer(cv, L, (0.75, 0.77, 0.82), a, glow=0.3)
    if lit > 0:
        L = layer(); circle(L, (x + 10, y + 40), 30, fill=True); fill(cv, L, col, 0.9 * lit * a)
        L = layer(); circle(L, (x + 10, y + 40), 56, 3); stroke_layer(cv, L, col, 0.8 * lit * a, glow=1.6, add=True)


def scorecard(cv, t, x0, y0, rows, a, w=940, mx=300):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 27, GREY, o, 'sans_med', anchor='l')


def pct_bar(cv, y, name, v, col, a, k=1.0, x0=330, x1=860, lo=-6, hi=6, fmt='%+.1f%%'):
    """以 0 为中线的涨跌条"""
    xm = x0 + (x1 - x0) * (-lo) / (hi - lo)
    label(cv, name, 120, y, 34, WHITE, a, 'sans_black', anchor='l')
    L = layer(); line(L, (xm, y - 34), (xm, y + 34), 2); stroke_layer(cv, L, GREY, 0.6 * a)
    vv = v * k; xe = xm + (x1 - x0) * vv / (hi - lo)
    if abs(xe - xm) > 2:
        L = layer(); rect(L, min(xm, xe), y - 20, max(xm, xe), y + 20, r=8); fill(cv, L, col, 0.95 * a)
    label(cv, fmt % v if abs(v) > 0.05 else '持平', 980, y, 36, col, a * ease(k), 'oswald' if abs(v) > 0.05 else 'sans_black', anchor='r')


# ── 引子 · 可口可乐 ──
def sc_coke(cv, t):
    bg(cv, t, (0.07, 0.05, 0.05))
    a = ease(lin(t, 0.0, 0.8))
    o2 = ease(lin(t, T('o2') - 0.3, T('o2') + 0.3)); x1 = 1 - ease(lin(t, T('o2') - 0.8, T('o2') - 0.35))
    full(cv, 'coke_ad', t, 0.0, T('o2'), a * max(0, 1 - 2 * o2), sat=0.8, warm=0.1, gain=0.28)
    full(cv, 'coolers', t, T('o2') - 0.3, T('o3'), a * max(0, 2 * o2 - 1), sat=0.75, warm=0.1, gain=0.42)
    shade(cv, 0.45, 0.85, 0.2)
    o1 = a * x1
    big(cv, '可口可乐', W / 2, 330, 84, a=o1, grad=((1.0, 0.55, 0.5), (0.85, 0.15, 0.15)), glow=0.4)
    label(cv, '伯克希尔 · 1988–1994 年买入', W / 2, 430, 32, WHITE, o1, 'sans_bold')
    s, o = pop(t, WT('o1', '十三亿美元') - 0.3, 0.5)
    kv(cv, '总成本', ('13', '亿美元'), 600, o * o1)
    s, ob = pop(t, WT('o1', '四亿股') - 0.3, 0.5)
    kv(cv, '如今的股数', ('4', '亿股'), 800, ob * o1, col=WHITE)
    s, od = pop(t, HIT['dividend'] - 0.4, 0.5)
    kv(cv, '2025 年分到的股息', ('8.16', '亿美元'), 1020, od * o1, col=GOLD_HI, vsize=80)
    label(cv, '≈ 当初买入成本的 63%', W / 2, 1130, 34, GOLD, ease(lin(t, WT('o1', '六成多') - 0.3, WT('o1', '六成多') + 0.2)) * o1, 'sans_bold')
    source(cv, '伯克希尔 2022 年股东信；2025 年每股股息 2.04 美元 × 4 亿股（自算）', o1, y=1330)
    if o2 > 0.01:
        label(cv, '2025 年 · 可口可乐', W / 2, 420, 40, WHITE, o2, 'serif_black')
        pct_bar(cv, 640, '价格', 4.0, GOLD, o2, ease(lin(t, HIT['coke_up'] - 0.4, HIT['coke_up'] + 0.4)))
        pct_bar(cv, 800, '销量', 0.0, TEAL, o2, ease(lin(t, WT('o2', '全球销量') - 0.2, WT('o2', '全球销量') + 0.5)))
        label(cv, '涨了价，销量基本没掉', W / 2, 1000, 46, GOLD_HI, ease(lin(t, WT('o2', '基本没掉') - 0.3, WT('o2', '基本没掉') + 0.2)), 'sans_black')
        source(cv, '可口可乐 2025 年全年业绩：价格与产品结构（price/mix）+4%，全球单位箱销量持平', o2, y=1330)
    cred(cv, ['coke_ad'], a * max(0, 1 - 2 * o2)); cred(cv, ['coolers'], a * max(0, 2 * o2 - 1))


# ── 引子 · 卡夫亨氏 ──
def sc_khc(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o3') - 0.3, T('o3') + 0.4))
    o4 = ease(lin(t, T('o4') - 0.3, T('o4') + 0.3)); xo4 = min(1, 2 * o4); o4 = max(0, 2 * o4 - 1)
    pic(cv, 'heinz_shelf', 90, 230, 990, 760, a * (1 - xo4), 1.05, cy=0.4, edge=GOLD, sat=0.85, gain=0.85)
    if xo4 < 0.99:
        o3 = a * (1 - xo4)
        label(cv, '卡夫亨氏旗下', W / 2, 840, 34, GREY, o3, 'sans_bold')
        for i, (n, w_) in enumerate((('卡夫芝士通心粉', '卡夫芝士'), ('亨氏番茄酱', '亨氏番茄酱'), ('奥斯卡·梅尔热狗', '奥斯卡'))):
            chip(cv, n, W / 2, 940 + i * 100, ease(lin(t, WT('o3', w_) - 0.2, WT('o3', w_) + 0.3)) * o3, GOLD, 34)
        label(cv, '在美国几乎人人都知道', W / 2, 1250, 40, WHITE, ease(lin(t, WT('o3', '人人都知道') - 0.3, WT('o3', '人人都知道') + 0.2)) * o3, 'sans_black')
    if o4 > 0.01:
        label(cv, '2025 年 · 卡夫亨氏', W / 2, 360, 40, WHITE, o4, 'serif_black')
        pct_bar(cv, 500, '价格', 0.7, GOLD, o4, ease(lin(t, WT('o4', '百分之零点七') - 0.3, WT('o4', '百分之零点七') + 0.4)))
        pct_bar(cv, 640, '量', -4.1, RED, o4, ease(lin(t, HIT['khc_down'] - 0.4, HIT['khc_down'] + 0.4)))
        s, o = pop(t, WT('o4', '九十三亿美元') - 0.3, 0.5)
        stat(cv, W / 2, 860, '−93', '亿美元', o, col=RED, size=120, usize=48, grad=REDG)
        label(cv, '全年计提的减值', W / 2, 960, 30, WHITE, o, 'sans_bold')
        s, ow = pop(t, HIT['writedown'] - 0.4, 0.5)
        chip(cv, '伯克希尔为这笔投资减记约 38 亿美元', W / 2, 1100, ow, GOLD, 32)
        source(cv, '卡夫亨氏 2025 年业绩（量 / 结构 −4.1%）；伯克希尔 2025 年二季报', o4, y=1330)
    cred(cv, ['heinz_shelf'], a * (1 - xo4))


def sc_contrast(cv, t):
    bg(cv, t, (0.07, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.4))
    q = ease(lin(t, WT('o6', '差别在哪') - 0.35, WT('o6', '差别在哪') + 0.2)); qs = ease(lin(t, WT('o6', '差别在哪') - 0.8, WT('o6', '差别在哪') - 0.4))
    pic(cv, 'coolers', 0, 160, W // 2 - 4, 1260, a * (1 - 0.7 * q), 1.3, cx=0.75, sat=0.6, warm=0.05, gain=0.45)
    pic(cv, 'heinz_shelf', W // 2 + 4, 160, W, 1260, a * (1 - 0.7 * q), 1.3, cx=0.35, sat=0.6, gain=0.45)
    L = layer(); line(L, (W / 2, 160), (W / 2, 1260), 3); stroke_layer(cv, L, GOLD, 0.8 * a * (1 - qs), glow=1.2)
    o1 = ease(lin(t, WT('o5', '一个涨了价') - 0.2, WT('o5', '一个涨了价') + 0.3)) * (1 - qs)
    label(cv, '可口可乐', W / 4, 520, 54, WHITE, o1, 'serif_black')
    label(cv, '涨了价', W / 4, 640, 36, GREY, o1, 'sans_bold')
    label(cv, '顾客照买', W / 4, 710, 46, GOLD, o1, 'sans_black')
    o2 = ease(lin(t, WT('o5', '一个几乎') - 0.2, WT('o5', '一个几乎') + 0.3)) * (1 - qs)
    label(cv, '卡夫亨氏', W * 3 / 4, 520, 54, WHITE, o2, 'serif_black')
    label(cv, '几乎没涨价', W * 3 / 4, 640, 36, GREY, o2, 'sans_bold')
    label(cv, '顾客还在流失', W * 3 / 4, 710, 46, (1.0, 0.62, 0.55), o2, 'sans_black')
    big(cv, '差别在哪？', W / 2, CY - 40, 110, a=q, grad=GOLDG, glow=0.5)
    oq = ease(lin(t, WT('o6', '这一期') - 0.3, WT('o6', '这一期') + 0.2))
    label(cv, '这一期，我们就来回答', W / 2, CY + 110, 40, GREY, oq, 'serif_semi', track=0.1)
    cred(cv, ['coolers', 'heinz_shelf'], a * (1 - q))


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.35)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 720 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    k = ease(lin(u, 0.0, 1.0))
    L = layer(); rect(L, W / 2 - 490, CY - 420, W / 2 + 490, CY + 340, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '人人都知道，', W / 2, CY - 240, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '为什么没人愿意多付钱？', W / 2, CY - 95, 76, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '品牌护城河', W / 2, CY + 100, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'BRAND AS A MOAT', W / 2, CY + 190, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 05 期', W / 2, CY + 250, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 一杯可乐的实验 ──
def sc_cola(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('p1') - 0.3, T('p1') + 0.5))
    if t < T('p5') - 0.1:
        x4 = 1 - ease(lin(t, T('p5') - 0.5, T('p5') - 0.1))
        if t < T('p2') - 0.1:
            pic(cv, 'coke_pepsi', 240, 250, 840, 1050, a, 1.0, cy=0.45, edge=GOLD, sat=0.9, gain=0.85)
            label(cv, '2004 年 · 美国贝勒医学院', W / 2, 1120, 34, WHITE, a, 'sans_bold')
            label(cv, '67 人做可乐口味测试 · 一部分人做脑部扫描', W / 2, 1185, 30, GREY, a, 'sans_med')
            source(cv, 'McClure 等（2004），Neuron 44(2)', a, y=1330); cred(cv, ['coke_pepsi'], a, y=1380)
            return
        o2 = ease(lin(t, T('p2') - 0.2, T('p2') + 0.3)) * x4
        r1 = ease(lin(t, HIT['blind'] - 0.3, HIT['blind'] + 0.2)); r2 = ease(lin(t, WT('p2', '第二轮') - 0.3, WT('p2', '第二轮') + 0.2))
        label(cv, '第一轮：不标牌子', 300, 330, 32, WHITE, o2 * r1 * (1 - 0.5 * r2), 'sans_bold')
        cup(cv, 200, 520, o2 * r1 * (1 - 0.5 * r2)); cup(cv, 400, 520, o2 * r1 * (1 - 0.5 * r2))
        label(cv, '?', 300, 700, 44, GREY, o2 * r1 * (1 - 0.5 * r2), 'sans_black')
        label(cv, '第二轮：同一种可乐', 780, 330, 32, WHITE, o2 * r2, 'sans_bold')
        lab = ease(lin(t, HIT['label'] - 0.3, HIT['label'] + 0.2))
        p3 = ease(lin(t, T('p3') - 0.2, T('p3') + 0.2)); pep = ease(lin(t, WT('p3', '换成') - 0.3, WT('p3', '换成') + 0.2))
        tg = '可口可乐' if pep < 0.5 else '百事'; tc = COKE if pep < 0.5 else PEPSI
        sw = abs(pep - 0.5) * 2
        lit = ease(lin(t, HIT['coke_lab'] - 0.5, HIT['coke_lab'] + 0.1)) * (1 - pep)
        cup(cv, 680, 520, o2 * r2 * sw, tg if lab > 0.5 else None, tc, lit)
        cup(cv, 880, 520, o2 * r2 * sw)
        if p3 > 0.01:
            brain(cv, W / 2, 900, p3 * x4, lit, COKE)
            o_c = p3 * (1 - pep) * x4
            label(cv, '更喜欢标了“可口可乐”的那一杯', W / 2, 1110, 36, COKE, o_c * ease(lin(t, WT('p3', '大家明显') - 0.2, WT('p3', '大家明显') + 0.3)), 'sans_black')
            label(cv, '和记忆有关的区域（海马体）亮了起来', W / 2, 1180, 30, WHITE, o_c * lit, 'sans_bold')
            o_p = pep * x4
            label(cv, '标“百事”：选择几乎没有变化', W / 2, 1110, 36, PEPSI, o_p * ease(lin(t, HIT['pepsi'] - 0.4, HIT['pepsi'] + 0.2)), 'sans_black')
            o4 = ease(lin(t, T('p4') - 0.2, T('p4') + 0.3)) * x4
            label(cv, '两个牌子都人人都知道，只有一个改变了选择', W / 2, 1250, 30, GOLD_HI, o4 * ease(lin(t, WT('p4', '只有一个') - 0.3, WT('p4', '只有一个') + 0.2)), 'sans_bold')
        source(cv, 'McClure 等（2004），Neuron 44(2)：可口可乐标签显著改变偏好，百事标签无影响', o2, y=1330)
        return
    of = ease(lin(t, T('p5') - 0.2, T('p5') + 0.4))
    up = ease(lin(t, T('p7') - 0.4, T('p7') + 0.2))
    om = ease(lin(t, HIT['memory'] - 0.4, HIT['memory'] + 0.2)) * (1 - min(1, 2 * up))
    big(cv, '品牌不在瓶子里，在顾客的记忆里', W / 2, 380, 50, a=om, grad=GOLDG, glow=0.4)
    ofm = ease(lin(t, HIT['formula'] - 0.3, HIT['formula'] + 0.3))
    y = 620 - 300 * max(0, 2 * up - 1)
    label(cv, '品牌多赚的钱', W / 2, y - 80, 40, WHITE, ofm, 'serif_black')
    parts = (('每次多付的一点', GOLD, '每次多付'), ('× 回头买的次数', PCOL[1], '回头买的次数'), ('− 让顾客记住你的钱', TEAL, '再减去'))
    for i, (s_, c, key) in enumerate(parts):
        oo = ease(lin(t, WT('p5', key) - 0.3, WT('p5', key) + 0.2)) * ofm
        label(cv, ('= ' if i == 0 else '') + s_, W / 2, y + 10 + i * 78, 44, c, oo, 'sans_black')
    o6 = ease(lin(t, T('p6') - 0.2, T('p6') + 0.3)) * (1 - up)
    label(cv, '（多付，也可以是同样的价钱，顾客先选你）', W / 2, y + 270, 28, GREY, o6, 'sans_med')
    if t < T('p7') - 0.4: return
    for i, (n, d) in enumerate(PREMS):
        s, o = pop(t, HIT['prem%d' % i] - 0.15, 0.45); yy = 620 + i * 160; c = PCOL[i]
        card(cv, 90, yy - 62, 990, yy + 62, mix(c, INK, 0.86), 0.92 * o, c, r=16, glow=0.5)
        label(cv, '①②③'[i], 160, yy, 50, c, o, 'sans_black')
        label(cv, n, 230, yy - 22, 44, c, o, 'serif_black', anchor='l')
        label(cv, d, 230, yy + 28, 28, WHITE, o, 'sans_med', anchor='l')
    o8 = ease(lin(t, T('p8') - 0.2, T('p8') + 0.3))
    big(cv, '只是人人都知道，一个都保证不了', W / 2, 1150, 46, a=o8, color=WHITE, glow=0.2)
    source(cv, '公式与三个前提为本片归纳（综合 Helmer《7 Powers》品牌力）', of, y=1330)


# ── 02 · 芒格与巴菲特 ──
def sc_masters(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('q1') - 0.3, T('q1') + 0.4))
    q5 = ease(lin(t, T('q5') - 0.2, T('q5') + 0.4))
    if t < T('q3') - 0.2:
        pic(cv, 'munger', 290, 230, 790, 700, a, 1.0, cy=0.35, edge=GOLD, sat=0.7, gain=0.85)
        label(cv, '芒格 · 1996 · 思想实验', W / 2, 745, 28, GOLD, a, 'sans_bold')
        label(cv, '1884 年的亚特兰大：200 万美元 → 2 万亿美元的饮料生意', W / 2, 820, 28, WHITE, a * ease(lin(t, WT('q1', '一八八四年') - 0.3, WT('q1', '一八八四年') + 0.2)), 'sans_med')
        oq = ease(lin(t, T('q2') - 0.3, T('q2') + 0.3))
        quote_card(cv, '芒格：条件反射', ['“‘可口可乐’这个名字和包装，是刺激；', '　买下它、喝下去，是我们想要的反应。”'], 70, 900, 1010, oq, 34,
                   reveal=lin(t, WT('q2', '可口可乐') - 0.2, WT('q2', '反应', end=True)))
        source(cv, '芒格《Practical Thought About Practical Thought?》（1996，收入《穷查理宝典》）', a, y=1330)
        cred(cv, ['munger'], a, y=1380)
        return
    ob = ease(lin(t, T('q3') - 0.3, T('q3') + 0.3)) * (1 - min(1, 2 * q5))
    pic(cv, 'buffett_2015', 90, 230, 525, 650, ob, 1.15, cy=0.3, edge=GOLD, sat=0.7, gain=0.85)
    kq = ease(lin(t, T('q4') - 0.3, T('q4') + 0.2)); xkq = min(1, 2 * kq); kq = max(0, 2 * kq - 1)
    pic(cv, 'sees', 555, 230, 990, 650, ob * (1 - xkq) * ease(lin(t, WT('q3', '喜诗糖果') - 0.3, WT('q3', '喜诗糖果') + 0.2)), 1.1, edge=GOLD, sat=0.8, gain=0.85)
    pic(cv, 'kirkland', 555, 230, 990, 650, ob * kq, 1.1, edge=TEAL, sat=0.8, gain=0.85)
    label(cv, '巴菲特', 307, 690, 28, GOLD, ob, 'sans_bold')
    label(cv, '最得意的投资之一：喜诗糖果', 772, 690, 26, GOLD, ob * (1 - ease(lin(t, T('q4') - 0.7, T('q4') - 0.4))), 'sans_bold')
    label(cv, 'Costco 自有品牌：科克兰', 772, 690, 26, TEAL, ob * ease(lin(t, T('q4') - 0.35, T('q4') + 0.1)), 'sans_bold')
    s, oo = pop(t, HIT['overpaid'] - 0.4, 0.5)
    big(cv, '“买卡夫，付多了。”', W / 2, 800, 60, a=oo * (1 - min(1, 2 * q5)), grad=REDG, glow=0.3)
    label(cv, '2019 年', W / 2, 870, 26, GREY, oo * (1 - min(1, 2 * q5)), 'sans_med')
    o4 = ease(lin(t, T('q4') - 0.2, T('q4') + 0.3)) * (1 - min(1, 2 * q5))
    label(cv, '零售商自己的品牌，在跟生产商的品牌抢生意', W / 2, 950, 30, WHITE, o4, 'sans_bold')
    k = ease(lin(t, WT('q4', '一年卖') - 0.3, HIT['kirkland']))
    for i, (n, v, c, s_) in enumerate((('科克兰', 390, TEAL, '390 亿美元'), ('卡夫亨氏全部品牌', 263, (0.70, 0.74, 0.82), '约 263 亿美元'))):
        yy = 1060 + i * 80
        label(cv, n, 90, yy, 30, c, o4, 'sans_black', anchor='l')
        bar(cv, 380, yy, 800, v / 400 * k, c, o4, 36)
        label(cv, s_, 990, yy, 26, c, o4 * k, 'sans_bold', anchor='r')
    source(cv, '巴菲特 2019 年 CNBC 访谈（据报道）；两者均为 2018 年销售额', a * (1 - min(1, 2 * q5)), y=1330)
    cred(cv, ['buffett_2015', 'kirkland' if kq > 0.5 else 'sees'], ob, y=1400)
    if q5 > 0.01:
        big(cv, '两件事并不矛盾', W / 2, 760, 72, a=max(0, 2 * q5 - 1), color=WHITE, glow=0.2)
        oh = ease(lin(t, HIT['reconcile'] - 0.4, HIT['reconcile'] + 0.2))
        label(cv, '品牌能不能成为护城河，要看三个前提', W / 2, 880, 38, GOLD, oh, 'sans_black')
        for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), 200 + i * 340, 1020, oh, PCOL[i], 30)


# ── 03 · 前提一：愿意多付 ──
def sc_pay(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    prem_nav(cv, 0, a)
    if t < T('a5') - 0.2:
        x5 = 1 - ease(lin(t, T('a5') - 0.6, T('a5') - 0.2))
        pic(cv, 'sees_in', 90, 330, 990, 640, a * x5, 1.1, cy=0.5, edge=GOLD, sat=0.85, warm=0.15, gain=0.8)
        label(cv, '喜诗糖果', 130, 600, 40, WHITE, a * x5, 'serif_black', anchor='l')
        o2 = ease(lin(t, T('a2') - 0.2, T('a2') + 0.3)) * x5
        label(cv, '1972', 520, 700, 40, GREY, o2, 'oswald'); label(cv, '2007', 820, 700, 40, GOLD, o2 * ease(lin(t, WT('a2', '到二零零七年') - 0.3, WT('a2', '到二零零七年') + 0.2)), 'oswald')
        rows = (('销量', '1600 万磅', '3100 万磅', WT('a2', '三千一百万磅')), ('销售额', '3000 万美元', '3.83 亿美元', HIT['sees_rev']),
                ('每磅价格', '约 1.9 美元', '约 12.4 美元', HIT['price66']), ('税前利润', '不到 500 万', '8200 万美元', WT('a3', '八千二百万')))
        for i, (n, v0, v1, ts) in enumerate(rows):
            yy = 790 + i * 92; o0 = ease(lin(t, (T('a2') if i < 2 else T('a3')) - 0.1, (T('a2') if i < 2 else T('a3')) + 0.3)) * x5
            label(cv, n, 120, yy, 32, WHITE, o0, 'sans_black', anchor='l')
            label(cv, v0, 520, yy, 30, GREY, o0, 'sans_bold')
            o1 = ease(lin(t, ts - 0.3, ts + 0.2)) * x5
            label(cv, v1, 820, yy, 34, GOLD_HI if i == 2 else GOLD, o1, 'sans_black')
        s, o6 = pop(t, HIT['price66'] - 0.3, 0.5)
        chip(cv, '每磅价格 ×6.6　·　同期物价 ×5　·　销量照样涨', W / 2, 1190, o6 * x5 * (1 - ease(lin(t, T('a4') - 0.3, T('a4')))), GOLD, 30)
        o4 = ease(lin(t, T('a4') - 0.2, T('a4') + 0.3)) * x5
        quote_card(cv, '巴菲特 · 2010', ['“评估一门生意，最重要的就是定价权。”'], 70, 1135, 1010, o4, 32)
        source(cv, '伯克希尔 2007 年股东信；每磅价格按销售额 ÷ 销量估算；美国 CPI 1972→2007 约 5 倍' if o4 < 0.5 else '2010 年接受美国金融危机调查委员会访谈', o2, y=1330)
        cred(cv, ['sees_in'], a * x5 * (1 - o4), y=1380)
        return
    o5 = ease(lin(t, T('a5') - 0.2, T('a5') + 0.3)); x6 = 1 - ease(lin(t, T('a6') - 0.4, T('a6')))
    pic(cv, 'heinz_shelf', 90, 340, 990, 860, o5 * x6, 1.0, edge=GOLD, sat=0.9, gain=0.9)
    label(cv, '卡夫亨氏：和超市自有品牌摆在同一排货架上', W / 2, 920, 32, WHITE, o5 * x6, 'sans_bold')
    s, op = pop(t, WT('a5', '百分之八十五') - 0.3, 0.5)
    stat(cv, W / 2, 1060, '85', '%', op * x6, col=GOLD, size=110, usize=56)
    label(cv, '的美国消费者觉得自有品牌不比大牌差', W / 2, 1150, 30, WHITE, op * x6, 'sans_bold')
    source(cv, '麦肯锡消费者调查（NBC 报道引用）；卡夫亨氏 2025 年全年业绩', o5 * x6, y=1330)
    cred(cv, ['heinz_shelf'], o5 * x6, y=1380)
    o6 = ease(lin(t, T('a6'), T('a6') + 0.4))
    big(cv, '知道你 ≠ 愿意为你多付', W / 2, 520, 62, a=o6, color=WHITE, glow=0.2)
    label(cv, '顾客肯多付，是因为觉得“值”', W / 2, 650, 40, GOLD, ease(lin(t, HIT['worth'] - 0.4, HIT['worth'] + 0.2)), 'sans_black')
    for i, (n, key) in enumerate((('送礼要体面', '送礼'), ('入口要放心', '入口'), ('从小吃到大的熟悉', '从小'))):
        chip(cv, n, W / 2, 800 + i * 110, ease(lin(t, WT('a6', key) - 0.2, WT('a6', key) + 0.3)), GOLD, 36)
    source(cv, '对应 Helmer《7 Powers》品牌力的两个来源：情感联想、降低不确定性', o6, y=1330)


# ── 04 · 前提二：反复回来 ──
def sc_back(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    prem_nav(cv, 1, a, done=(0,))
    if t < T('b3') - 0.2:
        o2 = ease(lin(t, T('b2') - 0.3, T('b2') + 0.3))
        pic(cv, 'coolers', 90, 340, 990, 800, a, 1.05, edge=PCOL[1], sat=0.85, warm=0.1, gain=0.8)
        label(cv, '每次多付的一点 × 买的次数', W / 2, 870, 36, WHITE, a * (1 - o2), 'sans_bold')
        s, o = pop(t, HIT['servings'] - 0.4, 0.5)
        stat(cv, W / 2, 960, '22', '亿多份 / 天', o, col=PCOL[1], size=110, usize=46)
        label(cv, '可口可乐公司的饮料（公司口径）', W / 2, 1050, 28, GREY, o, 'sans_med')
        label(cv, '伸手就拿，几乎不比较', W / 2, 1150, 42, GOLD_HI, ease(lin(t, WT('b2', '伸手就拿') - 0.3, WT('b2', '伸手就拿') + 0.2)), 'sans_black')
        cred(cv, ['coolers'], a, y=1380)
        return
    if t < T('b5') - 0.2:
        o3 = ease(lin(t, T('b3') - 0.3, T('b3') + 0.3)); x4 = 1 - ease(lin(t, T('b4') - 0.4, T('b4')))
        pic(cv, 'newcoke', 120, 340, 380, 840, o3 * x4, 1.0, edge=COKE, sat=0.95, gain=0.95)
        label(cv, '1985 · “新可乐”', 700, 380, 40, WHITE, o3 * x4, 'serif_black')
        for i, (d, s_, ts) in enumerate((('4 月 23 日', '换配方，推出新可乐', HIT['newcoke']), ('6 月', '热线一天约 1500 个电话', HIT['calls']), ('7 月 11 日', '老配方回来了', HIT['back']))):
            yy = 500 + i * 120; oo = ease(lin(t, ts - 0.4, ts + 0.2)) * o3 * x4
            label(cv, d, 460, yy - 20, 30, COKE if i < 2 else GOLD, oo, 'sans_black', anchor='l')
            label(cv, s_, 460, yy + 22, 28, WHITE, oo, 'sans_med', anchor='l')
        k = ease(lin(t, HIT['calls'] - 0.6, HIT['calls'] + 0.3))
        for i, (n, v) in enumerate((('此前', 400), ('6 月', 1500))):
            yy = 920 + i * 70
            label(cv, n, 120, yy, 28, GREY if i == 0 else COKE, o3 * x4, 'sans_bold', anchor='l')
            bar(cv, 260, yy, 860, v / 1600 * (k if i else 1), GREY if i == 0 else COKE, o3 * x4, 32)
            label(cv, '%d 个 / 天' % v, 990, yy, 26, GREY if i == 0 else COKE, o3 * x4 * (k if i else 1), 'sans_bold', anchor='r')
        s, ob = pop(t, WT('b3', '七十九天') - 0.3, 0.5)
        stat(cv, W / 2, 1140, '79', '天', ob * x4, col=GOLD, size=90, usize=44)
        source(cv, '可口可乐公司官网历史页；History.com', o3 * x4, y=1330)
        cred(cv, ['newcoke'], o3 * x4, y=1380)
        o4 = ease(lin(t, T('b4') - 0.2, T('b4') + 0.3))
        big(cv, '公司改的是配方，', W / 2, 640, 62, a=o4, color=WHITE, glow=0.2)
        big(cv, '顾客守的是记忆', W / 2, 760, 70, a=ease(lin(t, HIT['memory2'] - 0.4, HIT['memory2'] + 0.2)), grad=GOLDG, glow=0.5)
        label(cv, '品牌活在顾客的脑子里，连公司自己都不能随便改', W / 2, 900, 30, GREY, ease(lin(t, WT('b4', '品牌活在') - 0.3, WT('b4', '品牌活在') + 0.2)), 'sans_bold')
        return
    o5 = ease(lin(t, T('b5') - 0.2, T('b5') + 0.3))
    label(cv, '也有买得少、品牌照样很强的东西', W / 2, 480, 38, WHITE, o5, 'sans_bold')
    label(cv, '比如第 01 期讲的身份象征：每一次多付得多', W / 2, 560, 32, GREY, o5, 'sans_med')
    om = ease(lin(t, HIT['multiply'] - 0.4, HIT['multiply'] + 0.2))
    for i, (n, c) in enumerate((('多付的一点', GOLD), ('×', WHITE), ('次数', PCOL[1]))):
        label(cv, n, W / 2 + (i - 1) * 300, 760, 56 if i != 1 else 64, c, om, 'serif_black')
    label(cv, '两项相乘，才是品牌的账', W / 2, 900, 40, GOLD_HI, om, 'sans_black')


# ── 05 · 前提三：对手抢不走 ──
def sc_take(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    prem_nav(cv, 2, a, done=(0, 1))
    if t < T('c6') - 0.2:
        x5 = 1 - ease(lin(t, T('c5') - 0.5, T('c5') - 0.1))
        oq = ease(lin(t, WT('c1', '能不能从零造一个品牌') - 0.3, WT('c1', '能不能从零造一个品牌') + 0.2)) * (1 - ease(lin(t, T('c2') - 0.3, T('c2'))))
        big(cv, '对手肯砸钱，', W / 2, CY - 60, 60, a=oq, color=WHITE, glow=0.2)
        big(cv, '能不能从零造一个品牌？', W / 2, CY + 50, 60, a=oq, color=WHITE, glow=0.2)
        o2 = ease(lin(t, T('c2') - 0.2, T('c2') + 0.3)) * x5
        big(cv, '恒大冰泉', W / 2, 400, 80, a=o2, color=(0.55, 0.78, 0.98), glow=0.3)
        label(cv, '2013 年 11 月：恒大足球拿下亚冠，第二天上市', W / 2, 500, 30, WHITE, o2, 'sans_bold')
        label(cv, '几乎一夜之间，人人都知道', W / 2, 570, 34, GOLD, o2 * ease(lin(t, HIT['eg_famous'] - 0.4, HIT['eg_famous'] + 0.2)), 'sans_black')
        o3 = ease(lin(t, T('c3') - 0.2, T('c3') + 0.3)) * x5
        for i, (n, v, c, ts) in enumerate((('累计投入（到 2014 年底）', ('55.4', '亿元'), WHITE, WT('c3', '五十五点四亿')),
                                          ('2014 年实际销售（原定目标 100 亿元）', ('10.9', '亿元'), GOLD, WT('c3', '十点九亿')),
                                          ('2014 年亏损', ('−23.7', '亿元'), RED, HIT['eg_loss']))):
            yy = 720 + i * 150; oo = ease(lin(t, ts - 0.4, ts + 0.2)) * o3
            label(cv, n, W / 2, yy - 50, 28, GREY, oo, 'sans_bold')
            stat(cv, W / 2, yy + 10, v[0], v[1], oo, col=c, size=70, usize=32)
        o4 = ease(lin(t, T('c4') - 0.2, T('c4') + 0.3)) * x5
        chip(cv, '上市时一瓶四五元　·　常见瓶装水两元', W / 2, 1150, o4, GOLD, 30)
        label(cv, '2016 年，连同粮油、乳业一起卖掉', W / 2, 1240, 30, WHITE, o4 * ease(lin(t, HIT['eg_sold'] - 0.5, HIT['eg_sold'] + 0.2)), 'sans_bold')
        source(cv, '恒大 2014 年全年业绩发布会（界面新闻）；2016-09-28 公告；售价据报道', o2, y=1330)
        xb = ease(lin(t, T('c5b') - 0.5, T('c5b') - 0.1))
        o5 = ease(lin(t, T('c5') - 0.2, T('c5') + 0.3)) * (1 - xb)
        label(cv, '亏钱的原因不止一个', W / 2, 420, 34, GREY, o5, 'sans_bold')
        label(cv, '比如价钱比常见的瓶装水贵出一倍多', W / 2, 480, 32, GREY, o5, 'sans_med')
        o5m = ease(lin(t, WT('c5', '钱能买来知名度') - 0.3, WT('c5', '钱能买来知名度') + 0.2)) * (1 - xb)
        big(cv, '钱能买来知名度，', W / 2, 640, 62, a=o5m, color=WHITE, glow=0.2)
        big(cv, '买不来习惯', W / 2, 780, 86, a=ease(lin(t, HIT['habit'] - 0.4, HIT['habit'] + 0.2)) * (1 - xb), grad=GOLDG, glow=0.6)
        label(cv, '顾客一次又一次伸手去拿的习惯', W / 2, 900, 32, GREY, o5m, 'sans_bold')
        ob = xb * ease(lin(t, T('c5b') - 0.2, T('c5b') + 0.3))
        if ob > 0.003:
            big(cv, '反过来看', W / 2, 420, 44, a=ob, color=GREY, glow=0.1)
            big(cv, '这正是老牌子的护城河', W / 2, 540, 58, a=ob, grad=GOLDG, glow=0.5)
            oh = ease(lin(t, WT('c5b', '顾客的习惯') - 0.3, WT('c5b', '顾客的习惯') + 0.2)) * ob
            card(cv, 120, 650, 960, 790, mix(GOLD, INK, 0.86), 0.92 * oh, GOLD, glow=0.3)
            label(cv, '顾客的习惯，早就攒在它们那里', W / 2, 720, 36, WHITE, oh, 'sans_black')
            oc = ease(lin(t, HIT['oldmoat'] - 0.6, HIT['oldmoat'] + 0.1)) * ob
            card(cv, 120, 850, 960, 990, mix(RED, INK, 0.86), 0.92 * oc, RED, glow=0.3)
            label(cv, '对手砸下 55.4 亿元，也没能抢走', W / 2, 920, 36, (1.0, 0.70, 0.62), oc, 'sans_black')
        return
    if t < T('c8') - 0.2:
        o6 = ease(lin(t, T('c6') - 0.2, T('c6') + 0.3)); x7 = 1 - ease(lin(t, T('c7') - 0.4, T('c7')))
        big(cv, '真正的品牌，是时间攒出来的', W / 2, 400, 54, a=o6 * x7, grad=GOLDG, glow=0.3)
        for i, (n, y0, y1, c, s_, key) in enumerate((('可口可乐', 1886, 2025, COKE, '一百多年', '可口可乐卖了'), ('喜诗糖果', 1921, 1972, GOLD, '家族攒了五十年', '喜诗的口碑'))):
            yy = 600 + i * 190; k = ease(lin(t, WT('c6', key) - 0.2, WT('c6', key) + 1.2)) * o6 * x7
            label(cv, n, 120, yy - 50, 34, c, o6 * x7, 'sans_black', anchor='l')
            L = layer(); line(L, (120, yy + 10), (960, yy + 10), 2); stroke_layer(cv, L, GREY, 0.5 * o6 * x7)
            xa = 120 + 840 * (y0 - 1880) / 150; xb = 120 + 840 * (y0 - 1880 + (y1 - y0) * k) / 150
            L = layer(); rect(L, xa, yy - 4, max(xa + 2, xb), yy + 24, r=8); fill(cv, L, c, 0.95 * o6 * x7)
            label(cv, '%d' % y0, xa, yy + 60, 26, GREY, o6 * x7, 'oswald')
            label(cv, s_, 960, yy - 50, 30, c, k, 'sans_bold', anchor='r')
        o7 = ease(lin(t, T('c7') - 0.2, T('c7') + 0.3))
        pic(cv, 'sees', 90, 340, 990, 700, o7, 1.05, edge=GOLD, sat=0.85, gain=0.85)
        label(cv, '想把喜诗开到美国东部，试了很多办法，都没成功', W / 2, 770, 30, WHITE, o7, 'sans_bold')
        quote_card(cv, '巴菲特 · 2023 年股东大会（据报道）', ['“我们有一个了不起的品牌，可它走不出去；', '　人们对它的那份感情，只属于某些地方。”'], 70, 840, 1010, o7, 32,
                   reveal=lin(t, WT('c7', '我们有') - 0.2, WT('c7', '某些地方', end=True)))
        cred(cv, ['sees'], o7, y=1380)
        return
    o8 = ease(lin(t, T('c8') - 0.2, T('c8') + 0.3)); x9 = 1 - ease(lin(t, T('c9') - 0.4, T('c9')))
    label(cv, '手握现成的好品牌，花钱都没法复制到新地方', W / 2, 420, 32, WHITE, o8 * x9, 'sans_bold')
    label(cv, '对手想从零造一个，只会更难', W / 2, 490, 36, GOLD, o8 * x9 * ease(lin(t, WT('c8', '对手想') - 0.3, WT('c8', '对手想') + 0.2)), 'sans_black')
    s, ot = pop(t, HIT['tcd'] - 0.4, 0.5)
    card(cv, 110, 600, 970, 900, mix(TEAL, INK, 0.85), 0.92 * ot * x9, TEAL, glow=0.5)
    big(cv, '时间压缩不经济', W / 2, 700, 64, a=ot * x9, grad=TEALG, glow=0.4)
    label(cv, '有些资产只能靠时间攒，花再多钱也压缩不了时间', W / 2, 800, 28, WHITE, ot * x9, 'sans_med')
    source(cv, 'Dierickx & Cool（1989），Management Science 35(12)', ot * x9, y=1330)
    o9 = ease(lin(t, T('c9'), T('c9') + 0.4))
    big(cv, '品牌要守得住：', W / 2, 640, 60, a=o9, color=WHITE, glow=0.2)
    label(cv, '维护它的钱，远远少于对手从零造一个的钱', W / 2, 770, 36, TEAL, o9, 'sans_black')


# ── 06 · 品牌也会失效 ──
def sc_fade(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    big(cv, '品牌也会失效', W / 2, 330, 72, a=a, grad=REDG, glow=0.3)
    items = (('渠道换了主人', '货架、搜索结果由别人安排，自有品牌就在旁边，比价只要一眼', 'f2', HIT['fail1']),
             ('透支信任', '一次质量事故，毁掉几十年攒下的“放心”（2008 年三鹿，不到半年被宣告破产）', 'f3', HIT['fail2']),
             ('顾客变了', '口味、健康观念一变，熟悉变过时；新一代没有那份记忆', 'f4', HIT['fail3']))
    for i, (n, d, lid, th) in enumerate(items):
        s, o = pop(t, th - 0.4, 0.5); y = 540 + i * 260
        on = T(lid) - 0.2 <= t < (T(items[i + 1][2]) - 0.2 if i < 2 else 1e9)
        card(cv, 90, y - 105, 990, y + 105, (0.12, 0.07, 0.07) if on else (0.09, 0.09, 0.10), 0.92 * o, RED if on else GREY, glow=0.5 if on else 0.0)
        label(cv, '①②③'[i], 160, y - 40, 52, RED if on else GREY, o, 'sans_black')
        label(cv, n, 230, y - 40, 46, WHITE, o, 'serif_black', anchor='l')
        quote_block(cv, wrap(d, 24), 160, y + 26, 28, o * (1.0 if on else 0.7), 'sans_med', (0.88, 0.88, 0.90), 1.35)


# ── 07 · 中国考题 ──
def sc_china(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('g6') - 0.3:
        a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
        o1 = ease(lin(t, T('g1') - 0.3, T('g1') + 0.3)) * (1 - ease(lin(t, T('g2') - 0.3, T('g2'))))
        big(cv, '带着三个前提，看两家中国公司', W / 2, CY - 60, 54, a=o1, color=WHITE, glow=0.2)
        for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), 200 + i * 340, CY + 80, o1, PCOL[i], 30)
        o2 = ease(lin(t, T('g2'), T('g2') + 0.4))
        big(cv, '东鹏饮料', W / 2, 300, 84, a=o2, grad=GOLDG, glow=0.4)
        if t < T('g4') - 0.2:
            pic(cv, 'dongpeng', 90, 380, 990, 700, o2, 1.0, edge=GOLD, sat=0.85, gain=0.85)
            label(cv, '2025 年 · 国内能量饮料 · 东鹏特饮的份额（尼尔森 IQ）', W / 2, 760, 28, WHITE, o2, 'sans_bold')
            for i, (n, v, c, ts) in enumerate((('销售额份额', 38.3, GOLD, HIT['dp_share']), ('销量份额', 51.6, TEAL, WT('g2', '按销量算')))):
                yy = 850 + i * 90; k = ease(lin(t, ts - 0.4, ts + 0.5))
                label(cv, n, 100, yy, 30, c, o2, 'sans_black', anchor='l')
                bar(cv, 330, yy, 850, v / 100 * k, c, o2, 38)
                label(cv, '%.1f%%' % v, 990, yy, 32, c, o2 * k, 'oswald', anchor='r')
            label(cv, '营收 208.75 亿元 · 净利润 44.15 亿元', W / 2, 1050, 30, GREY, o2 * ease(lin(t, WT('g2', '公司全年') - 0.3, WT('g2', '公司全年') + 0.2)), 'sans_bold')
            o3 = ease(lin(t, T('g3') - 0.2, T('g3') + 0.3))
            label(cv, '销量份额 > 销售额份额：卖得比同行便宜', W / 2, 1150, 34, GOLD_HI, o3, 'sans_black')
            label(cv, '更大的瓶、更低的价 · 司机、工人', W / 2, 1220, 28, WHITE, o3, 'sans_med')
            source(cv, '尼尔森 IQ（东鹏 2025 年年报披露）；东鹏饮料 2025 年年报', o2, y=1330)
            cred(cv, ['dongpeng'], o2, y=1380)
            return
        o4 = ease(lin(t, T('g4') - 0.2, T('g4') + 0.3))
        rows = (('反复回来', '✓', '从销量看，基本做到了', WT('g4', '反复回来')),
                ('愿意多付', '?', '还没被检验：赢在便宜，不在溢价', HIT['dp_q']),
                ('对手抢不走', '?', '靠品牌，还是靠渠道？', T('g5')))
        scorecard(cv, t, 70, 400, rows, o4, w=940, mx=290)
        o5 = ease(lin(t, T('g5') - 0.2, T('g5') + 0.3))
        for i, (n, key) in enumerate((('420 多万个终端', '四百二十多万'), ('50 多万台冰柜', '五十多万'), ('渠道返利', '渠道返利'))):
            chip(cv, n, 200 + i * 340, 860, ease(lin(t, WT('g5', key) - 0.2, WT('g5', key) + 0.3)), BLUE, 28)
        s, orb = pop(t, HIT['rebate'] - 0.4, 0.5)
        stat(cv, W / 2, 1010, '+70', '%', orb, col=ORANGE, size=100, usize=50, grad=ORANGEG)
        label(cv, '2026 年一季度末，应付渠道返利和折扣余额（同比）', W / 2, 1100, 28, WHITE, orb, 'sans_bold')
        label(cv, '公司解释：市场竞争加剧、新品促销加码', W / 2, 1160, 26, GREY, ease(lin(t, WT('g5', '公司的解释') - 0.3, WT('g5', '公司的解释') + 0.2)), 'sans_med')
        source(cv, '东鹏 2025 年半年报、年度业绩交流会；2026 年一季报（虎嗅、36 氪）', o5, y=1330)
        return
    a = ease(lin(t, T('g6') - 0.3, T('g6') + 0.4))
    big(cv, '飞科', W / 2, 300, 90, a=a, grad=GOLDG, glow=0.4)
    if t < T('g8') - 0.2:
        label(cv, '电动剃须刀，几乎人人都知道', W / 2, 400, 32, WHITE, a, 'sans_bold')
        o6 = ease(lin(t, WT('g6', '主动收缩') - 0.3, WT('g6', '主动收缩') + 0.3))
        chip(cv, '2024 年：主品牌收缩低价产品 → 往中高端走', W / 2, 510, o6, GOLD, 30)
        chip(cv, '性价比市场交给子品牌博锐', W / 2, 610, ease(lin(t, WT('g6', '博锐') - 0.3, WT('g6', '博锐') + 0.3)), BLUE, 30)
        chip(cv, '电商平台上，难找 150 元以下的飞科剃须刀', W / 2, 710, ease(lin(t, HIT['flyco'] - 0.5, HIT['flyco'] + 0.2)), GOLD, 30)
        o7 = ease(lin(t, T('g7') - 0.2, T('g7') + 0.3))
        for i, (n, v, c, ts) in enumerate((('营收', '−18%', RED, HIT['fk_down']), ('净利润', '少了一半多', RED, WT('g7', '净利润')), ('销售费用 / 营收', '三成多', ORANGE, WT('g7', '销售费用')))):
            yy = 860 + i * 100; oo = ease(lin(t, ts - 0.3, ts + 0.2)) * o7
            label(cv, n, 150, yy, 32, WHITE, oo, 'sans_black', anchor='l')
            label(cv, v, 930, yy, 40, c, oo, 'sans_black', anchor='r')
        label(cv, '2024 年', 150, 790, 26, GREY, o7, 'sans_med', anchor='l')
        label(cv, '公司：双品牌调整的过渡期 + 消费环境变化', W / 2, 1200, 28, GREY, ease(lin(t, WT('g7', '公司把') - 0.3, WT('g7', '公司把') + 0.2)), 'sans_med')
        source(cv, '飞科电器 2024 年年报；新京报（2025-05）；销售费用 14.86 亿 ÷ 营收 41.47 亿（自算）', a, y=1330)
        return
    o8 = ease(lin(t, T('g8') - 0.2, T('g8') + 0.3))
    label(cv, '2025 年', W / 2, 420, 34, GREY, o8, 'sans_bold')
    for i, (n, v, c, ts) in enumerate((('营收', '−6.9%', RED, WT('g8', '百分之六点九')), ('净利润', '+11.8%', TEAL, HIT['fk_up']))):
        x = 300 + i * 480; s, oo = pop(t, ts - 0.4, 0.5)
        label(cv, n, x, 520, 34, WHITE, oo, 'sans_black')
        label(cv, v, x, 620, 76, c, oo, 'oswald')
    label(cv, '收入少了，利润反而多了', W / 2, 740, 38, WHITE, ease(lin(t, WT('g8', '收入少了') - 0.3, WT('g8', '收入少了') + 0.2)), 'sans_black')
    s, oe = pop(t, HIT['exam'] - 0.4, 0.5)
    card(cv, 110, 830, 970, 1180, mix(GOLD, INK, 0.86), 0.92 * oe, GOLD, glow=0.5)
    label(cv, '一场“愿意多付”的考试', W / 2, 900, 44, GOLD, oe, 'serif_black')
    label(cv, '价格往上走，愿意跟上来的顾客有多少？', W / 2, 990, 30, WHITE, oe, 'sans_bold')
    label(cv, '花在维护品牌上的钱，能不能降下来？', W / 2, 1060, 30, WHITE, oe, 'sans_bold')
    label(cv, '还要再看几年', W / 2, 1130, 28, GREY, oe, 'sans_med')
    source(cv, '飞科电器 2025 年年报', o8, y=1330)


# ── 08 · 验证清单 ──
CHECKS = (('愿意多付', '比同类贵多少？提价以后，销量掉了多少？', GOLD),
          ('反复回来', '顾客多久买一次？复购率有多高？', (0.55, 0.78, 0.98)),
          ('对手抢不走', '留住一个顾客的钱，比对手抢一个少多少？停掉广告和返利，还回来吗？', TEAL),
          ('风险', '渠道在换主人吗？透支信任了吗？新一代还认吗？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '品牌护城河验证清单', W / 2, 300, 68, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个前提 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 25), 190, y + 22, 25, o, 'sans_med', WHITE, 1.3)


# ── 09 · 答案 ──
FINAL_LINE = '三样都有，品牌才是护城河'
FINAL_Y = (860, 990)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    label(cv, '人人都知道，为什么没人愿意多付钱？', W / 2, 400, 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    big(cv, '知名度：让人知道你', W / 2, 530, 62, a=o1, color=(0.85, 0.85, 0.88), glow=0.1)
    o2 = ease(lin(t, WT('z1', '品牌，是') - 0.3, WT('z1', '品牌，是') + 0.2))
    big(cv, '品牌：让人愿意为你多付钱', W / 2, 640, 62, a=o2, color=WHITE, glow=0.2)
    for i, (n, _) in enumerate(PREMS):
        oo = ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2))
        chip(cv, n, 200 + i * 340, 780, oo, PCOL[i], 36)
    big(cv, FINAL_LINE, W / 2, FINAL_Y[1], 70, a=ease(lin(t, WT('z2', '三样都有') - 0.3, WT('z2', '三样都有') + 0.2)), grad=GOLDG, glow=0.7)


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
    (0.0, T('o3') - 0.3, sc_coke), (T('o3') - 0.3, T('o5') - 0.3, sc_khc), (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('q1') - 0.3, sc_cola), (T('q1') - 0.3, T('a1') - 0.3, sc_masters),
    (T('a1') - 0.3, T('b1') - 0.3, sc_pay), (T('b1') - 0.3, T('c1') - 0.3, sc_back), (T('c1') - 0.3, T('f1') - 0.3, sc_take),
    (T('f1') - 0.3, T('g1') - 0.3, sc_fade), (T('g1') - 0.3, T('k1') - 0.3, sc_china), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist),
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


def scene_weights(t):
    """场景转场不交叠：上一个场景先在交界前淡出到底色，下一个场景在交界后再淡入。
    同一时刻最多只有一个场景可见，新旧画面的文字、图形不会叠在一起。"""
    act = []
    for s0, s1, fn in SC:
        xf0 = XF_END if s0 == HIT['logo'] else XF; xf1 = XF_END if s1 == HIT['logo'] else XF
        lead = 0 if s0 in HARD else xf0 / 2; tail = 0 if s1 in HARD else xf1 / 2
        if s0 <= t < s1:
            w = 1.0
            if lead and t < s0 + lead: w = min(w, ease((t - s0) / lead))
            if tail and t > s1 - tail: w = min(w, 1 - ease((t - (s1 - tail)) / tail))
            act.append((w, fn))
    return act


def draw_scenes(cv, t):
    import engine as _e
    act = scene_weights(t); tot = sum(w for w, _ in act)
    if tot < 0.999:                      # 转场中途：露出统一的深色底
        b = np.zeros_like(cv); bg(b, t); cv += b * (1 - tot)
    for w, fn in act:
        _e.CUR_W = w
        if _e.REC is not None: _e.SCENE_START = [len(_e.REC), len(_e.TXT_INK)]
        tmp = np.zeros_like(cv); fn(tmp, t); cv += tmp * w
    _e.CUR_W = 1.0


def render(fi):
    t = fi / FPS; cv = np.zeros((H, W, 3), np.float32)
    draw_scenes(cv, t)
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
                if a >= _e.AUD_MIN and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
