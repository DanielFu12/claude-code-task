"""第二章 · 买的是生意（第三大生意 → 最好的生意 → 第二辆车 → 信条 → 股息与应占利润 → 透视盈余 → 回购 → 每股收益）"""
from common import *  # noqa
import media as M

FY = list(range(2016, 2027))
BUYBACK = [CALC['buybacks'][f'FY{y}'] / 1e9 for y in FY]          # 苹果各财年回购（十亿美元，10-K 现金流量表）
SHARES = [CALC['shares_out'][f'FY{y}'] / 1e9 for y in FY]          # 摊薄加权股数（十亿股，拆股调整）


def shot_ch2(cv, t):
    # ---- c2a：不只是一家卖手机的公司
    t0, t1 = win('c2a')
    a = env(t, t0, t1, 0.6, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_park_ring2', t, t0, t1, a=a, src_t0=3.0, cap='Apple Park 航拍')
        with lowbox(cv, 920, 1180):
            k = eo((t - WT('c2a', '不只是') + 0.1) / 0.5)
            cv.text('苹果，从来不只是', CX, 1000, 52, 'serif_semi', col=CREAM, a=a * k, shadow=0.8)
            cv.text('一家卖手机的公司', CX, 1100, 64, 'serif_black', gold=True, a=a * k, glow=0.2, shadow=0.8)
    # ---- c2b：伯克希尔的第三大生意（仅次于保险和铁路）
    t0, t1 = win('c2b')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (60, 640, 1020, 1000), LB):
            items = [('保险', 'INSURANCE', '保险'), ('铁路', 'BNSF', '铁路'), ('苹果', 'APPLE', '第三大生意')]
            for k, (nm, en, w_) in enumerate(items):
                kk = eback((t - WT('c2b', w_) + 0.1) / 0.5)
                if kk <= 0: continue
                cx = 220 + k * 320; cy = 820
                col = GOLD if k == 2 else CREAM
                cv.rrect(cx - 140, cy - 140 * kk, cx + 140, cy + 140 * kk, 18, (0.06, 0.05, 0.05), a * 0.9)
                cv.rrect(cx - 140, cy - 140 * kk, cx + 140, cy + 140 * kk, 18, col, a * 0.8, fill=False, th=3 if k == 2 else 2)
                cv.text(f'0{k + 1}', cx, cy - 70, 30, 'oswald', col=GOLD_D, a=a * min(kk, 1))
                cv.text(nm, cx, cy + 10, 60, 'serif_black', col=col, a=a * min(kk, 1), glow=0.2 if k == 2 else 0)
                cv.text(en, cx, cy + 85, 22, 'corm', col=GREY, a=a * min(kk, 1), track=0.2)
        quote_card(cv, 'q2020third', t, WT('c2b', '我不把') - 0.4, t1, cy=1230, en_size=30, cn_size=36, a=a, w=960, hz=(1415, 510, 840))
    # ---- c2c：世界上最好的生意
    t0, t1 = win('c2c')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_i6s_store', t, t0, t1, a=a, src_t0=0.0, speed=1.0, cap='苹果零售店 · 新 iPhone 首发日')
        quote_card(cv, 'q2020best', t, t0 + 0.1, t1, cy=1160, en_size=36, cn_size=42, a=a, hz=(1415, 510, 840))
    # ---- c2d：第二辆车 vs iPhone
    t0, t1 = win('c2d')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with at(cv, (100, 480, 980, 760), LB):
            cv.text('2023 年 · 他打了个比方', CX, 520, 32, 'sans_light', col=GREY, a=a)
            k1 = eo((t - WT('c2d', '第二辆车') + 0.1) / 0.5); k2 = eo((t - WT('c2d', 'iPhone') + 0.1) / 0.5)
            cv.text('第二辆车', CX - 230, 650, 66, 'serif_black', col=CREAM, a=a * k1, shadow=0.8)
            cv.text('vs', CX, 650, 40, 'corm', col=GREY, a=a * k2, shadow=0.8)
            cv.text('iPhone', CX + 230, 650, 66, 'sans_bold', col=GOLD_L, a=a * k2, shadow=0.8)
            k3 = eo((t - WT('c2d', '他们会放弃') + 0.1) / 0.4)
            if k3 > 0:
                cv.line((CX - 370, 650), (CX - 370 + 280 * k3, 650), RED, a, 6)
        quote_card(cv, 'q2023a', t, WT('c2d', '如果让') - 0.4, t1, cy=1080, en_size=30, cn_size=36, a=a, hz=(1415, 510, 840))
        source(cv, '资料：伯克希尔 2023 年股东大会', a)
    # ---- c2e：一生的信条：买股票，就是买下一门生意的一部分
    t0, t1 = win('c2e')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'apple_5th', t, t0, t1, a=a, z0=1.04, z1=1.12, cap='纽约第五大道苹果店')
        with lowbox(cv, 900, 1400):
            k = eo((t - WT('c2e', '买股票') + 0.1) / 0.6)
            cv.text('买股票，', CX, 980, 72, 'serif_black', col=CREAM, a=a * k, shadow=0.8)
            cv.text('就是买下一门生意的一部分', CX, 1085, 56, 'serif_black', gold=True, a=a * eo((t - WT('c2e', '就是') + 0.1) / 0.6), glow=0.2, shadow=0.8)
            k2 = eo((t - WT('c2e', '股价每天') + 0.1) / 0.6)
            cv.text('股价：每天都在变', CX, 1230, 36, 'sans_light', col=GREY, a=a * k2, shadow=0.8)
            cv.text('生意的价值：取决于它未来能赚多少钱', CX, 1310, 38, 'sans_med', col=GOLD_L, a=a * eo((t - WT('c2e', '而生意的价值') + 0.1) / 0.6), shadow=0.8)
    # ---- c2f：2021 年：股息 7.85 亿 vs 应占利润 56 亿
    t0, t1 = win('c2f')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 360, 980, 1320), (380, 135, 1540, 885)):
            k0 = eo((t - WT('c2f', '赚了多少') + 0.1) / 0.5)
            cv.text('这门生意，替伯克希尔赚了多少？', CX, 420, 40, 'sans_med', col=CREAM, a=a * k0)
            cv.text('以 2021 年为例', CX, 480, 28, 'sans_light', col=GREY, a=a * eo((t - WT('c2f', '2021年') + 0.1) / 0.5))
            duo(cv, t, ('苹果付的股息', 7.85, '$7.85亿', WT('c2f', '股息是') - 0.1),
                ('伯克希尔应占的利润', 56.0, '$56亿', WT('c2f', '应占') - 0.1), a, base=1220, hmax=560)
        source(cv, '资料：伯克希尔 2021 年致股东信', a)
    # ---- c2j：透视盈余：股息 + 没有发下来、却属于股东的利润
    t0, t1 = win('c2j')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (80, 600, 1000, 1300), (380, 160, 1540, 860)):
            x0, x1, y = 140, 940, 760
            sc = (x1 - x0) / 56.0
            k1 = eo((t - t0 - 0.2) / 0.5)
            cv.rect(x0, y - 40, x0 + 7.85 * sc, y + 40, GOLD_L, a * k1, glow=0.15)
            cv.text('股息 7.85亿', x0, y - 75, 28, 'sans_med', col=GOLD_L, a=a * k1, anchor='l')
            k2 = eio((t - WT('c2j', '没有发下来') + 0.2) / 1.0)
            if k2 > 0:
                cv.rect(x0 + 7.85 * sc + 4, y - 40, x0 + 7.85 * sc + 4 + (56 - 7.85) * sc * k2, y + 40, GOLD * 0.55, a, glow=0.08)
                cv.text('没有发下来的利润 ≈ 48亿', x1, y - 75, 28, 'sans_med', col=CREAM, a=a * eo((k2 - 0.5) / 0.5), anchor='r')
            k3 = eo((t - WT('c2j', '也算进来') + 0.1) / 0.5)
            if k3 > 0:
                cv.line((x0, y + 70), (x1, y + 70), GOLD, a * k3, 2)
                cv.line((x0, y + 58), (x0, y + 82), GOLD, a * k3, 2); cv.line((x1, y + 58), (x1, y + 82), GOLD, a * k3, 2)
                cv.text('合计 56亿 · 2021 年', CX, y + 115, 28, 'sans_light', col=GREY, a=a * k3)
            kt = eo((t - WT('c2j', '透视盈余') + 0.3) / 0.6)
            headline(cv, '透视盈余', 1100, a, 110, k=kt)
            cv.text('LOOK-THROUGH EARNINGS', CX, 1200, 28, 'corm', col=GOLD, a=a * kt, track=0.3)
        source(cv, '资料：巴菲特历年致股东信；伯克希尔 2021 年致股东信', a)
    # ---- c2g：留在苹果的利润 → 从市场买回自己的股票 → 注销 = 回购
    t0, t1 = win('c2g')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (80, 480, 1000, 1300), (380, 160, 1540, 860)):
            cv.rrect(260, 520, 820, 630, 20, (0.07, 0.06, 0.05), a * 0.9)
            cv.rrect(260, 520, 820, 630, 20, GOLD_D, a * 0.6, fill=False, th=2)
            cv.text('留在苹果的利润', CX, 575, 46, 'serif_black', col=CREAM, a=a)
            kb = eo((t - WT('c2g', '买回') + 0.2) / 0.6)
            kx = eo((t - WT('c2g', '注销') + 0.1) / 0.6)
            cv.line((CX, 640), (CX, 640 + 130 * kb), GOLD, a * kb, 4)
            cv.text('从市场上买回自己的股票', CX, 820, 36, 'sans_med', col=GOLD_L, a=a * kb)
            for i in range(10):
                cx = 175 + i * 81; cy = 930
                gone = i >= 7
                cv.rrect(cx - 30, cy - 30, cx + 30, cy + 30, 8, GOLD * 0.7, a * (1 - 0.85 * kx if gone else 1.0))
                if gone and kx > 0:
                    cv.line((cx - 24, cy - 24), (cx + 24, cy + 24), RED, a * kx, 4); cv.line((cx - 24, cy + 24), (cx + 24, cy - 24), RED, a * kx, 4)
            cv.text('再注销掉', 175 + 8 * 81, 1010, 30, 'sans_med', col=(1.0, 0.5, 0.45), a=a * kx)
            kh = eo((t - WT('c2g', '这就是回购') + 0.45) / 0.5)
            headline(cv, '这就是回购', 1170, a, 84, k=kh)
    # ---- c2h：2016–2026 财年回购约 8000 亿美元，流通股减少约三成
    t0, t1 = win('c2h')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        with at(cv, (80, 380, 1000, 1420), (380, 135, 1540, 885)):
            cv.text('苹果各财年回购（十亿美元）与流通股数', CX, 420, 32, 'sans_med', col=CREAM, a=a)
            x0, x1, base = 150, 960, 1150
            n = len(FY); bw = (x1 - x0) / n * 0.6
            for k, (fy, v) in enumerate(zip(FY, BUYBACK)):
                e = eexp((p - 0.3 - k * 0.2) / 0.8)
                cx = x0 + (x1 - x0) * (k + 0.5) / n
                h = 480 * v / 100 * e
                cv.rect(cx - bw / 2, base - h, cx + bw / 2, base, GOLD * 0.7, a, glow=0.1)
                cv.text(f'{fy % 100:02d}', cx, base + 30, 20, 'oswald', col=DIM, a=a)
            pts = [(x0 + (x1 - x0) * (k + 0.5) / n, 520 + (22.0 - s_) / 8 * 120) for k, s_ in enumerate(SHARES)]
            m = max(2, int(len(pts) * eio((p - 0.5) / 2.5)))
            cv.poly(pts[:m], RED, a, 4)
            for q in pts[:m]: cv.glow_dot(q, 6, RED, a * 0.7)
            cv.text('流通股数', pts[0][0] + 10, pts[0][1] - 36, 26, 'sans_light', col=(1.0, 0.5, 0.45), a=a, anchor='l')
            k = eo((t - WT('c2h', '8000亿') + 0.1) / 0.5)
            cv.text('回购合计 ≈ $8000亿', CX, 1280, 66, 'serif_black', gold=True, a=a * k, glow=0.25)
            k2 = eo((t - WT('c2h', '8000亿') - 0.3) / 0.5)
            cv.text('期末流通股：213 亿股 → 145 亿股（约 −32%）', CX, 1347, 32, 'sans_med', col=(1.0, 0.5, 0.45), a=a * k2)
        source(cv, '资料：苹果 2016–2026 财年年报', a)
    # ---- c2i：仅 2021 年一年：股数约 −3% → 伯克希尔持股比例 5.39% → 5.55%
    t0, t1 = win('c2i')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 300, 980, 860), LB):
            cv.text('仅 2021 年一年', CX, 350, 44, 'serif_black', gold=True, a=a, shadow=0.6)
            x0, x1 = 170, 910
            def row(y, lab, v0, v1, f, col, tk):
                k = eio((t - tk) / 1.2)
                cv.text(lab, x0, y - 55, 30, 'sans_med', col=CREAM, a=a, anchor='l')
                cv.rect(x0, y - 16, x1, y + 16, (0.22, 0.22, 0.25), a * 0.8)
                v = lerp(v0, v1, k)
                cv.rect(x0, y - 16, x0 + (x1 - x0) * v / max(v0, v1) * 0.92, y + 16, col, a, glow=0.15)
                cv.text(f(v, k), x1, y - 55, 34, 'sans_bold', col=col, a=a, anchor='r')
            row(510, '苹果的流通股数', 100.0, 97.0, lambda v, k: '约 −3%' if k > 0.5 else '', GREY, WT('c2i', '股数') - 0.2)
            row(720, '伯克希尔的持股比例（没有增持）', 5.39, 5.55, lambda v, k: f'{v:.2f}%', GOLD, WT('c2i', '持股比例') - 0.2)
        quote_card(cv, 'q2021', t, WT('c2i', '巴菲特写道') - 0.4, t1, cy=1180, en_size=30, cn_size=36, a=a, hz=(1415, 510, 840))
        source(cv, '资料：伯克希尔 2021 年致股东信', a)
    # ---- c2k：同样的利润由更少的股票来分：净利润 ×2.9，每股收益 ×4.3
    t0 = S('c2k') - 0.3; t1 = CH['ch3'][0] + 0.2
    a = env(t, t0, t1, 0.4, 0.5)
    if a > 0:
        with at(cv, (100, 360, 980, 1420), (380, 135, 1540, 885)):
            k0 = env(t, t0 + 0.2, WT('c2k', '从2016') + 0.2, 0.5, 0.4)
            cv.text('同样的利润，由更少的股票来分', CX, 430, 44, 'serif_semi', col=CREAM, a=a * k0, shadow=0.8)
            k = eo((t - WT('c2k', '净利润') + 0.1) / 0.4)
            cv.text('2016 → 2026 财年', CX, 430, 40, 'sans_med', col=CREAM, a=a * k * (1 - k0), shadow=0.8)
            duo(cv, t, ('净利润', 2.9, '×2.9', WT('c2k', '净利润') - 0.1), ('每股收益', 4.3, '×4.3', WT('c2k', '每股收益') - 0.1), a,
                base=1180, hmax=520)
            cv.text('$457亿 → $1322亿', CX - 220, 1300, 28, 'sans_light', col=CREAM, a=a * eo((t - WT('c2k', '457亿') + 0.1) / 0.4))
            cv.text('$2.08 → $8.98', CX + 220, 1300, 28, 'sans_light', col=GOLD_L, a=a * eo((t - WT('c2k', '2.08美元') + 0.1) / 0.4))
        source(cv, '资料：苹果 2016、2026 财年年报（每股收益为摊薄、拆股调整）', a)
