"""逐帧合成画布（float32 RGB 0..1，H×W×3，与 brand.Hud.draw 的帧格式一致）。

所有图形都是“蒙版 × 颜色 × 不透明度”的 alpha 叠加（扁平矢量，无加色光效）。
文字外框登记在 cv.boxes，供 kit/audit.py 检查重叠与遮挡。
"""
import math
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw
from style import W, H, font, cl

SS = 4  # cv2 抗锯齿子像素位数（shift）


@lru_cache(768)          # 大字一张蒙版就有 1 MB 上下，数字滚动时每帧一张；存太多会占满内存
def text_mask(s, fname, size, stroke=0, track=0.0):
    """返回 (fill_mask, stroke_mask 或 None, 左上偏移 ox, oy, 墨迹框宽高 w, h, 基线 y)。
    track：字距（字号倍数）。"""
    f = font(fname, size)
    asc, desc = f.getmetrics()
    pad = int(size * 0.3) + stroke * 2 + 2
    adv = [f.getlength(c) for c in s]
    tw = sum(adv) + track * size * max(len(s) - 1, 0)
    Wd, Hd = int(math.ceil(tw)) + 2 * pad, asc + desc + 2 * pad
    def draw(sw):
        im = Image.new('L', (Wd, Hd), 0); d = ImageDraw.Draw(im); x = pad
        for c, a in zip(s, adv):
            d.text((x, pad + asc), c, font=f, fill=255, anchor='ls', stroke_width=sw, stroke_fill=255); x += a + track * size
        return np.asarray(im, np.float32) / 255
    m = draw(0)
    st = draw(stroke) if stroke > 0 else None
    return m, st, pad, pad + asc, tw, asc + desc


def text_width(s, fname, size, track=0.0):
    return text_mask(s, fname, size, 0, track)[4]


