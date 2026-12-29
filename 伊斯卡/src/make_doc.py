"""文件原页镜头：致股东信的原页（官方 PDF），把旁白引用的那几行放大、标亮。
每张出横竖两版：文件占一块，另一块留空给字，字不压在原文上 → assets/media/doc_<名>.jpg（横）、doc_<名>_v.jpg（竖）；
标亮框的屏幕坐标写进 work/doc_marks.json，由 scenes.py 按旁白节奏扫亮。python3 src/make_doc.py"""
import subprocess, re, os, json, sys
import numpy as np, cv2
R, W_ = '../伯克希尔/research/raw/', '../伯克希尔/work/pdf/'
SRC = {f'l{y}': (R + f'ltr{y}.pdf' if y > 1997 else W_ + f'ltr{y}.pdf') for y in (1983, 2006, 2007, 2008, 2009, 2010, 2011, 2015)}
#  名: (文件, 页, [要标亮的句子…], 裁出的起止行（None=以标亮句居中）)
D = dict(
    intro=('l2006', 4, ['I am writing to introduce you to ISCAR'], None),
    ideal=('l2006', 4, ['Berkshire Hathaway would be the ideal home for ISCAR'], None),
    money=('l2006', 4, ['ISCAR makes money because it enables its customers to make more money', 'There is no better recipe for continued success'], None),
    magic=('l2006', 4, ['a business without magic except for that imparted by the people who run it'], None),
    leap=('l2006', 4, ['made the quality of the company and the character of its management leap off the page'], None),
    trust=('l2006', 4, ['A few hours with them convinced me'], None),
    tax=('l2006', 4, ['I needed to get educated on some tax and jurisdictional matters'], None),
    buy80=('l2006', 4, ['purchased 80% of ISCAR for $4 billion', 'The remaining 20% stays in the hands of the Wertheimer family'], None),
    impressed=('l2006', 5, ['never been more impressed with any operation'], None),
    brains=('l2007', 12, ['moved the brains to the tungsten'], None),
    tung=('l2008', 9, ['late-November purchase of Tungaloy, a leading', 'Japanese producer of small tools'], None),
    two=('l2009', 10, ['each operating at a loss throughout much of the year'], None),
    nothing=('l2009', 10, ['not wars, recessions or competitors'], None),
    p159=('l2010', 13, ['profits were up 159% in 2010'], None),
    tsu=('l2011', 12, ['Tungaloy went on to set a sales record in 2011'], None),
    five=('l2011', 2, ['BNSF, Iscar, Lubrizol, Marmon Group and MidAmerican Energy – delivered record operating earnings'], None),
    vinci=('l2015', 3, ['Each is the da Vinci of his craft'], None),
    keep=('l1983', 3, ['regardless of price, we have no interest at all in selling any good businesses that Berkshire owns'], None))
