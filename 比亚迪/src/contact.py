"""审片联系表：本地影片按间隔抽帧，带时间码。python3 src/contact.py 名[:间隔秒[:起-止]] … → work/sheets/<名>_N.jpg"""
import sys, glob, subprocess, concurrent.futures as cf
import numpy as np, cv2
def one(a):
    q = a.split(':'); n = q[0]; f = [x for x in glob.glob(f'work/src_dl/{n}.*') if not x.endswith('.part')][0]; st = float(q[1]) if len(q) > 1 else 4
    a0, b0 = (float(v) for v in q[2].split('-')) if len(q) > 2 else (0, 1e9)
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split(); w, h = [int(x) for x in p[0].split(',')[:2]]; d = min(float(p[1]), b0) - a0
    W = 300; H = int(W * h / w) // 2 * 2; H = min(H, 300)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', '-skip_frame', 'nokey' if st >= 5 else 'default', '-ss', str(a0), '-i', f, '-t', str(d), '-vf', f'fps=1/{st},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); per = 8 * max(1, 1500 // H); out = []
    for p in range(0, len(F), per):
        k = F[p:p + per]; G = np.zeros((((len(k) - 1) // 8 + 1) * H, 8 * W, 3), np.uint8)
        for j, im in enumerate(k):
            im = im.copy(); s = f'{a0 + (p + j + .5) * st:.0f}'; cv2.rectangle(im, (0, 0), (52, 20), (0, 0, 0), -1); cv2.putText(im, s, (3, 16), 0, .55, (0, 255, 255), 1, cv2.LINE_AA); r, c = divmod(j, 8); G[r * H:r * H + H, c * W:c * W + W] = im
        o = f'work/sheets/{n}_{p // per}.jpg'; cv2.imwrite(o, G, [1, 78]); out.append(o)
    return n, f'{w}x{h} {d:.0f}s', out
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, sys.argv[1:]): print(r, flush=True)
