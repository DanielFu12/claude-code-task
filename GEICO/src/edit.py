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
def BK(n): return f'r:伯克希尔/work_clips/{n}.mp4@0'
def BY(n): return f'r:比亚迪/work_clips/{n}.mp4@0'
def AO(n): return f'r:怡安/work_clips/{n}.mp4@0'
def BS(n, t, e='mp4'): return f'r:比亚迪/work/src_dl/{n}.{e}@{t}'          # 往期原片重新取段（截好的片段不够长时）
V = [
 ('@0', [('bigtrain@95', None, dict(bw=1))]),
 ('h1', [('train55@168', '二十岁'), ('bigtrain@110', '坐火车', dict(bw=1)), ('i:union_st', '去华盛顿', dict(y=.35)), ('dc40@156', '找一家')]),
 ('h2', [('office50@282', None), ('selling@35', '关着门', dict(bw=1)), ('selling@37', '一直敲', dict(bw=1))]),
 ('h3', [('detroit65@92', None, dict(bw=1)), (BK('office50_355'), '那个人', dict(bw=1)), (AO('thorne_730'), '大约四个', dict(bw=1))]),
 ('h4', [(AO('tele46_525.mp4_0'), None, dict(bl=1, d=.35))]),
 ('h5', [('i:article', None, dict(hz=1.45, hx=.55, hy=0)) if HZ else ('i:article_head_v', None, dict(z=1.0)), ('lifeins@300', '押在了'), (BK('news50_440'), '可到了', dict(bw=1)), (AO('nyse62_1167'), '他把股票'), (AO('bank47_432.mp4_0'), '拿回')]),
 ('h6', [('chevy55@205', None), ('dynam1@630', '他卖掉的'), ('detroit65@195', '涨到了'), ('sf72@100', '一百三十')]),
 ('h7', [('wcb75@206', None), ('crash70@89', '这家公司濒临'), (AO('nyse62_1059'), '他执掌的'), (BK('net95_65.3'), '一九九六'), (BY('bf_corp_3'), '买下了')]),
 ('h8', [('i:geico_hq2', None, dict(vz=1.45, vx=.30, vy=.50, hy=.52, hz=1.12, hx=.35)), ('dynam1@830', '卖的是'), (BY('bf_lay_14'), '同一家公司')]),
 ('@title', [(BY('bf_night_2'), None)]),
 ('@ch1', [('lifeins@130', None, dict(d=.45))]),
 ('c1a', [(AO('telegram_789'), None), (AO('lifeins_311'), '六楼的'), (AO('bank47_390.mp4_0'), '后来当上了')]),
 ('c1b', [('lifeins@156', None), ('bus46@430', '的车险')]),
 ('c1c', [('wheels27@285', None), ('wheels27@312', '汽车刚刚'), ('wheels27@410', '美国的大'), ('lifeins@400', '谁也不靠'), ('selling@28', '它们争的'), ('selling@320', '谁给的佣金'), ('selling@45', '代理人就')]),
 ('c1d', [('selling@150', None, dict(d=.42, bl=1))]),
 ('c1e', [('wedrive@112', None), ('wedrive@322', '古德温的办法'), ('wedrive@105', '直接跟', dict(d=.30))]),
 ('c1f', [('lifeins@425', None), ('lifeins@96', '企业买'), ('bus46@249', '可车险'), ('horses@128', '对有车的人'), ('horses@662', '又不便宜'), (BK('money47_358'), '中间多一层')]),
 ('c1g', [('dc40@170', None), ('dc40@478', '早年它'), ('post56@200', '靠寄信'), ('post56@540', '保费最多')]),
 ('c1h', [('lifeins@310', None), AR('profit', '一九五零', d=.72, vz=2.4, vx=.47, vy=1)]),
 ('c1i', [('lifeins@450', None), ('selling@440', '又没有代理人'), ('lifeins@386', '可还有', dict(d=.5))]),
 ('c1j', [('bus46@104', None), ('lifeins@270', '巴菲特回忆说'), ('lifeins@124', '在各家'), ('lifeins@501', '当时整家'), ('lifeins@352', '却没有', dict(d=.24 if HZ else 0))]),
 ('c1k', [(AO('lifeins_366'), None), ('selling@145', '这些公司'), ('selling@158', '一旦改成', dict(d=.42, bl=1))]),
 ('c1l', [(AO('nyse62_26'), None, dict(bw=1)), ('i:columbia', '他后来成了', dict(y=.75, z=1.12)), ('lifeins@325', '巴菲特正是', dict(bl=1, d=.28)), ('dc40@226', '查到公司'), ('train55@212', '才坐上')]),
 ('c1m', [('i:costco', None), ('i:nfm', '内布拉斯加'), ('i:geico_hq', '盖可靠的是', dict(vx=.86, vz=1.05)), (BK('bf_corp_12'), '做法不同', dict(d=.4, bl=1))]),
 ('@ch2', [('train55@535', None, dict(d=.45))]),
 ('c2a', [('i:columbia_lib', None, dict(hy=.8, vy=.6)), ('i:omaha_c', '回奥马哈', dict(z=1.28, x=.62, y=.42)), ('i:omaha_a', '见人就', dict(z=1.18, x=.45, y=.4)), ('i:omaha_e', '头一位', dict(z=1.05)), AR('face', '可他那时', vz=4.5, vx=.22, vy=.252), ('office50@197', '大多数人')]),
 ('c2b', [('lifeins@320', None, dict(d=.42, bl=1)), ('lifeins@470', '到年底', dict(d=.40, bl=1))]),
 ('c2c', [AR('head', vz=1.7, vx=.545, vy=0), AR('end', '他在结尾', vz=2.5, vx=.91, vy=.98)]),
 ('c2d', [('train55@258', None), ('lifeins@32', '可到了'), (AO('nyse62_1125'), '他把'), (BK('money47_374'), '拿回')]),
 ('c2e', [(AO('nyse62_1106.3'), None), ('selling@170', '西部保险', dict(d=.4, bl=1, bw=1))]),
 ('c2f', [('chevy55@188', None), ('tips58@35', '可后来'), ('tips58@243', '他卖掉的', dict(d=.38 if HZ else .15)), ('detroit65@153', '涨到了'), ('tips58@484', '是卖出价')]),
 ('c2g', [(BS('mj_note', 6), None, dict(d=.4, bl=1))]),
 ('c2h', [('tips58@298', None), (AO('telegram_633'), '卖得早')]),
 ('c2i', [('tips58@338', None), ('detroit65@742', '已经是'), ('crash70@97', '快要破产')]),
 ('@ch3', [('sf72@60', None, dict(d=.45))]),
 ('c3a', [('dynam1@690', None), ('dynam1@270', '做到了'), ('detroit65@375', '全国每')]),
 ('c3b', [('office50@490', None), ('detroit65@291', '一九七零'), ('lifeins@496', '把将来')]),
 ('c3c', [('lifeins@262', None), ('i:furn39', '卖家具', dict(vx=.55, y=.35, zz=(1.0, 1.05))), ('lifeins@150', '卖保单'), ('crash70@78', '到底要赔'), ('i:geico_car20', '有的要过', dict(vx=.52, hz=1.0, hy=.5, d=.25))]),
 ('c3d', [('sf72@140', None, dict(d=.36, bl=1))]),
 ('c3e', [('post56@270', None), ('post56@236', '一九五一'), ('crash70@289', '这时候的'), ('sf72@85', '前一种', dict(d=.4, bl=1))]),
 ('c3f', [('i:geico1976', None, dict(vx=.62, hy=.45, d=.42 if HZ else .1)), (AO('nyse62_1185'), '股价从', dict(d=.5)), ('lifeins@74', '更难办'), ('lifeins@26', '要等好')]),
 ('c3g', [('detroit65@842', None), ('wcb75@548', '他涨价'), ('wcb75@467', '退出新泽西', dict(d=.30))]),
 ('c3h', [('detroit65@80', None), (AO('nyse62_1088'), '认定他')]),
 ('c3i', [('detroit65@785', None), ('detroit65@1064', '他在一九八零', dict(d=.42, bl=1))]),
 ('c3j', [('detroit65@507', None), ('dynam1@504', '能活过来'), ('dynam1@406', '可还有'), (BS('bf_waves', 8), '低成本', dict(d=.35))]),
 ('c3k', [('i:amex1958', None, dict(vz=1.9, vx=.95, vy=.35, hz=1.7, hx=.95, hy=.3)), ('i:amex1958', '可顾客', dict(vx=.5)), ('m4766@4', '在他看来', dict(d=.45, bl=.6))]),
 ('c3l', [('i:agm15', None, dict(vx=.12, vz=1.2, vy=.4)), ('i:agm25b', '有人问他'), ('dynam1@813', '他说，就算'), ('wcb75@214', '接着，他举')]),
 ('@sot_losing', [('sot_losing', None)]),
 ('c3m', [(BS('bf_corp', 1), None, dict(d=.42, bl=1))]),
 ('c3n', [('tips58@153', None), ('dynam1@600', '涨价赶走'), ('dynam1@855', '它的市场', dict(d=.45))]),
 ('@ch4', [('m41541@1', None, dict(d=.45))]),
 ('c4a', [('detroit65@300', None), ('detroit65@340', '份额迟迟'), ('i:geico_hq', '就在这', dict(vx=.84, vz=1.1, hz=1.25, hx=.75, hy=.75)), ('lifeins@507', '他十八岁'), ('m914@2', '到这时')]),
 ('c4b', [('i:kiewit', None, dict(z=1.12, y=.2)), ('m18296@1', '前一半', dict(d=.42, bl=1))]),
 ('c4c', [(BY('bf_corp_25'), None, dict(d=.42, bl=1))]),
 ('c4d', [AR('head', vz=1.35, vx=.5, vy=0), (AO('telegram_639'), '当年为了'), ('m307@1', '如今为什么')]),
 ('c4e', [(BY('bf_dial_2'), None), (BS('bf_day', 28, 'mov'), '这家公司', dict(d=.42, bl=1))]),
 ('c4f', [(BS('bf_traf', 10), None, dict(d=.36, bl=1))]),
 ('c4g', [('m40711@1', None), ('m918@1', '新客户刚来', dict(d=.42, bl=1)), (AO('nyse62_1155'), '单独上市'), ('i:geico_hq2', '；归了', dict(vz=1.1, vx=.35, vy=.6, hy=.62))]),
 ('c4h', [('tel70@3', None), ('tel70@64', '一九九五年'), ('m4330@1', '到二零', dict(d=.4 if HZ else .1)), ('gecko@16', '一只会')]),
 ('c4i', [('m242@1', None), ('m4915@1', '省掉了'), ('m18249@5', '低成本不是')]),
 ('c4j', [(BS('bf_traf', 0), None, dict(d=.42)), ('m18302@1', '承保利润，就是', dict(d=.42, bl=1))]),
 ('c4k', [(BS('bf_storm', 6), None)]),
 ('@ch5', [('m18247@1', None, dict(d=.45))]),
 ('c5a', [(BY('bf_wint_10'), None), ('crash70@66', '十月份'), (BY('voa_shop_142'), '修车的')]),
 ('c5b', [('m241@2', None, dict(d=.45 if HZ else .15)), ('m4809@1', '在保险公司')]),
 ('c5c', [('m18247@2.4', None), ('m18312@1', '可一边', dict(d=.4, bl=1))]),
 ('c5d', [('m18249@1', None, dict(d=.42, bl=1))]),
 ('c5e', [('m18302@5', None), (AO('nyse62_594'), '却可以'), ('i:coke', '赚到的')]),
 ('c5f', [('m18263@1', None, dict(d=.4, bl=1))]),
 ('c5g', [('m307@4', None, dict(d=.15)), (BS('bf_lay', 11), '盖可成本低', dict(d=.25))]),
 ('c5h', [('m18312@6', None, dict(d=.25))]),
 ('c5i', [(AO('omaha_fly_126'), None), ('i:geico_hq2', '旗下保险', dict(d=.45, vz=1.05, vx=.4, vy=.6, hy=.6)), ('m18296@4', '从二零', dict(d=.42)), ('m5024@1', '也就是说')]),
 ('c5j', [('i:bnsf', None), ('i:sees', '买公司'), ('i:kiewit', '就是这么')]),
 ('c5k', [('i:buffett10', None, dict(hy=.2, hz=1.28, hx=0)) if HZ else ('i:怡安/buffett10n_v', None, dict(z=1.0)), ('m2716@1', '浮存金本身', dict(d=.42)), (BY('bf_waves2_35'), '结果承保', dict(d=.42))]),
 ('c5l', [('detroit65@873', None), ('crash70@105', '险些'), (BK('bf_day_14'), '所以归根', dict(d=.45, bl=1))]),
 ('@ch6', [(BY('bf_night_7'), None, dict(d=.5))]),
 ('c6a', [(BY('bf_day_20'), None), ('lane@139', '可在算得准')]),
 ('c6b', [('wedrive@378', None), ('m4809@7', '它既通过'), ('m4801@1', '也自己'), ('m1711@1', '直销，早就')]),
 ('c6c', [('lane@134', None), ('lane@105.6', '合适的'), ('tips58@252', '十六岁'), ('tips58@278.6', '和四十岁'), (BY('bf_wint_50'), '要是收', dict(d=.35, bl=1))]),
 ('c6d', [('smart@57', None), ('tcram@28', '请车主'), (BK('bf_night_4'), '按他实际', dict(d=.5))]),
 ('c6e', [('i:agm25b', None, dict(vz=1.5, vx=.9, vy=.12, hz=1.35, hx=1, hy=.1)), ('lane@75.2', '巴菲特说'), ('i:buffett15' if HZ else 'i:怡安/buffett15n_v', '但在他看来', dict(d=.4, hz=1.3, hx=0, hy=.1) if HZ else dict(d=.12, z=1.0))]),
 ('c6f', [('i:agm25', None), ('m914@4', '每收', dict(d=.4, bl=1))]),
 ('c6g', [('i:munger_h' if HZ else 'i:munger', None, dict(d=.5 if not HZ else .2, hz=1.0))]),
 ('c6h', [('m4331@1', None), (BY('voa_shop_126'), '零件和'), ('crash70@40.5', '治伤'), (BY('bf_lay_14'), '整个航业'), ('smart@94', '的承保亏损', dict(d=.45))]),
 ('c6h2', [(BY('voa_shop_162'), None), (BY('tl_city_1'), '又大砍'), ('tcram@16', '有效保单'), (BS('bf_nyc', .4), '也是在')]),
 ('c6i', [('i:geico_hq', None, dict(vx=.84, vz=1.2, hz=1.12, hx=.6, hy=.6)), ('m914@6', '二零二零'), ('m1728@1', '可欠下的'), ('smart@146', '补驾驶'), ('m918@6', '又把员工', dict(d=.45))]),
 ('c6j', [(BY('bf_day_8'), None), (BS('bf_lay', 18), '二零二四', dict(d=.42)), ('i:geico_hq2', '盖可是一块', dict(hz=1.4, hx=0, hy=.35)), ('i:agm25', '第二年', dict(z=1.25, x=.7)), ('tcram@57', '说，定价')]),
 ('c6k', [('m4331@7', None), ('m49846@1', '二零二六', dict(d=.5, bl=.9)), (BY('voa_shop_146'), '赔款多了', dict(d=.5, bl=.9))]),
 ('c6l', [('m49845@1', None), (BS('bf_traf', 18), '前进保险的', dict(d=.42, bl=1))]),
 ('c6m', [('m4236@1', None), (BY('bf_dock_8'), '低成本的'), (BS('bf_fog', 2), '二零二四', dict(d=.42))]),
 ('c6n', [('m4236@3', None), ('m40071@0.2', '对手会'), ('m4068@1', '护城河不是')]),
 ('@ch7', [(BY('bf_sunr_1'), None, dict(d=.45))]),
 ('c7a', [(BY('bf_fog_8'), None)]),
 ('c7b', [('train55@572', None), ('post56@476', '他看懂的'), ('lifeins@377', '当年的')]),
 ('c7c', [('wcb75@467', None), ('crash70@119', '坏掉的'), ('dynam1@627', '不是赚钱', dict(o0=1.0))]),
 ('c7d', [(BY('bf_corp_15'), None), (AO('nyse62_33'), '一九五二'), ('m40711@5', '四十多年后'), ('i:geico_hq2', '他也要', dict(vz=1.3, vx=.32, vy=.5, hy=.55, hz=1.2, hx=.4))]),
 ('c7e', [(BY('bf_fog_14'), None), ('m4068@5', '护城河也要')]),
 ('c7f', [('i:union_st', None, dict(d=.38, y=.35)), ('bigtrain@95', '要不是', dict(bw=1, d=.5, bl=1))]),
 ('c7g', [('i:buffett15', None, dict(hz=1.3, hx=0, hy=.1)) if HZ else ('i:怡安/buffett15n_v', None, dict(z=1.0))]),
 ('@sot_davy', [('dc40@599', None), ('dc40@498.8', .20), ('detroit65@92', .30, dict(bw=1)), (BK('office50_355'), .50, dict(bw=1)), ('lifeins@454', .66), ('dc40@536', .84)]),
 ('c7h', [('train55@483', None, dict(d=.15)), ('i:buffett_ku' if HZ else 'i:怡安/buffettkun_v', '二零二六', dict(hy=.10) if HZ else dict(z=1.0))]),
 ('c7i', [('selling@35', None, dict(bw=1)), ('selling@37', '要是他看见', dict(bw=1)), ('i:geico_hq', '后来的', dict(vx=.84, zz=(1.12, 1.0))), ('i:bnsf', .905), ('i:buffett10', 1.031, dict(hy=.2, hx=0, zz=(1.28, 1.36), d=.2)) if HZ else ('i:怡安/buffett10n_v', 1.031, dict(zz=(1.0, 1.05), d=.2))]),
 ('p1', [(BY('bf_lay_3'), None), ('m49806@1', '可换成'), ('m4809@4', '往往还是')]),
 ('p2', [('m4012@1', None), ('m307@1', '它自己不'), ('m4801@6', '这样的生意')]),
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
    for k in range(1, len(starts)):                             # 原声一说完就切走，不停在说话人脸上，也不掉黑
        if starts[k - 1][1] == 'sot_losing': q = SEG['sot_losing']; starts[k] = (min(starts[k][0], q['start'] + q['dur'] + .22), *starts[k][1:])
    return [(t, starts[k + 1][0] if k + 1 < len(starts) else TOTAL, r, o) for k, (t, r, o) in enumerate(starts)]


def need():
    """每条素材需要的时长（含叠化余量）"""
    n = {}
    for a, b, r, o in cut_list(): n[r] = max(n.get(r, 0), (b - a) * o.get('sp', 1) + 0.6)
    return n


if __name__ == '__main__': print(problems()); print(len(all_refs()), 'refs')
