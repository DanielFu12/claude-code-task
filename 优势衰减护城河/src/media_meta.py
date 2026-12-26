# 素材说明（画面左下 / 右下的小字）、取景中心、视频起点
CAPS = {}
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s
_cap('ic_drill ic_auger ic_meas ic_rule ic_saw ic_plow ic_horse ic_line ic_pond ic_pond2 ic_haul ic_load ic_load2 ic_wagon ic_wagon2 ic_road ic_hoist ic_hoist2 ic_barn ic_barn2', '采冰老影片，1919 年（示意） · 公有领域')
_cap('lc_horse lc_plow lc_saw lc_field lc_canal lc_house lc_house2 lc_car lc_rail lc_ship lc_ship2', '采冰老影片，1902 年（示意） · 美国国会图书馆')
_cap('dk_sail dk_bow dk_mast dk_wheel dk_side dk_up dk_full', '帆船老影片，1940 年代（示意） · 公有领域'); _cap('cc_st1 cc_st2 cc_st3 cc_port cc_tram cc_ox cc_man', '加尔各答街景，1945 年（示意） · 公有领域')
_cap('mb_type mb_plate mb_press mb_sheet mb_fold mb_stack mb_sew mb_bind mb_books mb_final', '老影片《怎样做一本书》，1947 年（示意） · 公有领域'); _cap('sl_knock sl_vac sl_shop sl_desk sl_form sl_pack sl_smile sl_car sl_road sl_walk sl_night', '老影片《做推销员》，1953 年（示意） · Prelinger')
_cap('pg_set pg_light pg_girl pg_neg pg_ret pg_tray pg_show pg_cam pg_view pg_eye pg_album pg_shop pg_shop2 pg_shop3 pg_prints pg_fam pg_fam0', '老影片《摄影这一行》，1946 年（示意） · 公有领域'); _cap('ki_cam ki_load ki_cube ki_end ki_photo', '柯达相机老广告，1960 年代 · Prelinger')
_cap('hs_fridge hs_lib hs_book hs_kid hs_door hs_fam hs_lib2', '老短片，1951 年（示意） · Prelinger'); _cap('gr_front gr_brake gr_cust gr_lift', '老影片《汽车维修》，1940 年（示意） · 公有领域'); _cap('cr_hit', '碰撞试验短片，1970 年代（示意） · 公有领域')
_cap('norway load14', '老照片：装运天然冰（示意） · 维基共享资源'); _cap('gart1 gart2 gart3', '德国杂志上的采冰图，1895 年 · 公有领域'); _cap('inside71', '冰库内部，1871 年版画 · 公有领域'); _cap('wagon38', '送冰车（示意） · 维基共享资源'); _cap('ny_ice', '纽约的天然冰生意，1884 年版画 · 公有领域')
_cap('freshp', '波士顿附近的弗雷什湖，老地图 · 公有领域'); _cap('tudor_m', '图德冰公司纪念牌 · 维基共享资源'); _cap('trophy', '第一船冰运到印度的纪念奖杯，1833 年 · 皮博迪埃塞克斯博物馆'); _cap('icemach', '造冰的机器，老版画（示意） · 惠康收藏馆'); _cap('icechamb', '造冰车间，1900 年（示意） · 公有领域')
_cap('nk_hand nk_dis nk_3310 nk_phone nk_mp nk_mps nk_4 nk_evo nk_prog n95_f n95_fb n95_open n95_all n97_a n97_c n8_f', '诺基亚手机 · 维基共享资源'); _cap('nk_hq nk_mid', '诺基亚当年的总部，芬兰埃斯波 · 维基共享资源'); _cap('nn_1 nn_2 nn_bts', '诺基亚的通信网络设备 · 维基共享资源'); _cap('bst', '北京街头的应急基站车 · 维基共享资源')
_cap('iphone1_b', '第一代 iPhone · 维基共享资源'); _cap('iphone_mw2 iphone_mw3', '2007 年 1 月，iPhone 首次展出 · 维基共享资源'); _cap('lumia_hand lumia_front', '诺基亚的微软系统手机 · 维基共享资源'); _cap('ms_92 ms_center ms_sign', '微软总部，雷德蒙德 · 维基共享资源')
_cap('lg_col lg_grb lg_pile lg_wall lg_tek', '积木 · 维基共享资源'); _cap('lg_st1 lg_st2 lg_st3 lg_win', '乐高门店 · 维基共享资源'); _cap('lgl_in lgl_kr lgl_tw', '乐高乐园 · 维基共享资源'); _cap('scc', '加拿大最高法院，渥太华 · 维基共享资源'); _cap('cjeu', '欧盟法院，卢森堡 · 维基共享资源')
_cap('gk_hq gk_kn gk_tal', 'GEICO 的办公楼 · 维基共享资源'); _cap('gk_76', 'GEICO 的员工在看受损的车，1976 年 · 维基共享资源'); _cap('pg_hq pg_trk', '前进保险 · 维基共享资源'); _cap('brk_25', '伯克希尔股东大会现场，2025 年（示意） · 维基共享资源'); _cap('buffett_2015', '巴菲特，2015 年 · 维基共享资源')
_cap('eb_15 eb_bk', '《大英百科全书》 · 维基共享资源'); _cap('eb_mac eb_mic', '《大英百科全书》第 15 版 · 维基共享资源'); _cap('pc_1 pc_2', '1990 年代的家用电脑（示意） · 维基共享资源')
_cap('ps_g1 ps_g2 ps_g3 ps_g4 ps_g5 ps_g6 ps_cn', '老照相馆的物件（示意） · 维基共享资源'); _cap('ml_dry ml_nor ml_fr fj_lab', '彩色冲印机（示意） · 维基共享资源'); _cap('fj_hq', '富士胶片总部，东京 · 维基共享资源'); _cap('fj_sal', '富士的摄影展厅 · 维基共享资源')
_cap('kodak_film kodak_film2', '柯达胶卷 · 维基共享资源'); _cap('kodak_tower', '柯达总部，罗切斯特 · 维基共享资源'); _cap('schump', '约瑟夫·熊彼特 · 公有领域'); _cap('br19_v br19_h', '第 19 期讲过的老桥（三维示意）')
FOC = {k: dict(fit=True) for k in 'cc_st1 cc_st2 cc_st3 cc_port cc_tram cc_ox cc_man'.split()}
FOC.update(tudor_m=dict(fit=True), nn_2=dict(fith=True), n8_f=dict(fith=True))
OFF = {}
SEG = {}
