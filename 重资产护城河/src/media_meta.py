# 素材说明（画面左下 / 右下的小字）、取景中心、视频起点
CAPS = {}
def _cap(ks, s):
    for k in ks.split(): CAPS[k] = s
_cap('dt_river dt_bridge dt_city dt_mill', '底特律宣传片，1965 年 · 公有领域'); _cap('tx_loomw tx_row tx_hall tx_loom2 tx_gear tx_man tx_spin tx_beam', '美国纺织厂短片，1948 年（示意） · 公有领域')
_cap('bb_work bb_tower bb_cable bb_up bb_walk bb_steel', '旧金山海湾大桥施工，1930 年代（示意） · Prelinger'); _cap('ny_steel ny_site ny_sky ny_crowd ny_frame', '纽约街头与工地，约 1929 年（示意） · Prelinger')
_cap('rl_work rl_tie rl_rail rl_crane rl_track rl_train rl_freight rl_bridge rl_bridge2 rl_yard rl_tunnel rl_sand rl_snow rl_grade rl_grade2', '美国铁路公司老短片（示意） · 公有领域')
_cap('tb_truck tb_bridge tb_truck2 tb_wheel tb_road tb_road2 tb_trk3 tb_side', '美国公路运输短片，1946 年（示意） · 公有领域'); _cap('at_plant at_tower at_ctrl at_panel at_air', '另一座核电站的老短片，1958 年（示意） · 公有领域')
_cap('pw_1 pw_2 pw_3 pw_4 pw_5 pw_6', '供电行业短片，1957 年（示意） · 公有领域'); _cap('ar_yard ar_jam ar_hw ar_street', '纽约城市老短片 · 公有领域'); _cap('ar_tunin ar_tun', '纽约的河底隧道（示意） · 公有领域')
_cap('am_1929 am_post', '大使桥的早期明信片（设计图样） · 公有领域'); _cap('am_bird', '温莎老明信片，远处是大使桥'); _cap('am_ont', '大使桥老照片 · 维基共享资源'); _cap('am_a am_b am_c am_d am_e am_f am_aer am_base am_drive am_eve am_huron am_ice am_r1 am_r2 am_shipu am_sign am_sun am_trk am_two', '大使桥 · 维基共享资源')
_cap('am_cus am_cus2', '大使桥口岸 · 维基共享资源'); _cap('am_exit am_lane', '大使桥路牌 · 维基共享资源'); _cap('gh_21 gh_23 gh_23b gh_24 gh_sup', '新桥施工中 · 维基共享资源'); _cap('gh_26 gh_a gh_aer gh_c gh_cross gh_d gh_e gh_jul gh_morn gh_nite gh_road gh_sign', '新桥：戈迪·豪国际大桥 · 维基共享资源')
_cap('slb_1 slb_2 slb_25 slb_3 slb_4 slb_5 slb_dt slb_m', '石龙坝水电站 · 维基共享资源'); _cap('slb_u', '石龙坝水电站的老机组 · 维基共享资源'); _cap('pdp_evo pdp_wall pdp_103 pdp_pz pdp_pio pdp_burn', '等离子屏幕（其他品牌，示意） · 维基共享资源')
_cap('tmi_a tmi_b tmi_c tmi_d tmi_e tmi_f tmi_g tmi_h tmi_i', '三里岛核电站 · 维基共享资源'); _cap('hl_36', '高线铁路，1936 年 · 公有领域'); _cap('hl_a hl_b hl_c hl_d hl_e hl_walk hl_ab hl_tr hl_sw', '纽约高线公园 · 维基共享资源'); _cap('bn_a bn_b bn_c bn_d bn_e', 'BNSF 铁路 · 维基共享资源')
_cap('vase1 vase1_h', '明代青花龙纹罐，大都会艺术博物馆 · 公有领域'); _cap('vase2 vase2_h', '明代五彩鱼纹罐，大都会艺术博物馆 · 公有领域')
FOC = dict(vase1=dict(v=(0.5, 0.54)), vase2=dict(v=(0.5, 0.60)), pdp_wall=dict(h=(0.5, 0.16)), bn_d=dict(v=(0.62, 0.55)), hl_36=dict(h=(0.5, 0.45)), hl_ab=dict(h=(0.5, 0.45)), hl_tr=dict(h=(0.5, 0.6)), hl_sw=dict(v=(0.5, 0.5)), tmi_b=dict(v=(0.78, 0.5)), tmi_h=dict(v=(0.80, 0.4)), hl_walk=dict(v=(0.5, 0.4)), am_aer=dict(v=(0.52, 0.5)), am_a=dict(v=(0.36, 0.45)), am_1929=dict(v=(0.60, 0.5), h=(0.5, 0.45)), am_r2=dict(v=(0.50, 0.5)), am_sign=dict(h=(0.5, 0.35)), am_cus=dict(v=(0.36, 0.5)), am_drive=dict(h=(0.5, 0.62)), am_eve=dict(h=(0.5, 0.3)), am_ont=dict(h=(0.5, 0.35)), am_sun=dict(v=(0.85, 0.5), h=(0.95, 0.85)), am_e=dict(v=(0.32, 0.5)), am_r1=dict(v=(0.62, 0.5)), am_two=dict(v=(0.62, 0.45)), am_shipu=dict(v=(0.55, 0.5)), am_trk=dict(v=(0.40, 0.5)), am_base=dict(v=(0.14, 0.5)),
           gh_21=dict(v=(0.16, 0.45)), gh_24=dict(v=(0.40, 0.5)), gh_sup=dict(v=(0.42, 0.5)), gh_c=dict(v=(0.56, 0.5)), gh_e=dict(v=(0.80, 0.45)), gh_jul=dict(v=(0.52, 0.4)), gh_morn=dict(v=(0.54, 0.4)), gh_nite=dict(v=(0.50, 0.4)), gh_aer=dict(v=(0.60, 0.5)), gh_26=dict(v=(0.36, 0.4)), gh_sign=dict(v=(0.56, 0.45), h=(0.5, 0.62)), gh_road=dict(v=(0.55, 0.5)), slb_1=dict(v=(0.36, 0.5)), slb_u=dict(v=(0.62, 0.5)), slb_dt=dict(h=(0.5, 0.45)), slb_25=dict(h=(0.5, 0.45)))
