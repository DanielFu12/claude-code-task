"""按 src/photos.json 下载照片到 photos/（已存在的跳过）。

用法：python3 src/fetch_photos.py
"""
import json, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'photos')
os.makedirs(OUT, exist_ok=True)

bad = []
for p in json.load(open(os.path.join(HERE, 'photos.json')))['photos']:
    fn = os.path.join(OUT, p['id'] + '.jpg')
    if os.path.exists(fn):
        continue
    tmp = fn + '.part'
    subprocess.run(['curl', '-sSL', '--retry', '4', '--retry-all-errors', '--max-time', '60', '-A', 'Mozilla/5.0', '-o', tmp, p['url']])
    try:
        Image.open(tmp).convert('RGB').save(fn, quality=95)   # 统一转成 RGB JPEG
        print('ok  ', p['id'])
    except Exception:
        bad.append(p['id']); print('FAIL', p['id'], '->', p['page'])
    finally:
        if os.path.exists(tmp): os.remove(tmp)
if bad:
    sys.exit('下载失败：%s（请按 photos.json 里的 page 手动下载，存为 photos/<id>.jpg）' % ', '.join(bad))
