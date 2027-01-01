"""《多付的钱，买的是什么？｜社会地位象征型护城河》全部分镜（竖版 1080×1920 / 横版 1920×1080 · 30fps，同一套场景按画幅排版；场景函数在 src/scenes01.py）。
python3 src/video.py WORK still t1 t2 ...    → WORK/still_<t>.png（横版：ORIENT=h 或 src/video_h.py → hstill_<t>.png）
python3 src/video.py WORK chunk f0 f1 out.mp4 → 渲染 [f0,f1) 帧
python3 src/video.py WORK audit t0 t1 step out.json → 记录版面，供 layout_audit.py 找重叠
本期画面做法：实拍与动画约各一半；实拍满幅（竖版在中段用接近原始清晰度的画幅，上下接同一画面的虚化）；
字幕白字黑描边、无底条；大字和数字统一思源黑体特粗；母题是“一盏灯照着一个菠萝”：灯光 = 别人的目光，关了灯还愿不愿意多付钱（三维镜头 src3d/lamp3d.py → WORK/r3/）。
画面顶部全程有章节栏（chapter_bar）：九段短名，当前段金色，段下细条随时间填满。
"""
import os, sys, json, math, subprocess, functools
import numpy as np, cv2
_D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _D); sys.path.insert(0, os.path.join(_D, '..', '..', 'brand'))
import engine as _e
from engine import *
from timeline import TL, BEAT
from brand import Hud

WORK = sys.argv[1]; tl = TL(WORK); HIT = json.load(open(os.path.join(WORK, 'hits.json')))
T, E, SP, SE, WT = tl.T, tl.E, tl.S, tl.SE, tl.WT
TOTAL = tl.total; NF = int(round(TOTAL * FPS)); HUD = Hud(scale=1.0, frame_w=W); VERT = H > W
def P(v, h): return v if VERT else h
CREDIT = json.load(open(os.path.join(MEDIA, 'credits.json')))

# ── 色彩 ──
GOLDG = ((1.0, 0.93, 0.72), (0.90, 0.62, 0.26)); REDG = ((1.0, 0.62, 0.54), (0.86, 0.24, 0.20))
BLUEG = ((0.82, 0.93, 1.0), (0.42, 0.66, 0.98)); TEALG = ((0.74, 0.98, 0.90), (0.30, 0.76, 0.66))
SKY = (0.50, 0.76, 1.0); LAMP = (1.0, 0.80, 0.46); DARKC = (0.075, 0.085, 0.11); LINE = (0.36, 0.40, 0.48); MUTE = (0.66, 0.69, 0.74)
QCOL = (GOLD, SKY, TEAL); QS = ('认得出', '仿不了', '稀释不了')

# ── 字与小部件 ──
def label(cv, s, x, y, size=34, color=WHITE, a=1.0, fname='sans_med', anchor='c', **kw):
    if a <= 0.003: return
    return text(cv, s, x, y, fname, size, color, anchor=anchor, alpha=a, shadow=kw.pop('shadow', 0.6), **kw)


def big(cv, s, x, y, size=96, a=1.0, color=WHITE, grad=None, anchor='c', scale=1.0, glow=0.25, fname='sans_black', track=0.0):
    if a <= 0.003: return
    return text(cv, s, x, y, fname, size, color, anchor=anchor, alpha=a, scale=scale, shadow=0.75, glow=glow, grad=grad, track=track)


def num(cv, x, y, n, unit, a, size=150, usize=None, grad=GOLDG, col=GOLD, anchor='c', pre='', scale=1.0):
    """大数字 + 单位（同一条基线）：思源黑体特粗。pre：数字前的小字（“超过”“约”）"""
    if a <= 0.003: return
    us = int(usize or size * 0.40); wn = text_w(n, 'sans_black', size); wu = text_w(unit, 'sans_black', us) if unit else 0
    wp = text_w(pre, 'sans_bold', us) + 14 if pre else 0; gap = size * 0.09 if unit else 0; w = wp + wn + gap + wu
    x0 = x - w / 2 if anchor == 'c' else x if anchor == 'l' else x - w; dy = (size - us) * 0.355
    pd = lambda s: s * 0.35      # text_patch 的左内边距
    if pre: text(cv, pre, x0 - pd(us), y + dy, 'sans_bold', us, WHITE, anchor='l', alpha=a, shadow=0.7)
    text(cv, n, x0 + wp - pd(size), y, 'sans_black', size, col, anchor='l', alpha=a, shadow=0.75, glow=0.35, grad=grad)
    if unit: text(cv, unit, x0 + wp + wn + gap - pd(us), y + dy, 'sans_black', us, col, anchor='l', alpha=a, shadow=0.7, grad=grad)
    return w


_ICP = dict(l.split() for l in open(os.path.join(_D, 'icons.codepoints')))
def icon(cv, name, x, y, size, col=WHITE, a=1.0, glow=0.0):
    if a <= 0.003: return
    ch = chr(int(_ICP[name], 16)); rgb, al = text_patch(ch, 'icons', int(size), tuple(col)); ys, xs = _icon_box(ch, int(size))
    cx = (xs[0] + xs[1]) / 2; cy = (ys[0] + ys[1]) / 2; h, w = al.shape
    if glow > 0: blit(cv, rgb, cv2.GaussianBlur(al, (0, 0), size * 0.22), x - cx + w / 2, y - cy + h / 2, 'c', a * glow, add=True)
    blit(cv, rgb, al, x - cx + w / 2, y - cy + h / 2, 'c', a)


@functools.lru_cache(None)
def _icon_box(ch, size):
    al = text_patch(ch, 'icons', size, WHITE)[1]; ys, xs = np.nonzero(al > 0.2); return (ys.min(), ys.max() + 1), (xs.min(), xs.max() + 1)


