"""《巴菲特投资智慧》逐帧渲染（竖版 1080×1920，30fps，约 163 秒；ORIENT=h 只用于草稿，版式按竖版设计）。

画面结构：
  片名     巴菲特 / 投资智慧 · 他用一生验证的十条原则
  十条智慧 按投资理念排列，每条 4 小节（有原声的四条 5 小节）：
           序号与标题逐字出现 → 致股东信原话（中文 + 英文原文）→ 伯克希尔的真实例子 → 数据模块 → 投资智慧
           上方是真实照片；有原声的四条在原声响起时切到采访影像，字幕叠在影像下部
           底部常驻 01—10 进度条，当前这条上方标出原话出自哪一年的致股东信
  结尾     巴菲特原声“长期做明智的决定，得到合理的回报” + 看得懂 · 买得便宜 · 选对人 · 拿得住 → 品牌片尾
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
E.setup(W, H, (960, 520, CX, 410) if VERT else (860, 560, 1390, 430))
E.FONT_DIR = os.path.join(ROOT, 'fonts')
E.SHADOW = 0.55                                  # 所有文字加柔和投影
cv2.setNumThreads(1)
A = os.path.join(ROOT, 'assets'); WK = os.path.join(ROOT, 'work')
DIM = np.array([0.40, 0.38, 0.35], np.float32)
SOFT = np.array([0.80, 0.77, 0.71], np.float32)       # 次要正文：比 GREY 亮，手机上清楚
RED = np.array([0.88, 0.43, 0.36], np.float32)        # 下跌用的暗红
GREEN = np.array([0.62, 0.80, 0.58], np.float32)      # 上涨用的淡绿（只用在涨跌对比上）
RED_STOPS = [(0.0, (250, 196, 178)), (0.5, (226, 118, 96)), (1.0, (168, 70, 56))]

# ------------------------------------------------------------------ 十条智慧（原话与数据均已核对，出处见 README）
# quote = 中文译文（主）/ en = 致股东信英文原文；ex = 伯克希尔的真实例子（一到两句）
# rows = 数据行 (标签, 数值, 说明, 颜色)；数值为 (数, 格式) 时滚动计数，为字符串时直接显示
# big = 右侧大数字 (数, 格式, 单位, 说明, 颜色)；verdict = 右侧引语 (文字, 出处)；bars = 07 的四次大跌
# note = 补充说明；one = 本条的投资智慧（本片提炼）；voice = 本条的巴菲特原声
CASES = {
    'fear': dict(n='03', zh='别人贪婪时恐惧', en='BE FEARFUL WHEN OTHERS ARE GREEDY', year=1986, photo='goldman',
                 cap='纽约西街200号，高盛总部',
                 quote='我们只是试着在别人贪婪时恐惧，只在别人恐惧时贪婪。',
                 qen='We simply attempt to be fearful when others are greedy and to be greedy only when others are fearful.',
                 ex='2008年金融危机，标普500全年下跌37.0%。18个月里，伯克希尔投入211亿美元，买下高盛、通用电气等五家公司的优先股和债券。',
                 rows=[('投入', (211, '{:.0f}亿美元'), '2008—2009年，五家公司的优先股和债券', SOFT),
                       ('每年', (21, '{:.0f}亿美元'), '收取的股息和利息，另有股权收益的潜力', IVORY)],
                 big=(10, '{:.0f}', '%', '年收益率（约）', GOLD),
                 one='恐慌让好资产打折。'),
    'market': dict(n='02', zh='市场先生', en='MR. MARKET', year=1987, photo='wallsign', voice='stock',
                   cap='纽约华尔街',
                   quote='市场先生是来为你服务的，不是来指导你的。',
                   qen='Mr. Market is there to serve you, not to guide you.',
                   ex='1987年10月股灾，伯克希尔自己的股价25天里跌了37.1%；可这一年，伯克希尔的净值增长了19.5%。',
                   rows=[('股价', (4250, '{:,.0f}美元'), '1987年10月2日，伯克希尔每股', SOFT),
                         ('25天后', (2675, '{:,.0f}美元'), '10月27日，下跌37.1%', RED)],
                   big=(19.5, '+{:.1f}', '%', '1987年伯克希尔净值增长', GOLD),
                   one='股价是市场的情绪，价值是生意的结果。'),
    'wonderful': dict(n='07', zh='以合理价格买好公司', en='A WONDERFUL COMPANY AT A FAIR PRICE', year=1989, photo='sees', voice='charlie',
                      cap='加州桑尼维尔的喜诗糖果门店',
                      quote='以合理的价格买一家出色的公司，远胜过以出色的价格买一家平庸的公司。',
                      qen="It's far better to buy a wonderful company at a fair price than a fair company at a wonderful price.",
                      ex='1972年买喜诗糖果，卖方要3,000万美元，他只肯出2,500万——3倍于净有形资产的价格已经让他“倒吸一口气”。',
                      rows=[('买价', (2500, '{:,.0f}万美元'), '1972年，净有形资产的3倍', SOFT),
                            ('累计', (19, '{:.0f}亿美元'), '至2014年的税前利润', IVORY)],
                      big=(4000, '{:,.0f}', '万美元', '期间只追加投资', GOLD),
                      one='为好生意多付一点，时间会补回来。'),
    'margin': dict(n='04', zh='安全边际', en='MARGIN OF SAFETY', year=1992, photo='wapo',
                   cap='华盛顿邮报大楼',
                   quote='我们坚持在买入价格上留出安全边际。如果算出来的价值只比价格高一点，我们就没兴趣买。',
                   qen="We insist on a margin of safety in our purchase price. If we calculate the value of a common stock to be only slightly higher than its price, we're not interested in buying.",
                   ex='1973年买入华盛顿邮报时，股市给它的市值约1亿美元，而业内普遍估算它值4亿到5亿美元。',
                   rows=[('价格', '约1亿美元', '1973年的股市市值', SOFT),
                         ('价值', '4—5亿美元', '业内普遍估算的内在价值', IVORY)],
                   verdict=('不超过四分之一', '买入价 / 内在价值'),
                   one='安全边际，是给自己犯错留的余地。'),
    'circle': dict(n='05', zh='能力圈', en='CIRCLE OF COMPETENCE', year=1996, photo='nasdaq',
                   cap='纽约时报广场的纳斯达克大厦',
                   quote='能力圈有多大并不重要，知道它的边界在哪里，才至关重要。',
                   qen='The size of that circle is not very important; knowing its boundaries, however, is vital.',
                   ex='1999年互联网泡沫，他在信里说：预测快速变化行业的长期前景，“远远超出了我们的边界”。别人看起来赚到了钱，“我们既不羡慕，也不模仿”。',
                   rows=[('1999', '−19.9%', '伯克希尔股价　｜　同期标普500 +21.0%', RED),
                         ('2000—02', '+29.7%', '伯克希尔股价　｜　同期标普500 −37.6%', GREEN)],
                   one='错过看不懂的机会，不算损失。'),
    'hold': dict(n='01', zh='买股票就是买企业', en='OWN A BUSINESS, NOT A TICKER', year=1996, photo='coke', voice='sit',
                 cap='可口可乐',
                 quote='如果你不愿意持有一只股票十年，那就连十分钟都不要持有。',
                 qen="If you aren't willing to own a stock for ten years, don't even think about owning it for ten minutes.",
                 ex='1994年8月，伯克希尔买完可口可乐，总成本13亿美元，此后持股再没变过。他说，要做的只是“兑现每季度寄来的股息支票”。',
                 rows=[('1994', (7500, '{:,.0f}万美元'), '可口可乐全年股息', SOFT),
                       ('2025', (8.16, '{:.2f}亿美元'), '持股不变，全年股息', IVORY)],
                 big=(11, '约{:.0f}', '倍', '股息增长', GOLD),
                 one='持有的是生意，不是股价。'),
    'naked': dict(n='09', zh='别做裸泳的人', en='WHO IS SWIMMING NAKED', year=2001, photo='tide',
                  cap='退潮时的海滩（法国诺曼底阿罗芒什）',
                  quote='毕竟，只有潮水退去，你才知道谁在裸泳。',
                  qen='After all, you only find out who is swimming naked when the tide goes out.',
                  ex='伯克希尔自己的股价也经历过四次大跌。他说，这张表是他能拿出的“反对借钱买股票最有力的理由”。',
                  bars=[('1973—75', 59.1), ('1987', 37.1), ('1998—2000', 48.9), ('2008—09', 50.7)],
                  note='伯克希尔承诺：始终持有300亿美元以上的现金',
                  one='不借钱，才能熬过每一次退潮。'),
    'moat': dict(n='06', zh='护城河', en='AN ENDURING MOAT', year=2007, photo='geico',
                 cap='马里兰州切维蔡斯的GEICO总部',
                 quote='真正伟大的企业，必须有一条持久的“护城河”，保护它出色的资本回报。',
                 qen='A truly great business must have an enduring “moat” that protects excellent returns on invested capital.',
                 ex='GEICO的护城河是低成本，巴菲特说那是“对手无法跨越”的护城河。靠它，GEICO年复一年抢走市场份额。',
                 rows=[('1995', (2.5, '{:.1f}%'), 'GEICO在美国车险的市场份额', SOFT),
                       ('2024', (11.6, '约{:.1f}%'), '全美第三大车险公司', IVORY)],
                 verdict=('“对手无法跨越”', '巴菲特，2016年致股东信'),
                 one='好的护城河，会一年比一年宽。'),
    'index': dict(n='10', zh='低成本指数基金', en='PERFORMANCE COMES, FEES NEVER FALTER', year=2017, photo='nyse',
                  cap='纽约证券交易所',
                  quote='业绩来来去去，费用从不缺席。',
                  qen='Performance comes, performance goes. Fees never falter.',
                  ex='2007年底，他押注十年：一只标普500指数基金，对阵专业机构挑选的5只“基金中的基金”（背后是200多只对冲基金）。',
                  rows=[('指数', (125.8, '+{:.1f}%'), '标普500指数基金，年均8.5%', GREEN),
                        ('对手', '+2.8%—87.7%', '5只基金中的基金，年均0.3%—6.5%', SOFT)],
                  note='他给妻子的遗产信托：90%买低成本标普500指数基金，10%买短期国债',
                  one='对大多数人，低成本指数基金就是最好的答案。'),
    'manage': dict(n='08', zh='重视管理层与资本配置', en='ABLE AND HONEST MANAGEMENT', year=1989, photo='nfm', voice='mistake',
                   cap='内布拉斯加家具城（堪萨斯城门店）',
                   quote='我们不愿和缺乏令人钦佩品质的管理者合作，不管他们的生意前景多诱人。和坏人做成好交易，我们从来没有成功过。',
                   qen="We do not wish to join with managers who lack admirable qualities, no matter how attractive the prospects of their business. We've never succeeded in making a good deal with a bad person.",
                   ex='1983年买下内布拉斯加家具城90%，没审计也没盘点。“我们给了B夫人一张5,500万美元的支票，她给了我们她的承诺。”',
                   rows=[('1937', '500美元', 'B夫人开家具城的全部本钱', SOFT),
                         ('1983', (5500, '{:,.0f}万美元'), '伯克希尔买下90%，没做审计', IVORY)],
                   verdict=('“一笔对等的交换”', '巴菲特，1984年致股东信'),
                   note='资本配置：好主业也可能掩盖糟糕的收购（1984年信）',
                   one='选人先看人品，再看他怎么花股东的钱。'),
}
VOICE = json.load(open(os.path.join(HERE, 'voice.json')))
ZH = {'letter': ['我想告诉他们的，是如果角色互换——', '他们经营公司、我是股东——我会想知道的事。'],
      'stock': ['股票不知道你持有它。你对它有各种感情，', '它对你却没有任何感情。它只会反映背后那家公司做得怎么样。'],
      'charlie': ['（芒格）对我影响很大：让我从格雷厄姆那里走出来一些，', '去找价格合理的真正出色的公司，而不是价格诱人的普通公司。'],
      'sit': ['频繁交易只会让他们付一大堆佣金。', '最重要的，是买进一家出色的企业，然后安静地持有它。'],
      'mistake': ['最糟糕的错误，大概都是因为没把人看透。'],
      'partners': ['我希望我的合伙人，期待的是：', '在很长的时间里，靠明智的决策，得到合理的回报。']}
SRC = {k: 'HBO纪录片《成为沃伦·巴菲特》采访（2015）' for k in ZH}


def words(name):
    return [(w, t) for w, t in VOICE['clips'][name]['words']]


_env = {}


def voice_env(name):
    """原声振幅包络（每 1/30 秒一个值），画声波用"""
    if name not in _env:
        v, sr = sf.read(os.path.join(WK, f'voice_{name}.wav'), dtype='float32')
        hop = sr // 30; n = len(v) // hop
        e = np.sqrt((v[:n * hop].reshape(n, hop) ** 2).mean(1)); e = e / (e.max() + 1e-9)
        _env[name] = (e, len(v) / sr)
    return _env[name]


def voice_len(name):
    return voice_env(name)[1]


# ------------------------------------------------------------------ 素材缓存
_cache = {}
CROP = {}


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


# ------------------------------------------------------------------ 版式（竖版为主）
if VERT:
    L = dict(x=80, idx_y=828, name_x=232, name_y=786, en_y=826, yr_y=870, rule_y=908, body_y=972,
             tl_y=1790, tl_x0=94, tl_x1=986, text_w=920, mult_x=1000)
else:
    L = dict(x=150, idx_y=205, name_x=300, name_y=170, en_y=210, yr_y=252, rule_y=290, body_y=350,
             tl_y=1018, tl_x0=170, tl_x1=1750, text_w=760, mult_x=900)
def tl_x(k):
    """第 k 条（0..9）在进度条上的位置"""
    return L['tl_x0'] + k / 9 * (L['tl_x1'] - L['tl_x0'])


ORDER = [n for n, _, _ in SECTIONS if n in CASES]
_dots = {}


def dot(r):
    if r not in _dots:
        n = int(r * 3) * 2 + 1; yy, xx = np.mgrid[:n, :n] - n // 2
        _dots[r] = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 1.6) ** 2)).astype(np.float32)
    return _dots[r]


def draw_timeline(f, t, a):
    """底部进度条：十条依次点亮（01—10），当前这条上方标出原话写在哪一年的致股东信"""
    if a <= 0.002: return
    y = L['tl_y']; x0, x1 = L['x'], L['x'] + L['text_w']
    hline(f, x0, x1, y, GREY, 0.35 * a)
    cur, pos = -1, None
    for k, n in enumerate(ORDER):
        if t >= section(n)[0] - 0.6: cur = k
    if cur >= 0:
        t0, _ = section(ORDER[cur])
        pos = tl_x(max(cur - 1, 0) + (1 if cur > 0 else 0) * smooth((t - (t0 - 0.6)) / 1.0))
        f[y - 1:y + 1, int(x0):int(pos)] = f[y - 1:y + 1, int(x0):int(pos)] * (1 - 0.85 * a) + GOLD * 0.85 * a
    for k, n in enumerate(ORDER):
        c = CASES[n]; x = tl_x(k); on = k <= cur
        col = GOLD_HI if k == cur else (IVORY if on else DIM)
        sp = dot(8 if k == cur else 4.5)
        add_mask(f, x - sp.shape[1] / 2, y - sp.shape[0] / 2, sp, col * (0.95 if on else 0.6) * a)
        al_n = 'l' if k == 0 else ('r' if k == len(ORDER) - 1 else 'c')
        draw_text(f, c['n'], x0 if k == 0 else (x1 if al_n == 'r' else x), y + 34, 'num', 22, GOLD_HI if k == cur else GREY,
                  (1.0 if k == cur else 0.7) * a, al_n, track=0.05)
        if k == cur:
            g = dot(20); add_mask(f, x - g.shape[1] / 2, y - g.shape[0] / 2, g, GOLD * 0.22 * a)
            al = 'l' if k == 0 else ('r' if k == len(ORDER) - 1 else 'c')
            draw_text(f, f"{c['year']}年致股东信", x0 if al == 'l' else (x1 if al == 'r' else x), y - 22, 'sans_med', 22, GOLD_HI, a, al, track=0.06)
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


def voice_badge(f, name, vt, x, y, a, small=False):
    draw_text(f, '巴菲特原声', x, y, 'sans_bold', 26, GOLD, a, 'l', track=0.18)
    draw_wave(f, name, vt, x + 176, y - 10, a)
    if not small: draw_text(f, SRC[name], x, y + 36, 'sans_med', 22, SOFT, a * 0.85, 'l', track=0.04)


def wrap_lines(s, name, size, width, track=0.0):
    """中文按像素宽度贪心折行；行尾附近有标点时在标点后断开，标点不放在行首"""
    fnt = E.font(name, size); out = []; cur = ''
    wid = lambda x: fnt.getlength(x) + track * size * max(len(x) - 1, 0)
    for ch in s:
        if wid(cur + ch) <= width or not cur or ch in '，。、：；！？”）——':
            cur += ch; continue
        k = max((cur.rfind(p) for p in '，。：；、'), default=-1)
        if k >= len(cur) - 7 and k > 0: out.append(cur[:k + 1]); cur = cur[k + 1:] + ch
        else: out.append(cur); cur = ch
    if cur: out.append(cur)
    if len(out) > 1 and len(out[-1]) <= 3:                    # 避免孤字
        out[-2], out[-1] = out[-2][:-3], out[-2][-3:] + out[-1]
    return out


def wrap_en(s, name, size, width):
    fnt = E.font(name, size); out = []; cur = ''
    for w in s.split():
        if cur and fnt.getlength(cur + ' ' + w) > width: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur]


# ------------------------------------------------------------------ 案例
def case_len(name):
    t0, t1 = section(name); return t1 - t0


def case_bg(f, name, t):
    t0, t1 = section(name); c = CASES[name]
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    f[:] = get_print(c['photo']).bg * (1.0 + 0.05 * p)


_foot = {}


def footage_frame(key, t):
    """采访影像：按时间取帧（30fps），统一调色（略降饱和、略暖）"""
    if key not in _foot:
        cap = cv2.VideoCapture(os.path.join(WK, key + '_footage.mp4')); fr = []
        while True:
            ok, g = cap.read()
            if not ok: break
            fr.append(g[:, :, ::-1].astype(np.float32) / 255)
        _foot[key] = fr
    fr = _foot[key]; i = int(np.clip(t * 30, 0, len(fr) - 1))
    g = fr[i]; lum = g.mean(2, keepdims=True)
    return np.clip((lum + (g - lum) * 0.72) * np.array([1.03, 1.0, 0.95], np.float32) * 1.12, 0, 1)


def place_footage(f, fr, cx, cy, box_w, box_h, a, sharpen=0.5):
    sc = min(box_w / fr.shape[1], box_h / fr.shape[0])
    img = cv2.resize(fr, (int(fr.shape[1] * sc), int(fr.shape[0] * sc)), interpolation=cv2.INTER_CUBIC)
    blur = cv2.GaussianBlur(img, (0, 0), 1.2); img = np.clip(img + sharpen * (img - blur), 0, 1)
    y0, x0 = int(cy - img.shape[0] / 2), int(cx - img.shape[1] / 2)
    reg = f[y0:y0 + img.shape[0], x0:x0 + img.shape[1]]
    reg[:] = reg * (1 - a) + img * a
    return y0, x0, img.shape[0], img.shape[1]


_shade = {}


def footage_voice(f, c, t, a):
    """原声时：照片位置换成采访影像，下部压暗，叠逐词英文字幕 + 中文译文 + 原声标识"""
    name = c['voice']; vt = t - VOICE_AT[name]; dur = voice_len(name)
    av = a * fade(vt, -0.9, 0.7, dur + 0.6, 0.9)
    if av <= 0.002: return
    bw, bh, bx, by = E.LAY['box']
    y0, x0, hh, ww = place_footage(f, footage_frame(name, vt + 2.0), bx, by, bw, bh, av)
    k = (hh, ww)
    if k not in _shade:
        ys = np.linspace(0, 1, hh)[:, None, None]
        _shade[k] = (1 - 0.78 * np.clip((ys - 0.40) / 0.45, 0, 1) ** 1.2).astype(np.float32)
    reg = f[y0:y0 + hh, x0:x0 + ww]; reg *= 1 - (1 - _shade[k]) * av
    # 字幕块从影像底部向上排
    en_size, zh_size, width = 25, 28, ww - 80
    en_lines = wrap_en(' '.join(w for w, _ in words(name)), 'num_it', en_size, width * 0.96)
    zh_lines = [p for ln in ZH[name] for p in wrap_px(ln, 'sans_med', zh_size, width * 0.96)]
    block = len(en_lines) * en_size * 1.34 + zh_size * 0.75 + (len(zh_lines) - 1) * zh_size * 1.5
    ys = y0 + hh - 34 - block
    voice_badge(f, name, vt, x0 + 40, ys - 62, av, small=True)
    draw_voice_lines(f, name, vt, x0 + 40, ys, av, en_size, zh_size, width, 'l')


def draw_rows(f, c, x, y, lt, a, t_in):
    """数据模块：左侧两行数字（可滚动计数），右侧大数字或引语"""
    size, gap = 54, 92
    for k, (tag, v, lab, col) in enumerate(c['rows']):
        yy = y + k * gap; ti = t_in + 0.6 * k; aa = a * fade(lt, ti, 0.4); u = clamp01((lt - ti) / 0.6)
        if aa <= 0.002: continue
        draw_text(f, tag, x, yy + 2, 'sans_bold' if _CJK.search(tag) else 'num', 24, GOLD, aa, 'l', track=0.12)
        s = count(v[0], v[1], u) if isinstance(v, tuple) else v
        draw_mixed(f, s, x + 136, yy + 8, size, col, aa)
        draw_text(f, lab, x + 136, yy + 42, 'sans_med', 22, SOFT, aa * 0.9, 'l', track=0.04)
    ti = t_in + 1.3; aa = a * fade(lt, ti, 0.35); mx = L['mult_x']; my = y + gap + 8
    if c.get('big') and aa > 0.002:
        v, fm, unit, cap, col = c['big']; u = clamp01((lt - ti) / 0.6)
        num = fm.format(round(v * ease_out(u)) if '.0f' in fm else v * ease_out(u))
        pre = ''
        if _CJK.match(num): pre, num = num[0], num[1:]
        big = 112
        wn = text_mask(num, 'num', big)[0].shape[1]
        wu = text_mask(unit, 'serif_bold' if _CJK.search(unit) else 'num', 40)[0].shape[1]
        x0 = mx - wn - wu - 8
        if pre: draw_text(f, pre, x0 - 6, my, 'serif_bold', 34, SOFT, aa, 'r')
        draw_text(f, num, x0, my, 'num', big, gold_ramp(240), aa, 'l', glow=0.08)
        draw_text(f, unit, x0 + wn + 8, my, 'serif_bold' if _CJK.search(unit) else 'num', 40, GOLD, aa, 'l')
        draw_text(f, cap, mx, my + 42, 'sans_med', 22, SOFT, aa * 0.9, 'r', track=0.04)
    elif c.get('verdict') and aa > 0.002:
        q, src = c['verdict']
        draw_text(f, q, mx, my - 6, 'serif_bold', 44, GOLD_HI, aa, 'r', track=0.02, rise=10 * (1 - ease_out((lt - ti) / 0.8)))
        draw_text(f, src, mx, my + 42, 'sans_med', 22, SOFT, aa * 0.9, 'r', track=0.04)
    return y + gap * len(c['rows']) - 30


def draw_bars(f, c, x, y, lt, a, t_in):
    """07：伯克希尔股价的四次大跌，暗红横条从左向右长出"""
    gap = 58; x_bar = x + 190; full = 560
    for k, (per, pct) in enumerate(c['bars']):
        yy = y + k * gap; ti = t_in + 0.25 * k; aa = a * fade(lt, ti, 0.35); u = ease_out((lt - ti) / 0.6)
        if aa <= 0.002: continue
        draw_text(f, per, x, yy, 'num', 30, SOFT, aa, 'l', track=0.02)
        wbar = full * pct / 60 * u
        f[int(yy - 24):int(yy - 2), int(x_bar):int(x_bar + wbar)] = \
            f[int(yy - 24):int(yy - 2), int(x_bar):int(x_bar + wbar)] * (1 - 0.8 * aa) + RED * 0.8 * aa
        draw_text(f, f'−{pct * u:.1f}%', x_bar + wbar + 14, yy, 'num', 34, RED, aa, 'l')
    return y + gap * len(c['bars']) - 30


def case_fg(f, name, t, a):
    t0, t1 = section(name); c = CASES[name]; lt = t - t0; dur = t1 - t0
    p = clamp01((t - t0 + 0.6) / (t1 - t0 + 1.2))
    bw, bh, bx, by = E.LAY['box']
    rise = 18 * (1 - ease_out(lt / 0.9))
    pr = get_print(c['photo']); pr.draw(f, alpha=a, k=1.0 + 0.04 * p, dx=-4 + 8 * p, dy=rise)
    va = 0.0
    if c.get('voice'):
        vt = t - VOICE_AT[c['voice']]; va = fade(vt, -0.9, 0.7, voice_len(c['voice']) + 0.6, 0.9)
        footage_voice(f, c, t, a)
    if c.get('cap'):
        draw_text(f, c['cap'], bx, by + pr.dh / 2 + 38, 'sans_med', 22, SOFT, a * 0.85 * fade(lt, 0.6, 0.5) * (1 - va), 'c', track=0.04)
    if va > 0.01:
        draw_text(f, '2015年，巴菲特接受HBO纪录片《成为沃伦·巴菲特》采访', bx, by + bh / 2 + 38, 'sans_med', 22, SOFT,
                  a * 0.85 * va, 'c', track=0.04)
    x = L['x']
    tr = 0.02 + 0.25 * (1 - ease_out(lt / 0.9))
    draw_text(f, c['n'], x - 6, L['idx_y'], 'num', 128, gold_ramp(220), a * fade(lt, 0.0, 0.45), 'l', track=round(tr, 2), glow=0.07)
    sweep(f, x - 10, L['idx_y'] - 110, x + 150, L['idx_y'] + 10, (lt - 0.6) / 0.9, 0.8)
    nsize = 54 if len(c['zh']) <= 6 else (48 if len(c['zh']) <= 8 else 44)
    draw_stagger(f, c['zh'], L['name_x'], L['name_y'], 'serif_bold', nsize, IVORY, a, lt, 0.15)
    draw_text(f, c['en'], L['name_x'] + 2, L['en_y'], 'en', 20, SOFT, a * fade(lt, 0.45, 0.5), 'l', track=0.22)
    yw = draw_text(f, str(c['year']), L['name_x'] + 2, L['yr_y'], 'num', 32, GOLD, a * fade(lt, 0.55, 0.5), 'l', track=0.06)
    draw_text(f, '年致股东信', L['name_x'] + 2 + yw + 8, L['yr_y'] - 2, 'sans_med', 26, GOLD, a * fade(lt, 0.55, 0.5), 'l', track=0.12)
    wv = L['text_w'] * ease_out((lt - 0.4) / 0.9)
    if wv > 2: hline(f, x, x + wv, L['rule_y'], GOLD, 0.45 * a)
    # 原话：中文（主）+ 英文原文；左侧一道金色竖线
    y = L['body_y']; qa = a * fade(lt, 0.7, 0.6)
    ql = wrap_lines(c['quote'], 'serif_bold', 38, L['text_w'] - 30, 0.03)
    el = wrap_en(c['qen'], 'num_it', 24, L['text_w'] - 30)
    y_top = y - 36
    for j, s in enumerate(ql):
        draw_text(f, s, x + 26, y, 'serif_bold', 38, IVORY, a * fade(lt, 0.7 + 0.12 * j, 0.6), 'l', track=0.03,
                  rise=8 * (1 - ease_out((lt - 0.7 - 0.12 * j) / 0.7)))
        y += 54
    y += 2
    for j, s in enumerate(el):
        draw_text(f, s, x + 26, y, 'num_it', 24, EN_COL, a * fade(lt, 1.3, 0.6) * 0.9, 'l')
        y += 32
    if qa > 0.002:
        f[int(y_top):int(y - 22), x:x + 4] = f[int(y_top):int(y - 22), x:x + 4] * (1 - 0.85 * qa) + GOLD * 0.85 * qa
    # 例子
    y += 28
    for j, s in enumerate(wrap_lines(c['ex'], 'sans_med', 29, L['text_w'], 0.03)):
        draw_text(f, s, x, y, 'sans_med', 29, IVORY, a * fade(lt, 2.2 + 0.15 * j, 0.5) * 0.9, 'l', track=0.03,
                  rise=8 * (1 - ease_out((lt - 2.2 - 0.15 * j) / 0.7)))
        y += 44
    # 数据
    y += 52; t_in = 3.0 if dur < 14 else 3.4
    y = draw_bars(f, c, x, y, lt, a, t_in) if c.get('bars') else draw_rows(f, c, x, y, lt, a, t_in)
    if c.get('note'):
        y += 50
        draw_text(f, c['note'], x, y, 'sans_med', 24, SOFT, a * fade(lt, t_in + 1.8, 0.5) * 0.92, 'l', track=0.03)
    # 投资智慧
    wt = dur - 5.4; wa = a * fade(lt, wt, 0.6); wy = y + 108
    if os.environ.get('DBG_LAYOUT'): print(name, 'one-liner baseline', int(wy))
    if wa > 0.002:
        draw_text(f, '投资智慧', x + 2, wy - 50, 'sans_bold', 24, GOLD, wa * 0.95, 'l', track=0.3)
        lw = text_mask('投资智慧', 'sans_bold', 24, 0.3)[0].shape[1]
        draw_text(f, 'WISDOM', x + lw + 18, wy - 51, 'en', 19, GOLD, wa * 0.7, 'l', track=0.25)
        lines = wrap_lines(c['one'], 'serif_bold', 42, L['text_w'] - 30)
        f[int(wy - 38):int(wy - 38 + 60 * len(lines) + 8), x - 20:x - 16] = \
            f[int(wy - 38):int(wy - 38 + 60 * len(lines) + 8), x - 20:x - 16] * (1 - 0.85 * wa) + GOLD * 0.85 * wa
        for j, s in enumerate(lines):
            draw_text(f, s, x, wy + j * 60, 'serif_bold', 42, GOLD_HI, a * fade(lt, wt + 0.15 * j, 0.6), 'l', track=0.05,
                      rise=8 * (1 - ease_out((lt - wt - 0.15 * j) / 0.8)))


# ------------------------------------------------------------------ 开场 / 片名 / 结尾 / 片尾
_por = {}


def voice_card(f, name, t, a, pid, neutral, caption=None):
    """全屏原声卡：黑白照片 + 逐词英文 + 中文译文 + 声波"""
    t0, t1 = section('open' if name == 'letter' else 'close'); vt = t - VOICE_AT[name]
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


_open = {}


def open_fg(f, t, a):
    """冷开场：2017 年 HBO 采访真实影像（上方，底部渐隐）+ 原声字幕"""
    t0, t1 = section('open'); vt = t - VOICE_AT['letter']
    fr = footage_frame('letter', vt + 2.0)
    if VERT:
        Wd = W; img = cv2.resize(fr, (Wd, int(fr.shape[0] * Wd / fr.shape[1])), interpolation=cv2.INTER_CUBIC)
        blur = cv2.GaussianBlur(img, (0, 0), 1.4); img = np.clip(img + 0.45 * (img - blur), 0, 1)
        hh = img.shape[0]; y0 = 190
        if 'm' not in _open:
            ys = np.linspace(0, 1, hh)[:, None]
            _open['m'] = (np.clip(ys / 0.10, 0, 1) * np.clip((1 - ys) / 0.30, 0, 1) ** 1.4)[..., None].astype(np.float32)
        al = _open['m'] * a * fade(t, t0 + 0.1, 1.2)
        f[y0:y0 + hh] = f[y0:y0 + hh] * (1 - al) + img * al * 0.95
        draw_text(f, '2015年，巴菲特接受HBO纪录片《成为沃伦·巴菲特》采访', CX, y0 + hh + 6, 'sans_med', 22, SOFT,
                  a * fade(t, t0 + 1.0, 1.0) * 0.8, 'c', track=0.04)
        voice_badge(f, 'letter', vt, CX - 170, 1170, a * fade(vt, -0.5, 0.5))
        draw_voice_lines(f, 'letter', vt, CX, 1290, a, 38, 31, 1000, 'c')
        draw_text(f, '谈怎样写致股东信', CX, 1110, 'sans_med', 24, SOFT, a * fade(vt, -0.3, 0.6) * 0.85, 'c', track=0.1)
    else:
        place_footage(f, fr, W - 520, H / 2, 900, 700, a * fade(t, t0 + 0.1, 1.2))
        voice_badge(f, 'letter', vt, 150, 330, a * fade(vt, -0.5, 0.5))
        draw_voice_lines(f, 'letter', vt, 150, 420, a, 38, 31, 760, 'l')


def title_fg(f, t, a):
    t0, _ = section('title'); lt = t - t0
    cy = 900 if VERT else 470
    draw_text(f, 'THE WISDOM OF WARREN BUFFETT', CX, cy - 196, 'num', 24, GOLD, a * fade(lt, 0.0, 0.6), 'c', track=0.5)
    wv = 300 * ease_out((lt - 0.1) / 0.9); hline(f, CX - wv / 2, CX + wv / 2, cy - 166, GOLD, 0.55 * a)
    s1 = '巴菲特'; w1 = sum(E.font('serif_bold', 70).getlength(ch) + 0.3 * 70 for ch in s1) - 0.3 * 70
    draw_stagger(f, s1, CX - w1 / 2, cy - 72, 'serif_bold', 70, IVORY, a, lt, 0.1, step=0.07, track=0.3)
    s2 = '投资智慧'; w2 = sum(E.font('serif_black', 112).getlength(ch) + 0.06 * 112 for ch in s2) - 0.06 * 112
    draw_stagger(f, s2, CX - w2 / 2, cy + 70, 'serif_black', 112, IVORY, a, lt, 0.35, step=0.06, track=0.06, rise=16)
    sweep(f, CX - w2 / 2 - 40, cy - 50, CX + w2 / 2 + 40, cy + 100, (lt - 1.2) / 1.1, 0.6)
    draw_text(f, '他用一生验证的十条原则', CX, cy + 170, 'sans_med', 34, GOLD_HI, a * fade(lt, 1.0, 0.7), 'c', track=0.08)


def close_fg(f, t, a):
    voice_card(f, 'partners', t, a, 'buffett_portrait', True)
    t0, _ = section('close'); lt = t - t0
    items = ['看得懂', '买得便宜', '选对人', '拿得住']
    if VERT:
        xs = [CX - 372, CX - 124, CX + 124, CX + 372]
        for k, s in enumerate(items):
            aa = a * fade(lt, 7.6 + 0.4 * k, 0.5)
            draw_text(f, s, xs[k], 1770, 'serif_bold', 34, GOLD_HI, aa, 'c', track=0.06, rise=10 * (1 - ease_out((lt - 7.6 - 0.4 * k) / 0.7)))
            if k: draw_text(f, '·', (xs[k] + xs[k - 1]) / 2, 1770, 'serif_bold', 34, GOLD, aa * 0.7, 'c')
    else:
        for k, s in enumerate(items):
            draw_text(f, s, 150 + k * 230, 900, 'serif_bold', 34, GOLD_HI, a * fade(lt, 9.6 + 0.4 * k, 0.5), 'l', track=0.06)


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
    c0 = section('hold')[0]; c1 = section('index')[1]
    draw_timeline(out, t, fade(t, c0 - 0.3, 0.8, c1 - 0.5, 0.6))
    out *= 1 - smooth((t - (DURATION - 1.0)) / 1.0)
    out *= smooth(t / 0.6)                                    # 片头从黑场淡入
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
