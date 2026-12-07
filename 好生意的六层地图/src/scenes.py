"""全部分镜。每章一个函数 draw_<章>(f, t, K)，K 是本章时间信息：K.c('提示点') 取绝对时刻，K.hit / K.vo / K.end。

版式约定（1920×1080）：舞台 y 130–890；字幕 y≈978；底部进度条 y≈1050；左上章节标签；右上品牌角标。
镜头之间“先出后入”：shot(t, a, b) 在 b 之前 0.35 秒淡出完毕，下一个镜头从 b 开始淡入。
"""
import math
import numpy as np
from engine import *
from widgets import *


def shot(t, a, b, fi=0.45, fo=0.35):
    if t < a or t > b: return 0.0
    return eo((t - a) / fi) * eo((b - t) / fo)


def tx(f, s, x, y, size, col=WHITE, a=1.0, name='sans_black', anchor='c', glow=0.0, **kw):
    return f.text(s, x, y, size, col, a, name, anchor, glow, **kw)


def num(f, x, y, digits, unit, size, col, a=1.0, anchor='c', glow=0.5, ucol=None):
    """阿拉伯数字（Oswald）+ 中文单位"""
    return f.rich([(digits, col, 'num'), (unit, ucol or col, 'sans_black')], x, y, size, a, anchor, glow)


def fmt(v, dec=0):
    return ('{:,.%df}' % dec).format(v)


# ============================================================== 冷开场：六种命运
RING = [(330, 250), (1590, 250), (250, 560), (1670, 560), (330, 860), (1590, 860)]
FATE = [('bank', RED, '一年后破产'), ('candy', GOLD, '35 年赚回 13.5 亿'), ('camera', ORANGE, '倒在数码时代'),
        ('jar', VIOLET, '一次减值 154 亿'), ('bottle', C(255, 70, 70), '分红年年涨'), ('cart', CYAN, '靠会员卡赚钱')]


def draw_hook(f, t, K):
    c = K.c
    win = [('leh', 'see'), ('see', 'kod'), ('kod', 'kh'), ('kh', 'ko'), ('ko', 'co'), ('co', 'why')]
    # 环上的小图标（每段结束后飞过去）
    for i, (a, b) in enumerate(win):
        tb = c(b)
        if t < tb - 0.4: continue
        k = eio((t - (tb - 0.4)) / 0.7)
        ic, col, word = FATE[i]
        x0, y0, s0 = 700, 470, 120
        x1, y1 = RING[i]
        # 地图出现时，飞进中心石板堆
        km = eio((t - c('map') - i * 0.12) / 0.8)
        ys_target = 760 - [0, 2, 5, 4, 1, 3][i] * 82
        x2, y2 = 960 - 260, ys_target
        x = lerp(lerp(x0, x1, k), x2, km); y = lerp(lerp(y0, y1, k), y2, km)
        s = lerp(lerp(s0, 48, k), 30, km)
        aa = 1.0 if k >= 1 else 0.55 + 0.45 * k
        ICONS[ic](f, x, y, s, col, aa * (1 - 0.0 * km), 3)
        if k > 0.6 and km < 0.5:
            wy = y + s + 38
            tx(f, word, x, wy, 30, col, (k - 0.6) / 0.4 * (1 - km * 2) * env(t, 0, c('map') + 0.6, 0.1, 0.5), 'sans_bold')
    # ---- 1 雷曼
    a = shot(t, c('leh') - 0.6, c('see'))
    if a:
        red = ramp(t, c('leh2'), 0.15)
        sh = (math.sin(t * 90) * 8 * env(t, c('leh2'), c('leh2') + 0.5, 0.02, 0.4))
        ic = mix(GOLD, RED, red)
        if t < c('see') - 0.4:
            icon_bank(f, 700 + sh, 470, 120, ic, a, 4)
        tx(f, '2007 · 创纪录净利润', 1040, 380, 36, GREY, a, 'sans_bold', 'l')
        v = counter(t, c('leh') + 0.6, 2.4, 0, 42)
        num(f, 1040, 490, '%d' % round(v), ' 亿美元', 120, mix(GOLD, mix(GOLD, RED, 0.6), red), a * (1 - 0.55 * red), 'l', 0.6)
        stamp(f, t, c('leh2') + 0.25, '一年后 · 破产', 1270, 600, 52, RED, t1=c('see') - 0.1)
    # ---- 2 糖果
    a = shot(t, c('see'), c('kod'))
    if a:
        if t < c('kod') - 0.4: icon_candy(f, 700, 480, 115, GOLD, a, 4)
        k1 = eo((t - c('see') - 0.4) / 0.8); k2 = eo((t - c('see2') - 0.1) / 1.6)
        base = 700
        f.box(1060, base - 12 * k1, 1140, base, CYAN, a * 0.9, 'add', glow=0.6)
        tx(f, '追加投入', 1100, base + 42, 30, CYAN, a * k1, 'sans_bold')
        num(f, 1100, base - 12 * k1 - 40, '3200', '万', 44, CYAN, a * k1)
        hh = 420 * k2
        f.box(1260, base - hh, 1340, base, GOLD, a * 0.9, 'add', glow=0.8)
        tx(f, '累计赚回', 1300, base + 42, 30, GOLD, a * k2, 'sans_bold')
        num(f, 1300, base - hh - 46, '13.5', '亿', 64, GOLD, a * k2, glow=0.7)
    # ---- 3 相机
    a = shot(t, c('kod'), c('kh'))
    if a:
        dis = ramp(t, c('kod2'), 1.2)
        if t < c('kh') - 0.4:
            icon_camera(f, 700, 470, 120, mix(ORANGE, RED, dis), a * (1 - 0.6 * dis), 4)
            if dis > 0:
                rng = np.random.default_rng(4)
                for j in range(70):
                    px, py = 700 + rng.uniform(-120, 120), 470 + rng.uniform(-90, 80)
                    dy = dis * rng.uniform(60, 260)
                    f.box(px, py + dy, px + 9, py + dy + 9, ORANGE, a * (1 - dis) * 0.9)
        tx(f, '1975', 1040, 400, 120, ORANGE, a, 'num', 'l', glow=0.5)
        tx(f, '发明数码相机', 1040, 520, 54, WHITE, a, 'sans_black', 'l')
        tx(f, '却倒在了数码时代', 1040, 620, 54, RED, a * dis, 'sans_black', 'l', glow=0.4)
    # ---- 4 剪刀
    a = shot(t, c('kh'), c('ko'))
    if a:
        cut = ramp(t, c('kh') + 0.5, 1.4)
        for j in range(4):
            hgt = (300 - j * 40) * (1 - 0.55 * cut * (1 if j % 2 == 0 else 0.7))
            x0 = 560 + j * 70
            f.box(x0, 660 - hgt, x0 + 46, 660, VIOLET, a * 0.75, 'add', glow=0.4)
        if t < c('ko') - 0.4:
            icon_scissors(f, 820, 330 + 260 * cut, 70, WHITE, a, 4, 0.15 + 0.3 * abs(math.sin(t * 9)))
        tx(f, '成本 砍到极致', 1040, 400, 50, VIOLET, a, 'sans_black', 'l')
        k2 = ramp(t, c('kh2'), 0.25)
        num(f, 1040, 540, '−154', ' 亿美元', 110, RED, a * k2, 'l', 0.7)
        tx(f, '一次减值', 1040, 640, 40, RED, a * k2, 'sans_bold', 'l')
    # ---- 5 汽水
    a = shot(t, c('ko'), c('co'))
    if a:
        if t < c('co') - 0.4: icon_bottle(f, 700, 480, 130, C(255, 70, 70), a, 4)
        tx(f, '一百多年的糖水', 1040, 380, 52, WHITE, a, 'sans_black', 'l')
        for j in range(5):
            kj = ramp(t, c('ko') + 1.0 + j * 0.35, 0.4)
            hj = 60 + j * 45
            f.box(1050 + j * 62, 700 - hj * kj, 1090 + j * 62, 700, GOLD, a * 0.85, 'add', glow=0.5)
        tx(f, '分红 年年都在涨', 1040, 760, 40, GOLD, a * ramp(t, c('ko') + 2.0), 'sans_bold', 'l')
    # ---- 6 超市
    a = shot(t, c('co'), c('why'))
    if a:
        if t < c('why') - 0.4:
            icon_cart(f, 700, 480, 120, CYAN, a, 4)
        tx(f, '商品几乎不赚钱', 1040, 400, 52, WHITE, a, 'sans_black', 'l')
        k = ramp(t, c('co') + 1.6, 0.6)
        icon_card(f, 1120, 560, 60 * (0.6 + 0.4 * k), CYAN, a * k, 4)
        tx(f, '靠一张会员卡赚钱', 1040, 680, 48, CYAN, a * k, 'sans_black', 'l', glow=0.4)
    # ---- 问题
    a = shot(t, c('why'), c('map') + 0.4)
    if a:
        tx(f, '同样是赚钱的公司', 960, 470, 64, WHITE, a, 'serif_black')
        tx(f, '命运为什么天差地别？', 960, 575, 78, GOLD, a * ramp(t, c('why') + 0.7), 'serif_black', glow=0.5, gold=True)
    # ---- 地图
    a = shot(t, c('map') + 0.3, K.next - 0.1, 0.6, 0.25)
    if a:
        ap = [c('map') + 0.4 + i * 0.25 for i in range(6)]
        stack(f, t, 960 - 260, 760, 300, 82, ap, lit=[env(t, ap[i], ap[i] + 9, 0.3, 1) * 0.6 for i in range(6)], a=a,
              labels=False)
        k = ramp(t, c('map') + 1.8, 0.8)
        tx(f, '六层', 1080, 470, 120, GOLD, a * k, 'serif_black', 'l', glow=0.6, gold=True)
        tx(f, '一张看生意的地图', 1080, 600, 50, WHITE, a * k, 'serif_black', 'l')


