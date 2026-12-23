"""两人各自的授权照片并排（中间分开，不做合成合影）。照片本身只裁切、转黑白。"""
from PIL import Image; import numpy as np
G = '../GEICO/assets/media/'
m = Image.open(G + 'munger.jpg').convert('RGB'); b = Image.open(G + 'buffett10.jpg').convert('RGB')
def fit(im, W, H, cx, cy, z):
    w = im.width / z; h = w * H / W
    if h > im.height: h = im.height; w = h * W / H
    x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS)
for n, W, H, vert in (('pair_h', 1920, 1080, 0), ('pair_v', 1080, 1471, 1)):
    c = Image.new('RGB', (W, H), (10, 13, 20)); g = 10; pw = (W - g) // 2; ph, y = (900, 250) if vert else (H, 0)
    A = fit(m, pw, ph, .385, .30 if not vert else .315, 2.0 if not vert else 2.25); B = fit(b, pw, ph, .5, .42, 1.0)
    c.paste(A.convert('L').convert('RGB'), (0, y)); c.paste(B.convert('L').convert('RGB'), (W - pw, y)); a = np.asarray(c).astype(float); yy = np.arange(H)
    k = np.clip((H - yy) / (H * .34), 0, 1) ** 1.1 if not vert else np.clip((y + ph - yy) / 240, 0, 1) * np.clip((yy - y) / 120, 0, 1)
    a = a * k[:, None, None] + np.array([10, 13, 20]) * (1 - k[:, None, None]); Image.fromarray(a.astype('uint8')).save(f'assets/media/{n}.jpg', quality=94)
