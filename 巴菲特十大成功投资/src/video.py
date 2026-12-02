"""《巴菲特十大成功投资》逐帧渲染（竖版 1080×1920，30fps，约 157 秒；ORIENT=h 可出横版草稿）。

画面结构：
  冷开场   巴菲特原声“好球区”：1995 年他在奥马哈开球的黑白照片 + 英文原话随声音逐词出现 + 中文译文 + 声波
  片名     巴菲特 / 十大成功投资
  十个案例 每个 4 小节（可口可乐、比亚迪 5 小节）：
           序号与公司名逐字出现 → 两句背景 → 收益模块（投入 → 回报，倍数从 1 滚动到最终值）→ 第一性原理
           上方是真实照片；比亚迪段换成 2010 年巴菲特本人谈比亚迪的真实影像
           底部常驻动态时间轴 1950—2025，当前案例的年份点亮
  结尾     巴菲特原声“能力圈” + 四个关键词 → 品牌片尾
用法：ORIENT=v python3 src/video.py chunk <起始帧> <结束帧> <输出.mp4>
      ORIENT=v python3 src/video.py still <秒数> <输出.png>
"""
import sys, os, math, json, re, subprocess
import numpy as np, cv2
from PIL import Image
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import engine as E
from engine import (draw_text, text_mask, add_mask, hline, gold_ramp, fade, smooth, ease_out, clamp01, grade, read_rgb,
                    resize_hq, Print, Hud, load_logo, IVORY, GREY, GOLD, GOLD_HI, EN_COL, SUB_GOLD)
from timeline import BAR, DURATION, FPS, END_BAR, SECTIONS, VOICE_AT, bar_t, section

ORIENT = os.environ.get('ORIENT', 'v'); VERT = ORIENT == 'v'
W, H = (1080, 1920) if VERT else (1920, 1080)
CX = W // 2
E.setup(W, H, (960, 560, CX, 430) if VERT else (860, 560, 1390, 430))
E.FONT_DIR = os.path.join(ROOT, 'fonts')
E.SHADOW = 0.55                                  # 所有文字加柔和投影
cv2.setNumThreads(1)
A = os.path.join(ROOT, 'assets'); WK = os.path.join(ROOT, 'work')
DIM = np.array([0.40, 0.38, 0.35], np.float32)
SOFT = np.array([0.80, 0.77, 0.71], np.float32)       # 次要正文：比 GREY 亮，手机上清楚

