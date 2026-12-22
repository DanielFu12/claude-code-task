"""Commons HTML 搜索页检索（API 限流时用）。python3 src/commons_html_search.py "query" ...
只列文件名与尺寸，许可在下载时从文件页读取（fetch_embedded.py）。"""
import sys, re, time, html, urllib.request, urllib.parse
UA = {'User-Agent': 'BamanValueShortFilm/1.0 (https://claude.ai/code; educational, low-volume) python-urllib'}
for q in sys.argv[1:]:
    url = 'https://commons.wikimedia.org/w/index.php?' + urllib.parse.urlencode(
        {'search': q, 'ns6': 1, 'fulltext': 1, 'limit': 20})
    try:
        t = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode('utf-8', 'ignore')
    except Exception as e:
        print('==', q, 'ERR', e); time.sleep(30); continue
    print('==', q)
    for blk in t.split('mw-search-result mw-search-result-ns-6')[1:]:
        f = re.search(r'href="/wiki/(File:[^"]+)"', blk); d = re.search(r'mw-search-result-data">([^<]*)<', blk)
        if f: print('  ', html.unescape(urllib.parse.unquote(f.group(1)))[5:].replace('_', ' '), '|', d.group(1).strip() if d else '')
    time.sleep(float(__import__("os").environ.get("GAP","14")))
