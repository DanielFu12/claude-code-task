"""补录句的均衡：按“同一条补录里的上下文句 vs 原录音同一句”的频谱差，把补录句拉回原录音的音色（只改频率平衡，不动时间）。
python3 src/mid_eq.py WORK 句 k 上下文句...      例：python3 src/mid_eq.py work p6 0 p4 p5 p7（第 01 期：补录句 5 千赫以上亮 1.5～2 分贝）"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import welch
W, L, k = sys.argv[1:4]; C = sys.argv[4:]; D = '%s/vo_mid/%s_%s/' % (W, L, k); V = json.load(open(W + '/vo.json')); m = json.load(open(D + 'meta.json'))
if V[L].get('eq'): sys.exit('已均衡过')
ed = np.geomspace(90, 16000, 19); fc = np.sqrt(ed[1:] * ed[:-1])
def sp(p, s):
    x, r = sf.read(p); x = x[int(s[0] * r):int(s[1] * r)]; f, q = welch(x, r, nperseg=4096); q = q / q[(f > 80) & (f < 16000)].sum(); return np.array([10 * np.log10(q[(f >= a) & (f < b)].mean()) for a, b in zip(ed, ed[1:])])
g = -np.mean([sp(D + c + '.wav', m[c]['speech']) - sp('%s/vo/%s.wav' % (W, c), V[c]['speech']) for c in C], 0); g = np.convolve(np.pad(g, 1, 'edge'), [.25, .5, .25], 'valid'); g = np.clip(g, -3, 3)
p = '%s/vo/%s.wav' % (W, L); x, r = sf.read(p); e0 = np.sqrt(np.mean(x ** 2)); X = np.fft.rfft(x, 2 * len(x)); f = np.fft.rfftfreq(2 * len(x), 1 / r); y = np.fft.irfft(X * 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(fc), g) / 20))[:len(x)]; y *= e0 / np.sqrt(np.mean(y ** 2))
sf.write(p, y.astype(np.float32), r); V[L]['eq'] = 1; json.dump(V, open(W + '/vo.json', 'w'), ensure_ascii=False, indent=0); print(' '.join('%d:%+.1f' % q for q in zip(fc, g)))
