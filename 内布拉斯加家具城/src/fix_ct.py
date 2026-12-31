"""逐字时间戳修整：参考录音的时间戳有时把几个字挤在一起、后面空出一大段（接口的毛病），词锚点会偏。
对每句比较两套时间戳（① 参考录音经 DTW 映射，② 整条录音自己的），取“挤字”少的那一套；仍然挤着的字，在前后两个可信字之间按字均分。
python3 src/fix_ct.py WORK   # 在 voice_build 之后跑，改写 vo.json 的 ct"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
import tts_take as T, voice_build as V
W = sys.argv[1]; F = f'{W}/vo/vo.json'; vo = json.load(open(F))
mw = V.map_words(json.load(open(T.take_path(W)[:-4] + '.json')))
def bad(ct, dur):
    t = np.array([x[1] for x in ct]); d = np.diff(t)
    return int((d < .045).sum()) + sum(max(0, x - .75) * 4 for x in d) if len(t) > 2 else 99
def smooth(ct, dur):
    """挤成一团的字：把这一团连同后面的空当，按字均分"""
    ct = [list(x) for x in ct]; i = 0; n = len(ct)
    while i < n - 1:
        if ct[i + 1][1] - ct[i][1] < .045:
            a = i; b = i + 1
            while b < n - 1 and (ct[b + 1][1] - ct[b][1] < .045 or (ct[b][1] - ct[a][1]) / (b - a) < .11): b += 1
            t0, t1 = ct[a][1], ct[b][1] if b < n - 1 else min(dur, ct[b][1] + .15 * (b - a))
            for k in range(a, b + 1): ct[k][1] = round(t0 + (t1 - t0) * (k - a) / (b - a), 3)
            i = b
        else: i += 1
    return ct
rep = []
for l in LINES:
    i = l[0]; m = vo[i]; a = m['take'][0] + m['lead']; A = m['ct']
    B = [[w[0], round(w[1] - a, 3)] for w in mw[i] if w[0] != 'miss']; B = [w for w in B if -.1 <= w[1] <= m['dur'] + .1]
    miss = lambda c: 20 * max(0, 1 - (c[-1][0] + 2) / len(l[3])) + (5 if m['dur'] - c[-1][1] > 1.6 else 0) if c else 99; ba, bb = bad(A, m['dur']) + miss(A), bad(B, m['dur']) + miss(B); C = B if bb < ba and len(B) > .85 * len(A) else A
    D = smooth(C, m['dur'])
    dev = max(abs(np.interp([x[0] for x in A], [x[0] for x in B], [x[1] for x in B]) - np.array([x[1] for x in A]))) if len(B) > 2 else 0
    if min(ba, bb) > 1 or dev > .5: rep.append(f'{i}: 参考 {ba:.1f} 整条 {bb:.1f} → {"整条" if C is B else "参考"}；两套最大相差 {dev:.2f}s；修后 {bad(D, m["dur"]):.1f}')
    m['ct'] = D
json.dump(vo, open(F, 'w'), ensure_ascii=False, indent=0); print('\n'.join(rep)); print('处理', len(LINES), '句')
