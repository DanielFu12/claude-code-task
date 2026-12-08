"""通用部件：线条图标、卡片、引语卡、数字滚动、印章、粒子、六层地图（石板堆）。"""
import math
import numpy as np, cv2
from engine import *

# ---------------------------------------------------------------- 图标（线条，加色发光），中心 (x,y)，尺度 s≈半宽
def icon_bank(f, x, y, s, col, a=1.0, th=3):
    # 古典银行大楼：三角楣 + 柱子 + 台阶
    f.poly([(x - s, y - 0.45 * s), (x, y - s), (x + s, y - 0.45 * s)], col, a, th, True)
    for i in range(5):
        cx = x - 0.72 * s + i * 0.36 * s
        f.line((cx, y - 0.35 * s), (cx, y + 0.62 * s), col, a, th)
    f.line((x - 0.95 * s, y - 0.4 * s), (x + 0.95 * s, y - 0.4 * s), col, a, th)
    f.line((x - s, y + 0.72 * s), (x + s, y + 0.72 * s), col, a, th)
    f.line((x - 1.1 * s, y + 0.9 * s), (x + 1.1 * s, y + 0.9 * s), col, a, th)


def icon_candy(f, x, y, s, col, a=1.0, th=3):
    # 礼盒 + 丝带蝴蝶结
    f.rect(x - s, y - 0.4 * s, x + s, y + 0.85 * s, col, a, th)
    f.rect(x - 1.1 * s, y - 0.7 * s, x + 1.1 * s, y - 0.4 * s, col, a, th)
    f.line((x, y - 0.7 * s), (x, y + 0.85 * s), col, a, th)
    f.poly([(x, y - 0.7 * s), (x - 0.5 * s, y - 1.05 * s), (x - 0.55 * s, y - 0.75 * s), (x, y - 0.7 * s)], col, a, th)
    f.poly([(x, y - 0.7 * s), (x + 0.5 * s, y - 1.05 * s), (x + 0.55 * s, y - 0.75 * s), (x, y - 0.7 * s)], col, a, th)


def icon_camera(f, x, y, s, col, a=1.0, th=3):
    f.poly([(x - s, y - 0.45 * s), (x - 0.35 * s, y - 0.45 * s), (x - 0.22 * s, y - 0.72 * s), (x + 0.22 * s, y - 0.72 * s),
            (x + 0.35 * s, y - 0.45 * s), (x + s, y - 0.45 * s), (x + s, y + 0.65 * s), (x - s, y + 0.65 * s)], col, a, th, True)
    f.circle((x, y + 0.08 * s), 0.38 * s, col, a, th)
    f.circle((x, y + 0.08 * s), 0.18 * s, col, a * 0.7, th)
    f.box(x + 0.62 * s, y - 0.3 * s, x + 0.8 * s, y - 0.18 * s, col, a * 0.8)


def icon_bottle(f, x, y, s, col, a=1.0, th=3):
    # 通用汽水瓶轮廓（非任何品牌造型）
    pts = [(-0.14, -1.0), (-0.14, -0.72), (-0.34, -0.35), (-0.34, 0.95), (0.34, 0.95), (0.34, -0.35), (0.14, -0.72), (0.14, -1.0)]
    f.poly([(x + px * s, y + py * s) for px, py in pts], col, a, th, True)
    f.line((x - 0.34 * s, y + 0.1 * s), (x + 0.34 * s, y + 0.1 * s), col, a * 0.8, th)
    f.line((x - 0.34 * s, y + 0.45 * s), (x + 0.34 * s, y + 0.45 * s), col, a * 0.8, th)
    f.line((x - 0.18 * s, y - 1.0 * s), (x + 0.18 * s, y - 1.0 * s), col, a, th + 1)


