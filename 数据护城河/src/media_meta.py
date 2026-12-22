# 素材说明（画面角落小字）、取景中心（v 竖版 / h 横版 / p 小画框）、视频起点。未列出的图片自动写“作者 · 维基共享资源”，视频写“实拍 · Mixkit”。
WC = ' · 维基共享资源'
CAPS = dict(ber_low='柏林街道航拍（示意）· Mixkit', ber_sky='柏林街道航拍（示意）· Mixkit', ber_ave='柏林街道航拍（示意）· Mixkit', cdc1='疾控中心总部，James Gathany / CDC' + WC, cdc2='疾控中心总部，James Gathany / CDC' + WC,
            go_old='明代人弈棋屏风（日本），海北友松或狩野永德' + WC, go_old2='日本龙源院藏围棋盘' + WC, go_sui='隋代围棋盘模型，Zcm11' + WC, go_b1=None, go_b4='Goban1' + WC, ag_rack='退役的 AlphaGo 机柜' + WC, lee2='李世石，LG Electronics' + WC,
            court1='华盛顿联邦法院，AgnosticPreachersKid' + WC, court3='华盛顿联邦法院，Tony Webster' + WC, judge='示意 · Mixkit', scales='示意 · Mixkit', wh_worker='仓库（示意）· Mixkit', wh_fork='仓库（示意）· Mixkit',
            sick_blanket='示意 · Mixkit', sick_phone='示意 · Mixkit', sick_tea='示意 · Mixkit', sv_team='示意 · Mixkit', desk_code='示意 · Mixkit', bake_xm='厦门街边面包店，Ymblanter' + WC, bake_jh='云南面包店，瑞丽江的河水' + WC, bake_sz='苏州面包店，Shwangtianyuan' + WC, bake_ym='苏州面包店，Shwangtianyuan' + WC, bake_max='大庆面包店，TurnOnTheNight' + WC,
            iphone1_b='第一代 iPhone，Andrew' + WC, ms_92='微软总部，Coolcaesar' + WC, g_mapcar='谷歌地图街景车，The Pancake of Heaven!' + WC)
CAPS = {k: v for k, v in CAPS.items() if v}
FOC = dict(g_mapcar=dict(h=(0.5, 0.22)), lee2=dict(fit=not __import__('os').environ.get('ORIENT') != 'h', x=0.5), altman2=dict(p=(0.5, 0.40)), amodei1=dict(p=(0.44, 0.45)), court1=dict(h=(0.5, 0.62)), go_old=dict(h=(0.5, 0.35)), bake_xm=dict(v=(0.5, 0.75), h=(0.5, 0.88)), cdc1=dict(v=(0.30, 0.5)), g_logo1=dict(v=(0.36, 0.5)), ms_92=dict(v=(0.30, 0.6)))
OFF = dict()
