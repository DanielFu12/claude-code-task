"""巴芒价值 · 电影级片尾品牌动画（所有视频共用，竖版 / 横版通用）

画面元素汇聚成官方 logo → 清晰 logo 居中浮现 → 金色「巴芒价值」与「BUFFETT · MUNGER」随音乐重拍出现、扫过流光
→ 细金线引出关注语“关注「巴芒价值」，传承大师智慧，领悟投资真谛” → 整体淡出。

时间（秒，相对片尾起点；80 BPM，一拍 0.75 秒，与 brand/outro_music.py 生成的配乐 outro_sting.wav 对齐）：
    0.00  上一画面定格，像素从外向内“燃烧”剥离成粒子
    2.25  LAND   粒子旋涡汇聚完成，清晰 logo 在画面正中落定（闪光、光环、体积光、轻微震动）
    3.75  BRAND  重拍：金色「巴芒价值」重重落下 + 流光 + 金色火花；0.3 秒后 BUFFETT · MUNGER 字距收拢
    6.00  SLOGAN 细金线从中心向两侧展开，关注语从金线下方逐行浮出
   10.20  FADE   整体淡出到黑，12.00 结束

用法：
    from outro import Outro
    o = Outro(last_frame)            # last_frame: 上一画面最后一帧，float32 RGB 0..1，H×W×3（决定画幅）
    frame = o.render(u)              # u = 距片尾起点的秒数

    # 命令行：把任意成片的片尾替换掉（视频取 t0 之前的部分，音频在 t0 处交叉淡入片尾配乐）
    python3 brand/outro.py apply IN.mp4 T0 OUT.mp4 [--audio MIX.wav] [--kbps 990 | --crf 18] [--frame LAST.png]
    python3 brand/outro.py preview IN.mp4 T0 OUTDIR u1 u2 ...     # 抽几帧看效果
"""
import math, os, sys, json, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brand import load_logo, GOLD_STOPS, SUB_GOLD

FPS = 30
BEAT = 0.75
LAND, BRAND, SLOGAN, DUR = 3 * BEAT, 5 * BEAT, 8 * BEAT, 12.0
FADE = DUR - 1.8
STING = os.path.join(HERE, 'outro_sting.wav')

FONT_URLS = {'serif_black': ('Noto+Serif+SC', 900), 'serif_semi': ('Noto+Serif+SC', 600), 'corm_med': ('Cormorant+Garamond', 500)}


def _font(name, size):
    d = os.path.join(HERE, 'fonts'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + '.ttf')
    if not os.path.exists(p):
        import re, urllib.request
        fam, w = FONT_URLS[name]
        css = urllib.request.urlopen(urllib.request.Request(
            f'https://fonts.googleapis.com/css2?family={fam}:wght@{w}', headers={'User-Agent': 'curl'})).read().decode()
        urllib.request.urlretrieve(re.search(r'https://[^)]+\.ttf', css).group(0), p)
    return ImageFont.truetype(p, size)


