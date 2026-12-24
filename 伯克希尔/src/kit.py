"""合成器：影像优先。底层是首尾相接的实拍/资料影像（edit.cut_list），上面叠字幕、数字、图表、引语卡。
ORIENT=v → 1080×1920；ORIENT=h → 1920×1080，两版各自摆位、各自取景，不互相裁切。
画布为 uint8 RGB；文字与图形都是带透明度的小图层，登记到 REC 供 src/audit.py 做版式审查。"""
import os, sys, re, json, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); os.chdir(ROOT)
sys.path[:0] = [HERE, os.path.join(ROOT, '..', 'brand')]
cv2.setNumThreads(1)
HZ = os.environ.get('ORIENT', 'v') == 'h'
W, H = (1920, 1080) if HZ else (1080, 1920)
FPS = 30
PIC_H = 1080 if HZ else 1470                       # 影像区高度（竖版下方留给字幕）
BG = np.array([11, 14, 20], np.uint8)
GOLD, GOLD2, CREAM, WHITE = (232, 193, 122), (255, 221, 158), (243, 236, 222), (255, 255, 255)
GREY, RED, BLUE, GREEN = (178, 176, 170), (242, 116, 96), (122, 168, 214), (134, 196, 146)
def HV(v, h): return h if HZ else v

# ---------------------------------------------------------------- 时间
from script import LINES
TL = json.load(open('work/timeline.json')); SEG = {s['id']: s for s in TL['segs']}; CH = TL['chapters']; TOTAL = TL['total']
NF = int(round(TOTAL * FPS))
_SAY = {l[0]: (l[3] or l[2]) for l in LINES}
def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']
def WT(i, sub, d=0.0):
    k = _SAY[i].find(sub)
    if k < 0: raise KeyError((i, sub))
    for idx, tt in SEG[i].get('ct', []):
        if idx >= k: return S(i) + tt + d
    return S(i) + SEG[i]['dur'] * k / max(len(_SAY[i]), 1) + d
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def env(t, a, b, fi=0.35, fo=0.28): return cl(min((t - a) / fi if fi else 1, (b - t) / fo if fo else 1))

# ---------------------------------------------------------------- 文字
FALL = {'oswald': 'sans_bold', 'corm': 'serif_reg', 'corm_med': 'serif_semi', 'playfair': 'serif_semi', 'mono': 'sans_med', 'typewriter': 'serif_reg'}
@functools.lru_cache(None)
def font(n, sz): return ImageFont.truetype(f'fonts/{n}.ttf', sz)
@functools.lru_cache(4096)
def _runs(s, fnt, sz, tr):
    s = re.sub(r"(?<=[A-Za-z])’(?=[A-Za-z])", "'", s)
    f = font(fnt, sz); fb = font(FALL[fnt], int(sz * .92)) if fnt in FALL else f
    x, R = 0.0, []
    for c in s:
        g = fb if ord(c) > 0x2E7F or (c in '→−' and fnt in FALL) else f
        R.append((c, x, g)); x += g.getlength(c) + tr * sz
    return R, x - tr * sz
