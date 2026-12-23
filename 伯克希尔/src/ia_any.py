"""archive.org 检索（不限授权栏，逐条人工判断公有领域；显示集合与授权）。python3 src/ia_any.py '查询' …"""
import sys, json, urllib.request, urllib.parse, concurrent.futures as cf, os
def q(s):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({s}) AND mediatype:movies', 'rows': int(os.environ.get('N', 25)), 'output': 'json', 'sort[]': 'downloads desc'}) + ''.join('&fl[]=' + f for f in ('identifier', 'title', 'year', 'licenseurl', 'collection'))
    for k in range(3):
        try: return s, json.loads(urllib.request.urlopen(u, timeout=40).read())['response']
        except Exception as e: err = e
    return s, dict(numFound=str(err), docs=[])
with cf.ThreadPoolExecutor(5) as ex:
    for s, r in ex.map(q, sys.argv[1:]):
        print('##', s, r['numFound'])
        for d in r['docs']:
            l = d.get('licenseurl', '') or '-'; l = l if isinstance(l, str) else l[0]; c = d.get('collection', ''); c = c if isinstance(c, str) else ','.join(c[:2])
            print('  ', d['identifier'][:50], '|', str(d.get('title', ''))[:70], '|', d.get('year', ''), '|', l.split('licenses/')[-1][:12] if 'publicdomain' not in l else 'PD', '|', c[:40])
