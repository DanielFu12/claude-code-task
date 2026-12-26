"""混音（docs/旁白一致性与自然衔接.md 第二节 6）：旁白（WORK/vo/<id>.wav）按时间线落位 + 原创配乐（WORK/music/score_raw.wav）→ WORK/mix.wav
同时输出 WORK/audio_feats.json（节拍、每帧配乐能量），供画面里的光效呼吸与节拍脉冲使用。

  · 旁白：每句切片的“发声起点”（vo.json 的 lead）对准时间线上的 start；段内切片首尾相接，就是原来那一条录音；
    整条旁白过 70 Hz 高通、2.2:1 轻压缩，保持干声：不加房间混响、不垫噪底（2026-12-12 用户反馈旁白“像在小房间里录的”：
    原来那层 RT60 0.6 s 的人工混响实际湿声 0.3、直达/混响只有 9.5 dB，句间停顿里拖着一层房间声）；
  · 配乐：保留配乐自身的起伏（各章只做 ±3 dB 内的宽松校平），闪避放在最后一步（压缩之后）：人声时全频 −12 dB、人声频段（700 Hz–4 kHz）再 −5 dB；
    提前 0.15 s 开始压，保持 0.9 s（句间短停顿不放开），起 80 ms、放 550 ms；重拍前后不闪避，句中点题只半闪避；
  · 母带：线性增益到 −14 LUFS + 峰值限制（−1.0 dBFS），不用动态 loudnorm。
  · 原声（五段：芒格 2022 年每日期刊股东会三段、辛内格尔 2005 年 ABC 专访、巴菲特 2026 年 CNBC 专访）：单独一轨，80 Hz 高通，不压缩、不加混响，响度对齐旁白；原声下配乐再压 5 dB。
python3 src/audio_mix.py WORK
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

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


if __name__ == '__main__':
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    voice = np.zeros(N, np.float32); sot = np.zeros(N, np.float32); sotm = np.zeros(N, np.float32)
    sot_parts = []
    for s in TL['segs']:
        if s.get('kind') == 'sot':                          # 巴菲特原声：不进旁白的压缩（它本来就是真实录音），单独一轨
            y, sr = sf.read(os.path.join(WORK, 'sot', s['id'][4:] + '.wav'), dtype='float32')
            y = sosfilt(butter(2, 80, 'highpass', fs=SR, output='sos'), y).astype(np.float32)    # 80 Hz 高通：去低频嗡声
            p = int(round((s['start'] - s['lead']) * SR)); sot_parts.append((p, y)); continue
        y, sr = sf.read(os.path.join(WORK, 'vo', s['id'] + '.wav'), dtype='float32')
        if y.ndim > 1: y = y.mean(1)
        p = int(round((s['start'] - VO[s['id']]['lead']) * SR))
        e = min(p + len(y), N); voice[max(p, 0):e] += y[max(-p, 0):e - p]
    voice = sosfilt(butter(2, 70, 'highpass', fs=SR, output='sos'), voice).astype(np.float32)
    voice = compress(voice).astype(np.float32)
    # 不加房间混响、不垫噪底：豆包合成的旁白本身就是干净的干声，纪录片旁白应当贴耳、干燥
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
    # 2026-12-24 新配乐：各曲自己的起伏就是故事的起伏，不再按章校平。放开时比旁白低 5 LU，说话时再压到低 13 LU 左右
    t_all = np.arange(N) / SR; mus *= 10 ** ((lv_ - 5.0 - meter.integrated_loudness(mus)) / 20); from kit import WT, S, E; FIN = S('c7g') - .03; LOGO = TL['chapters']['end'][0] + 2.0
    # 尾声：巴菲特并排写的两种护城河说完，配乐屏一口气；“一盒年年涨价的糖，一根四十年不涨价的热狗”全奏；这句话说完的七秒全部放出来；预告和原声退后，片尾 logo 落在最后一个重拍上
    g0, g1 = E('c7g'), S('p1')
    lift = np.interp(t_all, [E('c7e') - .6, E('c7e') + .8, E('c7f') + .6, E('c7f') + 3, FIN - .15, FIN, g0, g0 + .35, g1 - .5, g1 + .4, E('sot_amex') - .1, E('sot_amex') + .5, LOGO, LOGO + 1.5, LOGO + 4.1, LOGO + 4.5], [0, -3.0, -3.0, -5.5, -7.0, 2.5, 1.5, 3.2, 3.2, 0, 0, 2.0, 2.4, 1.0, 1.0, 5.0]).astype(np.float32); mus *= (10 ** (lift / 20))[:, None]
    # 原声前后把全奏让低；徒弟和师傅合并、规模经济共享两处：先收再放
    ti = TL['chapters']['title'][0]; kt = [(0, 0), (ti - .7, 0), (ti - .1, 1), (ti, 5), (ti + 2.6, 5), (ti + 2.9, 0)]
    for a_, b_ in ((S('sot_titan'), E('sot_titan')), (S('sot_sinegal'), E('sot_sinegal')), (S('sot_culture'), E('sot_culture')), (S('sot_price'), E('sot_price'))): kt += [(a_ - .6, 0), (a_ + .5, -3), (b_, -3), (b_ + .7, 0)]
    for q in ('c2h', 'c3h'): kt += [(S(q) - .9, 0), (S(q) - .15, -3.5), (S(q) - .03, 2.2), (S(q) + 3, 2.2), (S(q) + 6, 0)]
    kt.sort(); l2 = np.interp(t_all, [k[0] for k in kt], [k[1] for k in kt]).astype(np.float32); mus *= (10 ** (l2 / 20))[:, None]
    # ---- 闪避（最后一步）：人声活动 → 提前 0.15 s、保持 0.9 s、起 80 ms / 放 550 ms
    hop = 240; rate = SR / hop; n = N // hop
    act = (np.abs((voice + sot)[:n * hop]).reshape(-1, hop).max(1) > 10 ** (-42 / 20)).astype(np.float32)
    from scipy.ndimage import maximum_filter1d
    look = int(0.15 * rate); hold = int(0.45 * rate)
    act = np.roll(act, -look); act = maximum_filter1d(act, hold, origin=-(hold // 2))
    act = smooth(act, 0.12, 0.75, rate)
    tt = np.arange(n) / rate
    # v3：只有大重拍短暂放开闪避（重拍前后约 0.35 s，冲一下就收回）；落在字上的轻点不放开，旁白始终在上面
    for h in BEATS['hits']:
        act *= 1 - 0.5 * np.clip((tt - h + .12) / .1, 0, 1) * np.clip(1 - (tt - h - .55) / .9, 0, 1)      # 重拍前 0.1 秒让开，顶出来，约 1.4 秒收回
    act *= 1 - .85 * np.clip((tt - g0) / .3, 0, 1) * np.clip((g1 - .1 - tt) / .35, 0, 1)      # 旁白收住的两秒：让全奏放出来
    sm = smooth(sotm[:n * hop].reshape(-1, hop).max(1), 0.3, 0.8, rate)
    full_db = -7.0 * act - 6.0 * np.clip(sm * 1.2, 0, 1); band_db = -3.0 * act          # v4：说话时中频少压一点，配乐不发闷     # v3：配乐更饱满，人声下多压一些；原声下再低 4 dB
    gf = np.interp(np.arange(N), np.arange(n) * hop, 10 ** (full_db / 20)).astype(np.float32)
    gb = np.interp(np.arange(N), np.arange(n) * hop, 10 ** (band_db / 20)).astype(np.float32)
    sos_b = butter(2, [700, 4000], 'bandpass', fs=SR, output='sos')
    band = sosfilt(sos_b, mus, axis=0).astype(np.float32)
    mus_d = (mus + band * (gb - 1)[:, None]) * gf[:, None]
    # 2026-12-15 用户反馈配乐仍偏大：句间、片名卡、章节卡上配乐冒起来比旁白还响（片名卡处约 −6 LUFS）。
    # 给配乐加一道上限：400 ms 短时电平不超过“旁白说话时电平 − 6 dB”，起 50 ms、放 600 ms
    vrms = 20 * np.log10(np.sqrt(np.mean(voice[vact] ** 2)) + 1e-9)
    ceil = vrms - 1.5
    e2 = (mus_d ** 2).mean(1)[:n * hop].reshape(-1, hop).mean(1)
    w = int(0.4 * rate); env = 10 * np.log10(np.convolve(e2, np.ones(w) / w, 'same') + 1e-12)
    ceil = ceil + np.maximum(lift[::hop][:n], 0) + np.where(tt > FIN, 3.0, 0)      # 尾声里不压重拍
    over = smooth(np.maximum(env - ceil, 0.0), 0.05, 0.6, rate)
    gc = np.interp(np.arange(N), np.arange(n) * hop, 10 ** (-over / 20)).astype(np.float32)
    mus_d *= gc[:, None]; gf = gf * gc
    # 逐句保底：旁白比配乐高不到 14 LU 的句子，这一句期间配乐再压下去（前后 0.3 s 斜坡）
    ex = np.zeros(N, np.float32); r_ = int(.3 * SR)
    for sg in TL['segs']:
        a_, b_ = int(sg['start'] * SR), int((sg['start'] + sg['dur']) * SR)
        if sg.get('kind') == 'sot' or b_ - a_ < SR: continue
        d_ = 10.5 - (meter.integrated_loudness(np.stack([voice[a_:b_]] * 2, 1)) - meter.integrated_loudness(mus_d[a_:b_]))
        if not np.isfinite(d_) or d_ <= 0: continue
        x0, x1 = max(a_ - r_, 0), min(b_ + r_, N); q = np.arange(x0, x1); ex[x0:x1] = np.maximum(ex[x0:x1], np.clip(np.minimum(q - x0, x1 - q) / r_, 0, 1) * d_)
    g_ = 10 ** (-ex / 20); mus_d *= g_[:, None]; gf = gf * g_
    np.save(os.path.join(WORK, 'music', 'leveled_gain.npy'), gf[::480])
    mix = mus_d + voice[:, None] + sot[:, None]
    # ---- 母带：线性增益到 −14 LUFS，峰值限制 −1.0 dBFS（软膝）
    mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
    lim = 10 ** (-1.0 / 20); kn = lim * 0.85
    mix = np.where(np.abs(mix) > kn, np.sign(mix) * (kn + (lim - kn) * np.tanh((np.abs(mix) - kn) / (lim - kn))), mix)
    sf.write(os.path.join(WORK, 'music', 'mus_d.wav'), mus_d.astype(np.float32)[:, :], SR, subtype='PCM_16')
    sf.write(os.path.join(WORK, 'mix.wav'), mix.astype(np.float32), SR, subtype='PCM_24')
    # 画面用的配乐能量（每帧，0..1）
    m = mus_d.mean(1); hp = SR // FPS
    rms = np.sqrt(np.convolve(m ** 2, np.ones(hp) / hp, 'same'))[::hp]
    e = rms / (np.percentile(rms, 98) + 1e-9)
    json.dump(dict(beats=BEATS['beats'], energy=np.clip(e, 0, 1).round(3).tolist(), hits=BEATS['hits']),
              open(os.path.join(WORK, 'audio_feats.json'), 'w'))
    # 自检：说话时旁白比配乐高多少
    vm = np.abs(voice) > 10 ** (-35 / 20)
    lv = meter.integrated_loudness(np.stack([voice, voice], 1)[vm[:len(voice)]][:SR * 300]) if vm.sum() > SR else 0
    lm = meter.integrated_loudness(mus_d[vm][:SR * 300]) if vm.sum() > SR else 0
    print('mix', round(meter.integrated_loudness(mix), 2), 'LUFS', 'peak', round(20 * np.log10(np.abs(mix).max()), 2), 'dBFS',
          '| 说话时 旁白 − 配乐 ≈ %.1f LU' % (lv - lm))
    # 逐句自检：旁白比配乐高多少（低于 12 LU 的列出来）
    per = []
    for sg in TL['segs']:
        a_, b_ = int(sg['start'] * SR), int((sg['start'] + sg['dur']) * SR); m_ = mus_d[a_:b_]
        if sg.get('kind') == 'sot': print('原声', sg['id'], '− 配乐 %.1f LU' % (meter.integrated_loudness(np.stack([sot[a_:b_]] * 2, 1)) - meter.integrated_loudness(m_))); continue
        per.append((round(meter.integrated_loudness(np.stack([voice[a_:b_]] * 2, 1)) - meter.integrated_loudness(m_), 1), sg['id']))
    per.sort(); print('逐句 旁白 − 配乐：最小', per[:6], '最大', per[-3:])
