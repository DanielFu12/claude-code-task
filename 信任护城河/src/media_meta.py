# 素材说明（画面左下 / 右下的小字）、取景中心、视频起点
CAPS = {}
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s
_cap('nasa_open nasa_hill', '猎鹰飞船的降落伞试验 · 美国航天局'); _cap('nasa_three nasa_mod', '猎户座飞船的降落伞 · 美国航天局')
_cap('ds_sign ds_front ds_mix ds_rx ds_sell ds_pick ds_nurse ds_lab', '老影片《药剂师》，1946 年 · 公有领域'); _cap('gr_front gr_brake gr_wheel gr_lift gr_cust gr_sign gr_boys gr_brk2', '老影片《汽车维修》，1940 年 · 公有领域')
_cap('cr_ready cr_bag cr_side cr_dum cr_hit', '碰撞试验短片，1970 年代 · 公有领域'); _cap('ib_hq ib_tech ib_con ib_room ib_reel ib_led ib_core', 'IBM 影片《On Guard!》，1956 年 · 公有领域'); _cap('vs_drug vs_cash vs_med', '美国商店资料镜头，约 1971 年 · Prelinger')
_cap('rg_pledge rg_pledge2 rg_try rg_fold2 rg_sky rg_wait rg_land rg_fold rg_pack rg_jump rg_line rg_door rg_rain', '美国陆军影片《叠伞兵》，1967 年 · 公有领域'); _cap('kn_door kn_can kn_alt', '美国陆军影片《金骑士》，1969 年 · 公有领域')
_cap('rg_1 rg_2 rg_3 rg_4 rg_5 rg_6 rg_7 rg_8', '叠伞兵 · 美国陆军照片，公有领域'); _cap('munger', '查理·芒格 · 维基共享资源'); _cap('buf1 buf2', '沃伦·巴菲特 · 维基共享资源')
_cap('stent1', '涂药支架 · 美国食品药品监督管理局'); _cap('stent3', '支架里的血流模拟 · 维基共享资源'); _cap('cath2 cath3 cath5', '心脏导管室（示意） · 维基共享资源')
_cap('bay1 bay2 bay3', '老的拜耳阿司匹林药瓶 · 维基共享资源'); _cap('cvs1 cvs2 cvs3', '美国连锁药店 CVS · 维基共享资源'); _cap('asp1', '阿司匹林药片（示意） · 维基共享资源')
_cap('wri1 wri3', '箭牌口香糖 · 维基共享资源'); _cap('wri2 wri4', '箭牌口香糖广告，1920 年 · 公有领域'); _cap('dime1 dime2', '美国十美分硬币 · 美国铸币局')
_cap('gm1 gm2', '通用汽车总部，底特律 · 维基共享资源'); _cap('gm3 gm4', '通用汽车的工厂 · 维基共享资源'); _cap('bagd1 bagd2', '打开后的安全气囊（示意） · 维基共享资源'); _cap('autoliv1 autoliv2', '奥托立夫的气囊 · 维基共享资源'); _cap('ct1 ct2 ct3', '政府碰撞试验 · 美国公路交通安全管理局')
_cap('cfm1 cfm3 cfm4', 'CFM56 发动机检修 · 美军照片，公有领域'); _cap('cfm2', '发动机检修（示意） · 维基共享资源'); _cap('blade1 blade2', '涡轮叶片 · 维基共享资源')
_cap('tyl1 tyl3', '泰诺药瓶 · 维基共享资源'); _cap('hur1 hur2 hur3', '飓风过后的海岸 · 美国政府照片'); _cap('mp1 mp4', '香港地铁站，带着奶粉的旅客，2013 年 10 月 · 维基共享资源'); _cap('mp2', '红磡站的奶粉限带告示，2013 年 3 月 · 维基共享资源'); _cap('mp3', '香港街头的奶粉广告，2012 年 · 维基共享资源')
_cap('chi1', '芝加哥（示意） · 美国国会图书馆'); _cap('lowu1 lowu2 lowu3', '罗湖口岸 · 维基共享资源'); _cap('bpad1 bpad2', '刹车片 · 维基共享资源'); _cap('wsh1 wsh2 wsh3', '玻璃水（示意） · 维基共享资源'); _cap('umbw1 umbw2 umbw3', '大风里的伞 · 维基共享资源')
FOC = dict(munger=dict(fith=1, x=0.76, soft=150), buf1=dict(fith=1, x=0.74, soft=130), buf2=dict(fith=1, x=0.74, soft=130), tyl2=dict(fith=1, x=0.72, soft=90), rg_2=dict(h=(0.5, 0.26)), gm2=dict(h=(0.5, 0.35)), wsh2=dict(h=(0.5, 0.4)), nasa_open=dict(h=(0.5, 0.45)), fam_walk=dict(fith=1, x=0.70, soft=150, bgk=0.75), dr_red=dict(v=(0.4, 0.5)))
OFF = dict(gr_brk2=1.6, pill_hand=1.0, pill_doc=2.4, rx_counter=2.2, news_paper=3.2, rain_two=11.5, rg_pledge=1.6, rg_pledge2=2.6, rg_try=1.6, rg_pack=2.0, kn_door=1.6, kn_can=5.0, kn_alt=1.0, rg_fold=0.8, rg_wait=2.6, sky_plane=4.0, ds_sell=1.0, cr_bag=1.0)
