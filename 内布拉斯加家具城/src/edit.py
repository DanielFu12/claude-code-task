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
    f = f'i:doc_{n}' + ('' if HZ else '_v')
    return (f, w, dict(dict(zz=(1.0, 1.0), z=1.0, dip=1), **o))
def NF(n, w=None, **o): return (f'r:内布拉斯加家具城/work_clips/{n}.mp4@0', w, o)
MAP = dict(bl=1, d=.5)      # 地图、整幅图表的底图：虚化压暗
Q, Q2 = dict(d=.35), dict(d=.5)      # 图表底图
E7 = E_('g7') + .9          # 最后一句说完，乐曲放开时切到奥马哈航拍
V = [
 # ---- 开场
 ('@0', [AO('omaha_fly_126', None)]),
 ('h1', [PB('10', '巴菲特带着'), DOC('prop', '一封信')]),
 ('h2', [DOC('rose'), P('loc_ru2', '一个从俄国', zz=(1.12, 1.2)), P('loc_ru3', '一天学', zz=(1.12, 1.2)), C('shopf@190', '却把一家'), P('c_nfm_kc', '店名叫', zz=(1.05, 1.15))]),
 ('h3', [BK('bf_typ3_14'), P('c_kiewit', '自己的公司', zz=(1.03, 1.1), y=.3), DOC('prop', '一直很钦佩')]),
 ('h4', [DOC('rose')]),
 ('h5', [GE('lifeins_310'), C('fork@474', '再把库存'), C('merch2@180', '顾客的欠账'), BK('office50_355', '房产的产权'), PB('15', '这些，巴菲特'), C('shopf@226', 'B 太太把店里'), C('fork@390', '保证都是'), BK('bank47_428', '巴菲特信了')]),
 ('h6', [DOC('pay')]),
 ('h7', [BK('bf_storm_8'), C('aml@187', '离开了', vx=.85), C('shopf@136', '更没想到', vx=1.0), C('shopf@792', '和家具城抢')]),
 ('h8', [PB('05')]),
 ('h9', [BK('mj_note_2'), NF('cnbc_two1', '二零二六')]),
 ('@sot_good', [BK('sot_good_' + ('h' if HZ else 'v'), None)]),
 ('h10', [C('shopf@75'), BK('bank47_432', '一个合适'), C('m34138@.7', '一个对的', zz=(1.25, 1.35), x=.5, y=.55), P('c_nfm_kc', '这三条', zz=(1.15, 1.25)), P('loc_ru1', '先从人', zz=(1.12, 1.2))]),
 ('@title', [C('aml@89')]),
 # ---- 第一章
 ('@ch1', [C('immi@30', None, d=.4)]),
 ('a1', [P('loc_ru3', None, zz=(1.2, 1.3)), P('loc_ru2', '那里当时', zz=(1.25, 1.35), y=.7), C('immi@277', '一九一四年', hy=0.0, vy=0.0, vz=1.3), BK('money47_346', '手里的钱'), C('immi@604', '丈夫只好'), C('aef@87', '没过几个月'), C('aef@14', '夫妻俩')]),
 ('a2', [C('aef@1402'), C('aef@1440', '西边在打仗'), C('aef@1412', '只能一路', **MAP)]),
 ('a3', [C('aef@354'), C('aef@374', '母亲当时'), GE('bigtrain_95', '也没有车票'), C('aef@382', '大多数时候'), C('aef@758', '到了俄国'), C('aef@1418', '硬是说服')]),
 ('a4', [C('aef@988', None, **MAP), BK('grail42_1301', '又换火车'), P('loc_omaha1915', '两年后', zz=(1.08, 1.16)), PB('10', '这座城市')]),
 ('a5', [C('immi@440'), P('loc_omaha_a', '到了奥马哈', zz=(1.15, 1.25)), C('dollar@32', '丈夫开的', bw=1), C('immi@562', '后来大女儿'), BK('mj_note_11', '都把白天')]),
 ('a6', [P('loc_resid', None, zz=(1.08, 1.16)), P('伊斯卡/c_g_omaha_snow', '有一天', zz=(1.05, 1.12)), P('loc_omaha_e', '上门去收', zz=(1.15, 1.25)), BY('bf_coffee_12', '那家的太太', dip=1), PB('m', '这位太太'), P('伯克希尔/pair_' + ('h' if HZ else 'v'), '许多年以后', zz=(1.0, 1.04), z=1.0)]),
 ('a7', [BK('money47_358'), BK('money47_333.6', '一共攒下'), P('loc_loans', '一九三七', zz=(1.25, 1.4), x=.2, y=.12), P('loc_sa_furn', '卖起了家具', zz=(1.1, 1.2)), C('midw1@712', '用的是整个'), P('loc_omaha_signs', '叫内布拉斯加', zz=(1.12, 1.2))]),
 ('a8', [PB('05'), BK('money47_320', '手里只有'), P('loc_chanute', '地段没有', zz=(1.9, 2.0), x=.9, y=.78), P('loc_brandeis', '要面对的', zz=(1.12, 1.2)), DOC('obst', '你能想到')]),
 ('a9', [BK('bank47_494.2'), C('merch2@170', '答应人家', hy=1.0), C('colr@210', '就把自己家', bw=1), BK('bank47_390', '一分不少')]),
 ('a10', [P('loc_omaha_c', None, zz=(1.3, 1.4), x=.7, y=.2 if __import__('os').environ.get('ORIENT') == 'h' else .5), C('havei@798', '发现家具'), BK('blinds_4', '母亲对孩子们'), BK('grail42_1081', '一家人就')]),
 ('a11', [('r:内布拉斯加家具城/assets/clips/money47_tag.mp4@0', None, dict(hy=1.0)), BK('money47_540.3', '当年别的店', d=.3)]),
 ('a12', [P('loc_boston', None, zz=(1.3, 1.4), x=.25), BK('tx24_326', '就向家具厂'), BK('tx24_120', '让厂家别给'), C('midw1@259', '就去找别的店'), BK('thrift1_566', '多付'), C('allen@25', '照样低价')]),
 ('a13', [C('court@173'), C('blackm@38', '而且不止'), BK('mj_books_8', '当时的'), C('dollar@112', '而这家店')]),
 ('a14', [C('blackm@102'), C('court@140', '法官，'), BK('mj_note_8', '巴菲特在信里'), C('qc2@76', '就算比'), C('carp@342', '卖地毯')]),
 ('a15', [DOC('cases'), C('court@135', '有一位法官'), C('carp@258', '买了一千四')]),
 ('a16', [DOC('sign5'), C('dday@186', '二战时'), P('loc_jaws', '在诺曼底', zz=(1.12, 1.2)), C('bulg@398', '后来又在'), C('bulg@412', '战役中'), C('bulg@426', '得了一枚'), GE('m40071_0.2', '一九四五'), P('loc_omaha_d', '回到了母亲', zz=(1.15, 1.25))]),
 ('a17', [DOC('bs'), DOC('cash', '现金却'), DOC('zeros', '巴菲特还在')]),
 ('a18', [DOC('louie'), DOC('miracle', '母子俩'), C('cons@768', '两个人白天'), C('shopf@838', '晚上干'), DOC('miracle', '结果')]),
 ('a19', [BK('bf_epic_20'), C('merch2@770', '据女儿'), C('shopf@320', '租下市里'), BK('money47_554', '收进'), AO('berkfire_74', '一九六一年'), C('dollar@130', '第二天照样'), P('c_west_omaha', '一九七零年', zz=(1.05, 1.15)), C('torn@173', '一九七五年'), C('torn@776', '夷为平地'), C('wood@122', '一家人在原地'), C('wood@171', '建得比'), C('aml@184', '一九八零年'), C('shopf@58', '生意都并')]),
 ('a20', [C('colr@1104', None, d=.3)]),
 ('a21', [PB('15'), BK('mj_books_4', '一九七二'), GE('tips58_153', '巴菲特指着'), GE('dynam1_813', '看见那家店'), C('midw2@453', '作者问'), C('shopf@408', '那是家私人'), PB('10', '接着又说')]),
 ('a22', [AO('omaha_fly_126'), C('shopf@214', '这门生意')]),
 # ---- 第二章
 ('@ch2', [C('shopf@66', None, d=.4)]),
 ('b1', [P('c_west_omaha', None, zz=(1.2, 1.3)), C('shopf@78', '一年卖出'), DOC('vol', '巴菲特在信里'), C('aml@298', '光这一家'), C('aml@340', '地毯和电器'), P('c_omaha_harrah', '就比奥马哈', zz=(1.05, 1.13))]),
 ('b2', [C('shopf@55'), C('colr@1030', '货品全'), DOC('save30', '一九八四年')]),
 ('b3', [C('allen@20', hy=1.0), BK('money47_364', '难的是'), BK('money47_92', '家具城自己')]),
 ('b4', [PB('05'), C('shopf@46', '莱维茨是当时'), DOC('levitz', '巴菲特说'), C('aml@314', '自己的价钱')]),
 ('b5', [C('aml@308', None, **Q), C('fork@188', '工资', **Q)]),
 ('b6', [C('fork@452', None, **Q), C('aml@300', '开销小', **Q), C('aml@327', '照信里', **Q)]),
 ('b7', [C('colr@1015', None, **Q), BK('thrift2_634', '光是进价', **Q), C('shopf@190', '家具城卖', **Q)]),
 ('b8', [C('shopf@214'), C('fork@92', '是低成本'), C('fork@440', '低成本和低价')]),
 ('b9', [DOC('five'), C('cons@44', '第一，', d=.3), C('fork@280', '第二，', d=.3), C('fork@476', '第三，', d=.3), C('shopf@226', '第四，', d=.3), C('colr@775', '第五，', d=.3)]),
 ('b10', [C('shopf@304', None, **Q2), C('merch2@248', '来的人多', **Q2), C('fork@452', '卖得多，进货', **Q2), C('fork@460', '成本低了', **Q2), C('shopf@190', '就这样', **Q2)]),
 ('b11', [C('midw1@329'), P('loc_desmoines', '得梅因是', zz=(1.08, 1.16)), C('cons@154', '有人做过'), C('midw1@567', '另外十九'), C('midw1@119', '家具城却')]),
 ('b12', [C('shopf@102'), GE('m18312_6', '后来被'), DOC('river', '只要你的')]),
 ('b13', [BK('mj_books_11.5'), C('fork@350', '规模大了'), BK('money47_540.3', '省下来的'), P('c_costco_ext', '斯利普常举', zz=(1.03, 1.10)), P('c_costco_int', '在美国', zz=(1.03, 1.12)), P('c_costco_int2', '一直卖', zz=(1.04, 1.12)), C('m21617@1', '这家公司把', vx=.25), C('m21621@1', '当年的'), AO('omaha_fly_126', '做法却是')]),
 ('b14', [C('subu@584')]),
 ('b15', [C('shopf@78'), DOC('twice', '一九九零'), BK('dynam1_813', '新来的'), C('fork@390', '进货就贵'), BK('thrift2_642', '硬要拼')]),
 ('b16', [DOC('sign5'), DOC('esot', '巴菲特在信里'), C('carp@254', '第一，', d=.3), C('carp@306', '第二，', d=.3), BK('bldhw_600', '第三，', d=.3), C('m34138@1.5', '第四，', d=.3, zz=(1.25, 1.35), y=.55)]),
 ('b17', [BK('bf_dial_4')]),
 ('b18', [C('shopf@803'), C('shopf@950', '人手和广告'), BK('tele46_526.3', '要学家具城'), C('m4068@1', '推倒重来')]),
 ('b19', [C('fork@284', None, **Q2)]),
 ('b20', [BK('thrift2_308.5'), BK('thrift2_317.5', '狄拉德百货是'), C('colr@755', '许多分店'), P('c_omaha_harrah', '奥马哈分店', zz=(1.12, 1.2)), C('fork@508', '新店不卖'), DOC('dill', '提到内布拉斯加')]),
 ('b21', [C('dollar@112'), C('fork@294', '可是成本'), C('m4236@1', '这才是')]),
 ('b22', [PB('10'), GE('m18296_4', '假如我有'), C('m914@4', '能干的人手'), C('bears@13.6', '对家具城'), C('bears@42.5', '我宁可去', vx=.2, d=.35), C('fork@474', '这家人进货'), ('r:内布拉斯加家具城/assets/clips/money47_tag.mp4@0', '省下来的钱', dict(hy=1.0)), DOC('ideal', '这是一门')]),
 # ---- 第三章
 ('@ch3', [BK('bf_sunr_4', None, d=.42)]),
 ('c1', [P('c_nfm_kc', None, zz=(1.12, 1.22)), DOC('rose', 'B 太太为什么'), C('colr@1125.4!', '是为家族')]),
 ('c2', [DOC('prop'), C('colr@670', '九成股份', **Q), DOC('prop2', '信的最后')]),
 ('c3', [DOC('sign5'), C('m4809@1', '没有投资'), BK('mj_books_14', '也没有律师'), PB('15', '巴菲特后来')]),
 ('c4', [C('merch2@838'), GE('lifeins_156', '家具城的报税表'), BK('office50_355', '只是这些账'), DOC('word13', '巴菲特后来')]),
 ('c5', [BK('bank47_408'), GE('m18296_1', '九成股份', **Q), DOC('tab84', '第二年'), GE('m18249_5', '也就是说', **Q)]),
 ('c6', [C('shopf@46', None, **MAP)]),
 ('c7', [GE('m18302_5'), PB('05', '不过在巴菲特'), BK('tx24_225', '早年间'), BK('tx24_16', '为此吃过'), DOC('fair', '一九八九年'), PB('m', '这个道理'), PB('15', '我却学得')]),
 ('c8', [BK('choc_1311'), P('c_sees_hq', '一九七二', zz=(1.03, 1.1)), BK('choc_1384', '对方要价'), PB('m', '芒格认为'), PB('10', '巴菲特却'), BK('choc_1203', '幸好'), BK('choc_1330', '巴菲特后来')]),
 ('c9', [C('aml@325'), C('colr@660', '还在当'), BK('news50_900', '一九八四年'), DOC('sleep', '我回家就是'), C('shopf@75', '巴菲特接着'), C('shopf@836', '从开门'), DOC('ceo', '一天做的')]),
 ('c10', [P('c_nfm_tent', None, zz=(1.0, 1.08)), C('carp@255', '去问问'), C('carp@306', '老太太会把'), DOC('dummy', '我能卖')]),
 ('c11', [PB('15')]),
 # ---- 第四章
 ('@ch4', [BK('bf_storm_22', None, d=.36)]),
 ('d1', [BK('bf_waves_14'), C('carp@342', '因为地毯部'), C('carp@255', '怎么经营'), C('aml@308', '九十五岁', vx=.85), C('aml@184', '辞职走了')]),
 ('d2', [PB('05'), DOC('right', '那年的信里'), C('aml@302', '过去三年', **Q), C('carp@133', '地毯却跌', **Q)]),
 ('d3', [C('carp@262'), C('carp@128', '那年第四', **Q2)]),
 ('d4', [C('havei@741'), C('aml2@354', '家具城隔壁'), C('fork@92', '正好用来'), C('carp@350', '没事可做', d=.42)]),
 ('d5', [DOC('seven'), C('allen@24', '还能是什么'), C('havei@888', '每周干七天')]),
 ('d6', [BK('bf_night_4'), DOC('prop', '当初买店'), DOC('rose', '那年老太太')]),
 ('d7', [BK('bf_fog_12'), PB('05', '回到开头')]),
 ('d8', [DOC('prop'), BK('bf_sunr_4', '可是，人没有'), DOC('rose', '当年保证的'), C('m241@1', '以后还开'), C('bears@35', '再说，', vx=.3), C('shopf@136', '没想到', vx=1.0), DOC('seven', '一位九十多岁'), PB('10', '正说明')]),
 ('d9', [C('aml2@510'), C('m307@4', '一九九二', vx=.8), C('carp@126', '自己的地毯'), C('aml@290', '家具城也在'), P('c_west_omaha', '和老太太', zz=(1.15, 1.25))]),
 ('d10', [PB('15'), DOC('partner', '不管是做'), C('m241@1', '这一次'), DOC('snap', '老太太八十九岁')]),
 ('d11', [DOC('guin'), C('m307@4', '九十九岁签', vx=.8)]),
 ('d12', [PB('10'), BK('bank47_408', '十年前那笔'), GE('lifeins_310', '我们没有拿到'), GE('office50_355', '也没有去查'), DOC('word93', '总之')]),
 ('d13', [C('shopf@830'), C('shopf@838', '那天晚上'), AO('m21612_1', '老太太就把生日', z=2.6, x=0, y=0), PB('05', '巴菲特高高兴兴'), DOC('hund', 'B 太太可是'), PB('15', '那一年巴菲特', d=.2)]),
 ('d14', [C('aml@308', vx=.78), BK('bf_sunw_20', '第二年')]),
 ('d15', [PB('10'), C('dawn1@125', '逢年过节'), C('aml@270', '开饭之前'), DOC('bless', '选的歌'), P('loc_seattle', '当年那个', zz=(1.15, 1.25)), C('colr@1118.3!', '早就把')]),
 # ---- 第五章
 ('@ch5', [C('midw1@127!', None, d=.42)]),
 ('e1', [C('aml@300'), P('c_kiewit', '一九九四', zz=(1.03, 1.1), y=.3), PB('05', '巴菲特介绍')]),
 ('@sot_blumkins', [C('sot_blumkins@0', None, vx=.03)]),
 ('e2', [P('c_nfm_kc', None, zz=(1.0, 1.08)), DOC('home', '每次买进')]),
 ('e3', [DOC('rose'), C('m21621@1', '推荐了三家'), C('aml@185', '没有一家'), BK('bf_dial_4', '巴菲特就等'), P('loc_slc', '一九九五', zz=(1.06, 1.14)), P('loc_houston', '一九九七', zz=(1.06, 1.14)), P('loc_boston_sky', '一九九九', zz=(1.06, 1.14))]),
 ('e4', [AO('omaha_fly_126'), C('carp@264', '是一家人守'), C('midw2@455', '换个地方'), P('loc_desmoines', '第一站', zz=(1.25, 1.35)), C('midw1@406', '当年要跑'), C('colr@1127.9!', '在家门口')]),
 ('e5', [P('c_nfm_kc', None, zz=(1.0, 1.10)), P('c_nfm_kc', '开在当地', zz=(1.45, 1.55), y=.15), GE('m18312_1', '店开在河底'), DOC('acres', '停车场有'), C('shopf@66', '有时候')]),
 ('e6', [C('m18263@1', None, **Q)]),
 ('e7', [P('loc_dallas', None, zz=(1.06, 1.14)), C('fork@278', '卖场和仓库'), C('fork@460', '一共将近')]),
 ('e8', [BK('bf_bulb_20', o0=2.0), C('fork@274', '停业了'), P('c_omaha_harrah', '奥马哈、', zz=(1.04, 1.1)), P('c_nfm_kc', '堪萨斯城和', zz=(1.1, 1.18)), P('loc_dallas', '达拉斯', zz=(1.12, 1.2)), DOC('three', '巴菲特在信里'), C('midw2@453', '离开了奥马哈')]),
 ('e9', [C('m4010@1', None, **MAP)]),
 # ---- 第六章
 ('@ch6', [BK('bf_fog_16', None, d=.45)]),
 ('f1', [C('m49733@1'), NF('cnbc_two2', '还是在', x=.93, vx=.97)]),
 ('@sot_attacks', [BK('sot_attacks_' + ('h' if HZ else 'v'), None)]),
 ('f2', [C('shopf@102'), DOC('tough', '一九九五年'), C('shopf@304', '有一阵子'), C('m5246@2', '后来却突然', vx=.8), C('dollar@150', '你做什么'), DOC('coast', '在零售业')]),
 ('f3', [C('shopf@46'), BY('voa_detroit_152', '三次申请'), C('fork@508', '最后宣布'), BK('bf_epic_8', '原因当然')]),
 ('f4', [C('aml@446'), BK('money47_92', '手头一紧'), C('aml@314', '换沙发'), C('carp@126', '换地毯'), DOC('k64', '二零二四')]),
 ('f5', [C('m144@1', None, vx=.05), C('fork@284', '家具城的低成本')]),
 ('f6', [DOC('rose'), C('fork@448', '经营家具城的'), C('m28901@5', '老太太那股')]),
 ('f7', [P('c_nfm_kc', None, zz=(1.05, 1.13)), DOC('knfm', '伯克希尔二零'), BK('bf_sunr_16', '换句话说')]),
 # ---- 第七章
 ('@ch7', [BK('bf_sunr_10', None, d=.4, vz=1.45, vy=0)]),
 ('g1', [PB('15'), BK('campus42_754', '每年有四十'), C('shopf@190', '我总是先'), DOC('st40', '要是学到')]),
 ('g2', [C('carp@350', d=.42)]),
 ('g3', [P('loc_sa_furn', None, zz=(1.1, 1.2)), C('havei@888', '难的是'), C('fork@284', '那得有'), C('aml@290', '还得舍得')]),
 ('g4', [BK('mj_note_11'), C('colr@210', '宁可卖掉', bw=1), BK('bank47_390', '也要把账'), DOC('rose', '凭一个承诺'), BK('bank47_428', '就换来', d=.32)]),
 ('g5', [BK('bf_dock_10'), C('m4236@3', '这门生意', d=.3), BK('bank47_432', '价钱合适', d=.3), C('m34138@.7', '经营的人', d=.3, zz=(1.35, 1.45), y=.55), C('m307@4', '至于合同', vx=.8)]),
 ('g6', [BK('bf_sunw_20'), PB('05', '二零二六年'), AO('m21612_1', '当年说笑', z=2.6, x=0, y=0)]),
 ('g7', [BK('bank47_408'), DOC('rose', '换来了'), PB('10', '此后三十多年'), P('c_nfm_kc', '把这位老太太', zz=(1.05, 1.13)), AO('omaha_fly_126', E7)]),
 ('p1', [C('fork@440'), GE('dynam1_630', '还有一家'), GE('tips58_338', '汽车保险')]),
 ('p2', [GE('bigtrain_95', None, bw=1), GE('dc40_156', '去了华盛顿', bw=1), BK('selling_35', '大楼关着门', bw=1), GE('office50_355', '楼里还有', bw=1), P('GEICO/article_head' + ('' if HZ else '_v'), '陪这个年轻人', zz=(1.0, 1.015))]),
 ('p3', [GE('dc40_536', None, bw=1), P('GEICO/geico_hq2', '下一期', zz=(1.12, 1.2))]),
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
            t = a if x[1] is None else x[1] if isinstance(x[1], float) else WT(i, x[1]) - 0.10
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
