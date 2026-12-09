"""全片版式审查（不出图，原生横版与竖版各审一遍）：按每秒 4 帧运行渲染逻辑，记录每段文字、每张画面、每个标签框在屏幕上的外框，
自动找出：① 文字与文字重叠；② 文字压在照片上；③ 停留太短、读不完就消失的文字；④ 文字出界或贴边；
⑤ 文字压到右上角角标；⑥ 正文文字闯进出处行 / 字幕带；⑦ 标签框被文字压住、两个框互相压住；⑧ 字号过小；
⑨ 线条（图表曲线、坐标轴、连线）从文字中间穿过或贴着字走；⑩ 交叉淡化时文字给别的文字或图形让位的记录（核对没有镜头中途闪字）。
镜头交叉淡化的那 0.5 秒也照常抽样（透明度 > 0.3 的文字都算）。

ORIENT=h python3 src/audit.py WORK record 0 4     # 第 0 片（共 4 片）→ WORK/audit_h/rec_0.jsonl
ORIENT=h python3 src/audit.py WORK report         # 汇总 → WORK/audit_h/report.txt
（本期竖版保留原片，只审横版）
AUDIT_RANGE=548,578 ORIENT=h python3 src/audit.py WORK record 0 1   # 局部复审某段（替换旧记录里同一时段）
"""
import sys, os, json, inspect, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WORK = sys.argv[1]
HZ = os.environ.get('ORIENT') == 'h'
OUTD = os.path.join(WORK, 'audit_h' if HZ else 'audit_v'); os.makedirs(OUTD, exist_ok=True)
FPS_A = 4
W, H = (1920, 1080) if HZ else (1080, 1920)
HUD_BOX = [W - 330, 14, W - 14, 112]
SKIP = {'chapter_label', 'brand_title', 'gold_line_text'}          # 品牌字与章节标签有固定位置，单独看
OVERLAY = {'subtitles', 'source', 'follow_pill'}     # 关注胶囊条是刻意放在字幕带右端的品牌元素（字幕最宽 1300，给它留了位；与字幕的重叠仍由 ① 检查）


def caller():
    for fr in inspect.stack()[2:9]:
        fn = os.path.basename(fr.filename)
        if fn in ('engine.py', 'audit.py', 'contextlib.py'): continue
        return f'{fn}:{fr.function}:{fr.lineno}'
    return '?'


