"""按间隔抽帧拼联系表：python3 src/look.py 影片 输出.jpg 起 止 间隔 [列数]"""
import sys, subprocess, numpy as np, cv2
f, o, a, b, st = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]); nc = int(sys.argv[6]) if len(sys.argv) > 6 else 10
w, h = (256, 192) if nc >= 9 else (360, 220)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', f, '-an', '-vf', f'fps=1/{st}:round=down,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); R = (len(F) + nc - 1) // nc; G = np.zeros((R * h, nc * w, 3), np.uint8)
for k, im in enumerate(F):
    im = im.copy(); t = a + (k + .5) * st; cv2.rectangle(im, (0, 0), (66, 20), (0, 0, 0), -1); cv2.putText(im, f'{t:g}', (3, 16), 0, .52, (0, 255, 255), 1, cv2.LINE_AA); r, c = divmod(k, nc); G[r * h:r * h + h, c * w:c * w + w] = im
cv2.imwrite(o, G, [1, 78]); print(o, len(F))
