"""《一张支票，换一句话——巴菲特与内布拉斯加家具城》全部镜头（开场、片名、第一至七章、下期预告）。

版式：竖版上方画窗（cy≈540，1000×560）放真实影像，下方 y 880–1420 放动画解读，y≈1462 出处，y≈1555 字幕；
横版（ORIENT=h）原生排版：画窗 → 左栏（common.WIN_H），解读 → 右栏（common.PANEL_H，film.py 设为默认版块），
片名与片尾 → 居中大块（FULL_H），出处、字幕、导航按横版单独排。镜头代码只写一套设计坐标。
素材（逐句对应旁白，vseq 按词锚点切换）：
  · 文件原件：1983-08-30 收购提议书两页、NFM 1946 年资产负债表（伯克希尔 2013 年年报附录）；
  · 照片：美国国会图书馆 1938 年奥马哈街景、普罗库金-戈尔斯基 1909 年俄国村庄、1944 年奥马哈海滩等公有领域照片；
    维基共享资源上的家具城、股东会、堪萨斯城、达拉斯、外地同行门店照片（src/fetch_commons2.py）；
  · 影片：NFM 电视广告（2001、2005）、得州店开业（2015）、Levitz 广告（1999）、1921 年移民教育片、1958 年家具影片、约 1960 年地毯宣传片；
  · 地图：Natural Earth 陆地点阵（公有领域）；其余为致股东信、年报数据的图表与示意动画；不画任何公司的商标。
时间全部挂在旁白句子与词锚点上（WT 用朗读文本）。
"""
from gg_base import *          # noqa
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


# 2026-12-09：影片段比可用时长长出太多时（会被放慢到 0.85 倍以下），按约 0.9 倍放完，余下时间顺次接同一片源、同一题材的其他镜头。
# 制作宪章：不把一个镜头拉慢撑满一整句，用多段素材按接近原速串接。
COMP = {
    'tx_promo1': ['st_tx_atrium', 'st_tx_floor', 'st_tx_sofas'], 'tx_promo2': ['st_tx_washers', 'st_tx_pc', 'st_tx_tvwall', 'st_tx_atrium'],
    'tx_render': ['st_tx_ext'], 'op_flags': ['op_crowd', 'st_tx_ext'],
    'lv_sofa': ['lv_sofa3', 'lv_sofa2'], 'lv_sale': ['lv_sofa', 'lv_sofa3'], 'lv_sofa2': ['lv_sofa3', 'lv_sofa'], 'lv_sofa3': ['lv_sofa', 'lv_sofa2'],
    'cp_room': ['cp_hall', 'cp_sweep', 'cp_texture'], 'cp_sweep': ['cp_texture', 'cp_hall'], 'cp_hall': ['cp_texture', 'cp_sweep'],
    'cp_slipper': ['cp_texture', 'cp_swatch2', 'cp_hall'], 'cp_texture': ['cp_swatch2', 'cp_hall'], 'cp_clean': ['cp_texture', 'cp_sweep', 'cp_hall'],
    'cp_swatch1': ['cp_swatch3', 'cp_texture', 'cp_yarn'], 'cp_swatch2': ['cp_swatch3', 'cp_yarn'], 'cp_swatch3': ['cp_swatch1', 'cp_yarn', 'cp_texture'],
    'al_living': ['al_lamps', 'al_bchair'], 'al_chair': ['al_bchair', 'al_lamps'], 'al_dining': ['al_lamps', 'al_bchair'],
    'al_sideboard': ['al_lamps', 'al_bchair'], 'al_bchair': ['al_lamps', 'al_chair'], 'al_lamps': ['al_bchair', 'al_dining'],
}


def _fill(its, ds):
    used = {n for n, _ in its}
    oi, od = [], []
    for (nm, o), d in zip(its, ds):
        cap = (M.USABLE[nm][1] - o.get('src', M.USABLE[nm][0]) - 0.05) if nm in M.IA else 1e9
        if d <= cap / 0.72 + 0.05:                 # 放慢到 0.72 倍以内可以接受（制作宪章底线 0.62）
            oi.append((nm, o)); od.append(d); continue
        parts = [[nm, o, cap / 0.9]]; rest = d - cap / 0.9
        for f in COMP.get(nm, []):
            if rest <= 0.05 or rest + XF < 1.6: break          # 余量太短：不硬插一闪而过的镜头，略放慢前一段即可
            if f in used or not M.have(f): continue
            fc = (M.USABLE[f][1] - M.USABLE[f][0] - 0.05) / 0.9 if f in M.IA else 5.5
            dd = min(rest + XF, fc)
            parts.append([f, {'cap': capof(f)}, dd]); used.add(f); rest -= dd - XF
        if rest > 0.05:                          # 同题材镜头用完：余量匀给照片段；没有照片段就只能放慢（LOOPLOG 会报出来，再逐条处理）
            ph = [p_ for p_ in parts if p_[0] not in M.IA] or parts[:1]
            for p_ in ph: p_[2] += rest / len(ph)
        for f, o_, dd in parts: oi.append((f, o_)); od.append(dd)
    return oi, od


def vseq(cv, t, t0, t1, items, a, bounds=None):
    with WIN(cv): _vseq(cv, t, t0, t1, items, a, bounds)


def _vseq(cv, t, t0, t1, items, a, bounds=None):
    """画窗里按顺序换几张与旁白对应的照片 / 影片（2026-12-06 用户反馈“素材对不上”后改用）。
    items：名称，或 (名称, 选项)。选项：w 时长权重；focus；z=(z0, z1) 推拉；pan；cap 说明；src 影片起点秒；fit='contain'。
    段与段真叠化（前一段不淡出，后一段压上来淡入）；署名小字先出后入，叠化时两行字不重叠。"""
    its = [(x, {}) if isinstance(x, str) else x for x in items]
    its = [o['alt'] if ('alt' in o and not M.have(n) and M.have(o['alt'][0])) else (n, o) for n, o in its]   # alt：主素材缺失时的替补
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
        cap_ = [M.USABLE[nm][1] - o.get('src', M.USABLE[nm][0]) - 0.1 if nm in M.IA else 1e9 for nm, o in its]
        extra = sum(max(d - c, 0) for d, c in zip(ds, cap_))
        ph = [j for j, (nm, _) in enumerate(its) if nm not in M.IA]
        if extra > 0 and ph:
            ds = [min(d, c) for d, c in zip(ds, cap_)]
            pw = sum(wts[j] for j in ph)
            for j in ph: ds[j] += extra * wts[j] / pw
    its, ds = _fill(its, ds); n_ = len(its)
    s0 = t0
    for j, ((nm, o), d) in enumerate(zip(its, ds)):
        s1 = s0 + d; last = j == n_ - 1
        if s0 - 0.05 <= t <= s1 + 0.05:
            isv = nm in M.IA                      # 影片（work_clips）；照片含 c_* 与 loc_* / doc_*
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
    cv.text(txt, x, y - (h * 0.17 if sub else 0), size, 'sans_bold', col=CREAM, a=a)
    if sub: cv.text(sub, x, y + h * 0.29, 20, 'sans_light', col=GREY, a=a)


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




# ======================================================================== 本期构件
WOOD = C(150, 104, 62)


def docview(cv, name, t, t0, t1, keys, hls=(), cap=None, a=1.0, fi=0.5, fo=0.5, marks=()):
    """文件影像放进画窗，按关键帧推拉 keys = [(时刻, 中心 x, 中心 y, 可见宽度占页宽比例)]（0..1 归一化坐标）；
    hls = [(x0, y0, x1, y1, 出现时刻)]：荧光笔从左到右划过 + 下划线；marks = [(x0, y0, x1, y1, 出现时刻, 颜色)]：方框"""
    al = env(t, t0, t1, fi, fo) * a
    if al <= 0.004 or not M.have(name): return 0.0
    if al > 0: xf_block(t, t0, t1, fi, fo, al)
    with WIN(cv): _docview(cv, name, t, keys, hls, cap, al, marks)
    return al


def _docview(cv, name, t, keys, hls, cap, al, marks):
    w, h, cy = 1000, WH, WCY
    src = M.img(name); ih, iw = src.shape[:2]
    ks = sorted(keys)
    if t <= ks[0][0]: k = ks[0][1:]
    elif t >= ks[-1][0]: k = ks[-1][1:]
    else:
        for (ta, *pa), (tb, *pb) in zip(ks, ks[1:]):
            if ta <= t <= tb:
                u = eio5((t - ta) / max(tb - ta, 1e-3)); k = [lerp(x, y, u) for x, y in zip(pa, pb)]; break
    fx_, fy_, vw = k
    s = w / (vw * iw)
    ox, oy = fx_ * iw * s - w / 2, fy_ * ih * s - h / 2
    M_ = np.array([[s, 0, -ox], [0, s, -oy]], np.float32)
    fr = cv2.warpAffine(src, M_, (int(w), int(h)), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderValue=(0.93, 0.92, 0.9))
    fr = fr * np.array([0.97, 0.93, 0.84], np.float32)             # 暖色纸张
    M.backdrop_register(fr, al * 0.55)
    for (x0, y0, x1, y1, th) in hls:
        e = eo((t - th) / 0.6)
        if e <= 0: continue
        X0, Y0 = x0 * iw * s - ox, y0 * ih * s - oy; X1, Y1 = x1 * iw * s - ox, y1 * ih * s - oy
        xe = X0 + (X1 - X0) * e
        xa, xb, ya, yb = int(max(X0, 0)), int(min(xe, w)), int(max(Y0, 0)), int(min(Y1, h))
        if xb > xa and yb > ya:
            fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - 0.42) + np.array([1.0, 0.82, 0.30], np.float32) * 0.42
            fr[min(yb, int(h) - 1):min(yb + 3, int(h)), xa:xb] = np.array([0.80, 0.52, 0.12], np.float32)
    x0, y0 = VW / 2 - w / 2, cy - h / 2
    sh = np.zeros((int(h) + 80, int(w) + 80), np.float32); sh[40:-40, 40:-40] = 1
    cv.img_mul(1 - cv2.GaussianBlur(sh, (0, 0), 18) * 0.6 * al, x0 - 40, y0 - 28)
    cv.over(np.clip(fr, 0, 1), np.full((int(h), int(w)), al, np.float32), x0, y0)
    for (mx0, my0, mx1, my1, th, col) in marks:
        e = eo((t - th) / 0.4)
        if e <= 0: continue
        X0, Y0 = x0 + mx0 * iw * s - ox, y0 + my0 * ih * s - oy; X1, Y1 = x0 + mx1 * iw * s - ox, y0 + my1 * ih * s - oy
        cv.rrect(max(X0, x0 + 4), max(Y0, y0 + 4), min(X1, x0 + w - 4), min(Y1, y0 + h - 4), 6, col, al * e, fill=False, th=4)
    cv.rrect(x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1, 2, GOLD_D, al * 0.5, fill=False, th=2)
    txt, fs = M.fit_credit(cap or capof(name), M.credit_text(name))
    cv.text(txt, VW / 2, y0 + h + 30, fs, 'sans_light', col=(0.62, 0.60, 0.58), a=al * 0.9)


# 美国点阵地图（Natural Earth 陆地遮罩，公有领域）：world_flat 取北美一块
CITY = {'奥马哈': (41.26, -95.94), '得梅因': (41.59, -93.62), '堪萨斯城': (39.12, -94.82), '达拉斯': (33.09, -96.89),
        '奥斯汀': (30.51, -97.82), '盐湖城': (40.76, -111.89), '休斯敦': (29.76, -95.37), '波士顿': (42.36, -71.06)}
US = dict(lon=(-126, -66), lat=(23, 50.5), step=0.9, dot=2.6)


def usmap(cv, t, a, x0=70, y0=890, w=940, h=430, sites=(), arcs=(), lon=None, lat=None, step=None):
    """sites = [(城市, 出现系数, 颜色, 标签方位)]；arcs = [(城市, 城市, 进度, 颜色)]"""
    kw = dict(US)
    if lon: kw['lon'] = lon
    if lat: kw['lat'] = lat
    if step: kw['step'] = step
    world_flat(cv, t, a, x0=x0, y0=y0, w=w, h=h, lon=kw['lon'], lat=kw['lat'], step=kw['step'], dot=kw['dot'],
               sites=[(*CITY[c], c, k, col, side) for c, k, col, side in sites],
               arcs=[(CITY[p], CITY[q], k, col) for p, q, k, col in arcs])


def us_xy(nm, x0=70, y0=890, w=940, h=430, lon=None, lat=None):
    lon = lon or US['lon']; lat = lat or US['lat']
    la, lo = CITY[nm]
    return x0 + (lo - lon[0]) / (lon[1] - lon[0]) * w, y0 + (lat[1] - la) / (lat[1] - lat[0]) * h


def check_art(cv, cx, cy, s, a, amount='$55,000,000', rot=-0.04):
    """示意：一张空白支票（只有金额，不画任何真实名称、签名或银行标识）"""
    if a <= 0.004: return
    w, h = 720 * s, 300 * s
    cr, sr = math.cos(rot), math.sin(rot)
    def R(x, y): return (cx + x * cr - y * sr, cy + x * sr + y * cr)
    P = [R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)]
    cv.fillpoly(P, C(232, 226, 205), a)
    cv.poly(P + [P[0]], GOLD_D, a, 3)
    for yy in (-40, 30, 95):
        cv.line(R(-w / 2 + 50 * s, yy * s), R(w / 2 - 300 * s if yy == -40 else w / 2 - 50 * s, yy * s), C(150, 140, 120), a, 2)
    q = R(w / 2 - 150 * s, -40 * s)
    cv.rrect(q[0] - 120 * s, q[1] - 34 * s, q[0] + 120 * s, q[1] + 26 * s, 6, C(250, 246, 230), a)
    cv.text(amount, q[0], q[1] - 6 * s, int(36 * s), 'mono', col=INKD, a=a)
    p = R(-w / 2 + 60 * s, -h / 2 + 40 * s); cv.text('PAY TO THE ORDER OF', p[0], p[1], max(19, int(20 * s)), 'corm', col=C(110, 100, 80), a=a, anchor='l')
    p = R(w / 2 - 40 * s, h / 2 - 30 * s); cv.text('支票（示意）', p[0], p[1], max(18, int(20 * s)), 'sans_light', col=C(110, 100, 80), a=a, anchor='r')


def store_box(cv, cx, cy, s, a, sign, col=GOLD, sub=None, glow=0.0):
    """示意：一栋卖场（方盒子 + 招牌 + 门），不画真实店面"""
    if a <= 0.004: return
    w, h = 300 * s, 180 * s
    x0, y0 = cx - w / 2, cy - h / 2
    cv.rect(x0, y0, x0 + w, y0 + h, (0.12, 0.11, 0.10), a)
    cv.rrect(x0, y0, x0 + w, y0 + h, 4, col, a * 0.8, fill=False, th=2, glow=glow)
    cv.rect(x0 + 20 * s, y0 + 18 * s, x0 + w - 20 * s, y0 + 64 * s, col * 0.35, a)
    cv.text(sign, cx, y0 + 41 * s, int(28 * s), 'sans_bold', col=GOLD_L if col is GOLD else CREAM, a=a)
    for j in range(4):
        xx = x0 + 30 * s + j * 64 * s
        cv.rect(xx, y0 + 88 * s, xx + 44 * s, y0 + 130 * s, C(60, 72, 84), a)
    cv.rect(cx - 26 * s, y0 + 120 * s, cx + 26 * s, y0 + h, CHOC, a)
    if sub: cv.text(sub, cx, y0 + h + 34, 26, 'sans_med', col=CREAM, a=a)


def no_list(cv, t, items, x, y0, dy, a, size=44):
    """“没有……”清单：每项出现后打一个红叉；items = [(文字, 出现时刻)]，整组以 x 为中心"""
    for j, (txt, tw) in enumerate(items):
        k = eo((t - tw + 0.1) / 0.35)
        if k <= 0: continue
        y = y0 + j * dy
        tw_ = text_size(txt, 'serif_black', size)[0]
        cv.text(txt, x + 30, y, size, 'serif_black', col=CREAM, a=a * k, scale=1.12 - 0.12 * k)
        cross(cv, x + 30 - tw_ / 2 - 46, y, 18, a * eo((t - tw - 0.2) / 0.3), th=7)


def pct_bars(cv, t, rows, a, x0=330, x1=900, y0=960, dy=130, vmax=50.0, size=46, lab=32):
    """横向百分比柱：rows = [(标签, 数值, 显示文字, 出现时刻, 颜色)]；数值文字在柱子右端外侧"""
    for j, (lb, v, txt, ts, col) in enumerate(rows):
        e = eexp((t - ts) / 1.0)
        if e <= 0: continue
        y = y0 + j * dy
        cv.text(lb, x0 - 26, y, lab, 'sans_bold', col=CREAM, a=a * min(1, e * 2), anchor='r')
        L = (x1 - x0) * (v or 0) / vmax * e
        gbar(cv, x0, y - 30, x0 + max(L, 2), y + 30, col, a, horizontal=True, glow=0.12, sheen_t=t - ts)
        cv.text(txt, x0 + L + 20, y, size, 'sans_bold', col=GOLD_L if col is GOLD else CREAM, a=a * min(1, e * 2), anchor='l', shadow=0.6)


PILLARS = [('好生意', 'A GOOD BUSINESS'), ('好价钱', 'THE RIGHT TERMS'), ('对的人', 'THE RIGHT PERSON')]


def three_pillars(cv, t, a, tws, y=1060, hl=None, size=58, red=None):
    """全片主线：三块金边牌子依次落下；red：第几块变红（风波出在“人”上）的系数"""
    for j, ((cn, en), tw) in enumerate(zip(PILLARS, tws)):
        k = eo((t - tw + 0.15) / 0.45)
        if k <= 0: continue
        x = VW / 2 + (j - 1) * 330
        yy = y + 30 * (1 - k)
        r = red[1] if (red and red[0] == j) else 0.0
        col = tuple(lerp(g, c, r) for g, c in zip(GOLD, RED_X))
        cv.rrect(x - 150, yy - 95, x + 150, yy + 95, 16, (0.07, 0.06, 0.05), a * k * 0.92)
        cv.rrect(x - 150, yy - 95, x + 150, yy + 95, 16, col, a * k * 0.85, fill=False, th=2 + 2 * r, glow=0.15 * k)
        if r >= 0.5: cv.text(cn, x, yy - 18, size, 'serif_black', col=RED_X, a=a * k, glow=0.12)
        else: cv.text(cn, x, yy - 18, size, 'serif_black', gold=True, a=a * k, glow=0.12)
        cv.text(en, x, yy + 52, 19, 'corm', col=GOLD, a=a * k * 0.9, track=0.12)


