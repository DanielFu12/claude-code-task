"""画面母题“会亮起来的星球”：一颗暗着的星球，别人造的每一样东西是一盏灯。
经纬度贴图（海陆 + 灯）只算一次，每帧按自转角重投影到圆盘；lit 从 0 到 1，灯从“第一批”的位置往外一片片亮起来。"""
import math, functools
import numpy as np, cv2
from scipy.ndimage import map_coordinates

TW, TH = 2048, 1024


def _field(rng, n, x, y, z):
    g = rng.standard_normal((n, n, n)).astype(np.float32)
    return map_coordinates(g, [(x * 0.5 + 0.5) * (n - 1), (y * 0.5 + 0.5) * (n - 1), (z * 0.5 + 0.5) * (n - 1)], order=3, mode='nearest').astype(np.float32)


@functools.lru_cache(None)
def maps(seed=5, nl=5200, spread=0.62):
    rng = np.random.default_rng(seed); w, h = TW // 2, TH // 2
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi; lat = (np.arange(h) + 0.5) / h * np.pi - np.pi / 2
    LO, LA = np.meshgrid(lon, lat); x = np.cos(LA) * np.sin(LO); y = np.sin(LA); z = np.cos(LA) * np.cos(LO)
    f = sum(_field(rng, n, x, y, z) * a for n, a in ((5, 1.0), (9, 0.55), (17, 0.30), (33, 0.16), (65, 0.08)))
    f = (f - f.mean()) / f.std() + 0.55 * np.maximum(0, z)            # 正面陆地多一些
    land = 1 / (1 + np.exp(-(f - 0.18) * 14)); rough = _field(rng, 129, x, y, z)
    ocean = np.array([0.020, 0.036, 0.062], np.float32); dirt = np.array([0.070, 0.084, 0.108], np.float32)
    base = ocean + (dirt * (1 + 0.16 * rough)[..., None] - ocean) * land[..., None]
    coast = np.exp(-((f - 0.18) / 0.10) ** 2)[..., None] * np.array([0.05, 0.075, 0.11], np.float32); base = np.clip(base + coast, 0, 1)
    base = cv2.resize(base.astype(np.float32), (TW, TH), interpolation=cv2.INTER_CUBIC)
    # 灯：城市中心 + 围着城市的一圈小灯，落在陆地上，海岸附近更密
    P = []; ncity = nl // 26
    while len(P) < ncity:
        v = rng.standard_normal(3); v /= np.linalg.norm(v); lo = math.atan2(v[0], v[2]); la = math.asin(v[1])
        i = min(h - 1, int((la / np.pi + 0.5) * h)); j = min(w - 1, int((lo / 2 / np.pi + 0.5) * w))
        p = land[i, j] * (0.45 + 0.9 * coast[i, j].max() / 0.11)
        if rng.random() < p: P.append((v, 1.0))
    L = []
    for v, _ in P:
        L.append((v, rng.uniform(0.75, 1.0), rng.uniform(1.5, 2.6)))
        for _ in range(25):
            u = v + rng.standard_normal(3) * abs(rng.standard_normal()) * 0.055; u /= np.linalg.norm(u)
            L.append((u, rng.uniform(0.22, 0.8), rng.uniform(0.75, 1.35)))
    o = np.array([math.sin(-0.18), -0.12, math.cos(-0.18)]); o /= np.linalg.norm(o)   # 第一批灯的位置（正面）
    d = np.array([math.acos(np.clip(np.dot(u, o), -1, 1)) / np.pi for u, *_ in L]); r = rng.random(len(L)) ** 1.0
    key = spread * d + (1 - spread) * r; rank = np.empty(len(L)); rank[np.argsort(key)] = np.linspace(0, 1, len(L))
    I = np.zeros((TH, TW), np.float32); K = np.ones((TH, TW), np.float32)
    for (u, a, s), k in zip(L, rank):
        lo = math.atan2(u[0], u[2]); la = math.asin(np.clip(u[1], -1, 1)); cx = (lo / 2 / np.pi + 0.5) * TW; cy = (la / np.pi + 0.5) * TH
        sx = s / max(0.2, math.cos(la)); R = int(3 * sx) + 2; Ry = int(3 * s) + 2
        x0, x1 = max(0, int(cx) - R), min(TW, int(cx) + R + 1); y0, y1 = max(0, int(cy) - Ry), min(TH, int(cy) + Ry + 1)
        if x1 <= x0 or y1 <= y0: continue
        gx = np.exp(-((np.arange(x0, x1) - cx) / sx) ** 2 / 2); gy = np.exp(-((np.arange(y0, y1) - cy) / s) ** 2 / 2); g = (a * gy[:, None] * gx[None]).astype(np.float32)
        sub = I[y0:y1, x0:x1]; m = g > sub; sub[m] = g[m]; K[y0:y1, x0:x1][m] = k
    return base, I, K


