"""文件原页镜头：起诉书 / 年报 / 股东信的原页（官方 PDF），把旁白引用的那几行放大、标亮。
每张出横竖两版：文件占一块，另一块留空给字，字不压在原文上 → assets/media/doc_<名>.jpg（横）、doc_<名>_v.jpg（竖）；
标亮框的屏幕坐标写进 assets/media/doc_marks.json，由 scenes.py 按旁白节奏扫亮。python3 src/make_doc.py"""
import subprocess, re, os, json, sys
import numpy as np, cv2
S = os.environ.get('DOCS', '/tmp/claude-0/-home-user-claude-code-task/57a9c04e-3fc2-5169-8232-42f6092f8070/scratchpad/aon/web')
SRC = dict(cp=S + '/complaint.html', ar=S + '/ar25.pdf', ltr='../BNSF/research/raw/brk_2025ltr.pdf')
#  名: (文件, 页, [要标亮的句子…], 裁出的行范围中心用第几句, 纸宽占页宽)
D = dict(
    cap=('cp', 1, ['UNITED STATES OF AMERICA', 'AON PLC'], (.02, .62)),
    olig=('cp', 3, ['we operate in an oligopoly which not everyone understands'], None),
    lev=('cp', 3, ['e have more leverage than we think we do and will have even more when', 'deal is closed'], None),
    big=('cp', 3, ['remake the Big Three into a Big Two'], None),
    bid=('cp', 13, ['nine-month'], None),
    entry=('cp', 27, ['igh barriers to entry, existing market share, brand recognition and long-term client relationships give incumbents the edge over newcomers'], None),
    mdi=('ar', 30, ['MDI is another example of an area in which potential conflicts of interest may arise'], None),
    ai=('ar', 22, ['cause disintermediation (including through the use of artificial intelligence or other emerging technologies)'], None),
    ltr=('ltr', 15, ['with limited activity in these holdings'], None))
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
for n, (s, p, H, rg) in D.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    pw, ph, W = words(SRC[s], p); subprocess.run(['pdftoppm', '-r', '330', '-f', str(p), '-l', str(p), '-png', '-singlefile', SRC[s], '/tmp/_doc'], check=True)
    im = cv2.imread('/tmp/_doc.png')[..., ::-1]; K = im.shape[1] / pw; B = [b for h in H for b in find(W, h)]
    xs0, xs1 = min(w[1] for w in W) - 16, max(w[3] for w in W) + 16; cy = (min(b[1] for b in B) + max(b[3] for b in B)) / 2
    for o, (cw, ch, px, py, w, h) in dict(h=(1920, 1080, 820, 150, 1040, 700), v=(1080, 1471, 36, 200, 1008, 640)).items():
        bw = xs1 - xs0; bh = bw * h / w; y0 = ph * rg[0] if rg else cy - bh / 2; y0 = min(max(y0, 0), ph - bh)
        c = im[int(y0 * K):int((y0 + bh) * K), int(max(xs0, 0) * K):int(xs1 * K)]; c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
        LN = sorted({(round(q[2], 1), round(q[4], 1)) for q in W})                      # 上下边切到一半的字行抹成白纸
        for a, b in LN:
            if a < y0 < b: c[:int((b - y0) * w / bw) + 2] = 255
            if a < y0 + bh < b: c[int((a - y0) * w / bw) - 1:] = 255
        c *= np.array([.965, .945, .895], np.float32)
        out = np.tile(BG, (ch, cw, 1)); sh = np.zeros((ch, cw), np.float32); sh[py + 14:min(py + h + 14, ch), px + 6:min(px + w + 6, cw)] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
        g = np.linspace(1.9, 1.0, ch)[:, None, None]; out = out * g * (1 - .75 * sh); out[py:py + h, px:px + w] = c
        cv2.imwrite(f'assets/media/doc_{n}{"_v" if o == "v" else ""}.jpg', out.clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
        k = w / bw; R = [[round(px + (b[0] - xs0) * k - 3), round(py + (b[1] - y0) * k - 1), round(px + (b[2] - xs0) * k + 3), round(py + (b[3] - y0) * k + 2)] for b in B]
        MK.setdefault(n, {})[o] = R; print(n, o, len(R), '行高', round((B[0][3] - B[0][1]) * k), R[0], '越界' if any(r[1] < py or r[3] > py + h for r in R) else '')
json.dump(MK, open('assets/media/doc_marks.json', 'w'))
