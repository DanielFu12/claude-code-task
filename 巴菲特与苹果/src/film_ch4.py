"""第四章 · 他为什么卖（价格 → 税 → 现金 → 集中度 → 仍是最大投资 → 卖错了吗：账面差额、事后才知道的两件事）"""
from common import *  # noqa
import media as M

PE = [(2016.83, 13.6), (2024.37, 30.4)]      # 季度日均价 ÷ 上一财年摊薄每股收益（本片推算）


def shot_ch4(cv, t):
    # ---- c4a：为什么卖？2024 年股东大会给出线索
    t0, t1 = win('c4a')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_bwb_meeting', t, t0, t1, a=a, src_t0=18.0, speed=1.0, cap='伯克希尔股东大会（资料画面）')
        with lowbox(cv, 950, 1300):
            headline(cv, '为什么卖？', 1060, a, 100, k=eo((t - t0 - 0.2) / 0.5))
            cv.text('2024 年股东大会上，他给出了线索', CX, 1200, 36, 'sans_med', col=CREAM, a=a * eo((t - WT('c4a', '2024年') + 0.1) / 0.5), shadow=0.8)
    # ---- c4b：第一，价格：约 14 倍 → 接近 30 倍
    t0, t1 = win('c4b')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        cv.text('第一 · 价格', *HV((140, 400), (150, 170)), 56, 'serif_black', gold=True, a=a, anchor='l')
        x0, x1, y0, y1 = HV((170, 960, 560, 1150), (190, 1150, 260, 800))
        pts = [(ax_x(y, x0, x1), y1 - v / 40 * (y1 - y0)) for y, v in PE]
        for yy in (10, 20, 30, 40):
            Y = y1 - yy / 40 * (y1 - y0)
            cv.line((x0, Y), (x1, Y), (0.2, 0.2, 0.22), a * 0.5, 1)
            cv.text(f'{yy}倍', x0 - 12, Y, 20, 'sans_light', col=DIM, a=a, anchor='r')
        for yr in range(2016, 2027, 2): cv.text(str(yr), ax_x(yr + 0.5, x0, x1), y1 + 30, 20, 'oswald', col=DIM, a=a)
        k1 = eo((t - WT('c4b', '14倍') + 0.1) / 0.4)
        cv.glow_dot(pts[0], 14, GOLD, a * k1)
        cv.text('大举买入时 ≈ 14 倍', pts[0][0] + 10, pts[0][1] + 100, 32, 'sans_bold', col=GOLD_L, a=a * k1, anchor='l')   # 落在 10 倍网格线下方，不压线
        k2 = eio((t - WT('c4b', '30倍') + 0.9) / 1.0)
        if k2 > 0:
            q = (lerp(pts[0][0], pts[1][0], k2), lerp(pts[0][1], pts[1][1], k2))
            cv.line(pts[0], q, RED, a, 4)
            if k2 >= 1:
                cv.glow_dot(pts[1], 14, RED, a)
                cv.text('大举卖出时 ≈ 30 倍', pts[1][0] - 30, pts[1][1] - 55, 32, 'sans_bold', col=(1.0, 0.5, 0.45), a=a, anchor='r')
        with at(cv, (40, 1250, 1040, 1340), (1160, 400, 1860, 640)):
            k3 = eo((t - WT('c4b', '同样一块钱') + 0.1) / 0.5)
            cv.text('同样一块钱的利润', CX, 1270, 40, 'serif_semi', col=CREAM, a=a * k3)
            cv.text('市场的出价高了一倍多', CX, 1330, 44, 'serif_black', gold=True, a=a * k3)
        source(cv, '资料：苹果股价与年报（市盈率为本片推算）', a)
    # ---- c4c：第二，税：21% / 35% / 52%
    t0, t1 = win('c4c')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 340, 980, 1300), (380, 135, 1540, 885)):
            cv.text('第二 · 税', 140, 400, 56, 'serif_black', gold=True, a=a, anchor='l', shadow=0.8)
            cv.text('美国联邦企业所得税率', CX, 490, 32, 'sans_light', col=CREAM, a=a, shadow=0.8)
            bars(cv, [('过去最高', 52, GREY * 0.7, WT('c4c', '过去') - 0.1), ('不久前', 35, GREY * 0.85, WT('c4c', '35%') - 0.2),
                      ('现在', 21, GOLD, WT('c4c', '21%') - 0.2)], t, t0, a, x0=160, x1=920, base=1230, hmax=560,
                 fmt=lambda v: f'{v:.0f}%', label_size=30)
        source(cv, '资料：伯克希尔 2024 年股东大会', a)
    # ---- c4d：未来税率可能上调 → 不如趁现在先卖一部分
    t0, t1 = win('c4d')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 600, 980, 1260), (380, 180, 1540, 860)):
            cv.text('21%', 300, 760, 120, 'sans_bold', col=GOLD, a=a)
            tu = WT('c4d', '上调')
            k = eio((t - tu + 0.5) / 0.8)
            cv.line((440, 760), (440 + 240 * k, 760 - 120 * k), RED, a, 5)
            cv.text('?%', 800, 620, 120, 'sans_bold', col=RED, a=a * eo((t - tu + 0.1) / 0.5))
            cv.text('他判断：税率上调的可能性不小', CX, 930, 34, 'sans_light', col=GREY, a=a * eo((t - t0 - 0.3) / 0.5))
            k2 = eo((t - WT('c4d', '言下之意') + 0.1) / 0.5)
            cv.text('与其将来按更高的税率缴，', CX, 1080, 46, 'serif_semi', col=CREAM, a=a * k2)
            cv.text('不如趁现在先卖一部分', CX, 1170, 52, 'serif_black', gold=True, a=a * eo((t - WT('c4d', '不如') + 0.1) / 0.5), glow=0.2)
    # ---- c4e：第三，现金；当年段永平带去饭桌的问题，轮到巴菲特自己回答
    t0, t1 = win('c4e')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        tn = WT('c4e', '当年')
        cv.text('第三 · 现金', *HV((140, 400), (150, 170)), 56, 'serif_black', gold=True, a=a * env(t, t0, tn + 0.1, 0.4, 0.4), anchor='l', shadow=0.8)
        quote_card(cv, 'q2024b', t, t0 + 0.2, tn + 0.1, cy=820, en_size=34, cn_size=40, a=a, hz=(W / 2, 520, 1300))
        k = env(t, tn - 0.05, t1, 0.5, 0.3)
        if k > 0:
            with winbox(cv):
                print_photo(cv, 'duan_buffett_2007', t, tn - 0.05, t1, CX, 545, 440, a=a, tilt=2.0, cap='回顾 · 2007 年午餐')
            with lowbox(cv, 900, 1300):
                cv.text('当年段永平带去饭桌的问题', CX, 960, 34, 'sans_light', col=GREY, a=a * k, shadow=0.8)
                cv.text('钱太多，好机会太少', CX, 1070, 72, 'serif_black', gold=True, a=a * k * eo((t - WT('c4e', '钱太多') + 0.1) / 0.5), glow=0.25, shadow=0.8)
                cv.text('这时，轮到巴菲特自己来回答', CX, 1200, 42, 'sans_med', col=CREAM, a=a * k * eo((t - WT('c4e', '轮到') + 0.1) / 0.5), shadow=0.8)
        source(cv, '资料：伯克希尔 2024 年股东大会', a * env(t, t0, tn + 0.1, 0.4, 0.4))
    # ---- c4f：没有明说的集中度
    t0, t1 = win('c4f')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 340, 980, 1330), (380, 135, 1540, 885)):
            cv.text('还有一点 · 集中度', 140, 400, 56, 'serif_black', col=CREAM, a=a, anchor='l')
            k = eio((t - WT('c4f', '一只股票') + 0.3) / 1.2)
            cv.arc((CX, 790), 250, -math.pi / 2, 3 * math.pi / 2, (0.2, 0.2, 0.22), a, 40)
            if k > 0.002: cv.arc((CX, 790), 250, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.49 * k, RED, a, 40)
            cv.text('近一半', CX, 790, 80, 'serif_black', col=CREAM, a=a * k)
            cv.text('一只股票，占了股票投资的', CX, 1110, 34, 'sans_light', col=GREY, a=a * k)
            k2 = eo((t - WT('c4f', '再好的生意') + 0.1) / 0.5)
            cv.text('再好的生意，这样的集中度也是风险', CX, 1220, 42, 'serif_semi', col=GOLD_L, a=a * k2)
    # ---- c4g：“苹果仍会是我们最大的投资”——后来也确实如此
    t0, t1 = win('c4g')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_park_ring4', t, t0, t1, a=a, speed=1.0, cap='Apple Park 航拍')
        quote_card(cv, 'q2024c', t, t0 + 0.1, t1, cy=1060, en_size=36, cn_size=42, a=a, hz=(1415, 420, 840))
        with at(cv, (40, 1250, 1040, 1400), (990, 640, 1840, 800)):
            k = eo((t - WT('c4g', '后来') + 0.7) / 0.5)
            if k > 0:
                cv.rrect(140, 1265, 940, 1385, 16, (0.05, 0.05, 0.06), a * k * 0.9)
                cv.text('此后各期持仓报告：苹果始终是第一大持仓', CX, 1325, 32, 'sans_med', col=GOLD_L, a=a * k)
        source(cv, '资料：伯克希尔 2024 年股东大会；伯克希尔 13F（截至 2026-09-30）', a)
    # ---- c4h–c4i：卖错了吗？卖出均价约 195 vs 2026-12-04 收盘 346；账面差额约 1040 亿（税前）
    t0, t1 = S('c4h') - 0.3, S('c4j') + 0.1
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        tw = WT('c4h', '2023年')
        kq = env(t, t0 - 0.1, tw + 0.3, 0.2, 0.15)
        with at(cv, (40, 700, 1040, 1000), (0, 300, 1920, 700), s=1):
            headline(cv, '卖错了吗？', 850, env(t, t0, t1, 0.2, 0.4) * kq, 120)   # 标题 0.2 秒淡入：图表在“2023年”升起前读完
        ka = a * eo((t - tw - 0.25) / 0.5)          # 图表在标题淡出后再起（先出后入）
        x0, x1, y0, y1 = HV((150, 960, 560, 1130), (170, 1130, 250, 790))
        yf, yt, lo, hi = 2023.5, 2026.95, 120, 420
        aapl_chart(cv, t, x0, x1, y0, y1, y_from=yf, y_to=yt, reveal=eio((t - tw) / 2.0), a=ka, lo=lo, hi=hi,
                   ticks=(150, 200, 300, 400), col=CREAM, step_yr=1)
        if ka > 0.004:
            cv.text('AAPL · 2023 年下半年 → 2026-12-04', x0, y0 - 80, 28, 'sans_med', col=GREY, a=ka, anchor='l')
        k = eo((t - WT('c4h', '195美元') + 0.1) / 0.5)
        yy = ax_y(195.10, y0, y1, lo, hi)
        xa, xb = ax_x(2023.75, x0, x1, yf, yt), ax_x(2025.99, x0, x1, yf, yt)
        cv.line((xa, yy), (xb, yy), GOLD, a * k, 3)
        k2 = eo((t - WT('c4h', '346美元') + 0.1) / 0.5)
        yn = ax_y(CLOSE, y0, y1, lo, hi)
        with at(cv, (40, 1170, 1040, 1390), (1150, 250, 1880, 750), s=1.15):   # 横版：右栏放大，注释不至于太小
            cv.text('卖出约 6.9 亿股 · 估算均价 ≈ $195', CX, 1200, 36, 'sans_bold', col=GOLD, a=a * k)
            cv.text('2026-12-04 收盘 $346', CX, 1252, 36, 'sans_bold', col=CREAM, a=a * k2)
            k3 = eo((t - WT('c4i', '1040亿') + 0.2) / 0.6)
            if k3 > 0:
                cv.text('多值 ≈ $1040亿', CX, 1308, 54, 'serif_black', col=(1.0, 0.5, 0.45), a=a * k3, glow=0.2)
            k4 = eo((t - WT('c4i', '不过') + 0.1) / 0.5)
            cv.text('税前、只看股价的账面差额；未计卖出所得买国债的利息', CX, 1362, 22, 'sans_light', col=GREY, a=a * k4)
        k3 = eo((t - WT('c4i', '1040亿') + 0.2) / 0.6)
        if k3 > 0:
            cv.rect(x1 - 26, yn, x1 - 8, yy, RED, a * k3 * 0.8)
        source(cv, '资料：伯克希尔 13F；苹果股价（卖出均价与差额为本片估算，税前）', a * eo((t - tw) / 0.5))
    # ---- c4j：卖出之后的两年多：每股收益 +46%，估值约 30 → 38.5 倍；当时谁也无法确知
    t0, t1 = win('c4j')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (80, 360, 1000, 1260), (380, 135, 1540, 885)):
            cv.text('卖出之后的两年多', CX, 420, 40, 'sans_med', col=CREAM, a=a)
            k1 = eo((t - WT('c4j', '每股收益') + 0.1) / 0.5)
            cv.text('每股收益', 300, 640, 40, 'sans_light', col=GREY, a=a * k1)
            cv.text('+46%', 300, 770, 110, 'sans_bold', gold=True, a=a * k1, glow=0.25)
            cv.text('$6.13 → $8.98', 300, 885, 28, 'sans_light', col=GREY, a=a * k1)
            k2 = eo((t - WT('c4j', '估值') + 0.1) / 0.5)
            cv.text('市盈率', 780, 640, 40, 'sans_light', col=GREY, a=a * k2)
            cv.text('30 → 38.5', 780, 770, 84, 'sans_bold', gold=True, a=a * k2, glow=0.25)
            cv.text('2024 年二季度 → 2026-12-04', 780, 885, 28, 'sans_light', col=GREY, a=a * k2)
            k3 = eo((t - WT('c4j', '而这两件事') + 0.1) / 0.5)
            cv.text('这两件事，在他卖出的那一刻，谁也无法确知', CX, 1120, 44, 'serif_semi', col=CREAM, a=a * k3)
        source(cv, '资料：苹果 2023、2026 财年年报（市盈率为本片推算）', a)
    # ---- c4k：卖出出于价格、税、现金和仓位，而不是对生意的否定
    t0 = S('c4k') - 0.3; t1 = CH['ch5'][0] + 0.2
    a = env(t, t0, t1, 0.5, 0.5)
    if a > 0:
        with winbox(cv):
            vseq(cv, t, [('x_bwb_walk', t0, dict(src_t0=0.0, speed=1.0)), ('x_park_green', t0 + 3.6, dict(cap='Apple Park'))], t0, t1, a=a)
        with lowbox(cv, 900, 1380):
            cv.text('他的卖出，出于', CX, 950, 36, 'sans_light', col=GREY, a=a * eo((t - t0 - 0.3) / 0.5), shadow=0.8)
            for k, w_ in enumerate(['价格', '税', '现金', '仓位']):
                kk = eo((t - WT('c4k', w_) + 0.1) / 0.4)
                chip(cv, w_, CX - 330 + k * 220, 1060, 40, a * kk, col=GOLD)
            k2 = eo((t - WT('c4k', '而不是') + 0.1) / 0.6)
            cv.text('而不是对这门生意的否定', CX, 1220, 64, 'serif_black', gold=True, a=a * k2, glow=0.25, shadow=0.8)
