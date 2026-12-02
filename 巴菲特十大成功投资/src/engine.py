"""公共渲染工具：缓动、文字排版、图层混合、照片调色、相片框（从《致敬 · 沃伦·巴菲特》复用）。

用之前先设置 W、H：import engine; engine.setup(1920, 1080)
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, '..', 'brand'))
from brand import Hud, load_logo, GOLD_STOPS, SUB_GOLD

W, H = 1920, 1080
LAY = dict(box=(1240, 690, 960, 468))


def setup(w, h, box):
    """设置画面尺寸和默认相片框（最大宽、最大高、中心 x、中心 y）"""
    global W, H
    W, H = w, h; LAY['box'] = box


# ------------------------------------------------------------------ 颜色
IVORY = np.array([0.95, 0.93, 0.89], np.float32)      # 字幕主色：象牙白
GREY = np.array([0.70, 0.67, 0.61], np.float32)       # 英文/次要文字
GOLD = np.array([0.87, 0.71, 0.44], np.float32)       # 金色（与品牌小字同色系）
GOLD_HI = np.array([1.00, 0.87, 0.62], np.float32)
EN_COL = np.array([0.84, 0.81, 0.74], np.float32)      # 字幕下方的英文原文：比次要文字更亮，手机上也看得清


# ------------------------------------------------------------------ 缓动函数
def clamp01(x):
    return min(max(x, 0.0), 1.0)


def smooth(x):                       # 平滑的 0→1
    x = clamp01(x); return x * x * (3 - 2 * x)


def ease_out(x):                     # 先快后慢
    x = clamp01(x); return 1 - (1 - x) ** 3


def fade(t, t_in, dur_in, t_out=None, dur_out=0.4):
    """在 t_in 开始用 dur_in 秒淡入，在 t_out 开始用 dur_out 秒淡出"""
    a = smooth((t - t_in) / dur_in) if dur_in > 0 else float(t >= t_in)
    if t_out is not None:
        a *= 1 - smooth((t - t_out) / dur_out)
    return a


# ------------------------------------------------------------------ 文字
FONT_DIR = os.path.join(ROOT, 'fonts')
_font_cache, _text_cache = {}, {}


def font(name, size):
    k = (name, size)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(os.path.join(FONT_DIR, name + '.ttf'), size)
    return _font_cache[k]


def text_mask(s, name, size, track=0.0, width=None):
    """把一行字渲染成灰度遮罩（0..1）。track 是字间距（单位：字号的倍数）。
    width 不为空时，字距自动拉伸到正好这么宽（两端对齐）。返回 (遮罩, 基线 y)"""
    key = (s, name, size, track, width)
    if key in _text_cache: return _text_cache[key]
    f = font(name, size)
    adv = [f.getlength(c) for c in s]
    gap = track * size
    if width is not None and len(s) > 1:
        gap = (width - sum(adv)) / (len(s) - 1)
    w = int(sum(adv) + gap * (len(s) - 1) + size * 0.6) + 4
    h = int(size * 1.75)
    base = int(size * 1.3)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    x = size * 0.3
    for c, a in zip(s, adv):
        d.text((x, base), c, font=f, fill=255, anchor='ls'); x += a + gap
    m = np.asarray(im, np.float32) / 255
    xs = np.where(m.max(0) > 0.004)[0]
    m = m[:, max(xs[0] - 2, 0): xs[-1] + 3]            # 左右裁到墨迹边缘，便于对齐
    _text_cache[key] = (m, base)
    return m, base


def blend(frame, x0, y0, mask, color, alpha):
    """把遮罩按颜色叠到画面上（普通“覆盖”混合）。x0/y0 可以是小数（亚像素定位）。
    color 可以是一个颜色 (3,)，也可以是逐行渐变 (遮罩高度, 3)"""
    if alpha <= 0.002: return
    col = np.asarray(color, np.float32)
    ix, iy = int(math.floor(x0)), int(math.floor(y0))
    fx, fy = x0 - ix, y0 - iy
    if fx > 0.01 or fy > 0.01:                          # 亚像素平移，避免文字移动时抖动
        M = np.float32([[1, 0, fx], [0, 1, fy]])
        mask = cv2.warpAffine(mask, M, (mask.shape[1] + 1, mask.shape[0] + 1), flags=cv2.INTER_LINEAR)
        if col.ndim == 2: col = np.vstack([col, col[-1:]])
    h, w = mask.shape
    xa, ya, xb, yb = max(ix, 0), max(iy, 0), min(ix + w, W), min(iy + h, H)
    if xa >= xb or ya >= yb: return
    m = mask[ya - iy:yb - iy, xa - ix:xb - ix, None] * alpha
    if col.ndim == 2: col = col[ya - iy:yb - iy, None, :]
    reg = frame[ya:yb, xa:xb]
    reg *= (1 - m); reg += m * col


SHADOW = 0.0          # 文字投影强度（0 = 不加）；投影让文字和背景分开，手机上更清楚


def draw_text(frame, s, x, y, name, size, color, alpha, align='c', track=0.0, width=None, glow=0.0, rise=0.0):
    """在 (x, 基线 y) 处写一行字。align: l 左对齐 / c 居中 / r 右对齐；rise: 向上偏移的像素"""
    if alpha <= 0.002 or not s: return 0
    m, base = text_mask(s, name, size, track, width)
    w = m.shape[1]
    x0 = x - (0 if align == 'l' else w / 2 if align == 'c' else w)
    y0 = y - base - rise
    if glow > 0:                                        # 柔光：模糊后的字形叠加在下面
        g = _glow(s, name, size, track, width)
        pad = (g.shape[1] - w) // 2
        gx, gy = x0 - pad, y0 - (g.shape[0] - m.shape[0]) // 2
        gc = np.asarray(color, np.float32)
        add_mask(frame, gx, gy, g, (gc.mean(0) if gc.ndim == 2 else gc) * glow * alpha)
    col = np.asarray(color, np.float32)
    if col.ndim == 2:                                   # 竖向渐变色（金色数字、品牌字）：重采样到字高
        src = np.linspace(0, 1, len(col)); dst = np.linspace(0, 1, m.shape[0])
        col = np.stack([np.interp(dst, src, col[:, c]) for c in range(3)], 1).astype(np.float32)
    if SHADOW > 0:                                      # 柔和投影：模糊字形，向下偏移 2px，压暗背景
        sh = _shadow(s, name, size, track, width)
        p_ = (sh.shape[1] - w) // 2
        blend(frame, round(x0 - p_ + 1), round(y0 - (sh.shape[0] - m.shape[0]) // 2 + 2), sh,
              np.zeros(3, np.float32), alpha * SHADOW)
    blend(frame, x0, y0, m, col, alpha)
    return w


_shadow_cache = {}


def _shadow(s, name, size, track, width):
    k = (s, name, size, track, width)
    if k not in _shadow_cache:
        m, _ = text_mask(s, name, size, track, width)
        p = max(4, int(size * 0.25))
        _shadow_cache[k] = np.clip(cv2.GaussianBlur(np.pad(m, p), (0, 0), max(1.5, size * 0.07)) * 1.6, 0, 1)
    return _shadow_cache[k]


_glow_cache = {}


def _glow(s, name, size, track, width):
    k = (s, name, size, track, width)
    if k not in _glow_cache:
        m, _ = text_mask(s, name, size, track, width)
        p = int(size * 0.8)
        _glow_cache[k] = cv2.GaussianBlur(np.pad(m, p), (0, 0), size * 0.22)
    return _glow_cache[k]


def add_mask(frame, x0, y0, mask, color):
    """加色混合（发光）"""
    ix, iy = int(round(x0)), int(round(y0)); h, w = mask.shape
    xa, ya, xb, yb = max(ix, 0), max(iy, 0), min(ix + w, W), min(iy + h, H)
    if xa >= xb or ya >= yb: return
    frame[ya:yb, xa:xb] += mask[ya - iy:yb - iy, xa - ix:xb - ix, None] * color


def hline(frame, x0, x1, y, color, alpha):
    if alpha <= 0.002: return
    a = alpha
    frame[int(y), int(x0):int(x1)] = frame[int(y), int(x0):int(x1)] * (1 - a) + color * a


def gold_ramp(h, stops=GOLD_STOPS):
    y = np.linspace(0, 1, h)
    return np.stack([np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], 1).astype(np.float32) / 255


# ------------------------------------------------------------------ 照片：调色
def grade(img, bw=False, neutral=False, sat=0.74):
    """统一调色：黑白照片统一成略暖的银盐色；彩色照片降饱和、略暖、轻微 S 曲线"""
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    lo, hi = np.percentile(lum, 0.8), np.percentile(lum, 99.6)
    if bw:
        L = np.clip((lum - lo) / (hi - lo), 0, 1)
        L = 0.02 + 0.95 * L ** 1.04
        tint = np.array([1, 1, 1], np.float32) if neutral else np.array([1.0, 0.965, 0.905], np.float32)
        out = L[..., None] * tint
    else:
        out = np.clip((img - lo) / (hi - lo), 0, 1)
        g = out @ np.array([0.299, 0.587, 0.114], np.float32)
        out = g[..., None] + (out - g[..., None]) * sat
        out *= np.array([1.025, 1.0, 0.95], np.float32)
        out = np.clip(out, 0, 1)
        out = out + 0.22 * (out * out * (3 - 2 * out) - out)
    return np.clip(out, 0, 1).astype(np.float32)


def read_rgb(path):
    return cv2.imread(path)[:, :, ::-1].astype(np.float32) / 255


def resize_hq(img, w, h):
    """高质量缩放：缩小用 AREA，放大用 LANCZOS + 轻微锐化"""
    if w <= img.shape[1]:
        return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    up = cv2.resize(img, (w, h), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(up, (0, 0), 1.2)
    return np.clip(up + 0.45 * (up - blur), 0, 1)


def backdrop(img, dark=0.23):
    """铺满全屏的模糊背景"""
    h, w = img.shape[:2]
    s = max(W / w, H / h) * 1.12
    b = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2
    b = b[y0:y0 + H, x0:x0 + W]
    b = cv2.GaussianBlur(b, (0, 0), 42)
    g = b.mean(2, keepdims=True)
    return ((g + (b - g) * 0.45) * dark).astype(np.float32)


class Print:
    """一张“挂着的相片”：照片 + 细边框 + 柔和投影，可缓慢推近"""

    def __init__(self, img, box_w=None, box_h=None, cx=None, cy=None):
        bw, bh, bx, by = LAY['box']
        box_w, box_h = box_w or bw, box_h or bh
        cx, cy = cx or bx, cy or by
        h, w = img.shape[:2]
        s = min(box_w / w, box_h / h)
        self.dw, self.dh = w * s, h * s
        self.ss = 1.06                                   # 预留推近余量
        self.src = resize_hq(img, int(self.dw * self.ss), int(self.dh * self.ss))
        self.cx, self.cy = cx, cy
        self.bg = backdrop(img)
        # 投影：比照片略大的模糊黑框
        pad = 60
        sh = np.zeros((self.src.shape[0] + 2 * pad, self.src.shape[1] + 2 * pad), np.float32)
        sh[pad:-pad, pad:-pad] = 1
        self.shadow = cv2.GaussianBlur(sh, (0, 0), 26) * 0.75
        self.pad = pad

    def draw(self, frame, k=1.0, dx=0.0, dy=0.0, alpha=1.0):
        """k: 当前缩放（1.0 = 正好放进框里）；dx/dy: 平移像素"""
        if alpha <= 0.002: return
        sc = k / self.ss
        sw, sh_ = self.src.shape[1], self.src.shape[0]
        cx, cy = self.cx + dx, self.cy + dy
        # 目标区域（带投影余量）
        hw, hh = sw * sc / 2, sh_ * sc / 2
        m = self.pad * sc + 4
        xa, ya = int(max(cx - hw - m, 0)), int(max(cy - hh - m, 0))
        xb, yb = int(min(cx + hw + m + 1, W)), int(min(cy + hh + m + 1, H))
        ow, oh = xb - xa, yb - ya
        # 仿射矩阵：源图坐标 -> 输出区域坐标（以中心对齐）
        M = np.float32([[sc, 0, cx - xa - sw * sc / 2], [0, sc, cy - ya - sh_ * sc / 2]])
        reg = frame[ya:yb, xa:xb]
        Ms = np.float32([[sc, 0, cx - xa - (sw + 2 * self.pad) * sc / 2],
                         [0, sc, cy - ya - (sh_ + 2 * self.pad) * sc / 2]])
        shd = cv2.warpAffine(self.shadow, Ms, (ow, oh), flags=cv2.INTER_LINEAR)
        reg *= (1 - shd * alpha)[..., None]
        img = cv2.warpAffine(self.src, M, (ow, oh), flags=cv2.INTER_LINEAR)
        a = cv2.warpAffine(np.ones(self.src.shape[:2], np.float32), M, (ow, oh), flags=cv2.INTER_LINEAR)
        a = (a * alpha)[..., None]
        reg *= (1 - a); reg += img * a
        # 细边框：0.5 像素宽的暖白描边，让照片像一张冲印的相片
        x0, y0 = cx - xa - hw, cy - ya - hh
        x1, y1 = x0 + 2 * hw, y0 + 2 * hh
        edge = np.zeros((oh, ow), np.float32)
        cv2.rectangle(edge, (int(round(x0 * 4)), int(round(y0 * 4))), (int(round(x1 * 4)), int(round(y1 * 4))),
                      1.0, 1, cv2.LINE_AA, shift=2)
        reg += (edge * 0.16 * alpha)[..., None] * np.array([1.0, 0.95, 0.86], np.float32)


