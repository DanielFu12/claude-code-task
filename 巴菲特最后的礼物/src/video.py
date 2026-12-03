"""《最后的礼物》逐帧渲染（竖版 1080×1920，30fps，约 142 秒）。

以巴菲特最后两封感恩节信（2025-11-10、2026-11-16）为主线，信纸本身就是画面：
  片名     最后的礼物（直接开场）
  六章     01 成长永远不嫌晚 → 02 选择你的英雄（原声）→ 03 过值得被铭记的人生 → 04 重新定义伟大
           → 05 善意的复利（2025“无价”→ 2026“复利”，全片高潮）→ 06 让善意继续复利
           每章：上方一页信纸（英文原文逐行浮现，关键句金色荧光笔划过）→ 章名与一句提炼 → 中文译文
  结尾     巴菲特在课堂上的真实影像与原声“……我觉得非常、非常幸运。好了，下课。”→ 信的最后一句 → 品牌片尾
信中英文逐字照录伯克希尔官网新闻稿原文（出处见 README），中文为本片翻译。
用法：python3 src/video.py chunk <起始帧> <结束帧> <输出.mp4> ｜ python3 src/video.py still <秒数> <输出.png>
"""
import sys, os, math, json, re, subprocess
import numpy as np, cv2
from PIL import Image
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import engine as E
from engine import (draw_text, text_mask, add_mask, hline, gold_ramp, fade, smooth, ease_out, clamp01, grade, read_rgb,
                    resize_hq, Print, Hud, load_logo, IVORY, GREY, GOLD, GOLD_HI, SUB_GOLD)
from timeline import BAR, DURATION, FPS, END_BAR, SECTIONS, VOICE_AT, CHAPTERS, bar_t, section

W, H = 1080, 1920; CX = W // 2
E.setup(W, H, (900, 430, CX, 380))
E.FONT_DIR = os.path.join(ROOT, 'fonts')
E.SHADOW = 0.55
cv2.setNumThreads(1)
A = os.path.join(ROOT, 'assets'); WK = os.path.join(ROOT, 'work')
SOFT = np.array([0.80, 0.77, 0.71], np.float32)
DIM = np.array([0.40, 0.38, 0.35], np.float32)
PAPER = np.array([0.945, 0.915, 0.848], np.float32)          # 信纸
INK = np.array([0.15, 0.13, 0.11], np.float32)               # 墨色
INK_SOFT = np.array([0.43, 0.39, 0.33], np.float32)
MARK = np.array([0.95, 0.80, 0.45], np.float32)              # 金色荧光笔

# ------------------------------------------------------------------ 两封信与六章（英文逐字照录原文，[ ] 内为金色高亮）
LETTER = {2025: 'NOVEMBER 10, 2025', 2026: 'NOVEMBER 16, 2026'}
CH = {
    'grow': dict(n='01', title='成长永远不嫌晚', letter=2025, sub='人生的后半段，可以比前半段更好',
                 photo='buffett_office1966', cap='1966年，35岁的巴菲特',
                 en='One perhaps self-serving observation. I’m happy to say I feel better about the second half of my life '
                    'than the first. My advice: [Don’t beat yourself up over past mistakes – learn at least a little from '
                    'them and move on. It is never too late to improve.]',
                 zh='我很高兴地说，人生的后半段比前半段让我更满意。我的建议是：别为过去的错误苛责自己——至少从中学到一点，'
                    '然后往前走。改进，永远不嫌晚。'),
    'heroes': dict(n='02', title='选择你的英雄', letter=2025, sub='你会慢慢活成你所效仿的人', photo='murphy',
                   cap='汤姆·墨菲，大都会通信公司（1985年）', voice='blessed',
                   en='[Get the right heroes and copy them.] You can start with Tom Murphy; he was the best.',
                   zh='找对你的英雄，然后照着他们去做。可以从汤姆·墨菲开始，他是最好的。'),
    'obit': dict(n='03', title='过值得被铭记的人生', letter=2025, sub='用终点的眼光，过好今天', photo='nobel',
                 cap='阿尔弗雷德·诺贝尔（1833—1896）',
                 en='Remember Alfred Nobel, later of Nobel Prize fame, who – reportedly – read his own obituary that was '
                    'mistakenly printed when his brother died and a newspaper got mixed up. He was horrified at what he read '
                    'and realized he should change his behavior. Don’t count on a newsroom mix-up: [Decide what you would '
                    'like your obituary to say and live the life to deserve it.]',
                 zh='记得阿尔弗雷德·诺贝尔吗？据说，他的哥哥去世时，一家报纸弄混了，误登了他本人的讣告。他读后惊骇不已，'
                    '意识到自己该改变做法。别指望报社再弄错一次：先想好你希望讣告上写什么，然后去过配得上它的人生。'),
    'great': dict(n='04', title='重新定义伟大', letter=2025, sub='伟大不在拥有多少，而在帮助了多少人',
                  photo='buffett_duo_chairs', cap='巴菲特与芒格',
                  en='[Greatness does not come about through accumulating great amounts of money, great amounts of publicity '
                     'or great power in government. When you help someone in any of thousands of ways, you help the world.] '
                     '… Keep in mind that the cleaning lady is as much a human being as the Chairman.',
                  zh='伟大，不是靠积累巨额财富、铺天盖地的名声\n或政府里的大权得来的。你用成千上万种方式中的\n'
                     '任何一种帮助一个人，就是在帮助这个世界。\n……记住，清洁工和董事长一样，都是人。'),
    'compound': dict(n='05', title='善意的复利', letter=2026, sub='善意不花分文，却是回报最高的投资',
                     en='Last Thanksgiving I wrote that kindness is costless but also priceless. A year later, I would only add '
                        'that [it compounds, and at a better rate than anything Charlie and I ever bought.] Both of us received '
                        'beyond measurement costless benefits from a few teachers such as Ben Graham, Joe Rosenfield and Tom Murphy.',
                     zh='去年感恩节我写过：善意不花分文，却又无价。\n一年后，我只想补充一句：它会复利增长，\n'
                        '而且回报率比查理和我买过的任何东西都高。\n我们俩都从几位老师那里得到了无法估量、分文未花的恩惠，\n'
                        '比如本·格雷厄姆、乔·罗森菲尔德和汤姆·墨菲。'),
    'pass': dict(n='06', title='让善意继续复利', letter=2026, sub='受过的恩惠，再传给下一个人',
                 en='Much of my good fortune has come in the form of people who were kind to me and expected nothing in return. '
                    'I’m grateful to every one of them. This Thanksgiving, thank one of those selfless people in your own life. '
                    '[Better yet, be a benefactor for someone else.]',
                 zh='我的好运，很多来自那些善待我、却从不求回报的人。我感谢他们每一个人。'
                    '这个感恩节，去感谢你生命中一位这样无私的人。更好的是，去成为别人的恩人。'),
}
OPEN_EN = ('To My Fellow Shareholders: I will no longer be writing Berkshire’s annual report or talking endlessly at the annual '
           'meeting. As the British would say, [I’m “going quiet.”] Sort of.')
