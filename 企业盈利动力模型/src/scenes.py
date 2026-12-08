"""全部分镜。每章一个函数 draw_<章>(f, t, K)，K 是本章时间信息：K.c('提示点') 取绝对时刻，K.hit / K.vo / K.end / K.next。

版式约定（1920×1080）：舞台 y 130–890；字幕 y≈985；底部进度条 y≈1050；左上章节标签；右上品牌角标。
镜头之间“先出后入”：shot(t, a, b) 在 b 之前 0.35 秒淡出完毕，下一个镜头从 b 开始淡入。
"""
import math
import numpy as np
from engine import *
from widgets import *

SILVER = C(205, 218, 245); PDDR = C(255, 96, 78); KOD = C(255, 190, 40)
CO = dict(see=(GOLD, 'candy', '喜诗糖果'), co=(CYAN, 'cart', 'Costco'), ap=(SILVER, 'phone', '苹果'),
          pdd=(PDDR, 'parcel', '拼多多'), kh=(VIOLET, 'jar', '卡夫亨氏'), kod=(KOD, 'film', '柯达'))


def shot(t, a, b, fi=0.45, fo=0.35):
    if t < a or t > b: return 0.0
    return eo((t - a) / fi) * eo((b - t) / fo)


def tx(f, s, x, y, size, col=WHITE, a=1.0, name='sans_black', anchor='c', glow=0.0, **kw):
    return f.text(s, x, y, size, col, a, name, anchor, glow, **kw)


def num(f, x, y, digits, unit, size, col, a=1.0, anchor='c', glow=0.5, ucol=None):
    """阿拉伯数字（Oswald）+ 中文单位"""
    return f.rich([(digits, col, 'num'), (unit, ucol or col, 'sans_black')], x, y, size, a, anchor, glow)


def chip(f, x, y, s, col, a=1.0, size=30, anchor='c', fill=0.6, name='sans_bold', glow=0.3):
    """圆角标签"""
    if a <= 0.004: return 0
    w = tw(s, name, size) + size * 1.1
    x0 = x - w / 2 if anchor == 'c' else (x if anchor == 'l' else x - w)
    f.box(x0, y - size * 0.85, x0 + w, y + size * 0.85, mix(C(8, 10, 22), col, 0.18), a * fill, 'over', r=size * 0.85)
    f.poly(rrect_pts(x0, y - size * 0.85, x0 + w, y + size * 0.85, size * 0.85), col, a * 0.9, 2, True)
    f.text(s, x0 + w / 2, y, size, mix(col, WHITE, 0.55), a, name, glow=glow, shadow=0.3)
    return w


def arrow(f, p0, p1, col, a=1.0, th=3, head=16, k=1.0):
    if a <= 0.004 or k <= 0: return
    x = lerp(p0[0], p1[0], k); y = lerp(p0[1], p1[1], k)
    f.line(p0, (x, y), col, a, th)
    ang = math.atan2(y - p0[1], x - p0[0])
    for s in (-1, 1):
        f.line((x, y), (x - head * math.cos(ang + s * 0.45), y - head * math.sin(ang + s * 0.45)), col, a, th)


def datecard(f, t, t0, x, y, date, label, col, t1=1e9, size=64):
    a = env(t, t0, t1, 0.25, 0.4)
    if a <= 0: return
    k = eo((t - t0) / 0.45)
    w = tw(date, 'num', size)
    f.box(x - 14, y - size * 0.7, x - 6, y + size * 0.7 + 54, col, a, 'add', glow=0.8)
    tx(f, date, x + 10 + (1 - k) * 30, y, size, col, a, 'num', 'l', glow=0.5)
    tx(f, label, x + 10 + (1 - k) * 30, y + size * 0.55 + 30, 34, WHITE, a * ramp(t, t0 + 0.2, 0.4), 'sans_black', 'l')


def coin(f, x, y, r, col, a=1.0):
    f.circle((x, y), r, col, a, 3)
    f.circle((x, y), r * 0.72, col, a * 0.5, 2)
    tx(f, '¥', x, y + 2, int(r * 1.0), col, a, 'sans_black', glow=0.4, shadow=0)


def co_icon(f, key, x, y, s, a=1.0, col=None, th=3):
    c, ic, _ = CO[key]
    ICONS[ic](f, x, y, s, col or c, a, th)


def dimcard(f, t, K, letter, name, q, cos, col, end):
    """维度章节卡：大字母 + 名称 + 核心问题 + 本章公司"""
    a = env(t, K.hit, end, 0.04, 0.45)
    if not a: return
    k = eo((t - K.hit) / 0.7)
    sc = 1.3 - 0.3 * k
    tx(f, letter, 640 - (1 - k) * 80, 470, int(300 * sc), col, a * 0.95, 'num', glow=0.9)
    f.line((830, 330), (830, 640), col, a * 0.6 * k, 3)
    tx(f, name, 880, 400, 96, WHITE, a * k, 'serif_black', 'l', glow=0.3)
    tx(f, q, 884, 500, 40, col, a * ramp(t, K.hit + 0.4, 0.6), 'sans_bold', 'l')
    x = 884
    for i, key in enumerate(cos):
        kc = ramp(t, K.hit + 0.8 + i * 0.25, 0.5)
        c, ic, nm = CO[key]
        ICONS[ic](f, x + 26, 600, 24, c, a * kc, 2)
        w = tx(f, nm, x + 64, 600, 40, c, a * kc, 'serif_black', 'l', glow=0.4)
        x += 64 + w + 46


def card(f, t, K, big, sub, col, end, en=''):
    """通用章节卡：大标题砸下 + 英文 + 副题"""
    a = env(t, K.hit, end, 0.04, 0.45)
    if not a: return
    k = eo((t - K.hit) / 0.7)
    tx(f, big, 960, 470, int(150 * (1.3 - 0.3 * k)), col, a, 'serif_black', glow=0.9, gold=col == GOLD)
    kk = ramp(t, K.hit + 0.35, 0.6)
    if en: tx(f, en, 960, 585, 30, col, a * kk * 0.8, 'corm', track=0.3)
    f.line((960 - 360 * kk, 625), (960 + 360 * kk, 625), col, a * 0.6, 2)
    tx(f, sub, 960, 680, 44, WHITE, a * ramp(t, K.hit + 0.7, 0.6), 'sans_bold', track=0.12)


# ============================================================== 冷开场：六种命运
RING = [(150, 175 + i * 132) for i in range(6)]
FATE = [('see', '35 年赚回 13.5 亿'), ('co', '利润来自会员卡'), ('ap', '买回四成多股份'), ('pdd', '一纸新规 被迫改道'),
        ('kh', '一次减值 154 亿'), ('kod', '倒在数码时代')]
HOOK_SEQ = ['see', 'co', 'ap', 'pdd', 'kh', 'kod', 'why']


def draw_hook(f, t, K):
    c = K.c
    # 开场：六个光点依次亮起（之后各自变成一家公司的图标）
    for i in range(6):
        k0 = ramp(t, 0.5 + 0.32 * i, 0.3)
        if not k0: continue
        tb = c(HOOK_SEQ[i + 1]) - 0.4
        ka = k0 * (1 - ramp(t, tb, 0.3))
        if ka <= 0: continue
        x, y = RING[i]
        col = CO[FATE[i][0]][0]
        f.disc((x, y), 5 + 3 * math.exp(-(t - 0.5 - 0.32 * i) / 0.3), col, ka * 0.9, glow=1.0)
    if t < c('see') + 0.2:
        a0 = env(t, 1.0, c('see') - 0.5, 0.8, 0.35)
        tx(f, '六家公司', 960, 470, 64, WHITE, a0, 'serif_black', glow=0.3)
        tx(f, '六种命运', 960, 570, 64, GOLD, a0 * ramp(t, 1.8, 0.6), 'serif_black', glow=0.5, gold=True)
    # 环上的小图标（每段结束后飞过去），地图出现时飞向十一格模型盘
    for i, (key, word) in enumerate(FATE):
        tb = c(HOOK_SEQ[i + 1])
        if t < tb - 0.4: continue
        k = eio((t - (tb - 0.4)) / 0.7)
        col = CO[key][0]
        km = eio((t - c('map') - i * 0.1) / 0.9)
        x0, y0, s0 = 640, 480, 120
        x1, y1 = RING[i]
        x2, y2 = 360 + i * 240, 330
        x = lerp(lerp(x0, x1, k), x2, km); y = lerp(lerp(y0, y1, k), y2, km)
        s = lerp(lerp(s0, 34, k), 40, km)
        aa = (0.55 + 0.45 * k) * env(t, 0, K.next - 0.1, 0.1, 0.35)
        co_icon(f, key, x, y, s, aa, th=3)
        if k > 0.6:
            kw = (k - 0.6) / 0.4
            if km < 0.5:
                tx(f, word, x, y + s + 24, 24, col, kw * (1 - km * 2), 'sans_bold')
            if km > 0.5:
                tx(f, CO[key][2], x, y + s + 40, 30, col, aa * (km - 0.5) * 2, 'serif_black')
    # ---- 1 糖果
    a = shot(t, c('see') - 0.6, c('co'))
    if a:
        if t < c('co') - 0.4: icon_candy(f, 640, 490, 115, GOLD, a, 4)
        k1 = eo((t - c('see') - 0.4) / 0.8); k2 = eo((t - c('see2') - 0.1) / 1.6)
        base = 720
        f.box(1060, base - 12 * k1, 1140, base, CYAN, a * 0.9, 'add', glow=0.6)
        tx(f, '追加投入', 1100, base + 42, 30, CYAN, a * k1, 'sans_bold')
        num(f, 1100, base - 12 * k1 - 40, '3200', '万', 44, CYAN, a * k1)
        hh = 400 * k2
        f.box(1280, base - hh, 1360, base, GOLD, a * 0.9, 'add', glow=0.8)
        tx(f, '累计赚回', 1320, base + 42, 30, GOLD, a * k2, 'sans_bold')
        num(f, 1320, base - hh - 46, '13.5', '亿', 64, GOLD, a * k2, glow=0.7)
    # ---- 2 超市
    a = shot(t, c('co'), c('ap'))
    if a:
        if t < c('ap') - 0.4: icon_cart(f, 640, 490, 120, CYAN, a, 4)
        tx(f, '商品几乎按成本卖', 1000, 400, 54, WHITE, a, 'sans_black', 'l')
        k = ramp(t, c('co2'), 0.6)
        icon_card(f, 1080, 560, 60 * (0.6 + 0.4 * k), CYAN, a * k, 4)
        tx(f, '利润的大头 · 来自会员卡', 1000, 690, 48, CYAN, a * k, 'sans_black', 'l', glow=0.4)
    # ---- 3 手机：股数点阵消失四成多
    a = shot(t, c('ap'), c('pdd'))
    if a:
        if t < c('pdd') - 0.4: icon_phone(f, 640, 490, 115, SILVER, a, 4)
        gone = ramp(t, c('ap2'), 1.6)
        for i in range(100):
            r, q = divmod(i, 10)
            x, y = 1010 + q * 40, 300 + r * 40
            kill = i >= 55
            kk = cl(gone * 45 - (i - 55)) if kill else 0
            f.box(x, y - kk * 40, x + 26, y + 26 - kk * 40, mix(SILVER, GOLD, 0.3 if kill else 0), a * (1 - kk) * 0.85, 'add', glow=0.3)
        tx(f, '股份', 1470, 340, 40, GREY, a, 'sans_bold', 'l')
        tx(f, '买回', 1470, 520, 40, GOLD, a * ramp(t, c('ap2'), 0.5), 'sans_bold', 'l')
        tx(f, '四成多', 1470, 600, 64, GOLD, a * ramp(t, c('ap2') + 0.8, 0.5), 'sans_black', 'l', glow=0.5)
    # ---- 4 电商：航线 → 被截断
    a = shot(t, c('pdd'), c('kh'))
    if a:
        if t < c('kh') - 0.4: icon_parcel(f, 640, 490, 105, PDDR, a, 4)
        p0, p1 = (1040, 640), (1600, 640)
        k = ramp(t, c('pdd') + 0.3, 1.6)
        pts = [(lerp(p0[0], p1[0], u), p0[1] - 300 * math.sin(math.pi * u)) for u in np.linspace(0, k, 40)]
        brk = ramp(t, c('pdd2'), 0.3)
        f.poly(pts, mix(PDDR, RED, brk), a * (1 - 0.6 * brk), 4)
        f.disc(p0, 10, PDDR, a, glow=0.8); tx(f, '中国', p0[0], p0[1] + 46, 32, GREY, a, 'sans_bold')
        f.disc(p1, 10, PDDR, a * ramp(t, c('pdd') + 1.6, 0.4), glow=0.8)
        tx(f, '海外', p1[0], p1[1] + 46, 32, GREY, a * ramp(t, c('pdd') + 1.6, 0.4), 'sans_bold')
        tx(f, '不到三年 · 再造一个平台', 1320, 260, 40, WHITE, a * ramp(t, c('pdd') + 1.0, 0.5), 'sans_black')
        if brk > 0:
            cross(f, 1320, 340, 70, RED, a, brk, 8)
            stamp(f, t, c('pdd2') + 0.5, '关税新规', 1320, 470, 44, RED, t1=c('kh') - 0.1)
    # ---- 5 剪刀
    a = shot(t, c('kh'), c('kod'))
    if a:
        cut = ramp(t, c('kh') + 0.5, 1.4)
        for j in range(4):
            hgt = (300 - j * 40) * (1 - 0.55 * cut * (1 if j % 2 == 0 else 0.7))
            x0 = 520 + j * 70
            f.box(x0, 680 - hgt, x0 + 46, 680, VIOLET, a * 0.75, 'add', glow=0.4)
        if t < c('kod') - 0.4:
            icon_scissors(f, 780, 350 + 260 * cut, 70, WHITE, a, 4, 0.15 + 0.3 * abs(math.sin(t * 9)))
        tx(f, '成本 砍到极致', 1000, 400, 50, VIOLET, a, 'sans_black', 'l')
        k2 = ramp(t, c('kh2'), 0.25)
        num(f, 1000, 540, '−154', ' 亿美元', 110, RED, a * k2, 'l', 0.7)
        tx(f, '一次减值', 1000, 640, 40, RED, a * k2, 'sans_bold', 'l')
    # ---- 6 相机
    a = shot(t, c('kod'), c('why'))
    if a:
        dis = ramp(t, c('kod2'), 1.2)
        if t < c('why') - 0.4:
            icon_camera(f, 640, 480, 120, mix(KOD, RED, dis), a * (1 - 0.6 * dis), 4)
            if dis > 0:
                rng = np.random.default_rng(4)
                for j in range(70):
                    px, py = 640 + rng.uniform(-120, 120), 480 + rng.uniform(-90, 80)
                    dy = dis * rng.uniform(60, 260)
                    f.box(px, py + dy, px + 9, py + dy + 9, KOD, a * (1 - dis) * 0.9)
        tx(f, '发明了数码相机', 1000, 420, 56, WHITE, a, 'sans_black', 'l')
        tx(f, '却倒在了数码时代', 1000, 540, 56, RED, a * dis, 'sans_black', 'l', glow=0.4)
    # ---- 问题
    a = shot(t, c('why'), c('map') + 0.3)
    if a:
        tx(f, '同样是会赚钱的公司', 960, 470, 64, WHITE, a, 'serif_black')
        tx(f, '命运为什么天差地别？', 960, 575, 78, GOLD, a * ramp(t, c('why') + 0.7), 'serif_black', glow=0.5, gold=True)
    # ---- 一张坐标图：十一格模型盘
    a = shot(t, c('map') + 0.2, K.next - 0.1, 0.6, 0.25)
    if a:
        lit = {m: 0.5 * env(t, c('map') + 1.2 + i * 0.12, K.next, 0.2, 0.3) for i, (m, _) in enumerate(MODELS)}
        board(f, t, 620, c('map') + 0.5, a, lit, groups=c('map') + 1.4)
        tx(f, '一张坐标图', 960, 830, 46, GOLD, a * ramp(t, c('title'), 0.5), 'serif_black', glow=0.4, gold=True)


