"""《谁拥有合法的收费站？｜牌照与特许经营》全部分镜（1080×1920 · 30fps）。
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
BLUEG = ((0.80, 0.92, 1.0), (0.40, 0.62, 0.90))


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
    """出处行：放不下就在分号处折成两行（按实际渲染参数 sans_med 24 量宽度）"""
    if text_w(s, 'sans_med', 24) > W - 112:
        parts = s.split('；'); best = None
        for i in range(1, len(parts)):
            l1, l2 = '；'.join(parts[:i]) + '；', '；'.join(parts[i:])
            m = max(text_w(l1, 'sans_med', 24), text_w(l2, 'sans_med', 24))
            if best is None or m < best[0]: best = (m, l1, l2)
        if best and best[0] <= W - 112:
            text(cv, best[1], 56, y - 16, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)
            text(cv, best[2], 56, y + 16, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a); return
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



# ═══════════════════════════ 第 09 期 · 牌照与特许经营 · 竖版分镜 ═══════════════════════════
# 画面母题：收费闸口（抬杆 = 牌照放行 / 挡住同行）+ 一块“面积”（竖边 = 每年能赚多少，横边 = 能收多少年）。
# 第一关看闸口两边有没有缺口，第二关压缩 / 撑高竖边，第三关截短横边。不用城墙、护城河的画面。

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


def tl_text(lid): return next(s['text'] for s in tl.d['segs'] if s['id'] == lid)


def coin(cv, x, y, a, col=GOLD, r=18):
    if a <= 0.003: return
    L = layer(); circle(L, (x, y), r, fill=True); fill(cv, L, col, 0.95 * a)
    L = layer(); circle(L, (x, y), r - 5, 2); stroke_layer(cv, L, mix(col, INK, 0.4), 0.9 * a)


GATES = (('门只为你开', '牌照挡住的，得是真正的对手'), ('价钱算得过来', '成本涨了，价格能不能跟着走'), ('收得够久', '还剩几年，续期什么条件'))
GCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
ROAD = GOLD                         # 沪宁高速
GAS = (0.98, 0.56, 0.30)            # 燃气
SKY = (0.55, 0.78, 0.98)
AMBER = (0.98, 0.78, 0.35)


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


def tollgate(cv, x, y, s, a, k_open=0.0, col=GOLD, arm=1.0):
    """收费闸口：岗亭 + 栏杆；k_open 0 = 放下（挡住），1 = 抬起（放行）。(x, y) 为地面中点。"""
    if a <= 0.003: return
    bw, bh = 0.46 * s, 0.86 * s; bx0 = x - 0.9 * s
    L = layer(); rect(L, bx0, y - bh, bx0 + bw, y, r=8); fill(cv, L, mix(col, INK, 0.72), 0.95 * a)
    L = layer(); rect(L, bx0, y - bh, bx0 + bw, y, fill=False, w=3, r=8); stroke_layer(cv, L, col, a, glow=0.3)
    L = layer(); rect(L, bx0 + bw * 0.18, y - bh * 0.78, bx0 + bw * 0.82, y - bh * 0.50, r=4); fill(cv, L, mix(col, WHITE, 0.4), 0.8 * a)
    L = layer(); rect(L, bx0 - 0.08 * s, y - bh - 0.10 * s, bx0 + bw + 0.08 * s, y - bh + 0.02 * s, r=4); fill(cv, L, col, 0.95 * a)
    # 栏杆：从岗亭右侧伸出，绕支点抬起
    px, py = bx0 + bw + 0.10 * s, y - 0.42 * s
    L = layer(); rect(L, px - 0.07 * s, py - 0.02 * s, px + 0.07 * s, y, r=3); fill(cv, L, GREY, 0.9 * a)
    ang = math.radians(-78 * ease(k_open)); ln_ = 1.55 * s * arm
    n = 7
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        p0 = (px + ln_ * f0 * math.cos(ang), py + ln_ * f0 * math.sin(ang)); p1 = (px + ln_ * f1 * math.cos(ang), py + ln_ * f1 * math.sin(ang))
        L = layer(); line(L, p0, p1, max(4, int(0.07 * s))); stroke_layer(cv, L, RED if i % 2 == 0 else WHITE, a)


def car(cv, x, y, a, col=(0.62, 0.70, 0.82), s=1.0):
    if a <= 0.003: return
    L = layer(); rect(L, x - 34 * s, y - 26 * s, x + 34 * s, y - 6 * s, r=8); fill(cv, L, col, 0.92 * a)
    L = layer(); rect(L, x - 20 * s, y - 40 * s, x + 18 * s, y - 24 * s, r=6); fill(cv, L, mix(col, WHITE, 0.25), 0.9 * a)
    for dx in (-20, 20):
        L = layer(); circle(L, (x + dx * s, y - 4 * s), 8 * s, fill=True); fill(cv, L, (0.12, 0.12, 0.14), a)


def house(cv, x, y, a, col=(0.30, 0.33, 0.40), lit=0.0, flame=GAS):
    if a <= 0.003: return
    L = layer(); rect(L, x - 44, y - 70, x + 44, y, r=4); fill(cv, L, col, 0.9 * a)
    L = layer(); fpoly(L, [(x - 54, y - 66), (x, y - 110), (x + 54, y - 66)]); fill(cv, L, mix(col, WHITE, 0.15), 0.9 * a)
    if lit > 0.003:
        L = layer(); circle(L, (x, y - 30), 12, fill=True); fill(cv, L, flame, a * lit)


def area_box(cv, x0, yb, w, h, a, col=GOLD, lab_h='每年能赚多少', lab_w='能收多少年', title=None, cut=None):
    """一块面积：左下角 (x0, yb)，宽 w（年限）、高 h（每年能赚多少）；cut 给出被截掉的右侧宽度（第三关）"""
    if a <= 0.003 or w < 2 or h < 2: return
    L = layer(); rect(L, x0, yb - h, x0 + w, yb, r=6); fill(cv, L, mix(col, INK, 0.55), 0.85 * a)
    L = layer(); rect(L, x0, yb - h, x0 + w, yb, fill=False, w=3, r=6); stroke_layer(cv, L, col, a, glow=0.5)
    if cut:
        L = layer(); rect(L, x0 + w - cut, yb - h, x0 + w, yb, r=6); fill(cv, L, (0.10, 0.10, 0.12), 0.9 * a)
        L = layer()
        for yy in range(int(yb - h), int(yb), 22): line(L, (x0 + w - cut, yy), (x0 + w - cut, yy + 11), 3)
        stroke_layer(cv, L, RED, a)
    if lab_h:
        L = layer(); arrow(L, (x0 - 36, yb - 10), (x0 - 36, yb - h + 10), 3, 12); stroke_layer(cv, L, WHITE, 0.8 * a)
        label(cv, lab_h, x0 - 56, yb - h / 2, 26, WHITE, a, 'sans_bold', anchor='r')
    if lab_w:
        L = layer(); arrow(L, (x0 + 10, yb + 36), (x0 + w - 10, yb + 36), 3, 12); stroke_layer(cv, L, WHITE, 0.8 * a)
        label(cv, lab_w, x0 + w / 2, yb + 76, 26, WHITE, a, 'sans_bold')
    if title: label(cv, title, x0 + w / 2, yb - h / 2, 34, WHITE, a, 'sans_black')


# ── 引子 · 第一座收费站：沪宁高速 ──
def sc_road(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.7, T('o2') - 0.2))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '在中国', W / 2, 400, 40, GREY, o1, 'sans_bold')
        big(cv, '两门生意', W / 2, 500, 80, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '都握着政府给的独家经营权', W / 2, 600, 40, WHITE, o1, 'sans_black')
        for i, (n, col) in enumerate((('高速公路', ROAD), ('城市燃气', GAS))):
            x = 300 + i * 480; o = o1 * ease(lin(t, WT('o1', '独家经营权') + 0.2 * i, WT('o1', '独家经营权') + 0.2 * i + 0.4))
            tollgate(cv, x + 40, 960, 190, o, 0.0, col)
            label(cv, n, x, 1040, 38, col, o, 'sans_black')
        oc = o1 * ease(lin(t, WT('o1', '合法的收费站') - 0.3, WT('o1', '合法的收费站') + 0.2))
        label(cv, '各自守着一座合法的收费站', W / 2, 1160, 40, GOLD_HI, oc, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '第一门 · 高速公路', W / 2, 300, 46, WHITE, o2, 'sans_black')
    kk = media(cv, t, T('o2') - 0.3, None, ('toll', 'hw2'), 90, 350, 990, 856, o2, sat=0.85, gain=0.95)
    s_, oh = pop(t, WT('o2', '沪宁高速') - 0.3, 0.5)
    chip(cv, '沪宁高速 · 上海 — 南京 · 1996 年通车', W / 2, 920, oh * o2, ROAD, 30)
    # 收费闸口：车一辆辆过，栏杆一抬一落，计数器往上跳
    og = ease(lin(t, WT('o2', '收费站') - 0.4, WT('o2', '收费站') + 0.2)) * o2
    ph = (t - WT('o2', '收费站')) * 0.9; k_open = 0.5 + 0.5 * math.sin(ph * 2 * math.pi) if og > 0 else 0
    tollgate(cv, 300, 1190, 110, og, max(0.0, min(1.0, k_open * 1.4 - 0.2)), ROAD)
    for j in range(3):
        xx = 120 + ((ph * 260 + j * 230) % 560)
        car(cv, xx, 1190, og * (1 - ease(lin(xx, 620, 680))), s=1.0)
    kc = ease(lin(t, HIT['hn1500'] - 1.6, HIT['hn1500'] + 0.2))
    oc = ease(lin(t, HIT['hn1500'] - 1.8, HIT['hn1500'] - 1.4)) * o2
    label(cv, '2025 年 · 日均通行费收入', 820, 1010, 26, GREY, oc, 'sans_bold')
    stat(cv, 820, 1100, counter(1508 * kc), '万元', oc, col=GOLD, size=96, usize=40, grad=GOLDG)
    source(cv, '宁沪高速 2025 年年度业绩公告（沪宁高速江苏段，248 公里）', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


# ── 引子 · 第二座收费站：城市燃气 ──
def sc_gas(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o3') - 0.3, T('o3') + 0.4))
    label(cv, '第二门 · 城市燃气', W / 2, 300, 46, WHITE, a, 'sans_black')
    x4 = ease(lin(t, T('o4') - 0.6, T('o4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        kk = media(cv, t, T('o3') - 0.3, None, ('gas_meter',), 90, 350, 990, 760, o1, sat=0.9, gain=0.95)
        # 一根管道通进一排房子：每户的气都从它的管子里过
        kp = ease(lin(t, WT('o3', '铺管道') - 0.3, WT('o3', '铺管道') + 1.0))
        L = layer(); line(L, (110, 1080), (110 + 860 * kp, 1080), 10); stroke_layer(cv, L, GAS, o1, glow=0.5)
        for i in range(6):
            x = 190 + i * 150; kh = ease(lin(t, WT('o3', '家家户户') - 0.3 + 0.12 * i, WT('o3', '家家户户') + 0.12 * i + 0.2))
            L = layer(); line(L, (x, 1080), (x, 1030), 6); stroke_layer(cv, L, GAS, o1 * kp * (x < 110 + 860 * kp))
            house(cv, x, 1020, o1 * kp * (x < 110 + 860 * kp), lit=kh)
        s_, oe = pop(t, HIT['gas'] - 0.4, 0.5)
        chip(cv, '一家公司独家经营 · 一签往往 30 年', W / 2, 840, oe * o1, GAS, 32)
        label(cv, '管道燃气（示意）', 970, 1130, 22, GREY, o1 * kp, 'sans_med', anchor='r')
        cred(cv, [kk] if kk else [], o1, y=1362)
        source(cv, '《基础设施和公用事业特许经营管理办法》（2015，上限 30 年；2024 起 40 年）；地方特许经营协议', o1, y=1300)
    o2 = a * fi(x4)
    if o2 <= 0.003: return
    label(cv, '2022 年冬天 · 河北邯郸的一个县', W / 2, 400, 36, GREY, o2, 'sans_bold')
    label(cv, '每一方管道气', W / 2, 480, 40, WHITE, o2, 'sans_black')
    X0, X1 = 260, 900; sc = (X1 - X0) / 4.6
    rows = (('买进', 4.3, '约 4.3 元', HIT['gas43'], (0.62, 0.70, 0.82)), ('卖给居民', 2.76, '2.76 元', HIT['gas276'], GAS))
    for i, (n, v, s, ts, col) in enumerate(rows):
        y = 600 + i * 130; o = ease(lin(t, ts - 0.6, ts + 0.1)) * o2
        label(cv, n, X0 - 30, y, 34, WHITE, o, 'sans_black', anchor='r')
        bar(cv, X0, y, X0 + sc * v, 1.0, col, o, 64)
        label(cv, s, X0 + sc * v + 24, y, 34, col, o, 'sans_black', anchor='l')
    kd = ease(lin(t, HIT['gas276'] + 0.1, HIT['gas276'] + 0.8))
    if kd > 0.003:
        x0, x1 = X0 + sc * 2.76, X0 + sc * 4.3
        L = layer(); rect(L, x0, 760, x1, 820, r=10); fill(cv, L, RED, 0.85 * kd * o2)
        label(cv, '−1.54 元 / 方', (x0 + x1) / 2, 870, 34, RED, kd * o2, 'sans_black')
    label(cv, '还没算输配、人工', W / 2, 930, 24, GREY, kd * o2, 'sans_med')
    s_, os_ = pop(t, HIT['stop'] - 0.5, 0.5)
    chip(cv, '河北多地农村：限购、停气', W / 2, 1060, os_ * o2, RED, 36)
    label(cv, '原因不止价格倒挂，也有合同气量不足、上游调峰', W / 2, 1150, 24, GREY, os_ * o2, 'sans_med')
    source(cv, '邯郸市政府留言答复（2022-12-27，引鸡泽县发改局调查）；人民网《中国能源报》（2023-01-16）', o2, y=1300)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    label(cv, '同样守着一座合法的收费站', W / 2, 300, 36, GREY, a, 'sans_bold')
    rows = (('沪宁高速', '每天进账 1500 万元', ROAD, WT('o5', '每天进账'), 1.0),
            ('河北县城的燃气公司', '每卖给居民一方气，倒贴 1.5 元以上', RED, HIT['contrast'], 0.0))
    for i, (n, d, col, ts, kop) in enumerate(rows):
        y0 = 380 + i * 330; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, 90, y0, 990, y0 + 260, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, 150, y0 + 70, 40, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, 150, y0 + 150, 34, col, o, 'sans_black', anchor='l')
        tollgate(cv, 870, y0 + 225, 70, o, kop * (0.5 + 0.5 * math.sin(t * 3)), col)
    o7 = ease(lin(t, WT('o5', '真的是它们的吗') - 0.6, WT('o5', '真的是它们的吗') - 0.1))
    big(cv, '收费站在它们手里', W / 2, 1110, 52, a=o7, color=WHITE, glow=0.2)
    big(cv, '真的是它们的吗？', W / 2, 1210, 68, a=o7, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.0))
    tollgate(cv, W / 2 + 40, CY + 200, 170, 0.85 * k, 0.85 * ease(lin(u, 0.6, 1.6)), GOLD)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '谁拥有', W / 2, CY - 300, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '合法的收费站？', W / 2, CY - 170, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '牌照与特许经营', W / 2, CY + 330, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'LICENSES & FRANCHISES', W / 2, CY + 415, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 09 期', W / 2, CY + 475, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 法律设的一道关 ──
def sc_law(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    big(cv, '先说牌照', W / 2, 320, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '没有政府的许可，谁也不能做', W / 2, 420, 34, WHITE, ease(lin(t, WT('p1', '谁也不能做') - 0.3, WT('p1', '谁也不能做') + 0.2)) * a, 'sans_black')
    for i, n in enumerate(('开交易所', '开银行', '铺燃气管道', '修收费公路')):
        x = 175 + (i % 2) * 520 + (i // 2) * 0; y = 520 + (i // 2) * 100
        x = 290 + (i % 2) * 500
        chip(cv, n, x, y, ease(lin(t, WT('p1', n) - 0.3, WT('p1', n) + 0.2)) * a, GREY, 32)
    kg = ease(lin(t, HIT['lawgate'] - 0.6, HIT['lawgate'] + 0.1))
    og = a * ease(lin(t, WT('p1', '牌照，就是') - 0.4, WT('p1', '牌照，就是')))
    # 地面 + 闸口；同行的小方块撞到栏杆被弹回，拿到牌照的那一块被放进去
    L = layer(); line(L, (90, 1060), (990, 1060), 3); stroke_layer(cv, L, GREY, 0.6 * og)
    tollgate(cv, 560, 1060, 200, og, 0.0, GOLD)
    u = t - HIT['lawgate']
    for j in range(4):
        ph = ((u * 0.6 + j * 0.25) % 1.0) if u > 0 else 0
        xx = 120 + 330 * math.sin(ph * math.pi) if u > 0 else 120 + j * 40
        L = layer(); rect(L, xx - 26, 1000, xx + 26, 1052, r=6); fill(cv, L, (0.62, 0.70, 0.82), 0.9 * og * kg)
    label(cv, '没拿到的同行', 240, 1110, 28, (0.62, 0.70, 0.82), og * kg, 'sans_bold')
    s_, ol = pop(t, HIT['lawgate'] - 0.3, 0.5)
    big(cv, '法律在门口设了一道关', W / 2, 820, 54, a=ol * a, grad=GOLDG, glow=0.4)
    label(cv, '没拿到的同行，进不来', W / 2, 1200, 36, WHITE, ease(lin(t, WT('p1', '进不来') - 0.4, WT('p1', '进不来'))) * a, 'sans_black')


COND = (('人们需要的', '产品是人们需要的'), ('没有相近的替代品', '顾客觉得它没有相近的替代品'), ('价格不受管制', '价格不受管制'))


def sc_franchise(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p2') - 0.3, T('p2') + 0.4))
    pic(cv, 'buffett_2015', 90, 300, 990, 640, a, 1.25, cy=0.32, edge=GOLD, sat=0.8, gain=0.9)
    label(cv, '巴菲特 · 1991 年致股东信 · “经济特许权”', W / 2, 700, 30, GOLD, a, 'sans_bold')
    k3 = ease(lin(t, T('p3') - 0.3, T('p3') + 0.3))
    for i, (key, d) in enumerate(COND):
        s_, o = pop(t, HIT['cond%d' % i] - 0.3, 0.5); y = 800 + i * 120
        lit = 1.0 if i < 2 else 1 - 0.65 * k3
        col = GOLD if i < 2 else mix(GOLD, RED, k3)
        card(cv, 90, y - 48, 990, y + 48, mix(col, INK, 0.86), 0.92 * o * a, col, glow=0.3)
        label(cv, '%d' % (i + 1), 140, y, 40, col, o * a, 'oswald')
        label(cv, d, 190, y, 34, WHITE, o * a * lit, 'sans_black', anchor='l')
        if i < 2:
            ko = ease(lin(t, WT('p3', '前两条往往不缺') - 0.2, WT('p3', '前两条往往不缺') + 0.3)) * o * a
            if ko > 0.003: check(cv, 940, y, '✓', ko, 40)
        else:
            kq = ease(lin(t, WT('p3', '往往过不了') - 0.3, WT('p3', '往往过不了') + 0.2)) * o * a
            if kq > 0.003: check(cv, 940, y, '?', kq, 40)
    oc = ease(lin(t, WT('p3', '没有同行跟你比价') - 0.3, WT('p3', '没有同行跟你比价') + 0.2)) * a
    label(cv, '没有同行跟你比价', W / 2, 1180, 34, WHITE, oc, 'sans_black')
    s_, on_ = pop(t, HIT['nobody'] - 0.4, 0.5)
    label(cv, '防着你乱涨价的，就只剩发牌照的人', W / 2, 1240, 34, AMBER, on_ * a, 'sans_black')
    source(cv, '伯克希尔 1991 年致股东信', a, y=1300)
    cred(cv, ['buffett_2015'], a, y=1362)


# ── 01 · 一块面积；三关 ──
def sc_area(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, WT('p5', '也就是说') - 0.6, WT('p5', '也就是说') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        oh = ease(lin(t, HIT['hand'] - 0.5, HIT['hand'] + 0.2)) * o1
        label(cv, '挡住对手的那只手，往往也管着你', W / 2, 330, 34, WHITE, oh, 'sans_black')
        for i, n in enumerate(('收多少钱', '收多少年')):
            ts = WT('p4', n); s_, o = pop(t, ts - 0.3, 0.5)
            x = 330 + i * 420
            L = layer(); circle(L, (x, 460), 52, 6); stroke_layer(cv, L, GOLD, o * o1, glow=0.4)
            ang = math.radians(-60 + 120 * ease(lin(t, ts, ts + 0.8)))
            L = layer(); line(L, (x, 460), (x + 40 * math.sin(ang), 460 - 40 * math.cos(ang)), 6); stroke_layer(cv, L, GOLD, o * o1)
            label(cv, n, x, 560, 32, GOLD, o * o1, 'sans_black')
        ka = ease(lin(t, HIT['area'] - 0.3, HIT['area'] + 1.2))
        kh = ease(lin(t, WT('p4', '竖着') - 0.2, WT('p4', '竖着') + 0.8)); kw = ease(lin(t, WT('p4', '横着') - 0.2, WT('p4', '横着') + 0.8))
        oa = o1 * ease(lin(t, HIT['area'] - 0.3, HIT['area'] + 0.2))
        area_box(cv, 300, 1060, 40 + 600 * max(kw, 0.15 * ka), 40 + 330 * max(kh, 0.15 * ka), oa, GOLD,
                 '每年能赚多少' if kh > 0.3 else None, '能收多少年' if kw > 0.3 else None, '牌照值多少' if min(kh, kw) > 0.6 else None)
        ok_ = ease(lin(t, WT('p5', '保得住') - 0.3, WT('p5', '保得住') + 0.2)) * o1
        label(cv, '挡住了对手，这块面积才保得住', W / 2, 1230, 32, GOLD_HI, ok_, 'sans_black')
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    big(cv, '牌照要成为护城河', W / 2, 360, 58, a=o2, grad=GOLDG, glow=0.4)
    label(cv, '要过三关', W / 2, 460, 40, WHITE, o2, 'sans_black')
    sub = ('这块面积是不是你的', '竖边：每年能赚多少', '横边：能收多少年')
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.2, 0.5); y = 640 + i * 190
        card(cv, 120, y - 75, 960, y + 75, mix(GCOL[i], INK, 0.86), 0.92 * o * o2, GCOL[i], glow=0.4)
        label(cv, '①②③'[i], 190, y, 48, GCOL[i], o * o2, 'sans_black')
        label(cv, n, 260, y - 24, 42, GCOL[i], o * o2, 'sans_black', anchor='l')
        label(cv, sub[i], 260, y + 32, 26, WHITE, o * o2, 'sans_med', anchor='l')


# ── 02 · 第一关：门只为你开 ──
def sc_hkex(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '门只为你开', W / 2, 420, 72, a=o1, grad=GOLDG, glow=0.5)
        L = layer(); line(L, (90, 960), (990, 960), 3); stroke_layer(cv, L, GREY, 0.6 * o1)
        # 两边是实墙：所有的路都要经过这道门
        for xx in (150, 930):
            L = layer(); rect(L, xx - 40 if xx > 500 else 90, 700, xx + 60 if xx < 500 else 990, 960, r=6); fill(cv, L, (0.20, 0.21, 0.25), 0.9 * o1)
        tollgate(cv, 560, 960, 180, o1, 0.6, GOLD)
        for i, (n, key) in enumerate((('挡住的，得是真正的对手', '真正的对手'), ('客户要办的事，也得绕不过你', '绕不过你'))):
            label(cv, n, W / 2, 1080 + i * 80, 34, WHITE if i == 0 else GOLD_HI, ease(lin(t, WT('a1', key) - 0.4, WT('a1', key))) * o1, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '香港交易所', W / 2, 340, 44, WHITE, o2, 'sans_black')
    kk = media(cv, t, T('a2') - 0.3, vpick('hk_v'), ('hkex', 'hk_sq'), 90, 390, 990, 760, o2, sat=0.85, gain=0.95)
    x3 = ease(lin(t, T('a3') - 0.5, T('a3') - 0.1))
    ob = o2 * fo(x3)
    if ob > 0.003:
        for i, (s, key) in enumerate((('香港唯一的认可证券市场', '认可的证券市场'), ('香港唯一的认可期货市场', '认可的期货市场'))):
            s_, o = pop(t, WT('a2', key) - 0.3, 0.5)
            chip(cv, s, W / 2, 840 + i * 92, o * ob, GOLD, 32)
        oo = ease(lin(t, WT('a2', '绕不过它') - 0.4, WT('a2', '绕不过它') + 0.1)) * ob
        label(cv, '想在香港上市，就绕不过它', W / 2, 1050, 36, WHITE, oo, 'sans_black')
        ox = ease(lin(t, WT('a2', '交易和结算') - 0.4, WT('a2', '交易和结算') + 0.1)) * ob
        label(cv, '港股的交易、结算，也在它旗下的平台上', W / 2, 1120, 30, GREY, ox, 'sans_bold')
    oc = o2 * fi(x3)
    if oc > 0.003:
        label(cv, '2025 年 · 每收入 100 港元，净赚约', W / 2, 840, 30, GREY, oc, 'sans_bold')
        s_, o6 = pop(t, HIT['hk61'] - 0.5, 0.5)
        stat(cv, W / 2, 940, '61', '港元', o6 * oc, col=GOLD, size=130, usize=50, grad=GOLDG)
        o24 = ease(lin(t, WT('a3', '二零二四年') - 0.3, WT('a3', '二零二四年') + 0.2)) * oc
        label(cv, '成交没那么旺的 2024 年：约 58 港元', W / 2, 1040, 30, WHITE, o24, 'sans_bold')
        s_, ob_ = pop(t, HIT['border'] - 0.4, 0.5)
        label(cv, '它的门也有边界', W / 2, 1120, 34, AMBER, ob_ * oc, 'sans_black')
        label(cv, '公司可以去上海、纽约上市；它挡住的，是想在香港再开一家交易所的人', W / 2, 1180, 24, GREY,
              ease(lin(t, WT('a3', '挡住的') - 0.4, WT('a3', '挡住的'))) * oc, 'sans_med')
    source(cv, '证监会：《证券及期货条例》认可交易所；港交所 2024、2025 年全年业绩（股东应占溢利 ÷ 收入及其他收益）', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


def sc_pay(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    gate_nav(cv, 0, a)
    label(cv, '反过来，看支付牌照', W / 2, 360, 42, WHITE, a, 'sans_black')
    k5 = ease(lin(t, T('a5') - 0.4, T('a5') + 0.4))
    # 271 道小闸门（点阵）；注销的变灰熄灭
    kn = ease(lin(t, HIT['pay271'] - 1.4, HIT['pay271'] + 0.2)); n_on = int(271 * kn)
    kc = ease(lin(t, HIT['pay160'] - 1.2, HIT['pay160'] + 0.3)); n_dead = int(111 * kc)
    cols, gap = 19, 46; x0 = W / 2 - (cols - 1) * gap / 2; y0 = 450
    od = a * (1 - 0.9 * k5)
    L1 = layer(); L2 = layer()
    for i in range(271):
        if i >= n_on: break
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap
        dead = i >= 271 - n_dead
        circle(L2 if dead else L1, (x, y), 13, fill=True)
    fill(cv, L2, (0.25, 0.26, 0.30), 0.85 * od); fill(cv, L1, GOLD, 0.95 * od)
    s_, o1 = pop(t, HIT['pay271'] - 0.3, 0.5)
    label(cv, '2011 年起：央行先后发出 271 张', W / 2, 1180 - 60, 34, GOLD, o1 * a * (1 - k5), 'sans_black')
    s_, o2 = pop(t, HIT['pay160'] - 0.3, 0.5)
    label(cv, '到 2026 年初：100 多张已注销，还剩 160 张左右', W / 2, 1180, 30, GREY, o2 * a * (1 - k5), 'sans_bold')
    oh = ease(lin(t, WT('a4', '挡不住谁') - 0.4, WT('a4', '挡不住谁'))) * a * (1 - k5)
    label(cv, '一张很多公司都有的牌照，挡不住谁', W / 2, 1240, 32, AMBER, oh, 'sans_black')
    if k5 > 0.003:
        for i, (n, x) in enumerate((('支付宝', 330), ('微信支付', 750))):
            L = layer(); circle(L, (x, 820), 120, fill=True); fill(cv, L, mix(SKY, INK, 0.6), 0.9 * k5 * a)
            L = layer(); circle(L, (x, 820), 120, 4); stroke_layer(cv, L, SKY, k5 * a, glow=0.6)
            label(cv, n, x, 820, 40, WHITE, k5 * a, 'sans_black')
        on_ = ease(lin(t, WT('a5', '网络效应') - 0.4, WT('a5', '网络效应') + 0.1)) * a
        label(cv, '它们也有牌照，赢靠的是网络效应（第 06 期）', W / 2, 1010, 30, SKY, on_, 'sans_black')
        s_, ot = pop(t, HIT['ticket'] - 0.4, 0.5)
        big(cv, '牌照只是入场券', W / 2, 1120, 56, a=ot * a, grad=GOLDG, glow=0.4)
        label(cv, '门只为你开，才是第一关', W / 2, 1220, 36, WHITE, ease(lin(t, WT('a5', '才是第一关') - 0.4, WT('a5', '才是第一关'))) * a, 'sans_black')
    source(cv, '中国人民银行公告；21 世纪经济报道（2026-02）；注销数各家统计口径略有差异', a, y=1300)


# ── 03 · 第二关：价钱算得过来 ──
def sc_road2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.6, T('b2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '价钱算得过来', W / 2, 420, 72, a=o1, grad=BLUEG, glow=0.5)
        label(cv, '门只为你开，价钱却常常是别人定的', W / 2, 560, 36, WHITE, ease(lin(t, WT('b1', '别人定的') - 0.4, WT('b1', '别人定的'))) * o1, 'sans_black')
        ok_ = ease(lin(t, WT('b1', '不一定亏') - 0.4, WT('b1', '不一定亏'))) * o1
        label(cv, '价格被管住，不一定亏', W / 2, 700, 38, GOLD_HI, ok_, 'sans_black')
        oc = ease(lin(t, WT('b1', '成本是什么样的') - 0.4, WT('b1', '成本是什么样的'))) * o1
        big(cv, '关键看：成本是什么样的', W / 2, 840, 52, a=oc, color=WHITE, glow=0.2)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '回到沪宁高速', W / 2, 340, 42, WHITE, o2, 'sans_black')
    kk = media(cv, t, T('b2') - 0.3, vpick('hw_v2'), ('hw2', 'hw'), 90, 390, 990, 700, o2, sat=0.85, gain=0.95)
    s_, of = pop(t, WT('b2', '免费通行') - 0.4, 0.5)
    chip(cv, '收费标准政府批 · 长假小客车免费', W / 2, 755, of * o2, GREY, 28)
    # 成本：修路时一大块，之后每辆车只加一条细线；收入随车流一路往上
    X0, X1, Y0 = 130, 960, 1160; kc = ease(lin(t, WT('b2', '修路时花掉的') - 0.6, WT('b2', '修路时花掉的') + 0.3))
    kr = ease(lin(t, WT('b2', '每多过一辆车') - 0.3, WT('b2', '几乎不多花钱') + 0.6))
    L = layer(); line(L, (X0, Y0), (X1, Y0), 3); stroke_layer(cv, L, GREY, 0.6 * o2)
    L = layer(); rect(L, X0, Y0 - 200 * kc, X0 + 150, Y0, r=6); fill(cv, L, (0.62, 0.70, 0.82), 0.85 * o2)
    label(cv, '修路', X0 + 75, Y0 + 36, 26, (0.62, 0.70, 0.82), o2 * kc, 'sans_bold')
    n = int(26 * kr)
    for i in range(n):
        x = X0 + 180 + i * 30
        L = layer(); rect(L, x, Y0 - 8, x + 20, Y0, r=2); fill(cv, L, (0.62, 0.70, 0.82), 0.85 * o2)
        L = layer(); rect(L, x, Y0 - 8 - 12 * (i + 1) ** 0.85 * 0.85, x + 20, Y0 - 10, r=3); fill(cv, L, GOLD, 0.8 * o2)
    label(cv, '每多过一辆车：几乎不多花钱', X0 + 520, Y0 + 36, 26, GREY, o2 * kr, 'sans_bold')
    label(cv, '收入', X1 - 30, Y0 - 230, 26, GOLD, o2 * kr, 'sans_bold', anchor='r')
    s_, o59 = pop(t, HIT['nj59'] - 0.5, 0.5)
    label(cv, '2024 年 · 宁沪高速收费公路业务毛利率', 420, 850, 26, GREY, o59 * o2, 'sans_bold')
    stat(cv, 860, 850, '59', '%', o59 * o2, col=GOLD, size=84, usize=40, grad=GOLDG)
    source(cv, '宁沪高速 2024 年年报（收费业务：收入 95.28 亿元，成本 39.20 亿元）；国务院 2012 年节假日免费方案', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


def sc_gas2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b3') - 0.3, T('b3') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    label(cv, '燃气正好相反', W / 2, 340, 42, WHITE, a, 'sans_black')
    kk = media(cv, t, T('b3') - 0.3, None, ('gas_meter',), 90, 390, 990, 640, a, sat=0.9, gain=0.9)
    s_, ob = pop(t, HIT['buyin'] - 0.4, 0.5)
    kx = ease(lin(t, HIT['lossst'] - 0.8, HIT['lossst'] - 0.3))
    label(cv, '每卖一方气，都要先买进一方气', W / 2, 700, 32, GAS, ob * a * (1 - kx), 'sans_black')
    # 价格线：进价（实线）、工商业气价（跟着走）、居民气价（2023 年联动前几乎不动）
    X0, X1, Y0, Y1 = 150, 960, 1130, 820
    def yy(v): return Y0 - (v - 2.0) / 3.0 * (Y0 - Y1)
    kt = ease(lin(t, T('b3') + 0.3, HIT['lossst'] + 0.3)); kl = ease(lin(t, HIT['link'] - 0.6, WT('b4', '跟着进气成本走') + 0.6))
    L = layer(); line(L, (X0, Y0), (X1, Y0), 2); line(L, (X0, Y0), (X0, Y1 - 20), 2); stroke_layer(cv, L, GREY, 0.6 * a)
    xs = np.linspace(0, 1, 40)
    cost = 2.9 + 1.4 * np.clip((xs - 0.25) / 0.25, 0, 1) - 0.4 * np.clip((xs - 0.7) / 0.3, 0, 1)
    ind = cost + 0.35
    res = 2.76 + 0.55 * np.clip((xs - 0.72) / 0.28, 0, 1) * kl
    nn = max(2, int(40 * kt))
    for arr, col, w_ in ((cost, (0.62, 0.70, 0.82), 5), (ind, mix(GREY, WHITE, 0.3), 3), (res, GAS, 6)):
        pts = [(X0 + (X1 - X0) * xs[i], yy(arr[i])) for i in range(nn)]
        L = layer(); poly(L, pts, w_); stroke_layer(cv, L, col, a)
    lo = a * ease(lin(t, T('b3') + 0.5, T('b3') + 1.0))
    label(cv, '进价', X1 + 10, yy(cost[-1]) + 30, 24, (0.62, 0.70, 0.82), lo, 'sans_bold', anchor='r')
    label(cv, '工商业气价：大多跟着调', X0 + 20, Y1 - 50, 24, mix(GREY, WHITE, 0.3), lo * ease(lin(t, WT('b3', '工商业') - 0.3, WT('b3', '工商业'))), 'sans_bold', anchor='l')
    label(cv, '居民气价：政府管着，调整起来慢', X0 + 20, Y0 + 40, 24, GAS, lo * ease(lin(t, WT('b3', '居民用气') - 0.3, WT('b3', '居民用气'))), 'sans_bold', anchor='l')
    kd = ease(lin(t, HIT['lossst'] - 0.8, HIT['lossst'] + 0.2)) * (1 - 0.6 * kl)
    if kd > 0.003:
        i0, i1 = 12, 26
        for i in range(i0, min(i1, nn)):
            x = X0 + (X1 - X0) * xs[i]
            L = layer(); line(L, (x, yy(res[i]) - 4), (x, yy(cost[i]) + 4), 6); stroke_layer(cv, L, RED, 0.6 * a * kd)
        label(cv, '倒挂：在居民这一头，成了亏损站', W / 2, 700, 32, RED, a * kd * kx, 'sans_black')
    s_, olk = pop(t, HIT['link'] - 0.4, 0.5)
    chip(cv, '2023 · 发改委：上下游价格联动 → 到 2024 年 130 多个市县发文', W / 2, 1235, olk * a, TEAL, 24)
    source(cv, '界面新闻（2024）；人民网《中国能源报》；国家发改委指导意见（2023）；价格线为示意', a, y=1300)
    cred(cv, [kk] if kk else [], a, y=1362)


def sc_gap(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b5') - 0.3, T('b5') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    label(cv, '还有一笔账：修路的钱', W / 2, 360, 42, WHITE, a, 'sans_black')
    label(cv, '2021 年 · 全国收费公路（交通运输部最近一次公布）', W / 2, 440, 28, GREY, a, 'sans_bold')
    x6 = ease(lin(t, T('b6') - 0.5, T('b6') - 0.1))
    o1 = a * fo(x6); k6 = fi(x6)
    X0, Y0 = 200, 1000
    kb = ease(lin(t, WT('b5', '收来的通行费') - 0.4, WT('b5', '收来的通行费') + 0.5))
    ke = ease(lin(t, WT('b5', '要偿还的本息') - 0.4, WT('b5', '运营等支出') + 0.4))
    s_, og = pop(t, HIT['gap'] - 0.5, 0.5)
    # 两根柱：通行费收入 vs 支出（含还本付息），缺口标红
    hr, he = 240, 240 + 210
    L = layer(); rect(L, 250, Y0 - hr * kb, 450, Y0, r=8); fill(cv, L, GOLD, 0.9 * o1)
    L = layer(); rect(L, 630, Y0 - he * ke, 830, Y0, r=8); fill(cv, L, (0.62, 0.70, 0.82), 0.9 * o1)
    label(cv, '通行费收入', 350, Y0 + 40, 28, GOLD, o1 * kb, 'sans_black')
    label(cv, '还本付息 + 养护 + 运营等支出', 730, Y0 + 40, 24, (0.62, 0.70, 0.82), o1 * ke, 'sans_bold')
    if og > 0.003:
        L = layer(); rect(L, 250, Y0 - he, 450, Y0 - hr, fill=False, w=4, r=8); stroke_layer(cv, L, RED, og * o1, glow=0.6)
        label(cv, '缺口', 350, Y0 - (hr + he) / 2, 32, RED, og * o1, 'sans_black')
    stat(cv, W / 2, 1180, '6278.8', '亿元', og * o1, col=RED, size=84, usize=36)
    oe = ease(lin(t, WT('b5', '车少的路') - 0.4, WT('b5', '车少的路'))) * o1
    label(cv, '缺口不等于亏损（支出含偿还本金）；车少的路，未必收得回修路的钱', W / 2, 1250, 24, GREY, oe, 'sans_med')
    if k6 > 0.003:
        card(cv, 90, 520, 990, 1100, (0.06, 0.06, 0.08), 0.95 * k6, (0.55, 0.78, 0.98), glow=0.4)
        big(cv, '价钱算不算得过来', W / 2, 620, 52, a=k6 * a, grad=BLUEG, glow=0.4)
        for i, (n, key) in enumerate((('成本涨了，价格能不能跟着走', '成本涨了'), ('扣掉投进去的钱，还剩多少回报', '扣掉投进去的钱'))):
            s_, o = pop(t, WT('b6', key) - 0.3, 0.5); y = 800 + i * 150
            label(cv, '①②'[i], 170, y, 44, (0.55, 0.78, 0.98), o * k6 * a, 'sans_black')
            label(cv, n, 230, y, 36, WHITE, o * k6 * a, 'sans_black', anchor='l')
    source(cv, '交通运输部《2021 年全国收费公路统计公报》（经联合资信行业报告转述）', a, y=1300)


# ── 04 · 第三关：收得够久 ──
def sc_term(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '收得够久', W / 2, 420, 72, a=o1, grad=TEALG, glow=0.5)
        label(cv, '特许经营，大多有期限', W / 2, 520, 36, WHITE, ease(lin(t, WT('c1', '大多有期限') - 0.4, WT('c1', '大多有期限'))) * o1, 'sans_black')
        label(cv, '《收费公路管理条例》· 经营性公路收费期限', W / 2, 640, 28, GREY, o1, 'sans_bold')
        X0, X1 = 170, 930; yrs = 30
        for i, (n, v, key) in enumerate((('一般地区', 25, '二十五年'), ('中西部地区', 30, '三十年'))):
            y = 740 + i * 110; o = ease(lin(t, WT('c1', key) - 0.5, WT('c1', key) + 0.1)) * o1
            label(cv, n, X0, y - 42, 26, GREY, o, 'sans_bold', anchor='l')
            bar(cv, X0, y, X0 + (X1 - X0) * v / yrs * o, 1.0, TEAL, o1, 44)
            label(cv, '最长 %d 年' % v, X1, y - 42, 26, TEAL, o, 'sans_black', anchor='r')
        oe = ease(lin(t, WT('c1', '到期以后') - 0.4, WT('c1', '到期以后'))) * o1
        for i, n in enumerate(('停止收费', '重新谈条件')):
            chip(cv, n, 330 + i * 420, 1050, ease(lin(t, WT('c1', n) - 0.4, WT('c1', n))) * oe, (TEAL, AMBER)[i], 34)
        label(cv, '到期以后：', W / 2, 970, 30, WHITE, oe, 'sans_bold')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '2025 年 9 月 · 四川 · 成绵高速', W / 2, 340, 40, WHITE, o2, 'sans_black')
    kk = media(cv, t, T('c2') - 0.3, None, ('toll2',), 90, 390, 990, 690, o2, sat=0.8, gain=0.9)
    # 时间轴：1998 年底开始收费 → 原定 2024-06 → 延到 2025-09
    X0, X1, Y = 120, 960, 830
    def xy(y): return X0 + (X1 - X0) * (y - 1998.9) / (2025.7 - 1998.9)
    kt = ease(lin(t, WT('c2', '一九九八年底') - 0.3, WT('c2', '将近二十七年') + 0.3))
    L = layer(); line(L, (X0, Y), (X0 + (X1 - X0) * kt, Y), 10); stroke_layer(cv, L, TEAL, o2, glow=0.4)
    for yv, s, key, col in ((1998.96, '1998-12 开始收费', '一九九八年底', TEAL), (2024.47, '原定 2024-06 到期', '原定', AMBER), (2025.68, '2025-09 停止收费', '停止收费', RED)):
        o = ease(lin(t, WT('c2', key) - 0.4, WT('c2', key))) * o2
        L = layer(); circle(L, (xy(yv), Y), 14, fill=True); fill(cv, L, col, o)
        label(cv, s, xy(yv) if yv < 2000 else min(xy(yv), 900), Y + (52 if yv != 2024.47 else -50), 26, col, o, 'sans_black',
              anchor='l' if yv < 2000 else 'r')
    s_, o27 = pop(t, HIT['cm27'] - 0.4, 0.5)
    stat(cv, W / 2, 990, '27', '年', o27 * o2, col=TEAL, size=96, usize=40)
    label(cv, '前后收了将近', W / 2, 920, 26, GREY, o27 * o2, 'sans_bold')
    # 收费站显示屏：金额跳成 0
    ks = ease(lin(t, WT('c2', '不用再交钱') - 0.6, WT('c2', '不用再交钱') - 0.1))
    os_ = ease(lin(t, WT('c2', '收费站还在') - 0.4, WT('c2', '收费站还在'))) * o2
    card(cv, 300, 1100, 780, 1230, (0.03, 0.05, 0.04), 0.95 * os_, TEAL, r=10, glow=0.5)
    label(cv, '通行费', 380, 1165, 30, TEAL, os_, 'sans_bold')
    label(cv, '¥ 0.00' if ks > 0.5 else '¥ 45.00', 640, 1165, 52, TEAL if ks > 0.5 else AMBER, os_, 'oswald')
    source(cv, '四川省交通运输厅通告（2025-09）；《收费公路管理条例》第十四条；金额为示意', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


def sc_macau(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    gate_nav(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.5, T('c4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        label(cv, '续得上，也要付代价 · 澳门赌场牌照', W / 2, 340, 38, WHITE, o1, 'sans_black')
        kk = media(cv, t, T('c3') - 0.3, vpick('macau_v'), ('macau', 'macau2'), 90, 390, 990, 760, o1, sat=0.9, gain=0.95)
        rows = (('2022 年修法', '牌照最多六个 · 期限最长十年', HIT['mo6']), ('原来的六家', '重新竞投，全部中标', WT('c3', '全部中标')),
                ('十年里合计投资', '1188 亿澳门元', HIT['mo1188']))
        for i, (n, d, ts) in enumerate(rows):
            s_, o = pop(t, ts - 0.4, 0.5); y = 840 + i * 110
            label(cv, n, 120, y, 30, GREY, o * o1, 'sans_bold', anchor='l')
            label(cv, d, 960, y, 36 if i < 2 else 44, GOLD if i == 2 else WHITE, o * o1, 'sans_black', anchor='r')
        on_ = ease(lin(t, WT('c3', '非博彩项目') - 0.4, WT('c3', '非博彩项目'))) * o1
        label(cv, '其中 1087 亿投向非博彩项目和外国客源市场', W / 2, 1180, 28, AMBER, on_, 'sans_bold')
        source(cv, '澳门特区政府（2022-11、2022-12）；第 205/2022 号行政长官批示', o1, y=1300)
        cred(cv, [kk] if kk else [], o1, y=1362)
    o2 = a * fi(x4)
    if o2 <= 0.003: return
    big(cv, '年限，决定了面积有多宽', W / 2, 400, 54, a=o2, grad=TEALG, glow=0.4)
    kc = ease(lin(t, WT('c4', '到期就停止收费') - 0.3, WT('c4', '到期就停止收费') + 0.8))
    area_box(cv, 260, 1000, 700, 360, o2, TEAL, '每年能赚多少', '能收多少年', None, cut=300 * kc)
    if kc > 0.05: label(cv, '到期', 260 + 700 - 150, 600, 32, RED, o2 * kc, 'sans_black')
    oc = ease(lin(t, WT('c4', '还剩几年') - 0.4, WT('c4', '还剩几年'))) * o2
    label(cv, '到期就停止收费的：算清还剩几年', W / 2, 1150, 32, WHITE, oc, 'sans_black')
    ox = ease(lin(t, WT('c4', '能续期的') - 0.4, WT('c4', '能续期的'))) * o2
    label(cv, '能续期的：看对方开出什么条件', W / 2, 1220, 32, AMBER, ox, 'sans_black')


# ── 05 · 中国考题 ──
DAMS = (('乌东德', 0.06), ('白鹤滩', 0.20), ('溪洛渡', 0.36), ('向家坝', 0.50), ('三峡', 0.80), ('葛洲坝', 0.92))


def sc_cjdl(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三关，做个体检', W / 2, 300, 32, GREY, a, 'sans_bold')
    big(cv, '长江电力', W / 2, 380, 64, a=a, grad=GOLDG, glow=0.4)
    kk = media(cv, t, T('g1') - 0.3, vpick('tg_v'), ('wdd', 'tgd'), 90, 440, 990, 720, a, sat=0.85, gain=0.95)
    # 六座电站沿江排开（示意）
    X0, X1, Y = 110, 970, 810
    kr = ease(lin(t, WT('g1', '三峡') - 0.4, WT('g1', '六座大型水电站') + 0.3))
    pts = [(X0 + (X1 - X0) * u, Y + 26 * math.sin(u * 7.0)) for u in np.linspace(0, 1, 60)]
    L = layer(); poly(L, pts[:max(2, int(60 * kr))], 8); stroke_layer(cv, L, SKY, 0.7 * a, glow=0.4)
    for i, (n, u) in enumerate(DAMS):
        o = ease(lin(t, WT('g1', n) - 0.3, WT('g1', n) + 0.1)) * a
        x = X0 + (X1 - X0) * u; y = Y + 26 * math.sin(u * 7.0)
        L = layer(); rect(L, x - 9, y - 22, x + 9, y + 22, r=3); fill(cv, L, GOLD, o)
        label(cv, n, x, y + (52 if i % 2 == 0 else -50), 22, WHITE, o, 'sans_bold')
    rows = (('① 门只为你开', '✓', '一处坝址只能建一座大坝', HIT['pass0']),
            ('② 价钱算得过来', '✓', '电价政府定；成本大头一次性 · 净利率约 40%', HIT['pass1']),
            ('③ 收得够久', '✓', '发电许可可申请延续；葛洲坝 1981 年发电至今', HIT['pass2']))
    scorecard(cv, t, 70, 900, rows, a * ease(lin(t, T('g2') - 0.4, T('g2'))), w=940, mx=330)
    source(cv, '长江电力 2025 年年报（收入 862.42 亿元，归母净利润 345.03 亿元）；东吴证券研报；电站位置为示意', a, y=1300)
    cred(cv, [kk] if kk else [], a, y=1362)


def sc_fh(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    x8 = ease(lin(t, T('g8') - 0.5, T('g8') - 0.1))
    o1 = a * fo(x8)
    if o1 > 0.003:
        label(cv, '再看出版传媒', W / 2, 300, 32, GREY, o1, 'sans_bold')
        big(cv, '凤凰传媒', W / 2, 380, 64, a=o1, grad=GOLDG, glow=0.4)
        kk = media(cv, t, T('g5') - 0.3, None, ('books2', 'books'), 90, 440, 990, 760, o1, sat=0.85, gain=0.95)
        s_, o18 = pop(t, WT('g5', '十八套') - 0.4, 0.5)
        chip(cv, '18 套中小学课标教材 · 市场占有率全国第二', W / 2, 810, o18 * o1, GOLD, 30)
        rows = (('① 门只为你开', '✓', '教材要审定，出版发行要资质', HIT['pass3']),
                ('② 价钱算得过来', '?', '教材价格由省里按“微利原则”定', HIT['q0']),
                ('③ 收得够久', '?', '所得税优惠一次次延续，现行至 2027 年底', HIT['q1']))
        scorecard(cv, t, 70, 880, rows, o1, w=940, mx=330)
        source(cv, '券商研报引凤凰传媒年报；国家发改委 2015 年教材价格通知；财政部 税务总局 中央宣传部公告 2023 年第 71 号', o1, y=1300)
        cred(cv, [kk] if kk else [], o1, y=1362)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    big(cv, '体检结果', W / 2, 360, 64, a=o2, grad=GOLDG, glow=0.4)
    for i, (n, d, col, key) in enumerate((('长江电力', '三关基本都过 · 电价政策要盯着', TEAL, '长江电力，'),
                                          ('凤凰传媒', '进门不容易 · 价钱和优惠能维持多久，很多由政策决定', AMBER, '凤凰传媒，'))):
        o = ease(lin(t, WT('g8', key) - 0.4, WT('g8', key))) * o2; y0 = 470 + i * 300
        card(cv, 90, y0, 990, y0 + 240, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, 150, y0 + 75, 44, WHITE, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 22), 150, y0 + 160, 32, o, 'sans_bold', col, 1.35)
    ol = ease(lin(t, WT('g8', '判断留给你') - 0.6, WT('g8', '判断留给你'))) * o2
    label(cv, '我们只陈述事实，判断留给你', W / 2, 1170, 34, GREY, ol, 'sans_bold')


# ── 06 · 牌照也会失效 ──
TAXI = (0.98, 0.80, 0.20)


def sc_taxi(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x2 = ease(lin(t, T('f2') - 0.6, T('f2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '牌照挡得住同行', W / 2, 440, 58, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '挡不住两件事', W / 2, 540, 40, WHITE, o1, 'sans_black')
        for i, (n, key) in enumerate((('有人从旁边绕过去', '绕过去'), ('发牌照的人改了规则', '改了规则'))):
            s_, o = pop(t, WT('f1', key) - 0.4, 0.5); y = 700 + i * 170
            card(cv, 120, y - 60, 960, y + 60, mix(RED, INK, 0.86), 0.92 * o * o1, RED, glow=0.3)
            label(cv, '%d' % (i + 1), 190, y, 46, RED, o * o1, 'oswald')
            label(cv, n, 250, y, 42, WHITE, o * o1, 'sans_black', anchor='l')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '① 绕过去 · 纽约的出租车', W / 2, 330, 40, WHITE, o2, 'sans_black')
    x3 = ease(lin(t, T('f3') - 0.4, T('f3') + 0.2))
    ku = ease(lin(t, HIT['uber'] - 0.5, HIT['uber'] + 0.1))
    kk = media(cv, t, T('f2') - 0.3, None, ('medallion', 'taxi2'), 90, 380, 990, 700, o2 * (1 - ku), sat=0.95, gain=0.95)
    if ku > 0.003:
        k2_ = media(cv, t, T('f3') - 0.3, None, ('uber',), 90, 380, 990, 700, o2 * ku, sat=0.95, gain=0.95)
        if ku > 0.5: kk = k2_
    # 牌照价格曲线（示意）：1937 起限量 → 2014 年 100 多万美元 → 网约车来了，塌下来
    X0, X1, Y0, Y1 = 150, 960, 1070, 780
    yrs = [1937, 1960, 1980, 1990, 2000, 2004, 2008, 2011, 2013, 2014, 2015, 2017, 2019]
    val = [0.01, 0.03, 0.06, 0.13, 0.22, 0.30, 0.55, 0.75, 1.05, 1.0, 0.65, 0.24, 0.137]
    def px(y): return X0 + (X1 - X0) * (y - 1937) / (2019 - 1937)
    def py(v): return Y0 - (Y0 - Y1) * v / 1.1
    k1 = ease(lin(t, WT('f2', '一九三七年') - 0.3, HIT['taxi100'] + 0.2)); k2 = ease(lin(t, HIT['crash'] - 1.0, HIT['nobid']))
    n1 = 10; pts = [(px(yrs[i]), py(val[i])) for i in range(len(yrs))]
    upto = pts[:max(2, int(1 + (n1 - 1) * k1))] if k2 <= 0 else pts[:n1] + pts[n1:n1 + int((len(pts) - n1) * k2) + 1]
    L = layer(); line(L, (X0, Y0), (X1, Y0), 2); stroke_layer(cv, L, GREY, 0.6 * o2)
    L = layer(); poly(L, upto, 6); stroke_layer(cv, L, TAXI, o2, glow=0.4)
    label(cv, '1937', X0, Y0 + 34, 22, GREY, o2, 'oswald'); label(cv, '2014', px(2014), Y0 + 34, 22, GREY, o2 * k1, 'oswald')
    label(cv, '一张纽约出租车牌照的价格（示意）', X0, Y1 - 40, 24, GREY, o2, 'sans_med', anchor='l')
    s_, o100 = pop(t, HIT['taxi100'] - 0.4, 0.5)
    label(cv, '2014 年：100 多万美元', px(2014) - 20, py(1.0) - 40, 30, TAXI, o100 * o2, 'sans_black', anchor='r')
    ou = ease(lin(t, HIT['uber'] - 0.4, HIT['uber'])) * o2
    label(cv, '网约车不需要这张牌照 · 2018 年纽约超过 10 万辆', W / 2, 1140, 28, WHITE, ou, 'sans_black')
    # 2019 年拍卖：16 张，只卖出 3 张
    kn = ease(lin(t, WT('f3', '十六张') - 0.3, HIT['nobid'] + 0.2))
    if kn > 0.003:
        for i in range(16):
            x = 150 + i * 52; sold = i < 3
            L = layer(); rect(L, x - 20, 1186, x + 20, 1218, r=4)
            fill(cv, L, TAXI if sold else (0.26, 0.27, 0.30), 0.95 * o2 * ease(lin(kn * 16 - i, 0, 1)))
        label(cv, '2019 年拍卖：3 张成交，每张 13 万多美元；13 张没人出价', W / 2, 1252, 24, GREY, o2 * kn, 'sans_med')
    source(cv, '维基百科 Taxis of New York City / Taxi medallion（引《纽约时报》、NPR）；纽约市审计长办公室；曲线为示意', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


def sc_bhe(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f4') - 0.3, T('f4') + 0.4))
    label(cv, '② 改规则 · 巴菲特自己也碰上了', W / 2, 330, 38, WHITE, a, 'sans_black')
    x5 = ease(lin(t, WT('f5', '三十多年前') - 0.6, WT('f5', '三十多年前') - 0.1))
    xq = ease(lin(t, T('f5') - 0.5, T('f5') - 0.1))
    o1 = a * fo(xq)
    if o1 > 0.003:
        kk = media(cv, t, T('f4') - 0.3, vpick('fire_v'), ('plines', 'fire'), 90, 380, 990, 640, o1, sat=0.9, gain=0.9)
        ob = ease(lin(t, WT('f4', '受监管的电力公司') - 0.4, WT('f4', '受监管的电力公司'))) * o1
        label(cv, '伯克希尔旗下的能源公司：经营美国多个州受监管的电力公司', W / 2, 690, 24, GREY, ob, 'sans_bold')
        oq = ease(lin(t, WT('f4', '一百多年来') - 0.4, WT('f4', '一百多年来'))) * o1
        quote_card(cv, '巴菲特 · 2023 年致股东信', ['一百多年来，电力公司靠各州承诺的', '固定回报，筹钱修电厂、架电网；',
                                                  '这份“固定但令人满意的回报”的约定，', '在几个州被打破了。'],
                   90, 740, 990, oq, 34, GOLD, reveal=ease(lin(t, WT('f4', '一百多年来'), HIT['broken'] + 0.3)))
        source(cv, '伯克希尔 2023 年致股东信（官网原文）', o1, y=1300)
        cred(cv, [kk] if kk else [], o1, y=1362)
    oq2 = a * fi(xq) * fo(x5)
    if oq2 > 0.003:
        quote_card(cv, '巴菲特 · 2023 年致股东信', ['我没有预料到，甚至没有考虑过，', '监管回报会出现不利的变化；', '没有考虑到这一点，',
                                                  '是一个代价高昂的错误。'], 90, 520, 990, oq2, 40, RED, reveal=ease(lin(t, T('f5'), HIT['mistake'] + 0.4)))
        source(cv, '伯克希尔 2023 年致股东信（官网原文）', oq2, y=1300)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    label(cv, '三十多年前，正是他写下了', W / 2, 460, 34, GREY, o2, 'sans_bold')
    card(cv, 140, 520, 940, 640, mix(RED, INK, 0.86), 0.92 * o2, RED, glow=0.3)
    label(cv, '1991 · 经济特许权：价格不受管制', W / 2, 580, 38, WHITE, o2, 'sans_black')
    ko = ease(lin(t, WT('f5', '规则开的') - 0.5, WT('f5', '规则开的') + 0.3))
    L = layer(); line(L, (90, 990), (990, 990), 3); stroke_layer(cv, L, GREY, 0.6 * o2)
    tollgate(cv, 560, 990, 150, o2 * ko, 0.9 * ease(lin(t, HIT['canchange'] - 0.4, HIT['canchange'] + 0.6)), GOLD)
    label(cv, '牌照的门，是规则开的', W / 2, 1090, 40, WHITE, ko * o2, 'sans_black')
    s_, oc = pop(t, HIT['canchange'] - 0.4, 0.5)
    big(cv, '规则能开门，也能改', W / 2, 1200, 56, a=oc * o2, grad=GOLDG, glow=0.5)


# ── 07 · 验证清单 ──
CHECKS = (('门只为你开', '牌照挡住了谁？同样的牌照，一共发了多少张？客户能不能绕过你？', GOLD),
          ('价钱算得过来', '价格由谁定？成本涨了，价格能不能跟着走？扣掉投进去的钱，回报有多少？', (0.55, 0.78, 0.98)),
          ('收得够久', '牌照还剩几年？续期要什么条件，还要再投多少钱？', TEAL),
          ('风险', '有没有新的方式，能绕过这张牌照？发牌照的人，会不会改规则？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '牌照验证清单', W / 2, 300, 68, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 28), 190, y + 22, 24, o, 'sans_med', WHITE, 1.3)


# ── 08 · 答案 ──
FINAL_LINE = '三关都过，收费站才真正是你的'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '谁拥有合法的收费站？', W / 2, 330, 44, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1)); x3 = ease(lin(t, T('z3') - 0.5, T('z3') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        ok_ = ease(lin(t, WT('z1', '守着收费站') - 0.4, WT('z1', '守着收费站')))
        label(cv, '拿到牌照的公司，守着收费站', W / 2, 520, 40, WHITE, ok_ * o1, 'sans_black')
        tollgate(cv, W / 2 + 40, 860, 180, ok_ * o1, 0.0, GOLD)
        s_, oa = pop(t, HIT['answer'] - 0.6, 0.5)
        big(cv, '收多少、收多久', W / 2, 1010, 60, a=oa * o1, grad=GOLDG, glow=0.5)
        big(cv, '往往握在发牌照的人手里', W / 2, 1110, 52, a=oa * o1, color=WHITE, glow=0.2)
    o2 = fi(x2) * fo(x3)
    if o2 > 0.003:
        for i, (n, d, col) in enumerate((('沪宁高速', '成本大头是修路时花掉的', ROAD), ('河北县城的燃气公司', '成本跟着进价走，价格却由别人管着', RED))):
            y0 = 440 + i * 300; o = ease(lin(t, WT('z2', ('一个的成本，', '一个的成本跟着')[i]) - 0.4, WT('z2', ('一个的成本，', '一个的成本跟着')[i]))) * o2
            card(cv, 90, y0, 990, y0 + 240, mix(col, INK, 0.88), 0.92 * max(o, 0.35 * o2), col, glow=0.4)
            label(cv, n, 150, y0 + 75, 40, WHITE, max(o, 0.6 * o2), 'sans_black', anchor='l')
            label(cv, d, 150, y0 + 160, 32, col, o, 'sans_black', anchor='l')
        label(cv, '门都只为它们开', W / 2, 1100, 36, WHITE, o2 * ease(lin(t, WT('z2', '门都只为它们开') - 0.4, WT('z2', '门都只为它们开'))), 'sans_black')
        s_, od = pop(t, HIT['diff'] - 0.4, 0.5)
        big(cv, '差就差在第二关', W / 2, 1200, 52, a=od * o2, grad=BLUEG, glow=0.4)
    o3 = fi(x3)
    if o3 <= 0.003: return
    big(cv, '拿到牌照，只是站进了收费站', W / 2, 500, 48, a=o3 * ease(lin(t, T('z3'), T('z3') + 0.4)), color=WHITE, glow=0.2)
    for i, (n, _) in enumerate(GATES):
        oo = ease(lin(t, WT('z3', n) - 0.3, WT('z3', n) + 0.2)) * o3
        chip(cv, n, W / 2, 640 + i * 95, oo, GCOL[i], 34)
    big(cv, FINAL_LINE, W / 2, 1110, 54, a=ease(lin(t, WT('z3', '三关都过') - 0.3, WT('z3', '三关都过') + 0.2)) * o3, grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))


TEALG = ((0.70, 0.98, 0.90), (0.30, 0.72, 0.64))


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


CLIP_OFF = {}   # 每段视频从第几秒开始用（看过素材后定）


CAPS = {   # 素材说明（画面左下角小字）：不是本案例本身的画面一律标“示意”
    'toll': '沪宁高速 · 原安亭收费站（江苏—上海交界）', 'hw': '沪宁高速与沪宁高铁并行', 'hw2': '无锡枢纽（G2 / G42，含沪宁段）',
    'toll2': '高速公路收费站（示意）', 'v_hw_v': '连霍高速 · 西安段（示意）', 'v_hw_v2': '连霍高速 · 西安段（示意）',
    'hkex': '港交所交易大厅（旧照）', 'hk_sq': '香港交易广场', 'macau': '澳门路氹', 'macau2': '澳门新葡京', 'v_macau_v': '澳门路氹金光大道',
    'wdd': '乌东德水电站', 'tgd': '三峡大坝', 'tgd2': '三峡大坝', 'xld': '溪洛渡水电站（2011 年施工中）', 'v_tg_v': '三峡水库开闸泄洪（2020）',
    'books2': '江苏凤凰出版传媒股份有限公司展台', 'books': '无锡新华书店（示意）', 'gas_meter': '燃气灶（示意）', 'v_gas_v': '燃气灶（示意）',
    'taxi': '纽约黄色出租车', 'taxi2': '纽约黄色出租车', 'medallion': '纽约出租车牌照（车身金属牌）', 'uber': '同时接 Uber、Lyft 订单的私家车',
    'v_taxi_v': '纽约时报广场', 'v_taxi_v2': '纽约时报广场', 'plines': 'PacifiCorp 输电线（美国怀俄明州）', 'v_fire_v': '美国加州山火（2023，示意）'}


def caption(cv, k, x0, y1, a):
    s = CAPS.get(k); a = clamp((a - 0.5) * 2)   # 只在画面占主导时显示（两段素材交叉淡化时不叠字）
    if not s or a <= 0.003: return
    w = text_w(s, 'sans_med', 24) + 28
    L = layer(); rect(L, x0 + 12, y1 - 52, x0 + 12 + w, y1 - 12, r=8); fill(cv, L, (0, 0, 0), 0.55 * a)
    text(cv, s, x0 + 26, y1 - 32, 'sans_med', 24, WHITE, anchor='l', alpha=0.92 * a)


CLIP_Z = {'tg_v': 1.18}   # 放大裁掉角落台标（中新视频）


def media(cv, t, t0, vkey, pkeys, x0, y0, x1, y1, a, edge=GOLD, dur=8.0, off=None, **g):
    """有视频片段就放视频，否则放照片；视频播完前 0.8 秒交叉淡化到照片（不停在最后一帧）。返回署名键，左下角加素材说明"""
    k = pick(*pkeys)
    if vkey and vid(vkey):
        c = CLIPS[vkey]; t0e = t0 - (CLIP_OFF.get(vkey, 0.0) if off is None else off); end = (c.n - 1) / c.fps
        kh = ease(lin(t - t0e, end - 0.8, end - 0.2)) if k else 0.0
        if kh < 0.999:
            z = CLIP_Z.get(vkey, 1.0)
            vpanel(cv, c, t, t0e, x0, y0, x1, y1, a, z, z * 1.06, dur, edge=edge, **g)
        if kh > 0.001: pic(cv, k, x0, y0, x1, y1, a * kh, 1.0, edge=edge, **g)
        kk = 'v_' + vkey if kh < 0.5 else k
        caption(cv, kk, x0, y1, a); return kk
    if k: pic(cv, k, x0, y0, x1, y1, a, 1.0, edge=edge, **g); caption(cv, k, x0, y1, a)
    return k


SC = [  # (start, end, fn)
    (0.0, T('o3') - 0.3, sc_road), (T('o3') - 0.3, T('o5') - 0.3, sc_gas), (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p2') - 0.3, sc_law), (T('p2') - 0.3, T('p4') - 0.3, sc_franchise),
    (T('p4') - 0.3, T('a1') - 0.3, sc_area), (T('a1') - 0.3, T('a4') - 0.3, sc_hkex), (T('a4') - 0.3, T('b1') - 0.3, sc_pay),
    (T('b1') - 0.3, T('b3') - 0.3, sc_road2), (T('b3') - 0.3, T('b5') - 0.3, sc_gas2), (T('b5') - 0.3, T('c1') - 0.3, sc_gap),
    (T('c1') - 0.3, T('c3') - 0.3, sc_term), (T('c3') - 0.3, T('g1') - 0.3, sc_macau), (T('g1') - 0.3, T('g5') - 0.3, sc_cjdl),
    (T('g5') - 0.3, T('f1') - 0.3, sc_fh), (T('f1') - 0.3, T('f4') - 0.3, sc_taxi), (T('f4') - 0.3, T('k1') - 0.3, sc_bhe),
    (T('k1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]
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
NOSUB = {'z3'}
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
