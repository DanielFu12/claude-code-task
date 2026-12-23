# 素材说明（画面角落小字）、取景中心（v 竖版 / h 横版 / p 小画框）、视频起点。未列出的图片自动写“作者 · 维基共享资源”，视频写“实拍 · Mixkit”。
WC = ' · 维基共享资源'
SY = '示意 · Mixkit'
CAPS = {k: SY for k in 'mt_big mt_talk mt_sil mt_screen counter_w hall think office_night laptop sal_stylist sal_dry sal_iron sal_wash sal_comb bar_cut bar_comb bar_chairs bar_tools bar_sc bar_show bar_pole bar_clip bar_clip2 bar_side bar_face shop_counter shop_pay card_pay parcel_ring mail_man couple_tv floppy bj_walk st_night'.split()}
FOC = dict(meta1=dict(v=(0.95, 0.62), h=(0.95, 0.75)), rh_05=dict(p=(0.62, 0.35)), rh_15=dict(v=(0.75, 0.5)), rh_10=dict(v=(0.5, 0.5)), mr_2=dict(p=(0.5, 0.2)), blk_74=dict(v=(0.72, 0.5)), floppy=dict(v=(0.35, 0.5)), blk_mn=dict(h=(0.5, 0.25)), nf_ad=dict(h=(0.5, 0.62)))
OFF = {}
CAPS.update(cn_cq='街边理发店（示意）' + WC, cn_gd='快剪店（示意）' + WC, cn_sz='理发店（示意）' + WC, cn_zs='理发店（示意）' + WC, qb_hk='快剪店（示意）' + WC, qb_10='快剪店（示意）' + WC, qb_just='快剪店（示意）' + WC)
for _k in list(CAPS):          # 图片：说明后补作者
    if _k[:3] in ('cn_', 'qb_') and _k in CREDIT: CAPS[_k] = CAPS[_k].replace(WC, '，' + CREDIT[_k].get('artist', '').split(' from ')[0].split('/')[0].strip()[:22] + WC)
FOC.update(cn_gd=dict(v=(0.5, 0.30), h=(0.5, 0.16)), cn_zs=dict(v=(0.35, 0.4), h=(0.5, 0.3)), rb_1=dict(v=(0.35, 0.5)), rb_3=dict(h=(0.5, 0.35)), all_store=dict(h=(0.5, 0.42), v=(0.5, 0.45)), ks_1=dict(h=(0.5, 0.25)), geico_hq=dict(v=(0.5, 0.5)), buffett_2015=dict(h=(0.5, 0.25)), munger=dict(h=(0.5, 0.2)))
FOC.update(q_hqb=dict(v=(0.12, 0.30), h=(0.4, 0.3)), q_hqa=dict(v=(0.62, 0.40), h=(0.5, 0.40)), qb_hk=dict(v=(0.5, 0.12), h=(0.5, 0.08)))
FOC.update(meta2=dict(v=(0.97, 0.70), h=(1.0, 0.74)))
FOC.update(meta2=dict(v=(0.90, 0.66), h=(0.78, 0.66)), girls_tv=dict(v=(0.47, 0.5), h=(0.5, 0.4)))
for _k, _h in dict(blk_77=(0.5, 0.25)).items(): FOC.setdefault(_k, {})['h'] = _h
