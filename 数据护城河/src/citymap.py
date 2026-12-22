"""自绘示意地图（不仿任何一家的真实截图）：街区、河、公园、道路；主街单独上色表示路况。另有俯视的真实街道和装着 99 部手机的小拖车。"""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
import engine as _e

N = 1800                                                    # 地图边长（地图坐标）
MAIN = [(-60, 1180), (430, 1060), (900, 900), (1330, 700), (1860, 520)]      # 主街
OTH = [[(-50, 330), (520, 470), (1100, 380), (1860, 120)], [(260, -50), (430, 480), (520, 1060), (430, 1860)], [(1010, -50), (900, 420), (900, 900), (1060, 1350), (1000, 1860)],
       [(1400, -50), (1330, 700), (1500, 1250), (1460, 1860)], [(-50, 1560), (520, 1470), (1040, 1500), (1860, 1330)]]


def smooth(pts, n=60):
    p = np.asarray(pts, np.float64); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        for u in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]; out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


MP = smooth(MAIN)
_d = np.r_[0, np.cumsum(np.hypot(*np.diff(MP, axis=0).T))]
def mpos(f):
    """主街上 0..1 处的坐标和方向角"""
    s = f * _d[-1]; i = int(np.clip(np.searchsorted(_d, s) - 1, 0, len(MP) - 2)); k = (s - _d[i]) / max(1e-6, _d[i + 1] - _d[i]); a, b = MP[i], MP[i + 1]
    return a + (b - a) * k, math.atan2(b[1] - a[1], b[0] - a[0])


@functools.lru_cache(2)
def base(dark=False):
    s = 2; im = Image.new('RGB', (N * s, N * s), (232, 234, 237)); d = ImageDraw.Draw(im); r = np.random.default_rng(5); S_ = lambda P: [(x * s, y * s) for x, y in P]
    for i in range(-2, 24):                                  # 街区里的小楼
        for j in range(-2, 24):
            x, y = i * 84 + j * 14, j * 84 - i * 16; w, h = r.uniform(34, 62), r.uniform(34, 62); c = [(222, 224, 229), (226, 222, 216), (218, 221, 227)][r.integers(3)]
            d.polygon(S_([(x, y), (x + w, y - w * .17), (x + w + h * .17, y + h), (x + h * .17, y + h + w * .17 - 8)]), fill=c)
    for P in ([(560, 120), (830, 90), (800, 340), (560, 400)], [(1120, 980), (1330, 900), (1400, 1180), (1180, 1260)], [(60, 640), (330, 620), (360, 900), (80, 980)]): d.polygon(S_(P), fill=(203, 232, 205))
    riv = smooth([(-80, 1760), (500, 1690), (1100, 1720), (1880, 1610)]); d.line(S_(riv), fill=(170, 211, 240), width=96 * s, joint='curve')
    for i in range(0, 24):                                   # 小路
        x = i * 84 - 18; d.line(S_([(x, -20), (x + 330, N + 20)]), fill=(247, 248, 250), width=10 * s); y = i * 84 + 66; d.line(S_([(-20, y), (N + 20, y - 330)]), fill=(247, 248, 250), width=10 * s)
    for P in OTH + [MAIN]:
        q = S_(smooth(P)); w = 40 if P is MAIN else 28; d.line(q, fill=(203, 208, 216), width=(w + 6) * s, joint='curve')
    for P in OTH + [MAIN]:
        q = S_(smooth(P)); w = 40 if P is MAIN else 28; d.line(q, fill=(255, 255, 255), width=w * s, joint='curve')
    im = im.resize((N, N), Image.LANCZOS); return np.asarray(im, np.float32) / 255


def view(w, h, cx, cy, zoom):
    """返回 (地图裁片, 地图坐标→裁片坐标)；zoom = 每个地图单位多少像素"""
    M = np.float32([[zoom, 0, w / 2 - cx * zoom], [0, zoom, h / 2 - cy * zoom]]); im = cv2.warpAffine(base(), M, (int(w), int(h)), flags=cv2.INTER_AREA if zoom < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return im, lambda p: (p[0] * zoom + w / 2 - cx * zoom, p[1] * zoom + h / 2 - cy * zoom)


def traffic(im, f, zoom, col, w=17, f0=0.0, f1=1.0, a=1.0):
    """主街 [f0,f1] 段涂上路况色"""
    P = np.array([f(p) for p in MP[int(f0 * (len(MP) - 1)):int(f1 * (len(MP) - 1)) + 1]])
    if len(P) < 2: return
    L = np.zeros(im.shape[:2], np.float32); _e.poly(L, P, max(2, w * zoom)); al = np.clip(L, 0, 1)[..., None] * a; im *= 1 - al; im += np.asarray(col, np.float32) * al


GREEN = (0.24, 0.72, 0.40); REDC = (0.84, 0.18, 0.16); ORG = (0.96, 0.60, 0.16); PHB = (0.16, 0.45, 0.95)


@functools.lru_cache(4)
def asphalt(w, h, seed=2):
    """俯视街道底：竖直方向的柏油路 + 人行道 + 树影"""
    r = np.random.default_rng(seed); im = np.zeros((h, w, 3), np.float32); n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 1.1); n /= n.std(); n2 = cv2.resize(r.standard_normal((max(2, h // 90), max(2, w // 90))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    im[:] = (0.165, 0.175, 0.195); im += (n * 0.014 + n2 * 0.010)[..., None]; return np.clip(im, 0, 1)
