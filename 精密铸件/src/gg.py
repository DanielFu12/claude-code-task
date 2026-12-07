"""第二季第四期《买贵了——巴菲特与精密铸件》全部镜头（开场、片名、第一至七章、下期预告）。

版式：竖版上方画窗（cy≈540，1000×560）放真实影像，下方 y 880–1420 放动画解读，y≈1462 出处，y≈1555 字幕；
横版（ORIENT=h）原生排版：画窗 → 左栏（common.WIN_H），解读 → 右栏（common.PANEL_H，film.py 设为默认版块），
片名与片尾 → 居中大块（FULL_H），出处、字幕、导航按横版单独排。镜头代码只写一套设计坐标。
素材（逐句对应旁白，vseq 按词锚点切换）：
  · 维基共享资源照片与影片（src/fetch_commons2.py）：熔模铸造工序、涡轮叶片、单晶叶片、发动机、怀曼-戈登锻压机与工厂（精密铸件旗下）、
    波音与空客总装线、停飞的 737 MAX、疫情中的机场、太阳谷、奥马哈、美国联邦贸易委员会、伊斯卡所在的特芬工业园等；
    别家工厂的画面在署名里写明是谁家的；
  · 本系列成片片段 s1_ko88、s1_ko98（回顾 · 可口可乐）；
  · 其余为并购委托书、年报、致股东信数据的图表与示意动画；客户只写名字，不画任何公司的商标。
时间全部挂在旁白句子与词锚点上（WT 用朗读文本）。
"""
from gg_base import *          # noqa
from gg_base import _SAY, _landmask        # noqa
from script import SEASON      # noqa
import csv
from gg_base import _SAY, _landmask        # noqa
from script import SEASON      # noqa

WCY, WH = 540, 560          # 上方画窗 1000×560（y 260–820，在章节导航之下）
RED_X = C(225, 70, 60)
SILVER = C(190, 198, 212)
NS_C = C(120, 160, 230)


QL_Y = 862 if HZ else 905          # 引语卡上方的小标签：横版引语卡按屏幕字号排，卡更高，标签上移免得被卡边切到


def WIN(cv):
    """画窗版块：竖版不变；横版放进左栏"""
    return at(cv, WIN_V, WIN_H)


def FULLB(cv):
    return at(cv, FULL_V, FULL_H)


def A(t, t0, t1, fi=0.4, fo=0.4):
    e = env(t, t0, t1, fi, fo)
    if e > 0: xf_block(t, t0, t1, fi, fo, e)       # 登记镜头包络：交叉淡化时文字先出后进（engine._xf_block_gate）
    return e


def CHE(cid):
    """本章画面结束时刻：下一章（章节卡）开始后 0.2 秒；第七章为片尾开始后 0.4 秒"""
    k = int(cid[2])
    return CH['ch%d' % (k + 1)][0] + 0.2 if k < 7 else CH['end'][0] + 0.4


def win2(i, j=None, pre=0.45, post=-0.1):
    """从 i 句开口前 pre 秒，到 j（或 i）句之后的下一句开口后 0.1 秒（前后镜头叠化，不掉黑）"""
    j = j or i
    nx = nxt(j)
    end = (S(nx) - post) if nx else E(j) + 0.6
    if nx and SEG[nx]['ch'] != SEG[j]['ch']:
        end = CHE(SEG[j]['ch'])
    return S(i) - pre, end


def appear(t, i, sub, d=0.45, lead=0.1):
    """词锚点 sub 开口前 lead 秒开始，用 d 秒缓入"""
    return eo((t - WT(i, sub) + lead) / d)


def cross(cv, x, y, r, a, col=RED_X, th=6):
    if a <= 0.004: return
    cv.line((x - r, y - r), (x + r, y + r), col, a, th); cv.line((x - r, y + r), (x + r, y - r), col, a, th)


def tick(cv, x, y, r, a, col=GOLD_L, th=6):
    if a <= 0.004: return
    cv.line((x - r, y), (x - r * 0.3, y + r * 0.7), col, a, th); cv.line((x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.8), col, a, th)


def vis(cv, t, t0, t1, names, a, focus=None, cap=None):
    """画窗：names 按顺序取第一张已入库的照片（c_*）；没有照片或首项是影片时，把影片按原速串接"""
    photos = [n for n in names if n.startswith('c_') and M.have(n)]
    clips = [n for n in names if not n.startswith('c_') and M.have(n)]
    if photos and (names[0].startswith('c_') or not clips):
        photo_win(cv, photos[0], t, t0, t1, cy=WCY, h=WH, a=a, cap=cap if cap is not None else capof(photos[0]), focus=focus or (0.5, 0.5))
    elif clips:
        seq(cv, t, t0, t1, clips, cy=WCY, h=WH, a=a, cap=cap, focus=focus)


XF = 0.45      # vseq 段间叠化


def vseq(cv, t, t0, t1, items, a, bounds=None):
    with WIN(cv): _vseq(cv, t, t0, t1, items, a, bounds)


def _vseq(cv, t, t0, t1, items, a, bounds=None):
    """画窗里按顺序换几张与旁白对应的照片 / 影片（2026-12-06 用户反馈“素材对不上”后改用）。
    items：名称，或 (名称, 选项)。选项：w 时长权重；focus；z=(z0, z1) 推拉；pan；cap 说明；src 影片起点秒；fit='contain'。
    段与段真叠化（前一段不淡出，后一段压上来淡入）；署名小字先出后入，叠化时两行字不重叠。"""
    its = [(x, {}) if isinstance(x, str) else x for x in items]
    keep = [M.have(n) for n, o in its]
    if bounds and len(bounds) == len(its) - 1:   # 缺素材时连同它的切点一起去掉：前一段顺延，不留空窗
        bounds = [b_ for j, b_ in enumerate(bounds) if keep[j + 1] and any(keep[:j + 1])]
    its = [x for x, k in zip(its, keep) if k]
    if not its or not (t0 - 0.1 <= t <= t1 + 0.1): return
    n_ = len(its)
    if bounds:                                   # 按旁白词锚点切换：第 j 段在 bounds[j-1] 处叠化完成一半
        cuts = [t0] + [b_ - XF / 2 for b_ in bounds] + [t1]
        ds = [cuts[j + 1] - cuts[j] + (XF if j < n_ - 1 else 0) for j in range(n_)]
    else:
        tot = t1 - t0 + XF * (n_ - 1)
        wts = [o.get('w', 1.0) for _, o in its]
        ds = [tot * w_ / sum(wts) for w_ in wts]
        # 影片段不许超出可用时长（超出会被放慢）：多出来的时间匀给照片段
        cap_ = [M.USABLE[nm][1] - o.get('src', M.USABLE[nm][0]) - 0.1 if not nm.startswith('c_') and nm in M.USABLE else 1e9 for nm, o in its]
        extra = sum(max(d - c, 0) for d, c in zip(ds, cap_))
        ph = [j for j, (nm, _) in enumerate(its) if nm.startswith('c_')]
        if extra > 0 and ph:
            ds = [min(d, c) for d, c in zip(ds, cap_)]
            pw = sum(wts[j] for j in ph)
            for j in ph: ds[j] += extra * wts[j] / pw
    s0 = t0
    for j, ((nm, o), d) in enumerate(zip(its, ds)):
        s1 = s0 + d; last = j == n_ - 1
        if s0 - 0.05 <= t <= s1 + 0.05:
            isv = not nm.startswith('c_')
            fc = o.get('focus', (0.5, 0.5))
            if isv:
                st = o.get('src', M.USABLE.get(nm, (0, 0))[0])
                if os.environ.get('LOOPLOG') and st + d > M.USABLE.get(nm, (0, 1e9))[1] + 0.05:
                    open(os.environ['LOOPLOG'], 'a').write(f'vseq {nm} needs {st + d:.1f}s > {M.USABLE[nm][1]:.1f}s at {s0:.1f}\n')
                z0, z1 = o.get('z', (1.0, 1.04))
            else:
                st = 0.0
                z0, z1 = o.get('z', (1.0, 1.03) if (nm in PORTRAIT or o.get('fit') == 'contain') else (1.02, 1.12))
            fit = o.get('fit', 'contain' if nm in PORTRAIT else 'cover')
            M.frame(cv, nm, t, s0, s1, cy=WCY, w=1000, h=WH, z0=z0, z1=z1, focus=fc, pan=o.get('pan', (0, 0, 0, 0)), a=a,
                    fi=0.4 if j == 0 else XF, fo=0.4 if last else XF, src_t0=st, speed=1.0, credit=False, hold=not last, fit=fit)
            # 署名：入场在叠化后半段淡入，退场在叠化前半段淡出
            ka = eo((t - s0 - (XF * 0.5 if j else 0.0)) / (XF * 0.5 if j else 0.4))
            kb = 1.0 if last else 1 - eo((t - (s1 - XF)) / (XF * 0.5))
            if last: kb = 1 - eo((t - (s1 - 0.4)) / 0.4)
            kc = a * min(ka, kb) * cl((0.12 - card_env(t)) / 0.12)
            if kc > 0.004:
                txt, fs = M.fit_credit(o.get('cap', capof(nm)), M.credit_text(nm))
                cv.text(txt, VW / 2, WCY + WH / 2 + 30, fs, 'sans_light', col=(0.62, 0.60, 0.58), a=kc * 0.9)
        s0 = s1 - XF


def recap(cv, t, t0, t1, clip, label, a=1.0):
    """回顾：本系列成片片段整幅放进画窗；左上角金色「回顾 · 某期」标签"""
    al = env(t, t0, t1, 0.45, 0.45) * a
    if al <= 0.004: return
    with WIN(cv): _recap(cv, t, t0, t1, clip, label, al)


def _recap(cv, t, t0, t1, clip, label, al):
    M.frame(cv, clip, t, t0, t1, cy=WCY, w=1000, h=WH, z0=1.0, z1=1.0, a=al, fit='contain', warm=0.0, sat=1.0,
            cap='本系列成片片段', hold=False, src_t0=M.USABLE.get(clip, (0, 0))[0])
    k = eo((t - t0 - 0.2) / 0.5)
    chip(cv, '回顾 · ' + label, 90, 300, 28, al * k, col=GOLD_L, anchor='l')


GATES = [('第一关', '优势是真的吗', 'IS IT REAL'), ('第二关', '对手学得来吗', 'CAN IT BE COPIED')]


def two_gates(cv, t, a, ks, y=1110, hl=None, done=(0, 0)):
    for j, (g, txt, en) in enumerate(GATES):
        k = ks[j]
        if k <= 0: continue
        x = 300 + j * 480; yy = y + 30 * (1 - k)
        on = hl is None or hl == j
        cv.rrect(x - 215, yy - 120, x + 215, yy + 120, 18, (0.06, 0.06, 0.08), a * k * 0.94)
        cv.rrect(x - 215, yy - 120, x + 215, yy + 120, 18, GOLD if on else GOLD_D, a * k * (0.95 if on else 0.5), fill=False, th=3, glow=0.12 if on else 0)
        cv.text(g, x, yy - 62, 34, 'sans_bold', col=GOLD_L if on else GREY, a=a * k)
        cv.text(txt, x, yy + 6, 42, 'serif_black', col=CREAM if on else GREY, a=a * k)
        cv.text(en, x, yy + 74, 22, 'sans_med', col=GOLD_D, a=a * k, track=0.12)
        if done[j] > 0:
            cv.circle((x + 170, yy - 92), 34, GOLD_L, a * done[j], 4)
            tick(cv, x + 170, yy - 92, 18, a * done[j])


