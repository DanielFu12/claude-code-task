"""《致敬 · 沃伦·巴菲特》逐帧渲染（横版 1920×1080 / 竖版 1080×1920，30fps，约 103 秒）。

画面是怎么来的（从下到上叠图层）：
  1. 背景：当前照片放大、强模糊、压暗，铺满全屏（像展厅里的环境光）
  2. 照片：调色后的照片像一张相片挂在画面中央，缓慢推近（Ken Burns）
  3. 文字：左上角章节名、底部中英文字幕（逐行淡入、轻微上浮）
  4. 全局：金色微尘、胶片颗粒、暗角，最后是右上角「巴芒价值」品牌角标
切点都在音乐小节线上（见 timeline.py）。转场分两层：背景在切点前后 1 秒交叉溶解；
照片和文字先淡出、再淡入，前后两张照片不会叠在一起（避免“双重曝光”的脏画面）。

用法：python3 src/video.py chunk <起始帧> <结束帧> <输出.mp4>
      python3 src/video.py still <秒数> <输出.png>       # 单帧预览
      在命令前加 ORIENT=v 渲染竖版（默认 ORIENT=h 横版），例如：ORIENT=v python3 src/video.py still 20 v.png
"""
import sys, os, math, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, '..', 'brand'))
from timeline import BAR, DURATION, FPS, END_BAR, bar_t
from brand import Hud, load_logo, GOLD_STOPS, SUB_GOLD

ORIENT = os.environ.get('ORIENT', 'h')          # h：横版；v：竖版（手机全屏）
VERT = ORIENT == 'v'
W, H = (1080, 1920) if VERT else (1920, 1080)
CX = W // 2                                      # 画面水平中心
# 版式参数：横版和竖版各一套
LAY = dict(
    box=(1000, 940, CX, 780) if VERT else (1240, 690, 960, 468),   # 照片框：最大宽、最大高、中心 x、中心 y
    cap_size=44 if VERT else 40, cap_gap=66 if VERT else 58,       # 中文字幕字号、行距
    en_size=26 if VERT else 28, en_wrap=960 if VERT else 1800,     # 英文原文字号、最大行宽（超出自动换行）
    label_dy=104 if VERT else 0,                                   # 章节名下移（竖版避开顶部状态栏）
)
cv2.setNumThreads(1)                     # 4 个进程并行渲染，每个进程单线程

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
    blend(frame, x0, y0, m, col, alpha)
    return w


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


# ------------------------------------------------------------------ 照片：读取与调色
PHOTOS = {p['id']: p for p in json.load(open(os.path.join(HERE, 'photos.json')))['photos']}


def load_photo(pid):
    p = PHOTOS[pid]
    img = cv2.imread(os.path.join(ROOT, 'photos', pid + '.jpg'))[:, :, ::-1].astype(np.float32) / 255
    if p.get('trim_dark'):                              # 去掉左右的纯黑边
        cols = np.where(img.mean((0, 2)) > 0.06)[0]; rows = np.where(img.mean((1, 2)) > 0.06)[0]
        img = img[rows[0]:rows[-1] + 1, cols[0] + 2:cols[-1] - 1]
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    lo, hi = np.percentile(lum, 0.8), np.percentile(lum, 99.6)
    if p.get('bw'):
        # 黑白照片：拉开色阶，统一成略暖的“银盐”色调；片尾肖像用纯中性黑白
        L = np.clip((lum - lo) / (hi - lo), 0, 1)
        L = 0.02 + 0.95 * L ** 1.04
        tint = np.array([1, 1, 1], np.float32) if p.get('neutral') else np.array([1.0, 0.965, 0.905], np.float32)
        out = L[..., None] * tint
    else:
        # 彩色照片：拉开色阶，饱和度降到 74%，整体略暖，轻微 S 曲线
        out = np.clip((img - lo) / (hi - lo), 0, 1)
        g = out @ np.array([0.299, 0.587, 0.114], np.float32)
        out = g[..., None] + (out - g[..., None]) * 0.74
        out *= np.array([1.025, 1.0, 0.95], np.float32)
        out = np.clip(out, 0, 1)
        out = out + 0.22 * (out * out * (3 - 2 * out) - out)
    return np.clip(out, 0, 1).astype(np.float32)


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

    def __init__(self, pid, box_w=None, box_h=None, cx=None, cy=None):
        bw, bh, bx, by = LAY['box']
        box_w, box_h = box_w or bw, box_h or bh
        cx, cy = cx or bx, cy or by
        img = load_photo(pid)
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