# ============================================================== 片名 + 一个公式
def draw_title(f, t, T0, T1):
    a = env(t, T0, T1, 0.05, 0.6)
    if not a: return
    k = eo((t - T0) / 0.9)
    sc = 1.25 - 0.25 * k
    tx(f, '好生意的六层地图', 960, 470, int(132 * sc), GOLD, a, 'serif_black', glow=0.9, gold=True)
    kk = ramp(t, T0 + 0.7, 0.8)
    tx(f, '企业盈利能力评估框架', 960, 625, 50, WHITE, a * kk, 'serif_med', track=0.25)
    tx(f, '六家公司 · 六种命运', 960, 705, 38, GOLD, a * ramp(t, T0 + 1.2, 0.8), 'sans_bold', track=0.3)
    f.line((960 - 420 * kk, 560), (960 + 420 * kk, 560), GOLD, a * 0.7, 2)


def draw_core(f, t, K):
    c = K.c
    T0 = K.hit
    draw_title(f, t, T0, T0 + 4.9)
    # A：值多少钱
    a = shot(t, T0 + 5.0, c('f0'))
    if a:
        tx(f, '一家企业值多少钱？', 960, 300, 64, WHITE, a, 'serif_black')
        k1 = ramp(t, c('c0') + 2.2, 0.5)
        w = tx(f, '不看  今天赚多少', 960, 430, 56, GREY, a, 'sans_black')
        f.line((960 - w / 2 - 10, 432), (960 - w / 2 - 10 + (w + 20) * k1, 432), RED, a, 5)
        k2 = ramp(t, c('c1'), 0.6)
        f.rich([('看  ', WHITE, 'sans_black'), ('多高的回报', GOLD, 'sans_black'), (' × ', WHITE, 'sans_black'), ('多长的时间', CYAN, 'sans_black')],
               960, 560, 60, a * k2, glow=0.4)
        k3 = ramp(t, c('c2'), 0.6)
        tx(f, '持续赚到 超过资本成本 的那部分钱', 960, 680, 48, GOLD2, a * k3, 'sans_bold', glow=0.3)
    # B：公式
    a = shot(t, c('f0'), c('q0'))
    if a:
        k = ramp(t, c('f1'), 0.6)
        parts = [('经济利润', GOLD), (' = ( ', WHITE), ('ROIC', GREEN), (' − ', WHITE), ('WACC', RED), (' ) × ', WHITE), ('投入资本', CYAN)]
        f.rich([(p, col, 'sans_black') for p, col in parts], 960, 230, 64, a * k, glow=0.35)
        tx(f, '投入资本回报率', 960 - 5, 300, 28, GREEN, a * k * 0.9, 'sans_bold')
        tx(f, '资本成本', 1150, 300, 28, RED, a * k * 0.9, 'sans_bold')
        # 未来各年经济利润（柱）→ 折现 → 加总
        k3 = ramp(t, c('f3'), 0.4)
        base = 640
        for i in range(10):
            ki = ramp(t, c('f3') + i * 0.12, 0.4)
            v = 190 * math.exp(-i * 0.09)
            disc = ramp(t, c('f3') + 1.6, 1.0)
            pv = v * (1 / 1.09 ** (i + 1)) ** (1.0)
            hgt = lerp(v, pv, disc) * ki
            x0 = 520 + i * 74
            f.box(x0, base - hgt, x0 + 50, base, mix(GOLD, CYAN, disc * 0.5), a * 0.85, 'add', glow=0.4)
            if ki > 0.5: tx(f, '%d' % (i + 1), x0 + 25, base + 30, 28, GREY, a * k3, 'num')
        tx(f, '未来第 N 年', 1330, base + 30, 28, GREY, a * k3, 'sans_bold', 'l')
        dk = ramp(t, c('f3') + 1.6, 0.6)
        tx(f, '折现到今天', 1330, 430, 34, CYAN, a * dk, 'sans_bold', 'l')
        sk = ramp(t, c('f3') + 2.6, 0.6)
        tx(f, 'Σ', 1400, 540, 110, GOLD, a * sk, 'serif_black', glow=0.7)
        k4 = ramp(t, c('f4'), 0.6)
        parts = [('每股内在价值', GOLD), (' = ( ', WHITE), ('投入资本', CYAN), (' + ', WHITE), ('Σ 经济利润现值', GOLD), (' ) ÷ ', WHITE), ('股数', WHITE)]
        f.rich([(p, col, 'sans_black') for p, col in parts], 960, 790, 54, a * k4, glow=0.45)
    # C：六个问题 → 六层
    a = shot(t, c('q0'), K.next - 0.05, 0.5, 0.3)
    if a:
        ap = [c('q%d' % (i + 1)) for i in range(6)]
        lit = [env(t, ap[i], (ap[i + 1] if i < 5 else c('go')) + 0.2, 0.2, 0.5) + 0.35 * ramp(t, c('go'), 0.6) for i in range(6)]
        ys = stack(f, t, 520, 800, 400, 104, ap, lit, a, labels=False)
        for i in range(6):
            ki = ramp(t, ap[i], 0.5)
            if ki <= 0: continue
            L = LAYERS[i]
            y = ys[i]
            tx(f, L['n'], 800, y, 30, L['col'], a * ki, 'sans_bold', 'l')
            tx(f, L['name'], 910, y, 36, WHITE, a * ki, 'sans_black', 'l')
            tx(f, L['q'], 1130, y, 34, GREY, a * ki * (1 - ramp(t, c('go') + 0.6, 0.5)), 'sans_bold', 'l')
            kc = ramp(t, c('go') + 1.2 + i * 0.2, 0.5)
            if kc > 0:
                ICONS[L['icon']](f, 1160 + (1 - kc) * 40, y, 22, L['col'], a * kc, 2)
                tx(f, L['co'], 1210 + (1 - kc) * 40, y, 40, L['col'], a * kc, 'serif_black', 'l', glow=0.45)
        tx(f, '六个问题 · 六层', 520, 190, 44, GOLD, a * ramp(t, c('q0'), 0.5), 'serif_black', gold=True, glow=0.4)