def flow_box(cv, x, y, txt, a, col=GOLD, w=260, h=86, sub=None, size=34):
    if a <= 0.004: return
    cv.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 16, (0.06, 0.06, 0.08), a * 0.92)
    cv.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 16, col, a * 0.85, fill=False, th=2)
    cv.text(txt, x, y - (12 if sub else 0), size, 'sans_bold', col=CREAM, a=a)
    if sub: cv.text(sub, x, y + 24, 20, 'sans_light', col=GREY, a=a)


def stack_bar(cv, t, t0, a, y, parts, x0=110, x1=970, h=64, label=None, total_txt=None, step=0.35, fmt=lambda v: f'{v:g}%'):
    """横向堆叠条：parts = [(名称, 数值, 颜色)]（按总和归一），从左到右依次长出；名称写在色块下方"""
    tot = sum(p[1] for p in parts)
    x = x0; tt = t0
    for j, (nm, v, col) in enumerate(parts):
        e = eexp((t - tt) / 0.7)
        L = (x1 - x0) * v / tot
        if e > 0:
            gbar(cv, x, y - h / 2, x + max(L * e, 2), y + h / 2, col, a, horizontal=True, glow=0.1, sheen_t=t - tt)
            cv.text(fmt(v), x + L / 2, y, 26, 'sans_bold', col=INK if col is not GREY else CREAM, a=a * min(1, e * 2))
            cv.text(nm, x + L / 2, y + h / 2 + 26 + (24 if j % 2 else 0), 22, 'sans_med', col=CREAM, a=a * min(1, e * 2))
        x += L; tt += step
    if label: cv.text(label, x0, y - h / 2 - 28, 26, 'sans_med', col=CREAM, a=a, anchor='l')
    if total_txt: cv.text(total_txt, x1, y - h / 2 - 30, 34, 'sans_bold', col=GOLD_L, a=a * eo((t - tt) / 0.5), anchor='r')


def item_list(cv, t, a, rows, ks, cur, y0=960, dy=130, col=GOLD):
    """编号清单：rows = [(标题, 小字)]"""
    for j, (nm, sub) in enumerate(rows):
        k = ks[j]
        if k <= 0: continue
        y = y0 + j * dy; on = j == cur
        cv.rrect(90, y - 52, 990, y + 52, 14, (0.07, 0.07, 0.09) if on else (0.05, 0.05, 0.06), a * k * 0.9)
        cv.rrect(90, y - 52, 990, y + 52, 14, col if on else GREY, a * k * (0.9 if on else 0.4), fill=False, th=2)
        cv.text(f'0{j + 1}', 145, y, 34, 'oswald', col=col if on else GREY, a=a * k)
        cv.text(nm, 210, y - 16, 34, 'sans_bold', col=CREAM if on else GREY, a=a * k, anchor='l')
        cv.text(sub, 210, y + 26, 22, 'sans_light', col=CREAM if on else GREY, a=a * k, anchor='l')


def compare_bars(cv, t, a, rows, x0=150, x1=760, y0=1010, dy=120, vmax=None, unit=''):
    """横向对照条：rows = [(标签, 数值, 文字, 颜色, 出现时刻)]，标签在条上方"""
    vmax = vmax or max(r[1] for r in rows)
    for j, (lb, v, txt, col, ts) in enumerate(rows):
        e = eexp((t - ts) / 0.9)
        if e <= 0: continue
        y = y0 + j * dy
        L = max((x1 - x0) * v / vmax * e, 6)
        cv.text(lb, x0, y - 44, 28, 'sans_med', col=CREAM, a=a * min(1, e * 2), anchor='l')
        gbar(cv, x0, y - 22, x0 + L, y + 22, col, a, horizontal=True, glow=0.12, sheen_t=t - ts)
        cv.text(txt, x0 + L + 16, y, 36, 'sans_bold', col=GOLD_L if col is GOLD else CREAM, a=a * min(1, e * 2), anchor='l', shadow=0.6)






# ======================================================================== 本期构件
RED_D = C(170, 60, 52)
STEEL = C(150, 160, 178)
HOT = C(255, 150, 60)
PROFIT = [(2015, 25.39), (2016, 17.0), (2017, 15.0), (2018, 17.0), (2019, 18.3), (2020, 6.5), (2021, 12.0), (2022, 12.0),
          (2023, 15.0), (2024, 18.7), (2025, 25.0)]       # 亿美元：2015 财年 PCC 10-K；2020–2023 年 10-K 金额；其余按 10-K 增幅推算（核实笔记第八节）


def ring(cv, cx, cy, R, parts, a, k, th=34, label=None, sub=None):
    """环形图：parts = [(名称, 百分比, 颜色)]"""
    if a <= 0.004 or k <= 0: return
    ang = -math.pi / 2
    tot = 0
    for nm, v, col in parts:
        span = 2 * math.pi * v / 100.0 * eexp(k)
        if span > 0.01: cv.arc((cx, cy), R, ang, ang + span - 0.02, col, a, th=th)
        ang += span; tot += v
    if label: cv.text(label, cx, cy, 50, 'sans_bold', col=GOLD_L, a=a * k)
    if sub: cv.text(sub, cx, cy + R + th / 2 + 30, 22, 'sans_light', col=CREAM, a=a * k)


def news_card(cv, x, y, w, head, body, a, col=GOLD):
    if a <= 0.004: return
    cv.rrect(x - w / 2, y - 80, x + w / 2, y + 80, 14, (0.07, 0.07, 0.09), a * 0.92)
    cv.rrect(x - w / 2, y - 80, x + w / 2, y + 80, 14, col, a * 0.8, fill=False, th=2)
    cv.text(head, x - w / 2 + 24, y - 44, 24, 'sans_bold', col=col, a=a, anchor='l')
    for j, ln in enumerate(body):
        cv.text(ln, x - w / 2 + 24, y + 4 + j * 36, 26, 'sans_med', col=CREAM, a=a, anchor='l')


# ------------------------------------------------------------------ 世界点阵地图（Natural Earth 陆地遮罩，公有领域）：厂区位置示意
SITES = {   # 名称: (纬度, 经度, 标签)
    'hsinchu': (24.78, 121.0, '新竹'), 'taichung': (24.21, 120.62, '台中'), 'tainan': (23.11, 120.27, '台南'), 'kaohsiung': (22.70, 120.33, '高雄'),
    'arizona': (33.7, -112.1, '亚利桑那'), 'kumamoto': (32.88, 130.83, '熊本'), 'dresden': (51.05, 13.74, '德累斯顿'),
    'nanjing': (32.06, 118.8, '南京'), 'shanghai': (31.0, 121.2, '上海'), 'washington': (45.6, -122.4, '华盛顿州'),
}
_WM = {}


def swap(t, T, d=0.35):
    """同一位置换字：旧的在 T 之前 d 秒内淡出，新的从 T 起淡入（先出后入，不叠字）"""
    return 1 - eo((t - (T - d)) / d), eo((t - T) / d)


def tline(cv, t, a, nodes, y=1010, x0=120, x1=960, grow=None):
    """时间轴：nodes = [(日期, 说明, 出现时刻, 颜色)]，节点等距；轴线随第一个节点长出；说明分行写在节点下方"""
    n = len(nodes)
    k0 = eo((t - nodes[0][2] + 0.2) / 0.6)
    if k0 <= 0: return
    cv.line((x0, y), (x0 + (x1 - x0) * k0, y), GOLD_D, a * 0.8, 2)
    for j, (d, lb, ts, col) in enumerate(nodes):
        k = eo((t - ts + 0.1) / 0.45)
        if k <= 0: continue
        x = x0 + (x1 - x0) * (j + 0.5) / n
        cv.glow_dot((x, y), 9, GOLD_L if col is None else col, a * k)
        cv.text(d, x, y - 44 - 10 * (1 - k), 34, 'oswald', col=GOLD_L if col is None else col, a=a * k)
        for i, ln in enumerate(lb.split('\n')):
            cv.text(ln, x, y + 48 + i * 38, 27, 'sans_med', col=CREAM, a=a * k)


def tags_row(cv, t, a, items, y, size=30, gap=26):
    """一行并列的标签：items = [(文字, 出现时刻, 颜色)]，整行居中"""
    ws = [text_size(s, 'sans_med', size)[0] + 44 for s, _, _ in items]
    tot = sum(ws) + gap * (len(items) - 1)
    x = VW / 2 - tot / 2
    for (s, ts, col), w in zip(items, ws):
        k = eo((t - ts + 0.1) / 0.4)
        if k > 0: chip(cv, s, x + w / 2, y + 10 * (1 - k), size, a * k, col=GOLD if col is None else col)
        x += w + gap


def check_rows(cv, t, a, rows, y0=960, dy=96, size=32, x0=110):
    """逐条出现的要点：rows = [(文字, 出现时刻, 'ok' / 'no' / None)]"""
    for j, (s, ts, kind) in enumerate(rows):
        k = eo((t - ts + 0.1) / 0.45)
        if k <= 0: continue
        y = y0 + j * dy
        if kind == 'ok':
            cv.circle((x0 + 22, y), 24, GOLD_L, a * k, 3); tick(cv, x0 + 22, y, 12, a * k, th=4)
        elif kind == 'no':
            cv.circle((x0 + 22, y), 24, RED_X, a * k, 3); cross(cv, x0 + 22, y, 10, a * k, th=4)
        else:
            cv.glow_dot((x0 + 22, y), 8, GOLD_L, a * k)
        cv.text(s, x0 + 66, y, size, 'sans_med', col=CREAM, a=a * k, anchor='l')


def step_flow(cv, t, a, steps, y=1000, x0=120, x1=960):
    """工序流程：steps = [(名称, 出现时刻)]，方框之间画箭头"""
    n = len(steps); w = (x1 - x0) / n
    for j, (s, ts) in enumerate(steps):
        k = eo((t - ts + 0.1) / 0.45)
        if k <= 0: continue
        x = x0 + w * (j + 0.5)
        flow_box(cv, x, y + 12 * (1 - k), s, a * k, w=w - 44, h=96, size=34, sub='第 %d 步' % (j + 1))
        if j:
            arrow(cv, (x - w + (w - 44) / 2 + 4, y), (x - (w - 44) / 2 - 4, y), a * k, col=GOLD_L, th=3, head=10)


def thermo(cv, t, a, k_hot, k_melt, x0=150, x1=930, y=1030):
    """温度对照：叶片金属的熔点（灰）与发动机最热处（橙红，超过熔点）"""
    def X(v): return x0 + (x1 - x0) * v / 1500.0
    cv.rrect(x0, y - 22, x1, y + 22, 22, (0.09, 0.09, 0.11), a * 0.9)
    if k_hot > 0:
        gbar(cv, x0, y - 22, x0 + (X(1400) - x0) * eexp(k_hot), y + 22, HOT, a, horizontal=True, glow=0.2)
    if k_melt > 0:
        xm = X(1300)
        cv.line((xm, y - 62), (xm, y + 62), CREAM, a * k_melt, 3)
        cv.text('叶片金属的熔点', xm - 16, y - 92, 26, 'sans_med', col=CREAM, a=a * k_melt, anchor='r')
    if k_hot > 0:
        cv.text('发动机最热处 > 1300°C', x0, y + 84, 34, 'sans_bold', col=HOT, a=a * min(1, k_hot * 1.5), anchor='l')


