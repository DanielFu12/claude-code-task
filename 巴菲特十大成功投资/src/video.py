"""《巴菲特十大成功投资》逐帧渲染（横版 1920×1080 / 竖版 1080×1920，30fps，约 147 秒）。

画面结构：
  冷开场   巴菲特原声“好球区”：黑白照片 + 英文原话随声音逐词出现 + 中文译文 + 声波
  片名     巴菲特十大成功投资
  十个案例 每个 4 小节（可口可乐、比亚迪 5 小节）：
           序号 / 公司名 / 年份 → 一句背景 → 动态数据（数字滚动 + 对比条形图）→ 投资智慧
           右侧（竖版在上方）是真实照片；比亚迪段换成 2010 年巴菲特本人谈比亚迪的真实影像
           底部常驻动态时间轴 1950—2025，当前案例的年份点亮
  结尾     巴菲特原声“能力圈” + 四句总结 → 品牌片尾
用法：python3 src/video.py chunk <起始帧> <结束帧> <输出.mp4>
      python3 src/video.py still <秒数> <输出.png>；前面加 ORIENT=v 渲染竖版
"""
import sys, os, math, json, subprocess
import numpy as np, cv2
from PIL import Image
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import engine as E
from engine import (draw_text, text_mask, add_mask, hline, gold_ramp, fade, smooth, ease_out, clamp01, grade, read_rgb,
                    resize_hq, backdrop, Print, Hud, load_logo, IVORY, GREY, GOLD, GOLD_HI, EN_COL, SUB_GOLD)
from timeline import BAR, DURATION, FPS, END_BAR, SECTIONS, VOICE_AT, bar_t, section

ORIENT = os.environ.get('ORIENT', 'h'); VERT = ORIENT == 'v'
W, H = (1080, 1920) if VERT else (1920, 1080)
CX = W // 2
E.setup(W, H, (960, 600, CX, 470) if VERT else (860, 560, 1390, 430))
E.FONT_DIR = os.path.join(ROOT, 'fonts')
cv2.setNumThreads(1)
A = os.path.join(ROOT, 'assets'); WK = os.path.join(ROOT, 'work')
DIM = np.array([0.42, 0.40, 0.37], np.float32)

