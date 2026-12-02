"""分章音高校平（宪章 三.2：拉平长文本的音高漂移）：3.0 音色按章整录，个别章整体偏高。
逐句测 pYIN 中位基频，按章算相对开场的半音差；超过 1 个半音的章，用 Praat PSOLA（Change gender，共振峰与时长不变）把该章各句整体移回到开场附近。
在 voice_build.py 之后、timeline.py 之前运行：python3 src/pitch_level.py WORK"""
import sys, os, json
import numpy as np, soundfile as sf, librosa, parselmouth
from parselmouth.praat import call
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import VO_LINES as LINES, spoken as _spoken   # 可口可乐第二版：含片尾预告一句
work = sys.argv[1]
TOL = 0.3          # 美国运通：章与章之间偏差超过 0.3 个半音就找平（原 1.0）
def f0med(y, sr):
    f0, _, _ = librosa.pyin(librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000), fmin=60, fmax=300, sr=16000, frame_length=1024, hop_length=160)
    return float(np.nanmedian(f0))
med = {}; chs = {}
vo = json.load(open(os.path.join(work, 'vo', 'vo.json')))
# 可口可乐第三版（先做单句校正，再量各章）：个别句子音高明显跳出（“那他为什么一直没卖？”接口两次合成都读到中位约 185–205 Hz，比前后高 6–8 个半音、响 3–4 dB），
# 单句用 PSOLA 下移（共振峰与时长不变）并降一点增益，保留问句自然的上扬。(半音, dB)
LINE_ADJUST = {'s39': (-3.5, -2.5)}
for i, (st_, g_) in (LINE_ADJUST.items() if not os.environ.get('PASS2') else []):
    p = os.path.join(work, 'vo', i + '.wav')
    snd = parselmouth.Sound(p)
    man = call(snd, 'To Manipulation', 0.01, 60, 400)
    pt = call(man, 'Extract pitch tier')
    call(pt, 'Multiply frequencies', 0, snd.duration, float(2 ** (st_ / 12)))
    call([man, pt], 'Replace pitch tier')
    y = call(man, 'Get resynthesis (overlap-add)').values.T.squeeze()[:snd.values.shape[1]] * 10 ** (g_ / 20)
    sf.write(p, np.clip(y, -1, 1).astype(np.float32), int(snd.sampling_frequency), subtype='PCM_16')
    print(f'单句校正 {i}: {st_:+.1f} 半音, {g_:+.1f} dB')

for l in LINES:      # 美国运通：只量有声部分（与 voice_check.py 同一口径），章内取逐句中位数的中位数
    y, sr = sf.read(os.path.join(work, 'vo', l[0] + '.wav')); y = y if y.ndim == 1 else y.mean(1)
    m = vo[l[0]]; med[l[0]] = f0med(y[int(m['lead'] * sr):int((m['lead'] + m['dur']) * sr)], sr); chs.setdefault(l[1], []).append(l[0])
ref = np.median([np.median([med[i] for i in ids]) for ids in chs.values()])
     # 美国运通：以各章中位数的中位数为参考（全篇居中）
report = {}
for ch, ids in chs.items():
    cm = np.median([med[i] for i in ids]); st = 12 * np.log2(cm / ref)
    report[ch] = round(float(st), 2)
    if abs(st) <= TOL: continue
    target_ratio = 2 ** (-st / 12)                                # 美国运通：整章移回参考（用户要求全篇音色一致、不漂移）
    for i in ids:
        p = os.path.join(work, 'vo', i + '.wav')
        snd = parselmouth.Sound(p)
        # 美国运通：用 Manipulation 把每个音高点乘同一个比例（PSOLA，时长与共振峰不变），移动量精确；
        # 不用 Change gender（它按 Praat 自己估的中位数换算，遇到倍频误差会移过头）
        man = call(snd, 'To Manipulation', 0.01, 60, 300)
        pt = call(man, 'Extract pitch tier')
        call(pt, 'Multiply frequencies', 0, snd.duration, float(target_ratio))
        call([man, pt], 'Replace pitch tier')
        new = call(man, 'Get resynthesis (overlap-add)')
        y = new.values.T.squeeze()[:snd.values.shape[1]]; sf.write(p, y.astype(np.float32), int(new.sampling_frequency), subtype='PCM_16')
    print(f'{ch}: {st:+.2f} 半音 → 移 {12 * np.log2(target_ratio):+.2f}', flush=True)
json.dump(report, open(os.path.join(work, 'vo', 'pitch_level.json'), 'w'))
print('各章相对参考（修正前）', report)

# 美国运通：逐章响度找平（分章合成，各章整体响度差到 1.8 dB）：每章有声部分 RMS 中位数移到全篇中位数，整章一个增益
rms = {}
for l in LINES:
    y, sr = sf.read(os.path.join(work, 'vo', l[0] + '.wav')); m = vo[l[0]]
    s_ = y[int(m['lead'] * sr):int((m['lead'] + m['dur']) * sr)]
    rms[l[0]] = 20 * np.log10(np.sqrt(np.mean(s_ ** 2)) + 1e-9)
cm = {ch: float(np.median([rms[i] for i in ids])) for ch, ids in chs.items()}
g_ref = float(np.median(list(cm.values())))
for ch, ids in chs.items():
    g = g_ref - cm[ch]
    if abs(g) < 0.15: continue
    for i in ids:
        p = os.path.join(work, 'vo', i + '.wav'); y, sr = sf.read(p)
        sf.write(p, np.clip(y * 10 ** (g / 20), -1, 1).astype(np.float32), sr, subtype='PCM_16')
print('逐章响度找平（dB）', {ch: round(g_ref - v, 2) for ch, v in cm.items()})


# 可口可乐第三版：找平后再量一遍、再平一次（第一遍的量法与 voice_check 略有出入，两遍后各章相差 < 0.5 半音）；第二遍不重复单句校正
if not os.environ.get('PASS2'):
    os.environ['PASS2'] = '1'
    os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), work])
