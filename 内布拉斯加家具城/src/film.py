"""主程序：影像铺底 → 压暗 → 叠层 → 字幕 → 章名、角标。
python3 src/film.py WORK frame 12.3s,45s out#.jpg | chunk a b out.mp4；ORIENT=v / h 两版各自渲染"""
import re, sys
from ov import *
from kit import _SAY, _sprite
import scenes
from edit import cut_list
from prep import META, OLDN
from script import LINES
from brand import Hud, GOLD_STOPS
NFRAMES = NF
KIND = {l[0]: l for l in LINES}
TXT = {l[0]: l[2] for l in LINES}

# ---------------------------------------------------------------- 镜头排程
SH = []
for a, b, r, o in cut_list():
    SH.append((a, b, r, o))
for _a, _b in zip(SH, SH[1:]):                                                           # 人像不和别的画面叠在一起：先暗后亮
    if any(re.search(r'^i:.*(munger|buffett|pair_|doc_)', x[2]) for x in (_a, _b)): _b[3].setdefault('dip', 1)
def soft(k):
    """第 k 个切点：任一侧是压暗 / 静照 / 换章 → 叠化，否则硬切"""
    if k <= 0: return 0
    A, B = SH[k - 1], SH[k]
    if any(x[2].startswith('i:') or x[3].get('d') or x[3].get('bl') or x[3]['id'].startswith('@') for x in (A, B)): return min(.18, (A[1] - A[0]) * .3, (B[1] - B[0]) * .3)
    return 0
SOFT = [soft(k) for k in range(len(SH))] + [0]
LIVE = {}
def shot(k, i):
    if k not in LIVE:
        a, b, r, o = SH[k]; LIVE[k] = Shot(a, b, r, o)
        for j in [j for j in LIVE if j < k - 1 or j > k + 1]: LIVE.pop(j).close()
    f = LIVE[k].frame(i); o = SH[k][3]; d = o.get('d', 0)
    return cv2.addWeighted(f, 1 - d, np.full_like(f, BG), d, 0) if d else f
STARTS = [s[0] for s in SH]
def mix(a, b, u, dip):
    if dip: v = abs(2 * u - 1); f = a if u < .5 else b; return cv2.addWeighted(f, v, np.full_like(f, BG), 1 - v, 0)      # dip：先压黑再亮起，两张画面不叠在一起
    return cv2.addWeighted(a, 1 - u, b, u, 0)
def backdrop(im, i):
    t = i / FPS; k = max(0, int(np.searchsorted(STARTS, t, 'right')) - 1)
    f = shot(k, i); h = SOFT[k]; h2 = SOFT[k + 1]
    if h and t < SH[k][0] + h: u = .5 + .5 * (t - SH[k][0]) / h; f = mix(shot(k - 1, i), f, eio(u), SH[k][3].get('dip'))
    elif h2 and k + 1 < len(SH) and t > SH[k][1] - h2: u = .5 * (1 - (SH[k][1] - t) / h2); f = mix(f, shot(k + 1, i), eio(u), SH[k + 1][3].get('dip'))
    im[:PIC_H] = f

