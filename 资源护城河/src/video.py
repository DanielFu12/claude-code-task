"""《为什么它的原料和资金比别人便宜？｜资源禀赋与资金优势》全部分镜（竖版 1080×1920 / 横版 1920×1080 · 30fps，同一套场景按画幅排版）。
python3 src/video.py WORK still t1 t2 ...    → WORK/still_<t>.png（横版：ORIENT=h 或 src/video_h.py → hstill_<t>.png）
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



# ═══════════════════════════ 第 11 期 · 资源禀赋与资金优势 · 分镜（竖版 / 横版同一套，按画幅排版）═══════════════════════════
# 画面母题：成本队伍（供给成本曲线）——所有生产者按成本从低到高排成一排柱子（柱宽 = 产量，柱高 = 成本），
# 一条水平的价格线横穿：线下是成本，柱顶到价格线之间的金色空隙就是“租”。失效时柱子会动：新的矮柱子插进队伍、
# 老柱子慢慢变高往后退、整条价格线往下掉。辅助画面：储量沙漏、一桶油的分账条、银行的资金水库。不用城墙、护城河。
# 这个动画让观众看见：价格由队尾决定；排在前面的每一份都比队尾多赚一截；这一截会因为队伍重排而变小。


def thumb(cv, keys, x0, y0, x1, y1, a, edge=None, **g):
    """卡片里的实景缩略图：按顺序取第一张已下载的；返回用到的署名键"""
    k = pick(*keys)
    if k and a > 0.003: pic(cv, k, x0, y0, x1, y1, a, 1.0, edge=edge, sat=0.85, gain=0.95, **g)
    return k


VERT = H > W
def P(v, h): return v if VERT else h


TY = P(300, 190)                                   # 场景标题行
GXC = P(W / 2, 1380)                               # 图形栏中心 x
MB = P((90, 350, 990, 770), (80, 200, 900, 760))   # 实景框
SRC_Y = P(1300, 1032); CRED_Y = P(1362, 1062)
SUB_Y = P(1470, 960)

OIL = (0.95, 0.62, 0.30)       # 页岩 / 队尾
MID = (0.55, 0.66, 0.82)       # 中段
FRONT = GOLD                   # 队首
COPPER = (0.88, 0.52, 0.34)
BANKC = (0.55, 0.78, 0.98)
QCOL = (GOLD, (0.55, 0.78, 0.98), TEAL)
QS = ('比别人便宜多少？', '能便宜多久？', '好处拿得住吗？')
SKY = (0.55, 0.78, 0.98)
AMBER = (0.98, 0.78, 0.35)
BLUEG = ((0.80, 0.92, 1.0), (0.40, 0.62, 0.90))
TEALG = ((0.70, 0.98, 0.90), (0.30, 0.72, 0.64))
COPG = ((1.0, 0.80, 0.62), (0.85, 0.45, 0.28))


def source(cv, s, a=1.0, y=None):
    """出处行：放不下就在分号处折成两行（按实际渲染参数 sans_med 24 量宽度）"""
    y = SRC_Y if y is None else y; lim = W - 112
    if text_w(s, 'sans_med', 24) > lim:
        parts = s.split('；'); best = None
        for i in range(1, len(parts)):
            l1, l2 = '；'.join(parts[:i]) + '；', '；'.join(parts[i:])
            m = max(text_w(l1, 'sans_med', 24), text_w(l2, 'sans_med', 24))
            if best is None or m < best[0]: best = (m, l1, l2)
        if best and best[0] <= lim:
            text(cv, best[1], 56, y - 16, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)
            text(cv, best[2], 56, y + 16, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a); return
    text(cv, s, 56, y, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)


def cred(cv, keys, a, y=None):
    y = CRED_Y if y is None else y
    if not VERT: y = CRED_Y
    ks = [k for k in keys if k and k in CREDIT and (has(k) or k.startswith('v_'))]
    if not ks: return
    import re as _re
    by = {}
    for k in ks:
        au = _re.sub(r' at English Wiki.*$', '', _re.sub(r'^en:User:', '', CREDIT[k].get('artist', '')))[:24]
        pre = '视频' if k.startswith('v_') else '图'
        by.setdefault((pre, au), []).append(CREDIT[k].get('license', ''))
    parts = ['%s：%s · %s' % (pre, au, ' / '.join(dict.fromkeys(ls))) for (pre, au), ls in by.items()]
    s_ = ' ／ '.join(parts) + ' · Wikimedia Commons'
    if text_w(s_, 'sans_med', 24) > W - 112 and len(parts) > 1 and VERT:
        h_ = (len(parts) + 1) // 2
        text(cv, ' ／ '.join(parts[:h_]) + ' ／', 56, y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)
        text(cv, ' ／ '.join(parts[h_:]) + ' · Wikimedia Commons', 56, y + 30, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)
        return
    text(cv, s_, 56, y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


def q_nav(cv, active, a, done=()):
    """三个问题的固定导航条（02–04 段顶部）"""
    if VERT: xs, y, hw = [200 + i * 340 for i in range(3)], 250, 162
    else: xs, y, hw = [980 + i * 300 for i in range(3)], 120, 140
    for i, n in enumerate(QS):
        x = xs[i]; on = i == active; ok = i in done; c = QCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - hw, y - 30, x + hw, y + 30, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=30, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n.rstrip('？')), x, y, (27 if on else 23) if VERT else (24 if on else 21), col,
              a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def reveal(t, lid, word, d=0.4, pre=0.3):
    ts = WT(lid, word); return ease(lin(t, ts - pre, ts - pre + d))


def xfade(t, ts, d=0.5):
    """同一位置换内容：旧的在 [ts-d, ts-d/2] 淡完，新的在 [ts-d/2, ts] 淡入（不交叠）"""
    k = lin(t, ts - d, ts); return 1 - ease(min(1, 2 * k)), ease(max(0, 2 * k - 1))


# ── 成本队伍 ──
# (产量, 成本, 组)：示意数据（不是真实成本曲线），组：f 队首大油田 / m 中段 / s 页岩 / t 队尾最贵的油
QD = [(7, 3, 'f'), (5, 5, 'f'), (6, 9, 'm'), (5, 13, 'm'), (7, 18, 'm'), (5, 24, 'm'), (6, 30, 'm'), (5, 37, 's'),
      (5, 44, 's'), (6, 52, 's'), (4, 62, 't'), (4, 74, 't'), (3, 86, 't')]
QCOLS = {'f': FRONT, 'm': MID, 's': OIL, 't': (0.80, 0.42, 0.40)}
QNEED = 52.0     # 需求要用到第 10 根柱子（成本 52）为止 → 油价 52


def qgeom(box, bars=QD, ymax=95.0):
    x0, y0, x1, y1 = box; tot = sum(b[0] for b in bars); acc = 0; out = []
    for i, (w_, c, g) in enumerate(bars):
        xa = x0 + (x1 - x0) * acc / tot; xb = x0 + (x1 - x0) * (acc + w_) / tot; acc += w_
        out.append((xa, xb, y1 - (y1 - y0) * c / ymax, c, g))
    return out


def ypx(box, v, ymax=95.0): return box[3] - (box[3] - box[1]) * v / ymax


def queue(cv, t, box, a, k_in=1.0, price=None, rent=0.0, dead=0.0, demand=None, hl=None, bars=QD, ymax=95.0,
          axis=True, plabel='油价', cols=None, lift=None, dim_after=None, pcol=GOLD, rentcol=GOLD):
    """画成本队伍。k_in：柱子依次长出；price：价格线高度（成本单位）；rent：队伍前段“租”的金色填充；
    dead：价格线以上柱子的熄灭程度（变红、变暗）；demand：需求线的位置（0..1）；hl：高亮的柱子序号；
    lift：{i: 额外成本} 让某根柱子变高；dim_after：序号之后的柱子压暗。返回几何信息。"""
    if a <= 0.003: return []
    g = qgeom(box, bars, ymax); x0, y0, x1, y1 = box; n = len(g)
    if axis:
        L = layer(); line(L, (x0 - 6, y1), (x1 + 6, y1), 3); line(L, (x0 - 6, y1), (x0 - 6, y0 - 10), 3)
        stroke_layer(cv, L, (0.42, 0.44, 0.50), 0.9 * a)
    out = []
    for i, (xa, xb, yt, c, gp) in enumerate(g):
        kk = ease(lin(k_in * (n + 3), i, i + 3)) if k_in < 1 else 1.0
        if kk <= 0.003: out.append(None); continue
        cc = c + (lift or {}).get(i, 0.0)
        yt = ypx(box, cc, ymax); h = (y1 - yt) * kk
        col = (cols or {}).get(i, QCOLS[gp])
        off = price is not None and cc > price + 0.01
        al = 0.9
        if off and dead > 0: col = mix(col, (0.45, 0.20, 0.20), dead); al = 0.9 - 0.55 * dead
        if dim_after is not None and i > dim_after: al *= 0.35
        L = layer(); rect(L, xa + 2, y1 - h, xb - 2, y1, r=4); fill(cv, L, mix(col, INK, 0.25), al * a)
        if hl is not None and i in (hl if isinstance(hl, (tuple, list, set)) else (hl,)):
            L = layer(); rect(L, xa + 1, y1 - h - 1, xb - 1, y1, fill=False, w=3, r=4); stroke_layer(cv, L, WHITE, a, glow=1.0)
        out.append((xa, xb, y1 - h, cc))
    if price is not None:
        yp = ypx(box, price, ymax)
        if rent > 0.003:
            L = layer(); E = layer()
            for i, gg in enumerate(out):
                if gg and gg[3] < price - 0.01:
                    top = yp + (gg[2] - yp) * (1 - rent)
                    rect(L, gg[0] + 2, top, gg[1] - 2, gg[2] - 1, r=2)
                    rect(E, gg[0] + 3, top, gg[1] - 3, gg[2] - 2, fill=False, w=2, r=2)
            fill(cv, L, mix(rentcol, WHITE, 0.25), 0.30 * a)
            stroke_layer(cv, E, rentcol, 0.85 * a)
        L = layer(); line(L, (x0 - 6, yp), (x1 + 4, yp), 4); stroke_layer(cv, L, pcol, a, glow=0.8)
        if plabel: label(cv, plabel, x0 - 22, yp, 28, pcol, a, 'sans_black', anchor='r')
    if demand is not None:
        xd = x0 + (x1 - x0) * demand; L = layer(); yy = y0 - 30
        while yy < y1:
            line(L, (xd, yy), (xd, min(y1, yy + 14)), 3); yy += 28
        stroke_layer(cv, L, WHITE, 0.7 * a)
    return out


def axis_labels(cv, box, a, ytxt='采一桶油的成本', xtxt='产量：按成本从低到高排队 →'):
    x0, y0, x1, y1 = box
    label(cv, ytxt, x0 - 6, y0 - 46, 26, GREY, a, 'sans_bold', anchor='l')
    if xtxt: label(cv, xtxt, x1, y1 + 40, 24, GREY, a, 'sans_med', anchor='r')


def qbox(kind='main'):
    if kind == 'main': return P((210, 520, 990, 1120), (1060, 300, 1800, 800))
    if kind == 'low': return P((210, 820, 990, 1200), (1060, 420, 1800, 820))
    if kind == 'full': return P((210, 520, 990, 1120), (330, 270, 1590, 800))


def demand_frac(need=QNEED, bars=QD):
    tot = sum(b[0] for b in bars); acc = 0
    for w_, c, g in bars:
        acc += w_
        if c >= need - 0.01: return acc / tot
    return 1.0


# ── 通用小部件 ──
def stat_card(cv, x0, y0, x1, y1, k, num, unit, a, col=GOLD, nsize=74, grad=None, sub=None):
    card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.9 * a, col, glow=0.3)
    cx = (x0 + x1) / 2
    label(cv, k, cx, y0 + 40, 26, GREY, a, 'sans_bold')
    stat(cv, cx, y0 + 40 + (y1 - y0 - 40) * (0.48 if sub else 0.55), num, unit, a, col=col, size=nsize, usize=int(nsize * 0.42), grad=grad)
    if sub: label(cv, sub, cx, y1 - 32, 22, GREY, a, 'sans_med')


def hbar(cv, x0, y, x1, frac, col, a, h=46, bgc=(0.18, 0.19, 0.22)):
    L = layer(); rect(L, x0, y - h / 2, x1, y + h / 2, r=8); fill(cv, L, bgc, 0.9 * a)
    if frac > 0.002:
        L = layer(); rect(L, x0, y - h / 2, x0 + (x1 - x0) * min(1, frac), y + h / 2, r=8); fill(cv, L, col, 0.95 * a)


def oilbarrel(cv, x, y, s, col, a, fillk=1.0):
    """一只油桶（轮廓 + 液面）"""
    if a <= 0.003: return
    w, h = 70 * s, 96 * s
    L = layer(); rect(L, x - w / 2, y - h / 2 + (1 - fillk) * h, x + w / 2, y + h / 2, r=10 * s); fill(cv, L, mix(col, INK, 0.3), 0.9 * a)
    L = layer(); rect(L, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=False, w=3, r=10 * s)
    for k in (0.33, 0.66): line(L, (x - w / 2, y - h / 2 + h * k), (x + w / 2, y - h / 2 + h * k), 2)
    stroke_layer(cv, L, col, a, glow=0.4)


def media_box(cv, t, t0, vkey, pkeys, a, box=None, edge=GOLD, **g):
    b = MB if box is None else box
    return media(cv, t, t0, vkey, pkeys, b[0], b[1], b[2], b[3], a, edge=edge, **g)


def pricechart(cv, box, pts, a, k=1.0, col=OIL, zero=None, ymin=-45, ymax=115, lab=None):
    """简单折线：pts = [(x 0..1, 值)]，按 k 画出；zero 给出 0 线"""
    if a <= 0.003: return
    x0, y0, x1, y1 = box
    def P_(p): return (x0 + (x1 - x0) * p[0], y1 - (y1 - y0) * (p[1] - ymin) / (ymax - ymin))
    if zero is not None:
        yz = P_((0, 0))[1]; L = layer(); xx = x0
        while xx < x1: line(L, (xx, yz), (min(x1, xx + 12), yz), 2); xx += 24
        stroke_layer(cv, L, GREY, 0.8 * a)
    path(cv, [P_(p) for p in pts], col, a, k, 5, 0.8)
    return P_


# ═══════════════════════════ 引子 ═══════════════════════════
def sc_negative(cv, t):
    """o1：负油价。实景（库欣储油罐）→ 一根价格线掉到零下"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    kk = media_box(cv, t, 0.0, vpick('tank_v'), ('cushing', 'tanks', 'pump1'), a, edge=OIL, sat=0.8, gain=0.92)
    cred(cv, [kk], a)
    od = reveal(t, 'o1', '四月二十日')
    if VERT:
        label(cv, '2020 年 4 月 20 日', W / 2, 830, 36, WHITE, od * a, 'sans_black')
        label(cv, '美国原油期货（WTI 5 月合约）', W / 2, 885, 26, GREY, od * a, 'sans_bold')
        box = (150, 960, 930, 1120)
    else:
        label(cv, '2020 年 4 月 20 日', 1380, 240, 40, WHITE, od * a, 'sans_black')
        label(cv, '美国原油期货（WTI 5 月合约）', 1380, 300, 26, GREY, od * a, 'sans_bold')
        box = (1000, 380, 1780, 700)
    kp = ease(lin(t, WT('o1', '每桶跌到了') - 0.6, HIT['neg'] + 0.1))
    pts = [(0, 61), (0.25, 53), (0.45, 28), (0.62, 25), (0.78, 18), (0.9, 10), (1.0, -37.63)]
    pricechart(cv, box, pts, a * od, kp, OIL, zero=True, ymin=-45, ymax=70)
    if od > 0.003:
        label(cv, '0', box[0] - 16, box[3] - (box[3] - box[1]) * 45 / 115, 24, GREY, od * a, 'oswald', anchor='r')
        label(cv, '年初约 61 美元', box[0], box[1] - 24, 22, GREY, od * a * 0.9, 'sans_med', anchor='l')
    s_, on = pop(t, HIT['neg'] - 0.2, 0.5)
    if VERT:
        stat(cv, W / 2, 1208, '-37.63', '美元/桶', on * a, col=RED, size=92, usize=36, grad=REDG)
    else:
        stat(cv, 1380, 790, '-37.63', '美元/桶', on * a, col=RED, size=110, usize=40, grad=REDG)
    source(cv, '纽约商品交易所 WTI 5 月合约结算价（2020-04-20）', a * od)