def stock_ring(cv, t, cx, cy, R, a, k90, k10, lab90='90%', sub90='伯克希尔 · 现金', lab10='10%', sub10='路易和儿子们'):
    """股权圆环：九成（金）+ 一成（奶油色）"""
    if a <= 0.004 or k90 <= 0: return
    e = eexp(k90)
    cv.arc((cx, cy), R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.9 * e, GOLD, a, 40)
    if k10 > 0: cv.arc((cx, cy), R, -math.pi / 2 + 2 * math.pi * 0.9 + 0.03, -math.pi / 2 + 2 * math.pi * (0.9 + 0.1 * eexp(k10)) - 0.03, CREAM, a, 40)
    cv.text(lab90, cx, cy - 14, 54, 'oswald', col=GOLD_L, a=a * min(1, k90 * 2))
    cv.text(sub90, cx, cy + 36, 22, 'sans_med', col=CREAM, a=a * min(1, k90 * 2))
    if k10 > 0:
        cv.text(lab10 + ' · ' + sub10, cx, cy + R + 52, 26, 'sans_bold', col=CREAM, a=a * k10)


def generations(cv, t, a, ks, y0=930, hl=None, extra=None, dy=125, size=36):
    """布鲁姆金家几代人：B 太太 → 路易 → 罗恩、欧文 →（第三代、第四代）；ks 为各层出现系数"""
    rows = [[('B 太太', '罗丝 · 1893–1998')], [('路易', 'B 太太的儿子')], [('罗恩', ''), ('欧文', '')]]
    if extra: rows.append(extra)
    ys = [y0 + j * dy for j in range(len(rows))]
    for j, row in enumerate(rows):
        k = ks[j] if j < len(ks) else 0
        if k <= 0: continue
        n = len(row)
        for i, (nm, sub) in enumerate(row):
            x = VW / 2 + (i - (n - 1) / 2) * 280
            on = hl is None or hl == j
            node(cv, x, ys[j] + 14 * (1 - k), nm, a * k * (1 if on else 0.55), col=GOLD if on else GREY, size=size, w=230, sub=sub or None)
            if j:
                for pi in range(len(rows[j - 1])):
                    px = VW / 2 + (pi - (len(rows[j - 1]) - 1) / 2) * 280
                    hp = size * 2.1 + (size * 0.9 if rows[j - 1][pi][1] else 0); hc = size * 2.1 + (size * 0.9 if sub else 0)   # 框高同 node()
                    cv.line((px, ys[j - 1] + hp / 2 + 5), (x, ys[j] - hc / 2 - 5), GOLD_D, a * k * 0.7, 2)          # 连线只在框与框之间，不进框、不穿字


def phone(cv, t, cx, cy, a, k=1.0):
    """示意：手机比价（不画任何真实 App 或商标）"""
    if a <= 0.004: return
    w, h = 230, 400
    cv.rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 30, (0.08, 0.08, 0.1), a)
    cv.rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 30, SILVER, a * 0.8, fill=False, th=3)
    for j, (p, col) in enumerate((('$1,299', CREAM), ('$1,249', CREAM), ('$1,199', GOLD_L))):
        kk = eo((k * 3 - j) / 1.0)
        if kk <= 0: continue
        y = cy - 110 + j * 100
        cv.rrect(cx - 90, y - 36, cx + 90, y + 36, 10, (0.15, 0.15, 0.18), a * kk)
        cv.text(p, cx, y, 34, 'sans_bold', col=col, a=a * kk)
    cv.text('比价（示意）', cx, cy + h / 2 + 30, 22, 'sans_light', col=GREY, a=a)


# ======================================================================== 开场
P1 = 'doc_proposal1'; P2 = 'doc_proposal2'
HL_DATE = (0.58, 0.082, 0.77, 0.099)
HL_90 = (0.142, 0.264, 0.178, 0.283)
HL_AMT = (0.49, 0.262, 0.58, 0.284)
HL_10 = (0.66, 0.264, 0.77, 0.283)
HL_RET = (0.142, 0.281, 0.86, 0.299)


def shot_hook(cv, t):
    # h1：1983-08-30，53 岁生日，去见家具店老板；提议书只有一页多一点
    t0, t1 = S('h1') - 0.6, S('h2') + 0.1
    a = A(t, t0 + 0.3, t1, 0.6, 0.3)
    if a > 0:
        tb = WT('h1', '他带去')
        docview(cv, P1, t, t0 + 0.3, t1 + 0.5, [(t0, 0.67, 0.09, 0.42), (tb - 0.4, 0.62, 0.10, 0.48), (tb + 1.2, 0.5, 0.42, 1.02)],
                hls=[HL_DATE + (WT('h1', '一九八三年') + 0.2,)], a=a, cap='1983 年 8 月 30 日，巴菲特写给 B 太太一家的收购提议书')
        k = appear(t, 'h1', '一九八三年', lead=0.3)
        ko, kn = swap(t, tb)
        if k > 0 and ko > 0:
            cv.text('1983 · 8 · 30', VW / 2, 990, 104, 'oswald', col=GOLD_L, a=a * k * ko, glow=0.15)
            chip(cv, '巴菲特 53 岁生日', VW / 2, 1115, 34, a * appear(t, 'h1', '五十三岁') * ko, col=GOLD)
            cv.text('去见一位家具店老板', VW / 2, 1230, 42, 'serif_black', col=CREAM, a=a * appear(t, 'h1', '生日这天') * ko)
        if kn > 0:
            cv.text('收购提议书', VW / 2, 1000, 56, 'serif_black', col=CREAM, a=a * kn)
            cv.text('只有一页多一点', VW / 2, 1110, 78, 'serif_black', gold=True, a=a * appear(t, 'h1', '只有'), glow=0.2)
        source(cv, '资料：伯克希尔 2013 年致股东信、年报所附提议书原件', a, y=1462)
    # h2：现金 5535 万美元，买下九成
    t0, t1 = S('h2') - 0.3, S('h3') + 0.1
    a = A(t, t0, t1, 0.3, 0.3)
    if a > 0:
        tm = WT('h2', '五千五百')
        docview(cv, P1, t, t0 - 0.4, t1 + 0.4, [(t0, 0.5, 0.42, 1.02), (tm - 0.6, 0.40, 0.275, 0.56), (t1, 0.42, 0.275, 0.50)],
                hls=[HL_AMT + (tm,), HL_90 + (WT('h2', '九成'),)], a=a, cap='提议书第 (2) 条：现金买下 90% 的股份', fi=0.25)
        k = appear(t, 'h2', '写得很清楚', lead=0.2)
        if k > 0: cv.text('上面写得很清楚', VW / 2, 930, 32, 'sans_med', col=CREAM, a=a * k)
        money(cv, t, tm, '$5535 万', 330, 1120, 100, a, sub='现金')
        money(cv, t, WT('h2', '九成'), '90%', 780, 1120, 100, a, sub='这家店的股份')
        source(cv, '资料：1983 年收购提议书原件', a, y=1462)
    # h3：没有审计，没有盘点库存，也没有查产权
    t0, t1 = S('h3') - 0.3, S('h4') + 0.1
    a = A(t, t0, t1, 0.3, 0.3)
    if a > 0:
        docview(cv, P2, t, t0 - 0.4, t1 + 0.4, [(t0, 0.5, 0.40, 1.0), (t1, 0.5, 0.36, 0.86)], a=a, cap='提议书第 2 页', fi=0.25)
        no_list(cv, t, [('没有审计', WT('h3', '没有审计')), ('没有盘点库存', WT('h3', '没有盘点')), ('也没有查产权', WT('h3', '也没有查'))],
                VW / 2, 990, 135, a, size=60)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # h4：卖家：89 岁、没上过一天学的俄国移民；一个字没改
    t0, t1 = S('h4') - 0.3, S('h5') + 0.1
    a = A(t, t0, t1, 0.3, 0.3)
    if a > 0:
        tw = WT('h4', '她一个字')
        vseq(cv, t, t0, tw + 0.25, [('loc_ru1', dict(cap='俄罗斯帝国的村庄（1909）'))], a)
        docview(cv, P2, t, tw - 0.2, t1 + 0.4, [(tw - 0.2, 0.47, 0.50, 0.95), (t1, 0.47, 0.60, 0.82)],
                marks=[(0.13, 0.44, 0.82, 0.49, tw + 0.5, GOLD_L)], a=a, cap='提议书签字页：B 太太签了名', fi=0.4)
        ko, kn = swap(t, tw)
        k = appear(t, 'h4', '八十九岁', lead=0.15)
        if k > 0 and ko > 0:
            cv.text('89', VW / 2 - 50, 1040, 190, 'oswald', col=GOLD_L, a=a * k * ko, glow=0.2, scale=1.2 - 0.2 * k)
            cv.text('岁', VW / 2 + 110, 1080, 60, 'serif_black', col=CREAM, a=a * k * ko)
            chip(cv, '俄国移民', VW / 2 - 190, 1260, 36, a * appear(t, 'h4', '俄国移民') * ko, col=CREAM)
            chip(cv, '没上过一天学', VW / 2 + 170, 1260, 36, a * appear(t, 'h4', '没上过', lead=0.75) * ko, col=RED_X)
        if kn > 0:
            cv.text('一个字没改', VW / 2, 1080, 100, 'serif_black', gold=True, a=a * kn, glow=0.25, scale=1.12 - 0.12 * kn)
            cv.text('就接受了', VW / 2, 1220, 48, 'serif_black', col=CREAM, a=a * appear(t, 'h4', '就接受'))
        source(cv, '资料：伯克希尔 1983、2013 年致股东信', a, y=1462)
    # h5：不到六年，她辞职出走，在隔壁开店，跟自己创办的家具城抢生意
    t0, t1 = S('h5') - 0.3, S('h6') + 0.1
    a = A(t, t0, t1, 0.3, 0.3)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_swatch2', dict(cap='地毯样块（约 1960 年宣传片）')), ('cp_hall', dict(cap='铺了地毯的门厅（约 1960 年宣传片）'))], a,
             bounds=[WT('h5', '在隔壁')])
        k = appear(t, 'h5', '不到六年', lead=0.15)
        if k > 0: chip(cv, '不到六年', VW / 2, 925, 34, a * k, col=RED_X)
        store_box(cv, 290, 1120, 0.85, a * appear(t, 'h5', '辞职出走'), 'NFM', col=GOLD, sub='她亲手创办的家具城')
        k2 = appear(t, 'h5', '在隔壁')
        if k2 > 0:
            store_box(cv, 790, 1120 + 30 * (1 - k2), 0.85, a * k2, '她的新店', col=RED_X, glow=0.25)
            cv.text('隔壁', VW / 2, 1040, 32, 'sans_bold', col=CREAM, a=a * k2)
            arrow(cv, (470, 1090), (610, 1090), a * k2, RED_X, k=k2)
            cv.text('示意', 950, 1235, 20, 'sans_light', col=GREY, a=a * k2)
        k3 = appear(t, 'h5', '抢生意')
        if k3 > 0: cv.text('抢生意', VW / 2, 1340, 72, 'serif_black', col=RED_X, a=a * k3, glow=0.15, scale=1.2 - 0.2 * k3)
        source(cv, '资料：伯克希尔 1989、1992 年致股东信', a, y=1462)
    # h6：看走了眼，还是看得太准？
    t0, t1 = S('h6') - 0.3, S('h7') + 0.1
    a = A(t, t0, t1, 0.3, 0.35)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(cap='沃伦·巴菲特'))], a)
        big_q(cv, t, '看走了眼？', 1020, WT('h6', '看走了眼'), 86, a, col=CREAM)
        big_q(cv, t, '还是看得太准？', 1180, WT('h6', '还是'), 86, a)
    # h7：2026 年夏天，95 岁接受专访：买公司最要紧的三件事
    t0, t1 = win2('h7')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cnbc_two1', dict(cap='CNBC 专访现场（2026-07-15）', focus=(0.72, 0.5)))], a)
        k = appear(t, 'h7', '二零二六年', lead=0.2)
        if k > 0:
            cv.text('1983', 290, 980, 84, 'oswald', col=GREY, a=a * k)
            arrow(cv, (420, 980), (640, 980), a * k, GOLD, k=appear(t, 'h7', '九十五岁', d=0.6))
            cv.text('2026', 790, 980, 84, 'oswald', col=GOLD_L, a=a * appear(t, 'h7', '九十五岁'), glow=0.15)
        chip(cv, 'CNBC 专访 · 2026 年 7 月', VW / 2, 1110, 32, a * appear(t, 'h7', '专访'), col=GOLD)
        k3 = appear(t, 'h7', '买公司')
        if k3 > 0: cv.text('买公司，最要紧的三件事', VW / 2, 1250, 48, 'serif_black', col=CREAM, a=a * k3)
        source(cv, '资料：CNBC 专访巴菲特（2026-07-15）', a, y=1462)
    # h8：好生意、好价钱、对的人；风波偏偏出在“人”上；故事从这位老太太说起
    t0, t1 = S('h8') - 0.45, CH['title'][0] + 0.02
    a = A(t, t0, t1, 0.4, 0.25)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo2', dict(cap='NFM 得州店卖场（2015）', src=0.0)), ('op_flags', dict(cap='NFM 得州店开业，布鲁姆金家与员工（2015）', src=4.0)),
                             ('c_rb_pac', dict(focus=(0.5, 0.5)))], a, bounds=[WT('h8', '这三样'), WT('h8', '故事')])
        Tst = WT('h8', '故事')
        ko, kn = swap(t, Tst)
        if ko > 0:
            ren = eo((t - WT('h8', '那场风波') + 0.1) / 0.5)
            three_pillars(cv, t, a * ko, [WT('h8', '好生意'), WT('h8', '好价钱'), WT('h8', '对的人')], y=1050, red=(2, ren))
            k = appear(t, 'h8', '这三样')
            if k > 0: cv.text('内布拉斯加家具城，三样都占了', VW / 2, 1250, 42, 'serif_black', gold=True, a=a * k * ko * (1 - ren), glow=0.12)
            if ren > 0: cv.text('风波，偏偏出在“人”上', VW / 2, 1250, 42, 'serif_black', col=RED_X, a=a * ren * ko)
        if kn > 0:
            cv.text('故事，要从这位老太太说起', VW / 2, 1100, 52, 'serif_black', gold=True, a=a * kn, glow=0.15)
        source(cv, '资料：CNBC 专访巴菲特（2026-07-15）', a * ko, y=1462)


def shot_title(cv, t):
    t0, t1 = CH['title'][0], CH['ch1'][0] + 0.3
    a = env(t, t0, t1, 0.02, 0.35)               # 片名先退，第一章章节卡的金线再长出来（线不穿片名字）
    if a <= 0: return
    p = t - t0
    with FULLB(cv):
        flash = math.exp(-p * 5.0)
        check_art(cv, VW / 2, 690, 1.05, a * eo(p / 0.35), rot=-0.05 + 0.02 * eo(p / 1.5))
        R = 60 + p * 900
        cv.circle((VW / 2, 690), R, GOLD, a * math.exp(-p * 2.2) * 0.8, 3)
        cv.glow_dot((VW / 2, 690), 220, GOLD, a * flash * 0.9)
        k = eo((p - 0.15) / 0.6)
        cv.text('一张支票，', VW / 2, 1010, 104, 'serif_black', col=CREAM, a=a * k, scale=1.08 - 0.08 * k, shadow=0.8)
        cv.text('换一句话', VW / 2, 1140, 116, 'serif_black', gold=True, a=a * eo((p - 0.3) / 0.6), glow=0.3)
        cv.text('巴菲特与内布拉斯加家具城', VW / 2, 1270, 50, 'serif_semi', col=CREAM, a=a * eo((p - 0.1) / 0.4))
        cv.text('A CHECK FOR HER WORD', VW / 2, 1350, 26, 'corm', col=GOLD, a=a * eo((p - 0.9) / 0.6), track=0.35)


