"""《为什么明知有更便宜的，却不愿意换？｜转换成本》全部分镜（1080×1920 · 30fps）。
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


# ═══════════════════════════ 第 03 期 · 转换成本 · 分镜 ═══════════════════════════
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


def layers3(cv, t, a, active, y0=300, done=False, cx=None, hw=240):
    """三层剖面：流程 / 工厂 / 资质，越往下越深（本段的固定导航）"""
    names = ('流程', '工厂', '资质'); cols = ((0.55, 0.70, 0.95), (0.40, 0.80, 0.72), GOLD)
    for i, n in enumerate(names):
        y = y0 + i * 62; on = (i == active) or done; c = cols[i]; cx_ = W / 2 if cx is None else cx
        card(cv, cx_ - hw, y - 24, cx_ + hw, y + 24, mix(c, INK, 0.75), (0.95 if on else 0.55) * a, c if on else (0.35, 0.37, 0.42), r=10, glow=0.6 if on else 0.0)
        label(cv, '第%s层 · 嵌进%s' % ('一二三'[i], n), cx_, y, 28, c if on else GREY, a * (1.0 if on else 0.7), 'sans_bold')


# ── 引子 · 外卖 ──
def sc_delivery(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, 0.0, 0.8))
    if 'riders' in CLIPS: vframe(cv, CLIPS['riders'], t, 0.0, 330, a, 1.0, 1.08, 8, sat=0.8, warm=0.15, contrast=1.05, gain=0.55)
    else: full(cv, 'rider', t, 0.0, T('o3'), a, sat=0.8, warm=0.2, gain=0.5)
    shade(cv, 0.4, 0.85, 0.12)
    s, o = pop(t, HIT['subsidy'] - 0.2, 0.5)
    big(cv, '补贴大战', W / 2, 300, 120, a=o, scale=0.9 + 0.1 * s, grad=REDG, glow=0.5)
    label(cv, '2025 年夏 · 外卖', W / 2, 410, 34, WHITE, o, 'sans_bold')
    if t < T('o3') - 0.1:
        tu = WT('o2', '八亿'); o2 = ease(lin(t, tu - 0.4, tu + 0.2))
        stat(cv, W / 2, 1050, '8', '亿+', o2, size=190, usize=64, grad=GOLDG)
        label(cv, '美团 · 过去 12 个月交易用户', W / 2, 1200, 34, WHITE, o2, 'sans_bold')
        cred(cv, ['v_riders' if 'riders' in CLIPS else 'rider'], a)
        return
    # o3：份额从约七成到 43 / 42；o4：一个季度亏 141 亿
    o3 = ease(lin(t, T('o3') - 0.1, T('o3') + 0.4)); dim(cv, 1 - 0.75 * o3)
    k = ease(lin(t, WT('o3', '一年后') - 0.2, WT('o3', '四十三')))
    label(cv, '外卖份额', W / 2, 560, 40, WHITE, o3, 'serif_black')
    rows = (('美团', 0.70, 0.43, GOLD), ('淘宝闪购', 0.20, 0.42, (1.0, 0.55, 0.35)), ('京东', 0.10, 0.15, (0.85, 0.30, 0.30)))
    for i, (n, v0, v1, col) in enumerate(rows):
        y = 680 + i * 120; v = v0 + (v1 - v0) * k
        label(cv, n, 120, y, 36, col, o3, 'sans_black', anchor='l')
        bar(cv, 330, y, 900, v, col, o3, 44)
        label(cv, '%d%%' % round(v * 100) if k > 0.5 else '约 %d 成' % round(v * 10) if i == 0 else '', 960, y, 32, col, o3 if (k > 0.5 or i == 0) else 0, 'oswald' if k > 0.5 else 'sans_bold', anchor='r')
    label(cv, '大战前：第三方按 GMV 估算' if k < 0.5 else '2026 年二季度：艾瑞咨询口径（与前者口径不同）', W / 2, 1030, 26, GREY, o3, 'sans_med')
    if t > T('o4') - 0.2:
        s, o = pop(t, HIT['loss'] - 0.2, 0.5)
        stat(cv, W / 2, 1170, '−141', '亿元', o, col=RED, size=130, usize=50, grad=REDG)
        label(cv, '美团核心本地商业 · 2025 年三季度经营亏损', W / 2, 1270, 28, WHITE, o, 'sans_bold')
    source(cv, '美团 2025 年三季度业绩；艾瑞咨询 2026 上半年外卖市场报告；雷峰网按日 GMV 估算', o3, y=1330)
    cred(cv, ['v_riders' if 'riders' in CLIPS else 'rider'], a)


# ── 引子 · VMware ──
def sc_vmware(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.5))
    full(cv, 'servers', t, T('o5') - 0.3, T('o9'), a, sat=0.4, warm=-0.3, contrast=1.1, gain=0.42)
    shade(cv, 0.45, 0.85, 0.12)
    if t < T('o6') - 0.1:
        big(cv, '同一时间', W / 2, 700, 96, a=a, color=WHITE, glow=0.2)
        label(cv, '全球企业的机房里', W / 2, 840, 44, COLD, a, 'sans_bold')
        cred(cv, ['servers'], a); return
    o6 = ease(lin(t, T('o6') - 0.2, T('o6') + 0.3))
    big(cv, 'VMware', W / 2, 300, 110, a=o6, fname='playfair', color=(0.85, 0.90, 1.0), glow=0.3)
    label(cv, '企业机房里最常见的虚拟化软件', W / 2, 410, 32, WHITE, o6, 'sans_bold')
    if t < T('o7') - 0.1:
        ob = ease(lin(t, WT('o6', '博通') - 0.3, WT('o6', '博通') + 0.2))
        label(cv, '2023.11 · 博通完成收购', W / 2, 560, 38, GOLD_HI, ob, 'sans_black')
        op = ease(lin(t, WT('o6', '永久授权') - 0.3, WT('o6', '永久授权') + 0.2))
        chip(cv, '永久授权', 330, 760, op, GREY, 42, (0.10, 0.10, 0.12))
        strike(cv, 330, 760, text_w('永久授权', 'sans_bold', 42) + 60, ease(lin(t, WT('o6', '取消') - 0.1, WT('o6', '取消') + 0.4)), op)
        label(cv, '→', 560, 760, 60, GREY, op, 'sans_med')
        os_ = ease(lin(t, WT('o6', '订阅') - 0.3, WT('o6', '订阅') + 0.2))
        chip(cv, '按年订阅 · 打包', 790, 760, os_, GOLD, 40, (0.12, 0.10, 0.06))
        cred(cv, ['servers'], a); return
    if t < T('o8') - 0.1:
        o7 = ease(lin(t, T('o7') - 0.2, T('o7') + 0.3))
        label(cv, '续约账单涨了多少？', W / 2, 560, 40, WHITE, o7, 'serif_black')
        dist = (('< 25%', 0.31), ('25–49%', 0.33), ('50–99%', 0.12), ('> 100%', 0.14))
        for i, (n, v) in enumerate(dist):
            y = 670 + i * 100; kk = ease(lin(t, T('o7') + 0.3 + 0.25 * i, T('o7') + 0.8 + 0.25 * i))
            label(cv, '涨' + n, 140, y, 34, WHITE, o7, 'sans_bold', anchor='l')
            bar(cv, 360, y, 860, v / 0.4 * kk, mix(GOLD, RED, i / 3), o7, 40)
            label(cv, '%d%%' % round(v * 100), 950, y, 32, GOLD_HI, o7 * kk, 'oswald', anchor='r')
        o86 = ease(lin(t, WT('o7', '百分之八十六') - 0.3, WT('o7', '百分之八十六') + 0.2))
        stat(cv, W / 2, 1150, '86%', '', o86, size=120, grad=REDG, col=RED)
        label(cv, '正在想办法少用它', W / 2, 1255, 34, WHITE, o86, 'sans_bold')
        source(cv, 'CloudBolt 2026 年 1 月调查（北美 302 家千人以上企业；该公司销售迁移工具）', o7, y=1330)
        return
    o8 = ease(lin(t, T('o8') - 0.2, T('o8') + 0.3))
    label(cv, '两年后', W / 2, 540, 40, WHITE, o8, 'serif_black')
    dots(cv, 165, 620, 10, 5, 75, 43, o8, on=(0.85, 0.40, 0.35))
    o4 = ease(lin(t, HIT['four'] - 0.3, HIT['four'] + 0.2))
    L = layer()
    for i in range(2): circle(L, (165 + i * 75, 620), 36, 4)
    stroke_layer(cv, L, GOLD_HI, o4, glow=1.5)
    label(cv, '想少用：86%　　真正搬走：4%', W / 2, 1010, 34, GOLD_HI, o4, 'sans_bold')
    og = ease(lin(t, HIT['growth'] - 0.3, HIT['growth'] + 0.2))
    stat(cv, W / 2, 1150, '+26%', '', og, size=120, grad=GOLDG)
    label(cv, '博通基础设施软件收入 · 2025 财年 270 亿美元', W / 2, 1255, 30, WHITE, og, 'sans_bold')
    source(cv, 'CloudBolt 2026 年 1 月调查；博通 2025 财年第四季度业绩公告', o8, y=1330)


# ── 引子 · 反差 → 问题 ──
def sc_contrast(cv, t):
    bg(cv, t, (0.07, 0.06, 0.08))
    if t < T('o10') - 0.1:
        a = ease(lin(t, T('o9') - 0.3, T('o9') + 0.4))
        pic(cv, 'rider', 0, 160, W // 2 - 4, 1260, a, 1.25, sat=0.6, warm=0.1, gain=0.45)
        pic(cv, 'servers', W // 2 + 4, 160, W, 1260, a, 1.25, sat=0.4, warm=-0.3, gain=0.45)
        L = layer(); line(L, (W / 2, 160), (W / 2, 1260), 3); stroke_layer(cv, L, GOLD, 0.8 * a, glow=1.2)
        o1 = ease(lin(t, WT('o9', '一边是') - 0.2, WT('o9', '一边是') + 0.3))
        stat(cv, W / 4, 560, '8', '亿用户', o1, size=130, usize=44, grad=GOLDG)
        label(cv, '补贴一来', W / 4, 720, 38, WHITE, o1, 'sans_bold'); label(cv, '份额被分走一大块', W / 4, 780, 34, (1.0, 0.65, 0.58), o1, 'sans_black')
        o2 = ease(lin(t, WT('o9', '被骂') - 0.2, WT('o9', '被骂') + 0.3))
        label(cv, '骂声一片', W * 3 / 4, 560, 56, (1.0, 0.65, 0.58), o2, 'serif_black')
        label(cv, '客户却', W * 3 / 4, 720, 38, WHITE, o2, 'sans_bold'); label(cv, '走不掉', W * 3 / 4, 790, 56, GOLD, o2, 'serif_black')
        cred(cv, ['rider', 'servers'], a); return
    if t < T('o11') - 0.1:
        a = ease(lin(t, T('o10') - 0.2, T('o10') + 0.3))
        for i, (s_, key) in enumerate((('用户多少', '用户多少'), ('口碑好坏', '口碑好坏'))):
            o = ease(lin(t, WT('o10', key) - 0.2, WT('o10', key) + 0.2))
            chip(cv, s_, (330, 750)[i], 520, o, GREY, 40, (0.10, 0.10, 0.12)); strike(cv, (330, 750)[i], 520, text_w(s_, 'sans_bold', 40) + 60, ease(lin(t, WT('o10', key) + 0.2, WT('o10', key) + 0.6)), o)
        ob = ease(lin(t, WT('o10', '一笔账') - 0.3, WT('o10', '一笔账') + 0.2))
        balance(cv, t, W / 2, 860, ob, tilt=0.0)
        big(cv, '离开，要付出多少代价', W / 2, 1180, 64, a=ease(lin(t, WT('o10', '离开') - 0.3, WT('o10', '离开') + 0.2)), grad=GOLDG, glow=0.4)
        return
    a = ease(lin(t, T('o11') - 0.1, T('o11') + 0.4)); DUST.draw(cv, t, GOLD, 0.3)
    label(cv, '这一期，算这笔账', W / 2, CY - 160, 44, GREY, a, 'serif_semi', track=0.1)
    big(cv, '为什么明知有更便宜的，', W / 2, CY - 20, 70, a=ease(lin(t, WT('o11', '为什么') - 0.3, WT('o11', '为什么'))), color=WHITE, glow=0.2)
    big(cv, '却不愿意换？', W / 2, CY + 100, 92, a=ease(lin(t, WT('o11', '不愿意') - 0.3, WT('o11', '不愿意'))), grad=GOLDG, glow=0.5)


def balance(cv, t, cx, cy, a, tilt=0.0, left='好处', right='代价', lc=TEAL, rc=GOLD, size=40):
    """天平：tilt>0 右边（代价）沉"""
    if a <= 0.003: return
    ang = tilt * 0.22; ca, sa = math.cos(ang), math.sin(ang)
    L = layer(); line(L, (cx, cy - 200), (cx, cy + 120), 5); line(L, (cx - 120, cy + 120), (cx + 120, cy + 120), 5)
    px, py = cx, cy - 200; arm = 300
    lx, ly = px - arm * ca, py - arm * sa; rx, ry = px + arm * ca, py + arm * sa
    line(L, (lx, ly), (rx, ry), 5); circle(L, (px, py), 12, fill=True)
    for x, y in ((lx, ly), (rx, ry)):
        line(L, (x, y), (x - 80, y + 120), 3); line(L, (x, y), (x + 80, y + 120), 3); line(L, (x - 100, y + 120), (x + 100, y + 120), 5)
    stroke_layer(cv, L, (0.80, 0.82, 0.88), a, glow=0.5)
    label(cv, left, lx, ly + 170, size, lc, a, 'sans_black'); label(cv, right, rx, ry + 170, size, rc, a, 'sans_black')


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.35)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 60 + 900 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    # 一道门框：门里是金光，门外的人要不要走出去
    L = layer(); k = ease(lin(u, 0.0, 0.8)); rect(L, W / 2 - 380, CY - 470, W / 2 + 380, CY + 330, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.55 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '为什么明知', W / 2, CY - 260, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '有更便宜的，', W / 2, CY - 130, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '却不愿意换？', W / 2, CY, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '转换成本', W / 2, CY + 170, 72, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'SWITCHING COSTS', W / 2, CY + 245, 28, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 03 期', W / 2, CY + 295, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ── 01 · 一笔离开的账 ──
def sc_phone(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('p1') - 0.2, T('p1') + 0.4))
    if t < T('p4') - 0.1:
        pic(cv, 'phone', 140, 360, 940, 980, a * (1 - 0.6 * ease(lin(t, T('p2'), T('p2') + 0.6))), 1.1, sat=0.8, gain=0.7, edge=(0.6, 0.6, 0.65))
        label(cv, '换手机号', W / 2, 300, 56, WHITE, a, 'serif_black')
        o2 = ease(lin(t, T('p2') - 0.1, T('p2') + 0.4)); cx, cy = W / 2, 670
        L = layer()
        nodes = (('银行卡', '银行卡', -330, -180), ('支付', '支付', 330, -180), ('社交账号', '社交账号', -330, 180), ('工作联系人', '联系人', 330, 180))
        cut = ease(lin(t, WT('p3', '携号转网') - 0.2, WT('p3', '携号转网') + 0.5))
        for n, key, dx, dy in nodes:
            ok = ease(lin(t, WT('p2', key) - 0.2, WT('p2', key) + 0.2))
            if ok > 0: line(L, (cx, cy), (cx + dx * ok, cy + dy * ok), 3)
        stroke_layer(cv, L, GOLD, o2 * 0.8, glow=0.8)
        card(cv, cx - 190, cy - 55, cx + 190, cy + 55, (0.12, 0.10, 0.07), 0.95 * o2, GOLD, r=55, glow=0.8)
        label(cv, '138 •••• ••••', cx, cy, 40, GOLD_HI, o2, 'oswald')
        for n, key, dx, dy in nodes:
            ok = ease(lin(t, WT('p2', key) - 0.2, WT('p2', key) + 0.2))
            chip(cv, n, cx + dx, cy + dy, ok * o2, WHITE, 32, (0.10, 0.10, 0.12))
        if t > T('p3') - 0.2:
            o3 = ease(lin(t, T('p3') - 0.2, T('p3') + 0.3))
            card(cv, 190, 1000, 890, 1180, (0.06, 0.12, 0.10), 0.94 * o3, TEAL, r=16, glow=0.6)
            label(cv, '2019.11 · 携号转网全国推开', W / 2, 1060, 38, TEAL, o3, 'sans_black')
            label(cv, '换运营商，不用再换号码', W / 2, 1125, 32, WHITE, o3, 'sans_bold')
        cred(cv, ['phone'], a); return
    # p4：1700 万 / 16.43 亿；p5：合约、套餐还绑着
    o5 = ease(lin(t, T('p5') - 0.2, T('p5') + 0.3)) * float(t > T('p5') - 0.2)
    o4 = ease(lin(t, T('p4') - 0.2, T('p4') + 0.3)) * (1 - o5)
    label(cv, '到 2021 年底，累计携号转网', W / 2, 300, 40, WHITE, o4, 'serif_black')
    k = ease(lin(t, WT('p4', '一千七百万') - 0.3, WT('p4', '百分之一', end=True)))
    dots(cv, 135, 420, 10, 10, 90, 1 if k > 0.5 else 0, o4, on=GOLD_HI)
    if k > 0.5:
        L = layer(); circle(L, (135, 420), 40, 4); stroke_layer(cv, L, GOLD_HI, o4, glow=2.0)
    op = ease(lin(t, WT('p4', '百分之一') - 0.3, WT('p4', '百分之一') + 0.2)) * (1 - o5)
    stat(cv, W / 2, 1360 - 230, '1%', '', op, size=120, grad=GOLDG)
    label(cv, '1700 万 ÷ 16.43 亿部手机 ≈ 1%', W / 2, 1230, 30, WHITE, op, 'sans_bold')
    source(cv, '工信部 2021-12 讲话；工信部《2021 年通信业统计公报》', o4 + o5, y=1330)
    if o5 > 0:
        label(cv, '号码能带走了，可……', W / 2, 520, 44, WHITE, o5, 'serif_black')
        for i, (n, key) in enumerate((('合约期没到', '合约期'), ('套餐还绑着', '套餐'), ('好处不够大', '好处'))):
            oo = ease(lin(t, WT('p5', key) - 0.2, WT('p5', key) + 0.2))
            chip(cv, n, W / 2, 680 + i * 130, oo * o5, (1.0, 0.65, 0.58) if i < 2 else GREY, 42, (0.14, 0.07, 0.07))
        label(cv, '这笔账，还是算不过来', W / 2, 1110, 44, GOLD, ease(lin(t, WT('p5', '这笔账') - 0.3, WT('p5', '这笔账') + 0.2)) * o5, 'sans_black')


def sc_bill(cv, t):
    """p6–p10 第一性原理：天平 → 转换成本 → 三类 → 先抢后赚 → 锁得住吗"""
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.2)
    if t < T('p8') - 0.1:
        a = ease(lin(t, T('p6') - 0.2, T('p6') + 0.4))
        label(cv, '换不换，算一笔账', W / 2, 300, 52, WHITE, a, 'serif_black')
        u = t - T('p7'); tilt = 0.0 if t < T('p7') else 0.9 * math.sin(min(u, 1.5) * 3.2) * math.exp(-u * 0.9) + (0.8 if t > WT('p7', '代价大') else 0) * ease(lin(t, WT('p7', '代价大') - 0.2, WT('p7', '代价大') + 0.4))
        if t > WT('p7', '好处大') - 0.1 and t < WT('p7', '代价大') - 0.1: tilt = -0.8 * ease(lin(t, WT('p7', '好处大') - 0.1, WT('p7', '好处大') + 0.3))
        balance(cv, t, W / 2, 760, a, tilt=tilt, left='换过去的好处', right='离开的全部代价', size=36)
        o1 = ease(lin(t, WT('p7', '好处大') - 0.2, WT('p7', '好处大') + 0.2)) * (1 - ease(lin(t, WT('p7', '代价大') - 0.3, WT('p7', '代价大'))))
        label(cv, '好处大 → 换', W / 2, 1060, 44, TEAL, o1, 'sans_black')
        o2 = ease(lin(t, WT('p7', '代价大') - 0.2, WT('p7', '代价大') + 0.2))
        label(cv, '代价大 → 留下', W / 2, 1060, 44, GOLD, o2, 'sans_black')
        s, o = pop(t, HIT['cost'] - 0.2, 0.5)
        big(cv, '转换成本', W / 2, 1200, 96, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
        return
    if t < T('p9') - 0.1:
        a = ease(lin(t, T('p8') - 0.2, T('p8') + 0.3))
        label(cv, '它从来不只是钱', W / 2, 300, 52, WHITE, a, 'serif_black')
        cards = (('第一类', '钱', '违约金、新系统的费用', '第一类'), ('第二类', '时间 · 精力 · 风险', '重新学、重新适应，还可能出错', '第二类'),
                 ('第三类', '关系', '熟悉的人、习惯，甚至一部分身份', '第三类'))
        for i, (h, n, d, key) in enumerate(cards):
            s, o = pop(t, WT('p8', key) - 0.15, 0.45); y = 520 + i * 250
            col = (COLD, TEAL, GOLD)[i]
            card(cv, 90, y - 100, 990, y + 100, mix(col, INK, 0.8), 0.92 * o, col, r=16, glow=0.6)
            label(cv, h, 140, y - 50, 28, GREY, o, 'sans_med', anchor='l')
            label(cv, n, 140, y + 5, 52, col, o, 'sans_black', anchor='l')
            label(cv, d, 140, y + 62, 30, WHITE, o, 'sans_med', anchor='l')
        source(cv, 'Burnham, Frels & Mahajan (2003)：财务、程序、关系三类转换成本', a, y=1330)
        return
    a = ease(lin(t, T('p9') - 0.2, T('p9') + 0.3))
    label(cv, '转换成本越高，对老客户越有定价余地', W / 2, 300, 40, WHITE, a, 'serif_black')
    # 先抢后赚：价格曲线先低后高
    x0, x1, y0, y1 = 140, 940, 470, 980
    L = layer(); line(L, (x0, y1), (x1, y1), 2); line(L, (x0, y0), (x0, y1), 2); stroke_layer(cv, L, GREY, a * 0.6)
    k = eout(lin(t, WT('p9', '先用') - 0.2, WT('p9', '赚回来', end=True)))
    pts = [(x0 + (x1 - x0) * u, y1 - (y1 - y0) * (0.25 if u < 0.42 else 0.25 + 0.6 * ease((u - 0.42) / 0.3))) for u in np.linspace(0, k, 40)]
    if len(pts) > 1:
        L = layer(); poly(L, pts, 5); stroke_layer(cv, L, GOLD, a, glow=1.0)
    label(cv, '先用低价抢新客户', x0 + 200, y1 - 200, 32, TEAL, ease(lin(t, WT('p9', '先用') - 0.2, WT('p9', '先用') + 0.3)), 'sans_bold')
    label(cv, '锁住后，从老客户身上赚回来', x0 + 520, y0 - 10, 32, GOLD_HI, ease(lin(t, WT('p9', '锁住') - 0.2, WT('p9', '锁住') + 0.3)), 'sans_bold')
    label(cv, '价格', x0 - 10, y0 - 30, 26, GREY, a, 'sans_med', anchor='l'); label(cv, '时间 →', x1, y1 + 40, 26, GREY, a, 'sans_med', anchor='r')
    source(cv, 'Farrell & Klemperer (2007)：有转换成本的市场里常见的“先让利、后赚回”定价', a, y=1330)
    if t > T('p10') - 0.2:
        o = ease(lin(t, T('p10') - 0.2, T('p10') + 0.3))
        card(cv, 110, 1060, 970, 1250, (0.12, 0.10, 0.07), 0.94 * o, GOLD, r=16, glow=0.6)
        label(cv, '补贴 = 花在“先抢过来”的钱', W / 2, 1120, 38, WHITE, o, 'sans_black')
        label(cv, '抢过来之后，锁得住吗？', W / 2, 1190, 40, GOLD_HI, ease(lin(t, WT('p10', '锁得住') - 0.3, WT('p10', '锁得住') + 0.2)), 'sans_black')


# ── 02 · 外卖为什么锁不住 ──
APPS = (('美团', (1.0, 0.80, 0.20)), ('饿了么', (0.25, 0.60, 1.0)), ('京东', (0.90, 0.25, 0.25)))


def sc_waimai(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('m3') - 0.1:
        a = ease(lin(t, T('m1') - 0.2, T('m1') + 0.4))
        full(cv, 'rider2', t, T('m1') - 0.2, T('m3'), a, sat=0.7, warm=0.1, gain=0.32)
        label(cv, '回到外卖', W / 2, 300, 56, WHITE, a, 'serif_black')
        o = ease(lin(t, T('m2') - 0.2, T('m2') + 0.3))
        # 手机里三个 App，来回一滑
        card(cv, 340, 440, 740, 1100, (0.08, 0.08, 0.10), 0.95 * o, (0.6, 0.6, 0.65), r=40, glow=0.3)
        sel = int((t - T('m2')) * 1.5) % 3 if t > T('m2') else 0
        for i, (n, col) in enumerate(APPS):
            y = 560 + i * 170; on = i == sel
            card(cv, 400, y - 60, 680, y + 60, mix(col, INK, 0.55 if on else 0.8), 0.95 * o, col if on else (0.35, 0.37, 0.42), r=24, glow=0.8 if on else 0)
            label(cv, n, W / 2, y, 40, WHITE if on else GREY, o, 'sans_black')
        label(cv, '换一个 App：几秒钟', W / 2, 1170, 44, GOLD_HI, ease(lin(t, WT('m2', '几秒钟') - 0.3, WT('m2', '几秒钟') + 0.2)), 'sans_black')
        chips = ('数据不用搬', '流程不用学', '关系不用放')
        for i, (n, key) in enumerate(zip(chips, ('地址', '流程', '关系'))):
            oo = ease(lin(t, WT('m2', key) - 0.2, WT('m2', key) + 0.2))
            chip(cv, n, (220, 540, 860)[i], 1270, oo * o, TEAL, 30, (0.06, 0.12, 0.10))
        cred(cv, ['rider2'], a); return
    if t < T('m5') - 0.1:
        a = ease(lin(t, T('m3') - 0.2, T('m3') + 0.3))
        label(cv, '几个 App 都装着，哪家便宜点哪家', W / 2, 300, 40, WHITE, a, 'serif_black')
        k = ease(lin(t, T('m3') + 0.3, WT('m3', '七千七百六十一万')))
        cs = ((W / 2 - 140, 600), (W / 2 + 140, 600), (W / 2, 830))
        for (n, col), (x, y) in zip(APPS, cs):
            L = layer(); circle(L, (x, y), 210 * k + 1, fill=True); fill(cv, L, col, 0.22 * a)
            L = layer(); circle(L, (x, y), 210 * k + 1, 4); stroke_layer(cv, L, col, 0.9 * a, glow=0.6)
        for (n, col), (x, y), (dx, dy) in zip(APPS, cs, ((-110, -90), (110, -90), (0, 120))):
            label(cv, n, x + dx, y + dy, 36, col, a * ease((k - 0.9) / 0.1), 'sans_black')
        o = ease(lin(t, WT('m3', '七千七百六十一万') - 0.3, WT('m3', '七千七百六十一万') + 0.2))
        stat(cv, W / 2, 1140, '7761', '万', o, size=100, usize=44, grad=GOLDG)
        label(cv, '同时用三个 App 的用户 · 一年 +32.4%', W / 2, 1250, 32, GOLD_HI, o, 'sans_bold')
        source(cv, 'QuestMobile《2025 即时零售行业流量竞争分析报告》', a, y=1330)
        if t > T('m4') - 0.2:
            o4 = ease(lin(t, T('m4') - 0.2, T('m4') + 0.3)); dim(cv, 1 - 0.92 * o4)
            c = (W / 2, 760); R = 260; L = layer()
            for i in range(2):
                a0 = i * 180 + 20; a1 = a0 + 140
                pts = [(c[0] + R * math.sin(math.radians(d)), c[1] - R * math.cos(math.radians(d))) for d in np.linspace(a0, a1, 24)]
                poly(L, pts, 5); arrow(L, pts[-2], pts[-1], 5, 20)
            stroke_layer(cv, L, RED, o4, glow=1.0)
            chip(cv, '补贴抢过来', c[0] + R + 0, c[1], o4, GOLD, 34, (0.12, 0.10, 0.06), anchor='r')
            chip(cv, '补贴被抢走', c[0] - R, c[1], o4, RED, 34, (0.14, 0.06, 0.06), anchor='l')
            label(cv, '钱花在“先抢过来”，后面却锁不住', W / 2, 1130, 38, (1.0, 0.70, 0.62), o4, 'sans_black')
        return
    a = ease(lin(t, T('m5') - 0.2, T('m5') + 0.3))
    s, o = pop(t, HIT['notlocked'] - 0.4, 0.5)
    big(cv, '用户多', W / 2, 520, 110, a=a, color=WHITE, glow=0.2)
    big(cv, '≠ 离不开', W / 2, 670, 110, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
    if t > T('m6') - 0.2:
        o6 = ease(lin(t, T('m6') - 0.2, T('m6') + 0.3))
        label(cv, '那什么样的客户，才真正离不开？', W / 2, 860, 40, WHITE, o6, 'sans_bold')
        label(cv, '产品嵌得越深，离开就越难', W / 2, 930, 40, GOLD_HI, ease(lin(t, WT('m6', '嵌得越深') - 0.3, WT('m6', '嵌得越深') + 0.2)), 'sans_black')
        layers3(cv, t, ease(lin(t, WT('m6', '一层一层') - 0.3, WT('m6', '一层一层') + 0.3)), -1, 1060)


# ── 03 · 条件一：嵌得深 ──
def sc_sap(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('s1') - 0.2, T('s1') + 0.4))
    label(cv, '条件一：嵌得深', W / 2, 200, 40, GOLD, a, 'serif_black')
    layers3(cv, t, a, 0, 270)
    if t < T('s4') - 0.1:
        o = ease(lin(t, T('s2') - 0.2, T('s2') + 0.3))
        pic(cv, 'sap_hq', 90, 470, 990, 830, o, 1.1, sat=0.85, gain=0.75, edge=COLD)
        label(cv, 'SAP · 企业管理系统（ERP）', W / 2, 880, 36, WHITE, o, 'sans_black')
        c = (W / 2, 1100); mods = ('采购', '库存', '生产', '财务', '工资')
        L = layer()
        for i, m in enumerate(mods):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; x, y = c[0] + 300 * math.cos(ang), c[1] + 150 * math.sin(ang)
            if ease(lin(t, WT('s2', m) - 0.2, WT('s2', m) + 0.2)) > 0.5: spoke(L, c, (x, y), 60)
        stroke_layer(cv, L, COLD, o * 0.8, glow=0.6)
        chip(cv, 'SAP', c[0], c[1], o, COLD, 40, (0.08, 0.10, 0.14))
        for i, m in enumerate(mods):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; x, y = c[0] + 300 * math.cos(ang), c[1] + 150 * math.sin(ang)
            chip(cv, m, x, y, ease(lin(t, WT('s2', m) - 0.2, WT('s2', m) + 0.2)) * o, WHITE, 30)
        if t > T('s3') - 0.2:
            label(cv, '流程、数据、员工的习惯，都长在了系统里', W / 2, 1270, 32, GOLD_HI, ease(lin(t, T('s3') - 0.2, T('s3') + 0.3)), 'sans_bold')
        cred(cv, ['sap_hq'], o); return
    if t < T('s8') - 0.1:
        o = ease(lin(t, T('s4') - 0.2, T('s4') + 0.3))
        pic(cv, 'lidl', 90, 470, 990, 800, o, 1.1, sat=0.85, gain=0.75, edge=(0.9, 0.75, 0.2))
        label(cv, 'Lidl · 德国超市巨头', W / 2, 850, 36, WHITE, o, 'sans_black')
        # 时间线 2011 → 2018
        x0, x1, y = 150, 930, 960; k = eout(lin(t, T('s5'), WT('s7', '叫停', end=True)))
        L = layer(); line(L, (x0, y), (x0 + (x1 - x0) * k, y), 5); stroke_layer(cv, L, GOLD, o, glow=1.0)
        label(cv, '2011 启动', x0, y + 45, 28, GOLD_HI, ease(lin(t, T('s5') - 0.2, T('s5') + 0.2)), 'sans_bold', anchor='l')
        label(cv, '2018 叫停', x1, y + 45, 28, RED, ease(lin(t, HIT['lidl'] - 0.3, HIT['lidl'])), 'sans_bold', anchor='r')
        if t > T('s6') - 0.2:
            o6 = ease(lin(t, T('s6') - 0.2, T('s6') + 0.3)) * (1 - ease(lin(t, T('s7') - 0.3, T('s7'))))
            chip(cv, 'Lidl：按进货价核算', 330, 1110, ease(lin(t, WT('s6', '进货价') - 0.2, WT('s6', '进货价') + 0.2)) * o6, GOLD, 30)
            chip(cv, 'SAP：按售价核算', 770, 1110, ease(lin(t, WT('s6', '售价') - 0.2, WT('s6', '售价') + 0.2)) * o6, COLD, 30)
            label(cv, '≠', W / 2 + 10, 1110, 50, RED, ease(lin(t, WT('s6', '售价') + 0.1, WT('s6', '售价') + 0.4)) * o6, 'sans_black')
            label(cv, '让软件反过来迁就自己', W / 2, 1210, 34, (1.0, 0.65, 0.58), ease(lin(t, WT('s6', '迁就') - 0.3, WT('s6', '迁就') + 0.2)) * o6, 'sans_bold')
        if t > T('s7') - 0.2:
            o7 = ease(lin(t, T('s7') - 0.2, T('s7') + 0.3))
            stat(cv, W / 2, 1110, '≈ 5', '亿欧元', ease(lin(t, WT('s7', '五亿') - 0.3, WT('s7', '五亿') + 0.2)), col=RED, size=110, usize=44, grad=REDG)
            label(cv, '最后退回了旧系统', W / 2, 1220, 36, WHITE, ease(lin(t, WT('s7', '退回') - 0.3, WT('s7', '退回') + 0.2)), 'sans_black')
            source(cv, '据报道（Lebensmittelzeitung，业内估计；Lidl 与 SAP 未确认金额）', o7, y=1290)
        cred(cv, ['lidl'], o); return
    o10 = ease(lin(t, T('s10') - 0.2, T('s10') + 0.3)) * float(t > T('s10') - 0.2)
    os_ = ease(lin(t, T('s8') - 0.2, T('s8') + 0.3)); o = os_ * (1 - o10)
    label(cv, 'SAP 自己的老客户，升级新版本', W / 2, 520, 40, WHITE, o, 'serif_black')
    f = 0.39 * eout(lin(t, WT('s8', '百分之三十九') - 0.6, WT('s8', '百分之三十九') + 0.2))
    ring(cv, (W / 2, 760), 170, f, COLD, o)
    stat(cv, W / 2, 750, '%d%%' % round(f * 100), '', o, size=90, col=COLD)
    label(cv, '约 3.5 万家老版本（ECC）客户中签约迁移的比例 · 2024 年底', W / 2, 980, 26, GREY, o, 'sans_med')
    if t > T('s9') - 0.2:
        o9 = ease(lin(t, T('s9') - 0.2, T('s9') + 0.3)) * (1 - o10); x0, x1, y = 160, 920, 1100
        L = layer(); line(L, (x0, y), (x1, y), 4); stroke_layer(cv, L, GREY, o9 * 0.7)
        for x, yr, d, col, key in ((x0 + 260, '2027', '主流维护结束', COLD, '二零二七'), (x1 - 40, '2030', '多付维护费可用到', GOLD, '二零三零')):
            oo = ease(lin(t, WT('s9', key) - 0.2, WT('s9', key) + 0.2)) * o9
            L = layer(); circle(L, (x, y), 12, fill=True); stroke_layer(cv, L, col, oo, glow=1.2)
            label(cv, yr, x, y - 45, 36, col, oo, 'oswald'); label(cv, d, x, y + 45, 26, WHITE, oo, 'sans_med')
    if o10 > 0:
        big(cv, '宁可多付钱，也要晚点搬', W / 2, 680, 60, a=o10, color=WHITE, glow=0.2)
        s, oo = pop(t, HIT['pricing'] - 0.3, 0.5)
        big(cv, '多付的钱 = 定价权', W / 2, 820, 76, a=oo, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
    source(cv, 'Gartner（The Register 转述）；SAP 维护政策（延长维护加收 2%）', os_, y=1330)


def sc_dcs(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('s11') - 0.2, T('s11') + 0.4))
    full(cv, 'chemplant', t, T('s11') - 0.2, T('s15'), a * 0.9, sat=0.6, warm=0.1, gain=0.28)
    label(cv, '条件一：嵌得深', W / 2, 200, 40, GOLD, a, 'serif_black')
    layers3(cv, t, a, 1, 270)
    if t < T('s14') - 0.1:
        o = ease(lin(t, T('s12') - 0.2, T('s12') + 0.3))
        pic(cv, 'ctrlroom', 90, 480, 990, 820, o, 1.1, sat=0.8, gain=0.75, edge=TEAL)
        label(cv, 'DCS · 集散控制系统 · 管着整座工厂', W / 2, 870, 34, WHITE, o, 'sans_black')
        for i, (n, key) in enumerate((('温度', '温度'), ('压力', '压力'), ('流量', '流量'))):
            oo = ease(lin(t, WT('s12', key) - 0.2, WT('s12', key) + 0.2)) * o; x = 250 + i * 290
            v = 0.5 + 0.3 * math.sin(t * 1.7 + i * 2)
            L = layer(); arc(L, (x, 1010), 70, -120, 120, 8); stroke_layer(cv, L, (0.25, 0.27, 0.30), oo)
            L = layer(); arc(L, (x, 1010), 70, -120, -120 + 240 * v, 8); stroke_layer(cv, L, TEAL, oo, glow=0.8)
            label(cv, n, x, 1110, 30, WHITE, oo, 'sans_bold')
        if t > T('s13') - 0.2:
            o13 = ease(lin(t, T('s13') - 0.2, T('s13') + 0.3))
            card(cv, 120, 1160, 960, 1260, (0.10, 0.10, 0.12), 0.94 * o13, TEAL, r=14, glow=0.4)
            label(cv, '一用十年以上 · 要换得等全厂停车检修', W / 2, 1210, 32, TEAL, o13, 'sans_bold')
        cred(cv, ['ctrlroom', 'chemplant'], a); return
    o = ease(lin(t, T('s14') - 0.2, T('s14') + 0.3))
    label(cv, '中控技术 · DCS 国内占有率 · 2024', W / 2, 520, 38, WHITE, o, 'serif_black')
    f = 0.404 * eout(lin(t, WT('s14', '百分之四十点四') - 0.6, WT('s14', '百分之四十点四') + 0.2))
    ring(cv, (W / 2 - 200, 780), 150, f, TEAL, o)
    stat(cv, W / 2 - 200, 770, '%.1f%%' % (f * 100), '', o, size=64, col=TEAL)
    label(cv, '全国', W / 2 - 200, 975, 30, WHITE, o, 'sans_bold')
    f2 = 0.632 * eout(lin(t, WT('s14', '化工') - 0.5, WT('s14', '六成') + 0.2))
    ring(cv, (W / 2 + 200, 780), 150, f2, GOLD, o)
    stat(cv, W / 2 + 200, 770, '%.1f%%' % (f2 * 100), '', o, size=64, col=GOLD)
    label(cv, '化工行业', W / 2 + 200, 975, 30, WHITE, o, 'sans_bold')
    s, oo = pop(t, HIT['dcs'] - 0.3, 0.5)
    chip(cv, '连续十四年第一', W / 2, 1110, oo, GOLD, 44, (0.12, 0.10, 0.06))
    source(cv, '中控技术 2024 年年报（睿工业统计）', o, y=1330)
    cred(cv, ['chemplant'], a)


def sc_resist(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('s15') - 0.2, T('s15') + 0.4))
    full(cv, 'cleanroom', t, T('s15') - 0.2, T('s18'), a * (1 - ease(lin(t, T('s18') - 0.3, T('s18')))), sat=0.7, warm=-0.1, gain=0.30)
    label(cv, '条件一：嵌得深', W / 2, 200, 40, GOLD, a, 'serif_black')
    layers3(cv, t, a, 2, 270, done=t > T('s20') - 0.2)
    if t < T('s18') - 0.1:
        o = ease(lin(t, T('s16') - 0.2, T('s16') + 0.3))
        pic(cv, 'spin', 90, 480, 990, 820, o, 1.1, sat=0.85, gain=0.8, edge=GOLD)
        label(cv, '光刻胶涂布', W / 2, 870, 32, WHITE, o, 'sans_bold')
        steps = (('反复验证', '验证'), ('良率稳定', '良率'), ('上线量产', '量产'))
        for i, (n, key) in enumerate(steps):
            oo = ease(lin(t, WT('s16', key) - 0.2, WT('s16', key) + 0.2)) * o; x = 220 + i * 320
            chip(cv, n, x, 980, oo, GOLD, 32, (0.12, 0.10, 0.06))
            if i < 2: label(cv, '→', x + 160, 980, 40, GREY, oo, 'sans_med')
        if t > T('s17') - 0.2:
            o17 = ease(lin(t, T('s17') - 0.2, T('s17') + 0.3))
            label(cv, '换一家供应商：从头再认证一遍', W / 2, 1090, 36, WHITE, o17, 'sans_black')
            k = ease(lin(t, WT('s17', '十二') - 0.3, WT('s17', '二十四个月', end=True)))
            bar(cv, 150, 1170, 930, k, GOLD, o17, 36)
            label(cv, '12–24 个月（先进制程，业内估计）', W / 2, 1240, 28, GOLD_HI, o17 * k, 'sans_bold')
        cred(cv, ['spin', 'cleanroom'], a); return
    if t < T('s20') - 0.1:
        o = ease(lin(t, T('s18') - 0.2, T('s18') + 0.3))
        label(cv, '2019 · 日本收紧对韩国的光刻胶出口', W / 2, 520, 36, WHITE, o, 'serif_black')
        for x, n, col in ((260, '日本', (0.95, 0.95, 0.95)), (820, '韩国', COLD)):
            card(cv, x - 140, 640, x + 140, 760, (0.10, 0.10, 0.12), 0.94 * o, col, r=16, glow=0.4)
            label(cv, n, x, 700, 48, col, o, 'serif_black')
        k = ease(lin(t, WT('s18', '九成') - 0.6, WT('s18', '九成') + 0.2))
        L = layer(); arrow(L, (420, 700), (420 + 250 * k, 700), 8, 26); stroke_layer(cv, L, GOLD, o, glow=1.2)
        stat(cv, W / 2, 880, '92%', '', ease(lin(t, WT('s18', '九成') - 0.3, WT('s18', '九成') + 0.2)), size=120, grad=GOLDG)
        label(cv, '韩国光刻胶进口来自日本的比例（2019 年 1–5 月，穆迪）', W / 2, 990, 26, GREY, o, 'sans_med')
        if t > T('s19') - 0.2:
            o19 = ease(lin(t, T('s19') - 0.2, T('s19') + 0.3))
            label(cv, '四处找货源、紧急备货', W / 2, 1100, 38, WHITE, o19, 'sans_bold')
            big(cv, '不是不想换，是一时换不了', W / 2, 1210, 54, a=ease(lin(t, WT('s19', '不是') - 0.3, WT('s19', '不是') + 0.2)), grad=GOLDG, glow=0.4)
        source(cv, '日本经产省 2019-07 出口管制；Al Jazeera 转述穆迪数据；Korea Times 2019-07', o, y=1330)
        return
    o = ease(lin(t, T('s20') - 0.2, T('s20') + 0.3)); dim(cv, 1 - 0.4 * o)
    label(cv, '嵌得越深，离开的代价就越大', W / 2, 600, 44, WHITE, o, 'serif_black')
    s, oo = pop(t, HIT['embedded'] - 0.3, 0.5)
    big(cv, '条件一：嵌得深', W / 2, 760, 92, a=oo, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)


# ── 04 · 条件二：越用越深 ──
def sc_deeper(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.2)
    a = ease(lin(t, T('d1') - 0.2, T('d1') + 0.4))
    s, o = pop(t, HIT['deeper'] - 0.3, 0.5)
    big(cv, '条件二：越用越深', W / 2, 300, 80, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.5)
    if t < T('d4') - 0.1:
        # 一年一层：数据、定制、流程、会用它的人
        k = lin(t, T('d2'), SE('d2')); n = int(1 + 9 * k)
        for i in range(10):
            oo = ease(lin(t, T('d2') + i * (SE('d2') - T('d2')) / 10, T('d2') + i * (SE('d2') - T('d2')) / 10 + 0.3)) * a
            y = 1150 - i * 60; col = (COLD, TEAL, GOLD, (1.0, 0.65, 0.55))[i % 4]
            card(cv, 290 - i * 6, y - 24, 790 + i * 6, y + 24, mix(col, INK, 0.7), 0.95 * oo, col, r=8, glow=0.3)
            label(cv, ('数据', '定制', '流程', '会用它的人')[i % 4] + ' · 第 %d 年' % (i + 1), W / 2, y, 26, WHITE, oo, 'sans_bold')
        label(cv, '离开的代价，跟着时间往上涨', W / 2, 1260, 36, GOLD_HI, ease(lin(t, WT('d2', '离开的代价') - 0.3, WT('d2', '离开的代价') + 0.2)), 'sans_black')
        if t > T('d3') - 0.2:
            o3 = ease(lin(t, T('d3') - 0.2, T('d3') + 0.3)); dim(cv, 1 - 0.93 * o3)
            card(cv, 110, 600, 970, 900, (0.12, 0.10, 0.07), 0.94 * o3, GOLD, r=16, glow=0.6)
            label(cv, 'Lidl 的难处', W / 2, 670, 40, GOLD, o3, 'serif_black')
            label(cv, '老系统里攒了多年的流程和规则', W / 2, 760, 36, WHITE, o3, 'sans_bold')
            label(cv, '新系统得一样一样地对上', W / 2, 830, 36, WHITE, o3, 'sans_bold')
        return
    o = ease(lin(t, T('d4') - 0.2, T('d4') + 0.3))
    x0, x1, y0, y1 = 150, 930, 520, 1000
    L = layer(); line(L, (x0, y1), (x1, y1), 2); line(L, (x0, y0), (x0, y1), 2); stroke_layer(cv, L, GREY, o * 0.6)
    k = eout(lin(t, T('d4'), T('d4') + 2.0))
    up = [(x0 + (x1 - x0) * u, y1 - 60 - 360 * u ** 0.8) for u in np.linspace(0, k, 30)]
    dn = [(x0 + (x1 - x0) * u, y1 - 300 + 230 * u ** 0.9) for u in np.linspace(0, k, 30)]
    if len(up) > 1:
        L = layer(); poly(L, up, 5); stroke_layer(cv, L, TEAL, o, glow=0.8)
        L = layer(); poly(L, dn, 5); stroke_layer(cv, L, RED, o, glow=0.8)
    label(cv, '门槛越来越高：护城河在加深', x1, y0 - 10, 30, TEAL, o * ease(k * 2 - 1), 'sans_bold', anchor='r')
    label(cv, '迁移越来越容易：在慢慢失效', x1, y1 - 40, 30, (1.0, 0.65, 0.58), o * ease(k * 2 - 1), 'sans_bold', anchor='r')
    label(cv, '理论示意', x0, y1 + 40, 24, GREY, o, 'sans_light', anchor='l')
    label(cv, '离开的门槛', x0 + 10, y0 - 40, 26, GREY, o, 'sans_med', anchor='l'); label(cv, '时间 →', x1, y1 + 40, 24, GREY, o, 'sans_med', anchor='r')
    big(cv, '这道门槛，在变高还是变低？', W / 2, 1160, 56, a=ease(lin(t, WT('d4', '投资者') - 0.3, WT('d4', '投资者') + 0.2)), grad=GOLDG, glow=0.4)


# ── 05 · 条件三：不滥用 ──
def sc_abuse(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('v1') - 0.2, T('v1') + 0.4))
    if t < T('v2') - 0.1:
        s, o = pop(t, HIT['abuse'] - 0.3, 0.5)
        big(cv, '条件三：不滥用', W / 2, 700, 92, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
        label(cv, '最容易被忽略', W / 2, 840, 40, GREY, a, 'sans_bold'); return
    full(cv, 'servers2', t, T('v2') - 0.2, T('v5'), ease(lin(t, T('v2') - 0.2, T('v2') + 0.3)) * (1 - ease(lin(t, T('v5') - 0.3, T('v5')))), sat=0.4, warm=-0.3, gain=0.26)
    if t < T('v4') - 0.1:
        o = ease(lin(t, T('v2') - 0.2, T('v2') + 0.3))
        big(cv, 'VMware', W / 2, 330, 96, a=o, fname='playfair', color=(0.85, 0.90, 1.0), glow=0.3)
        label(cv, '客户为什么走不掉？', W / 2, 440, 40, WHITE, o, 'serif_black')
        c = (W / 2, 830); nodes = (('成千上万台虚拟机', '虚拟机'), ('备份', '备份'), ('监控', '监控'), ('安全', '安全'), ('运维团队', '运维团队'))
        o3 = ease(lin(t, T('v3') - 0.2, T('v3') + 0.3)); L = layer()
        for i, (n, key) in enumerate(nodes):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; x, y = c[0] + 330 * math.cos(ang), c[1] + 260 * math.sin(ang)
            if ease(lin(t, WT('v3', key) - 0.2, WT('v3', key) + 0.2)) > 0.5: spoke(L, c, (x, y), 75)
        stroke_layer(cv, L, COLD, o3 * 0.8, glow=0.6)
        chip(cv, 'VMware', c[0], c[1], o3, COLD, 40, (0.08, 0.10, 0.14))
        for i, (n, key) in enumerate(nodes):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; x, y = c[0] + 330 * math.cos(ang), c[1] + 260 * math.sin(ang)
            chip(cv, n, x, y, ease(lin(t, WT('v3', key) - 0.2, WT('v3', key) + 0.2)) * o3, WHITE, 30)
        label(cv, '搬家：重新测试 · 重新培训 · 冒停机风险', W / 2, 1210, 32, GOLD_HI, ease(lin(t, WT('v3', '搬家') - 0.3, WT('v3', '搬家') + 0.2)), 'sans_bold')
        cred(cv, ['servers2'], o); return
    if t < T('v6') - 0.1:
        o = ease(lin(t, T('v4') - 0.2, T('v4') + 0.3))
        label(cv, '博通：最大一万家客户里', W / 2, 360, 40, WHITE, o, 'serif_black')
        f = 0.87 * eout(lin(t, HIT['adopt'] - 0.6, HIT['adopt'] + 0.2))
        ring(cv, (W / 2, 590), 150, f, GOLD, o)
        stat(cv, W / 2, 580, '%d%%' % round(f * 100), '', o, size=80, grad=GOLDG)
        label(cv, '已换成新的订阅套餐（陈福阳，2025 年 3 月）', W / 2, 790, 30, WHITE, o, 'sans_bold')
        if t > T('v5') - 0.2:
            o5 = ease(lin(t, T('v5') - 0.2, T('v5') + 0.3))
            label(cv, '可客户也在算账', W / 2, 900, 40, WHITE, o5, 'serif_black')
            k = eout(lin(t, HIT['exodus'] - 0.6, HIT['exodus'] + 0.3))
            bar(cv, 150, 1010, 930, 0.35 * k, RED, o5, 44)
            label(cv, '35%', 150 + 780 * 0.35 * k + 70, 1010, 40, RED, o5 * k, 'oswald')
            label(cv, '高德纳预测：三年内迁到别的平台的 VMware 工作负载', W / 2, 1090, 28, GREY, o5, 'sans_med')
        source(cv, '博通 2025 年 3 月财报电话会；Gartner 2025-09 预测', o, y=1330); return
    o = ease(lin(t, T('v6') - 0.2, T('v6') + 0.3))
    for i, (n, d, col, key) in enumerate((('门槛', '算过账，还能走', GOLD, '门槛'), ('监狱', '永远走不了', GREY, '监狱'))):
        oo = ease(lin(t, WT('v6', key) - 0.2, WT('v6', key) + 0.2)) * o; x = (300, 780)[i]
        L = layer()
        if i == 0: rect(L, x - 120, 520, x + 120, 820, fill=False, w=6, r=6)
        else:
            rect(L, x - 120, 520, x + 120, 820, fill=False, w=6, r=6)
            for j in range(5): line(L, (x - 80 + j * 40, 520), (x - 80 + j * 40, 820), 4)
        stroke_layer(cv, L, col, oo, glow=0.8)
        label(cv, n, x, 880, 48, col, oo, 'serif_black'); label(cv, d, x, 940, 30, WHITE, oo, 'sans_med')
    strike(cv, 780, 880, 160, ease(lin(t, WT('v6', '不是') - 0.1, WT('v6', '不是') + 0.4)), o)
    label(cv, '涨价涨过了离开的代价，客户就会咬牙离开', W / 2, 1060, 34, (1.0, 0.70, 0.62), ease(lin(t, WT('v6', '涨价') - 0.3, WT('v6', '涨价') + 0.2)), 'sans_bold')
    if t > T('v7') - 0.2:
        o7 = ease(lin(t, T('v7') - 0.2, T('v7') + 0.3))
        label(cv, '今天多收的钱 → 明天流失的客户', W / 2, 1150, 34, WHITE, o7, 'sans_bold')
        big(cv, '在门槛之内，让客户仍然觉得值', W / 2, 1250, 50, a=ease(lin(t, WT('v7', '真正') - 0.3, WT('v7', '真正') + 0.2)), grad=GOLDG, glow=0.4)


# ── 06 · 门槛怎么被拆掉 ──
def sc_break(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.2, T('f1') + 0.4))
    label(cv, '门槛，还会被别人拆掉', W / 2, 330, 52, WHITE, a, 'serif_black')
    rows = (('监管', '携号转网：把号码这道门槛拿掉', 'f2', '监管', TEAL), ('对手', '补贴 · 免费迁移工具 · 兼容格式：替客户付搬家的钱', 'f3', '对手', GOLD),
            ('技术换代', '本地机房 → 云，旧系统 → 新平台：所有客户重新选一次', 'f4', '技术换代', COLD))
    for i, (n, d, lid, key, col) in enumerate(rows):
        s, o = pop(t, WT(lid, key) - 0.2, 0.45); y = 540 + i * 250
        card(cv, 80, y - 100, 1000, y + 100, mix(col, INK, 0.8), 0.94 * o, col, r=16, glow=0.6)
        label(cv, n, 130, y - 35, 52, col, o, 'serif_black', anchor='l')
        for j, part in enumerate(wrap(d, 17)[:2]): label(cv, part, 130, y + 30 + j * 44, 30, WHITE, o, 'sans_med', anchor='l')


# ── 07 · 中国考题 ──
def scorecard(cv, t, x0, y0, rows, a, w=940, mx=300):
    card(cv, x0, y0, x0 + w, y0 + 60 + 104 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 82 + i * 104; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 36, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 50, y, 27, GREY, o, 'sans_med', anchor='l')


def sc_china(cv, t):
    bg(cv, t, (0.09, 0.06, 0.05))
    if t < T('g4') - 0.1:
        a = ease(lin(t, T('g1') - 0.2, T('g1') + 0.3))
        big(cv, '中国考题', W / 2, 300, 100, a=a, grad=GOLDG)
        o = ease(lin(t, T('g2') - 0.2, T('g2') + 0.3))
        full(cv, 'chemplant', t, T('g2') - 0.2, T('g4'), o * 0.8, sat=0.6, warm=0.1, gain=0.22)
        big(cv, '中控技术', W / 2, 450, 70, a=o, color=TEAL, glow=0.3)
        rows = (('嵌得深', '✓', '一套 DCS 管着整座工厂', WT('g2', '嵌得深')),
                ('越用越深', '✓', '装进去越多，升级、备件、服务越多', WT('g2', '越用越深')),
                ('接得上增长？', '?', '新建工厂变少以后', WT('g3', '新建')),
                ('不滥用？', '?', '涨价时能否守住分寸', WT('g3', '涨价')))
        scorecard(cv, t, 70, 560, rows, o)
        source(cv, '只提出检验问题，不下结论', o, y=1330)
        cred(cv, ['chemplant'], o); return
    a = ease(lin(t, T('g4') - 0.2, T('g4') + 0.3))
    full(cv, 'rider', t, T('g4') - 0.2, HIT['logo'], a * 0.8, sat=0.6, warm=0.1, gain=0.22)
    big(cv, '美团', W / 2, 330, 100, a=a, color=(1.0, 0.82, 0.30), glow=0.3)
    rows = (('转换成本', '✗', '很低：补贴一来，份额被分走', WT('g4', '转换成本')),
            ('补贴退坡后', '✓', '2026 年二季度核心本地商业 +56.7 亿元', WT('g5', '退坡')))
    scorecard(cv, t, 70, 450, rows, a)
    if t > T('g6') - 0.2:
        o = ease(lin(t, T('g6') - 0.2, T('g6') + 0.3))
        card(cv, 110, 820, 970, 1100, (0.12, 0.10, 0.07), 0.94 * o, GOLD, r=16, glow=0.6)
        label(cv, '留住它的，也许不是转换成本', W / 2, 890, 36, WHITE, o, 'sans_bold')
        label(cv, '而是配送网络的规模和密度', W / 2, 960, 40, GOLD_HI, o, 'sans_black')
        label(cv, '下几期：规模经济 · 网络效应', W / 2, 1040, 30, GREY, ease(lin(t, WT('g6', '规模经济') - 0.3, WT('g6', '规模经济') + 0.2)), 'sans_med')
    source(cv, '美团 2026 年中期业绩（2026-08-28）', a, y=1330)
    cred(cv, ['rider'], a)


# ── 08 · 验证清单 ──
CHECKS = (('客户留存率', '老客户每年留下多少'), ('迁移时间', '搬走要多久'), ('迁移成本', '搬走要花多少钱'), ('认证周期', '换一家，要重新验证多久'))


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.2, T('c1') + 0.4))
    big(cv, '转换成本验证清单', W / 2, 300, 72, a=a, grad=GOLDG, glow=0.4)
    for i, (n, d) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); y = 470 + i * 150
        card(cv, 90, y - 60, 990, y + 60, (0.10, 0.10, 0.12), 0.92 * o, GOLD, r=14, glow=0.4)
        label(cv, '%d' % (i + 1), 150, y, 44, GOLD, o, 'oswald')
        label(cv, n, 210, y - 18, 40, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, 210, y + 28, 28, GREY, o, 'sans_med', anchor='l')
    if t > T('c3') - 0.2:
        o = ease(lin(t, T('c3') - 0.2, T('c3') + 0.3))
        label(cv, '再问两个问题', W / 2, 1100, 36, GREY, o, 'sans_bold')
        chip(cv, '门槛在变高，还是变低？', W / 2, 1170, ease(lin(t, HIT['q_high'] - 0.3, HIT['q_high'] + 0.2)), TEAL, 34)
        chip(cv, '公司有没有在滥用它？', W / 2, 1260, ease(lin(t, HIT['q_abuse'] - 0.3, HIT['q_abuse'] + 0.2)), (1.0, 0.65, 0.58), 34)


# ── 09 · 答案 ──
def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    a = ease(lin(t, T('z1') - 0.2, T('z1') + 0.4))
    o1 = ease(lin(t, WT('z1', '用户多') - 0.3, WT('z1', '用户多') + 0.2))
    big(cv, '用户多，不等于离不开', W / 2, 520, 64, a=o1, color=WHITE, glow=0.2)
    o2 = ease(lin(t, WT('z1', '离不开，也') - 0.3, WT('z1', '离不开，也') + 0.2))
    big(cv, '离不开，也不等于可以随便涨价', W / 2, 630, 56, a=o2, color=(0.85, 0.85, 0.88), glow=0.1)
    o3 = ease(lin(t, T('z2') - 0.2, T('z2') + 0.3))
    big(cv, '转换成本让客户走不起', W / 2, FINAL_Y[0], 76, a=o3, color=WHITE, glow=0.3)
    big(cv, FINAL_LINE, W / 2, FINAL_Y[1], 74, a=ease(lin(t, WT('z2', '不滥用') - 0.3, WT('z2', '不滥用') + 0.2)), grad=GOLDG, glow=0.7)


FINAL_LINE = '不滥用，才能让客户不想走'
FINAL_Y = (860, 990)


def sc_end(cv, t):
    """片尾由 brand/outro.py 在成片阶段接管，这里只留底色"""
    bg(cv, t, (0.07, 0.065, 0.06))


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)



# ═══════════════════════════ 编排 ═══════════════════════════
CLIPS = {}


def load_clips():
    for k, w in (('riders', 1080), ('datacenter', 1080)):
        if os.path.exists(os.path.join(MEDIA, 'clips', k + '.mp4')): CLIPS[k] = Clip(k + '.mp4', w, 0.5)


SC = [  # (start, end, fn)
    (0.0, T('o5') - 0.3, sc_delivery), (T('o5') - 0.3, T('o9') - 0.3, sc_vmware), (T('o9') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p6') - 0.3, sc_phone), (T('p6') - 0.3, T('m1') - 0.3, sc_bill),
    (T('m1') - 0.3, T('s1') - 0.3, sc_waimai), (T('s1') - 0.3, T('s11') - 0.3, sc_sap), (T('s11') - 0.3, T('s15') - 0.3, sc_dcs),
    (T('s15') - 0.3, T('d1') - 0.3, sc_resist), (T('d1') - 0.3, T('v1') - 0.3, sc_deeper), (T('v1') - 0.3, T('f1') - 0.3, sc_abuse),
    (T('f1') - 0.3, T('g1') - 0.3, sc_break), (T('g1') - 0.3, T('c1') - 0.3, sc_china), (T('c1') - 0.3, T('z1') - 0.3, sc_checklist),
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
NOSUB = {'o11', 'z2'}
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