LAST_EN = 'Choose your heroes very carefully and then emulate them. You will never be perfect, but you can always be better.'

VOICE = json.load(open(os.path.join(HERE, 'voice.json')))
ZH = {'blessed': ['我真正幸运的，是遇到了那些人。', '其中一些，我可以给自己记一点功劳——是我选择了和他们在一起。'],
      'lucky': ['六十多年来，我每天都跳着踢踏舞去上班，因为我在做自己热爱的事。', '我觉得自己非常、非常幸运。好了，下课。']}
SRC = {'blessed': 'HBO纪录片《成为沃伦·巴菲特》采访（2017）', 'lucky': 'HBO纪录片《成为沃伦·巴菲特》（2017）'}


def words(name):
    return [(w, t) for w, t in VOICE['clips'][name]['words']]


_env = {}


def voice_env(name):
    if name not in _env:
        v, sr = sf.read(os.path.join(WK, f'voice_{name}.wav'), dtype='float32')
        hop = sr // 30; n = len(v) // hop
        e = np.sqrt((v[:n * hop].reshape(n, hop) ** 2).mean(1)); e = e / (e.max() + 1e-9)
        _env[name] = (e, len(v) / sr)
    return _env[name]


# ------------------------------------------------------------------ 素材
_cache = {}


def photo(pid, bw=True):
    k = (pid, bw)
    if k not in _cache: _cache[k] = grade(read_rgb(os.path.join(A, pid + '.jpg')), bw=bw, neutral=False)
    return _cache[k]


def get_print(pid, box_w, box_h, cx, cy):
    k = ('print', pid, box_w, box_h, cx, cy)
    if k not in _cache: _cache[k] = Print(photo(pid), box_w, box_h, cx, cy)
    return _cache[k]


_foot = {}


def footage_frame(key, t):
    if key not in _foot:
        cap = cv2.VideoCapture(os.path.join(WK, key + '_footage.mp4')); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f[:, :, ::-1].astype(np.float32) / 255)
        _foot[key] = fr
    fr = _foot[key]; i = int(np.clip(t * 30, 0, len(fr) - 1))
    g = fr[i]; lum = g.mean(2, keepdims=True)
    return np.clip((lum + (g - lum) * 0.72) * np.array([1.03, 1.0, 0.95], np.float32) * 1.04, 0, 1)


# ------------------------------------------------------------------ 文字工具
def wrap_cn(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


def wrap_zh(s, name, size, width, track=0.0):
    """中文按像素宽度折行：行尾尽量落在标点后（最多回退 12 个字），行首避开标点，末行不留一两个孤字"""
    fnt = E.font(name, size)
    fits = lambda a_, b_: fnt.getlength(s[a_:b_]) + track * size * (b_ - a_ - 1) <= width
    out = []; i = 0
    while i < len(s):
        j = i
        while j < len(s) and fits(i, j + 1): j += 1
        if j < len(s):
            for b in range(j, max(i + 2, j - 12), -1):
                if s[b - 1] in '，。：；、？！）…':
                    j = b; break
            while j < len(s) and s[j] in '，。：；、？！）…': j += 1
        out.append(s[i:j]); i = j
    if len(out) > 1 and len(out[-1]) <= 5:                    # 末行太短：在上一行后半段找标点重新断开
        prev = out[-2]
        for b in range(len(prev) - 1, len(prev) // 2, -1):
            if prev[b - 1] in '，。：；、？！）…' and fnt.getlength(prev[b:] + out[-1]) <= width:
                out[-2], out[-1] = prev[:b], prev[b:] + out[-1]; break
    return out


def zh_lines(s, name, size, width, track=0.0):
    """先按手动换行（\\n）分段，再逐段折行"""
    return [p for seg in s.split('\n') for p in wrap_zh(seg, name, size, width, track)]


def draw_stagger(f, s, x, y, name, size, color, a, lt, t0, step=0.05, track=0.06, rise=12):
    fnt = E.font(name, size); xx = x
    for i, ch in enumerate(s):
        ai = a * fade(lt, t0 + i * step, 0.35)
        if ai > 0.002 and ch.strip():
            draw_text(f, ch, xx, y, name, size, color, ai, 'l', rise=rise * (1 - ease_out((lt - t0 - i * step) / 0.5)))
        xx += fnt.getlength(ch) + track * size
    return xx - x


def stagger_width(s, name, size, track):
    fnt = E.font(name, size)
    return sum(fnt.getlength(ch) + track * size for ch in s) - track * size


def sweep(f, x0, y0, x1, y1, u, strength=0.8):
    if not (0 < u < 1): return
    x0, y0, x1, y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, W)), int(min(y1, H))
    if x1 <= x0 or y1 <= y0: return
    xs = np.arange(x0, x1)[None, :] + np.arange(y1 - y0)[:, None] * 0.5
    pos = x0 - 60 + u * (x1 - x0 + 120)
    band = np.exp(-((xs - pos) / 26) ** 2)[..., None]
    sub = f[y0:y1, x0:x1]; lum = sub.mean(2, keepdims=True)
    sub += band * np.clip(lum - 0.25, 0, 1) * strength