# ======================================================================== 第一章：五百美元
def shot_ch1(cv, t):
    # c1a：罗丝·布鲁姆金，B 太太；23 岁，说服边境守卫，离开俄国去美国
    t0, t1 = win2('c1a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_ru2', dict(cap='俄罗斯帝国的村庄（1909）')), ('eu_ship', dict(cap='横渡大西洋的移民（1921 年教育片，搬演）'))], a,
             bounds=[WT('c1a', '离开俄国')])
        k = appear(t, 'c1a', '罗丝')
        if k > 0:
            cv.text('罗丝·布鲁姆金', VW / 2, 960, 64, 'serif_black', gold=True, a=a * k, glow=0.12)
            cv.text('ROSE BLUMKIN · 大家叫她 B 太太', VW / 2, 1040, 28, 'sans_med', col=GOLD, a=a * appear(t, 'c1a', '大家叫她'), track=0.04)
        k2 = appear(t, 'c1a', '二十三岁')
        if k2 > 0: chip(cv, '23 岁 · 说服边境守卫放行', VW / 2, 1150, 34, a * k2, col=CREAM)
        k3 = appear(t, 'c1a', '离开俄国')
        if k3 > 0:
            node(cv, 290, 1290, '俄国', a * k3, col=CREAM, size=36, w=220)
            arrow(cv, (420, 1290), (650, 1290), a * k3, GOLD, k=appear(t, 'c1a', '去了美国', d=0.6))
            node(cv, 790, 1290, '美国', a * appear(t, 'c1a', '去了美国'), col=GOLD, size=36, w=220)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1b：没上过学，不会英语；大女儿放学回家教她
    t0, t1 = win2('c1b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('eu_wait', dict(cap='初到美国的移民（1921 年教育片，搬演）'))], a)
        ko, kn = swap(t, WT('c1b', '英语，是'))
        chip(cv, '没上过一天学', 300, 960, 38, a * appear(t, 'c1b', '没上过') * ko, col=RED_X)
        chip(cv, '不会英语', 780, 960, 38, a * appear(t, 'c1b', '也不会', lead=0.5) * ko, col=RED_X)
        if kn > 0:
            person(cv, 330, 1180, 2.2, a * kn, CREAM)
            person(cv, 470, 1200, 1.5, a * kn, GOLD_L)
            for j, ch_ in enumerate('ABC'):
                kk = eo((t - WT('c1b', '一个一个') - j * 0.25) / 0.35)
                if kk > 0:
                    cv.rrect(590 + j * 110, 1110, 680 + j * 110, 1200, 10, GOLD * 0.35, a * kk)
                    cv.text(ch_, 635 + j * 110, 1155, 54, 'playfair', col=GOLD_L, a=a * kk)
            cv.text('大女儿每天放学回家，一个词一个词地教', VW / 2, 1340, 34, 'sans_med', col=CREAM, a=a * appear(t, 'c1b', '大女儿'))
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1c：卖旧衣服攒下 500 美元；1937 年在奥马哈开店：内布拉斯加家具城 NFM
    t0, t1 = win2('c1c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_omaha1915', dict(cap='奥马哈的商店街（1915 年前后）')), ('loc_loans', dict(cap='奥马哈道格拉斯街（1938）'))], a,
             bounds=[WT('c1c', '一九三七')])
        ko, kn = swap(t, WT('c1c', '取名'))
        k = appear(t, 'c1c', '卖了很多年')
        if k > 0 and ko > 0:
            cv.text('卖了很多年旧衣服', VW / 2, 950, 40, 'serif_black', col=CREAM, a=a * k * ko)
            money(cv, t, WT('c1c', '五百美元'), '$500', 300, 1140, 110, a * ko, sub='攒下的全部本钱')
            k2 = appear(t, 'c1c', '一九三七')
            if k2 > 0:
                cv.text('1937', 790, 1110, 100, 'oswald', col=GOLD_L, a=a * k2 * ko, glow=0.1)
                cv.text('奥马哈 · 开店', 790, 1200, 30, 'sans_med', col=CREAM, a=a * k2 * ko)
        if kn > 0:
            cv.text('Nebraska Furniture Mart', VW / 2, 1020, 52, 'playfair', col=GOLD_L, a=a * kn)
            cv.text('内布拉斯加家具城', VW / 2, 1130, 56, 'serif_black', col=CREAM, a=a * kn)
            chip(cv, '简称 NFM', VW / 2, 1250, 36, a * appear(t, 'c1c', '简称'), col=GOLD)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1d：没有好地段、没有独家的货、对手是有钱的老店；只有一招：卖得便宜
    t0, t1 = win2('c1d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_sa_furn', dict(cap='一家旧家具店（1939 年，得州圣安东尼奥）')), ('loc_brandeis', dict(cap='奥马哈的布兰代斯百货（1938）'))], a,
             bounds=[WT('c1d', '对手')])
        ko, kn = swap(t, WT('c1d', '她只有'))
        for j, (s_, tw) in enumerate((('没有好地段', '没有好地段'), ('没有独家的货', '没有独家'), ('对手：有钱的老店', '对手'))):
            k = appear(t, 'c1d', tw, lead=0.1 if j < 2 else 0.5)
            if k > 0 and ko > 0:
                y = 990 + j * 110
                cv.text(s_, VW / 2 + 30, y, 46, 'serif_black', col=CREAM, a=a * k * ko)
                cross(cv, VW / 2 + 30 - text_size(s_, 'serif_black', 46)[0] / 2 - 46, y, 16, a * k * ko, th=6)
        if kn > 0:
            cv.text('她只有一招', VW / 2, 1010, 44, 'sans_med', col=CREAM, a=a * kn)
            k2 = appear(t, 'c1d', '卖得便宜')
            cv.text('卖得便宜', VW / 2, 1180, 120, 'serif_black', gold=True, a=a * k2, glow=0.3, scale=1.1 - 0.1 * k2)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1e：本钱用光，卖掉自家家具电器，一分不少还了债
    t0, t1 = win2('c1e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_chanute', dict(cap='开在自家门口的旧家具店（1940 年，堪萨斯州）'))], a)
        k0 = appear(t, 'c1e', '本钱就用光')
        if k0 > 0: chip(cv, '开张没多久，本钱用光', VW / 2, 925, 32, a * k0, col=RED_X)
        k = appear(t, 'c1e', '自己家里')
        if k > 0:
            hx, hy = 290, 1130
            cv.fillpoly([(hx - 120, hy - 20), (hx, hy - 120), (hx + 120, hy - 20)], GOLD * 0.5, a * k)
            cv.rect(hx - 100, hy - 20, hx + 100, hy + 110, (0.14, 0.12, 0.10), a * k)
            cv.rrect(hx - 100, hy - 20, hx + 100, hy + 110, 4, GOLD_D, a * k, fill=False, th=2)
            cv.text('家里的家具、电器', hx, hy + 160, 30, 'sans_med', col=CREAM, a=a * k)
        k2 = appear(t, 'c1e', '按约定')
        if k2 > 0:
            arrow(cv, (440, 1130), (620, 1130), a * k2, GOLD, k=k2)
            cv.text('$', 790, 1110, 120, 'sans_bold', gold=True, a=a * k2, glow=0.2)
            cv.text('一分不少，还清欠债', 790, 1290, 34, 'sans_bold', col=GOLD_L, a=a * appear(t, 'c1e', '按约定'))
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1f：同行逼厂商断货；她从别处进货，照样降价
    t0, t1 = win2('c1f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('al_chair', dict(cap='1950 年代的家具（1958 年影片）')), ('cp_sweep', dict(cap='地毯（约 1960 年宣传片）'))], a,
             bounds=[WT('c1f', '她就')])
        y = 1050
        k1 = appear(t, 'c1f', '坐不住'); k2 = appear(t, 'c1f', '逼着厂商'); k3 = appear(t, 'c1f', '不给她')
        node(cv, 170, y, '奥马哈同行', a * k1, col=GREY, size=30, w=240)
        arrow(cv, (295, y), (395, y), a * k1, GREY, k=k2)
        node(cv, 530, y, '家具、地毯厂商', a * k2, col=CREAM, size=30, w=250)
        node(cv, 910, y, 'B 太太', a * k3, col=GOLD, size=32, w=200)
        if k3 > 0:
            cv.line((660, y), (805, y), RED_X, a * k3, 4); cross(cv, 732, y, 18, a * k3)
            cv.text('不给她供货', 732, y - 56, 26, 'sans_bold', col=RED_X, a=a * k3)
        k4 = appear(t, 'c1f', '想方设法')
        if k4 > 0: cv.text('她从别处进货，照样大幅降价', VW / 2, 1250, 46, 'serif_black', gold=True, a=a * k4, glow=0.1)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1g：被告上法庭：卖得比厂商规定的最低价还低（“公平贸易法”）
    t0, t1 = win2('c1g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_slipper', dict(cap='地毯（约 1960 年宣传片）')), ('cp_swatch3', dict(cap='地毯样块（约 1960 年宣传片）'))], a,
             bounds=[WT('c1g', '违反了')])
        k = appear(t, 'c1g', '告上法庭')
        if k > 0: chip(cv, '被告上法庭', VW / 2, 925, 34, a * k, col=RED_X)
        price_tag(cv, 330, 1120, 1.0, a * appear(t, 'c1g', '最低价'), '最低价', sub='厂商规定', col=GREY)
        price_tag(cv, 760, 1150, 1.1, a * appear(t, 'c1g', '还低'), '更低', sub='B 太太', col=COST_R, rot=0.05)
        k3 = appear(t, 'c1g', '违反了', lead=0.25)
        if k3 > 0: cv.text('违反“公平贸易法”', VW / 2, 1340, 40, 'serif_black', col=CREAM, a=a * k3)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1h：官司全赢；法官买走 1400 美元地毯
    t0, t1 = win2('c1h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_hall', dict(cap='铺了地毯的门厅（约 1960 年宣传片）'))], a)   # 宣传片里扫地毯的女演员不放在讲 B 太太的句子下
        k4 = appear(t, 'c1h', '赢了')
        if k4 > 0: cv.text('官司全赢', VW / 2, 1000, 96, 'serif_black', gold=True, a=a * k4, glow=0.25, scale=1.1 - 0.1 * k4)
        k5 = appear(t, 'c1h', '一千四百', lead=0.25)
        if k5 > 0:
            cv.text(counter(0, 1400, t, WT('c1h', '一千四百'), 1.0, lambda v: f'${v:,.0f}'), VW / 2, 1180, 96, 'sans_bold', gold=True, a=a * k5, glow=0.15)
            cv.text('法官从她那儿买走的地毯', VW / 2, 1290, 36, 'sans_med', col=CREAM, a=a * k5)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c1i：二战；儿子路易：诺曼底登陆后在奥马哈海滩作战，突出部战役负伤，紫心勋章；1945 年 11 月回家
    t0, t1 = win2('c1i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_jaws', dict(cap='1944 年 6 月，诺曼底奥马哈海滩')), ('c_bulge', dict(cap='突出部战役中的美军（1944 年冬）')),
                             ('loc_purple', dict(cap='紫心勋章', fit='contain')), ('loc_omaha_a', dict(cap='奥马哈街头（1938）'))], a,
             bounds=[WT('c1i', '后来在突出部'), WT('c1i', '得了紫心'), WT('c1i', '一九四五年')])
        k = appear(t, 'c1i', '二战')
        if k > 0: chip(cv, '二战拖慢了生意', VW / 2, 925, 30, a * k * (1 - appear(t, 'c1i', '唯一的儿子', lead=-0.1)), col=CREAM)
        k1 = appear(t, 'c1i', '唯一的儿子')
        if k1 > 0:
            cv.text('路易·布鲁姆金', VW / 2, 950, 56, 'serif_black', gold=True, a=a * k1, glow=0.1)
            cv.text('B 太太唯一的儿子 · 美国陆军四年', VW / 2, 1020, 28, 'sans_med', col=CREAM, a=a * k1)
        tline(cv, t, a, [('1944', '诺曼底登陆后\n奥马哈海滩', WT('c1i', '诺曼底') - 0.1, None),
                         ('1944–45', '突出部战役\n负伤', WT('c1i', '后来在突出部') - 0.1, RED_X),
                         ('紫心', '勋章', WT('c1i', '得了紫心') - 0.1, GOLD_L),
                         ('1945.11', '回到家\n回到店里', WT('c1i', '一九四五年') - 0.1, None)], y=1170, x0=60, x1=1020)
        source(cv, '资料：伯克希尔 2020 年致股东信', a, y=1462)
    # c1j：1946 年底，净资产 7.2 万美元；现金 50 美元；“不是印错了”
    t0, t1 = win2('c1j')
    a = A(t, t0, t1)
    if a > 0:
        t72 = WT('c1j', '七点二万'); t50 = WT('c1j', '五十美元')
        docview(cv, 'doc_bs1946', t, t0, t1, [(t0, 0.5, 0.11, 0.70), (t72 - 0.5, 0.62, 0.76, 0.60), (t50 - 1.4, 0.45, 0.205, 0.62)],
                hls=[(0.73, 0.748, 0.865, 0.772, t72), (0.155, 0.193, 0.30, 0.213, t50 - 0.9), (0.585, 0.193, 0.715, 0.213, t50)],
                a=a, cap='NFM 1946 年 12 月 31 日资产负债表')
        ko, kn = swap(t, WT('c1j', '现金') + 0.75)
        k = appear(t, 'c1j', '一九四六')
        if k > 0 and ko > 0:
            cv.text('1946 年底 · 净资产', VW / 2, 960, 36, 'sans_med', col=CREAM, a=a * k * ko)
            money(cv, t, t72, '$7.2 万', VW / 2, 1110, 110, a * ko)
        if kn > 0:
            cv.text('现金：收银台 + 银行', VW / 2, 960, 36, 'sans_med', col=CREAM, a=a * kn)
            money(cv, t, t50, '$50', VW / 2, 1110, 150, a * kn, col=RED_X)
            k3 = appear(t, 'c1j', '巴菲特特意')
            if k3 > 0: chip(cv, '巴菲特特意注明：不是印错了', VW / 2, 1310, 32, a * k3, col=GOLD_L)
        source(cv, '资料：NFM 1946 年资产负债表；伯克希尔 2013 年年报', a, y=1462)
    # c1k：无价的资产，没记在账上：路易；母子俩不分白天黑夜
    t0, t1 = win2('c1k')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('al_sideboard', dict(cap='1950 年代的家具（1958 年影片）')), ('al_dining', dict(cap='1950 年代的餐桌椅（1958 年影片）'))], a,
             bounds=[WT('c1k', '母子俩')])
        k = appear(t, 'c1k', '无价')
        if k > 0:
            cv.rrect(160, 930, 920, 1150, 16, (0.07, 0.06, 0.05), a * k * 0.9)
            cv.rrect(160, 930, 920, 1150, 16, GOLD, a * k * 0.8, fill=False, th=2, glow=0.1)
            cv.text('账外资产', VW / 2, 980, 30, 'sans_med', col=GREY, a=a * k)
            cv.text('无价 · 路易', VW / 2, 1070, 66, 'serif_black', gold=True, a=a * appear(t, 'c1k', '那就是'), glow=0.15)
        k2 = appear(t, 'c1k', '母子俩')
        if k2 > 0: cv.text('母子俩不分白天黑夜，连周末也在干', VW / 2, 1270, 38, 'serif_black', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 2013 年致股东信', a, y=1462)
    # c1l：做生意的道理归成一句话 → 引语卡“卖得便宜，说真话”
    t0, t1 = win2('c1l')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_card01', dict(cap='NFM 广告片尾（2001）：“这里买更便宜”', focus=(0.5, 0.45)))], a)
        k = appear(t, 'c1l', '做生意的道理', lead=0.2)
        if k > 0: cv.text('B 太太做生意的道理', VW / 2, QL_Y, 32, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qmotto', t, E('c1l') - 0.2, t1, cy=1130, en=40, cn=56, a=a, typing=0.9)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # c1m：1972 年《超级金钱》：这是门好生意 / 那你怎么不买 / 它是私人公司 → 引语卡
    t0, t1 = win2('c1m')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_omaha_c', dict(cap='奥马哈街头（1938）')), ('c_west_omaha', dict(cap='奥马哈西区航拍'))], a,
             bounds=[WT('c1m', '他指着')])
        Tq = E('c1m') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c1m', '一九七二年')
            if k > 0:
                bx, by = 200, 1130
                cv.rrect(bx - 100, by - 140, bx + 100, by + 140, 8, C(70, 40, 30), a * k * ko)
                cv.rrect(bx - 100, by - 140, bx + 100, by + 140, 8, GOLD_D, a * k * ko * 0.8, fill=False, th=2)
                cv.text('SUPERMONEY', bx, by - 60, 26, 'playfair', col=GOLD_L, a=a * k * ko, track=0.06)
                cv.text('《超级金钱》', bx, by, 28, 'serif_semi', col=CREAM, a=a * k * ko)
                cv.text('1972', bx, by + 66, 34, 'oswald', col=GOLD, a=a * k * ko)
            lines = [('他指着', '巴菲特', '“这是门好生意。”', 980), ('作者问', '作者', '“那你怎么不买？”', 1090),
                     ('它是私人', '巴菲特', '“它是私人公司。”', 1200)]
            for sub, who, txt, y in lines:
                kk = appear(t, 'c1m', sub, lead=0.35)
                if kk <= 0: continue
                cv.text(who, 360, y, 26, 'sans_light', col=GOLD if who == '巴菲特' else GREY, a=a * kk * ko, anchor='l')
                cv.text(txt, 450, y, 40, 'serif_semi', col=GOLD_L if who == '巴菲特' else CREAM, a=a * kk * ko, anchor='l')
        qcard(cv, 'qsuper', t, Tq, t1, cy=1130, en=34, cn=44, a=a, typing=1.2)
        source(cv, '资料：亚当·斯密《超级金钱》（1972）；伯克希尔 2013 年致股东信', a, y=1462)
    # c1n：他看中的，到底是什么？
    t0, t1 = S('c1n') - 0.45, CHE('ch1')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_ext', dict(cap='今天的 NFM 得州店（2015）'))], a)
        big_q(cv, t, '他看中的，到底是什么？', 1110, S('c1n'), 64, a)


# ======================================================================== 第二章：学不来的低成本
FIVE = [('一处地方，品种最全', '一处地方'), ('费用最低', '费用最低'), ('量大，进货最精', '量大'), ('毛利和价格远低于对手', '毛利和价格'),
        ('家里人始终在店里', '家里人')]
WHEEL = ['价格低', '顾客多', '进货压价\n费用摊薄', '成本更低']
BARRIERS = [('规模', '一家店的销量，接近全美任何一家家居店的两倍', '第一是'), ('人', '一家人天天守在店里，精打细算，当场拍板', '第二是'),
            ('甘愿少赚', '对手靠四成多毛利过日子，跟着降价就是自断财路', '第三是')]


def wheel(cv, t, a, cx, cy, R, ks, spin=0.0, labels=WHEEL, hub=None):
    """飞轮：四个节点沿圆周排开，箭头首尾相接；spin 越大转得越快"""
    n = len(labels)
    base = -math.pi / 2 + spin
    pts = [(cx + R * math.cos(base + 2 * math.pi * j / n), cy + R * math.sin(base + 2 * math.pi * j / n)) for j in range(n)]
    def gap(j, sg):                              # 箭头弧线从节点框外缘起止（框宽 210、高 88，外加 14 px 留白），不从字底下穿过
        th = base + 2 * math.pi * j / n; hh = 44 + 16 * (len(labels[j].split('\n')) - 1) + 14
        for d in np.arange(0.05, 1.5, 0.01):
            px, py = cx + R * math.cos(th + sg * d), cy + R * math.sin(th + sg * d)
            if abs(px - pts[j][0]) > 119 or abs(py - pts[j][1]) > hh: return d
        return 1.5
    for j in range(n):
        k = ks[j]
        if k <= 0: continue
        th0 = base + 2 * math.pi * j / n + gap(j, 1); th1 = base + 2 * math.pi * (j + 1) / n - gap((j + 1) % n, -1)
        if ks[(j + 1) % n] > 0 or j == n - 1:
            kk = eo(min(k, ks[(j + 1) % n] if j < n - 1 else ks[0]) * 1.0)
            cv.arc((cx, cy), R, th0, th0 + (th1 - th0) * kk, GOLD_D, a * kk * 0.9, 4)
            if kk > 0.95:
                ex, ey = cx + R * math.cos(th1), cy + R * math.sin(th1)
                dx, dy = -math.sin(th1), math.cos(th1)
                cv.fillpoly([(ex + dx * 14, ey + dy * 14), (ex - dx * 2 + dy * 9, ey + dy * -2 - dx * 9), (ex - dx * 2 - dy * 9, ey - dy * 2 + dx * 9)], GOLD_L, a)
    for j, (x, y) in enumerate(pts):
        k = ks[j]
        if k <= 0: continue
        lines = labels[j].split('\n')
        cv.rrect(x - 105, y - 44 - 16 * (len(lines) - 1), x + 105, y + 44 + 16 * (len(lines) - 1), 40, (0.07, 0.06, 0.05), a * k * 0.95)
        cv.rrect(x - 105, y - 44 - 16 * (len(lines) - 1), x + 105, y + 44 + 16 * (len(lines) - 1), 40, GOLD, a * k * 0.85, fill=False, th=2)
        for i, ln in enumerate(lines):
            cv.text(ln, x, y + (i - (len(lines) - 1) / 2) * 38, 32, 'sans_bold', col=CREAM if j else GOLD_L, a=a * k)
    if hub: cv.text(hub, cx, cy, 30, 'sans_med', col=GOLD_L, a=a * min(ks))


def shot_ch2(cv, t):
    # c2a：1983 年一年卖出一亿多美元，全靠奥马哈一家 20 万平方英尺的店；比全城同行加起来还多
    t0, t1 = win2('c2a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('al_sideboard', dict(cap='1950 年代的家具（1958 年影片）', src=4.0)), ('cp_swatch1', dict(cap='地毯样块（约 1960 年宣传片）')),
                             ('st_tx_tvwall', dict(cap='NFM 得州店的电器区（2015）'))], a,
             bounds=[WT('c2a', '全靠'), WT('c2a', '它卖的')])
        k = appear(t, 'c2a', '一亿多', lead=0.25)
        if k > 0:
            cv.text('1983 年 · 一年销售额', 300, 940, 28, 'sans_med', col=CREAM, a=a * k)
            cv.text(counter(0, 1, t, WT('c2a', '一亿多'), 0.8, lambda v: '$1 亿+' if v > 0.99 else f'${v:.1f} 亿'), 300, 1030, 84, 'sans_bold', gold=True, a=a * k, glow=0.15)
        k2 = appear(t, 'c2a', '全靠')
        if k2 > 0:
            store_box(cv, 780, 1010, 0.85, a * k2, 'NFM', sub=None)
            cv.text('奥马哈一家店 · 20 万平方英尺', 780, 1120, 26, 'sans_med', col=CREAM, a=a * appear(t, 'c2a', '二十万'))
        k3 = appear(t, 'c2a', '它卖的')
        if k3 > 0:
            e = eexp((t - WT('c2a', '比奥马哈')) / 1.0)
            gbar(cv, 220, 1360 - 150 * e, 400, 1360, GOLD, a * k3, glow=0.2)
            gbar(cv, 640, 1360 - 115 * e, 860, 1360, BLUE_L * 0.5, a * k3)
            cv.text('NFM', 310, 1180, 30, 'sans_bold', col=GOLD_L, a=a * k3 * min(1, e * 2))
            cv.text('奥马哈所有同行合计', 750, 1215, 26, 'sans_med', col=CREAM, a=a * k3 * min(1, e * 2))
            cv.text('家具、地毯、电器的销量（示意）', VW / 2, 1400, 22, 'sans_light', col=GREY, a=a * k3)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c2b：五条打法
    t0, t1 = win2('c2b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_atrium', dict(cap='NFM 得州店卖场（2015）')), ('st_tx_washers', dict(cap='NFM 得州店的洗衣机、烘干机区（2015）'))], a,
             bounds=[WT('c2b', '量大')])
        k0 = appear(t, 'c2b', '靠什么赚钱')
        ko, kn = swap(t, WT('c2b', '五条'))
        if k0 > 0 and ko > 0: big_q(cv, t, '它靠什么赚钱？', 1130, WT('c2b', '靠什么赚钱'), 64, a * ko)
        if kn > 0:
            ts = [WT('c2b', tw) for _, tw in FIVE]
            cur = max([j for j, x in enumerate(ts) if t >= x - 0.1] or [0])
            item_list(cv, t, a * kn, [(nm, '') for nm, _ in FIVE], [eo((t - x + 0.1) / 0.4) for x in ts], cur, y0=920, dy=104)
        source(cv, '资料：伯克希尔 1989 年致股东信', a, y=1462)
    # c2c：薄利多销，省下的钱让给顾客；每年至少替顾客省下 3000 万美元；资本回报照样出色
    t0, t1 = win2('c2c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo2', dict(cap='NFM 得州店卖场（2015）')), ('tx_promo1', dict(cap='NFM 得州店（2015）'))], a, bounds=[WT('c2c', '巴菲特写过')])
        ko, kn = swap(t, WT('c2c', '巴菲特写过'))
        if ko > 0:
            k = appear(t, 'c2c', '不靠每件货')
            if k > 0:
                cv.text('不靠每件货多赚', 290, 1010, 40, 'serif_black', col=GREY, a=a * k * ko)
                cross(cv, 290, 1080, 22, a * k * ko)
            k2 = appear(t, 'c2c', '薄利多销')
            if k2 > 0:
                cv.text('薄利多销', 790, 1010, 52, 'serif_black', gold=True, a=a * k2 * ko, glow=0.12)
                tick(cv, 790, 1085, 24, a * k2 * ko)
            k3 = appear(t, 'c2c', '把省下的钱')
            if k3 > 0: cv.text('省下的钱，大把让给顾客', VW / 2, 1260, 46, 'serif_black', col=CREAM, a=a * k3 * ko)
        if kn > 0:
            cv.text('每年至少替顾客省下', VW / 2, 960, 36, 'sans_med', col=CREAM, a=a * kn)
            money(cv, t, WT('c2c', '三千万'), '$3000 万', VW / 2, 1100, 120, a * kn)
            chip(cv, '自己的资本回报照样出色', VW / 2, 1290, 34, a * appear(t, 'c2c', '资本回报'), col=GOLD_L)
        source(cv, '资料：伯克希尔 1983、1984 年致股东信', a, y=1462)
    # c2d：飞轮：价格低 → 顾客多 → 进货压价、费用摊薄 → 成本更低 → 价格再降
    t0, t1 = win2('c2d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('op_crowd', dict(cap='NFM 得州店开业前（2015）')), ('st_tx_tvwall', dict(cap='NFM 得州店的电视区（2015）'))], a,
             bounds=[WT('c2d', '成本更低')])
        ts = [WT('c2d', '价格低'), WT('c2d', '顾客就多'), WT('c2d', '进货就能'), WT('c2d', '成本更低')]
        tsp = WT('c2d', '轮子')
        sp = max(t - tsp, 0)
        spin = 0.6 * sp * sp if t > tsp else 0.0
        wheel(cv, t, a, VW / 2, 1150, 205, [eo((t - x + 0.1) / 0.45) for x in ts], spin=spin)
        k = appear(t, 'c2d', '价格还能')
        if k > 0: cv.text('价格再降', VW / 2, 1150, 34, 'sans_bold', col=GOLD_L, a=a * k * (1 - appear(t, 'c2d', '轮子')))
        k2 = appear(t, 'c2d', '轮子')
        if k2 > 0: cv.text('越转越快', VW / 2, 1150, 34, 'sans_bold', col=GOLD_L, a=a * k2)
        source(cv, '资料：伯克希尔 1984、1989 年致股东信', a, y=1462)
    # c2e：尼克·斯利普：规模经济分享；代表 Costco 和亚马逊
    t0, t1 = win2('c2e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_render', dict(cap='NFM 得州店效果图（2014）')), ('c_costco_int', dict(cap='Costco 卖场'))], a, bounds=[WT('c2e', '他举的代表')])
        k = appear(t, 'c2e', '尼克')
        if k > 0: chip(cv, '投资人尼克·斯利普', VW / 2, 935, 30, a * k, col=CREAM)
        k2 = appear(t, 'c2e', '规模经济分享', lead=0.2)
        if k2 > 0:
            cv.text('规模经济分享', VW / 2, 1050, 84, 'serif_black', gold=True, a=a * k2, glow=0.25, scale=1.1 - 0.1 * k2)
            cv.text('SCALE ECONOMIES SHARED', VW / 2, 1130, 24, 'corm', col=GOLD, a=a * k2, track=0.2)
        k3 = appear(t, 'c2e', '不是短期')
        if k3 > 0:
            cv.text('不是短期贴钱抢市场', 290, 1230, 30, 'sans_med', col=GREY, a=a * k3)
            cv.text('规模的效率，长期让给顾客', 760, 1230, 30, 'sans_bold', col=GOLD_L, a=a * appear(t, 'c2e', '而是'))
        tags_row(cv, t, a, [('Costco', WT('c2e', '是Costco'), GOLD), ('亚马逊', WT('c2e', '亚马逊') - 0.35, GOLD)], 1340, size=32)
        source(cv, '资料：Nomad 投资合伙基金致合伙人信', a, y=1462)
    # c2u：回顾 · Costco：1.5 美元热狗套餐；939 家仓库；毛利率 11% 左右；卖货本身还有结余
    t0, t1 = win2('c2u')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_costco_ext', dict(cap='Costco 门店外景')), ('c_costco_int2', dict(cap='Costco 卖场'))], a, bounds=[WT('c2u', '二零二六财年')])
        with WIN(cv):
            kk = eo((t - t0 - 0.2) / 0.5) * (1 - eo((t - t1 + 0.4) / 0.4))
            chip(cv, '回顾 · Costco', 90, 300, 28, a * kk, col=GOLD_L, anchor='l')
        ko, kn = swap(t, WT('c2u', '二零二六财年') + 1.25)
        if ko > 0:
            k = appear(t, 'c2u', '热狗')
            hotdog(cv, 250, 1150, 1.05, a * k * ko, t=t)
            money(cv, t, WT('c2u', '一点五美元'), '$1.50', 820, 1060, 110, a * ko, sub='热狗套餐 · 1985 年至今')
        if kn > 0:
            c939 = counter(0, 939, t, WT('c2u', '九百三十九'), 1.0, lambda v: f'{v:.0f}')
            cv.text(c939, 270, 1010, 92, 'sans_bold', gold=True, a=a * appear(t, 'c2u', '九百三十九', lead=0.25), glow=0.12)
            cv.text('家仓库 · 2026 财年', 270, 1090, 26, 'sans_med', col=CREAM, a=a * appear(t, 'c2u', '九百三十九'))
            cv.text('≈11%', 790, 1010, 92, 'sans_bold', gold=True, a=a * appear(t, 'c2u', '商品毛利率', lead=0.2), glow=0.12)
            cv.text('商品毛利率', 790, 1090, 26, 'sans_med', col=CREAM, a=a * appear(t, 'c2u', '商品毛利率'))
            k4 = appear(t, 'c2u', '可扣掉')
            if k4 > 0: chip(cv, '扣掉全部销售和管理费用，卖货本身还有结余', VW / 2, 1260, 30, a * k4, col=GOLD_L)
        source(cv, '资料：Costco 2026 财年年报', a, y=1462)
    # c2v：Costco 靠遍布全球的规模；家具城把同一套道理做在一座城市里
    t0, t1 = win2('c2v')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_costco_int', dict(cap='Costco 卖场')), ('c_west_omaha', dict(cap='奥马哈'))], a, bounds=[WT('c2v', '家具城')])
        k = appear(t, 'c2v', 'Costco')
        world_flat(cv, t, a * k * (1 - 0.6 * appear(t, 'c2v', '家具城')), x0=60, y0=900, w=470, h=270, step=3.0, dot=2.0)
        if k > 0: cv.text('Costco：遍布全球的规模', 295, 1230, 30, 'sans_bold', col=CREAM, a=a * k)
        k2 = appear(t, 'c2v', '家具城')
        if k2 > 0:
            cv.glow_dot((800, 1030), 40, GOLD, a * k2 * 0.5)
            cv.glow_dot((800, 1030), 14, GOLD_L, a * k2)
            cv.text('奥马哈', 800, 1100, 30, 'sans_bold', col=GOLD_L, a=a * k2)
            cv.text('家具城：做在一座城市里', 790, 1230, 30, 'sans_bold', col=GOLD_L, a=a * k2)
        k3 = appear(t, 'c2v', '一家店的量')
        if k3 > 0: cv.text('一家店的量，压过全城的同行', VW / 2, 1350, 44, 'serif_black', gold=True, a=a * k3, glow=0.12)
        source(cv, '资料：Costco 2026 财年年报；伯克希尔 1983 年致股东信', a, y=1462)
    # c2f：1990 年得梅因消费者调查：20 家里排第三，另外 19 家在本地，NFM 远在 130 英里外
    t0, t1 = win2('c2f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_desmoines', dict(cap='艾奥瓦州得梅因'))], a)
        k = appear(t, 'c2f', '跑远路')
        if k > 0: chip(cv, '顾客也愿意跑远路', VW / 2, 925, 30, a * k, col=CREAM)
        k2 = appear(t, 'c2f', '一九九零年')
        if k2 > 0:
            LO, LA = (-97.5, -91.5), (39.6, 43.2)
            kk = appear(t, 'c2f', '远在')
            usmap(cv, t, a * k2, x0=80, y0=980, w=520, h=360, lon=LO, lat=LA, step=0.2,
                  sites=[('得梅因', k2, CREAM, 'r'), ('奥马哈', kk, GOLD_L, 'l')], arcs=[('奥马哈', '得梅因', kk, GOLD)])
            if kk > 0: cv.text('130 英里', 340, 1050, 30, 'sans_bold', col=GOLD_L, a=a * kk, shadow=0.8)
            # 右侧：20 家店人气排名（只标 NFM 第三，其余不具名）
            for j in range(20):
                kj = eo((t - WT('c2f', '二十家') - j * 0.03) / 0.3)
                if kj <= 0: continue
                col_, row_ = j % 4, j // 4
                x = 700 + col_ * 70; y = 1000 + row_ * 68
                on = j == 2 and appear(t, 'c2f', '排第三') > 0
                cv.rrect(x - 28, y - 26, x + 28, y + 26, 8, GOLD if on else (0.16, 0.16, 0.18), a * kj)
                cv.text(str(j + 1), x, y, 24, 'oswald', col=INK if on else GREY, a=a * kj)
            kr = appear(t, 'c2f', '排第三')
            if kr > 0: cv.text('NFM 人气第三', 805, 1360, 32, 'sans_bold', col=GOLD_L, a=a * kr)
        source(cv, '资料：伯克希尔 1990 年致股东信', a, y=1462)
    # c2g：B 太太有句话 → 引语卡“河底”
    t0, t1 = win2('c2g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_sofas', dict(cap='NFM 得州店卖场（2015）'))], a)
        k = appear(t, 'c2g', '有句话', lead=0.2)
        if k > 0: cv.text('B 太太有句话', VW / 2, QL_Y, 32, 'sans_med', col=CREAM, a=a * k)
        qcard(cv, 'qriver', t, E('c2g') - 0.1, t1, cy=1130, en=34, cn=44, a=a, typing=1.2)
        source(cv, '资料：伯克希尔 2003 年致股东信', a, y=1462)
    # c2h：低价是策略，谁都能降价；低成本才是优势；护城河要过两关
    t0, t1 = win2('c2h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_ext', dict(cap='NFM 得州店（2015）')), ('st_tx_pc', dict(cap='NFM 得州店卖场（2015）'))], a,
             bounds=[WT('c2h', '低成本要成为')])
        ko, kn = swap(t, WT('c2h', '低成本要成为'))
        if ko > 0:
            k = appear(t, 'c2h', '低价只是')
            if k > 0:
                flow_box(cv, 290, 1060, '低价', a * k * ko, col=GREY, w=360, h=110, size=52, sub='一种策略')
                cv.text('谁都可以降价', 290, 1180, 30, 'sans_med', col=GREY, a=a * appear(t, 'c2h', '谁都可以') * ko)
            k2 = appear(t, 'c2h', '低成本才是', lead=0.3)
            if k2 > 0:
                flow_box(cv, 790, 1060, '低成本', a * k2 * ko, col=GOLD, w=360, h=110, size=52, sub='一种优势')
                cv.text('≠', VW / 2, 1060, 80, 'sans_bold', col=GOLD_L, a=a * k2 * ko)
        if kn > 0:
            cv.text('低成本要成为护城河，还得过两关', VW / 2, 930, 34, 'sans_med', col=CREAM, a=a * kn)
            two_gates(cv, t, a * kn, [appear(t, 'c2h', '第一'), appear(t, 'c2h', '第二')], y=1150)
    # c2i：第一关：1984 年信拿 NFM 和 Levitz 比；Levitz 管理得不错，价钱普遍比一般家具店低
    t0, t1 = win2('c2i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_floor', dict(cap='NFM 得州店卖场（2015）')), ('lv_sofa', dict(cap='Levitz 家具广告（1999）')),
                             ('lv_sale', dict(cap='Levitz 家具广告的促销字卡（1999）', fit='contain'))], a,
             bounds=[WT('c2i', 'Levitz 比'), WT('c2i', '它的价钱')])
        k0 = appear(t, 'c2i', '先看第一关')
        if k0 > 0: chip(cv, '第一关：优势是真的吗', VW / 2, 925, 30, a * k0, col=GOLD_L)
        k = appear(t, 'c2i', '拿N F M')
        if k > 0:
            node(cv, 260, 1080, 'NFM', a * k, col=GOLD, size=44, w=280, sub='奥马哈一家店')
            cv.text('VS', 475, 1080, 44, 'oswald', col=CREAM, a=a * k)
            node(cv, 770, 1080, 'Levitz', a * appear(t, 'c2i', 'Levitz 比'), col=CREAM, size=44, w=440, sub='全美最大的独立家居专卖商')
        k2 = appear(t, 'c2i', '管理得不错')
        if k2 > 0: cv.text('巴菲特：Levitz 管理得不错', VW / 2, 1250, 32, 'sans_med', col=CREAM, a=a * k2)
        k3 = appear(t, 'c2i', '自己在年报里')
        if k3 > 0: cv.text('Levitz 年报：价钱普遍比一般家具店低', VW / 2, 1330, 32, 'sans_med', col=GOLD_L, a=a * k3)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # c2j–c2k：毛利率 44.4% vs 一半多一点；费用率 35.6% vs 16.5%
    t0, t1 = S('c2j') - 0.45, win2('c2k')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('lv_sofa2', dict(cap='Levitz 家具广告（1999）')), ('st_tx_pc', dict(cap='NFM 得州店卖场（2015）')),
                             ('st_tx_washers', dict(cap='NFM 得州店卖场（2015）'))], a,
             bounds=[WT('c2j', '只有它'), WT('c2k', 'Levitz 要花')])
        k1 = appear(t, 'c2j', '毛利率', lead=0.3)
        if k1 > 0:
            cv.text('毛利率', 130, 940, 34, 'sans_bold', col=GOLD_L, a=a * k1, anchor='l')
            pct_bars(cv, t, [('Levitz', 44.4, '44.4%', WT('c2j', '百分之四十四'), C(120, 130, 150)),
                             ('NFM', 24.0, '一半多一点', WT('c2j', '一半多'), GOLD)], a, x0=300, x1=860, y0=1010, dy=90, vmax=46, size=38, lab=30)
        k2 = appear(t, 'c2k', '差别在费用', lead=0.3)
        if k2 > 0:
            cv.text('费用率（工资、房租、广告……占销售额）', 130, 1195, 30, 'sans_bold', col=GOLD_L, a=a * k2, anchor='l')
            pct_bars(cv, t, [('Levitz', 35.6, '35.6%', WT('c2k', '百分之三十五'), C(120, 130, 150)),
                             ('NFM', 16.5, '约 16.5%', WT('c2k', '只花'), GOLD)], a, x0=300, x1=860, y0=1265, dy=90, vmax=46, size=38, lab=30)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # c2l：算一笔账：Levitz 压到 NFM 的价钱 → 毛利二十几个点、费用 35.6% → 每卖 100 美元倒贴约 10 美元
    t0, t1 = win2('c2l')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('lv_sofa', dict(cap='Levitz 家具广告（1999）', src=1.4)), ('st_card01', dict(cap='NFM 广告片尾卡：“在这儿，你能买得更便宜”（2001）', fit='contain')),
                             ('lv_sofa3', dict(cap='Levitz 家具广告（1999）'))], a,
             bounds=[WT('c2l', '的水平'), WT('c2l', '每卖')])
        k = appear(t, 'c2l', '算一笔账')
        if k > 0: chip(cv, '算一笔账：Levitz 也卖 NFM 的价钱', VW / 2, 925, 30, a * k, col=CREAM)
        k1 = appear(t, 'c2l', '毛利率就只剩')
        if k1 > 0:
            cv.text('每卖 $100 的货', VW / 2, 1010, 32, 'sans_med', col=CREAM, a=a * k1)
            e1 = eexp((t - WT('c2l', '毛利率就只剩')) / 0.8)
            gbar(cv, 180, 1060, 180 + 600 * 0.25 * e1, 1120, GOLD, a * k1, horizontal=True, glow=0.1)
            cv.text('毛利 二十几美元', 180, 1150, 26, 'sans_med', col=GOLD_L, a=a * k1, anchor='l')
        k2 = appear(t, 'c2l', '费用率却')
        if k2 > 0:
            e2 = eexp((t - WT('c2l', '费用率却')) / 0.8)
            gbar(cv, 180, 1200, 180 + 600 * 0.356 * e2, 1260, C(150, 160, 180), a * k2, horizontal=True)
            cv.text('费用 $35.6', 180, 1290, 26, 'sans_med', col=CREAM, a=a * k2, anchor='l')
        k3 = appear(t, 'c2l', '每卖')
        if k3 > 0:
            cv.text('倒贴', 820, 1110, 40, 'sans_bold', col=RED_X, a=a * k3)
            cv.text('≈ −$10', 820, 1200, 72, 'sans_bold', col=RED_X, a=a * appear(t, 'c2l', '倒贴'), glow=0.15)
        source(cv, '资料：伯克希尔 1984 年致股东信；倒贴约 10 美元为本片推算', a, y=1462)
    # c2m：第二关：1990 年费用率 15% vs 约 40%；差距反而拉大
    t0, t1 = win2('c2m')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo1', dict(cap='NFM 得州店（2015）', src=0.0))], a)
        k0 = appear(t, 'c2m', '再看第二关')
        if k0 > 0: chip(cv, '第二关：对手学得来吗', VW / 2, 925, 30, a * k0, col=GOLD_L)
        k = appear(t, 'c2m', '一九九零年')
        if k > 0:
            x84, x90 = 260, 820
            def Y(v): return 1350 - v * 8.5
            cv.line((180, 1350), (900, 1350), GREY, a * k, 2)
            cv.text('1984', x84, 1385, 26, 'oswald', col=CREAM, a=a * k)
            cv.text('1990', x90, 1385, 26, 'oswald', col=CREAM, a=a * k)
            kl = eo((t - WT('c2m', 'Levitz 约')) / 0.8); kn_ = eo((t - WT('c2m', '费用率是')) / 0.8)
            if kn_ > 0:
                cv.line((x84, Y(16.5)), (x84 + (x90 - x84) * kn_, Y(16.5 + (15 - 16.5) * kn_)), GOLD_L, a, 5)
                cv.glow_dot((x84, Y(16.5)), 9, GOLD_L, a); cv.text('16.5%', x84 - 20, Y(16.5), 26, 'sans_bold', col=GOLD_L, a=a, anchor='r')
                if kn_ > 0.95: cv.glow_dot((x90, Y(15)), 9, GOLD_L, a); cv.text('NFM 15%', x90 + 20, Y(15), 30, 'sans_bold', col=GOLD_L, a=a, anchor='l')
            if kl > 0:
                cv.line((x84, Y(35.6)), (x84 + (x90 - x84) * kl, Y(35.6 + (40 - 35.6) * kl)), C(150, 160, 180), a, 5)
                cv.glow_dot((x84, Y(35.6)), 9, CREAM, a); cv.text('35.6%', x84 - 20, Y(35.6), 26, 'sans_bold', col=CREAM, a=a, anchor='r')
                if kl > 0.95: cv.glow_dot((x90, Y(40)), 9, CREAM, a); cv.text('Levitz 约 40%', x90 + 20, Y(40), 30, 'sans_bold', col=CREAM, a=a, anchor='l')
            cv.text('费用率', 180, 980, 28, 'sans_bold', col=GOLD_L, a=a * k, anchor='l')
        k3 = appear(t, 'c2m', '差距没有')
        if k3 > 0: cv.text('差距没有缩小，反而拉大了', VW / 2, 1080, 40, 'serif_black', gold=True, a=a * k3, glow=0.1)
        source(cv, '资料：伯克希尔 1990 年致股东信', a, y=1462)
    # c2n–c2p：学不来的三个原因
    t0, t1 = S('c2n') - 0.45, win2('c2p')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo2', dict(cap='NFM 得州店卖场（2015）', src=1.25)), ('op_flags', dict(cap='NFM 得州店开业，布鲁姆金家与员工（2015）')),
                             ('lv_sale', dict(cap='Levitz 家具广告的促销字卡（1999）', fit='contain'))], a, bounds=[S('c2o'), S('c2p')])
        k0 = appear(t, 'c2n', '学不来')
        if k0 > 0: cv.text('学不来，有三个原因', VW / 2, 915, 32, 'sans_med', col=CREAM, a=a * k0)
        ts = [WT(i, '第' + n) for i, n in (('c2n', '一是'), ('c2o', '二是'), ('c2p', '三是'))]
        cur = 0 if t < ts[1] else (1 if t < ts[2] else 2)
        item_list(cv, t, a, [(nm, sub) for nm, sub, _ in BARRIERS], [eo((t - x + 0.1) / 0.45) for x in ts], cur, y0=1010, dy=140)
        k2 = appear(t, 'c2n', '两倍')
        if k2 > 0 and cur == 0: chip(cv, '新对手量小、进货贵，比价只能赔钱', VW / 2, 1400, 26, a * appear(t, 'c2n', '新对手') * (1 - eo((t - ts[1] + 0.4) / 0.3)), col=CREAM)
        if cur == 1: chip(cv, '这股劲头，花钱雇不来', VW / 2, 1400, 26, a * appear(t, 'c2o', '这股劲头') * (1 - eo((t - ts[2] + 0.4) / 0.3)), col=CREAM)
        if cur == 2: chip(cv, '跟着降价，就等于自断财路', VW / 2, 1400, 26, a * appear(t, 'c2p', '跟着降价'), col=RED_X)
        source(cv, '资料：伯克希尔 1984、1989、1990 年致股东信', a, y=1462)
    # c2q：Dillard's 进军奥马哈，偏偏不卖家具 → 董事长的话（引语卡）
    t0, t1 = win2('c2q')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_west_omaha', dict(cap='奥马哈'))], a)
        Tq = E('c2q') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c2q', '对手们')
            if k > 0: cv.text('对手们也算过这笔账', VW / 2, 950, 40, 'serif_black', col=CREAM, a=a * k * ko)
            k2 = appear(t, 'c2q', '进军奥马哈')
            if k2 > 0:
                store_box(cv, 290, 1150, 0.8, a * k2 * ko, "迪拉德百货", col=CREAM, sub='在很多城市：卖家具')
                store_box(cv, 790, 1150, 0.8, a * appear(t, 'c2q', '到了这儿') * ko, '奥马哈分店', col=CREAM, sub='到了这儿：不卖家具')
                if appear(t, 'c2q', '偏偏不卖') > 0: cross(cv, 790, 1180, 40, a * appear(t, 'c2q', '偏偏不卖') * ko, th=8)
        qcard(cv, 'qdillard', t, Tq, t1, cy=1130, en=32, cn=42, a=a, typing=1.4)
        source(cv, '资料：伯克希尔 1988 年致股东信', a, y=1462)
    # c2r：大连锁店干脆绕开奥马哈
    t0, t1 = win2('c2r')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_kiewit', dict(cap='奥马哈市中心'))], a)
        k = appear(t, 'c2r', '大连锁店')
        if k > 0:
            usmap(cv, t, a * k, x0=70, y0=900, w=940, h=430, sites=[('奥马哈', k, GOLD_L, 'b')])
            ox, oy = us_xy('奥马哈')
            kk = appear(t, 'c2r', '绕开')
            cv.circle((ox, oy), 70, GOLD, a * kk * 0.8, 3)
            for j, (sx, sy) in enumerate(((150, 960), (980, 1000), (200, 1280), (940, 1290))):
                e = eo((t - WT('c2r', '绕开') - j * 0.1) / 0.9)
                if e <= 0: continue
                dx, dy = ox - sx, oy - sy; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
                pts = []
                for i in range(25):
                    u = i / 24 * e
                    bend = math.sin(math.pi * u) * 120
                    x = sx + dx * u * 1.6 + nx * bend; y = sy + dy * u * 1.6 + ny * bend
                    if math.hypot(x - ox, y - oy) < 85: break
                    pts.append((x, y))
                if len(pts) > 1: cv.poly(pts, C(150, 160, 180), a * 0.7, 3)
        source(cv, '资料：伯克希尔 1988 年致股东信', a, y=1462)
    # c2s：护城河 = 学不来的低成本 → 撑得起长期低价、照样赚钱 → 顾客和规模让成本更低
    t0, t1 = win2('c2s')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_floor', dict(cap='NFM 得州店卖场（2015）')), ('tx_promo2', dict(cap='NFM 得州店卖场（2015）', src=0.0))], a,
             bounds=[WT('c2s', '低价换来')])
        k = appear(t, 'c2s', '护城河不是')
        if k > 0:
            cv.text('护城河', VW / 2, 925, 34, 'sans_med', col=CREAM, a=a * k)
            cv.text('不是低价本身', 290, 1010, 38, 'serif_black', col=GREY, a=a * k)
            cv.text('而是学不来的低成本', 760, 1010, 42, 'serif_black', gold=True, a=a * appear(t, 'c2s', '而是'), glow=0.12)
        ts = [WT('c2s', '它撑得起'), WT('c2s', '还照样赚钱'), WT('c2s', '低价换来'), WT('c2s', '又让成本')]
        wheel(cv, t, a, VW / 2, 1235, 150, [eo((t - x + 0.1) / 0.45) for x in ts],
              labels=['长期低价', '照样赚钱', '顾客和规模', '成本更低'], spin=0.25 * max(t - ts[3], 0) ** 2 if t > ts[3] else 0.0)
        source(cv, '资料：伯克希尔 1984、1988、1990 年致股东信', a, y=1462)
    # c2t：愿不愿意跟它竞争？→ 灰熊（引语卡）
    t0, t1 = S('c2t') - 0.45, CHE('ch2')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('buffett_2015', dict(cap='沃伦·巴菲特（2015）', focus=(0.5, 0.35)))], a)
        Tq = E('c2t') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c2t', '假如')
            if k > 0:
                cv.text('假如有足够的钱和人手', VW / 2, 1000, 44, 'serif_black', col=CREAM, a=a * k * ko)
                big_q(cv, t, '愿不愿意跟它竞争？', 1130, WT('c2t', '愿不愿意'), 60, a * ko)
        qcard(cv, 'qgrizzly', t, Tq, t1, cy=1130, en=34, cn=44, a=a, typing=1.2)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)


