"""信息图组件库（扁平矢量，参数化复用）。规则见系列 CLAUDE.md 第五、六节。

每个组件：构造时只收参数（时刻一律是旁白词锚点 WT(...) 的结果），draw(cv, t) 逐帧绘制。
公共参数 out：整个组件开始淡出的时刻（None = 跟随镜头结束）。
只用五种动效：淡入、逐格填充/排空、滑杆移动、弧线生长、数字滚动跳变；缓动一律 ease-out。
ChapterTag 在 kit/chrome.py，BrandEnding 在 kit/ending.py。
"""
import json, math, os
import cv2
import numpy as np
from style import (W, H, FPS, KIT, YELLOW, GREEN, RED, PGOLD, WHITE, GREY, DARK, CREAM, BLACK, SEM, DUR, XFADE,
                   prog, life, fade_out, fill, slide, arc, roll, fmt_num, cl)
from canvas import text_width


def col(c):
    return SEM[c] if isinstance(c, str) else np.asarray(c, np.float32)


class Comp:
    t_in = None
    out = None

    def alpha(self, t):
        return life(t, self.t_in, self.out)

    def last(self):
        """组件里最后一样东西入场的时刻（逐行出现的图表用；render._hold 的 hold_rows 据此保证最后一行看得清，S01E07 起）"""
        ts = [self.t_in]; ok = lambda v: isinstance(v, (int, float)) and v < 1e8
        n = type(self).__name__
        if n == 'BarChart': ts += [b[3] for b in self.bars]
        elif n == 'LedgerTable': ts += [r[2] for r in self.rows] + ([self.total[2]] if self.total else [])
        elif n == 'CompareTable': ts += [r[2] for r in self.rows] + [c[1] for r in self.rows for c in r[1] if isinstance(c, tuple)]
        elif n == 'StackBar': ts += [p[3] for p in self.parts]
        elif n == 'CrossSection': ts += [p[2] for p in self.steps] + ([self.cut[1]] if self.cut else [])
        elif n == 'VerdictCard': ts += [i[3] for i in self.items]
        elif n == 'Chips': ts += [i[1] for i in self.items]
        elif n == 'TitleCard': ts += [self.t_sub] if self.sub else []
        elif n == 'QuoteCard': ts += [self.t_zh]
        return max(v for v in ts if ok(v))


def tri_check(cv, x, y, s, c, a, kind):
    """✓ / × 用折线画（不依赖字体字形）"""
    if kind == '✓':
        cv.poly([(x - s * 0.45, y), (x - s * 0.1, y + s * 0.35), (x + s * 0.5, y - s * 0.4)], c, a, stroke=max(3, s * 0.16), closed=False)
    else:
        cv.line((x - s * 0.38, y - s * 0.38), (x + s * 0.38, y + s * 0.38), c, a, max(3, s * 0.16))
        cv.line((x - s * 0.38, y + s * 0.38), (x + s * 0.38, y - s * 0.38), c, a, max(3, s * 0.16))


# ====================================================================== 2 PriceTag
class PriceTag(Comp):
    """黑底金边价格牌：小标题 + 金色大金额 + 单位；左上挂孔，上方一根吊线。
    amount 可以是数字（配 prefix / dec，入场时数字滚动）或现成字符串（如 '10–12'）。"""

    def __init__(self, at, amount, unit='', title='', x=960, y=480, prefix='¥', dec=0, rolling=False, scale=1.0, out=None, hang=True):
        self.t_in, self.out = at, out
        self.v, self.unit, self.title, self.x, self.y = amount, unit, title, x, y
        self.prefix, self.dec, self.rolling, self.s, self.hang = prefix, dec, rolling, scale, hang

    def text_amount(self, t):
        if isinstance(self.v, (int, float)):
            v = roll(t, self.t_in, 0, self.v, 0.9) if self.rolling else self.v
            return self.prefix + fmt_num(v, self.dec)
        return self.prefix + str(self.v)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        s = self.s; amt = self.text_amount(t); full = self.prefix + (fmt_num(self.v, self.dec) if isinstance(self.v, (int, float)) else str(self.v))
        pa, pu, pt = 76 * s, 40 * s, 26 * s
        wa = text_width(full, 'sans_k', int(pa)); wu = text_width(self.unit, 'sans_b', int(pu)) if self.unit else 0
        wt = text_width(self.title, 'sans_b', int(pt)) if self.title else 0
        w = max(wa + wu + 10 * s + 70 * s, wt + 88 * s)      # 小标题两侧各留 44：长标题的首字不碰挂孔
        h = (pa + (pt + 18 * s if self.title else 0)) + 44 * s
        x0, y0 = self.x - w / 2, self.y - h / 2; x1, y1 = x0 + w, y0 + h
        if self.hang:
            cv.line((x0 + 26 * s, y0 - 70 * s), (x0 + 26 * s, y0 + 20 * s), PGOLD, a * 0.75, 2)
            if a > 0.5: cv.boxes.append(('line', f'「{self.title}」的吊线', x0 + 26 * s - 1, y0 - 70 * s, x0 + 26 * s + 1, y0, a))   # 让机检查得到吊线压字
        cv.shadow(x0, y0, x1, y1, a=0.45 * a)
        cv.rect(x0, y0, x1, y1, DARK, a * 0.93, r=12 * s)
        cv.rect(x0, y0, x1, y1, PGOLD, a, r=12 * s, stroke=3 * s)
        cv.circle((x0 + 26 * s, y0 + 22 * s), 6 * s, PGOLD, a, stroke=2)
        yy = y0 + 22 * s
        if self.title:
            cv.text(self.title, self.x, yy + pt / 2 + 4 * s, pt, 'sans_b', PGOLD, a * 0.95, 'm', kind='comp'); yy += pt + 18 * s
        ya = yy + pa / 2 + 4 * s
        xa = self.x - (wa + wu + 10 * s) / 2
        cv.text(amt, xa, ya, pa, 'sans_k', PGOLD, a, 'l', kind='comp')
        if self.unit: cv.text(self.unit, xa + wa + 10 * s, ya + pa * 0.12, pu, 'sans_b', PGOLD, a, 'l', kind='comp')


# ====================================================================== 3 LedgerTable
class LedgerTable(Comp):
    """算账表：rows=[(项目, 金额, 时刻)]，逐行入账（金额滚动），total=(项目, 金额, 时刻) 总计行高亮（黄底逐格填充）。
    金额为负的行标红。fmt: 金额格式，如 '¥{:.1f}'。note：表下小字（如“演示数据”）。"""

    def __init__(self, title, rows, total=None, x=960, y=520, w=900, row_h=78, fmt='¥{:g}', t_in=None, out=None, note=None, extra=None,
                 plus=False):
        self.title, self.rows, self.total, self.x, self.y, self.w, self.rh, self.fmt = title, rows, total, x, y, w, row_h, fmt
        self.t_in = t_in if t_in is not None else rows[0][2]
        self.out, self.note, self.extra = out, note, extra
        self.plus = plus               # True：第一行（基数，如营收 ¥100）以外的正数行加“+”（加回的收入），负数行照旧“−”

    def money(self, v, final=None, sign=False):
        if final is not None:          # 滚动中途按终值的小数位取整，不出现 3.53765 这类长尾
            d = len(f'{abs(final):g}'.partition('.')[2]); v = round(v, d)
        f = self.fmt                   # fmt 可以是格式串，也可以是函数（如“100 以下保留一位小数”）
        return ('−' if v < 0 else ('+' if sign and v > 0 else '')) + (f(abs(v)) if callable(f) else f.format(abs(v)))

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.rows) + (1 if self.total else 0)
        h = 96 + n * self.rh + 30 + (40 if self.note else 0)
        x0, y0 = self.x - self.w / 2, self.y - h / 2; x1 = x0 + self.w
        cv.shadow(x0, y0, x1, y0 + h, a=0.4 * a)
        cv.rect(x0, y0, x1, y0 + h, DARK, a * 0.80, r=18)
        cv.text(self.title, x0 + 44, y0 + 52, 38, 'sans_b', YELLOW, a, 'l', kind='comp')
        cv.rect(x0 + 44, y0 + 92, x1 - 44, y0 + 94, WHITE, a * 0.35)
        y = y0 + 96 + self.rh / 2
        for k, (name, v, tr) in enumerate(self.rows):
            ar = a * prog(t, tr)
            if ar > 0.003:
                c = RED if v < 0 else (GREEN if self.plus and k > 0 else WHITE)
                cv.text(name, x0 + 44, y, 38, 'sans_m', WHITE, ar, 'l', kind='comp')
                cv.text(self.money(roll(t, tr, 0, v, 0.6), v, sign=self.plus and k > 0), x1 - 44, y, 42, 'sans_k', c, ar, 'r', kind='comp')
                cv.rect(x0 + 44, y + self.rh / 2 - 1, x1 - 44, y + self.rh / 2, GREY, ar * 0.35)
            y += self.rh
        if self.total:
            name, v, tt = self.total
            ar = a * prog(t, tt)
            if ar > 0.003:
                p = fill(t, tt, 0.6)
                cv.rect(x0 + 28, y - self.rh / 2 + 6, x0 + 28 + (self.w - 56) * p, y + self.rh / 2 - 6, YELLOW, a * 0.18, r=8)
                cv.rect(x0 + 44, y - self.rh / 2 + 2, x1 - 44, y - self.rh / 2 + 5, WHITE, ar * 0.8)
                cv.text(name, x0 + 44, y, 40, 'sans_b', YELLOW, ar, 'l', kind='comp')
                cv.text(self.money(roll(t, tt, 0, v, 0.9), v), x1 - 44, y, 52, 'sans_k', YELLOW if v >= 0 else RED, ar, 'r', kind='comp')
            y += self.rh
        if self.note:
            cv.text(self.note, x1 - 44, y0 + h - 34, 24, 'sans_m', GREY, a * 0.9, 'r', kind='comp')


