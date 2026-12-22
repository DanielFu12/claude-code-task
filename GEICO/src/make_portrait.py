"""竖版引语卡用的巴菲特肖像：人像缩小放右上，四周淡入深色，引语落在脸的下方，不压脸"""
from PIL import Image; import numpy as np
im = Image.open('assets/media/buffett15.jpg').convert('RGB'); w = 960; h = round(w * im.height / im.width)
a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32); X0 = 1080 - w + 60
o = np.zeros((1471, 1080, 3), np.float32) + np.array([10, 13, 20])
mx = np.clip(np.arange(w) / 260, 0, 1); my = np.clip((h - np.arange(h)) / 330, 0, 1); m = ((mx * mx * (3 - 2 * mx))[None] * (my * my * (3 - 2 * my))[:, None])[..., None]
n = 1080 - X0; o[:h, X0:] = (a * m + o[0, 0] * (1 - m))[:, :n]; Image.fromarray(o.astype(np.uint8)).save('assets/media/buffett15_v.jpg', quality=94)