def tw(s, fnt, sz, tr=0.0): return _runs(s, fnt, int(sz), tr)[1]
@functools.lru_cache(900)
def _sprite(s, fnt, sz, tr, stroke, shadow):
    """→ (字形 mask, 阴影 mask, 左上角相对基线起点的偏移)"""
    R, w = _runs(s, fnt, sz, tr); p = int(sz * .5) + 10; h = int(sz * 1.5) + 2 * p; base = p + int(sz * 1.08)
    a = Image.new('L', (int(w) + 2 * p, h)); d = ImageDraw.Draw(a)
    for c, x, g in R: d.text((p + x, base), c, font=g, fill=255, anchor='ls')
    m = np.asarray(a)
    b = np.zeros_like(m)
    if stroke:
        q = Image.new('L', a.size); e = ImageDraw.Draw(q)
        for c, x, g in R: e.text((p + x, base), c, font=g, fill=255, anchor='ls', stroke_width=stroke)
        b = np.asarray(q)
    if shadow:
        s1 = cv2.GaussianBlur(np.roll(m, max(1, sz // 22), 0), (0, 0), max(2, sz * .07)).astype(np.float32) * 1.25 * shadow
        s2 = cv2.GaussianBlur(m, (0, 0), max(4, sz * .22)).astype(np.float32) * .85 * shadow
        b = np.maximum(b, np.clip(s1 + s2, 0, 235)).astype(np.uint8)
    return m, b, p, base

class Canvas:
    REC = None
    def __init__(self, im): self.im = im; self.tag = ''
    def rec(self, **k):
        if Canvas.REC is not None: k['c'] = self.tag; Canvas.REC.append(k)
    def _roi(self, x, y, m):
        x, y = int(round(x)), int(round(y)); h, w = m.shape[:2]
        X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        return None if X0 >= X1 or Y0 >= Y1 else (slice(Y0, Y1), slice(X0, X1), slice(Y0 - y, Y1 - y), slice(X0 - x, X1 - x))
    def paint(self, x, y, m, col, a=1.0):
        """m uint8 mask；col 颜色或 HxWx3；a 不透明度"""
        r = self._roi(x, y, m)
        if r is None or a <= .004 or self.im is None: return
        q = self.im[r[0], r[1]]; k = m[r[2], r[3]].astype(np.float32)[..., None] * (a / 255)
        c = np.asarray(col, np.float32); c = c[r[2], r[3]] if c.ndim == 3 else c
        q[:] = (q * (1 - k) + c * k + .5).astype(np.uint8)
    def text(self, s, x, y, sz, fnt='sans_med', col=CREAM, a=1.0, an='m', tr=0.0, stroke=0, shadow=.8, k=1.0):
        """y = 视觉中线；an: l/m/r"""
        if a <= .004 or not s: return 0
        sz = int(round(sz)); m, b, p, base = _sprite(s, fnt, sz, tr, stroke, shadow); w = tw(s, fnt, sz, tr)
        x0 = x - (w / 2 if an == 'm' else w if an == 'r' else 0); by = y + sz * .36
        if Canvas.REC is not None: self.rec(k='t', s=s, b=[round(x0), round(by - sz * .86), round(x0 + w), round(by + sz * .14)], a=round(a, 3), sz=sz, f=fnt)
        if self.im is None: return w
        if abs(k - 1) > .003:                       # 弹入缩放
            h2, w2 = int(m.shape[0] * k), int(m.shape[1] * k); cx, cy = x0 + w / 2, by - sz * .36
            m = cv2.resize(m, (w2, h2), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR); b = cv2.resize(b, (w2, h2))
            X, Y = cx - (p + w / 2) * k, cy - (base - sz * .36) * k
        else: X, Y = x0 - p, by - base
        if shadow or stroke: self.paint(X, Y, b, (4, 5, 8), a * .92)
        self.paint(X, Y, m, col, a); return w
    def box(self, x0, y0, x1, y1, col, a=1.0, r=0, rec=False):
        if a <= .004 or x1 - x0 < 1 or y1 - y0 < 1: return
        if rec: self.rec(k='b', b=[round(x0), round(y0), round(x1), round(y1)], a=round(a, 3))
        if self.im is None: return
        w, h = int(round(x1 - x0)) + 2, int(round(y1 - y0)) + 2; m = np.zeros((h, w), np.uint8); r = int(min(r, (w - 2) / 2, (h - 2) / 2))
        if r:
            for c in ((r, r), (w - 2 - r, r), (r, h - 2 - r), (w - 2 - r, h - 2 - r)): cv2.circle(m, c, r, 255, -1, cv2.LINE_AA)
            m[r:h - 1 - r, 0:w - 1] = 255; m[0:h - 1, r:w - 1 - r] = 255
        else: m[:h - 2, :w - 2] = 255
        self.paint(x0, y0, m, col, a)
    def frame(self, x0, y0, x1, y1, col, a=1.0, r=14, th=2):
        if self.im is None or a <= .004: return
        w, h = int(x1 - x0) + 6, int(y1 - y0) + 6; m = np.zeros((h, w), np.uint8); q = [(3 + r, 3), (w - 3 - r, 3), (w - 3, 3 + r), (w - 3, h - 3 - r), (w - 3 - r, h - 3), (3 + r, h - 3), (3, h - 3 - r), (3, 3 + r)]
        for i in (0, 2, 4, 6): cv2.line(m, q[i], q[i + 1], 255, th, cv2.LINE_AA)
        for c, s in (((3 + r, 3 + r), 180), ((w - 3 - r, 3 + r), 270), ((w - 3 - r, h - 3 - r), 0), ((3 + r, h - 3 - r), 90)): cv2.ellipse(m, c, (r, r), s, 0, 90, 255, th, cv2.LINE_AA)
        self.paint(x0 - 3, y0 - 3, m, col, a)
    def poly(self, P, col, a=1.0, th=3, closed=False, fill=False, rec=True):
        P = np.asarray(P, np.float32)
        if a <= .004 or len(P) < 2: return
        if rec and not fill: self.rec(k='l', p=np.round(P).astype(int).tolist(), a=round(a, 3))
        if self.im is None: return
        q = th + 4; o = np.floor(P.min(0)) - q; s = np.ceil(P.max(0) - o) + q; s = np.minimum(s, 4000)
        m = np.zeros((int(s[1]), int(s[0])), np.uint8); Q = np.round((P - o) * 16).astype(np.int32)
        if fill: cv2.fillPoly(m, [Q], 255, cv2.LINE_AA, 4)
        else: cv2.polylines(m, [Q], closed, 255, th, cv2.LINE_AA, 4)
        self.paint(o[0], o[1], m, col, a)
    def line(self, p0, p1, col, a=1.0, th=2, rec=True): self.poly([p0, p1], col, a, th, rec=rec)
    def arc(self, cx, cy, R, a0, a1, col, a=1.0, th=10):
        """角度：0 = 12 点方向，顺时针"""
        if abs(a1 - a0) < .1 or a <= .004 or self.im is None: return
        n = max(3, int(abs(a1 - a0) / 2)); A = np.radians(np.linspace(a0, a1, n) - 90)
        self.poly(np.stack([cx + R * np.cos(A), cy + R * np.sin(A)], 1), col, a, th, rec=False)
    def dot(self, x, y, r, col, a=1.0):
        if self.im is None or a <= .004: return
        n = int(r) + 3; m = np.zeros((2 * n, 2 * n), np.uint8); cv2.circle(m, (int((n + x % 1) * 16), int((n + y % 1) * 16)), int(r * 16), 255, -1, cv2.LINE_AA, 4)
        self.paint(x // 1 - n, y // 1 - n, m, col, a)
    def arrow(self, x0, y0, x1, y1, col, a=1.0, th=4, k=1.0, hd=16):
        x1, y1 = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; L = math.hypot(x1 - x0, y1 - y0)
        if L < 6: return
        u, v = (x1 - x0) / L, (y1 - y0) / L
        self.line((x0, y0), (x1 - u * hd * .8, y1 - v * hd * .8), col, a, th)
        self.poly([(x1, y1), (x1 - u * hd * 1.5 - v * hd * .8, y1 - v * hd * 1.5 + u * hd * .8), (x1 - u * hd * 1.5 + v * hd * .8, y1 - v * hd * 1.5 - u * hd * .8)], col, a, fill=True)
    def dim(self, k, y0=0, y1=None):
        if self.im is None or k <= .003: return
        q = self.im[y0:y1]; cv2.addWeighted(q, 1 - k, np.full_like(q, BG), k, 0, q)
    def grad(self, x0, y0, x1, y1, a0, a1, vert=True):
        """渐变压暗：a0 → a1"""
        if self.im is None: return
        q = self.im[y0:y1, x0:x1]; n = (y1 - y0) if vert else (x1 - x0)
        g = np.linspace(a0, a1, n, dtype=np.float32); g = g * g * (3 - 2 * g) if max(a0, a1) <= 1 else g
        g = g[:, None, None] if vert else g[None, :, None]
        q[:] = (q * (1 - g) + BG.astype(np.float32) * g).astype(np.uint8)
    def image(self, im, x, y, a=1.0, r=0, rec=True):
        """im: HxWx3 uint8；左上角 x,y"""
        h, w = im.shape[:2]
        if rec: self.rec(k='i', b=[round(x), round(y), round(x + w), round(y + h)], a=round(a, 3))
        if self.im is None: return
        m = np.full((h, w), 255, np.uint8)
        if r:
            m[:] = 0; m[r:h - r] = 255; m[:, r:w - r] = 255
            for c in ((r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)): cv2.circle(m, c, r, 255, -1, cv2.LINE_AA)
        self.paint(x, y, m, im, a)

# ---------------------------------------------------------------- 影像
CLIPS = json.load(open('work/clips.json')) if os.path.exists('work/clips.json') else {}
@functools.lru_cache(None)
def key_of(ref):
    if ref.startswith('sot:'): return dict(key=f"sot_{ref[4:]}_{'h' if HZ else 'v'}", w=1920 if HZ else 1080, h=1080 if HZ else 1470, dur=999)      # 专访原声画面（sot_pic.py 已按版排好）
    if ref in CLIPS: return CLIPS[ref]
    k = re.sub(r'\W', '_', ref)
    for v in CLIPS.values():
        if v['key'] == k: return v
@functools.lru_cache(40)
def still(name):
    if '/' in name: d, name = name.split('/'); q = f'../{d}/assets/media/{name}.jpg'; return cv2.cvtColor(cv2.imread(q if os.path.exists(q) else q.replace('/media/', '/archive/')), cv2.COLOR_BGR2RGB)     # 往期已入库的照片
    for d in ('assets/media', 'assets/img'):
        for e in ('.jpg', '.png', '.jpeg'):
            if os.path.exists(f'{d}/{name}{e}'): return cv2.cvtColor(cv2.imread(f'{d}/{name}{e}'), cv2.COLOR_BGR2RGB)
    raise FileNotFoundError(name)
BORDER = json.load(open('work/borders.json')) if os.path.exists('work/borders.json') else {}

def crop_rect(w, h, ar, x=.5, y=.5, z=1.0):
    cw, ch = (w, w / ar) if w / h < ar else (h * ar, h)
    cw, ch = cw / z, ch / z
    return (w - cw) * x, (h - ch) * y, cw, ch

class Shot:
    """一个镜头：顺序读帧；o: x,y 取景焦点(0–1)，vx/vy、hx/hy 分版焦点；z 放大；sp 速度；o0 起点秒；bw 黑白；d 压暗；bl 虚化；g 提亮；fl 镜像"""
    def __init__(self, t0, t1, ref, o):
        self.t0, self.t1, self.ref, self.o = t0, t1, ref, o; self.p = None; self.n = -1; self.last = None
        p = 'h' if HZ else 'v'; self.fx, self.fy = o.get(p + 'x', o.get('x', .5)), o.get(p + 'y', o.get('y', .5)); self.z = o.get(p + 'z', o.get('z', 1.0))
        self.img = ref[2:] if ref.startswith('i:') else None
        if not self.img:
            c = key_of(ref); self.c = c
            b = BORDER.get(c['key'], [0, 0, 0, 0]); self.bx = b
            need = t1 - t0 + .5; self.o0 = o.get('o0', 0.0); av = c['dur'] - self.o0 - .05
            self.sp = 1.0 if 'sync' in o else o.get('sp', 1.0) if need * o.get('sp', 1.0) <= av else max(av / need, .3)
    def post(self, f):
        o = self.o
        if o.get('bl'): s = cv2.resize(f, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 1.6 * o['bl']); f = cv2.resize(s, (W, PIC_H), interpolation=cv2.INTER_CUBIC)
        if o.get('g'): f = cv2.convertScaleAbs(f, alpha=o['g'])
        return f
    def open(self, n):
        c = self.c; b = self.bx; w, h = c['w'] - b[0] - b[2], c['h'] - b[1] - b[3]
        x, y, cw, ch = crop_rect(w, h, W / PIC_H, self.fx, self.fy, self.z)
        up = W / cw; sh = '' if self.o.get('bl') else f',unsharp=5:5:{.55 if up > 1.6 else .3}:3:3:0'
        vf = f"setpts=(PTS-STARTPTS)/{self.sp:.4f},fps=30,crop={int(cw)//2*2}:{int(ch)//2*2}:{int(b[0]+x)}:{int(b[1]+y)},scale={W}:{PIC_H}:flags=lanczos" + sh
        if self.o.get('fl'): vf += ',hflip'
        if self.o.get('bw'): vf += ",hue=s=0,eq=contrast=1.06,colorchannelmixer=rr=1.02:bb=.95"
        ss = self.o0 + n / FPS * self.sp
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{ss:.3f}', '-i', f"work_clips/{c['key']}.mp4", '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=W * PIC_H * 3); self.n = n - 1
    def frame(self, i):
        n = max(0, i - int(round((self.o['sync'] if 'sync' in self.o else self.t0 - .2) * FPS)))
        if self.img: return self.photo(i / FPS)
        if self.ref.startswith('sot:'): n = min(n, int(SEG['sot_' + self.ref[4:]]['len'] * FPS) - 2)     # 跳着取帧时不越过片尾
        if self.p is None or n < self.n or n > self.n + 45: self.close(); self.open(n)
        while self.n < n:
            b = self.p.stdout.read(W * PIC_H * 3); self.n += 1
            if len(b) == W * PIC_H * 3: self.last = np.frombuffer(b, np.uint8).reshape(PIC_H, W, 3)
        if self.last is None: return np.full((PIC_H, W, 3), BG, np.uint8)
        return self.post(self.last)
    def photo(self, t):
        im = still(self.img); h, w = im.shape[:2]; o = self.o; u = eio((t - self.t0) / max(self.t1 - self.t0, 3)) * .6 + .4 * cl((t - self.t0) / (self.t1 - self.t0))
        z0, z1 = o.get('zz', (1.0, 1.08)); z = (z0 + (z1 - z0) * u) * self.z
        x, y, cw, ch = crop_rect(w, h, W / PIC_H, self.fx, self.fy, z); k = W / cw
        M = np.float32([[k, 0, -x * k], [0, k, -y * k]])
        f = cv2.warpAffine(im, M, (W, PIC_H), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_CUBIC)
        if k < .7: f = cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .45 / k), M, (W, PIC_H), flags=cv2.INTER_LINEAR)
        if o.get('bw'): g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); f = np.dstack([g, g, (g * .95).astype(np.uint8)])
        return self.post(f)
    def close(self):
        if self.p: self.p.stdout.close(); self.p.kill(); self.p.wait(); self.p = None
        self.last = None
