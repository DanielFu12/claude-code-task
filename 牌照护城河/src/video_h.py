"""《谁拥有合法的收费站？｜牌照与特许经营》横版分镜（1920×1080 · 30fps）。
与竖版共用旁白、配乐、时间线、字幕切分和片尾粒子；每个场景按 16:9 重新构图。
python3 src/video_h.py work still t1 t2 ... / chunk f0 f1 out.mp4 / nf / audit t0 t1 step out.json
直接读竖版 work/ 里的时间线和 hits.json；抽帧输出为 work/hstill_*.png。
"""
import os, sys
os.environ['ORIENT'] = 'h'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video as V
from video import *          # 引擎、时间线函数、通用小部件（W, H 已是 1920×1080）
import engine as _e

CY = 470          # 画面主体中心
SUB_Y = 960       # 字幕中心
SRC_Y, CRED_Y = 1032, 1062
CX2 = 1440        # 右栏中心


def credit(cv, key, a=1.0, y=None):
    c = CREDIT.get(key)
    if not c: return
    s = ('视频' if key.startswith('v_') else '图') + '：%s · %s · Wikimedia Commons' % (c.get('artist', '')[:34], c.get('license', ''))
    text(cv, s, 56, CRED_Y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


def source(cv, s, a=1.0, y=None):
    text(cv, s, 56, SRC_Y, 'sans_light', 24, GREY, anchor='l', alpha=0.8 * a)


def side_fade(cv, x1, a0=0.55):
    """左侧人物照片的右缘渐隐到底色"""
    x = np.linspace(0, 1, x1, dtype=np.float32)[None, :, None]
    cv[:, :x1] *= (1 - 0.92 * np.clip((x - a0) / (1 - a0), 0, 1))


def vframe_h(cv, clip, t, t0, x0, y0, w, a=1.0, z0=1.0, z1=1.06, dur=6.0, edge=GOLD, **g):
    """视频放进 16:9 窗口，背后铺同一画面的虚化放大版"""
    if a <= 0.003: return
    f = grade(clip.get(t - t0), **g); zz = z0 + (z1 - z0) * ease(lin(t, t0, t0 + dur))
    small = cover(f, W // 6, H // 6, 1.0)
    bgi = cv2.resize(cv2.GaussianBlur(small, (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR) * 0.38
    cv *= (1 - a); cv += bgi * a
    h = int(round(w * 9 / 16)); x0, y0 = int(x0), int(y0)
    fr = cover(f, w, h, zz)
    sub = cv[y0:y0 + h, x0:x0 + w]; sub *= (1 - a); sub += fr * a
    if edge is not None:
        L = layer(); rect(L, x0, y0, x0 + w, y0 + h, fill=False, w=2); stroke_layer(cv, L, edge, 0.45 * a, glow=0.3)



def cred(cv, keys, a):
    ks = [k for k in keys if k in CREDIT and (has(k) or k.startswith('v_'))]
    if not ks: return
    parts = ['%s · %s' % (CREDIT[k].get('artist', '')[:24], CREDIT[k].get('license', '')) for k in ks]
    text(cv, ('图' if not ks[0].startswith('v_') else '视频') + '：' + ' ／ '.join(parts) + ' · Wikimedia Commons', 56, CRED_Y, 'sans_light', 22, GREY, anchor='l', alpha=0.75 * a)


RX = 1400       # 右栏中心
LX0, LX1, PY0, PY1 = 90, 860, 200, 760   # 左栏照片框


def gate_nav_h(cv, active, a, y=180, done=()):
    for i, (n, _) in enumerate(GATES):
        x = W / 2 - 420 + i * 420; on = i == active; ok = i in done; c = GCOL[i]
        col = c if (on or ok) else (0.40, 0.42, 0.48)
        card(cv, x - 180, y - 32, x + 180, y + 32, mix(c, INK, 0.82) if on else (0.09, 0.09, 0.11), (0.95 if on else 0.7) * a,
             col, r=32, glow=0.8 if on else 0.0)
        label(cv, '%s %s' % ('①②③'[i], n), x, y, 32 if on else 28, col, a * (1.0 if on or ok else 0.75), 'sans_black' if on else 'sans_bold')


def scorecard_h(cv, t, x0, y0, rows, a, w=1100, mx=330):
    card(cv, x0, y0, x0 + w, y0 + 50 + 96 * len(rows), (0.08, 0.09, 0.11), 0.92 * a, GOLD, glow=0.4)
    for i, (n, mk, note_, ts) in enumerate(rows):
        y = y0 + 74 + i * 96; o = ease(lin(t, ts - 0.2, ts + 0.3)) * a
        label(cv, n, x0 + 40, y, 34, WHITE, a, 'sans_black', anchor='l')
        if o > 0:
            check(cv, x0 + mx, y, mk, o, 44)
            label(cv, note_, x0 + mx + 52, y, 28, GREY, o, 'sans_med', anchor='l')


def quote_card_h(cv, who, lines, x0, y0, x1, a, size=40, col=GOLD, reveal=1.0):
    h = 90 + len(lines) * size * 1.5
    card(cv, x0, y0, x1, y0 + h, (0.08, 0.08, 0.10), 0.9 * a, col, glow=0.3)
    label(cv, who, x0 + 36, y0 + 44, 26, col, a, 'sans_bold', anchor='l')
    quote_block(cv, lines, x0 + 36, y0 + 92 + size * 0.5, size, a, 'serif_semi', WHITE, 1.5, reveal=reveal)


# ═══════════════════════ 第 09 期 · 牌照与特许经营 · 横版分镜 ═══════════════════════
# 左栏素材（16:9 窗口 90..890 × 190..640），右栏文字与图形（中心 RX）；机制动画用全幅。
MX0, MY0, MX1, MY1 = 90, 190, 890, 640


def lmedia(cv, t, t0, vkey, pkeys, a, y0=MY0, y1=MY1, **g):
    return media(cv, t, t0, vkey, pkeys, MX0, y0, MX1, y1, a, **g)


# ── 引子 · 沪宁高速 ──
def sc_road(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, 0.0, 0.8))
    x2 = ease(lin(t, T('o2') - 0.7, T('o2') - 0.2))
    o1 = a * fo(x2)
    if o1 > 0.003:
        label(cv, '在中国', W / 2, 220, 40, GREY, o1, 'sans_bold')
        big(cv, '两门生意，都握着政府给的独家经营权', W / 2, 320, 64, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, col) in enumerate((('高速公路', ROAD), ('城市燃气', GAS))):
            x = 620 + i * 680; o = o1 * ease(lin(t, WT('o1', '独家经营权') + 0.2 * i, WT('o1', '独家经营权') + 0.2 * i + 0.4))
            tollgate(cv, x + 40, 690, 190, o, 0.0, col)
            label(cv, n, x, 760, 40, col, o, 'sans_black')
        oc = o1 * ease(lin(t, WT('o1', '合法的收费站') - 0.3, WT('o1', '合法的收费站') + 0.2))
        label(cv, '各自守着一座合法的收费站', W / 2, 860, 40, GOLD_HI, oc, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '第一门 · 高速公路', MX0, 150, 40, WHITE, o2, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('o2') - 0.3, None, ('toll', 'hw2'), o2, sat=0.85, gain=0.95)
    s_, oh = pop(t, WT('o2', '沪宁高速') - 0.3, 0.5)
    chip(cv, '沪宁高速 · 上海 — 南京 · 1996 年通车', RX, 230, oh * o2, ROAD, 32)
    og = ease(lin(t, WT('o2', '收费站') - 0.4, WT('o2', '收费站') + 0.2)) * o2
    ph = (t - WT('o2', '收费站')) * 0.9; k_open = 0.5 + 0.5 * math.sin(ph * 2 * math.pi) if og > 0 else 0
    tollgate(cv, 1120, 520, 120, og, max(0.0, min(1.0, k_open * 1.4 - 0.2)), ROAD)
    for j in range(3):
        xx = 980 + ((ph * 260 + j * 230) % 700)
        car(cv, xx, 520, og * (1 - ease(lin(xx, 1600, 1680))), s=1.0)
    kc = ease(lin(t, HIT['hn1500'] - 1.6, HIT['hn1500'] + 0.2))
    oc = ease(lin(t, HIT['hn1500'] - 1.8, HIT['hn1500'] - 1.4)) * o2
    label(cv, '2025 年 · 日均通行费收入', RX, 650, 30, GREY, oc, 'sans_bold')
    stat(cv, RX, 750, counter(1508 * kc), '万元', oc, col=GOLD, size=110, usize=44, grad=GOLDG)
    source(cv, '宁沪高速 2025 年年度业绩公告（沪宁高速江苏段，248 公里）', o2)
    cred(cv, [kk] if kk else [], o2)


# ── 引子 · 城市燃气 ──
def sc_gas(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('o3') - 0.3, T('o3') + 0.4))
    label(cv, '第二门 · 城市燃气', MX0, 150, 40, WHITE, a, 'sans_black', anchor='l')
    x4 = ease(lin(t, T('o4') - 0.6, T('o4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        kk = lmedia(cv, t, T('o3') - 0.3, None, ('gas_meter',), o1, sat=0.9, gain=0.95)
        kp = ease(lin(t, WT('o3', '铺管道') - 0.3, WT('o3', '铺管道') + 1.0))
        L = layer(); line(L, (980, 620), (980 + 850 * kp, 620), 10); stroke_layer(cv, L, GAS, o1, glow=0.5)
        for i in range(5):
            x = 1060 + i * 170; kh = ease(lin(t, WT('o3', '家家户户') - 0.3 + 0.12 * i, WT('o3', '家家户户') + 0.12 * i + 0.2))
            vis = x < 980 + 850 * kp
            L = layer(); line(L, (x, 620), (x, 570), 6); stroke_layer(cv, L, GAS, o1 * kp * vis)
            house(cv, x, 560, o1 * kp * vis, lit=kh)
        s_, oe = pop(t, HIT['gas'] - 0.4, 0.5)
        chip(cv, '一家公司独家经营 · 一签往往 30 年', RX, 300, oe * o1, GAS, 34)
        label(cv, '管道燃气（示意）', 1830, 680, 22, GREY, o1 * kp, 'sans_med', anchor='r')
        source(cv, '《基础设施和公用事业特许经营管理办法》（2015，上限 30 年；2024 起 40 年）；地方特许经营协议', o1)
        cred(cv, [kk] if kk else [], o1)
    o2 = a * fi(x4)
    if o2 <= 0.003: return
    label(cv, '2022 年冬天 · 河北邯郸的一个县 · 每一方管道气', W / 2, 250, 38, WHITE, o2, 'sans_black')
    X0, X1 = 560, 1500; sc = (X1 - X0) / 4.6
    rows = (('买进', 4.3, '约 4.3 元', HIT['gas43'], (0.62, 0.70, 0.82)), ('卖给居民', 2.76, '2.76 元', HIT['gas276'], GAS))
    for i, (n, v, s, ts, col) in enumerate(rows):
        y = 380 + i * 130; o = ease(lin(t, ts - 0.6, ts + 0.1)) * o2
        label(cv, n, X0 - 30, y, 36, WHITE, o, 'sans_black', anchor='r')
        bar(cv, X0, y, X0 + sc * v, 1.0, col, o, 64)
        label(cv, s, X0 + sc * v + 24, y, 36, col, o, 'sans_black', anchor='l')
    kd = ease(lin(t, HIT['gas276'] + 0.1, HIT['gas276'] + 0.8))
    if kd > 0.003:
        x0, x1 = X0 + sc * 2.76, X0 + sc * 4.3
        L = layer(); rect(L, x0, 540, x1, 600, r=10); fill(cv, L, RED, 0.85 * kd * o2)
        label(cv, '−1.54 元 / 方（还没算输配、人工）', (x0 + x1) / 2, 650, 32, RED, kd * o2, 'sans_black')
    s_, os_ = pop(t, HIT['stop'] - 0.5, 0.5)
    chip(cv, '河北多地农村：限购、停气', W / 2, 770, os_ * o2, RED, 38)
    label(cv, '原因不止价格倒挂，也有合同气量不足、上游调峰', W / 2, 850, 26, GREY, os_ * o2, 'sans_med')
    source(cv, '邯郸市政府留言答复（2022-12-27，引鸡泽县发改局调查）；人民网《中国能源报》（2023-01-16）', o2)


def sc_contrast(cv, t):
    bg(cv, t, (0.06, 0.06, 0.07))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.3))
    label(cv, '同样守着一座合法的收费站', W / 2, 200, 36, GREY, a, 'sans_bold')
    rows = (('沪宁高速', '每天进账 1500 万元', ROAD, WT('o5', '每天进账'), 1.0),
            ('河北县城的燃气公司', '每卖给居民一方气，倒贴 1.5 元以上', RED, HIT['contrast'], 0.0))
    for i, (n, d, col, ts, kop) in enumerate(rows):
        x0 = 90 + i * 900; o = ease(lin(t, ts - 0.4, ts + 0.2)) * a
        card(cv, x0, 260, x0 + 840, 560, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, x0 + 50, 340, 44, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, x0 + 50, 430, 32, col, o, 'sans_black', anchor='l')
        tollgate(cv, x0 + 700, 535, 80, o, kop * (0.5 + 0.5 * math.sin(t * 3)), col)
    o7 = ease(lin(t, WT('o5', '真的是它们的吗') - 0.6, WT('o5', '真的是它们的吗') - 0.1))
    big(cv, '收费站在它们手里', W / 2, 680, 52, a=o7, color=WHITE, glow=0.2)
    big(cv, '真的是它们的吗？', W / 2, 790, 76, a=o7, grad=GOLDG, glow=0.5)


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    dust(cv, t, GOLD, 0.34)
    k = ease(lin(u, 0.0, 1.0))
    tollgate(cv, 1500, 700, 210, 0.85 * k, 0.85 * ease(lin(u, 0.6, 1.6)), GOLD)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '谁拥有', 760, 330, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '合法的收费站？', 760, 470, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '牌照与特许经营', 760, 650, 64, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'LICENSES & FRANCHISES', 760, 740, 26, GOLD, o2 * 0.85, 'corm_med', track=0.3)
    label(cv, '《企业的护城河》第 09 期', 760, 800, 26, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


def sc_law(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p1') - 0.25, T('p1') + 0.4))
    big(cv, '先说牌照', 520, 230, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '没有政府的许可，谁也不能做', 520, 320, 34, WHITE, ease(lin(t, WT('p1', '谁也不能做') - 0.3, WT('p1', '谁也不能做') + 0.2)) * a, 'sans_black')
    for i, n in enumerate(('开交易所', '开银行', '铺燃气管道', '修收费公路')):
        chip(cv, n, 1180 + (i % 2) * 380, 230 + (i // 2) * 100, ease(lin(t, WT('p1', n) - 0.3, WT('p1', n) + 0.2)) * a, GREY, 32)
    kg = ease(lin(t, HIT['lawgate'] - 0.6, HIT['lawgate'] + 0.1))
    og = a * ease(lin(t, WT('p1', '牌照，就是') - 0.4, WT('p1', '牌照，就是')))
    L = layer(); line(L, (200, 760), (1720, 760), 3); stroke_layer(cv, L, GREY, 0.6 * og)
    tollgate(cv, 1000, 760, 200, og, 0.0, GOLD)
    u = t - HIT['lawgate']
    for j in range(4):
        ph = ((u * 0.6 + j * 0.25) % 1.0) if u > 0 else 0
        xx = 300 + 480 * math.sin(ph * math.pi) if u > 0 else 300 + j * 40
        L = layer(); rect(L, xx - 26, 700, xx + 26, 752, r=6); fill(cv, L, (0.62, 0.70, 0.82), 0.9 * og * kg)
    label(cv, '没拿到的同行', 330, 810, 28, (0.62, 0.70, 0.82), og * kg, 'sans_bold')
    s_, ol = pop(t, HIT['lawgate'] - 0.3, 0.5)
    big(cv, '法律在门口设了一道关', 1420, 560, 54, a=ol * a, grad=GOLDG, glow=0.4)
    label(cv, '没拿到的同行，进不来', 1420, 660, 36, WHITE, ease(lin(t, WT('p1', '进不来') - 0.4, WT('p1', '进不来'))) * a, 'sans_black')


def sc_franchise(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p2') - 0.3, T('p2') + 0.4))
    pic(cv, 'buffett_2015', 90, 190, 690, 760, a, 1.15, cy=0.32, edge=GOLD, sat=0.8, gain=0.9)
    label(cv, '巴菲特 · 1991 年致股东信 · “经济特许权”', 1270, 220, 32, GOLD, a, 'sans_bold')
    k3 = ease(lin(t, T('p3') - 0.3, T('p3') + 0.3))
    for i, (key, d) in enumerate(COND):
        s_, o = pop(t, HIT['cond%d' % i] - 0.3, 0.5); y = 330 + i * 120
        lit = 1.0 if i < 2 else 1 - 0.65 * k3
        col = GOLD if i < 2 else mix(GOLD, RED, k3)
        card(cv, 780, y - 48, 1830, y + 48, mix(col, INK, 0.86), 0.92 * o * a, col, glow=0.3)
        label(cv, '%d' % (i + 1), 830, y, 40, col, o * a, 'oswald')
        label(cv, d, 880, y, 36, WHITE, o * a * lit, 'sans_black', anchor='l')
        if i < 2:
            ko = ease(lin(t, WT('p3', '前两条往往不缺') - 0.2, WT('p3', '前两条往往不缺') + 0.3)) * o * a
            if ko > 0.003: check(cv, 1780, y, '✓', ko, 40)
        else:
            kq = ease(lin(t, WT('p3', '往往过不了') - 0.3, WT('p3', '往往过不了') + 0.2)) * o * a
            if kq > 0.003: check(cv, 1780, y, '?', kq, 40)
    oc = ease(lin(t, WT('p3', '没有同行跟你比价') - 0.3, WT('p3', '没有同行跟你比价') + 0.2)) * a
    label(cv, '没有同行跟你比价', 1305, 720, 36, WHITE, oc, 'sans_black')
    s_, on_ = pop(t, HIT['nobody'] - 0.4, 0.5)
    label(cv, '防着你乱涨价的，就只剩发牌照的人', 1305, 800, 36, AMBER, on_ * a, 'sans_black')
    source(cv, '伯克希尔 1991 年致股东信', a)
    cred(cv, ['buffett_2015'], a)


def sc_area(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('p4') - 0.3, T('p4') + 0.4))
    x5 = ease(lin(t, WT('p5', '也就是说') - 0.6, WT('p5', '也就是说') - 0.1))
    o1 = a * fo(x5)
    if o1 > 0.003:
        oh = ease(lin(t, HIT['hand'] - 0.5, HIT['hand'] + 0.2)) * o1
        label(cv, '挡住对手的那只手，往往也管着你', 480, 230, 36, WHITE, oh, 'sans_black')
        for i, n in enumerate(('收多少钱', '收多少年')):
            ts = WT('p4', n); s_, o = pop(t, ts - 0.3, 0.5)
            x = 300 + i * 360
            L = layer(); circle(L, (x, 400), 60, 6); stroke_layer(cv, L, GOLD, o * o1, glow=0.4)
            ang = math.radians(-60 + 120 * ease(lin(t, ts, ts + 0.8)))
            L = layer(); line(L, (x, 400), (x + 46 * math.sin(ang), 400 - 46 * math.cos(ang)), 6); stroke_layer(cv, L, GOLD, o * o1)
            label(cv, n, x, 510, 34, GOLD, o * o1, 'sans_black')
        ka = ease(lin(t, HIT['area'] - 0.3, HIT['area'] + 1.2))
        kh = ease(lin(t, WT('p4', '竖着') - 0.2, WT('p4', '竖着') + 0.8)); kw = ease(lin(t, WT('p4', '横着') - 0.2, WT('p4', '横着') + 0.8))
        oa = o1 * ease(lin(t, HIT['area'] - 0.3, HIT['area'] + 0.2))
        area_box(cv, 1150, 700, 40 + 560 * max(kw, 0.15 * ka), 40 + 420 * max(kh, 0.15 * ka), oa, GOLD,
                 '每年能赚多少' if kh > 0.3 else None, '能收多少年' if kw > 0.3 else None, '牌照值多少' if min(kh, kw) > 0.6 else None)
        ok_ = ease(lin(t, WT('p5', '保得住') - 0.3, WT('p5', '保得住') + 0.2)) * o1
        label(cv, '挡住了对手，这块面积才保得住', 480, 700, 34, GOLD_HI, ok_, 'sans_black')
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    big(cv, '牌照要成为护城河，要过三关', W / 2, 240, 60, a=o2, grad=GOLDG, glow=0.4)
    sub = ('这块面积是不是你的', '竖边：每年能赚多少', '横边：能收多少年')
    for i, (n, d) in enumerate(GATES):
        s_, o = pop(t, HIT['gate%d' % i] - 0.2, 0.5); x = 380 + i * 580
        card(cv, x - 260, 380, x + 260, 720, mix(GCOL[i], INK, 0.86), 0.92 * o * o2, GCOL[i], glow=0.4)
        label(cv, '①②③'[i], x, 460, 56, GCOL[i], o * o2, 'sans_black')
        label(cv, n, x, 570, 46, GCOL[i], o * o2, 'sans_black')
        label(cv, sub[i], x, 650, 28, WHITE, o * o2, 'sans_med')


def sc_hkex(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a1') - 0.3, T('a1') + 0.4))
    gate_nav_h(cv, 0, a)
    x2 = ease(lin(t, T('a2') - 0.6, T('a2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '门只为你开', 520, 360, 80, a=o1, grad=GOLDG, glow=0.5)
        L = layer(); line(L, (980, 760), (1830, 760), 3); stroke_layer(cv, L, GREY, 0.6 * o1)
        for (x0, x1) in ((980, 1130), (1650, 1830)):
            L = layer(); rect(L, x0, 520, x1, 760, r=6); fill(cv, L, (0.20, 0.21, 0.25), 0.9 * o1)
        tollgate(cv, 1430, 760, 170, o1, 0.6, GOLD)
        for i, (n, key) in enumerate((('挡住的，得是真正的对手', '真正的对手'), ('客户要办的事，也得绕不过你', '绕不过你'))):
            label(cv, n, 520, 520 + i * 90, 36, WHITE if i == 0 else GOLD_HI, ease(lin(t, WT('a1', key) - 0.4, WT('a1', key))) * o1, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '香港交易所', MX0, 260, 40, WHITE, o2, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('a2') - 0.3, vpick('hk_v'), ('hkex', 'hk_sq'), o2, y0=300, y1=750, sat=0.85, gain=0.95)
    x3 = ease(lin(t, T('a3') - 0.5, T('a3') - 0.1))
    ob = o2 * fo(x3)
    if ob > 0.003:
        for i, (s, key) in enumerate((('香港唯一的认可证券市场', '认可的证券市场'), ('香港唯一的认可期货市场', '认可的期货市场'))):
            s_, o = pop(t, WT('a2', key) - 0.3, 0.5)
            chip(cv, s, RX, 330 + i * 100, o * ob, GOLD, 34)
        oo = ease(lin(t, WT('a2', '绕不过它') - 0.4, WT('a2', '绕不过它') + 0.1)) * ob
        label(cv, '想在香港上市，就绕不过它', RX, 560, 38, WHITE, oo, 'sans_black')
        ox = ease(lin(t, WT('a2', '交易和结算') - 0.4, WT('a2', '交易和结算') + 0.1)) * ob
        label(cv, '港股的交易、结算，也在它旗下的平台上', RX, 640, 30, GREY, ox, 'sans_bold')
    oc = o2 * fi(x3)
    if oc > 0.003:
        label(cv, '2025 年 · 每收入 100 港元，净赚约', RX, 320, 32, GREY, oc, 'sans_bold')
        s_, o6 = pop(t, HIT['hk61'] - 0.5, 0.5)
        stat(cv, RX, 430, '61', '港元', o6 * oc, col=GOLD, size=140, usize=54, grad=GOLDG)
        o24 = ease(lin(t, WT('a3', '二零二四年') - 0.3, WT('a3', '二零二四年') + 0.2)) * oc
        label(cv, '成交没那么旺的 2024 年：约 58 港元', RX, 540, 32, WHITE, o24, 'sans_bold')
        s_, ob_ = pop(t, HIT['border'] - 0.4, 0.5)
        label(cv, '它的门也有边界', RX, 640, 36, AMBER, ob_ * oc, 'sans_black')
        oe = ease(lin(t, WT('a3', '挡住的') - 0.4, WT('a3', '挡住的'))) * oc
        label(cv, '公司可以去上海、纽约上市；', RX, 710, 28, GREY, oe, 'sans_med')
        label(cv, '它挡住的，是想在香港再开一家交易所的人', RX, 760, 28, GREY, oe, 'sans_med')
    source(cv, '证监会：《证券及期货条例》认可交易所；港交所 2024、2025 年全年业绩（股东应占溢利 ÷ 收入及其他收益）', o2)
    cred(cv, [kk] if kk else [], o2)


def sc_pay(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('a4') - 0.3, T('a4') + 0.4))
    gate_nav_h(cv, 0, a)
    label(cv, '反过来，看支付牌照', W / 2, 270, 42, WHITE, a, 'sans_black')
    k5 = ease(lin(t, T('a5') - 0.4, T('a5') + 0.4))
    kn = ease(lin(t, HIT['pay271'] - 1.4, HIT['pay271'] + 0.2)); n_on = int(271 * kn)
    kc = ease(lin(t, HIT['pay160'] - 1.2, HIT['pay160'] + 0.3)); n_dead = int(111 * kc)
    cols, gap = 28, 34; x0 = 160; y0 = 360
    od = a * (1 - 0.8 * k5)
    L1 = layer(); L2 = layer()
    for i in range(min(n_on, 271)):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap
        circle(L2 if i >= 271 - n_dead else L1, (x, y), 11, fill=True)
    fill(cv, L2, (0.25, 0.26, 0.30), 0.85 * od); fill(cv, L1, GOLD, 0.95 * od)
    ot = a * (1 - k5)
    s_, o1 = pop(t, HIT['pay271'] - 0.3, 0.5)
    label(cv, '2011 年起：央行先后发出 271 张', 1450, 420, 36, GOLD, o1 * ot, 'sans_black')
    s_, o2 = pop(t, HIT['pay160'] - 0.3, 0.5)
    label(cv, '到 2026 年初：100 多张已注销', 1450, 500, 32, GREY, o2 * ot, 'sans_bold')
    label(cv, '还剩 160 张左右', 1450, 560, 32, GREY, o2 * ot, 'sans_bold')
    oh = ease(lin(t, WT('a4', '挡不住谁') - 0.4, WT('a4', '挡不住谁'))) * ot
    label(cv, '一张很多公司都有的牌照，挡不住谁', 1450, 680, 34, AMBER, oh, 'sans_black')
    if k5 > 0.003:
        for i, (n, x) in enumerate((('支付宝', 520), ('微信支付', 920))):
            L = layer(); circle(L, (x, 520), 140, fill=True); fill(cv, L, mix(SKY, INK, 0.6), 0.9 * k5 * a)
            L = layer(); circle(L, (x, 520), 140, 4); stroke_layer(cv, L, SKY, k5 * a, glow=0.6)
            label(cv, n, x, 520, 44, WHITE, k5 * a, 'sans_black')
        on_ = ease(lin(t, WT('a5', '网络效应') - 0.4, WT('a5', '网络效应') + 0.1)) * a
        label(cv, '它们也有牌照，赢靠的是网络效应（第 06 期）', 720, 760, 30, SKY, on_, 'sans_black')
        s_, ot2 = pop(t, HIT['ticket'] - 0.4, 0.5)
        big(cv, '牌照只是入场券', 1450, 480, 60, a=ot2 * a, grad=GOLDG, glow=0.4)
        label(cv, '门只为你开，才是第一关', 1450, 600, 38, WHITE, ease(lin(t, WT('a5', '才是第一关') - 0.4, WT('a5', '才是第一关'))) * a, 'sans_black')
    source(cv, '中国人民银行公告；21 世纪经济报道（2026-02）；注销数各家统计口径略有差异', a)


def sc_road2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b1') - 0.3, T('b1') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    x2 = ease(lin(t, T('b2') - 0.6, T('b2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '价钱算得过来', W / 2, 360, 80, a=o1, grad=BLUEG, glow=0.5)
        label(cv, '门只为你开，价钱却常常是别人定的', W / 2, 490, 38, WHITE, ease(lin(t, WT('b1', '别人定的') - 0.4, WT('b1', '别人定的'))) * o1, 'sans_black')
        ok_ = ease(lin(t, WT('b1', '不一定亏') - 0.4, WT('b1', '不一定亏'))) * o1
        label(cv, '价格被管住，不一定亏', W / 2, 600, 40, GOLD_HI, ok_, 'sans_black')
        oc = ease(lin(t, WT('b1', '成本是什么样的') - 0.4, WT('b1', '成本是什么样的'))) * o1
        big(cv, '关键看：成本是什么样的', W / 2, 730, 56, a=oc, color=WHITE, glow=0.2)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '回到沪宁高速', MX0, 260, 40, WHITE, o2, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('b2') - 0.3, vpick('hw_v2'), ('hw2', 'hw'), o2, y0=300, y1=750, sat=0.85, gain=0.95)
    s_, of = pop(t, WT('b2', '免费通行') - 0.4, 0.5)
    chip(cv, '收费标准政府批 · 长假小客车免费', RX, 280, of * o2, GREY, 30)
    X0, X1, Y0 = 990, 1820, 720; kc = ease(lin(t, WT('b2', '修路时花掉的') - 0.6, WT('b2', '修路时花掉的') + 0.3))
    kr = ease(lin(t, WT('b2', '每多过一辆车') - 0.3, WT('b2', '几乎不多花钱') + 0.6))
    L = layer(); line(L, (X0, Y0), (X1, Y0), 3); stroke_layer(cv, L, GREY, 0.6 * o2)
    L = layer(); rect(L, X0, Y0 - 230 * kc, X0 + 140, Y0, r=6); fill(cv, L, (0.62, 0.70, 0.82), 0.85 * o2)
    label(cv, '修路', X0 + 70, Y0 + 36, 26, (0.62, 0.70, 0.82), o2 * kc, 'sans_bold')
    n = int(22 * kr)
    for i in range(n):
        x = X0 + 170 + i * 29
        L = layer(); rect(L, x, Y0 - 8, x + 19, Y0, r=2); fill(cv, L, (0.62, 0.70, 0.82), 0.85 * o2)
        L = layer(); rect(L, x, Y0 - 8 - 11 * (i + 1) ** 0.85 * 1.1, x + 19, Y0 - 10, r=3); fill(cv, L, GOLD, 0.8 * o2)
    label(cv, '每多过一辆车：几乎不多花钱', X0 + 500, Y0 + 36, 26, GREY, o2 * kr, 'sans_bold')
    s_, o59 = pop(t, HIT['nj59'] - 0.5, 0.5)
    label(cv, '2024 · 宁沪高速收费公路业务毛利率', 1250, 380, 28, GREY, o59 * o2, 'sans_bold')
    stat(cv, 1700, 380, '59', '%', o59 * o2, col=GOLD, size=84, usize=40, grad=GOLDG)
    source(cv, '宁沪高速 2024 年年报（收费业务：收入 95.28 亿元，成本 39.20 亿元）；国务院 2012 年节假日免费方案', o2)
    cred(cv, [kk] if kk else [], o2)


def sc_gas2(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b3') - 0.3, T('b3') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    label(cv, '燃气正好相反', MX0, 260, 40, WHITE, a, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('b3') - 0.3, None, ('gas_meter',), a, y0=300, y1=620, sat=0.9, gain=0.9)
    s_, ob = pop(t, HIT['buyin'] - 0.4, 0.5)
    label(cv, '每卖一方气，都要先买进一方气', 490, 690, 34, GAS, ob * a, 'sans_black')
    X0, X1, Y0, Y1 = 1000, 1820, 780, 330
    def yy(v): return Y0 - (v - 2.0) / 3.0 * (Y0 - Y1)
    kt = ease(lin(t, T('b3') + 0.3, HIT['lossst'] + 0.3)); kl = ease(lin(t, HIT['link'] - 0.6, WT('b4', '跟着进气成本走') + 0.6))
    L = layer(); line(L, (X0, Y0), (X1, Y0), 2); line(L, (X0, Y0), (X0, Y1 - 20), 2); stroke_layer(cv, L, GREY, 0.6 * a)
    xs = np.linspace(0, 1, 40)
    cost = 2.9 + 1.4 * np.clip((xs - 0.25) / 0.25, 0, 1) - 0.4 * np.clip((xs - 0.7) / 0.3, 0, 1)
    ind = cost + 0.35
    res = 2.76 + 0.55 * np.clip((xs - 0.72) / 0.28, 0, 1) * kl
    nn = max(2, int(40 * kt))
    for arr, col, w_ in ((cost, (0.62, 0.70, 0.82), 5), (ind, mix(GREY, WHITE, 0.3), 3), (res, GAS, 6)):
        pts = [(X0 + (X1 - X0) * xs[i], yy(arr[i])) for i in range(nn)]
        L = layer(); poly(L, pts, w_); stroke_layer(cv, L, col, a)
    lo = a * ease(lin(t, T('b3') + 0.5, T('b3') + 1.0))
    label(cv, '进价', X1 + 10, yy(cost[-1]) + 30, 24, (0.62, 0.70, 0.82), lo, 'sans_bold', anchor='r')
    label(cv, '工商业气价：大多跟着调', X0 + 20, Y1 - 10, 24, mix(GREY, WHITE, 0.3), lo * ease(lin(t, WT('b3', '工商业') - 0.3, WT('b3', '工商业'))), 'sans_bold', anchor='l')
    label(cv, '居民气价：政府管着，调整起来慢', X0 + 20, Y0 + 40, 24, GAS, lo * ease(lin(t, WT('b3', '居民用气') - 0.3, WT('b3', '居民用气'))), 'sans_bold', anchor='l')
    kd = ease(lin(t, HIT['lossst'] - 0.8, HIT['lossst'] + 0.2)) * (1 - 0.6 * kl)
    if kd > 0.003:
        for i in range(12, min(26, nn)):
            x = X0 + (X1 - X0) * xs[i]
            L = layer(); line(L, (x, yy(res[i]) - 4), (x, yy(cost[i]) + 4), 6); stroke_layer(cv, L, RED, 0.6 * a * kd)
        label(cv, '倒挂：在居民这一头，成了亏损站', 490, 760, 32, RED, a * kd, 'sans_black')
    s_, olk = pop(t, HIT['link'] - 0.4, 0.5)
    chip(cv, '2023 · 发改委：上下游价格联动 → 到 2024 年 130 多个市县发文', W / 2, 870, olk * a, TEAL, 26)
    source(cv, '界面新闻（2024）；人民网《中国能源报》；国家发改委指导意见（2023）；价格线为示意', a)
    cred(cv, [kk] if kk else [], a)


def sc_gap(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('b5') - 0.3, T('b5') + 0.4))
    gate_nav_h(cv, 1, a, done=(0,))
    x6 = ease(lin(t, T('b6') - 0.5, T('b6') - 0.1))
    o1 = a * (1 - x6)
    if o1 > 0.003:
        label(cv, '还有一笔账：修路的钱', 520, 300, 42, WHITE, o1, 'sans_black')
        label(cv, '2021 年 · 全国收费公路', 520, 370, 30, GREY, o1, 'sans_bold')
        label(cv, '（交通运输部最近一次公布）', 520, 420, 26, GREY, o1, 'sans_med')
        Y0 = 800
        kb = ease(lin(t, WT('b5', '收来的通行费') - 0.4, WT('b5', '收来的通行费') + 0.5))
        ke = ease(lin(t, WT('b5', '要偿还的本息') - 0.4, WT('b5', '运营等支出') + 0.4))
        s_, og = pop(t, HIT['gap'] - 0.5, 0.5)
        hr, he = 230, 230 + 210
        L = layer(); rect(L, 1050, Y0 - hr * kb, 1250, Y0, r=8); fill(cv, L, GOLD, 0.9 * o1)
        L = layer(); rect(L, 1450, Y0 - he * ke, 1650, Y0, r=8); fill(cv, L, (0.62, 0.70, 0.82), 0.9 * o1)
        label(cv, '通行费收入', 1150, Y0 + 40, 28, GOLD, o1 * kb, 'sans_black')
        label(cv, '还本付息 + 养护 + 运营等支出', 1550, Y0 + 40, 24, (0.62, 0.70, 0.82), o1 * ke, 'sans_bold')
        if og > 0.003:
            L = layer(); rect(L, 1050, Y0 - he, 1250, Y0 - hr, fill=False, w=4, r=8); stroke_layer(cv, L, RED, og * o1, glow=0.6)
            label(cv, '缺口', 1150, Y0 - (hr + he) / 2, 32, RED, og * o1, 'sans_black')
        stat(cv, 520, 580, '6278.8', '亿元', og * o1, col=RED, size=100, usize=40)
        oe = ease(lin(t, WT('b5', '车少的路') - 0.4, WT('b5', '车少的路'))) * o1
        label(cv, '缺口不等于亏损（支出含偿还本金）', 520, 700, 26, GREY, oe, 'sans_med')
        label(cv, '车少的路，未必收得回修路的钱', 520, 750, 30, WHITE, oe, 'sans_bold')
        source(cv, '交通运输部《2021 年全国收费公路统计公报》（经联合资信行业报告转述）', o1)
    if x6 <= 0.003: return
    big(cv, '价钱算不算得过来，看两件事', W / 2, 330, 60, a=x6 * a, grad=BLUEG, glow=0.4)
    for i, (n, key) in enumerate((('成本涨了，价格能不能跟着走', '成本涨了'), ('扣掉投进去的钱，还剩多少回报', '扣掉投进去的钱'))):
        s_, o = pop(t, WT('b6', key) - 0.3, 0.5); x = 520 + i * 880
        card(cv, x - 400, 460, x + 400, 700, mix(SKY, INK, 0.86), 0.92 * o * x6 * a, SKY, glow=0.4)
        label(cv, '①②'[i], x, 530, 48, SKY, o * x6 * a, 'sans_black')
        label(cv, n, x, 630, 36, WHITE, o * x6 * a, 'sans_black')


def sc_term(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c1') - 0.3, T('c1') + 0.4))
    gate_nav_h(cv, 2, a, done=(0, 1))
    x2 = ease(lin(t, T('c2') - 0.6, T('c2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '收得够久', 480, 360, 80, a=o1, grad=TEALG, glow=0.5)
        label(cv, '特许经营，大多有期限', 480, 470, 38, WHITE, ease(lin(t, WT('c1', '大多有期限') - 0.4, WT('c1', '大多有期限'))) * o1, 'sans_black')
        label(cv, '《收费公路管理条例》· 经营性公路收费期限', 1380, 300, 30, GREY, o1, 'sans_bold')
        X0, X1 = 1000, 1780
        for i, (n, v, key) in enumerate((('一般地区', 25, '二十五年'), ('中西部地区', 30, '三十年'))):
            y = 400 + i * 120; o = ease(lin(t, WT('c1', key) - 0.5, WT('c1', key) + 0.1)) * o1
            label(cv, n, X0, y - 44, 28, GREY, o, 'sans_bold', anchor='l')
            bar(cv, X0, y, X0 + (X1 - X0) * v / 30 * o, 1.0, TEAL, o1, 46)
            label(cv, '最长 %d 年' % v, X1, y - 44, 28, TEAL, o, 'sans_black', anchor='r')
        oe = ease(lin(t, WT('c1', '到期以后') - 0.4, WT('c1', '到期以后'))) * o1
        label(cv, '到期以后：', 1380, 650, 32, WHITE, oe, 'sans_bold')
        for i, n in enumerate(('停止收费', '重新谈条件')):
            chip(cv, n, 1180 + i * 400, 740, ease(lin(t, WT('c1', n) - 0.4, WT('c1', n))) * oe, (TEAL, AMBER)[i], 36)
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '2025 年 9 月 · 四川 · 成绵高速', MX0, 260, 40, WHITE, o2, 'sans_black', anchor='l')
    kk = lmedia(cv, t, T('c2') - 0.3, None, ('toll2',), o2, y0=300, y1=620, sat=0.8, gain=0.9)
    X0, X1, Y = 1000, 1800, 380
    def xy(y): return X0 + (X1 - X0) * (y - 1998.9) / (2025.7 - 1998.9)
    kt = ease(lin(t, WT('c2', '一九九八年底') - 0.3, WT('c2', '将近二十七年') + 0.3))
    L = layer(); line(L, (X0, Y), (X0 + (X1 - X0) * kt, Y), 10); stroke_layer(cv, L, TEAL, o2, glow=0.4)
    for yv, s, key, col in ((1998.96, '1998-12 开始收费', '一九九八年底', TEAL), (2024.47, '原定 2024-06 到期', '原定', AMBER), (2025.68, '2025-09 停止收费', '停止收费', RED)):
        o = ease(lin(t, WT('c2', key) - 0.4, WT('c2', key))) * o2
        L = layer(); circle(L, (xy(yv), Y), 14, fill=True); fill(cv, L, col, o)
        label(cv, s, xy(yv) if yv < 2000 else min(xy(yv), 1800), Y + (52 if yv != 2024.47 else -50), 26, col, o, 'sans_black',
              anchor='l' if yv < 2000 else 'r')
    s_, o27 = pop(t, HIT['cm27'] - 0.4, 0.5)
    label(cv, '前后收了将近', 1200, 540, 28, GREY, o27 * o2, 'sans_bold')
    stat(cv, 1200, 620, '27', '年', o27 * o2, col=TEAL, size=96, usize=40)
    ks = ease(lin(t, WT('c2', '不用再交钱') - 0.6, WT('c2', '不用再交钱') - 0.1))
    os_ = ease(lin(t, WT('c2', '收费站还在') - 0.4, WT('c2', '收费站还在'))) * o2
    card(cv, 1420, 520, 1820, 700, (0.03, 0.05, 0.04), 0.95 * os_, TEAL, r=10, glow=0.5)
    label(cv, '通行费', 1500, 610, 30, TEAL, os_, 'sans_bold')
    label(cv, '¥ 0.00' if ks > 0.5 else '¥ 45.00', 1680, 610, 52, TEAL if ks > 0.5 else AMBER, os_, 'oswald')
    label(cv, '收费站还在，过路的车不用再交钱了', W / 2, 820, 32, WHITE, ease(lin(t, WT('c2', '不用再交钱') - 0.4, WT('c2', '不用再交钱'))) * o2, 'sans_black')
    source(cv, '四川省交通运输厅通告（2025-09）；《收费公路管理条例》第十四条；金额为示意', o2)
    cred(cv, [kk] if kk else [], o2)


def sc_macau(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('c3') - 0.3, T('c3') + 0.4))
    gate_nav_h(cv, 2, a, done=(0, 1))
    x4 = ease(lin(t, T('c4') - 0.5, T('c4') - 0.1))
    o1 = a * fo(x4)
    if o1 > 0.003:
        label(cv, '续得上，也要付代价 · 澳门赌场牌照', MX0, 260, 38, WHITE, o1, 'sans_black', anchor='l')
        kk = lmedia(cv, t, T('c3') - 0.3, vpick('macau_v'), ('macau', 'macau2'), o1, y0=300, y1=750, sat=0.9, gain=0.95)
        rows = (('2022 年修法', '牌照最多六个 · 期限最长十年', HIT['mo6']), ('原来的六家', '重新竞投，全部中标', WT('c3', '全部中标')),
                ('十年里合计投资', '1188 亿澳门元', HIT['mo1188']))
        for i, (n, d, ts) in enumerate(rows):
            s_, o = pop(t, ts - 0.4, 0.5); y = 330 + i * 130
            label(cv, n, 990, y, 30, GREY, o * o1, 'sans_bold', anchor='l')
            label(cv, d, 1830, y + 50, 38 if i < 2 else 48, GOLD if i == 2 else WHITE, o * o1, 'sans_black', anchor='r')
        on_ = ease(lin(t, WT('c3', '非博彩项目') - 0.4, WT('c3', '非博彩项目'))) * o1
        label(cv, '其中 1087 亿投向非博彩项目和外国客源市场', 1830, 760, 28, AMBER, on_, 'sans_bold', anchor='r')
        source(cv, '澳门特区政府（2022-11、2022-12）；第 205/2022 号行政长官批示', o1)
        cred(cv, [kk] if kk else [], o1)
    o2 = a * fi(x4)
    if o2 <= 0.003: return
    big(cv, '年限，决定了面积有多宽', 520, 380, 56, a=o2, grad=TEALG, glow=0.4)
    kc = ease(lin(t, WT('c4', '到期就停止收费') - 0.3, WT('c4', '到期就停止收费') + 0.8))
    area_box(cv, 1120, 740, 640, 400, o2, TEAL, '每年能赚多少', '能收多少年', None, cut=280 * kc)
    if kc > 0.05: label(cv, '到期', 1120 + 640 - 140, 305, 32, RED, o2 * kc, 'sans_black')
    oc = ease(lin(t, WT('c4', '还剩几年') - 0.4, WT('c4', '还剩几年'))) * o2
    label(cv, '到期就停止收费的：算清还剩几年', 520, 540, 32, WHITE, oc, 'sans_black')
    ox = ease(lin(t, WT('c4', '能续期的') - 0.4, WT('c4', '能续期的'))) * o2
    label(cv, '能续期的：看对方开出什么条件', 520, 620, 32, AMBER, ox, 'sans_black')


def sc_cjdl(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g1') - 0.3, T('g1') + 0.4))
    label(cv, '带着三关，做个体检', MX0, 170, 30, GREY, a, 'sans_bold', anchor='l')
    big(cv, '长江电力', 1360, 200, 64, a=a, grad=GOLDG, glow=0.4)
    kk = lmedia(cv, t, T('g1') - 0.3, vpick('tg_v'), ('wdd', 'tgd'), a, y0=220, y1=540, sat=0.85, gain=0.95)
    X0, X1, Y = 120, 860, 700
    kr = ease(lin(t, WT('g1', '三峡') - 0.4, WT('g1', '六座大型水电站') + 0.3))
    pts = [(X0 + (X1 - X0) * u, Y + 22 * math.sin(u * 7.0)) for u in np.linspace(0, 1, 60)]
    L = layer(); poly(L, pts[:max(2, int(60 * kr))], 8); stroke_layer(cv, L, SKY, 0.7 * a, glow=0.4)
    for i, (n, u) in enumerate(DAMS):
        o = ease(lin(t, WT('g1', n) - 0.3, WT('g1', n) + 0.1)) * a
        x = X0 + (X1 - X0) * u; y = Y + 22 * math.sin(u * 7.0)
        L = layer(); rect(L, x - 8, y - 20, x + 8, y + 20, r=3); fill(cv, L, GOLD, o)
        label(cv, n, x, y + (48 if i % 2 == 0 else -46), 22, WHITE, o, 'sans_bold')
    rows = (('① 门只为你开', '✓', '一处坝址只能建一座大坝', HIT['pass0']),
            ('② 价钱算得过来', '✓', '电价政府定；成本大头一次性', HIT['pass1']),
            ('③ 收得够久', '✓', '许可可延续；葛洲坝 1981 年发电至今', HIT['pass2']))
    scorecard_h(cv, t, 900, 290, rows, a * ease(lin(t, T('g2') - 0.4, T('g2'))), w=940, mx=345)
    s_, o40 = pop(t, HIT['cj40'] - 0.4, 0.5)
    label(cv, '2025 年：收入 862 亿元，净利润 345 亿元，每收入 100 元净赚约 40 元', 1380, 680, 26, GOLD_HI, o40 * a, 'sans_bold')
    source(cv, '长江电力 2025 年年报（收入 862.42 亿元，归母净利润 345.03 亿元）；东吴证券研报；电站位置为示意', a)
    cred(cv, [kk] if kk else [], a)


def sc_fh(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('g5') - 0.3, T('g5') + 0.4))
    x8 = ease(lin(t, T('g8') - 0.5, T('g8') - 0.1))
    o1 = a * fo(x8)
    if o1 > 0.003:
        label(cv, '再看出版传媒', MX0, 170, 30, GREY, o1, 'sans_bold', anchor='l')
        big(cv, '凤凰传媒', 1360, 200, 64, a=o1, grad=GOLDG, glow=0.4)
        kk = lmedia(cv, t, T('g5') - 0.3, None, ('books2', 'books'), o1, y0=220, y1=670, sat=0.85, gain=0.95)
        s_, o18 = pop(t, WT('g5', '十八套') - 0.4, 0.5)
        chip(cv, '18 套中小学课标教材 · 市场占有率全国第二', 490, 740, o18 * o1, GOLD, 30)
        rows = (('① 门只为你开', '✓', '教材要审定，出版发行要资质', HIT['pass3']),
                ('② 价钱算得过来', '?', '教材价格由省里按“微利原则”定', HIT['q0']),
                ('③ 收得够久', '?', '税收优惠一次次延续，现行至 2027 年底', HIT['q1']))
        scorecard_h(cv, t, 900, 290, rows, o1, w=940, mx=345)
        source(cv, '券商研报引凤凰传媒年报；国家发改委 2015 年教材价格通知；财政部 税务总局 中央宣传部公告 2023 年第 71 号', o1)
        cred(cv, [kk] if kk else [], o1)
    o2 = a * fi(x8)
    if o2 <= 0.003: return
    big(cv, '体检结果', W / 2, 230, 64, a=o2, grad=GOLDG, glow=0.4)
    for i, (n, d, col, key) in enumerate((('长江电力', '三关基本都过 · 电价政策要盯着', TEAL, '长江电力，'),
                                          ('凤凰传媒', '进门不容易 · 价钱和优惠能维持多久，很多由政策决定', AMBER, '凤凰传媒，'))):
        o = ease(lin(t, WT('g8', key) - 0.4, WT('g8', key))) * o2; x0 = 90 + i * 900
        card(cv, x0, 330, x0 + 840, 660, mix(col, INK, 0.88), 0.92 * o, col, glow=0.4)
        label(cv, n, x0 + 50, 410, 48, WHITE, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 20), x0 + 50, 520, 34, o, 'sans_bold', col, 1.35)
    ol = ease(lin(t, WT('g8', '判断留给你') - 0.6, WT('g8', '判断留给你'))) * o2
    label(cv, '我们只陈述事实，判断留给你', W / 2, 790, 36, GREY, ol, 'sans_bold')


def sc_taxi(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f1') - 0.3, T('f1') + 0.4))
    x2 = ease(lin(t, T('f2') - 0.6, T('f2') - 0.1))
    o1 = a * fo(x2)
    if o1 > 0.003:
        big(cv, '牌照挡得住同行，挡不住两件事', W / 2, 330, 62, a=o1, grad=GOLDG, glow=0.4)
        for i, (n, key) in enumerate((('有人从旁边绕过去', '绕过去'), ('发牌照的人改了规则', '改了规则'))):
            s_, o = pop(t, WT('f1', key) - 0.4, 0.5); x = 520 + i * 880
            card(cv, x - 400, 480, x + 400, 680, mix(RED, INK, 0.86), 0.92 * o * o1, RED, glow=0.3)
            label(cv, '%d' % (i + 1), x - 320, 580, 52, RED, o * o1, 'oswald')
            label(cv, n, x + 30, 580, 44, WHITE, o * o1, 'sans_black')
    o2 = a * fi(x2)
    if o2 <= 0.003: return
    label(cv, '① 绕过去 · 纽约的出租车', MX0, 170, 38, WHITE, o2, 'sans_black', anchor='l')
    ku = ease(lin(t, HIT['uber'] - 0.5, HIT['uber'] + 0.1))
    kk = lmedia(cv, t, T('f2') - 0.3, None, ('medallion', 'taxi2'), o2 * (1 - ku), y0=210, y1=560, sat=0.95, gain=0.95)
    if ku > 0.003:
        k2_ = lmedia(cv, t, T('f3') - 0.3, None, ('uber',), o2 * ku, y0=210, y1=560, sat=0.95, gain=0.95)
        if ku > 0.5: kk = k2_
    X0, X1, Y0, Y1 = 1000, 1820, 620, 230
    yrs = [1937, 1960, 1980, 1990, 2000, 2004, 2008, 2011, 2013, 2014, 2015, 2017, 2019]
    val = [0.01, 0.03, 0.06, 0.13, 0.22, 0.30, 0.55, 0.75, 1.05, 1.0, 0.65, 0.24, 0.137]
    def px(y): return X0 + (X1 - X0) * (y - 1937) / (2019 - 1937)
    def py(v): return Y0 - (Y0 - Y1) * v / 1.1
    k1 = ease(lin(t, WT('f2', '一九三七年') - 0.3, HIT['taxi100'] + 0.2)); k2 = ease(lin(t, HIT['crash'] - 1.0, HIT['nobid']))
    n1 = 10; pts = [(px(yrs[i]), py(val[i])) for i in range(len(yrs))]
    upto = pts[:max(2, int(1 + (n1 - 1) * k1))] if k2 <= 0 else pts[:n1] + pts[n1:n1 + int((len(pts) - n1) * k2) + 1]
    L = layer(); line(L, (X0, Y0), (X1, Y0), 2); stroke_layer(cv, L, GREY, 0.6 * o2)
    L = layer(); poly(L, upto, 6); stroke_layer(cv, L, TAXI, o2, glow=0.4)
    label(cv, '1937', X0, Y0 + 34, 22, GREY, o2, 'oswald'); label(cv, '2014', px(2014), Y0 + 34, 22, GREY, o2 * k1, 'oswald')
    label(cv, '一张纽约出租车牌照的价格（示意）', X0, Y1 - 50, 24, GREY, o2, 'sans_med', anchor='l')
    s_, o100 = pop(t, HIT['taxi100'] - 0.4, 0.5)
    label(cv, '2014 年：100 多万美元', px(2014) - 20, py(1.0) - 40, 30, TAXI, o100 * o2, 'sans_black', anchor='r')
    ou = ease(lin(t, HIT['uber'] - 0.4, HIT['uber'])) * o2
    label(cv, '网约车不需要这张牌照 · 2018 年纽约超过 10 万辆', 490, 640, 28, WHITE, ou, 'sans_black')
    kn = ease(lin(t, WT('f3', '十六张') - 0.3, HIT['nobid'] + 0.2))
    if kn > 0.003:
        for i in range(16):
            x = 1000 + i * 52; sold = i < 3
            L = layer(); rect(L, x - 20, 740, x + 20, 772, r=4)
            fill(cv, L, TAXI if sold else (0.26, 0.27, 0.30), 0.95 * o2 * ease(lin(kn * 16 - i, 0, 1)))
        label(cv, '2019 年拍卖：3 张成交，每张 13 万多美元；13 张没人出价', 1400, 820, 24, GREY, o2 * kn, 'sans_med')
    source(cv, '维基百科 Taxis of New York City / Taxi medallion（引《纽约时报》、NPR）；纽约市审计长办公室；曲线为示意', o2)
    cred(cv, [kk] if kk else [], o2)


def sc_bhe(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('f4') - 0.3, T('f4') + 0.4))
    label(cv, '② 改规则 · 巴菲特自己也碰上了', MX0, 170, 38, WHITE, a, 'sans_black', anchor='l')
    x5 = ease(lin(t, WT('f5', '三十多年前') - 0.6, WT('f5', '三十多年前') - 0.1))
    o1 = a * fo(x5)
    xq = ease(lin(t, T('f5') - 0.5, T('f5') - 0.1))
    oq2 = a * fi(xq) * (1 - x5)
    if o1 > 0.003:
        kk = lmedia(cv, t, T('f4') - 0.3, vpick('fire_v'), ('plines', 'fire'), o1, y0=210, y1=660, sat=0.9, gain=0.9)
        ob = ease(lin(t, WT('f4', '受监管的电力公司') - 0.4, WT('f4', '受监管的电力公司'))) * o1
        label(cv, '伯克希尔旗下的能源公司：经营美国多个州受监管的电力公司', MX0, 720, 24, GREY, ob, 'sans_bold', anchor='l')
        oq = ease(lin(t, WT('f4', '一百多年来') - 0.4, WT('f4', '一百多年来'))) * o1 * fo(xq)
        quote_card_h(cv, '巴菲特 · 2023 年致股东信', ['一百多年来，电力公司靠各州承诺的', '固定回报，筹钱修电厂、架电网；',
                                                    '这份“固定但令人满意的回报”的约定，', '在几个州被打破了。'],
                     960, 230, 1830, oq, 36, GOLD, reveal=ease(lin(t, WT('f4', '一百多年来'), HIT['broken'] + 0.3)))
        if oq2 > 0.003:
            quote_card_h(cv, '巴菲特 · 2023 年致股东信', ['我没有预料到，甚至没有考虑过，', '监管回报会出现不利的变化；', '没有考虑到这一点，',
                                                        '是一个代价高昂的错误。'], 960, 230, 1830, oq2, 38, RED,
                         reveal=ease(lin(t, T('f5'), HIT['mistake'] + 0.4)))
        source(cv, '伯克希尔 2023 年致股东信（官网原文）', o1)
        cred(cv, [kk] if kk else [], o1)
    o2 = a * fi(x5)
    if o2 <= 0.003: return
    label(cv, '三十多年前，正是他写下了', 520, 320, 34, GREY, o2, 'sans_bold')
    card(cv, 120, 380, 920, 500, mix(RED, INK, 0.86), 0.92 * o2, RED, glow=0.3)
    label(cv, '1991 · 经济特许权：价格不受管制', 520, 440, 38, WHITE, o2, 'sans_black')
    ko = ease(lin(t, WT('f5', '规则开的') - 0.5, WT('f5', '规则开的') + 0.3))
    L = layer(); line(L, (1000, 700), (1830, 700), 3); stroke_layer(cv, L, GREY, 0.6 * o2)
    tollgate(cv, 1420, 700, 170, o2 * ko, 0.9 * ease(lin(t, HIT['canchange'] - 0.4, HIT['canchange'] + 0.6)), GOLD)
    label(cv, '牌照的门，是规则开的', 520, 620, 40, WHITE, ko * o2, 'sans_black')
    s_, oc = pop(t, HIT['canchange'] - 0.4, 0.5)
    big(cv, '规则能开门，也能改', 520, 740, 58, a=oc * o2, grad=GOLDG, glow=0.5)


def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('k1') - 0.2, T('k1') + 0.4))
    big(cv, '牌照验证清单', W / 2, 190, 64, a=a, grad=GOLDG, glow=0.4)
    label(cv, '三关 + 一个风险', W / 2, 270, 30, GREY, a, 'sans_bold')
    for i, (n, d, c) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45); x0 = 90 + (i % 2) * 885; y = 400 + (i // 2) * 250
        card(cv, x0, y - 100, x0 + 855, y + 100, mix(c, INK, 0.86), 0.92 * o, c, r=14, glow=0.4)
        label(cv, '%d' % (i + 1) if i < 3 else '!', x0 + 60, y - 40, 44, c, o, 'oswald')
        label(cv, n, x0 + 120, y - 40, 40, c, o, 'sans_black', anchor='l')
        quote_block(cv, wrap(d, 28), x0 + 60, y + 30, 26, o, 'sans_med', WHITE, 1.3)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); dust(cv, t, GOLD, 0.35)
    label(cv, '谁拥有合法的收费站？', W / 2, 190, 44, GREY, ease(lin(t, T('z1') - 0.2, T('z1') + 0.3)), 'serif_semi')
    x2 = ease(lin(t, T('z2') - 0.5, T('z2') - 0.1)); x3 = ease(lin(t, T('z3') - 0.5, T('z3') - 0.1))
    o1 = fo(x2)
    if o1 > 0.003:
        ok_ = ease(lin(t, WT('z1', '守着收费站') - 0.4, WT('z1', '守着收费站')))
        label(cv, '拿到牌照的公司，守着收费站', 760, 360, 42, WHITE, ok_ * o1, 'sans_black')
        tollgate(cv, 1500, 520, 170, ok_ * o1, 0.0, GOLD)
        s_, oa = pop(t, HIT['answer'] - 0.6, 0.5)
        big(cv, '收多少、收多久', 760, 520, 66, a=oa * o1, grad=GOLDG, glow=0.5)
        big(cv, '往往握在发牌照的人手里', W / 2, 700, 60, a=oa * o1, color=WHITE, glow=0.2)
    o2 = fi(x2) * fo(x3)
    if o2 > 0.003:
        for i, (n, d, col) in enumerate((('沪宁高速', '成本大头是修路时花掉的', ROAD), ('河北县城的燃气公司', '成本跟着进价走，价格却由别人管着', RED))):
            x0 = 90 + i * 900; key = ('一个的成本，', '一个的成本跟着')[i]
            o = ease(lin(t, WT('z2', key) - 0.4, WT('z2', key))) * o2
            card(cv, x0, 270, x0 + 840, 520, mix(col, INK, 0.88), 0.92 * max(o, 0.35 * o2), col, glow=0.4)
            label(cv, n, x0 + 50, 340, 42, WHITE, max(o, 0.6 * o2), 'sans_black', anchor='l')
            label(cv, d, x0 + 50, 440, 32, col, o, 'sans_black', anchor='l')
        label(cv, '门都只为它们开', W / 2, 620, 38, WHITE, o2 * ease(lin(t, WT('z2', '门都只为它们开') - 0.4, WT('z2', '门都只为它们开'))), 'sans_black')
        s_, od = pop(t, HIT['diff'] - 0.4, 0.5)
        big(cv, '差就差在第二关', W / 2, 740, 60, a=od * o2, grad=BLUEG, glow=0.4)
    o3 = fi(x3)
    if o3 <= 0.003: return
    big(cv, '拿到牌照，只是站进了收费站', W / 2, 330, 54, a=o3 * ease(lin(t, T('z3'), T('z3') + 0.4)), color=WHITE, glow=0.2)
    for i, (n, _) in enumerate(GATES):
        oo = ease(lin(t, WT('z3', n) - 0.3, WT('z3', n) + 0.2)) * o3
        chip(cv, n, W / 2 - 480 + i * 480, 480, oo, GCOL[i], 38)
    big(cv, FINAL_LINE, W / 2, 700, 70, a=ease(lin(t, WT('z3', '三关都过') - 0.3, WT('z3', '三关都过') + 0.2)) * o3, grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))


CLIPS = V.CLIPS
load_clips = V.load_clips


SC = [
    (0.0, T('o3') - 0.3, sc_road), (T('o3') - 0.3, T('o5') - 0.3, sc_gas), (T('o5') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p2') - 0.3, sc_law), (T('p2') - 0.3, T('p4') - 0.3, sc_franchise),
    (T('p4') - 0.3, T('a1') - 0.3, sc_area), (T('a1') - 0.3, T('a4') - 0.3, sc_hkex), (T('a4') - 0.3, T('b1') - 0.3, sc_pay),
    (T('b1') - 0.3, T('b3') - 0.3, sc_road2), (T('b3') - 0.3, T('b5') - 0.3, sc_gas2), (T('b5') - 0.3, T('c1') - 0.3, sc_gap),
    (T('c1') - 0.3, T('c3') - 0.3, sc_term), (T('c3') - 0.3, T('g1') - 0.3, sc_macau), (T('g1') - 0.3, T('g5') - 0.3, sc_cjdl),
    (T('g5') - 0.3, T('f1') - 0.3, sc_fh), (T('f1') - 0.3, T('f4') - 0.3, sc_taxi), (T('f4') - 0.3, T('k1') - 0.3, sc_bhe),
    (T('k1') - 0.3, T('z1') - 0.3, sc_checklist), (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]


def subtitle(cv, t):
    for t0, t1, s in SUBS:
        if t0 - 0.04 <= t <= t1:
            a = ease(lin(t, t0 - 0.04, t0 + 0.1)) * (1 - ease(lin(t, t1 - 0.1, t1)))
            n = sum(0.55 if ch.isdigit() or ch in '.%' else 1 for ch in s)
            size = 50 if n <= 24 else int(50 * 24 / n)
            w = text_w(s, 'sans_bold', size) + 70
            L = layer(); rect(L, W / 2 - w / 2, SUB_Y - 44, W / 2 + w / 2, SUB_Y + 44, r=14); fill(cv, L, (0, 0, 0), 0.42 * a)
            text(cv, s, W / 2, SUB_Y, 'sans_bold', size, WHITE, alpha=a, shadow=0.5)


def render(fi):
    t = fi / FPS; cv = np.zeros((H, W, 3), np.float32)
    act = []
    for s0, s1, fn in SC:
        xf0 = V.XF_END if s0 == HIT['logo'] else V.XF; xf1 = V.XF_END if s1 == HIT['logo'] else V.XF
        lead = 0 if s0 in V.HARD else xf0 / 2; tail = 0 if s1 in V.HARD else xf1 / 2
        if s0 - lead <= t < s1 + tail:
            w = 1.0
            if t < s0 + lead and lead: w = min(w, ease((t - (s0 - lead)) / (2 * lead)))
            if t > s1 - tail and tail: w = min(w, 1 - ease((t - (s1 - tail)) / (2 * tail)))
            act.append((w, fn))
    tot = sum(w for w, _ in act) or 1
    for w, fn in act:
        _e.CUR_W = w / tot if len(act) > 1 else w
        if _e.REC is not None: _e.SCENE_START = [len(_e.REC), len(_e.TXT_INK)]
        tmp = np.zeros_like(cv); fn(tmp, t); cv += tmp * _e.CUR_W
    _e.CUR_W = 1.0
    V.chapter_tag(cv, t)
    finish(cv, fi)
    subtitle(cv, t)
    if t < HIT['logo'] - 0.2: HUD.draw(cv, t)
    if t < 0.35: cv *= ease(t / 0.35)
    return cv


if __name__ == '__main__':
    mode = sys.argv[2]; load_clips()
    if mode == 'still':
        for x in sys.argv[3:]:
            t = float(x)
            try: cv2.imwrite(os.path.join(WORK, 'hstill_%06.2f.png' % t), to8(render(int(round(t * FPS))))[..., ::-1]); print('still', t)
            except Exception as e: print('ERR', t, repr(e), flush=True)
    elif mode == 'chunk':
        f0, f1, out = int(sys.argv[3]), min(int(sys.argv[4]), NF), sys.argv[5]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fr in range(f0, f1):
            p.stdin.write(to8(render(fr)).tobytes())
            if (fr - f0) % 150 == 0: print("chunk", f0, fr, flush=True)
        p.stdin.close(); p.wait()
    elif mode == 'nf': print(NF)
    elif mode == 'audit':
        t0, t1, step, out = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]; res = []
        for t in np.arange(t0, t1, step):
            _e.REC = []; _e.GMASK = np.zeros((H, W), np.float32); _e.TXT_INK = []
            render(int(round(t * FPS)))
            hits = []
            for s_, x0, y0, m, a in _e.TXT_INK:
                h, w = m.shape; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
                if xb <= xa or yb <= ya: continue
                mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; g = _e.GMASK[ya:yb, xa:xb] > 0.3
                n = int((mm & g).sum()); tot = int(mm.sum())
                if a >= 0.35 and (n >= 60 or n >= 0.008 * max(1, tot)) and n >= 20: hits.append(('onGraphic', s_, n, round(n / max(1, tot), 3), a))
            res.append((round(float(t), 2), _e.REC + hits)); _e.REC = None; _e.GMASK = None; _e.TXT_INK = None
        json.dump(res, open(out, 'w'), ensure_ascii=False)
