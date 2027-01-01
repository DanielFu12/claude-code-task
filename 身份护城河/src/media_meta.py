# 素材说明（画面左下 / 右下的小字）、取景中心、视频起点
CAPS = {}
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s
WC = ' · 维基共享资源'; PL = ' · Prelinger'
_cap('market1', '街头的人群（示意） · Mixkit'); _cap('stoke', '老影片里的锅炉工，1926 年（示意，已调色）' + PL); _cap('af_sea af_load af_load2 af_palm', '老影片里的香蕉装船，1935 年（示意）' + PL)
_cap('ld_fleet ld_bank ld_tb ld_mkt ld_mkt2', '伦敦，1920 年代老影片（示意）' + PL)
_cap('gt_a gt_b gt_w', '正式晚宴，1951 年老短片（示意）' + PL)
_cap('pr_field pr_boy pr_sea', '波多黎各的菠萝田，1955 年老短片（示意）' + PL)
_cap('nas_palm nas_ct', '巴哈马，拿骚，约 1920 年 · 美国国家档案馆')
_cap('dd_crowd dd_show dd_turn dd_clap dd_car dd_mir', '老短片《梦想设计》，1956 年（示意）' + PL)
_cap('fh_fur fh_fur2', '皮草时装，1940 年老影片' + PL)
_cap('mg_mir mg_lon', '老短片，1958 年（示意）' + PL)
_cap('dk_full dk_side', '帆船老影片，1940 年代（示意） · 公有领域')
_cap('crowd_wh crowd_gz nj_street', '街景（示意） · Walking China，CC BY 3.0')
_cap('sl_shop', '老影片《做推销员》，1953 年（示意）' + PL); _cap('sh_reg sh_in1 sh_cart', '美国商场老短片，1957 年（示意）' + PL); _cap('dp_in2', '美国百货店老短片（示意）' + PL); _cap('fl_tag', '美国商店老短片，1965 年（示意）' + PL)
_cap('v_pea', '孔雀开屏 · Ankur P，CC BY 2.0'); _cap('v_hkl', '香港，2025 年 · 中国新闻社，CC BY 3.0'); _cap('v_shop v_lab v_queue v_box v_store', '北京，2025 年 · 中国新闻社，CC BY 3.0')
_cap('charles2 charles2b', '《向查理二世献菠萝》，油画，约 1675–1787 年 · 公有领域'); CAPS['charles2'] = '《查理二世接受菠萝》，油画，约 1675 年 · 公有领域'; CAPS['charles2b'] = '《向查理二世献菠萝》，1787 年临摹本 · 公有领域'
_cap('dunm dunm2', '邓莫尔菠萝屋，苏格兰' + WC); _cap('hm_georgev', '爱马仕，巴黎乔治五世大街' + WC); _cap('hermes_paris hermes_paris2', '爱马仕，巴黎' + WC); _cap('hermes_ginza', '爱马仕，东京银座' + WC); _cap('hm_ny', '爱马仕，纽约' + WC); _cap('hm_ams', '爱马仕，阿姆斯特丹' + WC); _cap('hm_1923', '爱马仕 1923 年的广告 · 公有领域')
_cap('hm_scarf hermes_scarf', '爱马仕丝巾' + WC); _cap('birkin birkin2 birkin_croc hm_ostrich', '爱马仕铂金包' + WC); _cap('sams_sz sams_bj', '山姆会员店' + WC); _cap('buf1 buf2 buffett_2015', '沃伦·巴菲特' + WC); _cap('munger', '查理·芒格，2010 年' + WC)
_cap('queue1 queue3', '泡泡玛特门店外排队，香港，2025 年' + WC); _cap('nyc_store pm_sf pm_rot pm_lize pm_zz', '泡泡玛特门店' + WC); CAPS['pm_zz'] = '泡泡玛特售货机，郑州' + WC; _cap('lab_bj', 'Labubu 快闪店，北京，2025 年 6 月' + WC); _cap('browsing', '街头的 Labubu' + WC); _cap('no_labubu', '一家店贴出的告示：“我们不卖 Labubu”' + WC); _cap('lafufu', '仿冒的 Labubu' + WC)
_cap('iphone_orange iphone_back iphone_line ip17a ip17b', 'iPhone 17 Pro' + WC); _cap('iphone1_b', '第一代 iPhone' + WC); _cap('ap_2 ap_5', '苹果公司园区' + WC); _cap('jiao jiao2', '白酒老窖池（示意，泸州）' + WC); _cap('jiao3', '白酒酿造（示意）' + WC); _cap('moutai_bottle mt_bot2', '飞天茅台' + WC); _cap('mt_town', '茅台镇，赤水河畔' + WC); _cap('mt_vendor', '遵义街头的散酒铺（示意）' + WC); _cap('mt_auct', '拍卖会上的茅台，香港' + WC); _cap('banquet', '中式宴会（示意）' + WC)
_cap('yh_in yh_cash dl_shelf', '超市（示意）' + WC); _cap('hdl_tab hdl_gr', '聚餐（示意）' + WC); _cap('wx_dl wx_sz wx_palm', '手机支付（示意）' + WC); _cap('fruitst', '《水果摊》，十八世纪英国讽刺版画 · 公有领域'); _cap('peacock peac1 peac2', '孔雀' + WC); _cap('lg_col lg_pile lg_wall lg_st1 lg_st2', '乐高' + WC); _cap('veblen', '经济学家凡勃伦 · 公有领域')
GK = '格蕾丝·凯莉赴摩纳哥途中，1956 年 4 月 · 环球新闻片，公有领域'
_cap('gk_1 gk_3', GK); _cap('gk_2', '随行的摄影记者，1956 年 4 月 · 环球新闻片，公有领域'); _cap('kelly_red', '爱马仕凯莉包' + WC)
_cap('co_shop co_cart co_monc', 'Costco 门店（示意）' + WC); _cap('costco_int2 co_self', 'Costco 店内（示意）' + WC); _cap('co_card', 'Costco 会员卡（冰岛）' + WC); _cap('co_haul', '在 Costco 买的东西（示意）' + WC)
_cap('pc_pens', '带皮尔·卡丹名字的圆珠笔' + WC); _cap('pc_car', '带皮尔·卡丹标志的汽车' + WC); _cap('pc_shop', '皮尔·卡丹门店，巴黎' + WC); _cap('pc_man', '皮尔·卡丹，1970 年' + WC)
_cap('mt_shelf mt_shelf2 mt_shelf3', '超市里的茅台酒，深圳，2025 年 7 月' + WC); _cap('mt_rest', '餐厅酒柜里的茅台，香港，2020 年' + WC); _cap('mt_2023', '烟酒店里的茅台酒' + WC)
FOC = {'pc_man': dict(v=(0.5, 0.30), h=(0.5, 0.40), fith=1, x=0.70, soft=150), 'munger': dict(fit=1, x=0.76, soft=150), 'charles2': dict(v=(0.52, 0.60), h=(0.5, 0.62)), 'dunm': dict(v=(0.5, 0.42), h=(0.5, 0.34)), 'sams_sz': dict(v=(0.22, 0.5), h=(0.5, 0.45)), 'moutai_bottle': dict(v=(0.5, 0.45), h=(0.5, 0.45))}
OFF = {'gt_a': 1.0, 'cl_try': 1.0, 'wine1': 1.0}
SEG = {}
