"""审片拼图：每个镜头取若干时刻真渲染一帧，按时间排成拼图。ORIENT=v|h python3 src/review.py 起秒 止秒 每张列数 [每镜头取样位置,逗号分隔 0–1] → work/rv/<朝向>_NN.jpg"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from multiprocessing import Pool
import film
from kit import W, H, HZ, FPS, key_of
a, b, n = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); PS = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '0.6').split(',')]
T = [(s[0] + (s[1] - s[0]) * p, s[2], s[3]['id']) for s in film.SH if s[1] > a and s[0] < b for p in PS]
if os.environ.get('ONLY'): Q = os.environ['ONLY'].split(); T = [x for x in T if any(q == x[1].split('/')[-1].replace('.mp4', '') + '#' + x[2] or q == x[1].split('/')[-1].replace('.mp4', '') for q in Q)]
w = 2400 // n; h = int(w * H / W)
def g(x):
    t, r, i = x
    if not r.startswith('i:') and not (key_of(r) and os.path.exists(f"work_clips/{key_of(r)['key']}.mp4")): im = np.zeros((h, w, 3), np.uint8)
    else: im = cv2.resize(film.render(int(t * FPS)), (w, h), interpolation=cv2.INTER_AREA)
    im = im.copy(); cv2.putText(im, f'{int(t // 60)}:{t % 60:04.1f} {i} {r.split("/")[-1][:26]}', (4, 13), 0, .4, (255, 255, 0), 1, cv2.LINE_AA); return im
if __name__ == '__main__':
    os.makedirs('work/rv', exist_ok=True); rows = 5 if HZ else 3; k = n * rows
    with Pool(int(os.environ.get("P", 4))) as p: R = p.map(g, T, chunksize=4)
    for j in range(0, len(R), k):
        q = R[j:j + k] + [np.zeros((h, w, 3), np.uint8)] * (k - len(R[j:j + k])); S = np.vstack([np.hstack(q[m:m + n]) for m in range(0, k, n)]); f = f'work/rv/{"h" if HZ else "v"}_{int(a):03d}_{j // k:02d}.jpg'; cv2.imwrite(f, S[..., ::-1], [1, 82]); print(f)
