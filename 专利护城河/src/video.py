"""《技术领先，为什么不等于护城河？｜专利与知识产权》全部分镜（竖版 1080×1920 / 横版 1920×1080 · 30fps，同一套场景按画幅排版；场景函数在 src/scenes12.py）。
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
    for i in range(1, len(out)):          # 行首不放标点：挪回上一行末尾
        while out[i] and out[i][0] in '，。；：、？！”）':
            out[i - 1] += out[i][0]; out[i] = out[i][1:]
    return [l for l in out if l]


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


# 第 12 期分镜：src/scenes12.py（在本模块的全局命名空间里执行，共用上面的工具函数）
_SC12 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes12.py')
exec(compile(open(_SC12, encoding='utf-8').read(), _SC12, 'exec'))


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
    'sasson': '史蒂文·萨松与他 1975 年做出的数码相机', 'kodak_tower': '纽约州罗切斯特：柯达大楼', 'kodak_film': '柯达胶卷',
    'kodak_film2': '柯达胶卷', 'qcom_hq': '圣迭戈：高通总部', 'qcom_hq2': '圣迭戈：高通总部', 'qcom_chip': '手机主板上的高通芯片 · 示意',
    'tower': '手机基站天线 · 示意', 'tower2': '手机基站 · 示意', 'v_tower_v': '手机基站 · 示意', 'arm_chip': '手机主板上基于 ARM 架构的芯片 · 示意',
    'arm_chip2': '基于 ARM 架构的芯片 · 示意', 'pfizer': '纽约：辉瑞总部（旧址）', 'pfizer2': '纽约：辉瑞总部（旧址）',
    'humira': '修美乐注射笔（拆开的部件）', 'abbvie': '艾伯维', 'sx70': '宝丽来 SX-70（MIT 博物馆）', 'polaroid': '宝丽来 SX-70 即时成像相机',
    'ek6': '柯达 EK6 即时成像相机', 'ek4': '柯达 EK6 即时成像相机', 'india_pharm': '印度瓦拉纳西的药店 · 示意', 'india_pharm2': '印度的药店 · 示意',
    'coke_vault': '亚特兰大“可口可乐世界”：存放配方的保险库', 'coke_vault2': '亚特兰大“可口可乐世界”：存放配方的保险库', 'coke_hq': '亚特兰大“可口可乐世界”',
    'waymo': 'Waymo 的无人驾驶测试车（2017）', 'waymo2': 'Waymo 的无人驾驶汽车', 'uber': '旧金山：优步无人驾驶测试车，停在 Otto 公司门口',
    'hengrui': '恒瑞医药大楼', 'pzh': '漳州：片仔癀博物馆', 'pzh2': '片仔癀', 'pzh3': '片仔癀',
    'patent_dwg': '乔治·伊士曼（柯达创始人）1888 年的相机专利图', 'patent_dwg2': '美国专利图 · 示意',
    'keytruda': '可瑞达的有效成分：帕博利珠单抗（分子结构示意）', 'merck': '默沙东北京办公楼 · 示意', 'lipitor': '立普妥', 'digicam': '数码相机 · 示意',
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
    (0.0, T('o2') - 0.3, sc_sasson), (T('o2') - 0.3, T('o3') - 0.3, sc_kodak), (T('o3') - 0.3, T('o5') - 0.3, sc_qcom),
    (T('o5') - 0.3, HIT['title'], sc_why), (HIT['title'], T('p1') - 0.25, sc_title),
    (T('p1') - 0.25, T('p3') - 0.3, sc_copy), (T('p3') - 0.3, T('p4') - 0.3, sc_two), (T('p4') - 0.3, T('p6') - 0.3, sc_deal),
    (T('p6') - 0.3, T('p7') - 0.3, sc_secret), (T('p7') - 0.3, T('p8') - 0.3, sc_four), (T('p8') - 0.3, T('a1') - 0.3, sc_fence),
    (T('a1') - 0.3, T('a2') - 0.3, sc_around), (T('a2') - 0.3, T('a3') - 0.3, sc_sep), (T('a3') - 0.3, T('a4') - 0.3, sc_royalty),
    (T('a4') - 0.3, T('a6') - 0.3, sc_film), (T('a6') - 0.3, T('a8') - 0.3, sc_arm), (T('a8') - 0.3, T('b1') - 0.3, sc_a8),
    (T('b1') - 0.3, T('b2') - 0.3, sc_clock), (T('b2') - 0.3, T('b4') - 0.3, sc_lipitor), (T('b4') - 0.3, T('b5') - 0.3, sc_cliff),
    (T('b5') - 0.3, T('b7') - 0.3, sc_humira), (T('b7') - 0.3, T('c1') - 0.3, sc_b7),
    (T('c1') - 0.3, T('c2') - 0.3, sc_guard), (T('c2') - 0.3, T('c4') - 0.3, sc_polaroid), (T('c4') - 0.3, T('c6') - 0.3, sc_rules),
    (T('c6') - 0.3, T('s1') - 0.3, sc_ndrc),
    (T('s1') - 0.3, T('s3') - 0.3, sc_vault), (T('s3') - 0.3, T('s5') - 0.3, sc_waymo), (T('s5') - 0.3, T('g1') - 0.3, sc_cola),
    (T('g1') - 0.3, T('g4') - 0.3, sc_hengrui), (T('g4') - 0.3, T('g7') - 0.3, sc_hrcheck), (T('g7') - 0.3, T('g10') - 0.3, sc_pzh),
    (T('g10') - 0.3, T('v1') - 0.3, sc_g10),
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