# ------------------------------------------------------------------ 十个案例（数据均已核对，出处见 README）
# ret：inv / out = (数值, 格式, 说明)；mult = (数值, 格式, 单位, 前缀) 收益倍数或直观指标；note = 补充说明
CASES = {
    'geico': dict(n='01', zh='GEICO', en='GOVERNMENT EMPLOYEES INSURANCE', yr='1951 · 1976 · 1996', year=1951, photo='geico',
                  story=['1951年，20岁的他敲开GEICO总部大门；', '1976年公司濒临破产时，伯克希尔重仓买入。'],
                  inv=(4570, '{:,.0f}万美元', '1976—1980年投入，持股33.3%'), out=(23.93, '{:.2f}亿美元', '1995年末持股市值（约50%股权）'),
                  mult=(52, '{:.0f}', '倍', '约'), note='1996年起成为全资子公司，不再有市场报价',
                  wis='同样的保障，成本最低者长期胜出：直销省下的佣金，就是对手学不会的护城河。'),
    'amex': dict(n='02', zh='美国运通', en='AMERICAN EXPRESS', yr='1964 · 1995', year=1964, photo='amex',
                 story=['1964年“色拉油丑闻”重创股价，', '他发现：客户依然照常使用运通的服务。'],
                 inv=(12.87, '{:.2f}亿美元', '持股成本（1995年基本买齐，1.52亿股）'), out=(461.05, '{:.2f}亿美元', '2026年9月末市值'),
                 mult=(36, '{:.0f}', '倍', '约'), note='2025年股息4.79亿美元，一年就收回成本的37%',
                 wis='股价下跌不等于价值下跌：判断损伤是否永久，就看客户有没有离开。'),
    'nico': dict(n='03', zh='国民赔偿保险', en='NATIONAL INDEMNITY', yr='1967', year=1967, photo='nico',
                 story=['1967年，以860万美元收购这家奥马哈保险公司，', '伯克希尔的保险版图由此起步。'],
                 inv=(860, '{:,.0f}万美元', '1967年收购价'), out=(1760, '{:,.0f}亿美元', '伯克希尔保险浮存金（2025年末）'), tags=('投入', '如今'),
                 mult=(4500, '{:,.0f}', '倍', '约'), mult_cap='浮存金增长（1970年3,900万 → 2025年）', note='浮存金不是利润，而是可以长期运用的资金',
                 wis='保险先收钱、后赔付：只要承保不亏，浮存金就是零成本的长期资本。'),
    'sees': dict(n='04', zh='喜诗糖果', en="SEE'S CANDIES", yr='1972', year=1972, photo='sees',
                 story=['1972年以2,500万美元买下，', '当时年税前利润约400万美元。'],
                 inv=(2500, '{:,.0f}万美元', '1972年收购价'), out=(19, '{:.0f}亿美元', '累计税前利润（至2014年，此后未再公布）'),
                 mult=(76, '{:.0f}', '倍', '约'), note='其间只追加了4,000万美元投资',
                 wis='好生意不靠追加资本就能多赚钱，多出的现金还能去买下一门好生意。'),
    'wapo': dict(n='05', zh='华盛顿邮报', en='THE WASHINGTON POST', yr='1973', year=1973, photo='wapo',
                 story=['1973年，市场给它的估值约1亿美元，', '业内普遍认为它值4亿至5亿美元。'],
                 inv=(1060, '{:,.0f}万美元', '1973年买入'), out=(12.16, '{:.2f}亿美元', '2014年3月末持股市值'),
                 mult=(115, '{:.0f}', '倍', '约'), note='2014年用这批股票换回迈阿密电视台WPLG等资产',
                 wis='价值取决于企业未来的现金，价格取决于今天的情绪；两者背离，就是机会。'),
    'coke': dict(n='06', zh='可口可乐', en='COCA-COLA', yr='1988 — 1994', year=1988, photo='coke', voice='coke',
                 inv=(12.99, '{:.2f}亿美元', '买入4亿股（至今未卖）'), out=(344.32, '{:.2f}亿美元', '2026年9月末市值'),
                 mult=(26.5, '{:.1f}', '倍', '约'), note='2025年股息8.16亿美元，一年就收回成本的63%',
                 wis='品牌占据心智，多收一美分，顾客也不会走。'),
    'byd': dict(n='08', zh='比亚迪', en='BYD', yr='2008', year=2008, photo='byd', voice='byd', footage=True,
                inv=(2.32, '{:.2f}亿美元', '买入2.25亿股'), out=(69.36, '约{:.0f}亿美元', '2022—2025年分批卖出所得'),
                mult=(30, '{:.0f}', '倍', '约'), note='2025年已全部卖出',
                wis='投资最终是投人：一流的企业家，会把行业的增长变成公司的利润。'),
    'moody': dict(n='07', zh='穆迪', en="MOODY'S", yr='1999 — 2000', year=2000, photo='moody', cap='纽约世贸中心7号楼 · 穆迪总部',
                  story=['1999—2000年买入邓白氏，拆分后持有穆迪约15%；', '2009年起卖出近半，剩下的2,467万股至今未卖。'],
                  inv=(2.48, '{:.2f}亿美元', '剩余2,467万股的成本'), out=(112.03, '{:.2f}亿美元', '2026年9月末市值'),
                  mult=(45, '{:.0f}', '倍', '约'), note='2025年股息9,300万美元，一年就收回成本的37%',
                  wis='评级是发债的通行证：发行人绕不开，新对手进不来，提价几乎不需要追加资本。'),
    'bnsf': dict(n='09', zh='BNSF铁路', en='BURLINGTON NORTHERN SANTA FE', yr='2009 — 2010', year=2009.6, photo='bnsf',
                 story=['2009年11月宣布：以每股100美元，', '收购尚未持有的77.4%股份，伯克希尔史上最大收购。'],
                 inv=(345, '{:.0f}亿美元', '2010年收购时的股权价值'), out=(44, '{:.0f}亿美元', '2025年分红'),
                 mult=(13, '{:.0f}', '%', '约'), mult_cap='一年分红 ÷ 收购价', note='2025年经营现金流81亿美元；近五年平均每年分红41亿美元',
                 wis='无法复制的铁路网，加上持续增长的货运需求，就是源源不断的现金。'),
    'apple': dict(n='10', zh='苹果', en='APPLE', yr='2016', year=2016, photo='apple',
                  story=['2016年起买入，2018年起一直是伯克希尔第一大持仓；', '2024年起卖出约四分之三，至今仍是第一大持仓。'],
                  inv=(62.55, '{:.2f}亿美元', '剩余2.28亿股的成本'), out=(759.01, '{:.2f}亿美元', '2026年9月末市值'),
                  mult=(12, '{:.0f}', '倍', '约'), note='2021年末全部9.08亿股，成本311亿、市值1,612亿美元',
                  wis='护城河在用户心里：离不开的产品，才有长期的定价权。'),
}
VOICE = json.load(open(os.path.join(HERE, 'voice.json')))
ZH = {'sweet': ['投资的诀窍，就是坐在那里，看着一个又一个球飞过，', '等那个正好落在你“甜蜜区”的球。', '就算旁人大喊“挥棒啊，你这个懒虫”，也别理他们。'],
      'coke': ['每份多卖一美分，每天就是2,000万美元，', '一年就是73亿美元——只因为多了一美分。'],
      'byd': ['我不懂，但我对查理有足够的信心：', '在这件事上，他懂得比我多得多。而他是对的。'],
      'circle': ['这些年来，你会形成很多“过滤器”。', '我很清楚什么是我的“能力圈”，', '所以我待在圈内，不去操心圈外的事。']}
