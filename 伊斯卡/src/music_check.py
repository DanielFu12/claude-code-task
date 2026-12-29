"""配乐自检：全片响度曲线图（混音、配乐、重拍、章节）"""
import json, numpy as np, soundfile as sf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
x, sr = sf.read('work/mix.wav', dtype='float32'); m, _ = sf.read('work/music/score_raw.wav', dtype='float32'); g = np.load('work/music/leveled_gain.npy'); TL = json.load(open('work/timeline.json')); H = json.load(open('work/music/beats.json'))['hits']
def cur(y, w=sr // 2): n = len(y) // w; return 10 * np.log10((y[:n * w].mean(1) ** 2).reshape(n, w).mean(1) + 1e-7)
fig, ax = plt.subplots(3, 1, figsize=(22, 9)); y1, y2 = cur(x), cur(m)
for k, a in enumerate(ax):
    lo, hi = k * 350, k * 350 + 350; t = np.arange(len(y1)) / 2; a.plot(t, y1, color='#bbb', lw=.8); a.plot(np.arange(len(y2)) / 2, y2, color='#c80', lw=1.4); a.set_xlim(lo, hi); a.set_ylim(-62, -5)
    for h in H: a.axvline(h, color='r', lw=.7)
    for c, (p, q) in TL['chapters'].items(): a.axvline(p, color='b', lw=1.6); a.text(p + 1, -9, c, clip_on=True)
plt.tight_layout(); plt.savefig('work/music/curve.png', dpi=70)
