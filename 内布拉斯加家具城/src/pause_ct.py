"""用真实停顿校正逐字时间戳：在录音里的停顿中，为每个标点找最合适的一个（动态规划：短语有声时长与字数相称，停顿越长越像标点），
短语首字对到停顿结束处；短语内的字，原时间戳可信就按它微调，缺了或偏了就按有声时长均分。
字幕逐短语出、画面按词切换，都靠这张表。python3 src/pause_ct.py WORK [write]"""
import sys, os, json, re
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
W = sys.argv[1]; F = f'{W}/vo/vo.json'; vo = json.load(open(F)); wr = len(sys.argv) > 2
SY = lambda s: max(len(re.findall(r'[一-鿿]', s)) + sum(max(1, len(re.findall('[aeiouy]+', w.lower()))) for w in re.findall('[A-Za-z]+', s)), 1)      # 音节数
def fix(i, say):
    y, sr = sf.read(f'{W}/vo/{i}.wav'); y = y if y.ndim == 1 else y.mean(1); h = int(.01 * sr); L0 = int(vo[i]['lead'] * sr); y = y[L0:L0 + int(vo[i]['dur'] * sr)]      # wav 前面留有 lead 秒
    e = np.array([20 * np.log10(np.sqrt((y[k:k + h] ** 2).mean()) + 1e-6) for k in range(0, len(y) - h, h)]); n = len(e); q = e < np.percentile(e, 90) - 21; V = np.r_[0, np.cumsum(~q)] / 100      # V：到此为止的有声秒数
    R, k = [], 0
    while k < n:
        if q[k]:
            j = k
            while j < n and q[j]: j += 1
            if j - k >= 7: R.append((k, j))
            k = j
        else: k += 1
    a0 = R.pop(0)[1] if R and R[0][0] < 3 else 0; b0 = R.pop()[0] if R and R[-1][1] >= n - 2 else n
    PH = [(m.start(), m.end()) for m in re.finditer(r'[^，。：；？！、…“”]+', say)]; PH = [(a, b) for a, b in PH if re.search(r'\w', say[a:b])]; N = [SY(say[a:b]) for a, b in PH]; r = (V[b0] - V[a0]) / sum(N)
    ct = vo[i]['ct']; X = [c[0] for c in ct]; Y = [c[1] for c in ct]
    def cost(u, v, c): d = V[v] - V[u]; return ((d - c * r) / (.055 * np.sqrt(c) + .035 * c)) ** 2
    # 状态：第 k 个标点落在第 p 个停顿
    m = len(PH) - 1; P = R; INF = 1e9
    if m > len(P): return None
    D = np.full((m + 1, len(P) + 1), INF); B = {}
    for k in range(1, m + 1):
        full = say[PH[k - 1][1]:PH[k][0]]
        for p in range(len(P)):
            u, v = P[p]; bonus = -min((v - u) / 100, .5) * 14 + (6 if '、' not in full and v - u < 12 else 0)
            for g in ([-1] if k == 1 else range(p)):
                c0 = 0 if k == 1 else D[k - 1][g]
                if c0 >= INF: continue
                c = c0 + cost(a0 if k == 1 else P[g][1], u, N[k - 1]) + bonus
                if c < D[k][p]: D[k][p] = c; B[k, p] = g
    if m: tot = [D[m][p] + cost(P[p][1], b0, N[m]) for p in range(len(P))]; p = int(np.argmin(tot)); pick = [p]
    else: pick = []
    for k in range(m, 1, -1): p = B[k, p]; pick.insert(0, p)
    st = [a0] + [P[p][1] for p in pick]; en = [P[p][0] for p in pick] + [b0]; new, dev, worst = [], 0, 0
    for (a, b), s, t, c in zip(PH, st, en, N):
        k = [x for x in range(a, b) if say[x].strip()]; in_ = [(x, z) for x, z in ct if a <= x < b]; dev = max(dev, abs(np.interp(a, X, Y) - s / 100)); worst = max(worst, abs((V[t] - V[s]) - c * r) / (c * r))
        if len(in_) > .6 * len(k) and abs(in_[0][1] - s / 100) < .3 and in_[-1][1] > in_[0][1] and .75 < (t / 100 - .16 - s / 100) / (in_[-1][1] - in_[0][1] + 1e-6) < 1.3: o = s / 100 - in_[0][1]; new += [[x, round(max(z + o, s / 100), 3)] for x, z in in_]
        else: vs = V[s:t + 1] - V[s]; new += [[x, round((s + int(np.searchsorted(vs, vs[-1] * SY(say[a:x]) / c if x > a else 0))) / 100, 3)] for x in k]
    return new, dev, worst
for l in LINES:
    r = fix(l[0], l[3])
    if r is None: print(f'{l[0]}: 停顿比标点少，沿用原时间戳'); continue
    new, dev, worst = r
    if dev > .4 or worst > .45: print(f'{l[0]}: 起点最大改动 {dev:.2f}s；短语语速最大偏离 {worst:.0%}')
    if wr: vo[l[0]]['ct'] = new
if wr: json.dump(vo, open(F, 'w'), ensure_ascii=False, indent=0)