def words(f, p):
    t = subprocess.run(['pdftotext', '-bbox', '-f', str(p), '-l', str(p), f, '-'], capture_output=True, text=True).stdout
    pw, ph = map(float, re.search(r'<page width="([\d.]+)" height="([\d.]+)"', t).groups())
    import html
    return pw, ph, [(html.unescape(m[5]), *map(float, m.groups()[:4])) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', t)]
N = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def find(W, phrase):
    """句子 → 每行一个框（页坐标）"""
    P = [N(x) for x in phrase.split() if N(x)]; T = [N(w[0]) for w in W]
    for i in range(len(T)):
        j, k = i, 0
        while j < len(T) and k < len(P):
            if not T[j]: j += 1; continue
            if T[j] == P[k] or (k in (0, len(P) - 1) and (T[j].endswith(P[k]) or T[j].startswith(P[k]))): j += 1; k += 1
            else: break
        if k == len(P):
            L = []
            for w in W[i:j]:
                if not N(w[0]): continue
                if L and abs(w[2] - L[-1][1]) < 4: L[-1][2] = max(L[-1][2], w[3]); L[-1][3] = max(L[-1][3], w[4])
                else: L.append(list(w[1:5]))
            return L
    raise SystemExit(f'找不到：{phrase}')
MK = {}; BG = np.array([11, 14, 20], np.float32)
for n, (s, p, H, rg, *sd) in D.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    pw, ph, W = words(SRC[s], p); subprocess.run(['pdftoppm', '-r', '330', '-f', str(p), '-l', str(p), '-png', '-singlefile', SRC[s], '/tmp/_doc'], check=True)
    im = cv2.imread('/tmp/_doc.png')[..., ::-1]; K = im.shape[1] / pw; B = [[h[0] * pw, h[1] * ph, h[2] * pw, h[3] * ph] if isinstance(h, tuple) else b for h in H for b in ([0] if isinstance(h, tuple) else find(W, h))]
    if sd: xs0, xs1 = sd[0][0] * pw, sd[0][1] * pw; W = []
    else: xs0, xs1 = max(min(w[1] for w in W) - 16, 0), min(max(w[3] for w in W) + 16, pw)
    cy = (min(b[1] for b in B) + max(b[3] for b in B)) / 2 if B else ph / 2
    for o, (cw, ch, px, py, w, h) in dict(h=(1920, 1080, 800, 170, 1060, 730), v=(1080, 1471, 36, 275, 1008, 640)).items():
        bw = xs1 - xs0
        if rg == 'full': h = 900 if o == 'h' else 690; w = round(h * pw / ph); px = 1130 if o == 'h' else (1080 - w) // 2; py = 130 if o == 'h' else 300      # 整页竖放
        bh = bw * h / w
        y0 = 0 if rg == 'full' else ph * rg[0] if rg else cy - bh / 2; y0 = min(max(y0, 0), ph - bh)
        c = im[int(y0 * K):int((y0 + bh) * K), int(max(xs0, 0) * K):int(xs1 * K)]; c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
        LN = sorted({(round(q[2], 1), round(q[4], 1)) for q in W})                      # 上下边切到一半的字行抹成白纸
        for a, b in LN:
            if a < y0 < b: c[:int((b - y0) * w / bw) + 2] = 255
            if a < y0 + bh < b: c[int((a - y0) * w / bw) - 1:] = 255
        for q in W:                                                      # 上一张表格残留的双横线不要
            if set(q[0]) <= {'='}: c[max(int((q[2] - y0) * w / bw) - 2, 0):max(int((q[4] - y0) * w / bw) + 2, 0), max(int((q[1] - xs0) * w / bw) - 2, 0):int((q[3] - xs0) * w / bw) + 2] = 255
        if n == 'veil':
            for q in W:
                if N(q[0]) in ('kindness', 'kind'):
                    x0_, x1_, y0_, y1_ = int((q[1] - xs0) * w / bw) - 4, int((q[3] - xs0) * w / bw) + 4, int((q[2] - y0) * w / bw) - 2, int((q[4] - y0) * w / bw) + 2
                    if y0_ >= 0 and y1_ <= h: c[y0_:y1_, x0_:x1_] = cv2.GaussianBlur(c[y0_:y1_, x0_:x1_], (0, 0), 15)
        c *= np.array([.965, .945, .895], np.float32)
        out = np.tile(BG, (ch, cw, 1)); sh = np.zeros((ch, cw), np.float32); sh[py + 14:min(py + h + 14, ch), px + 6:min(px + w + 6, cw)] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
        g = np.linspace(1.9, 1.0, ch)[:, None, None]; out = out * g * (1 - .75 * sh); out[py:py + h, px:px + w] = c
        cv2.imwrite(f'assets/media/doc_{n}{"_v" if o == "v" else ""}.jpg', out.clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
        k = w / bw; R = [[round(px + (b[0] - xs0) * k - 3), round(py + (b[1] - y0) * k - 1), round(px + (b[2] - xs0) * k + 3), round(py + (b[3] - y0) * k + 2)] for b in B]
        MK.setdefault(n, {})[o] = R; print(n, o, len(R), '行高', round((B[0][3] - B[0][1]) * k) if B else 0, R[0] if R else '', '越界' if any(r[1] < py or r[3] > py + h for r in R) else '')
M0 = json.load(open('work/doc_marks.json')) if os.path.exists('work/doc_marks.json') and len(sys.argv) > 1 else {}; json.dump({**M0, **MK}, open('work/doc_marks.json', 'w'))
