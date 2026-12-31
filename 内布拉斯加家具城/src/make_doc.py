"""文件原页镜头：致股东信的原页（官方 PDF），把旁白引用的那几行放大、标亮。
每张出横竖两版：文件占一块，另一块留空给字，字不压在原文上 → assets/media/doc_<名>.jpg（横）、doc_<名>_v.jpg（竖）；
标亮框的屏幕坐标写进 work/doc_marks.json，由 scenes.py 按旁白节奏扫亮。python3 src/make_doc.py"""
import subprocess, re, os, json, sys
import numpy as np, cv2
RAW, W_ = '../伯克希尔/research/raw/', '../伯克希尔/work/pdf/'
PD = '/dev/shm/nfm/pdf/'      # 官网只有网页版的年份，用浏览器原样打印成页
def SRCF(y):
    if y.startswith('k'): return PD + f'{y[1:]}ar.pdf'
    return next(f for f in (RAW + f'ltr{y}.pdf', W_ + f'ltr{y}.pdf', PD + f'ltr{y}.pdf') if os.path.exists(f))
#  名: (年份, [要标亮的句子…], 裁出的起止行（None=以标亮句居中）)
D = dict(
    pay=('1984', ['We gave Mrs. B a check for $55 million and she gave us her word. That made for an even exchange.'], None),
    obst=('1983', ['She met every obstacle you would expect (and a few you wouldn’t) when a business endowed with only $500 and no locational or product advantage goes up against rich, long- entrenched competition.'], None),
    cases=('1983', ['She not only won all the cases, but received invaluable publicity.'], None),
    zeros=('2013', ['$50 – no zeros omitted – of cash the company then possessed'], None),
    louie=('2020', ['One invaluable asset, however, went unrecorded in the 1946 figures'], None),
    miracle=('2020', ['Once Mrs. B and Louie were reunited, there was no stopping NFM.', 'mother and son worked days, nights and weekends. The result was a retailing miracle.'], None),
    vol=('1983', ['No other home furnishings store in the country comes close to that volume.', 'That single store also sells more furniture, carpets, and appliances than do all Omaha competitors combined.'], None),
    save30=('1984', ['saving its customers at least $30 million annually'], None),
    levitz=('1984', ['the largest independent specialty retailer of home furnishings in the country, Levitz Furniture'], None),
    five=('1989', ['(1) unparalleled depth and breadth of merchandise at one location; (2) the lowest operating costs in the business;'], None),
    river=('2003', ['“If you have the lowest price, customers will find you at the bottom of a river.”'], None),
    twice=('1990', ['we believe NFM does close to double the volume of any other home furnishings store in the country.'], None),
    esot=('1984', ['These are not very esoteric.'], None),
    grade=('1984', ['unfailingly behave in a high-grade manner with everyone they deal with'], None),
    p15=('1990', ['15% in 1990 against about 40% for Levitz'], None),
    dill=('1988', ['We don’t want to compete with them. We think they are about the best there is.'], None),
    griz=('1983', ['I’d rather wrestle grizzlies than compete with Mrs. B and her progeny.'], None),
    ideal=('1983', ['It’s the ideal business - one built upon exceptional value to the customer that in turn translates into exceptional economics for its owners.'], None),
    word13=('2013', ['I had no worries. Mrs. B simply told me what was what, and her word was good enough for me.'], None),
    tab84=('1984', ['Nebraska Furniture Mart(1) 14,511'], None),
    fair=('1989', ['far better to buy a wonderful company at a fair price than a fair company at a wonderful price.', 'Charlie understood this early; I was a slow learner.'], None),
    sleep=('1984', ['I come home to eat and sleep, and that’s about it. I can’t wait until it gets daylight so I can get back to the business.'], None),
    ceo=('1984', ['probably makes more decisions in a day than most CEOs do in a year (better ones, too).'], None),
    dummy=('1988', ['I can sell so cheap ’cause I work for this dummy who doesn’t know anything about carpet.'], None),
    right=('1989', ['the other members of the family were entirely correct'], None),
    share75=('1989', ['75.3%'], None),
    seven=('1989', ['she works seven days a week'], None),
    partner=('1992', ['But believe me, partner is better.'], None),
    snap=('1992', ['snapped at the deal'], None),
    guin=('1992', ['Guinness Book of World Records on many counts. Signing a non- compete at 99 merely adds one more.'], None),
    word93=('1993', ['In short, her word was good enough for us.'], None),
    hund=('1993', ['After all, she’s promised to attend my 100th.'], None),
    bless=('2020', ['Her selection never varied: Irving Berlin’s “God Bless America.”'], None),
    home=('1997', ['Are there any more at home like you?'], None),
    acres=('2003', ['Though we have more than 25 acres of parking, the lot has at times overflowed.'], None),
    three=('2020', ['NFM now owns the three largest home-furnishings stores in the U.S.', 'Each set a sales record in 2020'], None),
    coast=('1995', ['In retailing, to coast is to fail.'], None),
    tough=('1995', ['Retailing is a tough business.'], None),
    k64=('k2024', ['declined 6.4% in 2024 versus 2023'], None),
    knfm=('k2025', ['With the exception of NFM, our retailing businesses generated flat or lower earnings in 2025 compared to the prior year.'], None),
    st40=('2013', ['Students from 40 universities visit me every year', 'If they absorb Mrs. B’s lessons, they need none from me.'], None))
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
    return None
def page(f, H):
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', f], capture_output=True, text=True).stdout)[1]); k = N(''.join(H[0].split()[:6]))
    for p in range(1, n + 1):
        t = N(subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), f, '-'], capture_output=True, text=True).stdout)
        if k in t:
            q = words(f, p)
            if all(find(q[2], h) for h in H): return p
    raise SystemExit(f'找不到：{H}')
MK = {}; BG = np.array([11, 14, 20], np.float32)
for n, (y, H, rg, *sd) in D.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    s = SRCF(y); p = page(s, H); pw, ph, W = words(s, p); subprocess.run(['pdftoppm', '-r', '330', '-f', str(p), '-l', str(p), '-png', '-singlefile', s, '/tmp/_doc'], check=True)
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
        c *= np.array([.965, .945, .895], np.float32)
        out = np.tile(BG, (ch, cw, 1)); sh = np.zeros((ch, cw), np.float32); sh[py + 14:min(py + h + 14, ch), px + 6:min(px + w + 6, cw)] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
        g = np.linspace(1.9, 1.0, ch)[:, None, None]; out = out * g * (1 - .75 * sh); out[py:py + h, px:px + w] = c
        cv2.imwrite(f'assets/media/doc_{n}{"_v" if o == "v" else ""}.jpg', out.clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
        k = w / bw; R = [[round(px + (b[0] - xs0) * k - 3), round(py + (b[1] - y0) * k - 1), round(px + (b[2] - xs0) * k + 3), round(py + (b[3] - y0) * k + 2)] for b in B]
        MK.setdefault(n, {})[o] = R; print(n, o, len(R), '行高', round((B[0][3] - B[0][1]) * k) if B else 0, R[0] if R else '', '越界' if any(r[1] < py or r[3] > py + h for r in R) else '')
M0 = json.load(open('work/doc_marks.json')) if os.path.exists('work/doc_marks.json') and len(sys.argv) > 1 else {}; json.dump({**M0, **MK}, open('work/doc_marks.json', 'w'))
