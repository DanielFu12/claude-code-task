"""S01E03《几十块一件的衣服，希音怎么赚钱？》第五版分镜数据（合规优化）：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
规矩：
  · 顶部常驻章节栏（chapter_bar=True），信息图从 y ≥ 150 开始排。
  · 示例账的画面，右上角都挂“示例账 · 按假设估算”；公司的真实数据不挂，另写资料名和口径。
  · 没有真实画面的场面（上市敲锣、年会、夜宵、电梯）只用示意图或一般实拍，并写明是示意 / 资料画面；工厂实拍是浙江、广州的服装作坊，写明“资料画面”。
  · 敲锣合影示意（GongStage）是贯穿 00 / 06 / 09 / 13 章的道具：黄 = 仓储经理，红 = 创始人许仰天。

第五版的合规处理见 docs/合规检查.md：片头片尾标明 AI 配音；化名人物不配真人画面；有争议的句子不配能认出是哪家的画面；监管决定用同一种颜色。
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (PriceTag, BarChart, StackBar, CompareTable, CrossSection, SliderGauge, QuoteCard, VerdictCard, DotMatrix, MapArc, LedgerTable,
                        TitleCard, Headline, CarryTag, Chips, GarmentRow, PhoneClip, GongStage, LiftCrowd, StyleGrid, TurnRings, Columns, SearchMock, TwoSides, Checklist, Branch)

NEVER = 1e9
DEMO = '示例账 · 按假设估算'
B1991 = ('沃伦·巴菲特', '伯克希尔·哈撒韦 1991 年致股东信')


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    ids = [l['id'] for l in T.d['lines']]
    c = {int(a[1:]): (E(a) + S(b)) / 2 for a, b in zip(ids, ids[1:])}         # 两句之间的停顿中点下刀
    t_main = T.end + 1.0                          # 最后一句说完留 1 秒
    t_end = t_main + 7.0                          # 署名卡 7 秒，然后进品牌片尾
    c[0] = 0.0; c[115] = t_main
    shots, overlays = [], [CarryTag('旁白由 AI 合成', 0.3, out=7.0)]

    def foot(clip, t0, t1, at=0.0, until=None, comps=(), label=None):
        """实拍镜头：素材区间 [at, until]；不够长时略放慢（≥ 0.8 倍），再不够就报错"""
        L = F.length(clip) if until is None else until
        need = (t1 + 0.15) - t0; avail = L - at - 0.05
        sp = min(1.0, avail / need)
        assert sp >= 0.8, f'{clip} 不够长：需要 {need:.2f}s，只有 {avail:.2f}s（{t0:.1f}–{t1:.1f}）'
        d = dict(kind='footage', t0=t0, t1=t1, clip=clip, at=at, label=label or F.meta[clip]['label'], comps=list(comps))
        if sp < 0.999: d['speed'] = round(sp, 3)
        shots.append(d)

    def info(clip, t0, t1, comps=(), at=0.0, dark=0.42, kind='infographic'):
        shots.append(dict(kind=kind, t0=t0, t1=t1, clip=clip, at=at, dark=dark, comps=list(comps)))

    demo = lambda t0, t1: overlays.append(CarryTag(DEMO, t0, out=t1 - 0.3))
    tag = lambda s, t, **k: CarryTag(s, t, **k)
    tag2 = lambda s, t, **k: CarryTag(s, t, y=244, **k)          # 示例账小牌在的时候，内容小牌往下挪一行
    H = Headline; W = dict(color='white')
    P = lambda t, v, u='', ti='', **k: PriceTag(t, v, u, ti, **{**dict(x=1480, y=500, prefix='', scale=1.15), **k})
    MGR, BOSS = (3, '仓储经理'), (8, '创始人 许仰天')

    # ================================================================ 00 敲锣那天
    t = WT('L001', '香港')
    foot('hkex_exsq_b', 0.0, t, comps=[H('2026 年 9 月 1 日', 0.0, y=800, size=104)])
    foot('hkex_doors_2026', t, c[1], comps=[H('希音，在香港上市', WT('L001', '希音') - 0.1, y=800, size=104)])
    info('hkex_forum_night', c[1], c[2] + 0.5, [GongStage([(*MGR, WT('L002', '有一位') - 0.35, 'yellow')], strike=[WT('L002', '敲锣')], t_in=c[1])], dark=0.36)
    t = WT('L003', '没有发言')
    foot('shein_warsaw_store', c[2] + 0.5, t, comps=[tag('创始人 · 许仰天', WT('L003', '许仰天')), H('一件文化衫，印着公司标志', WT('L003', '穿着'), y=830, size=72, color='white')])
    info('hkex_forum_night', t, c[3], [GongStage([(*MGR, NEVER, 'yellow'), (*BOSS, WT('L003', '他站'), 'red')], t_in=t),
                                       H('没有发言', t + 0.1, x=1480, y=300, size=72, **W), H('站在角落里', WT('L003', '他站'), x=1480, y=410, size=84)], dark=0.36)
    t = WT('L004', '卖到了')
    foot('cv_dress_mirror', c[3], t, at=3.0, comps=[P(WT('L004', '几十块'), '几十', '元', '一件衣服', x=430)])
    foot('cv_wing', t, c[4], comps=[H('约 160 个市场', WT('L004', '一百六十') - 0.2, y=800, size=110)])
    t = WT('L005', '接近') - 0.7
    foot('cv_manhattan', c[4], t, comps=[H('2022 年，投资人怎么看它？', c[4] + 0.2, y=800, size=88)])
    info('cv_manhattan', t, c[5], [Columns([('', [('2022 年 · 投资人估值', 98.2, 'yellow', WT('L005', '接近'), '近 1000 亿美元'), ('2026 年 · 上市发行价', 26.4, 'red', WT('L005', '它只值') - 0.1, '260 多亿美元')], 105)],
                                              title='希音值多少钱', bar=230, w=1300, h=470, y=520, t_in=c[4], caption='2022 年 D 轮投前估值；按发行价 48.56 港元计算')], dark=0.36)
    info('mk_dollars_flip', c[5], c[6], [DotMatrix((10, 10), [(100, WT('L006', '每一百块') - 0.1, 'white'), (4, WT('L006', '只有四块') - 0.1, 'red')], x=560, y=520, r=20, gap=58, order='bt', t_in=c[5]),
                                         H('翻开账本', S('L006'), x=1330, y=270, size=58, color='grey'), H('每 ¥100 营收', WT('L006', '每一百块'), x=1330, y=400, size=70, **W), H('经营利润 ≈ ¥4', WT('L006', '只有四块'), x=1330, y=540, size=104),
                                         H('2025 年 · 招股书', WT('L006', '只有四块') + 0.3, x=1330, y=650, size=34, color='grey')])
    t, t2 = WT('L007', '一百块只赚'), WT('L007', '后来')
    foot('cv_rack_pink', c[6], t, at=3.0, comps=[H('几十块一件，怎么赚钱？', S('L007') + 0.2, y=820, size=96)])
    foot('mk_dollars_rot', t, t2, comps=[H('只赚 ¥4，凭什么值近 1000 亿美元？', t + 0.15, y=820, size=92)])
    foot('hkex_exsq_a', t2, c[7], comps=[H('后来，又为什么跌掉七成？', t2 + 0.1, y=820, size=100, color='red')])
    info('cv_rack_floral', c[7], c[8], [TitleCard('看懂「身边的生意」', c[7] + 0.15, sub='第 3 集 · 几十块一件的衣服，希音怎么赚钱？', y=480, size=120, sub_color='white')], kind='title', dark=0.55, at=2.0)

    # ================================================================ 01 从婚纱开始
    MAP = dict(view=(113.5, 123.5, 30.3, 38.7), box=(140, 160, 1120, 905))
    t, t2 = WT('L009', '他最早'), WT('L009', '让外国人') - 0.2
    info('mk_night_traffic', c[8], t, dark=0.7, comps=[MapArc([('山东', 'grey', c[8], None), ('江苏', 'grey', c[8], None)], cities=[('淄博', WT('L009', '淄博'))], t_in=c[8], **MAP),
                                  H('许仰天', S('L009'), x=1420, y=330, size=92), H('1984 年生，山东淄博人', WT('L009', '淄博'), x=1420, y=430, size=44, **W)])
    foot('mk_type', t, t2, comps=[H('搜索引擎营销', WT('L009', '搜索引擎'), y=820, size=100)])
    info('mk_type', t2, c[9], [SearchMock('wedding dress', t2 + 0.1, WT('L009', '一搜') - 0.2, WT('L009', '就先看到') - 0.35, t_in=t2)], at=3.0)
    t, t2, t3 = WT('L010', '合伙人李鹏') - 0.1, WT('L010', '追问') - 0.1, WT('L010', '有时')
    info('mk_night_traffic', c[9], t, dark=0.7, comps=[MapArc([('山东', 'grey', c[9] - 1, None), ('江苏', 'yellow', WT('L010', '南京'), None)], cities=[('淄博', c[9] - 1), ('南京', WT('L010', '南京'))], t_in=c[9], **MAP),
                                  H('2008 年，南京', WT('L010', '南京') - 0.2, x=1420, y=330, size=76), H('和两个合伙人开公司', WT('L010', '开了'), x=1420, y=430, size=44, **W)])
    foot('mk_noodles', t, t2, comps=[tag('夜宵画面为示意', t + 0.2), H('晚上 10 点，还在请人吃夜宵', WT('L010', '晚上十点'), y=820, size=84)])
    foot('mk_office_night', t2, t3, comps=[H('追问：生意怎么做？', t2 + 0.2, y=820, size=92)])
    foot('mk_clock', t3, c[10], comps=[H('一直问到凌晨', WT('L010', '一直'), y=820, size=100)])
    t = WT('L011', '李鹏的说法') - 0.2
    foot('mk_office_night3', c[10], t, comps=[H('第二年，散了', S('L011') + 0.1, y=800, size=110)])
    info('mk_office_night3', t, c[11], [TwoSides([('李鹏的说法', 'yellow', [('没打招呼', WT('L011', '没打招呼')), ('带着团队走了', WT('L011', '就带着'))], t + 0.1), ('希音的说法', 'cream', [('双方和平分开', WT('L011', '双方'))], WT('L011', '希音的说法'))],
                                                 t_in=t + 0.1, note='WIRED 2022 年报道')], at=4.0)
    t, t2 = WT('L012', '到二〇一二') - 0.1, WT('L012', '这就是')
    foot('cm_bridal', c[11], t, comps=[H('卖婚纱', WT('L012', '婚纱'), y=820, size=110)])
    foot('cv_rack_floral', t, t2, comps=[H('2012 年，和三个老同事转做女装', WT('L012', '二〇一二'), y=820, size=84)])
    foot('cv_dress_mirror', t2, c[12], comps=[H('希音的起点', WT('L012', '希音'), y=820, size=110)])
    t = WT('L013', '先把') - 0.1
    foot('cv_type2', c[12], t, comps=[H('手里并没有货', WT('L013', '并没有'), y=820, size=110)])
    info('mk_photoshoot', t, c[13], [CrossSection([('挂图', '批发商的图片', WT('L013', '批发商')), ('接单', '有人下单', WT('L013', '有人下单')), ('拿货', '再去批发商那里', WT('L013', '再去') - 0.2), ('发货', '寄给客人', WT('L013', '拿货') - 0.05)],
                                                  title='早年的希音：先卖，后拿货', t_in=t, w=1640, box_h=190, fs=1.3)])
    t, t2 = WT('L014', '送几件') - 0.1, WT('L014', '三十美元') - 0.8
    foot('cv_tripod', c[13], t, comps=[H('流量靠网红', WT('L014', '国外的'), y=820, size=100)])
    foot('mk_influencer_cam', t, t2, comps=[H('送几件衣服，换几张照片', t + 0.1, y=820, size=84)])
    info('mk_ringlight', t2, c[14], [Columns([('', [('2010 年', 30, 'white', WT('L014', '三十美元'), '$30'), ('2016 年', 50000, 'yellow', WT('L014', '开价') - 0.4, '$50,000')], 54000)],
                                             title='同一位网红的开价', w=1100, bar=200, h=470, y=520, t_in=t2 + 0.1, caption='WIRED 2022 年报道')])
    t, t2 = WT('L015', '款式太多') - 0.1, WT('L015', '回头客') - 0.1
    foot('cv_pcnight', c[14], t, comps=[H('2014 年底，走不动了', WT('L015', '走不动') - 0.4, y=820, size=92)])
    foot('cv_wh_shelves', t, t2, comps=[H('款式太多，备不起货', t - 0.1, y=820, size=92)])
    foot('mk_phone_bed2', t2, c[15], comps=[H('回头客涨不上去', t2 + 0.15, y=820, size=92)])
    foot('mk_sketch', c[15], c[16], comps=[H('做衣服，自己来管', WT('L016', '做衣服'), y=820, size=110)])

    # ================================================================ 02 一百件
    t, t2 = WT('L017', '要找工厂') - 0.1, WT('L017', '一个款式') - 0.1
    foot('gd_walk', c[16], t, comps=[tag('资料画面：广州高第街', c[16] + 0.2), H('去广州', S('L017') + 0.15, y=820, size=110)])
    foot('gd_quiet', t, t2, comps=[H('找工厂，接没人愿意接的单', t - 0.1, y=820, size=84)])
    foot('xc_wide', t2, c[17], comps=[P(WT('L017', '一百件') - 0.2, '100', '件左右', '一个款式 · 第一次只做')])
    t = WT('L018', '小单快反') - 0.5
    info('xc_table', c[17], t, [Branch(('先做约 100 件', '小批量，先试着卖', c[17] + 0.05), [('卖得好', '马上追加', 'green', WT('L018', '卖得好')), ('卖不动', '就不再做', 'red', WT('L018', '卖不动'))], t_in=c[17], title='先试一百件，再看客人买不买')])
    info('xc_table', t, c[18], [TitleCard('「小单快反」', WT('L018', '小单快反') - 0.25, sub='小批量下单，快速追加', t_sub=WT('L018', '是希音') + 0.3, size=170, sub_color='white')], kind='title', dark=0.36)
    t = WT('L019', '机器开一次') - 0.1
    foot('xc_rows2', c[18], t, comps=[tag('资料画面：浙江的服装作坊', c[18] + 0.1), H('工厂不干', WT('L019', '不干') - 0.1, y=820, size=110)])
    foot('mk_sew_needle2', t, c[19], comps=[H('“都不止这个成本，做就是亏”', WT('L019', '都不止') - 0.1, y=800, size=84), H('一位供应商 ·《晚点 LatePost》', WT('L019', '都不止') + 0.2, y=890, size=34, **W)])
    t = WT('L020', '再给') - 0.1
    foot('fa_cutting', c[19], t, comps=[P(WT('L020', '四家') - 0.2, '4', '家', '自己先开工厂')])
    foot('xc_stretch', t, c[20], comps=[H('补贴：做一百件，也不亏', WT('L020', '补贴'), y=820, size=92)])
    t = WT('L021', '这一行') - 0.1
    foot('mk_count_cash', c[20], t, comps=[H('更管用的，是付钱', S('L021') + 0.1, y=820, size=92)])
    info('xc_stock', t, c[21], [BarChart('交货以后，多久拿到货款', [('这一行通常', 6, 'red', WT('L021', '三个月') - 0.2, '3 个月 ～ 半年', t + 0.1), ('希音早年', 0.05, 'green', WT('L021', '马上') - 0.2, '一交货，马上结账', WT('L021', '希音早年'))],
                                         lo=0, hi=9, y=530, w=1500, label_w=320, row_h=170, t_in=t, caption='《晚点 LatePost》2020 年 8 月')])
    foot('mk_desk_overhead', c[21], c[22], comps=[Chips([('固定付款日', WT('L022', '固定')), ('赶上周末', WT('L022', '赶上')), ('提前到周五', WT('L022', '提前'), 'yellow')], y=820, size=54, arrows=True)])
    t = WT('L023', '原来合作') - 0.1
    foot('panyu_ave', c[22], t, comps=[tag('广州 · 番禺', c[22] + 0.2), H('2015 年，供应链中心搬到番禺', WT('L023', '供应链'), y=820, size=84)])
    foot('mk_trucks', t, c[23], comps=[H('原来的工厂，几乎都跟着搬', WT('L023', '几乎') - 0.2, y=820, size=84)])
    info('mk_paperwork', c[23], c[24], [TwoSides([('对供应商', 'green', [('账期，一天都不拖', WT('L024', '一天') - 0.2)], WT('L024', '不愿意')), ('对合伙人', 'red', [('不告诉，就带团队走', WT('L024', '不告诉') - 0.1)], WT('L024', '却会'))],
                                                 t_in=c[23] + 0.1, h=300, size=56, title='同一个许仰天 ·《晚点 LatePost》的说法', note='《晚点 LatePost》2020 年 8 月报道')])

    # ================================================================ 03 爆单
    t, t2 = WT('L025', '二〇二〇年初'), WT('L025', '欢呼声') - 0.2
    foot('xc_racks', c[24], t, comps=[H('工厂跟上了', S('L025'), y=820, size=92)])
    foot('mk_chart_meeting', t, t2, comps=[tag('会议画面为示意', t + 0.1), P(WT('L025', '两百多亿') - 0.2, '200 多', '亿元', '2019 年卖了')])
    t3 = WT('L025', '我们要') - 0.4
    foot('mk_meeting', t2, t3, comps=[H('欢呼声，还没起来', t2 - 0.1, y=820, size=92, **W)])
    info('mk_meeting', t3, c[25], [TitleCard('“我们要「居安思危」”', WT('L025', '我们要') - 0.1, sub='许仰天 · 2020 年初年会 ·《晚点 LatePost》', t_sub=WT('L025', '居安思危'), size=130, sub_color='white')], kind='title', dark=0.34)
    t, t2 = WT('L026', '三月') - 0.1, WT('L026', '佛山') - 0.1
    foot('mk_mask', c[25], t, comps=[H('疫情来了', WT('L026', '疫情'), y=820, size=110)])
    info('mk_mask', t, t2, [Columns([('', [('2019 年 3 月', 1, 'white', t + 0.1, '1'), ('2020 年 3 月', 2.9, 'yellow', WT('L026', '增长了') - 0.2, '近 3 倍')], 3.3)], title='希音 3 月的销量（2019 年 = 1）', w=1000, bar=190, h=440, t_in=t,
                                    caption='增长近两倍 ·《晚点》')], at=3.0)
    foot('cv_wh_pick', t2, c[26], comps=[P(WT('L026', '三千六') - 0.2, '3600 多', '人', '佛山仓库 · 一周招了')])
    t, t2 = WT('L027', '紧急调') - 0.1, WT('L027', '几天后') - 0.1
    foot('parcels_sz', c[26], t, comps=[tag('资料画面：苏州的快递网点', c[26] + 0.1), H('4 月 17 日，爆单', WT('L027', '四月'), y=820, size=110)])
    foot('mk_box_carry', t, t2, comps=[P(WT('L027', '九百多') - 0.2, '900 多', '人', '紧急支援仓库')])
    foot('mk_warehouse', t2, c[27], at=9.0, comps=[H('暂停接单', WT('L027', '暂停') - 0.2, y=800, size=130, color='red')])
    t, t2 = WT('L028', '一件一件') - 0.1, WT('L028', '裙子') - 0.15
    info('mk_phone_keys', c[27], t, [PhoneClip(F, 'mk_unbox_vert', '', c[27] + 0.05, x=640, y=545, h=740, cx=0.5, size=40),
                                        H('同一种视频', S('L028') + 0.2, x=1310, y=270, size=58, **W), H('撕开一个大袋子', WT('L028', '撕开') - 0.3, x=1310, y=430, size=76), H('倒出一堆小袋子', WT('L028', '倒出') - 0.5, x=1310, y=570, size=76)], dark=0.38)
    foot('cv_dress_mirror', t, t2, at=6.0, comps=[H('一件一件，试给你看', t + 0.1, y=820, size=92)])
    foot('cv_rack_pink', t2, c[28], at=8.2, comps=[P(WT('L028', '八美元') - 0.2, '$8', '', '一条裙子', x=1180), P(WT('L028', '十二美元') - 0.2, '$12', '', '一件泳衣', x=1580)])
    info('cv_crossing', c[28], c[29], [DotMatrix((10, 10), [(10, WT('L029', '一千万') - 0.2, 'yellow'), (100, WT('L029', '一个亿') - 0.7, 'yellow')], x=560, y=520, r=20, gap=58, order='lr', t_in=c[28]),
                                       H('一年的活跃顾客', c[28] + 0.2, x=1330, y=360, size=56, **W), H('2018 年　1000 万', WT('L029', '一千万') - 0.2, x=1330, y=480, size=76), H('2021 年　1 亿', WT('L029', '一个亿') - 0.2, x=1330, y=600, size=96),
                                       H('1 个点 = 100 万人', c[28] + 0.4, x=1330, y=700, size=32, color='grey')])
    t = WT('L030', '可这时候') - 0.2
    foot('cv_broker', c[29], t, comps=[P(WT('L030', '近一千亿') - 0.2, '近 1000', '亿美元', '2022 年初 · 投资人的价格')])
    foot('fl_docks', t, c[30], comps=[H('对手，也在路上了', WT('L030', '对手'), y=820, size=104)])

    # ================================================================ 04 对手来了
    foot('cv_timessq', c[30], c[31], comps=[H('2022 年 9 月 · Temu 在美国上线', WT('L031', '拼多多') - 0.2, y=820, size=84), tag('Temu：拼多多的海外版', WT('L031', '海外版'))])
    t, t3 = WT('L032', '而且不只') - 0.1, WT('L032', '电子产品') - 0.1
    foot('mk_plane_land', c[31], t, at=5.6, comps=[Chips([('同样从中国直发', WT('L032', '同样从')), ('同样便宜', WT('L032', '同样便宜'))], y=820, size=60)])
    foot('cv_kitchen', t, t3, at=2.0, comps=[H('不只卖衣服', t - 0.1, y=820, size=100)])
    foot('cv_gadgets', t3, c[32], comps=[H('什么都有', t3 + 0.1, y=820, size=100)])
    t = WT('L033', '美国人') - 0.1
    foot('mk_card_pay', c[32], t, comps=[H('只用了 8 个月', S('L033') + 0.05, y=820, size=104)])
    info('mk_card_pay', t, c[33], [Columns([('2023 年 5 月前后', [('希音', 1.0, 'white', t + 0.2, '1'), ('Temu', 1.2, 'red', WT('L033', '超过了') - 0.2, '约 1.2')], 3.4),
                                            ('2023 年 11 月', [('希音', 1.0, 'white', WT('L033', '到二〇二三'), '1'), ('Temu', 3.0, 'red', WT('L033', '三倍') - 0.6, '约 3')], 3.4)],
                                           title='美国人花的钱（希音 = 1）', w=1380, bar=150, t_in=t, caption='彭博社 · 按刷卡数据估算')], at=3.0)
    info('mk_paperwork', c[33], c[34], [TwoSides([('希音告 Temu', 'cream', [('侵犯版权', WT('L034', '侵权') - 0.2), ('冒充希音', WT('L034', '冒充') - 0.1)], c[33] + 0.2), ('Temu 告希音', 'red', [('逼工厂二选一', WT('L034', '二选一') - 0.5), ('希音：毫无根据', WT('L034', '毫无根据') - 0.3, 'grey')], c[33] + 0.5)],
                                                 t_in=c[33] + 0.1, title='两家打起了官司')], at=3.0)
    t, t2 = WT('L035', '二〇二六年') - 0.1, WT('L035', '还要赔偿') - 0.1
    foot('mk_contract', c[34], t, comps=[H('断断续续，打了快四年', S('L035') + 0.1, y=820, size=88)])
    foot('cm_rcj_air', t, t2, comps=[H('2026 年 8 月，伦敦：希音败诉', WT('L035', '伦敦'), y=820, size=84)])
    foot('cm_rcj', t2, c[35], comps=[Chips([('要赔偿对方', t2 + 0.1, 'red'), ('希音并不认同', WT('L035', '希音并不'))], y=820, size=60)])
    t, t2 = WT('L036', '希音不再') - 0.1, WT('L036', '据财新') - 0.1
    foot('cv_tablet_shop', c[35], t, comps=[H('官司之外，生意也变了样', c[35] + 0.4, y=820, size=88)])
    info('mk_tape_box', t, t2, [H('回到 2023 年', t + 0.05, y=330, size=88), Chips([('自己卖衣服', t + 0.05), ('别的商家也进来卖', WT('L036', '别的'), 'yellow')], y=520, size=84, plus=True)])
    foot('mk_glasses_screen', t2, c[36], comps=[H('这一步，是被对手逼出来的', WT('L036', '是被') - 0.1, y=800, size=88), H('据财新报道', t2 + 0.2, y=890, size=34, **W)])
    t = WT('L037', '可别人') - 0.1
    foot('mk_tape_box', c[36], t, comps=[P(WT('L037', '四十七亿') - 0.2, '47', '亿美元', '2025 年 · 平台服务收入')])
    foot('mk_parcel_clerk', t, c[37], comps=[H('别人的货，没那么好管', t + 0.2, y=820, size=92)])

    # ================================================================ 05 上不了的市
    t, t2 = WT('L039', '还有议员') - 0.1, WT('L039', '到了第二年') - 0.1
    foot('cv_nyse', c[37], c[38], comps=[H('同样是 2023 年，想去纽约上市', WT('L038', '希音'), y=820, size=92)])
    foot('mk_paperwork', c[38], t, comps=[H('监管那一关，迟迟过不去', WT('L039', '监管'), y=820, size=92)])
    foot('cv_nyse', t, t2, at=8.0, comps=[H('还有议员出面阻拦', t + 0.1, y=820, size=96, **W)])
    foot('cv_soho', t2, c[39], comps=[H('2024 年，转去伦敦', WT('L039', '伦敦') - 0.5, y=820, size=110)])
    foot('mk_phone_hands', c[39], c[40], comps=[H('低调，成了一个问题', WT('L040', '低调'), y=820, size=96)])
    t = WT('L041', '他和一群') - 0.1
    foot('cv_elev_solo', c[40], t, comps=[tag('电梯画面为示意', c[40] + 0.2), H('《华尔街日报》的一段报道', S('L041') - 0.05, y=820, size=84, **W)])
    info('cv_elev_solo', t, c[41], [LiftCrowd((2, '创始人 许仰天', 'red'), WT('L041', '竟没有') - 0.1, t_close=WT('L041', '竟没有') + 0.6, t_in=t, x=720),
                                    H('没有人', WT('L041', '竟没有') - 0.1, x=1560, y=430, size=96), H('注意到他', WT('L041', '竟没有') + 0.1, x=1560, y=550, size=96),
                                    H('《华尔街日报》2023 年 12 月', WT('L041', '竟没有') + 0.3, x=1560, y=650, size=32, **W)], dark=0.36)
    info('mk_london_city', c[41], c[42], [TwoSides([('他不露面', 'cream', [('怕招来更多审视', WT('L042', '招来') - 0.2)], WT('L042', '他不露面')), ('结果', 'red', [('外界知道得太少', WT('L042', '外界') + 0.2), ('反而加重了疑虑', WT('L042', '反而') - 0.1)], WT('L042', '可路透社'))],
                                                   t_in=c[41] + 0.1, h=300, size=60, note='知情人说法和路透社 2026 年 7 月报道')], at=2.0)
    foot('mk_london_city', c[42], c[43], comps=[Chips([('英国监管：点了头', WT('L043', '英国')), ('中国批准：没等到', WT('L043', '中国') - 0.1)], y=820, size=60)])

    # ================================================================ 06 海外的账单
    foot('mk_arc_night', c[43], c[44], comps=[H('罚单，先来了', WT('L044', '罚单') - 0.1, y=800, size=130, color='red')])
    t, t2 = WT('L045', '先是'), WT('L045', '这一笔') - 0.1
    foot('mk_eiffel', c[44], t, comps=[H('2025 年，法国罚了它两次', WT('L045', '法国'), y=820, size=92)])
    info('mk_eiffel', t, c[45], [Columns([('', [('先抬价、再打折', 40, 'yellow', WT('L045', '四千万') - 0.2, '4,000 万欧元'), ('获取用户同意不合规', 150, 'red', WT('L045', '一亿五千') - 0.2, '1.5 亿欧元')], 165)],
                                         title='法国 2025 年的两张罚单', w=1240, bar=240, h=450, y=520, t_in=t, caption='希音招股书'), tag('第二笔：希音还在上诉', t2 + 0.1)], at=6.0)
    t, t2, t3 = WT('L046', '顾客排队') - 0.1, WT('L046', '抗议') - 0.1, WT('L046', '同一天') - 0.1
    foot('cm_bhv', c[45], t, comps=[tag('巴黎市政厅百货 BHV', c[45] + 0.2), H('2025 年 11 月，在百年百货里开店', WT('L046', '百年') - 0.2, y=820, size=78)])
    foot('shein_warsaw_line', t, t2, comps=[tag('资料画面：希音在华沙的门店', t + 0.05), H('排队几个小时', WT('L046', '排队') - 0.1, y=820, size=100)])
    foot('cm_bhv', t2, t3, at=4.4, comps=[H('抗议的人，就在外面', t2 + 0.1, y=820, size=92)])
    foot('cv_parisstreet', t3, c[46], comps=[H('法国政府：暂停它的网站', WT('L046', '暂停') - 0.3, y=820, size=92, color='red')])
    t, t2 = WT('L047', '希音马上') - 0.1, WT('L047', '后来') - 0.1
    foot('cv_scrollman', c[46], t, comps=[H('起因：平台商家的违规商品', WT('L047', '平台上'), y=820, size=84)])
    foot('cv_type1', t, t2, comps=[Chips([('下架商品', WT('L047', '下架')), ('封掉商家', WT('L047', '封掉'))], y=820, size=64)])
    foot('cv_parismetro', t2, c[47], comps=[H('法院两次驳回，网站保住', WT('L047', '两次') - 0.1, y=820, size=88)])
    t = WT('L048', '只过了') - 0.1
    foot('mk_paris_street', c[47], t, comps=[H('店，却没站稳', WT('L048', '店却'), y=820, size=110)])
    foot('cm_bhv', t, c[48], at=4.4, comps=[H('7 个月后：要结束合作', WT('L048', '七个月') - 0.1, y=820, size=92, color='red')])
    t = WT('L049', '查它怎么') - 0.1
    foot('berlaymont_a', c[48], t, comps=[H('2026 年 2 月，欧盟正式立案', WT('L049', '欧盟'), y=820, size=88)])
    foot('berlaymont_b', t, c[49], comps=[Chips([('怎么防违规商品', t + 0.1), ('会不会让人上瘾', WT('L049', '上瘾') - 0.4)], y=820, size=60)])
    t = WT('L050', '目前') - 0.2
    ta = WT('L050', '大约是') - 0.5
    tm = WT('L050', '拿二〇二五') - 0.1
    foot('berlaymont_a', c[49], tm, comps=[H('最高，罚全年营业额的 6%', WT('L050', '全年营业额') - 0.1, y=820, size=92)])
    foot('mk_dollars_rot', tm, ta, comps=[H('拿 2025 年的营收来算', tm + 0.1, y=820, size=84, **W)])
    info('berlaymont_b', ta, t, [BarChart('一旦认定违规，最高能罚多少（亿美元）', [('营业额的 6%', 25.1, 'red', WT('L050', '二十五亿') - 0.3, '约 25', ta + 0.1), ('全年经营利润', 17.1, 'white', WT('L050', '它一整年') - 0.1, '约 17')],
                                               lo=0, hi=31, y=520, w=1440, label_w=330, row_h=165, t_in=c[49] + 0.1, caption='法定上限，不是预测 · 按 2025 年营收 418 亿美元计算')], at=3.0)
    foot('cv_seine', t, c[50], at=2.0, comps=[H('目前，还没有结论', t + 0.15, y=820, size=100, **W)])
    t = WT('L051', '衣服按件') - 0.1
    foot('cm_assemblee', c[50], t, comps=[H('6 月，法国通过超快时尚法', WT('L051', '法国'), y=820, size=88)])
    foot('st_hk_interior', t, c[51], comps=[tag('资料画面：香港一家服装店', t + 0.1), P(WT('L051', '最高可以') - 0.1, '最高 50%', '', '按件加收 · 占税前价格', scale=1.1)])
    t = WT('L052', '而希音') - 0.1
    foot('mk_ringlight', c[51], t, comps=[H('打算禁止网红带货', WT('L052', '禁止'), y=820, size=96)])
    foot('mk_shoot_wide', t, c[52], comps=[H('希音，正是靠网红起家的', WT('L052', '正是') - 0.1, y=820, size=88)])
    t = WT('L053', '正是希音') - 0.2
    foot('cv_seine', c[52], t, at=8.0, comps=[H('2026 年 9 月 1 日', WT('L053', '九月') - 0.3, y=820, size=120)])
    info('hkex_forum_night', t, c[53], [GongStage([(*MGR, t, 'yellow'), (*BOSS, t, 'red')], strike=[WT('L053', '敲锣')], t_in=t), H('同一天', t + 0.2, x=1480, y=300, size=72, **W), H('香港敲锣', t + 0.4, x=1480, y=410, size=92)], dark=0.36)
    t, t2 = WT('L054', '在发货') - 0.1, WT('L054', '希音同意') - 0.15
    foot('cm_ftc', c[53], t, comps=[tag('美国联邦贸易委员会', WT('L054', '联邦') - 0.1), H('2026 年 11 月，美国也来了一笔', WT('L054', '美国') - 0.1, y=820, size=88)])
    info('mk_fabric_white', t, t2, [H('指控：在这些方面误导消费者', t + 0.05, y=330, size=60, **W), Chips([('发货时间', WT('L054', '发货') - 0.05), ('商品评价', WT('L054', '商品评价') - 0.05)], y=520, size=96)], dark=0.30)
    foot('mk_dollar_hand', t2, c[54], comps=[P(WT('L054', '一亿') - 0.2, '1', '亿美元', '同意付款和解'), H('不承认有责任', WT('L054', '不承认'), y=830, size=80, **W)])

    # ================================================================ 07 一百块去哪了
    t, t2 = WT('L055', '那希音的') - 0.1, WT('L055', '我们把') - 0.1
    foot('mk_wallet', c[54], t, comps=[Chips([('罚款', WT('L055', '罚款')), ('关税', WT('L055', '关税')), ('抢客人', WT('L055', '抢客人'))], y=820, size=64)])
    foot('mk_coins', t, t2, comps=[H('利润，到底有多厚？', t + 0.2, y=820, size=100)])
    bar_in = WT('L055', '缩成') - 0.3
    p1, p2, p3, p4, p5 = WT('L056', '三十二') - 0.15, WT('L057', '将近') - 0.1, WT('L058', '十五块') - 0.3, WT('L059', '三块多') - 0.2, WT('L059', '经营利润') - 0.1
    foot('mk_dollars_flip', t2, c[55], comps=[P(bar_in, '¥100', '', '2025 年的营收，缩成', x=960, y=420, scale=1.3)])
    overlays.append(StackBar('希音 2025 年 · 每 ¥100 营收（招股书，集团整体，含平台业务）', [('货本', 32.1, 'cream', p1), ('仓储、运输、关税', 45.6, 'grey', p2), ('广告推广', 14.8, 'yellow', p3), ('技术管理', 3.4, ('white', 0.7), p4), ('经营利润', 4.1, 'green', p5)],
                             x=960, y=708, w=1560, h=84, fmt='¥{:.1f}', t_in=c[55] + 0.05, out=c[59] - 0.3, val_size=42, name_size=32, panel=(440, 868)))
    t = WT('L056', '光是') - 0.1
    foot('fa_cutting', c[55], t, at=0.0); foot('mk_factory_night', t, c[56], at=2.0, comps=[P(WT('L056', '七千五百') - 0.2, '7,500 多', '家', '代工厂', x=1500, y=330, scale=0.85)])
    t = WT('L057', '也就是') - 0.1
    foot('mk_unload', c[56], t, at=2.0); foot('mk_door_delivery', t, c[57])
    foot('mk_shoot_wide', c[57], c[58], at=6.0); foot('mk_office_night', c[58], c[59], comps=[H('最后，只剩 ¥4', WT('L059', '最后剩下') - 0.05, x=1170, y=290, size=132, color='green')])
    t = WT('L060', '希音的营收') - 0.2
    foot('mk_phone_sofa2', c[59], t, comps=[H('对手来了，广告涨得最快', S('L060') + 0.1, y=820, size=88)])
    info('mk_phone_sofa2', t, c[60], [BarChart('2023 → 2025 年，涨了多少', [('营收', 30.4, 'white', WT('L060', '三成') - 0.4, '+30%', WT('L060', '希音的营收')), ('广告和推广', 79.3, 'red', WT('L060', '将近八成') - 0.2, '+79%', WT('L060', '广告和推广'))],
                                                 lo=0, hi=100, y=520, w=1440, label_w=300, row_h=165, t_in=t, caption='招股书 · 按两年的全年数计算')], at=2.0)
    t = WT('L061', '更多的钱') - 0.1
    foot('mk_sew_needle2', c[60], t, at=3.0, comps=[H('做衣服，只花掉三分之一', WT('L061', '只花掉') - 0.2, y=820, size=88)])
    foot('mk_deliver_woman', t, c[61], comps=[H('更多的钱：找客人 + 送衣服', t + 0.2, y=820, size=88)])

    # ================================================================ 08 猜错的代价
    demo(WT('L062', '示例账'), c[65])
    t = WT('L062', '我们算') - 0.1
    foot('xc_cutter', c[61], t - 1.9, comps=[H('钱这么紧……', S('L062') + 0.05, y=820, size=92, **W)])
    foot('xc_wide', t - 1.9, t, at=1.6, comps=[H('为什么还要一百件一百件做？', t - 1.8, y=820, size=84)])
    foot('st_ribbed_stack', t, c[62], comps=[P(WT('L062', '每件衣服') - 0.1, 30, '', '假设：每件衣服的成本', prefix='¥')])
    e1 = [(k, WT('L064', '错一款') - 0.1) for k in (15,)]; tg = WT('L065', '它买的') - 0.15     # 对比图停到“九万对三千”说完
    overlays.append(StyleGrid(('老办法：1 个款式', S('L063') - 0.2, '3,000 件 × ¥30', WT('L063', '三千件') - 0.1), ('希音：30 个款式', WT('L064', '拆成') - 0.2, '每款 100 件 × ¥30', WT('L064', '每款') - 0.1), WT('L064', '拆成'),
                              WT('L063', '没人买'), e1, loss_l=('没人买：押错 ¥90,000', WT('L063', '没人买') + 0.2), loss_r=('错一款：押错 ¥3,000', WT('L064', '只押错') - 0.1), t_in=c[62] + 0.05, out=tg - 0.3, x=925, y=520))
    info('cv_wh_shelves', c[62], c[63], dark=0.30, at=4.0); info('cv_wh_shelves', c[63], tg, dark=0.30, at=4.0)
    info('xc_table', tg, c[65], [H('它买的不是便宜', tg + 0.1, y=380, size=84, **W), TitleCard('是「允许自己猜错」', WT('L065', '是允许') - 0.1, y=560, size=110)], dark=0.34)
    t = WT('L066', '大约一半') - 0.1
    foot('mk_designer_desk', c[65], t, comps=[tag('《晚点》拿到的商业计划书 · 2018 年', WT('L066', '商业计划书') - 0.2)])
    info('mk_designer_desk', t, c[66], [DotMatrix((10, 10), [(100, t, ('white')), (60, WT('L066', '滞销') - 0.2, 'red'), (50, WT('L066', '爆款') - 0.6, 'yellow')], x=560, y=520, r=20, gap=58, order='bt', t_in=t),
                                        H('每 100 个款式', t + 0.15, x=1330, y=300, size=58, **W), H('约一半：爆款', WT('L066', '爆款') - 0.4, x=1330, y=440, size=88), H('滞销：约一成', WT('L066', '滞销') - 0.1, x=1330, y=590, size=76, color='red')], at=5.0)
    t, t2 = WT('L067', '番禺有') - 0.1, WT('L067', '他以前') - 0.1
    foot('fa_fabric_roll', c[66], t, comps=[H('工厂，也得算得过来', S('L067') + 0.05, y=820, size=88)])
    info('fa_fabric_roll', t, t2, [H('番禺 · 一位工厂老板', t + 0.1, y=325, size=72, **W), TitleCard('老吴（化名）', WT('L067', '老吴') - 0.1, sub='《财经》2024 年 5 月报道', t_sub=WT('L067', '这是化名'), size=150, sub_color='white')], kind='title', dark=0.36)
    foot('mk_glasses_screen', t2, c[67], at=6.0, comps=[H('嫌利润率，只有批发单的一半', WT('L067', '嫌') , y=820, size=84)])
    t, t2 = WT('L068', '也是那一年') - 0.1, WT('L068', '因为希音') - 0.1
    foot('cv_wh_shelves', c[67], c[67] + 2.4, comps=[H('2023 年，被骗了几万件衣服', S('L068') + 0.3, y=820, size=88)])
    foot('mk_wallet', c[67] + 2.4, t, at=6.0, comps=[H('货款，一分钱没拿到', WT('L068', '一分钱') - 0.3, y=820, size=96, color='red')])
    foot('mk_seal_box', t, t2, comps=[H('也是那年，开始给希音供货', t + 0.15, y=820, size=84)])
    foot('mk_receive_parcel', t2, c[68], comps=[H('“靠谱”', t2 + 0.15, y=800, size=140)])
    demo(S('L069'), WT('L071', '也就不难'))
    t = WT('L071', '也就不难') - 0.2
    tb = WT('L071', '批发单') - 0.6
    info('xc_stock', c[68], tb, [CompareTable(['国内批发单', '希音的单'], [
        ('每月出货', [('¥100 万', WT('L069', '每个月') - 0.3), ('¥100 万', WT('L070', '希音') )], c[68] + 0.2),
        ('毛利', [('两成', WT('L069', '赚两成') - 0.1), ('一成', WT('L070', '一成') - 0.2)], WT('L069', '批发单')),
        ('货款多久到', [('3 个月', WT('L069', '拖三个月') - 0.1), ('约半个月', WT('L070', '半个月') - 0.2)], WT('L069', '货款')),
        ('外面压着', [('¥300 万', WT('L069', '三百万') - 0.2, 'red'), ('¥50 万', WT('L070', '五十万') - 0.2, 'green')], WT('L069', '外面总有'))], y=530, w=1500, row_h=122, fs=1.25, t_in=c[68] + 0.1, title='工厂的账：同样出货 ¥100 万')], dark=0.32)
    info('xc_stock', tb, t, [BarChart('压在外面的每 ¥1，一年换回多少毛利', [('国内批发单', 0.8, 'white', WT('L071', '八毛') - 0.2, '¥0.8', WT('L071', '批发单')), ('希音的单', 2.4, 'yellow', WT('L071', '两块四') - 0.2, '¥2.4', WT('L071', '希音的单'))],
                                           lo=0, hi=3.0, y=490, w=1440, label_w=300, row_h=165, t_in=tb, caption='20% × 12 ÷ 3；10% × 12 ÷ 0.5'), H('整整 3 倍', WT('L071', '整整'), y=810, size=96)], dark=0.32)
    foot('mk_trucks', t, c[71], at=6.0, comps=[H('难怪，当年肯跟着他搬家', t + 0.3, y=820, size=88)])

    # ================================================================ 09 快钱的账
    foot('mk_courier_dolly', c[71], c[72], comps=[H('钱回来得快', WT('L072', '钱回来') - 0.1, y=820, size=110)])
    t = WT('L073', '一百块') - 0.1
    foot('st_sz_women', c[72], t, comps=[tag('迅销：优衣库的母公司', WT('L073', '迅销') - 0.2)])
    info('st_teestack', t, c[73], [Columns([('', [('迅销', 18, 'white', WT('L073', '十八块') - 0.2, '¥18'), ('希音', 4.1, 'yellow', WT('L073', '只有四块') - 0.2, '¥4')], 20.5)], title='每 ¥100 营业额，剩下多少经营利润', w=1100, bar=190, h=440, t_in=t, caption='两家公司年报、招股书')])
    info('cv_wh_put', c[73], c[74], [BarChart('一批货，多少天周转一次', [('迅销', 116, 'white', WT('L074', '一百一十六') - 0.2, '约 116 天', WT('L074', '迅销')), ('希音', 37.5, 'yellow', WT('L074', '三十八天') - 0.3, '约 38 天', WT('L074', '希音只要') - 0.1)],
                                                lo=0, hi=150, y=520, w=1440, label_w=220, row_h=165, t_in=c[73] + 0.05, caption='平均存货 ÷ 营业成本 × 365 · 同一公式计算')])
    info('cv_wh_put', c[74], c[75], [TurnRings([('迅销', 3.1, 'white', WT('L075', '三次') - 0.2, '3 次'), ('希音', 9.7, 'yellow', WT('L075', '希音能') - 0.1, '近 10 次')], t_in=c[74], y=530, title='同样一块钱的货，一年转几次', sec=14)], at=5.0)
    t = WT('L076', '这是粗算') - 0.2
    tb = WT('L076', '迅销') - 0.6
    info('st_ribbed_stack', c[75], tb, [TitleCard('赚得「少」 × 转得「快」', c[75] + 0.1, sub='两样合起来算', t_sub=WT('L076', '每压') - 0.1, size=130, sub_color='white')], kind='title', dark=0.36)
    info('st_ribbed_stack', tb, t, [BarChart('每压 ¥1 的货，一年换回多少经营利润', [('迅销', 1.27, 'white', WT('L076', '一块二毛七') - 0.2, '¥1.27', WT('L076', '迅销')), ('希音', 1.24, 'yellow', WT('L076', '一块二毛四') - 0.2, '¥1.24', WT('L076', '希音是') - 0.1)],
                                                   lo=0, hi=1.7, y=480, w=1440, label_w=220, row_h=165, t_in=tb, caption='粗算：经营利润 ÷ 平均存货'), H('几乎打平', WT('L076', '几乎') - 0.1, y=800, size=96)])
    foot('st_tops', t, c[76], comps=[H('粗算；希音的利润里，还包括平台业务', t + 0.1, y=830, size=60, **W)])
    t = WT('L077', '一件赚') - 0.2
    foot('cv_rack_pink', c[76], t, at=6.0, comps=[H('希音，怎么赚钱？', WT('L077', '希音') - 0.2, y=820, size=104, **W)])
    info('cv_wh_pick', t, c[77], [TitleCard('赚得「很少」，转得「很快」', WT('L077', '一件赚') , sub='押在货上的同一块钱，一年转将近 10 次', t_sub=WT('L077', '同一块钱'), size=120, sub_color='white')], dark=0.34)
    info('hkex_forum_night', c[77], c[78], [GongStage([(*MGR, WT('L078', '仓储经理') - 0.1, 'yellow')], strike=[WT('L078', '敲锣')], t_in=c[77]), H('他守着的', WT('L078', '守着') - 0.1, x=1480, y=300, size=64, **W), H('“快”', WT('L078', '快') - 0.3, x=1480, y=420, size=130)], dark=0.36)
    t, t2, t3 = WT('L079', '《财经》记者') - 0.1, WT('L079', '早上八点') - 0.1, WT('L079', '希音说') - 0.1
    foot('mk_sew_needle2', c[78], t, at=5.6, comps=[H('快，也有人在付出代价', S('L079') + 0.05, y=820, size=96)])
    foot('panyu_ave', t, t2, comps=[tag('广州 · 番禺', t + 0.1), H('《财经》记者，去过番禺南村', WT('L079', '去过') - 0.2, y=820, size=88)])
    info('mk_night_traffic', t2, t3, [TwoSides([('早上 8:00', 'cream', [('工厂开始运转', WT('L079', '工厂') - 0.1)], t2 + 0.1), ('夜里 10:30', 'yellow', [('一位工人，才刚下班', WT('L079', '一位工人') - 0.1)], WT('L079', '夜里') - 0.1)],
                                                  t_in=t2 + 0.05, h=300, size=60, note='《财经》2024 年 5 月报道')], at=6.0, dark=0.6)
    foot('mk_desk_overhead', t3, c[79], at=6.0, comps=[H('希音：要求供应商，遵守当地工资和工时规定', WT('L079', '它要求'), y=820, size=64, **W)])

    # ================================================================ 10 消失的七成
    foot('mk_courier_stack', c[79], c[80], comps=[H('¥4 太薄，经不起再多收一笔', WT('L080', '四块钱') - 0.1, y=820, size=88)])
    t = WT('L081', '二〇二五年') - 0.1
    foot('cbp_jfk_imf', c[80], t, comps=[P(WT('L081', '八百美元') - 0.1, '$800', '以下', '从中国寄到美国，不交关税')])
    foot('mk_cranes', t, c[81], comps=[H('2025 年 5 月，这条路关上了', t + 0.2, y=820, size=88, color='red')])
    t = WT('L082', '先按') - 0.1
    foot('berlaymont_b', c[81], t, at=1.0, comps=[H('2026 年 7 月，欧盟也收了', WT('L082', '欧盟'), y=820, size=88)])
    foot('mk_unload', t, c[82], at=9.0, comps=[P(WT('L082', '三欧元') - 0.4, '€3', '', '小包裹 · 每类商品')])
    t = WT('L083', '这一年') - 0.1
    foot('mk_cafe_phone', c[82], t, comps=[Chips([('涨价', WT('L083', '涨价') - 0.1), ('需求回落', WT('L083', '需求') - 0.1, 'red')], y=820, size=72, arrows=True)])
    info('mk_cafe_phone', t, c[83], [Columns([('', [('2025 年第三季度', 41.13, 'white', t + 0.3, '41.1'), ('2026 年第三季度', 29.77, 'red', WT('L083', '少了') - 0.2, '29.8')], 48)], title='希音在欧洲的营收（亿美元）', w=1100, bar=200, h=430, t_in=t,
                                              arrow=[(0, '−28%', 'red', WT('L083', '百分之') - 0.1)], caption='第三季度业绩公告')], at=5.0)
    t, t2 = WT('L084', '整个公司') - 0.1, WT('L084', '不过') - 0.1
    foot('mk_grandcentral', c[83], t, comps=[H('美国的订单，重新开始增长', WT('L084', '订单'), y=820, size=84)])
    ta = WT('L084', '第二季度') - 0.5
    foot('cv_wh_pick', t, ta, at=5.0, comps=[H('整个公司的利润呢？', t + 0.2, y=820, size=92)])
    info('cv_wh_pick', ta, t2, [Columns([('', [('第二季度', 2.1, 'white', WT('L084', '两块') - 0.2, '¥2'), ('第三季度', 7.2, 'green', WT('L084', '七块') - 0.3, '¥7')], 8.4)], title='2026 年 · 每 ¥100 营收的经营利润', w=1100, bar=190, h=430, t_in=ta, caption='业绩公告，未经审计')])
    foot('cv_usd50', t2, c[84], comps=[H('里面有一部分，是退回来的关税', t2 + 0.2, y=820, size=80, **W)])
    foot('cv_pcnight', c[84], c[85], comps=[H('那消失的七成', WT('L085', '消失') - 0.1, y=820, size=120)])
    info('cv_manhattan', c[85], c[86], [Columns([('一年的营收', [('2022', 22.75, 'white', WT('L086', '希音一年') - 0.1, '近 230'), ('2025', 41.85, 'green', WT('L086', '四百二十') - 0.3, '近 420')], 48),
                                                 ('值多少钱', [('2022', 98.2, 'white', WT('L086', '近一千亿') - 0.2, '近 1000'), ('上市时', 26.4, 'red', WT('L086', '两百六十') - 0.3, '260 多')], 112)],
                                                title='希音 · 亿美元', w=1500, bar=130, t_in=c[85], arrow=[(0, '+84%', 'green', WT('L086', '八成多') - 0.1), (1, '−73%', 'red', WT('L086', '两百六十') + 0.5)])], at=5.0, dark=0.36)
    t, t2 = WT('L087', '后一个') - 0.1, WT('L087', '口径') - 0.1
    foot('mk_contract', c[86], t, at=4.0, comps=[H('前一个：私下谈的价', S('L087') + 0.2, y=820, size=88)])
    foot('hkex_sign', t, t2, comps=[H('后一个：公开发行的价', t + 0.2, y=820, size=88)])
    info('hkex_sign', t2, c[87], [H('口径不完全一样，但方向很清楚', t2 + 0.1, y=350, size=54, **W), TitleCard('生意「变大」了，价钱「变小」了', WT('L087', '生意变大') - 0.1, y=560, size=104)], dark=0.34)
    t = WT('L088', '四成多') - 0.9
    foot('cv_crossing', c[87], t, at=3.0, comps=[H('投资人买的，是以后', WT('L088', '买的') - 0.1, y=820, size=100)])
    info('cv_crossing', t, c[88], [Columns([('', [('2023 年', 41.1, 'green', WT('L088', '四成多') - 0.3, '+41%'), ('2025 年', 8.0, 'yellow', WT('L088', '百分之八') - 0.2, '+8%'), ('2026 年一季度', 1.1, 'red', WT('L088', '只剩') - 0.2, '+1%')], 48)],
                                           title='希音的营收，比上一年同期涨了多少', w=1300, bar=170, h=450, y=520, t_in=t, caption='招股书')], at=6.0)

    # ================================================================ 11 四盏灯
    N4 = ('护城河', '定价权', '资本回报', '现金流')
    R4 = [('yellow', '又快又准，难学；可工厂随时能接别家的单'), ('red', '一涨价，客人就少买'), ('yellow', '压的货少；赚多少，不稳定'), ('green', '先收客人的钱，后付供应商的钱')]
    LT = [WT('L090', '黄灯'), WT('L091', '红灯'), WT('L092', '黄灯'), WT('L093', '绿灯')]
    lamp = lambda k, now: VerdictCard([(N4[i], R4[i][0], R4[i][1] if i <= k else '', (LT[i] - 0.1 if i == k else now - 1) if i <= k else NEVER) for i in range(4)], title='给希音，亮四盏灯', y=520, w=1560, row_h=138, t_in=now, fs=1.25)
    t = WT('L089', '给希音') - 0.2
    foot('brk_2025', c[88], t, comps=[tag('巴菲特和芒格看生意的办法', WT('L089', '巴菲特') - 0.1)])
    ta = t; t, t2 = WT('L090', '又快又准') - 0.1, WT('L090', '可标准') - 0.1
    info('brk_2025', ta, t, [lamp(0, ta)], dark=0.36)                  # 灯牌从“四盏灯”一直挂到第一盏亮，不闪断
    foot('xc_cut_red', t, t + 2.05, comps=[H('10 年攒下来的功夫', t + 0.1, y=820, size=92)])
    foot('xc_table', t + 2.05, t2, at=0.8, comps=[H('10 年攒下来的功夫', t + 0.1, y=820, size=92)])
    foot('mk_contract', t2, c[90], at=5.0, comps=[H('合同里，没有独家条款', WT('L090', '没有独家') - 0.1, y=820, size=92)])
    t = WT('L091', '欧洲') - 0.1
    info('cv_sale50', c[90], t, [lamp(1, c[90])], dark=0.36)
    foot('cv_sale50', t, c[91], at=3.0, comps=[Chips([('一涨价', WT('L091', '它一涨价')), ('客人就少买', WT('L091', '客人就') - 0.1, 'red')], y=820, size=72, arrows=True)])
    t = WT('L092', '分别') - 0.3
    info('mk_coins', c[91], t, [lamp(2, c[91])], dark=0.36)
    info('mk_coins', t, c[92], [Columns([('', [('2023 年', 4.3, 'white', WT('L092', '四块三') - 0.2, '¥4.3'), ('2024 年', 2.5, 'red', WT('L092', '两块五') - 0.2, '¥2.5'), ('2025 年', 4.1, 'white', WT('L092', '四块一') - 0.2, '¥4.1')], 5.0)],
                                       title='每 ¥100 营收，剩下多少经营利润', w=1300, bar=170, h=430, t_in=t, caption='招股书')], at=4.0)
    t, t2 = WT('L093', '供应商') - 0.1, WT('L093', '二十八亿') - 0.9
    info('mk_card_pay', c[92], t, [lamp(3, c[92])], dark=0.36)
    foot('mk_warehouse', t, t2, comps=[P(WT('L093', '三十四天') - 0.2, '34', '天', '供应商的钱，平均付款时间')])
    info('mk_count_cash', t2, c[93], [Columns([('', [('经营带来的现金', 28.4, 'green', WT('L093', '二十八亿') - 0.2, '28 亿'), ('添置设备', 2.2, 'white', WT('L093', '添置设备') + 0.1, '2 亿多')], 33)], title='2025 年（美元）', w=1100, bar=200, h=430, t_in=t2, caption='招股书')], at=8.0)

    # ================================================================ 12 哪一类生意
    t = WT('L094', '先说') - 0.1
    foot('cv_elev_dark', c[93], t, comps=[H('到底是一门什么样的生意？', WT('L094', '到底') - 0.1, y=820, size=92)])
    foot('mk_shopbags', t, c[94], comps=[H('先说，它不是什么', t + 0.1, y=820, size=100)])
    t = WT('L095', '希音的客人') - 0.1
    foot('cv_fold_shop', c[94], t, comps=[H('不是靠品牌：贵一点，客人也认', WT('L095', '靠品牌', 1) - 0.1, y=820, size=80)])
    foot('shein_popup2', t, c[95], comps=[H('希音的客人，冲着便宜和新鲜', t + 0.2, y=820, size=84)])
    t = WT('L096', '将近八十九') - 0.6
    foot('mk_couple_laptop', c[95], t, comps=[H('也不主要是平台', S('L096') + 0.1, y=820, size=100)])
    info('mk_couple_laptop', t, c[96], [StackBar('2025 年 · 每 ¥100 营收从哪来', [('自己卖货', 88.7, 'yellow', WT('L096', '八十九') - 0.2), ('平台服务', 11.3, 'grey', WT('L096', '自己卖货') + 0.3)], y=520, w=1480, h=130, fmt='¥{:.1f}', t_in=t, note='招股书', val_size=64, name_size=38)], at=4.0)
    t = WT('L097', '找工厂') - 0.1
    foot('shein_warsaw_store', c[96], t, at=2.0, comps=[H('说到底，一家零售商', WT('L097', '零售商') - 0.4, y=820, size=100)])
    info('cv_wh_put', t, c[97], [CrossSection([('便宜地做', '找工厂', WT('L097', '找工厂')), ('飞快地卖', '卖给全世界', WT('L097', '飞快')), ('薄薄一层', '每次的利润', WT('L097', '每次') - 0.1), ('转很多次', '一年又一年', WT('L097', '再靠') - 0.1)], title='希音这门生意', t_in=t, w=1680, box_h=190, fs=1.3, caption=' ')], at=2.0)
    t = WT('L098', '伟大的') - 0.3
    foot('buffett_ku', c[97], t, comps=[tag('巴菲特 · 2007 年致股东信', WT('L098', '二〇〇七') - 0.1)])
    info('buffett_ku', t, c[98], [Checklist([('伟大的', WT('L098', '伟大的') - 0.1, 'green'), ('不错的', WT('L098', '不错的') - 0.1, 'yellow'), ('糟糕的', WT('L098', '糟糕的') - 0.1, 'red')], title='生意分三种', y=560, size=92, gap=160, t_in=t)], dark=0.34)
    t, t2 = WT('L099', '三十五年') - 0.1, WT('L099', '它能') - 0.1
    foot('cm_sees_shop', c[98], t, comps=[H('伟大的：喜诗糖果', S('L099') + 0.1, y=820, size=96)])
    info('cm_sees_box', t, t2, [Columns([('卖出的糖（重量）', [('1972', 16, 'white', t + 0.2, '1'), ('2007', 31, 'white', WT('L099', '不到一倍') - 0.4, '1.9 倍')], 36), ('销售额', [('1972', 30, 'white', WT('L099', '销售额'), '1'), ('2007', 383, 'green', WT('L099', '十二倍') - 0.2, '12.8 倍')], 440)],
                                        title='喜诗糖果的三十五年', w=1440, bar=130, t_in=t, caption='伯克希尔 2007 年致股东信')], dark=0.40)
    foot('cm_sees_box', t2, c[99], comps=[Chips([('能不断涨价', WT('L099', '不断涨价') - 0.2, 'green'), ('几乎不用再投钱', WT('L099', '几乎') - 0.1, 'green')], y=820, size=64)])
    t = WT('L100', '想长大') - 0.1
    foot('mk_plane_land', c[99], t, at=7.2, comps=[H('糟糕的：航空公司', S('L100') + 0.1, y=820, size=96, color='red')])
    foot('cv_planewin', t, c[100], comps=[Chips([('不停填钱', WT('L100', '不停') - 0.1), ('赚不到什么钱', WT('L100', '赚不到') - 0.3, 'red')], y=820, size=64, arrows=True)])
    t = WT('L101', '光二〇二五') - 0.1
    info('nfm_kc', c[100], t, [CompareTable(['喜诗糖果', '希音', '航空公司'], [
        ('要不停填钱', [('几乎不用', WT('L101', '比不上') + 0.2, 'green'), ('不用很多', WT('L101', '不用填') - 0.1), ('要', WT('L101', '比航空') , 'red')], WT('L101', '比航空') - 0.1),
        ('手里见得到现金', [('✓', WT('L101', '比不上') + 0.3), ('✓', WT('L101', '见到现金') - 0.3), ('×', WT('L101', '见到现金') - 0.3)], WT('L101', '手里')),
        ('能涨价', [('✓', WT('L101', '比不上') + 0.4), ('×', WT('L101', '涨不动') - 0.1), ('—', WT('L101', '涨不动'), 'grey')], WT('L101', '比不上')),], y=530, w=1600, row_h=128, fs=1.25, t_in=c[100] + 0.1, title='希音，在中间')], dark=0.32)
    foot('mk_influencer_cam', t, c[101], comps=[P(WT('L101', '六十多亿') - 0.2, '60 多', '亿美元', '2025 年 · 请客人的钱')])
    t = WT('L102', '必须') - 0.1
    info('mk_night_traffic', c[101], t, [TitleCard('不坏，但「很辛苦」', WT('L102', '不坏') - 0.1, size=150)], kind='title', dark=0.75)
    foot('mk_sew_needle', t, c[102], comps=[H('必须一直跑得快，才有饭吃', t + 0.1, y=820, size=96)])
    info('buffett_selectusa', c[102], c[103], [QuoteCard('With superior management, a company may maintain its status as a low-cost operator for a much longer time, but even then unceasingly faces the possibility of competitive attack.',
                                                         '管理出色的公司，低成本的地位可以守得久得多，但即便如此，也随时可能受到对手的攻击。', *B1991, t_in=c[102] + 0.1, t_zh=c[102] + 1.1, y=530, w=1500)], dark=0.30)

    # ================================================================ 13 倒过来想
    t = WT('L104', '那我们') - 0.1
    foot('munger_2010', c[103], t, comps=[tag('查理·芒格', S('L104') + 0.1), H('难题，要倒过来想', WT('L104', '难题') - 0.1, y=820, size=100)])
    info('munger_2010', t, c[104], [H('先不问它怎么赢', WT('L104', '先不问') - 0.1, y=330, size=72, color='grey'), TitleCard('哪两件事，「不能出错」？', WT('L104', '有哪两件') - 0.1, size=130)], kind='title', dark=0.34)
    t = WT('L105', '周转要是') - 0.1
    foot('cv_wh_shelves', c[104], t, at=8.0, comps=[H('第一件：货不能停', WT('L105', '货不能停') - 0.1, y=800, size=120)])
    k = WT('L105', '一百一十六')
    info('cv_wh_shelves', t, c[105], [SliderGauge('货在仓库里停多少天', 0, 150, [(t, 38), (WT('L105', '拖到') + 0.1, 38), (k + 0.3, 116)], x=960, y=440, w=1400, unit='天', ticks=6, warn=80, t_in=t + 0.05, marks=[(38, '现在 38 天', t + 0.2)], caption='周转越慢，压的钱越多'),
                                      H('压在货上的钱：× 3', WT('L105', '压在货上') + 0.3, y=790, size=110, color='red')], at=8.0)
    t = WT('L106', '按二〇二五') - 0.1
    foot('mk_tokyo_port', c[105], t, comps=[H('第二件：路上不能太贵', WT('L106', '路上不能') - 0.1, y=800, size=120)])
    info('mk_tokyo_port', t, c[106], [LedgerTable('每 ¥100 营收', [('经营利润（2025 年）', 4.1, t + 0.2), ('路上再多花', -4.0, WT('L106', '四块') - 0.2)], total=('还剩', 0.1, WT('L106', '利润就') - 0.1), y=520, w=1000, row_h=108, fmt='¥{:.1f}', t_in=t + 0.05)], at=4.0)
    t, t2 = WT('L107', '路，') - 0.05, WT('L107', '希音的一个') - 0.1
    foot('mk_warehouse', c[106], t, at=6.0, comps=[H('仓库：他管得住', S('L107') + 0.1, y=820, size=104)])
    foot('mk_cranes', t, t2, at=6.0, comps=[H('路：只能去适应', t + 0.05, y=820, size=104, **W)])
    foot('mk_unload', t2, c[107], at=13.0, comps=[Chips([('当地多备些货', WT('L107', '在当地') - 0.1), ('从当地发货', WT('L107', '从当地') - 0.1, 'yellow')], y=820, size=68, arrows=True)])
    t = WT('L108', '既要') - 0.1
    foot('cv_wh_put', c[107], t, comps=[Chips([('货备得越多', WT('L108', '货备得')), ('转得可能越慢', WT('L108', '转得就') - 0.1, 'red')], y=820, size=68, arrows=True)])
    info('mk_trucks', t, c[108], [TwoSides([('离客人近', 'cream', [('当地要多备货', WT('L108', '离客人') + 0.3)], WT('L108', '离客人') - 0.1), ('转得快', 'yellow', [('货不能停太久', WT('L108', '转得快') + 0.3)], WT('L108', '转得快') - 0.1)],
                                           t_in=t + 0.05, y=480, h=290, size=60), H('这个分寸，是它接下来的功课', WT('L108', '这个分寸') - 0.1, y=790, size=76)], at=9.0, dark=0.36)
    t, t2, t3 = WT('L109', '它凭什么') - 0.1, WT('L109', '因为') - 0.1, WT('L109', '而投资人') - 0.1
    foot('hkex_exsq_a', c[108], t, at=2.0, comps=[H('现在，回答开头的问题', S('L109') + 0.1, y=820, size=88, **W)])
    info('cv_nyse', t, t2, [H('凭什么值过近 1000 亿美元？', t + 0.1, y=500, size=100)], dark=0.34)
    foot('xc_table', t2, t2 + 2.6, comps=[H('别人嫌麻烦的一百件', t2 + 0.3, y=820, size=92)])
    foot('cv_wh_pick', t2 + 2.6, t3, at=3.0, comps=[H('做成一台转得飞快的机器', WT('L109', '做成') - 0.1, y=820, size=88)])
    foot('cv_manhattan', t3, c[109], at=1.0, comps=[H('投资人相信：会一直高速长大', t3 + 0.2, y=820, size=84)])
    t, t2 = WT('L110', '因为对手') - 0.1, WT('L110', '增长一慢') - 0.1
    info('cv_nyse', c[109], t, [H('后来，身价为什么少了七成？', S('L110') + 0.1, y=470, size=104), H('近 1000 亿 → 260 多亿美元', S('L110') + 0.5, y=640, size=64, **W)], dark=0.34)
    foot('mk_courier_dolly', t, t2, comps=[Chips([('对手', WT('L110', '对手') - 0.1, 'red'), ('罚单', WT('L110', '罚单') - 0.1, 'red'), ('关税', WT('L110', '关税') - 0.1, 'red')], y=820, size=84)])
    info('mk_dollars_rot', t2, c[110], [DotMatrix((10, 10), [(100, t2, ('grey')), (4, WT('L110', '四块') - 0.2, 'green')], x=560, y=520, r=20, gap=58, order='bt', t_in=t2), H('增长一慢', t2 + 0.1, x=1330, y=420, size=72, **W),
                                         H('投资人重新算账', WT('L110', '投资人') - 0.1, x=1330, y=540, size=72), H('只赚 ¥4，余地不多', WT('L110', '只赚') - 0.1, x=1330, y=660, size=80)])
    t, t2, t3 = WT('L111', '要居安思危') - 0.2, WT('L111', '今天') - 0.1, WT('L111', '就要先') - 0.1
    foot('mk_meeting', c[110], t, comps=[tag('会议画面为示意', c[110] + 0.1), H('2020 年，欢呼声还没起来', S('L111') + 0.1, y=820, size=84, **W)])
    info('mk_meeting', t, t2, [TitleCard('「居安思危」', t + 0.1, size=190)], kind='title', dark=0.32, at=5.0)
    foot('mk_courier_boxes', t2, t3, comps=[H('跑得快的时候', WT('L111', '跑得快') - 0.1, y=820, size=96)])
    foot('parcels_sz', t3, c[111], comps=[H('先想好：慢下来，怎么办', WT('L111', '慢下来') - 0.1, y=820, size=96)])
    t = WT('L112', '撑着它') - 0.1
    info('hkex_forum_night', c[111], t, [GongStage([(*MGR, WT('L112', '仓储经理') - 0.1, 'yellow'), (*BOSS, WT('L112', '创始人') - 0.1, 'red')], strike=[WT('L112', '敲锣')], t_in=c[111])], dark=0.36)
    foot('cv_wh_put', t, c[112], at=4.0, comps=[H('快', WT('L112', '快') - 0.1, y=500, size=300)])
    info('cv_wh_put', c[112], c[113], [TitleCard('靠「周转」活着', WT('L113', '靠周转') - 0.1, size=170), H('不是靠利润活着', WT('L113', '不是') - 0.1, y=690, size=84, **W), H('每 ¥100 只赚 ¥4，货一年转将近 10 次', WT('L113', '不是') + 0.5, y=815, size=50)], kind='title', dark=0.30, at=7.0)
    t = WT('L114', '先问') - 0.1
    foot('cv_scrollman', c[113], t, at=8.0, comps=[H('再看到一门薄利的生意……', WT('L114', '薄利') - 0.3, y=820, size=84, **W)])
    info('mk_door_delivery', t, c[114], [Checklist([('货，要停多久？', WT('L114', '货要')), ('钱，是谁先付？', WT('L114', '钱是')), ('路，由谁说了算？', WT('L114', '路由'))], title='先问三句话', y=560, size=92, gap=165, t_in=t)], dark=0.34)
    foot('mk_receive_parcel', c[114], t_main, at=4.0, comps=[H('本片只拆生意，不构成任何投资建议', S('L115') + 0.1, y=830, size=60, **W)])
    info('hkex_forum_night', t_main, t_end, [
        H('画面　实拍：Coverr、Mixkit（免费许可）；维基共享资源的照片和影片（CC BY / CC BY-SA / CC0 / 公有领域）', t_main + 0.2, y=235, size=28, **W),
        H('CREDITS_1', t_main + 0.2, y=285, size=25, **W), H('CREDITS_2', t_main + 0.2, y=325, size=25, **W), H('完整署名见视频简介或置顶评论', t_main + 0.2, y=370, size=25, **W),
        H('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=440, size=28, **W), H('MUSIC_CREDITS', t_main + 0.5, y=485, size=26, **W),
        H('资料　希音招股书、配发结果公告、2026 年第三季度业绩公告；迅销年报；伯克希尔·哈撒韦 1991、2007 年致股东信；', t_main + 0.8, y=560, size=28, **W),
        H('《晚点 LatePost》《财经》、财新、每日经济新闻、WIRED、路透社、《华尔街日报》、彭博社、美联社、法新社', t_main + 0.8, y=605, size=28, **W),
        H('敲锣合影、会议、夜宵、电梯等画面为示意；工厂、仓库和街景为资料画面，与希音没有对应关系；示例账按假设估算', t_main + 1.1, y=700, size=28, color='grey'), H('旁白由 AI 合成（豆包语音合成） · 本片不构成投资建议', t_main + 0.2, y=765, size=34),
    ], at=3.0, dark=0.36, kind='title')

    chapters = [
        dict(no='00', name='敲锣那天', short='敲锣', beats=[('约160个市场', WT('L004', '一百六十')), ('值多少钱', S('L005')), ('¥100剩¥4', WT('L006', '只有四块')), ('三个问题', S('L007'))]),
        dict(no='01', name='从婚纱开始', short='起家', beats=[('淄博许仰天', S('L009')), ('南京散伙', S('L011')), ('卖婚纱', S('L012')), ('手里没货', S('L013')), ('网红', S('L014')), ('走不动了', S('L015'))]),
        dict(no='02', name='一百件', short='一百件', beats=[('没人接的单', S('L017')), ('小单快反', S('L018')), ('工厂不干', S('L019')), ('马上结账', S('L021')), ('搬到番禺', S('L023'))]),
        dict(no='03', name='爆单', short='爆单', beats=[('居安思危', WT('L025', '我们要')), ('暂停接单', S('L027')), ('开箱视频', S('L028')), ('一亿顾客', S('L029'))]),
        dict(no='04', name='对手来了', short='对手', beats=[('Temu上线', S('L031')), ('花的钱3倍', S('L033')), ('打官司', S('L034')), ('做起平台', S('L036'))]),
        dict(no='05', name='上不了的市', short='上市难', beats=[('纽约', S('L038')), ('转去伦敦', WT('L039', '到了第二年')), ('没人认出他', S('L041')), ('没等到批准', S('L043'))]),
        dict(no='06', name='海外的账单', short='海外账单', beats=[('两张罚单', S('L045')), ('百年百货', S('L046')), ('欧盟立案', S('L049')), ('超快时尚法', S('L051')), ('同一天', S('L053')), ('和解1亿美元', S('L054'))]),
        dict(no='07', name='一百块去哪了', short='一百块', beats=[('缩成¥100', S('L055')), ('货本¥32', S('L056')), ('送货¥46', S('L057')), ('广告¥15', S('L058')), ('剩下¥4', S('L059')), ('广告+79%', S('L060'))]),
        dict(no='08', name='猜错的代价', short='猜错', beats=[('一款三千件', S('L063')), ('三十款', S('L064')), ('允许猜错', S('L065')), ('老吴的账', S('L067')), ('0.8对2.4', S('L071'))]),
        dict(no='09', name='快钱的账', short='快钱', beats=[('¥18对¥4', S('L073')), ('38天', S('L074')), ('一年10次', S('L075')), ('答案', S('L077')), ('谁在付代价', S('L079'))]),
        dict(no='10', name='消失的七成', short='跌七成', beats=[('免税没了', S('L081')), ('欧洲−28%', S('L083')), ('涨了又跌了', S('L086')), ('增长停了', S('L088'))]),
        dict(no='11', name='四盏灯', short='四盏灯', beats=[('护城河', S('L090')), ('定价权', S('L091')), ('资本回报', S('L092')), ('现金流', S('L093'))]),
        dict(no='12', name='哪一类生意', short='哪类生意', beats=[('不是品牌', S('L095')), ('不是平台', S('L096')), ('是零售商', S('L097')), ('三种生意', S('L098')), ('很辛苦', S('L102')), ('巴菲特1991', S('L103'))]),
        dict(no='13', name='倒过来想', short='倒过来想', beats=[('两件事', S('L104')), ('货不能停', S('L105')), ('路不能贵', S('L106')), ('分寸', S('L108')), ('回答', S('L109')), ('居安思危', S('L111')), ('靠周转活着', S('L113')), ('三句话', S('L114'))]),
    ]
    starts = [0.0] + [c[k] for k in (8, 16, 24, 30, 37, 43, 54, 61, 71, 79, 88, 93, 103)] + [t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（先画能量曲线、不循环、换曲落在换章上）。Kevin MacLeod（incompetech.com，CC BY 4.0），不与其他各期重复。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    seg = lambda i, **k_: dict(file=MB + MUSIC[i] + '.mp3', credit=cr(MUSIC[i]), **k_)
    energy = [(0, 0.5), (c[7], 0.5), (c[7] + 0.4, 1.5), (c[8] - 0.3, 1.0), (c[8] + 1.0, 0.0), (c[24] - 0.5, 0.0), (S('L026'), 0.0), (S('L028'), 0.5), (c[30], 0.0), (c[37], -0.5), (c[43], 0.5), (S('L047'), -0.5),
              (c[54], 0.0), (S('L062'), -0.5), (c[71], 0.5), (S('L079'), -1.0), (c[79], 0.0), (S('L085'), 0.5), (c[88], 0.0), (c[103], 0.0), (S('L109'), 0.5), (S('L112'), 1.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hit = lambda l, note, d=0.7: dict(t=E(l) + 0.05, kind='drop', dur=d, depth=12.0, note=note)
    hits = [hit('L007', '三个问题'), hit('L025', '居安思危'), hit('L033', '三倍'), hit('L059', '就是那四块'), hit('L065', '允许自己猜错'), hit('L077', '一年转将近十次'), hit('L088', '只剩百分之一'), hit('L102', '才有饭吃'), hit('L108', '接下来的功课'), hit('L113', '靠周转活着', 0.9)]
    cut = [c[8], c[24], c[43], c[54], c[71], c[88], c[103]]
    music = dict(segments=[
        seg(0, at=0.0, src=FIRST[0], until=cut[0] + 0.5, fade_in=0.2, fade_out=1.4),
        seg(1, cue=cut[0], first_beat=FIRST[1], until=cut[1] + 0.6, fade_in=0.4, fade_out=1.8),
        seg(2, cue=cut[1], first_beat=FIRST[2], until=cut[2] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(3, cue=cut[2], first_beat=FIRST[3], until=cut[3] + 0.6, fade_in=0.4, fade_out=1.6),
        seg(4, cue=cut[3], first_beat=FIRST[4], until=cut[4] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(5, cue=cut[4], first_beat=FIRST[5], until=cut[5] + 0.6, fade_in=0.6, fade_out=1.8),
        seg(6, cue=cut[5], first_beat=FIRST[6], until=cut[6] + 0.8, fade_in=0.8, fade_out=2.2),
        seg(7, at=cut[6] - 0.4, align_end=t_end, until=t_end, fade_in=1.6, fade_out=1.2),
    ], energy=energy, hits=hits)
    for sh in shots:
        for cp in sh['comps']:
            if isinstance(cp, Headline):
                if cp.s == 'MUSIC_CREDITS': cp.s = ' · '.join(MUSIC)
                if cp.s.startswith('CREDITS_'): cp.s = credits(F, shots)[int(cp.s[-1]) - 1]
    not_numbers = [('L004', '十块'), ('L066', '一成'), ('L077', '十块')]     # 画面写的是“几十元”“约一成”，机检只认阿拉伯数字
    return dict(hold=1.8, hold_rows=1.5, chapter_bar=True, ai_note='旁白由 AI 合成', not_numbers=not_numbers, name='几十块一件的衣服，希音怎么赚钱？', chapters=chapters, shots=shots, end=t_end, overlays=overlays, music=music)


def credits(F, shots):
    """片中用到的维基作者（按 media.json 的来源标注去重），排成两行；排不下的写“等”，完整署名在视频简介"""
    seen = []
    for s in shots:
        lab = F.meta[s['clip']].get('label', '')
        for k in ('Flickr ', '维基共享资源 '):
            if k in lab:
                n = lab.split(k)[1].strip()
                if n not in seen: seen.append(n)
    L, cur = [], ''
    for n in seen:
        if len((cur + '、' + n).encode('gbk', 'ignore')) > 116: L.append(cur); cur = n
        else: cur = cur + '、' + n if cur else n
    L.append(cur)
    return [L[0] + ('、' if len(L) > 1 else ''), (L[1] + (' 等' if len(L) > 2 else '')) if len(L) > 1 else ' ']


# 选曲（全部 Kevin MacLeod，incompetech.com，CC BY 4.0；其他各期没用过）：
#   00 Crypto（低沉快速的电子脉冲，抛问题）→ 01–02 Digital Lemonade（轻快，起家）→ 03–05 The Complex（一层层加压，爆单、对手、上市）
#   → 06 Movement Proposition（急，罚单）→ 07–08 Floating Cities（平稳，算账）→ 09–10 Voltaic（带推力，周转和下跌）→ 11–12 Perspectives（平静，做判断）→ 13 Eternal Hope（慢慢展开，自然收尾对齐署名卡）
MUSIC = ['Crypto', 'Digital Lemonade', 'The Complex', 'Movement Proposition', 'Floating Cities', 'Voltaic', 'Perspectives', 'Eternal Hope']
FIRST = [0.14, 0.60, 0.70, 2.51, 1.11, 1.11, 1.04, 1.58]     # 每首第一拍（librosa 实测）
