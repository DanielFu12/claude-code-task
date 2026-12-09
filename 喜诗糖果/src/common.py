"""第四期（谷歌）分镜公用部分（移植自第三期 src/common.py）：数据、资源、通用构件（照片、原文卡、字幕、章节卡、背景）、开场、标题与片尾。
所有镜头的起止都挂在旁白句子（work/timeline.json）上，改稿后自动对齐。
"""
import sys, os, json, math, subprocess, datetime as dt
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *          # noqa
import shaders
from script import QUOTES, CHAPTERS, LINES, TEASE

WORK = sys.argv[1] if len(sys.argv) > 1 else 'work'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
MP = dict(hits=dict(logo=TL['logo']), dissolve=TL.get('dissolve', 1.5))   # 片尾 logo 重拍（由时间线给出，配乐对位到它）
FEATS = json.load(open(os.path.join(WORK, 'audio_feats.json')))
SEG = {s['id']: s for s in TL['segs']}
CH = TL['chapters']
TOTAL = TL['total']
NFRAMES = int(round(TOTAL * FPS))
BEATS = np.array(FEATS['beats'])
ENERGY = np.array(FEATS['energy'])


def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']


_SAY = {l[0]: (l[3] or l[2]) for l in LINES}; _SAY['tease'] = TEASE[1]
_TXT = {l[0]: l[2] for l in LINES}; _TXT['tease'] = TEASE[0]


def WT(i, sub):
    """句内某个词开始发声的时刻：有强制对齐数据（ct）时精确到字，否则按字数比例估算"""
    for src, exact in ((_SAY[i], True), (_TXT[i], False)):
        k = src.find(sub)
        if k < 0: continue
        if exact and SEG[i].get('ct'):
            for idx, tt in SEG[i]['ct']:
                if idx >= k: return S(i) + tt
        return S(i) + SEG[i]['dur'] * k / max(len(src), 1)
    raise KeyError(f'{sub} not in {i}')


def energy(t):
    k = int(t * FPS); return float(ENERGY[min(max(k, 0), len(ENERGY) - 1)])


def beat_pulse(t, decay=7.0):
    """最近一个节拍后的衰减脉冲 0..1"""
    i = np.searchsorted(BEATS, t) - 1
    if i < 0: return 0.0
    return math.exp(-(t - BEATS[i]) * decay)


# ------------------------------------------------------------------ 资源
_cache = {}
def asset(name):
    if name not in _cache:
        p = os.path.join(ROOT, 'assets', 'media', name + '.jpg')
        im = cv2.imread(p)
        im = np.zeros((10, 10, 3), np.float32) if im is None else im[..., ::-1].astype(np.float32) / 255
        _cache[name] = im
    return _cache[name]


CREDITS = json.load(open(os.path.join(ROOT, 'assets', 'media', 'credits.json')))

_sh = {}
def sh(name):
    if name not in _sh:
        _sh[name] = Shader(getattr(shaders, name))
    return _sh[name]


def logo(px):
    k = ('logo', px)
    if k not in _cache: _cache[k] = load_logo(px)
    return _cache[k]


# ------------------------------------------------------------------ 横版版块（原生 1920×1080）
# 镜头代码一律用竖版“设计坐标”（宽 1080）书写；横版时用 at() 把某一组元素（一块 vbox）缩放后放进屏幕上的 hbox，
# 每个镜头逐块设计摆位。影像画窗自动进左栏（media.full）；字幕、出处、章节卡、导航、要点卡、原文卡在屏幕坐标里单独排版。
from contextlib import contextmanager
I3 = (1.0, 0.0, 0.0)
LB = (80, 135, 930, 885)          # 横版左栏
RB = (990, 135, 1840, 885)        # 横版右栏
FB = (80, 135, 1840, 885)         # 横版整块内容区（出处 y≈922，字幕 y≈1003）
VWIN = (40, 262, 1040, 896)       # 竖版画窗（1000×562，cy=560）连同下方署名；横版放进左栏


def HV(v, h): return h if HZ else v


@contextmanager
def at(cv, vbox, hbox=None, s=None, ax=0.5, ay=0.5):
    """横版：设计坐标里的 vbox 按比例 s（默认适配且不放大）放进屏幕 hbox，ax/ay 为对齐（0 左/上，0.5 居中，1 右/下）；竖版不变"""
    if not HZ or hbox is None:
        yield; return
    old = cv.T
    vx0, vy0, vx1, vy1 = vbox; hx0, hy0, hx1, hy1 = hbox
    k = s if s is not None else min((hx1 - hx0) / (vx1 - vx0), (hy1 - hy0) / (vy1 - vy0), 1.0)
    tx = hx0 + ((hx1 - hx0) - k * (vx1 - vx0)) * ax - k * vx0
    ty = hy0 + ((hy1 - hy0) - k * (vy1 - vy0)) * ay - k * vy0
    cv.T = (k, tx, ty)
    try: yield
    finally: cv.T = old


LOWV = (40, 880, 1040, 1420)      # 竖版画窗下方的动画区


def place(cv, vbox, hbox=None, s=None, ax=0.5, ay=0.5):
    """横版：从这里起，本镜头的设计坐标 vbox 摆进屏幕 hbox（不嵌套，直到下一次 place / 镜头结束复位）；竖版不变"""
    if not HZ: return
    if hbox is None: cv.T = I3; return
    vx0, vy0, vx1, vy1 = vbox; hx0, hy0, hx1, hy1 = hbox
    k = s if s is not None else min((hx1 - hx0) / (vx1 - vx0), (hy1 - hy0) / (vy1 - vy0), 1.0)
    cv.T = (k, hx0 + ((hx1 - hx0) - k * (vx1 - vx0)) * ax - k * vx0, hy0 + ((hy1 - hy0) - k * (vy1 - vy0)) * ay - k * vy0)


def rd(tw, s, t_end, fin=0.5):
    """横版：揭晓文字最晚在 t_end（开始淡出）前读完——按 audit.py 的阅读时长（中文 0.9 + 0.11 秒/字，上限 3.2 秒）把出现时刻提前；竖版不变"""
    if not HZ: return tw
    n = sum(1 for ch in s if ch.strip())
    need = min(0.9 + 0.11 * n if any('\u4e00' <= ch <= '\u9fff' for ch in s) else 0.9 + 0.035 * n, 3.2)
    return min(tw, t_end - need - fin - 0.2)


@contextmanager
def screen(cv):
    old = cv.T; cv.T = I3
    try: yield
    finally: cv.T = old


def winbox(cv, hbox=LB):
    """画窗（影像）：竖版在上方，横版在左栏"""
    return at(cv, VWIN, hbox)


def lowbox(cv, y0=880, y1=1420, hbox=RB, s=None, ay=0.5):
    """画窗下方的动画 / 文字：竖版在 y0–y1，横版在右栏"""
    return at(cv, (40, y0, 1040, y1), hbox, s=s, ay=ay)


# ------------------------------------------------------------------ 通用构件
def fmt_yi(v_usd, dec=0):
    """美元 → “376亿” 格式"""
    y = v_usd / 1e8
    return f'{y:,.{dec}f}亿'


def tone(img, mode='sepia', k=1.0):
    g = img @ np.array([0.3, 0.59, 0.11], np.float32)
    if mode == 'bw': out = np.repeat(g[..., None], 3, 2)
    else: out = g[..., None] * np.array([1.08, 0.93, 0.74], np.float32)[None, None]
    out = np.clip((out - 0.04) * 1.1, 0, 1)
    return img * (1 - k) + out * k