SRC = {'sweet': 'HBO纪录片《成为沃伦·巴菲特》（2017）', 'coke': 'HBO纪录片《成为沃伦·巴菲特》（2017）',
       'byd': 'Fox Business 专访（2010）', 'circle': 'HBO纪录片《成为沃伦·巴菲特》（2017）'}


def words(name):
    """原声逐词时间（相对片段开头），把被拆开的 "$7" ".3" 合并"""
    out = []
    for w, t in VOICE['clips'][name]['words']:
        if out and w.startswith('.') and w[1:2].isdigit(): out[-1] = (out[-1][0] + w, out[-1][1])
        else: out.append((w, t))
    return out


_env = {}


def voice_env(name):
    """原声振幅包络（每 1/30 秒一个值），画声波用"""
    if name not in _env:
        v, sr = sf.read(os.path.join(WK, f'voice_{name}.wav'), dtype='float32')
        hop = sr // 30; n = len(v) // hop
        e = np.sqrt((v[:n * hop].reshape(n, hop) ** 2).mean(1)); e = e / (e.max() + 1e-9)
        _env[name] = (e, len(v) / sr)
    return _env[name]


# ------------------------------------------------------------------ 素材缓存
_cache = {}
CROP = {'amex': (0.13, 0.17, 0.87, 0.49)}   # 美国运通卡片照：只保留卡面上半部分，去掉持卡人姓名与卡号（隐私）


def photo(pid, bw=False, neutral=False):
    k = (pid, bw, neutral)
    if k not in _cache:
        img = read_rgb(os.path.join(A, pid + '.jpg'))
        if pid in CROP:
            x0, y0, x1, y1 = CROP[pid]; h, w = img.shape[:2]
            img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        _cache[k] = grade(img, bw=bw, neutral=neutral)
    return _cache[k]


def get_print(pid, **kw):
    k = ('print', pid, tuple(sorted(kw.items())))
    if k not in _cache: _cache[k] = Print(photo(pid), **kw)
    return _cache[k]


_foot = {}


def footage_frame(t):
    """比亚迪段真实影像：按时间取帧（30fps），统一调色"""
    if 'frames' not in _foot:
        cap = cv2.VideoCapture(os.path.join(WK, 'byd_footage.mp4')); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f[:, :, ::-1].astype(np.float32) / 255)
        _foot['frames'] = fr
    fr = _foot['frames']; i = int(np.clip(t * 30, 0, len(fr) - 1))
    g = fr[i]; lum = g.mean(2, keepdims=True)
    return np.clip((lum + (g - lum) * 0.75) * np.array([1.03, 1.0, 0.95], np.float32) * 1.05, 0, 1)


# ------------------------------------------------------------------ 版式（竖版为主）
if VERT:
    L = dict(x=80, idx_y=868, name_x=232, name_y=826, en_y=866, yr_y=910, rule_y=948, story_y=1012, ret_y=1140,
             wis_y=1520, tl_y=1712, tl_x0=90, tl_x1=990, text_w=920, mult_x=1000)
else:
    L = dict(x=150, idx_y=205, name_x=300, name_y=170, en_y=210, yr_y=252, rule_y=290, story_y=350, ret_y=470,
             wis_y=900, tl_y=1018, tl_x0=170, tl_x1=1750, text_w=760, mult_x=900)


def tl_x(year):
    return L['tl_x0'] + (year - 1950) / (2025 - 1950) * (L['tl_x1'] - L['tl_x0'])


ORDER = [n for n, _, _ in SECTIONS if n in CASES]
_dots = {}


def dot(r):
    if r not in _dots:
        n = int(r * 3) * 2 + 1; yy, xx = np.mgrid[:n, :n] - n // 2
        _dots[r] = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 1.6) ** 2)).astype(np.float32)
    return _dots[r]


def draw_timeline(f, t, a):
    """底部动态时间轴：1950—2025，十个案例的年份节点；当前案例点亮，光点在节点间滑动"""
    if a <= 0.002: return
    y = L['tl_y']; x0, x1 = L['tl_x0'], L['tl_x1']
    hline(f, x0, x1, y, GREY, 0.35 * a)
    for yr in (1950, 1975, 2000, 2025):
        draw_text(f, str(yr), tl_x(yr), y + 34, 'num', 22, GREY, 0.75 * a, 'c', track=0.08)
        f[y - 6:y + 7, int(tl_x(yr))] = f[y - 6:y + 7, int(tl_x(yr))] * (1 - 0.4 * a) + GREY * 0.4 * a
    cur, pos = -1, None
    for k, n in enumerate(ORDER):
        if t >= section(n)[0] - 0.6: cur = k
    if cur >= 0:
        t0, _ = section(ORDER[cur]); y_now = CASES[ORDER[cur]]['year']
        y_prev = CASES[ORDER[cur - 1]]['year'] if cur > 0 else 1950
        pos = tl_x(y_prev + (y_now - y_prev) * smooth((t - (t0 - 0.6)) / 1.0))
        f[y - 1:y + 1, int(x0):int(pos)] = f[y - 1:y + 1, int(x0):int(pos)] * (1 - 0.85 * a) + GOLD * 0.85 * a
    for k, n in enumerate(ORDER):
        c = CASES[n]; x = tl_x(c['year']); on = k <= cur
        col = GOLD_HI if k == cur else (IVORY if on else DIM)
        sp = dot(8 if k == cur else 4.5)
        add_mask(f, x - sp.shape[1] / 2, y - sp.shape[0] / 2, sp, col * (0.95 if on else 0.6) * a)
        if k == cur:
            g = dot(20); add_mask(f, x - g.shape[1] / 2, y - g.shape[0] / 2, g, GOLD * 0.22 * a)
            draw_text(f, c['yr'].split(' ')[0], x, y - 22, 'num', 26, GOLD_HI, a, 'c', track=0.05)
    if pos is not None:
        g = dot(11); add_mask(f, pos - g.shape[1] / 2, y - g.shape[0] / 2, g, np.array([1, .95, .8], np.float32) * 0.8 * a)


