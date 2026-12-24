"""原声画面：CNBC 专访里的巴菲特。源片下方的台标字幕条已由 cut_sot.py 裁掉；这里按横竖两版各自摆位，下半部留黑给字幕与波形。
切到双人镜头时只取巴菲特一侧（制作宪章 三.1 REFRAME），切点逐帧检测。→ work_clips/sot_<名>_h.mp4、_v.mp4"""
import subprocess, sys, json
import numpy as np, cv2
FPS = 30
def read(f, w=1920, h=752):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-an', '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: return
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
def two(f):
    """双人镜头：右侧椅子换成沙发与相框，左侧出现主持人的浅色外套"""
    g = f[420:740, 20:560].astype(int); return (g.min(2) > 150).mean() > .10
def place(f, d, o):
    W, H, oy, ph = (1920, 1080, 44, 752) if o == 'h' else (1080, 1470, 215, 900); ar = W / ph
    if d: ch = 372 if o == 'h' else 470; cw = ch * ar; x0 = 1920 - cw; y0 = 752 - ch - (60 if o == 'h' else 0)
    else: ch = 752; cw = min(ch * ar, 1920); x0 = 0 if o == 'h' else min(max(1100 - cw / 2, 0), 1920 - cw); y0 = 0
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, ph / ch, -y0 * ph / ch]]); q = cv2.warpAffine(f, M, (W, ph), flags=cv2.INTER_CUBIC).astype(np.float32)
    a = np.ones(ph, np.float32); n = 130; a[-n:] = np.linspace(1, 0, n) ** .8; a[:70] = np.linspace(.2, 1, 70)
    out = np.empty((H, W, 3), np.float32); out[:] = (11, 14, 20); out[oy:oy + ph] = q * a[:, None, None] + np.float32([11, 14, 20]) * (1 - a[:, None, None]); return out.clip(0, 255).astype(np.uint8)
for n in sys.argv[1:] or ('good', 'attacks', 'sexy', 'trick', 'decider'):
    P = {}
    for o, (W, H) in dict(h=(1920, 1080), v=(1080, 1470)).items():
        P[o] = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', f'work_clips/sot_{n}_{o}.mp4'], stdin=subprocess.PIPE)
    D = []
    for f in read(f'work_clips/sot_{n}.mp4'):
        d = two(f); D.append(d)
        for o in P: P[o].stdin.write(place(f, d, o).tobytes())
    for p in P.values(): p.stdin.close(); p.wait()
    c = [i for i in range(1, len(D)) if D[i] != D[i - 1]]; print(n, len(D), '帧；切点', [round(i / FPS, 2) for i in c], '双人' if D[0] else '单人', flush=True)