# ============================================================== 章节卡（每层开场，落在重拍上）
def draw_card(f, t, K, li, end):
    a = env(t, K.hit, end, 0.04, 0.45)
    if not a: return
    L = LAYERS[li]
    k = eo((t - K.hit) / 0.7)
    ap = [K.hit - 0.5 + 0.06 * i for i in range(6)]
    lit = [1.0 if i == li else 0.12 for i in range(6)]
    fade = [1.0 if i == li else 0.45 for i in range(6)]
    stack(f, t, 560, 760 + (li - 2.5) * 20, 380, 92, ap, lit, a, labels=False, fade=fade)
    tx(f, '%02d' % (li + 1), 1000 - (1 - k) * 60, 380, 240, L['col'], a * 0.9, 'num', 'l', glow=0.8)
    tx(f, L['n'], 1300, 330, 44, L['col'], a * k, 'sans_bold', 'l')
    tx(f, L['name'], 1300, 420, 92, WHITE, a * k, 'serif_black', 'l', glow=0.3)
    kc = ramp(t, K.hit + 0.5, 0.6)
    ICONS[L['icon']](f, 1030, 610, 42, L['col'], a * kc, 3)
    tx(f, L['co'], 1100, 610, 64, L['col'], a * kc, 'serif_black', 'l', glow=0.5)
    tx(f, L['q'], 1000, 720, 46, GREY, a * ramp(t, K.hit + 0.9, 0.6), 'sans_bold', 'l')


# ============================================================== 第一层 雷曼
def draw_L0(f, t, K):
    c = K.c
    draw_card(f, t, K, 0, c('a') - 0.05)
    # 1 雷曼与纪录利润
    a = shot(t, c('a'), c('lev'))
    if a:
        icon_bank(f, 560, 480, 150, GOLD, a, 4)
        tx(f, '雷曼兄弟', 900, 330, 92, WHITE, a, 'serif_black', 'l', glow=0.2)
        w = tx(f, 'LEHMAN BROTHERS', 900, 420, 36, GREY, a, 'corm', 'l', track=0.15)
        tx(f, '· 1850 年创立', 900 + w + 16, 420, 32, GREY, a, 'sans_bold', 'l')
        kb = ramp(t, c('b'), 0.5)
        tx(f, '2007 年 净利润', 900, 530, 38, GREY, a * kb, 'sans_bold', 'l')
        v = counter(t, c('b') + 0.3, 2.0, 0, 42)
        num(f, 900, 640, '%d' % round(v), ' 亿美元', 110, GOLD, a * kb, 'l', 0.6)
        stamp(f, t, c('b') + 2.4, '创纪录', 1500, 640, 40, GOLD, t1=c('lev') - 0.3)
    # 2 杠杆塔
    a = shot(t, c('lev'), c('fall'))
    if a:
        X0, X1, base, sl = 560, 900, 840, 17.0
        ke = ramp(t, c('lev'), 0.5)
        dead = ramp(t, c('thin') + 2.2, 0.6)
        eq_col = mix(GOLD, RED, dead)
        f.box(X0, base - sl * ke, X1, base, eq_col, a * (1 - dead * 0.85), 'add', glow=0.8)
        tx(f, '股东权益  1', X1 + 30, base - 9, 32, eq_col, a * ke * (1 - dead), 'sans_bold', 'l')
        n = 31
        drop = ramp(t, c('thin') + 0.6, 1.4)
        for i in range(n):
            ki = ramp(t, c('lev') + 0.5 + i * 0.07, 0.3)
            if ki <= 0: continue
            hh = sl * (0.7 if i == n - 1 else 1.0)
            y1 = base - sl - i * sl
            top = i >= n - 2
            col = mix(BLUE, RED, ramp(t, c('thin'), 0.3) if top else 0)
            dy = (-drop * 60 + drop * drop * 260 if top else 0)
            dx = (drop * 260 if top else 0)
            f.box(X0 + 6 + dx, y1 - hh + 2 + dy, X1 - 6 + dx, y1 + dy, col, a * ki * (1 - drop if top else 1) * 0.8, 'add', glow=0.25)
        tx(f, '资产  30.7', X1 + 30, base - sl - 30 * sl, 32, BLUE, a * ramp(t, c('lev') + 2.6, 0.5), 'sans_bold', 'l')
        kl = ramp(t, c('lev2'), 0.4)
        tx(f, '杠杆率', 1350, 330, 44, GREY, a * kl, 'sans_bold', 'l')
        tx(f, '30.7×', 1350, 450, 150, mix(GOLD, RED, ramp(t, c('thin'), 0.5)), a * kl, 'num', 'l', glow=0.7)
        kt = ramp(t, c('thin'), 0.5)
        tx(f, '资产只跌 3.3%', 1350, 600, 50, RED, a * kt, 'sans_black', 'l')
        tx(f, '股东的钱 → 0', 1350, 690, 64, RED, a * ramp(t, c('thin') + 2.2, 0.4), 'sans_black', 'l', glow=0.5)
    # 3 下跌与破产
    a = shot(t, c('fall'), c('peak'))
    if a:
        kf = ramp(t, c('fall'), 3.5)
        pts = []
        for i in range(60):
            x = 200 + i * 12.5
            if i / 59 > kf: break
            y = 300 + 40 * math.sin(i * 0.5) * 0.3 + (i / 59) ** 2.2 * 330 + 10 * math.sin(i * 1.7)
            pts.append((x, y))
        if len(pts) > 1:
            f.poly(pts, RED, a, 4)
            f.disc(pts[-1], 8, RED, a, glow=1.0)
        tx(f, '2008 · 房价下跌 · 抵押资产缩水', 200, 220, 36, GREY, a * ramp(t, c('fall'), 0.5), 'sans_bold', 'l')
        stamp(f, t, c('bk'), '破产', 1360, 400, 110, RED, ang=-0.1, t1=c('peak'))
        kb = ramp(t, c('bk') + 0.6, 0.5)
        tx(f, '2008 年 9 月 15 日', 1360, 580, 44, WHITE, a * kb, 'sans_bold')
        k2 = ramp(t, c('bk2'), 0.5)
        num(f, 1360, 670, '6390', ' 亿美元资产', 54, RED, a * k2)
        tx(f, '美国历史上最大的破产案', 1360, 750, 40, GREY, a * k2, 'sans_bold')
    # 4 利润最高 = 风险最大
    a = shot(t, c('peak'), c('mq'))
    if a:
        tx(f, '利润最高的那一年', 960, 400, 72, GOLD, a, 'serif_black', glow=0.4, gold=True)
        tx(f, '恰恰是风险最大的那一年', 960, 540, 72, RED, a * ramp(t, c('peak') + 1.2, 0.5), 'serif_black', glow=0.4)
    # 5 芒格
    quote(f, t, c('mq'), c('veto'), ['我只想知道我会死在哪里，', '这样我就永远不去那儿。'], '查理·芒格', RED, 470, 52)
    # 6 一票否决
    a = shot(t, c('veto'), K.next - 0.05)
    if a:
        z = ramp(t, c('veto') + 3.0, 0.25)
        for i in range(8):
            ki = ramp(t, c('veto') + i * 0.15, 0.4)
            hgt = (90 + i * 32) * ki * (1 - z)
            x0 = 420 + i * 90
            f.box(x0, 700 - hgt, x0 + 60, 700, GOLD, a * 0.85, 'add', glow=0.5)
        tx(f, '前面赚得再多', 760, 780, 40, GREY, a, 'sans_bold')
        stamp(f, t, c('veto') + 3.0, '× 0', 1360, 560, 120, RED, ang=0.0, name='num', t1=K.next)
        tx(f, '生存 · 一票否决', 1360, 760, 52, RED, a * ramp(t, c('veto') + 3.3, 0.4), 'sans_black', glow=0.4)
        kn = ramp(t, c('next') + 1.8, 0.5)
        tx(f, '钱，到底从哪里来？', 960, 300, 64, GOLD, a * kn, 'serif_black', glow=0.5, gold=True)