# ====================================================================== 4 ProfitPool
class ProfitPool(Comp):
    """利润池：一条总宽代表全部收入（或全部利润），parts=[(名称, 份额0..1, 颜色, 时刻, 利润率或None)]。
    每块在时刻到来时由左向右填满并点亮；给了利润率时块高按利润率（贝恩式利润池）。"""

    def __init__(self, title, parts, x=960, y=560, w=1500, h=200, t_in=None, out=None, unit_note=None):
        self.title, self.parts, self.x, self.y, self.w, self.h = title, parts, x, y, w, h
        self.t_in = t_in if t_in is not None else parts[0][3]; self.out, self.unit_note = out, unit_note

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0 = self.x - self.w / 2; base = self.y + self.h / 2
        cv.text(self.title, self.x, self.y - self.h / 2 - 125, 40, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        mx = max([p[4] for p in self.parts if p[4] is not None] or [1])
        x = x0
        for name, share, c, tp, margin in self.parts:
            bw = self.w * share; bh = self.h * (margin / mx if margin is not None else 1)
            cv.rect(x + 2, base - bh, x + bw - 2, base, GREY, a * 0.22, r=6)                 # 未点亮：灰
            p = fill(t, tp, 0.6)
            if p > 0:
                cv.rect(x + 2, base - bh, x + 2 + (bw - 4) * p, base, col(c), a * 0.92, r=6)
                ap = a * prog(t, tp)
                pct = f'{share * 100:.0f}%'
                cv.text(pct, x + bw / 2, base - bh - 34, 40, 'sans_k', WHITE, ap, 'm', shadow=0.5, kind='comp')
                cv.text(name, x + bw / 2, base + 40, 30, 'sans_b', WHITE, ap, 'm', shadow=0.5, kind='comp')
                if margin is not None:
                    cv.text(f'利润率 {margin:g}%', x + bw / 2, base + 80, 24, 'sans_m', GREY, ap, 'm', kind='comp')
            x += bw
        if self.unit_note: cv.text(self.unit_note, x0 + self.w, base + 120, 22, 'sans_m', GREY, a, 'r', kind='comp')


# ====================================================================== 4b StackBar
class StackBar(Comp):
    """拆账条（S01E02 起）：一根横条代表一笔总额（如一件 T 恤的 ¥100），parts=[(名称, 金额, 颜色, 时刻)] 从左到右逐段填满。
    金额写在段上方、名称写在段下方；窄段的标签自动错层并画引线，互不重叠。
    颜色可写 'white' 或 ('white', 0.8)（同一色系用不同透明度区分）。
    spans=[(起段, 止段(含), 标签, 时刻)]：在条上方用括号标出一组段（如“营业额 ¥88.5”）。
    total：总额（缺省 = 各段之和，决定比例尺）；fmt：金额格式；note：右下小字（口径）。"""

    LV = 46          # 错层间距

    def __init__(self, title, parts, x=960, y=540, w=1600, h=108, total=None, fmt='¥{:.1f}', spans=(), t_in=None, out=None, note=None,
                 val_size=46, name_size=32, mark=None, panel=None):
        self.panel = panel             # (上边界, 下边界)：压在清晰实拍上时，条后面垫一块深色面板（S01E03 第四版起）
        self.mark = mark               # (金额, 文字, 时刻)：条上的红色竖线，如“收入只有 ¥100”（S01E07 起）
        self.title, self.parts, self.x, self.y, self.w, self.h, self.fmt = title, parts, x, y, w, h, fmt
        self.total = total if total is not None else sum(p[1] for p in parts)
        self.spans, self.note, self.vs, self.ns = list(spans), note, val_size, name_size
        self.LV = max(46, val_size + 8)
        self.t_in = t_in if t_in is not None else parts[0][3]; self.out = out
        x0 = x - w / 2; acc = 0.0; self.geo = []
        last_v, last_n = {}, {}
        for name, v, c, tp in parts:
            a0 = x0 + w * acc / self.total; acc += v; a1 = x0 + w * acc / self.total; cx = (a0 + a1) / 2
            sv = fmt.format(v); wv = text_width(sv, 'sans_k', val_size); wn = text_width(name, 'sans_b', name_size)
            lv = next(k for k in range(6) if cx - wv / 2 > last_v.get(k, -1e9) + 14); last_v[lv] = cx + wv / 2
            ln = next(k for k in range(6) if cx - wn / 2 > last_n.get(k, -1e9) + 16); last_n[ln] = cx + wn / 2
            self.geo.append((a0, a1, cx, sv, lv, ln))
        rows = [(g[5], g[2] - text_width(p[0], 'sans_b', name_size) / 2 - 8, g[2] + text_width(p[0], 'sans_b', name_size) / 2 + 8) for g, p in zip(self.geo, parts)]
        hit = lambda X, ln: any(r < ln and l < X < h_ for r, l, h_ in rows)
        self.lead = [next((X for X in (cx, a0 + 5, a1 - 5) if not hit(X, ln)), cx) for a0, a1, cx, _, _, ln in self.geo]   # 名称引线避开上一行的字
        self.top_levels = max([g[4] for g in self.geo] + [0])

    @staticmethod
    def _col(c):
        return (col(c[0]), c[1]) if isinstance(c, tuple) else (col(c), 0.95)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        if self.panel:
            px0, px1 = self.x - self.w / 2 - 50, self.x + self.w / 2 + 50
            cv.shadow(px0, self.panel[0], px1, self.panel[1], a=0.4 * a); cv.rect(px0, self.panel[0], px1, self.panel[1], DARK, a * 0.84, r=18)
        x0, x1 = self.x - self.w / 2, self.x + self.w / 2; yt, yb = self.y - self.h / 2, self.y + self.h / 2
        span_y = yt - 40 - self.LV * (self.top_levels + 1)
        title_y = span_y - (80 if self.spans else 30)
        cv.text(self.title, self.x, title_y, 42, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        cv.rect(x0, yt, x1, yb, GREY, a * 0.18, r=6)
        cv.rect(x0, yt, x1, yb, GREY, a * 0.55, r=6, stroke=2)
        for (name, v, c, tp), (a0, a1, cx, sv, lv, ln), lx in zip(self.parts, self.geo, self.lead):
            p = fill(t, tp, 0.6)
            if p <= 0: continue
            cc, ca = self._col(c)
            cv.rect(a0 + 1.5, yt + 2, a0 + 1.5 + max(1.0, (a1 - a0 - 3) * p), yb - 2, cc, a * ca, r=4)
            ap = a * prog(t, tp)
            vy = yt - 32 - self.LV * lv
            if lv: cv.line((cx, yt - 4), (cx, vy + 20), WHITE, ap * 0.55, 2)
            cv.text(sv, cx, vy, self.vs, 'sans_k', cc if cc is not GREY else WHITE, ap, 'm', shadow=0.5, kind='comp')
            ny = yb + 32 + self.LV * ln
            if ln: cv.line((lx, yb + 4), (lx, ny - 18), WHITE, ap * 0.55, 2)
            cv.text(name, cx, ny, self.ns, 'sans_b', WHITE, ap, 'm', shadow=0.5, kind='comp')
        for i0, i1, lab, ts in self.spans:
            asp = a * prog(t, ts)
            if asp <= 0.003: continue
            s0, s1 = self.geo[i0][0] + 3, self.geo[i1][1] - 3
            cv.line((s0, span_y + 14), (s0, span_y), YELLOW, asp, 3); cv.line((s1, span_y + 14), (s1, span_y), YELLOW, asp, 3)
            cv.line((s0, span_y), (s1, span_y), YELLOW, asp, 3)
            cv.text(lab, (s0 + s1) / 2, span_y - 30, 36, 'sans_b', YELLOW, asp, 'm', shadow=0.5, kind='comp')
        if self.mark:
            mv, ms, mt = self.mark; am = a * prog(t, mt)
            if am > 0.003:
                X = x0 + self.w * mv / self.total; ln = max([g[5] for g in self.geo] + [0])
                cv.rect(X - 3, yt - 16, X + 3, yb + 10, RED, am, r=2); cv.rect(X - 3, yb + 56 + self.LV * ln, X + 3, yb + 50 + self.LV * (ln + 1), RED, am, r=2)
                cv.text(ms, X, yb + 74 + self.LV * (ln + 1), 38, 'sans_k', RED, am, 'm', shadow=0.5, kind='comp')
        if self.note:
            ln_max = max([g[5] for g in self.geo] + [0])
            cv.text(self.note, x0 if self.mark else x1, yb + 32 + self.LV * (ln_max + 1) + 10, 26, 'sans_m', GREY, a * 0.95, 'l' if self.mark else 'r', shadow=0.5, kind='comp')


# ====================================================================== 5 DotMatrix
class DotMatrix(Comp):
    """点阵图标：用圆点拼主体物。shape：字符串列表（'x' = 一个点）或 (行, 列)。
    lit=[(点亮个数, 时刻, 颜色)]：按 order 逐格填充；glow=True 时点亮的点有淡光晕（不压文字）。"""

    def __init__(self, shape, lit, x=960, y=520, r=11, gap=30, order='bt', t_in=None, out=None, dim=0.22, glow=False, label=None):
        if isinstance(shape, tuple):
            rows, cols = shape; shape = ['x' * cols] * rows
        pts = [(c, r_) for r_, line in enumerate(shape) for c, ch in enumerate(line) if ch != ' ' and ch != '.']
        cols = max(len(l) for l in shape); rows = len(shape)
        key = {'bt': lambda p: (-p[1], p[0]), 'tb': lambda p: (p[1], p[0]), 'lr': lambda p: (p[0], p[1])}[order]
        self.pts = sorted(pts, key=key)
        self.x0 = x - (cols - 1) * gap / 2; self.y0 = y - (rows - 1) * gap / 2
        self.r, self.gap, self.lit, self.dim, self.glow, self.label = r, gap, lit, dim, glow, label
        self.t_in = t_in if t_in is not None else lit[0][1]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.pts)
        colors = [None] * n
        for cnt, tl, c in self.lit:          # 逐格填充：在 0.8 秒内依次点亮到 cnt 个
            if tl is None or t < tl: continue
            k = int(round(cnt * fill(t, tl, 0.8)))
            for i in range(min(k, n)): colors[i] = col(c)
        for i, (cx, cy) in enumerate(self.pts):
            X, Y = self.x0 + cx * self.gap, self.y0 + cy * self.gap
            if colors[i] is None:
                cv.circle((X, Y), self.r, GREY, a * self.dim)
            else:
                if self.glow: cv.circle((X, Y), self.r * 1.8, colors[i], a * 0.18)
                cv.circle((X, Y), self.r, colors[i], a)
        if self.label:
            s, tl = self.label
            cv.text(s, self.x0 + (max(p[0] for p in self.pts)) * self.gap / 2, self.y0 + (max(p[1] for p in self.pts)) * self.gap + 60,
                    34, 'sans_b', WHITE, a * prog(t, tl), 'm', shadow=0.5, kind='comp')


# ====================================================================== 6 MapArc
_PROV = None


def provinces():
    global _PROV
    if _PROV is None:
        _PROV = json.load(open(os.path.join(KIT, 'assets', 'cn_provinces_ne10.json')))['provinces']
    return _PROV


CITY = {  # 城市经纬度（市中心，近似到 0.1°）
    '北京': (116.4, 39.9), '上海': (121.5, 31.2), '广州': (113.3, 23.1), '深圳': (114.1, 22.5), '成都': (104.1, 30.7),
    '武汉': (114.3, 30.6), '西安': (108.9, 34.3), '杭州': (120.2, 30.3), '重庆': (106.5, 29.6), '郑州': (113.6, 34.7),
    '济南': (117.0, 36.7), '哈尔滨': (126.6, 45.8), '南京': (118.8, 32.1), '长沙': (112.9, 28.2), '昆明': (102.7, 25.0), '淄博': (118.1, 36.8), '番禺': (113.4, 22.9), '佛山': (113.1, 23.0),
}


class MapArc(Comp):
    """省份 + 城市点 + 弧线生长（示意）。系列规定：不拼全国轮廓（最多 6 个省），右上角标“示意”。
    provinces=[(省名, 颜色, 时刻, 标签或None[, (dx, dy) 标签外移])]；cities=[(城市, 时刻)]；arcs=[(起点, 终点, 时刻)]，起终点可为省名或城市名。
    view=(经度min, 经度max, 纬度min, 纬度max) 地图取景；box=(x0, y0, x1, y1) 屏幕区域。"""

    def __init__(self, provinces_, cities=(), arcs=(), view=(98, 135, 20, 54), box=(360, 150, 1560, 900), t_in=None, out=None,
                 title=None, caption='示意', arc_color='yellow'):
        assert len(provinces_) <= 6, 'MapArc 不拼全国轮廓：最多 6 个省（全图需用标准地图 + 审图号）'
        self.pv, self.cities, self.arcs, self.view, self.box = provinces_, list(cities), list(arcs), view, box
        self.t_in = t_in if t_in is not None else min([p[2] for p in provinces_] + [c[1] for c in cities])
        self.out, self.title, self.caption, self.arc_color = out, title, caption, arc_color
        lo0, lo1, la0, la1 = view; x0, y0, x1, y1 = box
        k = min((x1 - x0) / ((lo1 - lo0) * math.cos(math.radians((la0 + la1) / 2))), (y1 - y0) / (la1 - la0))
        self.k = k; self.kx = k * math.cos(math.radians((la0 + la1) / 2))
        self.cx0 = (x0 + x1) / 2 - (lo0 + lo1) / 2 * self.kx; self.cy0 = (y0 + y1) / 2 + (la0 + la1) / 2 * k
        P = provinces()
        self.geom = {n: [[self.proj(lo, la) for lo, la in ring] for ring in P[n]] for n, *_ in provinces_}

    def proj(self, lo, la):
        return (self.cx0 + lo * self.kx, self.cy0 - la * self.k)

    def anchor(self, name):
        if name in CITY: return self.proj(*CITY[name])
        rings = self.geom[name]; big = max(rings, key=len); p = np.array(big)
        return tuple(p.mean(0))

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0, y0, x1, y1 = self.box
        if self.title: cv.text(self.title, (x0 + x1) / 2, y0 - 8, 38, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, x1, y1 - 14, 24, 'sans_m', GREY, a, 'r', shadow=0.5, kind='comp')   # 右下角，避开标题
        for p in self.pv:
            name, c, tp = p[:3]
            ap = a * prog(t, tp)
            if ap <= 0.003: continue
            cv.polys(self.geom[name], col(c), ap * 0.85)
            for ring in self.geom[name]: cv.poly(ring, WHITE, ap * 0.55, stroke=1.5)
        ac = col(self.arc_color)
        for s, e, ta in self.arcs:
            p = arc(t, ta, 0.9)
            if p <= 0: continue
            A, B = np.array(self.anchor(s)), np.array(self.anchor(e))
            mid = (A + B) / 2; d = B - A; nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
            if nrm[1] > 0: nrm = -nrm
            C = mid + nrm * np.linalg.norm(d) * 0.28
            u = np.linspace(0, p, max(4, int(60 * p)))[:, None]
            pts = (1 - u) ** 2 * A + 2 * (1 - u) * u * C + u ** 2 * B
            cv.poly(pts, ac, a * 0.95, stroke=3.5, closed=False)
            cv.circle(tuple(pts[-1]), 7, ac, a)
        for name, tc in self.cities:
            ap = a * prog(t, tc)
            if ap <= 0.003: continue
            px, py = self.anchor(name)
            cv.circle((px, py), 9, WHITE, ap); cv.circle((px, py), 15, WHITE, ap * 0.8, stroke=2)
            cv.text(name, px + 24, py, 28, 'sans_b', WHITE, ap, 'l', stroke=2, shadow=0.6, kind='comp')
        for p in self.pv:     # 省名标签最后画，不被弧线和邻省盖住；第 5 项 (dx, dy) 把标签挪到省外并画引线
            name, c, tp, lab = p[:4]; off = p[4] if len(p) > 4 else None
            ap = a * prog(t, tp)
            if ap <= 0.003 or not lab: continue
            px, py = self.anchor(name)
            if off:
                lx, ly = px + off[0], py + off[1]
                cv.line((px, py), (lx - 70 * np.sign(off[0]) if off[0] else lx, ly), WHITE, ap * 0.7, 2)
                cv.circle((px, py), 5, WHITE, ap)
                px, py = lx, ly
            cv.text(name, px, py - 22, 32, 'sans_b', WHITE, ap, 'm', stroke=2, shadow=0.6, kind='comp')
            cv.text(lab, px, py + 22, 30, 'sans_k', YELLOW, ap, 'm', stroke=2, shadow=0.6, kind='comp')


# ====================================================================== 7 Timeline
class Timeline(Comp):
    """年份时间轴：years=[2006, 2007, ...]，格子从左到右逐格出现（t_in 起）；
    window=(起始下标, 结束下标, 时刻, 颜色)：窗口期逐格涂色；marker 沿轴滑动；deadline=(下标, 时刻, 标签) 红色竖线画在第「下标」格之后（该年结束），红胶囊对准竖线。"""

    def __init__(self, title, years, t_in, window=None, deadline=None, x=960, y=520, cell=(150, 44), gap=8, out=None):
        self.title, self.years, self.t_in, self.window, self.deadline = title, years, t_in, window, deadline
        self.x, self.y, self.cw, self.ch, self.gap, self.out = x, y, cell[0], cell[1], gap, out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.years); tw = n * self.cw + (n - 1) * self.gap; x0 = self.x - tw / 2
        cv.text(self.title, self.x, self.y - 110, 40, 'sans_b', WHITE, a, 'm', shadow=0.5, kind='comp')
        shown = fill(t, self.t_in, 0.33 * n)
        for i, yr in enumerate(self.years):
            ai = a * cl(shown * n - i)
            if ai <= 0.003: continue
            cx = x0 + i * (self.cw + self.gap)
            cv.rect(cx, self.y - self.ch / 2, cx + self.cw, self.y + self.ch / 2, WHITE, ai * 0.6, r=6, stroke=2)
            cv.text(str(yr), cx + self.cw / 2, self.y + self.ch / 2 + 30, 26, 'sans_b', GREY, ai, 'm', kind='comp')
        if self.window:
            i0, i1, tw_, c = self.window
            k = i1 - i0 + 1; p = fill(t, tw_, 0.33 * k)
            for j in range(k):
                q = cl(p * k - j)
                if q <= 0: continue
                cx = x0 + (i0 + j) * (self.cw + self.gap)
                cv.rect(cx + 3, self.y - self.ch / 2 + 3, cx + 3 + (self.cw - 6) * q, self.y + self.ch / 2 - 3, col(c), a, r=5)
            if tw_ is not None and t >= tw_:         # 滑动标记
                pos = x0 + (i0 + p * k) * (self.cw + self.gap) - self.gap / 2
                mx = slide(t, [(tw_, x0 + i0 * (self.cw + self.gap)), (tw_ + 0.33 * k, x0 + (i1 + 1) * (self.cw + self.gap) - self.gap)])
                cv.poly([(mx - 12, self.y - self.ch / 2 - 30), (mx + 12, self.y - self.ch / 2 - 30), (mx, self.y - self.ch / 2 - 10)], YELLOW, a)
        if self.deadline:
            i, td, lab = self.deadline
            ad = a * prog(t, td)
            if ad > 0.003:
                cx = x0 + (i + 1) * (self.cw + self.gap) - self.gap / 2
                cv.rect(cx - 3, self.y - self.ch / 2 - 40, cx + 3, self.y + self.ch / 2 + 10, RED, ad, r=2)
                w = text_width(lab, 'sans_b', 30) + 40
                px = min(max(cx, x0 + w / 2), x0 + n * (self.cw + self.gap) - self.gap - w / 2)   # 胶囊对准红线，不出轴
                cv.rect(px - w / 2, self.y + 96, px + w / 2, self.y + 146, RED, ad * 0.9, r=25)
                cv.text(lab, px, self.y + 121, 30, 'sans_b', WHITE, ad, 'm', kind='comp')


