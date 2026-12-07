"""第三章 · 十年账本（一半的仓位 → 2020 的小卖 → 真正的减持 → 交棒 → 总账 → 与标普 500 对比）"""
from common import *  # noqa
import media as M


def shot_ch3(cv, t):
    # ---- c3a：好生意，加上好价格，账本会说话
    t0, t1 = win('c3a')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with at(cv, (40, 700, 1040, 1020), (0, 250, 1920, 800), s=1):
            headline(cv, '好生意 + 好价格', 790, a, 84, k=eo((t - t0 - 0.3) / 0.6))
            cv.text('账本会说话', CX, 930, 52, 'serif_semi', col=CREAM, a=a * eo((t - WT('c3a', '账本') + 0.1) / 0.5), shadow=0.8)
    # ---- c3b：2023 年底市值约 1743 亿，几乎占股票投资的一半
    t0, t1 = win('c3b')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (60, 370, 1020, 1240), (380, 135, 1540, 885)):
            k = eio((t - WT('c3b', '1743亿') + 0.2) / (WT('c3b', '一半') - WT('c3b', '1743亿') + 0.4))
            cv.text('2023 年底 · 伯克希尔的股票投资', CX, 420, 36, 'sans_med', col=CREAM, a=a)
            donut(cv, CX, 790, 260, 0.49 * k, a, label=f'{49 * k:.0f}%')
            k2 = eo((t - WT('c3b', '1743亿') + 0.1) / 0.5)
            cv.text('苹果 $1743亿 / 全部 $3538亿', CX, 1170, 44, 'sans_bold', col=GOLD_L, a=a * k2)
        source(cv, '资料：伯克希尔 2023 年报', a)
    # ---- c3c：2020 年小卖 110 亿；“那是个愚蠢的决定”
    t0, t1 = win('c3c')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_bwbi_c', t, t0, t1, a=a)
        with at(cv, (40, 900, 1040, 1010), (990, 150, 1840, 260)):
            k = eo((t - WT('c3c', '110亿') + 0.1) / 0.5)
            cv.text('2020 年 · 卖出一部分 · 落袋约 $110亿', CX, 955, 38, 'sans_med', col=CREAM, a=a * k, shadow=0.8)
        quote_card(cv, 'q2023c', t, WT('c3c', '三年后') - 0.3, t1, cy=1220, en_size=34, cn_size=40, a=a, hz=(1415, 530, 840))
        source(cv, '资料：伯克希尔 2020 年致股东信；伯克希尔 2023 年股东大会', a)
    # ---- c3d–c3f：持股曲线（真正的减持 → 2024 年二季度 → 只剩 2.28 亿股 → 交棒、没再卖）
    t0, t1 = S('c3d') - 0.3, S('c3g') + 0.1
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        rv = lerp(0.72, 1.0, eio((t - S('c3d')) / max(WT('c3f', '只剩') - S('c3d'), 1)))
        q2 = lambda y: 2024.25 <= y < 2024.5
        hl = q2 if t >= WT('c3e', '2024年') - 0.2 else None
        x0, x1, y0, y1 = HV((170, 980, 520, 1080), (170, 1130, 250, 790))
        holdings_chart(cv, t, x0, x1, y0, y1, reveal=rv, a=a, hl=hl)
        cv.text('伯克希尔持有的苹果（季度末）', HV(CX, 650), HV(420, 180), 34, 'sans_med', col=CREAM, a=a)
        with at(cv, (40, 1160, 1040, 1420), (1200, 260, 1860, 720)):
            k = env(t, S('c3d') - 0.2, S('c3e') - 0.1, 0.4, 0.35)
            cv.text('从 2023 年第四季度开始', CX, 1220, 36, 'sans_light', col=CREAM, a=a * k)
            cv.text('真正的减持来了', CX, 1320, 64, 'serif_black', gold=True, a=a * k, glow=0.2)
            k = env(t, S('c3e') - 0.1, S('c3f') - 0.1, 0.4, 0.35)
            cv.text('2024 年第二季度', CX, 1220, 36, 'sans_light', col=CREAM, a=a * k)
            cv.text('一个季度卖出约 3.89 亿股', CX, 1305, 52, 'sans_bold', col=(1.0, 0.5, 0.45), a=a * k * eo((t - WT('c3e', '3.89亿') + 0.1) / 0.4))
            cv.text('接近当时持仓的一半', CX, 1356, 30, 'sans_light', col=GREY, a=a * k * eo((t - WT('c3e', '接近') + 0.1) / 0.4))
            k = env(t, S('c3f') - 0.1, t1, 0.4, 0.4)
            cv.text('2025 年底 · 约 2.28 亿股', CX, 1200, 44, 'sans_bold', col=CREAM, a=a * k)
            k3 = eo((t - WT('c3f', '格雷格') + 0.1) / 0.6)
            cv.text('2026 年起，格雷格·阿贝尔任首席执行官', CX, 1290, 34, 'sans_med', col=GOLD_L, a=a * k * k3)
            k4 = eo((t - WT('c3f', '截至') + 0.1) / 0.5)
            cv.text('截至 2026 年 9 月底：没有再卖', CX, 1350, 34, 'sans_med', col=CREAM, a=a * k * k4)
        source(cv, '资料：伯克希尔 13F 持仓报告（2016–2026 年 9 月底）', a)
    # ---- c3g–c3h：总账：累计买入约 410 亿 → 合计约 2320 亿（5.6 倍，税前）
    t0, t1 = S('c3g') - 0.3, S('c3i') + 0.1
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (80, 360, 1000, 1330), (380, 135, 1540, 885)):
            cv.text('十年总账（估算 · 税前）', CX, 410, 40, 'sans_med', col=CREAM, a=a)
            base = 1250; sc = 650 / 2320
            x_in, x_out = 250, 760
            k = eexp((t - WT('c3g', '十年间') + 0.2) / 1.2)
            cv.rect(x_in - 100, base - 410 * sc * k, x_in + 100, base, GREY * 0.8, a)
            cv.text('$410亿', x_in, base - 410 * sc * k - 40, 44, 'sans_bold', col=CREAM, a=a * k * eo((t - WT('c3g', '410亿') + 0.2) / 0.5))
            cv.text('累计买入', x_in, base + 40, 28, 'sans_light', col=GREY, a=a * k)
            y = base
            for lab, v, col, w_ in [('卖出所得', 1470, GOLD * 0.75, '卖出所得'), ('股息', 60, GOLD_L, '股息'), ('剩下的股票', 790, GOLD, '剩下的股票')]:
                kk = eexp((t - WT('c3h', w_) + 0.2) / 0.7)
                if kk <= 0: continue
                h = v * sc * kk
                cv.rect(x_out - 110, y - h, x_out + 110, y, col, a, glow=0.1)
                cv.text(f'{lab} ${v}亿', x_out - 130, y - max(h, 30) / 2, 30, 'sans_med', col=CREAM, a=a * kk, anchor='r', shadow=0.6)
                y -= h + 4
            cv.text('卖出 + 股息 + 持有', x_out, base + 40, 28, 'sans_light', col=GREY, a=a * eo((t - WT('c3h', '卖出所得') + 0.1) / 0.5))
            k2 = eo((t - WT('c3h', '合计') + 0.1) / 0.5)
            if k2 > 0:
                cv.text('合计 $2320亿', x_out, y - 50, 52, 'sans_bold', gold=True, a=a * k2, glow=0.3)
            k3 = eo((t - WT('c3h', '5.6倍') + 0.1) / 0.5)
            if k3 > 0:
                cv.text('× 5.6', x_in, 760, 120, 'oswald', col=GOLD_L, a=a * k3, glow=0.3)
                cv.text('约为投入的 5.6 倍', x_in, 870, 30, 'sans_light', col=CREAM, a=a * k3)
            k4 = eo((t - WT('c3h', '税前') + 0.1) / 0.5)
            cv.text('以上均为税前数字', x_in, 930, 26, 'sans_light', col=GREY, a=a * k4)
        source(cv, '资料：伯克希尔 13F；苹果股价与股息（总账为本片估算）', a)
    # ---- c3i：年化约 29% vs 同样的钱买标普 500 约 14%
    t0 = S('c3i') - 0.3; t1 = CH['ch4'][0] + 0.2
    a = env(t, t0, t1, 0.4, 0.5)
    if a > 0:
        with at(cv, (100, 350, 980, 1420), (380, 135, 1540, 885)):
            cv.text('年化回报 · 同样的钱、同样的时间', CX, 400, 40, 'sans_med', col=CREAM, a=a, shadow=0.8)
            duo(cv, t, ('苹果这笔投资', 29.4, '29%', WT('c3i', '29%') - 0.2),
                ('标普 500（含股息）', 14.3, '14%', WT('c3i', '14%') - 0.2), a, base=1170, hmax=520, right_col=CREAM * 0.9)
            k = eo((t - WT('c3i', '1340亿') + 0.1) / 0.5)
            cv.text('同样的钱买标普 500，持有到 2026-12-04 ≈ $1340亿', CX, 470, 28, 'sans_light', col=GREY, a=a * k, shadow=0.8)
            k2 = eo((t - WT('c3i', '苹果这笔投资') + 0.1) / 0.4)
            cv.text('苹果的年化回报，差不多是标普 500 的两倍', CX, 1320, 40, 'serif_black', gold=True, a=a * k2, glow=0.25, shadow=0.8)
        source(cv, '资料：苹果与标普 500 全收益指数日线（年化回报为本片估算，税前）', a)
