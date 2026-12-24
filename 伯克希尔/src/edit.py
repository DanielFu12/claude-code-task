"""镜头表：逐句“这句说什么 → 画面放什么”。每个镜头 = (素材引用, 从哪个词切入[, 选项])；None = 句子起点。
镜头一个接一个，中间不留空（下一个镜头起点 = 上一个镜头终点）；画面上的字与图另见 film.py。
选项：vx/hx、vy/hy 分版焦点 0..1  vz/hz 放大  zz=(起,止) 静照推拉  bw=1 转黑白  sp=速度（≥0.62；大于 1 为延时）  d=压暗  bl=虚化  dip=1 先压黑再切（不叠脸）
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
def DOC(n, w=None, **o): return ('i:doc_' + n + ('' if HZ else '_v'), w, {**dict(z=1.0, zz=(1, 1)), **o})
def P(n, w=None, **o): return ('i:' + n, w, o)
def C(n, w=None, **o): return (n, w, o)
def PN(n, w=None, **o): return P(B3 + n + '_h' if HZ else n + 'n_v', w, **{**dict(z=1.0, zz=(1, 1.03)), **o})      # 竖版头顶让开章节栏
def PV(n, w=None, **o): return ('i:' + n + ('_h' if HZ else '_v'), w, {**dict(z=1.0, zz=(1, 1.03)), **o})      # 人像让到一侧的底图（make_portrait.py）
_b = lambda n: (.2 + 2.4 * n) / (CH['mont'][1] - CH['mont'][0])                              # 第 n 小节 → 蒙太奇里的比例（100 拍/分，一小节 2.4 秒）
D = lambda a, b=None: (b if b is not None else a) if HZ else a
B3 = '比亚迪/'
V = [
 ('@0', [C('tx24@298')]),
 ('h1', [C('tx24@305'), P('l_nb_out', '手里握着', zz=(1.02, 1.12), hy=.45), DOC('chair', '厂里当家的人'), C('tx48@852', '什么价', d=.35), C('bank47@243', '斯坦顿说')]),
 ('h2', [C('tele46@302'), DOC('offer', '信上写的是'), C('tx24@313', '每股', d=.5)]),
 ('h3', [C('bf_match@1'), C('tele46@34', '反而'), P('l_nb_house', '第二年', zz=(1.02, 1.1), hy=.5), C('tx24@334', '斯坦顿丢了')]),
 ('h4', [C('bf_smoke@3'), PV(B3 + 'buffett10', '可是到了')]),
 ('h5', [C('tx48@700'), C('choc@992', '后来把喜诗'), P('GEICO/geico_hq', '盖可', zz=(1.02, 1.1)), C('cokeAR@410', '又先后重仓'), P('巴菲特与苹果/apple_5th', '苹果', zz=(1.02, 1.12), hy=.45), P('BNSF/c_bnsf_coal', '它的总资产', d=.45, zz=(1.02, 1.1))]),
 ('h6', [PV(B3 + 'munger', bw=1), DOC('passed', '二零二六年', dip=1), PV('pair', '两个人一辈子', dip=1), P('巴菲特与苹果/omaha_2026', '直到今天', zz=(1.02, 1.12))]),
 ('h7', [DOC('less'), C('bf_epic@8', '怎么会变成', sp=1.5), P('l_nb_fog', '这中间', zz=(1.02, 1.14), hy=.35)]),
 ('@title', [P('l_nb_night', zz=(1.03, 1.16), vx=.25, hy=.45)]),
 ('@ch1', [C('tx24@350', d=.5)]),
 ('c1a', [P('l_fr_merch', zz=(1.02, 1.1), hy=.42), DOC('ar64', '是一九五五年'), C('tx24@180', '当时有十四座'), P('l_nb_noon', '一万名', zz=(1.02, 1.1)), P('l_nb_area', '可往后七年', d=.42, zz=(1.02, 1.12))]),
 ('c1b', [P('GEICO/article_face' + ('' if HZ else '_v'), zz=(1.0, 1.04)), P('GEICO/columbia', '办法是', zz=(1.02, 1.12)), P('GEICO/columbia_lib', '生意好不好', zz=(1.02, 1.12)), C('kid21@441.6', '巴菲特打过', g=.7), C('kid21@458', '只剩最后', g=.7)]),
 ('c1c', [C('tx48@1244', d=.52), C('tx48@30', '那时候', d=.55), C('tx48@470', '等于一块钱', d=.55)]),
 ('c1d', [P('l_kp_weave', zz=(1.02, 1.12), hy=.4), DOC('close64', '这家公司每'), C('bank47@400', '所以他的', d=.5)]),
 ('c1e', [C('clock43@390'), P('l_kp_spin', '公司出的价', d=.42, zz=(1.02, 1.1)), C('kid21@463!', '那口白赚'), C('tx24@316', '偏偏', d=.45)]),
 ('c1f', [C('money47@262', d=.5), C('money47@358', .36, d=.5), C('tx24@308', '全加起来', d=.4)]),
 ('c1g', [C('tx48@420'), C('bank47@233', '他替别人'), C('money47@346', '这时候', d=.5), C('tx48@980', '押在了', d=.35)]),
 ('c1h', [DOC('child'), C('chevy55@188', '他说')]),
 ('c1i', [C('chevy55@236'), C('dynam1@813', '真追上了')]),
 ('@ch2', [C('bf_waves@6', d=.35)]),
 ('c2a', [C('tx48@796'), C('tx24@120', '可好日子')]),
 ('c2b', [P('l_nb_enter', zz=(1.02, 1.1), hy=.35), C('valley@110', '为什么不关'), DOC('r78', '他在信里')]),
 ('c2c', [C('tx48@172'), C('tx48@44', '后来还', d=.35)]),
 ('c2d', [C('tele46@256'), C('tx48@1030', '换上这批'), C('tx48@134', '单看哪'), C('tx48@860', '可是你换'), C('money47@428', '省下来的')]),
 ('c2e', [C('parNO@62'), C('parNO@44', '看游行'), C('parNO@78', '结果人人'), C('parNO@312', '谁也没比')]),
 ('c2f', [C('tx48@1428'), C('tx48@1436', '当时美国'), C('tx48@204', '添设备', d=.5), C('tx48@828', '折算下来', d=.55), C('thrift1@752', '同一时期', d=.45)]),
 ('c2g', [P('l_fr_newold', zz=(1.02, 1.12), hy=.35), C('tx24@16', '理由还是'), C('valley@300', '五年以后', d=.3, g=.7)]),
 ('c2h', [P('l_fr_mills', zz=(1.3, 1.45), hx=.25, vx=.12, vy=.5, hy=.55), P('l_nb_mule', '就在不久', zz=(1.02, 1.12)), DOC('quit', '他写道')]),
 ('c2i', [C('tx48@900'), C('tx48@908', '一九八一年', d=.45), C('valley@674', '标价五十', d=.45), C('valley@748', '最后当废铁', d=.35), C('valley@758', '还不够', d=.35)]),
 ('c2j', [C('bf_waves2@6', d=.3), C('boat@0.2!', '要是坐的船', d=.32, sp=.9)]),
 ('c2k', [C('bf_waves2@22')]),
 ('@ch3', [C('tele46@526.3', d=.45)]),
 ('c3a', [P('GEICO/omaha_c', zz=(1.02, 1.12), hz=1.32, hx=.6), PN('munger', '认识了'), P('l_grocery', '说来也巧', zz=(1.02, 1.12), hy=.35), C('money47@50', '一天干十个'), P('GEICO/omaha_signs', '第二年', zz=(1.02, 1.1), hy=.3), P('l_om38b', '两个人就', zz=(1.02, 1.12), hy=.35)]),
 ('c3b', [P('l_kp_mule', zz=(1.02, 1.12)), PN('munger', '芒格就告诉')]),
 ('c3c', [C('mj_books@4'), DOC('fair', '沃伦')]),
 ('c3d', [C('bf_corp@4'), C('bldhw@56', '巴菲特把他叫作'), C('bldhw@66', '说自己只是'), C('bldhw@368', '施工')]),
 ('c3e', [C('bldhw@128'), P('l_nb_home', '前面说的', zz=(1.02, 1.12)), PN('buffett15', '巴菲特说')]),
 ('c3f', [C('choc@252'), P('l_candy2', '那是一盒糖', zz=(1.02, 1.14)), P('喜诗糖果/sees_hq', '碰上了', zz=(1.02, 1.12)), C('choc@1311', '喜诗的有形', d=.5), C('choc@1064', '卖家却', d=.5), C('choc@1144', '芒格说', d=.5)]),
 ('c3g', [P('l_candy1', zz=(1.02, 1.14)), C('choc@1350', '喜诗一共', d=.5), C('choc@1203', '而几十年里', d=.5)]),
 ('c3h', [C('tx48@740'), C('tx24@225', '纺织厂赚了'), C('choc@1365', '糖果店赚了'), C('thrift2@630', '年年能拿'), C('thrift1@746', '还有一样', d=.1)]),
 ('@sot_pricing', [C('tx24@264', d=.4), P('l_candy1', .30, zz=(1.14, 1.02), d=.45), C('tx48@1068', .58, d=.45), C('choc@1242', .8, d=.5)]),
 ('c3i', [C('choc@1330'), C('money47@320', '钱留在糖果店'), C('bf_night@4', '那么')]),
 ('@ch4', [C('thrift2@638', d=.4)]),
 ('c4a', [P('l_nb_run', zz=(1.02, 1.12)), P('精密铸件/c_kiewit', '一九六七年初', zz=(1.02, 1.1), hy=.25), C('bank47@286', '走进', vx=1.0), C('clock43@364', '十五分钟'), DOC('deal', '没有审计'), DOC('sign', '合同一页半')]),
 ('c4b', [C('money47@374'), C('tx48@188', '一部分是头'), C('tx48@1484', '少压货'), C('bf_storm@22', '坏船还是'), C('choc@728', '只是他开始')]),
 ('c4c', [C('lifeins@70'), C('train55@212', '怎么懂的'), C('lifeins@128', '先说这门'), C('bf_storm@8', '保险公司先收', d=.62, bl=.6), C('bf_sunw@20', '这笔钱不是', d=.6, bl=.5)]),
 ('c4d', [C('bf_sunw@6', d=.6, bl=.4)]),
 ('c4e', [C('lifeins@264'), C('andrew@170', '保费收低'), C('office50@355', '所以伯克希尔'), C('bf_day@6', '截至二零', d=.45), C('thrift2@634', '等于别人', d=.2)]),
 ('c4f', [C('lifeins@386'), C('choc@1379', '糖果店的'), C('cokeAR@444', '股票的分红'), P('BNSF/c_bnsf_grain', '后来还有', zz=(1.02, 1.1)), P('GEICO/omaha_b', '都汇到', zz=(1.02, 1.12)), C('choc@1322', '各家公司的'), P('巴菲特与苹果/kiewit', '奥马哈那间', zz=(1.02, 1.14), hy=.3), C('thrift2@642', '下一块钱', d=.3)]),
 ('c4g', [C('tx48@820'), C('tx48@1080', '总想再买'), C('mkt06@526', '巴菲特说过'), C('choc@1236', '伯克希尔没有'), C('news50@890', '去买报纸', vy=.3, hz=1.05, hy=.2), C('grail42@1081', '买铁路'), P('l_nyse', '整家公司', zz=(1.02, 1.12), hy=.6), C('money47@458', '钱在自家')]),
 ('c4h', [C('bank47@390'), C('money47@258', '那是一九六七年', d=.4), C('bf_moon@4', '巴菲特说')]),
 ('c4i', [C('dynam1@630'), P('l_kp_warp', '一九六五年', zz=(1.02, 1.12), hx=.7, vx=.75), P('BNSF/c_bnsf_winter', '到二零二四年底', d=.3, zz=(1.02, 1.1)), P('l_capitol', '一九六五年一分钱', d=.3, zz=(1.02, 1.08), hy=.35), P('巴菲特与苹果/treasury', '二零二四年交了', d=.35, zz=(1.02, 1.1), hy=.35)]),
 ('c4j', [DOC('perf'), C('bf_star@4', '一年看', d=.62), C('bf_star@22', '指数里的', d=.62)]),
 ('c4k', [C('bf_sunr@4', sp=1.5), PN('buffett10', '巴菲特自己'), C('tx48@516', '要是当初', d=.5), C('tx24@240', '他还说过', d=.5)]),
 ('c4l', [C('tx24@326'), C('tx48@964', '伯克希尔后来', d=.45), C('thrift2@626', '而是因为', d=.3), P('巴菲特与苹果/omaha_river', '放到了', zz=(1.02, 1.12))]),
 ('@ch5', [C('thrift1@298', d=.45, hz=1.6, hx=.55, hy=.1)]),
 ('c5a', [P('l_wall', zz=(1.02, 1.12), hy=.35), P('巴菲特与苹果/omaha_2026', '为什么没有', zz=(1.14, 1.02))]),
 ('c5b', [C('bank47@258'), C('thrift2@14', '一家人把'), C('bank47@212', '想卖'), C('valley@158', '卖给同航'), C('bf_corp@1', '卖给收购基金'), C('money47@554', '过几年再'), C('thrift1@84', '巴菲特说')]),
 ('c5c', [P('内布拉斯加家具城/c_nfm_tent', zz=(1.02, 1.12)), P('内布拉斯加家具城/c_nfm_kc', '把一手', zz=(1.02, 1.12)), P('伊斯卡/c_inserts', '二零零五年', zz=(1.02, 1.14)), C('mj_note@2', '写来一封'), P('伊斯卡/c_i_iscar_hand', '说伯克希尔', zz=(1.02, 1.12), hy=.45), P('伊斯卡/c_facemill', '巴菲特在这之前', zz=(1.02, 1.14)), P('伊斯卡/c_cnc_sparks', '第二年', d=.3, zz=(1.02, 1.12))]),
 ('c5d', [C('thrift1@72', d=.35)]),
 ('c5e', [C('bank47@158'), C('bank47@184', '它手边'), C('bf_nyc@2', '行情好'), P('伊斯卡/c_f_lehman_ts', '二零零八年九月', zz=(1.02, 1.12), hy=.35), P('穆迪/c_nyse_floor', '许多老牌', zz=(1.02, 1.12), hy=.6), C('bank47@428', '伯克希尔却', d=.45)]),
 ('c5f', [C('choc@1406'), P('GEICO/kiewit', '总部却只有', zz=(1.02, 1.1), hy=.2, d=.2), C('bank47@274', '它很少插手', vx=1.0), C('bf_corp@8', '一九九一年'), P('l_capitol', '在国会作证', d=.55, zz=(1.12, 1.02), hy=.5)]),
 ('c5g', [C('bank47@170'), C('plane65@594', '总部可以'), C('thrift1@76', '最难抄的'), C('bf_dial@4', '说出来只要'), DOC('keep', '早在'), C('valley@612', '他还坦白')]),
 ('c5h', [C('bf_fog@5'), C('bank47@476', '一只到期'), P('GEICO/agm25', '这就是伯克希尔', zz=(1.02, 1.12), hy=.5), P('台积电/c_bh2025_stage', '几十年攒下', d=.25, zz=(1.02, 1.1))]),
 ('c5i', [P('BNSF/c_bnsf_im2', zz=(1.02, 1.1)), C('bf_epic@20', '从一九九九年', d=.65), P('巴菲特与苹果/buffett_ku', '巴菲特早在', zz=(1.02, 1.06), hy=.2, hz=1.18, hx=0.0)]),
 ('c5j', [C('bf_waves@50', d=.66), C('bf_waves2@44', '最惨的一次', d=.6)]),
 ('c5k', [C('bank47@266.5', vx=.75, hy=.1), PV('pair', '巴菲特和芒格', dip=1), DOC('four', '答案')]),
 ('@ch6', [C('bf_typ3@7', d=.45)]),
 ('c6a', [DOC('four')]),
 ('c6b', [DOC('p92'), DOC('p07', '到二零零七年'), C('mj_books@8', '前面三条', d=.35)]),
 ('c6c', [C('bf_sunpow@22'), C('money47@543', '他们是用')]),
 ('c6d', [C('tx48@999', d=.3), C('thrift1@766!', '那什么样的')]),
 ('c6e', [P('l_oiltank', zz=(1.02, 1.12)), P('GEICO/amex1958', '美国运通旗下', zz=(1.02, 1.12), hy=.45), P('l_oiltank2', '并不存在', zz=(1.14, 1.02)), C('news50@936', '股价大跌'), C('rest46@40', '据报道'), C('rest46@286', '客人结账'), C('rest46@450', '照用'), C('rest46@612', '丑闻伤了'), P('GEICO/omaha_d', '他后来把', d=.45, zz=(1.02, 1.1))]),
 ('c6f', [C('tx48@1004'), C('rest46@304', '一边是遭了难'), C('bf_sunr@10', '那时候', d=.2), C('news50@900', '一九七三年'), C('news50@914', '市价还不到', d=.35), C('news50@146', '他说'), C('news50@460', '别的大机构'), P('GEICO/geico1976', '一九七六年', zz=(1.02, 1.12), hy=.4), P('BNSF/c_bnsf_winter', '二零零九年', zz=(1.02, 1.1)), P('BNSF/c_bnsf_bridge', '他宣布买下', zz=(1.02, 1.12)), P('BNSF/c_bnsf_coal2', '说这是全押', zz=(1.02, 1.12))]),
 ('c6g', [C('bf_light@2', d=.35), P('l_nyse', '这话谁都', zz=(1.14, 1.02), hx=.7), C('bf_bulb@42', '难的是', g=.68)]),
 ('c6h', [P('精密铸件/c_blades', zz=(1.02, 1.12)), P('精密铸件/c_pour', '二零一六年', zz=(1.02, 1.12)), P('精密铸件/c_adl_parked', '四年后', d=.4, zz=(1.02, 1.12)), PN('buffett10', '巴菲特写道'), PV('l_heinz57', '还有做食品', dip=1), PV('l_kraft11', '二零一九年', dip=1), C('super58@62', '巴菲特承认', dip=1), PV(B3 + 'abel', '后来接班')]),
 ('c6i', [P('GEICO/columbia_lib', zz=(1.02, 1.12), hy=.45), P('台积电/c_tokyo', '二零一九年', zz=(1.02, 1.14), hy=.4), C('midw@280', '这几家的'), C('choc@722', '和糖果'), C('fl_tok@14', '可是价钱'), C('fl_tok@4', '又能借'), P('台积电/c_tokyo', '到二零二五年底', d=.55, zz=(1.2, 1.08), hy=.75, vy=.7)]),
 ('c6j', [P('GEICO/columbia_lib', zz=(1.12, 1.02), hy=.45), C('bf_fog@18', '他只是明白', d=.3)]),
 ('@ch7', [C('cokeAR@190', d=.45)]),
 ('c7a', [C('thrift2@598'), C('detroit65@245', '十年以后')]),
 ('c7b', [C('choc@256'), P('l_candy1', '一块招牌', zz=(1.02, 1.12)), C('money47@400', '涨一点价'), P('巴菲特与可口可乐/coke_ad_1890s', '这样的招牌', zz=(1.02, 1.08), hy=.3), P('巴菲特与可口可乐/evans_coke_shack_1935', '小时候', zz=(1.02, 1.12)), C('cokeAR@104', '此后五十二年'), C('cokeAR@542', '他看着它'), C('cokeAR@404', '直到一九八八年'), PN('buffett15', '用他的话说'), C('choc@1160', '这件事')]),
 ('@sot_mcoke', [PN('munger', zz=(1.03, 1.06)), C('cokeAR@424', .45, d=.45), P('GEICO/coke', .74, zz=(1.02, 1.1), d=.5)]),
 ('c7c', [C('cokeAR@384'), C('cokeAR@458', '一共四亿股', d=.4), C('cokeAR@418', '二零二五年', d=.5), C('cokeAR@476', '相当于', d=.4)]),
 ('c7d', [C('cokeAR@508'), P('GEICO/amex1958', '美国运通', zz=(1.14, 1.04), hy=.6), P('穆迪/c_7wtc', '穆迪又是一种', zz=(1.02, 1.12), hy=.35), P('l_wall', '企业要发债', zz=(1.02, 1.12), hy=.5, vx=.4), P('BNSF/c_bnsf_locos', '连伯克希尔', zz=(1.02, 1.1)), P('moody_h', '留到今天', z=1.0, zz=(1, 1.03)) if HZ else P('穆迪/c_moody1903', '留到今天', d=.2, zz=(1.0, 1.08), vy=.25), P('穆迪/c_rrgroups', '二零二五年底', d=.35, zz=(1.02, 1.1))]),
 ('c7d2', [P('怡安/aon_19', zz=(1.02, 1.12), hy=.3), P('怡安/lloyds_in', '客户换掉', zz=(1.02, 1.12))]),
 ('c7e', [C('thrift1@644'), P('喜诗糖果/costco_int', '卖得都便宜', zz=(1.02, 1.12)), C('thrift1@436', '可便宜谁都会'), P('喜诗糖果/costco_int2', '它们厉害', d=.5, zz=(1.02, 1.1)), P('GEICO/costco_ext', '同一个价钱', d=.5, zz=(1.02, 1.12))]),
 ('c7f', [P('BNSF/c_bnsf_im', zz=(1.02, 1.12)), C('grail42@1391', 'BNSF'), C('grail42@1409', '可它年年'), C('grail42@1349', '回报只能'), C('tx48@724', '纺织厂早就'), P('BNSF/c_bnsf_bridge2', '每赚一块钱', d=.45, zz=(1.02, 1.1), hx=.4)]),
 ('c7g', [C('flw9@30', d=.4, sp=1.5)]),
 ('@ch8', [C('thrift2@554', d=.35)]),
 ('c8a', [C('bank47@324'), C('midw@536', '跟一个坏人', g=.68)]),
 ('c8b', [PV('nfm_sign'), C('bank47@432', '他照样'), P('GEICO/nfm', '我们给了', zz=(1.02, 1.1)), C('office50@490', '可信得过', g=.6), P('内布拉斯加家具城/loc_sa_furn', '以后不能', zz=(1.02, 1.12)), P('内布拉斯加家具城/c_west_omaha', '几年后', zz=(1.02, 1.2)), P('巴菲特与苹果/kiewit', '他后来承认', zz=(1.02, 1.1))]),
 ('c8c', [PN('munger'), C('voa_argonne@10', '做电池起家'), C('voa_argonne@23', '是投资人李录', hz=1.34), C('by_yuan@160', '王传福要造'), C('bf_fog@16', '芒格说', d=.3), C('by_yuan@51', '可车造出来'), C('by_u8@62.5', '反过来'), C('by_yuan@62', '二零零八年', d=.45), C('by_yuan@250', '到二零二二年', d=.5), P('台积电/c_bh2025', '巴菲特把功劳', zz=(1.02, 1.12))]),
 ('c8d', [C('plane65@500'), C('lifeins@453', '他走进'), P('怡安/n_andrew', '后来', zz=(1.02, 1.12), d=.35)]),
 ('c8e', [C('news50@300'), C('bf_sunr@16', '他举了三个', d=.5), P('GEICO/omaha_e', '三个里头', vz=1.12, vy=.8, hz=1.5, hx=0, d=.35, zz=(1.02, 1.08))]),
 ('@ch9', [C('bf_dock@10', d=.35)]),
 ('c9a', [C('bf_typ2@6', d=.3), C('bf_fog@12', '巴菲特说', d=.4)]),
 ('c9b', [C('voa_phone@68'), P('GEICO/geico_hq2', '盖可', zz=(1.02, 1.12)), C('voa_phone@26.5', '有人点一下'), C('bf_nyc2@3', '他看得见'), C('bf_day@20', '一犹豫'), P('台积电/c_bh2025_stage', '二零一七年', zz=(1.02, 1.12)), C('bf_dock@3', '芒格说得', d=.4)]),
 ('c9c', [C('bf_corp@12'), P('谷歌/ibm_chq', '二零一一年', zz=(1.02, 1.12)), P('巴菲特与苹果/apple_5th_displays', '二零一六年', zz=(1.02, 1.12)), C('voa_phone@84', '等到他自己'), P('巴菲特与苹果/iphone7', '是人们有多', zz=(1.02, 1.12)), P('巴菲特与苹果/apple_park_aerial', '到二零一八年', d=.4, zz=(1.02, 1.1)), C('bf_traf@4', '又过了几年'), PN('buffett15', '那一年他')]),
 ('c9d', [P('台积电/c_fab_hsinchu', zz=(1.02, 1.12)), P('台积电/c_cleanroom', '伯克希尔买进', zz=(1.02, 1.12)), P('台积电/c_wafer12', '最多九个月', d=.4, zz=(1.02, 1.12)), P('台积电/c_fab18', '巴菲特说', zz=(1.02, 1.12)), P('台积电/c_taiwan_modis', '可是', d=.35, zz=(1.02, 1.14))]),
 ('c9e', [P('GEICO/agm25', zz=(1.12, 1.02)), P('巴菲特与苹果/apple_park_dusk', '说五年', zz=(1.02, 1.12)), C('voa_det14@150', '那些汽车公司'), C('by_u8@50.5', '那时候'), C('by_yuan@352', '到二零二五年', d=.45)]),
 ('c9f', [P('GEICO/munger', zz=(1.02, 1.1), hy=.2, vy=.2), C('news50@870', '还有自己'), P('怡安/n_blackmarble', '九十九岁', d=.35, zz=(1.35, 1.5), vx=.8, hx=.8), C('thrift1@566', '没有停下来', d=.5)]),
 ('@ch10', [C('bf_night@9', d=.35)]),
 ('c10a', [C('bf_star@44', d=.2)]),
 ('c10b', [P('GEICO/article_head' + ('' if HZ else '_v'), zz=(1.0, 1.06)), C('tele46@94', '拿回一万'), C('bf_sunpow@8', '后来那些', d=.5), C('cokeAR@112', '一九九八年'), C('cokeAR@548', '一度冲到', d=.45), C('cokeAR@184', '后来他承认', d=.45), C('bf_leaf@4', '可见光')]),
 ('c10c', [P('GEICO/costco', zz=(1.02, 1.12)), P('喜诗糖果/costco_int2', '芒格自己', zz=(1.12, 1.02)), P('巴菲特与苹果/apple_5th_2006', '苹果买成', zz=(1.02, 1.1)), P('巴菲特与苹果/iphone11', '二零二三年', d=.5, zz=(1.02, 1.1)), C('bf_dial@6.8', '该拿多久'), C('news50@952', '能做的')]),
 ('c10d', [C('bank47@496.3'), C('shoe2@342', '一九九三年'), C('shoe2@538', '没多久就'), C('shoe2@400', '更糟的是', d=.5), C('bf_pow@1', '买得克萨斯'), C('tele46@346', '他没跟芒格'), C('tele46@580', '他在信里', hy=.1, g=.66)]),
 ('c10e', [C('magic@456'), C('magic@552', '他说自己的'), C('pdx_take@8', '二零一六年'), P('精密铸件/c_hkg_parked', '二零二零年', zz=(1.02, 1.12)), P('精密铸件/c_empty_ap', '那是我的错', d=.4, zz=(1.02, 1.12))]),
 ('c10f', [C('bf_leaf@10', d=.2), P('l_walton', '芒格点名', zz=(1.02, 1.12)), C('super58@36', '它早年'), C('super58@508', '后来虽然'), C('bf_wint@4', '他在二零一四', d=.55), C('bf_wint@14', '伯克希尔的净资产', d=.6)]),
 ('c10g', [C('credit@452'), PN('buffett10', '二零二三年初'), C('garden@191', '真正的好成绩', hy=.3), C('flw8@40', '差不多每', sp=2), C('daff@2', '他写道', sp=2, d=.25)]),
 ('c10h', [C('flw9@80', sp=2), C('bf_waves@20', '错的', d=.2), C('news50@310', '巴菲特在二零二五年'), C('bf_moon@9', '最大的罪过', d=.35), C('tx24@342', '纺织厂', d=.4), P('台积电/c_fab21', '台积电', d=.4, zz=(1.02, 1.1)), P('l_nb_run', '股票当然', zz=(1.12, 1.02))]),
 ('c10i', [C('kid21@450'), C('choc@1272', '到找好生意'), C('mj_books@11.5', '从只看'), C('cokeAR@566', '到看账本上'), C('bf_circ@3', '从躲着'), P('巴菲特与苹果/apple_5th', '到把苹果', zz=(1.14, 1.02), hy=.5)]),
 ('c10j', [DOC('four'), P('巴菲特与苹果/buffett_pitch', '错了', zz=(1.02, 1.08), hy=.04, dip=1) if HZ else P('pitchn_v', '错了', z=1.0, zz=(1, 1.04), vy=.3, dip=1)]),
 ('@ch11', [C('metro@8', d=.4)]),
 ('c11a', [C('metro@27'), C('voa_phone@132', '最容易', g=.55), C('bank47@166', '他手里有过'), C('bank47@328', '有主动找'), C('bf_leaf@16', '还有六十年'), C('bf_sunr@26', '可有几样')]),
 ('c11b', [C('credit@202'), DOC('will', '巴菲特在二零一三年'), DOC('bet', '他还拿'), C('bf_star@30', '最好的一个', d=.62)]),
 ('c11c', [C('bf_wind@4'), C('bf_storm@14', '连伯克希尔', d=.55), C('valley@888', '要是借了'), C('bf_light@24', '巴菲特写过', d=.4)]),
 ('c11d', [C('blinds@4'), P('GEICO/omaha_a', '他们两个人', zz=(1.02, 1.12), hy=.4), C('daff@14', '真正的好', sp=1.5)]),
 ('c11e', [C('tx24@328'), C('thrift2@248', '买错了'), C('thrift2@632', '下一块钱', d=.25)]),
 ('@ch12', [C('train55@142.6', d=.45)]),
 ('e1', [PN('munger', bw=1), DOC('arch', '巴菲特在信里'), DOC('never', '他还写')]),
 ('e2', [DOC('past'), P('伊斯卡/c_g_omaha_snow', '想变得', zz=(1.02, 1.12))]),
 ('e3', [DOC('sign'), C('lifeins@74', '保险这一航')]),
 ('e4', [C('grail42@1301'), C('train55@168', '二十岁的'), P('GEICO/union_st', '到了华盛顿', zz=(1.02, 1.12)), C('selling@35!', '大楼锁着'), C('selling@37.5!', '他使劲敲'), C('office50@198', '直到看门人'), C('blinds@9', '好像还有')]),
 ('e5', [P('GEICO/article_head' + ('' if HZ else '_v'), zz=(1.06, 1.0)), P('GEICO/columbia', '除了上过', zz=(1.12, 1.02)), C('bf_bulb@14', '可戴维森')]),
 ('@sot_davy', [P('怡安/doj_hall', zz=(1.02, 1.14), d=.35, bw=1), C('bf_bulb@20', .36, d=.3), C('bf_bulb@40', .68, d=.35)]),
 ('e6', [C('clock43@366!'), DOC('deal', '他只用了'), C('bf_sunw@10', '伯克希尔的浮存金', d=.35), C('grail42@957', '后来买得起'), P('GEICO/geico_hq', '再后来', zz=(1.1, 1.0)), P('巴菲特与苹果/omaha_2026', '也整个归了', zz=(1.02, 1.12))]),
 ('e7', [C('bf_typ3@14'), DOC('kind', '他说')]),
 ('e8', [P('l_nb_out2', zz=(1.02, 1.12), hy=.5), DOC('less', '丢了自己'), P('l_nb_mule', '背了二十年', zz=(1.12, 1.02)), P('GEICO/union_st', '而在那之前', zz=(1.14, 1.04), hy=.6), C('blinds@18', '有人白白')]),
 ('e9', [DOC('kind')]),
 ('e10', [C('bf_typ3@30'), C('thrift1@374', '去感谢'), DOC('better', '更好的是')]),
 # 蒙太奇按乐曲小节剪：第 0–3 小节铺垫，第 4 小节全奏起每两拍一家公司，第 12 小节股东会，第 14 小节两个人，第 17 小节落到片尾
 ('@mont', [C('selling@38.5!', None), C('midw@540', _b(1)), C('mj_note@8', _b(2)), C('choc@1350', _b(4)), C('cokeAR@396', _b(4.5)), P('GEICO/costco_ext', _b(5), zz=(1.02, 1.1)), P('GEICO/amex1958', _b(5.5), zz=(1.02, 1.1), hy=.45), P('GEICO/geico_hq', _b(6), zz=(1.02, 1.1)), P('BNSF/c_bnsf_bridge', _b(6.5), zz=(1.02, 1.1)), P('穆迪/c_moody1903', _b(7), zz=(1.0, 1.08), hy=.25), P('台积电/c_fab18_fields', _b(7.5), zz=(1.02, 1.1)), P('精密铸件/c_pour', _b(8), zz=(1.02, 1.1)), P('伊斯卡/c_i_iscar_hand', _b(8.5), zz=(1.02, 1.1), hy=.8 if HZ else .45), P('内布拉斯加家具城/c_nfm_tent', _b(9), zz=(1.02, 1.1)), P('怡安/lloyds_in3', _b(9.5), zz=(1.02, 1.1), hy=.4), C('by_yuan@160', _b(10)), C('voa_phone@26.5', _b(10.5)), P('台积电/c_tokyo', _b(11), zz=(1.02, 1.1), hy=.4), P('巴菲特与苹果/apple_5th', _b(11.5), zz=(1.02, 1.1), hy=.45), P('GEICO/agm25', _b(12), zz=(1.02, 1.12), hy=.4), PV('pair', _b(14), dip=1)]),
 ('@end', [C('bf_star@14', d=.5)]),
]


def all_refs():
    r = []
    for _, L in V:
        for x in L:
            if '@' in x[0] and not x[0].startswith('i:') and x[0] not in r: r.append(x[0])
    return r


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
        for x in L:
            o = dict(x[2]) if len(x) > 2 else {}
            t = a if x[1] is None else a + (b - a) * x[1] if isinstance(x[1], float) else WT(i, x[1]) - 0.10
            o['id'] = i; starts.append((t, x[0], o))
    starts.sort(key=lambda z: z[0])
    return [(t, starts[k + 1][0] if k + 1 < len(starts) else TOTAL, r, o) for k, (t, r, o) in enumerate(starts)]


def need():
    """每条素材需要的时长（含叠化余量）"""
    n = {}
    for a, b, r, o in cut_list(): n[r] = max(n.get(r, 0), (b - a) * o.get('sp', 1) + 0.6)
    return n


if __name__ == '__main__': 
    print(problems()); print(len(all_refs()), 'refs'); L = cut_list(); print(len(L), '个镜头，平均', round(TOTAL / len(L), 2), '秒'); from collections import Counter; print('重复', [k for k, v in Counter(r for _, _, r, _ in L).items() if v > 1]); print('过长', [(o['id'], r, round(b - a, 1)) for a, b, r, o in L if b - a > 7]); print('过短', [(o['id'], r, round(b - a, 1)) for a, b, r, o in L if b - a < 1.1])