def icon_cart(f, x, y, s, col, a=1.0, th=3):
    f.poly([(x - 1.05 * s, y - 0.7 * s), (x - 0.8 * s, y - 0.7 * s), (x - 0.55 * s, y + 0.35 * s), (x + 0.75 * s, y + 0.35 * s),
            (x + 0.95 * s, y - 0.4 * s), (x - 0.68 * s, y - 0.4 * s)], col, a, th)
    f.circle((x - 0.4 * s, y + 0.65 * s), 0.13 * s, col, a, th)
    f.circle((x + 0.6 * s, y + 0.65 * s), 0.13 * s, col, a, th)
    for i in range(1, 4):
        xx = x - 0.62 * s + i * 0.37 * s
        f.line((xx, y - 0.4 * s), (xx + 0.02 * s, y + 0.35 * s), col, a * 0.6, 2)


def icon_card(f, x, y, s, col, a=1.0, th=3):
    f.poly(rrect_pts(x - s, y - 0.62 * s, x + s, y + 0.62 * s, 0.12 * s), col, a, th, True)
    f.box(x - s, y - 0.32 * s, x + s, y - 0.12 * s, col, a * 0.7)
    f.line((x - 0.75 * s, y + 0.3 * s), (x - 0.1 * s, y + 0.3 * s), col, a * 0.8, th)


def icon_scissors(f, x, y, s, col, a=1.0, th=3, open_=0.35):
    for sg in (-1, 1):
        ang = sg * open_
        ex, ey = x + math.cos(ang) * s, y + math.sin(ang) * s
        f.line((x - 0.2 * s * math.cos(ang), y - 0.2 * s * math.sin(ang)), (ex, ey), col, a, th)
        hx, hy = x - 0.55 * s * math.cos(-ang), y - 0.55 * s * math.sin(-ang)
        f.circle((hx, hy), 0.22 * s, col, a, th)


def icon_jar(f, x, y, s, col, a=1.0, th=3):
    # 调味瓶（番茄酱式通用轮廓）
    pts = [(-0.2, -1.0), (0.2, -1.0), (0.2, -0.75), (0.42, -0.45), (0.42, 0.95), (-0.42, 0.95), (-0.42, -0.45), (-0.2, -0.75)]
    f.poly([(x + px * s, y + py * s) for px, py in pts], col, a, th, True)
    f.poly([(x - 0.3 * s, y - 0.1 * s), (x + 0.3 * s, y - 0.1 * s), (x + 0.3 * s, y + 0.45 * s), (x - 0.3 * s, y + 0.45 * s)], col, a * 0.7, 2, True)


def icon_film(f, x, y, s, col, a=1.0, th=3, roll=0.0):
    f.circle((x - 0.35 * s, y), 0.55 * s, col, a, th)
    f.circle((x - 0.35 * s, y), 0.16 * s, col, a, th)
    for k in range(6):
        an = roll + k * math.pi / 3
        f.circle((x - 0.35 * s + 0.36 * s * math.cos(an), y + 0.36 * s * math.sin(an)), 0.09 * s, col, a * 0.7, 2)
    f.poly([(x - 0.35 * s, y + 0.55 * s), (x + 1.0 * s, y + 0.55 * s), (x + 1.0 * s, y + 0.15 * s), (x - 0.05 * s, y + 0.15 * s)], col, a, th)
    for k in range(4):
        xx = x + 0.1 * s + k * 0.24 * s
        f.box(xx, y + 0.22 * s, xx + 0.12 * s, y + 0.3 * s, col, a * 0.8)


def icon_plane(f, x, y, s, col, a=1.0, th=3):
    # 双翼机
    f.line((x - s, y), (x + 0.9 * s, y), col, a, th)
    f.line((x - 0.35 * s, y - 0.45 * s), (x - 0.35 * s, y + 0.45 * s), col, a, th)
    f.line((x - 0.05 * s, y - 0.45 * s), (x - 0.05 * s, y + 0.45 * s), col, a, th)
    f.line((x - 0.55 * s, y - 0.45 * s), (x + 0.15 * s, y - 0.45 * s), col, a, th)
    f.line((x - 0.55 * s, y + 0.45 * s), (x + 0.15 * s, y + 0.45 * s), col, a, th)
    f.poly([(x + 0.9 * s, y - 0.25 * s), (x + 0.9 * s, y + 0.25 * s)], col, a, th)
    f.poly([(x - s, y - 0.28 * s), (x - 0.82 * s, y), (x - s, y + 0.1 * s)], col, a, th)


