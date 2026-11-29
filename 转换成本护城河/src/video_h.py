"""《为什么明知有更便宜的，却不愿意换？｜转换成本》横版分镜（1920×1080 · 30fps）。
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


NAV_X = 300     # 条件一三层剖面：左栏导航
RX = 1240       # 右侧内容区中心


# ═══════════════════════ 引子 ═══════════════════════
def sc_delivery(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, 0.0, 0.8))
    if 'riders' in CLIPS: vframe_h(cv, CLIPS['riders'], t, 0.0, 0, 0, W, a, 1.0, 1.08, 8, edge=None, sat=0.8, warm=0.15, gain=0.55)
    else: full(cv, 'rider', t, 0.0, T('o5'), a, sat=0.8, warm=0.2, gain=0.5, cy=0.4)
    shade(cv, 0.35, 0.8, 0.15)
    o3 = ease(lin(t, T('o3') - 0.1, T('o3') + 0.4))
    s, o = pop(t, HIT['subsidy'] - 0.2, 0.5); oo = o * (1 - o3)
    big(cv, '补贴大战', W / 2, CY - 120, 130, a=oo, scale=0.9 + 0.1 * s, grad=REDG, glow=0.5)
    label(cv, '2025 年夏 · 外卖', W / 2, CY, 38, WHITE, oo, 'sans_bold')
    tu = WT('o2', '八亿'); o2 = ease(lin(t, tu - 0.4, tu + 0.2)) * (1 - o3)
    stat(cv, W / 2, CY + 170, '8', '亿+', o2, size=150, usize=56, grad=GOLDG)
    label(cv, '美团 · 过去 12 个月交易用户', W / 2, CY + 290, 32, WHITE, o2, 'sans_bold')
    if t > T('o3') - 0.2:
        dim(cv, 1 - 0.75 * o3)
        k = ease(lin(t, WT('o3', '一年后') - 0.2, WT('o3', '四十三')))
        label(cv, '外卖份额', 560, 200, 44, WHITE, o3, 'serif_black')
        rows = (('美团', 0.70, 0.43, GOLD), ('淘宝闪购', 0.20, 0.42, (1.0, 0.55, 0.35)), ('京东', 0.10, 0.15, (0.85, 0.30, 0.30)))
        for i, (n, v0, v1, col) in enumerate(rows):
            y = 320 + i * 120; v = v0 + (v1 - v0) * k
            label(cv, n, 120, y, 38, col, o3, 'sans_black', anchor='l')
            bar(cv, 330, y, 900, v, col, o3, 46)
            lab = ('%d%%' % round(v * 100)) if k > 0.5 else ('约 7 成' if i == 0 else '')
            label(cv, lab, 1010, y, 34, col, o3, 'oswald' if k > 0.5 else 'sans_bold', anchor='r')
        label(cv, '大战前：第三方按 GMV 估算' if k < 0.5 else '2026 年二季度：艾瑞咨询口径（与前者口径不同）', 560, 690, 26, GREY, o3, 'sans_med')
        s, o4 = pop(t, HIT['loss'] - 0.2, 0.5)
        o4 *= float(t > T('o4') - 0.3)
        stat(cv, 1480, 400, '−141', '亿元', o4, col=RED, size=150, usize=56, grad=REDG)
        label(cv, '美团核心本地商业', 1480, 540, 32, WHITE, o4, 'sans_bold')
        label(cv, '2025 年三季度经营亏损', 1480, 590, 32, WHITE, o4, 'sans_bold')
        source(cv, '美团 2025 年三季度业绩；艾瑞咨询 2026 上半年外卖市场报告；雷峰网按日 GMV 估算', o3)
    else:
        cred(cv, ['v_riders' if 'riders' in CLIPS else 'rider'], a)


def sc_vmware(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('o5') - 0.3, T('o5') + 0.5))
    full(cv, 'servers2', t, T('o5') - 0.3, T('o9'), a, sat=0.4, warm=-0.3, contrast=1.1, gain=0.40)
    shade(cv, 0.35, 0.8, 0.2)
    if t < T('o6') - 0.1:
        big(cv, '同一时间', W / 2, CY - 50, 110, a=a, color=WHITE, glow=0.2)
        label(cv, '全球企业的机房里', W / 2, CY + 80, 46, COLD, a, 'sans_bold')
        cred(cv, ['servers2'], a); return
    o6 = ease(lin(t, T('o6') - 0.2, T('o6') + 0.3))
    if t < T('o7') - 0.1:
        big(cv, 'VMware', W / 2, 230, 120, a=o6, fname='playfair', color=(0.85, 0.90, 1.0), glow=0.3)
        label(cv, '企业机房里最常见的虚拟化软件', W / 2, 340, 34, WHITE, o6, 'sans_bold')
        ob = ease(lin(t, WT('o6', '博通') - 0.3, WT('o6', '博通') + 0.2))
        label(cv, '2023.11 · 博通完成收购', W / 2, 460, 42, GOLD_HI, ob, 'sans_black')
        op = ease(lin(t, WT('o6', '永久授权') - 0.3, WT('o6', '永久授权') + 0.2))
        chip(cv, '永久授权', W / 2 - 320, 640, op, GREY, 46, (0.10, 0.10, 0.12))
        strike(cv, W / 2 - 320, 640, text_w('永久授权', 'sans_bold', 46) + 60, ease(lin(t, WT('o6', '取消') - 0.1, WT('o6', '取消') + 0.4)), op)
        label(cv, '→', W / 2, 640, 64, GREY, op, 'sans_med')
        os_ = ease(lin(t, WT('o6', '订阅') - 0.3, WT('o6', '订阅') + 0.2))
        chip(cv, '按年订阅 · 打包', W / 2 + 340, 640, os_, GOLD, 44, (0.12, 0.10, 0.06))
        cred(cv, ['servers2'], a); return
    big(cv, 'VMware', 300, 130, 64, a=o6, fname='playfair', color=(0.85, 0.90, 1.0), glow=0.2)
    if t < T('o8') - 0.1:
        o7 = ease(lin(t, T('o7') - 0.2, T('o7') + 0.3))
        label(cv, '续约账单涨了多少？', 560, 250, 42, WHITE, o7, 'serif_black')
        dist = (('< 25%', 0.31), ('25–49%', 0.33), ('50–99%', 0.12), ('> 100%', 0.14))
        for i, (n, v) in enumerate(dist):
            y = 370 + i * 105; kk = ease(lin(t, T('o7') + 0.3 + 0.25 * i, T('o7') + 0.8 + 0.25 * i))
            label(cv, '涨' + n, 120, y, 34, WHITE, o7, 'sans_bold', anchor='l')
            bar(cv, 340, y, 900, v / 0.4 * kk, mix(GOLD, RED, i / 3), o7, 42)
            label(cv, '%d%%' % round(v * 100), 1010, y, 34, GOLD_HI, o7 * kk, 'oswald', anchor='r')
        o86 = ease(lin(t, WT('o7', '百分之八十六') - 0.3, WT('o7', '百分之八十六') + 0.2))
        stat(cv, 1480, 420, '86%', '', o86, size=160, grad=REDG, col=RED)
        label(cv, '正在想办法少用它', 1480, 560, 38, WHITE, o86, 'sans_bold')
        source(cv, 'CloudBolt 2026 年 1 月调查（北美 302 家千人以上企业；该公司销售迁移工具）', o7)
        return
    o8 = ease(lin(t, T('o8') - 0.2, T('o8') + 0.3))
    label(cv, '两年后', 560, 230, 42, WHITE, o8, 'serif_black')
    dots(cv, 222, 320, 10, 5, 82, 43, o8, on=(0.85, 0.40, 0.35))
    o4 = ease(lin(t, HIT['four'] - 0.3, HIT['four'] + 0.2))
    L = layer()
    for i in range(2): circle(L, (222 + i * 82, 320), 38, 4)
    stroke_layer(cv, L, GOLD_HI, o4, glow=1.5)
    label(cv, '想少用：86%　　真正搬走：4%', 590, 740, 36, GOLD_HI, o4, 'sans_bold')
    og = ease(lin(t, HIT['growth'] - 0.3, HIT['growth'] + 0.2))
    stat(cv, 1480, 420, '+26%', '', og, size=160, grad=GOLDG)
    label(cv, '博通基础设施软件收入', 1480, 560, 34, WHITE, og, 'sans_bold')
    label(cv, '2025 财年 · 270 亿美元', 1480, 615, 34, WHITE, og, 'sans_bold')
    source(cv, 'CloudBolt 2026 年 1 月调查；博通 2025 财年第四季度业绩公告', o8)


def sc_contrast(cv, t):
    bg(cv, t, (0.07, 0.06, 0.08))
    if t < T('o10') - 0.1:
        a = ease(lin(t, T('o9') - 0.3, T('o9') + 0.4))
        pic(cv, 'rider', 0, 0, W // 2 - 3, 900, a, 1.05, cy=0.4, sat=0.6, warm=0.1, gain=0.42)
        pic(cv, 'servers2', W // 2 + 3, 0, W, 900, a, 1.05, sat=0.4, warm=-0.3, gain=0.42)
        L = layer(); line(L, (W / 2, 0), (W / 2, 900), 3); stroke_layer(cv, L, GOLD, 0.8 * a, glow=1.2)
        o1 = ease(lin(t, WT('o9', '一边是') - 0.2, WT('o9', '一边是') + 0.3))
        stat(cv, W / 4, 330, '8', '亿用户', o1, size=150, usize=50, grad=GOLDG)
        label(cv, '补贴一来', W / 4, 500, 40, WHITE, o1, 'sans_bold'); label(cv, '份额被分走一大块', W / 4, 565, 40, (1.0, 0.65, 0.58), o1, 'sans_black')
        o2 = ease(lin(t, WT('o9', '被骂') - 0.2, WT('o9', '被骂') + 0.3))
        label(cv, '骂声一片', W * 3 / 4, 330, 64, (1.0, 0.65, 0.58), o2, 'serif_black')
        label(cv, '客户却', W * 3 / 4, 500, 40, WHITE, o2, 'sans_bold'); label(cv, '走不掉', W * 3 / 4, 575, 64, GOLD, o2, 'serif_black')
        cred(cv, ['rider', 'servers2'], a); return
    if t < T('o11') - 0.1:
        for i, key in enumerate(('用户多少', '口碑好坏')):
            o = ease(lin(t, WT('o10', key) - 0.2, WT('o10', key) + 0.2)); x = (W / 2 - 230, W / 2 + 230)[i]
            chip(cv, key, x, 200, o, GREY, 42, (0.10, 0.10, 0.12)); strike(cv, x, 200, text_w(key, 'sans_bold', 42) + 60, ease(lin(t, WT('o10', key) + 0.2, WT('o10', key) + 0.6)), o)
        ob = ease(lin(t, WT('o10', '一笔账') - 0.3, WT('o10', '一笔账') + 0.2))
        balance(cv, t, W / 2, 560, ob, tilt=0.0)
        big(cv, '离开，要付出多少代价', W / 2, 800, 64, a=ease(lin(t, WT('o10', '离开') - 0.3, WT('o10', '离开') + 0.2)), grad=GOLDG, glow=0.4)
        return
    a = ease(lin(t, T('o11') - 0.1, T('o11') + 0.4)); DUST.draw(cv, t, GOLD, 0.3)
    label(cv, '这一期，算这笔账', W / 2, CY - 170, 46, GREY, a, 'serif_semi', track=0.1)
    big(cv, '为什么明知有更便宜的，', W / 2, CY - 40, 84, a=ease(lin(t, WT('o11', '为什么') - 0.3, WT('o11', '为什么'))), color=WHITE, glow=0.2)
    big(cv, '却不愿意换？', W / 2, CY + 100, 104, a=ease(lin(t, WT('o11', '不愿意') - 0.3, WT('o11', '不愿意'))), grad=GOLDG, glow=0.5)


def sc_title(cv, t):
    bg(cv, t, (0.10, 0.08, 0.06)); t0 = HIT['title']; u = t - t0
    DUST.draw(cv, t, GOLD, 0.35)
    if 0 <= u < 1.2:
        L = layer(); circle(L, (W / 2, CY), 720 + 700 * eout(u / 1.2), 6 * (1 - u / 1.2) + 1)
        stroke_layer(cv, L, GOLD_HI, (1 - u / 1.2) * 0.8, glow=2.0, add=True)
    L = layer(); k = ease(lin(u, 0.0, 0.8)); rect(L, W / 2 - 640, CY - 300, W / 2 + 640, CY + 330, fill=False, w=5, r=8)
    stroke_layer(cv, L, GOLD, 0.5 * k, glow=1.2, add=True)
    s, o = pop(t, t0, 0.5); sc_ = 1.10 - 0.10 * s
    big(cv, '为什么明知有更便宜的，', W / 2, CY - 170, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    big(cv, '却不愿意换？', W / 2, CY - 40, 100, a=o, scale=sc_, grad=GOLDG, glow=0.6)
    s2, o2 = pop(t, t0 + 0.6, 0.5)
    big(cv, '转换成本', W / 2, CY + 130, 76, a=o2, scale=0.9 + 0.1 * s2, color=WHITE, fname='serif_black', glow=0.2, track=0.2)
    label(cv, 'SWITCHING COSTS', W / 2, CY + 215, 30, GOLD, o2 * 0.85, 'corm_med', track=0.25)
    label(cv, '《企业的护城河》第 03 期', W / 2, CY + 265, 28, GREY, o2 * 0.85, 'sans_med')
    if 0 <= u < 0.35: cv += np.asarray((1.0, 0.85, 0.6), np.float32) * (1 - u / 0.35) ** 2 * 0.55


# ═══════════════════════ 01 · 一笔离开的账 ═══════════════════════
def sc_phone(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('p1') - 0.2, T('p1') + 0.4))
    if t < T('p4') - 0.1:
        pic(cv, 'phone', 100, 180, 700, 880, a, 1.0, cy=0.45, sat=0.8, gain=0.7, edge=(0.6, 0.6, 0.65))
        label(cv, '换手机号', 1300, 200, 56, WHITE, a, 'serif_black')
        o2 = ease(lin(t, T('p2') - 0.1, T('p2') + 0.4)); cx, cy = 1300, 440
        nodes = (('银行卡', '银行卡', -330, -110), ('支付', '支付', 330, -110), ('社交账号', '社交账号', -330, 110), ('工作联系人', '联系人', 330, 110))
        L = layer()
        for n, key, dx, dy in nodes:
            ok = ease(lin(t, WT('p2', key) - 0.2, WT('p2', key) + 0.2))
            if ok > 0: line(L, (cx, cy), (cx + dx * ok, cy + dy * ok), 3)
        stroke_layer(cv, L, GOLD, o2 * 0.8, glow=0.8)
        card(cv, cx - 180, cy - 50, cx + 180, cy + 50, (0.12, 0.10, 0.07), 0.95 * o2, GOLD, r=50, glow=0.8)
        label(cv, '138 •••• ••••', cx, cy, 38, GOLD_HI, o2, 'oswald')
        for n, key, dx, dy in nodes:
            chip(cv, n, cx + dx, cy + dy, ease(lin(t, WT('p2', key) - 0.2, WT('p2', key) + 0.2)) * o2, WHITE, 32, (0.10, 0.10, 0.12))
        if t > T('p3') - 0.2:
            o3 = ease(lin(t, T('p3') - 0.2, T('p3') + 0.3))
            card(cv, 940, 660, 1660, 840, (0.06, 0.12, 0.10), 0.94 * o3, TEAL, r=16, glow=0.6)
            label(cv, '2019.11 · 携号转网全国推开', 1300, 720, 40, TEAL, o3, 'sans_black')
            label(cv, '换运营商，不用再换号码', 1300, 785, 32, WHITE, o3, 'sans_bold')
        cred(cv, ['phone'], a); return
    o4 = ease(lin(t, T('p4') - 0.2, T('p4') + 0.3)); o5 = ease(lin(t, T('p5') - 0.3, T('p5') + 0.05)) * float(t > T('p5') - 0.3)
    o5i = ease(lin(t, T('p5') + 0.05, T('p5') + 0.4))   # 新内容等旧内容淡完再进
    oo = o4 * (1 - o5)
    label(cv, '到 2021 年底，累计携号转网', W / 2, 190, 42, WHITE, oo, 'serif_black')
    k = ease(lin(t, WT('p4', '一千七百万') - 0.3, WT('p4', '百分之一', end=True)))
    dots(cv, 240, 290, 10, 10, 56, 1 if k > 0.5 else 0, oo, on=GOLD_HI)
    if k > 0.5:
        L = layer(); circle(L, (240, 290), 26, 4); stroke_layer(cv, L, GOLD_HI, oo, glow=2.0)
    op = ease(lin(t, WT('p4', '百分之一') - 0.3, WT('p4', '百分之一') + 0.2)) * (1 - o5)
    stat(cv, 1300, 430, '1%', '', op, size=180, grad=GOLDG)
    label(cv, '1700 万 ÷ 16.43 亿部手机 ≈ 1%', 1300, 600, 34, WHITE, op, 'sans_bold')
    source(cv, '工信部 2021-12 讲话；工信部《2021 年通信业统计公报》', o4)
    if o5 > 0:
        label(cv, '号码能带走了，可……', W / 2, 220, 48, WHITE, o5i, 'serif_black')
        for i, (n, key) in enumerate((('合约期没到', '合约期'), ('套餐还绑着', '套餐'), ('好处不够大', '好处'))):
            o_ = ease(lin(t, WT('p5', key) - 0.2, WT('p5', key) + 0.2))
            chip(cv, n, W / 2 + (i - 1) * 420, 420, o_ * o5i, (1.0, 0.65, 0.58) if i < 2 else GREY, 44, (0.14, 0.07, 0.07))
        label(cv, '这笔账，还是算不过来', W / 2, 640, 52, GOLD, ease(lin(t, WT('p5', '这笔账') - 0.3, WT('p5', '这笔账') + 0.2)) * o5i, 'sans_black')


def sc_bill(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.2)
    if t < T('p8') - 0.1:
        a = ease(lin(t, T('p6') - 0.2, T('p6') + 0.4))
        label(cv, '换不换，算一笔账', 640, 180, 52, WHITE, a, 'serif_black')
        u = t - T('p7'); tilt = 0.0
        if t > WT('p7', '好处大') - 0.1: tilt = -0.8 * ease(lin(t, WT('p7', '好处大') - 0.1, WT('p7', '好处大') + 0.3))
        if t > WT('p7', '代价大') - 0.1: tilt = 0.8 * ease(lin(t, WT('p7', '代价大') - 0.1, WT('p7', '代价大') + 0.4))
        balance(cv, t, 640, 560, a, tilt=tilt, left='换过去的好处', right='离开的全部代价', size=36)
        o1 = ease(lin(t, WT('p7', '好处大') - 0.2, WT('p7', '好处大') + 0.2)) * (1 - ease(lin(t, WT('p7', '代价大') - 0.3, WT('p7', '代价大'))))
        label(cv, '好处大 → 换', 1460, 380, 50, TEAL, o1, 'sans_black')
        o2 = ease(lin(t, WT('p7', '代价大') - 0.2, WT('p7', '代价大') + 0.2))
        label(cv, '代价大 → 留下', 1460, 380, 50, GOLD, o2, 'sans_black')
        s, o = pop(t, HIT['cost'] - 0.2, 0.5)
        big(cv, '转换成本', 1460, 560, 110, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
        return
    if t < T('p9') - 0.1:
        a = ease(lin(t, T('p8') - 0.2, T('p8') + 0.3))
        label(cv, '它从来不只是钱', W / 2, 190, 52, WHITE, a, 'serif_black')
        cards = (('第一类', '钱', '违约金、新系统的费用'), ('第二类', '时间 · 精力 · 风险', '重新学、重新适应，还可能出错'),
                 ('第三类', '关系', '熟悉的人、习惯，甚至一部分身份'))
        for i, (h, n, d) in enumerate(cards):
            s, o = pop(t, WT('p8', h) - 0.15, 0.45); x = 340 + i * 620; col = (COLD, TEAL, GOLD)[i]
            card(cv, x - 290, 300, x + 290, 720, mix(col, INK, 0.8), 0.92 * o, col, r=16, glow=0.6)
            label(cv, h, x, 370, 30, GREY, o, 'sans_med')
            label(cv, n, x, 480, 52, col, o, 'sans_black')
            for j, part in enumerate(wrap(d, 9)[:2]): label(cv, part, x, 590 + j * 50, 32, WHITE, o, 'sans_med')
        source(cv, 'Burnham, Frels & Mahajan (2003)：财务、程序、关系三类转换成本', a)
        return
    a = ease(lin(t, T('p9') - 0.2, T('p9') + 0.3))
    label(cv, '转换成本越高，对老客户越有定价余地', 640, 180, 40, WHITE, a, 'serif_black')
    x0, x1, y0, y1 = 140, 1120, 300, 800
    L = layer(); line(L, (x0, y1), (x1, y1), 2); line(L, (x0, y0), (x0, y1), 2); stroke_layer(cv, L, GREY, a * 0.6)
    k = eout(lin(t, WT('p9', '先用') - 0.2, WT('p9', '赚回来', end=True)))
    pts = [(x0 + (x1 - x0) * u, y1 - (y1 - y0) * (0.25 if u < 0.42 else 0.25 + 0.6 * ease((u - 0.42) / 0.3))) for u in np.linspace(0, k, 40)]
    if len(pts) > 1:
        L = layer(); poly(L, pts, 5); stroke_layer(cv, L, GOLD, a, glow=1.0)
    label(cv, '先用低价抢新客户', x0 + 230, y1 - 190, 32, TEAL, ease(lin(t, WT('p9', '先用') - 0.2, WT('p9', '先用') + 0.3)), 'sans_bold')
    label(cv, '锁住后，从老客户身上赚回来', x0 + 740, y0 - 15, 32, GOLD_HI, ease(lin(t, WT('p9', '锁住') - 0.2, WT('p9', '锁住') + 0.3)), 'sans_bold')
    label(cv, '价格', x0 + 10, y0 + 20, 26, GREY, a, 'sans_med', anchor='l'); label(cv, '时间 →', x1, y1 + 40, 26, GREY, a, 'sans_med', anchor='r')
    source(cv, 'Farrell & Klemperer (2007)：有转换成本的市场里常见的“先让利、后赚回”定价', a)
    if t > T('p10') - 0.2:
        o = ease(lin(t, T('p10') - 0.2, T('p10') + 0.3))
        card(cv, 1220, 360, 1820, 640, (0.12, 0.10, 0.07), 0.94 * o, GOLD, r=16, glow=0.6)
        label(cv, '补贴 =', 1520, 430, 38, WHITE, o, 'sans_black')
        label(cv, '花在“先抢过来”的钱', 1520, 490, 38, WHITE, o, 'sans_black')
        label(cv, '抢过来之后，锁得住吗？', 1520, 580, 40, GOLD_HI, ease(lin(t, WT('p10', '锁得住') - 0.3, WT('p10', '锁得住') + 0.2)), 'sans_black')


# ═══════════════════════ 02 · 外卖为什么锁不住 ═══════════════════════
def sc_waimai(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    if t < T('m3') - 0.1:
        a = ease(lin(t, T('m1') - 0.2, T('m1') + 0.4))
        full(cv, 'rider2', t, T('m1') - 0.2, T('m3'), a, sat=0.7, warm=0.1, gain=0.30)
        label(cv, '回到外卖', W / 2, 160, 56, WHITE, a, 'serif_black')
        o = ease(lin(t, T('m2') - 0.2, T('m2') + 0.3))
        card(cv, 360, 250, 760, 860, (0.08, 0.08, 0.10), 0.95 * o, (0.6, 0.6, 0.65), r=40, glow=0.3)
        sel = int((t - T('m2')) * 1.5) % 3 if t > T('m2') else 0
        for i, (n, col) in enumerate(APPS):
            y = 380 + i * 170; on = i == sel
            card(cv, 420, y - 60, 700, y + 60, mix(col, INK, 0.55 if on else 0.8), 0.95 * o, col if on else (0.35, 0.37, 0.42), r=24, glow=0.8 if on else 0)
            label(cv, n, 560, y, 40, WHITE if on else GREY, o, 'sans_black')
        label(cv, '换一个 App：几秒钟', 1300, 400, 54, GOLD_HI, ease(lin(t, WT('m2', '几秒钟') - 0.3, WT('m2', '几秒钟') + 0.2)), 'sans_black')
        for i, (n, key) in enumerate(zip(('数据不用搬', '流程不用学', '关系不用放'), ('地址', '流程', '关系'))):
            oo = ease(lin(t, WT('m2', key) - 0.2, WT('m2', key) + 0.2))
            chip(cv, n, 1300, 540 + i * 100, oo * o, TEAL, 36, (0.06, 0.12, 0.10))
        cred(cv, ['rider2'], a); return
    if t < T('m5') - 0.1:
        a = ease(lin(t, T('m3') - 0.2, T('m3') + 0.3))
        o4 = ease(lin(t, T('m4') - 0.2, T('m4') + 0.3)) * float(t > T('m4') - 0.2); av = a * (1 - 0.92 * o4)
        label(cv, '几个 App 都装着，哪家便宜点哪家', W / 2, 160, 42, WHITE, av, 'serif_black')
        k = ease(lin(t, T('m3') + 0.3, WT('m3', '七千七百六十一万')))
        cs = ((520, 420), (780, 420), (650, 640))
        for (n, col), (x, y) in zip(APPS, cs):
            L = layer(); circle(L, (x, y), 210 * k + 1, fill=True); fill(cv, L, col, 0.22 * av)
            L = layer(); circle(L, (x, y), 210 * k + 1, 4); stroke_layer(cv, L, col, 0.9 * av, glow=0.6)
        for (n, col), (x, y), (dx, dy) in zip(APPS, cs, ((-110, -100), (110, -100), (0, 130))):
            label(cv, n, x + dx, y + dy, 36, col, av * ease((k - 0.9) / 0.1), 'sans_black')
        o = ease(lin(t, WT('m3', '七千七百六十一万') - 0.3, WT('m3', '七千七百六十一万') + 0.2)) * (1 - 0.92 * o4)
        stat(cv, 1480, 400, '7761', '万', o, size=130, usize=50, grad=GOLDG)
        label(cv, '同时用三个 App 的用户', 1480, 530, 40, WHITE, o, 'sans_bold')
        label(cv, '一年 +32.4%', 1480, 600, 48, GOLD_HI, o, 'sans_black')
        source(cv, 'QuestMobile《2025 即时零售行业流量竞争分析报告》', a)
        if o4 > 0:
            c = (W / 2, 470); R = 250; L = layer()
            for i in range(2):
                a0 = i * 180 + 20; a1 = a0 + 140
                pts = [(c[0] + R * math.sin(math.radians(d)), c[1] - R * math.cos(math.radians(d))) for d in np.linspace(a0, a1, 24)]
                poly(L, pts, 5); arrow(L, pts[-2], pts[-1], 5, 20)
            stroke_layer(cv, L, RED, o4, glow=1.0)
            chip(cv, '补贴抢过来', c[0] + R + 40, c[1], o4, GOLD, 38, (0.12, 0.10, 0.06), anchor='l')
            chip(cv, '补贴被抢走', c[0] - R - 40, c[1], o4, RED, 38, (0.14, 0.06, 0.06), anchor='r')
            label(cv, '钱花在“先抢过来”，后面却锁不住', W / 2, 820, 42, (1.0, 0.70, 0.62), o4, 'sans_black')
        return
    a = ease(lin(t, T('m5') - 0.2, T('m5') + 0.3))
    s, o = pop(t, HIT['notlocked'] - 0.4, 0.5)
    o6 = ease(lin(t, T('m6') - 0.2, T('m6') + 0.3)) * float(t > T('m6') - 0.2)
    y0 = 360 - 140 * o6
    big(cv, '用户多', W / 2 - 280, y0, 120, a=a, color=WHITE, glow=0.2)
    big(cv, '≠ 离不开', W / 2 + 240, y0, 120, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
    if o6 > 0:
        label(cv, '那什么样的客户，才真正离不开？', W / 2, 400, 42, WHITE, o6, 'sans_bold')
        label(cv, '产品嵌得越深，离开就越难', W / 2, 480, 46, GOLD_HI, ease(lin(t, WT('m6', '嵌得越深') - 0.3, WT('m6', '嵌得越深') + 0.2)), 'sans_black')
        layers3(cv, t, ease(lin(t, WT('m6', '一层一层') - 0.3, WT('m6', '一层一层') + 0.3)), -1, 620, cx=W / 2, hw=260)


# ═══════════════════════ 03 · 条件一：嵌得深 ═══════════════════════
def nav(cv, t, a, active, done=False):
    label(cv, '条件一：嵌得深', NAV_X, 200, 44, GOLD, a, 'serif_black')
    layers3(cv, t, a, active, 290, done=done, cx=NAV_X, hw=220)


def sc_sap(cv, t):
    bg(cv, t, (0.06, 0.07, 0.09))
    a = ease(lin(t, T('s1') - 0.2, T('s1') + 0.4))
    o10 = ease(lin(t, T('s10') - 0.2, T('s10') + 0.3)) * float(t > T('s10') - 0.2)
    nav(cv, t, a * (1 - 0.9 * o10), 0)
    if t < T('s4') - 0.1:
        o = ease(lin(t, T('s2') - 0.2, T('s2') + 0.3))
        pic(cv, 'sap_hq', 80, 480, 520, 800, o, 1.1, sat=0.85, gain=0.75, edge=COLD)
        label(cv, 'SAP · 企业管理系统（ERP）', RX, 190, 40, WHITE, o, 'sans_black')
        c = (RX, 480); mods = ('采购', '库存', '生产', '财务', '工资')
        def pos(i):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; return c[0] + 400 * math.cos(ang), c[1] + 210 * math.sin(ang)
        L = layer()
        for i, m in enumerate(mods):
            if ease(lin(t, WT('s2', m) - 0.2, WT('s2', m) + 0.2)) > 0.5: spoke(L, c, pos(i), 60)
        stroke_layer(cv, L, COLD, o * 0.8, glow=0.6)
        chip(cv, 'SAP', c[0], c[1], o, COLD, 44, (0.08, 0.10, 0.14))
        for i, m in enumerate(mods):
            x, y = pos(i); chip(cv, m, x, y, ease(lin(t, WT('s2', m) - 0.2, WT('s2', m) + 0.2)) * o, WHITE, 34)
        if t > T('s3') - 0.2:
            label(cv, '流程、数据、员工的习惯，都长在了系统里', RX, 800, 38, GOLD_HI, ease(lin(t, T('s3') - 0.2, T('s3') + 0.3)), 'sans_bold')
        cred(cv, ['sap_hq'], o); return
    if t < T('s8') - 0.1:
        o = ease(lin(t, T('s4') - 0.2, T('s4') + 0.3))
        pic(cv, 'lidl', 80, 480, 520, 800, o, 1.1, sat=0.85, gain=0.75, edge=(0.9, 0.75, 0.2))
        label(cv, 'Lidl · 德国超市巨头', RX, 190, 40, WHITE, o, 'sans_black')
        x0, x1, y = 720, 1760, 320; k = eout(lin(t, T('s5'), WT('s7', '叫停', end=True)))
        L = layer(); line(L, (x0, y), (x0 + (x1 - x0) * k, y), 5); stroke_layer(cv, L, GOLD, o, glow=1.0)
        label(cv, '2011 启动', x0, y + 45, 30, GOLD_HI, ease(lin(t, T('s5') - 0.2, T('s5') + 0.2)), 'sans_bold', anchor='l')
        label(cv, '2018 叫停', x1, y + 45, 30, RED, ease(lin(t, HIT['lidl'] - 0.3, HIT['lidl'])), 'sans_bold', anchor='r')
        if t > T('s6') - 0.2:
            o6 = ease(lin(t, T('s6') - 0.2, T('s6') + 0.3)) * (1 - ease(lin(t, T('s7') - 0.3, T('s7'))))
            chip(cv, 'Lidl：按进货价核算', RX - 280, 520, ease(lin(t, WT('s6', '进货价') - 0.2, WT('s6', '进货价') + 0.2)) * o6, GOLD, 34)
            chip(cv, 'SAP：按售价核算', RX + 280, 520, ease(lin(t, WT('s6', '售价') - 0.2, WT('s6', '售价') + 0.2)) * o6, COLD, 34)
            label(cv, '≠', RX, 520, 56, RED, ease(lin(t, WT('s6', '售价') + 0.1, WT('s6', '售价') + 0.4)) * o6, 'sans_black')
            label(cv, '让软件反过来迁就自己', RX, 640, 40, (1.0, 0.65, 0.58), ease(lin(t, WT('s6', '迁就') - 0.3, WT('s6', '迁就') + 0.2)) * o6, 'sans_bold')
        if t > T('s7') - 0.2:
            o7 = ease(lin(t, T('s7') - 0.2, T('s7') + 0.3))
            stat(cv, RX, 520, '≈ 5', '亿欧元', ease(lin(t, WT('s7', '五亿') - 0.3, WT('s7', '五亿') + 0.2)), col=RED, size=130, usize=50, grad=REDG)
            label(cv, '最后退回了旧系统', RX, 660, 40, WHITE, ease(lin(t, WT('s7', '退回') - 0.3, WT('s7', '退回') + 0.2)), 'sans_black')
            source(cv, '据报道（Lebensmittelzeitung，业内估计；Lidl 与 SAP 未确认金额）', o7)
        cred(cv, ['lidl'], o); return
    o = ease(lin(t, T('s8') - 0.2, T('s8') + 0.3)); ob = o * (1 - 0.93 * o10)
    label(cv, 'SAP 自己的老客户，升级新版本', RX, 190, 42, WHITE, ob, 'serif_black')
    f = 0.39 * eout(lin(t, WT('s8', '百分之三十九') - 0.6, WT('s8', '百分之三十九') + 0.2))
    ring(cv, (980, 450), 160, f, COLD, ob)
    stat(cv, 980, 440, '%d%%' % round(f * 100), '', ob, size=90, col=COLD)
    label(cv, '约 3.5 万家老版本（ECC）客户中', 980, 670, 28, GREY, ob, 'sans_med')
    label(cv, '签约迁移的比例 · 2024 年底', 980, 712, 28, GREY, ob, 'sans_med')
    if t > T('s9') - 0.2:
        o9 = ease(lin(t, T('s9') - 0.2, T('s9') + 0.3)) * (1 - 0.93 * o10); x0, x1, y = 1280, 1780, 450
        L = layer(); line(L, (x0, y), (x1, y), 4); stroke_layer(cv, L, GREY, o9 * 0.7)
        for x, yr, d, col, key in ((x0 + 90, '2027', '主流维护结束', COLD, '二零二七'), (x1 - 90, '2030', '多付维护费可用到', GOLD, '二零三零')):
            oo = ease(lin(t, WT('s9', key) - 0.2, WT('s9', key) + 0.2)) * o9
            L = layer(); circle(L, (x, y), 12, fill=True); stroke_layer(cv, L, col, oo, glow=1.2)
            label(cv, yr, x, y - 50, 40, col, oo, 'oswald'); label(cv, d, x, y + 50, 28, WHITE, oo, 'sans_med')
    if o10 > 0:
        big(cv, '宁可多付钱，也要晚点搬', W / 2, 360, 68, a=o10, color=WHITE, glow=0.2)
        s, oo = pop(t, HIT['pricing'] - 0.3, 0.5)
        big(cv, '多付的钱 = 定价权', W / 2, 530, 96, a=oo * o10, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
    source(cv, 'Gartner（The Register 转述）；SAP 维护政策：主流维护至 2027 年，延长维护加收 2% 至 2030 年', o)


def sc_dcs(cv, t):
    bg(cv, t, (0.06, 0.07, 0.08))
    a = ease(lin(t, T('s11') - 0.2, T('s11') + 0.4))
    full(cv, 'chemplant', t, T('s11') - 0.2, T('s15'), a * 0.9, sat=0.6, warm=0.1, gain=0.28)
    nav(cv, t, a, 1)
    if t < T('s14') - 0.1:
        o = ease(lin(t, T('s12') - 0.2, T('s12') + 0.3))
        pic(cv, 'ctrlroom', 80, 480, 520, 800, o, 1.1, sat=0.8, gain=0.75, edge=TEAL)
        label(cv, 'DCS · 集散控制系统 · 管着整座工厂', RX, 190, 40, WHITE, o, 'sans_black')
        for i, (n, key) in enumerate((('温度', '温度'), ('压力', '压力'), ('流量', '流量'))):
            oo = ease(lin(t, WT('s12', key) - 0.2, WT('s12', key) + 0.2)) * o; x = RX - 320 + i * 320
            v = 0.5 + 0.3 * math.sin(t * 1.7 + i * 2)
            L = layer(); arc(L, (x, 400), 90, -120, 120, 10); stroke_layer(cv, L, (0.25, 0.27, 0.30), oo)
            L = layer(); arc(L, (x, 400), 90, -120, -120 + 240 * v, 10); stroke_layer(cv, L, TEAL, oo, glow=0.8)
            label(cv, n, x, 530, 34, WHITE, oo, 'sans_bold')
        if t > T('s13') - 0.2:
            o13 = ease(lin(t, T('s13') - 0.2, T('s13') + 0.3))
            card(cv, RX - 520, 640, RX + 520, 760, (0.10, 0.10, 0.12), 0.94 * o13, TEAL, r=14, glow=0.4)
            label(cv, '一用十年以上 · 要换得等全厂停车检修', RX, 700, 38, TEAL, o13, 'sans_bold')
        cred(cv, ['ctrlroom', 'chemplant'], a); return
    o = ease(lin(t, T('s14') - 0.2, T('s14') + 0.3))
    label(cv, '中控技术 · DCS 国内占有率 · 2024', RX, 190, 42, WHITE, o, 'serif_black')
    f = 0.404 * eout(lin(t, WT('s14', '百分之四十点四') - 0.6, WT('s14', '百分之四十点四') + 0.2))
    ring(cv, (RX - 260, 440), 150, f, TEAL, o)
    stat(cv, RX - 260, 430, '%.1f%%' % (f * 100), '', o, size=64, col=TEAL)
    label(cv, '全国', RX - 260, 640, 34, WHITE, o, 'sans_bold')
    f2 = 0.632 * eout(lin(t, WT('s14', '化工') - 0.5, WT('s14', '六成') + 0.2))
    ring(cv, (RX + 260, 440), 150, f2, GOLD, o)
    stat(cv, RX + 260, 430, '%.1f%%' % (f2 * 100), '', o, size=64, col=GOLD)
    label(cv, '化工行业', RX + 260, 640, 34, WHITE, o, 'sans_bold')
    s, oo = pop(t, HIT['dcs'] - 0.3, 0.5)
    chip(cv, '连续十四年第一', RX, 770, oo, GOLD, 46, (0.12, 0.10, 0.06))
    source(cv, '中控技术 2024 年年报（睿工业统计）', o)
    cred(cv, ['chemplant'], a)


def sc_resist(cv, t):
    bg(cv, t, (0.06, 0.06, 0.08))
    a = ease(lin(t, T('s15') - 0.2, T('s15') + 0.4))
    full(cv, 'cleanroom', t, T('s15') - 0.2, T('s18'), a * (1 - ease(lin(t, T('s18') - 0.3, T('s18')))), sat=0.7, warm=-0.1, gain=0.28)
    o20 = ease(lin(t, T('s20') - 0.2, T('s20') + 0.3)) * float(t > T('s20') - 0.2)
    if o20 <= 0: nav(cv, t, a, 2)
    if t < T('s18') - 0.1:
        o = ease(lin(t, T('s16') - 0.2, T('s16') + 0.3))
        pic(cv, 'spin', 80, 480, 520, 800, o, 1.1, sat=0.85, gain=0.8, edge=GOLD)
        label(cv, '光刻胶：反复验证，才能量产', RX, 190, 40, WHITE, o, 'sans_black')
        for i, (n, key) in enumerate((('反复验证', '验证'), ('良率稳定', '良率'), ('上线量产', '量产'))):
            oo = ease(lin(t, WT('s16', key) - 0.2, WT('s16', key) + 0.2)) * o; x = RX - 360 + i * 360
            chip(cv, n, x, 330, oo, GOLD, 38, (0.12, 0.10, 0.06))
            if i < 2: label(cv, '→', x + 180, 330, 44, GREY, oo, 'sans_med')
        if t > T('s17') - 0.2:
            o17 = ease(lin(t, T('s17') - 0.2, T('s17') + 0.3))
            label(cv, '换一家供应商：从头再认证一遍', RX, 480, 42, WHITE, o17, 'sans_black')
            k = ease(lin(t, WT('s17', '十二') - 0.3, WT('s17', '二十四个月', end=True)))
            bar(cv, RX - 480, 590, RX + 480, k, GOLD, o17, 40)
            label(cv, '12–24 个月（先进制程，业内估计）', RX, 670, 32, GOLD_HI, o17 * k, 'sans_bold')
        cred(cv, ['spin', 'cleanroom'], a); return
    if t < T('s20') - 0.1:
        o = ease(lin(t, T('s18') - 0.2, T('s18') + 0.3))
        label(cv, '2019 · 日本收紧对韩国的光刻胶出口', RX, 190, 40, WHITE, o, 'serif_black')
        for x, n, col in ((RX - 330, '日本', (0.95, 0.95, 0.95)), (RX + 330, '韩国', COLD)):
            card(cv, x - 140, 290, x + 140, 410, (0.10, 0.10, 0.12), 0.94 * o, col, r=16, glow=0.4)
            label(cv, n, x, 350, 50, col, o, 'serif_black')
        k = ease(lin(t, WT('s18', '九成') - 0.6, WT('s18', '九成') + 0.2))
        L = layer(); arrow(L, (RX - 170, 350), (RX - 170 + 340 * k, 350), 8, 26); stroke_layer(cv, L, GOLD, o, glow=1.2)
        op = ease(lin(t, WT('s18', '九成') - 0.3, WT('s18', '九成') + 0.2))
        stat(cv, RX, 520, '92%', '', op, size=130, grad=GOLDG)
        label(cv, '韩国光刻胶进口来自日本的比例（2019 年 1–5 月，穆迪）', RX, 630, 28, GREY, o, 'sans_med')
        if t > T('s19') - 0.2:
            o19 = ease(lin(t, T('s19') - 0.2, T('s19') + 0.3))
            label(cv, '四处找货源、紧急备货', RX, 720, 40, WHITE, o19, 'sans_bold')
            big(cv, '不是不想换，是一时换不了', RX, 820, 56, a=ease(lin(t, WT('s19', '不是') - 0.3, WT('s19', '不是') + 0.2)), grad=GOLDG, glow=0.4)
        source(cv, '日本经产省 2019-07 出口管制；Al Jazeera 转述穆迪数据；Korea Times 2019-07', o)
        return
    label(cv, '嵌得越深，离开的代价就越大', W / 2, 220, 48, WHITE, o20, 'serif_black')
    layers3(cv, t, o20, 2, 330, done=True, cx=W / 2, hw=300)
    s, oo = pop(t, HIT['embedded'] - 0.3, 0.5)
    big(cv, '条件一：嵌得深', W / 2, 620, 110, a=oo * o20, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)


# ═══════════════════════ 04 · 条件二：越用越深 ═══════════════════════
def sc_deeper(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.2)
    a = ease(lin(t, T('d1') - 0.2, T('d1') + 0.4))
    s, o = pop(t, HIT['deeper'] - 0.3, 0.5)
    big(cv, '条件二：越用越深', W / 2, 160, 80, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.5)
    if t < T('d4') - 0.1:
        for i in range(10):
            ti = T('d2') + i * (SE('d2') - T('d2')) / 10
            oo = ease(lin(t, ti, ti + 0.3)) * a; y = 800 - i * 52; col = (COLD, TEAL, GOLD, (1.0, 0.65, 0.55))[i % 4]
            card(cv, 300 - i * 6, y - 22, 820 + i * 6, y + 22, mix(col, INK, 0.7), 0.95 * oo, col, r=8, glow=0.3)
            label(cv, ('数据', '定制', '流程', '会用它的人')[i % 4] + ' · 第 %d 年' % (i + 1), 560, y, 26, WHITE, oo, 'sans_bold')
        label(cv, '离开的代价，', 1420, 330, 46, GOLD_HI, ease(lin(t, WT('d2', '离开的代价') - 0.3, WT('d2', '离开的代价') + 0.2)), 'sans_black')
        label(cv, '跟着时间往上涨', 1420, 400, 46, GOLD_HI, ease(lin(t, WT('d2', '离开的代价') - 0.3, WT('d2', '离开的代价') + 0.2)), 'sans_black')
        if t > T('d3') - 0.2:
            o3 = ease(lin(t, T('d3') - 0.2, T('d3') + 0.3))
            card(cv, 1080, 500, 1760, 780, (0.12, 0.10, 0.07), 0.94 * o3, GOLD, r=16, glow=0.6)
            label(cv, 'Lidl 的难处', 1420, 560, 40, GOLD, o3, 'serif_black')
            label(cv, '老系统里攒了多年的流程和规则', 1420, 650, 34, WHITE, o3, 'sans_bold')
            label(cv, '新系统得一样一样地对上', 1420, 715, 34, WHITE, o3, 'sans_bold')
        return
    o = ease(lin(t, T('d4') - 0.2, T('d4') + 0.3))
    x0, x1, y0, y1 = 160, 1100, 290, 790
    L = layer(); line(L, (x0, y1), (x1, y1), 2); line(L, (x0, y0), (x0, y1), 2); stroke_layer(cv, L, GREY, o * 0.6)
    k = eout(lin(t, T('d4'), T('d4') + 2.0))
    up = [(x0 + (x1 - x0) * u, y1 - 60 - 380 * u ** 0.8) for u in np.linspace(0, k, 30)]
    dn = [(x0 + (x1 - x0) * u, y1 - 320 + 250 * u ** 0.9) for u in np.linspace(0, k, 30)]
    if len(up) > 1:
        L = layer(); poly(L, up, 5); stroke_layer(cv, L, TEAL, o, glow=0.8)
        L = layer(); poly(L, dn, 5); stroke_layer(cv, L, RED, o, glow=0.8)
    label(cv, '门槛越来越高：护城河在加深', x1, y0 - 20, 30, TEAL, o * ease(k * 2 - 1), 'sans_bold', anchor='r')
    label(cv, '迁移越来越容易：在慢慢失效', x1, y1 - 30, 30, (1.0, 0.65, 0.58), o * ease(k * 2 - 1), 'sans_bold', anchor='r')
    label(cv, '离开的门槛', x0 + 10, y0 - 20, 26, GREY, o, 'sans_med', anchor='l')
    label(cv, '理论示意', x0, y1 + 40, 24, GREY, o, 'sans_light', anchor='l'); label(cv, '时间 →', x1, y1 + 40, 24, GREY, o, 'sans_med', anchor='r')
    ob = ease(lin(t, WT('d4', '投资者') - 0.3, WT('d4', '投资者') + 0.2))
    big(cv, '这道门槛，', 1500, 440, 62, a=ob, grad=GOLDG, glow=0.4)
    big(cv, '在变高还是变低？', 1500, 540, 62, a=ob, grad=GOLDG, glow=0.4)


# ═══════════════════════ 05 · 条件三：不滥用 ═══════════════════════
def sc_abuse(cv, t):
    bg(cv, t, (0.05, 0.06, 0.08))
    a = ease(lin(t, T('v1') - 0.2, T('v1') + 0.4))
    if t < T('v2') - 0.1:
        s, o = pop(t, HIT['abuse'] - 0.3, 0.5)
        big(cv, '条件三：不滥用', W / 2, CY - 40, 110, a=o, scale=0.9 + 0.1 * s, grad=GOLDG, glow=0.6)
        label(cv, '最容易被忽略', W / 2, CY + 100, 44, GREY, a, 'sans_bold'); return
    full(cv, 'servers', t, T('v2') - 0.2, T('v5'), ease(lin(t, T('v2') - 0.2, T('v2') + 0.3)) * (1 - ease(lin(t, T('v5') - 0.3, T('v5')))), sat=0.4, warm=-0.3, gain=0.24)
    if t < T('v4') - 0.1:
        o = ease(lin(t, T('v2') - 0.2, T('v2') + 0.3))
        big(cv, 'VMware', 400, 300, 100, a=o, fname='playfair', color=(0.85, 0.90, 1.0), glow=0.3)
        label(cv, '客户为什么走不掉？', 400, 420, 44, WHITE, o, 'serif_black')
        c = (1300, 470); nodes = (('成千上万台虚拟机', '虚拟机'), ('备份', '备份'), ('监控', '监控'), ('安全', '安全'), ('运维团队', '运维团队'))
        def pos(i):
            ang = -math.pi / 2 + i * 2 * math.pi / 5; return c[0] + 400 * math.cos(ang), c[1] + 250 * math.sin(ang)
        o3 = ease(lin(t, T('v3') - 0.2, T('v3') + 0.3)); L = layer()
        for i, (n, key) in enumerate(nodes):
            if ease(lin(t, WT('v3', key) - 0.2, WT('v3', key) + 0.2)) > 0.5: spoke(L, c, pos(i), 75)
        stroke_layer(cv, L, COLD, o3 * 0.8, glow=0.6)
        chip(cv, 'VMware', c[0], c[1], o3, COLD, 42, (0.08, 0.10, 0.14))
        for i, (n, key) in enumerate(nodes):
            x, y = pos(i); chip(cv, n, x, y, ease(lin(t, WT('v3', key) - 0.2, WT('v3', key) + 0.2)) * o3, WHITE, 32)
        ob = ease(lin(t, WT('v3', '搬家') - 0.3, WT('v3', '搬家') + 0.2))
        label(cv, '搬家：', 400, 560, 36, GOLD_HI, ob, 'sans_black')
        label(cv, '重新测试 · 重新培训 · 冒停机风险', 400, 620, 34, GOLD_HI, ob, 'sans_bold')
        cred(cv, ['servers'], o); return
    if t < T('v6') - 0.1:
        o = ease(lin(t, T('v4') - 0.2, T('v4') + 0.3))
        label(cv, '博通：最大一万家客户里', 520, 200, 42, WHITE, o, 'serif_black')
        f = 0.87 * eout(lin(t, HIT['adopt'] - 0.6, HIT['adopt'] + 0.2))
        ring(cv, (520, 450), 160, f, GOLD, o)
        stat(cv, 520, 440, '%d%%' % round(f * 100), '', o, size=84, grad=GOLDG)
        label(cv, '已换成新的订阅套餐', 520, 670, 32, WHITE, o, 'sans_bold')
        label(cv, '（陈福阳，2025 年 3 月）', 520, 720, 28, GREY, o, 'sans_med')
        if t > T('v5') - 0.2:
            o5 = ease(lin(t, T('v5') - 0.2, T('v5') + 0.3))
            label(cv, '可客户也在算账', 1400, 250, 44, WHITE, o5, 'serif_black')
            k = eout(lin(t, HIT['exodus'] - 0.6, HIT['exodus'] + 0.3))
            bar(cv, 1000, 420, 1800, 0.35 * k, RED, o5, 48)
            label(cv, '35%', 1000 + 800 * 0.35 * k + 80, 420, 44, RED, o5 * k, 'oswald')
            label(cv, '高德纳预测：三年内迁到别的平台的', 1400, 520, 30, GREY, o5, 'sans_med')
            label(cv, 'VMware 工作负载', 1400, 565, 30, GREY, o5, 'sans_med')
        source(cv, '博通 2025 年 3 月财报电话会；Gartner 2025-09 预测', o); return
    o = ease(lin(t, T('v6') - 0.2, T('v6') + 0.3))
    for i, (n, d, col, key) in enumerate((('门槛', '算过账，还能走', GOLD, '门槛'), ('监狱', '永远走不了', GREY, '监狱'))):
        oo = ease(lin(t, WT('v6', key) - 0.2, WT('v6', key) + 0.2)) * o; x = (340, 760)[i]
        L = layer(); rect(L, x - 120, 200, x + 120, 500, fill=False, w=6, r=6)
        if i == 1:
            for j in range(5): line(L, (x - 80 + j * 40, 200), (x - 80 + j * 40, 500), 4)
        stroke_layer(cv, L, col, oo, glow=0.8)
        label(cv, n, x, 570, 50, col, oo, 'serif_black'); label(cv, d, x, 635, 32, WHITE, oo, 'sans_med')
    strike(cv, 760, 570, 160, ease(lin(t, WT('v6', '不是') - 0.1, WT('v6', '不是') + 0.4)), o)
    oz = ease(lin(t, WT('v6', '涨价') - 0.3, WT('v6', '涨价') + 0.2))
    label(cv, '涨价涨过了离开的代价，', 1440, 260, 36, (1.0, 0.70, 0.62), oz, 'sans_bold')
    label(cv, '客户就会咬牙离开', 1440, 315, 36, (1.0, 0.70, 0.62), oz, 'sans_bold')
    if t > T('v7') - 0.2:
        o7 = ease(lin(t, T('v7') - 0.2, T('v7') + 0.3))
        label(cv, '今天多收的钱 → 明天流失的客户', 1440, 430, 34, WHITE, o7, 'sans_bold')
        ob = ease(lin(t, WT('v7', '真正') - 0.3, WT('v7', '真正') + 0.2))
        big(cv, '在门槛之内，', 1440, 560, 56, a=ob, grad=GOLDG, glow=0.4)
        big(cv, '让客户仍然觉得值', 1440, 650, 56, a=ob, grad=GOLDG, glow=0.4)


# ═══════════════════════ 06 · 门槛怎么被拆掉 ═══════════════════════
def sc_break(cv, t):
    bg(cv, t, (0.07, 0.06, 0.07))
    a = ease(lin(t, T('f1') - 0.2, T('f1') + 0.4))
    label(cv, '门槛，还会被别人拆掉', W / 2, 190, 54, WHITE, a, 'serif_black')
    rows = (('监管', ('携号转网：', '把号码这道门槛拿掉'), 'f2', '监管', TEAL), ('对手', ('补贴、免费迁移工具、', '兼容格式：', '替客户付搬家的钱'), 'f3', '对手', GOLD),
            ('技术换代', ('本地机房到云、', '旧系统到新平台：', '客户重新选一次'), 'f4', '技术换代', COLD))
    for i, (n, d, lid, key, col) in enumerate(rows):
        s, o = pop(t, WT(lid, key) - 0.2, 0.45); x = 340 + i * 620
        card(cv, x - 290, 300, x + 290, 760, mix(col, INK, 0.8), 0.94 * o, col, r=16, glow=0.6)
        label(cv, n, x, 390, 58, col, o, 'serif_black')
        for j, part in enumerate(d): label(cv, part, x, 510 + j * 56, 34, WHITE, o, 'sans_med')


# ═══════════════════════ 07 · 中国考题 ═══════════════════════
def sc_china(cv, t):
    bg(cv, t, (0.09, 0.06, 0.05))
    if t < T('g4') - 0.1:
        a = ease(lin(t, T('g1') - 0.2, T('g1') + 0.3))
        o = ease(lin(t, T('g2') - 0.2, T('g2') + 0.3))
        full(cv, 'chemplant', t, T('g2') - 0.2, T('g4'), o * 0.8, sat=0.6, warm=0.1, gain=0.22)
        big(cv, '中国考题', W / 2, 170, 84, a=a, grad=GOLDG)
        big(cv, '中控技术', W / 2, 280, 60, a=o, color=TEAL, glow=0.3)
        rows = (('嵌得深', '✓', '一套 DCS 管着整座工厂', WT('g2', '嵌得深')),
                ('越用越深', '✓', '装进去越多，升级、备件、服务越多', WT('g2', '越用越深')),
                ('接得上增长？', '?', '新建工厂变少以后', WT('g3', '新建')),
                ('不滥用？', '?', '涨价时能否守住分寸', WT('g3', '涨价')))
        scorecard(cv, t, W / 2 - 520, 340, rows, o, w=1040, mx=320)
        source(cv, '只提出检验问题，不下结论', o)
        cred(cv, ['chemplant'], o); return
    a = ease(lin(t, T('g4') - 0.2, T('g4') + 0.3))
    full(cv, 'rider', t, T('g4') - 0.2, HIT['logo'], a * 0.8, sat=0.6, warm=0.1, gain=0.22)
    big(cv, '美团', W / 2, 180, 100, a=a, color=(1.0, 0.82, 0.30), glow=0.3)
    rows = (('转换成本', '✗', '很低：补贴一来，份额被分走', WT('g4', '转换成本')),
            ('补贴退坡后', '✓', '2026 年二季度核心本地商业 +56.7 亿元', WT('g5', '退坡')))
    scorecard(cv, t, 100, 300, rows, a, w=920, mx=300)
    if t > T('g6') - 0.2:
        o = ease(lin(t, T('g6') - 0.2, T('g6') + 0.3))
        card(cv, 1100, 300, 1820, 620, (0.12, 0.10, 0.07), 0.94 * o, GOLD, r=16, glow=0.6)
        label(cv, '留住它的，也许不是转换成本', 1460, 380, 36, WHITE, o, 'sans_bold')
        label(cv, '而是配送网络的规模和密度', 1460, 460, 40, GOLD_HI, o, 'sans_black')
        label(cv, '下几期：规模经济 · 网络效应', 1460, 550, 30, GREY, ease(lin(t, WT('g6', '规模经济') - 0.3, WT('g6', '规模经济') + 0.2)), 'sans_med')
    source(cv, '美团 2026 年中期业绩（2026-08-28）', a)
    cred(cv, ['rider'], a)


# ═══════════════════════ 08 · 验证清单 ═══════════════════════
def sc_checklist(cv, t):
    bg(cv, t, (0.07, 0.07, 0.08))
    a = ease(lin(t, T('c1') - 0.2, T('c1') + 0.4))
    big(cv, '转换成本验证清单', W / 2, 170, 76, a=a, grad=GOLDG, glow=0.4)
    for i, (n, d) in enumerate(CHECKS):
        s, o = pop(t, HIT['check%d' % i] - 0.15, 0.45)
        x0 = (130, 990)[i % 2]; y = (320, 470)[i // 2]
        card(cv, x0, y - 60, x0 + 800, y + 60, (0.10, 0.10, 0.12), 0.92 * o, GOLD, r=14, glow=0.4)
        label(cv, '%d' % (i + 1), x0 + 60, y, 48, GOLD, o, 'oswald')
        label(cv, n, x0 + 130, y - 18, 40, WHITE, o, 'sans_black', anchor='l')
        label(cv, d, x0 + 130, y + 28, 28, GREY, o, 'sans_med', anchor='l')
    if t > T('c3') - 0.2:
        o = ease(lin(t, T('c3') - 0.2, T('c3') + 0.3))
        label(cv, '再问两个问题', W / 2, 640, 38, GREY, o, 'sans_bold')
        chip(cv, '门槛在变高，还是变低？', W / 2 - 400, 740, ease(lin(t, HIT['q_high'] - 0.3, HIT['q_high'] + 0.2)), TEAL, 38)
        chip(cv, '公司有没有在滥用它？', W / 2 + 400, 740, ease(lin(t, HIT['q_abuse'] - 0.3, HIT['q_abuse'] + 0.2)), (1.0, 0.65, 0.58), 38)


# ═══════════════════════ 09 · 答案 ═══════════════════════
FINAL_Y = (530, 680)


def sc_answer(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06)); DUST.draw(cv, t, GOLD, 0.35)
    o1 = ease(lin(t, WT('z1', '用户多') - 0.3, WT('z1', '用户多') + 0.2))
    big(cv, '用户多，不等于离不开', W / 2, 220, 64, a=o1, color=WHITE, glow=0.2)
    o2 = ease(lin(t, WT('z1', '离不开，也') - 0.3, WT('z1', '离不开，也') + 0.2))
    big(cv, '离不开，也不等于可以随便涨价', W / 2, 330, 58, a=o2, color=(0.85, 0.85, 0.88), glow=0.1)
    o3 = ease(lin(t, T('z2') - 0.2, T('z2') + 0.3))
    big(cv, '转换成本让客户走不起', W / 2, FINAL_Y[0], 84, a=o3, color=WHITE, glow=0.3)
    big(cv, V.FINAL_LINE, W / 2, FINAL_Y[1], 96, a=ease(lin(t, WT('z2', '不滥用') - 0.3, WT('z2', '不滥用') + 0.2)), grad=GOLDG, glow=0.7)


def sc_end(cv, t):
    bg(cv, t, (0.07, 0.065, 0.06))



# ═══════════════════════════ 编排 ═══════════════════════════
CLIPS = V.CLIPS


def load_clips():
    for k in ('riders', 'datacenter'):
        if os.path.exists(os.path.join(MEDIA, 'clips', k + '_h.mp4')): CLIPS[k] = Clip(k + '_h.mp4', 1920, 0.5)


SC = [
    (0.0, T('o5') - 0.3, sc_delivery), (T('o5') - 0.3, T('o9') - 0.3, sc_vmware), (T('o9') - 0.3, HIT['title'], sc_contrast),
    (HIT['title'], T('p1') - 0.25, sc_title), (T('p1') - 0.25, T('p6') - 0.3, sc_phone), (T('p6') - 0.3, T('m1') - 0.3, sc_bill),
    (T('m1') - 0.3, T('s1') - 0.3, sc_waimai), (T('s1') - 0.3, T('s11') - 0.3, sc_sap), (T('s11') - 0.3, T('s15') - 0.3, sc_dcs),
    (T('s15') - 0.3, T('d1') - 0.3, sc_resist), (T('d1') - 0.3, T('v1') - 0.3, sc_deeper), (T('v1') - 0.3, T('f1') - 0.3, sc_abuse),
    (T('f1') - 0.3, T('g1') - 0.3, sc_break), (T('g1') - 0.3, T('c1') - 0.3, sc_china), (T('c1') - 0.3, T('z1') - 0.3, sc_checklist),
    (T('z1') - 0.3, HIT['logo'], sc_answer), (HIT['logo'], TOTAL + 1, sc_end)]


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
        for fi in range(f0, f1):
            p.stdin.write(to8(render(fi)).tobytes())
            if (fi - f0) % 150 == 0: print('chunk', f0, fi, flush=True)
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
