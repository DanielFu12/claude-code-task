"""中间一段的补录：先念一大段正文热身，再念“上文 + 改动句 + 下文”，热身和上下文都丢掉（第 01 期补芒格一句时加）。
python3 src/tts_mid.py WORK 热身首句 热身末句 改动句 [k=0]      例：python3 src/tts_mid.py work c1 c7 p6 0
短段补录（tts_patch.py）是“刚开口”的状态：音低三四个半音，用 pitch 参数抬上去，音色又变了；热身三分钟后再念，音高和音色才接得上。
只合成并输出 WORK/vo_mid/<k>/ 下的逐句 wav + meta.json 和同文对比数据，不改 WORK/vo。"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SPEED
from tts import synth
from tts_chunks import split_lines, TXT, leak
from tts_single import line_pitch
import librosa
SR = 48000; W, w0, w1, B = sys.argv[1:5]; k = int(sys.argv[5]) if len(sys.argv) > 5 else 0
IDS = [l[0] for l in LINES]; i = IDS.index(B); warm = IDS[IDS.index(w0):IDS.index(w1) + 1]; ALL = warm + IDS[i - 2:i + 2]
out = os.path.join(W, 'vo_mid', '%s_%d' % (B, k)); os.makedirs(out, exist_ok=True); mp3, js, wav = (os.path.join(out, 'take.' + e) for e in ('mp3', 'json', 'wav')); text = ''.join(TXT[x] for x in ALL)
if not os.path.exists(js): json.dump(synth(text, mp3, tag='mid:%s:%d' % (B, k), voice_settings={'speed': SPEED}), open(js, 'w'), ensure_ascii=False)
if not os.path.exists(wav): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav], check=True)
words = json.load(open(js)); n = sum(len(x[0]) for x in words); y, _ = sf.read(wav); print('候选 %d：%d 字请求，时间戳 %d 字，%.1f 秒' % (k, len(text), n, len(y) / SR))
if n < .97 * len(text): sys.exit('时间戳不完整（可用 align_dtw.py 补）')
P = split_lines(y, SR, words, ALL); M = {}; VO = json.load(open(W + '/vo.json'))
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); mf = lambda x: librosa.feature.mfcc(y=x.astype(np.float32), sr=SR, n_mfcc=20)[1:].mean(1)
for x in ALL:
    a, m = P[x]; sf.write(os.path.join(out, x + '.wav'), a.astype(np.float32), SR); M[x] = m
    if x == B or x in warm[:-3]: continue
    o = sf.read(os.path.join(W, 'vo', x + '.wav'))[0]; q = VO[x]['speech']; so, sn = o[int(q[0] * SR):int(q[1] * SR)], a[int(m['speech'][0] * SR):int(m['speech'][1] * SR)]
    print('%s 音高差（成品−新）%+.2f 半音  语速比 %.3f  响度差 %+.2f  音色距离 %.1f' % (x, 12 * np.log2(line_pitch(o, SR) / line_pitch(a, SR)), len(sn) / len(so), db(so) - db(sn), np.linalg.norm(mf(so) - mf(sn))))
json.dump(M, open(os.path.join(out, 'meta.json'), 'w'), ensure_ascii=False); print(B, M[B]['dur'], M[B]['speech'], '切句', leak(P[B][0], SR, M[B]['speech'][0]))
