"""第二季第五期《一封来信——巴菲特与伊斯卡》全部镜头（开场、片名、第一至七章、下期预告）。

版式：竖版上方画窗（cy≈540，1000×560）放真实影像，下方 y 880–1420 放动画解读，y≈1462 出处，y≈1555 字幕；
横版（ORIENT=h）原生排版：画窗 → 左栏（common.WIN_H），解读 → 右栏（common.PANEL_H，film.py 设为默认版块），
片名与片尾 → 居中大块（FULL_H），出处、字幕、导航按横版单独排。镜头代码只写一套设计坐标。
素材（逐句对应旁白，vseq 按词锚点切换）：
  · 维基共享资源照片与影片（src/fetch_commons2.py）：2011 年美国驻以色列使馆参观伊斯卡与特芬的照片、斯特夫与埃坦·韦特海默、
    纳哈里亚、加利利、2006 年战争中以色列北部的照片、大邱特固克、大连、磐城泰珂洛与海啸、钨矿、刀片与机加工实拍（别家车间在署名里写明）；
  · 地图：Natural Earth 1:10m 海岸线与以黎边界线（公有领域，assets/geo/levant.json）、世界陆地点阵；
  · 其余为致股东信、年报数据的图表与示意动画；不画任何公司的商标。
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




# ======================================================================== 本期构件
import json as _json
_LEV = {}


def _levant():
    if 'd' not in _LEV:
        _LEV['d'] = _json.load(open(os.path.join(ROOT, 'assets', 'geo', 'levant.json')))
    return _LEV['d']


LEV_SITES = {   # 名称: (纬度, 经度)（维基百科坐标）
    '特芬': (32.991, 35.284), '纳哈里亚': (33.006, 35.098), '海法': (32.794, 34.990), '基里亚特·谢莫纳': (33.208, 35.570),
    '克法尔弗拉迪姆': (33.004, 35.272),
}


def levant_map(cv, t, a, cx=540, cy=1120, sc=560, lat0=32.98, lon0=35.25, k_land=1.0, k_border=1.0, sites=(), rockets=0.0,
               labels=True, w=980, h=520):
    """以色列北部与黎巴嫩南部（Natural Earth 1:10m 海岸线与以黎边界线，公有领域）。sites = [(名称, 出现系数, 颜色, 标签方位)]"""
    if a <= 0.004 or k_land <= 0: return
    d = _levant(); cl0 = math.cos(math.radians(lat0))
    P = lambda la, lo: (cx + (lo - lon0) * sc * cl0, cy - (la - lat0) * sc)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    cv.rrect(x0, y0, x1, y1, 18, (0.035, 0.045, 0.065), a * 0.92 * k_land)           # 海
    coast = [P(la, lo) for lo, la in d['coast'][0]]
    land = [(x, y) for x, y in coast]
    land = [(min(max(x, x0), x1), min(max(y, y0), y1)) for x, y in land]
    poly = land + [(x1, y0), (x1, y1)]
    poly = [p for p in poly]
    cv.fillpoly([(x1, y1)] + [p for p in poly if True], C(52, 46, 38), a * 0.95 * k_land)
    cv.poly([p for p in land], GOLD_D, a * 0.8 * k_land, 2)
    cv.rrect(x0, y0, x1, y1, 18, GOLD_D, a * 0.5 * k_land, fill=False, th=2)
    if k_border > 0:
        for ln in d['leb_isr']:
            pts = [P(la, lo) for lo, la in ln]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                L = math.hypot(xb - xa, yb - ya); n = max(1, int(L / 14))
                for i in range(0, n, 2):
                    f0, f1 = i / n, min((i + 1) / n, 1)
                    cv.line((xa + (xb - xa) * f0, ya + (yb - ya) * f0), (xa + (xb - xa) * f1, ya + (yb - ya) * f1), RED_X, a * k_border * 0.9, 3)
    if labels:
        cv.text('黎巴嫩', *P(33.28, 35.33), 30, 'sans_bold', col=CREAM, a=a * k_land * 0.85)
        cv.text('以色列', *P(32.70, 35.42), 30, 'sans_bold', col=CREAM, a=a * k_land * 0.85)
        cv.text('地中海', *P(32.92, 34.82), 26, 'sans_light', col=GREY, a=a * k_land * 0.8)
    if rockets > 0:                                   # 示意：火箭弹落点在以色列北部闪现（不表示真实落点）
        rng = np.random.default_rng(11)
        pts = rng.uniform([32.72, 35.0], [33.24, 35.62], (90, 2))
        for j, (la, lo) in enumerate(pts):
            if not (lo > 35.08 or la < 33.0): continue
            ph = (t * 0.9 + j * 0.137) % 1.0
            k = rockets * (1 - ph) * (ph < 0.35) * 2.6
            if k > 0.02: cv.glow_dot(P(la, lo), 5 + 5 * ph, C(255, 110, 70), a * min(k, 1) * 0.8)
    for nm, k, col, side in sites:
        if k <= 0: continue
        la, lo = LEV_SITES[nm]; x, y = P(la, lo)
        cv.glow_dot((x, y), 9 + 5 * (col is GOLD_L), GOLD_L if col is None else col, a * k)
        dx, dy, an = {'r': (20, 0, 'l'), 'l': (-20, 0, 'r'), 'b': (0, 38, 'm'), 't': (0, -36, 'm'), 'br': (22, 32, 'l')}[side]
        cv.text(nm, x + dx, y + dy, 30, 'sans_bold', col=GOLD_L if col is None else col, a=a * k, anchor=an, shadow=0.7)


def world_flat(cv, t, a, x0=70, y0=900, w=940, h=470, lon=(-130, 150), lat=(-45, 70), sites=(), arcs=(), dot=2.4, step=1.6, col=None):
    """世界陆地点阵（Natural Earth 陆地遮罩，公有领域）。sites = [(纬度, 经度, 标签, 出现系数, 颜色, 标签方位)]；
    arcs = [((纬度, 经度), (纬度, 经度), 进度, 颜色)]"""
    if a <= 0.004: return
    m = _landmask()
    X = lambda lo: x0 + (lo - lon[0]) / (lon[1] - lon[0]) * w
    Y = lambda la: y0 + (lat[1] - la) / (lat[1] - lat[0]) * h
    key = (x0, y0, w, h, lon, lat, step)
    if key not in _WD:
        xs, ys = [], []
        for la in np.arange(lat[0], lat[1], step):
            for lo in np.arange(lon[0], lon[1], step):
                px = int((lo + 180) * 2) % 720; py = int((90 - la) * 2)
                if 0 <= py < 360 and m[py, px] > 127: xs.append(X(lo)); ys.append(Y(la))
        _WD[key] = (np.array(xs, np.float32), np.array(ys, np.float32))
    xs, ys = _WD[key]
    cc = C(150, 140, 120) if col is None else col
    for ox_ in (-1, 0, 1):                       # 每个陆地点画成约 3 像素的小圆点（单像素点在成片里看不见）
        for oy_ in (-1, 0, 1):
            w_ = 0.35 if ox_ and oy_ else (0.6 if (ox_ or oy_) else 0.9)
            cv.splat(xs + ox_ * dot * 0.45, ys + oy_ * dot * 0.45, cc, a * w_ * 0.7)
    for (p, q, k, c) in arcs:
        if k <= 0: continue
        (la0, lo0), (la1, lo1) = p, q
        xa, ya, xb, yb = X(lo0), Y(la0), X(lo1), Y(la1)
        L = math.hypot(xb - xa, yb - ya); hgt = min(140, L * 0.3)
        n = 40; kk = eexp(k)
        pts = []
        for i in range(n + 1):
            u = i / n * kk
            pts.append((xa + (xb - xa) * u, ya + (yb - ya) * u - hgt * math.sin(math.pi * u)))
        cv.poly(pts, GOLD_L if c is None else c, a * 0.9, 3)
        if k >= 1: cv.glow_dot((xb, yb), 8, GOLD_L if c is None else c, a)
    for la, lo, lab, k, c, side in sites:
        if k <= 0: continue
        x, y = X(lo), Y(la)
        cv.glow_dot((x, y), 10, GOLD_L if c is None else c, a * k)
        if lab:
            dx, dy, an = {'r': (18, 0, 'l'), 'l': (-18, 0, 'r'), 'b': (0, 36, 'm'), 't': (0, -34, 'm')}[side]
            cv.text(lab, x + dx, y + dy, 28, 'sans_bold', col=GOLD_L if c is None else c, a=a * k, anchor=an, shadow=0.8)


_WD = {}
GEO = {'israel': (32.99, 35.28), 'daegu': (35.87, 128.6), 'dalian': (38.91, 121.6), 'iwaki': (37.05, 140.89),
       'omaha': (41.26, -95.94), 'hunan': (27.6, 111.7), 'europe': (50.1, 8.7), 'usa': (40.0, -85.0), 'brazil': (-23.5, -46.6),
       'india': (19.1, 72.9), 'kippenheim': (48.30, 7.82)}


def insert_tool(cv, t, a, cx=540, cy=1110, s=1.0, k_holder=1.0, k_insert=1.0, wear=0.0, spin=0.0, label=True):
    """示意：钢制刀杆 + 用螺钉夹在刀杆头部的菱形硬质合金刀片（通用线稿，不对应任何品牌型号）"""
    if a <= 0.004: return
    if k_holder > 0:
        hx0 = cx - 380 * s; hx1 = cx + 40 * s
        cv.rrect(hx0, cy - 46 * s, hx1, cy + 46 * s, 8 * s, C(120, 128, 140), a * k_holder * 0.95)
        cv.rrect(hx0, cy - 46 * s, hx1, cy + 46 * s, 8 * s, SILVER, a * k_holder * 0.8, fill=False, th=2)
        cv.fillpoly([(hx1, cy - 46 * s), (cx + 130 * s, cy - 96 * s), (cx + 170 * s, cy - 10 * s), (hx1, cy + 46 * s)], C(120, 128, 140), a * k_holder * 0.95)
        if label: cv.text('钢制刀杆', cx - 170 * s, cy + 92 * s, 28, 'sans_med', col=CREAM, a=a * k_holder)
    if k_insert > 0:
        e = eback(k_insert)
        ox, oy = cx + 140 * s, cy - 58 * s - 120 * s * (1 - e)
        r = 84 * s; ang = math.radians(40 + 360 * spin)
        pts = []
        for j, (rr, th_) in enumerate(((r, 0), (r * 0.62, 90), (r, 180), (r * 0.62, 270))):
            th2 = math.radians(th_) + ang
            pts.append((ox + rr * math.cos(th2), oy + rr * math.sin(th2) * 0.9))
        cv.fillpoly(pts, C(205, 180, 120), a * k_insert, glow=0.12)
        cv.poly(pts + [pts[0]], GOLD_L, a * k_insert, 2)
        cv.circle((ox, oy), 18 * s, INK, a * k_insert * 0.9, 6)
        if wear > 0:                                    # 刃口磨损：尖角变钝、发暗
            cv.glow_dot(pts[0], 16 * s * wear, C(90, 70, 60), a * wear)
            cv.glow_dot(pts[2], 16 * s * wear, C(90, 70, 60), a * wear)
        if label: cv.text('硬质合金刀片', ox + 120 * s, oy - 92 * s, 28, 'sans_bold', col=GOLD_L, a=a * k_insert, anchor='l')


def podium3(cv, t, a, ks, hl=1, y=1150, names=('？', 'IMC', '？')):
    """全球三大：三个台阶，只标出 IMC（年报只说“三大之一”，不点另外两家）"""
    xs = [300, 540, 780]; hs = [150, 210, 120]
    for j in range(3):
        k = ks[j]
        if k <= 0: continue
        on = j == hl
        hh = hs[j] * eexp(k)
        gbar(cv, xs[j] - 95, y + 120 - hh, xs[j] + 95, y + 120, GOLD if on else C(70, 72, 84), a, glow=0.15 if on else 0.0)
        cv.text(names[j], xs[j], y + 120 - hh - 40, 44 if on else 36, 'sans_bold', col=GOLD_L if on else GREY, a=a * min(1, k * 2))
    cv.line((170, y + 120), (910, y + 120), DIM, a * 0.8, 2)


def portrait_card(cv, name, x, y, w, h, a, cap=None, sub=None, gray=0.0):
    """人像小卡：照片整幅放进卡里（不裁成大头），下方姓名与小字"""
    if a <= 0.004: return
    im = M.img(name)
    if im is None: return
    ih, iw = im.shape[:2]
    sc_ = min(w / iw, h / ih)
    tw_, th_ = max(2, int(iw * sc_)), max(2, int(ih * sc_))
    rs = cv2.resize(im, (tw_, th_), interpolation=cv2.INTER_AREA)
    if gray > 0:
        g = rs.mean(2, keepdims=True); rs = rs * (1 - gray) + g * gray
    cv.rrect(x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8, 10, (0.06, 0.06, 0.08), a * 0.95)
    cv.over(rs, np.ones((th_, tw_), np.float32) * a, x - tw_ / 2, y - th_ / 2)
    cv.rrect(x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8, 10, GOLD_D, a * 0.7, fill=False, th=2)
    if cap: cv.text(cap, x, y + h / 2 + 44, 32, 'sans_bold', col=CREAM, a=a)
    if sub: cv.text(sub, x, y + h / 2 + 88, 26, 'sans_med', col=GOLD_L, a=a)


LETTER_EN = ['I am writing to introduce you to ISCAR …', '', '… a cutting-tool business', 'carried on in 61 countries …']


# ======================================================================== 开场
def shot_hook(cv, t):
    # h1：2005-10-25，一封一页多的信；写信的人，他此前一无所知
    t0, t1 = win2('h1')
    a = A(t, t0 + 0.3, t1, 0.6, 0.4)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_omaha', ('c_kiewit', dict(focus=(0.5, 0.4)))], a, bounds=[WT('h1', '写信的人')])
        k = appear(t, 'h1', '二零零五年', lead=0.3)
        if k > 0: chip(cv, '2005 年 10 月 25 日 · 奥马哈', VW / 2, 915, 30, a * k, col=GOLD)
        ke = appear(t, 'h1', '一封一页多的信', lead=0.2)
        if ke > 0:
            envelope(cv, VW / 2, 1110 - 30 * (1 - ke), 2.2, a * ke, rot=-0.06 * (1 - ke))
            cv.text('一页多的信', VW / 2, 1250, 40, 'serif_black', gold=True, a=a * ke)
        k2 = appear(t, 'h1', '写信的人')
        if k2 > 0: cv.text('写信的人，他此前一无所知', VW / 2, 1330, 32, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # h2：信的开头（引语卡）
    t0, t1 = win2('h2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_mach', dict(focus=(0.3, 0.45), cap='伊斯卡在以色列特芬的厂区（2011）'))], a)
        k = appear(t, 'h2', '信的开头', lead=0.3)
        if k > 0: cv.text('信的开头', VW / 2, QL_Y, 32, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qintro', t, WT('h2', '我写信') - 0.4, t1, cy=1120, en=34, cn=42, a=a, typing=1.2)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # h3：以色列刀具公司；八个多月后 40 亿美元买下八成；第一次买下总部在美国以外的公司
    t0, t1 = win2('h3')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_inserts', dict(focus=(0.5, 0.5))), 'v_lathe', ('c_i_tef_view', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('h3', '八个多月后'), WT('h3', '巴菲特说')])
        k = appear(t, 'h3', '伊斯卡是', lead=0.2)
        if k > 0:
            cv.text('伊斯卡', VW / 2, 950, 64, 'serif_black', gold=True, a=a * k, glow=0.2)
            cv.text('ISCAR · 以色列 · 刀具', VW / 2, 1020, 28, 'sans_med', col=GOLD, a=a * k, track=0.12)
        t40 = WT('h3', '四十亿美元')
        money(cv, t, t40, '$40 亿', 360, 1170, 96, a, sub='八个多月后')
        money(cv, t, WT('h3', '八成'), '80%', 740, 1170, 96, a, sub='股份')
        k3 = appear(t, 'h3', '第一次买下')
        if k3 > 0: chip(cv, '巴菲特：第一次买下总部在美国以外的公司', VW / 2, 1340, 30, a * k3, col=GOLD_L)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # h4：交割一周后开战；一个多月里四千多枚火箭弹落在以色列北部；特芬离边境不远
    t0, t1 = win2('h4')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_w_ks_hole', dict(focus=(0.5, 0.5))), ('c_w_ks_mall', dict(focus=(0.5, 0.5))), ('c_w_kv_house', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('h4', '一个多月里'), WT('h4', '伊斯卡的总部')])
        Tm = WT('h4', '伊斯卡的总部') - 0.2
        ktl = appear(t, 'h4', '交易完成', lead=0.3)
        ko, kn = swap(t, WT('h4', '一个多月里'))
        if ktl > 0 and ko > 0:
            tline(cv, t, a * ko, [('07-05', '交割', WT('h4', '交易完成') - 0.2, GOLD_L), ('07-12', '以色列与黎巴嫩\n真主党开战', WT('h4', '以色列和黎巴嫩') - 0.2, RED_X)],
                  y=1060, x0=170, x1=910)
        kmap = appear(t, 'h4', '一个多月里')
        if kmap > 0:
            km2 = appear(t, 'h4', '伊斯卡的总部')
            levant_map(cv, t, a * kmap, cx=540, cy=1100, sc=520, k_land=1.0, k_border=1.0,
                       sites=[('特芬', km2, GOLD_L, 'b'), ('纳哈里亚', km2 * 0.8, CREAM, 'l'), ('海法', km2 * 0.8, CREAM, 'br'),
                              ('基里亚特·谢莫纳', kmap * 0.9, CREAM, 'r')],
                       rockets=kmap * (1 - 0.6 * km2), w=920, h=420)
            k4 = appear(t, 'h4', '一个多月里', lead=-0.3)
            k4o, k4n = swap(t, WT('h4', '伊斯卡的总部'))
            if k4 > 0 and k4o > 0: chip(cv, '一个多月里 · 4,000 多枚火箭弹', VW / 2, 1380, 30, a * k4 * k4o, col=RED_X)
            if k4n > 0: cv.text('特芬：伊斯卡总部，离黎巴嫩边境不远', VW / 2, 1380, 30, 'sans_med', col=CREAM, a=a * k4n)
        source(cv, '资料：ISRAEL21c（2006）；Natural Earth 地图', a, y=1462)
    # h5：一封陌生人的来信，一家离战火不远的工厂；为什么选了它？值不值？
    t0, t1 = S('h5') - 0.45, CH['title'][0] + 0.02
    a = A(t, t0, t1, 0.4, 0.25)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_cnc2', dict(focus=(0.5, 0.75), cap='特芬的机加工车间（2011）')), ('c_buffett_2010', dict(focus=(0.5, 0.35)))], a,
             bounds=[WT('h5', '一向谨慎')])
        k1 = appear(t, 'h5', '一封陌生人')
        if k1 > 0:
            cv.text('一封陌生人的来信', 300, 960, 40, 'serif_black', col=CREAM, a=a * k1)
            cv.text('一家离战火不远的工厂', 780, 960, 40, 'serif_black', col=CREAM, a=a * appear(t, 'h5', '一家离战火'))
        big_q(cv, t, '为什么选了它？', 1110, WT('h5', '为什么选了它'), 72, a)
        big_q(cv, t, '这 40 亿美元，买得值不值？', 1250, WT('h5', '这四十亿'), 52, a, col=CREAM)


def shot_title(cv, t):
    t0, t1 = CH['title'][0], CH['ch1'][0] + 0.6
    a = env(t, t0, t1, 0.02, 0.6)
    if a <= 0: return
    p = t - t0
    with FULLB(cv):
        flash = math.exp(-p * 5.0)
        k0 = eo(p / 0.5)
        M.frame(cv, first_have(['c_g_galilee', 'c_i_tef_park2']), t, t0 - 0.2, t1, cy=690, w=900, h=500, z0=1.12, z1=1.0, a=a * k0 * 0.85, fi=0.01, fo=0.6, credit=False, border=True)
        cv.glow_dot((VW / 2, 690), 300, GOLD, a * flash * 0.6)
        k = eo((p - 0.15) / 0.6)
        cv.text('一封来信', VW / 2, 1080, 120, 'serif_black', gold=True, a=a * k, scale=1.08 - 0.08 * k, glow=0.3)
        cv.text('巴菲特与伊斯卡', VW / 2, 1210, 56, 'serif_semi', col=CREAM, a=a * eo((p - 0.5) / 0.6))
        cv.text('A LETTER FROM ISRAEL', VW / 2, 1300, 28, 'corm', col=GOLD, a=a * eo((p - 0.9) / 0.6), track=0.3)


# ======================================================================== 第一章：一封来信
def shot_ch1(cv, t):
    # c1a：写信的人：埃坦·韦特海默，董事长；生意做到 61 个国家
    t0, t1 = win2('c1a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_p_eitan', dict(cap='埃坦·韦特海默')), ('c_i_iscar_show', dict(focus=(0.5, 0.4)))], a, bounds=[WT('c1a', '信里说')])
        k = appear(t, 'c1a', '埃坦')
        ko, kn = swap(t, WT('c1a', '信里说'))
        if k > 0 and ko > 0:
            node(cv, VW / 2, 1080, '埃坦·韦特海默', a * k * ko, sub='伊斯卡董事长 · 写信人', size=44)
        if kn > 0:
            world_flat(cv, t, a * kn, x0=80, y0=900, w=920, h=400)
            c = counter(0, 61, t, WT('c1a', '六十一个国家') - 0.6, 1.0, lambda v: f'{v:.0f}')
            cv.text(f'{c} 个国家', VW / 2, 1360, 56, 'sans_bold', gold=True, a=a * kn * appear(t, 'c1a', '做到了'), glow=0.15, shadow=0.8)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c1b–c1c：家族的打算 → 伯克希尔是理想的归宿（信的原文）
    t0, t1 = S('c1b') - 0.45, win2('c1c')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_lobby', dict(focus=(0.3, 0.45), cap='斯特夫·韦特海默（左）在特芬（2011）')), ('c_i_tef_view', dict(focus=(0.5, 0.5)))], a,
             bounds=[S('c1c')])
        Tq = S('c1c') - 0.3
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c1b', '接着')
            if k > 0:
                cv.text('埃坦在信里写道', VW / 2, 905, 30, 'sans_med', col=CREAM, a=a * k * ko)
                rows = [('家族企业常见的', WT('c1b', '像很多'), CREAM), ('传承与所有权问题', WT('c1b', '传承'), GOLD_L),
                        ('我们考虑了一段时间', WT('c1b', '他们一直在考虑'), CREAM), ('也为伊斯卡的将来想了很多', WT('c1b', '也为'), GOLD_L)]
                for j, (s_, ts, col) in enumerate(rows):
                    kk = eo((t - ts + 0.1) / 0.45)
                    if kk > 0: cv.text(s_, VW / 2, 1010 + j * 86 + 12 * (1 - kk), 40, 'serif_black', col=col, a=a * kk * ko)
        qcard(cv, 'qhome', t, Tq, t1, cy=1120, en=34, cn=42, a=a, typing=1.0)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c1d：为什么是伯克希尔：1983 年就写明，好企业不卖 → 卖出去以后不会再被转手
    t0, t1 = win2('c1d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_brk2015', dict(focus=(0.5, 0.5))), ('c_bh2025', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c1d', '对一个正在')])
        big_q(cv, t, '为什么是伯克希尔？', 940, S('c1d'), 50, a)
        k = appear(t, 'c1d', '一九八三年')
        if k > 0:
            chip(cv, '伯克希尔 1983 年致股东信', VW / 2, 1040, 28, a * k, col=GOLD)
            cv.text('不管出价多高', VW / 2, 1130, 44, 'serif_black', col=CREAM, a=a * appear(t, 'c1d', '不管出价'))
            cv.text('都无意卖掉旗下任何一家好企业', VW / 2, 1200, 44, 'serif_black', gold=True, a=a * appear(t, 'c1d', '都无意'))
        k2 = appear(t, 'c1d', '对一个正在')
        if k2 > 0: chip(cv, '对卖家：公司卖出去以后，不会再被转手', VW / 2, 1320, 30, a * k2, col=GOLD_L)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1e：引语卡：跃然纸上
    t0, t1 = win2('c1e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'c1e', '巴菲特后来写道', lead=0.3)
        if k > 0: cv.text('巴菲特后来写道', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qleap', t, WT('c1e', '这封信') - 0.4, t1, cy=1130, en=30, cn=40, a=a, typing=1.4)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c1f：2005 年 11 月，三人来到奥马哈；几个小时就认定
    t0, t1 = win2('c1f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_omaha2', ('c_omaha_harrah', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c1f', '谈了几个小时')])
        k = appear(t, 'c1f', '二零零五年十一月', lead=0.3)
        if k > 0: chip(cv, '2005 年 11 月 · 奥马哈', VW / 2, 915, 30, a * k, col=GOLD)
        ppl = [('埃坦', '董事长', WT('c1f', '埃坦带着')), ('雅各布·哈帕兹', 'CEO', WT('c1f', '雅各布')), ('丹尼·戈德曼', '财务总监', WT('c1f', '丹尼'))]
        for j, (nm, role, ts) in enumerate(ppl):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk > 0: node(cv, 200 + j * 340, 1060 + 14 * (1 - kk), nm, a * kk, sub=role, size=34, w=300)
        k2 = appear(t, 'c1f', '谈了几个小时')
        if k2 > 0: cv.text('谈了几个小时', VW / 2, 1200, 32, 'sans_med', col=CREAM, a=a * k2)
        tags_row(cv, t, a, [('能干', WT('c1f', '能干'), GOLD), ('可以托付', WT('c1f', '可以托付'), GOLD),
                            ('卖掉以后照样全力经营', WT('c1f', '公司卖掉以后'), GOLD_L)], 1300, size=30)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c1g：难处在巴菲特自己：买过外国股票，没买过总部在美国以外的公司 → 先补课
    t0, t1 = win2('c1g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        check_rows(cv, t, a, [('买过不少外国股票', WT('c1g', '他买过'), 'ok'), ('从没买过总部在美国以外的公司', WT('c1g', '却从没'), 'no')], y0=960, dy=100, size=36, x0=150)
        k = appear(t, 'c1g', '所以他先补课')
        if k > 0:
            cv.text('先补课', VW / 2, 1210, 60, 'serif_black', gold=True, a=a * k, glow=0.2)
            tags_row(cv, t, a, [('税务', WT('c1g', '税务'), GOLD), ('司法管辖', WT('c1g', '司法管辖'), GOLD)], 1320, size=32)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c1h：2006-05 宣布，估值 50 亿；07-05 交割，40 亿买八成；两成留给家族
    t0, t1 = win2('c1h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_mach', dict(focus=(0.3, 0.45))), ('c_i_tef_cnc', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c1h', '七月五日')])
        k = appear(t, 'c1h', '二零零六年五月', lead=0.3)
        if k > 0: chip(cv, '2006 年 5 月 · 宣布交易', 300, 915, 28, a * k, col=GOLD)
        money(cv, t, WT('c1h', '五十亿美元'), '估值 $50 亿', 300, 1010, 54, a)
        k2 = appear(t, 'c1h', '七月五日')
        if k2 > 0: chip(cv, '7 月 5 日 · 交割', 780, 915, 28, a * k2, col=GOLD)
        money(cv, t, WT('c1h', '付四十亿'), '$40 亿', 780, 1010, 54, a)
        kr = appear(t, 'c1h', '拿下八成', lead=0.3)
        if kr > 0:
            ring(cv, 540, 1230, 110, [('伯克希尔', 80, GOLD), ('家族', 20, SILVER)], a, kr, th=34)
            cv.text('80%', 540, 1230, 50, 'sans_bold', col=GOLD_L, a=a * kr)
            cv.text('伯克希尔', 360, 1230, 30, 'sans_bold', col=GOLD_L, a=a * kr, anchor='r')
            k3 = appear(t, 'c1h', '剩下两成')
            if k3 > 0: cv.text('20% 韦特海默家族', 690, 1230, 30, 'sans_bold', col=SILVER, a=a * k3, anchor='l')
        k4 = appear(t, 'c1h', '巴菲特称')
        if k4 > 0: cv.text('“宝贵的合伙人”', VW / 2, 1385, 30, 'sans_med', col=CREAM, a=a * k4)
        source(cv, '资料：伯克希尔新闻稿（2006-05-05）；伯克希尔 2006 年致股东信', a, y=1462)





# ======================================================================== 第二章：一家什么样的公司
def shot_ch2(cv, t):
    # c2a：斯特夫 1926 生在德国；1937 躲避纳粹，移居英国托管的巴勒斯坦
    t0, t1 = win2('c2a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_p_stef77', dict(cap='斯特夫·韦特海默（1977）')), ('c_g_kippenheim', dict(focus=(0.5, 0.3))),
                             ('c_g_haifa1930', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2a', '一九二六年'), WT('c2a', '一九三七年')])
        k = appear(t, 'c2a', '父亲斯特夫')
        if k > 0: node(cv, VW / 2, 950, '斯特夫·韦特海默', a * k, sub='埃坦的父亲 · 伊斯卡创始人', size=40)
        tline(cv, t, a, [('1926', '生在德国', WT('c2a', '一九二六年') - 0.2, GOLD_L),
                         ('1937', '躲避纳粹\n移居英国托管的巴勒斯坦', WT('c2a', '一九三七年') - 0.2, GOLD_L)], y=1180, x0=150, x1=930)
        source(cv, '资料：维基百科（斯特夫·韦特海默）', a, y=1462)
    # c2b：1952 年，纳哈里亚，自家旁边的小棚子，取名伊斯卡
    t0, t1 = win2('c2b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_g_nahariya42', dict(fit='contain', cap='纳哈里亚一带地图（1942）')), ('c_g_nahariya', dict(focus=(0.5, 0.5), cap='今天的纳哈里亚'))], a,
             bounds=[WT('c2b', '自家旁边')])
        k = appear(t, 'c2b', '一九五二年', lead=0.3)
        if k > 0: chip(cv, '1952 年 · 以色列北部 · 纳哈里亚', VW / 2, 930, 30, a * k, col=GOLD)
        ks = appear(t, 'c2b', '一间小棚子')
        if ks > 0:                                         # 小棚子：线稿
            x, y = 540, 1130 + 16 * (1 - ks)
            cv.poly([(x - 150, y + 70), (x - 150, y - 30), (x, y - 110), (x + 150, y - 30), (x + 150, y + 70), (x - 150, y + 70)], GOLD_L, a * ks, 3)
            cv.rrect(x - 40, y - 4, x + 40, y + 70, 4, GOLD_D, a * ks * 0.8, fill=False, th=2)
            cv.text('金属加工 · 刀具', x, y + 112, 30, 'sans_med', col=CREAM, a=a * appear(t, 'c2b', '金属加工'))
        k2 = appear(t, 'c2b', '取名伊斯卡')
        if k2 > 0: cv.text('ISCAR', VW / 2, 1330, 64, 'serif_black', gold=True, a=a * k2, glow=0.2, track=0.2)
        source(cv, '资料：维基百科（伊斯卡、斯特夫·韦特海默）', a, y=1462)
    # c2c：1982 年搬进特芬工业园（加利利山区）
    t0, t1 = win2('c2c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_park2', dict(focus=(0.5, 0.45))), ('c_i_tef_museum', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2c', '特芬工业园')])
        k = appear(t, 'c2c', '一九八二年', lead=0.3)
        if k > 0: chip(cv, '1982 年 · 搬进特芬工业园', VW / 2, 915, 30, a * k, col=GOLD)
        km = appear(t, 'c2c', '加利利山区')
        if km > 0:
            kt = appear(t, 'c2c', '特芬工业园')
            levant_map(cv, t, a * km, cx=540, cy=1170, sc=760, lat0=33.0, lon0=35.2, k_land=1.0, k_border=1.0,
                       sites=[('纳哈里亚', km, CREAM, 'l'), ('特芬', kt, GOLD_L, 'r')], rockets=0.0, w=900, h=420, labels=False)
        source(cv, '资料：维基百科（伊斯卡）；Natural Earth 地图', a, y=1462)
    # c2d：埃坦带领，走向欧洲、亚洲、美洲；1995 年出任 CEO
    t0, t1 = win2('c2d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_mach', dict(focus=(0.25, 0.45), cap='伊斯卡在特芬的厂区（2011）')), ('c_i_iscar_mach2', dict(focus=(0.5, 0.4)))], a,
             bounds=[WT('c2d', '成了一家')])
        I = GEO['israel']
        ke, ka, km = appear(t, 'c2d', '欧洲'), appear(t, 'c2d', '亚洲'), appear(t, 'c2d', '美洲')
        world_flat(cv, t, a * eo((t - S('c2d') + 0.2) / 0.5), x0=80, y0=900, w=920, h=380,
                   sites=[(I[0], I[1], '以色列', 1.0, GOLD_L, 'b')],
                   arcs=[(I, GEO['europe'], ke, None), (I, (35.0, 120.0), ka, None), (I, GEO['usa'], km, None), (I, GEO['brazil'], km * 0.8, None)])
        k2 = appear(t, 'c2d', '一九九五年')
        if k2 > 0: chip(cv, '1995 年 · 埃坦出任 CEO', VW / 2, 1360, 30, a * k2, col=GOLD_L)
        source(cv, '资料：维基百科（伊斯卡）；《以色列时报》（2022）', a, y=1462)
    # c2e：装在机床上的小刀片；碳化钨硬质合金；夹在钢制刀杆上；车削、铣削、钻孔、切槽
    t0, t1 = win2('c2e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_inserts', dict(focus=(0.5, 0.5))), 'v_lathe', ('c_facemill', dict(focus=(0.5, 0.5))), 'v_cnc'], a,
             bounds=[WT('c2e', '刀片用'), WT('c2e', '用来车消'), WT('c2e', '加工各种')])
        big_q(cv, t, '伊斯卡卖的是什么？', 935, S('c2e'), 48, a)
        insert_tool(cv, t, a, cx=560, cy=1130, s=0.95, k_holder=appear(t, 'c2e', '夹在钢制'), k_insert=appear(t, 'c2e', '小刀片'))
        kc = appear(t, 'c2e', '碳化钨')
        if kc > 0: cv.text('碳化钨硬质合金', 300, 1250, 30, 'sans_bold', col=GOLD_L, a=a * kc)
        tags_row(cv, t, a, [('车削', WT('c2e', '车消'), GOLD), ('铣削', WT('c2e', '洗消'), GOLD), ('钻孔', WT('c2e', '钻孔'), GOLD),
                            ('切槽', WT('c2e', '切槽'), GOLD)], 1350, size=30)
        source(cv, '资料：伯克希尔 2025 年年报', a, y=1462)
    # c2f：会磨损，用完就换；巴菲特：和昂贵的大型机床配套使用的小型消耗性刀具
    t0, t1 = win2('c2f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_cnc2', ('c_cnc_sparks', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2f', '巴菲特说')])
        kw = eo((t - S('c2f')) / 2.5)
        ko, kn = swap(t, WT('c2f', '巴菲特说'))
        if ko > 0:
            insert_tool(cv, t, a * ko, cx=560, cy=1120, s=0.95, k_holder=1.0, k_insert=1.0, wear=kw, label=False)
            k2 = appear(t, 'c2f', '会磨损')
            if k2 > 0: cv.text('磨损 → 换新的', VW / 2, 1320, 44, 'serif_black', gold=True, a=a * k2 * ko)
        if kn > 0:
            cv.text('巴菲特说', VW / 2, 950, 30, 'sans_med', col=CREAM, a=a * kn)
            cv.text('昂贵的大型机床', VW / 2, 1060, 46, 'serif_black', col=CREAM, a=a * kn * appear(t, 'c2f', '昂贵的'))
            cv.text('配套使用的', VW / 2, 1150, 36, 'sans_med', col=GREY, a=a * kn * appear(t, 'c2f', '配套'))
            cv.text('小型消耗性刀具', VW / 2, 1250, 58, 'serif_black', gold=True, a=a * kn * appear(t, 'c2f', '小型消耗性'), glow=0.2)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c2g：刀片占销售和利润的大部分；客户：跨国大企业；汽车、航空航天、工程、机械
    t0, t1 = win2('c2g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bsc_line', dict(focus=(0.5, 0.5), cap='汽车生产线（示意，非伊斯卡客户）')), ('c_a321_fal', dict(focus=(0.5, 0.5))),
                             ('c_ge90', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c2g', '它的客户'), WT('c2g', '航空航天')])
        k = appear(t, 'c2g', '这些刀片')
        if k > 0:
            cv.text('刀片', 330, 990, 52, 'serif_black', gold=True, a=a * k)
            cv.text('销售额和利润的大部分', 640, 990, 34, 'sans_med', col=CREAM, a=a * appear(t, 'c2g', '销售额'), anchor='m')
        k2 = appear(t, 'c2g', '跨国大企业')
        if k2 > 0: cv.text('客户：主要是跨国大企业', VW / 2, 1120, 38, 'sans_bold', col=CREAM, a=a * k2)
        tags_row(cv, t, a, [('汽车', WT('c2g', '汽车'), GOLD), ('航空航天', WT('c2g', '航空航天'), GOLD), ('工程', WT('c2g', '工程'), GOLD),
                            ('机械', WT('c2g', '机械'), GOLD)], 1250, size=32)
        source(cv, '资料：伯克希尔 2013 年年报', a, y=1462)
    # c2h：买下的是集团 IMC：伊斯卡、特固克、英格索尔……
    t0, t1 = win2('c2h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_g_taegutec', dict(focus=(0.5, 0.5), cap='特固克在韩国大邱的厂区')), ('c_i_tef_shop', dict(focus=(0.6, 0.5)))], a,
             bounds=[WT('c2h', '巴菲特早年')])
        k = appear(t, 'c2h', '集团')
        if k > 0:
            node(cv, VW / 2, 960, 'IMC', a * k, sub='伊斯卡所属的集团', size=50, w=380)
            kids = [('伊斯卡', 220, WT('c2h', '集团') + 0.3), ('特固克（韩国）', 540, WT('c2h', '特固克')), ('英格索尔', 860, WT('c2h', '英格索尔'))]
            for nm, x, ts in kids:
                kk = eo((t - ts + 0.1) / 0.45)
                if kk > 0:
                    cv.line((540, 1015), (x, 1120), GOLD_D, a * kk * 0.8, 2)
                    node(cv, x, 1160, nm, a * kk, size=30, w=250)
            ke = appear(t, 'c2h', '等品牌')
            if ke > 0: cv.text('……', 540, 1240, 30, 'sans_med', col=GREY, a=a * ke)
        k2 = appear(t, 'c2h', '巴菲特早年')
        if k2 > 0: cv.text('本片沿用巴菲特的叫法：伊斯卡', VW / 2, 1340, 30, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 2025 年年报、2014 年致股东信', a, y=1462)
    # c2i：全球三大跨国硬质合金刀具制造商之一
    t0, t1 = win2('c2i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_show', dict(focus=(0.5, 0.35)))], a)
        T3 = WT('c2i', '全球三大')
        podium3(cv, t, a, [eo((t - T3 + 0.1 - d) / 0.5) for d in (0.15, 0.0, 0.3)], hl=1, y=1100)
        k = appear(t, 'c2i', '全球三大', lead=-0.4)
        if k > 0: cv.text('全球三大跨国硬质合金刀具制造商之一', VW / 2, 1310, 34, 'sans_bold', col=CREAM, a=a * k)
        source(cv, '资料：伯克希尔 2025 年年报', a, y=1462)


# ======================================================================== 第三章：护城河：让客户多赚钱
def shot_ch3(cv, t):
    # c3a：小东西，凭什么做成大生意？先看客户怎么算账
    t0, t1 = win2('c3a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_t_ins4', dict(focus=(0.5, 0.5))), ('c_i_iscar_hand', dict(focus=(0.56, 0.62), z=(1.5, 1.62), cap='伊斯卡的刀片（特芬，2011）'))], a, bounds=[WT('c3a', '凭什么')])
        big_q(cv, t, '小小的刀片', 990, S('c3a'), 56, a, col=CREAM)
        big_q(cv, t, '凭什么做成一门大生意？', 1100, WT('c3a', '凭什么'), 54, a)
        k = appear(t, 'c3a', '先看客户')
        if k > 0: chip(cv, '先看客户怎么算账', VW / 2, 1260, 32, a * k, col=GOLD_L)
    # c3b：山特维克年报：刀具只占总制造成本的一小部分，却对生产效率和质量影响很大
    t0, t1 = win2('c3b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_cnc', ('c_t_makino', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c3b', '对客户来说')])
        k = appear(t, 'c3b', '山特维克')
        if k > 0: chip(cv, '对手的年报：瑞典山特维克', VW / 2, 925, 28, a * k, col=GOLD)
        kb = appear(t, 'c3b', '总制造成本')
        if kb > 0:
            stack_bar(cv, t, WT('c3b', '总制造成本') - 0.1, a, 1080, [('刀具', 4, GOLD), ('机床、人工、材料、能源……', 96, C(70, 72, 84))],
                      label='客户的总制造成本（示意）', fmt=lambda v: '')
            kk = appear(t, 'c3b', '一小部分')
            if kk > 0: cv.text('一小部分', 160, 1190, 30, 'sans_bold', col=GOLD_L, a=a * kk, anchor='l')
        k2 = appear(t, 'c3b', '却对')
        if k2 > 0:
            cv.text('却决定了', VW / 2, 1270, 30, 'sans_med', col=CREAM, a=a * k2)
            cv.text('生产效率和质量', VW / 2, 1340, 50, 'serif_black', gold=True, a=a * appear(t, 'c3b', '生产效率'), glow=0.2)
        source(cv, '资料：山特维克 2024 年年报', a, y=1462)
    # c3c：高端市场 vs 中端市场
    t0, t1 = win2('c3c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_insp', dict(focus=(0.5, 0.5), cap='在伊斯卡看刀具（2011）')), ('c_t_tooling', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c3c', '中端市场')])
        k = appear(t, 'c3c', '高端市场')
        if k > 0:
            cv.rrect(90, 920, 530, 1330, 18, (0.07, 0.07, 0.09), a * k * 0.92)
            cv.rrect(90, 920, 530, 1330, 18, GOLD, a * k * 0.9, fill=False, th=3, glow=0.12)
            cv.text('高端市场', 310, 975, 40, 'serif_black', gold=True, a=a * k)
            cv.text('伊斯卡是主要对手', 310, 1040, 26, 'sans_med', col=CREAM, a=a * k)
            k2 = appear(t, 'c3c', '服务和解决方案')
            if k2 > 0:
                cv.text('拉开差距的是', 310, 1130, 28, 'sans_med', col=GREY, a=a * k2)
                cv.text('服务和解决方案', 310, 1190, 38, 'sans_bold', col=GOLD_L, a=a * k2)
        k3 = appear(t, 'c3c', '中端市场')
        if k3 > 0:
            cv.rrect(550, 920, 990, 1330, 18, (0.05, 0.05, 0.06), a * k3 * 0.9)
            cv.rrect(550, 920, 990, 1330, 18, GREY, a * k3 * 0.5, fill=False, th=2)
            cv.text('中端市场', 770, 975, 40, 'serif_black', col=CREAM, a=a * k3)
            cv.text('对价格更敏感', 770, 1130, 32, 'sans_med', col=CREAM, a=a * appear(t, 'c3c', '价格更敏感'))
            cv.text('要的服务也少', 770, 1190, 32, 'sans_med', col=GREY, a=a * appear(t, 'c3c', '要的服务'))
        source(cv, '资料：山特维克 2024 年年报', a, y=1462)
    # c3d：不断开发新刀具 → 客户机床更有效率 → 客户多赚钱 → 伊斯卡赚钱
    t0, t1 = win2('c3d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_cnc', dict(focus=(0.3, 0.5), cap='特芬的数控加工车间（2011）')), 'v_kunsan_mill'], a, bounds=[WT('c3d', '结果是')])
        steps = [('开发新刀具', WT('c3d', '不断开发')), ('客户机床更有效率', WT('c3d', '更有效率')), ('客户多赚钱', WT('c3d', '让客户赚到')),
                 ('伊斯卡赚钱', WT('c3d', '伊斯卡赚钱'))]
        for j, (s_, ts) in enumerate(steps):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk <= 0: continue
            y = 950 + j * 118
            flow_box(cv, VW / 2, y + 10 * (1 - kk), s_, a * kk, col=GOLD if j == 3 else GOLD_D, w=520, h=84, size=34)
            if j: arrow(cv, (VW / 2, y - 118 + 44), (VW / 2, y - 44), a * kk, col=GOLD_L, th=3, head=10)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c3e：引语卡：配方
    t0, t1 = win2('c3e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        qcard(cv, 'qrecipe', t, S('c3e') - 0.2, t1, cy=1120, en=28, cn=38, a=a, typing=1.4)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c3f：两样东西：刀片本身（每条产品线几百种）；工程师（遍布主要制造业中心）
    t0, t1 = win2('c3f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_t_tools001', dict(focus=(0.5, 0.5))), ('c_i_iscar_hand', dict(focus=(0.22, 0.9), z=(1.25, 1.35), cap='伊斯卡的刀具（特芬，2011）')), ('c_i_tef_cnc2', dict(focus=(0.4, 0.45))),
                             ('c_i_iscar_insp', dict(focus=(0.5, 0.4)))], a,
             bounds=[WT('c3f', '每条产品线'), WT('c3f', '二是工程师'), WT('c3f', '配的是')])
        for j, (ttl, sub, ts, ts2) in enumerate([('刀片本身', '每条产品线几百种，为客户的效率而设计', WT('c3f', '一是刀片'), WT('c3f', '每条产品线')),
                                                 ('工程师', '遍布几乎每一个主要制造业中心', WT('c3f', '二是工程师'), WT('c3f', '销售网络'))]):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk <= 0: continue
            x = 300 + j * 480; y = 1110 + 20 * (1 - kk)
            cv.rrect(x - 215, y - 170, x + 215, y + 170, 18, (0.06, 0.06, 0.08), a * kk * 0.94)
            cv.rrect(x - 215, y - 170, x + 215, y + 170, 18, GOLD, a * kk * 0.9, fill=False, th=3, glow=0.1)
            cv.text(f'0{j + 1}', x, y - 110, 34, 'oswald', col=GOLD, a=a * kk)
            cv.text(ttl, x, y - 40, 50, 'serif_black', gold=True, a=a * kk)
            k2 = eo((t - ts2 + 0.1) / 0.45)
            for i, ln in enumerate(wrap_cn(sub, 'sans_med', 28, 360)):
                cv.text(ln, x, y + 40 + i * 42, 28, 'sans_med', col=CREAM, a=a * kk * k2)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c3g：两道关
    t0, t1 = win2('c3g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_t_lathe_tool', dict(focus=(0.5, 0.5)))], a)
        k = appear(t, 'c3g', '护城河')
        if k > 0: cv.text('算不算护城河？', VW / 2, 950, 44, 'serif_black', gold=True, a=a * k)
        two_gates(cv, t, a, [appear(t, 'c3g', '优势是不是'), appear(t, 'c3g', '对手能不能')], y=1170)
    # c3h：第一关：2009 年低谷；两家领先同行亏损，伊斯卡始终盈利
    t0, t1 = win2('c3h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_f_lehman', dict(focus=(0.5, 0.5))), ('c_i_tef_shop', dict(focus=(0.4, 0.5)))], a, bounds=[WT('c3h', '巴菲特写道')])
        k = appear(t, 'c3h', '第一关', lead=0.3)
        if k > 0: chip(cv, '第一关 · 优势是真的吗', VW / 2, 915, 28, a * k, col=GOLD)
        k1 = appear(t, 'c3h', '二零零九年')
        if k1 > 0: cv.text('2009 年 · 制造业一片低迷', VW / 2, 1000, 40, 'serif_black', col=CREAM, a=a * k1)
        rows = [('另外两家领先的小型刀具商', '大半年都在亏损', WT('c3h', '另外两家'), RED_X, 'no'),
                ('伊斯卡', '比 2008 年大幅下滑，但始终保持盈利', WT('c3h', '伊斯卡的业绩'), GOLD_L, 'ok')]
        for j, (nm, sub, ts, col, kind) in enumerate(rows):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk <= 0: continue
            y = 1130 + j * 140
            cv.rrect(110, y - 56, 970, y + 56, 14, (0.06, 0.06, 0.08), a * kk * 0.9)
            cv.rrect(110, y - 56, 970, y + 56, 14, col, a * kk * 0.7, fill=False, th=2)
            (tick if kind == 'ok' else cross)(cv, 165, y, 16, a * kk, col=col, th=5)
            cv.text(nm, 215, y - 18, 32, 'sans_bold', col=col, a=a * kk, anchor='l')
            k2 = appear(t, 'c3h', '大半年' if j == 0 else '伊斯卡的业绩', lead=-0.3)
            cv.text(sub, 215, y + 24, 26, 'sans_med', col=CREAM, a=a * kk * k2, anchor='l')
        source(cv, '资料：伯克希尔 2009 年致股东信', a, y=1462)
    # c3i：2010 利润 +159%；2011 独一无二
    t0, t1 = win2('c3i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_mach2', dict(focus=(0.5, 0.45), cap='伊斯卡特芬厂区里的设备（2011）')), ('c_g_taegutec', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c3i', '二零一一年')])
        T = WT('c3i', '百分之一百五十九')
        ko, kn = swap(t, WT('c3i', '二零一一年'))
        if ko > 0:
            k = appear(t, 'c3i', '二零一零年', lead=0.3)
            if k > 0: chip(cv, '2010 年 · 利润增长', VW / 2, 950, 30, a * k * ko, col=GOLD)
            if t > T - 0.1:
                c = counter(0, 159, t, T - 0.1, 0.9, lambda v: f'+{v:.0f}%')
                cv.text(c, VW / 2, 1110, 150, 'oswald', gold=True, a=a * ko * eo((t - T + 0.1) / 0.3), glow=0.3, shadow=0.8)
            k2 = appear(t, 'c3i', '巴菲特说')
            if k2 > 0: cv.text('远远好过它的主要对手', VW / 2, 1270, 38, 'sans_bold', col=CREAM, a=a * k2 * ko)
        if kn > 0:
            chip(cv, '2011 年 · 巴菲特', VW / 2, 950, 30, a * kn, col=GOLD)
            cv.text('销售增长和整体表现', VW / 2, 1080, 44, 'serif_black', col=CREAM, a=a * kn * appear(t, 'c3i', '销售增长'))
            cv.text('在行业里独一无二', VW / 2, 1190, 60, 'serif_black', gold=True, a=a * kn * appear(t, 'c3i', '独一无二', lead=0.4), glow=0.25)
        source(cv, '资料：伯克希尔 2010、2011 年致股东信', a, y=1462)
    # c3j：第二关：几百家厂商，不缺跨国公司，机床原料都买得到；同一场低谷里，对比
    t0, t1 = win2('c3j')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_imtex', 'v_kunsan_lathe', ('c_t_tungsten', dict(focus=(0.5, 0.5))),
                             ('c_i_iscar_mach', dict(focus=(0.3, 0.45), cap='伊斯卡在特芬的厂区（2011）'))], a,
             bounds=[WT('c3j', '机床和原料'), WT('c3j', '在市场上'), WT('c3j', '可在同一场')])
        k = appear(t, 'c3j', '第二关', lead=0.3)
        if k > 0: chip(cv, '第二关 · 对手学得来吗', VW / 2, 915, 28, a * k, col=GOLD)
        ko, kn = swap(t, WT('c3j', '可在同一场'))
        if ko > 0:
            kd = appear(t, 'c3j', '几百家')
            if kd > 0:                                     # 几百家厂商：点阵
                rng = np.random.default_rng(7)
                pts = rng.uniform((130, 990), (950, 1200), (220, 2))
                n = int(220 * min(1, kd))
                cv.splat(pts[:n, 0].astype(np.float32), pts[:n, 1].astype(np.float32), C(150, 140, 120), a * ko * 0.8, glow=0.2)
                cv.text('几百家厂商', VW / 2, 1250, 40, 'serif_black', col=CREAM, a=a * ko * kd)
            tags_row(cv, t, a * ko, [('不缺跨国公司', WT('c3j', '不缺'), GOLD), ('机床买得到', WT('c3j', '机床'), GOLD),
                                     ('原料买得到', WT('c3j', '原料'), GOLD)], 1340, size=28)
        if kn > 0:
            cv.text('同一场低谷里', VW / 2, 990, 36, 'sans_med', col=CREAM, a=a * kn)
            rows = [('有的领先同行', '在亏损', WT('c3j', '有的领先'), RED_X), ('伊斯卡', '照样赚钱', WT('c3j', '伊斯卡照样'), GOLD_L),
                    ('复苏的时候', '它也跑在前面', WT('c3j', '复苏的时候'), GOLD_L)]
            for j, (nm, sub, ts, col) in enumerate(rows):
                kk = eo((t - ts + 0.1) / 0.45)
                if kk <= 0: continue
                y = 1090 + j * 100
                cv.text(nm, 470, y, 36, 'sans_bold', col=col, a=a * kn * kk, anchor='r')
                cv.text(sub, 520, y, 36, 'sans_med', col=CREAM, a=a * kn * kk, anchor='l')
        source(cv, '资料：伯克希尔 2009–2011 年致股东信', a, y=1462)
    # c3k：引语卡：魔法来自人
    t0, t1 = win2('c3k')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_lathe2', dict(focus=(0.6, 0.45), cap='斯特夫·韦特海默在特芬（2011）'))], a)
        k = appear(t, 'c3k', '差别在哪', lead=0.3)
        if k > 0: cv.text('差别在哪？', VW / 2, QL_Y, 32, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qmagic', t, WT('c3k', '这门生意') - 0.3, t1, cy=1130, en=30, cn=40, a=a, typing=1.2)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c3l：研发 + 工程师队伍：几十年攒起来，砸钱不能马上复制
    t0, t1 = win2('c3l')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_t_vhm', dict(focus=(0.5, 0.5))), ('c_i_tef_cnc2', dict(focus=(0.3, 0.5)))], a, bounds=[WT('c3l', '遍布各地')])
        rows = [('几百种刀片背后的研发', WT('c3l', '几百种')), ('遍布各地的工程师队伍', WT('c3l', '遍布各地'))]
        for j, (s_, ts) in enumerate(rows):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk > 0: flow_box(cv, VW / 2, 960 + j * 120, s_, a * kk, w=640, h=88, size=34)
        k = appear(t, 'c3l', '几十年')
        if k > 0:
            cv.text('几十年', 340, 1240, 64, 'serif_black', gold=True, a=a * k, glow=0.2)
            cv.text('一点点攒起来', 340, 1320, 30, 'sans_med', col=CREAM, a=a * k)
        k2 = appear(t, 'c3l', '不是对手')
        if k2 > 0:
            cv.text('砸钱', 740, 1240, 64, 'serif_black', col=GREY, a=a * k2)
            cross(cv, 740, 1240, 56, a * k2, th=6)
            cv.text('不能马上复制', 740, 1320, 30, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 2013、2025 年年报', a, y=1462)
    # c3m：不是天生的垄断 ✗ / 要不断加固的优势 ✓
    t0, t1 = win2('c3m')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_nicer', 'v_nicer_mill', ('c_i_tef_cnc', dict(focus=(0.35, 0.5), cap='特芬的数控加工车间（2011）'))], a, bounds=[WT('c3m', '而是一种'), WT('c3m', '靠一代代')])
        check_rows(cv, t, a, [('天生的垄断', WT('c3m', '不是天生'), 'no'), ('要不断加固的优势', WT('c3m', '而是一种'), 'ok')], y0=990, dy=110, size=44, x0=200)
        k = appear(t, 'c3m', '一代代')
        if k > 0: cv.text('一代代经理人 · 持续开发新刀具 · 一年年守住', VW / 2, 1300, 30, 'sans_med', col=GOLD_L, a=a * k)


# ======================================================================== 第四章：战火与危机
def shot_ch4(cv, t):
    # c4a：回到 2006 年夏天，战争刚打响
    t0, t1 = win2('c4a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_w_ks_bldg', dict(focus=(0.5, 0.5)))], a)
        k = appear(t, 'c4a', '二零零六年夏天', lead=0.3)
        if k > 0: big_num(cv, t, WT('c4a', '二零零六年夏天'), '2006 · 夏', 1080, size=110, a=a, sub='战争刚打响的那几天')
        source(cv, '资料：ISRAEL21c（2006）', a, y=1462)
    # c4b：7 月 17 日，哈帕兹对《环球报》
    t0, t1 = win2('c4b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_w_haifa_car', dict(focus=(0.5, 0.5))), ('c_i_iscar_mach', dict(focus=(0.25, 0.45), cap='伊斯卡在特芬的厂区（2011）'))], a,
             bounds=[WT('c4b', '原则上')])
        k = appear(t, 'c4b', '七月十七日', lead=0.3)
        if k > 0: chip(cv, '2006 年 7 月 17 日 · 以色列《环球报》', VW / 2, 925, 28, a * k, col=GOLD)
        k1 = appear(t, 'c4b', '哈帕兹')
        if k1 > 0: cv.text('伊斯卡 CEO 雅各布·哈帕兹', VW / 2, 1000, 32, 'sans_bold', col=CREAM, a=a * k1)
        kq = appear(t, 'c4b', '原则上')
        if kq > 0:
            lines = ['“原则上，我们在全世界的布局，', '就是为了即使以色列或别处的生产', '不得不停下来，', '客户也感觉不到变化。”']
            ts = [WT('c4b', '原则上'), WT('c4b', '就是为了'), WT('c4b', '不得不'), WT('c4b', '客户也')]
            for j, (ln, tt) in enumerate(zip(lines, ts)):
                kk = eo((t - tt + 0.1) / 0.45)
                if kk > 0: cv.text(ln, VW / 2, 1100 + j * 66, 38 if j < 3 else 44, 'serif_black', col=GOLD_L if j == 3 else CREAM, a=a * kk)
        source(cv, '资料：Globes（2006-07-17）', a, y=1462)
    # c4c：8 月 14 日停火；9 月巴菲特、芒格和五位同事飞到以色列；第一次去以色列
    t0, t1 = win2('c4c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_w_ks_after', dict(focus=(0.5, 0.5))), ('c_g_galilee', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c4c', '九月')])
        tline(cv, t, a, [('08-14', '停火', WT('c4c', '八月十四日') - 0.2, GOLD_L), ('09', '巴菲特、芒格\n和五位同事\n飞到以色列', WT('c4c', '九月') - 0.2, GOLD_L)],
              y=1010, x0=150, x1=930)
        k = appear(t, 'c4c', '这是巴菲特第一次', lead=0.2)
        if k > 0: chip(cv, '巴菲特第一次去以色列', VW / 2, 1340, 32, a * k, col=GOLD_L)
        source(cv, '资料：伯克希尔 2006 年致股东信；ISRAEL21c（2006）', a, y=1462)
    # c4d：两句话（巴菲特、芒格）
    t0, t1 = win2('c4d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35))), ('c_munger', dict(focus=(0.5, 0.35)))], a, bounds=[WT('c4d', '芒格说')])
        k = appear(t, 'c4d', '访问特芬', lead=0.3)
        if k > 0: chip(cv, '2006 年 9 月 · 访问特芬', VW / 2, 925, 28, a * k, col=GOLD)
        kb = appear(t, 'c4d', '巴菲特说')
        if kb > 0:
            cv.text('巴菲特', 160, 1030, 30, 'sans_bold', col=GOLD, a=a * kb, anchor='l')
            for i, ln in enumerate(['“这是我这辈子见过的', '最令人印象深刻的企业之一。”']):
                cv.text(ln, 160, 1090 + i * 58, 40, 'serif_black', col=CREAM, a=a * kb, anchor='l')
        km = appear(t, 'c4d', '芒格说')
        if km > 0:
            cv.text('芒格', 160, 1245, 30, 'sans_bold', col=GOLD, a=a * km, anchor='l')
            cv.text('“这是世界上伟大的公司之一。”', 160, 1305, 40, 'serif_black', col=CREAM, a=a * km, anchor='l')
        source(cv, '资料：路透（2006-09-18）；ISRAEL21c（2006-09-25）', a, y=1462)
    # c4e：引语卡：从没这么佩服过；头脑和干劲
    t0, t1 = win2('c4e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_lobby', dict(focus=(0.4, 0.45), cap='斯特夫·韦特海默（左）在特芬（2011）'))], a)
        k = appear(t, 'c4e', '回去后', lead=0.3)
        if k > 0: cv.text('回去后，他在股东信里写道', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qimpressed', t, WT('c4e', '我们每一个人') - 0.4, t1, cy=1140, en=26, cn=34, a=a, typing=1.6)
        source(cv, '资料：伯克希尔 2006 年致股东信', a, y=1462)
    # c4f：扩张：2007 秋大邱；年底大连
    t0, t1 = win2('c4f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_g_daegu', dict(focus=(0.5, 0.5))), ('c_g_taegutec', dict(focus=(0.5, 0.5))), ('c_g_dalian', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c4f', '韩国大邱'), WT('c4f', '那年年底')])
        I = GEO['israel']; kd, kl = appear(t, 'c4f', '韩国大邱'), appear(t, 'c4f', '中国大连')
        world_flat(cv, t, a * eo((t - S('c4f') + 0.2) / 0.5), x0=60, y0=930, w=960, h=380, lon=(20, 150), lat=(10, 55),
                   sites=[(I[0], I[1], '以色列', 1.0, GOLD_L, 'b'), (*GEO['daegu'], '大邱', kd, GOLD_L, 'r'), (*GEO['dalian'], '大连', kl, GOLD_L, 'b')],
                   arcs=[(I, GEO['daegu'], kd, None), (I, GEO['dalian'], kl, None)], step=1.0)
        k1 = appear(t, 'c4f', '二零零七年秋天')
        if k1 > 0: chip(cv, '2007 年秋 · 巴菲特到访大邱', 300, 1360, 26, a * k1, col=GOLD)
        k2 = appear(t, 'c4f', '那年年底')
        if k2 > 0: chip(cv, '2007 年底 · 大连新厂', 790, 1360, 26, a * k2, col=GOLD)
        source(cv, '资料：伯克希尔 2007 年致股东信；CNBC（2007）', a, y=1462)
    # c4g：钨产自中国；运到以色列变成值钱的东西 → 头脑搬到钨的身边
    t0, t1 = win2('c4g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_t_wolf_cn', dict(focus=(0.45, 0.4))), ('c_i_tef_cnc', dict(focus=(0.4, 0.5), cap='特芬的数控加工车间（2011）')), ('c_g_dalian2', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c4g', '几十年来'), WT('c4g', '现在')])
        X = lambda lo: 120 + (lo - 30) / (125 - 30) * 840
        kc = appear(t, 'c4g', '产自中国')
        if kc > 0:
            cv.glow_dot((X(112), 1040), 14, GOLD_L, a * kc); cv.text('中国 · 钨', X(112), 990, 32, 'sans_bold', col=GOLD_L, a=a * kc)
            cv.glow_dot((X(35), 1040), 14, GOLD_L, a * kc); cv.text('以色列', X(35), 990, 32, 'sans_bold', col=GOLD_L, a=a * kc)
        ko, kn = swap(t, WT('c4g', '现在'))
        k1 = appear(t, 'c4g', '运到以色列')
        if k1 > 0 and ko > 0:
            u = eexp(k1); xa, xb = X(112), X(35)
            cv.line((xa, 1040), (xa + (xb - xa) * u, 1040), GOLD, a * ko * 0.9, 3)
            arrow(cv, (xa + (xb - xa) * u + 20, 1040), (xa + (xb - xa) * u, 1040), a * ko * k1, col=GOLD_L, th=3, head=12)
            k2 = appear(t, 'c4g', '用头脑')
            if k2 > 0:
                cv.text('用头脑，变成值钱得多的东西', VW / 2, 1170, 38, 'serif_black', col=CREAM, a=a * ko * k2)
        if kn > 0:
            cv.text('现在', VW / 2, 1140, 30, 'sans_med', col=CREAM, a=a * kn)
            cv.text('把头脑搬到了钨的身边', VW / 2, 1230, 54, 'serif_black', gold=True, a=a * kn * appear(t, 'c4g', '把头脑'), glow=0.2)
            cv.text('大连', X(112), 1090, 30, 'sans_bold', col=GOLD_L, a=a * kn * appear(t, 'c4g', '把头脑'))
        source(cv, '资料：伯克希尔 2007 年致股东信', a, y=1462)
    # c4h：2008 年 11 月，全球经济崩塌；买下泰珂洛
    t0, t1 = win2('c4h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_f_lehman_ts', dict(focus=(0.5, 0.5))), ('c_g_tungaloy', dict(focus=(0.5, 0.5), cap='泰珂洛总部，日本福岛县磐城（2011）'))], a,
             bounds=[WT('c4h', '伊斯卡却')])
        k = appear(t, 'c4h', '二零零八年十一月', lead=0.3)
        if k > 0: chip(cv, '2008 年 11 月', VW / 2, 925, 30, a * k, col=GOLD)
        ko, kn = swap(t, WT('c4h', '伊斯卡却'))
        k1 = appear(t, 'c4h', '二零零八年十一月', lead=-0.5)
        if k1 > 0 and ko > 0:
            pts = [(140 + j * 40, 980 + 60 * math.sin(j * 0.8) * 0.2 + max(0, j - 10) ** 1.5 * 7) for j in range(21)]
            n = max(2, int(21 * min(1, eexp(k1 * 1.2))))
            cv.poly(pts[:n], RED_X, a * ko, 4)
            cv.text('全球经济正在崩塌', VW / 2, 1300, 44, 'serif_black', col=CREAM, a=a * ko * k1)
        if kn > 0:
            cv.text('伊斯卡却在这时出手', VW / 2, 1030, 40, 'serif_black', col=CREAM, a=a * kn)
            node(cv, VW / 2, 1190, '泰珂洛', a * kn * appear(t, 'c4h', '买下了'), sub='日本的刀具大厂', size=50, w=420)
        source(cv, '资料：伯克希尔 2008 年致股东信', a, y=1462)
    # c4i：引语卡：什么都挡不住伊斯卡
    t0, t1 = win2('c4i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_show', dict(focus=(0.5, 0.4), cap='伊斯卡特芬厂区（2011）'))], a)
        qcard(cv, 'qnothing', t, WT('c4i', '什么都挡不住') - 0.2, t1, cy=1100, en=32, cn=44, a=a, typing=1.0)
        tags_row(cv, t, a, [('战争', WT('c4i', '战争'), RED_X), ('衰退', WT('c4i', '衰退'), RED_X), ('竞争对手', WT('c4i', '竞争对手'), RED_X)], 1368, size=30)
        source(cv, '资料：伯克希尔 2009 年致股东信', a, y=1462)
    # c4j：2011 年 3 月海啸；泰珂洛损失惨重；销售额仍创新高；11 月巴菲特去磐城
    t0, t1 = win2('c4j')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_noaa_ts', ('c_g_iwaki_ts', dict(focus=(0.5, 0.5))), ('c_g_tungaloy', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c4j', '泰珂洛损失'), WT('c4j', '可这一年')])
        k = appear(t, 'c4j', '二零一一年三月', lead=0.3)
        if k > 0: chip(cv, '2011 年 3 月 · 东日本大地震海啸', VW / 2, 925, 28, a * k, col=RED_X)
        rows = [('泰珂洛损失惨重', WT('c4j', '泰珂洛损失'), RED_X), ('这一年销售额仍创新高', WT('c4j', '可这一年'), GOLD_L),
                ('11 月 · 巴菲特到访磐城工厂', WT('c4j', '那年十一月'), CREAM)]
        for j, (s_, ts, col) in enumerate(rows):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk > 0: cv.text(s_, VW / 2, 1040 + j * 110 + 10 * (1 - kk), 44 if j == 1 else 36, 'serif_black' if j == 1 else 'sans_bold', col=col, a=a * kk,
                               glow=0.2 if j == 1 else 0)
        source(cv, '资料：伯克希尔 2011 年致股东信；NOAA', a, y=1462)


# ======================================================================== 第五章：这笔账
def shot_ch5(cv, t):
    # c5a：买对了吗？不单独公布利润；三笔账
    t0, t1 = win2('c5a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bh2025', dict(focus=(0.5, 0.5)))], a)
        big_q(cv, t, '40 亿美元，买对了吗？', 980, S('c5a'), 52, a)
        k = appear(t, 'c5a', '不单独公布')
        if k > 0: cv.text('伯克希尔不单独公布伊斯卡的利润金额', VW / 2, 1090, 30, 'sans_med', col=GREY, a=a * k)
        k2 = appear(t, 'c5a', '三笔账')
        if k2 > 0:
            for j in range(3):
                kk = eo((t - WT('c5a', '三笔账') + 0.1 - j * 0.15) / 0.45)
                node(cv, 220 + j * 320, 1240, f'第{"一二三"[j]}笔', a * kk, size=38, w=250)
    # c5b：五大引擎
    t0, t1 = win2('c5b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bnsf_coal', dict(focus=(0.5, 0.5))), ('c_i_tef_cnc', dict(focus=(0.5, 0.5))), ('c_brk2015', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c5b', 'B N S F'), WT('c5b', '此后几年')])
        k = appear(t, 'c5b', '第一笔', lead=0.3)
        if k > 0: chip(cv, '第一笔 · 2011 年', VW / 2, 925, 28, a * k, col=GOLD)
        five = [('伊斯卡', WT('c5b', '伊斯卡和')), ('BNSF 铁路', WT('c5b', 'B N S F')), ('中美能源', WT('c5b', '中美能源')),
                ('路博润', WT('c5b', '路博润')), ('马蒙', WT('c5b', '马蒙'))]
        for j, (nm, ts) in enumerate(five):
            kk = eo((t - ts + 0.1) / 0.45)
            if kk <= 0: continue
            x = 140 + j * 200; y = 1150 + 16 * (1 - kk)          # 五家并列（伯克希尔没有逐家公布利润，不画高低）
            cv.rrect(x - 88, y - 70, x + 88, y + 70, 14, (0.07, 0.07, 0.09), a * kk * 0.92)
            cv.rrect(x - 88, y - 70, x + 88, y + 70, 14, GOLD if j == 0 else GOLD_D, a * kk * (0.95 if j == 0 else 0.6), fill=False, th=3 if j == 0 else 2,
                     glow=0.12 if j == 0 else 0)
            for i, ln in enumerate(nm.split(' ')):
                cv.text(ln, x, y + (i - (len(nm.split(' ')) - 1) / 2) * 40, 30, 'sans_bold', col=GOLD_L if j == 0 else CREAM, a=a * kk)
        k2 = appear(t, 'c5b', '除保险以外')
        if k2 > 0: cv.text('除保险以外最赚钱的五家 · 利润都创新高', VW / 2, 1000, 30, 'sans_med', col=CREAM, a=a * k2)
        k3 = appear(t, 'c5b', '五大引擎')
        if k3 > 0: chip(cv, '“五大引擎”', VW / 2, 1360, 34, a * k3, col=GOLD_L)
        source(cv, '资料：伯克希尔 2011 年致股东信', a, y=1462)
    # c5c：卖出期权；2013 年行使，作价 20.5 亿美元
    t0, t1 = win2('c5c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_lathe', dict(focus=(0.6, 0.45), cap='斯特夫·韦特海默在特芬（2011）')), ('c_bh2025_stage', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c5c', '二零一三年')])
        k = appear(t, 'c5c', '第二笔', lead=0.3)
        if k > 0: chip(cv, '第二笔 · 卖出期权', VW / 2, 925, 28, a * k, col=GOLD)
        k1 = appear(t, 'c5c', '韦特海默家族')
        if k1 > 0:
            node(cv, 270, 1080, '韦特海默家族', a * k1, sub='手里 20%', size=34, w=330)
            node(cv, 810, 1080, '伯克希尔', a * k1, sub='手里 80%', size=34, w=330)
            k2 = appear(t, 'c5c', '可以要求')
            if k2 > 0:
                arrow(cv, (450, 1080), (630, 1080), a * k2, col=GOLD_L, th=3, head=12)
                cv.text('可以要求买下', 540, 1040, 24, 'sans_med', col=GOLD_L, a=a * k2)
        k3 = appear(t, 'c5c', '二零一三年')
        if k3 > 0: cv.text('2013 年 · 家族行使期权', VW / 2, 1220, 32, 'sans_bold', col=CREAM, a=a * k3)
        money(cv, t, WT('c5c', '二十点五亿'), '$20.5 亿', VW / 2, 1320, 72, a, sub='买下剩下的两成')
        source(cv, '资料：伯克希尔 2013 年致股东信、年报', a, y=1462)
    # c5d：推算整体约 102.5 亿美元；约为 2006 年 50 亿的两倍；七年翻一番
    t0, t1 = win2('c5d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_museum', dict(focus=(0.5, 0.5), cap='特芬工业园（伊斯卡总部所在）'))], a)
        T = WT('c5d', '一百零二点五亿')
        k0 = appear(t, 'c5d', '按这个价钱', lead=0.3)
        if k0 > 0: cv.text('20.5 亿 ÷ 20% ≈ 102.5 亿', VW / 2, 930, 32, 'sans_med', col=CREAM, a=a * k0)
        hbar(cv, t, [('2006 年', 50, WT('c5d', '二零零六年') - 0.2, GOLD * 0.6), ('2013 年', 102.5, T - 0.1, GOLD)], a, x0=260, x1=820, y0=1060, dy=130,
             vmax=102.5, fmt=lambda v: f'${v:g} 亿', size=44, lab=32, hl=1)
        k2 = appear(t, 'c5d', '七年')
        if k2 > 0: cv.text('七年，翻了一番', VW / 2, 1330, 54, 'serif_black', gold=True, a=a * k2, glow=0.25)
        note(cv, '整体估值为本片按期权作价推算', 1395, a * k0, size=22)
        source(cv, '资料：伯克希尔 2006、2013 年致股东信；Globes（2013）', a, y=1462)
    # c5e：引语卡：IMC 增长非常可观
    t0, t1 = win2('c5e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'c5e', '巴菲特说', lead=0.3)
        if k > 0: cv.text('巴菲特 · 2013 年 5 月 1 日的声明', VW / 2, QL_Y, 30, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qgrowth', t, WT('c5e', '从我们') - 0.4, t1, cy=1150, en=26, cn=34, a=a, typing=1.4)
        source(cv, '资料：伯克希尔声明（2013-05-01，路透报道）', a, y=1462)
    # c5f：2005 年 >10 亿 → 2025 年约 41 亿；14,000+ 员工；11 个国家
    t0, t1 = win2('c5f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_show', dict(focus=(0.5, 0.4))), ('c_g_tungaloy', dict(focus=(0.5, 0.5))), ('c_g_taegutec', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c5f', '员工'), WT('c5f', '这里面')])
        k = appear(t, 'c5f', '第三笔', lead=0.3)
        if k > 0: chip(cv, '第三笔 · 规模', VW / 2, 925, 28, a * k, col=GOLD)
        vbars(cv, t, [('2005 年 · 伊斯卡销售额', 10, WT('c5f', '十亿美元') - 0.2, GOLD * 0.6, '据报道，超过'),
                      ('2025 年 · IMC 收入', 41, WT('c5f', '四十一亿') - 0.2, GOLD, '约')], a, x0=200, x1=880, base=1280, hmax=200,
              fmt=lambda v: f'${v:.0f} 亿', size=40, lab=26)
        tags_row(cv, t, a, [('员工 14,000+', WT('c5f', '员工'), GOLD_L), ('主要工厂在 11 个国家', WT('c5f', '十一个国家'), GOLD_L)], 1370, size=28)
        source(cv, '资料：Globes（2006-05-07）；伯克希尔 2025 年年报', a, y=1462)
    # c5g：2025 年报：很大一部分在以色列制造；冲突没有造成重大影响
    t0, t1 = win2('c5g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_park2', dict(focus=(0.5, 0.45)))], a)
        doc_page(cv, t, S('c5g') - 0.3, t1, 'BERKSHIRE HATHAWAY · 2025 ANNUAL REPORT',
                 ['IMC 很大一部分产品', '在以色列制造；', '地区冲突没有对它在以色列的运营', '造成重大影响。'], cy=1140, w=900, size=36,
                 hl='没有对它在以色列的运营', hl_t=WT('c5g', '没有对'), a=a, font='serif_semi')
        source(cv, '资料：伯克希尔 2025 年年报', a, y=1462)


# ======================================================================== 第六章：为什么是它
def shot_ch6(cv, t):
    # c6a：回到开头的问题
    t0, t1 = win2('c6a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_view', dict(focus=(0.5, 0.6), cap='从特芬远眺加利利山区（2011）'))], a)
        envelope(cv, VW / 2, 1010, 1.4, a * appear(t, 'c6a', '回到开头'), rot=-0.05)
        big_q(cv, t, '为什么选了伊斯卡？', 1220, WT('c6a', '为什么选了') - 0.3, 60, a)
    # c6b–c6d：三个理由（编号清单）
    t0, t1 = S('c6b') - 0.45, win2('c6d')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_iscar_hand', dict(focus=(0.22, 0.9), z=(1.25, 1.35), cap='伊斯卡的刀具（特芬，2011）')), ('c_p_eitan', dict(cap='埃坦·韦特海默')),
                             ('c_bh2025', dict(focus=(0.5, 0.5)))], a, bounds=[S('c6c'), S('c6d')])
        rows = [('生意看得懂', '小刀片用完就换；让客户的机床多干活、多赚钱'), ('人靠得住', '埃坦、雅各布、丹尼：三位经理人'),
                ('卖家挑中了伯克希尔', '找一个长久的归宿；好企业不卖，原班人马接着经营')]
        ts = [S('c6b'), S('c6c'), S('c6d')]
        cur = 0 if t < ts[1] else (1 if t < ts[2] else 2)
        item_list(cv, t, a, rows, [eo((t - x + 0.1) / 0.45) for x in ts], cur, y0=990, dy=140)
        kq = eo((t - WT('c6c', '三冠王') + 0.2) / 0.45) * (1 - eo((t - S('c6d') + 0.4) / 0.4))
        if kq > 0: chip(cv, '“就像赢了赛马的三冠王”', VW / 2, 1385, 30, a * kq, col=GOLD_L)
        source(cv, '资料：伯克希尔 2006、2008 年致股东信', a, y=1462)
    # c6e：2013 年，埃坦：只要巴菲特在世，伊斯卡不离开以色列；斯特夫的梦想
    t0, t1 = win2('c6e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_p_eitan', dict(cap='埃坦·韦特海默')), ('c_p_stef11', dict(focus=(0.86, 0.42), z=(1.45, 1.55), cap='斯特夫·韦特海默（右二）')), ('c_i_tef_shop', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('c6e', '这正是'), WT('c6e', '一家在以色列')])
        k = appear(t, 'c6e', '二零一三年', lead=0.3)
        if k > 0: chip(cv, '2013 年 · 埃坦', VW / 2, 925, 28, a * k, col=GOLD)
        ko, kn = swap(t, WT('c6e', '这正是'))
        k1 = appear(t, 'c6e', '巴菲特承诺')
        if k1 > 0 and ko > 0:
            cv.text('巴菲特承诺：只要他在世，', VW / 2, 1080, 40, 'serif_black', col=CREAM, a=a * k1 * ko)
            cv.text('伊斯卡就不会离开以色列', VW / 2, 1160, 48, 'serif_black', gold=True, a=a * ko * appear(t, 'c6e', '只要他在世'), glow=0.2)
        if kn > 0:
            cv.text('斯特夫一直的梦想', VW / 2, 1020, 32, 'sans_med', col=CREAM, a=a * kn)
            tags_row(cv, t, a * kn, [('在以色列制造', WT('c6e', '在以色列制造'), GOLD), ('在以色列成长', WT('c6e', '在以色列成长'), GOLD),
                                     ('为以色列创造就业', WT('c6e', '为以色列'), GOLD)], 1140, size=30)
        source(cv, '资料：Globes（2013-05-01）', a, y=1462)
    # c6f：三人去世（人像一排，按年份变灰）
    t0, t1 = win2('c6f')
    a = A(t, t0, t1)
    if a > 0:
        ppl = [('c_p_eitan', '埃坦', '写信的人 · 2022 年去世', WT('c6f', '写信的埃坦')), ('c_p_stef_k' if M.have('c_p_stef_k') else 'c_p_stef77', '斯特夫', '创始人 · 2025 年去世', WT('c6f', '创始人斯特夫')),
               ('c_buffett_2010', '巴菲特', '读信的人 · 2026 年去世', WT('c6f', '读信的巴菲特'))]
        with WIN(cv):
            for j, (nm, cap, sub, ts) in enumerate(ppl):
                kk = eo((t - ts + 0.1) / 0.6)
                if kk > 0: portrait_card(cv, nm, 220 + j * 320, 520, 260, 340, a * kk, gray=0.85)
        for j, (nm, cap, sub, ts) in enumerate(ppl):
            kk = eo((t - ts + 0.1) / 0.6)
            if kk <= 0: continue
            cv.text(cap, 220 + j * 320, 980, 40, 'serif_black', col=CREAM, a=a * kk)
            for i, ln in enumerate(sub.split(' · ')):
                cv.text(ln, 220 + j * 320, 1050 + i * 46, 26, 'sans_med', col=GOLD_L if i else GREY, a=a * kk)
        k = appear(t, 'c6f', '终年七十岁')
        if k > 0: cv.text('70 岁', 220, 1180, 30, 'sans_bold', col=CREAM, a=a * k)
        k = appear(t, 'c6f', '终年九十八岁')
        if k > 0: cv.text('98 岁', 540, 1180, 30, 'sans_bold', col=CREAM, a=a * k)
        k = appear(t, 'c6f', '十二月一日')
        if k > 0: cv.text('2026-12-01', 860, 1180, 30, 'oswald', col=CREAM, a=a * k)
        source(cv, '资料：《以色列时报》（2022）；Globes（2025）；伯克希尔公告（2026）', a, y=1462)
    # c6g：如今，总部仍在特芬
    t0, t1 = win2('c6g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_park', dict(focus=(0.5, 0.5))), ('c_g_galilee', dict(focus=(0.5, 0.5)))], a, bounds=[WT('c6g', '加利利山区')])
        k = appear(t, 'c6g', '如今')
        if k > 0:
            cv.text('如今', VW / 2, 1020, 34, 'sans_med', col=CREAM, a=a * k)
            cv.text('伊斯卡的总部，仍在特芬', VW / 2, 1120, 52, 'serif_black', gold=True, a=a * appear(t, 'c6g', '仍在'), glow=0.2)
        source(cv, '资料：伯克希尔 2025 年年报；维基百科（伊斯卡）', a, y=1462)


# ======================================================================== 第七章：带走什么 + 下期预告
def shot_ch7(cv, t):
    # c7a–c7d：三件事
    t0, t1 = S('c7a') - 0.45, win2('c7d')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_inserts', dict(focus=(0.5, 0.5))), ('c_i_iscar_insp', dict(focus=(0.5, 0.45))), ('c_buffett_ku', dict(focus=(0.5, 0.35))),
                             ('c_west_omaha', dict(focus=(0.5, 0.5)))], a, bounds=[S('c7b'), S('c7c'), S('c7d')])
        rows = [('帮客户多赚钱', '客户才会一直回来买'), ('买公司就是选人', '最看重经理人值不值得托付'), ('跨出熟悉的领域，先补课', '先把税务和司法管辖弄清楚，再出手')]
        ts = [S('c7b'), S('c7c'), S('c7d')]
        cur = 0 if t < ts[1] else (1 if t < ts[2] else 2)
        k0 = appear(t, 'c7a', '三件事')
        if k0 > 0: cv.text('带走三件事', VW / 2, 920, 34, 'sans_med', col=CREAM, a=a * k0)
        item_list(cv, t, a, rows, [eo((t - x + 0.1) / 0.45) for x in ts], cur, y0=1030, dy=140)
    # c7e：一封陌生人的来信 → 40 亿美元的交易
    t0, t1 = win2('c7e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_kiewit', dict(focus=(0.5, 0.4)))], a)
        ke = appear(t, 'c7e', '一封陌生人')
        envelope(cv, 300, 1050, 1.4, a * ke, rot=-0.05)
        if ke > 0: arrow(cv, (420, 1050), (600, 1050), a * appear(t, 'c7e', '换来'), col=GOLD_L, th=3, head=12)
        money(cv, t, WT('c7e', '四十亿'), '$40 亿', 790, 1060, 80, a, sub='一笔交易')
        tags_row(cv, t, a, [('写信人的公司够好', WT('c7e', '写信人'), GOLD), ('收信人几十年攒下的信誉', WT('c7e', '收信人'), GOLD_L)], 1270, size=30)
    # p1–p3：下期预告
    t0, t1 = S('p1') - 0.45, CH['end'][0] + 0.4
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_i_tef_park2', dict(focus=(0.5, 0.45))), ('doc_proposal1', dict(fit='contain')), ('c_nfm_kc', dict(focus=(0.5, 0.5)))], a,
             bounds=[WT('p1', '还有一家'), S('p3')])
        k1 = appear(t, 'p1', '主人自己')
        ko, kn = swap(t, S('p2'))
        if k1 > 0 and ko > 0:
            cv.text('伊斯卡：主人自己找上门', VW / 2, 1020, 40, 'serif_black', col=CREAM, a=a * k1 * ko)
            cv.text('还有一家：巴菲特自己走进店里', VW / 2, 1130, 40, 'serif_black', gold=True, a=a * ko * appear(t, 'p1', '还有一家'))
        ko2, kn2 = swap(t, S('p3'))
        if kn > 0 and ko2 > 0:
            chip(cv, '1983 年 8 月 30 日 · 他的生日', VW / 2, 960, 30, a * kn * ko2, col=GOLD)
            cv.text('一页多的收购提议书', VW / 2, 1070, 44, 'serif_black', col=CREAM, a=a * kn * ko2 * appear(t, 'p2', '一页多'))
            tags_row(cv, t, a * kn * ko2, [('没有审计', WT('p2', '没有审计'), RED_X), ('没有盘点存货', WT('p2', '也没有盘点'), RED_X)], 1200, size=32)
        if kn2 > 0:
            cv.text(END_L, VW / 2, END_Y, END_SZ, 'serif_black', gold=True, a=a * kn2, glow=0.2)
            cv.text('宁可和灰熊摔跤，', VW / 2, 1290 if HZ else 1170, 40, 'serif_black', col=CREAM, a=a * kn2 * appear(t, 'p3', '宁可'))
            cv.text('也不愿和她的家族竞争？', VW / 2, 1360 if HZ else 1240, 40, 'serif_black', col=CREAM, a=a * kn2 * appear(t, 'p3', '也不愿'))
