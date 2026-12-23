"""内布拉斯加家具城一期素材：维基共享资源上与本期直接相关的照片和影片（逐句对应旁白，见 gg.py；早年的照片与广告片见 fetch_commons.py、fetch_ia.py）。
  · 照片 → assets/media/<名称>.jpg，作者、授权、原始页面写进 credits.json（只收 CC0 / 公有领域 / CC BY / CC BY-SA）；
  · 影片 → work/src_dl/commons/<片源>.webm → 按下面的时间段切成 work_clips/<名称>.mp4（30fps、无音轨），写进 ia_clips.json；
  · 原图服务器（upload.wikimedia.org 原文件）对本环境限流（429），照片取 thumb.wikimedia.org 的大尺寸缩略图，影片取转码版（transcoded）；
  · CROP 只用来裁掉电视台的台标、字幕条和天气框（制作宪章 二.4），或把同一张照片裁成另一个构图（名称不同，署名相同）。
下载后都要抽帧审片，只把干净的时段放进来。
python3 src/fetch_commons2.py            # 已有的跳过；DL=目录 先从该目录取已下载的文件
"""
import os, re, sys, json, time, html, subprocess, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MDIR = os.path.join(ROOT, 'assets', 'media')
CLIPDIR = os.path.join(ROOT, 'work_clips')
VDIR = os.path.join(ROOT, 'work', 'src_dl', 'commons')
UA = {'User-Agent': 'ClaudeCode-video-research/1.0 (https://code.claude.com/docs; documentary image credits) python-urllib/3'}
OK = ('cc0', 'public domain', 'pd', 'cc by', 'cc-by', 'no restrictions')

# 名称: (Commons 文件名, 画面说明, 裁切 (x0, y0, x1, y1) 或 None)
PHOTOS = {
    # ---- 家具城与股东会周末（2007–2008，Flickr 用户上传，CC BY / CC BY-SA 2.0）
    'c_nfm_tent': ('Tent at Nebraska Furniture Mart.jpg', '股东会周末，奥马哈家具城门外的大帐篷（2008）', None),
    'c_nfm_tent2': ('Tent at Nebraska Furniture Mart - 3516112023.jpg', '股东会周末，奥马哈家具城门外的大帐篷（2008）', None),
    'c_bh2007': ('Berkshire Hathaway 2007 Shareholders Meeting.jpg', '伯克希尔股东会（2007，奥马哈）', None),
    'c_bh2007b': ('Omaha - 2007 BH annual meeting.jpg', '伯克希尔股东会（2007，奥马哈）', None),
    'c_bm2007': ('Buffett and Munger.jpg', '巴菲特与芒格在股东会上（2007）', None),
    'c_qwest': ('Qwest Centre.jpg', '股东会会场（奥马哈，2007）', None),
    'c_borsheims': ('Borsheims.jpg', '股东会周末的波仙珠宝（2007）', None),
    # ---- 堪萨斯城、达拉斯、外地同行
    'c_legends': ('Legends Outlet Mall Aerial.jpg', '堪萨斯城西部的 Legends 商圈航拍（2021）', None),
    'c_grandscape': ('Grandscape - The Colony, Texas.jpg', '达拉斯北郊 The Colony 的 Grandscape 商圈（2024）', None),
    'c_jordans': ('Jordans Furniture, Reading MA.jpg', 'Jordan’s 家具店（马萨诸塞州雷丁，2015）', None),
    'c_jordans2': ('Jordan\'s Maine Mall.jpg', 'Jordan’s 家具店（缅因州，2026）', None),
    # ---- B 太太
    'c_rb_pac': ('Rose Blumkin Performing Arts Center Omaha, Nebraska.jpg', '奥马哈的罗丝·布鲁姆金表演艺术中心', None),
    'c_rb_theatre': ('Rose Blumkin Theatre.jpg', '奥马哈的罗丝剧院', None),
    'c_omaha_acme': ('Capitol for Quality, Ninth Street, Jackson Street, Acme, Omaha (3025).jpg', '旧时奥马哈的商业街', None),
    # ---- 下期预告
    'c_union': ('Union Station - Washington, D.C..jpg', '华盛顿联合车站', None),
    'c_union_yard': ('Union Station Washington DC railyard.jpg', '华盛顿联合车站的铁路站场', None),
    'c_bulge': ('Parachute Infantry Move on Snow-Covered Ground Toward the Front to Keep Up the Pressure Being Applied to the Germans Beyond St. Vith, Belgium - DPLA - 978cb65a6389ae65a1515aa4f125b81b.jpg', '突出部战役中的美军伞兵（比利时圣维特附近，1945 年 1 月）', None),
    'c_levitz_closed': ('Closed Levitz Furniture store location from Claymont, DE.jpg', '关门后的一家 Levitz 门店（特拉华州，2013）', None),
}

ARTIST = {}