def sc_bust(cv, t):
    """o2：页岩油公司接连破产"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o2') - 0.3, T('o2') + 0.4))
    label(cv, '那一年，美国页岩油公司接连破产', GXC if not VERT else W / 2, TY, 38, WHITE, a, 'sans_black')
    kk = media_box(cv, t, T('o2') - 0.3, vpick('pump_v', 'frack_v'), ('pump1', 'pump3', 'frack1'), a, box=P((90, 360, 990, 900), MB),
                   edge=OIL, sat=0.8, gain=0.92)
    cred(cv, [kk], a)
    s_, oc = pop(t, HIT['chk'] - 0.3, 0.5)
    cy0 = P(1000, 330)
    card(cv, GXC - P(420, 400), cy0, GXC + P(420, 400), cy0 + 210, (0.10, 0.09, 0.09), 0.92 * oc * a, OIL, glow=0.4)
    label(cv, '页岩革命的先锋', GXC, cy0 + 48, 28, GREY, oc * a, 'sans_bold')
    label(cv, '切萨皮克能源', GXC, cy0 + 108, 48, WHITE, oc * a, 'sans_black')
    o11 = ease(lin(t, HIT['ch11'] - 0.4, HIT['ch11'] + 0.1))
    label(cv, '2020 年 6 月 · 申请破产保护', GXC, cy0 + 170, 30, RED, o11 * a, 'sans_black')
    ob = reveal(t, 'o2', '接连破产')
    if not VERT:
        label(cv, '2020 年美国油气行业', GXC, 640, 28, GREY, ob * a, 'sans_bold')
        stat(cv, GXC, 720, '107', '起破产', ob * a, col=OIL, size=90, usize=40)
    source(cv, 'Chesapeake Energy 公告（2020-06-28）' + ('；Haynes Boone 油气破产统计' if not VERT else ''), a)


def sc_aramco(cv, t):
    """o3：同一年，沙特阿美依然赚钱"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('o3') - 0.3, T('o3') + 0.4))
    label(cv, '同一年 · 沙特阿美', GXC, TY, 40, GOLD, a, 'sans_black')
    kk = media_box(cv, t, T('o3') - 0.3, vpick('aramco_v'), ('aramco1', 'aramco1b', 'aramco3', 'aramco2', 'tanker'), a, box=P((90, 360, 990, 860), MB),
                   edge=GOLD, sat=0.85, gain=0.95)
    cred(cv, [kk], a)
    s1, o1 = pop(t, HIT['ni490'] - 0.3, 0.5); s2, o2 = pop(t, HIT['div750'] - 0.3, 0.5)
    if VERT:
        stat_card(cv, 90, 930, 530, 1200, '2020 年净利润', '490', '亿美元', o1 * a, GOLD, 80, GOLDG)
        stat_card(cv, 550, 930, 990, 1200, '2020 年股息', '750', '亿美元', o2 * a, GOLD, 80, GOLDG)
    else:
        stat_card(cv, 980, 280, 1780, 520, '2020 年净利润', '490', '亿美元', o1 * a, GOLD, 90, GOLDG)
        stat_card(cv, 980, 560, 1780, 800, '2020 年股息', '750', '亿美元', o2 * a, GOLD, 90, GOLDG)
    source(cv, '沙特阿美 2020 年年报', a)


def sc_tenx(cv, t):
    """o4–o5：成本差十倍 → 片名问题"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o4') - 0.3, T('o4') + 0.4))
    x2 = ease(lin(t, HIT['why'] - 1.2, HIT['why'] - 0.6))
    o1 = a * fo(x2); o2 = a * fi(x2)
    if o1 > 0.003:
        label(cv, '差别在哪？在成本', GXC if not VERT else W / 2, TY, 44, WHITE, o1 * reveal(t, 'o4', '在成本'), 'sans_black')
        label(cv, '维持生产，每桶要花多少钱', GXC if not VERT else W / 2, TY + 66, 28, GREY, o1 * reveal(t, 'o4', '在成本'), 'sans_bold')
        yb = P(1150, 800); hmax = P(560, 430)
        cols_ = ((P(330, 1180), '美国页岩油', '老井 · 维持生产', 30, OIL, 'c30', '30', '美国页岩油'),
                 (P(750, 1600), '沙特阿美', '开采成本', 3, GOLD, 'c3', '3', '沙特阿美'))
        if not VERT:
            kk = media_box(cv, t, T('o4') - 0.3, None, ('pump3', 'pump1', 'frack2'), o1, edge=OIL, sat=0.8, gain=0.9)
            cred(cv, [kk], o1)
        for x, n, d, v, col, hk, num, w_ in cols_:
            on = reveal(t, 'o4', w_, 0.5)
            k = ease(lin(t, HIT[hk] - 0.7, HIT[hk] + 0.1))
            h = hmax * v / 30 * k
            if on > 0.003:
                L = layer(); rect(L, x - 90, yb - max(h, 6), x + 90, yb, r=8); fill(cv, L, mix(col, INK, 0.2), 0.92 * o1 * on)
            s_, op = pop(t, HIT[hk] - 0.2, 0.45)
            stat(cv, x, yb - h - 56, num, '美元', o1 * op, col=col, size=72, usize=32)
            label(cv, n, x, yb + 46, 34, WHITE, o1 * on, 'sans_black')
            label(cv, d, x, yb + 92, 24, GREY, o1 * on, 'sans_bold')
        L = layer(); line(L, (P(170, 1040), yb), (P(910, 1760), yb), 3); stroke_layer(cv, L, GREY, 0.8 * o1)
        s_, ot = pop(t, HIT['tenx'] - 0.3, 0.5)
        if VERT: big(cv, '相差十倍', 750, 820, 64, a=ot * o1, grad=GOLDG, glow=0.5)
        else: big(cv, '相差十倍', 1600, 520, 56, a=ot * o1, grad=GOLDG, glow=0.5)
        source(cv, '达拉斯联储能源调查（2020 年一季度）；沙特阿美招股书、可持续发展报告', o1)
    if o2 <= 0.003: return
    cx = W / 2
    big(cv, '为什么有的公司', cx, P(620, 330), 64, a=o2, color=WHITE, glow=0.2)
    big(cv, '天生就比别人便宜？', cx, P(730, 440), 76, a=o2, grad=GOLDG, glow=0.5)
    om = reveal(t, 'o5', '算不算护城河') * o2
    label(cv, '这种便宜，算不算护城河？', cx, P(900, 600), 44, WHITE, om, 'sans_black')


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.4))
    box = P((150, 1120, 930, 1420), (360, 600, 1560, 880))
    queue(cv, t, box, 0.75, k_in=k, price=QNEED if u > 0.9 else None, rent=ease(lin(u, 1.1, 1.9)), axis=False, plabel=None)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    if VERT:
        big(cv, '为什么它的', W / 2, 420, 84, a=o, scale=sc_, color=WHITE, glow=0.3)
        big(cv, '原料和资金', W / 2, 540, 108, a=o, scale=sc_, grad=GOLDG, glow=0.6)
        big(cv, '比别人便宜？', W / 2, 670, 96, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    else:
        big(cv, '为什么它的原料和资金', W / 2, 220, 92, a=o, scale=sc_, grad=GOLDG, glow=0.6)
        big(cv, '比别人便宜？', W / 2, 345, 92, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    yy = P(830, 465)
    big(cv, '资源禀赋与资金优势', W / 2, yy, 60, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.16)
    label(cv, 'RESOURCES & COST OF CAPITAL', W / 2, yy + 76, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 11 期', W / 2, yy + 130, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════════ 01 · 排在队伍前面 ═══════════════════════════
def sc_made(cv, t):
    """p1：低价是选择，低成本是能力 → 这一期：不是做出来的，是占住的"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    label(cv, '第 02 期《便宜≠护城河》', W / 2, P(330, 200), 28, GREY, a, 'sans_bold')
    o1 = reveal(t, 'p1', '低价是选择') * a; o2 = reveal(t, 'p1', '低成本是能力') * a
    if VERT:
        chip(cv, '低价是选择', W / 2, 440, o1, GREY, 38); chip(cv, '低成本是能力', W / 2, 560, o2, GOLD, 40)
    else:
        chip(cv, '低价是选择', 720, 320, o1, GREY, 38); chip(cv, '低成本是能力', 1200, 320, o2, GOLD, 40)
    ox = reveal(t, 'p1', '一种特别的低成本') * a
    label(cv, '这一期：一种特别的低成本', W / 2, P(720, 470), 36, WHITE, ox, 'sans_black')
    om = reveal(t, 'p1', '不是做出来的') * a; oo = reveal(t, 'p1', '而是占住的') * a
    if VERT: c1, c2, yc = (300, 1000), (780, 1000), 1000
    else: c1, c2, yc = (700, 700), (1220, 700), 700
    # 做出来：一组齿轮（工艺、管理）
    if om > 0.003:
        L = layer()
        for (dx, dy, r) in ((-30, 0, 70), (70, 60, 44)):
            cx_, cy_ = c1[0] + dx, c1[1] - 40 + dy; circle(L, (cx_, cy_), r, 4)
            for j in range(8):
                ang = j * math.pi / 4 + t * (0.6 if r > 50 else -0.95)
                line(L, (cx_ + r * math.cos(ang), cy_ + r * math.sin(ang)), (cx_ + (r + 14) * math.cos(ang), cy_ + (r + 14) * math.sin(ang)), 6)
        stroke_layer(cv, L, GREY, om, glow=0.2)
        label(cv, '做出来的', c1[0], yc + 150, 40, GREY, om, 'sans_black')
        label(cv, '工艺、管理、规模', c1[0], yc + 205, 26, GREY, om * 0.9, 'sans_bold')
    if oo > 0.003:
        # 占住的：地面上插一面旗，地下一块金色的油藏
        L = layer(); line(L, (c2[0] - 120, c2[1] + 20), (c2[0] + 120, c2[1] + 20), 3); stroke_layer(cv, L, GREY, oo)
        L = layer(); fpoly(L, [(c2[0] - 100, c2[1] + 60), (c2[0] + 90, c2[1] + 50), (c2[0] + 110, c2[1] + 100), (c2[0] - 80, c2[1] + 110)])
        fill(cv, L, GOLD, 0.8 * oo)
        L = layer(); line(L, (c2[0], c2[1] + 20), (c2[0], c2[1] - 120), 4); stroke_layer(cv, L, WHITE, oo)
        L = layer(); fpoly(L, [(c2[0], c2[1] - 120), (c2[0] + 70, c2[1] - 98), (c2[0], c2[1] - 76)]); fill(cv, L, GOLD, oo)
        label(cv, '占住的', c2[0], yc + 150, 44, GOLD, oo, 'sans_black')
        label(cv, '油田、矿山、地段、存款', c2[0], yc + 205, 26, GOLD, oo * 0.9, 'sans_bold')


