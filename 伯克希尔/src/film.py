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
for _a, _b in zip(SH, SH[1:]):                                                           # 原件页接原件页：先暗后亮，两页的字不叠在一起
    if _a[2].startswith('i:doc_') and _b[2].startswith('i:doc_'): _b[3]['dip'] = 1
def soft(k):
    """第 k 个切点：任一侧是压暗 / 静照 / 换章 → 叠化，否则硬切"""
    if k <= 0: return 0
    A, B = SH[k - 1], SH[k]
    if any(x[2].startswith('i:') or x[3].get('d') or x[3].get('bl') or x[3]['id'].startswith('@') for x in (A, B)): return min(.18, (A[1] - A[0]) * .3, (B[1] - B[0]) * .3)
    return 0
SOFT = [soft(k) for k in range(len(SH))] + [0]
LIVE = {}; WARM = np.diag([1., .7, .3]).astype(np.float32)
def shot(k, i):
    if k not in LIVE:
        a, b, r, o = SH[k]; LIVE[k] = Shot(a, b, r, o)
        for j in [j for j in LIVE if j < k - 1 or j > k + 1]: LIVE.pop(j).close()
    f = LIVE[k].frame(i); o = SH[k][3]; d = o.get('d', 0)
    if d and SH[k][2].startswith('bf_sunr'): f = cv2.transform(f, WARM)                     # 压暗后的白太阳会变成灰盘：染成暖色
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
CAP = {'moody_h': '约翰·穆迪，1903 年', 'pitchn_v': '巴菲特在棒球赛开球仪式上，2013 年', 'l_heinz57_h': '亨氏“57 种”商标，1907 年', 'l_heinz57_v': '亨氏“57 种”商标，1907 年', 'l_kraft11_h': '卡夫的商标，1911 年', 'l_kraft11_v': '卡夫的商标，1911 年', 'mungern_v': '查理·芒格，2010 年', 'buffett10n_v': '巴菲特，2010 年', 'buffett15n_v': '巴菲特，2015 年', 'nfm_sign_h': '收购家具城的提议书，1983 年 8 月 30 日', 'nfm_sign_v': '收购家具城的提议书，1983 年 8 月 30 日', 'GEICO/article_head_v': '巴菲特 1951 年写 GEICO 的文章', 'GEICO/article_face_v': '巴菲特 1951 年写 GEICO 的文章', 'pair_h': '芒格，2010 年；巴菲特，2010 年', 'pair_v': '芒格，2010 年；巴菲特，2010 年', 'buffett10_h': '巴菲特，2010 年', 'buffett10_v': '巴菲特，2010 年', 'buffett15_h': '巴菲特，2015 年', 'buffett15_v': '巴菲特，2015 年', '巴菲特与苹果/buffett_ku': '巴菲特与大学生见面，2005 年', '巴菲特与苹果/buffett_osu': '巴菲特与来访的大学生，2010 年', '巴菲特与苹果/buffett_pitch': '巴菲特在棒球赛开球仪式上，2013 年',
       'munger_h': '查理·芒格，2010 年', 'munger_v': '查理·芒格，2010 年', 'GEICO/munger': '查理·芒格，2010 年', 'abel_h': '格雷格·阿贝尔', 'abel_v': '格雷格·阿贝尔', 'GEICO/agm15': '巴菲特与盖茨，伯克希尔股东会，2015 年', 'GEICO/agm25': '伯克希尔股东会，2025 年', '台积电/c_bh2025_stage': '伯克希尔股东会，2025 年', '台积电/c_bh2025': '伯克希尔股东会，2025 年',
       '精密铸件/c_kiewit': '伯克希尔总部所在的大楼，奥马哈', '巴菲特与苹果/kiewit': '伯克希尔总部所在的大楼，奥马哈', 'GEICO/kiewit': '伯克希尔总部所在的大楼，奥马哈', '巴菲特与苹果/omaha_2026': '奥马哈，2026 年 8 月', '巴菲特与苹果/omaha_river': '奥马哈', '伊斯卡/c_g_omaha_snow': '奥马哈', 'GEICO/omaha_a': '奥马哈，1938 年', 'GEICO/omaha_b': '奥马哈，1938 年', 'GEICO/omaha_c': '奥马哈，1938 年', 'GEICO/omaha_d': '奥马哈，1938 年', 'GEICO/omaha_e': '奥马哈，1938 年', 'GEICO/omaha_signs': '奥马哈', 'l_om38': '奥马哈，1938 年', 'l_om38b': '奥马哈，1938 年', 'l_grocery': '奥马哈的一家杂货店，1938 年',
       'l_fr_mills': '福尔里弗的棉纺厂，约 1910 年', 'l_kp_weave': '福尔里弗的菲利普王工厂，后来归入伯克希尔，1916 年', 'l_kp_spin': '菲利普王工厂，1916 年', 'l_kp_mule': '菲利普王工厂，1916 年', 'l_kp_warp': '菲利普王工厂，1916 年', 'l_nb_night': '新贝德福德的纺织厂，1941 年', 'l_nb_fog': '新贝德福德，1941 年', 'l_nb_house': '新贝德福德，纺织厂旁的工人住宅，1941 年', 'l_nb_out': '新贝德福德，纺织厂外，1941 年', 'l_nb_out2': '新贝德福德，纺织厂外，1941 年', 'l_nb_enter': '新贝德福德，走进纺织厂的工人，1941 年', 'l_nb_area': '马萨诸塞州的工业区', 'l_nb_run': '新贝德福德，跑着去上工的工人，1912 年', 'l_nb_home': '新贝德福德，下班的工人，1912 年', 'l_nb_mule': '新贝德福德的棉纺厂，1912 年', 'l_nb_noon': '新贝德福德，去上工的年轻人，1911 年', 'l_fr_merch': '福尔里弗的纺织厂，1916 年', 'l_fr_newold': '福尔里弗的纺织厂，1916 年',
       'l_candy1': '糖果店柜台，1951 年', 'l_candy2': '糖果店柜台，1953 年', 'l_oiltank': '储油罐，1948 年', 'l_oiltank2': '储油罐，1948 年', 'l_capitol': '美国国会', 'l_wall': '纽约华尔街', 'l_nyse': '纽约证券交易所', 'l_walton': '沃尔顿的五分一角商店，本顿维尔',
       'GEICO/article_head': '巴菲特 1951 年写 GEICO 的文章', 'GEICO/article_face': '巴菲特 1951 年写 GEICO 的文章', 'GEICO/columbia': '哥伦比亚大学，约 1905 年', 'GEICO/columbia_lib': '哥伦比亚大学图书馆，约 1900 年', 'GEICO/union_st': '华盛顿联合车站，二十世纪初', 'GEICO/geico_hq': 'GEICO 总部大楼', 'GEICO/geico_hq2': 'GEICO 总部大楼', 'GEICO/geico1976': 'GEICO 的汽车定损站，1976 年', 'GEICO/geico_car20': 'GEICO 的广告车', 'GEICO/amex1958': '美国运通的办公室，1958 年', 'GEICO/sees': '喜诗糖果', '喜诗糖果/sees_hq': '喜诗糖果', 'GEICO/coke': '可口可乐', '巴菲特与可口可乐/coke_ad_1890s': '可口可乐广告，1890 年代', '巴菲特与可口可乐/evans_coke_shack_1935': '亚拉巴马州的可口可乐小店，1935 年', '巴菲特与苹果/apple_5th': '苹果第五大道店，纽约', '巴菲特与苹果/apple_5th_2006': '苹果第五大道店，2006 年', '巴菲特与苹果/apple_5th_displays': '苹果第五大道店，2011 年', '巴菲特与苹果/apple_park_aerial': '苹果总部', '巴菲特与苹果/apple_park_dusk': '苹果总部', '巴菲特与苹果/treasury': '美国财政部',
       'BNSF/c_bnsf_coal': 'BNSF 铁路', 'BNSF/c_bnsf_coal2': 'BNSF 铁路', 'BNSF/c_bnsf_grain': 'BNSF 铁路', 'BNSF/c_bnsf_im': 'BNSF 铁路', 'BNSF/c_bnsf_im2': 'BNSF 铁路', 'BNSF/c_bnsf_bridge': 'BNSF 铁路', 'BNSF/c_bnsf_bridge2': 'BNSF 铁路', 'BNSF/c_bnsf_winter': 'BNSF 铁路', 'BNSF/c_bnsf_locos': 'BNSF 铁路', '内布拉斯加家具城/c_nfm_tent': '内布拉斯加家具城', '内布拉斯加家具城/c_nfm_tent2': '内布拉斯加家具城', '内布拉斯加家具城/c_nfm_kc': '内布拉斯加家具城', 'GEICO/nfm': '内布拉斯加家具城', '内布拉斯加家具城/c_west_omaha': '奥马哈', '内布拉斯加家具城/loc_sa_furn': '得克萨斯的一家旧家具店，1939 年',
       '伊斯卡/c_inserts': '切削刀片', '伊斯卡/c_facemill': '硬质合金铣刀', '伊斯卡/c_cnc_sparks': '金属切削', '伊斯卡/c_i_iscar_hand': '伊斯卡的工厂', '伊斯卡/c_f_lehman_ts': '雷曼兄弟总部，纽约', '穆迪/c_nyse_floor': '纽约证券交易所', '穆迪/c_deserted': '纽约', '穆迪/c_7wtc': '穆迪总部，纽约', '穆迪/c_moody1903': '约翰·穆迪，1903 年', '穆迪/c_rrgroups': '美国铁路集团图，1904 年',
       '精密铸件/c_blades': '铸造的涡轮叶片', '精密铸件/c_pour': '熔模铸造', '精密铸件/c_adl_parked': '停飞的客机，2020 年', '精密铸件/c_hkg_parked': '停飞的客机，2020 年', '精密铸件/c_empty_ap': '疫情中的机场，2020 年', '台积电/c_tokyo': '东京', '台积电/c_fab_hsinchu': '台积电，新竹', '台积电/c_fab18': '台积电晶圆厂，台南', '台积电/c_fab18_fields': '台积电晶圆厂，台南', '台积电/c_fab21': '台积电亚利桑那工厂，2023 年', '台积电/c_cleanroom': '晶圆厂的无尘室', '台积电/c_wafer12': '晶圆', '台积电/c_taiwan_modis': '台湾卫星影像，NASA',
       '怡安/aon_19': '怡安大楼，芝加哥', '怡安/aon_skyline': '芝加哥', '怡安/lloyds_atrium': '伦敦劳合社', '怡安/lloyds_in': '伦敦劳合社', '怡安/lloyds_in3': '伦敦劳合社', '怡安/doj_hall': '', '怡安/n_andrew': '飓风安德鲁卫星影像，1992 年', '怡安/n_blackmarble': '夜间地球，NASA', '喜诗糖果/costco_int': 'Costco', '喜诗糖果/costco_int2': 'Costco', 'GEICO/costco': 'Costco', 'GEICO/costco_ext': 'Costco', '谷歌/ibm_chq': 'IBM 总部'}
