"""维基共享资源检索：按关键词列出候选（文件名、尺寸、授权、作者），写进 work/commons/<编号>.json。接口限流时退避重试。
python3 src/commons_search.py '关键词' …"""
import sys, os, json, time, re, html, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_commons2 import UA
os.makedirs('work/commons', exist_ok=True); F = 'work/commons/found.json'
A = json.load(open(F)) if os.path.exists(F) else {}
for q in sys.argv[1:]:
    if q in A: continue
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=30, prop='imageinfo', iiprop='url|size|mime|extmetadata', iiurlwidth=1920, iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal|ImageDescription', format='json', maxlag=5))
    for k in range(3):
        try: d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()); break
        except Exception as e: print('  wait', e, flush=True); time.sleep(20 * (k + 1)); d = None
    if not d: print('FAIL', q, flush=True); continue
    R = []
    for p in d.get('query', {}).get('pages', {}).values():
        i = p['imageinfo'][0]; m = i.get('extmetadata', {}); g = lambda k: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.get(k, {}).get('value', '')))).strip()
        R.append(dict(f=p['title'][5:], w=i['width'], h=i['height'], mime=i['mime'], lic=g('LicenseShortName'), by=g('Artist')[:80], date=g('DateTimeOriginal')[:30], desc=g('ImageDescription')[:160], url=i.get('thumburl') or i['url'], orig=i['url']))
    A[q] = R; json.dump(A, open(F, 'w'), ensure_ascii=False, indent=0); print(f'== {q}', len(R), flush=True)
    for r in R: print('  ', r['f'][:90], f"{r['w']}x{r['h']}", r['lic'], '|', r['by'][:24], '|', r['date'][:10], flush=True)
    time.sleep(6)
