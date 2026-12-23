# 素材说明（画面角落小字）、取景中心（v 竖版 / h 横版 / p 小画框）、视频起点。未列出的图片自动写“作者 · 维基共享资源”，视频写“实拍 · Mixkit”。
WC = ' · 维基共享资源'
SY = '示意 · Mixkit'
CAPS = {k: SY for k in 'mt_big mt_talk mt_sil mt_screen counter_w hall think office_night laptop meeting typing_phone ph_type phone_boy note st_teach st_write bk_knead bk_dough bk_flour bk_shape stall_worker market1 market2 crowd_gz crowd_wh nj_street wh_fork wh_worker shop_counter card_pay coins ap1 ap2 snow station food_wok food_serve of_tab of_open office2 st_night diners'.split()}
for _k in ('m_line', 'm_axle', 'm_wheel', 'm_drop', 'm_body', 'm_body2', 'm_car', 'm_shaft', 'm_top', 'm_eng', 'm_hand'): CAPS[_k] = '1936 年雪佛兰工厂影片（示意）· archive.org'
for _k in ('h_orc', 'h_cond', 'h_wind', 'h_vio', 'h_cel', 'h_back', 'h_wide', 'h_big', 'h_fl', 'h_orc3'): CAPS[_k] = '1944 年交响乐团影片 · archive.org'
def _by(k): return (__import__('re').split(r' from | / |/|, PNG', (CREDIT.get(k) or {}).get('artist', '') or '')[0].strip(' ,') or '图')[:24]
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s + '，' + _by(k) + WC
for _k in ('cad_trans', 'cad_axle', 'cad_axles', 'cad_wire'): CAPS[_k] = '1973 年凯迪拉克生产线（示意）· 美国国家档案馆'
_cap('gm_dora', '已关闭的通用工厂（示意）'); _cap('ford_kc', '福特堪萨斯城工厂（示意）'); _cap('geely', '汽车装配线（示意）'); _cap('fre_empty fre_work', '弗里蒙特工厂，2010 年'); _cap('fre_pano', '弗里蒙特合资工厂'); _cap('nova', '当年这座工厂生产的雪佛兰 Nova')
_cap('toy_moto', '丰田元町工厂'); _cap('toy_kami', '丰田上乡工厂'); _cap('toy_hq', '丰田总部')
FOC = dict(buffett_2015=dict(h=(0.5, 0.25)), munger=dict(h=(0.5, 0.2), x=0.80, soft=150), fre_pano=dict(v=(0.62, 0.5)), or_stand=dict(h=(0.5, 0.35)), toy_hq=dict(h=(0.5, 0.35)), nova=dict(v=(0.35, 0.5)), cad_axle=dict(h=(0.5, 0.55)), gm_hq1=dict(v=(0.5, 0.5)))
OFF = {}
for _k in ('bun_good', 'bun_bad', 'bun_row_v', 'bun_row_h'): CAPS[_k] = ''
_cap('fre_line fre_ext1 fre_ext2 fre_bots fre_floor', '弗里蒙特的特斯拉工厂'); _cap('gm_hq1 gm_hq2', '底特律，通用汽车总部'); _cap('or_stand or_reh1 or_reh2 or_reh3 or_wald', '乐团排练')
_cap('wf_phi wf_sun wf_chey', '富国银行'); _cap('yh_wd', '永辉超市（北京，2021 年）'); _cap('dl_city', '许昌，胖东来'); _cap('dl_shelf', '永辉超市里的胖东来专区')
_cap('bc_hq', '丹纳赫旗下的贝克曼库尔特'); _cap('wh_rack', '仓库（示意）'); _cap('brk_25', '伯克希尔 2025 年股东大会'); _cap('brk_hq', '伯克希尔总部所在的大楼，奥马哈'); _cap('buffett_2015', '巴菲特，2015 年'); _cap('munger', '芒格，2010 年')
_cap('pe_747', '人民捷运的波音 747'); _cap('sw_85', '西南航空，1985 年'); _cap('sw_ramp', '西南航空，休斯敦机场'); _cap('sw_retro sw_gag sw_front', '西南航空的波音 737'); _cap('sw_equip', '西南航空的地面设备，长岛机场'); _cap('sw_nose', '西南航空早期的 737（博物馆展品）'); _cap('bag_las', '机场搬运行李（示意）')
_cap('hdl_sz', '海底捞，苏州'); _cap('hdl_gr', '海底捞，北京'); _cap('hdl_tab', '海底捞餐桌'); _cap('hdl_dsh', '海底捞，苏州'); _cap('sen_bld', '美国参议院办公楼'); _cap('sen_com', '美国参议院的会议室（示意）')
_cap('bz_shop', '常州的一家馒头包子店（示意）'); _cap('bz_sd', '包子（示意）')
