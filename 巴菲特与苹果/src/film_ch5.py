"""第五章 · 卖与不卖（回顾可口可乐 → 1998 与 2024 → 段永平也在减持 → 库克 → 四条道理 → 主题 → 如今他走了）"""
from common import *  # noqa
import media as M

HH_SH = (63924255, 21202403)       # H&H 13F：2024-06-30 → 2026-09-30


def recap_chip(cv, a, y=HV(200, 190)):
    with screen(cv):
        chip(cv, '回顾 · 可口可乐', W / 2, y if not HZ else 190, 28, a, col=GOLD)


def fseq(cv, t, items, t0, t1, a, xf=0.5, **kw):
    """同 common.vseq，但画窗位置由调用处给定（cx/cy/w/h）：多段素材按接近原速串接，相邻两段叠化 xf 秒"""
    for k, (name, ts, o) in enumerate(items):
        a0 = t0 if k == 0 else ts - xf / 2
        a1 = t1 if k == len(items) - 1 else items[k + 1][1] + xf / 2
        if not (a0 - 0.05 <= t <= a1 + 0.05): continue
        M.frame(cv, name, t, a0, a1, a=a, fi=(0.6 if k == 0 else xf), fo=(xf if k < len(items) - 1 else 0.5), **kw, **o)


def shot_ch5(cv, t):
    # ---- c5a：可口可乐 38 年一股未卖；苹果不到十年卖掉四分之三以上
    t0, t1 = win('c5a')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        recap_chip(cv, a * eo((t - t0 - 0.2) / 0.5), y=200)
        k1 = eo((t - WT('c5a', '可口可乐') + 0.1) / 0.5)
        k2 = eo((t - WT('c5a', '苹果') + 0.1) / 0.5)
        ko = [('x_bwb_ko_shelf', t0, dict(cap='可口可乐（资料画面）')),             # 老画面里的可乐货架 → 巴菲特举起樱桃可乐（“他持有38年”）
              ('x_bwb_cherrycoke', WT('c5a', '他持有') - 0.2, dict(cap='巴菲特与樱桃可乐'))]
        if HZ:
            with screen(cv):
                fseq(cv, t, ko, t0, t1, a, cx=505, cy=480, w=820, h=461)
                M.frame(cv, 'x_iphones_wall', t, WT('c5a', '苹果') - 0.4, t1, cx=1415, cy=480, w=820, h=461, a=a, cap='iPhone')
                cv.text('可口可乐 · 38 年 · 一股未卖', 505, 800, 46, 'serif_black', gold=True, a=a * k1, glow=0.2, shadow=0.9)
                cv.text('苹果 · 不到十年 · 卖掉 3/4 以上', 1415, 800, 46, 'serif_black', col=CREAM, a=a * k2, shadow=0.9)
        else:
            fseq(cv, t, ko, t0, t1, a, cy=480, w=760, h=428)
            cv.text('可口可乐 · 38 年 · 一股未卖', CX, 760, 52, 'serif_black', gold=True, a=a * k1, glow=0.2, shadow=0.9)
            M.frame(cv, 'x_iphones_wall', t, WT('c5a', '苹果') - 0.4, t1, cy=1030, w=760, h=428, a=a, cap='iPhone')
            cv.text('苹果 · 不到十年 · 卖掉 3/4 以上', CX, 1320, 52, 'serif_black', col=CREAM, a=a * k2, shadow=0.9)
        source(cv, '资料：伯克希尔 13F；伯克希尔 2003 年致股东信', a)
    # ---- c5b：1998 年可口可乐市盈率约 47 倍，没卖；“我只是说了，却没有做”
    t0, t1 = win('c5b')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        tl = WT('c5b', '后来')
        recap_chip(cv, a, y=200)
        with winbox(cv):
            vseq(cv, t, [('x_bwb_ko_fountain', t0, dict(cap='巴菲特与可口可乐')),               # 接一杯可乐、喝一口（“1998年…47倍”）
                         ('x_bwb_ko_bottle', WT('c5b', '价格跑到'), dict(cap='可口可乐')),        # “价格跑到了价值前面”
                         ('coke_bottles', tl - 0.3, dict(z0=1.0, z1=1.08))], t0, t1, a=a)        # 引语卡时的照片
        with lowbox(cv, 900, 1300):
            kq = env(t, t0, tl + 0.1, 0.4, 0.35)
            cv.text('1998 · 可口可乐', CX, 960, 44, 'sans_med', col=CREAM, a=a * kq, shadow=0.8)
            cv.text('市盈率 ≈ 47 倍', CX, 1080, 76, 'serif_black', col=(1.0, 0.5, 0.45), a=a * kq * eo((t - WT('c5b', '47倍') + 0.1) / 0.5), shadow=0.8)
            cv.text('价格跑到了价值前面，却没有卖', CX, 1190, 40, 'serif_semi', col=CREAM, a=a * kq * eo((t - WT('c5b', '价格跑到') + 0.1) / 0.5), shadow=0.8)
        quote_card(cv, 'q2004', t, tl - 0.2, t1, cy=1130, en_size=38, cn_size=44, a=a, hz=(1415, 510, 840))
        source(cv, '资料：可口可乐 1998 年报；伯克希尔 2004 年致股东信', a)
    # ---- c5c：2024 年苹果：近 30 倍、近一半仓位 → 这一次，他卖了
    t0, t1 = win('c5c')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_i6s_unbox', t, t0, t1, a=a, src_t0=7.0, speed=1.0, cap='iPhone')
        with lowbox(cv, 900, 1400):
            cv.text('2024 · 苹果', CX, 950, 44, 'sans_med', col=CREAM, a=a, shadow=0.8)
            cv.text('市盈率接近 30 倍', CX, 1060, 64, 'serif_black', col=CREAM, a=a * eo((t - WT('c5c', '30倍') + 0.1) / 0.5), shadow=0.8)
            cv.text('占股票投资近一半', CX, 1150, 44, 'serif_semi', col=CREAM, a=a * eo((t - WT('c5c', '近一半') + 0.1) / 0.5), shadow=0.8)
            k = eo((t - WT('c5c', '他卖了') + 0.35) / 0.4)
            cv.text('这一次，他卖了', CX, 1290, 84, 'serif_black', gold=True, a=a * k, glow=0.35, shadow=0.8, scale=1.08 - 0.08 * k)
    # ---- c5d：段永平也在减持（H&H：约 6400 万股 → 约 2100 万股）
    t0, t1 = win('c5d')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with at(cv, (100, 360, 980, 1330), (380, 135, 1540, 885)):
            cv.text('比他更早重仓苹果的段永平，也在减持', CX, 400, 36, 'sans_med', col=CREAM, a=a)
            cv.text('H&H 持有的苹果（外界普遍认为由段永平管理）', CX, 460, 26, 'sans_light', col=GREY, a=a * eo((t - WT('c5d', '外界') + 0.1) / 0.5))
            duo(cv, t, ('2024 年 6 月底', HH_SH[0] / 1e4, '约6400万股', WT('c5d', '2024年') - 0.2),
                ('2026 年 9 月底', HH_SH[1] / 1e4, '约2100万股', WT('c5d', '2026年') - 0.2), a, base=1180, hmax=520, right_col=(1.0, 0.5, 0.45))
            k = eo((t - WT('c5d', '少了') + 0.3) / 0.5)
            cv.text('少了约三分之二', CX, 1300, 52, 'serif_black', col=(1.0, 0.5, 0.45), a=a * k, glow=0.2)
        source(cv, '资料：H&H International 13F 持仓报告（2024-06-30、2026-09-30）', a)
    # ---- c5d2：“水果”已经比较成熟了；卖出的钱买了美国短期国债
    t0, t1 = win('c5d2')
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'treasury', t, t0, t1, a=a, z0=1.04, z1=1.12, cap='美国财政部大楼 · 华盛顿')
        with lowbox(cv, 900, 1320):
            cv.text('2026 年 7 月 · 段永平', CX, 950, 34, 'sans_light', col=GREY, a=a, shadow=0.8)
            k = eo((t - WT('c5d2', '水果') + 0.1) / 0.5)
            cv.text('“水果”已经比较成熟了', CX, 1070, 72, 'serif_black', gold=True, a=a * k, glow=0.3, shadow=0.8)
            k2 = eo((t - WT('c5d2', '卖出的钱') + 0.1) / 0.5)
            chip(cv, '卖出的钱 → 美国短期国债', CX, 1220, 34, a * k2, col=GOLD)
        source(cv, '资料：澎湃新闻（2026-07-23）', a)
    # ---- c5e：2025 年最后一次以 CEO 身份主持股东大会：库克为伯克希尔赚的钱，比他还多
    t0, t1 = win('c5e')
    a = env(t, t0, t1, 0.5, 0.4)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'x_cook_roof', t, t0, t1, a=a, src_t0=1.0, speed=1.0, cap='蒂姆·库克 · Apple Park')
        with at(cv, (40, 895, 1040, 975), (990, 150, 1840, 240)):
            cv.text('2025 年 · 他以首席执行官身份主持的最后一次股东大会', CX, 935, 30, 'sans_light', col=GREY, a=a * eo((t - t0 - 0.3) / 0.5), shadow=0.8)
        quote_card(cv, 'q2025', t, WT('c5e', '说来') - 0.4, t1, cy=1205, en_size=28, cn_size=34, a=a, hz=(1415, 520, 840))
        source(cv, '资料：伯克希尔 2025 年股东大会', a)
    # ---- c5f–c5j：四条道理
    t0, t1 = S('c5f') - 0.3, S('c5k') + 0.1
    a = env(t, t0, t1, 0.5, 0.5)
    if a > 0:
        with at(cv, (100, 340, 1000, 1260), (330, 135, 1590, 885)):
            cv.text('这十年，留下了四条朴素的道理', CX, 400, 44, 'sans_med', col=CREAM, a=a * eo((t - t0) / 0.6), shadow=0.8)
            rules = [('c5g', '看得懂，才下重注'), ('c5h', '买股票，就是买生意'), ('c5i', '再好的生意，也要看价格'), ('c5j', '仓位和税，都要算进账里')]
            k0 = eo((t - WT('c5f', '四条') + 0.1) / 0.6)
            for k, (lid, txt) in enumerate(rules):
                y = 600 + k * 180
                kk = eo((t - S(lid) + 0.1) / 0.5)
                # 先亮出四个空位（编号 + 细线），讲到哪条再填哪条
                cv.text(f'0{k + 1}', 170, y, 56, 'oswald', col=GOLD, a=a * max(k0 * 0.35, kk), shadow=0.8)
                cv.line((250, y + 34), (250 + 560 * k0, y + 34), GOLD_D, a * k0 * 0.5 * (1 - kk), 2)
                if kk <= 0: continue
                cur = (t >= S(lid) - 0.1) and (k == 3 or t < S(rules[k + 1][0]) - 0.1)
                cv.text(txt, 250, y, 60 if cur else 54, 'serif_black', gold=cur, col=CREAM, a=a * kk * (1 if cur else 0.75), anchor='l',
                        glow=0.25 if cur else 0, shadow=0.8)
    # ---- c5k：比起有没有卖在最高点，更值得学的是：每一个决定，是否算得清、讲得通
    t0, t1 = win('c5k')
    a = env(t, t0, t1, 0.5, 0.5)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'v_dundee_drone', t, t0, t1, a=a, src_t0=30.0, cap='奥马哈邓迪街区航拍（巴菲特住了几十年的街区）')
        with lowbox(cv, 900, 1340):
            cv.text('卖错了没有？', CX, 950, 40, 'sans_med', col=GREY, a=a * eo((t - t0 - 0.2) / 0.5), shadow=0.8)
            cv.text('比起有没有卖在最高点', CX, 1040, 44, 'serif_semi', col=CREAM, a=a * eo((t - WT('c5k', '比起') + 0.1) / 0.5), shadow=0.8)
            k = eo((t - WT('c5k', '每一个决定') + 0.1) / 0.6)
            cv.text('每一个决定，在做出的那一刻', CX, 1140, 50, 'serif_black', col=CREAM, a=a * k, shadow=0.8)
            cv.text('算得清 · 讲得通', CX, 1265, 84, 'serif_black', gold=True, a=a * eo((t - WT('c5k', '算得清') + 0.1) / 0.5), glow=0.3, shadow=0.8)
    # ---- c5l：主题句
    t0, t1 = win('c5l')
    a = env(t, t0, t1, 0.6, 0.5)
    if a > 0:
        with winbox(cv):
            M.full(cv, 'apple_park_dusk', t, t0, t1, a=a, z0=1.04, z1=1.12, cap='Apple Park 黄昏航拍')
        with lowbox(cv, 900, 1360):
            k = eo((t - WT('c5l', '伟大的企业') + 0.1) / 0.7)
            cv.text('伟大的企业，值得长期陪伴', CX, 990, 56, 'serif_black', col=CREAM, a=a * k, shadow=0.9)
            k2 = eo((t - WT('c5l', '但没有') + 0.1) / 0.7)
            cv.text('但没有任何一只股票', CX, 1120, 56, 'serif_black', gold=True, a=a * k2, glow=0.25, shadow=0.9)
            cv.text('值得不计价格、不计仓位地拥有', CX, 1220, 50, 'serif_black', gold=True, a=a * eo((t - WT('c5l', '不计价格') + 0.1) / 0.7), glow=0.25, shadow=0.9)
    # ---- c5m：如今，他走了。他大举买下的苹果，截至 2026 年 9 月底，仍是伯克希尔的第一大持仓
    t0 = S('c5m') - 0.3; t1 = S('tease') - 0.1
    a = env(t, t0, t1, 0.7, 0.6)
    if a > 0:
        with at(cv, (160, 190, 920, 1090), LB):
            photo(cv, 'buffett_ku', t, t0, t1, CX, 640, 760, 900, z0=1.02, z1=1.08, mode='bw', fi=0.8, fo=0.6, focus=(0.55, 0.4))
        with at(cv, (40, 1110, 1040, 1420), RB):
            cv.text('1930 – 2026', CX, 1160, 52, 'oswald', col=GOLD_L, a=a * eo((t - t0 - 0.6) / 0.8), track=0.12)
            k = eo((t - WT('c5m', '他大举买下') + 0.1) / 0.6)
            cv.text('他大举买下的苹果', CX, 1250, 44, 'serif_semi', col=CREAM, a=a * k)
            k2 = eo((t - WT('c5m', '截至') + 0.1) / 0.6)
            cv.text('截至 2026 年 9 月底，仍是伯克希尔第一大持仓', CX, 1340, 34, 'sans_med', col=GOLD_L, a=a * k2)
        source(cv, '资料：伯克希尔公告（2026-12-01）；伯克希尔 13F（截至 2026-09-30）', a)
