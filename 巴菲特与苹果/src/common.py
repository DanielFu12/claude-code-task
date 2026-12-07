import re
"""《十年苹果》分镜公用部分：数据、资源、通用构件（照片、原文卡、字幕、章节卡、背景）、开场、标题与片尾。
所有镜头的起止都挂在旁白句子（work/timeline.json）上，改稿后自动对齐。
第二版（2026-12-07）：换成可口可乐一期的原生横竖两版引擎——镜头代码用竖版设计坐标（宽 1080）书写，
横版用 at() 把画窗、动画、文字逐块摆进 1920×1080 的左栏 / 右栏 / 整块；字幕、出处、章节卡、原文卡在屏幕坐标里单独排版。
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
CALC = json.load(open(os.path.join(ROOT, 'data', 'calc.json')))
SEG = {s['id']: s for s in TL['segs']}
CH = TL['chapters']
TOTAL = TL['total']
NFRAMES = int(round(TOTAL * FPS))
BEATS = np.array(FEATS['beats'])
ENERGY = np.array(FEATS['energy'])


def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']


from script import spoken as _spoken, VO_LINES as _VO
_SAY = {l[0]: _spoken(l) for l in _VO}
_TXT = {l[0]: l[2] for l in LINES}; _TXT['tease'] = TEASE[0]


def WT(i, sub):
    """句内某个词开始发声的时刻：有逐字时间（ct，朗读文本的字符下标）时精确到字，否则按字数比例估算。
    第二版：朗读文本里的数字已转成汉字读法（cnnum.to_reading），词锚点写阿拉伯数字时自动换成读法再找"""
    from cnnum import to_reading
    for src, exact in ((_SAY[i], True), (_TXT[i], False)):
        for s_ in (sub, to_reading(sub)):
            k = src.find(s_)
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


# ------------------------------------------------------------------ 数据
ASOF = dt.date(2026, 12, 4)       # 股价截至 2026-12-04 收盘；持仓截至 2026-09-30 的 13F（与 data/calc.py 一致）


def _yahoo(name):
    d = json.load(open(os.path.join(ROOT, 'data', name)))['chart']['result'][0]
    c = d['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(ts, dt.UTC).date(), v) for ts, v in zip(d['timestamp'], c)
            if v and dt.datetime.fromtimestamp(ts, dt.UTC).date() <= ASOF]


def yearf(d): return d.year + (d.timetuple().tm_yday - 0.5) / 366


AAPL = _yahoo('aapl_daily.json')
AA_Y = np.array([yearf(r[0]) for r in AAPL]); AA_P = np.array([r[1] for r in AAPL])
SP = _yahoo('sp500tr_daily.json')
SP_Y = np.array([yearf(r[0]) for r in SP]); SP_V = np.array([r[1] for r in SP])
HOLD = [(yearf(dt.date.fromisoformat(d)), sh_) for d, sh_ in CALC['holdings']]     # 伯克希尔逐季持股（13F，拆股调整）
CLOSE = CALC['close']; ATH = CALC['ath']
Y_ATH = yearf(dt.date.fromisoformat(ATH['date']))


def aa_at(y):
    i = int(np.searchsorted(AA_Y, y)); return float(AA_P[min(max(i, 0), len(AA_P) - 1)])


# ------------------------------------------------------------------ 资源
_cache = {}
def asset(name):
    if name not in _cache:
        p = os.path.join(ROOT, 'assets', 'media', name + '.jpg')
        im = cv2.imread(p)
        im = np.zeros((10, 10, 3), np.float32) if im is None else im[..., ::-1].astype(np.float32) / 255
        _cache[name] = im
    return _cache[name]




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
# 每个镜头逐块设计摆位。字幕、出处、章节卡、章节标签、原文卡在屏幕坐标里按横版单独排版（screen()）。
from contextlib import contextmanager
I3 = (1.0, 0.0, 0.0)
LB = (80, 135, 930, 885)          # 横版左栏
RB = (990, 135, 1840, 885)        # 横版右栏
FB = (80, 135, 1840, 885)         # 横版整块内容区（出处 y≈922，字幕 y≈1005）
VWIN = (40, 262, 1040, 896)       # 竖版画窗（1000×562，cy=560）连同下方署名；横版放进左栏
WIN_CY = 560


def winbox(cv, hbox=LB):
    """画窗（影像）：竖版在上方，横版在左栏"""
    return at(cv, VWIN, hbox)


def lowbox(cv, y0=900, y1=1420, hbox=RB, s=None, ay=0.5):
    """画窗下方的动画 / 文字：竖版在 y0–y1，横版在右栏"""
    return at(cv, (40, y0, 1040, y1), hbox, s=s, ay=ay)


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


@contextmanager
def screen(cv):
    old = cv.T; cv.T = I3
    try: yield
    finally: cv.T = old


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
    if cv.T != I3:                      # 横版版块里：按屏幕尺寸直接裁切，照片不二次缩放
        (cx, cy), k = cv.P(cx, cy), cv.T[0]
        with screen(cv):
            return photo(cv, name, t, t0, t1, cx, cy, w * k, h * k, z0, z1, pan, mode, caption, a, fi, fo, frame, focus)
    al = env(t, t0, t1, fi, fo) * a
    if al <= 0.004: return
    if cv.dry:                          # 预演（只量文字）：照片本身不画，只登记外框
        cv.mark((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), al)
        if caption: cv.text(caption, cx, cy + h / 2 + 30, 22, 'sans_light', col=GREY, a=al * 0.9)
        return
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
    cv.rrect(x - tw / 2 - pad, y - size * 0.85, x + tw / 2 + pad, y + size * 0.85, size * 0.85, fill, a * 0.97)   # 近乎不透明：下面的连线不透出来
    cv.rrect(x - tw / 2 - pad, y - size * 0.85, x + tw / 2 + pad, y + size * 0.85, size * 0.85, col, a * 0.6, fill=False, th=2)
    cv.text(s, x, y, size, fnt, col=col, a=a)


_BAN = ('docs/', '.md', '.py', 'research/', 'data/', '本片解读', '本片分析', '本片总结', '本片过渡', '本片观点', '同上', '规划', '片单', 'calc')


def source(cv, s, a=1.0, y=1450):
    assert not any(b in s for b in _BAN), f'出处行只写给观众看的资料名：{s}'
    if a <= 0.004: return
    with screen(cv):
        if HZ:                          # 横版：字幕上方一行写完；实在太长的口径说明才分两行（y 896 / 922）
            if text_size(s, 'sans_light', 22)[0] <= 1720:
                cv.text(s, W / 2, 922, 22, 'sans_light', col=(0.55, 0.53, 0.52), a=a * 0.95)
            else:
                for i, l in enumerate(split_balanced(s, 'sans_light', 20, 1720)[:2]):
                    cv.text(l, W / 2, 896 + 26 * i, 20, 'sans_light', col=(0.55, 0.53, 0.52), a=a * 0.95)
            return
        lines = split_balanced(s, 'sans_light', 24, 980)
        for i, l in enumerate(lines):
            cv.text(l, W / 2, y + (i - (len(lines) - 1) / 2) * 32, 24, 'sans_light', col=(0.55, 0.53, 0.52), a=a * 0.95)


def wrap(s, fnt, size, maxw):
    words = s.split(' '); lines = []; cur = ''
    for w_ in words:
        nxt = (cur + ' ' + w_).strip()
        if text_size(nxt, fnt, size)[0] > maxw and cur: lines.append(cur); cur = w_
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
    横版在屏幕坐标里排：hz=(cx, cy, w)，默认居中、宽 1400"""
    al = env(t, t0, t1, 0.5, 0.5) * a
    if al <= 0.004: return
    if HZ:
        cxh, cy, w = hz or (W / 2, 500, 1400)
        with screen(cv):
            return _quote_card(cv, key, t, t0, al, cxh, cy, en_size, cn_size, typing, w)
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
    cv.rrect(x0, y0, x1, y0 + hgt, 18, (0.03, 0.026, 0.024), al * 0.94)
    cv.rrect(x0, y0, x1, y0 + hgt, 18, GOLD_D, al * 0.45, fill=False, th=2)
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