OFF = {}
# 老影片片段里自带切换：只许用 [起, 止] 这一段，起播点默认取“起”；超出会记进审计的 OVERRUN
SEG = dict(rl_bridge=(4.6, 13.9), rl_tunnel=(1.9, 5.8), rl_work=(0.1, 4.7), rl_track=(2.0, 6.1), rl_grade2=(0.1, 3.4), rl_tie=(2.4, 8.9), rl_rail=(0.5, 5.4), rl_crane=(2.4, 6.4), rl_train=(4.0, 7.3), rl_freight=(4.3, 7.6), rl_snow=(2.4, 5.35), rl_sand=(2.3, 7.2), rl_bridge2=(3.9, 7.9), rl_yard=(0.1, 9.6), rl_grade=(5.3, 9.9),
           tb_truck2=(2.5, 7.9), tb_wheel=(0.2, 4.8), tb_trk3=(0.2, 5.5), tb_bridge=(4.5, 7.6), tb_road2=(3.7, 7.6), tb_road=(3.4, 10.9), tb_truck=(1.4, 7.9), at_ctrl=(3.0, 5.2), at_plant=(2.9, 7.9), at_panel=(0.9, 7.7), dt_bridge=(4.6, 7.9), dt_river=(0.1, 7.4), dt_city=(1.3, 11.9), bb_cable=(1.0, 3.9), bb_walk=(0.8, 7.9), bb_up=(2.9, 8.9), bb_steel=(3.2, 7.9), bb_work=(0.1, 7.5), ny_sky=(5.1, 9.7), ny_steel=(0.1, 5.85),
           tx_loomw=(3.4, 8.7), tx_hall=(2.2, 8.9), tx_beam=(0.1, 6.5), tx_man=(4.0, 8.9), tx_loom2=(2.9, 8.9), tx_spin=(2.7, 8.0), tx_gear=(0.1, 7.9), lot1=(2.6, 11.3))
OFF.update({k: v[0] for k, v in SEG.items()})
