# 素材说明（画面左下 / 右下的小字）、取景中心、视频起点
CAPS = {}
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s
WC = ' · 维基共享资源'; PL = ' · Prelinger'
_cap('sv_1', '从太空推近芝加哥 · NASA'); _cap('se_board se_mead se_shut se_shut2 se_shut3', '停业的西尔斯门店 · 维基共享资源'); _cap('st_fly', '芝加哥，远处最高的是西尔斯大厦 · Flickr，CC BY 2.0')
_cap('st_up st_h st_v st_78', '西尔斯大厦，芝加哥' + WC); _cap('sr_cat sr_cat2', '西尔斯的老商品目录' + WC)
_cap('dp_in2 dp_in2b dp_ward dp_park', '美国百货店老短片（示意）' + PL); _cap('sh_in1 sh_cart sh_reg sh_reg2 sh_park sb_carts sb_park', '美国商场老短片，1957 年（示意）' + PL); _cap('fl_wall fl_case fl_reg3 fl_can fl_load fl_num fl_pay fl_bag fl_tag', '美国商店老短片，1965 年（示意）' + PL)
_cap('hw_st hw_gr hw_pal hw_sign hw_car hw_nite', '老短片《好莱坞生活》' + PL); CAPS['hw_nite'] = '好莱坞夜景老短片（示意）' + PL; _cap('al_cam al_reel al_star al_marq al_react2 al_fl al_mk', '老短片《好莱坞的炼金师》，1940 年' + PL)
_cap('ck_stand ck_dr2 ck_home ck_take ck_take0 ck_two ck_up ck_kid ck_kid2', '可口可乐老电视广告，1950 年代 · Prelinger'); _cap('ny_pit ny_board ny_trade ny_cert', '老短片《证券交易所的工作》，1941 年（示意）' + PL); _cap('ws_b ws_air', '纽约，老短片（示意）' + PL)
_cap('ge_gen ge_gen2 ge_crane', '通用电气造汽轮机的老短片 · Prelinger'); _cap('vm_b vm_d vm_e vm_f vm_taxi', '美国影院街景，1960 年代（示意）' + PL); _cap('ym_w ym_w2', '家务老短片，1952 年（示意）' + PL)
_cap('co_shop co_ent co_monc co_tus co_cart co_ext co_irv', 'Costco 门店（示意）' + WC); _cap('costco_int2 co_kin co_kca co_kan co_kan2 co_self co_bake', 'Costco 店内（示意）' + WC); _cap('co_ken', 'Costco 高雄店' + WC); _cap('co_queue', 'Costco 餐饮区排队' + WC); _cap('co_card', 'Costco 会员卡（冰岛）' + WC); _cap('co_hq', 'Costco 总部，华盛顿州伊瑟阔' + WC); _cap('co_haul', '一次采购（示意）' + WC)
_cap('sg_1 sg_7 sg_9 sg_12 sg_16 sg_17 sg_18 sg_24 sg_c1 sg_c2 sg_c3 sg_fr sg_fr2 sg_jt sg_w', '塞哥维亚水道桥，西班牙' + WC); _cap('az_a az_b az_c az_d az_v az_w', '赵州桥，河北赵县' + WC)
_cap('leo_self', '达·芬奇自画像（传） · 公有领域'); _cap('leo_f2 leo_f3', '达·芬奇的笔记本，伦敦' + WC); _cap('harvard', '哈佛商学院' + WC); _cap('munger mun_2 mun_3', '查理·芒格' + WC); _cap('buf1', '沃伦·巴菲特' + WC); _cap('buffett_2015', '巴菲特，2015 年' + WC)
_cap('coke_ad', '可口可乐老广告 · 公有领域'); _cap('coke_pepsi', '可乐（示意）' + WC); _cap('coolers', '街边的饮料冰柜（示意）' + WC); _cap('coke_vault2', '可口可乐的配方保险库' + WC); _cap('coke_hq', '可口可乐博物馆一带，亚特兰大' + WC); _cap('co84', '亚特兰大，桃树街，1882 年 · 公有领域')
_cap('tsmc_fab tsmc_12b', '台积电工厂' + WC); _cap('toll toll2', '高速公路收费站' + WC); _cap('servers2', '服务器机房' + WC); _cap('cleanroom', '芯片工厂的无尘室（示意）' + WC); _cap('wafer', '晶圆' + WC); _cap('intel_d1x', '英特尔工厂，俄勒冈' + WC); _cap('moutai_bottle', '茅台酒' + WC)
_cap('iphone1_b', '第一代 iPhone' + WC); _cap('iphone_mw2 iphone_mw3', '2007 年 1 月，iPhone 首次展出' + WC); _cap('ap_2', '苹果公司老园区' + WC); _cap('nk_hand', '诺基亚手机' + WC); _cap('nk_mid', '诺基亚当年的总部，芬兰埃斯波' + WC)
_cap('sams_sz sams_bj', '山姆会员店' + WC); _cap('wmt_dc wmt_dc2', '沃尔玛的配送中心' + WC); _cap('wmt_ext', '沃尔玛门店' + WC); _cap('all_store all_city', '好事达保险' + WC); _cap('cin_a cin_b', '老影院（示意）' + WC)
_cap('ge_3 ge_snow', '通用电气的厂区，斯克内克塔迪' + WC); _cap('cfm3 cfm4', 'CFM56 发动机（通用电气与赛峰合资） · 公有领域'); _cap('cfm2', 'CFM56 发动机检修（示意）' + WC); _cap('leh', '雷曼兄弟总部，纽约' + WC); _cap('brk_hq', '伯克希尔总部所在的大楼，奥马哈' + WC); _cap('gk_hq', 'GEICO 的办公楼' + WC); _cap('sees_in', '喜诗糖果店' + WC); _cap('rl_freight', '美国铁路老短片（示意） · 公有领域')
_cap('wx_sz wx_dl wx_keb wx_palm wxpay_sz', '店里的收款码（示意）' + WC); CAPS['wx_palm'] = '便利店的收款机（示意）' + WC; _cap('taxi2', '出租车（示意）' + WC); _cap('shelf yh_cash', '超市（示意）' + WC); _cap('pdd_boxes', '快递（示意）' + WC)
_cap('crowd_wh crowd_gz', '街景（示意） · Walking China，CC BY 3.0')
FOC = {'se_shut': dict(v=(0.45, 0.5), h=(0.5, 0.5)), 'munger': dict(fith=1, x=0.76, soft=150), 'buf1': dict(fith=1, x=0.74, soft=130), 'door_key': dict(v=(0.86, 0.5), h=(0.6, 0.5))}
OFF = {'ck_two': 4.4, 'ck_kid': 2.5, 'ck_up': 2.6, 'ck_stand': 2.45}
SEG = {}
