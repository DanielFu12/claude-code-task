"""S01E01《街边服装店，为什么这么难开？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
同一段素材在同一章里不重复出现（片段区间见每个 foot 的 at / until）。

章节与画面大纲（旁白句号 → 画面）：
00 楼下的服装店  L01–L04 实拍快切（约 3 秒一切）→ L05–07 零售额信息图 → L08–10 实拍 → L11 四盏灰灯 → L12 片名
01 一个月的账    L13–14 示例账声明 → L15 实拍 → L16–22 月账算账表 → L23–24 实拍 + 结论小牌
02 不卖也要付    L25–27 固定成本表 → L28 实拍（进货）→ L29–33 盈亏平衡滑杆 → L34 实拍
03 衣服会过季    L35 转折标题 → L36–39 实拍 → L40–45 森马年报（库存、按季节计提、周转天数）→ L46 实拍 → L47–50 一百件的账 → L51–55 打折后的月账、平衡线右移
04 少两成客      L56 实拍 → L57–61 三栏对照（少两成 / 现在 / 多两成）→ L62 经营杠杆 → L63–64 条形图
05 客人去哪      L65 实拍 → L66–70 网上零售占比滑杆 → L71–72 实拍 → L73 结论字卡
06 能动的数      L74–76 三步流程 + 固定成本对比 → L77 实拍 → L78–79 → L80–81 → L82 结论
07 巴芒眼光      L83 实拍 → L84–87 判据卡逐项亮灯 → L88–89 巴菲特 1995 年信 → L90 结论 → L91–93 实拍收尾 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (PriceTag, LedgerTable, DotMatrix, Timeline, SliderGauge, BarChart, CrossSection, QuoteCard,
                        VerdictCard, TitleCard, Headline, CarryTag)

NEVER = 1e9          # 不亮的灯 / 不出现的步骤
MONEY = '¥{:,.0f}'


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    t_main = T.end + 1.0                          # 最后一句说完留 1 秒
    t_end = t_main + 7.0                          # 再放 7 秒署名卡（素材、配乐、数据来源），然后进品牌片尾
    shots = []

    def foot(clip, t0, t1, at=0.0, until=None, comps=()):
        """实拍镜头：素材区间 [at, until]；不够长时略放慢（≥ 0.8 倍），再不够就报错"""
        L = F.length(clip) if until is None else until
        need = (t1 + 0.15) - t0; avail = L - at - 0.05
        sp = min(1.0, avail / need)
        assert sp >= 0.8, f'{clip} 不够长：需要 {need:.2f}s，只有 {avail:.2f}s（{t0:.1f}–{t1:.1f}）'
        d = dict(kind='footage', t0=t0, t1=t1, clip=clip, at=at, label=F.meta[clip]['label'], comps=list(comps))
        if sp < 0.999: d['speed'] = round(sp, 3)
        shots.append(d)

    def info(clip, t0, t1, comps, at=0.0, dark=0.5, kind='infographic'):
        shots.append(dict(kind=kind, t0=t0, t1=t1, clip=clip, at=at, dark=dark, comps=list(comps)))

    # ================================================================ 00 楼下的服装店
    c = {k: cut(f'L{k:02d}', f'L{k + 1:02d}') for k in range(1, 93)}
    foot('gd_gate', 0.0, c[1], until=3.6)
    t = WT('L02', '进一批货')
    foot('gd_redrack', c[1], t, until=2.85)
    foot('gd_rackbags', t, c[2], until=2.45)
    foot('gd_packing', c[2], c[3], until=2.6)
    foot('gd_crowd2', c[3], c[4], until=2.9)
    t7 = WT('L07', '但至少')
    info('nj_street', c[4], t7, [
        Headline('2026 年 1–10 月', WT('L05', '2026'), y=230, size=60),
        Headline('国家统计局 · 有一定规模的商家（限额以上单位）', WT('L05', '国家统计局'), y=305, size=30, color='grey'),
        Headline('服装 · 鞋帽 · 针纺织品', WT('L05', '服装'), y=400, size=48, color='white'),
        PriceTag(WT('L05', '零售额'), 12133, '亿元', prefix='', title='零售额', x=960, y=545, scale=1.15, rolling=True, hang=False),
        Headline('比上年同期 +3.8%', WT('L06', '百分之三点八'), y=715, size=64, color='green'),
        Headline('这个统计不含大多数街边小店', WT('L07', '不含'), y=820, size=40, color='white'),
    ])
    foot('gd_bags', t7, c[7], until=2.7, comps=[CarryTag('服装类零售额 +3.8%', t7 + 0.3)])
    foot('gd_quiet', c[7], c[8], until=3.5)
    info('gd_redrack', c[8], c[9], [TitleCard('答案在「每个月的账本」里', c[8] + 0.2, size=96)], kind='title', dark=0.42)
    t = WT('L10', '看看')
    foot('gd_walk', c[9], t, until=4.2)
    foot('gd_browse', t, c[10])
    info('gd_street_end', c[10], c[11], [
        VerdictCard([('护城河', 'red', '', NEVER), ('定价权', 'red', '', NEVER), ('资本回报', 'yellow', '', NEVER), ('现金流', 'yellow', '', NEVER)],
                    title='巴菲特和芒格看生意的四个判据', x=960, y=500, w=1000, t_in=WT('L11', '巴菲特')),
    ])
    info('gd_walk', c[11], c[12], [TitleCard('看懂「身边的生意」', WT('L12', '欢迎'), sub='第 1 集 · 街边服装店，为什么这么难开？', y=480, size=120)],
         kind='title', dark=0.4)

    # ================================================================ 01 一个月的账
    info('gd_racks', c[12], c[14], [
        Headline('一家街边服装店，一个月挣多少、花多少？', S('L13') + 0.2, y=250, size=52),
        Headline('没有找到公开的单店账', WT('L13', '没能找到'), y=360, size=56, color='white'),
        Headline('（研究机构、上市公司都没有公布街边独立服装店的单店数据）', WT('L13', '研究机构'), y=440, size=30, color='grey'),
        TitleCard('「示例账」· 按假设估算', WT('L14', '示例账'), sub='不是哪一家真实店铺的账', t_sub=WT('L14', '不是'), y=620, size=96),
    ], kind='title', dark=0.42)
    foot('gd_racks', c[14], c[15], comps=[CarryTag('假设：居民区楼下 · 40 平米 · 女装', WT('L15', '居民区'))])
    led = LedgerTable('示例账 · 一个月（按假设估算）', [
        ('营业额', 60000, WT('L16', '六万块')),
        ('货本（进价 = 标价一半）', -30000, WT('L17', '三万是货本')),
        ('毛利', 30000, WT('L17', '剩下三万')),
        ('房租', -12000, WT('L19', '一万二')),
        ('店员工资', -5800, WT('L20', '五千八')),
        ('水电、网费和杂费', -1500, WT('L21', '一千五')),
    ], total=('老板到手', 10700, WT('L22', '一万零七百')), x=1250, y=540, w=860, fmt=MONEY, t_in=WT('L16', '平均'),
        note='店员工资参照国家统计局 2025 年批发零售业私营单位平均工资')
    info('gd_colorracks', c[15], c[22], [
        led,
        PriceTag(WT('L16', '一百五十块'), 150, '/单', title='平均每单', x=430, y=330, scale=0.85, hang=False),
        PriceTag(WT('L16', '十三单'), 13, '单/天', prefix='', title='每天成交', x=430, y=560, scale=0.85, hang=False),
        Headline('毛利 ≠ 老板挣到的钱', WT('L18', '毛利'), x=430, y=780, size=42),
    ])
    t = WT('L23', '所以')
    foot('gd_seated', c[22], t, comps=[CarryTag('老板到手 ¥10,700', c[22] + 0.2)])
    info('gd_redrack', t, c[23], [
        Headline('¥10,700 ≈ 老板自己的工资', WT('L23', '其实就是'), y=470, size=72),
        Headline('装修费还没算进来', WT('L23', '装修'), y=600, size=48, color='white'),
    ], at=3.0, kind='title', dark=0.42)
    foot('gd_lane2', c[23], c[24], at=0.8, comps=[CarryTag('看上去过得去，但有两个危险', WT('L24', '藏着'))])

    # ================================================================ 02 不卖也要付
    t27 = WT('L27', '这笔钱')
    info('gd_colorracks', c[24], t27, [
        LedgerTable('三项开支（每月）', [
            ('房租', 12000, WT('L26', '房租')),
            ('店员工资', 5800, WT('L26', '店员工资')),
            ('水电、网费和杂费', 1500, WT('L26', '水电杂费')),
        ], total=('合计', 19300, WT('L26', '一万九千三')), x=960, y=470, w=900, fmt=MONEY, t_in=WT('L25', '这三项')),
    ], at=2.0)
    foot('gd_waiting', t27, c[27], at=0.7, comps=[CarryTag('每月 ¥19,300：卖多卖少都得付 → 固定成本', t27 + 0.2)])
    foot('gd_bundles', c[27], c[28], comps=[CarryTag('货本：卖多少进多少 → 变动成本', WT('L28', '变动成本'))])
    t31 = WT('L31', '摊到每天'); t33 = WT('L33', '十三单')
    info('gd_shoppers', c[28], c[33], [
        Headline('先用毛利，填满 ¥19,300', WT('L29', '每个月'), y=230, size=56),
        Headline('¥19,300 ÷ 50% 毛利率 = 每月至少卖 ¥38,600', WT('L30', '三万八千六'), y=330, size=40, color='white'),
        SliderGauge('每天要卖多少单（每单 ¥150）', 0, 16, [(WT('L31', '八单半') - 0.5, 0), (WT('L31', '八单半'), 8.5), (t33, 8.5), (t33 + 0.6, 13)],
                    red=(8.5, '盈亏平衡线', WT('L32', '盈亏平衡线')), x=960, y=640, w=1300, unit=' 单', ticks=8, dec=1, tick_dec=0,
                    t_in=t31, invert=True, t_val=WT('L31', '八单半') - 0.5),
    ])
    foot('gd_shoppers', c[33], c[34], comps=[CarryTag('默认：每件都按标价卖出', WT('L34', '默认'))])

    # ================================================================ 03 衣服会过季
    info('gd_colorracks', c[34], c[35], [TitleCard('第二个危险：衣服会「过季」', WT('L35', '第二个'), size=96)], kind='title', dark=0.42, at=3.0)
    foot('gd_cart', c[35], c[36])
    foot('gd_colorracks', c[36], c[37])
    t = WT('L38', '押错了')
    foot('gd_bags', c[37], t, at=2.75)
    foot('gd_bargain', t, c[38])
    foot('gz_mall', c[38], c[39], until=2.0)
    t41 = WT('L41', '最老的一档'); t41b = WT('L41', '2025年以前'); t45 = S('L45')
    info('mk_denim', c[39], c[43], [
        Headline('上市公司 · 森马服饰', WT('L40', '森马'), y=270, size=64, out=t41b - 0.35),
        Headline('2025 年年度报告', WT('L40', '年报'), y=350, size=36, color='white', out=t41b - 0.35),
        PriceTag(WT('L40', '近三十七亿'), '36.9', '亿元', title='2025 年末库存（账面余额）', x=960, y=570, scale=1.15, hang=False, out=t41b - 0.35),
        BarChart('存货跌价准备比例 · 按商品季节分档', [
            ('2025 年以前及其他', 41.0, 'red', WT('L41', '百分之四十一'), '41.0%', WT('L41', '2025年以前')),
            ('2025 年（当年的货）', 5.6, 'yellow', WT('L43', '百分之五点六'), '5.6%', WT('L43', '当年的货')),
            ('2026 年（下一年的货）', 1.2, 'green', WT('L43', '百分之一点二'), '1.2%', WT('L43', '下一年')),
        ], lo=0, hi=50, x=960, y=440, w=1500, label_w=420, t_in=t41b),
        Headline('每 ¥100 成本的旧货，估计只能换回约 ¥59', WT('L42', '少了四成'), y=740, size=46, out=S('L43') - 0.1),
        Headline('资料：森马服饰《2025 年年度报告》', WT('L40', '年报'), y=890, size=26, color='grey'),
    ])
    foot('gd_robes', c[43], c[44], comps=[CarryTag('货越旧，越不值钱：旧季货计提约 41%', S('L44'))])
    info('mk_denim', c[44], c[45], [
        Timeline('服饰存货平均周转一次要多久', ['第 1 月', '第 2 月', '第 3 月', '第 4 月', '第 5 月'], t45 + 0.05,
                 window=(0, 4, WT('L45', '五个月'), 'yellow'), x=960, y=480, cell=(220, 54)),
        Headline('约 149 天 ≈ 5 个月', WT('L45', '一百四十九天'), y=680, size=64),
        Headline('资料：森马服饰《2025 年年度报告》', c[44] + 0.1, y=890, size=26, color='grey'),
    ], at=4.0)
    foot('gd_walk', c[45], c[46], at=4.25)
    info('gd_rackbags', c[46], c[50], [
        PriceTag(WT('L47', '七十五'), 75, '', title='进价', x=390, y=230, scale=0.62, hang=False),
        PriceTag(WT('L47', '一百五'), 150, '', title='标价', x=610, y=230, scale=0.62, hang=False),
        DotMatrix((10, 10), [(100, WT('L48', '七十块'), 'red'), (80, WT('L48', '二十件打七折'), 'yellow'), (60, WT('L48', '六十件'), 'green')],
                  x=500, y=540, r=14, gap=40, order='tb', t_in=WT('L47', '一百件')),
        Headline('原价 ¥150 × 60 件', WT('L48', '六十件'), x=500, y=790, size=32, color='green'),
        Headline('七折 ¥105 × 20 件', WT('L48', '二十件打七折'), x=500, y=838, size=32, color='yellow'),
        Headline('清仓 ¥70 × 20 件（低于进价）', WT('L48', '七十块'), x=500, y=886, size=32, color='red'),
        Headline('按标价应收 ¥15,000', WT('L49', '一万五'), x=1320, y=220, size=40, color='grey'),
        LedgerTable('这 100 件', [
            ('实际收回', 12500, WT('L49', '一万两千五')),
            ('货本 100 件 × ¥75', -7500, WT('L50', '七千五')),
        ], total=('毛利', 5000, WT('L50', '毛利率')), x=1320, y=470, w=820, fmt=MONEY),
        Headline('毛利率 50% → 40%', WT('L50', '四成'), x=1320, y=760, size=60),
    ])
    t54 = S('L54')
    info('gd_racks', c[50], cut('L53', 'L54'), [
        LedgerTable('一个月 · 打折以后', [
            ('营业额', 60000, WT('L51', '六万块')),
            ('毛利（四成）', 24000, WT('L51', '两万四')),
            ('固定成本', -19300, WT('L52', '一万九千三')),
        ], total=('老板到手', 4700, WT('L52', '四千七')), x=720, y=500, w=860, fmt=MONEY, t_in=WT('L51', '假设')),
        PriceTag(WT('L51', '三万'), 10700, '', title='原来到手', x=1480, y=330, scale=0.7, hang=False),
        PriceTag(WT('L53', '店员'), 5800, '', title='店员工资', x=1480, y=560, scale=0.7, hang=False),
        Headline('老板比店员还少 ¥1,100', WT('L53', '一千一'), x=1480, y=760, size=44, color='red'),
    ], at=0.5)
    t55 = WT('L55', '十三单')
    info('gd_redrack', cut('L53', 'L54'), c[55], [
        Headline('盈亏平衡线：约 8.5 单 → 约 10.6 单 / 天', WT('L54', '十一单'), y=250, size=44),
        SliderGauge('每天要卖多少单才不亏（打折以后）', 0, 16, [(t54, 13)],
                    red=([(t54, 8.5), (WT('L54', '抬高'), 8.5), (WT('L54', '十一单'), 10.6)], '盈亏平衡线', t54), x=960, y=560, w=1300,
                    unit=' 单', ticks=8, dec=1, tick_dec=0, t_in=t54, invert=True),
        Headline('只差两单多', WT('L55', '两单多'), y=800, size=60),
    ], at=1.0)

    # ================================================================ 04 少两成客
    foot('gd_street_end', c[55], c[56], until=2.6)
    info('gd_quiet', c[56], c[61], [
        LedgerTable('客人少两成', [
            ('营业额', 48000, WT('L57', '四万八')),
            ('毛利', 19200, WT('L57', '一万九千二')),
            ('固定成本', -19300, WT('L58', '一分不少')),
        ], total=('老板到手', -100, WT('L59', '一百块')), x=390, y=470, w=600, row_h=72, fmt=MONEY),
        PriceTag(WT('L57', '从六万'), 4700, '', title='现在到手', x=960, y=470, scale=0.72, hang=False),
        LedgerTable('客人多两成', [
            ('营业额', 72000, WT('L60', '七万二')),
            ('毛利', 28800, WT('L60', '七万二') + 0.5),
            ('固定成本', -19300, WT('L60', '七万二') + 1.0),
        ], total=('老板到手', 9500, WT('L60', '九千五')), x=1530, y=470, w=600, row_h=72, fmt=MONEY),
        Headline('倒贴', WT('L61', '倒贴'), x=390, y=780, size=60, color='red'),
        Headline('营业额只动了两成', WT('L61', '只动了两成'), x=960, y=780, size=40, color='white'),
        Headline('翻一倍', WT('L61', '翻倍'), x=1530, y=780, size=60, color='green'),
    ])
    info('gd_cart', c[61], c[62], [TitleCard('经营「杠杆」', c[61] + 0.2, sub='固定成本占得越多，利润随营业额的起伏越大', t_sub=WT('L62', '固定成本'), size=120)],
         kind='title', dark=0.42)
    info('gd_crowd2', c[62], c[64], [
        Headline('毛利越薄，杠杆越长', WT('L63', '更长'), y=230, size=52),
        BarChart('客人少两成时', [
            ('营业额', -20, 'grey', WT('L63', '打折'), '−20%'),
            ('老板到手 · 按标价的账', -56, 'yellow', WT('L64', '少五成多'), '−56%'),
            ('老板到手 · 算上打折', -102, 'red', WT('L64', '直接亏了'), '−102%', WT('L64', '算上打折')),
        ], lo=-110, hi=0, x=960, y=560, w=1500, label_w=470, t_in=WT('L63', '打折'), fmt='{:g}%',
            caption='示例账：按标价 ¥10,700 → ¥4,700；算上打折 ¥4,700 → −¥100'),
    ])

    # ================================================================ 05 客人去哪
    foot('gz_mall', c[64], c[65], at=2.0)
    t67 = WT('L67', '2015年'); v67 = WT('L67', '百分之十点八'); t68 = WT('L68', '2025年'); v68 = WT('L68', '百分之二十六点一')
    info('wh_crowd', c[65], c[70], [
        Headline('国家统计局', WT('L66', '国家统计局'), y=230, size=60, out=t67 - 0.35),
        Headline('2015 年', t67, y=230, size=60, out=v68 - 0.8),     # 年份牌和数字一起换，免得“2025 年”下面挂着 2015 年的值
        Headline('2025 年', v68 - 0.5, y=230, size=60),
        SliderGauge('实物商品网上零售额 ÷ 社会消费品零售总额', 0, 30, [(v67, 10.8), (v68 - 0.5, 10.8), (v68, 26.1)], t_val=v67,
                    x=960, y=520, w=1300, unit='%', ticks=6, dec=1, tick_dec=0, t_in=WT('L66', '国家统计局'),
                    marks=[(10.8, '2015', v68 + 0.1)], caption='资料：国家统计局'),
        Headline('约十分之一 → 超过四分之一', WT('L69', '四分之一'), y=790, size=52),
        Headline('所有商品合计，不单指衣服', S('L70'), y=870, size=34, color='white'),
    ])
    foot('wh_crowd', c[70], c[71])
    t = WT('L72', '一家街边店')
    foot('nj_walk', c[71], t, at=1.0)
    foot('gd_mom', t, c[72])
    info('gd_street_end', c[72], c[73], [
        Headline('回到前面那本示例账', S('L73') + 0.2, y=300, size=40, color='white'),
        Headline('每天少卖 2–3 单', WT('L73', '两三单'), y=420, size=80),
        Headline('就可能白干一个月', WT('L73', '白干'), y=545, size=64, color='red'),
        Headline('示例账：每天约 10.4 单时，老板到手 −¥100', WT('L73', '白干') + 0.4, y=660, size=30, color='grey'),
    ], kind='title', dark=0.45, at=2.6)

    # ================================================================ 06 能动的数
    def steps(t1, t2, t3, hi=None):
        return CrossSection([('压低固定成本', '', t1), ('少压货', '', t2), ('留住熟客', '', t3)], x=960, y=300, w=1500, box_h=120,
                            title='账本上能动的三个数', caption=None, t_in=S('L74') + 0.3, hi=hi)
    a75, a78, a80 = WT('L75', '压低'), WT('L78', '少压货'), WT('L80', '留住熟客')
    info('gd_keeper', c[73], c[76], [
        steps(a75, NEVER, NEVER, hi=0),
        PriceTag(WT('L76', '一万九千三'), 19300, '', title='固定成本 · 请店员', x=600, y=610, scale=0.8, hang=False),
        Headline('→', WT('L76', '一万三千五'), x=960, y=615, size=80),
        PriceTag(WT('L76', '一万三千五'), 13500, '', title='家里人自己守店', x=1320, y=610, scale=0.8, hang=False),
    ])
    t = WT('L77', '代价')
    foot('gd_vendor', c[76], t, comps=[CarryTag('同样卖六万：到手 ¥10,500', WT('L77', '一万零五百'))])
    foot('gd_packing', t, c[77], at=2.6)
    t = WT('L79', '卖得动')
    info('gd_rackbags', c[77], t, [steps(a75 - 99, a78, NEVER, hi=1),
                                   Headline('进货少量多次', WT('L79', '少量多次'), y=560, size=60, color='white'),
                                   Headline('（示例账里，最后 20 件要按 ¥70 清仓）', WT('L79', '少量多次') + 0.6, y=650, size=34, color='grey')])
    foot('gd_boxes', t, c[79], comps=[CarryTag('卖得动再补，清仓的货就少', t + 0.3)])
    info('gd_browse', c[79], c[80], [steps(a75 - 99, a78 - 99, a80, hi=2)])
    t = WT('L81', '经营杠杆')
    foot('gd_oldlady', c[80], t)
    foot('gd_rackbags', t, c[81], at=2.5, comps=[CarryTag('示例账：客人少两成，到手 ¥4,700 → −¥100', t + 0.2)])
    info('gd_colorracks', c[81], c[82], [steps(a75 - 99, a78 - 99, a80 - 99),
                                         Headline('客人少的月份，也别让账本出现赤字', WT('L82', '客人少'), y=600, size=56)])

    # ================================================================ 07 巴芒眼光
    foot('gd_lane', c[82], c[83])
    def verdict(t_in):
        return VerdictCard([('护城河', 'red', '门槛低，隔壁很快能再开一家', WT('L84', '红灯')),
                            ('定价权', 'red', '手机一搜就能比价', WT('L85', '红灯')),
                            ('资本回报', 'yellow', '示例账：100 件里 20 件要低于进价清仓', WT('L86', '黄灯')),
                            ('现金流', 'yellow', '森马服饰：存货平均 149 天才周转一次', WT('L87', '黄灯'))],
                           title='巴芒判据 · 街边服装店', x=960, y=500, w=1240, t_in=t_in)
    t84, t85 = WT('L84', '这条街'), WT('L85', '顾客')          # 灯亮后停约 2.5 秒，再切实拍讲理由
    info('gd_colorracks', c[83], t84, [verdict(S('L84') - 0.2)], at=3.0)
    foot('gd_row', t84, c[84], comps=[CarryTag('护城河 · 红灯：门槛低，隔壁很快能再开一家', t84 + 0.2)])
    info('gd_colorracks', c[84], t85, [verdict(c[84])], at=0.5)
    foot('mk_receive_parcel', t85, c[85], comps=[CarryTag('定价权 · 红灯：手机一搜就能比价', t85 + 0.2)])
    info('gd_colorracks', c[85], c[87], [verdict(c[85])], at=1.5)
    info('gd_racks', c[87], c[89], [
        QuoteCard('Retailing is a tough business. … a retailer must stay smart, day after day. Your competitor is always copying and then '
                  'topping whatever you do. … In retailing, to coast is to fail.',
                  '零售是一门艰难的生意。……零售商必须日复一日地保持精明。你做什么，对手总会照抄，然后做得更好。……在零售业，松懈就是失败。',
                  '沃伦·巴菲特', '伯克希尔 1995 年度致股东信', c[87] + 0.3, t_zh=S('L89'), x=960, y=500, w=1500),
    ], dark=0.38)
    info('gd_colorracks', c[89], c[90], [
        VerdictCard([('护城河', 'red', '门槛低，隔壁很快能再开一家', 0),
                     ('定价权', 'red', '手机一搜就能比价', 0),
                     ('资本回报', 'yellow', '示例账：100 件里 20 件要低于进价清仓', 0),
                     ('现金流', 'yellow', '森马服饰：存货平均 149 天才周转一次', 0)],
                    title='巴芒判据 · 街边服装店', x=960, y=440, w=1240, t_in=c[89] - 0.2),
        Headline('算不上一门好生意', WT('L90', '算不上'), y=820, size=64, color='red'),
    ], at=3.0)
    t = WT('L91', '货还会过季')
    foot('gd_cardboard', c[90], t, until=2.9)
    foot('gd_wall', t, c[91])
    overlays = [CarryTag('门槛低 · 固定成本高 · 货会过季', WT('L91', '门槛低'), out=c[91] - 0.3)]   # 跨两个镜头留着
    foot('gd_vendor', c[91], c[92])
    t = WT('L93', '看到的')
    foot('gd_street_end', c[92], t, at=2.7)
    foot('gd_arch_end', t, t_main)
    info('gd_arch_end', t_main, t_end, [
        Headline('画面　实拍：Walking China（YouTube 频道，经维基共享资源转存，CC BY 3.0）；Mixkit（免费许可）', t_main + 0.2, y=330, size=30, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com）：Lobby Time · Rising Tide · Wallpaper · Dreamer，CC BY 4.0', t_main + 0.5, y=420, size=30, color='white'),
        Headline('数据　国家统计局；浙江森马服饰股份有限公司《2025 年年度报告》；伯克希尔·哈撒韦 1995 年度致股东信', t_main + 0.8, y=510, size=30, color='white'),
        Headline('本片账目为示例账，按假设估算，不是任何一家真实店铺的账；内容不构成投资建议', t_main + 1.1, y=640, size=30, color='grey'),
    ], at=4.0, dark=0.35, kind='title')

    chapters = [
        dict(no='00', name='楼下的服装店', beats=[('零售额+3.8%', WT('L06', '百分之三点八')), ('难在账本里', WT('L09', '账本')),
                                               ('最后打个分', WT('L11', '判断'))]),
        dict(no='01', name='一个月的账', beats=[('示例账', WT('L14', '示例账')), ('月营业额六万', WT('L16', '六万块')),
                                             ('到手10,700', WT('L22', '一万零七百')), ('两个危险', WT('L24', '两个危险'))]),
        dict(no='02', name='不卖也要付', beats=[('固定成本', WT('L27', '固定成本')), ('保本38,600', WT('L30', '三万八千六')),
                                             ('盈亏平衡线', WT('L32', '盈亏平衡线')), ('假设太乐观', WT('L34', '太乐观'))]),
        dict(no='03', name='衣服会过季', beats=[('押错就打折', WT('L38', '打折')), ('旧货计提 41%', WT('L41', '百分之四十一')),
                                             ('周转 149 天', WT('L45', '一百四十九天')), ('毛利掉到四成', WT('L50', '四成')),
                                             ('到手 4,700', WT('L52', '四千七'))]),
        dict(no='04', name='少两成客', beats=[('倒贴一百', WT('L59', '倒贴')), ('多两成翻倍', WT('L60', '翻了一倍')),
                                            ('经营杠杆', WT('L62', '经营杠杆'))]),
        dict(no='05', name='客人去哪', beats=[('网购 26.1%', v68), ('不单指衣服', S('L70')), ('少两三单', WT('L73', '两三单'))]),
        dict(no='06', name='能动的数', beats=[('压固定成本', a75), ('少压货', a78), ('留住熟客', a80)]),
        dict(no='07', name='巴芒眼光', beats=[('护城河', WT('L84', '护城河')), ('定价权', WT('L85', '定价权')), ('资本回报', WT('L86', '资本回报')),
                                            ('现金流', WT('L87', '现金流')), ('巴菲特来信', WT('L88', '1995')), ('结论', WT('L90', '算不上'))]),
    ]
    starts = [0.0, c[12], c[24], c[34], c[55], c[64], c[73], c[82], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上；能量曲线图见 docs/配乐能量曲线.png）
    #   A 00–01 Lobby Time（轻快，开场钩子）→ B 02–04 Rising Tide（逐渐收紧，算账压力）
    #   → C 05–06 Wallpaper（平稳，讲外部变化与对策）→ D 07 Dreamer（收束，自然结尾对齐正片结尾）
    #   每首的第一拍（librosa 实测）落在换章的那一刀上；L59“倒贴一百块”说完，配乐抽空 1 秒（同一帧算账表总计变红）。
    E59 = E('L59')
    energy = [(0, 2.0), (13.4, 2.0), (14.4, 0.0), (49.6, 0.0), (50.3, 2.5), (52.4, 2.5), (54.0, 0.0),
              (71.0, 0.0), (72.5, -1.5), (102.5, -1.5), (104.0, 0.0),
              (175.0, 0.0), (176.5, -1.0), (230.0, -1.0), (231.5, 0.0),
              (257.0, 0.0), (E59, 1.5), (E59 + 1.8, 0.0),
              (339.0, 0.0), (340.5, -1.0), (375.5, -1.0), (377.0, 0.0),
              (409.0, 0.0), (410.5, -1.5), (423.5, -1.5), (425.0, 0.0),
              (c[92], 0.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    music = dict(segments=[
        dict(file='assets/music/Lobby Time.mp3', cue=1.32, first_beat=1.32, until=c[24], fade_in=0.3, fade_out=2.0,
             credit='"Lobby Time" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'),
        dict(file='assets/music/Rising Tide.mp3', cue=c[24], first_beat=0.63, until=c[64], fade_in=0.5, fade_out=2.0,
             credit='"Rising Tide" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'),
        dict(file='assets/music/Wallpaper.mp3', cue=c[64], first_beat=1.35, until=c[82], fade_in=0.6, fade_out=2.0,
             credit='"Wallpaper" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'),
        dict(file='assets/music/Dreamer.mp3', at=c[82] - 0.6, align_end=t_end, src_end=195.0, until=t_end, fade_in=2.0, fade_out=1.2,   # 最后一个和弦在署名卡末尾收住，余音交给片尾 sting
             credit='"Dreamer" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'),
    ], energy=energy, hits=[dict(t=E59 + 0.05, kind='drop', dur=1.0, depth=14.0, note='倒贴一百块')])
    not_numbers = [('L85', '一块')]        # “很难多收一块钱”是说法，不是数据
    return dict(not_numbers=not_numbers, name='街边服装店，为什么这么难开？', chapters=chapters, shots=shots, end=t_end, overlays=overlays, music=music)