# 前几期已入库、授权清楚的照片：直接复用（文件与署名照抄）
REUSE = {
    'c_buffett_2010': '精密铸件', 'c_buffett_ku': '精密铸件', 'c_bh2025': '精密铸件', 'c_bh2025_stage': '精密铸件',
    'c_munger': '精密铸件', 'c_brk2015': '精密铸件', 'c_west_omaha': '精密铸件', 'c_kiewit': '精密铸件', 'c_omaha_harrah': '精密铸件',
    'c_nfm_kc': '内布拉斯加家具城', 'doc_proposal1': '内布拉斯加家具城', 'buffett_2015': '内布拉斯加家具城',
}
# 别期的照片换个 c_ 名字复用：新名: (期目录, 原名)
REUSE_AS = {'c_costco_int': ('Costco', 'costco_int'), 'c_costco_int2': ('Costco', 'costco_int2'), 'c_costco_ext': ('Costco', 'costco_ext'),
            'c_sees_hq': ('喜诗糖果', 'sees_hq')}

# 片源: (Commons 文件名, 作者 / 机构, 授权, 片名（中文说明）, 是否直接从转码地址按时间切（长片不整段下载）)
VSRC = {}
# 名称: (片源, 起点秒, 时长, 画面说明, 裁切)。审片后填写
CLIPS = {}
_AU = {}


def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(min(30 * 2 ** k, 600))          # API 也会限流（429）：指数退避
    raise RuntimeError(url)