def blade_icon(cv, t, a, cx=540, cy=1150, s=1.0, channels=0.0):
    """涡轮叶片示意（剖面）：叶身轮廓 + 内部冷却通道，冷空气沿通道流过"""
    if a <= 0.004: return
    top = [(cx - 230 * s, cy - 60 * s), (cx - 120 * s, cy - 118 * s), (cx + 40 * s, cy - 120 * s), (cx + 200 * s, cy - 70 * s), (cx + 250 * s, cy - 30 * s)]
    bot = [(cx + 250 * s, cy - 30 * s), (cx + 150 * s, cy - 18 * s), (cx, cy - 10 * s), (cx - 150 * s, cy - 6 * s), (cx - 230 * s, cy - 60 * s)]
    cv.fillpoly(top + bot[1:], C(120, 110, 96), a * 0.75)
    cv.poly(top + bot, GOLD_L, a * 0.9, 2)
    if channels > 0:
        for j in range(4):
            x = cx - 150 * s + j * 105 * s
            yy0, yy1 = cy - 96 * s + j * 4 * s, cy - 26 * s
            cv.line((x, yy0), (x, yy0 + (yy1 - yy0) * eexp(channels)), BLUE_L, a, 4)
        flow_dots(cv, t, [(cx - 150 * s, cy - 30 * s), (cx - 150 * s, cy - 94 * s), (cx - 45 * s, cy - 92 * s), (cx - 45 * s, cy - 30 * s),
                          (cx + 60 * s, cy - 30 * s), (cx + 60 * s, cy - 86 * s), (cx + 165 * s, cy - 80 * s)], a * channels, col=BLUE_L, n=7, speed=0.3, size=6)


