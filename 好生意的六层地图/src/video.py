"""渲染入口：背景（星云 + 星尘 + 透视网格）、章节场景、重拍特效、字幕、章节标签、进度条、品牌角标、片尾。

python3 src/video.py frame 秒 out.png
python3 src/video.py sheet out.png 秒1 秒2 ...        （拼图预览）
python3 src/video.py chunk 起帧 止帧 out.mp4          （渲染一段，无声）
"""
import json, math, os, sys, subprocess
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, '..', 'brand'))
from engine import *
from widgets import LAYERS, shock, burst, stack
import scenes
from brand import Hud, load_logo

WORK = os.environ.get('WORK', os.path.join(ROOT, 'work'))
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
CH = TL['chapters']; ORDER = TL['order']; OUTRO = TL['outro']; DUR = TL['dur']
NFR = int(DUR * FPS)
HUD = Hud()
from script import CHAPTERS
CHCOL = {c['key']: C(*c['col']) for c in CHAPTERS}
CHTAG = {c['key']: c['tag'] for c in CHAPTERS}


class K:
    def __init__(self, k):
        d = CH[k]; self.k = k
        self.hit, self.vo, self.dur, self.cues = d['hit'], d['vo'], d['dur'], d['cues']
        self.next = d['next'] if d['next'] is not None else DUR
        self.end = self.vo + self.dur
    def c(self, q):
        return self.cues[q]

KS = {k: K(k) for k in ORDER}


def chapter_at(t):
    cur = ORDER[0]
    for k in ORDER:
        if t >= CH[k]['hit'] - 1e-6: cur = k
    return cur


# ---------------------------------------------------------------- 节拍
BEATS_P = os.path.join(WORK, 'beats.npy')
if not os.path.exists(BEATS_P):
    import librosa
    y, sr = librosa.load(os.path.join(WORK, 'music.wav'), sr=22050)
    _, bt = librosa.beat.beat_track(y=y, sr=sr, units='time')
    np.save(BEATS_P, bt)
BEATS = np.load(BEATS_P)
HITS = np.array(TL['hits'])


def beat_pulse(t, decay=0.18):
    i = np.searchsorted(BEATS, t, 'right') - 1
    return math.exp(-(t - BEATS[i]) / decay) if i >= 0 else 0.0


def hit_k(t, decay=0.5):
    i = np.searchsorted(HITS, t, 'right') - 1
    if i < 0: return 0.0, -1
    return math.exp(-(t - HITS[i]) / decay), i


# ---------------------------------------------------------------- 背景
BW, BH = 480, 270
NB = [fbm(BW * 2, BH * 2, s, 6, 3) for s in (11, 23)]
_rng = np.random.default_rng(5)
NST = 1100
SX = _rng.uniform(-1, 1, NST).astype(np.float32); SY = _rng.uniform(-1, 1, NST).astype(np.float32)
SZ0 = _rng.uniform(0, 1, NST).astype(np.float32)
SB = _rng.uniform(0.3, 1.0, NST).astype(np.float32)


def star_speed(t):
    v = 0.03
    for h in HITS:
        if t >= h: v += 0.55 * math.exp(-(t - h) / 0.5)
    return v

_ts = np.arange(NFR + 4) / FPS
ST_S = np.concatenate([[0], np.cumsum([star_speed(x) / FPS for x in _ts])])


def chapter_color(t):
    k = chapter_at(t)
    i = ORDER.index(k)
    col = CHCOL[k]
    if i > 0:
        pk = ORDER[i - 1]; x = eo((t - CH[k]['hit']) / 1.2)
        col = mix(CHCOL[pk], col, x)
    if t >= OUTRO: col = mix(col, GOLD, eo((t - OUTRO) / 1.5))
    return col


def background(t):
    col = np.array(chapter_color(t), np.float32)
    deep = np.array(C(10, 14, 38), np.float32)
    ox = int((t * 6) % BW); oy = int((t * 3.5) % BH)
    n1 = NB[0][oy:oy + BH, ox:ox + BW]
    ox2 = int((t * 3 + 140) % BW); oy2 = int((t * 2 + 60) % BH)
    n2 = NB[1][oy2:oy2 + BH, ox2:ox2 + BW]
    pul = 1 + 0.12 * beat_pulse(t) + 0.5 * hit_k(t, 0.6)[0]
    neb = (n1 ** 2.2)[..., None] * col * 0.20 * pul + (n2 ** 2.6)[..., None] * deep * 1.6
    yy = np.linspace(0, 1, BH, dtype=np.float32)[:, None, None]
    neb = neb + deep * (0.35 + 0.4 * yy) * 0.5
    img = cv2.resize(neb, (W, H), interpolation=cv2.INTER_LINEAR)
    return img


