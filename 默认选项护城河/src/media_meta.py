# 素材说明（画面角落小字）、取景中心（v 竖版 / h 横版 / p 小画框）、视频起点。未列出的图片自动写“作者 · 维基共享资源”，视频写“实拍 · Mixkit”。
WC = ' · 维基共享资源'
SY = '示意 · Mixkit'
CAPS = {}
for _f in (os.listdir(os.path.join(MEDIA, 'clips')) if os.path.isdir(os.path.join(MEDIA, 'clips')) else []):
    if _f.endswith('.mp4'): CAPS[_f[:-4]] = SY
for _k in ('pl_plow', 'pl_climb', 'pl_load', 'pl_slide', 'pl_walk'): CAPS[_k] = '美国老影片：孩子们玩雪橇 · archive.org'
for _k in ('cf_alarm', 'cf_alarm2', 'cf_cups', 'cf_serve'): CAPS[_k] = '1961 年咖啡短片 · archive.org'
for _k in ('lob_walk', 'lob_pop', 'lob_cust'): CAPS[_k] = '1957 年影院短片《Let’s All Go to the Lobby》· archive.org'
def _by(k): return (__import__('re').split(r' from | / |/|, PNG| at English| \(| \|', (CREDIT.get(k) or {}).get('artist', '') or '')[0].strip(' ,') or '图')[:24]
def _cap(ks, s):
    for k in ks.split(): b = _by(k); CAPS[k] = s + ('' if b in '?图' else '，' + b) + WC
_cap('ap_1 ap_3 ap_4 ap_5', '苹果总部 Apple Park'); _cap('ap_2', '苹果原总部，库比蒂诺'); _cap('g_logo1 g_sign g_welcome g_june1 g_cam g_open g_and gplex_hq g_bay', '谷歌总部，山景城')
_cap('court1 court2 court3', '华盛顿的联邦法院大楼'); _cap('iphone1_b', '第一代 iPhone'); _cap('iphone_mw2 iphone_mw3 jobs_iphone', '2007 年，第一代 iPhone 亮相')
_cap('ms_air ms_92 ms_sign ms_center ms_aerial', '微软总部，雷德蒙德'); _cap('munger mun_2', '查理·芒格'); _cap('ibm2 compaq1', '早期的个人电脑（示意）'); _cap('thinkpads', '笔记本电脑（示意）'); _cap('wp7_street', '2010 年，微软手机系统的发布广告')
_cap('yh_1 yh_2 yh_3', '雅虎总部，森尼韦尔'); _cap('pic_1', '谷歌开发者大会，2019 年'); _cap('cue_1 cue_2', '苹果高管埃迪·库伊，2025 年'); _cap('tube_1', '牛津广场站，2022 年罢工（示意）'); _cap('tube_2', '伦敦地铁因罢工关站的告示，2025 年（示意）'); _cap('tube_3', '罢工中的伦敦斯特拉特福站，2025 年（示意）'); _cap('tube_4', '伦敦地铁罢工告示（示意）')
_cap('az_1 az_2 az_3', '亚马逊总部的球形温室，西雅图'); _cap('sl_old sl_fly sl_old2', '木雪橇'); _cap('sl_lug', '上世纪初的滑雪橇（示意）'); _cap('fp_1 fp_2 fp_4 fp_5 fp_6', '雪地上的脚印'); _cap('pc_1 pc_2', '爆米花（示意）'); _cap('bar_1 bar_2 bar_3 bar_4', '咖啡师（示意）')
_cap('g1_ev g1_a g1_f', '2008 年，第一部安卓手机 G1'); _cap('and_g and_s', '谷歌总部的安卓雕像'); _cap('ftc', '美国联邦贸易委员会'); _cap('cafe_net cafe_net2', '网吧（示意）'); _cap('cin_a cin_b', '电影院（示意）'); _cap('vend', '自动咖啡机（示意）')
_cap('mit', '麻省理工学院'); _cap('stan stan2', '斯坦福大学'); _cap('penn', '宾夕法尼亚大学'); _cap('moz_1 moz_2 moz_3', '火狐浏览器背后的谋智公司，2017 年'); _cap('fl_1 fl_2 fl_3', '手机手电筒（示意）')
FOC = dict(moz_3=dict(h=(0.42, 0.42), v=(0.62, 0.45)), ftc=dict(h=(0.4, 0.2), v=(0.25, 0.05)), munger=dict(h=(0.5, 0.2), x=0.80, soft=150), g_logo1=dict(v=(0.62, 0.5)), g_sign=dict(v=(0.55, 0.5)), ap_1=dict(v=(0.72, 0.6)), yh_3=dict(v=(0.5, 0.5)), court3=dict(v=(0.5, 0.4), h=(0.5, 0.35)), court1=dict(h=(0.5, 0.45)), cue_1=dict(h=(0.5, 0.36), v=(0.5, 0.5)), jobs_iphone=dict(v=(0.42, 0.5)), g_welcome=dict(v=(0.62, 0.5)), ms_92=dict(v=(0.35, 0.5)), sl_old=dict(v=(0.55, 0.5)), fp_5=dict(v=(0.35, 0.5)), wp7_street=dict(v=(0.4, 0.5)), tube_2=dict(h=(0.5, 0.42)), bar_1=dict(h=(0.5, 0.35)), gplex_hq=dict(h=(0.5, 0.45), v=(0.4, 0.5)), iphone1_b=dict(h=(0.5, 0.45)))
OFF = {}
