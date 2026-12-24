"""S01E03《几十块一件的衣服，希音怎么赚钱？》第四版分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
规矩：
  · 顶部常驻章节栏（chapter_bar=True），信息图从 y ≥ 150 开始排。
  · 示例账的画面，右上角都挂“示例账 · 按假设估算”；公司的真实数据不挂，另写资料名和口径。
  · 没有真实画面的场面（上市敲锣、年会、夜宵、电梯）只用示意图或一般实拍，并写明是示意 / 资料画面；工厂实拍是浙江、广州的服装作坊，写明“资料画面”。
  · 敲锣合影示意（GongStage）是贯穿 00 / 06 / 09 / 13 章的道具：黄 = 仓储经理，红 = 创始人许仰天。

章节与画面大纲（旁白句号 → 画面）：
00 敲锣那天   L001 港交所 → L002–003 敲锣示意 → L004 拆衣服、飞机 → L005 估值双柱 → L006 一百个点亮四个 → L007 三个问题 → L008 片名
01 从婚纱开始 L009 地图、搜索框 → L010 南京、夜宵、凌晨一点 → L011 两种说法 → L012 婚纱 → 女装 → L013 没有货 → L014 网红 $30 → $50,000 → L015–016 走不动了
02 一百件     L017 广州、一百件 → L018 小单快反 → L019–020 工厂不干、自己开 → L021–022 付钱 → L023 番禺 → L024 两面
03 爆单       L025 居安思危 → L026–027 疫情、爆单 → L028 开箱视频 → L029 一百个点 → L030
04 对手来了   L031–033 → L034–035 官司 → L036–037 平台
05 上不了的市 L038–041 纽约 → L042–045 伦敦、电梯
06 巴黎的罚单 L046–047 罚单 → L048–050 百货店 → L051–052 欧盟 → L053–055 新法、同一天敲锣
07 一百块去哪了 L056–062 拆账条
08 猜错的代价 L063–066 一款 vs 三十款（示例账）→ L067 → L068–072 老吴和工厂的账（示例账）
09 快钱的账   L073–079 周转圈 → L080 工人
10 消失的七成 L081–085 关税 → L086–089 营收涨、身价跌
11 四盏灯     L090–094
12 哪一类生意 L095–098 → L099–103 三种生意 → L104 引语卡
13 它会怎么死 L105–108 → L109–110 回答 → L111–114 收尾 → L115 → 署名卡 → 片尾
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
                                                 t_in=c[23] + 0.1, h=300, size=56, title='同一个许仰天', note='意思出自《晚点 LatePost》2020 年 8 月')])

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
    t, t2 = WT('L038', '二十多位') - 0.1, WT('L038', '先查清') - 0.1
    foot('cv_nyse', c[37], t, comps=[H('同样是 2023 年，想去纽约上市', WT('L038', '希音'), y=820, size=92)])
    foot('cm_capitol', t, t2, comps=[P(t + 0.1, '20 多', '位议员', '美国国会')])
    foot('cv_usflags', t2, c[38], comps=[H('先查供应链，有没有强迫劳动', t2 + 0.1, y=820, size=84)])
    t = WT('L039', '凡是') - 0.1
    foot('cbp_jfk_imf', c[38], t, comps=[tag('资料画面：美国海关，肯尼迪机场', c[38] + 0.1), H('美国有一部法律', c[38] + 0.2, y=820, size=88)])
    info('cbp_jfk_imf', t, c[39], [CrossSection([('来自新疆的货', '', t + 0.2), ('先推定有关', '强迫劳动', WT('L039', '先推定')), ('拿不出反证', '进口商举证', WT('L039', '进口商')), ('不能进口', '', WT('L039', '就不能') - 0.1)],
                                                    title='美国的一部法律', t_in=t, w=1680, box_h=190, fs=1.25, caption='流程示意')])
    t = WT('L040', '可纽约')
    foot('mk_paperwork', c[39], t, comps=[H('希音：对强迫劳动零容忍', WT('L040', '希音说') + 0.1, y=820, size=84)])
    foot('cv_nyse', t, c[40], at=8.0, comps=[H('纽约，没走通', WT('L040', '还是'), y=820, size=110, color='red')])
    t, t2 = WT('L041', '在棉花') - 0.1, WT('L041', '希音同意') - 0.15
    foot('cm_ftc', c[40], t, comps=[H('2026 年 11 月，又被指控误导消费者', WT('L041', '又指控'), y=820, size=78)])
    info('mk_fabric_white', t, t2, [Chips([('棉花产地', WT('L041', '棉花')), ('发货时间', WT('L041', '发货')), ('商品评价', WT('L041', '商品评价'))], y=500, size=84), H('美国联邦贸易委员会的指控', t + 0.1, y=330, size=46, **W)], dark=0.30)
    foot('mk_dollar_hand', t2, c[41], comps=[P(WT('L041', '一亿') - 0.2, '1', '亿美元', '同意付款和解'), H('不承认有责任', WT('L041', '不承认'), y=830, size=80, **W)])
    t = WT('L042', '可这时候')
    foot('cv_soho', c[41], t, comps=[H('2024 年，转去伦敦', WT('L042', '伦敦') - 0.2, y=820, size=110)])
    foot('mk_phone_hands', t, c[42], comps=[H('低调，成了一个问题', WT('L042', '低调'), y=820, size=96)])
    t = WT('L043', '他和一群') - 0.1
    foot('cv_elev_solo', c[42], t, comps=[tag('电梯画面为示意', c[42] + 0.2), H('《华尔街日报》的一段报道', S('L043') - 0.05, y=820, size=84, **W)])
    info('cv_elev_solo', t, c[43], [LiftCrowd((2, '创始人 许仰天', 'red'), WT('L043', '竟没有') - 0.1, t_close=WT('L043', '竟没有') + 0.6, t_in=t, x=720),
                                    H('没有人', WT('L043', '竟没有') - 0.1, x=1560, y=430, size=96), H('注意到他', WT('L043', '竟没有') + 0.1, x=1560, y=550, size=96),
                                    H('《华尔街日报》2023 年 12 月', WT('L043', '竟没有') + 0.3, x=1560, y=650, size=32, **W)], dark=0.36)
    info('mk_london_city', c[43], c[44], [TwoSides([('他不露面', 'cream', [('怕招来更多审视', WT('L044', '招来') - 0.2)], WT('L044', '他不露面')), ('结果', 'red', [('外界知道得太少', WT('L044', '外界') + 0.2), ('反而加重了疑虑', WT('L044', '反而') - 0.1)], WT('L044', '可路透社'))],
                                                   t_in=c[43] + 0.1, h=300, size=60, note='知情人说法和路透社 2026 年 7 月报道')], at=2.0)
    foot('mk_london_city', c[44], c[45], comps=[Chips([('英国监管：点了头', WT('L045', '英国'), 'green'), ('中国批准：没等到', WT('L045', '中国') - 0.1, 'red')], y=820, size=60)])

    # ================================================================ 06 巴黎的罚单
    foot('mk_arc_night', c[45], c[46], comps=[H('罚单，先来了', WT('L046', '罚单') - 0.1, y=800, size=130, color='red')])
    t, t2 = WT('L047', '先是'), WT('L047', '这一笔') - 0.1
    foot('mk_eiffel', c[46], t, comps=[H('2025 年，法国罚了它两次', WT('L047', '法国'), y=820, size=92)])
    info('mk_eiffel', t, c[47], [Columns([('', [('先抬价、再打折', 40, 'yellow', WT('L047', '四千万') - 0.2, '4,000 万欧元'), ('获取用户同意不合规', 150, 'red', WT('L047', '一亿五千') - 0.2, '1.5 亿欧元')], 165)],
                                         title='法国 2025 年的两张罚单', w=1240, bar=240, h=450, y=520, t_in=t, caption='希音招股书'), tag('第二笔：希音还在上诉', t2 + 0.1)], at=6.0)
    t, t2, t3 = WT('L048', '顾客排队') - 0.1, WT('L048', '抗议') - 0.1, WT('L048', '同一天') - 0.1
    foot('cm_bhv', c[47], t, comps=[tag('巴黎市政厅百货 BHV', c[47] + 0.2), H('2025 年 11 月，在百年百货里开店', WT('L048', '百年') - 0.2, y=820, size=78)])
    foot('shein_line_miami', t, t2, comps=[tag('资料画面：希音在迈阿密的快闪店', t + 0.05), H('排队几个小时', WT('L048', '排队') - 0.1, y=820, size=100)])
    foot('cv_protest', t2, t3, at=3.0, label='示意', comps=[tag('抗议画面为示意，与希音无关', t2 + 0.05), H('抗议的人，就在外面', t2 + 0.1, y=820, size=92)])
    foot('cv_parisstreet', t3, c[48], comps=[H('法国政府：暂停它的网站', WT('L048', '暂停') - 0.3, y=820, size=92, color='red')])
    t, t2 = WT('L049', '希音马上') - 0.1, WT('L049', '后来') - 0.1
    foot('cv_scrollman', c[48], t, comps=[H('起因：平台商家的违规商品', WT('L049', '平台上'), y=820, size=84)])
    foot('cv_type1', t, t2, comps=[Chips([('下架商品', WT('L049', '下架')), ('封掉商家', WT('L049', '封掉'))], y=820, size=64)])
    foot('cv_parismetro', t2, c[49], comps=[H('法院两次驳回，网站保住', WT('L049', '两次') - 0.1, y=820, size=88)])
    t = WT('L050', '只过了') - 0.1
    foot('mk_paris_street', c[49], t, comps=[H('店，却没站稳', WT('L050', '店却'), y=820, size=110)])
    foot('cm_bhv', t, c[50], at=4.4, comps=[H('7 个月后：要结束合作', WT('L050', '七个月') - 0.1, y=820, size=92, color='red')])
    t = WT('L051', '查它怎么') - 0.1
    foot('berlaymont_a', c[50], t, comps=[H('2026 年 2 月，欧盟正式立案', WT('L051', '欧盟'), y=820, size=88)])
    foot('berlaymont_b', t, c[51], comps=[Chips([('怎么防违规商品', t + 0.1), ('会不会让人上瘾', WT('L051', '上瘾') - 0.4)], y=820, size=60)])
    t = WT('L052', '目前') - 0.2
    ta = WT('L052', '大约是') - 0.5
    tm = WT('L052', '拿二〇二五') - 0.1
    foot('berlaymont_a', c[51], tm, comps=[H('最高，罚全年营业额的 6%', WT('L052', '全年营业额') - 0.1, y=820, size=92)])
    foot('mk_dollars_rot', tm, ta, comps=[H('拿 2025 年的营收来算', tm + 0.1, y=820, size=84, **W)])
    info('berlaymont_b', ta, t, [BarChart('一旦认定违规，最高能罚多少（亿美元）', [('营业额的 6%', 25.1, 'red', WT('L052', '二十五亿') - 0.3, '约 25', ta + 0.1), ('全年经营利润', 17.1, 'white', WT('L052', '它一整年') - 0.1, '约 17')],
                                               lo=0, hi=31, y=520, w=1440, label_w=330, row_h=165, t_in=c[51] + 0.1, caption='法定上限，不是预测 · 按 2025 年营收 418 亿美元计算')], at=3.0)
    foot('cv_seine', t, c[52], at=2.0, comps=[H('目前，还没有结论', t + 0.15, y=820, size=100, **W)])
    t = WT('L053', '衣服按件') - 0.1
    foot('cm_assemblee', c[52], t, comps=[H('6 月，法国通过超快时尚法', WT('L053', '法国'), y=820, size=88)])
    foot('st_hk_interior', t, c[53], comps=[tag('资料画面：香港一家服装店', t + 0.1), P(WT('L053', '最高可以') - 0.1, '最高 50%', '', '按件加收 · 占税前价格', scale=1.1)])
    t = WT('L054', '而希音') - 0.1
    foot('mk_ringlight', c[53], t, comps=[H('打算禁止网红带货', WT('L054', '禁止'), y=820, size=96)])
    foot('mk_shoot_wide', t, c[54], comps=[H('希音，正是靠网红起家的', WT('L054', '正是') - 0.1, y=820, size=88)])
    t = WT('L055', '正是希音') - 0.2
    foot('cv_seine', c[54], t, at=8.0, comps=[H('2026 年 9 月 1 日', WT('L055', '九月') - 0.3, y=820, size=120)])
    info('hkex_forum_night', t, c[55], [GongStage([(*MGR, t, 'yellow'), (*BOSS, t, 'red')], strike=[WT('L055', '敲锣')], t_in=t), H('同一天', t + 0.2, x=1480, y=300, size=72, **W), H('香港敲锣', t + 0.4, x=1480, y=410, size=92)], dark=0.36)

    # ================================================================ 07 一百块去哪了
    t, t2 = WT('L056', '那希音的') - 0.1, WT('L056', '我们把') - 0.1
    foot('mk_wallet', c[55], t, comps=[Chips([('罚款', WT('L056', '罚款')), ('关税', WT('L056', '关税')), ('抢客人', WT('L056', '抢客人'))], y=820, size=64)])
    foot('mk_coins', t, t2, comps=[H('利润，到底有多厚？', t + 0.2, y=820, size=100)])
    bar_in = WT('L056', '缩成') - 0.3
    p1, p2, p3, p4, p5 = WT('L057', '三十二') - 0.15, WT('L058', '将近') - 0.1, WT('L059', '十五块') - 0.3, WT('L060', '三块多') - 0.2, WT('L060', '经营利润') - 0.1
    foot('mk_dollars_flip', t2, c[56], comps=[P(bar_in, '¥100', '', '2025 年的营收，缩成', x=960, y=420, scale=1.3)])
    overlays.append(StackBar('希音 2025 年 · 每 ¥100 营收（招股书，集团整体，含平台业务）', [('货本', 32.1, 'cream', p1), ('仓储、运输、关税', 45.6, 'grey', p2), ('广告推广', 14.8, 'yellow', p3), ('技术管理', 3.4, ('white', 0.7), p4), ('经营利润', 4.1, 'green', p5)],
                             x=960, y=708, w=1560, h=84, fmt='¥{:.1f}', t_in=c[56] + 0.05, out=c[60] - 0.3, val_size=42, name_size=32, panel=(440, 868)))
    t = WT('L057', '光是') - 0.1
    foot('fa_cutting', c[56], t, at=0.0); foot('mk_factory_night', t, c[57], at=2.0, comps=[P(WT('L057', '七千五百') - 0.2, '7,500 多', '家', '代工厂', x=1500, y=330, scale=0.85)])
    t = WT('L058', '也就是') - 0.1
    foot('mk_unload', c[57], t, at=2.0); foot('mk_door_delivery', t, c[58])
    foot('mk_shoot_wide', c[58], c[59], at=6.0); foot('mk_office_night', c[59], c[60], comps=[H('最后，只剩 ¥4', WT('L060', '最后剩下') - 0.05, x=1170, y=290, size=132, color='green')])
    t = WT('L061', '希音的营收') - 0.2
    foot('mk_phone_sofa2', c[60], t, comps=[H('对手来了，广告涨得最快', S('L061') + 0.1, y=820, size=88)])
    info('mk_phone_sofa2', t, c[61], [BarChart('2023 → 2025 年，涨了多少', [('营收', 30.4, 'white', WT('L061', '三成') - 0.4, '+30%', WT('L061', '希音的营收')), ('广告和推广', 79.3, 'red', WT('L061', '将近八成') - 0.2, '+79%', WT('L061', '广告和推广'))],
                                                 lo=0, hi=100, y=520, w=1440, label_w=300, row_h=165, t_in=t, caption='招股书 · 按两年的全年数计算')], at=2.0)
    t = WT('L062', '更多的钱') - 0.1
    foot('mk_sew_needle2', c[61], t, at=3.0, comps=[H('做衣服，只花掉三分之一', WT('L062', '只花掉') - 0.2, y=820, size=88)])
    foot('mk_deliver_woman', t, c[62], comps=[H('更多的钱：找客人 + 送衣服', t + 0.2, y=820, size=88)])

    # ================================================================ 08 猜错的代价
    demo(WT('L063', '示例账'), c[66])
    t = WT('L063', '我们算') - 0.1
    foot('xc_cutter', c[62], t - 1.9, comps=[H('钱这么紧……', S('L063') + 0.05, y=820, size=92, **W)])
    foot('xc_wide', t - 1.9, t, at=1.6, comps=[H('为什么还要一百件一百件做？', t - 1.8, y=820, size=84)])
    foot('st_ribbed_stack', t, c[63], comps=[P(WT('L063', '每件衣服') - 0.1, 30, '', '假设：每件衣服的成本', prefix='¥')])
    e1 = [(k, WT('L065', '错一款') - 0.1) for k in (15,)]; tg = WT('L066', '它买的') - 0.15     # 对比图停到“九万对三千”说完
    overlays.append(StyleGrid(('老办法：1 个款式', S('L064') - 0.2, '3,000 件 × ¥30', WT('L064', '三千件') - 0.1), ('希音：30 个款式', WT('L065', '拆成') - 0.2, '每款 100 件 × ¥30', WT('L065', '每款') - 0.1), WT('L065', '拆成'),
                              WT('L064', '没人买'), e1, loss_l=('没人买：押错 ¥90,000', WT('L064', '没人买') + 0.2), loss_r=('错一款：押错 ¥3,000', WT('L065', '只押错') - 0.1), t_in=c[63] + 0.05, out=tg - 0.3, x=925, y=520))
    info('cv_wh_shelves', c[63], c[64], dark=0.30, at=4.0); info('cv_wh_shelves', c[64], tg, dark=0.30, at=4.0)
    info('xc_table', tg, c[66], [H('它买的不是便宜', tg + 0.1, y=380, size=84, **W), TitleCard('是「允许自己猜错」', WT('L066', '是允许') - 0.1, y=560, size=110)], dark=0.34)
    t = WT('L067', '大约一半') - 0.1
    foot('mk_designer_desk', c[66], t, comps=[tag('《晚点》拿到的商业计划书 · 2018 年', WT('L067', '商业计划书') - 0.2)])
    info('mk_designer_desk', t, c[67], [DotMatrix((10, 10), [(100, t, ('white')), (60, WT('L067', '滞销') - 0.2, 'red'), (50, WT('L067', '爆款') - 0.6, 'yellow')], x=560, y=520, r=20, gap=58, order='bt', t_in=t),
                                        H('每 100 个款式', t + 0.15, x=1330, y=300, size=58, **W), H('约一半：爆款', WT('L067', '爆款') - 0.4, x=1330, y=440, size=88), H('滞销：约一成', WT('L067', '滞销') - 0.1, x=1330, y=590, size=76, color='red')], at=5.0)
    t, t2 = WT('L068', '番禺有') - 0.1, WT('L068', '他以前') - 0.1
    foot('fa_fabric_roll', c[67], t, comps=[H('工厂，也得算得过来', S('L068') + 0.05, y=820, size=88)])
    foot('gd_packing', t, t2, comps=[tag('资料画面：广州高第街', t + 0.1), H('老吴（化名）', WT('L068', '老吴') - 0.1, y=800, size=110), H('番禺一家服装厂的老板 ·《财经》2024 年 5 月', WT('L068', '这是化名'), y=890, size=34, **W)])
    foot('mk_glasses_screen', t2, c[68], at=6.0, comps=[H('嫌利润率，只有批发单的一半', WT('L068', '嫌') , y=820, size=84)])
    t, t2 = WT('L069', '也是那一年') - 0.1, WT('L069', '因为希音') - 0.1
    foot('e1_bundles', c[68], c[68] + 2.4, comps=[H('2023 年，被骗了几万件衣服', S('L069') + 0.3, y=820, size=88)])
    foot('gd_cart', c[68] + 2.4, t, at=0.2, comps=[H('货款，一分钱没拿到', WT('L069', '一分钱') - 0.3, y=820, size=96, color='red')])
    foot('mk_seal_box', t, t2, comps=[H('也是那年，开始给希音供货', t + 0.15, y=820, size=84)])
    foot('mk_receive_parcel', t2, c[69], comps=[H('“靠谱”', t2 + 0.15, y=800, size=140)])
    demo(S('L070'), WT('L072', '也就不难'))
    t = WT('L072', '也就不难') - 0.2
    tb = WT('L072', '批发单') - 0.6
    info('xc_stock', c[69], tb, [CompareTable(['国内批发单', '希音的单'], [
        ('每月出货', [('¥100 万', WT('L070', '每个月') - 0.3), ('¥100 万', WT('L071', '希音') )], c[69] + 0.2),
        ('毛利', [('两成', WT('L070', '赚两成') - 0.1), ('一成', WT('L071', '一成') - 0.2)], WT('L070', '批发单')),
        ('货款多久到', [('3 个月', WT('L070', '拖三个月') - 0.1), ('约半个月', WT('L071', '半个月') - 0.2)], WT('L070', '货款')),
        ('外面压着', [('¥300 万', WT('L070', '三百万') - 0.2, 'red'), ('¥50 万', WT('L071', '五十万') - 0.2, 'green')], WT('L070', '外面总有'))], y=530, w=1500, row_h=122, fs=1.25, t_in=c[69] + 0.1, title='工厂的账：同样出货 ¥100 万')], dark=0.32)
    info('xc_stock', tb, t, [BarChart('压在外面的每 ¥1，一年换回多少毛利', [('国内批发单', 0.8, 'white', WT('L072', '八毛') - 0.2, '¥0.8', WT('L072', '批发单')), ('希音的单', 2.4, 'yellow', WT('L072', '两块四') - 0.2, '¥2.4', WT('L072', '希音的单'))],
                                           lo=0, hi=3.0, y=490, w=1440, label_w=300, row_h=165, t_in=tb, caption='20% × 12 ÷ 3；10% × 12 ÷ 0.5'), H('整整 3 倍', WT('L072', '整整'), y=810, size=96)], dark=0.32)
    foot('mk_trucks', t, c[72], at=6.0, comps=[H('难怪，当年肯跟着他搬家', t + 0.3, y=820, size=88)])

    # ================================================================ 09 快钱的账
    foot('mk_courier_dolly', c[72], c[73], comps=[H('钱回来得快', WT('L073', '钱回来') - 0.1, y=820, size=110)])
    t = WT('L074', '一百块') - 0.1
    foot('st_sz_women', c[73], t, comps=[tag('迅销：优衣库的母公司', WT('L074', '迅销') - 0.2)])
    info('st_teestack', t, c[74], [Columns([('', [('迅销', 18, 'white', WT('L074', '十八块') - 0.2, '¥18'), ('希音', 4.1, 'yellow', WT('L074', '只有四块') - 0.2, '¥4')], 20.5)], title='每 ¥100 营业额，剩下多少经营利润', w=1100, bar=190, h=440, t_in=t, caption='两家公司年报、招股书')])
    info('cv_wh_put', c[74], c[75], [BarChart('一批货，多少天周转一次', [('迅销', 116, 'white', WT('L075', '一百一十六') - 0.2, '约 116 天', WT('L075', '迅销')), ('希音', 37.5, 'yellow', WT('L075', '三十八天') - 0.3, '约 38 天', WT('L075', '希音只要') - 0.1)],
                                                lo=0, hi=150, y=520, w=1440, label_w=220, row_h=165, t_in=c[74] + 0.05, caption='平均存货 ÷ 营业成本 × 365 · 同一公式计算')])
    info('cv_wh_put', c[75], c[76], [TurnRings([('迅销', 3.1, 'white', WT('L076', '三次') - 0.2, '3 次'), ('希音', 9.7, 'yellow', WT('L076', '希音能') - 0.1, '近 10 次')], t_in=c[75], y=530, title='同样一块钱的货，一年转几次', sec=14)], at=5.0)
    t = WT('L077', '这是粗算') - 0.2
    tb = WT('L077', '迅销') - 0.6
    info('st_ribbed_stack', c[76], tb, [TitleCard('赚得「少」 × 转得「快」', c[76] + 0.1, sub='两样合起来算', t_sub=WT('L077', '每压') - 0.1, size=130, sub_color='white')], kind='title', dark=0.36)
    info('st_ribbed_stack', tb, t, [BarChart('每压 ¥1 的货，一年换回多少经营利润', [('迅销', 1.27, 'white', WT('L077', '一块二毛七') - 0.2, '¥1.27', WT('L077', '迅销')), ('希音', 1.24, 'yellow', WT('L077', '一块二毛四') - 0.2, '¥1.24', WT('L077', '希音是') - 0.1)],
                                                   lo=0, hi=1.7, y=480, w=1440, label_w=220, row_h=165, t_in=tb, caption='粗算：经营利润 ÷ 平均存货'), H('几乎打平', WT('L077', '几乎') - 0.1, y=800, size=96)])
    foot('st_tops', t, c[77], comps=[H('粗算；希音的利润里，还包括平台业务', t + 0.1, y=830, size=60, **W)])
    t = WT('L078', '一件赚') - 0.2
    foot('cv_rack_pink', c[77], t, at=6.0, comps=[H('希音，怎么赚钱？', WT('L078', '希音') - 0.2, y=820, size=104, **W)])
    info('cv_wh_pick', t, c[78], [TitleCard('赚得「很少」，转得「很快」', WT('L078', '一件赚') , sub='押在货上的同一块钱，一年转将近 10 次', t_sub=WT('L078', '同一块钱'), size=120, sub_color='white')], dark=0.34)
    info('hkex_forum_night', c[78], c[79], [GongStage([(*MGR, WT('L079', '仓储经理') - 0.1, 'yellow')], strike=[WT('L079', '敲锣')], t_in=c[78]), H('他守着的', WT('L079', '守着') - 0.1, x=1480, y=300, size=64, **W), H('“快”', WT('L079', '快') - 0.3, x=1480, y=420, size=130)], dark=0.36)
    t, t2 = WT('L080', '英国广播') - 0.1, WT('L080', '希音回应') - 0.1
    foot('xc_iron', c[79], t, comps=[tag('资料画面：浙江的服装作坊', c[79] + 0.05), H('快，也有代价', S('L080') + 0.05, y=820, size=104)])
    ta = WT('L080', '发现工人') - 0.2
    foot('gd_gate', t, ta, comps=[tag('资料画面：广州高第街', t + 0.1), H('BBC 走访番禺 10 家工厂', WT('L080', '走访') - 0.1, y=820, size=88)])
    foot('xc_rows', ta, t2, comps=[P(WT('L080', '七十五') - 0.3, '约 75', '小时', '工人每周干活')])
    foot('mk_factory_night', t2, c[80], at=8.0, comps=[H('希音：致力于让工人得到公平、有尊严的对待', WT('L080', '致力于'), y=820, size=60, **W)])

    # ================================================================ 10 消失的七成
    foot('mk_courier_stack', c[80], c[81], comps=[H('¥4 太薄，经不起再多收一笔', WT('L081', '四块钱') - 0.1, y=820, size=88)])
    t = WT('L082', '二〇二五年') - 0.1
    foot('cbp_jfk_imf', c[81], t, comps=[P(WT('L082', '八百美元') - 0.1, '$800', '以下', '小包裹寄到美国，不交关税')])
    foot('mk_cranes', t, c[82], comps=[H('2025 年 5 月，这条路关上了', t + 0.2, y=820, size=88, color='red')])
    t = WT('L083', '先按') - 0.1
    foot('berlaymont_b', c[82], t, at=1.0, comps=[H('2026 年 7 月，欧盟也收了', WT('L083', '欧盟'), y=820, size=88)])
    foot('mk_unload', t, c[83], at=9.0, comps=[P(WT('L083', '三欧元') - 0.4, '€3', '', '小包裹 · 每类商品')])
    t = WT('L084', '这一年') - 0.1
    foot('mk_cafe_phone', c[83], t, comps=[Chips([('涨价', WT('L084', '涨价') - 0.1), ('需求回落', WT('L084', '需求') - 0.1, 'red')], y=820, size=72, arrows=True)])
    info('mk_cafe_phone', t, c[84], [Columns([('', [('2025 年第三季度', 41.13, 'white', t + 0.3, '41.1'), ('2026 年第三季度', 29.77, 'red', WT('L084', '少了') - 0.2, '29.8')], 48)], title='希音在欧洲的营收（亿美元）', w=1100, bar=200, h=430, t_in=t,
                                              arrow=[(0, '−28%', 'red', WT('L084', '百分之') - 0.1)], caption='第三季度业绩公告')], at=5.0)
    t, t2 = WT('L085', '整个公司') - 0.1, WT('L085', '不过') - 0.1
    foot('mk_grandcentral', c[84], t, comps=[H('美国的订单，重新开始增长', WT('L085', '订单'), y=820, size=84)])
    ta = WT('L085', '第二季度') - 0.5
    foot('cv_wh_pick', t, ta, at=5.0, comps=[H('整个公司的利润呢？', t + 0.2, y=820, size=92)])
    info('cv_wh_pick', ta, t2, [Columns([('', [('第二季度', 2.1, 'white', WT('L085', '两块') - 0.2, '¥2'), ('第三季度', 7.2, 'green', WT('L085', '七块') - 0.3, '¥7')], 8.4)], title='2026 年 · 每 ¥100 营收的经营利润', w=1100, bar=190, h=430, t_in=ta, caption='业绩公告，未经审计')])
    foot('cv_usd50', t2, c[85], comps=[H('里面有一部分，是退回来的关税', t2 + 0.2, y=820, size=80, **W)])
    foot('cv_pcnight', c[85], c[86], comps=[H('那消失的七成', WT('L086', '消失') - 0.1, y=820, size=120)])
    info('cv_manhattan', c[86], c[87], [Columns([('一年的营收', [('2022', 22.75, 'white', WT('L087', '希音一年') - 0.1, '近 230'), ('2025', 41.85, 'green', WT('L087', '四百二十') - 0.3, '近 420')], 48),
                                                 ('值多少钱', [('2022', 98.2, 'white', WT('L087', '近一千亿') - 0.2, '近 1000'), ('上市时', 26.4, 'red', WT('L087', '两百六十') - 0.3, '260 多')], 112)],
                                                title='希音 · 亿美元', w=1500, bar=130, t_in=c[86], arrow=[(0, '+84%', 'green', WT('L087', '八成多') - 0.1), (1, '−73%', 'red', WT('L087', '两百六十') + 0.5)])], at=5.0, dark=0.36)
    t, t2 = WT('L088', '后一个') - 0.1, WT('L088', '口径') - 0.1
    foot('mk_contract', c[87], t, at=4.0, comps=[H('前一个：私下谈的价', S('L088') + 0.2, y=820, size=88)])
    foot('hkex_sign', t, t2, comps=[H('后一个：公开发行的价', t + 0.2, y=820, size=88)])
    info('hkex_sign', t2, c[88], [H('口径不完全一样，但方向很清楚', t2 + 0.1, y=350, size=54, **W), TitleCard('生意「变大」了，价钱「变小」了', WT('L088', '生意变大') - 0.1, y=560, size=104)], dark=0.34)
    t = WT('L089', '四成多') - 0.9
    foot('cv_crossing', c[88], t, at=3.0, comps=[H('投资人买的，是以后', WT('L089', '买的') - 0.1, y=820, size=100)])
    info('cv_crossing', t, c[89], [Columns([('', [('2023 年', 41.1, 'green', WT('L089', '四成多') - 0.3, '+41%'), ('2025 年', 8.0, 'yellow', WT('L089', '百分之八') - 0.2, '+8%'), ('2026 年一季度', 1.1, 'red', WT('L089', '只剩') - 0.2, '+1%')], 48)],
                                           title='希音的营收，比上一年同期涨了多少', w=1300, bar=170, h=450, y=520, t_in=t, caption='招股书')], at=6.0)

    # ================================================================ 11 四盏灯
    N4 = ('护城河', '定价权', '资本回报', '现金流')
    R4 = [('yellow', '又快又准，难学；可工厂随时能接别家的单'), ('red', '一涨价，客人就少买'), ('yellow', '压的货少；赚多少，不稳定'), ('green', '先收客人的钱，后付供应商的钱')]
    LT = [WT('L091', '黄灯'), WT('L092', '红灯'), WT('L093', '黄灯'), WT('L094', '绿灯')]
    lamp = lambda k, now: VerdictCard([(N4[i], R4[i][0], R4[i][1] if i <= k else '', (LT[i] - 0.1 if i == k else now - 1) if i <= k else NEVER) for i in range(4)], title='给希音，亮四盏灯', y=520, w=1560, row_h=138, t_in=now, fs=1.25)
    t = WT('L090', '给希音') - 0.2
    foot('brk_2025', c[89], t, comps=[tag('巴菲特和芒格看生意的办法', WT('L090', '巴菲特') - 0.1)])
    ta = t; t, t2 = WT('L091', '又快又准') - 0.1, WT('L091', '可标准') - 0.1
    info('brk_2025', ta, t, [lamp(0, ta)], dark=0.36)                  # 灯牌从“四盏灯”一直挂到第一盏亮，不闪断
    foot('xc_cut_red', t, t + 2.05, comps=[H('10 年攒下来的功夫', t + 0.1, y=820, size=92)])
    foot('xc_table', t + 2.05, t2, at=0.8, comps=[H('10 年攒下来的功夫', t + 0.1, y=820, size=92)])
    foot('mk_contract', t2, c[91], at=5.0, comps=[H('合同里，没有独家条款', WT('L091', '没有独家') - 0.1, y=820, size=92)])
    t = WT('L092', '欧洲') - 0.1
    info('cv_sale50', c[91], t, [lamp(1, c[91])], dark=0.36)
    foot('cv_sale50', t, c[92], at=3.0, comps=[Chips([('一涨价', WT('L092', '它一涨价')), ('客人就少买', WT('L092', '客人就') - 0.1, 'red')], y=820, size=72, arrows=True)])
    t = WT('L093', '分别') - 0.3
    info('mk_coins', c[92], t, [lamp(2, c[92])], dark=0.36)
    info('mk_coins', t, c[93], [Columns([('', [('2023 年', 4.3, 'white', WT('L093', '四块三') - 0.2, '¥4.3'), ('2024 年', 2.5, 'red', WT('L093', '两块五') - 0.2, '¥2.5'), ('2025 年', 4.1, 'white', WT('L093', '四块一') - 0.2, '¥4.1')], 5.0)],
                                       title='每 ¥100 营收，剩下多少经营利润', w=1300, bar=170, h=430, t_in=t, caption='招股书')], at=4.0)
    t, t2 = WT('L094', '供应商') - 0.1, WT('L094', '二十八亿') - 0.9
    info('mk_card_pay', c[93], t, [lamp(3, c[93])], dark=0.36)
    foot('mk_warehouse', t, t2, comps=[P(WT('L094', '三十四天') - 0.2, '34', '天', '供应商的钱，平均付款时间')])
    info('mk_count_cash', t2, c[94], [Columns([('', [('经营带来的现金', 28.4, 'green', WT('L094', '二十八亿') - 0.2, '28 亿'), ('添置设备', 2.2, 'white', WT('L094', '添置设备') + 0.1, '2 亿多')], 33)], title='2025 年（美元）', w=1100, bar=200, h=430, t_in=t2, caption='招股书')], at=8.0)

    # ================================================================ 12 哪一类生意
    t = WT('L095', '先说') - 0.1
    foot('cv_elev_dark', c[94], t, comps=[H('到底是一门什么样的生意？', WT('L095', '到底') - 0.1, y=820, size=92)])
    foot('mk_shopbags', t, c[95], comps=[H('先说，它不是什么', t + 0.1, y=820, size=100)])
    t = WT('L096', '希音的客人') - 0.1
    foot('cv_fold_shop', c[95], t, comps=[H('不是靠品牌：贵一点，客人也认', WT('L096', '靠品牌', 1) - 0.1, y=820, size=80)])
    foot('shein_popup2', t, c[96], comps=[H('希音的客人，冲着便宜和新鲜', t + 0.2, y=820, size=84)])
    t = WT('L097', '将近八十九') - 0.6
    foot('mk_couple_laptop', c[96], t, comps=[H('也不主要是平台', S('L097') + 0.1, y=820, size=100)])
    info('mk_couple_laptop', t, c[97], [StackBar('2025 年 · 每 ¥100 营收从哪来', [('自己卖货', 88.7, 'yellow', WT('L097', '八十九') - 0.2), ('平台服务', 11.3, 'grey', WT('L097', '自己卖货') + 0.3)], y=520, w=1480, h=130, fmt='¥{:.1f}', t_in=t, note='招股书', val_size=64, name_size=38)], at=4.0)
    t = WT('L098', '找工厂') - 0.1
    foot('shein_warsaw_store', c[97], t, at=2.0, comps=[H('说到底，一家零售商', WT('L098', '零售商') - 0.4, y=820, size=100)])
    info('cv_wh_put', t, c[98], [CrossSection([('便宜地做', '找工厂', WT('L098', '找工厂')), ('飞快地卖', '卖给全世界', WT('L098', '飞快')), ('薄薄一层', '每次的利润', WT('L098', '每次') - 0.1), ('转很多次', '一年又一年', WT('L098', '再靠') - 0.1)], title='希音这门生意', t_in=t, w=1680, box_h=190, fs=1.3, caption=' ')], at=2.0)
    t = WT('L099', '伟大的') - 0.3
    foot('buffett_ku', c[98], t, comps=[tag('巴菲特 · 2007 年致股东信', WT('L099', '二〇〇七') - 0.1)])
    info('buffett_ku', t, c[99], [Checklist([('伟大的', WT('L099', '伟大的') - 0.1, 'green'), ('不错的', WT('L099', '不错的') - 0.1, 'yellow'), ('糟糕的', WT('L099', '糟糕的') - 0.1, 'red')], title='生意分三种', y=560, size=92, gap=160, t_in=t)], dark=0.34)
    t, t2 = WT('L100', '三十五年') - 0.1, WT('L100', '它能') - 0.1
    foot('cm_sees_shop', c[99], t, comps=[H('伟大的：喜诗糖果', S('L100') + 0.1, y=820, size=96)])
    info('cm_sees_box', t, t2, [Columns([('卖出的糖（重量）', [('1972', 16, 'white', t + 0.2, '1'), ('2007', 31, 'white', WT('L100', '不到一倍') - 0.4, '1.9 倍')], 36), ('销售额', [('1972', 30, 'white', WT('L100', '销售额'), '1'), ('2007', 383, 'green', WT('L100', '十二倍') - 0.2, '12.8 倍')], 440)],
                                        title='喜诗糖果的三十五年', w=1440, bar=130, t_in=t, caption='伯克希尔 2007 年致股东信')], dark=0.40)
    foot('cm_sees_box', t2, c[100], comps=[Chips([('能不断涨价', WT('L100', '不断涨价') - 0.2, 'green'), ('几乎不用再投钱', WT('L100', '几乎') - 0.1, 'green')], y=820, size=64)])
    t = WT('L101', '想长大') - 0.1
    foot('mk_plane_land', c[100], t, at=7.2, comps=[H('糟糕的：航空公司', S('L101') + 0.1, y=820, size=96, color='red')])
    foot('cv_planewin', t, c[101], comps=[Chips([('不停填钱', WT('L101', '不停') - 0.1), ('赚不到什么钱', WT('L101', '赚不到') - 0.3, 'red')], y=820, size=64, arrows=True)])
    t = WT('L102', '光二〇二五') - 0.1
    info('nfm_kc', c[101], t, [CompareTable(['喜诗糖果', '希音', '航空公司'], [
        ('要不停填钱', [('几乎不用', WT('L102', '比不上') + 0.2, 'green'), ('不用很多', WT('L102', '不用填') - 0.1), ('要', WT('L102', '比航空') , 'red')], WT('L102', '比航空') - 0.1),
        ('手里见得到现金', [('✓', WT('L102', '比不上') + 0.3), ('✓', WT('L102', '见到现金') - 0.3), ('×', WT('L102', '见到现金') - 0.3)], WT('L102', '手里')),
        ('能涨价', [('✓', WT('L102', '比不上') + 0.4), ('×', WT('L102', '涨不动') - 0.1), ('—', WT('L102', '涨不动'), 'grey')], WT('L102', '比不上')),], y=530, w=1600, row_h=128, fs=1.25, t_in=c[101] + 0.1, title='希音，在中间')], dark=0.32)
    foot('mk_influencer_cam', t, c[102], comps=[P(WT('L102', '六十多亿') - 0.2, '60 多', '亿美元', '2025 年 · 请客人的钱')])
    t = WT('L103', '跑得快') - 0.1
    info('mk_night_traffic', c[102], t, [TitleCard('不坏，但「很辛苦」', WT('L103', '不坏') - 0.1, size=150)], kind='title', dark=0.75)
    t2 = WT('L103', '一慢') - 0.1
    foot('mk_sew_needle', t, t2, comps=[H('跑得快，就有饭吃', t + 0.1, y=820, size=96)])
    foot('mk_wallet', t2, c[103], comps=[H('一慢下来，没有老本', t2 + 0.1, y=820, size=96)])
    info('buffett_selectusa', c[103], c[104], [QuoteCard('With superior management, a company may maintain its status as a low-cost operator for a much longer time, but even then unceasingly faces the possibility of competitive attack. And a business, unlike a franchise, can be killed by poor management.',
                                                         '管理出色的公司，低成本的地位可以守得久得多，但即便如此，也随时可能受到对手的攻击。而且，跟特许权不同，一门普通的生意，会被糟糕的管理毁掉。', *B1991, t_in=c[103] + 0.1, t_zh=c[103] + 1.1, y=530, w=1500)], dark=0.30)

    # ================================================================ 13 它会怎么死
    t = WT('L105', '那我们') - 0.1
    foot('munger_2010', c[104], t, comps=[tag('查理·芒格', S('L105') + 0.1), H('难题，要倒过来想', WT('L105', '难题') - 0.1, y=820, size=100)])
    info('munger_2010', t, c[105], [H('不问它怎么赢', WT('L105', '不问') - 0.1, y=330, size=72, color='grey'), TitleCard('它会怎么「死」？', WT('L105', '只问') - 0.1, size=170)], kind='title', dark=0.34)
    t = WT('L106', '周转要是') - 0.1
    foot('cv_wh_shelves', c[105], t, at=8.0, comps=[H('第一种：死在仓库里', WT('L106', '死在') - 0.1, y=800, size=120, color='red')])
    k = WT('L106', '一百一十六')
    info('cv_wh_shelves', t, c[106], [SliderGauge('货在仓库里停多少天', 0, 150, [(t, 38), (WT('L106', '拖到') + 0.1, 38), (k + 0.3, 116)], x=960, y=440, w=1400, unit='天', ticks=6, warn=80, t_in=t + 0.05, marks=[(38, '现在 38 天', t + 0.2)], caption='周转越慢，压的钱越多'),
                                      H('压在货上的钱：× 3', WT('L106', '压在货上') + 0.3, y=790, size=110, color='red')], at=8.0)
    t = WT('L107', '按二〇二五') - 0.1
    foot('mk_tokyo_port', c[106], t, comps=[H('第二种：死在路上', WT('L107', '死在') - 0.1, y=800, size=120, color='red')])
    info('mk_tokyo_port', t, c[107], [LedgerTable('每 ¥100 营收', [('经营利润（2025 年）', 4.1, t + 0.2), ('路上再多花', -4.0, WT('L107', '四块') - 0.2)], total=('还剩', 0.1, WT('L107', '利润就') - 0.1), y=520, w=1000, row_h=108, fmt='¥{:.1f}', t_in=t + 0.05)], at=4.0)
    t = WT('L108', '路')
    foot('mk_warehouse', c[107], t, at=6.0, comps=[H('仓库：他管得住', S('L108') + 0.1, y=820, size=104, color='green')])
    foot('mk_cranes', t, c[108], at=6.0, comps=[H('路：不归他管', t + 0.05, y=820, size=104, color='red')])
    t, t2, t3 = WT('L109', '它凭什么') - 0.1, WT('L109', '因为') - 0.1, WT('L109', '而投资人') - 0.1
    foot('hkex_exsq_a', c[108], t, at=2.0, comps=[H('现在，回答开头的问题', S('L109') + 0.1, y=820, size=88, **W)])
    info('cv_nyse', t, t2, [H('凭什么值过近 1000 亿美元？', t + 0.1, y=500, size=100)], dark=0.34)
    foot('xc_table', t2, t2 + 2.6, comps=[H('别人嫌麻烦的一百件', t2 + 0.3, y=820, size=92)])
    foot('cv_wh_pick', t2 + 2.6, t3, at=3.0, comps=[H('做成一台转得飞快的机器', WT('L109', '做成') - 0.1, y=820, size=88)])
    foot('cv_manhattan', t3, c[109], at=1.0, comps=[H('投资人相信：会一直高速长大', t3 + 0.2, y=820, size=84)])
    t, t2 = WT('L110', '因为对手') - 0.1, WT('L110', '增长一慢') - 0.1
    info('cv_nyse', c[109], t, [H('为什么又跌掉七成？', S('L110') + 0.1, y=470, size=110, color='red'), H('近 1000 亿 → 260 多亿美元', S('L110') + 0.5, y=640, size=64, **W)], dark=0.34)
    foot('cv_usflags', t, t2, at=6.0, comps=[Chips([('对手', WT('L110', '对手') - 0.1, 'red'), ('罚单', WT('L110', '罚单') - 0.1, 'red'), ('关税', WT('L110', '关税') - 0.1, 'red')], y=820, size=84)])
    info('mk_dollars_rot', t2, c[110], [DotMatrix((10, 10), [(100, t2, ('grey')), (4, WT('L110', '四块钱') - 0.2, 'green')], x=560, y=520, r=20, gap=58, order='bt', t_in=t2), H('增长一慢', t2 + 0.1, x=1330, y=420, size=72, **W),
                                         H('¥4，不够分', WT('L110', '经不起') - 0.1, x=1330, y=560, size=110, color='red')])
    t, t2, t3 = WT('L111', '要居安思危') - 0.2, WT('L111', '今天') - 0.1, WT('L111', '一慢') - 0.1
    foot('mk_meeting', c[110], t, comps=[tag('会议画面为示意', c[110] + 0.1), H('2020 年，欢呼声还没起来', S('L111') + 0.1, y=820, size=84, **W)])
    info('mk_meeting', t, t2, [TitleCard('「居安思危」', t + 0.1, size=190)], kind='title', dark=0.32, at=5.0)
    foot('mk_courier_boxes', t2, t3, comps=[H('快的时候，什么都好', WT('L111', '快的时候') - 0.1, y=820, size=96, color='green')])
    foot('parcels_sz', t3, c[111], comps=[H('一慢，问题全冒出来', t3 + 0.1, y=820, size=96, color='red')])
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
        H('CREDITS_1', t_main + 0.2, y=285, size=25, **W), H('CREDITS_2', t_main + 0.2, y=325, size=25, **W), H('完整署名见视频简介', t_main + 0.2, y=370, size=25, **W),
        H('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=440, size=28, **W), H('MUSIC_CREDITS', t_main + 0.5, y=485, size=26, **W),
        H('资料　希音招股书、配发结果公告、2026 年第三季度业绩公告；迅销年报；伯克希尔·哈撒韦 1991、2007 年致股东信；', t_main + 0.8, y=560, size=28, **W),
        H('《晚点 LatePost》《财经》、财新、每日经济新闻、WIRED、路透社、《华尔街日报》、彭博社、英国广播公司、美联社、法新社', t_main + 0.8, y=605, size=28, **W),
        H('敲锣合影、会议、夜宵、电梯等画面为示意；工厂、仓库和街景为资料画面，与希音没有对应关系；示例账按假设估算', t_main + 1.1, y=700, size=28, color='grey'), H('本片不构成投资建议', t_main + 1.1, y=750, size=28, color='grey'),
    ], at=3.0, dark=0.36, kind='title')

    chapters = [
        dict(no='00', name='敲锣那天', short='敲锣', beats=[('约160个市场', WT('L004', '一百六十')), ('值多少钱', S('L005')), ('¥100剩¥4', WT('L006', '只有四块')), ('三个问题', S('L007'))]),
        dict(no='01', name='从婚纱开始', short='起家', beats=[('淄博许仰天', S('L009')), ('南京散伙', S('L011')), ('卖婚纱', S('L012')), ('手里没货', S('L013')), ('网红', S('L014')), ('走不动了', S('L015'))]),
        dict(no='02', name='一百件', short='一百件', beats=[('没人接的单', S('L017')), ('小单快反', S('L018')), ('工厂不干', S('L019')), ('马上结账', S('L021')), ('搬到番禺', S('L023'))]),
        dict(no='03', name='爆单', short='爆单', beats=[('居安思危', WT('L025', '我们要')), ('暂停接单', S('L027')), ('开箱视频', S('L028')), ('一亿顾客', S('L029'))]),
        dict(no='04', name='对手来了', short='对手', beats=[('Temu上线', S('L031')), ('花的钱3倍', S('L033')), ('打官司', S('L034')), ('做起平台', S('L036'))]),
        dict(no='05', name='上不了的市', short='上市难', beats=[('纽约', S('L038')), ('和解1亿美元', S('L041')), ('伦敦', S('L042')), ('没人认出他', S('L043'))]),
        dict(no='06', name='巴黎的罚单', short='罚单', beats=[('两张罚单', S('L047')), ('百年百货', S('L048')), ('欧盟立案', S('L051')), ('超快时尚法', S('L053')), ('同一天', S('L055'))]),
        dict(no='07', name='一百块去哪了', short='一百块', beats=[('缩成¥100', S('L056')), ('货本¥32', S('L057')), ('送货¥46', S('L058')), ('广告¥15', S('L059')), ('剩下¥4', S('L060')), ('广告+79%', S('L061'))]),
        dict(no='08', name='猜错的代价', short='猜错', beats=[('一款三千件', S('L064')), ('三十款', S('L065')), ('允许猜错', S('L066')), ('老吴的账', S('L068')), ('0.8对2.4', S('L072'))]),
        dict(no='09', name='快钱的账', short='快钱', beats=[('¥18对¥4', S('L074')), ('38天', S('L075')), ('一年10次', S('L076')), ('答案', S('L078')), ('75小时', S('L080'))]),
        dict(no='10', name='消失的七成', short='跌七成', beats=[('免税没了', S('L082')), ('欧洲−28%', S('L084')), ('涨了又跌了', S('L087')), ('增长停了', S('L089'))]),
        dict(no='11', name='四盏灯', short='四盏灯', beats=[('护城河', S('L091')), ('定价权', S('L092')), ('资本回报', S('L093')), ('现金流', S('L094'))]),
        dict(no='12', name='哪一类生意', short='哪类生意', beats=[('不是品牌', S('L096')), ('不是平台', S('L097')), ('是零售商', S('L098')), ('三种生意', S('L099')), ('很辛苦', S('L103')), ('巴菲特1991', S('L104'))]),
        dict(no='13', name='它会怎么死', short='怎么死', beats=[('倒过来想', S('L105')), ('仓库', S('L106')), ('路上', S('L107')), ('回答', S('L109')), ('居安思危', S('L111')), ('靠周转活着', S('L113')), ('三句话', S('L114'))]),
    ]
    starts = [0.0] + [c[k] for k in (8, 16, 24, 30, 37, 45, 55, 62, 72, 80, 89, 94, 104)] + [t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（先画能量曲线、不循环、换曲落在换章上）。Kevin MacLeod（incompetech.com，CC BY 4.0），不与其他各期重复。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    seg = lambda i, **k_: dict(file=MB + MUSIC[i] + '.mp3', credit=cr(MUSIC[i]), **k_)
    energy = [(0, 0.5), (c[7], 0.5), (c[7] + 0.4, 1.5), (c[8] - 0.3, 1.0), (c[8] + 1.0, 0.0), (c[24] - 0.5, 0.0), (S('L026'), 0.0), (S('L028'), 0.5), (c[30], 0.0), (c[37], -0.5), (c[45], 0.5), (S('L049'), -0.5),
              (c[55], 0.0), (S('L063'), -0.5), (c[72], 0.5), (S('L080'), -1.0), (c[80], 0.0), (S('L086'), 0.5), (c[89], 0.0), (c[104], 0.0), (S('L109'), 0.5), (S('L112'), 1.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hit = lambda l, note, d=0.7: dict(t=E(l) + 0.05, kind='drop', dur=d, depth=12.0, note=note)
    hits = [hit('L007', '三个问题'), hit('L025', '居安思危'), hit('L033', '三倍'), hit('L060', '就是那四块'), hit('L066', '允许自己猜错'), hit('L078', '一年转将近十次'), hit('L089', '只剩百分之一'), hit('L103', '没有老本可吃'), hit('L108', '不归他管'), hit('L113', '靠周转活着', 0.9)]
    cut = [c[8], c[24], c[45], c[55], c[72], c[89], c[104]]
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
    not_numbers = [('L004', '十块'), ('L067', '一成'), ('L078', '十块')]     # 画面写的是“几十元”“约一成”，机检只认阿拉伯数字
    return dict(hold=1.8, hold_rows=1.5, chapter_bar=True, not_numbers=not_numbers, name='几十块一件的衣服，希音怎么赚钱？', chapters=chapters, shots=shots, end=t_end, overlays=overlays, music=music)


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