def photo(cv, name, t, t0, t1, cx, cy, w, h, z0=1.05, z1=1.18, pan=(0, 0, 0, 0), mode='sepia', caption=None,
          a=1.0, fi=0.6, fo=0.6, frame=True, focus=None):
    """Ken Burns 历史照片：裁切到 w×h，缓慢推近；带细框、暗角与说明文字"""
    al = env(t, t0, t1, fi, fo) * a
    if al <= 0.004: return
    im = asset(name)
    ih, iw = im.shape[:2]
    p = eio((t - t0) / max(t1 - t0, 1e-3))
    z = lerp(z0, z1, p)
    # 以填满 w×h 为基准再放大 z
    s = max(w / iw, h / ih) * z
    cw, chh = w / s, h / s
    fx, fy = focus if focus else (0.5, 0.5)
    ox = fx * iw - cw / 2 + lerp(pan[0], pan[2], p) * iw
    oy = fy * ih - chh / 2 + lerp(pan[1], pan[3], p) * ih
    ox = cl(ox, 0, iw - cw); oy = cl(oy, 0, ih - chh)
    M = np.array([[s, 0, -ox * s], [0, s, -oy * s]], np.float32)
    crop = cv2.warpAffine(im, M, (int(w), int(h)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if mode: crop = tone(crop, mode)
    yy, xx = np.mgrid[0:int(h), 0:int(w)].astype(np.float32)
    v = 1 - 0.45 * (((xx - w / 2) / (w * 0.7)) ** 2 + ((yy - h / 2) / (h * 0.7)) ** 2)
    crop *= v[..., None].clip(0.3, 1)
    x0, y0 = cx - w / 2, cy - h / 2
    cv.over(crop, np.full((int(h), int(w)), al, np.float32), x0, y0)
    if frame:
        cv.rrect(x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1, 3, GOLD_D, al * 0.55, fill=False, th=2)
    if caption:
        cv.text(caption, cx, y0 + h + 30, 22, 'sans_light', col=GREY, a=al * 0.9)


def chip(cv, s, x, y, size=30, a=1.0, col=GOLD, fill=(0.08, 0.06, 0.05), fnt='sans_med', anchor='m'):
    if a <= 0.004: return
    tw, th = text_size(s, fnt, size)
    pad = size * 0.6
    if anchor == 'l': x = x + tw / 2 + pad
    elif anchor == 'r': x = x - tw / 2 - pad
    cv.rrect(x - tw / 2 - pad, y - size * 0.85, x + tw / 2 + pad, y + size * 0.85, size * 0.85, fill, a * 0.85)
    cv.rrect(x - tw / 2 - pad, y - size * 0.85, x + tw / 2 + pad, y + size * 0.85, size * 0.85, col, a * 0.6, fill=False, th=2)
    cv.text(s, x, y, size, fnt, col=col, a=a)


SRC_H = {}          # 竖版原出处 → 横版出处（只写资料名和年份，一行写完；见 jp.py 末尾）
_BAN = ('docs/', '.md', '.py', 'research/', 'data/', '本片解读', '本片分析', '本片总结', '本片过渡', '本片观点', '同上', '规划', '片单', 'calc')


def source(cv, s, a=1.0, y=1392):
    if a <= 0.004: return
    if HZ:
        s = SRC_H.get(s, s)
        if not s: return
        assert not any(b in s for b in _BAN), f'出处行只写给观众看的资料名：{s}'
        assert text_size(s, 'sans_light', 22)[0] <= 1720, f'横版出处一行写不下：{s}'
        with screen(cv):
            cv.text(s, W / 2, 922, 22, 'sans_light', col=(0.55, 0.53, 0.52), a=a * 0.95)
        return
    lines = split_balanced(s, 'sans_light', 24, 980)
    for i, l in enumerate(lines):
        cv.text(l, W / 2, y + (i - (len(lines) - 1) / 2) * 32, 24, 'sans_light', col=(0.55, 0.53, 0.52), a=a * 0.95)


def wrap(s, fnt, size, maxw):
    words = s.split(' '); lines = []; cur = ''
    for w_ in words:
        nxt = (cur + ' ' + w_).strip()
        if text_size(nxt, fnt, size)[0] > maxw and cur:
            if HZ and w_.strip('—–…-') == '' and ' ' in cur:     # 横版：破折号 / 省略号不单独成行，带上前一个词一起换行
                cur, last = cur.rsplit(' ', 1); lines.append(cur); cur = last + ' ' + w_
            else: lines.append(cur); cur = w_
        else: cur = nxt
    if cur: lines.append(cur)
    return lines


def wrap_cn(s, fnt, size, maxw):
    lines, cur = [], ''
    for ch in s:
        if text_size(cur + ch, fnt, size)[0] > maxw and cur:
            if ch in '，。、：；！？”）》': cur += ch; lines.append(cur); cur = ''; continue
            lines.append(cur); cur = ch
        else: cur += ch
    if cur: lines.append(cur)
    # 避免最后一行只剩一两个字
    if len(lines) >= 2 and len(lines[-1]) <= 3:
        k = max(2, (len(lines[-2]) + len(lines[-1])) // 2 - len(lines[-1]))
        lines[-1] = lines[-2][-k:] + lines[-1]; lines[-2] = lines[-2][:-k]
    return lines


def clear_glow(cv, x0, y0, x1, y1, a=1.0):
    """在文字区域压掉高光与辉光，保证文字不被光斑吞掉"""
    (x0, y0), (x1, y1) = cv.P(x0, y0), cv.P(x1, y1)
    X0, Y0, X1, Y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, W)), int(min(y1, H))
    if X1 <= X0 or Y1 <= Y0 or a <= 0.004: return
    reg = cv.img[Y0:Y1, X0:X1]
    np.minimum(reg, 1.0 - 0.35 * a, out=reg)
    cv.glow[Y0:Y1, X0:X1] *= (1 - a)
    cv.U[Y0:Y1, X0:X1] = (cv.U[Y0:Y1, X0:X1] * (1 - a)).astype(np.uint8)


def quote_card(cv, key, t, t0, t1, cy=860, en_size=36, cn_size=42, hl=None, a=1.0, typing=1.6, w=900, hz=None):
    """大师原文卡：英文原句（打字机字体，逐字显现）+ 中文翻译 + 出处。
    横版在屏幕坐标里排：hz=(cx, cy, w)，默认右栏"""
    al = env(t, t0, t1, 0.5, 0.5) * a
    if al <= 0.004: return
    if HZ:
        cxh, cyh, wh = hz or (1415, 510, 840)
        with screen(cv):
            return _quote_card(cv, key, t, t0, al, cxh, cyh, en_size, cn_size, typing, wh)
    return _quote_card(cv, key, t, t0, al, W / 2, cy, en_size, cn_size, typing, w)


def _quote_card(cv, key, t, t0, al, cx, cy, en_size, cn_size, typing, w):
    en, cn, who = QUOTES[key]
    en_lines = wrap('“' + en + '”', 'typewriter', en_size, w - 90) if en else []
    cn_lines = wrap_nice(cn, 'serif_semi', cn_size, w - 110)
    lh_en, lh_cn = en_size * 1.42, cn_size * 1.5
    hgt = len(en_lines) * lh_en + len(cn_lines) * lh_cn + 190
    x0, x1 = cx - w / 2, cx + w / 2
    y0 = cy - hgt / 2
    lift = (1 - eo((t - t0) / 0.7)) * 30
    y0 += lift
    # 文字层压在一切光斑之上：先把卡片区域的高光压回 ≤1 并去掉辉光，再铺不透明度 0.94 的暗底
    X0, Y0, X1, Y1 = int(max(x0 - 12, 0)), int(max(y0 - 12, 0)), int(min(x1 + 12, W)), int(min(y0 + hgt + 12, H))
    reg = cv.img[Y0:Y1, X0:X1]
    np.minimum(reg, 1.0, out=reg)
    cv.glow[Y0:Y1, X0:X1] *= (1 - al)
    cv.U[Y0:Y1, X0:X1] = (cv.U[Y0:Y1, X0:X1] * (1 - al)).astype(np.uint8)
    # 毛玻璃：卡片下方的画面虚化压暗后再铺半透明暖黑
    gx0, gy0, gx1, gy1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, W)), int(min(y0 + hgt, H))
    if gx1 > gx0 + 4 and gy1 > gy0 + 4:
        reg = cv.img[gy0:gy1, gx0:gx1]
        sm = cv2.resize(reg, ((gx1 - gx0) // 6 + 1, (gy1 - gy0) // 6 + 1), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3), (gx1 - gx0, gy1 - gy0)) * 0.45
        cv.over(bl, np.full((gy1 - gy0, gx1 - gx0), al, np.float32), gx0, gy0)
    cv.rrect(x0, y0, x1, y0 + hgt, 18, (0.035, 0.03, 0.026), al * 0.80)
    # 竖向微光渐变（上沿略亮）
    hh_ = int(hgt * 0.45)
    if hh_ > 2:
        cv.add(GOLD * 0.10, np.linspace(1, 0, hh_, dtype=np.float32)[:, None] * np.ones((1, int(w) - 8), np.float32) * al, x0 + 4, y0 + 2)
    cv.rrect(x0, y0, x1, y0 + hgt, 18, GOLD_D, al * 0.38, fill=False, th=2)
    # 金色角线
    for (cx_, cy_, dx, dy) in ((x0, y0, 1, 1), (x1, y0 + hgt, -1, -1)):
        cv.line((cx_ + 18 * dx, cy_), (cx_ + 110 * dx, cy_), GOLD_L, al * 0.9, 3)
        cv.line((cx_, cy_ + 18 * dy), (cx_, cy_ + 70 * dy), GOLD_L, al * 0.9, 3)
    # 引号水印
    cv.text('”', x1 - 80, y0 + 92, 190, 'playfair', col=GOLD, a=al * 0.16)
    # 入场：一道光沿上沿掠过
    u = (t - t0) / 1.0
    if 0 <= u <= 1:
        cv.glow_dot((x0 + (x1 - x0) * eio(u), y0), 26, GOLD_L, al * math.sin(u * math.pi) * 0.9)
    cv.line((x0 + 50, y0 + 64), (x0 + 50 + 70 * eo((t - t0) / 0.8), y0 + 64), GOLD, al, 3)
    cjk = any('\u4e00' <= c <= '\u9fff' for c in who)
    cv.text(who, x0 + 140, y0 + 64, 22 if cjk else 24, 'sans_light' if cjk else 'corm', col=GOLD, a=al, anchor='l')
    total = sum(len(l) for l in en_lines)
    shown = (t - t0 - 0.3) / typing * total
    y = y0 + 130
    cnt = 0
    for l in en_lines:
        r = cl((shown - cnt) / max(len(l), 1)); cnt += len(l)
        if r > 0:
            cv.text(l, x0 + 50, y, en_size, 'typewriter', col=CREAM, a=al * 0.97, anchor='l', reveal=r, shadow=0.6)
        y += lh_en
    y += 24
    ca = al * eo((t - t0 - 0.3 - (typing * 0.6 if en else 0)) / 0.8)
    for l in cn_lines:
        cv.text(l, x0 + 50, y, cn_size, 'serif_semi', col=GOLD_L, a=ca, anchor='l', shadow=0.6)
        y += lh_cn


def counter(v0, v1, t, t0, dur, fmt):
    """数字滚动：指数缓出，最后 15% 的时间直接落在终值上（不会停在 375 这类差一位的数）"""
    x = (t - t0) / dur
    p = 1.0 if x >= 0.85 else eexp(x)
    return fmt(lerp(v0, v1, p))


# ------------------------------------------------------------------ 字幕与章节
def glued(x, y):
    """数字、小数点、百分号、英文单词及“数字+单位”不能从中间断开"""
    num = '0123456789.$%,'
    if (x in num or x.isascii() and x.isalnum()) and (y in num or y.isascii() and y.isalnum()): return True
    return x.isdigit() and y in '亿万年倍份股元美个次' or x in '亿万' and y == '美'


def wrap_nice(txt, fnt, size, maxw):
    """引言卡中文断行：两行放得下时在标点处断成相对均衡的两行；否则逐行尽量放满。都不拆数字/英文单词"""
    if text_size(txt, fnt, size)[0] <= maxw: return [txt]
    best, bs = None, 1e9
    for i in range(2, len(txt) - 1):
        a, b = txt[:i], txt[i:]
        if b[0] in '，。、：；！？”）—…' or glued(a[-1], b[0]): continue
        wa, wb = text_size(a, fnt, size)[0], text_size(b, fnt, size)[0]
        if max(wa, wb) > maxw: continue
        sc = abs(wa - wb) - (0.45 * maxw if a[-1] in '，。、：；！？—' else 0)
        if sc < bs: best, bs = [a, b], sc
    if best: return best
    lines = []
    while txt:
        if text_size(txt, fnt, size)[0] <= maxw: lines.append(txt); break
        n = 1
        while n < len(txt) and text_size(txt[:n + 1], fnt, size)[0] <= maxw: n += 1
        ok = [i for i in range(2, n + 1) if i < len(txt) and txt[i] not in '，。、：；！？”）—…' and not glued(txt[i - 1], txt[i])]
        punct = [i for i in ok if txt[i - 1] in '，。、：；！？—' and text_size(txt[:i], fnt, size)[0] >= 0.6 * maxw]
        i = (punct or ok or [n])[-1]
        lines.append(txt[:i]); txt = txt[i:].lstrip(' ')
    return lines


def split_balanced(txt, fnt, size, maxw):
    """中文字幕断行：一行放得下就一行；否则在靠近中点、优先标点之后的位置断成两行"""
    if text_size(txt, fnt, size)[0] <= maxw: return [txt]
    best, bs = None, 1e9
    for i in range(4, len(txt) - 3):
        a, b = txt[:i], txt[i:]
        if b[0] in '，。、：；！？”）—…' or glued(a[-1], b[0]): continue
        wa, wb = text_size(a, fnt, size)[0], text_size(b, fnt, size)[0]
        if max(wa, wb) > maxw: continue
        score = abs(wa - wb) - (160 if a[-1] in '，。、：；！？—' else 0)
        if score < bs: best, bs = [a, b], score
    return best or wrap_cn(txt, fnt, size, maxw)


def sub_backing(cv, x0, y0, x1, y1, a, target=0.30, feather=30):
    """字幕底下的画面过亮（如糖浆滴、光斑）时，柔和地把这块压暗到 target 亮度以下；平时不动画面"""
    X0, Y0, X1, Y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, W)), int(min(y1, H))
    reg = cv.img[Y0:Y1, X0:X1]
    lum = np.percentile(reg.mean(-1) + cv.glow[Y0:Y1, X0:X1].mean(-1), 95)
    if lum <= target: return
    k = 1 - (1 - target / lum) * a
    yy = np.minimum(np.arange(Y1 - Y0), np.arange(Y1 - Y0)[::-1])[:, None]
    xx = np.minimum(np.arange(X1 - X0), np.arange(X1 - X0)[::-1])[None, :]
    m = (np.clip(yy / feather, 0, 1) * np.clip(xx / feather, 0, 1))[..., None]
    f = 1 - m * (1 - k)
    reg *= f
    cv.glow[Y0:Y1, X0:X1] *= f