# ============================================================== 第二层 可口可乐
def draw_L1(f, t, K):
    c = K.c
    draw_card(f, t, K, 1, c('stick') - 0.05)
    # 1 价值杆
    a = shot(t, c('stick'), c('ko'))
    if a:
        X0, X1, Yt, Yb = 520, 640, 190, 820
        k = ramp(t, c('stick'), 0.8)
        f.rect(X0, Yb - (Yb - Yt) * k, X1, Yb, WHITE, a * 0.7, 2)
        kw = ramp(t, c('wtp'), 0.5)
        f.line((X0 - 30, Yt), (X1 + 30, Yt), GREEN, a * kw, 4)
        tx(f, '客户最多愿意付的价钱', X1 + 50, Yt, 36, GREEN, a * kw, 'sans_bold', 'l')
        kc = ramp(t, c('cost'), 0.5)
        f.line((X0 - 30, Yb), (X1 + 30, Yb), GREY, a * kc, 4)
        tx(f, '成本', X1 + 50, Yb, 36, GREY, a * kc, 'sans_bold', 'l')
        kp = ramp(t, c('cut'), 0.5)
        Yp = 470
        f.line((X0 - 50 * kp, Yp), (X1 + 50 * kp, Yp), WHITE, a * kp, 5)
        tx(f, '价格', X1 + 50, Yp, 36, WHITE, a * kp, 'sans_bold', 'l')
        ks = ramp(t, c('cs'), 0.5)
        f.box(X0 + 4, Yt + 4, X1 - 4, Yp - 4, CYAN, a * ks * 0.35, 'add', glow=0.3)
        tx(f, '归客户', X0 - 40, (Yt + Yp) / 2, 40, CYAN, a * ks, 'sans_black', 'r')
        kf = ramp(t, c('fp'), 0.5)
        f.box(X0 + 4, Yp + 4, X1 - 4, Yb - 4, GOLD, a * kf * 0.55, 'add', glow=0.6)
        tx(f, '企业利润', X0 - 40, (Yp + Yb) / 2, 40, GOLD, a * kf, 'sans_black', 'r')
        ka = ramp(t, c('av'), 0.6)
        tx(f, '利润 ≤ 附加值', 1300, 430, 64, GOLD, a * ka, 'serif_black', 'l', glow=0.4, gold=True)
        km = ramp(t, c('moat'), 0.8)
        if km:
            for j in range(3):
                r = 330 + j * 22 + 6 * math.sin(t * 2 + j)
                f.arc((580, 640), r * km, math.pi * 1.05, math.pi * 1.95, CYAN, a * (0.6 - j * 0.15), 3)
            tx(f, '守住附加值的，就是护城河', 1300, 560, 44, CYAN, a * km, 'sans_black', 'l', glow=0.3)
    # 2 可口可乐：买入
    a = shot(t, c('ko'), c('brand'))
    if a:
        icon_bottle(f, 560, 480, 170, C(255, 60, 70), a, 5)
        tx(f, '可口可乐', 900, 340, 100, C(255, 70, 80), a, 'serif_black', 'l', glow=0.5)
        kb = ramp(t, c('buy'), 0.5)
        tx(f, '1988 — 1994', 900, 470, 64, WHITE, a * kb, 'num', 'l')
        num(f, 900, 570, '13', ' 亿美元', 70, GOLD, a * ramp(t, c('buy') + 1.5, 0.5), 'l')
        num(f, 900, 680, '4', ' 亿股', 70, GOLD, a * ramp(t, c('buy') + 3.0, 0.5), 'l')
        tx(f, '累计投入', 1310, 570, 32, GREY, a * ramp(t, c('buy') + 1.5, 0.5), 'sans_bold', 'l')
    # 3 品牌 + 祈祷会测试
    a = shot(t, c('brand'), c('div'))
    if a:
        kb = ramp(t, c('brand'), 0.5)
        tx(f, '配方可以模仿', 620, 300, 56, GREY, a * kb, 'sans_black')
        tx(f, '名字抢不走', 1300, 300, 56, C(255, 80, 90), a * ramp(t, c('brand') + 1.4, 0.5), 'sans_black', glow=0.4)
        quote(f, t, c('pray'), c('div'), ['涨价之前还得先开个祈祷会，', '那就是门糟糕的生意。'], '巴菲特（2010 年）', GOLD, 600, 48)
    # 4 分红
    a = shot(t, c('div'), c('cyc'))
    if a:
        base = 760
        k1 = ramp(t, c('div'), 0.6)
        h1 = 520 * 0.75 / 7.04 * k1
        f.box(560, base - h1, 700, base, GOLD, a * 0.85, 'add', glow=0.6)
        tx(f, '1994', 630, base + 40, 40, GREY, a, 'num')
        num(f, 630, base - h1 - 40, '7500', '万', 48, GOLD, a * k1)
        k2 = ramp(t, c('div2'), 1.0)
        h2 = 520 * k2
        f.box(1060, base - h2, 1200, base, GOLD, a * 0.95, 'add', glow=0.9)
        tx(f, '2022', 1130, base + 40, 40, GREY, a, 'num')
        num(f, 1130, base - h2 - 44, '7.04', '亿', 64, GOLD, a * k2, glow=0.7)
        kp = ramp(t, c('div2') + 1.2, 1.2)
        pts = [(700 + (1060 - 700) * u, base - h1 - (h2 - h1) * (u ** 1.6)) for u in np.linspace(0, kp, 30)]
        if kp > 0.02: f.poly(pts, GOLD2, a * 0.8, 3)
        tx(f, '伯克希尔每年收到的分红', 1320, 300, 36, GREY, a * k1, 'sans_bold', 'l')
        tx(f, '年年都在涨', 1320, 380, 48, GOLD, a * ramp(t, c('div2') + 1.5, 0.5), 'sans_black', 'l', glow=0.4)
        ks = ramp(t, c('same'), 0.6)
        f.line((540, base + 90), (540 + 700 * ks, base + 90), CYAN, a * 0.8, 3)
        tx(f, '买入成本 13 亿美元 · 一分没变', 1320, 520, 36, CYAN, a * ks, 'sans_bold', 'l')
    # 5 周期陷阱
    a = shot(t, c('cyc'), K.next - 0.05)
    if a:
        k = ramp(t, c('cyc'), 2.0)
        pts = []
        for i in range(90):
            u = i / 89
            if u > k: break
            pts.append((300 + u * 1320, 560 - 150 * math.sin(u * 2 * math.pi * 1.5 - 0.6)))
        f.line((300, 560), (1620, 560), GREY, a * 0.6, 2)
        tx(f, '资本成本', 300, 600, 30, GREY, a, 'sans_bold', 'l')
        if len(pts) > 1: f.poly(pts, ORANGE, a, 4)
        pk = (300 + 1320 * (0.5 / 1.5 + 0.6 / (3 * math.pi)), 410)
        kpk = ramp(t, c('cyc') + 3.0, 0.5)
        f.circle(pk, 40, RED, a * kpk, 3)
        tx(f, '周期顶点 ≠ 护城河', pk[0], 310, 56, RED, a * kpk, 'sans_black', glow=0.4)
        kn = ramp(t, c('next') + 1.8, 0.5)
        tx(f, '保住它，要花多少钱？', 960, 800, 60, GOLD, a * kn, 'serif_black', glow=0.5, gold=True)


