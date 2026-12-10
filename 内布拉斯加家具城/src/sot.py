"""内布拉斯加家具城一期：巴菲特原声段落（SOT）的画面：整屏转入“采访现场”。

· 画面：专访原片原速播放，与原声同一入点（口型同步）；v4 改为中景画窗（1000×640，原片整幅高度入画，不放大），
  背后铺同一画面的虚化放大版；每段一种小幅机位运动（推近 / 拉远 / 横移）；
· 左上“原声”标签 + 由原声实际响度驱动的声纹条；首次 3 秒出人名条；
· 下方：英文原话（逐句）+ 中文翻译，按原声里的停顿逐句切换；出处行写明节目、日期与片中时间；
· 进出：0.35s 推拉 + 金色光扫；普通旁白字幕在原声段落里不显示（common.subtitles 跳过 kind=sot）。
"""
import os, math, json
import numpy as np, cv2, soundfile as sf
from common import *          # noqa
import media as M
import fx
from script import SOTS, SOT_SRC

SOTSEG = [s for s in TL['segs'] if s.get('kind') == 'sot']
FADE = 0.38
_env = {}


def _envelope(sid):
    """原声每帧响度（0..1），驱动声纹条"""
    if sid not in _env:
        y, sr = sf.read(os.path.join(WORK, 'sot', sid + '.wav'), dtype='float32')
        hop = sr // FPS
        r = np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, 'same'))[::hop]
        _env[sid] = np.clip(r / (np.percentile(r, 97) + 1e-9), 0, 1)
    return _env[sid]


_feather = {}
def _feather_mask(w, h):
    if (w, h) not in _feather:
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        my = np.clip(y / 0.035, 0, 1) * np.clip((1 - y) / 0.035, 0, 1)
        mx = np.clip(x / 0.03, 0, 1) * np.clip((1 - x) / 0.03, 0, 1)
        _feather[(w, h)] = (my * mx).astype(np.float32)
    return _feather[(w, h)]


# v4 取景：中景，保留扶手椅、台灯与房间（原片只取字幕条以上的 1920×752；整幅高度全部入画，不再放大成大头像）。
# 每段原声一种机位运动，避免机械重复：push 推近、pull 拉远、drift 横移；幅度都很小（≤5%）。
WIN_W, WIN_H, WIN_CY = 1000, 640, 600
WIN_X0 = None
if HZ:      # 横版：画窗在左（1120×640），人名条与中英字幕在右栏；“原声”标签在画窗上方
    WIN_W, WIN_H, WIN_CY, WIN_X0 = 1120, 640, 485, 80
CAP_X0, CAP_X1 = HV((40, W - 40), (1250, 1850))
WINS = {'blumkins': HV((1000, 440), (1120, 493))}       # 1994 股东会录像：宽画幅，巴菲特（左）与芒格（右）都在画里
FOCUS = {'good': 0.55, 'attacks': 0.55, 'blumkins': 0.5}
MOVE = {'good': ('push', 0.0), 'attacks': ('drift', 0.03), 'blumkins': ('pull', 0.0)}
# 原片在原声中途切到双人全景（主持人在左、巴菲特在最右）：这段时间（片段内秒数）取画面右侧的巴菲特，不出现主持人。
REFRAME = {'good': [(5.40, 99.0, 1.0, 1.3)]}     # 原片在第 163 帧（5.433s）切到双人全景；提前到 5.40 起，免得取整漏出一帧；贴右取景，主持人的手（x≤760）不入画