# ------------------------------------------------------------------ 十个案例（数据均已核对，出处见 README）
# stats: big=(数值, 格式, 说明)；bars=(标题, (前值, 格式, 标签), (后值, 格式, 标签))
CASES = {
    'geico': dict(n='01', zh='GEICO 政府雇员保险', en='GEICO', yr='1951 · 1976 · 1996', year=1951, photo='geico',
                  story=['1951年，20岁的他敲开GEICO总部的门，', '向高管请教了4个小时的保险生意。'],
                  big=(10282, '{:,.0f} 美元', '1951年买入，占他净资产65%以上'),
                  big2=(23, '{:.0f} 亿美元', '1995年同意收购余下一半股权'),
                  wis='直销带来结构性低成本，对手难以复制。'),
    'amex': dict(n='02', zh='美国运通', en='AMERICAN EXPRESS', yr='1964 · 1995', year=1964, photo='amex',
                 story=['1964年“色拉油丑闻”重创股价，', '他看到的是：客户对品牌的信任并未动摇。'],
                 big=(13, '{:.0f} 亿美元', '伯克希尔累计买入成本（1995年基本完成）'),
                 bars=('每年收到的股息', (0.41, '{:.2f} 亿', '起初'), (3.02, '{:.2f} 亿美元', '2022年')),
                 wis='区分暂时性危机与永久性损伤。'),
    'nico': dict(n='03', zh='国民赔偿保险', en='NATIONAL INDEMNITY', yr='1967', year=1967, photo='nico',
                 story=['1967年，以860万美元收购这家奥马哈保险公司，', '伯克希尔的保险版图由此起步。'],
                 big=(860, '{:,.0f} 万美元', '1967年收购价'),
                 bars=('伯克希尔保险浮存金', (460, '{:,.0f} 亿', '20年前'), (1710, '{:,.0f} 亿美元', '2024年')),
                 wis='浮存金：先收保费、后付理赔，可长期运用的低成本资金。'),
    'sees': dict(n='04', zh='喜诗糖果', en="SEE'S CANDIES", yr='1972', year=1972, photo='sees',
                 story=['1972年以2,500万美元买下，', '当时年税前利润不到500万美元。'],
                 big=(2500, '{:,.0f} 万美元', '1972年收购价'),
                 bars=('1972—2007年', (0.32, '{:.2f} 亿', '追加投入资本'), (13.5, '{:.1f} 亿美元', '累计税前利润')),
                 wis='定价权 + 极少的再投资 = 源源不断的现金。'),
    'wapo': dict(n='05', zh='华盛顿邮报', en='THE WASHINGTON POST', yr='1973', year=1973, photo='wapo',
                 story=['1973年，市场给它的估值约1亿美元，', '而业内普遍认为它值4亿至5亿美元。'],
                 bars=('伯克希尔的投资', (0.1, '{:.1f} 亿', '1973年买入'), (5, '{:.0f} 亿美元', '1995年')),
                 wis='在价格远低于价值时买入。'),
    'coke': dict(n='06', zh='可口可乐', en='COCA-COLA', yr='1988 — 1994', year=1988, photo='coke', voice='coke',
                 big=(13, '{:.0f} 亿美元', '1988—1994年买入4亿股'),
                 bars=('每年收到的股息', (0.75, '{:.2f} 亿', '1994年'), (7.04, '{:.2f} 亿美元', '2022年')),
                 wis='品牌护城河，让股息年年增长。'),
    'byd': dict(n='07', zh='比亚迪', en='BYD', yr='2008', year=2008, photo='byd', voice='byd', footage=True,
                bars=('2.25亿股', (2.32, '{:.2f} 亿', '买入成本'), (19.86, '{:.2f} 亿美元', '2009年末市值')),
                wis='看懂人：卓越的企业家，加上正在兴起的产业。'),
    'gs': dict(n='08', zh='高盛', en='GOLDMAN SACHS', yr='2008', year=2008.6, photo='gs',
               story=['2008年9月，金融危机最深处，', '伯克希尔向高盛投资50亿美元。'],
               big=(10, '{:.0f}%', '永续优先股年股息率'),
               big2=(50, '{:.0f} 亿美元', '另获认股权证：每股115美元认购'),
               wis='别人恐惧时贪婪：危机中，现金就是底气。'),
    'bnsf': dict(n='09', zh='伯灵顿北方圣太菲铁路', en='BNSF RAILWAY', yr='2009 — 2010', year=2009.4, photo='bnsf',
                 story=['2009年11月宣布：以每股100美元，', '收购尚未持有的77.4%股份。'],
                 big=(440, '约 {:,.0f} 亿美元', '交易总价值（含约100亿美元债务）· 伯克希尔史上最大收购'),
                 wis='押注美国：买下难以复制的稀缺资产。'),
    'apple': dict(n='10', zh='苹果', en='APPLE', yr='2016', year=2016, photo='apple',
                  story=['2016年起买入，', '后来成为伯克希尔第一大持仓。'],
                  bars=('9.08亿股', (311, '{:,.0f} 亿', '买入成本'), (1612, '{:,.0f} 亿美元', '2021年末市值')),
                  wis='看懂消费者：用户离不开的产品，就是护城河。'),
}
VOICE = json.load(open(os.path.join(HERE, 'voice.json')))
ZH = {'sweet': ['投资的诀窍，就是坐在那里，看着一个又一个球飞过，', '等那个正好落在你“甜蜜区”的球。', '就算旁人大喊“挥棒啊，你这个懒虫”，也别理他们。'],
      'coke': ['每份多卖一美分，每天就是2,000万美元，', '一年就是73亿美元——只因为多了一美分。'],
      'byd': ['我不懂，但我对查理有足够的信心：', '在这件事上，他懂得比我多得多。而他是对的。'],
      'circle': ['这些年来，你会形成很多“过滤器”。我很清楚什么是我的“能力圈”。', '所以我待在圈内，不去操心圈外的事。']}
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


# ------------------------------------------------------------------ 版式
if VERT:
    L = dict(x=80, idx_y=900, name_x=250, name_y=866, en_y=908, yr_y=950, story_y=1036, data_y=1130, wis_y=1566,
             tl_y=1690, tl_x0=90, tl_x1=990, text_w=920, bar_w=520, vdata=(80, 1320), vbars=(520, 1340), vbar_w=300)
