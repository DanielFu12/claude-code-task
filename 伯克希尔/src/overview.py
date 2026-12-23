"""短片总览：每条取 4 帧排一行。python3 src/overview.py 输出名 前缀…"""
import sys, glob, os, subprocess, concurrent.futures as cf
import numpy as np, cv2
fs = [f for p in sys.argv[2:] for f in sorted(glob.glob(f'work/src_dl/{p}*')) if not f.endswith('.part')]
def one(f):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split(); w, h = [int(x) for x in p[0].split(',')[:2]]; d = float(p[1]); R = []
    for u in (.1, .37, .63, .9):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(d * u), '-i', f, '-frames:v', '1', '-vf', 'scale=300:168', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        R.append(np.frombuffer(raw, np.uint8).reshape(168, 300, 3).copy() if len(raw) == 151200 else np.zeros((168, 300, 3), np.uint8))
    G = np.hstack(R); cv2.rectangle(G, (0, 0), (300, 22), (0, 0, 0), -1); cv2.putText(G, f'{os.path.basename(f)[:18]} {w}x{h} {d:.0f}s', (3, 16), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); return G
with cf.ThreadPoolExecutor(4) as ex: L = list(ex.map(one, fs))
if len(L) % 2: L.append(np.zeros_like(L[0]))
for p in range(0, len(L), 16): cv2.imwrite(f'work/sheets/ov_{sys.argv[1]}_{p // 16}.jpg', np.vstack([np.hstack(L[j:j + 2]) for j in range(p, min(p + 16, len(L)), 2)]), [1, 80])
print(len(fs))