# ---------------------------------------------------------------- 影像署名（年代 / 照片说明），相同的相邻镜头合并
CR = json.load(open('assets/media/credits.json')); Y = lambda k: (re.search(r'(?:19|20)\d\d', str(CR[k].get('date') or '')) or [''])[0]
CAP = {'GEICO/article_head': '巴菲特写 GEICO 的文章，1951 年 12 月', 'GEICO/article_head_v': '巴菲特写 GEICO 的文章，1951 年 12 月', 'loc_chanute': '堪萨斯州一家卖旧炉子、旧家具的小店，1940 年', 'loc_jaws': '奥马哈海滩，1944 年 6 月 6 日', 'loc_boston': '奥马哈，1938 年', 'c_nfm_tent': '股东会周末，家具城门外的大帐篷，2008 年 · TEDizen（CC BY-SA 2.0）', 'c_bh2025': '伯克希尔股东会，2025 年', 'c_brk2015': '伯克希尔股东会，2015 年', 'c_costco_ext': 'Costco 门店，2021 年', 'c_costco_int': 'Costco 卖场，2008 年', 'c_costco_int2': 'Costco 卖场，2016 年', 'c_kiewit': '伯克希尔总部所在的大楼，奥马哈',
       'c_nfm_kc': '内布拉斯加家具城堪萨斯城店，2021 年', 'c_omaha_harrah': '奥马哈，2026 年', 'c_sees_hq': '喜诗糖果，2008 年', 'c_west_omaha': '奥马哈西区，2012 年', 'loc_boston_sky': '波士顿，2019 年', 'loc_brandeis': '奥马哈的布兰代斯百货，1938 年',
       'loc_dallas': '达拉斯，2012 年', 'loc_desmoines': '得梅因，1980 年代', 'loc_houston': '休斯敦，2014 年', 'loc_ks_speedway': '堪萨斯城西郊，2021 年', 'loc_loans': '奥马哈道格拉斯街，1938 年', 'loc_omaha_a': '奥马哈，1938 年', 'loc_omaha_d': '奥马哈，1938 年', 'loc_omaha_e': '奥马哈，1938 年', 'loc_omaha_signs': '奥马哈老城，2021 年', 'loc_ru1': '俄罗斯帝国的村庄，1909 年', 'loc_ru2': '俄罗斯帝国的村庄，1909 年', 'loc_ru3': '俄罗斯帝国的村庄，1905—1915 年间',
       'loc_sa_furn': '得州圣安东尼奥的一家二手家具店，1939 年', 'loc_slc': '盐湖城，2022 年', '伊斯卡/c_g_omaha_snow': '奥马哈的冬天，2021 年', '伯克希尔/pair_h': '', '伯克希尔/pair_v': '', '怡安/buffett10_h': '巴菲特，2010 年', '伯克希尔/buffett10n_v': '巴菲特，2010 年', 'GEICO/buffett15_h': '巴菲特，2015 年', '伯克希尔/buffett15n_v': '巴菲特，2015 年', 'GEICO/buffettku_h': '巴菲特，2005 年', '怡安/buffettkun_v': '巴菲特，2005 年', 'GEICO/munger_h': '芒格，2010 年', '伯克希尔/mungern_v': '芒格，2010 年', 'GEICO/geico_hq2': 'GEICO 总部，2014 年摄'}
VC = {'carp': '资料影像，地毯宣传片', 'allen': '资料影像，地毯店电视广告', 'dollar': '资料影像，美国杂货店', 'fork': '资料影像，2003 年', 'dday': '诺曼底，1944 年 6 月', 'bulg': '突出部战役，1944 年 12 月', 'immi': '资料影像，1946 年教育片', 'aef': '西伯利亚，1918—1920 年', 'bears': '灰熊，黄石国家公园', 'torn': '资料影像，1950 年代的一场龙卷风', 'court': '资料影像，1940 年', 'blackm': '资料影像，1940 年代', 'dawn1': '资料影像，1937 年', 'sot_blumkins': ''}
VR = {'omaha_fly': '奥马哈，航拍 · MB Baltijos Rinkodara（CC BY 3.0）', 'office50': '资料影像，1950 年代', 'lifeins': '资料影像，1940 年代', 'bank47': '资料影像，1940 年代', 'tele46': '资料影像，1940 年代', 'money47': '资料影像，1940 年代', 'thrift': '资料影像，二十世纪中叶的美国', 'choc': '资料影像，美国一家巧克力工厂', 'selling': '资料影像，1950 年代', 'bigtrain': '资料影像，1950 年代', 'dc40': '资料影像，1940 年代的华盛顿', 'cnbc': '巴菲特接受 CNBC 采访，2026 年 7 月', 'voa_detroit': '底特律的废弃厂房', 'tx24': '资料影像，1920 年代的纺织厂', 'grail42': '资料影像，1942 年', 'campus42': '资料影像，1942 年的一所大学', 'berkfire': '资料影像', 'tips58': '资料影像，1958 年', 'dynam1': '资料影像，二十世纪中叶的美国', 'bldhw': '资料影像', 'midw': '资料影像'}
def cap(r):
    if r.startswith('i:'): return CAP.get(r[2:], '')
    if r.startswith('b3_'): return '三维示意动画'
    n = r.split('@')[0]; y = str(META.get(n, {}).get('year') or '')
    if n in VC: return VC[n]
    if r.startswith('r:'): k = r.split('/')[-1]; return next((v for q, v in VR.items() if k.startswith(q)), '')
    return f'资料影像，{y[:3]}0 年代' if y[:2] == '19' else ''