# ───────────────────────────── 小工具 ─────────────────────────────
def cl(x, a=0.0, b=1.0): return min(b, max(a, x))
def lin(t, a, b): return cl((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def ein(x): x = cl(x); return x ** 3
def eback(x, s=1.6): x = cl(x); x -= 1; return 1 + x * x * ((s + 1) * x + s)
def mix(a, b, k): return np.asarray(a, np.float32) * (1 - k) + np.asarray(b, np.float32) * k


GOLD = np.array([1.0, 0.80, 0.42], np.float32)
GOLD_HI = np.array([1.0, 0.93, 0.74], np.float32)
BLUE = np.array([0.45, 0.70, 1.0], np.float32)


def gold_ramp(h):
    y = np.linspace(0, 1, h)
    return np.stack([np.interp(y, [s[0] for s in GOLD_STOPS], [s[1][c] for s in GOLD_STOPS]) for c in range(3)], 1).astype(np.float32) / 255


def text_mask(s, font, size, track=0.0, split=None):
    """单行文字的 alpha（float32，紧贴墨迹裁切）；track 为字距（字号的倍数）。
    split=i 时另外返回第 i 个字左缘在裁切后图里的横坐标（用于一行两种颜色）"""
    f = _font(font, size); pad = size
    w = int(sum(f.getlength(c) for c in s) + track * size * len(s) + 2 * pad); h = int(size * 2.2)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = pad; xsplit = None
    for i, c in enumerate(s):
        if i == split: xsplit = x
        d.text((x, h * 0.62), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + track * size
    a = np.asarray(im, np.float32) / 255
    ys, xs = np.nonzero(a > 0.01)
    m = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return (m, xsplit - xs.min()) if split is not None else m


def blit(cv, rgb, a, cx, cy, alpha=1.0, scale=1.0, add=False):
    """以 (cx, cy) 为中心贴图；rgb 可以是 (h,w,3) 或单色 (3,)"""
    if alpha <= 0.002: return
    if scale != 1.0:
        h0, w0 = a.shape; w1, h1 = max(1, int(round(w0 * scale))), max(1, int(round(h0 * scale)))
        if rgb.ndim == 3:
            pm = cv2.resize(rgb * a[..., None], (w1, h1), interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(a, (w1, h1), interpolation=cv2.INTER_LINEAR)
        if rgb.ndim == 3: rgb = pm / np.maximum(a[..., None], 1e-4)
    h, w = a.shape; H, W = cv.shape[:2]
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return
    aa = a[ya - y0:yb - y0, xa - x0:xb - x0, None] * alpha
    src = rgb[ya - y0:yb - y0, xa - x0:xb - x0] if rgb.ndim == 3 else np.asarray(rgb, np.float32)[None, None]
    sub = cv[ya:yb, xa:xb]
    if add: sub += src * aa
    else: sub *= (1 - aa); sub += src * aa


def soft_glow(a, sigma, pad=None):
    pad = int(pad if pad is not None else sigma * 3)
    return cv2.GaussianBlur(np.pad(a, pad), (0, 0), sigma)


def splat(H, W, x, y, col):
    """把一批点（双线性权重）累加到 H×W×3 画布"""
    acc = np.zeros((H * W, 3), np.float32)
    x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    for dx, dy, wgt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        xi, yi = x0 + dx, y0 + dy; ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        idx = (yi * W + xi)[ok]; v = (col * wgt)[ok]
        for c in range(3): acc[:, c] += np.bincount(idx, v[:, c], H * W)
    return acc.reshape(H, W, 3)


def bloom(img, k=4, sigma=4.0):
    H, W = img.shape[:2]
    s = cv2.resize(img, (W // k, H // k), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), sigma), (W, H), interpolation=cv2.INTER_LINEAR)


# ───────────────────────────── 片尾 ─────────────────────────────
class Outro:
    def __init__(self, last, seed=11):
        self.src = np.clip(last.astype(np.float32), 0, 1)
        H, W = self.src.shape[:2]; self.H, self.W = H, W
        self.S = S = min(W, H) / 1080.0
        vert = H > W; self.vert = vert
        rng = np.random.default_rng(seed)
        self.YY, self.XX = np.mgrid[0:H, 0:W].astype(np.float32)
        self.cx, self.cy = W / 2, H / 2
        # ── 版式：logo 落在正中，随后与文字一起整体居中
        self.logo_px = int(round((360 if vert else 290) * S))
        self.logo = load_logo(self.logo_px)
        self.f_brand = int(round((124 if vert else 112) * S)); self.f_en = int(round((40 if vert else 36) * S))
        self.f_s = int(round((38 if vert else 44) * S))
        self.m_brand = text_mask('巴芒价值', 'serif_black', self.f_brand, 0.12)
        bw = self.m_brand.shape[1]
        # BUFFETT · MUNGER：逐字排版，最终两端对齐到主标题宽度
        self.en_chars = list('BUFFETT · MUNGER'); fe = _font('corm_med', self.f_en)
        self.en_masks = [text_mask(c, 'corm_med', self.f_en) if c.strip() else None for c in self.en_chars]
        self.en_adv = np.array([fe.getlength(c) for c in self.en_chars], np.float32)
        nat = self.en_adv.sum(); self.en_track = max(0.0, (bw - nat) / (len(self.en_chars) - 1))
        # 关注语一行写完：“关注「巴芒价值」，”暖白，“传承大师智慧，领悟投资真谛”金色
        SL = '关注「巴芒价值」，传承大师智慧，领悟投资真谛'
        self.m_s, xs_ = text_mask(SL, 'serif_semi', self.f_s, 0.06, split=SL.index('传'))
        h_, w_ = self.m_s.shape
        warm = np.array([0.97, 0.95, 0.91], np.float32)[None, None] * np.ones((h_, w_, 1), np.float32)
        gold = (gold_ramp(h_)[:, None, :] * 0.95 + 0.05) * np.ones((1, w_, 1), np.float32)
        kx = np.clip((np.arange(w_, dtype=np.float32) - (xs_ - 0.3 * self.f_s)) / (0.3 * self.f_s), 0, 1)[None, :, None]
        self.c_s = warm * (1 - kx) + gold * kx
        if w_ > 0.92 * W: raise SystemExit('关注语超出画面宽度')
        self.g_brand = gold_ramp(self.m_brand.shape[0])[:, None, :] * np.ones((1, bw, 1), np.float32)
        g1, g2, g3, g4 = (int(round(v * S)) for v in ((54, 30, 64, 46) if vert else (40, 22, 46, 38)))
        hl, hb, he = self.logo_px, self.m_brand.shape[0], self.f_en
        h1 = self.m_s.shape[0]
        tot = hl + g1 + hb + g2 + he + g3 + g4 + h1
        top = H / 2 - tot / 2 - (0.02 * H if vert else 0.0)
        self.y_logo = top + hl / 2
        self.y_brand = self.y_logo + hl / 2 + g1 + hb / 2
        self.y_en = self.y_brand + hb / 2 + g2 + he / 2
        self.y_line = self.y_en + he / 2 + g3
        self.y_s = self.y_line + g4 + h1 / 2
        self.line_w = max(bw * 1.2, self.m_s.shape[1] * 0.62)
        # ── 背景：中心略亮的深蓝黑 + 暗角
        r = np.hypot((self.XX - self.cx) / W, (self.YY - self.cy) / H)
        base = mix((0.075, 0.085, 0.115), (0.022, 0.025, 0.035), np.clip(r / 0.75, 0, 1)[..., None])
        self.bg = base.astype(np.float32)
        self.vign = (1 - 0.55 * np.clip((r - 0.35) / 0.5, 0, 1) ** 1.6)[..., None].astype(np.float32)
        self.ang = np.arctan2(self.YY - self.cy, self.XX - self.cx); self.rad = np.hypot(self.XX - self.cx, self.YY - self.cy)
        # ── 剥离时刻：从画面外圈向中心“燃烧”，叠加分形噪声让边缘不规则
        nz = np.zeros((H, W), np.float32)
        for k, amp in ((8, 0.5), (24, 0.3), (64, 0.2)):
            g = rng.random((max(2, H // (max(H, W) // k)), max(2, W // (max(H, W) // k)))).astype(np.float32)
            nz += cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * amp
        rmax = math.hypot(W, H) / 2
        self.dep = (0.30 + 0.88 * (1 - self.rad / rmax) ** 1.8 + 0.24 * (nz - 0.5)).astype(np.float32)
        # ── 粒子：按亮度从上一画面取样（画面上的字和图形贡献最多），带着原来的颜色飞
        lum = self.src @ np.array([0.3, 0.55, 0.15], np.float32)
        wgt = np.clip(lum - 0.06, 0, None) ** 1.4 + 0.0003
        n = int(14000 * (W * H) / (1080 * 1920))
        pick = rng.choice(W * H, n, p=(wgt / wgt.sum()).ravel())
        sy, sx = np.divmod(pick, W)
        self.sx = sx + rng.random(n).astype(np.float32); self.sy = sy + rng.random(n).astype(np.float32)
        self.scol = np.clip(self.src[sy, sx] * 1.5 + 0.08, 0, 1.4)
        self.d = self.dep[sy, sx]
        lrgb, lal = self.logo
        ly, lx = np.nonzero(lal > 0.45)
        tp = rng.choice(len(lx), n, p=(lal[ly, lx] / lal[ly, lx].sum()))
        self.tx = (lx[tp] + self.cx - lal.shape[1] / 2 + rng.random(n)).astype(np.float32)
        self.ty = (ly[tp] + self.cy - lal.shape[0] / 2 + rng.random(n)).astype(np.float32)
        self.tcol = lrgb[ly[tp], lx[tp]].astype(np.float32) * 1.15
        self.arr = (LAND - 0.08 - 0.55 * rng.random(n) ** 1.5).astype(np.float32)
        self.spin = (0.45 + 0.45 * rng.random(n)).astype(np.float32) * 2 * np.pi
        self.wob = rng.random((n, 2)).astype(np.float32) * 6.28
        self.wamp = (rng.random(n) * 70 * S).astype(np.float32)
        self.bright = (0.6 + 0.8 * rng.random(n)).astype(np.float32)
        # 前景虚化光斑（景深）
        m = 16
        self.bk = dict(x=rng.random(m) * W, y=rng.random(m) * H, r=(26 + 60 * rng.random(m)) * S, v=(rng.random(m) - 0.5) * 220 * S,
                       a=0.025 + 0.05 * rng.random(m), ph=rng.random(m) * 6.28)
        # 漂浮尘埃（整个片尾都在）
        q = 170
        self.dust = dict(x=rng.random(q) * W, y=rng.random(q) * H, s=0.4 + rng.random(q), v=(rng.random(q) * 2 - 1) * 10 * S, ph=rng.random(q) * 6.28)
        # 火花（重拍时从「巴芒价值」四周迸出）
        k = 130
        self.sp = dict(x=(rng.random(k) - 0.5) * bw * 1.05, y=(rng.random(k) - 0.5) * self.m_brand.shape[0],
                       vx=(rng.random(k) - 0.5) * 900 * S, vy=(-rng.random(k) * 620 - 80) * S, life=0.5 + 0.7 * rng.random(k))

    # ── 粒子位置
    def ppos(self, u):
        k = np.clip((u - self.d) / np.maximum(self.arr - self.d, 0.3), 0, 1)
        e = np.where(k < 0.5, 16 * k ** 5, 1 - (-2 * k + 2) ** 5 / 2)       # 慢慢脱离 → 加速卷入 → 缓缓落位
        rs = np.hypot(self.sx - self.cx, self.sy - self.cy); ts = np.arctan2(self.sy - self.cy, self.sx - self.cx)
        rg = np.hypot(self.tx - self.cx, self.ty - self.cy); tg = np.arctan2(self.ty - self.cy, self.tx - self.cx)
        dth = (tg - ts + np.pi) % (2 * np.pi) - np.pi
        th = ts + (dth + self.spin) * e
        r = rs + (rg - rs) * e
        bump = np.sin(np.pi * e)
        x = self.cx + r * np.cos(th) + self.wamp * bump * np.sin(self.wob[:, 0] + 5 * e)
        y = self.cy + r * np.sin(th) + self.wamp * bump * np.cos(self.wob[:, 1] + 4 * e)
        land = k >= 1
        x = np.where(land, self.tx, x); y = np.where(land, self.ty, y)
        return x, y, k

    def particles(self, u):
        H, W = self.H, self.W
        xs, ys, cs = [], [], []
        x1, y1, k = self.ppos(u)
        live = (u >= self.d)
        c_mid = mix(self.scol, GOLD[None], np.clip(k / 0.35, 0, 1)[:, None] ** 0.8)
        col = mix(c_mid, self.tcol, np.clip((k - 0.78) / 0.22, 0, 1)[:, None] ** 1.5)
        energy = (0.45 + 1.1 * np.abs(np.sin(np.pi * np.clip(k, 0, 1))) ** 1.2) * (1 - 0.45 * np.clip((k - 0.75) / 0.25, 0, 1)) * self.bright
        col = col * (energy * live)[:, None]
        n_sub = 9; span = 0.11 * float(np.clip((u - 0.3) / 0.5, 0.15, 1))
        for j in range(n_sub):                   # 运动模糊：沿轨迹往回取几个点
            uu = u - span * j / (n_sub - 1)
            xj, yj, kj = (x1, y1, k) if j == 0 else self.ppos(uu)
            ok = (uu >= self.d)
            xs.append(xj[ok]); ys.append(yj[ok]); cs.append(col[ok] * (1.0 - 0.1 * j) * 0.55)
        acc = splat(H, W, np.concatenate(xs), np.concatenate(ys), np.concatenate(cs))
        acc = cv2.GaussianBlur(acc, (0, 0), 0.6 * self.S + 0.3)
        core = 1 - np.exp(-acc * 1.4)                       # 柔和压缩：粒子再密也不会糊成一团白光
        return core * 0.95 + bloom(core, 4, 3.0) * 0.55 + bloom(core, 8, 7.0) * 0.45

    # ── 文字与光效
    def shimmer(self, rgb, a, sweep):
        if not (0 <= sweep <= 1): return rgb, None
        h, w = a.shape; xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
        pos = (-0.3 + 1.6 * sweep) * w
        band = np.exp(-(((xs + 0.45 * ys) - pos) / (0.07 * w + 10)) ** 2)
        out = np.clip(rgb + (np.asarray((1.0, 0.98, 0.92), np.float32) - rgb) * band[..., None] * 0.92, 0, 1.3)
        return out, a * band

    def render(self, u):
        H, W, S = self.H, self.W, self.S
        cv = self.bg.copy()
        # 1 上一画面：定格、外圈先燃烧剥离
        if u < 2.0:
            front = self.dep - u
            vis = np.clip(front / 0.07, 0, 1)[..., None]
            burn = np.exp(-((front - 0.015) / 0.04) ** 2)[..., None] * float(lin(u, 0.15, 0.4))
            src = self.src * vis + (GOLD * 1.6) * burn * np.clip((self.src.max(2, keepdims=True) - 0.08) * 2.5, 0, 1)
            cv = cv * (1 - vis) + src * 1.0 + 0 * burn
        # 体积光：从 logo 中心放射的光束，落定时最强，之后一直很淡地转着
        gr = lin(u, LAND - 0.5, LAND) * (1 - 0.72 * ease(lin(u, LAND, LAND + 1.4)))
        gr *= (1 - ease(lin(u, FADE - 0.3, DUR)))
        ycen = self.logo_y(u)
        if gr > 0.002:
            ang = np.arctan2(self.YY - ycen, self.XX - self.cx); rad = np.hypot(self.XX - self.cx, self.YY - ycen)
            rays = sum(w * (0.5 + 0.5 * np.cos(f * ang + ph + sp * u)) ** pw for f, ph, sp, pw, w in
                       ((7, 0.0, 0.18, 12, 0.7), (11, 1.7, -0.12, 16, 0.55), (17, 3.1, 0.09, 22, 0.45), (23, 0.6, -0.07, 30, 0.35)))
            fall = np.exp(-rad / (0.42 * min(W, H))) * np.clip((rad - 0.12 * self.logo_px) / (0.3 * self.logo_px), 0, 1)
            cv += (rays * fall)[..., None] * BLUE[None, None] * 0.24 * gr
        # 漂浮尘埃
        d = self.dust; tw = 0.5 + 0.5 * np.sin(d['ph'] + u * 1.7)
        dx = (d['x'] + d['v'] * u) % W; dy = (d['y'] - 14 * S * u * d['s']) % H
        cv += bloom(splat(H, W, dx, dy, (GOLD[None] * (0.35 * tw * d['s'])[:, None]).astype(np.float32)), 2, 1.2) * 1.6 * (1 - 0.6 * lin(u, FADE, DUR))
        # 2 粒子旋涡（落定后 0.35 秒内交给清晰 logo）
        pk = 1 - ease(lin(u, LAND - 0.15, LAND + 0.3))
        if pk > 0 and u > 0.05:
            cv += self.particles(u) * pk
        # 前景虚化光斑
        if u < LAND + 0.6:
            b = self.bk; ba = lin(u, 0.25, 0.9) * (1 - lin(u, LAND - 0.2, LAND + 0.6))
            if ba > 0:
                L = np.zeros((H, W), np.float32)
                for i in range(len(b['x'])):
                    x = (b['x'][i] + b['v'][i] * u) % W; y = b['y'][i] + 18 * S * math.sin(b['ph'][i] + u)
                    cv2.circle(L, (int(x), int(y)), int(b['r'][i]), float(b['a'][i]), -1, cv2.LINE_AA)
                L = cv2.GaussianBlur(L, (0, 0), 10 * S + 2)
                cv += L[..., None] * mix(GOLD, BLUE, 0.35)[None, None] * ba
        # 3 logo 落定 → 随后上移给文字让位
        la = ease(lin(u, LAND - 0.22, LAND + 0.18))
        if la > 0:
            rgb, al = self.logo; v = u - LAND
            sc = 1.0 + 0.07 * (1 - eout(lin(v, 0.0, 1.3)))
            g = soft_glow(al, 22 * S); blit(cv, BLUE * 0.95, g, self.cx, ycen, la * (0.42 + 0.06 * math.sin(u * 2.1)), sc, add=True)
            g2 = soft_glow(al, 70 * S); blit(cv, BLUE * 0.6, g2, self.cx, ycen, la * 0.35, sc, add=True)
            blit(cv, rgb, al, self.cx, ycen, la, sc)
            if 0 <= v < 1.4:                    # 落定瞬间：核心闪光 + 横向镜头光条 + 冲击光环
                f = math.exp(-v * 4.2)
                core = np.exp(-(((self.XX - self.cx) ** 2 + (self.YY - ycen) ** 2) / (2 * (0.20 * min(W, H)) ** 2)))
                cv += core[..., None] * np.array([0.65, 0.82, 1.0], np.float32) * 0.85 * f
                streak = np.exp(-((self.YY - ycen) / (5 * S + 1)) ** 2 - ((self.XX - self.cx) / (0.46 * W)) ** 2)
                cv += streak[..., None] * np.array([0.55, 0.78, 1.0], np.float32) * 1.3 * math.exp(-v * 2.6)
                rr = self.logo_px * 0.55 + eout(v / 1.4) * 0.62 * max(W, H)
                ring = np.exp(-((np.hypot(self.XX - self.cx, self.YY - ycen) - rr) / (3 + 9 * S * (1 - v / 1.4))) ** 2)
                cv += ring[..., None] * np.array([0.55, 0.78, 1.0], np.float32) * 0.55 * (1 - v / 1.4) ** 1.5
        # 4 重拍：「巴芒价值」重重落下 + 流光 + 火花；BUFFETT · MUNGER 字距收拢
        w_ = u - BRAND
        if w_ > -0.08:
            a1 = ease(lin(w_, -0.08, 0.10)); s1 = 1.0 + 0.30 * (1 - eback(lin(w_, -0.08, 0.42), 1.2))
            rgb = self.g_brand; al = self.m_brand
            if w_ < 0.5:                          # 冲击时的暖色光晕（只在字后方）
                g = soft_glow(al, 40 * S); blit(cv, np.array([1.0, 0.72, 0.35], np.float32), g, self.cx, self.y_brand, 0.75 * (1 - lin(w_, 0.0, 0.5)) ** 1.5, 1.0, add=True)
            for j in (3, 2, 1):                   # 落下时的缩放拖影
                if w_ < 0.3: blit(cv, rgb, al, self.cx, self.y_brand, a1 * 0.16 * (1 - lin(w_, 0, 0.3)), s1 + 0.06 * j, add=True)
            sw = lin(w_, 0.18, 1.45) if w_ < 1.5 else (lin(u, 8.2, 9.4) if 8.2 <= u <= 9.4 else -1)
            rgb2, band = self.shimmer(rgb, al, sw)
            sh = soft_glow(al, 8 * S); blit(cv, np.zeros(3, np.float32), np.clip(sh * 1.2, 0, 1), self.cx, self.y_brand + 5 * S, a1 * 0.7, s1)
            blit(cv, GOLD * 0.9, soft_glow(al, 14 * S), self.cx, self.y_brand, a1 * 0.45, s1, add=True)
            blit(cv, rgb2, al, self.cx, self.y_brand, a1, s1)
            if band is not None: blit(cv, np.array([1.0, 0.92, 0.75], np.float32), soft_glow(band, 6 * S), self.cx, self.y_brand, a1 * 0.9, s1, add=True)
            # 火花
            if 0 <= w_ < 1.3:
                p = self.sp; tt = w_
                x = self.cx + p['x'] * 1.02 + p['vx'] * tt; y = self.y_brand + p['y'] + p['vy'] * tt + 700 * S * tt * tt
                life = np.clip(1 - tt / p['life'], 0, 1) ** 1.5
                acc = splat(H, W, x, y, (GOLD_HI[None] * (life * 2.2)[:, None]).astype(np.float32))
                cv += cv2.GaussianBlur(acc, (0, 0), 0.8) + bloom(acc, 4, 2.5) * 1.5
            # BUFFETT · MUNGER
            e2 = w_ - 0.30
            if e2 > -0.05:
                a2 = ease(lin(e2, -0.05, 0.35)); kk = eout(lin(e2, -0.05, 0.85))
                tr = self.en_track * (1 + 2.2 * (1 - kk))
                tot = self.en_adv.sum() + tr * (len(self.en_chars) - 1)
                x = self.cx - tot / 2; sw2 = lin(e2, 0.35, 1.45) if e2 < 1.5 else -1
                col = np.asarray(SUB_GOLD, np.float32) / 255 * 1.05
                for c, m_, adv in zip(self.en_chars, self.en_masks, self.en_adv):
                    if m_ is not None:
                        cc = col
                        if 0 <= sw2 <= 1:
                            pos = self.cx - tot / 2 + (-0.2 + 1.4 * sw2) * tot
                            cc = col + (np.array([1.0, 0.96, 0.86], np.float32) - col) * math.exp(-((x + adv / 2 - pos) / (0.08 * tot)) ** 2)
                        blit(cv, cc, m_, x + adv / 2, self.y_en, a2)
                    x += adv + tr
        # 5 细金线引出关注语
        z = u - SLOGAN
        if z > -0.05:
            kl = eout(lin(z, -0.05, 0.6)); hw = self.line_w / 2 * kl
            L = np.zeros((H, W), np.float32)
            cv2.line(L, (int(self.cx - hw), int(self.y_line)), (int(self.cx + hw), int(self.y_line)), 1.0, max(1, int(round(2 * S))), cv2.LINE_AA)
            fadeedge = np.clip(1 - np.abs(self.XX - self.cx) / (hw + 1e-3), 0, 1) ** 0.25
            cv += (L * fadeedge)[..., None] * GOLD * 0.95 + cv2.GaussianBlur(L * fadeedge, (0, 0), 3 * S)[..., None] * GOLD * 0.9
            for sx_ in (-1, 1):                  # 两端的光点
                g = np.exp(-(((self.XX - (self.cx + sx_ * hw)) ** 2 + (self.YY - self.y_line) ** 2) / (2 * (5 * S) ** 2)))
                cv += g[..., None] * GOLD_HI * 1.6 * kl * (1 - 0.6 * lin(z, 0.6, 1.4))
            k = eout(lin(z, 0.25, 1.05))
            if k > 0:                                # 关注语一整行从金线下方浮出：起始位置贴着金线，超出金线的部分被遮住
                m_ = self.m_s; yy = self.y_s
                y_now = yy - (1 - k) * (yy - self.y_line); h = m_.shape[0]
                top_cut = int(max(0, (self.y_line + 2 * S) - (y_now - h / 2)))
                mm = m_.copy(); mm[:top_cut] = 0
                sh = soft_glow(mm, 5 * S); blit(cv, np.zeros(3, np.float32), np.clip(sh * 1.2, 0, 1), self.cx, y_now + 3 * S, k * 0.6)
                blit(cv, self.c_s, mm, self.cx, y_now, k)
        # 整体：缓慢推近 + 落定震动；暗角；淡出
        push = 1.0 + 0.035 * ease(lin(u, LAND, DUR))
        v = u - LAND; shk = (3.0 * S * math.exp(-v * 7) * math.sin(v * 95), 2.4 * S * math.exp(-v * 7) * math.cos(v * 81)) if v >= 0 else (0, 0)
        v2 = u - BRAND
        if v2 >= 0: shk = (shk[0] + 2.0 * S * math.exp(-v2 * 8) * math.sin(v2 * 88), shk[1] + 2.6 * S * math.exp(-v2 * 8) * math.cos(v2 * 70))
        M = np.float32([[push, 0, (1 - push) * self.cx + shk[0]], [0, push, (1 - push) * self.cy + shk[1]]])
        cv = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        cv *= self.vign
        cv *= 1 - ease(lin(u, FADE, DUR - 0.05))
        return np.clip(cv, 0, 1)

    def logo_y(self, u):
        return self.cy + (self.y_logo - self.cy) * ease(lin(u, BRAND - 0.75, BRAND - 0.05))


# ───────────────────────────── 命令行 ─────────────────────────────
def to8(x): return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def probe(p, what='format=duration'):
    return subprocess.run(['ffprobe', '-v', 'error', '-show_entries', what, '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()


def last_frame(video, t0):
    """取 t0 之前的最后一帧（精确解码）"""
    fd, tmp = tempfile.mkstemp(suffix='.png'); os.close(fd)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % max(0, t0 - 1.0), '-i', video, '-t', '%.3f' % min(1.0, t0),
                    '-update', '1', tmp], check=True)
    im = cv2.imread(tmp)[..., ::-1].astype(np.float32) / 255; os.remove(tmp)
    return im


def render_clip(last, out, procs=4):
    """渲染 12 秒片尾（高质量中间文件，CRF 12），多进程分块"""
    H, W = last.shape[:2]; n = int(round(DUR * FPS))
    fd, lp = tempfile.mkstemp(suffix='.npy'); os.close(fd); np.save(lp, last.astype(np.float16))
    step = (n + procs - 1) // procs; parts = []; ps = []
    for k in range(procs):
        part = out + '.part%d.mp4' % k; parts.append(part)
        ps.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '_chunk', lp, str(k * step), str(min(n, (k + 1) * step)), part],
                                   env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')))
    for p in ps:
        if p.wait() != 0: raise SystemExit('outro chunk failed')
    lst = out + '.txt'; open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(p) for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    for p in parts + [lst, lp]: os.remove(p)


def _chunk(lp, f0, f1, out):
    last = np.load(lp).astype(np.float32); H, W = last.shape[:2]; o = Outro(last)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(to8(o.render(i / FPS)).tobytes())
    p.stdin.close(); p.wait()


def build_audio(head_wav, t0, out_wav, sr=48000):
    """正片音频截到 t0（尾部 0.6 秒淡出），在 t0 处接片尾配乐；整片响度回到 −14 LUFS、真峰 ≤ −1.2 dBTP"""
    import soundfile as sf, pyloudnorm as pyln
    y, r = sf.read(head_wav, always_2d=True)
    if r != sr:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', head_wav, '-ar', str(sr), '-ac', '2', out_wav + '.rs.wav'], check=True)
        y, r = sf.read(out_wav + '.rs.wav', always_2d=True); os.remove(out_wav + '.rs.wav')
    if y.shape[1] == 1: y = np.repeat(y, 2, 1)
    if not os.path.exists(STING): subprocess.run([sys.executable, os.path.join(HERE, 'outro_music.py')], check=True)
    st, r2 = sf.read(STING, always_2d=True); assert r2 == sr
    i0 = int(round(t0 * sr)); xf = int(0.6 * sr)
    head = y[:i0 + xf].copy()
    if len(head) < i0 + xf: head = np.pad(head, ((0, i0 + xf - len(head)), (0, 0)))
    head[i0:] *= np.linspace(1, 0, xf)[:, None] ** 2
    n = i0 + int(DUR * sr); outp = np.zeros((n, 2))
    outp[:len(head)] += head[:n]
    meter = pyln.Meter(sr)
    # 片尾配乐的响度对齐正片最后 20 秒的音乐 / 旁白水平（略低 1 dB，收而不吵）
    ref = meter.integrated_loudness(y[max(0, i0 - 20 * sr):i0]) if i0 > 3 * sr else -16.0
    stl = meter.integrated_loudness(st[:int((DUR - 1.8) * sr)])
    st = st * 10 ** ((ref - 1.0 - stl) / 20)
    outp[i0:i0 + len(st)] += st[:n - i0]
    L = meter.integrated_loudness(outp); outp *= 10 ** ((-14.0 - L) / 20)
    pk = np.abs(outp).max(); lim = 10 ** (-1.2 / 20)
    if pk > lim:                                   # 软限幅（只压极少数峰值）
        outp = np.where(np.abs(outp) > 0.8 * lim, np.sign(outp) * (0.8 * lim + 0.2 * lim * np.tanh((np.abs(outp) - 0.8 * lim) / (0.2 * lim))), outp)
    sf.write(out_wav, outp.astype(np.float32), sr, subtype='PCM_24')
    print('audio LUFS %.1f  peak %.2f dBFS' % (meter.integrated_loudness(outp), 20 * np.log10(np.abs(outp).max())))


def apply(video, t0, out, audio=None, kbps=None, crf=None, frame=None, abitrate='160k'):
    t0 = float(t0)
    wd = tempfile.mkdtemp(prefix='outro_', dir=os.path.dirname(os.path.abspath(out)))
    last = cv2.imread(frame)[..., ::-1].astype(np.float32) / 255 if frame else last_frame(video, t0)
    clip = os.path.join(wd, 'outro.mp4'); render_clip(last, clip)
    head_wav = audio
    if head_wav is None:
        head_wav = os.path.join(wd, 'head.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vn', '-ac', '2', '-ar', '48000', head_wav], check=True)
    aw = os.path.join(wd, 'audio.wav'); build_audio(head_wav, t0, aw)
    nf = int(round(t0 * FPS))
    fc = ('[0:v]trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p[a];[1:v]setpts=PTS-STARTPTS,format=yuv420p[b];'
          '[a][b]concat=n=2:v=1:a=0[v]' % nf)
    base = ['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', clip, '-i', aw, '-filter_complex', fc, '-map', '[v]', '-map', '2:a']
    if kbps:
        pl = os.path.join(wd, 'p2')
        subprocess.run(base[:-4] + ['-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '%dk' % kbps, '-tune', 'animation',
                                    '-pass', '1', '-passlogfile', pl, '-an', '-f', 'null', '/dev/null'], check=True)
        subprocess.run(base + ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '%dk' % kbps, '-tune', 'animation', '-maxrate', '4500k',
                               '-bufsize', '6000k', '-pass', '2', '-passlogfile', pl, '-c:a', 'aac', '-b:a', abitrate, '-ar', '48000',
                               '-movflags', '+faststart', out], check=True)
    else:
        subprocess.run(base + ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf or 18), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', abitrate,
                               '-ar', '48000', '-movflags', '+faststart', out], check=True)
    for f in os.listdir(wd): os.remove(os.path.join(wd, f))
    os.rmdir(wd)
    print('done -> %s  (%.2fs, %.1f MB)' % (out, float(probe(out)), os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '_chunk': _chunk(a[1], int(a[2]), int(a[3]), a[4])
    elif a[0] == 'preview':
        last = last_frame(a[1], float(a[2])); os.makedirs(a[3], exist_ok=True); o = Outro(last)
        for u in a[4:]: cv2.imwrite(os.path.join(a[3], 'outro_%05.2f.png' % float(u)), to8(o.render(float(u)))[..., ::-1])
    elif a[0] == 'clip':
        render_clip(last_frame(a[1], float(a[2])), a[3])
    elif a[0] == 'apply':
        kw = {}; rest = a[4:]
        while rest:
            k = rest.pop(0)
            if k == '--audio': kw['audio'] = rest.pop(0)
            elif k == '--kbps': kw['kbps'] = int(rest.pop(0))
            elif k == '--crf': kw['crf'] = int(rest.pop(0))
            elif k == '--frame': kw['frame'] = rest.pop(0)
            elif k == '--abitrate': kw['abitrate'] = rest.pop(0)
        apply(a[1], a[2], a[3], **kw)
