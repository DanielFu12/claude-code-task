# 素材说明（画面角落小字）、取景中心（v 竖版 / h 横版 / p 小画框）、视频起点。未列出的图片自动写“作者 · 维基共享资源”。
WC = ' · 维基共享资源'
CAPS = dict(
    compaq1='Tiziano Garuti' + WC, iphone_mw2='2007 年 Macworld 展台 · 维基共享资源', iphone_mw3='2007 年 Macworld 展台 · 维基共享资源',
    ibm_ms1='IBM 个人电脑显示器 · 米兰科学技术博物馆' + WC, ibm_ms3='IBM 个人电脑 · 米兰科学技术博物馆' + WC,
    gdc1='游戏开发者大会（示意）· Official GDC' + WC, gdc2='游戏开发者大会（示意）· Official GDC' + WC,
    buffett_2015='巴菲特（2015 年资料照片）· 美国商务部', belfiore=None,
    nasa_eu='夜间灯光 · NASA', nasa_us='夜间灯光 · NASA', nasa_us2='夜间灯光 · NASA', nasa_asia='夜间灯光 · NASA', nasa_globe='夜间灯光 · NASA',
    crowd_wh='武汉 · Walking China' + WC, crowd_gz='广州 · Walking China' + WC, nj_street='上海 · Walking China' + WC,
    stall_bowls='实拍 · 驭龙飞车手' + WC, stall_worker='实拍 · 驭龙飞车手' + WC,
    vhs_play='VHS 录像机 · ' + CREDIT.get('v_vhs_play', {}).get('artist', '')[:20] + WC, dgx='英伟达 DGX Station · ' + CREDIT.get('v_dgx', {}).get('artist', '')[:20] + WC,
    gh200v='英伟达服务器 · ' + CREDIT.get('v_gh200v', {}).get('artist', '')[:20] + WC, wmf='维基媒体基金会机房' + WC,
)
FOC = {k: v for k, v in dict(
    belfiore=dict(v=(0.76, 0.35), h=(0.60, 0.36)), lumia_hand=dict(v=(0.66, 0.5), h=(0.5, 0.55)), lumia_black=dict(v=(0.5, 0.5), h=(0.5, 0.5)),
    iphone_mw2=dict(v=(0.46, 0.35), h=(0.5, 0.35)), iphone_mw3=dict(v=(0.5, 0.35), h=(0.5, 0.3)),
    ms_92=dict(v=(0.35, 0.7), h=(0.45, 0.72)), wp7_street=dict(v=(0.35, 0.4), h=(0.45, 0.35)), leeco1=dict(v=(0.25, 0.35), h=(0.5, 0.4)),
    tencent2=dict(h=(0.5, 0.52)), tencent1=dict(v=(0.5, 0.35), h=(0.5, 0.36)),
    leeco_tv=dict(v=(0.35, 0.6), h=(0.5, 0.62)), leeco_sp=dict(v=(0.45, 0.45), h=(0.5, 0.42)), vhs_beta=dict(fit=True, x=0.56), wp7=dict(fit=True),
    beta_vcr=dict(v=(0.35, 0.5), h=(0.5, 0.5)), jvc_vcr=dict(v=(0.3, 0.55), h=(0.5, 0.6)), szse_bell=dict(v=(0.55, 0.4), h=(0.55, 0.38)),
    watch_ip=dict(v=(0.36, 0.45), h=(0.5, 0.5)), buffett_2015=dict(v=(0.5, 0.35), h=(0.5, 0.3), x=0.30), phone_boy=dict(v=(0.46, 0.5)), parcel_ring=dict(v=(0.35, 0.5)),
    code_back=dict(v=(0.45, 0.5)), gamer=dict(v=(0.62, 0.5)), barber1=dict(v=(0.5, 0.5)), rental_sc=dict(v=(0.6, 0.5)),
).items()}
OFF = dict(code_js=0.5, laptop=1.0, shibuya=6.0, office1=1.0)
