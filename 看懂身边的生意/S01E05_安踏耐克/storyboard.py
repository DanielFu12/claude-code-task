"""S01E05《一双运动鞋，安踏和耐克谁更会赚钱？》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。

所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。
实拍镜头用 foot()：素材不够长时按接近原速（≥ 0.8 倍）放，不够就报错，不许拉成慢镜头。
福建泉州、泰国大城府的鞋厂是一般场景，不是耐克或安踏的工厂：画面标注照实写地名，旁白和小牌都不说是谁的厂。
两家的官方广告、代言人、比赛转播不用（版权不明）；年报和致股东信不截图，原话用引用卡排版，数字用信息图。
耐克一律用“经营利润 = 息税前利润（EBIT）”，安踏用“经营溢利”；换算一律按 2026-12-16 中间价 1 美元 = 6.7061 元。

章节与画面大纲（旁白句号 → 画面）：
00 一双鞋的账  L01 耐克专柜 / 安踏门店 → L02 巴黎耐克店 · 安踏橱窗 → L03 跑道 → L04–05 两枚营收价格牌 → L06 折合人民币对比条
              → L07–08 每 ¥100 留下：23.8 vs 8.3 → L09 片题 → L10 本集路线四镜 → L11 四盏灰灯 → L12 栏目名
01 谁在做鞋    L13 走路的鞋 → L14 耐克总部 → L15 鞋厂 → L16 95 家 / 11 国 → L17 产地条形图 → L18 晋江 · 泉州鞋厂
              → L19–20 自产点阵：21.8% / 10.9% → L21 鞋厂 → 安踏门店
02 拆开一百块  L22–26 耐克算账表（营收 → 成本 → 营销 → 运营 → 其他 → 8.3）→ L27–28 安踏算账表并排、毛利率 → L29 商场
              → L30 批发流程 → L31 安踏 / 斐乐门店 → L32 付款 → L33 安踏大店 → L34–37 两张算账表接着算到 23.8
              → L38 结论卡 → L39 喘气的跑者 → L40–41 三根条：23.8 / 14.7 / 8.3 → L42 斐乐门店
03 牌子值多少  L43 三块生意 → L44 迪桑特 · 可隆 · 狼爪 → L45 安踏大店 → L46–49 三块生意对比表 → L50 鞋 / 顾客
              → L51 公交车身广告 → L52 营销花费对比 → L53 斐乐门店 → L54 流水 300 亿+ → L55 斐乐店内 → L56 彪马
04 打折的代价  L57 打折牌 → 定价权三问 → L58 耐克工厂店 → L59 营收 / 净利润对比表 → L60 毛利率 −1.9 → L61 折扣店 · 打折立牌 · 退货
              → L62 最新财年 → L63 三里屯 → 大中华区四根条 → L64 季度 −11% / −31% → L65 首席执行官原话卡 → L66–68 安踏增长
              → L69 毛利率降的两个原因 → L70 存货周转滑杆 123 → 137
05 巴芒眼光    L71 伯克希尔股东大会 → L72–75 1991 年信三张引用卡 → L76–80 拿尺子量耐克 → L81–84 安踏：普通生意 + 多品牌
              → L85–88 回报和现金对比表 → L89–91 两张判据卡 → L92–94 回到开头 → L95 不荐股 → L96 收尾 → 署名卡 → 片尾
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import (PriceTag, LedgerTable, BarChart, CompareTable, CrossSection, DotMatrix, SliderGauge, QuoteCard, VerdictCard,
                        TitleCard, Headline, CarryTag)

NEVER = 1e9
BUFFETT = ('沃伦·巴菲特', '伯克希尔·哈撒韦 1991 年致股东信')


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    c = {k: cut(f'L{k:02d}', f'L{k + 1:02d}') for k in range(1, 96)}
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

    # ================================================================ 00 一双鞋的账
    t = WT('L01', '也可以')
    foot('nike_suzhou', 0.0, t)
    foot('anta_suzhou', t, c[1])
    t = WT('L02', '安踏在')
    foot('nike_paris', c[1], t, comps=[CarryTag('耐克年报：全世界最大的运动鞋服卖家', WT('L02', '全世界'))])
    foot('anta_bj_lize', t, c[2], comps=[CarryTag('安踏年报：在中国市场稳居领先', WT('L02', '稳居'))])
    foot('mk_track_pair', c[2], c[3], at=1.0)
    info('mk_wallet', c[3], c[5], [
        PriceTag(WT('L04', '四百六十四'), 464, '亿美元', prefix='', title='耐克 · 2026 财年（截至 2026 年 5 月）', x=600, y=470, scale=1.05,
                 rolling=True),
        PriceTag(WT('L04', '八百零二'), 802, '亿元', title='安踏 · 2025 年', x=1320, y=470, scale=1.05, rolling=True),
        Headline('账期差 5 个月，都是各自最新的一整年', WT('L05', '账期'), y=740, size=44, color='white'),
    ], dark=0.48)
    info('mk_count_cash', c[5], c[6], [
        BarChart('营收 · 折合人民币（亿元）', [
            ('耐克', 3112, 'white', WT('L06', '耐克的营收'), '≈ 3,112'),
            ('安踏', 802, 'green', WT('L06', '耐克的营收') + 0.3, '802'),
        ], lo=0, hi=3600, x=960, y=420, w=1400, label_w=200, t_in=S('L06') + 0.1, fmt='{:g}',
            caption='按 2026 年 12 月 16 日中间价 1 美元 = 6.7061 元'),
        Headline('接近 4 倍', WT('L06', '四倍'), y=700, size=84),
    ], at=2.0, dark=0.48)
    info('mk_coins', c[6], c[8], [
        BarChart('每卖 ¥100，最后留下的经营利润', [
            ('安踏 · 2025 年', 23.8, 'green', WT('L07', '二十三块八'), '¥23.8', S('L07') + 0.6),
            ('耐克 · 2026 财年', 8.3, 'white', WT('L07', '八块三'), '¥8.3', S('L07') + 0.6),
        ], lo=0, hi=30, x=960, y=400, w=1400, label_w=380, t_in=S('L07') + 0.1, fmt='{:g}',
            caption='耐克：息税前利润 · 安踏：经营溢利'),
        Headline('结果反过来了', WT('L07', '反过来'), y=660, size=60, color='white', out=S('L08') - 0.1),
        Headline('营收：只有耐克的四分之一左右', WT('L08', '四分之一'), y=660, size=52, color='white'),
        Headline('每 ¥100 留下的：将近耐克的 3 倍', WT('L08', '将近'), y=760, size=60),
    ], dark=0.45)
    info('mk_city_silhouette', c[8], c[9], [
        TitleCard('谁更「会赚钱」？', S('L09') + 0.2, sub='一双运动鞋 · 安踏和耐克', t_sub=WT('L09', '安踏和耐克'), size=120, sub_color='white'),
    ], kind='title', dark=0.42, at=3.0)
    t1, t2, t3 = WT('L10', '再把'), WT('L10', '然后'), WT('L10', '又为什么')
    foot('th_prod3', c[9], t1, comps=[CarryTag('① 鞋是谁做的', WT('L10', '鞋是谁'))])
    foot('mk_count_cash', t1, t2, at=8.0, comps=[CarryTag('② 拆开 ¥100', t1 + 0.2)])
    foot('nike_am90', t2, t3, comps=[CarryTag('③ 一块好牌子能多赚多少', t2 + 0.2)])
    foot('sale_rtm', t3, c[10], comps=[CarryTag('④ 为什么会打折', t3 + 0.1)])
    G4 = [('护城河', 'green', '', NEVER), ('定价权', 'green', '', NEVER), ('资本回报', 'green', '', NEVER), ('现金流', 'green', '', NEVER)]
    info('mk_track_slowmo', c[10], c[11], [VerdictCard(G4, title='巴菲特和芒格看生意的四个判据', x=960, y=500, w=1000,
                                                       t_in=WT('L11', '巴菲特'))], at=2.0, dark=0.42)
    info('nj_walk', c[11], c[12], [TitleCard('看懂「身边的生意」', WT('L12', '欢迎'), sub='第 5 集 · 一双运动鞋，安踏和耐克谁更会赚钱？',
                                            y=480, size=120)], kind='title', dark=0.4)

    # ================================================================ 01 谁在做鞋
    foot('mk_walk_shoes', c[12], c[13])
    foot('nike_hq_entr', c[13], c[14], comps=[CarryTag('耐克自己几乎不做鞋', S('L14') + 0.2)])
    foot('th_prod2', c[14], c[15], comps=[CarryTag('耐克年报：鞋服几乎全部由独立代工厂生产', WT('L15', '几乎全部'))])
    info('th_prod4', c[15], c[16], [
        Headline('2026 年 5 月底', S('L16') + 0.1, y=250, size=48, color='white'),
        PriceTag(WT('L16', '九十五'), 95, '家', prefix='', title='给耐克做成品鞋的工厂', x=620, y=500, scale=1.1, rolling=True),
        PriceTag(WT('L16', '十一个'), 11, '个国家', prefix='', title='分布在', x=1300, y=500, scale=1.1, rolling=True),
    ], dark=0.48)
    info('th_prod3', c[16], c[17], [
        BarChart('耐克品牌的鞋 · 2026 财年 · 产地', [
            ('越南', 52, 'white', WT('L17', '五十二'), '52%'),
            ('印度尼西亚', 27, 'white', WT('L17', '二十七'), '27%'),
            ('中国', 16, 'white', WT('L17', '十六'), '16%'),
        ], lo=0, hi=60, x=960, y=460, w=1400, label_w=300, t_in=S('L17') + 0.1, caption='耐克 2026 财年年报'),
    ], at=2.0, dark=0.48)
    t1, t2 = WT('L18', '自己保留'), WT('L18', '其余')
    foot('jj_gate', c[17], t1, comps=[CarryTag('安踏：混合模式', WT('L18', '混合模式'))])
    foot('qz_tensile', t1, t2, comps=[CarryTag('自己保留一部分工厂', t1 + 0.2)])
    foot('qz_cutting', t2, c[18], comps=[CarryTag('其余交给外面的厂家做', t2 + 0.2)])
    info('qz_stitch', c[18], c[20], [
        Headline('2025 年 · 卖出去的鞋里，绿点 = 自己工厂做的（按双数）', S('L19') + 0.1, y=230, size=44, color='white'),
        DotMatrix((10, 10), [(22, WT('L19', '两成'), 'green')], x=620, y=520, r=10, gap=28, order='bt',
                  label=('安踏品牌 · 21.8%', WT('L19', '两成')), t_in=WT('L19', '安踏品牌')),
        DotMatrix((10, 10), [(11, WT('L19', '一成'), 'green')], x=1300, y=520, r=10, gap=28, order='bt',
                  label=('斐乐 · 10.9%', WT('L19', '一成')), t_in=WT('L19', '斐乐')),
        Headline('灰点：外面的厂家做', WT('L20', '大多'), y=860, size=44),
    ], dark=0.5)
    t = WT('L21', '赚钱的差距')
    foot('qz_marking', c[20], t, comps=[CarryTag('做鞋这一环：两家路子差不多', WT('L21', '差不多'))])
    foot('anta_bj_wanda', t, c[21], comps=[CarryTag('差距更多在鞋离开工厂以后', WT('L21', '离开工厂'))])

    # ================================================================ 02 拆开一百块
    NX, AX, TOP = 490, 1430, 223                  # 两张算账表并排：耐克在左、安踏在右，顶边对齐
    n_rows = [('营收', 100, S('L22') + 0.3),
              ('成本（进货、仓储、运输）', -57.1, WT('L23', '五十七块一')),
              ('营销（广告、代言、赛事）', -10.2, WT('L24', '十块二')),
              ('运营（工资、房租、研发、管理）', -24.5, WT('L25', '二十四块五')),
              ('其他收支', 0.1, WT('L26', '其他收支'))]
    n_tot = ('留下：经营利润', 8.3, WT('L26', '八块三'))
    a_rows = [('营收', 100, S('L27') + 0.3),
              ('成本', -38.0, WT('L28', '三十八块')),
              ('销售、分销和管理', -41.9, WT('L34', '四十一块九')),
              ('其他收入（含政府补贴 ¥3.5）', 3.7, WT('L35', '三块七'))]
    a_tot = ('留下：经营利润', 23.8, WT('L36', '二十三块八'))

    YUAN = lambda x: f'¥{x:.1f}' if x < 100 else f'¥{x:g}'    # 38.0 也写成 ¥38.0，和别的行对齐小数位
    def ledgers(t_n, t_a, out):
        hn = 96 + 6 * 78 + 30 + 40; ha = 96 + 5 * 78 + 30 + 40
        return [LedgerTable('耐克 · 2026 财年 · 每 ¥100', n_rows, n_tot, x=NX, y=TOP + hn / 2, w=840, fmt=YUAN, t_in=t_n, out=out,
                            note='经营利润按息税前利润', plus=True),
                LedgerTable('安踏 · 2025 年 · 每 ¥100', a_rows, a_tot, x=AX, y=TOP + ha / 2, w=840, fmt=YUAN, t_in=t_a, out=out,
                            note='经营溢利，含政府补贴', plus=True)]

    overlays.extend(ledgers(S('L22') + 0.1, S('L27') + 0.1, c[28] - 0.3))
    info('nike_suzhou', c[21], c[23], [], dark=0.55)
    info('mk_stadium_london', c[23], c[24], [], dark=0.55)
    info('mk_chart_meeting', c[24], c[26], [], dark=0.55)
    o28 = c[28] - 0.3
    overlays.extend([Headline('毛利 = 营收 − 成本', WT('L28', '叫作毛利'), x=AX, y=840, size=44, color='white', out=o28),
                     Headline('毛利率 62.0%', WT('L28', '百分之六十二'), x=AX, y=910, size=52, out=o28),
                     Headline('毛利率 42.9%', WT('L28', '四十二点九'), x=NX, y=910, size=52, color='white', out=o28)])
    info('anta_sz02', c[26], c[28], [], dark=0.55)
    foot('gz_mall', c[28], c[29], comps=[CarryTag('卖法上的不同', WT('L29', '卖法'))])
    info('mk_box_handover', c[29], c[30], [
        CrossSection([('耐克', '先把鞋卖给商场和零售商', WT('L30', '耐克先把')),
                      ('商场和零售商', '再加价', WT('L30', '零售商再')),
                      ('顾客', '', WT('L30', '卖给顾客'))],
                     x=960, y=480, w=1500, box_h=150, title='耐克品牌：约六成（60.7%）营收来自批发', t_in=WT('L30', '六成'), hi=1),
        Headline('这一段加价，算不进耐克的营收', WT('L30', '这一段'), y=780, size=56),
    ], at=1.0, dark=0.48)
    t = WT('L31', '斐乐和')
    foot('anta_fuding', c[30], t, comps=[CarryTag('安踏品牌：七成多（72.4%）营收来自自己的店和网上', WT('L31', '七成多'))])
    foot('fila_sz01', t, c[31], comps=[CarryTag('斐乐和其他品牌：自己开店，直接卖给顾客', t + 0.3)])
    foot('mk_card_phone', c[31], c[32], at=1.0, comps=[CarryTag('零售价直接算进营收 → 毛利率高', WT('L32', '零售价'))])
    foot('anta_bj_yyc', c[32], c[33], comps=[CarryTag('自己开店：卖货的开销也要自己担', WT('L33', '自己承担'))])
    o37 = S('L38') + 1.0                          # 两张表留到“光看毛利率还不够”说出口，再换结论卡
    overlays.extend(ledgers(c[33] + 0.15, c[33] + 0.15, o37))
    overlays.extend([Headline('比耐克花得还多', WT('L34', '花得还更多'), x=AX, y=840, size=48, out=S('L35') - 0.1),
                     Headline('营销 + 运营：¥34.7', WT('L34', '三十四块七'), x=NX, y=920, size=48, color='white', out=S('L35') - 0.1),
                     Headline('扣掉补贴：还剩约 ¥20', WT('L37', '扣掉补贴'), x=AX, y=840, size=48, color='white', out=o37),
                     Headline('比耐克多约 ¥12', WT('L37', '十二块'), x=AX, y=910, size=52, out=o37)])
    info('anta_bj_yyc', c[33], c[35], [], dark=0.55)
    info('mk_count_cash', c[35], o37 + 0.3, [], at=4.0, dark=0.55)
    info('mk_coins', o37 + 0.3, c[38], [
        TitleCard('光看「毛利率」还不够', o37 + 0.4, sub='要看把开店、营销这些开销都算进去以后，还剩多少', t_sub=WT('L38', '要看的'),
                  size=100, sub_color='white'),
    ], kind='title', dark=0.42, at=3.0)
    foot('mk_breath', c[38], c[39], comps=[CarryTag('公平起见：这一年，耐克正处在低谷', WT('L39', '低谷'))])
    info('nike_hq', c[39], c[41], [
        Headline('耐克 2022 财年 · 营收 467 亿美元，和最新一年差不多', WT('L40', '四百六十七'), y=240, size=40, color='white'),
        BarChart('每卖 ¥100，留下的经营利润', [
            ('安踏 · 2025 年', 23.8, 'green', WT('L41', '二十三块八'), '¥23.8'),
            ('耐克 · 2022 财年', 14.7, 'white', WT('L40', '十四块七'), '¥14.7'),
            ('耐克 · 2026 财年', 8.3, 'grey', S('L40') + 0.4, '¥8.3'),
        ], lo=0, hi=30, x=960, y=520, w=1400, label_w=380, t_in=S('L40') + 0.2, fmt='{:g}'),
        Headline('拿耐克的好年份来比，安踏也高出一截', WT('L41', '高出'), y=790, size=52),
    ], dark=0.5)
    t = WT('L42', '一部分答案')
    foot('fila_dg', c[41], t, comps=[CarryTag('多出来的这一截，从哪儿来？', S('L42') + 0.2)])
    foot('fila_sz30', t, c[42], comps=[CarryTag('一部分答案：安踏自己的几块牌子', WT('L42', '几块牌子'))])

    # ================================================================ 03 牌子值多少
    info('anta_store', c[42], c[43], [
        Headline('安踏年报：生意分成三块', S('L43') + 0.1, y=300, size=56, color='white'),
        Headline('安踏品牌', WT('L43', '安踏品牌'), x=480, y=520, size=72),
        Headline('斐乐', WT('L43', '斐乐'), x=960, y=520, size=72),
        Headline('其他品牌', WT('L43', '其他品牌'), x=1440, y=520, size=72),
    ], dark=0.48)
    t1, t2 = WT('L44', '可隆'), WT('L44', '德国')
    foot('descente_gz', c[43], t1, comps=[CarryTag('其他品牌：迪桑特', WT('L44', '迪桑特'))])
    foot('kolon_hk', t1, t2, comps=[CarryTag('可隆', t1 + 0.1)])
    foot('jw_munich', t2, c[44], comps=[CarryTag('狼爪 · 2025 年 5 月收购', t2 + 0.1)])
    foot('anta_sz02', c[44], c[45])
    seg = CompareTable(['毛利', '经营利润'], [
        ('安踏品牌 · 大众专业运动', [('¥53.6', WT('L46', '五十三块六')), ('¥20.7', WT('L46', '二十块七'))], WT('L46', '安踏品牌')),
        ('斐乐 · 高端运动时尚', [('¥66.4', WT('L47', '六十六块四')), ('¥26.1', WT('L47', '二十六块一'))], WT('L47', '斐乐')),
        ('其他品牌', [('¥71.8', WT('L48', '七十一块八')), ('¥27.9', WT('L48', '二十七块九'))], WT('L48', '其他品牌')),
    ], x=960, y=430, w=1400, row_h=92, title='2025 年 · 每卖 ¥100', t_in=S('L46') + 0.1, out=c[49] - 0.3)
    overlays.append(seg)
    info('anta_suzhou', c[45], c[46], [], dark=0.52)
    info('fila_sz30', c[46], c[47], [], dark=0.52)
    info('mk_snow_aerial', c[47], c[48], [], at=3.0, dark=0.52)
    overlays.extend([Headline('毛利高：有一部分是零售加价算进了营收', WT('L49', '有一部分'), y=760, size=46, color='white', out=c[49] - 0.3),
                     Headline('扣掉开店开销以后：仍比安踏品牌多 ¥5–7', WT('L49', '多五到七'), y=850, size=52, out=c[49] - 0.3)])
    info('fila_dg', c[48], c[49], [], dark=0.52)
    t = WT('L50', '顾客愿意')
    foot('nike_am90', c[49], t)
    foot('mk_crosswalk', t, c[50], comps=[CarryTag('品牌溢价：顾客愿意为一块牌子多付的钱', WT('L50', '品牌溢价'))])
    foot('anta_bus', c[50], c[51], comps=[CarryTag('品牌溢价要一直花钱养', WT('L51', '花钱养'))])
    info('mk_stadium_aerial', c[51], c[52], [
        Headline('耐克这一年的营销费用：47.5 亿美元', WT('L52', '四十七亿'), y=250, size=48, color='white'),
        BarChart('一年的营销 / 广告推广花费 · 折合人民币（亿元）', [
            ('耐克', 319, 'white', WT('L52', '三百多亿'), '≈ 319'),
            ('安踏', 64, 'green', WT('L52', '安踏一年'), '≈ 64'),
        ], lo=0, hi=360, x=960, y=500, w=1400, label_w=200, t_in=WT('L52', '折合'), fmt='{:g}',
            caption='耐克含运动员代言和赛事；安踏为“广告及宣传开支” · 1 美元 = 6.7061 元'),
        Headline('将近 5 倍', WT('L52', '五倍'), y=760, size=84),
    ], at=2.0, dark=0.48)
    foot('fila_sz01', c[52], c[53], comps=[CarryTag('另一条路：外国牌子拿来，在中国经营', WT('L53', '一条路'))])
    info('fila_sz01', c[53], c[54], [
        PriceTag(WT('L54', '三百亿'), '300+', '亿元', title='斐乐 · 在安踏手里十几年 · 零售流水', x=960, y=440, scale=1.2),
        Headline('流水 = 门店卖出去的零售额，不是安踏的营收', WT('L54', '三百亿') + 0.8, y=700, size=36, color='grey'),
    ], dark=0.48)
    t = WT('L55', '在中国开店')
    foot('fila_sz30', c[54], t, comps=[CarryTag('牌子是别人建好的', WT('L55', '别人建好'))])
    foot('mk_wallet', t, c[55], at=8.0, comps=[CarryTag('开店、管货，把溢价变成利润：靠安踏自己', WT('L55', '靠的是'))])
    t = WT('L56', '花了约')
    foot('puma_sanlitun', c[55], t, comps=[CarryTag('2026 年 10 月 · 另一个外国牌子：彪马', WT('L56', '另一个'))])
    info('puma_sanlitun', t, c[56], [
        Headline('2026 年 10 月完成', t + 0.1, y=240, size=44, color='white'),
        PriceTag(WT('L56', '十五亿'), 15, '亿欧元', prefix='约 €', title='安踏花的钱', x=620, y=470, scale=1.05),
        PriceTag(WT('L56', '百分之二十九'), 29, '%', prefix='', title='买下德国彪马的股份 · 成为最大股东', x=1300, y=470, scale=1.05),
        Headline('发生在 2025 年以后，不在上面这些账里', WT('L56', '不在上面'), y=740, size=46),
    ], dark=0.5)

    # ================================================================ 04 打折的代价
    t = WT('L57', '价格定得高')
    foot('sale_bkk', c[56], t)
    info('mk_red_shoes', t, c[57], [
        Headline('定价权', t, y=300, size=96),
        Headline('价格定得高', t + 0.1, y=470, size=56, color='white'),
        Headline('少打折', WT('L57', '少打折'), y=570, size=56, color='white'),
        Headline('顾客还肯不肯买账？', WT('L57', '顾客还肯'), y=670, size=56, color='white'),
    ], dark=0.45)
    foot('nike_factory_ext', c[57], c[58], comps=[CarryTag('这几年，耐克的定价权受到了考验', WT('L58', '考验'))])
    info('mk_dollar_hand', c[58], c[59], [
        CompareTable(['2022 财年', '2026 财年'], [
            ('营收', [('467 亿美元', WT('L59', '二〇二二')), ('464 亿美元', WT('L59', '最新一个'))], S('L59') + 0.1),
            ('净利润', [('60 亿美元', WT('L59', '六十亿')), ('31 亿美元', WT('L59', '三十一亿'), 'red')], WT('L59', '净利润')),
        ], x=960, y=420, w=1300, row_h=96, title='耐克', t_in=S('L59') + 0.1),
        Headline('净利润少了将近一半', WT('L59', '将近一半'), y=700, size=72, color='red'),
    ], dark=0.5)
    info('sale_bkk', c[59], c[60], [
        BarChart('耐克 · 2025 财年 · 毛利率变化（百分点）', [('毛利率', -1.9, 'red', WT('L60', '一点九'), '−1.9')],
                 lo=-3, hi=0.5, x=960, y=400, w=1300, label_w=240, t_in=S('L60') + 0.1, fmt='{:g}', caption='耐克 2025 财年年报：降到 42.7%'),
        Headline('年报说的头一个原因：折扣变多了', WT('L60', '头一个'), y=660, size=56),
    ], dark=0.5)
    t1, t2 = WT('L61', '给批发商'), WT('L61', '也接受')
    foot('nike_factory_int', c[60], t1, comps=[CarryTag('为了减少一些鞋款的存货：自己的店和网上加大降价', WT('L61', '加大降价'))])
    foot('sale_rtm', t1, t2, at=1.0, comps=[CarryTag('给批发商更多折扣', t1 + 0.1)])
    foot('mk_box_seal', t2, c[61], at=2.0, comps=[CarryTag('也接受了更多退货', t2 + 0.1)])
    info('nike_paris', c[61], c[62], [
        Headline('最新一个财年 · 2026 财年', S('L62') + 0.1, y=280, size=48, color='white'),
        Headline('毛利率：回升 0.2 个百分点', WT('L62', '零点二'), y=440, size=60, color='green'),
        Headline('营收：比 2024 财年少一成', WT('L62', '一成'), y=570, size=60, color='red'),
        Headline('514 亿美元 → 464 亿美元', WT('L62', '一成') + 0.4, y=660, size=44, color='white'),
    ], dark=0.5)
    t = WT('L63', '两年里')
    foot('nike_sanlitun', c[62], t, comps=[CarryTag('耐克大中华区', WT('L63', '大中华区'))])
    info('wh_crowd', t, c[63], [
        BarChart('耐克大中华区（亿美元）', [
            ('营收 · 2024 财年', 75.45, 'white', WT('L63', '七十五亿'), '75'),
            ('营收 · 2026 财年', 58.47, 'red', WT('L63', '五十八亿'), '58'),
            ('经营利润 · 2024 财年', 23.09, 'white', WT('L63', '二十三亿'), '23'),
            ('经营利润 · 2026 财年', 12.78, 'red', WT('L63', '十三亿'), '13'),
        ], lo=0, hi=85, x=960, y=500, w=1400, label_w=380, t_in=t + 0.1, fmt='{:g}', caption='耐克 2026 财年年报 · 分部资料'),
    ], at=2.0, dark=0.5)
    info('nike_hq_entr', c[63], c[64], [
        BarChart('最新一个季度（截至 2026 年 11 月）· 比上年同期', [
            ('营收', -11, 'red', WT('L64', '百分之十一'), '−11%'),
            ('净利润', -31, 'red', WT('L64', '百分之三十一'), '−31%'),
        ], lo=-40, hi=0, x=960, y=450, w=1300, label_w=240, t_in=S('L64') + 0.1, fmt='{:g}%', caption='耐克 2027 财年第二季度业绩公告'),
    ], dark=0.5)
    info('nike_hq2', c[64], c[65], [
        QuoteCard('Consistent with the path we outlined at Investor Day, it will take time for that progress to show up in our '
                  'overall results.',
                  '和我们在投资者日讲过的路径一致，\n这些进展要体现在整体业绩上，还需要时间。', '艾略特·希尔（耐克总裁兼首席执行官）',
                  '2027 财年第二季度业绩公告', S('L65') + 0.1, t_zh=WT('L65', '有进展'), x=960, y=480, w=1560),
    ], dark=0.4)
    foot('anta_bj_wanda', c[65], c[66])
    info('anta_bj_wanda', c[66], c[68], [
        BarChart('安踏品牌 · 营收增长', [
            ('2025 年', 3.7, 'white', WT('L67', '百分之三点七'), '+3.7%'),
            ('2026 年上半年', 4.8, 'white', WT('L68', '百分之四点八'), '+4.8%', WT('L68', '二〇二六')),
        ], lo=0, hi=10, x=960, y=380, w=1300, label_w=320, t_in=S('L67') + 0.1, fmt='{:g}%'),
        Headline('经营利润率：比上年同期低 0.8 个百分点', WT('L68', '零点八'), y=640, size=50, color='red'),
        Headline('公司自己说：大众运动赛道，竞争持续激烈', WT('L68', '竞争持续'), y=740, size=48, color='white'),
    ], dark=0.5)
    info('mk_box_handover', c[68], c[69], [
        BarChart('2025 年 · 毛利率下降（百分点）', [
            ('安踏品牌', -0.9, 'red', WT('L69', '安踏品牌'), '−0.9'),
            ('斐乐', -1.4, 'red', WT('L69', '斐乐'), '−1.4'),
        ], lo=-2, hi=0, x=960, y=330, w=1300, label_w=240, t_in=S('L69') + 0.1, fmt='{:g}'),
        Headline('① 在产品上投入的成本更高', WT('L69', '一是'), y=600, size=50, color='white'),
        Headline('② 网上卖的占比变高：网上生意毛利率通常较低', WT('L69', '二是'), y=690, size=50, color='white'),
    ], at=2.0, dark=0.5)
    info('mk_inventory', c[69], c[70], [
        SliderGauge('安踏全集团 · 平均存货周转天数（2024 年 → 2025 年）', 100, 150, [(WT('L70', '一百二十三'), 123), (WT('L70', '一百三十七'), 137)],
                    x=960, y=480, w=1200, unit=' 天', ticks=5, t_in=S('L70') + 0.1, marks=[(123, '2024 年 · 123 天', WT('L70', '一百三十七'))],
                    caption='安踏 2025 年年报'),
        Headline('货从进仓库到卖出去：平均多等了两个星期', WT('L70', '两个星期'), y=760, size=50),
    ], at=2.0, dark=0.5)

    # ================================================================ 05 巴芒眼光
    t = WT('L71', '巴菲特在')
    foot('brk_2025', c[70], t, comps=[CarryTag('怎么判断一门生意好不好？', S('L71') + 0.2)])
    foot('buffett_selectusa', t, c[71], comps=[CarryTag('伯克希尔 1991 年致股东信', WT('L71', '一九九一'))])
    info('buffett_ku', c[71], c[72], [
        QuoteCard('An economic franchise arises from a product or service that: (1) is needed or desired; (2) is thought by its customers '
                  'to have no close substitute and; (3) is not subject to price regulation.',
                  '经济特许权来自这样的产品或服务：\n①顾客需要或者想要；②顾客认为没有相近的替代品；③价格不受管制。', *BUFFETT,
                  S('L72') + 0.1, t_zh=WT('L72', '经济特许权'), x=960, y=480, w=1600),
    ], dark=0.38)
    info('buffett_ku', c[72], c[74], [
        QuoteCard('The existence of all three conditions will be demonstrated by a company’s ability to regularly price its product or '
                  'service aggressively and thereby to earn high rates of return on capital. Moreover, franchises can tolerate '
                  'mis-management. Inept managers may diminish a franchise’s profitability, but they cannot inflict mortal damage.',
                  '三个条件都满足，表现为能经常大胆定价，从而赚到很高的资本回报。\n而且，有特许权的生意经得起管理失误：\n'
                  '无能的经理人会让它少赚，却伤不了它的根本。', *BUFFETT,
                  c[72] + 0.1, t_zh=WT('L73', '这样的生意'), x=960, y=480, w=1640),
    ], at=4.0, dark=0.38)
    info('brk_2025', c[74], c[75], [
        QuoteCard('In contrast, “a business” earns exceptional profits only if it is the low-cost operator or if supply of its product '
                  'or service is tight.',
                  '相反，“普通生意”只有在成本做到最低，\n或者产品、服务供应紧张的时候，才赚得到超额利润。', *BUFFETT,
                  S('L75') + 0.1, t_zh=WT('L75', '普通的生意'), x=960, y=480, w=1560),
    ], dark=0.4)
    foot('nike_portland', c[75], c[76], comps=[CarryTag('拿这把尺子量一量：耐克 · 2026 财年', WT('L76', '量一量'))])
    t = WT('L77', '要换的')
    foot('mk_bball_indoor', c[76], t, comps=[CarryTag('营销一年 47.5 亿美元：广告、代言、赛事', WT('L77', '花大钱'))])
    info('mk_stadium_london', t, c[77], [
        Headline('要换的', t + 0.1, y=400, size=56, color='white'),
        Headline('顾客心里那份「没有相近的替代品」', WT('L77', '顾客心里'), y=520, size=72),
    ], dark=0.45)
    t = WT('L78', '说明')
    foot('mk_inventory', c[77], t, comps=[CarryTag('前两年：不得不加大折扣来清存货', WT('L78', '加大折扣'))])
    foot('nike_factory_ext', t, c[78], comps=[CarryTag('至少一部分鞋款：撑不住原来的价格', WT('L78', '撑不住'))])
    info('nike_portland', c[78], c[79], [
        Headline('就算在低谷里', S('L79') + 0.1, y=260, size=52, color='white'),
        PriceTag(WT('L79', '百分之十八点七'), 18.7, '%', prefix='', dec=1, title='耐克 · 投入资本回报率（按耐克自己的算法）', x=960, y=480,
                 scale=1.2, rolling=True),
        Headline('截至 2026 年 5 月底 · 耐克 2026 财年年报', WT('L79', '百分之十八点七') + 0.6, y=700, size=30, color='grey'),
    ], dark=0.48)
    info('mk_breath', c[79], c[80], [
        TitleCard('只是「少赚了一些」？', WT('L80', '只是让'), sub='还是伤到了根本？', t_sub=WT('L80', '还是伤'), size=100, sub_color='white'),
        Headline('接下来要看的', S('L80') + 0.1, y=320, size=44, color='grey'),
    ], kind='title', dark=0.42, at=4.0)
    foot('anta_bj_lize', c[80], c[81], comps=[CarryTag('安踏是另一种样子', S('L81') + 0.1)])
    c83 = WT('L84', '是把') - 0.2                 # 两栏对比多留到“安踏更突出的本事”，右栏数字才读得完
    XL, XR = 560, 1360
    left = [Headline('安踏品牌', WT('L82', '安踏品牌'), x=XL, y=300, size=64, color='white', out=c83 - 0.3),
            Headline('大众价位 · 竞争激烈', WT('L82', '大众价位'), x=XL, y=440, size=46, color='white', out=c83 - 0.3),
            Headline('更像「普通生意」', WT('L82', '更像'), x=XL, y=540, size=52, out=c83 - 0.3),
            Headline('靠把成本和效率做到最好', WT('L82', '要靠'), x=XL, y=640, size=46, color='white', out=c83 - 0.3),
            Headline('2025 年 · 每 ¥100', WT('L82', '要靠') + 0.8, x=XL, y=735, size=28, color='grey', out=c83 - 0.3),
            Headline('毛利 ¥53.6 · 经营利润 ¥20.7', WT('L82', '要靠') + 0.8, x=XL, y=782, size=32, color='grey', out=c83 - 0.3)]
    overlays.extend(left)
    info('anta_bj_lize', c[81], c[82], [], dark=0.52)
    o83 = c83 - 0.3
    overlays.extend([Headline('斐乐和其他品牌', S('L83') + 0.1, x=XR, y=300, size=64, color='white', out=o83),
                     Headline('更接近有定价权的生意', WT('L83', '更接近'), x=XR, y=440, size=46, color='green', out=o83),
                     Headline('毛利更高', WT('L83', '毛利更高'), x=XR, y=540, size=52, color='white', out=o83),
                     Headline('扣掉开销后留下的也更多', WT('L83', '扣掉开销'), x=XR, y=640, size=46, color='white', out=o83),
                     Headline('2025 年 · 每 ¥100 · 斐乐 / 其他品牌', WT('L83', '毛利更高') + 0.3, x=XR, y=735, size=28, color='grey', out=o83),
                     Headline('毛利 ¥66.4 / ¥71.8 · 经营利润 ¥26.1 / ¥27.9', WT('L83', '毛利更高') + 0.3, x=XR, y=782, size=32, color='grey',
                              out=o83)])
    info('fila_sz30', c[82], c83, [], dark=0.52)
    t = WT('L84', '它的定价权')
    foot('jw_outdoor', c83, t, comps=[CarryTag('安踏的本事：把一块块牌子在中国经营好', WT('L84', '经营好'))])
    foot('mk_hike_forest', t, c[84], comps=[CarryTag('定价权：不少是从外面拿来、再自己养大的', WT('L84', '养大'))])
    foot('mk_chart_meeting', c[84], c[85])
    tab = CompareTable(['安踏 · 2025 年', '耐克 · 2026 财年'], [
        ('股东权益回报率', [('21.3%', WT('L86', '二十一点三')), ('≈ 22%', WT('L87', '两成出头'))], WT('L86', '股东权益回报率')),
        ('经营活动带来的现金', [('¥210 亿', WT('L86', '二百一十亿'), 'green'), ('29 亿美元', WT('L88', '二十九亿'), 'red')],
         WT('L86', '经营活动')),
        ('净利润', [('¥136 亿', WT('L86', '净利润')), ('31 亿美元', WT('L88', '七十四亿'))], WT('L86', '净利润')),
    ], x=960, y=400, w=1440, row_h=92, t_in=S('L86') + 0.1, out=c[88] - 0.3)
    overlays.append(tab)
    info('mk_meeting', c[85], c[86], [
        Headline('安踏：现金比赚到的净利润还多', WT('L86', '比赚到'), y=760, size=48, color='green'),
    ], dark=0.52)
    info('mk_chart_meeting', c[86], c[87], [
        Headline('耐克多年回购股票：回购的钱从股东权益里扣掉', WT('L87', '回购股票'), y=740, size=44, color='white'),
        Headline('分母变小 → 这个比例被抬高了一些', WT('L87', '抬高'), y=820, size=48),
    ], at=1.0, dark=0.52)
    info('mk_count_cash', c[87], c[88], [
        Headline('耐克：比 2024 财年的 74 亿美元少了六成多，也比净利润少', WT('L88', '七十四亿'), y=760, size=44, color='red'),
    ], at=10.0, dark=0.52)
    NIKE = [('护城河', 'green', '牌子还是全世界最大', WT('L90', '绿灯', 0)),
            ('定价权', 'yellow', '前两年靠打折清过存货，最新一个季度折扣还在增加', WT('L90', '黄灯', 0)),
            ('资本回报', 'green', '投入资本回报率 18.7%', WT('L90', '绿灯', 1)),
            ('现金流', 'yellow', '经营现金 29 亿美元，少于净利润', WT('L90', '黄灯', 1))]
    ANTA = [('护城河', 'yellow', '主品牌竞争激烈，优势更多在多品牌的经营', WT('L91', '黄灯', 0)),
            ('定价权', 'yellow', '高端的牌子强，主品牌弱', WT('L91', '黄灯', 1)),
            ('资本回报', 'green', '股东权益回报率 21.3%', WT('L91', '绿灯', 0)),
            ('现金流', 'green', '经营现金 ¥210 亿，比净利润多', WT('L91', '绿灯', 1))]
    info('nike_hq', c[88], c[90], [VerdictCard(NIKE, title='巴芒判据 · 耐克', x=960, y=500, w=1560, t_in=S('L89') + 0.1)], at=2.0, dark=0.42)
    info('anta_suzhou', c[90], c[91], [VerdictCard(ANTA, title='巴芒判据 · 安踏', x=960, y=500, w=1560, t_in=S('L91') + 0.1)], dark=0.42)
    foot('mk_bridge_pair', c[91], c[92], comps=[CarryTag('回到开头：谁更会赚钱？', S('L92') + 0.2)])
    info('mk_park_pair', c[92], c[94], [
        BarChart('每卖 ¥100 留下', [
            ('安踏', 23.8, 'green', S('L93') + 0.4, '¥23.8'),
            ('耐克', 8.3, 'white', S('L93') + 0.4, '¥8.3'),
        ], lo=0, hi=30, x=490, y=440, w=820, label_w=150, t_in=S('L93') + 0.1, fmt='{:g}'),
        BarChart('一年的经营利润 · 折合人民币（亿元）', [
            ('安踏', 191, 'green', WT('L94', '一百九十一'), '191'),
            ('耐克', 258, 'white', WT('L94', '二百五十多亿'), '≈ 258'),
        ], lo=0, hi=300, x=1430, y=440, w=820, label_w=150, t_in=WT('L93', '比一年'), fmt='{:g}'),
        Headline('留下的比例：安踏高', WT('L93', '是安踏'), x=490, y=680, size=52, color='green'),
        Headline('赚到的总数：耐克多', WT('L93', '还是耐克'), x=1430, y=680, size=52),
        Headline('耐克就算在低谷：38.5 亿美元 · 1 美元 = 6.7061 元', WT('L94', '二百五十多亿') + 0.5, x=1430, y=760, size=28,
                 color='grey'),
    ], at=2.0, dark=0.48)
    info('mk_shibuya', c[94], c[95], [Headline('两家都是上市公司', S('L95') + 0.1, y=320, size=52, color='white'),
                                     TitleCard('好生意 ≠ 好股票', WT('L95', '好生意'), sub='值不值得买，还要看价格 · 本片不构成任何投资建议',
                                               t_sub=WT('L95', '值不值得'), size=120)], kind='title', dark=0.4, at=1.0)
    t = WT('L96', '安踏的本事')
    foot('mk_lace', c[95], t, at=2.0, comps=[CarryTag('耐克：让全世界的人愿意为一块牌子多付钱', WT('L96', '多付钱'))])
    foot('mk_earbuds', t, t_main, comps=[CarryTag('安踏：把多收来的钱，尽量多地留下来', WT('L96', '留下来'))])
    info('mk_park_run', t_main, t_end, [
        Headline('画面　实拍：维基共享资源（Shwangtianyuan、N509FZ、Mercureuma、Brandon Carson、Coolcaesar、Parker Knight、Strubbl、', t_main + 0.2,
                 y=230, size=26, color='white'),
        Headline('PaulGorduiz106、Mauro Parra-Miranda、Steve Morgan、DOING SHOES、Thomas Dahlstrøm Nielsen、BUGEE TIANM、Walking China 等，', t_main + 0.2,
                 y=272, size=26, color='white'),
        Headline('CC BY / CC BY-SA / CC0 / 公有领域，完整署名见视频简介）；Mixkit（免费许可）', t_main + 0.2,
                 y=314, size=26, color='white'),
        Headline('配乐　Kevin MacLeod（incompetech.com，经维基共享资源），CC BY 3.0：', t_main + 0.5, y=390, size=28, color='white'),
        Headline('MUSIC_CREDITS', t_main + 0.5, y=435, size=28, color='white'),
        Headline('数据　耐克 2022、2025、2026 财年年报（10-K）与 2027 财年第二季度业绩公告；安踏体育 2025 年年报、2026 年中期报告、', t_main + 0.8,
                 y=510, size=28, color='white'),
        Headline('收购彪马股份的公告（2026 年 1 月、10 月）；伯克希尔·哈撒韦 1991 年致股东信；2026 年 12 月 16 日人民币汇率中间价', t_main + 0.8,
                 y=555, size=28, color='white'),
        Headline('鞋厂画面是福建泉州、泰国大城府的一般鞋厂，不是耐克或安踏的工厂', t_main + 1.1, y=645, size=28, color='grey'),
        Headline('本片不构成投资建议', t_main + 1.1, y=695, size=28, color='grey'),
    ], at=0.0, dark=0.35, kind='title')

    chapters = [
        dict(no='00', name='一双鞋的账', beats=[('营收差近4倍', WT('L06', '四倍')), ('利润率近3倍', WT('L08', '三倍')),
                                             ('谁更会赚钱', S('L09'))]),
        dict(no='01', name='谁在做鞋', beats=[('95家代工厂', WT('L16', '九十五')), ('越南占52%', WT('L17', '五十二')),
                                           ('自产两成', WT('L19', '两成')), ('差距在出厂后', WT('L21', '离开工厂'))]),
        dict(no='02', name='拆开一百块', beats=[('耐克留¥8.3', WT('L26', '八块三')), ('毛利率62%', WT('L28', '百分之六十二')),
                                             ('六成靠批发', WT('L30', '六成')), ('开销¥41.9', WT('L34', '四十一块九')),
                                             ('安踏留¥23.8', WT('L36', '二十三块八')), ('好年份¥14.7', WT('L40', '十四块七'))]),
        dict(no='03', name='牌子值多少', beats=[('三块生意', S('L43')), ('多¥5–7', WT('L49', '多五到七')), ('营销近5倍', WT('L52', '五倍')),
                                             ('流水300亿+', WT('L54', '三百亿')), ('彪马29%', WT('L56', '百分之二十九'))]),
        dict(no='04', name='打折的代价', beats=[('净利润近减半', WT('L59', '将近一半')), ('折扣变多', WT('L60', '折扣')),
                                             ('大中华区下滑', WT('L63', '大中华区')), ('季度−31%', WT('L64', '百分之三十一')),
                                             ('增长放缓', WT('L67', '三点七')), ('存货137天', WT('L70', '一百三十七'))]),
        dict(no='05', name='巴芒眼光', beats=[('经济特许权', WT('L72', '经济特许权')), ('回报率18.7%', WT('L79', '十八点七')),
                                           ('普通生意', WT('L82', '普通生意')), ('回报和现金', S('L85')), ('四盏灯', S('L89')),
                                           ('谁更会赚钱', S('L92')), ('不荐股', WT('L95', '好生意'))]),
    ]
    starts = [0.0, c[12], c[21], c[42], c[56], c[70], t_main]
    for i, ch in enumerate(chapters):
        ch['t0'] = starts[i]; ch['t1'] = starts[i + 1]

    # 配乐（制作宪章：先画能量曲线、不循环到底、卡点落在画面上）。Kevin MacLeod（incompetech.com）。本期 incompetech 官网
    # 连不上，曲目取自维基共享资源（Fæ 从 incompetech 转存的 ISRC 版本，文件页许可 CC BY 3.0），署名按文件页许可写 3.0；
    # 每期换一套曲目，不与前四期重复；选曲理由见文件末尾 MUSIC 的注释。
    MB = 'assets/music/'
    cr = lambda n: f'"{n}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 3.0'
    TR = MUSIC
    energy = [(0, 0.5), (c[8], 0.5), (c[8] + 0.4, 1.5), (c[12] - 0.3, 1.5), (c[12] + 1.0, 0.0),
              (c[21] - 0.6, 0.0), (c[21] + 0.2, -0.5), (S('L23') + 0.5, -1.0),
              (c[42] - 0.6, -1.0), (c[42] + 0.2, 0.5), (S('L44'), 0.5), (S('L46') + 0.5, -0.5),
              (c[56] - 0.6, -0.5), (c[56], 0.0), (S('L58') + 0.3, 0.0),
              (c[70] - 0.6, 0.0), (c[70] + 0.2, 1.0), (S('L72') + 0.5, 0.0),
              (c[95], 0.0), (T.end, 2.5), (t_main, 3.5), (t_end, 3.5)]
    hits = [dict(t=E('L08') + 0.05, kind='drop', dur=0.9, depth=12.0, note='将近耐克的三倍 → 谁更会赚钱'),
            dict(t=E('L91') + 0.05, kind='drop', dur=1.0, depth=12.0, note='两张判据卡亮完')]
    music = dict(segments=[
        dict(file=MB + TR[0] + '.mp3', cue=max(0.0, c[3] - 12.81), first_beat=FIRST_BEAT[0],
             until=c[12] + 0.6, fade_in=0.2, fade_out=1.6, credit=cr(TR[0])),   # 13.65 秒全乐队进来，落在切到钱包这一刀
        dict(file=MB + TR[1] + '.mp3', cue=c[12], first_beat=FIRST_BEAT[1], until=c[42] + 0.9, fade_in=0.6, fade_out=2.4, credit=cr(TR[1])),
        dict(file=MB + TR[2] + '.mp3', cue=c[42], first_beat=FIRST_BEAT[2], until=c[56] + 0.3, fade_in=1.0, fade_out=1.2, credit=cr(TR[2])),
        dict(file=MB + TR[3] + '.mp3', cue=c[56], src=FIRST_BEAT[3], first_beat=FIRST_BEAT[3], until=c[70] + 0.6, fade_in=0.3, fade_out=1.8, credit=cr(TR[3])),
        dict(file=MB + TR[4] + '.mp3', at=c[70] - 0.6, align_end=t_end, until=t_end, fade_in=2.0, fade_out=1.2, credit=cr(TR[4])),
    ], energy=energy, hits=hits)
    for sh in shots:                               # 署名卡上的曲名跟着 MUSIC 走
        for cp in sh['comps']:
            if isinstance(cp, Headline) and cp.s == 'MUSIC_CREDITS': cp.s = ' · '.join(TR)
    not_numbers = [('L01', '一双'), ('L09', '一双'), ('L10', '一块'), ('L29', '一个'), ('L50', '一块'), ('L53', '一条路'), ('L56', '另一个'),
                   ('L61', '一些'), ('L71', '一门'), ('L71', '一把'), ('L72', '三个条件'), ('L78', '一部分'), ('L80', '一些'), ('L81', '一种'),
                   ('L84', '一块块'), ('L96', '一块'), ('L96', '每一块'), ('L42', '一部分'), ('L49', '一部分'), ('L89', '四盏'),
                   ('L42', '一截'), ('L41', '一截'), ('L43', '三块'), ('L45', '三块'), ('L84', '一块')]
    return dict(hold=1.8, not_numbers=not_numbers, name='一双运动鞋，安踏和耐克谁更会赚钱？', chapters=chapters, shots=shots, end=t_end,
                overlays=overlays, music=music)


# 选曲：维基共享资源上的 Kevin MacLeod 曲目（文件页 CC BY 3.0）。用 Gemini 逐首试听描述（风格、乐器、有无人声、是否卡通），
# 再用 librosa 量了速度、亮度和打击乐比例核对；排除了偏卡通的 Rollin at 5、调侃味重的 Dispersion Relation。
#   00 Cipher（放克吉他律动，都市运动感；13.65 秒全乐队进来）→ 01–02 Clean Soul（Rhodes 慢爵士，很暗很软，平静算账）
#   → 03 Hackbeat（稳定律动，品牌段）→ 04 Lightless Dawn（冷的电子脉冲，从 1:48 鼓点进入处起，打折与下滑的压力）
#   → 05 Immersed（钢琴 + 弦乐，沉思，钢琴余音自然收住，对齐署名卡末尾）
# FIRST_BEAT：第一拍在曲中的秒数（librosa 起音检测）；04 段同时作 src，从曲中这一拍开始放。
MUSIC = ['Cipher', 'Clean Soul', 'Hackbeat', 'Lightless Dawn', 'Immersed']
FIRST_BEAT = [0.84, 0.35, 0.07, 108.35, 0.0]