# ====================================================================== 8 SliderGauge
class SliderGauge(Comp):
    """滑杆量表：lo..hi 刻度，value=[(时刻, 值), ...] 当前值滑动（数字滚动），超过红线变红。
    red=(阈值, 标签) 或 (阈值, 标签, 出现时刻)；阈值也可以是关键帧列表 [(时刻, 值), ...]（红线随旁白滑动）。
    marks=[(值, 标签, 时刻)]：在轴上留下灰色小刻记（如上一个年份的位置）。fmt_v：当前值显示格式函数。"""

    def __init__(self, title, lo, hi, value, red=None, x=960, y=540, w=1200, unit='', ticks=5, t_in=None, out=None, dec=0,
                 marks=(), tick_dec=None, caption=None, invert=False, t_val=None, warn=None):
        self.warn = warn               # 不画红线，只在当前值 ≥ warn 时把滑块和填充变红（S01E03 第四版起）
        self.invert, self.t_val = invert, t_val       # t_val：当前值（滑块、填充、数字）在此刻才出现；之前只显示刻度轴          # True：红线以上是好事（如盈亏平衡线），低于红线才变红
        self.title, self.lo, self.hi, self.value, self.red, self.x, self.y, self.w = title, lo, hi, value, red, x, y, w
        self.unit, self.ticks, self.dec, self.marks, self.caption = unit, ticks, dec, list(marks), caption
        self.tick_dec = dec if tick_dec is None else tick_dec
        self.t_in = t_in if t_in is not None else value[0][0]; self.out = out

    def xp(self, v):
        return self.x - self.w / 2 + (v - self.lo) / (self.hi - self.lo) * self.w

    def red_at(self, t):
        r = self.red[0]
        return slide(t, r) if isinstance(r, (list, tuple)) else r

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0, x1, y = self.x - self.w / 2, self.x + self.w / 2, self.y
        cv.text(self.title, self.x, y - 150, 40, 'sans_b', WHITE, a, 'm', shadow=0.5, kind='comp')
        cv.rect(x0, y - 8, x1, y + 8, GREY, a * 0.45, r=8)
        for k in range(self.ticks + 1):
            v = self.lo + (self.hi - self.lo) * k / self.ticks; X = self.xp(v)
            cv.rect(X - 1, y + 14, X + 1, y + 26, GREY, a * 0.8)
            cv.text(fmt_num(v, self.tick_dec), X, y + 50, 24, 'sans_m', GREY, a, 'm', kind='comp')
        v = slide(t, self.value); X = self.xp(v)
        ar = 0.0
        if self.red:
            ar = a * (prog(t, self.red[2]) if len(self.red) > 2 else 1.0)
        rv = self.red_at(t) if self.red else None
        if self.red is None or ar <= 0.5: c = GREEN
        elif self.invert: c = GREEN if v >= rv else RED
        else: c = RED if v >= rv else GREEN
        if self.warn is not None and v >= self.warn: c = RED
        av = a * (prog(t, self.t_val) if self.t_val is not None else 1.0)
        cv.rect(x0, y - 8, X, y + 8, c, av, r=8)
        for mv, lab, tm in self.marks:
            am = a * prog(t, tm)
            if am <= 0.003: continue
            M = self.xp(mv)
            cv.circle((M, y), 9, GREY, am)
            cv.text(lab, M, y - 40, 26, 'sans_b', GREY, am, 'm', shadow=0.5, kind='comp')
        if self.red and ar > 0.003:
            R = self.xp(rv)
            cv.rect(R - 2, y - 46, R + 2, y + 30, RED, ar)
            cv.text(self.red[1], R, y - 72, 28, 'sans_b', RED, ar, 'm', shadow=0.5, kind='comp')
        if av > 0.003:
            cv.circle((X, y), 18, WHITE, av); cv.circle((X, y), 18, c, av, stroke=4)
            d = 0 if abs(v - round(v)) < 0.05 else self.dec           # 停在整数上就不显示“.0”
            cv.text(fmt_num(v, d) + self.unit, X, y + 100, 48, 'sans_k', YELLOW, av, 'm', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, x1, y + 170, 24, 'sans_m', GREY, a, 'r', shadow=0.5, kind='comp')


# ====================================================================== 8b BarChart
class BarChart(Comp):
    """横向条形图：bars=[(标签, 值, 颜色, 时刻, 显示文字或None[, 标签出现时刻])]，条从零点向值的方向逐格填满（填充动效）。
    标签可以先于条出现（旁白先说“2025 年以前”、后说“百分之四十一”）。
    lo..hi 为数轴范围（可含负值，零点画一条竖线）；caption 右下小字（资料来源）。"""

    def __init__(self, title, bars, lo=0, hi=100, x=960, y=520, w=1300, row_h=96, label_w=380, t_in=None, out=None,
                 fmt='{:g}%', caption=None):
        self.title, self.bars, self.lo, self.hi, self.x, self.y, self.w, self.rh, self.lw = title, bars, lo, hi, x, y, w, row_h, label_w
        self.fmt, self.caption = fmt, caption
        self.t_in = t_in if t_in is not None else bars[0][3]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.bars); h = 100 + n * self.rh + (50 if self.caption else 20)
        x0, y0 = self.x - self.w / 2, self.y - h / 2; x1 = x0 + self.w
        cv.shadow(x0, y0, x1, y0 + h, a=0.4 * a); cv.rect(x0, y0, x1, y0 + h, DARK, a * 0.8, r=18)
        cv.text(self.title, x0 + 44, y0 + 52, 36, 'sans_b', YELLOW, a, 'l', kind='comp')
        bx0, bx1 = x0 + self.lw, x1 - 200
        xp = lambda v: bx0 + (v - self.lo) / (self.hi - self.lo) * (bx1 - bx0)
        Z = xp(0 if self.lo <= 0 <= self.hi else self.lo)
        y = y0 + 100 + self.rh / 2
        cv.rect(Z - 1.5, y0 + 92, Z + 1.5, y0 + 100 + n * self.rh, WHITE, a * 0.5)
        for bar in self.bars:
            name, v, c, tb, txt = bar[:5]; tl = bar[5] if len(bar) > 5 else tb
            al = a * prog(t, min(tl, tb))
            if al > 0.003: cv.text(name, x0 + 44, y, 32, 'sans_b', WHITE, al, 'l', kind='comp')
            ab = a * prog(t, tb)
            if ab > 0.003:
                p = fill(t, tb, 0.7); X = Z + (xp(v) - Z) * p
                lo_, hi_ = min(Z, X), max(Z, X)
                cv.rect(lo_, y - self.rh * 0.28, max(hi_, lo_ + 1), y + self.rh * 0.28, col(c), ab * 0.92, r=6)
                s = txt if txt is not None else self.fmt.format(v)
                if v >= 0: cv.text(s, max(Z, X) + 16, y, 38, 'sans_k', col(c), ab, 'l', kind='comp')
                else: cv.text(s, max(Z, X) + 16 if Z == bx1 else Z + 16, y, 38, 'sans_k', col(c), ab, 'l', kind='comp')
            y += self.rh
        if self.caption: cv.text(self.caption, x1 - 44, y0 + h - 30, 22, 'sans_m', GREY, a * 0.9, 'r', kind='comp')


# ====================================================================== 9 CompareTable
class CompareTable(Comp):
    """✓/× 对比表：cols=[列名...]，rows=[(项目, ['✓'|'×'|文字, ...], 时刻)]。
    单元格也可写 (文字, 时刻) 或 (文字, 时刻, 颜色)：该格在旁白说到它时才出现（行名先出现，数字后出现）。"""

    def __init__(self, cols, rows, x=960, y=520, w=1100, row_h=80, t_in=None, out=None, title=None, fs=1.0):
        self.fs = fs                   # 字号倍率（S01E03 第四版起）
        self.cols, self.rows, self.x, self.y, self.w, self.rh, self.title = cols, rows, x, y, w, row_h, title
        self.t_in = t_in if t_in is not None else rows[0][2]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.rows); h = (n + 1) * self.rh + 40
        x0, y0 = self.x - self.w / 2, self.y - h / 2; x1 = x0 + self.w
        cv.shadow(x0, y0, x1, y0 + h, a=0.4 * a); cv.rect(x0, y0, x1, y0 + h, DARK, a * 0.8, r=18)
        lw = self.w * 0.38; cw = (self.w - lw) / len(self.cols)
        if self.title: cv.text(self.title, x0 + 40, y0 + 20 + self.rh / 2, 34 * self.fs, 'sans_b', YELLOW, a, 'l', kind='comp')
        for j, c in enumerate(self.cols):
            cv.text(c, x0 + lw + cw * (j + 0.5), y0 + 20 + self.rh / 2, 34 * self.fs, 'sans_b', YELLOW, a, 'm', kind='comp')
        y = y0 + 20 + self.rh * 1.5
        for name, cells, tr in self.rows:
            ar = a * prog(t, tr)
            if ar > 0.003:
                cv.rect(x0 + 30, y - self.rh / 2, x1 - 30, y - self.rh / 2 + 1.5, GREY, ar * 0.4)
                cv.text(name, x0 + 40, y, 34 * self.fs, 'sans_m', WHITE, ar, 'l', kind='comp')
                for j, c in enumerate(cells):
                    X = x0 + lw + cw * (j + 0.5); ac, cc = ar, None
                    if isinstance(c, tuple):
                        ac = a * prog(t, c[1]); cc = col(c[2]) if len(c) > 2 else None; c = c[0]
                        if ac <= 0.003: continue
                    if c in ('✓', '×'): tri_check(cv, X, y, 34 * self.fs, GREEN if c == '✓' else RED, ac, c)
                    else: cv.text(c, X, y, 34 * self.fs, 'sans_k' if c[:1] in '¥−+≈$' or c[:1].isdigit() else 'sans_b',
                                  cc if cc is not None else (RED if c[:1] == '−' else WHITE), ac, 'm', kind='comp')
            y += self.rh


# ====================================================================== 10 CrossSection
class CrossSection(Comp):
    """剖面 / 流程示意：steps=[(名称, 说明, 时刻)]，横向圆角方块，箭头随下一步弧线生长；caption 默认“示意”。"""

    def __init__(self, steps, x=960, y=520, w=1600, box_h=150, t_in=None, out=None, title=None, caption='示意', hi=None, cut=None, fs=1.0):
        self.fs = fs                   # 字号倍率（S01E03 第四版起）
        self.cut = cut                 # (第几个箭头, 时刻)：箭头上打红叉，表示这一环断了（S01E07 起）
        self.steps, self.x, self.y, self.w, self.bh, self.title, self.caption, self.hi = steps, x, y, w, box_h, title, caption, hi
        self.t_in = t_in if t_in is not None else steps[0][2]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.steps); gap = 80; bw = (self.w - gap * (n - 1)) / n; x0 = self.x - self.w / 2
        if self.title: cv.text(self.title, self.x, self.y - self.bh / 2 - 80, 40, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, x0 + self.w, self.y - self.bh / 2 - 80, 24, 'sans_m', GREY, a, 'r', kind='comp')
        for i, (name, desc, ts) in enumerate(self.steps):
            ai = a * prog(t, ts); bx = x0 + i * (bw + gap)
            if i > 0:
                p = arc(t, ts, 0.45)
                if p > 0:
                    ax0, ax1 = bx - gap + 12, bx - 12
                    xe = ax0 + (ax1 - ax0) * p
                    cv.line((ax0, self.y), (xe, self.y), YELLOW, a, 4)
                    if p > 0.95: cv.poly([(ax1, self.y), (ax1 - 16, self.y - 11), (ax1 - 16, self.y + 11)], YELLOW, a)
                    if self.cut and self.cut[0] == i: tri_check(cv, (ax0 + ax1) / 2, self.y, 62, RED, a * prog(t, self.cut[1]), '×')
            if ai <= 0.003: continue
            c = YELLOW if self.hi == i else CREAM
            cv.rect(bx, self.y - self.bh / 2, bx + bw, self.y + self.bh / 2, c, ai * 0.95, r=16)
            cv.text(name, bx + bw / 2, self.y, 36 * self.fs, 'sans_b', BLACK, ai, 'm', kind='comp')
            if desc: cv.text(desc, bx + bw / 2, self.y + self.bh / 2 + 44 * self.fs, 28 * self.fs, 'sans_m', WHITE, ai, 'm', shadow=0.5, kind='comp')


# ====================================================================== 11 QuoteCard
NO_HEAD = '，。、；：！？）」』”’》〉…—,.;:!?)'      # 不许出现在行首的标点（避头）
NO_TAIL = '（「『“‘《〈('                           # 不许出现在行尾的标点（避尾）


def _wrap_once(words, sep, fname, size, max_w):
    lines, cur = [], ''
    for w in words:
        nxt = (cur + sep + w) if cur else w
        if cur and w in NO_HEAD and not sep: cur = nxt                 # 标点挂在上一行行尾，不另起一行
        elif text_width(nxt, fname, size) > max_w and cur:
            if not sep and len(cur) > 1 and cur[-1] in NO_TAIL: lines.append(cur[:-1]); cur = cur[-1] + w   # 开括号不留在行尾
            else: lines.append(cur); cur = w
        else: cur = nxt
    if cur: lines.append(cur)
    return lines


def wrap(s, fname, size, max_w):
    """按宽度换行（英文按词，中文按字）。中文：标点不出现在行首；多行时把各行宽度拉匀，避免最后一行只剩一两个字。"""
    if '\n' in s: return s.split('\n')                                  # 分镜手动断行时按手动的来
    cjk = any('一' <= ch <= '鿿' for ch in s)
    words = s.split(' ') if ' ' in s and not cjk else list(s)
    sep = ' ' if len(words) > 1 and ' ' in s and not cjk else ''
    lines = _wrap_once(words, sep, fname, size, max_w)
    if cjk and len(lines) > 1:
        n, lo, hi = len(lines), text_width(s, fname, size) / len(lines), max_w
        for _ in range(14):                                             # 二分：行数不变的最小宽度 = 最匀的换行
            mid = (lo + hi) / 2
            if len(_wrap_once(words, sep, fname, size, mid)) <= n: hi = mid
            else: lo = mid
        lines = _wrap_once(words, sep, fname, size, hi)
    return lines


