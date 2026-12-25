"""给一首曲子测小节网格：先按起音把拍长、相位精修到毫秒，再用和声变化认出小节第一拍，并列出每小节电平走向和落空/全奏点。python3 src/grid_fit.py 曲:近似拍长:每小节拍数 …"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mus, numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(a):
    k, L0, nb = a.split(':'); L0 = float(L0); nb = int(nb); A = mus.analyse(k); on = A['on'].astype(float); on = np.minimum(on, np.percentile(on, 99.5)); t = np.arange(len(on)) / mus.FR; best = (0,)
    for L in np.arange(L0 * .985, L0 * 1.015, L0 * 5e-5):
        z = (on * np.exp(-2j * np.pi * t / L)).sum() + .6 * abs((on * np.exp(-4j * np.pi * t / L)).sum()) * 0; v = abs(z)
        if v > best[0]: best = (v, L, (-np.angle(z)) % (2 * np.pi) / (2 * np.pi) * L)
    v, L, ph = best; F = mus.FR / 4; q = A['ch'][:, :A['ch'].shape[1] // 4 * 4].reshape(12, -1, 4).sum(2); q = np.sqrt(q); n = int((A['dur'] - ph) / L) - 1
    c = np.stack([q[:, int((ph + i * L) * F):int((ph + (i + 1) * L) * F) + 1].sum(1) for i in range(n)]); c /= np.linalg.norm(c, axis=1)[:, None] + 1e-9
    d = np.array([1 - (c[i] * c[i - 1]).sum() for i in range(1, n)]); w = [d[j - 1::nb].mean() if j else d[nb - 1::nb].mean() for j in range(nb)]; s = np.array([on[max(int((ph + i * L - .05) * mus.FR), 0):int((ph + i * L + .07) * mus.FR) + 1].max() for i in range(n)]); st = [s[j::nb].mean() for j in range(nb)]
    o = int(np.argmax(np.array(w) / max(w) + .4 * np.array(st) / max(st))); p0 = ph + o * L; r = A['rms'] ** 2; bar = L * nb; m = int((A['dur'] - p0) / bar); e = np.array([10 * np.log10(r[int((p0 + i * bar) * mus.FR):int((p0 + (i + 1) * bar) * mus.FR)].mean() + 1e-9) for i in range(m)]); e -= e.max()
    j = [(round(p0 + i * bar, 2), round(float(e[i] - e[i - 1]), 1)) for i in range(1, m) if abs(e[i] - e[i - 1]) > 3.2]
    return f"{k} 拍 {L:.5f} 小节 {bar:.4f} 首小节线 {p0:.3f} 强度 {v / on.sum():.3f} 时长 {float(A['dur']):.1f} 调 {A['key']}\n  和声变化 {np.round(w, 3)} 起音 {np.round(st, 2)} → 第一拍 {o}\n  每小节 dB " + ' '.join(f'{x:.0f}' for x in e) + f'\n  突变 {j}'
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, sys.argv[1:]): print(r)
