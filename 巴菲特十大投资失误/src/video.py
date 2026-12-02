"""《巴菲特十大投资失误》逐帧渲染（竖版 1080×1920，30fps，约 164 秒；ORIENT=h 可出横版草稿）。

画面结构：
  冷开场   巴菲特原声“年报不是推销文件”：2017 年 HBO 采访真实影像 + 英文逐词字幕 + 中文译文 + 声波
  片名     巴菲特 / 十大投资失误
  十个案例 每个 4 小节（所罗门兄弟 5 小节）：
           序号与公司名逐字出现 → 两句背景 → 代价模块（投入 → 结果，右侧是损失比例或巴菲特本人的评语）→ 第一性原理
           上方是真实照片；所罗门兄弟段换成 1991 年巴菲特在国会作证的真实影像；
           德克斯特、通用再保险两段是“付出的伯克希尔股票”示意卡
           底部常驻动态时间轴 1950—2025，当前案例的年份点亮
  结尾     巴菲特原声“情绪进了决策” + 四条教训 → 品牌片尾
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

# ------------------------------------------------------------------ 十个失误（数据均已核对，出处见 README）
# inv / out = (数值, 格式, 说明)；loss = (数值, 格式, 单位, 前缀, 说明) 右侧的损失指标；
# verdict = (巴菲特的原话, 出处) 右侧换成他本人的评语；note = 补充说明；tags = 两行左侧的标签
RED = np.array([0.88, 0.43, 0.36], np.float32)                 # 亏损用的暗红
RED_STOPS = [(0.0, (250, 196, 178)), (0.5, (226, 118, 96)), (1.0, (168, 70, 56))]
CASES = {
    'textile': dict(n='01', zh='伯克希尔纺织厂', en='BERKSHIRE HATHAWAY', yr='1962 — 1985', year=1962, photo='textile',
                    cap='马萨诸塞州新贝德福德的哈撒韦纺织厂旧址',
                    story=['1962年，他把它当成“只剩最后一口的烟蒂”来买；', '对方压价激怒了他，他索性买下了整家公司。'],
                    inv=(7.50, '{:.2f}美元', '1962年每股买入价'), out=(11.375, '{:.3f}美元', '1964年对方的回购报价，被他拒绝'),
                    tags=('买入', '报价'), loss=(20, '{:.0f}', '年', '', '纺织业务拖累伯克希尔'),
                    note='1985年7月，伯克希尔关闭了纺织业务',
                    wis='便宜买进一门注定衰落的生意，买到的是它的麻烦：价格救不了夕阳行业。'),
    'salomon': dict(n='02', zh='所罗门兄弟', en='SALOMON BROTHERS', yr='1987 — 1991', year=1987, voice='ruthless', footage='salomon',
                    foot_cap='1991年9月4日，出任临时董事长的巴菲特在众议院作证（C-SPAN）· 1997年所罗门并入旅行者集团',
                    inv=(7, '{:.0f}亿美元', '1987年买入9%可转换优先股'), out=(1500, '{:,.0f}亿美元', '丑闻爆发时所罗门的负债'),
                    tags=('投入', '风险'), verdict=('“险些酿成灾难”', '巴菲特，2022年致股东信'),
                    wis='钱亏了还能再赚，声誉丢了就回不来。'),
    'dexter': dict(n='03', zh='德克斯特鞋业', en='DEXTER SHOE', yr='1993', year=1993, photo='dexter',
                   story=['1993年，他用伯克希尔A股买下这家鞋厂；', '几年后它一文不值，付出的股票却越来越值钱。'],
                   inv=(4.33, '{:.2f}亿美元', '当时支付的25,203股A股'), out=(217, '约{:.0f}亿美元', '这些股票如今的市值（2026年11月末）'),
                   tags=('付出', '如今'), verdict=('“迄今最糟糕的交易”', '巴菲特，2007年致股东信'),
                   note='1998年收购通用再保险，他又用了股票：伯克希尔股本增加21.8%',
                   wis='用自己最好的股票去买平庸的生意：护城河会消失，付出去的股票却回不来。'),
    'efh': dict(n='04', zh='能源未来控股', en='ENERGY FUTURE HOLDINGS', yr='2007 — 2013', year=2007, photo='efh',
                cap='达拉斯能源广场，能源未来控股总部所在地',
                story=['2007年，一宗巨型杠杆收购组建了这家公司；', '他没和芒格商量，就买入了约20亿美元的债券。'],
                inv=(20, '约{:.0f}亿美元', '买入债券'), out=(2.59, '{:.2f}亿美元', '2013年卖出所得（另收利息8.37亿）'),
                tags=('投入', '卖出'), loss=(8.73, '{:.2f}', '亿美元', '亏', '税前亏损'),
                note='巴菲特：“下次我会给查理打电话。”',
                wis='高杠杆把公司的命运押在一个变量上：天然气价格一跌，连债主也跟着受伤。'),
    'conoco': dict(n='05', zh='康菲石油', en='CONOCOPHILLIPS', yr='2008', year=2008, photo='conoco', cap='康菲石油休斯敦总部',
                   story=['2008年油价接近顶峰时，他大量买入康菲石油；', '下半年油价暴跌，他承认自己“完全错了”。'],
                   inv=(70.08, '{:.2f}亿美元', '持仓成本（8,490万股）'), out=(43.98, '{:.2f}亿美元', '2008年末市值'),
                   tags=('投入', '年末'), loss=(37, '{:.0f}', '%', '−', '账面亏损'),
                   note='巴菲特：糟糕的买入时机让伯克希尔损失了数十亿美元',
                   wis='大宗商品公司的利润随价格起落：在价格顶点估值，等于把最好的一年当成常态。'),
    'tesco': dict(n='06', zh='乐购', en='TESCO', yr='2012 — 2014', year=2012, photo='tesco', cap='英国斯劳的乐购大卖场',
                  story=['2012年底持有乐购4.15亿股，成本23亿美元；', '他对管理层起了疑虑，却卖得太慢。'],
                  inv=(23, '{:.0f}亿美元', '持仓成本'), out=(4.44, '{:.2f}亿美元', '2014年清仓时的税后亏损'),
                  tags=('投入', '亏损'), verdict=('“吮手指”', '芒格对这种拖延的说法，2014年致股东信'),
                  note='厨房里看到一只蟑螂，接下来就会遇到它的亲戚',
                  wis='发现问题却迟迟不动，代价最大：卖出的理由一旦成立，就该立刻行动。'),
    'khc': dict(n='07', zh='卡夫亨氏', en='THE KRAFT HEINZ COMPANY', yr='2013 — 2015', year=2013, photo='khc',
                story=['2013年联手3G资本收购亨氏，2015年与卡夫合并；', '十年后，伯克希尔两次为它大额减记。'],
                inv=(98, '{:.0f}亿美元', '持股成本（3.26亿股）'), out=(73.98, '{:.2f}亿美元', '2026年9月末市值'),
                tags=('投入', '如今'), loss=(25, '{:.0f}', '%', '−', '市值低于成本（不含股息）'),
                note='2018年、2025年两次减记，分别为30亿和50亿美元',
                wis='好品牌不等于好投资：买入价格决定回报，品牌的定价权也会被零售商和新口味慢慢削弱。'),
    'pcc': dict(n='08', zh='精密铸件', en='PRECISION CASTPARTS', yr='2016', year=2016, photo='pcc',
                cap='航空发动机（图为罗尔斯·罗伊斯RB211）：精密铸件最重要的客户来自航空业',
                story=['2016年，伯克希尔以327亿美元现金收购精密铸件；', '2020年航空业遇冷，他承认“付的价钱太高”。'],
                inv=(327, '{:.0f}亿美元', '收购价'), out=(98, '约{:.0f}亿美元', '2020年减记的商誉与无形资产'),
                tags=('收购', '减记'), loss=(30, '{:.0f}', '%', '', '减记占收购价'),
                note='巴菲特：公司是好公司，错在高估了它的平均盈利',
                wis='好公司也会被买贵：估值要用平均盈利，而不是最好的那几年。'),
    'airlines': dict(n='09', zh='航空股', en='USAIR · DELTA · SOUTHWEST · UNITED · AMERICAN', yr='1989 · 2016 — 2020', year=2016,
                     photo='usair', cap='1989年他买入的全美航空（1989年6月，迈阿密）',
                     story=['1989年买入全美航空，他后来说“一开始买就错了”；', '2016年又买入美国四大航空，2020年疫情中全部卖出。'],
                     inv=(101.94, '{:.2f}亿美元', '2019年末四家持股市值（三家成本至少62.6亿）'),
                     out=(51.71, '{:.2f}亿美元', '2020年3月末市值，随后全部卖出'),
                     tags=('持有', '卖前'), loss=(49, '{:.0f}', '%', '−', '一个季度的市值跌幅'),
                     note='巴菲特2020年：“我在航空业的投资上犯了错。”',
                     wis='成本刚性、产品同质、需求一停就失血：再低的价格，也补不了生意本身的脆弱。'),
    'paramount': dict(n='10', zh='派拉蒙环球', en='PARAMOUNT GLOBAL', yr='2022 — 2024', year=2022, photo='paramount',
                      cap='好莱坞派拉蒙影业片场的水塔（派拉蒙影业属于派拉蒙环球）',
                      story=['2022年起买入派拉蒙环球，最多持有9,364万股；', '2023年起减持，到2024年6月底已全部卖出。'],
                      inv=(37.81, '{:.2f}美元', '2022年3月末每股市值'), out=(11.77, '{:.2f}美元', '2024年3月末每股市值，随后清仓'),
                      tags=('买入', '卖前'), loss=(69, '{:.0f}', '%', '−', '持有期间股价跌幅'),
                      note='巴菲特2024年：“这100%是我的决定……我们亏了不少钱。”',
                      wis='行业格局一变，过去的盈利就不再可靠：护城河要看未来，不能只看历史。'),
}
VOICE = json.load(open(os.path.join(HERE, 'voice.json')))
ZH = {'report': ['股东把钱托付给了我。所以在年报里，', '我会把自己犯过的错误告诉他们。', '我认为这是一份年报，而不是一份推销文件。'],
      'ruthless': ['做到这一点，就不必害怕我的另一句话：', '让公司亏了钱，我能理解；让公司的声誉受损分毫，我绝不留情。'],
      'emotion': ['做商业和投资决策时，', '一旦把情绪带进来，你就会做很多蠢事。']}
SRC = {'report': 'HBO纪录片《成为沃伦·巴菲特》采访（2017）', 'ruthless': '1991年国会听证会 · C-SPAN',
       'emotion': 'HBO纪录片《成为沃伦·巴菲特》采访（2017）'}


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


_foot = {}


def footage_frame(key, t):
    """真实影像：按时间取帧（30fps），统一调色（略降饱和、略暖）"""
    if key not in _foot:
        cap = cv2.VideoCapture(os.path.join(WK, key + '_footage.mp4')); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f[:, :, ::-1].astype(np.float32) / 255)
        _foot[key] = fr
    fr = _foot[key]; i = int(np.clip(t * 30, 0, len(fr) - 1))
    g = fr[i]; lum = g.mean(2, keepdims=True)
    return np.clip((lum + (g - lum) * 0.72) * np.array([1.03, 1.0, 0.95], np.float32) * 1.05, 0, 1)


def place_footage(f, fr, cx, cy, box_w, box_h, a, sharpen=0.5):
    sc = min(box_w / fr.shape[1], box_h / fr.shape[0])
    img = cv2.resize(fr, (int(fr.shape[1] * sc), int(fr.shape[0] * sc)), interpolation=cv2.INTER_CUBIC)
    blur = cv2.GaussianBlur(img, (0, 0), 1.2); img = np.clip(img + sharpen * (img - blur), 0, 1)
    y0, x0 = int(cy - img.shape[0] / 2), int(cx - img.shape[1] / 2)
    reg = f[y0:y0 + img.shape[0], x0:x0 + img.shape[1]]
    reg[:] = reg * (1 - a) + img * a
    return y0, x0, img.shape[0], img.shape[1]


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
            draw_text(f, str(int(c['year'])), x, y - 22, 'num', 26, GOLD_HI, a, 'c', track=0.05)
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
    if c.get('footage'): f[:] = 0.02; return
    f[:] = get_print(c['photo']).bg * (1.0 + 0.05 * p)


def draw_return(f, c, x, y, lt, a, t_in, compact=False):
    """收益模块：左侧“投入 → 回报”两行数字滚动；右侧大号倍数从 1 滚动到最终值"""
    (vi, fi, li), (vo, fo, lo) = c['inv'], c['out']
    size = 52 if compact else 62
    t1, t2 = c.get('tags', ('投入', '回报'))
    rows = [(t1, vi, fi, li, t_in, SOFT), (t2, vo, fo, lo, t_in + 0.7, IVORY)]
    gap = 84 if compact else 108
    for k, (tag, v, fm, lab, ti, col) in enumerate(rows):
        yy = y + k * gap; aa = a * fade(lt, ti, 0.4); u = clamp01((lt - ti) / 0.6)
        if aa <= 0.002: continue
        draw_text(f, tag, x, yy + 4, 'sans_bold', 25, RED if k else SOFT, aa, 'l', track=0.3)
        w = draw_mixed(f, count(v, fm, u), x + 78, yy + 8, size, col, aa)
        draw_text(f, lab, x + 78, yy + (38 if compact else 46), 'sans_med', 22, SOFT, aa * 0.9, 'l', track=0.04)
    # 箭头：投入 → 回报
    aa = a * fade(lt, t_in + 0.45, 0.4)
    if aa > 0.002:
        ax = x + 28; y0_, y1_ = y + 18, y + gap - 30
        f[int(y0_):int(y1_), ax:ax + 2] = f[int(y0_):int(y1_), ax:ax + 2] * (1 - 0.7 * aa) + RED * 0.7 * aa
        for d in range(7):                                    # 小箭头（画出来，不用字符）
            yy_ = int(y1_ + d); f[yy_, ax - 6 + d:ax + 8 - d] = f[yy_, ax - 6 + d:ax + 8 - d] * (1 - 0.8 * aa) + RED * 0.8 * aa
    # 右侧：损失指标（暗红数字滚动）或巴菲特本人的评语
    ti = t_in + 1.2; aa = a * fade(lt, ti, 0.35); mx = L['mult_x']; my = y + gap + (8 if compact else 20)
    if c.get('loss') and aa > 0.002:
        v, fm, unit, pre, cap = c['loss']; u = clamp01((lt - ti) / 0.6)
        num = pre + fm.format(v * ease_out(u)) if pre in ('−', '') else fm.format(v * ease_out(u))
        big = 104 if compact else 128
        wn = text_mask(num, 'num', big)[0].shape[1]
        wu = text_mask(unit, 'serif_bold' if _CJK.search(unit) else 'num', 40)[0].shape[1]
        x0 = mx - wn - wu - 8
        if pre and pre not in ('−', ''): draw_text(f, pre, x0 - 10, my, 'serif_bold', 36, SOFT, aa, 'r')
        draw_text(f, num, x0, my, 'num', big, E.gold_ramp(240, RED_STOPS), aa, 'l', glow=0.08)
        draw_text(f, unit, x0 + wn + 8, my, 'serif_bold' if _CJK.search(unit) else 'num', 40, RED, aa, 'l')
        draw_text(f, cap, mx, my + 42, 'sans_med', 22, SOFT, aa * 0.9, 'r', track=0.04)
    elif c.get('verdict') and aa > 0.002:
        q, src = c['verdict']; vs = 50 if len(q) <= 8 else 44
        draw_text(f, q, mx, my - 6, 'serif_bold', vs, RED, aa, 'r', track=0.02, rise=10 * (1 - ease_out((lt - ti) / 0.8)))
        draw_text(f, src, mx, my + 42, 'sans_med', 22, SOFT, aa * 0.9, 'r', track=0.04)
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
    if c.get('footage'):
        vt = t - VOICE_AT[c['voice']] + 2.0             # 影像比原声早 2 秒开始，口型与声音对齐
        ah = a * fade(lt, 0.15, 0.6)
        y0, x0, hh, ww = place_footage(f, footage_frame(c['footage'], vt), bx, by + rise, bw, bh, ah)
        draw_text(f, c['foot_cap'], bx, y0 + hh + 34, 'sans_med', 22, SOFT, ah * 0.85, 'c', track=0.04)
    else:
        pr = get_print(c['photo']); pr.draw(f, alpha=a, k=1.0 + 0.04 * p, dx=-4 + 8 * p, dy=rise)
        if c.get('cap'):                                  # 照片说明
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
        n_en = len(' '.join(w for w, _ in words(c['voice'])))
        yz = draw_voice_lines(f, c['voice'], vt, x, y + 70, av, 33 if n_en < 140 else 30, 29, L['text_w'], 'l')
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
    t0, t1 = section('open' if name == 'report' else 'close'); vt = t - VOICE_AT[name]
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
    t0, t1 = section('open'); vt = t - VOICE_AT['report']
    fr = footage_frame('open', vt + 1.0)
    if VERT:
        Wd = W; img = cv2.resize(fr, (Wd, int(fr.shape[0] * Wd / fr.shape[1])), interpolation=cv2.INTER_CUBIC)
        blur = cv2.GaussianBlur(img, (0, 0), 1.4); img = np.clip(img + 0.45 * (img - blur), 0, 1)
        hh = img.shape[0]; y0 = 190
        if 'm' not in _open:
            ys = np.linspace(0, 1, hh)[:, None]
            _open['m'] = (np.clip(ys / 0.10, 0, 1) * np.clip((1 - ys) / 0.30, 0, 1) ** 1.4)[..., None].astype(np.float32)
        al = _open['m'] * a * fade(t, t0 + 0.1, 1.2)
        f[y0:y0 + hh] = f[y0:y0 + hh] * (1 - al) + img * al * 0.95
        draw_text(f, '2017年，巴菲特接受HBO纪录片《成为沃伦·巴菲特》采访', CX, y0 + hh + 6, 'sans_med', 22, SOFT,
                  a * fade(t, t0 + 1.0, 1.0) * 0.8, 'c', track=0.04)
        voice_badge(f, 'report', vt, CX - 170, 1170, a * fade(vt, -0.5, 0.5))
        draw_voice_lines(f, 'report', vt, CX, 1290, a, 38, 31, 1000, 'c')
    else:
        place_footage(f, fr, W - 520, H / 2, 900, 700, a * fade(t, t0 + 0.1, 1.2))
        voice_badge(f, 'report', vt, 150, 330, a * fade(vt, -0.5, 0.5))
        draw_voice_lines(f, 'report', vt, 150, 420, a, 38, 31, 760, 'l')


def title_fg(f, t, a):
    t0, _ = section('title'); lt = t - t0
    cy = 900 if VERT else 470
    draw_text(f, 'TEN COSTLY MISTAKES', CX, cy - 196, 'num', 24, GOLD, a * fade(lt, 0.0, 0.6), 'c', track=0.5)
    wv = 300 * ease_out((lt - 0.1) / 0.9); hline(f, CX - wv / 2, CX + wv / 2, cy - 166, GOLD, 0.55 * a)
    s1 = '巴菲特'; w1 = sum(E.font('serif_bold', 70).getlength(ch) + 0.3 * 70 for ch in s1) - 0.3 * 70
    draw_stagger(f, s1, CX - w1 / 2, cy - 72, 'serif_bold', 70, IVORY, a, lt, 0.1, step=0.07, track=0.3)
    s2 = '十大投资失误'; w2 = sum(E.font('serif_black', 112).getlength(ch) + 0.06 * 112 for ch in s2) - 0.06 * 112
    draw_stagger(f, s2, CX - w2 / 2, cy + 70, 'serif_black', 112, IVORY, a, lt, 0.35, step=0.06, track=0.06, rise=16)
    sweep(f, CX - w2 / 2 - 40, cy - 50, CX + w2 / 2 + 40, cy + 100, (lt - 1.2) / 1.1, 0.6)
    draw_text(f, '他把犯过的错，写进了给股东的信里', CX, cy + 170, 'sans_med', 34, GOLD_HI, a * fade(lt, 1.0, 0.7), 'c', track=0.08)


def close_fg(f, t, a):
    voice_card(f, 'emotion', t, a, 'buffett_portrait', True)
    t0, _ = section('close'); lt = t - t0
    items = ['远离坏生意', '慎用股票付', '不在高点买', '错了马上改']
    if VERT:
        xs = [CX - 372, CX - 124, CX + 124, CX + 372]
        for k, s in enumerate(items):
            aa = a * fade(lt, 9.6 + 0.4 * k, 0.5)
            draw_text(f, s, xs[k], 1770, 'serif_bold', 34, GOLD_HI, aa, 'c', track=0.06, rise=10 * (1 - ease_out((lt - 9.6 - 0.4 * k) / 0.7)))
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
    c0 = section('textile')[0]; c1 = section('paramount')[1]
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
