"""S01E07《一杯20块的奶茶，老板到底赚多少？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
规矩：
  · 示例账的画面，右上角都挂“示例账 · 按假设估算”；上市公司的真实数据不挂，另写资料名。
  · 讲亏损、关店的几句，不清晰露出任何能认出的店铺，只用街景、航拍或虚化底。
  · 分层杯（CupStack）是贯穿 00 / 01 / 03 / 06 章的道具：米白 = 材料，灰 = 服务费，绿 = 剩下的，黄 = 老板的，空层 = 没收到的钱。
  · 盈亏平衡图（BreakEven）贯穿 02 / 03 章：同一张图，只移动线和点。

章节与画面大纲（旁白句号 → 画面）；H01–H08 是加进来的“好好告个别”热点，连麦、弹幕、手机竖屏都是自制示意，不用任何主播的画面和声音：
00 一杯二十块  H01 灯泡熄灭 → H02 手机告别视频、弹幕 → H03 硬币 → L01 奶茶、泡茶、水果、杯子快切 → L02 分层杯：六七块 / 剩下归谁？ → L03 每 ¥100 材料 ¥34 → L04–05 奈雪 −2.43 亿、古茗 +25.7 亿 → L06 递出一杯 → L07 三步路线 → L08 四盏灰灯 → L09 栏目名
01 拆开一杯    L10–11 示例账声明 → L12 ¥20 → L13–14 没收到的钱 → L15–16 古茗 16.2 → 约 12 → L17–20 分层杯逐层拆 → L21 每杯多 ¥8 → L22–23 单位经济模型 → L24 房租工资还没付
02 第三百杯    H04 连麦：转一圈、三个追问 → H05 ¥8 够不够付 → L25–28 每月四笔账 → L29–31 平衡图、300 杯 → L32 2.4 分钟一杯 → L33–34 三百个杯子、第 301 杯 → L35–37 400 杯 / 250 杯 → L38–39 两杯一样的奶茶 → H06 连麦：营业额 → 没过平衡线 → L40–41 456 杯、313 单
03 少收两块    L42–43 房租 +21 杯 → L44–46 实收 −2 元，400 杯 → L47 对比 → L48 白忙 → L49–54 奈雪 2025 → L55–57 2026 上半年 → L58 能涨价吗
04 三十六万    L59–60 本钱 → L61–65 回本进度格 → L66 老板的时间 → H07 签约前该算清 → L67–70 招股书里的利润 → L71–73 多问一句
05 两种老板    L74–75 → L76–79 奈雪每 ¥100 → L80–84 古茗 → L85–86 → L87–90 开关店
06 巴芒眼光    L91–95 牙仙子 → L96–102 四盏灯 → L103–104 → L105–107 回到那杯奶茶 → H08 灯再次熄灭 → L108 第几杯 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (PriceTag, LedgerTable, BarChart, StackBar, CompareTable, CrossSection, SliderGauge, QuoteCard, VerdictCard, DotMatrix,
                        TitleCard, Headline, CarryTag, Chips, CupStack, BreakEven, CupGrid, Payback, LiveCall, PhoneClip, Danmaku)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 2000 年致股东信')
DEMO = '示例账 · 按假设估算'
CUPS = lambda b: f'{b:.0f} 杯/天'


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    ids = [l['id'] for l in T.d['lines']]
    cuts = {a: (E(a) + S(b)) / 2 for a, b in zip(ids, ids[1:])}               # 两句之间的停顿中点下刀
    c = {k: cuts[f'L{k:02d}'] for k in range(1, 108)}; h = {k: cuts[f'H{k:02d}'] for k in range(1, 9)}
    c[28] += 0.6                                  # “七万二”是全片的底数，多停一会儿再切
    t_main = T.end + 1.0                          # 最后一句说完留 1 秒
    t_end = t_main + 7.0                          # 署名卡 7 秒，然后进品牌片尾
    shots, overlays = [], []

    def foot(clip, t0, t1, at=0.0, until=None, comps=(), label=None):
        """实拍镜头：素材区间 [at, until]；不够长时略放慢（≥ 0.8 倍），再不够就报错"""
        L = F.length(clip) if until is None else until
        need = (t1 + 0.15) - t0; avail = L - at - 0.05
        sp = min(1.0, avail / need)
        assert sp >= 0.8, f'{clip} 不够长：需要 {need:.2f}s，只有 {avail:.2f}s（{t0:.1f}–{t1:.1f}）'
        d = dict(kind='footage', t0=t0, t1=t1, clip=clip, at=at, label=label or F.meta[clip]['label'], comps=list(comps))
        if sp < 0.999: d['speed'] = round(sp, 3)
        shots.append(d)

    def info(clip, t0, t1, comps=(), at=0.0, dark=0.44, kind='infographic'):
        shots.append(dict(kind=kind, t0=t0, t1=t1, clip=clip, at=at, dark=dark, comps=list(comps)))

    def demo(t0, t1):
        overlays.append(CarryTag(DEMO, t0, out=t1 - 0.3))
    tag = lambda s, t, **k: CarryTag(s, t, **k)
    tag2 = lambda s, t, **k: CarryTag(s, t, y=244, **k)          # 示例账小牌在的时候，内容小牌往下挪一行
    H = Headline
    CUPX = dict(x=800, y=610, h=530)

    # ================================================================ 00 一杯二十块
    BYE = '那就好好告个别吧'
    foot('cv_bulb', 0.0, h[1], at=6.55 - (E('H01') - 0.05), comps=[H('“' + BYE + '”', 0.0, x=1400, y=500, size=92, color='white')])          # 灯在说完时灭掉
    t, t2, t3 = WT('H02', '常看'), WT('H02', '把它'), WT('H02', '主角')
    info('cv_closed', h[1], t, [PhoneClip(F, 'cv_closed', '那就好好\n告个别吧', h[1] + 0.05, t_cap=WT('H02', '这样的'), x=560, y=536, h=740, cx=0.36, size=58),
                                  H('关店那天的', WT('H02', '关门') - 0.25, x=1290, y=450, size=66, color='white'), H('告别视频', WT('H02', '告别视频') - 0.15, x=1290, y=580, size=130)], dark=0.36)
    foot('mk_cafe_phone', t, t2, comps=[tag('一句话，被网友玩成了梗', t + 0.15)])
    foot('fl_four', t2, h[2])
    w1 = WT('H02', '玩成')
    overlays.append(Danmaku([(BYE, t2 - 0.5, 1), ('先转一圈，看看周围', t2 - 0.1, 4), (BYE, t2 + 0.35, 6, 'yellow'), ('奶茶店？', t2 + 0.6, 0), (BYE, t2 + 0.9, 3), ('房租多少？', t2 + 1.25, 5), (BYE, t2 + 1.6, 2, 'yellow'),
                             (BYE, t2 + 1.9, 0), (BYE, t2 + 2.2, 7), (BYE, t2 + 2.5, 4), (BYE, t2 + 2.7, 1)], out=h[2] - 0.25, dur=5.0))
    overlays.append(H('弹幕为示意', t2, x=1770, y=868, size=24, color='white', out=h[2] - 0.25))
    foot('cv_coins', h[2], h[3], at=1.5, comps=[H('亏掉的，都是真金白银', WT('H03', '亏掉'), y=830, size=88)])
    a, b, d = WT('L01', '茶叶'), WT('L01', '水果'), WT('L01', '再加上')
    foot('fl_two', h[3], a, comps=[PriceTag(WT('L01', '二十块'), 20, '', '一杯奶茶', x=1480, y=520, scale=1.3)])
    foot('mk_teabag', a, b)
    foot('cv_orange', b, d, at=2.0)
    e = WT('L01', '成本大概')
    foot('fl_straws', d, e)
    foot('mk_milk_ice', e, c[1], at=1.0, comps=[PriceTag(WT('L01', '六七块'), '6–7', '', '材料、杯子和吸管', x=1420, y=470, scale=1.2)])
    info('fl_two', c[1], c[2], [CupStack([dict(name='剩下的十几块，归谁？', v=13.5, c='green', t=WT('L02', '剩下'), val='?'), dict(name='材料和杯子', v=6.5, c='cream', t=c[1] + 0.05, val='¥6–7')],
                                         title='一杯 ¥20 的奶茶', t_in=c[1], **CUPX)], at=1.0)
    t = WT('L03', '以直营店')
    foot('sh_northbund', c[2], t, comps=[tag('先看两家上市公司', S('L03') + 0.1)])
    t2 = WT('L03', '材料只') - 0.5
    foot('fl_milk_shelf', t, t2, comps=[tag('奈雪的茶 · 直营店为主 · 2025 年', t + 0.1)])
    t = t2
    info('fl_juicebar', t, c[3], [StackBar('奈雪的茶 · 2025 年 · 每收入 ¥100', [('茶叶、牛奶、水果、包装等材料', 34, 'cream', WT('L03', '材料只')), ('其他', 66, 'grey', WT('L03', '材料只') + 0.55)],
                                                x=960, y=520, w=1400, h=130, fmt='¥{:.0f}', t_in=t + 0.1, note='奈雪的茶 2025 年年报 · 集团口径', val_size=64)])
    info('cv_bw_bar', c[3], c[4], [H('奈雪的茶 · 2025 年', WT('L04', '可这一年') + 0.1, y=330, size=52, color='white'), H('−2.43 亿元', WT('L04', '亏了'), y=490, size=150, color='red'),
                                   H('全年净利润', WT('L04', '两亿'), y=630, size=48, color='white')])
    t = WT('L05', '同一年') - 0.3
    foot('fl_reefer', c[4], t, comps=[tag('古茗：主要给加盟店供货', WT('L05', '古茗'))])
    info('fl_counter', t, c[5], [BarChart('2025 年，两家公司赚了多少（亿元）', [
        ('奈雪的茶', -2.43, 'red', t + 0.15, '−2.43', t + 0.1), ('古茗', 25.7, 'green', WT('L05', '二十五亿'), '+25.7', t + 0.3)],
        lo=-5, hi=30, x=960, y=500, w=1440, label_w=260, row_h=120, t_in=t + 0.05, fmt='{:g}', caption='两家公司 2025 年年报 · 古茗为经调整利润，去掉了跟上市有关的一次性收益和开支')])
    t = WT('L06', '那自己')
    foot('wh_crowd', c[5], t, comps=[Chips([('奈雪：亏', WT('L06', '有的公司'), 'red'), ('古茗：赚', WT('L06', '有的公司', 1), 'green')], y=820, size=60)])
    foot('cv_handover', t, c[6], comps=[PriceTag(WT('L06', '二十块'), 20, '', '卖一杯', x=1480, y=420, scale=1.1), H('自己掏钱开店的老板，到底能赚多少？', WT('L06', '到底'), y=830, size=80)])
    a, b = WT('L07', '再算'), WT('L07', '然后')
    foot('mk_swirl', c[6], a, comps=[tag('① 把一杯奶茶拆开', WT('L07', '先把'))])
    foot('fl_cups', a, b, comps=[tag('② 每天要卖多少杯才不亏', a + 0.2)])
    foot('mk_coins', b, c[7], comps=[tag('③ 投进去的本钱，多久能回来', b + 0.2)])
    G4 = [(n, 'green', '', NEVER) for n in ('护城河', '定价权', '资本回报', '现金流')]
    t = WT('L08', '判断') - 0.3
    foot('brk_2025', c[7], t, comps=[tag('巴菲特和芒格的眼光', WT('L08', '巴菲特'))])
    info('brk_2025', t, c[8], [VerdictCard(G4, title='开奶茶店，是不是一门好生意？', x=960, y=500, w=1000, t_in=t + 0.1)], dark=0.42)
    info('mk_chinatown', c[8], c[9], [TitleCard('看懂「身边的生意」', WT('L09', '欢迎'), sub='第 7 集 · 一杯20块的奶茶，老板到底赚多少？', y=480, size=120, sub_color='white')], kind='title', dark=0.6, at=2.0)

    # ================================================================ 01 拆开一杯
    t = WT('L10', '没有哪')
    foot('fl_street_comm', c[9], t, comps=[Chips([('房租', WT('L10', '房租')), ('人工', WT('L10', '人工')), ('客流', WT('L10', '客流'))], y=820, size=56)])
    foot('cv_crossing', t, c[10], comps=[tag('没有哪一本账，能代表所有的奶茶店', t + 0.1)])
    t = WT('L11', '示例账') - 0.25
    foot('mk_notes', c[10], t)
    info('mk_notes', t, c[11], [TitleCard('下面是一本「示例账」', t + 0.05, sub='数字参照上市公司的公开资料来设定，不是哪一家真实店铺的账', t_sub=WT('L11', '数字参照'), size=110, sub_color='white')], kind='title', dark=0.4)
    demo(c[11] + 0.1, c[14])
    t = WT('L12', '菜单上')
    foot('fl_street_town', c[11], t, comps=[tag2('假设：一家加盟奶茶店，6 个店员', S('L12') + 0.1)])
    foot('mk_menu_point', t, c[12], comps=[PriceTag(WT('L12', '二十块'), 20, '', '菜单价', x=1500, y=770, scale=1.2)])
    info('fl_table', c[12], c[13], [CupStack([dict(name='', v=15, c='cream', t=NEVER), dict(name='根本没收到的钱', v=5, c='red', t=WT('L13', '而是'), val='?', empty=WT('L13', '没收到'))],
                                             title='一杯 ¥20 的奶茶', t_in=c[12] + 0.05, **CUPX)])
    t = WT('L14', '外卖平台'); t2 = WT('L14', '都会让')
    foot('cv_phone_scroll', c[13], t, comps=[Chips([('优惠券', WT('L14', '优惠券')), ('满减', WT('L14', '满减'))], y=820, size=56)])
    foot('fl_rider_bj2', t, t2, comps=[Chips([('外卖平台的抽成', t), ('店家承担的配送费', WT('L14', '店家承担'))], y=820, size=56)])
    foot('fl_rider_red', t2, c[14], comps=[Chips([('¥20', WT('L14', '二十块')), ('缩水', WT('L14', '缩水'), 'red')], y=820, size=64, arrows=True)])
    t = WT('L15', '二〇二三年')
    foot('mk_paperwork', c[14], t, comps=[tag('可以参照：古茗的招股书', WT('L15', '可以参照'))])
    t2 = WT('L15', '商品销售额') - 0.3
    foot('cv_squeeze', t, t2, comps=[tag('2023 年 · 古茗的门店 · 平均每卖一杯', t + 0.1)])
    t = t2
    c16 = max(c[16], WT('L16', '七五折') + 1.8)                # 七五折至少看 1.8 秒再换杯子
    info('cv_cash_in', t, c16, [
        BarChart('古茗的门店 · 2023 年 · 平均每卖一杯', [
            ('商品销售额', 16.2, 'white', WT('L15', '十六块'), '¥16.2', WT('L15', '商品销售额')), ('店里实际收到', 12.2, 'yellow', WT('L15', '十二块'), '约 ¥12', WT('L15', '店里实际'))],
            lo=0, hi=19, x=960, y=470, w=1440, label_w=330, row_h=120, t_in=t + 0.1, fmt='{:g}', out=c16 - 0.3, caption='古茗招股书 · “实际收到”是按加盟店的利润和利润率倒推的'),
        H('一年的利润 ¥376,000 ÷ 利润率 20.2% ÷ 15.2 万杯 ≈ ¥12.2', WT('L15', '利润和'), y=790, size=44, color='white', out=WT('L16', '七五折') - 0.35),
        H('约等于打了个七五折', WT('L16', '七五折'), y=790, size=72, out=c16 - 0.3)])
    demo(c16 + 0.1, c[24])
    # 分层杯：跨 L17–L20 一直留着，逐层拆开
    s17, s18, s20 = WT('L17', '二十块'), WT('L18', '算六块'), WT('L20', '还剩')
    overlays.append(CupStack([dict(name='', v=15, c='cream', t=NEVER), dict(name='没收到的钱', v=5, c='red', t=c16 + 0.1, empty=WT('L17', '店里实收'))],
                             title='一杯 ¥20 的奶茶', t_in=c16 + 0.05, spans=[(0, 0, '实收 ¥15', WT('L17', '十五块'))], out=c[17] - 0.3, **CUPX))
    info('fl_table', c16, c[17], [])
    t = WT('L18', '茶叶'); t2 = WT('L18', '加上')
    foot('cv_teabag', c[17], t, comps=[tag2('第二笔：材料', S('L18') + 0.1)])
    foot('fl_condensed', t, t2)
    foot('fl_cups', t2, s18 - 0.1, at=1.5)
    overlays.append(CupStack([dict(name='还剩下的', v=8, c='green', t=s20), dict(name='交给品牌的服务费', v=1, c='grey', t=WT('L19', '服务费')), dict(name='材料、杯子和吸管', v=6, c='cream', t=s18),
                              dict(name='没收到的钱', v=5, c='red', t=s18 - 0.2, empty=s18 - 0.2)],
                             title='一杯 ¥20 的奶茶', t_in=s18 - 0.1, spans=[(0, 2, '实收 ¥15', s18)], out=c[20] - 0.3, **CUPX))
    info('mk_milk_ice', s18 - 0.1, c[19], [], dark=0.38)
    info('mk_milk_ice', c[19], c[20], [], dark=0.38)
    t = WT('L21', '可以拿去')
    foot('mk_lid', c[20], t, comps=[PriceTag(WT('L21', '八块钱'), 8, '', '每多卖一杯', prefix='+¥', x=1480, y=520, scale=1.3)])
    foot('cv_jar', t, c[21], comps=[Chips([('付房租', WT('L21', '付房租')), ('发工资', WT('L21', '发工资'))], y=820, size=56)])
    t = WT('L22', '单独拆开') - 0.2
    foot('cv_milk_pour', c[21], t, comps=[tag2('一杯、一单的收入和花费', WT('L22', '一杯'))])
    info('fl_wood', t, c[22], [H('把一杯、一单的收入和花费，单独拆开来算', t + 0.1, y=330, size=54, color='white'), TitleCard('「单位经济模型」', WT('L22', '单位经济'), y=540, size=140)], kind='title', dark=0.4)
    info('cv_ice_tea', c[22], c[23], [
        StackBar('每杯实收的 ¥15', [('材料', 6, 'cream', S('L23') + 0.2), ('服务费', 1, 'grey', S('L23') + 0.4), ('剩下', 8, 'green', WT('L23', '剩下'))], x=960, y=500, w=1400, h=130, fmt='¥{:.0f}',
                 t_in=S('L23') + 0.1, val_size=64, name_size=38), H('8 ÷ 15 ≈ 53%，超过一半', WT('L23', '超过了'), y=760, size=64)], dark=0.42)
    foot('mk_waiter', c[23], c[24], comps=[H('房租和工资，还一分钱都没付', WT('L24', '房租'), y=830, size=80)])

    # ================================================================ 02 第三百杯
    w = WT('H04', '举起')
    info('mk_crossroads', c[24], h[4], [LiveCall(F, ('cv_mic', 0.0), ('fl_pano', 0.0), [('房租？', WT('H04', '房租')), ('人工？', WT('H04', '人工')), ('每天的客流？', WT('H04', '每天'))], c[24] + 0.05,
                                                 turn=(c[24] + 3.9, c[24] + 8.3), note='连麦画面为示意 · 街景照片：Flickr heiwa4126', t_title=WT('H04', '再追问')),
                                        H('连麦看店', WT('H04', '直播里') - 0.3, x=1520, y=440, size=84, out=WT('H04', '原地') - 0.3), H('先看位置，再问数字', WT('H04', '连麦'), x=1520, y=560, size=46, color='white', out=WT('H04', '原地') - 0.3),
                                        H('原地转一圈', WT('H04', '原地'), x=1520, y=440, size=84, out=WT('H04', '再追问') - 0.35), H('看看店周围的环境', WT('H04', '看看'), x=1520, y=560, size=46, color='white', out=WT('H04', '再追问') - 0.35)], dark=0.5)
    demo(h[4] + 0.1, c[31])
    t = WT('H05', '每杯') - 0.3
    foot('mk_lid', h[4], t, comps=[tag2('放到我们这家店里', S('H05') + 0.1)], at=0.5)
    info('mk_lid', t, h[5], [PriceTag(WT('H05', '八块'), 8, '', '每杯剩下', x=560, y=500, scale=1.45), H('够不够付？', WT('H05', '够不够'), x=1300, y=360, size=84),
                             Chips([('房租', WT('H05', '房租')), ('工资', WT('H05', '工资'))], x=1300, y=540, size=76)], dark=0.42)
    foot('cv_display', h[5], c[25], comps=[tag2('每个月，有四笔开支', WT('L25', '有四笔'))])
    ROW = [('房租', 20000), ('工资和社保：6 人 × ¥6,000', 36000), ('水电和杂费', 6000), ('装修、设备、加盟费：¥360,000 ÷ 36 个月', 10000)]
    led = dict(x=820, y=520, w=1160, row_h=92, fmt='¥{:,.0f}')
    r3 = [WT('L26', '两万'), WT('L26', '三万六'), WT('L26', '六千', 1)]
    overlays.append(LedgerTable('这家店，每个月要付的钱', [(n, v, t_) for (n, v), t_ in zip(ROW, r3 + [NEVER])], ('四笔加起来', 72000, NEVER), t_in=c[25] + 0.05, out=c[26] - 0.3, **led))
    t, t2 = WT('L26', '六个店员'), WT('L26', '水电')
    info('mk_rentday', c[25], t, dark=0.36); info('mk_worker', t, t2, dark=0.36); info('fl_meters_cn', t2, c[26], dark=0.36)
    t, t2, t3 = WT('L27', '开店时'), WT('L27', '一共花了'), WT('L27', '按三年') + 0.35
    foot('cv_reno', c[26], t, comps=[tag2('最容易漏掉的一笔', WT('L27', '最容易'))])
    foot('cv_paint', t, t3, comps=[Chips([('装修', WT('L27', '装修')), ('设备', WT('L27', '设备')), ('加盟费', WT('L27', '加盟费'))], x=640, y=820, size=52, out=t3 - 0.3),
                                   PriceTag(WT('L27', '三十六万'), 360000, '', '开店时一共花了', x=1430, y=520, scale=1.15, rolling=True, out=t3 - 0.3)])
    overlays.append(LedgerTable('这家店，每个月要付的钱', [(n, v, t_) for (n, v), t_ in zip(ROW, [t3 - 2] * 3 + [WT('L27', '每个月是')])], ('四笔加起来', 72000, S('L28') + 0.2), t_in=t3, out=c[28] - 0.3, **led))
    info('cv_paint', t3, c[28], dark=0.34)
    BE = dict(x=870, y=468, w=1060, h=520)
    t29 = WT('L29', '固定成本') - 0.7
    foot('cv_rain_win', c[28], t29, comps=[tag2('不管生意好坏，都要承担的钱', WT('L29', '不管'))])
    overlays.append(BreakEven(t29 + 0.1, WT('L29', '固定成本'), WT('L29', '销量刚好'), WT('L29', '盈亏平衡线'), be_text=CUPS, t_num=WT('L31', '三百杯'), out=c[31] - 0.3, t_in=t29 + 0.1, **BE))
    overlays.append(H('¥72,000 ÷ ¥8 = 9,000 杯/月', WT('L30', '七万二'), x=870, y=890, size=52, out=WT('L31', '三十天') - 0.35))
    overlays.append(H('9,000 杯 ÷ 30 天 = 300 杯/天', WT('L31', '三十天'), x=870, y=890, size=52, out=c[31] - 0.3))
    info('mk_steam', t29, c[29], dark=0.36); info('cv_calc', c[29], c[31], dark=0.36)
    demo(c[31] + 0.1, c[39])
    foot('mk_clock', c[31], c[32], comps=[PriceTag(WT('L32', '两分半'), '2.4', '分钟/杯', '12 小时 ÷ 300 杯 =', prefix='', x=1480, y=700, scale=1.3)])
    t34 = c[33]
    overlays.append(CupGrid(300, [(0, 300, WT('L33', '前三百'), 'cream', WT('L33', '没有一分') - WT('L33', '前三百'))], y=430, title='今天的第 {n} 杯', t_in=c[32] + 0.05, out=c[34] - 0.3,
                            label=[('每杯剩下的 ¥8：填进房租、工资、水电和装修', WT('L33', '都填进'), 'white'), ('没有一分是利润', WT('L33', '没有一分'), 'red'), ('', WT('L34', '第三百零一') - 0.3, 'white')],
                            extra=(WT('L34', '第三百零一'), 'yellow', '第 301 杯：¥8 归老板')))
    info('fl_cups', c[32], c[34], dark=0.30)
    overlays.append(BreakEven(c[34], c[34] - 2, c[34] - 2, c[34] - 2, cups=[(c[34], 300), (WT('L35', '四百杯'), 400), (WT('L37', '两百五十'), 250)], t_cups=WT('L35', '四百杯'), be_text=CUPS, out=c[37] - 0.3, t_in=c[34] + 0.05, **BE))
    overlays.append(H('多卖 100 杯 × 30 天 × ¥8 = ¥24,000/月', WT('L35', '一百杯'), x=870, y=890, size=48, out=c[35] - 0.1))
    overlays.append(H('¥24,000 ÷ 12,000 杯 = 每杯赚 ¥2', WT('L36', '一万两千杯'), x=870, y=890, size=52, color='green', out=c[36] - 0.1))
    overlays.append(H('¥12,000 ÷ 7,500 杯 = 每杯亏 ¥1.6', WT('L37', '一万二'), x=870, y=890, size=52, color='red', out=c[37] - 0.3))
    info('cv_barista_milk', c[34], c[36], dark=0.34); info('cv_chairs', c[36], c[37], dark=0.34)
    foot('fl_two', c[37], c[38], comps=[PriceTag(WT('L38', '赚两块'), '+2', '元/杯', '一天卖 400 杯', prefix='', x=380, y=560, scale=1.15), PriceTag(WT('L38', '亏一块六'), '−1.6', '元/杯', '一天卖 250 杯', prefix='', x=1560, y=560, scale=1.15)])
    shots[-1]['speed'] = 0.85          # 照片推镜放慢一点，给“亏一块六”留够停留时间
    foot('cv_wipe', c[38], c[39], comps=[H('差别：每天一共卖出多少杯', WT('L39', '每天一共'), y=830, size=80)])
    t = WT('H06', '换成') - 0.15
    info('mk_crossroads', c[39], t, [LiveCall(F, ('cv_mic', 4.0), ('cv_terrace', 2.0), [('营业额怎么\n一直上不去？', WT('H06', '营业额'))], c[39] + 0.05, title='一个常见的问题', t_title=WT('H06', '还有一个'), note='连麦画面为示意', gx=0.5)], dark=0.5, at=6.0)
    demo(t + 0.1, h[6])
    overlays.append(BreakEven(t, t - 2, t - 2, t - 2, cups=[(t, 250)], t_cups=WT('H06', '每天'), be_text=CUPS, out=h[6] - 0.3, t_in=t + 0.05, **BE))
    overlays.append(H('卖出的杯数，还没过平衡线', WT('H06', '还没过'), x=870, y=890, size=56, out=h[6] - 0.3))
    info('cv_barista_milk', t, h[6], dark=0.34)
    t = WT('L40', '二〇二五')
    foot('mk_machine', h[6], t, comps=[PriceTag(WT('L40', '三百杯'), 300, '杯/天', '真实的店做得到吗？', prefix='', x=1400, y=420, scale=1.1)])
    info('fl_queue_st', t, c[40], [BarChart('平均每家店，每天卖多少杯', [
        ('示例店的平衡线', 300, 'grey', t + 0.2, '300 杯'), ('古茗 · 2025 年', 456, 'green', WT('L40', '四百五十六'), '456 杯', WT('L40', '古茗'))],
        lo=0, hi=540, x=960, y=500, w=1440, label_w=360, row_h=120, t_in=t + 0.1, fmt='{:g}', caption='古茗 2025 年年报 · 示例店为按假设估算')])
    t, t2 = WT('L41', '不过这些'), WT('L41', '各家的')
    info('fl_counter', c[40], t, [H('奈雪的直营店 · 2025 年 · 平均每家', c[40] + 0.1, y=290, size=56, color='white'), PriceTag(WT('L41', '三百一十三'), 313, '单/天', '', prefix='', x=960, y=480, scale=1.6, hang=False), H('一单，可能不止一杯', WT('L41', '一单可能'), y=690, size=64, color='white')])
    foot('mk_shibuya', t, t2, comps=[tag('平均数：有的店高，有的店低', t + 0.2)])
    foot('fl_street_cs', t2, c[41], comps=[Chips([('价格不一样', WT('L41', '价格')), ('成本不一样', WT('L41', '成本')), ('平衡线也不一样', WT('L41', '平衡线'), 'yellow')], y=820, size=50)])

    # ================================================================ 03 少收两块
    demo(c[41] + 0.1, WT('L48', '五百三十') + 2.2)
    k = WT('L42', '移动')
    overlays.append(BreakEven(c[41], c[41] - 2, c[41] - 2, c[41] - 2, fixed=[(c[41], 72000), (k, 86000), (WT('L42', '哪些事'), 72000)], be_text=CUPS, t_num=NEVER, out=c[42] - 0.3, t_in=c[41] + 0.05, **BE))
    overlays.append(H('哪些事，会把平衡线往上抬？', WT('L42', '哪些事'), x=870, y=890, size=56, out=c[42] - 0.3))
    info('fl_wood', c[41], c[42], dark=0.34)
    t = WT('L43', '房租涨')
    foot('fl_leasing', c[42], t, comps=[tag2('试试房租', S('L43') + 0.1, out=t - 0.3)])
    overlays.append(BreakEven(t, t - 2, t - 2, t - 2, fixed=[(t, 72000), (WT('L43', '五千'), 77000)], be_text=CUPS, ghost=[(300, '300', WT('L43', '二十一杯'))], out=c[43] - 0.3, t_in=t + 0.05, **BE))
    overlays.append(H('房租 ¥20,000 → ¥25,000', t + 0.1, x=870, y=890, size=52, color='white', out=WT('L43', '每天再') - 0.3))
    overlays.append(H('平衡线 +21 杯/天', WT('L43', '二十一杯'), x=870, y=890, size=60, out=c[43] - 0.3))
    info('fl_leasing', t, c[43], dark=0.34)
    t = WT('L44', '每杯实收')
    foot('cv_phone_top', c[43], t, comps=[tag2('为了抢客人，多发了一些券', WT('L44', '假如'))], at=0.5)
    u = WT('L44', '十三块')
    overlays.append(CupStack([dict(name='每杯剩下的', v=[(t, 8), (u, 6)], c='green', t=t - 1), dict(name='服务费', v=1, c='grey', t=t - 1), dict(name='材料', v=6, c='cream', t=t - 1),
                              dict(name='没收到的钱', v=[(t, 5), (u, 7)], c='red', t=t - 1, empty=t - 1)],
                             title='多发券：每杯少收 ¥2', t_in=t + 0.05, spans=[(0, 2, lambda v: f'实收 ¥{v:.0f}', t)], out=c[45] - 0.3, **CUPX))
    info('fl_car', t, c[45], dark=0.34)
    t = c[45]
    overlays.append(BreakEven(t, t - 2, t - 2, t - 2, margin=[(t, 8), (WT('L46', '六块'), 6)], be_text=CUPS, ghost=[(300, '300', WT('L46', '六块') + 0.5)], out=c[46] - 0.3, t_in=t + 0.05, **BE))
    overlays.append(H('¥72,000 ÷ ¥6 = 12,000 杯/月', WT('L46', '六块'), x=870, y=890, size=52, out=WT('L46', '也就是') - 0.2))
    overlays.append(H('12,000 杯 ÷ 30 天 = 400 杯/天', WT('L46', '也就是') + 0.1, x=870, y=890, size=52, out=c[46] - 0.3))
    info('cv_tea_glass', c[45], c[46], dark=0.34)
    info('fl_wall', c[46], c[47], [BarChart('平衡线，每天抬高多少杯', [
        ('房租涨 25%', 21, 'white', WT('L47', '平衡线'), '+21 杯', WT('L47', '房租')), ('每杯实收少 13%', 100, 'red', WT('L47', '抬高了'), '+100 杯', WT('L47', '实收'))],
        lo=0, hi=120, x=960, y=510, w=1440, label_w=360, row_h=130, t_in=c[46] + 0.05, fmt='{:g}')], dark=0.40)
    t, t2 = WT('L48', '现在还是'), WT('L48', '想重新')
    foot('mk_worker', c[47], t2, comps=[PriceTag(WT('L48', '两万四'), '24,000', '/月', '原来 · 400 杯/天', prefix='+¥', x=470, y=480, scale=0.95), PriceTag(WT('L48', '白忙'), 0, '/月', '现在 · 400 杯/天', x=1420, y=480, scale=0.95)])
    info('mk_worker', t2, c[48], [H('想重新赚到 ¥24,000/月', t2 + 0.1, y=370, size=60, color='white'), H('（¥72,000 ＋ ¥24,000）÷ ¥6 ÷ 30 天', WT('L48', '每天要'), y=500, size=60, color='white'),
                                  H('≈ 533 杯/天', WT('L48', '五百三十'), y=670, size=120)], dark=0.36)
    foot('fl_ped_night2', c[48], c[49], comps=[tag('这样的压力，上市公司的账上也有', WT('L49', '上市公司'))])
    t = WT('L50', '给消费者')
    foot('fl_riders_row', c[49], t, comps=[tag('2025 年：外卖平台竞争激烈', S('L50') + 0.1)])
    foot('fl_rider_bj', t, c[50], comps=[tag('给消费者发了不少补贴', t + 0.1)])
    NX = '奈雪的茶 2025 年年报 · 直营店平均'
    t = WT('L51', '订单') - 0.5
    foot('cv_phone_use', c[50], t, comps=[tag('奈雪的直营店 · 跟上一年比', WT('L51', '奈雪'))])
    info('cv_moto_bkk', t, c[51], [BarChart('奈雪 · 平均每家直营店，一天多少单', [
        ('2024 年', 270.5, 'white', WT('L51', '两百七十'), '270.5'), ('2025 年', 313, 'green', WT('L51', '三百一十三'), '313.0')], lo=0, hi=380, x=960, y=470, w=1440, label_w=220, row_h=120, t_in=t + 0.1, fmt='{:g}', caption=NX),
        H('订单 +15.7%', WT('L51', '多了一成'), y=790, size=76, color='green')])
    t = WT('L52', '这里面')
    info('cv_moto_bkk', c[51], t, [BarChart('平均每单多少钱', [
        ('2024 年', 26.7, 'white', WT('L52', '二十六'), '¥26.7'), ('2025 年', 24.4, 'red', WT('L52', '降到了'), '¥24.4')], lo=0, hi=33, x=960, y=500, w=1440, label_w=220, row_h=120, t_in=c[51] + 0.1, fmt='{:g}', caption=NX)])
    foot('mk_card_pay', t, c[52], comps=[Chips([('可能是优惠', WT('L52', '可能有优惠')), ('也可能是每单买得少了', WT('L52', '也可能'))], y=820, size=52)])
    info('fl_receipts', c[52], c[53], [BarChart('2025 年跟上一年比', [
        ('订单', 15.7, 'green', c[52] + 0.2, '+15.7%'), ('每单金额', -8.6, 'red', c[52] + 0.35, '约 −9%'), ('一天的销售额', 5.2, 'yellow', WT('L53', '只多了'), '约 +5%', WT('L53', '销售额'))],
        lo=-13, hi=20, x=960, y=500, w=1440, label_w=330, row_h=110, t_in=c[52] + 0.1, fmt='{:g}', caption=NX)])
    t, t2 = WT('L54', '奈雪每'), WT('L54', '从上一年') - 0.5
    foot('fl_rider_pan', c[53], t, comps=[tag('送外卖本身，也要花钱', S('L54') + 0.1)])
    foot('cm_rider_rain', t, t2)
    info('cm_rider_rain', t2, c[54], [BarChart('奈雪每收入 ¥100，要付出的配送服务费', [
        ('2024 年', 7.0, 'white', WT('L54', '七块'), '¥7.0', WT('L54', '上一年')), ('2025 年', 10.7, 'red', WT('L54', '涨到了'), '¥10.7')], lo=0, hi=13, x=960, y=500, w=1440, label_w=220, row_h=120, t_in=t2 + 0.1, fmt='{:g}',
        caption='奈雪的茶 2025 年年报 · 集团口径')])
    t = WT('L55', '古茗在')
    foot('fl_rain_sz', c[54], t, comps=[tag('2026 年上半年，情况又变了', S('L55') + 0.1)])
    foot('cm_rider_rest', t, c[55], comps=[tag('古茗 2026 年中期报告：外卖平台的补贴减少', WT('L55', '外卖平台'))])
    t = WT('L56', '订单') - 0.6
    foot('mk_umbrella', c[55], t, at=2.0, comps=[tag('奈雪的直营店 · 同样是这半年', WT('L56', '奈雪'))])
    info('fl_rain_nj', t, c[56], [CompareTable(['2025 上半年', '2026 上半年'], [
        ('每家店一天的订单', ['296.3 单', ('286.7 单', WT('L56', '少了'), 'red')], t + 0.3), ('平均每单的金额', ['¥25.7', ('¥24.3', WT('L56', '也低了'), 'red')], WT('L56', '平均每单'))],
        x=960, y=420, w=1440, row_h=110, t_in=t + 0.1, title='奈雪 · 直营店'), H('订单 −3%', WT('L56', '百分之三'), x=640, y=720, size=68, color='red'), H('每单 −¥1.4', WT('L56', '一块四'), x=1280, y=720, size=68, color='red'),
        H('奈雪的茶 2026 年中期报告', t + 0.3, x=960, y=840, size=26, color='grey')])
    foot('cv_rain_street', c[56], c[57], comps=[H('订单少了，每单的金额也没涨回来', WT('L57', '每单'), y=830, size=70)])
    t = WT('L58', '可街对面')
    foot('mk_cafe_phone', c[57], t, comps=[H('涨价？前提是：客人不走', WT('L58', '能，前提'), y=830, size=76)])
    foot('fl_stall_tw', t, c[58], comps=[tag('街对面，往往就有另一家', t + 0.3)])

    # ================================================================ 04 三十六万
    demo(c[58] + 0.1, c[59])
    t = WT('L59', '当初投')
    foot('cv_site', c[58], t, comps=[tag2('就算每天都能卖过平衡线', S('L59') + 0.1)])
    foot('cv_handyman', t, c[59], comps=[PriceTag(WT('L59', '三十六万'), 360000, '', '当初投进去的本钱', x=1400, y=420, scale=1.1), H('多久才能回来？', WT('L59', '多久'), y=830, size=84)])
    t = WT('L60', '新加盟商')
    foot('mk_contract', c[59], t, comps=[tag('有参照：古茗的招股书', WT('L60', '古茗'))])
    info('mk_contract', t, c[60], [H('新加盟商开第一家店，前期投资预计', t + 0.1, y=280, size=52, color='white'), PriceTag(WT('L60', '三十三万'), '330,000', '以上', '不包括房租', x=960, y=500, scale=1.5, hang=False),
                                   H('古茗招股书 · 其中含可退还的保证金和首批原料', t + 0.4, y=770, size=28, color='grey')])
    demo(c[60] + 0.1, c[64])
    t = WT('L61', '账上每月')
    foot('mk_count_cash', c[60], t, comps=[tag2('算回本，看每个月能收回多少现金', WT('L61', '要看'))])
    c61 = max(c[61], WT('L61', '所以要') + 1.9)
    info('mk_count_cash', t, c61, [Chips([('账上的利润', t + 0.1), ('摊掉的 ¥10,000', WT('L61', '一万'), 'yellow')], y=420, size=60, plus=True, out=c61 - 0.3), H('开店时已经付过，不用再掏', WT('L61', '开店时'), y=560, size=48, color='white', out=c61 - 0.3),
                                     H('= 每个月收回的现金', WT('L61', '所以要'), y=710, size=84, color='green', out=c61 - 0.3)], dark=0.36)
    PB = dict(title='投进去的 ¥360,000，多久收回来', x=960, y=560)
    PR = lambda a_, b_, c_: [('400 杯/天', '每月收回 ¥34,000', 10.6, a_, '10.6 个月'), ('350 杯/天', '每月收回 ¥22,000', 16.4, b_, '16.4 个月'), ('300 杯/天', '每月收回 ¥10,000', 36, c_, '36 个月')]
    overlays.append(Payback(PR(WT('L62', '三万四'), WT('L63', '两万二'), WT('L64', '一万')), t_in=c61 + 0.05, out=c[64] - 0.3, **PB))
    info('mk_coins', c61, c[64], dark=0.32, at=5.0)
    t, t2 = WT('L65', '到期可以'), WT('L65', '也就是说')
    foot('cv_calendar', c[64], t, comps=[tag('古茗的加盟协议：首个期限通常 3 年', WT('L65', '首个期限'))])
    foot('mk_contract', t, t2, at=5.0, comps=[Chips([('到期可以申请续约', t), ('要品牌同意', WT('L65', '但要'), 'yellow')], y=820, size=54)])
    demo(t2, c[66])
    overlays.append(Payback([('300 杯/天', '每月收回 ¥10,000', 36, t2 + 0.2, '36 个月')], t_in=t2, out=c[65] - 0.3, limit=(36, '第一份合同到期', WT('L65', '第一份')), dur=2.2, **PB))
    info('cv_calendar', t2, c[65], dark=0.34)
    t = WT('L66', '老板自己')
    foot('cv_wipe2', c[65], t, comps=[H('三年：没亏，也没赚', WT('L66', '没亏'), y=830, size=76)])
    foot('mk_clean_bar', t, c[66], comps=[H('老板自己的时间：没有记在账上', WT('L66', '却没有'), y=830, size=76)])
    t, t2 = WT('H07', '可勇哥'), WT('H07', '有人')
    demo(c[66] + 0.1, t); foot('cv_calcphone', c[66], t, comps=[H('签约之前先算：¥360,000，多久回本？', WT('H07', '签约') - 0.1, y=830, size=72)])
    foot('cv_handover2', t, t2, comps=[Chips([('先开店', WT('H07', '开了店')), ('才来算账', WT('H07', '才来算'), 'yellow')], y=820, size=64, arrows=True)])
    info('fl_fair_back', t2, h[7], [H('本来想加盟', WT('H07', '本来'), x=520, y=400, size=54, color='white'), H('大牌', WT('H07', '大牌'), x=520, y=540, size=130),
                                   H('最后加盟的', WT('H07', '最后'), x=1330, y=400, size=54, color='white'), H('没听说过的牌子', WT('H07', '没听说'), x=1330, y=540, size=100, color='red')], dark=0.4)
    t = WT('L67', '都要多问')
    foot('fl_fair_talk', h[7], t); foot('fl_fair_desk', t, c[67], comps=[H('要多问一句。问什么？', t + 0.1, y=830, size=88)])
    t = WT('L68', '三十七万') - 0.5
    foot('mk_paperwork', c[67], t, at=3.4, comps=[tag('还是看古茗的招股书', S('L68') + 0.1)])
    c68 = max(c[68], WT('L68', '两块五') + 1.9); u = c68 - 0.3
    info('mk_paperwork', t, c68, [PriceTag(WT('L68', '三十七万'), 376000, '/年', '加盟商单店经营利润 · 2023 年', x=620, y=460, scale=1.15, rolling=True, out=u), PriceTag(WT('L68', '两块五'), '2.5', '', '摊到每一杯，大约', x=1420, y=460, scale=1.15, out=u),
                                    H('古茗招股书 · 租金等数据来自加盟商自报，公司说明无法独立核实', t + 0.3, y=720, size=30, color='grey', out=u)], dark=0.4)
    t69 = WT('L69', '已经扣掉') - 0.4
    foot('mk_notes', c68, t69, at=5.0, comps=[tag('招股书写明了算法', WT('L69', '算法'))])
    overlays.append(CompareTable(['算利润时，扣了没有？'], [
        ('原材料', [('✓', WT('L69', '原材料'))], WT('L69', '原材料')), ('租金', [('✓', WT('L69', '租金'))], WT('L69', '租金')), ('人工', [('✓', WT('L69', '人工'))], WT('L69', '人工')),
        ('水电杂费', [('✓', WT('L69', '水电'))], WT('L69', '水电')), ('装修、设备、加盟费', [('没有列出', WT('L70', '不在它'), 'red')], WT('L70', '装修'))],
        x=960, y=510, w=1200, row_h=100, t_in=t69 + 0.05, title='古茗招股书的算法', out=c[70] - 0.3))
    info('mk_notes', t69, c[69], dark=0.3); info('cv_site', c[69], c[70], dark=0.36, at=4.0)
    demo(c[70] + 0.1, c[72])
    t = WT('L71', '本来') - 0.2
    foot('mk_machine', c[70], t, at=5.0, comps=[tag2('我们那家店：每天卖 300 杯', WT('L71', '我们那家'))])
    overlays.append(LedgerTable('照这个算法 · 一天卖 300 杯', [('每杯剩下 ¥8 × 9,000 杯', 72000, t + 0.3), ('房租、工资、水电', -62000, t + 1.2)], ('账上每个月的“利润”', 10000, WT('L71', '一万块')),
                                x=820, y=440, w=1160, row_h=100, fmt='¥{:,.0f}', t_in=t + 0.05, out=c[72] - 0.3))
    overlays.append(H('其实是当初的 ¥360,000 ÷ 36 个月', WT('L72', '其实是'), x=820, y=740, size=52, color='white', out=c[72] - 0.3))
    overlays.append(H('投进去的本钱，在一点一点往回收', WT('L72', '本钱'), x=820, y=830, size=56, color='red', out=c[72] - 0.3))
    info('fl_meters', t, c[72], dark=0.32)
    t = WT('L73', '装修')
    foot('cv_reno', c[72], t, at=4.0)
    info('cv_reno', t, c[73], [H('装修、设备和加盟费', t, y=420, size=100, color='white'), H('扣了没有？', WT('L73', '扣了') - 0.2, y=600, size=150)], dark=0.42)

    # ================================================================ 05 两种老板
    t = WT('L74', '同样卖') - 0.2
    foot('fl_night_cup', c[73], t, comps=[tag('回到开头那两家公司', S('L74') + 0.2)])
    info('fl_queue_st', t, c[74], [H('同样卖奶茶', t + 0.1, y=270, size=56, color='white'), PriceTag(WT('L74', '奈雪亏'), '−2.43', '亿元', '奈雪 · 2025 年净利润', prefix='', x=560, y=520, scale=1.25), PriceTag(WT('L74', '古茗却'), '+25.7', '亿元', '古茗 · 2025 年经调整利润', prefix='', x=1360, y=520, scale=1.25)])
    t = WT('L75', '其实有') - 0.3
    foot('fl_cart', c[74], t)
    info('fl_juice_hk', t, c[75], [TitleCard('两种「老板」', WT('L75', '两种'), sub='自己开店的　·　给店里供货的', t_sub=WT('L75', '两种') + 0.5, size=150, sub_color='white')], kind='title', dark=0.4)
    t, t2 = WT('L76', '其中'), WT('L76', '房租和')
    foot('gz_mall', c[75], t, comps=[PriceTag(WT('L76', '一千六'), 1646, '家店', '奈雪 · 2025 年底', prefix='', x=1400, y=330, scale=1.0)])
    info('gz_mall', t, c[76], dark=0.34, comps=[DotMatrix((11, 15), [(165, t, 'grey'), (129, WT('L76', '一千二百'), 'yellow')], x=560, y=490, r=15, gap=44, t_in=t, label=('每个点 = 10 家店', t + 0.2)),
                               PriceTag(WT('L76', '一千二百'), 1288, '家直营店', '公司自己开的', prefix='', x=1330, y=360, scale=1.15), Chips([('房租', WT('L76', '房租')), ('工资', WT('L76', '工资'))], x=1330, y=600, size=52),
                               H('都得公司自己付', WT('L76', '都得'), x=1330, y=730, size=56)])
    o79 = WT('L79', '材料只') - 0.35; t77 = WT('L77', '材料') - 0.5
    foot('mk_juice', c[76], t77, at=2.0, comps=[tag('这一年的开支，摊到每 ¥100 收入上', c[76] + 0.2, out=t77 - 0.3)])
    overlays.append(StackBar('奈雪 · 2025 年 · 每收入 ¥100，要花掉多少', [
        ('材料', 34.0, 'cream', WT('L77', '材料')), ('员工', 28.2, 'yellow', WT('L77', '员工')), ('房租', 12.0, 'green', WT('L77', '房租')), ('外卖配送', 10.7, 'red', WT('L77', '外卖')), ('折旧', 6.2, 'white', WT('L77', '折旧')),
        ('广告、水电等', 16.7, 'grey', WT('L78', '广告'))], x=960, y=470, w=1640, h=130, t_in=t77 + 0.05, out=o79, val_size=50, name_size=34, mark=(100, '收入只有 ¥100', WT('L79', '收进来')), note='奈雪的茶 2025 年年报 · 集团口径 · 另有其他收入约 ¥3.4'))
    overlays.append(H('一共花掉 ¥107.8', WT('L78', '一百零八'), x=600, y=790, size=76, color='red', out=o79))
    info('mk_machine', t77, c[77], dark=0.34, at=3.0); info('fl_juicebar', c[77], o79 + 0.3, dark=0.34)
    info('fl_juicebar', o79 + 0.3, c[79], [StackBar('花掉的 ¥107.8 里', [('材料', 34.0, 'cream', WT('L79', '材料只')), ('材料以外的开支', 73.8, 'red', WT('L79', '更大'))], x=960, y=490, w=1500, h=140, t_in=o79 + 0.35, val_size=64, name_size=42),
                                         H('材料：约 32%', WT('L79', '三成多'), y=770, size=64)], dark=0.36)
    t = WT('L80', '店里的')
    foot('cv_highway', c[79], t, comps=[tag('古茗：门店几乎都是加盟商开的', WT('L80', '门店几乎'))])
    FL = lambda a_, b_, c_: [('古茗', '卖原料和设备', a_), ('加盟商', '付店里的房租和工资', b_), ('喝奶茶的人', '', c_)]
    info('fl_boxes', t, c[80], [CrossSection(FL(t, t + 0.4, t + 0.8), x=960, y=500, w=1500, box_h=160, title='古茗走的另一条路', hi=1, t_in=t)])
    info('mk_warehouse', c[80], c[81], [StackBar('古茗的收入 · 2025 年 · 每 ¥100', [('向加盟商卖原料和设备', 79.5, 'green', WT('L81', '将近八成')), ('其他', 20.5, 'grey', WT('L81', '来自'))], x=960, y=500, w=1500, h=140, t_in=c[80] + 0.1, val_size=64, name_size=40,
                                                 note='古茗 2025 年年报')], dark=0.4)
    t, t2 = WT('L82', '去掉'), WT('L82', '去掉') - 0.2
    foot('mk_straw', c[81], t2, comps=[PriceTag(WT('L82', '十九亿'), 19, '亿杯', '古茗的门店 · 2025 年卖出', prefix='', x=420, y=480, scale=1.2)])
    info('fl_four', t2, c[82], [PriceTag(t2, '19', '亿杯', '2025 年卖出', prefix='', x=400, y=450, scale=1.15), PriceTag(WT('L82', '二十五亿'), '25.7', '亿元', '经调整的利润', prefix='', x=960, y=450, scale=1.15),
                                   PriceTag(WT('L82', '一块三毛五'), '1.35', '', '相当于每杯，约', x=1520, y=450, scale=1.15), H('去掉跟上市有关的一次性收益和开支', t, y=690, size=46, color='white'), H('古茗 2025 年年报', t2 + 0.3, y=780, size=26, color='grey')], dark=0.5)
    t, t2 = WT('L83', '它怎么'), WT('L83', '后面会')
    foot('mk_trailers', c[82], t, comps=[tag('不守柜台，也能从每一杯里赚到钱', WT('L83', '也能'))])
    foot('fl_docks', t, c[83], comps=[tag('它的供应链：后面专门讲一期', WT('L83', '供应链'))])
    info('fl_docks', c[83], c[84], [CrossSection(FL(c[83], c[83], c[83] + 0.05), x=960, y=500, w=1500, box_h=160, title='古茗 2025 年底有 13,554 家店，几乎都是加盟商开的', hi=0, t_in=c[83] + 0.05, cut=(1, WT('L84', '店要是')))])
    t = WT('L85', '两家公司')
    foot('cv_crosswalk', c[84], t, comps=[Chips([('加盟 ≠ 一定赚', WT('L85', '做加盟')), ('直营 ≠ 一定亏', WT('L85', '开直营'))], y=820, size=54)])
    foot('cv_interchange', t, c[85], comps=[Chips([('价格', WT('L85', '价格')), ('城市', WT('L85', '城市')), ('店型', WT('L85', '店型')), ('本来就不一样', WT('L85', '本来'), 'yellow')], y=820, size=54)])
    t = WT('L86', '这个风险')
    foot('fl_juicebar', c[85], t, comps=[tag('每天能不能卖过平衡线', WT('L86', '每天'))])
    foot('cv_spray', t, c[86], comps=[H('主要压在开店的人身上', WT('L86', '主要'), y=830, size=84)])
    t = WT('L87', '二〇二五年初') - 0.2
    foot('mk_crossroads', c[86], t, comps=[tag('三家公司的门店，加在一起看', S('L87') + 0.2)])
    info('mk_crossroads', t, c[87], [BarChart('古茗、沪上阿姨、茶百道 · 2025 年 · 加起来（家）', [
        ('年初的门店', 27448, 'white', WT('L87', '加起来'), '27,448'), ('这一年新开', 9105, 'green', WT('L87', '新开了'), '+9,105'), ('这一年关掉', 2968, 'red', WT('L87', '关掉了'), '−2,968')],
        lo=0, hi=33000, x=960, y=500, w=1500, label_w=300, row_h=115, t_in=t + 0.1, fmt='{:g}', caption='三家公司 2025 年年报 · 沪上阿姨和茶百道为加盟店')], dark=0.6)
    t = WT('L88', '关店不')
    info('fl_rent_hk', c[87], t, [H('关掉的 ÷ 年初的', S('L88') + 0.1, y=400, size=56, color='white'), H('10.8%', WT('L88', '一成多'), y=560, size=150, color='red')], dark=0.42)
    foot('cv_daynight', t, c[88], comps=[Chips([('亏钱', WT('L88', '亏钱'), 'red'), ('租约到期', WT('L88', '租约')), ('搬去更好的位置', WT('L88', '搬去'), 'green')], y=820, size=54)])
    t, t2 = WT('L89', '餐饮数据'), WT('L89', '茶饮店') - 0.5
    foot('cv_night_city', c[88], t, comps=[tag('再看全国', S('L89') + 0.05)])
    foot('gd_quiet', t, t2, comps=[tag('餐饮数据平台「窄门餐眼」的统计', WT('L89', '窄门'))])
    info('gd_quiet', t2, c[89], [H('窄门餐眼 · 到 2026 年上半年末', t2 + 0.1, y=250, size=48, color='white'), PriceTag(WT('L89', '三十八万'), '38.3', '万家', '全国茶饮店，大约', prefix='', x=560, y=500, scale=1.3),
                                     PriceTag(WT('L89', '四万三'), '4.3', '万家', '一年净减少', prefix='', x=1360, y=500, scale=1.3), H('《中国城市报》2026 年 9 月引用', t2 + 0.4, y=760, size=28, color='grey')], dark=0.42)
    t = WT('L90', '看来')
    foot('cv_rush', c[89], t, comps=[H('关掉的 ＞ 新开的', WT('L90', '关掉的'), y=830, size=88)])
    foot('mk_night_traffic', t, c[90], at=3.0, comps=[H('一直守在平衡线上面，并不容易', WT('L90', '一直'), y=830, size=76)])

    # ================================================================ 06 巴芒眼光
    t = WT('L91', '看看开')
    foot('buffett_selectusa', c[90], t); foot('munger_2010', t, c[91], comps=[tag('开一家奶茶店，是不是好生意？', t + 0.2)])
    t = WT('L92', '巴菲特在')
    info('mk_paperwork', c[91], t, [H('有一种算“利润”的办法', S('L92') + 0.1, y=300, size=60, color='white'), H('先不扣：', WT('L92', '先不扣'), y=440, size=60), Chips([('利息', WT('L92', '利息')), ('税', WT('L92', '税')), ('折旧和摊销', WT('L92', '折旧'), 'yellow')], y=600, size=64)], dark=0.36)
    foot('buffett_ku', t, c[92], comps=[tag('伯克希尔 2000 年致股东信', WT('L92', '二〇〇〇'))])
    info('brk_2025', c[92], c[93], [QuoteCard('Does management think the tooth fairy pays for capital expenditures?', '难道管理层以为，\n添置设备的钱，是牙仙子付的吗？', *BUFFETT, S('L93') + 0.1, t_zh=WT('L93', '难道'), x=960, y=480, w=1500)], dark=0.36)
    t = WT('L94', '孩子把')
    foot('fl_tooth', c[93], t, comps=[tag('牙仙子：西方传说里的小仙女', S('L94') + 0.1)])
    info('fl_tooth', t, c[94], [CrossSection([('掉下来的牙', '放在枕头底下', t), ('第二天', '', WT('L94', '第二天')), ('零花钱', '', WT('L94', '零花钱'))], x=960, y=500, w=1400, box_h=160, title='孩子们相信的故事', hi=2, t_in=t)], dark=0.4, at=3.0)
    t = WT('L95', '前面每个')
    foot('mk_steam', c[94], t, at=2.0, comps=[H('装修和设备：没有仙女来付账', WT('L95', '也没有'), y=830, size=76)])
    demo(t, c[95])
    info('mk_steam', t, c[95], [LedgerTable('一天卖 400 杯 · 每个月', [('扣掉这笔钱以前', 34000, t + 0.2), ('装修、设备、加盟费的摊销', -10000, WT('L95', '那一万'))], ('老板真正赚到的', 24000, WT('L95', '才是老板')), x=820, y=500, w=1160, row_h=110, fmt='¥{:,.0f}', t_in=t + 0.05)], dark=0.34)
    LV = [('护城河', 'red', '开店的门槛不高，旁边很快就可能多出一家', WT('L97', '红灯')), ('定价权', 'red', '想多收 ¥2，客人转身就能去别家', WT('L98', '红灯')),
          ('资本回报', 'yellow', '示例账：400 杯不到 1 年回本，300 杯要 3 年', WT('L100', '黄灯')), ('现金流', 'green', '先收钱，后花钱；本钱不会长期压在货上', WT('L101', '绿灯'))]
    VC = dict(title='巴芒判据 · 一家加盟奶茶店', x=960, y=500, w=1480)
    k = WT('L97', '这条街') - 0.2
    overlays.append(VerdictCard(LV, t_in=S('L96') + 0.1, out=k - 0.3, **VC))
    info('fl_hk_stalls', c[95], k, dark=0.36)
    foot('nj_walk', k, c[97], comps=[tag('护城河：红灯', k + 0.1)])
    overlays.append(VerdictCard(LV, t_in=c[97] + 0.05, out=c[98] - 0.3, **VC)); info('fl_menu_back', c[97], c[98], dark=0.36)
    t = WT('L99', '也从') - 0.3
    foot('fl_tall', c[98], t, comps=[tag('当年走高端路线的奈雪', S('L99') + 0.2)])
    info('fl_red', t, c[99], [BarChart('奈雪直营店 · 平均每单多少钱', [
        ('2020 年', 43, 'white', WT('L99', '四十三') - 0.4, '¥43.0', WT('L99', '二〇二〇')), ('2025 年', 24.4, 'red', WT('L99', '降到了'), '¥24.4')], lo=0, hi=52, x=960, y=460, w=1440, label_w=220, row_h=120, t_in=t + 0.05, fmt='{:g}',
        caption='奈雪的茶招股书、2025 年年报 · 一单可能不止一杯')], dark=0.4)
    k, k2, k3 = WT('L101', '顾客下单') - 0.1, WT('L101', '原料隔'), WT('L101', '本钱') - 0.2
    overlays.append(VerdictCard(LV, t_in=c[99] + 0.05, out=k - 0.3, **VC))
    info('cv_coins', c[99], k, dark=0.34)
    foot('mk_card_pay', k, k2, at=4.0, comps=[tag('现金流：绿灯', k + 0.1)]); foot('mk_box_carry', k2, k3)
    overlays.append(VerdictCard(LV, t_in=k3 + 0.05, out=c[102] - 0.3, **VC)); info('mk_box_carry', k3, c[102], dark=0.34)
    t = WT('L103', '难的是')
    foot('cv_barista_milk', c[102], t, comps=[tag('看懂不难；开得好，收入也不错', WT('L103', '开得好'))])
    demo(t, c[103])
    overlays.append(BreakEven(t, t - 2, t - 2, t - 2, be_text=CUPS, cups=[(t, 400), (WT('L103', '一个月接'), 330), (WT('L103', '一个月，'), 380), (WT('L103', '都要'), 310)], t_cups=t + 0.1, out=c[103] - 0.3, t_in=t + 0.05, **BE))
    overlays.append(H('难的是：一个月接一个月，日均都要过 300 杯', t + 0.2, x=870, y=890, size=48, out=c[103] - 0.3))
    info('fl_foam', t, c[103], dark=0.34)
    t = WT('L104', '好生意')
    foot('cv_night_bldg', c[103], WT('L104', '四家'), at=0.3)
    info('sh_northbund', WT('L104', '四家'), t, [H('片中提到的四家茶饮公司，都是上市公司', WT('L104', '四家') + 0.05, y=500, size=62, color='white')], dark=0.34, kind='title')
    info('sh_northbund', t, c[104], [TitleCard('好生意 ≠ 好股票', t, sub='值不值得买，还要看价格', t_sub=WT('L104', '值不值得'), y=430, size=120, sub_color='white'),
                                         H('不构成任何投资建议，也不构成加盟建议', WT('L104', '本片'), y=700, size=52)], dark=0.34, kind='title')
    foot('fl_table', c[104], c[105], comps=[PriceTag(S('L105') + 0.3, 20, '', '回到那杯奶茶', x=1480, y=480, scale=1.3, out=c[105] - 0.3)])
    demo(c[105] + 0.1, c[107])
    k = WT('L107', '三百杯')
    overlays.append(CupStack([dict(name='老板赚到的', v=[(c[105], 2), (k, 0.001)], c='yellow', t=WT('L106', '最后剩'), gone=k), dict(name='房租、工资、水电、装修', v=[(c[105], 6), (k, 8)], c='green', t=WT('L106', '另外六块')),
                              dict(name='交给品牌', v=1, c='grey', t=WT('L106', '一块交')), dict(name='材料、杯子和吸管', v=6, c='cream', t=WT('L106', '六块买')), dict(name='优惠、平台和配送', v=5, c='red', t=WT('L106', '五块让'), empty=WT('L106', '五块让') + 0.7)],
                             title='同一杯 ¥20 的奶茶', t_in=c[105] + 0.05, out=c[107] - 0.3, **CUPX))
    overlays.append(PriceTag(WT('L106', '四百杯'), 400, '杯', '这家店，一天卖', prefix='', x=300, y=560, scale=0.95, out=S('L107') - 0.35)); overlays.append(PriceTag(k, 300, '杯', '这家店，一天卖', prefix='', x=300, y=560, scale=0.95, out=c[107] - 0.3))
    overlays.append(H('老板的 ¥2，没有了', WT('L107', '连这两块'), x=1370, y=880, size=60, color='red', out=c[107] - 0.3))
    info('fl_table', c[105], c[106], dark=0.36); info('fl_table', c[106], c[107], dark=0.36)
    t = WT('H08', '那就') - 0.55
    demo(c[107] + 0.1, t)
    overlays.append(BreakEven(c[107], c[107] - 2, c[107] - 2, c[107] - 2, cups=[(c[107], 300), (WT('H08', '卖不到'), 250)], t_cups=c[107] + 0.1, be_text=CUPS, out=t - 0.3, t_in=c[107] + 0.05, **BE))
    info('cv_chairs', c[107], t, dark=0.34)
    foot('cv_bulb', t, h[8], at=12.1 - (E('H08') - 0.05 - t), comps=[H('“' + BYE + '”', WT('H08', '那就') - 0.1, x=1400, y=500, size=92, color='white')])
    t = WT('L108', '你手里')
    foot('fl_macro', h[8], t)
    foot('fl_hand', t, t_main, comps=[H('这家店今天的第几杯？', WT('L108', '这家店'), y=830, size=92)])
    W = dict(color='white')
    info('mk_chinatown', t_main, t_end, [
        H('画面　实拍：Coverr、Mixkit（免费许可）；Flickr、维基共享资源的照片和影片（CC BY / CC BY-SA / CC0 / 公有领域）', t_main + 0.2, y=235, size=28, **W),
        H('CREDITS_1', t_main + 0.2, y=285, size=25, **W), H('CREDITS_2', t_main + 0.2, y=325, size=25, **W), H('完整署名见视频简介', t_main + 0.2, y=370, size=25, **W),
        H('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=440, size=28, **W), H('MUSIC_CREDITS', t_main + 0.5, y=485, size=28, **W),
        H('数据　奈雪的茶、古茗、沪上阿姨、茶百道的年报、中期报告和招股书；窄门餐眼（《中国城市报》引用）；', t_main + 0.8, y=560, size=28, **W), H('伯克希尔·哈撒韦 2000 年致股东信', t_main + 0.8, y=605, size=28, **W),
        H('话题　“好好告个别吧”的梗和餐饮博主勇哥的连麦，仅作话题引用，与本片没有合作关系；连麦、弹幕画面均为示意', t_main + 0.8, y=680, size=28, **W),
        H('单店的账是示例账，按假设估算；实拍里的店铺和人物，与片中的公司和数据无关', t_main + 1.1, y=755, size=28, color='grey'), H('本片不构成投资建议，也不构成加盟建议', t_main + 1.1, y=805, size=28, color='grey'),
    ], at=3.0, dark=0.42, kind='title')

    chapters = [
        dict(no='00', name='一杯二十块', beats=[('材料¥6–7', WT('L01', '六七块')), ('一亏一赚', WT('L05', '二十五亿')), ('老板赚多少', WT('L06', '到底')), ('是好生意吗', S('L08'))]),
        dict(no='01', name='拆开一杯', beats=[('一本示例账', WT('L11', '示例账')), ('没收到的钱', WT('L13', '没收到')), ('七五折', WT('L16', '七五折')), ('剩下¥8', s20), ('单位经济模型', WT('L22', '单位经济'))]),
        dict(no='02', name='第三百杯', beats=[('每月7.2万', WT('L28', '七万二')), ('盈亏平衡线', WT('L29', '盈亏平衡')), ('每天300杯', WT('L31', '三百杯')), ('第301杯', WT('L34', '第三百零一')), ('赚2元亏1.6元', WT('L38', '赚两块'))]),
        dict(no='03', name='少收两块', beats=[('房租+21杯', WT('L43', '二十一杯')), ('变成400杯', WT('L46', '每天四百')), ('白忙一场', WT('L48', '白忙')), ('单多了钱没多', WT('L53', '百分之五')), ('补贴退了', WT('L55', '补贴减少'))]),
        dict(no='04', name='三十六万', beats=[('多久回本', WT('L59', '多久')), ('10.6个月', WT('L62', '三万四')), ('整整三年', WT('L64', '整整')), ('多问一句', WT('L67', '要多问')), ('扣了没有', WT('L73', '扣了'))]),
        dict(no='05', name='两种老板', beats=[('自己开店', WT('L76', '一千二百')), ('收100花108', WT('L78', '一百零八')), ('给店里供货', WT('L80', '另一条路')), ('风险归谁', WT('L86', '这个风险')), ('一年关3千家', WT('L87', '三千家'))]),
        dict(no='06', name='巴芒眼光', beats=[('牙仙子', WT('L93', '牙仙子')), ('四盏灯', S('L96')), ('43元到24元', WT('L99', '二十四块')), ('不荐股', WT('L104', '好生意')), ('分掉¥20', S('L106')), ('第几杯', WT('L108', '你手里'))]),
    ]
    starts = [0.0, c[9], c[24], c[41], c[58], c[73], c[90], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）。Kevin MacLeod（incompetech.com，CC BY 4.0），每期换一套，不与前六期重复。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    TR = MUSIC
    energy = [(0, 0.5), (c[8], 0.5), (c[8] + 0.4, 1.5), (c[9] - 0.3, 1.5), (c[9] + 1.0, 0.0), (S('L29'), 0.0), (S('L33'), -1.0), (WT('L34', '第三百零一'), 0.5), (S('L36'), 0.0),
              (c[41] - 0.6, 0.0), (c[41] + 0.3, 0.5), (S('L49'), 0.0), (c[58] - 0.6, 0.0), (c[58] + 0.3, 0.0), (S('L71'), -1.0), (c[73], 0.5), (S('L77'), -0.5), (S('L80'), 0.0),
              (c[90] - 0.5, 0.0), (c[90] + 0.3, 1.0), (S('L93') + 0.5, 0.0), (c[104], 0.5), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=E('H01') + 0.05, kind='drop', dur=0.7, depth=12.0, note='好好告个别（开场灯灭）'), dict(t=E('L33') + 0.05, kind='drop', dur=0.7, depth=12.0, note='没有一分是利润'), dict(t=E('L48') + 0.05, kind='drop', dur=0.7, depth=12.0, note='五百三十多杯'),
            dict(t=E('L73') + 0.05, kind='drop', dur=0.8, depth=12.0, note='扣了没有'), dict(t=E('L102') + 0.05, kind='drop', dur=0.8, depth=12.0, note='两红一黄一绿'),
            dict(t=E('H08') + 0.05, kind='drop', dur=0.9, depth=12.0, note='好好告个别（灯灭）')]
    seg = lambda i, **k_: dict(file=MB + TR[i] + '.mp3', credit=cr(TR[i]), **k_)
    music = dict(segments=[
        seg(0, at=0.0, src=FIRST[0], until=c[9] + 0.5, fade_in=0.2, fade_out=1.6),
        seg(1, cue=c[9], first_beat=FIRST[1], until=c[41] + 0.8, fade_in=0.6, fade_out=2.0),
        seg(2, cue=c[41], first_beat=FIRST[2], until=c[58] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(3, cue=c[58], first_beat=FIRST[3], until=c[90] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(4, at=c[90] - 0.4, align_end=t_end, until=t_end, fade_in=1.6, fade_out=1.2),
    ], energy=energy, hits=hits)
    for sh in shots:
        for cp in sh['comps']:
            if isinstance(cp, Headline):
                if cp.s == 'MUSIC_CREDITS': cp.s = ' · '.join(TR)
                if cp.s.startswith('CREDITS_'): cp.s = credits(F, shots)[int(cp.s[-1]) - 1]
    not_numbers = [('L24', '一分钱'), ('L94', '二天')]            # “一分钱都没付”“第二天”是说法，不是数据
    return dict(hold=1.8, hold_rows=1.5, not_numbers=not_numbers, name='一杯20块的奶茶，老板到底赚多少？', chapters=chapters, shots=shots, end=t_end, overlays=overlays, music=music)


def credits(F, shots):
    """片中用到的 Flickr / 维基作者（按 media.json 的来源标注去重），排成两行；排不下的写“等”，完整署名在视频简介"""
    seen = []
    for s in shots:
        lab = F.meta[s['clip']].get('label', '')
        for k in ('Flickr ', '维基共享资源 '):
            if k in lab:
                n = lab.split(k)[1].strip()
                if n not in seen: seen.append(n)
    L, cur = [], ''
    for n in seen:
        if len((cur + '、' + n).encode('gbk', 'ignore')) > 128: L.append(cur); cur = n
        else: cur = cur + '、' + n if cur else n
    L.append(cur)
    return [L[0] + ('、' if len(L) > 1 else ''), (L[1] + (' 等' if len(L) > 2 else '')) if len(L) > 1 else ' ']


# 选曲（全部 Kevin MacLeod，incompetech.com，CC BY 4.0；前六期没用过）：
#   00 Groove Grove（放克律动，开场抓人）→ 01–02 Airport Lounge（轻快的咖啡馆波萨诺瓦，平稳，适合算账）→ 03 Intractable（低沉的律动，压力上来）
#   → 04–05 Vibing Over Venus（慵懒的电钢琴律动，长段讲道理）→ 06 Bossa Antigua（安静的波萨诺瓦，自然收尾对齐署名卡）
MUSIC = ['Groove Grove', 'Airport Lounge', 'Intractable', 'Vibing Over Venus', 'Bossa Antigua']
FIRST = [0.91, 0.07, 1.02, 0.07, 0.49]     # 每首第一拍（librosa 实测）
