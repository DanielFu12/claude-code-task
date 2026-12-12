"""《看懂身边的生意》视觉常量：画幅、色彩语义、字体、缓动、五种动效。

色值与规则见系列 CLAUDE.md 第五节；品牌金不在这里——品牌元素一律从 brand/brand.py 读取。
"""
import os, re, sys, math, urllib.request
from functools import lru_cache
import numpy as np
from PIL import ImageFont

W, H, FPS = 1920, 1080, 30
KIT = os.path.dirname(os.path.abspath(__file__))
SERIES = os.path.dirname(KIT)
REPO = os.path.dirname(SERIES)
BRAND_DIR = os.path.join(REPO, 'brand')
if BRAND_DIR not in sys.path:
    sys.path.insert(0, BRAND_DIR)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


# ---------------------------------------------------------------- 色彩语义（锁死）
YELLOW = hexc('#FFD400')   # 强调 / 价格 / 章名牌 / 子节拍
GREEN = hexc('#4CC97A')    # 主体 / 正向
RED = hexc('#F2554C')      # 下跌 / 警告 / 红线
PGOLD = hexc('#E9C46A')    # 价格牌金（信息图专用，与品牌金无关）
WHITE = hexc('#FFFFFF')    # 正文
GREY = hexc('#9AA0A6')     # 次级信息 / 未完成刻度
DARK = hexc('#0E0E10')     # 面板黑
CREAM = hexc('#F1EADB')    # 示意物填色
BLACK = hexc('#000000')
SEM = dict(yellow=YELLOW, green=GREEN, red=RED, gold=PGOLD, white=WHITE, grey=GREY, dark=DARK, cream=CREAM)

# 版式保留区（1080p）
HUD_ZONE = (1580, 0, 1920, 120)          # 右上品牌角标，任何元素不得进入
TAG_ZONE = (40, 24, 1000, 120)           # 左上章节牌
SUB_Y = 1000                             # 字幕中线
SUB_ZONE = (0, 950, 1920, 1060)          # 字幕带，信息图不得进入
SAFE = (60, 140, 1860, 930)              # 信息图可用区

# ---------------------------------------------------------------- 字体
FONT_DIR = os.path.join(KIT, 'fonts')
FONTS = {  # 名称: (Google Fonts 家族, 字重)
    'sans_m': ('Noto+Sans+SC', 500), 'sans_b': ('Noto+Sans+SC', 700), 'sans_k': ('Noto+Sans+SC', 900),
    'serif_b': ('Noto+Serif+SC', 700), 'serif_m': ('Noto+Serif+SC', 500), 'corm': ('Cormorant+Garamond', 500),
    'corm_i': ('Cormorant+Garamond', '1,500'),
}


def font_path(name):
    os.makedirs(FONT_DIR, exist_ok=True)
    p = os.path.join(FONT_DIR, name + '.ttf')
    if not os.path.exists(p):
        fam, w = FONTS[name]
        spec = f'ital,wght@{w}' if isinstance(w, str) else f'wght@{w}'
        css = urllib.request.urlopen(urllib.request.Request(
            f'https://fonts.googleapis.com/css2?family={fam}:{spec}', headers={'User-Agent': 'curl'}), timeout=60).read().decode()
        urllib.request.urlretrieve(re.search(r'https://[^)]+\.ttf', css).group(0), p)
    return p


@lru_cache(128)
def font(name, size):
    return ImageFont.truetype(font_path(name), int(size))


# ---------------------------------------------------------------- 缓动与五种动效（统一 ease-out）
DUR = 0.45            # 单元素入场默认时长（0.3–0.6）
XFADE = 0.3           # 替换 / 退场淡出


def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def eo(x):
    """ease-out 三次方（全系列唯一入场缓动）"""
    x = cl(x); return 1 - (1 - x) ** 3


def prog(t, t0, dur=DUR):
    """t0 起 dur 秒内 0→1（ease-out）；t0 为 None 表示不出现"""
    if t0 is None: return 0.0
    return eo((t - t0) / max(dur, 1e-6))


def fade_in(t, t0, dur=DUR):          # ① 淡入
    return prog(t, t0, dur)


def fade_out(t, t1, dur=XFADE):       # 淡出（退场用，同为 ease-out）
    if t1 is None: return 1.0
    return 1 - eo((t - t1) / dur)


def life(t, t0, t1=None, din=DUR, dout=XFADE):
    """出现于 t0、在 t1 开始淡出的可见度"""
    return prog(t, t0, din) * fade_out(t, t1, dout)


def fill(t, t0, dur):                 # ② 逐格填充 / 排空（返回 0..1 进度）
    return prog(t, t0, dur)


def slide(t, keys):                   # ③ 滑杆移动：keys=[(时刻, 值), ...]，相邻关键帧间 ease-out
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1: return v0 + (v1 - v0) * eo((t - t0) / max(t1 - t0, 1e-6))
    return keys[-1][1]


def arc(t, t0, dur=0.8):              # ④ 弧线生长（返回 0..1 长度比例）
    return prog(t, t0, dur)


def roll(t, t0, v0, v1, dur=1.2):     # ⑤ 数字滚动跳变
    return v0 + (v1 - v0) * prog(t, t0, dur)


def fmt_num(v, dec=0, sep=True):
    s = f'{v:,.{dec}f}' if sep else f'{v:.{dec}f}'
    return s
