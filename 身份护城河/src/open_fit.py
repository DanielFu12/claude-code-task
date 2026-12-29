"""把 tts_open.py 选定的候选装进时间线：python3 src/open_fit.py WORK 候选目录 开头末句 [倍速=1.02] [--write]
倍速微调（WSOLA，≤3%）→ 音高只修慢趋势（±25 秒中位，≤1.4 半音）→ 整体增益对齐主体响度 → 每句回到原来的起点（差值在句间停顿里消化，停顿不短于 0.35 秒）。
不加 --write 只输出到 WORK/vo_open/fit/ 和试听；加 --write 备份后写入 WORK/vo、vo.json。"""
import sys, os, json, subprocess, shutil, time, numpy as np, soundfile as sf
WORK, C, LAST = sys.argv[1:4]; X = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4][0].isdigit() else 1.02; WR = '--write' in sys.argv; sys.argv = sys.argv[:2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES
from tts_single import line_pitch, shift_line
SR = 48000; IDS = [l[0] for l in LINES]; n = IDS.index(LAST) + 1; B = IDS[:n]; REST = IDS[n:]
VO = json.load(open(f'{WORK}/vo.json')); M = json.load(open(f'{C}/meta.json')); TL = {s['id']: s for s in json.load(open(f'{WORK}/timeline.json'))['segs']}
rd = lambda i: sf.read(f'{WORK}/vo/{i}.wav')[0]; db = lambda y: 20 * np.log10(np.sqrt(np.mean(y ** 2)))
F = f'{WORK}/vo_open/fit'; os.makedirs(F, exist_ok=True)
ref = np.median([line_pitch(rd(i), SR) for i in REST]); lref = np.median([db(rd(i)) for i in REST]); Y = {}; N = {}
for i in B:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{C}/{i}.wav', '-af', 'atempo=%g' % X, '-ar', str(SR), '-c:a', 'pcm_f32le', f'{F}/{i}.wav'], check=True); Y[i] = sf.read(f'{F}/{i}.wav')[0]
    k = 1 / X; m = json.loads(json.dumps(M[i])); m['dur'] = len(Y[i]) / SR; m['speech'] = [v * k for v in m['speech']]; m['chars'] = [[c, a * k, b * k] for c, a, b in m['chars']]
    N[i] = m
t = np.array([TL[i]['start'] + N[i]['dur'] / 2 for i in B]); st = np.array([12 * np.log2(line_pitch(Y[i], SR) / ref) for i in B])
tr = np.array([np.median(st[abs(t - x) <= 25]) for x in t]); CAP = float(os.environ.get('CAP', 1.4)); co = np.clip(-0.3 - tr, -CAP, CAP)   # 目标比主体低 0.3：开头语气更扬，中位数会偏高
for k, i in enumerate(B):
    if abs(co[k]) > .02: Y[i] = shift_line(Y[i], SR, co[k])
g = 10 ** ((lref - np.median([db(Y[i]) for i in B])) / 20)
for i in B: Y[i] = Y[i] * g; sf.write(f'{F}/{i}.wav', Y[i].astype(np.float32), SR)
print('音高微调 半音：' + ' '.join('%s%+.2f→%+.2f' % (i, a, a + b) for i, a, b in zip(B, st, co)), ' 增益 %+.1f dB 峰值 %.2f' % (20 * np.log10(g), max(abs(Y[i]).max() for i in B)))
# 起点：第一个发声字对齐原位置；停顿 < 0.35 秒时顺延
pos = {}; prev = None
for i in B + [REST[0]]:
    s = TL[i]['start'] + VO[i]['speech'][0]; pos[i] = max(s, prev + .35) if prev else s; prev = pos[i] + (N[i]['speech'][1] - N[i]['speech'][0]) if i in N else 0
pos[B[0]] = TL[B[0]]['start'] + N[B[0]]['speech'][0]
starts = {i: pos[i] - (N[i] if i in N else VO[i])['speech'][0] for i in pos}
print('停顿 新/旧：' + ' '.join('%s→%s %.2f/%.2f' % (a, b, pos[b] - pos[a] - (N[a]['speech'][1] - N[a]['speech'][0]), TL[b]['start'] + VO[b]['speech'][0] - TL[a]['start'] - VO[a]['speech'][1]) for a, b in zip(B, B[1:] + REST[:1])))
json.dump(dict(meta=N, starts=starts), open(f'{F}/fit.json', 'w'), ensure_ascii=False)
if WR:
    from script import BREAK
    bk = f'{WORK}/vo_open/backup_' + time.strftime('%H%M%S'); os.makedirs(bk); shutil.copy(f'{WORK}/vo.json', bk); shutil.copy(f'{WORK}/timeline.json', bk)
    for a, b in zip(B, B[1:] + REST[:1]):
        shutil.copy(f'{WORK}/vo/{a}.wav', bk); shutil.copy(f'{F}/{a}.wav', f'{WORK}/vo/{a}.wav')
        VO[a] = dict(N[a]); VO[a]['adv'] = round(starts[b] - BREAK.get(b, 0.0) - starts[a] - 0.002, 5)   # 少 2 毫秒，免得章节句首被取整推到下一拍
    json.dump(VO, open(f'{WORK}/vo.json', 'w'), ensure_ascii=False, indent=0); print('已写入，备份在', bk)