_GR = {}
def grains(cv, t, a, cx, cy, w, h, single=False, hl=0.0, label=None, sub=None):
    """金属晶粒示意：多晶（很多晶粒，交界线高亮为红）与单晶（一整块）"""
    if a <= 0.004: return
    key = (w, h)
    if key not in _GR:
        rng = np.random.default_rng(7)
        pts = rng.uniform([0, 0], [w, h], (26, 2)).astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.stack([(xx - px) ** 2 + (yy - py) ** 2 for px, py in pts])
        lab = d.argmin(0)
        edge = np.zeros((h, w), np.float32)
        edge[:, 1:] = np.maximum(edge[:, 1:], (lab[:, 1:] != lab[:, :-1]))
        edge[1:, :] = np.maximum(edge[1:, :], (lab[1:, :] != lab[:-1, :]))
        edge = cv2.GaussianBlur(cv2.dilate(edge, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
        shade = (0.55 + 0.25 * rng.uniform(0, 1, len(pts)))[lab].astype(np.float32)
        _GR[key] = (shade, edge)
    shade, edge = _GR[key]
    x0, y0 = cx - w / 2, cy - h / 2
    base = np.asarray(STEEL, np.float32)
    if single:
        g = np.linspace(0.62, 0.82, w, dtype=np.float32)[None, :, None] * np.ones((h, 1, 1), np.float32)
        cv.over(base * g, np.ones((h, w), np.float32) * a * 0.9, x0, y0)
    else:
        cv.over(base * shade[..., None], np.ones((h, w), np.float32) * a * 0.9, x0, y0)
        cv.over(np.asarray(RED_X, np.float32) * (0.35 + 0.65 * hl) + 0.0, edge * a * (0.45 + 0.55 * hl), x0, y0)
    cv.rrect(x0, y0, x0 + w, y0 + h, 4, GOLD_L, a * 0.8, fill=False, th=2)
    if label: cv.text(label, cx, y0 + h + 40, 30, 'sans_bold', col=GOLD_L if single else CREAM, a=a)
    if sub: cv.text(sub, cx, y0 + h + 80, 23, 'sans_light', col=GREY, a=a)


def suppliers(cv, t, a, k4, kmerge, kdiv, y=1060):
    """1999 年 FTC：钛合金航空结构铸件，全世界有能力的供应商 4 家；两家合并 → 必须剥离 2 座铸造厂"""
    names = ['精密铸件', '怀曼-戈登', '其他', '其他']
    xs = [195, 425, 655, 885]
    for j, nm in enumerate(names):
        k = eo((k4 - j * 0.18) / 0.5) if k4 < 2 else 1.0
        if k <= 0: continue
        x = xs[j]
        on = j < 2
        col = GOLD if on and kmerge > 0 else GREY
        cv.rrect(x - 100, y - 70, x + 100, y + 70, 16, (0.07, 0.07, 0.09), a * k * 0.92)
        cv.rrect(x - 100, y - 70, x + 100, y + 70, 16, col, a * k * 0.85, fill=False, th=2)
        factory(cv, x, y - 14, 0.55, a * k, col=col)
        cv.text(nm, x, y + 44, 26, 'sans_bold', col=CREAM if on else GREY, a=a * k)
    if kmerge > 0:
        L = eexp(kmerge)
        cv.line((95, y - 92), (95 + (525 - 95) * L, y - 92), GOLD_L, a * kmerge, 3)
        cv.line((95, y - 92), (95, y - 76), GOLD_L, a * kmerge, 3); cv.line((525, y - 92), (525, y - 76), GOLD_L, a * kmerge * (L > 0.98), 3)
        cv.text('合并：4 家里占了 2 家', 310, y - 126, 30, 'sans_bold', col=GOLD_L, a=a * kmerge)
    if kdiv > 0:
        chip(cv, '条件：卖掉 2 座铸造厂', VW / 2, y + 150, 32, a * kdiv, col=RED_X)


def balance(cv, t, a, tilt, cx=540, cy=1080, left=('公司', '出色'), right=('价格', '？'), kl=1.0, kr=1.0):
    """天平：tilt>0 右边（价格）更重"""
    if a <= 0.004: return
    ang = 0.16 * tilt
    L = 330
    ca, sa = math.cos(ang), math.sin(ang)
    pl = (cx - L * ca, cy - 60 - L * sa); pr = (cx + L * ca, cy - 60 + L * sa)
    cv.line((cx, cy + 150), (cx, cy - 60), GOLD_D, a, 6)
    cv.fillpoly([(cx - 90, cy + 160), (cx + 90, cy + 160), (cx, cy + 128)], GOLD_D, a)
    cv.line(pl, pr, GOLD, a, 6)
    cv.glow_dot((cx, cy - 60), 12, GOLD_L, a)
    for (px, py), (t1, t2), kk, col in ((pl, left, kl, GOLD_L), (pr, right, kr, RED_X)):
        if kk <= 0: continue
        cv.line((px, py), (px - 70, py + 90), GOLD_D, a * kk, 2); cv.line((px, py), (px + 70, py + 90), GOLD_D, a * kk, 2)
        cv.line((px - 100, py + 92), (px + 100, py + 92), GOLD, a * kk, 5)
        cv.text(t1, px, py + 140, 30, 'sans_med', col=CREAM, a=a * kk)
        cv.text(t2, px, py + 192, 40, 'serif_black', col=col, a=a * kk)


def wave_avg(cv, t, a, k, kavg, x0=110, x1=970, y=1080, amp=120):
    """周期示意：利润起伏（好年景、坏年景）+ 平均线（正常年份）"""
    if a <= 0.004 or k <= 0: return
    n = 120
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    ys = [y - amp * math.sin(i / (n - 1) * 2 * math.pi * 2.0 + 0.4) * (0.85 + 0.15 * math.sin(i * 0.21)) for i in range(n)]
    m = max(2, int(n * eexp(k)))
    cv.poly(list(zip(xs[:m], ys[:m])), GOLD_L, a, 3)
    if kavg > 0:
        xe = x0 + (x1 - x0) * eexp(kavg)
        for xa in np.arange(x0, xe, 26):
            cv.line((xa, y), (min(xa + 14, xe), y), CREAM, a * 0.9, 3)
        cv.text('正常年份 = 好坏年景的平均', x1, y + amp + 50, 30, 'sans_bold', col=CREAM, a=a * kavg, anchor='r')
    cv.text('好年景', xs[n // 8], y - amp - 34, 26, 'sans_med', col=GOLD_L, a=a * k)
    cv.text('坏年景', xs[int(n * 0.38)], y + amp + 40, 26, 'sans_med', col=RED_X, a=a * min(1, k * 1.6))


def deliveries(cv, t, a, ks, base=1330, x0=200, x1=880, hmax=380):
    """波音年交付量：2018 806 → 2019 380 → 2020 157（波音公告）"""
    rows = [('2018', 806), ('2019', 380), ('2020', 157)]
    n = len(rows); w = (x1 - x0) / n
    for j, (yr, v) in enumerate(rows):
        k = ks[j]
        if k <= 0: continue
        cx = x0 + w * (j + 0.5)
        h = hmax * v / 806 * eexp(k)
        gbar(cv, cx - 70, base - h, cx + 70, base, GOLD if j == 0 else RED_X, a, glow=0.12)
        cv.text(f'{v} 架', cx, base - h - 34, 40, 'sans_bold', col=GOLD_L if j == 0 else CREAM, a=a * min(1, k * 2))
        cv.text(yr, cx, base + 36, 28, 'sans_med', col=CREAM, a=a * min(1, k * 2))
    cv.line((x0 - 20, base), (x1 + 20, base), DIM, a * 0.8, 2)


def profit_chart(cv, t, a, years, k_line, k_ref=0.0, hl=None, x0=150, x1=780, y0=985, y1=1330, vmax=28.0, end_lab=None, below=0.0):
    """PCC 税前利润折线（亿美元）。years：要画的年份范围；k_ref：2015 财年 25.4 亿的虚线；below：2016–2024 年低于虚线的阴影"""
    pts = [(yr, v) for yr, v in PROFIT if years[0] <= yr <= years[1]]
    yr0, yr1 = 2015, 2025
    X = lambda yr: x0 + (x1 - x0) * (yr - yr0) / (yr1 - yr0)
    Y = lambda v: y1 - (y1 - y0) * v / vmax
    cv.line((x0 - 10, y1), (x1 + 10, y1), DIM, a * 0.8, 2)
    for yr in (2015, 2020, 2025):
        cv.text(str(yr) + ('财年' if yr == 2015 else ''), X(yr), y1 + 34, 24, 'sans_med', col=GREY, a=a)
    if k_ref > 0:
        yr_ = Y(25.39); xe = x0 + (x1 - x0) * eexp(k_ref)
        for xa in np.arange(x0, xe, 24):
            cv.line((xa, yr_), (min(xa + 13, xe), yr_), CREAM, a * 0.85, 2)
        cv.text('收购前：$25.4 亿', x0 - 6, yr_ - 30, 26, 'sans_bold', col=CREAM, a=a * k_ref, anchor='l')
    if below > 0:
        for yr, v in PROFIT:
            if 2016 <= yr <= 2024:
                cv.rect(X(yr) - 18, Y(v), X(yr) + 18, Y(25.39), RED_X, a * below * 0.22)
    xs = [X(yr) for yr, _ in pts]; ys = [Y(v) for _, v in pts]
    m = len(pts)
    if m >= 2 and k_line > 0:
        u = k_line * (m - 1)
        i = int(min(u, m - 2)); f = u - i
        line = list(zip(xs[:i + 1], ys[:i + 1])) + [(lerp(xs[i], xs[i + 1], f), lerp(ys[i], ys[i + 1], f))]
        cv.poly(line, GOLD_L, a, 4)
        for j in range(min(i + 1, m)):
            cv.glow_dot((xs[j], ys[j]), 6, GOLD_L, a * 0.9)
        if k_line >= 1 and end_lab:
            cv.glow_dot((xs[-1], ys[-1]), 12, GOLD_L, a)
            cv.text(end_lab, xs[-1] + 26, ys[-1], 30, 'sans_bold', col=GOLD_L, a=a, anchor='l')
    if hl:
        for yr, lab, k, col in hl:
            if k <= 0: continue
            v = dict(PROFIT)[yr]
            cv.glow_dot((X(yr), Y(v)), 11, col, a * k)
            if v < 10: cv.text(lab, X(yr), Y(v) + 46, 26, 'sans_bold', col=col, a=a * k)          # 谷底：标签在点的正下方（两侧线都在上方）
            else: cv.text(lab, X(yr) + 16, Y(v) + 40, 26, 'sans_bold', col=col, a=a * k, anchor='l')   # 上升段：右下方是空白（线从左下来、往右上去）


def price_split(cv, t, a, k1, k2, k3, y=1080, x0=110, x1=970, h=86):
    """买价 327 亿拆开：厂房设备 28 亿、商誉 160 亿、其余"""
    tot = 327.0
    parts = [('厂房设备 ≈ $28 亿', 28, STEEL, k2), ('商誉 ≈ $160 亿', 160, GOLD, k3), ('其余', 139, C(70, 72, 84), k1)]
    cv.text('买价 ≈ $327 亿', x0, y - h / 2 - 36, 32, 'sans_bold', col=CREAM, a=a * k1, anchor='l')
    x = x0
    for j, (nm, v, col, k) in enumerate(parts):
        L = (x1 - x0) * v / tot
        kk = k if j < 2 else k1
        if kk > 0:
            gbar(cv, x, y - h / 2, x + max(L * eexp(kk), 2), y + h / 2, col, a, horizontal=True, glow=0.1)
        x += L
    if k2 > 0:
        xa = x0 + (x1 - x0) * 28 / tot / 2
        cv.line((xa, y + h / 2 + 6), (xa, y + h / 2 + 52), STEEL, a * k2, 2)
        cv.text('厂房设备 ≈ $28 亿', x0, y + h / 2 + 82, 28, 'sans_bold', col=CREAM, a=a * k2, anchor='l')
        cv.text('不到买价的十分之一', x0, y + h / 2 + 122, 24, 'sans_light', col=GREY, a=a * k2, anchor='l')
    if k3 > 0:
        xb = x0 + (x1 - x0) * (28 + 80) / tot
        cv.text('商誉 ≈ $160 亿', xb, y, 34, 'sans_bold', col=INK, a=a * k3)
        cv.text('接近买价的一半', x1, y + h / 2 + 82, 28, 'sans_bold', col=GOLD_L, a=a * k3, anchor='r')


# ======================================================================== 开场
def shot_hook(cv, t):
    # h1：太阳谷，每股 235 美元，全部现金，不做尽调
    t0, t1 = win2('h1')
    a = A(t, t0 + 0.3, t1, 0.5, 0.4)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_sunvalley', dict(focus=(0.5, 0.45))), 'c_sunvalley_inn'], a, bounds=[WT('h1', '巴菲特当面')])
        k = appear(t, 'h1', '二零一五年七月', lead=0.3)
        if k > 0: chip(cv, '2015 年 7 月 · 爱达荷州太阳谷', VW / 2, 915, 30, a * k, col=GOLD)
        money(cv, t, WT('h1', '每股两百三十五'), '$235 / 股', VW / 2, 1060, 96, a)
        tags_row(cv, t, a, [('全部现金', WT('h1', '全部付现金'), GOLD), ('不做尽职调查', WT('h1', '而且不做'), GOLD_L)], 1260, size=32)
        source(cv, '资料：精密铸件并购委托书（2015）', a, y=1462)
    # h2：奥马哈，请他加价；最终报价；倍数最高
    t0, t1 = win2('h2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_omaha', ('c_kiewit', dict(focus=(0.5, 0.4)))], a, bounds=[WT('h2', '巴菲特说')])
        k = appear(t, 'h2', '两周多后')
        if k > 0: chip(cv, '两周多后 · 奥马哈', VW / 2, 915, 30, a * k, col=GOLD)
        k1 = appear(t, 'h2', '请他再加点价')
        if k1 > 0: cv.text('“能不能再加点价？”', VW / 2, 1010, 40, 'sans_med', col=CREAM, a=a * k1)
        big_q(cv, t, '这就是最终报价', 1120, WT('h2', '这就是最终报价'), 64, a)
        k2 = appear(t, 'h2', '按利润算')
        if k2 > 0:
            cv.text('按利润算的倍数', VW / 2, 1250, 32, 'sans_med', col=CREAM, a=a * k2)
            cv.text('比伯克希尔以往任何一笔收购都高得多', VW / 2, 1310, 36, 'sans_bold', col=GOLD_L, a=a * appear(t, 'h2', '已经比'))
        source(cv, '资料：精密铸件并购委托书（2015）', a, y=1462)
    # h3：精密铸件，零件用在大多数大型飞机上；2016 年 1 月约 327 亿美元
    t0, t1 = win2('h3')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_pour', ('c_trent_a350', dict(focus=(0.5, 0.5))), ('c_787_tails', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('h3', '它造的零件'), WT('h3', '二零一六年')])
        k = appear(t, 'h3', '精密铸件', lead=0.2)
        if k > 0:
            cv.text('精密铸件', VW / 2, 950, 64, 'serif_black', gold=True, a=a * k, glow=0.2)
            cv.text('PRECISION CASTPARTS', VW / 2, 1020, 26, 'corm', col=GOLD, a=a * k, track=0.3)
        k2 = appear(t, 'h3', '用在大多数')
        if k2 > 0: cv.text('零件用在大多数大型飞机上', VW / 2, 1090, 34, 'sans_med', col=CREAM, a=a * k2)
        t327 = WT('h3', '三百二十七亿')
        money(cv, t, t327, '≈ $327 亿', VW / 2, 1220, 96, a, sub='2016 年 1 月 · 伯克希尔整体收购')
        source(cv, '资料：伯克希尔 2016 年年报', a, y=1462)
    # h4：2020 年减值约 100 亿；“我付的钱太多了”
    t0, t1 = win2('h4')
    a = A(t, t0, t1)
    if a > 0:
        with WIN(cv):
            doc_page(cv, t, t0, t1, 'BERKSHIRE HATHAWAY INC. · 2020 年致股东信',
                     ['That year, Berkshire purchased', 'Precision Castparts (“PCC”),', 'and I paid too much for the company.'],
                     cy=WCY, w=900, size=34, hl='I paid too much', hl_t=WT('h4', '我为这家公司'), a=a)
        Tq = WT('h4', '这是我') - 0.3
        ko, _ = swap(t, Tq)
        k = appear(t, 'h4', '二零二零年', lead=0.2)
        if k > 0 and ko > 0:
            cv.text('2020 年 · 减值', VW / 2, 950, 34, 'sans_med', col=CREAM, a=a * k * ko)
            money(cv, t, WT('h4', '一百亿'), '≈ −$100 亿', VW / 2, 1070, 96, a * ko, col=RED_X)
        qcard(cv, 'qpaid', t, Tq, t1, cy=1130, en=28, cn=36, a=a, typing=1.2)
        source(cv, '资料：伯克希尔 2020 年年报；2020 年致股东信', a, y=1462)
    # h5：同一封信：一家好公司，同行里最好的
    t0, t1 = win2('h5')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'h5', '可在同一封信里')
        if k > 0: cv.text('同一封信里', VW / 2, QL_Y, 34, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qfine', t, WT('h5', '我们买到的') - 0.3, t1, cy=1130, en=30, cn=40, a=a, typing=1.0)
        source(cv, '资料：伯克希尔 2020 年致股东信', a, y=1462)
    # h6：公司是好的，钱却付多了；他错在哪？买贵了是不是就等于买错了？
    t0, t1 = S('h6') - 0.45, CH['title'][0] + 0.02     # 片名画窗在另一处出现：h6 画窗在片名重拍前退完，两窗不叠
    a = A(t, t0, t1, 0.4, 0.25)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_blades', 'c_pour'], a, bounds=[WT('h6', '一向最看重')])
        k1 = appear(t, 'h6', '公司是好的')
        if k1 > 0:
            cv.text('公司：好的', 330, 960, 46, 'serif_black', col=GOLD_L, a=a * k1)
            cv.text('价钱：付多了', 750, 960, 46, 'serif_black', col=RED_X, a=a * appear(t, 'h6', '钱却付多了'))
        big_q(cv, t, '他到底错在哪？', 1110, WT('h6', '到底错在哪'), 72, a)
        k3 = appear(t, 'h6', '多付了钱')
        if k3 > 0: chip(cv, '买贵了 = 买错了？', VW / 2, 1260, 40, a * k3, col=CREAM)


def shot_title(cv, t):
    t0, t1 = CH['title'][0], CH['ch1'][0] + 0.6
    a = env(t, t0, t1, 0.02, 0.6)
    if a <= 0: return
    p = t - t0
    with FULLB(cv):
        flash = math.exp(-p * 5.0)
        k0 = eo(p / 0.5)
        M.frame(cv, 'c_pour', t, t0 - 0.2, t1, cy=690, w=900, h=500, z0=1.12, z1=1.0, a=a * k0 * 0.85, fi=0.01, fo=0.6, credit=False, border=True)
        cv.glow_dot((VW / 2, 690), 300, HOT, a * flash * 0.7)
        k = eo((p - 0.15) / 0.6)
        cv.text('买贵了', VW / 2, 1080, 120, 'serif_black', gold=True, a=a * k, scale=1.08 - 0.08 * k, glow=0.3)
        cv.text('巴菲特与精密铸件', VW / 2, 1210, 56, 'serif_semi', col=CREAM, a=a * eo((p - 0.5) / 0.6))
        cv.text('I PAID TOO MUCH', VW / 2, 1300, 28, 'corm', col=GOLD, a=a * eo((p - 0.9) / 0.6), track=0.3)


# ======================================================================== 第一章：太阳谷的报价
def shot_ch1(cv, t):
    # c1a：托德·库姆斯；2012 年 8 月起在股市买入
    t0, t1 = win2('c1a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_bh2025', 'c_brk2015', ('c_kiewit', dict(focus=(0.5, 0.4)))], a,
             bounds=[WT('c1a', '巴菲特说'), WT('c1a', '伯克希尔从')])
        k = appear(t, 'c1a', '托德')
        kout = appear(t, 'c1a', '伯克希尔从')
        if k > 0:
            node(cv, 290, 1000, '托德·库姆斯', a * k * (1 - 0.6 * kout), sub='伯克希尔投资经理', w=330, size=34)
            k2 = appear(t, 'c1a', '介绍给自己')
            if k2 > 0:
                node(cv, 790, 1000, '巴菲特', a * k2 * (1 - 0.6 * kout), w=250, size=34)
                arrow(cv, (470, 1000), (650, 1000), a * k2 * (1 - 0.6 * kout), col=GOLD_L, k=eo((t - WT('c1a', '介绍给自己')) / 0.6))
                cv.text('介绍精密铸件', 560, 950, 24, 'sans_med', col=GOLD_L, a=a * k2 * (1 - 0.6 * kout))
        if kout > 0:
            chip(cv, '2012 年 8 月起', VW / 2, 1180, 36, a * kout, col=GOLD)
            cv.text('伯克希尔在股市上陆续买入精密铸件的股票', VW / 2, 1270, 34, 'sans_med', col=CREAM, a=a * kout)
        source(cv, '资料：伯克希尔 2015 年致股东信；精密铸件并购委托书（2015）', a, y=1462)
    # c1b：7 月 1 日奥马哈会面；7 月 2 日库姆斯来电；“公司并没有考虑出售”
    t0, t1 = win2('c1b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_west_omaha', ('c_wg_factory', dict(cap='怀曼-戈登工厂（1981 年摄；1999 年并入精密铸件）'))], a,
             bounds=[WT('c1b', '第二天')])
        tline(cv, t, a, [('07-01', '多尼根到奥马哈\n拜访股东伯克希尔', WT('c1b', '二零一五年七月一日'), GOLD_L),
                         ('07-02', '库姆斯来电\n有意买下整家公司', WT('c1b', '第二天'), GOLD_L)], y=990, x0=140, x1=940)
        k = appear(t, 'c1b', '多尼根回答')
        if k > 0: cv.text('多尼根：“公司并没有考虑出售。”', VW / 2, 1300, 38, 'sans_bold', col=CREAM, a=a * k)
        source(cv, '资料：精密铸件并购委托书（2015）', a, y=1462)
    # c1c：一周后，太阳谷：235 美元；不做尽调、不等融资；多尼根留下来
    t0, t1 = win2('c1c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_sunvalley_nara', 'c_ketchum'], a, bounds=[WT('c1c', '他给的承诺')])
        k = appear(t, 'c1c', '一周后')
        if k > 0: chip(cv, '07-09 · 太阳谷', VW / 2, 915, 30, a * k, col=GOLD)
        money(cv, t, WT('c1c', '开出每股'), '$235 / 股', VW / 2, 1020, 80, a)
        check_rows(cv, t, a, [('不做尽职调查', WT('c1c', '不做尽职调查'), 'ok'), ('不用等融资到位', WT('c1c', '也不用等'), 'ok'),
                              ('只有一个要求：多尼根留下来', WT('c1c', '他只提了'), None)], y0=1150, dy=84, size=32, x0=230)
        source(cv, '资料：精密铸件并购委托书（2015）', a, y=1462)
    # c1d：请他加价，没松口；8 月 10 日公布，溢价约 21%
    t0, t1 = win2('c1d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_omaha2', ('c_genx', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c1d', '八月十日')])
        tline(cv, t, a, [('07-25', '再到奥马哈请求加价\n巴菲特没有松口', WT('c1d', '又到奥马哈'), RED_X),
                         ('08-10', '交易公布\n每股 $235', WT('c1d', '八月十日'), GOLD_L)], y=990, x0=140, x1=940)
        k = appear(t, 'c1d', '高约百分之二十一')
        kp = appear(t, 'c1d', '比公布前')
        if kp > 0: cv.text('比公布前一个交易日收盘价高', VW / 2, 1240, 30, 'sans_med', col=CREAM, a=a * kp)
        if k > 0:
            cv.text('约 +21%', VW / 2, 1320, 66, 'sans_bold', col=GOLD_L, a=a * k, glow=0.15)
        source(cv, '资料：精密铸件并购委托书（2015）；收购公告（2015-08-10）', a, y=1462)
    # c1e：引语卡（收购公告）
    t0, t1 = win2('c1e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        qcard(cv, 'qadmire', t, t0 + 0.2, t1, cy=1120, en=28, cn=34, a=a, typing=1.6)
    # c1f：2016-01-29 收购完成，总对价约 327 亿美元
    t0, t1 = win2('c1f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_renton', dict(focus=(0.5, 0.5)))], a)
        k = appear(t, 'c1f', '二零一六年一月')
        if k > 0:
            chip(cv, '2016-01-29 · 收购完成', VW / 2, 930, 32, a * k, col=GOLD)
            cv.text('总对价（含伯克希尔此前已持有的股份）', VW / 2, 1000, 28, 'sans_light', col=CREAM, a=a * k)
        money(cv, t, WT('c1f', '三百二十七亿'), '$327 亿', VW / 2, 1150, 130, a)
        source(cv, '资料：伯克希尔 2016 年年报', a, y=1462)


# ======================================================================== 第二章：它造什么
def shot_ch2(cv, t):
    # c2a：达·芬奇
    t0, t1 = win2('c2a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_ti_bar', ('c_ti_products', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2a', '他能把')])
        k = appear(t, 'c2a', '收购完成一个月后')
        if k > 0: cv.text('2015 年致股东信 · 写多尼根', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qdavinci', t, WT('c2a', '他能把') - 0.3, t1, cy=1130, en=28, cn=36, a=a, typing=1.4)
    # c2b：熔模铸造四步；六千多年
    t0, t1 = win2('c2b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_lw_wax', 'v_sculpt_wax', 'v_sculpt_shell', 'v_sculpt_burn', 'v_sculpt_pour', 'v_pan_craft', ('c_mishmar', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c2b', '先用蜡'), WT('c2b', '外面裹上'), WT('c2b', '再把蜡熔掉'), WT('c2b', '往空壳里'), WT('c2b', '这门手艺'), WT('c2b', '六千多年')])
        k = appear(t, 'c2b', '熔模铸造')
        if k > 0:
            cv.text('熔模铸造 · 失蜡法', VW / 2, 905, 40, 'serif_black', gold=True, a=a * k)
        step_flow(cv, t, a, [('蜡模', WT('c2b', '先用蜡')), ('裹陶瓷壳', WT('c2b', '外面裹上')), ('熔掉蜡', WT('c2b', '再把蜡熔掉')),
                             ('浇金属', WT('c2b', '往空壳里'))], y=1050, x0=90, x1=990)
        k2 = appear(t, 'c2b', '六千多年')
        k1 = appear(t, 'c2b', '这门手艺')
        if k2 > 0: cv.text('6000+ 年', VW / 2, 1260, 84, 'sans_bold', gold=True, a=a * k2, glow=0.15)
        if k1 > 0: cv.text('一门有六千多年历史的手艺', VW / 2, 1345, 30, 'sans_light', col=CREAM, a=a * k1)
        source(cv, '资料：精密铸件 2015 财年年报；史密森学会（2016）', a, y=1462)
    # c2c：涡轮叶片；> 1300°C 高于熔点；冷却通道
    t0, t1 = win2('c2c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_blade_wax', ('c_cutaway', dict(focus=(0.6, 0.5))), 'c_blades_core', 'c_hpt_blades'], a,
             bounds=[WT('c2c', '铸造喷气'), WT('c2c', '发动机最热'), WT('c2c', '叶片扛得住')])
        k0 = appear(t, 'c2c', '涡轮叶片')
        ko, kc = swap(t, WT('c2c', '叶片扛得住'))
        if k0 > 0: cv.text('喷气发动机的涡轮叶片', VW / 2, 905, 36, 'serif_black', col=CREAM, a=a * k0)
        kt = appear(t, 'c2c', '温度可能')
        if kt > 0 and ko > 0:
            thermo(cv, t, a * ko, eo((t - WT('c2c', '温度可能')) / 1.0), appear(t, 'c2c', '比叶片金属'), y=1080)
        if kc > 0:
            blade_icon(cv, t, a * kc, cx=540, cy=1230, s=1.05, channels=eo((t - WT('c2c', '冷却通道') + 0.3) / 1.0))
            cv.text('靠铸在叶片里面的细小冷却通道', VW / 2, 1330, 30, 'sans_bold', col=BLUE_L, a=a * kc)
        source(cv, '资料：精密铸件 2015 财年年报', a, y=1462)
    # c2d：单晶叶片
    t0, t1 = win2('c2d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_single_crystal', ('c_siemens_blade', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2d', '所以')])
        k1 = appear(t, 'c2d', '最先进')
        k2 = appear(t, 'c2d', '整片叶片')
        hl = appear(t, 'c2d', '没有晶粒')
        if k1 > 0: grains(cv, t, a * k1, 300, 1080, 330, 240, single=False, hl=hl, label='普通铸件：许多晶粒', sub='晶粒交界处最薄弱')
        if k2 > 0: grains(cv, t, a * k2, 780, 1080, 330, 240, single=True, label='单晶：一整块晶体', sub='没有晶粒交界')
        k3 = appear(t, 'c2d', '它更结实')
        if k3 > 0: cv.text('更结实 · 寿命更长', VW / 2, 1360, 40, 'serif_black', gold=True, a=a * k3)
        source(cv, '资料：精密铸件 2015 财年年报', a, y=1462)
    # c2e：锻造、熔炼合金、紧固件
    t0, t1 = win2('c2e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_wg_press', dict(cap='怀曼-戈登的五万吨锻压机（1985 年摄；1999 年并入精密铸件）', focus=(0.5, 0.5))), ('c_ti_products', dict(focus=(0.5, 0.5))),
                             ('c_787_s41', dict(cap='飞机机身段（波音 787 总装）'))], a,
             bounds=[WT('c2e', '自己熔炼'), WT('c2e', '也造把')])
        item_list(cv, t, a, [('锻件', '最高五万吨的锻压机'), ('合金', '自己熔炼钛合金、镍合金'), ('紧固件', '把机翼和机身连在一起')],
                  [appear(t, 'c2e', '五万吨'), appear(t, 'c2e', '自己熔炼'), appear(t, 'c2e', '也造把')],
                  cur=2 if t > WT('c2e', '也造把') else 1 if t > WT('c2e', '自己熔炼') else 0, y0=960, dy=140)
        source(cv, '资料：精密铸件 2015 财年年报', a, y=1462)
    # c2f：客户；长期协议；2015 财年销售额约 100 亿、净利约 15 亿
    t0, t1 = win2('c2f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_787_10', dict(cap='波音 787 总装线')), ('c_a321_fal', dict(cap='空客 A321 总装线')), 'c_genx_core', 'c_trent_xwb2',
                             'c_pw1000g'], a,
             bounds=[WT('c2f', '空客'), WT('c2f', 'G E'), WT('c2f', '罗罗'), WT('c2f', '普惠')])
        kend = appear(t, 'c2f', '收购前')
        tags_row(cv, t, a * (1 - 0.65 * kend), [('波音', WT('c2f', '波音'), GOLD), ('空客', WT('c2f', '空客'), GOLD)], 930, size=32)
        tags_row(cv, t, a * (1 - 0.65 * kend), [('GE', WT('c2f', 'G E'), GOLD_L), ('罗罗', WT('c2f', '罗罗'), GOLD_L), ('普惠', WT('c2f', '普惠'), GOLD_L)], 1010, size=32)
        k = appear(t, 'c2f', '大部分生意')
        if k > 0: cv.text('大部分生意来自长期协议', VW / 2, 1090, 30, 'sans_med', col=CREAM, a=a * k * (1 - 0.65 * kend))
        if kend > 0:
            cv.text('收购前的 2015 财年', VW / 2, 1170, 30, 'sans_med', col=CREAM, a=a * kend)
            money(cv, t, WT('c2f', '卖了约'), '销售额 ≈ $100 亿', 300, 1260, 50, a)
            money(cv, t, WT('c2f', '净赚约'), '净利润 ≈ $15 亿', 780, 1260, 50, a)
        source(cv, '资料：精密铸件 2015 财年年报', a, y=1462)


# ======================================================================== 第三章：护城河，两关
def shot_ch3(cv, t):
    # c3a：两道关
    t0, t1 = win2('c3a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_gt_blades', dict(focus=(0.5, 0.5)))], a)
        big_q(cv, t, '护城河有多宽？', 930, WT('c3a', '护城河'), 50, a)
        two_gates(cv, t, a, [appear(t, 'c3a', '优势是不是'), appear(t, 'c3a', '对手能不能')], y=1170)
    # c3b：第一关：多数主要市场第一或第二；《航空周刊》：两家主导，都在提价
    t0, t1 = win2('c3b', post=-0.6)         # 末句“两家都在提价”在句尾才出：镜头在下一句前的停顿里多留 0.5 s，读得完
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_blades', ('c_rot_blades', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c3b', '航空周刊')])
        chip(cv, '第一关 · 优势是真的吗', VW / 2, 905, 30, a, col=GOLD)
        k = appear(t, 'c3b', '在多数主要市场')
        kw = appear(t, 'c3b', '航空周刊')
        if k > 0:
            cv.text('多数主要市场：排第一或第二', VW / 2, 1000, 40, 'sans_bold', col=GOLD_L, a=a * k * (1 - 0.6 * kw))
        if kw > 0:
            news_card(cv, VW / 2, 1170, 900, '《航空周刊》· 2020', ['航空铸件：两家公司主导', '豪梅特 · 精密铸件'], a * kw)
            k2 = appear(t, 'c3b', '都在提价')
            if k2 > 0: cv.text('两家都在提价', VW / 2, 1320, 40, 'serif_black', gold=True, a=a * k2)
        source(cv, '资料：精密铸件 2015 财年年报；《航空周刊》（2020）', a, y=1462)
    # c3c：第二关：1999 年 FTC；全世界 4 家；剥离 2 座铸造厂
    t0, t1 = win2('c3c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_wg_1909', dict(cap='怀曼-戈登工厂（1909 年）')), 'c_ftc'], a, bounds=[WT('c3c', '美国联邦')])
        chip(cv, '第二关 · 对手学得来吗', VW / 2, 905, 30, a, col=GOLD)
        k = appear(t, 'c3c', '一九九九年')
        if k > 0: cv.text('1999 年 · 精密铸件收购怀曼-戈登', VW / 2, 962, 30, 'sans_med', col=CREAM, a=a * k)
        k4 = eo((t - WT('c3c', '全世界只有') + 0.1) / 0.5) * 2 if t > WT('c3c', '全世界只有') - 0.1 else 0
        if k4 > 0: cv.text('钛合金航空结构铸件 · 全世界有能力的供应商', VW / 2, 1012, 28, 'sans_med', col=GREY, a=a * min(1, k4))
        suppliers(cv, t, a, k4, appear(t, 'c3c', '精密铸件和'), appear(t, 'c3c', '必须卖掉'), y=1205)
        source(cv, '资料：美国联邦贸易委员会同意令（1999）', a, y=1462)
    # c3d：新来者要过的坎
    t0, t1 = win2('c3d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_testcell', dict(cap='发动机试车台（达美航空）')), 'v_f110',
                             ('c_testcell3', dict(cap='发动机试车台（达美航空）'))], a,
             bounds=[WT('c3d', '而且零件'), WT('c3d', '客户也不愿')])
        cv.text('新来者要过的坎', VW / 2, 905, 36, 'serif_black', col=CREAM, a=a)
        item_list(cv, t, a, [('建厂', '买专用设备'), ('攒工艺经验', '一点点摸索出来'), ('拿认证', '零件关乎飞行安全：客户 + 第三方认证')],
                  [appear(t, 'c3d', '建厂'), appear(t, 'c3d', '攒工艺'), appear(t, 'c3d', '必须先拿到')],
                  cur=2 if t > WT('c3d', '而且零件') else 1 if t > WT('c3d', '攒工艺') else 0, y0=990, dy=124)
        k = appear(t, 'c3d', '客户也不愿')
        if k > 0: cv.text('没有质量记录，拿不到订单', VW / 2, 1370, 34, 'sans_bold', col=GOLD_L, a=a * k)
        source(cv, '资料：美国联邦贸易委员会同意令（1999）', a, y=1462)
    # c3e：一旦通过认证很难换掉；2025-02 宾州工厂失火；700 多种零件独家供应
    t0, t1 = win2('c3e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_787_tails', dict(cap='波音 787 总装线')), ('c_jenkintown', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c3e', '二零二五年')])
        k = appear(t, 'c3e', '反过来')
        k2 = appear(t, 'c3e', '二零二五年')
        if k > 0: cv.text('一旦通过认证，客户也很难换掉它', VW / 2, 950, 36, 'sans_bold', col=CREAM, a=a * k * (1 - 0.7 * k2))
        if k2 > 0: chip(cv, '2025 年 2 月 · 宾夕法尼亚一座工厂失火', VW / 2, 1040, 30, a * k2, col=RED_X)
        money(cv, t, WT('c3e', '七百多种'), '700+ 种零件', VW / 2, 1170, 84, a)
        k3 = appear(t, 'c3e', '每一种')
        if k3 > 0: cv.text('每一种：只有精密铸件一家供应', VW / 2, 1310, 38, 'serif_black', gold=True, a=a * k3)
        source(cv, '资料：伯克希尔 2025 年致股东信', a, y=1462)
    # c3f：转产到其他工厂，没有一家客户停线
    t0, t1 = win2('c3f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_wg_factory', dict(cap='怀曼-戈登工厂（1981 年摄；1999 年并入精密铸件）')), ('c_bsc_line', dict(cap='波音南卡罗来纳工厂总装线'))], a,
             bounds=[WT('c3f', '没有一家')])
        k = appear(t, 'c3f', '多尼根的团队')
        if k > 0:
            node(cv, 250, 1000, '失火的工厂', a * k, col=RED_X, w=280, size=30)
            for j, (lb, yy) in enumerate((('美国其他工厂', 930), ('海外工厂', 1070))):
                kk = eo((t - WT('c3f', '多尼根的团队') - 0.3 * j) / 0.6)
                node(cv, 800, yy, lb, a * kk, w=280, size=30)
                arrow(cv, (395, 1000), (655, yy), a * kk, col=GOLD_L, k=kk)
        k2 = appear(t, 'c3f', '没有一家')
        if k2 > 0:
            cv.text('0', 300, 1270, 120, 'sans_bold', gold=True, a=a * k2, glow=0.2)
            cv.text('家客户因此停线', 640, 1270, 46, 'serif_black', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 2025 年致股东信', a, y=1462)
    # c3g：会计处理：客户关系，使用寿命不确定
    t0, t1 = win2('c3g')
    a = A(t, t0, t1)
    if a > 0:
        with WIN(cv):
            doc_page(cv, t, t0, t1, 'BERKSHIRE HATHAWAY INC. · 2016 年年报',
                     ['Intangible assets with', 'indefinite lives ...', 'customer relationships'], cy=WCY, w=860, size=34,
                     hl='indefinite lives', hl_t=WT('c3g', '使用寿命'), a=a)
        k = appear(t, 'c3g', '客户关系')
        if k > 0:
            cv.text('精密铸件的部分客户关系', VW / 2, 960, 34, 'sans_med', col=CREAM, a=a * k)
            cv.text('“使用寿命不确定”', VW / 2, 1070, 64, 'serif_black', gold=True, a=a * appear(t, 'c3g', '使用寿命'))
        k2 = appear(t, 'c3g', '也就是')
        if k2 > 0: cv.text('看不到这些关系会在哪天结束', VW / 2, 1200, 36, 'sans_bold', col=GOLD_L, a=a * k2)
        source(cv, '资料：伯克希尔 2016 年年报', a, y=1462)
    # c3h：客户不甘心；GE 航空约 117.5 亿美元买下铸件厂
    t0, t1 = win2('c3h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_ge90', ('c_leap', dict(focus=(0.5, 0.5))), ('c_genx2', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c3h', '二零二六年'), WT('c3h', '不过')])
        k = appear(t, 'c3h', '发动机厂')
        kb = appear(t, 'c3h', '不过')
        if k > 0: cv.text('发动机厂：想多找几家供应商', VW / 2, 940, 34, 'sans_med', col=CREAM, a=a * k * (1 - 0.6 * kb))
        k2 = appear(t, 'c3h', '二零二六年')
        if k2 > 0:
            news_card(cv, VW / 2, 1090, 900, '2026 年 · GE 航空', ['约 $117.5 亿买下另一家铸件厂（CPP）'], a * k2 * (1 - 0.5 * kb))
        big_q(cv, t, '合格的铸件，有多难得', 1290, WT('c3h', '合格的铸件'), 54, a)
        source(cv, '资料：Leeham News（2026）', a, y=1462)
    # c3i：两关都过了；护城河是宽的；那巴菲特错在哪？
    t0, t1 = win2('c3i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rot_blades', dict(z=(1.15, 1.02)))], a)
        d = appear(t, 'c3i', '两关都过了')
        two_gates(cv, t, a, [1.0, 1.0], y=1030, done=(d, eo((t - WT('c3i', '两关都过了') - 0.3) / 0.45)))
        k = appear(t, 'c3i', '护城河是宽的')
        if k > 0: cv.text('护城河：宽', VW / 2, 1230, 50, 'serif_black', gold=True, a=a * k)
        big_q(cv, t, '那巴菲特错在哪？', 1340, WT('c3i', '那巴菲特') - 0.25, 46, a, col=CREAM)


# ======================================================================== 第四章：贵在哪
def shot_ch4(cv, t):
    # c4a：错在价格；1989 年信
    t0, t1 = win2('c4a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        big_q(cv, t, '错在价格', 930, WT('c4a', '错在价格'), 60, a)
        qcard(cv, 'qfair', t, WT('c4a', '巴菲特') - 0.2, t1, cy=1170, en=28, cn=36, a=a, typing=1.6)
    # c4b：327 亿 ≈ 2015 财年净利润的 21 倍（本片推算）；巴菲特说的“高于以往任何一笔收购”是 EBITDA 倍数（委托书原话）
    t0, t1 = win2('c4b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_genx2', dict(focus=(0.5, 0.5))), ('c_787_s41', dict(cap='波音 787 机头段总装'))], a, bounds=[WT('c4b', '开头说过')])
        tilt = eo((t - WT('c4b', '价格合理吗')) / 1.2)
        kb, k = swap(t, WT('c4b', '伯克希尔付的') - 0.1)
        if kb > 0: balance(cv, t, a * kb, tilt, cy=1110, right=('价格', '合理吗？'))
        if k > 0:
            cv.text('$327 亿 ÷ $15.3 亿', VW / 2, 990, 52, 'sans_bold', col=CREAM, a=a * k)
            money(cv, t, WT('c4b', '二十一倍'), '≈ 21 倍', VW / 2, 1110, 110, a, sub='2015 财年净利润的倍数（本片推算）')
        k2 = appear(t, 'c4b', '开头说过')
        if k2 > 0: chip(cv, '按 EBITDA 算：高于以往任何一笔收购', VW / 2, 1330, 30, a * k2, col=RED_X)
        source(cv, '资料：精密铸件 2015 财年年报；精密铸件并购委托书（2015）', a, y=1462)
    # c4c：回顾 · 可口可乐：1988 年市盈率约 15 倍，净资产收益率 34.7%
    t0, t1 = win2('c4c')
    a = A(t, t0, t1)
    if a > 0:
        recap(cv, t, t0, t1, 's1_ko88', '可口可乐', a)
        k = appear(t, 'c4c', '一九八八年')
        if k > 0: cv.text('买入时的市盈率', 150, 930, 30, 'sans_med', col=CREAM, a=a * k, anchor='l')
        compare_bars(cv, t, a, [('可口可乐 · 1988 年', 15, '约 15 倍', GOLD, WT('c4c', '市盈率约')),
                                ('精密铸件 · 2015 财年', 21, '约 21 倍', RED_X, WT('c4c', '市盈率约') + 0.5)], y0=1040, dy=120, vmax=24)
        k2 = appear(t, 'c4c', '净资产收益率')
        if k2 > 0: cv.text('可口可乐 1988 年净资产收益率：34.7%', VW / 2, 1270, 32, 'sans_bold', col=GOLD_L, a=a * k2)
        k3 = appear(t, 'c4c', '好公司，配的是')
        if k3 > 0: cv.text('好公司，配的是好价格', VW / 2, 1350, 40, 'serif_black', gold=True, a=a * k3)
        source(cv, '资料：可口可乐 1993、1998 年年报；精密铸件市盈率为本片推算', a, y=1462)
    # c4d：值多少 = 以后平均每年能赚多少
    t0, t1 = win2('c4d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_trent1000', dict(focus=(0.5, 0.5)))], a)
        k = appear(t, 'c4d', '光比倍数')
        if k > 0: cv.text('光比倍数还不够', VW / 2, 950, 40, 'sans_med', col=CREAM, a=a * k)
        k2 = appear(t, 'c4d', '一家公司值')
        if k2 > 0:
            cv.text('一家公司值多少钱', VW / 2, 1080, 46, 'serif_black', col=CREAM, a=a * k2)
            cv.text('=', VW / 2, 1160, 56, 'sans_bold', col=GOLD, a=a * k2)
            cv.text('以后平均每年能赚多少', VW / 2, 1250, 54, 'serif_black', gold=True, a=a * appear(t, 'c4d', '以后平均'))
    # c4e：厂房设备 28 亿；商誉 160 亿
    t0, t1 = win2('c4e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_wg_factory', dict(cap='怀曼-戈登工厂（1981 年摄；1999 年并入精密铸件）')), ('c_wg_press', dict(cap='怀曼-戈登的五万吨锻压机（1985 年摄；1999 年并入精密铸件）'))], a,
             bounds=[WT('c4e', '光是商誉')])
        k = appear(t, 'c4e', '这份未来')
        if k > 0: cv.text('伯克希尔买的，主要是未来', VW / 2, 920, 36, 'sans_bold', col=CREAM, a=a * k)
        price_split(cv, t, a, appear(t, 'c4e', '按收购时'), appear(t, 'c4e', '厂房和设备'), appear(t, 'c4e', '光是商誉'), y=1080)
        k2 = appear(t, 'c4e', '商誉，说白了')
        if k2 > 0: cv.text('商誉：为将来的赚钱能力额外付的钱', VW / 2, 1340, 34, 'sans_bold', col=GOLD_L, a=a * k2)
        source(cv, '资料：伯克希尔 2016 年年报', a, y=1462)
    # c4f：七成生意来自航空；董事会讨论：上行周期还能持续多久
    t0, t1 = win2('c4f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_qtr_a350', ('c_787_tails', dict(cap='波音 787 总装线'))], a, bounds=[WT('c4f', '签约前')])
        k = appear(t, 'c4f', '七成')
        kb = appear(t, 'c4f', '签约前')
        if k > 0:
            ring(cv, 330, 1080, 120, [('航空', 70, GOLD), ('其他', 30, C(70, 72, 84))], a * (1 - 0.7 * kb), k, th=34, label='70%')
            cv.text('来自航空', 330, 1250, 30, 'sans_med', col=CREAM, a=a * k * (1 - 0.7 * kb))
        if kb > 0:
            cv.text('签约前，精密铸件董事会讨论过', 760, 960, 28, 'sans_med', col=CREAM, a=a * kb)
            for j, (s, w_) in enumerate((('这一轮航空上行周期', '还能持续多久？'), ('周期往下走', '会怎样？'))):
                kk = appear(t, 'c4f', '这一轮' if j == 0 else '一旦周期')
                if kk > 0:
                    cv.text(s, 760, 1060 + j * 150, 32, 'sans_bold', col=GOLD_L, a=a * kk)
                    cv.text(w_, 760, 1110 + j * 150, 32, 'sans_bold', col=CREAM, a=a * kk)
        source(cv, '资料：精密铸件 2015 财年年报；精密铸件并购委托书（2015）', a, y=1462)
    # c4g：估的是正常年份的利润；几年后，周期给出答案
    t0, t1 = win2('c4g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_a350k', ('c_blades', dict(z=(1.1, 1.0)))], a, bounds=[WT('c4g', '几年后')])
        k = appear(t, 'c4g', '巴菲特出价时')
        if k > 0: cv.text('巴菲特出价时，估的是', VW / 2, 920, 32, 'sans_med', col=CREAM, a=a * k)
        wave_avg(cv, t, a, eo((t - WT('c4g', '正常年份')) / 1.2), appear(t, 'c4g', '平均下来'), y=1120, amp=110)
        k2 = appear(t, 'c4g', '几年后')
        if k2 > 0: cv.text('几年后，周期给出了答案', VW / 2, 1370, 38, 'serif_black', gold=True, a=a * k2)


