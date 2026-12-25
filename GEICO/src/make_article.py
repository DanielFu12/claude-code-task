"""横版用的 1951 年文章裁片：左半留空给字，报纸放在右侧（避开角标），字不压在报纸字上"""
from PIL import Image; import numpy as np
im = np.asarray(Image.open('assets/media/article1951.png').convert('RGB')); K = 1675 / 1005; W, T = 770, 128; H = 1080 - T
for n, (x0, y0, w) in dict(head=(88, 8, 814), profit=(350, 936, 274), end=(622, 838, 274), face=(97, 284, 256)).items():
    h = w * H / W; c = Image.fromarray(im[int(y0 * K):int((y0 + h) * K), int(x0 * K):int((x0 + w) * K)]).resize((W, H), Image.LANCZOS)
    o = np.zeros((1080, 1920, 3), np.float32) + np.array([10, 13, 20]); a = np.minimum(np.clip(np.arange(W) / 5, 0, 1)[None, :], np.clip(np.arange(H) / 5, 0, 1)[:, None])[..., None]
    o[T:, 1920 - W:] = np.asarray(c) * a + o[T:, 1920 - W:] * (1 - a); Image.fromarray(o.astype(np.uint8)).save(f'assets/media/article_{n}.jpg', quality=94)
# 竖版：上半报纸（让开章节栏与角标），下半留空给字；画窗 1080×1471
W, T, H = 1000, 266, 710
for n, (x0, y0, w) in dict(head=(88, 8, 814), profit=(350, 1008, 274), end=(622, 936, 274), face=(97, 296, 256)).items():
    h = w * H / W; c = Image.fromarray(im[int(y0 * K):int((y0 + h) * K), int(x0 * K):int((x0 + w) * K)]).resize((W, H), Image.LANCZOS)
    o = np.zeros((1471, 1080, 3), np.float32) + np.array([10, 13, 20]); o[T:T + H, 40:40 + W] = np.asarray(c); Image.fromarray(o.astype(np.uint8)).save(f'assets/media/article_{n}_v.jpg', quality=94)