else:
    L = dict(x=150, idx_y=205, name_x=150, name_y=298, en_y=340, yr_y=386, story_y=452, data_y=548, wis_y=930,
             tl_y=1018, tl_x0=170, tl_x1=1750, text_w=760, bar_w=420, vdata=(150, 680), vbars=(990, 745), vbar_w=420)


def tl_x(year):
    return L['tl_x0'] + (year - 1950) / (2025 - 1950) * (L['tl_x1'] - L['tl_x0'])


ORDER = [n for n, _, _ in SECTIONS if n in CASES]


def draw_timeline(f, t, a):
    """底部动态时间轴：1950—2025，十个案例的年份节点；当前案例点亮，光点在节点间滑动"""
    if a <= 0.002: return
    y = L['tl_y']; x0, x1 = L['tl_x0'], L['tl_x1']
    hline(f, x0, x1, y, GREY, 0.35 * a)
    for yr in (1950, 1975, 2000, 2025):
        draw_text(f, str(yr), tl_x(yr), y + 30, 'corm', 18, GREY, 0.6 * a, 'c', track=0.1)
        f[y - 5:y + 6, int(tl_x(yr))] = f[y - 5:y + 6, int(tl_x(yr))] * (1 - 0.4 * a) + GREY * 0.4 * a
    # 当前位置（在案例之间平滑滑动）
    cur, pos = -1, None
    for k, n in enumerate(ORDER):
        t0, t1 = section(n)
        if t >= t0 - 0.6: cur = k
    if cur >= 0:
        t0, _ = section(ORDER[cur]); y_now = CASES[ORDER[cur]]['year']
        y_prev = CASES[ORDER[cur - 1]]['year'] if cur > 0 else 1950
        pos = tl_x(y_prev + (y_now - y_prev) * smooth((t - (t0 - 0.6)) / 1.0))
        if t >= section('close')[0]: pos = tl_x(2025) if False else pos
        lit = pos
        f[y - 1:y + 1, int(x0):int(lit)] = f[y - 1:y + 1, int(x0):int(lit)] * (1 - 0.8 * a) + GOLD * 0.8 * a
    for k, n in enumerate(ORDER):
        c = CASES[n]; x = tl_x(c['year'])
        on = k <= cur
        col = GOLD_HI if k == cur else (IVORY if on else DIM)
        r = 7 if k == cur else 4
        sp = dot(r); add_mask(f, x - sp.shape[1] / 2, y - sp.shape[0] / 2, sp, col * (0.9 if on else 0.6) * a)
        if k == cur:
            g = dot(18); add_mask(f, x - g.shape[1] / 2, y - g.shape[0] / 2, g, GOLD * 0.25 * a)
            lab = c['yr'].split(' ')[0]
            draw_text(f, lab, x, y - 20, 'corm_semi', 22, GOLD_HI, a, 'c', track=0.05)
    if pos is not None:
        g = dot(10); add_mask(f, pos - g.shape[1] / 2, y - g.shape[0] / 2, g, np.array([1, .95, .8], np.float32) * 0.8 * a)


_dots = {}


def dot(r):
    if r not in _dots:
        n = int(r * 3) * 2 + 1; yy, xx = np.mgrid[:n, :n] - n // 2
        _dots[r] = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 1.6) ** 2)).astype(np.float32)
    return _dots[r]


import re
_CJK = re.compile(r'([\u3000-\u9fff\uff00-\uffef]+)')


def draw_mixed(f, s, x, y, size, color, a, glow=0.0):
    """数字用 Cormorant，汉字（单位）用思源宋体、字号缩小，基线对齐；左对齐，返回总宽度"""
    xx = x
    for part in _CJK.split(s):
        if not part: continue
        if _CJK.fullmatch(part):
            cs = int(size * 0.40) if size > 40 else int(size * 0.72)
            xx += draw_text(f, part, xx + 4, y, 'serif_semi', cs, GOLD if np.ndim(color) == 2 else color, a, 'l') + 8
        else:
            part = part.strip(' ') if not part.strip() == '' else part
            if part.strip() == '': xx += size * 0.15; continue
            xx += draw_text(f, part, xx, y, 'corm_semi', size, color, a, 'l', glow=glow) + 2
    return xx - x


def count(v, fmt, u):
    """数字滚动：u 从 0 到 1"""
    x = v * ease_out(u)
    if v >= 100 and '{:,.0f}' in fmt: x = round(x)
    return fmt.format(x)