def draw_voice_lines(f, name, vt, x, y, a, en_size, zh_size, width, align):
    ws = words(name); fnt = E.font('num_it', en_size); width = width * 0.96
    lines, cur = [], []
    for w, t in ws:
        trial = ' '.join(x_[0] for x_ in cur + [(w, t)])
        if cur and fnt.getlength(trial) > width: lines.append(cur); cur = [(w, t)]
        else: cur.append((w, t))
    lines.append(cur)
    lh = en_size * 1.34
    for j, ln in enumerate(lines):
        full = ' '.join(w for w, _ in ln); lw = fnt.getlength(full)
        x0 = x - (lw / 2 if align == 'c' else 0); pen = 0.0
        for w, t in ln:
            ink = fnt.getbbox(w, anchor='ls')[0] - 2
            draw_text(f, w, x0 + pen + ink, y + j * lh, 'num_it', en_size, IVORY, a * fade(vt, t - 0.12, 0.25), 'l')
            pen += fnt.getlength(w + ' ')
    yz = y + len(lines) * lh + zh_size * 0.75
    for ln in ZH[name]:
        for part in wrap_zh(ln, 'sans_med', zh_size, width):
            draw_text(f, part, x, yz, 'sans_med', zh_size, GOLD_HI, a * fade(vt, 0.4, 0.6) * 0.96, align, track=0.04)
            yz += zh_size * 1.5
    return yz


def draw_wave(f, name, vt, x, y, a, n=34, w=4, gap=5, hmax=30):
    e, dur = voice_env(name)
    for k in range(n):
        i = int(vt * 30) - (n - 1 - k)
        v = e[i] if 0 <= i < len(e) and vt <= dur else 0.0
        hh = max(2, int(hmax * v)); xx = int(x + k * (w + gap))
        region = f[int(y - hh / 2):int(y + hh / 2), xx:xx + w]
        region[:] = region * (1 - 0.85 * a) + GOLD * 0.85 * a


def voice_badge(f, name, vt, x, y, a):
    draw_text(f, '巴菲特原声', x, y, 'sans_bold', 26, GOLD, a, 'l', track=0.18)
    draw_wave(f, name, vt, x + 176, y - 10, a)
    draw_text(f, SRC[name], x, y + 36, 'sans_med', 22, SOFT, a * 0.85, 'l', track=0.04)


# ------------------------------------------------------------------ 信纸
_tex = {}


def paper_tex(h, w):
    k = (h, w)
    if k not in _tex:
        rng = np.random.default_rng(h * 7 + w)
        n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 0.012
        fib = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9) * 0.02     # 纸纤维的大块明暗
        yy, xx = np.mgrid[:h, :w].astype(np.float32)
        vig = 1 - 0.05 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        _tex[k] = (PAPER[None, None, :] * (vig + n + fib)[..., None]).astype(np.float32)
    return _tex[k]


_shadow_cache = {}


def paper_shadow(h, w):
    k = (h, w)
    if k not in _shadow_cache:
        p = 50; m = np.zeros((h + 2 * p, w + 2 * p), np.float32); m[p:-p, p:-p] = 1
        _shadow_cache[k] = cv2.GaussianBlur(m, (0, 0), 22) * 0.8
    return _shadow_cache[k]


def layout_en(text, size, width):
    """把英文按词折行；[ ] 内的词标记为高亮。返回 [(词, 是否高亮, x, 行号)] 与行数"""
    fnt = E.font('en', size); toks = []; hl = False
    for raw in text.split(' '):
        w = raw
        if w.startswith('['): hl = True; w = w[1:]
        end = w.endswith(']') or w.endswith('].')
        w = w.replace(']', '')
        toks.append((w, hl))
        if end: hl = False
    out, line, x, sp = [], 0, 0.0, fnt.getlength(' ')
    for w, h in toks:
        wl = fnt.getlength(w)
        if x > 0 and x + wl > width: line += 1; x = 0.0
        out.append((w, h, x, line)); x += wl + sp
    return out, line + 1


def letter_height(text, size, width):
    _, n = layout_en(text, size, width)
    return 92 + n * size * 1.5 + 70


def draw_letter(f, text, year, x0, y0, w, lt, a, size=34, t_text=0.3, t_mark=None, mark_dur=1.8, sign=True, rise=0.0):
    """一页信纸：抬头（伯克希尔 · 日期）、正文逐行浮现、关键句金色荧光笔划过、落款。返回纸张底边 y"""
    if a <= 0.002: return y0
    pad = 46; tw = w - 2 * pad
    toks, n = layout_en(text, size, tw)
    lh = size * 1.5; h = int(92 + n * lh + (70 if sign else 30))
    y0 = int(y0 - rise)
    sh = paper_shadow(h, w); add_mask(f, x0 - 50, y0 - 50 + 10, sh, -np.ones(3, np.float32) * 0.9 * a)
    reg = f[y0:y0 + h, x0:x0 + w]; reg[:] = reg * (1 - a) + paper_tex(h, w) * a
    old = E.SHADOW; E.SHADOW = 0.0
    draw_text(f, 'BERKSHIRE HATHAWAY INC.', x0 + pad, y0 + 52, 'en', 21, INK_SOFT, a, 'l', track=0.22)
    draw_text(f, LETTER[year], x0 + w - pad, y0 + 52, 'en', 21, INK_SOFT, a, 'r', track=0.16)
    hline(f, x0 + pad, x0 + w - pad, y0 + 72, INK_SOFT, 0.35 * a)
    by = y0 + 92 + size * 1.05
    fnt = E.font('en', size); sp = fnt.getlength(' ')
    if t_mark is not None:                                  # 荧光笔：按阅读顺序从左到右划过；同一行连续的词合成一条
        spans = []                                          # (行号, 起点 x, 终点 x)
        for k, (w_, h_, x_, ln) in enumerate(toks):
            if not h_: continue
            x1 = x_ + fnt.getlength(w_)
            if spans and spans[-1][0] == ln and toks[k - 1][1]: spans[-1][2] = x1
            else: spans.append([ln, x_, x1])
        tot = sum(b - a_ for _, a_, b in spans)
        done = tot * ease_out((lt - t_mark) / mark_dur) if lt > t_mark else 0
        acc = 0.0
        for ln, xa, xb in spans:
            show = min(xb - xa, max(0.0, done - acc)); acc += xb - xa
            if show <= 0: continue
            yy = int(by + ln * lh - size * 0.80); xx = int(x0 + pad + xa - 4)
            reg = f[yy:yy + int(size * 1.08), xx:xx + int(show + 8)]
            reg[:] = reg * (1 - 0.62 * a) + (reg * MARK) * 0.62 * a
    for k, (w_, h_, x_, ln) in enumerate(toks):
        al = a * fade(lt, t_text + 0.09 * ln, 0.45)
        if al > 0.002:
            draw_text(f, w_, x0 + pad + x_, by + ln * lh, 'en', size, INK, al, 'l')
    if sign:
        draw_text(f, '— Warren E. Buffett', x0 + w - pad, y0 + h - 28, 'num_it', 25, INK_SOFT,
                  a * fade(lt, t_text + 0.09 * n + 0.2, 0.5), 'r')
    E.SHADOW = old
    return y0 + h


