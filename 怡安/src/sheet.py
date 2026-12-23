"""拼图审片：python3 src/sheet.py 输出.jpg 列数 文件[@秒] …"""
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image, ImageDraw
out, n, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; w, h = 2400 // n, int(2400 // n * .5625)
def g(k):
    f, _, t = F[k].partition('@'); o = f'work/t/sh_{os.getpid()}_{k}.jpg'
    if f.endswith(('jpg', 'png', 'jpeg')): im = Image.open(f).convert('RGB')
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-ss', t or '0.7', '-i', f, '-frames:v', '1', o])
        if not os.path.exists(o): return None
        im = Image.open(o).convert('RGB'); os.remove(o)
    im.thumbnail((w - 4, h - 4)); return im
R = list(P(4).map(g, range(len(F)))); S = Image.new('RGB', (n * w, ((len(F) - 1) // n + 1) * (h + 16))); d = ImageDraw.Draw(S)
for k, im in enumerate(R):
    x, y = k % n * w, k // n * (h + 16)
    if im: S.paste(im, (x, y + 14))
    d.text((x + 3, y + 1), os.path.basename(F[k]).replace('.mp4', '')[:int(w / 6.3)], fill='yellow')
S.save(out, quality=82)