def draw_bars(f, spec, x, y, lt, a, bw=None):
    """对比条形图：前值短条先长出，后值长条再长出，数字同步滚动"""
    title, (va, fa, la), (vb, fb, lb) = spec
    draw_text(f, title, x, y, 'serif_reg', 24, GREY, a * fade(lt, 1.2, 0.5), 'l', track=0.08)
    BW = bw or L['bar_w']
    for i, (v, fm, lab, t_in, col) in enumerate([(va, fa, la, 1.4, IVORY), (vb, fb, lb, 2.0, GOLD_HI)]):
        u = clamp01((lt - t_in) / 1.1)
        yy = y + 28 + i * 58
        w = max(4, BW * v / vb) * ease_out(u)
        aa = a * fade(lt, t_in, 0.3)
        if aa <= 0.002: continue
        bar_col = (gold_ramp(16)[None, :, :].transpose(1, 0, 2)[:, 0] if i == 1 else None)
        region = f[yy:yy + 16, x:x + int(w)]
        c = GOLD if i == 1 else np.array([0.62, 0.60, 0.56], np.float32)
        region[:] = region * (1 - 0.9 * aa) + c * 0.9 * aa
        draw_mixed(f, count(v, fm, u), x + int(w) + 14, yy + 18, 34 if i == 1 else 28, col, aa)
        draw_text(f, lab, x, yy + 44, 'sans_light', 17, GREY, aa * 0.85, 'l', track=0.05)


def draw_big(f, spec, x, y, lt, a, t_in=1.3, size=84):
    v, fm, lab = spec
    u = clamp01((lt - t_in) / 1.2)
    aa = a * fade(lt, t_in, 0.35)
    draw_mixed(f, count(v, fm, u), x - 4, y, size, gold_ramp(200), aa, glow=0.08)
    draw_text(f, lab, x, y + 40, 'serif_reg', 22, GREY, aa * 0.95, 'l', track=0.05)


