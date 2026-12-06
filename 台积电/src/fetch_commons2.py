"""台积电一期补素材（2026-12-06 用户反馈“1:31 素材对不上，不要胡乱配素材”）：维基共享资源上与本期直接相关的照片和影片。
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
    'c_bh2025': ('Berkshire Hathaway Annual Meeting 2025.jpg', '伯克希尔股东会现场（2025 年）', None),
    'c_bh2025_stage': ('Berkshire Hathaway Annual Meeting 2025.jpg', '伯克希尔股东会现场（2025 年）', (0.40, 0.30, 0.95, 0.70)),
    'c_wei_trump': ('TSMC CC Wei and Trump 2025.png', '魏哲家在白宫宣布对美投资（2025-03-03）', None),
    'c_wei_hand': ('The White House - 54370584657.jpg', '魏哲家与特朗普握手（白宫，2025-03-03）', None),
    'c_biden_az': ('Joe Biden at the TSMC Semiconductor Plant in Phoenix (P20221206AS-0794).jpg', '台积电亚利桑那工厂（2022-12-06，白宫官方照片）', None),
    'c_biden_tour': ('P20221206AS-0874 (52651359370).jpg', '台积电亚利桑那工厂工地（2022-12-06，白宫官方照片）', None),
    'c_sec_hq': ('U.S. Securities and Exchange Commission headquarters.JPG', '美国证监会总部（华盛顿）', None),
    'c_tokyo': ('Nikkei Inc. headquarters (2014.05.03) 1.jpg', '日经总部大楼（东京）', None),
    'c_fab5': ('TSMC Fab5.JPG', '台积电新竹 5 厂', None),
    'c_fab_hsinchu': ('Tsmc factory hsinchu.JPG', '新竹科学园区里的台积电厂房（2009）', None),
    'c_fab3': ('TSMC Fab3 2023-01-05.jpg', '台积电新竹 3 厂', None),
    'c_fab22': ('TSMC fab 22 under construction Kaohsiung, Nanzih District, Taiwan Apr 13, 2024 05-44-42 PM.jpeg', '台积电高雄 22 厂工地（2024-04）', None),
    'c_fab12b': ('Building of Taiwan Semiconductor Manufacturing Fab 12B at night.jpg', '台积电新竹 12B 厂', None),
    'c_morris_fab15': ('104年11月25日 「節能減碳之旅」－馬英九總統訪視「台積公司中科15廠」 (22685574194).jpg', '张忠谋在台积电台中 15 厂（2015）', None),
    'c_morris_2021': ('Morris Chang 2021APEC.jpg', '张忠谋（2021）', None),
    'c_tsmc_na': ('TSMC North America.jpg', '台积电北美子公司（2015）', None),
    'c_twse': ('Market data on display at Taiwan Stock Exchange 20210208.jpg', '台湾证券交易所的行情屏幕', None),
    'c_tsmc_rd': ('TSMC Global R＆D Center.jpg', '台积电全球研发中心（新竹）', None),
    'c_fab12a_b': ('TSMC Fab 12A 02.jpg', '台积电新竹总部与 12A 厂', None),
    'c_hsinchu_fab': ('TSMC fabs in Hsinchu 01.jpg', '新竹科学园区里的台积电厂房', None),
    'c_tsmc_rd_night': ('TSMC Global R＆D Center at night.jpg', '夜间的台积电全球研发中心（新竹）', None),
    'c_hsinchu_tower': ('TSMC fabs in Hsinchu 02.jpg', '夜里的台积电新竹厂区', None),
    'c_wei_itri': ('10.27 總統出席「第9屆工業技術研究院院士授證典禮」 (50536154856).jpg', '魏哲家（2020 年）', None),
    'c_taichung': ("TSMC factory in Taichung's Central Taiwan Science Park.jpg", '台积电台中厂区（中部科学园区）', None),
    'c_blades': ('CAST TURBINE BLADES - NARA - 17470242.jpg', '精密铸造的涡轮叶片（1979 年，美国国家档案馆）', None),
    'c_blade_wax': ('Turbine blade with wax pattern.jpg', '涡轮叶片与铸造它用的蜡模', None),

}

ARTIST = {'c_blades': '美国国家档案馆'}      # 文件页作者栏为“作者不详”的档案照片，署收藏机构

# 片源: (Commons 文件名, 作者 / 机构, 授权, 片名（中文说明）, 是否直接从转码地址按时间切（长片不整段下载）)
VSRC = {
    'morris2013': ('張忠謀親帶研發部.webm', '非凡電視（USTV）', 'CC BY 3.0', '非凡新闻《張忠謀親帶研發部》（2013-09-30）', False),
    'kishida2024': ('TSMC及び地元中小企業との車座 岸田総理.webm', '首相官邸', 'CC BY 3.0', '首相官邸《TSMC及び地元中小企業との車座》（2024-04-06）', False),
    'st2022': ('How ST designs and manufactures semiconductor devices.webm', 'STMicroelectronics', 'CC BY 3.0', '意法半导体《How ST designs and manufactures semiconductor devices》（2022）', False),
    'ibm2022': ('The future of computer chips is being made in Albany, NY.webm', 'IBM Research', 'CC BY 3.0', 'IBM 研究院《The future of computer chips is being made in Albany, NY》（2022）', False),
    'wh2025': ('President Donald Trump Makes an Investment Announcement.webm', 'The White House', '公有领域', '白宫《President Donald Trump Makes an Investment Announcement》（2025-03-03）', True),
}
# 名称: (片源, 起点秒, 时长, 画面说明, 裁切)。只取干净的时段：没有片中字幕、台标、别家公司标志（逐帧审过）
CLIPS = {
    # 非凡新闻：裁掉右侧竖排标题、右上台标、底部字幕条与天气框
    'v_morris13': ('morris2013', 93.5, 7.7, '张忠谋（2013 年，非凡新闻）', (0.012, 0.135, 0.765, 0.725)),
    # 首相官邸：魏哲家发言（裁掉右侧姓名牌与底部日文字幕）
    'v_wei_jasm': ('kishida2024', 39.6, 11.5, '魏哲家在熊本，谈台积电日本工厂（2024-04-06，首相官邸）', (0.06, 0.0, 0.61, 0.80)),
    # 白宫：魏哲家讲完，握手（2025-03-03 宣布对美追加投资 1000 亿美元）
    'v_wei_wh': ('wh2025', 470.5, 13.0, '魏哲家在白宫宣布对美投资（2025-03-03）', None),
    # 意法半导体宣传片里没有叠字的几段：光刻区、晶圆、电镜检查；无尘室与晶圆；封装测试设备
    'v_st_fab': ('st2022', 28.4, 8.0, '现代晶圆厂内部（意法半导体资料片）', None),
    'v_st_clean': ('st2022', 244.6, 2.7, '无尘室与晶圆（意法半导体资料片）', None),
    'v_st_back': ('st2022', 110.6, 2.9, '芯片封装测试设备（意法半导体资料片）', None),
    # IBM 研究院纽约州奥尔巴尼研发晶圆厂：不取带 IBM、ASML 等标志的镜头，不取人物采访与片中字幕
    'v_ibm_wafer': ('ibm2022', 129.0, 8.8, '做好芯片的晶圆（IBM 研究院资料片）', None),
    'v_ibm_foup': ('ibm2022', 120.0, 4.3, '装晶圆的晶圆盒送进机台（IBM 研究院资料片）', None),
    'v_ibm_fab': ('ibm2022', 166.6, 3.3, '晶圆厂无尘室（IBM 研究院资料片）', None),
    'v_ibm_fab2': ('ibm2022', 217.0, 5.9, '晶圆厂无尘室（IBM 研究院资料片）', None),
}


def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(5 * (k + 1))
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


def curl(url, dst):
    for k in range(8):
        r = subprocess.run(['curl', '-sL', '-w', '%{http_code}', '-A', UA['User-Agent'], '-o', dst + '.part', url], capture_output=True, text=True)
        if r.stdout.strip() in ('200', '206') and os.path.getsize(dst + '.part') > 5000:
            os.replace(dst + '.part', dst); return
        time.sleep(min(60 * 2 ** k, 900))
    raise RuntimeError(url)


def photos():
    from PIL import Image, ImageOps
    cp = os.path.join(MDIR, 'credits.json'); credits = json.load(open(cp))
    raw = {}
    for name, (fn, use, crop) in PHOTOS.items():
        out = os.path.join(MDIR, name + '.jpg')
        if os.path.exists(out) and name in credits: continue
        ii, meta = info(fn)
        if not any(k in meta['license'].lower() for k in OK): print('SKIP license', name, meta['license']); continue
        if fn not in raw:
            loc = os.path.join(os.environ.get('DL', '/nonexistent'), fn)
            if os.path.exists(loc): raw[fn] = loc
            else:
                w0 = ii['width']
                d = api(dict(action='query', titles='File:' + fn, prop='imageinfo', iiprop='url',
                             iiurlwidth=max([b for b in (3840, 1920, 1280, 960, 500) if b < w0] or [w0])))   # 只给标准尺寸档
                u = list(d['query']['pages'].values())[0]['imageinfo'][0]['thumburl']
                raw[fn] = os.path.join(MDIR, '_dl_' + name); curl(u, raw[fn]); time.sleep(10)
        im = ImageOps.exif_transpose(Image.open(raw[fn])).convert('RGB')
        if crop:
            W0, H0 = im.size; im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
        im.thumbnail((2400, 2400), Image.LANCZOS); im.save(out, quality=92)
        if name in ARTIST: meta['artist'] = ARTIST[name]
        credits[name] = dict(file=fn, page=meta['page'], artist=meta['artist'], license=meta['license'], use=use, date=meta['date'],
                             **({'note': '裁切自原图'} if crop else {}))
        json.dump(credits, open(cp, 'w'), ensure_ascii=False, indent=1)
        print('ok', name, im.size, meta['license'], '|', meta['artist'][:40], flush=True)
    for p in os.listdir(MDIR):
        if p.startswith('_dl_'): os.remove(os.path.join(MDIR, p))


def videos():
    os.makedirs(VDIR, exist_ok=True); os.makedirs(CLIPDIR, exist_ok=True)
    p = os.path.join(MDIR, 'ia_clips.json'); m = json.load(open(p))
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
        else: curl(tr_url(fn), dst)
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
        m[name] = dict(source=f'{who} · {lic} · Wikimedia Commons', title=title, ia='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fn.replace(' ', '_')),
                       start=t0, dur=d, note=note)
    json.dump(m, open(p, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    photos()
    videos()
