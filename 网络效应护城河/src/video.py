"""《为什么人越多，产品反而越有价值？｜网络效应》全部分镜（1080×1920 · 30fps）。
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



# ═══════════════════════════ 第 06 期 · 网络效应 · 竖版分镜 ═══════════════════════════

PREMS = (('互相有用', '另一头的人，真能给你带来价值'), ('圈子够密', '你在乎的人，有多少在里面'), ('很难两头用', '走不开，对手就要撬一整圈'))
PCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
WXG = (0.40, 0.82, 0.48)        # 微信：绿色
BIKE = (0.98, 0.62, 0.22)       # 单车：橙色
_RNG = np.random.default_rng(6)
NET = [(float(x), float(y)) for x, y in zip(_RNG.uniform(-1, 1, 160), _RNG.uniform(-1, 1, 160)) if x * x + y * y < 1][:90]


def prem_nav(cv, active, a, y=250, done=()):
    """三个前提的固定导航条（03–05 段顶部）"""
    for i, (n, _) in enumerate(PREMS):
        x = 200 + i * 340; on = i == active; ok = i in done; c = PCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 155, y - 32, x + 155, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 31 if on else 27, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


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


def scorecard(cv, t, x0, y0, rows, a, w=940, mx=300):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 27, GREY, o, 'sans_med', anchor='l')


def ring_pts(n, cx, cy, r, rot=-90):
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)), cy + r * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]


def phone_net(cv, n, cx, cy, r, a, k=1.0, col=GOLD, dot=None, lw=None):
    """n 部电话放在圆上，两两连线；k 控制连线出现的比例"""
    if a <= 0.003: return
    pts = ring_pts(n, cx, cy, r) if n > 1 else [(cx, cy)]
    if n >= 2:
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        m = int(len(pairs) * k + 0.999); L = layer()
        w = lw or (3 if n <= 12 else 1)
        for i, j in pairs[:m]: line(L, pts[i], pts[j], w, 0.35 if n > 12 else 1.0)
        stroke_layer(cv, L, col, (0.40 if n > 12 else 0.85) * a, glow=0.3 if n > 12 else 0.5)
    d = dot or (16 if n <= 12 else 6)
    if n == 1: d = 22
    L = layer()
    for p in pts: circle(L, p, d, fill=True)
    fill(cv, L, WHITE, 0.95 * a)


def web(cv, cx, cy, rx, ry, n, a, col=WXG, center=True, link=2.6):
    """一张不规则的关系网：n 个点（取自 NET），近邻相连；中心点是“你”"""
    if a <= 0.003: return
    n = max(0, min(n, len(NET)))
    pts = [(cx + x * rx, cy + y * ry) for x, y in NET[:n]]
    L = layer(); thr = link * (rx * ry / max(1, len(NET))) ** 0.5
    for i in range(n):
        for j in range(i + 1, n):
            if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < thr: line(L, pts[i], pts[j], 2)
        if center and math.hypot(pts[i][0] - cx, pts[i][1] - cy) < thr * 1.6: line(L, (cx, cy), pts[i], 2)
    stroke_layer(cv, L, col, 0.55 * a, glow=0.4)
    L = layer()
    for p in pts: circle(L, p, 7, fill=True)
    fill(cv, L, mix(col, WHITE, 0.4), 0.95 * a)
    if center:
        L = layer(); circle(L, (cx, cy), 16, fill=True); fill(cv, L, GOLD_HI, a)


def curve(cv, x0, y0, x1, y1, f, k, col, a, w=5):
    """在框里画 y=f(x) (x,y∈[0,1])，k 为画到的比例"""
    if k <= 0.002 or a <= 0.003: return
    n = max(2, int(80 * k)); pts = []
    for i in range(n + 1):
        u = k * i / n; pts.append((x0 + (x1 - x0) * u, y1 - (y1 - y0) * f(u)))
    L = layer(); poly(L, pts, w); stroke_layer(cv, L, col, a, glow=0.8)


def axes(cv, x0, y0, x1, y1, a, xl='用户数', yl='网络的价值'):
    L = layer(); arrow(L, (x0, y1), (x1 + 20, y1), 3, 14); arrow(L, (x0, y1), (x0, y0 - 20), 3, 14)
    stroke_layer(cv, L, GREY, 0.8 * a)
    label(cv, xl, x1, y1 + 40, 26, GREY, a, 'sans_med', anchor='r')
    label(cv, yl, x0 + 16, y0 - 30, 26, GREY, a, 'sans_med', anchor='l')


def venn(cv, cx, cy, r, names, cols, a):
    for i, (n, c) in enumerate(zip(names, cols)):
        ang = math.radians(-90 + 120 * i); p = (cx + r * 0.62 * math.cos(ang), cy + r * 0.62 * math.sin(ang))
        L = layer(); circle(L, p, r, 4); stroke_layer(cv, L, c, 0.9 * a, glow=0.6)
        L = layer(); circle(L, p, r, fill=True); fill(cv, L, c, 0.10 * a)
        q = (cx + r * 1.32 * math.cos(ang), cy + r * 1.32 * math.sin(ang))
        label(cv, n, q[0], q[1], 32, c, a, 'sans_black')


def fo(x): return 1 - ease(lin(x, 0.0, 0.5))


def fi(x): return ease(lin(x, 0.55, 1.0))


# ── 引子 · 两样上亿人在用的东西 ──
def sc_intro(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    label(cv, '2017 年', W / 2, 300, 40, GREY, a, 'sans_bold')
    big(cv, '两样东西，都有上亿人在用', W / 2, 390, 56, a=a, color=WHITE, glow=0.2)
    for i, (n, key, num, unit, note_, col, hk) in enumerate((
            ('共享单车', '共享单车', '2.21', '亿', '用户（行业）', BIKE, 'bike_users'),
            ('微信', '微信', '≈10', '亿', '每月在用', WXG, 'wx_users'))):
        x = 290 + i * 500; o = ease(lin(t, WT('o1', key) - 0.3, WT('o1', key) + 0.3)) * a
        label(cv, n, x, 540, 48, col, o, 'sans_black')
        s, on = pop(t, HIT[hk] - 0.4, 0.5)
        stat(cv, x, 660, num, unit, on * o, col=col, size=104, usize=48)
        label(cv, note_, x, 750, 28, GREY, on * o, 'sans_med')
    ob = ease(lin(t, WT('o1', '共享单车') - 0.3, WT('o1', '共享单车') + 0.5)) * a
    pic(cv, 'bikes3', 70, 840, 520, 1230, ob, 1.0, edge=BIKE, sat=0.85, gain=0.85)
    ow = ease(lin(t, WT('o1', '微信') - 0.3, WT('o1', '微信') + 0.5)) * a
    card(cv, 560, 840, 1010, 1230, (0.07, 0.09, 0.08), 0.9 * ow, WXG, glow=0.3)
    web(cv, 785, 1035, 200, 170, int(10 + 70 * ease(lin(t, WT('o1', '微信'), HIT['wx_users'] + 0.5))), ow)
    source(cv, 'CNNIC 第 41 次报告（共享单车用户规模）；腾讯 2017 年四季度业绩（微信月活）', a, y=1300)
    cred(cv, ['bikes3'], ob, y=1345)


# ── 引子 · 共享单车 ──
def sc_bikes(cv, t):
    bg(cv, t, (0.07, 0.06, 0.05))
    a = ease(lin(t, T('o2') - 0.3, T('o2') + 0.4))
    full(cv, 'bikes2', t, T('o2') - 0.3, T('o4'), a, sat=0.8, warm=0.1, gain=0.38)
    shade(cv, 0.5, 0.85, 0.25)
    big(cv, '多一个骑车的人，', W / 2, 330, 62, a=a, color=WHITE, glow=0.2)
    big(cv, '别人并不会骑得更方便', W / 2, 420, 62, a=a, color=BIKE, glow=0.3)
    for i, (n, key) in enumerate((('一辆一辆地买车', '买车'), ('一趟一趟地搬车', '搬车'))):
        chip(cv, n, 290 + i * 500, 540, ease(lin(t, WT('o2', key) - 0.3, WT('o2', key) + 0.2)) * a, BIKE, 32)
    o3 = ease(lin(t, T('o3') - 0.3, T('o3') + 0.3))
    s, om = pop(t, HIT['mobike'] - 0.4, 0.5)
    chip(cv, '2018 · 美团 27 亿美元买下摩拜', W / 2, 680, om * o3, GOLD, 34)
    s, ol = pop(t, HIT['loss'] - 0.4, 0.5)
    stat(cv, W / 2, 830, '−45.5', '亿元', ol, col=RED, size=120, usize=50, grad=REDG)
    label(cv, '并表后九个月，摩拜贡献的亏损', W / 2, 930, 30, WHITE, ol, 'sans_bold')
    s, oo = pop(t, HIT['ofo'] - 0.6, 0.5)
    v = 11190000 * ease(lin(t, HIT['ofo'] - 0.6, HIT['ofo'] + 1.6))
    label(cv, counter(v), W / 2, 1070, 90, GOLD_HI, oo, 'oswald')
    label(cv, '同年年底 · 排队等着退 ofo 押金的人', W / 2, 1160, 30, WHITE, oo, 'sans_bold')
    source(cv, '美团 2018 年年报（自 2018-04-04 并表）；澎湃、浙江在线（2018-12）', o3, y=1300)
    cred(cv, ['bikes2'], a, y=1345)


# ── 引子 · 微信 ──
def sc_wechat(cv, t):
    bg(cv, t, (0.05, 0.07, 0.06))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    big(cv, '微信', W / 2, 300, 84, a=a, color=WXG, glow=0.4)
    label(cv, '你认识的人每多一个在用，你能找到的人就多一个', W / 2, 395, 31, WHITE, a, 'sans_bold')
    k = ease(lin(t, T('o4'), WT('o4', '大多数人')))
    web(cv, W / 2, 700, 400, 240, int(8 + 82 * k), a)
    chip(cv, '你', W / 2, 700 + 52, a, GOLD_HI, 26)
    for i, (n, key) in enumerate((('家人', '家人'), ('同事', '同事'), ('客户', '客户'))):
        chip(cv, n, 250 + i * 290, 1000, ease(lin(t, WT('o4', key) - 0.2, WT('o4', key) + 0.3)) * a, WXG, 32)
    s, on = pop(t, HIT['wx_now'] - 0.4, 0.5)
    for i, (yr, v, ts) in enumerate((('2017 年底', 9.886, T('o4')), ('2026 年 9 月', 14.49, HIT['wx_now'] - 0.2))):
        yy = 1110 + i * 80; kk = ease(lin(t, ts - 0.2, ts + 0.6))
        label(cv, yr, 100, yy, 28, GREY, a, 'sans_bold', anchor='l')
        bar(cv, 300, yy, 800, v / 15 * kk, WXG if i else mix(WXG, GREY, 0.5), a, 34)
        label(cv, '%.2f 亿' % v if i else '9.89 亿', 990, yy, 34, WXG, a * kk, 'sans_black', anchor='r')
    source(cv, '腾讯 2017 年四季度、2026 年三季度业绩：微信及 WeChat 合并月活', a, y=1300)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    for i, (n, d, col, ts) in enumerate((('共享单车', '人越多，越要往里砸钱', BIKE, WT('o5', '越要往里')),
                                           ('微信', '人越多，越离不开', WXG, HIT['contrast']))):
        y0 = 330 + i * 430; o = ease(lin(t, ts - 0.5, ts + 0.1)) * a
        card(cv, 80, y0, 1000, y0 + 360, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, 140, y0 + 60, 44, col, o, 'sans_black', anchor='l')
        label(cv, d, 140, y0 + 130, 36, WHITE, o, 'sans_bold', anchor='l')
        axes(cv, 160, y0 + 215, 900, y0 + 300, o, '人数', '成本' if i == 0 else '价值')
        curve(cv, 160, y0 + 225, 880, y0 + 292, (lambda u: u) if i == 0 else (lambda u: u ** 1.8), ease(lin(t, ts - 0.2, ts + 1.2)), col, o)
    o6 = ease(lin(t, T('o6') - 0.2, T('o6') + 0.3))
    big(cv, '差别在哪？', W / 2, 1230, 64, a=o6, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.34)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 720 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    k = ease(lin(u, 0.0, 1.0))
    L = layer(); rect(L, W / 2 - 490, CY - 420, W / 2 + 490, CY + 340, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '为什么人越多，', W / 2, CY - 240, 92, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '产品反而越有价值？', W / 2, CY - 105, 84, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '网络效应', W / 2, CY + 100, 80, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.25)
    label(cv, 'NETWORK EFFECTS', W / 2, CY + 190, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 06 期', W / 2, CY + 250, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 一部电话，有什么用？ ──
def sc_phone(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    xB = ease(lin(t, T('p4') - 0.8, T('p4') - 0.3))
    if xB < 0.999:
        oA = a * fo(xB)
        n = 1; kk = 1.0
        for key, m in (('two', 2), ('ten', 10), ('hundred', 100)):
            if t >= HIT[key] - 0.15: n = m; kk = ease(lin(t, HIT[key] - 0.15, HIT[key] + (0.4 if m < 50 else 1.4)))
        phone_net(cv, n, W / 2, 700, 330, oA, kk)
        lines = n * (n - 1) // 2
        big(cv, '%d 部电话' % n if n < 100 else '100 部电话', W / 2, 300, 60, a=oA, color=WHITE, glow=0.2)
        stat(cv, W / 2, 1110, '{:,}'.format(int(round(lines * kk))), '条线', oA, col=GOLD, size=96, usize=44)
        if n == 1: label(cv, '一点用都没有：找不到人可以打', W / 2, 1210, 34, GREY, oA * ease(lin(t, HIT['one'] - 0.4, HIT['one'] + 0.2)), 'sans_bold')
        o3 = ease(lin(t, T('p3') - 0.2, T('p3') + 0.3)) * oA
        label(cv, '电话的价值，不在听筒里，在另一头的人', W / 2, 1210, 36, GOLD_HI, o3, 'sans_black')
        source(cv, '两两相连的线数 = n(n−1)/2', oA * ease(lin(t, HIT['two'], HIT['two'] + 0.5)), y=1300)
        if xB <= 0.001: return
    oB = a * fi(xB) * (1 - ease(lin(t, T('p7') - 0.8, T('p7') - 0.3)))
    if oB > 0.003:
        label(cv, '网络效应的第一性原理', W / 2, 300, 34, GREY, oB, 'sans_bold')
        big(cv, '你得到的价值', W / 2, 390, 60, a=oB, color=WHITE, glow=0.2)
        card(cv, 90, 460, 495, 600, mix(BLUE, INK, 0.85), 0.92 * oB, BLUE, glow=0.3)
        label(cv, '产品本身', 292, 530, 42, BLUE, oB, 'sans_black')
        label(cv, '+', W / 2, 530, 56, WHITE, oB, 'sans_black')
        card(cv, 585, 460, 990, 600, mix(GOLD, INK, 0.85), 0.92 * oB, GOLD, glow=0.5)
        label(cv, '另一头的人', 787, 530, 42, GOLD, oB, 'sans_black')
        o5 = ease(lin(t, T('p5') - 0.2, T('p5') + 0.3)) * oB
        for i, (n, f1, ts) in enumerate((('单车 · 手电筒', 0.92, T('p5')), ('电话 · 微信', 0.08, WT('p5', '电话')))):
            yy = 720 + i * 130; oo = ease(lin(t, ts - 0.2, ts + 0.4)) * o5
            label(cv, n, 100, yy, 34, WHITE, oo, 'sans_black', anchor='l')
            L = layer(); rect(L, 400, yy - 26, 400 + 580 * f1, yy + 26, r=8); fill(cv, L, BLUE, 0.95 * oo)
            L = layer(); rect(L, 400 + 580 * f1 + 4, yy - 26, 980, yy + 26, r=8); fill(cv, L, GOLD, 0.95 * oo)
        ok_ = ease(lin(t, WT('p5', '网络效应') - 0.3, WT('p5', '网络效应') + 0.3)) * oB
        label(cv, '网络效应：多来一个人，里面的人得到的就多一点', W / 2, 1000, 31, GOLD_HI, ok_, 'sans_bold')
        s, o6 = pop(t, HIT['not_users'] - 0.4, 0.5)
        big(cv, '用户多 ≠ 网络效应', W / 2, 1130, 66, a=o6 * oB, grad=GOLDG, glow=0.5)
        label(cv, '新来的人对老用户有用，这才是网络效应', W / 2, 1220, 32, WHITE, o6 * oB * ease(lin(t, WT('p6', '新来的人') - 0.3, WT('p6', '新来的人') + 0.2)), 'sans_bold')
        source(cv, '独立价值 + 网络价值：Katz & Shapiro（1985）；公式与三个前提为本片的归纳', oB, y=1300)
    oC = a * ease(lin(t, T('p7') - 0.25, T('p7') + 0.1))
    if oC <= 0.003: return
    label(cv, '网络效应成为护城河的三个前提', W / 2, 330, 40, WHITE, oC, 'sans_black')
    for i, (n, d) in enumerate(PREMS):
        s, o = pop(t, HIT['prem%d' % i] - 0.3, 0.5); y = 500 + i * 220; c = PCOL[i]
        card(cv, 90, y - 85, 990, y + 85, mix(c, INK, 0.85), 0.92 * o * oC, c, glow=0.5)
        label(cv, '①②③'[i], 160, y, 54, c, o * oC, 'sans_black')
        label(cv, n, 230, y - 28, 44, c, o * oC, 'sans_black', anchor='l')
        label(cv, d, 230, y + 34, 30, WHITE, o * oC, 'sans_med', anchor='l')
    o8 = ease(lin(t, T('p8') - 0.2, T('p8') + 0.3)) * oC
    label(cv, '只是用户多：一个都保证不了', W / 2, 1220, 40, GOLD_HI, o8, 'sans_black')


# ── 02 · 平方，还是没那么多？ ──
CH = (130, 820, 950, 1180)     # 曲线图框


def sc_metcalfe(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('q1') - 0.3, T('q1') + 0.4))
    x2 = ease(lin(t, T('q2') - 0.8, T('q2') - 0.3)); x3 = ease(lin(t, T('q3') - 0.8, T('q3') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        pic(cv, 'metcalfe', 90, 300, 400, 680, o1, 1.0, cy=0.35, edge=GOLD, sat=0.8, gain=0.9)
        xt = 440 if has('metcalfe') else 140
        label(cv, '梅特卡夫定律', xt, 340, 48, GOLD, o1, 'serif_black', anchor='l')
        label(cv, '罗伯特·梅特卡夫', xt, 420, 34, WHITE, o1, 'sans_bold', anchor='l')
        label(cv, '以太网的发明人之一', xt, 470, 28, GREY, o1, 'sans_med', anchor='l')
        s, o = pop(t, HIT['metcalfe'] - 0.4, 0.5)
        label(cv, '网络的价值 ∝ 用户数²', xt, 560, 40, GOLD_HI, o * o1, 'sans_black', anchor='l')
        s, o4 = pop(t, HIT['four'] - 0.4, 0.5)
        chip(cv, '用户 ×2 → 价值 ×4', xt + 170, 650, o4 * o1, GOLD, 32)
        source(cv, '约 1980 年为推销以太网所作；“定律”一名来自 George Gilder（Forbes ASAP, 1993）', o1, y=1300)
        cred(cv, ['metcalfe'], o1, y=1345)
    o2 = a * fi(x2) * fo(x3)
    if o2 > 0.003:
        card(cv, 90, 300, 990, 500, (0.08, 0.08, 0.10), 0.92 * o2, TEAL, glow=0.3)
        label(cv, '2006 · IEEE Spectrum', 130, 345, 26, TEAL, o2, 'sans_bold', anchor='l')
        label(cv, '《梅特卡夫定律是错的》', 130, 410, 46, WHITE, o2, 'serif_black', anchor='l')
        label(cv, 'Briscoe · Odlyzko（数学家）· Tilly', 130, 465, 26, GREY, o2, 'sans_med', anchor='l')
        of = ease(lin(t, HIT['family'] - 0.3, HIT['family'] + 0.3)) * o2
        ox = ease(lin(t, WT('q2', '陌生人') - 0.3, WT('q2', '陌生人') + 0.3)) * o2
        for i, (n, w_, oo) in enumerate((('你 — 家人', 12, of), ('你 — 陌生人', 2, ox))):
            yy = 590 + i * 90
            label(cv, n, 120, yy, 32, WHITE, oo, 'sans_black', anchor='l')
            L = layer(); line(L, (430, yy), (960, yy), w_); stroke_layer(cv, L, GOLD, oo, glow=0.6)
        source(cv, 'Briscoe, Odlyzko, Tilly（IEEE Spectrum, 2006）：价值约按 n·log n 增长', o2, y=1300)
    oc = a * fo(x3)
    if oc > 0.003:
        axes(cv, *CH, oc)
        curve(cv, CH[0], CH[1], CH[2] - 20, CH[3] - 10, lambda u: u * u, ease(lin(t, HIT['metcalfe'] - 0.2, HIT['metcalfe'] + 1.4)), GOLD, oc)
        label(cv, 'n²', CH[2] + 4, CH[1] + 10, 34, GOLD, oc * ease(lin(t, HIT['metcalfe'] + 0.8, HIT['metcalfe'] + 1.4)), 'oswald')
        ks = ease(lin(t, HIT['slower'] - 1.2, HIT['slower'] + 0.4))
        curve(cv, CH[0], CH[1], CH[2] - 20, CH[3] - 10, lambda u: u * (1 + math.log(1 + 9 * u)) / (1 + math.log(10)) * 0.55, ks, TEAL, oc * fi(x2))
        label(cv, 'n·log n', CH[2] + 4, CH[3] - 240, 28, TEAL, oc * fi(x2) * ease(lin(t, HIT['slower'], HIT['slower'] + 0.4)), 'oswald')
    o3 = a * fi(x3)
    if o3 > 0.003:
        big(cv, '两边并不矛盾', W / 2, 360, 64, a=o3, color=WHITE, glow=0.2)
        label(cv, '人多，确实能让网络更值钱', W / 2, 520, 38, WHITE, o3, 'sans_bold')
        s, o = pop(t, HIT['reconcile'] - 0.4, 0.5)
        big(cv, '值钱的，是你在乎的那些线', W / 2, 650, 58, a=o * o3, grad=GOLDG, glow=0.5)
        web(cv, W / 2, 930, 320, 170, 40, o3 * 0.9, GOLD)
        o4 = ease(lin(t, WT('q3', '所以') - 0.3, WT('q3', '所以') + 0.3)) * o3
        label(cv, '看一张网：不只看有多少人，要看人和人之间有没有往来', W / 2, 1190, 30, GOLD_HI, o4, 'sans_bold')


# ── 03 · 前提一：互相有用 ──
def sc_mutual(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    prem_nav(cv, 0, a)
    x3 = ease(lin(t, T('a3') - 0.8, T('a3') - 0.3)); x5 = ease(lin(t, T('a5') - 0.8, T('a5') - 0.3))
    o1 = a * fo(x3)
    if o1 > 0.003:
        big(cv, 'Visa 和万事达', W / 2, 380, 64, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '刷卡这张网，有两头', W / 2, 470, 34, WHITE, o1 * ease(lin(t, T('a2') - 0.3, T('a2') + 0.2)), 'sans_bold')
        ol = ease(lin(t, WT('a2', '拿卡的人') - 0.3, WT('a2', '拿卡的人') + 0.3)) * o1
        orr = ease(lin(t, WT('a2', '收卡的商户') - 0.3, WT('a2', '收卡的商户') + 0.3)) * o1
        label(cv, '拿卡的人', 250, 590, 38, GOLD, ol, 'sans_black')
        dots(cv, 130, 660, 6, 8, 48, 48, ol, on=GOLD)
        label(cv, '收卡的商户', 830, 590, 38, TEAL, orr, 'sans_black')
        dots(cv, 710, 660, 6, 8, 48, 48, orr, on=TEAL)
        oa = ease(lin(t, WT('a2', '商户越要') - 0.3, WT('a2', '商户越要') + 0.3)) * o1
        ob = ease(lin(t, WT('a2', '这张卡越好用') - 0.6, WT('a2', '这张卡越好用')) ) * o1
        L = layer(); arrow(L, (430, 780), (650, 780), 5, 20); stroke_layer(cv, L, GOLD, oa, glow=0.8)
        L = layer(); arrow(L, (650, 900), (430, 900), 5, 20); stroke_layer(cv, L, TEAL, ob, glow=0.8)
        s, o2 = pop(t, HIT['two_sided'] - 0.4, 0.5)
        label(cv, '两头的人互不认识，却在互相拉动', W / 2, 1110, 38, GOLD_HI, o2 * o1, 'sans_black')
    o3 = a * fi(x3) * fo(x5)
    if o3 > 0.003:
        label(cv, 'Visa · 2026 财年', W / 2, 370, 40, WHITE, o3, 'serif_black')
        s, ov = pop(t, HIT['visa'] - 0.4, 0.5)
        kv(cv, '支付凭证', ('52', '亿张卡'), 520, ov * o3, col=GOLD, vsize=76, x=290)
        s, om = pop(t, WT('a3', '两亿多个') - 0.4, 0.5)
        kv(cv, '可以刷的商户网点', ('2', '亿多个'), 520, om * o3, col=TEAL, vsize=76, x=790)
        s, oi = pop(t, WT('a3', '净收入') - 0.3, 0.5)
        kv(cv, '净收入', ('459', '亿美元'), 720, oi * o3, col=WHITE, vsize=70, x=290)
        s, on = pop(t, WT('a3', '净利润') - 0.3, 0.5)
        kv(cv, '净利润（GAAP）', ('235', '亿美元'), 720, on * o3, col=WHITE, vsize=70, x=790)
        s, og = pop(t, HIT['margin'] - 0.5, 0.5)
        label(cv, '每收 100 美元，净赚 51 美元', W / 2, 860, 44, GOLD_HI, og * o3, 'sans_black')
        o4 = ease(lin(t, T('a4') - 0.2, T('a4') + 0.3)) * o3
        card(cv, 90, 950, 990, 1240, (0.08, 0.08, 0.10), 0.92 * o4, RED, glow=0.3)
        label(cv, '新对手：两头都要从零开始', W / 2, 1010, 34, WHITE, o4, 'sans_black')
        oc = ease(lin(t, HIT['chicken'] - 0.6, HIT['chicken'] + 0.2)) * o4
        label(cv, '没有商户收 → 没人愿意办卡', W / 2, 1090, 32, GREY, o4, 'sans_bold')
        label(cv, '没人办卡 → 商户也不会收', W / 2, 1170, 32, GREY, oc, 'sans_bold')
        source(cv, 'Visa 2026 财年业绩（SEC 8-K，2026-10-27）及业绩会；235 ÷ 459 ≈ 51%（自算）', o3, y=1300)
    o5 = a * fi(x5)
    if o5 > 0.003:
        pic(cv, 'bikes3', 90, 340, 990, 760, o5, 1.0, edge=BIKE, sat=0.8, gain=0.75)
        s, on = pop(t, HIT['nobody'] - 0.4, 0.5)
        label(cv, '另一头没有人，只有公司的车', W / 2, 830, 42, BIKE, on * o5, 'sans_black')
        o6 = ease(lin(t, T('a6') - 0.2, T('a6') + 0.3)) * o5
        axes(cv, 160, 930, 700, 1160, o6, '用户数', '成本')
        curve(cv, 160, 950, 680, 1150, lambda u: u, ease(lin(t, T('a6'), HIT['cost'] + 0.3)), RED, o6)
        for i, n in enumerate(('买车', '修车', '搬车')):
            chip(cv, n, 860, 960 + i * 90, ease(lin(t, WT('a6', n) - 0.2, WT('a6', n) + 0.2)) * o6, BIKE, 30)
        s, oo = pop(t, HIT['is_net'] - 0.5, 0.5)
        label(cv, '人多，只是各用各的；互相有用，才是一张网', W / 2, 1240, 34, GOLD_HI, oo * o5, 'sans_black')
        cred(cv, ['bikes3'], o5, y=1345)


# ── 04 · 前提二：圈子够密 ──
APPS = (('多闪', '字节跳动'), ('聊天宝', '快如科技'), ('马桶MT', '云歌智能'))


def sc_dense(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    prem_nav(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.8, T('b2') - 0.3)); x4 = ease(lin(t, T('b4') - 0.8, T('b4') - 0.3)); x6 = ease(lin(t, T('b6') - 0.8, T('b6') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '有用的，是你在乎的人', W / 2, 380, 58, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '不是网里一共有多少人', W / 2, 470, 34, WHITE, o1, 'sans_bold')
        L = layer(); rr = np.random.default_rng(3)
        for x, y in zip(rr.uniform(120, 960, 140), rr.uniform(580, 1180, 140)): circle(L, (x, y), 6, fill=True)
        fill(cv, L, (0.36, 0.38, 0.42), 0.8 * o1)
        L = layer(); circle(L, (W / 2, 880), 150, 4); stroke_layer(cv, L, GOLD, o1 * ease(lin(t, WT('b1', '你在乎的人') - 0.3, WT('b1', '你在乎的人') + 0.3)), glow=1.0)
        for p in ring_pts(8, W / 2, 880, 95):
            L = layer(); circle(L, p, 12, fill=True); fill(cv, L, GOLD_HI, o1 * ease(lin(t, WT('b1', '你在乎的人') - 0.3, WT('b1', '你在乎的人') + 0.3)))
        label(cv, '你', W / 2, 880, 34, GOLD_HI, o1, 'sans_black')
    o2 = a * fi(x2) * fo(x4)
    if o2 > 0.003:
        pic(cv, 'harvard', 90, 340, 990, 720, o2, 1.0, edge=GOLD, sat=0.85, gain=0.85)
        big(cv, 'Facebook · 2004', W / 2, 790, 54, a=o2, color=WHITE, glow=0.2)
        for i, (d, n, ts) in enumerate((('2004.2', '哈佛', HIT['harvard']), ('2004.3', '斯坦福 · 哥伦比亚 · 耶鲁', WT('b2', '斯坦福')),
                                         ('2004.5', '已到 32 所大学', HIT['schools']))):
            yy = 890 + i * 80; oo = ease(lin(t, ts - 0.3, ts + 0.3)) * o2
            label(cv, d, 150, yy, 32, GOLD, oo, 'oswald', anchor='l')
            label(cv, n, 330, yy, 32, WHITE, oo, 'sans_bold', anchor='l')
        s, oh = pop(t, HIT['half'] - 0.4, 0.5)
        chip(cv, '上线一个月：哈佛一半以上的本科生注册', W / 2, 1150, oh * o2, GOLD, 32)
        ok_ = ease(lin(t, WT('b3', '先在') - 0.3, WT('b3', '先在') + 0.3)) * o2
        label(cv, '先在一个小圈子里做密，再一圈一圈往外扩', W / 2, 1240, 32, GOLD_HI, ok_, 'sans_black')
        source(cv, '《哈佛深红报》2004；Harvard Magazine；2004 年 5 月已覆盖 32 所大学', o2, y=1300)
        cred(cv, ['harvard'], o2, y=1345)
    o4 = a * fi(x4) * fo(x6)
    if o4 > 0.003:
        s, od = pop(t, HIT['date'] - 0.4, 0.5)
        label(cv, '2019.1.15', W / 2, 380, 84, GOLD, od * o4, 'oswald')
        label(cv, '三款聊天软件同一天发布', W / 2, 470, 34, WHITE, od * o4, 'sans_bold')
        for i, (n, who) in enumerate(APPS):
            x = 200 + i * 340
            chip(cv, n, x, 570, o4 * od, GOLD if i == 0 else GREY, 32)
            label(cv, who, x, 640, 24, GREY, o4 * od, 'sans_med')
        s, oy = pop(t, HIT['douyin'] - 0.4, 0.5)
        label(cv, '多闪背后：抖音日活 2.5 亿', W / 2, 730, 36, GOLD_HI, oy * o4, 'sans_black')
        o5 = ease(lin(t, T('b5') - 0.2, T('b5') + 0.3)) * o4
        card(cv, 160, 810, 520, 1180, (0.08, 0.08, 0.10), 0.92 * o5, GOLD, glow=0.2)
        label(cv, '多闪', 340, 860, 30, GOLD, o5, 'sans_black')
        oe = ease(lin(t, HIT['empty'] - 0.6, HIT['empty'])) * o5
        label(cv, '另一头', 340, 990, 30, GREY, oe, 'sans_med'); label(cv, '没有你要找的人', 340, 1040, 30, GREY, oe, 'sans_bold')
        card(cv, 560, 810, 920, 1180, (0.07, 0.09, 0.08), 0.92 * o5, WXG, glow=0.4)
        label(cv, '微信', 740, 860, 30, WXG, o5, 'sans_black')
        for i, n in enumerate(('家人', '同事', '客户')):
            chip(cv, n, 740, 960 + i * 75, ease(lin(t, WT('b5', n) - 0.2, WT('b5', n) + 0.2)) * o5, WXG, 26)
        o11 = ease(lin(t, WT('b5', '同一年') - 0.3, WT('b5', '同一年') + 0.3)) * o4
        label(cv, '2019.11：多闪改成专给抖音好友聊天的应用', W / 2, 1240, 30, WHITE, o11, 'sans_bold')
        source(cv, '每日经济新闻、新京报（2019-01-15）；36 氪', o4, y=1300)
    o6 = a * fi(x6)
    if o6 > 0.003:
        big(cv, '人多 ≠ 密', W / 2, 520, 96, a=o6, grad=GOLDG, glow=0.6)
        s, o = pop(t, HIT['dense'] - 0.4, 0.5)
        label(cv, '网络的价值，是一个圈子一个圈子算的', W / 2, 700, 40, WHITE, o * o6, 'sans_black')
        for i, (cx, cy) in enumerate(((300, 950), (W / 2, 1000), (780, 940))):
            L = layer(); circle(L, (cx, cy), 110, 3); stroke_layer(cv, L, PCOL[1], 0.8 * o * o6, glow=0.6)
            for p in ring_pts(7, cx, cy, 70, 20 * i):
                L = layer(); circle(L, p, 10, fill=True); fill(cv, L, mix(PCOL[1], WHITE, 0.3), o * o6)


# ── 05 · 前提三：很难两头用 ──
def sc_multi(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    prem_nav(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.8, T('c4') - 0.3)); x7 = ease(lin(t, T('c7') - 0.8, T('c7') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        big(cv, '想换掉微信？', W / 2, 380, 62, a=o1, color=WHITE, glow=0.2)
        for i, n in enumerate(('工作群', '家长群', '亲戚群')):
            chip(cv, n, 220 + i * 320, 480, ease(lin(t, WT('c2', n) - 0.2, WT('c2', n) + 0.2)) * o1, WXG, 30)
        out = ease(lin(t, WT('c2', '一个人走不了') - 0.4, WT('c2', '一个人走不了') + 0.6)) * (1 - ease(lin(t, WT('c2', '一群人') - 0.2, WT('c2', '一群人') + 0.4)))
        pts = ring_pts(12, W / 2, 760, 170)
        L = layer(); circle(L, (W / 2, 760), 170, 2); stroke_layer(cv, L, WXG, 0.5 * o1)
        L = layer(); L2 = layer()
        for i, p in enumerate(pts):
            if i == 3: circle(L2, (p[0] + 230 * out, p[1] - 40 * out), 16, fill=True)
            else: circle(L, p, 16, fill=True)
        fill(cv, L, WXG, 0.95 * o1); fill(cv, L2, mix(WXG, GREY, out), 0.95 * o1)
        label(cv, '你', W / 2, 760, 34, GOLD_HI, o1, 'sans_black')
        s, oc = pop(t, HIT['circle'] - 0.5, 0.5)
        label(cv, '对手撬走一个人没有用，要撬走一整圈', W / 2, 1000, 36, GOLD_HI, oc * o1, 'sans_black')
        o3 = ease(lin(t, T('c3') - 0.2, T('c3') + 0.3)) * o1
        card(cv, 90, 1060, 990, 1250, (0.08, 0.08, 0.10), 0.92 * o3, GOLD, glow=0.2)
        label(cv, '2013 · 阿里巴巴“来往”', 130, 1110, 32, GOLD, o3, 'sans_black', anchor='l')
        label(cv, '据报道：每位员工拉 100 个外部用户', 130, 1170, 28, WHITE, o3 * ease(lin(t, HIT['laiwang'] - 0.6, HIT['laiwang'])), 'sans_bold', anchor='l')
        label(cv, '没能撬动微信 · 两年后改名', 130, 1220, 26, GREY, o3 * ease(lin(t, HIT['renamed'] - 0.6, HIT['renamed'])), 'sans_med', anchor='l')
        source(cv, '《中国企业家》、前瞻网转述（2013）；科技日报（2015-11，更名点点虫）', o3, y=1300)
    o4 = a * fi(x4) * fo(x7)
    if o4 > 0.003:
        big(cv, '外卖：每一头都能用好几家', W / 2, 380, 52, a=o4, color=WHITE, glow=0.2)
        ov = ease(lin(t, HIT['delivery'] - 0.4, HIT['delivery'] + 0.4)) * o4
        venn(cv, W / 2, 770, 200, ('美团', '饿了么', '京东'), (GOLD, BLUE, RED), ov)
        s, on = pop(t, HIT['overlap'] - 0.5, 0.5)
        card(cv, W / 2 - 190, 735, W / 2 + 190, 845, (0.06, 0.06, 0.08), 0.97 * min(1, 2 * on) * o4, GOLD_HI, r=20, glow=0.3)
        stat(cv, W / 2, 790, '7761', '万', on * o4, col=GOLD_HI, size=72, usize=34)
        label(cv, '2025 年 · 三个 App 同时在用的人 · 一年 +32.4%', W / 2, 1070, 30, WHITE, on * o4, 'sans_bold')
        label(cv, '商家也一样：很多店同时开在几个平台上', W / 2, 1130, 30, GREY, ease(lin(t, WT('c5', '商家也一样') - 0.3, WT('c5', '商家也一样') + 0.2)) * o4, 'sans_med')
        s, os_ = pop(t, HIT['subsidy'] - 0.5, 0.5)
        label(cv, '对手拿着补贴，一个一个地拉', W / 2, 1220, 36, GOLD_HI, os_ * o4, 'sans_black')
        source(cv, 'QuestMobile《2025 即时零售行业流量竞争分析报告》（2025-07）', o4, y=1300)
    o7 = a * fi(x7)
    if o7 > 0.003:
        for i, (h, d, col) in enumerate((('用户走不开', '对手就要撬一整圈', TEAL), ('大家都能两头用', '护城河就有了缺口', RED))):
            y0 = 400 + i * 380; s, o = pop(t, (T('c7') if i == 0 else HIT['gap']) - 0.4, 0.5)
            card(cv, 90, y0, 990, y0 + 300, mix(col, INK, 0.86), 0.92 * o * o7, col, glow=0.4)
            label(cv, h, W / 2, y0 + 100, 48, col, o * o7, 'sans_black')
            label(cv, '→ ' + d, W / 2, y0 + 200, 40, WHITE, o * o7, 'sans_bold')


# ── 06 · 中国考题 ──
def sc_china(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('g5') - 0.3:
        a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
        o1 = ease(lin(t, T('g1') - 0.3, T('g1') + 0.3)) * (1 - ease(lin(t, T('g2') - 0.3, T('g2'))))
        big(cv, '带着三个前提，看两家中国公司', W / 2, CY - 60, 54, a=o1, color=WHITE, glow=0.2)
        for i, (n, _) in enumerate(PREMS): chip(cv, '%s %s' % ('①②③'[i], n), 200 + i * 340, CY + 80, o1, PCOL[i], 28)
        o2 = ease(lin(t, T('g2') - 0.2, T('g2') + 0.3))
        big(cv, '小商品城', W / 2, 300, 84, a=o2, grad=GOLDG, glow=0.4)
        if t < T('g4') - 0.2:
            pic(cv, 'yiwu_gate', 90, 380, 990, 720, o2, 1.0, edge=GOLD, sat=0.85, gain=0.85)
            for i, (num, unit, n, key) in enumerate((('8', '万多', '商位', '八万多个商位'), ('210', '多万', '种商品', '二百一十多万'), ('233', '个', '国家和地区', '二百三十三'))):
                x = 200 + i * 340; s, o = pop(t, WT('g2', key) - 0.3, 0.5)
                stat(cv, x, 800, num, unit, o * o2, col=GOLD, size=70, usize=32)
                label(cv, n, x, 870, 26, GREY, o * o2, 'sans_med')
            o3 = ease(lin(t, T('g3') - 0.2, T('g3') + 0.3))
            label(cv, '采购商', 260, 960, 34, GOLD, o3, 'sans_black'); label(cv, '商户', 820, 960, 34, TEAL, o3, 'sans_black')
            L = layer(); arrow(L, (390, 945), (720, 945), 4, 16); arrow(L, (720, 980), (390, 980), 4, 16); stroke_layer(cv, L, GOLD_HI, o3, glow=0.6)
            s, ost = pop(t, HIT['stall'] - 0.4, 0.5)
            label(cv, '商户付摊位钱，买的就是这张网', W / 2, 1050, 32, WHITE, ost * o3, 'sans_bold')
            s, om = pop(t, HIT['yiwu_margin'] - 0.6, 0.5)
            label(cv, '2025 年 · 市场经营收入 52.55 亿元 · 毛利率 82.93%', W / 2, 1140, 30, GOLD_HI, om, 'sans_black')
            source(cv, '中国新闻网（2026-06）；小商品城 2025 年年报；233 个国家和地区为义乌市口径', o2, y=1300)
            cred(cv, ['yiwu_gate'], o2, y=1345)
            return
        o4 = ease(lin(t, T('g4') - 0.2, T('g4') + 0.3))
        rows = (('互相有用', '✓', '采购商和商户互相拉动', WT('g4', '互相有用')),
                ('圈子够密', '✓', '几万家商户挤在同一个地方', WT('g4', '圈子够密')),
                ('很难两头用', '?', '也可以同时在网上成交', HIT['yiwu_q']))
        scorecard(cv, t, 70, 400, rows, o4, w=940, mx=290)
        s, ob = pop(t, WT('g4', '十五点二八亿元') - 0.4, 0.5)
        label(cv, '把这张网搬到线上', W / 2, 860, 34, WHITE, ob, 'sans_bold')
        stat(cv, W / 2, 970, '15.28', '亿元', ob, col=TEAL, size=96, usize=44)
        label(cv, '2025 年 · 以 Chinagoods 为主的贸易服务收入 · +107%', W / 2, 1070, 28, GREY, ob, 'sans_med')
        source(cv, '小商品城 2025 年年报（同比 +106.83%）', o4, y=1300)
        return
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    big(cv, '携程', W / 2, 300, 90, a=a, grad=GOLDG, glow=0.4)
    if t < T('g7') - 0.2:
        label(cv, '住客 ⇄ 酒店：也是一张两头的网', W / 2, 400, 34, WHITE, a, 'sans_bold')
        s, oc = pop(t, HIT['ctrip'] - 0.4, 0.5)
        stat(cv, W / 2, 520, '261', '亿元', oc, col=GOLD, size=96, usize=44)
        label(cv, '2025 年 · 住宿预订收入 · 最大的一块生意', W / 2, 610, 28, GREY, oc, 'sans_med')
        o6 = ease(lin(t, T('g6') - 0.2, T('g6') + 0.3))
        card(cv, 90, 690, 990, 1240, (0.09, 0.07, 0.07), 0.92 * o6, RED, glow=0.3)
        label(cv, '2026.7 · 市场监管总局认定', W / 2, 750, 30, RED, o6, 'sans_black')
        for i, (n, key) in enumerate((('要求部分酒店和它独家合作', '独家合作'), ('强制一些酒店给它“全网最低价”', '全网最低价'))):
            label(cv, n, W / 2, 830 + i * 64, 32, WHITE, ease(lin(t, WT('g6', key) - 0.3, WT('g6', key) + 0.2)) * o6, 'sans_bold')
        s, of = pop(t, HIT['fine'] - 0.4, 0.5)
        stat(cv, W / 2, 1010, '51.79', '亿元', of * o6, col=RED, size=90, usize=40, grad=REDG)
        label(cv, '罚没', W / 2, 1080, 26, GREY, of * o6, 'sans_med')
        s, orp = pop(t, HIT['reply'] - 0.6, 0.5)
        label(cv, '携程：诚恳接受、坚决服从；整改首项：下线独家合作模式', W / 2, 1180, 27, GOLD_HI, orp * o6, 'sans_bold')
        source(cv, '携程 2025 年全年业绩；市场监管总局通报、携程回应（2026-07-25）', a, y=1300)
        return
    o7 = ease(lin(t, T('g7') - 0.2, T('g7') + 0.3))
    rows = (('互相有用', '✓', '住客多，酒店越要上', T('g7')),
            ('圈子够密', '✓', '酒店多，住客越能挑', T('g7') + 0.4),
            ('很难两头用', '?', '酒店能同时上好几个平台', T('g7') + 0.8))
    scorecard(cv, t, 70, 400, rows, o7, w=940, mx=290)
    s, orr = pop(t, HIT['risk'] - 0.5, 0.5)
    card(cv, 110, 860, 970, 1150, mix(RED, INK, 0.86), 0.92 * orr, RED, glow=0.4)
    label(cv, '要靠规定拦着', W / 2, 935, 40, WHITE, orr, 'sans_black')
    label(cv, '就不是护城河，而是风险', W / 2, 1015, 44, RED, orr, 'serif_black')
    label(cv, '不拦了以后守不守得住？还要再看几年', W / 2, 1095, 28, GREY, orr * ease(lin(t, WT('g7', '不拦了') - 0.3, WT('g7', '不拦了') + 0.2)), 'sans_med')


# ── 07 · 网络效应也会失效 ──
FAILS = (('另一头被接走', 'fail1'), ('连接方式变了', 'fail2'), ('收得太狠', 'fail3'))


def sc_fade(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    act = -1
    for i, (_, hk) in enumerate(FAILS):
        if t >= HIT[hk] - 0.4: act = i
    for i, (n, hk) in enumerate(FAILS):
        on = i == act; c = (1.0, 0.62, 0.55)
        o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.1)) * a
        card(cv, 40 + i * 340, 220, 360 + i * 340, 290, mix(c, INK, 0.84) if on else (0.09, 0.09, 0.11), 0.92 * max(o, 0.35 * a), c if on else GREY, r=35, glow=0.6 if on else 0)
        label(cv, '%d %s' % (i + 1, n), 200 + i * 340, 255, 28, c if on else GREY, max(o, 0.5 * a), 'sans_black' if on else 'sans_bold')
    x4 = ease(lin(t, T('f4') - 0.8, T('f4') - 0.3)); x5 = ease(lin(t, T('f5') - 0.8, T('f5') - 0.3))
    o2 = a * fo(x4)
    if o2 > 0.003:
        label(cv, '报纸：读者 ⇄ 广告', W / 2, 360, 40, WHITE, o2 * ease(lin(t, T('f2') - 0.2, T('f2') + 0.3)), 'sans_black')
        for i, n in enumerate(('招聘', '租房', '打折')):
            chip(cv, n, 250 + i * 290, 450, ease(lin(t, WT('f2', n) - 0.2, WT('f2', n) + 0.2)) * o2, GOLD, 30)
        o3 = ease(lin(t, T('f3') - 0.2, T('f3') + 0.3)) * o2
        pic(cv, 'buffett_2015', 90, 540, 400, 900, o3, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.9)
        quote_card(cv, '巴菲特 · 2019 年雅虎财经访谈', wrap('对读者来说，广告曾经是报纸里最重要的内容。', 11), 430, 540, 990, o3, 34,
                   reveal=ease(lin(t, T('f3'), WT('f3', '后来') - 0.1)))
        s, ot = pop(t, HIT['toast'] - 0.4, 0.5)
        label(cv, '广告搬到了网上 → 大多数报纸“完了”（toast）', W / 2, 990, 32, RED, ot * o2, 'sans_black')
        s, os_ = pop(t, HIT['sold'] - 0.4, 0.5)
        chip(cv, '2020 · 伯克希尔以 1.4 亿美元卖掉旗下报纸', W / 2, 1100, os_ * o2, GOLD, 30)
        source(cv, '雅虎财经访谈（2019-04-23）；路透（2020-01-29，出售给 Lee Enterprises）', o3, y=1300)
        cred(cv, ['buffett_2015'], o3, y=1345)
    o4 = a * fi(x4) * fo(x5)
    if o4 > 0.003:
        big(cv, 'Skype', W / 2, 400, 90, a=o4, color=(0.45, 0.72, 0.98), fname='oswald', glow=0.3)
        L = layer(); line(L, (170, 640), (910, 640), 4); stroke_layer(cv, L, GREY, 0.7 * o4)
        for i, (d, n, ts) in enumerate((('2011', '微软 85 亿美元买下', WT('f4', '二零一一年')), ('2025.5', '关停', HIT['skype']))):
            x = 220 + i * 640; oo = ease(lin(t, ts - 0.3, ts + 0.3)) * o4
            L = layer(); circle(L, (x, 640), 14, fill=True); fill(cv, L, GOLD if i == 0 else RED, oo)
            label(cv, d, x, 570, 40, GOLD if i == 0 else RED, oo, 'oswald')
            label(cv, n, x, 720, 30, WHITE, oo, 'sans_bold')
        om = ease(lin(t, WT('f4', '手机时代') - 0.3, WT('f4', '手机时代') + 0.3)) * o4
        label(cv, '到了手机时代，人们的联系', W / 2, 880, 36, WHITE, om, 'sans_bold')
        label(cv, '越来越多地搬到了别的应用里', W / 2, 950, 36, WHITE, om, 'sans_bold')
        source(cv, '微软 2011 年收购；2025-05-05 停止服务，用户转到 Teams', o4, y=1300)
    o5 = a * fi(x5)
    if o5 > 0.003:
        label(cv, '网里的一头被收得太多 →', W / 2, 400, 36, WHITE, o5, 'sans_bold')
        label(cv, '想办法两头用，或者请监管出面', W / 2, 470, 36, WHITE, o5, 'sans_bold')
        s, oe = pop(t, HIT['eu'] - 0.5, 0.5)
        label(cv, '2015 · 欧盟给刷卡交换费封顶', W / 2, 620, 40, GOLD, oe * o5, 'sans_black')
        for i, (n, v, key) in enumerate((('借记卡', '0.2', '借记卡'), ('信用卡', '0.3', '信用卡'))):
            x = 290 + i * 500; s, o = pop(t, WT('f5', key) - 0.3, 0.5)
            stat(cv, x, 820, v, '%', o * o5, col=GOLD_HI, size=130, usize=60)
            label(cv, n + ' · 上限', x, 930, 32, WHITE, o * o5, 'sans_bold')
        source(cv, '欧盟 2015/751 号条例（上限自 2015-12-09 起适用）；交换费由发卡行收取', o5, y=1300)


# ── 08 · 验证清单 ──
CHECKS = (('互相有用', '多一个用户，老用户得到的是更多，还是更挤？', GOLD),
          ('圈子够密', '用户在乎的人，有多少在里面？', (0.55, 0.78, 0.98)),
          ('很难两头用', '用户同时用着几家？对手拿补贴，能拉走多少人？', TEAL),
          ('风险', '用户在流失吗？另一头被接走了吗？连接方式会变吗？收得太狠了吗？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '网络效应验证清单', W / 2, 300, 68, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个前提 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 25), 190, y + 22, 25, o, 'sans_med', WHITE, 1.3)


# ── 09 · 答案 ──
FINAL_LINE = '三样都有，网络效应才是护城河'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    label(cv, '为什么人越多，产品反而越有价值？', W / 2, 400, 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    big(cv, '因为新来的人，', W / 2, 530, 62, a=o1, color=WHITE, glow=0.2)
    big(cv, '对已经在里面的人有用', W / 2, 640, 62, a=o1 * ease(lin(t, HIT['answer'] - 0.5, HIT['answer'])), color=WHITE, glow=0.2)
    o2 = ease(lin(t, T('z2') - 0.3, T('z2') + 0.2))
    label(cv, '用户多，只是人多', W / 2, 760, 38, (0.75, 0.76, 0.80), o2, 'sans_bold')
    for i, (n, _) in enumerate(PREMS):
        oo = ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2))
        chip(cv, n, 200 + i * 340, 870, oo, PCOL[i], 34)
    big(cv, FINAL_LINE, W / 2, 1010, 64, a=ease(lin(t, WT('z2', '三样都有') - 0.3, WT('z2', '三样都有') + 0.2)), grad=GOLDG, glow=0.7)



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
    (0.0, T('o2') - 0.3, sc_intro), (T('o2') - 0.3, T('o4') - 0.3, sc_bikes), (T('o4') - 0.3, T('o5') - 0.3, sc_wechat),
    (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('q1') - 0.3, sc_phone), (T('q1') - 0.3, T('a1') - 0.3, sc_metcalfe),
    (T('a1') - 0.3, T('b1') - 0.3, sc_mutual), (T('b1') - 0.3, T('c1') - 0.3, sc_dense), (T('c1') - 0.3, T('g1') - 0.3, sc_multi),
    (T('g1') - 0.3, T('f1') - 0.3, sc_china), (T('f1') - 0.3, T('k1') - 0.3, sc_fade), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist),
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
        for fr in range(f0, f1):
            p.stdin.write(to8(render(fr)).tobytes())
            if (fr - f0) % 150 == 0: print("chunk", f0, fr, flush=True)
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
