"""第一章 · 看懂一部手机（能力圈 → 段永平 → 首次买入 → 身边的小事 → 大行动 → 2018 → 换上 iPhone）
竖版：影像在上方画窗，动画与文字在下方；横版：影像在左栏，动画与文字在右栏（at() 逐块摆位）"""
from common import *  # noqa
import media as M

HH = [('2018', 50.9), ('2019', 48.5), ('2020', 53.1), ('2021', 65.9), ('2022', 73.4), ('2023', 79.5), ('2024.6', 81.0)]   # H&H 13F：苹果占申报总市值


def shot_ch1(cv, t):
    # ---- c1a：能力圈（办公室画面 + 圈内 / 圈外）
    t0, t1 = win('c1a')
    a = env(t, t0, t1, 0.6, 0.4)
    if a > 0:
        p = t - t0
        with winbox(cv):
            M.full(cv, 'x_bwb_desk', t, t0, t1, focus=(0.55, 0.45), a=a, src_t0=1.0, speed=1.0, cap='巴菲特在奥马哈的办公室')
        with lowbox(cv, 880, 1420):
            tw = WT('c1a', '他叫作')
            headline(cv, '能力圈', 935, a, 90, k=eo((t - tw + 0.1) / 0.5))
            cv.text('CIRCLE OF COMPETENCE', CX, 1000, 24, 'corm', col=GOLD, a=a * eo((t - tw) / 0.6), track=0.3, shadow=0.8)
            R = 170 * eo((p - 0.8) / 1.2)
            if R > 1:
                cv.circle((CX - 80, 1225), R, GOLD, a * 0.9, 3)
                for k, (s_, dx, dy) in enumerate([('保险', -70, -60), ('铁路', 40, 10), ('消费品', -60, 85)]):
                    kk = eo((p - 1.6 - k * 0.25) / 0.5)
                    cv.text(s_, CX - 80 + dx, 1225 + dy, 34, 'sans_med', col=CREAM, a=a * kk, shadow=0.8)
                kk = eo((t - WT('c1a', '看得懂的范围') + 0.1) / 0.6)
                cv.text('圈外：看不懂的生意', CX + 250, 1190, 30, 'sans_med', col=GREY, a=a * kk * 0.9, shadow=0.8)
                cv.text('不碰', CX + 250, 1250, 40, 'serif_black', col=(1.0, 0.5, 0.45), a=a * kk, shadow=0.8)
    # ---- c1b：少有的例外：IBM（2011 → 2018）
    t0, t1 = win('c1b')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'ibm_chq', t, t0, t1, a=a, cap='IBM 总部 · 纽约州阿蒙克')
        with lowbox(cv, 950, 1360):
            k0 = eo((t - WT('c1b', '远离科技股') + 0.1) / 0.5)
            cv.text('长期远离科技股', CX, 1000, 44, 'serif_semi', col=CREAM, a=a * k0 * (1 - eo((t - WT('c1b', '2011') + 0.3) / 0.4)), shadow=0.8)
            x0, x1, y = 170, 910, 1230
            tb = WT('c1b', '2011')
            L = (x1 - x0) * eio((t - tb) / 1.0)
            cv.line((x0, y), (x0 + L, y), GOLD_D, a, 3)
            kb = eo((t - tb) / 0.4)
            cv.glow_dot((x0, y), 10, GOLD, a * kb)
            cv.text('2011', x0, y - 55, 44, 'oswald', col=GOLD, a=a * kb)
            cv.text('买入 IBM · 一百多亿美元', x0 - 20, y + 55, 28, 'sans_light', col=CREAM, a=a * eo((t - WT('c1b', '一百多亿') + 0.1) / 0.4), anchor='l')
            k = eo((t - WT('c1b', '2018') + 0.1) / 0.4)
            cv.glow_dot((x1, y), 10, RED, a * k)
            cv.text('2018', x1, y - 55, 44, 'oswald', col=RED, a=a * k)
            cv.text('全部卖光', x1 + 20, y + 55, 28, 'sans_light', col=CREAM, a=a * k, anchor='r')
            k2 = eo((t - WT('c1b', '判断有误') + 0.1) / 0.5)
            cv.text('他承认：判断有误', CX, 1340, 36, 'serif_semi', col=GOLD_L, a=a * k2, shadow=0.8)
        source(cv, '资料：伯克希尔 2011 年致股东信；彭博社（2018-05-04）', a)
    # ---- c1c：他自己用的，一直是翻盖机
    t0, t1 = win('c1c')
    a = env(t, t0, t1, 0.4, 0.5)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'flip_moto', t, t0, t1, a=a, focus=(0.5, 0.5), cap='老式翻盖手机（示意）')
        with lowbox(cv, 980, 1260):
            cv.text('巴菲特的手机', CX, 1050, 60, 'serif_black', col=CREAM, a=a * eo((t - t0 - 0.4) / 0.6), shadow=0.6)
            cv.text('一部老式翻盖机，用了很多年', CX, 1150, 34, 'sans_light', col=GREY, a=a * eo((t - t0 - 0.8) / 0.6))
    # ---- c1d：而另一个人……（画窗亮出段永平本人；下方时间轴：2011 → 2016，早了 5 年）
    t0, t1 = win('c1d', pre=0.2)
    a = env(t, t0, t1, 0.4, 0.5)
    if a > 0:
        p = t - t0
        tp = WT('c1d', '另一个人')
        with winbox(cv):
            M.full(cv, 'duan_portrait', t, tp - 0.35, t1 + 0.3, a=a, fi=0.5, fo=0.5)
        with lowbox(cv, 930, 1360):
            x0, x1, y = 190, 890, 1080
            L = (x1 - x0) * eio(p / 1.2)
            cv.line((x0, y), (x0 + L, y), GREY, a * 0.8, 3)
            for yr in range(2011, 2017):
                xx = x0 + (yr - 2011) / 5 * (x1 - x0)
                if xx <= x0 + L + 1: cv.text(str(yr), xx, y + 44, 24, 'oswald', col=DIM, a=a)
            kd = eo((p - 0.4) / 0.5)
            cv.glow_dot((x0, y), 16, GOLD, a * kd)
            cv.text('段永平开始买入', x0 + 20, y - 60, 32, 'sans_med', col=GOLD_L, a=a * kd)
            kb = eo((p - 1.1) / 0.5)
            cv.glow_dot((x1, y), 16, CREAM, a * kb)
            cv.text('伯克希尔首次买入', x1 - 30, y - 60, 32, 'sans_med', col=CREAM, a=a * kb)
            ke = eo((p - 1.6) / 0.5)
            if ke > 0:
                cv.line((x0, y + 90), (x1, y + 90), GOLD_D, a * ke, 2)
                cv.text('早了 5 年', CX, y + 150, 48, 'serif_black', gold=True, a=a * ke, glow=0.2)
            cv.text('段永平', CX, 975, 60, 'serif_black', gold=True, a=a * eo((t - tp - 0.2) / 0.6), glow=0.2, shadow=0.8)
    # ---- c1e：2006 年慈善午餐拍卖：62 万美元，只比第二名多 100 美元；账户名“快即是慢”
    t0, t1 = win('c1e')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'glide', t, t0, t1, a=a, cap='格莱德基金会（拍卖所得捐给它）')
        with lowbox(cv, 900, 1400):
            cv.text('2006 · 与巴菲特共进午餐 · 慈善拍卖', CX, 950, 34, 'sans_med', col=CREAM, a=a)
            k = eo((t - WT('c1e', '62万美元') + 0.1) / 0.5)
            cv.text('$620,100', CX, 1080, 120, 'sans_bold', gold=True, a=a * k, glow=0.3)
            k2 = eo((t - WT('c1e', '只比') + 0.1) / 0.5)
            cv.text('第二名 $620,000', CX - 70, 1195, 34, 'sans_light', col=GREY, a=a * k2)
            cv.text('+$100', CX + 200, 1195, 34, 'sans_bold', col=GOLD, a=a * k2)
            k3 = eo((t - WT('c1e', '账户名') + 0.1) / 0.5); k4 = eo((t - WT('c1e', '快即是慢') + 0.1) / 0.5)
            if k3 > 0:
                chip(cv, '竞拍账户：fastisslow', CX - 170, 1320, 28, a * k3, col=GOLD)
                cv.text('快即是慢', CX + 230, 1320, 56, 'serif_black', gold=True, a=a * k4, glow=0.2)
        source(cv, '资料：美联社（2006-06-23）', a)
    # ---- c1f：段永平，步步高的创始人；想当面道一声谢
    t0, t1 = win('c1f')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        k = eo((t - WT('c1f', '段永平') + 0.1) / 0.6)
        with winbox(cv):
            M.frame(cv, 'duan_portrait', t, t0, t1, z0=1.2, z1=1.28, focus=(0.6, 0.42), a=a)
        with at(cv, (40, 890, 1040, 1080), (990, 150, 1840, 330)):
            cv.text('段永平', CX, 935, 84, 'serif_black', gold=True, a=a * k, glow=0.25, shadow=0.8)
            cv.text('步步高创始人', CX, 1030, 38, 'sans_med', col=CREAM, a=a * eo((t - WT('c1f', '步步高') + 0.1) / 0.5), shadow=0.8)
        quote_card(cv, 'qduan2006a', t, WT('c1f', '学到') - 0.3, t1, cy=1255, a=a, en_size=32, cn_size=38, hz=(1415, 600, 840))
    # ---- c1g：他还准备了一个问题（2007 年午餐当天的合影）
    t0, t1 = win('c1g')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            print_photo(cv, 'duan_buffett_2007', t, t0, t1, CX, 545, 470, a=a, tilt=-2.0, cap='2007 年纽约午餐当天，巴菲特与段永平')
        with lowbox(cv, 900, 1300):
            cv.text('他准备的问题', CX, 950, 34, 'sans_light', col=GREY, a=a, shadow=0.8)
            k = eo((t - WT('c1g', '钱太多') + 0.1) / 0.6)
            cv.text('钱太多，', CX, 1045, 68, 'serif_black', col=CREAM, a=a * k, shadow=0.8)
            cv.text('又找不到好的投资对象，', CX, 1140, 52, 'serif_semi', col=CREAM, a=a * eo((t - WT('c1g', '又找不到') + 0.1) / 0.6), shadow=0.8)
            cv.text('该怎么办？', CX, 1245, 68, 'serif_black', gold=True, a=a * eo((t - WT('c1g', '该怎么办') + 0.25) / 0.5), glow=0.25, shadow=0.8)
        source(cv, '资料：美联社（2006-06-23）', a)
    # ---- c1h：2011 年初，段永平开始买入苹果：想通了两点
    t0, t1 = win('c1h')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with at(cv, (40, 290, 1040, 400), (80, 150, 930, 260)):
            k = eo((t - WT('c1h', '2011') + 0.1) / 0.5)
            cv.text('2011 年初 · 段永平开始买入苹果', CX, 340, 44, 'serif_black', gold=True, a=a * k, shadow=0.8)
        quote_card(cv, 'qduan2024', t, t0 + 0.3, t1, cy=600, cn_size=40, a=a, hz=(505, 540, 820))
        with at(cv, (60, 860, 1020, 1240), RB):
            kh = eo((t - WT('c1h', '想通了') + 0.1) / 0.5)
            cv.text('他想通的两点', CX, 900, 32, 'sans_light', col=GREY, a=a * kh)
            for j, (w_, s_) in enumerate([('用户体验', '用户体验，做到了极致'), ('生意模式', '生意模式，形成了护城河')]):
                kk = eo((t - WT('c1h', w_) + 0.1) / 0.5)
                y = 1010 + j * 120
                cv.text(f'0{j + 1}', 170, y, 44, 'oswald', col=GOLD, a=a * kk)
                cv.text(s_, 235, y, 50, 'serif_semi', col=CREAM if j == 0 else GOLD_L, a=a * kk, anchor='l', shadow=0.6)
        source(cv, '资料：段永平网络问答（2011、2024），收录于《大道：段永平投资问答录》', a)
    # ---- c1i：苹果成了他组合里分量最重的股票（H&H 13F 占比）
    t0, t1 = win('c1i')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (60, 360, 1020, 1310), (380, 135, 1540, 885)):
            cv.text('苹果在 H&H 持仓中的占比', CX, 400, 40, 'sans_med', col=CREAM, a=a)
            cv.text('外界普遍认为，这只基金由段永平管理', CX, 460, 26, 'sans_light', col=GREY, a=a)
            bars(cv, [(y, v, GOLD * 0.75, t0 + 0.3 + k * 0.18) for k, (y, v) in enumerate(HH)], t, t0, a,
                 base=1240, hmax=600, fmt=lambda v: f'{v:.0f}%', dur=0.8, label_size=24, num_size=38)
        source(cv, '资料：H&H International 13F 持仓报告（2018–2024）', a)
    # ---- c1j：2016 年一季度，伯克希尔第一次买入；出手的是两位投资经理之一
    t0, t1 = win('c1j')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        tm = WT('c1j', '出手的')
        with winbox(cv):
            vseq(cv, t, [('kiewit', t0, dict(cap='伯克希尔总部所在的基威特大厦 · 奥马哈', z0=1.0, z1=1.08)),
                         ('x_bwb_office', tm - 0.2, dict(src_t0=2.0, speed=0.95, cap='伯克希尔总部')),
                         ('x_bwb_desk', WT('c1j', '证实') - 0.2, dict(src_t0=4.0, speed=1.0))], t0, t1, a=a)
        with lowbox(cv, 890, 1260):
            k = eo((t - WT('c1j', '2016年') + 0.1) / 0.5)
            cv.text('2016 年一季度', CX, 940, 64, 'sans_bold', col=GOLD, a=a * k, shadow=0.8, glow=0.15)
            cv.text('伯克希尔首次买入苹果 · 约 $10亿', CX, 1025, 40, 'sans_med', col=CREAM, a=a * eo((t - WT('c1j', '投入') + 0.1) / 0.5), shadow=0.8)
            k2 = eo((t - WT('c1j', '托德') + 0.1) / 0.6)
            if k2 > 0:
                for j, nm in enumerate(['托德·库姆斯', '特德·韦施勒']):
                    cv.text(nm, CX + (j * 2 - 1) * 240, 1135, 46, 'serif_semi', col=CREAM, a=a * k2, shadow=0.8)
                cv.text('或', CX, 1135, 36, 'sans_light', col=GREY, a=a * k2, shadow=0.8)
                cv.text('Todd Combs  ·  Ted Weschler', CX, 1200, 26, 'corm', col=GOLD, a=a * k2, track=0.1, shadow=0.8)
        source(cv, '资料：伯克希尔 13F（2016 年一季度）；CNBC 采访（2017）', a)
    # ---- c1o：当时的苹果被市场看淡：2016 财年销量首降、营收 15 年来首次下降
    t0, t1 = win('c1o')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with at(cv, (100, 360, 980, 1300), (380, 135, 1540, 885)):
            cv.text('苹果 2016 财年', CX, 410, 44, 'sans_med', col=CREAM, a=a, shadow=0.8)
            bars(cv, [('2015 财年 iPhone 销量', 231.2, GOLD * 0.6, WT('c1o', 'iPhone') - 0.2), ('2016 财年', 211.9, RED, WT('c1o', '第一次') - 0.2)],
                 t, t0, a, x0=120, x1=520, base=1150, hmax=480, fmt=lambda v: f'{v / 100:.2f}亿部', label_size=22, num_size=34)
            bars(cv, [('2015 财年营收', 233.7, GOLD * 0.6, WT('c1o', '全年营收') - 0.2), ('2016 财年', 215.6, RED, WT('c1o', '首次下降') - 0.2)],
                 t, t0, a, x0=560, x1=960, base=1150, hmax=480, fmt=lambda v: f'${v * 10:,.0f}亿', label_size=22, num_size=34)
            k = eo((t - WT('c1o', '15年来') + 0.1) / 0.5)
            cv.text('营收 15 年来首次下降', CX, 1265, 30, 'sans_med', col=(1.0, 0.5, 0.45), a=a * k)
        source(cv, '资料：苹果 2016 财年年报', a)
    # ---- c1k：那年年底巴菲特亲自出手；市盈率约 14 倍
    t0, t1 = win('c1k')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        p = t - t0
        x0, x1, y0, y1 = HV((130, 990, 560, 1130), (150, 1150, 240, 800))
        yf, yt = 2015.0, 2018.95
        aapl_chart(cv, t, x0, x1, y0, y1, y_from=yf, y_to=yt, reveal=eio(p / 2.0), a=a, lo=20, hi=64, ticks=(20, 30, 40, 50, 60), col=CREAM, step_yr=1)
        cv.text('AAPL 2015–2018', x0, y0 - 90, 30, 'oswald', col=GREY, a=a, anchor='l')
        xq = ax_x(2016.83, x0, x1, yf, yt)
        k = eo((t - WT('c1k', '大举买入') + 0.1) / 0.5)
        cv.rect(xq - 3, y0, xq + 3, y1, GOLD, a * k * 0.6)
        cv.text('巴菲特开始大举买入', xq - 16, y0 - 34, 28, 'sans_med', col=GOLD, a=a * k, anchor='r')
        k2 = eo((t - WT('c1k', '14倍') + 0.1) / 0.5)
        if k2 > 0:
            px, py = HV((CX, 1270), (1540, 470))
            cv.text('市盈率 ≈ 14 倍', px, py, 80, 'serif_black', gold=True, a=a * k2, glow=0.25)
            cv.text('股价 ÷ 每股一年的利润', px, py + 85, 30, 'sans_light', col=GREY, a=a * k2)
        source(cv, '资料：伯克希尔 2020 年致股东信；苹果年报（市盈率为本片推算）', a)
    # ---- c1l：冰雪皇后的孩子们
    t0, t1 = win('c1l')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        tsun = WT('c1l', '周日')
        with winbox(cv):
            vseq(cv, t, [('v_dq_sign', t0, dict(src_t0=2.0, cap='冰雪皇后招牌')),
                         ('dairy_queen', tsun + 2.5, dict(z0=1.06, z1=1.16, cap='冰雪皇后门店（伯克希尔旗下）'))], t0, t1, a=a)
        with lowbox(cv, 900, 1100):
            k = env(t, t0 + 0.3, tsun + 0.5, 0.5, 0.4)
            cv.text('不只是财报', CX, 960, 56, 'serif_black', col=CREAM, a=a * k, shadow=0.8)
            cv.text('还有身边的小事', CX, 1050, 56, 'serif_black', gold=True, a=a * k * eo((t - WT('c1l', '还有') + 0.1) / 0.5), glow=0.2, shadow=0.8)
        quote_card(cv, 'q2017dq', t, tsun + 0.2, t1, cy=1170, en_size=28, cn_size=34, a=a, hz=(1415, 510, 840))
    # ---- c1m：内布拉斯加家具城：卖苹果不赚钱，缺货顾客就走
    t0, t1 = win('c1m')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        tq = WT('c1m', '可只要')
        with winbox(cv):
            M.full(cv, 'nfm_kc', t, t0, t1, a=a, cap='内布拉斯加家具城（伯克希尔旗下）')
        with lowbox(cv, 900, 1100):
            k = env(t, WT('c1m', '店里卖') - 0.1, tq + 0.5, 0.5, 0.4)
            cv.text('卖苹果产品', CX, 960, 48, 'serif_semi', col=CREAM, a=a * k, shadow=0.8)
            cv.text('定价低到自己不赚钱', CX, 1050, 56, 'serif_black', gold=True, a=a * k, glow=0.2, shadow=0.8)
        quote_card(cv, 'q2024nfm', t, tq - 0.1, t1, cy=1150, en_size=30, cn_size=36, a=a, hz=(1415, 510, 840))
    # ---- c1n：统觉团 → 大行动
    t0, t1 = win('c1n')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        tps = WT('c1n', '心理学家'); tba = WT('c1n', '大行动')
        with winbox(cv):
            M.full(cv, 'x_bwbi_b', t, t0, t1, z0=1.0, z1=1.06, a=a)
        with lowbox(cv, 900, 1180):
            k = env(t, t0 + 0.3, tps + 0.5, 0.5, 0.4)
            cv.text('零散的观察，日积月累', CX, 980, 50, 'serif_semi', col=CREAM, a=a * k, shadow=0.8)
            cv.text('在某一刻凝结成行动', CX, 1080, 56, 'serif_black', gold=True, a=a * k * eo((t - WT('c1n', '会在某一刻') + 0.1) / 0.5), glow=0.2, shadow=0.8)
        quote_card(cv, 'q2024am', t, tps - 0.2, tba - 0.15, cy=1180, en_size=30, cn_size=36, a=a, hz=(1415, 510, 840))
        with lowbox(cv, 1040, 1380):
            k = env(t, tba - 0.05, t1, 0.35, 0.4)
            if k > 0:
                cv.text('统觉团', CX, 1090, 40, 'serif_semi', col=GREY, a=a * k, shadow=0.8)
                cv.text('大行动', CX, 1220, 140, 'serif_black', gold=True, a=a * k, glow=0.4, scale=1.12 - 0.12 * eo((t - tba) / 0.4), shadow=0.8)
                cv.text('BIG ACTION', CX, 1335, 30, 'corm', col=GOLD, a=a * k, track=0.4, shadow=0.8)
        source(cv, '资料：伯克希尔 2024 年股东大会', a)
    # ---- c1p：2018 年 7 月初：略多于 10 亿股、成本约 360 亿、第一大持仓
    t0, t1 = win('c1p')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        p = t - t0
        n18 = sum(1 for y, _ in HOLD if y < 2018.5)
        x0, x1, y0, y1 = HV((170, 980, 560, 1130), (170, 1150, 240, 790))
        holdings_chart(cv, t, x0, x1, y0, y1, reveal=eio(p / 2.5) * n18 / len(HOLD), a=a, y_to=2018.6)
        cv.text('伯克希尔持有的苹果（季度末）', HV(CX, 660), HV(440, 175), 34, 'sans_med', col=CREAM, a=a)
        with at(cv, (60, 1200, 1020, 1430), (1210, 300, 1840, 700)):
            k = eo((t - WT('c1p', '10亿股') + 0.1) / 0.5)
            cv.text('> 10 亿股', CX, 1250, 80, 'sans_bold', gold=True, a=a * k, glow=0.25)
            k2 = eo((t - WT('c1p', '360亿') + 0.1) / 0.5)
            cv.text('成本 ≈ $360亿', CX - 200, 1340, 40, 'sans_med', col=CREAM, a=a * k2)
            k3 = eo((t - WT('c1p', '第一大持仓') + 0.1) / 0.5)
            chip(cv, '第一大持仓', CX + 220, 1340, 34, a * k3, col=GOLD)
        source(cv, '资料：伯克希尔 2020 年致股东信；伯克希尔 13F', a)
    # ---- c1q：2018 年，段永平专程见巴菲特：比可口可乐还要好 —— “I got it”
    t0, t1 = win('c1q')
    a = env(t, t0, t1, 0.6, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'v_omaha_drone', t, t0, t1, a=a, src_t0=40.0, cap='奥马哈航拍')
        with at(cv, (40, 900, 1040, 1010), (990, 150, 1840, 260)):
            cv.text('2018 · 奥马哈', CX, 955, 64, 'sans_bold', col=GOLD, a=a * env(t, t0 + 0.4, S('c1r') - 0.3, 0.6, 0.35), shadow=0.8)   # 交接前先收，不被让位后又闪回
        quote_card(cv, 'qduan2018', t, WT('c1q', '我觉得') - 0.4, t1, cy=1150, cn_size=40, a=a, hz=(1415, 450, 840))
        with at(cv, (40, 1330, 1040, 1430), (990, 700, 1840, 840)):
            k = eo((t - WT('c1q', '巴菲特回了') + 0.05) / 0.4)
            cv.text('巴菲特：“I got it.” 我明白', CX, 1335, 54, 'serif_semi', col=GOLD_L, a=a * k * env(t, t0, S('c1r') - 0.3, 0.1, 0.35), glow=0.2, shadow=0.8)
        source(cv, '资料：段永平浙江大学讲座（2025-01-05）', a)
    # ---- c1r：那时巴菲特已经买了两年；“他买苹果，跟我没关系”
    t0, t1 = win('c1r')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        with at(cv, (100, 640, 980, 1240), (380, 180, 1540, 860)):
            cv.text('2016', 260, 760, 90, 'oswald', col=GOLD, a=a)
            cv.text('巴菲特开始买入', 260, 860, 32, 'sans_light', col=CREAM, a=a)
            L = 380 * eio(p / 1.0)
            cv.line((360, 760), (360 + L * 0.84, 760), GOLD_D, a, 3)     # 停在“2018”左侧，线不碰字
            cv.text('2018', 820, 760, 90, 'oswald', col=CREAM, a=a * eo((p - 0.8) / 0.4))
            cv.text('段永平登门', 820, 860, 32, 'sans_light', col=CREAM, a=a * eo((p - 0.8) / 0.4))
            k = eo((t - WT('c1r', '段永平后来说') + 0.1) / 0.5)
            cv.text('“他买苹果，跟我没关系。”', CX, 1080, 58, 'serif_semi', col=GOLD_L, a=a * k, shadow=0.6)
            cv.text('—— 段永平', CX + 260, 1170, 30, 'sans_light', col=GREY, a=a * k)
        source(cv, '资料：段永平浙江大学讲座（2025-01-05）', a)
    # ---- c1s：2020 年，换上 iPhone
    t0 = S('c1s') - 0.3; t1 = CH['ch2'][0] + 0.2
    a = env(t, t0, t1, 0.5, 0.5)
    if a > 0:
        with winbox(cv):
            vseq(cv, t, [('x_iphone_hand', t0, dict(cap='iPhone')), ('iphone11', t0 + 3.0, dict(z0=1.04, z1=1.12))], t0, t1, a=a)
        with at(cv, (40, 900, 1040, 1010), (990, 150, 1840, 260)):
            cv.text('2020', CX, 955, 80, 'oswald', col=GOLD, a=a * eo((t - t0) / 0.6), shadow=0.8)
        quote_card(cv, 'q2020flip', t, WT('c1s', '他说') - 0.3, t1, cy=1190, en_size=38, cn_size=42, a=a, hz=(1415, 520, 840))
        source(cv, '资料：CNBC 采访（2020-02-24）', a)