def stars(f, t):
    s = ST_S[min(int(t * FPS), NFR)]
    z = (SZ0 - s) % 1.0 + 0.02
    px = (W / 2 + SX * 900 / z * 0.55).astype(np.int32)
    py = (H / 2 + SY * 520 / z * 0.55).astype(np.int32)
    ok = (px >= 0) & (px < W - 1) & (py >= 0) & (py < H - 1)
    b = (SB * np.clip((1 - z) * 1.3, 0, 1) * 0.5)[ok]
    px, py = px[ok], py[ok]
    np.add.at(f.C, (py, px), (b[:, None] * np.array([0.85, 0.9, 1.0], np.float32)))
    big = z[ok] < 0.25
    np.add.at(f.C, (py[big] + 1, px[big]), (b[big, None] * 0.6))
    spd = star_speed(t)
    if spd > 0.2:   # 跃迁拖尾
        for i in np.nonzero(big)[0][:120]:
            dx, dy = px[i] - W / 2, py[i] - H / 2
            L = min(0.25, spd * 0.18)
            f.line((px[i], py[i]), (px[i] + dx * L, py[i] + dy * L), (0.8, 0.85, 1.0), float(b[i]) * 0.8, 1)


def floor_grid(f, t, a):
    if a <= 0: return
    col = chapter_color(t)
    hy = 760
    for i in range(-12, 13):
        f.line((960 + i * 60, hy), (960 + i * 420, H + 40), col, a * 0.10, 1)
    off = (t * 0.6) % 1.0
    for j in range(10):
        u = (j + off) / 10
        y = hy + (H - hy) * u ** 2.2
        f.line((0, y), (W, y), col, a * 0.10 * u, 1)


# ---------------------------------------------------------------- UI
def subtitles(f, t):
    for k in ORDER:
        for a0, b0, s in CH[k]['subs']:
            if a0 - 0.05 <= t <= b0 + 0.25:
                nxt = None
                a = env(t, a0 - 0.05, b0 + 0.25, 0.12, 0.12)
                f.text(s.replace(' ', ' '), 960, 985, 44, WHITE, a, 'sans_bold', glow=0.0, shadow=1.0, record=False)
                f.boxes.append((960 - tw(s, 'sans_bold', 44) / 2, 960, 960 + tw(s, 'sans_bold', 44) / 2, 1012, 'SUB'))
                return


CARD_END = {'L0': 'a', 'L1': 'stick', 'L2': None, 'L3': 'q', 'L4': 'amp', 'L5': None}


def tag(f, t):
    k = chapter_at(t)
    if k not in CARD_END or t >= OUTRO: return
    Kk = KS[k]
    t0 = Kk.c(CARD_END[k]) if CARD_END[k] else Kk.c('t') + 0.4
    a = env(t, t0 + 0.2, Kk.next - 0.2, 0.6, 0.4)
    if not a: return
    li = ['L0', 'L1', 'L2', 'L3', 'L4', 'L5'].index(k)
    L = LAYERS[li]
    f.box(56, 44, 62, 92, L['col'], a, 'add', glow=0.8)
    f.text(L['n'] + ' · ' + L['name'], 80, 58, 30, L['col'], a, 'sans_bold', 'l', record=False)
    f.text(L['co'], 80, 92, 28, WHITE, a * 0.85, 'sans_bold', 'l', record=False)


def progress(f, t):
    if t >= OUTRO: return
    a = 0.85 * ramp(t, CH['core']['hit'], 1.0)
    if not a: return
    x0, x1, y = 160, 1760, 1050
    f.line((x0, y), (x1, y), GREY, a * 0.35, 2)
    u = cl(t / OUTRO)
    f.line((x0, y), (x0 + (x1 - x0) * u, y), GOLD, a * 0.9, 3)
    for i, k in enumerate(['L0', 'L1', 'L2', 'L3', 'L4', 'L5']):
        xx = x0 + (x1 - x0) * CH[k]['hit'] / OUTRO
        on = t >= CH[k]['hit']
        f.circle((xx, y), 6, LAYERS[i]['col'], a * (1.0 if on else 0.4), 2 if not on else -1)


