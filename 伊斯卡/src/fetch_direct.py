"""绕开 API 直接从 upload.wikimedia.org 取文件（API 限流时用）。
文件路径按 MediaWiki 规则由文件名 md5 推出；照片取 1920/1280/960/500 档缩略图（更小的取原图），
影片取 1080p/720p/480p 转码版。下载到 work/src_dl/raw/<文件名>，之后 fetch_commons2.py 用 DL=该目录 读取本地文件，
署名和授权仍由 fetch_commons2.py 一次批量查询。"""
import sys, os, hashlib, subprocess, urllib.parse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_commons2 as F
OUT = os.path.join(F.ROOT, 'work', 'src_dl', 'raw'); os.makedirs(OUT, exist_ok=True)
UA = F.UA['User-Agent']

def get(url, dst):
    r = subprocess.run(['curl', '-sL', '-w', '%{http_code}', '-A', UA, '-o', dst + '.part', url], capture_output=True, text=True)
    ok = r.stdout.strip() == '200' and os.path.exists(dst + '.part') and os.path.getsize(dst + '.part') > 5000
    if ok: os.replace(dst + '.part', dst)
    elif os.path.exists(dst + '.part'): os.remove(dst + '.part')
    return r.stdout.strip(), ok

def path(fn):
    n = fn.replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest()
    return h, n, urllib.parse.quote(n)

def photo(fn):
    dst = os.path.join(OUT, fn)
    if os.path.exists(dst): return 'have'
    h, n, q = path(fn)
    base = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/'
    for w in (1920, 1280, 960, 500):
        code, ok = get(base + f'{w}px-{q}', dst)
        if ok: return f'{w}px'
        time.sleep(2)
    code, ok = get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}', dst)
    return 'orig' if ok else 'MISS ' + code

def video(fn):
    dst = os.path.join(OUT, fn)
    if os.path.exists(dst): return 'have'
    h, n, q = path(fn)
    for qq in ('1080p.vp9.webm', '720p.vp9.webm', '480p.vp9.webm', '1080p.webm', '720p.webm', '480p.webm'):
        code, ok = get(f'https://upload.wikimedia.org/wikipedia/commons/transcoded/{h[0]}/{h[:2]}/{q}/{q}.{qq}', dst)
        if ok: return qq
        time.sleep(2)
    code, ok = get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}', dst)
    return 'orig' if ok else 'MISS ' + code

if __name__ == '__main__':
    cp = os.path.join(F.MDIR, 'credits.json'); import json; cr = json.load(open(cp))
    for name, (fn, use, crop) in F.PHOTOS.items():
        if os.path.exists(os.path.join(F.MDIR, name + '.jpg')) and name in cr: continue
        print('photo', name, photo(fn), flush=True); time.sleep(3)
    for src, (fn, *_r) in F.VSRC.items():
        if os.path.exists(os.path.join(F.ROOT, 'work', 'src_dl', 'commons', src + '.webm')): continue
        print('video', src, video(fn), flush=True); time.sleep(3)
