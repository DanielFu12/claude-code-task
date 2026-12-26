"""1946 年家具城资产负债表（2013 年致股东信所附原页）裁成留空底图：竖版文件在上、横版在右，字另排，不压原文"""
from PIL import Image; import numpy as np
BG = np.array([10, 13, 20], np.float32)
def paper(src, box, out, W, H, x0, y0, w):
    im = Image.open(src).convert('RGB').crop(box); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    a = a * np.array([245, 239, 226]); o = np.zeros((H, W, 3), np.float32) + BG; o[y0:y0 + h, x0:x0 + w] = a; Image.fromarray(o.astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94); print(out, h)
if __name__ == '__main__':
    D = 'assets/media/doc_'
    for src, n, b, bh in (('bs1946', 'nfm_bs', (190, 1050, 1600, 1830), None), ('bs1946', 'nfm_cash', (190, 190, 1600, 970), None),
                          ('proposal2', 'nfm_sign', (150, 660, 1500, 1500), (150, 660, 1500, 1560)), ('proposal1', 'nfm_prop', (150, 60, 1640, 1010), (150, 60, 1640, 1060))):
        paper(D + src + '.jpg', b, n + '_v', 1080, 1471, 35, 320 if bh is None else 320, 1010)
        paper(D + src + '.jpg', bh or b, n + '_h', 1920, 1080, 1090, 215, 780)          # 横版让到右侧，左边 55% 留给标题