def hit_fx(f, t):
    k, i = hit_k(t, 0.22)
    if i < 0: return
    h = HITS[i]
    big = any(abs(h - CH[c]['hit']) < 1e-3 for c in ORDER[1:])
    col = chapter_color(t + 0.5)
    f.flash = max(f.flash, (0.30 if big else 0.12) * math.exp(-(t - h) / 0.12))
    f.ca = max(f.ca, (7 if big else 3) * math.exp(-(t - h) / 0.25))
    shock(f, t, h, 960, 540, col, 1100 if big else 700, 0.9 if big else 0.6, 4 if big else 2)


LOGO = None


def outro(f, t):
    global LOGO
    if t < OUTRO - 0.2: return
    if LOGO is None: LOGO = load_logo(220)
    a = eo((t - OUTRO) / 1.0)
    rgb, al = LOGO
    x, y = 960 - 110, 300 - 110 + (1 - a) * 30
    reg = f.C[int(y):int(y) + 220, int(x):int(x) + 220]
    reg *= (1 - al[..., None] * a); reg += rgb * al[..., None] * a
    g = cv2.resize(al * a, (110, 110))
    f.G[int(y) // 2:int(y) // 2 + 110, int(x) // 2:int(x) // 2 + 110] += g[..., None] * np.array(C(110, 175, 255), np.float32) * 0.5
    k2 = eo((t - OUTRO - 0.5) / 1.0)
    f.text('巴芒价值', 960, 560, 120, GOLD, k2, 'serif_black', glow=0.8, gold=True, record=False)
    k3 = eo((t - OUTRO - 1.0) / 1.0)
    f.text('BUFFETT · MUNGER', 960, 680, 46, C(214, 178, 112), k3, 'corm', track=0.35, record=False)
    k4 = eo((t - OUTRO - 1.8) / 1.0)
    f.text('好生意的六层地图 · 企业盈利能力评估框架', 960, 790, 32, GREY, k4, 'sans_bold', record=False)
    f.text('案例仅用于说明框架，不构成投资建议', 960, 850, 28, DIM, k4, 'sans_bold', record=False)


# ---------------------------------------------------------------- 一帧
DRAW = dict(hook=scenes.draw_hook, core=scenes.draw_core, L0=scenes.draw_L0, L1=scenes.draw_L1, L2=scenes.draw_L2,
            L3=scenes.draw_L3, L4=scenes.draw_L4, L5=scenes.draw_L5, map=scenes.draw_map)


def render(t):
    f = Frame(t, background(t))
    stars(f, t)
    k = chapter_at(t)
    floor_grid(f, t, 0.8 if k in ('core', 'map', 'end') or (k in KS and t < KS[k].hit + 2.6) else 0.45)
    # 场景：当前章 + 上一章（交接处）
    for kk in ORDER:
        Kk = KS[kk]
        if Kk.hit - 1.0 <= t <= Kk.next + 0.1:
            if kk == 'end':
                scenes.draw_end(f, t, Kk, OUTRO)
            else:
                DRAW[kk](f, t, Kk)
    hit_fx(f, t)
    outro(f, t)
    tag(f, t)
    progress(f, t)
    subtitles(f, t)
    img = f.finish()
    # 片尾淡出
    if t > DUR - 1.5: img *= cl((DUR - t) / 1.5)
    if t < 0.6: img *= eo(t / 0.6)
    HUD.draw(img, t)
    return img, f


def to8(img):
    return (np.clip(img, 0, 1) ** (1 / 1.0) * 255 + 0.5).astype(np.uint8)


def save(img, p):
    cv2.imwrite(p, cv2.cvtColor(to8(img), cv2.COLOR_RGB2BGR))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frame':
        img, _ = render(float(sys.argv[2])); save(img, sys.argv[3])
    elif cmd == 'sheet':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [cv2.resize(to8(render(t)[0]), (640, 360), interpolation=cv2.INTER_AREA) for t in ts]
        for im, t in zip(ims, ts):
            cv2.putText(im, '%.1f' % t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        while len(ims) % 3: ims.append(np.zeros_like(ims[0]))
        rows = [np.concatenate(ims[i:i + 3], 1) for i in range(0, len(ims), 3)]
        cv2.imwrite(sys.argv[2], cv2.cvtColor(np.concatenate(rows, 0), cv2.COLOR_RGB2BGR))
    elif cmd == 'chunk':
        a, b, out = int(sys.argv[2]), min(int(sys.argv[3]), NFR), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out],
                             stdin=subprocess.PIPE)
        import time; t0 = time.time()
        for i in range(a, b):
            img, _ = render(i / FPS)
            p.stdin.write(to8(img).tobytes())
            if (i - a) % 300 == 0: print(f'{out} {i - a}/{b - a} {time.time() - t0:.0f}s', flush=True)
        p.stdin.close(); p.wait()
