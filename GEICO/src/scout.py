"""素材初筛：把 archive.org 上的影片（低码率版）下载到 work/src_dl/scout，按固定间隔抽帧拼成带时间码的联系表，供逐条审片选段。
python3 src/scout.py 名称=标识/文件[@间隔秒] …"""
import sys, os, subprocess, urllib.parse, concurrent.futures as cf
import numpy as np, cv2
D = 'work/src_dl/scout'; S = 'work/sheets'

def one(a):
    name, rest = a.split('=', 1); step = 5.0
    if '@' in rest: rest, step = rest.rsplit('@', 1); step = float(step)
    f = os.path.join(D, name + '.mp4')
    if not os.path.exists(f):
        subprocess.run(['curl', '-sL', '--retry', '3', '-o', f + '.part', 'https://archive.org/download/' + urllib.parse.quote(rest)], check=True)
        os.replace(f + '.part', f)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps=1/{step},scale=256:192', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 192, 256, 3)
    per = 60
    for p in range(0, len(F), per):
        G = np.zeros((6 * 192, 10 * 256, 3), np.uint8)
        for k, im in enumerate(F[p:p + per]):
            im = im.copy(); t = (p + k + 0.5) * step
            cv2.rectangle(im, (0, 0), (62, 20), (0, 0, 0), -1); cv2.putText(im, f'{t:.0f}', (3, 16), 0, 0.55, (0, 255, 255), 1, cv2.LINE_AA)
            r, c = divmod(k, 10); G[r * 192:r * 192 + 192, c * 256:c * 256 + 256] = im
        cv2.imwrite(os.path.join(S, f'{name}_{p // per}.jpg'), G, [1, 80])
    return name, len(F), os.path.getsize(f) // 1000000

if __name__ == '__main__':
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, sys.argv[1:]): print(r, flush=True)