CAPS = []
for a, b, r, o in SH:
    s = '' if (o.get('bl') or o.get('d', 0) > .4) and not r.startswith('i:') else cap(r)
    if s and CAPS and CAPS[-1][2] == s and a - CAPS[-1][1] < .05: CAPS[-1][1] = b
    else: CAPS.append([a, b, s])
CAPS = [c for c in CAPS if c[2] and c[1] - c[0] > 1.5]

# ---------------------------------------------------------------- 字幕：逐短语，一行放不下才分两行
P0 = '，。；：？！'
def _parts(s):
    out, cur = [], ''
    for x in re.split('([' + P0 + '])', s):
        if not x: continue
        if x in P0: out.append((cur + (x if x in '？！' else ''), x)); cur = ''
        else: cur += x
    if cur: out.append((cur, ''))
    return [q for q in out if q[0].strip()]
def _split2(txt, say):
    """按屏幕文字决定短语怎么并，读音文字跟着同样分组（数字写法不同，长短会变）"""
    A, B = _parts(txt), _parts(say); assert len(A) == len(B), (A, B); m = []
    for (x, p), (y, _) in zip(A, B):
        if m and ((len(m[-1][0].strip('“”')) < 5 and m[-1][1] not in '。？！') or (len(x.strip('“”')) < 5 and p in '。？！' and m[-1][1] not in '。？！')): m[-1] = [m[-1][0] + ' ' + x, p, m[-1][2] + ' ' + y]
        else: m.append([x, p, y])
    return [q[0] for q in m], [q[2] for q in m]
SSZ, SW = HV(56, 50), HV(980, 1560)
SUBS = []
for g in TL['segs']:
    i = g['id']
    if i.startswith('sot'): continue
    tc, sc = _split2(TXT[i], _SAY[i]); pos, st = 0, []
    for c in sc: k = _SAY[i].find(c.split(' ')[0].rstrip('？！'), pos); k = pos if k < 0 else k; st.append(next((S(i) + tt for idx, tt in g['ct'] if idx >= k), S(i))); pos = k + len(c)
    en = st[1:] + [E(i)]
    for j, (x, u, v) in enumerate(zip(tc, st, en)):
        last = j == len(tc) - 1; SUBS.append((u - (.05 if j == 0 else 0), v + (.22 if last else 0), x))
BR = ['我们给了 B 太太|一张 5500 万美元的支票', '狄拉德百货|是当时全国最成功的百货公司之一', 'B 太太把隔壁的大楼和土地|卖给了家具城', '每天晚上 都把白天学到的|英语单词教给妈妈', '要面对的 却是财力雄厚、|扎根多年的老店', '巴菲特拿家具城|和一家叫莱维茨的公司作了比较', '莱维茨是当时|全美最大的家具专营零售商', '差不多是|全国其他任何一家家居店的两倍', '远远胜过|用便宜的价格买一家普通的公司', '巴菲特转述了|91 岁的 B 太太对当地报纸说的话', '巴菲特又给来奥马哈|参加股东会的人出了个主意', '95 岁的 B 太太|和家里人意见不合 辞职走了', '也就是保证|以后不跟家具城抢生意的协议', '逢年过节|B 太太一大家子人聚在一起吃饭', 'B 太太一家|就推荐了三家外地的家具零售商', '伯克希尔旗下|家居零售业务的收入降了 6.4%']     # 竖版要分两行的字幕，不把词拆开
NB = lambda x: x.replace('|', '').replace(' ', '')
BR = {NB(x): x.split('|') for x in BR}
def subtitles(cv, t):
    cv.tag = 'sub'
    for u, v, s in SUBS:
        if u <= t < v:
            a = cl(min((t - u) / .10, (v - t) / .08)); L = wrap_zh(s, 'sans_bold', SSZ, SW); L = BR.get(NB(s), L) if len(L) > 1 else L; y = HV(1562, 986) - (HV(0, 34) if len(L) > 1 else 0)
            for j, l in enumerate(L): cv.text(l, W / 2, y + j * SSZ * 1.32, SSZ, 'sans_bold', WHITE, a, stroke=3, shadow=.9)
            break

