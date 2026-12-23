"""维基共享资源分类页（HTML）→ 文件名列表与小图联系表；API 限流时用。python3 src/commons_cat.py 名=分类 …"""
import sys, os, re, html, time, subprocess, urllib.parse, urllib.request
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_commons2 import UA
D = 'work/commons'; os.makedirs(D + '/th', exist_ok=True)
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as e: err = e; time.sleep(8 * (k + 1))
    print('  !', err, u[-60:]); return b''
def files(cat):
    s = get('https://commons.wikimedia.org/wiki/Category:' + urllib.parse.quote(cat.replace(' ', '_'))).decode('utf8', 'ignore'); out = []
    for m in re.finditer(r'<li class="gallerybox".*?</li>', s, re.S):
        b = m[0]; f = re.search(r'href="/wiki/(File:[^"]+)"', b); i = re.search(r'src="([^"]+)"', b)
        if f and i: out.append((html.unescape(urllib.parse.unquote(f[1]))[5:], html.unescape(i[1])))
    sub = re.findall(r'CategoryTreeLabel[^>]*title="Category:([^"]+)"', s) or re.findall(r'href="/wiki/Category:[^"]+"[^>]*title="Category:([^"]+)"', s)
    return out, [html.unescape(x) for x in dict.fromkeys(sub)]
if __name__ == '__main__':
    for a in sys.argv[1:]:
        n, cat = a.split('=', 1); F, sub = files(cat); T = []
        open(f'{D}/{n}.txt', 'w').write('\n'.join(f'{k}\t{f}\t{u}' for k, (f, u) in enumerate(F)))
        print(f'== {n} {cat} {len(F)} | 子类:', '; '.join(sub[:25]), flush=True)
        for k, (f, u) in enumerate(F[:int(os.environ.get('N', 48))]):
            p = f'{D}/th/{n}_{k}.jpg'; u = u if u.startswith('http') else 'https:' + u
            if not os.path.exists(p): open(p, 'wb').write(get(u)); time.sleep(.12)
            im = cv2.imread(p); c = np.zeros((190, 230, 3), np.uint8)
            if im is not None: r = min(230 / im.shape[1], 170 / im.shape[0]); im = cv2.resize(im, None, fx=r, fy=r); c[20:20 + im.shape[0], :im.shape[1]] = im[:170]
            cv2.putText(c, str(k), (3, 15), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); T.append(c)
        while len(T) % 8: T.append(np.zeros((190, 230, 3), np.uint8))
        if T: cv2.imwrite(f'work/sheets/cat_{n}.jpg', np.vstack([np.hstack(T[i:i + 8]) for i in range(0, len(T), 8)]), [1, 82])
        time.sleep(3)