@functools.lru_cache(24)
def disc(R, tilt=0.32):
    n = int(R) + 2; g = np.arange(-n, n + 1, dtype=np.float32) / R; X, Y = np.meshgrid(g, g); r2 = X * X + Y * Y
    Z = np.sqrt(np.clip(1 - r2, 0, 1)); al = np.clip((1 - np.sqrt(r2)) * R + 0.5, 0, 1)
    c, s = math.cos(tilt), math.sin(tilt); Y2 = Y * c - Z * s; Z2 = Y * s + Z * c
    lon = np.arctan2(X, Z2); lat = np.arcsin(np.clip(Y2, -1, 1))
    u = ((lon / 2 / np.pi + 0.5) * TW).astype(np.float32); v = ((lat / np.pi + 0.5) * TH - 0.5).astype(np.float32)
    sun = np.clip((X * -0.55 + Y * -0.62 + Z * 0.56), 0, 1); shade = (0.30 + 0.95 * sun) * (0.35 + 0.65 * Z ** 0.6)
    rim = np.exp(-((1 - np.sqrt(np.clip(r2, 0, 1))) / 0.055)) * (0.35 + 0.65 * np.clip(X * -0.6 + Y * -0.7 + 0.35, 0, 1))
    return u, v, al[..., None], shade[..., None], (Z ** 0.45)[..., None], rim[..., None]


@functools.lru_cache(24)
def halo(R):
    m = int(R * 1.55); g = np.arange(-m, m + 1, 4, dtype=np.float32) / R; X, Y = np.meshgrid(g, g); r = np.sqrt(X * X + Y * Y)
    a = np.exp(-np.clip(r - 1, 0, None) / 0.11) * np.where(r < 1, np.exp(-(1 - r) / 0.03), 1) * (0.35 + 0.65 * np.clip(X * -0.6 + Y * -0.7 + 0.4, 0, 1)) * np.clip((1.5 - r) / 0.4, 0, 1)
    return cv2.resize(a.astype(np.float32), (2 * m + 1, 2 * m + 1), interpolation=cv2.INTER_LINEAR), m


def _paste(cv, patch, x0, y0, al=None, a=1.0):
    h, w = patch.shape[:2]; H, W = cv.shape[:2]; ax, ay = max(0, x0), max(0, y0); bx, by = min(W, x0 + w), min(H, y0 + h)
    if bx <= ax or by <= ay: return
    p = patch[ay - y0:by - y0, ax - x0:bx - x0]; reg = cv[ay:by, ax:bx]
    if al is None: reg += p * a
    else: m = al[ay - y0:by - y0, ax - x0:bx - x0] * a; reg *= (1 - m); reg += p * m


def planet(cv, x, y, R, rot=0.0, lit=1.0, a=1.0, tint=(0.42, 0.62, 0.95), light=(1.0, 0.80, 0.46), seed=5, gain=1.35, surf=1.0, glow=1.0, t=0.0):
    """rot：自转角（圈）；lit：亮起来的灯的比例；gain：灯的亮度；surf：地表亮度；tint：大气边缘光颜色"""
    if a <= 0.003 or R < 4: return
    R = int(round(R)); base, I, K = maps(seed); u, v, al, shade, zf, rim = disc(R); tc = np.asarray(tint, np.float32)
    ha, m = halo(R); _paste(cv, ha[..., None] * tc * 0.55 * glow, int(round(x)) - m, int(round(y)) - m, a=a)
    uu = np.mod(u + rot * TW, TW).astype(np.float32)
    s = cv2.remap(base, uu, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * shade * 1.55 * surf
    s = s * (0.72 + 0.56 * tc) + rim * tc * 0.55 * glow
    if lit > 0 and gain > 0:
        i_ = cv2.remap(I, uu, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); k_ = cv2.remap(K, uu, v, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
        e = i_ * np.clip((lit * 1.03 - k_) / 0.03, 0, 1); e = e[..., None] * zf
        tw = 1.0 + 0.08 * math.sin(t * 1.7)
        lc = np.asarray(light, np.float32); s = s + e * (lc + (1 - lc) * np.clip(e - 0.45, 0, 1)) * 1.65 * gain * tw
        q = max(1, R // 90); sm = cv2.resize(e, (max(1, e.shape[1] // q), max(1, e.shape[0] // q)), interpolation=cv2.INTER_AREA)
        g = cv2.GaussianBlur(sm, (0, 0), 2.2) * 0.9 + cv2.GaussianBlur(sm, (0, 0), 7) * 0.9
        g = cv2.resize(g, (e.shape[1], e.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None]; s = s + g * lc * 0.62 * gain
    n = int(R) + 2; _paste(cv, s, int(round(x)) - n, int(round(y)) - n, al, a)


if __name__ == '__main__':
    import sys, time
    im = np.zeros((1080, 1920, 3), np.float32) + 0.02; t0 = time.time()
    planet(im, 480, 540, 330, 0.0, 1.0); planet(im, 1150, 400, 230, 0.02, 0.10, tint=(0.36, 0.60, 1.0)); planet(im, 1640, 640, 180, 0.3, 0.6, tint=(0.4, 0.9, 0.7), seed=9)
    t1 = time.time(); planet(im, 1150, 850, 150, 0.05, 0.5); print(t1 - t0, time.time() - t1)
    cv2.imwrite(sys.argv[1], (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1])