# ------------------------------------------------------------------ 分镜表
# 每个镜头占一个或几个小节。lines: 中文字幕（最多两行）；en: 英文原文（引语出处已核实，见 README）
EARLY = ('01', '少年立志', '', 'EARLY YEARS')
FRIENDS = ('05', '一生挚友', '', 'FRIENDS FOR LIFE')
WISDOM = ('06', '投资智慧', '', 'THE WISDOM')
COMPOUND = ('07', '复利传奇', '', 'THE POWER OF COMPOUNDING')
SHOTS = [
    dict(kind='title', bars=(1, 2)),
    dict(kind='photo', bars=(3, 4), photos=['baby'], label=EARLY,
         lines=['1930年8月30日，', '他出生于美国内布拉斯加州奥马哈。']),
    dict(kind='photo', bars=(5, 6), photos=['boy'], label=EARLY,
         lines=['1942年，11岁的他', '买下了人生第一只股票。'],
         en='“The year was 1942, I was eleven…” — 2018 letter'),
    dict(kind='photo', bars=(7, 8), photos=['young'],
         label=('02', '师从格雷厄姆', '1950', 'A STUDENT OF BEN GRAHAM'),
         lines=['1950年，他进入哥伦比亚大学，', '师从“价值投资之父”本杰明·格雷厄姆。']),
    dict(kind='photo', bars=(9, 10), photos=['home1956'],
         label=('03', '创立事业', '1956', 'THE PARTNERSHIP'),
         lines=['1956年，他回到家乡奥马哈，', '创立了自己的投资合伙企业。']),
    dict(kind='photo', bars=(11, 12), photos=['duo_young'],
         label=('04', '相遇芒格', '1959', 'MEETING CHARLIE'),
         lines=['1959年，他遇见了查理·芒格。', '一段长达64年的友谊，由此开始。']),
    dict(kind='photo', bars=(13, 14), photos=['duo1989'], label=FRIENDS,
         lines=['芒格改变了他的投资方式：', '以合理的价格，买下伟大的企业。'],
         en='“Buy wonderful businesses at fair prices.” — Charlie’s blueprint, 2014 letter'),
    dict(kind='photo', bars=(15, 16), photos=['duo2016'], label=FRIENDS,
         lines=['巴菲特说，芒格是今日伯克希尔的“建筑师”，', '而他自己，只是“总承包商”。'],
         en='“Charlie was the ‘architect’ of the present Berkshire.” — 2023 letter'),
    dict(kind='photo', bars=(17, 18), photos=['duo_meeting'], label=WISDOM,
         lines=['“在别人贪婪时恐惧，', '在别人恐惧时贪婪。”'],
         en='“Be fearful when others are greedy, and greedy only when others are fearful.” — 1986 letter'),
    dict(kind='photo', bars=(19, 20), photos=['duo_coke'], label=WISDOM,
         lines=['“我们最喜欢的持有期，', '是永远。”'],
         en='“Our favorite holding period is forever.” — 1988 letter'),
    dict(kind='photo', bars=(21, 22), photos=['office1966'], label=COMPOUND,
         lines=['1965年，他接手一家深陷困境的纺织厂——', '伯克希尔·哈撒韦。']),
    dict(kind='data', bars=(23, 24), photos=['duo_cart'], label=COMPOUND),
    dict(kind='photo', bars=(25, 26), photos=['duo_chairs'], label=COMPOUND,
         lines=['他承诺，把99%以上的财富', '捐给慈善事业。'],
         en='“More than 99% of my wealth will go to philanthropy.” — The Giving Pledge, 2010'),
    dict(kind='photo', bars=(27, 28), photos=['duo_late'],
         label=('08', '永恒致敬', '', 'IN MEMORIAM'),
         lines=['2023年，芒格先行一步，享年99岁。', '如今，两位老友终于重逢。']),
    dict(kind='portrait', bars=(29, END_BAR - 1), photos=['portrait']),
    dict(kind='end', bars=(END_BAR, END_BAR)),
]
END_T = bar_t(END_BAR)                    # 品牌片尾开始的时刻
XF = 1.2                                  # 背景交叉溶解时长（秒），以小节线为中心
for s in SHOTS:
    s['t0'] = bar_t(s['bars'][0]); s['t1'] = min(bar_t(s['bars'][1] + 1), DURATION)