# ======================================================================== 第三章：好价钱
NFM_PRETAX = [(1984, 1451), (1985, 1269), (1986, 1769), (1987, 1684), (1988, 1844), (1989, 1707), (1990, 1725)]   # 万美元，全公司税前（各年致股东信）
VAL = 6150      # 万美元：5535 万买九成 → 整家约 6150 万（本片推算）


def pretax_chart(cv, t, a, k84, kval, k7, kcum, x0=150, x1=960, yb=1360, ytop=960):
    """税前利润逐年柱 + 累计线；虚线：估值（约 6150 万）与两倍估值"""
    vmax = 12500.0
    def Y(v): return yb - (yb - ytop) * v / vmax
    if max(k84, kval) <= 0: return
    cv.line((x0, yb), (x1, yb), GREY, a, 2)
    cv.text('NFM 税前利润（万美元）', x0, ytop - 40, 24, 'sans_med', col=GREY, a=a, anchor='l')
    for v, lb, k_, col in ((VAL, '估值约 6150 万', kval, CREAM), (2 * VAL, '估值 × 2', kcum, GOLD_L)):
        if k_ <= 0: continue
        y = Y(v); L = (x1 - x0) * eo(k_)
        for xx in range(int(x0), int(x0 + L), 22): cv.line((xx, y), (min(xx + 12, x0 + L), y), col, a * k_ * 0.8, 2)
        cv.text(lb, x1, y - 22, 24, 'sans_bold', col=col, a=a * k_, anchor='r')
    bw = (x1 - x0) / 7
    cum = 0.0; pts = []
    for j, (yr, v) in enumerate(NFM_PRETAX):
        e = eexp(k84 if j == 0 else cl(k7 * 7 - (j - 1)))
        if e <= 0: continue
        cx = x0 + bw * (j + 0.5)
        gbar(cv, cx - bw * 0.3, Y(v * e), cx + bw * 0.3, yb, GOLD if j == 0 else GOLD * 0.75, a, glow=0.1, reflect=False)
        cv.text(str(yr), cx, yb + 24, 22, 'oswald', col=CREAM, a=a * min(1, e * 2))
        if j == 0: cv.text(f'{v:,}', cx - bw * 0.3 - 10, Y(v * e) - 4, 22, 'sans_bold', col=GOLD_L, a=a * min(1, e * 2), anchor='r')   # 写在柱子左侧，累计线向右走，不穿字
        cum += v * e; pts.append((cx, Y(cum)))
    if kcum > 0 and len(pts) > 1:
        n = 1 + (len(pts) - 1) * eo(kcum)
        for j in range(int(n) - 1):
            cv.line(pts[j], pts[j + 1], GOLD_L, a * kcum, 4)
        cv.glow_dot(pts[min(int(n) - 1, len(pts) - 1)], 10, GOLD_L, a * kcum)
        if kcum > 0.8: cv.text('七年合计约 1.14 亿', x0 + 10, (Y(VAL) + Y(2 * VAL)) / 2, 26, 'sans_bold', col=GOLD_L, a=a * eo((kcum - 0.8) / 0.2), anchor='l')   # 左上空白处：曲线在左侧贴着底部，不会穿字


