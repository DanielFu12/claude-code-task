"""文件原页 → 图片 + 要高亮的词框。python3 src/doc_pages.py <放 PDF 的目录>  → media/doc/<键>.jpg、media/doc/boxes.json
PDF：按词匹配原句；网页：用浏览器打开原页，取那一段的位置截图。框是归一化坐标（0–1，左上原点），一行一个框。"""
import sys, re, json, subprocess, os, html, cv2
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'doc'); os.makedirs(D, exist_ok=True); S = sys.argv[1]
JOBS = {'hm41': ('urd.pdf', 'recurring operating profitability improved and reached 41%, compared')}
_u = lambda f: 'file://' + os.path.abspath(os.path.join(S, f))      # 纯文本原件（古登堡计划、美国农业部）按书页 / 报表排版后截图，文字照原文
WEB = {'may_tab': (_u('may_tab.html'), 'Pine-apples    | 200,000 fruit'), 'may_slice': (_u('may_slice.html'), 'The slices at ½d. and 1d. are bought principally by boys.'), 'mink11': (_u('mink.html'), '2011 ...........:    3,091,470            94.30          291,525,621'),
       'mink24': (_u('mink.html'), '2024 ...........:      771,200            36.40           28,071,680'), 'gov': ('https://www.gov.cn/zhengce/202505/content_7024130.htm', '工作餐不得提供高档菜肴，不得提供香烟，不上酒。')}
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
for(const k in J){const [u,t]=J[k];const VW=u.startsWith('file:')?610:1215;const g=await (await b.newContext({viewport:{width:VW,height:1000},deviceScaleFactor:VW<900?3.6:1.8})).newPage();await g.goto(u,{timeout:45000,waitUntil:'domcontentloaded'});await g.waitForTimeout(2500);
const r=await g.evaluate(t=>{const w=document.createTreeWalker(document.body,4);while(w.nextNode()){const n=w.currentNode;const i=n.data.indexOf(t);if(i>=0){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+t.length);const P=n.parentElement.closest('p,div,pre,h1,h2,body').getBoundingClientRect();r.L=[...r.getClientRects()].map(q=>[q.left,q.top+scrollY,q.right,q.bottom+scrollY]);return{L:r.L,p:[P.left,P.top+scrollY,P.right,P.bottom+scrollY]}}}return null},t);
if(!r){console.error('no',k);continue}const y0=Math.max(0,r.L[0][1]-420),h=1000;await g.screenshot({path:D+'/'+k+'.jpg',type:'jpeg',quality:93,fullPage:true,clip:{x:0,y:y0,width:VW,height:h}});R[k]={L:r.L,p:r.p,y0,h,w:VW}}
console.log(JSON.stringify(R));await b.close()})()"""
R = json.loads(subprocess.run(['node', '-e', JS, json.dumps(WEB), D], stdout=subprocess.PIPE, text=True, check=True).stdout) if WEB else {}
for k, r in R.items():
    ih, iw = cv2.imread(os.path.join(D, k + '.jpg')).shape[:2]; r['h'] = ih * r['w'] / iw; L = []      # 页面比截图框短时，截图会被截短，按实际高度归一化
    for a in r['L']:
        if L and abs(L[-1][1] - a[1]) < 6: L[-1][2] = max(L[-1][2], a[2])
        else: L.append(list(a))
    B[k] = dict(page=1, w=r['w'], h=r['h'], lines=[[round(a / r['w'], 4), round((b - r['y0']) / r['h'], 4), round(c / r['w'], 4), round((d - r['y0']) / r['h'], 4)] for a, b, c, d in L], para=[round((r['p'][1] - r['y0']) / r['h'], 4), round((r['p'][3] - r['y0']) / r['h'], 4)]); print(k, B[k])
json.dump(B, open(os.path.join(D, 'boxes.json'), 'w'), indent=1)
