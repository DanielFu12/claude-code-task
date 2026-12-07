"""小型动态图形引擎：加色光 + 辉光 + 文字（numpy / OpenCV / Pillow）。

画布 Frame：
  C  —— 主画面（线性 RGB，float32）
  G  —— 辉光源（只参与 bloom），画到 G 的东西会发光
文字统一先垫一层柔和暗影、再 alpha 覆盖，保证在亮背景上也清晰。
"""
import math, os
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, '..', 'fonts')


# ---------------------------------------------------------------- easing
def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x
def eo(x):
    x = cl(x); return 1 - (1 - x) ** 3
def ei(x):
    x = cl(x); return x ** 3
def eio(x):
    x = cl(x); return x * x * (3 - 2 * x)
def eback(x, s=1.6):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def eel(x):  # elastic-ish overshoot
    x = cl(x)
    return 1 - math.exp(-6 * x) * math.cos(10 * x) if x < 1 else 1.0
def ramp(t, a, d=0.5):
    return eo((t - a) / d) if d > 0 else float(t >= a)
def env(t, a, b, fi=0.4, fo=0.4):
    if t < a or t > b: return 0.0
    return eo((t - a) / max(fi, 1e-3)) * eo((b - t) / max(fo, 1e-3))
def lerp(a, b, x):
    return a + (b - a) * x
def mix(c1, c2, x):
    return tuple(lerp(p, q, x) for p, q in zip(c1, c2))


def C(r, g, b):
    return (r / 255.0, g / 255.0, b / 255.0)

GOLD = C(255, 204, 110); GOLD2 = C(255, 236, 185); GOLDD = C(214, 146, 50)
CYAN = C(70, 210, 255); BLUE = C(70, 130, 255); VIOLET = C(160, 115, 255)
RED = C(255, 62, 78); GREEN = C(90, 235, 150); TEAL = C(60, 230, 200); ORANGE = C(255, 150, 60)
WHITE = (1.0, 1.0, 1.0); GREY = C(150, 160, 185); DIM = C(90, 100, 125)

FONTS = {k: os.path.join(FONT_DIR, k + '.ttf') for k in
         ['serif_med', 'serif_black', 'sans_reg', 'sans_bold', 'sans_black', 'corm', 'num', 'mono']}


@lru_cache(128)
def font(name, size):
    return ImageFont.truetype(FONTS[name], int(size))


