"""旁白多余发声扫描（语气词“嗯”、吸气带声、拖音）：在切好的逐句音频上，找对不上任何字的浊音段。
  · 句首：第一个字之前；句尾：最后一个字读完之后；句中：相邻两字间隔 > 0.4 s 的停顿里。
  · 判据：基频检测为浊音、且响度 > -30 dB 的连续段 ≥ 0.06 s。列出位置供逐条核听、修复。
python3 src/scan_filler.py WORK          # 扫描、列出
python3 src/scan_filler.py WORK fix      # 按 FIXES 表衰减核听确认过的段（原件备份在 WORK/vo/orig/），之后重跑 audio_mix.py
"""
import sys, os, json
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
work = sys.argv[1]

# 核听确认的多余发声：句 id → [(起, 止) 秒，句内时间]；衰减 −50 dB，两端 20 ms 斜坡
FIXES = {}     # 2026-12-25 重录的旁白逐句扫过，没有需要衰减的多余发声

if len(sys.argv) > 2 and sys.argv[2] == 'fix':
    import shutil
    os.makedirs(os.path.join(work, 'vo', 'orig'), exist_ok=True)
    for sid, spans in FIXES.items():
        f, o = os.path.join(work, 'vo', sid + '.wav'), os.path.join(work, 'vo', 'orig', sid + '.wav')
        if not os.path.exists(o): shutil.copy(f, o)
        y, sr = sf.read(o, dtype='float32'); sub = sf.info(o).subtype
        t = np.arange(len(y)) / sr; g = np.ones_like(t); lo, r = 10 ** (-50 / 20), 0.02
        for a, b in spans:
            g = np.minimum(g, np.interp(t, [a - r, a, b, b + r], [1, lo, lo, 1], left=1, right=1))
        sf.write(f, y * (g if y.ndim == 1 else g[:, None]), sr, subtype=sub)
        print('fixed', sid, spans)
    sys.exit()
vo = json.load(open(os.path.join(work, 'vo', 'vo.json')))
HOP = 0.01
out = []
for l in LINES:
    sid = l[0]
    y, sr = sf.read(os.path.join(work, 'vo', sid + '.wav'), dtype='float32')
    if y.ndim > 1: y = y.mean(1)
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000)
    f0, vf, _ = librosa.pyin(y16, fmin=60, fmax=400, sr=16000, frame_length=640, hop_length=160)
    rms = librosa.feature.rms(y=y16, frame_length=640, hop_length=160)[0]
    db = 20 * np.log10(rms + 1e-6)
    n = min(len(vf), len(db)); act = vf[:n] & (db[:n] > -30)
    m = vo[sid]; lead = m['lead']; ct = [(i, lead + t) for i, t in m['ct'] or []]
    if not ct: print(sid, '没有逐字时间戳，句首句尾请另查'); ct = [(0, lead), (0, len(y) / sr - .4)]
    def voiced(a, b):
        ia, ib = max(int(a / HOP), 0), min(int(b / HOP), n)
        if ib <= ia: return []
        seg = act[ia:ib]; res = []; s = None
        for k, v in enumerate(list(seg) + [False]):
            if v and s is None: s = k
            if not v and s is not None:
                if (k - s) * HOP >= 0.06: res.append(((ia + s) * HOP, (ia + k) * HOP, float(db[ia + s:ia + k].max())))
                s = None
        return res
    for a, b, d in voiced(0, ct[0][1] - 0.03): out.append((sid, '句首', a, b, d))
    last = ct[-1][1]
    for a, b, d in voiced(last + 0.32, len(y) / sr): out.append((sid, '句尾', a, b, d))
    for (i0, t0), (i1, t1) in zip(ct, ct[1:]):
        if t1 - t0 > 0.4:
            for a, b, d in voiced(t0 + 0.28, t1 - 0.04): out.append((sid, f'句中(字{i0}→{i1})', a, b, d))
for r in out: print(f'{r[0]:5s} {r[1]:12s} {r[2]:6.2f}–{r[3]:6.2f}s  峰值 {r[4]:5.1f} dB')
print('共', len(out), '处')