def wrap_cn(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


def draw_voice_lines(f, name, vt, x, y, a, en_size, zh_size, width, align, zh_gap=None):
    """原声字幕：英文按说话时间逐词浮现，中文译文整句淡入"""
    ws = words(name)
    # 先排版：按宽度断行
    lines, cur = [], []
    fnt = E.font('corm_it', en_size)
    for w, t in ws:
        trial = ' '.join(x_[0] for x_ in cur + [(w, t)])
        if cur and fnt.getlength(trial) > width: lines.append(cur); cur = [(w, t)]
        else: cur.append((w, t))
    lines.append(cur)
    lh = en_size * 1.32
    for j, ln in enumerate(lines):
        full = ' '.join(w for w, _ in ln)
        m, base = text_mask('“' + full + '”' if False else full, 'corm_it', en_size)
        lw = m.shape[1]; xs = x - (lw / 2 if align == 'c' else 0)
        xx = xs
        sp = en_size * 0.20                                     # 词间距
        lw = sum(text_mask(w, 'corm_it', en_size)[0].shape[1] for w, _ in ln) + sp * (len(ln) - 1)
        xx = x - (lw / 2 if align == 'c' else 0)
        for w, t in ln:
            aw = a * fade(vt, t - 0.12, 0.25)
            wm = text_mask(w, 'corm_it', en_size)[0].shape[1]     # 按实际字形宽度排，词距才均匀
            draw_text(f, w, xx, y + j * lh, 'corm_it', en_size, IVORY, aw, 'l')
            xx += wm + sp
    yz = y + len(lines) * lh + (zh_gap or zh_size * 0.9)
    zf = E.font('serif_reg', zh_size); maxc = max(8, int(width / (zh_size * 1.06)))   # 按宽度折行，避免孤字
    for j, ln in enumerate(ZH[name]):
        parts = [ln] if zf.getlength(ln) * 1.05 <= width else wrap_cn(ln, (len(ln) + 1) // 2 if len(ln) <= 2 * maxc else maxc)
        for k, part in enumerate(parts):
            draw_text(f, part, x, yz, 'serif_reg', zh_size, GOLD_HI, a * fade(vt, 0.4, 0.6) * 0.95, align, track=0.04)
            yz += zh_size * 1.5
    return yz


def draw_wave(f, name, vt, x, y, a, n=36, w=4, gap=5, hmax=34):
    e, dur = voice_env(name)
    for k in range(n):
        i = int(vt * 30) - (n - 1 - k)
        v = e[i] if 0 <= i < len(e) and vt <= dur else 0.0
        hh = max(2, int(hmax * v)); xx = int(x + k * (w + gap))
        region = f[int(y - hh / 2):int(y + hh / 2), xx:xx + w]
        region[:] = region * (1 - 0.85 * a) + GOLD * 0.85 * a


def voice_badge(f, name, vt, x, y, a):
    draw_text(f, '巴菲特原声', x, y, 'serif_semi', 24, GOLD, a, 'l', track=0.2)
    draw_wave(f, name, vt, x + 168, y - 9, a)
    draw_text(f, SRC[name], x, y + 30, 'sans_light', 16, GREY, a * 0.8, 'l', track=0.05)


# ------------------------------------------------------------------ 镜头
def case_bg(f, name, t):
    t0, t1 = section(name); c = CASES[name]
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    f[:] = get_print(c['photo']).bg * (1.0 + 0.05 * p)


def case_fg(f, name, t, a):
    t0, t1 = section(name); c = CASES[name]; lt = t - t0
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    # 照片 / 真实影像
    if c.get('footage') and lt >= 1.8:
        vt = t - VOICE_AT['byd'] + 0.5
        fr = footage_frame(vt)
        bw, bh, bx, by = E.LAY['box']; sc = min(bw / fr.shape[1], bh / fr.shape[0]) * 1.02
        img = cv2.resize(fr, (int(fr.shape[1] * sc), int(fr.shape[0] * sc)), interpolation=cv2.INTER_CUBIC)
        blur = cv2.GaussianBlur(img, (0, 0), 1.0); img = np.clip(img + 0.5 * (img - blur), 0, 1)
        ah = a * fade(lt, 1.8, 0.5)
        y0, x0 = int(by - img.shape[0] / 2), int(bx - img.shape[1] / 2)
        reg = f[y0:y0 + img.shape[0], x0:x0 + img.shape[1]]
        reg[:] = reg * (1 - ah) + img * ah
        draw_text(f, '2010年 · 巴菲特、芒格与比尔·盖茨接受专访', bx, y0 + img.shape[0] + 34, 'sans_light', 17, GREY, ah * 0.8, 'c', track=0.05)
        if lt < 2.4: get_print(c['photo']).draw(f, alpha=a * (1 - smooth((lt - 1.8) / 0.5)), k=1.0 + 0.04 * p)
    else:
        get_print(c['photo']).draw(f, alpha=a, k=1.0 + 0.04 * p, dx=-5 + 10 * p)
    # 序号与名称
    x = L['x']
    draw_text(f, c['n'], x - 6, L['idx_y'], 'corm_semi', 120 if VERT else 130, gold_ramp(200), a * fade(lt, 0.05, 0.4), 'l', glow=0.06)
    nx = L['name_x'] + (0 if not VERT else 0)
    name_size = 52 if (VERT or len(c['zh']) > 8) else 62
    if not VERT: name_size = 56 if len(c['zh']) > 8 else 64
    draw_text(f, c['zh'], nx, L['name_y'], 'serif_semi', name_size, IVORY, a * fade(lt, 0.15, 0.45), 'l', track=0.06,
              rise=8 * (1 - ease_out(lt / 0.8)))
    draw_text(f, c['en'], nx + 2, L['en_y'], 'corm_semi', 20, GREY, a * fade(lt, 0.3, 0.45), 'l', track=0.35)
    draw_text(f, c['yr'], nx + 2, L['yr_y'], 'corm_semi', 30, GOLD, a * fade(lt, 0.4, 0.45), 'l', track=0.12)
    # 背景故事 / 原声字幕
    y = L['story_y']
    if c.get('voice'):
        vt = t - VOICE_AT[c['voice']]
        av = a * fade(vt, -0.6, 0.5)
        voice_badge(f, c['voice'], vt, x, y - 6, av)
        draw_voice_lines(f, c['voice'], vt, x, y + 52, av, 30, 24, L['text_w'], 'l', zh_gap=18)
    else:
        for i, s in enumerate(c.get('story', [])):
            draw_text(f, s, x, y + i * 44, 'serif_reg', 28, IVORY, a * fade(lt, 0.6 + 0.2 * i, 0.5) * 0.92, 'l', track=0.04)
    # 数据：普通案例在文字下方；原声案例横版放到照片下方，竖版放到原声字幕下方
    if c.get('voice'):
        bx, by_ = L['vdata']; rx, ry = L['vbars']
        if c.get('big'):
            draw_big(f, c['big'], bx, by_ + 60, lt, a, t_in=0.8, size=76)
            if c.get('bars'): draw_bars(f, c['bars'], rx, ry, lt, a, bw=L['vbar_w'])
        elif c.get('bars'):
            draw_bars(f, c['bars'], bx if VERT else rx, ry, lt, a)
    else:
        yy = L['data_y']
        if c.get('big'):
            sz = 76 if c.get('big2') or c.get('bars') else 92
            draw_big(f, c['big'], x, yy + 70, lt, a, t_in=1.3, size=sz)
            if c.get('big2'):
                draw_big(f, c['big2'], x + (470 if not VERT else 480), yy + 70, lt, a, t_in=2.2, size=76)
            yy += 140
        if c.get('bars'): draw_bars(f, c['bars'], x, yy + 10, lt, a)
    # 投资智慧
    wa = a * fade(lt, 3.2, 0.6)
    wy = L['wis_y']
    draw_text(f, '投资智慧', x, wy - 44, 'serif_semi', 20, GOLD, wa * 0.9, 'l', track=0.3)
    f[int(wy - 36):int(wy + 6), x - 18:x - 15] = f[int(wy - 36):int(wy + 6), x - 18:x - 15] * (1 - 0.8 * wa) + GOLD * 0.8 * wa
    wl = wrap_cn(c['wis'], 19) if VERT and len(c['wis']) > 19 else [c['wis']]
    for j, s in enumerate(wl):
        draw_text(f, s, x, wy + j * 50, 'serif_semi', 36 if VERT else 38, IVORY, wa, 'l', track=0.06,
                  rise=6 * (1 - ease_out((lt - 3.2) / 0.8)))


_por = {}


def voice_card(f, name, t, a, pid, neutral):
    """全屏原声卡：黑白照片 + 逐词英文 + 中文译文 + 声波"""
    t0, t1 = section('open' if name == 'sweet' else 'close'); vt = t - VOICE_AT[name]
    k = (pid, VERT)
    if k not in _por:
        img = photo(pid, bw=True, neutral=neutral)
        if VERT:
            S = 1080; sc = S / img.shape[1]; img = resize_hq(img, S, int(img.shape[0] * sc))[:1060]   # 竖版：照片最多占上方 1060 像素
            hh = img.shape[0]; ys = np.linspace(0, 1, hh)[:, None]
            m = np.clip((1 - ys) / 0.35, 0, 1) ** 1.5 * np.ones((1, S))
        else:
            S = 1080; sc = S / img.shape[0]; img = resize_hq(img, int(img.shape[1] * sc), S)
            ww = img.shape[1]; xs = np.linspace(0, 1, ww)[None, :]
            m = np.clip(xs / 0.4, 0, 1) ** 1.6 * np.ones((S, 1))
        _por[k] = (img, m.astype(np.float32))
    img, m = _por[k]
    p = clamp01((t - t0) / (t1 - t0))
    kk = 1.0 + 0.05 * p
    if VERT:
        cx, cy = CX, 120 + img.shape[0] / 2
    else:
        cx, cy = W - img.shape[1] / 2 + 60, H / 2
    M = np.float32([[kk, 0, cx - img.shape[1] * kk / 2], [0, kk, cy - img.shape[0] * kk / 2]])
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * a * fade(t, t0 + 0.2, 1.5)
    f[:] = f * (1 - al) + im * al * 0.85
    if VERT:
        x, y, align, width = CX, 1240, 'c', 900
        voice_badge(f, name, vt, CX - 160, 1140, a * fade(vt, -0.5, 0.5))
    else:
        x, y, align, width = 150, 420, 'l', 820
        voice_badge(f, name, vt, x, 330, a * fade(vt, -0.5, 0.5))
    yz = draw_voice_lines(f, name, vt, x, y, a, 40 if not VERT else 36, 28 if not VERT else 27, width, align)
    return yz


def open_fg(f, t, a):
    voice_card(f, 'sweet', t, a, 'buffett_1966', False)


def title_fg(f, t, a):
    t0, _ = section('title'); lt = t - t0
    cy = 900 if VERT else 470
    draw_text(f, '1951 — 2016', CX, cy - 120, 'corm_semi', 34, GOLD, a * fade(lt, 0.0, 0.5), 'c', track=0.3)
    draw_text(f, '巴菲特十大成功投资', CX, cy, 'serif_semi', 84 if VERT else 104, IVORY, a * fade(lt, 0.05, 0.6), 'c',
              track=0.08, glow=0.16, rise=10 * (1 - ease_out(lt / 1.0)))
    draw_text(f, 'TEN GREAT INVESTMENTS', CX, cy + 70, 'corm', 24, GREY, a * fade(lt, 0.4, 0.6), 'c', track=0.55)
    w = 260 * ease_out((lt - 0.5) / 1.0)
    hline(f, CX - w / 2, CX + w / 2, cy + 108, GOLD, 0.6 * a)
    draw_text(f, '十笔投资，一以贯之：只在好球区挥棒。', CX, cy + 172, 'serif_reg', 32, IVORY, a * fade(lt, 1.0, 0.7) * 0.92, 'c', track=0.08)


def close_fg(f, t, a):
    yz = voice_card(f, 'circle', t, a, 'buffett_portrait', True)
    t0, t1 = section('close'); lt = t - t0
    items = ['看得懂', '好生意', '好价格', '长期持有']
    if VERT:
        for k, s in enumerate(items):
            draw_text(f, s, CX - 330 + k * 220, 1760, 'serif_semi', 34, GOLD_HI, a * fade(lt, 9.5 + 0.35 * k, 0.5), 'c', track=0.12)
    else:
        for k, s in enumerate(items):
            draw_text(f, s, 150 + k * 200, 900, 'serif_semi', 38, GOLD_HI, a * fade(lt, 9.5 + 0.35 * k, 0.5), 'l', track=0.12)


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


# ------------------------------------------------------------------ 全局
rng = np.random.default_rng(1951)
yy_, xx_ = np.mgrid[:H, :W].astype(np.float32)
_r = np.sqrt(((xx_ - W / 2) / (W / 2)) ** 2 + ((yy_ - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGNETTE = (1 - 0.42 * np.clip((_r - 0.42) / 0.58, 0, 1) ** 1.8)[..., None].astype(np.float32)
LEFT_SHADE = None
if not VERT:   # 横版左侧文字区压暗，保证可读
    LEFT_SHADE = (1 - 0.45 * np.clip(1 - xx_ / 1150, 0, 1) ** 1.2)[..., None].astype(np.float32)
else:
    LEFT_SHADE = (1 - 0.45 * np.clip((yy_ - 780) / 400, 0, 1))[..., None].astype(np.float32)
del yy_, xx_, _r
NOISE = [cv2.GaussianBlur(rng.normal(0, 1, (H + 64, W)).astype(np.float32), (0, 0), 0.7) * 2.2 for _ in range(4)]  # 多 64 行，用错位切片代替整图复制
HUD = Hud(frame_w=W)
END_T = bar_t(END_BAR)


def weight_bg(name, t):
    t0, t1 = section(name); a = 1.0
    if t0 > 0: a *= smooth((t - (t0 - 0.6)) / 1.2)
    if t1 < DURATION - 0.1: a *= 1 - smooth((t - (t1 - 0.6)) / 1.2)
    return a


def fg_alpha(name, t):
    t0, t1 = section(name); a = 1.0
    if t0 > 0: a *= smooth((t - (t0 - 0.05)) / 0.5)
    if name != 'end': a *= 1 - smooth((t - (t1 - 0.5)) / 0.52)
    return a


def render(t):
    out = np.zeros((H, W, 3), np.float32); buf = np.empty_like(out)
    for n, _, _ in SECTIONS:                                   # 背景：交叉溶解
        w = weight_bg(n, t)
        if w <= 0.001: continue
        if n in CASES:
            case_bg(buf, n, t); buf *= LEFT_SHADE
        else:
            buf[:] = 0.012
        out += buf * w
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
    out *= VIGNETTE
    k = int(t * FPS); o = (k * 37) % 64; n_ = NOISE[k % 4][o:o + H]
    lum = out.mean(2, keepdims=True); out += n_[..., None] * (0.004 + 0.009 * np.sqrt(np.clip(lum, 0, 1)))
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
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-tune', 'film',
                               '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(to8(render(i / FPS)).tobytes())
            if (i - a) % 90 == 0: print(f'{out}: frame {i}/{b}', flush=True)
        ff.stdin.close(); ff.wait()
