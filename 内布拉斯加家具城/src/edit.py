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
def BK(n, w=None, **o): return (f'r:伯克希尔/work_clips/{n}.mp4@0', w, o)
def BY(n, w=None, **o): return (f'r:比亚迪/work_clips/{n}.mp4@0', w, o)
def AO(n, w=None, **o): return (f'r:怡安/work_clips/{n}.mp4@0', w, o)
def GE(n, w=None, **o): return (f'r:GEICO/work_clips/{n}.mp4@0', w, o)
def C(n, w=None, **o): return (n, w, o)
def P(n, w=None, **o): return ('i:' + n, w, o)
def PB(n, w=None, **o):
    """巴菲特、芒格本人的照片：横版让到右侧，竖版下移，头顶避开章节栏"""
    h, v = {'10': ('怡安/buffett10_h', '伯克希尔/buffett10n_v'), '15': ('GEICO/buffett15_h', '伯克希尔/buffett15n_v'), '05': ('GEICO/buffettku_h', '怡安/buffettkun_v'), 'm': ('GEICO/munger_h', '伯克希尔/mungern_v')}[n]
    return ('i:' + (h if HZ else v), w, dict(dict(zz=(1.0, 1.04), z=1.0), **o))
def DOC(n, w=None, **o):
    """文件原页：放在留空底图里（横版在右、竖版在上），字不压在原文上"""
    return (f'i:{n}_' + ('h' if HZ else 'v'), w, dict(dict(zz=(1.0, 1.0), z=1.0, dip=1), **o))