_SUBC = {}


def _seg_time(i, disp_pos, lo_sp):
    """字幕块起点：显示文本第 disp_pos 个字 → 朗读文本里的位置 → 逐字时间；找不到就按字数比例估算"""
    from cnnum import to_reading
    txt, say = _TXT[i], _SAY[i]
    for n in (6, 5, 4, 3, 2):
        frag = re.sub(r'[，。、：；！？“”‘’（）《》—…\s]', '', txt[disp_pos:disp_pos + n + 3])[:n]
        if len(frag) < 2: continue
        for f_ in (frag, to_reading(frag)):
            k = say.find(f_, lo_sp)
            if k < 0: continue
            ct = SEG[i].get('ct')
            if ct:
                for idx, tt in ct:
                    if idx >= k: return S(i) + tt, k
            return S(i) + SEG[i]['dur'] * k / max(len(say), 1), k
    return S(i) + SEG[i]['dur'] * disp_pos / max(len(txt), 1), lo_sp


def sub_chunks(i, txt):
    """一句旁白按标点切成几屏字幕：竖版每屏最多两行，横版每屏一行；每屏至少约 1.3 秒"""
    key = (i, HZ)
    if key in _SUBC: return _SUBC[key]
    size = 44
    maxw = 1600 if HZ else 920
    maxl = 1 if HZ else 2
    fits = lambda x: len(split_balanced(x, 'sans_med', size, maxw)) <= maxl
    if fits(txt) and (HZ or len(txt) <= 26):
        _SUBC[key] = [(0, txt)]; return _SUBC[key]
    parts = re.findall(r'[^，。；：？！]*[，。；：？！]?', txt)
    parts = [p_ for p_ in parts if p_]
    # 在分句边界上切：块数最少，且各块字数尽量均匀（避免最后剩一小截一闪而过）
    n = len(parts); L = len(txt)
    ok = [[j == i_ + 1 or fits(''.join(parts[i_:j])) for j in range(n + 1)] for i_ in range(n + 1)]
    best = None
    for kc in range(1, n + 1):
        tgt = L / kc
        INF = float('inf'); dp = [[INF] * (n + 1) for _ in range(kc + 1)]; bk = [[0] * (n + 1) for _ in range(kc + 1)]
        dp[0][0] = 0
        for c in range(1, kc + 1):
            for j in range(1, n + 1):
                for i_ in range(j):
                    if dp[c - 1][i_] == INF or not ok[i_][j]: continue
                    v = dp[c - 1][i_] + (len(''.join(parts[i_:j])) - tgt) ** 2
                    if v < dp[c][j]: dp[c][j], bk[c][j] = v, i_
        if dp[kc][n] < INF:
            cuts, j = [], n
            for c in range(kc, 0, -1): cuts.append((bk[c][j], j)); j = bk[c][j]
            best = cuts[::-1]; break
    chunks = []
    for i_, j in best:
        chunks.append((len(''.join(parts[:i_])), ''.join(parts[i_:j])))
    # 起点时间，太短的块并入前一块
    out, lo = [], 0
    for cp, c in chunks:
        tt, lo = _seg_time(i, cp, lo)
        out.append([cp, c, tt])
    out[0][2] = S(i)
    merged = []
    for cp, c, tt in out:
        if merged and tt - merged[-1][2] < 1.3 and fits(merged[-1][1] + c):
            merged[-1][1] += c; continue
        merged.append([cp, c, tt])
    _SUBC[key] = [(m[2], m[1]) for m in merged]
    return _SUBC[key]