# ============================================================== 片名 + 第一性原理
def draw_title(f, t, T0, T1):
    a = env(t, T0, T1, 0.05, 0.6)
    if not a: return
    k = eo((t - T0) / 0.9)
    sc = 1.25 - 0.25 * k
    tx(f, '企业盈利动力模型', 960, 440, int(132 * sc), GOLD, a, 'serif_black', glow=0.9, gold=True)
    kk = ramp(t, T0 + 0.6, 0.8)
    tx(f, 'ENTERPRISE  PROFIT  DRIVERS  FRAMEWORK', 960, 560, 34, GOLD2, a * kk, 'corm', track=0.2)
    f.line((960 - 440 * kk, 610), (960 + 440 * kk, 610), GOLD, a * 0.7, 2)
    tx(f, '三大维度 · 十一个模型 · 六家公司', 960, 670, 42, WHITE, a * ramp(t, T0 + 1.1, 0.8), 'sans_bold', track=0.15)


def draw_fp(f, t, K):
    c = K.c
    T0 = K.hit
    draw_title(f, t, T0, c('pi') - 0.1)
    # 1 利润 = Q(P−C) − F，三个旋钮
    a = shot(t, c('pi'), c('acc'))
    if a:
        tx(f, '利润从哪来？', 960, 220, 52, WHITE, a, 'serif_black')
        k = ramp(t, c('pi') + 0.6, 0.6)
        parts = [('利润', GOLD), (' = ', WHITE), ('Q', CYAN), (' × ( ', WHITE), ('P', GREEN), (' − ', WHITE), ('C', RED), (' ) − ', WHITE), ('F', GREY)]
        f.rich([(p, col, 'num' if len(p) == 1 else 'sans_black') for p, col in parts], 960, 370, 86, a * k, glow=0.4)
        labs = [('销量', 'Q', CYAN), ('单价', 'P', GREEN), ('单位成本', 'C', RED), ('固定开支', 'F', GREY)]
        for i, (nm, sym, col) in enumerate(labs):
            tx(f, sym + ' ' + nm, 620 + i * 230, 470, 30, col, a * ramp(t, c('pi') + 1.2 + i * 0.3, 0.4), 'sans_bold')
        kk = ramp(t, c('knob'), 0.5)
        for i, (nm, col, sp) in enumerate([('价格', GREEN, 1.0), ('销量', CYAN, -0.8), ('成本', RED, 0.6)]):
            x, y = 640 + i * 320, 690
            ki = ramp(t, c('knob') + i * 0.3, 0.5)
            f.circle((x, y), 92, col, a * ki, 4)
            f.circle((x, y), 70, col, a * ki * 0.35, 2)
            an = -math.pi / 2 + math.sin((t - c('knob')) * 1.6 * sp) * 1.1
            f.line((x, y), (x + 70 * math.cos(an), y + 70 * math.sin(an)), col, a * ki, 6)
            for j in range(9):
                aj = -math.pi * 1.25 + j * math.pi * 1.5 / 8
                f.line((x + 100 * math.cos(aj), y + 100 * math.sin(aj)), (x + 112 * math.cos(aj), y + 112 * math.sin(aj)), col, a * ki * 0.6, 2)
            tx(f, nm, x, y + 150, 38, col, a * ki, 'sans_black')
    # 2 会计利润 ≠ 经济利润：扣掉资本成本
    a = shot(t, c('acc'), c('ep'))
    if a:
        tx(f, '会计利润', 700, 250, 52, WHITE, a, 'sans_black')
        tx(f, '≠', 960, 250, 60, RED, a * ramp(t, c('acc') + 0.5, 0.4), 'sans_black')
        tx(f, '经济利润', 1220, 250, 52, GOLD, a * ramp(t, c('acc') + 0.5, 0.4), 'sans_black', glow=0.4)
        base, x0, x1 = 820, 560, 840
        kb = ramp(t, c('acc') + 0.3, 0.8)
        f.box(x0, base - 420 * kb, x1, base, WHITE, a * 0.35, 'add', glow=0.3)
        tx(f, '账面利润', (x0 + x1) / 2, base + 40, 30, GREY, a * kb, 'sans_bold')
        kw = ramp(t, c('wacc') + 0.8, 0.8)
        cut = 250 * kw
        f.box(x0, base - 420 * kb, x1, base - 420 * kb + cut, RED, a * 0.5 * kw, 'add', glow=0.5)
        if kw > 0.2:
            tx(f, '资本成本', x1 + 30, base - 420 + cut / 2, 36, RED, a * kw, 'sans_black', 'l')
            tx(f, '这笔钱本可以去别处赚钱', x1 + 30, base - 420 + cut / 2 + 52, 28, GREY, a * kw, 'sans_bold', 'l')
        for j in range(5):
            kj = ramp(t, c('wacc') + j * 0.15, 0.5)
            coin(f, 1240 + (j % 3) * 80 + (1 - kj) * 60, 720 - (j // 3) * 80, 30, GOLD, a * kj * (1 - kw * 0.4))
    # 3 经济利润公式 + 正负
    a = shot(t, c('ep'), c('q0'))
    if a:
        k = ramp(t, c('ep') + 0.4, 0.6)
        parts = [('EP', GOLD, 'num'), (' = ( ', WHITE, 'sans_black'), ('ROIC', GREEN, 'num'), (' − ', WHITE, 'sans_black'),
                 ('WACC', RED, 'num'), (' ) × ', WHITE, 'sans_black'), ('IC', CYAN, 'num')]
        f.rich(parts, 960, 230, 92, a * k, glow=0.45)
        for x, s, col in [(520, '经济利润', GOLD), (880, '投入资本回报率', GREEN), (1150, '资本成本', RED), (1400, '投入资本', CYAN)]:
            tx(f, s, x, 320, 28, col, a * k * 0.95, 'sans_bold')
        # 资本成本线 + 两根柱
        y0 = 640
        kl = ramp(t, c('pos') - 0.4, 0.5)
        f.line((460, y0), (1460, y0), RED, a * kl, 3)
        tx(f, '资本成本线', 1470, y0, 28, RED, a * kl, 'sans_bold', 'l')
        kp = ramp(t, c('pos'), 0.7)
        f.box(620, y0 - 220 * kp, 800, y0, GREEN, a * 0.55, 'add', glow=0.7)
        tx(f, '创造价值', 710, y0 - 220 * kp - 40, 36, GREEN, a * kp, 'sans_black')
        kn = ramp(t, c('neg'), 0.7)
        f.box(1100, y0, 1280, y0 + 180 * kn, RED, a * 0.55, 'add', glow=0.7)
        tx(f, '消耗股东的钱', 1190, y0 + 180 * kn + 40, 36, RED, a * kn, 'sans_black')
        tx(f, 'ROIC > WACC', 710, y0 + 50, 30, GREEN, a * kp, 'num')
        tx(f, 'ROIC < WACC', 1190, y0 - 40, 30, RED, a * kn, 'num')
    # 4 四个基本问题
    a = shot(t, c('q0'), c('dec'))
    if a:
        tx(f, '长期赚钱 · 四个问题', 960, 200, 50, GOLD, a, 'serif_black', glow=0.4, gold=True)
        Q = [('需求存在', '客户为什么一直需要它？', CYAN), ('竞争胜出', '为什么选它，不选对手？', GREEN),
             ('价值获取', '价值为什么没被别人拿走？', GOLD), ('经济再生产', '付完必要投入，还剩钱吗？', VIOLET)]
        for i, (h, s, col) in enumerate(Q):
            ki = ramp(t, c('q%d' % (i + 1)), 0.5)
            if ki <= 0: continue
            r, q = divmod(i, 2)
            x0, y0 = 330 + q * 640, 290 + r * 270
            flip = abs(math.cos(math.pi / 2 * (1 - ki)))
            cx = x0 + 300
            hw = 300 * flip
            panel(f, cx - hw, y0, cx + hw, y0 + 220, col, a * ki, 0.65)
            if flip > 0.6:
                tx(f, '%d' % (i + 1), x0 + 50, y0 + 70, 64, col, a * ki, 'num', glow=0.6)
                tx(f, h, x0 + 110, y0 + 70, 46, WHITE, a * ki, 'sans_black', 'l')
                tx(f, s, x0 + 50, y0 + 155, 32, mix(col, WHITE, 0.5), a * ki, 'sans_bold', 'l')
    # 5 利润衰减与再生
    a = shot(t, c('dec'), K.next - 0.05, 0.5, 0.3)
    if a:
        k = ramp(t, c('dec') + 0.2, 0.6)
        parts = [('EP', GOLD, 'num'), ('t+1', GOLD, 'num'), (' = (1 − ', WHITE, 'sans_black'), ('δ', RED, 'serif_black'),
                 (') · ', WHITE, 'sans_black'), ('EP', GOLD, 'num'), ('t', GOLD, 'num'), (' + ', WHITE, 'sans_black'), ('G', GREEN, 'num')]
        f.rich(parts, 960, 220, 70, a * k, glow=0.4)
        tx(f, '衰减', 830, 300, 28, RED, a * k, 'sans_bold')
        tx(f, '再生', 1260, 300, 28, GREEN, a * k, 'sans_bold')
        base = 820
        reg = ramp(t, c('regen'), 0.6)
        v = 240.0
        for i in range(8):
            ki = ramp(t, c('dec') + 0.6 + i * 0.35, 0.4)
            if ki <= 0: break
            x0 = 470 + i * 125
            dl = v * 0.22
            g = v * 0.26 * reg
            f.box(x0, base - v * ki, x0 + 80, base, GOLD, a * 0.55, 'add', glow=0.4)
            f.box(x0, base - v * ki, x0 + 80, base - v * ki + dl * ki, RED, a * 0.75, 'add', glow=0.5)
            if g > 1: f.box(x0, base - v * ki - g, x0 + 80, base - v * ki, GREEN, a * 0.7, 'add', glow=0.6)
            v = v - dl + g
        tx(f, '竞争 · 替代 · 饱和', 960, 360, 34, RED, a * ramp(t, c('dec') + 1.2, 0.5), 'sans_bold')
        tx(f, '好企业：让利润不断再生', 960, 880, 44, GREEN, a * reg, 'sans_black', glow=0.4)


# ============================================================== 顶层架构
DIMS = [('A', '外部机会', '环境 · 利润池多大', COL_A), ('B', '竞争优势', '地位 · 价值归属', COL_B), ('C', '企业战略', '行动 · 维系与再生', COL_C)]


def draw_arch(f, t, K):
    c = K.c
    card(f, t, K, '三大维度', '十一个模型 · 拆开“为什么赚钱”', GOLD, c('three') - 0.1, 'ARCHITECTURE')
    # 1 三根立柱
    a = shot(t, c('three') - 0.1, c('n11'))
    if a:
        tx(f, '为什么赚钱 · 三个维度', 960, 190, 50, GOLD, a * ramp(t, c('three'), 0.5), 'serif_black', glow=0.4, gold=True)
        for i, (L, nm, s, col) in enumerate(DIMS):
            ki = ramp(t, c('abc'[i]), 0.7)
            x = 480 + i * 480
            hgt = 430 * eback(ki) if ki < 1 else 430
            f.box(x - 150, 860 - hgt, x + 150, 860, col, a * 0.16, 'add', glow=0.3)
            f.line((x - 150, 860 - hgt), (x + 150, 860 - hgt), col, a * ki, 5)
            f.line((x - 150, 860 - hgt), (x - 150, 860), col, a * ki * 0.5, 2)
            f.line((x + 150, 860 - hgt), (x + 150, 860), col, a * ki * 0.5, 2)
            tx(f, L, x, 860 - hgt + 110, 150, col, a * ki, 'num', glow=0.8)
            tx(f, nm, x, 860 - hgt + 250, 56, WHITE, a * ki, 'serif_black')
            tx(f, s, x, 860 - hgt + 330, 32, col, a * ki, 'sans_bold')
    # 2 十一格模型盘 + 攻守配
    a = shot(t, c('n11'), c('m0'))
    if a:
        ap = [c('n11') + 0.1, c('n11') + 0.25] + [c('n11') + 1.0, c('n11') + 1.15] + [c('n11') + 1.9 + i * 0.13 for i in range(7)]
        lit = {m: 0.6 * ramp(t, c('n11b'), 0.5) for m, _ in MODELS}
        xy = board(f, t, 520, ap, a, lit, groups=c('n11') + 0.3)
        kg = ramp(t, c('n3'), 0.5)
        for lab, i0, i1, col in [('攻', 4, 7, COL_C), ('守', 8, 9, C(120, 200, 255)), ('配', 10, 10, GOLD)]:
            x0, x1 = xy[MODELS[i0][0]][0] - 58, xy[MODELS[i1][0]][0] + 58
            f.line((x0, 610), (x1, 610), col, a * kg, 4)
            tx(f, lab, (x0 + x1) / 2, 660, 44, col, a * kg, 'sans_black', glow=0.5)
        kn = ramp(t, c('n11b'), 0.5)
        num(f, 960, 790, '11', ' 个模型', 90, GOLD, a * kn, glow=0.6)
    # 3 核心句
    a = shot(t, c('m0'), K.next - 0.05, 0.5, 0.3)
    if a:
        M = [('外部机会', '决定', '潜在利润池', COL_A), ('竞争优势', '决定', '价值归属', COL_B), ('企业战略', '决定', '利润如何维系与再生', COL_C),
             ('资本效率', '决定', '复利速度', GOLD), ('时间与风险', '决定', '最终价值', C(255, 120, 110))]
        for i, (h, v, s, col) in enumerate(M):
            ki = ramp(t, c('m%d' % i), 0.5)
            y = 230 + i * 128
            f.box(470, y - 40, 478, y + 40, col, a * ki, 'add', glow=0.8)
            tx(f, h, 510 + (1 - ki) * 30, y, 56, col, a * ki, 'serif_black', 'l', glow=0.3)
            tx(f, v, 860, y, 40, GREY, a * ki, 'sans_bold', 'l')
            tx(f, s, 960 + (1 - ki) * 30, y, 56, WHITE, a * ki, 'serif_black', 'l')


# ============================================================== A 外部机会 · 拼多多
def pool(f, t, cx, cy, rx, ry, col, a, fill=0.35):
    """利润池：椭圆 + 波纹"""
    n = 64
    ts = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = np.stack([cx + rx * np.cos(ts), cy + ry * np.sin(ts)], 1)
    f.fill(pts, col, a * fill * 0.4, 'add', glow=0.3)
    f.poly(pts, col, a * 0.9, 3, True)
    for j in range(3):
        u = ((t * 0.35 + j / 3) % 1.0)
        f.poly(np.stack([cx + rx * u * np.cos(ts), cy + ry * u * np.sin(ts)], 1), col, a * 0.35 * (1 - u), 2, True)


def draw_A(f, t, K):
    c = K.c
    dimcard(f, t, K, 'A', '外部机会', '利润池有多大？波动节奏如何？', ['pdd'], COL_A, c('a1') - 0.05)
    # 1 A1 长期趋势 / A2 供需周期
    a = shot(t, c('a1'), c('pdd'))
    if a:
        k1 = ramp(t, c('a1'), 0.5)
        tx(f, 'A1', 260, 230, 72, COL_A, a * k1, 'num', 'l', glow=0.6)
        tx(f, '长期趋势', 380, 230, 48, WHITE, a * k1, 'serif_black', 'l')
        for i, s in enumerate(['技术范式', '人口与消费', '产业转移', '制度变化']):
            chip(f, 330 + i * 170, 330, s, COL_A, a * ramp(t, c('a1') + 0.8 + i * 0.35, 0.4), 26)
        kp = ramp(t, c('a1b'), 1.4)
        pool(f, t, 590, 600, 160 + 120 * kp, 60 + 40 * kp, COL_A, a * k1)
        tx(f, '利润池', 590, 600, 36, WHITE, a * k1, 'sans_black')
        k2 = ramp(t, c('a2'), 0.5)
        tx(f, 'A2', 1060, 230, 72, COL_A, a * k2, 'num', 'l', glow=0.6)
        tx(f, '供需周期', 1180, 230, 48, WHITE, a * k2, 'serif_black', 'l')
        pts = [(1060 + u * 680, 600 - 130 * math.sin(u * 4 * math.pi + (t - c('a2')) * 1.5)) for u in np.linspace(0, ramp(t, c('a2') + 0.2, 1.2), 80)]
        f.poly(pts, COL_A, a * k2, 4)
        f.line((1060, 600), (1740, 600), GREY, a * k2 * 0.4, 1)
        for i, s in enumerate(['需求', '产能', '库存', '信用']):
            chip(f, 1130 + i * 170, 330, s, COL_A, a * ramp(t, c('a2') + 0.8 + i * 0.3, 0.4), 26)
        tx(f, '价格 · 开工率', 1400, 800, 34, GREY, a * ramp(t, c('a2') + 2.0, 0.5), 'sans_bold')
    # 2 拼多多踩中两股 A1
    a = shot(t, c('pdd'), c('law'))
    if a:
        tx(f, '拼多多 · 两股 A1', 960, 190, 50, PDDR, a, 'serif_black', glow=0.4)
        for j, (q, s, y0) in enumerate([('t1', '性价比消费', 720), ('t2', '供应链出海', 780)]):
            kj = ramp(t, c(q), 1.4)
            pts = [(260 + u * 1400, y0 - 380 * u ** 1.6 - 20 * math.sin(u * 9 + t * 2)) for u in np.linspace(0, kj, 60)]
            f.poly(pts, mix(COL_A, GOLD, j * 0.5), a, 5)
            if kj > 0.05:
                ex, ey = pts[-1]
                chip(f, ex + 20, ey + 46, s, mix(COL_A, GOLD, j * 0.5), a * ramp(t, c(q) + 0.3, 0.4), 28, 'l')
        kk = max(ramp(t, c('t1'), 1.4), ramp(t, c('t2'), 1.4))
        px = 260 + 1400 * kk * 0.85; py = 720 - 380 * (kk * 0.85) ** 1.6 - 80
        icon_parcel(f, px, py, 50, PDDR, a * ramp(t, c('pdd') + 0.3, 0.4), 3)
        datecard(f, t, c('temu'), 300, 330, '2022.9', 'Temu 在美国上线', PDDR, K.next)
    # 3 铁律：增长 ≠ 超额利润；无利润繁荣
    a = shot(t, c('law'), c('tide'))
    if a:
        f.rich([('行业增长', WHITE, 'serif_black'), ('  ≠  ', RED, 'sans_black'), ('超额利润', GOLD, 'serif_black')], 960, 220, 66, a, glow=0.3)
        kl = ramp(t, c('leak'), 1.2)
        pool(f, t, 960, 560, 260 + 120 * ramp(t, c('law') + 0.5, 1.2), 110, COL_A, a, 0.5)
        tx(f, '需求', 960, 560, 40, WHITE, a, 'sans_black')
        for sg, lab in [(-1, '上游'), (1, '消费者')]:
            for j in range(14):
                u = ((t * 0.9 + j / 14) % 1.0)
                x = 960 + sg * (380 + u * 380); y = 560 + 40 * math.sin(u * 3 + j)
                f.disc((x, y), 6, COL_A, a * kl * (1 - u), glow=0.6)
            tx(f, lab, 960 + sg * 700, 470, 40, GREY, a * kl, 'sans_black')
            arrow(f, (960 + sg * 390, 560), (960 + sg * 640, 560), COL_A, a * kl, 4, 20)
        tx(f, '供给涨得更快', 960, 740, 40, RED, a * kl, 'sans_bold')
        stamp(f, t, c('np') + 0.2, '无利润繁荣', 960, 850, 46, RED, t1=c('tide') - 0.1)
    # 4 潮水：小额包裹免税取消
    a = shot(t, c('tide'), c('peak'))
    if a:
        p0, p1 = (1000, 720), (1620, 720)
        u = (t - c('tide')) * 0.25
        for j in range(3):
            pts = [(120 + x * 1680 / 80, 860 - 70 * j - 40 * math.sin(x * 0.18 + u * 6 + j)) for x in range(81)]
            f.poly(pts, COL_A, a * (0.6 - 0.15 * j), 3)
        rise = math.sin(min(t - c('tide'), 3.0) / 3.0 * math.pi)
        icon_parcel(f, 520, 700 - 160 * rise, 60, PDDR, a, 3)
        tx(f, '潮水能把你推上去', 520, 300, 40, WHITE, a, 'sans_black')
        tx(f, '也能把你推回来', 520, 370, 40, RED, a * ramp(t, c('tide') + 1.4, 0.5), 'sans_black')
        kd = ramp(t, c('dm'), 0.5)
        datecard(f, t, c('dm'), 1000, 260, '2025.5.2', '美国取消中国小额包裹免税', RED, K.next, 60)
        ks = ramp(t, c('stop'), 0.4)
        pts = [(lerp(p0[0], p1[0], v), p0[1] - 170 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 30)]
        f.poly(pts, mix(PDDR, RED, ks), a * kd * (1 - 0.5 * ks), 4)
        f.disc(p0, 9, PDDR, a * kd, glow=0.8); f.disc(p1, 9, PDDR, a * kd, glow=0.8)
        tx(f, '中国', p0[0], p0[1] + 40, 28, GREY, a * kd, 'sans_bold'); tx(f, '美国', p1[0], p1[1] + 40, 28, GREY, a * kd, 'sans_bold')
        if ks > 0:
            cross(f, 1310, 560, 60, RED, a, ks, 7)
            kr = ramp(t, c('stop') + 1.0, 0.8)
            f.rect(1560, 470, 1680, 560, COL_A, a * kr, 3)
            tx(f, '本地仓', 1620, 515, 28, COL_A, a * kr, 'sans_black')
            arrow(f, (1620, 560), (1620, 700), COL_A, a * kr, 3, 14, kr)
    # 5 周期不能按峰值外推；逆周期动作属于 C；悬念
    a = shot(t, c('peak'), K.next - 0.05, 0.5, 0.3)
    if a:
        kc = ramp(t, c('peak'), 1.0)
        pts = [(260 + x * 8, 640 - 190 * math.sin(x * 0.045)) for x in range(int(110 * kc) + 1)]
        f.poly(pts, COL_A, a, 4)
        if kc > 0.35:
            px, py = 260 + 35 * 8, 640 - 190
            f.disc((px, py), 10, GOLD, a, glow=1.0)
            tx(f, '峰值', px, py - 44, 30, GOLD, a, 'sans_bold')
            kx = ramp(t, c('peak') + 1.0, 0.6)
            arrow(f, (px, py), (px + 420, py - 220), GOLD, a * kx * 0.7, 3, 18, kx)
            if kx > 0.6: cross(f, px + 250, py - 130, 60, RED, a, cl((kx - 0.6) * 3), 6)
        tx(f, '周期利润 不能按峰值外推', 560, 860, 38, WHITE, a * ramp(t, c('peak') + 1.4, 0.5), 'sans_black')
        kt = ramp(t, c('ctr'), 0.5)
        chip(f, 1320, 380, '逆周期扩产', COL_C, a * kt, 32)
        chip(f, 1320, 470, '底部收购', COL_C, a * ramp(t, c('ctr') + 0.4, 0.4), 32)
        arrow(f, (1440, 425), (1560, 425), COL_C, a * kt, 4, 18)
        tx(f, 'C', 1620, 425, 110, COL_C, a * kt, 'num', glow=0.7)
        tx(f, '企业主动的动作', 1460, 560, 32, COL_C, a * kt, 'sans_bold')
        kn = ramp(t, c('next'), 0.5)
        icon_parcel(f, 1240, 760, 40, PDDR, a * kn, 3)
        tx(f, '拼多多真正靠的是什么？', 1300, 760, 44, PDDR, a * kn, 'serif_black', 'l', glow=0.3)


# ============================================================== B 竞争优势 · 喜诗 × 苹果
def draw_B(f, t, K):
    c = K.c
    dimcard(f, t, K, 'B', '竞争优势', '凭什么把价值留在自己手里？', ['see', 'ap'], COL_B, c('b1') - 0.05)
    # 1 B1 行业格局：池子
    a = shot(t, c('b1'), c('b2'))
    if a:
        tx(f, 'B1', 300, 220, 72, COL_B, a, 'num', 'l', glow=0.6)
        tx(f, '行业格局 · 中观的“池子”', 420, 220, 46, WHITE, a, 'serif_black', 'l')
        pool(f, t, 640, 590, 320, 150, COL_B, a, 0.5)
        sh = ramp(t, c('b1s'), 0.6)
        for i in range(5):
            an = i * 2 * math.pi / 5 + t * 0.3
            x, y = 640 + 190 * math.cos(an), 590 + 80 * math.sin(an)
            lit_i = 1.0 if i == 0 else sh
            f.disc((x, y), 22, COL_B, a * (0.35 + 0.65 * lit_i), glow=0.6 * lit_i)
        tx(f, '同行可能共享', 640, 820, 36, COL_B, a * sh, 'sans_black')
        for i, s in enumerate(['集中格局与定价纪律', '准入门槛', '有效规模', '产业链议价权']):
            ki = ramp(t, c('b1m') + i * 0.5, 0.4)
            chip(f, 1150, 380 + i * 110, s, COL_B, a * ki, 32, 'l')
        tx(f, '≠ 某一家公司更强', 1170, 830, 36, RED, a * ramp(t, c('b1s') + 1.0, 0.5), 'sans_black', 'l')
    # 2 B2 护城河：需求侧 / 供给侧 / 反定位
    a = shot(t, c('b2'), c('out'))
    if a:
        tx(f, 'B2', 300, 200, 72, COL_B, a, 'num', 'l', glow=0.6)
        tx(f, '企业内生护城河 · 微观壁垒', 420, 200, 46, WHITE, a, 'serif_black', 'l')
        cx, cy = 960, 560
        km = ramp(t, c('b2') + 0.3, 0.8)
        for r in (150, 172):
            f.arc((cx, cy), r, 0, 2 * math.pi * km, COL_B, a * 0.8, 4)
        tx(f, '护城河', cx, cy, 50, COL_B, a * km, 'serif_black', glow=0.5)
        tx(f, '需求侧', 470, 330, 40, CYAN, a * ramp(t, c('dem'), 0.4), 'sans_black')
        for i, s in enumerate(['品牌心智', '身份象征', '转换成本', '网络效应']):
            chip(f, 470, 420 + i * 95, s, CYAN, a * ramp(t, c('dem') + 0.4 + i * 0.4, 0.4), 32)
        tx(f, '供给侧', 1450, 330, 40, GREEN, a * ramp(t, c('sup'), 0.4), 'sans_black')
        for i, s in enumerate(['规模成本', '稀缺资源', '专利与 IP', '组织能力']):
            chip(f, 1450, 420 + i * 95, s, GREEN, a * ramp(t, c('sup') + 0.4 + i * 0.4, 0.4), 32)
        kc = ramp(t, c('cp'), 0.5)
        chip(f, 960, 820, '反定位：对手模仿你，就伤到自己', GOLD, a * kc, 34)
    # 3 四个出口
    a = shot(t, c('out'), c('see'))
    if a:
        tx(f, '护城河 · 从四个出口兑现', 960, 210, 50, GOLD, a, 'serif_black', glow=0.4, gold=True)
        O = [('P', '↑', '价格更高', GREEN), ('Q', '↑', '销量与份额', CYAN), ('C', '↓', '成本更低', GOLD), ('K', '↓', '资本更省', VIOLET)]
        for i, (s, arw, nm, col) in enumerate(O):
            ki = ramp(t, c('o%d' % (i + 1)), 0.5)
            x = 390 + i * 380
            panel(f, x - 150, 340, x + 150, 760, col, a * ki, 0.6)
            tx(f, s, x - 30, 500, 170, col, a * ki, 'num', glow=0.7)
            up = arw == '↑'
            yy = 500 + (-1 if up else 1) * (20 + 18 * math.sin((t - c('o%d' % (i + 1))) * 4))
            arrow(f, (x + 80, 500 + (60 if up else -60)), (x + 80, yy + (-40 if up else 40)), col, a * ki, 6, 24)
            tx(f, nm, x, 680, 38, WHITE, a * ki, 'sans_black')
    # 4 喜诗：数字
    a = shot(t, c('see'), c('raise'))
    if a:
        icon_candy(f, 420, 450, 120, GOLD, a, 4)
        tx(f, '喜诗糖果', 420, 650, 60, WHITE, a, 'serif_black')
        tx(f, '1972 · 2500 万美元买下', 420, 730, 32, GOLD, a, 'sans_bold')
        base = 800
        k0 = ramp(t, c('p0'), 0.5)
        f.box(780, base - 14 * k0, 900, base, ORANGE, a * 0.85, 'add', glow=0.5)
        tx(f, '1972', 840, base + 36, 32, GREY, a * k0, 'num')
        tx(f, '< 500 万', 840, base - 54, 40, ORANGE, a * k0, 'sans_black')
        k1 = ramp(t, c('p1'), 1.0)
        f.box(1000, base - 230 * k1, 1120, base, GOLD, a * 0.9, 'add', glow=0.7)
        tx(f, '2007', 1060, base + 36, 32, GREY, a * k1, 'num')
        num(f, 1060, base - 230 * k1 - 44, '8200', '万', 48, GOLD, a * k1)
        tx(f, '年税前利润', 950, 300, 32, GREY, a * k0, 'sans_bold')
        ki = ramp(t, c('inv'), 0.6)
        f.box(1300, base - 20 * ki, 1420, base, CYAN, a * 0.9, 'add', glow=0.5)
        tx(f, '35 年追加', 1360, base + 36, 30, CYAN, a * ki, 'sans_bold')
        num(f, 1360, base - 20 * ki - 40, '3200', '万', 42, CYAN, a * ki)
        ks = ramp(t, c('sum'), 1.4)
        f.box(1540, base - 520 * ks, 1660, base, GOLD, a * 0.95, 'add', glow=1.0)
        tx(f, '累计赚回', 1600, base + 36, 30, GOLD, a * ks, 'sans_bold')
        num(f, 1600, base - 520 * ks - 50, '13.5', '亿', 60, GOLD, a * ks, glow=0.8)
    # 5 喜诗：提价测试 + 祈祷会
    a = shot(t, c('raise'), c('ap'))
    if a:
        tx(f, '提价测试', 480, 250, 52, GOLD, a, 'serif_black', glow=0.4)
        k = ramp(t, c('raise') + 0.3, 1.2)
        pts = [(220 + u * 520, 600 - 220 * u * k) for u in np.linspace(0, 1, 30)]
        f.poly(pts, GOLD, a, 5)
        tx(f, '价格', 760, 600 - 220 * k, 32, GOLD, a, 'sans_bold', 'l')
        for j in range(7):
            x = 250 + j * 70
            yy = 720 + 6 * math.sin(t * 3 + j)
            f.disc((x, yy - 26), 14, CYAN, a * 0.85)
            f.arc((x, yy + 10), 24, math.pi, 2 * math.pi, CYAN, a * 0.85, 3)
        tx(f, '客人还在', 480, 820, 36, CYAN, a * ramp(t, c('raise') + 1.2, 0.5), 'sans_black')
        kq = env(t, c('pray'), K.next, 0.5, 0.3)
        if kq > 0:
            panel(f, 900, 330, 1720, 760, GOLD, a * kq, 0.7)
            for i, s in enumerate(['涨价之前', '要是还得先开个祈祷会', '那就是门糟糕的生意']):
                ki = ramp(t, c('pray') + 1.0 + i * 0.6, 0.5)
                tx(f, s, 1310, 450 + i * 85, 50 if i else 44, WHITE if i else GREY, a * kq * ki, 'serif_black', glow=0.15)
            tx(f, '—— 巴菲特 · 2010 年接受 FCIC 访谈（大意）', 1680, 710, 28, GOLD, a * kq * ramp(t, c('pray') + 2.6, 0.5), 'sans_bold', 'r')
    # 6 苹果：B1 + B2 叠加
    a = shot(t, c('ap'), c('test'))
    if a:
        cx, cy = 700, 560
        icon_phone(f, cx, cy, 120, SILVER, a, 4)
        k1 = ramp(t, c('apb1'), 0.7)
        f.arc((cx, cy), 300, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k1, COL_B, a * 0.7, 3)
        tx(f, 'B1 · 高端市场高度集中', cx, cy - 330, 34, COL_B, a * k1, 'sans_black')
        k2 = ramp(t, c('apb2'), 0.7)
        f.arc((cx, cy), 210, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k2, GOLD, a, 5)
        rows = [('apb2', '品牌 · 身份感', 'P↑', GREEN), ('eco', '跨设备生态 · 很难离开', 'Q↑', CYAN), ('scale', '采购规模 · 效率', 'C↓ K↓', VIOLET)]
        for i, (q, s, o, col) in enumerate(rows):
            ki = ramp(t, c(q), 0.5)
            y = 380 + i * 150
            chip(f, 1120, y, 'B2', GOLD, a * ki, 30, 'l')
            tx(f, s, 1240, y, 40, WHITE, a * ki, 'sans_black', 'l')
            tx(f, o, 1700, y, 46, col, a * ki, 'num', 'r', glow=0.5)
        tx(f, '好几种优势 · 叠在一起', 1400, 830, 38, GOLD, a * ramp(t, c('scale') + 1.2, 0.5), 'serif_black', glow=0.3)
    # 7 四个反事实测试
    a = shot(t, c('test'), c('not'))
    if a:
        tx(f, '四个反事实测试', 960, 210, 52, GOLD, a, 'serif_black', glow=0.4, gold=True)
        T = [('提价测试', '提价后\n客户还留不留？'), ('重金复制', '对手砸钱\n能不能复制？'), ('织布机测试', '技术进步的好处\n归了谁？'), ('管理替换', '换普通管理层\n优势还在不在？')]
        for i, (h, q) in enumerate(T):
            ki = ramp(t, c('t%d' % (i + 1)), 0.5)
            x = 330 + i * 420
            panel(f, x - 180, 320 + (1 - ki) * 40, x + 180, 780, COL_B, a * ki, 0.6)
            tx(f, '%d' % (i + 1), x, 410, 90, COL_B, a * ki, 'num', glow=0.6)
            tx(f, h, x, 530, 44, WHITE, a * ki, 'sans_black')
            for j, line in enumerate(q.split('\n')):
                tx(f, line, x, 620 + j * 50, 32, GREY, a * ki, 'sans_bold')
    # 8 不等于护城河
    a = shot(t, c('not'), K.next - 0.05, 0.5, 0.3)
    if a:
        for i, s in enumerate(['低价', '高研发', '份额大', '规模大']):
            ki = ramp(t, c('not') + 0.5 + i * 0.45, 0.4)
            x = 390 + i * 330
            tx(f, s, x, 470, 72, WHITE, a * ki, 'serif_black')
            if ki > 0.5: cross(f, x, 470, 120, RED, a * 0.8, cl((ki - 0.5) * 2), 6)
        tx(f, '本身都不等于护城河', 960, 660, 62, GOLD, a * ramp(t, c('not') + 2.4, 0.5), 'serif_black', glow=0.5, gold=True)


# ============================================================== C 企业战略 · Costco × 拼多多 × 苹果
STRAT = [('C1', '冲浪', '持续创新 保持领先', 'c1'), ('C2', '单元复制', '跑通的模型 一个个铺开', 'c2'), ('C3', '价值深化', '同一个客户 贡献更多', 'c3'),
         ('C4', '效率重构', '改写生产与组织', 'c4'), ('C5', '耗竭补充', '补上储量、订单、专利', 'c5'), ('C6', '优势维护', '持续加固护城河', 'c6'),
         ('C7', '资本再配置', '钱挪到回报更高处', 'c7')]
STOPC = ['技术掉队', '新增利润减少', '单客价值见顶', '成本优势被追平', '盈利基础耗尽', '客户流失 定价权下降', '每股价值增长受限']


def flywheel(f, t, t0, cx, cy, R, nodes, col, a, size=34):
    rot = (t - t0) * 0.7
    for i, s in enumerate(nodes):
        an = -math.pi / 2 + i * 2 * math.pi / len(nodes)
        ki = ramp(t, t0 + i * 0.35, 0.4)
        x, y = cx + R * math.cos(an), cy + R * math.sin(an)
        f.circle((x, y), 66, col, a * ki, 3)
        tx(f, s, x, y, size, WHITE, a * ki, 'sans_black')
        if ki > 0.5:
            f.arc((cx, cy), R, an + 0.42, an + 2 * math.pi / len(nodes) - 0.42, col, a * 0.6, 3)
    for j in range(10):
        an = rot + j * math.pi / 5
        f.disc((cx + R * math.cos(an), cy + R * math.sin(an)), 6, GOLD, a * ramp(t, t0 + 1.6, 0.5), glow=1.0)


def draw_C(f, t, K):
    c = K.c
    dimcard(f, t, K, 'C', '企业战略', '必须持续做什么，利润才能维系与再生？', ['co', 'pdd', 'ap'], COL_C, c('c') - 0.05)
    # 1 七个动作：攻 守 配
    a = shot(t, c('c'), c('stop'))
    if a:
        groups = [('攻', 'atk', 0, 4, COL_C), ('守', 'def', 4, 6, C(120, 200, 255)), ('配', 'alc', 6, 7, GOLD)]
        y0 = 260
        for g, q, i0, i1, col in groups:
            kg = ramp(t, c(q), 0.4)
            gx = {0: 240, 4: 240, 6: 240}[i0]
            gy = y0 + {0: 0, 4: 330, 6: 520}[i0]
            tx(f, g, 180, gy + 40, 64, col, a * kg, 'sans_black', glow=0.6)
            for j in range(i0, i1):
                code, nm, s, cq = STRAT[j]
                kj = ramp(t, c(cq), 0.45)
                col_j = col
                if j < 4:
                    x = 280 + (j % 2) * 780; y = gy + (j // 2) * 140
                else:
                    x = 280 + (j - i0) * 780; y = gy
                panel(f, x, y, x + 720, y + 110, col_j, a * kj, 0.6)
                tx(f, code, x + 70, y + 56, 56, col_j, a * kj, 'num', glow=0.6)
                tx(f, nm, x + 150, y + 56, 42, WHITE, a * kj, 'sans_black', 'l')
                tx(f, s, x + 690, y + 56, 30, GREY, a * kj, 'sans_bold', 'r')
    # 2 如果停下来，会怎样？
    a = shot(t, c('stop'), c('co'))
    if a:
        k = ramp(t, c('stop'), 0.5)
        f.box(880, 250, 920, 400, WHITE, a * k * 0.85, 'add', glow=0.6)
        f.box(1000, 250, 1040, 400, WHITE, a * k * 0.85, 'add', glow=0.6)
        tx(f, '如果停下来，会怎样？', 960, 480, 60, GOLD, a * k, 'serif_black', glow=0.4, gold=True)
        for j, (code, nm, s, cq) in enumerate(STRAT):
            kj = ramp(t, c('stop') + 0.8 + j * 0.22, 0.4)
            x = 180 + j * 260
            tx(f, code, x + 100, 620, 44, COL_C, a * kj, 'num', glow=0.4)
            tx(f, nm, x + 100, 680, 30, WHITE, a * kj, 'sans_black')
            arrow(f, (x + 100, 712), (x + 100, 760), RED, a * kj * 0.8, 3, 12)
            for li, part in enumerate(STOPC[j].split(' ')):
                tx(f, part, x + 100, 800 + li * 40, 28, RED, a * kj, 'sans_bold')
    # 3 Costco：939 家
    a = shot(t, c('co'), c('share'))
    if a:
        icon_cart(f, 380, 400, 110, CYAN, a, 4)
        tx(f, 'Costco', 380, 590, 64, CYAN, a, 'num', glow=0.5)
        chip(f, 380, 690, 'C2 单元复制', COL_C, a * ramp(t, c('co') + 0.8, 0.4), 30)
        nshow = 939
        kn = (t - c('co') - 1.0) / (c('n') + 0.8 - c('co') - 1.0)
        for i in range(nshow):
            ki = cl(kn * nshow - i)
            if ki <= 0: break
            r, q = divmod(i, 40)
            x, y = 800 + q * 23, 240 + r * 22
            f.box(x, y, x + 14, y + 14, CYAN, a * 0.85 * ki, 'add', glow=0.3)
        v = counter(t, c('n'), 1.2, 0, 939)
        kk = ramp(t, c('n'), 0.4)
        num(f, 1270, 890, '%d' % round(v), ' 家仓储店', 64, CYAN, a * kk, glow=0.5)
        tx(f, '2026 财年末 · 全球', 1270, 810, 30, GREY, a * kk, 'sans_bold')
    # 4 Costco：飞轮 + 续费率
    a = shot(t, c('share'), c('fee'))
    if a:
        flywheel(f, t, c('share'), 620, 560, 230, ['低价', '会员', '规模', '低成本'], CYAN, a)
        tx(f, '规模红利 · 让给会员', 620, 560, 32, GOLD, a * ramp(t, c('share') + 1.2, 0.5), 'sans_bold')
        kr = ramp(t, c('renew'), 0.5)
        v = counter(t, c('renew'), 1.4, 80, 92.3)
        tx(f, '美国和加拿大 · 会员续费率', 1350, 420, 36, GREY, a * kr, 'sans_bold')
        num(f, 1350, 560, '%.1f' % v, '%', 150, GOLD, a * kr, glow=0.7)
        chip(f, 1350, 720, 'C6 优势维护', COL_C, a * ramp(t, c('renew') + 0.8, 0.4), 32)
    # 5 Costco：会员费 vs 净利润；B2 与 C6 是一体两面
    a = shot(t, c('fee'), c('pdd'))
    if a:
        base = 760
        tx(f, '2026 财年', 560, 870, 32, GREY, a, 'sans_bold')
        k1 = ramp(t, c('fee') + 0.3, 0.8); k2 = ramp(t, c('fee') + 1.2, 0.8)
        f.box(380, base - 300 * k1, 520, base, CYAN, a * 0.85, 'add', glow=0.6)
        num(f, 450, base - 300 * k1 - 44, '59', ' 亿美元', 44, CYAN, a * k1)
        tx(f, '会员费', 450, base + 40, 32, CYAN, a * k1, 'sans_bold')
        f.box(600, base - 460 * k2, 740, base, GOLD, a * 0.85, 'add', glow=0.6)
        num(f, 670, base - 460 * k2 - 44, '92', ' 亿美元', 44, GOLD, a * k2)
        tx(f, '净利润', 670, base + 40, 32, GOLD, a * k2, 'sans_bold')
        tx(f, '≈ 2/3', 860, base - 300, 56, WHITE, a * ramp(t, c('fee') + 2.4, 0.5), 'num', 'l', glow=0.4)
        kt = ramp(t, c('two'), 0.5)
        if kt > 0:
            (x1, y1), (x2, y2) = (1180, 420), (1560, 420)
            for (xx, yy), code, nm, col in [((x1, y1), 'B2', '规模成本', COL_B), ((x2, y2), 'C6', '让利会员', COL_C)]:
                f.box(xx - 120, yy - 70, xx + 120, yy + 70, col, a * kt * 0.18, 'add')
                f.poly([(xx - 120, yy - 70), (xx + 120, yy - 70), (xx + 120, yy + 70), (xx - 120, yy + 70), (xx - 120, yy - 70)], col, a * kt, 3)
                tx(f, code, xx, yy - 20, 56, col, a * kt, 'num', glow=0.5)
                tx(f, nm, xx, yy + 38, 30, WHITE, a * kt, 'sans_bold')
            pts = [(x1, y1 + 60), (x1, y1 + 140), (x2, y2 + 140), (x2, y2 + 60)]
            f.poly(pts, GOLD, a * ramp(t, c('two') + 0.8, 0.5), 3)
            tx(f, '一回事的两面', (x1 + x2) / 2, y1 + 190, 40, GOLD, a * ramp(t, c('two') + 1.0, 0.5), 'sans_black')
            tx(f, '不能算成两份利润', (x1 + x2) / 2, y1 + 260, 34, RED, a * ramp(t, c('two') + 2.6, 0.5), 'sans_bold')
    # 6 拼多多：效率重构 + Temu
    a = shot(t, c('pdd'), c('red'))
    if a:
        icon_parcel(f, 260, 330, 60, PDDR, a, 3)
        tx(f, '拼多多', 340, 330, 48, PDDR, a, 'serif_black', 'l', glow=0.3)
        chip(f, 640, 330, 'C4 效率重构', COL_C, a * ramp(t, c('pdd') + 0.5, 0.4), 30, 'l')
        kc = ramp(t, c('chain'), 1.0)
        old = ['工厂', '品牌商', '代理', '渠道', '消费者']
        ao = a * (1 - kc)
        for i, s_ in enumerate(old):
            x = 150 + i * 200
            chip(f, x, 540 - 40 * kc, s_, PDDR if i in (0, 4) else GREY, ao, 30)
            if i < 4: arrow(f, (x + 55, 540 - 40 * kc), (x + 140, 540 - 40 * kc), GREY, ao * 0.6, 3, 12)
        an = a * kc
        for i, s_ in enumerate(['工厂', '平台', '消费者']):
            x = 200 + i * 340
            chip(f, x, 560, s_, PDDR, an, 34)
            if i < 2: arrow(f, (x + 80, 560), (x + 250, 560), PDDR, an, 4, 16)
        tx(f, '拼单 · 算法分发 · 工厂直连', 560, 650, 34, WHITE, a * ramp(t, c('pdd') + 1.0, 0.5), 'sans_bold')
        kt = ramp(t, c('temu'), 0.6)
        chip(f, 1200, 330, 'C3 价值深化与延展', COL_C, a * kt, 30, 'l')
        p0, p1 = (1240, 720), (1700, 720)
        pts = [(lerp(p0[0], p1[0], u), p0[1] - 200 * math.sin(math.pi * u)) for u in np.linspace(0, ramp(t, c('temu') + 0.3, 1.2), 30)]
        f.poly(pts, PDDR, a * kt, 4)
        for j in range(6):
            f.disc((1240 + (j % 3) * 30 - 30, 760 + (j // 3) * 30), 8, PDDR, a * kt * 0.8)
        tx(f, '供应链组织能力', 1240, 850, 28, GREY, a * kt, 'sans_bold')
        tx(f, 'Temu', 1700, 660, 52, PDDR, a * ramp(t, c('temu') + 1.3, 0.5), 'num', glow=0.5)
        tx(f, '海外', 1700, 760, 30, GREY, a * ramp(t, c('temu') + 1.3, 0.5), 'sans_bold')
    # 7 拼多多：红海里守心智也要花钱
    a = shot(t, c('red'), c('ap'))
    if a:
        for j in range(4):
            pts = [(80 + x * 22, 860 - 50 * j - 22 * math.sin(x * 0.25 + t * 1.6 + j)) for x in range(80)]
            f.poly(pts, RED, a * 0.35 * ramp(t, c('red'), 0.6), 3)
        tx(f, '电商 · 一片红海', 520, 250, 48, RED, a, 'serif_black', glow=0.3)
        chip(f, 520, 340, 'C6 守住“便宜”心智 · 也要花钱', COL_C, a * ramp(t, c('red') + 1.0, 0.4), 30)
        ks = ramp(t, c('sub'), 0.5)
        tx(f, '2025 · 宣布“千亿扶持”', 520, 500, 40, WHITE, a * ks, 'sans_black')
        tx(f, '未来三年 · 超 1000 亿元资金和流量', 520, 570, 32, GREY, a * ks, 'sans_bold')
        base = 760
        kr = ramp(t, c('rev'), 0.8)
        f.box(1100, base - 380 * kr, 1260, base, PDDR, a * 0.85, 'add', glow=0.6)
        num(f, 1180, base - 380 * kr - 46, '4318', ' 亿元', 46, PDDR, a * kr)
        tx(f, '营收 +10%', 1180, base + 40, 32, GREEN, a * kr, 'sans_black')
        kn = ramp(t, c('ni'), 0.8)
        hgt = lerp(110, 98, kn) * (ramp(t, c('ni') - 0.6, 0.5))
        f.box(1420, base - hgt, 1580, base, GOLD, a * 0.85, 'add', glow=0.6)
        num(f, 1500, base - hgt - 46, '994', ' 亿元', 46, GOLD, a * ramp(t, c('ni') - 0.6, 0.5))
        tx(f, '净利润 −12%', 1500, base + 40, 32, RED, a * kn, 'sans_black')
        tx(f, '2025 年', 1340, 280, 32, GREY, a * kr, 'sans_bold')
        arrow(f, (1300, 420), (1300, 330), GREEN, a * kr, 5, 18)
        arrow(f, (1640, 560), (1640, 650), RED, a * kn, 5, 18)
    # 8 苹果：服务 + 生态 + 回购
    a = shot(t, c('ap'), c('cap'))
    if a:
        cx, cy = 520, 540
        icon_phone(f, cx, cy, 110, SILVER, a, 4)
        ks = ramp(t, c('svc'), 0.8)
        for j in range(5):
            an = (t - c('svc')) * 0.5 + j * 2 * math.pi / 5
            f.disc((cx + 230 * math.cos(an), cy + 230 * math.sin(an)), 16, COL_C, a * ks, glow=0.8)
        f.arc((cx, cy), 230, 0, 2 * math.pi * ks, COL_C, a * 0.4, 2)
        chip(f, cx, 230, 'C3 服务做深每个用户', COL_C, a * ks, 30)
        tx(f, '2026 财年 · 服务收入', cx, 830, 30, GREY, a * ks, 'sans_bold')
        num(f, cx, 890, '1233', ' 亿美元', 56, COL_C, a * ks)
        kc = ramp(t, c('chip'), 0.5)
        chip(f, cx + 330, 400, 'C6 芯片 + 系统', COL_C, a * kc, 28, 'l')
        kb = ramp(t, c('bb'), 0.5)
        chip(f, 1080, 230, 'C7 持续回购', GOLD, a * kb, 30, 'l')
        base = 760
        k1 = ramp(t, c('sh'), 0.6); k2 = ramp(t, c('sh') + 1.6, 0.9)
        f.box(1100, base - 420 * k1, 1260, base, SILVER, a * 0.55, 'add', glow=0.4)
        num(f, 1180, base - 420 * k1 - 44, '263', ' 亿股', 44, SILVER, a * k1)
        tx(f, '2012 财年末', 1180, base + 40, 28, GREY, a * k1, 'sans_bold')
        f.box(1420, base - 232 * k2, 1580, base, GOLD, a * 0.8, 'add', glow=0.7)
        num(f, 1500, base - 232 * k2 - 44, '145', ' 亿股', 44, GOLD, a * k2)
        tx(f, '2026 财年末', 1500, base + 40, 28, GREY, a * k2, 'sans_bold')
        stamp(f, t, c('sh2'), '−45%', 1660, 360, 48, GOLD, t1=K.next)
        tx(f, '拆股调整后', 1340, 860, 24, DIM, a * k1, 'sans_bold')
    # 9 投入的性质：可以等 vs 必须投
    a = shot(t, c('cap'), K.next - 0.05, 0.5, 0.3)
    if a:
        for i, s in enumerate(['维持性', '增长性', '强制性', '失败风险']):
            km = eio((t - c('pipe') + 0.3) / 0.8)
            chip(f, 390 + i * 380, lerp(500, 250, km), s, GOLD, a * ramp(t, c('cap') + i * 0.6, 0.4), int(lerp(46, 34, km)))
        tx(f, '投入的性质', 960, 330, 52, WHITE, a * ramp(t, c('cap'), 0.5) * (1 - ramp(t, c('pipe') - 0.3, 0.4)), 'serif_black')
        tx(f, '停下来，伤得有多快？', 960, 680, 44, RED, a * ramp(t, c('cap') + 3.2, 0.5) * (1 - ramp(t, c('pipe') - 0.3, 0.4)), 'sans_black')
        kp = ramp(t, c('pipe'), 0.5)
        for j, (lab, col, forced) in enumerate([('可以等好机会', GREEN, False), ('必须年年投才能保命', RED, True)]):
            y = 480 + j * 230
            x0, x1 = 300, 1350
            f.line((x0, y - 30), (x1, y - 30), col, a * kp, 3)
            f.line((x0, y + 30), (x1, y + 30), col, a * kp, 3)
            tx(f, '100 亿', x0 - 30, y, 40, GOLD, a * kp, 'num', 'r')
            if forced:
                for q in range(14):
                    u = ((t * 0.8 + q / 14) % 1.0)
                    f.disc((x0 + u * (x1 - x0), y), 9, col, a * kp, glow=0.6)
            else:
                f.circle((x0 + 520, y), 40, col, a * kp, 4)
                f.line((x0 + 490, y), (x0 + 550, y), col, a * kp, 6)
                for q in range(4):
                    f.disc((x0 + 80 + q * 70, y), 9, col, a * kp * 0.7, glow=0.3)
            tx(f, lab, 1400, y, 42, col, a * ramp(t, c('pipe') + 0.6 * j, 0.5), 'sans_black', 'l')
        tx(f, '这两门生意，完全不一样', 960, 880, 48, GOLD, a * ramp(t, c('pipe2'), 0.5), 'serif_black', glow=0.4, gold=True)


# ============================================================== 负向动力学 · 卡夫亨氏 × 柯达
def castle(f, x, y, s, col, a):
    """城堡 + 护城河"""
    f.poly([(x - s, y + 0.5 * s), (x - s, y - 0.3 * s), (x - 0.6 * s, y - 0.3 * s), (x - 0.6 * s, y - 0.6 * s), (x - 0.3 * s, y - 0.6 * s),
            (x - 0.3 * s, y - 0.3 * s), (x + 0.3 * s, y - 0.3 * s), (x + 0.3 * s, y - 0.6 * s), (x + 0.6 * s, y - 0.6 * s),
            (x + 0.6 * s, y - 0.3 * s), (x + s, y - 0.3 * s), (x + s, y + 0.5 * s)], col, a, 3, True)
    f.poly(rrect_pts(x - 0.18 * s, y + 0.1 * s, x + 0.18 * s, y + 0.5 * s, 0.15 * s), col, a, 3, True)
    f.arc((x, y + 0.5 * s), 1.6 * s, math.radians(10), math.radians(170), CYAN, a * 0.8, 5)
    f.arc((x, y + 0.5 * s), 1.75 * s, math.radians(10), math.radians(170), CYAN, a * 0.4, 3)


def draw_neg(f, t, K):
    c = K.c
    a = env(t, K.hit, c('mir') - 0.05, 0.04, 0.45)
    if a:
        k = eo((t - K.hit) / 0.7)
        tx(f, '负向动力学', 960, 430, int(120 * (1.25 - 0.25 * k)), RED, a, 'serif_black', glow=0.8)
        tx(f, '为什么会亏钱？', 960, 560, 46, WHITE, a * ramp(t, K.hit + 0.4, 0.6), 'sans_bold')
        x = 700
        for i, key in enumerate(['kh', 'kod']):
            kc = ramp(t, K.hit + 0.8 + i * 0.25, 0.5)
            cc, ic, nm = CO[key]
            ICONS[ic](f, 760 + i * 300, 660, 24, cc, a * kc, 2)
            tx(f, nm, 800 + i * 300, 660, 40, cc, a * kc, 'serif_black', 'l', glow=0.4)
    # 1 镜像：每个维度的失效方式
    a = shot(t, c('mir'), c('kh'))
    if a:
        km = ramp(t, c('mir'), 0.8)
        red = {m: km for m, _ in MODELS}
        board(f, t, 290, c('mir') - 0.2, a, None, red=red, cw=118, ch=100)
        F = [('A', '外部机会', ['无利润繁荣', '景气反转'], 'fa'), ('B', '竞争优势', ['格局坍塌', '范式绕过'], 'fb'), ('C', '企业战略', ['战略自毁', '资本错配'], 'fc')]
        for i, (L, nm, items, q) in enumerate(F):
            ki = ramp(t, c(q), 0.5)
            x = 400 + i * 560
            tx(f, L, x - 120, 560, 110, RED, a * ki, 'num', glow=0.7)
            tx(f, nm, x + 40, 520, 40, WHITE, a * ki, 'serif_black', 'l')
            for j, it in enumerate(items):
                tx(f, '× ' + it, x + 40, 600 + j * 64, 38, mix(RED, WHITE, 0.3), a * ramp(t, c(q) + 0.3 + j * 0.3, 0.4), 'sans_black', 'l')
    # 2 卡夫亨氏：合并 → 零基预算 → 利润率好看 → 剪到品牌
    a = shot(t, c('kh'), c('chain'))
    if a:
        km = ramp(t, c('m'), 1.0)
        icon_jar(f, 300 + 90 * km, 380, 70, VIOLET, a, 4)
        icon_jar(f, 560 - 90 * km, 380, 70, C(255, 90, 90), a, 4)
        tx(f, '2015 · 伯克希尔 + 3G 资本', 430, 520, 34, GREY, a * km, 'sans_bold')
        tx(f, '卡夫 + 亨氏', 430, 580, 46, WHITE, a * km, 'serif_black')
        kz = ramp(t, c('zbb'), 0.5)
        chip(f, 430, 690, 'C4 零基预算', COL_C, a * kz, 34)
        tx(f, '每一笔开支 从零论证', 430, 770, 30, GREY, a * kz, 'sans_bold')
        ku = ramp(t, c('up'), 0.6)
        bars = [('原料', 200), ('人工', 160), ('管理', 140), ('品牌维护', 150), ('研发', 110)]
        kc = ramp(t, c('cut'), 1.0)
        for i, (nm, h) in enumerate(bars):
            x = 900 + i * 150
            cut = (0.35 * ku if nm in ('人工', '管理') else 0) + (0.6 * kc if nm == '品牌维护' else 0) + (0.3 * kc if nm == '研发' else 0)
            hh = h * (1 - cut)
            col = RED if nm in ('品牌维护', '研发') and kc > 0.1 else VIOLET
            f.box(x, 760 - hh, x + 90, 760, col, a * 0.75, 'add', glow=0.4)
            tx(f, nm, x + 45, 800, 28, col, a, 'sans_bold')
        if t < c('chain') - 0.3:
            sx = lerp(1000, 1390, kc)
            icon_scissors(f, sx, 560 - 120 * ku, 60, WHITE, a, 4, 0.15 + 0.3 * abs(math.sin(t * 9)))
        pts = [(1650 + u * 150, 520 - u * 180 * ku) for u in np.linspace(0, 1, 20)]
        f.poly(pts, GREEN, a * ku, 5)
        tx(f, '利润率', 1725, 560, 30, GREEN, a * ku, 'sans_bold')
        tx(f, '养品牌必须花的钱', 1200, 880, 38, RED, a * kc, 'sans_black')
    # 3 因果链 C4 → C6 → B2；减值 154 亿
    a = shot(t, c('chain'), c('wb'))
    if a:
        kc = ramp(t, c('chain'), 0.5)
        xs = [420, 960, 1500]
        for i, (m, nm, col) in enumerate([('C4', '降本', COL_C), ('C6', '挤掉维护', COL_C), ('B2', '护城河变浅', COL_B)]):
            ki = ramp(t, c('chain') + i * 0.8, 0.5)
            rd = ramp(t, c('chain') + 0.8 + i * 0.8, 0.5)
            cc = mix(col, RED, rd)
            panel(f, xs[i] - 170, 260, xs[i] + 170, 460, cc, a * ki, 0.6)
            tx(f, m, xs[i], 330, 80, cc, a * ki, 'num', glow=0.6)
            tx(f, nm, xs[i], 415, 38, WHITE, a * ki, 'sans_black')
            if i == 2 and rd > 0.3:
                f.poly([(xs[i] - 140, 280), (xs[i] - 40, 360), (xs[i] + 10, 330), (xs[i] + 150, 440)], RED, a * rd, 4)
            if i < 2: arrow(f, (xs[i] + 180, 360), (xs[i + 1] - 180, 360), RED, a * ki, 5, 22, ramp(t, c('chain') + i * 0.8 + 0.4, 0.5))
        ki = ramp(t, c('imp'), 0.3)
        tx(f, '2019.2', 700, 640, 56, GREY, a * ki, 'num', 'r')
        num(f, 740, 640, '−154', ' 亿美元减值', 110, RED, a * ki, 'l', 0.8)
    # 4 巴菲特：付了太多钱；拆分
    a = shot(t, c('wb'), c('kod'))
    if a:
        kq = env(t, c('wb'), c('split') - 0.1, 0.4, 0.4)
        if kq > 0:
            panel(f, 460, 330, 1460, 690, VIOLET, a * kq, 0.7)
            tx(f, '我们为卡夫付了太多钱', 960, 500, 64, WHITE, a * kq * ramp(t, c('wb') + 1.4, 0.5), 'serif_black', glow=0.15)
            tx(f, '—— 巴菲特 · 2019 年接受 CNBC 采访', 1400, 630, 30, VIOLET, a * kq * ramp(t, c('wb') + 2.0, 0.5), 'sans_bold', 'r')
        ks = ramp(t, c('split'), 0.8)
        if ks > 0:
            ka = a * ramp(t, c('split'), 0.4)
            icon_jar(f, 960 - 180 * ks, 500, 110, VIOLET, ka, 4)
            icon_jar(f, 960 + 180 * ks, 500, 110, C(255, 90, 90), ka, 4)
            f.line((960, 340), (960, 680), RED, ka * (1 - ks * 0.5), 3)
            datecard(f, t, c('split') + 0.4, 1300, 420, '2025.9', '宣布一分为二', RED, K.next, 60)
    # 5 柯达：护城河被绕过
    a = shot(t, c('kod'), c('ap'))
    if a:
        kp = ramp(t, c('px'), 1.2)
        film_a = a * (1 - 0.8 * ramp(t, c('byp'), 0.6))
        icon_film(f, 400, 400, 110, KOD, film_a * (1 - 0.7 * kp), 4, roll=t * 2)
        if kp > 0:
            rng = np.random.default_rng(8)
            for j in range(90):
                px, py = 400 + rng.uniform(-150, 150), 400 + rng.uniform(-80, 80)
                d = kp * rng.uniform(40, 300)
                f.box(px + d, py - d * 0.3, px + d + 10, py - d * 0.3 + 10, KOD, film_a * (1 - kp * 0.7) * 0.9)
        tx(f, '每按一次快门 · 赚一笔钱', 400, 600, 34, KOD, film_a, 'sans_bold')
        kc = ramp(t, c('cam'), 0.5)
        icon_camera(f, 400, 790, 60, KOD, film_a * kc, 3)
        tx(f, '1975 · 柯达工程师造出第一台数码相机', 480, 790, 32, WHITE, film_a * kc, 'sans_bold', 'l')
        kb = ramp(t, c('byp'), 0.6)
        castle(f, 1250, 470, 150, KOD, a * kb)
        kr = ramp(t, c('byp') + 0.6, 1.6)
        pts = [(900 + u * 760, 820 - 120 * math.sin(u * math.pi) - 0 * u) for u in np.linspace(0, kr, 40)]
        f.poly(pts, CYAN, a * kb, 6)
        if kr > 0.5: tx(f, '数码', 1250, 760, 40, CYAN, a * kb, 'sans_black', glow=0.5)
        tx(f, '没有被攻破 · 而是被绕过', 1250, 210, 46, WHITE, a * ramp(t, c('byp') + 1.0, 0.5), 'serif_black')
        stamp(f, t, c('bk') + 0.2, '2012.1 破产保护', 1600, 400, 42, RED, t1=c('ap') - 0.1)
    # 6 同样的问题，摆在苹果面前
    a = shot(t, c('ap'), c('dom'))
    if a:
        icon_phone(f, 960, 500, 130, SILVER, a, 4)
        g = 0.5 + 0.5 * math.sin((t - c('ap')) * 2)
        ka = ramp(t, c('ap') + 1.0, 1.0)
        for j in range(24):
            a0 = j * 2 * math.pi / 24
            if j in (5, 6, 7) and ka > 0.3: continue
            f.arc((960, 500), 260, a0, a0 + 0.18, GOLD, a * 0.8, 4)
        tx(f, '?', 1240, 330, 120, GOLD, a * ka * (0.7 + 0.3 * g), 'num', glow=0.8)
        tx(f, '如果下一代交互离开了手机屏幕？', 960, 830, 46, WHITE, a * ramp(t, c('ap') + 1.4, 0.5), 'serif_black')
    # 7 多米诺：连锁反应
    a = shot(t, c('dom'), K.next - 0.05, 0.5, 0.3)
    if a:
        tx(f, '风险 · 从来不只在一个维度', 960, 220, 50, RED, a, 'serif_black', glow=0.4)
        D = [('A2', '景气高点', 'd1', COL_A), ('C7 + C2', '借钱扩产', 'd1', COL_C), ('B1', '格局恶化', 'd2', COL_B), ('L0', '流动性', 'd3', RED)]
        for i, (m, s, q, col) in enumerate(D):
            t0 = c(q) + (0.9 if i == 1 else 0)
            ki = ramp(t, t0, 0.5)
            fall = ramp(t, c(D[i + 1][2]) + (0.9 if i == 0 else 0), 0.5) if i < 3 else 0
            x = 360 + i * 400
            ang = fall * 0.5
            w, h = 46, 240
            pts = [(-w / 2, 0), (w / 2, 0), (w / 2, -h), (-w / 2, -h)]
            ca, sa = math.cos(ang), math.sin(ang)
            rp = [(x + px * ca - py * sa, 720 + px * sa + py * ca) for px, py in pts]
            f.fill(rp, col, a * ki * 0.35, 'add', glow=0.4)
            f.poly(rp, col, a * ki, 3, True)
            tx(f, m, x, 790, 40, col, a * ki, 'num', glow=0.4)
            tx(f, s, x, 850, 34, WHITE, a * ki, 'sans_black')


# ============================================================== L0—L5 生意质量检验
def draw_L(f, t, K):
    c = K.c
    card(f, t, K, 'L0 — L5', '生意质量 · 六层往上问', GOLD, c('intro') - 0.1, 'QUALITY  CHECK')
    a = shot(t, c('intro') - 0.1, K.next - 0.05, 0.5, 0.3)
    if not a: return
    ql = ['l0', 'l1', 'l2', 'l3', 'l4', 'l5']
    ap = [c('intro') + 0.4 + i * 0.18 for i in range(6)]
    cur = -1
    for i in range(6):
        if t >= c(ql[i]): cur = i
    lit = [(1.0 if i == cur else 0.25 * ramp(t, c(ql[i]), 0.5)) for i in range(6)]
    ys = stack(f, t, 420, 820, 360, 104, ap, lit, a, labels=False)
    for i in range(6):
        L = LAYERS[i]
        on = ramp(t, c(ql[i]), 0.4)
        tx(f, L['n'], 650, ys[i], 36, L['col'], a * max(0.35, on), 'num', 'l', glow=0.4 * (i == cur))
        tx(f, L['name'], 720, ys[i], 32, WHITE, a * max(0.35, on) * (1 if i == cur else 0.7), 'sans_black', 'l')
    tx(f, '为什么赚钱 → 赚得有多好', 420, 160, 38, GOLD, a * env(t, c('intro'), c('l0'), 0.4, 0.4), 'serif_black', glow=0.3)
    # 右侧：当前层的说明
    X = 1000
    if cur < 0:
        tx(f, 'A · B · C', X + 380, 420, 64, GOLD, a * ramp(t, c('intro'), 0.5), 'num', glow=0.5)
        tx(f, '为什么赚钱', X + 380, 500, 40, WHITE, a * ramp(t, c('intro'), 0.5), 'sans_black')
        tx(f, 'L0 — L5', X + 380, 640, 64, GOLD, a * ramp(t, c('intro') + 1.6, 0.5), 'num', glow=0.5)
        tx(f, '这种赚钱方式有多优质', X + 380, 720, 40, WHITE, a * ramp(t, c('intro') + 1.6, 0.5), 'sans_black')
        return
    L = LAYERS[cur]
    t0 = c(ql[cur]); t1 = c(ql[cur + 1]) if cur < 5 else K.next
    ka = a * env(t, t0, t1, 0.4, 0.3)
    tx(f, L['n'], X, 230, 90, L['col'], ka, 'num', 'l', glow=0.6)
    tx(f, L['name'], X + 150, 230, 56, WHITE, ka, 'serif_black', 'l')
    tx(f, L['q'], X, 320, 38, L['col'], ka, 'sans_black', 'l')
    def co_line(key, s, y, q0):
        kk = ka * ramp(t, q0, 0.5)
        cc, ic, nm = CO[key]
        ICONS[ic](f, X + 30, y, 26, cc, kk, 2)
        w = tx(f, nm, X + 74, y, 40, cc, kk, 'serif_black', 'l', glow=0.4)
        tx(f, s, X + 74 + w + 24, y, 32, WHITE, kk, 'sans_bold', 'l')
    if cur == 0:
        co_line('kod', '倒在了这一层', 450, t0 + 2.2)
        tx(f, '任何一次倒下 · 前面赚的都归零', X, 560, 34, RED, ka * ramp(t, t0 + 1.2, 0.5), 'sans_black', 'l')
    elif cur == 1:
        co_line('ap', '在这一层兑现', 450, t0 + 2.8)
        for i, o in enumerate(['P↑', 'Q↑', 'K↓']):
            tx(f, o, X + 40 + i * 160, 570, 60, [GREEN, CYAN, VIOLET][i], ka * ramp(t, t0 + 3.2 + i * 0.3, 0.4), 'num', 'l', glow=0.5)
    elif cur == 2:
        ko = ramp(t, c('oe'), 0.5)
        f.rich([('所有者盈余', GOLD, 'sans_black'), (' ≈ ', WHITE, 'sans_black'), ('净利润', WHITE, 'sans_black')], X, 420, 40, ka * ko, 'l', 0.3)
        f.rich([('+ ', GREEN, 'sans_black'), ('折旧摊销', GREEN, 'sans_black')], X + 60, 490, 36, ka * ramp(t, c('oe') + 2.6, 0.4), 'l')
        f.rich([('− ', RED, 'sans_black'), ('维持性资本开支', RED, 'sans_black')], X + 60, 550, 36, ka * ramp(t, c('oe') + 3.6, 0.4), 'l')
        f.rich([('− ', RED, 'sans_black'), ('必要营运资本', RED, 'sans_black')], X + 60, 610, 36, ka * ramp(t, c('oe') + 4.6, 0.4), 'l')
        tx(f, '巴菲特 · 1986 年致股东信', X, 680, 26, DIM, ka * ko, 'sans_bold', 'l')
        co_line('see', '几乎不用花钱维持', 780, c('l2s'))
    elif cur == 3:
        gx, gy, gw = X + 30, 440, 300
        km = ramp(t, t0 + 0.5, 0.5)
        cells = [('复利机器', GREEN), ('优质成熟', GOLD), ('低回报扩张', RED), ('收割 / 再配置', GREY)]
        for i, (s, col) in enumerate(cells):
            r, q = divmod(i, 2)
            x0, y0 = gx + q * (gw + 16), gy + r * 150
            hl = (i == 0 and ramp(t, c('l3c'), 0.4)) or (i == 1 and ramp(t, c('l3s'), 0.4)) or 0
            f.box(x0, y0, x0 + gw, y0 + 134, col, ka * km * (0.12 + 0.3 * hl), 'add', glow=0.6 * hl, r=12)
            f.poly(rrect_pts(x0, y0, x0 + gw, y0 + 134, 12), col, ka * km * (0.5 + 0.5 * hl), 2, True)
            tx(f, s, x0 + gw / 2, y0 + 45, 34, col, ka * km, 'sans_black')
        tx(f, '回报高', gx - 20, gy + 67, 24, GREY, ka * km, 'sans_bold', 'r')
        tx(f, '回报低', gx - 20, gy + 217, 24, GREY, ka * km, 'sans_bold', 'r')
        tx(f, '空间大', gx + gw / 2, gy - 30, 24, GREY, ka * km, 'sans_bold')
        tx(f, '空间小', gx + gw * 1.5 + 16, gy - 30, 24, GREY, ka * km, 'sans_bold')
        kc = ka * ramp(t, c('l3c'), 0.5)
        icon_cart(f, gx + gw / 2, gy + 100, 22, CYAN, kc, 2)
        ks = ka * ramp(t, c('l3s'), 0.5)
        icon_candy(f, gx + gw * 1.5 + 16, gy + 100, 22, GOLD, ks, 2)
        tx(f, '→ 钱交给伯克希尔', gx + gw * 1.5 + 16, gy + 330, 28, GOLD, ks, 'sans_bold')
    elif cur == 4:
        co_line('kh', '放大了错误', 450, c('l4k'))
        co_line('ap', '回购：价格低于价值才划算', 560, c('l4a'))
        kv = ka * ramp(t, c('l4a') + 1.4, 0.5)
        f.rich([('回购价', WHITE, 'sans_black'), (' < ', GREEN, 'sans_black'), ('内在价值', GOLD, 'sans_black')], X, 670, 44, kv, 'l', 0.4)
    elif cur == 5:
        tx(f, '竞争优势期 CAP', X, 450, 40, L['col'], ka, 'sans_black', 'l')
        kk = ramp(t, t0 + 1.0, 1.4)
        pts = [(X + u * 600, 640 - 140 * math.exp(-((u * 3) ** 2) * 0.3) * (1 if u < 0.6 else math.exp(-(u - 0.6) * 4))) for u in np.linspace(0, kk, 40)]
        f.poly(pts, L['col'], ka, 4)
        f.line((X, 660), (X + 620, 660), GREY, ka * 0.5, 1)
        tx(f, '超额回报 → 回归资本成本', X + 300, 700, 28, GREY, ka * kk, 'sans_bold')
        co_line('pdd', '持久性 · 还要时间验证', 800, c('l5p'))


# ============================================================== 估值映射
def draw_val(f, t, K):
    c = K.c
    card(f, t, K, '估值映射', '从经济利润 · 到企业价值', C(110, 175, 255), c('ev') + 0.2, 'VALUATION')
    a = shot(t, c('ev') + 0.2, K.next - 0.05, 0.5, 0.3)
    if not a: return
    k1 = ramp(t, c('ev') + 1.6, 0.6)
    parts = [('企业价值', GOLD, 'sans_black'), (' = ', WHITE, 'sans_black'), ('IC', CYAN, 'num'), (' + ', WHITE, 'sans_black'),
             ('Σ ', GOLD, 'serif_black'), ('EP', GOLD, 'num'), (' 现值', GOLD, 'sans_black')]
    f.rich(parts, 960, 230, 70, a * k1, glow=0.4)
    tx(f, '今天的投入资本', 840, 305, 26, CYAN, a * k1, 'sans_bold')
    tx(f, '未来每年经济利润', 1170, 305, 26, GOLD, a * k1, 'sans_bold')
    k2 = ramp(t, c('ps'), 0.6)
    parts = [('每股价值', GOLD, 'sans_black'), (' = ( ', WHITE, 'sans_black'), ('企业价值', GOLD, 'sans_black'), (' + 非经营资产 − 债务', WHITE, 'sans_black'),
             (' ) ÷ ', WHITE, 'sans_black'), ('股数', WHITE, 'sans_black')]
    f.rich(parts, 960, 390, 46, a * k2, glow=0.3)
    M = [('A', '空间多大', 'ma', COL_A), ('B', '利差多厚 · 优势期多长', 'mb', COL_B), ('C', '增量回报 · 投入多少', 'mc', COL_C), ('L', '现金流多可靠', 'ml', GOLD)]
    for i, (L, s, q, col) in enumerate(M):
        ki = ramp(t, c(q), 0.5)
        x = 300 + i * 440
        tx(f, L, x, 560, 90, col, a * ki, 'num', glow=0.6)
        tx(f, s, x, 650, 32, WHITE, a * ki, 'sans_black')
        arrow(f, (x, 500), (lerp(x, 960, 0.6), 430), col, a * ki * 0.6, 3, 14, ramp(t, c(q) + 0.3, 0.5))
    kg = ramp(t, c('g'), 0.6)
    f.rich([('g', GREEN, 'num'), (' ≈ ', WHITE, 'sans_black'), ('再投资率', CYAN, 'sans_black'), (' × ', WHITE, 'sans_black'), ('增量 ROIC', GOLD, 'sans_black')],
           960, 780, 60, a * kg, glow=0.4)
    tx(f, '没有高回报的再投资，增长只是在烧钱', 960, 870, 36, RED, a * ramp(t, c('burn'), 0.5), 'sans_black')


# ============================================================== 结语：六家公司 × 十一个模型
# 0 无 / 1 辅助 / 2 核心 / 3 待证 / -1 失效
GRID = {
    'see': {'B2': 2, 'C6': 1, 'C7': 2},
    'co':  {'B2': 2, 'C2': 2, 'C4': 1, 'C6': 2},
    'ap':  {'A1': 1, 'A2': 1, 'B1': 3, 'B2': 2, 'C1': 1, 'C2': 1, 'C3': 2, 'C4': 1, 'C6': 2, 'C7': 2},
    'pdd': {'A1': 3, 'A2': 1, 'B2': 3, 'C2': 1, 'C3': 3, 'C4': 2, 'C6': 2, 'C7': 1},
    'kh':  {'B2': -1, 'C4': -1, 'C6': -1, 'C7': -1},
    'kod': {'A1': -1, 'B2': -1, 'C1': -1},
}
ROWS = ['see', 'co', 'ap', 'pdd', 'kh', 'kod']
VERDICT = ['赢在品牌 · 极低维持成本', '赢在复制 · 让利会员', '赢在叠加 · 深化 · 回流', '趋势 + 效率 · 守心智要付费', '输在降本伤了护城河', '输在时间与技术绕过']


def draw_end(f, t, K, outro):
    c = K.c
    card(f, t, K, '回到坐标图', '六家公司 · 一张地图', GOLD, c('all') - 0.1, 'THE  MAP')
    a = shot(t, c('all') - 0.1, c('rare'))
    if a:
        cw, ch = 92, 62
        xs = board_xy(cw, 10, 30, cx=1130)
        y0 = 260
        for i, (m, nm) in enumerate(MODELS):
            col = MCOL[m]
            tx(f, m, xs[i], y0 - 50, 34, col, a * ramp(t, c('all') + i * 0.04, 0.4), 'num', glow=0.3)
        for r, key in enumerate(ROWS):
            q = 'r%d' % r
            kr = ramp(t, c(q), 0.5)
            y = y0 + r * 92
            cc, ic, nm = CO[key]
            ka = a * max(0.25, kr) * ramp(t, c('all') + r * 0.1, 0.4)
            ICONS[ic](f, 150, y, 22, cc, ka, 2)
            tx(f, nm, 190, y, 32, cc, ka, 'serif_black', 'l')
            for i, (m, _) in enumerate(MODELS):
                v = GRID[key].get(m, 0)
                x = xs[i]
                kk = ka * ramp(t, c(q) + 0.05 * i, 0.3) if kr > 0 else ka * 0.3
                f.poly(rrect_pts(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2, 8), GREY, a * 0.18, 1, True)
                if v == 0 or kk <= 0.01: continue
                col = RED if v < 0 else MCOL[m]
                if v == 2 or v < 0:
                    f.box(x - cw / 2 + 4, y - ch / 2 + 4, x + cw / 2 - 4, y + ch / 2 - 4, col, kk * 0.6, 'add', glow=0.6, r=6)
                    if v < 0: cross(f, x, y, 26, WHITE, kk, 1.0, 3)
                elif v == 1:
                    f.box(x - cw / 2 + 4, y - ch / 2 + 4, x + cw / 2 - 4, y + ch / 2 - 4, col, kk * 0.22, 'add', r=6)
                else:
                    for j in range(6):
                        f.line((x - cw / 2 + 8 + j * 14, y - ch / 2 + 6), (x - cw / 2 + 14 + j * 14, y - ch / 2 + 6), col, kk, 2)
                        f.line((x - cw / 2 + 8 + j * 14, y + ch / 2 - 6), (x - cw / 2 + 14 + j * 14, y + ch / 2 - 6), col, kk, 2)
                    f.box(x - cw / 2 + 4, y - ch / 2 + 4, x + cw / 2 - 4, y + ch / 2 - 4, col, kk * 0.15, 'add', r=6)
        kl = ramp(t, c('r0') + 0.5, 0.5)
        for j, (s, col) in enumerate([('核心', GOLD), ('辅助', GREY), ('待证', CYAN), ('失效', RED)]):
            x = 640 + j * 200
            f.box(x, 872, x + 40, 896, col, a * kl * (0.6 if j != 2 else 0.2), 'add', r=4)
            tx(f, s, x + 54, 884, 26, col, a * kl, 'sans_bold', 'l')
        # 判词：当前行高亮 + 一句话
        for r in range(6):
            if t < c('r%d' % r): continue
            nx = c('r%d' % (r + 1)) if r < 5 else c('rare') - 0.3
            kv = env(t, c('r%d' % r), nx, 0.3, 0.3)
            if kv <= 0: continue
            cc = RED if r >= 4 else CO[ROWS[r]][0]
            y = y0 + r * 92
            f.box(110, y - 40, 1740, y + 40, cc, a * kv * 0.07, 'add', r=10)
            tx(f, VERDICT[r], 1130, 800, 42, cc, a * kv, 'sans_black', glow=0.4)
    a = shot(t, c('rare'), c('fin'))
    if a:
        L = [('真正稀缺的，不只是今天能赚钱', WHITE, 'rare', 50), ('而是以合理的代价和风险', GREY, 'rare', 42), ('在足够长的时间里', GREY, 'rare', 42),
             ('持续获取 · 维护 · 再生经济利润', GOLD, 'rare', 52), ('再用好的资本配置，变成每股价值的复利', COL_C, 'rare2', 46)]
        for i, (s, col, q, sz) in enumerate(L):
            ki = ramp(t, c(q) + (i * 1.3 if q == 'rare' else 0), 0.6)
            tx(f, s, 960, 260 + i * 120, sz, col, a * ki, 'serif_black', glow=0.3 if col != GREY else 0, gold=(col == GOLD))
    a = shot(t, c('fin'), outro - 0.1)
    if a:
        tx(f, '模型匹配度 ≠ 投资评级', 960, 330, 56, WHITE, a, 'serif_black')
        tx(f, '再好的生意，也要一个合理的价格', 960, 430, 46, GOLD, a * ramp(t, c('fin') + 1.5, 0.5), 'serif_black', gold=True)
        kq = ramp(t, c('fin2'), 0.6)
        tx(f, '它的利润，从哪里来？', 960, 600, 60, WHITE, a * kq, 'serif_black', glow=0.2)
        for i, (L, col) in enumerate([('A', COL_A), ('B', COL_B), ('C', COL_C)]):
            tx(f, L, 780 + i * 180, 720, 100, col, a * ramp(t, c('fin2') + 1.2 + i * 0.25, 0.4), 'num', glow=0.7)
        tx(f, '又会从哪里漏走？', 960, 850, 52, RED, a * ramp(t, c('fin2') + 3.0, 0.5), 'serif_black', glow=0.3)
