"""价签镜头：去掉价签底部三个手写货号字母（横版字幕正好压在上面）。价格“6.50 → 5.00”原样不动。
python3 src/make_tag.py → assets/clips/money47_tag.mp4"""
import cv2, numpy as np, subprocess
c = cv2.VideoCapture('../伯克希尔/work_clips/money47_428.mp4'); X0, X1, Y0, Y1 = 250, 318, 357, 386
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '622x408', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', 'assets/clips/money47_tag.mp4'], stdin=subprocess.PIPE)
while True:
    ok, f = c.read()
    if not ok: break
    r = f[Y0:Y1, X0:X1].astype(float); y = r.mean(2); w = np.median(r[y > np.percentile(y, 60)], axis=0); yy, xx = np.mgrid[Y0:Y1, X0:X1]
    m = ((y < w.mean() - 6) & (np.hypot(xx - 281, yy - 308) < 80)).astype('u1'); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), 'u1')).astype(float), (3, 3), 0)[..., None]   # 用价签自己的白色盖住字迹
    f[Y0:Y1, X0:X1] = (r * (1 - m) + w * m).round().astype('u1'); p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
