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


HZ = os.environ.get('ORIENT') == 'h'; OR = 'h' if HZ else 'v'
def _old(ep): return lambda n, w=None, **o: (f'r:{ep}/work_clips/{n}.mp4@0', w, o)
BK, BY, AO, GE, NF = map(_old, ('伯克希尔', '比亚迪', '怡安', 'GEICO', '内布拉斯加家具城'))
def C(n, w=None, **o): return (n, w, o)
def HV(v, h): return h if HZ else v
def P(n, w=None, **o): return ('i:' + n, w, o)
def B(n, w=None, **o):
    """三维示意动画（src/b3，横竖两版各自构图各自渲染）：B('turn@2', 词) = 从动画第 2 秒起"""
    n, t = (n.split('@') + ['0'])[:2]; return (f'b3_{n}_{OR}@{t}!', w, o)
def PB(n, w=None, **o):
    """本人照片：横版让到右侧，竖版下移，头顶避开章节栏"""
    h, v = {'10': ('怡安/buffett10_h', '伯克希尔/buffett10n_v'), '15': ('GEICO/buffett15_h', '伯克希尔/buffett15n_v'), '05': ('GEICO/buffettku_h', '怡安/buffettkun_v'), 'm': ('GEICO/munger_h', '伯克希尔/mungern_v'), 'e': ('eitan_h', 'eitan_v'), 's': ('stef_h', 'stef_v'), 's2': ('stefk_h', 'stefk_v'), 'l': ('stefl_h', 'stefl_v'), 'g': ('sign_h', 'sign_v'), 'lob': ('steflob_h', 'steflob_v')}[n]
    return ('i:' + (h if HZ else v), w, dict(dict(zz=(1.0, 1.04), z=1.0, dip=1), **o))
def DOC(n, w=None, **o):
    """股东信原页（src/make_doc.py）：横版在右、竖版在上，另一侧留给大字"""
    return (f'i:doc_{n}' + ('' if HZ else '_v'), w, dict(dict(zz=(1.0, 1.0), z=1.0, dip=1), **o))