def shot_ch3(cv, t):
    # c3a：1983 年，89 岁的 B 太太愿意卖了；欣赏了几十年，交易很快谈成
    t0, t1 = win2('c3a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_omaha_d', dict(cap='奥马哈街头（1938）')), ('c_buffett_ku', dict(cap='沃伦·巴菲特'))], a, bounds=[WT('c3a', '巴菲特说')])
        k = appear(t, 'c3a', '八十九岁')
        if k > 0: cv.text('89 岁的 B 太太，愿意卖了', VW / 2, 990, 54, 'serif_black', gold=True, a=a * k, glow=0.1)
        chip(cv, '为了家族的长远打算', VW / 2, 1100, 32, a * appear(t, 'c3a', '为了家族'), col=CREAM)
        k2 = appear(t, 'c3a', '欣赏了几十年')
        if k2 > 0: cv.text('“这家人和这门生意，我欣赏了几十年”', VW / 2, 1230, 36, 'serif_semi', col=CREAM, a=a * k2)
        chip(cv, '交易很快谈成', VW / 2, 1340, 32, a * appear(t, 'c3a', '很快', lead=0.35), col=GOLD)
        source(cv, '资料：伯克希尔 1983 年致股东信', a, y=1462)
    # c3b：提议书三件事：现金买九成；一成留给路易和儿子们；店还由这一家人经营
    t0, t1 = win2('c3b')
    a = A(t, t0, t1)
    if a > 0:
        t90 = WT('c3b', '现金买下'); t10 = WT('c3b', '剩下一成')
        docview(cv, P1, t, t0, t1, [(t0, 0.5, 0.42, 1.02), (t90 - 0.4, 0.46, 0.278, 0.66), (t1, 0.47, 0.29, 0.70)],
                hls=[HL_90 + (t90,), HL_AMT + (t90 + 0.3,), HL_10 + (t10,), HL_RET + (t10 + 0.6,)], a=a, cap='1983 年收购提议书第 (2) 条')
        k = appear(t, 'c3b', '写了三件事')
        if k > 0: cv.text('提议书写了三件事', VW / 2, 925, 32, 'sans_med', col=CREAM, a=a * k)
        stock_ring(cv, t, 290, 1150, 140, a, appear(t, 'c3b', '现金买下'), appear(t, 'c3b', '剩下一成'))
        rows = [('① 现金买下九成', '现金买下'), ('② 一成留给路易和儿子们', '剩下一成'), ('③ 店还由这一家人经营', '店，还由')]
        for j, (s_, tw) in enumerate(rows):
            kk = appear(t, 'c3b', tw)
            if kk > 0: cv.text(s_, 500, 1040 + j * 100, 34, 'sans_bold', col=GOLD_L if j == 2 else CREAM, a=a * kk, anchor='l')
        source(cv, '资料：1983 年收购提议书原件；伯克希尔 1983 年致股东信', a, y=1462)
    # c3c：没有投资银行，没有律师；五位股东签名
    t0, t1 = win2('c3c')
    a = A(t, t0, t1)
    if a > 0:
        ts = WT('c3c', '五位股东')
        docview(cv, P2, t, t0, t1, [(t0, 0.6, 0.33, 0.62), (ts - 0.5, 0.47, 0.50, 0.88), (t1, 0.47, 0.62, 0.86)],
                marks=[(0.13, 0.44, 0.82, 0.78, ts, GOLD_L)], a=a, cap='提议书签字页：五位股东签名（1983-08-30）')
        for j, (s_, tw) in enumerate((('没有投资银行', '没有投资银行'), ('也没有律师', '也没有律师'))):
            k = appear(t, 'c3c', tw)
            if k > 0:
                x = 290 + j * 500
                cv.text(s_, x + 20, 960, 40, 'serif_black', col=CREAM, a=a * k)
                cross(cv, x + 20 - text_size(s_, 'serif_black', 40)[0] / 2 - 40, 960, 14, a * k)
        names = ['B 太太', '路易', '三个女儿', '', '']
        for j in range(5):
            kk = eo((t - ts - j * 0.16) / 0.35)
            if kk <= 0: continue
            x = 180 + j * 180
            person(cv, x, 1190, 1.5, a * kk, GOLD_L if j == 0 else CREAM)
        if appear(t, 'c3c', '五位股东') > 0:
            cv.text('B 太太', 180, 1300, 26, 'sans_bold', col=GOLD_L, a=a * appear(t, 'c3c', '五位股东'))
            cv.text('路易', 360, 1300, 26, 'sans_bold', col=CREAM, a=a * appear(t, 'c3c', '五位股东'))
            cv.text('三个女儿', 720, 1300, 26, 'sans_bold', col=CREAM, a=a * appear(t, 'c3c', '五位股东'))
            cv.line((520, 1270), (920, 1270), GOLD_D, a * appear(t, 'c3c', '五位股东') * 0.7, 2)
            cv.text('都在提议书上签了名', VW / 2, 1370, 34, 'serif_black', gold=True, a=a * appear(t, 'c3c', '五位股东'))
        source(cv, '资料：伯克希尔 2013 年致股东信；提议书原件', a, y=1462)
    # c3d：店里从没做过审计，巴菲特也没要求 → 引语卡“一张支票换一句话”
    t0, t1 = win2('c3d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('doc_pl1946', dict(cap='NFM 1946 年损益表', fit='contain', focus=(0.5, 0.35)))], a)
        Tq = E('c3d') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            no_list(cv, t, [('从没做过审计', WT('c3d', '从没做过')), ('巴菲特也没要求', WT('c3d', '巴菲特也没') - 0.3)], VW / 2, 1020, 130, a * ko, size=52)
        qcard(cv, 'qcheck', t, Tq, t1, cy=1130, en=32, cn=40, a=a, typing=1.8)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # c3e–c3g：这个价钱贵不贵？1984 年税前 1450 万；整家值六千多万 = 四倍出头；七年合计将近两倍
    t0, t1 = S('c3e') - 0.45, win2('c3g')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_card01', dict(cap='NFM 广告片尾卡：“在这儿，你能买得更便宜”（2001）', fit='contain')), ('st_tx_washers', dict(cap='NFM 得州店（2015）')),
                             ('st_tx_sofas', dict(cap='NFM 得州店的户外家具区（2015）', focus=(0.5, 0.45)))], a, bounds=[S('c3f'), S('c3g')])
        k0 = appear(t, 'c3e', '这个价钱', lead=0.3)
        ko, kn = swap(t, WT('c3e', '买下后') + 0.5)
        if k0 > 0 and ko > 0: big_q(cv, t, '这个价钱，贵不贵？', 1120, WT('c3e', '这个价钱') - 0.2, 64, a * ko)
        if kn > 0:
            k84 = eo((t - WT('c3e', '一千四百')) / 0.8)
            kval = eo((t - WT('c3f', '六千多万')) / 0.8)
            k7 = eo((t - WT('c3g', '七年')) / 1.4)
            kcum = eo((t - WT('c3g', '加起来')) / 1.2)
            pretax_chart(cv, t, a * kn, k84, kval, k7, kcum, ytop=1000)
            # 读数：落在图表上方，先出后入
            r1o, r2n = swap(t, S('c3f'))
            r2o, r3n = swap(t, S('c3g'))
            if r1o > 0: cv.text('1984 年 · 税前 $1450 万', VW / 2, 920, 40, 'sans_bold', gold=True, a=a * kn * r1o * appear(t, 'c3e', '税前赚了', lead=0.3))
            if r2n > 0 and r2o > 0: cv.text('整家值六千多万 ≈ 税前利润的 4 倍出头', VW / 2, 920, 36, 'sans_bold', gold=True, a=a * r2n * r2o)
            if r3n > 0: cv.text('七年税前利润合计，将近估值的两倍', VW / 2, 920, 36, 'sans_bold', gold=True, a=a * r3n)
        source(cv, '资料：伯克希尔 1984–1990 年致股东信；估值与倍数为本片推算', a, y=1462)
    # c3h：好生意 + 合理的价钱；芒格先想明白 → 引语卡
    t0, t1 = win2('c3h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_munger', dict(cap='查理·芒格（2010）'))], a)
        Tq = E('c3h') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c3h', '好生意')
            if k > 0: cv.text('好生意 + 合理的价钱', VW / 2, 1080, 64, 'serif_black', gold=True, a=a * k * ko, glow=0.12)
            k2 = appear(t, 'c3h', '巴菲特说', lead=0.2)
            if k2 > 0: chip(cv, '芒格先想明白的', VW / 2, 1210, 34, a * k2 * ko, col=CREAM)
        qcard(cv, 'qfair', t, Tq, t1, cy=1130, en=28, cn=36, a=a, typing=2.2)
        source(cv, '资料：伯克希尔 1989 年致股东信', a, y=1462)
    # c3x：回顾 · 喜诗糖果：卖家要 3000 万，巴菲特只肯出 2500 万；差点搞砸
    t0, t1 = win2('c3x')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_sees_hq', dict(cap='喜诗糖果旧金山总部'))], a)
        with WIN(cv):
            kk = eo((t - t0 - 0.2) / 0.5) * (1 - eo((t - t1 + 0.4) / 0.4))
            chip(cv, '回顾 · 喜诗糖果', 90, 300, 28, a * kk, col=GOLD_L, anchor='l')
        k = appear(t, 'c3x', '学得慢')
        if k > 0: cv.text('“我学得慢”，并不是客气', VW / 2, 930, 36, 'serif_black', col=CREAM, a=a * k)
        k2 = appear(t, 'c3x', '一九七二年')
        if k2 > 0: chip(cv, '1972 年 · 买喜诗糖果', VW / 2, 1010, 30, a * k2, col=GOLD)
        money(cv, t, WT('c3x', '三千万'), '$3000 万', 290, 1140, 80, a, col=CREAM, sub='卖家要价 · 芒格：值')
        money(cv, t, WT('c3x', '两千五百万'), '$2500 万', 790, 1140, 80, a, sub='巴菲特：只出这么多')
        k3 = appear(t, 'c3x', '幸亏')
        if k3 > 0: chip(cv, '幸亏卖家让了步', VW / 2, 1270, 30, a * k3, col=CREAM)
        k4 = appear(t, 'c3x', '差一点')
        if k4 > 0: cv.text('差一点，就把好买卖搞砸了', VW / 2, 1360, 40, 'serif_black', col=RED_X, a=a * k4)
        source(cv, '资料：伯克希尔 2007 年致股东信', a, y=1462)
    # c3i：对的人：91 岁，每周七天，开门干到关门；一天的决定比多数 CEO 一年还多，还更好
    t0, t1 = S('c3i') - 0.45, CHE('ch3')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_atrium', dict(cap='NFM 得州店卖场（2015）')), ('op_crowd', dict(cap='NFM 得州店开业前的员工（2015）', src=0.0))], a,
             bounds=[WT('c3i', '她一天')])
        k = appear(t, 'c3i', '对的人')
        if k > 0: chip(cv, '对的人，一直在店里', VW / 2, 925, 32, a * k, col=GOLD)
        k2 = appear(t, 'c3i', '九十一岁')
        if k2 > 0:
            cv.text('91 岁', 290, 1040, 64, 'oswald', col=GOLD_L, a=a * k2, glow=0.1)
            cv.text('每周 7 天', 290, 1130, 46, 'serif_black', gold=True, a=a * appear(t, 'c3i', '每周七天'))
            cv.text('从开门干到关门', 290, 1200, 30, 'sans_med', col=CREAM, a=a * appear(t, 'c3i', '从开门'))
        k3 = appear(t, 'c3i', '她一天')
        if k3 > 0:
            cv.text('她的 1 天', 790, 1040, 42, 'sans_bold', col=GOLD_L, a=a * k3)
            cv.text('>', 790, 1110, 54, 'oswald', col=CREAM, a=a * appear(t, 'c3i', '比大多数'))
            cv.text('多数 CEO 的 1 年', 790, 1180, 40, 'sans_bold', col=CREAM, a=a * appear(t, 'c3i', '比大多数'))
            cv.text('做的决定，而且做得更好', 790, 1250, 26, 'sans_med', col=GOLD_L, a=a * appear(t, 'c3i', '比大多数'))
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)