VC = dict(voa_argonne='美国阿贡国家实验室，电池研究', voa_det14='底特律车展，2014 年', voa_phone='美国，2013 年', by_yuan='比亚迪元 PLUS', by_atto='比亚迪 ATTO 3，泰国', by_u8='比亚迪仰望 U8', andrew='飓风安德鲁过后，1992 年', kid21='卓别林《寻子遇仙记》，1921 年', mkt06='旧金山市场街，1906 年', parNO='新奥尔良的游行，1941 年', tx24='资料影像，1924 年', cokeAR='可口可乐装瓶厂，资料影像', choc='资料影像：美国一家巧克力工厂', bf_nyc='纽约', bf_nyc2='纽约', fl_tok='东京', metro='蒙特利尔地铁', pdx_take='')
SPEC = {'choc@722': '资料影像', 'choc@728': '资料影像'}
def cap(r):
    if r.startswith('i:'): return CAP.get(r[2:].replace('比亚迪/', ''), '')
    n = r.split('@')[0]
    if r in SPEC: return SPEC[r]
    if n in VC: return VC[n]
    y = str(META.get(n, {}).get('year') or '')[:4]
    if n[:3] in ('pd_', 'dl_') or n in OLDN: return f'资料影像，{y[:3]}0 年代' if y[:2] == '19' else '资料影像'
    return ''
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
def subtitles(cv, t):
    cv.tag = 'sub'
    for u, v, s in SUBS:
        if u <= t < v:
            a = cl(min((t - u) / .10, (v - t) / .08)); L = wrap_zh(s, 'sans_bold', SSZ, SW); y = HV(1562, 986) - (HV(0, 34) if len(L) > 1 else 0)
            for j, l in enumerate(L): cv.text(l, W / 2, y + j * SSZ * 1.32, SSZ, 'sans_bold', WHITE, a, stroke=3, shadow=.9)
            break

