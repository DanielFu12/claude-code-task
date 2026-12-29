"""一批短片各取一帧（中段）拼成带名字的联系表：python3 src/tiles.py 输出.jpg 列数 片段…  （A=起点比例，默认 .5）"""
import sys, os, subprocess, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
o, nc, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; A = float(os.environ.get('A', .5)); w, h = (288, 200) if nc >= 8 else (400, 260)
def one(f):
    if f.endswith(('.jpg', '.png')): im = cv2.imread(f)
    else:
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 1)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d * A:.2f}', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '3', '-'], capture_output=True).stdout; im = cv2.imdecode(np.frombuffer(r, np.uint8), 1) if r else None
    if im is None: return np.zeros((h, w, 3), np.uint8)
    k = min(w / im.shape[1], (h - 18) / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); G = np.zeros((h, w, 3), np.uint8); G[18:18 + im.shape[0], (w - im.shape[1]) // 2:(w - im.shape[1]) // 2 + im.shape[1]] = im
    cv2.putText(G, os.path.splitext(os.path.basename(f))[0][:34], (3, 13), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); return G
with ThreadPoolExecutor(4) as e: T = list(e.map(one, F))
while len(T) % nc: T.append(np.zeros((h, w, 3), np.uint8))
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + nc]) for i in range(0, len(T), nc)]), [1, 80]); print(o, len(F))