V = [
 ('@0', [C('carp@258', None)]),
 ('h1', [PB('10', '巴菲特五十三'), C('colr@755', '去见一位'), DOC('nfm_prop', '他带去的')]),
 ('h2', [BK('bank47_408', '现金'), P('c_nfm_kc', '买下这家店', zz=(1.05, 1.15))]),
 ('h3', [GE('lifeins_310'), C('dollar@112', '没有盘点'), BK('lifeins_453', '也没有查')]),
 ('h4', [P('loc_ru1', None, zz=(1.12, 1.22)), P('loc_ru2', '没上过', zz=(1.12, 1.2)), DOC('nfm_sign', '她一个字')]),
 ('h5', [BK('bf_storm_8'), C('aml@187', '辞职出走', vx=.85), C('shopf@134', '在隔壁', vx=.95), C('shopf@792', '跟自己', d=.2)]),
 ('h6', [PB('15')]),
 ('h7', [PB('05'), BK('mj_note_2', '讲过买公司')]),
 ('@sot_good', [BK('sot_good_' + ('h' if HZ else 'v'), None)]),
 ('h8', [C('shopf@226'), BK('money47_428', '好价钱'), C('carp@255', '对的人'), P('c_nfm_kc', '内布拉斯加', zz=(1.15, 1.25)), BK('bf_storm_4', '可后来的'), P('loc_ru3', '故事', zz=(1.12, 1.2))]),
 ('@title', [C('aml@89')]),
 ('@ch1', [C('immi@30', None, d=.4)]),
 ('c1a', [DOC('nfm_sign'), P('loc_ru1', '二十三岁', zz=(1.3, 1.4), y=.75), C('immi@248', '说服'), C('immi@604', '去了美国')]),
 ('c1b', [P('loc_ru2', None, zz=(1.25, 1.35), y=.7), C('immi@440', '也不会'), C('cons@408', '英语，是'), BY('mj_note_2', '把白天')]),
 ('c1c', [C('dollar@32', None, bw=1), BK('money47_346', '攒下'), P('loc_loans', '一九三七', zz=(1.25, 1.4), x=.2, y=.12), P('loc_sa_furn', '开了一家', zz=(1.1, 1.2)), P('loc_omaha_signs', '取名', zz=(1.12, 1.2))]),
 ('c1d', [P('loc_omaha_e', None, zz=(1.15, 1.25)), C('dollar@60', '没有独家'), P('loc_brandeis', '对手都是', zz=(1.12, 1.2)), C('subu@792', '她只有一招')]),
 ('c1e', [BK('bank47_494.2'), C('once@191', '她把自己家'), C('once@427', '电器'), BK('bank47_428', '按约定')]),
 ('c1f', [P('loc_omaha_d', None, zz=(1.15, 1.25)), BK('tele46_94', '逼着'), C('midw1@259', '她就想方'), BK('money47_428', '照样')]),
 ('c1g', [C('midw1@708'), C('dollar@72', '理由是'), BK('mj_books_14', '违反了')]),
 ('c1h', [C('midw1@712'), C('carp@342.5', '有一场'), C('carp@262', '一千四')]),
 ('c1i', [C('dday@14'), C('dday@88', '她唯一的'), C('dday@324', '诺曼底'), C('dday@150', '他在奥马哈'), C('bulg@466', '后来在'), C('bulg@352', '战役中'), C('bulg@425', '得了紫心'), C('beef@562', '一九四五'), C('cons@760', '回到店里')]),
 ('c1j', [DOC('nfm_bs'), DOC('nfm_cash', '现金'), BK('bank47_496.3', '一共只有'), BK('mj_note_8', '巴菲特特意')]),
 ('c1k', [PB('05'), C('carp@343', '那就是路易'), BK('bf_night_4', '母子俩'), C('cons@768', '连周末')]),
 ('c1l', [C('colr@670', None, d=.42, bl=1)]),
 ('c1m', [P('c_west_omaha', None, zz=(1.05, 1.15)), BK('mj_books_4', '一九七二'), C('aml@290', '他指着'), PB('15', '他说，它是', d=.45)]),
 ('c1n', [C('aml@325')]),
 ('@ch2', [C('shopf@66', None, d=.4)]),
 ('c2a', [C('shopf@75'), BK('money47_554', '一年卖出'), AO('omaha_fly_126', '全靠'), C('colr@1030', '二十万'), C('aml@298', '它卖的家具'), C('carp@306', '地毯'), C('aml@340', '电器'), P('c_omaha_harrah', '比奥马哈', zz=(1.05, 1.13))]),
 ('c2b', [C('cons@44'), C('dollar@135', '一处地方', d=.3), C('fork@189', '费用最低', d=.3), C('fork@280', '量大', d=.3), BK('money47_428', '毛利和', d=.3), C('colr@1101', '家里人', d=.3)]),
 ('c2c', [BK('thrift1_752'), C('shopf@190', '薄利多销'), C('shopf@214', '把省下'), BK('mj_note_11.5', '巴菲特写过'), BK('thrift2_626', '它每年'), C('colr@862', '自己的资本')]),
 ('c2d', [C('dollar@84', None, d=.45), C('fork@452', '房租', d=.45), C('shopf@838', '成本更低', d=.45)]),
 ('c2e', [BK('mj_books_8'), C('shopf@240', '规模经济'), BK('money47_540.3', '不是短期'), C('fork@440', '而是把'), C('dollar@130', '长期让给'), P('c_costco_ext', '他举的', zz=(1.03, 1.10)), C('fork@350', '和亚马逊')]),
 ('c2u', [P('c_costco_int', None, zz=(1.03, 1.12)), P('c_costco_int2', '一份热狗', zz=(1.04, 1.12)), C('m21621@1', '二零二六'), P('c_costco_int2', '商品毛利', zz=(1.3, 1.4), y=.6), P('c_costco_int', '可扣掉', zz=(1.25, 1.35), y=.7)]),
 ('c2v', [C('m21623@1'), P('c_omaha_harrah', '家具城把', zz=(1.12, 1.2)), C('shopf@304', '一家店的量')]),
 ('c2f', [C('midw1@329'), P('loc_desmoines', '一九九零', zz=(1.08, 1.16)), C('cons@154', '一项消费者'), C('cons@273', '另外十九'), C('midw1@567', '远在')]),
 ('c2g', [BK('boat_0.2', None, d=.45)]),
 ('c2h', [C('dollar@86'), C('subu@811', '谁都可以'), C('fork@290', '低成本才是'), C('m4236@3', '低成本要'), C('m4236@1', '第二，对手')]),
 ('c2i', [BK('money47_364'), BK('mj_books_11.5', '巴菲特在'), C('colr@985', '和全美最大'), C('fork@474', '他先说明'), GE('lifeins_156', '自己在年报'), BK('thrift1_746', '它的价钱')]),
 ('c2j', [C('aml@314', None, d=.45)]),
 ('c2k', [C('dollar@154', None, d=.35), C('shopf@950', '广告', d=.35), C('fork@188', '只花', d=.4)]),
 ('c2l', [BK('mj_note_11', None, d=.35), C('colr@1015', '毛利率就只剩', d=.45), BK('thrift2_634', '每卖一百', d=.35)]),
 ('c2m', [C('m4236@3'), C('fork@282', '到了一九九零', d=.45)]),
 ('c2n', [C('fork@476'), C('shopf@55', '第一是'), C('colr@1002', '这一家店'), C('subu@594', '新对手'), C('fork@390', '进货就贵'), BK('thrift2_642', '只能赔钱')]),
 ('c2o', [C('carp@136'), C('once@826', '不是一套'), C('colr@1052', '一家人天天'), BK('bank47_390', '精打细算'), GE('m18302_1', '这股劲头')]),
 ('c2p', [BK('thrift2_315'), BK('thrift2_308.5', '对靠四成', o0=3.3), C('m5246@1', '跟着降价')]),
 ('c2q', [C('m4809@1'), BK('thrift2_310.4', '迪拉德'), C('m49806@1', '它在很多'), P('loc_brandeis', '到了这儿', zz=(1.3, 1.4)), C('colr@1030', '它的董事长', d=.55, bl=1)]),
 ('c2r', [C('midw2@455'), C('midw1@259', '甘脆', o0=0.0)]),
 ('c2s', [C('m4236@3'), C('fork@294', '而是对手'), C('allen@25', '它撑得起'), C('shopf@322', '低价换来'), C('fork@460', '又让成本')]),
 ('c2t', [PB('10'), C('m4010@1', '假如有'), PB('15', '愿不愿意'), BK('bf_fog_5', '对B太太', d=.4)]),
 ('@ch3', [BK('bf_epic_8', None, d=.2)]),
 ('c3a', [P('c_west_omaha', None, zz=(1.2, 1.3)), C('colr@1125.4!', '为了家族'), PB('05', '巴菲特说'), BK('tele46_526.3', '交易很快')]),
 ('c3b', [DOC('nfm_prop'), BK('bank47_432', '现金买下', d=.4), C('colr@200', '剩下一成', d=.4), C('colr@1104', '店，还由', d=.4)]),
 ('c3c', [C('m914@4'), BK('mj_books_14', '也没有律师'), DOC('nfm_sign', '太太和路易')]),
 ('c3d', [GE('lifeins_300'), DOC('nfm_sign', '巴菲特也没'), C('m241@1', '他后来写道', d=.55, bl=1)]),
 ('c3e', [GE('m18296_1'), C('shopf@46', '买下后的'), BK('thrift2_630', '税前赚了')]),
 ('c3f', [BK('bank47_428', None, d=.4), GE('m18249_1', '只是这一年', d=.4)]),
 ('c3g', [GE('m18296_4', None, d=.4)]),
 ('c3h', [C('colr@760'), PB('m', '巴菲特说'), C('m21586@1', '是芒格', d=.55, bl=1)]),
 ('c3x', [PB('10'), P('c_sees_hq', '一九七二', zz=(1.03, 1.1)), BK('choc_1311', '卖家要'), PB('m', '芒格说值'), PB('15', '巴菲特却'), BK('choc_1203', '幸亏卖家'), BK('choc_1330', '他后来承认')]),
 ('c3i', [P('c_nfm_kc', None, zz=(1.05, 1.13)), BK('mj_note_2', '巴菲特在'), C('carp@134', '九十一岁'), BY('bf_sunr_6', '照样每周'), C('shopf@124', '干到关门'), C('carp@342', '她一天做'), BY('bf_corp_15', '比大多数'), C('colr@1050', '而且做得')]),
 ('@ch4', [BK('bf_storm_22', None, d=.36)]),
 ('c4a', [BY('bf_storm_5'), C('carp@350', '太太为了'), BK('office50_198', '和家人'), C('aml@185', '辞职走了')]),
 ('c4b', [PB('05'), C('aml@302', '店里其他', d=.4), C('allen@24', '地毯却', d=.4)]),
 ('c4c', [C('carp@264'), C('carp@133', '那年第四', d=.5), C('carp@350', '是第二名')]),
 ('c4d', [BK('thrift1_84'), C('aml2@354', '她在家具城'), C('shopf@136', '开了一家', vx=.95), BK('mj_note_8', '巴菲特在'), C('shopf@408', '又做起'), C('carp@260', '卖的还能'), C('aml@300', '家具。')]),
 ('c4e', [DOC('nfm_prop'), PB('10', '巴菲特后来'), DOC('nfm_sign', '她八十九岁')]),
 ('c4f', [PB('15')]),
 ('c4g', [BK('bf_sunr_4'), DOC('nfm_sign', '论人品'), BK('bf_sunw_6', '十年后', d=.4)]),
 ('c4h', [BK('bf_fog_12'), BY('bf_storm_26', '不到六年'), DOC('nfm_prop', '他漏掉的')]),
 ('c4i', [C('aml2@510'), C('m307@4', '卖给了家具城'), C('carp@126', '她在原地'), C('colr@660', '家具城在'), BK('tele46_525', '这一回'), C('aml@90', '那一年')]),
 ('c4j', [C('colr@210', None, d=.5, bl=1)]),
 ('c4k', [BK('flw9_30', hz=1.04), C('shopf@130', '生日那天'), C('aml@327', '她就把')]),
 ('c4l', [BK('bf_sunw_20')]),
 ('@ch5', [C('midw1@127!', None, d=.42)]),
 ('c5a', [P('c_kiewit', None, zz=(1.03, 1.1), y=.3), PB('05', '巴菲特介绍')]),
 ('@sot_blumkins', [C('sot_blumkins@0', None, vx=.03)]),
 ('c5b', [P('c_nfm_kc', None, zz=(1.0, 1.08)), C('m21617@1', '每当买进'), C('subu@738', '巴菲特都会', d=.5, bl=1)]),
 ('c5c', [C('m5253@1'), P('loc_slc', '一九九五', zz=(1.06, 1.14)), P('loc_houston', '一九九七', zz=(1.06, 1.14)), P('loc_boston_sky', '一九九九', zz=(1.06, 1.14))]),
 ('c5d', [AO('omaha_fly_126'), C('midw2@457', '把这套')]),
 ('c5e', [C('midw1@697.6!'), P('c_nfm_kc', '店址在', zz=(1.0, 1.10)), P('c_nfm_kc', '可二十五', zz=(1.5, 1.7), y=.72), BK('boat_0.2', '正映了'), C('fork@274', '巴菲特相信')]),
 ('c5f', [C('m18263@1', None, d=.4)]),
 ('c5g', [P('loc_dallas', None, zz=(1.06, 1.14)), C('fork@92', '一个屋顶'), C('fork@278', '足足')]),
 ('c5h', [P('c_bh2025', None, zz=(1.03, 1.1)), P('c_nfm_tent', '奥马哈店给', zz=(1.04, 1.12)), P('c_bh2025', '二零一六', zz=(1.5, 1.6), x=.15, y=.4, d=.45)]),
 ('c5i', [BY('tl_city_1'), C('fork@448', '三家大店'), P('c_nfm_kc', '巴菲特说', zz=(1.2, 1.3))]),
 ('c5j', [P('c_omaha_harrah', None, zz=(1.04, 1.1)), P('loc_desmoines', '得梅因、', zz=(1.08, 1.14)), P('c_nfm_kc', '堪萨斯城和', zz=(1.1, 1.18)), P('loc_dallas', '达拉斯', zz=(1.12, 1.2)), C('m21618@1', '在每个地区'), C('midw1@406', '当年远在'), P('loc_desmoines', '已经开到', zz=(1.25, 1.35)), C('m4068@1', '按计划'), C('m4010@3', '预计')]),
 ('c5k', [C('colr@1112', None, d=.35)]),
 ('@ch6', [BK('bf_fog_16', None, d=.45)]),
 ('c6a', [C('m49733@1'), C('m49733@5', '开头那次')]),
 ('@sot_attacks', [BK('sot_attacks_' + ('h' if HZ else 'v'), None)]),
 ('c6b', [C('m28901@1')]),
 ('c6c', [C('aml@446'), BK('money47_92', '日子一紧'), C('aml@308', '换沙发', vx=1), C('carp@126', '换地毯'), C('fork@508', '二零二四', d=.4), C('fork@92', '主要是', d=.3)]),
 ('c6d', [BK('thrift1_746'), PB('10', '巴菲特写过'), C('m5246@2', '一停下来'), C('dollar@164', '对手总在'), C('m144@1', '如今点', vx=.05), C('m4236@1', '低成本这条'), C('fork@284', '得靠每天')]),
 ('c6e', [C('carp@136'), C('colr@1052', '是一家人'), BK('mj_note_11.5', '巴菲特在'), C('colr@1127.9!', '已经是'), C('m28901@5', '还能再传')]),
 ('c6f', [C('m242@1'), P('c_kiewit', '伯克希尔不单', zz=(1.03, 1.1), y=.3), BK('office50_355', '二零二五'), C('fork@474', '零售板块'), C('shopf@320', '也就是说'), BY('bf_fog_8', '涨了多少')]),
 ('@ch7', [BK('bf_sunr_10', None, d=.4, vz=1.45, vy=0)]),
 ('c7a', [DOC('nfm_sign')]),
 ('c7b', [C('subu@792'), C('fork@278', '学不来的'), C('m4236@1', '优势要真'), C('shopf@58', '靠的是规模'), C('colr@1050', '一家人'), BK('money47_428', '甘愿少赚')]),
 ('c7c', [BK('bank47_432', None, d=.2), C('shopf@78', '买下一门'), C('dollar@150', '比便宜')]),
 ('c7d', [PB('10'), DOC('nfm_prop', '可该写进')]),
 ('c7e', [C('shopf@190'), BK('money47_428', '能一直'), C('fork@290', '靠的是'), BK('bf_sunw_10', '说真话，是')]),
 ('c7f', [BK('bank47_408'), DOC('nfm_sign', '换一句话'), BK('bf_star_14', '交易的两位'), P('c_nfm_kc', '那句话', zz=(1.05, 1.13))]),
 ('p1', [BK('mj_note_2'), P('c_costco_ext', '一家是', zz=(1.03, 1.1)), P('GEICO/geico_hq2', '另一家', zz=(1.03, 1.1))]),
 ('p2', [C('shopf@320'), GE('selling_145', '盖可的')]),
 ('p3', [GE('bigtrain_95', None, bw=1), GE('dc40_156', '去华盛顿', bw=1), C('aml@184', '敲开了', bw=1), GE('office50_355', '门后', bw=1)]),
 ('p4', [P('GEICO/geico_hq2', None, zz=(1.12, 1.2))]),
 ('@end', [BK('bf_star_14', None, d=.5)]),
]


def problems():
    n = 0; bad = []
    for i, L in V:
        for x in L:
            n += 1
            if isinstance(x[1], str) and not i.startswith('@'):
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
        if i == '@sot_good': pass
        for x in L:
            o = dict(x[2]) if len(x) > 2 else {}
            t = a if x[1] is None else a + (b - a) * x[1] if isinstance(x[1], float) else WT(i, x[1]) - 0.10
            if i == '@end': t = a + 1.0
            o['id'] = i; starts.append((t, x[0], o))
    starts.sort(key=lambda z: z[0])
    for k in range(1, len(starts)):                             # 原声一说完就切走，不停在说话人脸上，也不掉黑
        i = starts[k - 1][2]['id']
        if i.startswith('@sot'): q = SEG[i[1:]]; starts[k] = (min(starts[k][0], q['start'] + q['dur'] + .22), *starts[k][1:])
    return [(t, starts[k + 1][0] if k + 1 < len(starts) else TOTAL, r, o) for k, (t, r, o) in enumerate(starts)]


def all_refs():
    out = []
    for i, L in V:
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
