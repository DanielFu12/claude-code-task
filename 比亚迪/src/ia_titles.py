"""archive.org 检索，只列可商用授权（公有领域 / CC0 / CC BY / CC BY-SA），完整标题。python3 src/ia_titles.py '查询' …"""
import sys, json, urllib.request, urllib.parse, concurrent.futures as cf
def q(s):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({s}) AND mediatype:movies AND licenseurl:[* TO *] AND NOT licenseurl:*-nc* AND NOT licenseurl:*-nd* AND NOT collection:naomiwuarchive AND NOT collection:feature_films', 'rows': 300, 'output': 'json'}) + ''.join('&fl[]=' + f for f in ('identifier', 'title', 'year', 'licenseurl', 'creator'))
    for k in range(3):
        try: return s, json.loads(urllib.request.urlopen(u, timeout=50).read())['response']
        except Exception as e: err = e
    return s, dict(numFound=str(err), docs=[])
with cf.ThreadPoolExecutor(4) as ex:
    for s, r in ex.map(q, sys.argv[1:]):
        print('##', s, r['numFound'])
        for d in r['docs']:
            l = d.get('licenseurl', ''); l = (l if isinstance(l, str) else l[0]); l = 'PD' if 'publicdomain' in l else l.split('licenses/')[-1][:9]
            print('  ', d['identifier'][:60], '|', d.get('year', ''), '|', l, '|', str(d.get('title', ''))[:80], '|', str(d.get('creator', ''))[:24])
