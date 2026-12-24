"""音乐分析（不依赖 librosa）：解码、频谱、起音强度、速度与节拍（动态规划）、色度、调性。结果缓存在 work/mus_cache/"""
import os, subprocess, functools
import numpy as np
from scipy.signal import stft
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 22050; HOP = 256; FR = SR / HOP; NN = 'C C# D Eb E F F# G Ab A Bb B'.split(); CACHE = 'work/mus_cache'; DIR = 'work/music_sb'
KS = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); KM = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def dec(f, sr=SR, ch=1): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); return x if ch == 1 else x.reshape(-1, ch)
def key(c): s = sorted(((np.corrcoef(np.roll(p, i), c)[0, 1], NN[i] + m) for p, m in ((KS, ''), (KM, 'm')) for i in range(12)), reverse=True); return [a[1] for a in s[:2]]
def tempo(on, lo=50, hi=150):
    a = np.fft.irfft(np.abs(np.fft.rfft(on - on.mean(), 2 * len(on))) ** 2)[:int(FR * 4)]; best = (0, 0)
    for b in np.arange(lo, hi, .25):
        L = 60 / b * FR; v = sum(np.interp(L * k, np.arange(len(a)), a) for k in (1, 2, 4)) * np.exp(-.5 * (np.log2(b / 85) / .7) ** 2)
        if v > best[0]: best = (v, b)
    return best[1]
def beats(on, bpm, tight=120):
    L = 60 / bpm * FR; o = on / (on.std() + 1e-9); n = len(o); C = o.copy(); P = np.full(n, -1); d = np.arange(int(L / 2), int(L * 2) + 1); pen = -tight * np.log(d / L) ** 2
    for i in range(int(L * 2) + 1, n):
        v = C[i - d] + pen; j = v.argmax(); C[i] = o[i] + v[j]; P[i] = i - d[j]
    i = n - int(2 * L) + C[n - int(2 * L):].argmax(); B = []
    while i > 0: B.append(i); i = P[i]
    return np.array(B[::-1]) / FR
def analyse(name, bpm=None):
    os.makedirs(CACHE, exist_ok=True); f = f'{CACHE}/{name}{"_%g" % bpm if bpm else ""}.npz'
    if os.path.exists(f): return dict(np.load(f))
    x = dec(f'{DIR}/{name}.mp3'); fr, _, Z = stft(x, SR, nperseg=2048, noverlap=2048 - HOP, padded=True); M = np.abs(Z).astype(np.float32); del Z
    edges = np.geomspace(40, 10000, 41); fb = np.stack([M[(fr >= a) & (fr < max(b, a + 12))].mean(0) if ((fr >= a) & (fr < max(b, a + 12))).any() else np.zeros(M.shape[1]) for a, b in zip(edges, edges[1:])]); D = 20 * np.log10(fb * 1000 + 1)
    on = np.maximum(D[:, 2:] - D[:, :-2], 0).mean(0); on = np.concatenate([[0, 0], on]); on = np.maximum(on - uniform_filter1d(on, int(FR)), 0)
    ch = np.zeros((12, M.shape[1]), np.float32); q = (fr > 80) & (fr < 2500); pc = np.round(12 * np.log2(fr[q] / 261.63)).astype(int) % 12
    for p in range(12): ch[p] = (M[q][pc == p] ** 2).sum(0)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(HOP) / HOP, 'same'))[::HOP]; t = bpm or tempo(on); B = beats(on, t); r = dict(on=on, D=D[:, ::4], ch=ch, rms=rms, bpm=t, B=B, dur=len(x) / SR, key=np.array(key(ch.sum(1)))); np.savez(f, **r); return r
