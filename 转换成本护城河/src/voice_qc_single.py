"""整条录音旁白的一致性验收：逐句 Praat 音高 → 60 秒滑窗（步长 30 秒）中位数；同时给出每分钟谐噪比、逐句响度趋势。
python3 src/voice_qc_single.py WORK"""
import sys, os, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
WORK = sys.argv[1]; ids = [l[0] for l in LINES]
T = []; F = []; D = []; ys = []; t = 0.0
for lid in ids:
    y, sr = sf.read(os.path.join(WORK, 'vo', lid + '.wav')); ys.append(y)
    p = call(parselmouth.Sound(y, sr), 'To Pitch', 0.01, 70, 260).selected_array['frequency']; p = p[p > 0]
    lo, hi = np.percentile(p, [20, 80]); f = float(np.exp(np.mean(np.log(p[(p >= lo) & (p <= hi)]))))   # 与 tts_single.line_pitch 相同
    T.append(t + len(y) / sr / 2); F.append(f); D.append(20 * np.log10(np.sqrt(np.mean(y ** 2)))); t += len(y) / sr
T, F, D = map(np.array, (T, F, D)); st = 12 * np.log2(F / np.median(F))
win = [(a, np.median(st[(T >= a) & (T < a + 60)]), np.median(D[(T >= a) & (T < a + 60)])) for a in np.arange(0, T[-1] - 20, 30)]
print('全片逐句音高中位数 %.1f Hz' % np.median(F))
print('窗口起点  音高st  响度dB')
for a, s, d in win: print('  %4.0fs   %+5.2f   %+5.2f' % (a, s, d - np.median(D)))
snd = parselmouth.Sound(np.concatenate(ys), sr)
hnr = [call(call(snd.extract_part(a, min(a + 60, snd.duration)), 'To Harmonicity (cc)', 0.01, 75, 0.1, 1.0), 'Get mean', 0, 0) for a in np.arange(0, snd.duration - 20, 60)]
s_ = [w[1] for w in win]; d_ = [w[2] for w in win]
print('60 秒窗音高范围 %.2f 半音；斜率 %+.2f 半音/分；窗响度范围 %.2f dB；HNR/分 %s' % (max(s_) - min(s_), np.polyfit(T / 60, st, 1)[0], max(d_) - min(d_), ' '.join('%.1f' % h for h in hnr)))
adj = np.abs(np.diff(st)); print('相邻句音高差：中位 %.2f、90%% 分位 %.2f 半音' % (np.median(adj), np.percentile(adj, 90)))
# 切句检查：首字时间戳之前若有“一截声音 + ≥0.1 秒静音”，就是上一句的句尾字被切过来了（第 03 期 07:02 的“值”）
import json
vo = json.load(open(os.path.join(WORK, 'vo.json'))); leak = []
for lid in ids[1:]:
    y, sr = sf.read(os.path.join(WORK, 'vo', lid + '.wav')); h = int(0.01 * sr)
    seg = y[int(0.012 * sr):int(max(0.02, vo[lid]['speech'][0] - 0.08) * sr)]
    d = np.array([20 * np.log10(np.sqrt(np.mean(seg[p:p + h] ** 2)) + 1e-9) for p in range(0, len(seg) - h, h)])
    if len(d) > 12 and d[:4].max() > -40 and (d < -44).sum() >= 10: leak.append(lid)
print('切句检查：' + ('句首带上一句尾巴 → ' + ' '.join(leak) if leak else '0 处'))