class Canvas:
    def __init__(self, frame, t):
        self.f = frame          # float32 H×W×3
        self.t = t
        self.boxes = []         # (kind, text, x0, y0, x1, y1, alpha)

    # ------------------------------------------------ 基础叠加
    def over(self, mask, col, a, x, y):
        """把 mask（float 0..1）按颜色 col、不透明度 a 叠到 (x, y)（左上角，可为小数）"""
        if a <= 0.003: return
        x0, y0 = int(round(x)), int(round(y))
        h, w = mask.shape
        X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if X1 <= X0 or Y1 <= Y0: return
        m = mask[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a
        reg = self.f[Y0:Y1, X0:X1]
        col = np.asarray(col, np.float32)
        if col.ndim == 1:
            reg += (col - reg) * m[..., None]
        else:  # 逐像素颜色（与 mask 同尺寸）
            reg += (col[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] - reg) * m[..., None]

    def image(self, rgb, alpha, x, y, a=1.0):
        self.over(alpha, rgb, a, x, y)

    def _shape(self, x0, y0, x1, y1, painter):
        """在局部蒙版上用 cv2 抗锯齿绘制，painter(img, ox, oy) 以 1/16 像素坐标作画"""
        X0, Y0 = int(math.floor(x0)) - 3, int(math.floor(y0)) - 3
        X1, Y1 = int(math.ceil(x1)) + 3, int(math.ceil(y1)) + 3
        w, h = X1 - X0, Y1 - Y0
        if w <= 0 or h <= 0: return None, 0, 0
        m = np.zeros((h, w), np.uint8)
        painter(m, X0, Y0)
        return m.astype(np.float32) / 255, X0, Y0

    @staticmethod
    def _p(x, y, ox, oy):
        return (int(round((x - ox) * 16)), int(round((y - oy) * 16)))

    def rect(self, x0, y0, x1, y1, col, a=1.0, r=0, stroke=0):
        """圆角矩形：stroke=0 填充，>0 描边宽度"""
        if a <= 0.003: return
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        def pts(ox, oy):
            p = []
            for cx, cy, s in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
                for k in range(10 if r > 0 else 1):
                    ang = s + k / 9 * math.pi / 2 if r > 0 else s
                    p.append(self._p(cx + r * math.cos(ang), cy + r * math.sin(ang), ox, oy))
            return np.array(p, np.int32).reshape(-1, 1, 2)
        def paint(m, ox, oy):
            if stroke > 0: cv2.polylines(m, [pts(ox, oy)], True, 255, max(1, int(round(stroke))), cv2.LINE_AA, SS)
            else: cv2.fillPoly(m, [pts(ox, oy)], 255, cv2.LINE_AA, SS)
        m, X0, Y0 = self._shape(x0 - stroke, y0 - stroke, x1 + stroke, y1 + stroke, paint)
        if m is not None: self.over(m, col, a, X0, Y0)

    def poly(self, pts, col, a=1.0, stroke=0, closed=True):
        if a <= 0.003 or len(pts) < 2: return
        P = np.asarray(pts, np.float64)
        def paint(m, ox, oy):
            q = np.round((P - [ox, oy]) * 16).astype(np.int32).reshape(-1, 1, 2)
            if stroke > 0: cv2.polylines(m, [q], closed, 255, max(1, int(round(stroke))), cv2.LINE_AA, SS)
            else: cv2.fillPoly(m, [q], 255, cv2.LINE_AA, SS)
        m, X0, Y0 = self._shape(P[:, 0].min() - stroke, P[:, 1].min() - stroke, P[:, 0].max() + stroke, P[:, 1].max() + stroke, paint)
        if m is not None: self.over(m, col, a, X0, Y0)

    def polys(self, plist, col, a=1.0):
        """多块多边形一起填充（地图省份）"""
        if a <= 0.003 or not plist: return
        allp = np.concatenate([np.asarray(p, np.float64) for p in plist])
        def paint(m, ox, oy):
            qs = [np.round((np.asarray(p, np.float64) - [ox, oy]) * 16).astype(np.int32).reshape(-1, 1, 2) for p in plist]
            cv2.fillPoly(m, qs, 255, cv2.LINE_AA, SS)
        m, X0, Y0 = self._shape(allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(), allp[:, 1].max(), paint)
        if m is not None: self.over(m, col, a, X0, Y0)

    def line(self, p0, p1, col, a=1.0, th=2):
        self.poly([p0, p1], col, a, stroke=th, closed=False)

    def circle(self, c, r, col, a=1.0, stroke=0):
        if a <= 0.003 or r <= 0: return
        def paint(m, ox, oy):
            cv2.circle(m, self._p(c[0], c[1], ox, oy), int(round(r * 16)), 255, -1 if stroke == 0 else max(1, int(round(stroke))), cv2.LINE_AA, SS)
        m, X0, Y0 = self._shape(c[0] - r - stroke, c[1] - r - stroke, c[0] + r + stroke, c[1] + r + stroke, paint)
        if m is not None: self.over(m, col, a, X0, Y0)

    def shadow(self, x0, y0, x1, y1, r=12, a=0.35, sigma=14, dy=6):
        """柔和投影（面板下方）"""
        if a <= 0.003: return
        P = int(sigma * 3)
        w, h = int(x1 - x0) + 2 * P, int(y1 - y0) + 2 * P
        m = np.zeros((h, w), np.float32)
        cv2.rectangle(m, (P, P), (w - P, h - P), 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), sigma)
        self.over(m, (0, 0, 0), a, x0 - P, y0 - P + dy)

    # ------------------------------------------------ 文字
    def text(self, s, x, y, size, fname='sans_b', col=(1, 1, 1), a=1.0, anchor='m', stroke=0, stroke_col=(0, 0, 0),
             shadow=0.0, track=0.0, kind='text', dy=0.0):
        """单行文字。anchor：'l' 左 / 'm' 中 / 'r' 右（水平），y 为字的视觉中线。返回墨迹框 (x0, y0, x1, y1)。"""
        if not s: return None
        m, st, ox, base, tw, th = text_mask(s, fname, int(size), int(stroke), track)
        if anchor == 'm': xl = x - tw / 2
        elif anchor == 'r': xl = x - tw
        else: xl = x
        # 以“基线 = 视觉中线 + 0.36 字号”定位
        bl = y + size * 0.36 + dy
        X, Y = xl - ox, bl - base
        if a > 0.003:
            if shadow > 0:
                src = st if st is not None else m
                sh = cv2.GaussianBlur(src, (0, 0), max(2, size * 0.08))
                self.over(sh, (0, 0, 0), a * shadow, X + size * 0.03, Y + size * 0.06)
            if st is not None:
                self.over(st, stroke_col, a, X, Y)
            self.over(m, col, a, X, Y)
        box = (xl, bl - size * 0.88, xl + tw, bl + size * 0.12)
        if a > 0.5: self.boxes.append((kind, s, *box, a))
        return box

    def fit_text(self, s, x, y, size, max_w, **kw):
        """超宽时按比例缩小字号（不截断）"""
        fn = kw.get('fname', 'sans_b')
        w = text_width(s, fn, int(size), kw.get('track', 0.0))
        if w > max_w: size = max(12, int(size * max_w / w))
        return self.text(s, x, y, size, **kw)
