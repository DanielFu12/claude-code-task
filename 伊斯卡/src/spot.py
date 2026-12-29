"""指定时刻的成片画面拼图：ORIENT=h|v python3 src/spot.py 输出.jpg 秒 秒 …（横版每行 3 张、竖版每行 6 张）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
O, T = os.path.abspath(sys.argv[1]), [float(x) for x in sys.argv[2:]]
import film, cv2, numpy as np
from kit import HZ, FPS, NF
w, h, c = (800, 450, 3) if HZ else (400, 711, 6); G = []
for t in T:
    im = cv2.resize(film.render(min(int(t * FPS), NF - 1)), (w, h), interpolation=cv2.INTER_AREA)[..., ::-1].copy(); cv2.putText(im, f'{t:.1f}', (6, 18), 0, .55, (0, 255, 255), 1); G.append(im)
G += [G[0] * 0] * (-len(G) % c); cv2.imwrite(O, np.vstack([np.hstack(G[i:i + c]) for i in range(0, len(G), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
