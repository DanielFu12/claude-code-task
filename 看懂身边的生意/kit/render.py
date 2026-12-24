"""逐帧渲染：素材层 → 信息图层 → 包装层（章节牌、来源小字、字幕）→ 右上角标 brand.Hud → 片尾 BrandEnding。

沿用仓库现有管线的做法（不开心视频/src/video.py）：float32 帧逐帧合成，每帧 Hud().draw(frame, t)，
分块多进程喂给 ffmpeg（libx264），再按顺序拼接。分镜数据在 <集目录>/storyboard.py 的 build(T, F)。

python3 kit/render.py EP stills OUTDIR 3.5 12 40 …   # 抽帧（PNG，含角标）
python3 kit/render.py EP chunks 4                    # 全片 → EP/work/video.mp4（无音轨）+ work/audit/boxes_*.json
"""
import glob, importlib.util, json, os, subprocess, sys, time
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import W, H, FPS, XFADE, cl, eo
from canvas import Canvas
from chrome import ChapterTag, ChapterBar, Subtitle, SourceLabel, split_cues
from media import Footage
from voice import TL
from ending import BrandEnding
from brand import Hud

XF = 0.3     # 镜头之间叠化（不掉黑）


def load_storyboard(ep):
    spec = importlib.util.spec_from_file_location('storyboard', os.path.join(ep, 'storyboard.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def make_cues(T):
    cues = []
    for l in T.d['lines']:
        parts = split_cues(l['text'])
        seg = []
        for j, (s, k) in enumerate(parts):
            t0 = l['ct'][k]
            t1 = l['ct'][parts[j + 1][1]] if j + 1 < len(parts) else l['end']
            seg.append([s, t0, t1])
        i = 0                                  # 说得太快、不到 0.8 秒的分句，并到同一句的相邻分句（合并后不超过 24 字）
        while i < len(seg):
            s, t0, t1 = seg[i]
            if t1 - t0 < 0.9 and len(seg) > 1:              # 0.9：下一条出现前还要提前 0.1 秒收掉
                L = lambda x: len(x.replace('　', ''))
                nxt = i + 1 < len(seg) and L(s) + L(seg[i + 1][0]) <= 24
                prv = i > 0 and L(s) + L(seg[i - 1][0]) <= 24
                if nxt and (not prv or L(seg[i + 1][0]) <= L(seg[i - 1][0])):
                    seg[i + 1] = [s + '　' + seg[i + 1][0], t0, seg[i + 1][2]]; del seg[i]; continue
                if prv:
                    seg[i - 1] = [seg[i - 1][0] + '　' + s, seg[i - 1][1], t1]; del seg[i]; continue
            i += 1
        cues += seg
    for a, b in zip(cues, cues[1:]):          # 每条至少 0.6 秒；停顿里最多多留 0.4 秒；下一条出现前 0.1 秒收掉
        a[2] = min(max(a[2], a[1] + 0.6) + 0.4, b[1] - 0.1)
    if cues: cues[-1][2] += 0.4
    return [tuple(c) for c in cues]


class Film:
    def __init__(self, ep):
        self.ep = ep
        self.T = TL(ep); self.F = Footage(ep)
        sb = load_storyboard(ep)
        self.plan = sb.build(self.T, self.F)
        self.shots = self.plan['shots']; self.end = self.plan['end']
        self.overlays = self.plan.get('overlays', [])      # 跨镜头的组件（如说到价格后跨两个镜头留着的价格牌），必须自带 out
        for c in self.overlays: assert c.out is not None, '跨镜头组件必须写 out'
        if self.plan.get('hold'): self._hold(self.plan['hold'])
        self._bg()
        self.dur = self.end + BrandEnding.DUR
        for i, s in enumerate(self.shots):
            prev_has = i > 0 and bool(self.shots[i - 1].get('comps'))
            for c in s.get('comps', []):
                if c.out is None and i + 1 < len(self.shots): c.out = s['t1'] - XFADE
                # 先出后入：上一镜有组件时（它们在上一镜 t1 前淡完），本镜组件不早于本镜起点入场，避免两套字叠在一起
                if prev_has and getattr(c, 't_in', None) is not None and c.t_in < s['t0']: c.t_in = s['t0']
            assert s['kind'] in ('footage', 'infographic', 'title'), f"镜头 {i} 类型只能是 footage / infographic / title：{s['kind']}"
            if s['kind'] == 'footage':
                assert s.get('label'), f'素材镜头 {i} 缺来源标注'
                assert self.F.meta[s['clip']].get('use') != 'blur_only', f"素材 {s['clip']} 只许作虚化底（media.json use=blur_only），镜头 {i} 不能清晰使用"
                s['_label'] = SourceLabel(s['label'])
        self.tag = (ChapterBar if self.plan.get('chapter_bar') else ChapterTag)(self.plan['chapters'], t_end=self.end - XFADE)
        self.sub = Subtitle(make_cues(self.T))
        self.hud = Hud()
        self.ending = None
        self.slow = [(i, s['clip'], s.get('speed', 1.0)) for i, s in enumerate(self.shots)
                     if s['kind'] == 'footage' and s.get('speed', 1.0) < 0.62]      # 虚化底放慢看不出来，不算慢镜头
        self.overrun = set()

    # ------------------------------------------------ 素材层
    def weight(self, i, t):
        s = self.shots[i]
        a = 1.0 if i == 0 else cl((t - (s['t0'] - XF / 2)) / XF)
        b = 1.0 if i == len(self.shots) - 1 else cl(((s['t1'] + XF / 2) - t) / XF)
        return min(a, b)

    def base(self, s, t):
        sec = s.get('at', 0.0) + (t - s['t0']) * s.get('speed', 1.0)
        L = self.F.length(s['clip']) - 1 / FPS
        if s['kind'] != 'footage':                                 # 虚化底：_bg() 已把速度配好，不会走过头
            sec = min(sec, L)
        elif sec > L:
            self.overrun.add(self.shots.index(s)); sec = L          # 实拍不够长：停在最后一帧（audit 报错）
        img = self.F.frame(s['clip'], sec) if s['kind'] == 'footage' else self.F.frame_smooth(s['clip'], sec)
        if s['kind'] != 'footage': img = Footage.blur_dark(img, s.get('dark', 0.5))
        return img

    def _hold(self, hold):
        """结论至少停留 hold 秒（S01E02 起，分镜 plan['hold'] 开启）：镜头里最后入场的组件离切点太近时，把切点往后推进下一句，
        让它看得清；不推章节起点（换章与换曲对齐），推后的下一镜至少留 1.5 秒，素材不够长就推到素材用完为止。"""
        starts = {round(ch['t0'], 2) for ch in self.plan['chapters']}
        for i in range(len(self.shots) - 1):
            s, n = self.shots[i], self.shots[i + 1]
            if abs(s['t1'] - n['t0']) > 1e-6 or round(n['t0'], 2) in starts: continue
            tins = [c.t_in for c in s.get('comps', []) if getattr(c, 't_in', None) is not None and c.out is None]
            if not tins: continue
            need = max(tins) + hold + XFADE
            hr = self.plan.get('hold_rows')                      # 逐行出现的图表：最后一行也至少停 hold_rows 秒（S01E07 起，分镜里写了才生效）
            if hr: need = max([need] + [c.last() + hr + XFADE for c in s['comps'] if getattr(c, 't_in', None) is not None and c.out is None])
            if need <= s['t1']: continue
            room = self.F.length(s['clip']) - s.get('at', 0.0) - 0.2 if s['kind'] == 'footage' else 1e9   # 虚化底停在末帧看不出来
            new = min(need, n['t1'] - 1.5, s['t0'] + room / s.get('speed', 1.0))
            if new > s['t1']:
                s['_held'] = round(new - s['t1'], 2); s['t1'] = n['t0'] = new

    def _bg(self):
        """信息图 / 标题镜头的虚化底（S01E02 起）：
        ① 连着几镜用同一段素材（或紧接在同一素材的实拍之后）时，接着上一镜往下走，不跳回去；
        ② 素材不够这几镜用时整体放慢走完，不在素材末尾掉头往回播。
        原先的做法是往返播放、每镜各自从 at 起：照片推镜走到头会停住再往回拉，同一张照片连用时切点处画面跳一下，
        S01E02 07:30 两张引语卡之间看得出卡顿。"""
        sh = self.shots; i = 0
        touch = lambda a, b: abs(a['t1'] - b['t0']) < 1e-6
        while i < len(sh):
            s = sh[i]
            if s['kind'] == 'footage': i += 1; continue
            j = i
            while j + 1 < len(sh) and sh[j + 1]['kind'] != 'footage' and sh[j + 1]['clip'] == s['clip'] and touch(sh[j], sh[j + 1]): j += 1
            L = self.F.length(s['clip']) - 1 / FPS
            at = s.get('at', 0.0)
            if i > 0 and sh[i - 1]['clip'] == s['clip'] and touch(sh[i - 1], s):
                p = sh[i - 1]; at = min(L, p.get('at', 0.0) + (p['t1'] - p['t0']) * p.get('speed', 1.0))
            span = sh[j]['t1'] + XFADE - s['t0']
            sp = min(1.0, max(0.0, L - at) / span)
            for k in range(i, j + 1):
                sh[k]['at'] = at + (sh[k]['t0'] - s['t0']) * sp; sh[k]['speed'] = sp
            i = j + 1

    def compose(self, t, hud=True):
        if t >= self.end:
            if self.ending is None:
                self.ending = BrandEnding(self.compose(self.end - 1 / FPS, hud=False)[0], self.end)
            fr = self.ending.render(t)
            cv = Canvas(fr, t)
            if hud: self.hud.draw(fr, t, self.ending.hud_alpha(t))
            return fr, cv
        act = [(i, self.weight(i, t)) for i, s in enumerate(self.shots) if s['t0'] - XF / 2 <= t < s['t1'] + XF / 2]
        act = [(i, w) for i, w in act if w > 0]
        fr = np.zeros((H, W, 3), np.float32); tot = sum(w for _, w in act) or 1
        for i, w in act: fr += self.base(self.shots[i], t) * (w / tot)
        cv = Canvas(fr, t)
        for i, w in act:                                         # 信息图层
            for c in self.shots[i].get('comps', []): c.draw(cv, t)
        for c in self.overlays: c.draw(cv, t)
        for i, w in act:                                         # 来源小字
            s = self.shots[i]
            if '_label' in s: s['_label'].draw(cv, t, w)
        self.tag.draw(cv, t)
        self.sub.draw(cv, t)
        if hud:                                                   # 亮画面上角标底下垫一层柔和暗角（与章节牌同款），越亮越深；暗画面不加（S01E06 起）
            h = self.hud; x0, y0, x1, y1 = h.x0, h.y0, h.x0 + h.w, h.y0 + h.h
            k = float(np.clip((fr[y0:y1:4, x0:x1:4].mean() - 0.14) / 0.26, 0, 1))
            if k > 0.01: cv.shadow(x0 - 6, y0 - 26, x1 + 60, y1 + 4, a=0.58 * k, sigma=26, dy=0)
        if t < 0.4: fr *= eo(t / 0.4)
        if hud: self.hud.draw(fr, t)
        return fr, cv


def to8(fr):
    return (np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8)


def stills(ep, out, ts):
    f = Film(ep); os.makedirs(out, exist_ok=True)
    for tt in ts:
        fr, _ = f.compose(float(tt))
        cv2.imwrite(os.path.join(out, 'f_%07.2f.png' % float(tt)), to8(fr)[..., ::-1])


def chunk(ep, f0, f1, out, boxes_out):
    f = Film(ep); boxes = []
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        t = i / FPS
        fr, cv = f.compose(t)
        if i % (FPS // 4) == 0 and t < f.end: boxes.append([round(t, 3), [list(b[:6]) for b in cv.boxes]])
        p.stdin.write(to8(fr).tobytes())
    p.stdin.close(); p.wait()
    json.dump(boxes, open(boxes_out, 'w'), ensure_ascii=False)


def draft(ep, out, step, a, b):
    """快速审片：a–b 秒每 step 秒合成一帧，缩到 480×270 存 jpg，并写出机检用的文字框采样（不编码视频，全片几分钟就能看完，S01E07 起）"""
    f = Film(ep); os.makedirs(out, exist_ok=True); boxes = []; k = int(round(a / step))
    while k * step < min(b, f.dur) - 1e-6:
        t = k * step; fr, cv = f.compose(t)
        if t < f.end: boxes.append([round(t, 3), [list(x[:6]) for x in cv.boxes]])
        im = cv2.resize(to8(fr)[..., ::-1], (480, 270), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(out, 'd_%07.2f.jpg' % t), im, [cv2.IMWRITE_JPEG_QUALITY, 88]); k += 1
    json.dump(boxes, open(os.path.join(out, 'boxes_%d.json' % int(a)), 'w'), ensure_ascii=False)


def chunks(ep, n):
    f = Film(ep); N = int(round(f.dur * FPS))
    work = os.path.join(ep, 'work'); os.makedirs(os.path.join(work, 'segs'), exist_ok=True); os.makedirs(os.path.join(work, 'audit'), exist_ok=True)
    step = (N + n - 1) // n; ps = []; segs = []
    for k in range(n):
        seg = os.path.join(work, 'segs', f'seg{k}.mp4'); segs.append(seg)
        ps.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), ep, '_chunk', str(k * step), str(min(N, (k + 1) * step)), seg,
                                    os.path.join(work, 'audit', f'boxes_{k}.json')], env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')))
    for p in ps:
        if p.wait() != 0: raise SystemExit('chunk failed')
    lst = os.path.join(work, 'segs', 'list.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(work, 'video.mp4')], check=True)
    json.dump(dict(dur=f.dur, end=f.end, frames=N), open(os.path.join(work, 'render.json'), 'w'))
    print('video', os.path.join(work, 'video.mp4'), round(f.dur, 2), 's')


SEG = 30          # 秒：分段渲染的段长


def segs(ep, n, only=None):
    """按 30 秒一段渲染，n 个进程同时跑；段文件留在 work/segs/。
    only = 时刻列表时，只重渲这些时刻所在的段，其余沿用上次的段文件（改几处画面不必整片重来，S01E07 起）。"""
    f = Film(ep); N = int(round(f.dur * FPS)); step = SEG * FPS
    work = os.path.join(ep, 'work'); os.makedirs(os.path.join(work, 'segs'), exist_ok=True); os.makedirs(os.path.join(work, 'audit'), exist_ok=True)
    K = (N + step - 1) // step
    seg = lambda k: os.path.join(work, 'segs', f's{k:03d}.mp4')
    box = lambda k: os.path.join(work, 'audit', f'boxes_{k}.json')
    old = json.load(open(os.path.join(work, 'render.json')))['frames'] if os.path.exists(os.path.join(work, 'render.json')) else None
    if only is not None and old != N: raise SystemExit(f'总帧数变了（{old} → {N}），后面的画面都会移位，要整片重渲')
    hit = set()
    for t in only or []:                                          # 镜头可能跨过分段边界：把 t 所在镜头（连同转场）碰到的段都重渲
        for sh in [s for s in f.plan['shots'] if s['t0'] - 0.5 <= t <= s['t1'] + 0.5] or [dict(t0=t, t1=t)]:
            hit |= set(range(max(0, int((sh['t0'] - 0.5) * FPS) // step), min(K - 1, int((sh['t1'] + 0.5) * FPS) // step) + 1)) if sh['t0'] <= t < sh['t1'] else {int(t * FPS) // step}
    todo = [k for k in range(K) if only is None or not os.path.exists(seg(k)) or k in hit]
    if only is None:                                              # 整片重渲：清掉上次的文字框采样，免得机检读到旧的
        for b in glob.glob(os.path.join(work, 'audit', 'boxes_*.json')): os.remove(b)
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); run = {}
    q = list(todo)
    while q or run:
        while q and len(run) < n:
            k = q.pop(0)
            run[k] = subprocess.Popen([sys.executable, os.path.abspath(__file__), ep, '_chunk', str(k * step), str(min(N, (k + 1) * step)), seg(k), box(k)], env=env)
        k = next((k for k, p in run.items() if p.poll() is not None), None)
        if k is None: time.sleep(0.5); continue
        if run.pop(k).returncode != 0:
            for p in run.values(): p.terminate()
            raise SystemExit(f'seg {k} failed')
        print('seg', k, 'ok', flush=True)
    lst = os.path.join(work, 'segs', 'list.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(seg(k))}'\n" for k in range(K)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(work, 'video.mp4')], check=True)
    json.dump(dict(dur=f.dur, end=f.end, frames=N), open(os.path.join(work, 'render.json'), 'w'))
    print('video', os.path.join(work, 'video.mp4'), round(f.dur, 2), 's', f'重渲 {len(todo)}/{K} 段')


if __name__ == '__main__':
    ep, mode = sys.argv[1], sys.argv[2]
    if mode == 'stills': stills(ep, sys.argv[3], sys.argv[4:])
    elif mode == 'chunks': chunks(ep, int(sys.argv[3]))
    elif mode == 'segs': segs(ep, int(sys.argv[3]), [float(x) for x in sys.argv[4:]] or None)      # segs 4 [时刻…]：给时刻就只重渲那几段
    elif mode == 'draft': draft(ep, sys.argv[3], *map(float, sys.argv[4:7]))      # draft OUTDIR 0.25 0 60
    elif mode == '_chunk': chunk(ep, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6])
