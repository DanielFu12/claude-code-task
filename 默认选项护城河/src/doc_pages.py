"""判决书原页 → 图片 + 要高亮的词框。python3 src/doc_pages.py 意见书.pdf 最终判决书.pdf  → media/doc/<键>.jpg、media/doc/boxes.json
美国联邦法院文书属公有领域。框的坐标是归一化的（0–1，左上原点），一行一个框。"""
import sys, re, json, subprocess, os, html
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'doc'); os.makedirs(D, exist_ok=True)
OP, FJ = sys.argv[1:3]
JOBS = {'pay': (OP, 'In 2021, Google paid out a total of $26.3 billion in revenue share'), 'four': (OP, 'almost four times more than all other search-related costs combined'), 'apple': (OP, "In 2022, Google’s revenue share payment to Apple was an estimated $20 billion"),
        'most': (OP, 'most end users do not change defaults'), 'loss': (OP, 'projecting 60–80% query loss on iOS'), 'year': (FJ, 'must expire after one year')}
B = {}; cache = {}
def words(f):
    if f in cache: return cache[f]
    x = subprocess.run(['pdftotext', '-bbox', f, '-'], capture_output=True, text=True).stdout; P = []
    for pg in re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', x, re.S):
        P.append((float(pg[0]), float(pg[1]), [(html.unescape(w[4]), *map(float, w[:4])) for w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg[2])]))
    cache[f] = P; return P
n = lambda s: re.sub(r'[^a-z0-9$%.]', '', s.lower()).strip('.')
for k, (f, q) in JOBS.items():
    qs = [n(w) for w in q.split() if n(w)]; hit = None
    for pi, (w, h, ws) in enumerate(words(f)):
        ts = [n(a[0]) for a in ws]; idx = [i for i, z in enumerate(ts) if z]; tt = [ts[i] for i in idx]
        for i in range(len(tt) - len(qs) + 1):
            if all(a == b or a.startswith(b) or b.startswith(a) and len(a) > 3 for a, b in zip(tt[i:i + len(qs)], qs)): hit = (pi, w, h, [ws[idx[i + j]] for j in range(len(qs))]); break
        if hit: break
    if not hit: print('找不到', k); continue
    pi, w, h, ws = hit; L = []
    for a in ws:
        if L and abs(L[-1][1] - a[2]) < 4: L[-1][2] = a[3]; L[-1][3] = max(L[-1][3], a[4])
        else: L.append([a[1], a[2], a[3], a[4]])
    B[k] = dict(page=pi + 1, w=w, h=h, lines=[[round(a / w, 4), round(b / h, 4), round(c / w, 4), round(d / h, 4)] for a, b, c, d in L])
    subprocess.run(['pdftoppm', '-f', str(pi + 1), '-l', str(pi + 1), '-r', '230', '-jpeg', '-jpegopt', 'quality=92', '-singlefile', f, os.path.join(D, k)], check=True); print(k, pi + 1, B[k]['lines'])
json.dump(B, open(os.path.join(D, 'boxes.json'), 'w'), indent=1)