MAP = dict(bl=1, d=.5)      # 地图、整幅图表的底图：虚化压暗
LOGO = dict(zz=(1.9, 2.1), x=0, y=.02)      # 机床上的 ISCAR 标牌
STEF = dict(zz=(1.6, 1.72), hx=1, hy=.12) if HZ else dict(zz=(1.0, 1.06), vy=0)      # 只留右边的斯特夫和山景
LOB = dict(zz=(1.35, 1.45), vx=.12, hx=0, hy=.05)      # 只留左边的斯特夫
# 2011 年使馆参观照片：只取机器、刀具和手，不让客人的正脸占画面
MACH = dict(zz=(1.45, 1.55), vx=.0, vy=.0, hx=.0, hy=.2)
HAND = dict(zz=(2.5, 2.65), x=.45, y=.93)
V = [
 ('@0', [C('gear@10')]),
 ('h1', [C('m65@1'), C('m7030@2', '飞机的起落架'), C('gear@22', '都有许多'), C('m20906@1', '钢和钛'), C('m21485@1', '拿什么去切')]),
 ('h2', [B('spin@.5'), P('c_i_iscar_insp', '很多只有', **HAND), B('index@4.6', '它装在'), B('turn@.5', '随着机床'), B('index@.4', '用钝了')]),
 ('h3', [P('c_kiewit', None, zz=(1.03, 1.1), y=.3), PB('05', '巴菲特执掌'), AO('omaha_fly_126', '花四十亿'), P('c_i_tef_park2', '买下了一家', zz=(1.03, 1.12)), B('array@3', '这家公司做'), PB('g', '它叫伊斯卡')]),
 ('h4', [AO('nyse62_1090'), AO('m21607_1', '可是，直接', **MAP), C('m28000@1', '这在伯克希尔', **MAP)]),
 ('h5', [P('c_i_tef_museum', None, zz=(1.03, 1.12)), C('m2252@1', '作价', d=.45), P('c_i_tef_park', '伊斯卡成了', zz=(1.03, 1.12), d=.35)]),
 ('h6', [P('c_t_ins4', None, zz=(1.05, 1.2)), C('m1675@1', '全世界做'), B('spin@0', '伊斯卡凭什么'), PB('15', '巴菲特第一次')]),
 ('@title', [B('turn@1.2', d=.12)]),
 ('@ch1', [C('m21487@1', None, d=.45)]),
 ('a1', [B('knife'), B('razor@1.6', '也不是'), C('m25119@1', '它的客户'), C('m47258@1', '造汽车的'), P('c_a321_fal', '造飞机的', zz=(1.03, 1.1)), C('m2561@1', '造机器的')]),
 ('a2', [C('nicer@99.5'), C('cnc@53', '金属毛坯'), C('m2252@4', '经过一道道'), B('parts@0', '一个齿轮')]),
 ('a3', [C('nicer@36'), B('turn@.6', '真正碰到')]),
 ('a4', [P('lathe_tool_r', None, zz=(1.03, 1.12), vx=.95), P('c_inserts', '刀片是耗材', zz=(1.05, 1.2)), B('index@.3', '一条刃磨钝'), B('array@0', '几条刃都')]),
 ('a5', [B('turn@1.5'), P('c_t_wsp', '所以这种', zz=(1.1, 1.25)), P('c_t_wolf_cn', '用金属钴', zz=(1.03, 1.12)), B('micro', '把极细的')]),
 ('a6', [BY('voa_argonne_33.8'), B('press', '先把粉末'), B('sinter', '再送进'), B('grind', '出炉以后'), B('coat', '大多数刀片')]),
 ('a7', [C('m34741@2'), C('steelh@520!', '刀片的配方'), B('array@1.5', '伊斯卡所在')]),
 ('a8', [B('grind@.7'), NF('once_357', '从一间厨房')]),
 ('@ch2', [C('levy@52', None, d=.4)]),
 ('b1', [PB('s'), P('c_g_kippenheim', '一九二六年', zz=(1.03, 1.14), hy=.25), C('pal41@204', '为了躲避'), P('c_g_haifa1930', '英国统治', zz=(1.05, 1.18))]),
 ('b2', [C('labor@186'), C('labor@236!', '先后在眼镜店'), C('labor@272!', '照相机'), C('pal41@117', '以色列建国'), C('labor@6', '他进了军工'), C('labor@226!', '却因为没有'), C('labor@366', '那时他')]),
 ('b3', [C('mhands@109'), P('c_g_nahariya62', '一九五二年', zz=(1.25, 1.5), x=.88, y=.45), C('labor@734', '据他回忆'), NF('once_427', '公司就开在')]),
 ('b4', [BK('mj_note_8'), C('levy@58', '妻子劝'), BY('gl_book_2', '最后定下', d=.5)]),
 ('b5', [PB('e')]),
 ('b6', [C('mhands@820'), P('lathe_tool_r', '他带着刀具', bw=1, vx=.95, zz=(1.03, 1.1)), C('machin@87!', '装到客户', hx=1, hy=1, hz=1.95, vx=1, vy=1, vz=1.1), C('machin@213', '当场教人家'), C('machin@235', '这个做法'), P('c_i_tef_cnc2', '卖刀具', zz=(1.9, 2.05), vx=.62, vy=1, hx=.62, hy=1)]),
 ('b7', [C('pal41@160'), C('labor@168', '机械厂'), C('m39695@1', '他都接'), C('ame1@430', '采矿'), C('steelh@124', '一九五六年'), B('sinter@.6', '学会了'), C('pal41@198', '一九五八年', **MAP), C('pal41@207', '南斯拉夫', **MAP)]),
 ('b8', [C('labor@392'), C('machin@254', '做的大多'), C('ame3@160', '斯特夫去'), PB('s2', '发现自己')]),
 ('b9', [C('m21484@1'), B('part', '他选中的'), C('machin@99', '刀身要窄', vx=1, hx=1, hz=1.72), B('clip@4.2', '又要伸得')]),
 ('b10', [B('index@.4'), B('clip', '伊斯卡去掉'), C('m2235@1', '一九七六年'), B('razor', '换刀片就像')]),
 ('b11', [P('c_t_tools001', None, zz=(1.1, 1.3), vx=.95, hx=.95), C('m39695@4', '后来，公司'), C('m21485@3', '只专注'), C('m34741@15', '切金属')]),
 ('b12', [P('c_g_galilee', None, zz=(1.03, 1.12)), P('c_i_tef_park', '的特芬', zz=(1.03, 1.12)), P('c_i_tef_park2', '伊斯卡也', zz=(1.15, 1.03)), C('labor@192', '以色列缺'), C('labor@242', '他早早'), C('m47257@1', '又比多数')]),
 ('b13', [PB('e'), P('c_g_daegu', '一九九八年', zz=(1.03, 1.12)), P('c_g_taegutec', '它买下韩国', zz=(1.9, 2.05), vx=.72, vy=.9, hx=.8, hy=.95), C('m2230@1', '后来，又'), P('c_mills', '英格索尔', zz=(1.03, 1.12)), C('m31011@1', '伊斯卡和这些', **MAP), PB('g', '伯克希尔后来')]),
 ('@ch3', [C('m2230@4', None, d=.45)]),
 ('c1', [P('c_t_tooling', None, zz=(1.03, 1.1)), P('lathe_tool_r', '一样是刀赶', zz=(1.03, 1.12), vx=.95), P('c_t_vhm', '一样是刀片', zz=(1.05, 1.15)), C('syil1@208!', '刀赶买一次'), B('index@1.6', '刀片会磨损'), C('m2250@3', '销售和利润')]),
 ('c2', [B('razor'), C('kunsan@15', '只要机床'), B('turn@0', '刀片就得')]),
 ('c3', [P('c_t_ins3', None, zz=(1.5, 1.65), x=.5, y=.7), C('m2244@1', '看一笔账')]),
 ('c4', [P('c_i_tef_shop', None, zz=(1.5, 1.6), x=0, y=.5), C('nicer@47', '刀具只占')]),
 ('c5', [C('m2252@6', None, d=.55), C('m21487@4', '刀具降价', d=.55), C('m2235@4', '刀具寿命', d=.55)]),
 ('c6', [C('cnc@62'), C('m2244@4', '人工'), C('m25119@4', '厂房'), AO('m3672_1', '它们多半', hx=.5, hy=.45), C('m17675@1', '机器每转'), C('syil1@510', '同样一个'), B('parts@.1', '要是能多做'), C('ame3@145', '摊到每个')]),
 ('c7', [C('syil1@680', d=.45), C('gear@4', '要让机床'), C('nicer@88', '照他的算法', d=.45), C('m2252@8', '还是那个', d=.55)]),
 ('c7b', [C('ngf2@401!'), B('part@.6', '据哈帕兹说', d=.45), B('part@2.6', '到二零二三', d=.3)]),
 ('c8', [B('turn@2.5'), P('c_t_ins4', '刀片贵一点', zz=(1.25, 1.1)), C('syil1@756!', '机床干得慢')]),
 ('c9', [C('cnc@36'), P('c_i_iscar_show', '还要有人', zz=(1.6, 1.75), x=.2, y=1), C('m31011@4', '全世界几乎'), C('m1675@3', '都有集团'), P('c_i_tef_cnc2', '他们和客户', zz=(1.75, 1.9), vx=.62, vy=1, hx=.62, hy=1), AO('m1439_1', '改工艺'), C('nicer@74', '有时连')]),
 ('c10', [PB('05'), DOC('money', '伊斯卡赚钱')]),
 ('@ch4', [B('moat_full@2', None, d=.35)]),
 ('d1', [P('c_t_makino', None, zz=(1.03, 1.1)), B('moat_full', '伊斯卡的优势')]),
 ('d2', [B('moat_full@2.6'), BY('voa_fuyao_176', '优势真不真', g=1.4), P('c_f_lehman_ts', '二零零九年', zz=(1.03, 1.15), y=.6), BY('voa_detroit_152', '工厂订单'), DOC('two', '巴菲特写道')]),
 ('d3', [P('c_i_iscar_show', None, zz=(1.6, 1.75), x=.2, y=1), P('c_g_tungaloy', '同时还在', zz=(1.03, 1.12))]),
 ('d4', [C('m2250@5', None, d=.35), C('m21487@6', '前一年', d=.35), DOC('p159', '可巴菲特说')]),
 ('d5', [B('moat_full@1'), B('spin@2', '先说实话'), B('clip@3', '那把不用'), B('array@4', '同航很快')]),
 ('d6', [C('m2561@4', None, d=.35)]),
 ('d7', [C('m2230@6'), B('fit_std', '有一大类'), B('fit_own', '可是还有')]),
 ('d8', [C('m47258@3'), B('fit_own@2.2', '就要连'), C('m2244@6', '切削参数'), C('m17675@4', '为了在刀片'), C('m47257@4', '去折腾')]),
 ('d9', [C('m21485@5'), PB('e', '二零零七年'), B('micro@.5', '他说', d=.5)]),
 ('d10', [BY('voa_argonne_18'), C('vise@590', '投进研发', hz=1.8, hx=0, hy=.5), P('c_facemill', '四成的', zz=(1.05, 1.15)), C('vise@604', '公司内部'), C('nicer@108', '专门改进'), B('coat@0', '等对手'), B('array@.8', '自己的下一代')]),
 ('d11', [P('c_i_iscar_hand', None, zz=(1.9, 2.05), x=.55, y=.72), B('micro@1', '合金怎么配'), B('grind@.4', '刀刃怎么磨'), C('m34741@10', '哪种金属'), C('mhands@128!', '这些经验'), C('vise@490!', '设备可以买'), C('nlathe@20', '经验和信任'), P('c_i_iscar_insp', '哈帕兹说过', **HAND), C('m31011@6', '靠的是和')]),
 ('d12', [B('moat_full@.5'), C('gear@16', '而是一直'), C('m4069@1', '这条河得'), B('moat_dry@1.2', '一停下来')]),
 ('d13', [PB('10'), DOC('magic', '他说，这门')]),
 ('d14', [PB('lob')]),
 ('@ch5', [GE('post56_236', None, d=.45)]),
 ('e1', [PB('e'), P('c_g_kfarvradim', '他想的是', zz=(1.0, 1.08), y=.1), P('c_i_tef_park2', '要让客户', zz=(1.25, 1.12), y=.6), P('c_i_tef_snow', '再安心', zz=(1.03, 1.12))]),
 ('e2', [PB('l'), PB('e', '谁来接班'), P('c_i_tef_museum', '埃坦的办法', zz=(1.12, 1.03))]),
 ('e3', [P('c_kiewit', None, zz=(1.03, 1.1), y=.3), GE('post56_270', '巴菲特收到', hz=1.55, hx=.12, hy=.8, vz=1.35, vx=.06, vy=.9), PB('e', '写信的'), PB('05', '而巴菲特')]),
 ('e4', [DOC('intro'), P('c_i_tef_park', '信里还说', zz=(1.12, 1.03)), DOC('ideal', '结论是')]),
 ('e5', [PB('15'), DOC('keep', '它有一条'), P('c_i_tef_view' if HZ else 'tefview_v', '对一个想', **STEF)]),
 ('e6', [DOC('leap'), P('c_g_omaha_snow', '十一月', zz=(1.03, 1.12), y=.7), C('m4003@1', '埃坦、哈帕兹'), P('c_kiewit', '来到奥马哈', zz=(1.03, 1.12), y=.3), DOC('trust', '巴菲特就相信')]),
 ('e7', [AO('omaha_fly_126'), AO('m21607_1', '伯克希尔从来'), DOC('tax', '巴菲特得先')]),
 ('e8', [P('c_omaha_harrah', None, zz=(1.03, 1.1)), P('c_facemill', '按五十亿', d=.5, zz=(1.03, 1.12)), DOC('buy80', '七月五日'), PB('l', '韦特海默家族'), PB('e', '原来的管理层'), P('c_i_tef_park', '总部仍在', zz=(1.03, 1.1))]),
 ('e9', [PB('10'), AO('nyse62_1088', '巴菲特以前'), BY('dl_24_102', '比如中国'), AO('nyse62_1059', '但那是', d=.2), PB('g', '伊斯卡不一样'), P('c_bh2025_stage', '它从此', zz=(1.03, 1.12))]),
 ('@ch6', [P('c_w_ks_after', None, d=.45)]),
 ('f1', [P('c_w_haifa_last', None, zz=(1.03, 1.14)), P('c_w_haifa_car', '二零零六年', zz=(1.03, 1.12)), P('c_w_ks_bldg', '到八月', zz=(1.03, 1.12)), P('c_w_ks_hole', '有四千多枚', zz=(1.05, 1.15)), P('c_w_kv_house', '落在以色列', zz=(1.03, 1.12)), P('c_g_galilee', '特芬', zz=(1.03, 1.12), d=.3)]),
 ('f2', [P('c_i_tef_shop', None, zz=(1.5, 1.6), x=0, y=.5, d=.35), C('m47257@6', '他们把一半'), C('m20770@1', '没有漏掉', d=HV(.3, 0))]),
 ('f3', [C('m20970@1'), C('m17675@6', '一是'), C('m2244@7', '二是'), C('m31011@1', '三是', **MAP)]),
 ('f4b', [P('c_g_kfarvradim', None, zz=(1.0, 1.08), y=.1), PB('10', '巴菲特和芒格'), PB('m', '来到特芬'), P('c_i_tef_museum', '据当时', zz=(1.03, 1.12)), P('c_i_tef_shop', '巴菲特请', zz=(1.5, 1.6), x=0, y=.5), C('m47298@1', '他让大家'), BY('bf_coffee_12', '还在工厂')]),
 ('f4', [PB('05'), DOC('impressed', '我们每一个')]),
 ('f5', [P('怡安/aon_skyline', None, zz=(1.03, 1.12)), C('imtex1@.5', '去逛芝加哥'), C('nicer@86', '埃坦说'), C('mhands@868', '尊重造')]),
 ('f6', [P('c_g_dalian2', None, zz=(1.03, 1.12)), P('c_t_wolf_hunan', '做刀片离不开', zz=(1.03, 1.14)), P('c_t_tungsten', '伊斯卡用的', zz=(1.03, 1.12)), C('m4012@1', '几十年来', **MAP), P('c_g_dalian', '二零零七年底', zz=(1.03, 1.12)), P('c_g_dalian_port', '它在大连', zz=(1.03, 1.12)), DOC('brains', '巴菲特打了')]),
 ('f7', [P('c_f_lehman', None, zz=(1.03, 1.12)), DOC('tung', '伊斯卡却'), P('c_g_tungaloy', '它就是', zz=(1.15, 1.05))]),
 ('f8', [P('c_g_iwaki_ts3', None, zz=(1.03, 1.12)), P('c_g_iwaki_ts', '和海啸', zz=(1.03, 1.12)), P('c_g_iwaki_ts2', '泰珂洛损失', zz=(1.03, 1.12)), DOC('tsu', '可就在')]),
 ('f9', [PB('15'), DOC('nothing', '什么都挡'), P('c_g_iwaki_ts2', '到了二零一一', zz=(1.15, 1.05), d=.25)]),
 ('@ch7', [BK('bf_corp_4', None, d=.4)]),
 ('g1', [B('array@1'), P('c_bh2025', '伯克希尔不单', zz=(1.03, 1.12))]),
 ('g2', [B('turn@4'), P('c_bnsf_bridge', 'B N S F', zz=(1.03, 1.12)), P('c_omaha_harrah', '被巴菲特', zz=(1.22, 1.08)), DOC('five', '那一年')]),
 ('g3', [PB('l'), P('c_i_tef_view' if HZ else 'tefview_v', '把剩下的', **STEF), P('c_i_tef_park2', '两成值', d=.5, zz=(1.03, 1.1))]),
 ('g4', [BK('bank47_408', None, d=.45)]),
 ('g5', [C('m25119@6'), C('m31011@3', '据报道', d=.55), B('grind@1', '这里面有'), P('c_g_tungaloy', '也有泰珂洛', zz=(1.03, 1.12)), PB('10', '从这些数字')]),
 ('g6', [C('m17024@1'), BY('voa_fuyao_176', '工厂开工少', g=1.4), P('精密铸件/c_gatwick', '二零二零年', zz=(1.03, 1.12), d=.45), P('精密铸件/c_klm_parked', '税前利润下降', zz=(1.03, 1.12), d=.45), C('m47258@5', '第二年', d=.55), C('m7031@1', '利润又涨', d=.45)]),
 ('g7', [P('c_t_wolf_cn', None, zz=(1.15, 1.03)), B('micro@1', '刀片的主要'), B('press@1.4', '集团的原料'), C('m2250@6', '二零二六年', d=.3), C('m20970@.3', '税前利润', d=.3)]),
 ('g8', [P('c_kiewit', None, zz=(1.03, 1.1), y=.3), C('m20770@3', '主要是因为'), P('c_t_tungsten', '原料涨价', zz=(1.15, 1.03))]),
 ('g9', [BY('voa_ev_146'), BY('voa_ev_166', '这种车越多'), C('m65@4', '要切的发动机'), BY('voa_nyshow18_80', '同航山特'), BY('voa_ev_115.7', '用到的零件'), C('nicer@52', '但也更复杂'), B('coat@1.6', '考验还是')]),
 ('@ch8', [C('m21481@1', None, d=.4)]),
 ('i1', [B('spin@0')]),
 ('i2', [B('index@4.2'), C('m2252@3', '还有机床'), P('c_t_ins4', '在刀具上', zz=(1.05, 1.2)), C('m47257@2', '在机床和'), C('m21487@8', '客户自然')]),
 ('i3', [C('m21484@4'), P('c_inserts', '遇到这样', zz=(1.05, 1.2), d=.3), B('index@3', '它卖的', d=.3), C('cnc@33', '它能不能', d=.35), B('array@2', '今天的产品', d=.3)]),
 ('i4', [PB('g'), PB('15', '巴菲特第一次'), PB('e', '还因为他'), DOC('vinci', '二零一五年')]),
 ('i5', [PB('e', zz=(1.0, 1.05)), PB('s', '创始人', zz=(1.0, 1.05)), PB('10', '读信的', zz=(1.0, 1.05))]),
 ('i6', [P('c_g_kfarvradim', None, zz=(1.0, 1.1), y=.1)]),
 ('i7', [C('labor@508.6!'), C('steelh@358!', '带着自己'), C('ngf1@27', '走进别人'), C('machin@216', '教人家'), C('m2252@2', '这门生意'), C('m21485@1', '从那天起'), C('gear@27', '先让客户'), B('spinr@0', '自己才能', hz=1.22, hx=0, hy=.35)]),
 ('p1', [GE('post56_270', hz=1.55, hx=.12, hy=.8, vz=1.35, vx=.06, vy=.9), P('c_nfm_kc', '还有一家', zz=(1.03, 1.12))]),
 ('p2', [PB('05'), P('内布拉斯加家具城/nfm_prop_' + OR, '带着一份', zz=(1, 1), dip=1), NF('aml_300', '去见一位'), NF('dollar_112', '也没有盘点'), BK('bank47_408', '这笔生意')]),
 ('p3', [NF('shopf_75'), PB('10', '巴菲特为什么'), P('c_nfm_kc', '下一期', zz=(1.05, 1.2), d=.25)]),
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
