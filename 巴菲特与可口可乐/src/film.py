"""《38年，一股未卖——巴菲特与可口可乐》渲染入口。

python3 src/film.py WORK frame 12.5s,40s out_#.jpg   # 渲染单帧（调试；# 替换为时间）
python3 src/film.py WORK chunk 0 900 seg0.mp4         # 渲染帧区间（同时写 seg0_h.mp4 横版）
python3 src/film.py WORK hframe 12.5s out_#.jpg        # 横版单帧
第二版（按第二季标准）：一次渲染同时输出竖版（1080×1920）和横版（1920×1080）。
"""
import sys, os, subprocess, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *          # noqa
# ------------------------------------------------------------------ 章节镜头（见 film_ch*.py）
from film_ch1 import shot_ch1
from film_ch2 import shot_ch2
from film_ch3 import shot_ch3
from film_ch4 import shot_ch4
from film_ch5 import shot_ch5


def render(i):
    t = i / FPS
    cv = Canvas(t, background(t))
    if t < CH['title'][0] + 0.1: shot_hook(cv, t)
    if CH['title'][0] - 0.1 <= t < CH['ch1'][0] + 0.8: shot_title(cv, t)
    if CH['ch1'][0] <= t < CH['ch2'][0] + 0.8: shot_ch1(cv, t)
    if CH['ch2'][0] <= t < CH['ch3'][0] + 0.8: shot_ch2(cv, t)
    if CH['ch3'][0] <= t < CH['ch4'][0] + 0.8: shot_ch3(cv, t)
    if CH['ch4'][0] <= t < CH['ch5'][0] + 0.8: shot_ch4(cv, t)
    if CH['ch5'][0] <= t < CH['end'][0] + 0.8: shot_ch5(cv, t)
    if t >= CH['end'][0] - 0.6: shot_end(cv, t)
    # 镜头呼吸：极缓的推拉与漂移，让静态排版也有摄影机的生命感（字幕/角标不受影响）
    z = 1.012 + 0.012 * math.sin(t * 0.37)
    dx, dy = 6 * math.sin(t * 0.23), 8 * math.sin(t * 0.29 + 1)
    M = np.array([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]], np.float32)
    cv.img = cv2.warpAffine(cv.img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    cv.glow = cv2.warpAffine(cv.glow, M, (W, H), flags=cv2.INTER_LINEAR)
    if cv.U.any(): cv.U = cv2.warpAffine(cv.U, M, (W, H), flags=cv2.INTER_LINEAR)
    chapter_card(cv, t)
    fade = 1.0
    if t > TOTAL - 1.8: fade = eio((TOTAL - t) / 1.8)          # 整体淡出（含角标）
    if t < 0.4: fade = eio(t / 0.4)
    snap = _Snap(cv) if WANT_H else None                       # 横版用的内容层（不含章节标签、字幕、角标）
    chapter_label(cv, t)
    subtitles(cv, t)
    vert = finish(cv, i, bloom_k=1.0, fade=fade)
    if not WANT_H: return vert
    return vert, landscape(snap, t, i, fade)


# ------------------------------------------------------------------ 横版（1920×1080）
# 不是把竖版裁切或加黑边：同一帧的内容层重新排版——
#   · 本片的画面几乎都是整屏的图表与三维动画：竖版内容区（y 100–1450）整块居中，四周铺同一帧放大、虚化、压暗的氛围底；
#   · 片名、章节卡、片尾 logo：取更高的一块（y 150–1700，含片名与品牌字）居中；两种排版之间先淡出、再淡入；
#   · 字幕移到底部、章节标签移到左上、角标在右上，按横版重新排。
WANT_H = os.environ.get('NO_H') is None
HW, HH = 1920, 1080
_HUD_H = None
_LASTV = [None]
from script import CHAPTERS


class _Snap:
    def __init__(self, cv):
        self.t = cv.t; self.img = cv.img.copy(); self.glow = cv.glow.copy(); self.U = cv.U.copy(); self.post = []


def _cards():
    sp = [(CH['title'][0] - 0.35, CH['ch1'][0] + 0.2)]
    for cid, title, en in CHAPTERS:
        if title is None: continue
        sp.append((CH[cid][0] - 0.25, CH[cid][0] + 1.9))
    sp.append((CH['end'][0] - 0.3, TOTAL + 1))
    return sp


CARDS = _cards()


def _card_w(t):
    return max([env(t, a, b, 0.45, 0.45) for a, b in CARDS] + [0.0])


def _feather(h, w, f=40):
    y = np.minimum(np.arange(h) + 1, np.arange(h)[::-1] + 1)[:, None] / f
    x = np.minimum(np.arange(w) + 1, np.arange(w)[::-1] + 1)[None, :] / f
    return np.clip(np.minimum(y, x), 0, 1).astype(np.float32)


def _paste(dst, src, x0, y0, a):
    h, w = src.shape[:2]
    m = (_feather(h, w) * a)[..., None]
    reg = dst[y0:y0 + h, x0:x0 + w]
    reg *= 1 - m; reg += src * m


def _block(v, y0, y1, scale):
    blk = v[y0:y1]; h, w = blk.shape[:2]
    return cv2.resize(blk, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)


def _overlay(t):
    oc = Canvas(t, None)
    subtitles(oc, t); chapter_label(oc, t)
    return np.clip(oc.img, 0, 1)


def _put(out, src, X0, Y0, gain=1.4, shade=0.0):
    al = np.clip(src.max(2) * gain, 0, 1)
    if al.max() < 0.02: return
    h, w = al.shape
    reg = out[Y0:Y0 + h, X0:X0 + w]
    if shade > 0:
        bk = cv2.GaussianBlur(cv2.dilate(al, np.ones((15, 15), np.uint8)), (0, 0), 10) * shade
        reg *= (1 - bk)[..., None]
    reg *= (1 - al)[..., None]; reg += src * al[..., None] / np.maximum(al[..., None], 1e-3) * al[..., None]


HLAY = json.load(open(os.path.join(WORK, 'hlayout.json'))) if os.path.exists(os.path.join(WORK, 'hlayout.json')) else {}
HLAY_FIX = {'s11': 'single'}          # 人工校正：1988 年两个圆环与下方标签是一体的，不拆
for _k, _m in HLAY_FIX.items():
    if _k in HLAY and _m == 'single':
        _b = HLAY[_k]; HLAY[_k] = {k: v for k, v in _b.items() if k in ('header', 'footer')}
        HLAY[_k].update(mode='single', box=[_b.get('top', _b.get('box'))[0], _b.get('bot', _b.get('box'))[1]])
from script import LINES as _LN
_LSTART = [(SEG[l[0]]['start'] - 0.35, l[0]) for l in _LN]


def _active_line(t):
    """当前句与上一句、交叉淡化权重（0..1）"""
    cur, prev, ts = _LSTART[0][1], None, -1e9
    for k, (st, lid) in enumerate(_LSTART):
        if t >= st: cur, ts = lid, st; prev = _LSTART[k - 1][1] if k else None
    return cur, prev, cl((t - ts) / 0.5)


def _fit(blk, maxw, maxh, up=1.25):
    h, w = blk.shape[:2]
    sc = min(maxw / w, maxh / h, up)
    return cv2.resize(blk, (max(int(w * sc), 1), max(int(h * sc), 1)), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)


def _compose(dst, v, L):
    """横版主体：上方页眉条 + 两栏（或一整块放大居中）+ 下方出处。区域：页眉 y 40–130，主体 y 130–905，出处 y 905–960（字幕在 965 以下）"""
    if L is None: L = dict(mode='single', box=[110, 1440])
    y_top, y_bot = 130, 905
    if 'header' in L:
        hb = _fit(v[L['header'][0]:L['header'][1]], 1500, 90, up=1.0)
        _paste(dst, hb, (HW - hb.shape[1]) // 2, 120 - hb.shape[0] // 2 - 10, 1.0)
        y_top = 175
    if 'footer' in L:
        fb_ = _fit(v[L['footer'][0]:L['footer'][1]], 1700, 50, up=0.8)
        _paste(dst, fb_, (HW - fb_.shape[1]) // 2, 908, 1.0)
    ah = y_bot - y_top
    if L['mode'] == 'split':
        A = _fit(v[L['top'][0]:L['top'][1]], 900, ah); B = _fit(v[L['bot'][0]:L['bot'][1]], 900, ah)
        _paste(dst, A, 60 + (900 - A.shape[1]) // 2, y_top + (ah - A.shape[0]) // 2, 1.0)
        _paste(dst, B, 960 + (900 - B.shape[1]) // 2, y_top + (ah - B.shape[0]) // 2, 1.0)
    else:
        C_ = _fit(v[L['box'][0]:L['box'][1]], 1500, ah)
        _paste(dst, C_, (HW - C_.shape[1]) // 2, y_top + (ah - C_.shape[0]) // 2, 1.0)


def landscape(snap, t, i, fade):
    global _HUD_H
    v = np.clip(np.nan_to_num(finish(snap, i, bloom_k=1.0, fade=1.0, hud_alpha=0.0).astype(np.float32) / 255), 0, 1)
    _LASTV[0] = v
    out = np.zeros((HH, HW, 3), np.float32)
    small = cv2.resize(v[300:1500], (96, 54), interpolation=cv2.INTER_AREA)
    out[:] = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.0), (HW, HH), interpolation=cv2.INTER_LINEAR) * 0.42
    wc = _card_w(t)
    a_body = cl(1 - 2 * wc); a_card = cl(2 * wc - 1)
    if a_body > 0.001:
        # 第三版：按句取版面（src/hlayout.py → WORK/hlayout.json）；句与句交界 0.5 s 内两种版面交叉淡化
        lid, prev, w_ = _active_line(t)
        blk = np.zeros_like(out)
        if prev is not None and w_ < 1 and HLAY.get(prev) != HLAY.get(lid):
            # 版面变化时先淡出、再淡入（不叠化，免得同一帧的两种排法叠出重影）
            if w_ < 0.5: _compose(blk, v, HLAY.get(prev)); blk *= 0.35 + 0.65 * (1 - eio(w_ * 2))       # 不压到全黑（不掉黑）
            else: _compose(blk, v, HLAY.get(lid)); blk *= 0.35 + 0.65 * eio(w_ * 2 - 1)
        else:
            _compose(blk, v, HLAY.get(lid))
        m = (blk.max(2, keepdims=True) > 0.002).astype(np.float32)
        out[:] = out * (1 - m * a_body) + blk * a_body
    if a_card > 0.001:
        C_ = _block(v, 150, 1700, 0.62)                       # 片名、章节卡、片尾
        _paste(out, C_, (HW - C_.shape[1]) // 2, 50, a_card)
    ol = _overlay(t)
    sub = ol[1420:1650]                                       # 字幕（竖版中心 y=1530）→ 横版底部
    al = sub.max(2)
    ys, xs = np.nonzero(al > 0.02)
    if len(xs):
        x0s, x1s = max(xs.min() - 30, 0), min(xs.max() + 30, W); y0s, y1s = max(ys.min() - 16, 0), min(ys.max() + 16, sub.shape[0])
        blk = cv2.resize(sub[y0s:y1s, x0s:x1s], (int((x1s - x0s) * 0.82), int((y1s - y0s) * 0.82)), interpolation=cv2.INTER_AREA)
        _put(out, blk, (HW - blk.shape[1]) // 2, HH - 18 - blk.shape[0], shade=0.55)
    lab = ol[30:100, 0:700]                                   # 章节标签（左上）
    _put(out, cv2.resize(lab, (int(700 * 0.9), int(70 * 0.9)), interpolation=cv2.INTER_AREA), 30, 30, gain=1.6)
    out *= fade
    if _HUD_H is None:
        from brand import Hud
        _HUD_H = Hud(scale=1.0, frame_w=HW)
    _HUD_H.draw(out, t, alpha=fade)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[2]
    if mode in ('frame', 'hframe'):
        for k in sys.argv[3].split(','):
            fi = int(round(float(k.rstrip('s')) * FPS)) if k.endswith('s') else int(k)
            out = render(fi)
            if isinstance(out, tuple): out = out[0] if mode == 'frame' else out[1]
            path = sys.argv[4].replace('#', k)
            cv2.imwrite(path, out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif mode == 'chunk':
        a, b, path = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        b = min(b, NFRAMES)
        def enc(p, w, h):
            return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                     '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast',
                                     '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', p], stdin=subprocess.PIPE)
        pv = enc(path, W, H); ph = enc(path[:-4] + '_h.mp4', HW, HH) if WANT_H else None
        for i in range(a, b):
            out = render(i)
            if isinstance(out, tuple):
                pv.stdin.write(out[0].tobytes()); ph.stdin.write(out[1].tobytes())
            else: pv.stdin.write(out.tobytes())
            if (i - a) % 150 == 0: print(path, i, flush=True)
        pv.stdin.close(); pv.wait()
        if ph: ph.stdin.close(); ph.wait()