# ============================================================== 第三层 喜诗糖果
def draw_L2(f, t, K):
    c = K.c
    draw_card(f, t, K, 2, c('t') + 0.4)
    # 1 买入 + 利润
    a = shot(t, c('t') + 0.4, c('inv'))
    if a:
        icon_candy(f, 480, 470, 130, ORANGE, a, 4)
        tx(f, '喜诗糖果', 760, 300, 88, WHITE, a, 'serif_black', 'l', glow=0.2)
        tx(f, '1972 年 · 2500 万美元买下', 760, 400, 40, ORANGE, a, 'sans_bold', 'l')
        base = 800
        k0 = ramp(t, c('p0'), 0.5)
        f.box(800, base - 16 * k0, 940, base, ORANGE, a * 0.85, 'add', glow=0.5)
        tx(f, '1972', 870, base + 38, 36, GREY, a * k0, 'num')
        tx(f, '< 500 万', 870, base - 62, 44, ORANGE, a * k0, 'sans_black')
        k1 = ramp(t, c('p1'), 1.0)
        f.box(1200, base - 262 * k1, 1340, base, GOLD, a * 0.9, 'add', glow=0.7)
        tx(f, '2007', 1270, base + 38, 36, GREY, a * k1, 'num')
        num(f, 1270, base - 262 * k1 - 50, '8200', '万', 56, GOLD, a * k1)
        tx(f, '税前利润', 1500, 640, 36, GREY, a * k0, 'sans_bold', 'l')
    # 2 3200 万 vs 13.5 亿：点阵
    a = shot(t, c('inv'), c('why'))
    if a:
        cols, rows, dx = 54, 25, 20
        x0, y0 = 960 - cols * dx / 2, 280
        nshow = int(1350 * eo((t - c('sum')) / 2.2)) if t > c('sum') else 0
        k32 = ramp(t, c('inv'), 0.8)
        for i in range(1350):
            r, q = divmod(i, cols)
            x, y = x0 + q * dx, y0 + r * dx
            if i < 32:
                if k32 > i / 32: f.box(x, y, x + 13, y + 13, CYAN, a, 'add', glow=0.8)
            elif i < nshow:
                f.box(x, y, x + 13, y + 13, GOLD, a * 0.85, 'add', glow=0.35)
        tx(f, '再投入 3200 万美元', 600, 200, 44, CYAN, a * k32, 'sans_black')
        ks = ramp(t, c('sum'), 0.4)
        f.rich([('累计税前利润 ', GOLD, 'sans_black'), ('13.5', GOLD, 'num'), (' 亿美元', GOLD, 'sans_black')], 1320, 200, 48, a * ks, glow=0.5)
        tx(f, '每个方块 = 100 万美元', 960, 820, 30, GREY, a * ks, 'sans_bold')
    # 3 所有者盈余
    a = shot(t, c('why'), c('heavy'))
    if a:
        tx(f, '守住竞争力，几乎不花钱', 960, 280, 60, ORANGE, a, 'serif_black', glow=0.3)
        ko = ramp(t, c('oe'), 0.5)
        tx(f, '所有者盈余', 960, 420, 80, GOLD, a * ko, 'serif_black', glow=0.6, gold=True)
        items = [('报表利润', WHITE, 'oe1'), ('+  折旧摊销', GREEN, 'oe2'), ('−  维持竞争力必须的资本开支', RED, 'oe3')]
        for i, (s, col, q) in enumerate(items):
            ki = ramp(t, c(q), 0.5)
            tx(f, s, 960, 560 + i * 90 - (1 - ki) * 20, 52, col, a * ki, 'sans_black')
    # 4 薄削 vs 厚削
    a = shot(t, c('heavy'), c('flow'))
    if a:
        base = 820
        for j, (name, shave, col) in enumerate([('喜诗糖果', 0.06, ORANGE), ('重资产公司', 0.62, GREY)]):
            x0 = 520 + j * 600
            k = ramp(t, c('heavy') + j * 0.3, 0.6)
            H0 = 460 * k
            ksv = ramp(t, c('heavy') + 1.8, 1.0)
            keep = H0 * (1 - shave * ksv)
            f.box(x0, base - keep, x0 + 260, base, GOLD if j == 0 else mix(GOLD, GREY, 0.5), a * 0.85, 'add', glow=0.5)
            if ksv > 0:
                f.box(x0, base - H0, x0 + 260, base - keep, RED, a * 0.55 * ksv, 'add', glow=0.3)
            tx(f, name, x0 + 130, base + 44, 44, col, a * k, 'sans_black')
            if ksv > 0.3:
                tx(f, '维持开支', x0 + 300, base - (H0 + keep) / 2, 32, RED, a * ksv, 'sans_bold', 'l')
        tx(f, '报表利润一样厚', 960, 230, 44, GREY, a, 'sans_bold')
        tx(f, '真正落进股东口袋的，差得很远', 960, 300, 50, WHITE, a * ramp(t, c('gap'), 0.5), 'sans_black', glow=0.3)
    # 5 钱流向别处
    a = shot(t, c('flow'), K.next - 0.05)
    if a:
        icon_candy(f, 420, 520, 80, ORANGE, a, 3)
        tx(f, '喜诗', 420, 640, 40, ORANGE, a, 'sans_black')
        kh = ramp(t, c('flow') + 0.8, 0.6)
        f.circle((960, 520), 90, GOLD, a * kh, 4)
        tx(f, '巴菲特', 960, 520, 44, GOLD, a * kh, 'serif_black', glow=0.4)
        for i in range(3):
            ang = -0.8 + i * 0.8
            ex, ey = 960 + 470 * math.cos(ang), 520 + 260 * math.sin(ang)
            ke = ramp(t, c('flow') + 1.6 + i * 0.3, 0.6)
            f.line((1060, 520), (1060 + (ex - 1060) * ke, 520 + (ey - 520) * ke), GOLD, a * 0.7, 3)
            f.circle((ex, ey), 34 * ke, GOLD2, a * ke, 3)
        tx(f, '别的好生意', 1500, 820, 36, GOLD2, a * ramp(t, c('flow') + 2.2, 0.5), 'sans_bold')
        # 金币流
        for j in range(14):
            u = ((t - c('flow')) * 0.7 + j / 14) % 1
            if t < c('flow') + 0.3: break
            x = 500 + u * 360; y = 520 - 60 * math.sin(u * math.pi)
            f.disc((x, y), 7, GOLD, a * 0.9, glow=0.8)
        kn = ramp(t, c('next') + 0.6, 0.5)
        tx(f, '如果钱能留在自己的生意里呢？', 960, 260, 56, GOLD, a * kn, 'serif_black', glow=0.5, gold=True)


