"""archive.org 图片条目检索（只列可商用授权）：python3 src/ia_img.py '查询' …"""
import sys, json, urllib.request, urllib.parse, concurrent.futures as cf
def f(q):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({q}) AND mediatype:image AND licenseurl:*', 'fl[]': ['identifier', 'title', 'licenseurl', 'year'], 'rows': 40, 'output': 'json'}, doseq=True)
    return q, json.loads(urllib.request.urlopen(u, timeout=50).read())['response']['docs']
with cf.ThreadPoolExecutor(5) as ex:
    for q, D in ex.map(f, sys.argv[1:]):
        print('##', q)
        for d in D:
            l = d.get('licenseurl', ''); l = l if isinstance(l, str) else l[0]
            if '-nc' in l or '-nd' in l: continue
            print('  ', d['identifier'][:60], '|', d.get('year'), '|', l[-20:], '|', str(d.get('title'))[:80])
