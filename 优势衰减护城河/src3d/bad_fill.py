# 找出光流补坏的中间帧（动作太快，正反两向补出来的图对不上）：python3 src3d/bad_fill.py <镜头_v|h> [阈值] [步长]  → 打印帧号，逗号分隔（本期主体是冰，折射光斑本来就对不上，阈值放宽 5 倍，只抓真正走坏的动作）
import cv2, numpy as np, os, sys, json
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'r3', sys.argv[1]); th = 5 * (float(sys.argv[2]) if len(sys.argv) > 2 else 12); n = json.load(open(os.path.join(D, 'info.json')))['n']; S = int(sys.argv[3]) if len(sys.argv) > 3 else 2; cv2.setNumThreads(1)
p = lambda i: os.path.join(D, '%05d.jpg' % i); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); bad = []
for i in range(0, n - S, S):
    a, b = cv2.imread(p(i)), cv2.imread(p(i + S)); d = cv2.absdiff(a, b).max(2)
    if (d > 30).sum() < 200: continue
    a, b = a[::2, ::2], b[::2, ::2]; ga, gb = cv2.cvtColor(a, 6), cv2.cvtColor(b, 6); H, W = ga.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f, g = dis.calc(ga, gb, None), dis.calc(gb, ga, None)
    A = cv2.remap(a, xx - 0.5 * f[..., 0], yy - 0.5 * f[..., 1], 1, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, xx - 0.5 * g[..., 0], yy - 0.5 * g[..., 1], 1, borderMode=cv2.BORDER_REPLICATE)
    e = cv2.erode((cv2.absdiff(A, B).max(2) > 45).astype(np.uint8), np.ones((3, 3))).sum()
    if e > th: bad += range(i + 1, i + S)
print(','.join(map(str, bad)))
