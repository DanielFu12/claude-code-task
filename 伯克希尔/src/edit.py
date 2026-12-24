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
 ('h1', [C('tx24@305'), P('l_nb_out', '手里握着', zz=(1.02, 1.12), hy=.45), DOC('chair', '厂里当家的人'), C('tx48@852', '巴菲特说', d=.35), C('bank47@221', '对方说', vx=.1)]),
 ('h2', [C('tele46@302'), DOC('offer', '信上写的是'), C('tx24@313', '每股', d=.5)]),
 ('h3', [C('bf_match@14.6'), C('tele46@34', '反过来'), P('l_nb_house', '第二年', zz=(1.02, 1.1), hy=.5), C('tx24@334', '原来那位')]),
 ('h4', [C('bf_match@33'), PV(B3 + 'buffett10', '可到了')]),
 ('h5', [C('tx48@700'), P('巴菲特与苹果/omaha_2026', '到二零二六年', zz=(1.02, 1.12))]),
 ('h6', [PV(B3 + 'munger', bw=1), PV('pair', '二零二六年', bw=1, dip=1)]),
 ('h7', [PN('buffett15'), DOC('veil', '信很短')]),
 ('h8', [C('bf_epic@8', sp=1.5), P('l_nb_fog', '他留到最后', zz=(1.02, 1.14), hy=.35), C('tx24@316', '这两个问题', d=.45)]),
 ('@title', [P('l_nb_night', zz=(1.03, 1.16), vx=.25, hy=.45)]),

 ('@ch1', [C('tx24@350', d=.5)]),
 ('a1', [P('l_fr_merch', zz=(1.02, 1.1), hy=.42), DOC('ar64', '一九五五年'), C('tx24@180', '有十四座'), P('l_nb_noon', '一万名', zz=(1.02, 1.1)), P('l_nb_area', '往后七年', d=.42, zz=(1.02, 1.12))]),
 ('a2', [P('article_face_h' if HZ else 'GEICO/article_face_v', zz=(1.0, 1.04)), P('GEICO/columbia', '这套办法', zz=(1.02, 1.12)), C('thrift1@766!', '只要价钱'), C('kid21@441.6', '巴菲特管这叫', g=.7), C('kid21@458', '只剩最后', g=.7)]),
 ('a3', [C('tx48@1244', d=.52), C('tx48@30', '那时候', d=.55), C('tx48@470', '一块钱的', d=.55)]),
 ('a4', [P('l_kp_weave', zz=(1.02, 1.12), hy=.4), DOC('close64', '每关掉'), C('bank47@400', '所以他的', d=.5)]),
 ('a5', [C('money47@333.6'), P('l_kp_spin', '公司出的价', d=.42, zz=(1.02, 1.1)), C('kid21@463!', '这一口白赚'), DOC('less', '偏偏')]),
 ('a6', [C('money47@262', d=.5), C('money47@358', '每股省下', d=.5), C('tx24@308', '全加起来', d=.4)]),
 ('a7', [C('tx48@420'), C('money47@92', '那时候'), C('bank47@476', '基金里', d=.5), C('tx48@980', '押在了', d=.35), C('tx48@999', '他自己承认', d=.3)]),
 ('a8', [DOC('child'), C('chevy55@188', '他说，自己')]),
 ('a9', [C('chevy55@236'), C('dynam1@813', '真追上了')]),
 ('a10', [C('tx48@796'), C('tx24@120', '再往后'), C('tele46@256', '每隔一阵'), C('tx48@1030', '换上这批'), C('tx48@134', '单看哪'), C('tx48@860', '可是你换'), C('money47@428', '省下来的')]),
 ('a11', [C('parNO@75.2'), C('parNO@44', '有人踮起'), C('parNO@298', '结果人人'), C('parNO@312', '谁也没比')]),
 ('a12', [C('valley@110'), P('l_nb_enter', '他在信里', zz=(1.02, 1.1), hy=.35), DOC('r78', '厂子是当地'), C('tx48@44', '后来他承认', d=.35), C('tx48@172', '这门生意', d=.3)]),
 ('a13', [P('l_fr_mills', zz=(1.3, 1.45), hx=.25, vx=.12, vy=.5, hy=.55), C('tx48@900', '机器拿去'), C('tx48@908', '一九八一年', d=.45), C('valley@674', '标价五十', d=.45), DOC('scrap', '最后当废铁')]),
 ('a14', [C('bf_waves2@6', d=.3), C('bf_waves2@44', '经营业绩', d=.3), C('boat@0.2!', '要是坐的船', d=.32, sp=.9)]),
 ('a15', [C('bf_waves2@22')]),

 ('@ch2', [C('tele46@526.3', d=.45)]),
 ('b1', [P('GEICO/omaha_c', zz=(1.02, 1.12), hz=1.32, hx=.6), PN('munger', '认识了'), P('l_grocery', '说来也巧', zz=(1.02, 1.12), hy=.35), C('money47@50', '芒格是'), P('l_om38b', '就这么', zz=(1.02, 1.12), hy=.35)]),
 ('b2', [P('l_kp_mule', zz=(1.02, 1.12)), C('bldhw@56', '不过既然')]),
 ('b3', [C('mj_books@4'), DOC('fair', '沃伦'), C('kid21@450', '换句话说', g=.7), C('money47@346', '那一套管用', d=.3)]),
 ('b4', [C('money47@521.6'), C('bf_corp@4', '两个人也都'), C('tele46@528', '巴菲特后来', d=.2), C('bldhw@66', '自己只是'), C('bldhw@368', '施工的'), C('pd_eng@155.2', '这个比方')]),
 ('b4b', [PV('pair', zz=(1.03, 1.06)), DOC('agree', '这种时候', dip=1), DOC('noarg', '巴菲特说', dip=1)]),
 ('b5', [C('choc@252'), P('l_candy2', '那是一盒糖', zz=(1.02, 1.14)), C('super58@508', '有一家公司'), P('喜诗糖果/sees_hq', '它碰上了', zz=(1.02, 1.12)), C('choc@1311', '喜诗的有形', d=.5), C('choc@1064', '卖家却', d=.5), C('choc@1145.6', '芒格说，值', d=.5)]),
 ('b6', [C('choc@1406')]),
 ('@sot_lousy', [PN('munger', zz=(1.03, 1.06)), C('tx24@264', .575, d=.45), P('l_candy1', .76, zz=(1.14, 1.02), d=.45)]),
 ('b7', [C('choc@1350', d=.5), C('choc@1384', '而几十年里', d=.5)]),
 ('b8', [C('tx48@740'), C('tx24@225', '纺织厂赚了'), C('choc@1365', '糖果店赚了'), C('money47@364', '年年能拿', vx=.7), C('thrift1@746', '还有一样', d=.1)]),
 ('@sot_pricing', [C('choc@1236', d=.45), C('tx48@1068', .425, d=.45), C('choc@1242', .83, d=.5)]),
 ('b9', [C('choc@1272'), P('l_fr_newold', '一九七五年', zz=(1.02, 1.12), hy=.35), C('tx24@16', '五年以后'), C('valley@300', '巴菲特后来', d=.3, g=.7)]),
 ('b10', [C('choc@1330'), C('money47@320', '钱留在'), C('bf_night@4', '那么')]),

 ('@ch3', [C('thrift2@638', d=.4)]),
 ('c1', [P('GEICO/omaha_a', zz=(1.08, 1.2)), P('精密铸件/c_kiewit', '一九六七年初', zz=(1.02, 1.1), hy=.25), C('bank47@334.5', '走进', vx=.92), C('clock43@364', '十五分钟'), DOC('deal', '没有审计'), DOC('sign', '合同一页半')]),
 ('c2', [C('money47@374'), C('tx48@188', '一部分是头'), C('tx48@1484', '少压货'), C('boat@0.2', '坏船还是', d=.1, vz=1.9, vy=.95, vx=.5, hz=1.5, hy=1.0), C('choc@728', '只是他开始')]),
 ('c3', [C('lifeins@70'), C('selling@35!', '教会他的'), C('blinds@4', '讲了四个')]),
 ('c4', [C('lifeins@128'), C('bf_storm@8', '保险公司先收', d=.62, bl=.6), C('bf_sunw@20', '这笔钱不是', d=.6, bl=.5), C('bf_sunw@6', '一九七零年', d=.6, bl=.4)]),
 ('c5', [C('lifeins@264'), C('andrew@170', '保费收低'), C('office50@355', '所以伯克希尔'), C('bf_day@6', '截至二零', d=.45), C('thrift2@634', '等于别人', d=.2)]),
 ('c6', [C('lifeins@386'), C('choc@1379', '糖果店的'), C('cokeAR@444', '股票的分红'), P('BNSF/c_bnsf_grain', '后来还有', zz=(1.02, 1.1)), P('GEICO/omaha_b', '都汇到', zz=(1.02, 1.12)), C('money47@64', '各家公司的'), P('巴菲特与苹果/kiewit', '奥马哈那间', zz=(1.02, 1.14), hy=.3), C('thrift2@642', '下一块钱', d=.3)]),
 ('c7', [C('tx48@820'), C('tx48@1080', '总想再买'), C('mkt06@526', '巴菲特说过'), C('dynam1@630', '世界上就'), C('choc@992', '伯克希尔没有'), C('news50@890', '去买报纸', vy=.3, hz=1.05, hy=.2), C('lifeins@74', '买保险'), C('grail42@1081', '买铁路'), C('money47@458', '钱在自家')]),
 ('c8', [C('bank47@390'), C('money47@258', '那是一九六七年', d=.4), DOC('dream', '巴菲特说')]),
 ('c9', [C('tx48@516', d=.2), C('bank47@111.3', '送对了', vx=.93), C('valley@664', '送错了', d=.2), C('bf_traf@4', '那么'), C('bf_typ2@6', '答案')]),

 ('@ch4', [C('bf_typ3@7', d=.45)]),
 ('d1', [DOC('four'), C('bf_bulb@4', '将近五十年', g=.7)]),
 ('@sot_good', [('sot:good', None, {})]),
 ('d2', [C('bf_fog@18', d=.45)]),
 ('d3', [P('GEICO/omaha_signs', zz=(1.02, 1.12), hy=.3), PV('nfm_prop', '带着一份'), P('内布拉斯加家具城/st_tx_sofas', '老板是', zz=(1.02, 1.1)), P('内布拉斯加家具城/loc_ru1', '她没上过', zz=(1.1, 1.2)), P('内布拉斯加家具城/loc_ru2', '一句英语', zz=(1.1, 1.2)), P('内布拉斯加家具城/loc_sa_furn', '一九三七年', zz=(1.08, 1.18)), P('内布拉斯加家具城/st_tx_atrium', '到了一九八三年', zz=(1.02, 1.1))]),
 ('d4', [PV('nfm_sign'), C('money47@540.3', '巴菲特没有', g=.85), P('内布拉斯加家具城/st_tx_ext', '连房产', d=.35, zz=(1.02, 1.1)), C('bank47@432', '他后来写', bl=.6), C('midw@552', '这是一场', g=.8)]),
 ('d5', [C('tele46@525', d=.2), P('内布拉斯加家具城/c_west_omaha', '一九八九年', zz=(1.02, 1.2)), P('内布拉斯加家具城/st_tx_floor', '没多久就', zz=(1.02, 1.1)), P('内布拉斯加家具城/st_tx_washers', '这时候', zz=(1.02, 1.1))]),
 ('d6', [P('内布拉斯加家具城/c_nfm_tent', zz=(1.02, 1.12)), C('mj_note@8', '这一回'), PN('buffett10', '巴菲特说')]),
 ('d7', [C('bf_sunr@10', d=.2), C('plane65@500', '上世纪八十年代'), C('lifeins@453', '他在保险'), P('怡安/lloyds_in2', '公司却把', zz=(1.02, 1.12)), P('怡安/n_andrew', '三十年后', zz=(1.02, 1.12), d=.35)]),
 ('d8', [P('精密铸件/c_kiewit', zz=(1.32, 1.2), hy=.3), C('thrift2@14', '一家人把'), C('bank47@212', '想卖'), C('valley@158', '卖给同航'), C('bf_corp@1', '卖给收购基金'), C('money47@554', '过几年再'), C('thrift1@84', '巴菲特说')]),
 ('d9', [DOC('keep')]),
 ('d10', [C('mj_note@2'), P('伊斯卡/c_inserts', '写信的人', zz=(1.02, 1.14)), P('伊斯卡/c_facemill', '在这之前', zz=(1.02, 1.14)), DOC('ideal', '信里说'), P('伊斯卡/c_cnc_sparks', '第二年', d=.3, zz=(1.02, 1.12))]),
 ('d11', [C('bf_fog@5'), C('bank47@170', '钱，别人'), P('巴菲特与苹果/omaha_river', '这就是伯克希尔', zz=(1.02, 1.1))]),

 ('@ch5', [C('cokeAR@190', d=.45)]),
 ('e1', [C('thrift2@598'), P('巴菲特与可口可乐/coke_ad_1890s', '这样的生意', zz=(1.02, 1.08), hy=.3)]),
 ('e2', [P('巴菲特与可口可乐/evans_coke_shack_1935', zz=(1.02, 1.12)), C('cokeAR@404', '再拿到'), C('cokeAR@104', '此后五十二年'), C('cokeAR@542', '自己一股')]),
 ('e3', [C('money47@543'), C('mkt06@372', '有轨电车'), C('plow@1260', '造风车'), C('anth@274', '挖无烟煤'), C('tx48@964', '纺织厂'), C('super58@424', '还有发赠品'), C('bf_typ2@2', '他在信里')]),
 ('e4', [DOC('eyes'), C('choc@1293', '中间隔着')]),
 ('@sot_mcoke', [PN('munger', zz=(1.03, 1.06)), C('cokeAR@424', .45, d=.45), P('GEICO/coke', .74, zz=(1.02, 1.1), d=.5, hz=1.35, hx=.62)]),
 ('e5', [C('cokeAR@384'), C('cokeAR@458', '一共四亿股', d=.4), C('cokeAR@418', '二零二五年', d=.5), C('cokeAR@476', '相当于', d=.4)]),
 ('e6', [C('bf_dial@4'), C('choc@1160', '前半句', d=.2), C('tx48@828', '后半句', d=.3)]),
 ('e8', [C('cokeAR@410')]),
 ('@sot_attacks', [('sot:attacks', None, {})]),
 ('e7', [C('bf_sunpow@22', d=.2), C('super58@62', '也得讲价钱'), DOC('four', '一九七七年', sel=1), DOC('p92', '一九九二年'), DOC('p07', '到二零零七年'), C('bldhw@128', '绕了一大圈', d=.3)]),
 ('e9', [C('bf_corp@12', d=.3), P('l_wall', '这道题', zz=(1.02, 1.12), hy=.5, vx=.4, d=.3)]),

 ('@ch6', [C('class53@479', d=.45)]),
 ('f1', [C('cokeAR@112'), C('cokeAR@548', '伯克希尔一股', d=.45), DOC('bubble', '后来他承认')]),
 ('f2', [C('bf_corp@8'), P('怡安/lloyds_atrium', '买下一家', zz=(1.02, 1.12)), C('news50@914', '付出去的', d=.4), C('news50@440', '总股数', d=.5)]),
 ('f3', [C('bank47@496.3'), C('choc@1396', '喜诗糖果'), C('cokeAR@396', '可口可乐的'), P('GEICO/geico_car20', '还有一九九六年', zz=(1.02, 1.1)), C('rest46@612', '每一样都'), C('bf_waves@50', '而换回来', d=.3)]),
 ('f4', [C('bf_sunpow@8', d=.2), DOC('gave', '他写道')]),
 ('f5', [C('shoe2@342'), C('shoe2@538', '没过几年'), C('shoe2@400', '而付出去的', d=.5)]),
 ('f6', [DOC('soso'), C('bank47@428', '原来，价钱', d=.2, bl=.6), C('bank47@494.2', '你付出去的', d=.2)]),
 ('f7', [C('net95@175.7', hz=1.15, hx=.8, vz=1.05, vx=.6), C('bf_nyc@2', '标普', d=.45), P('GEICO/omaha_d', '伯克希尔的股价', d=.4, zz=(1.02, 1.1)), C('news50@870', '年底')]),
 ('f8', [DOC('dgrade'), C('net95@154.5', '不过，科技股', hz=1.12, hx=.9), C('voa_phone@151.2', '他也相信'), C('bf_fog@12', '只是看不出', d=.3)]),
 ('f9', [C('bf_traf@12'), P('GEICO/munger', '这个道理', zz=(1.02, 1.1), hy=.2, vy=.2)]),
 ('@sot_sexy', [('sot:sexy', None, {})]),
 ('f12', [C('bf_nyc2@3', d=.4), C('bf_nyc2@8', '同一天', d=.4), C('bf_storm@14', '泡沫就是', d=.2), C('bf_light@24', '从二零零零年', d=.5)]),
 ('f13', [P('伊斯卡/c_f_lehman_ts', zz=(1.02, 1.12), hy=.35), P('穆迪/c_nyse_floor', '许多老牌', zz=(1.02, 1.12), hy=.6), C('bank47@158', '伯克希尔手边'), C('bank47@184', '行情好'), C('bank47@166', '这时候', d=.4)]),
 ('f14', [P('精密铸件/c_blades', zz=(1.3, 1.42), hy=.2, vy=.2, g=.8), P('精密铸件/c_pour', '二零一六年', zz=(1.02, 1.12)), DOC('paid', '后来他又')]),

 ('@ch7', [C('bf_dock@10', d=.35)]),
 ('g1', [C('bf_bulb@42', g=.6), DOC('circle', '巴菲特说')]),
 ('g2', [C('bf_dock@3'), P('GEICO/geico_hq2', '自家的', zz=(1.02, 1.12)), C('voa_phone@26.5', '有人点一下'), C('voa_phone@68', '他看得见'), C('bf_day@20', '一犹豫'), P('内布拉斯加家具城/c_nfm_tent2', '二零一七年', zz=(1.02, 1.12))]),
 ('g3', [C('by_yuan@141.6'), C('voa_argonne@23', '李录又把', hz=1.34), C('voa_argonne@32.7', '公司的创始人'), C('by_yuan@160', '却要去'), C('bf_fog@16', '芒格说这是', d=.3), C('by_yuan@51', '后来车'), C('by_yuan@62', '芒格就改了')]),
 ('g4', [C('by_u8@50.5', d=.45), C('by_yuan@250', '到二零二二年', d=.5), PN('buffett10', '巴菲特说')]),
 ('g5', [P('巴菲特与苹果/apple_5th_displays', zz=(1.02, 1.12)), C('voa_phone@84', '先出手的'), P('巴菲特与苹果/iphone7', '巴菲特自己', zz=(1.02, 1.12)), C('voa_phone@164.5', '他看的不是'), C('voa_det14@150', '他打过')]),
 ('g6', [C('bf_star@44', d=.2), P('l_candy2', '一盒糖', zz=(1.2, 1.1)), C('cokeAR@408', '一瓶可乐'), P('巴菲特与苹果/iphone11', '一部手机', zz=(1.02, 1.1)), C('bf_sunw@10', '圈子变大', d=.2)]),
 ('g7', [P('巴菲特与苹果/apple_park_aerial', d=.45, zz=(1.02, 1.1)), P('巴菲特与苹果/apple_park_dusk', '后来它卖掉', d=.4, zz=(1.02, 1.12)), C('voa_phone@37', '二零二五年'), PV(B3 + 'buffett15', '那一年')]),
 ('g8', [C('choc@256'), C('by_u8@62.5', '比亚迪'), P('巴菲特与苹果/apple_5th_2006', '苹果，是', zz=(1.02, 1.1)), C('bank47@440', '一个人看得懂'), C('bf_sunr@16', '他的圈子', d=.3)]),
 ('g9', [C('bf_sunr@4', sp=1.5)]),

 ('@ch8', [C('bf_typ3@14', d=.45)]),
 ('i1', [DOC('perf'), C('harv55@190', '只看一年')]),
 ('@sot_trick', [('sot:trick', None, {})]),
 ('i1b', [C('bf_star@36', d=.05, g=1.9)]),
 ('i2', [C('bf_waves@14', d=.5)]),
 ('i3', [P('l_nyse', d=.6, zz=(1.02, 1.1), hy=.6), C('bf_epic@20', '从一九九九年', d=.6)]),
 ('i4', [C('thrift1@518'), C('bf_waves@6', '钱多到'), DOC('past99', '这一点')]),
 ('i5', [C('bf_waves@20', d=.6), C('train55@168', '能拿到')]),
 ('i6', [C('bf_typ3@30'), C('garden@200', '多数决定'), C('harv55@639', '真正好的'), DOC('weeds', '鲜花开了')]),
 ('i7', [C('harv55@142'), P('BNSF/c_bnsf_winter', '反过来', zz=(1.02, 1.1)), P('l_capitol', '一九六五年', d=.35, zz=(1.02, 1.08), hy=.35), P('巴菲特与苹果/treasury', '二零二四年', d=.35, zz=(1.02, 1.1), hy=.35)]),
 ('i8', [P('l_nb_out2', zz=(1.02, 1.12), hy=.5), C('tx24@342', '是当年赌', d=.3), PV(B3 + 'buffett10', '巴菲特自己'), P('精密铸件/c_kiewit', '一九六七年', zz=(1.1, 1.02), hy=.25), C('tx24@326', '他却把它', d=.45), C('thrift2@632', '这么好的', d=.45), DOC('cost', '这成了'), DOC('strangers', '等于把', dip=1)]),
 ('i9', [P('l_nb_mule', zz=(1.02, 1.12)), C('tx24@346', '纺织厂从来'), C('choc@722', '后来的伯克希尔'), P('BNSF/c_bnsf_im2', '放到更好', zz=(1.02, 1.1)), P('BNSF/c_bnsf_coal2', '一年一年', zz=(1.02, 1.1))]),
 ('i10', [C('metro@27'), C('voa_phone@132', '伯克希尔的有些'), C('bank47@172', '保险客户'), C('bank47@186.5', '主动找'), C('bf_wint@4', '照着他')]),
 ('i11', [C('credit@201.1'), C('class53@362', '没有工夫'), DOC('will', '二零一三年')]),
 ('i12', [C('bf_wind@4'), C('valley@888', '借了钱'), DOC('mad', '为了那些')]),
 ('i13', [C('bf_storm@30'), C('thrift2@626', '下一块钱', d=.3)]),

 ('@ch9', [C('bf_dock@14', d=.4)]),
 ('j1', [P('台积电/c_bh2025_stage', zz=(1.12, 1.02)), C('bf_leaf@4', '现在两个人')]),
 ('j2', [PN('munger', bw=1), DOC('bro', '巴菲特说'), C('bf_leaf@10', '一九六五年那句'), DOC('never', '可后来'), C('bf_dock@18', '这样一个人', d=.2)]),
 ('j3', [P('谷歌/brk_meeting_2025', zz=(1.02, 1.12)), PV('怡安/abel', '该由阿贝尔'), C('bf_pow@0.3', '阿贝尔是跟着'), C('bf_meter@2', '一九九九年')]),
 ('j3b', [C('bf_sunpow@14'), C('bf_storm@24', '哪些风险'), P('GEICO/agm25', '后来，股东大会', zz=(1.02, 1.1), hy=.5), PV('怡安/abel', '他讲的', zz=(1.04, 1.07))]),
 ('j4', [C('bf_typ3@2'), DOC('abel', '头两条'), DOC('four', '一九七七年', sel=2)]),
 ('j5', [C('fl_tok@4'), DOC('sign', '一九六七年'), C('bf_day@14', '现在', d=.5)]),
 ('j6', [C('bf_circ@4', d=.12), C('voa_phone@75', '最早买谷歌'), C('bank47@408', '那么现在', d=.2, bl=.7), PV('怡安/abel', '说到接班', zz=(1.03, 1.06))]),
 ('@sot_decider', [('sot:decider', None, {})]),
 ('j7', [C('bf_dial@6.8')]),
 ('j8', [P('内布拉斯加家具城/c_omaha_harrah', zz=(1.02, 1.12)), C('news50@952', '他在信里'), DOC('policy', '他打了个')]),
 ('j9', [P('伊斯卡/c_g_omaha_snow', zz=(1.02, 1.12))]),
 ('j10', [C('bank47@274', vx=1.0), C('bf_sunr@26', '轮到他自己', d=.3), C('harv55@196', '从二零零六年'), C('iadoc@63', '按他的安排'), C('class53@440', '由三个'), DOC('give34', '最晚到')]),
 ('j11', [C('bf_leaf@16'), DOC('veil', '有他写的'), DOC('passed', '两个星期以后', dip=1), C('bf_star@42', '下一块钱', d=.05, g=1.9)]),

 ('@ch10', [C('train55@142.6', d=.45)]),
 ('k5', [DOC('veil', sel=1), C('grail42@1301', '要听懂它')]),
 ('k6', [P('GEICO/columbia_lib', zz=(1.02, 1.12), hy=.45), C('campus42@427', '他查到'), P('GEICO/geico1976', '这家公司叫', zz=(1.02, 1.12), hy=.4), C('train55@212', '一月的'), P('GEICO/union_st', '去了华盛顿', zz=(1.02, 1.12)), C('selling@37', '大楼锁着')]),
 ('@sot_davy', [P('怡安/doj_hall', zz=(1.02, 1.14), d=.35, bw=1), C('office50@198', .30, d=.3), C('bf_bulb@20', .55, d=.35), C('bf_bulb@40', .78, d=.35)]),
 ('k7', [P('article_head_h' if HZ else 'GEICO/article_head_v', zz=(1.0, 1.06)), C('selling@38.5!', '敲门的学生'), C('campus42@381', '除了上过'), C('blinds@9', '换作别人')]),
 ('k8', [C('mj_books@8'), DOC('deal', '一九六七年'), C('net95@65.3', '到了上世纪', hz=1.12, hx=.9), P('GEICO/geico_hq', '当年锁着', zz=(1.1, 1.0))]),
 ('k8b', [C('blinds@18'), DOC('appt', '最后')]),
 ('k9', [C('mj_books@14'), DOC('davy', '一九五一年'), DOC('ontheir', '这一回', dip=1)]),
 ('k10', [C('bf_storm@4'), C('thrift2@643', '钱，是巴菲特', d=.3), C('bf_bulb@14', '保险，是', d=.3), C('tele46@528', '图纸，是', d=.2)]),
 ('k11', [DOC('veil', sel=2), DOC('kword', '善意不花'), C('daff@2', '它会复利', sp=2, d=.25)]),
 ('k12a', [C('mj_books@11.5'), DOC('both', '写到那四个')]),
 ('k12', [C('bf_match@22'), DOC('teach', '他和芒格'), C('class53@259', '正因为这样')]),
 ('k12b', [P('巴菲特与苹果/buffett_ku', zz=(1.02, 1.06), hy=.2, hz=1.18, hx=0.0), DOC('stud', '加起来'), P('巴菲特与苹果/buffett_osu2', '还差不多', zz=(1.02, 1.06), hy=.3), C('campus42@765.2', '当年敲门'), P('巴菲特与苹果/buffett_pitch', '他选的词', zz=(1.02, 1.08), hy=.04, dip=1) if HZ else P('pitchn_v', '他选的词', z=1.0, zz=(1, 1.04), vy=.3, dip=1)]),
 ('k13', [DOC('less'), P('l_nb_home', '一个人丢了', zz=(1.02, 1.12), d=.3), P('GEICO/union_st', '一九五一年', zz=(1.14, 1.04), hy=.6), C('bf_bulb@30', '送给一个', d=.35)]),
 ('k14', [DOC('kword')]),
 ('k15', [C('thrift1@374'), C('mj_note@11.5', '去感谢'), DOC('better', '他还说')]),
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
            if x[0].startswith('sot:'): o['sync'] = SEG['sot_' + x[0][4:]]['start'] - SEG['sot_' + x[0][4:]].get('lead', 0)
            o['id'] = i; starts.append((t, x[0], o))
    starts.sort(key=lambda z: z[0])
    for k, (t, r, o) in enumerate(starts[:-1]):                  # 原声一放完就切走，不让人物定格；attacks 那段源片尾部自带淡出，早 0.35 秒切
        if r.startswith('sot:'): e = o['sync'] + SEG['sot_' + r[4:]]['len'] - (.38 if r == 'sot:attacks' else .12); starts[k + 1] = (min(starts[k + 1][0], e),) + starts[k + 1][1:]
    return [(t, starts[k + 1][0] if k + 1 < len(starts) else TOTAL, r, o) for k, (t, r, o) in enumerate(starts)]


def need():
    """每条素材需要的时长（含叠化余量）"""
    n = {}
    for a, b, r, o in cut_list(): n[r] = max(n.get(r, 0), (b - a) * o.get('sp', 1) + 0.6)
    return n


if __name__ == '__main__': 
    print(problems()); print(len(all_refs()), 'refs'); L = cut_list(); print(len(L), '个镜头，平均', round(TOTAL / len(L), 2), '秒'); from collections import Counter; print('重复', [k for k, v in Counter(r for _, _, r, _ in L).items() if v > 1]); print('过长', [(o['id'], r, round(b - a, 1)) for a, b, r, o in L if b - a > 7]); print('过短', [(o['id'], r, round(b - a, 1)) for a, b, r, o in L if b - a < 1.1])