class QuoteCard(Comp):
    """大师原话卡：英文原句 + 中文翻译 + 出处（谁、年份、场合）。没有出处直接报错（不编造引语）。"""

    def __init__(self, en, zh, who, source, t_in, t_zh=None, out=None, x=960, y=500, w=1400):
        assert en and zh and who and source, 'QuoteCard 必须有英文原句、中文翻译、说话人和出处'
        self.en, self.zh, self.who, self.src, self.t_in, self.t_zh, self.out = en, zh, who, source, t_in, t_zh or t_in + 0.6, out
        self.x, self.y, self.w = x, y, w
        self.le = wrap(en, 'corm_i', 46, w - 160); self.lz = wrap(zh, 'serif_b', 42, w - 160)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        h = 100 + len(self.le) * 60 + 30 + len(self.lz) * 62 + 90
        x0, y0 = self.x - self.w / 2, self.y - h / 2; x1 = x0 + self.w
        cv.shadow(x0, y0, x1, y0 + h, a=0.45 * a); cv.rect(x0, y0, x1, y0 + h, DARK, a * 0.85, r=18)
        cv.rect(x0 + 50, y0 + 50, x0 + 56, y0 + h - 50, YELLOW, a, r=3)
        y = y0 + 80
        for ln in self.le:
            cv.text(ln, x0 + 90, y, 46, 'corm_i', WHITE, a, 'l', kind='comp'); y += 60
        y += 30; az = a * prog(t, self.t_zh)
        for ln in self.lz:
            cv.text(ln, x0 + 90, y, 42, 'serif_b', WHITE, az, 'l', kind='comp'); y += 62
        cv.text(f'—— {self.who}，{self.src}', x1 - 60, y0 + h - 50, 28, 'sans_m', GREY, az, 'r', kind='comp')


# ====================================================================== 12 VerdictCard
class VerdictCard(Comp):
    """判据卡：items=[(判据名, 灯色 'green'|'yellow'|'red', 一句理由, 时刻)]，逐项亮灯。默认四项：护城河 / 定价权 / 资本回报 / 现金流。"""

    def __init__(self, items, title='巴芒判据', x=960, y=520, w=1200, row_h=104, t_in=None, out=None, fs=1.0):
        self.fs = fs                   # 字号倍率（S01E03 第四版起）
        self.items, self.title, self.x, self.y, self.w, self.rh = items, title, x, y, w, row_h
        self.t_in = t_in if t_in is not None else items[0][3]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.items); h = 110 + n * self.rh + 30
        x0, y0 = self.x - self.w / 2, self.y - h / 2; x1 = x0 + self.w
        cv.shadow(x0, y0, x1, y0 + h, a=0.45 * a); cv.rect(x0, y0, x1, y0 + h, DARK, a * 0.85, r=18)
        cv.text(self.title, x0 + 50, y0 + 60, 40, 'sans_b', YELLOW, a, 'l', kind='comp')
        y = y0 + 110 + self.rh / 2
        for name, c, why, ti in self.items:
            on = prog(t, ti)
            cv.circle((x0 + 80, y), 24, GREY, a * 0.35)
            if on > 0:
                cv.circle((x0 + 80, y), 36, col(c), a * on * 0.2)
                cv.circle((x0 + 80, y), 24, col(c), a * on)
            cv.text(name, x0 + 130, y, 38 * self.fs, 'sans_b', WHITE, a, 'l', kind='comp')
            if why: cv.text(why, x0 + 130 + 210 * self.fs, y, 32 * self.fs, 'sans_m', WHITE, a * on, 'l', kind='comp')
            y += self.rh


# ====================================================================== 13 TitleCard / Headline / CarryTag
class TitleCard(Comp):
    """大字标题卡（命名 / 转折幕）：text 主标题（「」内的字标黄），sub 副标题。"""

    def __init__(self, text, t_in, sub=None, t_sub=None, out=None, x=960, y=500, size=120, sub_color='grey'):
        self.text, self.sub, self.t_in, self.t_sub, self.out, self.x, self.y, self.size = text, sub, t_in, t_sub or t_in + 0.5, out, x, y, size
        self.sub_c = WHITE if sub_color == 'white' else GREY      # 副标题要读的内容（不只是注释）时用白字

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        parts, buf, hl = [], '', False
        for ch in self.text:
            if ch in '「」':
                if buf: parts.append((buf, hl))
                buf = ''; hl = ch == '「'; continue
            buf += ch
        if buf: parts.append((buf, hl))
        tw = sum(text_width(s, 'sans_k', self.size) for s, _ in parts); x = self.x - tw / 2
        for s, h_ in parts:
            cv.text(s, x, self.y, self.size, 'sans_k', YELLOW if h_ else WHITE, a, 'l', shadow=0.6, kind='comp')
            x += text_width(s, 'sans_k', self.size)
        if self.sub:
            cv.text(self.sub, self.x, self.y + self.size * 0.95, 40, 'sans_b', self.sub_c, a * prog(t, self.t_sub), 'm', shadow=0.5, kind='comp')


class Headline(Comp):
    """黄色结论大字（说到结论数字那一刻出现）"""

    def __init__(self, text, t_in, x=960, y=260, size=72, out=None, color='yellow'):
        self.s, self.t_in, self.x, self.y, self.size, self.out, self.c = text, t_in, x, y, size, out, color

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        w = text_width(self.s, 'sans_k', self.size) / 2; h = self.size * 0.62                  # 底下亮或花的时候垫一层柔和暗影，越亮越深（S01E03 第四版起）
        box = cv.f[int(max(self.y - h, 0)):int(min(self.y + h, H)):6, int(max(self.x - w, 0)):int(min(self.x + w, W)):8]
        if self.size >= 40 and box.size:
            k = float(np.clip((box.mean() + 0.6 * box.std() - 0.20) / 0.40, 0, 1))
            if k > 0.02: cv.shadow(self.x - w - 8, self.y - h * 0.7, self.x + w + 8, self.y + h * 0.7, a=0.62 * k * a, sigma=34, dy=0)
        cv.text(self.s, self.x, self.y, self.size, 'sans_k', col(self.c), a, 'm', shadow=0.6, kind='comp')


class CarryTag(Comp):
    """结论小牌：切回素材后，上一幕的结论缩成小牌留在画面右上（角标下方）"""

    def __init__(self, text, t_in, out=None, x=1860, y=178):
        self.s, self.t_in, self.out, self.x, self.y = text, t_in, out, x, y

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        w = text_width(self.s, 'sans_b', 30) + 36
        cv.rect(self.x - w, self.y - 26, self.x, self.y + 26, DARK, a * 0.85, r=8)
        cv.rect(self.x - w, self.y - 26, self.x, self.y + 26, YELLOW, a, r=8, stroke=2)
        cv.text(self.s, self.x - w / 2, self.y, 30, 'sans_b', YELLOW, a, 'm', kind='comp')


REGISTRY = dict(StackBar=StackBar, BarChart=BarChart, PriceTag=PriceTag, LedgerTable=LedgerTable, ProfitPool=ProfitPool, DotMatrix=DotMatrix, MapArc=MapArc,
                Timeline=Timeline, SliderGauge=SliderGauge, CompareTable=CompareTable, CrossSection=CrossSection,
                QuoteCard=QuoteCard, VerdictCard=VerdictCard, TitleCard=TitleCard, Headline=Headline, CarryTag=CarryTag)

# ====================================================================== 15 小图形（S01E06 起）：衣服、包裹、信号路径、词牌
_GARM = {   # 归一化轮廓（中心 0,0，高约 2）；领口、下摆都用直线，扁平剪影
    'tee': [(-.30, -.92), (-.12, -.80), (.12, -.80), (.30, -.92), (.98, -.52), (.72, -.02), (.50, -.16), (.50, .95), (-.50, .95), (-.50, -.16),
            (-.72, -.02), (-.98, -.52)],
    'dress': [(-.34, -1.0), (-.20, -1.0), (-.12, -.72), (.12, -.72), (.20, -1.0), (.34, -1.0), (.40, -.50), (.27, -.12), (.80, 1.0), (-.80, 1.0),
              (-.27, -.12), (-.40, -.50)],
}


def garment(cv, kind, x, y, s, c, a=1.0, frac=0.0, c2=None):
    """画一件衣服剪影：s = 半高（像素），c 底色；frac>0 时从下摆往上按高度填成 c2（用来表示“多少比例”）"""
    P = [(x + px * s, y + py * s) for px, py in _GARM[kind]]
    cv.poly(P, c, a)
    if frac > 0.002 and c2 is not None:
        ys = [p[1] for p in P]; cut = max(ys) - (max(ys) - min(ys)) * min(frac, 1.0)
        q = []                                                # 半平面裁剪：只留 y >= cut 的部分
        for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]):
            if ya >= cut: q.append((xa, ya))
            if (ya - cut) * (yb - cut) < 0:
                u = (cut - ya) / (yb - ya); q.append((xa + (xb - xa) * u, cut))
        if len(q) > 2: cv.poly(q, c2, a)
    cv.line((x, y + _GARM[kind][1][1] * s - s * .02), (x, y - s * 1.14), GREY, a * 0.9, 3)       # 衣架钩
    cv.circle((x, y - s * 1.20), s * 0.07, GREY, a * 0.9, stroke=3)


