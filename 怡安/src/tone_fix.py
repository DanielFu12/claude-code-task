"""单字声调微调：整句识别听成别的字、声调又不够足的个别字，用 PSOLA 只改这一个字的音高走向，时长、音色不动。
python3 src/tone_fix.py WORK      # 原件备份在 WORK/vo/orig_tone/；之后重跑 audio_mix.py
"""
import sys, os, shutil
import numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
work = sys.argv[1]
# 句 id → [(起, 止, 起点抬高半音, 止点抬高半音)]（句内秒）
TONE = {'c2b': [(2.74, 3.05, 5.5, -.5)]}      # “上街卖报”的“卖”落调太平，听成“买报”
os.makedirs(work + '/vo/orig_tone', exist_ok=True)
for sid, L in TONE.items():
    f, o = f'{work}/vo/{sid}.wav', f'{work}/vo/orig_tone/{sid}.wav'
    if not os.path.exists(o): shutil.copy(f, o)
    y, sr = sf.read(o); sub = sf.info(o).subtype; m = y if y.ndim == 1 else y.mean(1); z = m.copy()
    for a, b, h0, h1 in L:
        i0, i1 = int((a - .4) * sr), int((b + .4) * sr); snd = parselmouth.Sound(m[i0:i1], sr)
        man = call(snd, 'To Manipulation', .01, 60, 350); pt = call(man, 'Extract pitch tier')
        out = call('Create PitchTier', 'n', 0, snd.duration)
        for k in range(1, call(pt, 'Get number of points') + 1):
            t = call(pt, 'Get time from index', k); v = call(pt, 'Get value at index', k); T = t + i0 / sr
            if a <= T <= b: v *= 2 ** ((h0 + (h1 - h0) * (T - a) / (b - a)) / 12)
            call(out, 'Add point', t, v)
        call([out, man], 'Replace pitch tier'); r = call(man, 'Get resynthesis (overlap-add)').values[0][:i1 - i0]
        t = np.arange(len(r)) / sr + i0 / sr; g = np.interp(t, [a - .015, a, b, b + .015], [0, 1, 1, 0])
        k = min(len(r), len(z) - i0); z[i0:i0 + k] = z[i0:i0 + k] * (1 - g[:k]) + r[:k] * g[:k]
    sf.write(f, z if y.ndim == 1 else np.repeat(z[:, None], y.shape[1], 1), sr, subtype=sub); print('tone', sid, L)
