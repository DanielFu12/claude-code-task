"""审片拼图：每个镜头抽一帧（合成后的画面）拼成大图。python3 src/rev.py 输出目录 份/总份 [m=中段|a=切入0.2秒|z=切走前0.2秒|数字=每隔几秒] [起秒 止秒]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
O, part, mode = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'm'; A, B = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, 1e9); O = os.path.abspath(O); os.makedirs(O, exist_ok=True); p, n = map(int, part.split('/')); sys.argv = ['x', 'work', 'x']
import film, cv2, numpy as np
from kit import HZ, FPS, NF
L = [(f'{s[3]["id"]} {s[2].replace("i:", "").split("/")[-1][:26]}', dict(m=(s[0] + s[1]) / 2, a=s[0] + .2, z=s[1] - .2)[mode], s[0]) for s in film.SH] if mode in 'maz' else [('', t, t) for t in np.arange(float(mode) / 2, film.TOTAL, float(mode))]
L = [x for x in L if A <= x[2] < B]; q = -(-len(L) // n); L = L[p * q:(p + 1) * q]
w, h, c = (480, 270, 5) if HZ else (270, 480, 9); per = c * (6 if HZ else 4)
for k in range(0, len(L), per):
    G = []
    for lab, t, _ in L[k:k + per]:
        im = cv2.resize(film.render(min(int(t * FPS), NF - 1)), (w, h), interpolation=cv2.INTER_AREA)[..., ::-1].copy(); b = np.zeros((18, w, 3), np.uint8); cv2.putText(b, f'{t:.1f} {lab}', (3, 13), 0, .42, (0, 255, 255), 1, cv2.LINE_AA); G.append(np.vstack([b, im]))
    G += [G[0] * 0] * (-len(G) % c); cv2.imwrite(f'{O}/{"h" if HZ else "v"}{mode}_{p}{k // per}.jpg', np.vstack([np.hstack(G[i:i + c]) for i in range(0, len(G), c)]), [cv2.IMWRITE_JPEG_QUALITY, 84])
