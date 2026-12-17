"""S01E03《几十块一件的衣服，希音怎么赚钱？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
缝纫、面料等画面只作“服装生产”的一般画面，不说它是希音的合作工厂；中国服装工厂车间找不到开放许可素材（缺口），
L36 用广州站前路服装批发街的照片作虚化底 + 信息图代替。希音快闪店照片不放在“基本不开实体店”那句上。

章节与画面大纲（旁白句号 → 画面）：
00 九美元一件   L01 手机购物实拍 → $9.06 价格牌 → L02 ≈ ¥63 → L03 $8.68 → $9.06、再涨 8% → L04 排队实拍 + 418 亿美元
               → L05 番禺 · 港交所 → L06–07 前两期实拍 → L08–09 三条路（点阵对比）→ L10 打包实拍 → L11 四盏灰灯 → L12 片名
01 拆开一百块   L13 拆包实拍 → L14 招股书 → L15–16 ¥100 营收、服务费 → L17–21 拆账条逐段填满（L18 插仓库实拍）
               → L22–24 希音 vs 迅销两根条 → L25 门店 vs 中心仓 → L26 每单 $39 / 履约 $17.7 → L27 实拍
02 一百件起     L28 缝纫实拍 → L29 传统时间轴 → L30 LATR 标题 → L31–32 测款返单流程 → L33 原话卡 → L34–35 200 万款、4,700 款/天
               → L36 7,500 家代工厂 → L37 合同条款 → L38 云端软件四格 → L39 实拍
03 三十六天     L40 仓库实拍 → L41 第一期打折 → L42–43 30% vs 1–2% 点阵 → L44–45 36 天、三家周转天数 → L46 存货 3%
               → L47 先收后付 → L48 现金流 > 税前利润 → L49 原话卡 → L50 结论
04 免税门关上   L51 实拍 → L52 第一阵风 → L53 $800 → L54 货机实拍 → L55 时间轴 → L56 开头的涨价 → L57 美国营收 → L58 税率滑杆
               → L59 欧盟 €3 → L60 第二阵风 → L61 油价实拍 + 履约 50.4% → L62 原话卡 → L63 上半年 → L64 账面收益
05 巴芒眼光     L65 四盏灰灯 → L66 家具城实拍 → L67–70 巴菲特原话四张卡 → L71–76 判据卡逐项亮灯（中间插实拍）
               → L77–79 再问一遍 → L80 判断卡 → L81 不荐股 → L82 拆账条重现 → L83 包裹墙 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (StackBar, PriceTag, DotMatrix, Timeline, BarChart, CrossSection, QuoteCard, VerdictCard, TitleCard,
                        Headline, CarryTag, CompareTable, SliderGauge)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 1983 年度致股东信')
PRO = '全球发售招股书（2026 年 8 月）'
INT = '2026 年中期报告'


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    c = {k: cut(f'L{k:02d}', f'L{k + 1:02d}') for k in range(1, 83)}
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

    # ================================================================ 00 九美元一件
    t1, t2 = WT('L01', '希音美国'), WT('L01', '平均标价')
    foot('mk_phone_hands', 0.0, t1)
    foot('mk_couple_laptop', t1, t2)
    p906 = WT('L01', '九美元')
    info('mk_phone_keys', t2, c[3], [
        PriceTag(p906, 9.06, '', prefix='$', dec=2, title='希音美国站 · 女装类前 100 款均价', x=1000, y=420, scale=1.25),
        Headline('彭博社统计 · 2025 年 4 月 22 日', p906 + 0.4, x=1000, y=630, size=30, color='grey'),
        Headline('≈ ¥63', WT('L02', '六十多块'), x=1000, y=730, size=72, color='white'),
        Headline('按 1 美元 ≈ 7 元粗算', WT('L02', '六十多块') + 0.4, x=1000, y=805, size=28, color='grey'),
        PriceTag(WT('L03', '涨过一次'), 8.68, '', prefix='$', dec=2, title='4 月 22 日涨价前', x=380, y=440, scale=0.9),
        Headline('→', WT('L03', '涨过一次') + 0.3, x=680, y=455, size=90, color='yellow'),
        Headline('→', WT('L03', '三天后'), x=1320, y=455, size=90, color='red'),
        Headline('4 月 25 日', WT('L03', '三天后'), x=1600, y=380, size=40, color='white'),
        Headline('女装类平均', WT('L03', '女装类'), x=1600, y=450, size=40, color='white'),
        Headline('再涨 8%', WT('L03', '百分之八'), x=1600, y=540, size=72, color='red'),
        Headline('为了应对美国即将加征的关税', WT('L03', '为了应对'), x=1600, y=630, size=30, color='grey'),
    ], dark=0.45)
    t = WT('L04', '二〇二五')
    foot('shein_line_miami', c[3], t, comps=[CarryTag('衣服便宜，生意很大', WT('L04', '生意却'))])
    info('mk_courier_stack', t, c[4], [
        Headline('希音 · 2025 年', t + 0.1, y=250, size=48, color='white'),
        PriceTag(WT('L04', '四百一十八亿'), 418, '亿美元', prefix='', title='营收', x=960, y=440, scale=1.15, rolling=True, hang=False),
        Headline('约 160 个市场', WT('L04', '一百六十'), x=560, y=720, size=60),
        Headline('活跃顾客 2.73 亿', WT('L04', '两亿七千'), x=1360, y=720, size=60),
    ], at=1.0)
    t = WT('L05', '二〇二六')
    foot('panyu_ave', c[4], t, comps=[CarryTag('2012 年在中国起步 · 内地主要经营地：广州番禺', WT('L05', '主要经营地'))])
    foot('hkex_doors_2026', t, c[5], comps=[CarryTag('2026 年 9 月 1 日 · 香港交易所上市', WT('L05', '香港交易所'))])
    foot('e1_row', c[5], c[6])
    t1, t2 = WT('L07', '每天少卖'), WT('L07', '第二期')
    foot('e1_rackbags', c[6], t1, comps=[CarryTag('第一期 · 街边服装店：货压在店里', WT('L07', '压在店里'))])
    foot('e1_racks', t1, t2, comps=[CarryTag('每天少卖 2–3 单，就可能白干一个月', t1 + 0.2)])
    t3 = WT('L07', '靠规模')
    foot('st_teestack', t2, t3, comps=[CarryTag('第二期 · 优衣库：很多商品一批约 100 万件', WT('L07', '一百万件'))])
    foot('st_tops', t3, c[7], comps=[CarryTag('靠规模把成本压低', t3 + 0.2)])
    X3 = (380, 960, 1540)
    s8 = S('L08')
    info('mk_unbox_clothes', c[7], c[9], [
        Headline('街边服装店', s8 + 0.1, x=X3[0], y=250, size=48, color='white'),
        Headline('先进货，压在店里', s8 + 0.1, x=X3[0], y=320, size=32, color='grey'),
        Headline('优衣库', s8 + 0.3, x=X3[1], y=250, size=48, color='white'),
        Headline('一批约 100 万件', s8 + 0.3, x=X3[1], y=320, size=32, color='grey'),
        DotMatrix((100, 100), [(10000, s8 + 0.5, 'green')], x=X3[1], y=560, r=1.25, gap=3.2, order='tb', t_in=s8 + 0.3, dim=0.3),
        Headline('希音', WT('L08', '第三条路'), x=X3[2], y=250, size=48),
        Headline('第一批只做 100–200 件', WT('L08', '一两百件'), x=X3[2], y=320, size=32, color='yellow'),
        DotMatrix((1, 2), [(2, WT('L08', '一两百件'), 'yellow')], x=X3[2], y=560, r=4, gap=10, t_in=WT('L08', '一两百件')),
        Headline('↑ 只有 1–2 个点', WT('L08', '一两百件') + 0.4, x=X3[2], y=610, size=32, color='yellow'),
        Headline('每个点 = 100 件', WT('L08', '一两百件') + 0.5, y=760, size=28, color='grey'),
        Headline('单子小', WT('L09', '单子这么小'), x=X3[0], y=880, size=52, color='white'),
        Headline('卖得便宜', WT('L09', '卖得这么便宜'), x=X3[1], y=880, size=52, color='white'),
        Headline('做得很大', WT('L09', '做得这么大'), x=X3[2], y=880, size=52, color='white'),
    ], dark=0.42)
    t = WT('L10', '再看看')
    foot('mk_tape_box', c[9], t, comps=[CarryTag('拆开希音的 ¥100 营收', WT('L10', '一百块'))])
    foot('mk_seal_box', t, c[10], comps=[CarryTag('好在哪 · 难在哪', WT('L10', '好在哪'))])
    info('shein_popup1', c[10], c[11], [
        VerdictCard([('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)],
                    title='巴菲特和芒格看生意的四个判据', x=960, y=500, w=1000, t_in=WT('L11', '巴菲特')),
    ])
    info('mk_phone_hands', c[11], c[12], [TitleCard('看懂「身边的生意」', WT('L12', '欢迎'), sub='第 3 集 · 几十块一件的衣服，希音怎么赚钱？',
                                                   y=480, size=120)], kind='title', dark=0.4, at=8.0)

    # ================================================================ 01 拆开一百块
    foot('mk_unbox_clothes', c[12], c[13], comps=[CarryTag('一件衣服的成本：不公布', WT('L13', '不公布'))])
    info('hkex_exsq_a', c[13], c[14], [
        Headline('希音国际控股有限公司 · 全球发售招股书', WT('L14', '招股书') - 0.6, y=430, size=56),
        Headline('SHEIN Global Holdings Limited · Global Offering', WT('L14', '招股书'), y=520, size=32, color='white'),
        Headline('香港交易所披露 · 2026 年 8 月 24 日', WT('L14', '招股书') + 0.3, y=585, size=30, color='grey'),
    ])
    s16 = S('L16')
    info('mk_dollars_rot', c[14], c[16], [
        Headline('¥100 营收', WT('L15', '一百块营收'), y=380, size=120, out=s16 - 0.2),
        Headline('按希音 2025 年全年的整体比例摊开', WT('L15', '整体比例'), y=520, size=44, color='white', out=s16 - 0.2),
        Headline('注意：营收不是标价，各国销售税不在里面', WT('L15', '注意'), y=620, size=40, color='grey', out=s16 - 0.2),
        StackBar('希音 2025 年 · ¥100 营收从哪来', [
            ('卖自营商品', 88.7, 'green', s16 + 0.4), ('平台服务费', 11.3, 'grey', WT('L16', '服务费')),
        ], x=960, y=430, t_in=s16 + 0.1, note='服务费：主要是第三方商家在希音平台上开店交的'),
        Headline('服务费没有货本 → 整体货本比例显得低一些', WT('L16', '没有货本'), y=760, size=48),
    ], at=1.0)

    # 拆账条：所有镜头共用同一组时刻，切回来时已经说过的段直接是满的
    cost, fulf, mkt = WT('L17', '三十二块'), WT('L18', '四十六块'), WT('L19', '十五块')
    tech, adm, prof = WT('L20', '技术'), WT('L20', '管理'), WT('L21', '四块')

    def bar(t_in, y=470, title='希音 ¥100 营收 · 按 2025 年全年整体比例拆开'):
        return StackBar(title, [
            ('货本', 32.1, 'green', cost), ('履约', 45.6, 'red', fulf), ('营销', 14.8, ('white', 0.8), mkt),
            ('技术', 2.1, ('white', 0.6), tech), ('管理', 1.3, ('white', 0.45), adm), ('经营利润', 4.1, 'yellow', prof),
        ], x=960, y=y, t_in=t_in, note='比例 = 2025 年各项费用 ÷ 营收；是平均数，不是单件成本')

    t18 = WT('L18', '仓库')
    info('mk_fabric_white', c[16], t18, [
        bar(S('L17') - 0.2),
        Headline('第一笔：货本 · 从工厂和供应商买进商品', WT('L17', '主要是'), y=800, size=44, color='white', out=S('L18') - 0.1),
        Headline('第二笔最大：履约 · 把货送到顾客手里', WT('L18', '履约'), y=800, size=48),
    ], at=2.0)
    foot('mk_warehouse', t18, c[18], comps=[CarryTag('履约 ≈ ¥45.6：仓库和人手 · 运费 · 包装 · 关税', t18 + 0.2)])
    info('mk_fabric_white', c[18], c[21], [
        bar(c[18]),
        Headline('第三笔：营销 · 广告和推广，让你先看到它', WT('L19', '花在'), y=800, size=44, color='white', out=S('L20') - 0.1),
        Headline('技术 ¥2.1 + 管理 ¥1.3', WT('L20', '技术'), y=800, size=44, color='white', out=S('L21') - 0.1),
        Headline('经营利润 ≈ ¥4', prof + 0.1, y=800, size=72),
    ], at=6.0)
    t23 = S('L23'); t24 = WT('L24', '履约')

    def two_bars(t_in):
        return [
            StackBar('希音 · 2025 年', [
                ('货本', 32.1, 'green', t_in), ('履约', 45.6, 'red', t_in), ('营销等', 18.2, ('white', 0.6), t_in), ('利润', 4.1, 'yellow', t_in),
            ], x=960, y=330, h=90, t_in=t_in, val_size=40, name_size=28),
            StackBar('迅销（优衣库）· 2026 财年 · 同样按营收拆', [
                ('货本', 44.8, 'green', WT('L22', '四十五块')), ('员工、门店、物流、广告等', 37.1, ('white', 0.6), WT('L22', '四十五块') + 0.4),
                ('利润', 18.1, 'yellow', WT('L22', '十八块')),
            ], x=960, y=660, h=90, t_in=WT('L22', '换成'), val_size=40, name_size=28, note='每 ¥100 营收；迅销数据见第二期'),
        ]
    info('st_teestack', c[21], c[24], [
        *two_bars(S('L22') - 0.1),
        Headline('货本少 ¥12.7', WT('L23', '货本少了'), x=560, y=900, size=48, color='green'),
        Headline('利润少 ¥14', WT('L23', '利润却'), x=1360, y=900, size=48, color='red'),
        Headline('钱去哪儿了？', WT('L23', '钱去哪儿'), y=900, size=48, out=t24 - 0.3),
        Headline('答案：履约 ¥45.6', t24, y=900, size=48, color='red'),
    ], at=1.0, dark=0.42)
    t1, t2, t3 = WT('L25', '顾客自己'), WT('L25', '希音基本'), WT('L25', '二〇二五')
    foot('mk_trucks', c[24], t1, comps=[CarryTag('优衣库：货成批运进店里，顾客自己走进来拿', WT('L25', '成批'))])
    foot('st_ribbed_stack', t1, t2)
    foot('mk_phone_keys', t2, t3, at=4.0, comps=[CarryTag('希音：基本不开实体店', t2 + 0.05)])
    info('mk_parcel_clerk', t3, c[25], [
        Headline('2025 年 · 九成以上的营收', WT('L25', '九成以上'), y=300, size=60),
        Headline('来自存在中国内地中心仓的商品', WT('L25', '中心仓') - 0.4, y=380, size=40, color='white'),
        CrossSection([('中心仓', '中国内地', WT('L25', '中心仓')), ('一单一单', '打包寄出', WT('L25', '一单一单')),
                      ('全世界', '约 160 个市场', WT('L25', '全世界'))], x=960, y=620, w=1400, box_h=130),
    ], at=1.0)
    info('mk_courier_boxes', c[25], c[26], [
        Headline('2025 年', S('L26') + 0.1, x=520, y=250, size=40, color='white'),
        PriceTag(WT('L26', '十亿七千八百万'), 10.78, '亿单', prefix='', dec=2, title='一共送出', x=520, y=420, rolling=True, hang=False),
        PriceTag(WT('L26', '三十九美元'), 39, '', prefix='≈ $', title='每单营收', x=1380, y=420, hang=False),
        Headline('营收 418 亿美元 ÷ 10.78 亿单', WT('L26', '三十九美元') + 0.4, x=1380, y=600, size=28, color='grey'),
        StackBar('每单 ≈ $38.8 里', [('履约', 17.7, 'red', WT('L26', '十七点七')), ('其他', 21.1, ('white', 0.45), WT('L26', '十七点七') + 0.3)],
                 fmt='${:.1f}', x=960, y=780, w=1300, h=80, t_in=WT('L26', '其中'), val_size=40, name_size=28,
                 note='订单数含平台第三方商家的订单'),
    ], at=1.0)
    t = WT('L27', '多出来')
    foot('st_tops', c[26], t, at=2.0, comps=[CarryTag('省掉：门店的房租和店员', WT('L27', '房租'))])
    foot('mk_door_delivery', t, c[27], comps=[CarryTag('多出来：一个个跨洋包裹 · 2025 年共 10.78 亿单', WT('L27', '跨洋包裹'))])

    # ================================================================ 02 一百件起
    t = WT('L28', '先看')
    foot('mk_sew_needle', c[27], t)
    foot('mk_sketch', t, c[28])
    info('mk_designer_desk', c[28], c[29], [
        Timeline('传统做法：先预测，再下大单', ['提前几个月预测', '一次下大单', '生产', '上架'], WT('L29', '提前'),
                 window=(0, 1, WT('L29', '再一次'), 'yellow'), deadline=(3, WT('L29', '潮流'), '潮流可能已经变了'),
                 x=960, y=470, cell=(390, 66)),
    ], at=0.0)
    info('mk_photoshoot', c[29], c[30], [
        TitleCard('大规模、自动化地「测款」，再「返单」', WT('L30', '大规模'), sub='招股书英文：Large-scale Automated Test and Reorder（LATR）',
                  t_sub=WT('L30', '大规模') + 0.6, size=92, sub_color='white'),
    ], kind='title', dark=0.42, at=0.0)
    info('mk_photoshoot', c[30], c[32], [
        CrossSection([('小单', '第一批 100–200 件', WT('L31', '一百到两百')), ('上架', '实时看顾客反应', WT('L31', '实时')),
                      ('卖得好', '马上追加 · 最快 5 天补货', WT('L32', '卖得好')), ('卖不动', '损失只是这一两百件', WT('L32', '卖不动'))],
                     x=960, y=470, w=1680, box_h=150, title='希音：先测款，再返单'),
        Headline('最快 5 天补上货', WT('L32', '五天'), x=560, y=760, size=56, color='green'),
        Headline('不压一大批货', WT('L32', '这一两百件'), x=1360, y=760, size=56, color='white'),
    ], at=1.0)
    info('mk_photoshoot', c[32], c[33], [
        QuoteCard('The test and reorder strategy is not novel, but it is highly challenging to implement it at scale with cost efficiency.',
                  '“测款再返单”的策略并不新，\n但要大规模、低成本地做到，难度很高。', '希音', PRO + ' · 公司自述', S('L33') + 0.1,
                  t_zh=WT('L33', '先测款'), x=960, y=500, w=1500),
    ], dark=0.4)
    s34 = S('L34')
    info('mk_fabric_white', c[33], c[35], [
        Headline('截至 2025 年底 · 可挑选的服装款式', s34 + 0.3, y=230, size=40, color='white', out=S('L35') - 0.2),
        DotMatrix((20, 50), [(1000, WT('L34', '两百万'), 'green')], x=960, y=470, r=5, gap=17, order='lr', t_in=s34 + 0.3, dim=0.25,
                  out=S('L35') - 0.2),
        Headline('200 万+ 款', WT('L34', '两百万'), y=700, size=88, out=S('L35') - 0.2),
        Headline('每个点 = 2,000 款 · 同一款衣服的三种颜色算三个款式', WT('L34', '两百万') + 0.5, y=780, size=28, color='grey', out=S('L35') - 0.2),
        Headline('2026 年 1–3 月 · 平均每天上新', S('L35') + 0.1, y=230, size=40, color='white'),
        PriceTag(WT('L35', '四千七百'), 4700, '款 / 天', prefix='', title='约', x=960, y=500, scale=1.3, rolling=True, hang=False),
    ], at=7.0, dark=0.45)
    t = WT('L36', '二〇二五')
    foot('mk_sew_needle2', c[35], t, comps=[CarryTag('大多由合作的代工厂生产', WT('L36', '代工厂'))])
    info('gz_zhanqian', t, c[37], [
        PriceTag(WT('L36', '七千五百'), 7500, '家', prefix='', title='2025 年 · 合作代工厂超过', x=960, y=300, rolling=True, hang=False),
        Headline('多数是中小企业', WT('L36', '中小企业'), y=480, size=56, out=S('L37') - 0.1),
        CompareTable(['希音的标准合同'], [('最低采购量', ['不设'], WT('L37', '最低采购量')), ('只给希音一家做', ['不要求'], WT('L37', '只给'))],
                     x=960, y=660, w=1100, title=None),
    ], dark=0.42)
    info('mk_data_screens', c[37], c[38], [
        Headline('希音免费提供的云端软件', WT('L38', '免费'), y=250, size=56),
        CrossSection([('接单', '', WT('L38', '接单')), ('生产', '', WT('L38', '生产')), ('质检', '', WT('L38', '质检')), ('发货', '', WT('L38', '发货'))],
                     x=960, y=440, w=1400, box_h=110, caption=None),
        Headline('擅长什么', WT('L38', '擅长'), x=480, y=650, size=48, color='white'),
        Headline('报价多少', WT('L38', '报价'), x=960, y=650, size=48, color='white'),
        Headline('还有多少产能', WT('L38', '产能'), x=1440, y=650, size=48, color='white'),
        Headline('→ 自动分配订单', WT('L38', '自动分配'), y=790, size=64),
    ], dark=0.38)
    t = WT('L39', '代工厂接的')
    foot('mk_fabric_blue', c[38], t, comps=[CarryTag('订单都从同一个平台来 · 每天约 4,700 个新款', WT('L39', '同一个平台'))])
    foot('mk_sew_needle', t, c[39], comps=[CarryTag('按希音的说法：单子小，活儿更稳、机器更满', WT('L39', '活儿'))])

    # ================================================================ 03 三十六天
    foot('mk_courier_stack', c[39], c[40], comps=[CarryTag('小单快反，省下的是：库存', WT('L40', '是库存'))])
    t1, t2 = WT('L41', '打折'), WT('L41', '甚至')
    foot('e1_bundles', c[40], t1, comps=[CarryTag('第一期：服装店最怕押错货', WT('L41', '押错货'))])
    foot('e1_bargain', t1, t2, comps=[CarryTag('卖不掉的只能打折', t1 + 0.1)])
    foot('e1_rackbags', t2, c[41], at=2.5, comps=[CarryTag('甚至一直压在手里', t2 + 0.1)])
    t42 = WT('L42', '百分之三十')
    info('mk_tokyo_port', c[41], c[43], [
        Headline('服装行业 · 库存浪费率', S('L42') + 0.2, x=520, y=230, size=44, color='white'),
        DotMatrix((10, 10), [(30, t42, 'red')], x=520, y=520, r=13, gap=38, order='tb', t_in=S('L42') + 0.2, dim=0.3),
        Headline('平均高达 30%', t42 + 0.1, x=520, y=800, size=60, color='red'),
        Headline('灼识咨询行业报告 · 由希音委托 · 见招股书', t42 + 0.5, x=520, y=870, size=24, color='grey'),
        Headline('希音 · 2025 年', S('L43') + 0.1, x=1400, y=230, size=44, color='white'),
        DotMatrix((10, 10), [(2, WT('L43', '百分之一到二'), 'red')], x=1400, y=520, r=13, gap=38, order='tb', t_in=S('L43') + 0.1, dim=0.3),
        Headline('卖不掉的：百分之几', WT('L43', '百分之几'), x=1400, y=800, size=48, color='green'),
        Headline('存货减值和跌价损失 ≈ 货本的 1–2%', WT('L43', '百分之一到二'), x=1400, y=870, size=28, color='white'),
    ], at=1.0, dark=0.42)
    info('mk_parcel_clerk', c[43], c[45], [
        PriceTag(WT('L44', '三十六天'), 36, '天', prefix='', title='希音自己公布 · 2025 年存货平均周转一次', x=960, y=440, scale=1.2,
                 hang=False, out=S('L45') - 0.2),
        BarChart('存货周转天数（用上一期同一公式算）', [
            ('希音 · 2025 年', 37.5, 'green', WT('L45', '三十七八天'), '约 37.5 天'),
            ('迅销 · 2026 财年', 116, 'grey', WT('L45', '一百一十六天'), '约 116 天'),
            ('森马服饰 · 2025 年', 147, 'grey', WT('L45', '一百四十七天'), '约 147 天'),
        ], lo=0, hi=160, x=960, y=520, w=1500, label_w=400, t_in=S('L45') + 0.1,
            caption='公式：年初年末平均存货 ÷ 全年货本 × 365；希音自报的 36 天按季末平均、360 天算'),
    ], at=7.0)
    t = WT('L46', '二〇二五年底')
    foot('mk_deliver_woman', c[45], t, at=4.0, comps=[CarryTag('货待得短，压住的钱就少', WT('L46', '压住'))])
    info('mk_cranes', t, c[46], [
        Headline('希音 · 2025 年底', t + 0.1, y=230, size=44, color='white'),
        DotMatrix((10, 10), [(3, WT('L46', '百分之三'), 'yellow')], x=560, y=540, r=14, gap=40, order='tb', t_in=t + 0.1, dim=0.35),
        Headline('每个点 = 全年营收的 1%', WT('L46', '百分之三') + 0.4, x=560, y=800, size=28, color='grey'),
        PriceTag(WT('L46', '十二亿六千万'), 12.6, '亿美元', prefix='', dec=1, title='存货', x=1330, y=440, rolling=True, hang=False),
        Headline('≈ 全年营收的 3%', WT('L46', '百分之三'), x=1330, y=660, size=60),
    ], at=1.0)
    info('mk_card_pay', c[46], c[47], [
        Headline('钱的进出', S('L47') + 0.2, y=250, size=48, color='white'),
        CrossSection([('顾客下单', '绝大多数当场付钱', WT('L47', '下单时')), ('货在仓库', '平均约 36 天', WT('L47', '而它欠')),
                      ('付给供应商和物流商', '平均约 34 天后', WT('L47', '三十四天'))], x=960, y=500, w=1600, box_h=140),
        Headline('先收钱，后付钱', WT('L47', '三十四天') + 0.6, y=760, size=64),
    ], at=1.0)
    info('mk_dollars_flip', c[47], c[48], [
        Headline('生意做大，不用先垫一大笔钱', WT('L48', '并不需要'), y=250, size=52, color='white'),
        BarChart('希音 · 2025 年（亿美元）', [
            ('经营活动现金流', 28.4, 'green', WT('L48', '二十八亿'), '28.4'),
            ('税前利润', 25.1, ('white'), WT('L48', '税前利润'), '25.1'),
        ], lo=0, hi=32, x=960, y=540, w=1500, label_w=420, t_in=WT('L48', '二〇二五'), fmt='{:g}'),
        Headline('现金比利润还多', WT('L48', '还多'), y=820, size=64),
    ], at=1.0)
    info('hkex_forum_night', c[48], c[49], [
        QuoteCard('Our competitive advantage stems from the efficiency gains of high inventory turnover, rather than cost compression '
                  'at the individual product level.', '我们的竞争优势，来自高库存周转带来的效率，\n而不是压低每一件商品的成本。', '希音',
                  INT + ' · 公司自述', S('L49') + 0.1, t_zh=WT('L49', '它的竞争优势'), x=960, y=500, w=1500),
    ], dark=0.38)
    info('mk_courier_boxes', c[49], c[50], [
        Headline('利润薄', WT('L50', '每一百块'), x=560, y=380, size=88, color='red'),
        Headline('每 ¥100 营收 · 经营利润约 ¥4', WT('L50', '四块'), x=560, y=490, size=36, color='white'),
        Headline('周转快', WT('L50', '压在货上'), x=1360, y=380, size=88, color='green'),
        Headline('压在货上的钱 · 一年约 10 次', WT('L50', '十次'), x=1360, y=490, size=36, color='white'),
        Headline('360 天 ÷ 36 天 ≈ 10 次', WT('L50', '十次') + 0.5, x=1360, y=560, size=28, color='grey'),
    ], at=4.0)

    # ================================================================ 04 免税门关上
    t = WT('L51', '外面')
    foot('mk_warehouse', c[50], t, at=10.0, comps=[CarryTag('¥100 里只剩 ¥4：实在太薄', WT('L51', '四块'))])
    foot('mk_courier_dolly', t, c[51], comps=[CarryTag('一点风吹草动，就可能吹走一半', WT('L51', '吹走'))])
    info('cbp_jfk_imf', c[51], c[52], [TitleCard('第一阵风：「美国」', S('L52'), size=120)], kind='title', dark=0.42)
    info('cbp_jfk_imf', c[52], c[53], [
        Headline('美国原来的规定', S('L53') + 0.1, y=250, size=44, color='white'),
        PriceTag(WT('L53', '八百美元'), 800, '', prefix='$', title='寄进美国、价值低于', x=960, y=440, scale=1.2, hang=False),
        Headline('免交进口关税', WT('L53', '免交'), y=680, size=72, color='green'),
    ], dark=0.45)
    foot('mk_plane_land', c[53], c[54], at=4.0, comps=[CarryTag('过去：希音发往美国的商品，绝大部分靠这条规定进口', WT('L54', '绝大部分'))])
    info('mk_unload', c[54], c[55], [
        Timeline('美国：$800 以下包裹的免税，取消了', ['2025 年 4 月', '5 月', '6 月', '7 月', '8 月', '9 月'], S('L55'),
                 window=(1, 5, WT('L55', '五月二日'), 'red'), x=960, y=420, cell=(230, 54)),
        Headline('5 月 2 日起：中国商品', WT('L55', '五月二日'), x=620, y=620, size=48),
        Headline('8 月 29 日起：所有国家', WT('L55', '八月底'), x=1300, y=620, size=48),
    ], at=2.0)
    info('mk_phone_keys', c[55], c[56], [
        Headline('希音：把大部分新增的税费，加进售价', WT('L56', '大部分'), y=240, size=48),
        Headline('开头说的涨价：在免税取消之前', WT('L56', '开头'), y=330, size=40, color='white'),
        PriceTag(WT('L56', '开头'), 8.68, '', prefix='$', dec=2, title='4 月 22 日涨价前', x=420, y=560, scale=0.8, hang=False),
        PriceTag(WT('L56', '开头') + 0.3, 9.06, '', prefix='$', dec=2, title='4 月 22 日涨价后', x=900, y=560, scale=0.8, hang=False),
        Headline('4 月 25 日 · 女装再涨 8%', WT('L56', '开头') + 0.6, x=1450, y=540, size=40, color='red'),
        Headline('5 月 2 日 · 免税取消', WT('L56', '免税取消'), x=1450, y=620, size=40, color='yellow'),
    ], at=6.0, dark=0.45)
    info('shein_line_miami', c[56], c[57], [
        BarChart('希音 · 美国营收（亿美元）', [
            ('2024 年', 104.6, 'grey', WT('L57', '上一年'), '104.6'),
            ('2025 年', 101.0, 'red', WT('L57', '降到了'), '101.0'),
        ], lo=0, hi=120, x=960, y=420, w=1400, label_w=300, t_in=S('L57') + 0.1, fmt='{:g}'),
        Headline('占全部营收：27.0% → 24.1%', WT('L57', '占全部'), y=700, size=64),
    ], dark=0.42)
    info('mk_tokyo_port', c[57], c[58], [
        SliderGauge('从中国发往美国的商品 · 要交的税率', 0, 100, [(WT('L58', '百分之十'), 10), (WT('L58', '八十七点五'), 87.5)],
                    red=(10, '最低 10%', WT('L58', '百分之十')), x=960, y=460, w=1400, unit='%', dec=1, tick_dec=0,
                    t_val=WT('L58', '百分之十'),
                    caption='截至 2026 年 8 月招股书发布时 · 按商品不同'),
        Headline('10% 到 87.5% 不等', WT('L58', '不等'), y=760, size=64),
    ], at=1.0)
    t = WT('L59', '二〇二六')
    foot('berlaymont_a', c[58], t, comps=[CarryTag('欧洲 ≈ 希音营收的三分之一', WT('L59', '三分之一'))])
    info('berlaymont_b', t, c[59], [
        Headline('2026 年 7 月 1 日起', t + 0.1, y=250, size=48, color='white'),
        Headline('欧盟：€150 以下包裹，不再免关税', WT('L59', '一百五十欧元'), y=340, size=52),
        PriceTag(WT('L59', '三欧元'), 3, '', prefix='€', title='包裹里每有一类商品，先收', x=960, y=580, scale=1.2, hang=False),
    ], dark=0.45)
    info('mk_cranes', c[59], c[60], [TitleCard('第二阵风：「运费」', S('L60'), size=120)], kind='title', dark=0.42, at=6.0)
    t = WT('L61', '这一季')
    foot('mk_petro_night', c[60], t, comps=[CarryTag('2026 年第二季度：中东局势紧张，油价和运费猛涨', WT('L61', '油价'))])
    info('mk_petro_lit', t, c[61], [
        BarChart('履约费用 ÷ 营收', [
            ('2025 年全年', 45.6, 'grey', t + 0.1, '45.6%'),
            ('2026 年第二季度', 50.4, 'red', WT('L61', '一半'), '50.4%'),
        ], lo=0, hi=60, x=960, y=440, w=1400, label_w=380, t_in=t + 0.1),
        Headline('一半的营收，花在履约上', WT('L61', '一半') + 0.3, y=720, size=64),
    ], at=1.0)
    info('mk_trucks', c[61], c[62], [
        QuoteCard('We made a deliberate decision to absorb these costs – which we view as transitory – rather than pass them through '
                  'to consumers.', '我们有意选择自己承担这些成本——我们认为它们是暂时的——\n而不是转嫁给消费者。', '希音', INT,
                  S('L62') + 0.1, t_zh=WT('L62', '暂时的') - 0.6, x=960, y=500, w=1560),
    ], at=6.0, dark=0.4)
    info('mk_dollars_rot', c[62], c[63], [
        BarChart('2026 年上半年 · 比上年同期', [
            ('营收', 1.0, 'grey', WT('L63', '百分之一'), '+1.0%'),
            ('经营利润', -52.9, 'red', WT('L63', '少了一半多'), '−52.9%'),
        ], lo=-60, hi=10, x=960, y=420, w=1400, label_w=300, t_in=S('L63') + 0.1, fmt='{:g}%'),
        Headline('每 ¥100 营收：经营利润只剩 ¥2.4', WT('L63', '两块四'), y=720, size=60),
    ], at=5.0)
    info('hkex_exsq_b', c[63], c[64], [
        Headline('同一时期：净利润 +111.7%', WT('L64', '翻了一倍多'), y=300, size=60, color='white'),
        Headline('主要是一笔账面收益', WT('L64', '账面收益'), y=420, size=60),
        Headline('上市前发行的可转换可赎回优先股，重新估值后记了一大笔收益', WT('L64', '优先股'), y=530, size=36, color='white'),
        Headline('和卖衣服无关', WT('L64', '和卖衣服'), y=680, size=72, color='red'),
    ], dark=0.45)

    # ================================================================ 05 巴芒眼光
    G4 = [('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)]
    info('shein_warsaw_store', c[64], c[65], [VerdictCard(G4, title='巴芒判据 · 希音', x=960, y=500, w=1000, t_in=S('L65') + 0.1)])
    foot('nfm_kc', c[65], c[66], comps=[CarryTag('伯克希尔 1983 年致股东信 · 内布拉斯加家具城', WT('L66', '一九八三'))])
    Q = [('One question I always ask myself in appraising a business is how I would like, assuming I had ample capital and skilled '
          'personnel, to compete with it.', '评估一门生意时，我总会问自己：\n假如我有充足的资本和能干的人手，我愿不愿意跟它竞争？', 'L67', '评估'),
         ('I’d rather wrestle grizzlies than compete with Mrs. B and her progeny.', '我宁可去跟灰熊摔跤，\n也不愿跟 B 夫人和她的子孙竞争。', 'L68', '宁可'),
         ('They buy brilliantly, they operate at expense ratios competitors don’t even dream about, and they then pass on to their '
          'customers much of the savings.', '他们进货精明，费用率低到对手想都不敢想，\n又把省下来的钱，很大一部分让给了顾客。', 'L69', '进货'),
         ('It’s the ideal business – one built upon exceptional value to the customer that in turn translates into exceptional '
          'economics for its owners.', '这是理想的生意：建立在给顾客的非凡价值上，\n再反过来变成店主的出色收益。', 'L70', '这是理想')]
    for k, (en, zh, lid, w) in enumerate(Q):
        n = int(lid[1:])
        extra = [Headline('同一封信：只有一个门店，一年卖出 1 亿多美元；家具、地毯、家电的销量超过奥马哈所有对手之和', WT(lid, w) + 1.2,
                          y=800, size=32, color='white')] if lid == 'L68' else []
        info('mk_fabric_white', c[n - 1], c[n], [
            QuoteCard(en, zh, *BUFFETT, c[n - 1] + 0.1, t_zh=WT(lid, w), x=960, y=500, w=1560), *extra,
        ], dark=0.38, at=6.0 + k * 0.01)

    moat, price, roe, cash = WT('L72', '黄灯'), WT('L73', '红灯'), WT('L74', '黄灯'), WT('L75', '绿灯')
    ITEMS = [('护城河', 'yellow', '200 万+ 款测款返单、7,500+ 家工厂；但工厂不独家', moat),
             ('定价权', 'red', '低价就是卖点：关税、运费一涨就两头为难', price),
             ('资本回报', 'yellow', '货只压营收的 3%；但每 ¥100 营收只赚约 ¥4', roe),
             ('现金流', 'green', '2025 年经营现金流 28 亿多美元；现金资源 152 亿美元', cash)]

    def verdict(t_in, x=960, y=500, w=1500, items=ITEMS, title='巴芒判据 · 希音'):
        return VerdictCard(items, title=title, x=x, y=y, w=w, t_in=t_in)

    t72 = WT('L72', '但这些工厂')
    info('shein_warsaw_store', c[70], t72, [verdict(S('L71'))], dark=0.42)
    foot('mk_fabric_red', t72, c[72], at=4.0, comps=[CarryTag('工厂不是希音独家的 · 招股书：面对激烈的竞争', t72 + 0.2)])
    t73 = WT('L73', '关税涨了')
    info('shein_warsaw_store', c[72], t73, [verdict(c[72])], dark=0.42)
    foot('shein_popup2', t73, c[73], comps=[CarryTag('关税涨了：税加进售价，美国营收往下走 · 运费涨了：自己扛', t73 + 0.2)])
    t74 = WT('L74', '可每一百块')
    info('shein_warsaw_store', c[73], t74, [verdict(c[73])], dark=0.42)
    foot('mk_dollars_rot', t74, c[74], at=2.0, comps=[CarryTag('利润薄；上市前账面结构特殊：没法按股东权益算回报', t74 + 0.2)])
    t75 = WT('L75', '到二〇二六')
    info('shein_warsaw_store', c[74], t75, [verdict(c[74])], dark=0.42)
    foot('mk_dollars_flip', t75, c[75], at=3.0, comps=[CarryTag('2026 年 6 月底：现金、存款和短期投资共 152 亿美元', WT('L75', '一百五十二亿'))])
    info('shein_warsaw_store', c[75], c[76], [
        verdict(c[75]),
        Headline('一绿 · 两黄 · 一红', S('L76'), y=900, size=64),
    ], dark=0.42)
    info('mk_tokyo_port', c[76], c[77], [
        TitleCard('你愿不愿意跟「希音」竞争？', S('L77') + 0.1, sub='假如给你充足的资本和能干的人手', t_sub=WT('L77', '给你'), size=100, sub_color='white'),
    ], kind='title', dark=0.42, at=8.0)
    foot('mk_seal_box', c[77], c[78], at=5.0, comps=[CarryTag('效率是真的：36 天周转一次，卖不掉的只有百分之几', WT('L78', '三十六天'))])
    t = WT('L79', '规则变了')
    foot('cbp_jfk_imf', c[78], t, comps=[CarryTag('利润很薄 · 低价有一部分靠 $800 以下免税', WT('L79', '免税规则'))])
    foot('mk_petro_lit', t, c[79], at=8.0, comps=[CarryTag('规则变了、运费涨了：不由它说了算', t + 0.2)])
    info('shein_popup2', c[79], c[80], [
        Headline('我们的判断', S('L80') + 0.1, y=220, size=44, color='white'),
        Headline('效率很高的生意', WT('L80', '效率很高'), y=340, size=64, color='green'),
        Headline('省下来的钱，确实让给了顾客', WT('L80', '省下来'), y=450, size=52, color='green'),
        Headline('还没能稳定地变成股东的出色收益', WT('L80', '还没能'), y=560, size=52, color='red'),
        Headline('每 ¥100 营收的经营利润：2025 年 ¥4.1 → 2026 年上半年 ¥2.4', WT('L80', '还没能') + 0.6, y=634, size=34, color='white'),
        Headline('离「理想的生意」，还差一段', WT('L80', '还差一段'), y=720, size=72),
    ], dark=0.4)
    info('hkex_exsq_a', c[80], c[81], [TitleCard('好生意 ≠ 好股票', WT('L81', '好生意'), sub='值不值得买，还要看价格 · 本片不构成任何投资建议',
                                                 t_sub=WT('L81', '值不值得'), size=120)], kind='title', dark=0.4, at=3.0)
    t = WT('L82', '但按希音')
    t1 = WT('L82', '单件')
    foot('mk_open_parcel', c[81], t1)
    foot('mk_receive_parcel', t1, t, comps=[CarryTag('单件衣服的账：从公开资料里算不出来', t1 + 0.2)])
    info('mk_unbox_clothes', t, c[82], [
        StackBar('回到那件九美元的衣服 · 按希音 2025 年全年平均', [
            ('买货', 32.1, 'green', WT('L82', '三十二块')), ('送到你手里', 45.6, 'red', WT('L82', '四十六块')),
            ('让你先看到它', 14.8, ('white', 0.8), WT('L82', '十五块')), ('技术和管理', 3.4, ('white', 0.45), WT('L82', '最后')),
            ('剩下', 4.1, 'yellow', WT('L82', '四块左右')),
        ], x=960, y=470, t_in=t, note='每 ¥100 营收 · 集团整体比例 · 不是单件真实成本'),
    ], at=2.0, dark=0.45)
    foot('mk_courier_boxes', c[82], t_main, at=3.5, comps=[CarryTag('赚的是速度：一年周转约 10 次', WT('L83', '周转十次'))])
    info('mk_receive_parcel', t_main, t_end, [
        Headline('画面　实拍：维基共享资源（Raysonho、Phillip Pessar、DMCGN、YikyuenG、YaEeBondZ 002、', t_main + 0.2, y=230, size=28, color='white'),
        Headline('Ank Kumar、Exploringlife、Lectrician2、EmDee、Trougnouf、Vmenkov、HSGTLAEHRE 3041 等，CC BY / CC BY-SA / CC0，', t_main + 0.2, y=275, size=28, color='white'),
        Headline('完整署名见视频简介）；Walking China（CC BY 3.0）；Mixkit（免费许可）；美国海关与边境保护局（公有领域）', t_main + 0.2, y=320, size=28, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=395, size=28, color='white'),
        Headline('I Can Feel it Coming · Deliberate Thought · Chill Wave · Stay the Course · Bittersweet', t_main + 0.5, y=440, size=28, color='white'),
        Headline('数据　希音《全球发售招股书》（2026 年 8 月）、《2026 年中期报告》；彭博社（2025 年 4 月）；', t_main + 0.8, y=515, size=28, color='white'),
        Headline('迅销、森马数据见第二期；伯克希尔·哈撒韦 1983 年度致股东信', t_main + 0.8, y=560, size=28, color='white'),
        Headline('拆账按希音 2025 年全年整体比例估算，不是任何一件衣服的真实成本；缝纫、批发街画面不是希音的合作工厂', t_main + 1.1, y=650, size=28, color='grey'),
        Headline('本片不构成投资建议', t_main + 1.1, y=700, size=28, color='grey'),
    ], at=0.0, dark=0.35, kind='title')

    chapters = [
        dict(no='00', name='九美元一件', beats=[('均价$9.06', p906), ('再涨8%', WT('L03', '百分之八')), ('营收418亿美元', WT('L04', '四百一十八亿')),
                                             ('一批一两百件', WT('L08', '一两百件'))]),
        dict(no='01', name='拆开一百块', beats=[('货本约¥32', cost), ('履约近¥46', fulf), ('利润约¥4', prof), ('每单$17.7', WT('L26', '十七点七'))]),
        dict(no='02', name='一百件起', beats=[('小单测款', WT('L31', '一百到两百')), ('最快5天补货', WT('L32', '五天')), ('200万+款', WT('L34', '两百万')),
                                           ('工厂7,500+', WT('L36', '七千五百')), ('自动分单', WT('L38', '自动分配'))]),
        dict(no='03', name='三十六天', beats=[('行业浪费30%', t42), ('36天周转', WT('L44', '三十六天')), ('先收后付', WT('L48', '先收钱')),
                                           ('一年约10次', WT('L50', '十次'))]),
        dict(no='04', name='免税门关上', beats=[('$800免税', WT('L53', '八百美元')), ('5月2日取消', WT('L55', '五月二日')),
                                             ('美国占比24%', WT('L57', '百分之二十四')), ('欧盟每类€3', WT('L59', '三欧元')),
                                             ('履约占一半', WT('L61', '一半')),
                                             ('利润−52.9%', WT('L63', '少了一半多'))]),
        dict(no='05', name='巴芒眼光', beats=[('宁斗灰熊', WT('L68', '灰熊')), ('逐项亮灯', S('L71') + 0.3), ('一绿两黄一红', S('L76')), ('还差一段', WT('L80', '还差一段')),
                                           ('不荐股', WT('L81', '好生意')), ('九美元的账', WT('L82', '回到开头'))]),
    ]
    starts = [0.0, c[12], c[27], c[39], c[50], c[64], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）。初选 Local Forecast / Fretless / Hackbeat / Investigations / Wholesome，
    # 逐首试听复核（含曲库标注的风格）后换掉：太欢快、太卡通（Investigations 像侦探喜剧，Wholesome 有口哨）、Hackbeat 曲库标注“Humorous”。
    #   A 00 I Can Feel it Coming（带悬念的推进，开场钩子）→ B 01 Deliberate Thought（冷静的电子，拆账）
    #   → C 02–03 Chill Wave（稳定律动，小单快反与周转）→ D 04 Stay the Course（低沉的压力，两阵风）
    #   → E 05 Bittersweet（钢琴与大提琴，克制的反思，自然结尾对齐署名卡末尾）
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    energy = [(0, 0.0), (c[11], 0.0), (c[11] + 0.5, 1.5), (c[12] - 0.3, 1.5), (c[12] + 1.0, 0.0),
              (c[27] - 0.6, 0.0), (c[27] + 0.2, 1.0), (S('L28') + 0.5, -1.5),
              (c[39] - 0.6, -1.5), (c[39] + 0.2, 0.0), (S('L40') + 0.5, -1.5),
              (c[50] - 0.6, -1.5), (c[51], 0.0), (S('L53') + 0.3, 0.0),
              (c[59] - 0.4, 0.0), (c[59] + 0.3, 1.5), (S('L61') + 0.5, 0.0),
              (c[64] - 0.6, 0.0), (c[64] + 0.2, 1.0), (S('L65') + 0.5, 0.0),
              (c[82], 0.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=WT('L23', '钱去哪儿') + 0.4, kind='drop', dur=0.9, depth=12.0, note='钱去哪儿了'),
            dict(t=E('L76') + 0.05, kind='drop', dur=1.0, depth=12.0, note='一绿两黄一红')]
    music = dict(segments=[
        dict(file=MB + 'I Can Feel it Coming.mp3', cue=0.0, first_beat=0.0, until=c[12] + 0.6, fade_in=0.2, fade_out=1.6, credit=cr('I Can Feel it Coming')),
        dict(file=MB + 'Deliberate Thought.mp3', cue=c[12], first_beat=0.07, until=c[27] + 0.9, fade_in=0.6, fade_out=2.4, credit=cr('Deliberate Thought')),
        dict(file=MB + 'Chill Wave.mp3', cue=c[27], first_beat=0.07, until=c[51] + 0.3, fade_in=1.0, fade_out=1.2, credit=cr('Chill Wave')),
        dict(file=MB + 'Stay the Course.mp3', cue=c[51], first_beat=0.07, until=c[64] + 0.6, fade_in=0.3, fade_out=1.8, credit=cr('Stay the Course')),
        dict(file=MB + 'Bittersweet.mp3', at=c[64] - 0.6, align_end=t_end, until=t_end, fade_in=2.0, fade_out=1.2, credit=cr('Bittersweet')),
    ], energy=energy, hits=hits)
    not_numbers = [('L13', '一件'), ('L31', '一款'), ('L08', '一款'), ('L83', '一件'), ('L82', '一件'), ('L52', '第一阵风'), ('L60', '第二阵风')]
    return dict(hold=1.8, not_numbers=not_numbers, name='几十块一件的衣服，希音怎么赚钱？', chapters=chapters, shots=shots, end=t_end,
                overlays=overlays, music=music)
