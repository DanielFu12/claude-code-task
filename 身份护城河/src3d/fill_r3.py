# 隔帧渲染的三维镜头：用双向光流补出中间帧。python3 src3d/fill_r3.py <镜头_v|h> [步长，默认 2；3 = 每三帧真渲一帧]
import cv2, numpy as np, os, sys, json
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'r3', sys.argv[1]); n = json.load(open(os.path.join(D, 'info.json')))['n']; S = int(sys.argv[2]) if len(sys.argv) > 2 else 2; cv2.setNumThreads(1)
p = lambda i: os.path.join(D, '%05d.jpg' % i); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); k = 0
for i0 in range(0, n, S):
    miss = [i for i in range(i0 + 1, min(i0 + S, n)) if not os.path.exists(p(i))]
    if not miss or not os.path.exists(p(i0)): continue
    a = cv2.imread(p(i0)); b = cv2.imread(p(i0 + S)) if os.path.exists(p(i0 + S)) else None
    if b is None: [cv2.imwrite(p(i), a, [1, 95]) for i in miss]; continue
    ga, gb = cv2.cvtColor(a, 6), cv2.cvtColor(b, 6); H, W = ga.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f, g = dis.calc(ga, gb, None), dis.calc(gb, ga, None)
    for i in miss:
        w = (i - i0) / S; R = lambda im, fl, m: cv2.remap(im, xx - m * fl[..., 0], yy - m * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); cv2.imwrite(p(i), np.clip(R(a, f, w) * (1 - w) + R(b, g, 1 - w) * w, 0, 255).astype(np.uint8), [1, 95]); k += 1
print('fill', sys.argv[1], k, 'of', n)