# ---------------------------------------------------------------- 原声
from script import SOTS
SOT = {'sot_' + k: ({'good': '巴菲特原声，CNBC 专访，2026 年 7 月 15 日', 'attacks': '巴菲特原声，CNBC 专访，2026 年 7 月 15 日', 'blumkins': '巴菲特原声，伯克希尔 1994 年股东会'}[k], [(('“' if j == 0 else '') + e + ('”' if j == len(v['ph']) - 1 else ''), z) for j, (e, z) in enumerate(v['ph'])]) for k, v in SOTS.items()}
def sot(cv, t):
    for i, (lab, L) in SOT.items():
        g = SEG[i]; a0, a1 = g['start'] - .3, E(i) + .15
        if not a0 < t < a1: continue
        cv.tag = 'sot'; A = env(t, a0, a1, .4, .3); ez, zz, w = HV(42, 40), HV(52, 48), HV(936, 1560)
        cv.grad(0, HV(880, 470), W, HV(1470, 1000), 0, HV(.96, .95)); cv.dim(.95 * (1 if HZ else 0), 1000, H)
        x = HV(72, 180); ph = g['ph']; y0 = HV(1165, 756)
        cv.box(x, y0 - 22, x + 6, y0 + 22, GOLD, A); cv.text(lab, x + 24, y0, HV(38, 34), 'sans_bold', GOLD2, A, 'l')
        for (p0, p1), (en, zh) in zip(ph, L):
            u, v = g['start'] + p0 - (.25 if p0 == 0 else 0), g['start'] + p1 + (.1 if p1 >= g['dur'] - .1 else 0)
            if not u <= t < v: continue
            a = A * cl(min((t - u) / .18, (v - t) / .12)); y = y0 + HV(74, 64)
            for s in wrap_en(en, 'corm_med', ez, w): cv.text(s, x, y, ez, 'corm_med', WHITE, a, 'l'); y += ez * 1.22
            y += HV(30, 20)
            for s in wrap_zh(zh, 'sans_bold', zz, w): cv.text(s, x, y, zz, 'sans_bold', WHITE, a, 'l', stroke=2); y += zz * 1.36

# ---------------------------------------------------------------- 章名、片名、片尾
CHN = ['五百美元', '凭什么便宜', '一张支票', '开到隔壁', '走出奥马哈', '还能好多久', '一个承诺']
CHS = ['五百美元', '凭什么便宜', '一张支票', '开到隔壁', '走出奥马哈', '还能好多久', '一个承诺']; NUM = '一二三四五六七'; NC = len(CHN)

def chapter(cv, t):
    cv.tag = 'chap'
    for j, s in enumerate(CHN):
        a = CH[f'ch{j + 1}'][0]; b = a + 2.05
        if a - .1 < t < b + .15:
            k = on(t, a, .6); q = env(t, a - .1, b + .15, .3, .3); cx, y = W / 2, HV(800, 500); z = fit(s, 'serif_black', HV(100, 118), HV(940, 1500)); w = tw(s, 'serif_black', z)
            cv.text(s, cx, y + 14 * (1 - k), z, 'serif_black', CREAM, q * k); cv.box(cx - w / 2 * k, y + z * .95, cx + w / 2 * k, y + z * .95 + 4, GOLD, q); cv.text('第' + NUM[j] + '章', cx, y - z * 1.15, HV(42, 42), 'sans_med', GOLD2, q * k, tr=.3)
def title(cv, t):
    a, b = CH['title']
    if not a - .1 < t < b + .1: return
    cv.tag = 'title'; q = env(t, a - .05, b + .1, .15, .3); cv.dim(HV(.34, .28) * q); cx, y = W / 2, HV(1190, 762); k = on(t, a, .5); z = HV(192, 170)
    [cv.text(s, cx, y + HV((j - 1) * 236, 0), z, 'serif_black', GOLD2, q * k, k=1.10 - .10 * k, tr=.03) for j, s in enumerate(HV(('一张支票，', '换一个承诺'), ('一张支票，换一个承诺',)))]; w = HV(330, 460) * on(t, a + .25, .6); cv.box(cx - w, y + z * .72, cx + w, y + z * .72 + 4, GOLD, q); cv.text('巴菲特与内布拉斯加家具城', cx, y + z * .72 + HV(90, 84), HV(66, 70), 'serif_semi', CREAM, q * on(t, a + .35, .5))
