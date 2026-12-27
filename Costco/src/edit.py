"""镜头表：逐句“这句说什么 → 画面放什么”。每个镜头 = (素材引用, 从哪个词切入[, 选项])；None = 句子起点。
镜头一个接一个，中间不留空（下一个镜头起点 = 上一个镜头终点）；画面上的字与图另见 scenes.py。
选项：x=(竖版焦点 0..1, 横版焦点)  y=(…)  z=放大  bw=1 转黑白  sp=速度（≥0.62）  d=压暗  bl=虚化
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
WORK = os.environ.get('WORK', 'work')
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
SEG = {s['id']: s for s in TL['segs']}; CH = TL['chapters']; TOTAL = TL['total']
SAY = {l[0]: (l[3] or l[2]) for l in LINES}


def S(i): return SEG[i]['start']
def E_(i): return SEG[i]['start'] + SEG[i]['dur']


def WT(i, w, end=False):
    """词 w 开口（end=True：说完）的时刻"""
    k = SAY[i].find(w)
    if k < 0: raise KeyError((i, w))
    if end: k += len(w)
    if k >= len(SAY[i]): return E_(i)
    for idx, tt in SEG[i]['ct']:
        if idx >= k: return S(i) + tt
    return E_(i)


HZ = os.environ.get('ORIENT') == 'h'
END = {}                                             # 自有老片的出点：叠化、甩镜检测不出来，逐条写死
def _src(n):
    def f(t, w=None, e=None, **o):
        r = f'{n}@{t}!'
        if e: END[r] = max(e, END.get(r, 0))
        return (r, w, o)
    return f
A, WB, FM, SD, SP, S6, DJ = (_src(n) for n in ('abc', 'wh91', 'fm82', 'sol82', 'sol82p', 'sol66p', 'dj'))
#   abc  ABC《20/20》2005 年：Costco 卖场、总部，辛内格尔     wh91  WBZ 1991 年：波士顿一带的仓储会员店，124–150、160–173 秒是 Costco
#   fm82 / sol82  CBS 8 1982 年：FedMart、Price Club         sol82p  同一条，取索尔·普莱斯的人像景别      sol66p  CBS 8 1966 年：普莱斯      dj  每日期刊 2022 年股东会：芒格
def BK(n, w=None, **o): return (f'r:伯克希尔/work_clips/{n}.mp4@0', w, o)
def BY(n, w=None, **o): return (f'r:比亚迪/work_clips/{n}.mp4@0', w, o)
def AO(n, w=None, **o): return (f'r:怡安/work_clips/{n}.mp4@0', w, o)
def GE(n, w=None, **o): return (f'r:GEICO/work_clips/{n}.mp4@0', w, o)
def NF(n, w=None, **o): return (f'r:内布拉斯加家具城/work_clips/{n}.mp4@0', w, o)
def C(n, w=None, **o): return (n, w, o)
def P(n, w=None, **o): return ('i:' + n, w, o)
def PB(n, w=None, **o):
    """巴菲特、芒格本人的照片：让到右侧，左边留给字"""
    return ('i:' + {'10': '怡安/buffett10_h', '15': 'GEICO/buffett15_h', '05': 'GEICO/buffettku_h', 'm': 'GEICO/munger_h'}[n], w, dict(dict(zz=(1.0, 1.04), z=1.0), **o))
def PC(n, w=None, **o): return (f'i:pc_{n}', w, dict(dict(zz=(1.0, 1.03)), **o))        # Price Club 牌子、会员卡
AGM = '喜诗糖果/brk_meeting_2025'
V = [
 ('@0', [P(AGM, None, zz=(1.0, 1.1))]),
 ('h1', [PB('10', '巴菲特讲'), A(246.65, '飞机被', 248.15), BK('bf_storm_4', '劫匪答应')]),
 ('h2', [PB('m'), A(179.8, '讲 Costco', 182.6), PB('15', '劫匪又问')]),
 ('h3', [DJ(0.3, None, 7.5)]),
 ('h4', [P('喜诗糖果/sees_hq', zz=(1.05, 1.15)), A(179.8, 'Costco 走的', 182.6), A(193.8, '它刻意', 197.4), WB(124.5, '二零二六', 129.5)]),
 ('h5', [P('costco_int2', zz=(1.0, 1.08)), WB(224.4, '少赚', 228), DJ(49.2, '一家芒格', 54), A(442.0, '又为什么', 445.3)]),
 ('@title', [A(488.7, None, 490.9)]),
 ('@ch1', [P('costco_int', d=.35)]),
 ('c1a', [A(11.35, None, 13.6), A(488.7, '一根热狗', 490.9), A(491.0, '一块五', 493.3), WB(124.5, '从一九八五', 129.5, d=.35)]),
 ('c1b', [BK('thrift1_518', d=.66)]),
 ('c1c', [P('costco_ext', zz=(1.0, 1.08)), A(119.0, '他曾去找', 126), P('costco_int2', '你要是敢', d=.2, zz=(1.08, 1.0))]),
 ('c1d', [A(265.0, None, 270.9), AO('m42333_1', '自己建厂')]),
 ('c1e', [A(220.95, None, 223.2), BK('thrift2_598', '为了守住'), NF('midw1_712', '内布拉斯加'), NF('fork_474', '孵化场'), GE('m18249_1', '投资超过')]),
 ('c1f', [A(223.6, None, 226.9), A(220.95, '热狗和烤鸡', 223.2), A(491.0, '它们更像', 493.3), A(189.0, '顾客记得', 193.4)]),
 ('c1g', [A(259.4, None, 264.6), A(127.0, '这个习惯', 133.5)]),
 ('@ch2', [NF('shopf_66', None, d=.46)]),
 ('c2a', [SD(7.8, None, 12.3), S6(116, '一九五四'), FM(0.3, '叫 FedMart', 7.8), FM(8.2, '起初只对', 12.4)]),
 ('c2b', [SD(12.6, None, 14.2), NF('fork_440', '从卸'), A(72.2, '他叫', 74.4), S6(262, '在普莱斯')]),
 ('c2c', [SD(0.2, None, 5.5), SP(63.8, '普莱斯被挤', 71)]),
 ('c2d', [PC('sign'), SD(24.6, '不装修', 26.8), PC('card', '只对交')]),
 ('c2e', [SD(73.8, None, 76.1), SD(85.9, '当地电视台', 88.5), PC('sign', '就在马路'), SD(18.5, '生意正旺', 20.7)]),
 ('c2f', [A(21.0, None, 30.8), WB(124.5, '开出了第一家', 129.5, hz=1.25), PC('sign', '就是照着')]),
 ('c2g', [P('伯克希尔/l_walton', zz=(1.0, 1.08)), A(176.6, '也开出', 179.6), BY('mj_books_6', '他在自传'), P('伯克希尔/l_walton', '那里都多', d=.35, zz=(1.08, 1.12))]),
 ('c2h', [A(179.8, None, 182.6), PC('card', 'Price Club 合并'), SP(96.5, '徒弟和', 104)]),
 ('c2i', [PC('card'), A(211.3, '整箱', 213.5), A(367.0, '最难学', 373.2), WB(224.4, '省下来', 228)]),
 ('@ch3', [NF('fork_508', None, d=.46)]),
 ('c3a', [NF('shopf_190'), BK('thrift1_536', '大约有三万'), P('costco_int', '一家 Costco', zz=(1.0, 1.1))]),
 ('c3b', [NF('fork_460'), A(272.8, '同一款', 275.1), WB(18.3, '进价就压', 20.0), A(287.9, '运输', 290.2)]),
 ('c3c', [DJ(56.0, None, 60.2)]),
 ('@sot_titan', [AO('m242_1', None), C('sot_titan', '+4.62'), A(213.9, '+7.95', 216.9), A(193.8, '+9.6', 197.4)]),
 ('c3d', [GE('m18247_1'), AO('m41192_1', '据多家媒体'), A(214.0, '名牌商品', 217.0), P('costco_int', '自有品牌', zz=(1.0, 1.08))]),
 ('c3e', [P('costco_int2', d=.25, zz=(1.0, 1.08)), P('costco_int', '二零二六', d=.2, zz=(1.08, 1.0))]),
 ('c3f', [PB('m'), BK('tx48_420', '伯克希尔早年'), BK('tx24_326', '有人来'), BK('tx48_820', '效率'), PB('05', '巴菲特却'), BK('tx48_1484', '在一门'), BK('tx48_1436', '最后都归')]),
 ('c3g', [BK('tx48_828'), A(182.95, 'Costco 是自己', 187.3), A(332.5, '售价马上', 335)]),
 ('c3h', [AO('m21586_1'), AO('m21586_6', '给这种做法'), A(346.4, '规模越大', 355.5, d=.25)]),
 ('c3i', [A(338.2, None, 344), A(360.6, '二零零五', 366.7)]),
 ('@sot_sinegal', [C('sot_sinegal', None), A(468.9, '+3.75', 474.1), C('sot_sinegal', '+5.83')]),
 ('@ch4', [AO('m18263_1', None, d=.3)]),
 ('c4a', [A(143.0, None, 144.8), PC('card', '是不是全靠'), BK('mj_note_2', '用它')]),
 ('c4b', [P('costco_int', d=.35, zz=(1.0, 1.1), hy=.3)]),
 ('c4c', [WB(141.9, None, 145.6, d=.3), A(264.95, '营业利润', 270.9, d=.3)]),
 ('c4d', [P('costco_ext', d=.35, zz=(1.05, 1.15))]),
 ('c4e', [A(11.35, None, 13.6), A(189.0, '二零二六', 193.4, d=.1), WB(170.1, '美国和加拿大', 172.8, d=.2), AO('m21617_1', '全球是', d=.1)]),
 ('c4f', [PC('card', d=.1), WB(42.4, '十个会员', 45.2, d=.25), WB(170.1, '大多数人', 172.8)]),
 ('c4g', [BK('mj_note_11'), A(193.8, 'Costco 的存货', 197.4), NF('fork_452', '欠供应商'), A(150.6, '很多货', 152.1), WB(219.6, '就已经', 222.5, d=.35)]),
 ('c4h', [P('costco_ext', zz=(1.0, 1.06)), AO('m42333_1', '的土地'), A(293.7, '和物流', 294.9), A(284.8, '都是实打实', 287.0)]),
 ('@ch5', [P('costco_int2', d=.35)]),
 ('c5a', [WB(23.2, None, 25.2), A(217.9, '顾客却', 220.7), P('costco_int2', '的调查', d=.2, zz=(1.0, 1.1))]),
 ('c5b', [WB(224.4, None, 228), BK('money47_458', '可你得'), NF('once_357', '家里有'), BY('dl_tg_735', '人口多'), NF('colr_1118', '这些条件')]),
 ('c5c', [A(217.9, None, 220.7), A(273.2, '又让', 275.1), A(223.6, '价格更低', 226.9), AO('m242_1', '靠的不是')]),
 ('c5d', [SP(33.5, None, 36.2), A(179.8, 'Costco 和山姆', 182.6), A(176.6, '会员店的', 179.6), GE('m40711_1', '先看美国'), P('costco_ext', '两家的门店', d=.3, zz=(1.0, 1.08)), P('costco_int', '可 Costco', d=.3, zz=(1.0, 1.1))]),
 ('c5e', [A(176.6, None, 179.6, hz=1.2), NF('shopf_190', '顾客更偏', d=.2), NF('dollar_84', '山姆顾客', d=.2), P('costco_int', 'Costco 是百分', d=.25), A(189.0, '在美国', 193.4, hz=1.12)]),
 ('c5f', [P('怡安/n_shenzhen2', hx=.0, hz=1.95, zz=(1.0, 1.06)), BY('nw_ebike_285', '山姆一九'), BY('nw_cr10_66', '比 Costco'), BY('tl_gz_24', '如今已'), P('costco_ext', 'Costco 二零一九', d=.15, zz=(1.1, 1.18))]),
 ('c5g', [BY('nw_ebike_335'), BY('nw_ebike_290', '大城市'), AO('m1711_1', '在小红书'), AO('m144_1', '早在'), GE('m4915_1', '以“山姆”'), BY('nw_ebike_248', '这份名气'), BY('nw_test_506', '替山姆')]),
 ('c5h', [AO('m4236_1'), PC('card', '名气能'), AO('m28901_1', '第二年'), A(213.9, '这里的东西', 216.9), AO('m242_1', '这里的价格'), AO('m314_0.5', '冲着面子')]),
 ('c5i', [AO('m4236_3'), AO('m1711_1', '二零二五'), BK('choc_1160', '又上了'), BK('choc_1379', '卫龙'), GE('m4915_1', '不少会员'), AO('m269_1', '买这些'), AO('m242_1', '争议商品')]),
 ('c5j', [BY('nw_test_228'), BY('tl_gz_24', '新开了'), AO('m5246_1', '店开得'), AO('m4809_1', '二零二六'), AO('m4809_8', '约谈了')]),
 ('c5k', [BY('tl_city_1'), AO('m314_4', '到二零二五'), AO('m4236_3', '会员店的样子'), BY('nw_test_250', '奥乐齐'), P('costco_int2', '九成', hz=1.5, d=.1), ('r:比亚迪/work/src_dl/nw_ebike.webm@259.8', '到二零二六', dict(z=1.12)), AO('m5253_1', '山姆的爆品')]),
 ('c5l', [A(0.15, None, 2.25), A(74.6, '它在美国', 79.0), A(143.0, '留住会员', 144.8), WB(192.0, '是一件件', 200), A(179.8, '名气是', 182.6, d=.15), A(213.9, '才是留存', 216.9, d=.1)]),
 ('@ch6', [BK('bf_dock_14', None, d=.2)]),
 ('c6a', [DJ(6.5, None, 10.8), PB('10', '本来想'), PB('m', '推荐了')]),
 ('c6b', [PB('15'), BK('mj_note_8', '他写道'), NF('shopf_320', '他见过'), AO('m5246_1', '然后一头'), NF('shopf_840', '常常')]),
 ('c6c', [NF('shopf_803'), P('内布拉斯加家具城/loc_brandeis', '一家百货', zz=(1.05, 1.0)), BK('thrift2_317.5', '三年后'), P('内布拉斯加家具城/loc_brandeis', '只拿回', d=.3, zz=(1.0, 1.05))]),
 ('c6d', [DJ(133.4, None, 138)]),
 ('@sot_culture', [C('sot_culture', None), GE('m40711_1', '+7.0'), C('sot_culture', '+11.0')]),
 ('c6e', [P('内布拉斯加家具城/c_kiewit', zz=(1.0, 1.08), hy=.32), A(451.2, '二零二零', 455.2), A(446.0, '全部卖', 448.2), PB('m', '芒格自己')]),
 ('c6f', [PB('m', bw=1), P('costco_int', 'Costco 在', zz=(1.0, 1.05), d=.25)]),
 ('c6g', [P(AGM, zz=(1.0, 1.06)), P('伯克希尔/pair_h', '巴菲特身边', zz=(1.0, 1.04)), PB('15', '他说，这么多年'), BY('by_yuan_20', '一次是比亚迪'), A(18.9, '一次是 Costco', 20.65), PB('05', '他说，他本该')]),
 ('@ch7', [A(442.0, None, 445.3, d=.3)]),
 ('c7a', [DJ(0.3, None, 10.8), A(446.0, 'Costco 的估值', 448.2), A(449.2, '新投资者', 455)]),
 ('@sot_price', [C('sot_price', '+0.64'), P('costco_ext', '+4.55', zz=(1.0, 1.06)), A(264.95, '+7.6', 270.9), A(193.8, '+11.2', 197.4), AO('m4168_1', '+14.6'), AO('m4168_4.5', '+17.4'), BK('thrift2_248', '+20.6'), BK('bf_sunr_16', '+25.6'), P('costco_int', '+30.5', zz=(1.0, 1.06)), C('sot_price', '+35.15'), A(478.5, '+46.85', 485.2)]),
 ('c7d', [P('costco_ext', zz=(1.0, 1.06)), BK('bf_corp_12', '二零二六') ]),
 ('c7e', [A(193.8, None, 197.4, d=.2), A(283.2, '大采购', 284.6, d=.2), PC('card', '高续费', d=.1), AO('m4010_1', '新开的仓库', d=.15), A(442.0, '今天的价格', 445.3, d=.2)]),
 ('c7f', [PB('05'), P('GEICO/coke', '一种是强大', zz=(1.0, 1.08)), P('costco_int', '一种是成本', zz=(1.0, 1.08)), PB('05', 1.0, d=.1)]),
 ('c7g', [BK('choc_1350'), A(490.9, '一根四十年', 493.3), P('喜诗糖果/sees_hq', '路是相反', zz=(1.1, 1.18)), A(189.0, '顾客愿意', 193.4)]),
 ('p1', [P('GEICO/amex1958', zz=(1.0, 1.1)), WB(219.6, '它曾是', 222.5), P('costco_ext', '两家合作', zz=(1.0, 1.06)), GE('m18247_1', '分了手')]),
 ('p2', [PB('15'), BK('bank47_428', '大多数银行', d=.35)]),
 ('@sot_amex', [C('sot_amex', None), BK('money47_374', '+8.5'), C('sot_amex', '+10.82')]),
 ('@end', [P(AGM, zz=(1.0, 1.04))]),
]
#   尾声蒙太奇：“顾客愿意一次又一次地回来”说完，七秒全奏，按半小节（1.51 秒）剪：师傅 → 徒弟 → 把它讲了一辈子的人 → 这家店
MONT = [SP(45.5, None, 49), PC('sign'), A(475.2, None, 485.2), DJ(136.0, None, 140), A(18.95, None, 20.65)]


def problems():
    n = 0; bad = []
    for i, L in V:
        for x in L:
            n += 1
            if isinstance(x[1], str) and not i.startswith('@'):
                if x[1][0] == '+': continue
                try: WT(i, x[1])
                except KeyError as e: bad.append(e.args[0])
    return n, bad


def cut_list():
    """→ [(t0, t1, ref, opts)]，全片镜头首尾相接"""
    starts = []
    for i, L in V:
        if i == '@0': a, b = 0.0, S('h1') + 2
        elif i.startswith('@sot'): s = SEG[i[1:]]; a, b = s['start'] - s.get('lead', 0) - 0.35, s['start'] + s['dur']
        elif i.startswith('@'): a, b = CH[i[1:]][0], CH[i[1:]][1]
        else: a, b = S(i) - 0.16, E_(i)
        for x in L:
            o = dict(x[2]) if len(x) > 2 else {}
            t = a if x[1] is None else a + (b - a) * x[1] if isinstance(x[1], float) else SEG[i[1:]]['start'] + float(x[1]) if x[1][0] == '+' else WT(i, x[1]) - 0.10
            if i == '@end': t = a + 1.0
            o['id'] = i; starts.append((t, x[0], o))
    for j, x in enumerate(MONT): starts.append((E_('c7g') + .02 + j * 1.513, x[0], dict(x[2], id='c7g')))
    starts.sort(key=lambda z: z[0])
    for k in range(1, len(starts)):                             # 原声一说完就切走，不停在说话人脸上，也不掉黑
        i = starts[k - 1][2]['id']
        if i.startswith('@sot'): q = SEG[i[1:]]; starts[k] = (min(starts[k][0], q['start'] + q['dur'] + .22), *starts[k][1:])
    return [(t, starts[k + 1][0] if k + 1 < len(starts) else TOTAL, r, o) for k, (t, r, o) in enumerate(starts)]


def all_refs():
    out = []
    for i, L in V + [('mont', MONT)]:
        for x in L:
            if not x[0].startswith('i:') and x[0] not in out: out.append(x[0])
    return out


def need():
    """每条素材需要的时长（含叠化余量）"""
    n = {}
    for a, b, r, o in cut_list(): n[r] = max(n.get(r, 0), (b - a) * o.get('sp', 1) + 0.6)
    return n


if __name__ == '__main__':
    print(problems()); print(len(all_refs()), 'refs')
    import collections
    for r, k in collections.Counter(x[2] for x in cut_list()).items():
        if k > 1: print(k, r)
    for a, b, r, o in cut_list():
        if b - a < .9 or b - a > 6: print(f'{o["id"]} {r} {b - a:.1f}s')
