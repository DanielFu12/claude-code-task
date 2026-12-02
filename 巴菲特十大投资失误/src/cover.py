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
img = V.photo('buffett_1966', bw=True, neutral=True)                 # 1966 年 5 月：接手伯克希尔纺织厂的第二年
img = E.resize_hq(img, 1080, int(img.shape[0] * 1080 / img.shape[1]))[:1080]
ys = np.linspace(0, 1, 1080)[:, None, None]
m = np.clip((1 - ys) / 0.38, 0, 1) ** 1.5
f[0:1080] = f[0:1080] * (1 - m) + img * m * 0.92
old = (E.W, E.H); E.W, E.H = Wc, Hc                  # 文字函数按封面尺寸裁剪
E.draw_text(f, 'TEN COSTLY MISTAKES', 540, 1010, 'num', 26, E.GOLD, 1, 'c', track=0.5)
E.draw_text(f, '巴菲特十大投资失误', 540, 1135, 'serif_black', 96, E.IVORY, 1, 'c', track=0.06, glow=0.16)
E.hline(f, 400, 680, 1215, E.GOLD, 0.6)
E.draw_text(f, '他把犯过的错，写进了给股东的信里', 540, 1300, 'sans_med', 34, E.GOLD_HI, 1, 'c', track=0.06)
E.W, E.H = old
yy, xx = np.mgrid[:Hc, :Wc].astype(np.float32)          # 右上角压暗，保证角标清晰
f *= (1 - 0.6 * np.exp(-(((xx - 900) / 300) ** 2 + ((yy - 60) / 140) ** 2)))[..., None]
hud = E.Hud(frame_w=Wc); hud.draw(f, 1.0, 1.0)
Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HERE, '..', '封面_3x4.png'))
print('封面_3x4.png')
