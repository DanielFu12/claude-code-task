"""旁白录音完整、但语音服务只返回了前 2,157 字的逐字时间（之后账号额度用完，不能重合成）时的补救：
用 kit/listen.py 的两个离线听写模型逐字听写，取两者平均、减去系统偏差（第六期实测：SenseVoice +0.040 秒、Paraformer +0.050 秒，标准差 0.06 秒），
分句首字对齐到声音真正开始的位置 → work/voice_align.json（格式与 kit/tts.py 返回的一致），再跑 kit/voice.py EP timeline。
用法：python3 research/重建时间轴.py <听写结果 hear.json>"""
import sys, os, re, json, difflib, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
from voice import script
from pypinyin import lazy_pinyin
J = json.load(open(sys.argv[1])); full = ''.join(l[2] for l in script(HERE).LINES); FT = full.replace('〇', '零')
pos = [i for i, c in enumerate(FT) if '\u4e00' <= c <= '\u9fff']; T = [FT[i] for i in pos]; pt = lazy_pinyin(''.join(T))
BIAS = dict(sv=0.040, pf=0.050); est = {}
for n, H in J['out'].items():
    h = ''.join(c for c, _ in H); ph = lazy_pinyin(h)
    for o, a, b, u, v in difflib.SequenceMatcher(None, pt, ph, False).get_opcodes():
        if o == 'equal':
            for j in range(b - a): est.setdefault(a + j, []).append(H[u + j][1] - BIAS[n])
        else: print('读音不同', n, ''.join(T[max(0, a - 5):b + 5]), '｜', ''.join(T[a:b]), '→', h[u:v])
t = np.full(len(T), np.nan)
for k, v in est.items(): t[k] = np.mean(v)
idx = np.where(~np.isnan(t))[0]; t = np.interp(np.arange(len(T)), idx, t[idx]); print('没有直接时间的字', len(T) - len(idx), '；两个模型相差 > 0.2 秒', sum(1 for v in est.values() if len(v) == 2 and abs(v[0] - v[1]) > .2))
S = [tuple(s) for s in J['sil']]; end = np.r_[t[1:], J['dur']].copy(); snap = 0
for k in range(len(T)):
    if k == 0 or pos[k] - pos[k - 1] > 1:                              # 分句首字：对齐到静音结束处
        c = [b for a, b in S if abs(b - t[k]) < 0.25]
        if c: t[k] = min(c, key=lambda b: abs(b - t[k])); snap += 1
for k in range(len(T)):
    if k + 1 == len(T) or pos[k + 1] - pos[k] > 1:                     # 分句末字：到静音开始处为止
        c = [a for a, b in S if t[k] < a < t[k] + 0.8]; end[k] = c[0] if c else min(t[k] + 0.3, end[k])
    else: end[k] = t[k + 1]
assert (np.diff(t) > 0).all(), '时间不单调'
print('分句首字对齐', snap)
json.dump([[full[p], round(float(a), 3), round(float(b), 3)] for p, a, b in zip(pos, t, end)], open(os.path.join(HERE, 'work', 'voice_align.json'), 'w'), ensure_ascii=False)
