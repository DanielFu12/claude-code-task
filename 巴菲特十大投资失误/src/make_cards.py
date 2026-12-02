"""生成德克斯特、通用再保险两段的“付出的伯克希尔股票”示意卡（不是股票凭证的仿制品，右下角标注“示意”）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
F = lambda n, s: ImageFont.truetype(os.path.join(ROOT, 'fonts', n + '.ttf'), s)
W, H = 1600, 960
GOLD = (201, 168, 106); GOLD_D = (120, 98, 60); IVORY = (236, 228, 212); SOFT = (160, 150, 132)

CARDS = {
    'dexter': ('25,203', '1993', '支付给德克斯特鞋业的卖方'),
    'genre': ('272,200', '1998', '增发用于收购通用再保险'),
}


def spaced(d, xy, s, font, fill, track, anchor='ms'):
    w = sum(d.textlength(ch, font=font) for ch in s) + track * (len(s) - 1)
    x = xy[0] - w / 2
    for ch in s:
        d.text((x, xy[1]), ch, font=font, fill=fill, anchor='ls'); x += d.textlength(ch, font=font) + track


for key, (num, year, line) in CARDS.items():
    rng = np.random.default_rng(len(num))
    base = np.full((H, W, 3), 22, np.float32)
    yy, xx = np.mgrid[:H, :W]
    base += 10 * np.exp(-(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2))[..., None]   # 中间略亮
    base += rng.normal(0, 2.2, (H, W, 1))                                                                   # 纸面颗粒
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for m, wd, col in [(40, 3, GOLD), (54, 1, GOLD_D)]:                                                   # 双线金框
        d.rectangle([m, m, W - m, H - m], outline=col, width=wd)
    for i in range(0, W - 160, 14):                                                                       # 上下细纹
        d.line([(80 + i, 96), (87 + i, 104)], fill=GOLD_D, width=1); d.line([(80 + i, H - 104), (87 + i, H - 96)], fill=GOLD_D, width=1)
    spaced(d, (W / 2, 210), 'BERKSHIRE HATHAWAY INC.', F('en', 46), GOLD, 14)
    spaced(d, (W / 2, 268), 'CLASS A COMMON STOCK', F('en', 28), SOFT, 10)
    d.line([(W / 2 - 160, 300), (W / 2 + 160, 300)], fill=GOLD_D, width=2)
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).text((W / 2, 610), num, font=F('num_bold', 250), fill=255, anchor='ms')
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    im = Image.composite(Image.new('RGB', (W, H), (90, 72, 40)), im, glow.point(lambda v: int(v * 0.55))); d = ImageDraw.Draw(im)
    d.text((W / 2, 610), num, font=F('num_bold', 250), fill=IVORY, anchor='ms')
    spaced(d, (W / 2, 690), '股  SHARES', F('sans_med', 40), GOLD, 6)
    d.text((W / 2, 820), f'{year} · {line}', font=F('sans_med', 40), fill=SOFT, anchor='ms')
    d.text((W - 90, H - 70), '示意', font=F('sans_med', 26), fill=GOLD_D, anchor='rs')
    im.save(os.path.join(ROOT, 'assets', key + '.jpg'), quality=94)
print('cards ready')