def weight(s, t):
    """镜头 s 在时刻 t 的不透明度（交叉溶解）"""
    a = 1.0
    if s['t0'] > 0: a *= smooth((t - (s['t0'] - XF / 2)) / XF)
    if s['t1'] < DURATION: a *= 1 - smooth((t - (s['t1'] - XF / 2)) / XF)
    return a


# ------------------------------------------------------------------ 各类镜头的绘制
_prints = {}


def get_print(pid, **kw):
    k = (pid, tuple(sorted(kw.items())))
    if k not in _prints: _prints[k] = Print(pid, **kw)
    return _prints[k]


def draw_label(f, label, a):
    """左上角章节名：序号 | 中文名 年份 / 英文名"""
    num, zh, year, en = label
    dy = LAY['label_dy']
    x = 64 if VERT else 84
    w = draw_text(f, num, x, 88 + dy, 'corm_semi', 40, GOLD, a * 0.95, 'l')
    lx = x + w + 16
    f[54 + dy:96 + dy, lx:lx + 1] = f[54 + dy:96 + dy, lx:lx + 1] * (1 - 0.5 * a) + GOLD * 0.5 * a
    w2 = draw_text(f, zh, lx + 18, 80 + dy, 'serif_semi', 25, IVORY, a * 0.92, 'l', track=0.08)
    if year:
        draw_text(f, year, lx + 18 + w2 + 12, 80 + dy, 'corm_semi', 25, GOLD, a * 0.9, 'l', track=0.05)
    draw_text(f, en, lx + 19, 104 + dy, 'corm', 15, GREY, a * 0.85, 'l', track=0.32)


def wrap_words(text, name, size, width):
    """英文按单词换行，保证每行不超过 width 像素"""
    out, cur = [], ''
    for wd in text.split(' '):
        trial = (cur + ' ' + wd).strip()
        if cur and font(name, size).getlength(trial) > width:
            out.append(cur); cur = wd
        else:
            cur = trial
    return out + [cur]


def draw_captions(f, s, lt, a, y0):
    """底部字幕：中文逐行淡入并轻微上浮，下面是英文原文（引语出处）"""
    lines = s.get('lines', [])
    tins = s.get('line_t', [0.55, 0.85])
    gap = LAY['cap_gap']
    for i, ln in enumerate(lines):
        ti = tins[i] if i < len(tins) else 0.85
        draw_text(f, ln, CX, y0 + i * gap, 'serif_semi', LAY['cap_size'], IVORY, a * fade(lt, ti, 0.6), 'c',
                  track=0.06, rise=10 * (1 - ease_out((lt - ti) / 0.8)))
    if s.get('en'):
        es = LAY['en_size']
        ye = y0 + (len(lines) - 1) * gap + (60 if VERT else 50)
        for j, ln in enumerate(wrap_words(s['en'], 'corm_it', es, LAY['en_wrap'])):
            draw_text(f, ln, CX, ye + j * es * 1.3, 'corm_it', es, EN_COL, a * fade(lt, 1.4, 0.7), 'c', track=0.01)


def progress(s, t):
    """镜头内进度 0..1（含前后溶解），用来驱动缓慢推近"""
    return clamp01((t - (s['t0'] - XF / 2)) / (s['t1'] - s['t0'] + XF))


# 每类镜头拆成两层：bg（背景，镜头之间交叉溶解）和 fg（照片+文字，先淡出再淡入，不重叠，避免叠影）
def black_bg(f, s, t):
    f[:] = 0.010


def photo_bg(f, s, t):
    p = progress(s, t); pids = s['photos']
    if len(pids) == 1:
        f[:] = get_print(pids[0]).bg * (1.0 + 0.04 * p)
    else:
        u = smooth((t - s['t0'] - s['swap'] + 0.35) / 0.7)
        f[:] = get_print(pids[0]).bg * (1 - u) + get_print(pids[1]).bg * u


def photo_fg(f, s, t, a):
    lt = t - s['t0']; p = progress(s, t); pids = s['photos']
    kw = dict(k=1.0 + 0.035 * p, dx=-6 + 12 * p)
    if len(pids) == 1:
        get_print(pids[0]).draw(f, alpha=a, **kw)
    else:                                                    # 一个镜头里两张照片（婴儿 → 少年），同尺寸叠化
        u = smooth((lt - s['swap'] + 0.35) / 0.7)
        if u < 0.999: get_print(pids[0]).draw(f, alpha=a, **kw)
        get_print(pids[1]).draw(f, alpha=a * u, **kw)
    pr = get_print(pids[-1])
    y0 = pr.cy + pr.dh / 2 + 100 if VERT else 908               # 竖版：字幕紧跟在照片下方
    draw_captions(f, s, lt, a, y0)


