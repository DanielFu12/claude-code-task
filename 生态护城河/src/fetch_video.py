"""Commons 视频素材：从文件页读作者 / 许可，下载转码版（1080p → 720p → 480p），截取一段存成 media/clips/<key>.mp4，
登记到 media/credits.json（键名 v_<key>）。
python3 src/fetch_video.py key "File name.webm" 起点秒 时长秒"""
import os, re, sys, json, html, hashlib, subprocess, urllib.request, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = os.path.join(ROOT, 'media', 'clips')
UA = {'User-Agent': 'BamanValueShortFilm/1.0 (https://claude.ai/code; educational, low-volume) python-urllib'}
os.makedirs(OUT, exist_ok=True)


def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
    except Exception as e: print('  ', str(e)[:70], u[:100]); return None


def strip(x): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', x))).strip()


key, name, ss, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
dst = os.path.join(OUT, key + '.mp4')
cp = os.path.join(ROOT, 'media', 'credits.json'); cred = json.load(open(cp))
if os.path.exists(dst) and 'v_' + key in cred: print('have', key); sys.exit(0)
q = urllib.parse.quote(name.replace(' ', '_'))
page = get('https://commons.wikimedia.org/wiki/File:' + q)
if not page: sys.exit(1)
page = page.decode('utf-8', 'ignore')
lic = re.search(r'licensetpl(?:_|&#95;)short"[^>]*>(.*?)</span>', page, re.S)
aut = re.search(r'fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
lic = strip(lic.group(1)) if lic else '?'; aut = strip(aut.group(1))[:80] if aut else '?'
fn = name.replace(' ', '_'); h = hashlib.md5(fn.encode()).hexdigest()
tmp = os.path.join(OUT, key + '_src.webm'); ok = False
cands = ['https://upload.wikimedia.org/wikipedia/commons/transcoded/%s/%s/%s/%s.%s.vp9.webm' % (h[0], h[:2], q, q, r_)
         for r_ in ('1080p', '720p', '480p', '360p')] + ['https://upload.wikimedia.org/wikipedia/commons/%s/%s/%s' % (h[0], h[:2], q)]
for u in cands:
    res = u.rsplit('.', 3)[-3] if 'transcoded' in u else 'original'
    b = get(u)
    if b and len(b) > 100000: open(tmp, 'wb').write(b); ok = True; print('got', res, len(b)); break
if not ok: print('FAIL', key); sys.exit(1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', tmp, '-t', str(dur), '-an', '-c:v', 'libx264', '-crf', '16',
                '-preset', 'fast', '-pix_fmt', 'yuv420p', dst], check=True)
os.remove(tmp)
cred['v_' + key] = dict(file=name, artist=aut, license=lic, page='https://commons.wikimedia.org/wiki/File:' + q)
json.dump(cred, open(cp, 'w'), ensure_ascii=False, indent=1)
print('ok', key, lic, aut)