def card(cv, x0, y0, x1, y1, col=DARKC, a=1.0, edge=None, r=18, glow=0.4, w=2):
    if a <= 0.003: return
    _e.rec_box('card', x0, y0, x1, y1, '', a)
    L = layer(); rect(L, x0, y0, x1, y1, r=r); fill(cv, L, col, a)
    if edge is not None: L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=w, r=r); stroke_layer(cv, L, edge, a, glow=glow)


def chip(cv, s, x, y, a, col=GOLD, size=34, bgc=None, anchor='c', solid=False):
    if a <= 0.003: return
    w = text_w(s, 'sans_black', size) + size * 1.3; h = size * 1.9; x0 = x - w / 2 if anchor == 'c' else x if anchor == 'l' else x - w
    card(cv, x0, y - h / 2, x0 + w, y + h / 2, col if solid else (bgc or mix(col, INK, 0.84)), (1.0 if solid else 0.92) * a, None if solid else col, r=h / 2, glow=0.3)
    label(cv, s, x0 + w / 2, y, size, INK if solid else col, a, 'sans_black', shadow=0 if solid else 0.4); return w


def arrow(L, p0, p1, w=4, head=18):
    line(L, p0, p1, w); an = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for d in (2.6, -2.6): line(L, p1, (p1[0] + head * math.cos(an + d), p1[1] + head * math.sin(an + d)), w)


def garrow(cv, p0, p1, k, a, col=GOLD, w=5, head=20):
    """生长的箭头"""
    if k <= 0.02 or a <= 0.003: return
    L = layer(); arrow(L, p0, (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k), w, head); stroke_layer(cv, L, col, a, glow=0.5)


def strike(cv, x, y, w, k, a, col=RED):
    if k <= 0 or a <= 0.003: return
    g = _e.GMASK; _e.GMASK = None; L = layer(); line(L, (x - w / 2, y), (x - w / 2 + w * k, y), 7); stroke_layer(cv, L, col, a, glow=0.5); _e.GMASK = g


def bez(p0, p1, p2, n=28):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in np.linspace(0, 1, n)]


def plen(pts):
    d = [0.0]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return d


def ppos(pts, f):
    d = plen(pts); L_ = d[-1] * clamp(f)
    for i in range(len(pts) - 1):
        if d[i + 1] >= L_:
            k = (L_ - d[i]) / max(1e-6, d[i + 1] - d[i]); return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
    return pts[-1]


def path(cv, pts, col, a, k=1.0, w=4, glow=0.5, dash=0):
    if a <= 0.003 or k <= 0.002: return
    d = plen(pts); end = d[-1] * clamp(k); L = layer()
    if dash:
        s = 0.0
        while s < end: line(L, ppos(pts, s / d[-1]), ppos(pts, min(end, s + dash) / d[-1]), w); s += dash * 2
    else:
        acc = [pts[0]]
        for i in range(1, len(pts)):
            if d[i] <= end: acc.append(pts[i])
            else: acc.append(ppos(pts, end / d[-1])); break
        poly(L, acc, w)
    stroke_layer(cv, L, col, a, glow=glow)


def flow(cv, pts, t, col, a, n=6, speed=0.22, r=6, glow=1.2):
    """沿路流动的光点（电流、钱、人）"""
    if a <= 0.003: return
    g = _e.GMASK; _e.GMASK = None; L = layer()
    for j in range(n):
        u = (t * speed + j / n) % 1.0; circle(L, ppos(pts, u), r, v=min(1, 6 * u, 6 * (1 - u)), fill=True)
    stroke_layer(cv, L, col, a, glow=glow); _e.GMASK = g


def reveal(t, lid, word, d=0.4, pre=0.12, nth=0):
    ts = WT(lid, word, nth=nth) - pre; return ease(lin(t, ts, ts + d))


def pop(t, ts, d=0.42):
    """弹入：返回 (缩放, 不透明度)"""
    u = lin(t, ts, ts + d); return 0.72 + 0.28 * eback(u, 1.5), ease(min(1, u * 1.8))


def xfade(t, ts, d=0.44):
    """同一位置换内容：旧的在 [ts-d, ts-d/2] 淡完，新的在 [ts-d/2, ts] 淡入（不交叠）"""
    k = lin(t, ts - d, ts); return 1 - ease(min(1, 2 * k)), ease(max(0, 2 * k - 1))


def seq(t, marks, d=0.44, end=None):
    """多段换内容：marks=[t1,t2,…]（第 0 段在 t1 换成第 1 段…），返回每段的不透明度"""
    out = []; n = len(marks) + 1
    for i in range(n):
        a = 1.0
        if i > 0: a *= xfade(t, marks[i - 1], d)[1]
        if i < n - 1: a *= xfade(t, marks[i], d)[0]
        out.append(a)
    return out