# ---------------------------------------------------------------- 章名、片名、片尾
CHN = ['最后一口烟', '漏水的船', '查理的图纸', '下一块钱', '永远的家', '四个条件', '抢不走的生意', '靠得住的人', '看得懂的边界', '单子上没写的事', '普通人带得走什么', '那个星期六']
CHS = ['烟头', '漏水的船', '图纸', '下一块钱', '永远的家', '四个条件', '抢不走', '靠得住', '看得懂', '没写的事', '带走什么', '尾声']
NUM = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '尾声']; NC = len(CHN)
def chapter(cv, t):
    cv.tag = 'chap'
    for j, s in enumerate(CHN):
        a = CH[f'ch{j + 1}'][0]; b = a + 2.05
        if a - .1 < t < b + .15:
            k = on(t, a, .6); q = env(t, a - .1, b + .15, .3, .3); cx, y = W / 2, HV(800, 500); z = fit(s, 'serif_black', HV(100, 118), HV(940, 1500)); w = tw(s, 'serif_black', z)
            cv.text(s, cx, y + 14 * (1 - k), z, 'serif_black', CREAM, q * k); cv.box(cx - w / 2 * k, y + z * .95, cx + w / 2 * k, y + z * .95 + 4, GOLD, q); cv.text(f'第{NUM[j]}章' if j < NC - 1 else '尾声', cx, y - z * 1.15, HV(42, 42), 'sans_med', GOLD2, q * k, tr=.3)
