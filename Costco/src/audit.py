"""全片版式审查（竖版、横版各跑一遍）。
① 文字压文字 ② 停留太短读不完 ③ 出界 ④ 压角标 ⑤ 闯进字幕带 / 出处行 ⑥ 字太小 ⑦ 线从字中间穿过 ⑧ 文字与底图对比不足（真渲染后量底图亮度）
python3 src/audit.py WORK record            # 只排版、不出图，全片每秒 8 次，十几秒跑完，直接写 WORK/audit_v|h/report.txt
python3 src/audit.py WORK contrast i n      # 真渲染，每秒 1 帧，量每段文字底下的画面亮度（分 n 片并行）
"""
import sys, os, json, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film, kit
from kit import *
OUT = f'work/audit_{"h" if HZ else "v"}'; os.makedirs(OUT, exist_ok=True)
HUDB = [W - 330, 14, W - 14, 112] if HZ else [W - 330, 72, W - 14, 170]; FA = 8
def hit(a, b, p=0): return min(a[2], b[2]) - max(a[0], b[0]) > p and min(a[3], b[3]) - max(a[1], b[1]) > p
def seg_in(p, q, b):
    n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 4)); u = np.linspace(0, 1, n); x = p[0] + (q[0] - p[0]) * u; y = p[1] + (q[1] - p[1]) * u
    return bool(((x > b[0] - 3) & (x < b[2] + 3) & (y > b[1] - 1) & (y < b[3] + 1)).any())
def record():
    Canvas.REC = REC = []; D = {}; VIS = {}
    def note(k, key, t): D.setdefault(k, {}).setdefault(key, []).append(t)
    for i in range(0, int(kit.TOTAL * FA)):
        t = i / FA; REC.clear(); film.compose(Canvas(None), t); T = [r for r in REC if r['k'] == 't' and r['a'] > .3 and r['s'].strip() and r['s'] != '“']; L = [r for r in REC if r['k'] == 'l' and r['a'] > .3]
        for j, a in enumerate(T):
            b = a['b']; key = (a['s'], a['c']); VIS.setdefault(key, []).append((t, a['a'], a['sz']))
            for c in T[j + 1:]:
                if hit(b, c['b'], 2): note('① 文字压文字', (a['s'], c['s']), t)
            if b[0] < 40 or b[2] > W - 36 or b[1] < 20 or b[3] > H - 12: note('③ 出界或贴边', (a['s'], str(b)), t)
            if hit(b, HUDB): note('④ 压角标', (a['s'], a['c']), t)
            if a['c'].startswith('ov:') and b[3] > (948 if HZ else 1475): note('⑤ 闯进字幕带', (a['s'], str(b)), t)
            if a['sz'] < (22 if HZ else 26): note('⑥ 字太小', (a['s'], str(a['sz'])), t)
            for l in L:
                if any(seg_in(p, q, b) for p, q in zip(l['p'], l['p'][1:])): note('⑦ 线穿字', (a['s'], l['c']), t)
    for (s, c), v in VIS.items():
        if c in ('chap', 'cap', 'src', 'sot') or re.search(r'^[约$\d,.\s%–−]+$', s): continue
        d = sum(1 for x in v if x[1] > .55) / FA; n = len(re.sub(r'[\s，。、：；“”]', '', s)); need = min(.7 + (.045 if s.isascii() else .10) * n, 3.0) if c != 'sub' else .0
        if d < need: note('② 停留太短', (s, f'{d:.1f}s < {need:.1f}s'), v[0][0])
    R = [f'Costco · {"横版" if HZ else "竖版"} 版式审查：每秒 {FA} 次，全片 {kit.TOTAL:.1f} 秒']
    for k in ('① 文字压文字', '② 停留太短', '③ 出界或贴边', '④ 压角标', '⑤ 闯进字幕带', '⑥ 字太小', '⑦ 线穿字'):
        q = D.get(k, {}); R.append(f'{k}：{len(q)}'); R += [f'   {v[0]:.2f}–{v[-1]:.2f}s  {a} | {b}' for (a, b), v in q.items()]
    open(f'{OUT}/report.txt', 'w').write('\n'.join(R) + '\n'); print('\n'.join(R))
def lum(c): c = np.asarray(c, float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ np.array([.2126, .7152, .0722])
def contrast(k, n):
    raw = Canvas.text; out = []; now = [0]
    def text(self, s, x, y, sz, fnt='sans_med', col=CREAM, a=1.0, an='m', tr=0.0, stroke=0, shadow=.8, k=1.0):
        if a > .8 and s.strip() and self.im is not None:
            w = tw(s, fnt, int(round(sz)), tr); x0 = x - (w / 2 if an == 'm' else w if an == 'r' else 0); q = self.im[max(int(y - sz * .5), 0):int(y + sz * .5), max(int(x0), 0):int(x0 + w)]
            if q.size:
                l = lum(q.reshape(-1, 3)[::7]); hi = float(np.percentile(l, 90)) * (.45 if shadow > .5 else 1); r = (float(lum(col)) + .05) / (hi + .05); r = max(r, 1 / r); std = float(np.std(np.sqrt(l)))
                out.append((now[0], self.tag, s, round(r, 2), round(std, 3)))
        return raw(self, s, x, y, sz, fnt, col, a, an, tr, stroke, shadow, k)
    Canvas.text = text; idx = list(range(15, NF, 30)); idx = [int(float(x) * 30) for x in os.environ['SEC'].split(',')] if os.environ.get('SEC') else idx[len(idx) * k // n:len(idx) * (k + 1) // n]     # SEC=秒,秒 只复查改过的地方
    for i in idx: now[0] = i / FPS; film.render(i)
    json.dump(out, open(f'{OUT}/' + ('fix.json' if os.environ.get('SEC') else f'con_{k}.json'), 'w'), ensure_ascii=False)
def conrep():
    B = {}
    for f in glob.glob(f'{OUT}/con_*.json'):
        for t, g, s, r, sd in json.load(open(f)): B.setdefault((g, s), []).append((r, t, sd))
    if os.path.exists(f'{OUT}/fix.json'):      # 改过的地方用复查值顶替
        F = {}
        for t, g, s_, r, sd in json.load(open(f'{OUT}/fix.json')): F.setdefault((g, s_), []).append((r, t, sd))
        B.update(F)
    bad = sorted((min(v), k) for k, v in B.items() if min(v)[0] < (3.2 if k[0] in ('cap', 'src') else 4.2)); R = [f'⑧ 文字与底图对比不足：{len(bad)}'] + [f'   {m[1]:.1f}s 对比 {m[0]} {k[0]} 「{k[1]}」' for m, k in bad]
    print('\n'.join(R)); s = open(f'{OUT}/report.txt').read().split('⑧')[0]; open(f'{OUT}/report.txt', 'w').write(s + '\n'.join(R) + '\n')
if __name__ == '__main__':
    m = sys.argv[2]
    record() if m == 'record' else contrast(int(sys.argv[3]), int(sys.argv[4])) if m == 'contrast' else conrep()
