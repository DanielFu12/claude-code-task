"""把一张 360° 全景照片做成“举起手机，原地转一圈”的画面（H04 连麦画面里店主那一格用）。
原图：Flickr heiwa4126《Tsukiji outer market: Namiyoke street》，CC BY 2.0，1024×512（作者只公开到这个尺寸）→ work/src_dl/flickr/pano_street.jpg
做法：等距柱状投影 → 普通镜头视角（中间 560 像素宽约 50°），先端稳，再匀速转 360°，回到起点；手持的轻微晃动用固定的正弦曲线。能认出的店名先在原图上虚化。
用法：python3 research/全景转一圈.py <开始转的秒数> <转完的秒数> <总秒数>"""
import sys, os, subprocess, cv2, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(HERE, 'work', 'src_dl', 'flickr')
P = cv2.imread(os.path.join(D, 'pano_street.jpg')); PH, PW = P.shape[:2]
SIGN = [(153, 198, 222, 234), (586, 220, 608, 276), (618, 244, 630, 286), (528, 196, 546, 236), (500, 224, 532, 242), (16, 206, 66, 224), (38, 230, 76, 252), (982, 224, 1018, 262), (672, 256, 684, 282), (524, 296, 538, 312), (256, 220, 292, 244)]     # 能读出店名的招牌
E0 = 'show' in sys.argv
def blur(p):
    for x0, y0, x1, y1 in SIGN:
        r = p[y0:y1, x0:x1].copy(); b = cv2.GaussianBlur(p, (0, 0), 5)[y0:y1, x0:x1]
        m = np.zeros(r.shape[:2], np.float32); m[3:-3, 3:-3] = 1; m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]; p[y0:y1, x0:x1] = (r * (1 - m) + b * m).astype(np.uint8)
    return p
W, H, FPS = 1920, 1080, 30; F = 560 / 2 / np.tan(np.radians(50) / 2)
X, Y = np.meshgrid(np.arange(W) - W / 2, np.arange(H) - H / 2)
def view(p, yaw, pitch, roll=0.0):
    c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); x, y = X * c - Y * s, X * s + Y * c; n = np.sqrt(x * x + y * y + F * F); x, y, z = x / n, y / n, F / n
    a = np.radians(pitch); y2 = y * np.cos(a) - z * np.sin(a); z2 = y * np.sin(a) + z * np.cos(a)
    lon = np.arctan2(x, z2) + np.radians(yaw); lat = np.arcsin(np.clip(y2, -1, 1)); k = p.shape[1] / PW
    mx = ((lon / (2 * np.pi) + .5) % 1) * PW * k; my = (lat / np.pi + .5) * PH * k
    return cv2.remap(p, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
if __name__ == '__main__':
    if E0: cv2.imwrite(sys.argv[2], cv2.resize(P, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)); sys.exit()
    a, b, T = map(float, sys.argv[1:4]); p = cv2.resize(blur(P), None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', os.path.join(D, 'pano_turn.mp4')], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        t = i / FPS; u = min(1, max(0, (t - a) / (b - a))); e = 0.12; g = u * u / (2 * e * (1 - e)) if u < e else (1 - (1 - u) ** 2 / (2 * e * (1 - e)) if u > 1 - e else (u - e / 2) / (1 - e))
        q.stdin.write(view(p, 40 + 360 * g + 0.7 * np.sin(t * 1.7), -1 + 0.8 * np.sin(t * 2.3 + 1), 0.6 * np.sin(t * 1.9)).tobytes())
    q.stdin.close(); q.wait()
