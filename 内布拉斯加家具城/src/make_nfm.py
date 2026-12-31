"""提议书原件与 1946 年报表（伯克希尔 2013 年年报附录扫描页）→ 与 make_doc.py 同款的留空底图 doc_<名>.jpg / _v.jpg，标亮框写进 work/doc_marks.json。
坐标按 1120 高的缩览图量，第 k 页的横坐标从 859.5*k 起。python3 src/make_nfm.py"""
import json, cv2, numpy as np
PG = ['doc_proposal1', 'doc_proposal2', 'doc_bs1946']; K = 2322 / 1120; BG = np.array([11, 14, 20], np.float32)
#  名: (页, 左, 右, 中线y, [标亮框 x0,y0,x1,y1…])
D = dict(
    prop=(0, 92, 700, 252, [(464, 270, 669, 283), (126, 284, 662, 297), (126, 297, 540, 311)]),
    prop2=(1, 960, 1580, 300, [(1028, 267, 1537, 280), (990, 281, 1545, 294), (990, 295, 1512, 308), (990, 309, 1218, 322)]),
    rose=(1, 940, 1580, 573, [(985, 556, 1392, 610)]),
    sign5=(1, 850, 1690, 716, [(985, 558, 1392, 611), (985, 622, 1392, 652), (955, 688, 1392, 722), (978, 763, 1392, 792), (985, 850, 1392, 878)]),
    cash=(2, 1790, 2500, 225, [(1852, 219, 2334, 238)]),
    bs=(2, 1790, 2500, 740, [(1846, 806, 2460, 826)]))
M = json.load(open('work/doc_marks.json'))
for n, (p, xa, xb, yc, H) in D.items():
    im = cv2.imread(f'assets/media/{PG[p]}.jpg').astype(np.float32); xa, xb = xa - 859.5 * p, xb - 859.5 * p; H = [(a - 859.5 * p, b, c - 859.5 * p, d) for a, b, c, d in H]
    for o, (cw, ch, px, py, w, h) in dict(h=(1920, 1080, 800, 170, 1060, 730), v=(1080, 1471, 36, 275, 1008, 640)).items():
        bh = (xb - xa) * h / w; y0 = max(yc - bh / 2, 0); T = np.float32([[w / ((xb - xa) * K), 0, -xa * w / (xb - xa)], [0, w / ((xb - xa) * K), -y0 * w / (xb - xa)]])
        c = cv2.warpAffine(im, T, (w, h), flags=cv2.INTER_AREA if T[0, 0] < .8 else cv2.INTER_CUBIC, borderValue=(254, 254, 254)); g_ = c.mean(2)
        for rng in (range(0, 32), range(h - 1, h - 33, -1)):                       # 上下边切到一半的字行抹成白纸
            ink = [(g_[r] < 140).sum() for r in rng]
            if ink[0]:
                k = next((j for j, v in enumerate(ink) if v == 0), None)
                if k: c[min(rng[0], rng[k]):max(rng[0], rng[k]) + 1] = 254
                elif rng[0] > 60: # 手写签名和边相连：往里找第一段没有字的横带，带以下整块抹白
                    f_ = [r for r in range(h - 1, h // 2, -1) if (g_[r - 5:r + 1] < 140).sum() == 0]; c[(f_[0] if f_ else h):] = 254; print('  抹到', n, o, f_[0] if f_ else None, h)
                else: print('  边上有字', n, o, rng[0])
        c = np.clip((c - 30) * 1.13, 0, 255) * np.array([.895, .945, .965], np.float32)
        out = np.tile(BG[::-1], (ch, cw, 1)); sh = np.zeros((ch, cw), np.float32); sh[py + 14:py + h + 14, px + 6:min(px + w + 6, cw)] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
        out = out * np.linspace(1.9, 1.0, ch)[:, None, None] * (1 - .75 * sh); out[py:py + h, px:px + w] = c
        cv2.imwrite(f'assets/media/doc_{n}{"_v" if o == "v" else ""}.jpg', out.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
        k = w / (xb - xa); R = [[round(px + (a - xa) * k), round(py + (b - y0) * k), round(px + (q - xa) * k), round(py + (d - y0) * k)] for a, b, q, d in H]; M.setdefault(n, {})[o] = R
        if any(r[1] < py or r[3] > py + h for r in R): print('越界', n, o)
json.dump(M, open('work/doc_marks.json', 'w'))