# ── 底图 ──
_rs = np.random.default_rng(11); _ST = [( _rs.random() * W, _rs.random() * H, _rs.random() ** 3 * 1.7 + 0.5, _rs.random() * 6.28, _rs.random()) for _ in range(P(300, 300))]
@functools.lru_cache(8)
def _stars(tint):
    L = np.zeros((H, W, 3), np.float32); g = np.zeros((H, W), np.float32)
    for x, y, s, ph, b in _ST: cv2.circle(g, (S(x), S(y)), S(s), 0.25 + 0.75 * b, -1, cv2.LINE_AA, 4)
    L += g[..., None] * np.array([0.86, 0.91, 1.0], np.float32) * 0.62
    n = cv2.resize(cv2.GaussianBlur(np.random.default_rng(4).standard_normal((H // 12, W // 12)).astype(np.float32), (0, 0), 12), (W, H), interpolation=cv2.INTER_CUBIC)
    n = np.clip(n / n.std() * 0.5 + 0.35, 0, 1.6)[..., None]
    return np.asarray(INK, np.float32) * 0.8 + n * np.asarray(tint, np.float32) * 0.55 + L


def space(cv, t, tint=(0.045, 0.06, 0.10)):
    """星空底"""
    cv[:] = _stars(tuple(tint)); 
    L = np.zeros((H // 2, W // 2), np.float32)
    for i, (x, y, s, ph, b) in enumerate(_ST[:26]): cv2.circle(L, (int(x / 2), int(y / 2)), 1, 0.5 * max(0, math.sin(t * 1.3 + ph)), -1, cv2.LINE_AA)
    cv += cv2.resize(cv2.GaussianBlur(L, (0, 0), 1.1), (W, H))[..., None]


CLIPS = {}
def load_clips():
    d = os.path.join(MEDIA, 'clips')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.mp4') and '.tmp' not in f:
            c = cv2.VideoCapture(os.path.join(d, f)); w = int(c.get(cv2.CAP_PROP_FRAME_WIDTH)); c.release(); CLIPS[f[:-4]] = Clip(f, crop_w=w, cx=0.5)


def has(k): return k in CLIPS or os.path.exists(os.path.join(MEDIA, k + '.jpg'))
def pick(*ks):
    for k in ks:
        if has(k): return k
    raise KeyError(ks)


exec(compile(open(os.path.join(_D, 'media_meta.py'), encoding='utf-8').read(), 'media_meta.py', 'exec'))   # CAPS / FOC / OFF：素材说明、取景中心、起点


def frame_of(k, t, t0, off=None, loop=False):
    """素材 k 在全片时刻 t 的画面（视频从 off 秒开始放；播到头停在最后一帧之前就该换镜头，审计会报）"""
    if k in CLIPS:
        c = CLIPS[k]; u = (OFF.get(k, 0.3) if off is None else off) + max(0.0, t - t0) * SPD.get(k, 1.0)
        if loop: D = (c.n - 2) / c.fps; v = u % (2 * D); u = v if v <= D else 2 * D - v      # 虚化底：播到头就倒放，不定格
        if u > (c.n - 1) / c.fps + 0.05: OVERRUN.append((k, round(t, 2), round(u - c.n / c.fps, 2)))
        g_ = globals().get('SEG', {}).get(k)
        if g_ and not loop and not (g_[0] - 0.05 <= u <= g_[1] + 0.05): OVERRUN.append((k + '*', round(t, 2), round(u, 2)))
        return grade(c.get(u), sat=0.92, contrast=1.06, gain=0.97, warm=0.06)
    return graded(k + '.jpg', sat=0.92, warm=0.06, contrast=1.05, gain=0.95)


OVERRUN = []
SPD = {'dd_clap': 0.85, 'fl_tag': 0.8, 'gk_2': 0.74}     # 个别老影片镜头太短，放慢一点
Y0, Y1 = P(228, 0), P(1392, H)          # 竖版实拍画幅（接近 1:1 像素），上下羽化接虚化底
_fy = np.arange(H, dtype=np.float32)
FEATH = (np.clip((_fy - Y0) / 110, 0, 1) * np.clip((Y1 - _fy) / 110, 0, 1))[:, None, None] if VERT else None
if VERT: FEATH = FEATH * FEATH * (3 - 2 * FEATH)
def _smooth(x): return x * x * (3 - 2 * x)
_gx = np.arange(W, dtype=np.float32)
SHADE = (0.78 * _smooth(np.clip((_fy - P(1000, 560)) / P(420, 420), 0, 1)) + 0.42 * _smooth(np.clip((P(330, 190) - _fy) / P(330, 190), 0, 1)))[:, None, None]


def blurred(f, k=0.34, s=9):
    sm = cover(f, W // 8, H // 8, 1.12); return cv2.resize(cv2.GaussianBlur(sm, (0, 0), s * 0.6), (W, H), interpolation=cv2.INTER_LINEAR) * k


def shot(cv, t, k, t0, t1, a=1.0, z=(1.02, 1.09), c0=None, c1=None, off=None, shade=1.0, cap=True, fit=False, gain=1.0):
    """满幅实拍 / 照片，慢推。fit=True：完整放进画幅、两侧接虚化（竖图放横版、横幅图放竖版时用）"""
    if a <= 0.003: return
    f = frame_of(k, t, t0, off); u = lin(t, t0, t1); foc = FOC.get(k, {}); c0 = c0 or foc.get('v' if VERT else 'h', (0.5, 0.5)); c1 = c1 or c0
    zz = z[0] + (z[1] - z[0]) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u; hh = Y1 - Y0
    fit = fit or foc.get('fit', False) or (not VERT and foc.get('fith', False))
    if fit:
        out = blurred(f, 0.42); s = min(W * 0.94 / f.shape[1], hh * (0.98 if foc.get('soft') else 0.80) / f.shape[0]) * (0.97 + 0.05 * u); w_, h_ = int(f.shape[1] * s), int(f.shape[0] * s)
        im = cv2.resize(f, (w_, h_), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); x0 = int(W * (0.5 if VERT else foc.get('x', 0.5)) - w_ / 2); y0 = int((Y0 + Y1) / 2 - h_ / 2) + P(-30, -22)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_); sub = im[ya - y0:yb - y0, xa - x0:xb - x0]
        if foc.get('soft'):      # 黑底人像：四边羽化进黑底，不露方框
            out *= foc.get('bgk', 0.12); e = foc['soft']; hh_, ww_ = sub.shape[:2]; rx = np.clip(np.minimum(np.arange(ww_), ww_ - 1 - np.arange(ww_)) / e, 0, 1); ry = np.clip(np.minimum(np.arange(hh_), hh_ - 1 - np.arange(hh_)) / e, 0, 1); m = (rx[None] * ry[:, None])[..., None].astype(np.float32); m = m * m * (3 - 2 * m); out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - m) + sub * m
        else: out[ya:yb, xa:xb] = sub
    elif VERT:
        out = blurred(f, 0.34); im = cover(f, W, hh, zz, cx, cy); m = FEATH[Y0:Y1]; out[Y0:Y1] = out[Y0:Y1] * (1 - m) + im * m
    else: out = cover(f, W, H, zz, cx, cy)
    out *= gain
    if shade: out *= 1 - SHADE * shade
    if a >= 0.999: cv[:] = out
    else: cv *= 1 - a; cv += out * a
    if cap: caption(cv, k, a)


def cut(cv, t, shots, end, a=1.0):
    """一组硬切镜头：shots=[(起始时刻, 素材键, 参数)]；相邻镜头直接切"""
    cur = None
    for i, s in enumerate(shots):
        if t >= s[0] or i == 0: cur = i
    s = shots[cur]; t1 = shots[cur + 1][0] if cur + 1 < len(shots) else end
    shot(cv, t, s[1], s[0], t1, a, **(s[2] if len(s) > 2 else {})); return cur


def bgshot(cv, t, k, t0, t1, gain=0.20, off=None):
    """动画底：同场景实拍虚化压暗"""
    f = frame_of(k, t, t0, off, True); cv[:] = blurred(f, gain * 2.5, 7) + np.asarray(INK, np.float32) * 0.6


def caption(cv, k, a=1.0, y=None):
    """素材来源小字（竖版在画幅左下，横版在右下）"""
    s = CAPS.get(k)
    if s is None: c = CREDIT.get(k); s = '实拍 · Mixkit' if k in CLIPS else '%s · 维基共享资源' % (__import__('re').split(r' from | / |/|, PNG', (c or {}).get('artist', '') or '')[0].strip(' ,') or '图')[:26]
    a = clamp((a - 0.5) * 2)
    if not s or a <= 0.003: return
    sz = 24; w = text_w(s, 'sans_med', sz) + 26; x0 = P(36, W - 40 - w); y = y or P(1338, 896)
    _e.rec_box('card', x0, y - 21, x0 + w, y + 21, '', a); L = layer(); rect(L, x0, y - 21, x0 + w, y + 21, r=8); fill(cv, L, (0, 0, 0), 0.42 * a)
    text(cv, s, x0 + 13 - sz * 0.35, y, 'sans_med', sz, (0.86, 0.87, 0.88), anchor='l', alpha=0.95 * a)


def panel(cv, k, t, x0, y0, x1, y1, a, t0=0.0, t1=10.0, edge=None, z=(1.0, 1.07), c=None, off=None, r=18, cap=False):
    """小画框里的实拍 / 照片（圆角）"""
    if a <= 0.003: return
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); f = frame_of(k, t, t0, off); u = lin(t, t0, t1); c = c or FOC.get(k, {}).get('p', (0.5, 0.5))
    im = cover(f, x1 - x0, y1 - y0, z[0] + (z[1] - z[0]) * u, *c); m = np.zeros((y1 - y0, x1 - x0), np.float32); rect(m, 0, 0, x1 - x0 - 1, y1 - y0 - 1, r=r)
    m = np.clip(m, 0, 1)[..., None] * a; reg = cv[y0:y1, x0:x1]; reg *= 1 - m; reg += im * m
    if edge is not None: L = layer(); rect(L, x0, y0, x1, y1, fill=False, w=3, r=r); stroke_layer(cv, L, edge, 0.9 * a, glow=0.3)
    if cap:
        s = CAPS.get(k) or '实拍 · Mixkit'; text(cv, s, x0 + 14 - 8, y1 - 24, 'sans_med', 24, (0.88, 0.89, 0.90), anchor='l', alpha=0.95 * a, shadow=0.9)


def source(cv, s, a=1.0, y=None):
    """动画页的资料来源（竖版左对齐、可在“；”处折行；横版左下）"""
    if a <= 0.003: return
    y = P(1338, 896) if y is None else y; x = P(50, 80); lim = W - 2 * x; lines = [s]
    if text_w(s, 'sans_med', 24) > lim:
        ps = s.split('；'); best = min(range(1, len(ps)), key=lambda i: max(text_w('；'.join(ps[:i]), 'sans_med', 24), text_w('；'.join(ps[i:]), 'sans_med', 24)))
        lines = ['；'.join(ps[:best]) + '；', '；'.join(ps[best:])]
    for i, l in enumerate(lines): text(cv, l, x - 8, y + (i - (len(lines) - 1)) * 36, 'sans_med', 24, MUTE, anchor='l', alpha=0.85 * a, shadow=0.5)


@functools.lru_cache(64)
def _shade_mask(w, h):
    m = np.zeros((h // 8 + 24, w // 8 + 24), np.float32); m[12:-12, 12:-12] = 1; m = cv2.GaussianBlur(m, (0, 0), 6.0, borderType=cv2.BORDER_CONSTANT)
    return cv2.resize(m, (m.shape[1] * 8, m.shape[0] * 8), interpolation=cv2.INTER_CUBIC)


def _shade(cv, x0, y0, x1, y1, a):
    """亮画面上的大字：背后垫一层边缘柔和的暗影，看不出框，字更清楚"""
    m = _shade_mask(int(x1 - x0) // 8 * 8, int(y1 - y0) // 8 * 8); X, Y = int(x0) - 96, int(y0) - 96; h, w = m.shape; ax, ay, bx, by = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if bx > ax and by > ay: cv[ay:by, ax:bx] *= 1 - a * np.clip(m[ay - Y:by - Y, ax - X:bx - X, None], 0, 1)


def lower(cv, a, main, kick=None, sub=None, y=None, size=None, grad=None, col=WHITE, dx=0.0):
    """实拍上的大字（左下）：小标题 / 主文字 / 说明"""
    if a <= 0.003: return
    x = P(56, 96) - 30 * (1 - a) + dx; y = y or P(1208, 760); sz = size or P(76, 84)
    w = max(text_w(main, 'sans_black', sz), text_w(kick, 'sans_bold', P(34, 34)) if kick else 0) + 40; yt = y - sz * (1.0 if kick else 0.55) - (P(38, 40) if kick else 0); _shade(cv, x - 40, yt, x + w, y + sz * 0.62 + (60 if sub else 0), 0.46 * a)
    big(cv, main, x - sz * 0.35, y, sz, a, col, grad, 'l')
    if kick: label(cv, kick, x - 11, y - sz * 0.5 - P(38, 40), P(34, 34), GOLD, a, 'sans_bold', 'l', shadow=0.8)
    if sub: label(cv, sub, x - 11, y + sz * 0.5 + P(34, 34), P(30, 30), (0.86, 0.87, 0.88), a, 'sans_bold', 'l', shadow=0.8)


# ── 母题：灯、插头、插座 ──
def lamp(cv, x, y, s=1.0, on=1.0, a=1.0, col=LAMP, plug=True, ic=None):
    """一盏灯：灯泡 + 灯座 + 插头；on 是亮度。ic：灯泡里的小图标"""
    if a <= 0.003: return
    if on > 0.01:
        q = int(150 * s); g = _glow(q); H_, W_ = cv.shape[:2]; x0, y0 = int(x) - q, int(y) - q; ax, ay, bx, by = max(0, x0), max(0, y0), min(W_, x0 + 2 * q + 1), min(H_, y0 + 2 * q + 1)
        if bx > ax and by > ay: cv[ay:by, ax:bx] += g[ay - y0:by - y0, ax - x0:bx - x0, None] * np.asarray(col, np.float32) * 0.50 * on * a
    r = 34 * s; b = int(r + 32 * s + 6); xi, yi = int(math.floor(x)), int(math.floor(y)); H_, W_ = cv.shape[:2]; ax, ay, bx, by = max(0, xi - b), max(0, yi - b), min(W_, xi + b), min(H_, yi + b)
    if bx - ax > 2 and by - ay > 2:          # 只在灯附近的小块上画（一屏十几盏灯时快很多）
        v = cv[ay:by, ax:bx]; G = _e.GMASK; X, Y = x - ax, y - ay
        if G is not None: _e.GMASK = G[ay:by, ax:bx]
        L = np.zeros(v.shape[:2], np.float32); circle(L, (X, Y), r, fill=True); fill(v, L, mix((0.13, 0.15, 0.19), mix(col, WHITE, 0.25), on), a)
        L = np.zeros(v.shape[:2], np.float32); circle(L, (X, Y), r, max(2, 3 * s)); rect(L, X - 13 * s, Y + r - 2, X + 13 * s, Y + r + 16 * s, r=3)
        if plug:
            for d in (-6, 6): line(L, (X + d * s, Y + r + 16 * s), (X + d * s, Y + r + 29 * s), max(2, 4 * s))
        stroke_layer(v, L, mix((0.46, 0.50, 0.58), mix(col, WHITE, 0.4), on), a); _e.GMASK = G
    if ic: icon(cv, ic, x, y, 40 * s, mix((0.60, 0.64, 0.72), (0.24, 0.15, 0.04), on), a)


@functools.lru_cache(32)
def _glow(q):
    g = np.arange(-q, q + 1, dtype=np.float32) / q; r2 = g[:, None] ** 2 + g[None] ** 2; return np.exp(-r2 * 7) * np.clip(1 - np.sqrt(r2), 0, 1)


def outlet(cv, x, y, s=1.0, a=1.0, col=SKY, gap=None):
    """插座：圆角面板 + 两个插孔"""
    if a <= 0.003: return
    L = layer(); rect(L, x - 30 * s, y - 24 * s, x + 30 * s, y + 24 * s, r=9 * s); fill(cv, L, mix(col, INK, 0.74), a)
    L = layer(); rect(L, x - 30 * s, y - 24 * s, x + 30 * s, y + 24 * s, fill=False, w=max(2, 3 * s), r=9 * s)
    for d in (-1, 1): g = gap or 6 * s; line(L, (x + d * g, y - 9 * s), (x + d * g, y + 9 * s), max(2, 4 * s))
    stroke_layer(cv, L, col, a, glow=0.3)


def tile(cv, x, y, s, ic, col, a=1.0, on=1.0, lab=None, lsize=24):
    """应用图标：圆角方块 + 图标；on=0 时是暗的（只在图标所在的小块上画，几百个图标也不慢）"""
    if a <= 0.003: return
    b = int(s) + 6; H_, W_ = cv.shape[:2]; ax, ay, bx, by = max(0, int(x) - b), max(0, int(y) - b), min(W_, int(x) + b), min(H_, int(y) + b)
    if bx - ax > 2 and by - ay > 2:
        v = cv[ay:by, ax:bx]; G = _e.GMASK; X, Y = x - ax, y - ay
        if G is not None: _e.GMASK = G[ay:by, ax:bx]
        L = np.zeros(v.shape[:2], np.float32); rect(L, X - s, Y - s, X + s, Y + s, r=s * 0.44); fill(v, L, mix((0.12, 0.13, 0.16), col, on), a)
        if on < 0.99: L = np.zeros(v.shape[:2], np.float32); rect(L, X - s, Y - s, X + s, Y + s, fill=False, w=2, r=s * 0.44); stroke_layer(v, L, (0.30, 0.33, 0.39), a * (1 - on))
        _e.GMASK = G
    if ic: icon(cv, ic, x, y, s * 1.16, mix((0.36, 0.39, 0.45), WHITE, on), a)
    if lab: label(cv, lab, x, y + s + lsize * 0.95, lsize, mix(MUTE, WHITE, on), a, 'sans_bold')


def qcard(cv, i, x0, y0, x1, y1, a, on=1.0, size=40, sub=None):
    """问题卡：①②③ + 问题"""
    if a <= 0.003: return
    c = QCOL[i]; col = mix(LINE, c, on); card(cv, x0, y0, x1, y1, mix(col, INK, 0.86), 0.95 * a, col, glow=0.6 * on, w=3)
    r = min(34, (y1 - y0) * 0.30); cy = (y0 + y1) / 2 - (22 if sub else 0); L = layer(); circle(L, (x0 + 34 + r, cy), r, fill=True); fill(cv, L, col, a)
    label(cv, str(i + 1), x0 + 34 + r, cy - 1, r * 1.25, INK, a, 'sans_black', shadow=0)
    label(cv, QS[i], x0 + 34 + 2 * r + 24 - size * 0.35, cy, size, mix(MUTE, WHITE, on), a, 'sans_black', 'l')
    if sub: label(cv, sub, x0 + 34 + 2 * r + 24 - 10, cy + size * 0.5 + 30, 28, MUTE, a, 'sans_bold', 'l')


def ticks(cv, x, y, items, t, a, size=36, gap=None, col=TEAL, ic='check'):
    """逐条出现的要点：items=[(文字, 时刻)]"""
    gap = gap or size * 1.9
    for i, (s, ts) in enumerate(items):
        k = ease(lin(t, ts, ts + 0.35)) * a
        if k <= 0.003: continue
        yy = y + i * gap; L = layer(); circle(L, (x, yy), size * 0.58, fill=True); fill(cv, L, col, k); icon(cv, ic, x, yy, size * 0.86, INK, k)
        label(cv, s, x + size * 1.0 - size * 0.35 - 14 * (1 - k) + 6, yy, size, WHITE, k, 'sans_black', 'l')


def quote(cv, x0, y0, x1, zh, en, who, a, t, t0, col=GOLD, size=None, esize=None, hl=()):
    """大师 / 当事人原话：中文思源宋体，英文 Cormorant；逐行出现"""
    if a <= 0.003: return
    size = size or P(44, 42); esize = esize or P(32, 32); en = en or []
    need = max([text_w(s, 'serif_semi', size) for s in zh] + [text_w(s, 'corm_med', esize) for s in en or ['']]) + 44 - size * 0.35 + 56
    if need > x1 - x0:
        if VERT and need > 990: size = int(size * 990 / need); need = 990
        xc = (x0 + x1) / 2; x0, x1 = xc - need / 2, xc + need / 2      # 字比框长：框向两边加宽
    lh = size * 1.52; el = esize * 1.32; h = 54 + len(zh) * lh + (24 + len(en) * el if en else 0) + 78
    card(cv, x0, y0, x1, y0 + h, (0.055, 0.06, 0.075), 0.88 * a, None, r=20); L = layer(); rect(L, x0, y0 + 26, x0 + 6, y0 + h - 26, r=3); fill(cv, L, col, a)
    y = y0 + 40 + lh / 2
    for i, s in enumerate(zh): label(cv, s, x0 + 44 - size * 0.35, y + i * lh, size, GOLD_HI if i in hl else WHITE, a * ease(lin(t, t0 + i * 0.30, t0 + i * 0.30 + 0.5)), 'serif_semi', 'l')
    y += len(zh) * lh + 4
    for i, s in enumerate(en): label(cv, s, x0 + 44 - esize * 0.35, y + i * el, esize, (0.74, 0.77, 0.82), a * ease(lin(t, t0 + 0.4 + i * 0.2, t0 + 0.9 + i * 0.2)), 'corm_med', 'l')
    label(cv, who, x0 + 44 - 9, y0 + h - 44, 26, col, a, 'sans_bold', 'l'); return y0 + h


exec(compile(open(os.path.join(_D, 'scenes01.py'), encoding='utf-8').read(), 'scenes01.py', 'exec'))

XF = 0.36; HARD = {HIT['title']}   # 场景间：先淡出到底色再淡入；片名硬切


def _bar(cv, x0, y, x1, h, col, a):
    """细条只在一窄条画布上画（整幅找外框每帧要 0.1 秒），像素结果与整幅一致"""
    import engine as _E
    if _E.GMASK is not None: L = layer(); rect(L, x0, y, x1, y + h, r=3); fill(cv, L, col, a); return
    o = int(y) - 6; L = np.zeros((int(h) + 14, W), np.float32); rect(L, x0, y - o, x1, y - o + h, r=3); fill(cv[o:o + int(h) + 14], L, col, a)


BARX, BARY = P((40, 1040), (64, 1600)), P(152, 56); _BS = 1 - 0.62 * _smooth(np.clip((P(250, 150) - _fy) / P(200, 130), 0, 1))[:, None, None]
def chapter_bar(cv, t):
    """顶部章节栏：九段短名 + 进度细条，全程显示；竖版上面一行再写当前章节的全名"""
    if t > HIT['logo'] - 0.3: return
    chs = tl.d['chapters']; n = len(chs); X0, X1 = BARX; g = P(8, 10); A = fade(t, 0.25, HIT['logo'] - 0.3, 0.6, 0.5); st = [0.0] + [c['start'] - 0.2 for c in chs[1:]] + [HIT['logo'] - 0.3]
    T_ = 'tabv' if VERT else 'tab'; ws = [text_w(c[T_], 'sans_black', P(34, 32)) for c in chs]; pad = (X1 - X0 - sum(ws)) / n; xs = [X0 + sum(ws[:i]) + pad * i for i in range(n + 1)]          # 每段宽度随短名字数走，字和字不挤在一起
    cv *= 1 - (1 - _BS) * A; sz = P(34, 32)
    for i, c in enumerate(chs):
        k = lin(t, st[i], st[i + 1]); on_ = ease(lin(t, st[i], st[i] + 0.4)) if i else 1.0; off = ease(lin(t, st[i + 1], st[i + 1] + 0.4)); x0, x1 = xs[i] + g / 2, xs[i + 1] - g / 2
        col = mix(mix((0.56, 0.60, 0.67), GOLD_HI, on_), (0.80, 0.82, 0.86), off); label(cv, c[T_], (x0 + x1) / 2, BARY, sz, col, A, 'sans_black', shadow=0.9); y = BARY + P(30, 30)
        _bar(cv, x0, y, x1, 6, (0.34, 0.37, 0.44), 0.85 * A)
        if k > 0.004: _bar(cv, x0, y, x0 + max(6, (x1 - x0) * k), 6, mix(GOLD, mix(GOLD, (0.5, 0.5, 0.5), 0.35), off), A)
    if VERT:
        cur = max(range(n), key=lambda i: st[i] if t >= st[i] else -1)
        if cur: a = fade(t, st[cur], st[cur + 1], 0.5, 0.4) * A; _bar(cv, 48, 49, 54, 50, GOLD, a); label(cv, chs[cur]['name'], 60, 74, 34, WHITE, a, 'sans_black', anchor='l', shadow=0.85)


# ── 字幕：白字黑描边、无底条，单行；按逐字时间戳 ──
NOSUB = set(); HANG = set(); PUN = '，。：；？！、'; MAXCH = P(17, 26); NUMC = '一二三四五六七八九十百千万亿半两'      # 数字中间不断行
KEEPW = ('巴哈马群岛', '皮尔·卡丹', '批发价', '零售价', '护城河', '爱马仕', '自己的名字', '官方零售价', '出厂价', '地位信号', '山姆会员店', '关灯测试', '格蕾丝·凯莉', '圈内认同', '社会比较', '铂金包', '开市客', '凯莉包', '会员费', '经销商', '别人的目光', '好丽友派', '平底锅', '代购', '茅台', '山姆', '二手价', '定价权')      # 这些词中间不断行
def _ln(x): return sum(0.56 if ord(ch) < 128 else 1 for ch in x.strip(PUN + ' '))


def build_subs():
    out = []
    for s in tl.d['segs']:
        if s['id'] in NOSUB: continue
        tts, sub = s['text'], s['sub']
        def clauses(x):
            res = []; cur = ''
            for i, ch in enumerate(x):
                cur += ch
                if ch in PUN and not (i + 1 < len(x) and x[i + 1] in '”'): res.append(cur); cur = ''
                elif ch == '”' and len(cur) > 1 and cur[-2] in PUN: res.append(cur); cur = ''
            if cur: res.append(cur)
            return res
        cs, ss = clauses(tts), clauses(sub); assert len(cs) == len(ss), s['id']
        pos = 0; it = []
        for c, u in zip(cs, ss):
            a = s['chars'][pos][1]; b = s['chars'][pos + len(c) - 1][2]; it.append([u, a, b]); pos += len(c)
        # 长分句按词切开：优先在“的 / 了 / 在 / 和”等之后
        it2 = []
        for u, a, b in it:
            n = _ln(u)
            if n <= MAXCH + 1.5: it2.append([u, a, b]); continue          # 略超一点就整句缩小半号，不拆开
            best = None
            for j in range(4, len(u) - 4):
                if ord(u[j - 1]) < 128 and ord(u[j]) < 128: continue
                r = _ln(u[:j]) / n; sc = abs(r - 0.5) + (1.0 if u[j - 1] in NUMC and u[j] in NUMC + '年个块元岁' else 0) - (0.22 if u[j - 1] in '的了在和是让给' or u[j] == '把' else 0) + (1.0 if any(u[max(0, j - len(w_) + i_):j + i_] == w_ for w_ in KEEPW for i_ in range(1, len(w_))) else 0) + (0.12 if u[j] in '的了' else 0) - (0.1 if (ord(u[j - 1]) < 128) != (ord(u[j]) < 128) else 0) + (0 if (u[:j].count('“') == u[:j].count('”')) else 9)
                if best is None or sc < best[0]: best = (sc, j, r)
            _, j, r = best; m = a + (b - a) * r; it2 += [[u[:j], a, m], [u[j:], m, b, 'tail']]
        # 太短的（<1 秒）与同一句里相邻分句合并，合并后不超过一行
        # 合并短分句：动态规划。尽量不跨句号（。；？！），不留太短、一闪而过的行，不在顿号处断开
        n = len(it2); best = [(0.0, 0)] + [None] * n
        end = lambda k: it2[k + 1][1] if k + 1 < n else s['dur']
        for j in range(1, n + 1):
            for i in range(j - 1, -1, -1):
                L = sum(_ln(it2[k][0]) for k in range(i, j)) + 0.6 * (j - i - 1)
                if i < j - 1 and L > MAXCH + 0.7: break
                d_ = end(j - 1) - it2[i][1]; c = 0.35 + max(0.0, 1.15 - d_) * 9 + max(0.0, d_ - 2.7) * 1.8 + (1.2 if L <= 4 else 0)
                if j < n and j - i > 1 and (_ln(it2[j - 1][0]) <= 2 or it2[j - 1][0].strip(PUN) in HANG): c += 2.5          # “不过”“从此”不挂在行尾
                if j - i > 1 and len(it2[i]) > 3: c += 1.8          # 切开的后半句不再和下一分句连成一行
                for k in range(i, j - 1): c += 5.0 if it2[k][0][-1] in '。；？！' else 2.5 if it2[k][0][-1] == '：' else 0.0
                if j < n: c += 6.0 if it2[j - 1][0][-1] == '、' else 0.3 if it2[j - 1][0][-1] == '，' else 0.0
                if best[j] is None or best[i][0] + c < best[j][0]: best[j] = (best[i][0] + c, i)
        g, j = [], n
        while j > 0: i = best[j][1]; g.append([''.join(x[0] for x in it2[i:j]), it2[i][1], it2[j - 1][2]]); j = i
        it2 = g[::-1]
        for j, (u, a, b) in enumerate(it2):
            t1 = it2[j + 1][1] - 0.06 if j + 1 < len(it2) else s['speech'][1] + 0.28
            x = u
            for p in '，。：；！': x = x.strip(p).replace(p, '  ' if p != '，' else '  ')
            x = x.replace('？', '？ ').rstrip().rstrip('、')
            out.append((s['start'] + a - 0.06, s['start'] + t1, x))
    return [(a, min(b, out[i + 1][0] - 0.05) if i + 1 < len(out) else b, x) for i, (a, b, x) in enumerate(out)]


SUBS = build_subs(); SUBY = P(1470, 990)
@functools.lru_cache(64)
def _subpatch(s, size):
    f = font('sans_bold', size); pad = 20; w = int(f.getlength(s)) + 2 * pad; asc, desc = f.getmetrics(); h = asc + desc + 2 * pad
    st = Image.new('L', (w, h), 0); ImageDraw.Draw(st).text((pad, pad), s, font=f, fill=255, stroke_width=4, stroke_fill=255)
    fi_ = Image.new('L', (w, h), 0); ImageDraw.Draw(fi_).text((pad, pad), s, font=f, fill=255)
    st = np.asarray(st, np.float32) / 255; fi_ = np.asarray(fi_, np.float32) / 255; sh = np.clip(cv2.GaussianBlur(st, (0, 0), 7) * 0.9, 0, 0.8); return st, fi_, sh


def subtitle(cv, t):
    for t0, t1, s in SUBS:
        if t0 <= t < t1:
            size = P(56, 56); wmax = W - P(90, 300)
            while text_w(s, 'sans_bold', size) > wmax: size -= 1
            a = min(1.0, (t - t0) / 0.07 + 0.3); st, fi_, sh = _subpatch(s, size); z = np.zeros(st.shape + (3,), np.float32)
            check_glyphs(s, 'sans_bold')
            if _e.REC is not None: w_ = text_w(s, 'sans_bold', size); _e.rec_box('text', W / 2 - w_ / 2, SUBY - size * 0.5, W / 2 + w_ / 2, SUBY + size * 0.5, '字幕:' + s, 1.0)
            blit(cv, z, sh, W / 2, SUBY + 3, 'c', a); blit(cv, z, st, W / 2, SUBY, 'c', a); blit(cv, z + 0.985, fi_, W / 2, SUBY, 'c', a); return


def scene_weights(t):
    act = []
    for s0, s1, fn in SC:
        lead = 0 if s0 in HARD or s0 == 0 else XF / 2; tail = 0 if s1 in HARD else XF / 2
        if s0 <= t < s1:
            w = 1.0
            if lead and t < s0 + lead: w = min(w, ease((t - s0) / lead))
            if tail and t > s1 - tail: w = min(w, 1 - ease((t - (s1 - tail)) / tail))
            act.append((w, fn, s0, s1))
    return act


def draw_scenes(cv, t):
    act = scene_weights(t)
    if sum(w for w, *_ in act) < 0.999: cv += np.asarray(INK, np.float32) * (1 - sum(w for w, *_ in act))
    for w, fn, s0, s1 in act:
        _e.CUR_W = w
        if _e.REC is not None: _e.SCENE_START = [len(_e.REC), len(_e.TXT_INK)]
        if w >= 0.999: cv[:] = 0; fn(cv, t, s0, s1)
        else: tmp = np.zeros_like(cv); fn(tmp, t, s0, s1); cv += tmp * w
    _e.CUR_W = 1.0


def render(fi):
    t = fi / FPS; cv = np.zeros((H, W, 3), np.float32); draw_scenes(cv, t); chapter_bar(cv, t); finish(cv, fi, grain=0.009); subtitle(cv, t)
    if t < HIT['logo'] - 0.2: HUD.draw(cv, t)
    if t < 0.35: cv *= ease(t / 0.35)
    return cv


def to8(cv): return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[2]; load_clips()
    if mode == 'still':
        for x in sys.argv[3:]:
            t = float(x)
            try: cv2.imwrite(os.path.join(WORK, ('still_' if VERT else 'hstill_') + '%06.2f.png' % t), to8(render(int(round(t * FPS))))[..., ::-1])
            except Exception as ex: import traceback; print('ERR', t, repr(ex), traceback.format_exc().splitlines()[-3:], flush=True)
    elif mode == 'chunk':
        f0, f1, out = int(sys.argv[3]), min(int(sys.argv[4]), NF), sys.argv[5]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                              '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
        for fr in range(f0, f1):
            p.stdin.write(to8(render(fr)).tobytes())
            if (fr - f0) % 150 == 0: print('chunk', f0, fr, flush=True)
        p.stdin.close(); p.wait()
    elif mode == 'nf': print(NF)
    elif mode == 'subs':
        for a, b, x in SUBS: print('%7.2f %5.2f %s' % (a, b - a, x))
    elif mode == 'audit':
        t0, t1, step, out = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]; res = []
        for t in np.arange(t0, min(t1, TOTAL - 0.1), step):
            _e.REC = []; _e.GMASK = np.zeros((H, W), np.float32); _e.TXT_INK = []; render(int(round(t * FPS))); hits = []
            for s_, x0, y0, m, a in _e.TXT_INK:
                h, w = m.shape; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
                if xb <= xa or yb <= ya: continue
                mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; g = _e.GMASK[ya:yb, xa:xb] > 0.3; n = int((mm & g).sum()); tot = int(mm.sum())
                if a >= _e.AUD_MIN and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
        if OVERRUN: print('素材播完仍在用：', sorted({(k, r) for k, _, r in OVERRUN})[-6:])