# ============================================================== 第四层 Costco
def draw_L3(f, t, K):
    c = K.c
    draw_card(f, t, K, 3, c('q') - 0.05)
    quote(f, t, c('q'), c('co'), ['最值得拥有的生意，', '能在很长时间里，', '把大笔新增资本以很高的回报投出去。'], '巴菲特（1992 年致股东信）', CYAN, 480, 48)
    # 1 Costco：会员费
    a = shot(t, c('co'), c('loop'))
    if a:
        icon_cart(f, 440, 360, 110, CYAN, a, 4)
        tx(f, 'Costco', 640, 330, 96, CYAN, a, 'num', 'l', glow=0.5)
        tx(f, '芒格任董事 1997—2023', 640, 420, 34, GREY, a, 'sans_bold', 'l')
        kt = ramp(t, c('thin'), 0.5)
        tx(f, '商品几乎按成本卖', 360, 560, 48, WHITE, a * kt, 'sans_black', 'l')
        tx(f, '利润的大头 → 会员费', 360, 650, 48, CYAN, a * ramp(t, c('fee'), 0.5), 'sans_black', 'l', glow=0.3)
        # 环形：会员费占净利润
        kf = ramp(t, c('fee2'), 0.6)
        cx, cy, R = 1390, 590, 190
        f.arc((cx, cy), R, -math.pi / 2, 1.5 * math.pi, GREY, a * 0.4 * kf, 26, 90)
        kn = ramp(t, c('ni'), 1.4)
        frac = 5.323 / 8.099
        if kn > 0:
            f.arc((cx, cy), R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac * kn, CYAN, a, 26, 90)
        num(f, cx, cy - 30, '53', ' 亿美元', 56, CYAN, a * kf)
        tx(f, '会员费 · 2025 财年', cx, cy + 40, 30, GREY, a * kf, 'sans_bold')
        tx(f, '≈ 净利润 81 亿的 2/3', cx, cy + R + 60, 40, GOLD, a * ramp(t, c('ni') + 0.6, 0.5), 'sans_black', glow=0.3)
    # 2 飞轮 + 门店 + 续费率
    a = shot(t, c('loop'), c('three'))
    if a:
        cx, cy, R = 620, 540, 230
        nodes = ['低价', '会员', '规模', '低成本']
        rot = (t - c('loop')) * 0.6
        for i, s in enumerate(nodes):
            an = -math.pi / 2 + i * math.pi / 2
            ki = ramp(t, c('loop') + i * 0.7, 0.5)
            x, y = cx + R * math.cos(an), cy + R * math.sin(an)
            f.circle((x, y), 74, CYAN, a * ki, 3)
            tx(f, s, x, y, 40, WHITE, a * ki, 'sans_black')
            if ki > 0.5:
                f.arc((cx, cy), R, an + 0.38, an + math.pi / 2 - 0.38, CYAN, a * 0.6, 3)
        for j in range(8):
            an = rot + j * math.pi / 4
            f.disc((cx + R * math.cos(an), cy + R * math.sin(an)), 6, GOLD, a * ramp(t, c('loop') + 2.8, 0.6), glow=1.0)
        ks = ramp(t, c('store'), 0.5)
        tx(f, '每开一家新店', cx, cy - 24, 34, GOLD, a * ks, 'sans_bold')
        tx(f, '再转一圈', cx, cy + 24, 34, GOLD, a * ks, 'sans_bold')
        kn = ramp(t, c('n'), 0.5)
        # 门店点阵 914
        for i in range(914):
            ki = cl((t - c('n')) / 2.2 * 914 - i)
            if ki <= 0: break
            r, q = divmod(i, 38)
            x, y = 1080 + q * 18, 300 + r * 18
            f.box(x, y, x + 10, y + 10, CYAN, a * 0.85 * ki, 'add', glow=0.3)
        v = counter(t, c('n'), 2.2, 0, 914)
        num(f, 1420, 790, '%d' % round(v), ' 家仓储店', 60, CYAN, a * kn, glow=0.5)
        tx(f, '2025 财年末 · 全球', 1420, 860, 30, GREY, a * kn, 'sans_bold')
        kr = ramp(t, c('renew'), 0.5)
        tx(f, '美国和加拿大会员续费率', 620, 860, 34, GREY, a * kr, 'sans_bold')
        f.rich([('续费率 ', GOLD, 'sans_black'), ('92.3', GOLD, 'num'), ('%', GOLD, 'num')], 620, 805, 50, a * kr, glow=0.4)
    # 3 三问
    a = shot(t, c('three'), c('bad'))
    if a:
        qs = [('回报有多高？', 'a1'), ('能投进去多少？', 'a2'), ('能不能选择不投？', 'a3')]
        for i, (s, q) in enumerate(qs):
            ks = ramp(t, c('three') + 0.15 * i, 0.4)
            ki = ramp(t, c(q), 0.5)
            y = 360 + i * 150
            panel(f, 520 - (1 - ks) * 40, y - 55, 1400, y + 55, CYAN, a * ks * (0.35 + 0.65 * ki), 0.6)
            tx(f, s, 580, y, 54, mix(GREY, WHITE, ki), a * ks * (0.45 + 0.55 * ki), 'sans_black', 'l')
            if ki > 0: f.line((520, y - 55), (520, y + 55), CYAN, a * ki, 6)
            kk = ramp(t, c('all') + i * 0.25, 0.4)
            if kk > 0: check(f, 1320, y, 60, GREEN, a, kk, 7)
        tx(f, 'Costco 三样都占', 960, 230, 56, CYAN, a * ramp(t, c('all'), 0.5), 'serif_black', glow=0.5)
    # 4 莱特兄弟
    a = shot(t, c('bad'), c('next'))
    if a:
        tx(f, '回报很低，还停不下来', 960, 250, 64, RED, a, 'serif_black', glow=0.4)
        kw = ramp(t, c('wr'), 0.5)
        u = cl((t - c('wr')) / 6.0)
        px, py = 300 + u * 1100, 560 - 60 * math.sin(u * 3)
        hit = ramp(t, c('wr') + 4.2, 0.2)
        if kw:
            icon_plane(f, px, py + hit * 90 * (t - c('wr') - 4.2) ** 2, 110, mix(WHITE, RED, hit), a * kw * (1 - ramp(t, c('wr') + 4.5, 0.5)), 5)
            burst(f, t, c('wr') + 4.2, 1070, 560, RED, n=70, spd=480, life=1.1, seed=7)
            shock(f, t, c('wr') + 4.2, 1100, 560, RED, rmax=420, life=0.8, th=3)
            ax, ay = 1100, 560
            f.circle((ax, ay), 130, RED, a * kw * 0.8, 3)
            f.circle((ax, ay), 14, RED, a * kw * 0.8, 2)
            for d in (-1, 1):
                f.line((ax + d * 170, ay), (ax + d * 40, ay), RED, a * kw * 0.8, 2)
                f.line((ax, ay + d * 170), (ax, ay + d * 40), RED, a * kw * 0.8, 2)
        tx(f, '该把那架飞机打下来', 960, 790, 50, WHITE, a * ramp(t, c('wr') + 3.0, 0.5), 'serif_black')
        tx(f, '巴菲特 2007 年致股东信 · 大意', 960, 860, 30, GREY, a * ramp(t, c('wr') + 3.4, 0.5), 'sans_bold')


    a = shot(t, c('next'), K.next - 0.05)
    if a:
        tx(f, '钱能赚，也能投了', 960, 420, 60, WHITE, a, 'serif_black')
        tx(f, '这些钱，由谁来管？', 960, 560, 76, GOLD, a * ramp(t, c('next') + 1.6, 0.5), 'serif_black', glow=0.6, gold=True)