def icon_phone(f, x, y, s, col, a=1.0, th=3):
    # 通用智能手机轮廓（圆角矩形 + 听筒 + 主屏）
    f.poly(rrect_pts(x - 0.55 * s, y - s, x + 0.55 * s, y + s, 0.16 * s), col, a, th, True)
    f.poly(rrect_pts(x - 0.45 * s, y - 0.82 * s, x + 0.45 * s, y + 0.82 * s, 0.08 * s), col, a * 0.45, 2, True)
    f.line((x - 0.14 * s, y - 0.91 * s), (x + 0.14 * s, y - 0.91 * s), col, a, th)
    for r in range(3):
        for q in range(3):
            f.box(x - 0.3 * s + q * 0.22 * s, y - 0.6 * s + r * 0.24 * s, x - 0.18 * s + q * 0.22 * s, y - 0.48 * s + r * 0.24 * s,
                  col, a * 0.55)


def icon_parcel(f, x, y, s, col, a=1.0, th=3):
    # 快递纸箱（等距）+ 封箱胶带
    top = [(x - s, y - 0.35 * s), (x, y - 0.85 * s), (x + s, y - 0.35 * s), (x, y + 0.15 * s)]
    f.poly(top, col, a, th, True)
    f.poly([(x - s, y - 0.35 * s), (x - s, y + 0.5 * s), (x, y + s), (x, y + 0.15 * s)], col, a, th, True)
    f.poly([(x + s, y - 0.35 * s), (x + s, y + 0.5 * s), (x, y + s), (x, y + 0.15 * s)], col, a, th, True)
    f.line((x - 0.5 * s, y - 0.6 * s), (x + 0.5 * s, y - 0.1 * s), col, a * 0.8, th)


ICONS = dict(bank=icon_bank, candy=icon_candy, camera=icon_camera, bottle=icon_bottle, cart=icon_cart, jar=icon_jar,
             film=icon_film, plane=icon_plane, card=icon_card, phone=icon_phone, parcel=icon_parcel)


# ---------------------------------------------------------------- 面板与卡片
def panel(f, x0, y0, x1, y1, col, a=1.0, fill=0.55, r=18, glow=0.35):
    if a <= 0.004: return
    f.box(x0, y0, x1, y1, C(8, 10, 22), a * fill, 'over', r=r)
    f.poly(rrect_pts(x0, y0, x1, y1, r), col, a * 0.8, 2, True)
    f.line((x0 + r, y0), (x0 + (x1 - x0) * 0.45, y0), col, a * glow * 2.2, 3)


def quote(f, t, t0, t1, text_lines, who, col=GOLD, y=470, size=50, en=None):
    a = env(t, t0, t1, 0.6, 0.5)
    if a <= 0: return
    wmax = max(tw(s, 'serif_black', size) for s in text_lines)
    hgt = len(text_lines) * size * 1.45 + 120 + (40 if en else 0)
    x0, x1 = 960 - wmax / 2 - 90, 960 + wmax / 2 + 90
    y0 = y - hgt / 2
    panel(f, x0, y0, x1, y0 + hgt, col, a, 0.7)
    f.text('“', x0 + 50, y0 + 58, 110, col, a * 0.8, 'serif_black', glow=0.4)
    for i, s in enumerate(text_lines):
        k = eo((t - t0 - 0.25 - i * 0.35) / 0.6)
        f.text(s, 960, y0 + 75 + i * size * 1.45 + (1 - k) * 18, size, WHITE, a * k, 'serif_black', glow=0.15)
    yy = y0 + 75 + len(text_lines) * size * 1.45 + 6
    if en:
        f.text(en, 960, yy, 28, GREY, a * 0.9 * ramp(t, t0 + 0.6, 0.6), 'corm'); yy += 42
    f.text('—— ' + who, x1 - 60, yy + 8, 32, col, a * ramp(t, t0 + 0.7, 0.6), 'sans_bold', 'r')


