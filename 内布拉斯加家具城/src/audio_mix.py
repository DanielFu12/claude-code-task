"""混音（docs/旁白一致性与自然衔接.md 第二节 6）：旁白（WORK/vo/<id>.wav）按时间线落位 + 原创配乐（WORK/music/score_raw.wav）→ WORK/mix.wav
同时输出 WORK/audio_feats.json（节拍、每帧配乐能量），供画面里的光效呼吸与节拍脉冲使用。

  · 旁白：每句切片的“发声起点”（vo.json 的 lead）对准时间线上的 start；段内切片首尾相接，就是原来那一条录音；
    整条旁白过 70 Hz 高通、2.2:1 轻压缩、很淡的同一个小房间短混响（RT60 约 0.6 s，湿声 0.1）、−64 dBFS 粉噪底，
    句间与插入的留白不是数字静音；
  · 配乐：保留配乐自身的起伏（各章只做 ±3 dB 内的宽松校平），整体 −25.5 LUFS；闪避放在最后一步（压缩之后）：人声时全频 −11 dB、人声频段（700 Hz–4 kHz）再 −5 dB；
    重拍只在前后都没有说话的停顿里放开闪避（章节卡、揭晓前的留白），说话中的重拍不放开；
    提前 0.15 s 开始压，保持 0.9 s（句间短停顿不放开），起 80 ms、放 550 ms；重拍前后不闪避，句中点题只半闪避；
  · 母带：线性增益到 −14 LUFS + 峰值限制（−1.0 dBFS），不用动态 loudnorm。
  · 巴菲特原声：单独一轨，80 Hz 高通，不压缩、不加混响，响度对齐旁白；原声下配乐再压 5 dB。
python3 src/audio_mix.py WORK
"""
import sys, os, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; FPS = 30
WORK = sys.argv[1] if len(sys.argv) > 1 else 'work'
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
VO = json.load(open(os.path.join(WORK, 'vo', 'vo.json')))
BEATS = json.load(open(os.path.join(WORK, 'music', 'beats.json')))
N = int((TL['total'] + 0.5) * SR)


def smooth(env, att, rel, rate):
    """单极点包络跟随（攻 / 释时间常数，秒；rate 为包络采样率）"""
    out = np.empty_like(env); a = np.exp(-1 / (att * rate)); r = np.exp(-1 / (rel * rate)); y = 0.0
    for k, x in enumerate(env):
        c = a if x > y else r
        y = c * y + (1 - c) * x; out[k] = y
    return out


def compress(x, ratio=2.2, thr_db=-24.0, att=0.01, rel=0.15):
    """前馈 RMS 压缩（10 ms 包络）"""
    hop = 480; n = len(x) // hop * hop
    e = np.sqrt(np.mean(x[:n].reshape(-1, hop) ** 2, 1)) + 1e-9
    db = 20 * np.log10(e)
    gr = np.where(db > thr_db, (db - thr_db) * (1 - 1 / ratio), 0.0)
    gr = smooth(gr, att, rel, SR / hop)
    g = np.repeat(10 ** (-gr / 20), hop); g = np.pad(g, (0, len(x) - len(g)), mode='edge')
    return x * g


def room(x, rt60=0.6, wet=0.1, seed=3):
    rng = np.random.default_rng(seed)
    n = int(rt60 * SR); tt = np.arange(n) / SR
    ir = rng.standard_normal(n).astype(np.float32) * np.exp(-6.9 * tt / rt60)
    ir = sosfilt(butter(1, 4500, 'lowpass', fs=SR, output='sos'), ir); ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    return x * (1 - wet) + fftconvolve(x, ir)[:len(x)] * wet * 3.0


def pink(n, db, seed=5):
    rng = np.random.default_rng(seed)
    f = np.fft.rfft(rng.standard_normal(n)); k = np.arange(len(f)); k[0] = 1
    p = np.fft.irfft(f / np.sqrt(k), n).astype(np.float32)
    return p / np.sqrt(np.mean(p ** 2)) * 10 ** (db / 20)