# ======================================================================== 第四章：开到隔壁
def shot_ch4(cv, t):
    # c4a：不到六年，风波来了；1989 年 5 月，95 岁，为地毯部的装修和经营意见不合，辞职
    t0, t1 = win2('c4a')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_swatch2', dict(cap='地毯样块（约 1960 年宣传片）', src=0.0)), ('cp_texture', dict(cap='地毯特写（约 1960 年宣传片）', src=0.0))], a,
             bounds=[WT('c4a', '为了地毯部')])
        k = appear(t, 'c4a', '一九八九年', lead=0.2)
        if k > 0:
            cv.text('1989 · 5', 290, 1000, 84, 'oswald', col=RED_X, a=a * k, glow=0.1)
            cv.text('95 岁', 790, 1000, 84, 'oswald', col=GOLD_L, a=a * appear(t, 'c4a', '九十五岁'))
        k2 = appear(t, 'c4a', '为了地毯部')
        if k2 > 0: cv.text('地毯部怎么装修、怎么经营', VW / 2, 1150, 44, 'serif_black', col=CREAM, a=a * k2)
        k3 = appear(t, 'c4a', '意见不合')
        if k3 > 0: chip(cv, '和家人意见不合 · 辞职', VW / 2, 1270, 36, a * k3, col=RED_X)
        source(cv, '资料：伯克希尔 1989 年致股东信', a, y=1462)
    # c4b：巴菲特站在家人一边：过去三年其他部门 +24%，地毯 −17%
    t0, t1 = win2('c4b')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_tx_floor', dict(cap='NFM 得州店卖场（2015）', focus=(0.5, 0.6)))], a)
        k = appear(t, 'c4b', '站在家人')
        if k > 0: chip(cv, '这一次，巴菲特站在家人一边', VW / 2, 925, 32, a * k, col=GOLD)
        k2 = appear(t, 'c4b', '过去三年')
        if k2 > 0:
            cv.text('过去三年的销售', VW / 2, 1010, 30, 'sans_med', col=CREAM, a=a * k2)
            base = 1250
            cv.line((180, base), (900, base), GREY, a * k2, 2)
            e1 = eexp((t - WT('c4b', '百分之二十四')) / 0.8); e2 = eexp((t - WT('c4b', '百分之十七')) / 0.8)
            if e1 > 0:
                gbar(cv, 260, base - 180 * e1, 440, base, GOLD, a, glow=0.15, reflect=False)
                cv.text('+24%', 350, base - 180 * e1 - 36, 46, 'sans_bold', col=GOLD_L, a=a * min(1, e1 * 2))
                cv.text('其他部门', 350, base + 34, 28, 'sans_med', col=CREAM, a=a * min(1, e1 * 2))
            if e2 > 0:
                gbar(cv, 640, base, 820, base + 125 * e2, RED_X, a, glow=0.1, reflect=False)
                cv.text('−17%', 730, base - 36, 46, 'sans_bold', col=RED_X, a=a * min(1, e2 * 2))
                cv.text('地毯', 900, base + 70, 28, 'sans_med', col=CREAM, a=a * min(1, e2 * 2), anchor='l')
        source(cv, '资料：伯克希尔 1989 年致股东信', a, y=1462)
    # c4c：她走后，地毯照样卖得很好：份额 67.7% → 75.3%，第二名的六倍多
    t0, t1 = win2('c4c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_sweep', dict(cap='地毯（约 1960 年宣传片）', src=0.0)), ('cp_swatch1', dict(cap='地毯样块（约 1960 年宣传片）', src=0.0))], a,
             bounds=[WT('c4c', '那年第四季度')])
        k = appear(t, 'c4c', '照样')
        if k > 0: cv.text('她走后，家人照样把地毯卖得很好', VW / 2, 925, 34, 'sans_med', col=CREAM, a=a * k)
        k2 = appear(t, 'c4c', '第四季度')
        if k2 > 0:
            cv.text('奥马哈地毯市场份额 · 第四季度', VW / 2, 1000, 28, 'sans_med', col=GREY, a=a * k2)
            ring(cv, 300, 1190, 120, [('', 67.7, C(150, 140, 120))], a, appear(t, 'c4c', '百分之六十七'), th=30, label='67.7%', sub='一年前')
            ring(cv, 780, 1190, 120, [('', 75.3, GOLD)], a, appear(t, 'c4c', '百分之七十五'), th=30, label='75.3%', sub='1989 年')
            if appear(t, 'c4c', '百分之七十五') > 0: arrow(cv, (450, 1190), (620, 1190), a * appear(t, 'c4c', '百分之七十五'), GOLD_L, k=appear(t, 'c4c', '百分之七十五'))
        k3 = appear(t, 'c4c', '第二名')
        if k3 > 0: chip(cv, '是第二名的六倍多', VW / 2, 1395, 30, a * k3, col=GOLD_L)
        source(cv, '资料：伯克希尔 1989 年致股东信', a, y=1462)
    # c4d：没回家养老；在隔壁、自己几年前买下的大楼里开新店；96 岁，卖的还能是什么？地毯和家具
    t0, t1 = win2('c4d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_slipper', dict(cap='地毯（约 1960 年宣传片）', src=0.0)), ('al_chair', dict(cap='1950 年代的家具（1958 年影片）', src=0.0))], a,
             bounds=[WT('c4d', '巴菲特在信里')])
        k = appear(t, 'c4d', '没回家')
        if k > 0: chip(cv, 'B 太太也没回家养老', VW / 2, 925, 32, a * k, col=CREAM)
        store_box(cv, 290, 1110, 0.85, a * appear(t, 'c4d', '家具城隔壁'), 'NFM', col=GOLD, sub='家具城')
        k2 = appear(t, 'c4d', '开了一家新店')
        if k2 > 0:
            store_box(cv, 790, 1110 + 30 * (1 - k2), 0.85, a * k2, '她的新店', col=RED_X, glow=0.25, sub='几年前买下的大楼')
            cv.text('隔壁', VW / 2, 1030, 32, 'sans_bold', col=CREAM, a=a * k2)
            arrow(cv, (470, 1080), (610, 1080), a * k2, RED_X, k=k2)
        k3 = appear(t, 'c4d', '九十六岁')
        if k3 > 0:
            cv.text('96 岁，又做起新生意', VW / 2, 1300, 40, 'serif_black', col=CREAM, a=a * k3)
            cv.text('卖的还能是什么？地毯和家具', VW / 2, 1375, 44, 'serif_black', col=RED_X, a=a * appear(t, 'c4d', '卖的还能'), glow=0.1)
        source(cv, '资料：伯克希尔 1989、1992 年致股东信', a, y=1462)
    # c4e：1983 年的提议书里少了一条：竞业禁止；巴菲特承认，在这一点上不够小心
    t0, t1 = win2('c4e')
    a = A(t, t0, t1)
    if a > 0:
        tn = WT('c4e', '竞业禁止')
        docview(cv, P1, t, t0, t1, [(t0, 0.5, 0.42, 1.02), (tn - 0.2, 0.5, 0.55, 0.96), (t1, 0.5, 0.62, 0.9)],
                marks=[(0.10, 0.31, 0.92, 0.94, tn + 0.1, RED_X)], a=a, cap='1983 年收购提议书：通篇没有竞业禁止条款')
        k = appear(t, 'c4e', '少了一条')
        if k > 0:
            cv.text('提议书里，少了一条', VW / 2, 960, 40, 'serif_black', col=CREAM, a=a * k)
            kk = appear(t, 'c4e', '竞业禁止')
            cv.rrect(250, 1030, 830, 1150, 14, (0.07, 0.05, 0.05), a * kk * 0.9)
            cv.rrect(250, 1030, 830, 1150, 14, RED_X, a * kk, fill=False, th=3)
            cv.text('竞业禁止：（无）', VW / 2, 1090, 52, 'serif_black', col=RED_X, a=a * kk)
        k2 = appear(t, 'c4e', '巴菲特后来')
        if k2 > 0: cv.text('巴菲特：她 89 岁卖店时，我在这一点上不够小心', VW / 2, 1260, 32, 'sans_med', col=CREAM, a=a * k2)
        source(cv, '资料：伯克希尔 1992 年致股东信', a, y=1462)
    # c4f：回到开头：看走了眼，还是看得太准？
    t0, t1 = win2('c4f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_buffett_ku', dict(cap='沃伦·巴菲特'))], a)
        k = appear(t, 'c4f', '回到开头')
        if k > 0: chip(cv, '回到开头的问题', VW / 2, 930, 30, a * k, col=CREAM)
        big_q(cv, t, '看走了眼？', 1060, WT('c4f', '看走了眼'), 80, a, col=CREAM)
        big_q(cv, t, '还是看得太准？', 1210, WT('c4f', '还是'), 80, a)
    # c4g：看得太准。论人品：合同里本来就没有这一条，她没违反任何约定；十年后 → 引语卡
    t0, t1 = win2('c4g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rb_theatre', dict(cap='奥马哈以 B 太太命名的罗丝剧院', alt=('cp_slipper', dict(cap='地毯卖场（约 1960 年宣传片）')))), ('buffett_2015', dict(cap='沃伦·巴菲特（2015）', focus=(0.5, 0.35)))], a, bounds=[WT('c4g', '十年后')])
        Tq = E('c4g') - 0.2
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c4g', '看得太准')
            if k > 0: cv.text('看得太准', VW / 2, 990, 96, 'serif_black', gold=True, a=a * k * ko, glow=0.25, scale=1.1 - 0.1 * k)
            k2 = appear(t, 'c4g', '论人品')
            if k2 > 0:
                chip(cv, '论人品', VW / 2, 1120, 34, a * k2 * ko, col=GOLD)
                cv.text('合同里本来就没有这一条', VW / 2, 1210, 38, 'serif_black', col=CREAM, a=a * appear(t, 'c4g', '合同里') * ko)
                cv.text('她没有违反任何约定', VW / 2, 1290, 38, 'serif_black', gold=True, a=a * appear(t, 'c4g', '没有违反') * ko)
        qcard(cv, 'qword', t, Tq, t1, cy=1130, en=38, cn=48, a=a, typing=1.0)
        source(cv, '资料：伯克希尔 1992、1993 年致股东信', a, y=1462)
    # c4h：论本事：宁可和灰熊摔跤；不到六年就应验在自己身上；漏掉的只是合同里的一条
    t0, t1 = win2('c4h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_swatch3', dict(cap='地毯样块（约 1960 年宣传片）', src=0.0)), ('c_buffett_ku', dict(cap='沃伦·巴菲特'))], a,
             bounds=[WT('c4h', '他漏掉的')])
        k = appear(t, 'c4h', '论本事')
        if k > 0: chip(cv, '论本事', VW / 2, 930, 34, a * k, col=GOLD)
        k2 = appear(t, 'c4h', '宁可')
        if k2 > 0: cv.text('“宁可和灰熊摔跤，也不愿和她竞争”', VW / 2, 1030, 38, 'serif_semi', col=CREAM, a=a * k2)
        k3 = appear(t, 'c4h', '不到六年')
        if k3 > 0:
            cv.text('1983', 300, 1150, 56, 'oswald', col=GREY, a=a * k3)
            arrow(cv, (400, 1150), (680, 1150), a * k3, RED_X, k=k3)
            cv.text('1989', 780, 1150, 56, 'oswald', col=RED_X, a=a * k3)
            cv.text('应验在了他自己身上', VW / 2, 1235, 34, 'sans_bold', col=RED_X, a=a * appear(t, 'c4h', '应验'))
        k4 = appear(t, 'c4h', '他漏掉的')
        if k4 > 0: cv.text('他漏掉的，只是合同里的一条', VW / 2, 1345, 42, 'serif_black', gold=True, a=a * k4, glow=0.12)
        source(cv, '资料：伯克希尔 1983、1989 年致股东信', a, y=1462)
    # c4i：1992 年底，她把大楼和土地卖给家具城；原地经营地毯，家具城添家具卖场；她主动提出签竞业禁止；99 岁 → 引语卡
    t0, t1 = S('c4i') - 0.45, win2('c4j')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cp_clean', dict(cap='地毯（约 1960 年宣传片）', src=0.0)), ('al_sideboard', dict(cap='1950 年代的家具（1958 年影片）', src=2.0)),
                             ('al_dining', dict(cap='1950 年代的餐桌椅（1958 年影片）', src=0.0))], a,
             bounds=[WT('c4i', '这一回'), S('c4j')])
        Tq = E('c4j') - 0.1
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c4i', '一九九二年', lead=0.2)
            if k > 0: chip(cv, '1992 年底', VW / 2, 925, 32, a * k * ko, col=GOLD)
            store_box(cv, 290, 1080, 0.8, a * appear(t, 'c4i', '卖给了家具城') * ko, 'NFM', col=GOLD, sub='家具城')
            kb = appear(t, 'c4i', '大楼和土地')
            if kb > 0:
                store_box(cv, 790, 1080, 0.8, a * kb * ko, '隔壁大楼', col=CREAM, sub='地毯（B 太太）+ 家具（家具城）')
                ks = appear(t, 'c4i', '卖给了家具城')
                if ks > 0: arrow(cv, (650, 1040), (440, 1040), a * ks * ko, GOLD_L, k=ks)
            k3 = appear(t, 'c4i', '主动提出')
            if k3 > 0: cv.text('这一回，她主动提出签竞业禁止', VW / 2, 1290, 40, 'serif_black', gold=True, a=a * k3 * ko, glow=0.1)
            k4 = appear(t, 'c4i', '九十九岁')
            if k4 > 0: chip(cv, '那一年，她 99 岁', VW / 2, 1380, 30, a * k4 * ko, col=CREAM)
        qcard(cv, 'qpartner', t, Tq, t1, cy=1130, en=32, cn=42, a=a, typing=1.4)
        source(cv, '资料：伯克希尔 1992 年致股东信', a, y=1462)
    # c4k：1993-12-03，满 100 岁；店里晚上照常营业，生日宴挪到不营业的晚上
    t0, t1 = win2('c4k')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rb_pac', dict(cap='奥马哈的罗丝·布鲁姆金表演艺术中心', alt=('c_omaha_harrah', dict(cap='奥马哈（2026）'))))], a)
        k = appear(t, 'c4k', '一九九三年', lead=0.2)
        if k > 0: cv.text('1993 · 12 · 3', VW / 2, 970, 80, 'oswald', col=GOLD_L, a=a * k, glow=0.12)
        k2 = appear(t, 'c4k', '满一百岁')
        if k2 > 0: cv.text('100 岁', VW / 2, 1110, 110, 'serif_black', gold=True, a=a * k2, glow=0.25, scale=1.15 - 0.15 * k2)
        k3 = appear(t, 'c4k', '店里晚上')
        if k3 > 0: cv.text('店里晚上照常营业', VW / 2, 1260, 38, 'sans_bold', col=CREAM, a=a * k3)
        k4 = appear(t, 'c4k', '挪到了', lead=0.4)
        if k4 > 0: cv.text('生日宴，挪到不营业的晚上', VW / 2, 1340, 38, 'sans_bold', col=GOLD_L, a=a * k4)
        source(cv, '资料：伯克希尔 1993 年致股东信', a, y=1462)
    # c4l：干到 103 岁，退休后第二年去世，享年 104 岁
    t0, t1 = S('c4l') - 0.45, CHE('ch4')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rb_theatre', dict(cap='奥马哈以 B 太太命名的罗丝剧院', alt=('loc_omaha_e', dict(cap='奥马哈街头（1938）'))))], a)
        tline(cv, t, a, [('1893', '出生', S('c4l') - 0.2, GREY), ('1937', '$500 开店', S('c4l'), None),
                         ('1983', '卖给伯克希尔', S('c4l') + 0.2, None), ('103 岁', '一直干到', WT('c4l', '一百零三岁') - 0.1, GOLD_L),
                         ('104 岁', '退休后第二年去世', WT('c4l', '享年'), CREAM)], y=1120, x0=50, x1=1030)
        source(cv, '资料：伯克希尔 2011 年致股东信', a, y=1462)