_CJK = re.compile(r'([　-鿿＀-￯]+)')


def mixed_width(s, size):
    w = 0
    for part in _CJK.split(s):
        if not part: continue
        if _CJK.fullmatch(part): w += text_mask(part, 'sans_med', int(size * 0.42))[0].shape[1] + 10
        else: w += text_mask(part, 'num', size)[0].shape[1] + 2
    return w


def draw_mixed(f, s, x, y, size, color, a, glow=0.0, align='l'):
    """数字用 Source Serif 4（等高数字），汉字单位用思源黑体（约 0.42 倍字号），基线对齐"""
    if align != 'l': x -= mixed_width(s, size) * (0.5 if align == 'c' else 1.0)
    xx = x
    for part in _CJK.split(s):
        if not part: continue
        if _CJK.fullmatch(part):
            xx += draw_text(f, part, xx + 5, y, 'sans_med', int(size * 0.42), GOLD if np.ndim(color) == 2 else color, a, 'l') + 10
        else:
            xx += draw_text(f, part, xx, y, 'num', size, color, a, 'l', glow=glow) + 2
    return xx - x


def count(v, fmt, u):
    x = v * ease_out(u)
    return fmt.format(round(x) if ('.0f' in fmt) else x)


def draw_stagger(f, s, x, y, name, size, color, a, lt, t0, step=0.045, track=0.06, rise=12):
    """逐字出现：每个字晚 step 秒淡入并轻微上浮"""
    fnt = E.font(name, size); xx = x
    for i, ch in enumerate(s):
        ai = a * fade(lt, t0 + i * step, 0.35)
        if ai > 0.002 and ch.strip():
            draw_text(f, ch, xx, y, name, size, color, ai, 'l', rise=rise * (1 - ease_out((lt - t0 - i * step) / 0.5)))
        xx += fnt.getlength(ch) + track * size
    return xx - x


def sweep(f, x0, y0, x1, y1, u, strength=0.8):
    """一道斜向流光扫过 [x0,x1]×[y0,y1]，只提亮已有的亮部（文字）"""
    if not (0 < u < 1): return
    x0, y0, x1, y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, W)), int(min(y1, H))
    if x1 <= x0 or y1 <= y0: return
    xs = np.arange(x0, x1)[None, :] + np.arange(y1 - y0)[:, None] * 0.5
    pos = x0 - 60 + u * (x1 - x0 + 120)
    band = np.exp(-((xs - pos) / 26) ** 2)[..., None]
    sub = f[y0:y1, x0:x1]; lum = sub.mean(2, keepdims=True)
    sub += band * np.clip(lum - 0.25, 0, 1) * strength


