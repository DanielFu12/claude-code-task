"""人像照片放到画面右侧（横版）/右上（竖版），四周淡入深色底，左边和下方留给文字；人像本身不改动"""
from PIL import Image; import numpy as np
BG = np.array([10, 13, 20], np.float32)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def go(src, out, W, H, w, x0, y0, fl, fb, ft=1):
    im = Image.open(src).convert('RGB'); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    o = np.zeros((H, W, 3), np.float32) + BG; h2, w2 = min(h, H - y0), min(w, W - x0); a = a[:h2, :w2]
    m = (sm(np.arange(w2) / fl)[None] * sm((h2 - np.arange(h2)) / fb)[:, None] * sm((np.arange(h2) + 1) / ft)[:, None])[..., None]
    o[y0:y0 + h2, x0:x0 + w2] = a * m + BG * (1 - m); Image.fromarray(o.astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94)
if __name__ == '__main__':
    B, G = '../BNSF/assets/media/', '../GEICO/assets/media/'
    for n, f in (('buffett10', G + 'buffett10.jpg'), ('buffett15', G + 'buffett15.jpg'), ('munger', G + 'munger.jpg')):
        im = Image.open(f); print(n, im.size)
        if im.width > im.height: continue
        go(f, n + '_h', 1920, 1080, 900, 1020, 0, 300, 200); go(f, n + '_v', 1080, 1471, 900, 180, 0, 240, 330)
    go(G + 'buffett15.jpg', 'buffett15_h', 1920, 1080, 1180, 740, 0, 340, 200); go(G + 'buffett15.jpg', 'buffett15_v', 1080, 1471, 1180, -50 if False else 0, 0, 1, 300)
    c = '/tmp/claude-0/s/862546296488/scratchpad/munger_c.png'; Image.open(G + 'munger.jpg').crop((230, 170, 1180, 1010)).save(c)      # 芒格：裁近一些
    c2 = c; go(c, 'munger_h', 1920, 1080, 1120, 860, 0, 340, 200); go(c, 'munger_v', 1080, 1471, 1080, 0, 60, 60, 300, 60)
    c = B + 'c_abel.jpg'      # 阿贝尔：原图小、头顶贴边，缩小放低，让开角标
    go(c, 'abel_h', 1920, 1080, 800, 1120, 130, 260, 200, 90); go(c, 'abel_v', 1080, 1471, 840, 240, 195, 160, 330, 90)
    a = G + 'agm15.jpg'; A = Image.open(a).convert('RGB'); print('agm15', A.size); k = '/tmp/claude-0/s/862546296488/scratchpad/agm_c.png'; A.crop((0, int(A.height * .2), int(A.width * .62), A.height)).save(k)      # 巴菲特在左侧：整张右移，文字落在左边的深色底上
    go(k, 'agm15l_h', 1920, 1080, 1420, 500, 0, 380, 200)
    # 竖版有章节栏：头顶让开的下移版
    go(G + 'buffett10.jpg', 'buffett10n_v', 1080, 1471, 780, 300, 185, 220, 300, 110); go(G + 'buffett15.jpg', 'buffett15n_v', 1080, 1471, 940, 140, 195, 200, 260, 110); go(c2, 'mungern_v', 1080, 1471, 1080, 0, 178, 60, 270, 60)