# ======================================================================== 第五章：越开越大
CHAIN = [('R.C. Willey', '盐湖城', '1995', 'R C Willey'), ('Star Furniture', '休斯敦', '1997', 'Star'), ('Jordan’s', '波士顿', '1999', "Jordan's")]
RISKS = [('大件消费，可买可不买', '2024 年家居零售收入 −6.4%'), ('便宜，必须一直便宜下去', '一停下来歇口气，就会失败'), ('靠人的生意', '已经是第三代、第四代')]


def shot_ch5(cv, t):
    # c5a：1994 年股东会，介绍经理人，第一个点到的就是这一家（引出原声）
    t0, t1 = S('c5a') - 0.45, S('sot_blumkins') - 0.2
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bh2007', dict(cap='伯克希尔股东会（2007，奥马哈）', alt=('c_bh2025_stage', dict(cap='伯克希尔股东会（2025，奥马哈）'))))], a)
        k = appear(t, 'c5a', '一九九四年', lead=0.2)
        if k > 0: cv.text('1994 · 伯克希尔股东会', VW / 2, 1010, 56, 'serif_black', gold=True, a=a * k, glow=0.1)
        k2 = appear(t, 'c5a', '介绍旗下')
        if k2 > 0: cv.text('介绍经理人，第一个点到的', VW / 2, 1140, 40, 'sans_bold', col=CREAM, a=a * k2)
        source(cv, '资料：1994 年伯克希尔股东会', a, y=1462)
    # c5b：不只是一家店；每次买进陌生行业，都问新伙伴一句 → 引语卡“家里还有像你们这样的吗？”
    t0, t1 = S('c5b') - 0.45, win2('c5b')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_bm2007', dict(cap='巴菲特与芒格在股东会上（2007）', alt=('c_kiewit', dict(cap='奥马哈基威特大楼，伯克希尔总部所在'))))], a)
        Tq = E('c5b') - 0.15
        ko, _ = swap(t, Tq)
        if ko > 0:
            k = appear(t, 'c5b', '不只是一家店')
            if k > 0: cv.text('带给伯克希尔的，不只是一家店', VW / 2, 1040, 44, 'serif_black', col=CREAM, a=a * k * ko)
            k2 = appear(t, 'c5b', '每当')
            if k2 > 0: chip(cv, '每当买进一个不熟悉的行业', VW / 2, 1170, 32, a * k2 * ko, col=GOLD)
        qcard(cv, 'qmore', t, Tq, t1, cy=1130, en=40, cn=52, a=a, typing=0.9)
        source(cv, '资料：伯克希尔 1997 年致股东信', a, y=1462)
    # c5c：推荐了三家外地同行；同行又推荐同行：1995 R.C. Willey、1997 Star、1999 Jordan’s
    t0, t1 = win2('c5c')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('loc_slc', dict(cap='犹他州盐湖城')), ('loc_houston', dict(cap='休斯敦')), ('c_jordans', dict(cap='Jordan’s 家具店（马萨诸塞州，2015）'))], a,
             bounds=[WT('c5c', '一九九七年'), WT('c5c', '一九九九年')])
        k = appear(t, 'c5c', '推荐了')
        sites = [('奥马哈', k, GOLD_L, 'b')]; arcs = []
        prev = '奥马哈'
        for nm, cty, yr, tw in CHAIN:
            kk = eo((t - WT('c5c', tw) + 0.3) / 0.9)
            sites.append((cty, kk, CREAM, 'b' if cty != '休斯敦' else 'r')); arcs.append((prev, cty, kk, GOLD))
            prev = cty
        if k > 0: usmap(cv, t, a * k, x0=70, y0=900, w=940, h=420, sites=sites, arcs=arcs)
        k2 = appear(t, 'c5c', '三家外地')
        if k2 > 0 and t < WT('c5c', 'R C Willey') - 0.3: chip(cv, '布鲁姆金一家推荐了三家外地的同行', VW / 2, 1370, 28, a * k2, col=CREAM)
        for j, (nm, cty, yr, tw) in enumerate(CHAIN):
            kk = appear(t, 'c5c', tw, lead=0.2)
            if kk > 0: cv.text(f'{yr} · {nm}', 200 + j * 340, 1370, 28, 'sans_bold', col=GOLD_L, a=a * kk)
        source(cv, '资料：伯克希尔 1995、1997、1999 年致股东信', a, y=1462)
    # c5d：家具城自己也走出奥马哈：路易的儿子罗恩和欧文
    t0, t1 = win2('c5d')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('op_flags', dict(cap='NFM 得州店开业典礼（2015）', src=2.0))], a)
        generations(cv, t, a, [appear(t, 'c5d', '路易的儿子') * 0.9 + 0.1 * appear(t, 'c5d', '家具城自己'), appear(t, 'c5d', '路易的儿子'),
                               appear(t, 'c5d', '罗恩')], y0=950, hl=2 if appear(t, 'c5d', '罗恩') > 0 else None)
        k = appear(t, 'c5d', '把这套打法')
        if k > 0: cv.text('把这套打法，搬到别的城市', VW / 2, 1340, 40, 'serif_black', gold=True, a=a * k)
        source(cv, '资料：伯克希尔 2011 年致股东信', a, y=1462)
    # c5e：2003 年堪萨斯城店；人口稀少；25 英亩多停车场有时停不下；正应了“河底”；全美销量最大的家居店
    t0, t1 = win2('c5e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_nfm_kc', dict(cap='NFM 堪萨斯城店', focus=(0.35, 0.5))), ('c_nfm_kc', dict(cap='NFM 堪萨斯城店和它的停车场', focus=(0.65, 0.6)))], a,
             bounds=[WT('c5e', '可二十五英亩')])
        k = appear(t, 'c5e', '二零零三年', lead=0.2)
        if k > 0: cv.text('2003 · 堪萨斯城店开业', VW / 2, 940, 44, 'serif_black', gold=True, a=a * k)
        k2 = appear(t, 'c5e', '人口比较稀少')
        if k2 > 0: chip(cv, '店址：人口比较稀少的一带', 290, 1050, 28, a * k2, col=CREAM)
        k3 = appear(t, 'c5e', '二十五英亩')
        if k3 > 0: chip(cv, '25 英亩多的停车场，有时停不下', 760, 1050, 28, a * k3, col=GOLD_L)
        k4 = appear(t, 'c5e', '河底')
        if k4 > 0: cv.text('“就算你在河底，顾客也会找到你”', VW / 2, 1180, 38, 'serif_semi', col=CREAM, a=a * k4)
        k5 = appear(t, 'c5e', '巴菲特相信')
        if k5 > 0: cv.text('巴菲特相信：全美销量最大的家居店', VW / 2, 1320, 40, 'serif_black', gold=True, a=a * k5, glow=0.1)
        source(cv, '资料：伯克希尔 2003 年致股东信', a, y=1462)
    # c5f：2011 年利润创纪录，是 1983 年的十倍还多
    t0, t1 = win2('c5f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_legends', dict(cap='堪萨斯城西部的 Legends 商圈航拍（2021）', alt=('loc_ks_speedway', dict(cap='堪萨斯城西郊，家具城所在的一带'))))], a)
        k = appear(t, 'c5f', '二零一一年', lead=0.2)
        if k > 0: cv.text('2011 年 · 利润创纪录', VW / 2, 940, 40, 'sans_bold', col=CREAM, a=a * k)
        k1 = appear(t, 'c5f', '一九八三年')
        if k1 > 0:
            blocks(cv, t, WT('c5f', '一九八三年'), 140, 1300, 1, a, s=60, label=None)
            cv.text('1983', 170, 1350, 26, 'oswald', col=GREY, a=a * k1)
        k2 = appear(t, 'c5f', '十倍', lead=0.75)
        if k2 > 0:
            blocks(cv, t, WT('c5f', '十倍'), 330, 1300, 11, a, s=52, per_row=6, stagger=0.05)
            cv.text('2011：十倍还多', 520, 1050, 56, 'serif_black', gold=True, a=a * k2, glow=0.15)
        source(cv, '资料：伯克希尔 2011 年致股东信', a, y=1462)
    # c5g：2015 年达拉斯北郊第三家大店：一个屋顶下 180 万平方英尺
    t0, t1 = win2('c5g')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('op_ribbon', dict(cap='NFM 得州店开业剪彩（2015-05-07）')), ('c_grandscape', dict(cap='达拉斯北郊 The Colony，家具城所在的 Grandscape 商圈（2024）'))], a,
             bounds=[WT('c5g', '一个屋顶下')])
        k = appear(t, 'c5g', '二零一五年', lead=0.2)
        if k > 0: cv.text('2015 · 达拉斯北郊 · 第三家大店', VW / 2, 950, 40, 'serif_black', gold=True, a=a * k)
        k2 = appear(t, 'c5g', '一个屋顶下')
        if k2 > 0:
            e = eexp((t - WT('c5g', '一个屋顶下')) / 1.2)
            cv.rrect(160, 1060, 160 + 760 * e, 1260, 8, GOLD * 0.3, a * k2)
            cv.rrect(160, 1060, 160 + 760 * e, 1260, 8, GOLD, a * k2, fill=False, th=3)
            cv.text('卖场 + 配套仓库 · 一个屋顶下', VW / 2, 1110, 30, 'sans_med', col=CREAM, a=a * eo((t - WT('c5g', '一个屋顶下') - 0.6) / 0.4))   # 框长够了再出字
            cv.text(counter(0, 180, t, WT('c5g', '一百八十万'), 1.0, lambda v: f'{v:.0f} 万平方英尺'), VW / 2, 1195, 60, 'sans_bold', gold=True, a=a * appear(t, 'c5g', '一百八十万', lead=0.25), glow=0.12)
        source(cv, '资料：伯克希尔 2013 年致股东信', a, y=1462)
    # c5h：股东会那一周给股东员工价：2016 年那一周 4550 万美元，平时一周约 900 万
    t0, t1 = win2('c5h')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_nfm_tent', dict(cap='股东会周末，奥马哈家具城门外的大帐篷（2008）')), ('c_nfm_tent2', dict(cap='股东会周末，奥马哈家具城门外的大帐篷（2008）'))], a,
             bounds=[WT('c5h', '二零一六年')])
        k = appear(t, 'c5h', '员工价')
        if k > 0: chip(cv, '股东会那一周：奥马哈店给股东员工价', VW / 2, 925, 30, a * k, col=GOLD)
        k2 = appear(t, 'c5h', '二零一六年')
        if k2 > 0:
            base = 1350
            cv.line((180, base), (900, base), GREY, a * k2, 2)
            e1 = eexp((t - WT('c5h', '平时')) / 0.8); e2 = eexp((t - WT('c5h', '四千五百')) / 1.0)
            if e1 > 0:
                gbar(cv, 260, base - 62 * e1, 440, base, C(150, 140, 120), a, reflect=False)
                cv.text('约 $900 万', 350, base - 62 * e1 - 32, 34, 'sans_bold', col=CREAM, a=a * min(1, e1 * 2))
                cv.text('平时一周', 350, base + 30, 26, 'sans_med', col=CREAM, a=a * min(1, e1 * 2))
            if e2 > 0:
                gbar(cv, 640, base - 315 * e2, 820, base, GOLD, a, glow=0.2, reflect=False)
                cv.text('$4550 万', 730, base - 315 * e2 - 36, 44, 'sans_bold', col=GOLD_L, a=a * min(1, e2 * 2))
                cv.text('2016 年股东会那一周', 730, base + 30, 26, 'sans_med', col=GOLD_L, a=a * min(1, e2 * 2))
        source(cv, '资料：伯克希尔 2014、2016 年致股东信', a, y=1462)
    # c5i：2020 年疫情关店六个多星期，三家大店都创销售纪录；全美最大的三家家居店都是 NFM 的
    t0, t1 = win2('c5i')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo1', dict(cap='NFM 得州店（2015）', src=0.0)), ('c_nfm_kc', dict(cap='NFM 堪萨斯城店', focus=(0.6, 0.5)))], a,
             bounds=[WT('c5i', '巴菲特说')])
        k = appear(t, 'c5i', '二零二零年', lead=0.2)
        if k > 0:
            cv.text('2020', 290, 990, 80, 'oswald', col=GOLD_L, a=a * k)
            chip(cv, '疫情 · 关门六个多星期', 290, 1090, 28, a * appear(t, 'c5i', '疫情'), col=RED_X)
        k2 = appear(t, 'c5i', '三家大店')
        if k2 > 0:
            for j, cty in enumerate(('奥马哈', '堪萨斯城', '达拉斯')):
                kk = eo((t - WT('c5i', '三家大店') - j * 0.2) / 0.4)
                node(cv, 790, 960 + j * 105, cty, a * kk, col=GOLD, size=30, w=300, sub='销售纪录')
        k3 = appear(t, 'c5i', '全美最大')
        if k3 > 0: cv.text('全美最大的三家家居店，都是 NFM 的', VW / 2, 1330, 42, 'serif_black', gold=True, a=a * k3, glow=0.1)
        source(cv, '资料：伯克希尔 2020 年致股东信', a, y=1462)
    # c5j：四个地区零售园区，各地最大；130 英里外的家具城开到得梅因家门口；第五个园区：奥斯汀郊外，2027 年春
    t0, t1 = win2('c5j')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_nfm_kc', dict(cap='NFM 堪萨斯城店', focus=(0.5, 0.5))), ('loc_desmoines', dict(cap='艾奥瓦州得梅因')),
                             ('c_grandscape', dict(cap='达拉斯北郊 The Colony 的 Grandscape 商圈（2024）'))], a,
             bounds=[WT('c5j', '当年远在'), WT('c5j', '按计划')])
        LO, LA = (-104, -88), (28.5, 44.5)
        k = appear(t, 'c5j', '如今')
        kd = appear(t, 'c5j', '得梅因郊外')
        ka = appear(t, 'c5j', '奥斯汀')
        sites = [('奥马哈', k, GOLD_L, 'l'), ('得梅因', kd, GOLD_L, 'r'), ('堪萨斯城', appear(t, 'c5j', '堪萨斯城'), GOLD_L, 'r'),
                 ('达拉斯', appear(t, 'c5j', '达拉斯'), GOLD_L, 'r'), ('奥斯汀', ka, CREAM, 'l')]
        if k > 0: usmap(cv, t, a * k, x0=110, y0=900, w=560, h=480, lon=LO, lat=LA, step=0.3, sites=sites)
        k2 = appear(t, 'c5j', '四个地区')
        if k2 > 0:
            cv.text('4', 850, 1010, 120, 'oswald', col=GOLD_L, a=a * k2, glow=0.15)
            cv.text('个零售园区', 850, 1100, 30, 'sans_med', col=CREAM, a=a * k2)
        k3 = appear(t, 'c5j', '在每个地区')
        if k3 > 0: cv.text('各地最大的家居零售商', 850, 1170, 28, 'sans_bold', col=GOLD_L, a=a * k3)
        if ka > 0:
            cv.text('第五个：奥斯汀郊外', 850, 1270, 30, 'sans_bold', col=CREAM, a=a * ka)
            cv.text('预计 2027 年春天开业', 850, 1320, 26, 'sans_med', col=GREY, a=a * appear(t, 'c5j', '预计'))
        source(cv, '资料：伯克希尔 2025 年年报', a, y=1462)
    # c5k：家具城和它牵出来的三家，2025 年合计约 33 亿美元（业界媒体估算）
    t0, t1 = S('c5k') - 0.45, CHE('ch5')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_jordans2', dict(cap='Jordan’s 家具店（缅因州，2026）', alt=('st_tx_atrium', dict(cap='NFM 得州店卖场（2015）'))))], a)
        tags_row(cv, t, a, [('NFM', S('c5k'), GOLD), ('R.C. Willey', S('c5k') + 0.15, None), ('Star Furniture', S('c5k') + 0.3, None),
                            ('Jordan’s', S('c5k') + 0.45, None)], 950, size=28)
        money(cv, t, WT('c5k', '三十三亿'), '约 $33 亿', VW / 2, 1140, 110, a, sub='2025 年合计销售额')
        k = appear(t, 'c5k', '业界媒体')
        if k > 0: chip(cv, '业界媒体估算', VW / 2, 1320, 28, a * k, col=CREAM)
        source(cv, '资料：Home News Now（2026-06）', a, y=1462)


