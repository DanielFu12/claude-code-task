"""第二季第三期《不喜欢它的位置——巴菲特与台积电》全部镜头（开场、片名、第一至七章、下期预告）。

版式（沿用前两期）：上方画窗（cy≈540，1000×560）放真实影像；下方 y 880–1420 放动画解读；y≈1462 出处；y≈1555 字幕。
素材：
  · 2026-12-06 用户反馈“素材对不上”后逐句重配（vseq），只用与旁白对应的画面，不再用 1960 年代仙童资料片和与本期无关的照片：
  · archive.org：纽约证券交易所资料片 ny_*；
  · 维基共享资源影像（src/fetch_commons2.py）：张忠谋（非凡新闻 2013）、魏哲家在熊本（首相官邸 2024）与白宫（2025）、意法半导体与 IBM 研究院的晶圆厂画面（署名标明是谁家的厂）；
  · 维基共享资源照片：伯克希尔股东会、美国证监会、日经总部、台湾证交所、台积电各厂区与研发中心、亚利桑那与熊本工厂、晶圆、无尘室、张忠谋、魏哲家、巴菲特、台湾卫星图、BNSF 列车、涡轮叶片等（assets/media/credits.json）；
  · 本系列成片片段 s1_apple、s1_japan，画面标「回顾 · 某期」；
  · 其余为 13F、年报、业绩会、新闻稿数据的图表与示意动画。世界地图是厂区位置示意；客户只写名字，不画任何公司的商标。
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
    """画窗里按顺序换几张与旁白对应的照片 / 影片（2026-12-06 用户反馈“素材对不上”后改用）。
    items：名称，或 (名称, 选项)。选项：w 时长权重；focus；z=(z0, z1) 推拉；pan；cap 说明；src 影片起点秒；fit='contain'。
    段与段真叠化（前一段不淡出，后一段压上来淡入）；署名小字先出后入，叠化时两行字不重叠。"""
    its = [(x, {}) if isinstance(x, str) else x for x in items]
    its = [(n, o) for n, o in its if M.have(n)]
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
            kc = a * min(ka, kb)
            if kc > 0.004:
                txt, fs = M.fit_credit(o.get('cap', capof(nm)), M.credit_text(nm))
                cv.text(txt, W / 2, WCY + WH / 2 + 30, fs, 'sans_light', col=(0.62, 0.60, 0.58), a=kc * 0.9)
        s0 = s1 - XF


def recap(cv, t, t0, t1, clip, label, a=1.0):
    """回顾：本系列成片（竖屏）整幅放进画窗；左上角金色「回顾 · 某期」标签"""
    al = env(t, t0, t1, 0.45, 0.45) * a
    if al <= 0.004: return
    M.frame(cv, clip, t, t0, t1, cy=WCY, w=1000, h=WH, z0=1.0, z1=1.0, a=al, fit='contain', warm=0.0, sat=1.0,
            cap='本系列成片片段', hold=False, src_t0=M.USABLE.get(clip, (0, 0))[0])
    k = eo((t - t0 - 0.2) / 0.5)
    chip(cv, '回顾 · ' + label, 90, 300, 28, al * k, col=GOLD_L, anchor='l')


GATES = [('第一关', '优势是真的', 'REAL'), ('第二关', '对手难复制', 'HARD TO COPY')]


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
def _load_px():
    p = os.path.join(ROOT, 'assets', 'media', 'tsm_monthly.csv')
    rows = [r for r in csv.reader(l for l in open(p) if not l.startswith('#'))][1:]
    return [(r[0], float(r[1])) for r in rows]


PX = _load_px()
ADR = 60060880


def holding_bars(cv, t, a, ks, y0=1000, x0=150, x1=930, h=70, hl=-1):
    """三个季末持股：2022-09 / 2022-12 / 2023-03（13F），长度按股数"""
    rows = [('2022 年 9 月底', 60060880, '6006 万份'), ('2022 年 12 月底', 8292724, '829 万份'), ('2023 年 3 月底', 0, '0')]
    for j, (lb, v, txt) in enumerate(rows):
        k = ks[j]
        if k <= 0: continue
        y = y0 + j * 120
        L = (x1 - x0) * v / ADR * eexp(k)
        cv.text(lb, x0, y - 48, 26, 'sans_med', col=CREAM, a=a * k, anchor='l')
        cv.rrect(x0, y - h / 2, x1, y + h / 2, 10, (0.10, 0.10, 0.12), a * k * 0.7)
        if L > 2: gbar(cv, x0, y - h / 2, x0 + L, y + h / 2, GOLD if j == 0 else GOLD_D, a * k, horizontal=True, glow=0.12)
        cv.text(txt, (x0 + L + 18) if L < 600 else (x0 + L - 18), y, 36, 'sans_bold', col=(GOLD_L if L < 600 else INK) if v else RED_X,
                a=a * k, anchor='l' if L < 600 else 'r')


def wafer(cv, cx, cy, R, a, t, lit=1.0, dies=True, spin=0.0):
    """一片晶圆（示意）：圆盘 + 芯片格子；lit 控制亮起的格子比例"""
    if a <= 0.004: return
    cv.circle((cx, cy), R, GOLD_D, a * 0.9, 3)
    cv.circle((cx, cy), R - 8, C(70, 72, 84), a * 0.5, 2)
    if dies:
        n = 13; s = 2 * R / n
        idx = 0
        for i in range(n):
            for j in range(n):
                x = cx - R + (i + 0.5) * s; y = cy - R + (j + 0.5) * s
                if (x - cx) ** 2 + (y - cy) ** 2 > (R - s * 0.75) ** 2: continue
                idx += 1
                on = (math.sin(idx * 12.9898) * 43758.5453) % 1.0 < lit
                cv.rrect(x - s * 0.42, y - s * 0.42, x + s * 0.42, y + s * 0.42, 2, GOLD if on else C(60, 62, 72), a * (0.85 if on else 0.6))
    ang = spin
    cv.line((cx + (R + 6) * math.cos(ang + 1.57), cy + (R + 6) * math.sin(ang + 1.57)), (cx + (R - 10) * math.cos(ang + 1.57), cy + (R - 10) * math.sin(ang + 1.57)), GOLD_L, a, 4)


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


def _wproj(lat, lon, cx, cy, sc): return (cx + (lon - 20.0) * sc, cy - (lat - 25.0) * sc)


def world_layer(cx, cy, sc):
    key = (cx, cy, sc)
    if key not in _WM:
        m = _landmask()
        x0, y0 = _wproj(72, -170, cx, cy, sc); x1, y1 = _wproj(-58, 190, cx, cy, sc)
        Wd, Hd = int(x1 - x0) + 20, int(y1 - y0) + 20
        al = np.zeros((Hd, Wd), np.float32)
        step = 2.0
        for lat in np.arange(-56, 72, step):
            for lon in np.arange(-170, 190, step):
                lo = ((lon + 180) % 360) - 180
                px = int((lo + 180) * 2) % 720; py = int((90 - lat) * 2)
                if m[py, px] > 127:
                    x, y = _wproj(lat, lon, cx, cy, sc)
                    cv2.circle(al, (int(x - x0 + 10), int(y - y0 + 10)), 2, 1.0, -1, cv2.LINE_AA)
        rgb = np.zeros((Hd, Wd, 3), np.float32); rgb[:] = np.array([150, 140, 128], np.float32) / 255
        _WM[key] = (rgb, al * 0.7, x0 - 10, y0 - 10)
    return _WM[key]


def world_map(cv, t, a, sites, cx=W / 2, cy=1150, sc=2.6, labels=True):
    """sites = [(键, 亮度, 颜色)]；只画在画布内的部分"""
    if a <= 0.004: return
    rgb, al, x0, y0 = world_layer(cx, cy, sc)
    cv.over(rgb, al * a, x0, y0)
    for key, k, col in sites:
        if k <= 0: continue
        lat, lon, lb = SITES[key]
        x, y = _wproj(lat, lon, cx, cy, sc)
        cv.glow_dot((x, y), 7 + 5 * k, col, a * k)
        if labels and lb: cv.text(lb, x, y - 24, 20, 'sans_med', col=CREAM, a=a * k, shadow=0.8)


def taiwan_inset(cv, t, a, ks, cx=760, cy=1130, h=380):
    """台湾岛示意（卫星图做底）＋ 四个城市的厂区光点"""
    if a <= 0.004: return
    n = first_have(['c_taiwan_modis'])
    if n:
        M.frame(cv, n, t, t - 1, t + 99, cy=cy, cx=cx, w=int(h * 0.75), h=h, z0=1.0, z1=1.0, a=a, fi=0.0, fo=0.0, credit=False, border=True)
        x0, y0 = cx - h * 0.375, cy - h / 2
    else:
        x0, y0 = cx - h * 0.375, cy - h / 2
        cv.rrect(x0, y0, x0 + h * 0.75, y0 + h, 12, (0.08, 0.08, 0.1), a * 0.9)
    # 粗略换算：图幅约 119.7–122.3°E、21.7–25.5°N（示意）
    def P(lat, lon): return (x0 + (lon - 119.6) / 2.8 * h * 0.75, y0 + (25.6 - lat) / 3.9 * h)
    for j, key in enumerate(['hsinchu', 'taichung', 'tainan', 'kaohsiung']):
        k = ks[j] if j < len(ks) else ks[-1]
        if k <= 0: continue
        lat, lon, lb = SITES[key]
        x, y = P(lat, lon)
        cv.glow_dot((x, y), 9 + 4 * k, GOLD_L, a * k)
        cv.text(lb, x - 22, y, 22, 'sans_bold', col=CREAM, a=a * k, anchor='r', shadow=0.9)


def price_line(cv, t, t0, a, x0=120, x1=960, y0=930, y1=1290, vmax=500.0, dur=2.4, marks=()):
    pts = PX; n = len(pts)
    def X(i): return x0 + (x1 - x0) * i / (n - 1)
    def Y(v): return y1 - (y1 - y0) * v / vmax
    grid_lines(cv, x0, x1, y1, y0, a * 0.7, n=4)
    for v in (100, 200, 300, 400):
        cv.text(f'${v}', x0 - 10, Y(v), 18, 'sans_light', col=GREY, a=a * 0.8, anchor='r')
    k = eexp((t - t0) / dur); mm = int(k * (n - 1))
    for i in range(mm):
        cv.line((X(i), Y(pts[i][1])), (X(i + 1), Y(pts[i + 1][1])), GOLD, a, 3)
    for yr in (2022, 2023, 2024, 2025, 2026):
        i = next((j for j, p in enumerate(pts) if p[0] == f'{yr}-01'), None)
        if i is not None: cv.text(str(yr), X(i), y1 + 26, 18, 'sans_light', col=GREY, a=a * 0.9)
    for (mo, txt, col, tw) in marks:
        i = next((j for j, p in enumerate(pts) if p[0] == mo), None)
        if i is None or i > mm: continue
        kk = eo((t - tw + 0.1) / 0.4)
        if kk <= 0: continue
        cv.glow_dot((X(i), Y(pts[i][1])), 8, col, a * kk)
        cv.text(txt, X(i), Y(pts[i][1]) - 30, 22, 'sans_bold', col=col, a=a * kk, shadow=0.8)


def keyword_row(cv, t, a, words, y, ks, size=40, gap=300, col=GOLD_L):
    n = len(words)
    for j, w_ in enumerate(words):
        k = ks[j]
        if k <= 0: continue
        x = W / 2 + (j - (n - 1) / 2) * gap
        chip(cv, w_, x, y + 10 * (1 - k), size, a * k, col=col)


CUSTOMERS = ['苹果', '英伟达', 'AMD', '博通', '高通']


# ======================================================================== 开场
def shot_hook(cv, t):
    # h1：2022 年三季度，约 6000 万份，约 41 亿美元
    t0, t1 = win2('h1')
    a = A(t, t0 + 0.3, t1, 0.5, 0.4)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab12a_b', 'c_wafer_ff'], a)
        k = appear(t, 'h1', '二零二二年三季度', lead=0.2)
        if k > 0: chip(cv, '2022 年三季度 · 伯克希尔买入', W / 2, 910, 30, a * k, col=GOLD)
        k2 = appear(t, 'h1', '六千万份', lead=0.15)
        if k2 > 0:
            cv.text(counter(0, 6000, t, WT('h1', '六千万份') - 0.15, 0.9, lambda v: f'约 {v:.0f} 万份'), W / 2, 1040, 76, 'sans_bold', col=GOLD_L, a=a * k2, glow=0.12)
            cv.text('台积电在美国上市的股票（存托凭证）', W / 2, 1120, 28, 'sans_med', col=CREAM, a=a * k2)
        money(cv, t, WT('h1', '四十一亿'), '≈ $41 亿', W / 2, 1230, 72, a, sub='按 2022 年 9 月底股价')
        source(cv, '伯克希尔 13F 持仓报告（2022-09-30）', a, y=1462)
    # h2：到年底卖掉 86%；一股不剩；最多九个月
    t0, t1 = win2('h2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('ny_floor', dict(src=60.0))], a)
        ks = [1.0, appear(t, 'h2', '到年底'), appear(t, 'h2', '一股不剩')]
        holding_bars(cv, t, a, ks, y0=980)
        k = appear(t, 'h2', '百分之八十六', lead=0.15)
        if k > 0: cv.text('−86%', 860, 1046, 34, 'sans_bold', col=RED_X, a=a * k, anchor='r')
        k3 = appear(t, 'h2', '最多九个月')
        if k3 > 0: cv.text('从买入到清仓：最多九个月', W / 2, 1370, 40, 'serif_black', gold=True, a=a * k3)
        source(cv, '伯克希尔 13F 持仓报告（2022 年四季度、2023 年一季度）', a, y=1462)
    # h3：卖完反倒大夸一番
    t0, t1 = win2('h3')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'h3', '卖完之后')
        if k > 0: cv.text('卖完之后，他反倒大大夸了它一番', W / 2, 890, 38, 'serif_black', col=CREAM, a=a * k)
        qcard(cv, 'qbest', t, WT('h3', '这是世界上') - 0.3, t1, cy=1170, en=26, cn=36, a=a, typing=1.4, w=960)
    # h4：留到今天约 219 亿，五倍多
    t0, t1 = win2('h4')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab18', 'c_tsmc_rd'], a)
        k = appear(t, 'h4', '一直留到今天')
        if k > 0: chip(cv, '假如一直没卖 · 按 2026 年 11 月底股价', W / 2, 910, 28, a * k, col=GOLD)
        t219 = WT('h4', '两百一十九亿')
        compare_bars(cv, t, a, [('2022 年 9 月底市值', 41.2, '$41 亿', GREY, WT('h4', '按二零二六年') - 0.2),
                                ('2026 年 11 月底（假如没卖）', 219.4, '≈ $219 亿', GOLD, t219 - 0.15)], y0=1060, dy=140, vmax=219.4)
        k2 = appear(t, 'h4', '五倍多')
        if k2 > 0: cv.text('五倍多', 870, 1330, 56, 'serif_black', gold=True, a=a * k2, anchor='r', glow=0.15)
        source(cv, '雅虎财经（2026-11-30 收盘价）；金额为本片推算，未计分红和税', a, y=1462)
    # h5：为什么这么快离场？
    t0, t1 = S('h5') - 0.45, CH['title'][0] + 0.2
    a = A(t, t0, t1, 0.4, 0.25)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab18_fields', 'c_fab14b'], a)
        big_q(cv, t, '生意这么好，连巴菲特都说没人比得上', 1000, WT('h5', '生意这么好'), 40, a, col=CREAM)
        big_q(cv, t, '为什么这么快就离场？', 1110, WT('h5', '伯克希尔为什么'), 64, a)
        k = appear(t, 'h5', '是卖飞了')
        if k > 0:
            chip(cv, '卖飞了？', W / 2 - 200, 1250, 36, a * k, col=CREAM)
            chip(cv, '还是看到了别的东西？', W / 2 + 120, 1250, 36, a * appear(t, 'h5', '还是看到了'), col=GOLD_L)


def shot_title(cv, t):
    t0, t1 = CH['title'][0], CH['ch1'][0] + 0.6
    a = env(t, t0, t1, 0.02, 0.6)
    if a <= 0: return
    p = t - t0
    flash = math.exp(-p * 5.0)
    k0 = eo(p / 0.6)
    wafer(cv, W / 2, 660, 230 * (0.9 + 0.1 * k0), a * k0, t, lit=eo(p / 1.6), spin=p * 0.6)
    cv.glow_dot((W / 2, 660), 260, GOLD, a * flash * 0.8)
    k = eo((p - 0.15) / 0.6)
    cv.text('不喜欢它的位置', W / 2, 1060, 104, 'serif_black', gold=True, a=a * k, scale=1.08 - 0.08 * k, glow=0.3)
    cv.text('巴菲特与台积电', W / 2, 1195, 56, 'serif_semi', col=CREAM, a=a * eo((p - 0.5) / 0.6))
    cv.text('I DON’T LIKE ITS LOCATION', W / 2, 1285, 26, 'corm', col=GOLD, a=a * eo((p - 0.9) / 0.6), track=0.3)


# ======================================================================== 第一章：快进快出
def shot_ch1(cv, t):
    # c1a：13F 报告里第一次出现
    t0, t1 = win2('c1a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_sec_hq', dict(focus=(0.5, 0.42))), ('ny_ticker', dict(src=6.0))], a)
        k = appear(t, 'c1a', '每个季度')
        if k > 0: chip(cv, '13F：每个季度向美国证监会报告持股', W / 2, 910, 28, a * k, col=GOLD)
        doc_page(cv, t, WT('c1a', '二零二二年九月底') - 0.3, t1, 'FORM 13F · BERKSHIRE HATHAWAY · PERIOD 09-30-2022',
                 ['TAIWAN SEMICONDUCTOR MFG LTD   SPONSORED ADS', 'CUSIP 874039100     SHARES 60,060,880'],
                 cy=1080, w=940, size=27, hl='60,060,880', hl_t=WT('c1a', '六千零六万份') - 0.2, a=a)
        k2 = appear(t, 'c1a', '可以理解成')
        if k2 > 0: cv.text('存托凭证 ≈ 台积电在美国上市的股票（1 份对应 5 股台股）', W / 2, 1290, 26, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '伯克希尔 13F 持仓报告（2022-09-30）', a, y=1462)
    # c1b：12 月底 829 万份；3 月底没有了
    t0, t1 = win2('c1b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('ny_floor', dict(src=20.0))], a)
        holding_bars(cv, t, a, [1.0, appear(t, 'c1b', '十二月底'), appear(t, 'c1b', '第二年三月底')], y0=960)
        k = appear(t, 'c1b', '已经没有它了')
        if k > 0: cv.text('报告里已经没有它了', W / 2, 1360, 38, 'serif_black', col=RED_X, a=a * k)
        source(cv, '伯克希尔 13F 持仓报告（2022 年四季度、2023 年一季度）', a, y=1462)
    # c1c：赚是亏？外界算不出
    t0, t1 = win2('c1c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('ny_ticker', dict(src=17.0, focus=(0.72, 0.5)))], a)
        big_q(cv, t, '这笔买卖是赚是亏？', 990, WT('c1c', '这笔买卖'), 56, a, col=CREAM)
        for j, (s_, w_) in enumerate((('买卖价格：未公开', '没有公布'), ('季度报告：只给季末数字', '只给季末'))):
            kk = appear(t, 'c1c', w_)
            if kk > 0: chip(cv, s_, W / 2, 1120 + j * 90, 34, a * kk, col=GREY if j else CREAM)
        k = appear(t, 'c1c', '算不出准账')
        if k > 0: cv.text('外界算不出准账', W / 2, 1330, 42, 'serif_black', gold=True, a=a * k)
    # c1d：日经采访：“一个考虑因素”
    t0, t1 = win2('c1d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_tokyo', dict(focus=(0.6, 0.32))), ('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        chip(cv, '2023 年 4 月 · 东京 · 日经采访', W / 2, 910, 30, a * appear(t, 'c1d', '二零二三年四月'), col=GOLD)
        k = appear(t, 'c1d', '地缘政治')
        if k > 0: cv.text('地缘政治的紧张', W / 2, 1060, 54, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c1d', '一个考虑因素')
        if k2 > 0:
            cv.text('“a consideration”', W / 2, 1170, 52, 'corm_med', col=GOLD_L, a=a * k2)
            cv.text('卖出时的一个考虑因素', W / 2, 1240, 32, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '日经专访（2023-04-11）', a, y=1462)
    # c1e：我不喜欢它的位置
    t0, t1 = S('c1e') - 0.45, CHE('ch1')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bh2025', dict(z=(1.02, 1.30), focus=(0.55, 0.45), pan=(0, 0, 0.10, -0.06)))], a)
        k = appear(t, 'c1e', '几周后')
        if k > 0: chip(cv, '2023 年 5 月 6 日 · 伯克希尔股东会', W / 2, 910, 30, a * k, col=GOLD)
        qcard(cv, 'qlocation', t, WT('c1e', '我不喜欢') - 0.2, t1, cy=1120, en=40, cn=52, a=a, typing=0.7, w=900)
        source(cv, '伯克希尔 2023 年股东大会', a, y=1462)


# ======================================================================== 第二章：台积电从哪来
def shot_ch2(cv, t):
    # c2a：1987 年张忠谋创办；最初大股东
    t0, t1 = win2('c2a')
    a = A(t, t0, t1)
    if a > 0:
        tz = WT('c2a', '张忠谋')
        vseq(cv, t, t0, t1, ['c_fab5', 'v_morris13', ('c_morris', dict(focus=(0.5, 0.35)))], a, bounds=[tz, WT('c2a', '最初的大股东')])
        k = appear(t, 'c2a', '一九八七年', lead=0.2)
        if k > 0: cv.text('1987', W / 2, 950, 90, 'oswald', col=GOLD_L, a=a * k, glow=0.12)
        k2 = appear(t, 'c2a', '张忠谋')
        if k2 > 0: cv.text('张忠谋在新竹创办台积电', W / 2, 1060, 44, 'serif_black', col=CREAM, a=a * k2)
        k3 = appear(t, 'c2a', '最初的大股东')
        if k3 > 0:
            chip(cv, '台湾当局的开发基金', W / 2 - 200, 1190, 32, a * k3, col=GOLD_L)
            chip(cv, '荷兰飞利浦', W / 2 + 220, 1190, 32, a * appear(t, 'c2a', '飞利浦'), col=GOLD_L)
            cv.text('最初的大股东', W / 2, 1270, 24, 'sans_light', col=GREY, a=a * k3)
        source(cv, '台积电官网公司简介；TechInsights', a, y=1462)
    # c2b：纯代工
    t0, t1 = win2('c2b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_st_fab', 'c_hsinchu_fab'], a, bounds=[WT('c2b', '台积电反过来')])
        tr = WT('c2b', '台积电反过来')
        kr = eo((t - tr + 0.2) / 0.5)
        k = appear(t, 'c2b', '那时候')
        if k > 0:
            cv.text('那时候：自己设计 + 自己建厂', W / 2, 930, 36, 'sans_bold', col=GREY if kr > 0.5 else CREAM, a=a * k)
        if kr > 0:
            flow_box(cv, 300, 1080, '设计', a * kr, col=GREY, w=260, sub='客户来做')
            flow_box(cv, 780, 1080, '制造', a * kr, col=GOLD, w=260, sub='台积电只做这一块')
            cv.line((W / 2, 1020), (W / 2, 1140), GOLD_D, a * kr, 3)
            k2 = appear(t, 'c2b', '纯代工')
            if k2 > 0: cv.text('“纯代工” · 台积电开创', W / 2, 1250, 52, 'serif_black', gold=True, a=a * k2, glow=0.15)
            k3 = appear(t, 'c2b', '自有品牌')
            if k3 > 0: cv.text('不设计、不卖任何自有品牌的芯片', W / 2, 1330, 28, 'sans_med', col=CREAM, a=a * k3)
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c2c：永远不和客户竞争
    t0, t1 = win2('c2c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab_hsinchu', 'c_fab3'], a)
        k = appear(t, 'c2c', '永远不和客户竞争')
        if k > 0: cv.text('永远不和客户竞争', W / 2, 930, 54, 'serif_black', gold=True, a=a * k, glow=0.15)
        doc_page(cv, t, WT('c2c', '近四十年来') - 0.4, t1, 'TSMC · 2025 ANNUAL REPORT',
                 ['… a commitment TSMC made when it opened for business', 'in 1987 to never compete with its customers.'],
                 cy=1130, w=920, size=28, hl='never compete with its customers', hl_t=WT('c2c', '一颗芯片') - 0.6, a=a)
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c2d：1994 上市；2018 交班；2024
    t0, t1 = win2('c2d')
    a = A(t, t0, t1)
    if a > 0:
        tw = WT('c2d', '二零一八年')
        vseq(cv, t, t0, t1, ['c_twse', ('c_morris_2021', dict(focus=(0.5, 0.4))), ('c_wei_itri', dict(focus=(0.5, 0.35)))], a, bounds=[tw, WT('c2d', '魏哲家')])
        y = 1080
        cv.line((140, y), (140 + 800 * eo((t - t0) / 1.2), y), GOLD_D, a * 0.7, 3)
        for j, (yr, lb, w_) in enumerate((('1994', '在台湾上市', '一九九四年'), ('2018', '张忠谋退休 · 魏哲家任 CEO', '二零一八年'),
                                          ('2024', '魏哲家兼任董事长', '二零二四年'))):
            kk = appear(t, 'c2d', w_, lead=0.2)
            if kk <= 0: continue
            x = 220 + j * 320
            cv.glow_dot((x, y), 10, GOLD_L, a * kk)
            cv.text(yr, x, y - 60, 48, 'oswald', col=GOLD_L, a=a * kk)
            cv.text(lb, x, y + 54, 24, 'sans_med', col=CREAM, a=a * kk)
        source(cv, '台积电投资人关系；台积电新闻稿（2017-10-02）', a, y=1462)
    # c2e：2 纳米 2025 年四季度量产
    t0, t1 = S('c2e') - 0.45, CHE('ch2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_tsmc_rd_night', 'c_wafer12'], a)
        k = appear(t, 'c2e', '二纳米', lead=0.15)
        if k > 0:
            cv.text('2 纳米', W / 2, 1050, 130, 'sans_bold', gold=True, a=a * k, glow=0.25, scale=1.15 - 0.15 * k)
            cv.text('2025 年四季度 · 大规模量产', W / 2, 1180, 36, 'sans_med', col=CREAM, a=a * appear(t, 'c2e', '大规模量产'))
        source(cv, '台积电 2025 年年报', a, y=1462)


# ======================================================================== 第三章：它怎么赚钱
def shot_ch3(cv, t):
    # c3a：不必自己建厂；客户名单
    t0, t1 = win2('c3a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab14b', 'c_tsmc_rd'], a)
        k = appear(t, 'c3a', '不必自己建厂')
        if k > 0: cv.text('设计芯片的公司，不必自己建厂', W / 2, 930, 40, 'serif_black', col=CREAM, a=a * k)
        tc = WT('c3a', '苹果')
        for j, nm in enumerate(CUSTOMERS):
            kk = eo((t - tc - j * 0.35) / 0.4)
            if kk <= 0: continue
            x = 160 + j * 190
            cv.rrect(x - 85, 1070, x + 85, 1150, 12, (0.08, 0.08, 0.1), a * kk * 0.9)
            cv.rrect(x - 85, 1070, x + 85, 1150, 12, GOLD, a * kk * 0.7, fill=False, th=2)
            cv.text(nm, x, 1110, 32, 'sans_bold', col=CREAM, a=a * kk)
        k2 = appear(t, 'c3a', '都是它的客户')
        if k2 > 0: cv.text('都是台积电的客户', W / 2, 1240, 40, 'serif_black', gold=True, a=a * k2)
        source(cv, '台积电新闻稿（2025-03-04）', a, y=1462)
    # c3b：苹果在亚利桑那
    t0, t1 = win2('c3b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_biden_az', 'c_fab21'], a, bounds=[WT('c3b', '亚利桑那')])
        chip(cv, '2025 年 2 月 · 苹果宣布', W / 2, 910, 30, a * appear(t, 'c3b', '二零二五年'), col=GOLD)
        doc_page(cv, t, WT('c3b', '苹果宣布') - 0.2, t1, 'APPLE NEWSROOM · FEB 24, 2025',
                 ['… produce advanced silicon in TSMC’s Fab 21', 'facility in Arizona. Apple is the largest customer', 'at this state-of-the-art facility …'],
                 cy=1130, w=940, size=27, hl='Apple is the largest customer', hl_t=WT('c3b', '最大的客户') - 0.3, a=a)
        source(cv, 'Apple Newsroom（2025-02-24）', a, y=1462)
    # c3c：卖的是晶圆
    t0, t1 = win2('c3c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_ibm_wafer', 'c_wafer_ff'], a)
        k = appear(t, 'c3c', '它卖的是晶圆')
        if k > 0:
            wafer(cv, 300, 1130, 170, a * k, t, lit=eexp((t - WT('c3c', '几十到上千颗')) / 1.6), spin=0.0)
        for j, (s_, w_) in enumerate((('客户交来设计', '客户把芯片设计'), ('台积电在晶圆上造出芯片', '在一片硅片上'), ('按片收钱', '按片收钱'))):
            kk = appear(t, 'c3c', w_)
            if kk <= 0: continue
            y = 1020 + j * 110
            cv.text(f'0{j + 1}', 560, y, 30, 'oswald', col=GOLD, a=a * kk)
            cv.text(s_, 610, y, 32, 'sans_bold', col=CREAM, a=a * kk, anchor='l')
    # c3d：305 种工艺、534 家客户、12,682 种产品、1500 万片
    t0, t1 = win2('c3d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('v_ibm_foup', dict(w=0.75)), 'c_cleanroom'], a)
        chip(cv, '2025 年', W / 2, 910, 30, a * appear(t, 'c3d', '二零二五年'), col=GOLD)
        items = [('305', '种工艺', '三百零五'), ('534', '家客户', '五百三十四'), ('12,682', '种产品', '一万二千六百八十二'), ('≈1500 万片', '12 英寸晶圆', '一千五百万片')]
        for j, (v, u, w_) in enumerate(items):
            kk = appear(t, 'c3d', w_, lead=0.15)
            if kk <= 0: continue
            x = 290 + (j % 2) * 500; y = 1040 + (j // 2) * 190
            cv.text(v, x, y, 68, 'sans_bold', col=GOLD_L, a=a * kk, glow=0.1)
            cv.text(u, x, y + 66, 26, 'sans_med', col=CREAM, a=a * kk)
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c3e：收入结构
    t0, t1 = win2('c3e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_ap2', 'c_tsmc_na'], a, bounds=[WT('c3e', '按客户总部')])
        k = appear(t, 'c3e', '钱从哪来')
        if k > 0: cv.text('钱从哪来？', W / 2, 910, 44, 'serif_black', col=CREAM, a=a * k)
        k1 = appear(t, 'c3e', '按用途')
        ring(cv, 290, 1140, 140, [('HPC', 58, GOLD), ('手机', 29, GOLD_D), ('其他', 13, DIM)], a, k1, label='58%', sub='高性能计算（AI、服务器为主）')
        if k1 > 0: cv.text('手机 29%', 290, 1365, 24, 'sans_med', col=GOLD_D, a=a * appear(t, 'c3e', '手机芯片'))
        k2 = appear(t, 'c3e', '按客户总部')
        ring(cv, 790, 1140, 140, [('北美', 75, GOLD), ('其他', 25, DIM)], a, k2, label='75%', sub='客户总部在北美')
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c3f：客户集中
    t0, t1 = win2('c3f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab_trucks', 'c_fab14b'], a)
        k = appear(t, 'c3f', '客户也很集中')
        if k > 0: chip(cv, '2025 年 · 客户集中度', W / 2, 910, 30, a * k, col=GOLD)
        compare_bars(cv, t, a, [('最大的一家客户', 19, '19%', GOLD_D, WT('c3f', '最大的一家') - 0.2),
                                ('前十大客户合计', 78, '78%', GOLD, WT('c3f', '前十大') - 0.2)], y0=1060, dy=140, vmax=100)
        k2 = appear(t, 'c3f', '前十大')
        if k2 > 0: cv.text('年报不点名客户', W / 2, 1360, 24, 'sans_light', col=GREY, a=a * k2)
        source(cv, '台积电 2025 年 20-F 年报', a, y=1462)
    # c3g：营收、毛利率、ROE
    t0, t1 = win2('c3g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_taichung', 'c_wafer_c'], a)
        k = appear(t, 'c3g', '有多赚钱')
        if k > 0: cv.text('这门生意有多赚钱？', W / 2, 910, 42, 'serif_black', col=CREAM, a=a * k)
        money(cv, t, WT('c3g', '一千二百二十四亿'), '$1224 亿', 280, 1040, 64, a, sub='2025 年营收')
        k2 = appear(t, 'c3g', '毛利率')
        ring(cv, 780, 1050, 95, [('毛利', 59.9, GOLD), ('其余', 40.1, DIM)], a, k2, th=26, label='59.9%', sub='毛利率')
        k3 = appear(t, 'c3g', '三十五元', lead=0.15)
        if k3 > 0:
            cv.text('股东每投 100 元，一年赚回约 35 元', W / 2, 1300, 40, 'serif_black', gold=True, a=a * k3, glow=0.15)
            cv.text('ROE 35.4%', W / 2, 1360, 26, 'sans_med', col=CREAM, a=a * k3)
        source(cv, '台积电 2025 年年报；台积电 2025 年四季度业绩会', a, y=1462)
    # c3h：资本开支
    t0, t1 = S('c3h') - 0.45, CHE('ch3')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_biden_tour', 'c_tsmc_rd_night'], a, bounds=[WT('c3h', '研发')])
        k = appear(t, 'c3h', '代价是')
        if k > 0: cv.text('代价：不停地砸钱', W / 2, 910, 42, 'serif_black', col=CREAM, a=a * k)
        compare_bars(cv, t, a, [('2025 年资本开支', 409, '$409 亿', GOLD_D, WT('c3h', '四百零九亿') - 0.2),
                                ('过去五年资本开支', 1670, '$1670 亿', GOLD, WT('c3h', '一千六百七十亿') - 0.2),
                                ('过去五年研发', 300, '$300 亿', GREY, WT('c3h', '三百亿') - 0.2)], y0=1020, dy=105, vmax=1670)
        k2 = appear(t, 'c3h', '财务长')
        if k2 > 0: cv.text('“We are in a very capital-intensive business.”', W / 2, 1360, 26, 'corm_med', col=GOLD_L, a=a * k2)
        source(cv, '台积电 2025 年四季度业绩会', a, y=1462)


# ======================================================================== 第四章：护城河
def shot_ch4(cv, t):
    # c4a：两关；三条优势
    t0, t1 = win2('c4a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_morris_fab15', dict(focus=(0.45, 0.62))), 'c_tsmc_rd'], a, bounds=[WT('c4a', '台积电自己')])
        big_q(cv, t, '对手为什么抢不走？', 930, WT('c4a', '对手为什么'), 50, a, col=CREAM)
        tk = WT('c4a', '技术领先')
        keyword_row(cv, t, a, ['技术领先', '制造卓越', '客户信任'], 1080, [appear(t, 'c4a', '技术领先'), appear(t, 'c4a', '制造卓越'), appear(t, 'c4a', '客户信任')], size=40, gap=320)
        k = appear(t, 'c4a', '还是过两关')
        if k > 0: cv.text('两关：优势是真的吗？对手能复制吗？', W / 2, 1220, 34, 'sans_bold', col=GOLD_L, a=a * k)
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c4b：72.5% vs 5.9%
    t0, t1 = win2('c4b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab14b', 'c_fab6'], a)
        chip(cv, '第一关 · 优势是真的吗', W / 2, 910, 30, a * appear(t, 'c4b', '第一关'), col=GOLD)
        compare_bars(cv, t, a, [('台积电', 72.5, '72.5%', GOLD, WT('c4b', '百分之七十二点五') - 0.2),
                                ('三星（第二名）', 5.9, '5.9%', GREY, WT('c4b', '百分之五点九') - 0.2)], y0=1080, dy=150, vmax=80)
        k = appear(t, 'c4b', '前十大')
        if k > 0: cv.text('2026 年二季度 · 全球前十大晶圆代工厂收入份额', W / 2, 1360, 24, 'sans_light', col=GREY, a=a * k)
        source(cv, 'TrendForce（2026-09-09）', a, y=1462)
    # c4c：79% 来自 7 纳米及更先进；毛利率 66.4%
    t0, t1 = win2('c4c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('v_ibm_fab', dict(w=0.5)), 'c_wafer_ff'], a)
        k = appear(t, 'c4c', '越来越多')
        if k > 0: cv.text('它赚的钱，越来越多来自最先进的工艺', W / 2, 920, 36, 'serif_black', col=CREAM, a=a * k)
        parts = [('2 纳米', 8, GOLD_L), ('3 纳米', 33, GOLD), ('5 纳米', 28, GOLD_D), ('7 纳米', 10, C(190, 150, 80)), ('其他', 21, GREY)]
        stack_bar(cv, t, WT('c4c', '七纳米及更先进') - 0.3, a, 1100, parts, label='2026 年三季度 · 晶圆收入按工艺', step=0.3)
        k2 = appear(t, 'c4c', '百分之七十九', lead=0.15)
        if k2 > 0: cv.text('7 纳米及更先进：79%', W / 2, 1260, 44, 'sans_bold', gold=True, a=a * k2, glow=0.12)
        k3 = appear(t, 'c4c', '百分之六十六点四')
        if k3 > 0: cv.text('当季毛利率 66.4%', W / 2, 1340, 30, 'sans_med', col=CREAM, a=a * k3)
        source(cv, '台积电 2026 年三季度业绩公告', a, y=1462)
    # c4d：第一道坎：钱
    t0, t1 = win2('c4d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab21', 'c_fab18_fields'], a)
        chip(cv, '第二关 · 第一道坎：钱', W / 2, 910, 30, a * appear(t, 'c4d', '第一道坎'), col=GOLD)
        k = appear(t, 'c4d', '每往前走一代')
        if k > 0:
            for j, (nm, h_) in enumerate((('3 纳米', 0.55), ('2 纳米', 0.8), ('下一代', 1.0))):
                kk = eo((t - WT('c4d', '每往前走一代') - j * 0.3) / 0.5)
                if kk <= 0: continue
                x = 200 + j * 170; hh = 220 * h_ * kk
                gbar(cv, x - 50, 1250 - hh, x + 50, 1250, GOLD_D if j < 2 else GOLD, a, glow=0.05)
                cv.text(nm, x, 1285, 22, 'sans_med', col=CREAM, a=a * kk)
            cv.text('每千片月产能的建厂投资（示意）', 370, 990, 22, 'sans_light', col=GREY, a=a * k)
        money(cv, t, WT('c4d', '五百二十亿'), '$520–560 亿', 780, 1100, 56, a, sub='2026 年资本预算')
        source(cv, '台积电 2025 年四季度业绩会', a, y=1462)
    # c4e：格芯退出；AMD 转投
    t0, t1 = win2('c4e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['v_ibm_fab2', 'c_cleanroom2'], a)
        k = appear(t, 'c4e', '跟不起的')
        if k > 0: cv.text('跟不起的，只能退出', W / 2, 920, 44, 'serif_black', col=CREAM, a=a * k)
        news_card(cv, W / 2, 1060, 940, '2018-08-27 · 格芯（GlobalFoundries）', ['7 纳米研发：无限期搁置', '“on hold indefinitely”'], a * appear(t, 'c4e', '格芯'), col=RED_X)
        news_card(cv, W / 2, 1250, 940, '同一天 · AMD', ['7 纳米产品：主要交给台积电', '“focus the breadth of our 7nm product portfolio on TSMC”'], a * appear(t, 'c4e', '同一天'), col=GOLD)
        source(cv, '格芯新闻稿、AMD 博客（2018-08-27）', a, y=1462)
    # c4f：第二道坎：经验和良率；英特尔
    t0, t1 = win2('c4f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_intel_fab'], a)
        chip(cv, '第二道坎：经验和良率', W / 2, 910, 30, a * appear(t, 'c4f', '第二道坎'), col=GOLD)
        k = appear(t, 'c4f', '有钱也不一定')
        if k > 0: cv.text('有钱，也不一定追得上', W / 2, 1020, 46, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c4f', '一百零三亿', lead=0.15)
        if k2 > 0:
            cv.text(counter(0, 103, t, WT('c4f', '一百零三亿') - 0.15, 0.8, lambda v: f'−${v:.0f} 亿'), W / 2, 1170, 96, 'sans_bold', col=RED_X, a=a * k2, glow=0.15)
            cv.text('英特尔代工业务 · 2025 年经营亏损', W / 2, 1270, 30, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '英特尔 2025 年年报', a, y=1462)
    # c4g：第三道坎：信任
    t0, t1 = win2('c4g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('v_st_clean', dict(w=0.5)), ('c_fab12a', dict(w=1.5))], a)
        chip(cv, '第三道坎：信任和转换成本', W / 2, 910, 30, a * appear(t, 'c4g', '第三道坎'), col=GOLD)
        k = appear(t, 'c4g', '不做自己的芯片')
        if k > 0:
            flow_box(cv, 260, 1110, '客户的设计', a * k, col=CREAM, w=280, sub='最核心的机密')
            arrow(cv, (410, 1110), (640, 1110), a * appear(t, 'c4g', '交给它'), col=GOLD)
            flow_box(cv, 800, 1110, '台积电', a * appear(t, 'c4g', '交给它'), col=GOLD, w=240, sub='不做自己的芯片')
        k2 = appear(t, 'c4g', '不用担心')
        if k2 > 0: cv.text('不用担心被拿去和自己竞争', W / 2, 1270, 40, 'serif_black', gold=True, a=a * k2)
        source(cv, '台积电 2025 年年报', a, y=1462)
    # c4h：高通高管：搬家不是小事
    t0, t1 = win2('c4h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('v_st_fab', dict(src=4.0, w=0.6)), 'c_wafer_c'], a)
        k = appear(t, 'c4h', '搬家不容易')
        if k > 0: cv.text('芯片照着某一家的工艺设计，搬家不容易', W / 2, 910, 34, 'sans_bold', col=CREAM, a=a * k)
        qcard(cv, 'qport', t, WT('c4h', '高通') - 0.3, t1, cy=1150, en=28, cn=36, a=a, typing=1.2, w=960)
    # c4i：大联盟；客户也在追求可移植
    t0, t1 = win2('c4i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab12b', 'c_ap2'], a)
        tc = WT('c4i', '当然')
        kc = eo((t - tc + 0.2) / 0.5)
        labels = ['设计软件', '芯片模块', '设计服务', '云服务', '封装伙伴']
        ks = [appear(t, 'c4i', '设计软件'), appear(t, 'c4i', '芯片模块'), appear(t, 'c4i', '设计服务'), appear(t, 'c4i', '大联盟'), appear(t, 'c4i', '大联盟', lead=-0.3)]
        ring_cycle(cv, t, W / 2, 1110, 170, labels, a * (1 - 0.6 * kc), ks, title='台积电', size=24)
        if kc > 0:
            cv.rrect(110, 1300, 970, 1400, 14, (0.07, 0.07, 0.09), a * kc * 0.92)
            cv.text('客户也在想办法：希望设计能自由搬到任何一家工厂', W / 2, 1350, 28, 'sans_bold', col=GOLD_L, a=a * kc)
        source(cv, '台积电 2025 年年报；SEMI（2026-04-20）', a, y=1462)
    # c4j：两关都过了；为什么还要走？
    t0, t1 = S('c4j') - 0.45, CHE('ch4')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab6', 'c_hsinchu_fab'], a)
        tq = WT('c4j', '问题是')
        kq = eo((t - tq + 0.2) / 0.4)
        dn = appear(t, 'c4j', '两关都过了', d=0.35)
        two_gates(cv, t, a * (1 - 0.7 * kq), [1, 1], y=1060, done=(dn, eo((t - WT('c4j', '两关都过了') - 0.25) / 0.35)))
        big_q(cv, t, '护城河这么宽，为什么还要走？', 1270, tq, 54, a)


# ======================================================================== 第五章：护城河外面
def shot_ch5(cv, t):
    # c5a：六座超大晶圆厂全在台湾
    t0, t1 = win2('c5a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_fab14b', 'c_taiwan_modis'], a)
        k = appear(t, 'c5a', '在位置')
        if k > 0: cv.text('问题不在生意，在位置', W / 2, 920, 46, 'serif_black', gold=True, a=a * k, glow=0.12)
        tw = WT('c5a', '六座')
        ks = [eo((t - tw - j * 0.3) / 0.4) for j in range(4)]
        taiwan_inset(cv, t, a * appear(t, 'c5a', '台积电最大的'), ks, cx=300, cy=1170, h=360)
        k2 = appear(t, 'c5a', '六座')
        if k2 > 0:
            cv.text('6 座', 760, 1090, 90, 'sans_bold', col=GOLD_L, a=a * k2, glow=0.12)
            cv.text('12 英寸超大晶圆厂', 760, 1180, 30, 'sans_med', col=CREAM, a=a * k2)
            cv.text('全在台湾', 760, 1250, 44, 'serif_black', col=RED_X, a=a * appear(t, 'c5a', '全都在台湾'))
        source(cv, '台积电官网公司简介', a, y=1462)
    # c5b：20-F 风险因素
    t0, t1 = win2('c5b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_twse'], a)
        doc_page(cv, t, t0 + 0.2, t1, 'TSMC · FORM 20-F (2025) · RISK FACTORS',
                 ['… the financial markets have viewed certain past', 'developments in relations between the R.O.C. and', 'the P.R.C. as occasions to depress general market',
                  'prices of the securities of R.O.C. companies,', 'including our own.'],
                 cy=1120, w=940, size=27, hl='including our own.', hl_t=WT('c5b', '包括它自己的') - 0.3, a=a)
        source(cv, '台积电 2025 年 20-F 年报', a, y=1462)
    # c5c：宁愿在美国找到
    t0, t1 = win2('c5c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_bh2025_stage'], a)
        chip(cv, '2023 年股东会', W / 2, 910, 28, a * appear(t, 'c5c', '二零二三年'), col=GOLD)
        qcard(cv, 'qusa', t, WT('c5c', '人才出色') - 0.3, t1, cy=1160, en=30, cn=40, a=a, typing=1.0, w=940)
    # c5d：对投在日本的资本更踏实
    t0, t1 = win2('c5d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(focus=(0.5, 0.35)))], a)
        qcard(cv, 'qjapan', t, t0 + 0.2, t1, cy=1130, en=30, cn=40, a=a, typing=1.1, w=940)
        source(cv, '伯克希尔 2023 年股东大会', a, y=1462)
    # c5e：回顾日本商社
    t0, t1 = win2('c5e')
    a = A(t, t0, t1)
    if a > 0:
        recap(cv, t, t0, t1, 's1_japan', '日本商社', a=a)
        k = appear(t, 'c5e', '一百五十四亿', lead=0.15)
        if k > 0:
            money(cv, t, WT('c5e', '一百五十四亿'), '$154 亿', 290, 1080, 72, a, col=CREAM, sub='前后投入')
            arrow(cv, (430, 1080), (600, 1080), a * appear(t, 'c5e', '市值涨到'), col=GOLD)
            money(cv, t, WT('c5e', '三百五十四亿'), '$354 亿', 790, 1080, 80, a, sub='2025 年底市值')
        source(cv, '伯克希尔 2025 年年报', a, y=1462)
    # c5f：揭晓；回顾苹果
    t0, t1 = win2('c5f')
    a = A(t, t0, t1)
    if a > 0:
        ta = WT('c5f', '我们讲苹果时')
        tb = WT('c5f', '台积电也一样')
        if t < ta + 0.5: vseq(cv, t, t0, ta + 0.5, ['c_fab18'], a)
        if ta - 0.45 <= t < tb + 0.5: recap(cv, t, ta - 0.45, tb + 0.5, 's1_apple', '苹果', a=a)
        if t >= tb: vseq(cv, t, tb, t1, ['c_hsinchu_tower'], a)
        k = appear(t, 'c5f', '护城河挡得住')
        kb = eo((t - ta + 0.2) / 0.4)
        if k > 0 and kb < 1:
            cv.text('护城河挡得住对手', W / 2, 1040, 56, 'serif_black', col=CREAM, a=a * k * (1 - kb))
            cv.text('挡不住护城河外面的风险', W / 2, 1140, 56, 'serif_black', gold=True, a=a * appear(t, 'c5f', '挡不住') * (1 - kb), glow=0.15)
        if kb > 0:
            kt = eo((t - tb + 0.2) / 0.4)
            cv.text('卖的是判断，不是否定生意', W / 2, 1020, 44, 'serif_black', col=CREAM if kt < 0.5 else GREY, a=a * kb)
            if kt > 0:
                cv.text('放心不下的，不是这家公司', W / 2, 1150, 44, 'serif_black', col=CREAM, a=a * kt)
                cv.text('而是它所在的位置', W / 2, 1240, 60, 'serif_black', gold=True, a=a * appear(t, 'c5f', '而是它所在的位置'), glow=0.2)
    # c5g：台积电在分散；2 纳米仍在新竹、高雄
    t0, t1 = S('c5g') - 0.45, CHE('ch5')
    a = A(t, t0, t1)
    if a > 0:
        tb = WT('c5g', '不过')
        tk = WT('c5g', '熊本')
        t25 = WT('c5g', '二零二五年')
        vseq(cv, t, t0, t1, ['c_fab21', 'c_jasm', 'v_wei_wh', 'c_fab22'], a, bounds=[tk, t25, tb])
        k = appear(t, 'c5g', '也在分散')
        if k > 0: cv.text('台积电自己也在分散', W / 2, 905, 36, 'serif_black', col=CREAM, a=a * k)
        sites = [('hsinchu', 1.0, GOLD_L), ('taichung', 1.0, GOLD_L), ('tainan', 1.0, GOLD_L), ('kaohsiung', 1.0, GOLD_L),
                 ('arizona', appear(t, 'c5g', '亚利桑那'), GOLD), ('kumamoto', appear(t, 'c5g', '熊本'), GOLD),
                 ('dresden', appear(t, 'c5g', '熊本', lead=-0.4) * 0.8, GOLD_D)]
        world_map(cv, t, a * k, sites, cx=W / 2, cy=1140, sc=2.55, labels=False)
        if k > 0:
            for key, lb in (('arizona', '亚利桑那'), ('kumamoto', '熊本')):
                lat, lon, _ = SITES[key]; x, y = _wproj(lat, lon, W / 2, 1140, 2.55)
                cv.text(lb, x, y - 26, 22, 'sans_bold', col=CREAM, a=a * appear(t, 'c5g', lb), shadow=0.8)
            x, y = _wproj(23.7, 121.0, W / 2, 1140, 2.55)
            cv.text('台湾', x + 10, y + 30, 22, 'sans_bold', col=GOLD_L, a=a * k, shadow=0.8, anchor='l')
        k2 = appear(t, 'c5g', '一千六百五十亿', lead=0.15)
        if k2 > 0: cv.text('美国总投资（预计）$1650 亿', W / 2, 1330, 32, 'sans_bold', col=GOLD_L, a=a * k2 * (1 - eo((t - tb + 0.2) / 0.4) * 0.5))
        k3 = appear(t, 'c5g', '最先进的二纳米')
        if k3 > 0: chip(cv, '最先进的 2 纳米工厂：仍在新竹、高雄建设', W / 2, 1390, 30, a * k3, col=RED_X)
        source(cv, '台积电 2025 年年报；台积电新闻稿（2025-03-04）', a, y=1462)


# ======================================================================== 第六章：卖飞了吗
def shot_ch6(cv, t):
    # c6a：股价走势；约 219 亿
    t0, t1 = win2('c6a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('ny_floor', dict(src=62.0))], a)
        k = appear(t, 'c6a', '卖飞了吗')
        if k > 0: cv.text('卖飞了吗？', W / 2, 900, 44, 'serif_black', col=CREAM, a=a * k)
        price_line(cv, t, t0 + 0.4, a, y0=960, y1=1260, dur=2.6,
                   marks=[('2022-09', '买入季末', GOLD_L, t0 + 1.2), ('2023-03', '清仓', RED_X, t0 + 1.6), ('2026-11', '$365', GOLD_L, t0 + 2.6)])
        k2 = appear(t, 'c6a', '两百一十九亿', lead=0.15)
        if k2 > 0: cv.text('那 6000 万份 ≈ $219 亿（本片推算）', W / 2, 1360, 34, 'sans_bold', gold=True, a=a * k2)
        source(cv, '雅虎财经（台积电 ADR 月末收盘价，未按分红调整）', a, y=1462)
    # c6b：结果 ≠ 判断
    t0, t1 = win2('c6b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_taiwan_modis'], a)
        k = appear(t, 'c6b', '要看当时知道什么')
        if k > 0: cv.text('判断一个决定，要看当时知道什么', W / 2, 990, 42, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c6b', '没有发生')
        if k2 > 0: cv.text('到目前为止：他担心的事没有发生', W / 2, 1110, 32, 'sans_med', col=GREY, a=a * k2)
        k3 = appear(t, 'c6b', '不等于')
        if k3 > 0: cv.text('没发生 ≠ 风险不存在', W / 2, 1230, 56, 'serif_black', gold=True, a=a * k3, glow=0.15)
    # c6c：和 BNSF 对照
    t0, t1 = win2('c6c')
    a = A(t, t0, t1)
    if a > 0:
        tt = WT('c6c', '台积电一年')
        vseq(cv, t, t0, t1, ['c_bnsf_coal', 'c_bnsf_bridge', 'c_fab14b'], a, bounds=[WT('c6c', '可以接受'), tt])
        k = appear(t, 'c6c', '放在一起看')
        if k > 0:
            rows = [('', 'BNSF', '台积电'), ('地点', '美国', '台湾'), ('回报', '“可以接受”', '一年赚回三成多'), ('伯克希尔', '买下全部 · 十几年', '最多九个月')]
            ws = ['放在一起看', '在美国', '可以接受', '买下全部']
            for j, (c0, c1, c2) in enumerate(rows):
                kk = appear(t, 'c6c', ws[j]) if j < 3 else appear(t, 'c6c', ws[3])
                k2 = appear(t, 'c6c', '台积电一年') if j >= 2 else kk
                if kk <= 0: continue
                y = 960 + j * 105
                cv.text(c0, 170, y, 28, 'sans_med', col=GREY, a=a * kk)
                cv.text(c1, 470, y, 34 if j else 40, 'sans_bold', col=CREAM if j else GOLD_L, a=a * kk)
                cv.text(c2, 820, y, 34 if j else 40, 'sans_bold', col=(GOLD_L if j != 3 else RED_X) if j else GOLD_L, a=a * (k2 if j >= 2 else kk))
                if j: cv.line((110, y - 52), (970, y - 52), DIM, a * kk * 0.6, 1)
        source(cv, '伯克希尔 2023 年致股东信；台积电 2025 年四季度业绩会', a, y=1462)
    # c6d：能不能放心拿几十年
    t0, t1 = S('c6d') - 0.45, CHE('ch6')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_2010', dict(focus=(0.5, 0.35)))], a)
        k = appear(t, 'c6d', '护城河有多宽')
        if k > 0: cv.text('不只看护城河有多宽', W / 2, 1020, 44, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c6d', '放心地拿上几十年')
        if k2 > 0: cv.text('还要看：能不能放心拿上几十年', W / 2, 1140, 50, 'serif_black', gold=True, a=a * k2, glow=0.15)


# ======================================================================== 第七章：带走什么
LESSONS = [('护城河只挡对手', '地缘、政治这些护城河外面的风险，要单独算'),
           ('判断变了，就敢改主意', '也要把原因说清楚'),
           ('卖飞不等于卖错', '结果要和当时的判断分开看')]


def shot_ch7(cv, t):
    t0, t1 = S('c7a') - 0.45, S('c7e') + 0.1
    a = A(t, t0, t1)
    if a > 0:
        cur = 2 if t >= S('c7d') - 0.2 else 1 if t >= S('c7c') - 0.2 else 0 if t >= S('c7b') - 0.2 else -1
        nm = {-1: ['c_wafer_b'], 0: ['c_taiwan_modis'], 1: ['c_bh2025_stage'], 2: [('ny_floor', dict(src=40.0))]}[cur]
        ta = {-1: t0, 0: S('c7b') - 0.45, 1: S('c7c') - 0.45, 2: S('c7d') - 0.45}[cur]
        tb = {-1: S('c7b') + 0.1, 0: S('c7c') + 0.1, 1: S('c7d') + 0.1, 2: t1}[cur]
        vseq(cv, t, ta, tb, nm, a)
        k = appear(t, 'c7a', '三件事')
        if k > 0: cv.text('从台积电这笔买卖里，带走三件事', W / 2, 890, 38, 'serif_black', gold=True, a=a * k)
        item_list(cv, t, a, LESSONS, [appear(t, 'c7b', '第一'), appear(t, 'c7c', '第二'), appear(t, 'c7d', '第三')], cur, y0=1000, dy=130)
    # c7e：结语
    t0, t1 = S('c7e') - 0.45, S('p1') + 0.1
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_wafer12'], a)
        k = appear(t, 'c7e', '再好的公司')
        if k > 0: cv.text('再好的公司，', W / 2, 1040, 66, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c7e', '能放心拿住')
        if k2 > 0: cv.text('也要买在你能放心拿住的地方', W / 2, 1160, 62, 'serif_black', gold=True, a=a * k2, glow=0.25)
    # p1：下一家：承认买贵了
    t0, t1 = win2('p1')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_blades'], a)
        k = appear(t, 'p1', '卖得快')
        if k > 0: cv.text('台积电：卖得快', W / 2, 890, 36, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'p1', '承认买贵了')
        if k2 > 0: cv.text('下一家：他承认买贵了', W / 2, 960, 42, 'serif_black', gold=True, a=a * k2)
        qcard(cv, 'qpcc', t, WT('p1', '二零二零年') - 0.3, t1, cy=1230, en=28, cn=36, a=a, typing=1.0, w=940)
    # p2：下期预告：精密铸件
    t0, t1 = S('p2') - 0.45, CH['end'][0] + 0.4
    a = A(t, t0, t1, 0.4, 0.2)
    if a > 0:
        vseq(cv, t, t0, t1, ['c_blade_wax'], a)
        k = appear(t, 'p2', '下一期', lead=0.2)
        if k > 0:
            chip(cv, '下期', W / 2, 905, 34, a * k, col=GOLD_L)
            cv.text('精密铸件', W / 2, 1010, 120, 'serif_black', gold=True, a=a * appear(t, 'p2', '精密铸件', lead=0.2), glow=0.25)
            cv.text('PRECISION CASTPARTS', W / 2, 1110, 30, 'corm_med', col=GOLD, a=a * appear(t, 'p2', '精密铸件'), track=0.3)
        k2 = appear(t, 'p2', '同行里最好的公司')
        if k2 > 0: cv.text('同行里最好的公司，为什么也会买贵？', W / 2, 1230, 36, 'serif_black', col=CREAM, a=a * k2)
        k4 = eo((t - E('p2') - 0.2) / 0.5)
        if k4 > 0: cv.text(END_L, W / 2, END_Y, END_SZ, 'serif_black', gold=True, a=a * k4, glow=0.15)
        source(cv, '伯克希尔 2020 年致股东信', a * 0.7 * (1 - k4), y=1462)