NX0, NX1, NY = HV((50, 1030, 196), (60, 1500, 44)); NG = HV(9, 12); NZ = HV(30, 26); NT0, NT1 = CH['ch1'][0] + .3, S('p1') - .1
_cw = [max(tw(CHN[j], 'sans_bold', NZ) + 14, 150) for j in range(NC)]
def nav(cv, t):
    """顶部章节栏（与《伯克希尔》一期同款）：一章一段，读过的暗金、当前的亮金随时间填满并展开写出章名，没到的灰；结束语之后收起"""
    if not NT0 < t < NT1: return
    a = env(t, NT0, NT1, .6, .6); cv.tag = 'nav'; cur = max(j for j in range(NC) if t >= CH[f'ch{j + 1}'][0]); u = eio((t - CH[f'ch{cur + 1}'][0]) / .7) if cur else 1
    def lay(c): o = (NX1 - NX0 - NG * (NC - 1) - _cw[c]) / (NC - 1); return np.array([_cw[c] if j == c else o for j in range(NC)])
    ws = lay(cur) * u + (lay(cur - 1) if cur else 0) * (1 - u); x = NX0
    for j in range(NC):
        c0, c1 = CH[f'ch{j + 1}']; c1 = min(c1, NT1); w = ws[j]; cv.box(x, NY - 2, x + w, NY + 3, (120, 120, 126), a * .55); f = cl((t - c0) / (c1 - c0))
        if f > 0: cv.box(x, NY - 2, x + w * f, NY + 3, GOLD2 if j == cur else (150, 124, 78), a)
        if j == cur: q = a * cl((u - .75) * 4); q and cv.text(CHN[j], x + w / 2, NY + HV(38, 32), NZ, 'sans_bold', CREAM, q)
        elif w < lay(cur)[j] + 6 or u > .6:
            z = HV(NUM[j], CHS[j]); q = a * (cl((u - .6) / .4) if j == cur - 1 else 1); cv.text(z, x + w / 2, NY + HV(38, 32), fit(z, 'sans_med', HV(26, 22), w + NG - 4), 'sans_med', (188, 160, 108) if j < cur else (165, 165, 168), q * .95)
        x += w + NG
