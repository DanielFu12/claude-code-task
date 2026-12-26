"""辛内格尔原声：特写原片的嘴正好落在字幕区。特写段缩到 0.72 倍、上移，四周用同一画面虚化补满；中景段原样放大。只动取景，不动声音与时长。
python3 src/reframe_sinegal.py  （cut_sot.py 之后跑一次；源文件另存 sot_sinegal_raw.mp4）"""
import subprocess, os, numpy as np, cv2
R, O = 'work_clips/sot_sinegal_raw.mp4', 'work_clips/sot_sinegal.mp4'
if not os.path.exists(R): os.rename(O, R)
WIDE = [(0, 1.95), (5.80, 10.43)]                                # 这两段是中景，不缩
r = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', R, '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-i', R, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', O], stdin=subprocess.PIPE)
fw, fh = 1290, 772; x0, y0 = 315, -8
m = np.zeros((1080, 1920), np.float32); m[0:y0 + fh - 70, x0 + 70:x0 + fw - 70] = 1; m = cv2.GaussianBlur(m, (0, 0), 34)[..., None]
n = 0
while True:
    b = r.stdout.read(1420 * 850 * 3)
    if len(b) < 1420 * 850 * 3: break
    f = np.frombuffer(b, np.uint8).reshape(850, 1420, 3); t = n / 30; n += 1
    if any(a <= t < z for a, z in WIDE): g = cv2.resize(f[25:824], (1920, 1080), interpolation=cv2.INTER_CUBIC)
    else:
        s = cv2.resize(f, (240, 136)); bg = cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(s, 0, 0, 40, 40, cv2.BORDER_REPLICATE), (0, 0), 22), (1920, 1080)).astype(np.float32) * .55
        p = cv2.resize(f, (fw, fh), interpolation=cv2.INTER_AREA); full = np.zeros((1080, 1920, 3), np.float32); full[0:y0 + fh, x0:x0 + fw] = p[-y0:]; g = (bg * (1 - m) + full * m).astype(np.uint8)
    w.stdin.write(g.tobytes())
w.stdin.close(); print('帧', n, w.wait())
