"""《守住所有人的必经之路｜渠道与关键节点》全部分镜（1080×1920 · 30fps）。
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





# ═══════════════════════════ 通用部件（沿用第 09 期）═══════════════════════════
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

def car(cv, x, y, a, col=(0.62, 0.70, 0.82), s=1.0):
    if a <= 0.003: return
    L = layer(); rect(L, x - 34 * s, y - 26 * s, x + 34 * s, y - 6 * s, r=8); fill(cv, L, col, 0.92 * a)
    L = layer(); rect(L, x - 20 * s, y - 40 * s, x + 18 * s, y - 24 * s, r=6); fill(cv, L, mix(col, WHITE, 0.25), 0.9 * a)
    for dx in (-20, 20):
        L = layer(); circle(L, (x + dx * s, y - 4 * s), 8 * s, fill=True); fill(cv, L, (0.12, 0.12, 0.14), a)



# ═══════════════════════════ 第 10 期 · 渠道与关键节点 · 竖版分镜 ═══════════════════════════
# 画面母题：航道与咽喉——一张路网，卖家在一头、买家在另一头，路汇到一个“咽喉”上；能绕开的地方画一条“绕路”的弧线，
# 两根柱子对比“过路费”和“绕路的代价”；第二问用沙漏（两头宽、中间窄）。不用城墙、护城河，也不用第 09 期的收费闸口。

DEAL = (0.98, 0.56, 0.30)           # 汽车经销商
SKY = (0.55, 0.78, 0.98)            # App Store
SEA = (0.40, 0.74, 0.92)            # 运河 / 航线
AMBER = (0.98, 0.78, 0.35)
QS = (('绕得过去吗？', '两头不经过你，能不能直接见面'), ('谁离不开谁？', '两头有多分散'), ('收得有没有分寸？', '离绕路的代价还有多远'))
QCOL = (GOLD, SKY, TEAL)


def q_nav(cv, active, a, y=250, done=()):
    """三个问题的固定导航条（02–04 段顶部）"""
    for i, (n, _) in enumerate(QS):
        x = 200 + i * 340; on = i == active; ok = i in done; c = QCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 162, y - 32, x + 162, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n.rstrip('？')), x, y, 27 if on else 23, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def node(cv, x, y, r, col, a, fill_=0.9, glow=0.6):
    if a <= 0.003: return
    L = layer(); circle(L, (x, y), r, fill=True); fill(cv, L, mix(col, INK, 0.55), fill_ * a)
    L = layer(); circle(L, (x, y), r, 3); stroke_layer(cv, L, col, a, glow=glow)


def plen(pts):
    d = [0.0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return d


def ppos(pts, f):
    """折线上按长度比例 f 的位置"""
    d = plen(pts); L_ = d[-1] * clamp(f)
    for i in range(len(pts) - 1):
        if d[i + 1] >= L_:
            k = (L_ - d[i]) / max(1e-6, d[i + 1] - d[i])
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
    return pts[-1]


def path(cv, pts, col, a, k=1.0, w=4, glow=0.5, dash=0):
    """按比例 k 画出折线；dash > 0 时画虚线"""
    if a <= 0.003 or k <= 0.002: return
    d = plen(pts); end = d[-1] * clamp(k); L = layer()
    if dash:
        s = 0.0
        while s < end:
            p0, p1 = ppos(pts, s / d[-1]), ppos(pts, min(end, s + dash) / d[-1]); line(L, p0, p1, w); s += dash * 2
    else:
        acc = [pts[0]]
        for i in range(1, len(pts)):
            if d[i] <= end: acc.append(pts[i])
            else: acc.append(ppos(pts, end / d[-1])); break
        poly(L, acc, w)
    stroke_layer(cv, L, col, a, glow=glow)


def flow(cv, pts, t, col, a, n=5, speed=0.18, r=7):
    """沿路流动的小点（货、船、钱）"""
    if a <= 0.003: return
    L = layer()
    for j in range(n):
        p = ppos(pts, (t * speed + j / n) % 1.0); circle(L, p, r, fill=True)
    fill(cv, L, col, 0.95 * a)


def bez(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in np.linspace(0, 1, n)]


def phone(cv, x, y, w, h, a, col=SKY, lit=1.0):
    """手机外框（不画任何商标）；返回屏幕区域"""
    if a <= 0.003: return (x, y, x, y)
    L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r=46); fill(cv, L, (0.07, 0.08, 0.10), 0.95 * a)
    L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=False, w=4, r=46); stroke_layer(cv, L, col, a, glow=0.4)
    L = layer(); rect(L, x - 40, y - h / 2 + 22, x + 40, y - h / 2 + 34, r=6); fill(cv, L, GREY, 0.6 * a)
    return (x - w / 2 + 26, y - h / 2 + 60, x + w / 2 - 26, y + h / 2 - 40)


APPCOL = ((0.98, 0.56, 0.30), (0.55, 0.78, 0.98), (0.40, 0.80, 0.72), (0.95, 0.76, 0.42), (0.85, 0.45, 0.65), (0.62, 0.70, 0.82))


def apps(cv, box, a, n=12, cols=3, lit=None):
    """屏幕里一格一格的应用图标（纯色圆角方块）"""
    x0, y0, x1, y1 = box; gw = (x1 - x0) / cols; s = gw * 0.62
    for i in range(n):
        cx = x0 + gw * (i % cols + 0.5); cy = y0 + gw * (i // cols + 0.5)
        if cy + s / 2 > y1: break
        o = a * (1.0 if lit is None else lit(i))
        if o <= 0.003: continue
        L = layer(); rect(L, cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2, r=s * 0.24); fill(cv, L, APPCOL[i % 6], 0.85 * o)


def tbars(cv, x, yb, h, toll, cost, a, lab=('过路费', '绕路的代价'), cols=(GOLD, GREY), w=150, gap=90, cap=True):
    """两根柱子：过路费 vs 绕路的代价（数值 0–1，乘高度 h）；cap 画出上限虚线"""
    if a <= 0.003: return
    for i, (v, c, n) in enumerate(((toll, cols[0], lab[0]), (cost, cols[1], lab[1]))):
        x0 = x - gap / 2 - w if i == 0 else x + gap / 2
        L = layer(); rect(L, x0, yb - h * v, x0 + w, yb, r=8); fill(cv, L, mix(c, INK, 0.35), 0.92 * a)
        L = layer(); rect(L, x0, yb - h * v, x0 + w, yb, fill=False, w=2, r=8); stroke_layer(cv, L, c, a, glow=0.3)
        label(cv, n, x0 + w / 2, yb + 40, 28, c, a, 'sans_black')
    if cap:
        yy = yb - h * cost; L = layer(); x0, x1 = x - gap / 2 - w - 30, x + gap / 2 + w + 30
        xx = x0
        while xx < x1: line(L, (xx, yy), (min(x1, xx + 16), yy), 3); xx += 30
        stroke_layer(cv, L, WHITE, 0.7 * a)


# ── 示意地图（亚洲 → 欧洲：经苏伊士运河 vs 绕好望角）。坐标是 0–1 的相对位置，画在 (x0, y0, w, h) 的框里 ──
EUROPE = [(0.04, 0.05), (0.36, 0.00), (0.46, 0.08), (0.42, 0.20), (0.26, 0.24), (0.10, 0.20)]
AFRICA = [(0.10, 0.33), (0.40, 0.29), (0.50, 0.33), (0.60, 0.50), (0.55, 0.70), (0.45, 0.90), (0.38, 0.96), (0.32, 0.84),
          (0.24, 0.62), (0.09, 0.48)]
ASIA = [(0.56, 0.16), (0.98, 0.06), (1.00, 0.55), (0.86, 0.62), (0.74, 0.46), (0.61, 0.34), (0.56, 0.27)]
SUEZ = (0.535, 0.285)
SHORT = [(0.96, 0.78), (0.74, 0.62), (0.635, 0.52), (0.585, 0.40), SUEZ, (0.44, 0.262), (0.20, 0.262), (0.04, 0.272)]
CAPE = [(0.96, 0.78), (0.72, 0.80), (0.54, 0.95), (0.40, 1.03), (0.24, 0.92), (0.06, 0.62), (0.02, 0.40), (0.04, 0.28)]
REDSEA = [(0.635, 0.52), (0.585, 0.40), SUEZ]


def mp(box, p): return (box[0] + box[2] * p[0], box[1] + box[3] * p[1])


def world(cv, box, a, k_short=1.0, k_cape=0.0, red=0.0, t=0.0, ships_short=0.0, ships_cape=0.0, labels=True):
    if a <= 0.003: return
    for poly_ in (EUROPE, AFRICA, ASIA):
        L = layer(); fpoly(L, [mp(box, p) for p in poly_]); fill(cv, L, (0.16, 0.17, 0.20), 0.95 * a)
        L = layer(); poly(L, [mp(box, p) for p in poly_], 2, closed=True); stroke_layer(cv, L, (0.36, 0.38, 0.44), 0.8 * a)
    sp = [mp(box, p) for p in SHORT]; cp = [mp(box, p) for p in CAPE]
    path(cv, cp, GREY, a, k_cape, 4, 0.2, dash=14)
    path(cv, sp, SEA, a, k_short, 5, 0.6)
    if red > 0.003: path(cv, [mp(box, p) for p in REDSEA], RED, a * red, 1.0, 9, 0.9)
    flow(cv, sp, t, WHITE, a * ships_short, 5, 0.06, 6)
    flow(cv, cp, t, WHITE, a * ships_cape, 6, 0.045, 6)
    node(cv, *mp(box, SUEZ), 12, SEA if red < 0.5 else RED, a)
    if labels:
        for s_, p, c in (('欧洲', (0.22, 0.10), GREY), ('非洲', (0.33, 0.62), GREY), ('亚洲', (0.84, 0.30), GREY)):
            label(cv, s_, *mp(box, p), 28, c, a, 'sans_bold')


def thumb(cv, keys, x0, y0, x1, y1, a, edge=None, **g):
    """卡片里的实景缩略图：按顺序取第一张已下载的；返回用到的署名键"""
    k = pick(*keys)
    if k and a > 0.003: pic(cv, k, x0, y0, x1, y1, a, 1.0, edge=edge, sat=0.85, gain=0.95, **g)
    return k


def reveal(t, lid, word, d=0.4, pre=0.3):
    ts = WT(lid, word); return ease(lin(t, ts - pre, ts - pre + d))


# ── 引子 · 汽车经销商 ──
def sc_dealer(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.6, T('o2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '都说', W / 2, 400, 40, GREY, o1, 'sans_bold')
        big(cv, '中间商赚差价', W / 2, 500, 84, a=o1, grad=GOLDG, glow=0.4)
        pts = [(170, 860), (540, 860), (910, 860)]
        for i, (n, c) in enumerate((('厂家', COLD), ('中间商', GOLD), ('顾客', WHITE))):
            o = o1 * ease(lin(t, 0.6 + 0.25 * i, 1.0 + 0.25 * i))
            node(cv, pts[i][0], pts[i][1], 46 if i == 1 else 36, c, o)
            label(cv, n, pts[i][0], 960, 32, c, o, 'sans_black')
        path(cv, [(216, 860), (494, 860)], GREY, o1, ease(lin(t, 1.2, 1.8)), 3, 0.2)
        path(cv, [(586, 860), (874, 860)], GREY, o1, ease(lin(t, 1.4, 2.0)), 3, 0.2)
        ob = reveal(t, 'o1', '日子很不好过')
        label(cv, '可这两年，有一大批中间商', W / 2, 1110, 38, WHITE, ob * o1, 'sans_black')
        label(cv, '日子很不好过', W / 2, 1180, 44, RED, ob * o1, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '汽车经销商', W / 2, 300, 46, WHITE, o2, 'sans_black')
    kk = media(cv, t, T('o2') - 0.3, vpick('dealer_v'), ('dealer', 'dealer2', 'lot'), 90, 350, 990, 760, o2, edge=DEAL, sat=0.85, gain=0.95)
    s_, oh = pop(t, HIT['dealer'] - 0.3, 0.5)
    chip(cv, '全国 32,432 家 4S 店（2025 年底）', W / 2, 820, oh * o2, DEAL, 30)
    # 2025 年经销商盈亏：一根分段的长条
    ks = ease(lin(t, HIT['loss'] - 0.8, HIT['loss'] + 0.4)) * o2
    if ks > 0.003:
        label(cv, '2025 年 · 经销商盈亏（协会调查）', W / 2, 905, 26, GREY, ks, 'sans_bold')
        X0, X1, y = 110, 970, 975; acc = X0
        for v, c, n in ((55.7, RED, '亏损 55.7%'), (20.8, GREY, '持平 20.8%'), (23.5, TEAL, '盈利 23.5%')):
            w_ = (X1 - X0) * v / 100 * ks
            L = layer(); rect(L, acc + 2, y - 30, acc + w_ - 2, y + 30, r=8); fill(cv, L, c, 0.9 * o2)
            if ks > 0.95: label(cv, n, acc + w_ / 2, y + 62, 26, c, o2, 'sans_black')
            acc += w_
    s_, on_ = pop(t, HIT['newcar'] - 0.4, 0.5)
    chip(cv, '新车业务：整体是亏的', W / 2, 1100, on_ * o2, RED, 30)
    s_, og = pop(t, HIT['gh'] - 0.3, 0.5)
    label(cv, '广汇汽车：曾有 695 家 4S 店', W / 2, 1180, 32, WHITE, og * o2, 'sans_black')
    label(cv, '2024 年 8 月从 A 股退市', W / 2, 1232, 32, RED, ease(lin(t, HIT['delist'] - 0.4, HIT['delist'])) * o2, 'sans_black')
    source(cv, '中国汽车流通协会《2025 年全国汽车经销商生存状况调查》；广汇汽车公告', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


# ── 引子 · App Store ──
def sc_app(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    label(cv, '另一个中间商，就在你的手机里', W / 2, 300, 40, WHITE, a, 'sans_black')
    xi = ease(lin(t, WT('o4', '基本只能经过') - 0.9, WT('o4', '基本只能经过') - 0.3))
    if not (vid('phone_v') or has('phone') or has('phone2')): xi = 1.0   # 没有手机实景就直接进图解
    oi = a * fo(xi)
    if oi > 0.003:
        kk = media(cv, t, T('o4') - 0.3, vpick('phone_v'), ('phone', 'phone2'), 90, 350, 990, 1180, oi, edge=SKY, sat=0.85, gain=0.95)
        cred(cv, [kk] if kk else [], oi, y=1362)
    a = a * fi(xi)
    if a <= 0.003: return
    box = phone(cv, 330, 800, 400, 760, a)
    lit = lambda i: ease(lin(t, T('o4') + 0.4 + 0.08 * i, T('o4') + 0.8 + 0.08 * i))
    apps(cv, box, a, 15, 3, lit)
    # 屏幕顶上一个窄口：所有应用都从这里进来
    og = reveal(t, 'o4', '基本只能经过') * a
    L = layer(); rect(L, 230, 395, 430, 445, r=12); fill(cv, L, mix(SKY, INK, 0.5), 0.95 * og)
    label(cv, 'App Store', 330, 420, 28, WHITE, og, 'sans_black')
    for j in range(5):
        p0 = (130 + j * 100, 340); ph = ((t * 0.5 + j * 0.2) % 1.0)
        pp = ppos([p0, (330, 400)], ph)
        L = layer(); rect(L, pp[0] - 10, pp[1] - 10, pp[0] + 10, pp[1] + 10, r=4); fill(cv, L, APPCOL[j], og * (1 - ph) * 0.9)
    label(cv, '中国大陆：装应用基本只能经过它', 330, 1220, 26, GREY, og, 'sans_bold')
    oc = reveal(t, 'o4', '要从中抽成') * a
    label(cv, '应用内买会员、买道具', 790, 560, 30, WHITE, oc, 'sans_bold')
    label(cv, '苹果抽成（标准）', 790, 610, 30, WHITE, oc, 'sans_bold')
    s_, o25 = pop(t, HIT['cut25'] - 0.3, 0.5)
    stat(cv, 790, 740, '25', '%', o25 * a, col=SKY, size=150, usize=70, grad=BLUEG)
    o30 = reveal(t, 'o4', '以前是百分之三十') * a
    label(cv, '2026 年 3 月以前：30%', 790, 870, 30, GREY, o30, 'sans_bold')
    strike(cv, 790, 870, 330, ease(lin(t, WT('o4', '以前是百分之三十') + 0.4, WT('o4', '以前是百分之三十') + 0.9)), o30, GREY)
    label(cv, '小企业等：12%（此前 15%）', 790, 930, 26, GREY, o30, 'sans_med')
    source(cv, 'Apple 开发者新闻（2026-03-13）：中国内地 App Store 佣金调整，3 月 15 日起', a, y=1300)


# ── 引子 · 对照 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    label(cv, '同样站在卖家和买家中间', W / 2, 300, 36, GREY, a, 'sans_bold')
    rows = (('汽车经销商', '卖出一辆新车，常常赚不到钱', DEAL, WT('o5', '一个卖出一辆新车'), ('dealer2', 'dealer', 'lot')),
            ('App Store', '自己不做这些应用，按标准分走四分之一', SKY, WT('o5', '一个自己不做'), ('phone', 'phone2')))
    for i, (n, d, col, ts, ks) in enumerate(rows):
        y0 = 380 + i * 330; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, 90, y0, 990, y0 + 260, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        thumb(cv, ks, 760, y0 + 20, 970, y0 + 240, o, edge=col)
        label(cv, n, 150, y0 + 80, 42, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, 150, y0 + 170, 28, col, o, 'sans_black', anchor='l')
    o7 = ease(lin(t, HIT['why'] - 0.9, HIT['why'] - 0.3))
    big(cv, '中间商的钱', W / 2, 1110, 56, a=o7, color=WHITE, glow=0.2)
    big(cv, '到底凭什么收？', W / 2, 1210, 72, a=o7, grad=GOLDG, glow=0.5)


# ── 片名 ──
def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.2)); c = (W / 2, CY + 150)
    # 两头各一群点，所有的路都汇到中间一个点上
    for side in (-1, 1):
        for j in range(7):
            p = (W / 2 + side * 420, CY - 60 + j * 70)
            node(cv, p[0], p[1], 10, GOLD if side < 0 else WHITE, 0.8 * k, glow=0.3)
            path(cv, [p, (c[0] + side * 30, c[1])], GOLD, 0.45 * k, ease(lin(u, 0.2 + 0.05 * j, 1.0 + 0.05 * j)), 2, 0.3)
    node(cv, c[0], c[1], 30, GOLD, k, glow=1.2)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '守住所有人的', W / 2, CY - 330, 92, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '必经之路', W / 2, CY - 200, 110, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '渠道与关键节点', W / 2, CY + 560, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'CHANNELS & CHOKEPOINTS', W / 2, CY + 645, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 10 期', W / 2, CY + 705, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 钱沿着路往回分 ──
CHAIN = [(150, 800), (410, 800), (670, 800), (930, 800)]


def sc_chain(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    x2 = ease(lin(t, T('p2') - 0.5, T('p2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '先看钱是怎么分的', W / 2, 330, 60, a=o1, grad=GOLDG, glow=0.4)
        names = ('做出来', '一道手', '又一道手', '交到你手里')
        TH = (('factory', 'factory2'), ('truck', 'truck2'), ('shelf', 'dealer2', 'dealer'), ('buyer',))
        for i, (p, n) in enumerate(zip(CHAIN, names)):
            o = o1 * ease(lin(t, HIT['chain'] - 0.8 + 0.2 * i, HIT['chain'] - 0.4 + 0.2 * i))
            thumb(cv, TH[i], p[0] - 100, 430, p[0] + 100, 560, o, edge=GREY)
            node(cv, p[0], p[1], 34, GOLD if 0 < i < 3 else (COLD if i == 0 else WHITE), o)
            label(cv, n, p[0], p[1] + 130, 28, GREY, o, 'sans_bold')
            if i: path(cv, [(CHAIN[i - 1][0] + 40, p[1]), (p[0] - 40, p[1])], GREY, o, 1.0, 3, 0.2)
        # 一枚钱从顾客出发往回走，每过一道手，被切走一块（上方的柱子长高）
        kb = lin(t, HIT['back'] - 0.3, HIT['back'] + 3.0)
        if kb > 0:
            pos = ppos([CHAIN[3], CHAIN[0]], kb); coin(cv, pos[0], pos[1] + 70, o1, GOLD, 20)
            for i in (2, 1, 0):
                got = ease(lin(kb, (3 - i) / 3 - 0.18, (3 - i) / 3 + 0.02))
                hh = 120 * got * (0.6 if i else 0.9)
                L = layer(); rect(L, CHAIN[i][0] - 26, 700 - hh * 0.8, CHAIN[i][0] + 26, 700, r=6); fill(cv, L, GOLD, 0.85 * o1 * (got > 0.01))
        ob = reveal(t, 'p1', '一段一段往回分') * o1
        label(cv, '你付的每一块钱，一段一段往回分', W / 2, 1050, 34, WHITE, ob, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '每一段能分多少，不看它经手多少钱', W / 2, 330, 34, WHITE, o2, 'sans_black')
    label(cv, '看别人绕开它有多难', W / 2, 390, 40, GOLD, o2 * reveal(t, 'p2', '看别人绕开它'), 'sans_black')
    # 一个节点：主路穿过它，上方一条弧形的“绕路”
    y = 640; L0 = (130, y); R0 = (950, y); c = (540, y)
    path(cv, [L0, (500, y)], GOLD, o2, 1.0, 5, 0.4); path(cv, [(580, y), R0], GOLD, o2, 1.0, 5, 0.4)
    node(cv, c[0], c[1], 38, GOLD, o2, glow=0.9)
    kd = ease(lin(t, WT('p2', '绕开它') - 0.2, WT('p2', '绕开它') + 0.8))
    arcp = bez((250, y - 10), (540, y - 330), (830, y - 10), 30)
    path(cv, arcp, GREY, o2, kd, 4, 0.2, dash=14)
    label(cv, '绕路', 250, y - 120, 30, GREY, o2 * kd, 'sans_black')
    flow(cv, [L0, c, R0], t, WHITE, o2, 4, 0.12, 7)
    kc = ease(lin(t, HIT['cap'] - 0.6, HIT['cap'] + 0.4))
    tbars(cv, W / 2, 1150, 300, 0.55 + 0.37 * kc, 0.92, o2 * reveal(t, 'p2', '能收多少过路费'), cap=kc > 0.3)
    s_, ocap = pop(t, HIT['detour'] - 0.3, 0.5)
    big(cv, '过路费的上限 = 绕路的代价', W / 2, 1255, 44, a=ocap * o2, grad=GOLDG, glow=0.4)


# ── 01 · 两条路：4S 店绕得开，App Store 绕不开 ──
def sc_twoways(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p3') - 0.3, T('p3') + 0.4))
    # 上半：车企 → 一排 4S 店 → 买车的人；车企另修一条直营的路，买车的人在几家店之间比价
    label(cv, '一辆车', 140, 330, 34, DEAL, a, 'sans_black', anchor='l')
    maker = (170, 560); buyer = (910, 560)
    node(cv, *maker, 36, COLD, a); label(cv, '车企', maker[0], 495, 28, COLD, a, 'sans_bold')
    node(cv, *buyer, 36, WHITE, a); label(cv, '买车的人', buyer[0], 495, 28, WHITE, a, 'sans_bold')
    for j in range(4):
        p = (540, 430 + j * 85); o = a * ease(lin(t, T('p3') + 0.2 * j, T('p3') + 0.4 + 0.2 * j))
        node(cv, p[0], p[1], 20, DEAL, o, glow=0.3)
        path(cv, [(maker[0] + 40, maker[1]), (p[0] - 26, p[1])], GREY, 0.7 * o, 1.0, 2, 0.1)
        path(cv, [(p[0] + 26, p[1]), (buyer[0] - 40, buyer[1])], GREY, 0.7 * o, 1.0, 2, 0.1)
    label(cv, '4S 店', 660, 380, 26, DEAL, a, 'sans_bold')
    kd = ease(lin(t, HIT['direct'] - 0.4, HIT['direct'] + 0.8))
    path(cv, bez((maker[0], maker[1] + 40), (540, 830), (buyer[0], buyer[1] + 40), 30), TEAL, a, kd, 4, 0.5)
    label(cv, '直营店 · 网上卖', 540, 760, 26, TEAL, a * kd, 'sans_bold')
    kq = reveal(t, 'p3', '比完附近每一家店') * a
    if kq > 0.003:
        for j in range(4):
            ph = (t * 0.8 + j * 0.25) % 1.0
            L = layer(); line(L, (buyer[0] - 40, buyer[1] - 6 + j * 4), (buyer[0] - 40 - 60 * ph, buyer[1] - 40 + j * 26), 2); stroke_layer(cv, L, WHITE, kq * (1 - ph))
        label(cv, '哪家便宜去哪家', buyer[0], 445, 24, WHITE, kq, 'sans_bold')
    s_, oe = pop(t, HIT['easy'] - 0.4, 0.5)
    chip(cv, '绕开任何一家店，都不难', W / 2, 870, oe * a, DEAL, 32)
    # 下半：手机里只有一个口子
    ob = ease(lin(t, T('p4') - 0.3, T('p4') + 0.3)) * a
    if ob <= 0.003: return
    box = phone(cv, 250, 1100, 220, 340, ob, SKY)
    apps(cv, box, ob, 9, 3)
    L = layer(); rect(L, 190, 878, 310, 918, r=10); fill(cv, L, mix(SKY, INK, 0.5), 0.95 * ob)
    label(cv, 'App Store', 250, 898, 22, WHITE, ob, 'sans_black')
    s_, oo = pop(t, HIT['only'] - 0.4, 0.5)
    label(cv, '在中国大陆', 690, 990, 28, GREY, oo * ob, 'sans_bold')
    label(cv, '只有这一条路', 690, 1050, 44, SKY, oo * ob, 'sans_black')
    s_, ow = pop(t, HIT['built'] - 0.4, 0.5)
    label(cv, '路是苹果自己修的：', 690, 1140, 30, WHITE, ow * ob, 'sans_bold')
    label(cv, '手机是它的，系统也是它的', 690, 1190, 30, WHITE, ow * ob, 'sans_bold')


# ── 01 · 渠道广 vs 必经之路；波特；三个问题 ──
def net_wide(cv, x0, y0, w, h, a, t):
    pts = [(x0 + w * (0.1 + 0.8 * ((i * 37) % 11) / 10), y0 + h * (0.1 + 0.8 * ((i * 53) % 13) / 12)) for i in range(14)]
    L = layer()
    for i, p in enumerate(pts):
        for q in pts[i + 1:]:
            if math.hypot(p[0] - q[0], p[1] - q[1]) < w * 0.33: line(L, p, q, 2)
    stroke_layer(cv, L, GREY, 0.55 * a)
    for p in pts: node(cv, p[0], p[1], 9, DEAL, a, glow=0.2)


def net_must(cv, x0, y0, w, h, a, t):
    c = (x0 + w / 2, y0 + h / 2)
    for j in range(6):
        for side in (-1, 1):
            p = (x0 + w / 2 + side * w * 0.42, y0 + h * (0.12 + 0.76 * j / 5))
            path(cv, [p, c], GREY, 0.6 * a, 1.0, 2, 0.1); node(cv, p[0], p[1], 8, SKY if side < 0 else WHITE, a, glow=0.2)
    node(cv, c[0], c[1], 26, GOLD, a, glow=1.0)


def sc_wide(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p5') - 0.3, T('p5') + 0.4))
    x6 = ease(lin(t, T('p6') - 0.6, T('p6') - 0.1)); x7 = ease(lin(t, T('p7') - 0.6, T('p7') - 0.1))
    o1 = a * fo(x6)
    if o1 > 0.003:
        big(cv, '要分清两件事', W / 2, 330, 58, a=o1, grad=GOLDG, glow=0.4)
        ow = reveal(t, 'p5', '渠道广') * o1; om = reveal(t, 'p5', '必经之路，是') * o1
        card(cv, 70, 430, 525, 1000, (0.08, 0.08, 0.10), 0.9 * ow, DEAL, glow=0.3)
        net_wide(cv, 90, 520, 415, 330, ow, t)
        label(cv, '渠道广', 297, 480, 40, DEAL, ow, 'sans_black')
        label(cv, '能碰到多少顾客', 297, 890, 28, WHITE, ow, 'sans_bold')
        card(cv, 555, 430, 1010, 1000, (0.08, 0.08, 0.10), 0.9 * om, GOLD, glow=0.3)
        net_must(cv, 575, 520, 415, 330, om, t)
        label(cv, '必经之路', 782, 480, 40, GOLD, om, 'sans_black')
        label(cv, '不经过你，就碰不到顾客', 782, 890, 28, WHITE, om, 'sans_bold')
        s_, op = pop(t, HIT['pu'] - 0.3, 0.5); s_, os_ = pop(t, HIT['shou'] - 0.3, 0.5)
        big(cv, '靠铺', 297, 950, 44, a=op * o1, color=DEAL, glow=0.2)
        big(cv, '靠守', 782, 950, 44, a=os_ * o1, grad=GOLDG, glow=0.5)
    o2 = a * fi(x6) * fo(x7)
    if o2 > 0.003:
        card(cv, 90, 340, 990, 620, (0.08, 0.08, 0.10), 0.9 * o2, GOLD, glow=0.3)
        big(cv, '波', 230, 480, 150, a=o2, grad=GOLDG, glow=0.5, fname='serif_black')
        label(cv, '迈克尔·波特', 360, 440, 44, WHITE, o2, 'sans_black', anchor='l')
        label(cv, 'Michael E. Porter · 哈佛商学院教授', 360, 500, 26, GREY, o2, 'sans_med', anchor='l')
        label(cv, '五力框架：产业链上谁说了算', 360, 560, 28, GOLD, o2, 'sans_bold', anchor='l')
        for i, n in enumerate(('越集中', '越没有替代品', '对方换掉它越难')):
            s_, o = pop(t, HIT['cond%d' % i] - 0.3, 0.5); y = 720 + i * 120
            card(cv, 160, y - 46, 920, y + 46, mix(GOLD, INK, 0.86), 0.92 * o * o2, GOLD, glow=0.3)
            label(cv, '一方' + n, 220, y, 36, WHITE, o * o2, 'sans_black', anchor='l')
        ok_ = reveal(t, 'p6', '话语权就越大') * o2
        big(cv, '→ 话语权就越大', W / 2, 1120, 48, a=ok_, grad=GOLDG, glow=0.4)
        label(cv, '据波特五力框架（转述）', W / 2, 1210, 24, GREY, o2, 'sans_med')
    o3 = a * fi(x7)
    if o3 <= 0.003: return
    big(cv, '一个中间位置要成为护城河', W / 2, 360, 50, a=o3, grad=GOLDG, glow=0.4)
    label(cv, '要回答三个问题', W / 2, 450, 36, WHITE, o3, 'sans_black')
    for i, (n, d) in enumerate(QS):
        s_, o = pop(t, HIT['ask%d' % i] - 0.2, 0.5); y = 640 + i * 190
        card(cv, 120, y - 75, 960, y + 75, mix(QCOL[i], INK, 0.86), 0.92 * o * o3, QCOL[i], glow=0.4)
        label(cv, '①②③'[i], 190, y, 48, QCOL[i], o * o3, 'sans_black')
        label(cv, n, 260, y - 24, 42, QCOL[i], o * o3, 'sans_black', anchor='l')
        label(cv, d, 260, y + 32, 26, WHITE, o * o3, 'sans_med', anchor='l')


# ── 02 · 第一问：苏伊士运河 ──
MAPBOX = (100, 760, 650, 400)


def sc_suez(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    q_nav(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '绕得过去吗？', W / 2, 460, 80, a=o1, grad=GOLDG, glow=0.5)
        for i, s_ in enumerate(('两头的人不经过你，能不能直接见面？', '绕路，要多花多少钱、多少时间？')):
            label(cv, s_, W / 2, 640 + i * 80, 34, WHITE, o1 * reveal(t, 'a1', ('能不能直接见面', '要多花多少钱')[i]), 'sans_black')
        L = layer(); line(L, (160, 960), (920, 960), 4); stroke_layer(cv, L, GOLD, 0.8 * o1)
        node(cv, 540, 960, 30, GOLD, o1)
        path(cv, bez((260, 960), (540, 1240), (820, 960), 30), GREY, o1, reveal(t, 'a1', '绕路，要'), 3, 0.2, dash=14)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kk = media(cv, t, T('a2') - 0.3, vpick('suez_v'), ('suez2', 'suez3', 'suez1'), 90, 320, 990, 700, o2, edge=SEA, sat=0.85, gain=0.95)
    ks = ease(lin(t, HIT['suez'] - 0.3, HIT['suez'] + 1.2)); kc = ease(lin(t, HIT['cape'] - 0.3, HIT['cape'] + 1.6))
    world(cv, MAPBOX, o2, ks, kc, 0.0, t, ks, 0.0)
    oc = o2 * kc
    label(cv, '苏伊士运河', *mp(MAPBOX, (0.535, -0.075)), 26, SEA, o2 * ks, 'sans_black')
    path(cv, [mp(MAPBOX, (0.535, -0.025)), mp(MAPBOX, (0.535, 0.235))], SEA, o2 * ks, 1.0, 2, 0.2)
    label(cv, '好望角', *mp(MAPBOX, (0.27, 1.06)), 26, GREY, oc, 'sans_bold')
    s_, ow = pop(t, HIT['week'] - 0.4, 0.5)
    label(cv, '绕路：多几千海里，多一到两个星期', W / 2, 1225, 30, WHITE, ow * o2, 'sans_black')
    x3 = ease(lin(t, HIT['rev102'] - 0.8, HIT['rev102'] - 0.3))
    s_, o12 = pop(t, HIT['p12'] - 0.3, 0.5)
    o12 = o12 * o2 * (1 - x3)
    if o12 > 0.003:
        stat(cv, 890, 900, '12', '%', o12, col=SEA, size=84, usize=40)
        label(cv, '全球贸易', 890, 975, 24, GREY, o12, 'sans_bold')
        label(cv, '2023 年以前', 890, 1012, 22, GREY, o12, 'sans_med')
    if x3 > 0.003:
        stat(cv, 890, 900, '102', '亿美元', x3 * o2, col=GOLD, size=72, usize=28, grad=GOLDG)
        label(cv, '2023 年收入', 890, 975, 24, GREY, x3 * o2, 'sans_bold')
        label(cv, '创历史纪录', 890, 1012, 22, GOLD, x3 * o2, 'sans_bold')
    source(cv, '世界经济论坛；新西兰外交贸易部；苏伊士运河管理局（日历年，经 AFP）；地图为示意', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


# ── 02 · 第一问：机票代理 ──
def sc_agent(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    q_nav(cv, 0, a)
    label(cv, '反过来：机票代理', W / 2, 320, 40, WHITE, a, 'sans_black')
    kk = media(cv, t, T('a4') - 0.3, vpick('airport_v'), ('airport', 'airport2'), 90, 360, 990, 620, a, edge=COLD, sat=0.85, gain=0.95)
    air = (170, 860); pax = [(910, 740 + 70 * j) for j in range(5)]
    ags = [(540, 720 + 70 * j) for j in range(5)]
    node(cv, *air, 40, COLD, a); label(cv, '航空公司', air[0], 940, 28, COLD, a, 'sans_bold')
    label(cv, '乘客', 990, 1065, 26, WHITE, a, 'sans_bold', anchor='r')
    kz = ease(lin(t, HIT['zero'] - 0.4, HIT['zero'] + 0.6)); kp = reveal(t, 'a5', '那几个平台', 0.6)
    for j, p in enumerate(ags):
        keep = j == 2
        o = a * (1 - kz * (0.0 if keep else 0.85))
        col = mix(GOLD, (0.40, 0.42, 0.48), kz) if not keep else mix(GOLD, SKY, kp)
        r = 20 + (12 * kp if keep else 0)
        path(cv, [(air[0] + 44, air[1]), (p[0] - r - 4, p[1])], GREY, 0.6 * o, 1.0, 2, 0.1)
        for q in pax: path(cv, [(p[0] + r + 4, p[1]), (q[0] - 26, q[1])], GREY, 0.25 * o, 1.0, 2, 0.0)
        node(cv, p[0], p[1], r, col, o, glow=0.3)
    for q in pax: node(cv, q[0], q[1], 20, WHITE, a, glow=0.2)
    oc = a * (1 - kz) * reveal(t, 'a4', '给代理佣金')
    label(cv, '代理 · 按票价拿佣金', 540, 1065, 26, GOLD, oc, 'sans_bold')
    kr = ease(lin(t, HIT['ownroad'] - 0.3, HIT['ownroad'] + 1.0))
    path(cv, bez((air[0], air[1] - 44), (520, 600), (pax[0][0] - 24, pax[0][1] - 12), 30), TEAL, a, kr, 5, 0.6)
    label(cv, '官网 · App 直接卖', 230, 650, 26, TEAL, a * kr, 'sans_black', anchor='l')
    s_, oz = pop(t, HIT['zero'] - 0.3, 0.5)
    ox = reveal(t, 'a5', '有没有本事') * a
    chip(cv, '2015 年起 · 国内机票代理佣金：0%', W / 2, 1140, oz * a * (1 - ox), RED, 30)
    label(cv, '南航、厦航、国航、东航先后降到零', W / 2, 1200, 24, GREY, oz * a * (1 - ox), 'sans_med')
    op = kp * a
    label(cv, '能留下来的：顾客本来就愿意先打开的平台', W / 2, 1255, 26, SKY, op * (1 - ox), 'sans_bold')
    label(cv, '看对方能不能自己修一条路', W / 2, 1180, 36, GOLD, ox, 'sans_black')
    source(cv, '界面、虎嗅（2015-06）；民航局通知（2016-02，改为按张定额支付手续费）', a, y=1300)
    cred(cv, [kk] if kk else [], a, y=1362)


# ── 03 · 第二问：App Store 的沙漏 ──
def hourglass(cv, cx, ytop, ywaist, ybot, wtop, wbot, wwaist, col, a):
    if a <= 0.003: return
    L = layer()
    for s in (-1, 1):
        line(L, (cx + s * wtop / 2, ytop), (cx + s * wwaist / 2, ywaist - 30), 3)
        line(L, (cx + s * wwaist / 2, ywaist + 30), (cx + s * wbot / 2, ybot), 3)
    stroke_layer(cv, L, col, 0.7 * a, glow=0.3)


def crowd(cv, cx, y0, w, rows, n, col, a, r=7, seed=1, w1=None):
    """一群点；w1 给出底边宽度时按梯形分布（沙漏两端不撒到线外）"""
    rng = np.random.default_rng(seed); L = layer(); w1 = w if w1 is None else w1
    for i in range(n):
        v = rng.random(); y = y0 + rows * v; ww = w + (w1 - w) * v
        x = cx - ww / 2 + ww * rng.random(); circle(L, (x, y), r, fill=True)
    fill(cv, L, col, 0.9 * a)


def sc_hour(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.6, T('b2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '谁离不开谁？', W / 2, 520, 80, a=o1, grad=BLUEG, glow=0.5)
        label(cv, '绕不过去还不够', W / 2, 680, 36, WHITE, o1 * reveal(t, 'b1', '绕不过去还不够'), 'sans_black')
        label(cv, '还要看两头有多分散', W / 2, 760, 40, SKY, o1 * reveal(t, 'b1', '两头有多分散'), 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    cx = 380
    od = reveal(t, 'b2', '数不清的开发者') * o2; ou = reveal(t, 'b2', '上亿的') * o2; oo = ease(lin(t, HIT['one'] - 0.4, HIT['one'])) * o2
    hourglass(cv, cx, 420, 770, 1120, 560, 560, 90, SKY, o2)
    crowd(cv, cx, 432, 500, 130, 90, APPCOL[0], od, 6, 3, 330)
    label(cv, '数不清的开发者', cx, 380, 28, WHITE, od, 'sans_black')
    crowd(cv, cx, 975, 300, 130, 140, WHITE, ou, 5, 5, 500)
    label(cv, '上亿的 iPhone 用户', cx, 1165, 28, WHITE, ou, 'sans_black')
    node(cv, cx, 770, 62, SKY, oo, glow=1.0)
    label(cv, '苹果一家', cx, 770, 24, WHITE, oo, 'sans_black')
    flow(cv, [(cx, 570), (cx, 700)], t, SKY, oo, 2, 0.35, 6); flow(cv, [(cx, 840), (cx, 960)], t, SKY, oo, 2, 0.35, 6)
    # 右栏：谁离不开谁
    x3 = ease(lin(t, HIT['giant'] - 0.8, HIT['giant'] - 0.3))
    kd_ = thumb(cv, ('devs', 'devs2'), 660, 320, 990, 470, od * (1 - x3), edge=SKY)
    kg_ = thumb(cv, ('gamefair2', 'gamefair'), 660, 320, 990, 470, x3 * o2, edge=(0.40, 0.80, 0.50))
    if x3 < 0.5: cred(cv, [kd_] if kd_ else [], o2 * (1 - x3), y=1362)
    else: cred(cv, [kg_] if kg_ else [], o2 * x3, y=1362)
    oa = reveal(t, 'b2', '离开它') * o2 * (1 - x3)
    label(cv, '普通开发者：', 820, 520, 28, GREY, oa, 'sans_bold')
    label(cv, '离开它，', 820, 570, 30, WHITE, oa, 'sans_black')
    label(cv, '就碰不到这些用户', 820, 615, 30, WHITE, oa, 'sans_black')
    ob = reveal(t, 'b2', '对它来说') * o2 * (1 - x3)
    label(cv, '对它来说：', 820, 720, 28, GREY, ob, 'sans_bold')
    label(cv, '少了哪一个，', 820, 770, 30, SKY, ob, 'sans_black')
    label(cv, '都不要紧', 820, 815, 30, SKY, ob, 'sans_black')
    if x3 > 0.003:
        og = x3 * o2
        L = layer(); rect(L, cx - 90, 450, cx + 90, 550, r=18); fill(cv, L, (0.40, 0.80, 0.50), 0.95 * og)
        label(cv, '微信', cx, 500, 34, INK, og, 'sans_black')
        label(cv, '另一头出现一个巨人', 820, 515, 28, (0.40, 0.80, 0.50), og, 'sans_black')
        s_, o15 = pop(t, HIT['p15'] - 0.3, 0.5)
        label(cv, '小程序类交易抽成', 820, 585, 26, GREY, o15 * o2, 'sans_bold')
        stat(cv, 820, 660, '15', '%', o15 * o2, col=SKY, size=96, usize=44, grad=BLUEG)
        label(cv, '2025 年 11 月', 820, 735, 24, GREY, o15 * o2, 'sans_med')
        oc = ease(lin(t, HIT['canpay'] - 0.4, HIT['canpay'] + 0.1)) * o2
        label(cv, '微信随后宣布：', 820, 830, 26, GREY, oc, 'sans_bold')
        label(cv, 'iPhone 上的小游戏', 820, 875, 28, WHITE, oc, 'sans_black')
        label(cv, '也能付费了', 820, 918, 28, WHITE, oc, 'sans_black')
        source(cv, 'Apple Mini Apps Partner Program（2025-11-13）；微信公开课；此前 iOS 小游戏不提供虚拟支付', og, y=1300)


# ── 03 · 第二问：汽车经销商 ──
def sc_dealer2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b4') - 0.3, T('b4') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    x6 = ease(lin(t, T('b6') - 0.6, T('b6') - 0.1))
    o1 = a * fo(x6)
    if o1 > 0.003:
        label(cv, '汽车经销商：正好站在反面', W / 2, 320, 38, DEAL, o1, 'sans_black')
        kk = media(cv, t, T('b4') - 0.3, vpick('lot_v', 'dealer_v'), ('lot', 'lot2', 'dealer2', 'dealer'), 90, 355, 990, 575, o1, edge=DEAL, sat=0.85, gain=0.95)
        cred(cv, [kk] if kk else [], o1, y=1362)
        ot = reveal(t, 'b4', '上游的车企') * o1
        for j in range(4):   # 上头：少数几个大块
            x = 210 + j * 220; L = layer(); rect(L, x - 80, 610, x + 80, 680, r=14); fill(cv, L, mix(COLD, INK, 0.3), 0.92 * ot)
        label(cv, '车企：少得多，也大得多', W / 2, 712, 28, COLD, ot, 'sans_black')
        kq = ease(lin(t, HIT['squeeze'] - 0.6, HIT['squeeze'] + 0.4))
        om = reveal(t, 'b4', '只卖一个品牌') * o1
        for j in range(9):
            x = 140 + j * 100; y = 840; col = mix(DEAL, RED, kq)
            L = layer(); rect(L, x - 34, y - 34 + 10 * kq, x + 34, y + 34 - 10 * kq, r=8); fill(cv, L, mix(col, INK, 0.4), 0.92 * om)
        label(cv, '4S 店：多数只卖一个品牌', W / 2, 910, 28, DEAL, om, 'sans_black')
        crowd(cv, W / 2, 960, 860, 50, 110, WHITE, om, 5, 7)
        label(cv, '买车的人', W / 2, 1045, 26, WHITE, om, 'sans_bold')
        ow = ease(lin(t, HIT['war'] - 0.4, HIT['war'] + 0.2)) * o1
        if ow > 0.003:
            ph = (t * 1.2) % 1.0
            L = layer()
            for x in (200, 460, 720):
                arrow(L, (x, 745 + 12 * ph), (x, 790 + 12 * ph), 4, 14); arrow(L, (x, 945 - 12 * ph), (x, 895 - 12 * ph), 4, 14)
            stroke_layer(cv, L, RED, ow, glow=0.4)
            label(cv, '降价、压库存', 1000, 768, 24, RED, ow, 'sans_bold', anchor='r')
            label(cv, '四处比价', 1000, 945, 24, RED, ow, 'sans_bold', anchor='r')
        s_, oq = pop(t, HIT['squeeze'] - 0.3, 0.5)
        chip(cv, '两头的压力，很大一部分挤到了中间', W / 2, 1140, oq * o1, RED, 30)
        ox = reveal(t, 'b5', '一个重要原因') * o1
        label(cv, '开头那么多经销商亏损的一个重要原因', W / 2, 1220, 28, WHITE, ox, 'sans_bold')
        source(cv, '中国汽车流通协会：价格倒挂与库存压力是经销商最大的困难', o1, y=1300)
    o2 = a * fi(x6)
    if o2 <= 0.003: return
    big(cv, '一个中间位置值多少钱', W / 2, 420, 54, a=o2, grad=GOLDG, glow=0.4)
    label(cv, '要看两头', W / 2, 510, 40, WHITE, o2, 'sans_black')
    for i, (s_, col, w_) in enumerate((('两头越分散，你越说了算', SKY, '两头越分散'), ('有一头比你还集中，被挤压的就可能是你', RED, '比你还集中'))):
        o = reveal(t, 'b6', w_) * o2; y0 = 640 + i * 250
        card(cv, 90, y0, 990, y0 + 190, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, s_, W / 2, y0 + 95, 36, col, o, 'sans_black')


# ── 04 · 第三问：两根柱子；运河打折 ──
def sc_toll(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '收得有没有分寸？', W / 2, 400, 70, a=o1, grad=TEALG, glow=0.5)
        kr = ease(lin(t, HIT['limit'] - 0.4, HIT['build2'] - 0.2))
        tbars(cv, 400, 1080, 440, 0.45 + 0.47 * kr, 0.95, o1)
        label(cv, '上限', 640, 1080 - 440 * 0.95, 26, WHITE, o1, 'sans_bold', anchor='l')
        kb = ease(lin(t, HIT['build2'] - 0.3, HIT['build2'] + 1.2))
        path(cv, bez((700, 1000), (930, 820), (760, 600), 30), TEAL, o1, kb, 5, 0.6)
        label(cv, '有人开始修路', 860, 560, 28, TEAL, o1 * kb, 'sans_black')
        label(cv, '收得太贴近上限，就等于在劝别人去修路', W / 2, 1200, 30, WHITE, o1 * kb, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kk = media(cv, t, T('c2') - 0.3, vpick('ship_v'), ('ship', 'ship2', 'suez2'), 90, 320, 990, 660, o2, edge=SEA, sat=0.85, gain=0.95)
    label(cv, '苏伊士运河：一直盯着绕路的价格', W / 2, 720, 34, SEA, o2, 'sans_black')
    kf = ease(lin(t, HIT['fuel'] - 0.3, HIT['fuel'] + 1.0)); kd = ease(lin(t, HIT['discount'] - 0.3, HIT['discount'] + 0.8))
    tbars(cv, W / 2, 1120, 300, 0.80 - 0.32 * kd, 0.95 - 0.30 * kf, o2, ('运河的收费', '绕好望角的成本'), (SEA, GREY))
    label(cv, '燃油便宜 → 绕路变便宜', 820, 790, 24, GREY, o2 * kf, 'sans_bold')
    s_, od = pop(t, HIT['discount'] - 0.3, 0.5)
    chip(cv, '运河打折，把船留下', 260, 790, od * o2, SEA, 26)
    oe = reveal(t, 'c2', '比如从美国东海岸') * o2
    label(cv, '例：美国东海岸 → 亚洲的集装箱船', W / 2, 1230, 28, WHITE, oe, 'sans_bold')
    source(cv, 'Seatrade Maritime：苏伊士运河管理局对美东—亚洲集装箱船的回扣（低油价时期）', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


# ── 04 · 第三问：安卓游戏渠道 ──
def sc_android(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    x5 = ease(lin(t, T('c5') - 0.6, T('c5') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        label(cv, '国内安卓手机上的游戏', W / 2, 340, 40, WHITE, o1, 'sans_black')
        xg = ease(lin(t, HIT['ownway'] - 0.9, HIT['ownway'] - 0.3))
        if xg > 0.003:
            kk = media(cv, t, HIT['ownway'] - 0.6, vpick('game_v'), ('gamefair2', 'gamefair'), 90, 390, 990, 660, o1 * xg, edge=AMBER, sat=0.85, gain=0.95)
            cred(cv, [kk] if kk else [], o1 * xg, y=1362)
        for i, (n, v, col, ts) in enumerate((('手机厂商的应用商店', 0.5, RED, HIT['fifty']), ('苹果（同一时期）', 0.3, SKY, HIT['thirty']))):
            y = 480 + i * 130; o = ease(lin(t, ts - 0.5, ts + 0.1)) * o1 * (1 - xg)
            label(cv, n, 120, y - 42, 28, col, o, 'sans_black', anchor='l')
            bar(cv, 120, y + 10, 820, v / 0.5 * 0.9, col, o, 48)
            label(cv, ('五五分成', '三成')[i], 960, y + 10, 32, col, o, 'sans_black', anchor='r')
        # 游戏公司自己修路：从游戏直接连到玩家，绕开商店
        ok_ = ease(lin(t, HIT['ownway'] - 0.4, HIT['ownway'] + 1.0)); oy = o1 * ease(lin(t, HIT['ownway'] - 0.8, HIT['ownway'] - 0.3))
        g, s_, p = (170, 890), (540, 890), (910, 890)
        node(cv, *g, 34, AMBER, oy); label(cv, '大游戏', g[0], 960, 26, AMBER, oy, 'sans_bold')
        node(cv, *s_, 30, RED, oy * (1 - 0.6 * ok_)); label(cv, '厂商商店', s_[0], 960, 26, RED, oy * (1 - 0.6 * ok_), 'sans_bold')
        node(cv, *p, 34, WHITE, oy); label(cv, '玩家', p[0], 960, 26, WHITE, oy, 'sans_bold')
        path(cv, [(g[0] + 38, g[1]), (s_[0] - 34, s_[1])], GREY, oy * (1 - 0.6 * ok_), 1.0, 3, 0.1)
        path(cv, [(s_[0] + 34, s_[1]), (p[0] - 38, p[1])], GREY, oy * (1 - 0.6 * ok_), 1.0, 3, 0.1)
        path(cv, bez((g[0], g[1] - 40), (540, 690), (p[0], p[1] - 40), 30), TEAL, oy, ok_, 5, 0.6)
        label(cv, '官网下载', 540, 720, 26, TEAL, oy * ok_, 'sans_black')
        s_, og = pop(t, HIT['gs'] - 0.3, 0.5)
        chip(cv, '2020 · 《原神》上线时没有上华为、小米等商店', W / 2, 1080, og * o1, AMBER, 26)
        om = reveal(t, 'c4', '越来越多的大游戏') * o1
        label(cv, '后来：越来越多的大游戏撤出或绕开这些商店', W / 2, 1160, 26, WHITE, om, 'sans_bold')
        source(cv, '虎嗅、每经（2021-01）；第一财经、界面、蓝鲸新闻（2023–2025）', o1, y=1300)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    label(cv, '安卓手机本来就能从官网装游戏', W / 2, 400, 34, WHITE, o2, 'sans_black')
    big(cv, '收得越多，绕的人越多', W / 2, 500, 54, a=o2 * reveal(t, 'c5', '收得越多'), grad=REDG, glow=0.4)
    kd = reveal(t, 'c5', '还留着多大的距离', 0.8) * o2
    tbars(cv, W / 2, 1100, 420, 0.55, 0.92, o2, ('你收的钱', '对方绕路的代价'), (GOLD, GREY), cap=False)
    if kd > 0.003:
        x = W / 2 - 45 - 150 / 2; y0, y1 = 1100 - 420 * 0.92, 1100 - 420 * 0.55
        L = layer(); arrow(L, (x - 120, y1 - 8), (x - 120, y0 + 8), 3, 12); arrow(L, (x - 120, y0 + 8), (x - 120, y1 - 8), 3, 12)
        stroke_layer(cv, L, TEAL, kd)
        label(cv, '分寸', x - 150, (y0 + y1) / 2, 32, TEAL, kd, 'sans_black', anchor='r')


# ── 05 · 中国考题 ──
def sc_wenxuan(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三个问题，做个体检', W / 2, 300, 34, GREY, a, 'sans_bold')
    kk = media(cv, t, T('g1') - 0.3, None, ('xhbook', 'xhbook2', 'books_x'), 90, 340, 990, 640, a, edge=GOLD, sat=0.85, gain=0.95)
    big(cv, '新华文轩', W / 2, 705, 56, a=a * reveal(t, 'g1', '新华文轩'), grad=GOLDG, glow=0.4)
    s_, o13 = pop(t, HIT['wx13'] - 0.4, 0.5)
    label(cv, '四川义务教育免费教科书 · 多年来由它供应', W / 2, 775, 28, WHITE, a * reveal(t, 'g1', '免费教科书'), 'sans_bold')
    label(cv, '最新一学年合同：预估约 13 亿元', W / 2, 822, 28, GOLD, o13 * a, 'sans_black')
    rows = (('① 绕得过去吗', '✓', '单一来源采购：全省只找它一家', HIT['pass0']),
            ('② 谁离不开谁', '?', '掏钱的是政府，价格按“微利”定', HIT['q0']),
            ('③ 收得有没有分寸', '✓', '价格不高；分寸多由买单的一方定', HIT['pass1']))
    scorecard(cv, t, 70, 880, rows, a, w=940, mx=360)
    od = ease(lin(t, HIT['down48'] - 0.4, HIT['down48'])) * a
    label(cv, '2025 年收入 −4.8%：教材教辅卖得少了，是原因之一', W / 2, 1268, 24, AMBER, od, 'sans_bold')
    source(cv, '新华文轩公告（2024-09 单一来源采购；2026-09 预估 13.11 亿元）；2025 年年报；西南证券', a, y=1312)
    cred(cv, [kk] if kk else [], a, y=1370)


def sc_nari(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    x9 = ease(lin(t, T('g9') - 0.6, T('g9') - 0.1))
    o1 = a * fo(x9)
    if o1 > 0.003:
        kk = media(cv, t, T('g5') - 0.3, None, ('grid', 'grid2'), 90, 300, 990, 600, o1, edge=TEAL, sat=0.85, gain=0.95)
        big(cv, '国电南瑞', W / 2, 670, 56, a=o1, grad=GOLDG, glow=0.4)
        label(cv, '电网的调度、控制、保护系统：电网的“神经系统”', W / 2, 740, 28, WHITE, o1 * reveal(t, 'g5', '神经系统'), 'sans_bold')
        rows = (('① 绕得过去吗', '✓', '出错可能大面积停电，换供应商风险高', HIT['pass2']),
                ('② 谁离不开谁', '?', '很大一块卖给国家电网（最终控股股东）', HIT['q1']),
                ('③ 收得有没有分寸', '✓', '每收入 100 元净赚约 12.5 元', HIT['pass3']))
        scorecard(cv, t, 70, 800, rows, a * o1, w=940, mx=360)
        om = ease(lin(t, HIT['margin'] - 0.4, HIT['margin'])) * o1
        label(cv, '2025 年：收入 662 亿元，净利润 83 亿元', W / 2, 1220, 28, GOLD, om, 'sans_black')
        source(cv, '国电南瑞 2025 年年报；日常关联交易公告（临 2026-018）；12.5% 为自算（82.79 ÷ 662.29）', o1, y=1300)
        cred(cv, [kk] if kk else [], o1, y=1362)
    o2 = a * fi(x9)
    if o2 <= 0.003: return
    big(cv, '体检结果', W / 2, 380, 64, a=o2, grad=GOLDG, glow=0.4)
    for i, (n, marks) in enumerate((('新华文轩', '✓ ? ✓'), ('国电南瑞', '✓ ? ✓'))):
        y = 540 + i * 120
        label(cv, n, 330, y, 40, WHITE, o2, 'sans_black', anchor='l')
        for j, m in enumerate(marks.split()): check(cv, 640 + j * 100, y, m, o2, 40)
    ob = reveal(t, 'g9', '不容易绕开的位置') * o2
    label(cv, '两家都站在不容易绕开的位置上', W / 2, 860, 36, WHITE, ob, 'sans_black')
    oc = reveal(t, 'g9', '买单的一头都很集中') * o2
    label(cv, '可买单的一头都很集中', W / 2, 940, 36, AMBER, oc, 'sans_black')
    od = reveal(t, 'g9', '不由自己定') * o2
    big(cv, '收多少，很大程度上不由自己定', W / 2, 1060, 42, a=od, grad=GOLDG, glow=0.3)
    label(cv, '我们只陈述事实，判断留给你', W / 2, 1180, 28, GREY, reveal(t, 'g9', '判断留给你') * o2, 'sans_med')


# ── 06 · 失守：苏伊士运河 ──
def sc_redsea(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x2 = ease(lin(t, T('f2') - 0.6, T('f2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '必经之路，也会失守', W / 2, 400, 60, a=o1, grad=REDG, glow=0.4)
        for i, (n, d) in enumerate((('账算反了', '走你这条路变贵了，或者绕路变便宜了'), ('规则把路拆开了', '发规则的人，让别人也能走'))):
            s_, o = pop(t, HIT['fail%d' % (i + 1)] - 0.3, 0.5); y0 = 560 + i * 280
            card(cv, 90, y0, 990, y0 + 220, mix(RED, INK, 0.88), 0.92 * o * o1, RED, glow=0.4)
            label(cv, '①②'[i] + ' ' + n, 150, y0 + 75, 42, WHITE, o * o1, 'sans_black', anchor='l')
            label(cv, d, 150, y0 + 155, 30, (1.0, 0.70, 0.62), o * o1, 'sans_bold', anchor='l')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    kr = ease(lin(t, HIT['attack'] - 0.3, HIT['attack'] + 0.6)); kc = ease(lin(t, HIT['reroute'] - 0.8, HIT['reroute'] + 0.6))
    kx = ease(lin(t, HIT['reroute'] - 1.2, HIT['reroute'] - 0.4)) if (has('cape') or has('cape2')) else 0.0
    kk = media(cv, t, T('f2') - 0.3, vpick('redsea_v'), ('redsea', 'suez1', 'suez3', 'suez2'), 90, 300, 990, 640, o2 * (1 - kx), edge=RED, sat=0.8, gain=0.9)
    if kx > 0.003:
        k2 = media(cv, t, HIT['reroute'] - 1.2, None, ('cape', 'cape2'), 90, 300, 990, 640, o2 * kx, edge=GREY, sat=0.85, gain=0.95)
        if kx > 0.5: kk = k2
    RB = (100, 700, 650, 400)
    world(cv, RB, o2, 1.0, kc, kr, t, 1 - kc, kc)
    label(cv, '红海', *mp(RB, (0.68, 0.46)), 22, RED, o2 * kr, 'sans_bold')
    label(cv, '绕好望角', *mp(RB, (0.27, 1.06)), 24, GREY, o2 * kc, 'sans_bold')
    # 收入柱：2023 vs 2024（日历年）
    kh = ease(lin(t, HIT['half'] - 0.5, HIT['half'] + 0.2))
    if kh > 0.003:
        for i, (yr, v, c) in enumerate((('2023', 102.5, GOLD), ('2024', 40, RED))):
            x0 = 810 + i * 100; hh = 200 * v / 102.5 * (1.0 if i == 0 else ease(lin(t, HIT['rev40'] - 0.6, HIT['rev40'] + 0.2)))
            L = layer(); rect(L, x0, 1060 - hh, x0 + 70, 1060, r=6); fill(cv, L, c, 0.9 * o2 * kh)
            label(cv, yr, x0 + 35, 1090, 22, GREY, o2 * kh, 'sans_bold')
    s_, oh = pop(t, HIT['half'] - 0.3, 0.5)
    label(cv, '2024 年：过运河的船少了一半', 120, 1155, 28, WHITE, oh * o2, 'sans_black', anchor='l')
    s_, o4 = pop(t, HIT['rev40'] - 0.3, 0.5)
    label(cv, '收入：102 亿 → 约 40 亿美元', 120, 1205, 28, RED, o4 * o2, 'sans_black', anchor='l')
    on_ = ease(lin(t, HIT['notback'] - 0.5, HIT['notback'])) * o2
    label(cv, '后来船开始回来，到 2026 年仍低于危机前', W / 2, 1255, 24, GREY, on_, 'sans_bold')
    source(cv, '苏伊士运河管理局（日历年，经 AFP、Middle East Eye）；Ahram Online、Kuehne+Nagel（2026）；地图为示意', o2, y=1300)
    cred(cv, [kk] if kk else [], o2, y=1362)


# ── 06 · 失守：规则拆路（苹果）──
REGS = (('欧盟', '2024 年起', '要求在欧盟允许其他应用商店'), ('日本', '2025 年 12 月', '类似的法律开始施行'),
        ('美国', '法院', '外链购买不许照收佣金（上诉至最高法院）'), ('中国', '2026 年 3 月', '标准佣金 30% → 25%'))


def sc_rules(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f4') - 0.3, T('f4') + 0.4))
    label(cv, '规则拆路：看苹果', W / 2, 330, 44, WHITE, a, 'sans_black')
    RK = (('eu', 'eu2'), ('jp', 'jp2'), ('us', 'us2'), ('cn', 'cn2')); used = []
    for i, (n, d0, d1) in enumerate(REGS):
        s_, o = pop(t, HIT['reg%d' % i] - 0.3, 0.5); y = 470 + i * 170
        k_ = thumb(cv, RK[i], 80, y - 64, 300, y + 64, o * a, edge=SKY)
        if k_ and o > 0.5: used.append(k_)
        x0 = 320 if k_ else 80
        card(cv, x0, y - 64, 1000, y + 64, mix(SKY, INK, 0.88), 0.92 * o * a, SKY, glow=0.3)
        label(cv, n, x0 + 36, y - 22, 34, SKY, o * a, 'sans_black', anchor='l')
        label(cv, d0, x0 + 126, y - 22, 26, GREY, o * a, 'sans_bold', anchor='l')
        label(cv, d1, x0 + 36, y + 26, 26, WHITE, o * a, 'sans_bold', anchor='l')
    cred(cv, used, a, y=1362)
    oc = reveal(t, 'f5', '根据与监管部门的沟通') * a
    label(cv, '苹果：“根据与中国监管部门的沟通”', W / 2, 1150, 28, GREY, oc, 'sans_bold')
    s_, on_ = pop(t, HIT['notall'] - 0.4, 0.5)
    big(cv, '收多少，已经不全由守路的人说了算', W / 2, 1240, 40, a=on_ * a, grad=GOLDG, glow=0.4)
    source(cv, '欧盟《数字市场法》；Apple Newsroom（2025-12-17）；美国第九巡回法院（2025-12-11）；Apple 开发者新闻（2026-03-13）', a, y=1300)


# ── 07 · 验证清单 ──
CHECKS = (('绕得过去吗', '两头不经过你，能不能直接见面？绕路要多花多少钱、多少时间？有没有人正在修新路？', GOLD),
          ('谁离不开谁', '两头各有多少家？最大的客户占你多少？你又占他们生意的多少？', SKY),
          ('收得有没有分寸', '你收的钱，离对方绕路的代价还有多远？收多少，是不是你自己说了算？', TEAL),
          ('风险', '走你这条路，会不会突然比绕路还贵？规则会不会把路拆开？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '中间位置验证清单', W / 2, 300, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个问题 + 一个风险', W / 2, 390, 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 540 + i * 185
        card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
        label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 29), 190, y + 22, 24, o, 'sans_med', WHITE, 1.3)


# ── 08 · 答案 ──
FINAL_LINE = '守住所有人的必经之路，才是护城河'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '中间商的钱，凭什么收？', W / 2, 330, 44, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        rows = (('4S 店：铺遍了全国', ('车企能自己卖，', '买车的人随时能换一家'), DEAL, '铺遍了全国', ('dealer', 'dealer2')),
                ('App Store：只有一家', ('在中国大陆，想装进 iPhone，', '谁也绕不开它'), SKY, 'App Store只有一家', ('phone', 'phone2')))
        for i, (n, d, col, w_, ks) in enumerate(rows):
            y0 = 460 + i * 340; o = reveal(t, 'z1', w_) * o1
            card(cv, 90, y0, 990, y0 + 260, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
            thumb(cv, ks, 740, y0 + 20, 970, y0 + 240, o, edge=col)
            label(cv, n, 130, y0 + 70, 38, WHITE, o, 'sans_black', anchor='l')
            label(cv, d[0], 130, y0 + 150, 28, col, o, 'sans_black', anchor='l')
            label(cv, d[1], 130, y0 + 200, 28, col, o, 'sans_black', anchor='l')
    o2 = fi(x2)
    if o2 <= 0.003: return
    big(cv, '渠道铺得再广，别人能绕开，钱就留不住', W / 2, 470, 40, a=o2 * reveal(t, 'z2', '渠道铺得再广'), color=WHITE, glow=0.2)
    for i, (n, w_) in enumerate((('绕不过去', '绕不过去'), ('两头都离不开你', '两头都离不开你'), ('收得又让人不想绕路', '收得又让人不想绕路'))):
        chip(cv, n, W / 2, 620 + i * 100, reveal(t, 'z2', w_) * o2, QCOL[i], 34)
    ol = reveal(t, 'z2', '守住所有人的必经之路') * o2
    big(cv, '守住所有人的必经之路', W / 2, 1060, 62, a=ol, grad=GOLDG, glow=0.7)
    big(cv, '才是护城河', W / 2, 1160, 62, a=ol, grad=GOLDG, glow=0.7)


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


CLIP_OFF = {}   # 每段视频从第几秒开始用（看过素材后定；浦东机场中新社视频真实空镜只有约 2 秒，其余是效果图和采访，已弃用）


CAPS = {   # 素材说明（画面左下角小字）：不是本案例本身的画面一律标“示意”
    'dealer': '一汽大众 4S 店（示意）', 'dealer2': '汽车 4S 店（示意）', 'lot': '天津港的汽车滚装船（示意）', 'v_dealer_v': '汽车经销商（示意）',
    'suez1': '苏伊士运河南口外等待通行的船（卫星雷达图）', 'suez2': '苏伊士运河', 'suez3': '从飞机上看苏伊士运河', 'v_suez_v': '集装箱船经过苏伊士运河',
    'ship': '驶向苏伊士运河的集装箱船（地中海）', 'ship2': '集装箱船经过塞得港（苏伊士运河北口）', 'v_ship_v': '集装箱船出港（示意）',
    'airport': '机场值机柜台（示意）', 'xhbook': '新华文轩展区（2024）', 'xhbook2': '长沙的新华书店（示意）', 'books_x': '无锡新华书店（示意）',
    'grid': '电网调度控制室（美国得州 ERCOT，示意）', 'grid2': '变电站（示意）', 'v_grid_v': '电网（示意）',
    'phone': '用手机的人（示意）', 'phone2': '用手机的人（示意）', 'v_phone_v': '用手机的人（示意）',
    'airport2': '机场值机柜台（示意）', 'v_airport_v': '上海浦东机场（2019，示意）', 'lot2': '汽车品牌展厅（示意）', 'v_lot_v': '汽车滚装船（示意）',
    'gamefair': 'ChinaJoy 游戏展会（2025，示意）', 'gamefair2': 'ChinaJoy 游戏展会入口（2013，示意）', 'v_game_v': '游戏展会（示意）',
    'redsea': '红海上的商船（示意）', 'v_redsea_v': '海上的商船（示意）', 'cape': '好望角', 'cape2': '好望角'}


def caption(cv, k, x0, y1, a):
    s = CAPS.get(k); a = clamp((a - 0.5) * 2)   # 只在画面占主导时显示（两段素材交叉淡化时不叠字）
    if not s or a <= 0.003: return
    w = text_w(s, 'sans_med', 24) + 28
    L = layer(); rect(L, x0 + 12, y1 - 52, x0 + 12 + w, y1 - 12, r=8); fill(cv, L, (0, 0, 0), 0.55 * a)
    text(cv, s, x0 + 26, y1 - 32, 'sans_med', 24, WHITE, anchor='l', alpha=0.92 * a)


CLIP_Z = {}   # 放大裁掉角落台标（看过素材后定）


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
    (0.0, T('o4') - 0.3, sc_dealer), (T('o4') - 0.3, T('o5') - 0.3, sc_app), (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p3') - 0.3, sc_chain), (T('p3') - 0.3, T('p5') - 0.3, sc_twoways),
    (T('p5') - 0.3, T('a1') - 0.3, sc_wide), (T('a1') - 0.3, T('a4') - 0.3, sc_suez), (T('a4') - 0.3, T('b1') - 0.3, sc_agent),
    (T('b1') - 0.3, T('b4') - 0.3, sc_hour), (T('b4') - 0.3, T('c1') - 0.3, sc_dealer2), (T('c1') - 0.3, T('c3') - 0.3, sc_toll),
    (T('c3') - 0.3, T('g1') - 0.3, sc_android), (T('g1') - 0.3, T('g5') - 0.3, sc_wenxuan), (T('g5') - 0.3, T('f1') - 0.3, sc_nari),
    (T('f1') - 0.3, T('f4') - 0.3, sc_redsea), (T('f4') - 0.3, T('k1') - 0.3, sc_rules),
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
