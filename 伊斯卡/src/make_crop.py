"""从新闻照片里裁出只含本人的部分，免得旁白讲到某人时画面里还有别人的正脸。"""
from PIL import Image
D = 'assets/media/'
for a, b, (x0, y0, x1, y1) in [('c_i_tef_lathe2', 'c_i_stef_lathe2', (.505, .0, .925, 1)), ('c_i_iscar_mach', 'c_i_sign', (.004, .0, .205, .56)), ('c_i_tef_lobby', 'c_i_stef_lobby', (.0, .0, .46, 1))]:
    m = Image.open(D + a + '.jpg').convert('RGB'); W, H = m.size; m = m.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))); m.save(D + b + '.jpg', quality=95); print(b, m.size)
# 车刀照片：转 180 度，刀片落在画面右侧，左侧留给文字；照片上半截的内六角扳手印着别家牌子，换成同一块灰底（按四周底色拟合渐变，再贴回原图的颗粒）
import numpy as np, cv2
a = np.asarray(Image.open(D + 'c_t_lathe_tool.jpg').convert('RGB').rotate(180)).astype(np.float32); H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; u, v = x / W - .5, y / H - .5
m = np.zeros((H, W), np.uint8); m[int(.20 * H):int(.49 * H), int(.03 * W):int(.90 * W)] = 1; m[int(.10 * H):int(.47 * H), int(.82 * W):int(.90 * W)] = 1        # 扳手
bg = (m == 0) & (y < .54 * H); A = np.stack([np.ones_like(u), u, v, u * v, u * u, v * v, v ** 3, u * u * v], -1); q = bg & (x % 5 == 0) & (y % 5 == 0)
fit = np.stack([A @ np.linalg.lstsq(A[q], a[..., c][q], rcond=None)[0] for c in range(3)], -1); g = a - cv2.GaussianBlur(a, (0, 0), 12); g = np.clip(g[:int(.09 * H)], -9, 9); g = np.tile(np.concatenate([g, g[::-1]]), (H // (2 * len(g)) + 1, 1, 1))[:H]
k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 14)[..., None]; k = np.clip(k * 1.6, 0, 1); Image.fromarray(np.clip(a * (1 - k) + (fit + g) * k, 0, 255).astype(np.uint8)).save(D + 'lathe_tool_r.jpg', quality=95)
# 竖版的斯特夫侧影：天空向上补一截（上沿镜像），头顶让开章节栏，也不必放得太大
a = np.asarray(Image.open(D + 'c_i_tef_view.jpg').convert('RGB')); a = np.concatenate([a[1:67][::-1], a]); Image.fromarray(a[:572, 536:956]).resize((1260, 1716), Image.LANCZOS).save(D + 'tefview_v.jpg', quality=95)