def wrap_cn(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


def wrap_px(s, name, size, width):
    """中文按像素宽度折行，尽量在标点后断开，避免孤字"""
    fnt = E.font(name, size)
    if fnt.getlength(s) <= width: return [s]
    n = len(s); best = None
    for i in range(int(n * 0.35), int(n * 0.75) + 1):
        a_, b_ = s[:i], s[i:]
        if fnt.getlength(a_) > width or fnt.getlength(b_) > width: continue
        score = abs(len(a_) - len(b_)) - (14 if a_[-1] in '，：；、——。' else 0) + (4 if b_[0] in '，。：；、' else 0)
        if best is None or score < best[0]: best = (score, i)
    if best is None: return wrap_cn(s, max(1, int(width / size)))
    return [s[:best[1]], s[best[1]:]]


def draw_voice_lines(f, name, vt, x, y, a, en_size, zh_size, width, align):
    """原声字幕：英文按说话时间逐词浮现，中文译文整句淡入"""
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
        for w, t in ln:                                   # 按笔位（含字距）放每个词，再减去墨迹左边距
            ink = fnt.getbbox(w, anchor='ls')[0] - 2
            draw_text(f, w, x0 + pen + ink, y + j * lh, 'num_it', en_size, IVORY, a * fade(vt, t - 0.12, 0.25), 'l')
            pen += fnt.getlength(w + ' ')
    yz = y + len(lines) * lh + zh_size * 0.75
    for ln in ZH[name]:
        for part in wrap_px(ln, 'sans_med', zh_size, width):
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


# ------------------------------------------------------------------ 案例
def case_bg(f, name, t):
    t0, t1 = section(name); c = CASES[name]
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    f[:] = get_print(c['photo']).bg * (1.0 + 0.05 * p)


def draw_return(f, c, x, y, lt, a, t_in, compact=False):
    """收益模块：左侧“投入 → 回报”两行数字滚动；右侧大号倍数从 1 滚动到最终值"""
    (vi, fi, li), (vo, fo, lo) = c['inv'], c['out']
    size = 52 if compact else 62
    t1, t2 = c.get('tags', ('投入', '回报'))
    rows = [(t1, vi, fi, li, t_in, SOFT), (t2, vo, fo, lo, t_in + 0.7, GOLD_HI)]
    gap = 84 if compact else 108
    for k, (tag, v, fm, lab, ti, col) in enumerate(rows):
        yy = y + k * gap; aa = a * fade(lt, ti, 0.4); u = clamp01((lt - ti) / 1.1)
        if aa <= 0.002: continue
        draw_text(f, tag, x, yy + 4, 'sans_bold', 25, GOLD if k else SOFT, aa, 'l', track=0.3)
        w = draw_mixed(f, count(v, fm, u), x + 78, yy + 8, size, col, aa)
        draw_text(f, lab, x + 78, yy + (38 if compact else 46), 'sans_med', 22, SOFT, aa * 0.9, 'l', track=0.04)
    # 箭头：投入 → 回报
    aa = a * fade(lt, t_in + 0.45, 0.4)
    if aa > 0.002:
        ax = x + 28; y0_, y1_ = y + 18, y + gap - 30
        f[int(y0_):int(y1_), ax:ax + 2] = f[int(y0_):int(y1_), ax:ax + 2] * (1 - 0.7 * aa) + GOLD * 0.7 * aa
        for d in range(7):                                    # 小箭头（画出来，不用字符）
            yy_ = int(y1_ + d); f[yy_, ax - 6 + d:ax + 8 - d] = f[yy_, ax - 6 + d:ax + 8 - d] * (1 - 0.8 * aa) + GOLD * 0.8 * aa
    # 倍数 / 直观指标
    m = c.get('mult')
    if m:
        v, fm, unit, pre = m; ti = t_in + 1.2; u = clamp01((lt - ti) / 1.5); aa = a * fade(lt, ti, 0.35)
        if aa > 0.002:
            num = fm.format(1 + (v - 1) * ease_out(u)) if unit == '倍' else fm.format(v * ease_out(u))
            big = 104 if compact else 136
            if len(fm.format(v)) >= 5: big = int(big * 0.8)        # “4,500”这类长数字缩小，避免挤到左栏
            mx = L['mult_x']; my = y + (gap if compact else gap) + (8 if compact else 20)
            wn = text_mask(num, 'num', big)[0].shape[1]
            wu = text_mask(unit, 'serif_bold' if _CJK.search(unit) else 'num', 40)[0].shape[1]
            x0 = mx - wn - wu - 8
            if pre: draw_text(f, pre, x0 - 10, my, 'serif_bold', 36, SOFT, aa, 'r')
            draw_text(f, num, x0, my, 'num', big, gold_ramp(240), aa, 'l', glow=0.10 + 0.10 * math.exp(-max(0, lt - ti - 1.5) * 3))
            draw_text(f, unit, x0 + wn + 8, my, 'serif_bold' if _CJK.search(unit) else 'num', 40, GOLD_HI, aa, 'l')
            cap = c.get('mult_cap', '投资回报倍数' if unit == '倍' else '')
            if cap: draw_text(f, cap, mx, my + 42, 'sans_med', 22, SOFT, aa * 0.9, 'r', track=0.04)
            sweep(f, x0 - 40, my - big, mx + 20, my + 10, (lt - ti - 1.6) / 1.0, 0.7)
    if c.get('note'):
        ny = y + gap * 2 + (2 if compact else 18)
        draw_text(f, c['note'], x, ny, 'sans_med', 24, SOFT, a * fade(lt, t_in + 1.8, 0.5) * 0.92, 'l', track=0.03)
        return ny + 10
    return y + gap * 2 - 20


def case_fg(f, name, t, a):
    t0, t1 = section(name); c = CASES[name]; lt = t - t0
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    bw, bh, bx, by = E.LAY['box']
    # 照片 / 真实影像（入场时轻微上移）
    rise = 18 * (1 - ease_out(lt / 0.9))
    if c.get('footage') and lt >= 1.8:
        vt = t - VOICE_AT['byd'] + 0.5
        fr = footage_frame(vt)
        sc = min(bw / fr.shape[1], bh / fr.shape[0]) * 1.02
        img = cv2.resize(fr, (int(fr.shape[1] * sc), int(fr.shape[0] * sc)), interpolation=cv2.INTER_CUBIC)
        blur = cv2.GaussianBlur(img, (0, 0), 1.0); img = np.clip(img + 0.5 * (img - blur), 0, 1)
        ah = a * fade(lt, 1.8, 0.5)
        y0, x0 = int(by - img.shape[0] / 2), int(bx - img.shape[1] / 2)
        reg = f[y0:y0 + img.shape[0], x0:x0 + img.shape[1]]
        reg[:] = reg * (1 - ah) + img * ah
        draw_text(f, '2010年 · 巴菲特、芒格与比尔·盖茨接受专访', bx, y0 + img.shape[0] + 40, 'sans_med', 23, SOFT, ah * 0.85, 'c', track=0.04)
        if lt < 2.4: get_print(c['photo']).draw(f, alpha=a * (1 - smooth((lt - 1.8) / 0.5)), k=1.0 + 0.04 * p, dy=rise)
    else:
        pr = get_print(c['photo']); pr.draw(f, alpha=a, k=1.0 + 0.04 * p, dx=-4 + 8 * p, dy=rise)
        if c.get('cap'):                                  # 照片说明（如：这栋楼是谁的总部）
            draw_text(f, c['cap'], bx, by + pr.dh / 2 + 38, 'sans_med', 22, SOFT, a * 0.85 * fade(lt, 0.6, 0.5), 'c', track=0.04)
    x = L['x']
    # 序号：字距从宽收紧 + 一道流光
    tr = 0.02 + 0.25 * (1 - ease_out(lt / 0.9))
    draw_text(f, c['n'], x - 6, L['idx_y'], 'num', 128, gold_ramp(220), a * fade(lt, 0.0, 0.45), 'l', track=round(tr, 2), glow=0.07)
    sweep(f, x - 10, L['idx_y'] - 110, x + 150, L['idx_y'] + 10, (lt - 0.6) / 0.9, 0.8)
    # 公司名逐字出现
    nsize = 56 if len(c['zh']) <= 6 else 50
    draw_stagger(f, c['zh'], L['name_x'], L['name_y'], 'serif_bold', nsize, IVORY, a, lt, 0.15)
    draw_text(f, c['en'], L['name_x'] + 2, L['en_y'], 'en', 21, SOFT, a * fade(lt, 0.45, 0.5), 'l', track=0.28)
    draw_text(f, c['yr'], L['name_x'] + 2, L['yr_y'], 'num', 32, GOLD, a * fade(lt, 0.55, 0.5), 'l', track=0.1)
    # 金色分隔线：从左向右展开
    wv = (L['text_w']) * ease_out((lt - 0.4) / 0.9)
    if wv > 2: hline(f, x, x + wv, L['rule_y'], GOLD, 0.45 * a)
    # 背景故事 / 原声字幕
    y = L['story_y']
    if c.get('voice'):
        vt = t - VOICE_AT[c['voice']]; av = a * fade(vt, -0.6, 0.5)
        voice_badge(f, c['voice'], vt, x, y, av)
        yz = draw_voice_lines(f, c['voice'], vt, x, y + 72, av, 33, 29, L['text_w'], 'l')
        rb = draw_return(f, c, x, yz + 8, lt, a, t_in=0.9, compact=True)
    else:
        for i, s in enumerate(c.get('story', [])):
            for part in wrap_px(s, 'sans_med', 34, L['text_w']):
                draw_text(f, part, x, y, 'sans_med', 34, IVORY, a * fade(lt, 0.7 + 0.25 * i, 0.5) * 0.93, 'l', track=0.03,
                          rise=8 * (1 - ease_out((lt - 0.7 - 0.25 * i) / 0.7)))
                y += 50
        draw_return(f, c, x, L['ret_y'] + (0 if y <= L['story_y'] + 100 else 30), lt, a, t_in=1.4)
    # 第一性原理
    wt = 4.4 if not c.get('voice') else 4.0
    wa = a * fade(lt, wt, 0.6); wy = rb + 94 if c.get('voice') else L['wis_y']
    if os.environ.get('DBG_LAYOUT'): print(name, 'wisdom baseline', wy, 'lines end', wy + 58)
    if wa > 0.002:
        draw_text(f, '第一性原理', x + 2, wy - 50, 'sans_bold', 25, GOLD, wa * 0.95, 'l', track=0.3)
        lw = text_mask('第一性原理', 'sans_bold', 25, 0.3)[0].shape[1]
        draw_text(f, 'FIRST PRINCIPLES', x + lw + 22, wy - 51, 'en', 19, GOLD, wa * 0.7, 'l', track=0.25)
        lines = wrap_px(c['wis'], 'serif_bold', 41, L['text_w'] - 30)
        f[int(wy - 38):int(wy - 38 + 58 * len(lines) + 8), x - 20:x - 16] = \
            f[int(wy - 38):int(wy - 38 + 58 * len(lines) + 8), x - 20:x - 16] * (1 - 0.85 * wa) + GOLD * 0.85 * wa
        for j, s in enumerate(lines):
            draw_text(f, s, x, wy + j * 58, 'serif_bold', 41, IVORY, a * fade(lt, wt + 0.15 * j, 0.6), 'l', track=0.04,
                      rise=8 * (1 - ease_out((lt - wt - 0.15 * j) / 0.8)))


# ------------------------------------------------------------------ 开场 / 片名 / 结尾 / 片尾
_por = {}


def voice_card(f, name, t, a, pid, neutral, caption=None):
    """全屏原声卡：黑白照片 + 逐词英文 + 中文译文 + 声波"""
    t0, t1 = section('open' if name == 'sweet' else 'close'); vt = t - VOICE_AT[name]
    k = (pid, VERT)
    if k not in _por:
        img = photo(pid, bw=True, neutral=neutral)
        if VERT:
            S = 1080; sc = S / img.shape[1]; img = resize_hq(img, S, int(img.shape[0] * sc))[:1060]
            hh = img.shape[0]; ys = np.linspace(0, 1, hh)[:, None]
            m = np.clip((1 - ys) / 0.32, 0, 1) ** 1.5 * np.clip(ys / 0.08, 0, 1) * np.ones((1, S))
        else:
            S = 1080; sc = S / img.shape[0]; img = resize_hq(img, int(img.shape[1] * sc), S)
            ww = img.shape[1]; xs = np.linspace(0, 1, ww)[None, :]
            m = np.clip(xs / 0.4, 0, 1) ** 1.6 * np.ones((S, 1))
        _por[k] = (img, m.astype(np.float32))
    img, m = _por[k]
    p = clamp01((t - t0) / (t1 - t0)); kk = 1.0 + 0.06 * p
    cx, cy = (CX, 140 + img.shape[0] / 2) if VERT else (W - img.shape[1] / 2 + 60, H / 2)
    M = np.float32([[kk, 0, cx - img.shape[1] * kk / 2], [0, kk, cy - img.shape[0] * kk / 2]])
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * a * fade(t, t0 + 0.1, 1.4)
    f[:] = f * (1 - al) + im * al * 0.88
    if caption:
        draw_text(f, caption, CX if VERT else W - 520, (140 + img.shape[0] - 60) if VERT else H - 60, 'sans_med', 23, SOFT,
                  a * fade(t, t0 + 1.0, 1.0) * 0.8, 'c', track=0.04)
    if VERT:
        x, y, align, width = CX, 1290, 'c', 1000
        voice_badge(f, name, vt, CX - 170, 1170, a * fade(vt, -0.5, 0.5))
    else:
        x, y, align, width = 150, 420, 'l', 820
        voice_badge(f, name, vt, x, 330, a * fade(vt, -0.5, 0.5))
    return draw_voice_lines(f, name, vt, x, y, a, 40 if VERT else 40, 31, width, align)


def open_fg(f, t, a):
    voice_card(f, 'sweet', t, a, 'buffett_pitch1995', False, caption='1995年4月，巴菲特在奥马哈为一场小联盟比赛开球')


def title_fg(f, t, a):
    t0, _ = section('title'); lt = t - t0
    cy = 900 if VERT else 470
    draw_text(f, 'TEN GREAT INVESTMENTS', CX, cy - 196, 'num', 24, GOLD, a * fade(lt, 0.0, 0.6), 'c', track=0.5)
    wv = 300 * ease_out((lt - 0.1) / 0.9); hline(f, CX - wv / 2, CX + wv / 2, cy - 166, GOLD, 0.55 * a)
    s1 = '巴菲特'; w1 = sum(E.font('serif_bold', 70).getlength(ch) + 0.3 * 70 for ch in s1) - 0.3 * 70
    draw_stagger(f, s1, CX - w1 / 2, cy - 72, 'serif_bold', 70, IVORY, a, lt, 0.1, step=0.07, track=0.3)
    s2 = '十大成功投资'; w2 = sum(E.font('serif_black', 112).getlength(ch) + 0.06 * 112 for ch in s2) - 0.06 * 112
    draw_stagger(f, s2, CX - w2 / 2, cy + 70, 'serif_black', 112, IVORY, a, lt, 0.35, step=0.06, track=0.06, rise=16)
    sweep(f, CX - w2 / 2 - 40, cy - 50, CX + w2 / 2 + 40, cy + 100, (lt - 1.2) / 1.1, 0.6)
    draw_text(f, '十笔投资，一以贯之：只在好球区挥棒', CX, cy + 170, 'sans_med', 34, GOLD_HI, a * fade(lt, 1.0, 0.7), 'c', track=0.08)


def close_fg(f, t, a):
    voice_card(f, 'circle', t, a, 'buffett_portrait', True)
    t0, _ = section('close'); lt = t - t0
    items = ['看得懂', '好生意', '好价格', '长期持有']
    if VERT:
        xs = [CX - 345, CX - 115, CX + 115, CX + 345]
        for k, s in enumerate(items):
            aa = a * fade(lt, 10.0 + 0.35 * k, 0.5)
            draw_text(f, s, xs[k], 1770, 'serif_bold', 38, GOLD_HI, aa, 'c', track=0.12, rise=10 * (1 - ease_out((lt - 10 - 0.35 * k) / 0.7)))
            if k: draw_text(f, '·', (xs[k] + xs[k - 1]) / 2, 1770, 'serif_semi', 38, GOLD, aa * 0.7, 'c')
    else:
        for k, s in enumerate(items):
            draw_text(f, s, 150 + k * 200, 900, 'serif_semi', 38, GOLD_HI, a * fade(lt, 10.0 + 0.35 * k, 0.5), 'l', track=0.12)


_end = {}


def end_fg(f, t, a):
    t0, _ = section('end'); lt = t - t0
    LOGO = 240 if VERT else 210
    if 'logo' not in _end:
        rgb, la = load_logo(LOGO); g = cv2.GaussianBlur(np.pad(la, 60), (0, 0), 24); _end.update(logo=(rgb, la), glow=g)
    rgb, la = _end['logo']
    ly = 680 if VERT else 330; ty = 1050 if VERT else 668; sy = 1104 if VERT else 718
    al = a * fade(lt, 0.0, 0.8); x0 = CX - LOGO // 2
    add_mask(f, x0 - 60, ly - 60, _end['glow'], np.array([110, 175, 255], np.float32) / 255 * 0.28 * al)
    reg = f[ly:ly + LOGO, x0:x0 + LOGO]; aa = (la * al)[..., None]; reg *= (1 - aa); reg += rgb * aa
    draw_text(f, '巴芒价值', CX, ty, 'serif_black', 84, gold_ramp(150), a * fade(lt, 0.3, 0.9), 'c', track=0.12, glow=0.10)
    m, _ = text_mask('巴芒价值', 'serif_black', 84, 0.12)
    draw_text(f, 'BUFFETT · MUNGER', CX, sy, 'corm_semi', 24, np.array(SUB_GOLD, np.float32) / 255, a * fade(lt, 0.6, 0.9), 'c',
              width=m.shape[1] - 8)
    sweep(f, CX - 260, ty - 100, CX + 260, sy + 12, (lt - 1.4) / 1.4, 0.8)


# ------------------------------------------------------------------ 全局
rng = np.random.default_rng(1951)
yy_, xx_ = np.mgrid[:H, :W].astype(np.float32)
_r = np.sqrt(((xx_ - W / 2) / (W / 2)) ** 2 + ((yy_ - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGNETTE = (1 - 0.38 * np.clip((_r - 0.45) / 0.55, 0, 1) ** 1.8)[..., None].astype(np.float32)
if VERT:   # 竖版：照片下方的文字区压暗，保证可读
    TEXT_SHADE = (1 - 0.5 * np.clip((yy_ - 720) / 300, 0, 1))[..., None].astype(np.float32)
else:
    TEXT_SHADE = (1 - 0.45 * np.clip(1 - xx_ / 1150, 0, 1) ** 1.2)[..., None].astype(np.float32)
del yy_, xx_, _r
NOISE = [cv2.GaussianBlur(rng.normal(0, 1, (H + 64, W)).astype(np.float32), (0, 0), 0.7) * 2.2 for _ in range(4)]
HUD = Hud(frame_w=W)
END_T = bar_t(END_BAR)


def weight_bg(name, t):
    t0, t1 = section(name); a = 1.0
    if t0 > 0: a *= smooth((t - (t0 - 0.6)) / 1.2)
    if t1 < DURATION - 0.1: a *= 1 - smooth((t - (t1 - 0.6)) / 1.2)
    return a


def fg_alpha(name, t):
    t0, t1 = section(name); a = 1.0
    if t0 > 0: a *= smooth((t - (t0 - 0.05)) / 0.55)
    if name != 'end': a *= 1 - smooth((t - (t1 - 0.55)) / 0.57)
    return a


def render(t):
    out = np.zeros((H, W, 3), np.float32); buf = np.empty_like(out)
    for n, _, _ in SECTIONS:                                   # 背景：交叉溶解
        w = weight_bg(n, t)
        if w <= 0.001: continue
        if n in CASES: case_bg(buf, n, t); buf *= TEXT_SHADE
        else: buf[:] = 0.012
        out += buf * w
    # 颗粒只加在背景上，文字和数字保持干净锐利
    k = int(t * FPS); o = (k * 37) % 64; n_ = NOISE[k % 4][o:o + H]
    lum = out.mean(2, keepdims=True); out += n_[..., None] * (0.004 + 0.010 * np.sqrt(np.clip(lum, 0, 1)))
    out *= VIGNETTE
    for n, _, _ in SECTIONS:                                   # 前景：先淡出再淡入
        t0, t1 = section(n)
        if not (t0 - 0.1 <= t <= t1 + 0.1): continue
        a = fg_alpha(n, t)
        if a <= 0.002: continue
        if n in CASES: case_fg(out, n, t, a)
        elif n == 'open': open_fg(out, t, a)
        elif n == 'title': title_fg(out, t, a)
        elif n == 'close': close_fg(out, t, a)
        elif n == 'end': end_fg(out, t, a)
    c0 = section('geico')[0]; c1 = section('apple')[1]
    draw_timeline(out, t, fade(t, c0 - 0.3, 0.8, c1 - 0.5, 0.6))
    out *= 1 - smooth((t - (DURATION - 1.0)) / 1.0)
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