def record(part, nparts):
    import engine
    from engine import Canvas
    REC = []
    Canvas.REC = REC; Canvas.CALLER = caller
    orig_rrect = Canvas.rrect

    def rrect(self, x0, y0, x1, y1, r, col, a=1.0, *args, **kw):
        X0, Y0 = self.P(x0, y0); X1, Y1 = self.P(x1, y1)
        if a > 0.3 and (X1 - X0) * (Y1 - Y0) < 700 * 400:
            REC.append(dict(k='b', b=[round(X0), round(Y0), round(X1), round(Y1)], a=round(float(a), 3), c=caller()))
        return orig_rrect(self, x0, y0, x1, y1, r, col, a, *args, **kw)
    Canvas.rrect = rrect
    # 线条与折线（图表曲线、坐标轴、连线、删除线）：记录屏幕坐标，查“线从字中间穿过”；圆角框的描边不算
    orig_poly, orig_line = Canvas.poly, Canvas.line
    busy = [0]

    def rrect2(self, *a_, **kw):
        busy[0] += 1
        try: return rrect(self, *a_, **kw)
        finally: busy[0] -= 1
    Canvas.rrect = rrect2

    def rec_line(self, pts, a):
        if busy[0] or a <= 0.3 or len(pts) < 2: return
        s_, tx, ty = self.T
        P = np.asarray(pts, np.float64) * s_ + (tx, ty)
        seg = np.hypot(*np.diff(P, axis=0).T); keep = [0]
        acc = 0.0
        for i, d in enumerate(seg, 1):                  # 抽稀：相邻点至少隔 6 像素
            acc += d
            if acc >= 6 or i == len(P) - 1: keep.append(i); acc = 0.0
        REC.append(dict(k='l', p=np.round(P[keep]).astype(int).tolist(), a=round(float(a), 3), c=caller()))

    def poly(self, pts, col, a=1.0, th=2, closed=False):
        P = list(pts) + ([pts[0]] if closed and len(pts) else [])
        rec_line(self, P, a)
        return orig_poly(self, pts, col, a, th, closed)

    def line(self, p0, p1, col, a=1.0, th=2):
        rec_line(self, [p0, p1], a)
        return orig_line(self, p0, p1, col, a, th)
    Canvas.poly, Canvas.line = poly, line
    import film, common
    film.finish = lambda cv, i, **kw: None
    film.background = lambda t: np.zeros((H, W, 3), np.float32)          # 着色器不影响排版：审查时跳过
    common.sh = lambda name: (lambda **u: np.zeros((H, W, 4), np.float32))
    import fx
    fx._bs['B'] = lambda **u: np.zeros((H, W, 4), np.float32)          # 三维柱着色器同样跳过（柱顶数字照常记录）
    idx = list(range(0, film.NFRAMES, 30 // FPS_A))
    rng = os.environ.get('AUDIT_RANGE')                 # 局部复审：AUDIT_RANGE=548,578 只重录这段，替换旧记录里同一时段
    if rng:
        ra, rb = map(float, rng.split(','))
        idx = [i for i in idx if ra <= i / 30 <= rb]
        for p in os.listdir(OUTD):                      # 只清旧的整片记录；并行的各片局部记录（rec_r*）互不相碰
            if p.startswith('rec_') and p.endswith('.jsonl') and not p.startswith('rec_r'):
                keep = [ln for ln in open(os.path.join(OUTD, p)) if not ra <= json.loads(ln)['t'] <= rb]
                open(os.path.join(OUTD, p), 'w').writelines(keep)
    tag = f'r{int(ra)}_{int(rb)}_' if rng else ''          # 局部记录按时段命名，依次复审几段时互不覆盖
    out = open(os.path.join(OUTD, f'rec_{tag}{part}.jsonl'), 'w')
    for i in idx[part::nparts]:
        REC.clear()
        try: film.render(i)
        except Exception as e: REC.append(dict(k='err', s=repr(e)))
        out.write(json.dumps(dict(t=round(i / 30, 3), r=list(REC)), ensure_ascii=False) + '\n'); out.flush()


def inter(a, b, pad=2):
    x0, y0 = max(a[0], b[0]) - pad, max(a[1], b[1]) - pad
    x1, y1 = min(a[2], b[2]) + pad, min(a[3], b[3]) + pad
    return max(0, x1 - x0) * max(0, y1 - y0)


def area(b): return max(1, (b[2] - b[0]) * (b[3] - b[1]))
def kind(c): return c.split(':')[1] if c.count(':') >= 2 else c
def within(t, b, pad=4): return t[0] >= b[0] - pad and t[1] >= b[1] - pad and t[2] <= b[2] + pad and t[3] <= b[3] + pad


def spans(ts_, step=1 / FPS_A + 1e-3):
    ts_ = sorted(set(ts_)); res = []; s = p = ts_[0]
    for x in ts_[1:]:
        if x - p > step * 1.5: res.append((s, p)); s = x
        p = x
    res.append((s, p)); return res


def report():
    import glob
    frames = []
    for p in glob.glob(os.path.join(OUTD, 'rec_*.jsonl')):
        for ln in open(p): frames.append(json.loads(ln))
    frames.sort(key=lambda f: f['t'])
    D = {k: {} for k in 'ov img out hud band box small line'.split()}
    band_y = 900 if HZ else 1378                  # 出处行与字幕带的上沿
    vis = {}; SAMPLE = {}
    for f in frames:
        ts = [r for r in f['r'] if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP]
        ims = [r for r in f['r'] if r['k'] == 'i' and r['a'] > 0.3 and kind(r['c']) not in ('quote_card', '_quote_card')]
        bs = [r for r in f['r'] if r['k'] == 'b' and r['a'] > 0.3 and kind(r['c']) not in SKIP]
        ls = [r for r in f['r'] if r['k'] == 'l']
        for A in ts:                                    # 线从文字中间穿过或贴着字走（文字外框外扩 4 像素，再把线按 2 像素加密）
            if kind(A['c']) in OVERLAY: continue
            x0, y0, x1, y1 = A['b'][0] - 4, A['b'][1] - 4, A['b'][2] + 4, A['b'][3] + 4
            if x1 <= x0 or y1 <= y0: continue
            for L in ls:
                P = np.asarray(L['p'], float)
                if P[:, 0].max() < x0 or P[:, 0].min() > x1 or P[:, 1].max() < y0 or P[:, 1].min() > y1: continue
                d = np.diff(P, axis=0); n = np.maximum(1, (np.hypot(d[:, 0], d[:, 1]) / 2).astype(int))
                Q = np.concatenate([P[i] + d[i] * np.linspace(0, 1, n[i], endpoint=False)[:, None] for i in range(len(d))] + [P[-1:]])
                inside = (Q[:, 0] > x0) & (Q[:, 0] < x1) & (Q[:, 1] > y0) & (Q[:, 1] < y1)
                if inside.sum() >= 4:
                    D['line'].setdefault((A['s'][:30], A['c'], L['c']), []).append(f['t'])
        for i in range(len(ts)):
            A = ts[i]
            for j in range(i + 1, len(ts)):
                B = ts[j]
                if A['s'] == B['s'] and inter(A['b'], B['b'], 0) > 0.5 * min(area(A['b']), area(B['b'])): continue
                ox = min(A['b'][2], B['b'][2]) - max(A['b'][0], B['b'][0]); oy = min(A['b'][3], B['b'][3]) - max(A['b'][1], B['b'][1])
                if inter(A['b'], B['b']) > 0.04 * min(area(A['b']), area(B['b'])) or (ox >= 3 and oy >= 6):   # 小比例但实打实的压字也算
                    D['ov'].setdefault((A['s'][:24], B['s'][:24], A['c'], B['c']), []).append(f['t'])
            b = A['b']; kA = kind(A['c'])
            if b[0] < 24 or b[2] > W - 24 or b[1] < 10 or b[3] > H - 8:
                D['out'].setdefault((A['s'][:30], A['c']), []).append(f['t'])
            if inter(b, HUD_BOX, 0) > 0: D['hud'].setdefault((A['s'][:30], A['c']), []).append(f['t'])
            if kA not in OVERLAY and b[3] > band_y and kA not in ('shot_end',):
                D['band'].setdefault((A['s'][:30], A['c']), []).append(f['t'])
            if A['sz'] < (17 if HZ else 18): D['small'].setdefault((A['s'][:30], A['c'], A['sz']), []).append(f['t'])
            if kA not in OVERLAY:
                for I in ims:
                    if inter(b, I['b'], -6) > 0.3 * area(b) and kind(I['c']) != kA:
                        D['img'].setdefault((A['s'][:30], A['c'], I['c']), []).append(f['t'])
            for B in bs:
                if within(b, B['b']) or within(B['b'], b): continue
                if inter(b, B['b'], 0) > 0.08 * area(b):
                    D['box'].setdefault((A['s'][:24], '[框]', A['c'], B['c']), []).append(f['t'])
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                A, B = bs[i], bs[j]
                if within(A['b'], B['b']) or within(B['b'], A['b']): continue
                if inter(A['b'], B['b'], 0) > 0.04 * min(area(A['b']), area(B['b'])):
                    D['box'].setdefault(('[框]', '[框]', A['c'], B['c']), []).append(f['t'])
        seen = set()
        for r in f['r']:
            if r['k'] != 't' or r['a'] < 0.55 or r['sz'] < 22: continue
            if kind(r['c']) in SKIP | OVERLAY | {'_quote_card', 'quote_card'}: continue
            key = (r['s'], r['c']) if not any(ch.isdigit() for ch in r['s']) else ('#' + re.sub(r'[\d][\d,.]*', '#', r['s']), r['c'])   # 滚动数字按调用处 + 去掉数字后的文案合并
            if key in seen: continue
            seen.add(key); vis.setdefault(key, []).append(f['t'])
            if key[0].startswith('#'): SAMPLE[key] = r['s']
    out = []
    def dump(title, d, two=False):
        out.append('\n' + title)
        for k, v in sorted(d.items(), key=lambda kv: min(kv[1])):
            for a, b in spans(v):
                if two: out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」 × 「{k[1]}」   [{k[2]} | {k[3]}]')
                else: out.append(f'  {a:7.2f}–{b:7.2f}s  「{k[0]}」   {list(k[1:])}')
    out.append(f'{"横版 1920×1080" if HZ else "竖版 1080×1920"} · 抽样 {len(frames)} 帧（每秒 {FPS_A} 帧）')
    dump('① 文字与文字重叠（透明度都 > 0.3）', D['ov'], True)
    dump('② 文字压在照片上', D['img'])
    rows = []
    byc = {}
    for (s, c), v in vis.items(): byc.setdefault(c, []).append((s, v))

    def typing(s, c, a):
        """逐字键入的中间状态（同一处稍后出现以它开头的更长文字）：只审最终打完的那一句"""
        return not s.startswith('#') and any(s2 != s and s2.startswith(s) and any(0 <= x - a <= 3 for x in v2) for s2, v2 in byc[c])
    for (s, c), v in vis.items():
        if s.startswith('#'): s = SAMPLE.get((s, c), s)
        n = sum(1 for ch in s if ch.strip())
        need = min(0.9 + 0.11 * n if any('一' <= ch <= '鿿' for ch in s) else 0.9 + 0.035 * n, 3.2)
        for a, b in spans(v):
            d = b - a + 1 / FPS_A
            if d < need and not typing(s, c, a): rows.append((a, d, need, s, c))
    out.append('\n③ 停留太短的文字（完全可见的时长 < 读完所需）')
    for a, d, need, s, c in sorted(rows): out.append(f'  {a:7.2f}s  可见 {d:4.2f}s < 需 {need:4.2f}s  「{s[:30]}」  [{c}]')
    dump('④ 文字出界或贴边', D['out'])
    dump('⑤ 文字压到右上角角标', D['hud'])
    dump('⑥ 正文文字闯进出处行 / 字幕带', D['band'])
    dump('⑦ 标签框被文字压住 / 两个框互相压住', D['box'], True)
    dump('⑧ 字号过小', D['small'])
    dump('⑨ 线条从文字中间穿过（图表曲线、坐标轴、连线）', D['line'])
    dd = {}
    for f in frames:
        for r in f['r']:
            if r['k'] == 'd': dd.setdefault(r['s'][:30], []).append(f['t'])
    out.append('\n⑩ 交叉淡化让位（本应完全可见的文字被压暗到 < 0.9；逐条确认都发生在镜头交接处）')
    for s_, v in sorted(dd.items(), key=lambda kv: min(kv[1])):
        for a_, b_ in spans(v): out.append(f'  {a_:7.2f}–{b_:7.2f}s  「{s_}」')
    errs = [(f['t'], r['s']) for f in frames for r in f['r'] if r['k'] == 'err']
    if errs: out.append('\n错误：' + repr(errs[:5]))
    open(os.path.join(OUTD, 'report.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    sys.argv = [sys.argv[0], WORK] + sys.argv[2:]
    if sys.argv[2] == 'record': record(int(sys.argv[3]), int(sys.argv[4]))
    else: report()
