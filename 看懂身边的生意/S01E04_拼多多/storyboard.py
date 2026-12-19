"""S01E04《拼多多上的衣服，为什么这么便宜？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
浙江许村服装厂、孟加拉国制衣厂、欧美快递员、各地机房都是一般场景，不是拼多多商家的工厂、拼多多的物流或机房；
画面标注照实写地名和来源，旁白也不这么说。拼多多 App 页面不截图、不仿制，“两个价格”用价格牌示意（不写金额）。

章节与画面大纲（旁白句号 → 画面）：
00 两个价格   L01 手机 → 两枚价格牌（单买价 / 拼单价）→ L02 快递员送件 → L03 包裹筐 → L04 610 亿单、¥24,410 亿、每单 ≈ ¥40
             → L05 陆家嘴 → 营收 ¥4,318 亿、经营利润 ¥931 亿 → L06 两个问题 → L07–08 前三期实拍 → L09 顾客 → 商家 → 平台
             → L10 硬币 / 许村服装厂 → L11 四盏灰灯 → L12 片名
01 三块五     L13 付款 → L14 ¥24,410 亿 vs ¥867 亿 → L15–16 ¥100 拆账条：¥3.55 → L17 剩下 ¥96.45（裁布、封箱实拍）
             → L18–19 房租两成 vs 3.55% → L20 交易服务费 16.3% → L21 招股书原话（0.6%）→ L22 广告 83.7% → L23 竞价实拍 + 按展示 / 点击
             → L24 便宜从哪儿来（清单第 1 条）
02 聚成大单   L25 封箱 → L26–27 朋友分享 → 拼单价更低 → L28 咖啡馆 → L29 不花广告费、代价是让利 → L30–31 车流 + 8.687 亿
             → L32 许村服装厂 → L33 优衣库货架 / 裁布 → L34 优衣库 vs 拼多多 → L35–36 数据 + 招股书原话 → L37 打折牌 → L38 清单 2–4 条
03 拆开一百块 L39–40 上海长宁 → L41 ¥100 营收口径 → L42 拆账条 + 支付 / 机房 / 客服 / 快递实拍 → L43–45 营销、研发、管理、利润 ¥21.6
             → L46 机房 → L47–48 员工 25,474、商家 1,680 万、人均 → L49–50 优惠券 +¥129.6 亿 → L51 清单第 5 条
04 谁在买单   L52–53 许村服装厂 → 标价压低、利润变薄（示意）→ L54 业绩公告原话 → L55 经营利润 −38% → L56–58 反不正当竞争法第十四条
             → L59 市场监管总局 · 罚款约 ¥15 亿 → L60 实拍 → L61 营收持平、交易服务 −12% → L62 港口 + 管理层原话
05 巴芒眼光   L63 黄峥致股东信 → L64 开市客 → L65–67 巴菲特 2007 年三句 → L68 问题卡 → L69–81 判据卡逐项亮灯（中间插良性循环、
             业绩公告原话、净资产回报、现金流）→ L82–85 回到两个价格、五处来源 → L86 不荐股 → L87 快递 / 城市夜色 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (StackBar, PriceTag, Timeline, BarChart, CrossSection, QuoteCard, VerdictCard, TitleCard,
                        Headline, CarryTag)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 2007 年致股东信')
PRO = '上市招股书（2018 年 7 月）'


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

    def seq(clips, t0, t1, comps=()):
        """几段短实拍按各自长度比例分掉 [t0, t1]（接近原速串接，不拉慢单个镜头）；comps 放在第一段"""
        Ls = [F.length(k) - 0.05 for k in clips]; tot = sum(Ls); a = t0
        for i, (k, L) in enumerate(zip(clips, Ls)):
            b = t1 if i == len(clips) - 1 else a + (t1 - t0) * L / tot
            foot(k, a, b, comps=comps if i == 0 else ()); a = b

    def info(clip, t0, t1, comps, at=0.0, dark=0.5, kind='infographic'):
        shots.append(dict(kind=kind, t0=t0, t1=t1, clip=clip, at=at, dark=dark, comps=list(comps)))

    def two_prices(t1, t2, t3, y=520, x=(620, 1300), scale=1.1):
        """“两个价格”示意：不写金额，只写哪个价更低"""
        return [
            PriceTag(t1, '单独买', '', prefix='', title='一个人单独买', x=x[0], y=y, scale=scale),
            PriceTag(t2, '拼单价', '', prefix='', title='拉上别人一起拼', x=x[1], y=y, scale=scale),
            Headline('↓ 更低', t3, x=x[1], y=y + 150 * scale, size=56, color='green'),
        ]

    # 便宜从哪儿来：一份逐步累加的清单（L24 → L38 → L51），每次回来已经说过的条目直接在
    SRC = [('平台拿得少 · 商家省下门店房租', WT('L24', '平台拿得少')),
           ('拼单：便宜的客流', WT('L38', '拼单带来')),
           ('大单：分摊成本', WT('L38', '大单分摊')),
           ('数据：减少压货', WT('L38', '数据减少')),
           ('平台自己掏钱补贴', WT('L51', '平台自己'))]

    def sources(n, t_title):
        out = [Headline('便宜从哪儿来', t_title, y=250, size=56, color='white')]
        for k, (s, tk) in enumerate(SRC[:n]):
            out.append(Headline(s, tk, y=370 + k * 95, size=52, color='yellow'))
        return out

    # ================================================================ 00 两个价格
    t1, t2 = WT('L01', '页面上'), WT('L01', '一个人')
    foot('mk_phone_hands', 0.0, t1)
    foot('mk_phone_scroll', t1, t2, at=1.0)
    info('mk_couple_laptop', t2, c[1], [
        *two_prices(WT('L01', '单独买'), WT('L01', '一起拼单'), WT('L01', '价格更低')),
        Headline('拼多多商品页上的两个价格', t2 + 0.1, y=250, size=48, color='white'),
    ], dark=0.45)
    t = WT('L02', '商家可以')
    foot('mk_courier_girl', c[1], t, comps=[CarryTag('2021 年报：买家不用在标价之外另付运费', WT('L02', '不用'))])
    foot('mk_courier_tablet', t, c[2], comps=[CarryTag('商家可以把运费算进标价', t + 0.2)])
    foot('mk_parcel_clerk', c[2], c[3], at=1.0)
    s4 = S('L04')
    info('mk_warehouse', c[3], c[4], [
        Headline('拼多多 · 2021 年', s4 + 0.1, y=230, size=48, color='white'),
        Headline('最后一次公布全年下单金额', WT('L04', '最后一次'), y=300, size=34, color='grey'),
        PriceTag(WT('L04', '六百一十亿'), 610, '亿单', prefix='', title='全年订单', x=620, y=520, scale=1.1, rolling=True),
        PriceTag(WT('L04', '两万四千'), 24410, '亿元', title='下单金额', x=1300, y=520, scale=1.1, rolling=True),
        Headline('平均每单 ≈ ¥40', WT('L04', '四十块'), y=760, size=72),
    ], at=1.0, dark=0.45)
    t = WT('L05', '一年营收')
    foot('sh_pudong', c[4], t, comps=[CarryTag('拼多多所在的集团 · 含海外的 Temu', WT('L05', '集团'))])
    info('sh_birdseye', t, c[5], [
        Headline('2025 年 · 集团整体', t + 0.1, y=250, size=48, color='white'),
        PriceTag(t + 0.2, 4318, '亿元', title='营收', x=620, y=520, scale=1.1, rolling=True),
        PriceTag(WT('L05', '九百三十一'), 931, '亿元', title='经营利润', x=1300, y=520, scale=1.1, rolling=True),
    ], dark=0.45)
    info('mk_coins', c[5], c[6], [
        Headline('衣服很便宜 · 平台很赚钱', S('L06') + 0.1, y=300, size=52, color='white'),
        TitleCard('「便宜」从哪儿来？', WT('L06', '便宜是'), sub='「钱」又从哪儿来？', t_sub=WT('L06', '钱又'), y=520, size=110,
                  sub_color='white'),
    ], kind='title', dark=0.42, at=2.0)
    foot('e1_row', c[6], c[7])
    t1, t2, t3 = WT('L08', '第二期'), WT('L08', '第三期'), WT('L08', '再一单')
    foot('e1_rackbags', c[7], t1, comps=[CarryTag('第一期 · 街边服装店：货压在店里', WT('L08', '压在店里'))])
    foot('st_sz_jeans', t1, t2, comps=[CarryTag('第二期 · 优衣库：靠大批量压低成本', WT('L08', '大批量'))])
    foot('mk_unbox_clothes', t2, t3, comps=[CarryTag('第三期 · 希音：第一批只做 100–200 件', WT('L08', '一两百件'))])
    foot('mk_courier_boxes', t3, c[8], at=1.0, comps=[CarryTag('再一单一单寄到全世界', t3 + 0.2)])
    info('mk_couple_laptop', c[8], c[9], [
        Headline('第四条路：平台', WT('L09', '第四条路'), y=260, size=64),
        CrossSection([('顾客', '按商家定的价下单', S('L09') + 0.3),
                      ('第三方商家', '自己定价、发货', WT('L09', '第三方')),
                      ('拼多多', '收商家的广告费、交易服务费', WT('L09', '拼多多收'))],
                     x=960, y=560, w=1560, box_h=170),
    ], at=4.0, dark=0.42)
    t1, t2 = WT('L10', '再看看'), WT('L10', '又是谁')
    foot('mk_coins', c[9], t1, comps=[CarryTag('顾客花的 ¥100，平台拿走多少？', WT('L10', '一百块'))])
    foot('xc_wide', t1, t2, comps=[CarryTag('低价怎么做出来？', t1 + 0.2)])
    foot('xc_iron', t2, c[10], comps=[CarryTag('谁在为它买单？', t2 + 0.2)])
    G4 = [('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)]
    info('buffett_ku', c[10], c[11], [VerdictCard(G4, title='巴菲特和芒格看生意的四个判据', x=960, y=500, w=1000, t_in=WT('L11', '巴菲特'))],
         dark=0.42)
    info('e1_colorracks', c[11], c[12], [TitleCard('看懂「身边的生意」', WT('L12', '欢迎'), sub='第 4 集 · 拼多多上的衣服，为什么这么便宜？',
                                                    y=480, size=120)], kind='title', dark=0.4)

    # ================================================================ 01 三块五
    foot('mk_card_phone', c[12], c[13])
    info('mk_coins', c[13], c[14], [
        Headline('2021 年', S('L14') + 0.1, y=250, size=48, color='white'),
        PriceTag(WT('L14', '两万四千'), 24410, '亿元', title='顾客下单金额', x=600, y=500, scale=1.05),
        PriceTag(WT('L14', '八百六十七'), 867, '亿元', title='商家付给拼多多：广告费 + 交易服务费', x=1310, y=500, scale=1.05, rolling=True),
        Headline('不含拼多多自营卖货的收入', WT('L14', '八百六十七') + 0.6, x=1310, y=660, size=28, color='grey'),
    ], at=1.0, dark=0.45)

    p35, p96 = WT('L15', '三块五'), WT('L17', '九十多块')

    def bar100(t_in, y=470):
        return StackBar('顾客每花 ¥100 · 2021 年全平台平均', [
            ('到拼多多手里', 3.55, 'yellow', p35), ('留在商家那边', 96.45, ('green', 0.85), p96),
        ], x=960, y=y, t_in=t_in, fmt='¥{:.2f}', note='¥867 亿 ÷ ¥24,410 亿；所有商品的平均数，不单是衣服')

    info('mk_dollars_flip', c[14], c[16], [
        bar100(S('L15') + 0.1),
        Headline('¥3.55', p35 + 0.2, y=760, size=96, out=S('L16') - 0.2),
        Headline('下单金额里含后来退掉、取消的订单', WT('L16', '退掉'), y=740, size=44, color='white'),
        Headline('按真正成交的金额算，比例还会高一些', WT('L16', '按真正'), y=820, size=44),
    ], at=1.0, dark=0.45)
    t1, t2 = WT('L17', '做衣服'), WT('L17', '包装')
    info('mk_dollars_flip', c[16], t1, [bar100(c[16])], at=5.0, dark=0.45)
    overlays.append(CarryTag('剩下 ¥96.45：做衣服或进货 · 包装 · 快递 · 商家利润', t1 + 0.2, out=c[17] - 0.3))
    foot('xc_cutter', t1, t2)
    foot('mk_seal_box', t2, c[17], at=2.0)
    info('e1_shoppers', c[17], c[19], [
        BarChart('每卖出 ¥100，付给“地方”的钱', [
            ('街边服装店：房租', 20, 'red', WT('L18', '两成'), '¥20', WT('L18', '街边')),
            ('拼多多商家：付给平台', 3.55, 'yellow', WT('L19', '三块五'), '≈ ¥3.55', WT('L19', '付给平台')),
        ], lo=0, hi=25, x=960, y=440, w=1400, label_w=460, t_in=S('L18') + 0.1),
        Headline('第一期 · 示例账 · 按假设估算', WT('L18', '示例账'), y=650, size=32, color='grey'),
        Headline('网上开店：不用付门面房租', WT('L19', '不用付'), y=760, size=56, color='white'),
    ], dark=0.42)
    t20, t22 = WT('L20', '交易服务费'), WT('L22', '八成多')

    def bar867(t_in):
        return StackBar('2021 年 · 商家付给拼多多的 ¥867 亿', [
            ('交易服务费', 16.3, ('white', 0.7), t20), ('广告和其他营销服务', 83.7, 'yellow', t22),
        ], x=960, y=460, t_in=t_in, fmt='{:.1f}%', note='交易服务 ¥141 亿 · 广告和其他营销服务 ¥726 亿')

    info('mk_dollars_rot', c[19], c[20], [bar867(S('L20')), Headline('只占一小部分', t20 + 0.6, y=760, size=56, color='white')], dark=0.45)
    info('mk_card_pay', c[20], c[21], [
        QuoteCard('We generally charge 0.6% of the value of merchandise sold by merchants for payment processing fees charged by '
                  'third-party online payment service providers and other transaction-related costs.',
                  '交易完成后，一般按商家成交金额的 0.6% 收取佣金，\n用来付第三方支付的手续费和其他交易相关成本。', '拼多多', PRO,
                  S('L21') + 0.1, t_zh=WT('L21', '一般按'), x=960, y=480, w=1560),
    ], dark=0.4)
    info('mk_dollars_rot', c[21], c[22], [bar867(c[21] - 0.2), Headline('大头是广告', t22 + 0.3, y=760, size=72)], at=4.0, dark=0.45)
    t = WT('L23', '就要竞价')
    foot('mk_glasses_screen', c[22], t, comps=[CarryTag('想排得更靠前：搜索和浏览结果', WT('L23', '搜索'))])
    info('mk_office_tablet', t, c[23], [
        Headline('竞价出钱 → 排得更靠前', t + 0.1, y=320, size=64),
        Headline('按展示次数付费', WT('L23', '展示次数'), x=620, y=540, size=52, color='white'),
        Headline('或', WT('L23', '或者'), x=960, y=540, size=44, color='grey'),
        Headline('按点击次数付费', WT('L23', '点击次数'), x=1300, y=540, size=52, color='white'),
        Headline('招股书（2018）· 2025 年报', WT('L23', '点击次数') + 0.4, y=660, size=28, color='grey'),
    ], dark=0.42)
    info('e1_row', c[23], c[24], sources(1, S('L24')), dark=0.4)

    # ================================================================ 02 聚成大单
    foot('mk_tape_box', c[24], c[25], at=1.0)
    t = WT('L27', '拉亲戚')
    foot('mk_selfie_friends', c[25], t, comps=[CarryTag('① 拼单', WT('L26', '第一'))])
    t2 = WT('L27', '分享的回报')
    foot('mk_family_call', t, t2, comps=[CarryTag('拉亲戚朋友一起拼', t + 0.2)])
    info('mk_cafe_phone', t2, c[27], [
        Headline('分享的回报', t2 + 0.1, y=280, size=56, color='white'),
        *two_prices(t2 + 0.3, t2 + 0.5, WT('L27', '更低的拼单价')),
    ], dark=0.45)
    foot('mk_cafe_phone2', c[27], c[28], comps=[CarryTag('2025 年报：一部分客流来自顾客的分享和推荐', WT('L28', '一部分'))])
    info('mk_cafe_phone', c[28], c[29], [
        Headline('分享带来的顾客', S('L29') + 0.1, y=300, size=56, color='white'),
        Headline('不用花广告费买', WT('L29', '不是花广告费'), y=440, size=64, color='green'),
        Headline('代价：拼单价里的那一点让利', WT('L29', '代价'), y=560, size=56),
    ], at=4.0, dark=0.45)
    foot('mk_crossroads', c[29], c[30], comps=[CarryTag('② 把零散的需求聚成大单', WT('L30', '第二'))])
    info('mk_night_traffic', c[30], c[31], [
        Headline('2021 年 · 在拼多多上下过单的', S('L31') + 0.1, y=300, size=48, color='white'),
        PriceTag(WT('L31', '八亿六千'), 8.687, '亿', prefix='', dec=3, title='活跃买家', x=960, y=520, scale=1.3, rolling=True),
    ], at=2.0, dark=0.45)
    t1, t2 = WT('L32', '有些商家'), WT('L32', '给出')
    foot('xc_wide', c[31], t1, comps=[CarryTag('招股书（2018）：平台上的销量很大', WT('L32', '销量很大'))])
    foot('xc_racks', t1, t2, comps=[CarryTag('有些商家专门为它留出货源', WT('L32', '留出货源'))])
    foot('xc_stock', t2, c[32], comps=[CarryTag('给出最有竞争力的价格', t2 + 0.2)])
    t1, t2 = WT('L33', '同一款'), WT('L33', '每一件')
    foot('st_teestack', c[32], t1, comps=[CarryTag('第二期 · 优衣库：一个批次约 100 万件', WT('L33', '第二期'))])
    foot('xc_stretch', t1, t2, comps=[CarryTag('同一款做得越多', t1 + 0.2)])
    foot('xc_cut_red', t2, c[33], comps=[CarryTag('每一件分摊的成本越低', WT('L33', '越低'))])
    XL, XR = 560, 1360
    info('st_sz_shorts', c[33], c[34], [
        Headline('优衣库', WT('L34', '优衣库'), x=XL, y=260, size=64, color='white'),
        Headline('大单自己下', WT('L34', '自己下'), x=XL, y=420, size=48, color='white'),
        Headline('卖不掉的风险自己担', WT('L34', '自己担着'), x=XL, y=520, size=48, color='red'),
        Headline('拼多多', WT('L34', '拼多多只'), x=XR, y=260, size=64, color='white'),
        Headline('把大量顾客凑到一起', WT('L34', '凑到一起'), x=XR, y=420, size=48, color='green'),
        Headline('货和库存的风险：在商家', WT('L34', '货和库存'), x=XR, y=520, size=48),
    ], dark=0.4)
    foot('srv_noirlab', c[34], c[35], comps=[CarryTag('③ 数据', WT('L35', '第三'))])
    info('mk_glasses_screen', c[35], c[36], [
        QuoteCard('The large scale of our business gives us extensive data, enabling us … to better predict sales volume of certain '
                  'merchandise. Such feedback … could provide merchants with manufacturing capability with better visibility of '
                  'demand of their products to achieve better inventory planning …',
                  '业务规模大，给我们带来了大量数据，能更好地预测一些商品的销量；\n这些反馈可以让有生产能力的商家更清楚需求，更好地安排库存。',
                  '拼多多', PRO, S('L36') + 0.1, t_zh=WT('L36', '平台的规模'), x=960, y=470, w=1600),
    ], at=3.0, dark=0.4)
    t1, t2 = WT('L37', '就只能'), WT('L37', '能提前')
    foot('e1_rackbags', c[36], t1, comps=[CarryTag('第一期示例账：100 件里 40 件要打折清货', WT('L37', '押错了'))])
    foot('e1_bargain', t1, t2, comps=[CarryTag('只能打折', t1 + 0.2)])
    foot('mk_warehouse', t2, c[37], at=2.0, comps=[CarryTag('能提前知道卖多少 → 少压货、少打折', WT('L37', '少压货'))])
    info('mk_courier_stack', c[37], c[38], sources(4, S('L38')), dark=0.4)

    # ================================================================ 03 拆开一百块
    foot('sh_changning', c[38], c[39])
    t = WT('L40', '把它的')
    foot('sh_jhq', c[39], t, comps=[CarryTag('上海长宁区', WT('L40', '二〇二五'))])
    s42 = S('L42')
    op, mkt, rd, adm, prof = WT('L42', '四十四块'), WT('L43', '二十九块'), WT('L44', '研发'), WT('L44', '管理'), WT('L45', '二十一块六')

    def bar(t_in, y=440):
        return StackBar('拼多多集团 2025 年 · 每 ¥100 营收', [
            ('平台运营成本', 43.7, ('white', 0.8), op), ('营销', 29.0, 'red', mkt), ('研发', 3.8, ('white', 0.6), rd),
            ('管理', 1.9, ('white', 0.45), adm), ('经营利润', 21.6, 'yellow', prof),
        ], x=960, y=y, t_in=t_in, note='2025 年各项 ÷ 营收；集团整体，含海外的 Temu')

    info('mk_office_night', t, c[41], [
        bar(t + 0.2),
        Headline('这 ¥100 是商家付给平台的钱，不是顾客买衣服的钱', WT('L41', '商家付给'), y=740, size=40, color='white'),
        Headline('含海外的 Temu · 两块业务的账没有分开公布', WT('L41', '而且'), y=810, size=40),
    ], dark=0.45)
    t1, t2, t3, t4 = WT('L42', '支付'), WT('L42', '服务器'), WT('L42', '客服'), WT('L42', '物流履约')
    info('mk_office_night', c[41], t1, [bar(c[41]), Headline('第一笔：平台运营的成本', op + 0.2, y=760, size=52, color='white')],
         at=4.0, dark=0.45)
    overlays.append(CarryTag('运营成本 ¥43.7：支付 · 服务器和带宽 · 客服 · 物流履约', t1 + 0.2, out=c[42] - 0.3))
    foot('mk_card_pay', t1, t2, at=1.0)
    foot('wmf_cables', t2, t3, at=4.0)
    foot('mk_call_center', t3, t4)
    foot('mk_courier_dolly2', t4, c[42])
    info('mk_desk_overhead', c[42], c[45], [
        bar(c[42]),
        Headline('第二笔：营销 · 平台自己投的广告 + 优惠券 + 促销', mkt + 0.2, y=760, size=44, color='white', out=S('L44') - 0.1),
        Headline('研发 ¥3.8 · 管理 ¥1.9', rd, y=760, size=48, color='white', out=S('L45') - 0.1),
        Headline('经营利润 ¥21.6', prof + 0.2, y=770, size=80),
    ], dark=0.45)
    foot('wmf_blue', c[45], c[46], at=6.0, comps=[CarryTag('每 ¥100 营收剩 ¥21.6', S('L46') + 0.2)])
    t = WT('L47', '只有')
    foot('mk_office_night3', c[46], t)
    info('mk_office_night2', t, c[47], [
        PriceTag(WT('L47', '两万五千'), 25474, '人', prefix='', title='2025 年底 · 集团员工', x=600, y=480, scale=1.1, rolling=True),
        PriceTag(WT('L47', '一千六百八十万'), 1680, '万家', prefix='', title='2025 年 · 平台上的活跃商家', x=1320, y=480, scale=1.1,
                 rolling=True),
        Headline('活跃商家：这一年至少发出过一单', WT('L47', '一千六百八十万') + 0.6, x=1320, y=650, size=28, color='grey'),
    ], dark=0.45)
    info('mk_office_night2', c[47], c[48], [
        Headline('平均每名员工', S('L48') + 0.1, y=300, size=52, color='white'),
        Headline('对应约 659 家商家', WT('L48', '六百多家'), y=440, size=72),
        Headline('一年带来约 ¥1,695 万营收', WT('L48', '一千六百多万'), y=560, size=72),
        Headline('按 2025 年底员工数计算', WT('L48', '一千六百多万') + 0.5, y=660, size=28, color='grey'),
    ], at=4.0, dark=0.45)
    foot('mk_phone_keys', c[48], c[49], comps=[CarryTag('营销 ¥29.0 / ¥100', S('L49') + 0.2)])
    info('mk_dollars_flip', c[49], c[50], [
        Headline('顾客用的优惠券和补贴', S('L50') + 0.1, y=260, size=48, color='white'),
        Headline('有一部分是拼多多自己掏的钱', WT('L50', '有一部分'), y=340, size=56),
        PriceTag(WT('L50', '一百三十亿'), 129.6, '亿元', prefix='+¥', dec=1, title='2025 年 · 投广告、做促销、发优惠券的花费比上一年多',
                 x=960, y=580, scale=1.05, rolling=True),
    ], dark=0.45)
    info('mk_dollars_rot', c[50], c[51], sources(5, S('L51')), at=2.0, dark=0.4)

    # ================================================================ 04 谁在买单
    seq(['xc_rows', 'xc_iron2'], c[51], c[52])
    t = WT('L53', '价格压得')
    foot('xc_table', c[52], t, comps=[CarryTag('标价：商家自己定', WT('L53', '商家定'))])
    tl = WT('L53', '利润')
    info('mk_sew_needle2', t, c[53], [
        StackBar('同一件衣服 · 标价高一些', [('成本', 70, ('white', 0.7), t + 0.1), ('商家利润', 30, 'green', t + 0.3)],
                 x=960, y=340, h=80, total=100, fmt='', t_in=t + 0.1, val_size=30, name_size=30),
        StackBar('标价压低', [('成本', 70, ('white', 0.7), WT('L53', '越低')), ('利润', 10, 'red', tl)],
                 x=960, y=640, h=80, total=100, fmt='', t_in=WT('L53', '越低'), val_size=30, name_size=30, note='示意，不是真实数字'),
        Headline('利润越薄', tl + 0.4, y=850, size=56, color='red'),
    ], dark=0.45)
    info('mk_meeting', c[53], c[54], [
        QuoteCard('Amid growing uncertainties, we see enhanced merchant support as essential to building a healthy merchant ecosystem '
                  'that can deliver satisfactory shopping experiences for consumers. That is why we have made the strategic decision '
                  'to increase our ecosystem investments to help drive sales and reduce costs for a broader base of SME merchants.',
                  '在不确定性增加的时候，加强对商家的支持，是建设健康商家生态、\n让消费者有满意购物体验的关键。\n'
                  '所以我们做出战略决定：加大生态投入，帮更多中小商家增加销量、降低成本。',
                  '赵佳臻（拼多多联席首席执行官）', '2025 年第一季度业绩公告', S('L54') + 0.1, t_zh=WT('L54', '外部环境'), x=960, y=470, w=1640),
    ], dark=0.4)
    info('mk_office_night', c[54], c[55], [
        BarChart('2025 年第一季度 · 比上年同期', [('经营利润', -38, 'red', WT('L55', '百分之三十八'), '−38%')],
                 lo=-50, hi=10, x=960, y=380, w=1400, label_w=300, t_in=S('L55') + 0.1, fmt='{:g}%'),
        Headline('管理层：这些投入拖累了短期利润', WT('L55', '管理层'), y=640, size=56),
    ], at=2.0, dark=0.45)
    foot('mk_schedule', c[55], c[56], comps=[CarryTag('监管给低价划的线', WT('L56', '一条线'))])
    s57 = S('L57')
    info('mk_fabric_white', c[56], c[58], [
        Headline('《反不正当竞争法》第十四条', s57 + 0.1, y=220, size=52),
        Headline('2025 年 10 月 15 日起施行', s57 + 0.3, y=295, size=32, color='grey'),
        Headline('“平台经营者不得强制或者变相强制平台内经营者', WT('L57', '平台经营者'), y=400, size=42, color='white'),
        Headline('按照其定价规则，', WT('L57', '按照其'), y=470, size=42, color='white'),
        Headline('以低于成本的价格销售商品，扰乱市场竞争秩序。”', WT('L57', '以低于'), y=540, size=42),
        Headline('针对所有平台，不是只针对哪一家', WT('L58', '针对所有'), y=680, size=44, color='white'),
        Headline('靠规则逼商家亏本卖货换来的便宜：法律不允许', WT('L58', '靠平台规则'), y=760, size=48, color='red'),
    ], at=2.0, dark=0.35)
    t = WT('L59', '二〇二六')
    foot('samr_gate', c[58], t)
    info('samr_tower', t, c[59], [
        Headline('2026 年 4 月 · 市场监管总局', t + 0.1, y=230, size=52, color='white'),
        PriceTag(WT('L59', '十五亿'), 15, '亿元', prefix='约 ¥', title='罚款拼多多平台的运营方', x=960, y=440,
                 scale=1.1),
        Headline('原因包括：没有按规定核验商家的食品经营许可', WT('L59', '原因包括'), y=660, size=44, color='white'),
        Headline('2025 年年报（20-F）披露', WT('L59', '原因包括') + 0.5, y=730, size=28, color='grey'),
    ], dark=0.45)
    foot('mk_call_center2', c[59], c[60], comps=[CarryTag('1,680 万家活跃商家：管不好，就要付出代价', WT('L60', '一千多万'))])
    info('mk_night_traffic', c[60], c[61], [
        BarChart('2026 年第三季度 · 比上年同期', [
            ('集团营收', 0.0, 'white', WT('L61', '一千零八十三'), '≈ 持平（¥1,083 亿）'),
            ('交易服务收入', -12, 'red', WT('L61', '百分之十二'), '−12%', WT('L61', '交易服务')),
        ], lo=-20, hi=20, x=960, y=420, w=1500, label_w=360, t_in=S('L61') + 0.1, fmt='{:g}%',
            caption='同期在线营销服务及其他收入 +12% · 2026 年第三季度业绩公告'),
    ], at=4.0, dark=0.45)
    t = WT('L62', '只说')
    foot('po_cork', c[61], t, at=10.0, comps=[CarryTag('交易服务收入为什么下降：公司没有拆开说', WT('L62', '没有拆开'))])
    info('mk_tokyo_port', t, c[62], [
        QuoteCard('As our global business adapts to an evolving trade and regulatory environment …',
                  '我们的全球业务正在适应变化中的贸易和监管环境……',
                  '陈磊（拼多多联席首席执行官）', '2026 年第三季度业绩公告', t + 0.1, t_zh=WT('L62', '全球业务'), x=960, y=310, w=1560),
        QuoteCard('We remain in a strategic investment phase …', '我们仍处在战略投入期……',
                  '刘珺（拼多多财务副总裁）', '2026 年第三季度业绩公告', WT('L62', '自己仍处在'), x=960, y=700, w=1560),
    ], at=2.0, dark=0.38)

    # ================================================================ 05 巴芒眼光
    info('mk_city_aerial', c[62], c[63], [
        QuoteCard('If you close your eyes and visualize the next stage for Pinduoduo … It would be a combination of “Costco” and '
                  '“Disneyland” (value-for-money and entertainment combined) …',
                  '闭上眼睛，想象拼多多的下一个阶段……\n它会是「开市客」和「迪士尼乐园」的结合（物有所值，又有娱乐）。',
                  '黄峥（拼多多创始人）', '2018 年致股东信（上市招股书）', S('L63') + 0.1, t_zh=WT('L63', '这样设想'), x=960, y=480, w=1600),
    ], dark=0.4)
    foot('costco_hz', c[63], c[64], comps=[CarryTag('开市客（Costco）：美国会员制超市', WT('L64', '开市客'))])
    t = WT('L65', '他写道')
    foot('buffett_selectusa', c[64], t, comps=[CarryTag('伯克希尔 2007 年致股东信', WT('L65', '二〇〇七'))])
    info('buffett_ku', t, c[65], [
        QuoteCard('A truly great business must have an enduring “moat” that protects excellent returns on invested capital.',
                  '一门真正伟大的生意，必须有一条持久的「护城河」，\n保护它出色的资本回报。', *BUFFETT, t + 0.1, t_zh=WT('L65', '一门真正'),
                  x=960, y=480, w=1560),
    ], dark=0.38)
    t = WT('L66', '他举的例子')
    info('buffett_ku', c[65], t, [
        QuoteCard('… a formidable barrier such as a company’s being the low-cost producer (GEICO, Costco) …',
                  '……一道难以逾越的屏障，比如成为低成本的生产者（盖可保险、开市客）……', *BUFFETT, c[65] + 0.1,
                  t_zh=WT('L66', '成为低成本'), x=960, y=480, w=1560),
    ], at=3.0, dark=0.38)
    foot('costco_nb', t, c[66], comps=[CarryTag('低成本生产者：盖可保险、开市客', WT('L66', '盖可'))])
    info('nfm_kc', c[66], c[67], [
        QuoteCard('A moat that must be continuously rebuilt will eventually be no moat at all.',
                  '一条需要不断重建的护城河，最终就不是护城河。', *BUFFETT, c[66] + 0.1, t_zh=WT('L67', '一条需要'), x=960, y=480, w=1560),
    ], dark=0.38)
    t69 = WT('L69', '四项')                        # 问题卡留到“照例，”，判据卡跟着“四项”进
    info('mk_coins', c[67], t69, [
        TitleCard('它的便宜，靠「成本低」', S('L68') + 0.2, sub='还是靠一直花钱换来的？', t_sub=WT('L68', '还是靠'), size=100,
                  sub_color='white'),
        Headline('2025 年：每 ¥100 营收里营销占 ¥29 · 广告、促销和优惠券比上一年多花约 ¥130 亿', WT('L68', '还是靠') + 0.3, y=700, size=36, color='grey'),
    ], kind='title', dark=0.42, at=5.0)

    moat, price, roe, cash = WT('L70', '黄灯'), WT('L74', '黄灯'), WT('L76', '绿灯'), WT('L78', '绿灯')
    ITEMS = [('护城河', 'yellow', '良性循环是真的；但要一直花钱去守', moat),
             ('定价权', 'yellow', '低价是招牌；给商家减负，法律划了底线', price),
             ('资本回报', 'green', '不压货、不开店；平均净资产回报约 27%', roe),
             ('现金流', 'green', '经营现金 ¥1,069 亿，比净利润多', cash)]

    def verdict(t_in, title='巴芒判据 · 拼多多'):
        return VerdictCard(ITEMS, title=title, x=960, y=500, w=1500, t_in=t_in)

    VB = 'mk_city_aerial2'
    info(VB, t69, c[70], [verdict(t69 + 0.1)], dark=0.42)
    info('mk_cafe_phone2', c[70], c[71], [
        CrossSection([('顾客多', '', WT('L71', '顾客多')), ('商家愿意来', '', WT('L71', '商家就')),
                      ('价格更有竞争力', '', WT('L71', '价格更')), ('吸引更多顾客', '', WT('L71', '又吸引'))],
                     title='年报里写的良性循环', x=960, y=480, w=1600, box_h=140),
        Headline('循环往复', WT('L71', '良性循环'), y=680, size=48, color='green'),
    ], at=3.0, dark=0.42)
    t = WT('L72', '公司还说')
    foot('mk_office_tablet', c[71], t, at=2.0, comps=[CarryTag('年报：协议一般不限制商家同时跟别的平台合作', WT('L72', '协议'))])
    info('mk_tokyo_port', t, c[72], [
        QuoteCard('These investments are firm and long-term, and will inevitably affect our financial performance.',
                  '这些投入是坚定和长期的，必然会影响我们的财务表现。', '刘珺（拼多多财务副总裁）', '2025 年第四季度及全年业绩公告',
                  t + 0.1, t_zh=WT('L72', '坚定'), x=960, y=480, w=1560),
    ], at=5.0, dark=0.38)
    info(VB, c[72], c[73], [verdict(c[72]), Headline('护城河是真的，但要不断花钱去守', WT('L73', '护城河'), y=880, size=48)], at=4.0, dark=0.42)
    info(VB, c[73], c[74], [verdict(c[73])], at=8.0, dark=0.42)
    t = WT('L75', '对商家')
    foot('mk_receive_parcel', c[74], t, comps=[CarryTag('对顾客：低价就是招牌，很难涨价', WT('L75', '招牌'))])
    info('xc_table', t, c[75], [
        Headline('对商家', t + 0.1, y=250, size=56, color='white'),
        Headline('广告靠竞价：平台能收到钱', WT('L75', '广告靠'), y=370, size=52, color='green'),
        Headline('2025 年：选择给商家减负', WT('L75', '选择了'), y=470, size=52),
        Headline('法律：不许逼商家低于成本卖货', WT('L75', '法律也'), y=570, size=52, color='red'),
    ], dark=0.45)
    info(VB, c[75], c[76], [verdict(c[75])], at=12.0, dark=0.42)
    t = WT('L77', '二〇二五')
    foot('wmf_aisle', c[76], t, comps=[CarryTag('平台不压货、不开店', WT('L77', '不压货'))])
    info('mk_dollars_rot', t, c[77], [
        PriceTag(t + 0.1, 978, '亿元', title='2025 年 · 集团净利润', x=960, y=330, scale=1.0, rolling=True),
        Headline('÷ 这一年的平均净资产（年初 ¥3,133 亿、年末 ¥4,134 亿）', WT('L77', '平均净资产'), y=530, size=38, color='white'),
        Headline('回报率 ≈ 27%', WT('L77', '百分之二十七'), y=660, size=96),
    ], at=3.0, dark=0.45)
    info(VB, c[77], c[78], [verdict(c[77])], at=16.0, dark=0.42)
    info('mk_dollars_flip', c[78], c[79], [
        BarChart('2025 年（亿元）', [
            ('经营活动现金流', 1069, 'green', WT('L79', '一千零六十九'), '1,069'),
            ('净利润', 978, 'white', WT('L79', '比净利润'), '978'),
        ], lo=0, hi=1250, x=960, y=380, w=1400, label_w=380, t_in=S('L79') + 0.1, fmt='{:g}'),
        Headline('主要原因：还没付给商家的钱多了 ¥153 亿', WT('L79', '一个主要'), y=640, size=48, color='white'),
        Headline('年底达到 ¥1,074 亿', WT('L79', '年底'), y=730, size=56),
    ], at=2.0, dark=0.45)
    foot('sh_northbund', c[79], c[80], comps=[CarryTag('2026 年 9 月底 · 现金和短期投资 ¥4,554 亿', WT('L80', '四千五百'))])
    info(VB, c[80], c[81], [verdict(c[80]), Headline('两绿 · 两黄', S('L81'), y=880, size=64)], at=20.0, dark=0.42)
    foot('mk_couple_open', c[81], c[82], comps=[CarryTag('回到开头：单独买 vs 拼单价', WT('L82', '两个价格'))])
    LIST = [('开店不用付房租、平台拿得少（约 3.55%）', WT('L83', '开店')), ('订单聚成大单、少压货', WT('L83', '订单聚成')),
            ('分享替商家省了广告费', WT('L83', '分享替')), ('平台自己发补贴（计入营销费用）', WT('L83', '平台自己')),
            ('商家自己少赚的那一部分', WT('L83', '还有商家'))]
    XI, XT = 760, 1460
    info('mk_couple_laptop', c[82], c[84], [
        Headline('拼单价更便宜，钱从这几处省出来', S('L83') + 0.1, y=230, size=52, color='white'),
        *[Headline(s, tk, x=XI, y=350 + k * 92, size=48, color='white') for k, (s, tk) in enumerate(LIST)],
        Headline('真正的效率', WT('L84', '前三处'), x=XT, y=442, size=52, color='green'),
        Headline('要一直花钱、让利', WT('L84', '后两处'), x=XT, y=672, size=52, color='red'),
    ], at=2.0, dark=0.4)
    info('mk_city_aerial', c[84], c[85], [
        TitleCard('少靠补贴和让利，还守得住低价吗？', S('L85') + 0.1, sub='这是判断它算不算「低成本护城河」的关键', t_sub=WT('L85', '是判断'),
                  size=88, sub_color='white'),
        Headline('其中一项可以看：营销花费占营收（2025 年每 ¥100 营收 ¥29）', WT('L85', '是判断') + 0.8, y=720, size=40, color='grey'),
    ], kind='title', dark=0.42, at=6.0)
    info('mk_night_traffic', c[85], c[86], [Headline('拼多多是上市公司', S('L86') + 0.1, y=320, size=52, color='white'),
                                            TitleCard('好生意 ≠ 好股票', WT('L86', '好生意'), sub='值不值得买，还要看价格 · 本片不构成任何投资建议',
                                                      t_sub=WT('L86', '值不值得'), size=120)], kind='title', dark=0.4, at=8.0)
    t = WT('L87', '而是')
    foot('mk_courier_dolly2', c[86], t, at=2.0, comps=[CarryTag('赚的不是一件衣服的差价', WT('L87', '差价'))])
    foot('mk_city_aerial2', t, t_main, at=4.0, comps=[CarryTag('把几亿人零散的订单聚起来，再交给商家', WT('L87', '把几亿'))])
    info('mk_couple_open', t_main, t_end, [
        Headline('画面　实拍：维基共享资源（中国新闻社、Walking China、Wikimedia Foundation、NOIRLab、CanonNi、MNXANL、', t_main + 0.2,
                 y=230, size=28, color='white'),
        Headline('DvTor8303、David Zhang、N509FZ、Windmemories、Mark Hirschey、Lectrician2、HSGTLAEHRE 3041、SYSHLWO MSRPSL SUNGA 等，', t_main + 0.2,
                 y=275, size=28, color='white'),
        Headline('CC BY / CC BY-SA / CC0 / 公有领域，完整署名见视频简介）；Mixkit（免费许可）', t_main + 0.2,
                 y=320, size=28, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com），CC BY 4.0：', t_main + 0.5, y=395, size=28, color='white'),
        Headline('MUSIC_CREDITS', t_main + 0.5, y=440, size=28, color='white'),
        Headline('数据　PDD Holdings 2021、2022、2025 年年报（20-F），2018 年上市招股书，2025 年第一、四季度与 2026 年第三季度业绩公告；', t_main + 0.8,
                 y=515, size=28, color='white'),
        Headline('《中华人民共和国反不正当竞争法》（2025 年修订）；伯克希尔·哈撒韦 2007 年致股东信', t_main + 0.8, y=560, size=28, color='white'),
        Headline('服装厂、快递员、机房画面是一般场景，不是拼多多商家的工厂、拼多多的物流或机房', t_main + 1.1, y=650, size=28, color='grey'),
        Headline('本片不构成投资建议', t_main + 1.1, y=700, size=28, color='grey'),
    ], at=0.0, dark=0.35, kind='title')

    chapters = [
        dict(no='00', name='两个价格', beats=[('拼单价更低', WT('L01', '价格更低')), ('每单约¥40', WT('L04', '四十块')),
                                           ('营收¥4318亿', WT('L05', '一年营收')), ('第四条路', WT('L09', '第四条路'))]),
        dict(no='01', name='三块五', beats=[('¥867亿', WT('L14', '八百六十七')), ('到手¥3.55', p35), ('房租两成', WT('L18', '两成')),
                                         ('佣金0.6%', WT('L21', '千分之六')), ('广告占83.7%', t22)]),
        dict(no='02', name='聚成大单', beats=[('拼单', WT('L26', '拼单')), ('零散聚成大单', WT('L30', '零散')), ('8.687亿买家', WT('L31', '八亿六千')), ('专门留货源', WT('L32', '留出货源')),
                                           ('风险在商家', WT('L34', '货和库存')), ('数据', WT('L35', '数据'))]),
        dict(no='03', name='拆开一百块', beats=[('运营¥43.7', op), ('营销¥29', mkt), ('利润¥21.6', prof), ('人均659家商家', WT('L48', '六百多家')),
                                             ('多花¥130亿', WT('L50', '一百三十亿'))]),
        dict(no='04', name='谁在买单', beats=[('利润变薄', tl), ('利润−38%', WT('L55', '百分之三十八')), ('不得低于成本', WT('L56', '监管')),
                                           ('罚款约¥15亿', WT('L59', '十五亿')), ('增长放缓', WT('L61', '放缓'))]),
        dict(no='05', name='巴芒眼光', beats=[('开市客+迪士尼', WT('L63', '开市客')), ('低成本护城河', WT('L66', '低成本')), ('逐项亮灯', WT('L69', '四项')),
                                           ('两绿两黄', S('L81')), ('两个价格', WT('L82', '两个价格')), ('不荐股', WT('L86', '好生意'))]),
    ]
    starts = [0.0, c[12], c[24], c[38], c[51], c[62], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）。Kevin MacLeod（incompetech.com，CC BY 4.0），
    # 每期换一套曲目，不与前三期重复；选曲理由见文件末尾 MUSIC 的注释。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0'
    TR = MUSIC
    energy = [(0, 0.0), (c[11], 0.0), (c[11] + 0.5, 1.5), (c[12] - 0.3, 1.5), (c[12] + 1.0, 0.0),
              (c[24] - 0.6, 0.0), (c[24] + 0.2, 1.0), (S('L26') + 0.5, -1.0),
              (c[38] - 0.6, -1.0), (c[38] + 0.2, 0.0), (S('L40') + 0.5, -1.5),
              (c[51] - 0.6, -1.5), (c[51], 0.0), (S('L53') + 0.3, 0.0),
              (c[62] - 0.6, 0.0), (c[62] + 0.2, 1.0), (S('L63') + 0.5, 0.0),
              (c[86], 0.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=E('L06') + 0.05, kind='drop', dur=0.9, depth=12.0, note='钱又是从哪儿来的'),
            dict(t=E('L81') + 0.05, kind='drop', dur=1.0, depth=12.0, note='两绿、两黄')]
    music = dict(segments=[
        dict(file=MB + TR[0] + '.mp3', cue=0.0, first_beat=FIRST_BEAT[0], until=c[12] + 0.6, fade_in=0.2, fade_out=1.6, credit=cr(TR[0])),
        dict(file=MB + TR[1] + '.mp3', cue=c[12], first_beat=FIRST_BEAT[1], until=c[24] + 0.9, fade_in=0.6, fade_out=2.4, credit=cr(TR[1])),
        dict(file=MB + TR[2] + '.mp3', cue=c[24], first_beat=FIRST_BEAT[2], until=c[51] + 0.3, fade_in=1.0, fade_out=1.2, credit=cr(TR[2])),
        dict(file=MB + TR[3] + '.mp3', cue=c[51], first_beat=FIRST_BEAT[3], until=c[62] + 0.6, fade_in=0.3, fade_out=1.8, credit=cr(TR[3])),
        dict(file=MB + TR[4] + '.mp3', at=c[62] - 0.6, align_end=t_end, until=t_end, fade_in=2.0, fade_out=1.2, credit=cr(TR[4])),
    ], energy=energy, hits=hits)
    for sh in shots:                               # 署名卡上的曲名跟着 MUSIC 走
        for cp in sh['comps']:
            if isinstance(cp, Headline) and cp.s == 'MUSIC_CREDITS': cp.s = ' · '.join(TR)
    not_numbers = [('L01', '一件'), ('L01', '一个人'), ('L08', '一款'), ('L08', '第一批'), ('L33', '同一款'), ('L33', '每一件'),
                   ('L53', '每件'), ('L87', '一件'), ('L26', '第一'), ('L64', '例子')]
    return dict(hold=1.8, not_numbers=not_numbers, name='拼多多上的衣服，为什么这么便宜？', chapters=chapters, shots=shots, end=t_end,
                overlays=overlays, music=music)


# 选曲：用 Gemini 逐首试听描述（风格、乐器、有无人声、是否卡通 / 搞笑），排除了偏卡通、太跳或带人声切片的
# Andreas Theme、Jerry Five、Envision、Beauty Flow、Twisting、Limit 70、Tyrant、Almost New（曲长不够收尾）。
#   00 Half Mystery（安静的 lo-fi，带一点悬念）→ 01 Late Night Radio（电钢琴，平静算账）→ 02–03 Sincerely（稳定律动）
#   → 04 Man Down（低沉、克制的压力）→ 05 Past Sadness（温和收尾，自然结尾对齐署名卡末尾）
MUSIC = ['Half Mystery', 'Late Night Radio', 'Sincerely', 'Man Down', 'Past Sadness']
FIRST_BEAT = [0.03, 0.23, 0.03, 0.31, 0.02]