def info(fn, video=False):
    p = dict(action='query', titles='File:' + fn, prop='videoinfo' if video else 'imageinfo')
    p['viprop' if video else 'iiprop'] = 'url|size|extmetadata' + ('|derivatives' if video else '')
    page = list(api(p)['query']['pages'].values())[0]
    ii = page['videoinfo' if video else 'imageinfo'][0]
    em = ii.get('extmetadata', {})
    g = lambda k: html.unescape(re.sub(r'<[^>]+>', '', em.get(k, {}).get('value', ''))).strip()
    return ii, dict(license=g('LicenseShortName'), artist=re.sub(r'\s+', ' ', g('Artist')).replace('\u200b', '').strip()[:120], date=g('DateTimeOriginal')[:40],
                    page='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fn.replace(' ', '_')))


def prefetch(fns):
    out = {}
    for k in range(0, len(fns), 40):
        grp = fns[k:k + 40]
        try:
            d = api(dict(action='query', titles='|'.join('File:' + f for f in grp), prop='imageinfo',
                         iiprop='url|size|extmetadata', iiurlwidth=1920))['query']
        except Exception as e: print('prefetch fail', e, flush=True); continue
        back = {x['to']: x['from'] for x in d.get('normalized', [])}
        for pg in d['pages'].values():
            if 'imageinfo' not in pg: continue
            t = back.get(pg['title'], pg['title'])[5:]
            ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
            g = lambda k_: html.unescape(re.sub(r'<[^>]+>', '', em.get(k_, {}).get('value', ''))).strip()
            out[t] = (ii, dict(license=g('LicenseShortName'), artist=re.sub(r'\s+', ' ', g('Artist')).replace('\u200b', '').strip()[:120],
                               date=g('DateTimeOriginal')[:40], page='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))))
        time.sleep(5)
    print('prefetch', len(out), '/', len(fns), flush=True)
    return out


def curl(url, dst):
    for k in range(8):
        r = subprocess.run(['curl', '-sL', '-w', '%{http_code}', '-A', UA['User-Agent'], '-o', dst + '.part', url], capture_output=True, text=True)
        if r.stdout.strip() in ('200', '206') and os.path.getsize(dst + '.part') > 5000:
            os.replace(dst + '.part', dst); return
        time.sleep(min(60 * 2 ** k, 900))
    raise RuntimeError(url)


def photos():
    from PIL import Image, ImageOps
    import shutil
    os.makedirs(MDIR, exist_ok=True)
    cp = os.path.join(MDIR, 'credits.json'); credits = json.load(open(cp)) if os.path.exists(cp) else {}
    for name, ep in REUSE.items():
        src = os.path.join(ROOT, '..', ep, 'assets', 'media')
        if not os.path.exists(os.path.join(MDIR, name + '.jpg')): shutil.copy(os.path.join(src, name + '.jpg'), MDIR)
        credits[name] = json.load(open(os.path.join(src, 'credits.json')))[name]
    for name, (ep, old) in REUSE_AS.items():
        src = os.path.join(ROOT, '..', ep, 'assets', 'media')
        if not os.path.exists(os.path.join(MDIR, name + '.jpg')): shutil.copy(os.path.join(src, old + '.jpg'), os.path.join(MDIR, name + '.jpg'))
        credits[name] = json.load(open(os.path.join(src, 'credits.json')))[old]
    for n_, ar_ in ARTIST.items():                  # 署名改写（如希伯来文署名转写成拉丁字母，片中字体没有希伯来字母）
        if n_ in credits: credits[n_]['artist'] = ar_
    for v_ in credits.values(): v_['artist'] = re.sub(r'^w:', '', v_.get('artist', ''))
    json.dump(credits, open(cp, 'w'), ensure_ascii=False, indent=1)
    raw = {}
    todo = [fn for name, (fn, use, crop) in PHOTOS.items() if not (os.path.exists(os.path.join(MDIR, name + '.jpg')) and name in credits)]
    pre = prefetch(todo)                             # 一次请求取齐元数据和 1920 档缩略图地址（逐张查 API 会被限流）
    for name, (fn, use, crop) in PHOTOS.items():
        out = os.path.join(MDIR, name + '.jpg')
        if os.path.exists(out) and name in credits: continue
        try: ii, meta = pre[fn] if fn in pre else info(fn)
        except Exception as e: print('MISS', name, fn, e, flush=True); continue
        if not any(k in meta['license'].lower() for k in OK): print('SKIP license', name, meta['license']); continue
        if fn not in raw:
            loc = os.path.join(os.environ.get('DL', '/nonexistent'), fn)
            if os.path.exists(loc): raw[fn] = loc
            else:
                w0 = ii['width']
                tb = 1920 if w0 > 960 else 960             # 只取 thumb.wikimedia.org 的标准档（原图地址与非标准档会被 429）；小图取 960 档即原尺寸
                try: d = api(dict(action='query', titles='File:' + fn, prop='imageinfo', iiprop='url', iiurlwidth=500))
                except Exception as e: print('MISS', name, fn, e, flush=True); continue
                u = list(d['query']['pages'].values())[0]['imageinfo'][0]['thumburl'].replace('/500px-', '/%dpx-' % tb)
                raw[fn] = os.path.join(MDIR, '_dl_' + name)
                try: curl(u, raw[fn])
                except Exception as e: print('MISS', name, fn, e, flush=True); raw.pop(fn); continue
                time.sleep(6)
        im = ImageOps.exif_transpose(Image.open(raw[fn])).convert('RGB')
        if crop:
            W0, H0 = im.size; im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
        im.thumbnail((2400, 2400), Image.LANCZOS); im.save(out, quality=92)
        meta['artist'] = re.sub(r'^w:', '', meta['artist'])     # 维基百科链接前缀
        if name in ARTIST: meta['artist'] = ARTIST[name]
        credits[name] = dict(file=fn, page=meta['page'], artist=meta['artist'], license=meta['license'], use=use, date=meta['date'],
                             **({'note': '裁切自原图'} if crop else {}))
        json.dump(credits, open(cp, 'w'), ensure_ascii=False, indent=1)
        print('ok', name, im.size, meta['license'], '|', meta['artist'][:40], flush=True)
    for p in os.listdir(MDIR):
        if p.startswith('_dl_'): os.remove(os.path.join(MDIR, p))


def videos():
    os.makedirs(VDIR, exist_ok=True); os.makedirs(CLIPDIR, exist_ok=True)
    p = os.path.join(MDIR, 'ia_clips.json'); m = json.load(open(p)) if os.path.exists(p) else {}
    def tr_url(fn):
        vi, _ = info(fn, video=True); url = vi['url']
        for q in ('1080p', '720p', '480p'):          # 原文件限流，取转码版
            ders = [x for x in vi.get('derivatives', []) if q in x.get('transcodekey', '') and 'webm' in x.get('type', '')]
            if ders: return ders[0]['src']
        return url
    for src, (fn, who, lic, title, remote) in VSRC.items():
        dst = os.path.join(VDIR, src + '.webm')
        if remote or os.path.exists(dst): continue
        loc = os.path.join(os.environ.get('DL', '/nonexistent'), fn)
        if os.path.exists(loc): os.link(loc, dst)
        else:
            try: curl(tr_url(fn), dst); print('dl', src, flush=True)
            except Exception as e: print('MISS video', src, e, flush=True)
    for name, (src, t0, d, note, crop) in CLIPS.items():
        out = os.path.join(CLIPDIR, name + '.mp4')
        fn, who, lic, title, remote = VSRC[src]
        if not (os.path.exists(out) and os.path.getsize(out) > 50000):
            x0, y0, x1, y1 = crop or (0, 0, 1, 1)
            vf = (f"crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},"
                  "scale='min(1920,iw*2)':-2:flags=lanczos,setsar=1")
            inp = tr_url(fn) if remote else os.path.join(VDIR, src + '.webm')     # 长片：直接从转码地址精确定位后切
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + (['-user_agent', UA['User-Agent']] if remote else []) + ['-ss', str(t0), '-i', inp, '-t', str(d), '-an',
                            '-r', '30', '-vf', vf, '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', out], check=True)
            print('cut', name, flush=True)
        if who == 'Wikimedia Commons 用户' and name in m and 'Wikimedia Commons 用户' not in m[name]['source']:
            who, lic = m[name]['source'].split(' · ')[:2]      # 已经查到的真实作者不再覆盖
        if who == 'Wikimedia Commons 用户':           # 署名写真实作者
            if fn not in _AU:
                try: _AU[fn] = info(fn, video=True)[1]
                except Exception: _AU[fn] = {}
            who = _AU[fn].get('artist') or who; lic = _AU[fn].get('license') or lic
        m[name] = dict(source=f'{who} · {lic} · Wikimedia Commons', title=title, ia='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fn.replace(' ', '_')),
                       start=t0, dur=d, note=note)
    json.dump(m, open(p, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    photos()
    videos()
