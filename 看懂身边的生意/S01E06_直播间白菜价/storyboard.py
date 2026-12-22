"""S01E06《直播间的白菜价衣服，从哪里来的？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
规矩：
  · 讲“旧衣冒充新衣”的几句（L70–L77），不清晰露出任何能认出的店铺、库房或人：二手店、旧衣库房的照片只作虚化底。
  · 央视、法治日报、红星新闻的画面和版面不用（版权），只用文字写明出处。
  · 示例账的所有画面，右上角都挂“示例账 · 按假设估算”。
  · 一百个包裹（ParcelGrid）是贯穿 03–05 章的道具：绿 = 真正卖掉，暗灰 = 退回来。

章节与画面大纲（旁白句号 → 画面）：
00 九块九的裙子  L01 黑暗里刷手机 → 三枚价格牌 → L02 三个快切：衣服换得飞快 → L03 两枚词牌 → 《法治日报》 → L04 9.9 拆成四份
                 → L05 一车衣服 / 一排衣服 → L06 本集路线四镜 → L07 四盏灰灯 → L08 栏目名
01 怎么剩下的    L09–10 仓库 → L11 工厂 → 多做一些 → L12 店里 → 打包 → 拉走 → L13 换季打折 → L14–15 一排衣服按季填红
                 → L16 成本滑杆 100 → 50 → L17 十二格时间轴 → L18–20 现在卖 / 再放一年 → L21 公路 → L22 80% / 97% → L23 奥特莱斯 → 直播灯
02 两头的差价    L24 两头 → L25 中间人 → L26 库存套利 → L27–29 压货风险 → L30–32 唯品会流程 → L33 23 天 / 116 天
                 → L34–35 每 ¥100 算账表 → L36 250+ 品牌 → L37 特卖 ≠ 剩货
03 一百单的账    L38 架手机、开灯 → L39 示例账声明 → L40 ¥16 → ¥8 → L41 一百个包裹 → L42–43 退货率 → L44 退回一半 → L45–50 算账表 → L51 还没算流量
04 流量要花钱    L52 街上的人流 → L53 三种来源 → L54–55 红线 5.25 → 1.25 → L56 差四块 → L57–59 退八成，倒贴 90 → L60–62 交个朋友毛利率 → L63 另一种租金
05 九块九的真相  L64–67 回到 9.9：每件只剩 4.4 → L68 两条路 → L69 衣料 → L70–72 财经调查 → L73–74 一件旧毛衣的账 → L75–76 三笔钱都省掉
                 → L77–78 旧的要说是旧的 → L79 办法 → L80–81 怎么分辨
06 巴芒眼光      L82–88 1989 年信三张引用卡 → L89 时间不站在它这边 → L90–95 四盏灯 → L96–98 唯品会对照 → L99 不荐股 → L100–103 回到那条裙子 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (PriceTag, LedgerTable, BarChart, StackBar, CompareTable, CrossSection, Timeline, SliderGauge, QuoteCard, VerdictCard,
                        TitleCard, Headline, CarryTag, GarmentRow, ParcelGrid, SignalPath, Chips)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 1989 年致股东信')
DEMO = '示例账 · 按假设估算'


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    c = {k: cut(f'L{k:02d}', f'L{k + 1:02d}') for k in range(1, 103)}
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

    def info(clip, t0, t1, comps, at=0.0, dark=0.48, kind='infographic'):
        shots.append(dict(kind=kind, t0=t0, t1=t1, clip=clip, at=at, dark=dark, comps=list(comps)))

    def demo(t0, t1):
        overlays.append(CarryTag(DEMO, t0, out=t1 - 0.3))

    # ================================================================ 00 九块九的裙子
    t = WT('L01', '你可能进过')
    foot('cv_phone_dark', 0.0, t, at=1.0)
    foot('mk_shoot_rack', t, c[1], comps=[
        PriceTag(WT('L01', '六块九'), '6.9', '', 'T恤', x=470, y=520, scale=1.15),
        PriceTag(WT('L01', '九块九'), '9.9', '', '连衣裙', x=960, y=520, scale=1.15),
        PriceTag(WT('L01', '十二块九'), '12.9', '', '裤子', x=1450, y=520, scale=1.15)])
    t1, t2 = WT('L02', '只亮相'), WT('L02', '好像')
    foot('cv_rack_orange', c[1], t1, at=2.0)
    foot('cv_dress_hold', t1, t2, at=4.0)
    foot('cv_rack_floral', t2, c[2], at=2.0)
    t = WT('L03', '这些价格')
    foot('mk_shoot_wide', c[2], t, comps=[
        Chips([('大牌尾货', WT('L03', '大牌尾货')), ('撤柜清仓', WT('L03', '撤柜清仓'))], y=800, size=56)])
    info('mk_shoot_wide', t, c[3], [
        Chips([('¥6.9', t + 0.05), ('¥9.9', t + 0.25), ('¥12.9', t + 0.45), ('“大牌尾货”', WT('L03', '和说法')), ('“撤柜清仓”', WT('L03', '和说法') + 0.25)], y=290, size=46),
        TitleCard('《法治日报》', WT('L03', '法治日报'), sub='2025 年 11 月的一篇调查', t_sub=WT('L03', '二〇二五'), size=110, sub_color='white'),
    ], kind='title', dark=0.4)
    t = WT('L04', '这点钱')
    foot('mk_tape_box', c[3], t, comps=[PriceTag(WT('L04', '九块九'), '9.9', '包邮', '一件连衣裙', x=960, y=470, scale=1.2)])
    info('rail_parcels', t, c[4], [
        PriceTag(t, '9.9', '包邮', '一件连衣裙', x=960, y=400, scale=1.2),
        Chips([('衣服', WT('L04', '衣服')), ('快递', WT('L04', '快递')), ('人工', WT('L04', '人工')), ('平台的抽成', WT('L04', '平台'))],
              y=690, size=52, plus=True)])
    t1, t2 = WT('L05', '衣服到底'), WT('L05', '卖的人')
    foot('ws_cart_pull', c[4], t2, comps=[Headline('衣服从哪里来？', t1, y=800, size=84)])
    foot('gd_seated', t2, c[5], comps=[Headline('卖的人靠什么赚钱？', WT('L05', '靠什么'), y=800, size=84)])
    t1, t2, t3 = WT('L06', '再看'), WT('L06', '然后'), WT('L06', '看看九')
    foot('xc_racks', c[5], t1, comps=[CarryTag('① 衣服是怎么剩下来的', WT('L06', '衣服是'))])
    foot('gd_bundles', t1, t2, comps=[CarryTag('② 赚的是哪一段差价', t1 + 0.2)])
    foot('parcels_sz', t2, t3, comps=[CarryTag('③ 直播间 100 单的账', t2 + 0.2)])
    foot('cv_coins', t3, c[6], at=2.0, comps=[CarryTag('④ ¥9.9 够不够本', t3 + 0.1)])
    G4 = [('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)]
    info('brk_2025', c[6], c[7], [VerdictCard(G4, title='卖尾货，是不是一门好生意？', x=960, y=500, w=1000, t_in=S('L07') + 0.1)], dark=0.42)
    info('mk_night_traffic', c[7], c[8], [TitleCard('看懂「身边的生意」', WT('L08', '欢迎'), sub='第 6 集 · 直播间的白菜价衣服，从哪里来的？',
                                                  y=480, size=120)], kind='title', dark=0.55, at=2.0)

    # ================================================================ 01 怎么剩下的
    foot('cv_wh_shelves', c[8], c[9], comps=[CarryTag('先说真正的尾货', S('L09') + 0.1)])
    foot('cv_wh_pick', c[9], c[10], comps=[CarryTag('正规的尾货：主要有两个来源', WT('L10', '正规的'))])
    t = WT('L11', '工厂为了')
    foot('factory_th', c[10], t, comps=[CarryTag('① 工厂多做的', WT('L11', '工厂'))])
    info('factory_th', t, c[11], [
        CrossSection([('品牌下的订单', '', t), ('工厂多做一些', '保证交得够数', WT('L11', '会多做')), ('多出来的', '就成了尾货', WT('L11', '多出来'))],
                     x=960, y=500, w=1500, box_h=150, title='来源 ①　工厂', hi=2, t_in=t)])
    t1 = WT('L12', '由中间商')
    foot('cv_rack_black2', c[11], t1, comps=[CarryTag('② 积压的库存', WT('L12', '积压'))])
    foot('ws_packing', t1, c[12], comps=[CarryTag('中间商打包，再成批卖出去', t1 + 0.1)])
    t1, t2 = WT('L13', '服装要'), WT('L13', '押错')
    foot('cv_rack_black', c[12], t1, at=1.0)
    foot('xc_wide', t1, t2, comps=[CarryTag('第一期说过：森马 2025 年末，库存近 37 亿元', t1 + 0.1)])
    foot('sale_bkk', t2, c[13], comps=[CarryTag('押错款式、过了季 → 只能降价', t2 + 0.1)])
    t = WT('L14', '它在')
    foot('cv_sale50', c[13], t, at=2.6, comps=[Headline('能降到什么程度？', S('L14') + 0.1, y=250, size=80, out=t - 0.3)])
    info('cv_sale50', t, c[14], [
        TitleCard('朗姿股份 · 女装', t + 0.1, sub='2023 年的一份公告，写出了自己的规矩', t_sub=WT('L14', '写出'), size=100, sub_color='white')],
         kind='title', dark=0.42)
    a, b = WT('L15', '往后'), WT('L15', '就是全部'); st = (b - a) / 3
    info('cv_rack_pink', c[14], c[15], [
        GarmentRow([('第 5 季', '20%', 'cream', 0.20, 'red', WT('L15', '第五季'), WT('L15', '两成')),
                    ('第 6 季', '40%', 'cream', 0.40, 'red', a),
                    ('第 7 季', '60%', 'cream', 0.60, 'red', a + st),
                    ('第 8 季', '80%', 'cream', 0.80, 'red', a + 2 * st),
                    ('8 季以后', '100%', 'cream', 1.00, 'red', b)],
                   x=960, y=560, s=105, gap=300, t_in=S('L15') + 0.1, title='预计要低于成本处理的比例', title_dy=66,
                   caption='一年 4 个产品季 · 第 5 季 = 满了一年 · 朗姿股份公告'),
    ], dark=0.42)
    info('cv_steam', c[15], c[16], [
        SliderGauge('折价的底线', 0, 100, [(S('L16') + 0.2, 100), (WT('L16', '一半左右'), 50)], x=960, y=440, w=1200, unit='%', ticks=4,
                    t_in=S('L16') + 0.1, caption='100% = 做这件衣服的成本'),
        Chips([('是成本的一半', WT('L16', '是成本的一半', 1), 'green'), ('不是标价的一半', WT('L16', '不是标价'), 'red')], y=740, size=50)],
         dark=0.45)
    info('used_bales', c[16], c[17], [
        Timeline('一件衣服能放几季', list(range(1, 13)), S('L17') + 0.1, window=(0, 11, WT('L17', '过了十二季'), 'yellow'),
                 deadline=(11, WT('L17', '直接销毁'), '直接销毁'), x=960, y=500, cell=(104, 44)),
        Headline('免得影响品牌的高端形象', WT('L17', '免得'), y=770, size=48, color='white')], dark=0.42)
    foot('cv_wh_put', c[17], c[18], comps=[Headline('低于成本也要卖，图什么？', S('L18') + 0.2, y=800, size=76)])
    foot('ws_stock', c[18], c[19], comps=[CarryTag('做衣服的钱：早就花出去了', S('L19') + 0.2)])
    info('ws_stock', c[19], c[20], [
        Headline('该比的，不是卖价和成本', S('L20') + 0.1, y=230, size=50, color='white'),
        GarmentRow([('现在卖掉', '拿回多少？', 'green', 0, 'yellow', WT('L20', '现在卖掉')),
                    ('再放一年', '拿回多少？', ('cream', 0.5), 0, 'yellow', WT('L20', '再放一年'))],
                   x=960, y=600, s=130, gap=620, t_in=WT('L20', '而是'), val_size=54, name_size=40)], dark=0.42)
    foot('cv_highway2', c[20], c[21], comps=[Headline('想清掉的货，去了哪里？', S('L21') + 0.1, y=800, size=76)])
    t = WT('L22', '当年要卖')
    foot('ol_inside', c[21], t, comps=[CarryTag('安正时尚 · 2026 年给交易所的回复', WT('L22', '二〇二六'))])
    info('ol_front', t, c[22], [
        BarChart('在奥特莱斯和电商渠道卖掉的比例', [
            ('当年要卖的货', 80, 'white', WT('L22', '八成'), '80%', t + 0.1),
            ('上一年留下来的货', 97, 'yellow', WT('L22', '百分之九十七'), '97%', WT('L22', '上一年')),
        ], lo=0, hi=110, x=960, y=460, w=1440, label_w=400, t_in=t + 0.1, caption='安正时尚 2026 年回复交易所的公告')], dark=0.45)
    t = WT('L23', '而直播间')
    foot('ol_front', c[22], t, comps=[CarryTag('放得越久，越靠奥特莱斯和网上来消化', WT('L23', '就越要'))])
    foot('mk_ringlight', t, c[23], at=1.0, comps=[CarryTag('直播间：网上的一个出口', WT('L23', '一个出口'))])

    # ================================================================ 02 两头的差价
    t = WT('L24', '想捡便宜')
    foot('ws_stack', c[23], t, comps=[CarryTag('一头：一次甩掉几千件', S('L24') + 0.1)])
    foot('cv_market_browse', t, c[24], comps=[CarryTag('另一头：一次只买一两件', t + 0.1)])
    info('gd_cart', c[24], c[25], [
        CrossSection([('想清库存的人', '几千件', S('L25') + 0.1), ('中间的人', '一口气收下来', WT('L25', '一个人')), ('想捡便宜的顾客', '一件一件买', WT('L25', '再一件'))],
                     x=960, y=500, w=1500, box_h=150, title='两头碰不上面', hi=1, t_in=S('L25') + 0.1)])
    info('gd_bundles', c[25], c[26], [
        Chips([('低价成批收进来', S('L26') + 0.1), ('加价零卖出去', WT('L26', '加了价')), ('赚中间的差价', WT('L26', '赚中间'))], y=390, size=46, arrows=True),
        Headline('朗姿处理过季货，最低约为成本的 50%', WT('L26', '成批') , y=500, size=36, color='grey'),
        TitleCard('「库存套利」', WT('L26', '库存套利'), y=660, size=130)], dark=0.42)
    foot('ws_porter', c[26], c[27], comps=[Headline('差价不是白拿的', S('L27') + 0.2, y=800, size=80)])
    t1, t2 = WT('L28', '收货的钱'), WT('L28', '要是卖')
    foot('cv_rack_green', c[27], t1, comps=[Chips([('尺码不齐', WT('L28', '尺码')), ('款式不全', WT('L28', '款式'))], y=820, size=50)])
    foot('mk_card_phone', t1, t2, comps=[CarryTag('收货的钱，得先垫上', t1 + 0.2)])
    foot('gd_boxes', t2, c[28], comps=[CarryTag('卖不掉，就压在自己手里', WT('L28', '压在'))])
    info('gd_boxes', c[28], c[29], [
        StackBar('卖出去的价钱', [('收货的本钱', 40, 'grey', S('L29') + 0.1), ('替别人压货的报酬', 28, 'yellow', WT('L29', '替别人')), ('其余的差价', 32, 'cream', S('L29') + 0.4)],
                 x=960, y=500, w=1400, h=120, fmt='', note='示意 · 长短不代表真实比例', name_size=36, t_in=S('L29') + 0.1)], dark=0.42)
    t = WT('L30', '专做品牌')
    foot('mk_inventory', c[29], t, comps=[CarryTag('想做大，最怕压货', WT('L30', '最怕'))])
    foot('cv_tablet_shop', t, c[30], comps=[CarryTag('唯品会：专做品牌特卖，2025 年营收 1,059 亿元', WT('L30', '唯品会'))])
    foot('cv_wh_pick', c[30], c[31], at=6.0, comps=[CarryTag('一部分货：直接向品牌低价买断', WT('L31', '直接向'))])
    info('mk_box_carry', c[31], c[32], [
        CrossSection([('顾客先下单', '', WT('L32', '顾客先')), ('品牌接到通知', '', WT('L32', '品牌接')), ('再把货送出来', '', WT('L32', '再把'))],
                     x=960, y=430, w=1500, box_h=150, title='更常见的做法', t_in=S('L32') + 0.1),
        Chips([('提前备进仓库的货', WT('L32', '就算是')), ('没卖掉', WT('L32', '特卖结束')), ('大部分可以退给品牌', WT('L32', '大部分'), 'green')], y=720, size=44, arrows=True)])
    t = WT('L33', '用第二期')
    foot('mk_courier_boxes', c[32], t, comps=[CarryTag('货压在它手里的时间很短', S('L33') + 0.1)])
    info('mk_inventory', t, c[33], [
        BarChart('货从进来到卖掉，大约要多少天（粗算）', [
            ('唯品会 · 2025 年', 23, 'green', WT('L33', '二十三天'), '23 天', WT('L33', '它的存货')),
            ('迅销（优衣库）· 2026 财年', 116, 'white', WT('L33', '一百一十六'), '116 天', WT('L33', '迅销')),
        ], lo=0, hi=135, x=960, y=460, w=1500, label_w=540, t_in=t + 0.1, caption='平均存货 ÷ 营业成本 × 365 · 按两家年报计算'),
    ], at=3.0)
    rows = [('营收', 100, WT('L34', '每一百块')), ('卖货的成本', -76.9, WT('L34', '毛利')),
            ('物流', -7.8, WT('L35', '物流')), ('营销', -2.8, WT('L35', '营销')), ('技术和管理', -5.8, WT('L35', '技术')), ('其他收入', 1.0, WT('L35', '其他收入'))]
    YUAN = lambda x: f'¥{x:.1f}' if abs(x) < 100 else f'¥{x:g}'
    c35 = c[35] + 1.3                             # “最后留下七块七”再停 1.3 秒，来得及读完整张表
    overlays.extend([
        LedgerTable('唯品会 · 2025 年 · 每 ¥100 营收', rows, ('经营利润', 7.7, WT('L35', '七块七')), x=700, y=490, w=880, row_h=72, fmt=YUAN, plus=True,
                    t_in=S('L34') + 0.1, out=c35 - 0.3, note='唯品会 2025 年年报 · 四舍五入到 ¥0.1'),
        PriceTag(WT('L34', '二十三块一'), 23.1, '', '每 ¥100 的毛利', x=1510, y=370, dec=1, scale=1.1, hang=False, out=c35 - 0.3),
        PriceTag(WT('L35', '七块七'), 7.7, '', '最后留下的', x=1510, y=640, dec=1, scale=1.1, hang=False, out=c35 - 0.3)])
    info('cv_calc', c[33], c[34], [], dark=0.42)
    info('mk_card_phone', c[34], c35, [], dark=0.42)
    t = WT('L36', '专门为')
    foot('fa_cutting', c35, t, comps=[PriceTag(WT('L36', '两百五十多'), '250+', '个品牌', '2025 年', x=960, y=500, prefix='', scale=1.2, out=t - 0.3)])
    foot('xc_table', t, c[36], comps=[CarryTag('专门为唯品会的渠道开发商品', t + 0.2)])
    t = WT('L37', '也可能')
    foot('cv_rack_blue', c[36], t, comps=[CarryTag('写着“特卖”，不一定是卖剩下的', WT('L37', '不一定'))])
    foot('cv_steam_man', t, c[37], comps=[CarryTag('也可能一开始就是为它做的新货', WT('L37', '新货'))])

    # ================================================================ 03 一百单的账
    t = WT('L38', '没有唯品会')
    foot('mk_light_on', c[37], t, at=1.0, comps=[CarryTag('现在回到直播间', S('L38') + 0.1)])
    foot('cv_holder', t, c[38], comps=[CarryTag('没有一年 1,059 亿元营收的规模', WT('L38', '这样的规模'))])
    t = WT('L39', '下面这笔')
    info('cv_holder', c[38], t, [Headline('卖尾货的直播间，到底赚多少？', S('L39') + 0.1, y=360, size=60),
                                 Headline('公开的完整账本：没有找到', WT('L39', '没有找到'), y=520, size=72, color='white')], at=3.0)
    info('mk_count_usd', t, c[39], [TitleCard('下面是一笔「示例账」', t + 0.1, sub='按假设算出来的，不是哪一家的真实账', t_sub=WT('L39', '不是哪'), size=100,
                                              sub_color='white')], kind='title', dark=0.4)
    demo(S('L40'), c[41])
    info('mk_sew_needle2', c[39], c[40], [
        PriceTag(WT('L40', '十六块'), 16, '', '当初的成本', x=520, y=470, scale=1.2),
        Chips([('按成本的一半清掉', WT('L40', '按成本'))], x=960, y=470, size=40),
        PriceTag(WT('L40', '八块钱'), 8, '', '收货价', x=1400, y=470, scale=1.2)], dark=0.42)
    info('parcels_sz', c[40], c[41], [
        ParcelGrid([(0, 100, WT('L41', '卖出一百单'), 'cream', 1.2)], x=620, y=480, t_in=S('L41') + 0.1, label=[('卖出 100 单', WT('L41', '卖出一百单'), 'white')]),
        PriceTag(WT('L41', '三十块'), 30, '一件', '卖价', x=1330, y=330, scale=1.1),
        PriceTag(WT('L41', '三千块'), 3000, '', '看上去的生意', x=1330, y=620, scale=1.25, rolling=True, hang=False)], dark=0.42)
    foot('mk_open_parcel', c[41], c[42], comps=[Headline('退货的人很多', WT('L42', '退货'), y=800, size=80)])
    info('mk_receive_parcel', c[42], c[43], [
        BarChart('2025 年 · 在抖音平台的退货率', [
            ('森马', 54.6, 'white', WT('L43', '五十四点六'), '54.6%', WT('L43', '森马')),
            ('朗姿', 80.8, 'red', WT('L43', '八十点八'), '80.8%', WT('L43', '朗姿')),
        ], lo=0, hi=100, x=960, y=460, w=1400, label_w=220, t_in=S('L43') + 0.1, caption='两家公司 2025 年年报')])
    demo(WT('L44', '先假设'), c[50])
    t = WT('L44', '先假设')
    grid = ParcelGrid([(0, 100, t, 'cream', 0.3), (50, 100, WT('L44', '退回来'), 'off', 1.2), (0, 50, WT('L44', '真正收到'), 'green', 0.9)], x=1390, y=430, box=(36, 29), gap=(11, 11), t_in=t,
                      out=c[50] - 0.3, label=[('先假设退一半', t, 'white'), ('退回 50 单', WT('L44', '退回来'), 'grey'), ('真正卖掉 50 单', WT('L44', '真正收到'), 'green')])
    overlays.append(grid)
    info('mk_receive_parcel', c[43], c[44], [
        Headline('森马、朗姿：卖的是品牌货', S('L44') + 0.1, y=400, size=64, color='white', out=t - 0.3),
        Headline('尾货直播间的退货率：没有查到', WT('L44', '我们没有'), y=520, size=64, color='white', out=t - 0.3),
        PriceTag(WT('L44', '一千五百'), 1500, '', '真正收到的钱', x=600, y=460, scale=1.35, out=S('L45') - 0.3)], at=2.0, dark=0.42)
    led = LedgerTable('一百单 · 真正卖掉 50 件', [
        ('收到', 1500, S('L45') + 0.1), ('衣服：50 件 × ¥8', -400, WT('L46', '四百块')), ('运费：100 单 × ¥3', -300, WT('L47', '三百块')),
        ('人工：100 单 × ¥2', -200, WT('L48', '两百块')), ('平台：¥1,500 × 5%', -75, WT('L49', '七十五'))],
        ('还剩', 525, WT('L50', '五百二十五')), x=610, y=505, w=920, row_h=80, fmt='¥{:,.0f}', t_in=S('L45') + 0.05, out=c[50] - 0.3)
    overlays.append(led)
    overlays.append(PriceTag(WT('L50', '五块两毛五'), 5.25, '', '摊到发出去的每一单', x=1390, y=800, dec=2, scale=0.95, rolling=True, hang=False, out=c[50] - 0.3))
    ov = lambda s, t0, t1: overlays.append(Headline(s, t0, x=1390, y=745, size=32, color='grey', out=t1 - 0.3))
    ov('退回来的 50 件：就当全都能接着卖', WT('L46', '就当'), c[46]); ov('退货的运费：先不算在卖家头上', WT('L47', '退货的'), c[47])
    ov('抖音对服装的基础费率：5%', WT('L49', '基础费率'), c[49])
    info('mk_filler', c[44], c[46], [], dark=0.36)
    info('mk_courier_dolly2', c[46], c[47], [], dark=0.36)
    info('mk_tape_box', c[47], c[48], [], dark=0.36)
    info('mk_phone_hands', c[48], c[50], [], dark=0.36)
    t = WT('L51', '最要紧')
    foot('mk_studio_vlog', c[50], t, comps=[CarryTag('还没算：场地、水电', WT('L51', '场地'))])
    foot('cv_tripod', t, c[51], comps=[Headline('还没算：流量', WT('L51', '流量'), y=800, size=92)])

    # ================================================================ 04 流量要花钱
    foot('nj_walk', c[51], c[52], comps=[CarryTag('房租，有一部分在买门口的人流', WT('L52', '买门口'))])
    foot('cv_crossing', c[52], c[53], at=1.0, comps=[
        Chips([('自己找来的', WT('L53', '自己找来')), ('平台免费推荐的', WT('L53', '平台免费')), ('花钱买广告引来的', WT('L53', '花钱买'), 'yellow')], y=800, size=50)])
    demo(S('L54'), c[56])
    o55 = c[55] - 0.3
    overlays.extend([
        SliderGauge('平均每发出一单，买流量花多少', 0, 10,
                    [(S('L54') + 0.2, 1.0), (WT('L54', '平均每') , 1.0), (WT('L54', '只要超过'), 3.0), (WT('L54', '就亏'), 7.0), (S('L55') + 0.2, 7.0), (WT('L55', '这条线'), 3.0)],
                    red=([(WT('L54', '五块两毛五'), 5.25), (WT('L55', '只剩一块'), 5.25), (WT('L55', '只剩一块') + 0.9, 1.25)], '超过就亏', WT('L54', '五块两毛五')),
                    x=960, y=520, w=1200, unit=' 元', dec=2, ticks=5, tick_dec=0, t_in=S('L54') + 0.1, t_val=WT('L54', '平均每'), out=o55),
        Headline('这条线：¥5.25', WT('L54', '五块两毛五'), y=760, size=64, out=WT('L55', '这条线') - 0.3),
        Headline('按 ¥16 拿货：只剩 ¥1.25', WT('L55', '一块两毛五'), y=760, size=64, color='red', out=o55)])
    info('mk_ring_phone', c[53], c[55], [], dark=0.4)
    info('mk_shopbags', c[55], c[56], [
        Chips([('一件贵 ¥8', S('L56') + 0.1), ('只有一半真正卖掉', WT('L56', '只有一半')), ('每一单差 ¥4', WT('L56', '差四块'), 'yellow')], y=330, size=48, arrows=True),
        BarChart('每发出一单，还剩多少钱可以买流量', [
            ('尾货：进价 ¥8', 5.25, 'green', WT('L56', '这就是'), '¥5.25'), ('原成本：进价 ¥16', 1.25, 'red', WT('L56', '这就是') + 0.3, '¥1.25')],
            lo=0, hi=6.5, x=960, y=640, w=1300, label_w=360, t_in=WT('L56', '这就是'), fmt='{:g}')], dark=0.42)
    demo(WT('L57', '进价还是'), c[59])
    o58 = c[58] - 0.3; t = WT('L57', '假如')
    overlays.extend([
        ParcelGrid([(0, 100, c[56] + 0.1, 'cream', 0.3), (0, 50, c[56] + 0.3, 'green', 0.3), (50, 100, c[56] + 0.3, 'off', 0.3), (20, 50, WT('L57', '八成'), 'off', 1.0)], x=1390, y=430, box=(36, 29), gap=(11, 11), out=o58,
                   label=[('退五成：卖掉 50 单', S('L57') + 0.4, 'white'), ('退八成：只成交 20 单', WT('L57', '八成'), 'red')]),
        LedgerTable('一百单 · 真正卖掉 20 件', [
            ('收到：20 件 × ¥30', 600, WT('L57', '六百块')), ('衣服：20 件 × ¥8', -160, WT('L58', '一百六')), ('平台：¥600 × 5%', -30, WT('L58', '三十')),
            ('运费和人工：100 单 × ¥5', -500, WT('L58', '五百'))], ('还没买流量，就已经', -90, WT('L58', '亏了')), x=610, y=490, w=960, row_h=82, fmt='¥{:,.0f}', t_in=t, out=o58)])
    info('mk_parcel_clerk', c[56], c[57], [], dark=0.36)
    info('parcels_sz', c[57], c[58], [], dark=0.36)
    info('cv_rack_black', c[58], c[59], [
        BarChart('同样 ¥8 收来的衣服 · 100 单 · 还没买流量', [
            ('退五成', 525, 'green', S('L59') + 0.3, '+¥525'), ('退八成', -90, 'red', WT('L59', '倒贴'), '−¥90', WT('L59', '退的人'))],
            lo=-150, hi=650, x=960, y=480, w=1300, label_w=220, t_in=S('L59') + 0.1, fmt='{:g}')], dark=0.42, at=2.0)
    foot('mk_ring_phone', c[59], c[60], label='示意 · Mixkit', comps=[CarryTag('交个朋友：主要替商家卖货，收营销费和佣金', WT('L60', '主要是'))])
    info('mk_studio_vlog', c[60], c[61], [
        Headline('交个朋友 · 2025 年 · 直播等新媒体业务', S('L61') + 0.1, y=230, size=44, color='white'),
        Headline('收入：+30.6%', WT('L61', '三成'), y=310, size=56, color='green'),
        SliderGauge('毛利率', 30, 60, [(WT('L61', '五十点五'), 50.5), (WT('L61', '四十点六'), 40.6)], x=960, y=570, w=1200, unit='%', dec=1, ticks=6, tick_dec=0,
                    t_in=WT('L61', '毛利率'), t_val=WT('L61', '五十点五'), marks=[(50.5, '2024 年 50.5%', WT('L61', '四十点六'))], caption='交个朋友 2025 年年报'),
        Headline('原因：平台流量的获取成本上升', WT('L61', '平台流量'), y=820, size=52)], dark=0.4)
    info('mk_studio_vlog2', c[61], c[62], [
        BarChart('这块业务的毛利率 · 上半年对上半年', [
            ('2025 年上半年', 43.7, 'white', WT('L62', '毛利率'), '43.7%'), ('2026 年上半年', 42.1, 'red', WT('L62', '一点六'), '42.1%', WT('L62', '毛利率') + 0.2)],
            lo=0, hi=52, x=960, y=430, w=1300, label_w=340, t_in=S('L62') + 0.1, caption='交个朋友 2026 年中期报告'),
        Headline('又低了 1.6 个百分点：主要还是流量成本', WT('L62', '一点六'), y=720, size=52)], dark=0.4)
    t = WT('L63', '却要付')
    foot('gd_shoppers', c[62], t, comps=[CarryTag('省下了街边的房租', WT('L63', '省下'))])
    foot('cv_phone_scroll', t, c[63], comps=[Headline('流量，就是另一种租金', WT('L63', '另一种'), y=800, size=80)])

    # ================================================================ 05 九块九的真相
    demo(S('L64'), c[68])
    o64 = WT('L65', '一百单') - 0.45; i65 = WT('L65', '一百单') - 0.1
    info('cv_dress_mirror', c[63], c[64], [
        PriceTag(WT('L64', '八块钱'), 8, '', '同一件尾货的收货价', x=560, y=470, scale=1.2, out=o64),
        PriceTag(WT('L64', '九块九'), '9.9', '包邮', '只卖', x=1360, y=470, scale=1.2, out=o64),
        Headline('回到开头：¥9.9 包邮', S('L64') + 0.1, y=240, size=56, color='white', out=o64),
        Headline('会怎么样？', WT('L64', '还包邮'), y=740, size=72, out=o64)], dark=0.42)
    o67 = c[67] - 0.3
    overlays.extend([
        ParcelGrid([(0, 100, WT('L65', '一百单'), 'cream', 0.8), (0, 100, WT('L65', '一件都不退'), 'green', 1.0)], x=1390, y=430, box=(36, 29), gap=(11, 11), t_in=i65, out=o67,
                   label=[('100 单，一件都不退', WT('L65', '一件都不退'), 'green')]),
        LedgerTable('往最好里想', [('收到：100 单 × ¥9.9', 990, WT('L65', '九百九十')), ('运费和人工：100 单 × ¥5', -500, WT('L66', '五百块')),
                                ('平台：¥990 × 5%', -49.5, WT('L66', '五十块'))], ('留给 100 件衣服', 440.5, WT('L66', '留给')), x=610, y=440, w=960, row_h=84,
                    fmt=lambda v: f'¥{v:,.1f}' if abs(v - round(v)) > 1e-6 else f'¥{v:,.0f}', t_in=i65, out=o67),
        PriceTag(WT('L66', '四块四'), '4.4', '', '留给每件衣服的', x=1210, y=800, scale=0.95, hang=False, out=o67),
        PriceTag(WT('L67', '八块钱'), 8, '', '进价', x=1590, y=800, scale=0.95, hang=False, out=o67),
        Headline('<', WT('L67', '八块钱'), x=1430, y=805, size=80, color='red', out=o67)])
    info('cv_fold_pile', c[64], c[65], [], dark=0.36)
    info('mk_trailers', c[65], c[66], [], dark=0.36)
    info('cv_coins', c[66], c[67], [], dark=0.36, at=5.0)
    t = WT('L68', '要么', 1)
    info('gd_colorracks', c[67], c[68], [
        Headline('按这笔账，¥9.9 包邮只有两种可能', S('L68') + 0.3, y=240, size=50, color='white'),
        Chips([('① 亏本赚吆喝', WT('L68', '要么'))], x=560, y=480, size=60), Headline('指望你留下来再买别的', WT('L68', '指望'), x=560, y=610, size=42, color='white'),
        Chips([('② 本钱还要低得多', t, 'yellow')], x=1360, y=480, size=60), Headline('远低于 ¥8', t + 0.8, x=1360, y=610, size=42, color='white')], dark=0.42)
    t1, t2 = WT('L69', '有的本来'), WT('L69', '还有一种')
    foot('cv_steam', c[68], t1, at=2.0)
    foot('cv_fold_pile', t1, t2, at=1.0, comps=[CarryTag('一种：用料简单、做得便宜', t1 + 0.2)])
    foot('mk_light_on', t2, c[69], at=4.4, comps=[Headline('还有一种，主播不会告诉你', t2 + 0.2, y=800, size=72)])
    info('used_bags', c[69], c[70], [Headline('2025 年 12 月', S('L70') + 0.1, y=330, size=56, color='white'),
                                      TitleCard('央视《财经调查》', WT('L70', '央视'), sub='曝光的，就是这一种', t_sub=WT('L70', '曝光'), size=110, sub_color='white')], kind='title', dark=0.36)
    t = WT('L71', '几天以后')
    foot('used_bins', c[70], t, comps=[CarryTag('定位器装进衣服和鞋子，投进旧衣回收箱', WT('L71', '投进'))])
    info('mk_crossroads', t, c[71], [
        SignalPath('旧衣回收箱', '旧衣分拣厂', t, WT('L71', '信号'), 60, t_b=WT('L71', '那是一家'), x=960, y=640, w=1100, title='定位信号出现在哪里')], dark=0.5)
    t1, t2 = WT('L72', '几乎都'), WT('L72', '他还')
    foot('cv_bagging', c[71], t1, comps=[CarryTag('央视报道里，直播间老板承认', WT('L72', '承认'))], label='示意 · Coverr')
    foot('cv_rack_black', t1, t2, at=5.0, label='示意 · Coverr', comps=[Chips([('不清洗', WT('L72', '不清洗'), 'red'), ('不消毒', WT('L72', '不消毒'), 'red'), ('直接挂上衣架卖', WT('L72', '直接挂'), 'cream')], y=800, size=52)])
    info('cv_rack_black', t2, c[72], [Headline('他还强调', t2 + 0.1, y=350, size=56, color='white'), Headline('绝不能说这是“二手的”', WT('L72', '绝不能'), y=500, size=92, color='red')], dark=0.4)
    o74 = c[74] - 0.3
    overlays.extend([
        LedgerTable('一件旧毛衣', [('进价', 3, WT('L73', '进价')), ('运费', 3, WT('L73', '运费')), ('主播提成', 1, WT('L73', '主播提成'))],
                    ('合计', 7, WT('L73', '一块。')), x=600, y=460, w=800, row_h=88, fmt='¥{:g}', t_in=WT('L73', '一件旧'), out=o74, note='一位从业者算的账 · 红星新闻 2024 年 2 月报道'),
        PriceTag(WT('L74', '九块九'), '9.9', '', '卖这个价也不亏', x=1390, y=330, scale=1.05, out=o74),
        PriceTag(WT('L74', '十九块九'), '19.9', '', '平时', x=1220, y=640, scale=1.05, out=o74),
        PriceTag(WT('L74', '二十九'), '29.9', '', '平时', x=1580, y=640, scale=1.05, out=o74)])
    info('used_racks', c[72], c[73], [Headline('红星新闻 · 2024 年的一篇报道', S('L73') + 0.1, y=420, size=60, color='white', out=WT('L73', '一件旧') - 0.3)], dark=0.36)
    info('used_racks2', c[73], c[74], [], dark=0.36)
    info('mk_shoot_rack', c[74], c[75], [
        Headline('这类直播间，常常标着', S('L75') + 0.1, y=240, size=52, color='white'),
        Chips([('默认微瑕', WT('L75', '默认微瑕')), ('不退不换', WT('L75', '不退不换'), 'red')], y=400, size=68),
        Chips([('低价', WT('L75', '低价')), ('平台的免费流量', WT('L75', '平台的免费'), 'yellow')], y=640, size=56, arrows=True)], dark=0.4)
    info('used_jeans', c[75], c[76], [
        CompareTable(['正规的尾货', '旧衣冒充新衣'], [
            ('进货', ['按成本一半收', ('更便宜', WT('L76', '进货便宜') + 0.4, 'red')], WT('L76', '进货')),
            ('退货', ['得认', ('不认', WT('L76', '不认'), 'red')], WT('L76', '退货')),
            ('流量', ['往往得花钱买', ('不买', WT('L76', '不买'), 'red')], WT('L76', '流量'))],
            x=960, y=440, w=1400, row_h=100, t_in=S('L76')),
        Headline('三笔大钱，差不多都省掉了', WT('L76', '差不多'), y=760, size=60)], dark=0.36)
    foot('gd_waiting', c[76], c[77], comps=[CarryTag('从业者：老实卖尾货，干不过卖旧衣', WT('L77', '干不过'))])
    t = WT('L78', '问题是')
    foot('cv_market_rack', c[77], t)
    info('used_vintage', t, c[78], [Headline('把旧的，说成新的', t + 0.1, y=500, size=110, color='red')], dark=0.4)
    t = WT('L79', '直播间不能')
    foot('samr_gate', c[78], t, comps=[CarryTag('《直播电商监督管理办法》2026 年 2 月起施行', WT('L79', '直播电商'))])
    info('samr_tower', t, c[79], [
        Headline('《直播电商监督管理办法》', t, y=230, size=52),
        Headline('对商品的质量、性能等', WT('L79', '质量'), y=380, size=52, color='white'),
        Headline('不能作虚假或者引人误解的宣传', WT('L79', '虚假'), y=460, size=60, color='white'),
        Headline('打折促销', WT('L79', '打折'), y=640, size=52, color='white'), Headline('要标明是跟什么价格比的', WT('L79', '要标明'), y=720, size=60, color='white')], dark=0.4)
    t = WT('L80', '真正的')
    foot('cv_rack_floral', c[79], t, at=5.0, comps=[CarryTag('怎么分辨？业内人士的一条线索', WT('L80', '业内人士'))])
    k0 = WT('L80', '同一款')
    info('cv_rack_floral', t, c[80], [
        GarmentRow([(z, '', 'green', 0, None, k0 + 0.15 * i) for i, z in enumerate(['S', 'M', 'L', 'XL', 'XXL'])], kind='dress', x=960, y=500, s=115, gap=270, t_in=t + 0.1, name_size=40),
        Headline('真正的尾货：同一款，通常不止 1 件', t + 0.2, y=790, size=56)], dark=0.42)
    info('cv_rack_floral', c[80], c[81], [
        Chips([('每件都“仅此一件”', WT('L81', '每一件')), ('不让退', WT('L81', '还不让'), 'red')], y=420, size=64, plus=True),
        Headline('多留个心眼', WT('L81', '多留'), y=660, size=110)], dark=0.4)

    # ================================================================ 06 巴芒眼光
    foot('buffett_selectusa', c[81], c[82], comps=[CarryTag('卖尾货，是一门好生意吗？', WT('L82', '卖尾货'))])
    t = WT('L83', '在一九八九')
    foot('brk_2025', c[82], t)
    foot('butt_macro', t, c[83], comps=[CarryTag('伯克希尔 1989 年致股东信 · “烟蒂”式投资', WT('L83', '致股东信'))])
    info('butt_road', c[83], c[84], [
        QuoteCard('A cigar butt found on the street that has only one puff left in it may not offer much of a smoke, but the “bargain purchase” '
                  'will make that puff all profit.',
                  '街上捡来的烟蒂只剩最后一口，抽起来没多大意思，\n但因为捡得便宜，这一口全是赚的。', *BUFFETT, S('L84') + 0.1, t_zh=WT('L84', '街上'), x=960, y=480, w=1560)], dark=0.4)
    t = WT('L85', '只要收得')
    foot('ws_aisle', c[84], t, comps=[CarryTag('尾货：服装生意里的烟蒂', S('L85') + 0.1)])
    foot('ws_rack', t, c[85], comps=[CarryTag('示例账里：原成本 ¥16 的衣服，¥8 收来', t + 0.1), Chips([('收得够便宜', t + 0.1), ('卖得掉', WT('L85', '又卖得掉')), ('这一批有得赚', WT('L85', '这一批'), 'green')], y=800, size=50, plus=False, arrows=True)])
    info('buffett_ku', c[85], c[86], [
        QuoteCard('Unless you are a liquidator, that kind of approach to buying businesses is foolish.',
                  '除非你是专做清算的人，\n否则用这种办法去买企业，是愚蠢的。', *BUFFETT, S('L86') + 0.1, t_zh=WT('L86', '除非'), x=960, y=480, w=1500)], dark=0.38)
    t = WT('L87', '只是抽完')
    foot('gd_rackbags', c[86], t, comps=[CarryTag('卖尾货，做的恰恰就是清算', S('L87') + 0.2)])
    foot('gd_cart', t, c[87], comps=[CarryTag('抽完这一口，就得去找下一个', t + 0.2)])
    info('brk_2025', c[87], c[88], [
        QuoteCard('Time is the friend of the wonderful business, the enemy of the mediocre.',
                  '时间是优秀生意的朋友，\n是平庸生意的敌人。', *BUFFETT, S('L88') + 0.1, t_zh=WT('L88', '时间'), x=960, y=480, w=1500)], dark=0.38)
    k0 = WT('L89', '多放一季'); k1 = WT('L89', '又便宜')
    info('cv_wh_shelves', c[88], c[89], [
        Headline('时间不站在卖尾货的人这边', WT('L89', '恰恰不'), y=230, size=56),
        GarmentRow([('现在', '', 'cream', 0, None, S('L89') + 0.1), ('多放一季', '更便宜', ('cream', 0.72), 0, 'red', k0, k1), ('再放一季', '更便宜', ('cream', 0.48), 0, 'red', k0 + 0.35, k1 + 0.25),
                    ('又一季', '更便宜', ('cream', 0.28), 0, 'red', k0 + 0.7, k1 + 0.5)], x=960, y=610, s=115, gap=360, t_in=S('L89') + 0.1, val_size=40),
        Headline('朗姿女装：放到第 5 季，预计 20% 要低于成本卖；过了第 8 季，100%', k1 - 0.1, y=840, size=32, color='grey')], dark=0.45)
    LV = [('护城河', 'red', '货别人也能收，直播别人也能开', WT('L91', '红灯')), ('定价权', 'red', '便宜就是最大的招牌，一涨价客人就可能走', WT('L92', '红灯')),
          ('资本回报', 'yellow', '卖得快回报不低，收错一批就可能搭进去', WT('L93', '黄灯')), ('现金流', 'yellow', '先花钱，后收钱；示例账里退货到 80%，每 100 单倒亏 ¥90', WT('L94', '黄灯'))]
    overlays.append(VerdictCard(LV, title='巴芒判据 · 靠收尾货的直播间', x=960, y=500, w=1480, t_in=S('L90') + 0.1, out=c[95] - 0.3))
    info('mk_ringlight', c[89], c[91], [], dark=0.38)
    info('gd_shoppers', c[91], c[92], [], dark=0.38)
    info('ws_stack', c[92], c[93], [], dark=0.38)
    info('mk_seal_box', c[93], c[95], [], dark=0.38)
    t = WT('L96', '唯品会')
    foot('gz_mall', c[95], t, comps=[CarryTag('同样是卖便宜货', S('L96') + 0.1)])
    info('gz_mall', t, c[96], [Headline('唯品会 · 2025 年', t + 0.1, y=250, size=56, color='white'),
                               PriceTag(WT('L96', '七十二亿'), 72, '亿元', '归属股东的净利润', x=960, y=470, scale=1.35, rolling=True)], dark=0.45)
    info('cv_wh_put', c[96], c[97], [
        Headline('不靠某一批货捡了便宜', WT('L97', '不是某'), y=220, size=48, color='white'),
        PriceTag(WT('L97', '三万多家'), '3.2', '万多家', '累计合作过的供货伙伴', prefix='', x=430, y=490, scale=1.0),
        PriceTag(WT('L97', '有了订单'), '先有订单', '', '常见的进货方式', prefix='', x=980, y=490, scale=1.0),
        PriceTag(WT('L97', '两块八'), 2.8, '', '每 ¥100 营收里的营销', x=1500, y=490, dec=1, scale=1.0, rolling=True)], dark=0.42, at=2.0)
    t = WT('L98', '一个是把')
    foot('ws_cart_bags', c[97], t, comps=[CarryTag('一个：到处找烟蒂', WT('L98', '到处找'))])
    foot('cv_interchange', t, c[98], comps=[CarryTag('一个：能反复运转的系统', WT('L98', '反复运转'))])
    info('mk_shibuya', c[98], c[99], [Headline('要提醒一句：唯品会是上市公司', S('L99') + 0.1, y=320, size=52, color='white'),
                                     TitleCard('好生意 ≠ 好股票', WT('L99', '好生意'), sub='值不值得买，还要看价格 · 本片不构成任何投资建议', t_sub=WT('L99', '值不值得'), size=120)],
         kind='title', dark=0.4, at=1.0)
    foot('cv_dress_mirror', c[99], c[100], at=5.0, comps=[PriceTag(S('L100') + 0.1, '9.9', '', '开头那条连衣裙', x=520, y=500, scale=1.2)])
    info('cv_dress_mirror', c[100], c[101], [
        GarmentRow([('¥9.9 亏本引流的库存', '也许', 'green', 0, 'yellow', S('L101') + 0.1), ('用料简单，做得便宜', '也许', 'cream', 0, 'yellow', WT('L101', '也许本来')),
                    ('换了吊牌的旧衣服', '也可能', ('grey', 0.9), 0, 'red', WT('L101', '也可能是'))], kind='dress', x=960, y=520, s=150, gap=540, val_size=54, name_size=40)], dark=0.4)
    foot('cv_rack_pink', c[101], c[102], at=4.0, comps=[Headline('它为什么便宜？', WT('L102', '它为什么'), y=800, size=88)])
    t = WT('L103', '进货的')
    foot('mk_phone_bed2', c[102], t, at=0.5)
    foot('cv_phone_dark', t, t_main, at=1.0, comps=[
        Chips([('进货的本钱', t + 0.05), ('退货的损失', WT('L103', '退货的')), ('流量的开销', WT('L103', '流量的'))], y=640, size=56),
        Headline('被省掉的，是哪一笔？', WT('L103', '被省掉'), y=800, size=84)])
    info('mk_night_traffic', t_main, t_end, [
        Headline('画面　实拍：Coverr、Mixkit（免费许可）；维基共享资源（FALINSAM HU MMOPPY、Windmemories、Walking China、', t_main + 0.2, y=230, size=26, color='white'),
        Headline('CREDITS_2', t_main + 0.2, y=272, size=26, color='white'),
        Headline('CC BY / CC BY-SA / CC0 / 公有领域，完整署名见视频简介）；中国新闻社（YouTube，CC BY）', t_main + 0.2, y=314, size=26, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=390, size=28, color='white'),
        Headline('MUSIC_CREDITS', t_main + 0.5, y=435, size=28, color='white'),
        Headline('数据　唯品会、森马服饰、朗姿股份、交个朋友、迅销年报与中期报告；朗姿股份、安正时尚公告；伯克希尔·哈撒韦 1989 年', t_main + 0.8, y=510, size=28, color='white'),
        Headline('致股东信；《直播电商监督管理办法》；《法治日报》、央视《财经调查》、红星新闻的报道', t_main + 0.8, y=555, size=28, color='white'),
        Headline('一百单的账是示例账，按假设估算；实拍里的市场、店铺和人物，与片中报道的事件无关', t_main + 1.1, y=645, size=28, color='grey'),
        Headline('本片不构成投资建议', t_main + 1.1, y=695, size=28, color='grey'),
    ], at=4.0, dark=0.55, kind='title')

    chapters = [
        dict(no='00', name='九块九的裙子', beats=[('9块9包邮', WT('L04', '九块九')), ('衣服从哪来', WT('L05', '衣服到底')), ('是好生意吗', S('L07'))]),
        dict(no='01', name='怎么剩下的', beats=[('两个来源', WT('L10', '主要有')), ('两成低于成本', WT('L15', '两成')), ('成本的一半', WT('L16', '一半左右')),
                                            ('卖掉更划算', WT('L20', '现在卖掉')), ('奥莱电商97%', WT('L22', '百分之九十七'))]),
        dict(no='02', name='两头的差价', beats=[('库存套利', WT('L26', '库存套利')), ('压货风险', WT('L29', '压货风险')), ('23天周转', WT('L33', '二十三天')),
                                            ('留下¥7.7', WT('L35', '七块七')), ('不都是剩货', WT('L37', '不一定'))]),
        dict(no='03', name='一百单的账', beats=[('收货价¥8', WT('L40', '八块钱')), ('退货超一半', WT('L43', '五十四点六')), ('还剩¥525', WT('L50', '五百二十五')),
                                            ('没算流量', WT('L51', '流量'))]),
        dict(no='04', name='流量要花钱', beats=[('¥5.25这条线', WT('L54', '五块两毛五')), ('差出¥4', WT('L56', '差四块')), ('倒贴¥90', WT('L58', '亏了')),
                                            ('毛利率下滑', WT('L61', '四十点六')), ('另一种租金', WT('L63', '另一种'))]),
        dict(no='05', name='九块九的真相', beats=[('只剩¥4.4', WT('L66', '四块四')), ('定位器追踪', WT('L71', '定位器')), ('旧毛衣¥3', WT('L73', '进价')),
                                             ('三笔都省掉', WT('L76', '差不多')), ('怎么分辨', S('L80'))]),
        dict(no='06', name='巴芒眼光', beats=[('捡烟蒂', WT('L83', '烟蒂')), ('时间的敌人', WT('L88', '时间')), ('四盏灯', S('L90')), ('72亿对照', WT('L96', '七十二亿')),
                                           ('不荐股', WT('L99', '好生意')), ('为什么便宜', WT('L102', '它为什么'))]),
    ]
    starts = [0.0, c[8], c[23], c[37], c[51], c[63], c[81], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）。Kevin MacLeod（incompetech.com，CC BY 4.0），
    # 每期换一套曲目，不与前五期重复；选曲理由见文件末尾 MUSIC 的注释。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    TR = MUSIC
    energy = [(0, 0.5), (c[7], 0.5), (c[7] + 0.4, 1.5), (c[8] - 0.3, 1.5), (c[8] + 1.0, 0.0),
              (c[23] - 0.6, 0.0), (c[23] + 0.4, 0.5), (S('L34'), -0.5), (c[37] - 0.6, 0.0), (c[37] + 0.3, 0.0), (S('L45'), -1.0), (S('L51'), 0.0),
              (c[51], 0.5), (S('L57'), -0.5), (c[63] - 0.6, 0.0), (c[63] + 0.3, 0.0), (S('L70'), 1.0), (S('L73'), 0.0),
              (c[81] - 0.5, 0.0), (c[81] + 0.3, 1.0), (S('L84') + 0.5, 0.0), (c[99], 0.5), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=E('L58') + 0.05, kind='drop', dur=0.7, depth=12.0, note='先亏了九十块'),
            dict(t=E('L95') + 0.05, kind='drop', dur=0.8, depth=12.0, note='两红两黄')]
    seg = lambda i, **k: dict(file=MB + TR[i] + '.mp3', credit=cr(TR[i]), **k)
    music = dict(segments=[
        seg(0, at=0.0, src=FIRST[0], until=c[8] + 0.5, fade_in=0.2, fade_out=1.6),
        seg(1, cue=c[8], first_beat=FIRST[1], until=c[37] + 0.8, fade_in=0.6, fade_out=2.0),
        seg(2, cue=c[37], first_beat=FIRST[2], until=c[63] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(3, cue=c[63], src=FIRST[3], first_beat=FIRST[3], until=c[81] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(4, at=c[81] - 0.4, align_end=t_end, until=t_end, fade_in=1.6, fade_out=1.2),
    ], energy=energy, hits=hits)
    for sh in shots:
        for cp in sh['comps']:
            if isinstance(cp, Headline) and cp.s == 'MUSIC_CREDITS': cp.s = ' · '.join(TR)
            if isinstance(cp, Headline) and cp.s == 'CREDITS_2': cp.s = PHOTO_CREDITS
    not_numbers = [('L14', '一块')]                       # “一块女装生意”是量词
    return dict(hold=1.8, not_numbers=not_numbers, name='直播间的白菜价衣服，从哪里来的？', chapters=chapters, shots=shots, end=t_end, overlays=overlays, music=music)


PHOTO_CREDITS = 'Shwangtianyuan、N509FZ、Onderwijsgek、Good-investing、Mark Hirschey、Santeri Viinamäki、Fahad Faisal、Greg Walters 等，'
# 选曲（全部 Kevin MacLeod，incompetech.com，CC BY 4.0；前五期没用过）：
#   00 Opportunity Walks（放克律动、有点狡黠，像在逛便宜货）→ 01–02 Backed Vibes Clean（颤音琴慢爵士，很暗很软，给讲道理的段落让位）
#   → 03–04 Covert Affair（小调走动贝斯，算账越算越紧）→ 05 Interloper（冷的电子暗流，调查段）→ 06 Shades of Spring（小调钢琴三重奏，全程平稳，自然收尾对齐署名卡；原选的钢琴独奏 On the Passing of Time 曲中有 3–6 秒近乎无声的空档，听着像断了配乐，换掉）
MUSIC = ['Opportunity Walks', 'Backed Vibes Clean', 'Covert Affair', 'Interloper', 'Shades of Spring']
FIRST = [0.0, 1.86, 0.42, 97.76, 0.0]     # 每首第一拍（librosa 实测）；Interloper 从 1:37.8 的重拍起（前面太稀）
