"""《有些东西，花钱也买不来｜学习曲线与时间压缩不经济》全部分镜（1080×1920 · 30fps）。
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
    s_ = '%s：%s · Wikimedia Commons' % (pre, ' ／ '.join(parts)); sz = 22
    while text_w(s_, 'sans_light', sz) > W - 112 and sz > 18: sz -= 1
    text(cv, s_, 56, y, 'sans_light', sz, GREY, anchor='l', alpha=0.75 * a)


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



# ═══════════════════════════ 第 07 期 · 学习曲线与时间压缩不经济 · 竖版分镜 ═══════════════════════════
# 画面母题：浴缸水位（攒下来的经验）、学习曲线（越做越好）、时间轴上的追赶距离。不用城墙、护城河的画面。

def kv(cv, k, v, y, a, col=GOLD, vsize=60, x=W / 2):
    """一行：小标签 + 大数字（数字用 Oswald，单位用黑体）"""
    label(cv, k, x, y - 58, 28, GREY, a, 'sans_bold')
    num, unit = v
    stat(cv, x, y + 8, num, unit, a, col=col, size=vsize, usize=int(vsize * 0.42))


def curve(cv, x0, y0, x1, y1, f, k, col, a, w=5):
    """在框里画 y=f(x) (x,y∈[0,1])，k 为画到的比例"""
    if k <= 0.002 or a <= 0.003: return
    n = max(2, int(80 * k)); pts = []
    for i in range(n + 1):
        u = k * i / n; pts.append((x0 + (x1 - x0) * u, y1 - (y1 - y0) * f(u)))
    L = layer(); poly(L, pts, w); stroke_layer(cv, L, col, a, glow=0.8)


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


GATES = (('经验真值钱', '差距大到客户愿意为此付钱'), ('经验带不走', '买不走，也挖不走'), ('对手追不上', '时间压不缩，领先的人还在走'))
GCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
WATER = (0.38, 0.66, 0.92)        # 浴缸里的水：攒下来的经验
KR = (0.55, 0.70, 0.95)           # 韩国 / 领先者
CN = (0.98, 0.56, 0.30)           # 中国大陆 / 追赶者
SS = (0.62, 0.66, 0.78)           # 三星
TS = GOLD                         # 台积电
_RNG = np.random.default_rng(7)
DROPS = [(float(a), float(b), float(c)) for a, b, c in zip(_RNG.uniform(-1, 1, 60), _RNG.uniform(0.3, 1.0, 60), _RNG.uniform(0, 1, 60))]


def gate_nav(cv, active, a, y=250, done=()):
    """三关的固定导航条（02–04 段顶部）"""
    for i, (n, _) in enumerate(GATES):
        x = 200 + i * 340; on = i == active; ok = i in done; c = GCOL[i]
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


def scorecard(cv, t, x0, y0, rows, a, w=940, mx=330):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 27, GREY, o, 'sans_med', anchor='l')


def tub(cv, cx, cy, w, h, level, a, t=0.0, tap=0.0, splash=0.0, leak=0.0, col=WATER, edge=WHITE, name=None):
    """浴缸：U 形缸体 + 水位；tap 水流粗细（0–1），splash 水花（0–1），leak 底部漏水（0–1）"""
    if a <= 0.003: return
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2; r = h * 0.35
    lv = clamp(level)
    if lv > 0.003:   # 水
        top = y1 - (h - 10) * lv; L = layer()
        wave = [(x, top + 5 * math.sin(x / 38 + t * 2.4)) for x in np.linspace(x0 + 8, x1 - 8, 40)]
        pts = wave + [(x1 - 8, y1 - r * 0.4), (x1 - r, y1 - 6), (x0 + r, y1 - 6), (x0 + 8, y1 - r * 0.4)]
        fpoly(L, pts); fill(cv, L, col, 0.55 * a)
        L = layer(); poly(L, wave, 3); stroke_layer(cv, L, mix(col, WHITE, 0.5), 0.8 * a, glow=0.5)
    L = layer()   # 缸体
    poly(L, [(x0 - 18, y0), (x0, y0), (x0, y1 - r)], 5); arc(L, (x0 + r, y1 - r), r, 90, 180, 5)
    line(L, (x0 + r, y1), (x1 - r, y1), 5); arc(L, (x1 - r, y1 - r), r, 0, 90, 5)
    poly(L, [(x1, y1 - r), (x1, y0), (x1 + 18, y0)], 5)
    line(L, (x0 + w * 0.18, y1 + 4), (x0 + w * 0.12, y1 + 34), 5); line(L, (x1 - w * 0.18, y1 + 4), (x1 - w * 0.12, y1 + 34), 5)
    stroke_layer(cv, L, edge, 0.85 * a, glow=0.3)
    if tap > 0.01:   # 水龙头与水流
        tx = x0 + w * 0.16; ty = y0 - 120
        L = layer(); poly(L, [(tx - 70, ty - 40), (tx - 70, ty), (tx, ty), (tx, ty + 18)], 10); stroke_layer(cv, L, GREY, 0.9 * a)
        sw = 4 + 26 * tap; bottom = y1 - (h - 10) * lv - 4
        L = layer(); rect(L, tx - sw / 2, ty + 18, tx + sw / 2, bottom); fill(cv, L, col, 0.75 * a)
    if splash > 0.01:  # 水花：从落水点向外溅出，飞出缸外的就“浪费”了
        tx = x0 + w * 0.16; base = y1 - (h - 10) * lv
        L = layer()
        for dx, vy, ph in DROPS[:int(60 * splash)]:
            u = (t * 1.3 + ph) % 1.0
            px = tx + dx * 260 * u; py = base - vy * 300 * u + 520 * u * u
            if py < y1 + 30: circle(L, (px, py), 6 + 4 * (1 - u), fill=True)
        fill(cv, L, mix(col, WHITE, 0.3), 0.8 * a * splash)
    if leak > 0.01:
        L = layer()
        for k in range(3):
            u = (t * 0.9 + k / 3) % 1.0
            circle(L, (cx + (k - 1) * 40, y1 + 20 + 160 * u * u), 7, fill=True)
        fill(cv, L, col, 0.8 * a * leak)
    if name: label(cv, name, cx, y1 + 70, 30, WHITE, a, 'sans_bold')


def wafer(cv, cx, cy, r, yld, a, k=1.0, seed=3, good=GOLD, bad=(0.55, 0.20, 0.20)):
    """晶圆：圆内的方格芯片，yld 比例点亮为好芯片，k 为点亮进度"""
    if a <= 0.003: return
    L = layer(); circle(L, (cx, cy), r, 3); stroke_layer(cv, L, GREY, 0.9 * a)
    g = r / 6.2; cells = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = cx + i * g, cy + j * g
            if math.hypot(abs(x - cx) + g / 2, abs(y - cy) + g / 2) < r - 4: cells.append((x, y))
    rng = np.random.default_rng(seed); order = rng.permutation(len(cells))
    n_on = int(len(cells) * k + 0.5); n_good = int(len(cells) * yld + 0.5)
    Lg = layer(); Lb = layer(); Lo = layer()
    for rank, idx in enumerate(order):
        x, y = cells[idx]; tgt = Lo if rank >= n_on else (Lg if rank < n_good else Lb)
        rect(tgt, x - g * 0.42, y - g * 0.42, x + g * 0.42, y + g * 0.42, r=3)
    fill(cv, Lo, (0.20, 0.21, 0.24), 0.9 * a); fill(cv, Lb, bad, 0.9 * a); fill(cv, Lg, good, 0.95 * a)
    return len(cells)


def yr_x(y, y0, y1, x0, x1): return x0 + (x1 - x0) * (y - y0) / (y1 - y0)


def series(cv, pts, k, col, a, w=6, glow=0.8):
    """折线逐段画出：pts 为像素点，k 为画到的比例"""
    if k <= 0.002 or a <= 0.003: return
    seg = [0.0]
    for p, q in zip(pts, pts[1:]): seg.append(seg[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tot = seg[-1] * k; out = [pts[0]]
    for i in range(1, len(pts)):
        if seg[i] <= tot: out.append(pts[i])
        else:
            f = (tot - seg[i - 1]) / max(1e-6, seg[i] - seg[i - 1]); p, q = pts[i - 1], pts[i]
            out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)); break
    L = layer(); poly(L, out, w); stroke_layer(cv, L, col, a, glow=glow)
    return out[-1]


def year_axis(cv, x0, x1, y, years, y0, y1, a, size=24):
    L = layer(); line(L, (x0, y), (x1, y), 3); stroke_layer(cv, L, GREY, 0.7 * a)
    for yy in years: label(cv, str(yy), yr_x(yy, y0, y1, x0, x1), y + 30, size, GREY, a, 'oswald')


# ── 引子 · 第一场：液晶屏 ──
LCD_X = (110, 980); LCD_Y = (430, 800); LCD_YR = (1995, 2025)
KR_PTS = [(1995, 0.10), (2000, 0.32), (2005, 0.62), (2010, 0.80), (2014, 0.78), (2018, 0.55), (2022, 0.20), (2025, 0.08)]
CN_PTS = [(2003, 0.02), (2008, 0.10), (2012, 0.30), (2015, 0.52), (2018, 0.78), (2022, 0.90), (2025, 0.94)]


def _lcd_pts(P):
    return [(yr_x(y, *LCD_YR, *LCD_X), LCD_Y[1] - (LCD_Y[1] - LCD_Y[0]) * v) for y, v in P]


def sc_race_lcd(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.8, T('o2') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '过去二十年', W / 2, 380, 40, GREY, o1, 'sans_bold')
        big(cv, '两场用钱追的比赛', W / 2, 480, 72, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, d, ts) in enumerate((('第一场', '液晶屏', WT('o1', '两场') + 0.2), ('第二场', '芯片代工', WT('o1', '两场') + 0.6))):
            o = ease(lin(t, ts, ts + 0.4)) * o1; y = 680 + i * 170
            card(cv, 160, y - 60, 920, y + 60, (0.08, 0.08, 0.10), 0.9 * o, (KR, TS)[i], glow=0.3)
            label(cv, n, 220, y, 32, GREY, o, 'sans_bold', anchor='l')
            label(cv, d, 380, y, 44, WHITE, o, 'sans_black', anchor='l')
        ok_ = ease(lin(t, WT('o1', '追的一方') - 0.3, WT('o1', '追的一方') + 0.3)) * o1
        label(cv, '追的一方：都不缺钱，也都买得到最好的机器', W / 2, 1100, 32, GOLD_HI, ok_, 'sans_bold')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '第一场 · 液晶屏', W / 2, 300, 46, WHITE, o2, 'sans_black')
    L = layer(); line(L, (LCD_X[0], LCD_Y[1]), (LCD_X[1], LCD_Y[1]), 3); stroke_layer(cv, L, GREY, 0.7 * o2)
    for yy in (1995, 2005, 2015, 2025): label(cv, str(yy), yr_x(yy, *LCD_YR, *LCD_X), LCD_Y[1] + 32, 24, GREY, o2, 'oswald')
    label(cv, '液晶面板产能（示意）', LCD_X[0], LCD_Y[0] - 40, 24, GREY, o2, 'sans_med', anchor='l')
    kk = ease(lin(t, WT('o2', '韩国') - 0.3, WT('o2', '三十年') + 0.6))
    kc = ease(lin(t, WT('o2', '中国大陆') - 0.2, HIT['caught'] + 0.6))
    series(cv, _lcd_pts(KR_PTS), kk if kc < 0.01 else 0.62 + 0.38 * kc, KR, o2)
    series(cv, _lcd_pts(CN_PTS), kc, CN, o2)
    label(cv, '韩国：三星、LG', 980, 352, 28, KR, o2 * kk, 'sans_black', anchor='r')
    label(cv, '中国大陆面板厂', 980, 392, 28, CN, o2 * kc, 'sans_black', anchor='r')
    for i, (yr, s, hk, col) in enumerate(((2022, '三星显示停掉最后一条液晶产线', 'sdc_exit', KR), (2025, 'LG 显示把最后一座大尺寸液晶厂卖给 TCL 华星', 'lgd_sell', KR))):
        s_, o = pop(t, HIT[hk] - 0.4, 0.5); y = 920 + i * 86
        label(cv, str(yr), 110, y, 38, col, o * o2, 'oswald', anchor='l')
        label(cv, s, 230, y, 30, WHITE, o * o2, 'sans_bold', anchor='l')
    s_, o8 = pop(t, HIT['eighty'] - 0.4, 0.5)
    stat(cv, 330, 1160, '≈80%', '', o8 * o2, col=CN, size=104, usize=40)
    label(cv, '全球液晶面板产能', 560, 1130, 30, WHITE, o8 * o2, 'sans_bold', anchor='l')
    label(cv, '在中国大陆', 560, 1185, 30, WHITE, o8 * o2, 'sans_bold', anchor='l')
    source(cv, 'Omdia（产能口径，2026）；三星显示（2022-06）、LG 显示与 TCL 华星公告（2025）', o2 * ease(lin(t, HIT['sdc_exit'] - 0.3, HIT['sdc_exit'] + 0.3)), y=1300)


# ── 引子 · 第二场：3 纳米 ──
def sc_race_chip(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    label(cv, '第二场 · 芯片代工 · 3 纳米', W / 2, 300, 46, WHITE, a, 'sans_black')
    xq = ease(lin(t, WT('o5', '二零二四年') - 0.8, WT('o5', '二零二四年') - 0.3))
    op = a * fo(xq)
    kch = media(cv, t, T('o4') - 0.3, 'euv_anim', ('cleanroom',), 90, 360, 990, 700, op, off=12, sat=0.95, gain=1.0)
    s_, oe = pop(t, HIT['euv'] - 0.5, 0.5)
    chip(cv, '同一种机器：ASML 极紫外光刻机 · 一台一亿多欧元', W / 2, 650, oe * op, GOLD, 28)
    oq = a * fi(xq)
    if oq > 0.003:
        quote_card(cv, '三星芯片业务负责人 全永铉 · 2024 年 10 月 · 公开致歉', ['“我们引起了外界', '对我们技术竞争力的担忧。”'], 90, 380, 990, oq, 44, SS)
    # 时间线：2022 年
    ot = ease(lin(t, WT('o4', '六月三十日') - 0.4, WT('o4', '六月三十日') + 0.2)) * a
    X0, X1, Y = 140, 940, 830
    L = layer(); line(L, (X0, Y), (X1, Y), 3); stroke_layer(cv, L, GREY, 0.7 * ot)
    label(cv, '2022.01', X0, Y + 34, 24, GREY, ot, 'oswald'); label(cv, '2022.12', X1, Y + 34, 24, GREY, ot, 'oswald')
    for i, (n, frac, col, ts, yy) in enumerate((('三星 · 6 月 30 日宣布量产', 0.49, SS, WT('o4', '六月三十日'), Y - 60),
                                                  ('台积电 · 12 月 29 日', 0.99, TS, HIT['first3'] - 0.2, Y + 90))):
        o = ease(lin(t, ts - 0.2, ts + 0.3)) * ot; x = X0 + (X1 - X0) * frac
        L = layer(); circle(L, (x, Y), 12, fill=True); fill(cv, L, col, o)
        label(cv, n, min(max(x, 260), 820), yy, 30, col, o, 'sans_black')
    s_, of = pop(t, HIT['first3'] - 0.4, 0.5)
    label(cv, '早了半年', 740, Y + 40, 26, SS, of * ot, 'sans_black')
    # 份额
    for i, (n, v, txt, col, hk) in enumerate((('台积电', 72.5, '72.5%', TS, 'share'), ('三星', 5.9, '5.9%', SS, 'samsung6'))):
        o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * a; kb = ease(lin(t, HIT[hk] - 0.3, HIT[hk] + 0.9)); y = 1030 + i * 90
        label(cv, n, 100, y, 34, col, o, 'sans_black', anchor='l')
        bar(cv, 260, y, 860, v / 80 * kb, col, o, 40)
        label(cv, txt, 990, y, 36, col, o * kb, 'oswald', anchor='r')
    label(cv, '全球芯片代工收入份额 · 2026 年第二季度', W / 2, 960, 26, GREY, a * ease(lin(t, HIT['share'] - 0.4, HIT['share'])), 'sans_bold')
    source(cv, '三星、台积电公告（2022）；集邦咨询；彭博（2024-10-08）', a, y=1300)
    cred(cv, [kch], op, y=1345)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o6') - 0.3, T('o6') + 0.3))
    for i, (n, d, mk, col, ts) in enumerate((('液晶屏', '追上了', '✓', TEAL, WT('o6', '一场追上了')),
                                             ('3 纳米芯片代工', '怎么也追不上', '✗', RED, HIT['contrast']))):
        y0 = 360 + i * 300; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, 90, y0, 990, y0 + 230, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, 150, y0 + 70, 40, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, 150, y0 + 155, 44, col, o, 'sans_black', anchor='l')
        check(cv, 900, y0 + 115, mk, o, 60)
    label(cv, '同样是砸钱、买机器去追', W / 2, 300, 34, GREY, a, 'sans_bold')
    o6 = ease(lin(t, WT('o6', '差在哪') - 0.3, WT('o6', '差在哪') + 0.2))
    big(cv, '差在哪？', W / 2, 1100, 76, a=o6, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2))
    L = layer(); line(L, (W / 2 - 440 * k, CY + 30), (W / 2 + 440 * k, CY + 30), 3); stroke_layer(cv, L, GOLD, 0.7 * k, glow=1.2, add=True)
    L = layer()
    for i in range(23):
        x = W / 2 - 440 + i * 40
        if abs(x - W / 2) <= 440 * k: line(L, (x, CY + 30), (x, CY + 30 - (16 if i % 5 == 0 else 8)), 2)
    stroke_layer(cv, L, GOLD, 0.6 * k)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '有些东西，', W / 2, CY - 230, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '花钱也买不来', W / 2, CY - 95, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '学习曲线', W / 2, CY + 140, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    big(cv, '与时间压缩不经济', W / 2, CY + 230, 56, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.1)
    label(cv, 'LEARNING CURVES & TIME COMPRESSION', W / 2, CY + 315, 24, GOLD, o2 * 0.85, 'corm_med', track=0.2)
    label(cv, '《企业的护城河》第 07 期', W / 2, CY + 370, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 学习曲线：赖特 → 自由轮 ──
def sc_curve(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x2 = ease(lin(t, T('p2') - 0.8, T('p2') - 0.3)); x3 = ease(lin(t, T('p3') - 0.8, T('p3') - 0.3))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '1936 · 飞机工程师 T. P. 赖特', W / 2, 310, 34, GREY, o1, 'sans_bold')
        big(cv, '累计产量每翻一番', W / 2, 400, 58, a=o1, color=WHITE, glow=0.2)
        big(cv, '每架工时降掉一截', W / 2, 480, 58, a=o1 * ease(lin(t, HIT['wright'] - 0.4, HIT['wright'])), grad=GOLDG, glow=0.4)
        X0, X1, YB, HB = 140, 960, 1060, 420
        L = layer(); line(L, (X0 - 20, YB), (X1, YB), 3); stroke_layer(cv, L, GREY, 0.7 * o1)
        for i, n in enumerate((1, 2, 4, 8, 16, 32, 64)):
            x = X0 + 30 + i * 128; v = 0.8 ** i; ki = ease(lin(t, HIT['wright'] - 0.6 + i * 0.22, HIT['wright'] - 0.2 + i * 0.22))
            L = layer(); rect(L, x - 40, YB - HB * v * ki, x + 40, YB, r=6); fill(cv, L, mix(GOLD, WATER, i / 7), 0.9 * o1 * ki)
            label(cv, str(n), x, YB + 34, 26, GREY, o1 * ki, 'oswald')
            label(cv, '%d%%' % round(100 * v), x, YB - HB * v - 30, 24, WHITE, o1 * ki * ease(lin(t, HIT['twenty'] - 0.4, HIT['twenty'])), 'oswald')
        label(cv, '累计产量（架）', X1, YB + 80, 26, GREY, o1, 'sans_med', anchor='r')
        label(cv, '每架工时', X0 - 20, YB - HB - 70, 26, GREY, o1, 'sans_med', anchor='l')
        s_, o = pop(t, HIT['twenty'] - 0.4, 0.5)
        label(cv, '后来常用的数字：每翻一番，降两成左右', W / 2, 1210, 32, GOLD_HI, o * o1, 'sans_black')
        source(cv, 'Wright（1936）；“约 20%”为后来的通行经验数；柱高为示意', o1, y=1300)
    o2 = a * fi(x2) * fo(x3)
    if o2 > 0.003:
        kl = pick('liberty_ways', 'liberty_loc', 'liberty_launch')
        pic(cv, kl, 90, 320, 990, 760, o2, 1.0, edge=GOLD, sat=0.6, gain=0.9)
        s_, ol = pop(t, HIT['liberty'] - 0.4, 0.5)
        chip(cv, '二战“自由轮” · 同一套图纸 · 2,700 多艘', W / 2, 820, ol * o2, GOLD, 30)
        for i, (n, d, v, col, hk) in enumerate((('最早的几艘', '200 多天', 230, RED, 'l200'), ('1943 年', '40 天左右', 40, TEAL, 'l40'))):
            o = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * o2; kb = ease(lin(t, HIT[hk] - 0.3, HIT[hk] + 0.8)); y = 950 + i * 110
            label(cv, n, 100, y, 32, WHITE, o, 'sans_black', anchor='l')
            bar(cv, 330, y, 790, v / 240 * kb, col, o, 44)
            label(cv, d, 990, y, 34, col, o, 'sans_black', anchor='r')
        label(cv, '造一艘船要多少天', W / 2, 880, 26, GREY, o2 * ease(lin(t, HIT['l200'] - 0.5, HIT['l200'])), 'sans_med')
        source(cv, '1941–1945 年共 2,710 艘；首批约 230 天，1943 年中位数 39 天（维基百科、史密森学会）', o2, y=1300)
        cred(cv, [kl], o2, y=1345)
    o3 = a * fi(x3)
    if o3 > 0.003:
        kk_ = media(cv, t, T('p3') - 0.6, 'liberty_rivet', ('liberty_keel', 'liberty_launch', 'liberty_loc'), 90, 320, 990, 700, o3 * 0.85, edge=None, sat=0.6, gain=0.7)
        if kk_ == 'v_liberty_rivet': label(cv, '示意：今天修复中的自由轮“约翰·W·布朗号”', 120, 355, 24, WHITE, o3, 'sans_bold', anchor='l')
        for i, n in enumerate(('工人更熟练', '工装更顺手', '返工更少')):
            chip(cv, n, 200 + i * 340, 790, ease(lin(t, WT('p3', n) - 0.3, WT('p3', n) + 0.2)) * o3, WATER, 32)
        s_, o = pop(t, HIT['curve'] - 0.4, 0.5)
        big(cv, '学习曲线', W / 2, 950, 92, a=o * o3, grad=GOLDG, glow=0.6)
        oo = ease(lin(t, WT('p3', '经验不是') - 0.3, WT('p3', '经验不是') + 0.3)) * o3
        label(cv, '经验不是想出来的，', W / 2, 1090, 40, WHITE, oo, 'sans_black')
        label(cv, '是一件一件做出来的', W / 2, 1160, 40, GOLD_HI, oo * ease(lin(t, WT('p3', '做出来的') - 0.5, WT('p3', '做出来的'))), 'sans_black')
        cred(cv, [kk_], o3, y=1345)


# ── 01 · 浴缸：时间压缩不经济；巴菲特 ──
def sc_tub(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, T('p5') - 0.8, T('p5') - 0.3))
    o1 = a * fo(x5)
    if o1 > 0.003:
        label(cv, '1989 · 战略学者 迪里克斯 & 库尔', W / 2, 300, 32, GREY, o1, 'sans_bold')
        ot = ease(lin(t, HIT['tub'] - 0.6, HIT['tub'])) * o1
        big(cv, '优势像浴缸里的水', W / 2, 390, 60, a=ot, color=WHITE, glow=0.2)
        ts_ = HIT['splash'] - 1.5; hard = ease(lin(t, ts_, ts_ + 0.8))
        lvl = 0.12 + 0.34 * ease(lin(t, HIT['tub'] - 0.5, ts_)) + 0.16 * ease(lin(t, ts_, T('p5')))
        tub(cv, W / 2, 790, 640, 280, lvl, ot, t, tap=0.25 + 0.75 * hard, splash=hard)
        for i, (n, ts, col) in enumerate((('钱 = 水龙头', HIT['tub'] + 0.6, GREY), ('拧得越猛，溅出去的越多', HIT['splash'] - 0.3, RED))):
            label(cv, n, W / 2, 1010 + i * 60, 32, col, ease(lin(t, ts - 0.3, ts + 0.2)) * o1, 'sans_bold')
        oi = ease(lin(t, WT('p4', '投入翻一倍') - 0.3, WT('p4', '投入翻一倍') + 0.2)) * o1
        label(cv, '投入 ×2  →  攒下的经验 远不到 ×2', W / 2, 1130, 32, WHITE, oi, 'sans_black')
        s_, oc = pop(t, HIT['tcd'] - 0.5, 0.5)
        big(cv, '时间压缩不经济', W / 2, 1220, 62, a=oc * o1, grad=GOLDG, glow=0.5)
        source(cv, 'Dierickx & Cool, Management Science, 1989；“溅出去”是本片的形象说法', o1, y=1300)
    o2 = a * fi(x5)
    if o2 > 0.003:
        pic(cv, 'buffett_2015', 90, 330, 990, 760, o2, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.85)
        rv = ease(lin(t, T('p5') + 0.8, WT('p5', '一个孩子', end=True)))
        quote_card(cv, '巴菲特 · 1985 年致股东信', ['不管多有才华、多努力，', '有些事就是需要时间：', '你没法让九个女人同时怀孕，', '一个月就生出一个孩子。'],
                   90, 800, 990, o2, 40, GOLD, reveal=rv)
        source(cv, '伯克希尔 1985 年致股东信（原语境：对大都会收购 ABC 要有耐心）', o2, y=1300)
        cred(cv, ['buffett_2015'], o2, y=1345)


# ── 01 · 第一性原理：公式 → 三星 → 三关 ──
def sc_formula(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p6') - 0.3, T('p6') + 0.4))
    x8 = ease(lin(t, T('p8') - 0.8, T('p8') - 0.3))
    o1 = a * fo(x8)
    if o1 > 0.003:
        label(cv, '这一期的第一性原理', W / 2, 300, 34, GREY, o1, 'sans_bold')
        big(cv, '对手要追上你，要补两样', W / 2, 390, 54, a=o1, color=WHITE, glow=0.2)
        only = ease(lin(t, HIT['only'] - 0.4, HIT['only'] + 0.2))
        for i, (n, d, col, hk) in enumerate((('钱买得到的', '机器 · 厂房 · 技术授权', TEAL, 'buy'), ('只能一年一年攒的', '经验', GOLD, 'earn'))):
            s_, o = pop(t, HIT[hk] - 0.4, 0.5); y0 = 470 + i * 250; dimk = 1 - 0.55 * only if i == 0 else 1.0
            card(cv, 90, y0, 990, y0 + 200, mix(col, INK, 0.86), 0.92 * o * o1 * dimk, col, glow=0.3 + 0.6 * only * i)
            label(cv, n, 140, y0 + 65, 44, col, o * o1 * dimk, 'sans_black', anchor='l')
            label(cv, d, 140, y0 + 140, 34, WHITE, o * o1 * dimk, 'sans_bold', anchor='l')
            if i == 1: tub(cv, 830, y0 + 105, 170, 90, 0.55, o * o1, t, edge=GOLD)
        label(cv, '+', W / 2, 695, 50, WHITE, o1 * ease(lin(t, HIT['earn'] - 0.4, HIT['earn'])), 'sans_black')
        label(cv, '时间能不能成为护城河，只看这一项', W / 2, 1000, 34, GOLD_HI, only * o1, 'sans_black')
        o7 = ease(lin(t, T('p7') - 0.3, T('p7') + 0.2)) * o1
        if o7 > 0.003:
            label(cv, '三星', 100, 1100, 36, SS, o7, 'sans_black', anchor='l')
            bar(cv, 220, 1100, 560, 1.0, TEAL, o7, 40); label(cv, '补齐了', 390, 1160, 26, TEAL, o7, 'sans_bold')
            kg = ease(lin(t, HIT['samsung_gap'] - 0.4, HIT['samsung_gap'] + 0.3))
            bar(cv, 600, 1100, 980, 0.35, GOLD, o7, 40)
            L = layer(); rect(L, 600 + 380 * 0.35 + 6, 1080, 980, 1120, fill=False, w=3, r=20); stroke_layer(cv, L, RED, o7 * kg, glow=0.6)
            label(cv, '差距全在这里', 790, 1160, 26, RED, o7 * kg, 'sans_bold')
        source(cv, '公式与三关为本片的归纳（据 Dierickx & Cool, 1989）', o1, y=1300)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    s_, oh = pop(t, HIT['not_history'] - 0.5, 0.5)
    big(cv, '历史悠久 ≠ 时间壁垒', W / 2, 330, 66, a=oh * o2, grad=GOLDG, glow=0.5)
    label(cv, '你做了很久，不代表对手也要熬很久', W / 2, 420, 32, WHITE, oh * o2, 'sans_bold')
    label(cv, '时间成为护城河，要过三关', W / 2, 530, 36, WHITE, o2 * ease(lin(t, WT('p8', '三关') - 0.3, WT('p8', '三关') + 0.2)), 'sans_black')
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.3, 0.5); y = 690 + i * 200; c = GCOL[i]
        card(cv, 90, y - 80, 990, y + 80, mix(c, INK, 0.85), 0.92 * o * o2, c, glow=0.5)
        label(cv, '①②③'[i], 160, y, 54, c, o * o2, 'sans_black')
        label(cv, n, 230, y - 26, 44, c, o * o2, 'sans_black', anchor='l')
        label(cv, d, 230, y + 34, 30, WHITE, o * o2, 'sans_med', anchor='l')


# ── 02 · 第一关：经验真值钱 ──
def sc_gate1(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav(cv, 0, a)
    x3 = ease(lin(t, T('a3') - 0.8, T('a3') - 0.3)); x4 = ease(lin(t, T('a4') - 0.8, T('a4') - 0.3)); x5 = ease(lin(t, T('a5') - 0.8, T('a5') - 0.3))
    o1 = a * fo(x3)
    if o1 > 0.003:
        s_, oy = pop(t, HIT['yield'] - 0.4, 0.5)
        big(cv, '良率', W / 2, 380, 72, a=oy * o1, grad=GOLDG, glow=0.4)
        label(cv, '一片晶圆上做出来的芯片，能用的占多少', W / 2, 460, 30, WHITE, oy * o1, 'sans_bold')
        o2 = ease(lin(t, T('a2') - 0.3, T('a2') + 0.3)) * o1
        two = ease(lin(t, WT('a2', '同样一片晶圆') - 0.4, WT('a2', '同样一片晶圆') + 0.3))
        for i, (yl, n, col) in enumerate(((0.9, '良率 90%', TEAL), (0.45, '良率 45%', RED))):
            if i == 1 and two < 0.01: continue
            cx = W / 2 + (-250 if i == 0 else 250) * two; oo = o1 if i == 0 else o1 * two
            wafer(cv, cx, 750, 180, yl, oo, ease(lin(t, T('a1') + 0.5 + i * 0.6, T('a2') + 1.5 + i * 0.6)), seed=3 + i, good=GOLD)
            label(cv, n, cx, 960, 34, col, oo * two if i == 0 else oo, 'sans_black')
        label(cv, '要走几百上千道工序、前后几个月；哪一道差一点，整颗都可能报废', W / 2, 515, 26, GREY, o2 * (1 - two), 'sans_med')
        s_, od = pop(t, HIT['double'] - 0.5, 0.5)
        label(cv, '每颗好芯片的成本', W / 2, 1050, 30, GREY, od * o1, 'sans_bold')
        for i, (n, v, col) in enumerate((('×1', 0.45, TEAL), ('×2', 0.9, RED))):
            x = 290 + i * 500
            bar(cv, x - 180, 1130, x + 180, v, col, od * o1, 36)
            label(cv, n, x, 1190, 36, col, od * o1, 'oswald')
        source(cv, '示意：每颗好芯片成本 = 晶圆成本 ÷ 好芯片数（晶圆成本相同）；工序数为行业通行量级', o1, y=1300)
    o3 = a * fi(x3) * fo(x4)
    if o3 > 0.003:
        ktf = media(cv, t, T('a3') - 0.3, 'euv_anim', ('tsmc_fab',), 90, 330, 990, 680, o3, off=79, sat=0.9, gain=0.95)
        s_, oq = pop(t, HIT['qualcomm'] - 0.5, 0.5)
        chip(cv, '2022 · 高通一款旗舰芯片：三星 → 台积电', W / 2, 740, oq * o3, GOLD, 30)
        label(cv, '据当时多家媒体报道：主要原因是良率', W / 2, 810, 28, GREY, oq * o3, 'sans_med')
        s_, og = pop(t, HIT['gm'] - 0.5, 0.5)
        stat(cv, W / 2, 960, '59.9%', '', og * o3, col=GOLD, size=130, usize=40, grad=GOLDG)
        label(cv, '台积电 2025 年毛利率：每卖 100 元，毛利将近 60 元', W / 2, 1070, 30, WHITE, og * o3, 'sans_bold')
        oc = ease(lin(t, WT('a3', '客户肯为') - 0.3, WT('a3', '客户肯为') + 0.2)) * o3
        label(cv, '客户肯为这份经验付钱', W / 2, 1170, 40, GOLD_HI, oc, 'sans_black')
        source(cv, 'GSMArena、PhoneArena（2022，据报道）；台积电 2025 年全年业绩（2026-01-15）', o3, y=1300)
        cred(cv, [ktf], o3, y=1345)
    o4 = a * fi(x4) * fo(x5)
    if o4 > 0.003:
        kc_ = pick('chang')
        if kc_: pic(cv, kc_, 90, 330, 420, 700, o4, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.9)
        else:
            card(cv, 90, 330, 420, 700, (0.10, 0.09, 0.08), 0.92 * o4, GOLD, glow=0.3)
            big(cv, '张', 255, 500, 150, a=o4, grad=GOLDG, glow=0.4, fname='serif_black')
            label(cv, 'Morris Chang', 255, 640, 26, GOLD, o4, 'corm_med')
        label(cv, '张忠谋', 470, 380, 48, GOLD, o4, 'serif_black', anchor='l')
        label(cv, '台积电创始人', 470, 450, 30, WHITE, o4, 'sans_bold', anchor='l')
        label(cv, '1958 · 进德州仪器', 470, 510, 30, GREY, o4, 'sans_bold', anchor='l')
        label(cv, '晶体管生产线的良率', 470, 590, 28, WHITE, o4 * ease(lin(t, WT('a4', '良率几乎为零') - 0.3, WT('a4', '良率几乎为零'))), 'sans_med', anchor='l')
        ky = ease(lin(t, WT('a4', '良率几乎为零'), HIT['yield30'] + 0.3))
        bar(cv, 470, 650, 980, 0.28 * ky, GOLD, o4, 36)
        label(cv, '%d%%' % round(27.5 * ky) if ky < 0.99 else '25–30%', 980, 600, 34, GOLD, o4 * ky, 'oswald', anchor='r')
        op = ease(lin(t, HIT['pricing'] - 0.4, HIT['pricing'] + 0.3)) * o4
        if op > 0.003:
            label(cv, '把学习曲线用到了定价上', W / 2, 790, 38, WHITE, op, 'sans_black')
            CX0, CX1, CY0, CY1 = 170, 930, 860, 1180
            L = layer(); arrow(L, (CX0, CY1), (CX1 + 20, CY1), 3, 14); arrow(L, (CX0, CY1), (CX0, CY0 - 10), 3, 14); stroke_layer(cv, L, GREY, 0.8 * op)
            label(cv, '累计产量', CX1, CY1 + 36, 24, GREY, op, 'sans_med', anchor='r')
            curve(cv, CX0 + 10, CY0 + 10, CX1, CY1 - 10, lambda u: 0.95 * (1 - u) ** 2.2 + 0.08, ease(lin(t, HIT['pricing'], HIT['pricing'] + 1.6)), RED, op)
            L = layer(); line(L, (CX0 + 10, CY1 - 150), (CX1, CY1 - 150), 4); stroke_layer(cv, L, GOLD, op * ease(lin(t, WT('a4', '低价') - 0.3, WT('a4', '低价') + 0.2)), glow=0.6)
            label(cv, '成本', CX0 + 40, CY0 + 20, 26, RED, op, 'sans_bold', anchor='l')
            label(cv, '报价：按量产以后的成本', CX1, CY1 - 190, 26, GOLD, op * ease(lin(t, WT('a4', '低价') - 0.3, WT('a4', '低价') + 0.2)), 'sans_bold', anchor='r')
        source(cv, '张忠谋口述史（计算机历史博物馆，2007）；斯坦福工程学院', o4, y=1300)
        if kc_: cred(cv, [kc_], o4, y=1345)
    o5 = a * fi(x5)
    if o5 > 0.003:
        label(cv, '反面：开头的液晶屏', W / 2, 340, 40, CN, o5, 'sans_black')
        ob = ease(lin(t, WT('a5', '写进了设备') - 0.4, WT('a5', '写进了设备') + 0.3)) * o5
        card(cv, 400, 410, 680, 560, (0.12, 0.13, 0.16), 0.95 * ob, GREY, r=10)
        label(cv, '设备 + 材料', W / 2, 485, 34, WHITE, ob, 'sans_black')
        kf = ease(lin(t, HIT['equip'] - 0.6, T('a6') + 1.2))
        for i in range(3):
            cx = 230 + i * 310
            L = layer(); line(L, (W / 2, 560), (cx, 640), 4); stroke_layer(cv, L, WATER, 0.6 * ob * kf, glow=0.5)
            tub(cv, cx, 730, 240, 130, 0.12 + 0.68 * kf, ob, t, edge=WHITE)
        label(cv, '新面板厂', W / 2, 850, 28, GREY, ob, 'sans_bold')
        oq = ease(lin(t, WT('a5', '研究液晶产业') - 0.3, WT('a5', '研究液晶产业') + 0.3)) * o5
        quote_block(cv, ['开新厂所需的关键经验，', '相当一部分装在设备和材料里'], W / 2, 920, 32, oq, 'serif_semi', WHITE, 1.4, anchor='c')
        s_, os_ = pop(t, HIT['sdc_share'] - 1.2, 0.5)
        label(cv, '三星的液晶电视面板份额', W / 2, 1060, 28, GREY, os_ * o5, 'sans_bold')
        kd = ease(lin(t, HIT['sdc_share'] - 1.0, HIT['sdc_share'] + 0.2))
        for i, (yr, v) in enumerate(((2014, 22.0), (2022, 2.0))):
            y = 1110 + i * 60; oo = os_ * o5 * (1 if i == 0 else kd)
            label(cv, str(yr), 100, y, 30, GREY, oo, 'oswald', anchor='l')
            bar(cv, 220, y, 880, v / 25, KR, oo, 30)
            label(cv, '%d%%' % v, 990, y, 30, KR, oo, 'oswald', anchor='r')
        on = ease(lin(t, HIT['no_money'] - 0.6, HIT['no_money'])) * o5
        label(cv, '做了三十年，经验拉不开差距，就换不来钱', W / 2, 1240, 32, GOLD_HI, on, 'sans_black')
        source(cv, 'RIETI 讨论稿 07-E-029（2007）；韩国中央日报（2022-06）', o5, y=1300)


# ── 03 · 第二关：经验带不走 ──
def ring_pts(n, cx, cy, r, rot=-90):
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)), cy + r * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]


SUP = ring_pts(36, W / 2, 720, 290, rot=-80)


def sc_gate2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav(cv, 1, a, done=(0,))
    x4 = ease(lin(t, T('b4') - 0.8, T('b4') - 0.3)); x6 = ease(lin(t, T('b6') - 0.8, T('b6') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        ob = ease(lin(t, T('b2') - 0.3, T('b2') + 0.4)) * o1
        card(cv, 370, 620, 710, 820, (0.10, 0.10, 0.12), 0.95 * ob, GOLD, glow=0.5)
        label(cv, 'ASML', W / 2, 690, 50, GOLD, ob, 'oswald')
        label(cv, '极紫外光刻机', W / 2, 765, 32, WHITE, ob, 'sans_black')
        kn = ease(lin(t, WT('b2', '几百家') - 0.4, WT('b2', '几百家') + 1.4))
        L = layer(); Ld = layer()
        for i, p in enumerate(SUP):
            if i / len(SUP) > kn: break
            dx, dy = p[0] - W / 2, p[1] - 720; d = math.hypot(dx, dy)
            line(L, (W / 2 + dx * 0.62, 720 + dy * 0.62), (p[0] - dx * 18 / d, p[1] - dy * 18 / d), 2)
            circle(Ld, p, 9, fill=True)
        stroke_layer(cv, L, WATER, 0.45 * ob, glow=0.3); fill(cv, Ld, WATER, 0.9 * ob)
        oz = ease(lin(t, HIT['zeiss'] - 0.4, HIT['zeiss'] + 0.2)) * ob
        chip(cv, '蔡司：反射镜', 860, 1050, oz, GOLD, 28)
        label(cv, '约 790 家产品供应商', W / 2, 1090, 30, WATER, ob * kn, 'sans_bold')
        s_, o20 = pop(t, HIT['twenty_y'] - 0.5, 0.5)
        chip(cv, '1997 欧洲开始产业化研究  →  2019 大规模量产：20 年', W / 2, 360, o20 * ob, GOLD, 28)
        s_, oc = pop(t, HIT['cant_strip'] - 0.6, 0.5)
        big(cv, '拆开机器，也拆不出那 20 年', W / 2, 1190, 52, a=oc * o1, grad=GOLDG, glow=0.4)
        source(cv, 'ASML 2019 年年报（“20 年的研发历程”，约 790 家产品相关供应商）', o1, y=1300)
    o2 = a * fi(x4) * fo(x6)
    if o2 > 0.003:
        k_az = pick('tsmc_az', 'tsmc_12b')
        pic(cv, k_az, 90, 330, 990, 680, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        label(cv, '台积电 · 美国亚利桑那', W / 2, 730, 34, WHITE, o2, 'sans_black')
        for i, (n, key) in enumerate((('缺有经验的技术工人', '缺有经验'), ('投产推迟', '投产推迟了'), ('从中国台湾派人去带', '派人过去带'))):
            chip(cv, n, W / 2, 810 + i * 80, ease(lin(t, WT('b4', key) - 0.3, WT('b4', key) + 0.2)) * o2, (0.98, 0.78, 0.35), 28)
        s_, ol = pop(t, HIT['local'] - 0.6, 0.5)
        label(cv, '张忠谋 · 2023 · 麻省理工学院', W / 2, 1080, 28, GREY, ol * o2, 'sans_bold')
        big(cv, '“学习是本地的。”', W / 2, 1170, 66, a=ol * o2, grad=GOLDG, glow=0.5)
        label(cv, 'Learning is local.', W / 2, 1240, 26, GOLD, ol * o2 * 0.85, 'corm_med')
        source(cv, '台积电 2023-07 法说会；MIT News（2023-10）', o2, y=1300)
        cred(cv, [k_az], o2, y=1345)
    o3 = a * fi(x6)
    if o3 > 0.003:
        label(cv, '反过来：经验要是只在几个人身上', W / 2, 340, 38, CN, o3, 'sans_black')
        osk = ease(lin(t, WT('b6', '肖克利') - 0.3, WT('b6', '肖克利') + 0.3)) * o3
        sold = ease(lin(t, HIT['sold60'] - 0.4, HIT['sold60'] + 0.3))
        ksh = pick('shockley', 'shockley_bldg')
        if ksh: pic(cv, ksh, 90, 420, 470, 680, osk * (1 - 0.6 * sold), 1.0, edge=GREY, sat=0.5, gain=0.8)
        else: card(cv, 90, 420, 470, 680, (0.10, 0.10, 0.12), 0.92 * osk * (1 - 0.6 * sold), GREY, r=12)
        label(cv, '肖克利半导体', 280, 720, 32, WHITE, osk * (1 - 0.5 * sold), 'sans_black')
        label(cv, '1956', 280, 770, 28, GREY, osk, 'oswald')
        oe = ease(lin(t, HIT['eight'] - 0.5, HIT['eight'] + 0.2)) * o3
        kmove = ease(lin(t, HIT['eight'] - 0.3, HIT['fairchild'] + 0.3))
        L = layer()
        for i in range(8):
            x = 280 + (800 - 280) * kmove + (i % 4 - 1.5) * 44; y = 560 + (i // 4 - 0.5) * 50
            circle(L, (x, y), 15, fill=True)
        fill(cv, L, GOLD_HI, oe)
        label(cv, '八位年轻科学家 · 1957', 540, 395, 28, GOLD, oe, 'sans_bold')
        of = ease(lin(t, HIT['fairchild'] - 0.4, HIT['fairchild'] + 0.3)) * o3
        kfc = pick('fairchild')
        if kfc: pic(cv, kfc, 610, 420, 990, 680, of, 1.0, edge=GOLD, sat=0.6, gain=0.85)
        else: card(cv, 610, 420, 990, 680, mix(GOLD, INK, 0.85), 0.92 * of, GOLD, r=12, glow=0.5)
        label(cv, '仙童半导体', 800, 720, 34, GOLD, of, 'sans_black')
        label(cv, '1957', 800, 770, 28, GREY, of, 'oswald')
        os6 = ease(lin(t, HIT['sold60'] - 0.4, HIT['sold60'] + 0.3)) * o3
        chip(cv, '1960 · 亏本卖掉', 280, 840, os6, RED, 28)
        for i, (n, yr) in enumerate((('英特尔', '1968'), ('AMD', '1969'))):
            oo = ease(lin(t, HIT['intel_amd'] - 0.8 + i * 0.3, HIT['intel_amd'] - 0.3 + i * 0.3)) * o3; x = 680 + i * 240
            L = layer(); line(L, (800, 800), (x, 880), 3); stroke_layer(cv, L, GOLD, 0.7 * oo)
            chip(cv, '%s %s' % (n, yr), x, 920, oo, GOLD, 28)
        s_, okb = pop(t, HIT['bucket'] - 0.5, 0.5)
        label(cv, '人一走，水就被拎走了一大桶', W / 2, 1080, 40, GOLD_HI, okb * o3, 'sans_black')
        ot = ease(lin(t, WT('b7', '真正带不走') - 0.3, WT('b7', '真正带不走') + 0.2)) * o3
        label(cv, '真正带不走的：散在整个组织、整条供应链里的经验', W / 2, 1180, 30, WHITE, ot, 'sans_bold')
        source(cv, '计算机历史博物馆、PBS、大英百科', o3, y=1300)
        cred(cv, [k for k in (ksh, kfc) if k], o3, y=1345)


# ── 04 · 第三关：对手追不上 ──
def sc_gate3(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.8, T('c4') - 0.3)); x5 = ease(lin(t, T('c5') - 0.8, T('c5') - 0.3))
    o1 = a * fo(x4)
    if o1 > 0.003:
        oc = ease(lin(t, T('c2') - 0.3, T('c2') + 0.4)) * o1
        kcf = pick('cfm56', 'cfm56_museum')
        xs = ease(lin(t, HIT['forty'] - 1.2, HIT['forty'] - 0.4)) if vid('engine_test') else 1.0
        if xs < 0.999:   # 试车台实拍（示意）→ CFM56 照片
            vpanel(cv, CLIPS['engine_test'], t, T('c2') - 20, 90, 330, 990, 700, oc * (1 - xs), 1.0, 1.05, 25, edge=GOLD, sat=0.8, gain=0.95)
            label(cv, '示意：喷气发动机试车', 120, 370, 24, WHITE, oc * (1 - xs), 'sans_bold', anchor='l')
        if xs > 0.001: pic(cv, kcf, 90, 330, 990, 700, oc * xs, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        if xs < 0.5: kcf = 'v_engine_test'
        label(cv, 'CFM56 · 航空史上卖得最多的客机发动机', W / 2, 750, 32, WHITE, oc, 'sans_black')
        label(cv, '通用电气 × 赛峰（当年的斯奈克玛）', W / 2, 800, 26, GREY, oc, 'sans_med')
        X0, X1, Y = 110, 970, 960; YR = (1974, 2026)
        L = layer(); line(L, (X0, Y), (X1, Y), 3); stroke_layer(cv, L, GREY, 0.6 * oc)
        for yy, hk in ((1974, 'cfm74'), (1979, 'twoweeks'), (1982, 'cfm82'), (2026, 'forty')):
            oo = ease(lin(t, HIT[hk] - 0.4, HIT[hk] + 0.2)) * oc; x = yr_x(yy, *YR, X0, X1)
            L = layer(); circle(L, (x, Y), 10, fill=True); fill(cv, L, WHITE, oo)
            if yy in (1974, 2026): label(cv, str(yy), x, Y + 40, 26, GREY, oo, 'oswald')
        kr = ease(lin(t, HIT['noorder'] - 0.6, HIT['noorder'] + 0.6))
        L = layer(); rect(L, yr_x(1974, *YR, X0, X1), Y - 14, yr_x(1974, *YR, X0, X1) + (yr_x(1979.2, *YR, X0, X1) - yr_x(1974, *YR, X0, X1)) * kr, Y + 14, r=6)
        fill(cv, L, RED, 0.9 * oc)
        label(cv, '五年多 · 一张订单都没有', 130, 900, 28, RED, oc * kr, 'sans_bold', anchor='l')
        ow = ease(lin(t, HIT['twoweeks'] - 0.4, HIT['twoweeks'] + 0.2)) * oc
        label(cv, '1979 · 离散伙只差两个星期', 130, 1040, 28, (0.98, 0.78, 0.35), ow, 'sans_bold', anchor='l')
        o82 = ease(lin(t, HIT['cfm82'] - 0.4, HIT['cfm82'] + 0.2)) * oc
        label(cv, '1982 · 第一次载客飞行', 130, 1090, 28, TEAL, o82, 'sans_bold', anchor='l')
        kg = ease(lin(t, HIT['cfm82'], HIT['forty'] + 0.8))
        L = layer(); rect(L, yr_x(1982, *YR, X0, X1), Y - 14, yr_x(1982, *YR, X0, X1) + (X1 - yr_x(1982, *YR, X0, X1)) * kg, Y + 14, r=6); fill(cv, L, GOLD, 0.9 * oc)
        s_, of = pop(t, HIT['forty'] - 0.4, 0.5)
        label(cv, '+ 接班的 LEAP：四十多年的飞行经验', 950, 900, 28, GOLD, of * oc, 'sans_bold', anchor='r')
        ok_ = ease(lin(t, WT('c3', '后来者') - 0.3, WT('c3', '后来者') + 0.2)) * oc
        label(cv, '后来者再有钱，也很难把这些年头压缩掉', W / 2, 1190, 34, GOLD_HI, ok_, 'sans_black')
        source(cv, '通用电气 2012 年新闻稿；CFM 官网；赛峰', oc, y=1300)
        cred(cv, [kcf], oc, y=1345)
    o2 = a * fi(x4) * fo(x5)
    if o2 > 0.003:
        kmr = pick('mrj', 'mrj_hangar')
        pic(cv, kmr, 90, 330, 990, 700, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        label(cv, '三菱重工 · 支线客机 · 2008 年开始研制', W / 2, 750, 32, WHITE, o2, 'sans_black')
        ks = ease(lin(t, HIT['six'] - 1.6, HIT['six'] + 0.2))
        label(cv, '首架交付', 110, 840, 28, GREY, o2 * ks, 'sans_bold', anchor='l')
        for i in range(6):
            oo = ease(lin(t, HIT['six'] - 1.6 + i * 0.25, HIT['six'] - 1.4 + i * 0.25)) * o2
            x = 280 + i * 100
            L = layer(); rect(L, x - 40, 810, x + 40, 870, fill=False, w=3, r=8); stroke_layer(cv, L, GREY, oo)
            L = layer(); line(L, (x - 26, 816), (x + 26, 864), 4); line(L, (x + 26, 816), (x - 26, 864), 4); stroke_layer(cv, L, RED, oo, glow=0.4)
        label(cv, '推迟 ×6', 990, 840, 30, RED, o2 * ease(lin(t, HIT['six'] - 0.3, HIT['six'])), 'sans_black', anchor='r')
        s_, otr = pop(t, HIT['trillion'] - 0.5, 0.5)
        stat(cv, W / 2, 990, '≈1', '万亿日元', otr * o2, col=RED, size=110, usize=50, grad=REDG)
        label(cv, '2023 年宣布放弃 · 日本媒体估计的累计投入', W / 2, 1080, 28, WHITE, otr * o2, 'sans_bold')
        ol = ease(lin(t, HIT['lesson'] - 1.0, HIT['lesson'] - 0.3)) * o2
        card(cv, 90, 1130, 990, 1260, (0.08, 0.08, 0.10), 0.92 * ol, GOLD, glow=0.3)
        label(cv, '三菱总结的第一条教训', 130, 1165, 24, GOLD, ol, 'sans_bold', anchor='l')
        label(cv, '对复杂的适航取证流程理解不足', 130, 1220, 34, WHITE, ol, 'sans_black', anchor='l')
        source(cv, '三菱重工说明会（2023-02-07）；约 1 万亿日元为日本媒体估计', o2, y=1300)
        cred(cv, [kmr], o2, y=1345)
    o3 = a * fi(x5)
    if o3 > 0.003:
        label(cv, '反面：领先者停下了脚步', W / 2, 340, 40, CN, o3, 'sans_black')
        X0, X1, Y0, Y1 = 150, 960, 440, 900; YR = (2014, 2020.5)
        L = layer(); arrow(L, (X0, Y1), (X1 + 20, Y1), 3, 14); stroke_layer(cv, L, GREY, 0.8 * o3)
        for yy in range(2014, 2021): label(cv, str(yy), yr_x(yy, *YR, X0, X1), Y1 + 34, 24, GREY, o3, 'oswald')
        label(cv, '工艺越先进 ↑', X0, Y0 - 30, 26, GREY, o3, 'sans_med', anchor='l')
        lev = lambda g: Y1 - 60 - (Y1 - Y0 - 80) * g
        intel = [(2014, 0.25), (2019, 0.25), (2019, 0.62), (2020.5, 0.62)]
        tsmc = [(2015, 0.12), (2017, 0.42), (2018.3, 0.62), (2020.3, 0.88)]
        ki = ease(lin(t, T('c5') - 0.2, HIT['intel10'] + 1.6)); kt = ease(lin(t, WT('c5', '台积电') - 0.4, HIT['tsmc7'] + 0.8))
        series(cv, [(yr_x(y, *YR, X0, X1), lev(g)) for y, g in intel], ki, KR, o3, w=7)
        series(cv, [(yr_x(y, *YR, X0, X1), lev(g)) for y, g in tsmc], kt, TS, o3, w=7)
        label(cv, '英特尔', 170, lev(0.25) - 40, 30, KR, o3 * ki, 'sans_black', anchor='l')
        label(cv, '10 纳米：计划 2016 → 实际 2019', yr_x(2017.8, *YR, X0, X1), lev(0.25) + 44, 26, KR, o3 * ease(lin(t, HIT['intel10'] - 0.4, HIT['intel10'] + 0.2)), 'sans_bold')
        label(cv, '台积电 7 纳米 · 2018', yr_x(2018.3, *YR, X0, X1) - 20, lev(0.62) - 50, 28, TS, o3 * ease(lin(t, HIT['tsmc7'] - 0.4, HIT['tsmc7'] + 0.2)), 'sans_black', anchor='r')
        oc6 = ease(lin(t, T('c6') - 0.3, T('c6') + 0.3)) * o3
        label(cv, '台积电自己，当年也是追赶者', W / 2, 1000, 34, WHITE, oc6, 'sans_bold')
        s_, ocu = pop(t, HIT['catchup'] - 0.5, 0.5)
        big(cv, '领先者一停，追赶者就追上来', W / 2, 1100, 52, a=ocu * o3, grad=GOLDG, glow=0.5)
        ow = ease(lin(t, WT('c6', '时间壁垒') - 0.3, WT('c6', '时间壁垒') + 0.2)) * o3
        label(cv, '时间壁垒要守住，领先的人要一直往前走', W / 2, 1200, 32, GOLD_HI, ow, 'sans_bold')
        source(cv, '英特尔 2018-04 财报会；台积电年报；两条线为示意', o3, y=1300)


# ── 05 · 中国考题 ──
def sc_china(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    x5 = ease(lin(t, T('g5') - 0.8, T('g5') - 0.3))
    label(cv, '带着三关，看两家中国公司', W / 2, 270, 30, GREY, a, 'sans_bold')
    o1 = a * fo(x5)
    if o1 > 0.003:
        oc = ease(lin(t, HIT['catl'] - 0.4, HIT['catl'] + 0.3)) * o1
        big(cv, '宁德时代', W / 2, 360, 66, a=oc, grad=GOLDG, glow=0.4)
        X0, X1, Y0, Y1 = 150, 950, 450, 690
        ob = ease(lin(t, WT('g2', '锂电池') - 0.3, WT('g2', '锂电池') + 0.3)) * o1
        L = layer(); arrow(L, (X0, Y1), (X1 + 20, Y1), 3, 14); stroke_layer(cv, L, GREY, 0.8 * ob)
        label(cv, '2010', X0, Y1 + 34, 24, GREY, ob, 'oswald'); label(cv, '2025', X1, Y1 + 34, 24, GREY, ob, 'oswald')
        label(cv, '全球锂电池包均价（美元/千瓦时，不变价）', X0, Y0 - 30, 24, GREY, ob, 'sans_med', anchor='l')
        P = [(2010, 1474), (2012, 940), (2014, 690), (2016, 420), (2018, 240), (2020, 180), (2022, 175), (2024, 117), (2025, 108)]
        pts = [(yr_x(y, 2010, 2025, X0, X1), Y1 - (Y1 - Y0) * v / 1500) for y, v in P]
        series(cv, pts, ease(lin(t, WT('g2', '据彭博') - 0.2, HIT['b93'] + 0.3)), WATER, ob)
        label(cv, '1,474', X0 - 12, Y0 + 14, 26, WATER, ob, 'oswald', anchor='r')
        s_, o93 = pop(t, HIT['b93'] - 0.4, 0.5)
        label(cv, '108', X1, Y1 - 50, 28, WATER, o93 * o1, 'oswald', anchor='r')
        chip(cv, '−93%', 760, 530, o93 * o1, WATER, 40)
        for i, (k_, v, hk) in enumerate((('毛利率', ('26', '%'), 'catl_gm'), ('净利润', ('722', '亿元'), 'catl_gm'), ('全球装车份额', ('39.2', '%'), 'forty_pct'))):
            s_, o = pop(t, HIT[hk] - 0.4 + (0.6 if i == 1 else 0), 0.5)
            kv(cv, k_, v, 830, o * o1, col=GOLD, vsize=56, x=200 + i * 340)
        rows = (('经验真值钱', '✓', '从利润看，做到了', WT('g3', '第一关')),
                ('经验带不走', '?', '产线设备大多买得到', HIT['catl_q']),
                ('对手追不上', '?', '固态等新路线可能重新起跑', WT('g4', '第三关')))
        scorecard(cv, t, 70, 900, rows, o1 * ease(lin(t, WT('g3', '第一关') - 0.4, WT('g3', '第一关'))), w=940, mx=330)
        source(cv, '彭博新能源财经（2025-12）；宁德时代 2025 年年报；SNE Research（2026-02）', o1, y=1300)
    o2 = a * fi(x5)
    if o2 > 0.003:
        big(cv, '泸州老窖', W / 2, 360, 66, a=o2, grad=GOLDG, glow=0.4)
        kj = pick('jiao', 'jiao2', 'jiao3')
        if kj: pic(cv, kj, 90, 410, 990, 680, o2, 1.0, edge=GOLD, sat=0.8, gain=0.85)
        oy = ease(lin(t, HIT['y450'] - 0.6, HIT['y450'] + 0.3)) * o2
        yy0 = 740 if kj else 520
        X0, X1 = 130, 950
        L = layer(); line(L, (X0, yy0), (X0 + (X1 - X0) * oy, yy0), 6); stroke_layer(cv, L, GOLD, o2, glow=0.6)
        label(cv, '1573', X0, yy0 + 40, 28, GOLD, o2, 'oswald'); label(cv, '今天', X1, yy0 + 40, 28, GOLD, oy, 'sans_bold')
        label(cv, '一口窖池连续用了 450 多年（据公司介绍）', W / 2, yy0 - 36, 28, WHITE, oy, 'sans_bold')
        o96 = ease(lin(t, WT('g5', '一九九六年') - 0.3, WT('g5', '一九九六年') + 0.2)) * o2
        chip(cv, '1996 · 全国重点文物保护单位', W / 2, yy0 + 105, o96, GOLD, 28)
        rows = (('经验真值钱', '✓', '毛利率 86.6%（也有品牌的功劳）', HIT['jgm']),
                ('经验带不走', '✓', '窖池搬不走', WT('g6', '窖池也搬不走')),
                ('对手追不上', '✓', '再有钱，也造不出四百多年的老窖', HIT['cant_buy']))
        so = ease(lin(t, HIT['cant_buy'] - 0.5, HIT['cant_buy'])) * o2 * (1 - ease(lin(t, T('g7') - 0.6, T('g7') - 0.1)))
        scorecard(cv, t, 70, yy0 + 150, rows, so, w=940, mx=310)
        og = ease(lin(t, T('g7') - 0.3, T('g7') + 0.2)) * o2
        if og > 0.003:
            label(cv, '可同一年，白酒行业调整', W / 2, yy0 + 170, 32, WHITE, og, 'sans_bold')
            kd = ease(lin(t, HIT['jdown'] - 1.0, HIT['jdown'] + 0.2))
            for i, (yr, v, col) in enumerate(((2024, 311.96, GREY), (2025, 257.31, RED))):
                y = yy0 + 240 + i * 66; oo = og * (1 if i == 0 else kd)
                label(cv, str(yr), 100, y, 30, GREY, oo, 'oswald', anchor='l')
                bar(cv, 220, y, 820, v / 330, col, oo, 34)
                label(cv, '%.0f 亿' % v, 990, y, 30, col, oo, 'sans_black', anchor='r')
            label(cv, '收入 −17.5%', W / 2, yy0 + 370, 32, RED, og * kd, 'sans_black')
            s_, od = pop(t, HIT['demand'] - 0.6, 0.5)
            big(cv, '挡得住对手，挡不住需求的变化', W / 2, 1235, 44, a=od * o2, grad=GOLDG, glow=0.4)
        source(cv, '泸州老窖 2025 年年报（2026-04-28）；国务院第四批全国重点文物保护单位（1996）', o2, y=1300)
        if kj: cred(cv, [kj], o2, y=1345)


# ── 06 · 时间壁垒也会失效 ──
def sc_fade(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x4 = ease(lin(t, T('f4') - 0.8, T('f4') - 0.3))
    big(cv, '时间壁垒也会失效', W / 2, 300, 56, a=a * fo(x4), color=WHITE, glow=0.2)
    o1 = a * fo(x4)
    if o1 > 0.003:
        s_, of = pop(t, HIT['fail1'] - 0.4, 0.5)
        chip(cv, '① 路换了', W / 2, 400, of * o1, RED, 36)
        ok = ease(lin(t, WT('f2', '到了电动车') - 0.4, WT('f2', '到了电动车') + 1.2))
        tub(cv, 290, 610, 360, 170, 0.85, of * o1, t, name='燃油车的经验', edge=GREY, col=mix(WATER, GREY, 0.5))
        tub(cv, 790, 610, 360, 170, 0.05 + 0.10 * ok, of * o1 * ok, t, name='电动车：很多要重新攒', edge=WHITE)
        for i, n in enumerate(('电池', '电机', '软件')):
            chip(cv, n, 680 + i * 110, 470, ease(lin(t, WT('f2', n) - 0.3, WT('f2', n) + 0.2)) * o1, WATER, 26)
        o3 = ease(lin(t, T('f3') - 0.3, T('f3') + 0.3)) * o1
        s_, on = pop(t, HIT['nev'] - 0.5, 0.5)
        label(cv, '2025 年中国乘用车零售：新能源占 53.9%', W / 2, 860, 32, WHITE, on * o3, 'sans_black')
        label(cv, '12 月 · 卖的车里新能源车的占比', W / 2, 940, 26, GREY, o3 * ease(lin(t, WT('f3', '到十二月') - 0.3, WT('f3', '到十二月'))), 'sans_bold')
        for i, (n, v, col, ts) in enumerate((('自主品牌', 80.9, TEAL, WT('f3', '自主品牌')), ('主流合资品牌', 8.2, RED, HIT['jv']))):
            oo = ease(lin(t, ts - 0.4, ts + 0.2)) * o3; kb = ease(lin(t, ts - 0.3, ts + 0.8)); y = 1020 + i * 90
            label(cv, n, 90, y, 32, col, oo, 'sans_black', anchor='l')
            bar(cv, 330, y, 860, v / 100 * kb, col, oo, 40)
            label(cv, '%.1f%%' % v, 990, y, 32, col, oo * kb, 'oswald', anchor='r')
        source(cv, '乘联分会（2026-01-09）：零售渗透率', o3, y=1300)
    o2 = a * fi(x4)
    if o2 > 0.003:
        s_, of = pop(t, HIT['fail2'] - 0.4, 0.5)
        chip(cv, '② 经验断了', W / 2, 300, of * o2, RED, 36)
        kvg = media(cv, t, T('f4') - 0.6, 'vogtle_tl', ('vogtle', 'vogtle2'), 90, 370, 990, 690, o2, sat=0.8, gain=0.85)
        label(cv, '美国佐治亚州 · 沃格特勒核电站 3、4 号机组', W / 2, 735, 30, WHITE, o2, 'sans_black')
        label(cv, '美国三十多年来第一次从头建成新核电机组', W / 2, 785, 26, GREY, o2, 'sans_med')
        kc = ease(lin(t, HIT['vog'] - 1.6, HIT['vog'] + 0.2))
        for i, (n, v, col, oo) in enumerate((('原计划造价', 140, GREY, o2), ('实际', 350, RED, o2 * ease(lin(t, HIT['vog'] - 1.6, HIT['vog'] - 1.2))))):
            y = 870 + i * 80
            label(cv, n, 90, y, 30, col, oo, 'sans_black', anchor='l')
            bar(cv, 290, y, 800, v / 360 * (1 if i == 0 else kc), col, oo, 36)
            label(cv, '%d 亿美元' % v if i == 0 else '≈%d 亿美元' % round(140 + 210 * kc), 990, y, 28, col, oo, 'sans_black', anchor='r')
        o7 = ease(lin(t, WT('f4', '大约七年') - 0.3, WT('f4', '大约七年') + 0.2)) * o2
        chip(cv, '比原计划晚了大约七年', W / 2, 1050, o7, (0.98, 0.78, 0.35), 30)
        ol = ease(lin(t, T('f5') - 0.3, T('f5') + 0.3)) * o2
        label(cv, '原因之一：很多环节的人，都是第一次做', W / 2, 1130, 30, WHITE, ol, 'sans_bold')
        s_, olk = pop(t, HIT['leak'] - 0.6, 0.5)
        label(cv, '浴缸不注水，水会一点一点漏光', W / 2, 1210, 38, GOLD_HI, olk * o2, 'sans_black')
        source(cv, '美联社、AJC、哥伦比亚大学能源政策中心；造价含融资成本', o2, y=1300)
        if kvg: cred(cv, [kvg], o2, y=1345)


# ── 07 · 验证清单 ──
CHECKS = (('经验真值钱', '良率和成本，随累计产量一直在改善吗？比对手好多少？客户愿不愿意为此付钱？', GOLD),
          ('经验带不走', '经验在设备里、在几个人身上，还是在整个组织里？核心人才走了会怎样？', (0.55, 0.78, 0.98)),
          ('对手追不上', '对手追了多少年？差距在缩小还是拉大？领先的人还在往前走吗？', TEAL),
          ('风险', '路会不会换？经验有没有断？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '时间壁垒验证清单', W / 2, 300, 68, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 25), 190, y + 22, 25, o, 'sans_med', WHITE, 1.3)


# ── 08 · 答案 ──
FINAL_LINE = '三关都过，时间才是护城河'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '有些东西，为什么花钱也买不来？', W / 2, 400, 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    o1 = ease(lin(t, WT('z1', '因为') - 0.3, WT('z1', '因为') + 0.2))
    big(cv, '经验只能一件一件做出来', W / 2, 530, 60, a=o1, color=WHITE, glow=0.2)
    big(cv, '钱买不来时间', W / 2, 640, 62, a=ease(lin(t, HIT['answer'] - 0.5, HIT['answer'])), grad=GOLDG, glow=0.4)
    o2 = ease(lin(t, T('z2') - 0.3, T('z2') + 0.2))
    label(cv, '历史悠久，只是做得久', W / 2, 760, 38, (0.75, 0.76, 0.80), o2, 'sans_bold')
    for i, (n, _) in enumerate(GATES):
        key = ('经验真值钱', '带不走', '对手追不上')[i]
        oo = ease(lin(t, WT('z2', key) - 0.3, WT('z2', key) + 0.2))
        chip(cv, n, 200 + i * 340, 870, oo, GCOL[i], 34)
    big(cv, FINAL_LINE, W / 2, 1010, 64, a=ease(lin(t, WT('z2', '三关都过') - 0.3, WT('z2', '三关都过') + 0.2)), grad=GOLDG, glow=0.7)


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


CLIP_OFF = {'battery': 0.0, 'liberty_rivet': 26.0, 'vogtle_tl': 20.0}   # 每段视频从第几秒开始用（看过素材后定）


def media(cv, t, t0, vkey, pkeys, x0, y0, x1, y1, a, edge=GOLD, dur=8.0, off=None, **g):
    """有视频片段就放视频，否则放照片；返回实际用到的署名键"""
    if vkey and vid(vkey):
        vpanel(cv, CLIPS[vkey], t, t0 - (CLIP_OFF.get(vkey, 0.0) if off is None else off), x0, y0, x1, y1, a, 1.0, 1.06, dur, edge=edge, **g); return 'v_' + vkey
    k = pick(*pkeys)
    if k: pic(cv, k, x0, y0, x1, y1, a, 1.0, edge=edge, **g)
    return k


SC = [  # (start, end, fn)
    (0.0, T('o4') - 0.3, sc_race_lcd), (T('o4') - 0.3, T('o6') - 0.3, sc_race_chip), (T('o6') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p4') - 0.3, sc_curve), (T('p4') - 0.3, T('p6') - 0.3, sc_tub),
    (T('p6') - 0.3, T('a1') - 0.3, sc_formula), (T('a1') - 0.3, T('b1') - 0.3, sc_gate1), (T('b1') - 0.3, T('c1') - 0.3, sc_gate2),
    (T('c1') - 0.3, T('g1') - 0.3, sc_gate3), (T('g1') - 0.3, T('f1') - 0.3, sc_china), (T('f1') - 0.3, T('k1') - 0.3, sc_fade),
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
