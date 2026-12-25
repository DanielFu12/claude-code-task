"""文件原页镜头：起诉书 / 年报 / 股东信的原页（官方 PDF），把旁白引用的那几行放大、标亮。
每张出横竖两版：文件占一块，另一块留空给字，字不压在原文上 → assets/media/doc_<名>.jpg（横）、doc_<名>_v.jpg（竖）；
标亮框的屏幕坐标写进 work/doc_marks.json，由 scenes.py 按旁白节奏扫亮。python3 src/make_doc.py"""
import subprocess, re, os, json, sys
import numpy as np, cv2
R, W_ = 'research/raw/', 'work/pdf/'
SRC = {**{f'l{y}': (R + f'ltr{y}.pdf' if int(y) > 1997 else W_ + f'ltr{y}.pdf') for y in '1977 1978 1983 1985 1986 1989 1992 1995 1996 1997 1999 2003 2006 2007 2010 2013 2014 2016 2017 2020 2022 2023 2024 2025'.split()}, 'ar': W_ + 'ar2014.pdf', 'n25': R + 'nov1025.pdf', 'jul': R + 'jul1426.pdf', 'sep': R + 'sep1826.pdf', 'n26': R + 'nov1626.pdf', 'dec': R + 'dec0126.pdf'}
#  名: (文件, 页, [要标亮的句子…]，或 [(x0,y0,x1,y1)…] 整页比例的框（扫描页没有文字层）, 裁出的起止行（页高比例，None=以标亮句居中）[, 左右边（页宽比例）])
D = dict(
    offer=('l2014', 23, ['sent a letter to its shareholders offering to buy 225,000 shares of its stock for $11.375 per share'], None),
    less=('l2014', 23, ['Then came', 'letter, offering an eighth of a point less'], None),
    child=('l2014', 24, ['what was an eighth of a point to either of us?'], None),
    ar64=('ar', 132, [], 'full', (0, 1)),
    chair=('ar', 133, [(.31, .728, .69, .76)], (.50, .80), (.10, .90)),
    fin64=('ar', 134, [], (.05, .93), (.06, .94)),
    close64=('ar', 135, [(.13, .306, .872, .352)], (.06, .55), (.09, .91)),
    deal=('ar', 130, [], (.03, .87), (.10, .98)),
    sign=('ar', 131, [], (.352, .70), (.06, .94)),
    r78=('l1978', 4, ['our textile businesses are very important employers in their communities', 'management has been straightforward in reporting on problems and energetic in attacking them', 'labor has been cooperative and understanding in facing our common problems', 'the business should average modest cash returns relative to investment'], None),
    quit=('l1985', 9, ['I should be faulted for not quitting sooner'], None),
    scrap=('l1985', 12, ['We finally sold them for scrap at $26 each, a sum less than removal costs'], None),
    four=('l1977', 7, ['one that we can understand', 'with favorable long-term prospects', 'operated by honest and competent people', 'available at a very attractive price'], None),
    p92=('l1992', 15, ['we now substitute "an attractive price" for "a very attractive price'], None),
    p07=('l2007', 5, ['a sensible price tag'], None),
    keep=('l1983', 3, ['regardless of price, we have no interest at all in selling any good businesses that Berkshire owns'], None),
    will=('l2013', 19, ['Put 10% of the cash in short-term government bonds and 90% in a very low-cost S&P 500 index fund'], None),
    bet=('l2017', 11, ['87.7%', '125.8%'], None),
    perf=('l2025', 20, ['19.7%'], None),
    fair=('l2023', 1, ['forget about ever buying another company like Berkshire', 'add to it wonderful businesses purchased at fair prices and give up buying fair businesses at wonderful prices', 'abandon everything you learned from your hero', 'It works but only when practiced at small scale'], None),
    arch=('l2023', 1, ['Charlie was the “architect” of the present Berkshire, and I acted as the “general contractor'], None),
    never=('l2023', 1, ['and when I blundered he never', 'reminded me of my mistake'], None),
    past=('n25', 7, ['Don’t beat yourself up over past mistakes – learn at least a little from them and move on. It is never too late to improve'], None),
    kind=('n26', 1, ['it compounds, and at a better rate than anything Charlie and I ever bought'], None),
    veil=('n26', 1, ['emphasize just one thought from last year', 'kindness is costless but also priceless', 'it compounds, and at a better rate than anything Charlie and I ever bought'], None),      # 谜底词先虚化
    bro=('l2023', 1, ['his relationship with me was part older brother, part loving father'], None),
    kword=('n26', 1, ['emphasize just one thought from last year', 'kindness is costless but also priceless', 'it compounds, and at a better rate than anything Charlie and I ever bought'], None),
    better=('n26', 1, ['Better yet, be a benefactor for someone else'], None),
    agree=('l2014', 25, ['Warren, think it over and you’ll agree with me because you’re smart and I’m right'], None),
    noarg=('l2014', 25, ['In 56 years, however, we’ve never had an argument'], None),
    dream=('l2024', 6, ['Now it seems like a bad dream'], None),
    ideal=('l2006', 4, ['Berkshire Hathaway would be the ideal home for'], None),
    eyes=('l1989', 17, ['Only in the summer of 1988 did my brain finally establish contact with my eyes'], None),
    bubble=('l2003', 19, ['I made a big mistake in not selling several of our larger holdings during The Great Bubble'], None),
    gave=('l2016', 3, ['My error caused Berkshire shareholders to give far more than they received'], None),
    soso=('l2014', 26, ['for ownership of a so-so business irreparably destroys value'], None),
    dgrade=('l1999', 1, ['my “grade” for 1999 most assuredly is a D'], None),
    past99=('l1999', 1, ['truly large superiorities over that index are a thing of the past'], None),
    paid=('l2020', 3, ['I paid too much for the company'], None),
    circle=('l1996', 18, ['The size of that circle is not very important; knowing its boundaries, however, is vital'], None),
    falls=('l2017', 9, ['(59.1%)', '(37.1%)', '(48.9%)', '(50.7%)'], None),
    weeds=('l2022', 4, ['The weeds wither away in significance as the flowers bloom'], None),
    america=('l2022', 6, ['America would have done fine without Berkshire. The reverse is not true'], None),
    cost=('l2014', 24, ['the most costly in my career'], None),
    strangers=('l2014', 24, ['a collection of strangers'], None),
    mad=('l2014', 34, ['It is madness to risk losing what you need in pursuing what you simply desire'], None),
    abel=('l2025', 5, ['Invest in businesses that we thoroughly understand, with durable advantages and long-term economic prospects', 'Partner with high integrity leaders'], None),
    policy=('sep', 2, ['Greg runs the company; Howard will guard its culture and values', 'policy the shareholders own and hope never to claim against'], None),
    father=('sep', 2, ['Father Time always wins. He has, however, been generous with me'], None),
    give34=('jul', 1, ['my remaining shares will be donated to the four foundations one way or the other by December 31, 2034'], None),
    last=('n26', 1, ['I will keep this Thanksgiving message short, and emphasize just one thought from last year'], None),
    teach=('n26', 1, ['received beyond measurement costless benefits from a few teachers such as Ben Graham, Joe Rosenfield and Tom Murphy', 'Because of this we not only prospered mightily but were able to pass along many of the benefits we received'], None),
    thank=('n26', 1, ['thank one of those selfless people in your own life'], None),
    appt=('l2010', 8, ['please make an appointment'], None),
    davy=('l1995', 10, ['Berkshire would not be where it is today if Davy had not been so generous with his time on a cold Saturday in 1951'], None),
    ontheir=('l1995', 10, ['it is fitting that I use this report to thank him on behalf of Berkshire\'s shareholders'], None),
    both=('l1995', 8, ['showering me with both kindness and instruction'], None),
    stud=('l2006', 23, ['more than 2,000 students'], None),
    passed=('dec', 1, ['Announces the Passing of Warren E. Buffett, its Chairman Emeritus'], None))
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
