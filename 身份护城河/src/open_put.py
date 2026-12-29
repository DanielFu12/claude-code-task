"""第一次出片、后面还没有画面时用：把 open_fit.py 调好的开头直接装进 WORK/vo，不回填原起点，停顿按 BREAK 自然排。
python3 src/open_put.py WORK（先跑 open_fit.py，不加 --write）"""
import sys, os, json, shutil
import numpy as np, soundfile as sf
W = sys.argv[1]; F = W + '/vo_open/fit'; N = json.load(open(F + '/fit.json'))['meta']; V = json.load(open(W + '/vo.json')); B = W + '/vo_open/orig'
if os.path.exists(B): sys.exit('已装过')
os.makedirs(B); shutil.copy(W + '/vo.json', B)
for i, m in N.items(): shutil.copy('%s/vo/%s.wav' % (W, i), B); shutil.copy('%s/%s.wav' % (F, i), '%s/vo/%s.wav' % (W, i)); V[i] = m
json.dump(V, open(W + '/vo.json', 'w'), ensure_ascii=False, indent=0)
for i in V:          # 每句开头 25 毫秒淡入，压掉上一句留下的底噪台阶
    p = '%s/vo/%s.wav' % (W, i); y, sr = sf.read(p); k = min(int(.025 * sr), int(max(0, V[i]['speech'][0]) * sr)); y[:k] *= np.linspace(0, 1, k) ** 2; sf.write(p, y.astype(np.float32), sr)
print('已装入', ' '.join(N))