NX0, NX1, NY = HV((50, 1030, 196), (60, 1500, 44)); NG = HV(9, 12); NZ = HV(30, 26)
_cw = [tw(HV(f'{NUM[j]} {CHN[j]}' if j < NC - 1 else '尾声', CHN[j]), 'sans_bold', NZ) + 14 for j in range(NC)]
def nav(cv, t):
    """顶部章节栏（沿用早几期）：一章一段，读过的暗金、当前的亮金随时间填满并展开写出章名，没到的灰"""
    t0, t1 = CH['ch1'][0] + .3, CH['mont'][0] - .2
    if not t0 < t < t1: return
    a = env(t, t0, t1, .6, .6); cv.tag = 'nav'; cur = max(j for j in range(NC) if t >= CH[f'ch{j + 1}'][0]); u = eio((t - CH[f'ch{cur + 1}'][0]) / .7) if cur else 1
    def lay(c): o = (NX1 - NX0 - NG * (NC - 1) - max(_cw[c], HV(150, 150))) / (NC - 1); return np.array([max(_cw[c], HV(150, 150)) if j == c else o for j in range(NC)])
    ws = lay(cur) * u + (lay(cur - 1) if cur else 0) * (1 - u); x = NX0
    for j in range(NC):
        c0, c1 = CH[f'ch{j + 1}']; w = ws[j]; cv.box(x, NY - 2, x + w, NY + 3, (120, 120, 126), a * .55); f = cl((t - c0) / (c1 - c0))
        if f > 0: cv.box(x, NY - 2, x + w * f, NY + 3, GOLD2 if j == cur else (150, 124, 78), a)
        if j == cur: q = a * cl((u - .75) * 4); q and cv.text(HV(f'{NUM[j]} {CHN[j]}' if j < NC - 1 else '尾声', CHN[j]), x + w / 2, NY + HV(38, 32), NZ, 'sans_bold', CREAM, q)
        elif w < lay(cur)[j] + 6 or u > .6:
            s = HV(NUM[j] if j < NC - 1 else '终', CHS[j]); q = a * (cl((u - .6) / .4) if j == cur - 1 else 1); cv.text(s, x + w / 2, NY + HV(38, 32), fit(s, 'sans_med', HV(26, 22), w + NG - 4), 'sans_med', (188, 160, 108) if j < cur else (165, 165, 168), q * .95)
        x += w + NG
