"""第二季第三期（台积电）维基共享资源照片（不走 API：API 对本环境限流）→ assets/media/<名称>.jpg，作者与授权写进 credits.json。
  · 文件页 HTML 解析授权简称（licensetpl_short）与作者（fileinfotpl_aut 一行）；只收 CC0 / 公有领域 / CC BY / CC BY-SA；
  · 图片先取 upload.wikimedia.org 原图（缩略图对本环境限流更严），本地缩到 ≤2400 像素；逐张间隔 ~50 秒，遇 429 退避。
python3 src/fetch_commons.py            # 已入库的跳过；ONLY=a,b 只补指定几张
"""
import os, re, json, time, html, hashlib, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MDIR = os.path.join(ROOT, 'assets', 'media')
UA = {'User-Agent': 'ClaudeCode-video-research/1.0 (https://code.claude.com/docs; documentary image credits)'}
OK = ('cc0', 'public domain', 'pd', 'cc by', 'cc-by', 'no restrictions')
PHOTOS = {   # 名称: (Commons 文件名, 用途)
    'c_fab18': ('TSMC Fab 18 May 2025.jpg', '台积电台南 18 厂（2025）'),
    'c_fab14b': ('TSMC Fab 14B May 2025 1.jpg', '台积电台南 14B 厂（2025）'),
    'c_morris_mit': ('Morris Chang 1951 MIT yearbook portrait.jpg', '张忠谋（1951 年麻省理工学院年鉴照片）'),
    'c_morris': ('Morris Chang 2018-11-12.jpg', '张忠谋（2018）'),
    'c_wafer12': ('12-inch silicon wafer.jpg', '12 英寸硅晶圆'),
    'c_wafer_ff': ('5C2A5953R - 49913961083 – Silicon Wafer 20200519.jpg', '硅晶圆特写'),
    'c_cleanroom': ('Semiconductor clean room.jpg', '半导体无尘室'),
    'c_fab21': ('231105-1 TSMC Fab 21 construction.jpg', '台积电亚利桑那 21 厂（建设中，2023）'),
    'c_jasm': ('JASM Kumamoto 2024 03.jpg', '台积电日本熊本工厂（JASM，2024）'),
    'c_hsinchu_park': ('Hsinchu Science-Park.jpg', '新竹科学园区'),
    'c_fab12a': ('TSMC Fab 12A 01.jpg', '台积电新竹 12A 厂'),
    'c_ap2': ('TSMC AP2 building May 2025.jpg', '台积电先进封装厂（台南，2025）'),
    'c_fab18_fields': ('TSMC Fab 18 and fields May 2025.jpg', '台积电台南 18 厂与农田（2025）'),
    'c_fab_trucks': ('Trucks entering and leaving TSMC Fab 18 May 2025.jpg', '进出台积电 18 厂的卡车（2025）'),
    'c_fab6': ('TSMC Fab 6 front May 2025.jpg', '台积电 6 厂（2025）'),
    'c_tainan_sp': ('TSMC in Tainan Science Park.JPG', '台南科学园区里的台积电'),
    'c_wafer_b': ('Wafer 20110212.jpg', '晶圆'),
    'c_wafer_c': ('Silicon Wafer 20190210.jpg', '硅晶圆'),
    'c_cleanroom2': ('Clean room.jpg', '无尘室'),
    'c_intel_fab': ('Intel Fab 12, Fab 22, Fab 32.jpg', '英特尔在亚利桑那州的晶圆厂'),
    'c_taiwan_modis': ('Taiwan NASA Terra MODIS 23791.jpg', '台湾卫星图（NASA）'),
    'c_jasm2': ('Ozu Town Center and JASM from Nishihara 2024.jpg', '熊本县大津町与 JASM 工厂（2024）'),
    'c_hsinchu_admin': ('Hsinchu Science and Industrial Park Administration 20101017.jpg', '新竹科学园区管理局'),
}


def get(url, tries=6):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except Exception as e:
            print('  retry', k, str(e)[:70], flush=True); time.sleep(min(45 * (k + 1), 240))
    raise RuntimeError(url)


def meta(fn):
    n = fn.replace(' ', '_')
    page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(n)
    s = get(page).decode('utf-8', 'ignore')
    lic = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'class="licensetpl(?:_|&#95;)short"[^>]*>(.*?)</span>', s, re.S)]
    au = re.search(r'id="fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
    author = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', au.group(1)))).strip() if au else ''
    dt = re.search(r'id="fileinfotpl(?:_|&#95;)date"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
    date = html.unescape(re.sub(r'<[^>]+>', ' ', dt.group(1))).strip()[:40] if dt else ''
    return page, (lic[0] if lic else ''), author, date


def orig(fn):
    n = fn.replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest()
    return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(n)}'


def thumb(fn, w):
    n = fn.replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}' + ('.jpg' if n.lower().endswith(('.tif', '.tiff')) else '')


if __name__ == '__main__':
    from PIL import Image, ImageOps
    cp = os.path.join(MDIR, 'credits.json'); credits = json.load(open(cp))
    only = set(os.environ['ONLY'].split(',')) if os.environ.get('ONLY') else None
    for name, (fn, use) in PHOTOS.items():
        p = os.path.join(MDIR, name + '.jpg')
        if (os.path.exists(p) and name in credits) or (only and name not in only): continue
        try:
            page, lic, author, date = meta(fn)
        except RuntimeError:
            print('META FAILED', name, flush=True); continue
        if not any(k in lic.lower() for k in OK): print('SKIP license', name, repr(lic), flush=True); continue
        data = None
        time.sleep(20)
        for u in (orig(fn), thumb(fn, 1920), thumb(fn, 1280)):   # 原图最不容易被限流（本地再缩到 ≤2400 像素）
            try: data = get(u, tries=3); break
            except RuntimeError: continue
        if data is None: print('IMG FAILED', name, flush=True); continue
        open(p, 'wb').write(data)
        im = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); im.thumbnail((2400, 2400), Image.LANCZOS); im.save(p, quality=92)
        credits[name] = dict(file=fn, page=page, artist=author[:120], license=lic, use=use, date=date)
        json.dump(credits, open(cp, 'w'), ensure_ascii=False, indent=1)
        print('ok', name, im.size, lic, '|', author[:50], flush=True)
        time.sleep(30)