def sc_queue(cv, t):
    """p2–p4：思想实验——油田按成本排队，价格落在队尾刚好不亏，前面的是厚利润，油价一跌队尾先停"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p2') - 0.25, T('p2') + 0.4))
    big(cv, '思想实验：油田排队', W / 2, P(300, 170), 52, a=a, grad=GOLDG, glow=0.4)
    box = qbox('full') if not VERT else qbox('main')
    kin = lin(t, T('p2') + 0.6, HIT['queue'] + 0.6)
    tq = WT('p3', '世界每天要用')
    dm = ease(lin(t, tq, WT('p3', '是供不上的') + 0.2)) * demand_frac()
    on_tail = reveal(t, 'p3', '后面成本高的油田')
    kp = ease(lin(t, HIT['price'] - 1.2, HIT['price'] - 0.1))
    tdrop = HIT['drop']
    pr = None
    if kp > 0: pr = 95 - (95 - QNEED) * kp
    pdrop = ease(lin(t, tdrop - 0.2, tdrop + 0.8))
    if pdrop > 0: pr = QNEED - (QNEED - 33) * pdrop
    rent = reveal(t, 'p4', '厚厚的利润', 0.8)
    dead = ease(lin(t, tdrop + 0.4, HIT['tailoff'] + 0.2))
    hl = None
    if HIT['even'] - 0.3 < t < tdrop - 0.2: hl = 9
    cols = {}
    g = queue(cv, t, box, a, k_in=kin, price=pr, rent=rent, dead=dead, demand=dm if dm > 0.01 and pdrop < 0.5 else None, hl=hl,
              dim_after=None if on_tail > 0.5 or kin < 1 else 6, plabel='油价' if pr is not None else None)
    axis_labels(cv, box, a * ease(lin(kin, 0.3, 0.8)))
    # 说明行（固定位置，依次换字：旧的淡完新的再出）
    ys = P(1230, 880)
    steps = [(tq, '世界每天要用的油：一直要用到这里'), (WT('p3', '后面成本高的油田'), '后面成本高的油田，也要开工'),
             (HIT['price'] - 0.4, '油价落在：队伍后面的油田刚好不亏'), (WT('p4', '同一个油价'), '前面：厚厚的利润　后面：刚够保本'),
             (tdrop - 0.2, '油价一跌，先停产的就是队尾')]
    for i, (ts, s_) in enumerate(steps):
        te = steps[i + 1][0] if i + 1 < len(steps) else T('p5') + 5
        o = ease(lin(t, ts - 0.1, ts + 0.3)) * (1 - ease(lin(t, te - 0.4, te - 0.1)))
        if o > 0.003: label(cv, s_, GXC if not VERT else W / 2, ys, 34, GOLD if i in (2, 3) else (RED if i == 4 else WHITE), o * a, 'sans_black')
    if not VERT: pass
    source(cv, '示意：柱宽 = 产量，柱高 = 每桶成本；不是真实数据', a * 0.9)


def sc_ricardo(cv, t):
    """p5–p6：李嘉图——三块地，同样的投入，好地多收的那部分就是租"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('p5') - 0.3, T('p5') + 0.4))
    # 肖像
    if VERT: pb = (90, 330, 450, 780)
    else: pb = (90, 200, 560, 760)
    kk = 'ricardo' if has('ricardo') else ''
    if kk: pic(cv, kk, pb[0], pb[1], pb[2], pb[3], a, 1.0, cy=0.3, edge=GOLD, sat=0.7, gain=0.95)
    else:
        card(cv, pb[0], pb[1], pb[2], pb[3], (0.10, 0.09, 0.08), 0.9 * a, GOLD)
        big(cv, '李', (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2, 160, a=a, grad=GOLDG)
    tx = P(500, 640); ty0 = P(420, 260)
    label(cv, '1817 年', tx, ty0, 30, GREY, a, 'sans_bold', anchor='l')
    label(cv, '大卫·李嘉图', tx, ty0 + 70, 52, WHITE, a, 'sans_black', anchor='l')
    label(cv, 'David Ricardo', tx, ty0 + 130, 30, GOLD, a, 'corm_med', anchor='l')
    label(cv, '《政治经济学及赋税原理》', tx, ty0 + 190, 28, GREY, a, 'sans_bold', anchor='l')
    og = reveal(t, 'p5', '粮食不够吃')
    label(cv, '人口越来越多 → 差一点的地也要耕种', tx, ty0 + 270, 26, WHITE, og * a, 'sans_bold', anchor='l') if not VERT else \
        label(cv, '人口越来越多，差一点的地也要耕种', W / 2, 850, 32, WHITE, og * a, 'sans_black')
    # 三块地
    tl6 = T('p6')
    ol = ease(lin(t, WT('p5', '差一点的地') - 0.3, WT('p5', '差一点的地') + 0.4))
    names = (('好地', GOLD, 1.0), ('中等地', MID, 0.7), ('差地', (0.62, 0.52, 0.42), 0.45))
    if VERT: xs, yb, hmax, bw = (230, 540, 850), 1170, 200, 200
    else: xs, yb, hmax, bw = (1080, 1380, 1680), 820, 250, 200
    oin = reveal(t, 'p6', '投入同样的人力和本钱')
    orent = ease(lin(t, HIT['rent'] - 0.6, HIT['rent'] + 0.2))
    base = hmax * names[2][2]
    for i, (n, c, y_) in enumerate(names):
        o = ol * ease(lin(t, WT('p5', '差一点的地') - 0.3 + 0.2 * i, WT('p5', '差一点的地') + 0.2 + 0.2 * i)) * a
        if o <= 0.003: continue
        x = xs[i]
        L = layer(); rect(L, x - bw / 2, yb, x + bw / 2, yb + 24, r=4); fill(cv, L, mix(c, INK, 0.5), 0.9 * o)
        label(cv, n, x, yb + 60, 30, c, o, 'sans_black')
        # 收成：一摞粮食（柱），差地那份作为基准线；好地多出的部分变金色 = 租
        h = hmax * y_
        L = layer(); rect(L, x - bw / 2 + 30, yb - h, x + bw / 2 - 30, yb - 4, r=6); fill(cv, L, mix((0.85, 0.75, 0.45), INK, 0.35), 0.85 * o)
        if orent > 0.003 and i < 2:
            L = layer(); rect(L, x - bw / 2 + 30, yb - h, x + bw / 2 - 30, yb - base, r=6); fill(cv, L, GOLD, 0.9 * o * orent)
            label(cv, '租', x, yb - (h + base) / 2, 34, INK, o * orent, 'sans_black')
    if orent > 0.003:
        L = layer(); yy = yb - base; xx = xs[0] - bw / 2 - 10
        while xx < xs[2] + bw / 2 + 10: line(L, (xx, yy), (min(xx + 14, xs[2] + bw / 2 + 10), yy), 2); xx += 28
        stroke_layer(cv, L, WHITE, 0.6 * orent * a)
    # 说明行（同一位置依次换字：旧的淡完新的再出）
    yl, xl = P((920, W / 2), (330, 1380))[0], P((920, W / 2), (330, 1380))[1]
    steps = [(WT('p6', '投入同样的人力和本钱') - 0.2, '投入同样的人力和本钱', WHITE),
             (HIT['rent'] - 0.4, '好地多收的那部分 = 地租', GOLD),
             (HIT['relative'] - 0.4, '决定地租的：相对肥力，不是绝对肥力', GOLD)]
    for k_, (ts, s_, col) in enumerate(steps):
        te = steps[k_ + 1][0] if k_ + 1 < len(steps) else T('p7') + 5
        o = ease(lin(t, ts - 0.1, ts + 0.3)) * (1 - ease(lin(t, te - 0.45, te - 0.15)))
        if o > 0.003: label(cv, s_, xl, yl, 34 if VERT else 32, col, o * a, 'sans_black')
    source(cv, '李嘉图《政治经济学及赋税原理》第 2 章“论地租”（1817）；示意图', a)
    cred(cv, [kk], a)


def sc_formula(cv, t):
    """p7：每卖一桶油，你比队尾多赚 ≈ 队尾成本 − 你的成本"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p7') - 0.3, T('p7') + 0.4))
    box = P(qbox('main'), (1060, 360, 1800, 820))
    queue(cv, t, box, a, price=QNEED, rent=1.0, hl=(0, 9), plabel='油价')
    axis_labels(cv, box, a, xtxt='')
    g = qgeom(box); xa, xb, yt, c, _ = g[0]; yp = ypx(box, QNEED)
    ob = reveal(t, 'p7', '你比队尾多赚的钱')
    # 括号：队首柱顶 → 价格线
    if ob > 0.003:
        label(cv, '↓ 你多赚的这一截', xa, yp - 36, 26, WHITE, ob * a, 'sans_black', anchor='l')
    label(cv, '你', (xa + xb) / 2, box[3] + 40, 26, GOLD, a * ob, 'sans_black')
    label(cv, '队尾', (g[9][0] + g[9][1]) / 2, box[3] + 40, 26, OIL, a * ob, 'sans_black')
    of = ease(lin(t, HIT['formula'] - 0.5, HIT['formula'] + 0.1)); om = ease(lin(t, HIT['minus'] - 0.4, HIT['minus'] + 0.1))
    y = P(340, 190)
    if VERT:
        label(cv, '每卖一桶油，你比队尾多赚的钱', W / 2, y, 34, WHITE, a, 'sans_black')
        label(cv, '≈', 200, y + 80, 56, WHITE, of * a, 'sans_black')
        label(cv, '队尾的成本', 410, y + 80, 48, OIL, of * a, 'sans_black')
        label(cv, '－ 你的成本', 760, y + 80, 48, GOLD, om * a, 'sans_black')
    else:
        label(cv, '每卖一桶油，你比队尾多赚的钱', 1430, y, 34, WHITE, a, 'sans_black')
        label(cv, '≈ 队尾的成本', 1300, y + 80, 46, OIL, of * a, 'sans_black')
        label(cv, '－ 你的成本', 1640, y + 80, 46, GOLD, om * a, 'sans_black')
        kk = media_box(cv, t, T('p7') - 0.3, vpick('pump2_v'), ('aramco1', 'aramco1b', 'aramco3', 'pump1'), a, box=(80, 200, 900, 760), edge=GOLD, sat=0.8, gain=0.9)
    source(cv, '示意：柱宽 = 产量，柱高 = 每桶成本', a * 0.9)


def sc_queues(cv, t):
    """p8–p8b：队伍不只排油田（矿山 / 写字楼 / 银行）；规模靠做大，资源靠占住"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p8') - 0.3, T('p8') + 0.4))
    x2 = ease(lin(t, T('p8b') - 0.6, T('p8b') - 0.1))
    o1 = a * fo(x2); o2 = a * fi(x2)
    if o1 > 0.003:
        label(cv, '这条队伍，不只排油田', W / 2, P(300, 170), 44, WHITE, o1, 'sans_black')
        rows = (('油田', '按每桶成本排', ('aramco1', 'pump1'), FRONT, '这条队伍'),
                ('矿山', '按矿石的品位排', ('chuqui1', 'chuqui2', 'copper'), COPPER, '矿山'),
                ('写字楼', '按地段排', ('guomao1', 'cbd1'), SKY, '写字楼'),
                ('银行', '钱就是原料：按资金成本排', ('cmb1', 'bank1', 'wf'), TEAL, '银行也在排队'))
        for i, (n, d, ks, col, w_) in enumerate(rows):
            o = reveal(t, 'p8', w_) * o1
            if VERT: x0, y0, x1, y1 = 90, 400 + i * 215, 990, 590 + i * 215
            else: x0, y0, x1, y1 = (120 + (i % 2) * 860, 260 + (i // 2) * 300, 940 + (i % 2) * 860, 520 + (i // 2) * 300)
            card(cv, x0, y0, x1, y1, mix(col, INK, 0.9), 0.92 * o, col, glow=0.3)
            k = thumb(cv, ks, x0 + 16, y0 + 16, x0 + 16 + (y1 - y0 - 32) * 1.5, y1 - 16, o, edge=col)
            tx = x0 + 16 + (y1 - y0 - 32) * 1.5 + 30
            label(cv, n, tx, y0 + (y1 - y0) * 0.36, 40, WHITE, o, 'sans_black', anchor='l')
            label(cv, d, tx, y0 + (y1 - y0) * 0.70, 26, col, o, 'sans_bold', anchor='l')
            # 小队伍图标
            mb = (x1 - 170, y0 + 40, x1 - 30, y1 - 40); L = layer()
            for j, hh in enumerate((0.25, 0.35, 0.5, 0.7, 0.95)):
                bx = mb[0] + j * 28; rect(L, bx, mb[3] - (mb[3] - mb[1]) * hh, bx + 22, mb[3], r=3)
            fill(cv, L, col, 0.7 * o)
        ks_all = []
        for i, (_, _, ks, _, _) in enumerate(rows): ks_all.append(pick(*ks))
        cred(cv, [k for k in ks_all if k], o1)
    if o2 <= 0.003: return
    label(cv, '同样是便宜', W / 2, P(320, 180), 36, GREY, o2, 'sans_bold')
    cards = (('第 04 期 · 规模经济', '便宜靠做大', MID, '便宜靠做大'), ('这一期 · 资源', '便宜靠占住', GOLD, '靠占住'))
    for i, (h_, s_, col, w_) in enumerate(cards):
        o = reveal(t, 'p8b', w_) * o2
        if VERT: x0, y0, x1, y1 = 90, 420 + i * 330, 990, 700 + i * 330
        else: x0, y0, x1, y1 = 140 + i * 840, 280, 940 + i * 840, 620
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, h_, (x0 + x1) / 2, y0 + 70, 30, GREY, o, 'sans_bold')
        big(cv, s_, (x0 + x1) / 2, y0 + 170, 64, a=o, color=col if i == 0 else GOLD, grad=None if i == 0 else GOLDG, glow=0.3)
    oc = reveal(t, 'p8b', '搬不走你的油田') * o2
    label(cv, '别人做得再大，也搬不走你的油田', W / 2, P(1180, 760), 38, WHITE, oc, 'sans_black')


def sc_three(cv, t):
    """p9：三个问题"""
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('p9') - 0.3, T('p9') + 0.3))
    label(cv, '资源和资金能不能成为护城河？', W / 2, P(340, 200), 40, WHITE, a, 'sans_black')
    label(cv, '问三个问题', W / 2, P(410, 265), 32, GREY, a, 'sans_bold')
    for i, q in enumerate(QS):
        s, o = pop(t, HIT['ask%d' % i] - 0.25, 0.45); col = QCOL[i]
        if VERT: x0, y0, x1, y1 = 120, 520 + i * 230, 960, 700 + i * 230
        else: x0, y0, x1, y1 = 140 + i * 560, 380, 660 + i * 560, 700
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.86), 0.92 * o, col, glow=0.5)
        label(cv, '①②③'[i], (x0 + 60) if VERT else (x0 + x1) / 2, (y0 + y1) / 2 if VERT else y0 + 80, 60, col, o, 'sans_black')
        label(cv, q, (x0 + 130) if VERT else (x0 + x1) / 2, (y0 + y1) / 2 if VERT else y0 + 200, 50 if VERT else 44, WHITE, o, 'sans_black',
              anchor='l' if VERT else 'c')
        if not VERT:
            label(cv, ('开采成本 · 资金成本', '储量寿命', '权利稳定 · 政府分走多少')[i], (x0 + x1) / 2, y0 + 270, 24, col, o, 'sans_bold')


