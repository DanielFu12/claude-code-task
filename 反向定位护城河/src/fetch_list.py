"""Commons 图片下载（用 API 事先查好的目录，不再逐页抓 HTML，省请求）。
python3 src/fetch_list.py media_list.txt 目录.txt   目录每行：文件名 | 宽x高 | 许可 | 作者 | 日期 | 说明   → media/<key>.jpg + credits.json；可反复运行。"""
import os, sys, json, time, io, hashlib, urllib.request, urllib.parse
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'); os.makedirs(OUT, exist_ok=True); Image.MAX_IMAGE_PIXELS = None
UA = {'User-Agent': 'EducationalShortFilm/1.0 (low-volume; image credits lookup) python-urllib'}; GAP = float(os.environ.get('GAP', '6'))
cat = {}
for l in open(sys.argv[2], encoding='utf-8'):
    p = l.rstrip('\n').split(' | ')
    if len(p) >= 6: cat[p[0]] = p
cp = os.path.join(OUT, 'credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}
for l in open(sys.argv[1], encoding='utf-8'):
    l = l.strip()
    if not l or l[0] == '#': continue
    key, name = l.split('=', 1); dst = os.path.join(OUT, key + '.jpg')
    if os.path.exists(dst): continue
    if name not in cat: print('NOCAT', key, name, flush=True); continue
    c = cat[name]; W = int(c[1].split('x')[0]); fn = name.replace(' ', '_'); q = urllib.parse.quote(fn); h = hashlib.md5(fn.encode()).hexdigest(); data = None
    ext = '.jpg' if fn.lower().endswith(('.tif', '.tiff')) else ''
    us = ['https://thumb.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s%s' % (h[0], h[:2], q, w, q, ext) for w in (1920, 1280, 960) if w < W] + ['https://upload.wikimedia.org/wikipedia/commons/%s/%s/%s' % (h[0], h[:2], q)]
    for u in us[:2] + us[-1:]:
        for k in range(3):
            try: data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read(); break
            except Exception as e:
                print('  ', key, str(e)[:45], flush=True)
                if '404' in str(e) or '400' in str(e): break
                time.sleep(25 * (k + 1))
        if data: break
    if not data: print('FAIL', key, flush=True); continue
    im = Image.open(io.BytesIO(data)).convert('RGBA'); bg = Image.new('RGBA', im.size, (24, 25, 28, 255)); bg.alpha_composite(im); im = bg.convert('RGB'); im.save(dst, quality=93)
    cred = json.load(open(cp)) if os.path.exists(cp) else {}
    cred[key] = dict(file='File:' + name, page='https://commons.wikimedia.org/wiki/File:' + q, license=c[2], artist=c[3], date=c[4], desc=c[5], site='Wikimedia Commons')
    json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('ok', key, im.size, c[2], '|', c[3], flush=True); time.sleep(GAP)