def counter(t, t0, d, v0, v1):
    k = eo((t - t0) / d)
    return v0 + (v1 - v0) * k


def stamp(f, t, t0, text, x, y, size, col, ang=-0.12, name='sans_black', t1=1e9):
    """砸下来的印章：从放大 2 倍落到 1 倍"""
    if t < t0: return
    a = env(t, t0, t1, 0.08, 0.5)
    k = eo((t - t0) / 0.22)
    sc = 2.2 - 1.2 * k
    sz = size * sc
    w = tw(text, name, int(sz)) + sz * 0.6
    hh = sz * 1.4
    pts = [(-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2)]
    ca, sa = math.cos(ang), math.sin(ang)
    rp = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    f.poly(rp, col, a * k, max(3, int(sz * 0.07)), True)
    f.text(text, x, y, int(sz), col, a * k, name, glow=0.6, shadow=0.5)


def burst(f, t, t0, x, y, col, n=60, spd=520, life=1.2, seed=0, size=3.0):
    if t < t0 or t > t0 + life: return
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * np.pi, n); sp = rng.uniform(0.3, 1.0, n) * spd
    dt = t - t0
    k = 1 - dt / life
    for i in range(n):
        d = sp[i] * (1 - math.exp(-dt * 2.6)) / 2.6 * 2.6
        px, py = x + math.cos(ang[i]) * d, y + math.sin(ang[i]) * d + 60 * dt * dt
        f.line((px, py), (px - math.cos(ang[i]) * 14 * k, py - math.sin(ang[i]) * 14 * k), col, k, 2)


def shock(f, t, t0, x, y, col, rmax=900, life=0.9, th=4):
    if t < t0 or t > t0 + life: return
    k = (t - t0) / life
    f.circle((x, y), 40 + rmax * eo(k), col, (1 - k) ** 1.5, th)
    f.circle((x, y), 20 + rmax * 0.7 * eo(k), col, 0.6 * (1 - k) ** 2, 2)


def check(f, x, y, s, col, a=1.0, k=1.0, th=6):
    p = [(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.6, y - s * 0.45)]
    if k < 0.5:
        q = p[0][0] + (p[1][0] - p[0][0]) * k * 2, p[0][1] + (p[1][1] - p[0][1]) * k * 2
        f.poly([p[0], q], col, a, th)
    else:
        kk = (k - 0.5) * 2
        q = p[1][0] + (p[2][0] - p[1][0]) * kk, p[1][1] + (p[2][1] - p[1][1]) * kk
        f.poly([p[0], p[1], q], col, a, th)


def cross(f, x, y, s, col, a=1.0, k=1.0, th=6):
    k1, k2 = cl(k * 2), cl(k * 2 - 1)
    f.line((x - s / 2, y - s / 2), (x - s / 2 + s * k1, y - s / 2 + s * k1), col, a, th)
    if k2 > 0: f.line((x + s / 2, y - s / 2), (x + s / 2 - s * k2, y - s / 2 + s * k2), col, a, th)