# ---------------------------------------------------------------- 原声：只有声音，画面放相关影像；波形取自这段原声本身
SOT = {'sot_pricing': ('巴菲特原声，2010 年，美国金融危机调查委员会访谈', [('“You’ve got the power to raise prices without losing business to a competitor, and you’ve got a very good business.', '能涨价，又不会把生意丢给对手，那就是很好的生意。'), ('And if you have to have a prayer session before raising the price by a tenth of a cent, then you’ve got a terrible business.', '要是只涨十分之一分钱，都得先开个祈祷会，那就是糟糕的生意。'), ('I’ve been in both and I know the difference.”', '两种我都做过，知道差别在哪。')]),
       'sot_mcoke': ('芒格原声，Kunhardt Film Foundation 访谈', [('“It just was eye-opening how important these brands were.', '这让我们大开眼界：原来品牌这么重要。'), ('I don’t think that Warren would have made all the money that Berkshire made in Coca-Cola if he hadn’t bought See’s.”', '我认为，要不是买了喜诗，沃伦不会在可口可乐上，为伯克希尔赚到那么多钱。')]),
       'sot_davy': ('巴菲特原声，Kunhardt Film Foundation 访谈', [('“… he spent four hours with me giving me an education that literally did change my life,', '他花了四个小时陪我，给我上了一课，那真的改变了我的一生。'), ('and you’re very, very fortunate in life when you run into people like that.”', '人这辈子能遇上这样的人，是非常、非常幸运的。')])}
_wv = {}
def wave_of(i):
    if i not in _wv:
        import soundfile as sf
        x, sr = sf.read(f'work/sot/{i[4:]}.wav'); x = x.mean(1) if x.ndim > 1 else x; h = sr // 60; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); _wv[i] = np.clip(e / np.percentile(e, 97), 0, 1) ** .8
    return _wv[i]
def sot(cv, t):
    for i, (lab, L) in SOT.items():
        g = SEG[i]; a0, a1 = g['start'] - .3, E(i) + .15
        if not a0 < t < a1: continue
        cv.tag = 'sot'; A = env(t, a0, a1, .4, .3); ez, zz, w = HV(42, 40), HV(52, 48), HV(936, 1560)
        cv.grad(0, HV(780, 420), W, HV(1470, 1000), 0, HV(.96, .95)); cv.dim(.95 * (1 if HZ else 0), 1000, H)
        x = HV(72, 180); ph = g['ph']; y0 = HV(1125, 756); e = wave_of(i); c = (t - g['start']) * 60; n = HV(78, 130); st = w / n; yw = y0 - HV(110, 96)
        for j in range(n):
            q = int(c - (n - 1 - j) * 1.6); v = e[q] if 0 <= q < len(e) else 0; hh = 3 + HV(46, 40) * v; cv.box(x + j * st, yw - hh, x + j * st + st * .5, yw + hh, GOLD, A * (.25 + .7 * j / n), 2)
        cv.box(x, y0 - 22, x + 6, y0 + 22, GOLD, A); cv.text(lab, x + 24, y0, HV(38, 34), 'sans_bold', GOLD2, A, 'l')
        for (p0, p1), (en, zh) in zip(ph, L):
            u, v = g['start'] + p0 - (.25 if p0 == 0 else 0), g['start'] + p1 + (.1 if p1 >= g['dur'] - .1 else 0)
            if not u <= t < v: continue
            a = A * cl(min((t - u) / .18, (v - t) / .12)); y = y0 + HV(74, 64)
            for s in wrap_en(en, 'corm_med', ez, w): cv.text(s, x, y, ez, 'corm_med', WHITE, a, 'l'); y += ez * 1.22
            y += HV(30, 20)
            for s in wrap_zh(zh, 'sans_bold', zz, w): cv.text(s, x, y, zz, 'sans_bold', WHITE, a, 'l', stroke=2); y += zz * 1.36