def subtitles(cv, t):
    segs = TL['segs']
    for k_, s in enumerate(segs):
        if s['id'] == 'tease': continue                 # 预告在片尾卡上单独排版
        end = s['start'] + s['dur'] + 0.2
        if k_ + 1 < len(segs): end = min(end, segs[k_ + 1]['start'] - 0.1)   # 句子首尾相接，下一条出现前 0.1 s 收掉，不叠字幕
        if t < s['start'] - 0.06 or t > end + 0.01: continue
        txt = s['text'].replace('——', '—')
        ch = sub_chunks(s['id'], txt)
        for j, (c0, ctext) in enumerate(ch):
            c1 = ch[j + 1][0] - 0.08 if j + 1 < len(ch) else end
            a = env(t, (c0 - 0.05) if j == 0 else c0, c1, 0.12 if j == 0 else 0.08, 0.18 if j + 1 == len(ch) else 0.08)
            if a <= 0.004: continue
            if HZ:                          # 横版：底部一行（最宽 1600），单个分句放不下才两行
                size, yc = 44, 1003
                lines = split_balanced(ctext, 'sans_med', size, 1600)
                if len(lines) > 1: size, yc = 40, 1000; lines = split_balanced(ctext, 'sans_med', size, 1640)
            else:
                size, yc = 44, 1530
                lines = split_balanced(ctext, 'sans_med', size, 920)
                if len(lines) > 2: size = 40; lines = split_balanced(ctext, 'sans_med', size, 960)
            n = len(lines)
            tw = max(text_size(l, 'sans_med', size)[0] for l in lines)
            sub_backing(cv, W / 2 - tw / 2 - 50, yc - n * size * 0.71 - 34, W / 2 + tw / 2 + 50, yc + n * size * 0.71 + 34, a)
            for i_, l in enumerate(lines):
                y = yc + (i_ - (n - 1) / 2) * size * 1.42
                cv.text(l, W / 2, y, size, 'sans_med', col=(0.97, 0.96, 0.93), a=a, shadow=0.85)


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


def chapter_card(cv, t):
    for cid, title, en in CHAPTERS:
        if title is None: continue
        t0 = CH[cid][0]; t1 = t0 + 2.25
        a = env(t, t0, t1, 0.2, 0.45)
        if a <= 0.004: continue
        p = (t - t0)
        num = '0' + str(int(cid[2]))
        cv.dim(1 - 0.9 * a)
        sc = 1 + 0.04 * p
        dy = -360 if HZ else 0          # 横版：整组上移到画面正中（y 150–700）
        cv.text(num, W / 2, 640 + dy, int(260 * sc), 'oswald', col=GOLD, a=a * 0.16, mode='add')
        cv.text(title, W / 2, 900 + dy, 78, 'serif_black', gold=True, a=a, reveal=eo(p / 0.7), glow=0.25)
        L = 300 * eo(p / 0.8)
        cv.line((W / 2 - L, 990 + dy), (W / 2 + L, 990 + dy), GOLD_D, a * 0.8, 2)
        cv.text(en, W / 2, 1040 + dy, 28, 'corm', col=GOLD, a=a * eo((p - 0.2) / 0.5), track=0.35)
        cv.text('第' + '一二三四五'[int(cid[2]) - 1] + '章', W / 2, 812 + dy, 30, 'sans_light', col=CREAM, a=a * 0.8, track=0.5)


# ------------------------------------------------------------------ 背景
CH_TINT = {  # (c1, c2, amt, rays)
    'hook': ((0.50, 0.06, 0.05), (0.45, 0.30, 0.10), 0.30, 0.25),
    'title': ((0.70, 0.10, 0.06), (0.60, 0.42, 0.14), 0.50, 0.7),
    'ch1': ((0.45, 0.30, 0.14), (0.40, 0.18, 0.08), 0.38, 0.45),
    'ch2': ((0.55, 0.08, 0.06), (0.50, 0.36, 0.12), 0.36, 0.5),
    'ch3': ((0.55, 0.40, 0.12), (0.45, 0.10, 0.06), 0.38, 0.55),
    'ch4': ((0.30, 0.05, 0.07), (0.12, 0.14, 0.25), 0.34, 0.2),
    'ch5': ((0.55, 0.42, 0.18), (0.50, 0.12, 0.08), 0.40, 0.6),
    'end': ((0.10, 0.20, 0.45), (0.50, 0.38, 0.14), 0.30, 0.3),
}


def chapter_at(t):
    for k in ['end', 'ch5', 'ch4', 'ch3', 'ch2', 'ch1', 'title']:
        if t >= CH[k][0]: return k
    return 'hook'