# ------------------------------------------------------------------ 章节
X0, PW = 70, 940


def chapter_head(f, c, x, y, lt, a, t0=0.9):
    """章序号 + 章名（逐字出现）+ 一句提炼"""
    draw_text(f, c['n'], x, y, 'num', 44, gold_ramp(80), a * fade(lt, t0, 0.5), 'l', track=0.05)
    nx = x + text_mask(c['n'], 'num', 44, 0.05)[0].shape[1] + 22
    draw_stagger(f, c['title'], nx, y, 'serif_bold', 62, IVORY, a, lt, t0 + 0.15, step=0.06, track=0.05)
    sweep(f, x - 10, y - 74, nx + stagger_width(c['title'], 'serif_bold', 62, 0.05) + 20, y + 14, (lt - t0 - 1.0) / 0.9, 0.6)
    draw_text(f, c['sub'], x, y + 62, 'sans_med', 31, GOLD_HI, a * fade(lt, t0 + 0.7, 0.6), 'l', track=0.04)
    return y + 62


def draw_zh(f, s, x, y, lt, a, t0, size=30, width=920, lh=48, col=None):
    lines = zh_lines(s, 'sans_med', size, width, 0.03)
    for j, part in enumerate(lines):
        draw_text(f, part, x, y + j * lh, 'sans_med', size, IVORY if col is None else col,
                  a * fade(lt, t0 + 0.12 * j, 0.5) * 0.9, 'l', track=0.03, rise=6 * (1 - ease_out((lt - t0 - 0.12 * j) / 0.7)))
    return y + len(lines) * lh


def letter_marker(f, year, a):
    """底部：两封信的位置标记（当前这封点亮）"""
    y = 1806
    for k, (yr, label) in enumerate([(2025, '2025 感恩节信'), (2026, '2026 感恩节信')]):
        on = yr == year; x = CX - 150 + k * 300
        g = np.exp(-((np.mgrid[-9:10, -9:10] ** 2).sum(0)) / (2 * 3.2 ** 2)).astype(np.float32)
        add_mask(f, x - 9, y - 9 - 12, g, (GOLD_HI if on else DIM) * (0.95 if on else 0.5) * a)
        draw_text(f, label, x, y + 30, 'sans_med', 22, GOLD_HI if on else DIM, a * (0.95 if on else 0.7), 'c', track=0.08)
    hline(f, CX - 130, CX + 130, y - 12, DIM, 0.4 * a)


def chapter_fg(f, name, t, a):
    t0, t1 = section(name); c = CH[name]; lt = t - t0
    rise = 14 * (1 - ease_out(lt / 1.0))
    if name == 'compound': return compound_fg(f, t, a)
    size = 34 if len(c['en']) > 300 else 38
    # 先估算整块内容的高度，再放到上下居中的位置
    ph = 470 if c.get('photo') else 0
    lh_ = letter_height(c['en'], size, PW - 92)
    zl = len(zh_lines(c['zh'], 'sans_med', 33, 920, 0.03))
    vh = 0
    if c.get('voice'):
        fnt = E.font('num_it', 32); n_en = math.ceil(fnt.getlength(' '.join(w for w, _ in words(c['voice']))) / (920 * 0.96 * 0.92))
        vh = 112 + n_en * 43 + sum(len(wrap_zh(x, 'sans_med', 28, 920 * 0.96)) for x in ZH[c['voice']]) * 42 + 20
    total = ph + lh_ + 110 + 62 + 76 + zl * 54 + vh
    top = 150 + max(0, (1740 - 150 - total) / 2)
    if c.get('photo'):
        pr = get_print(c['photo'], 860, 400, CX, int(top + 200)); p = clamp01(lt / (t1 - t0))
        pr.draw(f, alpha=a * fade(lt, 0.0, 0.6), k=1.0 + 0.04 * p, dy=rise)
        if c['cap']:
            draw_text(f, c['cap'], CX, int(top + 200) + pr.dh / 2 + 34, 'sans_med', 22, SOFT, a * fade(lt, 0.4, 0.6) * 0.85, 'c', track=0.04)
    py = top + ph
    yb = draw_letter(f, c['en'], c['letter'], X0, int(py), PW, lt, a * fade(lt, 0.0, 0.6), size=size, t_text=0.3,
                     t_mark=1.6, mark_dur=2.2, rise=rise)
    y = chapter_head(f, c, X0 + 10, yb + 110, lt, a, t0=1.0) + 76
    y = draw_zh(f, c['zh'], X0 + 10, y, lt, a, 2.0, size=33, lh=54)
    if c.get('voice'):
        vt = t - VOICE_AT[c['voice']]; av = a * fade(vt, -0.6, 0.5)
        voice_badge(f, c['voice'], vt, X0 + 10, y + 40, av)
        draw_voice_lines(f, c['voice'], vt, X0 + 10, y + 112, av, 32, 28, 920, 'l')
    letter_marker(f, c['letter'], a)