# ═══════════════════════════ 02 · 第一问：比别人便宜多少？ ═══════════════════════════
def sc_front(cv, t):
    """a1–a2：你在队伍里站在哪儿；阿美排在最前头一批"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    q_nav(cv, 0, a)
    ow = reveal(t, 'a1', '站在哪儿')
    if VERT:
        label(cv, '不是成本低不低，而是你在队伍里站在哪儿', W / 2, 340, 30, WHITE, a * ow, 'sans_black')
        kk = media_box(cv, t, T('a2') - 0.3, vpick('aramco_v'), ('aramco1', 'aramco1b', 'aramco3', 'aramco2', 'tanker'), a * reveal(t, 'a2', '沙特阿美'),
                       box=(90, 400, 990, 760), edge=GOLD, sat=0.85, gain=0.95)
        box = (210, 880, 990, 1200)
    else:
        label(cv, '不是成本低不低，而是你在队伍里站在哪儿', 1420, 220, 30, WHITE, a * ow, 'sans_black')
        kk = media_box(cv, t, T('a2') - 0.3, vpick('aramco_v'), ('aramco1', 'aramco1b', 'aramco3', 'aramco2', 'tanker'), a * reveal(t, 'a2', '沙特阿美'),
                       box=(80, 200, 900, 760), edge=GOLD, sat=0.85, gain=0.95)
        box = (1060, 360, 1800, 800)
    of = ease(lin(t, HIT['front'] - 0.5, HIT['front'] + 0.2))
    queue(cv, t, box, a * ow, price=QNEED, rent=of, hl=(0, 1) if of > 0.3 else None, plabel='油价')
    g = qgeom(box)
    label(cv, '沙特阿美', (g[0][0] + g[1][1]) / 2, box[1] - 10 + P(0, 0), 30, GOLD, of * a, 'sans_black')
    ob = reveal(t, 'a2', '储量大')
    if ob > 0.003:
        for i, s_ in enumerate(('储量大', '一口井出很多油', '采起来省事')):
            o = reveal(t, 'a2', ('储量大', '一口井能出很多油', '采起来又省事')[i]) * a
            if VERT: chip(cv, s_, 230 + i * 310, 805, o, GOLD, 26)
            else: chip(cv, s_, 1150 + i * 240, 290, o, GOLD, 24)
    cred(cv, [kk], a)


def sc_shale(cv, t):
    """a3：页岩油——水平井 + 压裂；产量掉得快，只能不停打新井；新井 65 美元才赚钱"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a3') - 0.3, T('a3') + 0.4))
    q_nav(cv, 0, a)
    label(cv, '美国页岩油：排在后面', GXC if not VERT else W / 2, P(340, 200), 40, OIL, a, 'sans_black')
    tw = WT('a3', '一口井的产量')
    x2 = ease(lin(t, tw - 0.6, tw - 0.1))
    o1 = a * fo(x2); o2 = a * fi(x2)
    # 实景（压裂现场）
    if VERT: mb = (90, 400, 990, 760)
    else: mb = (80, 200, 900, 760)
    kk = media_box(cv, t, T('a3') - 0.3, vpick('frack_v'), ('frack1', 'frack2', 'pump1'), a, box=mb, edge=OIL, sat=0.8, gain=0.92)
    cred(cv, [kk], a)
    if o1 > 0.003:
        # 剖面：地面 → 竖井 → 水平段 → 压裂缝
        if VERT: gx0, gy0, gx1, gy1 = 110, 820, 970, 1230
        else: gx0, gy0, gx1, gy1 = 1000, 300, 1820, 840
        L = layer(); line(L, (gx0, gy0 + 40), (gx1, gy0 + 40), 3); stroke_layer(cv, L, GREY, o1)
        label(cv, '地面', gx0, gy0 + 10, 24, GREY, o1, 'sans_bold', anchor='l')
        L = layer(); rect(L, gx0, gy1 - 110, gx1, gy1 - 20, r=8); fill(cv, L, (0.30, 0.24, 0.18), 0.85 * o1)
        label(cv, '致密的岩层（油藏在里面）', (gx0 + gx1) / 2, gy1 + 16, 24, GREY, o1, 'sans_bold')
        kv_ = ease(lin(t, T('a3') + 0.8, WT('a3', '水平井') + 0.2)); kh = ease(lin(t, WT('a3', '水平井') - 0.3, WT('a3', '水平井') + 0.6))
        wx = gx0 + 140
        path(cv, [(wx, gy0 + 40), (wx, gy1 - 90), (wx + 40, gy1 - 65), (gx1 - 60, gy1 - 65)], WHITE, o1,
             0.5 * kv_ + 0.5 * kh, 5, 0.4)
        label(cv, '水平井', (wx + gx1) / 2, gy1 - 145, 26, WHITE, o1 * kh, 'sans_black')
        kf = ease(lin(t, HIT['frac'] - 0.4, HIT['frac'] + 0.8))
        if kf > 0.003:
            L = layer()
            for j in range(7):
                x = wx + 120 + j * (gx1 - wx - 220) / 6
                for s in (-1, 1): line(L, (x, gy1 - 65), (x + 14 * s, gy1 - 65 + s * 34 * kf), 3)
            stroke_layer(cv, L, OIL, o1, glow=0.8)
            label(cv, '高压压裂', gx1 - 60, gy0 + 90, 26, OIL, o1 * kf, 'sans_black', anchor='r')
    if o2 > 0.003:
        if VERT: bx = (170, 860, 960, 1170)
        else: bx = (1060, 330, 1800, 720)
        # 产量曲线：一口井产量快速下降，新井接力
        label(cv, '一口井的产量（示意）', bx[0], bx[1] - 28, 24, GREY, o2, 'sans_bold', anchor='l')
        L = layer(); line(L, (bx[0], bx[3]), (bx[2], bx[3]), 3); line(L, (bx[0], bx[3]), (bx[0], bx[1]), 3); stroke_layer(cv, L, GREY, o2 * 0.8)
        kn = ease(lin(t, HIT['newwell'] - 0.6, HIT['newwell'] + 1.2))
        for j in range(4):
            if j > 0 and kn * 3 < j - 0.6: continue
            x0_ = bx[0] + j * (bx[2] - bx[0]) * 0.24
            pts = [(x0_ + u * (bx[2] - bx[0]) * 0.5, bx[3] - (bx[3] - bx[1]) * 0.95 * math.exp(-3.2 * u)) for u in np.linspace(0, 1, 20)]
            pts = [p for p in pts if p[0] <= bx[2]]
            kk_ = ease(lin(t, tw - 0.1, tw + 1.0)) if j == 0 else ease(clamp(kn * 3 - (j - 0.6)))
            path(cv, pts, OIL if j == 0 else mix(OIL, WHITE, 0.25), o2, kk_, 4, 0.5)
        label(cv, '产量掉得快 → 只能不停地打新井', (bx[0] + bx[2]) / 2, bx[3] + 44, 28, WHITE, o2 * ease(lin(t, HIT['decline'] - 0.3, HIT['decline'] + 0.3)), 'sans_black')
        s_, o65 = pop(t, HIT['be65'] - 0.3, 0.5)
        if VERT:
            label(cv, '打一口新井，油价平均要到', 430, 1250, 28, GREY, o65 * o2, 'sans_bold')
            stat(cv, 830, 1250, '65', '美元', o65 * o2, col=OIL, size=84, usize=34)
        else:
            label(cv, '打一口新井，油价平均要到', 1290, 820, 28, GREY, o65 * o2, 'sans_bold')
            stat(cv, 1640, 820, '65', '美元', o65 * o2, col=OIL, size=84, usize=34)
    source(cv, '美国达拉斯联储能源调查（2025 年一季度）：新井盈亏平衡价平均 65 美元/桶', a * ease(lin(t, HIT['be65'] - 0.5, HIT['be65'])))


def sc_crash(cv, t):
    """a4–a5：2020 年油价暴跌，队尾先倒下；站在前面是相对的——后面的人成本降下来，距离就缩短"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    q_nav(cv, 0, a)
    box = qbox('full') if not VERT else (210, 520, 990, 1150)
    kd = ease(lin(t, T('a4') + 0.2, HIT['crash'] + 0.2))
    pr = QNEED - (QNEED - 20) * kd
    trel = HIT['rel']
    kr = ease(lin(t, trel - 0.2, trel + 0.4))
    pr = pr + (QNEED - pr) * kr
    ks = ease(lin(t, WT('a5', '把成本降了下来') - 0.3, WT('a5', '把成本降了下来') + 1.2))
    lift = {i: -(QD[i][1] - (QD[i][1] * 0.45 + 8)) * ks for i in range(7, 10)}
    dead = ease(lin(t, HIT['crash'] - 0.4, HIT['crash'] + 0.4)) * (1 - kr)
    queue(cv, t, box, a, price=pr, rent=1.0, dead=dead, hl=None, lift=lift, plabel='油价')
    axis_labels(cv, box, a)
    if VERT: ty = 350
    else: ty = 220
    o1 = ease(lin(t, HIT['crash'] - 0.5, HIT['crash'])) * (1 - ease(lin(t, trel - 0.5, trel - 0.2)))
    label(cv, '2020 年油价暴跌：先倒下的是队尾', W / 2, ty, 36, RED, o1 * a, 'sans_black')
    label(cv, '排在前头的，还在赚钱', W / 2, ty + 60, 30, GOLD, o1 * a * reveal(t, 'a4', '还在赚钱'), 'sans_black')
    o2 = ease(lin(t, trel - 0.2, trel + 0.2))
    label(cv, '站在前面，是相对的', W / 2, ty, 36, WHITE, o2 * a, 'sans_black')
    label(cv, '后面的人把成本降下来，你和队尾的距离就缩短', W / 2, ty + 60, 28, OIL, o2 * a * ks, 'sans_black')
    # 距离括号：队首柱顶 ↔ 队尾柱顶
    if ks > 0.003:
        g = qgeom(box); yt0 = g[0][2]; yt9 = ypx(box, QD[9][1] + lift[9])
        x = box[0] + 10; L = layer(); line(L, (x - 40, yt0), (x - 40, yt9), 3)
        line(L, (x - 50, yt0), (x - 30, yt0), 3); line(L, (x - 50, yt9), (x - 30, yt9), 3); stroke_layer(cv, L, WHITE, a * ks, glow=0.4)
    source(cv, '示意：柱宽 = 产量，柱高 = 每桶成本', a * 0.9)


# ═══════════════════════════ 03 · 第二问：能便宜多久？ ═══════════════════════════
def sand(cv, cx, ytop, ywaist, ybot, w, frac_top, col, a, t):
    """沙漏：上半是剩下的储量，下半是已经采出的；中间一股细流"""
    if a <= 0.003: return
    L = layer()
    for s in (-1, 1):
        line(L, (cx + s * w / 2, ytop), (cx + s * 14, ywaist), 3); line(L, (cx + s * 14, ywaist), (cx + s * w / 2, ybot), 3)
    line(L, (cx - w / 2 - 20, ytop), (cx + w / 2 + 20, ytop), 5); line(L, (cx - w / 2 - 20, ybot), (cx + w / 2 + 20, ybot), 5)
    stroke_layer(cv, L, GREY, a, glow=0.2)
    # 上半：从腰部往上填到 frac_top
    hh = (ywaist - ytop) * frac_top; yt = ywaist - hh
    def half(y): return 14 + (w / 2 - 14) * (ywaist - y) / (ywaist - ytop)
    L = layer(); fpoly(L, [(cx - half(yt) + 6, yt), (cx + half(yt) - 6, yt), (cx + 10, ywaist - 6), (cx - 10, ywaist - 6)]); fill(cv, L, col, 0.85 * a)
    hb = (ybot - ywaist) * (1 - frac_top) * 0.9; yb = ybot - hb
    def halfb(y): return 14 + (w / 2 - 14) * (y - ywaist) / (ybot - ywaist)
    L = layer(); fpoly(L, [(cx - halfb(yb) + 6, yb), (cx + halfb(yb) - 6, yb), (cx + w / 2 - 8, ybot - 4), (cx - w / 2 + 8, ybot - 4)])
    fill(cv, L, mix(col, INK, 0.55), 0.85 * a)
    if 0.02 < frac_top:
        L = layer(); line(L, (cx, ywaist - 4), (cx, yb), 3); stroke_layer(cv, L, col, 0.8 * a)


def sc_reserve(cv, t):
    """b1–b2：采一点少一点；阿美储量 2,472 亿桶油当量，够采五十多年"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    label(cv, '资源：采一点，就少一点', W / 2 if VERT else 640, P(370, 260), 40, WHITE, a, 'sans_black')
    kd = lin(t, T('b1'), T('b1') + 3.5)
    cx, yt, yw, yb, w = P((320, 520, 840, 1160, 400), (560, 340, 600, 860, 380))
    rs = reveal(t, 'b2', '油气储量')
    fr = 1.0 - 0.18 * ease(kd) if rs < 0.5 else 0.82
    sand(cv, cx, yt, yw, yb, w, fr, GOLD, a, t)
    label(cv, '剩下的储量', cx, yt - 36, 26, GOLD, a, 'sans_bold')
    label(cv, '已经采出的', cx, yb + 36, 26, GREY, a, 'sans_bold')
    tx = P(780, 1360)
    s1, o1 = pop(t, HIT['reserve'] - 0.4, 0.5)
    label(cv, '沙特阿美 · 2025 年底储量', tx, P(560, 330), 26, GREY, o1 * a, 'sans_bold')
    stat(cv, tx, P(650, 420), '2472', '亿桶', o1 * a, col=GOLD, size=P(84, 100), usize=34, grad=GOLDG)
    label(cv, '油当量', tx, P(720, 500), 24, GREY, o1 * a, 'sans_bold')
    oy = reveal(t, 'b2', '按它二零二五年的产量算')
    label(cv, '÷ 2025 年的产量', tx, P(820, 590), 28, WHITE, oy * a, 'sans_black')
    s2, o2 = pop(t, HIT['fifty'] - 0.3, 0.5)
    label(cv, '还能采', tx, P(920, 690), 28, GREY, o2 * a, 'sans_bold')
    big(cv, '五十多年', tx, P(1010, 780), P(64, 76), a=o2 * a, grad=GOLDG, glow=0.5)
    kk = ''
    if VERT:
        kk = thumb(cv, ('aramco2', 'aramco1', 'tanker'), 560, 1080, 990, 1250, a * o2, edge=GOLD)
        cred(cv, [kk], a * o2)
    source(cv, '沙特阿美 2025 年年报；按 2025 年日产 1,290 万桶油当量自算约 52 年', a * o1)