def title_fg(f, s, t, a):
    dy = 370 if VERT else 0
    draw_text(f, '致　敬', CX, 392 + dy, 'serif_reg', 30, GOLD, a * fade(t, 0.3, 1.2) * 0.95, 'c', track=0.5,
              rise=6 * (1 - ease_out(t / 1.6)))
    draw_text(f, '沃伦·巴菲特', CX, 512 + dy, 'serif_semi', 96 if VERT else 108, IVORY, a * fade(t, 0.6, 1.4), 'c',
              track=0.08, glow=0.18, rise=8 * (1 - ease_out((t - 0.6) / 1.8)))
    a3 = a * fade(t, 1.1, 1.1)
    draw_text(f, 'WARREN EDWARD BUFFETT', CX, 592 + dy, 'corm', 23 if VERT else 25, GREY, a3, 'c', track=0.5)
    w = 240 * ease_out((t - 1.2) / 1.4)
    hline(f, CX - w / 2, CX + w / 2, 636 + dy, GOLD, 0.6 * a3)
    draw_text(f, '1930 — 2026', CX, 700 + dy, 'corm_semi', 40, GOLD, a * fade(t, 1.5, 1.1), 'c', track=0.18)
    draw_text(f, '美国时间 2026 年 12 月 1 日辞世，享年 96 岁', CX, 772 + dy, 'serif_reg', 26, GREY,
              a * fade(t, 2.5, 1.2) * 0.95, 'c', track=0.08)


_data = {}
_yy, _xx = np.mgrid[:H, :W].astype(np.float32)
_dc = (540, 900, 520, 520) if VERT else (960, 600, 720, 360)       # 压暗区域：中心 x、y 与半径
DATA_SHADE = (1 - 0.5 * np.exp(-((_xx - _dc[0]) / _dc[2]) ** 2 - ((_yy - _dc[1]) / _dc[3]) ** 2))[..., None].astype(np.float32)
del _yy, _xx