# ============================================================== 第五层 卡夫亨氏
def draw_L4(f, t, K):
    c = K.c
    draw_card(f, t, K, 4, c('amp') - 0.05)
    # 1 放大器
    a = shot(t, c('amp'), c('m'))
    if a:
        def wave(x0, y0, w, amp, col, ph, k):
            pts = [(x0 + u * w, y0 + amp * math.sin(u * 12 + ph)) for u in np.linspace(0, k, max(2, int(60 * k)))]
            if k > 0.02: f.poly(pts, col, a, 3)
        k = ramp(t, c('amp'), 1.0)
        wave(300, 520, 360, 28, GOLD, t * 4, k)
        f.poly([(760, 400), (760, 640), (960, 520)], VIOLET, a * k, 4, True)
        tx(f, '资本结构', 820, 360, 34, VIOLET, a * k, 'sans_bold')
        tx(f, '管理层', 820, 690, 34, VIOLET, a * k, 'sans_bold')
        k2 = ramp(t, c('amp') + 1.0, 1.0)
        wave(1000, 520, 620, 120, GOLD, t * 4, k2)
        tx(f, '只放大，不创造', 960, 240, 72, WHITE, a * ramp(t, c('amp') + 2.0, 0.5), 'serif_black', glow=0.4)
    # 2 合并 + 零基预算
    a = shot(t, c('m'), c('cut'))
    if a:
        km = ramp(t, c('m') + 1.0, 1.2)
        for j, (name, ic) in enumerate([('卡夫', 'card'), ('亨氏', 'jar')]):
            x = lerp(480 + j * 500, 730, km) if j == 0 else lerp(980, 730, km)
            icon_jar(f, x - 120 if j == 0 else x + 120, 380, 70, VIOLET, a, 4) if j else icon_bottle(f, x - 120, 380, 70, C(120, 160, 255), a, 4)
            tx(f, name, (x - 120) if j == 0 else (x + 120), 500, 44, WHITE, a * (1 - km * 0.0), 'sans_black')
        tx(f, '2015 年 · 伯克希尔 + 3G 资本', 730, 230, 40, VIOLET, a, 'sans_bold')
        kz = ramp(t, c('zbb'), 0.5)
        tx(f, '零基预算', 1350, 300, 64, VIOLET, a * kz, 'serif_black', glow=0.4)
        tx(f, '每笔开支从零论证', 1350, 380, 36, GREY, a * kz, 'sans_bold')
        ku = ramp(t, c('up'), 1.5)
        for i in range(5):
            hgt = (180 - 26 * i * ku)
            x0 = 1170 + i * 76
            f.box(x0, 780 - hgt * kz, x0 + 50, 780, mix(GREY, VIOLET, 0.4), a * 0.8, 'add', glow=0.2)
        tx(f, '成本', 1340, 830, 32, GREY, a * kz, 'sans_bold')
        pts = [(360 + u * 560, 780 - 40 - 170 * u ** 1.4) for u in np.linspace(0, ku, 30)]
        if ku > 0.02:
            f.poly(pts, GREEN, a, 4)
            tx(f, '利润率 ↑', 640, 830, 36, GREEN, a * ku, 'sans_bold')
    # 3 砍掉品牌投入
    a = shot(t, c('cut'), c('imp'))
    if a:
        k = ramp(t, c('cut'), 0.4)
        sc = ramp(t, c('cut') + 1.2, 0.3)
        f.box(560, 420, 1360, 500, GOLD, a * 0.7 * (1 - 0.6 * sc), 'add', glow=0.4)
        tx(f, '养品牌必须花的钱', 960, 460, 44, C(20, 15, 5), a * k, 'sans_black', shadow=0)
        if sc > 0:
            f.line((960, 380), (960, 540), RED, a * sc, 5)
        icon_scissors(f, 960, 330 + 120 * sc, 60, WHITE, a * (1 - sc * 0.5), 4, 0.1 + 0.4 * (1 - sc))
        kt = ramp(t, c('taste'), 1.6)
        pts = [(560 + u * 800, 640 + 160 * u ** 1.5) for u in np.linspace(0, kt, 30)]
        if kt > 0.02: f.poly(pts, RED, a, 4)
        tx(f, '品牌活力', 560, 610, 34, GREY, a * kt, 'sans_bold', 'l')
        tx(f, '口味在变，老品牌没人养', 1360, 850, 40, RED, a * kt, 'sans_black', 'r')
    # 4 减值 154 亿 + 巴菲特
    a = shot(t, c('imp'), c('split'))
    if a:
        sh = 10 * env(t, c('imp'), c('imp') + 0.6, 0.02, 0.5) * math.sin(t * 80)
        k = ramp(t, c('imp'), 0.25)
        tx(f, '2019 年 2 月', 960 + sh, 250, 44, GREY, a * k, 'sans_bold')
        num(f, 960 + sh, 390, '−154', ' 亿美元', 150, RED, a * k, glow=0.8)
        tx(f, '一次计提减值 · 股价应声暴跌', 960, 520, 44, WHITE, a * ramp(t, c('imp') + 0.8, 0.5), 'sans_black')
        burst(f, t, c('imp'), 960, 390, RED, 80, 700, 1.3, 9)
        kw = ramp(t, c('wb'), 0.5)
        panel(f, 470, 620, 1450, 820, GOLD, a * kw, 0.6)
        tx(f, '“我们为卡夫付了太多钱。”', 960, 690, 54, WHITE, a * kw, 'serif_black')
        tx(f, '—— 巴菲特（2019 年 CNBC 采访）', 1400, 775, 30, GOLD, a * kw, 'sans_bold', 'r')
    # 5 一分为二
    a = shot(t, c('split'), c('inc'))
    if a:
        k = ramp(t, c('split') + 0.8, 1.2)
        for j in (-1, 1):
            x = 960 + j * (10 + 230 * k)
            f.box(x - 200, 380, x + 200, 640, VIOLET, a * 0.35, 'add', glow=0.3)
            f.rect(x - 200, 380, x + 200, 640, VIOLET, a, 3)
        tx(f, '卡夫亨氏', 960, 510, 64, WHITE, a * (1 - k), 'serif_black')
        tx(f, '2025 年 9 月 · 宣布一分为二', 960, 260, 50, VIOLET, a, 'sans_black', glow=0.3)
        tx(f, '拆开十年前的合并', 960, 760, 40, GREY, a * k, 'sans_bold')
    # 6 激励
    a = shot(t, c('inc'), K.next - 0.05)
    if a:
        quote(f, t, c('inc'), c('next'), ['给我看激励，', '我就告诉你结果。'], '查理·芒格', VIOLET, 430, 64)
        kn = ramp(t, c('inc2'), 0.5)
        tx(f, '考核短期利润率 → 砍掉不该砍的钱', 960, 760, 44, RED, a * kn * env(t, c('inc2'), c('next'), 0.4, 0.3), 'sans_black')
        kn2 = ramp(t, c('next') + 0.2, 0.5)
        tx(f, '最后一个变量：时间', 960, 520, 80, GOLD, a * kn2, 'serif_black', glow=0.6, gold=True)


# ============================================================== 第六层 柯达
def draw_L5(f, t, K):
    c = K.c
    draw_card(f, t, K, 5, c('t') + 0.4)
    # 1 衰减曲线 + 竞争优势期
    a = shot(t, c('t') + 0.4, c('kod'))
    if a:
        X0, X1, Yw = 360, 1560, 700
        f.line((X0, Yw), (X1, Yw), GREY, a, 3)
        tx(f, '资本成本', X1, Yw + 40, 32, GREY, a, 'sans_bold', 'r')
        tx(f, '时间 →', X1, Yw + 90, 30, GREY, a, 'sans_bold', 'r')
        k = ramp(t, c('t') + 0.4, 2.0)
        def curve(lam, col, k, lbl, ly):
            pts = [(X0 + u * (X1 - X0), Yw - 380 * math.exp(-lam * u)) for u in np.linspace(0, k, 60)]
            if k > 0.02: f.poly(pts, col, a, 4)
            return pts
        curve(5.0, RED, k, '', 0)
        tx(f, '衰减快', X0 + 300, Yw - 130, 36, RED, a * k, 'sans_bold', 'l')
        ks = ramp(t, c('slow'), 2.0)
        pts = curve(0.9, GOLD, ks, '', 0)
        tx(f, '衰减慢 · 价值延伸更远', X0 + 760, Yw - 250, 36, GOLD, a * ks, 'sans_bold', 'l')
        kc = ramp(t, c('cap'), 0.8)
        if kc > 0:
            for i in range(0, 48):
                u = i / 47 * kc
                x = X0 + u * (X1 - X0)
                f.line((x, Yw), (x, Yw - 380 * math.exp(-0.9 * u)), GOLD, a * 0.18, 2)
            tx(f, '竞争优势期', 960, 260, 72, GOLD, a * kc, 'serif_black', glow=0.5, gold=True)
    # 2 柯达：胶卷之王
    a = shot(t, c('kod'), c('cam'))
    if a:
        icon_film(f, 560, 480, 160, C(255, 200, 40), a, 5, roll=t * 1.5)
        tx(f, '柯达', 1000, 330, 110, C(255, 200, 40), a, 'serif_black', 'l', glow=0.5)
        tx(f, '曾经的胶卷之王', 1000, 450, 48, WHITE, a, 'sans_black', 'l')
        kf = ramp(t, c('film'), 0.5)
        tx(f, '卖胶卷 · 冲印照片', 1000, 560, 40, GREY, a * kf, 'sans_bold', 'l')
        for j in range(5):
            tj = c('film') + 0.8 + j * 0.7
            if t > tj:
                u = cl((t - tj) / 1.2)
                f.disc((1080 + j * 90, 700 - 80 * u), 22, GOLD, a * (1 - u) * 0.9, glow=0.8)
                tx(f, '咔嚓', 1080 + j * 90, 760, 28, WHITE, a * env(t, tj, tj + 0.5, 0.05, 0.3), 'sans_bold')
    # 3 1975 数码相机
    a = shot(t, c('cam'), c('irony'))
    if a:
        icon_camera(f, 600, 480, 150, CYAN, a, 5)
        rng = np.random.default_rng(2)
        for j in range(40):
            px, py = 600 + rng.uniform(-90, 90), 480 + rng.uniform(-40, 70)
            f.box(px, py, px + 10, py + 10, CYAN, a * 0.5 * (0.5 + 0.5 * math.sin(t * 5 + j)), 'add')
        tx(f, '1975', 1000, 380, 150, CYAN, a, 'num', 'l', glow=0.6)
        tx(f, '柯达的年轻工程师', 1000, 520, 44, GREY, a, 'sans_bold', 'l')
        tx(f, '造出第一台数码相机', 1000, 600, 56, WHITE, a, 'sans_black', 'l')
    # 4 讽刺 + 破产
    a = shot(t, c('irony'), c('moat'))
    if a:
        k = ramp(t, c('irony'), 1.6)
        # 胶片格子化成像素
        for i in range(10):
            x0 = 300 + i * 130
            dis = cl(k * 1.6 - i * 0.07)
            f.rect(x0, 380 - dis * 40, x0 + 110, 480 - dis * 40, mix(C(255, 200, 40), CYAN, dis), a * (1 - 0.7 * dis), 3)
        tx(f, '数码照片，不需要胶卷', 960, 260, 60, WHITE, a, 'serif_black')
        k2 = ramp(t, c('irony2'), 0.5)
        tx(f, '新技术越成功，旧的印钞机越危险', 960, 600, 46, ORANGE, a * k2, 'sans_black', glow=0.3)
        stamp(f, t, c('bk'), '2012 年 1 月 · 申请破产保护', 960, 760, 54, RED, ang=-0.05, t1=c('moat'))
    # 5 把握 / 安全边际 / 太难
    a = shot(t, c('moat'), K.next - 0.05)
    if a:
        tx(f, '护城河不是永远的', 960, 250, 64, GOLD, a, 'serif_black', glow=0.4, gold=True)
        kc = ramp(t, c('conf'), 0.5)
        cx, cy, R = 560, 640, 170
        f.arc((cx, cy), R, math.pi, 2 * math.pi, GREY, a * kc * 0.5, 16, 60)
        v = 0.35 + 0.3 * math.sin((t - c('conf')) * 1.5)
        f.arc((cx, cy), R, math.pi, math.pi + math.pi * v, CYAN, a * kc, 16, 60)
        tx(f, '几成把握？', cx, cy + 40, 40, WHITE, a * kc, 'sans_black')
        km = ramp(t, c('mos'), 0.5)
        tx(f, '看不清 → 更大的安全边际', 1060, 560, 44, CYAN, a * km, 'sans_black', 'l')
        kh = ramp(t, c('hard'), 0.5)
        panel(f, 1060, 640, 1500, 800, RED, a * kh, 0.5)
        tx(f, '太难', 1280, 720, 72, RED, a * kh, 'serif_black', glow=0.4)


