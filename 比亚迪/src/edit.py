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
def DOC(n, w=None): return ('i:doc_' + n + ('' if HZ else '_v'), w, dict(z=1.0, zz=(1, 1)))
def P(n, w=None, **o): return ('i:' + n, w, o)
def C(n, w=None, **o): return (n, w, o)
def PV(n, w=None, **o): return ('i:' + n + ('_h' if HZ else 'n_v' if n in ('buffett10', 'buffett15', 'munger') else '_v'), w, dict(z=1.0, zz=(1, 1.03), **o))      # 人像让到一侧的底图（make_portrait.py）
D = lambda a, b=None: (b if b is not None else a) if HZ else a
V = [
 ('@0', [C('voa_argonne@42')]),
 ('h1', [C('mj_board@10', '一家做手机'), C('pd_dawn@470', '要买下'), C('pd_dawn@512', '在这之前')]),
 ('h2', [C('bf_epic@8', d=.35), C('voa_newyear@70', '创始人'), C('dl_dial@6!', '就接到'), C('tl_city@1', '你要是不放弃', d=.15)]),
 ('h3', [PV('munger'), C('pd_road2@996', '他晚年', d=.5, bl=.4), C('pd_autol@855', '可王传福')]),
 ('h4', [C('by_yuan@160'), P('巴菲特与苹果/kiewit', '二零零八年', hy=.3, zz=(1.02, 1.12)), C('by_u8@62.5', '到二零二二年'), C('by_yuan@250', '芒格说', d=.35)]),
 ('h5', [C('bf_sunpow@6', sp=2.5, d=.2), C('bf_storm@22', '到二零二五年', d=.3)]),
 ('h6', [C('pd_road2@1012', d=.35, bl=.25), C('by_yuan@62', '后来为什么', d=.3), P('台积电/c_bh2025_stage', '这笔投资', d=.35, zz=(1.02, 1.12)), C('bf_moon@4', '最后又为什么', d=.1)]),
 ('@title', [P('怡安/n_shenzhen', zz=(1.05, 1.22), vx=.62, vy=.6, hy=.55)]),
 ('@ch1', [C('pd_china72@400', d=.52)]),
 ('c1a', [C('pd_china72@351'), C('pd_china72@371', '兄弟姐妹'), C('pd_china72@450', '他十几岁'), C('gl_book@2!', '是哥哥')]),
 ('c1b', [C('pd_china72@48.6!'), C('dl_24@558', '研究总院'), C('dl_24@547', '毕业留了'), P('怡安/n_shenzhen2', '一九九三年', zz=(1.0, 1.15), vx=.25, hx=0, hy=.72, hz=2.08), C('voa_argonne@23', '当一家电池', hz=1.17)]),
 ('c1c', [C('nw_cr10@70', d=.45, bl=.6), C('voa_argonne@10', '这种电池'), P('台积电/c_tokyo', '大部分靠', zz=(1.02, 1.14), hy=.35), C('nc_drive@35', '王传福觉得')]),
 ('c1d', [C('nw_jlc@316'), C('nw_cr10@1030', '用表哥'), C('nw_cr10@1421.5!', '拉起一支', d=.5, bl=.5), C('by_yuan@352', '这家公司')]),
 ('c1e', [C('voa_argonne@2.2'), C('voa_argonne@4.4', '最省事的'), C('nw_jlc@436', '可他买不起'), C('nw_jlc@500', '他就把整条', d=.55, bl=.6), C('nw_cr10@1450', '改用人来做'), C('voa_argonne@27.2!', '再配上自己'), C('nw_cre@230', '按他的说法'), C('voa_argonne@8.5!', '做出来的')]),
 ('c1f', [C('nw_cr10@1270'), C('voa_argonne@77', '该花的'), C('bf_meter@10', '公司买过'), C('dl_24@565', '电池的毛病'), C('nw_jlc@452', '摩托罗拉', d=.35)]),
 ('c1g', [C('fl_tolo@14', sp=3), C('nw_cr10@1130', '这一年'), C('nw_cr10@1101!', '请记住他'), C('pd_junk@114', '就拆开'), C('pd_junk@462', '弄懂'), C('nw_jlc@840', '再自己做'), C('by_yuan@768', '后面的故事')]),
 ('@ch2', [C('bf_waves@6', d=.35)]),
 ('c2a', [C('bf_waves2@20'), C('fl_nyc@8', '有一个人', vx=.12), C('bf_nyc@1', '他叫李录', d=.15), P('穆迪/c_nyse_floor', '在美国做', zz=(1.02, 1.12), hy=.6)]),
 ('c2b', [C('pd_china72@130'), P('GEICO/columbia', '后来到哥伦比亚', zz=(1.02, 1.12)), P('GEICO/columbia_lib', '在那里', zz=(1.02, 1.14), hy=.45), PV('buffett10', '巴菲特的一场'), C('bf_corp@3', '从此走上'), C('bf_nyc2@3', '一九九七年')]),
 ('c2c', [C('gl_book2@0.5!', '他在一本'), P('巴菲特与苹果/flip_moto', '有一家中国', vy=.35, hy=.3, zz=(1.02, 1.12)), C('fl_tolo@44', '二零零二年', sp=2), P('怡安/aon_skyline', '李录查到', zz=(1.02, 1.12)), C('dl_dial@821', '就直接把')]),
 ('c2d', [C('pdx_take@6'), C('pd_eng@88', '两个人约在'), C('dl_24@256', '原本只打算'), C('bf_pow@1', '结果一谈', sp=3.2)]),
 ('c2e', [C('dl_24@6'), C('pd_styl@371', '遇到难题'), C('pd_styl@399', '再用工程师'), C('nw_cr10@66', '他也肯'), C('nw_jlc@860', '他拿出自己', d=.55, bl=.5), C('pd_autol@1053', '分给了', d=.35)]),
 ('c2f', [C('mj_note@2'), C('voa_argonne@6.3', '那时候')]),
 ('@ch3', [C('pd_hpark@396', d=.5)]),
 ('c3a', [C('pd_road2@920'), C('gl_xian@0.5!', '二零零三年'), C('gl_xian2@0.5!', '买下西安'), C('bf_epic@18', '开场说到', d=.25)]),
 ('c3b', [C('voa_detroit@4'), C('pd_autol@765', '造车又费钱'), C('voa_detroit@54', '厂房'), C('dl_mh2@125', '模具'), C('voa_shop@154', '销售网'), C('by_yuan@1000', '有投资者', d=.45, bl=.3), C('bf_match@6', '这是拉着', d=.2)]),
 ('c3c', [C('pd_styl@183.2!'), C('dl_24@102', '中国煤多'), C('voa_carpool@42', '汽车一旦'), C('dl_24@354', '石油就得'), C('pd_ford@156', '跟在外国'), C('voa_argonne@80', '可电池'), C('voa_ev@147', '所以他认定'), C('voa_ev@166', '出路是'), C('pd_dawn@357', '先学会造'), C('voa_argonne@131', '等电池成熟'), C('voa_nyshow@80', '再把电池')]),
 ('c3d', [C('mj_note@14'), C('pd_hpark@470', '他也说'), C('pd_hpark@502', '倒下的'), C('bf_wint@10', '不过'), C('pd_styl@388.6!', '只关心'), C('bf_storm@5', '后来股价')]),
 ('c3e', [C('dl_tg@78'), PV('munger', '芒格是伯克希尔'), P('BNSF/c_munger', '和巴菲特搭档', d=.12, hx=.0, hz=1.3, hy=.14, vy=.1, zz=(1.02, 1.08)), C('bf_coffee@12', '李录把自己'), C('mj_notebook@110', '芒格逐一')]),
 ('c3f', [C('bf_sunw@20'), C('nw_cre@216!', '芒格没见过'), C('mj_notebook@140', '可他提的'), C('mj_books@3', '李录多年')]),
 ('c3g', [C('pd_eng@136'), C('fl_nyc@118', '和华尔街'), C('bf_lay@3', '我愿意'), C('bf_corp@15', '二零零四年初'), C('dl_dial@654', '芒格家前后', d=.65, bl=.9), C('voa_lux@6', '这只基金', d=.4, bl=.3), C('bf_fog@8', '芒格家的钱', d=.4, bl=.3)]),
 ('c3h', [C('bf_fallc@10', d=.45, bl=.8), PV('munger', '二零二三年', d=.25), C('bf_dial@2', '按他的记忆'), C('dl_24@630', '毕竟隔了'), C('pd_ford@148', '可他的态度'), C('dl_mh2@308', '造车，太难')]),
 ('c3i', [C('pd_road2@622'), C('pd_styl@567', '第一款车'), C('pd_styl@710', '请经销商'), C('dl_mh2@110', '光是模具'), C('bf_star@40', '王传福想了', sp=2), C('pd_hpark@335', '把这款车')]),
 ('c3j', [C('pd_junk@270'), C('pd_junk@372', '让工程师'), C('pd_junk@354', '装了拆'), C('voa_shop@126', '一开始'), C('by_yuan@1018', '他就拿起', d=.15), C('voa_shop@92.6', '现在')]),
 ('c3k', [C('voa_carpool@40'), C('voa_carpool@155', '十四个月'), C('voa_carpool@3', '到二零零九年'), C('voa_detroit@152', '在这片'), C('by_yuan@1032', '王传福站住')]),
 ('@ch4', [C('bf_sunr@6', sp=3, d=.42)]),
 ('c4a', [C('nw_cre@486'), C('nw_cr10@1423', '一家没多少'), C('voa_argonne@18', '先把充电'), C('pd_dawn@420', '又从零')]),
 ('c4b', [P('巴菲特与苹果/omaha_river', zz=(1.02, 1.12)), P('怡安/buffett10_h' if HZ else '怡安/buffett10_v', '他想让', z=1.0, zz=(1, 1.03)), C('bf_circ@3', '芒格自己'), P('台积电/c_wafer_ff', '那就是', zz=(1.05, 1.18))]),
 ('c4c', [C('voa_carpool@95'), C('pd_ford@84', '芒格第一次'), C('pd_road2@1048', '巴菲特说，我回去'), C('pd_edison@872', '第二次'), C('pd_edison@808', '巴菲特只觉得'), P('GEICO/agm15', '第三次', vx=.80, vy=.35, vz=1.35, hx=.95, hy=.30, hz=1.6, zz=(1.0, 1.06)), D(P('GEICO/agm15', '巴菲特说，那咱们', vx=.17, vy=.6, hx=.0, hy=.45, hz=1.3, zz=(1.02, 1.12)), PV('agm15l', '巴菲特说，那咱们'))]),
 ('c4d', [PV('munger'), C('pdx_take@62', '就鼓动'), C('bf_sunpow@2', '索科尔是', d=.1), C('nw_cre@260', '看完回来'), C('nw_cr10@1325', '他对巴菲特', d=.4, bl=.8)]),
 ('c4e', [C('bf_traf@5'), C('bf_fog@14', '比亚迪的股价', d=.4, bl=.4), C('by_yuan@970', '公司要继续'), P('精密铸件/c_omaha_harrah', '也需要一位', zz=(1.02, 1.12), vx=.42, hy=.35), C('voa_ev@113.05!', '来替它的')]),
 ('c4f', [C('bf_corp@8', d=.45, bl=.5), PV('buffett15', '巴菲特听了')]),
 ('c4g', [P('BNSF/c_lehman', zz=(1.02, 1.12)), P('伊斯卡/c_f_lehman_ts', '全球股市', zz=(1.02, 1.12), hy=.7), P('精密铸件/c_kiewit', '就在这时候', zz=(1.02, 1.12), hy=.3), C('pd_edison@456', '由中美能源', d=.55, bl=.7), C('nw_jlc@628', '认购比亚迪', d=.55, bl=.5), C('bf_sunr@1', '消息公布', d=.4)]),
 ('c4h', [P('GEICO/agm25b', zz=(1.02, 1.12)), P('GEICO/agm25', '巴菲特把', zz=(1.02, 1.16), hy=.3), PV('munger', '芒格说', d=.25)]),
 ('c4i', [C('tl_ru@2', d=.3, bl=.5), C('bf_sunw@40', '二零零八年', d=.3, bl=.5), C('bf_storm@14', '这里头', d=.3, bl=.5)]),
 ('c4j', [PV('buffett15', '巴菲特把功劳'), PV('munger', '这么多年'), C('by_yuan@782', '一次是'), P('GEICO/costco_ext', '另一次', zz=(1.02, 1.12)), P('GEICO/costco', '他说，这两家', zz=(1.02, 1.12))]),
 ('@ch5', [C('pd_coney@455', d=.55)]),
 ('c5a', [C('pd_coney@435'), C('pd_coney@462', '二零零九年', d=.45, bl=.2)]),
 ('c5b', [C('nw_ebike@248'), PV('buffett10', '巴菲特、芒格'), C('nw_cre@242!', '去看比亚迪'), C('voa_lux@34', '李录也在'), PV('munger', '八十六岁'), C('voa_ev@146', '巴菲特回头'), C('voa_ev@94', '查理')]),
 ('c5c', [C('by_yuan@982'), C('bf_day@8', '芒格后来', d=.45, bl=.6), C('voa_shop@162', '经销商接连'), C('fl_tolo@25', '二零一一年'), C('pd_autol@621', '说当年')]),
 ('c5d', [C('pd_coney@163', d=.35), C('pd_coney@497', '跌掉了', d=.45), C('bf_waves2@35', '二零一二年', d=.35)]),
 ('c5e', [P('巴菲特与苹果/omaha_2026', d=.3, zz=(1.02, 1.12)), C('bf_waves2@50', '从最高点', d=.35), C('fl_tok@20', '不过', d=.5, bl=.4), P('伊斯卡/c_g_omaha_snow', '当初买得', zz=(1.02, 1.12))]),
 ('c5f', [C('bf_light@24', d=.2), C('bf_typ2@6', '市场上到处'), C('bf_fog@3', '结果两边'), C('bf_sunr@48', '李录后来')]),
 ('c5g', [C('bf_wind@8'), C('bf_wint@50', '有十年时间', d=.45, bl=.4), C('bf_day@20', '被人笑话'), C('voa_carpool@161', '二零一九年', d=.2, vx=.95, vy=1), C('bf_leaf@10', '他说，公司'), C('voa_newyear@80', '后来在台上')]),
 ('c5h', [C('voa_shop@142'), C('voa_wash@62', '发动机'), C('pd_lever@430', '变速箱'), C('voa_nyshow18@126', '插电混动', vz=1.22, vy=1, hz=1.22, hy=1), C('voa_bus@52', '城市里的'), C('voa_bus@83', '一样接一样'), C('bf_dock@8', '种子')]),
 ('@ch6', [C('bf_sunr@20', sp=2, d=.45)]),
 ('c6a', [C('nw_test@506'), C('voa_fuyao@176', '比亚迪用'), C('nw_jlc@329!', '后来一天'), C('voa_argonne@56', '同一年', d=.6, bl=.9), C('by_u8@118.1!', '第二年')]),
 ('c6b', [C('voa_ev@149!'), C('voa_ev@28', '只造纯电动'), C('nw_ebike@290', '这一年', d=.55, bl=.5), C('bf_lay@14', '到二零二四年', d=.55, bl=.5)]),
 ('c6c', [C('by_dolphin@52', d=.35), C('bf_traf@14', '特斯拉是', d=.5, bl=.3), C('by_yuan@634', '按全年算')]),
 ('c6d', [C('by_u8@99'), C('pd_autol@585', '还是电池厂'), C('voa_lux@122', '早在'), C('voa_ev@115.7!', '芒格说起', d=.55, bl=.25), C('voa_fuyao@6', '除了玻璃'), C('by_u8@117', '和橡胶'), C('nw_jlc@772', '差不多样样', d=.3)]),
 ('c6e', [C('by_yuan@712'), C('by_yuan@543', '发现大约', d=.5, bl=.5), C('pd_autol@657', '瑞银估计', d=.55, bl=.5)]),
 ('c6f', [C('mj_books@6'), C('dl_24@594', '降价'), C('pd_autol@477', '成本真的'), P('GEICO/nfm', '内布拉斯加', zz=(1.02, 1.2))]),
 ('c6g', [C('nw_jlc@354'), C('voa_argonne@140!', '从第一块'), C('pd_autol@1071', '到二零二四年'), C('pd_autol@751', '手下有'), C('voa_wash@72', '连大车企'), C('voa_wash@120.9!', '丰田在中国'), C('voa_argonne@33.8', '用的就是')]),
 ('c6h', [C('bf_dial@6'), C('mj_note@9', '德国基尔'), C('tl_gz@24', '比亚迪拿到', d=.5, bl=.5), C('voa_lux@87.8!', '这还没算')]),
 ('c6i', [C('bf_waves@40', d=.2), C('by_u8@50', '二零二五年', d=.55, bl=.5), C('by_atto@9', '那年五月'), C('voa_lux@0.2!', '几天之内')]),
 ('c6j', [C('voa_carpool@156'), C('voa_lux@123.3!', '吉利的月'), C('bf_nyc2@7', '这一年的', d=.55, bl=.5), C('by_atto@376', '好在海外', d=.3), C('by_u8@57', '总数只比')]),
 ('c6k', [C('by_u8@135'), C('pd_dawn@440', '可在汽车'), C('pd_dawn@497', '去年的'), C('pd_road2@1036', '每一年')]),
 ('@ch7', [C('bf_dock@14', d=.35)]),
 ('c7a', [P('GEICO/kiewit', d=.15, hy=.35, zz=(1.02, 1.12)), C('fl_tolo@38', '每股均价', d=.4, bl=.3)]),
 ('c7b', [C('fl_tok@44', d=.55, bl=.5), C('bf_sunpow@24', '按规定', d=.4, bl=.3), C('dl_dial@594', '直到'), C('mj_books@9', '外界才'), C('bf_star@20', '早在三月底', d=.2)]),
 ('c7c', [PV('munger', bw=1), C('bf_leaf@45', '那时候')]),
 ('c7d', [C('bf_fog@19'), C('bf_corp@25', '能找到的', d=.45)]),
 ('c7e', [C('bf_waves@60', d=.4, bl=.6)]),
 ('c7f', [C('by_yuan@71'), PV('buffett15', '可他又说', d=.3)]),
 ('c7g', [P('台积电/c_bh2025', zz=(1.02, 1.12)), C('voa_carpool@136', '说这门生意'), P('巴菲特与苹果/apple_5th', '苹果会在', zz=(1.02, 1.12)), C('bf_night@2', '那些汽车公司')]),
 ('c7h', [P('台积电/c_fab18', zz=(1.02, 1.12)), P('台积电/c_fab14b', '他卖掉', d=.35, zz=(1.02, 1.12)), C('bf_moon@6', '可说到比亚迪', d=.35, bl=.5)]),
 ('c7i', [C('bf_nyc@4', d=.45, bl=.4), C('bf_epic@24', '从三月底', d=.5, bl=.4)]),
 ('c7j', [C('mj_round@40'), C('bf_sunw@6', '但他在'), C('pd_eng@88', '同一家公司', d=.15), C('bf_lay@20', '各有各的')]),
 ('@ch8', [C('tl_ru@14', sp=1.5, d=.3)]),
 ('c8a', [C('voa_detroit@60'), C('by_u8@85', '后来为什么'), C('pd_road2@1045', '车造出来了'), C('by_yuan@1052', '也卖起来'), PV('munger', '后来他还'), C('fl_nyc@104', '能承认', sp=2)]),
 ('c8b', [C('bf_match@30', d=.4, bl=.5), C('pd_autol@531', '可他也说'), C('voa_argonne@125.5', '王传福敢'), C('pd_junk@378', '汽车也好'), C('nw_cr10@1205', '他都带着'), C('by_yuan@958', '没有这份')]),
 ('c8c', [P('伊斯卡/c_g_omaha_snow', d=.45, bl=.2, zz=(1.12, 1.02)), C('bf_storm@26', '为什么又走', d=.4, bl=.4), C('bf_night@7', '而那些汽车')]),
 ('c8d', [D(P('GEICO/buffett15', vx=.5, y=.2, bw=1, zz=(1.02, 1.08)), PV('buffett15', bw=1)), C('by_yuan@128.1!', '第二天', dip=1), C('bf_sunw@55', '当年把这家', d=.4, bl=.4)]),
 ('c8e', [C('pd_eng@152'), C('nc_drive@40', '李录看准'), C('bf_dock@18', '可一笔投资', d=.45, bl=.6), C('bf_sunr@10', '第一个问题', d=.1), C('bf_sunr@62', '第二个问题', d=.1)]),
 ('p1', [C('bf_sunpow@12', d=.1), C('dl_24@126', '是中美能源'), PV('abel', '当时它的')]),
 ('p2', [P('巴菲特与可口可乐/coke_ad_1890s', zz=(1.02, 1.08), hy=.3), P('喜诗糖果/sees_hq', .13, zz=(1.02, 1.08)), P('GEICO/geico_hq', .24, zz=(1.02, 1.08)), P('GEICO/costco_ext', .35, hx=.4, zz=(1.12, 1.04)), P('BNSF/c_bnsf_im', .46, zz=(1.02, 1.08)), P('巴菲特与苹果/apple_park_aerial', .57, zz=(1.02, 1.08)), P('巴菲特与苹果/omaha_2026', '自己的护城河', zz=(1.12, 1.02))]),
 ('p3', [P('精密铸件/c_kiewit', hy=.25, zz=(1.05, 1.12))]),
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
