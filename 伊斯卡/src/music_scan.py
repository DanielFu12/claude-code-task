"""曲库分析（选曲用）：每首曲子的时长、速度、亮度、高频噪声（踩镲/沙锤类）比例，以及“段落进入”时刻
（短时响度比前 2 秒高出 ≥ 5 dB 的位置）。输出 WORK/music_src/_scan.json。python3 src/music_scan.py WORK"""
import sys, os, json, glob
import numpy as np, librosa
W = sys.argv[1]; SRC = os.path.join(W, 'music_src')
out = {}
for f in sorted(glob.glob(os.path.join(SRC, '*.mp3'))):
    y, sr = librosa.load(f, sr=22050, mono=True)
    d = len(y) / sr
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    hf = S[fr > 6000].sum(0); tot = S.sum(0) + 1e-12
    flat = librosa.feature.spectral_flatness(S=np.sqrt(S))[0]
    noisy = float(np.mean((hf / tot > 0.08) & (flat > 0.05)))
    cent = float(np.median(librosa.feature.spectral_centroid(S=np.sqrt(S), sr=sr)))
    lo = float(S[fr < 200].sum() / tot.sum())
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
    t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
    db = 20 * np.log10(rms + 1e-5)
    k = int(0.5 * sr / 512); db_s = np.convolve(db, np.ones(k) / k, 'same')
    ent = []
    for i in range(int(2 * sr / 512), len(db_s) - k):
        pre = db_s[i - int(2 * sr / 512):i - k // 2].mean()
        if db_s[i + k // 2] - pre >= 5 and (not ent or t[i] - ent[-1][0] > 4):
            ent.append((round(float(t[i]), 2), round(float(db_s[i + k // 2] - pre), 1)))
    # 每 5 秒响度
    env = [round(float(db[(t >= a) & (t < a + 5)].mean()), 1) for a in np.arange(0, d, 5)]
    out[os.path.basename(f)] = dict(dur=round(d, 1), bpm=round(float(np.atleast_1d(tempo)[0]), 1), noisy=round(noisy, 3),
                                    cent=round(cent), low=round(lo, 3), entries=ent[:20], env5=env)
    print(os.path.basename(f), out[os.path.basename(f)]['dur'], out[os.path.basename(f)]['bpm'], out[os.path.basename(f)]['noisy'], cent, flush=True)
json.dump(out, open(os.path.join(SRC, '_scan.json'), 'w'), ensure_ascii=False, indent=0)