import re as _re
_PUNCT = '，。；：？！'
_chunks = {}


def _split(s):
    """按标点切成短语（保留语义完整的最小单位），过短的并入下一段"""
    parts = [x for x in _re.split('([' + _PUNCT + '])', s)]
    out, cur = [], ''
    for x in parts:
        if not x: continue
        if x in _PUNCT:
            cur += x if x in '？！' else ''
            out.append(cur); cur = ''
        else: cur += x
    if cur: out.append(cur)
    merged = []
    for x in out:
        if merged and len(merged[-1].strip('“”')) < 5: merged[-1] += x
        else: merged.append(x)
    return [m for m in merged if m.strip()]


def sub_chunks(seg):
    """一句旁白 → [(短语, 起, 止)]：用强制对齐的逐字时刻，短语在读到它时出现"""
    i = seg['id']
    if i in _chunks: return _chunks[i]
    txt, say = _TXT[i], _SAY[i]
    tc, sc = _split(txt), _split(say)
    t0, dur = seg['start'], seg['dur']
    ct = seg.get('ct') or []
    def at(k):
        for idx, tt in ct:
            if idx >= k: return t0 + tt
        return t0 + dur * k / max(len(say), 1)
    starts = []
    if len(tc) == len(sc):
        pos = 0
        for c in sc:
            k = say.find(c.rstrip('？！')[:2], pos); k = pos if k < 0 else k
            starts.append(at(k)); pos = k + len(c)
    else:
        n = sum(len(c) for c in tc); acc = 0
        for c in tc: starts.append(t0 + dur * acc / n); acc += len(c)
    ends = starts[1:] + [t0 + dur]
    _chunks[i] = list(zip(tc, starts, ends))
    return _chunks[i]


def subtitles(cv, t):
    """逐段字幕：同一时刻只显示正在读的那一个短语（淡入 + 轻微上浮），读完换下一段"""
    for s in TL['segs']:
        if s['id'] == 'tease' or s.get('kind') == 'sot': continue
        if not (s['start'] - 0.2 <= t <= s['start'] + s['dur'] + 0.4): continue
        ch = sub_chunks(s)
        for k, (txt, a0, a1) in enumerate(ch):
            last = k == len(ch) - 1
            # 前一段完全淡出后，后一段才淡入（不叠影）；句末一段多停 0.25s（句间间隔 ≥0.35s）
            a = env(t, a0 - (0.06 if k == 0 else 0.0), a1 + (0.25 if last else 0.0), 0.14, 0.25 if last else 0.12)
            if a <= 0.004: continue
            rise = 10 * (1 - eo((t - a0) / 0.25))
            if HZ:                                               # 横版：底部一行（最宽 1300，给右下角的关注胶囊条留位）
                size = 46
                lines = split_balanced(txt, 'sans_med', size, 1300)
                if len(lines) > 1: size = 42; lines = split_balanced(txt, 'sans_med', size, 1300)
                n = len(lines)
                tw = max(text_size(l, 'sans_med', size)[0] for l in lines)
                yc = 1003 - 26 * (n - 1) + rise * 0.6
            else:
                size = 50
                lines = split_balanced(txt, 'sans_med', size, 940) if text_size(txt, 'sans_med', size)[0] > 940 else [txt]
                n = len(lines)
                tw = max(text_size(l, 'sans_med', size)[0] for l in lines)
                yc = 1555 + 35 * (n - 1) + rise                      # 两行时第一行保持原位、第二行向下，避开上方出处行
            sub_backing(cv, W / 2 - tw / 2 - 50, yc - n * size * 0.75 - 30, W / 2 + tw / 2 + 50, yc + n * size * 0.75 + 30, a)
            for j, l in enumerate(lines):
                cv.text(l, W / 2, yc + (j - (n - 1) / 2) * size * 1.4, size, 'sans_med', col=(0.98, 0.97, 0.94), a=a, shadow=0.9)


def chapter_label(cv, t):
    for cid, title, en in CHAPTERS:
        if title is None: continue
        a0, a1 = CH[cid]
        a = env(t, a0 + 1.6, a1 - 0.2, 0.6, 0.4) * 0.9
        if a > 0.004:
            num = '0' + str(int(cid[2]))
            cv.text(num, 52, 64, 30, 'oswald', col=GOLD, a=a, anchor='l')
            cv.line((96, 52), (96, 76), GOLD_D, a * 0.8, 2)
            cv.text(title, 110, 64, 26, 'sans_med', col=CREAM, a=a * 0.85, anchor='l')