# ---------------------------------------------------------------- L0—L5：等距石板堆
LAYERS = [
    dict(n='L0', name='生存约束', q='会怎么死？', co='柯达', col=C(255, 70, 88), icon='film'),
    dict(n='L1', name='盈利引擎', q='利润从哪来、为何留得住？', co='苹果', col=C(255, 120, 70), icon='phone'),
    dict(n='L2', name='维持成本', q='保住它要花多少？', co='喜诗糖果', col=C(255, 176, 70), icon='candy'),
    dict(n='L3', name='再投资', q='还有多少高回报可投？', co='Costco', col=C(70, 200, 255), icon='cart'),
    dict(n='L4', name='资本与治理', q='谁出钱、谁配置？', co='卡夫亨氏', col=C(170, 120, 255), icon='jar'),
    dict(n='L5', name='时间与演化', q='优势能维持多久？', co='拼多多', col=C(255, 210, 60), icon='parcel'),
]


def slab(f, cx, cy, w, d, h, col, a=1.0, lit=0.0, fill=0.5):
    """等距石板：顶面菱形宽 w、进深 d，厚 h（向下）"""
    if a <= 0.004: return
    top = [(cx - w / 2, cy), (cx, cy - d / 2), (cx + w / 2, cy), (cx, cy + d / 2)]
    left = [(cx - w / 2, cy), (cx, cy + d / 2), (cx, cy + d / 2 + h), (cx - w / 2, cy + h)]
    right = [(cx + w / 2, cy), (cx, cy + d / 2), (cx, cy + d / 2 + h), (cx + w / 2, cy + h)]
    dark = C(6, 8, 18)
    f.fill(left, mix(dark, col, 0.18 + 0.25 * lit), a * 0.92, 'over')
    f.fill(right, mix(dark, col, 0.10 + 0.18 * lit), a * 0.92, 'over')
    f.fill(top, mix(dark, col, 0.25 + 0.45 * lit), a * 0.92, 'over', glow=0.25 * lit)
    f.poly(top, col, a * (0.55 + 0.45 * lit), 2, True)
    f.line(left[1], left[2], col, a * 0.5, 2)
    f.poly([left[0], left[3], left[2], right[3], right[0]], col, a * 0.45, 2)


def stack(f, t, cx, cy, w, gap, appear, lit=None, a=1.0, h=None, labels=True, label_x=None, show_co=None,
          size=34, fade=None):
    """六层石板堆，第一层在最下。appear[i]=出现时刻；lit[i]=0..1 高亮；返回每层顶面中心 y"""
    d = w * 0.42; h = h or gap * 0.42
    ys = []
    for i in range(6):
        k = eo((t - appear[i]) / 0.6) if appear[i] is not None else 0
        y = cy - i * gap - (1 - k) * 60
        ys.append(y)
    for i in range(6):
        k = eo((t - appear[i]) / 0.6) if appear[i] is not None else 0
        if k <= 0: continue
        L = LAYERS[i]
        li = lit[i] if lit else 0
        aa = a * k * (fade[i] if fade else 1.0)
        slab(f, cx, ys[i], w, d, h, L['col'], aa, li)
        if labels:
            lx = label_x if label_x is not None else cx + w / 2 + 40
            f.line((cx + w * 0.36, ys[i] + d * 0.1), (lx - 16, ys[i]), L['col'], aa * 0.6, 2)
            f.text(L['n'], lx, ys[i] - size * 0.05, int(size * 0.72), L['col'], aa, 'sans_bold', 'l')
            x2 = lx + tw(L['n'], 'sans_bold', int(size * 0.72)) + 18
            f.text(L['name'], x2, ys[i], size, WHITE, aa, 'sans_black', 'l', glow=0.25 * li)
            if show_co is not None and show_co[i] is not None:
                kc = eo((t - show_co[i]) / 0.5)
                x3 = x2 + tw(L['name'], 'sans_black', size) + 26
                f.text('· ' + L['co'], x3 + (1 - kc) * 30, ys[i], size, L['col'], aa * kc, 'serif_black', 'l', glow=0.4)
    return ys


def bars_h(f, x, y, w, vals, col, a=1.0):
    pass


