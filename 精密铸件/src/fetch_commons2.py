"""精密铸件一期素材：维基共享资源上与本期直接相关的照片和影片（逐句对应旁白，见 gg.py）。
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
    # ---- 熔模铸造（失蜡法）
    'c_pour': ('Metal being poured during the investment casting process..jpg', '熔模铸造：往陶瓷型壳里浇注金属', None),
    'c_lw_wax': ('Lost Wax-Model of apple in wax.jpg', '失蜡法第一步：蜡做的模样', None),
    'c_lw_mold': ('Lost Wax-Moldmaking of an apple.jpg', '失蜡法：做模', None),
    'c_lw_plaster': ('Lost Wax-Model of apple in plaster.jpg', '失蜡法：蜡模裹进耐火材料', None),
    'c_lw_bronze': ('Lost Wax-Apple in bronze.jpg', '失蜡法：铸成的金属件', None),
    'c_slurry': ('Recasting Missing Parts at the Philadelphia Foundry (23604576084).jpg', '蜡模蘸陶瓷浆、裹型壳（费城一家铸造厂）', None),
    'c_slurry2': ('Recasting Missing Parts at the Philadelphia Foundry (23609188664).jpg', '蜡模蘸陶瓷浆、裹型壳（费城一家铸造厂）', None),
    'c_blade_wax': ('Turbine blade with wax pattern.jpg', '涡轮叶片与铸造它用的蜡模', None),
    'c_blade_wax2': ('Turbine blade wax piece.jpg', '涡轮叶片的蜡模', None),
    'c_mishmar': ('Treasure of Nahal Mishmar (5).JPG', '纳哈尔米什马尔出土的铜器（约公元前 3500 年，以色列博物馆）', None),
    'c_mishmar2': ('Treasure of Nahal Mishmar (7).JPG', '纳哈尔米什马尔出土的铜器（约公元前 3500 年，以色列博物馆）', None),
    'c_mishmar3': ('Treasure of Nahal Mishmar (4).JPG', '纳哈尔米什马尔出土的铜器（约公元前 3500 年，以色列博物馆）', None),
    # ---- 涡轮叶片
    'c_hpt_blades': ('255-GRC-1982-C-02403 - 1st and 2nd stage HPT blades.jpg', '带冷却孔的高压涡轮叶片（NASA 格伦研究中心，1982）', None),
    'c_blades_core': ('ILA Berlin 2012 PD 238.JPG', '涡轮叶片与内部冷却通道的陶瓷型芯（柏林航展，2012）', None),
    'c_single_crystal': ('255 GRC 1979 03464 EEE - 2 piece single crystal HTP blade.jpg', '单晶涡轮叶片（NASA 格伦研究中心，1979）', None),
    'c_siemens_blade': ('Turbinenschaufel von Siemens 2841.JPG', '燃气轮机叶片上的冷却孔（西门子）', None),
    'c_gt_blades': ('Gas turbine nozzles and blades.jpg', '燃气轮机的导向叶片与转子叶片', None),
    'c_rot_blades': ('Rotating blades of gas turbines.JPG', '燃气轮机的转子叶片', None),
    'c_blades': ('CAST TURBINE BLADES - NARA - 17470242.jpg', '精密铸造的涡轮叶片（1979 年，美国国家档案馆）', None),
    # ---- 发动机
    'c_cutaway': ('Jet engine, cutaway (27441073466).jpg', '喷气发动机剖面', None),
    'c_ge90': ('GE90-115B Turbofan 9397.jpg', 'GE90-115B 发动机', None),
    'c_genx': ('Salon du Bourget 20090619 254.jpg', 'GEnx 发动机（巴黎航展，2009）', None),
    'c_genx_core': ('Detail of GEnx turbofan engine core.jpg', 'GEnx 发动机核心机', None),
    'c_genx2': ('GEnx-Jet-Engine Le Bourget 20110624.jpg', 'GEnx 发动机（巴黎航展，2011）', None),
    'c_trent_xwb': ('A350 Triebwerk TRENT XWB (41066981724).jpg', '罗罗遄达 XWB 发动机（空客 A350）', None),
    'c_trent_xwb2': ('Trent XWB (14088983407).jpg', '罗罗遄达 XWB 发动机', None),
    'c_trent_a350': ('Rolls-Royce Trent XWB on Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 01.jpg', '空客 A350 上的罗罗遄达 XWB（柏林航展，2016）', None),
    'c_testcell': ('Delta Jet Engine Test Cell Facility (40202252053).jpg', '达美航空的发动机试车台', None),
    'c_testcell2': ('Delta Jet Engine Test Cell Facility (47167083591).jpg', '达美航空的发动机试车台', None),
    'c_testcell3': ('Delta Jet Engine Test Cell Facility (47167082771).jpg', '达美航空的发动机试车台', None),
    'c_pw1000g': ('Pratt & Whitney PW1000G - Airbus Family Day 2024 Toulouse 04.jpg', '普惠 PW1000G 发动机（图卢兹，2024）', None),
    'c_pw1000g_m': ('PW1000G (GearedTurbofan) MTU-Museum 20231112 01w.jpg', '普惠 PW1000G 齿轮传动涡扇发动机', None),
    'c_leap': ('LEAP Engine Mockup (40202884051).jpg', 'LEAP 发动机模型', None),
    'c_trent1000': ('Boeing 787 Engine Rolls-Royce Trent 1000.JPG', '波音 787 上的罗罗遄达 1000', None),
    # ---- 锻造与金属
    'c_wg_press': ('Wyman Gordon 50000 ton press.jpg', '怀曼-戈登的五万吨锻压机（美国历史工程档案）', None),
    'c_wg_factory': ('Wyman-Gordon (factory), Worcester, MA.jpg', '怀曼-戈登工厂（马萨诸塞州伍斯特）', None),
    'c_wg_1909': ('Wyman-Gordon (1909 view), Worcester, MA.jpg', '怀曼-戈登工厂（1909 年）', None),
    'c_ti_bar': ('Titan-crystal bar.JPG', '高纯钛晶棒', None),
    'c_ti_products': ('Titanium products.jpg', '钛材', None),
    # ---- 总装线（波音、空客）
    'c_787_s41': ('Boeing 787 Section 41 final assembly.jpg', '波音 787 机头段总装', None),
    'c_787_tails': ('787 Assembly Line Tails (32910230421).jpg', '波音 787 总装线', None),
    'c_787_10': ('Singapore Airlines 787-10 final assembly (41008876271).jpg', '波音 787-10 总装', None),
    'c_bsc_line': ('Boeing South Carolina assembly line (26135377557).jpg', '波音南卡罗来纳工厂总装线', None),
    'c_renton': ('Boeing Plant in Renton, 5-18-2010 (4622746048).jpg', '波音伦顿工厂（737 总装，2010）', None),
    'c_a321_fal': ('A321 final assembly (9351765668).jpg', '空客 A321 总装线', None),
    'c_a320_tj': ('Airbus Tianjin Final Assembly Line in 2008.jpg', '空客天津总装线（2008）', None),
    # ---- 737 MAX 停飞与疫情
    'c_max_bfi': ('Boeing 737 MAX grounded aircraft near Boeing Field, April 2019.jpg', '停飞的 737 MAX（西雅图波音机场，2019-04）', None),
    'c_max_paine': ('Grounded Boeing 737 MAX airplanes at Paine Field, 2019 - 01.jpg', '停在佩恩机场的 737 MAX（2019）', None),
    'c_max_paine2': ('Grounded Boeing 737 MAX airplanes at Paine Field, 2019 - 02.jpg', '停在佩恩机场的 737 MAX（2019）', None),
    'c_max_mwh': ('Boeing 737 MAX grounded at KMWH.jpg', '停放在华盛顿州摩西湖的 737 MAX', None),
    'c_hkg_parked': ('Aircraft parked at Hong Kong International Airport during COVID-19.jpg', '疫情期间停满飞机的香港国际机场', None),
    'c_klm_parked': ('KLM aircraft parked on Schiphol runway during corona crisis.jpg', '疫情期间停在史基浦机场跑道上的荷航飞机', None),
    'c_adl_parked': ('Virgin Australia planes parked at Adelaide Airport.jpg', '疫情期间停在阿德莱德机场的飞机', None),
    'c_empty_ap': ('Empty airport, Covid-19 (50148046817).jpg', '疫情期间空荡的机场', None),
    'c_gatwick': ('Gatwick airport empty (50147815847).jpg', '疫情期间空荡的盖特威克机场', None),
    'c_pek_empty': ('Nearly empty international departures area at PEK amid the COVID-19 pandemic.jpg', '疫情期间几乎空无一人的北京首都机场国际出发厅', None),
    'c_reno': ('COVID-19 Reno Airport 1876.jpg', '疫情期间的里诺机场', None),
    'c_mco': ('The MCO Airport during the coronavirus outbreak.jpg', '疫情期间的奥兰多机场', None),
    # ---- 地点
    'c_sunvalley': ('Sun Valley, Idaho.jpg', '爱达荷州太阳谷', None),
    'c_sunvalley_nara': ('Idaho - Sun Valley - NARA - 23939519.jpg', '爱达荷州太阳谷（美国国家档案馆）', None),
    'c_sunvalley_inn': ('Challenger Inn, ( Sun Valley Inn ), Idaho. Kodachrome by Chalmers Butterfield.jpg', '太阳谷度假村', None),
    'c_sunvalley_fest': ('Sun Valley Music Festival.jpg', '太阳谷', None),
    'c_ketchum': ('Ketchum, Idaho street July 2024.jpg', '太阳谷旁的凯彻姆小镇（2024-07）', None),
    'c_omaha_harrah': ("Omaha Skyline viewed from Harrah's, August 2026.jpg", '奥马哈（2026-08）', None),
    'c_kiewit': ('Omaha to Sioux Falls 151.jpg', '奥马哈基威特大楼，伯克希尔总部所在', None),
    'c_ftc': ('ApexBuildingHighsmith.jpg', '美国联邦贸易委员会总部（华盛顿）', None),
    'c_ftc2': ('Federal Trade Commission Building (53839143157).jpg', '美国联邦贸易委员会总部（华盛顿）', None),
    'c_jenkintown': ('Jenkintown.JPG', '宾夕法尼亚州詹金敦', None),
    # ---- 伊斯卡（下期预告）
    'c_inserts': ('Tungsten carbide inserts.jpg', '硬质合金刀片', None),
    'c_facemill': ('Carbide tipped face mill (3).jpg', '装硬质合金刀片的面铣刀', None),
    'c_mills': ('MillingCuttersWithCuttingInserts.jpg', '可换刀片的铣刀', None),
    'c_cnc_sparks': ('Sparks fly at metal tech 150623-F-CB366-093.jpg', '数控机床铣削金属', None),
    'c_tefen': ('Tefen0034.JPG', '以色列特芬工业园', None),
}

ARTIST = {'c_blades': '美国国家档案馆', 'c_sunvalley_nara': '美国国家档案馆', 'c_facemill': 'Sevela.p', 'c_hpt_blades': 'Donald Huebler（NASA）', 'c_single_crystal': 'Jack Darginsky（NASA）', 'c_mills': 'Julius Schroeder', 'c_sunvalley_inn': 'Chalmers Butterfield', 'c_wg_1909': '作者不详', 'c_tefen': 'Yair Talmor'}

# 前几期已入库、授权清楚的照片：直接复用（文件与署名照抄）
REUSE = {
    'c_buffett_2010': '台积电', 'c_buffett_ku': '台积电', 'c_bh2025': '台积电', 'c_bh2025_stage': '台积电',
    'c_munger': 'BNSF', 'c_blades': '台积电', 'c_brk2015': '内布拉斯加家具城', 'c_west_omaha': '内布拉斯加家具城',
}

# 片源: (Commons 文件名, 作者 / 机构, 授权, 片名（中文说明）, 是否直接从转码地址按时间切（长片不整段下载）)
VSRC = {
    'sculpt': ('The Process of Sculpture- From Clay to Bronze.webm', '美国国家美术馆', '公有领域', '《The Process of Sculpture: From Clay to Bronze》', False),
    'panchaloha': ('Panchaloha.webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《Panchaloha》（印度失蜡铸造）', False),
    'rosegold': ('Lost wax cast rose gold.webm', 'Wikimedia Commons 用户', 'CC BY 2.0', '《Lost wax cast rose gold》', False),
    'trentxwb': ('Rolls-Royce Trent XWB-01.webm', '美国联邦政府', '公有领域', '《Rolls-Royce Trent XWB》', False),
    'b789eng': ('Engine of Boeing 787-9 Dreamliner.webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《Engine of Boeing 787-9 Dreamliner》', False),
    't9cell': ('T-9 Jet Engine Test Cell.webm', '美国空军', '公有领域', '《T-9 Jet Engine Test Cell》', False),
    'f110': ('General Electric F110-GE-100 - 177th Fighter Wing gas turbine engine testing.ogv', '美国空军国民警卫队', '公有领域', '《F110 发动机试车》', False),
    'kunsan': ('Aircraft Metal Technology Kunsan (971264).webm', '美国空军', '公有领域', '《Aircraft Metal Technology》', False),
    'qtr_a350': ('EGPH Qatar A350 take off.webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《EGPH Qatar A350 take off》', False),
    'a350k': ('Airbus A350-1000, Paris Air Show 2019 (VID 20190618 143944).webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《Airbus A350-1000, Paris Air Show 2019》', False),
    'moon787': ('DREAMLINER flying through MOON in 4K.webm', 'Wikimedia Commons 用户', 'CC BY 3.0', '《Dreamliner flying through moon》', False),
    'nor788': ('Norwegian 788 landing at LAS video.webm', 'Wikimedia Commons 用户', 'CC BY-SA 4.0', '《Norwegian 788 landing at LAS》', False),
    'jetblue': ('JetBlue Airbus A220 N3194J take off Boston July 2025.webm', 'Wikimedia Commons 用户', 'CC BY 4.0', '《JetBlue A220 take off Boston》（2025-07）', False),
    'pdx737': ('United Airlines N69826 737-900ER Takeoff Portland Airport (PDX).webm', 'Wikimedia Commons 用户', 'CC BY 3.0', '《737-900ER Takeoff Portland Airport》', False),
    'hel': ('Helsinki-Vantaa Airport.webm', 'Wikimedia Commons 用户', 'CC BY-SA 2.0', '《Helsinki-Vantaa Airport》（疫情期间）', True),
    'haneda': ('20 MINUTES OF SMOOTH TAKEOFFS and LANDINGS at Haneda Airport (HND-RJTT).webm', 'Wikimedia Commons 用户', 'CC BY 4.0', '《Takeoffs and landings at Haneda Airport》', True),
    'haneda_n': ('20 MINS IN Amazing Night Plane Spotting at HANEDA AIRPORT (HND-RJTT) 2026.webm', 'Wikimedia Commons 用户', 'CC BY 4.0', '《Night plane spotting at Haneda Airport》（2026）', True),
    'omaha_fly': ('Flying over Omaha HD Photography Drone.webm', 'Wikimedia Commons 用户', 'CC BY 3.0', '《Flying over Omaha》', True),
    'cnc': ('EGU-Metall CNC-Fräsen Aluminium.webm', 'EGU-Metall', 'CC BY-SA 3.0', '《CNC-Fräsen Aluminium》', True),
}
# 名称: (片源, 起点秒, 时长, 画面说明, 裁切)。审片后填写
CLIPS = {
    'v_sculpt_wax': ('sculpt', 417.0, 6.0, '失蜡法演示：往模具里浇蜡，做出蜡的模样（美国国家美术馆）', (0, 0, 0.86, 1)),
    'v_sculpt_shell': ('sculpt', 570.3, 6.0, '失蜡法演示：蜡模蘸陶瓷浆，裹上型壳（美国国家美术馆）', None),
    'v_sculpt_burn': ('sculpt', 590.8, 4.4, '失蜡法演示：型壳进炉，把蜡熔掉（美国国家美术馆）', None),
    'v_sculpt_pour': ('sculpt', 623.6, 7.6, '失蜡法演示：往空壳里浇进熔化的铜（美国国家美术馆）', None),
    'v_pan_craft': ('panchaloha', 54.0, 12.0, '印度传统失蜡铸造作坊：手工修整蜡模', None),
    'v_qtr_a350': ('qtr_a350', 13.5, 11.0, '空客 A350 起飞（爱丁堡机场）', None),
    'v_a350k': ('a350k', 1.6, 8.0, '空客 A350-1000 降落（2019 年巴黎航展）', None),
    'v_jetblue': ('jetblue', 0.5, 21.0, '夜间的波士顿机场（2025 年）', None),
    'v_pdx737': ('pdx737', 37.0, 12.5, '波音 737 起飞（波特兰机场）', None),
    'v_f110': ('f110', 88.0, 14.0, '发动机试车（美国空军国民警卫队试车间）', None),
    'v_kunsan_mill': ('kunsan', 15.2, 5.6, '铣床加工金属（美国空军群山基地车间）', (0, 0, 1, 0.82)),
    'v_cnc': ('cnc', 25.0, 12.0, '数控铣床加工铝件（德国 EGU-Metall 车间）', None),
    'v_cnc2': ('cnc', 143.0, 10.0, '数控铣床加工铝件（德国 EGU-Metall 车间）', None),
    'v_haneda': ('haneda', 1080.0, 10.0, '东京羽田机场的起降', (0, 0.12, 1, 0.88)),
    'v_hel': ('hel', 0.4, 8.6, '疫情期间几乎空无一人的赫尔辛基机场', None),
    'v_haneda_n': ('haneda_n', 842.0, 10.0, '夜间的东京羽田机场', (0, 0.12, 1, 0.88)),
    'v_omaha': ('omaha_fly', 160.0, 12.0, '奥马哈市中心航拍', None),
    'v_omaha2': ('omaha_fly', 196.0, 10.0, '奥马哈市中心航拍', None),
    'v_kunsan_lathe': ('kunsan', 21.2, 8.6, '车床加工金属（美国空军群山基地车间）', (0, 0, 1, 0.82)),
}
_AU = {}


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
    import shutil
    os.makedirs(MDIR, exist_ok=True)
    cp = os.path.join(MDIR, 'credits.json'); credits = json.load(open(cp)) if os.path.exists(cp) else {}
    for name, ep in REUSE.items():
        src = os.path.join(ROOT, '..', ep, 'assets', 'media')
        if not os.path.exists(os.path.join(MDIR, name + '.jpg')): shutil.copy(os.path.join(src, name + '.jpg'), MDIR)
        credits[name] = json.load(open(os.path.join(src, 'credits.json')))[name]
    json.dump(credits, open(cp, 'w'), ensure_ascii=False, indent=1)
    raw = {}
    for name, (fn, use, crop) in PHOTOS.items():
        out = os.path.join(MDIR, name + '.jpg')
        if os.path.exists(out) and name in credits: continue
        try: ii, meta = info(fn)
        except Exception as e: print('MISS', name, fn, e, flush=True); continue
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
        if who == 'Wikimedia Commons 用户':           # 署名写真实作者
            if fn not in _AU:
                try: _AU[fn] = info(fn, video=True)[1]
                except Exception: _AU[fn] = {}
            who = _AU[fn].get('artist') or who; lic = _AU[fn].get('license') or lic
        m[name] = dict(source=f'{who} · {lic} · Wikimedia Commons', title=title, ia='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fn.replace(' ', '_')),
                       start=t0, dur=d, note=note)
    # 回顾片段：取自本系列《巴菲特与可口可乐》横版成片（只取画面；裁掉角标、出处行与被切断的数字；s1_ko98 取 16:9 图表区，止于原片转场前）
    m['s1_ko88'] = dict(source='本系列《巴菲特与可口可乐》成片', title='1988 年的可口可乐：净资产收益率与市盈率', ia='本系列成片（横版 65.5 s 起）',
                        start=65.5, dur=5.5, note='回顾 · 可口可乐：1988 年买入时')
    m['s1_ko98'] = dict(source='本系列《巴菲特与可口可乐》成片', title='1998 年市盈率 47 倍之后的股价', ia='本系列成片（横版 209 s 起）',
                        start=209.0, dur=8.3, note='回顾 · 可口可乐：1998 年之后')
    json.dump(m, open(p, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    photos()
    videos()
