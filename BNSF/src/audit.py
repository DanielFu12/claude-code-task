"""全片版式审查（不出图）：按固定间隔逐帧运行渲染逻辑，记录每一处文字、每一块画面的位置、透明度与调用者，
自动找出：① 文字与文字重叠；② 文字压在影像上；③ 停留太短、读不完就消失的文字；④ 播放太短的影像镜头；⑤ 画面空档。

python3 src/audit.py WORK record 0 4      # 第 0 个分片（共 4 片），每秒 4 帧 → WORK/audit/rec_0.jsonl
python3 src/audit.py WORK report          # 汇总 → WORK/audit/report.txt
"""
import sys, os, json, math, inspect
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WORK = sys.argv[1]
OUTD = os.path.join(WORK, 'audit'); os.makedirs(OUTD, exist_ok=True)
FPS_A = 4

SKIP_CALLERS = {'nav', 'chapter_label', 'follow_pill', 'brand_title', 'gold_line_text'}


def caller():
    for fr in inspect.stack()[2:8]:
        fn = os.path.basename(fr.filename)
        if fn in ('engine.py', 'audit.py'): continue
        return f'{fn}:{fr.function}:{fr.lineno}'
    return '?'


def record(part, nparts):
    import engine
    from engine import Canvas, text_mask, font
    REC = []
    state = {'in_text': 0}
    orig_text, orig_over = Canvas.text, Canvas.over

    def text(self, s, x, y, size, fnt='sans_med', col=None, a=1.0, anchor='m', track=0.0, glow=0.0, gold=False, shadow=0.0,
             mode='over', reveal=None, blur=0.0, scale=1.0):
        state['in_text'] += 1
        self.last_alpha = None
        try:
            col = engine.WHITE if col is None else col
            ret = orig_text(self, s, x, y, size, fnt, col, a, anchor, track, glow, gold, shadow, mode, reveal, blur, scale)
        finally:
            state['in_text'] -= 1
        ea = self.last_alpha if self.last_alpha is not None else 0.0          # 引擎交叉淡化修正后的实际透明度
        if ea > 0.05 and s:
            fsz = int(size * scale) if scale != 1 else int(size)
            m, base, w, h = text_mask(s, fnt, fsz, track)
            asc, _ = font(fnt, fsz).getmetrics()
            x0 = x - w / 2 if anchor == 'm' else (x if anchor == 'l' else x - w)
            y0 = y - (base - asc * 0.40)
            ys, xs = np.nonzero(m > 0.15)
            if len(xs):
                vis = 1.0 if reveal is None else float(min(max(reveal, 0), 1))
                REC.append(dict(k='t', s=s, b=[round(x0 + xs.min()), round(y0 + ys.min()), round(x0 + xs.max()), round(y0 + ys.max())],
                                a=round(float(ea) * vis, 3), sz=int(size), c=caller()))
        return ret

    def over(self, rgb, a, x0, y0):
        if not state['in_text'] and np.ndim(rgb) == 3 and a.shape[0] >= 140 and a.shape[1] >= 200:
            am = float(a.mean())
            if am > 0.05:
                REC.append(dict(k='i', b=[round(x0), round(y0), round(x0 + a.shape[1]), round(y0 + a.shape[0])], a=round(am, 3), c=caller()))
        return orig_over(self, rgb, a, x0, y0)

    orig_rrect = Canvas.rrect

    def rrect(self, x0, y0, x1, y1, r, col, a=1.0, *args, **kw):
        ga = a * engine._xf_block_gate(self.t) if (x1 - x0) * (y1 - y0) < 700 * 400 else a
        if ga > 0.3 and not state['in_text'] and (x1 - x0) * (y1 - y0) < 700 * 400:      # 标签框、卡片边（不含大面板）
            REC.append(dict(k='b', s='[框]', b=[round(x0), round(y0), round(x1), round(y1)], a=round(float(ga), 3), c=caller()))
        return orig_rrect(self, x0, y0, x1, y1, r, col, a, *args, **kw)

    orig_line = Canvas.line

    def line(self, p0, p1, col, a=1.0, th=2):
        if a > 0.3 and not state['in_text']:
            REC.append(dict(k='ln', p=[round(p0[0]), round(p0[1]), round(p1[0]), round(p1[1])], th=th, a=round(float(a), 3), c=caller()))
        return orig_line(self, p0, p1, col, a, th)

    Canvas.text, Canvas.over, Canvas.rrect, Canvas.line = text, over, rrect, line
    import media as M
    orig_frame = M.frame

    def frame(cv, name, t, t0, t1, *args, **kw):
        n0 = len(REC)
        al = orig_frame(cv, name, t, t0, t1, *args, **kw)
        if al and al > 0.05:
            REC.append(dict(k='f', n=name, a=round(float(al), 3), c=caller()))
        return al
    M.frame = frame
    import gg; gg.M.frame = frame
    import film
    film.finish = lambda cv, i, **kw: None
    film.landscape = lambda snap, t, i, fade: REC.append(dict(k='L', wc=round(float(film._card_w(t)), 3)))
    N = film.NFRAMES
    idx = list(range(0, N, 30 // FPS_A))
    mine = idx[part::nparts]
    out = open(os.path.join(OUTD, f'rec_{part}.jsonl'), 'w')
    for i in mine:
        try:
            if i > 0: film.render(i - 1, warm=True)          # 先空跑上一帧（渲染逻辑要它），记录只取本帧
            REC.clear()
            film.render(i)
        except Exception as e:
            REC.append(dict(k='err', s=repr(e)))
        out.write(json.dumps(dict(t=round(i / 30, 3), r=REC), ensure_ascii=False) + '\n')
        out.flush()


# ------------------------------------------------------------------ 汇总
def inter(a, b, pad=2):
    x0, y0 = max(a[0], b[0]) - pad, max(a[1], b[1]) - pad
    x1, y1 = min(a[2], b[2]) + pad, min(a[3], b[3]) + pad
    return max(0, x1 - x0) * max(0, y1 - y0)


def area(b): return max(1, (b[2] - b[0]) * (b[3] - b[1]))


def kind(c):
    f = c.split(':')[1] if ':' in c else c
    return f


def report():
    import glob
    frames = []
    for p in glob.glob(os.path.join(OUTD, 'rec_*.jsonl')):
        for ln in open(p): frames.append(json.loads(ln))
    frames.sort(key=lambda f: f['t'])
    out = []
    # ① 文字重叠 / ② 文字压影像
    ov, onimg = {}, {}
    for f in frames:
        ts = [r for r in f['r'] if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP_CALLERS]
        ims = [r for r in f['r'] if r['k'] == 'i' and r['a'] > 0.3 and 'underlay' not in r['c'] and r['c'].split(':')[1] != 'quote_card']
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                A, B = ts[i], ts[j]
                if A['s'] == B['s'] and inter(A['b'], B['b'], 0) > 0.5 * min(area(A['b']), area(B['b'])): continue
                ia = inter(A['b'], B['b'])
                if ia > 0.04 * min(area(A['b']), area(B['b'])):
                    key = (A['s'][:24], B['s'][:24], A['c'], B['c'])
                    ov.setdefault(key, []).append(f['t'])
        for A in ts:
            if kind(A['c']) in ('subtitles', 'captions', 'badge', 'name_super'): continue
            for I in ims:
                if inter(A['b'], I['b'], -6) > 0.3 * area(A['b']):
                    key = (A['s'][:30], A['c'], I['c'])
                    onimg.setdefault(key, []).append(f['t'])
    def spans(ts_, step=1 / FPS_A + 1e-3):
        ts_ = sorted(ts_); res = []; s = p = ts_[0]
        for x in ts_[1:]:
            if x - p > step * 1.5: res.append((s, p)); s = x
            p = x
        res.append((s, p)); return res
    out.append('① 文字与文字重叠（透明度都 > 0.3）')
    for k, v in sorted(ov.items(), key=lambda kv: min(kv[1])):
        for a, b in spans(v):
            out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」 × 「{k[1]}」   [{k[2]} | {k[3]}]')
    out.append('\n② 文字压在影像/照片上（不含字幕与原声字幕）')
    for k, v in sorted(onimg.items(), key=lambda kv: min(kv[1])):
        for a, b in spans(v):
            out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」   [{k[1]} on {k[2]}]')
    # ③ 停留太短的文字
    vis = {}
    for f in frames:
        seen = set()
        for r in f['r']:
            if r['k'] != 't' or r['a'] < 0.55: continue
            c = kind(r['c'])
            if c in SKIP_CALLERS | {'subtitles', 'captions', 'frame', 'source', 'credit_line', 'quote_card', 'badge'}: continue
            if r['sz'] < 22: continue
            key = (r['s'], r['c'])
            if key in seen: continue
            seen.add(key); vis.setdefault(key, []).append(f['t'])
    out.append('\n③ 停留太短的文字（完全可见的时长 < 读完所需）')
    rows = []
    for (s, c), v in vis.items():
        n = sum(1 for ch in s if ch.strip())
        need = 0.9 + 0.11 * n if any('一' <= ch <= '鿿' for ch in s) else 0.9 + 0.035 * n
        need = min(need, 3.2)
        for a, b in spans(v):
            d = b - a + 1 / FPS_A
            if d < need: rows.append((a, d, need, s, c))
    for a, d, need, s, c in sorted(rows):
        out.append(f'  {a:7.2f}s  可见 {d:4.2f}s < 需 {need:4.2f}s  「{s[:30]}」  [{c}]')
    # ④ 影像镜头太短
    fv = {}
    for f in frames:
        for r in f['r']:
            if r['k'] == 'f' and r['a'] > 0.6: fv.setdefault(r['n'], []).append(f['t'])
    out.append('\n④ 影像镜头完全可见 < 1.5s')
    rows = []
    for n, v in fv.items():
        for a, b in spans(v):
            if b - a + 1 / FPS_A < 1.5: rows.append((a, b - a + 1 / FPS_A, n))
    for a, d, n in sorted(rows): out.append(f'  {a:7.2f}s  {d:4.2f}s  {n}')
    # ⑤ 画面空档：内容区（y 260–1440）没有任何文字/画面
    out.append('\n⑤ 画面空档（内容区无文字、无影像、无动画文字）≥ 0.5s')
    empty = []
    for f in frames:
        has = False
        for r in f['r']:
            if r['k'] in ('t', 'i') and r['a'] > 0.25 and kind(r.get('c', '')) not in SKIP_CALLERS | {'subtitles', 'source'}:
                b = r['b']
                if b[3] > 260 and b[1] < 1440: has = True; break
            if r['k'] == 'f' and r['a'] > 0.25: has = True; break
        if not has: empty.append(f['t'])
    if empty:
        for a, b in spans(empty):
            if b - a + 1 / FPS_A >= 0.5: out.append(f'  {a:7.2f}–{b:7.2f}s')
    # ⑫ 标签框/卡片边：被别的文字压住（文字既不在框内，又和框相交），或两个框互相压住
    bx = {}
    def within(t, b, pad=4): return t[0] >= b[0] - pad and t[1] >= b[1] - pad and t[2] <= b[2] + pad and t[3] <= b[3] + pad
    for f in frames:
        bs = [r for r in f['r'] if r['k'] == 'b' and r['a'] > 0.3]
        ts = [r for r in f['r'] if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP_CALLERS]
        for B in bs:
            for T in ts:
                if within(T['b'], B['b']) or within(B['b'], T['b']): continue
                if inter(T['b'], B['b'], 0) > 0.08 * area(T['b']):
                    bx.setdefault((T['s'][:24], '[框]', T['c'], B['c']), []).append(f['t'])
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                A, B = bs[i], bs[j]
                if within(A['b'], B['b']) or within(B['b'], A['b']): continue
                if inter(A['b'], B['b'], 0) > 0.04 * min(area(A['b']), area(B['b'])):
                    bx.setdefault(('[框]', '[框]', A['c'], B['c']), []).append(f['t'])
    # 线条画在已画好的文字或标签框上面（地图线、箭头、连线压字）
    for f in frames:
        seen = []
        for r in f['r']:
            if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP_CALLERS: seen.append(r)      # 框里的分隔线、勾叉是框的内容，只查线压字
            elif r['k'] == 'ln' and r['a'] > 0.3 and seen:
                x0, y0, x1, y1 = r['p']; pad = r['th'] / 2
                for T in seen:
                    b = T['b']; bb = (b[0] + 2 - pad, b[1] + 2 - pad, b[2] - 2 + pad, b[3] - 2 + pad)
                    hit = False
                    for u in np.linspace(0, 1, 24):
                        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                        if bb[0] <= px <= bb[2] and bb[1] <= py <= bb[3]: hit = True; break
                    if hit: bx.setdefault((T['s'][:24], '[线]', T['c'], r['c']), []).append(f['t'])
    out.append('\n⑫ 竖版：标签框/卡片被文字或别的框压住；线条画在文字或标签框上面')
    for k, v in sorted(bx.items(), key=lambda kv: min(kv[1])):
        for a, b in spans(v):
            out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」 × 「{k[1]}」   [{k[2]} | {k[3]}]')
    landscape_report(frames, spans, out)
    errs = [(f['t'], r['s']) for f in frames for r in f['r'] if r['k'] == 'err']
    if errs: out.append('\n错误：' + repr(errs[:5]))
    open(os.path.join(OUTD, 'report.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


# ------------------------------------------------------------------ 横版（按 film.landscape 的切块规则映射）
def _film_blocks():
    """从本期 film.py 读出横版切块参数（L 画窗块、R 解读块、C 中央卡块），与渲染保持一致"""
    import re
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film.py')).read()
    g = lambda pat: [float(x) for x in re.search(pat, src).groups()]
    l = g(r"L = _block\(v, (\d+), (\d+), ([\d.]+)\)"); r = g(r"R = _block\(v, (\d+), (\d+), ([\d.]+), (\d+), (\d+)\)")
    c = g(r"C_ = _block\(v, (\d+), (\d+), ([\d.]+)\)")
    LB = dict(y0=l[0], y1=l[1], x0=0, x1=1080, sc=l[2], X=20, Y=176, mt=40, mb=4 if 'fb=3' in src else 40)
    RB = dict(y0=r[0], y1=r[1], x0=r[3], x1=r[4], sc=r[2], mt=9 if 'ft=8' in src else 40, mb=40)
    RB['X'] = 1920 - int((RB['x1'] - RB['x0']) * RB['sc']) - 20
    RB['Y'] = 176 + (int((LB['y1'] - LB['y0']) * LB['sc']) - int((RB['y1'] - RB['y0']) * RB['sc'])) // 2
    CB = dict(y0=c[0], y1=c[1], x0=0, x1=1080, sc=c[2], Y=70, mt=40, mb=40); CB['X'] = (1920 - int(1080 * CB['sc'])) // 2
    return LB, RB, CB


LB, RB, CB = _film_blocks()
HUD_BOX = [1600, 18, 1900, 110]
OVERLAY = {'subtitles', 'nav', 'follow_pill'}


def _map(b, B):
    return [B['X'] + (b[0] - B['x0']) * B['sc'], B['Y'] + (b[1] - B['y0']) * B['sc'], B['X'] + (b[2] - B['x0']) * B['sc'], B['Y'] + (b[3] - B['y0']) * B['sc']]


def _inside(b, B, m=0):
    """完全在块里且离各边大于羽化宽度 → 2；部分在或压在羽化边 → 1；不在 → 0（左右羽化 40px × 缩放后仍明显，按 m 判断）"""
    ix = min(b[2], B['x1']) - max(b[0], B['x0']); iy = min(b[3], B['y1']) - max(b[1], B['y0'])
    if ix <= 0 or iy <= 0: return 0
    if b[0] >= B['x0'] + m and b[2] <= B['x1'] - m and b[1] >= B['y0'] + B['mt'] * 0.6 and b[3] <= B['y1'] - B['mb'] * 0.6: return 2
    return 1


def landscape_report(frames, spans, out):
    ov, cut, dup, lost, hud, offv, icut = {}, {}, {}, {}, {}, {}, {}
    for f in frames:
        L = [r for r in f['r'] if r['k'] == 'L']
        wc = L[0]['wc'] if L else 0.0
        a_split = min(max(1 - 2 * wc, 0), 1); a_card = min(max(2 * wc - 1, 0), 1)
        ts = [r for r in f['r'] if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP_CALLERS - {'nav'}]
        mapped = []
        subs = [r for r in ts if kind(r['c']) == 'subtitles']
        if subs:                                           # 字幕：竖版 y 1450–1720 一带 → 横版底部居中
            x0s = min(r['b'][0] for r in subs) - 40; x1s = max(r['b'][2] for r in subs) + 40
            y0s = min(r['b'][1] for r in subs) - 20; y1s = max(r['b'][3] for r in subs) + 20
            X0 = (1920 - (x1s - x0s)) / 2; Y0 = 1040 - (y1s - y0s)
            for r in subs:
                b = r['b']; mapped.append((r, [X0 + b[0] - x0s, Y0 + b[1] - y0s, X0 + b[2] - x0s, Y0 + b[3] - y0s], r['a']))
        for r in ts:
            b, c = r['b'], kind(r['c'])
            if b[0] < 24 or b[2] > 1056: offv.setdefault((r['s'][:30], r['c']), []).append(f['t'])
            if c in OVERLAY:
                if c == 'nav': mapped.append((r, [30 + b[0] * 0.95, 38 + (b[1] - 150) * 0.95, 30 + b[2] * 0.95, 38 + (b[3] - 150) * 0.95], r['a']))
                continue
            shown = False
            if a_split > 0.3:
                il, ir = _inside(b, LB, 14), _inside(b, RB, 14)
                if il == 2: mapped.append((r, _map(b, LB), r['a'] * a_split)); shown = True
                if ir == 2: mapped.append((r, _map(b, RB), r['a'] * a_split)); shown = True
                if il == 2 and ir == 2: dup.setdefault((r['s'][:30], r['c']), []).append(f['t'])
                if il == 1 or ir == 1: cut.setdefault((r['s'][:30], r['c']), []).append(f['t'])     # 有一截落进某块（即使另一块里完整，也会在横版留下残片）
                if il == 0 and ir == 0: lost.setdefault((r['s'][:30], r['c']), []).append(f['t'])
            if a_card > 0.3:
                ic = _inside(b, CB, 14)
                if ic == 2: mapped.append((r, _map(b, CB), r['a'] * a_card)); shown = True
                elif ic == 1: cut.setdefault((r['s'][:30], r['c']), []).append(f['t'])
                else: lost.setdefault((r['s'][:30], r['c']), []).append(f['t'])
        if a_split > 0.3:
            for r in f['r']:
                if r['k'] == 'b' and r['a'] > 0.3 and kind(r['c']) not in SKIP_CALLERS | OVERLAY:
                    if _inside(r['b'], LB, 0) == 1 or _inside(r['b'], RB, 0) == 1:
                        cut.setdefault(('[框]', r['c']), []).append(f['t'])
        if a_split > 0.3:                                  # 画面（照片、视频窗）跨过切块边：横版里会被切成两截
            for r in f['r']:
                if r['k'] != 'i' or r['a'] < 0.3 or 'underlay' in r['c']: continue
                b = r['b']
                if b[2] - b[0] >= 1070 and b[3] - b[1] >= 1500: continue          # 全屏氛围底
                for B in (LB, RB):
                    if min(b[2], B['x1']) - max(b[0], B['x0']) <= 6: continue
                    for e in (B['y0'], B['y1']):
                        if b[1] < e - 8 and b[3] > e + 8 and min(b[3], B['y1']) - max(b[1], B['y0']) > 8:
                            icut.setdefault(('[画面]', r['c']), []).append(f['t'])
        for i in range(len(mapped)):
            ra, ba, aa = mapped[i]
            if aa > 0.3 and inter(ba, HUD_BOX, 0) > 0: hud.setdefault((ra['s'][:30], ra['c']), []).append(f['t'])
            for j in range(i + 1, len(mapped)):
                rb, bb, ab = mapped[j]
                if aa < 0.3 or ab < 0.3: continue
                if ra['s'] == rb['s'] and inter(ba, bb, 0) > 0.5 * min(area(ba), area(bb)): continue
                if inter(ba, bb) > 0.04 * min(area(ba), area(bb)):
                    ov.setdefault((ra['s'][:24], rb['s'][:24], ra['c'], rb['c']), []).append(f['t'])
    def dump(title, d, two=False):
        out.append('\n' + title)
        for k, v in sorted(d.items(), key=lambda kv: min(kv[1])):
            for a, b in spans(v):
                if two: out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」 × 「{k[1]}」   [{k[2]} | {k[3]}]')
                else: out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」   [{k[1]}]')
    dump('⑥ 横版：文字与文字重叠', ov, True)
    dump('⑦ 横版：文字被切块边缘截断或压在羽化边上', cut)
    dump('⑧ 横版：同一行字在左右两块各出现一次', dup)
    dump('⑨ 横版：文字不在任何一块里（横版里看不到）', lost)
    dump('⑩ 横版：文字压到右上角角标', hud)
    dump('⑪ 竖版：文字贴边或出界（离左右边 < 24px）', offv)
    dump('⑬ 横版：画面跨过切块边（被切成两截）', icut)


if __name__ == '__main__':
    sys.argv = [sys.argv[0], WORK] + sys.argv[2:]
    if sys.argv[2] == 'record': record(int(sys.argv[3]), int(sys.argv[4]))
    else: report()
