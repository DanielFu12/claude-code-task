"""文件原页 → 图片 + 要高亮的词框。python3 src/doc_pages.py <放 PDF 的目录>  → media/doc/<键>.jpg、media/doc/boxes.json
PDF：按词匹配原句；网页：用浏览器打开原页，取那一段的位置截图。框是归一化坐标（0–1，左上原点），一行一个框。"""
import sys, re, json, subprocess, os, html
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'doc'); os.makedirs(D, exist_ok=True); S = sys.argv[1]
JOBS = {'moat05': ('b2005.pdf', 'Every day, in countless ways, the competitive position of each of our businesses grows either weaker or stronger.'), 'moat07': ('b2007.pdf', 'A moat that must be continuously rebuilt will eventually be no moat at all.'),
        'low07': ('b2007.pdf', 'cost producer (GEICO, Costco)'), 'gk24': ('b2024ar.pdf', 'Pre-tax underwriting earnings (loss)'), 'gk22': ('b2022ar.pdf', 'Voluntary auto policies- in-force declined 8.9% in 2022'), 'gk23': ('b2024ar.pdf', '9.8% decrease in policies-in-force'),
        'gk25': ('b2025ar.pdf', 'Underwriting expenses increased 34.2% in 2025 compared to 2024.'), 'cmcc': ('cm150319.pdf', '413.20'), 'cmcc2': ('cm150319.pdf', '347.80'), 'schum': ('sch.pdf', 'which strikes not at the margins of the profits and the outputs of the existing firms but at their foundations and their very lives.'),
        'share22': ('b2022ar.pdf', 'with GEICO’s market share being the second largest at approximately 14.4%.'), 'fj4q': ('fujiir.pdf', 'Fujifilm’s Technologies in Four-quadrants'), 'lego868': ('lego25.pdf', '868 products, up from 840 last year')}
WEB = {'elop1': ('file://%s/elopmemo.html' % os.path.abspath(S), 'The battle of devices has now become a war of ecosystems'), 'elop2': ('file://%s/elopmemo.html' % os.path.abspath(S), 'by the end of 2011, we might have only one MeeGo product in the market'), 'elop3': ('file://%s/elopmemo.html' % os.path.abspath(S), 'Symbian is proving to be an increasingly difficult environment in which to develop')}
B = {}; cache = {}
def words(f):
    if f in cache: return cache[f]
    x = subprocess.run(['pdftotext', '-bbox', f, '-'], capture_output=True, text=True).stdout; P = []
    for pg in re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', x, re.S):
        P.append((float(pg[0]), float(pg[1]), [(html.unescape(w[4]), *map(float, w[:4])) for w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg[2])]))
    cache[f] = P; return P
n = lambda s: re.sub(r'[^a-z0-9$%.&+]', '', s.lower()).strip('.')
for k, (f, q) in JOBS.items():
    f = os.path.join(S, f); qs = [n(w) for w in q.split() if n(w)]; hit = None
    for pi, (w, h, ws) in enumerate(words(f)):
        ts = [n(a[0]) for a in ws]; idx = [i for i, z in enumerate(ts) if z]; tt = [ts[i] for i in idx]
        for i in range(len(tt) - len(qs) + 1):
            if tt[i:i + len(qs)] == qs: hit = (pi, w, h, [ws[idx[i + j]] for j in range(len(qs))]); break
        if hit: break
    if not hit: print('找不到', k); continue
    pi, w, h, ws = hit; L = []
    for a in ws:
        if L and abs(L[-1][1] - a[2]) < 4: L[-1][2] = a[3]; L[-1][3] = max(L[-1][3], a[4])
        else: L.append([a[1], a[2], a[3], a[4]])
    B[k] = dict(page=pi + 1, w=w, h=h, lines=[[round(a / w, 4), round(b / h, 4), round(c / w, 4), round(d / h, 4)] for a, b, c, d in L])
    subprocess.run(['pdftoppm', '-f', str(pi + 1), '-l', str(pi + 1), '-r', '230', '-jpeg', '-jpegopt', 'quality=92', '-singlefile', f, os.path.join(D, k)], check=True); print(k, pi + 1, B[k]['lines'])
JS = r"""const {chromium}=require('playwright');(async()=>{const p=process.env.HTTPS_PROXY;const b=await chromium.launch(p?{proxy:{server:p}}:{});const J=JSON.parse(process.argv[1]),D=process.argv[2],R={};
for(const k in J){const [u,t]=J[k];const VW=u.startsWith('file:')?610:900;const g=await (await b.newContext({viewport:{width:VW,height:1000},deviceScaleFactor:VW<900?3.6:2.4})).newPage();await g.goto(u,{timeout:45000,waitUntil:'domcontentloaded'});await g.waitForTimeout(2500);
const r=await g.evaluate(t=>{const w=document.createTreeWalker(document.body,4);while(w.nextNode()){const n=w.currentNode;const i=n.data.indexOf(t);if(i>=0){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+t.length);const P=n.parentElement.closest('p,div,pre,h1,h2,body').getBoundingClientRect();r.L=[...r.getClientRects()].map(q=>[q.left,q.top+scrollY,q.right,q.bottom+scrollY]);return{L:r.L,p:[P.left,P.top+scrollY,P.right,P.bottom+scrollY]}}}return null},t);
if(!r){console.error('no',k);continue}const y0=Math.max(0,r.L[0][1]-420),h=1000;await g.screenshot({path:D+'/'+k+'.jpg',type:'jpeg',quality:93,fullPage:true,clip:{x:0,y:y0,width:VW,height:h}});R[k]={L:r.L,p:r.p,y0,h,w:VW}}
console.log(JSON.stringify(R));await b.close()})()"""
R = json.loads(subprocess.run(['node', '-e', JS, json.dumps(WEB), D], stdout=subprocess.PIPE, text=True, check=True).stdout)
for k, r in R.items():
    L = []
    for a in r['L']:
        if L and abs(L[-1][1] - a[1]) < 6: L[-1][2] = max(L[-1][2], a[2])
        else: L.append(list(a))
    B[k] = dict(page=1, w=r['w'], h=r['h'], lines=[[round(a / r['w'], 4), round((b - r['y0']) / r['h'], 4), round(c / r['w'], 4), round((d - r['y0']) / r['h'], 4)] for a, b, c, d in L], para=[round((r['p'][1] - r['y0']) / r['h'], 4), round((r['p'][3] - r['y0']) / r['h'], 4)]); print(k, B[k])
B['gk24']['lines'][0] = [0.09, B['gk24']['lines'][0][1] + 0.0160, 0.925, B['gk24']['lines'][0][3] + 0.0160]; B['cmcc']['lines'] += B['cmcc2']['lines']      # 整行 / 两个数一起划
json.dump(B, open(os.path.join(D, 'boxes.json'), 'w'), indent=1)