NAV = ['谈判', '无形资产', '定价权', '印钞机', '芒格', '做不到', '学费']
TAKE = {'tk_ch1': ('01', '别只盯账面', '买一家公司，要看它将来能赚多少', '而不只是账上有多少实打实的资产'),
        'tk_ch2': ('02', '看不见的资产', '最值钱的资产，常常不在账上', '顾客无数次的好体验，攒成了高回报的来源'),
        'tk_ch3': ('03', '定价权', '涨价之后，顾客还愿意买', '定价权来自顾客的喜爱，也只能在顾客接受的范围里使用'),
        'tk_ch4': ('04', '少投入，多回报', '最好的生意', '利润不断增长，却几乎不需要追加资本'),
        'tk_ch5': ('05', '好生意，合理价', '用合理的价格买好生意', '胜过用便宜的价格买平庸的生意'),
        'tk_ch6': ('06', '资本配置', '好生意赚来的钱', '还要有人把它投到更好的地方')}


def nav(cv, t):
    """顶部章节导航：五段进度条，当前章节高亮并随时间填充"""
    if t < CH['ch1'][0] + 0.3 or t > CH['end'][0]: return
    a = env(t, CH['ch1'][0] + 0.3, CH['end'][0], 0.6, 0.6)
    x0, x1, y = HV((50, 1030, 196), (60, 1440, 48))
    sw = (x1 - x0) / len(NAV); gap = 10
    for i, nm in enumerate(NAV):
        cid = f'ch{i + 1}'; a0, a1 = CH[cid]
        xa = x0 + i * sw + gap / 2; xb = x0 + (i + 1) * sw - gap / 2
        cv.rect(xa, y - 2, xb, y + 2, (0.3, 0.3, 0.33), a * 0.8)
        f = cl((t - a0) / max(a1 - a0, 1)) if t >= a0 else 0
        if f > 0: cv.rect(xa, y - 2, xa + (xb - xa) * f, y + 2, GOLD if a0 <= t < a1 else GOLD_D, a, glow=0.3 if a0 <= t < a1 else 0)
        cur = a0 <= t < a1
        cv.text(f'0{i + 1} {nm}', (xa + xb) / 2, y + 30, HV(17, 19) if cur else HV(15, 17), 'sans_med' if cur else 'sans_light',
                col=CREAM if cur else (0.55, 0.55, 0.58), a=a)


def interlude(t):
    """章节之间的“幕间”压暗量：从“本章要点”卡出现，经章节卡，到下一章第一句开口前后，整段连续压暗、两头慢慢过渡，
    中间不再有“亮—黑—卡—黑—卡”的反复（v3）"""
    m = 0.0
    for cid, title, en in CHAPTERS:
        if title is None: continue
        c0 = CH[cid][0]
        prev = 'tk_ch%d' % (int(cid[2]) - 1)
        a0 = CH[prev][0] - 0.15 if prev in CH else c0
        m = max(m, env(t, a0, c0 + 2.6, 0.5, 0.75))
    return m


def interlude_dim(cv, t):
    m = interlude(t)
    if m <= 0.004: return
    k = 1 - 0.96 * m
    cv.dim(k); cv.glow *= k; cv.U = (cv.U * k).astype(np.uint8)


def takeaway(cv, t):
    """每章结尾的“本章要点”：巴菲特理念卡。v3：卡片退场时向上滑走、淡出，把位置让给接上来的章节卡"""
    for k, (num, title, key, desc) in TAKE.items():
        if k not in CH: continue
        t0, t1 = CH[k]
        a = env(t, t0 - 0.15, t1 - 0.05, 0.4, 0.45)
        if a <= 0.004: continue
        p = t - t0
        q = ei(prog(t, t1 - 0.6, t1 - 0.05))                   # 退场进度
        dy = -150 * q + 30 * (1 - eo(p / 0.6))                 # 入场轻轻上浮，退场向上滑走
        with at(cv, (90, 640, 990, 1260), (410, 140, 1510, 880)):   # 横版：整张卡居中放大
            _takeaway_card(cv, a, p, num, title, key, desc, dy)


def _takeaway_card(cv, a, p, num, title, key, desc, dy):
    if True:
        cv.rrect(90, 640 + dy, 990, 1260 + dy, 28, (0.05, 0.045, 0.04), a)
        cv.rrect(90, 640 + dy, 990, 1260 + dy, 28, GOLD, a * 0.7, fill=False, th=2, glow=0.2)
        chip(cv, '本章要点 · 巴菲特理念 ' + num, CX, 720 + dy, 28, a, col=GOLD)
        q = p + HV(0.0, 0.3)                                   # 横版：文字早出一点，读得完
        cv.text(title, CX, 850 + dy, 84, 'serif_black', gold=True, a=a * eo(q / 0.5), glow=0.3, scale=1.06 - 0.06 * eo(p / 0.5))
        import fx
        fl = math.exp(-((p - 0.45) / 0.3) ** 2)
        if fl > 0.02: fx.flare(cv, CX - 300 + p * 500, 850 + dy, a * fl * 0.7, length=640)
        L = 260 * eo((p - 0.3) / 0.6)
        cv.line((CX - L, 940 + dy), (CX + L, 940 + dy), GOLD_D, a, 2)
        cv.text(key, CX, 1020 + dy, 50, 'serif_semi', col=CREAM, a=a * eo((q - 0.4) / 0.5))
        for j, ln in enumerate(split_balanced(desc, 'sans_light', 30, 780)):
            cv.text(ln, CX, 1120 + j * 46 + dy, 30, 'sans_light', col=(0.75, 0.74, 0.72), a=a * eo((q - 0.7) / 0.5))


def chapter_card(cv, t):
    """章节卡（压暗由 interlude_dim 统一负责）。v3：编号光环从要点卡退场处升起；结束时标题向上收起，第一句旁白开口时画面已经亮起"""
    for cid, title, en in CHAPTERS:
        if title is None: continue
        t0 = CH[cid][0]; t1 = t0 + HV(2.45, 2.75)         # 横版多停 0.3 秒（仍在幕间压暗之内），英文副标题早 0.45 秒出，读得完
        a = env(t, t0, t1, 0.4, 0.55)
        if a <= 0.004: continue
        p = (t - t0)
        q = ei(prog(t, t1 - 0.6, t1))
        dy = -60 * q + 40 * (1 - eo(p / 0.7))
        num = '0' + str(int(cid[2]))
        sc = 1 + 0.04 * p
        kn = eo((p - 0.45) / 0.45)                      # 要点卡完全离开后，编号与光环才升起
        # 横版：整组排在内容区（y 110–750）；细环收小，不碰顶部导航，也不压“第X章”
        yn, yc, yt, yl, ye = (y + dy for y in HV((640, 812, 900, 990, 1040), (300, 530, 610, 690, 735)))
        cv.text(num, W / 2, yn, int(260 * sc), 'oswald', col=GOLD, a=a * 0.16 * kn, mode='add')
        cv.text(title, W / 2, yt, 78, 'serif_black', gold=True, a=a, reveal=eo((p - 0.5) / HV(0.7, 0.4)), glow=0.25)
        L = 300 * eo((p - 0.5) / 0.8)
        cv.line((W / 2 - L, yl), (W / 2 + L, yl), GOLD_D, a * 0.8, 2)
        cv.text(en, W / 2, ye, 28, 'corm', col=GOLD, a=a * eo((p - HV(0.85, 0.4)) / HV(0.6, 0.3)), track=0.35)
        cv.text('第' + '一二三四五六七'[int(cid[2]) - 1] + '章', W / 2, yc, 30, 'sans_light', col=CREAM, a=a * 0.8 * eo((p - 0.45) / 0.5), track=0.5)
        import fx                                     # 变形宽银幕光晕横扫标题 + 缓转的细环
        fl = math.exp(-((p - 1.0) / 0.32) ** 2)
        if fl > 0.02: fx.flare(cv, W / 2 - 380 + (p - 0.35) * 520, yt, a * fl * 0.8, length=760)
        ring = eo((p - 0.45) / 0.6)
        for k in range(3):
            ang = p * (0.5 + k * 0.25) * (1 if k % 2 else -1) + k * 2.1
            if ring > 0: cv.arc((W / 2, yn), HV(150 + 60 * ring + k * 26, 120 + 30 * ring + k * 20), ang, ang + (1.6 + 0.4 * k) * ring, GOLD if k != 1 else GOLD_D, a * (0.5 - 0.12 * k) * ring, 2)