def sc_codelco(cv, t):
    """b3–b4：智利国家铜业——老矿越采越贫"""
    bg(cv, t, (0.07, 0.06, 0.06))
    a = ease(lin(t, T('b3') - 0.3, T('b3') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    label(cv, '反过来：智利国家铜业公司', GXC if not VERT else W / 2, P(340, 200), 38, COPPER, a, 'sans_black')
    kk = media_box(cv, t, T('b3') - 0.3, vpick('mine_v'), ('chuqui1', 'chuqui2', 'copper'), a, box=P((90, 390, 990, 800), MB),
                   edge=COPPER, sat=0.85, gain=0.95)
    cred(cv, [kk], a)
    tb4 = T('b4') - 0.3
    x2 = ease(lin(t, tb4 - 0.5, tb4))
    o1 = a * fo(x2); o2 = a * fi(x2)
    if VERT: gx, gy = W / 2, 850
    else: gx, gy = 1380, 300
    if o1 > 0.003:
        label(cv, '长期是全世界产铜最多的公司', gx, gy, 28, GREY, o1 * reveal(t, 'b3', '产铜最多'), 'sans_bold')
        label(cv, '主力矿山，有的已经开采了一百多年', gx, gy + 56, 30, WHITE, o1 * reveal(t, 'b3', '一百多年'), 'sans_black')
        # 两块矿石：从前 vs 现在，铜点越来越少
        og = reveal(t, 'b3', '品位不断下降')
        rng = np.random.default_rng(5)
        for j, (n, num) in enumerate((('从前的一吨矿石', 34), ('现在的一吨矿石', 12))):
            cx_ = gx + (j - 0.5) * P(440, 420); cy_ = gy + P(235, 270)
            o = og * o1 * (1.0 if j == 0 else ease(lin(t, HIT['grade'] - 0.2, HIT['grade'] + 0.4)))
            if o <= 0.003: continue
            L = layer(); fpoly(L, [(cx_ - 150, cy_ - 60), (cx_ - 40, cy_ - 110), (cx_ + 120, cy_ - 80), (cx_ + 160, cy_ + 40), (cx_ + 30, cy_ + 110), (cx_ - 140, cy_ + 70)])
            fill(cv, L, (0.30, 0.28, 0.27), 0.95 * o)
            L = layer()
            for k_ in range(num):
                px, py = cx_ - 110 + 230 * rng.random(), cy_ - 60 + 130 * rng.random(); circle(L, (px, py), 6, fill=True)
            fill(cv, L, COPPER, 0.95 * o)
            label(cv, n, cx_, cy_ + P(150, 160), 26, WHITE if j == 0 else COPPER, o, 'sans_black')
        label(cv, '同样一吨矿石，炼出的铜越来越少', gx, gy + P(455, 520), 30, COPPER, o1 * reveal(t, 'b3', '炼出的铜越来越少'), 'sans_black')
    if o2 > 0.003:
        s1, oa = pop(t, HIT['low25'] - 0.4, 0.5); s2, ob = pop(t, HIT['double'] - 0.3, 0.5)
        if VERT:
            stat_card(cv, 90, 860, 530, 1180, '2023 年产量', '132.5', '万吨', o2 * oa, COPPER, 74, COPG, '二十五年来最低')
            stat_card(cv, 550, 860, 990, 1180, '每磅铜的成本 vs 2010 年', '×2+', '', o2 * ob, RED, 84, REDG, '翻了一倍多')
        else:
            stat_card(cv, 980, 300, 1780, 540, '2023 年产量', '132.5', '万吨', o2 * oa, COPPER, 80, COPG, '二十五年来最低')
            stat_card(cv, 980, 580, 1780, 820, '每磅铜的成本 vs 2010 年', '×2+', '', o2 * ob, RED, 90, REDG, '翻了一倍多')
        source(cv, '路透（2024）；标普全球（2023-09）；Codelco 年报', o2)


def sc_drift(cv, t):
    """b5：今天排在前面的矿，采着采着，也会退到后面"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b5') - 0.3, T('b5') + 0.4))
    q_nav(cv, 1, a, done=(0,))
    label(cv, '资源好，不等于永远便宜', W / 2, P(380, 220), 44, WHITE, a, 'sans_black')
    box = qbox('full') if not VERT else (210, 560, 990, 1150)
    kb = ease(lin(t, HIT['back'] - 1.6, HIT['back'] + 0.6))
    # 队首那根（铜矿，换成铜色）变高、往后挪：重新排序
    c_new = 3 + (48 - 3) * kb
    bars = [b for b in QD[1:]]; me = (7, c_new, 'f')
    bars = sorted(bars + [me], key=lambda b: b[1])
    idx = bars.index(me)
    cols = {idx: COPPER}
    queue(cv, t, box, a, bars=bars, price=QNEED, rent=1.0, hl=idx, cols=cols, plabel='价格')
    axis_labels(cv, box, a, '成本')
    g = qgeom(box, bars)
    label(cv, '今天的你', max((g[idx][0] + g[idx][1]) / 2, box[0] + 70), ypx(box, QNEED) - 38, 26, COPPER, a, 'sans_black')
    oy = ease(lin(t, HIT['years'] - 0.5, HIT['years']))
    label(cv, '第二个问题要看：你的便宜，还剩多少年', W / 2, P(1250, 900), 34, GOLD, oy * a, 'sans_black')
    source(cv, '示意：品位下降，单位成本上升，排名往后退', a * 0.9)


# ═══════════════════════════ 04 · 第三问：好处拿得住吗？ ═══════════════════════════
def sc_panama(cv, t):
    """c1–c4：巴拿马铜矿——合同、抗议、违宪、停产、谈判"""
    bg(cv, t, (0.07, 0.06, 0.06))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    label(cv, '资源埋在地下，地下的东西往往不完全属于你', W / 2 if VERT else GXC, P(340, 200), P(30, 28), WHITE, a * reveal(t, 'c1', '资源埋在地下'), 'sans_black')
    tp = WT('c3', '引发了全国性的抗议')
    ph = 'protest1' if has('protest1') else ''
    x2 = ease(lin(t, tp - 0.6, tp - 0.1)) if ph else 0.0
    om = a * reveal(t, 'c2', '巴拿马')
    kk1 = media_box(cv, t, T('c2') - 0.3, vpick('panama_v'), ('panama1', 'panama2', 'copper'), om * fo(x2), box=P((90, 400, 990, 780), MB),
                    edge=COPPER, sat=0.85, gain=0.95)
    if ph: media_box(cv, t, tp, None, (ph,), om * fi(x2), box=P((90, 400, 990, 780), MB), edge=RED, sat=0.85, gain=0.95)
    cred(cv, [kk1] if x2 < 0.5 else [ph], om)
    if VERT: gx0, gy0 = 90, 830
    else: gx0, gy0 = 980, 270
    # 三个数字（c2）→ 时间线（c3–c4）
    x3 = ease(lin(t, T('c3') - 0.5, T('c3') - 0.1)); o1 = om * fo(x3); o2 = a * fi(x3)
    if o1 > 0.003:
        items = (('投资约', '100', '亿美元', HIT['inv100']), ('2022 年约占全球产量', '1.5', '%', WT('c2', '百分之一点五')),
                 ('第一量子矿业的收入', '约 40', '%', HIT['fq40']))
        for i, (k_, n, u, ts) in enumerate(items):
            o = ease(lin(t, ts - 0.4, ts + 0.1)) * o1
            if VERT: stat_card(cv, 90 + i * 305, 830, 380 + i * 305, 1120, k_, n, u, o, COPPER, 58, COPG)
            else: stat_card(cv, 980, 260 + i * 190, 1780, 430 + i * 190, k_, n, u, o, COPPER, 64, COPG)
        label(cv, '加拿大第一量子矿业 · 巴拿马铜矿', W / 2 if VERT else GXC, P(1180, 870), 26, GREY, o1, 'sans_bold')
    if o2 > 0.003:
        ev = (('2023 年', '政府和公司签下新合同', WHITE, T('c3')), ('10–11 月', '全国性的抗议', AMBER, tp),
              ('2023-11-28', '最高法院：新合同违宪 · 停产', RED, HIT['unconst']), ('2026 年 11 月', '政府宣布开始谈判', SKY, HIT['talk']),
              ('至今', '能不能复产，还没有定论', GREY, WT('c3', '能不能复产')))
        for i, (d, s_, c, ts) in enumerate(ev):
            o = ease(lin(t, ts - 0.4, ts + 0.1)) * o2
            if VERT: y = 850 + i * 76; xn = 310
            else: y = 290 + i * 100; xn = 1200
            node(cv, xn, y, 10, c, o, glow=0.6)
            label(cv, d, xn - 25, y, 26, c, o, 'sans_black', anchor='r')
            label(cv, s_, xn + 30, y, 30, WHITE if c != GREY else GREY, o, 'sans_black', anchor='l')
        og = ease(lin(t, HIT['gov'] - 0.5, HIT['gov'])) * a
        if og > 0.003:
            label(cv, '采矿的权利，是政府给的；政府也能收回，或者改条件', W / 2 if VERT else GXC, P(1225, 830), P(28, 28), GOLD, og, 'sans_black')
    source(cv, '路透（2023）；巴拿马最高法院（2023-11-28）；Canadian Mining Journal（2026-11）', a)


def sc_split(cv, t):
    """c5–c6：一桶油的分账——资源使用费（油价越高费率越高）+ 上游所得税 50%"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('c5') - 0.3, T('c5') + 0.4))
    q_nav(cv, 2, a, done=(0, 1))
    label(cv, '就算权利稳稳当当，好处也要分', W / 2 if VERT else GXC, P(340, 200), 36, WHITE, a, 'sans_black')
    if VERT: x0, x1, y = 110, 970, 620
    else: x0, x1, y = 980, 1800, 420
    if not VERT:
        kk = media_box(cv, t, T('c5') - 0.3, vpick('aramco_v'), ('aramco2', 'aramco1', 'tanker'), a, box=(80, 200, 900, 760), edge=GOLD, sat=0.85, gain=0.95)
        cred(cv, [kk], a)
    label(cv, '沙特阿美：一桶油卖出的钱（示意）', (x0 + x1) / 2, y - 80, 28, GREY, a, 'sans_bold')
    # 整根条 = 油价
    L = layer(); rect(L, x0, y - 40, x1, y + 40, r=10); fill(cv, L, (0.22, 0.20, 0.17), 0.9 * a)
    # 成本：很薄一段（3 美元）
    wc = (x1 - x0) * 0.05
    L = layer(); rect(L, x0, y - 40, x0 + wc, y + 40, r=8); fill(cv, L, GREY, 0.9 * a)
    label(cv, '开采成本', x0 + 10, y + 74, 22, GREY, a, 'sans_bold', anchor='l')
    kr = ease(lin(t, HIT['royalty'] - 0.4, HIT['higher'] + 0.4))
    # 资源使用费：随油价递增（15% → 边际 45%），先画成约 20%
    wr = (x1 - x0) * 0.20 * kr
    if kr > 0.003:
        L = layer(); rect(L, x0 + wc, y - 40, x0 + wc + wr, y + 40, r=4); fill(cv, L, AMBER, 0.9 * a)
        label(cv, '资源使用费', x0 + wc + wr / 2, y - 0, 24, INK, a * ease(lin(kr, 0.7, 1.0)), 'sans_black')
    kt = ease(lin(t, HIT['tax50'] - 0.5, HIT['tax50'] + 0.3))
    rest = (x1 - x0) - wc - (x1 - x0) * 0.20
    wt = rest * 0.5 * kt
    if kt > 0.003:
        L = layer(); rect(L, x0 + wc + wr, y - 40, x0 + wc + wr + wt, y + 40, r=4); fill(cv, L, RED, 0.85 * a)
        kl = ease(lin(kt, 0.7, 1.0))
        label(cv, '所得税 50%', x0 + wc + wr + wt / 2, y, 26, WHITE, a * kl, 'sans_black')
        label(cv, '留在公司', x1 - rest * 0.25, y, 26, GOLD, a * kl, 'sans_black')
    # 费率阶梯
    ok_ = ease(lin(t, WT('c5', '油价越高') - 0.4, WT('c5', '油价越高') + 0.3))
    if VERT: sy = 820; sx0, sx1 = 160, 920
    else: sy = 600; sx0, sx1 = 1010, 1770
    if ok_ > 0.003:
        label(cv, '资源使用费率（2020 年起）', (sx0 + sx1) / 2, sy, 26, GREY, ok_ * a, 'sans_bold')
        rows = (('布伦特油价 70 美元以下', '15%'), ('70–100 美元之间的部分', '45%'))
        for i, (k_, v) in enumerate(rows):
            yy = sy + 60 + i * 64
            label(cv, k_, sx0, yy, 28, WHITE, ok_ * a, 'sans_black', anchor='l')
            label(cv, v, sx1, yy, 34, AMBER, ok_ * a, 'oswald', anchor='r')
    os_ = ease(lin(t, HIT['state'] - 0.5, HIT['state'])) * a
    if VERT:
        big(cv, '便宜的油，很大一块先归了国家', W / 2, 1080, 40, a=os_, color=WHITE, glow=0.2)
    else:
        big(cv, '便宜的油，很大一块先归了国家', GXC, 800, 36, a=os_, color=WHITE, glow=0.2)
    ow = reveal(t, 'c6', '要看两件事') * a
    if VERT:
        chip(cv, '权利稳不稳', 300, 1200, ow, QCOL[2], 30); chip(cv, '好处有多少能留在公司', 700, 1200, ow * reveal(t, 'c6', '好处有多少'), QCOL[2], 30)
    else:
        chip(cv, '权利稳不稳', 1180, 880, ow, QCOL[2], 28); chip(cv, '好处有多少能留在公司', 1550, 880, ow * reveal(t, 'c6', '好处有多少'), QCOL[2], 28)
    source(cv, '沙特阿美 2023、2024 年年报：资源使用费按布伦特油价分档；上游所得税 50%', a)


# ═══════════════════════════ 05 · 钱，也是一种原料 ═══════════════════════════
def reservoir(cv, box, a, t, level, pipes, outflow=0.0, drain=0.0):
    """资金水库：左边几根进水管（各自的成本），右边一根出水管（贷款）；level 水位 0..1；drain 挤兑时的大口放水"""
    if a <= 0.003: return
    x0, y0, x1, y1 = box
    L = layer(); poly(L, [(x0, y0), (x0, y1), (x1, y1), (x1, y0)], 4); stroke_layer(cv, L, GREY, a, glow=0.2)
    lv = y1 - (y1 - y0 - 10) * clamp(level)
    if level > 0.005:
        L = layer(); rect(L, x0 + 6, lv, x1 - 6, y1 - 6, r=4); fill(cv, L, mix(BANKC, INK, 0.35), 0.85 * a)
        # 水面的波纹
        L = layer(); pts = [(x, lv + 4 * math.sin(x / 40 + t * 3)) for x in np.linspace(x0 + 8, x1 - 8, 30)]; poly(L, pts, 2)
        stroke_layer(cv, L, BANKC, a)
    for i, (name, cost, col, flow) in enumerate(pipes):
        py = y0 + 40 + i * (y1 - y0 - 80) / max(1, len(pipes) - 1)
        L = layer(); line(L, (x0 - 260, py), (x0 - 4, py), 10); stroke_layer(cv, L, mix(col, INK, 0.3), a * (0.4 + 0.6 * flow))
        if flow > 0.02:
            L = layer()
            for j in range(4):
                u = (t * 0.6 + j / 4) % 1.0; circle(L, (x0 - 260 + 250 * u, py), 6, fill=True)
            fill(cv, L, col, a * flow)
        label(cv, name, x0 - 270, py - 36, 24, col, a, 'sans_black', anchor='l')
        label(cv, cost, x0 - 270, py + 34, 22, GREY, a, 'sans_bold', anchor='l')
    yo = y1 - 50
    L = layer(); line(L, (x1 + 4, yo), (x1 + 200, yo), 10); stroke_layer(cv, L, mix(GOLD, INK, 0.3), a * (0.4 + 0.6 * outflow))
    if outflow > 0.02:
        L = layer()
        for j in range(4):
            u = (t * 0.6 + j / 4) % 1.0; circle(L, (x1 + 10 + 190 * u, yo), 6, fill=True)
        fill(cv, L, GOLD, a * outflow)
    if drain > 0.003:
        L = layer(); rect(L, x0 + (x1 - x0) * 0.3, y1 - 4, x0 + (x1 - x0) * 0.7, y1 + 90 * drain, r=6); fill(cv, L, RED, 0.7 * a * drain)


def sc_bank(cv, t):
    """d1–d2：银行吸收存款再贷出去，赚中间这一截；存款越便宜越靠前；巴菲特讲富国银行"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('d1') - 0.3, T('d1') + 0.4))
    label(cv, '资源不只埋在地下', W / 2 if VERT else 1380, P(320, 180), 40, WHITE, a, 'sans_black')
    td2 = T('d2') - 0.3
    x2 = ease(lin(t, td2 - 0.5, td2)); o1 = a * fo(x2); o2 = a * fi(x2)
    if o1 > 0.003:
        if VERT: box = (400, 470, 720, 760)
        else: box = (560, 300, 900, 620)
        kin = ease(lin(t, HIT['deposit'] - 0.3, HIT['deposit'] + 1.0))
        pipes = (('活期存款', '利息最低', TEAL, kin), ('定期存款', '利息更高', BANKC, kin), ('市场借款', '更贵、也更不稳', OIL, kin * 0.6))
        reservoir(cv, box, o1, t, 0.25 + 0.5 * kin, pipes, outflow=reveal(t, 'd1', '再贷给企业和个人'))
        label(cv, '贷款', box[2] + 100, box[3] - 90, 26, GOLD, o1 * reveal(t, 'd1', '再贷给企业和个人'), 'sans_black')
        # 利差：两根柱子
        osp = ease(lin(t, HIT['spread'] - 0.6, HIT['spread'] + 0.2))
        if VERT: bx, by = 300, 1180; bx2 = 640
        else: bx, by = 1200, 820; bx2 = 1540
        for (x, h, n, c) in ((bx, 120, '付给储户的利息', TEAL), (bx2, 300, '收到的贷款利息', GOLD)):
            o = o1 * ease(lin(t, WT('d1', '收的利息') - 0.4 + (0.3 if c == TEAL else 0), WT('d1', '收的利息') + 0.2 + (0.3 if c == TEAL else 0)))
            L = layer(); rect(L, x - 80, by - h, x + 80, by, r=8); fill(cv, L, mix(c, INK, 0.25), 0.9 * o)
            label(cv, n, x, by + 40, 24, c, o, 'sans_bold')
        if osp > 0.003:
            L = layer(); rect(L, bx2 - 80, by - 300, bx2 + 80, by - 120, r=6); fill(cv, L, WHITE, 0.25 * osp * o1)
            L = layer(); xx = bx - 80
            while xx < bx2 + 80: line(L, (xx, by - 120), (min(xx + 12, bx2 + 80), by - 120), 2); xx += 24
            stroke_layer(cv, L, WHITE, 0.7 * osp * o1)
            label(cv, '中间这一截：银行赚的', (bx + bx2) / 2 + 200, by - 210, 28, WHITE, osp * o1, 'sans_black') if VERT else \
                label(cv, '中间这一截：银行赚的', (bx + bx2) / 2, by - 350, 26, WHITE, osp * o1, 'sans_black')
        of = reveal(t, 'd1', '存款越便宜') * o1
        label(cv, '存款越便宜，银行在队伍里站得越靠前', W / 2 if VERT else 1380, P(880, 250), 32, GOLD, of, 'sans_black')
    if o2 > 0.003:
        if VERT: pb = (90, 400, 540, 900)
        else: pb = (80, 200, 640, 760)
        pic(cv, 'buffett_2015', pb[0], pb[1], pb[2], pb[3], o2, 1.0, cy=0.3, edge=GOLD, sat=0.8, gain=0.95)
        caption(cv, 'buffett_2015', pb[0], pb[3], o2)
        kw = thumb(cv, ('wf1', 'wf2'), P(560, 700), P(400, 200), P(990, 1100), P(650, 440), o2, edge=GOLD)
        if VERT: qx0, qy0, qx1 = 90, 960, 990
        else: qx0, qy0, qx1 = 700, 480, 1840
        rv = lin(t, HIT['lowcost'] - 0.8, WT('d2', '附带收入', end=True))
        quote_card(cv, '巴菲特谈富国银行（2009，《财富》）', ['它的秘诀：低成本的存款，', '加上从客户那里源源不断来的', '各种附带收入'],
                   qx0, qy0, qx1, o2, 36 if VERT else 34, GOLD, reveal=rv)
        cred(cv, ['buffett_2015'] + ([kw] if kw else []), o2)


def sc_svb(cv, t):
    """d3：硅谷银行——存款集中、近九成无保险，一天被要求取走 420 亿美元，第二天被接管"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('d3') - 0.3, T('d3') + 0.4))
    label(cv, '便宜的钱，也可能说走就走', W / 2 if VERT else GXC, P(320, 190), 38, WHITE, a, 'sans_black')
    kk = media_box(cv, t, T('d3') - 0.3, vpick('svb_v'), ('svb1', 'svb2'), a * reveal(t, 'd3', '硅谷银行'), box=P((90, 380, 990, 760), MB),
                   edge=RED, sat=0.8, gain=0.92)
    cred(cv, [kk], a)
    if VERT: gx, gy = W / 2, 820
    else: gx, gy = GXC, 280
    ou = reveal(t, 'd3', '科技公司和创投基金') * a
    label(cv, '存款大多来自科技公司和创投基金', gx, gy, 30, WHITE, ou, 'sans_black')
    oi = ease(lin(t, HIT['unins'] - 0.4, HIT['unins'] + 0.6))
    if VERT: bx0, bx1, by = 150, 930, 900
    else: bx0, bx1, by = 1000, 1760, 360
    label(cv, '超出存款保险额度的存款：约 88%（2022 年末）', gx, by - 0, 26, GREY, oi * a, 'sans_bold')
    hbar(cv, bx0, by + 50, bx1, 0.88 * oi, RED, a * ou)
    # 水库被抽空
    ok_ = ease(lin(t, HIT['run420'] - 0.5, HIT['run420'] + 1.2))
    if VERT: box = (400, 1010, 700, 1200)
    else: box = (1220, 480, 1560, 720)
    if ou > 0.003:
        reservoir(cv, box, a * ou, t, 0.85 * (1 - 0.75 * ok_), (('存款', '', BANKC, 1 - ok_),), drain=ok_)
    s_, o4 = pop(t, HIT['run420'] - 0.3, 0.5)
    if VERT:
        label(cv, '2023-03-09 · 一天之内', 845, 1012, 24, GREY, o4 * a, 'sans_bold')
        stat(cv, 845, 1072, '420', '亿美元', o4 * a, col=RED, size=70, usize=30, grad=REDG)
    else:
        label(cv, '2023-03-09 · 一天之内', 1700, 540, 24, GREY, o4 * a, 'sans_bold')
        stat(cv, 1700, 610, '420', '亿美元', o4 * a, col=RED, size=70, usize=30, grad=REDG)
    oz = ease(lin(t, HIT['seized'] - 0.5, HIT['seized'])) * a
    label(cv, '第二天：被监管部门接管', gx, P(1250, 820), 34, RED, oz, 'sans_black')
    source(cv, '美国联邦储备委员会《硅谷银行监管复盘》（2023-04）；加州金融保护与创新局接管令（2023-03-10）', a)


def sc_rock(cv, t):
    """d4：北岩银行——钱大多从市场借来，市场一冻结就挤兑"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('d4') - 0.3, T('d4') + 0.4))
    label(cv, '还有一种钱，本来就不是存来的', W / 2 if VERT else GXC, P(320, 190), 36, WHITE, a, 'sans_black')
    tq = HIT['queue2']
    x2 = ease(lin(t, tq - 0.8, tq - 0.3)) if has('nrock1') else 0.0
    kb = media_box(cv, t, T('d4') - 0.3, None, ('boe1', 'nrock2'), a * fo(x2), box=P((90, 380, 990, 760), MB), edge=OIL, sat=0.8, gain=0.92)
    if has('nrock1'): media_box(cv, t, tq, None, ('nrock1',), a * fi(x2), box=P((90, 380, 990, 760), MB), edge=RED, sat=0.8, gain=0.92)
    cred(cv, [kb] if x2 < 0.5 else ['nrock1'], a)
    if VERT: cx, cy, r = 290, 1010, 120; tx = 490
    else: cx, cy, r = 1150, 500, 150; tx = 1360
    ob = reveal(t, 'd4', '英国北岩银行') * a
    label(cv, '英国北岩银行（2007 年 6 月）的钱从哪来', W / 2 if VERT else GXC, P(830, 270), 28, GREY, ob, 'sans_bold')
    if ob > 0.003:
        k = ease(lin(t, HIT['borrow'] - 0.6, HIT['borrow'] + 0.6))
        ring(cv, (cx, cy), r, 1.0 * k, OIL, ob, 40)
        L = layer(); arc(L, (cx, cy), r, 0, 360 * 0.27 * k, 40); stroke_layer(cv, L, TEAL, ob, glow=0.5)
        label(cv, '27%', cx, cy, 44, TEAL, ob * k, 'oswald')
        label(cv, '零售存款：约 27%', tx, cy - 50, 28, TEAL, ob * k, 'sans_black', anchor='l')
        label(cv, '其余：大多从金融市场借来', tx, cy + 10, 28, OIL, ob * k, 'sans_black', anchor='l')
    of = ease(lin(t, HIT['freeze'] - 0.4, HIT['freeze'] + 0.2)) * a
    oq = ease(lin(t, HIT['queue2'] - 0.4, HIT['queue2'] + 0.2)) * a
    if VERT: ys = (1200, 1252)
    else: ys = (700, 760)
    label(cv, '市场一冻结 → 向英格兰银行求援', W / 2 if VERT else GXC, ys[0], 30, OIL, of, 'sans_black')
    label(cv, '储户排起长队：英国一百多年来第一次银行挤兑', W / 2 if VERT else GXC, ys[1], 28, RED, oq, 'sans_black')
    source(cv, 'Shin（2009）；英格兰银行；上一次英国银行挤兑在 1866 年', a)


def sc_bank3(cv, t):
    """d5：银行的原料，同样过三个问题"""
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('d5') - 0.3, T('d5') + 0.3))
    label(cv, '银行的原料，同样要过三个问题', W / 2, P(360, 200), 40, WHITE, a, 'sans_black')
    rows = (('比别人便宜多少？', '存款成本在同行里排第几'), ('便宜的存款，会不会搬家？', '活期会不会变成定期、搬去别处'),
            ('储户够不够分散？', '一有风吹草动，会不会一起跑'))
    for i, (q, d) in enumerate(rows):
        s, o = pop(t, HIT['bask%d' % i] - 0.25, 0.45); col = QCOL[i]
        if VERT: x0, y0, x1, y1 = 100, 470 + i * 240, 980, 670 + i * 240
        else: x0, y0, x1, y1 = 140 + i * 560, 340, 660 + i * 560, 700
        card(cv, x0, y0, x1, y1, mix(col, INK, 0.86), 0.92 * o, col, glow=0.5)
        if VERT:
            label(cv, '①②③'[i], x0 + 60, (y0 + y1) / 2, 56, col, o, 'sans_black')
            label(cv, q, x0 + 120, y0 + 70, 40, WHITE, o, 'sans_black', anchor='l')
            label(cv, d, x0 + 120, y0 + 140, 28, col, o, 'sans_bold', anchor='l')
        else:
            label(cv, '①②③'[i], (x0 + x1) / 2, y0 + 70, 56, col, o, 'sans_black')
            quote_block(cv, wrap(q, 9), (x0 + x1) / 2, y0 + 170, 36, o, 'sans_black', WHITE, 1.3, anchor='c')
            label(cv, d, (x0 + x1) / 2, y1 - 50, 24, col, o, 'sans_bold')


# ═══════════════════════════ 06 · 中国考题 ═══════════════════════════
def scorecard2(cv, t, x0, y0, rows, a, w=900, mx=330, rh=96):
    card(cv, x0, y0, x0 + w, y0 + 40 + rh * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 20 + rh / 2 + i * rh; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 34, y, 30, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 40)
            label(cv, note_, x0 + mx + 46, y, 24, GREY, o, 'sans_med', anchor='l')


def sc_zijin(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '中国考题 ①', W / 2 if VERT else GXC, P(300, 160), 30, GREY, a, 'sans_bold')
    big(cv, '紫金矿业', W / 2 if VERT else GXC, P(370, 225), 60, a=a, grad=COPG, glow=0.4)
    kk = media_box(cv, t, T('g1') - 0.3, vpick('zijin_v'), ('zijin1', 'zijin2', 'chuqui1'), a, box=P((90, 430, 990, 745), MB), edge=COPPER,
                   sat=0.85, gain=0.95)
    cred(cv, [kk], a)
    rows = (('① 便宜多少', '✓', '成本约为铜价的三分之一', HIT['pass0']), ('② 便宜多久', '✓', '铜储量够采五十多年', HIT['pass1']),
            ('③ 拿得住吗', '?', '海外 17 国 · 卡莫阿涌水', HIT['q0']))
    if VERT: sx, sy, sw = 90, 785, 900
    else: sx, sy, sw = 980, 300, 860
    # 每题的细节（同一位置轮换）
    det = ((T('g2'), 'g2'), (T('g3'), 'g3'), (T('g4'), 'g4'), (HIT['q0'] + 0.6, None))
    if VERT: dy0 = 1150
    else: dy0 = 680
    for i, (ts, lid) in enumerate(det[:3]):
        te = det[i + 1][0]
        o = ease(lin(t, ts - 0.1, ts + 0.3)) * (1 - ease(lin(t, te - 0.5, te - 0.1))) * a
        if o <= 0.003: continue
        if i == 0:
            if VERT:
                label(cv, '2025 年 · 每吨矿产铜营业成本', 320, dy0 - 30, 22, GREY, o, 'sans_bold')
                stat(cv, 320, dy0 + 40, '2.5', '万元', o, col=COPPER, size=64, usize=28)
                label(cv, '伦敦铜价（年均）', 760, dy0 - 30, 22, GREY, o * reveal(t, 'g2', '伦敦铜价'), 'sans_bold')
                stat(cv, 760, dy0 + 40, '7.1', '万元', o * reveal(t, 'g2', '伦敦铜价'), col=GOLD, size=64, usize=28)
                label(cv, '约 9,900 美元/吨', 760, dy0 + 100, 22, GREY, o * reveal(t, 'g2', '伦敦铜价'), 'sans_med')
            else:
                hbar(cv, 1080, dy0, 1760, 2.5 / 7.1, COPPER, o, 40); hbar(cv, 1080, dy0 + 70, 1760, 1.0 * reveal(t, 'g2', '伦敦铜价'), GOLD, o, 40)
                label(cv, '成本 2.5 万', 1060, dy0, 24, COPPER, o, 'sans_black', anchor='r')
                label(cv, '铜价 7.1 万', 1060, dy0 + 70, 24, GOLD, o * reveal(t, 'g2', '伦敦铜价'), 'sans_black', anchor='r')
        elif i == 1:
            label(cv, '2025 年底铜储量（证实 + 可信）', W / 2 if VERT else 1410, dy0 - 30, 24, GREY, o, 'sans_bold')
            stat(cv, (W / 2 - 120) if VERT else 1290, dy0 + 40, '5,661', '万吨', o, col=COPPER, size=64, usize=28)
            label(cv, '÷ 108.5 万吨/年 ≈ 52 年', (W / 2 + 230) if VERT else 1640, dy0 + 40, 26, WHITE, o, 'sans_black')
        elif i == 2:
            label(cv, '刚果（金）卡莫阿-卡库拉（紫金持股约 39.6%）', W / 2 if VERT else 1410, dy0 - 30, 24, GREY, o, 'sans_bold')
            label(cv, '2025 年 5 月矿震涌水 → 全年产量指引下调近三成', W / 2 if VERT else 1410, dy0 + 30, 28, RED, o * reveal(t, 'g4', '引发涌水'), 'sans_black')
            label(cv, '52–58 万吨 → 37–42 万吨', W / 2 if VERT else 1410, dy0 + 85, 26, WHITE, o * reveal(t, 'g4', '近三成'), 'sans_bold')
    scorecard2(cv, t, sx, sy, rows, a, w=sw, mx=P(260, 250), rh=P(84, 96))
    source(cv, '紫金矿业 2025 年年报；艾芬豪矿业公告（2025）；伦敦金属交易所年均价', a)


def sc_cmb(cv, t):
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    tg8 = T('g8') - 0.3
    x2 = ease(lin(t, tg8 - 0.5, tg8)); o1 = a * fo(x2); o2 = a * fi(x2)
    if o1 > 0.003:
        label(cv, '中国考题 ②', W / 2 if VERT else GXC, P(300, 160), 30, GREY, o1, 'sans_bold')
        big(cv, '招商银行', W / 2 if VERT else GXC, P(370, 225), 60, a=o1, grad=BLUEG, glow=0.4)
        kk = media_box(cv, t, T('g5') - 0.3, vpick('cmb_v'), ('cmb1', 'cmb2'), o1, box=P((90, 430, 990, 745), MB), edge=BANKC, sat=0.85, gain=0.95)
        cred(cv, [kk], o1)
        rows = (('① 便宜多少', '✓', '存款成本 1.17% · 净息差 1.87%', HIT['pass2']), ('② 便宜多久', '?', '活期占比：六成三 → 五成二', HIT['q1']),
                ('③ 拿得住吗', '✓', '两亿多零售客户，很分散', HIT['pass3']))
        if VERT: sx, sy, sw = 90, 785, 900
        else: sx, sy, sw = 980, 300, 860
        scorecard2(cv, t, sx, sy, rows, o1, w=sw, mx=P(260, 250), rh=P(84, 96))
        dy0 = P(1150, 680)
        det = ((T('g5'), 0), (T('g6'), 1), (T('g7'), 2), (tg8, 3))
        for i in range(3):
            ts, te = det[i][0], det[i + 1][0]
            o = ease(lin(t, ts - 0.1, ts + 0.3)) * (1 - ease(lin(t, te - 0.5, te - 0.1))) * o1
            if o <= 0.003: continue
            cx = W / 2 if VERT else 1410
            if i == 0:
                fa, fb = xfade(t, WT('g5', '净息差'), 0.6)
                o_a = o * fa; o_b = o * fb
                if o_a > 0.003:
                    label(cv, '2025 年 · 客户存款平均成本率', cx - P(230, 220), dy0 - 30, 22, GREY, o_a, 'sans_bold')
                    stat(cv, cx - P(230, 220), dy0 + 36, '1.17', '%', o_a, col=BANKC, size=64, usize=30)
                    label(cv, '零售活期', cx + P(230, 220), dy0 - 30, 22, GREY, o_a * reveal(t, 'g5', '零售活期'), 'sans_bold')
                    stat(cv, cx + P(230, 220), dy0 + 36, '0.07', '%', o_a * reveal(t, 'g5', '零售活期'), col=TEAL, size=64, usize=30)
                    label(cv, '一百块钱放一年，只付七分钱利息', cx, dy0 + 100, 24, WHITE, o_a * reveal(t, 'g5', '相当于'), 'sans_bold')
                if o_b > 0.003:
                    label(cv, '净息差：招行', cx - P(230, 220), dy0 - 30, 22, GREY, o_b, 'sans_bold')
                    stat(cv, cx - P(230, 220), dy0 + 36, '1.87', '%', o_b, col=BANKC, size=64, usize=30)
                    label(cv, '全国商业银行平均', cx + P(230, 220), dy0 - 30, 22, GREY, o_b, 'sans_bold')
                    stat(cv, cx + P(230, 220), dy0 + 36, '1.42', '%', o_b, col=GREY, size=64, usize=30)
            elif i == 1:
                label(cv, '活期存款占比（期末余额自算）', cx, dy0 - 34, 22, GREY, o, 'sans_bold')
                for j, (yr, v) in enumerate((('2022 年末', 0.63), ('2024 年末', 0.52))):
                    yy = dy0 + 14 + j * 56; kv_ = ease(lin(t, T('g6') + 1.5 * j + 1.0, T('g6') + 1.5 * j + 2.0)) if j == 0 else reveal(t, 'g6', '二零二四年末')
                    label(cv, yr, cx - P(320, 300), yy, 24, WHITE, o, 'sans_bold', anchor='l')
                    hbar(cv, cx - P(170, 150), yy, cx + P(250, 230), v * kv_, TEAL if j == 0 else AMBER, o, 32)
                    label(cv, '%d%%' % round(v * 100), cx + P(330, 310), yy, 26, TEAL if j == 0 else AMBER, o * kv_, 'oswald')
            elif i == 2:
                label(cv, '2025 年末零售客户', cx - P(200, 200), dy0 - 30, 22, GREY, o, 'sans_bold')
                stat(cv, cx - P(200, 200), dy0 + 36, '2.24', '亿户', o, col=TEAL, size=64, usize=28)
                label(cv, '对比：硅谷银行', cx + P(220, 220), dy0 - 30, 22, GREY, o, 'sans_bold')
                label(cv, '挤在科技、创投一个圈子', cx + P(220, 220), dy0 + 30, 24, RED, o, 'sans_black')
        source(cv, '招商银行 2025、2024、2022 年年报；国家金融监督管理总局（2025 年四季度）', o1)
    if o2 > 0.003:
        big(cv, '体检结果', W / 2, P(360, 190), 56, a=o2, grad=GOLDG, glow=0.4)
        rows = (('紫金矿业', '✓ ✓ ?', '要盯：海外矿山的权利和运营', COPPER, ('zijin1', 'zijin2'), '紫金要盯的'),
                ('招商银行', '✓ ? ✓', '要盯：便宜的存款还能留下多少', BANKC, ('cmb1', 'cmb2'), '招行要盯的'))
        for i, (n, mk, d, col, ks, w_) in enumerate(rows):
            if VERT: x0, y0, x1, y1 = 90, 470 + i * 330, 990, 740 + i * 330
            else: x0, y0, x1, y1 = 120 + i * 860, 300, 940 + i * 860, 700
            o = o2 * ease(lin(t, tg8 + 0.6 * i, tg8 + 0.6 * i + 0.5))
            card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
            if VERT:
                thumb(cv, ks, x1 - 250, y0 + 20, x1 - 20, y1 - 20, o, edge=col)
                label(cv, n, x0 + 40, y0 + 70, 42, WHITE, o, 'sans_black', anchor='l')
                label(cv, mk, x0 + 40, y0 + 145, 38, col, o, 'sans_black', anchor='l')
                label(cv, d, x0 + 40, y0 + 215, 26, WHITE, o * reveal(t, 'g8', w_), 'sans_bold', anchor='l')
            else:
                thumb(cv, ks, x0 + 20, y0 + 20, x1 - 20, y0 + 200, o, edge=col)
                label(cv, n, (x0 + x1) / 2, y0 + 250, 42, WHITE, o, 'sans_black')
                label(cv, mk, (x0 + x1) / 2, y0 + 310, 36, col, o, 'sans_black')
                label(cv, d, (x0 + x1) / 2, y0 + 360, 26, WHITE, o * reveal(t, 'g8', w_), 'sans_bold')
        label(cv, '我们只陈述事实，判断留给你', W / 2, P(1200, 790), 32, GREY, o2 * reveal(t, 'g8', '我们只陈述事实'), 'sans_bold')


# ═══════════════════════════ 07 · 队伍也会重新排 ═══════════════════════════
def sc_fail(cv, t):
    """f1：两种失效"""
    bg(cv, t, (0.07, 0.06, 0.06))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    big(cv, '资源和资金的优势，也会失效', W / 2, P(340, 200), 44, a=a, color=WHITE, glow=0.2)
    rows = (('①', '后面来了更便宜的人', '新的矮柱子插进队伍', HIT['fail1']), ('②', '整条队伍的价格，掉下来了', '价格线往下掉', HIT['fail2']))
    for i, (n, s_, d, ts) in enumerate(rows):
        s, o = pop(t, ts - 0.4, 0.45); o *= a
        if VERT: x0, y0, x1, y1 = 90, 450 + i * 420, 990, 820 + i * 420
        else: x0, y0, x1, y1 = 120 + i * 860, 300, 940 + i * 860, 800
        card(cv, x0, y0, x1, y1, mix(RED, INK, 0.9), 0.92 * o, RED, glow=0.4)
        label(cv, n + ' ' + s_, (x0 + x1) / 2, y0 + 60, 34, WHITE, o, 'sans_black')
        # 小队伍示意
        mb = (x0 + 120, y0 + 110, x1 - 120, y1 - 70)
        if i == 0:
            bars = [(1, c, 'm') for c in (10, 20, 30, 45, 60, 80)]
            k_ = ease(lin(t, ts, ts + 1.0)); bars2 = sorted(bars + [(1, 26, 's')], key=lambda b: b[1]) if k_ > 0.5 else bars
            queue(cv, t, mb, o, bars=bars2, ymax=90, axis=True, price=60 if k_ < 0.5 else 45, plabel=None, cols={i_: OIL for i_, b in enumerate(bars2) if b[2] == 's'})
        else:
            bars = [(1, c, 'm') for c in (10, 20, 30, 45, 60, 80)]
            k_ = ease(lin(t, ts, ts + 1.0))
            queue(cv, t, mb, o, bars=bars, ymax=90, axis=True, price=62 - 22 * k_, rent=1.0, plabel=None, pcol=RED if k_ > 0.5 else GOLD)
        label(cv, d, (x0 + x1) / 2, y1 - 34, 26, GREY, o, 'sans_bold')


def sc_shale2(cv, t):
    """f2–f3：页岩革命——美国产量猛增，页岩插进队伍，最贵的那批用不上，油价跌；OPEC 不减产"""
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f2') - 0.3, T('f2') + 0.4))
    tf3 = T('f3') - 0.3
    x2 = ease(lin(t, tf3 - 0.5, tf3)); o1 = a * fo(x2); o2 = a * fi(x2)
    if o1 > 0.003:
        label(cv, '① 后面来了更便宜的人：页岩革命', W / 2 if VERT else GXC, P(320, 190), 34, OIL, o1, 'sans_black')
        kk = media_box(cv, t, T('f2') - 0.3, vpick('frack_v'), ('frack2', 'frack1', 'pump3'), o1, box=P((90, 380, 990, 760), MB),
                       edge=OIL, sat=0.8, gain=0.92)
        cred(cv, [kk], o1)
        if VERT: bx = (170, 860, 930, 1190)
        else: bx = (1040, 330, 1780, 760)
        label(cv, '美国原油产量（万桶/日）', bx[0], bx[1] - 30, 24, GREY, o1, 'sans_bold', anchor='l')
        L = layer(); line(L, (bx[0], bx[3]), (bx[2], bx[3]), 3); stroke_layer(cv, L, GREY, 0.8 * o1)
        yrs = (2010, 2011, 2012, 2013, 2014); vals = (540, 565, 650, 745, 870)
        kp = lin(t, HIT['us54'] - 0.5, HIT['us87'] + 0.2)
        for j, (yr, v) in enumerate(zip(yrs, vals)):
            k_ = ease(clamp(kp * 5 - j))
            x = bx[0] + 50 + j * (bx[2] - bx[0] - 100) / 4; h = (bx[3] - bx[1] - 60) * v / 900 * k_
            L = layer(); rect(L, x - 44, bx[3] - h, x + 44, bx[3], r=6); fill(cv, L, mix(OIL, INK, 0.2), 0.9 * o1 * (k_ > 0.01))
            label(cv, str(yr), x, bx[3] + 30, 22, GREY, o1, 'oswald')
            if j in (0, 4): label(cv, str(v), x, bx[3] - h - 30, 30, OIL, o1 * k_, 'oswald')
        source(cv, '美国能源信息署（EIA）：2010 年初约 540 万桶/日，2014 年约 870 万桶/日（年度平均口径）', o1)
    if o2 > 0.003:
        x3 = ease(lin(t, HIT['opec'] - 0.9, HIT['opec'] - 0.4)); q1 = o2 * fo(x3); q2 = o2 * fi(x3)
        if q1 > 0.003:
            label(cv, '页岩油：比沙特的油贵，比原来队尾最贵的油便宜', W / 2 if VERT else GXC, P(320, 190), P(28, 30), WHITE, q1, 'sans_black')
            box = (210, 520, 990, 1150) if VERT else qbox('full')
            ki = ease(lin(t, HIT['insert'] - 0.6, HIT['insert'] + 0.8))
            base = [b for b in QD if b[2] != 's']
            new = [(9, 35, 's'), (7, 42, 's')]
            bars = sorted(base + ([(w_ * ki, c, g) for w_, c, g in new] if ki > 0.003 else []), key=lambda b: b[1])
            cols = {i_: OIL for i_, b in enumerate(bars) if b[2] == 's'}
            # 需求不变：价格落到新的队尾
            tot = sum(b[0] for b in bars); need = sum(b[0] for b in QD if b[1] <= QNEED)
            acc = 0; pnew = bars[-1][1]
            for b in bars:
                acc += b[0]
                if acc >= need - 1e-6: pnew = b[1]; break
            pr = QNEED + (pnew - QNEED) * ease(lin(t, HIT['unused'] - 0.3, HIT['unused'] + 0.8))
            queue(cv, t, box, q1, bars=bars, price=pr, rent=1.0, dead=ease(lin(t, HIT['unused'] - 0.3, HIT['unused'] + 0.6)), cols=cols, plabel='油价')
            axis_labels(cv, box, q1)
            label(cv, '最贵的那批就用不上了，油价跟着往下走', W / 2 if VERT else GXC, P(1250, 880), 32, OIL, q1 * reveal(t, 'f3', '最贵的那批'), 'sans_black')
            source(cv, '示意：柱宽 = 产量，柱高 = 每桶成本', q1 * 0.9)
        if q2 > 0.003:
            kk = media_box(cv, t, HIT['opec'] - 0.6, None, ('opec1', 'opec2'), q2, box=P((90, 380, 990, 740), MB), edge=OIL, sat=0.8, gain=0.92)
            cred(cv, [kk], q2)
            label(cv, '2014 年 11 月：石油输出国组织决定不减产', W / 2 if VERT else GXC, P(320, 190), 30, WHITE, q2, 'sans_black')
            if VERT: bx = (170, 830, 930, 1180)
            else: bx = (1040, 320, 1780, 760)
            pts = [(0.0, 105.7), (0.12, 98), (0.25, 80), (0.35, 66), (0.42, 50), (0.55, 59), (0.65, 48), (0.75, 45), (0.85, 37), (1.0, 26.68)]
            kp = ease(lin(t, HIT['opec'] - 0.2, HIT['p27'] + 0.2))
            P_ = pricechart(cv, bx, pts, q2, kp, OIL, zero=None, ymin=0, ymax=120)
            label(cv, '2014 年 7 月', bx[0], bx[3] + 30, 22, GREY, q2, 'sans_bold', anchor='l')
            label(cv, '2016 年 1 月', bx[2], bx[3] + 30, 22, GREY, q2, 'sans_bold', anchor='r')
            o1_ = reveal(t, 'f3', '一百美元以上') * q2; o2_ = ease(lin(t, HIT['p27'] - 0.4, HIT['p27'] + 0.1)) * q2
            label(cv, '105.7', bx[0] + 10, P_((0, 105.7))[1] - 36, 34, OIL, o1_, 'oswald', anchor='l')
            label(cv, '26.68', bx[2] - 10, P_((1, 26.68))[1] + 46, 40, RED, o2_, 'oswald', anchor='r')
            label(cv, '美国油价（WTI，美元/桶）', (bx[0] + bx[2]) / 2, bx[1] - 20, 24, GREY, q2, 'sans_bold')
            source(cv, '美国能源信息署（EIA）；加拿大能源监管局', q2)


def sc_yeb(cv, t):
    """f4：余额宝——储户的零钱有了别的去处"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('f4') - 0.3, T('f4') + 0.4))
    label(cv, '银行也一样', W / 2 if VERT else GXC, P(320, 190), 38, WHITE, a, 'sans_black')
    kk = media_box(cv, t, T('f4') - 0.3, vpick('pay_v'), ('alipay1', 'alipay2'), a, box=P((90, 380, 990, 740), MB), edge=SKY, sat=0.85, gain=0.95)
    cred(cv, [kk], a)
    if VERT: box = (440, 860, 740, 1120)
    else: box = (1300, 340, 1600, 620)
    ky = ease(lin(t, HIT['yeb'] - 0.4, HIT['yeb57'] + 0.4))
    reservoir(cv, box, a, t, 0.75 - 0.25 * ky, (('活期', '利息很低', TEAL, 1 - 0.6 * ky),), outflow=0.0)
    # 一根新管子，把零钱引走
    if ky > 0.003:
        L = layer(); x0, y0 = box[2] + 4, box[1] + 70
        line(L, (x0, y0), (x0 + 180 * ky, y0), 10); stroke_layer(cv, L, mix(SKY, INK, 0.3), a)
        L = layer()
        for j in range(4):
            u = (t * 0.7 + j / 4) % 1.0; circle(L, (x0 + 170 * ky * u, y0), 6, fill=True)
        fill(cv, L, SKY, a * ky)
        label(cv, '余额宝', x0 + 100, y0 - 44, 28, SKY, a * ky, 'sans_black')
    if VERT: sy = 1210; sx = W / 2
    else: sy = 760; sx = GXC
    s_, o5 = pop(t, HIT['yeb57'] - 0.3, 0.5)
    label(cv, '2013 年 6 月上线 → 一年后规模', sx - P(140, 160), sy, 26, GREY, o5 * a, 'sans_bold')
    stat(cv, sx + P(250, 250), sy, '5,741.6', '亿元', o5 * a, col=SKY, size=56, usize=26, grad=BLUEG)
    oe = ease(lin(t, HIT['elsewhere'] - 0.5, HIT['elsewhere'])) * a
    label(cv, '储户第一次发现：零钱除了放活期，还有别的去处', sx, P(800, 300) if not VERT else 810, 28, WHITE, oe, 'sans_black')
    source(cv, '天弘增利宝货币基金 2014 年半年报（截至 2014-06-30）', a)


def sc_guomao(cv, t):
    """f5–f6：中国国贸——地段优势还在，整个市场在降"""
    bg(cv, t, (0.06, 0.065, 0.08))
    a = ease(lin(t, T('f5') - 0.3, T('f5') + 0.4))
    label(cv, '② 整条队伍的价格，掉下来了', W / 2 if VERT else GXC, P(320, 190), 34, RED, a, 'sans_black')
    kk = media_box(cv, t, T('f5') - 0.3, vpick('cbd_v'), ('guomao1', 'cbd1', 'guomao2'), a, box=P((90, 380, 990, 800), MB), edge=SKY, sat=0.85, gain=0.95)
    cred(cv, [kk], a)
    tf6 = T('f6') - 0.3
    x2 = ease(lin(t, tf6 - 0.5, tf6)); o1 = a * fo(x2); o2 = a * fi(x2)
    if VERT: gx, gy = W / 2, 860
    else: gx, gy = GXC, 300
    if o1 > 0.003:
        label(cv, '中国国贸：长安街边，北京 CBD 的中心', gx, gy, 30, WHITE, o1 * reveal(t, 'f5', '长安街边'), 'sans_black')
        label(cv, '它的资源不在地下，在地上', gx, gy + 70, 34, GOLD, o1 * reveal(t, 'f5', '在地上'), 'sans_black')
        label(cv, '李嘉图：地租不只来自肥力，还来自位置', gx, gy + 150, 30, GOLD, o1 * reveal(t, 'f5', '李嘉图'), 'sans_black')
    if o2 > 0.003:
        label(cv, '2025 年写字楼租金变化', gx, gy, 26, GREY, o2, 'sans_bold')
        rows = (('北京甲级写字楼（平均）', -11.5, RED, HIT['bj11'], '-11.5%'), ('国贸写字楼（约）', -5, AMBER, HIT['gm5'], '-5%'))
        for i, (n, v, col, ts, s_) in enumerate(rows):
            k = ease(lin(t, ts - 0.4, ts + 0.4)); yy = gy + 70 + i * 110
            label(cv, n, gx - P(400, 400), yy - 34, 26, WHITE, o2 * k, 'sans_black', anchor='l')
            hbar(cv, gx - P(400, 400), yy + 14, gx - P(400, 400) + 600 * (-v / 12) * k + 2, 1.0, col, o2 * k, 36)
            label(cv, s_, gx + P(300, 300), yy + 14, 34, col, o2 * k, 'oswald')
        oc = ease(lin(t, HIT['cant'] - 0.6, HIT['cant'])) * o2
        label(cv, '地段优势还在，所以降得少；整个市场在降，它也挡不住', gx, gy + P(330, 330), P(26, 26), WHITE, oc, 'sans_black')
        source(cv, '高力国际（2025 年四季度，净有效租金）；国信证券中国国贸 2025 年报点评', o2)


def sc_notyou(cv, t):
    """f7：队伍的价格，不由你一个人决定"""
    bg(cv, t, (0.07, 0.065, 0.06))
    a = ease(lin(t, T('f7') - 0.3, T('f7') + 0.4))
    box = (210, 560, 990, 1150) if VERT else qbox('full')
    kd = ease(lin(t, HIT['notyou'] - 1.0, HIT['notyou'] + 0.6))
    queue(cv, t, box, a, price=QNEED - 16 * kd, rent=1.0, hl=0, plabel='价格', dead=kd)
    label(cv, '排在队伍前面，能比别人多赚', W / 2, P(360, 190), 38, GOLD, a, 'sans_black')
    label(cv, '可队伍的价格，不由你一个人决定', W / 2, P(1260, 900), 40, WHITE, ease(lin(t, HIT['notyou'] - 0.8, HIT['notyou'] - 0.2)) * a, 'sans_black')


# ═══════════════════════════ 08 · 验证清单 · 09 · 答案 ═══════════════════════════
CHECKS = (('比别人便宜多少', '开采成本、资金成本，在整条队伍里排第几？离队尾还有多远？', GOLD),
          ('能便宜多久', '储量还能采多少年？矿石的品位在不在下降？便宜的存款，会不会搬家？', (0.55, 0.78, 0.98)),
          ('好处拿得住吗', '开采的权利稳不稳？政府和税费分走多少？储户够不够分散？', TEAL),
          ('风险', '后面会不会来更便宜的人？整条队伍的价格，会不会掉下来？', (1.0, 0.62, 0.55)))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('v1') - 0.2, T('v1') + 0.4))
    big(cv, '资源与资金验证清单', W / 2, P(300, 170), 60, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三个问题 + 一个风险', W / 2, P(385, 240), 32, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45)
        if VERT:
            y = 540 + i * 185
            card(cv, 70, y - 75, 1010, y + 75, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
            label(cv, '%d' % (i + 1) if i < 3 else '!', 130, y, 44, c, o, 'oswald')
            label(cv, n, 190, y - 30, 40, c, o, 'sans_black', anchor='l')
            quote_block(cv, wrap(d, 29), 190, y + 22, 24, o, 'sans_med', WHITE, 1.3)
        else:
            x0 = 110 + (i % 2) * 870; y0 = 300 + (i // 2) * 290
            card(cv, x0, y0, x0 + 830, y0 + 250, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
            label(cv, '%d' % (i + 1) if i < 3 else '!', x0 + 60, y0 + 60, 48, c, o, 'oswald')
            label(cv, n, x0 + 120, y0 + 60, 40, c, o, 'sans_black', anchor='l')
            quote_block(cv, wrap(d, 20), x0 + 60, y0 + 135, 28, o, 'sans_med', WHITE, 1.4)


FINAL_LINE = '这样的便宜，才是护城河'


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '为什么它的原料和资金，比别人便宜？', W / 2, P(320, 170), 38, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        oz = reveal(t, 'z1', '因为它占住了') * o1
        label(cv, '因为它占住了一块别人拿不到的资源', W / 2, P(410, 250), 36, WHITE, oz, 'sans_black')
        rows = (('更好的油田', ('aramco1', 'aramco2'), GOLD), ('更富的矿', ('chuqui1', 'zijin1', 'copper'), COPPER),
                ('更好的地段', ('guomao1', 'cbd1'), SKY), ('更便宜的存款', ('cmb1', 'bank1'), TEAL))
        for i, (n, ks, col) in enumerate(rows):
            o = ease(lin(t, HIT['res%d' % i] - 0.3, HIT['res%d' % i] + 0.2)) * o1
            if VERT: x0 = 90 + (i % 2) * 460; y0 = 500 + (i // 2) * 380; x1, y1 = x0 + 440, y0 + 350
            else: x0 = 110 + i * 435; y0 = 340; x1, y1 = x0 + 400, y0 + 420
            card(cv, x0, y0, x1, y1, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
            thumb(cv, ks, x0 + 16, y0 + 16, x1 - 16, y1 - 100, o, edge=col)
            label(cv, n, (x0 + x1) / 2, y1 - 50, 36, col, o, 'sans_black')
    o2 = fi(x2)
    if o2 <= 0.003: return
    big(cv, '可资源好，不等于永远便宜', W / 2, P(470, 230), 50, a=o2 * reveal(t, 'z2', '不等于永远便宜'), color=WHITE, glow=0.2)
    for i, (n, w_) in enumerate((('比别人便宜得多', '便宜得多'), ('便宜得久', '便宜得久'), ('好处还拿得住', '好处还拿得住'))):
        if VERT: chip(cv, n, W / 2, 640 + i * 110, reveal(t, 'z2', w_) * o2, QCOL[i], 38)
        else: chip(cv, n, 560 + i * 400, 420, reveal(t, 'z2', w_) * o2, QCOL[i], 36)
    ol = reveal(t, 'z2', '这样的便宜') * o2
    big(cv, '这样的便宜，', W / 2, P(1060, 600), 64, a=ol, grad=GOLDG, glow=0.7)
    big(cv, '才是护城河', W / 2, P(1170, 720), 72, a=ol * reveal(t, 'z2', '才是护城河'), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))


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


CLIP_OFF = {'pump_v': 3.5}   # 每段视频从第几秒开始用（看过素材后定；浦东机场中新社视频真实空镜只有约 2 秒，其余是效果图和采访，已弃用）


CAPS = {   # 素材说明（画面左下角小字）：不是本案例本身的画面一律标“示意”
    'cushing': '美国的原油储罐 · 示意', 'v_tank_v': '2020 年 4 月，美国加州外海停泊的油轮', 'v_pump_v': '美国加州克恩河油田的抽油机 · 示意',
    'v_pump2_v': '大庆的抽油机 · 示意', 'aramco1b': '沙特阿美布盖格油气处理设施', 'aramco3': '沙特阿美的输油管线（朱拜勒）', 'protest2': '2023 年巴拿马反矿抗议', 'pump1': '美国二叠纪盆地的抽油机 · 示意', 'pump3': '美国得州的抽油机 · 示意',
    'frack1': '美国宾州的压裂作业现场 · 示意', 'frack2': '美国得州巴尼特页岩的钻井 · 示意',
    'aramco1': '沙特阿美布盖格炼油设施（航拍，历史照片）', 'aramco2': '沙特阿美拉斯坦努拉炼油厂（历史照片）', 'tanker': '原油油轮 · 示意',
    'ricardo': '大卫·李嘉图（托马斯·菲利普斯 绘）', 'chuqui1': '智利国家铜业：丘基卡马塔铜矿', 'chuqui2': '智利国家铜业：丘基卡马塔铜矿',
    'copper': '电解铜 · 示意', 'panama1': '巴拿马铜矿', 'panama2': '巴拿马铜矿', 'protest1': '2023 年巴拿马反矿抗议',
    'svb1': '硅谷银行总部（加州圣克拉拉）', 'svb2': '硅谷银行总部（加州圣克拉拉）', 'boe1': '英格兰银行（伦敦）',
    'nrock1': '2007 年 9 月：北岩银行门外排队的储户', 'nrock2': '2007 年 9 月：伯明翰北岩银行门外',
    'wf1': '富国银行的网点', 'wf2': '富国银行的网点', 'zijin1': '塞尔维亚博尔：紫金矿业旗下铜矿所在地',
    'cmb1': '深圳招商银行大厦', 'cmb2': '招商银行的网点', 'opec1': '维也纳：石油输出国组织总部', 'opec2': '维也纳：石油输出国组织总部',
    'guomao1': '北京国贸三期', 'guomao2': '北京国贸建筑群', 'cbd1': '北京 CBD', 'buffett_2015': '巴菲特（2015）',
    'alipay1': '移动支付 · 示意', 'alipay2': '移动支付 · 示意',
}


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
    (0.0, T('o2') - 0.3, sc_negative), (T('o2') - 0.3, T('o3') - 0.3, sc_bust), (T('o3') - 0.3, T('o4') - 0.3, sc_aramco),
    (T('o4') - 0.3, HIT['title'], sc_tenx), (HIT['title'], T('p1') - 0.25, sc_title),
    (T('p1') - 0.25, T('p2') - 0.25, sc_made), (T('p2') - 0.25, T('p5') - 0.3, sc_queue), (T('p5') - 0.3, T('p7') - 0.3, sc_ricardo),
    (T('p7') - 0.3, T('p8') - 0.3, sc_formula), (T('p8') - 0.3, T('p9') - 0.3, sc_queues), (T('p9') - 0.3, T('a1') - 0.3, sc_three),
    (T('a1') - 0.3, T('a3') - 0.3, sc_front), (T('a3') - 0.3, T('a4') - 0.3, sc_shale), (T('a4') - 0.3, T('b1') - 0.3, sc_crash),
    (T('b1') - 0.3, T('b3') - 0.3, sc_reserve), (T('b3') - 0.3, T('b5') - 0.3, sc_codelco), (T('b5') - 0.3, T('c1') - 0.3, sc_drift),
    (T('c1') - 0.3, T('c5') - 0.3, sc_panama), (T('c5') - 0.3, T('d1') - 0.3, sc_split),
    (T('d1') - 0.3, T('d3') - 0.3, sc_bank), (T('d3') - 0.3, T('d4') - 0.3, sc_svb), (T('d4') - 0.3, T('d5') - 0.3, sc_rock),
    (T('d5') - 0.3, T('g1') - 0.3, sc_bank3), (T('g1') - 0.3, T('g5') - 0.3, sc_zijin), (T('g5') - 0.3, T('f1') - 0.3, sc_cmb),
    (T('f1') - 0.3, T('f2') - 0.3, sc_fail), (T('f2') - 0.3, T('f4') - 0.3, sc_shale2), (T('f4') - 0.3, T('f5') - 0.3, sc_yeb),
    (T('f5') - 0.3, T('f7') - 0.3, sc_guomao), (T('f7') - 0.3, T('v1') - 0.3, sc_notyou),
    (T('v1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]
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
            size = (52 if n <= 16 else int(52 * 16 / n)) if VERT else (50 if n <= 24 else int(50 * 24 / n))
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
            try: cv2.imwrite(os.path.join(WORK, ('still_' if VERT else 'hstill_') + '%06.2f.png' % t), to8(render(int(round(t * FPS))))[..., ::-1]); print('still', t)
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
