"""镜头表：逐句“这句说什么 → 画面放什么”。每个镜头 = (素材引用, 从哪个词切入[, 选项])；None = 句子起点。
镜头一个接一个，中间不留空（下一个镜头起点 = 上一个镜头终点）；画面上的字与图另见 film.py。
选项：x=(竖版焦点 0..1, 横版焦点)  y=(…)  z=放大  bw=1 转黑白  sp=速度（≥0.62）  cut=1 硬切  d=压暗  bl=虚化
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
def AR(n, w=None, d=None, **v):
    """1951 年文章影印件：用留空的裁片（横版字在左、竖版字在下），字不压在报纸字上；由 make_article.py 生成"""
    return ('i:article_' + n + ('' if HZ else '_v'), w, dict(z=1.0))
V = [
 ('@0', [('bigtrain@95', None, dict(bw=1))]),
 ('h1', [('train55@168', '二十岁'), ('bigtrain@110', '坐火车', dict(bw=1)), ('i:union_st', '去华盛顿', dict(y=.35)), ('dc60@501', '找一家', dict(bw=1))]),
 ('h2', [('office50@283', None), ('selling@35', '关着门', dict(bw=1)), ('selling@37', '一直敲', dict(bw=1))]),
 ('h3', [('detroit65@93', None, dict(bw=1)), ('insurance@345', '巴菲特上了楼'), ('vista@252', '那个人', dict(bw=1)), ('m28886@1', '大约四个', dict(bw=1))]),
 ('h4', [('r:穆迪/work_clips/cx_quote.mp4@2', None, dict(bl=1, d=.35))]),
 ('h5', [('i:article', None, dict(vz=1.7, vx=.545, vy=0, hz=1.45, hx=.55, hy=0)), ('insurance@302', '押在了'), ('office50@592', '可到了'), ('insurance@455', '他把股票')]),
 ('h6', [('chevy55@205', None), ('dynam1@630', '他卖掉的'), ('detroit65@195', '涨到了'), ('nine76@560', '一百三十')]),
 ('h7', [('nine76@718', None), ('crashfoot@450', '这家公司濒临'), ('r:穆迪/work_clips/ny_floor2.mp4@3', '他执掌的'), ('m42367@2', '一九九六'), ('m41540@1', '买下了')]),
 ('h8', [('i:geico_hq2', None, dict(vz=1.45, vx=.30, vy=.50, hy=.52, hz=1.12, hx=.35)), ('dynam1@830', '卖的是'), ('m41373@2', '同一家公司')]),
 ('@title', [('m50267@3', None)]),
 ('@ch1', [('insurance@130', None, dict(d=.45))]),
 ('c1a', [('office50@563', None), ('office50@355', '六楼的'), ('insurance@365', '后来当上了')]),
 ('c1b', [('insurance@75', None), ('insurance@558', '的车险')]),
 ('c1c', [('wheels27@285', None), ('wheels27@312', '汽车刚刚'), ('wheels27@410', '美国的大'), ('insurance@410', '谁也不靠'), ('selling@28', '它们争的'), ('selling@320', '谁给的佣金'), ('selling@45', '代理人就')]),
 ('c1d', [('selling@150', None, dict(d=.42, bl=1))]),
 ('c1e', [('wedrive@112', None), ('wedrive@322', '古德温的办法'), ('wedrive@338', '直接跟', dict(d=.30))]),
 ('c1f', [('insurance@430', None), ('insurance@350', '企业买'), ('mailman@235', '可车险'), ('trans46@192', '对有车的人'), ('trans46@560', '又不便宜'), ('mailman@260', '中间多一层')]),
 ('c1g', [('dc60@3', None, dict(bw=1)), ('dc60@525', '早年它', dict(bw=1)), ('mailman@70', '靠寄信'), ('mailman@456', '保费最多')]),
 ('c1h', [('insurance@300', None), AR('profit', '一九五零', d=.72, vz=2.4, vx=.47, vy=1)]),
 ('c1i', [('insurance@385', None), ('selling@440', '又没有代理人'), ('insurance@405', '可还有', dict(d=.5))]),
 ('c1j', [('mailman@208', None), ('insurance@272', '巴菲特回忆说'), ('wheels27@170', '在各家'), ('trans46@258', '当时整家'), ('insurance@452', '却没有', dict(d=.24 if HZ else 0))]),
 ('c1k', [('selling@360', None), ('selling@145', '这些公司'), ('selling@158', '一旦改成', dict(d=.42, bl=1))]),
 ('c1l', [('r:穆迪/work_clips/ny_ticker.mp4@17', None, dict(bw=1)), ('i:columbia', '他后来成了', dict(y=.75, z=1.12)), ('insurance@325', '巴菲特正是', dict(bl=1, d=.28)), ('dc60@567', '查到公司', dict(bw=1)), ('train55@212', '才坐上')]),
 ('c1m', [('i:costco', None), ('i:nfm', '内布拉斯加'), ('i:geico_hq', '盖可靠的是', dict(vx=.86, vz=1.05)), ('m2034@7', '做法不同', dict(d=.4, bl=1))]),
 ('@ch2', [('train55@535', None, dict(d=.45))]),
 ('c2a', [('i:columbia_lib', None, dict(hy=.8, vy=.6)), ('i:omaha_c', '回奥马哈', dict(z=1.28, x=.62, y=.42)), ('i:omaha_a', '见人就', dict(z=1.18, x=.45, y=.4)), ('i:omaha_e', '头一位', dict(z=1.05)), AR('face', '可他那时', vz=4.5, vx=.22, vy=.252), ('office50@198', '大多数人')]),
 ('c2b', [('insurance@318', None, dict(d=.42, bl=1)), ('insurance@150', '到年底', dict(d=.40, bl=1))]),
 ('c2c', [AR('head', vz=1.7, vx=.545, vy=0), AR('end', '他在结尾', vz=2.5, vx=.91, vy=.98)]),
 ('c2d', [('train55@258', None), ('insurance@190', '可到了'), ('trans46@262', '他把'), ('r:穆迪/work_clips/cx_board.mp4@3', '拿回')]),
 ('c2e', [('r:穆迪/work_clips/ny_ticker.mp4@5', None), ('selling@170', '西部保险', dict(d=.4, bl=1, bw=1))]),
 ('c2f', [('chevy55@188', None), ('tips58@25', '可后来'), ('tips58@490', '他卖掉的', dict(d=.38 if HZ else .15)), ('detroit65@153', '涨到了'), ('nine76@775', '是卖出价')]),
 ('c2g', [('vista@735', None, dict(d=.4, bl=1))]),
 ('c2h', [('tips58@60', None), ('r:穆迪/work_clips/ny_ticker.mp4@9', '卖得早')]),
 ('c2i', [('tips58@415', None), ('nine76@480', '已经是'), ('crashfoot@470', '快要破产')]),
 ('@ch3', [('nine76@500', None, dict(d=.45))]),
 ('c3a', [('dynam1@690', None), ('dynam1@270', '做到了'), ('detroit65@375', '全国每')]),
 ('c3b', [('office50@490', None), ('insurance@370', '一九七零'), ('vista@450', '把将来')]),
 ('c3c', [('insurance@420', None), ('r:内布拉斯加家具城/work_clips/al_living.mp4@1', '卖家具'), ('insurance@73', '卖保单'), ('crash70@78', '到底要赔'), ('i:geico_car20', '有的要过', dict(vx=.52, hz=1.0, hy=.5, d=.25))]),
 ('c3d', [('nine76@790', None, dict(d=.36, bl=1))]),
 ('c3e', [('mailman@330', None), ('mailman@85', '一九五一'), ('crashfoot@920', '这时候的'), ('nine76@802', '前一种', dict(d=.4, bl=1))]),
 ('c3f', [('i:geico1976', None, dict(vx=.62, hy=.45, d=.42 if HZ else .1)), ('r:穆迪/work_clips/ny_floor.mp4@62', '股价从', dict(d=.5)), ('insurance@268', '更难办'), ('insurance@175', '要等好')]),
 ('c3g', [('detroit65@245', None), ('vista@415', '他涨价'), ('nine76@740', '退出新泽西', dict(d=.30))]),
 ('c3h', [('detroit65@80', None), ('r:穆迪/work_clips/ny_floor2.mp4@14', '认定他')]),
 ('c3i', [('detroit65@785', None), ('detroit65@1070', '他在一九八零', dict(d=.42, bl=1))]),
 ('c3j', [('dc60@455', None), ('m1273@1', '低成本', dict(d=.45))]),
 ('c3k', [('i:amex1958', None, dict(vz=1.9, vx=.95, vy=.35, hz=1.7, hx=.95, hy=.3)), ('i:amex1958', '可顾客', dict(vx=.5)), ('m4779@1', '在他看来', dict(d=.45, bl=.6))]),
 ('c3l', [('r:伊斯卡/work_clips/v_omaha2.mp4@0', None), ('i:agm25b', '有人问他'), ('dynam1@813', '他说，就算'), ('nine76@730', '接着，他举')]),
 ('@sot_losing', [('sot_losing', None)]),
 ('c3m', [('r:穆迪/work_clips/ny_floor.mp4@2', None, dict(d=.42, bl=1))]),
 ('c3n', [('nine76@608', None), ('nine76@830', '涨价赶走'), ('dynam1@855', '它的市场', dict(d=.45))]),
 ('@ch4', [('m41541@1', None, dict(d=.45))]),
 ('c4a', [('detroit65@300', None), ('detroit65@340', '份额迟迟'), ('i:geico_hq', '就在这', dict(vx=.84, vz=1.1, hz=1.25, hx=.75, hy=.75)), ('vista@570', '他十八岁'), ('m914@2', '到这时')]),
 ('c4b', [('i:kiewit', None, dict(z=1.12, y=.2)), ('m40652@1', '前一半', dict(d=.42, bl=1))]),
 ('c4c', [('m4239@1', None, dict(d=.42, bl=1))]),
 ('c4d', [AR('head', vz=1.35, vx=.5, vy=0), ('m2037@2', '当年为了'), ('m1599@1', '如今为什么')]),
 ('c4e', [('r:伊斯卡/work_clips/v_omaha2.mp4@0', None), ('m42367@8', '这家公司', dict(d=.42, bl=1))]),
 ('c4f', [('m42367@0.2', None, dict(d=.36, bl=1))]),
 ('c4g', [('m4658@1', None), ('m918@1', '新客户刚来', dict(d=.42, bl=1)), ('r:穆迪/work_clips/ny_floor2.mp4@23', '单独上市'), ('i:geico_hq2', '；归了', dict(vz=1.1, vx=.35, vy=.6, hy=.62))]),
 ('c4h', [('tel70@3', None), ('tel70@64', '一九九五年'), ('m44589@1', '到二零', dict(d=.4 if HZ else .1)), ('m1469@1', '一只会'), ('m1464@1', '就这样')]),
 ('c4i', [('m242@1', None), ('m4915@6', '省掉了'), ('m18249@5', '低成本不是')]),
 ('c4j', [('m41373@5', None, dict(d=.42)), ('m2034@1', '承保利润，就是', dict(d=.42, bl=1))]),
 ('c4k', [('m2026@1', None)]),
 ('@ch5', [('m49871@1', None, dict(d=.45))]),
 ('c5a', [('m21572@1', None), ('crash70@66', '十月份'), ('m4716@1', '修车的')]),
 ('c5b', [('m241@2', None, dict(d=.45 if HZ else .15)), ('m40680@1', '在保险公司')]),
 ('c5c', [('m18247@1', None), ('m18312@1', '可一边', dict(d=.4, bl=1))]),
 ('c5d', [('m18249@1', None, dict(d=.42, bl=1))]),
 ('c5e', [('m18302@1', None), ('r:BNSF/work_clips/g_diesel.mp4@1', '却可以'), ('i:coke', '赚到的')]),
 ('c5f', [('m18263@1', None, dict(d=.4, bl=1))]),
 ('c5g', [('m40@1', None, dict(d=.15)), ('m2034@7', '盖可成本低', dict(d=.25))]),
 ('c5h', [('m18312@6', None, dict(d=.25))]),
 ('c5i', [('r:伊斯卡/work_clips/v_omaha.mp4@0', None), ('i:geico_hq2', '旗下保险', dict(d=.45, vz=1.05, vx=.4, vy=.6, hy=.6)), ('m18296@1', '从二零', dict(d=.42)), ('m5024@1', '也就是说')]),
 ('c5j', [('i:bnsf', None), ('i:sees', '买公司'), ('i:kiewit', '就是这么')]),
 ('c5k', [('i:buffett10', None, dict(hy=.2, vy=.3, hz=1.28, hx=0)), ('m2716@1', '浮存金本身', dict(d=.42)), ('m2716@6', '结果承保', dict(d=.42))]),
 ('c5l', [('nine76@765', None), ('crashfoot@396', '险些'), ('m506@1', '所以归根', dict(d=.45, bl=1))]),
 ('@ch6', [('m50134@1', None, dict(d=.5))]),
 ('c6a', [('m52427@1', None), ('m50134@6', '可在算得准')]),
 ('c6b', [('wedrive@382', None), ('m4809@1', '它既通过'), ('m4801@1', '也自己'), ('m4610@1', '直销，早就')]),
 ('c6c', [('m41540@6', None), ('m44651@1', '十六岁'), ('m4521@1', '和四十岁'), ('m11@1', '要是收', dict(d=.35, bl=1))]),
 ('c6d', [('m72@1', None), ('m64@3', '请车主'), ('m44651@6', '按他实际', dict(d=.5))]),
 ('c6e', [('i:agm25b', None, dict(vz=1.5, vx=.9, vy=.12, hz=1.35, hx=1, hy=.1)), ('m42039@1', '巴菲特说'), ('i:buffett15' if HZ else 'i:buffett15_v', '但在他看来', dict(d=.4, hz=1.3, hx=0, hy=.1) if HZ else dict(d=.12, z=1.0))]),
 ('c6f', [('i:agm25', None), ('m4716@2', '每收', dict(d=.4, bl=1))]),
 ('c6g', [('i:munger_h' if HZ else 'i:munger', None, dict(d=.5 if not HZ else .2, hz=1.0))]),
 ('c6h', [('m4331@1', None), ('m3527@1', '零件和'), ('m4766@1', '治伤'), ('m2037@7', '整个航业'), ('m4716@6', '的承保亏损', dict(d=.45))]),
 ('c6h2', [('m4603@1', None), ('m40735@1', '又大砍'), ('m42039@6', '有效保单'), ('m50134@3', '也是在')]),
 ('c6i', [('i:geico_hq', None, dict(vx=.84, vz=1.2, hz=1.12, hx=.6, hy=.6)), ('m914@8', '二零二零'), ('m39854@1', '可欠下的'), ('m72@8', '补驾驶'), ('m918@6', '又把员工', dict(d=.45))]),
 ('c6j', [('m1599@7', None), ('m1947@1', '二零二四', dict(d=.42)), ('m2865@1', '盖可是一块', dict(hz=1.4, hx=0, hy=.35)), ('i:agm25', '第二年', dict(z=1.25, x=.7)), ('m64@8', '说，定价')]),
 ('c6k', [('m4331@7', None), ('m49846@1', '二零二六', dict(d=.5, bl=.9)), ('m4603@6', '赔款多了', dict(d=.5, bl=.9))]),
 ('c6l', [('m49871@6', None), ('m40652@6', '前进保险的', dict(d=.42, bl=1))]),
 ('c6m', [('m4013@1', None), ('m4236@1', '低成本的'), ('m4074@1', '二零二四', dict(d=.42))]),
 ('c6n', [('m4013@4', None), ('m1641@1', '对手会'), ('m4236@3', '护城河不是')]),
 ('@ch7', [('m3980@1', None, dict(d=.45))]),
 ('c7a', [('m41537@1', None)]),
 ('c7b', [('train55@572', None), ('mailman@450', '他看懂的'), ('insurance@475', '当年的')]),
 ('c7c', [('nine76@732', None), ('trans46@566', '坏掉的'), ('dynam1@627', '不是赚钱', dict(o0=1.0))]),
 ('c7d', [('m42367@4', None), ('r:穆迪/work_clips/cx_quote.mp4@2', '一九五二'), ('m41540@3', '四十多年后'), ('m506@6', '他也要')]),
 ('c7e', [('m1459@1', None), ('m1459@5', '护城河也要')]),
 ('c7f', [('i:union_st', None, dict(d=.38, y=.35)), ('bigtrain@95', '要不是', dict(bw=1, d=.5, bl=1))]),
 ('c7g', [('i:buffett15', None, dict(hz=1.3, hx=0, hy=.1))]),
 ('@sot_davy', [('train55@330', None), ('selling@25', .20, dict(bw=1)), ('office50@270', .36), ('insurance@342', .52), ('vista@252', .66, dict(bw=1)), ('m28893@1', .84, dict(bw=1))]),
 ('c7h', [('train55@483', None, dict(d=.15)), ('i:buffett_ku', '二零二六', dict(vx=.35, vy=.2, hy=.10))]),
 ('c7i', [('selling@35', None, dict(bw=1)), ('selling@37', '要是他看见', dict(bw=1)), ('i:geico_hq', '后来的', dict(vx=.84, zz=(1.12, 1.0)))]),
 ('p1', [('m4658@7', None), ('m41539@1', '可换成'), ('m1947@6', '往往还是')]),
 ('p2', [('m4012@1', None), ('m307@1', '它自己不'), ('m4809@8', '这样的生意')]),
 ('p3', [('m41541@1.5', None, dict(d=.3, bl=1))]),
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


if __name__ == '__main__': print(problems()); print(len(all_refs()), 'refs')