def compound_fg(f, t, a):
    """05 善意的复利：先单独亮出 2025 年那一句，再翻到 2026 年的信，三位老师依次出现"""
    t0, t1 = section('compound'); lt = t - t0; c = CH['compound']
    TB = 6.2                                                  # 第二幕开始
    a1 = a * fade(lt, 0.0, 0.8, TB - 0.8, 0.7)
    if a1 > 0.002:
        draw_text(f, '2025 年感恩节，他写道', CX, 670, 'sans_med', 28, SOFT, a1 * fade(lt, 0.2, 0.6), 'c', track=0.12)
        draw_text(f, 'Kindness is costless but also priceless.', CX, 800, 'num_it', 56, IVORY, a1 * fade(lt, 0.6, 0.8), 'c',
                  rise=10 * (1 - ease_out((lt - 0.6) / 1.0)))
        draw_text(f, '善意不花分文，却又无价。', CX, 940, 'serif_bold', 74, gold_ramp(90), a1 * fade(lt, 1.6, 0.8), 'c',
                  track=0.08, glow=0.12, rise=10 * (1 - ease_out((lt - 1.6) / 1.0)))
        sweep(f, 100, 860, 980, 960, (lt - 2.8) / 1.2, 0.6)
        draw_text(f, '一年后，他只补充了一句……', CX, 1110, 'sans_med', 30, GOLD_HI, a1 * fade(lt, 3.6, 0.7), 'c', track=0.1)
    lb = lt - TB; a2 = a * fade(lb, 0.0, 0.8)
    if a2 > 0.002:
        rise = 14 * (1 - ease_out(lb / 1.0))
        yb = draw_letter(f, c['en'], 2026, X0, 190, PW, lb, a2, size=35, t_text=0.2, t_mark=1.3, mark_dur=2.0, rise=rise)
        y = chapter_head(f, c, X0 + 10, yb + 108, lb, a2, t0=0.6) + 72
        y = draw_zh(f, c['zh'], X0 + 10, y, lb, a2, 1.6, size=32, lh=52)
        teachers(f, y + 60, lb, a2)
    letter_marker(f, 2025 if lt < TB else 2026, a)


_circ = {}


