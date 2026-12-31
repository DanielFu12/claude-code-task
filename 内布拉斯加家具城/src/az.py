"""把 rev.py 的“切入 a / 切走 z”两套拼图并成对照图（只留影片镜头），一张图看 70 多个镜头。
ORIENT=h|v python3 src/az.py 目录"""
import sys, os
O = os.path.abspath(sys.argv[1]); sys.path.insert(0, 'src'); sys.argv = ['x', 'work', 'x']
import glob, cv2, numpy as np
o = 'h' if os.environ.get('ORIENT', 'v') == 'h' else 'v'
def cells(m):
    R = []
    for f in sorted(glob.glob(f'{O}/{o}{m}_*.jpg')):
        im = cv2.imread(f); c = 5 if o == 'h' else im.shape[1] // CW; w = im.shape[1] // c; h = CH_
        R += [im[y:y + h, x * w:(x + 1) * w] for y in range(0, im.shape[0], h) for x in range(c)]
    return [r for r in R if r[:16].max() > 120]
f0 = cv2.imread(sorted(glob.glob(f'{O}/{o}a_*.jpg'))[0]); CW = 480 if o == 'h' else 240; CH_ = 288 if o == 'h' else f0.shape[0] // 3
A, Z = cells('a'), cells('z'); print(len(A), len(Z)); G = []
for a, z in zip(A, Z):
    p = np.vstack([a, z[18:]]); p = cv2.resize(p, None, fx=.55 if o == 'h' else .8, fy=.55 if o == 'h' else .8, interpolation=cv2.INTER_AREA); G.append(p)
c, per = (9, 54) if o == 'h' else (12, 48)
for k in range(0, len(G), per):
    g = G[k:k + per]; g += [g[0] * 0] * (-len(g) % c); cv2.imwrite(f'{O}/az_{k // per}.jpg', np.vstack([np.hstack(g[i:i + c]) for i in range(0, len(g), c)]), [1, 86])
