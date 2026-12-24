"""人像照片放到画面右上（竖版，头顶让开章节栏），四周淡入深色底；1983 年家具城收购提议书签字页放进留空底图。人像本身不改动"""
from PIL import Image; import numpy as np
BG = np.array([10, 13, 20], np.float32)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def go(src, out, W, H, w, x0, y0, fl, fb, ft=1):
    im = Image.open(src).convert('RGB'); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    o = np.zeros((H, W, 3), np.float32) + BG; h2, w2 = min(h, H - y0), min(w, W - x0); a = a[:h2, :w2]
    m = (sm(np.arange(w2) / fl)[None] * sm((h2 - np.arange(h2)) / fb)[:, None] * sm((np.arange(h2) + 1) / ft)[:, None])[..., None]
    o[y0:y0 + h2, x0:x0 + w2] = a * m + BG * (1 - m); Image.fromarray(o.astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94)
def paper(src, box, out, W, H, x0, y0, w):
    im = Image.open(src).convert('RGB').crop(box); h = round(w * im.height / im.width); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    a = a * np.array([245, 239, 226]) ; o = np.zeros((H, W, 3), np.float32) + BG; o[y0:y0 + h, x0:x0 + w] = a; Image.fromarray(o.astype(np.uint8)).save(f'assets/media/{out}.jpg', quality=94); print(out, h)
if __name__ == '__main__':
    G = '../GEICO/assets/media/'
    go(G + 'buffett10.jpg', 'buffett10n_v', 1080, 1471, 780, 300, 185, 220, 300, 110)
    go(G + 'buffett15.jpg', 'buffett15n_v', 1080, 1471, 940, 140, 195, 200, 260, 110)
    go2 = Image.open(G + 'munger.jpg').crop((230, 170, 1180, 1010)); go2.save('work/munger_c.png'); go('work/munger_c.png', 'mungern_v', 1080, 1471, 1080, 0, 178, 60, 270, 60)
    go('../巴菲特与苹果/assets/media/buffett_pitch.jpg', 'pitchn_v', 1080, 1471, 1080, 0, 150, 1, 260, 120)
    go('../穆迪/assets/media/c_moody1903.jpg', 'moody_h', 1920, 1080, 740, 1160, 100, 60, 160, 50)
    s = '../内布拉斯加家具城/assets/media/doc_proposal2.jpg'      # 签字页：巴菲特签名到 B 太太一家的签名
    paper(s, (150, 660, 1500, 1500), 'nfm_sign_v', 1080, 1471, 35, 275, 1010)
    paper(s, (150, 660, 1500, 1560), 'nfm_sign_h', 1920, 1080, 850, 165, 990)
    s = '../内布拉斯加家具城/assets/media/doc_proposal1.jpg'      # 收购提议首页：抬头、收件人与头几条
    paper(s, (150, 60, 1640, 1010), 'nfm_prop_v', 1080, 1471, 35, 275, 1010)
    paper(s, (150, 60, 1640, 1060), 'nfm_prop_h', 1920, 1080, 850, 165, 990)
    for n in ('article_face', 'article_head'):      # 横版报纸影印件：下缘淡出，给字幕让位
        a = np.asarray(Image.open(G + n + '.jpg').convert('RGB')).astype(np.float32); m = sm((905 - np.arange(1080)) / 95)[:, None, None]
        Image.fromarray((a * m + BG * (1 - m)).astype(np.uint8)).save(f'assets/media/{n}_h.jpg', quality=94)
    for n, y1 in (('heinz57', .62), ('kraft11', .70)):      # 亨氏、卡夫的商标注册页（国会图书馆），放进留空底图
        f = f'work/loc/{n}.jpg'; W_, H_ = Image.open(f).size; b = (int(.10 * W_), int(.055 * H_), int(.975 * W_), int(y1 * H_))
        r = (b[2] - b[0]) / (b[3] - b[1]); w = round(680 * r); paper(f, b, f'l_{n}_h', 1920, 1080, 1420 - w // 2, 165, w); w = round(720 * r); paper(f, b, f'l_{n}_v', 1080, 1471, 540 - w // 2, 300, w)
