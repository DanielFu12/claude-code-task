"""人像照片放进留空底图：横版在右、竖版下移（头顶让开章节栏），四周淡入深色底。人像本身不改动，只缩放、摆位、边缘淡出"""
from PIL import Image; import numpy as np
BG = np.array([10, 13, 20], np.float32)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def go(src, out, W, H, w, x0, y0, side, ext=1.0, lo=.42):
    """side = 照片左右两边背景的取色条（占宽比例）；四周用同一背景色接出去，再整体向外渐暗"""
    im = Image.open(src).convert('RGB'); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32); h2 = min(h, H - y0); a = a[:h2]; n = int(w * side)
    top = int(h * .38); cl_, cr = np.median(a[:top, :n], (0, 1)), np.median(a[:top, -n:], (0, 1)); X = np.arange(W)[None, :, None]; Y = np.arange(H)[:, None, None]
    bg = cl_ + (cr - cl_) * np.clip((X - x0) / w, 0, 1); o = np.broadcast_to(bg, (H, W, 3)).copy(); x, y = np.arange(w), np.arange(h2)
    m = (sm(x / (w * .10))[None] * sm((w - x) / (w * .10))[None] * sm((y + 1) / (h * .05))[:, None])[..., None]; o[y0:y0 + h2, x0:x0 + w] = a * m + o[y0:y0 + h2, x0:x0 + w] * (1 - m)
    cx, cy = x0 + w / 2, y0 + h * .42; d = np.sqrt(((X - cx) / (w * .74 * ext)) ** 2 + ((Y - cy) / (h * .66 * ext)) ** 2); v = 1 - sm((d - lo) / (1 - lo)); v = v * sm((y0 + h2 - 4 - Y) / (h * .24))
    o = o * v + BG * (1 - v); Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94)
def fade(src, out, W, H, w, x0, y0, L=.2, R=.12, T=.08, B=.2):
    """照片四边直接淡入深色底，不接出背景色（背景杂的照片用）"""
    im = Image.open(src).convert('RGB'); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32); h2 = min(h, H - y0); a = a[:h2]; w2 = min(w, W - x0); a = a[:, :w2]
    x, y = np.arange(w2), np.arange(h2); m = sm(x / (w * L))[None] * (sm((x0 + w2 - x - x0) / (w * R))[None] if R else 1) * sm((y + 1) / (h * T))[:, None] * sm((h2 - y) / (h * B))[:, None]; m = m[..., None]
    o = np.broadcast_to(BG, (H, W, 3)).copy(); o[y0:y0 + h2, x0:x0 + w2] = a * m + BG * (1 - m); Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94)
if __name__ == '__main__':
    M = 'assets/media/c_p_'
    for s, n, d, k in (('eitan', 'eitan', .09, dict(ext=1.75, lo=.12)), ('stef77', 'stef', .05, {}), ('stef_k', 'stefk', .06, {})):
        go(M + s + '.jpg', n + '_h', 1920, 1080, 690, 1120, 120, d, **k); go(M + s + '.jpg', n + '_v', 1080, 1471, 700, 190, 190, d, **k)
    s = 'assets/media/c_i_stef_lathe2.jpg'; fade(s, 'stefl_h', 1920, 1080, 860, 1060, 40, .22, 0, .05, .2); fade(s, 'stefl_v', 1080, 1471, 1080, 0, 150, .1, 0, .07, .25)      # 斯特夫在特芬的老车床前（先跑 make_crop.py）
    s = 'assets/media/c_i_sign.jpg'; fade(s, 'sign_h', 1920, 1080, 640, 1180, 90, .07, .12, .04, .3); fade(s, 'sign_v', 1080, 1471, 900, 90, 190, .1, .1, .05, .3)      # 特芬厂区机床上的 ISCAR 标牌
    s = 'assets/media/c_i_stef_lobby.jpg'; fade(s, 'steflob_h', 1920, 1080, 760, 1130, 60, .12, .1, .05, .2); fade(s, 'steflob_v', 1080, 1471, 900, 90, 190, .1, .1, .05, .3)