# ------------------------------------------------------------------ 背景
CH_TINT = {  # (c1, c2, amt, rays)  第五期：巧克力棕、奶油金为主，谈判与“做不到”偏冷
    'hook': ((0.30, 0.18, 0.10), (0.45, 0.32, 0.12), 0.30, 0.25),
    'title': ((0.45, 0.28, 0.12), (0.60, 0.44, 0.14), 0.50, 0.7),
    'ch1': ((0.48, 0.30, 0.14), (0.25, 0.20, 0.30), 0.36, 0.45),
    'ch2': ((0.38, 0.22, 0.12), (0.40, 0.30, 0.12), 0.32, 0.35),
    'ch3': ((0.50, 0.24, 0.16), (0.45, 0.34, 0.14), 0.36, 0.45),
    'ch4': ((0.52, 0.40, 0.14), (0.25, 0.20, 0.12), 0.40, 0.6),
    'ch5': ((0.20, 0.24, 0.40), (0.50, 0.38, 0.16), 0.38, 0.55),
    'ch6': ((0.36, 0.14, 0.12), (0.18, 0.18, 0.30), 0.32, 0.3),
    'ch7': ((0.52, 0.36, 0.16), (0.40, 0.24, 0.14), 0.38, 0.55),
    'end': ((0.10, 0.20, 0.45), (0.50, 0.38, 0.14), 0.30, 0.3),
}


def chapter_at(t):
    for k in ['end', 'ch7', 'ch6', 'ch5', 'ch4', 'ch3', 'ch2', 'ch1', 'title']:
        if t >= CH[k][0]: return k
    return 'hook'


def background(t):
    k = chapter_at(t)
    order = ['hook', 'title', 'ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7', 'end']
    i = order.index(k)
    c1, c2, amt, rays = CH_TINT[k]
    if i > 0:      # 章节切换处 1.5s 过渡
        pk = order[i - 1]; p = eio((t - CH[k][0]) / 1.5)
        a1, a2, aa, ar = CH_TINT[pk]
        c1 = tuple(lerp(x, y, p) for x, y in zip(a1, c1)); c2 = tuple(lerp(x, y, p) for x, y in zip(a2, c2))
        amt = lerp(aa, amt, p); rays = lerp(ar, rays, p)
    e = energy(t)
    amt *= 0.85 + 0.35 * e
    g = sh('BG')(t=t, c1=c1, c2=c2, amt=amt, focus=(0.5, 0.56), rays=rays)
    return g[..., :3]


def cube(cv, x, y, s, a, col=GOLD, depth=0.45):
    """等轴测立方体（金色面板 + 亮边）"""
    if a <= 0.004: return
    d = s * depth
    front = [(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)]
    top = [(x - s / 2, y - s / 2), (x - s / 2 + d, y - s / 2 - d * 0.7), (x + s / 2 + d, y - s / 2 - d * 0.7), (x + s / 2, y - s / 2)]
    side = [(x + s / 2, y - s / 2), (x + s / 2 + d, y - s / 2 - d * 0.7), (x + s / 2 + d, y + s / 2 - d * 0.7), (x + s / 2, y + s / 2)]
    cv.fillpoly(front, col * 0.55, a); cv.fillpoly(top, col * 0.95, a, glow=0.15); cv.fillpoly(side, col * 0.35, a)
    cv.poly(front + [front[0]], GOLD_L, a * 0.7, 1); cv.poly(top, GOLD_L, a * 0.6, 1)


# ------------------------------------------------------------------ 片尾：粒子汇聚成官方 logo
_end = {}
TEASE_L1, TEASE_L2 = 'Costco', '喜诗靠品牌，它靠低成本'
TEASE_Y1, TEASE_Y2 = HV(735, 500), HV(845, 610)
END_CY = HV(760, 330)              # 片尾 logo 中心（横版整组上移）


def text_points(s, fnt, size, x, y):
    """cv.text(s, x, y, anchor='m') 画出的文字像素位置（用于“文字化作粒子”）"""
    m, base, w, h = text_mask(s, fnt, size)
    asc, _ = font(fnt, size).getmetrics()
    ys, xs = np.nonzero(m > 0.5)
    return xs + x - w / 2, ys + y - (base - asc * 0.40)


def end_particles():
    if 'pts' not in _end:
        rgb, al = logo(300)
        ys, xs = np.nonzero(al > 0.35)
        rng = np.random.default_rng(5)
        n = 2600
        idx = rng.choice(len(xs), n, replace=len(xs) < n)
        tx = xs[idx] - 150 + W / 2 + rng.normal(0, 0.6, n); ty = ys[idx] - 150 + END_CY + rng.normal(0, 0.6, n)
        col = rgb[ys[idx], xs[idx]]
        # 粒子的起点：下期预告的两行文字（文字淡去的同时化作金色粒子）
        p1 = text_points(TEASE_L1, 'serif_black', 76, W / 2, TEASE_Y1)
        p2 = text_points(TEASE_L2, 'serif_semi', 54, W / 2, TEASE_Y2)
        px = np.concatenate([p1[0], p2[0]]); py = np.concatenate([p1[1], p2[1]])
        k = rng.choice(len(px), n, replace=len(px) < n)
        sx = px[k] + rng.normal(0, 0.8, n); sy = py[k] + rng.normal(0, 0.8, n)
        delay = rng.uniform(0, 0.35, n); swirl = rng.uniform(-1.0, 1.0, n)
        _end['pts'] = (tx, ty, sx, sy, col, delay, swirl)
    return _end['pts']


def warehouse(cv, t, cx, cy, a):
    """仓储卖场线稿（后备画面）：高货架、托盘、顶灯"""
    if a <= 0.004: return
    x0, x1, y0, y1 = cx - 480, cx + 480, cy - 260, cy + 260
    cv.rrect(x0, y0, x1, y1, 6, (0.07, 0.07, 0.08), a)
    for k in range(5):
        x = x0 + 80 + k * 200
        for r in range(4):
            y = y1 - 40 - r * 110
            cv.line((x, y), (x + 150, y), C(150, 160, 175), a * 0.7, 3)
            for b in range(3):
                cv.rect(x + 8 + b * 48, y - 70, x + 46 + b * 48, y - 6, C(120 + 30 * ((k + r + b) % 3), 110, 90), a * 0.8)
        cv.line((x, y1 - 20), (x, y0 + 20), C(90, 110, 160), a * 0.9, 4); cv.line((x + 150, y1 - 20), (x + 150, y0 + 20), C(90, 110, 160), a * 0.9, 4)
    for k in range(6): cv.glow_dot((x0 + 100 + k * 170, y0 + 14), 10, CREAM, a * 0.6)
    cv.text('示意', x1 - 40, y1 - 24, 20, 'sans_light', col=GREY, a=a, anchor='r')