# ============================================================== 六层合一
def draw_map(f, t, K):
    c = K.c
    a = shot(t, K.hit, K.next - 0.05, 0.6, 0.4)
    if not a: return
    rs = [c('r%d' % i) for i in range(6)]
    ok = [False, True, True, True, False, False]
    ap = [K.hit + 0.2 + i * 0.12 for i in range(6)]
    crack = ramp(t, c('one'), 0.6)
    lit = [ramp(t, rs[i], 0.4) * (1 - 0.5 * ramp(t, (rs[i + 1] if i < 5 else c('one')), 0.4)) + 0.35 * ramp(t, rs[i], 0.4) for i in range(6)]
    tilt = crack * 30 * math.sin(min(t - c('one'), 3) * 2) if t > c('one') else 0
    ys = stack(f, t, 520, 820, 440, 108, ap, lit, a, labels=False)
    tx(f, '六家公司 · 一张地图', 960, 170, 52, GOLD, a * ramp(t, c('all'), 0.5), 'serif_black', glow=0.4, gold=True)
    for i in range(6):
        L = LAYERS[i]; y = ys[i]
        ki = ramp(t, rs[i], 0.5)
        tx(f, L['n'] + ' ' + L['name'], 800, y, 32, L['col'], a * max(ki, 0.4), 'sans_bold', 'l')
        if ki > 0:
            tx(f, L['co'], 1110 + (1 - ki) * 30, y, 44, WHITE, a * ki, 'serif_black', 'l', glow=0.3)
            mk = ramp(t, rs[i] + 0.9, 0.5)
            if ok[i]:
                check(f, 1450, y, 46, GREEN, a, mk, 6)
                tx(f, '赢', 1510, y, 40, GREEN, a * mk, 'sans_black', 'l')
            else:
                cross(f, 1450, y, 40, RED, a, mk, 6)
                tx(f, '输', 1510, y, 40, RED, a * mk, 'sans_black', 'l')
    if crack > 0:
        y = ys[0]
        pts = [(400, y - 10), (470, y + 15), (520, y - 5), (580, y + 20), (640, y)]
        f.poly([(x, yy + 2) for x, yy in pts], RED, a * crack, 4)


# ============================================================== 终章
STEPS = ['活下来', '守住价值', '低代价维持', '高回报再投资', '靠得住的人', '坚持得足够久']


def draw_end(f, t, K, outro):
    c = K.c
    # 结语卡：六色弧从外圈收拢成一个金环，“结语”落在重拍上
    a = env(t, K.hit, c('biz') - 0.05, 0.04, 0.5)
    if a:
        k = eo((t - K.hit) / 1.1)
        cx, cy = 960, 470
        for i in range(6):
            Lc = LAYERS[i]['col']
            r = 190 + (1 - k) * (260 + 60 * i)
            a0 = i * 60 + (t - K.hit) * 40 + (1 - k) * 120
            f.arc((cx, cy), r, math.radians(a0), math.radians(a0 + 52), mix(Lc, GOLD, k * 0.6), a * (0.4 + 0.6 * k), 6)
        f.circle((cx, cy), 160 + 8 * math.sin((t - K.hit) * 3), GOLD, a * k * 0.5, 2)
        tx(f, '结语', cx, cy, 120, GOLD, a * k, 'serif_black', glow=0.8, gold=True)
        tx(f, '生意 · 价格 · 伟大的企业', cx, 760, 44, WHITE, a * ramp(t, K.hit + 0.7, 0.6), 'sans_bold', track=0.1)
    a = shot(t, c('biz') - 0.05, c('q') - 0.05)
    if a:
        tx(f, '评价的是生意', 700, 360, 64, WHITE, a * ramp(t, c('biz'), 0.5), 'serif_black')
        tx(f, '不是股票', 1240, 360, 64, RED, a * ramp(t, c('biz') + 1.5, 0.5), 'serif_black')
        kp = ramp(t, c('price'), 0.6)
        # 天平：价值 vs 价格，中间是安全边际
        cx, cy = 960, 640
        tilt = 0.16 * kp
        L = 360
        p1 = (cx - L * math.cos(tilt), cy + L * math.sin(tilt)); p2 = (cx + L * math.cos(tilt), cy - L * math.sin(tilt))
        f.line(p1, p2, GOLD, a * kp, 4)
        f.poly([(cx - 30, cy + 140), (cx, cy), (cx + 30, cy + 140)], GOLD, a * kp, 3, True)
        f.box(p1[0] - 90, p1[1] + 20, p1[0] + 90, p1[1] + 120, GOLD, a * kp * 0.6, 'add', glow=0.5)
        tx(f, '价值', p1[0], p1[1] + 70, 44, C(20, 12, 0), a * kp, 'sans_black', shadow=0)
        f.box(p2[0] - 70, p2[1] + 20, p2[0] + 70, p2[1] + 80, CYAN, a * kp * 0.5, 'add', glow=0.4)
        tx(f, '价格', p2[0], p2[1] + 50, 40, C(0, 15, 25), a * kp, 'sans_black', shadow=0)
        tx(f, '留够安全边际', 960, 860, 48, GOLD, a * ramp(t, c('price') + 1.6, 0.5), 'sans_black', glow=0.4)
    # 伟大的企业：六级台阶
    a = shot(t, c('q'), c('fin') + 1.5)
    if a:
        tx(f, '伟大的企业', 960, 210, 72, GOLD, a, 'serif_black', glow=0.6, gold=True)
        qs = ['q', 'q1', 'q2', 'q3', 'q4', 'q5']
        for i in range(6):
            ki = ramp(t, c(qs[i]), 0.5)
            L = LAYERS[i]
            x0 = 300 + i * 220; y0 = 820 - i * 85
            f.box(x0, y0, x0 + 200, 840, L['col'], a * ki * 0.35, 'add', glow=0.4)
            f.line((x0, y0), (x0 + 200, y0), L['col'], a * ki, 4)
            tx(f, STEPS[i], x0 + 100, y0 - 40, 36, WHITE, a * ki, 'sans_black', glow=0.2)
    a = shot(t, c('fin'), outro - 0.1)
    if a and t > c('fin') + 1.2:
        k = ramp(t, c('fin') + 1.2, 0.6)
        tx(f, '六层 · 六家公司 · 一张地图', 960, 430, 64, GOLD, a * k, 'serif_black', glow=0.5, gold=True)
        tx(f, '下次看一家公司，从第一层问起', 960, 560, 52, WHITE, a * ramp(t, c('fin2'), 0.6), 'sans_black')
