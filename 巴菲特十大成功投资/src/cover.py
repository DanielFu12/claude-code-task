"""3:4 封面（1080×1440）：上方黑白肖像，下方片名，右上角品牌角标。用法：python3 src/cover.py"""
import os, sys
os.environ['ORIENT'] = 'v'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import video as V
import engine as E
Wc, Hc = 1080, 1440
f = np.full((Hc, Wc, 3), 0.012, np.float32)
img = V.photo('buffett_portrait', bw=True, neutral=True)
img = E.resize_hq(img, 1080, 1080)
ys = np.linspace(0, 1, 1080)[:, None, None]
m = np.clip((1 - ys) / 0.38, 0, 1) ** 1.5
f[0:1080] = f[0:1080] * (1 - m) + img * m * 0.92
old = (E.W, E.H); E.W, E.H = Wc, Hc                  # 文字函数按封面尺寸裁剪
E.draw_text(f, '1951 — 2016', 540, 1010, 'corm_semi', 36, E.GOLD, 1, 'c', track=0.3)
E.draw_text(f, '巴菲特十大成功投资', 540, 1135, 'serif_semi', 96, E.IVORY, 1, 'c', track=0.06, glow=0.16)
E.draw_text(f, 'TEN GREAT INVESTMENTS', 540, 1202, 'corm', 26, E.GREY, 1, 'c', track=0.5)
E.hline(f, 400, 680, 1240, E.GOLD, 0.6)
E.draw_text(f, '十笔投资，一以贯之：只在好球区挥棒', 540, 1310, 'serif_reg', 34, E.GOLD_HI, 1, 'c', track=0.06)
E.W, E.H = old
yy, xx = np.mgrid[:Hc, :Wc].astype(np.float32)          # 右上角压暗，保证角标清晰
f *= (1 - 0.6 * np.exp(-(((xx - 900) / 300) ** 2 + ((yy - 60) / 140) ** 2)))[..., None]
hud = E.Hud(frame_w=Wc); hud.draw(f, 1.0, 1.0)
Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HERE, '..', '封面_3x4.png'))
print('封面_3x4.png')
