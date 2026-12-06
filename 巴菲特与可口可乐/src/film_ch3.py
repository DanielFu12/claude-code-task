"""第三章 · 38年复利账本（买入批次、拆股、市值、股息、回报拆解）"""
from common import *  # noqa

DIV = {int(k): v for k, v in CALC['dividends_by_year'].items()}
DIV[2026] = CALC['annual_dividend_run_rate']        # 2026 全年预计（第 4 季尚未支付）
TR = CALC['tranches']


def shot_ch3(cv, t):
    # ---- s25 / s26：三批买入
    t0, t1 = S('s25') - 0.3, S('s27') - 0.05
    a = env(t, t0, t1, 0.4, 0.35)
    if a > 0:
        p = t - t0
        base_y, x0, x1 = 1060, 140, 940
        blk = at(cv, (100, 560, 980, 1220), LB); blk.__enter__()        # 横版：三批买入柱在左栏，总成本在右栏
        cv.line((x0 - 20, base_y), (x1 + 20, base_y), GREY, a, 2)
        items = [(TR[0], '1988', '首次买入', '1,417万股', S('s25') + 0.4),
                 (TR[1], '1989', '继续增持', '+918万股', E('s25') + 0.1),
                 (TR[2], '1994', '最后一次（8月）', '+660万股', WT('s26', '1994') + 0.2)]
        xs = [250, CX, 830]
        for (tr, yr, lab, shs, ta), x in zip(items, xs):
            k = eback((t - ta) / 0.7, 1.2)
            if k <= 0: continue
            hpx = tr['add_cost'] / 1e8 * 72 * cl(k, 0, 1.2)
            cv.rrect(x - 95, base_y - hpx, x + 95, base_y, 8, GOLD * 0.75, a, glow=0.15)
            cv.rrect(x - 95, base_y - hpx, x + 95, base_y, 8, GOLD_L, a * 0.8, fill=False, th=2)
            ka = eo((t - ta) / 0.5)
            cv.text(f'${tr["add_cost"] / 1e8:.2f}亿', x, base_y - hpx - 50, 44, 'sans_bold', col=WHITE, a=a * ka)
            cv.text(yr, x, base_y + 50, 40, 'oswald', col=GOLD, a=a * ka)
            cv.text(lab, x, base_y + 100, 26, 'sans_med', col=CREAM, a=a * ka)
            cv.text(shs, x, base_y + 142, 24, 'sans_light', col=GREY, a=a * ka)
        blk.__exit__(None, None, None)
        kt = eo((t - WT('s26', '总成本') + 0.1) / 0.5)
        with at(cv, (200, 320, 880, 530), (990, 330, 1840, 540), s=1):
            cv.text('总成本', CX, 360, 32, 'sans_light', col=CREAM, a=a * kt)
            cv.text('$12.99亿', CX, 460, 120, 'sans_bold', gold=True, a=a * kt, glow=0.25)
        with at(cv, (0, 1280, 1080, 1320), (990, 610, 1840, 650), s=1):
            cv.text('股数为当时口径；1994 年为 1992 年拆股后的股数', CX, 1300, 22, 'sans_light', col=DIM, a=a)
        source(cv, '数据：伯克希尔 1988、1989、1994 年报持仓表；2022 年致股东信（1994 年 8 月完成）', a)
    # ---- s27：拆股 1 → 16，4 亿股，均价 $3.25
    t0, t1 = S('s27') - 0.1, WT('s27', '4亿股') + 0.3
    a = env(t, t0, t1, 0.3, 0.3)
    if a > 0:
        p = t - t0
        span = WT('s27', '4亿股') - S('s27') - 0.5
        step_t = [0.5 + k * span / 4 for k in range(4)]
        n_split = sum(1 for s in step_t if p > s)
        years = ['1990', '1992', '1996', '2012']
        n = 2 ** n_split
        cols, rows = {1: (1, 1), 2: (2, 1), 4: (2, 2), 8: (4, 2), 16: (4, 4)}[n]
        sz = {1: 240, 2: 190, 4: 150, 8: 120, 16: 110}[n]
        gap = sz * 1.25
        pop = math.exp(-max(p - (step_t[n_split - 1] if n_split else 0), 0) * 8) if n_split else 0
        blk = at(cv, (200, 380, 880, 1000), LB); blk.__enter__()        # 横版：方块在左栏，股数与拆股年份在右栏
        for r in range(rows):
            for c in range(cols):
                x = CX + (c - (cols - 1) / 2) * gap - sz * 0.15
                y = 690 + (r - (rows - 1) / 2) * gap
                cube(cv, x, y, sz * (1 + 0.08 * pop), a)
        blk.__exit__(None, None, None)
        with at(cv, (0, 240, 1080, 340), (990, 300, 1840, 400), s=1):
            cv.text(f'1 股 → {n} 股' if n > 1 else '1 股', CX, 290, 64, 'sans_bold', col=WHITE, a=a)
        with at(cv, (40, 980, 1040, 1060), (990, 520, 1840, 600)):
            for k, yr in enumerate(years):
                kk = eo((p - step_t[k]) / 0.3)
                chip(cv, yr + ' 拆股', 180 + k * 240, 1020, 26, a * (0.35 + 0.65 * kk), col=GOLD if kk > 0.5 else GREY)

    # ---- 过渡（s27 结束 → s28）：均价线与股价曲线
    t0, t1 = WT('s27', '4亿股') - 0.1, S('s28') + 0.3
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        x0, x1, y0, y1 = HV((120, 980, 420, 1180), (140, 1250, 290, 830))     # 横版：股价线占左侧 2/3，股数与均价在右栏
        ko_chart(cv, t, t0, x0, x1, y0, y1, reveal=eio(p / max(t1 - t0 - 0.6, 1.0)), a=a, col=GOLD)
        lo, hi = math.log(2.0), math.log(110)
        yc = y1 - (math.log(3.247) - lo) / (hi - lo) * (y1 - y0)
        cv.line((x0, yc), (x1, yc), RED, a, 2)
        cv.text('平均成本 $3.25', x1, yc + 30, 26, 'sans_med', col=RED, a=a, anchor='r')
        cv.text('$99.48', x1, y0 - 30, 52, 'sans_bold', col=GOLD_L, a=a * eo((p - 1.8) / 0.4), anchor='r')
        lx, ly = HV((140, 300), (1360, 470))
        cv.text('4 亿股', lx, ly, 72, 'sans_bold', gold=True, a=a * eo(p / 0.4), anchor='l')
        cv.text('平均成本 $3.25 / 股', lx, ly + 70, 36, 'sans_med', col=CREAM, a=a * eo((p - 0.3) / 0.4), anchor='l')
    # ---- s28：市值揭晓（“$398亿”与旁白读出“398”、配乐最大重拍同一帧炸开）
    t0, t1 = S('s28') - 0.05, S('s29') + 0.1
    a = env(t, t0, t1, 0.15, 0.4)
    if a > 0:
        t_rev = WT('s28', '398') - 0.03
        p = t - t_rev
        blk = at(cv, (0, 430, 1080, 1050), (0, 150, 1920, 880), s=1); blk.__enter__()   # 横版：揭晓镜头整组居中
        cv.text('今日市值', CX, 470, 40, 'sans_light', col=CREAM, a=a)
        if p < 0:                                         # 揭晓前：数字在暗处蓄势
            cv.text('4 亿股 × $99.48', CX, 640, 64, 'sans_light', col=GREY, a=a * 0.8)
        else:
            burst = math.exp(-p * 3)
            cv.glow_dot((CX, 700), 300, GOLD, a * burst * 0.8)
            rng = np.random.default_rng(9)
            n = 900; ang = rng.uniform(0, 2 * np.pi, n); sp = rng.uniform(200, 900, n)
            r = sp * (1 - math.exp(-p * 2.2))
            cv.splat(CX + np.cos(ang) * r, 700 + np.sin(ang) * r * 1.2, GOLD_L, a * math.exp(-p * 1.2) * 0.8, glow=1.5)
            cv.text('$398亿', CX, 640, 230, 'sans_bold', gold=True, a=a * eo(p / 0.08), glow=0.4, scale=1.06 - 0.06 * eo(p / 0.6))
        k = eo((p - 1.6) / 0.5)
        cv.text('账面浮盈', CX - 220, 900, 34, 'sans_light', col=CREAM, a=a * k)
        cv.text('$385亿', CX - 220, 990, 84, 'sans_light', col=WHITE, a=a * k)
        cv.text('是成本的', CX + 230, 900, 34, 'sans_light', col=CREAM, a=a * k)
        cv.text(f'{CALC["multiple"]:.1f} 倍', CX + 230, 990, 84, 'sans_light', col=WHITE, a=a * k)
        blk.__exit__(None, None, None)
        source(cv, '4 亿股 × $99.48（2026-11-16 收盘，历史最高）；浮盈未扣税；伯克希尔 13F（2026-09-30）仍持有 4 亿股', a)
    # ---- s29：股息曲线
    t_cum = WT('s29', '38年累计')
    t0, t1 = S('s29') - 0.2, t_cum + 0.25
    a = env(t, t0, t1, 0.3, 0.3)
    if a > 0:
        p = t - t0
        yrs = sorted(DIV)
        x0, x1, yb, hmax = HV((110, 970, 1180, 620), (120, 1200, 830, 500))   # 横版：股息柱拉宽铺在左侧，结论在右栏
        bw = (x1 - x0) / len(yrs)
        vmax = 900e6
        for i, y in enumerate(yrs):
            k = eo((p - 0.2 - i * 0.045) / 0.35)
            if k <= 0: continue
            h = DIV[y] / vmax * hmax * k
            colr = GOLD if y != 2026 else GOLD_L
            cv.rect(x0 + i * bw + 2, yb - h, x0 + (i + 1) * bw - 2, yb, colr * (0.55 + 0.45 * i / len(yrs)), a, glow=0.12)
        for y, lab in ((1994, '$0.75亿'), (2022, '$7.04亿'), (2026, '$8.48亿')):
            i = yrs.index(y)
            k = eo((p - 0.4 - i * 0.045) / 0.4)
            xx = x0 + (i + 0.5) * bw; h = DIV[y] / vmax * hmax
            cv.line((xx, yb - h - 10), (xx, yb - h - 70), GOLD_L, a * k, 1)
            cv.text(lab, xx, yb - h - 95, 34 if y == 2026 else 28, 'sans_bold', col=WHITE, a=a * k, anchor='m' if y != 2026 else 'r')
            cv.text(str(y) + ('E' if y == 2026 else ''), xx, yb + 30, 22, 'oswald', col=GREY, a=a * k)
        k = eo((t - WT('s29', '8.48') + HV(-0.3, 0.3)) / 0.5)
        if HZ:
            cv.text('伯克希尔每年收到的可口可乐股息', 120, 200, 36, 'sans_med', col=CREAM, a=a, anchor='l')
            cv.text('相当于当初成本的', 1540, 450, 40, 'sans_med', col=CREAM, a=a * k)
            cv.text('65% / 年', 1540, 540, 80, 'sans_bold', gold=True, a=a * k, glow=0.25)
        else:
            cv.text('伯克希尔每年收到的可口可乐股息', CX, 360, 36, 'sans_med', col=CREAM, a=a)
            cv.text('相当于当初成本的 65%/年', CX, 450, 52, 'sans_bold', gold=True, a=a * k)
        source(cv, '1994、2022：伯克希尔致股东信；其余按每股股息 × 持股估算；2026 为全年预计（$0.53 × 4）', a)
    # ---- s29 后半：股价回报 vs 股息回报
    t0, t1 = t_cum - 0.15, S('s30') + 0.1
    a = env(t, t0, t1, 0.3, 0.4)
    if a > 0:
        p = t - t0
        yb = 1120; hmax = 640
        blk = at(cv, (150, 400, 930, 1240), LB); blk.__enter__()        # 横版：两根柱在左栏，标题在右栏
        for i, (x, val, lab, sub, colr) in enumerate([(330, 385, '股价回报', '未实现浮盈', GOLD), (750, 130, '股息回报', '38 年累计现金', RED)]):
            k = eexp((p - 0.2 - i * 0.8) / 1.0)
            h = val / 380 * hmax * k
            cv.rrect(x - 120, yb - h, x + 120, yb, 10, colr * 0.8, a, glow=0.2)
            cv.text(f'${val * k:.0f}亿', x, yb - h - 60, 70, 'sans_bold', col=WHITE, a=a * eo((p - 0.2 - i * 0.8) / 0.4))
            cv.text(lab, x, yb + 50, 40, 'sans_med', col=colr, a=a)
            cv.text(sub, x, yb + 100, 26, 'sans_light', col=GREY, a=a)
        blk.__exit__(None, None, None)
        with at(cv, (0, 300, 1080, 380), (990, 470, 1840, 550), s=1):
            cv.text('两条回报，分开看', CX, 340, 44, 'serif_black', gold=True, a=a)
        source(cv, '股息为保守估算：1988 年股息未计入；股息未再投资（伯克希尔拿现金另作他用）', a)
    # ---- s30 / s30b：算上股息，1988 年投下的每 1 美元今天值多少（同一口径），对比标普 500
    t0, t1 = S('s30') - 0.25, S('s31') + 0.1
    a = env(t, t0, t1, 0.35, 0.4)
    if a > 0:
        PD = CALC['per_dollar_1988']
        with at(cv, (180, 250, 900, 420), (1260, 230, 1840, 400)):       # 横版：四行对比在左，问题与“复利”在右栏
            cv.text('1988 年投下的 1 美元', CX, 300, 64, 'serif_black', gold=True, a=a)
            cv.text('到 2026 年 11 月，值多少？', CX, 385, 36, 'sans_light', col=CREAM, a=a)
        BRIGHT = np.array([1.0, 0.80, 0.38], np.float32)
        rows = [('只算股价', PD['price'], PD['cagr_price'], np.array([0.62, 0.58, 0.52], np.float32), S('s30') + 0.3),
                ('股息拿现金', PD['cash_dividends'], PD['cagr_cash'], GOLD * 0.72, WT('s30', '拿现金')),
                ('股息再投入', PD['reinvested'], PD['cagr_reinvested'], BRIGHT, WT('s30', '再投入')),
                ('标普 500（股息也再投入）', PD['sp500_tr'], PD['cagr_sp500_tr'], np.array([0.42, 0.56, 0.80], np.float32), WT('s30b', '标普'))]
        x0, wmax, vmax = 100, 690, PD['reinvested']
        Y0, DY = 560, 185
        blk = at(cv, (80, 470, 1080, 1170), (80, 190, 1200, 885)); blk.__enter__()
        ends = []
        for i, (lab, val, cg, colr, ta) in enumerate(rows):
            y = Y0 + i * DY
            k = eo((t - ta + 0.1) / 0.4)
            if k <= 0: ends.append(None); continue
            kb = eexp((t - ta) / 0.9)
            wv = wmax * val / vmax * kb
            cv.text(lab, x0, y - 70, 36, 'sans_med', col=CREAM if i != 3 else (0.72, 0.82, 0.96), a=a * k, anchor='l')
            cv.text(f'年化 {cg * 100:.1f}%', VW - 60, y - 70, 30, 'sans_light', col=GREY, a=a * k, anchor='r')
            cv.rrect(x0, y - 36, x0 + max(wv, 10), y + 36, 12, colr, a * k, glow=0.35 if i == 2 else 0.08)
            cv.text(f'${val * kb:.0f}', x0 + max(wv, 10) + 22, y, 68, 'sans_bold', col=BRIGHT if i == 2 else WHITE, a=a * k,
                    anchor='l', glow=0.25 if i == 2 else 0)
            ends.append(x0 + wmax * val / vmax)
        # 51 → 97：复利（右侧竖括线连接两行，下方大字）
        kc = eo((t - WT('s30b', '差距') + 0.1) / 0.5)
        if kc > 0 and ends[1] and ends[2]:
            xe, ya, yb = VW - 26, Y0 + DY + 24, Y0 + 2 * DY - 24
            cv.line((xe - 26, ya), (xe, ya), GOLD_L, a * kc, 3)
            cv.line((xe - 26, yb), (xe, yb), GOLD_L, a * kc, 3)
            cv.line((xe, ya), (xe, ya + (yb - ya) * eo((t - WT('s30b', '差距')) / 0.4)), GOLD_L, a * kc, 3)
        blk.__exit__(None, None, None)
        if kc > 0 and ends[1] and ends[2]:
          with at(cv, (300, 1200, 780, 1310), (1260, 520, 1840, 630)):
            cv.text(f'复利 ×{PD["reinvested"] / PD["cash_dividends"]:.1f}', CX, 1255, 76, 'serif_black', gold=True, a=a * kc, glow=0.3)
        source(cv, '口径：1988 年批次（每股成本 $2.61，拆股调整）至 2026-11-16；现金股息按每股股息累计、不再投资（1988 年不计）；'
                   '再投入按 KO 复权价，标普 500 为 ^SP500TR（1988 年下半年均价起）；均未扣税', a)
    # ---- s31：年化约 10%
    t_dec = WT('s31', '每股利润')
    t0, t1 = S('s31') - 0.2, t_dec + 0.2
    a = env(t, t0, t1, 0.3, 0.3)
    if a > 0:
        p = t - t0
        blk = at(cv, (0, 420, 1080, 900), (0, 200, 1920, 880), s=1); blk.__enter__()
        cv.text('股价年化', CX, 470, 44, 'sans_light', col=CREAM, a=a)
        cv.text(f'{counter(0, 9.9, t, t0 + 0.2, 1.4, lambda v: f"{v:.1f}")}%', CX, 640, 220, 'sans_light', col=WHITE, a=a)
        cv.text('1988 年批次每股成本 $2.61 → 2026-11-16 收盘 $99.48', CX, 860, 30, 'sans_light', col=GREY, a=a * eo((p - 0.6) / 0.5))
        blk.__exit__(None, None, None)
        source(cv, '口径：1988 年批次每股成本（拆股调整）至 2026-11-16 收盘，不含股息', a)
    # ---- s31 后半：回报拆解
    t0, t1 = t_dec - 0.1, CH['ch4'][0] + 0.05
    a = env(t, t0, t1, 0.3, 0.4)
    if a > 0:
        p = t - t0
        y = 620
        blk = at(cv, (40, 540, 1040, 1000), FB, s=1); blk.__enter__()
        cells = [('股价', '×36', CREAM, 0.0), ('=', '', GREY, 0.4), ('每股利润', '×16', GOLD, 0.6),
                 ('×', '', GREY, 1.6), ('市盈率', '15→33倍', RED, 1.9)]
        xs = [150, 300, 500, 690, 870]
        for (lab, val, colr, d), x in zip(cells, xs):
            k = eo((p - d) / 0.5)
            if val:
                cv.text(val, x, y, 76 if len(val) <= 3 else 58, 'sans_bold', col=colr, a=a * k)
                cv.text(lab, x, y + 90, 32, 'sans_med', col=CREAM, a=a * k)
            else:
                cv.text(lab, x, y, 70, 'sans_light', col=colr, a=a * k)
        k = eo((p - 3.6) / 0.6)
        cv.text('复利，靠的是生意本身', CX, 950, 64, 'serif_black', gold=True, a=a * k, glow=0.3)
        blk.__exit__(None, None, None)
        source(cv, '1988：年末股价 $2.79、持续经营 EPS $0.185（复权口径，KO 1998 10-K）；2025：摊薄 EPS $3.04（KO 2025 10-K）', a)
