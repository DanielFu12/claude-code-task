"""Commons 图片：从文件页 HTML 读作者 / 许可 / 原图尺寸，按标准宽度缩略图（thumb.wikimedia.org）下载（API 与原图常被限流）。
python3 src/fetch_commons.py media_list.txt  （每行 key=文件名）→ media/<key>.jpg，登记到 media/credits.json；有缓存，可反复运行。"""
import os, re, sys, json, time, html, hashlib, io, urllib.request, urllib.parse
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = os.path.join(ROOT, 'media'); os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'EducationalShortFilm/1.0 (low-volume; image credits lookup) python-urllib'}; GAP = float(os.environ.get('GAP', '5'))
Image.MAX_IMAGE_PIXELS = None


def get(u, n=3):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            s = str(e); print('  ', s[:50], u[-70:], flush=True)
            if '404' in s or '400' in s: return None
            time.sleep(20 * (k + 1))
    return None


def strip(x): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', x))).strip()


def meta(name):
    q = urllib.parse.quote(name.replace(' ', '_')); page = get('https://commons.wikimedia.org/wiki/File:' + q)
    if not page: return None
    page = page.decode('utf-8', 'ignore')
    lic = re.search(r'licensetpl(?:_|&#95;)short"[^>]*>(.*?)</span>', page, re.S)
    aut = re.search(r'fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    desc = re.search(r'fileinfotpl(?:_|&#95;)desc"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    dims = [(int(a.replace(',', '')), int(b.replace(',', ''))) for a, b in re.findall(r'([\d,]+) × ([\d,]+) pixels', page)]
    return dict(q=q, lic=strip(lic.group(1)) if lic else '?', aut=strip(aut.group(1))[:80] if aut else '?',
                desc=strip(desc.group(1))[:200] if desc else '', w=max([d[0] for d in dims] or [0]))


if __name__ == '__main__':
    cp = os.path.join(OUT, 'credits.json'); cred = json.load(open(cp)) if os.path.exists(cp) else {}
    for line in open(sys.argv[1]):
        line = line.strip()
        if not line or line[0] == '#': continue
        key, name = line.split('=', 1); dst = os.path.join(OUT, key + '.jpg')
        if os.path.exists(dst): continue
        m = meta(name)
        if not m: print('FAIL page', key, flush=True); continue
        fn = name.replace(' ', '_'); h = hashlib.md5(fn.encode()).hexdigest(); data = None; time.sleep(GAP)
        ext = '.jpg' if fn.lower().endswith(('.tif', '.tiff')) else '.png' if fn.lower().endswith('.webp') else ''
        for w in (2560, 1920, 1280, 960, 640):
            if m['w'] and w >= m['w']: continue
            if w == 2560: continue
            data = get('https://thumb.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s%s' % (h[0], h[:2], m['q'], w, m['q'], ext))
            if data: break
        if not data: data = get('https://upload.wikimedia.org/wikipedia/commons/%s/%s/%s' % (h[0], h[:2], m['q']), 1)
        if not data: print('FAIL img', key, m['w'], flush=True); continue
        im = Image.open(io.BytesIO(data)); im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (24, 25, 28, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
        im.save(dst, quality=93)
        cred[key] = dict(file='File:' + name, page='https://commons.wikimedia.org/wiki/File:' + m['q'], license=m['lic'], artist=m['aut'], desc=m['desc'], site='Wikimedia Commons')
        json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1); print('ok', key, im.size, m['lic'], '|', m['aut'][:40], '|', m['desc'][:80], flush=True); time.sleep(GAP)
