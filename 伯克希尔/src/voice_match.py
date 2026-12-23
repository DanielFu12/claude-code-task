"""分章录音的“声色”统一（2026-12-15，用户反馈 2:58 护城河一章“旁白声色与全片对不上”）。

3.0 音色按章各录一条（tts_take.take_chunks），每章是一次独立请求：音高、亮度、响度各章不一样。
原做法有两个毛病：
  · voice_build 的 ±25 秒滑动中位数去漂移会跨过章界，还被 pYIN 的低八度误判拉偏（第七章反被抬高 2 个半音）；
  · pitch_level.py 又按误测的结果把第三、七章单独再做一遍 PSOLA（Change gender）往下移 1.2、1.75 个半音——
    这两章成了全片音高最低、又多处理了一遍的两段，声色和别的章对不上。
现做法：所有章一视同仁，只过一遍处理——
  ① 音高：每章有声帧的中位基频（Praat 自相关基频）→ 整章常数平移到全片中位数，
     整条录音一次 Praat overlap-add 重合成（每章都过同一遍，处理痕迹一致；章内抑扬不动）；
  ② 亮度：每章长时平均频谱（1/3 倍频程，有声帧）对齐到各章的中位频谱，校正 ±4 dB 以内、相邻频带平滑，
     10.5 kHz 以上不动（接口返回的 MP3 在 11 kHz 以上本来就没有内容），线性相位 FIR；
  ③ 响度：每章有声部分 RMS 对齐到同一电平。
章与章之间是 CHUNK_GAP 秒静音，逐章处理不会在句中留下接缝。
"""
import os, json
import numpy as np, soundfile as sf, librosa
from scipy.signal import firwin2, fftconvolve

SR, FS = 48000, 16000


def regions(work, take_wav, T):
    """整条 take 里每章的起止（秒）"""
    out, t = [], 0.0
    for k, ch in enumerate(T.take_chunks()):
        part = take_wav[:-4] + f'.chunk{k}.wav'
        n = sf.info(part).frames / SR
        out.append((t, t + n, ch[0][1])); t += n + T.CHUNK_GAP
    return out


def f0_st(y):
    """有声帧基频（半音，相对 100 Hz）：Praat 自相关基频（带倍频跳变代价）。
    pYIN 在这个音色上约三分之一的帧误判到倍频 / 半频，整章移调 2 个半音它只读出 0.2 个半音的变化，不能用来校平。"""
    import parselmouth
    p = parselmouth.Sound(y.astype(np.float64), SR).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=300)
    f = p.selected_array['frequency']; f = f[f > 0]
    return 12 * np.log2(f / 100.0)


def levels(sts):
    """全片与各章的音高水平（半音）：有声帧中位数"""
    return float(np.median(np.concatenate(sts))), [float(np.median(s)) for s in sts]


BANDS = [(c / 2 ** (1 / 6), c * 2 ** (1 / 6)) for c in 100 * 2 ** (np.arange(0, 21) / 3)]   # 100 Hz – 10 kHz，1/3 倍频程


