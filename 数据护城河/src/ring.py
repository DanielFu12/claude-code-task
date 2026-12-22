"""母题：一圈光。四段弧线首尾相接（有人用 → 留下反馈 → 改好产品 → 更多人用），光沿着圈跑；缺一段，光就停在缺口前。
全部程序生成；在圈所在的小块上按极坐标逐像素画，边缘平滑、不用贴图。"""
import math, functools
import numpy as np, cv2
import engine as _e

BLUE = (0.36, 0.66, 1.0); HOT = (1.0, 0.86, 0.52)


@functools.lru_cache(24)
def _polar(R, m):
    n = 2 * m + 1; g = np.arange(-m, m + 1, dtype=np.float32); X, Y = np.meshgrid(g, g)
    return np.hypot(X, Y), (np.degrees(np.arctan2(X, -Y)) + 360) % 360          # 0° 在正上方，顺时针


def ring(cv, x, y, R, ph, a=1.0, lit=1.0, seg=(1, 1, 1, 1), w=None, col=BLUE, hot=HOT, n=1, gap=5.0, head=True, tail=95.0, comet=1.0):
    """ph：光头转过的圈数（0.25 = 走完第一段）；lit：整圈亮度 0..1；seg：四段各画出多少（0..1）；n：几颗光头"""
    if a <= 0.003 or R < 4: return
    R = float(R); w = w or max(5.0, R * 0.075); m = int(R + w * 5 + 10); r, th = _polar(int(R * 8), m)
    d = np.abs(r - R); aa = np.clip(w / 2 - d + 0.5, 0, 1); hgl = np.exp(-(d / (w * 1.7)) ** 2)
    q = np.minimum((th // 90).astype(np.int32), 3); u = th - q * 90.0
    span = 90 - 2 * gap; s = np.asarray(seg, np.float32)[q]; px = 57.3 / R
    along = np.clip((u - gap) / px, 0, 1) * np.clip((gap + span * s - u) / px + 0.5, 0, 1) * (s > 0.002)
    soft = np.clip((u - gap + 4) / 8, 0, 1) * np.clip((gap + span * s - u + 4) / 8, 0, 1) * (s > 0.002)
    base = 0.16 + 0.60 * lit; col = np.asarray(col, np.float32); hot = np.asarray(hot, np.float32)
    k = np.zeros_like(th)
    if comet > 0:
        for j in range(n):
            hd = ((ph + j / n) % 1.0) * 360; back = (hd - th) % 360; k = np.maximum(k, np.exp(-back / tail * 2.4) * (back < 300) + np.exp(-((360 - back) / 3.0) ** 2) * (back > 300))
        k *= comet
    tube = 0.55 + 0.45 * np.clip(1 - (d / (w / 2)) ** 2, 0, 1)                    # 管子中间亮一点
    body = (col * (base * 0.95) * (1 - 0.72 * k)[..., None] + (hot * 0.85 + 0.15) * k[..., None]) * tube[..., None]
    glow = (col * (0.05 + 0.26 * lit) + hot * 0.0) * (hgl * soft)[..., None] + hot * (0.55 * k * hgl * soft)[..., None]
    H, W = cv.shape[:2]; x0, y0 = int(round(x)) - m, int(round(y)) - m; ax, ay, bx, by = max(0, x0), max(0, y0), min(W, x0 + 2 * m + 1), min(H, y0 + 2 * m + 1)
    if bx <= ax or by <= ay: return
    sl = (slice(ay - y0, by - y0), slice(ax - x0, bx - x0)); reg = cv[ay:by, ax:bx]; al = (aa * along)[sl][..., None] * a
    reg += glow[sl] * a; reg *= 1 - al; reg += body[sl] * al
    if _e.GMASK is not None and a * _e.CUR_W >= _e.AUD_MIN: np.maximum(_e.GMASK[ay:by, ax:bx], al[..., 0], out=_e.GMASK[ay:by, ax:bx])
    if head:
        for j in range(4):
            if seg[j] < 0.98: continue
            an = math.radians(j * 90 + 90 - gap + 2.0); c = (x + R * math.sin(an), y - R * math.cos(an)); f = (math.cos(an), math.sin(an)); nrm = (math.sin(an), -math.cos(an)); s_ = w * 1.05
            hh = ((ph % 1.0) * 360 - (j * 90 + 88)) % 360; kk = comet * math.exp(-hh / tail * 2.4) if n == 1 else comet * 0.5
            L = _e.layer(); _e.fpoly(L, [(c[0] + f[0] * s_ * 1.25, c[1] + f[1] * s_ * 1.25), (c[0] + nrm[0] * s_ - f[0] * s_ * 0.3, c[1] + nrm[1] * s_ - f[1] * s_ * 0.3), (c[0] - nrm[0] * s_ - f[0] * s_ * 0.3, c[1] - nrm[1] * s_ - f[1] * s_ * 0.3)])
            _e.stroke_layer(cv, L, tuple(np.clip(col * (base + 0.12) * (1 - kk) + hot * kk, 0, 1)), a)


def pt(x, y, R, turn):
    """圈上某一点（turn：0..1，正上方起顺时针）"""
    an = turn * 2 * math.pi; return x + R * math.sin(an), y - R * math.cos(an)
