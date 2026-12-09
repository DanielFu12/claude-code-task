"""伊斯卡一期素材：维基共享资源上与本期直接相关的照片和影片（逐句对应旁白，见 gg.py）。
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
    # ---- 伊斯卡与特芬（2011-12-12 美国驻以色列大使参观特芬与伊斯卡，美国驻特拉维夫使馆摄，CC BY-SA 2.0）
    'c_i_tef_view': ('Visit to Tefen No.007 (6519765661).jpg', '从特芬工业园远眺加利利山区（2011）', None),
    'c_i_tef_lobby': ('Visit to Tefen No.001.jpg', '斯特夫·韦特海默在特芬（2011）', None),
    'c_i_iscar_mach': ('Visit to Tefen No.029 (6519766963).jpg', '伊斯卡特芬厂区里的设备（2011）', None),
    'c_i_iscar_mach2': ('Visit to Tefen No.034 (6519768395).jpg', '伊斯卡特芬厂区里的设备（2011）', None),
    'c_i_iscar_show': ('Visit to Tefen No.042 (6519768739).jpg', '伊斯卡特芬厂区（2011）', None),
    'c_i_iscar_hand': ('Visit to Tefen No.023 (6519766607).jpg', '在伊斯卡看刀具（2011）', None),
    'c_i_iscar_insp': ('Visit to Tefen No.061 (6519767247).jpg', '在伊斯卡看刀具（2011）', None),
    'c_i_tef_lathe': ('Visit to Tefen No.149 (6519769735).jpg', '斯特夫·韦特海默在特芬的老车床前（2011）', None),
    'c_i_tef_lathe2': ('Visit to Tefen No.150.jpg', '斯特夫·韦特海默在特芬的老车床前（2011）', None),
    'c_i_tef_shop': ('Visit to Tefen No.212 (6519771601).jpg', '特芬的机加工车间（2011）', None),
    'c_i_tef_cnc': ('Visit to Tefen No.218 (6519772797).jpg', '特芬的数控加工车间（2011）', None),
    'c_i_tef_cnc2': ('Visit to Tefen No.228 (6519773191).jpg', '特芬的机加工车间（2011）', None),
    'c_i_tef_park': ('Tefen0034.JPG', '以色列特芬工业园', None),
    'c_i_tef_park2': ('Tefen0049.JPG', '特芬工业园里的露天博物馆', None),
    'c_i_tef_museum': ('Open Museum Tefen (cropped).JPG', '特芬工业园里的露天博物馆', None),
    'c_i_tef_snow': ('Snow in upper Galilee near Tefen 1.JPG', '特芬工业区入口（2013 年冬）', None),
    # ---- 人物
    'c_p_eitan': ('Eitan Wertheimer (cropped).jpg', '埃坦·韦特海默', None),
    'c_p_stef77': ('Stef Wertheimer, 1977 cropped.jpg', '斯特夫·韦特海默（1977）', None),
    'c_p_stef_k': ('Stef Wertheimer (00360251).jpg', '斯特夫·韦特海默（以色列议会照片，1977）', None),
    'c_p_stef11': ('Stef Wertheimer at Kfar Zeitim 2013.jpg', '斯特夫·韦特海默', None),
    # ---- 地点
    'c_g_nahariya42': ('1516-26-Nahariya-1942.jpg', '纳哈里亚（1942）', None),
    'c_g_nahariya62': ('15-26-Nahariya-1962.jpg', '纳哈里亚（1962）', None),
    'c_g_nahariya': ('Areal view of Nahariya.jpg', '纳哈里亚', None),
    'c_g_galilee': ('Ancient hills, Upper Galilee.jpg', '上加利利的山丘', None),
    'c_g_kfarvradim': ('144020 kfar vradim landscapes PikiWiki Israel.jpg', '特芬旁的克法尔弗拉迪姆', None),
    'c_g_daegu': ('Daegu from Migliore.jpg', '韩国大邱', None),
    'c_g_taegutec': ('Ambassador Mark Lippert visits TaeguTec Ltd, the world’s oldest manufacturer of tungsten in Daegu, South Korea. (20074866301).jpg', '特固克大邱工厂（2015，美国驻韩使馆）', None),
    'c_g_dalian': ('Dalian Skyline Enhanced.jpg', '中国大连', None),
    'c_g_dalian2': ('Aerial view of Dalian, China.JPG', '中国大连', None),
    'c_g_dalian_port': ('Dalian harbour.JPG', '大连港', None),
    'c_g_tungaloy': ('Tungaloy hq.JPG', '泰珂洛总部（福岛县磐城市，2011-12）', None),
    'c_g_iwaki_ts': ('2011 Tōhoku earthquake and tsunami damage Iwaki, Fukushima 1.JPG', '海啸过后的磐城（2011）', None),
    'c_g_iwaki_ts2': ('Devastation after tsunami in Iwaki.jpg', '海啸过后的磐城（2011）', None),
    'c_g_iwaki_ts3': ('Tsunamiruins near Iwaki.jpg', '海啸过后的磐城（2011）', None),
    'c_g_omaha_snow': ('Snow in Omaha 1-26-2021 (2) (50899264938).jpg', '冬天的奥马哈', None),
    # ---- 2006 年战争
    'c_g_kippenheim': ('Kippenheim Synagoge 927.jpg', '基彭海姆的犹太会堂旧址（斯特夫出生的德国小镇）', None),
    'c_g_haifa1930': ('Air films (1937). Haifa Harbour, gen(eral) view LOC matpc.17059.jpg', '英国托管时期的海法港（1937）', None),
    'c_w_ks_hole': ('Katyusha hole in Kiryat Shmona street (218529585).jpg', '火箭弹落在以色列北部基里亚特·谢莫纳的街上（2006）', None),
    'c_w_ks_bldg': ('Damaged building in Kiryat Shmona (218528569).jpg', '基里亚特·谢莫纳被火箭弹击中的建筑（2006）', None),
    'c_w_ks_mall': ('Roof of mall damaged by Katyusha (218530594).jpg', '基里亚特·谢莫纳被火箭弹击中的商场屋顶（2006）', None),
    'c_w_kv_house': ('113151 katyusha hit a house in kfar-veradim PikiWiki Israel.jpg', '火箭弹击中特芬旁克法尔弗拉迪姆的民宅（2006）', None),
    'c_w_kv_house2': ('113152 katyusha hit a house in kfar-veradim PikiWiki Israel.jpg', '火箭弹击中特芬旁克法尔弗拉迪姆的民宅（2006）', None),
    'c_w_haifa_car': ('Haifa car damaged by shrapnel July 17 2006.jpg', '海法被弹片击中的汽车（2006-07-17）', None),
    'c_w_haifa_last': ('Final day of the war sees Katyusha rockets in Haifa.jpg', '战争最后一天，海法遭火箭弹袭击（2006）', None),
    'c_w_ks_after': ('Qiryat Shmona after the 2006 Lebanon War.jpg', '战后的基里亚特·谢莫纳（2006）', (0, 0, 1, 0.86)),
    # ---- 2008 年危机
    'c_f_lehman': ('Lehman Brothers-NYC-20080915.jpg', '雷曼兄弟纽约总部（2008-09-15）', None),
    'c_f_lehman_ts': ('Lehman Brothers Times Square by David Shankbone.jpg', '时报广场的雷曼兄弟大楼（2008-09）', None),
    # ---- 钨与刀片
    'c_t_wolf_hunan': ('Wolframite Hunan.jpg', '黑钨矿（中国湖南）', None),
    'c_t_wolf_cn': ('Wolframite, quartz, arsénopyrite, calcite, pyrite (Chine).JPG', '黑钨矿（中国）', None),
    'c_t_tungsten': ('Wolfram evaporated crystals and 1cm3 cube.jpg', '金属钨', None),
    'c_t_ins1': ('Cutting inserts (1).jpg', '可换刀片', None),
    'c_t_ins2': ('Cutting inserts (2).jpg', '可换刀片', None),
    'c_t_ins3': ('Cutting inserts (3).jpg', '可换刀片', None),
    'c_t_ins4': ('Cutting inserts (4).jpg', '可换刀片', None),
    'c_t_wsp': ('Wendeschneidplatte.Wolframcarbid.P1149516.jpg', '硬质合金刀片', None),
    'c_t_lathe_tool': ('LatheCarbideTippedTool.jpg', '车刀上的硬质合金刀片', None),
    'c_t_tooling': ('Tooling system.jpg', '刀杆与刀片', None),
    'c_t_makino': ('Makino Titanium-Cutting.jpg', '加工中心切削钛合金', None),
    'c_t_tools001': ('Cutting tools001.jpg', '各种切削刀具', None),
    'c_t_vhm': ('VHM-WSP-F-R.jpg', '硬质合金刀片', None),
    'c_inserts': ('Tungsten carbide inserts.jpg', '硬质合金刀片', None),
    'c_facemill': ('Carbide tipped face mill (3).jpg', '装硬质合金刀片的面铣刀', None),
    'c_mills': ('MillingCuttersWithCuttingInserts.jpg', '可换刀片的铣刀', None),
    'c_cnc_sparks': ('Sparks fly at metal tech 150623-F-CB366-093.jpg', '数控机床铣削金属', None),
    'c_m_imtex': ('IMTEX 2025 (Bangalore International Exhibition Centre) 77.jpg', '机床展上的刀具（印度 IMTEX，2025）', None),
}

ARTIST = {'c_t_ins1': 'Pavel Sevela', 'c_t_ins2': 'Pavel Sevela', 'c_t_ins3': 'Pavel Sevela', 'c_t_ins4': 'Pavel Sevela', 'c_g_daegu': 'Thorfinn Stainforth', 'c_g_haifa1930': 'Matson Collection', 'c_g_iwaki_ts3': 'Løken', 'c_f_lehman_ts': 'David Shankbone', 'c_t_wolf_hunan': 'M123', 'c_t_lathe_tool': 'Glenn McKechnie', 'c_t_tungsten': 'Alchemist-hp', 'c_w_ks_after': 'Lior Golgher', 'c_w_haifa_car': 'Jokeofanarticle', 'c_g_nahariya42': 'Survey of Palestine', 'c_g_kfarvradim': 'PikiWiki Israel', 'c_w_kv_house': 'PikiWiki Israel', 'c_w_kv_house2': 'PikiWiki Israel', 'c_p_eitan': 'Shlomo Shoham', 'c_g_nahariya': 'Asaf.Z', 'c_facemill': 'Sevela.p', 'c_mills': 'Julius Schroeder', 'c_i_tef_park': 'Yair Talmor'}

# 前几期已入库、授权清楚的照片：直接复用（文件与署名照抄）
REUSE = {
    'c_buffett_2010': '精密铸件', 'c_buffett_ku': '精密铸件', 'c_bh2025': '精密铸件', 'c_bh2025_stage': '精密铸件',
    'c_munger': '精密铸件', 'c_brk2015': '精密铸件', 'c_west_omaha': '精密铸件', 'c_kiewit': '精密铸件', 'c_omaha_harrah': '精密铸件',
    'c_787_tails': '精密铸件', 'c_a321_fal': '精密铸件', 'c_bsc_line': '精密铸件', 'c_ge90': '精密铸件', 'c_genx_core': '精密铸件',
    'c_bnsf_coal': 'BNSF', 'c_bnsf_bridge': 'BNSF', 'c_bnsf_im': 'BNSF', 'c_lehman': 'BNSF', 'c_abel': 'BNSF',
    'c_nfm_kc': '内布拉斯加家具城', 'doc_proposal1': '内布拉斯加家具城', 'buffett_2015': '内布拉斯加家具城',
}

# 片源: (Commons 文件名, 作者 / 机构, 授权, 片名（中文说明）, 是否直接从转码地址按时间切（长片不整段下载）)
VSRC = {
    'vlathe': ('CNC lathe.webm', 'Wikimedia Commons 用户', 'CC BY 3.0', '《CNC lathe》', False),
    'gear': ('Drilling a gear wheel on a turning machine.WebM', 'Wikimedia Commons 用户', 'CC0', '《Drilling a gear wheel on a turning machine》', False),
    'plug': ('A milling machine cutting a plug.ogv', 'Wikimedia Commons 用户', 'CC BY 3.0', '《A milling machine cutting a plug》', False),
    'nicer': ('Machining NICER’s Patches (SVS14610 - Machine Shop B-roll - Part 1).webm', '美国国家航空航天局（NASA）', '公有领域', '《Machining NICER’s Patches》', False),
    'denford': ('Denford Novaturn CNC Lathe (video) - Nottingham Hackspace.webm', 'Wikimedia Commons 用户', 'CC BY-SA 2.0', '《Denford Novaturn CNC Lathe》', False),
    'imtex': ('IMTEX 2025 (Bangalore International Exhibition Centre) 03.webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《IMTEX 2025》', False),
    'mlg': ('3rd MLG Machine Shop Innovation (996715).webm', '美国空军', '公有领域', '《3rd MLG Machine Shop Innovation》', False),
    'noaa_ts': ('Remembering 2011’s Tohoku Earthquake and Tsunami (NESDIS 2021-03-11 684 Tsunami-Spin).webm', '美国国家海洋和大气管理局（NOAA）', '公有领域', '《Remembering 2011’s Tohoku Earthquake and Tsunami》', False),
    'kitaib': ('Tsunami 20110311 Kita-Ibaraki Japan.ogv', 'Wikimedia Commons 用户', 'CC BY 3.0', '《Tsunami 20110311 Kita-Ibaraki Japan》', False),
    'dalian': ('Dalian Liaoning, China.webm', 'Wikimedia Commons 用户', '', '《Dalian Liaoning, China》', False),
    'cnc': ('EGU-Metall CNC-Fräsen Aluminium.webm', 'EGU-Metall', 'CC BY-SA 3.0', '《CNC-Fräsen Aluminium》', False),
    'kunsan': ('Aircraft Metal Technology Kunsan (971264).webm', '美国空军', '公有领域', '《Aircraft Metal Technology》', False),
    'omaha_fly': ('Flying over Omaha HD Photography Drone.webm', 'Wikimedia Commons 用户', 'CC BY 3.0', '《Flying over Omaha》', False),
}
# 名称: (片源, 起点秒, 时长, 画面说明, 裁切)。审片后填写
CLIPS = {
    'v_lathe': ('vlathe', 0.0, 8.3, '数控车床上，刀片车削工件', None),
    'v_cnc': ('cnc', 20.0, 9.0, '数控铣床加工铝件', None),
    'v_cnc2': ('cnc', 33.0, 9.0, '数控铣床加工铝件', None),
    'v_kunsan_lathe': ('kunsan', 21.0, 8.0, '车床加工', (0.0, 0.0, 0.84, 0.84)),
    'v_kunsan_mill': ('kunsan', 5.0, 5.6, '铣床加工', (0.0, 0.0, 0.84, 0.84)),
    'v_noaa_ts': ('noaa_ts', 0.0, 11.4, '2011 年东日本大地震海啸的波高模拟（NOAA）', (0.0, 0.1, 0.86, 0.86)),
    'v_omaha': ('omaha_fly', 154.0, 9.0, '奥马哈市中心航拍', None),
    'v_omaha2': ('omaha_fly', 126.0, 9.0, '奥马哈市中心航拍', None),
    'v_nicer': ('nicer', 99.4, 5.5, '机械师在数控机床前操作', None),
    'v_nicer_mill': ('nicer', 105.3, 10.0, '数控铣床切削，冷却液喷向刀具', None),
    'v_imtex': ('imtex', 0.0, 10.4, '印度班加罗尔国际机床展上的数控车床（2025）', None),
}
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
                if ii.get('thumburl'): std = []
                else: std = [b for b in (3840, 1920, 1280, 960, 500, 330) if b < w0]
                if std:                                  # 只取标准尺寸档的缩略图（非标准尺寸会被 429）
                    try: d = api(dict(action='query', titles='File:' + fn, prop='imageinfo', iiprop='url', iiurlwidth=max(std)))
                    except Exception as e: print('MISS', name, fn, e, flush=True); continue
                    u = list(d['query']['pages'].values())[0]['imageinfo'][0]['thumburl']
                else: u = ii.get('thumburl') or ii['url']   # 批量预取到的 1920 档（原图更小时即原图）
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
