"""镜头切点检测：对初筛影片逐帧比较，写出每部片子的镜头边界 work/shots/NAME.json，供 material.py 按“锚点时刻”取整镜头。
python3 src/shots.py NAME …"""
import sys, os, json, subprocess
import numpy as np
os.makedirs('work/shots', exist_ok=True)
for n in sys.argv[1:]:
    o = f'work/shots/{n}.json'
    if os.path.exists(o): continue
    f = f'work/src_dl/scout/{n}.mp4'
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().rstrip(',')
    a, b = r.split('/'); fps = float(a) / float(b)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', 'scale=64:48,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    prev = None; D = []
    while True:
        x = p.stdout.read(64 * 48 * 3)
        if len(x) < 64 * 48 * 3: break
        c = np.frombuffer(x, np.uint8).astype(np.float32)
        D.append(0 if prev is None else np.abs(c - prev).mean()); prev = c
    D = np.array(D); cuts = [0.0]
    for i in range(1, len(D)):
        loc = np.median(D[max(0, i - 12):i + 13]) + 0.5
        if D[i] > 9 and D[i] > 4.0 * loc and i / fps - cuts[-1] > 0.4: cuts.append(round(i / fps, 3))
    cuts.append(round(len(D) / fps, 3))
    json.dump(cuts, open(o, 'w')); print(n, len(cuts), flush=True)