def title(cv, t):
    a, b = CH['title']
    if not a - .1 < t < b + .1: return
    cv.tag = 'title'; q = env(t, a - .05, b + .1, .15, .3); cv.dim(.42 * q); cx, y = W / 2, HV(720, 460); k = on(t, a, .5); z = HV(134, 210)
    cv.text('八分之一美元', cx, y, z, 'serif_black', GOLD2, q * k, k=1.10 - .10 * k, tr=.03); w = HV(420, 560) * on(t, a + .25, .6); cv.box(cx - w, y + z * .74, cx + w, y + z * .72 + 4, GOLD, q); cv.text('巴菲特、芒格与伯克希尔', cx, y + z * .72 + HV(90, 84), HV(72, 72), 'serif_semi', CREAM, q * on(t, a + .35, .5))
_logo = None
def ending(cv, t):
    global _logo
    a = CH['end'][0] + .7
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
FOLLOWS = [E(k) + .55 for k in ('c3g', 'c5c', 'c8d', 'c11d')]; _lg = None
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
    if o['name'] in ('文件', '引语', '生卒年'): o['t1'] = min([o['t1']] + [b for a, b, r, _ in SH if (o['name'] in ('引语', '生卒年') or r.startswith('i:doc_')) and a - .2 < o['t0'] < b]); o['fo'] = .2
SCR = {'low': (.86, .0), 'mid': (.92, .22), 'full': (.80, .44), 'left': (.97, .22), 'doc': (0, 0), 'dates': (.86, .0)}
def compose(cv, t):
    end = t >= CH['end'][0] + .1
    act = [(o, env(t, o['t0'], o['t1'], o['fi'], o['fo'])) for o in OVS if o['t0'] < t < o['t1']]
    # 常驻压暗：竖版画面底边化入黑色字幕区；横版字幕带
    if HZ: cv.grad(0, 760, W, 1080, 0, .80); cv.grad(0, 0, W, 230, .74, 0)
    else: cv.grad(0, 1130, W, 1471, 0, 1.0); cv.grad(0, 0, W, 330, .80, 0)
    na = env(t, CH['ch1'][0] + .3, CH['mont'][0] - .2, .6, .6)                   # 章节栏的底
    if na: cv.grad(0, 0, W, HV(250, 104), .9 * na, .72 * na); cv.grad(0, HV(250, 104), W, HV(330, 160), .72 * na, 0)
    low_, dim_ = 0, 0
    for o, a in act: l, d = SCR[o['scr']]; low_, dim_ = max(low_, l * a), max(dim_, d * a)
    if dim_: cv.dim(dim_, 0, PIC_H)
    if low_:
        if HZ and act[0][0]['scr'] == 'dates': cv.grad(0, 600, W, 860, 0, low_ * .8); cv.dim(low_ * .8, 860, H)      # 双人合照：只压底部，左右一样亮
        elif HZ: cv.grad(0, 0, 1500, H, low_, 0, vert=False); cv.grad(0, 430, W, 1080, 0, low_ * .55)
        else: cv.grad(0, 760 if act[0][0]['scr'] == 'left' else 620, W, 1030 if act[0][0]['scr'] == 'left' else 1290, 0, low_ * .92); _k = low_ * .92; cv.dim(_k * _k * (3 - 2 * _k), 1030 if act[0][0]['scr'] == 'left' else 1290, PIC_H)
    if end: cv.dim(eio((t - CH['end'][0] - .1) / .7))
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
    try: HUD.draw(q, t, 1 - cl((t - CH['end'][0] - .1) / .5))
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