def shot_end(cv, t):
    """片尾：下期预告 → 预告文字化作金色粒子，以官方 logo 透明通道为目标汇聚 → 原始 logo（重拍）
    → 金色「巴芒价值」+「BUFFETT · MUNGER」扫光 → 细金线 → 小字关注语 → 整体淡出（角标保留到最后）"""
    t0 = CH['end'][0]
    hit = MP['hits']['logo']
    if t < t0 - 0.6: return
    cx, cy = W / 2, END_CY
    ts = SEG['tease']['start']
    t_dis = hit - MP.get('dissolve', 1.5)                  # 文字开始化作粒子
    # 0) 下期预告（与旁白同步，v3：Costco）
    #    a. 片名“Costco”+ 卖场画面 → b. 2007 年信：两种护城河（品牌 / 成本最低）→ c. Costco 公告：“没有人比查理更爱 Costco”
    #    → d. 收回到两行预告字，随后化作粒子汇聚成 logo
    ka = env(t, ts - 0.05, t_dis + 0.15, 0.6, 0.45)
    if ka > 0.004:
        tm = WT('tease', '举过两种') - 0.2      # 护城河
        tq = WT('tease', '芒格在')              # 芒格与 Costco
        te = SEG['tease']['start'] + SEG['tease']['dur']
        tf = t_dis - HV(2.0, 2.3)               # 横版早 0.3 秒收回，两行预告字读得完； 收回预告字（旁白结束后引语再停一会儿）
        chip(cv, '下期预告', W / 2, HV(330, 172), 26, ka, col=GOLD)
        # a. 片名 + 卖场（横版：画面在左，片名在右）
        aa = ka * (1 - eo((t - tm + 0.3) / 0.5))
        if aa > 0.004:
            import media as M
            have = [n for n in ('costco_ext', 'costco_int2') if M.have(n)]
            with at(cv, (40, 340, 1040, 980), (80, 215, 930, 885)):
                if have:
                    M.frame(cv, have[0], t, ts - 0.05, tm + 0.2, cy=640, w=1000, h=562, z0=1.02, z1=1.10, a=aa, fi=0.5, fo=0.4)
                else:
                    warehouse(cv, t, CX, 640, aa)
            with at(cv, (40, 980, 1040, 1220), (990, 215, 1840, 885)):
                cv.text(TEASE_L1, CX, 1060, 110, 'serif_black', gold=True, a=aa, shadow=0.6, glow=0.15)
                cv.text('芒格最爱的那家仓储超市', CX, 1180, 40, 'serif_semi', col=CREAM, a=aa * eo((t - ts - 0.6) / 0.5))
        # b. 两种护城河
        ab = ka * eo((t - tm + 0.1) / 0.5) * (1 - eo((t - tq + 0.3) / 0.5))
        if ab > 0.004:
          with at(cv, (40, 410, 1040, 1110), (80, 225, 1840, 885)):
            cv.text('2007 年致股东信：两种护城河', CX, 450, 36, 'sans_med', col=CREAM, a=ab)
            kb1 = eo((t - WT('tease', '强大的品牌') + 0.1) / 0.5)
            kb2 = eo((t - WT('tease', '成本最低') + 0.1) / 0.5)
            for j, (hd, sub, ex, kk, col) in enumerate([('强大的品牌', 'a powerful world-wide brand', '可口可乐 · 吉列 · 美国运通', kb1, GOLD_L),
                                                         ('成本最低', 'the low-cost producer', 'GEICO · Costco', kb2, C(150, 200, 255))]):
                if kk <= 0: continue
                x = CX - 240 + j * 480
                cv.rrect(x - 210, 560, x + 210, 1000, 20, (0.06, 0.05, 0.045), ab * kk * 0.92)
                cv.rrect(x - 210, 560, x + 210, 1000, 20, col, ab * kk * 0.7, fill=False, th=2)
                cv.text(hd, x, 660, 54, 'serif_black', col=col, a=ab * kk)
                cv.text(sub, x, 740, 24, 'corm', col=GREY, a=ab * kk)
                cv.line((x - 140, 790), (x + 140, 790), col, ab * kk * 0.6, 2)
                cv.text(ex, x, 860, 30, 'sans_med', col=CREAM, a=ab * kk)
            ks = eo((t - WT('tease', '喜诗走的是') + 0.1) / 0.5)
            if ks > 0:
                chip(cv, '喜诗', CX - 240, 1080, 36, ab * ks, col=GOLD_L)
                cv.text('↑', CX - 240, 1020 + 6 * math.sin(t * 4), 40, 'sans_bold', col=GOLD_L, a=ab * ks)
            kc = eo((t - WT('tease', '成本最低') - 0.6) / 0.5)
            if kc > 0:
                chip(cv, '下期', CX + 240, 1080, 36, ab * kc, col=C(150, 200, 255))
                cv.text('↑', CX + 240, 1020 + 6 * math.sin(t * 4 + 1), 40, 'sans_bold', col=C(150, 200, 255), a=ab * kc)
        # c. 芒格与 Costco
        ac = ka * eo((t - tq + 0.1) / 0.5) * (1 - eo((t - tf + 0.2) / 0.4))
        if ac > 0.004:
            import media as M
            with at(cv, (90, 390, 990, 1030), (80, 215, 930, 885)):
                if M.have('costco_int'):
                    M.frame(cv, 'costco_int', t, tq - 0.3, tf + 0.3, cy=655, w=900, h=506, z0=1.02, z1=1.12, a=ac, fi=0.5, fo=0.4)
                cv.text('查理·芒格  ·  Costco 董事 25 年以上', CX, 990, 38, 'serif_semi', col=GOLD_L, a=ac)
            quote_card(cv, 'qcostco', t, WT('tease', 'Costco 说') - 0.3, tf, cy=1225, en_size=40,
                       cn_size=44, a=ac, typing=0.9, w=900, hz=(1415, 540, 760))
        # d. 两行预告字（随后化作粒子）
        ad = ka * eo((t - tf) / 0.45)
        if ad > 0.004:
            cv.text(TEASE_L1, W / 2, TEASE_Y1, 76, 'serif_black', gold=True, a=ad, shadow=0.6, glow=0.12)
            cv.text(TEASE_L2, W / 2, TEASE_Y2, 54, 'serif_semi', col=CREAM, a=ad, shadow=0.6)
        if t < tq + 0.5:
            src_ = '伯克希尔 2007 年致股东信：“the low-cost producer (GEICO, Costco) or possessing a powerful world-wide brand (Coca-Cola, Gillette, American Express)”'
        else:
            src_ = 'Costco 2023-11-29 公告（CEO Craig Jelinek：“No one loved Costco more than Charlie… over the last quarter-century plus.”）'
        source(cv, src_, ka * (1 - eo((t - tf) / 0.4)), y=1462)
    # 1) 预告文字化作粒子，汇聚成官方 logo
    tx, ty, sx, sy, col, delay, swirl = end_particles()
    if t >= t_dis - 0.1:
        dur = hit - t_dis
        k = np.clip((t - t_dis - delay) / max(dur - 0.35, 0.4), 0, 1)
        ke = 1 - (1 - k) ** 3
        ang = swirl * np.sin(ke * np.pi) * 0.9
        px = lerp(sx, tx, ke); py = lerp(sy, ty, ke)
        dx, dy = px - cx, py - cy
        rx = cx + dx * np.cos(ang) - dy * np.sin(ang); ry = cy + dx * np.sin(ang) + dy * np.cos(ang)
        pcol = lerp(np.asarray(GOLD_L, np.float32)[None, :], col, ke[:, None])
        pa = eo((t - t_dis + 0.1) / 0.35) * (1 - eo((t - hit) / 0.5)) * 1.1
        if pa > 0.004:
            cv.splat(rx, ry, pcol * 1.4 + 0.15, pa, glow=1.6)
    # 2) 清晰的原始 logo 居中浮现（重拍）
    la = eo((t - hit + 0.15) / 0.5)
    if la > 0:
        rgb, al = logo(300)
        sc = 1 + 0.06 * (1 - eo((t - hit) / 1.2))
        s = int(300 * sc)
        rgb2 = cv2.resize(rgb * al[..., None], (s, s), interpolation=cv2.INTER_AREA)
        al2 = cv2.resize(al, (s, s), interpolation=cv2.INTER_AREA)
        rgbn = np.where(al2[..., None] > 1e-4, rgb2 / np.maximum(al2[..., None], 1e-4), 0)
        # 很淡的蓝色光晕（品牌规范）
        pad = 100                                   # 光晕在加边后的画布上模糊，避免被 logo 方框裁出一圈方形边界
        halo = cv2.GaussianBlur(np.pad(al2, pad), (0, 0), 30) * 0.35 * la
        cv.add(np.array([110, 175, 255], np.float32) / 255, halo, cx - s / 2 - pad, cy - s / 2 - pad)
        cv.over(rgbn, al2 * la, cx - s / 2, cy - s / 2)
        cv.glow_dot((cx, cy), 200, BLUE, la * math.exp(-max(t - hit, 0) * 2.5) * 0.8)
    # 3) 金色「巴芒价值」+「BUFFETT · MUNGER」随重拍出现，扫过流光
    ta = eo((t - hit - 0.25) / 0.6)
    if ta > 0:
        brand_title(cv, t, ta, hit + 1.0)
    # 4) 下方一道细金线 → 整句品牌金渐变关注语 → 流光扫过（之后整体连同角标淡出，见 film.py）
    la2 = eo((t - hit - 1.4) / 0.8)
    if la2 > 0:
        Lw = 300 * la2
        yl = HV(1238, 808)
        cv.line((W / 2 - Lw, yl), (W / 2 + Lw, yl), GOLD_D, la2, 2)
        cv.glow_dot((W / 2 - Lw, yl), 6, GOLD_L, la2 * 0.8); cv.glow_dot((W / 2 + Lw, yl), 6, GOLD_L, la2 * 0.8)
        fa = eo((t - hit - 1.9) / 0.7)
        if fa > 0:
            gold_line_text(cv, t, '关注「巴芒价值」，传承大师智慧，领悟投资真谛', W / 2, HV(1300, 870), 36, fa, hit + 2.7)


_gt = {}
def gold_line_text(cv, t, txt, x, y, size, a, shimmer_t0, fnt='serif_semi'):
    """整句品牌金：竖向渐变（brand SPEC 的 GOLD_STOPS）+ 一次 1.4s 斜向流光，与品牌字同一套质感"""
    k = (txt, size, fnt)
    if k not in _gt:
        m, base, w, h = text_mask(txt, fnt, size, 0.04)
        asc, _ = font(fnt, size).getmetrics()
        ys, = np.nonzero(m.max(1) > 0.01)
        g = grad_rgb(m.shape[0], GOLD_STOPS)
        gg = grad_rgb(ys[-1] - ys[0] + 1, GOLD_STOPS)
        g[ys[0]:ys[-1] + 1] = gg; g[:ys[0]] = gg[0]; g[ys[-1] + 1:] = gg[-1]
        _gt[k] = (m, np.repeat(g[:, None, :], m.shape[1], 1), w, base - asc * 0.40)
    m, col, w, yc = _gt[k]
    x0, y0 = x - w / 2, y - yc
    u = (t - shimmer_t0) / BRAND_SPEC['shimmer_dur']
    if 0 <= u <= 1:
        xs = np.arange(m.shape[1])[None, :] + np.arange(m.shape[0])[:, None] * 0.6
        pos = -60 + (0.5 - 0.5 * math.cos(u * math.pi)) * (m.shape[1] + 120)
        col = np.clip(col + np.exp(-((xs - pos) / 30) ** 2)[..., None] * 0.6, 0, 1.3)
    sh_ = cv2.GaussianBlur(m, (0, 0), 3) * 0.6 * a
    cv.img_mul(1 - sh_, x0 + 2, y0 + 3)
    cv.over(col, m * a, x0, y0)
    cv._glow(col, m * a * 0.12, x0, y0)


