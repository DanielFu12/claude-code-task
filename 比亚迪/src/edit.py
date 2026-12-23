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
def G(n): return f'r:GEICO/work_clips/{n}.mp4@0'                       # 往期已截好的实拍
def DV(n): return f'r:怡安/work/dv/clip/dv_{n}.mp4@0'                    # 美国陆军工程兵团 / 海岸警卫队影像（公有领域）
def DOC(n, w=None): return ('i:doc_' + n + ('' if HZ else '_v'), w, dict(z=1.0, zz=(1, 1)))
def P(n, w=None, **o): return ('i:' + n, w, o)
def C(n, w=None, **o): return (n, w, o)
def PV(n, w=None, **o): return ('i:' + n + ('_h' if HZ else '_v'), w, dict(z=1.0, zz=(1, 1.03), **o))      # 人像让到一侧的底图（make_portrait.py）
D = lambda a, b=None: (b if b is not None else a) if HZ else a
V = [
 ('@0', [C('m4168@1')]),
 ('h1', [C('r:伊斯卡/work_clips/v_omaha.mp4@0', '伯克希尔'), C('nyse62@1090', '买进了'), C('r:穆迪/work_clips/cx_board.mp4@6', '到三月底')]),
 ('h2', [C('trade51@590'), C('lifeins@74', '也不卖'), C('m21617@1', '它替世界'), C('m4813@1', '该买什么'), C('m1711@1', '找谁来保'), C('m5280@1', '真出了事'), C(G('m18296_1'), '赔款由')]),
 ('h3', [C('m4170@1'), P('doj_hall', '美国司法部', vx=.5, zz=(1.05, 1.16)), DOC('cap', '把它告上'), DOC('olig', '起诉书里')]),
 ('h4', [C('m41192@1'), C('telegram@789', '政府担心', bw=1), C('m3672@1', '这样的生意')]),
 ('h5', [C('r:穆迪/work_clips/ny_floor2.mp4@9', d=.45, bl=.5)]),
 ('h6', [P('aon_19', hy=.12, vy=.1, zz=(1.02, 1.10)), C('nyse62@926', '一个不承担'), C(G('m18249_1'), '凭什么'), C('m314@0.5', '伯克希尔又')]),
 ('@title', [P('n_chicago', d=.25, zz=(1.02, 1.14), vx=.62, hy=.55)]),
 ('@ch1', [C('m4059@1', d=.45)]),
 ('c1a', [C(G('m4331_7')), C(G('m4915_1'), '在手机上'), C('m49806@1', '可要是')]),
 ('c1b', [C('m5276@1'), C('m4209@1', '货轮'), C('m4750@1', '产品会'), C('clock43@390', '高管', bw=1), C('m21586@1', '还可能被'), C('lifeins@453', '每一样')]),
 ('c1c', [C('m1439@1'), C('m4547@1', '哪些风险'), C('berkfire@74', '出了事'), C('lifeins@264', '怎么让'), C('clock43@364', '这些事', bw=1), C('m261@1', '所以要请')]),
 ('c1d', [C('nyse62@250'), C(G('selling_37'), '代理人通常', bw=1), C('nyse62@612', '经纪人受客户')]),
 ('c1e', [C('m4011@1'), C('m4450@1', '一家保险公司'), C('m4685@1', '那就把它', d=.5, bl=.7)]),
 ('c1f', [C('m21612@1'), P('jonathan', '十七世纪末', vx=.45, vy=.6, hy=.55, zz=(1.05, 1.22)), C('m1086@1', '船主和'), P('jonathan', '在这里打听', vz=1.9, vx=.72, vy=.75, hz=1.7, hx=.75, hy=.75, zz=(1.0, 1.1)), C('m50695@1', '愿意承保', d=.55, bl=.25), C('m21593@1', '英文里的', d=.45)]),
 ('c1g', [P('lloyds_1914', vx=.5), P('lloyds_atrium', '后来成了', hy=.45), P('lloyds_in', '直到现在', vx=.45), P('lloyds_in3', '带着单子', hy=.62)]),
 ('c1h', [C('nyse62@520'), P('GEICO/buffett_ku', '二零零四年', vx=.5, y=.25), C('m40071@0.2', '说过一句', d=.25)]),
 ('c1i', [C(G('m241_2')), P('dv_8410125', '二零二四年', vx=.45, zz=(1.02, 1.12)), C(DV('tow'), '一座大桥'), P('dv_8462872', '六人遇难', d=.25, hy=.5), P('dv_8462877', '桥身投了', hy=.6), C(DV('lift'), '最多赔'), C(DV('lift2'), '承保的是', d=.2), C(DV('pier'), '经手的'), C(DV('frame'), '当年八月')]),
 ('c1j', [C('m4547@6', d=.5, bl=.6), C('m21618@1', '先记住')]),
 ('@ch2', [C('chi31@605', d=.45)]),
 ('c2a', [C('lifeins@430')]),
 ('c2b', [P('news4', vx=.45, y=.25, zz=(1.02, 1.12)), P('news2', '六岁就', vz=1.35, vx=.45, vy=.86, hz=1.25, hx=.4, hy=.72, zz=(1.0, 1.1)), C('chi31@425', '一九二二年'), C(G('m18302_1'), '拿一百'), C('chi31@487', '在芝加哥'), C('lifeins@48', '后来他手下'), C(G('selling_35'), '挨家挨户', bw=1), C('lifeins@160', '他又买下')]),
 ('c2c', [C('lifeins@386'), C('thorne@732', '接班的'), C('lifeins@350', '七十九岁'), C('lifeins@358', '到了八月'), C('thorne@545', '买下帕特'), C('lifeins@402', '顺势请')]),
 ('c2d', [C('chi31@545'), C('telegram@233', '上任才', bw=1), C('m5246@1', '此后一路'), P('aon_up2', '一九八七年', hy=.35, zz=(1.02, 1.12))]),
 ('c2e', [C('m4495@1'), C('lifeins@128', '把斯通留下'), C('m49900@1', '以二十五点六'), P('aon_skyline', '首席执行官', hz=1.25, hx=.0, hy=.12, vx=.12, zz=(1.0, 1.1))]),
 ('c2f', [C('thorne@836')]),
 ('c2g', [C('m5280@5'), P('n_andrew', '一九九二年', vx=.5, vz=1.7, vy=.2, hz=1.9, hx=.66, hy=.17, zz=(1.0, 1.12)), C('andrew@155', '登陆美国'), C('andrew@214', '有几家小'), C(G('m18249_5'), '所以，保险公司'), P('n_hurricane', '防着最坏', hy=.36, vy=.3, zz=(1.02, 1.15))]),
 ('c2h', [C(G('m4801_1')), C(G('m49845_1'), '怡安的收入', d=.5, bl=.5), C('m261@7', '除了保险'), C(G('m4766_1'), '怎么给员工')]),
 ('c2i', [P('aon_19', vy=.75, hy=.72, zz=(1.12, 1.02)), C(G('m18249_1'), '每一百美元', d=.45, bl=.6), C('m914@1', '最大的开支'), C('m4181@1', '大约六万'), C('dataproc@600', '花在设备'), C('m4010@1', '房屋和')]),
 ('c2j', [C('r:BNSF/work_clips/g_freight.mp4@1'), C('r:BNSF/work_clips/g_ties.mp4@1', '光是维持'), C('r:BNSF/work_clips/g_ballast.mp4@1', '就得年年'), C(G('m4809_1'), '怡安的本钱'), C('r:BNSF/work_clips/g_rails.mp4@1', '用不着一直')]),
 ('c2k', [C(G('m918_1')), C(G('m18263_1'), '也舍得'), C('nyse62@1064', '从二零一二年'), C('telegram@639', '光是回购')]),
 ('c2l', [C(G('m18312_1'), d=.42), C('m4330@1', '保费一涨', d=.45), C(G('m2716_1'), '不过，', d=.45)]),
 ('@ch3', [C(G('m4236_1'), d=.42)]),
 ('c3a', [C('m39855@1'), C('m39838@6', '租间办公室'), C('lifeins@390', '雇几个人'), C('m49733@1', '为什么没人')]),
 ('c3b', [P('doj_hall2', zz=(1.02, 1.12)), C('m4170@3', '当时全球', d=.45), DOC('cap', '起诉书是原告'), P('doj_corr', '这场官司', zz=(1.02, 1.12)), C('dataproc@375', '但里面')]),
 ('c3c', [C('lifeins@70'), C('dataproc@527', '三巨头替'), C('dataproc@312', '攒下大量'), C('m1728@1', '风险有多大')]),
 ('c3d', [C('m21623@1'), C('trade51@458', '跨国公司'), C('m1947@1', '希望由'), P('n_blackmarble', '怡安的业务', zz=(1.0, 1.25), vz=1.1, hz=1.05, hy=.4)]),
 ('c3e', [C('telegram@270', bw=1), C('nyse62@256', '保险公司接到')]),
 ('c3f', [C(G('m307_1')), C('m4265@1', '韦莱韬悦的'), DOC('entry', '写给董事会')]),
 ('c3g', [C('m4813@7'), C('dataproc@406', '起诉书里'), C('m314@4', '曾经出来'), C('m39839@1', '专攻'), C('nyse62@640', '他们经验'), C('m4499@5.7', '结果，', d=.2)]),
 ('c3h', [C('m21607@1', d=.6, bl=.8)]),
 ('c3i', [P('巴菲特与苹果/apple_5th', zz=(1.02, 1.12)), P('巴菲特与苹果/iphone11', '手机用久了', zz=(1.02, 1.12)), C('m269@1', '换一台'), P('巴菲特与苹果/apple_park_aerial', '苹果靠的', zz=(1.02, 1.12)), C('m21621@1', '怡安靠的'), C('m4264@1', '道理是', d=.4)]),
 ('@ch4', [C('m3299@6', d=.45)]),
 ('c4a', [C('dataproc@532'), C(G('m241_2'), '信任，才是'), C('nyse62@692', '客户图的')]),
 ('c4b', [PV('buffett10'), C('r:穆迪/work_clips/ny_ticker.mp4@19', '一九八七年', hy=.35, g=1.5), C('nyse62@444', '别家的报价'), C('thorne@746', '有位经纪'), C('lifeins@366', '他把客户'), C('nyse62@980', '转头又')]),
 ('c4c', [C('nyse62@664', d=.5, bl=.5)]),
 ('c4d', [C('nyse62@594', d=.45, bl=.5)]),
 ('c4e', [C('m41203@1'), C('m4330@7', '起诉了'), C('m21593@7', '起诉书指控'), C('nyse62@500', '达信把客户'), C('thorne@830', '有时还让'), C('m49900@6', '装出')]),
 ('c4f', [C('m41192@7'), C('lifeins@322', '针对它的'), C('nyse62@472', '保险公司给客户'), C('thorne@800', '怡安的人'), C('thorne@770', '建议对方'), C('nyse62@564', '替客户找保险', d=.35)]),
 ('c4g', [C(G('m5024_1')), C(G('m2037_2'), '给某家', d=.45, bl=.5), C('lifeins@290', '二零零三年', d=.45)]),
 ('c4h', [C('lifeins@460'), C(G('m18249_5'), '拿出一点九', d=.35), C('m39855@6', '并且承诺'), C('clock43@410', '瑞安为', bw=1), C('m21586@6', '但公司没有')]),
 ('c4i', [C('m28901@1'), C('telegram@795', '二零一零年', bw=1), C('trade51@348', '只要遵守'), C(G('m242_1'), '三家大经纪'), DOC('mdi', '怡安二零二五年'), C('nyse62@656', '中间人到底'), C('lifeins@311', '用每一张')]),
 ('@ch5', [C('m49733@6', d=.4)]),
 ('c5a', [C('m40711@1'), C('m4299@1', '还有竞争'), DOC('bid', '司法部的'), C(G('m4809_8'), '最后只剩'), C('lifeins@410', '怡安把服务费', d=.4), C('m4547@7', '还是输了', d=.4)]),
 ('c5b', [C(G('m49846_1')), C('m4265@6', '只要还有', d=.4), C('m5253@1', '要是少了')]),
 ('c5c', [C('m4457@1'), C(G('m41541_6'), '这笔交易', d=.42)]),
 ('c5d', [C('r:穆迪/work_clips/ny_floor2.mp4@24'), C('m4168@4.5', '那时候', d=.42)]),
 ('c5e', [C(G('m307_1')), C('m4499@1', '怡安送到'), P('lloyds_in2', '都愿意跟着', zz=(1.02, 1.14)), P('GEICO/agm25b', '巴菲特在股东会', zz=(1.02, 1.12)), C('m261@5', '客户仍然'), C('lifeins@206', '所以并不')]),
 ('c5f', [P('doj_hall', vx=.2, vz=1.2, hz=1.35, hx=.2, hy=.6, zz=(1.0, 1.1)), DOC('big', '它说'), C('m4381@1', '美国企业'), DOC('lev', '开场那位')]),
 ('c5g', [C('m4493@1'), C(G('m18296_1'), '付给韦莱', d=.35), P('aon_up2', '即使付掉', hy=.7, vy=.8, d=.3, zz=(1.12, 1.02))]),
 ('c5h', [C(G('m4236_3')), P('doj_corr', '可司法部', hy=.3, vz=1.2, hz=1.2, zz=(1.1, 1.0)), C('m4068@1', '想靠吞掉')]),
 ('@ch6', [C('m3672@5', d=.45)]),
 ('c6a', [C('r:穆迪/work_clips/cx_quote.mp4@1'), C('nyse62@1040', '最多的时候', d=.5, bl=.5)]),
 ('c6b', [C('nyse62@1096', d=.5, bl=.5)]),
 ('c6c', [P('精密铸件/c_kiewit', y=.3, zz=(1.02, 1.12)), C('lifeins@259', '能查到的'), C('m314@1.5', '二零二五年十二月'), C('m4330@3', '去了摩根'), PV('abel', '二零二六年一月'), C('m41203@6', '四月，'), C('r:穆迪/work_clips/ny_floor.mp4@40', '阿贝尔卖掉')]),
 ('c6d', [C('r:伊斯卡/work_clips/v_omaha2.mp4@0'), P('GEICO/buffett15', '所以，不能说', y=.2, zz=(1.02, 1.10)), P('巴菲特与苹果/omaha_2026', '也不能说', zz=(1.02, 1.12)), C('m4166@6.3', '没有证据', d=.3)]),
 ('c6e', [C('m3299@1'), C('m4012@1', '第一件'), C('m4450@2.6', '达信的统计', d=.5, bl=.6), C('lifeins@304', '还记得'), C(G('m18263_7'), '保费跌了'), C('m918@4', '怡安靠多接'), C('m40071@6.5', '可原来的'), C('m4059@5', '已经成了')]),
 ('c6f', [C('m1728@7'), C('m144@1', '二零二六年二月', d=.55, bl=.8), C('r:穆迪/work_clips/ny_floor2.mp4@3', '几天后', d=.3), C(G('m4331_1'), '给一辆车'), C('m4445@1', '和给一家'), C('m49878@5', '可市场怕'), C('m269@5', '客户会绕过'), DOC('ai', '怡安自己也')]),
 ('c6g', [C('m42333@1'), C('m914@6', '平时它'), C('m4813@4', '就要去买'), C(G('m49871_6'), '二零二四年'), C(G('m49845_7'), '二零二六年'), C('r:穆迪/work_clips/bond_cert.mp4@1', '它又靠举债', d=.4, bl=.5), C(G('m18249_1'), '两笔加起来', d=.5, bl=.6)]),
 ('c6h', [C('r:穆迪/work_clips/ny_ticker.mp4@6'), C('telegram@633', '伯克希尔没有'), C('dataproc@600', '只能拿'), C('r:穆迪/work_clips/cx_board.mp4@2', '从二零二一年', d=.5, bl=.5)]),
 ('c6i', [P('GEICO/agm25', zz=(1.02, 1.12)), C('m4495@5', '截至二零二六年', d=.35), C(DV('far'), '就是赔了'), C('lifeins@145', '也是二零零八年')]),
 ('c6j', [P('GEICO/geico_hq', vx=.85, zz=(1.02, 1.12)), C(G('m1273_1'), '保险公司先收', d=.55, bl=.4), C(G('m18247_1'), '中间人也会'), C(G('m242_1'), '可那是要'), C('dataproc@612', '二零二五年底', d=.2), C(G('m18263_1'), '这笔钱不能')]),
 ('c6k', [P('aon_skyline', hz=1.25, hx=.0, hy=.12, vx=.12, d=.25, zz=(1.1, 1.0)), P('巴菲特与苹果/kiewit', '而伯克希尔', zz=(1.02, 1.12))]),
 ('@ch7', [C('m1086@6', d=.42)]),
 ('c7a', [C('m4263@1'), C(G('m18302_1'), '一个不承担'), C('dataproc@509', '因为大企业'), C('trade51@486', '网络和信誉'), C('m21623@1', '换掉它'), C('andrew@170', '它自己也不用')]),
 ('c7b', [C('m40076@1'), P('巴菲特与苹果/omaha_river', '它没有说', zz=(1.02, 1.12)), DOC('ltr', '不过，阿贝尔'), P('巴菲特与苹果/apple_park_dusk', '苹果、', zz=(1.02, 1.12)), P('GEICO/amex1958', '美国运通', zz=(1.02, 1.12)), P('巴菲特与可口可乐/coke_ad_1890s', '可口可乐', hz=1.1, hy=.62, vy=.3, zz=(1.02, 1.12)), P('穆迪/c_7wtc', '穆迪', zz=(1.02, 1.12)), C('m4383@1', '还有日本'), C('r:穆迪/work_clips/cx_floor.mp4@1', '另有几家'), P('aon_up2', '那份很少', d=.35, hy=.2, vy=.15, zz=(1.12, 1.02))]),
 ('c7c', [C('m28901@5.6', d=.3), P('GEICO/coke', '可口可乐', hz=1.62, hx=.68, hy=.72, zz=(1.02, 1.1)), P('台积电/c_fab18', '台积电', zz=(1.02, 1.12)), P('aon_19', '怡安，', hy=.3, zz=(1.02, 1.12))]),
 ('c7d', [C('m49878@1'), C(G('m4236_1'), '第一个问题'), C('r:穆迪/work_clips/cx_quote.mp4@5', '第二个问题'), C('m4445@6', '看这笔钱')]),
 ('c7e', [C('m4457@5.6', d=.12), P('n_london', '却不必', zz=(1.02, 1.12))]),
 ('p1', [P('BNSF/c_munger', y=.15, zz=(1.02, 1.12)), P('n_shenzhen2', '二零零八年', vz=1.02, vx=1.0, hz=2.02, hx=1.0, hy=.55, zz=(1.0, 1.08)), P('n_shenzhen', '从宣布', vz=1.3, vx=.2, hz=1.2, hx=.2, hy=.35, zz=(1.02, 1.12))]),
 ('p2', [C('m1675@1'), C('m1673@1', '凭什么')]),
 ('p3', [C('m1675@5', d=.35)]),
 ('@end', [C('m1675@5', d=.35)]),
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
