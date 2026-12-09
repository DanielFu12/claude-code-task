"""全片版式审查（不出图，原生横版与竖版各审一遍）：按每秒 4 帧运行渲染逻辑，记录每段文字、每张画面、每个标签框在屏幕上的外框，
自动找出：① 文字与文字重叠；② 文字压在照片上；③ 停留太短、读不完就消失的文字；④ 文字出界或贴边；
⑤ 文字压到右上角角标；⑥ 正文文字闯进出处行 / 字幕带；⑦ 标签框被文字压住、两个框互相压住；⑧ 字号过小；
⑨ 线条（图表曲线、坐标轴、连线）从文字中间穿过或贴着字走；⑩ 交叉淡化时文字给别的文字或图形让位的记录（核对没有镜头中途闪字）。
镜头交叉淡化的那 0.5 秒也照常抽样（透明度 > 0.3 的文字都算）。

ORIENT=h python3 src/audit.py WORK record 0 4     # 第 0 片（共 4 片）→ WORK/audit_h/rec_0.jsonl
ORIENT=h python3 src/audit.py WORK report         # 汇总 → WORK/audit_h/report.txt（竖版不设 ORIENT，目录 audit_v）
"""
import sys, os, json, inspect
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WORK = sys.argv[1]
HZ = os.environ.get('ORIENT') == 'h'
OUTD = os.path.join(WORK, 'audit_h' if HZ else 'audit_v'); os.makedirs(OUTD, exist_ok=True)
FPS_A = 4
W, H = (1920, 1080) if HZ else (1080, 1920)
HUD_BOX = [W - 330, 14, W - 14, 112] if HZ else [W - 330, 72, W - 14, 170]
SKIP = {'chapter_label', 'brand_title', 'gold_line_text'}          # 品牌字与章节标签有固定位置，单独看
OVERLAY = {'subtitles', '_source_draw', 'follow_pill'}
ART = {'hotdog'}                      # 示意插画（热狗与汽水）：内部色块互相叠是画法，不是标签框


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
        if a > 0.004 and (X1 - X0) * (Y1 - Y0) < 1000 * 450: a = a * engine._xf_block_gate(self.t)     # 记录让位后的透明度（与引擎一致）
        c_ = caller()
        if a > 0.3 and (X1 - X0) * (Y1 - Y0) < 1000 * 450 and not any(f':{f_}:' in c_ for f_ in ART):   # 示意插画的色块不是标签框
            REC.append(dict(k='b', b=[round(X0), round(Y0), round(X1), round(Y1)], a=round(float(a), 3), c=c_))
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
        a = a * engine._xf_block_gate(self.t)
        if a <= 0.3: return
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
    idx = list(range(0, film.NFRAMES, 30 // FPS_A))
    fn = os.path.join(OUTD, f'rec_{part}.jsonl')
    done = set()
    if os.environ.get('RESUME') and os.path.exists(fn):        # RESUME=1：接着上次中断处记录（进程被内存回收时用）
        done = {round(json.loads(l)['t'] * 30) for l in open(fn) if l.strip()}
    if os.environ.get('RANGE') and os.path.exists(fn):         # RANGE=a-b（秒）：只重审这一段，其余记录保留
        r0, r1 = (float(x) for x in os.environ['RANGE'].split('-'))
        keep = [l for l in open(fn) if l.strip() and not (r0 <= json.loads(l)['t'] <= r1)]
        open(fn, 'w').write(''.join(keep))
        done = {i for i in idx if not (r0 <= i / 30 <= r1)}
    out = open(fn, 'a' if done else 'w')
    for i in idx[part::nparts]:
        if i in done: continue
        try:
            if i > 0: film.render(i - 1)            # 先渲上一帧（镜头包络与背景登记），记录只取本帧
            REC.clear()
            film.render(i)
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
    band_y = 745 if HZ else 1440                  # 出处行与字幕带的上沿（本期：横版出处行 y≈768，竖版 y≈1462）
    vis = {}; SAMPLE = {}
    for f in frames:
        ts = [r for r in f['r'] if r['k'] == 't' and r['a'] > 0.3 and kind(r['c']) not in SKIP]
        ims = [r for r in f['r'] if r['k'] == 'i' and r['a'] > 0.3 and kind(r['c']) not in ('quote_card', '_quote_card', 'underlay')]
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
            key = (r['s'], r['c']) if not any(ch.isdigit() for ch in r['s']) else ('#' + r['c'], r['c'])   # 滚动数字按调用处合并
            if key in seen: continue
            seen.add(key); vis.setdefault(key, []).append(f['t'])
            if key[0].startswith('#'): SAMPLE[r['c']] = r['s']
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
    for (s, c), v in vis.items():
        if s.startswith('#'): s = SAMPLE.get(c, s)
        n = sum(1 for ch in s if ch.strip())
        need = min(0.9 + 0.11 * n if any('一' <= ch <= '鿿' for ch in s) else 0.9 + 0.035 * n, 3.2)
        for a, b in spans(v):
            d = b - a + 1 / FPS_A
            if d < need: rows.append((a, d, need, s, c))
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
    # ⑪ 字体缺字（显示成方框“豆腐块”）：逐字查所用字体的字符表
    from fontTools.ttLib import TTFont
    import engine
    cmaps, miss = {}, {}
    for f in frames:
        for r in f['r']:
            if r['k'] != 't' or 'f' not in r: continue
            fn = r['f']
            if fn not in cmaps: cmaps[fn] = set(TTFont(engine.FONTS[fn], fontNumber=0).getBestCmap())
            fb = getattr(engine, 'LATIN_FB', {}).get(fn)          # engine.text_mask 对 CJK 字符按字回退到 fb 字体
            if fb and fb not in cmaps: cmaps[fb] = set(TTFont(engine.FONTS[fb], fontNumber=0).getBestCmap())
            bad = sorted({ch for ch in r['s'] if ch.strip() and ord(ch) not in cmaps[fn] and ch not in '\u200b'
                          and not (fb and ord(ch) > 0x2E7F and ord(ch) in cmaps[fb])})
            if bad: miss.setdefault((r['s'][:30], fn, ''.join(bad), r.get('c', '?')), []).append(f['t'])
    out.append('\n⑪ 字体缺字（会显示成方框）')
    for k, v in sorted(miss.items(), key=lambda kv: min(kv[1])):
        out.append(f'  {min(v):7.2f}s  「{k[0]}」 字体 {k[1]} 缺「{k[2]}」  [{k[3]}]')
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