_bt = {}
def brand_title(cv, t, a, shimmer_t0):
    """片尾大号品牌字：金色宋体「巴芒价值」+ 等宽小字「BUFFETT · MUNGER」（规范取自 brand/brand.py SPEC）"""
    size = 132
    if 'title' not in _bt:
        m1, b1, w1, h1 = text_mask(BRAND_SPEC['title'], 'serif_black', size)
        ys, = np.nonzero(m1.max(1) > 0.01); m1 = m1[ys[0]:ys[-1] + 1]
        g = grad_rgb(m1.shape[0], GOLD_STOPS)
        # 小字两端对齐到主标题宽度
        sub = BRAND_SPEC['sub']; f2 = font('corm', 40)
        nat = sum(f2.getlength(c) for c in sub)
        tr = (m1.shape[1] - nat) / (len(sub) - 1)
        from PIL import Image, ImageDraw
        im = Image.new('L', (int(m1.shape[1] + 80), 90), 0); d = ImageDraw.Draw(im); x = 10
        for c in sub:
            d.text((x, 60), c, font=f2, fill=255, anchor='ls'); x += f2.getlength(c) + tr
        m2 = np.asarray(im, np.float32) / 255
        ys, = np.nonzero(m2.max(1) > 0.01); xs, = np.nonzero(m2.max(0) > 0.01)
        m2 = m2[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        _bt['title'] = (m1, g, m2)
    m1, g, m2 = _bt['title']
    y1 = HV(1040, 610)
    x1 = W / 2 - m1.shape[1] / 2
    col = np.repeat(g[:, None, :], m1.shape[1], 1)
    # 流光：一次 1.4s 的斜向扫光（与角标流光节奏一致）
    u = (t - shimmer_t0) / BRAND_SPEC['shimmer_dur']
    if 0 <= u <= 1:
        xs = np.arange(m1.shape[1])[None, :] + np.arange(m1.shape[0])[:, None] * 0.6
        pos = -60 + (0.5 - 0.5 * math.cos(u * math.pi)) * (m1.shape[1] + 120)
        band = np.exp(-((xs - pos) / 34) ** 2)[..., None]
        col = np.clip(col + band * 0.6, 0, 1.3)
    cv.text_shadow = None
    sh_ = cv2.GaussianBlur(m1, (0, 0), 8) * 0.6 * a
    cv.img_mul(1 - sh_, x1 + 3, y1 - m1.shape[0] / 2 + 5)
    cv.over(col, m1 * a, x1, y1 - m1.shape[0] / 2)
    cv._glow(col, m1 * a * 0.18, x1, y1 - m1.shape[0] / 2)
    sy = y1 + m1.shape[0] / 2 + 28
    cv.over(np.array(SUB_GOLD, np.float32) / 255, m2 * a, W / 2 - m2.shape[1] / 2, sy)




# ------------------------------------------------------------------ 点阵地球（Natural Earth 陆地遮罩，公有领域）
_globe = {}
def globe_pts():
    if 'p' not in _globe:
        m = cv2.imread(os.path.join(ROOT, 'assets', 'geo', 'landmask.png'), 0)
        n = 26000; i = np.arange(n) + 0.5
        lat = np.arcsin(1 - 2 * i / n); lon = (np.pi * (1 + 5 ** 0.5) * i) % (2 * np.pi) - np.pi
        px = ((lon * 180 / np.pi + 180) * 2).astype(int).clip(0, 719); py = ((90 - lat * 180 / np.pi) * 2).astype(int).clip(0, 359)
        land = m[py, px] > 127
        _globe['p'] = (lat[land], lon[land])
    return _globe['p']


def sph(lat, lon):
    return np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1)


ATL = (math.radians(35.68), math.radians(139.76))          # 东京
CITIES = [(51.5, -0.1), (40.7, -74.0), (19.4, -99.1), (-23.5, -46.6), (28.6, 77.2), (31.2, 121.5), (-33.9, 18.4),
          (55.8, 37.6), (6.5, 3.4), (-33.9, 151.2), (40.4, -3.7), (1.35, 103.8), (30.0, 31.2), (52.5, 13.4),
          (13.7, 100.5), (-34.6, -58.4), (24.7, 46.7), (37.6, 127.0), (-6.2, 106.8), (45.5, -73.6)]


def globe(cv, t, cx, cy, R, rot, tilt=0.35, a=1.0, arcs=0.0, col=GOLD, land_a=1.0, city_glow=1.0):
    if a <= 0.004: return
    lat, lon = globe_pts()
    def proj(v):
        x, y, z = v[..., 0], v[..., 1], v[..., 2]
        c, s = math.cos(rot), math.sin(rot)
        x, z = x * c + z * s, -x * s + z * c
        ct, st = math.cos(tilt), math.sin(tilt)
        y, z = y * ct - z * st, y * st + z * ct
        return x, y, z
    x, y, z = proj(sph(lat, lon))
    front = z > -0.05
    shade = np.clip(z, 0, 1) ** 0.7
    cv.splat(cx + x[front] * R, cy - y[front] * R, col, a * land_a * (0.2 + 1.1 * shade[front]), glow=0.7)
    # 大气辉光与轮廓
    cv.circle((cx, cy), R, col * 0.6, a * 0.35, 2)
    cv.glow_dot((cx, cy), R * 0.75, RED_D, a * 0.25)
    if arcs > 0:
        a0 = sph(np.array(ATL[0]), np.array(ATL[1]))
        for k, (la, lo) in enumerate(CITIES):
            pk = cl((arcs * len(CITIES) - k * 0.85) / 1.6)
            if pk <= 0: continue
            b = sph(np.array(math.radians(la)), np.array(math.radians(lo)))
            om = math.acos(cl(float(np.dot(a0, b)), -1, 1))
            ts = np.linspace(0, 1, 48)[:, None] * pk
            pts = (np.sin((1 - ts) * om) * a0 + np.sin(ts * om) * b) / math.sin(om)
            pts *= (1 + 0.10 * np.sin(np.pi * ts / max(pk, 1e-3)) * om / 2)
            px, py, pz = proj(pts)
            vis = pz > -0.1
            P = np.stack([cx + px * R, cy - py * R], 1)
            seg = P[vis]
            if len(seg) > 1: cv.poly(seg, RED, a * 0.9, 2)
            if pk >= 1 and pz[-1] > 0:
                cv.glow_dot((cx + px[-1] * R, cy - py[-1] * R), 7, GOLD_L, a * city_glow)
        ax, ay, az = proj(a0)
        if az > 0: cv.glow_dot((cx + ax * R, cy - ay * R), 12, RED, a)


# ------------------------------------------------------------------ 分镜辅助：按旁白句子取时间窗
ORDER = [s['id'] for s in TL['segs']]
def nxt(i): return ORDER[ORDER.index(i) + 1] if ORDER.index(i) + 1 < len(ORDER) else None


CH_FIRST = {min((s for s in TL['segs'] if s['start'] >= CH[c][0]), key=lambda s: s['start'])['id']
            for c, ttl, _ in CHAPTERS if ttl is not None}


def win(i, j=None, pre=0.3, post=-0.2):
    """镜头从句子 i 发声前 pre 秒开始，到句子 j（缺省为下一句）发声前 0.2 秒结束（v4：前后镜头只交叠约 0.1 秒，避免文字叠影）"""
    j = j or nxt(i)
    t1 = S(j) + post if j else E(i) + 1.0
    return S(i) - pre, t1


def big_num(cv, t, tw, txt, y, size=170, a=1.0, sub=None, sub_size=32, col=None, dur=0.45, x=None):
    k = eo((t - tw + 0.1) / dur)
    if k <= 0: return
    x = CX if x is None else x
    if col is None: cv.text(txt, x, y, size, 'sans_bold', gold=True, a=a * k, glow=0.3, scale=1.06 - 0.06 * k, shadow=0.7)
    else: cv.text(txt, x, y, size, 'sans_bold', col=col, a=a * k, glow=0.2, scale=1.06 - 0.06 * k, shadow=0.7)
    if sub: cv.text(sub, x, y + size * 0.62 + 10, sub_size, 'sans_light', col=CREAM, a=a * eo((t - tw - 0.4) / 0.5), shadow=0.7)


def headline(cv, txt, y, a, size=64, gold=True, col=None, k=1.0, x=None):
    if a * k <= 0.004: return
    x = CX if x is None else x
    if gold: cv.text(txt, x, y, size, 'serif_black', gold=True, a=a * k, glow=0.25, shadow=0.8)
    else: cv.text(txt, x, y, size, 'serif_black', col=col or CREAM, a=a * k, shadow=0.8)