def background(t):
    k = chapter_at(t)
    order = ['hook', 'title', 'ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'end']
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



# ------------------------------------------------------------------ 图表：苹果股价（拆股调整，对数坐标）
def aapl_chart(cv, t, x0, x1, y0, y1, y_from=2016.0, y_to=2026.95, reveal=1.0, a=1.0, col=None, lw=3,
               show_axis=True, tip=True, lo=18.0, hi=480.0, ticks=(25, 50, 100, 200, 400), step_yr=2):
    if a <= 0.004: return None
    m = (AA_Y >= y_from) & (AA_Y <= y_to)
    Y, P = AA_Y[m], AA_P[m]
    xs = x0 + (Y - y_from) / (y_to - y_from) * (x1 - x0)
    ys = y1 - (np.log(P) - math.log(lo)) / (math.log(hi) - math.log(lo)) * (y1 - y0)
    n = max(2, int(len(xs) * cl(reveal)))
    step = max(1, n // 900)
    pts = np.vstack([np.stack([xs[:n:step], ys[:n:step]], 1), [xs[n - 1], ys[n - 1]]])
    if show_axis:
        for yr in range(int(math.ceil(y_from)), int(y_to) + 1, step_yr):
            xx = x0 + (yr - y_from) / (y_to - y_from) * (x1 - x0)
            cv.line((xx, y1 + 6), (xx, y1 + 16), DIM, a * 0.8, 1)
            cv.text(str(yr), xx, y1 + 38, 20, 'oswald', col=DIM, a=a * 0.9)
        for pv in ticks:
            yy = y1 - (math.log(pv) - math.log(lo)) / (math.log(hi) - math.log(lo)) * (y1 - y0)
            if y0 - 5 <= yy <= y1:
                cv.line((x0, yy), (x1, yy), (0.18, 0.18, 0.2), a * 0.6, 1)
                cv.text(f'${pv}', x0 - 12, yy, 18, 'oswald', col=DIM, a=a * 0.8, anchor='r')
    colr = CREAM if col is None else col
    cv.poly(pts, colr * 0.5, a * 0.45, lw + 6)
    cv.poly(pts, colr, a, lw)
    if tip: cv.glow_dot(pts[-1], 12 + 8 * beat_pulse(t), GOLD_L, a * 0.9)
    return pts[-1], (xs, ys)


def ax_y(v, y0, y1, lo=18.0, hi=480.0):
    return y1 - (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo)) * (y1 - y0)


def ax_x(yr, x0, x1, y_from=2016.0, y_to=2026.95):
    return x0 + (yr - y_from) / (y_to - y_from) * (x1 - x0)


def holdings_chart(cv, t, x0, x1, y0, y1, reveal=1.0, a=1.0, hl=None, y_from=2016.0, y_to=2026.95, vmax=1.1e9):
    """伯克希尔逐季持股（亿股）柱状图"""
    if a <= 0.004: return
    bw = (x1 - x0) / ((y_to - y_from) * 4) * 0.72
    n = len(HOLD)
    for v in (2e8, 5e8, 1e9):
        yy = y1 - (y1 - y0) * v / vmax
        cv.line((x0, yy), (x1, yy), (0.2, 0.2, 0.22), a * 0.5, 1)
        cv.text(f'{v / 1e8:.0f}亿股', x0 - 10, yy, 18, 'sans_light', col=DIM, a=a * 0.8, anchor='r')
    for k, (yy, sh_) in enumerate(HOLD):
        if k / n > reveal: break
        x = ax_x(yy, x0, x1, y_from, y_to)
        h = (y1 - y0) * sh_ / vmax
        col = GOLD * 0.75 if not (hl and hl(yy)) else RED
        cv.rect(x - bw / 2, y1 - h, x + bw / 2, y1, col, a * 0.9)
    for yr in range(2016, int(y_to) + 1, 2 if y_to - y_from > 5 else 1):
        if yr + 0.5 <= y_to: cv.text(str(yr), ax_x(yr + 0.5, x0, x1, y_from, y_to), y1 + 30, 20, 'oswald', col=DIM, a=a * 0.9)


def donut(cv, cx, cy, R, frac, a, col=GOLD, th=40, label=None, lsize=96):
    cv.arc((cx, cy), R, -math.pi / 2, 3 * math.pi / 2, (0.2, 0.2, 0.22), a, th)
    if frac > 0.002: cv.arc((cx, cy), R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac, col, a, th)
    if label: cv.text(label, cx, cy, lsize, 'sans_bold', gold=True, a=a, glow=0.25)


# ------------------------------------------------------------------ 分镜辅助
ORDER = [s['id'] for s in TL['segs']]
def nxt(i): return ORDER[ORDER.index(i) + 1] if ORDER.index(i) + 1 < len(ORDER) else None


def win(i, j=None, pre=0.3, post=0.12):
    """镜头从句子 i 发声前 pre 秒开始，到句子 j（缺省为下一句）发声后 post 秒结束"""
    j = j or nxt(i)
    t1 = S(j) + post if j else E(i) + 1.0
    return S(i) - pre, t1


def vseq(cv, t, items, t0, t1, a=1.0, xf=0.5):
    """多段素材按接近原速串接进同一个画窗（不把一个镜头拉慢撑满一整句）：
    items = [(素材名, 起始时刻, 其他参数 dict)]，相邻两段叠化 xf 秒"""
    import media as M
    for k, (name, ts, o) in enumerate(items):
        a0 = t0 if k == 0 else ts - xf / 2
        a1 = t1 if k == len(items) - 1 else items[k + 1][1] + xf / 2
        if not (a0 - 0.05 <= t <= a1 + 0.05): continue
        M.full(cv, name, t, a0, a1, a=a, fi=(0.6 if k == 0 else xf), fo=(xf if k < len(items) - 1 else 0.5), **o)


def big_num(cv, t, tw, txt, y, size=170, a=1.0, sub=None, sub_size=32, col=None, dur=0.45, x=None):
    x = CX if x is None else x
    k = eo((t - tw + 0.1) / dur)
    if k <= 0: return
    if col is None: cv.text(txt, x, y, size, 'sans_bold', gold=True, a=a * k, glow=0.3, scale=1.06 - 0.06 * k, shadow=0.7)
    else: cv.text(txt, x, y, size, 'sans_bold', col=col, a=a * k, glow=0.2, scale=1.06 - 0.06 * k, shadow=0.7)
    if sub: cv.text(sub, x, y + size * 0.62 + 10, sub_size, 'sans_light', col=CREAM, a=a * eo((t - tw - 0.4) / 0.5), shadow=0.7)


def headline(cv, txt, y, a, size=64, gold=True, col=None, k=1.0, x=None):
    x = CX if x is None else x
    if a * k <= 0.004: return
    if gold: cv.text(txt, x, y, size, 'serif_black', gold=True, a=a * k, glow=0.25, shadow=0.8)
    else: cv.text(txt, x, y, size, 'serif_black', col=col or CREAM, a=a * k, shadow=0.8)


def bars(cv, items, t, t0, a, x0=140, x1=940, base=1250, hmax=640, fmt=None, stagger=0.9, dur=1.2, label_size=28, num_size=44):
    """简单柱状对比：items = [(标签, 数值, 颜色, 出现时刻或 None)]"""
    vmax = max(v for _, v, _, _ in items)
    n = len(items); bw = (x1 - x0) / n * 0.55
    for k, (lab, v, col, tk) in enumerate(items):
        ts = t0 + k * stagger if tk is None else tk
        e = eexp((t - ts) / dur)
        if e <= 0: continue
        cx = x0 + (x1 - x0) * (k + 0.5) / n
        h = hmax * v / vmax * e
        cv.rect(cx - bw / 2, base - h, cx + bw / 2, base, col, a * 0.92, glow=0.12)
        cv.text(fmt(v * e) if fmt else f'{v * e:,.0f}', cx, base - h - num_size, num_size, 'sans_bold', col=CREAM, a=a * min(e * 2, 1), shadow=0.6)
        cv.text(lab, cx, base + 40, label_size, 'sans_light', col=GREY, a=a * min(e * 2, 1))


def duo(cv, t, left, right, a, title=None, y_title=430, base=1250, hmax=640, right_col=None):
    """两根柱子的对比（取代旧版三维柱）：left/right = (标签, 数值, 显示文本, 出现时刻)"""
    if a <= 0.004: return
    if right_col is not None: right_col = np.asarray(right_col, np.float32)
    if title: cv.text(title, CX, y_title, 40, 'sans_med', col=CREAM, a=a, shadow=0.8)
    vmax = max(left[1], right[1])
    for (lab, v, txt, ts), cx, col in ((left, CX - 220, GOLD * 0.8), (right, CX + 220, right_col if right_col is not None else GOLD)):
        e = eexp((t - ts) / 1.2)
        if e <= 0: continue
        h = hmax * v / vmax * e
        cv.rect(cx - 110, base - h, cx + 110, base, col * 0.85, a * 0.95, glow=0.15)
        cv.rect(cx - 110, base - h, cx - 96, base, col, a * 0.9)
        k = eo((t - ts - 0.5) / 0.5)
        if right_col is not None and cx > CX:
            cv.text(txt, cx, base - h - 60, 72, 'sans_bold', col=right_col, a=a * k, glow=0.25, shadow=0.8)
        else:
            cv.text(txt, cx, base - h - 60, 72, 'sans_bold', gold=True, a=a * k, glow=0.3, shadow=0.8)
        cv.text(lab, cx, base + 44, 32, 'sans_med', col=CREAM, a=a * min(1, e * 2), shadow=0.8)


# ------------------------------------------------------------------ 冲印照片：小尺寸的新闻老照片做成带白边的相片（轻微倾斜、缓慢推近、投影）
_prints = {}
def print_photo(cv, name, t, t0, t1, cx, cy, h, a=1.0, tilt=0.0, cap=None):
    import media as M
    al = env(t, t0, t1, 0.5, 0.4) * a
    if al <= 0.004: return
    if cv.T != I3:
        (cx, cy), k = cv.P(cx, cy), cv.T[0]
        with screen(cv):
            return print_photo(cv, name, t, t0, t1, cx, cy, int(h * k), a, tilt, cap)
    key = (name, h)
    if key not in _prints:
        src = M.img(name)
        if src is None: _prints[key] = None
        else:
            w = int(round(src.shape[1] * h / src.shape[0]))
            im = cv2.resize(src, (w, h), interpolation=cv2.INTER_LANCZOS4)
            im = np.clip(im + 0.55 * (im - cv2.GaussianBlur(im, (0, 0), 1.6)), 0, 1)          # 放大后轻度锐化
            im = np.clip((im - 0.5) * 1.05 + 0.5, 0, 1)
            b = 16
            card = np.ones((h + 2 * b, w + 2 * b, 3), np.float32) * np.float32([0.94, 0.92, 0.87])
            card[b:b + h, b:b + w] = im
            _prints[key] = card
    card = _prints[key]
    if card is None: return
    p = eio((t - t0) / max(t1 - t0, 1e-3))
    s = lerp(1.0, 1.04, p) * (0.97 + 0.03 * eo((t - t0) / 0.6))
    ch, cw = card.shape[:2]
    txt = ((cap + ' · ') if cap else '') + M.credit_text(name)
    if cv.dry:
        cv.mark((cx - cw * s / 2, cy - ch * s / 2, cx + cw * s / 2, cy + ch * s / 2), al)
        cv.text(txt, cx, cy + ch * s / 2 + 42, 20, 'sans_light', col=(0.66, 0.64, 0.6), a=al * 0.95)
        return
    D = int(math.hypot(ch, cw) * 1.1) + 40
    Mx = cv2.getRotationMatrix2D((cw / 2, ch / 2), tilt, s); Mx[0, 2] += D / 2 - cw / 2; Mx[1, 2] += D / 2 - ch / 2
    rgb = cv2.warpAffine(card, Mx, (D, D), flags=cv2.INTER_LINEAR)
    alp = cv2.warpAffine(np.ones((ch, cw), np.float32), Mx, (D, D), flags=cv2.INTER_LINEAR)
    x0, y0 = cx - D / 2, cy - D / 2
    sh_ = cv2.GaussianBlur(alp, (0, 0), 16) * 0.65 * al
    cv.img_mul(1 - sh_, x0 + 8, y0 + 18)
    ys, xs = np.nonzero(alp > 0.004)                       # 旋转画布按照片实际范围裁切（版式审查按这个外框算）
    ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cv.over(rgb[ya:yb, xa:xb], alp[ya:yb, xa:xb] * al, x0 + xa, y0 + ya)
    cv.text(txt, cx, cy + ch * s / 2 + 42, 20, 'sans_light', col=(0.66, 0.64, 0.6), a=al * 0.95)


# ------------------------------------------------------------------ 镜头：开场
def shot_hook(cv, t):
    import media as M
    # ---- 0 → h1：黑场中的金线心跳
    a0 = env(t, 0, S('h1') + 0.4, 0.0, 0.4)
    if a0 > 0:
      with at(cv, (0, 760, 1080, 1160), (0, 340, 1920, 740), s=1):
        L = 420 * eo(t / 1.1)
        hb = math.exp(-max(t - 0.25, 0) * 6) * (t >= 0.25)
        cv.line((CX - L, 960), (CX + L, 960), GOLD, a0 * (0.5 + 0.5 * hb), 2)
        cv.glow_dot((CX, 960), 30 + 40 * hb, GOLD, a0 * 0.6)
    # ---- h1：“2026年11月27日，苹果收盘创下历史新高，市值约5.2万亿美元。” 十年股价一路走到历史新高
    t0, t1 = S('h1') - 0.25, S('h2') + 0.05
    a = env(t, t0, t1, 0.35, 0.5)
    if a > 0:
        t_ath = WT('h1', '历史新高')
        p = eio5((t - t0) / (t_ath + 0.25 - t0))
        # 横版：股价线占左侧 2/3，右栏放日期、收盘价与市值；竖版：线在中部，价格在上方，市值在下方
        cx0, cx1, cy0, cy1 = HV((130, 990, 640, 1220), (150, 1150, 250, 800))
        kx, ky = HV((130, 300), (150, 170))
        chx, chy = HV((250, 420), (1530, 780))
        px, yd, yp, yn, ym = HV((CX + 130, 380, 490, 600, 1305), (1530, 300, 410, 510, 640))
        r = aapl_chart(cv, t, cx0, cx1, cy0, cy1, reveal=0.02 + 0.98 * p, a=a, col=CREAM, y_to=2026.95)
        cv.text('AAPL', kx, ky, 40, 'oswald', col=CREAM, a=a, anchor='l', track=0.1)
        cv.text('APPLE INC. · NASDAQ', kx + 110, ky + 2, 22, 'corm', col=GREY, a=a, anchor='l', track=0.12)
        ath = env(t, t_ath, t1, 0.18, 0.4)
        flash = math.exp(-max(t - t_ath, 0) * 3.5) * (t >= t_ath)
        if ath > 0:
            chip(cv, '历史新高', chx, chy, 40, ath, col=GOLD)
            if r:
                cv.glow_dot(r[0], 50 + 70 * flash, GOLD, ath * (0.35 + 0.45 * flash))
        kp = eo((t - S('h1') + 0.1) / 0.5)
        if kp > 0:
            cv.text('2026.11.27', px, yd, 48, 'oswald', col=GOLD_L, a=a * kp, track=0.08)
            kq = eo((t - t_ath + 0.2) / 0.4)
            cv.text('$358.54', px, yp, 140, 'sans_bold', gold=True, a=a * kq, glow=0.35, scale=1.1 - 0.1 * kq)
            cv.text('收盘价 · 历史最高收盘', px, yn, 26, 'sans_light', col=GREY, a=a * kq)
        km = eo((t - WT('h1', '市值') + 0.1) / 0.5)
        if km > 0:
            cv.text('市值 ≈ $5.2 万亿', px if HZ else CX, ym, 72, 'serif_black', gold=True, a=a * km, glow=0.3, scale=1.05 - 0.05 * km)
        source(cv, '数据：Yahoo Finance 日线（拆股调整）；市值按苹果 2026 财年末流通股数推算', a * 0.9)
    # ---- h2：“四天后，12月1日，伯克希尔宣布：沃伦·巴菲特安详离世，享年96岁。” 黑白照片缓慢推近，画面安静
    t0, t1 = S('h2') - 0.05, S('h3') + 0.2
    a = env(t, t0, t1, 0.6, 0.5)
    if a > 0:
        p = t - t0
        with at(cv, (160, 190, 920, 1090), LB):
            photo(cv, 'buffett_2015', t, t0, t1, CX, 640, 760, 900, z0=1.02, z1=1.10, mode='bw', fi=0.8, fo=0.5, focus=(0.5, 0.35))
        with at(cv, (40, 1110, 1040, 1350), RB):
            cv.text('沃伦·巴菲特', CX, 1160, 64, 'serif_black', col=CREAM, a=a * eo((p - 0.6) / 0.8))
            cv.text('1930 – 2026', CX, 1250, 56, 'oswald', col=GOLD_L, a=a * eo((p - 1.0) / 0.8), track=0.12)
            cv.text('2026 年 12 月 1 日 · 伯克希尔公告：安详离世，享年 96 岁', CX, 1325, 28, 'sans_light', col=GREY, a=a * eo((p - 1.6) / 0.8))
        source(cv, '资料：伯克希尔公告（2026-12-01）· 照片：美国国际贸易管理局（2015，公有领域）', a)
    # ---- h3：最新持仓 2.28 亿股（仍是第一大）；最多时超过 10 亿股
    t0, t1 = S('h3') - 0.15, S('h4') + 0.1
    a = env(t, t0, t1, 0.35, 0.35)
    if a > 0:
        with at(cv, (60, 360, 1020, 1340), (330, 135, 1590, 885)):
            cv.text('伯克希尔持有的苹果股票', CX, 420, 40, 'sans_med', col=CREAM, a=a)
            base = 1230
            t_now = min(WT('h3', '2.28亿股') - 0.3, S('h3') + 0.5)
            k2 = eexp((t - t_now) / 0.9)
            if k2 > 0:
                h2_ = 700 * 0.2279 * k2
                cv.rect(640, base - h2_, 860, base, GOLD, a, glow=0.15)
                cv.text('2.28亿股', 750, base - h2_ - 50, 50, 'sans_bold', col=CREAM, a=a * k2)
                cv.text('2026 年 9 月底', 750, base + 40, 28, 'sans_light', col=GREY, a=a * k2)
                chip(cv, '仍是第一大持仓', 750, base + 100, 28, a * eo((t - WT('h3', '第一大') + 0.1) / 0.5), col=GOLD)
            t_pk = WT('h3', '最多的时候') - 0.2
            k1 = eexp((t - t_pk) / 1.0)
            if k1 > 0:
                h1_ = 700 * 1.0099 * k1
                cv.rect(220, base - h1_, 440, base, GOLD * 0.55, a, glow=0.1)
                cv.text('超过 10 亿股', 330, base - h1_ - 50, 50, 'sans_bold', col=CREAM, a=a * k1)
                cv.text('2018 年 9 月底 · 最多时', 330, base + 40, 28, 'sans_light', col=GREY, a=a * k1)
        source(cv, '资料：伯克希尔 13F 持仓报告（按 2020 年 1 拆 4 调整）', a)
    # ---- h4 前半：2023 年 9 月底 9.16 亿股 → 卖掉约四分之三，套现约 1340 亿美元
    t_if = WT('h4', '假如')
    t0, t1 = S('h4') - 0.15, t_if + 0.1
    a = env(t, t0, t1, 0.35, 0.3)
    if a > 0:
        p = t - t0
        tq = WT('h4', '四分之三') - t0
        rng = np.random.default_rng(4)
        order = rng.permutation(100)
        with at(cv, (150, 300, 930, 1240), LB):
            cv.text('2023 年 9 月底 · 约 9.16 亿股', CX, 360, 40, 'sans_med', col=CREAM, a=a)
            for i in range(100):
                cx = 190 + (i % 10) * 78; cy = 500 + (i // 10) * 78
                sold = order[i] < 75
                k = eo((p - tq - order[i] * 0.012) / 0.5) if sold else 0
                col = GOLD if not sold else lerp(GOLD, RED, min(k * 2, 1))
                cv.rrect(cx - 28, cy - 28, cx + 28, cy + 28, 8, col * (0.9 - 0.65 * k), a * (1 - 0.55 * k))
        with at(cv, (40, 1240, 1040, 1420), RB):
            cv.text('卖出约 3/4', CX, 1262, 40, 'sans_med', col=(1.0, 0.5, 0.45), a=a * eo((p - tq) / 0.5))
            k3 = eo((t - WT('h4', '1340亿') + 0.2) / 0.5)
            if k3 > 0:
                cv.text('套现 ≈ $1340亿', CX, 1332, 72, 'serif_black', gold=True, a=a * k3, glow=0.3)
        source(cv, '资料：伯克希尔 13F；套现金额按各季度减持股数 × 季度日均价估算（税前）', a)
    # ---- h4 后半：假如一股不卖 → 如今约 3170 亿
    t0, t1 = t_if - 0.15, S('h6') + 0.1
    a = env(t, t0, t1, 0.35, 0.35)
    if a > 0:
        p = t - t0
        with at(cv, (40, 480, 1040, 1060), (0, 190, 1920, 860), s=1):
            cv.text('假如一股不卖', CX, 560, 48, 'sans_med', col=CREAM, a=a)
            tv = WT('h4', '3170亿'); tv0 = WT('h4', '这些股票')
            k = eo((t - tv0 + 0.1) / 0.4)
            if k > 0:
                v = counter(1340, 3170, t, tv0, tv - tv0 + 0.4, lambda v: f'${v:,.0f}亿')
                cv.text(v, CX, 800, 200, 'sans_bold', gold=True, a=a * k, glow=0.35, scale=0.94 + 0.06 * k)
            cv.text('9.16 亿股 × $345.87（2026-12-04 收盘）', CX, 1000, 30, 'sans_light', col=GREY, a=a * eo((t - tv0 - 0.4) / 0.5))
    # ---- h6：“他为什么要卖？卖错了吗？”
    t0, t1 = S('h6') - 0.25, CH['title'][0] + 0.1
    a = env(t, t0, t1, 0.5, 0.15)
    if a > 0:
        with winbox(cv):
            M.frame(cv, 'x_bwbi_a', t, t0, t1, z0=1.0, z1=1.06, a=a, fi=0.5, fo=0.15, credit=False)
        with lowbox(cv, 900, 1300):
            k = eo((t - WT('h6', '为什么') + 0.1) / 0.5)
            cv.text('他为什么要卖？', CX, 1010, 80, 'serif_black', col=CREAM, a=a * k, shadow=0.8)
            k2 = eo((t - WT('h6', '卖错了吗') + 0.1) / 0.5)
            cv.text('卖错了吗？', CX, 1170, 110, 'serif_black', gold=True, a=a * k2, shadow=0.8, glow=0.3, scale=1.06 - 0.06 * k2)
        sink = eio((t - E('h6') - 0.2) / 1.0)
        if sink > 0: cv.dim(1 - 0.4 * sink)


# ------------------------------------------------------------------ 标题：苹果官方 logo（Wikimedia 公有领域矢量图，商标归 Apple Inc.）
_alog = {}
def apple_logo(cv, t, cx, cy, hgt, a, sweep_t0=0.0, scale=1.0):
    if a <= 0.004: return
    h = int(hgt * scale)
    if cv.dry:
        cv.mark((cx - h * 0.42, cy - h / 2, cx + h * 0.42, cy + h / 2), a); return
    if h not in _alog:
        m = cv2.imread(os.path.join(ROOT, 'assets', 'media', 'apple_logo_alpha.png'), 0).astype(np.float32) / 255
        w = int(m.shape[1] * h / m.shape[0]); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        base = 0.93 - 0.32 * yy + 0.06 * np.cos((xx - 0.35) * 3.0)              # 银色金属：上亮下暗，带一点横向起伏
        rgb = np.stack([base * 0.97, base * 0.98, base * 1.02], -1)
        _alog[h] = (m, np.clip(rgb, 0, 1))
    m, rgb = _alog[h]
    hh, ww = m.shape
    x0, y0 = cx - ww / 2, cy - hh / 2
    halo = cv2.GaussianBlur(np.pad(m, 80), (0, 0), 40) * 0.55 * a
    cv.add(np.array([0.85, 0.9, 1.0], np.float32), halo, x0 - 80, y0 - 80, glow=0.6)
    col = rgb.copy()
    u = (t - sweep_t0) / 1.2
    if 0 <= u <= 1:                                                              # 斜向流光扫过
        xs = np.arange(ww)[None, :] + np.arange(hh)[:, None] * 0.5
        pos = -200 + u * (ww + 500)
        col = np.clip(col + np.exp(-((xs - pos) / 60) ** 2)[..., None] * 0.55, 0, 1.3)
    cv.over(col, m * a, x0, y0)
    cv._glow(col, m * a * 0.15, x0, y0)


def shot_title(cv, t):
    t0, t1 = CH['title'][0], CH['ch1'][0] + 0.6
    a = env(t, t0, t1, 0.02, 0.6)
    if a <= 0: return
    p = t - t0
    flash = math.exp(-p * 5.0)
    lc, lh = HV(((CX, 740), 560), ((520, 520), 520))       # 横版：logo 在左，片名在右栏
    with screen(cv):
        apple_logo(cv, t, lc[0], lc[1], lh, a * eo(p / 0.35), sweep_t0=t0 + 0.45, scale=1.06 - 0.06 * eo(p / 0.8))
        R = 60 + p * 900
        cv.circle(lc, R, GOLD, a * math.exp(-p * 2.2) * 0.8, 3)
        cv.glow_dot(lc, 220 * HV(1, 0.8), GOLD, a * flash * 0.9)
    with at(cv, (40, 1150, 1040, 1580), (990, 250, 1840, 770)):
        k = eo((p - 0.15) / 0.6)
        cv.text('十年苹果', CX, 1260, 170, 'serif_black', gold=True, a=a * k, glow=0.3, scale=1.08 - 0.08 * k)
        cv.text('巴菲特为什么卖掉了大半', CX, 1430, 60, 'serif_semi', col=CREAM, a=a * eo((p - 0.5) / 0.6))
        cv.text('TEN YEARS OF APPLE', CX, 1530, 26, 'corm', col=GOLD, a=a * eo((p - 1.0) / 0.6), track=0.35)


# ------------------------------------------------------------------ 片尾：粒子汇聚成官方 logo
_end = {}
TEASE_L1, TEASE_L2 = '日本五大商社', '巴菲特为什么在东京下注？'
TEASE_Y1, TEASE_Y2 = 735, 845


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
        tx = xs[idx] - 150 + CX + rng.normal(0, 0.6, n); ty = ys[idx] - 150 + 760 + rng.normal(0, 0.6, n)
        col = rgb[ys[idx], xs[idx]]
        p1 = text_points(TEASE_L1, 'serif_black', 76, CX, TEASE_Y1)
        p2 = text_points(TEASE_L2, 'serif_semi', 54, CX, TEASE_Y2)
        px = np.concatenate([p1[0], p2[0]]); py = np.concatenate([p1[1], p2[1]])
        k = rng.choice(len(px), n, replace=len(px) < n)
        sx = px[k] + rng.normal(0, 0.8, n); sy = py[k] + rng.normal(0, 0.8, n)
        delay = rng.uniform(0, 0.35, n); swirl = rng.uniform(-1.0, 1.0, n)
        _end['pts'] = (tx, ty, sx, sy, col, delay, swirl)
    return _end['pts']


def shot_end(cv, t):
    """片尾：下期预告 → 预告文字化作金色粒子，以官方 logo 透明通道为目标汇聚 → 原始 logo（重拍）
    → 金色「巴芒价值」+「BUFFETT · MUNGER」扫光 → 细金线 → 小字关注语 → 整体淡出（角标保留到最后）"""
    t0 = CH['end'][0]
    hit = MP['hits']['logo']
    if t < t0 - 0.6: return
    with at(cv, (0, 560, 1080, 1340), (0, 150, 1920, 890), s=0.9):      # 横版：整组居中
        _shot_end(cv, t, t0, hit)


def _shot_end(cv, t, t0, hit):
    cx, cy = CX, 760
    ts = SEG['tease']['start']
    t_dis = hit - MP.get('dissolve', 1.5)
    ka = env(t, ts - 0.05, t_dis + 0.15, 0.6, 0.45)
    if ka > 0.004:
        chip(cv, '下期预告', CX, 615, 26, ka, col=GOLD)
        cv.text(TEASE_L1, CX, TEASE_Y1, 76, 'serif_black', gold=True, a=ka, shadow=0.6, glow=0.12)
        k2 = eo((t - WT('tease', '巴菲特为什么') + 0.3) / 0.5)
        cv.text(TEASE_L2, CX, TEASE_Y2, 54, 'serif_semi', col=CREAM, a=ka * k2, shadow=0.6)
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
    la = eo((t - hit + 0.15) / 0.5)
    if la > 0:
        if cv.dry: cv.mark((cx - 160, cy - 160, cx + 160, cy + 160), la)
        else:
            rgb, al = logo(300)
            sc = 1 + 0.06 * (1 - eo((t - hit) / 1.2))
            s = int(300 * sc)
            rgb2 = cv2.resize(rgb * al[..., None], (s, s), interpolation=cv2.INTER_AREA)
            al2 = cv2.resize(al, (s, s), interpolation=cv2.INTER_AREA)
            rgbn = np.where(al2[..., None] > 1e-4, rgb2 / np.maximum(al2[..., None], 1e-4), 0)
            pad = 100
            halo = cv2.GaussianBlur(np.pad(al2, pad), (0, 0), 30) * 0.35 * la
            cv.add(np.array([110, 175, 255], np.float32) / 255, halo, cx - s / 2 - pad, cy - s / 2 - pad)
            cv.over(rgbn, al2 * la, cx - s / 2, cy - s / 2)
            cv.glow_dot((cx, cy), 200, BLUE, la * math.exp(-max(t - hit, 0) * 2.5) * 0.8)
    ta = eo((t - hit - 0.25) / 0.6)
    if ta > 0:
        brand_title(cv, t, ta, hit + 1.0)
    la2 = eo((t - hit - 1.4) / 0.8)
    if la2 > 0:
        Lw = 300 * la2
        cv.line((CX - Lw, 1238), (CX + Lw, 1238), GOLD_D, la2, 2)
        cv.glow_dot((CX - Lw, 1238), 6, GOLD_L, la2 * 0.8); cv.glow_dot((CX + Lw, 1238), 6, GOLD_L, la2 * 0.8)
        fa = eo((t - hit - 1.9) / 0.7)
        if fa > 0:
            gold_line_text(cv, t, '关注「巴芒价值」，传承大师智慧，领悟投资真谛', CX, 1300, 36, fa, hit + 2.7)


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
    y1 = 1040
    x1 = CX - m1.shape[1] / 2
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
    cv.over(np.array(SUB_GOLD, np.float32) / 255, m2 * a, CX - m2.shape[1] / 2, sy)