def active(y, h=480, rel=30):
    e = np.sqrt(np.mean(y[:len(y) // h * h].reshape(-1, h) ** 2, 1))
    db = 20 * np.log10(e + 1e-9)
    return np.repeat(db > np.percentile(db, 95) - rel, h)


def ltas(y):
    m = active(y); x = y[:len(m)][m]
    S = np.abs(librosa.stft(x, n_fft=4096, hop_length=1024)) ** 2
    fr = librosa.fft_frequencies(sr=SR, n_fft=4096); P = S.mean(1)
    return np.array([10 * np.log10(P[(fr >= a) & (fr < b)].mean() + 1e-20) for a, b in BANDS])


def vrms_db(y):
    m = active(y); x = y[:len(m)][m]
    return 10 * np.log10(np.mean(x ** 2) + 1e-20)


def eq_fir(corr_db):
    cs = np.array([np.sqrt(a * b) for a, b in BANDS])
    f = np.r_[0, 60, cs, 10500, 12000, SR / 2]
    g = np.r_[corr_db[0], corr_db[0], corr_db, corr_db[-1] * 0.5, 0, 0]
    return firwin2(2047, f, 10 ** (g / 20), fs=SR).astype(np.float32)


def match(y, regs, rep):
    import parselmouth
    from parselmouth.praat import call
    # ① 音高：每章常数平移，一次重合成（平移量按重合成后的实测偏差迭代修正；每轮都从原始录音重做，成品只过一遍）
    target, med = levels([f0_st(y[int(a * SR):int(b * SR)]) for a, b, _ in regs])
    shift = [target - m for m in med]
    snd = parselmouth.Sound(y.astype(np.float64), SR)
    man0 = call(snd, 'To Manipulation', 0.01, 60, 300)
    pt0 = call(man0, 'Extract pitch tier')
    n = call(pt0, 'Get number of points')
    times = np.array([call(pt0, 'Get time from index', k) for k in range(1, n + 1)])
    vals = np.array([call(pt0, 'Get value at index', k) for k in range(1, n + 1)])

    def resynth(shift):
        man = call(snd, 'To Manipulation', 0.01, 60, 300)
        pt = call(man, 'Extract pitch tier')
        fac = np.ones(n)
        for (a, b, _), s_ in zip(regs, shift): fac[(times >= a - 0.5) & (times <= b + 0.5)] = 2 ** (s_ / 12)
        call(pt, 'Remove points between', 0, snd.duration)
        for t_, v_ in zip(times, vals * fac): call(pt, 'Add point', float(t_), float(v_))
        call([man, pt], 'Replace pitch tier')
        z = call(man, 'Get resynthesis (overlap-add)').values[0].astype(np.float32)
        return np.pad(z, (0, max(len(y) - len(z), 0)))[:len(y)]

    for it in range(4):
        z = resynth(shift)
        gz, got = levels([f0_st(z[int(a * SR):int(b * SR)]) for a, b, _ in regs])
        res = [g - gz for g in got]
        rep.append(f'  音高第 {it + 1} 轮：各章残差 ' + ' '.join(f'{r:+.2f}' for r in res))
        if max(abs(r) for r in res) <= 0.2: break
        shift = [s_ - 0.8 * r for s_, r in zip(shift, res)]
    # ② 亮度：逐章频谱对齐到各章的中位频谱（校正量按实测残差迭代两轮，最后合成一个滤波器只过一遍）
    L = np.array([ltas(z[int(a * SR):int(b * SR)]) for a, b, _ in regs]); tgt = np.median(L, 0)
    corr = [np.zeros(len(BANDS)) for _ in regs]

    def apply(corr):
        out = z.copy()
        for (a, b, _), c in zip(regs, corr):
            i0, i1 = int(a * SR), int(b * SR); pad = int(0.3 * SR); j0 = max(i0 - pad, 0)
            seg = fftconvolve(z[j0:min(i1 + pad, len(z))], eq_fir(c), 'same')
            out[i0:i1] = seg[i0 - j0:i0 - j0 + (i1 - i0)]
        return out
    out = z
    for it in range(8):
        L2 = np.array([ltas(out[int(a * SR):int(b * SR)]) for a, b, _ in regs])
        for k in range(len(regs)):
            c = corr[k] + (tgt - L2[k])
            c = np.clip(np.convolve(np.pad(c, 1, mode='edge'), np.ones(3) / 3, 'valid'), -4, 4)
            corr[k] = c
        out = apply(corr)
    corr_all = corr
    # ③ 响度：逐章有声 RMS 对齐
    lv = [vrms_db(out[int(a * SR):int(b * SR)]) for a, b, _ in regs]; lt = float(np.median(lv))
    for (a, b, _), l in zip(regs, lv): out[int(a * SR):int(b * SR)] *= 10 ** ((lt - l) / 20)
    rep.append('分章声色统一（src/voice_match.py）：')
    for (a, b, ch), m, s, c, l in zip(regs, med, shift, corr_all, lv):
        rep.append(f'  {ch:5s} 音高 {m - target:+.2f} 半音 → 平移 {s:+.2f}；频谱校正 {c.min():+.1f}…{c.max():+.1f} dB；响度 {lt - l:+.1f} dB')
    return out


def check(y, regs):
    """校正后逐章复测：音高偏差（半音）、频谱偏差（各频带与中位之差的最大绝对值，dB）、响度偏差（dB）"""
    g, st = levels([f0_st(y[int(a * SR):int(b * SR)]) for a, b, _ in regs])
    L = np.array([ltas(y[int(a * SR):int(b * SR)]) for a, b, _ in regs]); tgt = np.median(L, 0)
    lv = [vrms_db(y[int(a * SR):int(b * SR)]) for a, b, _ in regs]
    return [(ch, float(s - g), float(np.abs(l - tgt).max()), float(v - np.median(lv)))
            for (a, b, ch), s, l, v in zip(regs, st, L, lv)]