def bars(cv, items, t, t0, a, x0=140, x1=940, base=1250, hmax=640, fmt=None, stagger=0.9, dur=1.2, label_size=28):
    """简单柱状对比：items = [(标签, 数值, 颜色, 出现时刻或 None)]"""
    vmax = max(v for _, v, _, _ in items)
    n = len(items); bw = (x1 - x0) / n * 0.55
    for k, (lab, v, col, tk) in enumerate(items):
        ts = t0 + k * stagger if tk is None else tk
        e = eexp((t - ts) / dur)
        if e <= 0: continue
        cx = x0 + (x1 - x0) * (k + 0.5) / n
        h = hmax * v / vmax * e
        gbar(cv, cx - bw / 2, base - h, cx + bw / 2, base, col, a, sheen_t=t - ts)
        cv.text(fmt(v * e) if fmt else f'{v * e:,.0f}', cx, base - h - 44, 44, 'sans_bold', col=CREAM, a=a * min(e * 2, 1), shadow=0.6)
        cv.text(lab, cx, base + 40, label_size, 'sans_light', col=GREY, a=a * min(e * 2, 1))


# ------------------------------------------------------------------ 正片中途关注语胶囊条（参考 claude/festive-brown-49d0no 的做法）
FOLLOW_DUR, FOLLOW_FADE = 4.5, 0.4


def _follow_schedule():
    """在句子说完的时刻浮出：第一章开播 50s 后开始，约每 150s 一次，最多 4 次；避开本章要点卡与章节卡"""
    ends = sorted(s['start'] + s['dur'] for s in TL['segs'] if s['id'] != 'tease' and s.get('kind') != 'sot')
    b0, b1 = CH['ch1'][0] + 50, CH['end'][0] - 25
    busy = [(v[0] - 1, v[1] + 1) for k, v in CH.items() if k.startswith('tk_')] + \
           [(CH[c][0] - 1, CH[c][0] + 3) for c in ('ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7')] + \
           [(s['start'] - s['lead'] - 1.5, s['start'] + s['dur'] + 1.0) for s in TL['segs'] if s.get('kind') == 'sot']
    ok = lambda e: b0 <= e <= b1 and not any(a <= e <= b or a <= e + FOLLOW_DUR <= b for a, b in busy)
    out = []
    for e in ends:
        if ok(e) and (not out or e - out[-1] >= 150): out.append(e)
    return out[:4]


FOLLOWS = _follow_schedule()


def follow_pill(cv, t):
    for t0 in FOLLOWS:
        if not (t0 <= t < t0 + FOLLOW_DUR): continue
        last = t0 == FOLLOWS[-1]
        a = env(t, t0, t0 + FOLLOW_DUR, FOLLOW_FADE, FOLLOW_FADE)
        dy = 16 * (1 - eo((t - t0) / FOLLOW_FADE))
        lg = 52
        t1, t2 = '关注 @巴芒价值', '传承大师智慧，领悟投资真谛'
        tw = max(text_size(t1, 'sans_med', 32)[0], text_size(t2, 'sans_light', 22)[0] if last else 0)
        w, h = 22 + lg + 16 + tw + 34, (100 if last else 78)
        x1 = W - 40; x0 = x1 - w; yc = HV(1750, 1003) + dy
        cv.rrect(x0, yc - h / 2, x1, yc + h / 2, h / 2, (0.03, 0.035, 0.06), a * 0.78)
        cv.rrect(x0, yc - h / 2, x1, yc + h / 2, h / 2, GOLD_D, a * 0.55, fill=False, th=2)
        rgb, al = logo(lg)
        cv.over(rgb, al * a, x0 + 22, yc - lg / 2)
        tx = x0 + 22 + lg + 16
        if last:
            cv.text(t1, tx, yc - 16, 32, 'sans_med', col=WHITE, a=a, anchor='l')
            cv.text(t2, tx, yc + 22, 22, 'sans_light', col=GOLD_L, a=a, anchor='l')
        else:
            cv.text(t1, tx, yc, 32, 'sans_med', col=WHITE, a=a, anchor='l')


# ------------------------------------------------------------------ 冲印照片：小尺寸的新闻老照片不硬撑满画窗，做成带白边的相片（轻微倾斜、缓慢推近、投影）
_prints = {}
def print_photo(cv, name, t, t0, t1, cx, cy, h, a=1.0, tilt=0.0, cap=None):
    import media as M
    al = env(t, t0, t1, 0.5, 0.4) * a
    if al <= 0.004: return
    if name not in _prints:
        src = M.img(name)
        if src is None: _prints[name] = None; return
        w = int(round(src.shape[1] * h / src.shape[0]))
        im = cv2.resize(src, (w, h), interpolation=cv2.INTER_LANCZOS4)
        im = np.clip(im + 0.55 * (im - cv2.GaussianBlur(im, (0, 0), 1.6)), 0, 1)          # 放大后轻度锐化
        im = np.clip((im - 0.5) * 1.05 + 0.5, 0, 1)
        b = 16
        card = np.ones((h + 2 * b, w + 2 * b, 3), np.float32) * np.float32([0.94, 0.92, 0.87])
        card[b:b + h, b:b + w] = im
        _prints[name] = card
    card = _prints[name]
    if card is None: return
    p = eio((t - t0) / max(t1 - t0, 1e-3))
    s = lerp(1.0, 1.04, p) * (0.97 + 0.03 * eo((t - t0) / 0.6))
    ch, cw = card.shape[:2]; D = int(math.hypot(ch, cw) * 1.1) + 40
    Mx = cv2.getRotationMatrix2D((cw / 2, ch / 2), tilt, s); Mx[0, 2] += D / 2 - cw / 2; Mx[1, 2] += D / 2 - ch / 2
    rgb = cv2.warpAffine(card, Mx, (D, D), flags=cv2.INTER_LINEAR)
    alp = cv2.warpAffine(np.ones((ch, cw), np.float32), Mx, (D, D), flags=cv2.INTER_LINEAR)
    x0, y0 = cx - D / 2, cy - D / 2
    sh = cv2.GaussianBlur(alp, (0, 0), 16) * 0.65 * al
    cv.img_mul(1 - sh, x0 + 8, y0 + 18)
    cv.over(rgb, alp * al, x0, y0)
    txt = ((cap + ' · ') if cap else '') + M.credit_text(name)
    cv.text(txt, cx, cy + ch * s / 2 + 42, 22, 'sans_light', col=(0.66, 0.64, 0.6), a=al * 0.95)


# ------------------------------------------------------------------ v3 高质感构件：渐变柱（顶部高光、内侧扫光、底部倒影）
def gbar(cv, x0, y0, x1, y1, col, a=1.0, horizontal=False, glow=0.12, sheen_t=None, reflect=True):
    """柱体：沿生长方向由暗到亮的渐变 + 顶端 3px 亮边 + 左缘细高光 + 一道缓慢扫过的光泽；竖柱带底部倒影"""
    if a <= 0.004: return
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    w, h = int(round(x1 - x0)), int(round(y1 - y0))
    if w < 1 or h < 1: return
    col = np.asarray(col, np.float32)
    if horizontal:
        g = np.linspace(0.55, 1.12, w, dtype=np.float32)[None, :, None]
        cross = 1.0 - 0.22 * np.abs(np.linspace(-1, 1, h, dtype=np.float32))[:, None, None]
    else:
        g = np.linspace(1.12, 0.5, h, dtype=np.float32)[:, None, None]
        cross = 1.0 - 0.22 * np.abs(np.linspace(-1, 1, w, dtype=np.float32))[None, :, None]
    rgb = np.clip(col * g * cross, 0, 1.3)
    if sheen_t is not None:                                  # 光泽扫过（沿生长方向）
        u = ((sheen_t * 0.35) % 1.6) - 0.3
        if horizontal: d = np.linspace(0, 1, w, dtype=np.float32)[None, :] - u
        else: d = np.linspace(1, 0, h, dtype=np.float32)[:, None] - u
        rgb = rgb + (np.exp(-(d / 0.06) ** 2) * 0.35)[..., None] * col
    cv.over(rgb, np.full((h, w), a * 0.96, np.float32), x0, y0)
    edge = np.clip(col * 1.6, 0, 1.5)
    if horizontal: cv.rect(x1 - 3, y0, x1, y1, edge, a, glow=0.6)
    else: cv.rect(x0, y0, x1, y0 + 3, edge, a, glow=0.6)
    if glow: cv._glow(col, np.full((h, w), a * glow, np.float32), x0, y0)
    if reflect and not horizontal:
        rh = int(min(h * 0.35, 90))
        if rh > 2:
            m = (np.linspace(0.22, 0, rh, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)) * a
            cv.add(col * 0.6, m, x0, y1 + 4)


def grid_lines(cv, x0, x1, base, top, a, n=4):
    for k in range(1, n + 1):
        y = base - (base - top) * k / n
        for xx in range(int(x0), int(x1), 18):
            cv.line((xx, y), (min(xx + 8, x1), y), (0.5, 0.48, 0.45), a * 0.22, 1)