def circle_photo(pid, r):
    k = (pid, r)
    if k not in _circ:
        img = photo(pid); h, w = img.shape[:2]; s = min(h, w)
        crop = img[int(h * 0.04):int(h * 0.04) + s, (w - s) // 2:(w - s) // 2 + s] if h > w else img[:, (w - s) // 2:(w - s) // 2 + s]
        crop = resize_hq(crop, 2 * r, 2 * r)
        yy, xx = np.mgrid[:2 * r, :2 * r] - r + 0.5
        m = np.clip(r - np.sqrt(xx ** 2 + yy ** 2), 0, 1).astype(np.float32)
        _circ[k] = (crop, m)
    return _circ[k]


def teachers(f, y, lt, a):
    """三位老师：本·格雷厄姆、乔·罗森菲尔德（没有可用的授权照片，用姓名首字母）、汤姆·墨菲"""
    r = 86; xs = [CX - 300, CX, CX + 300]
    items = [('graham', '本·格雷厄姆', 'Ben Graham'), (None, '乔·罗森菲尔德', 'Joe Rosenfield'), ('murphy', '汤姆·墨菲', 'Tom Murphy')]
    for k, (pid, zh, en) in enumerate(items):
        aa = a * fade(lt, 3.4 + 0.45 * k, 0.6); cx = xs[k]; cy = y + r
        if aa <= 0.002: continue
        ring = np.zeros((2 * r + 12, 2 * r + 12), np.float32)
        yy, xx = np.mgrid[:2 * r + 12, :2 * r + 12] - (r + 6) + 0.5; d = np.sqrt(xx ** 2 + yy ** 2)
        ring[:] = np.clip(1.6 - np.abs(d - r - 2.5), 0, 1)
        if pid:
            img, m = circle_photo(pid, r)
            reg = f[int(cy - r):int(cy + r), int(cx - r):int(cx + r)]; mm = (m * aa)[..., None]
            reg[:] = reg * (1 - mm) + img * mm
        else:
            yy2, xx2 = np.mgrid[:2 * r, :2 * r] - r + 0.5
            m = np.clip(r - np.sqrt(xx2 ** 2 + yy2 ** 2), 0, 1).astype(np.float32)[..., None] * aa
            reg = f[int(cy - r):int(cy + r), int(cx - r):int(cx + r)]; reg[:] = reg * (1 - m) + np.array([0.10, 0.09, 0.08], np.float32) * m
            draw_text(f, 'J.R.', cx, cy + 22, 'num', 58, gold_ramp(70), aa, 'c', track=0.04)
        add_mask(f, cx - r - 6, cy - r - 6, ring, GOLD * 0.75 * aa)
        draw_text(f, zh, cx, cy + r + 50, 'serif_bold', 32, IVORY, aa, 'c', track=0.06)
        draw_text(f, en, cx, cy + r + 84, 'en', 21, SOFT, aa * 0.85, 'c', track=0.18)


def pass_fg(f, t, a):
    t0, t1 = section('pass'); lt = t - t0; c = CH['pass']
    rise = 14 * (1 - ease_out(lt / 1.0))
    yb = draw_letter(f, c['en'], 2026, X0, 330, PW, lt, a, size=38, t_text=0.3, t_mark=1.8, mark_dur=1.6, rise=rise)
    y = chapter_head(f, c, X0 + 10, yb + 110, lt, a, t0=1.0) + 74
    y = draw_zh(f, c['zh'], X0 + 10, y, lt, a, 2.0, size=33, lh=54)
    # 同一封信里的捐赠：数据来自 2026-11-16 新闻稿
    aa = a * fade(lt, 4.6, 0.7); yy = y + 96
    if aa > 0.002:
        hline(f, X0 + 10, X0 + 930, yy - 60, GOLD, 0.35 * aa)
        draw_text(f, '同一天，他再捐出', X0 + 10, yy, 'sans_med', 28, SOFT, aa, 'l', track=0.06)
        draw_text(f, '9,225,000', X0 + 10, yy + 92, 'num', 88, gold_ramp(110), aa, 'l', glow=0.08)
        w = text_mask('9,225,000', 'num', 88)[0].shape[1]
        draw_text(f, '股伯克希尔B股', X0 + 24 + w, yy + 92, 'sans_med', 32, GOLD_HI, aa, 'l', track=0.04)
        draw_text(f, '他的全部伯克希尔股票，都将捐给四个家族基金会', X0 + 10, yy + 150, 'sans_med', 28, IVORY,
                  aa * 0.9, 'l', track=0.04)
    letter_marker(f, 2026, a)


# ------------------------------------------------------------------ 开场 / 片名 / 结尾 / 片尾
def open_fg(f, t, a):
    t0, t1 = section('open'); lt = t - t0
    rise = 16 * (1 - ease_out(lt / 1.2))
    al = a * fade(lt, 0.3, 1.0)
    if al > 0.002:                                          # 后面露出一角的第二封信
        old = E.SHADOW; E.SHADOW = 0.0
        x0, y0, w, h = X0 + 26, 400 - int(rise) - 30, PW - 52, 90
        reg = f[y0:y0 + h, x0:x0 + w]; reg[:] = reg * (1 - al * 0.8) + paper_tex(h, w) * 0.82 * al * 0.8
        draw_text(f, LETTER[2026], x0 + w - 46, y0 + 50, 'en', 19, INK_SOFT, al * 0.8, 'r', track=0.16)
        E.SHADOW = old
    yb = draw_letter(f, OPEN_EN, 2025, X0, 450, PW, lt, al, size=38, t_text=0.8, t_mark=3.0, mark_dur=1.2, rise=rise)
    y = yb + 110
    y = draw_zh(f, '2025年11月10日，95岁的巴菲特在给股东的信里宣布：不再写年报，此后只在每年感恩节给股东写信。',
                X0 + 10, y, lt, a, 4.2, size=33, lh=54)
    y = draw_zh(f, '一年后，2026年11月16日，他写下第二封。十五天后，他与世长辞。', X0 + 10, y + 26, lt, a, 7.0, size=33, lh=54)
    q = '一位毕生研究如何创造财富的投资大师，在生命的最后阶段，选择与世界分享怎样的人生智慧？'
    aq = a * fade(lt, 10.2, 0.9)
    for j, part in enumerate(wrap_zh(q, 'serif_bold', 42, 900, 0.04)):
        draw_text(f, part, CX, y + 120 + j * 62, 'serif_bold', 42, GOLD_HI, aq * fade(lt, 10.2 + 0.25 * j, 0.7), 'c', track=0.04)


def title_fg(f, t, a):
    t0, _ = section('title'); lt = t - t0
    cy = 900
    draw_text(f, 'THE FINAL GIFT', CX, cy - 196, 'num', 24, GOLD, a * fade(lt, 0.0, 0.6), 'c', track=0.5)
    wv = 300 * ease_out((lt - 0.1) / 0.9); hline(f, CX - wv / 2, CX + wv / 2, cy - 166, GOLD, 0.55 * a)
    s1 = '巴菲特'; w1 = stagger_width(s1, 'serif_bold', 70, 0.3)
    draw_stagger(f, s1, CX - w1 / 2, cy - 72, 'serif_bold', 70, IVORY, a, lt, 0.1, step=0.07, track=0.3)
    s2 = '最后的礼物'; w2 = stagger_width(s2, 'serif_black', 120, 0.08)
    draw_stagger(f, s2, CX - w2 / 2, cy + 76, 'serif_black', 120, IVORY, a, lt, 0.35, step=0.08, track=0.08, rise=16)
    sweep(f, CX - w2 / 2 - 40, cy - 50, CX + w2 / 2 + 40, cy + 110, (lt - 1.2) / 1.1, 0.6)
    draw_text(f, '他的最后两封感恩节信', CX, cy + 176, 'sans_med', 34, GOLD_HI, a * fade(lt, 1.0, 0.7), 'c', track=0.1)
    draw_text(f, '2025.11.10  ·  2026.11.16', CX, cy + 236, 'num', 28, SOFT, a * fade(lt, 1.5, 0.7), 'c', track=0.14)


_cls = {}


def close_fg(f, t, a):
    """课堂影像（放大到满宽、居中裁切）+ 原声：“……我觉得非常、非常幸运。好了，下课。”"""
    t0, t1 = section('close'); lt = t - t0; vt = t - VOICE_AT['lucky']
    fr = footage_frame('class', vt + 0.5)
    HH = 720; ww = int(fr.shape[1] * HH / fr.shape[0])
    ox0 = int((ww - W) * 0.70)                                # 巴菲特坐在画面右侧：裁切窗口偏右
    img = cv2.resize(fr, (ww, HH), interpolation=cv2.INTER_CUBIC)[:, ox0:ox0 + W]
    blur = cv2.GaussianBlur(img, (0, 0), 1.6); img = np.clip(img + 0.5 * (img - blur), 0, 1)
    k = 1.0 + 0.03 * clamp01(lt / (t1 - t0))                  # 缓慢推近
    if k != 1.0:
        big = cv2.resize(img, (int(W * k), int(HH * k)), interpolation=cv2.INTER_LINEAR)
        oy, ox = (big.shape[0] - HH) // 2, (big.shape[1] - W) // 2; img = big[oy:oy + HH, ox:ox + W]
    y0 = 170
    if 'm' not in _cls:
        ys = np.linspace(0, 1, HH)[:, None]
        _cls['m'] = (np.clip(ys / 0.08, 0, 1) * np.clip((1 - ys) / 0.26, 0, 1) ** 1.4)[..., None].astype(np.float32)
    al = _cls['m'] * a * fade(lt, 0.0, 1.0)
    f[y0:y0 + HH] = f[y0:y0 + HH] * (1 - al) + img * al * 0.95
    draw_text(f, '巴菲特与学生交流（HBO纪录片《成为沃伦·巴菲特》）', CX, y0 + HH + 8, 'sans_med', 22, SOFT, a * 0.8, 'c', track=0.04)
    voice_badge(f, 'lucky', vt, CX - 170, 1040, a * fade(vt, -0.5, 0.5))
    draw_voice_lines(f, 'lucky', vt, CX, 1160, a, 40, 33, 960, 'c')


# ------------------------------------------------------------------ 终章：全片最亮的一页
FY = 820                                                    # 光源中心
_fin = {}


def finale_init():
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    dx, dy = xx - CX, yy - FY
    _fin['theta'] = np.arctan2(dy, dx).astype(np.float32)
    _fin['r'] = np.sqrt(dx ** 2 + dy ** 2).astype(np.float32)
    _fin['bloom'] = np.exp(-(_fin['r'] / 620) ** 2).astype(np.float32)
    _fin['halo'] = np.exp(-(_fin['r'] / 1150) ** 2).astype(np.float32)
    rr = np.random.default_rng(1930); n = 150
    _fin['p'] = dict(x=rr.uniform(40, W - 40, n), y=rr.uniform(0, H, n), v=rr.uniform(18, 55, n),
                     s=rr.choice([2.2, 3, 4, 5.5, 7.5], n, p=[.3, .3, .2, .12, .08]), ph=rr.uniform(0, 6.28, n),
                     sway=rr.uniform(6, 22, n))
    _fin['dots'] = {}


def gdot(r):
    if r not in _fin['dots']:
        n = int(r * 4) * 2 + 1; yy, xx = np.mgrid[:n, :n] - n // 2
        _fin['dots'][r] = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 1.7) ** 2)).astype(np.float32)
    return _fin['dots'][r]