def _bg(src):
    """同一画面的虚化放大版铺满全屏，压暗，给窗口一个有景深的环境"""
    small = cv2.resize(src, (W // 10, int(src.shape[0] * (W // 10) / src.shape[1])), interpolation=cv2.INTER_AREA)
    small = M._crop(small, W // 10, H // 10, 1.0, 0.5, 0.45)
    b = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR)
    return b


def footage(cv, sid, t, c0, ln, al):
    """c0：片段第 0 秒对应的时间线时刻（= 原声入点）"""
    name = 'sot_' + sid
    fr = M.vframe(name, max(t - c0, 0.0))
    if fr is None: return
    src = fr[..., ::-1].astype(np.float32) / 255 if fr.dtype == np.uint8 else fr
    b = M.grade(_bg(src), 0.1, 0.9) * 0.30
    cv._over(b, np.full((H, W), al, np.float32), 0, 0)          # 铺底的虚化环境（不是画面本身，版式审查不把它当照片）
    p = eio(cl((t - c0) / max(ln, 0.1)))
    kind, dx = MOVE.get(sid, ('push', 0.0))
    z = {'push': 1.0 + 0.05 * p, 'pull': 1.05 - 0.05 * p, 'drift': 1.04}[kind]
    z *= 1 + 0.03 * (1 - eo((t - c0 + FADE) / 0.7))                 # 进场时从稍大处落定
    fx_ = FOCUS.get(sid, 0.53) + (dx * (p - 0.5) if kind == 'drift' else 0.0)
    for (ra, rb, rf, rz) in REFRAME.get(sid, []):
        if ra <= t - c0 < rb: fx_, z = rf, rz
    w, h = WINS.get(sid, (WIN_W, WIN_H))
    img = M._crop(src, w, h, z, fx_, 0.5)
    img = M.grade(img, 0.12, 0.95)
    img = np.clip((img - 0.5) * 1.05 + 0.5 - 0.01, 0, 1)
    x0, y0 = ((W - w) // 2 if WIN_X0 is None else WIN_X0), WIN_CY - h // 2
    sh = np.zeros((h + 100, w + 100), np.float32); sh[50:-50, 50:-50] = 1
    cv.img_mul(1 - cv2.GaussianBlur(sh, (0, 0), 22) * 0.65 * al, x0 - 50, y0 - 36)
    cv.over(img, _feather_mask(w, h) * al, x0, y0)
    cv.rrect(x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1, 3, GOLD_D, al * 0.45, fill=False, th=2)
    # 取景框角标（细金线，框外）
    for (x, y, sx, sy) in ((x0 - 14, y0 - 14, 1, 1), (x0 + w + 14, y0 - 14, -1, 1), (x0 - 14, y0 + h + 14, 1, -1), (x0 + w + 14, y0 + h + 14, -1, -1)):
        cv.line((x, y), (x + 40 * sx, y), GOLD, al * 0.6, 2); cv.line((x, y), (x, y + 40 * sy), GOLD, al * 0.6, 2)


def badge(cv, sid, t, c0, al):
    e = _envelope(sid); k = int((t - c0) * FPS)
    x, y = HV((70, 326), (80, 120))
    cv.rrect(x, y - 24, x + 196, y + 24, 24, (0.05, 0.04, 0.035), al * 0.75)
    cv.rrect(x, y - 24, x + 196, y + 24, 24, GOLD, al * 0.6, fill=False, th=2)
    blink = 0.6 + 0.4 * (math.sin(t * 5.5) > -0.2)
    cv.glow_dot((x + 28, y), 8, RED, al * blink)
    cv.text('原声 · SOT', x + 112, y, 24, 'sans_med', col=CREAM, a=al)
    # 声纹条
    for j in range(22):
        kk = k - (21 - j) * 2
        v = e[kk] if 0 <= kk < len(e) else 0.0
        hh = 4 + 34 * v
        xx = x + 220 + j * 11
        cv.rect(xx, y - hh / 2, xx + 6, y + hh / 2, GOLD_L if j > 16 else GOLD * 0.8, al * (0.35 + 0.65 * j / 21))


WHO = {'buffett': ('沃伦·巴菲特', 'WARREN BUFFETT', 'CNBC 专访 · 2026 年 7 月'),
       'buffett94': ('沃伦·巴菲特', 'WARREN BUFFETT', '1994 年伯克希尔股东会 · 右为查理·芒格')}


def name_super(cv, t, c0, al, who='buffett'):
    p = t - c0
    nm, en, sub = WHO[who]
    k = env(p, 0.25, 4.1, 0.5, 0.5)
    if k <= 0.004: return
    x, y = HV((60, 990), (1252, 222))
    L = 6 + 420 * eo((p - 0.25) / 0.6)
    cv.rect(x, y - 52, x + 6, y + 40, GOLD, al * k, glow=0.3)
    cv.text(nm, x + 30, y - 18, 48, 'serif_black', gold=True, a=al * k, anchor='l', reveal=eo((p - 0.3) / 0.6), shadow=0.8)
    if HZ:          # 横版：英文名与头衔分两行，各自读得完
        cv.text(en, x + 32, y + 26, 22, 'sans_med', col=CREAM, a=al * k * 0.9, anchor='l', track=0.04, shadow=0.8)
        cv.text(sub, x + 32, y + 58, 22, 'sans_med', col=CREAM, a=al * k * 0.9, anchor='l', shadow=0.8)
        cv.line((x + 30, y + 86), (x + 30 + L, y + 86), GOLD_D, al * k * 0.8, 2)
        return
    cv.text(en + ' · ' + sub, x + 32, y + 30, 22, 'sans_med', col=CREAM, a=al * k * 0.9, anchor='l',
            track=0.04, shadow=0.8)
    cv.line((x + 30, y + 58), (x + 30 + L, y + 58), GOLD_D, al * k * 0.8, 2)


def captions(cv, seg, t, c0, al):
    """英文原话 + 中文翻译：逐句，按原声停顿切换（不叠影）"""
    sid = seg['id'][4:]; ph = list(SOTS[sid]['ph']); tm = list(seg['ph'])
    vs = seg['start']
    j = 0                                        # 太短读不完的一句，和前一句（或后一句）并成一屏：原话不改，只是同屏显示
    while j < len(ph):
        n = sum(1 for ch in ph[j][1] if ch.strip())
        if (tm[j][1] - tm[j][0]) + 0.1 >= 0.9 + 0.11 * n: j += 1; continue
        if j > 0 and tm[j][1] - tm[j - 1][0] <= 6.0: i0 = j - 1
        elif j < len(ph) - 1 and tm[j + 1][1] - tm[j][0] <= 6.0: i0 = j
        else: j += 1; continue
        ph[i0] = (ph[i0][0] + ' ' + ph[i0 + 1][0], ph[i0][1] + ph[i0 + 1][1]); tm[i0] = (tm[i0][0], tm[i0 + 1][1])
        del ph[i0 + 1], tm[i0 + 1]; j = i0
    for j, ((en, cn), (a0, a1)) in enumerate(zip(ph, tm)):
        last = j == len(ph) - 1
        s0, s1 = vs + a0 - (0.25 if j == 0 else 0.05), vs + a1 + (0.6 if last else -0.05)
        k = env(t, s0, s1, 0.18, 0.18 if not last else 0.4)
        if k <= 0.004: continue
        rise = 14 * (1 - eo((t - s0) / 0.35))
        fe, fc, lw = HV((44, 54, 960), (36, 44, 560))
        en_l = wrap('“' + en + '”' if (j == 0 and len(ph) == 1) else en, 'corm_med', fe, lw)
        cn_l = wrap_nice(cn, 'serif_semi', fc, lw)
        n_en, n_cn = len(en_l), len(cn_l)
        le, lc = HV((50, 74), (42, 60))
        hh = n_en * le + n_cn * lc + 60
        top = (1150 if not HZ else max(355, 500 - hh / 2)) + rise
        sub_backing(cv, CAP_X0, top - 40, CAP_X1, top + hh - 10, k * al, target=0.42)
        y = top; xc = (CAP_X0 + CAP_X1) / 2
        for l in en_l:
            cv.text(l, xc, y, fe, 'corm_med', col=(0.93, 0.91, 0.86), a=k * al, shadow=0.9); y += le
        y += 18
        for l in cn_l:
            cv.text(l, xc, y + 8, fc, 'serif_semi', col=GOLD_L, a=k * al, shadow=0.9, glow=0.05); y += lc


def sot_layer(cv, t):
    for seg in SOTSEG:
        c0 = seg['start'] - seg['lead']; ln = seg['len']
        if not (c0 - FADE - 0.05 <= t <= c0 + ln + FADE + 0.05): continue
        al = env(t, c0 - FADE, c0 + ln + FADE * 0.6, FADE, FADE)
        if al <= 0.004: continue
        sid = seg['id'][4:]
        # 暗场：压掉原画面（含光斑与线条层）
        d = 0.94 * al
        cv.dim(1 - d); cv.glow *= (1 - d); cv.U = (cv.U * (1 - d)).astype(np.uint8)
        footage(cv, sid, t, c0, ln, al)
        if t - c0 < 0.8: fx.sweep(cv, t, c0 - 0.1, 0.8, a=0.5 * al)
        badge(cv, sid, t, c0, al)
        if sid in FIRST_SUPER: name_super(cv, t, c0, al, SOTS[sid].get('who', 'buffett'))
        captions(cv, seg, t, c0, al)
        so = SOTS[sid]
        source(cv, '原声 · ' + ('1994 年伯克希尔股东会' if so.get('src') == 'agm94' else 'CNBC 专访巴菲特（2026-07-15）'), al, y=1462)


FIRST_SUPER = {'good', 'blumkins'}     # 两个场合各出一次人名条（第三段与第一段同一场专访）