# ======================================================================== 第六章：还能好多久
def risk_list(cv, t, a, cur, ks, y0=980, dy=140):
    item_list(cv, t, a, RISKS, ks, cur, y0=y0, dy=dy, col=GOLD)


def shot_ch6(cv, t):
    # c6a：再好的生意也有对手盯着；开头那次专访（引出原声）
    t0, t1 = S('c6a') - 0.45, S('sot_attacks') - 0.2
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('cnbc_two2', dict(cap='CNBC 专访现场（2026-07-15）', focus=(0.72, 0.5)))], a)
        k = appear(t, 'c6a', '对手盯着')
        if k > 0: cv.text('再好的生意，也有对手盯着', VW / 2, 1080, 50, 'serif_black', col=CREAM, a=a * k)
        source(cv, '资料：CNBC 专访巴菲特（2026-07-15）', a, y=1462)
    # c6b–c6e：三件事要盯住
    t0, t1 = S('c6b') - 0.45, win2('c6e')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('tx_promo1', dict(cap='NFM 得州店（2015）', src=0.0)), ('al_living', dict(cap='1950 年代的客厅（1958 年影片）', src=5.0)),
                             ('tx_promo2', dict(cap='NFM 得州店卖场（2015）', src=0.0)), ('op_flags', dict(cap='NFM 得州店开业，布鲁姆金家与员工（2015）', src=9.0))], a,
             bounds=[S('c6c'), S('c6d'), S('c6e')])
        k = appear(t, 'c6b', '还能好多久')
        ko, kn = swap(t, S('c6c') - 0.05)
        if k > 0 and ko > 0:
            big_q(cv, t, 'NFM 还能好多久？', 1060, WT('c6b', '还能好多久'), 68, a * ko)
            chip(cv, '至少三件事要盯住', VW / 2, 1220, 34, a * appear(t, 'c6b', '至少') * ko, col=GOLD)
        if kn > 0:
            ts = [S('c6c'), S('c6d'), S('c6e')]
            cur = 0 if t < ts[1] else (1 if t < ts[2] else 2)
            o1, n2 = swap(t, ts[1] - 0.05); o2, n3 = swap(t, ts[2] - 0.05)
            heads = ['第一：大件消费，可买可不买', '第二：便宜，必须一直便宜下去', '第三：这是一门靠人的生意']
            for j, (hd, kk) in enumerate(zip(heads, (o1, n2 * o2, n3))):
                if kk > 0 and (j == cur or (j == cur - 1)):
                    chip(cv, hd, VW / 2, 930, 32, a * kn * kk * eo((t - ts[j] + 0.1) / 0.4), col=GOLD_L)
            if cur == 0 or o1 > 0:
                c64 = counter(0, -6.4, t, WT('c6c', '降了'), 1.0, lambda v: f'{v:.1f}%')
                cv.text('日子一紧，换沙发、换地毯很容易往后推', VW / 2, 1030, 34, 'serif_black', col=CREAM, a=a * kn * o1 * appear(t, 'c6c', '日子一紧'))
                cv.text('2024 年 · 伯克希尔旗下家居零售收入', VW / 2, 1120, 28, 'sans_med', col=CREAM, a=a * kn * o1 * appear(t, 'c6c', '二零二四年'))
                cv.text(c64.replace('-', '−'), VW / 2, 1220, 90, 'sans_bold', col=RED_X, a=a * kn * o1 * appear(t, 'c6c', '降了', lead=0.25), glow=0.12)
                cv.text('主要是销量下降、价格竞争加剧', VW / 2, 1330, 30, 'sans_med', col=CREAM, a=a * kn * o1 * appear(t, 'c6c', '主要是'))
            if cur == 1 and o2 > 0:
                phone(cv, t, 200, 1180, a * n2 * o2 * appear(t, 'c6d', '点几下'), k=eo((t - WT('c6d', '点几下')) / 1.2))
                cv.text('“在零售业，一停下来歇口气，', 640, 1030, 32, 'serif_semi', col=CREAM, a=a * n2 * o2 * appear(t, 'c6d', '在零售业'))
                cv.text('就会失败。”', 640, 1080, 32, 'serif_semi', col=CREAM, a=a * n2 * o2 * appear(t, 'c6d', '在零售业'))
                cv.text('对手总在抄你，还要比你做得更好', 640, 1160, 26, 'sans_med', col=GREY, a=a * n2 * o2 * appear(t, 'c6d', '对手总在'))
                cv.text('点几下手机就能比价', 640, 1250, 30, 'sans_bold', col=CREAM, a=a * n2 * o2 * appear(t, 'c6d', '点几下'))
                cv.text('低成本，得靠每天的效率去守', 640, 1320, 30, 'sans_bold', col=GOLD_L, a=a * n2 * o2 * appear(t, 'c6d', '低成本这条'))
            if cur == 2:
                kg = appear(t, 'c6e', '经营家具城的')
                k4 = appear(t, 'c6e', '第三代')
                generations(cv, t, a * n3, [kg, kg, kg, k4], y0=1000, hl=None, extra=[('第四代', '')], dy=100, size=30)
                if k4 > 0: cv.text('还能再传多少代，谁也不敢打包票', VW / 2, 1405, 28, 'sans_bold', col=GOLD_L, a=a * appear(t, 'c6e', '还能再传') * n3)
                k5 = appear(t, 'c6e', '一家人天天')
                if k5 > 0 and kg <= 0: cv.text('B 太太的秘诀：一家人天天守在店里', VW / 2, 1150, 40, 'serif_black', col=CREAM, a=a * k5 * n3)
        source(cv, '资料：伯克希尔 2025 年年报；1995、2020 年致股东信', a, y=1462)
    # c6f：伯克希尔不单独公布 NFM 的营收利润；2025 年年报：除了 NFM，其他零售利润持平或下降
    t0, t1 = S('c6f') - 0.45, CHE('ch6')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_kiewit', dict(cap='奥马哈基威特大楼，伯克希尔总部所在'))], a)
        k = appear(t, 'c6f', '不单独公布')
        if k > 0: chip(cv, '伯克希尔不单独公布 NFM 的营收和利润', VW / 2, 925, 30, a * k, col=CREAM)
        k2 = appear(t, 'c6f', '二零二五年年报', lead=0.2)
        if k2 > 0:
            cv.rrect(120, 990, 960, 1200, 10, PAPER, a * k2 * 0.95)
            cv.text('2025 年年报（10-K）· 零售板块', 150, 1025, 22, 'sans_med', col=INKD, a=a * k2, anchor='l')
            cv.text('With the exception of NFM, our retailing businesses', 150, 1085, 28, 'typewriter', col=INKD, a=a * k2, anchor='l')
            cv.text('generated flat or lower earnings in 2025 …', 150, 1130, 28, 'typewriter', col=INKD, a=a * k2, anchor='l')
            e = eo((t - WT('c6f', '除了') - 0.2) / 0.6)
            if e > 0:
                x0_, x1_ = 150, 150 + text_size('With the exception of NFM', 'typewriter', 28)[0]
                cv.rect(x0_, 1100, x0_ + (x1_ - x0_) * e, 1104, GOLD_D, a * k2)
            cv.text('除了 NFM，其他零售公司的利润都持平或下降', VW / 2, 1240, 30, 'sans_bold', col=CREAM, a=a * appear(t, 'c6f', '除了'))
        k3 = appear(t, 'c6f', '也就是说')
        if k3 > 0: cv.text('NFM 那一年利润是涨的', VW / 2, 1320, 40, 'serif_black', gold=True, a=a * k3)
        k4 = appear(t, 'c6f', '涨了多少')
        if k4 > 0: chip(cv, '涨了多少，外人并不知道', VW / 2, 1395, 28, a * k4, col=GREY)
        source(cv, '资料：伯克希尔 2025 年年报', a, y=1462)


# ======================================================================== 第七章：带走什么 + 下期预告
LESSONS = [('低价不是护城河，学不来的低成本才是', '优势要真，对手要长期学不来：规模、一家人、甘愿少赚'),
           ('好价钱不靠捡便宜', '四倍左右的税前利润，买一门还在长大的好生意'),
           ('看人比看报表更要紧', '可该写进合同的，一条也不能少')]


def shot_ch7(cv, t):
    # c7a–c7d：三件事
    t0, t1 = S('c7a') - 0.45, win2('c7d')[1]
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('st_card01', dict(cap='NFM 广告片尾（2001）', focus=(0.5, 0.45))), ('st_tx_atrium', dict(cap='NFM 得州店卖场（2015）')),
                             ('doc_proposal1', dict(cap='1983 年收购提议书', fit='contain', focus=(0.5, 0.3))), ('doc_proposal2', dict(cap='提议书签字页', fit='contain', focus=(0.5, 0.6)))], a,
             bounds=[S('c7b'), S('c7c'), S('c7d')])
        ts = [S('c7b'), S('c7c'), S('c7d')]
        cur = 0 if t < ts[1] else (1 if t < ts[2] else 2)
        k0 = appear(t, 'c7a', '三件事')
        if k0 > 0: cv.text('回头看这笔交易，带走三件事', VW / 2, 920, 32, 'sans_med', col=CREAM, a=a * k0)
        item_list(cv, t, a, LESSONS, [eo((t - x + 0.1) / 0.45) for x in ts], cur, y0=1040, dy=140)
        source(cv, '资料：伯克希尔 1984、1989、1990、1992 年致股东信', a, y=1462)
    # c7e：卖得便宜，说真话。能一直卖得便宜靠学不来的低成本；说真话是那笔交易的底气
    t0, t1 = win2('c7e')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_nfm_kc', dict(cap='NFM 堪萨斯城店'))], a)
        k = appear(t, 'c7e', '卖得便宜', lead=0.2)
        if k > 0:
            cv.text('卖得便宜', 290, 980, 64, 'serif_black', gold=True, a=a * k, glow=0.15)
            cv.text('说真话', 790, 980, 64, 'serif_black', gold=True, a=a * appear(t, 'c7e', '说真话'), glow=0.15)
        k2 = appear(t, 'c7e', '能一直')
        if k2 > 0:
            arrow(cv, (290, 1040), (290, 1130), a * k2, GOLD_D, k=k2)
            cv.text('学不来的低成本', 290, 1180, 38, 'serif_black', col=CREAM, a=a * k2)
            cv.text('能一直便宜下去', 290, 1240, 26, 'sans_med', col=GREY, a=a * k2)
        k3 = appear(t, 'c7e', '说真话，是')
        if k3 > 0:
            arrow(cv, (790, 1040), (790, 1130), a * k3, GOLD_D, k=k3)
            cv.text('那笔交易的底气', 790, 1180, 38, 'serif_black', col=CREAM, a=a * k3)
            cv.text('没审计，一个字没改', 790, 1240, 26, 'sans_med', col=GREY, a=a * k3)
        source(cv, '资料：伯克希尔 1984 年致股东信', a, y=1462)
    # c7f：一张支票，换一句话。两位主角都已经走了；那句话，四十多年来一直算数
    t0, t1 = win2('c7f')
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_rb_pac', dict(cap='奥马哈的罗丝·布鲁姆金表演艺术中心')), ('c_brk2015', dict(cap='伯克希尔股东会（2015）'))], a, bounds=[WT('c7f', '交易的两位')])
        k = appear(t, 'c7f', '一张支票', lead=0.2)
        check_art(cv, VW / 2, 1080, 0.85, a * k, amount='$55,350,000', rot=-0.04)
        ko, kn = swap(t, WT('c7f', '那句话'))
        if k > 0: cv.text('一张支票，换一句话', VW / 2, 1290, 52, 'serif_black', gold=True, a=a * k * ko, glow=0.2)
        k2 = appear(t, 'c7f', '交易的两位')
        if k2 > 0: cv.text('B 太太（1893–1998）· 巴菲特（1930–2026）', VW / 2, 1395, 28, 'sans_med', col=CREAM, a=a * k2)
        if kn > 0:
            cv.text('那句话，四十多年来，一直算数', VW / 2, 1310, 46, 'serif_black', gold=True, a=a * kn, glow=0.2)
        source(cv, '资料：伯克希尔 1984 年致股东信；伯克希尔公告（2026-12-01）', a, y=1462)
    # p1–p4：下期预告：GEICO
    t0, t1 = S('p1') - 0.45, CH['end'][0] + 0.4
    a = A(t, t0, t1)
    if a > 0:
        vseq(cv, t, t0, t1, [('c_costco_int2', dict(cap='Costco 卖场')), ('st_tx_atrium', dict(cap='NFM 得州店卖场（2015）')),
                             ('loc_union62', dict(cap='华盛顿联合车站的火车（1962）', focus=(0.55, 0.45))),
                             ('loc_union_hall', dict(cap='华盛顿联合车站的候车大厅（20 世纪初）', focus=(0.5, 0.5)))], a,
             bounds=[S('p2'), S('p3'), WT('p3', '敲开了')])
        ko1, kn1 = swap(t, S('p2'))
        if ko1 > 0:
            k = appear(t, 'p1', '二零零七年', lead=0.2)
            if k > 0: cv.text('2007 年致股东信 · 低成本护城河', VW / 2, 950, 34, 'sans_med', col=CREAM, a=a * k * ko1)
            tags_row(cv, t, a * ko1, [('Costco', WT('p1', '一家是'), GOLD), ('GEICO', WT('p1', '另一家'), GOLD_L)], 1110, size=48)
        ko2, kn2 = swap(t, S('p3') + 0.8)
        if kn1 > 0 and ko2 > 0:
            cv.text('家具城', 290, 1000, 48, 'serif_black', gold=True, a=a * kn1 * ko2)
            cv.text('一家人天天守在店里', 290, 1080, 32, 'sans_med', col=CREAM, a=a * kn1 * ko2)
            cv.text('GEICO', 790, 1000, 48, 'serif_black', gold=True, a=a * kn1 * ko2 * appear(t, 'p2', '盖可的'))
            cv.text('绕开中间人', 790, 1080, 32, 'sans_med', col=CREAM, a=a * kn1 * ko2 * appear(t, 'p2', '绕开'))
            cv.text('低成本，靠的东西不一样', VW / 2, 1220, 40, 'serif_black', col=GOLD_L, a=a * kn1 * ko2 * appear(t, 'p2', '绕开'))
        ko3, kn3 = swap(t, S('p4'))
        if kn2 > 0 and ko3 > 0:
            k = appear(t, 'p3', '一九五一年', lead=0.2)
            if k > 0: cv.text('1951 · 1 · 一个星期六', VW / 2, 960, 52, 'oswald', col=GOLD_L, a=a * k * ko3)
            chip(cv, '20 岁的巴菲特 · 坐火车去华盛顿', VW / 2, 1070, 32, a * appear(t, 'p3', '二十岁') * ko3, col=CREAM)
            k2 = appear(t, 'p3', '敲开了')
            if k2 > 0: cv.text('敲开紧闭的大门', VW / 2, 1180, 46, 'serif_black', col=CREAM, a=a * k2 * ko3)
            k3 = appear(t, 'p3', '门后')
            if k3 > 0: cv.text('一位高管陪他聊了四个小时左右', VW / 2, 1270, 36, 'sans_bold', col=GOLD_L, a=a * k3 * ko3)
        if kn3 > 0:
            cv.text(END_L, VW / 2, END_Y, END_SZ, 'serif_black', gold=True, a=a * kn3, glow=0.2)
            big_q(cv, t, '那半天，他听懂了什么？', 1080 if not HZ else 1010, WT('p4', '那半天'), 56, a * kn3)
        source(cv, '资料：伯克希尔 1995、2007 年致股东信', a, y=1462)