@lru_cache(6000)
def text_mask(s, name, size, track=0.0):
    """整串文字的 alpha 蒙版（float32），返回 (mask, 基线 y, 宽)"""
    f = font(name, size)
    asc, desc = f.getmetrics()
    pad = int(size * 0.25) + 4
    if track == 0:
        w = int(math.ceil(f.getlength(s)))
    else:
        w = int(math.ceil(sum(f.getlength(ch) for ch in s) + track * size * max(len(s) - 1, 0)))
    im = Image.new('L', (w + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    if track == 0:
        d.text((pad, pad + asc), s, font=f, fill=255, anchor='ls')
    else:
        x = pad
        for ch in s:
            d.text((x, pad + asc), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) + track * size
    m = np.asarray(im, np.float32) / 255.0
    return m, pad + asc, w, pad


@lru_cache(3000)
def blurred(s, name, size, track, sig):
    m = text_mask(s, name, size, track)[0]
    k = int(sig * 3) * 2 + 1
    return cv2.GaussianBlur(m, (k, k), sig)


def tw(s, name, size, track=0.0):
    return text_mask(s, name, size, track)[2]


GOLD_RAMP = [(0.0, (255, 243, 200)), (0.4, (255, 212, 120)), (0.7, (226, 160, 60)), (1.0, (255, 214, 130))]


@lru_cache(64)
def vramp(h, key):
    stops = {'gold': GOLD_RAMP}[key]
    y = np.linspace(0, 1, h)
    return (np.stack([np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], 1) / 255.0).astype(np.float32)[:, None, :]


class Frame:
    def __init__(self, t, bg=None):
        self.t = t
        self.C = np.zeros((H, W, 3), np.float32) if bg is None else bg
        self.G = np.zeros((H // 2, W // 2, 3), np.float32)   # 半分辨率辉光源
        self.U = np.zeros((H, W, 3), np.uint8)                 # 抗锯齿线条（加色，最后并入 C 和 G）
        self.ug = 0.0
        self.flash = 0.0
        self.ca = 0.0
        self.boxes = []                                        # 文字外框（版式审查用）

    # ------------------------------------------------ 线条（加色）
    def _c(self, col, a):
        return tuple(float(cl(c * a) * 255) for c in col)

    def line(self, p0, p1, col, a=1.0, th=2):
        if a <= 0.004: return
        cv2.line(self.U, (int(p0[0] * 16), int(p0[1] * 16)), (int(p1[0] * 16), int(p1[1] * 16)), self._c(col, a), th, cv2.LINE_AA, 4)

    def poly(self, pts, col, a=1.0, th=2, closed=False):
        if a <= 0.004 or len(pts) < 2: return
        p = (np.asarray(pts, np.float64) * 16).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(self.U, [p], closed, self._c(col, a), th, cv2.LINE_AA, 4)

    def circle(self, c, r, col, a=1.0, th=2):
        if a <= 0.004 or r <= 0.5: return
        cv2.circle(self.U, (int(c[0] * 16), int(c[1] * 16)), int(r * 16), self._c(col, a), th, cv2.LINE_AA, 4)

    def arc(self, c, r, a0, a1, col, a=1.0, th=2, n=None):
        n = n or max(8, int(abs(a1 - a0) * r / 6))
        ts = np.linspace(a0, a1, n)
        self.poly(np.stack([c[0] + r * np.cos(ts), c[1] + r * np.sin(ts)], 1), col, a, th)

    def rect(self, x0, y0, x1, y1, col, a=1.0, th=2):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a, th, True)

    # ------------------------------------------------ 填充
    def _bbox(self, x0, y0, x1, y1):
        X0, Y0 = max(int(x0), 0), max(int(y0), 0)
        X1, Y1 = min(int(math.ceil(x1)), W), min(int(math.ceil(y1)), H)
        return X0, Y0, X1, Y1

    def fill(self, pts, col, a=1.0, mode='add', glow=0.0):
        """多边形填充：mode='add' 加色，'over' 覆盖"""
        if a <= 0.004: return
        p = np.asarray(pts, np.float64)
        X0, Y0, X1, Y1 = self._bbox(p[:, 0].min() - 2, p[:, 1].min() - 2, p[:, 0].max() + 3, p[:, 1].max() + 3)
        if X1 <= X0 or Y1 <= Y0: return
        m = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
        q = ((p - [X0, Y0]) * 16).astype(np.int32).reshape(-1, 1, 2)
        cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4)
        self.blit(m.astype(np.float32) / 255.0, X0, Y0, col, a, mode, glow)

    def box(self, x0, y0, x1, y1, col, a=1.0, mode='add', glow=0.0, r=0):
        if abs(y1 - y0) < 1.5 or abs(x1 - x0) < 1.5: return
        if r <= 0:
            self.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a, mode, glow)
        else:
            self.fill(rrect_pts(x0, y0, x1, y1, r), col, a, mode, glow)

    def disc(self, c, r, col, a=1.0, mode='add', glow=0.0):
        n = max(16, int(r * 0.8))
        ts = np.linspace(0, 2 * np.pi, n, endpoint=False)
        self.fill(np.stack([c[0] + r * np.cos(ts), c[1] + r * np.sin(ts)], 1), col, a, mode, glow)

    def blit(self, m, x, y, col, a=1.0, mode='add', glow=0.0, ramp=None):
        """把 alpha 蒙版 m 放到 (x,y)（左上角）"""
        x, y = int(round(x)), int(round(y))
        h, w = m.shape
        X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if X1 <= X0 or Y1 <= Y0 or a <= 0.004: return
        mm = m[Y0 - y:Y1 - y, X0 - x:X1 - x] * a
        if ramp is not None:
            colv = ramp[Y0 - y:Y1 - y]
        else:
            colv = np.array(col, np.float32)
        reg = self.C[Y0:Y1, X0:X1]
        if mode == 'add':
            reg += mm[..., None] * colv
        elif mode == 'over':
            mm3 = mm[..., None]
            reg *= (1 - mm3); reg += mm3 * colv
        elif mode == 'dark':
            reg *= (1 - mm[..., None])
        if glow > 0:
            gx0, gy0 = X0 // 2, Y0 // 2
            g = cv2.resize(mm, ((X1 - X0) // 2 or 1, (Y1 - Y0) // 2 or 1), interpolation=cv2.INTER_AREA)
            gh, gw = g.shape
            gh = min(gh, H // 2 - gy0); gw = min(gw, W // 2 - gx0)
            if gh > 0 and gw > 0:
                c = colv if ramp is None else np.array(GOLD, np.float32)
                self.G[gy0:gy0 + gh, gx0:gx0 + gw] += g[:gh, :gw, None] * c * glow

    # ------------------------------------------------ 文字
    def text(self, s, x, y, size, col=WHITE, a=1.0, name='sans_bold', anchor='c', glow=0.0, shadow=0.75,
             track=0.0, gold=False, mode='over', record=True):
        """anchor: c 居中 / l 左对齐 / r 右对齐；y 为文字视觉中线"""
        if a <= 0.004 or not s: return 0
        m, base, w, pad = text_mask(s, name, size, track)
        x0 = x - w / 2 if anchor == 'c' else (x - w if anchor == 'r' else x)
        top = y - base + size * 0.36
        X, Y = x0 - pad, top
        if shadow > 0:
            sig = max(2.0, size * 0.09)
            self.blit(blurred(s, name, size, track, sig), X + size * 0.03, Y + size * 0.05, (0, 0, 0), min(1.0, a * shadow * 1.3), 'dark')
        rp = vramp(m.shape[0], 'gold') if gold else None
        self.blit(m, X, Y, col, a, mode, glow, ramp=rp)
        if record and a > 0.3:
            self.boxes.append((x0, y - size * 0.62, x0 + w, y + size * 0.62, s))
        return w

    def rich(self, parts, x, y, size, a=1.0, anchor='c', glow=0.0):
        """parts: [(文字, 颜色, 字体, gold)]，同一行多色"""
        ws = [tw(p[0], p[2] if len(p) > 2 else 'sans_bold', size) for p in parts]
        tot = sum(ws)
        x0 = x - tot / 2 if anchor == 'c' else (x - tot if anchor == 'r' else x)
        for p, w in zip(parts, ws):
            self.text(p[0], x0, y, size, p[1], a, p[2] if len(p) > 2 else 'sans_bold', 'l', glow, gold=len(p) > 3 and p[3])
            x0 += w
        return tot

    # ------------------------------------------------ 合成
    def finish(self, bloom=1.0, vignette=0.55, grain=0.012):
        U = self.U.astype(np.float32) / 255.0
        self.C += U
        self.G += cv2.resize(U, (W // 2, H // 2), interpolation=cv2.INTER_AREA) * 0.9
        # bloom：两级高斯
        g = self.G
        g1 = cv2.GaussianBlur(cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 4)
        g2 = cv2.GaussianBlur(cv2.resize(g, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6)
        b = cv2.resize(g1, (W, H)) * 0.9 + cv2.resize(g2, (W, H)) * 0.8
        img = self.C + b * bloom
        if self.ca > 0.3:
            s = max(1, int(round(self.ca)))
            img[:, s:, 0] = img[:, :-s, 0].copy(); img[:, :-s, 2] = img[:, s:, 2].copy()
        img = img * VIG[..., None] if vignette else img
        if self.flash > 0:
            img = img + self.flash
        # 柔和高光压缩
        img = img / (1 + np.maximum(img - 0.85, 0) * 0.9)
        n = GRAIN[int(self.t * FPS) % len(GRAIN)]
        img += n[..., None] * grain
        return img


def rrect_pts(x0, y0, x1, y1, r, n=6):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in [(x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)]:
        for k in range(n + 1):
            a = a0 + k / n * math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.42 * (((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.75)) ** 2)).clip(0.35, 1).astype(np.float32)
_rng = np.random.default_rng(7)
GRAIN = [(_rng.standard_normal((H, W)).astype(np.float32)) for _ in range(6)]


def fbm(w, h, seed, octaves=5, base=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.standard_normal((max(2, n * h // w), n)).astype(np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.55
    out /= tot
    return (out - out.min()) / (out.max() - out.min())