# ======================================================================== 第五章：周期来了
def shot_ch5(cv, t):
    # c5a + c5b：737 MAX 停飞；疫情；波音交付 806 → 380 → 157
    t0, t1 = S('c5a') - 0.45, win2('c5b')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_max_bfi', 'c_max_paine', 'c_max_mwh', 'c_hkg_parked', 'v_hel', 'c_pek_empty', 'c_klm_parked'], a,
             bounds=[WT('c5a', '在全球停飞'), WT('c5a', '波音一年'), S('c5b'), WT('c5b', '全球航空'), WT('c5b', '少了近'), WT('c5b', '波音这一年')])
        k = appear(t, 'c5a', '二零一九年三月', lead=0.3)
        ko, kb = swap(t, S('c5b') - 0.1)
        if k > 0 and ko > 0: chip(cv, '2019 年 3 月 · 737 MAX 全球停飞', VW / 2, 905, 30, a * k * ko, col=RED_X)
        if kb > 0: chip(cv, '2020 年 · 新冠疫情', VW / 2, 905, 30, a * kb, col=RED_X)
        cv.text('波音每年交付的飞机', 150, 962, 28, 'sans_med', col=CREAM, a=a * appear(t, 'c5a', '波音一年'), anchor='l')
        deliveries(cv, t, a, [appear(t, 'c5a', '八百零六'), appear(t, 'c5a', '三百八十'), appear(t, 'c5b', '一百五十七')], base=1340, x0=150, x1=650, hmax=262)
        k2 = appear(t, 'c5b', '全球航空客运量')
        if k2 > 0:
            cv.text('全球航空客运量', 850, 1060, 28, 'sans_med', col=CREAM, a=a * k2)
            cv.text('−65.9%', 850, 1140, 66, 'sans_bold', col=RED_X, a=a * appear(t, 'c5b', '少了近'))
            cv.text('2020 年比上一年', 850, 1210, 24, 'sans_light', col=GREY, a=a * appear(t, 'c5b', '少了近'))
        source(cv, '资料：波音历年交付数据；国际航空运输协会（2021）', a, y=1462)
    # c5c：收入 103 → 73 亿；税前利润 6.5 亿（−64.5%）；员工 −40%
    t0, t1 = win2('c5c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_renton', dict(cap='波音伦顿工厂（737 总装）')), ('c_adl_parked', dict(focus=(0.5, 0.5))),
                             ('c_wg_factory', dict(cap='怀曼-戈登工厂（1981 年摄；1999 年并入精密铸件）'))], a,
             bounds=[WT('c5c', '精密铸件的收入'), WT('c5c', '全球员工')])
        k = appear(t, 'c5c', '零件订单')
        if k > 0: cv.text('精密铸件 · 2020 年', VW / 2, 905, 32, 'sans_bold', col=CREAM, a=a * k)
        compare_bars(cv, t, a, [('收入 · 2019 年', 103, '$103 亿', GOLD, WT('c5c', '一百零三亿')),
                                ('收入 · 2020 年', 73, '$73 亿', RED_X, WT('c5c', '七十三亿'))], y0=1010, dy=110, vmax=125)
        k2 = appear(t, 'c5c', '税前利润')
        if k2 > 0:
            cv.text('税前利润 $6.5 亿', 330, 1270, 38, 'sans_bold', col=CREAM, a=a * k2)
            cv.text('−64.5%', 330, 1335, 40, 'sans_bold', col=RED_X, a=a * appear(t, 'c5c', '少了六成多'))
        k3 = appear(t, 'c5c', '全球员工')
        if k3 > 0:
            cv.text('员工', 780, 1270, 34, 'sans_bold', col=CREAM, a=a * k3)
            cv.text('约 −40%', 780, 1335, 40, 'sans_bold', col=RED_X, a=a * k3)
        source(cv, '资料：伯克希尔 2020 年年报', a, y=1462)
    # c5d：2020 年二季度减值约 100 亿
    t0, t1 = win2('c5d')
    a = A(t, t0, t1)
    if a > 0:
        with WIN(cv):
            doc_page(cv, t, t0, t1, 'BERKSHIRE HATHAWAY INC. · 2020 年二季度报告',
                     ['Goodwill and indefinite-lived', 'intangible asset impairment charges', '... primarily related to PCC'], cy=WCY, w=900, size=32,
                     hl='impairment charges', hl_t=WT('c5d', '那笔减值'), a=a)
        k = appear(t, 'c5d', '这一年二季度')
        if k > 0: chip(cv, '2020 年二季度', VW / 2, 925, 30, a * k, col=GOLD)
        money(cv, t, WT('c5d', '约一百亿'), '≈ −$100 亿', VW / 2, 1060, 96, a, col=RED_X, sub='减值（税前）')
        k2 = appear(t, 'c5d', '它等于')
        if k2 > 0:
            cv.text('当初付的价钱', VW / 2, 1260, 36, 'sans_med', col=CREAM, a=a * k2)
            cv.text('有一大块已经不值了', VW / 2, 1330, 44, 'serif_black', gold=True, a=a * appear(t, 'c5d', '有一大块'))
        source(cv, '资料：伯克希尔 2020 年年报', a, y=1462)
    # c5e：没有人误导我
    t0, t1 = win2('c5e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'c5e', '第二年二月')
        if k > 0: cv.text('2021 年 2 月 · 2020 年致股东信', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qmisled', t, WT('c5e', '没有人') - 0.3, t1, cy=1130, en=28, cn=34, a=a, typing=1.6)
    # c5f：判断对了什么、错在哪；“这一次犯得很大”
    t0, t1 = win2('c5f')
    a = A(t, t0, t1)
    if a > 0:
        with WIN(cv):
            doc_page(cv, t, t0, t1, 'BERKSHIRE HATHAWAY INC. · 2020 年致股东信',
                     ['PCC is far from my first error', 'of that sort. But it’s a big one.'], cy=WCY, w=900, size=34,
                     hl='a big one', hl_t=WT('c5f', '但这一次'), a=a)
        kq, _ = swap(t, WT('c5f', '这远不是') + 0.45)
        check_rows(cv, t, a * kq, [('对的：长期能在有形资产上赚到好回报', WT('c5f', '我判断对了'), 'ok'),
                                         ('错的：高估了它未来平均能赚多少', WT('c5f', '我错在'), 'no'),
                                         ('所以：算错了该付的价钱', WT('c5f', '所以也算错'), 'no')], y0=980, dy=110, size=32, x0=90)
        qcard(cv, 'qerror', t, WT('c5f', '这远不是') + 0.45, t1, cy=1150, en=30, cn=38, a=a, typing=1.0)
        source(cv, '资料：伯克希尔 2020 年致股东信', a, y=1462)


# ======================================================================== 第六章：买贵了，就是买错了吗
def shot_ch6(cv, t):
    # c6a–c6c：一张折线图连着讲：2020 低谷 → 2023 → 2025；再拉回 2015 财年的虚线
    t0, t1 = S('c6a') - 0.45, win2('c6c')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_haneda', 'v_jetblue', ('c_bsc_line', dict(cap='波音南卡罗来纳工厂总装线')), 'v_haneda_n',
                             ('c_wg_factory', dict(cap='怀曼-戈登工厂（1981 年摄；1999 年并入精密铸件）')), ('c_genx_core', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c6a', '订单也回来了'), WT('c6a', '精密铸件的'), S('c6b'), S('c6c'), WT('c6c', '直到第十年')])
        k = appear(t, 'c6a', '精密铸件的税前利润')
        ko, kc = swap(t, WT('c6c', '可是'))
        if k > 0:
            cv.text('精密铸件税前利润（亿美元）', 150, 905, 28, 'sans_med', col=CREAM, a=a * k, anchor='l')
            # c6a–c6b 只画 2019–2025；c6c 拉回 2015 起，2016–2024 年全在虚线下方
            if ko > 0:
                a0 = a; a = a * ko
                kl = eo((t - WT('c6a', '二零二三年')) / 3.0) if t > WT('c6a', '二零二三年') else 0.0
                k19 = eo((t - WT('c6a', '精密铸件的税前利润')) / 0.8)
                hl = [(2020, '$6.5 亿', k19, RED_X), (2023, '≈ $15 亿', appear(t, 'c6a', '约十五亿'), GOLD_L)]
                if kl > 0:
                    profit_chart(cv, t, a, (2019, 2025), max(0.05, min(1.0, 0.33 + kl)), hl=hl,
                                 end_lab='≈ $25 亿' if t > WT('c6b', '约二十五亿') - 0.1 else None)
                else:
                    profit_chart(cv, t, a * k19, (2019, 2020), 1.0, hl=hl)
                k6b = appear(t, 'c6b', '比疫情前')
                if k6b > 0: cv.text('比 2019 年还多三成多（本片推算）', VW / 2, 1400, 26, 'sans_light', col=GREY, a=a * k6b)
                a = a0
            if kc > 0:
                a0 = a; a = a * kc
                profit_chart(cv, t, a, (2015, 2025), eo((t - S('c6c')) / 1.6) if t < S('c6c') + 1.6 else 1.0, k_ref=appear(t, 'c6c', '收购前的'),
                             below=appear(t, 'c6c', '从二零一六年'), end_lab='2025 ≈ $25 亿' if t > WT('c6c', '直到第十年') else None)
                k3 = appear(t, 'c6c', '十年里')
                if k3 > 0: cv.text('十年里，收入只多了约 8%', VW / 2, 1400, 30, 'sans_bold', col=CREAM, a=a * k3)
                a = a0
        source(cv, '资料：伯克希尔历年年报；精密铸件 2015 财年年报（部分年份为本片推算）', a, y=1462)
    # c6d：回顾 · 可口可乐：1998 年 47 倍，等了 16 年
    t0, t1 = win2('c6d')
    a = A(t, t0, t1)
    if a > 0:
        kr = appear(t, 'c6d', '可口可乐也')
        if t < WT('c6d', '可口可乐也') + 0.3:
            vseq(cv, t, t0, WT('c6d', '可口可乐也') + 0.3, [('c_blades_core', dict(focus=(0.5, 0.5)))], a)
        recap(cv, t, WT('c6d', '可口可乐也') - 0.2, t1, 's1_ko98', '可口可乐', a)
        k = appear(t, 'c6d', '高估了')
        if k > 0: cv.text('高估了它未来平均能赚多少', VW / 2, 930, 36, 'sans_bold', col=CREAM, a=a * k * (1 - 0.6 * kr))
        k2 = appear(t, 'c6d', '一九九八年')
        if k2 > 0:
            cv.text('1998 年 · 可口可乐市盈率', 300, 1060, 28, 'sans_med', col=CREAM, a=a * k2)
            cv.text('47 倍', 300, 1140, 72, 'sans_bold', col=RED_X, a=a * appear(t, 'c6d', '四十七倍'))
            cv.text('那时买入的人', 780, 1060, 28, 'sans_med', col=CREAM, a=a * appear(t, 'c6d', '那时买入'))
            cv.text('等了 16 年', 780, 1140, 72, 'sans_bold', gold=True, a=a * appear(t, 'c6d', '整整十六年'))
            cv.text('股价才回到那个高点', 780, 1210, 26, 'sans_light', col=GREY, a=a * appear(t, 'c6d', '股价才回到'))
        k3 = appear(t, 'c6d', '好公司买贵了')
        if k3 > 0: cv.text('好公司买贵了，就要用时间来还', VW / 2, 1340, 42, 'serif_black', gold=True, a=a * k3)
        source(cv, '资料：可口可乐 1998 年年报；股价日线（1998–2014）', a, y=1462)
    # c6e：错在价钱，没错在公司
    t0, t1 = win2('c6e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_trent_a350', dict(focus=(0.5, 0.5))), ('c_genx', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c6e', '生意还在')])
        k = appear(t, 'c6e', '错在价钱')
        if k > 0:
            cv.text('错在价钱', 330, 990, 66, 'serif_black', col=RED_X, a=a * k)
            cv.text('没错在公司', 760, 990, 66, 'serif_black', gold=True, a=a * appear(t, 'c6e', '没有错在'))
        tags_row(cv, t, a, [('生意还在', WT('c6e', '生意还在'), GOLD), ('护城河还在', WT('c6e', '护城河也'), GOLD)], 1130, size=34)
        k2 = appear(t, 'c6e', '只是多付')
        if k2 > 0:
            cv.text('多付的那部分', VW / 2, 1250, 34, 'sans_med', col=CREAM, a=a * k2)
            cv.text('要用很多年偏低的回报来消化', VW / 2, 1320, 40, 'sans_bold', col=GOLD_L, a=a * appear(t, 'c6e', '要用很多年'))


# ======================================================================== 第七章：带走什么 + 下期预告
TAKE3 = [('护城河管能不能赚，价格管你赚多少', '再宽的护城河，也弥补不了买贵的价钱'),
         ('按好坏年景的平均来估', '别把景气的年份当成常态'),
         ('错了就认，说清错在哪', '“没有人误导我”')]


def shot_ch7(cv, t):
    # c7a–c7d：三件事
    t0, t1 = S('c7a') - 0.45, win2('c7d')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_hpt_blades', dict(focus=(0.5, 0.5))), ('c_trent_xwb', dict(focus=(0.5, 0.5))), 'v_pdx737', ('c_buffett_2010', dict(focus=(0.5, 0.35)))], a,
             bounds=[S('c7b'), S('c7c'), S('c7d')])
        k = appear(t, 'c7a', '三件事')
        if k > 0: cv.text('能带走的三件事', VW / 2, 905, 38, 'serif_black', gold=True, a=a * k)
        ks = [appear(t, 'c7b', '第一'), appear(t, 'c7c', '第二'), appear(t, 'c7d', '第三')]
        cur = 2 if t > S('c7d') - 0.2 else 1 if t > S('c7c') - 0.2 else 0
        item_list(cv, t, a, TAKE3, ks, cur, y0=1010, dy=140)
    # c7e：好公司，也要买在好价格上
    t0, t1 = win2('c7e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rot_blades', dict(z=(1.0, 1.1)))], a)
        k = appear(t, 'c7e', '好公司', lead=0.2)
        if k > 0:
            cv.text('好公司', VW / 2, 1040, 84, 'serif_black', gold=True, a=a * k, glow=0.25)
            cv.text('也要买在好价格上', VW / 2, 1170, 72, 'serif_black', gold=True, a=a * appear(t, 'c7e', '也要买'), glow=0.25)
    # p1：两位“达·芬奇”
    t0, t1 = win2('p1')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_ti_bar', dict(focus=(0.5, 0.5))), ('c_facemill', dict(focus=(0.5, 0.5))), ('c_inserts', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('p1', '另一位'), WT('p1', '来自以色列')])
        k = appear(t, 'p1', '在二零一五年', lead=0.3)
        if k > 0: cv.text('2015 年致股东信', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qdavinci2', t, WT('p1', '各自') - 0.3, WT('p1', '另一位') + 0.2, cy=1040, en=30, cn=38, a=a, typing=0.8)
        k2 = appear(t, 'p1', '另一位')
        if k2 > 0:
            node(cv, 300, 1290, '多尼根', a * k2, sub='精密铸件', w=280, size=34)
            node(cv, 780, 1290, '？', a * k2, sub='以色列 · 刀具公司伊斯卡' if t > WT('p1', '来自以色列') else ' ', w=330, size=40)
        source(cv, '资料：伯克希尔 2015 年致股东信', a, y=1462)
    # p2：伊斯卡董事长的一封信
    t0, t1 = win2('p2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_mills', dict(focus=(0.5, 0.5))), 'v_cnc'], a, bounds=[WT('p2', '开头是')])
        k = appear(t, 'p2', '二零零五年', lead=0.3)
        if k > 0: cv.text('2005 年 · 伊斯卡董事长给巴菲特的一封信', VW / 2, 920, 32, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qiscar', t, WT('p2', '开头是') - 0.3, t1, cy=1130, en=30, cn=38, a=a, typing=1.0)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # p3：下期 · 伊斯卡（落版字交给片尾化作粒子）
    t0, t1 = S('p3') - 0.45, CH['end'][0] + 0.4
    a = A(t, t0, t1, 0.4, 0.01)
    if a > 0:
        vseq(cv, t, t0, CH['end'][0] + 0.2, ['v_cnc2', ('c_tefen', dict(cap='以色列特芬工业园的雕塑公园（伊斯卡总部所在地）')), ('c_cnc_sparks', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('p3', '同样是'), WT('p3', '巴菲特第一次')])
        k = appear(t, 'p3', '同样是')
        if k > 0: cv.text('同样是工业里的精密活儿', VW / 2, 930, 34, 'sans_med', col=CREAM, a=a * k)
        k2 = appear(t, 'p3', '是卖家')
        if k2 > 0: cv.text('这一次，是卖家自己找上门', VW / 2, 1000, 34, 'sans_bold', col=GOLD_L, a=a * k2)
        big_q(cv, t, '巴菲特第一次收购', 1110, WT('p3', '巴菲特第一次'), 40, a, col=CREAM)
        big_q(cv, t, '美国以外的公司，为什么选了它？', 1180, WT('p3', '总部在美国'), 40, a)
        ke = appear(t, 'p3', '下一期', lead=0.2)
        if ke > 0 and t < CH['end'][0]:
            with FULLB(cv): cv.text(END_L, VW / 2, END_Y, END_SZ, 'serif_black', gold=True, a=ke, glow=0.15)
