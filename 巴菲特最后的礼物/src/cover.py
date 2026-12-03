"""3:4 封面（1080×1440）：2026 年感恩节信的一页（“善意会复利”那句金色高亮）+ 片名 + 右上角品牌角标。用法：python3 src/cover.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import video as V
import engine as E

Wc, Hc = 1080, 1440
f = (V.BASE[:Hc] * 1.0).copy()
old = (E.W, E.H); E.W, E.H = Wc, Hc                  # 文字函数按封面尺寸裁剪
txt = ('Last Thanksgiving I wrote that kindness is costless but also priceless. A year later, I would only add that '
       '[it compounds, and at a better rate than anything Charlie and I ever bought.]')
V.draw_letter(f, txt, 2026, 80, 240, 920, 99.0, 1.0, size=44, t_text=0.0, t_mark=0.0, mark_dur=0.1)
E.draw_text(f, 'THE FINAL GIFT', 540, 1010, 'num', 26, E.GOLD, 1, 'c', track=0.5)
E.draw_text(f, '巴菲特最后的礼物', 540, 1140, 'serif_black', 104, E.IVORY, 1, 'c', track=0.06, glow=0.16)
E.hline(f, 400, 680, 1220, E.GOLD, 0.6)
E.draw_text(f, '他的最后两封感恩节信', 540, 1305, 'sans_med', 36, E.GOLD_HI, 1, 'c', track=0.1)
E.W, E.H = old
f *= V.VIGNETTE[:Hc]
yy, xx = np.mgrid[:Hc, :Wc].astype(np.float32)          # 右上角压暗，保证角标清晰
f *= (1 - 0.6 * np.exp(-(((xx - 900) / 300) ** 2 + ((yy - 60) / 140) ** 2)))[..., None]
hud = E.Hud(frame_w=Wc); hud.draw(f, 1.0, 1.0)
Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HERE, '..', '封面_3x4.png'))
print('封面_3x4.png')
