# 隔帧渲染的三维镜头：用双向光流补出中间帧。python3 src3d/fill_r3.py <镜头_v|h>
import cv2, numpy as np, os, sys, json
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'r3', sys.argv[1]); n = json.load(open(os.path.join(D, 'info.json')))['n']; cv2.setNumThreads(1)
p = lambda i: os.path.join(D, '%05d.jpg' % i); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); k = 0
for i in range(1, n, 2):
    if os.path.exists(p(i)) or not os.path.exists(p(i - 1)): continue
    a = cv2.imread(p(i - 1)); b = cv2.imread(p(i + 1)) if os.path.exists(p(i + 1)) else None
    if b is None: cv2.imwrite(p(i), a, [1, 95]); continue
    ga, gb = cv2.cvtColor(a, 6), cv2.cvtColor(b, 6); H, W = ga.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f, g = dis.calc(ga, gb, None), dis.calc(gb, ga, None)
    A = cv2.remap(a, xx - 0.5 * f[..., 0], yy - 0.5 * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B = cv2.remap(b, xx - 0.5 * g[..., 0], yy - 0.5 * g[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    o = np.clip((A + B) / 2, 0, 255).astype(np.uint8)
    cv2.imwrite(p(i), o, [1, 95]); k += 1
print('fill', sys.argv[1], k, 'of', n)
