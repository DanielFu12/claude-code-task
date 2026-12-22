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


def meta_html(fn):
    """API 限流时从文件说明页 HTML 里读授权与作者（页面上 licensetpl_short / licensetpl_attr / fileinfotpl_aut 字段）"""
    import re, html as H
    url = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fn.replace(' ', '_'))
    r = subprocess.run(['curl', '-sL', '-A', UA, url], capture_output=True, text=True)
    s = r.stdout.replace('&#95;', '_')
    clean = lambda x: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', x))).replace('​', '').strip()
    lic = [clean(m) for m in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', s, re.S)]
    att = [clean(m) for m in re.findall(r'class="licensetpl_attr"[^>]*>(.*?)</div>', s, re.S)]
    aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
    dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
    artist = (att[0] if att and att[0] else (clean(aut.group(1)) if aut else ''))[:120]
    return dict(license=next((l for l in lic if l.startswith(('CC', 'Public'))), next((l for l in lic if l), '')),   # 多重授权时写 CC 那一份
                artist=artist, date=clean(dat.group(1))[:40] if dat else '', page=url)


def fill_credits():
    import json, re
    cp = os.path.join(F.MDIR, 'credits.json'); cr = json.load(open(cp))
    for name, (fn, use, crop) in F.PHOTOS.items():
        if name in cr or not os.path.exists(os.path.join(F.MDIR, name + '.jpg')): continue
        m = meta_html(fn); time.sleep(3)
        m['artist'] = F.ARTIST.get(name) or re.sub(r'^w:', '', m['artist'])
        cr[name] = dict(file=fn, page=m['page'], artist=m['artist'], license=m['license'], use=use, date=m['date'],
                        **({'note': '裁切自原图'} if crop else {}))
        print('meta', name, '|', m['license'], '|', m['artist'][:50], flush=True)
    json.dump(cr, open(cp, 'w'), ensure_ascii=False, indent=1)
    ip = os.path.join(F.MDIR, 'ia_clips.json'); ia = json.load(open(ip))
    for name, (src, *_r) in F.CLIPS.items():
        fn = F.VSRC[src][0]
        if name in ia and 'Wikimedia Commons 用户' in ia[name]['source']:
            m = meta_html(fn); time.sleep(3)
            if m['artist']:
                ia[name]['source'] = f"{m['artist']} · {m['license'] or F.VSRC[src][2]} · Wikimedia Commons"
            print('vmeta', name, '|', ia[name]['source'], flush=True)
    json.dump(ia, open(ip, 'w'), ensure_ascii=False, indent=1)
