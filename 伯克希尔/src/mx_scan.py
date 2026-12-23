"""查 Mixkit 许可页：把候选里标为免费许可（非 Restricted）的列出来 → work/mx/free.txt"""
import json, os, re, subprocess, concurrent.futures as cf
d = json.load(open('work/mx/q/index.json')); L = list(dict.fromkeys(x for v in d.values() for x in v))
bad = re.compile('soccer|basket|football|donut|girl|dancing|yoga|-cat|dog|kid|child|baby|vertical|wedding|cooking|christmas|cake|sexy|bikini|camp|skate|gym|workout|fitness|makeup|guitar|surf|couple|swim|flower|bird|halloween|party|concert|3d-|emoji|green-screen|chroma|coffee|casino|tarot|skull|alien|zombie|witch|haircut|hairstyl')
L = [x for x in L if not bad.search(x)]; os.makedirs('work/mx/lic', exist_ok=True)
def one(s):
    i = s.split('-')[-1]; h = f'work/mx/lic/{i}.html'
    if not os.path.exists(h) or os.path.getsize(h) < 5000: subprocess.run(['curl', '-s', '-L', '-m', '25', '-o', h, f'https://mixkit.co/free-stock-video/{s}/'])
    try: t = open(h, errors='ignore').read()
    except OSError: return s, '?'
    return s, 'R' if '"copyrightNotice":"Mixkit Restricted License"' in t else 'F' if 'videoFree' in t else '?'
with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(one, L))
open('work/mx/free.txt', 'w').write('\n'.join(s for s, k in R if k == 'F')); print(len(L), {k: sum(r[1] == k for r in R) for k in 'FR?'})