def data_bg(f, s, t):
    """数据页：整幅照片铺满、轻微模糊压暗，缓慢推近"""
    if 'img' not in _data:
        img = load_photo(s['photos'][0]); h, w = img.shape[:2]
        sc = max(W / w, H / h) * 1.06
        im = cv2.resize(img, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
        im = cv2.GaussianBlur(im, (0, 0), 2.5)
        g = im.mean(2, keepdims=True)
        _data['img'] = ((g + (im - g) * 0.55) * 0.27).astype(np.float32)
    im = _data['img']; ih, iw = im.shape[:2]
    k = 1.0 + 0.05 * progress(s, t)
    M = np.float32([[k, 0, W / 2 - iw * k / 2], [0, k, H / 2 - ih * k / 2]])
    f[:] = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f *= DATA_SHADE                                          # 数字后面再压暗一些，保证可读


def data_fg(f, s, t, a):
    lt = t - s['t0']
    Y = dict(yr=600, lab=660, num=900, line=1010, k=1082, v=1152, src=1250) if VERT else \
        dict(yr=262, lab=318, num=560, line=676, k=738, v=808, src=890)
    draw_text(f, '1965 — 2025', CX, Y['yr'], 'corm_semi', 34, GOLD, a * fade(lt, 0.0, 0.5), 'c', track=0.22)
    draw_text(f, '伯克希尔每股市值 · 年复合增长率', CX, Y['lab'], 'serif_reg', 30, IVORY, a * fade(lt, 0.15, 0.5), 'c',
              track=0.12)
    u = ease_out((lt - 0.1) / 1.3)                            # 数字从 0 滚动到 19.7
    draw_text(f, '%.1f%%' % (19.7 * u), CX, Y['num'], 'corm_semi', 220 if VERT else 240, gold_ramp(420),
              a * fade(lt, 0.0, 0.4), 'c', glow=0.12)
    w = (300 if VERT else 330) * ease_out((lt - 0.9) / 0.9)
    hline(f, CX - w, CX + w, Y['line'], GOLD, 0.5 * a)
    cols = (290, 790) if VERT else (690, 1230)
    for cx, k, v, c, t_in in [(cols[0], '同期标普500', '10.5%', IVORY, 1.2), (cols[1], '伯克希尔累计涨幅', '6,099,294%', GOLD_HI, 1.5)]:
        aa = a * fade(lt, t_in, 0.5)
        draw_text(f, k, cx, Y['k'], 'serif_reg', 26, GREY, aa, 'c', track=0.1)
        draw_text(f, v, cx, Y['v'], 'corm_semi', 54 if VERT else 58, c, aa, 'c', track=0.02)
    src = ['数据来源：伯克希尔·哈撒韦 2025 年致股东信', '（1964—2025，标普500含股息）'] if VERT else \
          ['数据来源：伯克希尔·哈撒韦 2025 年致股东信（1964—2025，标普500含股息）']
    for j, ln in enumerate(src):
        draw_text(f, ln, CX, Y['src'] + j * 32, 'sans_light', 19 if VERT else 18, GREY, a * fade(lt, 2.0, 0.6) * 0.75,
                  'c', track=0.04)


_portrait = {}


def portrait_fg(f, s, t, a):
    lt = t - s['t0']
    if 'img' not in _portrait:
        img = load_photo('portrait')
        S = 1120
        img = resize_hq(img, S, S)
        # 羽化边缘，让肖像从黑暗中浮现：横版羽化左侧和底部，竖版羽化底部（文字在下方）
        xs = np.linspace(0, 1, S)[None, :]; ys = np.linspace(0, 1, S)[:, None]
        if VERT:
            m = np.clip((1 - ys) / 0.32, 0, 1) ** 1.5 * np.clip(ys / 0.06, 0, 1) * \
                np.clip(xs / 0.05, 0, 1) * np.clip((1 - xs) / 0.05, 0, 1)
        else:
            m = np.clip(xs / 0.36, 0, 1) ** 1.6 * np.clip((1 - ys) / 0.16, 0, 1) ** 1.2
        _portrait['img'], _portrait['m'] = img, m.astype(np.float32)
    img, m = _portrait['img'], _portrait['m']
    p = progress(s, t)
    k = 1.0 + 0.045 * p
    S = img.shape[0]
    cx, cy = (CX + 40 - 10 * p, 600) if VERT else (1452 - 14 * p, 540)
    M = np.float32([[k, 0, cx - S * k / 2], [0, k, cy - S * k / 2]])
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * a
    f[:] = f * (1 - al) + im * al
    f *= 1 - (1 - HUD_SHADE) * a                                # 右上角压暗一点，保证品牌角标清晰
    x = CX if VERT else 500
    Y = dict(name=1222, en=1274, date=1338, line=1374, zj=1432, q=1532, qe=1626, src=1708) if VERT else \
        dict(name=352, en=410, date=476, line=518, zj=576, q=694, qe=790, src=876)
    draw_text(f, '沃伦·巴菲特', x, Y['name'], 'serif_semi', 80 if VERT else 84, IVORY, a * fade(lt, 0.5, 1.0), 'c',
              track=0.08, glow=0.12)
    draw_text(f, 'WARREN EDWARD BUFFETT', x, Y['en'], 'corm', 22, GREY, a * fade(lt, 0.85, 0.9), 'c', track=0.42)
    draw_text(f, '1930.08.30 — 2026.12.01', x, Y['date'], 'corm_semi', 36, GOLD, a * fade(lt, 1.2, 0.9), 'c', track=0.06)
    hw = 90 * ease_out((lt - 1.4) / 1.1)
    hline(f, x - hw, x + hw, Y['line'], GOLD, 0.55 * a)
    draw_text(f, '致敬一代投资大师', x, Y['zj'], 'serif_reg', 32, IVORY, a * fade(lt, 1.7, 1.0), 'c', track=0.3)
    # 结语：巴菲特 2026 年感恩节寄语（伯克希尔 2026-11-16 新闻稿原文，写于辞世前两周）
    qa = a * fade(lt, 4.0, 1.2)
    for j, ln in enumerate(['“善意会产生复利，', '而且回报率比我和芒格买过的任何东西都要高。”']):
        draw_text(f, ln, x, Y['q'] + j * 46, 'serif_reg', 30, IVORY, qa * 0.94, 'c', track=0.05,
                  rise=6 * (1 - ease_out((lt - 4.0) / 1.4)))
    en = '“…it compounds, and at a better rate than anything Charlie and I ever bought.”'
    for j, ln in enumerate(wrap_words(en, 'corm_it', 25, 760)):
        draw_text(f, ln, x, Y['qe'] + j * 33, 'corm_it', 25, EN_COL, a * fade(lt, 4.6, 1.0), 'c')
    draw_text(f, '—— 巴菲特，2026 年感恩节寄语（写于辞世前两周）', x, Y['src'], 'sans_light', 18, GREY,
              a * fade(lt, 5.1, 1.0) * 0.8, 'c', track=0.06)


_yy, _xx = np.mgrid[:H, :W].astype(np.float32)
HUD_SHADE = (1 - 0.55 * np.exp(-(((_xx - (W - 180)) / 330) ** 2 + ((_yy - 50) / 150) ** 2)))[..., None].astype(np.float32)
del _yy, _xx

_end = {}
LOGO = 240 if VERT else 210                      # 片尾 logo 尺寸
END_Y = dict(logo=680, title=1050, sub=1104) if VERT else dict(logo=330, title=668, sub=718)


def end_fg(f, s, t, a):
    lt = t - s['t0']
    if 'logo' not in _end:
        rgb, la = load_logo(LOGO)
        pad = 60
        g = cv2.GaussianBlur(np.pad(la, pad), (0, 0), 24)
        _end.update(logo=(rgb, la), glow=g, pad=pad)
    rgb, la = _end['logo']                                  # la：logo 的透明度遮罩
    al = a * fade(lt, 0.0, 0.8)
    x0, y0 = CX - LOGO // 2, END_Y['logo']
    add_mask(f, x0 - _end['pad'], y0 - _end['pad'], _end['glow'], np.array([110, 175, 255], np.float32) / 255 * 0.28 * al)
    reg = f[y0:y0 + LOGO, x0:x0 + LOGO]
    aa = (la * al)[..., None]
    reg *= (1 - aa); reg += rgb * aa
    ramp = gold_ramp(int(84 * 1.75))
    tw = draw_text(f, '巴芒价值', CX, END_Y['title'], 'serif_black', 84, ramp, a * fade(lt, 0.3, 0.9), 'c', track=0.12,
                   glow=0.10)
    m, _ = text_mask('巴芒价值', 'serif_black', 84, 0.12)
    draw_text(f, 'BUFFETT · MUNGER', CX, END_Y['sub'], 'corm_semi', 24, np.array(SUB_GOLD, np.float32) / 255,
              a * fade(lt, 0.6, 0.9), 'c', width=m.shape[1] - 8)
    # 流光：一道亮带从左扫到右
    u = (lt - 1.4) / 1.4
    if 0 < u < 1:
        y0t, y1t = END_Y['title'] - 108, END_Y['sub'] + 12
        xs = np.arange(W)[None, :] + np.arange(y1t - y0t)[:, None] * 0.6
        pos = CX - 260 + u * 560
        band = np.exp(-((xs - pos) / 28) ** 2)[..., None]
        sub = f[y0t:y1t]
        lum = sub.mean(2, keepdims=True)
        sub += band * np.clip(lum - 0.05, 0, 1) * 0.9 * a


# ------------------------------------------------------------------ 全局：微尘、颗粒、暗角、角标
rng = np.random.default_rng(1930)
N_DUST = 60
DUST = dict(x=rng.uniform(0, W, N_DUST), y=rng.uniform(0, H, N_DUST), vy=rng.uniform(5, 15, N_DUST),
            amp=rng.uniform(6, 22, N_DUST), fq=rng.uniform(0.04, 0.14, N_DUST), ph=rng.uniform(0, 6.28, N_DUST),
            r=rng.uniform(1.0, 5.0, N_DUST), tw=rng.uniform(0.3, 1.2, N_DUST))
_sprites = {}


def sprite(r):
    k = round(r * 2) / 2
    if k not in _sprites:
        n = int(k * 4) * 2 + 1
        yy, xx = np.mgrid[:n, :n] - n // 2
        _sprites[k] = np.exp(-(xx ** 2 + yy ** 2) / (2 * k * k)).astype(np.float32)
    return _sprites[k]


DUST_COL = np.array([1.0, 0.84, 0.58], np.float32)


def draw_dust(f, t, strength):
    if strength <= 0: return
    D = DUST
    for i in range(N_DUST):
        x = (D['x'][i] + D['amp'][i] * math.sin(t * D['fq'][i] * 6.28 + D['ph'][i])) % W
        y = (D['y'][i] - D['vy'][i] * t) % H
        r = D['r'][i]
        b = (0.16 - 0.022 * r) * (0.65 + 0.35 * math.sin(t * D['tw'][i] + D['ph'][i])) * strength
        sp = sprite(r)
        add_mask(f, x - sp.shape[1] // 2, y - sp.shape[0] // 2, sp, DUST_COL * b)


yy, xx = np.mgrid[:H, :W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGNETTE = (1 - 0.42 * np.clip((_r - 0.42) / 0.58, 0, 1) ** 1.8)[..., None].astype(np.float32)
del yy, xx, _r
NOISE = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) * 2.2 for _ in range(6)]  # 颗粒略粗一点
HUD = Hud(frame_w=W)


def finish(f, t):
    """所有镜头叠完后的统一处理"""
    title_boost = 1.4 if t < 2 * BAR else 1.0
    draw_dust(f, t, 1.0 * title_boost * (1 - smooth((t - (END_T - 0.5)) / 1.0)))
    f *= VIGNETTE
    k = int(t * FPS)
    n = np.roll(NOISE[k % 6], (k * 37) % H, 0)
    lum = f.mean(2, keepdims=True)
    f += n[..., None] * (0.004 + 0.009 * np.sqrt(np.clip(lum, 0, 1)))     # 胶片颗粒：亮部略多
    hud_a = fade(t, 0.8, 0.8, END_T - 0.9, 0.8)
    HUD.draw(f, t, hud_a)
    np.clip(f, 0, 1, out=f)
    return f


LAYERS = {'title': (black_bg, title_fg), 'photo': (photo_bg, photo_fg), 'data': (data_bg, data_fg),
          'portrait': (black_bg, portrait_fg), 'end': (black_bg, end_fg)}


def fg_alpha(s, t):
    """照片和文字层：在切点前 0.6 秒开始淡出、切点后 0.6 秒内淡入，前后两张不会叠在一起"""
    a = 1.0
    if s['t0'] > 0: a *= smooth((t - (s['t0'] - 0.05)) / 0.6)
    if s['t1'] < DURATION: a *= 1 - smooth((t - (s['t1'] - 0.6)) / 0.62)
    return a


def label_alpha(i, t):
    """左上角章节名：同一章节的相邻镜头之间保持不动，换章节时淡出再淡入"""
    s = SHOTS[i]; lab = s.get('label')
    if not lab: return 0.0
    same_prev = i > 0 and SHOTS[i - 1].get('label') == lab
    same_next = i + 1 < len(SHOTS) and SHOTS[i + 1].get('label') == lab
    if (same_prev and t < s['t0']) or (same_next and t >= s['t1']): return 0.0
    a = 1.0
    if not same_prev: a *= fade(t, s['t0'] + 0.1, 0.6)
    if not same_next: a *= 1 - smooth((t - (s['t1'] - 0.6)) / 0.6)
    return a


def render(t):
    out = np.zeros((H, W, 3), np.float32)
    buf = np.empty_like(out)
    for s in SHOTS:                                         # 第 1 遍：背景交叉溶解
        w = weight(s, t)
        if w <= 0.001: continue
        LAYERS[s['kind']][0](buf, s, t)
        out += buf * w
    for i, s in enumerate(SHOTS):                           # 第 2 遍：照片与文字
        a = fg_alpha(s, t)
        if a > 0.002 and s['t0'] - 0.1 <= t <= s['t1'] + 0.1:
            LAYERS[s['kind']][1](out, s, t, a)
        la = label_alpha(i, t)
        if la > 0.002: draw_label(out, s['label'], la)
    out *= 1 - smooth((t - (DURATION - 1.0)) / 1.0)            # 最后 1 秒淡到全黑
    return finish(out, t)


def to8(f):
    return (f * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        t = float(sys.argv[2])
        Image.fromarray(to8(render(t))).save(sys.argv[3])
    elif mode == 'chunk':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        b = min(b, int(round(DURATION * FPS)))
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                               '-crf', '20', '-tune', 'film', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(to8(render(i / FPS)).tobytes())
            if (i - a) % 60 == 0: print(f'{out}: frame {i}/{b}', flush=True)
        ff.stdin.close(); ff.wait()
