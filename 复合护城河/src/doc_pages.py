"""文件原页 → 图片 + 要高亮的词框。python3 src/doc_pages.py <放 PDF 的目录>  → media/doc/<键>.jpg、media/doc/boxes.json
PDF：按词匹配原句；网页：用浏览器打开原页，取那一段的位置截图。框是归一化坐标（0–1，左上原点），一行一个框。"""
import sys, re, json, subprocess, os, html
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'doc'); os.makedirs(D, exist_ok=True); S = sys.argv[1]
JOBS = {'mg_big': ('pt.pdf', 'large combinations of factors.'), 'mg_auto': ('pt.pdf', 'something like an autocatalytic reaction in chemistry,'), 'mg_neg': ('pt.pdf', 'lollapalooza effect of a negative sort,'),
        'port81': ('porter.pdf', '(.9 x .9 = .81; .9 x .9 x'), 'port81b': ('porter.pdf', '.9 x .9 = .66, and so on).'), 'portdec': ('porter.pdf', 'it can decline.'),
        'gecp': ('ge08.pdf', 'We reduced commercial paper from $100 billion last year to $60 billion today.'), 'para70': ('para.pdf', '100,000 at least 70 per cent of all the first-run theatres'),
        'tx6': ('tx.pdf', '我们移动支付的月活跃账户及日均支付交易笔数均超过'), 'oxy': ('brk2014.pdf', 'oxygen is to an individual: never thought about when it is present, the only thing in mind when it is absent.'),
        'b156': ('brk2014.pdf', 'we supplied $15.6 billion of fresh money to American businesses.'), 'b20': ('brk2014.pdf', 'we always maintain at least $20 billion'), 'ajit': ('brk2014.pdf', 'Ajit insures risks')}
WEB = {}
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
R = json.loads(subprocess.run(['node', '-e', JS, json.dumps(WEB), D], stdout=subprocess.PIPE, text=True, check=True).stdout) if WEB else {}
for k, r in R.items():
    L = []
    for a in r['L']:
        if L and abs(L[-1][1] - a[1]) < 6: L[-1][2] = max(L[-1][2], a[2])
        else: L.append(list(a))
    B[k] = dict(page=1, w=r['w'], h=r['h'], lines=[[round(a / r['w'], 4), round((b - r['y0']) / r['h'], 4), round(c / r['w'], 4), round((d - r['y0']) / r['h'], 4)] for a, b, c, d in L], para=[round((r['p'][1] - r['y0']) / r['h'], 4), round((r['p'][3] - r['y0']) / r['h'], 4)]); print(k, B[k])
# 跨行的句子、中文句子：直接写整句的行框
FIX = {'mg_big': (2, [[0.3565, 0.4199, 0.8527, 0.4328], [0.1177, 0.4382, 0.3524, 0.4511]]), 'mg_auto': (6, [[0.3736, 0.4507, 0.8191, 0.4636]]), 'port81': (15, [[0.4819, 0.1472, 0.6076, 0.1579], [0.3137, 0.1624, 0.4796, 0.1731]]),
       'portdec': (15, [[0.6373, 0.1472, 0.9316, 0.1579], [0.6373, 0.1624, 0.9318, 0.1731], [0.6373, 0.1775, 0.9318, 0.1882]]), 'oxy': (34, [[0.646, 0.0998, 0.8823, 0.1113], [0.1765, 0.1143, 0.8765, 0.1258]]), 'ajit': (8, [[0.7707, 0.7311, 0.8823, 0.7426], [0.1176, 0.7456, 0.506, 0.7571]]), 'para70': (37, [[0.0947, 0.5570, 0.7781, 0.5800], [0.0933, 0.5780, 0.720, 0.6000]])}
for k, (p_, L) in FIX.items(): B[k]['lines'] = L
subprocess.run(['pdftoppm', '-f', '4', '-l', '4', '-r', '230', '-jpeg', '-jpegopt', 'quality=92', '-singlefile', os.path.join(S, 'tx.pdf'), os.path.join(D, 'tx6')], check=True); B['tx6'] = dict(page=4, w=595, h=842, lines=[[0.4185, 0.205, 0.892, 0.2183]])
for k in ('port81b',): B.pop(k, None)
json.dump(B, open(os.path.join(D, 'boxes.json'), 'w'), indent=1)