_logo = None
def ending(cv, t):
    global _logo
    a = CH['end'][0] + 2.0
    if t < a: return
    cv.tag = 'end'; k = on(t, a, .8); q = 1.0; cx, y = W / 2, HV(760, 440); z = HV(300, 280)
    if _logo is None:
        g = Image.open('../brand/logo_baman.png').convert('RGBA').resize((z, z), Image.LANCZOS); g = np.asarray(g); _logo = (g[..., :3], g[..., 3])
    if cv.im is not None:
        r = z; gl = np.zeros((3 * r, 3 * r), np.uint8); cv2.circle(gl, (3 * r // 2, 3 * r // 2), int(r * .5), 255, -1); gl = cv2.GaussianBlur(cv2.resize(gl, None, fx=.25, fy=.25), (0, 0), r * .06); gl = cv2.resize(gl, (3 * r, 3 * r)); cv.paint(cx - 1.5 * r, y - 1.5 * r, gl, (70, 120, 190), .30 * k)
        cv.paint(cx - z / 2, y - z / 2, _logo[1], _logo[0], k)
    k2 = on(t, a + .5, .8); cv.text('巴芒价值', cx, y + z * .5 + HV(120, 110), HV(130, 124), 'serif_black', GOLD2, k2, tr=.08); cv.text('BUFFETT · MUNGER', cx, y + z * .5 + HV(232, 214), HV(44, 42), 'sans_med', CREAM, k2 * .9, tr=.22)
    k3 = on(t, a + 1.1, .8); ly = y + z * .5 + HV(306, 278); w = HV(300, 300) * k3; cv.box(cx - w, ly, cx + w, ly + 2, GOLD, k3 * .9)
    gold_line(cv, '关注「巴芒价值」，传承大师智慧，领悟投资真谛', cx, ly + HV(66, 58), HV(40, 38), on(t, a + 1.4, .6), t - a - 2.5)
_gl = {}
def gold_line(cv, s, x, y, sz, a, ts):
    """片尾关注语：品牌金竖向渐变，ts 秒起扫过一次 1.4 秒流光（与各期片尾同一句、同一质感）"""
    if a <= .004: return
    cv.text(s, x, y, sz, 'serif_semi', GOLD2, a, tr=.04)                # 登记版式、铺阴影
    if cv.im is None: return
    m, _, p, base = _sprite(s, 'serif_semi', sz, .04, 0, .8)
    if s not in _gl:
        r = np.nonzero(m.max(1) > 8)[0]; u = np.clip((np.arange(m.shape[0]) - r[0]) / (r[-1] - r[0]), 0, 1)
        _gl[s] = np.repeat(np.stack([np.interp(u, [q[0] for q in GOLD_STOPS], [q[1][c] for q in GOLD_STOPS]) for c in range(3)], 1)[:, None], m.shape[1], 1).astype(np.float32)
    col = _gl[s]; u = ts / 1.4
    if 0 <= u <= 1:
        xs = np.arange(m.shape[1])[None] + np.arange(m.shape[0])[:, None] * .6; col = np.clip(col + np.exp(-((xs - (-60 + eio(u) * (m.shape[1] + 120))) / 30) ** 2)[..., None] * 150, 0, 255)
    cv.paint(x - tw(s, 'serif_semi', sz, .04) / 2 - p, y + sz * .36 - base, m, col, a)
# 正片中途的关注条：一句话说完时浮出，避开引语卡、图表、章节卡；最后一次多带一行品牌语
FOLLOWS = [E(k) for k in ('a4', 'b17', 'd8', 'f4')]; _lg = None
def follow_pill(cv, t):
    global _lg
    for j, t0 in enumerate(FOLLOWS):
        if not t0 < t < t0 + 4.5: continue
        cv.tag = 'pill'; q = env(t, t0, t0 + 4.5, .4, .4); last = j == len(FOLLOWS) - 1; z = 52; z1, z2 = HV(34, 32), HV(26, 24)
        s1, s2 = '关注 @巴芒价值', '传承大师智慧，领悟投资真谛'; w = 22 + z + 16 + max(tw(s1, 'sans_bold', z1), tw(s2, 'sans_med', z2) if last else 0) + 34; h = 104 if last else 80
        x1 = W - HV(44, 44); x0 = x1 - w; y = HV(1838, 830) + 16 * (1 - eo((t - t0) / .4)); x = x0 + 22 + z + 16
        cv.box(x0, y - h / 2, x1, y + h / 2, (8, 9, 15), q * .82, r=h // 2); cv.frame(x0, y - h / 2, x1, y + h / 2, GOLD, q * .6, r=h // 2 - 1)
        if _lg is None: g = np.asarray(Image.open('../brand/logo_baman.png').convert('RGBA').resize((z, z), Image.LANCZOS)); _lg = (g[..., :3], g[..., 3])
        cv.paint(x0 + 22, y - z / 2, _lg[1], _lg[0], q)
        cv.text(s1, x, y - (19 if last else 0), z1, 'sans_bold', WHITE, q, 'l', shadow=0)
        if last: cv.text(s2, x, y + 25, z2, 'sans_med', GOLD2, q, 'l', shadow=0)
HUD = Hud(scale=1, frame_w=W)
if not HZ: HUD.y0 += 58

# ---------------------------------------------------------------- 合成
OVS = sorted(scenes.OV, key=lambda o: o['t0'])
for o in OVS:                                        # 文件原页的标亮和引语只属于那一页：切镜头前退完，不浮到下一个画面上
    if o['name'] in ('文件', '引语'): o['t1'] = min([o['t1']] + [b for a, b, r, _ in SH if (o['name'] == '引语' or r.startswith('i:doc_')) and a - .2 < o['t0'] < b]); o['fo'] = .2
SCR = {'low': (.86, .0), 'mid': (.92, .22), 'full': (.80, .44), 'left': (.97, .22), 'doc': (0, 0)}
def compose(cv, t):
    end = t >= CH['end'][0] + 1.7
    act = [(o, env(t, o['t0'], o['t1'], o['fi'], o['fo'])) for o in OVS if o['t0'] < t < o['t1']]
    # 常驻压暗：竖版画面底边化入黑色字幕区；横版字幕带
    if HZ: cv.grad(0, 760, W, 1080, 0, .80); cv.grad(0, 0, W, 230, .74, 0)
    else: cv.grad(0, 1130, W, 1471, 0, 1.0); cv.grad(0, 0, W, 330, .80, 0)
    na = env(t, NT0, NT1, .6, .6)                                                 # 章节栏的底
    if na: cv.grad(0, 0, W, HV(250, 104), .9 * na, .72 * na); cv.grad(0, HV(250, 104), W, HV(330, 160), .72 * na, 0)
    low_, dim_ = 0, 0
    for o, a in act: l, d = SCR[o['scr']]; low_, dim_ = max(low_, l * a), max(dim_, d * a)
    if dim_: cv.dim(dim_, 0, PIC_H)
    if low_:
        if HZ: cv.grad(0, 0, 1500, H, low_, 0, vert=False); cv.grad(0, 430, W, 1080, 0, low_ * .55)
        else: cv.grad(0, 760 if act[0][0]['scr'] == 'left' else 620, W, 1030 if act[0][0]['scr'] == 'left' else 1290, 0, low_ * .92); _k = low_ * .92; cv.dim(_k * _k * (3 - 2 * _k), 1030 if act[0][0]['scr'] == 'left' else 1290, PIC_H)
    if end: cv.dim(eio((t - CH['end'][0] - 1.7) / .7))
    for o, a in act: cv.tag = 'ov:' + o['name']; o['fn'](cv, t, a)
    cv.tag = 'src'
    for o, a in act:
        if o['src']:
            q = a * on(t, o['t0'] + .3, .4)
            cv.text(o['src'], HV(W / 2, W - 60), HV(1704, 1046), fit(o['src'], 'sans_med', HV(28, 24), HV(960, 900)), 'sans_med', GREY, q * .95, HV('m', 'r'), shadow=.6)
    if not end:
        cv.tag = 'cap'
        for a, b, s in CAPS:
            if a < t < b: cv.text(s, HV(W / 2, 70), HV(1758, 1046), HV(26, 24), 'sans_med', GREY, env(t, a, b, .2, .15) * .75, HV('m', 'l'), shadow=.6)
    title(cv, t); chapter(cv, t); nav(cv, t); sot(cv, t); subtitles(cv, t); follow_pill(cv, t); ending(cv, t)
def render(i):
    t = i / FPS; im = np.empty((H, W, 3), np.uint8); im[:] = BG; backdrop(im, i); cv = Canvas(im); compose(cv, t)
    if t < .5: cv.dim(1 - eio(t / .5))
    x0, y0, x1, y1 = W - 420, 0, W, HV(260, 200); q = im[y0:y1, x0:x1].astype(np.float32) / 255; full = HUD.x0; HUD.x0 -= x0
    try: HUD.draw(q, t, 1 - cl((t - CH['end'][0] - 1.7) / .5))
    finally: HUD.x0 = full
    im[y0:y1, x0:x1] = (q.clip(0, 1) * 255 + .5).astype(np.uint8)
    if t > TOTAL - 1.0: cv.dim(eio((t - TOTAL + 1.0) / .9))
    return im

if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'frame':
        for k in sys.argv[3].split(','):
            i = int(round(float(k.rstrip('s')) * FPS)) if k.endswith('s') else int(k); cv2.imwrite(sys.argv[4].replace('#', k), render(min(i, NF - 1))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    elif mode == 'speeds':
        for a, b, r, o in SH:
            if not r.startswith('i:'):
                s = Shot(a, b, r, o)
                if s.sp < .8: print(f'{o["id"]} {r} {b - a:.1f}s ×{s.sp:.2f}' + ('（虚化底图）' if o.get('bl') else ''))
    elif mode == 'chunk':
        a, b, path = int(sys.argv[3]), min(int(sys.argv[4]), NF), sys.argv[5]
        pv = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-g', '60', '-threads', '1', path], stdin=subprocess.PIPE)
        for i in range(a, b):
            pv.stdin.write(render(i).tobytes())
            if (i - a) % 150 == 0: print(path, i, flush=True)
        pv.stdin.close(); sys.exit(pv.wait())
