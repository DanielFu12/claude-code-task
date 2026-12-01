"""《一个市场，为什么只容得下几家公司？｜有效规模》全部分镜（1080×1920 · 30fps）。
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
    by = {}                       # 同一作者的多张图合并成一条，全部放在一行（不再往上叠，免得压到来源行）
    import re as _re
    for k in ks:
        au = _re.sub(r' at English Wiki.*$', '', _re.sub(r'^en:User:', '', CREDIT[k].get('artist', '')))[:24]
        by.setdefault(au, []).append(CREDIT[k].get('license', ''))
    parts = ['%s · %s' % (au, ' / '.join(dict.fromkeys(ls))) for au, ls in by.items()]
    s_ = '%s：%s · Wikimedia Commons' % (pre, ' ／ '.join(parts))
    # text() 有清晰度底线：24px 以下的细体一律按 24px 中等字重渲染，所以按 sans_med 24 量宽度；放不下就分两行
    if text_w(s_, 'sans_med', 24) > W - 112 and len(parts) > 1:
        h_ = (len(parts) + 1) // 2
        text(cv, '%s：%s ／' % (pre, ' ／ '.join(parts[:h_])), 56, y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)
        text(cv, '%s · Wikimedia Commons' % ' ／ '.join(parts[h_:]), 56, y + 30, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)
        return
    text(cv, s_, 56, y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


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
    """删除线：本来就压在文字上，不计入版面审计的图形掩膜"""
    if k <= 0: return
    import engine as _e
    g = _e.GMASK; _e.GMASK = None
    L = layer(); line(L, (x - w / 2, y), (x - w / 2 + w * k, y), 5); stroke_layer(cv, L, col, a, glow=0.5)
    _e.GMASK = g



# ═══════════════════════════ 第 08 期 · 有效规模 · 竖版分镜 ═══════════════════════════
# 画面母题：市场的“容量”（一条长条）÷ 最低有效规模（一块方块）= 装得下几家；后来者的账（钱埋进去拿不拿得回）。
# 不用城墙、护城河的画面。

def kv(cv, k, v, y, a, col=GOLD, vsize=60, x=W / 2):
    """一行：小标签 + 大数字（数字用 Oswald，单位用黑体）"""
    label(cv, k, x, y - 58, 28, GREY, a, 'sans_bold')
    num, unit = v
    stat(cv, x, y + 8, num, unit, a, col=col, size=vsize, usize=int(vsize * 0.42))


def pick(*ks):
    for k in ks:
        if has(k): return k
    return ''


def dust(cv, t, col, a):
    """背景浮尘：只是氛围，不计入版面审计的图形掩膜"""
    import engine as _e
    g = _e.GMASK; _e.GMASK = None; DUST.draw(cv, t, col, a); _e.GMASK = g


def fo(x): return 1 - ease(lin(x, 0.0, 0.5))


def fi(x): return ease(lin(x, 0.55, 1.0))


def yr_x(y, y0, y1, x0, x1): return x0 + (x1 - x0) * (y - y0) / (y1 - y0)


GATES = (('只装得下一两家', '除法除出来只有一两家'), ('进来的钱拿不回', '钱沉进去，后来的人不敢赌'), ('市场不再长大', '没有增量，只能抢你的客户'))
GCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
FM = GOLD                          # 分众 / 在位者
XC = (0.98, 0.56, 0.30)            # 新潮 / 后来者
MKT = (0.32, 0.36, 0.44)           # 市场长条
RAIL = (0.62, 0.70, 0.82)
KD = [(0.95, 0.76, 0.42), (0.98, 0.56, 0.30), (0.55, 0.78, 0.98), (0.40, 0.80, 0.72), (0.86, 0.52, 0.78),
      (0.70, 0.84, 0.46), (0.90, 0.30, 0.27), (0.62, 0.66, 0.78)]


def gate_nav(cv, active, a, y=250, done=()):
    """三关的固定导航条（02–04 段顶部）"""
    for i, (n, _) in enumerate(GATES):
        x = 200 + i * 340; on = i == active; ok = i in done; c = GCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 162, y - 32, x + 162, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 29 if on else 25, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def quote_card(cv, who, lines, x0, y0, x1, a, size=40, col=GOLD, reveal=1.0):
    h = 90 + len(lines) * size * 1.5
    card(cv, x0, y0, x1, y0 + h, (0.08, 0.08, 0.10), 0.9 * a, col, glow=0.3)
    label(cv, who, x0 + 36, y0 + 44, 26, col, a, 'sans_bold', anchor='l')
    quote_block(cv, lines, x0 + 36, y0 + 92 + size * 0.5, size, a, 'serif_semi', WHITE, 1.5, reveal=reveal)
    return y0 + h


def scorecard(cv, t, x0, y0, rows, a, w=940, mx=330):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 32, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 26, GREY, o, 'sans_med', anchor='l')


def strip(cv, x0, y, x1, a, h=96, name=None, col=MKT):
    """市场：一条长条（容量）"""
    if a <= 0.003: return
    L = layer(); rect(L, x0, y - h / 2, x1, y + h / 2, r=14); fill(cv, L, mix(col, INK, 0.65), 0.9 * a)
    L = layer(); rect(L, x0, y - h / 2, x1, y + h / 2, fill=False, w=3, r=14); stroke_layer(cv, L, col, a, glow=0.3)
    if name: label(cv, name, x0, y - h / 2 - 34, 26, GREY, a, 'sans_bold', anchor='l')


def block(cv, x0, x1, y, col, a, h=96, name=None, nsize=26, ok=True):
    """一家公司：放在长条里的一块（最低有效规模）；ok=False 表示跌到成本线以下（变红、变扁）"""
    if a <= 0.003 or x1 - x0 < 4: return
    hh = h - 14 if ok else (h - 14) * 0.62
    c = col if ok else RED
    L = layer(); rect(L, x0 + 4, y + (h - 14) / 2 - hh, x1 - 4, y + (h - 14) / 2, r=10); fill(cv, L, c, 0.85 * a)
    if name: label(cv, name, (x0 + x1) / 2, y + (h - 14) / 2 - hh / 2, nsize, INK, a, 'sans_black')


def coin(cv, x, y, a, col=GOLD, r=18):
    if a <= 0.003: return
    L = layer(); circle(L, (x, y), r, fill=True); fill(cv, L, col, 0.95 * a)
    L = layer(); circle(L, (x, y), r - 5, 2); stroke_layer(cv, L, mix(col, INK, 0.4), 0.9 * a)


def building(cv, x, y, w, h, a, col=(0.30, 0.33, 0.40), scr=None, scr_a=1.0):
    """一栋楼（楼宇点位）：scr 为电梯屏颜色"""
    if a <= 0.003: return
    L = layer(); rect(L, x - w / 2, y - h, x + w / 2, y, r=4); fill(cv, L, col, 0.9 * a)
    if scr is not None and scr_a > 0.003:
        L = layer(); rect(L, x - w * 0.22, y - h * 0.62, x + w * 0.22, y - h * 0.30, r=3); fill(cv, L, scr, 0.95 * a * scr_a)


# ── 引子 · 第一场：电梯广告 ──
_RNG = np.random.default_rng(11)
BLD = [(130 + (i % 9) * 103 + _RNG.uniform(-8, 8), 470 + (i // 9) * 118, _RNG.uniform(50, 70), _RNG.uniform(60, 100), _RNG.uniform(0, 1))
       for i in range(27)]   # (x, 底边 y, 宽, 高, 被新潮抢走的先后)


def city(cv, t, a, k_xc, k_merge, y_off=0):
    """一座城的楼宇点位：金色 = 分众，橙色 = 新潮；k_xc 新潮抢到的比例，k_merge 合并的进度"""
    for x, y, w, h, r in BLD:
        xc = r < 0.38 * k_xc
        col = mix(XC, FM, k_merge) if xc else FM
        building(cv, x, y + y_off, w, h, a, scr=col)


def sc_lift(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.8, T('o2') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '这些年', W / 2, 400, 40, GREY, o1, 'sans_bold')
        big(cv, '两场砸钱的价格战', W / 2, 500, 72, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, d) in enumerate((('第一场', '电梯广告'), ('第二场', '快递'))):
            ts = WT('o1', '两个行业') + 0.3 * i
            o = ease(lin(t, ts, ts + 0.4)) * o1; y = 700 + i * 170
            card(cv, 160, y - 60, 920, y + 60, (0.08, 0.08, 0.10), 0.9 * o, (FM, XC)[i], glow=0.3)
            label(cv, n, 220, y, 32, GREY, o, 'sans_bold', anchor='l')
            label(cv, d, 380, y, 44, WHITE, o, 'sans_black', anchor='l')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '第一场 · 电梯广告', W / 2, 300, 46, WHITE, o2, 'sans_black')
    k_xc = ease(lin(t, WT('o2', '新潮传媒') - 0.2, WT('o2', '分众传媒') + 0.8))
    k_m = ease(lin(t, HIT['merge'] - 0.8, HIT['merge'] + 0.6))
    city(cv, t, o2, k_xc, k_m)
    label(cv, '■ 分众传媒', 130, 750, 28, FM, o2, 'sans_black', anchor='l')
    label(cv, '■ 新潮传媒', 420, 750, 28, XC, o2 * ease(lin(t, WT('o2', '新潮传媒') - 0.3, WT('o2', '新潮传媒'))), 'sans_black', anchor='l')
    label(cv, '一座城的楼宇点位（示意）', 950, 750, 22, GREY, o2, 'sans_med', anchor='r')
    x3 = ease(lin(t, T('o3') - 0.6, T('o3') - 0.1)); x4 = ease(lin(t, T('o4') - 0.6, T('o4') - 0.1))
    oa = o2 * fo(x3)
    if oa > 0.003:
        for i, (s, hk) in enumerate((('2018 · 百度领投 21 亿元', 'xc21'), ('2019 · 京东投资', None))):
            ts = HIT['xc21'] if hk else WT('o2', '京东')
            s_, o = pop(t, ts - 0.4, 0.5)
            chip(cv, s, W / 2, 880 + i * 100, o * oa, XC, 32)
        oc = ease(lin(t, WT('o2', '挑战行业老大') - 0.3, WT('o2', '挑战行业老大') + 0.2)) * oa
        label(cv, '挑战行业老大', W / 2, 1100, 36, WHITE, oc, 'sans_black')
    ob = o2 * fi(x3) * fo(x4)
    if ob > 0.003:
        label(cv, '两家都打得很疼', W / 2, 840, 38, WHITE, ob, 'sans_black')
        ox = ease(lin(t, WT('o3', '亏了十亿多') - 0.6, WT('o3', '亏了十亿多') + 0.2)) * ob
        label(cv, '新潮 · 2018', 90, 930, 30, XC, ox, 'sans_black', anchor='l')
        label(cv, '收入 10.05 亿元 ｜ 净亏损 10.74 亿元', 990, 930, 30, WHITE, ox, 'sans_bold', anchor='r')
        of = ease(lin(t, WT('o3', '跟着大举扩张') - 0.3, WT('o3', '跟着大举扩张') + 0.2)) * ob
        label(cv, '分众 · 净利润', 90, 1010, 30, FM, of, 'sans_black', anchor='l')
        kd = ease(lin(t, HIT['fm_drop'] - 1.0, HIT['fm_drop'] + 0.3))
        for i, (yr, v) in enumerate(((2018, 58.23), (2019, 18.75))):
            y = 1080 + i * 70; oo = of * (1 if i == 0 else kd)
            label(cv, str(yr), 90, y, 30, GREY, oo, 'oswald', anchor='l')
            bar(cv, 210, y, 800, v / 60, FM if i == 0 else RED, oo, 34)
            label(cv, '%.2f 亿元' % v, 990, y, 28, FM if i == 0 else RED, oo, 'sans_black', anchor='r')
        s_, od = pop(t, HIT['fm_drop'] - 0.2, 0.5)
        chip(cv, '−67.8%', 520, 1220, od * ob, RED, 34)
        label(cv, '同期还有扩张成本、广告市场下行', 990, 1220, 22, GREY, od * ob, 'sans_med', anchor='r')
    oc = o2 * fi(x4)
    if oc > 0.003:
        for i, s in enumerate(('2025 · 分众宣布收购新潮', '2026-10 · 市场监管总局附加条件批准')):
            ts = WT('o4', '宣布收购新潮') if i == 0 else WT('o4', '附加条件')
            s_, o = pop(t, ts - 0.4, 0.5)
            chip(cv, s, W / 2, 880 + i * 100, o * oc, GOLD, 30)
        s_, om = pop(t, HIT['merge'] - 0.4, 0.5)
        big(cv, '行业第一和第二，合成了一家', W / 2, 1130, 52, a=om * oc, grad=GOLDG, glow=0.4)
    source(cv, '顾家家居公告（2019）；分众传媒 2018、2019 年年报；市场监管总局（2026-10-10）', o2, y=1300)


# ── 引子 · 第二场：快递 ──
def sc_express(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.4))
    label(cv, '第二场 · 快递', W / 2, 300, 46, WHITE, a, 'sans_black')
    kk = media(cv, t, T('o5') - 0.3, 'kuaidi_v', (), 90, 360, 990, 680, a, sat=0.85, gain=0.95)
    if not kk:   # 没有视频素材：画 8 张全国网（8 条并行的分拣线，包裹在上面跑）
        for i in range(8):
            y = 400 + i * 36; oo = a * ease(lin(t, T('o5') + 0.15 * i, T('o5') + 0.15 * i + 0.5))
            L = layer(); line(L, (120, y), (960, y), 4); stroke_layer(cv, L, KD[i], 0.7 * oo)
            for j in range(5):
                x = 120 + ((t * 120 * (1 + 0.1 * i) + j * 170 + i * 37) % 840)
                L = layer(); rect(L, x - 12, y - 10, x + 12, y + 10, r=3); fill(cv, L, KD[i], 0.9 * oo)
        label(cv, '前八名，各有一张全国网（示意）', W / 2, 690, 24, GREY, a, 'sans_med')
    for i, (s, ts) in enumerate((('2020 · 极兔速递在国内起网，低价抢市场', HIT['jt']), ('2021 · 宣布买下百世快递国内业务', WT('o5', '百世快递')))):
        s_, o = pop(t, ts - 0.4, 0.5)
        chip(cv, s, W / 2, 760 + i * 92, o * a, XC, 30)
    o6 = ease(lin(t, T('o6') - 0.3, T('o6') + 0.3)) * a
    label(cv, '平均每件快递的收入', W / 2, 980, 32, WHITE, o6, 'sans_black')
    kd = ease(lin(t, HIT['p751'] - 1.4, HIT['p751'] + 0.2))
    for i, (yr, v, col) in enumerate(((2020, 10.55, GREY), (2025, 7.51, RED))):
        y = 1060 + i * 76; oo = o6 * (ease(lin(t, WT('o6', '十块五毛五') - 0.4, WT('o6', '十块五毛五'))) if i == 0 else kd)
        label(cv, str(yr), 90, y, 32, GREY, oo, 'oswald', anchor='l')
        bar(cv, 210, y, 820, v / 11, col, oo, 38)
        label(cv, '%.2f 元' % v, 990, y, 32, col, oo, 'sans_black', anchor='r')
    s_, ofl = pop(t, HIT['floor'] - 0.4, 0.5)
    chip(cv, '义乌等地：给快递定了价格下限', W / 2, 1222, ofl * a, (0.98, 0.78, 0.35), 28)
    source(cv, '国家邮政局；单票收入 = 快递业务收入 ÷ 业务量；公开报道', o6, y=1300)
    cred(cv, [kk] if kk else [], a, y=1345)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o7') - 0.3, T('o7') + 0.3))
    label(cv, '同样是砸钱打价格战', W / 2, 300, 34, GREY, a, 'sans_bold')
    for i, (n, d, col, ts) in enumerate((('电梯广告', '老大把老二收进了门', FM, WT('o7', '老大把老二')),
                                         ('快递', '全国性的快递网还有七八张', XC, HIT['contrast']))):
        y0 = 380 + i * 330; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, 90, y0, 990, y0 + 260, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, 150, y0 + 70, 42, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, 150, y0 + 145, 36, col, o, 'sans_black', anchor='l')
        if i == 0:
            L = layer(); circle(L, (740, y0 + 215), 22, fill=True); fill(cv, L, FM, o)
            label(cv, '1 家', 790, y0 + 215, 28, FM, o, 'sans_black', anchor='l')
        else:
            for j in range(8):
                L = layer(); circle(L, (560 + j * 46, y0 + 215), 16, fill=True); fill(cv, L, KD[j], o)
    o7 = ease(lin(t, WT('o7', '差在哪') - 0.3, WT('o7', '差在哪') + 0.2))
    big(cv, '差在哪？', W / 2, 1150, 76, a=o7, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2))
    strip(cv, W / 2 - 400 * k, CY + 40, W / 2 + 400 * k, 0.8 * k, h=56)
    if k > 0.6: block(cv, W / 2 - 400 * k, W / 2 - 400 * k + 560 * k, CY + 40, GOLD, 0.8 * ease(lin(u, 0.6, 1.2)), h=56)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '一个市场，', W / 2, CY - 290, 92, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '为什么只容得下', W / 2, CY - 165, 84, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '几家公司？', W / 2, CY - 50, 84, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '有效规模', W / 2, CY + 190, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.3)
    label(cv, 'EFFICIENT SCALE', W / 2, CY + 285, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 08 期', W / 2, CY + 345, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 布法罗：两份报纸 ──
BN = (0.55, 0.78, 0.98)            # 布法罗晚报
CE = (0.80, 0.62, 0.52)            # 信使快报
PNL = [(1978, -291.3), (1979, -461.7), (1980, -280.5), (1981, -121.7), (1982, -121.5),
       (1983, 1935.2), (1984, 2732.8), (1985, 2992.1), (1986, 3473.6)]   # 税前利润，万美元（伯克希尔股东信）


def week(cv, t, x0, y0, a, k_sun):
    """布法罗的报纸市场：早报 / 晚报 × 周一到周六，外加周日版；k_sun 晚报伸进周日"""
    days = '一二三四五六'; cw = 92; rh = 86
    label(cv, '早报', x0 - 20, y0 + rh / 2, 28, CE, a, 'sans_black', anchor='r')
    label(cv, '晚报', x0 - 20, y0 + rh * 1.5 + 12, 28, BN, a, 'sans_black', anchor='r')
    for i, d in enumerate(days):
        x = x0 + i * cw
        label(cv, '周' + d, x + cw / 2, y0 - 30, 22, GREY, a, 'sans_med')
        L = layer(); rect(L, x + 4, y0, x + cw - 4, y0 + rh, r=8); fill(cv, L, CE, 0.75 * a)
        L = layer(); rect(L, x + 4, y0 + rh + 12, x + cw - 4, y0 + 2 * rh + 12, r=8); fill(cv, L, BN, 0.75 * a)
    xs = x0 + 6 * cw + 30
    label(cv, '周日', xs + 70, y0 - 30, 22, GREY, a, 'sans_med')
    L = layer(); rect(L, xs, y0, xs + 140, y0 + 2 * rh + 12, r=8); fill(cv, L, CE, 0.75 * a * (1 - 0.5 * k_sun))
    if k_sun > 0.003:
        L = layer(); rect(L, xs, y0 + (2 * rh + 12) * (1 - 0.5 * k_sun), xs + 140, y0 + 2 * rh + 12, r=8); fill(cv, L, BN, 0.85 * a * k_sun)
        L = layer(); rect(L, xs - 4, y0 - 4, xs + 144, y0 + 2 * rh + 16, fill=False, w=4, r=10); stroke_layer(cv, L, RED, a * k_sun, glow=0.8)


def pnl_chart(cv, t, x0, x1, y0, a, k):
    """1978–1986 税前利润柱：亏损向下（红），盈利向上（青）"""
    n = len(PNL); cw = (x1 - x0) / n; sc = 230 / 3500
    L = layer(); line(L, (x0, y0), (x1, y0), 3); stroke_layer(cv, L, GREY, 0.7 * a)
    for i, (yr, v) in enumerate(PNL):
        oo = a * ease(lin(k * n - i, 0.0, 1.0)); x = x0 + i * cw + cw / 2
        if oo <= 0.003: continue
        h = v * sc; col = TEAL if v > 0 else RED
        L = layer(); rect(L, x - cw * 0.32, min(y0, y0 - h), x + cw * 0.32, max(y0, y0 - h), r=4); fill(cv, L, col, 0.9 * oo)
        label(cv, "'%02d" % (yr % 100), x, y0 + 64 if v > 0 else y0 + 30 + abs(h) + 32, 22, GREY, oo, 'oswald')
    label(cv, '布法罗晚报 · 税前利润（万美元）', x0, y0 - 270, 24, GREY, a, 'sans_med', anchor='l')


def sc_buffalo(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x3 = ease(lin(t, T('p3') - 0.6, T('p3') - 0.1))
    label(cv, '1977 · 美国纽约州布法罗', W / 2, 290, 32, GREY, a, 'sans_bold')
    # 两份报纸：照片 + 报名
    kc = ease(lin(t, HIT['close'] - 0.4, HIT['close'] + 0.8))
    for i, (k, n, col) in enumerate((('bn_bldg', '《布法罗晚报》', BN), ('ce_bldg', '《信使快报》', CE))):
        x0 = 90 + i * 460; oo = a * (1 - 0.75 * kc if i == 1 else 1)
        pic(cv, k, x0, 340, x0 + 440, 590, oo, 1.0, edge=col, sat=0.7 if i == 0 else 0.7 * (1 - kc), gain=0.9 - 0.3 * kc * i)
        label(cv, n, x0 + 220, 630, 34, col, oo, 'sans_black')
    s_, ob = pop(t, HIT['bn1977'] - 0.4, 0.5)
    chip(cv, '伯克希尔买下', 310, 690, ob * a, BN, 26)
    if kc > 0.01:
        label(cv, '1982 年 9 月 停刊', 770, 690, 30, RED, a * kc, 'sans_black')
        L = layer(); line(L, (560, 360), (980, 575), 5); stroke_layer(cv, L, RED, a * kc * 0.8)
    ow = a * fo(x3)
    if ow > 0.003:
        oww = ease(lin(t, WT('p1', '各守一块') - 0.4, WT('p1', '各守一块') + 0.3)) * ow
        label(cv, '几十年来：各守一块', W / 2, 770, 32, WHITE, oww, 'sans_black')
        ks = ease(lin(t, HIT['sunday'] - 0.4, HIT['sunday'] + 0.6))
        week(cv, t, 180, 860, oww, ks)
        s_, oc_ = pop(t, HIT['court'] - 0.4, 0.5)
        chip(cv, '1977-11 · 《信使快报》起诉', W / 2, 1130, oc_ * ow, RED, 28)
        oh = ease(lin(t, WT('p2', '硬碰硬') - 0.3, WT('p2', '硬碰硬') + 0.2)) * ow
        label(cv, '同一块市场，硬碰硬', W / 2, 1220, 34, (0.98, 0.78, 0.35), oh, 'sans_black')
    op = a * fi(x3)
    if op > 0.003:
        pnl_chart(cv, t, 110, 970, 1040, op, ease(lin(t, T('p3') - 0.3, HIT['p34'] + 0.3)))
        s_, o19 = pop(t, HIT['p19'] - 0.4, 0.5)
        label(cv, '1983：1,935 万', 600, 845, 28, TEAL, o19 * op, 'sans_black')
        s_, o34 = pop(t, HIT['p34'] - 0.4, 0.5)
        label(cv, '1986：3,474 万', 860, 780, 28, TEAL, o34 * op, 'sans_black')
        label(cv, '1978–1982 年年亏损', 250, 1180, 26, RED, op, 'sans_black')
    source(cv, '伯克希尔 1978–1986 年致股东信；441 F. Supp. 628（1977）', a, y=1300)
    cred(cv, ['bn_bldg', 'ce_bldg'], a, y=1345)


# ── 01 · 为什么只剩一家：固定成本；一道除法；晨星 ──
def sc_divide(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, T('p5') - 0.6, T('p5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        big(cv, '为什么非要打到只剩一家？', W / 2, 330, 50, a=o1, color=WHITE, glow=0.2)
        of = ease(lin(t, HIT['fixed'] - 0.6, HIT['fixed'] + 0.2)) * o1
        for i, n in enumerate(('印刷厂', '发行网', '编辑部')):
            chip(cv, n, 240 + i * 300, 450, ease(lin(t, WT('p4', n) - 0.3, WT('p4', n) + 0.2)) * of, GREY, 32)
        label(cv, '大头是固定成本：读者少一半，成本砍不掉一半', W / 2, 545, 30, WHITE, of, 'sans_bold')
        # 一家独占 vs 两家平分：收入柱与成本线
        k2 = ease(lin(t, WT('p4', '分成两半') - 0.4, WT('p4', '分成两半') + 0.6))
        Y0, CL = 1100, 880
        for j, (n, frac, xx) in enumerate((('一家：读者全归它', 1.0, 300), ('两家：各分一半', 0.5, 760))):
            oo = of if j == 0 else of * k2
            hgt = 400 * frac; col = TEAL if hgt > Y0 - CL else RED
            for q in ((0,) if j == 0 else (-70, 70)):
                L = layer(); rect(L, xx + q - (110 if j == 0 else 55), Y0 - hgt, xx + q + (110 if j == 0 else 55), Y0, r=8); fill(cv, L, col, 0.85 * oo)
            label(cv, n, xx, Y0 + 45, 28, WHITE, oo, 'sans_bold')
        oc = of
        L = layer()
        for xx in range(110, 990, 28): line(L, (xx, CL), (xx + 14, CL), 3)
        stroke_layer(cv, L, (0.98, 0.78, 0.35), oc)
        label(cv, '成本线', 990, CL - 28, 24, (0.98, 0.78, 0.35), oc, 'sans_bold', anchor='r')
        oa = ease(lin(t, WT('p4', '广告商') - 0.3, WT('p4', '广告商') + 0.2)) * o1
        label(cv, '广告商更愿意投给读者最多的那一份', W / 2, 1220, 30, GOLD_HI, oa, 'sans_bold')
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    s_, oe = pop(t, HIT['es'] - 0.4, 0.5)
    big(cv, '有效规模', W / 2, 320, 70, a=oe * o2, grad=GOLDG, glow=0.5)
    od = ease(lin(t, HIT['divide'] - 0.3, HIT['divide'] + 0.3)) * o2
    card(cv, 90, 400, 990, 560, (0.08, 0.08, 0.10), 0.92 * od, GOLD, glow=0.3)
    label(cv, '市场有多大', 300, 480, 40, WHITE, od * ease(lin(t, WT('p5', '市场有多大') - 0.3, WT('p5', '市场有多大'))), 'sans_black')
    label(cv, '÷', 540, 480, 52, GOLD, od, 'sans_black')
    label(cv, '一家至少要做多大', 780, 480, 40, WHITE, od * ease(lin(t, WT('p5', '至少要做多大') - 0.3, WT('p5', '至少要做多大'))), 'sans_black')
    s_, om = pop(t, HIT['mes'] - 0.4, 0.5)
    chip(cv, '最低有效规模（第 04 期）', 780, 600, om * o2, GOLD, 26)
    label(cv, '≈ 装得下几家', W / 2, 680, 40, GOLD_HI, od, 'sans_black')
    # 长条与方块：放一块刚好；硬塞第二块，两块都跌到成本线以下
    X0, X1, Y = 110, 970, 860
    strip(cv, X0, Y, X1, o2, 110, '市场（示意）')
    kb = ease(lin(t, WT('p5', '最低有效规模') - 0.2, WT('p5', '最低有效规模') + 0.6))
    k2 = ease(lin(t, WT('p6', '挤进来') - 0.3, WT('p6', '挤进来') + 0.6)); kr = ease(lin(t, HIT['below'] - 0.4, HIT['below'] + 0.2))
    w1 = (X1 - X0) * (0.78 - 0.30 * k2)
    block(cv, X0, X0 + w1, Y, GOLD, o2 * kb, 110, '在位者', 28, ok=kr < 0.5)
    block(cv, X0 + w1, X0 + w1 + (X1 - X0) * 0.48 * k2, Y, XC, o2 * k2, 110, '后来者', 28, ok=kr < 0.5)
    ob = ease(lin(t, HIT['below'] - 0.4, HIT['below'] + 0.2)) * o2 * (1 - ease(lin(t, WT('p6', '干脆不来') - 0.2, WT('p6', '干脆不来') + 0.4)))
    label(cv, '一挤进来：大家都跌到成本线以下', W / 2, 990, 32, RED, ob, 'sans_black')
    oc = ease(lin(t, WT('p6', '干脆不来') + 0.3, WT('p6', '干脆不来') + 0.7)) * o2
    label(cv, '算清这笔账的人，干脆不来', W / 2, 990, 34, GOLD_HI, oc, 'sans_black')
    s_, oms = pop(t, HIT['morningstar'] - 0.5, 0.5)
    label(cv, '晨星：护城河的五种来源', W / 2, 1090, 28, GREY, oms * o2, 'sans_bold')
    for i, n in enumerate(('成本优势', '无形资产', '网络效应', '转换成本', '有效规模')):
        x = 150 + i * 195
        chip(cv, n, x, 1170, oms * o2, GOLD if i == 4 else GREY, 26 if i < 4 else 28)
    source(cv, '晨星经济护城河评级方法；除法为示意', o2, y=1300)


# ── 01 · 巴菲特 1984；三关 ──
def sc_quote(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p7') - 0.3, T('p7') + 0.4))
    x8 = ease(lin(t, T('p8') - 0.6, T('p8') - 0.1))
    o1 = a * fo(x8)
    if o1 > 0.003:
        pic(cv, 'buffett_2015', 90, 300, 990, 700, o1, 1.25, cy=0.32, edge=GOLD, sat=0.8, gain=0.9)
        quote_card(cv, '巴菲特 · 1984 年致股东信', ['一流报纸的利润很好，', '可三流报纸的利润一样好，甚至更好，', '只要它在本地是独大的那一份。'],
                   90, 760, 990, o1, 40, GOLD, reveal=ease(lin(t, T('p7'), WT('p7', '独大的那一份') + 0.5)))
        source(cv, '伯克希尔 1984 年致股东信', o1, y=1300)
        cred(cv, ['buffett_2015'], o1, y=1345)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    label(cv, '这道除法，只告诉我们装得下几家', W / 2, 380, 34, GREY, o2, 'sans_bold')
    ot = ease(lin(t, WT('p8', '真的不敢来') - 0.4, WT('p8', '真的不敢来') + 0.2)) * o2
    big(cv, '要让后来的人真的不敢来', W / 2, 490, 56, a=ot, grad=GOLDG, glow=0.4)
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.2, 0.5); y = 680 + i * 180
        card(cv, 120, y - 70, 960, y + 70, mix(GCOL[i], INK, 0.86), 0.92 * o * o2, GCOL[i], glow=0.4)
        label(cv, '①②③'[i], 190, y, 48, GCOL[i], o * o2, 'sans_black')
        label(cv, n, 260, y - 22, 40, GCOL[i], o * o2, 'sans_black', anchor='l')
        label(cv, d, 260, y + 30, 26, WHITE, o * o2, 'sans_med', anchor='l')


# ── 02 · 第一关：只装得下一两家 ──
def sc_gate1(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '布法罗的报纸', W / 2, 380, 40, WHITE, o1, 'sans_black')
        X0, X1, Y = 110, 970, 620
        strip(cv, X0, Y, X1, o1, 120, '分子：一座城的读者和广告')
        k1 = ease(lin(t, WT('a1', '分母') - 0.3, WT('a1', '分母') + 0.4))
        label(cv, '分母：一整套印刷厂和编辑部', X0, Y + 110, 26, GREY, o1 * k1, 'sans_bold', anchor='l')
        kc = ease(lin(t, WT('a1', '一旦争同一块市场') - 0.3, HIT['only1'] + 0.2)) if 'only1' in HIT else 0
        ks = ease(lin(t, T('a1') + 0.8, T('a1') + 1.5)) * (1 - kc)
        # 各守一块：早报 / 晚报各占半条，相安无事
        block(cv, X0, X0 + (X1 - X0) * 0.5, Y, CE, o1 * ks, 120, '早报 + 周日' if kc < 0.05 else None, 26)
        block(cv, X0 + (X1 - X0) * 0.5, X1, Y, BN, o1 * ks, 120, '晚报' if kc < 0.05 else None, 26)
        label(cv, '各守一块：相安无事', W / 2, 820, 32, TEAL, o1 * ks, 'sans_black')
        # 争同一块：只装得下一家
        block(cv, X0, X0 + (X1 - X0) * (0.5 + 0.5 * kc), Y, BN, o1 * kc, 120, '一份报纸' if kc > 0.95 else None, 28)
        s_, oo = pop(t, HIT['only1'] - 0.3, 0.5)
        big(cv, '争同一块市场，只装得下一家', W / 2, 900, 48, a=oo * o1, grad=GOLDG, glow=0.4)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '再看开头的快递', W / 2, 380, 40, WHITE, o2, 'sans_black')
    X0, X1, Y = 90, 990, 600
    s_, ok_ = pop(t, HIT['kd2000'] - 0.4, 0.5)
    strip(cv, X0, Y, X1, o2, 120, '2025 年全国快递量：1,989.5 亿件')
    kb = ease(lin(t, HIT['cr8'] - 0.8, HIT['cr8'] + 0.6))
    shares = (0.19, 0.155, 0.135, 0.13, 0.115, 0.075, 0.035, 0.03)   # 示意：前八名合计 86.8%
    x = X0
    for i, s in enumerate(shares):
        w = (X1 - X0) * s * kb
        block(cv, x, x + w, Y, KD[i], o2, 120); x += w
    s8, o8 = pop(t, HIT['cr8'] - 0.3, 0.5)
    label(cv, '前八名合计 86.8%（品牌集中度指数 CR8）', W / 2, 720, 30, WHITE, o8 * o2, 'sans_black')
    oq = ease(lin(t, WT('a2', '寡头') - 0.3, WT('a2', '寡头') + 0.2)) * o2
    label(cv, '看上去：标准的寡头', W / 2, 790, 30, GREY, oq, 'sans_bold')
    o3 = ease(lin(t, T('a3') - 0.3, T('a3') + 0.3)) * o2
    label(cv, '可一张全国网，只占其中一部分：', W / 2, 890, 32, WHITE, o3, 'sans_bold')
    ok3 = ease(lin(t, WT('a3', '好几张全国网') - 0.3, WT('a3', '好几张全国网') + 0.2)) * o2
    label(cv, '这个市场，装得下好几张全国网', W / 2, 950, 36, (0.98, 0.78, 0.35), ok3, 'sans_black')
    s_, od = pop(t, HIT['down'] - 0.5, 0.5)
    label(cv, '每家都想把网填满 → 价格一路往下走', W / 2, 1030, 32, RED, od * o2, 'sans_black')
    s_, orr = pop(t, HIT['rank'] - 0.6, 0.5)
    big(cv, '装得下几家，看的是除法', W / 2, 1140, 52, a=orr * o2, grad=GOLDG, glow=0.4)
    label(cv, '不是排名', W / 2, 1220, 40, WHITE, orr * o2, 'sans_black')
    source(cv, '国家邮政局（2026-01）；各段宽度为示意', o2, y=1300)


# ── 03 · 第二关：进来的钱拿不回 ──
def door(cv, x, y, a, k_in, k_out, col=XC):
    """进门 / 出门：钱进去，能不能出来"""
    L = layer(); rect(L, x - 90, y - 130, x + 90, y + 130, fill=False, w=5, r=8); stroke_layer(cv, L, GREY, a)
    coin(cv, x - 260 + 260 * k_in, y - 40, a * (1 - 0.0 * k_out), col)
    if k_out > 0.003: coin(cv, x + 260 * k_out, y + 50, a, col)
    L = layer(); arrow(L, (x - 240, y - 90), (x - 110, y - 90), 4, 14); stroke_layer(cv, L, col, a * 0.8)
    L = layer(); arrow(L, (x + 110, y + 100), (x + 240, y + 100), 4, 14); stroke_layer(cv, L, col, a * 0.8 * (k_out > 0.003))


def sc_gate2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    label(cv, '就算市场只装得下一家', W / 2, 380, 36, WHITE, a, 'sans_black')
    ki = ease(lin(t, WT('b1', '进门不贵') - 0.3, WT('b1', '进门不贵') + 0.6))
    ko = ease(lin(t, WT('b1', '把钱拿回去') - 0.3, WT('b1', '把钱拿回去') + 0.6)) if '把钱拿回去' in tl_text('b1') else 0
    door(cv, W / 2, 640, a, ki, ko)
    label(cv, '进门不贵', W / 2 - 260, 470, 30, XC, a * ki, 'sans_black')
    label(cv, '亏了能拿回去', W / 2 + 260, 820, 30, XC, a * ko, 'sans_black')
    og = ease(lin(t, WT('b1', '赌一把') - 0.3, WT('b1', '赌一把') + 0.2)) * a
    label(cv, '后来的人，就会进来赌一把', W / 2, 900, 34, (0.98, 0.78, 0.35), og, 'sans_black')
    ob = ease(lin(t, HIT['baumol'] - 0.6, HIT['baumol'] + 0.2)) * a
    card(cv, 90, 970, 990, 1240, (0.08, 0.08, 0.10), 0.92 * ob, GOLD, glow=0.3)
    label(cv, '鲍莫尔 · 1982 · “可竞争市场”', 130, 1020, 28, GOLD, ob, 'sans_bold', anchor='l')
    label(cv, '只要进出自由、进来的钱随时拿得回去，', 130, 1090, 30, WHITE, ob, 'sans_bold', anchor='l')
    on_ = ease(lin(t, WT('b2', '不敢乱涨价') - 0.3, WT('b2', '不敢乱涨价') + 0.2)) * ob
    label(cv, '哪怕只有一家公司，也不敢乱涨价', 130, 1150, 30, WHITE, on_, 'sans_bold', anchor='l')
    oi = ease(lin(t, WT('b2', '有人进来') - 0.3, WT('b2', '有人进来') + 0.2)) * ob
    label(cv, '——一涨价，就会有人进来', 130, 1205, 28, GREY, oi, 'sans_med', anchor='l')
    source(cv, 'Baumol, “Contestable Markets”, American Economic Review, 1982', ob, y=1300)


def tl_text(lid): return next(s['text'] for s in tl.d['segs'] if s['id'] == lid)


def sc_rail(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b3') - 0.3, T('b3') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    label(cv, '美国的铁路：正好相反', W / 2, 360, 38, WHITE, a, 'sans_black')
    kr = media(cv, t, T('b3') - 0.3, 'bnsf_v', ('up1',), 90, 410, 990, 700, a, sat=0.85, gain=0.95)
    k5 = ease(lin(t, T('b5') - 0.8, T('b5') - 0.2))   # 视频 40 秒：b5 起换成照片，不放定格
    if kr.startswith('v_') and k5 > 0.003 and has('up1'): pic(cv, 'up1', 90, 410, 990, 700, a * k5, 1.0, edge=GOLD, sat=0.85, gain=0.95)
    if kr.startswith('v_') and k5 > 0.5 and has('up1'): kr = 'up1'
    s_, oa = pop(t, HIT['allin'] - 0.5, 0.5)
    chip(cv, '2009 · 巴菲特宣布买下 BNSF：“对美国经济未来的一次全押”', W / 2, 760, oa * a, GOLD, 26)
    ow = ease(lin(t, WT('b3', '美国西部') - 0.3, WT('b3', '美国西部') + 0.3)) * a
    label(cv, '美国西部跨州干线，基本只属于两家', W / 2, 840, 30, WHITE, ow, 'sans_black')
    for i, n in enumerate(('BNSF', '联合太平洋')):
        chip(cv, n, 380 + i * 320, 905, ow * ease(lin(t, HIT['two'] - 0.4 - (0.8 if i == 0 else 0), HIT['two'] + 0.1)), RAIL, 30)
    # 钢轨：钱埋进去；旁边一条虚线新铁路
    x4 = ease(lin(t, T('b4') - 0.3, T('b4') + 0.3)); x5 = ease(lin(t, T('b5') - 0.3, T('b5') + 0.3))
    ob = a * x4 * (1 - x5)
    if ob > 0.003:
        Y = 1030
        L = layer(); line(L, (110, Y - 14), (970, Y - 14), 4); line(L, (110, Y + 14), (970, Y + 14), 4)
        for x in range(120, 970, 40): line(L, (x, Y - 24), (x, Y + 24), 3)
        stroke_layer(cv, L, RAIL, ob)
        kb = ease(lin(t, WT('b4', '搬不走') - 0.6, WT('b4', '搬不走') + 0.2))
        for i in range(5): coin(cv, 220 + i * 160, Y - 80 + 80 * kb, ob * (1 - 0.5 * kb), GOLD, 16)
        label(cv, '钢轨铺下就搬不走：钱埋在了地里', W / 2, 960, 28, GOLD_HI, ob * kb, 'sans_black')
        kn = ease(lin(t, WT('b4', '旁边再修一条') - 0.3, WT('b4', '几千公里的铁路') + 0.4))
        L = layer()
        for x in range(110, int(110 + 860 * kn), 36): line(L, (x, Y + 90), (x + 18, Y + 90), 4)
        stroke_layer(cv, L, XC, ob)
        label(cv, '再修一条？货还是那么多，几家一分，谁都回不了本', W / 2, Y + 150, 26, XC, ob * ease(lin(t, WT('b4', '回不了本') - 0.6, WT('b4', '回不了本'))), 'sans_bold')
    oc = a * x5
    if oc > 0.003:
        label(cv, '美国铁路总里程（英里）', W / 2, 960, 28, GREY, oc, 'sans_bold')
        km = ease(lin(t, HIT['miles'] - 1.2, HIT['miles'] + 0.2))
        for i, (n, v, col, oo) in enumerate((('1916 年最高', 254037, GREY, oc), ('如今', 140000, RAIL, oc * km))):
            y = 1030 + i * 66
            label(cv, n, 90, y, 28, col, oo, 'sans_black', anchor='l')
            bar(cv, 280, y, 820, v / 260000, col, oo, 32)
            label(cv, '约 %d 万' % round(v / 10000), 990, y, 28, col, oo, 'sans_black', anchor='r')
        orr = ease(lin(t, WT('b5', '很少有人再修') - 0.3, WT('b5', '很少有人再修') + 0.2)) * oc
        label(cv, '老线拆了不少，很少有人再修新线去抢生意', W / 2, 1170, 26, WHITE, orr, 'sans_bold')
        s_, o23 = pop(t, HIT['bnsf235'] - 0.5, 0.5)
        label(cv, '2025 · BNSF 每收入 100 美元，净赚约 23.5 美元', W / 2, 1232, 28, GOLD_HI, o23 * oc, 'sans_black')
    source(cv, 'BNSF SEC Form 425（2009）；美国铁路协会；伯克希尔 2025 年年报', a, y=1300)
    cred(cv, [kr], a, y=1345)


def sc_screen(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b6') - 0.3, T('b6') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    label(cv, '电梯广告就不一样', W / 2, 360, 40, WHITE, a, 'sans_black')
    ki = ease(lin(t, WT('b6', '装一块屏') - 0.3, WT('b6', '装一块屏') + 0.6))
    building(cv, W / 2, 900, 260, 420, a, scr=XC, scr_a=ki)
    label(cv, '装一块屏、签一份物业合同', W / 2, 960, 30, WHITE, a * ki, 'sans_black')
    label(cv, '比修一条铁路便宜得多', W / 2, 1010, 28, GREY, a * ki, 'sans_bold')
    for i in range(3): coin(cv, 260 + 120 * ki + i * 40, 560, a * ki * (1 - ease(lin(t, WT('b6', '换了个主人') - 0.4, WT('b6', '换了个主人') + 0.4))), XC, 16)
    s_, or_ = pop(t, WT('b6', '重新抢') - 0.4, 0.5)
    chip(cv, '合同到期，点位还能重新抢', W / 2, 1080, or_ * a, XC, 28)
    s_, o78 = pop(t, HIT['xcsold'] - 0.5, 0.5)
    chip(cv, '2025 · 分众以约 78 亿元收购新潮九成股权', W / 2, 1160, o78 * a, GOLD, 28)
    kh = ease(lin(t, WT('b6', '换了个主人') - 0.4, WT('b6', '换了个主人') + 0.6))
    if kh > 0.003:
        building(cv, W / 2, 900, 260, 420, a * kh, scr=FM)
        for i in range(3): coin(cv, 700 + 160 * kh + i * 40, 560, a * kh, XC, 16)
        label(cv, '点位和屏幕：换了个主人，接着用', W / 2, 440, 30, GOLD_HI, a * kh, 'sans_black')
    s_, obl = pop(t, HIT['bleed'] - 0.8, 0.5)
    big(cv, '进来的钱拿得回，后来的人就敢来', W / 2, 1232, 42, a=obl * a, grad=GOLDG, glow=0.4)
    source(cv, '分众传媒公告（2025）：收购新潮 90.02% 股权，对价约 77.94 亿元', a, y=1300)


# ── 04 · 第三关：市场不再长大 ──
def sc_grow(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '市场还在快速增长时', W / 2, 400, 38, WHITE, o1, 'sans_black')
        X0, Y = 110, 640
        kg = ease(lin(t, T('c1') + 1.0, WT('c1', '新增的那一块') + 0.6))
        X1 = 600 + 370 * kg
        strip(cv, X0, Y, X1, o1, 120, '市场')
        block(cv, X0, 600, Y, GOLD, o1, 120, '在位者', 28)
        kn = ease(lin(t, WT('c1', '新增的那一块') - 0.3, WT('c1', '新增的那一块') + 0.5))
        block(cv, 600, 600 + 370 * kn, Y, XC, o1 * kn, 120, '后来者', 28)
        label(cv, '新增的一块', 785, Y + 110, 26, XC, o1 * kg, 'sans_bold')
        label(cv, '后来的人不用抢你的客户，接住新增的那一块就够大', W / 2, 860, 28, (0.98, 0.78, 0.35), o1 * kn, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '布法罗：一座不再长大的城', W / 2, 380, 40, WHITE, o2, 'sans_black')
    pic(cv, 'buffalo', 90, 430, 990, 690, o2, 1.0, edge=BN, sat=0.75, gain=0.9)
    label(cv, '伊利县人口', W / 2, 760, 30, GREY, o2, 'sans_bold')
    for i, (yr, v, col, key) in enumerate(((1970, 111.3, GREY, '一九七零年'), (1980, 101.5, GREY, None), (1988, 96.6, RED, '九十七万'))):
        ts = WT('c2', key) if key else (WT('c2', '一九七零年') + HIT['erie']) / 2
        oo = ease(lin(t, ts - 0.5, ts + 0.1)) * o2; y = 840 + i * 76
        label(cv, str(yr), 90, y, 32, GREY, oo, 'oswald', anchor='l')
        bar(cv, 210, y, 820, v / 115, col, oo, 38)
        label(cv, '%.1f 万' % v, 990, y, 30, col, oo, 'sans_black', anchor='r')
    s_, oc = pop(t, WT('c2', '不再长大的城') - 0.4, 0.5)
    big(cv, '很难再养出第二份报纸', W / 2, 1150, 52, a=oc * o2, grad=GOLDG, glow=0.4)
    source(cv, '伯克希尔 1989 年致股东信（1988 年为估计数）', o2, y=1300)
    cred(cv, ['buffalo'], o2, y=1345)


def sc_airport(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    gate_nav(cv, 2, a, done=(0, 1))
    x5 = ease(lin(t, T('c5') - 0.6, T('c5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        label(cv, '北京的机场', W / 2, 360, 40, WHITE, o1, 'sans_black')
        kd = ease(lin(t, HIT['daxing'] - 0.5, HIT['daxing'] + 0.4))
        pic(cv, 'pek_t3', 90, 410, 530 if kd > 0.01 else 990, 680, o1, 1.0, edge=GOLD, sat=0.8, gain=0.9)
        if kd > 0.01: pic(cv, pick('daxing', 'daxing2'), 550, 410, 990, 680, o1 * kd, 1.0, edge=BN, sat=0.8, gain=0.9)
        label(cv, '首都机场', 310, 720, 30, GOLD, o1, 'sans_black')
        label(cv, '大兴机场 · 2019 年 9 月投运', 770, 720, 28, BN, o1 * kd, 'sans_black')
        s_, o1y = pop(t, HIT['pek1'] - 0.4, 0.5)
        chip(cv, '2018、2019 年：都超过 1 亿人次 · 一座机场快装不下了', W / 2, 800, o1y * o1, GOLD, 26)
        o4 = ease(lin(t, T('c4') - 0.3, T('c4') + 0.3)) * o1
        label(cv, '首都机场旅客吞吐量', W / 2, 890, 28, GREY, o4, 'sans_bold')
        k25 = ease(lin(t, WT('c4', '七千多万人次') - 0.5, WT('c4', '少了约三成') + 0.3))
        for i, (yr, v, col, oo) in enumerate(((2019, 10000, GOLD, o4), (2025, 7074, RED, o4 * k25))):
            y = 960 + i * 70
            label(cv, str(yr), 90, y, 30, GREY, oo, 'oswald', anchor='l')
            bar(cv, 210, y, 820, v / 10500, col, oo, 34)
            label(cv, '1 亿多' if i == 0 else '7,074 万', 990, y, 28, col, oo, 'sans_black', anchor='r')
        s_, ol = pop(t, HIT['pek_loss'] - 0.5, 0.5)
        label(cv, '北京首都机场股份 · 2025 年亏损 6.3 亿元', W / 2, 1140, 30, RED, ol * o1, 'sans_black')
        on_ = ease(lin(t, WT('c4', '不止一个') - 0.3, WT('c4', '不止一个') + 0.2)) * o1
        label(cv, '原因不止一个，大兴分走客流是其中之一', W / 2, 1210, 28, GREY, on_, 'sans_bold')
        source(cv, '民航局机场生产统计公报；北京首都机场股份 2025 年业绩公告', o1, y=1300)
        cred(cv, ['pek_t3'] + ([pick('daxing', 'daxing2')] if kd > 0.5 else []), o1, y=1345)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    x6 = ease(lin(t, T('c6') - 0.6, T('c6') - 0.1))
    oa = o2 * fo(x6)
    if oa > 0.003:
        label(cv, '回头看快递', W / 2, 400, 40, WHITE, oa, 'sans_black')
        label(cv, '全国快递业务量 · 同比增长', W / 2, 520, 28, GREY, oa, 'sans_bold')
        s_, o31 = pop(t, HIT['kd31'] - 0.5, 0.5)
        stat(cv, W / 2, 680, '+31.2%', '', o31 * oa, col=XC, size=150, usize=40)
        label(cv, '2020 年：833.6 亿件', W / 2, 800, 32, WHITE, o31 * oa, 'sans_black')
        oj = ease(lin(t, WT('c5', '极兔') - 0.3, WT('c5', '极兔') + 0.2)) * oa
        chip(cv, '极兔正是在这一年起网的', W / 2, 900, oj, XC, 32)
        ol = ease(lin(t, WT('c5', '落脚') - 0.6, WT('c5', '落脚'))) * oa
        big(cv, '市场增长得快，后来的人就有地方落脚', W / 2, 1050, 40, a=ol, grad=GOLDG, glow=0.4)
        source(cv, '国家邮政局 2020 年邮政行业运行情况', oa, y=1300)
    ob = o2 * fi(x6)
    if ob > 0.003:
        big(cv, '回答开头的问题', W / 2, 360, 52, a=ob, grad=GOLDG, glow=0.4)
        for i, (n, col, rows, ts, end_) in enumerate((
                ('电梯广告', FM, (('只装得下一两家', '✓'), ('进来的钱拿不回', '✗'), ('市场不再长大', '✓')), WT('c6', '电梯广告'), '进得来，赚不到钱，并进了老大'),
                ('快递', XC, (('只装得下一两家', '✗'), ('进来的钱拿不回', '?'), ('市场不再长大', '✗')), WT('c6', '快递'), '装得下好几张网，市场还在长'))):
            o = ease(lin(t, ts - 0.3, ts + 0.3)) * ob; y0 = 450 + i * 400
            card(cv, 90, y0, 990, y0 + 360, mix(col, INK, 0.88), 0.92 * o, col, glow=0.3)
            label(cv, n, 140, y0 + 55, 40, col, o, 'sans_black', anchor='l')
            for j, (g, mk) in enumerate(rows):
                y = y0 + 125 + j * 62
                label(cv, g, 160, y, 28, WHITE, o, 'sans_bold', anchor='l')
                check(cv, 520, y, mk, o, 36)
            label(cv, end_, 140, y0 + 320, 28, GOLD_HI, o * ease(lin(t, ts + 1.0, ts + 1.6)), 'sans_black', anchor='l')


# ── 05 · 中国考题 ──
def sc_focus(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三关，给两家中国公司做个体检', W / 2, 280, 30, GREY, a, 'sans_bold')
    big(cv, '分众传媒', W / 2, 360, 70, a=a, grad=GOLDG, glow=0.4)
    city(cv, t, a, 0, 0, y_off=60)
    og = ease(lin(t, HIT['half'] - 0.5, HIT['half'] + 0.2)) * a
    label(cv, '合并前份额 50%–55%（监管认定，2024）', W / 2, 810, 30, WHITE, og, 'sans_black')
    rows = (('只装得下一两家', '✓', '一张大网就够；很多楼盘签独家合同', WT('g2', '基本过了')),
            ('进来的钱拿不回', '?', '进门的钱不算多，也拿得回来', HIT['q']),
            ('市场不再长大', '✓', '2025 年收入只增长 4%', WT('g4', '基本过了')))
    scorecard(cv, t, 70, 840, rows, a * ease(lin(t, WT('g2', '第一关') - 0.4, WT('g2', '第一关'))), w=940, mx=320)
    s_, op = pop(t, HIT['cap'] - 0.5, 0.5)
    label(cv, '监管条件之一：各城市成交价 5 年内不得高于合并前', W / 2, 1250, 28, (0.98, 0.78, 0.35), op * a, 'sans_black')
    source(cv, '市场监管总局公告（2026-10-10）；分众传媒 2025 年年报', a, y=1300)


def tower_icon(cv, x, y, h, a, k_ant=1.0):
    L = layer(); line(L, (x - h * 0.22, y), (x, y - h), 5); line(L, (x + h * 0.22, y), (x, y - h), 5)
    for f in (0.3, 0.55, 0.78): line(L, (x - h * 0.22 * (1 - f), y - h * f), (x + h * 0.22 * (1 - f), y - h * f), 3)
    stroke_layer(cv, L, GREY, a)
    for i, col in enumerate(((0.40, 0.80, 0.72), (0.90, 0.30, 0.27), (0.45, 0.64, 0.80))):
        o = a * clamp(k_ant * 3 - i)
        L = layer(); rect(L, x - 14 + (i - 1) * 34, y - h * 0.92 - 30, x + 14 + (i - 1) * 34, y - h * 0.92 + 20, r=4); fill(cv, L, col, o)


def sc_tower(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g6') - 0.3, T('g6') + 0.4))
    big(cv, '中国铁塔', W / 2, 330, 70, a=a, grad=GOLDG, glow=0.4)
    x8 = ease(lin(t, T('g8') - 0.6, T('g8') - 0.1))
    o1 = a * fo(x8)
    kt = pick('tower')
    if o1 > 0.003:
        if kt: pic(cv, kt, 90, 400, 990, 690, o1, 1.0, edge=GOLD, sat=0.8, gain=0.9)
        else: tower_icon(cv, W / 2, 690, 260, o1, ease(lin(t, WT('g6', '运营商的天线') - 0.3, WT('g6', '运营商的天线') + 0.9)))
        label(cv, '一座塔，挂好几家运营商的天线', W / 2, 740, 30, WHITE, o1, 'sans_black')
        for i, (k_, v, ts) in enumerate((('塔类站址', ('214.9', '万个'), WT('g6', '二百一十多万')), ('平均每座的客户', ('1.79', '家'), HIT['t179']))):
            s_, o = pop(t, ts - 0.4, 0.5)
            kv(cv, k_, v, 840, o * o1, col=GOLD, vsize=60, x=290 + i * 500)
        rows = (('只装得下一两家', '✓', '一个站址，一座塔就够', WT('g7', '一座塔就够')),
                ('进来的钱拿不回', '✓', '钱埋在塔里', WT('g7', '拿不回')),
                ('市场不再长大', '✓', '站址一年只增加 2.6%', WT('g7', '百分之二点六')))
        scorecard(cv, t, 70, 900, rows, o1 * ease(lin(t, T('g7') - 0.4, T('g7'))), w=940, mx=320)
        if kt: cred(cv, [kt], o1, y=1345)
    o2 = a * fi(x8)
    if o2 > 0.003:
        tower_icon(cv, W / 2, 760, 300, o2)
        for i, (n, col) in enumerate((('中国移动', (0.45, 0.64, 0.80)), ('中国联通', (0.90, 0.30, 0.27)), ('中国电信', (0.40, 0.80, 0.72)))):
            x = 200 + i * 340; o = ease(lin(t, WT('g8', n) - 0.3, WT('g8', n) + 0.2)) * o2
            chip(cv, n, x, 860, o, col, 30)
        os_ = ease(lin(t, WT('g8', '大股东') - 0.3, WT('g8', '大股东') + 0.2)) * o2
        label(cv, '客户只有三家，又都是它的大股东', W / 2, 940, 32, WHITE, os_, 'sans_black')
        oc = ease(lin(t, WT('g8', '成本加上') - 0.3, WT('g8', '成本加上') + 0.2)) * o2
        chip(cv, '租金按协议：建塔成本 + 一定的加成', W / 2, 1015, oc, GREY, 28)
        s_, o11 = pop(t, HIT['t116'] - 0.5, 0.5)
        label(cv, '2025 · 每收入 100 元，净赚约 11.6 元', W / 2, 1095, 32, GOLD_HI, o11 * o2, 'sans_black')
        s_, ow = pop(t, HIT['who'] - 0.8, 0.5)
        big(cv, '赚多少，还要看价格由谁说了算', W / 2, 1200, 44, a=ow * o2, grad=GOLDG, glow=0.4)
    source(cv, '中国铁塔 2025 年全年业绩公告；中国铁塔招股书（2018）；商务定价协议公告', a, y=1300)


# ── 06 · 有效规模也会失效 ──
def sc_fail(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x4 = ease(lin(t, T('f4') - 0.6, T('f4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        big(cv, '有效规模也会失效', W / 2, 320, 56, a=o1, color=WHITE, glow=0.2)
        for i, (n, ts) in enumerate((('① 边界被打开', WT('f1', '边界被打开')), ('② 门槛被拆低', WT('f1', '门槛被拆低')))):
            s_, o = pop(t, ts - 0.3, 0.5)
            chip(cv, n, 300 + i * 480, 420, o * o1, RED, 34)
        kp = media(cv, t, T('f1') - 0.3, vpick('press_v', 'press_v2'), ('bn_press', 'bn_1908'), 90, 480, 990, 720, o1, edge=BN, sat=0.6, gain=0.85)
        if kp: label(cv, '示意：报纸印刷', 110, 505, 22, WHITE, o1 * (1 - ease(lin(t, T('f3') - 0.6, T('f3') - 0.3))), 'sans_bold', anchor='l')
        # 一座城的边界：圆圈里只有一份报纸；边界溶开，外面的网站涌进来
        C = (W / 2, 990); kb = ease(lin(t, HIT['fail1'] - 0.2, HIT['web'] + 0.6))
        L = layer()
        if kb < 0.02: circle(L, C, 170, 4)
        else:
            for k_ in range(24):
                a0 = k_ * 15; arc(L, C, 170 + 40 * kb, a0, a0 + 15 * (1 - 0.6 * kb), 4)
        o3 = ease(lin(t, T('f3') - 0.3, T('f3') + 0.3)) * o1
        ob_ = ease(lin(t, T('f2') - 0.4, T('f2'))) * o1 * (1 - ease(lin(t, T('f3') - 0.6, T('f3') - 0.3)))
        stroke_layer(cv, L, BN, ob_)
        label(cv, '本地报纸', C[0], C[1], 34, BN, ob_, 'sans_black')
        for i in range(8):
            ang = math.radians(i * 45 + 20); r = 330
            chip(cv, '网站', C[0] + r * math.cos(ang), C[1] + r * 0.72 * math.sin(ang), ob_ * kb, GREY, 22)
        if o3 > 0.003:
            card(cv, 70, 460, 1010, 1240, (0.06, 0.06, 0.08), 0.97 * o3, None, glow=0.0)
            label(cv, '报纸的一大块收入：分类广告', W / 2, 820, 34, WHITE, o3, 'sans_black')
            kf = ease(lin(t, WT('f3', '分类广告网站') - 0.3, HIT['free'] + 0.3))
            for i, n in enumerate(('招聘', '租房', '二手货')):
                x = 350 + i * 260; y = 930 + 120 * kf
                chip(cv, n, x, y, o3, GOLD, 32)
            label(cv, '报纸版面', 120, 930, 24, GREY, o3 * (1 - kf), 'sans_med', anchor='l')
            label(cv, '分类广告网站', 120, 1050, 24, GREY, o3 * kf, 'sans_med', anchor='l')
            s_, of = pop(t, HIT['free'] - 0.4, 0.5)
            label(cv, '在网上登一条：几乎不要钱', W / 2, 1140, 34, RED, of * o3, 'sans_black')
            ob2 = ease(lin(t, WT('f3', '巴菲特说') - 0.3, WT('f3', '巴菲特说') + 0.2)) * o3
            label(cv, '巴菲特：人们曾为这些广告买报纸，如今这个角色被网站接走了', W / 2, 1215, 24, GREY, ob2, 'sans_med')
        if kp and o3 < 0.5: cred(cv, [kp], o1 * (1 - o3), y=1345)
    o2 = a * fi(x4)
    if o2 > 0.003:
        label(cv, '巴菲特 · 2019 · 报纸这门生意的一生', W / 2, 360, 32, GREY, o2, 'sans_bold')
        steps = (('垄断', WT('f4', '从垄断')), ('特许经营', WT('f4', '特许经营')), ('竞争', WT('f4', '到竞争') if '到竞争' in tl_text('f4') else WT('f4', '特许经营') + 0.8), ('完蛋', HIT['toast']))
        for i, (n, ts) in enumerate(steps):
            s_, o = pop(t, ts - 0.3, 0.5); y = 470 + i * 120
            chip(cv, n, W / 2, y, o * o2, RED if i == 3 else GOLD, 40)
            if i < 3:
                L = layer(); arrow(L, (W / 2, y + 40), (W / 2, y + 80), 4, 12); stroke_layer(cv, L, GREY, o * o2)
        s_, os_ = pop(t, HIT['sold'] - 0.8, 0.5)
        chip(cv, '2020 · 31 家日报连同布法罗晚报，打包卖给李氏企业 · 1.4 亿美元', W / 2, 980, os_ * o2, BN, 25)
        of = ease(lin(t, T('f5') - 0.3, T('f5') + 0.3)) * o2
        label(cv, '市场有多大 ÷ 一家至少要做多大', W / 2, 1090, 36, WHITE, of, 'sans_black')
        strike(cv, W / 2, 1090, 600, ease(lin(t, HIT['nodiv'] - 0.6, HIT['nodiv'])), of)
        s_, on_ = pop(t, HIT['nodiv'] - 0.4, 0.5)
        big(cv, '边界一打开，这道除法就不成立了', W / 2, 1200, 44, a=on_ * o2, grad=GOLDG, glow=0.4)
    source(cv, '伯克希尔 1991 年致股东信；雅虎财经专访（2019-04-23）；CNBC（2020-01-29）', a, y=1300)


# ── 07 · 验证清单 ──
CHECKS = (('只装得下一两家', '市场有多大？一家公司至少要做多大，成本才最低？除一除，装得下几家？', GOLD),
          ('进来的钱拿不回', '后来的人进门要投多少？亏了能不能把钱拿回去？过去有人闯进来过吗，结果怎样？', (0.55, 0.78, 0.98)),
          ('市场不再长大', '市场还在快速增长吗？后来的人能不能接住新增的那一块？', TEAL),
          ('风险', '边界会不会被新技术打开？门槛会不会被拆低？价格由谁说了算？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '有效规模验证清单', W / 2, 300, 68, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 26), 190, y + 22, 24, o, 'sans_med', WHITE, 1.3)


# ── 08 · 答案 ──
FINAL_LINE = '三关都过，市场的大小才是护城河'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '一个市场，为什么只容得下几家公司？', W / 2, 400, 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '不全是因为') - 0.3, WT('z1', '不全是因为') + 0.2))
    big(cv, '不全是因为这几家有多强', W / 2, 530, 56, a=o1, color=WHITE, glow=0.2)
    big(cv, '更是因为市场就这么大', W / 2, 640, 62, a=ease(lin(t, HIT['answer'] - 0.5, HIT['answer'])), grad=GOLDG, glow=0.4)
    for i, (n, _) in enumerate(GATES):
        oo = ease(lin(t, WT('z2', n) - 0.3, WT('z2', n) + 0.2))
        chip(cv, n, W / 2, 790 + i * 90, oo, GCOL[i], 34)
    big(cv, FINAL_LINE, W / 2, 1130, 56, a=ease(lin(t, WT('z2', '三关都过') - 0.3, WT('z2', '三关都过') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))


TEALG = ((0.70, 0.98, 0.90), (0.30, 0.72, 0.64))
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)



# ═══════════════════════════ 编排 ═══════════════════════════
CLIPS = {}


def load_clips():
    """media/clips/<key>.mp4 → CLIPS[key]（保留整幅画面，放进框里时再按 cover 裁切）"""
    d = os.path.join(MEDIA, 'clips')
    if not os.path.isdir(d): return
    for f in sorted(os.listdir(d)):
        if f.endswith('.mp4') and not f.endswith('_src.mp4'):
            c = cv2.VideoCapture(os.path.join(d, f)); w = int(c.get(cv2.CAP_PROP_FRAME_WIDTH)); c.release()
            CLIPS[f[:-4]] = Clip(f, crop_w=w, cx=0.5)


def vid(k): return k in CLIPS


def vpick(*ks): return next((k for k in ks if vid(k)), None)


CLIP_OFF = {'bnsf_v': 9.0, 'press_v': 12.0, 'press_v2': 0.0}   # 每段视频从第几秒开始用（看过素材后定）


def media(cv, t, t0, vkey, pkeys, x0, y0, x1, y1, a, edge=GOLD, dur=8.0, off=None, **g):
    """有视频片段就放视频，否则放照片；返回实际用到的署名键"""
    if vkey and vid(vkey):
        vpanel(cv, CLIPS[vkey], t, t0 - (CLIP_OFF.get(vkey, 0.0) if off is None else off), x0, y0, x1, y1, a, 1.0, 1.06, dur, edge=edge, **g); return 'v_' + vkey
    k = pick(*pkeys)
    if k: pic(cv, k, x0, y0, x1, y1, a, 1.0, edge=edge, **g)
    return k


SC = [  # (start, end, fn)
    (0.0, T('o5') - 0.3, sc_lift), (T('o5') - 0.3, T('o7') - 0.3, sc_express), (T('o7') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p4') - 0.3, sc_buffalo), (T('p4') - 0.3, T('p7') - 0.3, sc_divide),
    (T('p7') - 0.3, T('a1') - 0.3, sc_quote), (T('a1') - 0.3, T('b1') - 0.3, sc_gate1), (T('b1') - 0.3, T('b3') - 0.3, sc_gate2),
    (T('b3') - 0.3, T('b6') - 0.3, sc_rail), (T('b6') - 0.3, T('c1') - 0.3, sc_screen), (T('c1') - 0.3, T('c3') - 0.3, sc_grow),
    (T('c3') - 0.3, T('g1') - 0.3, sc_airport), (T('g1') - 0.3, T('g6') - 0.3, sc_focus), (T('g6') - 0.3, T('f1') - 0.3, sc_tower),
    (T('f1') - 0.3, T('k1') - 0.3, sc_fail), (T('k1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer),
    (HIT['logo'], TOTAL + 1, sc_end)]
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
                if a >= 0.35 and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