WARM = np.array([1.00, 0.80, 0.50], np.float32)


def finale_light(f, t, a):
    """背景光：金色晨光从中心升起，光芒缓慢旋转，金色微粒向上飘"""
    if a <= 0.002: return
    if not _fin: finale_init()
    t0, _ = section('finale'); lt = t - t0
    grow = ease_out(clamp01(lt / 6.0)) * (0.82 + 0.18 * ease_out(clamp01((lt - 12.5) / 3.0)))   # 第三幕更亮
    rays = (0.5 + 0.5 * np.cos(16 * _fin['theta'] + 0.10 * lt)) ** 10 * np.exp(-_fin['r'] / 900)
    rays2 = (0.5 + 0.5 * np.cos(9 * _fin['theta'] - 0.06 * lt + 1.3)) ** 14 * np.exp(-_fin['r'] / 1100)
    core = np.exp(-(_fin['r'] / 300) ** 2)
    light = (0.34 * _fin['bloom'] + 0.10 * _fin['halo'] + 0.10 * core + 0.08 * rays + 0.05 * rays2) * grow * a
    f += light[..., None] * WARM
    P = _fin['p']
    for k in range(len(P['x'])):
        y = (P['y'][k] - P['v'][k] * lt) % (H + 60) - 30
        x = P['x'][k] + P['sway'][k] * math.sin(0.4 * lt + P['ph'][k])
        tw = 0.55 + 0.45 * math.sin(1.7 * lt + P['ph'][k] * 3)
        g = gdot(P['s'][k])
        add_mask(f, x - g.shape[1] / 2, y - g.shape[0] / 2, g, WARM * 0.55 * tw * a * clamp01(lt / 2.0))


_fport = {}


def finale_portrait(f, lt, a):
    """第三幕：巴菲特微笑的黑白肖像，融在光里"""
    if a <= 0.002: return
    if 'p' not in _fport:
        img = photo('buffett_portrait'); S = 560
        img = resize_hq(img, S, int(img.shape[0] * S / img.shape[1]))[:S]
        yy, xx = np.mgrid[:S, :S].astype(np.float32) - S / 2
        m = np.clip(1 - (np.sqrt(xx ** 2 + yy ** 2) / (S * 0.5)) ** 2.2, 0, 1) ** 1.2
        warm = img * np.array([1.06, 1.0, 0.90], np.float32)
        _fport['p'] = (np.clip(warm, 0, 1), m[..., None].astype(np.float32))
    img, m = _fport['p']; S = img.shape[0]
    k = 1.0 + 0.03 * clamp01((lt - 12.5) / 7.5)
    if k != 1.0:
        Sk = int(S * k); img = cv2.resize(img, (Sk, Sk)); m = cv2.resize(m[..., 0], (Sk, Sk))[..., None]; S = Sk
    y0, x0 = int(FY - 40 - S / 2), int(CX - S / 2)
    reg = f[y0:y0 + S, x0:x0 + S]; mm = m * a * 0.92
    reg[:] = reg * (1 - mm) + img * mm


def finale_fg(f, t, a):
    t0, t1 = section('finale'); lt = t - t0
    T2, T3 = 6.8, 12.6                                       # 第二幕（纪念语）、第三幕（肖像与姓名）
    # 第一幕：信的最后一句（英文 → 金色中文）
    a1 = a * fade(lt, 0.4, 0.9, T3 - 1.0, 1.0)
    if a1 > 0.002:
        draw_text(f, '2025 年感恩节信的最后一句', CX, 600, 'sans_med', 27, SOFT, a1 * 0.9, 'c', track=0.14)
        fnt = E.font('num_it', 40); en_lines, cur = [], ''
        for w_ in LAST_EN.split(' '):
            tr = (cur + ' ' + w_).strip()
            if cur and fnt.getlength(tr) > 900: en_lines.append(cur); cur = w_
            else: cur = tr
        en_lines.append(cur)
        for j, s_ in enumerate(en_lines):
            draw_text(f, s_, CX, 700 + j * 56, 'num_it', 40, IVORY, a1 * fade(lt, 0.6 + 0.25 * j, 0.8), 'c')
        y = 700 + len(en_lines) * 56 + 90
        zh = [('认真选择你的英雄，然后效仿他们。', 54), ('你永远不会完美，', 70), ('但你永远可以变得更好。', 70)]
        for j, (s_, sz) in enumerate(zh):
            tj = 1.8 + 0.7 * j
            draw_text(f, s_, CX, y, 'serif_black', sz, gold_ramp(int(sz * 1.3)), a1 * fade(lt, tj, 0.9), 'c', track=0.06,
                      glow=0.16, rise=10 * (1 - ease_out((lt - tj) / 1.0)))
            y += sz + 40
        sweep(f, 60, y - 260, W - 60, y - 20, (lt - 4.3) / 1.6, 0.7)
        # 第二幕：纪念语
        am = a1 * fade(lt, T2, 1.0)
        if am > 0.002:
            hline(f, CX - 80, CX + 80, y + 30, GOLD, 0.6 * am)
            for j, s_ in enumerate(['纪念他最好的方式，', '是学习他的智慧，践行他的价值观，', '把善意传给更多的人。']):
                draw_text(f, s_, CX, y + 120 + j * 62, 'serif_bold', 40, IVORY, am * fade(lt, T2 + 0.4 * j, 0.8), 'c',
                          track=0.06, rise=8 * (1 - ease_out((lt - T2 - 0.4 * j) / 0.9)))
    # 第三幕：肖像、姓名与年份
    a3 = a * fade(lt, T3, 1.4)
    if a3 > 0.002:
        finale_portrait(f, lt, a3)
        yn = FY + 360
        draw_text(f, '沃伦·巴菲特', CX, yn, 'serif_black', 84, gold_ramp(110), a3 * fade(lt, T3 + 0.8, 1.0), 'c', track=0.12,
                  glow=0.18, rise=10 * (1 - ease_out((lt - T3 - 0.8) / 1.0)))
        draw_text(f, 'WARREN E. BUFFETT', CX, yn + 66, 'en', 26, GOLD, a3 * fade(lt, T3 + 1.2, 1.0), 'c', track=0.42)
        draw_text(f, '1930 — 2026', CX, yn + 150, 'num', 46, GOLD_HI, a3 * fade(lt, T3 + 1.6, 1.0), 'c', track=0.16, glow=0.10)
        hline(f, CX - 50, CX + 50, yn + 205, GOLD, 0.45 * a3 * fade(lt, T3 + 2.4, 0.8))
        draw_text(f, '下课了。他教的，我们还在学。', CX, yn + 285, 'serif_bold', 44, IVORY, a3 * fade(lt, T3 + 2.8, 1.2), 'c',
                  track=0.08, glow=0.06, rise=8 * (1 - ease_out((lt - T3 - 2.8) / 1.2)))
        sweep(f, CX - 320, yn - 90, CX + 320, yn + 170, (lt - T3 - 2.0) / 1.6, 0.8)