if __name__ == '__main__':
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    voice = np.zeros(N, np.float32); sot = np.zeros(N, np.float32); sotm = np.zeros(N, np.float32)
    sot_parts = []
    for s in TL['segs']:
        if s.get('kind') == 'sot':                          # 巴菲特原声：不进旁白的压缩与房间混响（它本来就是真实录音），单独一轨
            y, sr = sf.read(os.path.join(WORK, 'sot', s['id'][4:] + '.wav'), dtype='float32')
            y = sosfilt(butter(2, 80, 'highpass', fs=SR, output='sos'), y).astype(np.float32)    # 80 Hz 高通：去低频嗡声
            p = int(round((s['start'] - s['lead']) * SR)); sot_parts.append((p, y)); continue
        y, sr = sf.read(os.path.join(WORK, 'vo', s['id'] + '.wav'), dtype='float32')
        if y.ndim > 1: y = y.mean(1)
        p = int(round((s['start'] - VO[s['id']]['lead']) * SR))
        e = min(p + len(y), N); voice[max(p, 0):e] += y[max(-p, 0):e - p]
    active = np.abs(voice) > 1e-5
    voice = sosfilt(butter(2, 70, 'highpass', fs=SR, output='sos'), voice).astype(np.float32)
    voice = compress(voice).astype(np.float32)
    voice = room(voice).astype(np.float32)
    voice += pink(N, -64.0) * (np.convolve(active, np.ones(SR // 4), 'same') > 0)     # 只在旁白段落里垫噪底（片头片尾保持干净）
    # 原声响度对齐旁白（按旁白有声部分的积分响度），各段单独对齐；原声里的停顿保持原样
    vact = np.abs(voice) > 10 ** (-35 / 20)
    lv_ = meter.integrated_loudness(np.stack([voice, voice], 1)[vact][:SR * 300])
    for p, y in sot_parts:
        y = y * 10 ** ((lv_ - 2.0 - meter.integrated_loudness(np.stack([y, y], 1))) / 20)
        e = min(p + len(y), N); sot[p:e] += y[:e - p]; sotm[p:e] = 1.0
    # ---- 配乐：按章节校平
    mus, sr = sf.read(os.path.join(WORK, 'music', 'score_raw.wav'), dtype='float32')
    if mus.ndim == 1: mus = np.stack([mus, mus], 1)
    mus = np.pad(mus, ((0, max(N - len(mus), 0)), (0, 0)))[:N]
    # v3：配乐本身已按故事写好了起伏（score.py），这里不再按章节校平，只把各章拉到一个宽松的范围里（±3 dB 以内）
    TARGET = {}
    keys = [k for k in TL['chapters'] if not k.startswith('tk_')]
    spans = sorted((TL['chapters'][k][0], TL['chapters'][k][1], k) for k in keys)
    t_all = np.arange(N) / SR; gdb = np.zeros(N, np.float32); wsum = np.zeros(N, np.float32)
    for a, b, k in spans:
        seg = mus[int(a * SR):int(min(b, N / SR) * SR)]
        if len(seg) < SR * 3: continue
        d = float(np.clip(TARGET.get(k, -20.5) - meter.integrated_loudness(seg), -3, 3))
        w = np.clip((t_all - a + 1.5) / 3.0, 0, 1) * np.clip((b + 1.5 - t_all) / 3.0, 0, 1)
        gdb += w * d; wsum += w
    mus *= (10 ** (gdb / np.maximum(wsum, 1e-3) / 20))[:, None]
    mus *= 10 ** ((-25.5 - meter.integrated_loudness(mus)) / 20)          # 2026-12-07 用户再次反馈配乐偏大、不能盖住旁白：整体再调低 2.5 dB（原 −23）
    # ---- 闪避（最后一步）：人声活动 → 提前 0.15 s、保持 0.9 s、起 80 ms / 放 550 ms
    hop = 240; rate = SR / hop; n = N // hop
    act = (np.abs((voice + sot)[:n * hop]).reshape(-1, hop).max(1) > 10 ** (-42 / 20)).astype(np.float32)
    from scipy.ndimage import maximum_filter1d
    look = int(0.15 * rate); hold = int(0.9 * rate)
    act = np.roll(act, -look); act = maximum_filter1d(act, hold, origin=-(hold // 2))
    act = smooth(act, 0.08, 0.55, rate)
    tt = np.arange(n) / rate
    # v3：只有大重拍短暂放开闪避（重拍前后约 0.35 s，冲一下就收回）；落在字上的轻点不放开，旁白始终在上面
    # 2026-12-07：重拍只在真正的停顿里放开（前 0.25 s、后 0.6 s 都没有句子：章节转场、片名、片尾 logo），落在句子里的重拍照常闪避，绝不盖住旁白
    OPEN = []
    for h in BEATS['hits']:
        if any(sg['start'] - 0.15 < h + 0.6 and h - 0.25 < sg['start'] + sg['dur'] for sg in TL['segs']): continue   # 按句子时间轴判断（混响尾音不算说话）
        OPEN.append(h); act *= 1 - 0.6 * np.exp(-((tt - h - 0.1) / 0.35) ** 8)
    json.dump(OPEN, open(os.path.join(WORK, 'music', 'open_hits.json'), 'w'))
    sm = smooth(sotm[:n * hop].reshape(-1, hop).max(1), 0.3, 0.8, rate)
    full_db = -11.0 * act - 4.0 * np.clip(sm * 1.2, 0, 1); band_db = -5.0 * act          # 2026-12-07：说话时再压低（全频 −11 dB，人声频段再 −5 dB），目标旁白高出配乐 ≥ 18 LU          # v4：说话时中频少压一点，配乐不发闷     # v3：配乐更饱满，人声下多压一些；原声下再低 4 dB
    gf = np.interp(np.arange(N), np.arange(n) * hop, 10 ** (full_db / 20)).astype(np.float32)
    gb = np.interp(np.arange(N), np.arange(n) * hop, 10 ** (band_db / 20)).astype(np.float32)
    sos_b = butter(2, [700, 4000], 'bandpass', fs=SR, output='sos')
    band = sosfilt(sos_b, mus, axis=0).astype(np.float32)
    mus_d = (mus + band * (gb - 1)[:, None]) * gf[:, None]
    # 2026-12-07 保底：逐句检查，旁白比配乐高不到 16 LU 的句子，这一句期间配乐再压下去（前后 0.3 s 斜坡），保证没有一句被配乐盖住
    MIN_LU = 16.0; extra = np.zeros(N, np.float32)
    for sg in TL['segs']:
        if sg.get('kind') == 'sot': continue                 # 原声段没有旁白（原声下的配乐另有 −4 dB），不参与逐句保底
        a_, b_ = int(sg['start'] * SR), int((sg['start'] + sg['dur']) * SR)
        if b_ - a_ < SR: continue
        v_ = voice[a_:b_]
        d_ = MIN_LU - (meter.integrated_loudness(np.stack([v_, v_], 1)) - meter.integrated_loudness(mus_d[a_:b_] * 0.9))
        if not np.isfinite(d_) or d_ <= 0: continue
        r_ = int(0.3 * SR); x0, x1 = max(a_ - r_, 0), min(b_ + r_, N)
        w_ = np.clip(np.minimum(np.arange(x0, x1) - x0, x1 - np.arange(x0, x1)) / r_, 0, 1).astype(np.float32)
        extra[x0:x1] = np.maximum(extra[x0:x1], w_ * (d_ + 0.5))
    mus_d *= (10 ** (-extra / 20))[:, None]
    np.save(os.path.join(WORK, 'music', 'leveled_gain.npy'), (gf * 10 ** (-extra / 20))[::480])
    mix = mus_d * 0.9 + voice[:, None] + sot[:, None]
    # ---- 母带：线性增益到 −14 LUFS，峰值限制 −1.0 dBFS（软膝）
    mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
    lim = 10 ** (-1.0 / 20); kn = lim * 0.85
    mix = np.where(np.abs(mix) > kn, np.sign(mix) * (kn + (lim - kn) * np.tanh((np.abs(mix) - kn) / (lim - kn))), mix)
    sf.write(os.path.join(WORK, 'mix.wav'), mix.astype(np.float32), SR, subtype='PCM_24')
    # 自检（逐句）：每句旁白期间，旁白比配乐高多少；最小值写进 music/per_line.json
    per = []
    for sg in TL['segs']:
        a_, b_ = int(sg['start'] * SR), int((sg['start'] + sg['dur']) * SR)
        v_ = voice[a_:b_]; m_ = (mus_d * 0.9)[a_:b_]
        if b_ - a_ < SR or sg.get('kind') == 'sot' or not np.any(m_): continue
        per.append((sg['id'], round(meter.integrated_loudness(np.stack([v_, v_], 1)) - meter.integrated_loudness(m_), 1)))
    json.dump(per, open(os.path.join(WORK, 'music', 'per_line.json'), 'w'))
    w4 = int(0.4 * SR); k4 = N // w4
    ve = np.sqrt((voice[:k4 * w4].reshape(k4, w4) ** 2).mean(1)) + 1e-9; me = np.sqrt(((mus_d[:k4 * w4].mean(1) * 0.9).reshape(k4, w4) ** 2).mean(1)) + 1e-9
    on = 20 * np.log10(ve) > -38
    dd = 20 * np.log10(ve[on] / me[on])
    print('0.4 s 窗口（说话时）旁白 − 配乐：第 1 / 5 / 50 百分位 %.1f / %.1f / %.1f dB' % tuple(np.percentile(dd, [1, 5, 50])))
    print('逐句 旁白 − 配乐：最小', sorted(per, key=lambda x: x[1])[:5])
    # 画面用的配乐能量（每帧，0..1）
    m = mus_d.mean(1); hp = SR // FPS
    rms = np.sqrt(np.convolve(m ** 2, np.ones(hp) / hp, 'same'))[::hp]
    e = rms / (np.percentile(rms, 98) + 1e-9)
    json.dump(dict(beats=BEATS['beats'], energy=np.clip(e, 0, 1).round(3).tolist(), hits=BEATS['hits']),
              open(os.path.join(WORK, 'audio_feats.json'), 'w'))
    # 自检：说话时旁白比配乐高多少
    vm = np.abs(voice) > 10 ** (-35 / 20)
    lv = meter.integrated_loudness(np.stack([voice, voice], 1)[vm[:len(voice)]][:SR * 300]) if vm.sum() > SR else 0
    lm = meter.integrated_loudness((mus_d * 0.9)[vm][:SR * 300]) if vm.sum() > SR else 0
    print('mix', round(meter.integrated_loudness(mix), 2), 'LUFS', 'peak', round(20 * np.log10(np.abs(mix).max()), 2), 'dBFS',
          '| 说话时 旁白 − 配乐 ≈ %.1f LU' % (lv - lm))
