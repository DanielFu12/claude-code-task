"""人像照片放到画面右侧（横版）/右上（竖版），四周淡入深色底，左边和下方留给文字；人像本身不改动"""
from PIL import Image; import numpy as np
BG = np.array([10, 13, 20], np.float32)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def go(src, out, W, H, w, x0, y0, fl, fb, ft=1, *_):
    im = Image.open(src).convert('RGB'); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    o = np.zeros((H, W, 3), np.float32) + BG; h2, w2 = min(h, H - y0), min(w, W - x0); a = a[:h2, :w2]
    m = (sm(np.arange(w2) / fl)[None] * sm((h2 - np.arange(h2)) / fb)[:, None] * sm((np.arange(h2) + 1) / ft)[:, None])[..., None]
    o[y0:y0 + h2, x0:x0 + w2] = a * m + BG * (1 - m); Image.fromarray(o.astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94)
go('assets/media/buffett15.jpg', 'buffett15_h', 1920, 1080, 1060, 1040, 178, 300, 200, 60)
go('assets/media/buffett_ku.jpg', 'buffettku_h', 1920, 1080, 880, 1040, 110, 360, 200, 90)