_end = {}


def end_fg(f, t, a):
    t0, _ = section('end'); lt = t - t0
    LOGO = 240
    if 'logo' not in _end:
        rgb, la = load_logo(LOGO); g = cv2.GaussianBlur(np.pad(la, 60), (0, 0), 24); _end.update(logo=(rgb, la), glow=g)
    rgb, la = _end['logo']
    ly, ty, sy = 680, 1050, 1104
    al = a * fade(lt, 0.0, 0.8); x0 = CX - LOGO // 2
    add_mask(f, x0 - 60, ly - 60, _end['glow'], np.array([110, 175, 255], np.float32) / 255 * 0.28 * al)
    reg = f[ly:ly + LOGO, x0:x0 + LOGO]; aa = (la * al)[..., None]; reg *= (1 - aa); reg += rgb * aa
    draw_text(f, '巴芒价值', CX, ty, 'serif_black', 84, gold_ramp(150), a * fade(lt, 0.3, 0.9), 'c', track=0.12, glow=0.10)
    m, _ = text_mask('巴芒价值', 'serif_black', 84, 0.12)
    draw_text(f, 'BUFFETT · MUNGER', CX, sy, 'corm_semi', 24, np.array(SUB_GOLD, np.float32) / 255, a * fade(lt, 0.6, 0.9), 'c',
              width=m.shape[1] - 8)
    sweep(f, CX - 260, ty - 100, CX + 260, sy + 12, (lt - 1.4) / 1.4, 0.8)


# ------------------------------------------------------------------ 全局
rng = np.random.default_rng(2026)
yy_, xx_ = np.mgrid[:H, :W].astype(np.float32)
_r = np.sqrt(((xx_ - W / 2) / (W / 2)) ** 2 + ((yy_ - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGNETTE = (1 - 0.40 * np.clip((_r - 0.45) / 0.55, 0, 1) ** 1.8)[..., None].astype(np.float32)
# 背景：深暖色，上方一团像烛光的暖光
BASE = (np.array([0.030, 0.024, 0.019], np.float32)[None, None, :]
        + np.exp(-(((xx_ - W * 0.5) / 700) ** 2 + ((yy_ - 520) / 620) ** 2))[..., None] * np.array([0.060, 0.040, 0.020], np.float32))
del yy_, xx_, _r
NOISE = [cv2.GaussianBlur(rng.normal(0, 1, (H + 64, W)).astype(np.float32), (0, 0), 0.7) * 2.2 for _ in range(4)]
HUD = Hud(frame_w=W)
END_T = bar_t(END_BAR)
_por = {}


def title_bg(f, t, a):
    """片名背后淡淡的黑白肖像"""
    if a <= 0.002: return
    if 'p' not in _por:
        img = photo('buffett_portrait'); S = 1080; img = resize_hq(img, S, int(img.shape[0] * S / img.shape[1]))[:1100]
        ys = np.linspace(0, 1, img.shape[0])[:, None]
        m = (np.clip((1 - ys) / 0.45, 0, 1) ** 1.6 * np.clip(ys / 0.1, 0, 1))[..., None].astype(np.float32)
        _por['p'] = (img, m)
    img, m = _por['p']; hh = img.shape[0]
    f[0:hh] = f[0:hh] * (1 - m * a * 0.32) + img * m * a * 0.32


def fg_alpha(name, t):
    t0, t1 = section(name); a = 1.0
    if t0 > 0: a *= smooth((t - (t0 - 0.05)) / 0.6)
    if name != 'end': a *= 1 - smooth((t - (t1 - 0.6)) / 0.62)
    return a


def render(t):
    out = BASE * (1.0 + 0.04 * math.sin(t * 0.7))
    out = np.array(out, np.float32, copy=True)
    t0, t1 = section('title'); title_bg(out, t, fade(t, t0 - 0.3, 1.0, t1 - 0.7, 0.8))
    k = int(t * FPS); o = (k * 37) % 64; n_ = NOISE[k % 4][o:o + H]
    lum = out.mean(2, keepdims=True); out += n_[..., None] * (0.004 + 0.010 * np.sqrt(np.clip(lum, 0, 1)))
    out *= VIGNETTE
    t0f, t1f = section('finale')
    if t0f - 0.8 <= t <= t1f + 0.8: finale_light(out, t, fade(t, t0f - 0.6, 1.6, t1f - 0.4, 1.2))
    for n, _, _ in SECTIONS:
        t0, t1 = section(n)
        if not (t0 - 0.1 <= t <= t1 + 0.1): continue
        a = fg_alpha(n, t)
        if a <= 0.002: continue
        if n == 'open': open_fg(out, t, a)
        elif n == 'title': title_fg(out, t, a)
        elif n == 'pass': pass_fg(out, t, a)
        elif n in CH: chapter_fg(out, n, t, a)
        elif n == 'close': close_fg(out, t, a)
        elif n == 'finale': finale_fg(out, t, a)
        elif n == 'end': end_fg(out, t, a)
    out *= 1 - smooth((t - (DURATION - 1.0)) / 1.0)
    out *= smooth(t / 1.0)                                  # 片头从黑场淡入
    HUD.draw(out, t, fade(t, 0.8, 0.8, END_T - 0.9, 0.8))
    np.clip(out, 0, 1, out=out)
    return out


def to8(f):
    return (f * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        Image.fromarray(to8(render(float(sys.argv[2])))).save(sys.argv[3])
    elif mode == 'chunk':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        b = min(b, int(round(DURATION * FPS)))
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-tune', 'film',
                               '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(to8(render(i / FPS)).tobytes())
            if (i - a) % 90 == 0: print(f'{out}: frame {i}/{b}', flush=True)
        ff.stdin.close(); ff.wait()
