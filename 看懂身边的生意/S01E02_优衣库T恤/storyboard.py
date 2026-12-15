"""S01E02《一件优衣库T恤，你的钱被谁赚走了？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
孟加拉国制衣厂的照片只作“服装工厂”的一般画面，来源小字写明“孟加拉国制衣厂”，旁白不说它是优衣库的合作工厂。

章节与画面大纲（旁白句号 → 画面）：
00 一百块T恤    L01 实拍快切 → L02–03 ¥100 价格牌 → L04 第一集档口 → L05–07 迅销体量（营业额、对比森马、连续五年）
               → L08–09 各地门店 → L10 实拍 → L11 四盏灰灯 → L12 片名
01 拆开一百块   L13 实拍 → L14 业绩报告 → L15 品牌占比条 → L16–26 拆账条逐段填满（中间插 L19、L23 实拍）→ L27 实拍
               → L28–29 毛利率 → L30–31 毛利率对比 → L32–33 实拍
02 自己做品牌   L34–36 时间轴（两年走到头）→ L37 实拍三连（设计 · 工厂 · 门店）→ L38 SPA 链条 → L39–40 两条链条对比 → L41 原话卡 → L42 实拍
03 一百万件     L43 标题 → L44–46 一百件 vs 一百万件（一万个点）→ L47 原话卡 → L48 东丽 → L49 标题 → L50 摊薄示意 → L51 广告费 3.2%
               → L52 规模经济 → L53 实拍 → L54 结论
04 提前一年     L55 实拍 → L56 提前一年时间轴 → L57 五地工厂 → L58 五个生产事务所 → L59 「匠」 → L60 四十个点 → L61 实拍 → L62 目标
05 库存的账     L63 第一集打折 → L64–68 存货与周转天数 → L68 实拍 → L69 打折实拍 → L70 GU → L71 法国品牌 98→77 → L72 实拍
06 巴芒眼光     L73 实拍 → L74–76 巴菲特原话三张卡 → L77–82 判据卡逐项亮灯（中间插数字幕）→ L83 原话卡 → L84 问号 → L85 不荐股
               → L86 拆账条四段合成 → L87 实拍拉远 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (StackBar, PriceTag, DotMatrix, Timeline, BarChart, CrossSection, QuoteCard, VerdictCard, TitleCard,
                        Headline, CarryTag)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 2007 年度致股东信')
FR_AR = '《综合报告 2025》'


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    c = {k: cut(f'L{k:02d}', f'L{k + 1:02d}') for k in range(1, 87)}
    t_main = T.end + 1.0                          # 最后一句说完留 1 秒
    t_end = t_main + 7.0                          # 署名卡 7 秒，然后进品牌片尾
    shots, overlays = [], []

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

    # ================================================================ 00 一百块T恤
    t = WT('L01', '拿起')
    foot('st_popcorn', 0.0, t)
    t2 = WT('L02', '假设')
    foot('st_teestack', t, t2)
    info('st_teewall', t2, c[3], [
        PriceTag(WT('L02', '一百块'), 100, '', title='假设标价', x=900, y=500, scale=1.5),
        Headline('？', WT('L03', '流向'), x=1240, y=500, size=180),
    ])
    t1, t2 = WT('L04', '老板忙'), WT('L04', '每天少卖')
    foot('e1_row', c[3], t1)
    foot('e1_rackbags', t1, t2, comps=[CarryTag('上一期 · 示例账：老板到手 ≈ 自己的工资', WT('L04', '到手'))])
    foot('e1_racks', t2, c[4], comps=[CarryTag('每天少卖 2–3 单，就可能白干一个月', WT('L04', '白干'))])
    t = WT('L05', '在截至')
    foot('mk_tokyo_night', c[4], t)
    info('mk_tokyo_hall', t, c[5], [
        Headline('迅销集团 · 2026 财年', t, y=250, size=56),
        Headline('2025 年 9 月 1 日 – 2026 年 8 月 31 日', t + 0.3, y=322, size=30, color='grey'),
        PriceTag(WT('L05', '营业额'), 39634, '亿日元', prefix='', title='营业额', x=960, y=510, scale=1.15, rolling=True, hang=False),
        Headline('比上一年 +16.6%', WT('L05', '百分之十六点六'), y=700, size=64, color='green'),
    ])
    info('mk_shibuya', c[5], c[6], [
        Headline('39,634 亿日元 ÷ 22.5 ≈ 1,761 亿元人民币', WT('L06', '一千七百多亿'), y=230, size=44, color='white'),
        BarChart('一年营业额（折合人民币）', [
            ('迅销 · 2026 财年', 1761, 'yellow', WT('L06', '一千七百多亿'), '约 1,761 亿元'),
            ('森马服饰 · 2025 年', 150.9, 'grey', WT('L06', '森马'), '150.9 亿元'),
        ], lo=0, hi=2000, x=960, y=520, w=1560, label_w=420, t_in=S('L06') + 0.2,
            caption='汇率按 1 元 ≈ 22.5 日元粗算（迅销 2027 财年预算假设）；森马为 2025 年营业总收入'),
        Headline('十倍以上', WT('L06', '十倍以上'), y=780, size=80),
    ], at=2.0)
    info('mk_tokyo_night', c[6], c[7], [
        Timeline('迅销：业绩连续创新高', ['2022 财年', '2023 财年', '2024 财年', '2025 财年', '2026 财年'], S('L07'),
                 window=(0, 4, WT('L07', '连续第五年'), 'green'), x=960, y=500, cell=(230, 54)),
        Headline('连续第 5 年', WT('L07', '连续第五年') + 0.3, y=700, size=72),
    ], at=4.0)
    t1, t2, t3 = WT('L08', '一边是迅销'), WT('L08', '差别'), WT('L08', '不过')
    foot('e1_shoppers', c[7], t1)
    foot('st_copenhagen', t1, t2)
    foot('st_london', t2, t3)
    overlays.append(CarryTag('迅销全球门店：3,500 多家（2025 年 8 月）', WT('L08', '三千五百多家'), out=t3 - 0.3))
    foot('st_sz_jeans', t3, c[8], comps=[CarryTag('店多 · 货多', WT('L08', '货多'))])
    t = WT('L09', '优衣库就有')
    foot('st_bj_sanlitun', c[8], t)
    foot('st_zz_mixc', t, c[9], comps=[CarryTag('中国大陆、香港、台湾：1,008 家（2025 年 8 月）', WT('L09', '一千多家'))])
    t = WT('L10', '再看看')
    foot('st_ribbed_close', c[9], t, comps=[CarryTag('这 ¥100：谁拿走了多少？', WT('L10', '拆开'))])
    foot('st_tops', t, c[10])
    info('st_hk_interior', c[10], c[11], [
        VerdictCard([('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)],
                    title='巴菲特和芒格看生意的四个判据', x=960, y=500, w=1000, t_in=WT('L11', '巴菲特')),
    ])
    info('st_popcorn', c[11], c[12], [TitleCard('看懂「身边的生意」', WT('L12', '欢迎'), sub='第 2 集 · 一件优衣库T恤，你的钱被谁赚走了？',
                                                y=480, size=120)], kind='title', dark=0.4, at=3.0)

    # ================================================================ 01 拆开一百块
    foot('st_teewall', c[12], c[13], comps=[CarryTag('一件 T 恤的成本：不公布', WT('L13', '不公布'))])
    info('mk_designer_desk', c[13], c[14], [
        Headline('迅销集团 · 2026 财年年度业绩报告', WT('L14', '迅销集团'), y=430, size=56),
        Headline('Annual Results Announcement for the Year Ended 31 August 2026', WT('L14', '年度业绩报告'), y=520, size=32, color='white'),
        Headline('2026 年 10 月 8 日发布', WT('L14', '年度业绩报告') + 0.3, y=585, size=30, color='grey'),
    ], at=7.0)
    info('st_hk_interior', c[14], c[15], [
        StackBar('迅销集团营业额：各品牌各占多少', [
            ('优衣库', 88.2, 'green', WT('L15', '优衣库占')),
            ('GU', 8.5, ('white', 0.85), WT('L15', 'GU')),
            ('其他品牌', 3.2, ('white', 0.5), WT('L15', '等品牌')),
        ], fmt='{:.1f}%', x=960, y=500, t_in=S('L15'), note='2026 财年；优衣库含日本和海外'),
        Headline('优衣库 ≈ 88%', WT('L15', '八成八'), y=760, size=64),
    ], at=2.0)

    # 拆账条：所有镜头共用同一组时刻，切回来时已经说过的段直接是满的
    tax, cost, staff = WT('L18', '十一块五'), WT('L21', '将近四十块'), WT('L22', '十二块')
    store, logi, ads = WT('L23', '八块半'), WT('L24', '物流'), WT('L24', '广告')
    other, prof = WT('L25', '外包'), WT('L26', '十六块')

    def bar(t_in, y=470):
        return StackBar('一件 T 恤 ¥100（假设标价）· 按迅销 2026 财年整体比例拆开', [
            ('增值税', 11.5, 'grey', tax), ('货本', 39.6, 'green', cost), ('员工', 12.3, ('white', 0.92), staff),
            ('店面和设施', 8.5, ('white', 0.78), store), ('物流', 3.8, ('white', 0.64), logi), ('广告', 2.9, ('white', 0.54), ads),
            ('外包和其他', 5.4, ('white', 0.46), other), ('经营利润', 16.0, 'yellow', prof),
        ], spans=[(1, 7, '营业额 ¥88.5', WT('L20', '八十八块五'))], x=960, y=y, t_in=t_in,
            note='比例 = 迅销 2026 财年各项费用 ÷ 营业额；是平均数，不是单件成本')

    info('st_teestack', c[15], c[16], [
        bar(S('L16') + 0.3),
        Headline('整条 = ¥100', S('L16') + 0.9, y=470, size=44, color='white'),
        Headline('所有品牌 · 所有国家 · 所有商品的平均数', WT('L16', '所有品牌'), y=780, size=40, color='white'),
        Headline('不是这件 T 恤的真实成本', WT('L16', '不是'), y=850, size=44, color='red'),
    ], at=1.0)
    info('st_teestack', c[16], c[18], [
        bar(c[16]),
        Headline('整条 = ¥100', c[16], y=470, size=44, color='white', out=tax - 0.3),
        Headline('第一笔：交给国家', S('L17') + 0.1, y=800, size=56, out=WT('L18', '百分之十三') - 0.35),
        Headline('增值税税率 13%', WT('L18', '百分之十三'), y=780, size=52, color='white'),
        Headline('含税 ¥100 − ¥100 ÷ 1.13 ≈ ¥11.5', tax + 0.2, y=855, size=36, color='grey'),
    ], at=4.0)
    t = WT('L19', '最终')
    foot('mk_trucks', c[18], t, comps=[CarryTag('增值税：从工厂到门店，一路分段缴纳', WT('L19', '分段'))])
    foot('st_selfcheckout', t, c[19], comps=[CarryTag('最终算在顾客付的价钱里', WT('L19', '顾客'))])
    info('st_sz_shorts', c[19], c[22], [
        bar(c[19]),
        Headline('货本：把衣服做出来、买进来的成本', WT('L21', '也就是'), y=820, size=40, color='white', out=S('L22') - 0.1),
    ])
    t = WT('L23', '房租')
    foot('st_hk_interior', c[22], t, comps=[CarryTag('店面和设施 ≈ ¥8.5', WT('L23', '八块半'))])
    foot('mk_warehouse', t, c[23], comps=[CarryTag('房租 + 门店、仓库、系统每年摊下来的折旧', WT('L23', '加上'))])
    info('st_ribbed_stack', c[23], c[26], [
        bar(c[23]),
        Headline('经营利润 ≈ ¥16', WT('L26', '经营利润'), y=820, size=64),
    ])
    foot('mk_tokyo_hall', c[26], c[27], at=0.5, comps=[CarryTag('2026 财年派息率 48.1%：近一半净利润分给股东', WT('L27', '将近一半'))])
    info('st_sz_jeans', c[27], c[29], [
        StackBar('营业额 ¥88.5 里', [('货本', 39.6, 'green', WT('L29', '货本')), ('毛利', 48.9, 'yellow', WT('L29', '剩下的部分'))],
                 total=88.5, x=960, y=470, t_in=S('L28') + 0.3, note='迅销 2026 财年：毛利 ÷ 营业额 = 55.2%'),
        Headline('毛利率 55%', WT('L29', '百分之五十五'), y=780, size=80),
    ])
    info('st_sz_shorts', c[29], c[31], [
        BarChart('毛利率对比', [
            ('迅销 · 2026 财年', 55.2, 'yellow', S('L30'), '55%'),
            ('街边店 · 按标价', 50, ('white'), WT('L30', '按标价'), '50%'),
            ('街边店 · 算上打折', 40, 'red', WT('L30', '算上打折'), '40%'),
        ], lo=0, hi=60, x=960, y=470, w=1500, label_w=430, t_in=S('L30'), caption='街边店为上一期的示例账（按假设估算）'),
        Headline('卖得便宜，毛利率却更高', WT('L31', '却'), y=800, size=64),
    ], at=3.0)
    foot('st_tops', c[31], c[32], comps=[CarryTag('毛利率：迅销 55% ＞ 街边店 40%–50%', S('L32') + 0.2)])
    t = WT('L33', '怎么卖出去')
    foot('mk_sew_needle', c[32], t)
    foot('st_shirts', t, c[33])

    # ================================================================ 02 自己做品牌
    info('mk_japan_flag', c[33], c[36], [
        Headline('1984 年 · 日本广岛 · 第一家优衣库', WT('L34', '一九八四'), y=280, size=56),
        Timeline('起初：从厂家大批量采购，再低价卖出', ['1984', '1985', '1986', '1987'], WT('L35', '起初'),
                 window=(0, 1, WT('L35', '大批量'), 'yellow'), deadline=(1, WT('L36', '走到了头'), '两年就走到了头'),
                 x=960, y=560, cell=(280, 54)),
    ])
    t1, t2 = WT('L37', '交给'), WT('L37', '再放进')
    overlays.append(CarryTag('1987 年：换一种做法', WT('L37', '一九八七'), out=c[37] - 0.3))
    foot('mk_sketch', c[36], t1)
    foot('fa_line', t1, t2)
    foot('st_sz_mannequin', t2, c[37])
    info('fa_line', c[37], c[38], [
        CrossSection([('设计', '自己设计', WT('L38', '设计')), ('生产', '合作工厂', WT('L38', '生产')), ('零售', '自己的店', WT('L38', '零售'))],
                     x=960, y=400, w=1300, box_h=120, caption=None),
        Headline('自有品牌服装专业零售', WT('L38', '业内叫作'), y=660, size=64),
        Headline('英文简称 SPA · 1987 年起', WT('L38', '业内叫作') + 0.6, y=745, size=32, color='grey'),
    ])
    t = WT('L39', '衣服从工厂')
    foot('e1_bundles', c[38], t)
    s40 = S('L40')
    info('e1_row', t, c[40], [
        CrossSection([('工厂', '', t), ('批发商', '加一次价', WT('L39', '批发商')), ('街边店', '再加一次价', WT('L39', '每过一道手')),
                      ('顾客', '', WT('L39', '加一次'))], x=960, y=320, w=1500, box_h=100, title='街边小店：常见的拿货路径', caption='示意'),
        CrossSection([('工厂', '', s40 + 0.2), ('优衣库', '自己设计 · 自己的店', WT('L40', '直接找工厂')), ('顾客', '', WT('L40', '在自己的店里卖'))],
                     x=960, y=660, w=1120, box_h=100, title='优衣库：中间没有批发商', caption=None, t_in=s40 + 0.2),
        Headline('省掉这部分加价', WT('L40', '省掉'), y=870, size=48, color='green'),
    ], dark=0.42)
    info('st_hk_interior', c[40], c[41], [
        QuoteCard('We maintained quality, kept prices low, and generated value by controlling everything ourselves.',
                  '靠从头到尾自己掌控，我们保住了质量、压低了价格，也创造了价值。', '迅销', FR_AR, S('L41') + 0.1,
                  t_zh=WT('L41', '靠从头到尾'), x=960, y=500, w=1500),
    ], at=3.0, dark=0.4)
    t = WT('L42', '一次做')
    foot('mk_fabric_white', c[41], t)
    foot('st_sz_women', t, c[42])

    # ================================================================ 03 一百万件
    t44 = WT('L44', '一个批次') - 0.2                # 标题卡留到“一个批次”，免得下一幕空等四秒
    info('st_sz_shorts', c[42], t44, [TitleCard('关键：一次做「多少件」', S('L43') + 0.1, size=104)], kind='title', dark=0.42, at=1.0)
    t46 = WT('L46', '拿着')
    info('fa_line', t44, t46, [
        PriceTag(WT('L45', '一百件'), 100, '件', prefix='', title='街边店示例账 · 一次进货', x=420, y=300, scale=0.78, hang=False),
        DotMatrix((1, 1), [(1, WT('L45', '一百件'), 'red')], x=420, y=520, r=7, t_in=WT('L45', '一百件')),
        Headline('1 个点', WT('L45', '一百件') + 0.4, x=420, y=580, size=32, color='white'),
        Headline('每个点 = 100 件', WT('L46', '一百件'), x=420, y=680, size=34, color='grey'),
        Headline('差 1 万倍', WT('L46', '一万倍'), x=420, y=800, size=72),
        PriceTag(WT('L44', '一百万件'), 1000000, '件', prefix='', title='优衣库 · 很多商品一个批次大约', x=1240, y=230, scale=0.78,
                 rolling=True, hang=False),
        DotMatrix((100, 100), [(10000, WT('L46', '一百万件'), 'green')], x=1240, y=625, r=2.3, gap=5.6, order='tb',
                  t_in=WT('L44', '一百万件') + 0.3, dim=0.3),
    ], dark=0.42)
    foot('fa_fabric_roll', t46, c[46], comps=[CarryTag('一个批次约 100 万件：街边店的 1 万倍', t46 + 0.2)])
    t = WT('L47', '年报的原话')
    foot('mk_fabric_blue', c[46], t, comps=[CarryTag('直接和全球材料厂商谈采购', WT('L47', '直接'))])
    info('mk_fabric_blue', t, c[47], [
        QuoteCard('Utilizing our economies of scale enables us to achieve more favorable terms than any other manufacturer.',
                  '借助规模经济，我们能拿到比其他任何制造商都更优惠的条件。', '迅销', FR_AR + ' · 公司自述', t + 0.1,
                  t_zh=WT('L47', '借助'), x=960, y=500, w=1500),
    ], at=4.0, dark=0.4)
    t = WT('L48', '冬天')
    info('mk_fabric_white', c[47], t, [
        Headline('2006 年起', WT('L48', '二〇〇六'), y=380, size=64),
        Headline('日本合成纤维巨头', WT('L48', '合成纤维'), y=470, size=36, color='grey'),
        Headline('与东丽（Toray）战略合作', WT('L48', '东丽'), y=550, size=60, color='white'),
    ], at=3.0)
    foot('st_airism_tag', t, c[48], comps=[CarryTag('保暖内衣 HEATTECH · 凉感衣 AIRism：面料合作开发', t + 0.2)])
    info('mk_photoshoot', c[48], c[49], [TitleCard('规模的第二个好处：摊薄「固定成本」', S('L49') + 0.1, size=90)], kind='title', dark=0.42)
    t1, t2 = WT('L50', '打样'), WT('L50', '做得越多')
    foot('mk_tablet_draw', c[49], t1)
    foot('mk_photoshoot', t1, t2, at=3.0)
    info('mk_photoshoot', t2, c[50], [
        BarChart('示意：一笔 ¥10 万的固定投入，摊到每一件', [
            ('做 100 件', 1000, 'red', t2 + 0.1, '每件 ¥1,000'),
            ('做 1 万件', 10, 'yellow', WT('L50', '每一件'), '每件 ¥10'),
            ('做 100 万件', 0.1, 'green', WT('L50', '越少'), '每件 ¥0.1'),
        ], lo=0, hi=1000, x=960, y=500, w=1500, label_w=330, t_in=t2, caption='示意：演示值，只说明“摊薄”'),
    ], at=6.0)
    info('mk_shibuya', c[50], c[51], [
        Headline('就是拆账里那 ¥2.9 广告费', S('L51') + 0.3, y=250, size=44, color='white'),
        PriceTag(WT('L51', '一千二百多亿'), 1276, '亿日元', prefix='', title='迅销 2026 财年 · 广告宣传费', x=960, y=470, rolling=True, hang=False),
        Headline('只占营业额 3.2%', WT('L51', '百分之三点二'), y=690, size=72),
    ])
    info('mk_tokyo_hall', c[51], c[52], [TitleCard('「规模经济」', WT('L52', '规模经济'), sub='同样的投入，摊在更多的件数上，每一件更便宜',
                                                 t_sub=WT('L52', '同样的投入'), size=130)], kind='title', dark=0.42, at=1.0)
    t = WT('L53', '年报说')
    foot('st_socks', c[52], t, comps=[CarryTag('季末：卖得好的挑出来接着卖', WT('L53', '接着卖'))])
    foot('st_tops', t, c[53], comps=[CarryTag('每一季：按顾客反馈改进功能、手感、版型', WT('L53', '改进'))])
    info('st_socks', c[53], c[54], [
        Headline('同一款 · 年年改进 · 接着卖', S('L54') + 0.2, y=430, size=64, color='white'),
        Headline('设计和打样的钱，摊得更薄', WT('L54', '设计和打样'), y=560, size=64),
    ], at=1.0)

    # ================================================================ 04 提前一年
    foot('mk_sew_needle2', c[54], c[55])
    t56 = WT('L56', '新品上市前一年')
    info('mk_meeting', c[55], c[56], [
        Timeline('从构思到上架', ['上市前 12 个月', '9 个月', '6 个月', '3 个月', '上架'], t56, window=(0, 4, t56 + 0.8, 'yellow'),
                 x=960, y=330, cell=(260, 50)),
        Headline('研发', WT('L56', '研发'), x=420, y=560, size=52, color='white'),
        Headline('商品企划', WT('L56', '商品企划'), x=760, y=560, size=52, color='white'),
        Headline('营销', WT('L56', '营销'), x=1100, y=560, size=52, color='white'),
        Headline('面料开发', WT('L56', '面料开发'), x=1440, y=560, size=52, color='white'),
        Headline('一起开会：定下这一季的设计、面料和商品组合', WT('L56', '定下'), y=700, size=44),
    ])
    t = WT('L57', '主要分布')
    foot('fa_ctg_exterior', c[56], t, comps=[CarryTag('大部分商品：交给合作工厂生产', WT('L57', '合作工厂'))])
    t2 = WT('L58', '那里的员工')
    X5 = (260, 610, 960, 1310, 1660)
    info('fa_dhaka_exterior', t, t2, [            # 上排：工厂所在国；下排：对应国家的生产事务所（同一列一一对应）
        Headline('合作工厂主要分布在', t, y=300, size=40, color='white'),
        *[Headline(n, WT('L57', w, k), x=x, y=400, size=56) for (n, w, k), x in zip(
            [('中国大陆', '中国大陆', 0), ('越南', '越南', 0), ('孟加拉国', '孟加拉国', 0), ('印度尼西亚', '印度尼西亚', 0), ('印度', '印度', 1)], X5)],
        Headline('优衣库在当地设的 5 个生产事务所', S('L58') + 0.2, y=580, size=40, color='white'),
        *[Headline(n, WT('L58', n), x=x, y=680, size=56, color='green') for n, x in zip(['上海', '胡志明市', '达卡', '雅加达', '班加罗尔'], X5)],
        Headline('示意 · 不画国界地图', t, y=880, size=24, color='grey'),
    ])
    t = t2
    foot('fa_cutting', t, c[58], comps=[CarryTag('每周去工厂，就地解决质量和进度问题', WT('L58', '每周'))])
    info('fa_fabric_roll', c[58], c[59], [
        TitleCard('「匠」', WT('L59', '匠'), sub='精通日本纺织工艺的老师傅 · 到合作工厂现场指导染色等工序', t_sub=WT('L59', '精通'), size=150),
    ], kind='title', dark=0.42)
    info('fa_line', c[59], c[60], [
        Headline('优衣库前 40 大供应商 · 合作了多久', S('L60') + 0.2, y=250, size=44, color='white'),
        DotMatrix((4, 10), [(36, WT('L60', '十年以上'), 'green')], x=960, y=470, r=24, gap=70, order='tb', t_in=S('L60') + 0.2, dim=0.35),
        Headline('合作 10 年以上：九成', WT('L60', '九成'), y=700, size=64),
        Headline('截至 2025 年 8 月 · 迅销' + FR_AR, WT('L60', '九成') + 0.4, y=785, size=30, color='grey'),
    ], at=2.0)
    t = WT('L61', '商品企划')
    foot('mk_schedule', c[60], t, comps=[CarryTag('库存团队：每天盯每家店的销量和库存', WT('L61', '每天'))])
    foot('mk_courier_stack', t, c[61], comps=[CarryTag('卖得快就追加，卖得慢就减产', WT('L61', '追加'))])
    info('mk_unload', c[61], c[62], [
        Headline('年报给商品企划定的目标', S('L62') + 0.2, y=330, size=44, color='white'),
        Headline('多余的库存和断货：都降到最少', WT('L62', '多余的库存'), y=460, size=64),
        Headline('下单的每一件，都卖出去', WT('L62', '让下单'), y=590, size=64, color='green'),
    ], at=2.0)

    # ================================================================ 05 库存的账
    t = WT('L63', '最怕压货')
    foot('e1_shoppers', c[62], t)
    foot('e1_bargain', t, c[63], comps=[CarryTag('上一期示例账：100 件里 20 件要低于进价清仓', t + 0.3)])
    t68 = WT('L68', '货转得快')
    info('mk_courier_stack', c[63], c[64], [
        Headline('压货的风险：优衣库同样躲不开', S('L64') + 0.2, y=280, size=52, color='white'),
        PriceTag(WT('L64', '六千一百多亿'), 6172, '亿日元', prefix='', title='迅销 · 2026 年 8 月底存货', x=960, y=520, rolling=True, hang=False,
                 scale=1.2),
    ], at=3.0)
    # 插一个货在流动的实拍：“多久能卖掉”
    foot('mk_parcel_clerk', c[64], c[65], comps=[CarryTag('存货 6,172 亿日元：多久能卖掉？', WT('L65', '多久'))])
    info('mk_tokyo_port', c[65], t68, [
        Headline('平均存货 ÷ 全年货本 × 365 天', WT('L66', '平均存货'), y=260, size=56),
        Headline('≈ 一批货平均要多少天才能卖掉', WT('L66', '粗算出'), y=340, size=34, color='grey'),
        BarChart('存货周转天数（两家用同一公式）', [
            ('迅销 · 2026 财年', 116, 'green', WT('L67', '一百一十六天'), '约 116 天'),
            ('森马服饰 · 2025 年', 147, 'grey', WT('L67', '一百四十七天'), '约 147 天'),
        ], lo=0, hi=160, x=960, y=590, w=1500, label_w=400, t_in=S('L67'),
            caption='森马年报披露的服饰存货周转天数为 149 天；这里两家用同一公式重算'),
        Headline('快了约一个月', WT('L68', '一个月'), y=860, size=56),
    ], at=2.0)
    foot('po_cork', t68, c[68], at=6.0, comps=[CarryTag('货转得快：压在仓库里的钱少，打折压力小', t68 + 0.2)])
    t = WT('L69', '每一季结束')
    foot('st_promo199', c[68], t, comps=[CarryTag('新品限时优惠：一般便宜 20%–30%', WT('L69', '两到三成'))])
    foot('st_belts', t, c[69], comps=[CarryTag('季末：决定哪些商品、什么时候降价', t + 0.3)])
    info('st_hk_interior', c[69], c[70], [
        Headline('模式再好，也不是放到哪里都灵', S('L70') + 0.2, y=250, size=48, color='white', out=WT('L70', 'GU') - 0.35),
        Headline('GU（同属迅销）', WT('L70', 'GU'), y=250, size=64),
        Headline('2026 财年第四季度', WT('L70', '第四季度'), y=330, size=36, color='white'),
        Headline('夏装：还要接着卖', WT('L70', '夏装'), x=600, y=500, size=52, color='white'),
        Headline('秋冬新品：要上架', WT('L70', '秋冬新品'), x=1320, y=500, size=52, color='white'),
        Headline('商品结构没配好', WT('L70', '没配好'), y=660, size=60, color='red'),
        Headline('卖得很吃力', WT('L70', '吃力'), y=760, size=60, color='red'),
    ], at=3.0)
    t98 = WT('L71', '一年里'); t77 = WT('L71', '七十七家')
    info('st_copenhagen', c[70], c[71], [
        Headline('迅销旗下两个法国品牌：还在亏钱', WT('L71', '两个法国品牌'), y=230, size=50),
        Headline('Comptoir des Cotonniers · Princesse tam.tam', WT('L71', '两个法国品牌') + 0.4, y=300, size=30, color='grey'),
        DotMatrix((7, 14), [(98, t98, 'white'), (98, t77, 'red'), (77, t77, 'white')], x=960, y=530, r=14, gap=44, order='tb', t_in=t98),
        Headline('门店 98 家 → 77 家', t77, y=750, size=64),
        Headline('关掉一批不赚钱的店 · 2026 财年', t77 + 0.4, y=830, size=30, color='grey'),
    ], at=1.0)
    foot('mk_shibuya', c[71], c[72], at=4.0, comps=[CarryTag('模式再好，也不能保证每个品牌都赚钱', WT('L72', '模式再好'))])

    # ================================================================ 06 巴芒眼光
    foot('st_bj_sanlitun', c[72], c[73], at=1.0)
    info('st_ginza', c[73], c[74], [
        QuoteCard('A truly great business must have an enduring “moat” that protects excellent returns on invested capital.',
                  '真正伟大的生意，必须有一条持久的“护城河”，\n保护它出色的资本回报。', *BUFFETT, S('L74') + 0.1,
                  t_zh=WT('L74', '真正伟大'), x=960, y=500, w=1500),
    ], dark=0.38)
    info('st_ginza', c[74], c[75], [
        QuoteCard('… a formidable barrier such as a company’s being the low-cost producer (GEICO, Costco) or possessing a powerful '
                  'world-wide brand (Coca-Cola, Gillette, American Express) is essential for sustained success.',
                  '……一道难以逾越的屏障，比如做成本最低的生产者（盖可保险、好市多），\n或者拥有强大的全球品牌（可口可乐、吉列、美国运通），\n是长期成功必不可少的。', *BUFFETT, c[74] + 0.1, t_zh=WT('L75', '成本最低'), x=960, y=500, w=1620),
    ], dark=0.38, at=3.0)
    info('st_ginza', c[75], c[76], [
        QuoteCard('A moat that must be continuously rebuilt will eventually be no moat at all.',
                  '需要不断重建的护城河，最终等于没有护城河。', *BUFFETT, c[75] + 0.1, t_zh=WT('L76', '需要'), x=960, y=500, w=1500),
    ], dark=0.38, at=1.0)

    moat, price, roe, cash = WT('L78', '绿灯'), WT('L79', '黄灯'), WT('L80', '绿灯'), WT('L81', '绿灯')
    ITEMS = [('护城河', 'green', '规模压成本：一批约 100 万件，供应商多为老搭档', moat),
             ('定价权', 'yellow', '卖点是实惠，很难随意提价', price),
             ('资本回报', 'green', 'ROE 21.2%；资产里 62.6% 是股东的钱', roe),
             ('现金流', 'green', '经营现金流 7,886 亿日元，多于净利润', cash)]

    def verdict(t_in, x=960, y=500, w=1440, items=ITEMS, title='巴芒判据 · 优衣库（迅销）'):
        return VerdictCard(items, title=title, x=x, y=y, w=w, t_in=t_in)

    t78 = WT('L78', '一个批次')
    info('st_ribbed_stack', c[76], t78, [verdict(S('L77') - 0.1)], at=2.0)
    foot('mk_factory_aerial', t78, c[78], comps=[CarryTag('护城河 · 绿灯：用规模把成本压低', t78 + 0.2)])
    info('st_ribbed_stack', c[78], c[79], [verdict(c[78])], at=1.0)
    info('st_bj_sanlitun', c[79], c[80], [
        Headline('资本回报 · 2026 财年', S('L80') + 0.2, y=260, size=44, color='white'),
        Headline('每 ¥100 股东权益，一年赚 ¥21.2', WT('L80', '每一百块'), y=400, size=60),
        Headline('ROE（净资产收益率）21.2%', WT('L80', '每一百块') + 0.5, y=480, size=34, color='grey'),
        Headline('资产里 62.6% 是股东自己的钱', WT('L80', '六成以上'), y=620, size=60, color='green'),
        Headline('权益比率 62.6% · 2026 年 8 月底', WT('L80', '六成以上') + 0.5, y=700, size=34, color='grey'),
    ], at=3.0)
    info('mk_tokyo_night', c[80], c[81], [
        BarChart('现金流 · 2026 财年（亿日元）', [
            ('经营活动现金流', 7886, 'green', WT('L81', '七千八百多亿'), '7,886'),
            ('净利润（全年利润）', 5841, ('white'), WT('L81', '净利润'), '5,841'),
        ], lo=0, hi=9000, x=960, y=440, w=1500, label_w=420, t_in=S('L81')),
        Headline('8 月底账上现金：超过 1 万亿日元', WT('L81', '一万亿'), y=750, size=56),
    ], at=1.0)
    e1_items = [('护城河', 'red', '', 0), ('定价权', 'red', '', 0), ('资本回报', 'yellow', '', 0), ('现金流', 'yellow', '', 0)]
    ours = [(n, col, '', 0) for n, col, _, _ in ITEMS]
    info('st_ribbed_stack', c[81], c[82], [
        verdict(c[81], x=505, y=470, w=760, items=ours, title='优衣库（迅销）'),
        verdict(WT('L82', '上一期'), x=1415, y=470, w=760, items=e1_items, title='上一期 · 街边服装店'),
        Headline('三绿一黄', S('L82') + 0.1, x=505, y=820, size=60, color='green'),
        Headline('两红两黄', WT('L82', '上一期'), x=1415, y=820, size=60, color='red'),
    ], at=3.0)
    info('st_ginza', c[82], c[83], [
        QuoteCard('Our criterion of “enduring” causes us to rule out companies in industries prone to rapid and continuous change.',
                  '因为要求“持久”，\n我们会排除那些处在快速、持续变化的行业里的公司。', *BUFFETT, S('L83') + 0.2,
                  t_zh=WT('L83', '因为要求'), x=960, y=500, w=1500),
    ], dark=0.38, at=4.0)
    t = WT('L84', 'GU的例子')
    foot('mk_photoshoot', c[83], t, at=6.0, comps=[CarryTag('服装潮流年年在变', WT('L84', '潮流'))])
    info('st_ribbed_stack', t, c[84], [
        verdict(t, w=1300),
        Headline('？', WT('L84', '问号'), x=1690, y=500 - 278 + 110 + 52, size=110),
        Headline('供应链再强，也得一季一季把商品做对', WT('L84', '供应链再强'), y=850, size=44, color='white'),
    ], at=4.0)
    info('st_copenhagen', c[84], c[85], [TitleCard('好生意 ≠ 好股票', WT('L85', '好生意'), sub='值不值得买，还要看价格 · 本片不构成任何投资建议',
                                                  t_sub=WT('L85', '值不值得'), size=120)], kind='title', dark=0.4, at=2.0)
    info('st_teestack', c[85], c[86], [
        StackBar('回到那件 ¥100 的 T 恤', [
            ('交税', 11.5, 'grey', WT('L86', '十一块五')), ('衣服本身', 39.6, 'green', WT('L86', '将近四十块')),
            ('员工 · 门店 · 物流 · 广告等经营开支', 32.8, ('white', 0.8), WT('L86', '三十三块')), ('经营利润', 16.0, 'yellow', WT('L86', '十六块')),
        ], x=960, y=470, t_in=S('L86') + 0.2, note='按迅销 2026 财年整体比例估算 · 不是单件真实成本'),
        Headline('靠规模和供应链挣来', WT('L86', '规模和供应链'), y=800, size=60),
    ], at=2.0)
    foot('st_ribbed_stack_out', c[86], t_main)
    info('st_ribbed_stack_out', t_main, t_end, [
        Headline('画面　实拍：维基共享资源（HSGTLAEHRE 3041、SYSHLWO MSRPSL SUNGA、Luvoedai GOAEFUOOKA、Syced 等，', t_main + 0.2, y=250, size=30, color='white'),
        Headline('CC BY / CC BY-SA / 公有领域，完整署名见视频简介）；Mixkit（免费许可）；Walking China（CC BY 3.0）', t_main + 0.2, y=300, size=30, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=380, size=30, color='white'),
        Headline('Inspired · Thinking Music · Tech Live · Overcast · Ascending the Vale', t_main + 0.5, y=430, size=30, color='white'),
        Headline('数据　迅销《2026 财年年度业绩报告》《综合报告 2025》；森马服饰《2025 年年度报告》；', t_main + 0.8, y=500, size=30, color='white'),
        Headline('《中华人民共和国增值税法》；伯克希尔·哈撒韦 2007 年度致股东信', t_main + 0.8, y=550, size=30, color='white'),
        Headline('拆账按迅销集团整体比例估算，不是任何一件商品的真实成本；孟加拉国制衣厂画面不是优衣库合作工厂', t_main + 1.1, y=650, size=30, color='grey'),
        Headline('本片不构成投资建议', t_main + 1.1, y=700, size=30, color='grey'),
    ], at=0.0, dark=0.35, kind='title')

    chapters = [
        dict(no='00', name='一百块T恤', beats=[('假设 ¥100', WT('L02', '一百块')), ('营收+16.6%', WT('L05', '百分之十六点六')),
                                            ('3,500多家店', WT('L08', '三千五百多家')), ('最后打个分', WT('L11', '判断'))]),
        dict(no='01', name='拆开一百块', beats=[('优衣库占88%', WT('L15', '八成八')), ('增值税¥11.5', tax), ('货本近¥40', cost),
                                             ('利润约¥16', prof), ('毛利率55%', WT('L29', '百分之五十五'))]),
        dict(no='02', name='自己做品牌', beats=[('1984 广岛', WT('L34', '一九八四')), ('两年到头', WT('L36', '走到了头')),
                                             ('1987 改模式', WT('L37', '一九八七')), ('省掉加价', WT('L40', '省掉'))]),
        dict(no='03', name='一百万件', beats=[('一批百万件', WT('L44', '一百万件')), ('差一万倍', WT('L46', '一万倍')),
                                           ('广告只占3.2%', WT('L51', '百分之三点二')), ('规模经济', WT('L52', '规模经济'))]),
        dict(no='04', name='提前一年', beats=[('上市前一年', t56), ('五地工厂', WT('L57', '主要分布')), ('九成十年+', WT('L60', '九成')),
                                           ('每天盯库存', WT('L61', '每天'))]),
        dict(no='05', name='库存的账', beats=[('存货6,172亿', WT('L64', '六千一百多亿')), ('周转快一个月', WT('L68', '一个月')),
                                           ('GU卖得吃力', WT('L70', '吃力')), ('98→77家', t77)]),
        dict(no='06', name='巴芒眼光', beats=[('护城河', WT('L74', '护城河')), ('三绿一黄', WT('L82', '三绿一黄')), ('打个问号', WT('L84', '问号')),
                                           ('不荐股', WT('L85', '好生意'))]),
    ]
    starts = [0.0, c[12], c[33], c[42], c[54], c[62], c[72], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）
    #   A 00 Inspired（开阔、现代，开场钩子）→ B 01–02 Thinking Music（极简钢琴，拆账与起源）
    #   → C 03–04 Tech Live（工业律动，规模与供应链）→ D 05 Overcast（克制的张力，库存与风险）
    #   → E 06 Ascending the Vale（宁静、反思，自然结尾对齐署名卡末尾）
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    energy = [(0, 1.5), (c[11], 1.5), (c[11] + 0.5, 3.0), (c[12] - 0.3, 3.0), (c[12] + 1.0, 0.0),
              (c[33] - 0.6, 0.0), (c[33] + 0.2, 1.5), (S('L34') + 0.5, 0.0),
              # 03–04 Tech Live 鼓点密，整体压 1.5 dB；换章、「匠」、目标几处抬一下，免得一路平铺
              (c[42] - 0.6, 0.0), (c[42] + 0.4, 1.0), (S('L43') + 0.5, -1.5),
              (c[51] - 0.4, -1.5), (c[51] + 0.3, 0.5), (S('L52') + 0.4, -1.5),
              (c[54] - 0.6, -1.5), (c[54] + 0.2, 1.0), (S('L55') + 0.5, -1.5),
              (c[58] - 0.4, -1.5), (c[58] + 0.3, 0.5), (S('L59') + 0.4, -1.5),
              (c[61] - 0.6, -1.5), (WT('L62', '让下单'), 0.0),
              (c[62] - 0.6, 0.0), (c[62] + 0.2, 1.5), (S('L63') + 0.5, 0.0),
              (c[72] - 0.6, 0.0), (c[72] + 0.2, 1.5), (S('L73') + 0.5, 0.0),
              (c[86], 0.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=WT('L46', '一万倍') + 0.5, kind='drop', dur=0.9, depth=12.0, note='差了一万倍'),
            dict(t=E('L84') + 0.05, kind='drop', dur=1.0, depth=14.0, note='打一个问号')]
    music = dict(segments=[
        dict(file=MB + 'Inspired.mp3', cue=0.0, first_beat=0.07, until=c[12] + 0.6, fade_in=0.2, fade_out=1.6, credit=cr('Inspired')),
        dict(file=MB + 'Thinking Music.mp3', cue=c[12], first_beat=0.09, until=c[42] + 0.9, fade_in=0.6, fade_out=2.6, credit=cr('Thinking Music')),
        dict(file=MB + 'Tech Live.mp3', cue=c[42], first_beat=0.53, until=c[62] + 0.6, fade_in=1.4, fade_out=1.8, credit=cr('Tech Live')),
        dict(file=MB + 'Overcast.mp3', cue=c[62], first_beat=0.07, until=c[72] + 0.6, fade_in=0.5, fade_out=1.8, credit=cr('Overcast')),
        dict(file=MB + 'Ascending the Vale.mp3', at=c[72] - 0.6, align_end=t_end, until=t_end, fade_in=2.0, fade_out=1.2,
             credit=cr('Ascending the Vale')),
    ], energy=energy, hits=hits)
    not_numbers = [('L01', '一件'), ('L33', '一件'), ('L42', '一件'), ('L55', '一件'), ('L87', '一件'), ('L49', '第二个')]
    return dict(hold=1.8, not_numbers=not_numbers, name='一件优衣库T恤，你的钱被谁赚走了？', chapters=chapters, shots=shots, end=t_end,
                overlays=overlays, music=music)