# ---------------------------------------------------------------- 十一格模型盘
COL_A = C(60, 215, 200); COL_B = C(255, 196, 70); COL_C = C(165, 125, 255)
MODELS = [('A1', '长期趋势'), ('A2', '供需周期'), ('B1', '行业格局'), ('B2', '内生护城河'), ('C1', '冲浪'), ('C2', '单元复制'),
          ('C3', '价值深化'), ('C4', '效率重构'), ('C5', '耗竭补充'), ('C6', '优势维护'), ('C7', '资本再配置')]
MCOL = {m: (COL_A if m[0] == 'A' else COL_B if m[0] == 'B' else COL_C) for m, _ in MODELS}


def board_xy(cw=124, gap=14, ggap=46, cx=960):
    """十一格的中心 x（A|B|C 三组之间留宽缝）"""
    xs, x = [], 0.0
    for i, (m, _) in enumerate(MODELS):
        if i in (2, 4): x += ggap - gap
        xs.append(x); x += cw + gap
    tot = x - gap
    return [cx - tot / 2 + v + cw / 2 for v in xs]


def board(f, t, y, appear, a=1.0, lit=None, cw=124, ch=112, cx=960, names=True, groups=False, red=None, dim=0.35):
    """appear: 每格出现时刻（标量=统一，列表=逐格）；lit[m]=0..1 点亮；red[m]=0..1 变红（失效）。返回 {m:(x,y)}"""
    xs = board_xy(cw, cx=cx); out = {}
    for i, (m, nm) in enumerate(MODELS):
        t0 = appear[i] if isinstance(appear, (list, tuple)) else appear + i * 0.05
        k = eback(cl((t - t0) / 0.5)) if t0 is not None else 0
        out[m] = (xs[i], y)
        if k <= 0: continue
        li = (lit or {}).get(m, 0.0); rd = (red or {}).get(m, 0.0)
        col = mix(MCOL[m], RED, rd)
        aa = a * min(1.0, k)
        hw, hh = cw / 2 * (0.7 + 0.3 * k), ch / 2 * (0.7 + 0.3 * k)
        x0, y0, x1, y1 = xs[i] - hw, y - hh, xs[i] + hw, y + hh
        f.box(x0, y0, x1, y1, mix(C(8, 10, 22), col, 0.10 + 0.30 * li), aa * 0.9, 'over', r=12)
        if li > 0.02: f.box(x0, y0, x1, y1, col, aa * 0.22 * li, 'add', glow=0.9 * li, r=12)
        f.poly(rrect_pts(x0, y0, x1, y1, 12), col, aa * (dim + (1 - dim) * max(li, rd)), 2 + int(2 * li), True)
        f.text(m, xs[i], y - (16 if names else 0), 44, mix(col, WHITE, 0.35 * li), aa * (0.55 + 0.45 * max(li, rd)), 'num',
               glow=0.5 * li, shadow=0.3, record=False)
        if names:
            f.text(nm, xs[i], y + 30, 21 if len(nm) > 4 else 24, mix(GREY, WHITE, li), aa * (0.6 + 0.4 * li), 'sans_bold',
                   shadow=0.3, record=False)
        if rd > 0.3:   # 裂纹
            f.poly([(x0 + 18, y0 + 8), (xs[i] - 6, y - 6), (xs[i] + 10, y + 4), (x1 - 14, y1 - 10)], RED, aa * rd, 3)
    if groups:
        ka = ramp(t, groups if not isinstance(groups, bool) else 0, 0.5)
        for lab, i0, i1, col in [('A 外部机会', 0, 1, COL_A), ('B 竞争优势', 2, 3, COL_B), ('C 企业战略', 4, 10, COL_C)]:
            xa, xb = xs[i0] - cw / 2, xs[i1] + cw / 2
            f.line((xa, y - ch / 2 - 22), (xb, y - ch / 2 - 22), col, a * ka * 0.8, 3)
            f.text(lab, (xa + xb) / 2, y - ch / 2 - 52, 30, col, a * ka, 'sans_black', record=False)
    return out