class GarmentRow(Comp):
    """一排衣服剪影：items=[(下方名称, 上方文字, 颜色, 填充比例 0..1, 填充色, 时刻[, 上方文字时刻])]。
    颜色可写 ('cream', 0.5) 表示变暗；填充从下摆往上涨，表示“这一季有多少比例要折价处理”。"""

    def __init__(self, items, kind='tee', x=960, y=520, s=92, gap=290, t_in=None, out=None, title=None, val_size=46, name_size=32, caption=None,
                 title_dy=90, name_c='white'):
        self.items, self.kind, self.x, self.y, self.s, self.gap, self.title = items, kind, x, y, s, gap, title
        self.vs, self.ns, self.caption, self.tdy, self.nc = val_size, name_size, caption, title_dy, name_c
        self.t_in = t_in if t_in is not None else items[0][5]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.items); x0 = self.x - (n - 1) * self.gap / 2; s = self.s
        if self.title: cv.text(self.title, self.x, self.y - s * 1.3 - self.vs - self.tdy, 40, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        for i, it in enumerate(self.items):
            name, val, c, fr, c2, ts = it[:6]; tv = it[6] if len(it) > 6 else ts
            ai = a * prog(t, ts)
            if ai <= 0.003: continue
            c, k = c if isinstance(c, tuple) else (c, 1.0)
            X = x0 + i * self.gap
            garment(cv, self.kind, X, self.y, s, col(c), ai * k, fr * prog(t, tv, 0.8), col(c2) if c2 else None)
            if val: cv.text(val, X, self.y - s * 1.3 - self.vs * 0.75, self.vs, 'sans_k', col(c2) if c2 else YELLOW, a * prog(t, tv), 'm', shadow=0.5, kind='comp')
            if name: cv.text(name, X, self.y + s + 44, self.ns, 'sans_b', col(self.nc), ai, 'm', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, self.x, self.y + s + 110, 26, 'sans_m', GREY, a, 'm', kind='comp')


class ParcelGrid(Comp):
    """一百个包裹：rows×cols 个小纸箱（扁平：箱体 + 一道胶带）。
    fills=[(起, 止, 时刻, 颜色[, 用时])]：第 起..止 个在“用时”秒内逐个变成该颜色（后写的盖住先写的）；颜色写 'off' 表示退回（压成暗灰）。
    label=[(文字, 时刻, 颜色)]：下方文字，后一条顶掉前一条。"""

    def __init__(self, fills, rows=10, cols=10, x=960, y=500, box=(40, 32), gap=(12, 12), t_in=None, out=None, label=(), label_size=36):
        self.fills, self.rows, self.cols, self.x, self.y, self.box, self.gap = fills, rows, cols, x, y, box, gap
        self.t_in = t_in if t_in is not None else fills[0][2]; self.out, self.label, self.ls = out, list(label), label_size

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        bw, bh = self.box; gx, gy = self.gap
        W_, H_ = self.cols * (bw + gx) - gx, self.rows * (bh + gy) - gy
        x0, y0 = self.x - W_ / 2, self.y - H_ / 2; n = self.rows * self.cols
        st = [None] * n
        for f in self.fills:
            i0, i1, ts, c = f[:4]; d = f[4] if len(f) > 4 else 0.9
            if t < ts: continue
            for i in range(i0, i0 + int(round((i1 - i0) * fill(t, ts, d)))): st[i] = c
        for i in range(n):
            r_, c_ = divmod(i, self.cols); X, Y = x0 + c_ * (bw + gx), y0 + r_ * (bh + gy); c = st[i]
            if c is None: cv.rect(X, Y, X + bw, Y + bh, GREY, a * 0.35, r=4, stroke=2); continue
            k = 0.30 if c == 'off' else 1.0
            cc = GREY if c == 'off' else col(c)
            cv.rect(X, Y, X + bw, Y + bh, cc, a * k, r=4)
            cv.rect(X + bw * 0.42, Y, X + bw * 0.58, Y + bh, BLACK, a * 0.22)
        for j, (s, ts, c) in enumerate(self.label):
            nx = self.label[j + 1][1] if j + 1 < len(self.label) else None
            ai = a * life(t, ts, nx - XFADE if nx else None)
            if ai > 0.003: cv.text(s, self.x, y0 + H_ + 48, self.ls, 'sans_b', col(c), ai, 'm', shadow=0.5, kind='comp')


class SignalPath(Comp):
    """定位信号示意：左端点 → 弧线生长 → 右端点；弧线头部是一枚闪动的信号点；中间是滚动的距离。"""

    def __init__(self, a_name, b_name, t0, t1, dist, unit='公里', t_b=None, x=960, y=560, w=1100, out=None, title=None, suffix='多', prefix=''):
        self.an, self.bn, self.t_in, self.t1, self.dist, self.unit, self.tb = a_name, b_name, t0, t1, dist, unit, t_b or t1
        self.x, self.y, self.w, self.out, self.title, self.suf, self.pre = x, y, w, out, title, suffix, prefix

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        xa, xb = self.x - self.w / 2, self.x + self.w / 2; h = 210
        if self.title: cv.text(self.title, self.x, self.y - h - 90, 40, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        cv.text('示意', xb + 60, self.y - h - 90, 24, 'sans_m', GREY, a, 'r', kind='comp')
        pt = lambda u: (xa + (xb - xa) * u, self.y - 4 * h * u * (1 - u))
        for k in range(0, 40, 2):                                                       # 暗虚线：全程
            cv.line(pt(k / 40), pt((k + 1) / 40), GREY, a * 0.35, 3)
        p = arc(t, self.t1, 2.0)
        if p > 0.01:
            m = max(2, int(60 * p)); cv.poly([pt(p * i / m) for i in range(m + 1)], YELLOW, a, stroke=5, closed=False)
        hx, hy = pt(p); pulse = (t * 1.2) % 1.0
        cv.circle((hx, hy), 14 + 26 * pulse, RED, a * 0.55 * (1 - pulse), stroke=4); cv.circle((hx, hy), 13, RED, a)
        for X, s, ts in ((xa, self.an, self.t_in), (xb, self.bn, self.tb)):
            ai = a * prog(t, ts); w = text_width(s, 'sans_b', 36) + 56
            cv.rect(X - w / 2, self.y + 40, X + w / 2, self.y + 112, CREAM, ai * 0.95, r=14); cv.text(s, X, self.y + 76, 36, 'sans_b', BLACK, ai, 'm', kind='comp')
        if p > 0.01:
            v = int(round(self.dist * p)); done = p > 0.985
            cv.text(f'{self.pre}{v}{" " + self.suf if done and self.suf else ""} {self.unit}'.replace('  ', ' '), self.x, self.y - h + 80, 84, 'sans_k', YELLOW, a * prog(t, self.t1), 'm', shadow=0.6,
                    kind='comp')


class Chips(Comp):
    """一排词牌：items=[(文字, 时刻[, 颜色])]，说到哪个词哪枚亮出来；arrows=True 时中间画箭头（流程），plus=True 时画“+”。"""

    def __init__(self, items, x=960, y=700, size=44, gap=36, t_in=None, out=None, arrows=False, plus=False):
        self.items, self.x, self.y, self.size, self.gap = items, x, y, size, gap + (46 if arrows or plus else 0)
        self.arrows, self.plus = arrows, plus
        self.t_in = t_in if t_in is not None else min(i[1] for i in items); self.out = out
        self.ws = [text_width(i[0], 'sans_b', size) + size * 1.2 for i in items]

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x = self.x - (sum(self.ws) + self.gap * (len(self.ws) - 1)) / 2; h = self.size * 0.86
        for i, (it, w) in enumerate(zip(self.items, self.ws)):
            c = it[2] if len(it) > 2 else 'cream'; ai = a * prog(t, it[1])
            if i and (self.arrows or self.plus) and ai > 0.003:
                cx = x - self.gap / 2
                if self.plus:
                    cv.line((cx - 13, self.y), (cx + 13, self.y), YELLOW, ai, 6); cv.line((cx, self.y - 13), (cx, self.y + 13), YELLOW, ai, 6)
                else:
                    cv.line((cx - 26, self.y), (cx + 12, self.y), YELLOW, ai, 5); cv.poly([(cx + 28, self.y), (cx + 10, self.y - 12), (cx + 10, self.y + 12)], YELLOW, ai)
            if ai > 0.003:
                cv.shadow(x, self.y - h, x + w, self.y + h, a=0.3 * ai)
                cv.rect(x, self.y - h, x + w, self.y + h, col(c), ai * 0.96, r=h * 0.45)
                cv.text(it[0], x + w / 2, self.y, self.size, 'sans_b', WHITE if c == 'red' else BLACK, ai, 'm', kind='comp')
            x += w + self.gap


# ====================================================================== 16 奶茶店组件（S01E07 起）：分层杯、盈亏平衡图、小杯阵、回本进度格
def kv(v, t):
    """数值或关键帧 [(时刻, 值), ...]（相邻关键帧在后一个时刻之后 0.9 秒内滑到位）"""
    if not isinstance(v, (list, tuple)): return v
    r = v[0][1]
    for t0, x in v[1:]: r = r + (x - r) * prog(t, t0, 0.9)
    return r


class CupStack(Comp):
    """分层杯：一只外带杯代表一杯的钱，从下往上叠层，层高按金额比例。
    layers=[dict(name, v, c, t, [empty=时刻], [val=显示文字])]，从下往上；v 可写关键帧（层高、金额一起滑动）。
    t 之前这一层是“还没拆开”的奶茶色；empty：到这个时刻这一层变成空的（虚线框，表示没收到的钱）。
    标签在杯子右侧，spans=[(下层下标, 上层下标, 文字或关键帧函数, 时刻)] 在左侧用括号标出（如“实收 ¥15”）。"""

    def __init__(self, layers, x=760, y=560, h=620, total=20, title=None, spans=(), t_in=None, out=None, w=(300, 420), size=46, label_dx=70, note=None, foot=None):
        self.L, self.x, self.y, self.h, self.total, self.title, self.spans = layers, x, y, h, total, title, list(spans)
        self.w, self.size, self.dx, self.note, self.foot = w, size, label_dx, note, foot
        self.t_in = t_in if t_in is not None else min(l['t'] for l in layers); self.out = out

    def half(self, f):                                          # f：离杯底的高度比例 0..1 → 半宽
        return (self.w[0] + (self.w[1] - self.w[0]) * f) / 2

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        yb = self.y + self.h / 2; Y = lambda f: yb - self.h * f; X = self.x; w1 = self.w[1] / 2
        quad = lambda f0, f1, s=0: [(X - self.half(f0) + s, Y(f0) - 0), (X - self.half(f1) + s, Y(f1)), (X + self.half(f1) - s, Y(f1)), (X + self.half(f0) - s, Y(f0))]
        if self.title: cv.text(self.title, X, self.y - self.h / 2 - 122, 40, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        cv.poly([(X + 36, Y(1) - 78), (X + 68, Y(1) - 78), (X + 52, Y(1) - 20), (X + 20, Y(1) - 20)], CREAM, a * 0.9)   # 吸管
        cv.poly(quad(0, 1), DARK, a * 0.55)
        edges = [0.0]
        for l in self.L: edges.append(edges[-1] + kv(l['v'], t) / self.total)
        vals = [kv(l['v'], t) for l in self.L]
        ps = [prog(t, l['t'], 0.5) for l in self.L]; i = 0
        while i < len(self.L):                                      # 还没拆开的相邻几层画成一整块，不露出层与层的接缝
            j = i
            while ps[i] <= 0 and j + 1 < len(self.L) and ps[j + 1] <= 0: j += 1
            if edges[j + 1] - edges[i] > 0.002: cv.poly(quad(edges[i], edges[j + 1]), CREAM, a * 0.42 * (1 - ps[i]))
            i = j + 1
        for l, f0, f1, v in zip(self.L, edges, edges[1:], vals):
            if f1 - f0 < 0.002: continue
            p = prog(t, l['t'], 0.5); em = prog(t, l['empty'], 0.6) if l.get('empty') is not None else 0.0
            cc, ca = StackBar._col(l['c'])
            if p > 0: cv.poly(quad(f0 + 0.003, f1 - 0.003, 3), cc, a * ca * p * (1 - 0.90 * em))
            if em > 0.02:                                                                                                # 空层：斜虚线
                for k in range(0, 24, 2):
                    u0, u1 = k / 24, (k + 1) / 24; hw = self.half(f0)
                    cv.line((X - hw + 2 * hw * u0, Y(f0)), (X - hw + 2 * hw * u1, Y(f0)), cc, a * em, 3)
        cv.poly(quad(0, 1), WHITE, a * 0.85, stroke=5)
        cv.rect(X - w1 - 16, Y(1) - 22, X + w1 + 16, Y(1) + 2, WHITE, a * 0.95, r=8)                                    # 杯盖
        ly = []                                                                                                          # 标签：太挤就上下错开
        for l, f0, f1 in zip(self.L, edges, edges[1:]): ly.append(Y((f0 + f1) / 2))
        gap = self.size * 1.32
        vis = [i for i, l in enumerate(self.L) if l.get('name') and vals[i] > 0.05]
        for a_, b_ in zip(vis, vis[1:]): ly[b_] = min(ly[b_], ly[a_] - gap)
        for i in vis:
            l = self.L[i]; ap = a * prog(t, l['t'])
            if l.get('gone') is not None: ap *= fade_out(t, l['gone'])
            if ap <= 0.003: continue
            f = (edges[i] + edges[i + 1]) / 2; x0 = X + self.half(f) + 8; x1 = X + w1 + self.dx
            cc, _ = StackBar._col(l['c']); cc = l_c = WHITE if cc is GREY else cc
            cv.line((x0, Y(f)), (x1 - 34, ly[i]), WHITE, ap * 0.6, 2); cv.line((x1 - 34, ly[i]), (x1 - 12, ly[i]), WHITE, ap * 0.6, 2)
            sv = l['val'] if l.get('val') is not None else f'¥{vals[i]:.0f}'
            r = cv.text(sv, x1, ly[i], self.size, 'sans_k', l_c, ap, 'l', shadow=0.6, kind='comp')
            cv.text(l['name'], x1 + max(text_width(sv, 'sans_k', self.size), self.size * 1.25) + 18, ly[i], int(self.size * 0.78), 'sans_b', WHITE, ap, 'l', shadow=0.6, kind='comp')
        for i0, i1, lab, ts in self.spans:
            ap = a * prog(t, ts)
            if ap <= 0.003: continue
            s = lab(sum(vals[i0:i1 + 1])) if callable(lab) else lab
            y0, y1 = Y(edges[i0]) - 3, Y(edges[i1 + 1]) + 3; bx = X - w1 - 44
            cv.line((bx, y0), (bx, y1), YELLOW, ap, 4); cv.line((bx, y0), (bx + 16, y0), YELLOW, ap, 4); cv.line((bx, y1), (bx + 16, y1), YELLOW, ap, 4)
            cv.text(s, bx - 24, (y0 + y1) / 2, 52, 'sans_k', YELLOW, ap, 'r', shadow=0.6, kind='comp')
        if self.note: cv.text(self.note, X, yb + 44, 28, 'sans_m', GREY, a, 'm', shadow=0.5, kind='comp')


class BreakEven(Comp):
    """盈亏平衡图：横轴 = 每天卖多少杯，纵轴 = 每月多少钱；横线是固定成本，斜线是“每杯剩下的钱 × 杯数”，交点就是平衡线。
    fixed / margin / cups 都可写关键帧（线和点一起滑动）；cups 是当前销量，在两条线之间画出赚 / 亏的高度，并滚动显示每月盈亏。
    ghost=[(杯数, 文字, 时刻)]：原来的平衡点留一枚灰色刻记。be_text(x)：平衡点下方文字，None 表示先不说出数字。"""

    def __init__(self, t_axis, t_fixed, t_line, t_be, fixed=72000, margin=8, cups=None, t_cups=None, x=960, y=480, w=1180, h=560, xmax=500, ymax=120000,
                 be_text=None, t_num=None, ghost=(), out=None, fixed_label='固定成本', line_label='每杯剩下的钱 × 杯数', days=30, show_be=True, caption=None, t_in=None):
        self.ta, self.tf, self.tl, self.tb, self.fx, self.mg, self.cp, self.tc = t_axis, t_fixed, t_line, t_be, fixed, margin, cups, t_cups
        self.x0, self.x1, self.y0, self.y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
        self.xmax, self.ymax, self.bt, self.tn, self.ghost, self.out = xmax, ymax, be_text, t_num, list(ghost), out
        self.fl, self.ll, self.days, self.caption = fixed_label, line_label, days, caption
        self.t_in = t_axis if t_in is None else t_in

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        X = lambda c: self.x0 + (self.x1 - self.x0) * c / self.xmax; Y = lambda v: self.y1 - (self.y1 - self.y0) * v / self.ymax
        fx, mg = kv(self.fx, t), kv(self.mg, t) * self.days; be = fx / mg
        cv.shadow(self.x0 - 60, self.y0 - 40, self.x1 + 60, self.y1 + 100, a=0.35 * a)
        cv.rect(self.x0 - 110, self.y0 - 56, self.x1 + 110, self.y1 + 104, DARK, a * 0.80, r=18)
        cv.line((self.x0, self.y1), (self.x1 + 30, self.y1), WHITE, a * 0.9, 3); cv.line((self.x0, self.y1), (self.x0, self.y0 - 16), WHITE, a * 0.9, 3)
        cv.text('每天卖多少杯', self.x1 + 80, self.y1 + 78, 26, 'sans_m', GREY, a, 'r', kind='comp'); cv.text('每月多少钱', self.x0 - 90, self.y0 - 28, 26, 'sans_m', GREY, a, 'l', kind='comp')
        for c in range(100, self.xmax + 1, 100):
            cv.line((X(c), self.y1), (X(c), self.y1 + 8), WHITE, a * 0.7, 2)
            hide = self.tb is not None and t > self.tb and abs(c - be) < 42 or any(abs(c - g[0]) < 42 and t > g[2] for g in self.ghost) or (self.cp is not None and self.tc is not None and t > self.tc and abs(c - kv(self.cp, t)) < 52)
            if not hide: cv.text(str(c), X(c), self.y1 + 34, 26, 'sans_m', GREY, a, 'm', kind='comp')
        xe = min(self.xmax, self.ymax / mg); p = arc(t, self.tl, 1.0) if self.tl is not None else 0.0; cx = xe * p
        if p > 0 and self.tb is not None:                                                           # 红 / 绿区：平衡点说出来之后才上色
            q = a * prog(t, self.tb)
            cv.poly([(X(0), Y(0)), (X(0), Y(fx)), (X(be), Y(fx))], RED, q * 0.26)
            if cx > be: cv.poly([(X(be), Y(fx)), (X(cx), Y(cx * mg)), (X(cx), Y(fx))], GREEN, q * 0.26)
            hl, hr = Y(18 * mg) - Y(fx), Y(fx) - Y((self.xmax - 26) * mg)                          # 两块区域里各写一个字：线下面是亏，线上面是赚
            cv.text('亏', X(18) + 14, Y(fx) + hl * 0.42, 54, 'sans_k', RED, q * 0.95 * cl((hl - 110) / 30), 'm', shadow=0.4, kind='comp')
            if cx >= self.xmax - 1: cv.text('赚', X(self.xmax - 26), Y(fx) - hr * 0.42, 54, 'sans_k', GREEN, q * 0.95 * cl((hr - 76) / 20), 'm', shadow=0.4, kind='comp')
        pf = arc(t, self.tf, 0.8) if self.tf is not None else 0.0
        if pf > 0:
            cv.line((X(0), Y(fx)), (X(self.xmax * pf), Y(fx)), WHITE, a, 5)
            cv.text(f'{self.fl} ¥{int(round(fx / 100.0)) * 100:,}', X(0) + 18, Y(fx) - 30, 32, 'sans_b', WHITE, a * prog(t, self.tf), 'l', shadow=0.5, kind='comp')
        if p > 0:
            cv.line((X(0), Y(0)), (X(cx), Y(cx * mg)), YELLOW, a, 6)
            al = a * prog(t, self.tl + 0.5)
            cv.text(self.ll.replace('钱', f' ¥{kv(self.mg, t):.0f}') if t >= self.tl else self.ll, X(0) + 18, self.y0 + 26, 32, 'sans_b', YELLOW, al, 'l', shadow=0.5, kind='comp')
        for g, lab, tg in self.ghost:
            ag = a * prog(t, tg)
            if ag <= 0.003: continue
            cv.line((X(g), self.y1), (X(g), Y(fx)), GREY, ag * 0.8, 3); hw = text_width(self.bt(be) if self.bt else '平衡线', 'sans_k', 40) / 2; near = X(be) - X(g) < hw + 40      # 离新平衡点太近：字挪到左边
            cv.text(lab, min(X(g), X(be) - hw - 18) if near else X(g), self.y1 + 36, 30, 'sans_b', GREY, ag, 'r' if near else 'm', kind='comp')
        if self.tb is not None:
            q = a * prog(t, self.tb)
            if q > 0.003:
                n = 14; ya, yb_ = Y(fx), self.y1
                for k in range(0, n, 2): cv.line((X(be), ya + (yb_ - ya) * k / n), (X(be), ya + (yb_ - ya) * (k + 1) / n), YELLOW, q, 4)
                cv.circle((X(be), Y(fx)), 24, YELLOW, q * 0.25); cv.circle((X(be), Y(fx)), 13, YELLOW, q)
                num = self.tn is None or t >= self.tn
                s = self.bt(be) if (self.bt and num) else '平衡线'
                cv.text(s, X(be), self.y1 + 38, 40, 'sans_k', YELLOW, q * (prog(t, self.tn) if (self.bt and self.tn is not None and num) else 1), 'm', shadow=0.5, kind='comp')
        if self.cp is not None and self.tc is not None:
            q = a * prog(t, self.tc)
            if q > 0.003:
                c = kv(self.cp, t); prof = c * mg - fx; cc = GREEN if prof >= -1 else RED; ya, yb_ = Y(c * mg), Y(fx)
                cv.line((X(c), self.y1), (X(c), min(ya, yb_)), cc, q * 0.5, 3)
                if abs(ya - yb_) > 3: cv.line((X(c), ya), (X(c), yb_), cc, q, 14)
                cv.circle((X(c), ya), 12, cc, q)
                r = int(round(prof / 100.0)) * 100
                s = f'{"+" if r > 0 else "−" if r < 0 else ""}¥{abs(r):,}/月'; w = text_width(s, 'sans_k', 46)
                cv.text(s, X(c) - w / 2 - (14 if prof >= 0 else 34), ya - 36 if prof >= 0 else yb_ + 40, 46, 'sans_k', cc, q, 'm', shadow=0.6, kind='comp')
                left = be - 90 < c < be; lab = f'{c:.0f} 杯'; wl = text_width(lab, 'sans_k', 40); wb = text_width(self.bt(be) if self.bt else '平衡线', 'sans_k', 40) / 2
                lx0 = X(c) + 4 - wl if left else X(c) - wl / 2; gap = max(X(be) - wb - lx0 - wl, lx0 - X(be) - wb)          # 滑过平衡点时两个数会叠在一起：靠近就淡掉
                cv.text(lab, lx0, self.y1 + 38, 40, 'sans_k', cc, q * cl(gap / 14.0), 'l', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, self.x1 + 80, self.y0 - 28, 24, 'sans_m', GREY, a, 'r', kind='comp')


def _cup_icon(h):
    """小杯子图标蒙版（杯身梯形 + 盖 + 吸管），高 h 像素"""
    from canvas import SS
    import cv2
    k = 8; H_ = int(h * k); W_ = int(h * 0.78 * k); m = np.zeros((H_, W_), np.uint8); f = lambda P: np.array([[int(x * W_), int(y * H_)] for x, y in P], np.int32)
    cv2.fillPoly(m, [f([(.12, .30), (.88, .30), (.74, .99), (.26, .99)])], 255); cv2.fillPoly(m, [f([(.04, .20), (.96, .20), (.96, .28), (.04, .28)])], 255)
    cv2.fillPoly(m, [f([(.54, .0), (.66, .0), (.58, .20), (.46, .20)])], 255)
    return cv2.resize(m, (int(h * 0.78), int(h)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


class CupGrid(Comp):
    """小杯阵：n 个小杯子，每行 cols 个。fills=[(起, 止, 时刻, 颜色, 用时)] 逐个变色；没轮到的只有很淡的灰影。
    extra=(时刻, 颜色, 文字)：第 n+1 杯单独站在下一行，旁边写字（如“第 301 杯 +¥8”）。"""

    def __init__(self, n, fills, cols=30, x=960, y=470, h=36, gap=(40, 44), t_in=None, out=None, title=None, label=(), extra=None, label_size=44):
        self.n, self.fills, self.cols, self.x, self.y, self.g, self.title, self.label, self.extra, self.ls = n, fills, cols, x, y, gap, title, list(label), extra, label_size
        self.m = _cup_icon(h); self.big = _cup_icon(h * 2.1); self.t_in = t_in if t_in is not None else fills[0][2]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        rows = -(-self.n // self.cols); gx, gy = self.g; mh, mw = self.m.shape
        x0 = self.x - (self.cols - 1) * gx / 2 - mw / 2; y0 = self.y - (rows - 1) * gy / 2 - mh / 2
        st = [None] * self.n; cnt = 0
        for i0, i1, ts, c, d in self.fills:
            if t < ts: continue
            k = i0 + int(round((i1 - i0) * cl((t - ts) / d))); cnt = max(cnt, k)                 # 匀速，一杯接一杯
            for i in range(i0, k): st[i] = c
        layer = {}
        for i, c in enumerate(st):
            r_, c_ = divmod(i, self.cols); X, Y = int(x0 + c_ * gx), int(y0 + r_ * gy)
            if c not in layer: layer[c] = np.zeros((int(rows * gy + mh), int(self.cols * gx + mw)), np.float32)
            yy, xx = Y - int(y0), X - int(x0); layer[c][yy:yy + mh, xx:xx + mw] = self.m
        for c, m in layer.items(): cv.over(m, GREY if c is None else col(c), a * (0.28 if c is None else 1.0), int(x0), int(y0))
        if self.title: cv.text(self.title.replace('{n}', f'{cnt}'), self.x, y0 - 62, 48, 'sans_k', YELLOW, a, 'm', shadow=0.6, kind='comp')
        by = y0 + rows * gy + 50
        for j, (s, ts, c) in enumerate(self.label):
            nx = self.label[j + 1][1] if j + 1 < len(self.label) else None
            ai = a * life(t, ts, nx - XFADE if nx else None)
            if ai > 0.003: cv.text(s, self.x, by, self.ls, 'sans_b', col(c), ai, 'm', shadow=0.6, kind='comp')
        if self.extra:
            ts, c, s = self.extra; ai = a * prog(t, ts)
            if ai > 0.003:
                bh, bw = self.big.shape; w = bw + 24 + text_width(s, 'sans_k', 64); xx = self.x - w / 2
                cv.over(self.big, col(c), ai, xx, by - bh / 2 + 4); cv.text(s, xx + bw + 24, by + 8, 64, 'sans_k', col(c), ai, 'l', shadow=0.6, kind='comp')


class Payback(Comp):
    """回本进度格：每行 n 格 = n 个月，黄格 = 还在回本，绿框 = 回本以后；rows=[(行名, 副标题, 月数, 时刻, 右侧文字)]。
    limit=(月数, 文字, 时刻)：红色竖线（如“首个合同期 3 年”）。"""

    def __init__(self, rows, n=36, x=960, y=470, cell=(25, 58), gap=4, row_h=150, title=None, t_in=None, out=None, limit=None, caption=None, dur=1.4):
        self.rows, self.n, self.x, self.y, self.c, self.gap, self.rh, self.title, self.limit, self.caption, self.dur = rows, n, x, y, cell, gap, row_h, title, limit, caption, dur
        self.t_in = t_in if t_in is not None else rows[0][3]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        cw, ch = self.c; gw = self.n * (cw + self.gap) - self.gap; LW, RW = 330, 250; tw = LW + gw + RW; h = 120 + len(self.rows) * self.rh + 40
        x0 = self.x - tw / 2; y0 = self.y - h / 2; gx = x0 + LW
        cv.shadow(x0 - 30, y0, x0 + tw + 10, y0 + h, a=0.4 * a); cv.rect(x0 - 30, y0, x0 + tw + 10, y0 + h, DARK, a * 0.82, r=18)
        if self.title: cv.text(self.title, x0 + 14, y0 + 54, 38, 'sans_b', YELLOW, a, 'l', kind='comp')
        for yy in range(12, self.n, 12):
            X = gx + yy * (cw + self.gap) - self.gap / 2; cv.line((X, y0 + 108), (X, y0 + h - 34), WHITE, a * 0.35, 2)
        for k in range(self.n // 12): cv.text(f'第 {"一二三四五"[k]} 年', gx + (k * 12 + 6) * (cw + self.gap), y0 + 110, 24, 'sans_m', GREY, a, 'm', kind='comp')
        y = y0 + 130 + self.rh / 2
        for name, sub, m, tr, txt in self.rows:
            ar = a * prog(t, tr)
            for i in range(self.n):
                X = gx + i * (cw + self.gap); cv.rect(X, y - ch / 2, X + cw, y + ch / 2, GREY, a * 0.16, r=4)
            if ar > 0.003:
                cv.text(name, x0 + 14, y - 20, 38, 'sans_k', WHITE, ar, 'l', kind='comp'); cv.text(sub, x0 + 14, y + 26, 27, 'sans_m', GREY, ar, 'l', kind='comp')
                d = self.dur * m / self.n + 0.4; k = m * cl((t - tr) / d)
                for i in range(int(math.ceil(k - 1e-6))):
                    X = gx + i * (cw + self.gap); cv.rect(X, y - ch / 2, X + cw * min(1.0, k - i), y + ch / 2, YELLOW, a * 0.95, r=4)
                pg = prog(t, tr + d, 0.6)
                if pg > 0:
                    for i in range(int(math.ceil(m - 1e-6)), self.n):
                        X = gx + i * (cw + self.gap); cv.rect(X, y - ch / 2, X + cw, y + ch / 2, GREEN, a * pg * 0.85, r=4)
                    cv.text(txt, gx + gw + 24, y, 40, 'sans_k', YELLOW, a * pg, 'l', kind='comp')
            y += self.rh
        if self.limit:
            m, s, tl = self.limit; al = a * prog(t, tl)
            if al > 0.003:
                X = gx + m * (cw + self.gap) - self.gap / 2 + 3; cv.rect(X - 3, y0 + 92, X + 3, y0 + h - 34, RED, al, r=2)
                cv.text(s, X + 14, y0 + 64, 30, 'sans_b', RED, al, 'r', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, x0 + tw - 14, y0 + h - 24, 23, 'sans_m', GREY, a, 'r', kind='comp')


REGISTRY.update(CupStack=CupStack, BreakEven=BreakEven, CupGrid=CupGrid, Payback=Payback)


# ====================================================================== 17 直播间组件（S01E07 v2 起）：连麦框、手机竖屏视频、弹幕。都是自制示意，不放任何主播的形象、截图或声音
def rounded(w, h, r):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for x, y in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255


class ClipBox:
    """把一段素材放进圆角小窗：F = Footage，clip 从 t0 起按原速播放（at 为素材内起点），取画面中间铺满小窗；cx 是取景中心（0..1）。"""

    def __init__(self, F, clip, x, y, w, h, t0, at=0.0, cx=0.5, r=26, dark=1.0, zoom=1.0):
        self.F, self.clip, self.x, self.y, self.w, self.h, self.t0, self.at, self.cx, self.dark, self.zoom = F, clip, x, y, w, h, t0, at, cx, dark, zoom
        self.m = rounded(w, h, r)

    def draw(self, cv, t, a):
        L = self.F.length(self.clip) - 1 / FPS; fr = self.F.frame(self.clip, min(L, max(0.0, self.at + t - self.t0)))
        s = max(self.w / W, self.h / H) * self.zoom; cw, ch = self.w / s, self.h / s
        x0 = min(max(self.cx * W - cw / 2, 0), W - cw); y0 = (H - ch) / 2
        im = cv2.resize(fr[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], (self.w, self.h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        cv.shadow(self.x, self.y, self.x + self.w, self.y + self.h, a=0.45 * a)
        cv.image(np.clip(im, 0, 1) * self.dark, self.m, self.x, self.y, a)


class LiveCall(Comp):
    """连麦示意：左格主播（只拍话筒，不出现人）、右格店主举着手机拍到的画面，最右一列是主播追问的话，说到哪句出哪句。
    host / guest = (素材 id, 起点秒)；asks=[(文字, 时刻)]，一条最多两行（用 \\n 分行）；turn=(开始, 转完)：右格上方画一圈进度，表示原地转一圈。"""

    def __init__(self, F, host, guest, asks, t_in, out=None, turn=None, note='连麦画面为示意', title='主播追问', x=150, y=176, w=500, h=690, size=50, gx=0.5, t_title=None):
        self.asks, self.t_in, self.out, self.turn, self.note, self.title = asks, t_in, out, turn, note, title
        self.x, self.y, self.w, self.h, self.size = x, y, w, h, size; self.t_title = t_title if t_title is not None else asks[0][1] - 0.2
        self.a_ = ClipBox(F, host[0], x, y, w, h, t_in, host[1], dark=0.8); self.b_ = ClipBox(F, guest[0], x + w + 24, y, w, h, t_in, guest[1], cx=gx)

    def last(self): return max(q[1] for q in self.asks)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x, y, w, h = self.x, self.y, self.w, self.h; xb = x + w + 24
        self.a_.draw(cv, t, a); self.b_.draw(cv, t, a)
        for X, s in ((x, '主播'), (xb, '连麦的店主')):                                                             # 名牌
            tw = text_width(s, 'sans_b', 30) + 36
            cv.rect(X + 22, y + h - 72, X + 22 + tw, y + h - 22, BLACK, a * 0.62, r=12); cv.text(s, X + 22 + tw / 2, y + h - 47, 30, 'sans_b', WHITE, a, 'm', kind='comp')
        cv.rect(x + 22, y + 22, x + 178, y + 72, RED, a * 0.95, r=12); cv.circle((x + 48, y + 47), 8, WHITE, a); cv.text('连麦中', x + 112, y + 47, 30, 'sans_b', WHITE, a, 'm', kind='comp')
        for i in range(17):                                                                                         # 主播在说话：音量条
            on = max([cl((t - q[1] + 0.05) / 0.2) * cl((q[1] + 1.5 - t) / 0.4) for q in self.asks] + [0.12])
            v = 8 + 46 * on * abs(math.sin(t * (5.1 + 0.7 * (i % 5)) + i * 1.9)); X = x + w / 2 + (i - 8) * 18
            cv.rect(X - 5, y + h - 130 - v, X + 5, y + h - 130 + v, YELLOW, a * 0.9, r=5)
        if self.turn:                                                                                               # 转一圈的进度环
            u = cl((t - self.turn[0]) / (self.turn[1] - self.turn[0])); u = u * u * (3 - 2 * u); ap = a * prog(t, self.turn[0] - 0.3); X, Y, R = xb + w - 74, y + 76, 40
            if ap > 0.003:
                cv.circle((X, Y), R + 14, BLACK, ap * 0.55); cv.circle((X, Y), R, WHITE, ap * 0.35, stroke=6)
                if u > 0.01:
                    ps = [(X + R * math.sin(2 * math.pi * u * k / 48), Y - R * math.cos(2 * math.pi * u * k / 48)) for k in range(49)]
                    cv.poly(ps, YELLOW, ap, stroke=7, closed=False)
                cv.text('360°' if u > 0.995 else f'{int(u * 360)}°', X, Y + 1, 25, 'sans_b', WHITE, ap, 'm', kind='comp')
        X = xb + w + 56; Y = y + 66
        if self.title: cv.text(self.title, X, Y, 40, 'sans_b', YELLOW, a * prog(t, self.t_title), 'l', shadow=0.5, kind='comp')
        Y += 66
        for s, tq in self.asks:                                                                                     # 气泡
            ap = a * prog(t, tq); L = s.split('\n'); bh = self.size * 1.32 * len(L) + 44; bw = max(text_width(l, 'sans_b', self.size) for l in L) + 64
            if ap > 0.003:
                dx = 18 * (1 - prog(t, tq)); cv.shadow(X + dx, Y, X + dx + bw, Y + bh, a=0.35 * ap)
                cv.poly([(X + dx + 6, Y + 30), (X + dx - 20, Y + 44), (X + dx + 6, Y + 60)], CREAM, ap); cv.rect(X + dx, Y, X + dx + bw, Y + bh, CREAM, ap, r=22)
                for k, l in enumerate(L): cv.text(l, X + dx + 32, Y + 22 + self.size * 1.32 * (k + 0.5), self.size, 'sans_b', BLACK, ap, 'l', kind='comp')
            Y += bh + 34
        if self.note: cv.text(self.note, x + 2, y + h + 28, 24, 'sans_m', (0.86, 0.86, 0.86), a, 'l', shadow=0.6, kind='comp')


class PhoneClip(Comp):
    """手机竖屏视频示意：一台手机里播一段素材，下方一行大字幕（caption 可带时刻）。"""

    def __init__(self, F, clip, caption, t_in, t_cap=None, out=None, x=960, y=535, h=760, at=0.0, cx=0.5, size=46, dark=0.85, zoom=1.0):
        self.w, self.h = int(h * 0.52), h; self.x0, self.y0 = int(x - self.w / 2), int(y - h / 2); self.cap, self.tc, self.size = caption, t_cap if t_cap is not None else t_in, size
        self.t_in, self.out = t_in, out; self.b = ClipBox(F, clip, self.x0, self.y0, self.w, self.h, t_in, at, cx, r=40, dark=dark, zoom=zoom)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x, y, w, h = self.x0, self.y0, self.w, self.h
        cv.rect(x - 14, y - 14, x + w + 14, y + h + 14, BLACK, a, r=52); cv.rect(x - 14, y - 14, x + w + 14, y + h + 14, WHITE, a * 0.75, r=52, stroke=3)
        self.b.draw(cv, t, a); cv.rect(x + w / 2 - 52, y + 18, x + w / 2 + 52, y + 42, BLACK, a, r=12)
        ap = a * prog(t, self.tc)
        for k, l in enumerate(self.cap.split('\n')):
            cv.text(l, x + w / 2, y + h * 0.70 + k * self.size * 1.35, self.size, 'sans_k', WHITE, ap, 'm', stroke=3, shadow=0.7, kind='comp')
        cv.rect(x + 30, y + h - 40, x + w - 30, y + h - 34, WHITE, a * 0.35, r=3); u = cl((t - self.t_in) / 9.0); cv.rect(x + 30, y + h - 40, x + 30 + (w - 60) * u, y + h - 34, WHITE, a * 0.9, r=3)


class Danmaku(Comp):
    """弹幕示意：items=[(文字, 时刻, 行号[, 颜色])]，从右向左匀速飘过；行从 y0 起、行高 row；避开角标（y ≥ 150）和字幕带。同一行前后两条自动检查不追尾。"""

    def __init__(self, items, t_in=None, out=None, y0=190, row=92, size=50, dur=6.0):
        self.y0, self.row, self.size, self.dur, self.out = y0, row, size, dur, out; self.it = []
        for it in items: self.it.append((it[0], it[1], it[2], it[3] if len(it) > 3 else 'white', text_width(it[0], 'sans_b', size)))
        self.t_in = t_in if t_in is not None else min(i[1] for i in self.it)
        for i in self.it:
            assert self.y0 + i[2] * row <= 900, '弹幕进了字幕带'
            for j in self.it:
                if j[2] == i[2] and i[1] < j[1]: assert j[1] - i[1] > (i[4] + 80) / ((W + i[4]) / dur), f'同一行弹幕追尾：{i[0]} {j[0]}'

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        for s, t0, k, c, w in self.it:
            u = (t - t0) / self.dur
            if 0 < u < 1: cv.text(s, W - (W + w) * u, self.y0 + k * self.row, self.size, 'sans_b', col(c), a * 0.95, 'l', stroke=2, shadow=0.6, kind='danmaku')


# ====================================================================== 17 希音组件（S01E03 第四版起）：敲锣合影、款式格、周转圈、双柱、搜索框、两种说法、三段清单
def person(cv, x, y, s, c, a):
    """扁平人形剪影：圆头 + 圆角身体；(x, y) 为脚底中点，s 为身高（像素）"""
    cv.circle((x, y - s * 0.86), s * 0.13, c, a)
    cv.rect(x - s * 0.19, y - s * 0.69, x + s * 0.19, y - s * 0.27, c, a, r=s * 0.10)
    cv.rect(x - s * 0.13, y - s * 0.42, x - s * 0.015, y, c, a, r=s * 0.045); cv.rect(x + s * 0.015, y - s * 0.42, x + s * 0.13, y, c, a, r=s * 0.045)


class GongStage(Comp):
    """上市合影示意：一面锣 + 一排人形剪影。marks=[(第几个人, 名称, 时刻, 颜色)] 点名谁就亮谁，名称写在头顶；
    strike=[时刻...]：敲响时锣面亮一下，向外散开三圈波纹。人数、站位都是示意，不对应真实照片。"""

    def __init__(self, marks, strike=(), n=9, x=960, y=850, s=250, gap=128, gong=4, t_in=None, out=None, caption='站位为示意'):
        self.marks, self.strike, self.n, self.x, self.y, self.s, self.gap, self.g = list(marks), list(strike), n, x, y, s, gap, gong
        self.t_in = t_in if t_in is not None else min([m[2] for m in marks] + list(strike)); self.out, self.caption = out, caption

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0 = self.x - (self.n - 1) * self.gap / 2; gx, gy, R = self.x, self.y - self.s * 1.95, self.s * 0.46
        for tx in (-1, 1): cv.line((gx + tx * R * 1.42, gy - R * 1.35), (gx + tx * R * 1.42, gy + R * 1.5), GREY, a * 0.8, 8)
        cv.line((gx - R * 1.6, gy - R * 1.35), (gx + R * 1.6, gy - R * 1.35), GREY, a * 0.8, 10)
        hit = max([math.exp(-(t - ts) * 2.2) for ts in self.strike if t >= ts] + [0.0])
        for ts in self.strike:
            for k in range(3):
                u = (t - ts - k * 0.22) / 1.5
                if 0 < u < 1: cv.circle((gx, gy), R * (1.0 + 1.5 * u), PGOLD, a * 0.55 * (1 - u), stroke=4)
        cv.circle((gx, gy), R, PGOLD * (0.78 + 0.22 * hit), a); cv.circle((gx, gy), R * 0.80, DARK, a * 0.28, stroke=5); cv.circle((gx, gy), R * 0.34, WHITE, a * (0.16 + 0.5 * hit))
        cv.line((x0 - self.gap, self.y + 4), (x0 + self.n * self.gap, self.y + 4), GREY, a * 0.7, 3)
        for i in range(self.n):
            X = x0 + i * self.gap; person(cv, X, self.y, self.s * (0.94 + 0.06 * ((i * 7) % 3) / 2), GREY, a * 0.42)
        for i, name, tm, c in self.marks:
            ai = a * prog(t, tm)
            if ai <= 0.003: continue
            X = x0 + i * self.gap; person(cv, X, self.y, self.s * (0.94 + 0.06 * ((i * 7) % 3) / 2), col(c), ai)
            w = text_width(name, 'sans_b', 38) + 44; yy = self.y + 48
            xc = min(max(X, 80 + w / 2), 1840 - w / 2)
            cv.rect(xc - w / 2, yy - 30, xc + w / 2, yy + 30, col(c), ai, r=12); cv.text(name, xc, yy, 38, 'sans_b', BLACK, ai, 'm', kind='comp')
        if self.caption: cv.text(self.caption, x0 + self.n * self.gap, self.y - self.s * 2.5, 24, 'sans_m', GREY, a, 'r', kind='comp')


class LiftCrowd(Comp):
    """电梯示意：一部开着门的电梯，里面挤着两排人形剪影；t_hit 时其中一个亮起并挂名牌，t_close 起两扇门慢慢合上。
    人数、站位是示意。mark=(第几个人（前排从左数，0 起）, 名称, 颜色)。"""

    def __init__(self, mark, t_hit, t_close=None, x=960, y=850, w=900, h=610, t_in=None, out=None, caption='示意'):
        self.mark, self.t_hit, self.t_close, self.x, self.y, self.w, self.h = mark, t_hit, t_close, x, y, w, h
        self.t_in = t_in if t_in is not None else t_hit; self.out, self.caption = out, caption

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0, x1, y1, y0 = self.x - self.w / 2, self.x + self.w / 2, self.y, self.y - self.h
        cv.shadow(x0 - 60, y0 - 60, x1 + 60, y1, a=0.4 * a)
        cv.rect(x0 - 60, y0 - 60, x1 + 60, y1, GREY, a * 0.55, r=10); cv.rect(x0, y0, x1, y1, DARK, a, r=0)
        cv.rect(x0 + 90, y0 + 40, x1 - 90, y1 - 90, WHITE, a * 0.07, r=0)                      # 轿厢后壁
        for u in (0.3, 0.5, 0.7): cv.rect(x0 + self.w * u - 60, y0 + 14, x0 + self.w * u + 60, y0 + 24, WHITE, a * 0.75, r=5)   # 顶灯
        for i in range(6): person(cv, x0 + 130 + i * (self.w - 260) / 5, y1 - 105, 330, GREY, a * 0.30)
        k, name, c = self.mark; ah = prog(t, self.t_hit)
        for i in range(5):
            X = x0 + 150 + i * (self.w - 300) / 4
            person(cv, X, y1 - 8, 400, GREY * 0.8, a)
            if i == k: person(cv, X, y1 - 8, 400, col(c), a * ah); xm = X
        if self.t_close is not None:                                                          # 门：从两侧滑进来
            u = 0.10 + 0.90 * min(max((t - self.t_close) / 2.2, 0.0), 1.0) ** 1.4; d = self.w / 2 * u
        else: d = self.w / 2 * 0.10
        for a0, a1 in ((x0, x0 + d), (x1 - d, x1)):
            cv.rect(a0, y0, a1, y1, GREY * 0.62, a, r=0); cv.rect(a0 if a0 != x0 else a1 - 5, y0, a0 + 5 if a0 != x0 else a1, y1, WHITE, a * 0.35, r=0)
        if ah > 0.003:
            w = text_width(name, 'sans_b', 40) + 48; yy = y1 + 46
            cv.rect(xm - w / 2, yy - 32, xm + w / 2, yy + 32, col(c), a * ah, r=12); cv.text(name, xm, yy, 40, 'sans_b', BLACK, a * ah, 'm', kind='comp')
        if self.caption: cv.text(self.caption, x1 + 90, y0 - 40, 24, 'sans_m', GREY, a, 'l', kind='comp')


class StyleGrid(Comp):
    """押一款 vs 押三十款：左边一件大衣服（一个款式），右边 rows×cols 件小衣服（很多款式）。
    left / right = (标题, 标题时刻, 说明, 说明时刻)；bad_l = 左边变红的时刻；bad=[(第几件, 时刻)] 右边单件变红；t_r = 右边开始逐件出现的时刻。
    loss_l / loss_r = (文字, 时刻)：最下方的损失金额。"""

    def __init__(self, left, right, t_r, bad_l=None, bad=(), loss_l=None, loss_r=None, rows=5, cols=6, kind='tee', x=960, y=500, t_in=None, out=None):
        self.L, self.Rr, self.t_r, self.bl, self.bad, self.ll, self.lr = left, right, t_r, bad_l, list(bad), loss_l, loss_r
        self.rows, self.cols, self.kind, self.x, self.y = rows, cols, kind, x, y
        self.t_in = t_in if t_in is not None else left[1]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        xl, xr, y = self.x - 430, self.x + 400, self.y
        cv.line((self.x - 40, y - 250), (self.x - 40, y + 330), GREY, a * 0.45, 2)
        garment(cv, self.kind, xl, y, 190, CREAM + (RED - CREAM) * (prog(t, self.bl) if self.bl else 0.0), a * prog(t, self.L[1]))
        gx, gy = 112, 104; n = self.rows * self.cols; bad = dict(self.bad)
        for i in range(n):
            ai = a * prog(t, self.t_r + i * 0.035)
            if ai <= 0.003: continue
            r_, c_ = divmod(i, self.cols); X = xr + (c_ - (self.cols - 1) / 2) * gx; Y = y + (r_ - (self.rows - 1) / 2) * gy + 6
            garment(cv, self.kind, X, Y, 36, CREAM + (RED - CREAM) * (prog(t, bad[i]) if i in bad else 0.0), ai)
        for X, (tt, t0, sub, t1), loss in ((xl, self.L, self.ll), (xr, self.Rr, self.lr)):
            cv.text(tt, X, y - 312, 46, 'sans_b', YELLOW, a * prog(t, t0), 'm', shadow=0.5, kind='comp')
            cv.text(sub, X, y + 316, 38, 'sans_b', WHITE, a * prog(t, t1), 'm', shadow=0.5, kind='comp')
            if loss: cv.text(loss[0], X, y + 382, 60, 'sans_k', RED, a * prog(t, loss[1]), 'm', shadow=0.6, kind='comp')


class TurnRings(Comp):
    """周转圈：items=[(名称, 一年转几次, 颜色, 时刻, 显示文字)]。每个圈里一枚圆点按次数成比例地绕圈跑（快的跑得快），中间是次数。
    sec：把“一年”压成多少秒（所有圈同一把尺子）。"""

    def __init__(self, items, sec=12.0, x=960, y=510, r=170, gap=620, t_in=None, out=None, title=None, caption=None):
        self.items, self.sec, self.x, self.y, self.r, self.gap, self.title, self.caption = items, sec, x, y, r, gap, title, caption
        self.t_in = t_in if t_in is not None else items[0][3]; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.items); x0 = self.x - (n - 1) * self.gap / 2; R = self.r
        if self.title: cv.text(self.title, self.x, self.y - R - 118, 42, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        for i, (name, k, c, ts, txt) in enumerate(self.items):
            X = x0 + i * self.gap; ai = a * prog(t, ts); C = col(c)
            cv.circle((X, self.y), R, DARK, a * 0.55); cv.circle((X, self.y), R, GREY, a * 0.45, stroke=10)
            ph = (t - self.t_in) / self.sec * k * 2 * math.pi - math.pi / 2; tail = min(1.5, 0.35 + 0.11 * k)
            m = 22; P = [(X + R * math.cos(ph - tail * (1 - j / m)), self.y + R * math.sin(ph - tail * (1 - j / m))) for j in range(m + 1)]
            cv.poly(P, C, a * 0.85, stroke=10, closed=False); cv.circle(P[-1], 19, C, a)
            cv.text(txt, X, self.y - 6, 78, 'sans_k', C, ai, 'm', shadow=0.5, kind='comp')
            cv.text(name, X, self.y + R + 62, 38, 'sans_b', WHITE, a, 'm', shadow=0.5, kind='comp')
        if self.caption: cv.text(self.caption, self.x, self.y + R + 128, 26, 'sans_m', GREY, a, 'm', kind='comp')


class Columns(Comp):
    """竖柱图：groups=[(组名, [(x 轴标签, 值, 颜色, 时刻, 显示文字)], 满刻度值)]，一到三组并排，每组各自的比例尺（组名下注明单位）。
    柱子从零往上长（填充动效）；arrow=[(组下标, 文字, 颜色, 时刻)]：组上方的变化牌（如“涨了八成多”）。"""

    def __init__(self, groups, x=960, y=525, w=1500, h=440, bar=120, t_in=None, out=None, title=None, caption=None, arrow=()):
        self.groups, self.x, self.y, self.w, self.h, self.bar, self.title, self.caption, self.arrow = groups, x, y, w, h, bar, title, caption, list(arrow)
        self.t_in = t_in if t_in is not None else min(b[3] for g in groups for b in g[1]); self.out = out

    def last(self):
        return max([b[3] for g in self.groups for b in g[1] if b[3] < 1e8] + [r[3] for r in self.arrow if r[3] < 1e8] + [self.t_in])

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0, x1 = self.x - self.w / 2, self.x + self.w / 2; top, base = self.y - self.h / 2, self.y + self.h / 2
        cv.shadow(x0 - 30, top - 150, x1 + 30, base + 130, a=0.35 * a); cv.rect(x0 - 30, top - 150, x1 + 30, base + 130, DARK, a * 0.80, r=18)
        if self.title: cv.text(self.title, x0 + 10, top - 104, 38, 'sans_b', YELLOW, a, 'l', kind='comp')
        n = len(self.groups); gw = self.w / n; ar = {g: (s, c, ts) for g, s, c, ts in self.arrow}
        for i, (name, bars, mx) in enumerate(self.groups):
            cx = x0 + gw * (i + 0.5); m = len(bars); step = min(gw * 0.86 / m, self.bar * 2.1)
            if i: cv.line((x0 + gw * i, top - 60), (x0 + gw * i, base + 60), GREY, a * 0.4, 2)
            cv.line((cx - gw * 0.42, base), (cx + gw * 0.42, base), WHITE, a * 0.8, 3)
            if name: cv.text(name, cx, base + 98, 30, 'sans_b', GREY, a, 'm', kind='comp')
            for j, (lb, v, c, ts, txt) in enumerate(bars):
                X = cx + (j - (m - 1) / 2) * step; ai = a * prog(t, ts); hh = (self.h - 90) * v / mx * fill(t, ts, 0.9)
                cv.text(lb, X, base + 40, 32, 'sans_b', WHITE, a, 'm', kind='comp')
                if ai <= 0.003: continue
                cv.rect(X - self.bar / 2, base - max(hh, 3), X + self.bar / 2, base, col(c), ai, r=6)
                cv.text(txt, X, base - hh - 38, 48, 'sans_k', col(c), ai, 'm', shadow=0.4, kind='comp')
            if i in ar:
                s, c, ts = ar[i]; ai = a * prog(t, ts); w = text_width(s, 'sans_k', 42) + 44
                cv.rect(cx - w / 2, top - 62, cx + w / 2, top + 2, col(c), ai, r=12); cv.text(s, cx, top - 30, 42, 'sans_k', WHITE if c == 'red' else BLACK, ai, 'm', kind='comp')
        if self.caption: cv.text(self.caption, x1 - 6, base + 102 if n == 1 else top - 104, 24, 'sans_m', GREY, a, 'r', kind='comp')


class SearchMock(Comp):
    """搜索框示意：query 逐字打出，下面 rows 条结果依次出现，最后第一条亮成黄色（hit 时刻）并标 tag。"""

    def __init__(self, query, t_type, t_rows, t_hit, tag='你的网站', x=960, y=500, w=1100, rows=4, t_in=None, out=None):
        self.q, self.tt, self.tr, self.th, self.tag, self.x, self.y, self.w, self.rows = query, t_type, t_rows, t_hit, tag, x, y, w, rows
        self.t_in = t_in if t_in is not None else t_type; self.out = out

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0, x1 = self.x - self.w / 2, self.x + self.w / 2; y = self.y - 270
        cv.shadow(x0, y, x1, y + 96, a=0.4 * a); cv.rect(x0, y, x1, y + 96, WHITE, a, r=48)
        k = int(round(cl((t - self.tt) / 0.9) * len(self.q))); cv.text(self.q[:k] + ('|' if t % 0.8 < 0.45 and k < len(self.q) else ''), x0 + 56, y + 48, 44, 'sans_m', BLACK, a, 'l', kind='comp')
        cv.circle((x1 - 62, y + 42), 17, DARK, a, stroke=6); cv.line((x1 - 50, y + 55), (x1 - 36, y + 69), DARK, a, 7)
        for i in range(self.rows):
            ai = a * prog(t, self.tr + i * 0.12); Y = y + 136 + i * 112; hot = prog(t, self.th) if i == 0 else 0.0
            cv.rect(x0 + 20, Y, x1 - 20, Y + 92, DARK, ai * 0.82, r=14)
            if hot: cv.rect(x0 + 20, Y, x1 - 20, Y + 92, YELLOW, ai * hot, r=14); cv.text(self.tag, x0 + 60, Y + 46, 44, 'sans_k', BLACK, ai * hot, 'l', kind='comp')
            cv.rect(x0 + 60, Y + 24, x0 + 60 + 420 - i * 50, Y + 42, GREY, ai * 0.8 * (1 - hot), r=9); cv.rect(x0 + 60, Y + 56, x0 + 60 + 760 - i * 40, Y + 68, GREY, ai * 0.4 * (1 - hot), r=6)
        cv.text('示意', x1 - 20, y - 34, 24, 'sans_m', GREY, a, 'r', kind='comp')


class TwoSides(Comp):
    """两种说法 / 两种处境并排：sides=[(顶部名称, 颜色, [(一句话, 时刻), ...], 名称时刻)]，两张卡各说各的，中间一条竖线；note 下方小字（出处）。"""

    def __init__(self, sides, x=960, y=500, w=1500, h=420, size=50, t_in=None, out=None, title=None, note=None, mid=None):
        self.sides, self.x, self.y, self.w, self.h, self.size, self.title, self.note, self.mid = sides, x, y, w, h, size, title, note, mid
        self.t_in = t_in if t_in is not None else min(s[3] for s in sides); self.out = out

    def last(self):
        return max([ln[1] for s in self.sides for ln in s[2] if ln[1] < 1e8] + [self.t_in])

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        gw = (self.w - 60) / 2; y0, y1 = self.y - self.h / 2, self.y + self.h / 2
        if self.title: cv.text(self.title, self.x, y0 - 56, 42, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        for i, (name, c, lines, ts) in enumerate(self.sides):
            x0 = self.x - self.w / 2 + i * (gw + 60); ai = a * prog(t, ts); cx = x0 + gw / 2
            if ai <= 0.003: continue
            cv.shadow(x0, y0, x0 + gw, y1, a=0.4 * ai); cv.rect(x0, y0, x0 + gw, y1, DARK, ai * 0.86, r=18); cv.rect(x0, y0, x0 + gw, y0 + 86, col(c), ai, r=18); cv.rect(x0, y0 + 50, x0 + gw, y0 + 86, col(c), ai)
            cv.text(name, cx, y0 + 43, 42, 'sans_b', WHITE if c == 'red' else BLACK, ai, 'm', kind='comp')
            m = len(lines); hh = (self.h - 86) / max(m, 1)
            for j, ln in enumerate(lines): cv.text(ln[0], cx, y0 + 86 + hh * (j + 0.5), self.size, 'sans_k', col(ln[2]) if len(ln) > 2 else WHITE, a * prog(t, ln[1]), 'm', kind='comp')
        if self.note: cv.text(self.note, self.x + self.w / 2, y1 + 40, 26, 'sans_m', GREY, a, 'r', shadow=0.5, kind='comp')


class Checklist(Comp):
    """竖排清单：items=[(文字, 时刻[, 颜色])]，说到哪条亮哪条，左侧编号圆牌。"""

    def __init__(self, items, x=960, y=500, size=76, gap=150, t_in=None, out=None, title=None, w=None):
        self.items, self.x, self.y, self.size, self.gap, self.title = items, x, y, size, gap, title
        self.w = w or max(text_width(i[0], 'sans_k', size) for i in items) + size * 1.9
        self.t_in = t_in if t_in is not None else items[0][1]; self.out = out

    def last(self):
        return max(i[1] for i in self.items if i[1] < 1e8)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        n = len(self.items); y0 = self.y - (n - 1) * self.gap / 2; x0 = self.x - self.w / 2; r = self.size * 0.52
        if self.title: cv.text(self.title, self.x, y0 - self.gap * 0.95, 46, 'sans_b', WHITE, a, 'm', shadow=0.6, kind='comp')
        for i, it in enumerate(self.items):
            ai = a * prog(t, it[1]); Y = y0 + i * self.gap; c = col(it[2]) if len(it) > 2 else YELLOW
            if ai <= 0.003: continue
            cv.circle((x0 + r, Y), r, c, ai); cv.text(str(i + 1), x0 + r, Y, self.size * 0.62, 'sans_k', BLACK, ai, 'm', kind='comp')
            cv.text(it[0], x0 + r * 2 + self.size * 0.42, Y, self.size, 'sans_k', WHITE, ai, 'l', shadow=0.7, kind='comp')


class Branch(Comp):
    """一分为二的流程：左边一个方块，右边上下两条路。root=(文字, 说明, 时刻)；ways=[(条件, 结果, 颜色, 时刻)]（正好两条，上、下）。"""

    def __init__(self, root, ways, x=960, y=530, w=1400, gap=230, t_in=None, out=None, title=None):
        assert len(ways) == 2
        self.root, self.ways, self.x, self.y, self.w, self.gap, self.title = root, ways, x, y, w, gap, title
        self.t_in = t_in if t_in is not None else root[2]; self.out = out

    def last(self):
        return max(w[3] for w in self.ways)

    def draw(self, cv, t):
        a = self.alpha(t)
        if a <= 0.003: return
        x0 = self.x - self.w / 2; bw, bh = 460, 170
        if self.title: cv.text(self.title, self.x, self.y - self.gap / 2 - bh / 2 - 70, 42, 'sans_b', YELLOW, a, 'm', shadow=0.5, kind='comp')
        ar = a * prog(t, self.root[2])
        cv.shadow(x0, self.y - bh / 2, x0 + bw, self.y + bh / 2, a=0.35 * ar); cv.rect(x0, self.y - bh / 2, x0 + bw, self.y + bh / 2, CREAM, ar, r=18)
        cv.text(self.root[0], x0 + bw / 2, self.y - 22, 50, 'sans_k', BLACK, ar, 'm', kind='comp'); cv.text(self.root[1], x0 + bw / 2, self.y + 44, 30, 'sans_m', DARK, ar, 'm', kind='comp')
        for k, (cond, res, c, ts) in enumerate(self.ways):
            Y = self.y + (k - 0.5) * self.gap; X = x0 + self.w - 640; p = arc(t, ts, 0.5); ai = a * prog(t, ts)
            if p > 0:
                m = 24; P = []
                for j in range(int(m * p) + 1):
                    u = j / m; e = u * u * (3 - 2 * u); P.append((x0 + bw + 14 + (X - 14 - x0 - bw - 14) * u, self.y + (Y - self.y) * e))
                if len(P) > 1: cv.poly(P, col(c), a, stroke=6, closed=False)
            if ai <= 0.003: continue
            cv.shadow(X, Y - 76, X + 640, Y + 76, a=0.35 * ai); cv.rect(X, Y - 76, X + 640, Y + 76, DARK, ai * 0.88, r=18); cv.rect(X, Y - 76, X + 220, Y + 76, col(c), ai, r=18); cv.rect(X + 180, Y - 76, X + 220, Y + 76, col(c), ai)
            cv.text(cond, X + 110, Y, 46, 'sans_k', WHITE if c == 'red' else BLACK, ai, 'm', kind='comp'); cv.text(res, X + 430, Y, 54, 'sans_k', WHITE, ai, 'm', kind='comp')
