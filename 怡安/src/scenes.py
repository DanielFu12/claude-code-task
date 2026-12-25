"""每句旁白配什么字与图：按读到的词出现（WT = 逐字对齐时刻）。这里只写内容与时刻，画法见 ov.py。"""
from ov import *
from kit import _SAY
CO = '资料：美国司法部起诉书，2021 年'; AR = '资料：怡安 2025 年年报'; F13 = '资料：伯克希尔持仓申报（13F）'
def roll(a, b, t0, d=1.0, f='{:,.0f}'): return lambda t: f.format(a + (b - a) * eio((t - t0) / d))

# ---------------------------------------------------------------- 开场
low(S('h1') + .1, E('h1') + .3, '伯克希尔，2021 年一季度', '$9.4 亿', '一只新股票，截至 3 月底的市值', bigat=WT('h1', '九亿'), noteat=WT('h1', '九亿') + .5, fnt='oswald', sz=140, src=F13)
_t = WT('h2', '它替世界'); rows(WT('h2', '它替世界'), WT('h2', '真出了事') + .15, [(WT('h2', '该买什么'), '买什么', '', CREAM, None), (WT('h2', '买多少'), '买多少', '', CREAM, None), (WT('h2', '找谁来保'), '找谁保', '', GOLD2, None)], '替企业张罗保险')
low(WT('h2', '真出了事') + .2, E('h2') + .15, '出了事，赔款由保险公司出', '不用它掏', bigat=WT('h2', '不用它掏'))
low(WT('h3', '美国司法部'), WT('h3', '起诉书里') - .1, '2021 年 6 月，美国司法部', '提起诉讼', '要拦下一笔大收购', noteat=WT('h3', '要拦下'))
doc(WT('h3', '起诉书里') + .05, E('h3') + .85, 'olig', WT('h3', '我们身处'), '“… we operate in an oligopoly which not everyone understands.”', '我们身处一个寡头垄断的行业，而这一点，不是人人都明白。', '', zhat=WT('h3', '我们身处') + .5, who='—— 这家公司的一位高管')
rows(S('h4') + .1, E('h4') + .1, [(S('h4') + .1, '大企业', '离不开它', GOLD2, None), (WT('h4', '政府担心'), '政府', '担心它太强', CREAM, None)])
def _h5():
    t0, t1 = S('h5') + .1, E('h5') + .35; z = WT('h5', '卖得'); y = LB - HV(250, 236)
    def f(cv, t, a):
        k = eio((t - z) / 1.0); v = 4100000 * (1 - k); cv.text('伯克希尔持有的股数', LX, y - HV(120, 112), HV(44, 40), 'sans_med', CREAM, a * on(t, t0), 'l')
        cv.text(f'{v:,.0f}', LX, y, HV(130, 128), 'oswald', GOLD2 if k < .98 else RED, a * on(t, t0 + .1), 'l')
        yb = y + HV(128, 120); cv.box(LX, yb - 11, LX + LW, yb + 11, CREAM, a * .14, 6); k < .995 and cv.box(LX, yb - 11, LX + LW * (1 - k) * on(t, t0, .5), yb + 11, GOLD, a, 6)
        cv.text('2021', LX, yb + 58, HV(42, 38), 'oswald', CREAM, a * on(t, t0), 'l'); cv.text('2026', LX + LW, yb + 58, HV(42, 38), 'oswald', CREAM, a * on(t, WT('h5', '二零二六')), 'r')
    add(t0, t1, f, 'low', F13, name='持股归零')
_h5()
low(S('h6') + .3, WT('h6', '凭什么') - .1, '全球第二大保险经纪公司', '怡安 Aon', sz=150, bigat=WT('h6', '怡安'))
rows(WT('h6', '凭什么'), E('h6') + .5, [(WT('h6', '凭什么'), '凭什么赚这么多？', '', GOLD2, None), (WT('h6', '伯克希尔又'), '为什么没有留下？', '', GOLD2, None)])

# ---------------------------------------------------------------- 第一章
def words(t0, t1, L, title=None, src=None, sz=None):
    """一行词逐个亮起"""
    n = len(L); y = LB - HV(120, 110); cw = LW / n
    def f(cv, t, a):
        if title: cv.text(title, LX, y - HV(104, 96), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, s) in enumerate(L):
            k = on(t, at, .35)
            if k: cv.box(LX + j * cw, y + HV(54, 50), LX + j * cw + (cw - 24) * k, y + HV(58, 54), GOLD, a); cv.text(s, LX + j * cw, y + 10 * (1 - k), fit(s, 'serif_black', sz or HV(68, 66), cw - 24), 'serif_black', CREAM, a * k, 'l')
    add(t0, t1, f, 'low', src, name=L[0][1])
words(S('c1b') + .1, E('c1b') + .2, [(WT('c1b', '失火'), '财产险'), (WT('c1b', '货轮'), '货运险'), (WT('c1b', '产品'), '责任险'), (WT('c1b', '高管'), '高管险')], '一家大公司要买的保险')
rows(S('c1c') + .1, WT('c1c', '这些事') - .05, [(S('c1c') + .1, '保多少？', '', CREAM, None), (WT('c1c', '不如自己扛'), '自己扛多少？', '', CREAM, None), (WT('c1c', '怎么让'), '怎么赔得快？', '', CREAM, None)])
low(WT('c1c', '所以要请'), E('c1c') + .1, '多数大企业自己办不来', '请保险经纪公司', bigat=WT('c1c', '保险经纪'))
rows(WT('c1d', '代理人通常'), E('c1d') + .3, [(WT('c1d', '代理人通常'), '代理人', '替保险公司卖保单', CREAM, None), (WT('c1d', '；经纪人') + .1, '经纪人', '替客户找保险公司', GOLD2, None)])
def _c1e():
    t0, t1 = WT('c1e', '一家保险公司'), E('c1e') + .3; sp = WT('c1e', '拆成'); al = WT('c1e', '由好几家'); n = 6; x0, w, y0, h = HV(150, 480), HV(780, 960), HV(560, 270), HV(420, 330)
    def f(cv, t, a):
        k = on(t, t0, .5); g = HV(16, 20) * eo((t - sp) / .7); cw = w / n; s = t > sp + .3
        cv.text('一张大保单' if not s else '拆成许多份，各认一份', W / 2, y0 - HV(90, 74), HV(56, 54), 'serif_black', CREAM, a * k)
        for j in range(n):
            x = x0 + j * cw + g * (j - (n - 1) / 2); q = on(t, al + .16 * j, .35); cv.box(x, y0, x + cw - (1 if t < sp else 0), y0 + h, (238, 230, 210), a * k * .94, 0 if t < sp + .1 else 8)
            for r in range(5): cv.box(x + 14, y0 + 40 + r * HV(44, 36), x + cw - 16, y0 + 47 + r * HV(44, 36), (150, 142, 126), a * k * .55)
            if q: cv.box(x, y0 + h - HV(130, 104), x + cw, y0 + h, GOLD, a * q, 8); tick(cv, x + cw / 2, y0 + h - HV(66, 53), HV(48, 46), (30, 24, 14), a, q)
        cv.text('一家不肯全吃下来' if t < sp else '好几家保险公司一起扛', W / 2, y0 + h + HV(100, 84), HV(48, 46), 'sans_bold', GOLD2, a * (on(t, t0 + .2) if t < sp else on(t, al)))
    add(t0, t1, f, 'full', name='拆保单')
_c1e()
low(WT('c1f', '十七世纪末'), WT('c1f', '船主和') - .05, '十七世纪末，伦敦', '劳埃德咖啡馆', 'Lloyd’s Coffee House', noteat=WT('c1f', '劳埃德') + .4, bigat=WT('c1f', '劳埃德'))
def _c1f():
    t0, t1 = WT('c1f', '在同一张'), WT('c1f', '英文里的') - .1; N = ('签名　认 10%', '签名　认 15%', '签名　认 5%', '签名　认 20%')
    x, y0 = LX, LB - HV(400, 380); b = WT('c1f', '一个接')
    def f(cv, t, a):
        cv.text('同一张保单，一个接一个往下签（示意）', x, y0, HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (s, p) in enumerate((('承保人 甲', '认 10%'), ('承保人 乙', '认 15%'), ('承保人 丙', '认 5%'))):
            k = on(t, b + .42 * j, .4); y = y0 + HV(110, 104) * (j + 1); cv.text(s, x, y, HV(56, 52), 'serif_black', CREAM, a * k, 'l'); cv.text(p, x + HV(420, 430), y, HV(50, 46), 'sans_bold', GOLD2, a * k, 'l'); cv.box(x, y + HV(44, 42), x + HV(640, 640) * k, y + HV(46, 44), GOLD, a * .7)
    add(t0, t1, f, 'mid', name='签名')
_c1f()
low(WT('c1f', '英文里的'), E('c1f') + .15, '英文里的“承保人”', 'underwriter', '在下面签名的人', fnt='corm_med', sz=HV(170, 168), bigat=WT('c1f', '承保人”') if '承保人”' in _SAY['c1f'] else None, noteat=WT('c1f', '在下面签名'))
low(WT('c1g', '今天的'), WT('c1g', '直到现在') - .1, '伦敦的保险市场', '劳合社 Lloyd’s', bigat=WT('c1g', '劳合社'))
quote(WT('c1h', '说过一句'), E('c1h') + 1.5, 'If you offer a silly price, brokers will find you in the middle of the ocean at four in the morning.', HV('你要是报出一个低得离谱的价钱，\n哪怕是凌晨四点，人在大洋中央，\n经纪人也能找到你。', '你要是报出一个低得离谱的价钱，\n哪怕是凌晨四点，人在大洋中央，经纪人也能找到你。'), '巴菲特，伯克希尔 2004 年股东会', zhat=WT('c1h', '你要是'))
low(WT('c1i', '二零二四年'), WT('c1i', '六人遇难') - .1, '2024 年 3 月 26 日，巴尔的摩', '弗朗西斯·斯科特·基大桥', sz=80)
rows(WT('c1i', '桥身投了'), WT('c1i', '当年八月') - .1, [(WT('c1i', '最多赔'), '保额上限', '3.5 亿美元', CREAM, None), (WT('c1i', '承保的是'), '承保', '安达保险（Chubb）', GOLD2, None), (WT('c1i', '经手的'), '经纪', '韦莱韬悦（WTW）', CREAM, None)], '桥身的保单')
low(WT('c1i', '当年八月'), E('c1i') + .15, '2024 年 8 月，安达赔付', '3.5 亿美元', '付给马里兰州的交通部门', noteat=WT('c1i', '马里兰'))
_t = S('c1j') + .1; rel(_t, E('c1j') + .4, (_t, _t + .15, _t + .3), [(_t + .5, 'cb', '委托', CREAM), (_t + .9, 'bi', '张罗', GOLD2), (WT('c1j', '赔钱'), 'ic', '赔款', BLUE)], hot=[(_t + .6, 1, GOLD), (WT('c1j', '保险公司'), 2, BLUE)], title='谁张罗，谁赔钱')

# ---------------------------------------------------------------- 第二章
low(S('c2b') + .2, WT('c2b', '在芝加哥') - .1, '六岁上街卖报', '克莱门特·斯通', 'W. Clement Stone，怡安前身的创始人', noteat=S('c2b') + 1.0)
low(WT('c2b', '在芝加哥'), WT('c2b', '后来他手下') - .1, '1922 年，芝加哥', '100 美元起家', '开了一家保险代理行')
low(WT('c2b', '后来他手下'), WT('c2b', '；他又') - .05, '挨家挨户卖保险', '推销员上千人', bigat=WT('c2b', '上千人'))
low(S('c2c') + .2, WT('c2c', '到了八月') - .1, '1982 年春天', '斯通重新掌舵', '那年他 79 岁', bigat=WT('c2c', '七十九岁'), noteat=WT('c2c', '七十九岁') + .4)
low(WT('c2c', '到了八月'), E('c2c') + .1, '1982 年 8 月，花 1.33 亿美元', '买来帕特·瑞安', 'Patrick G. Ryan，连公司带人一起来', bigat=WT('c2c', '买下帕特'), noteat=WT('c2c', '顺势请'))
low(WT('c2d', '一九八七年'), E('c2d') + .2, '1987 年，公司改名', 'Aon ＝ 一', '出自盖尔语', bigat=WT('c2d', '改名怡安'), noteat=WT('c2d', '盖尔语'), sz=150)
low(WT('c2e', '把斯通留下'), WT('c2e', '首席执行官') - .1, '2008 年，卖掉自家的保险公司', '$25.6 亿', '买家：安达（当时叫 ACE）', fnt='oswald', sz=140, bigat=WT('c2e', '二十五点六'), noteat=WT('c2e', '卖给了安达'))
low(WT('c2e', '首席执行官'), E('c2e') + .1, '怡安首席执行官 格雷格·凯斯', '退出更占资本的生意', bigat=WT('c2e', '更占资本'), sz=92)
low(S('c2f') + .1, E('c2f') + .4, '保险公司不做，去当中间人', '图什么？', bigat=WT('c2f', '图什么'), sz=150)
low(WT('c2g', '一九九二年'), WT('c2g', '所以，') - .1, '1992 年 8 月，美国佛罗里达州', '安德鲁飓风', '几家小保险公司赔垮了', noteat=WT('c2g', '几家小'))
rows(WT('c2g', '所以，保险公司'), E('c2g') + .1, [(WT('c2g', '所以，保险公司'), '保险公司', '手里得压着一大笔资本', GOLD2, None), (WT('c2g', '防着最坏'), '为的是', '最坏的那一天', CREAM, None)])
_t = WT('c2h', '怡安的收入'); rel(_t, WT('c2h', '除了保险') - .1, (_t, _t + .1, _t + .2), [(_t + .5, 'cb', '保费', CREAM), (_t + .8, 'bi', '保费', CREAM)], title='怡安的两块收入', hot=[(WT('c2h', '佣金'), 1, GOLD)], foot=[(WT('c2h', '佣金') - .15, '① 佣金：从保费里抽成', GOLD2, WT('c2h', '一块是服务费') - .05), (WT('c2h', '一块是服务费'), '② 服务费：客户直接付', GOLD2)])
rows(WT('c2h', '除了保险'), E('c2h') + .1, [(WT('c2h', '医疗'), '员工医疗', '', CREAM, None), (WT('c2h', '养老'), '退休养老', '', CREAM, None)], '也替企业出主意')
def _c2i():
    t0, t1 = WT('c2i', '每一百美元'), WT('c2i', '花在设备') + .15; p, m = WT('c2i', '二十五美元'), WT('c2i', '占了收入'); n = 10; c = HV(74, 58); g = HV(10, 8); x0 = HV(120, 420); y0 = HV(420, 205); tx = HV(120, 1190)
    def f(cv, t, a):
        cv.text('怡安每收入 $100（2025 年）', HV(540, 960), HV(330, 140), HV(50, 46), 'sans_bold', CREAM, a * on(t, t0))
        kp, km = on(t, p, .5), on(t, m, .5)
        for j in range(100):
            q = cl((t - t0 - .005 * j) / .2); x, y = x0 + (j % n) * (c + g), y0 + (j // n) * (c + g) * HV(.92, 1); hh = c * HV(.92, 1)
            v = 99 - j; col, al = (GOLD2, .26 + .74 * kp) if v < 25 else (BLUE, .26 + .74 * km) if v < 77 else (CREAM, .26)
            if (v < 25 and kp) or (25 <= v < 77 and km): cv.box(x, y, x + c, y + hh, col, a * q * al, 6)
            else: cv.box(x, y, x + c, y + hh, CREAM, a * q * .26, 6)
        ys = HV((1230, 1330), (560, 340)); nx = HV(120, 1190)
        cv.box(nx, ys[0] - 20, nx + 40, ys[0] + 20, GOLD2, a * kp, 6); cv.text('$25　营业利润', nx + 64, ys[0], HV(58, 58), 'serif_black', GOLD2, a * kp, 'l')
        cv.box(nx, ys[1] - 20, nx + 40, ys[1] + 20, BLUE, a * km, 6); cv.text('$52　员工薪酬福利', nx + 64, ys[1], HV(58, 58), 'serif_black', CREAM, a * km, 'l')
    add(t0, t1, f, 'full', AR, name='一百美元')
low(S('c2i') + .2, WT('c2i', '每一百美元') - .1, '怡安，2025 年收入', '172 亿美元', bigat=WT('c2i', '一百七十二'), src=AR)
_c2i()
low(WT('c2i', '花在设备') + .2, E('c2i') + .15, '设备、房屋和系统', '不到收入的 2%', bigat=WT('c2i', '还不到'), src=AR)
tag(S('c2j') + .1, WT('c2j', '怡安的本钱') - .1, '回顾', 'BNSF 铁路')
low(WT('c2j', '怡安的本钱'), E('c2j') + .1, '怡安的本钱', '人和数据', bigat=WT('c2j', '人和数据'))
low(S('c2k') + .2, WT('c2k', '从二零一二年') - .1, '2015 年 — 2025 年', '年年赚钱', bigat=WT('c2k', '年年都'))
low(WT('c2k', '从二零一二年'), E('c2k') + .15, '2012 年 — 2025 年，回购股票', '约 262 亿美元', bigat=WT('c2k', '两百六十二'), src=AR)
def _c2l():
    t0, t1 = S('c2l') + .2, E('c2l') + .5; up, dn = WT('c2l', '保费一涨'), WT('c2l', '保费要是'); x0, w, y0 = HV(130, 420), HV(640, 860), HV(960, 620); h1, h2 = HV(330, 300), HV(150, 140)
    u = np.linspace(0, 1, 90); v = np.where(u < .52, eio_(u / .52), 1 - .62 * eio_((u - .52) / .48))
    def f(cv, t, a):
        k = on(t, t0, .5); cv.text('保费和佣金，一起涨，一起跌（示意）', HV(540, 960), HV(400, 190), HV(46, 44), 'sans_bold', CREAM, a * k)
        cv.box(x0, y0 + 20, x0 + w, y0 + 23, CREAM, a * k * .45); n = int(47 * eio((t - up) / 1.8)) + int(43 * eio((t - dn) / 1.6))
        for amp, col, s, dy in ((h1, CREAM, '保费', 0), (h2, GOLD2, '佣金', 0)):
            P = np.stack([x0 + w * u, y0 - 30 - amp * v * .95 - (0 if amp == h2 else 60)], 1)
            if n > 2: cv.poly(P[:n], col, a, 8); cv.dot(P[n - 1][0], P[n - 1][1], 11, col, a); cv.text(s, x0 + w + 34, P[n - 1][1], HV(54, 52), 'serif_black', col, a * on(t, up), 'l')
        for at, en, s, c in ((up, dn - .1, '保费涨，收入跟着涨', GOLD2), (dn, 1e9, '保费跌，它也得受着', RED)):
            if at < t < en: cv.text(s, HV(540, 960), HV(1130, 780), HV(62, 60), 'serif_black', c, a * min(on(t, at), cl((en - t) / .2)))
    add(t0, t1, f, 'full', name='涨跌')
def eio_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
_c2l()

# ---------------------------------------------------------------- 第三章
low(WT('c3a', '为什么没人'), E('c3a') + .3, '看上去谁都能做', '门槛在哪里？', bigat=WT('c3a', '为什么没人') + .5)
low(S('c3b') + .2, WT('c3b', '当时全球') - .1, '最清楚的答案', '司法部的起诉书', bigat=WT('c3b', '司法部'))
words(WT('c3b', '当时全球'), WT('c3b', '起诉书是原告') - .05, [(WT('c3b', '达信'), '达信'), (WT('c3b', '怡安和'), '怡安'), (WT('c3b', '韦莱韬悦'), '韦莱韬悦')], '保险经纪“三巨头”', sz=HV(76, 76))
low(WT('c3b', '起诉书是原告'), E('c3b') + .1, '原告的说法，官司没有打到判决', '但引了公司内部文件', bigat=WT('c3b', '但里面'), sz=92)
low(S('c3c') + .1, E('c3c') + .1, '第一样', '数据', '风险有多大，该保多少，看得更清楚', noteat=WT('c3c', '风险有多大'))
low(S('c3d') + .1, WT('c3d', '怡安的业务') - .1, '第二样', '网络')
low(WT('c3d', '怡安的业务'), E('c3d') + .2, '怡安的业务遍布', '120 多个国家和地区', bigat=WT('c3d', '一百二十'), src=AR)
low(S('c3e') + .1, E('c3e') + .1, '第三样', '分量', '带来的生意多，电话就有人接', noteat=WT('c3e', '保险公司接到'))
low(S('c3f') + .1, WT('c3f', '写给董事会') - .1, '第四样', '品牌和交情')
doc(WT('c3f', '写给董事会') + .05, E('c3f') + 1.0, 'entry', WT('c3f', '进入门槛高'), '“… give incumbents the edge over newcomers.”', '进入门槛高，加上现有的市场份额、\n品牌知名度和长期的客户关系，\n老牌公司比新来的更占优势。', '', zhat=WT('c3f', '进入门槛高') + .2, who='—— 韦莱韬悦首席执行官，2018 年', zz=HV(46, 42))
low(S('c3g') + .2, WT('c3g', '他们经验') - .1, '有没有人抢？', '一些员工自立门户', bigat=WT('c3g', '一些员工'), sz=92)
rows(WT('c3g', '他们经验'), E('c3g') + .3, [(WT('c3g', '他们经验'), '懂行', '', CREAM, 'tick'), (WT('c3g', '也认识'), '有人脉', '', CREAM, 'tick'), (WT('c3g', '还是没'), '抢走生意', '', CREAM, 'x')], src=CO)
def _c3h():
    t0, t1 = S('c3h') + .1, E('c3h') + .4; at = WT('c3h', '百分之九十五'); n = 20; p = HV(46, 54); x0 = HV(540, 960) - n * p / 2; y0 = HV(640, 350)
    def f(cv, t, a):
        cv.text('2025 年四季度，客户业务留存率', HV(540, 960), y0 - HV(110, 90), HV(48, 46), 'sans_bold', CREAM, a * on(t, t0))
        for j in range(100):
            q = cl((t - t0 - .02 * j) / .25); x, y = x0 + (j % n) * p, y0 + (j // n) * p * 1.12; go = j >= 95; k = on(t, at, .4) if go else 0
            cv.box(x, y, x + p - 10, y + p - 10, GOLD if not go else CREAM, a * q * (1 - .82 * k), 7)
        cv.text('约 95%', HV(540, 960), y0 + 5 * p * 1.12 + HV(120, 110), HV(150, 150), 'oswald', GOLD2, a * on(t, at))
    add(t0, t1, f, 'full', '资料：怡安 2025 年四季度业绩会', name='留存率')
_c3h()
tag(S('c3i') + .1, WT('c3i', '苹果靠的') - .1, '回顾', '苹果')
rows(WT('c3i', '苹果靠的'), WT('c3i', '道理是') - .05, [(WT('c3i', '苹果靠的'), '苹果', '生态', CREAM, None), (WT('c3i', '怡安靠的'), '怡安', '数据、网络、交情', GOLD2, None)])
low(WT('c3i', '道理是'), E('c3i') + .3, '道理是一样的', '换掉，比留着更费事', bigat=WT('c3i', '换掉它'), sz=96)

# ---------------------------------------------------------------- 第四章
low(WT('c4a', '信任'), E('c4a') + .1, '客户敢交底，靠的是', '信任', bigat=WT('c4a', '信任'), sz=140)
low(WT('c4b', '一九八七年'), WT('c4b', '有位经纪') - .1, '1987 年，保险价格大跌', '别家报价更低', bigat=WT('c4b', '别家的报价'))
rows(WT('c4b', '他把客户'), E('c4b') + .05, [(WT('c4b', '他把客户'), '客户的单子', '→ 报价更低的别家', CREAM, None), (WT('c4b', '转头又'), '自己的钱', '→ 伯克希尔的股票', GOLD2, None)])
rows(S('c4c') + .05, E('c4c') + .3, [(S('c4c') + .05, '替客户', '挑便宜的', CREAM, 'tick'), (WT('c4c', '替自己'), '替自己', '挑不乱降价的', CREAM, 'tick')])
_t = S('c4d') + .1; rel(_t, E('c4d') + .5, (_t, _t + .1, _t + .2), [(WT('c4d', '委托他的'), 'cb', '委托', CREAM), (WT('c4d', '付他佣金'), 'ib', '佣金', RED)], title='别扭的地方', hot=[(WT('c4d', '付他佣金'), 2, RED)], foot=[(WT('c4d', '却往往'), '听谁的？', RED)])
low(S('c4e') + .2, WT('c4e', '起诉书指控') - .1, '2004 年 10 月，纽约州起诉', '达信', '保险经纪行业的老大', bigat=WT('c4e', '达信'), noteat=WT('c4e', '达信') + .3)
rows(WT('c4e', '起诉书指控'), E('c4e') + .15, [(WT('c4e', '达信把客户'), '指控一', '把客户引向好处多的保险公司', CREAM, None), (WT('c4e', '有时还让'), '指控二', '让保险公司报假价', CREAM, None)], src='资料：纽约州总检察长起诉书，2004 年')
def _c4f():
    t0, t1 = WT('c4f', '有一次'), WT('c4f', '替客户找保险') - .05; lo, hi = WT('c4f', '嫌低'), WT('c4f', '报高一点'); y = LB - HV(260, 246)
    def f(cv, t, a):
        cv.text('起诉书里的一次报价（示意）', LX, y - HV(116, 108), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j, (at, s, w, col, m) in enumerate(((t0 + .3, '保险公司的报价', .52, BLUE, lo), (hi, '怡安建议的报价', .82, RED, None))):
            if t < at: continue
            yy = y + j * HV(136, 128); k = eo((t - at) / .7); cv.box(LX, yy - HV(40, 38), LX + LW * w * k, yy + HV(40, 38), tuple(int(c * .74) for c in col), a * .95, 8); cv.text(s, LX + 24, yy, HV(44, 42), 'sans_bold', WHITE, a * on(t, at + .15), 'l', shadow=.4)
            if m and t > m: cv.text('嫌低', LX + LW * w + 30, yy, HV(52, 50), 'serif_black', CREAM, a * on(t, m), 'l')
            if not m: cv.text('报高一点', LX + LW * w * k - 20, yy + 0, HV(0, 0) or 1, 'serif_black', RED, 0, 'r')
    add(t0, t1, f, 'mid', '资料：纽约州总检察长起诉书，2005 年', name='报价')
_c4f()
low(WT('c4f', '替客户找保险'), E('c4f') + .2, '替客户找保险的人', '成了帮着涨价的人', bigat=WT('c4f', '就成了'), col=RED, sz=100)
_t = WT('c4g', '给某家'); rel(_t, WT('c4g', '二零零三年') - .1, (_t, _t + .1, _t + .2), [(_t + .3, 'cb', '委托', CREAM), (WT('c4g', '经纪公司分到'), 'ib', '额外奖金', RED)], title='带去的生意越多、越赚钱，奖金越高', hot=[(WT('c4g', '经纪公司分到'), 1, RED)])
bars(WT('c4g', '二零零三年'), E('c4g') + .3, [(WT('c4g', '一点七亿'), '这类奖金', '约 $1.7 亿', 1.70, RED), (WT('c4g', '净利润'), '当年净利润', '约 $6.6 亿', 6.63, GOLD2)], '怡安，2003 年', '大致相当于净利润的四分之一', noteat=WT('c4g', '四分之一'))
low(S('c4h') + .2, WT('c4h', '瑞安为') - .1, '2005 年 3 月，怡安和解', '1.9 亿美元', '补偿客户，承诺不再收这种奖金', bigat=WT('c4h', '一点九亿'), noteat=WT('c4h', '并且承诺'))
low(WT('c4h', '瑞安为'), E('c4h') + .1, '瑞安为一些员工的行为道歉', '公司没有承认违法', bigat=WT('c4h', '但公司'), sz=96)
low(WT('c4i', '二零一零年'), WT('c4i', '怡安二零二五年') - .1, '2010 年，监管部门松口', '又可以收了', '条件：遵守新的披露规定', bigat=WT('c4i', '又可以收'), noteat=WT('c4i', '又可以收') + .4)
doc(WT('c4i', '怡安二零二五年') + .05, WT('c4i', '中间人到底') - .05, 'mdi', WT('c4i', '承认') , '“… potential conflicts of interest may arise …”', '合法，业内也普遍接受，但可能带来利益冲突。', '', zhat=WT('c4i', '合法'), who='—— 怡安 2025 年年报')
low(WT('c4i', '中间人到底'), E('c4i') + .5, '这个问题，还在', '中间人替谁干活？', bigat=WT('c4i', '替谁干活'), sz=104)

# ---------------------------------------------------------------- 第五章
low(S('c5a') + .2, WT('c5a', '司法部的') - .1, '能管住经纪人的', '监管，还有竞争', bigat=WT('c5a', '还有竞争'), sz=100)
doc(WT('c5a', '司法部的') + .05, WT('c5a', '最后只剩') + .22, 'bid', WT('c5a', '一家大客户') - .2, '', '一家大客户，花了九个月招标。', '', zhat=WT('c5a', '一家大客户') - .1)
def _c5a():
    t0, t1 = WT('c5a', '最后只剩') + .25, E('c5a') + .4; ct, lose = WT('c5a', '砍掉'), WT('c5a', '还是输了'); y = LB - HV(250, 236)
    def f(cv, t, a):
        cv.text('最后两家的服务费报价（示意）', LX, y - HV(140, 130), HV(42, 38), 'sans_med', CREAM, a * on(t, t0), 'l'); k = on(t, t0, .6); u = 1 - .46 * eio((t - ct) / 1.0)
        for j, (s, w, col) in enumerate((('怡安', .92 * u, GOLD), ('韦莱韬悦', .40, BLUE))):
            yy = y + j * HV(150, 140); at = t0 + .2 if j == 0 else lose; q = on(t, at); cv.text(s, LX, yy - HV(48, 46), HV(44, 40), 'sans_bold', CREAM, a * q, 'l'); cv.box(LX, yy - 12, LX + LW * w * (k if j == 0 else q), yy + 22, col, a * q, 6)
            if j == 0 and t > ct: cv.box(LX + LW * w, yy - 12, LX + LW * .92, yy + 22, CREAM, a * .14, 6); cv.text('砍掉近一半', LX + LW, yy - HV(48, 46), HV(44, 42), 'serif_black', GOLD2, a * on(t, ct + .3), 'r')
            if j == 1: cv.text('更低，中标', LX + LW, yy - HV(48, 46), HV(44, 42), 'serif_black', CREAM, a * on(t, lose + .4), 'r')
    add(t0, t1, f, 'mid', CO, name='招标')
_c5a()
rows(S('c5b') + .1, WT('c5b', '要是少了') - .05, [(S('c5b') + .1, '中间人', '离不开', CREAM, 'tick'), (WT('c5b', '而不是'), '某一家', '换得掉', CREAM, 'tick')])
low(WT('c5b', '要是少了'), E('c5b') + .5, '要是少了一家呢？', '三选一 → 二选一', sz=108)
def _c5c():
    t0, t1 = WT('c5c', '怡安宣布'), E('c5c') + .3; amt, eat = WT('c5c', '三百亿'), WT('c5c', '第二名'); X = HV((220, 540, 860), (460, 960, 1460)); y = HV(680, 420); R = HV((138, 120, 102), (150, 130, 110))
    def f(cv, t, a):
        k = on(t, t0, .4); u = eio((t - eat - .3) / .9)
        cv.text('2020 年 3 月', HV(540, 960), HV(440, 190), HV(50, 46), 'sans_bold', CREAM, a * k)
        for j, (s, n) in enumerate((('达信', '第一'), ('怡安', '第二'), ('韦莱韬悦', '第三'))):
            x = X[j] - (X[2] - X[1]) * u * (j == 2); r = R[j] * (1 + .22 * u * (j == 1)); al = a * k * (1 - (u if j == 2 else 0)); cv.dot(x, y, r, (24, 30, 40), al * .92); cv.arc(x, y, r, 0, 360, GOLD if j == 1 else CREAM, al, 5)
            cv.text(s, x, y - 8, fit(s, 'serif_black', HV(56, 56), r * 1.7), 'serif_black', CREAM, al * cl(1 - u * 1.6 * (j == 2))); cv.text(n, x, y + HV(56, 58), HV(34, 32), 'sans_med', GOLD2, al * cl(1 - u * 1.6 * (j == 2)))
        cv.text('约 300 亿美元', HV(540, 960), HV(1010, 720), HV(92, 92), 'serif_black', GOLD2, a * on(t, amt))
    add(t0, t1, f, 'full', name='合并')
_c5c()
words(WT('c5d', '那时候'), E('c5d') + .3, [(WT('c5d', '达信'), '达信 529 万股'), (WT('c5d', '航业前两名'), '怡安 410 万股')], '伯克希尔的持股，2021 年 3 月底', F13, sz=HV(60, 60))
low(WT('c5e', '二零一三年'), WT('c5e', '巴菲特在股东会') - .1, '2013 年，怡安送到伦敦市场的生意', '伯克希尔认下 7.5%', bigat=WT('c5e', '百分之七点五'), sz=104)
low(WT('c5e', '巴菲特在股东会'), E('c5e') + .1, '巴菲特在股东会上说明', '客户仍有权自己挑', bigat=WT('c5e', '客户仍然'), sz=104)
low(S('c5f') + .1, WT('c5f', '它说') - .05, '2021 年 6 月', '司法部出手')
doc(WT('c5f', '它说') + .05, WT('c5f', '美国企业') + .4, 'big', WT('c5f', '它说') + .02, '“… into a Big Two.”', '三巨头，变成两巨头。', '', zhat=WT('c5f', '三巨头会') - .1)
low(WT('c5f', '美国企业') + .45, WT('c5f', '开场那位') - .1, '美国企业很可能', '花更多钱，换更差服务', bigat=WT('c5f', '要花更多'), sz=92, src=CO)
doc(WT('c5f', '开场那位') + .05, E('c5f') + .95, 'lev', WT('c5f', '我们的筹码'), '“We have more leverage than we think we do and will have even more …”', '我们的筹码，比自己以为的还多，等收购完成，会更多。', '', zhat=WT('c5f', '我们的筹码') + .3, who='—— 怡安高管')
bars(WT('c5g', '怡安按约定'), E('c5g') + .3, [(WT('c5g', '十亿美元'), '分手费', '$10 亿', 10, RED), (WT('c5g', '十二亿'), '付完之后，全年净利润', '$12.6 亿', 12.55, GOLD2)], '怡安，2021 年')
rows(S('c5h') + .2, E('c5h') + .4, [(WT('c5h', '说明这条'), '护城河', '是真的', GOLD2, None), (WT('c5h', '想靠吞掉'), '再挖宽', '不能靠吞掉主要对手', CREAM, None)])

# ---------------------------------------------------------------- 第六章
cols(WT('c6a', '最多的时候'), E('c6b') + .45, [(WT('c6a', '四百四十'), '2021.6', '439.6 万', 439.6, GOLD), (WT('c6a', '剩下的'), '2025.9', '410 万', 410, GOLD), (WT('c6b', '卖掉了一成'), '2025.12', '360.3 万', 360.3, GOLD), (WT('c6b', '全部卖光'), '2026.3', '0', 0, RED)], '伯克希尔持有的怡安（股）', '', F13)
low(S('c6c') + .1, WT('c6c', '能查到') - .1, '为什么卖？', '没有公开解释过', bigat=WT('c6c', '没有公开'), sz=104)
rows(WT('c6c', '能查到'), E('c6c') + .2, [(WT('c6c', '二零二五年十二月'), '2025.12', '托德·库姆斯离开，去摩根大通', CREAM, None), (WT('c6c', '二零二六年一月'), '2026.1', '阿贝尔接任首席执行官', CREAM, None), (WT('c6c', '四月，'), '2026.4', '《华尔街日报》：他管的股票已卖掉', CREAM, None)], '能查到的线索', col2=HV(250, 236))
rows(S('c6d') + .1, WT('c6d', '所以，不能说') - .05, [(S('c6d') + .1, '谁买的', '伯克希尔没有说过', CREAM, None), (S('c6d') + 1.5, '为什么卖', '伯克希尔没有说过', CREAM, None)])
low(WT('c6d', '没有证据'), E('c6d') + .4, '没有证据', '就不下结论', bigat=WT('c6d', '就不下'), sz=130)
def _c6e():
    t0, t1 = WT('c6e', '达信的统计'), WT('c6e', '还记得') - .05; at = WT('c6e', '连续九'); x0, w, yb = HV(130, 440), HV(820, 1040), HV(1010, 690); n = 9; bw = w / n * .62
    def f(cv, t, a):
        cv.text('全球企业保险价格', HV(540, 960), HV(400, 176), HV(52, 48), 'sans_bold', CREAM, a * on(t, t0)); cv.box(x0, yb, x0 + w, yb + 3, CREAM, a * .5)
        for j in range(n + 1):
            pass
        for j in range(n):
            q = on(t, at - .3 + .13 * j, .3); h = HV(470, 400) * (1 - .065 * j); x = x0 + w * (j + .5) / n
            if q: cv.box(x - bw / 2, yb - h * q, x + bw / 2, yb, RED if j == n - 1 else GOLD, a * (.55 + .05 * j), 6)
        cv.text('连降 9 个季度', HV(540, 960), HV(1150, 800), HV(84, 82), 'serif_black', GOLD2, a * on(t, at + .3))
    add(t0, t1, f, 'full', '资料：达信全球保险市场指数，2026 年三季度（柱高为示意）', name='九个季度')
_c6e()
low(WT('c6e', '第一件') - .08, WT('c6e', '达信的统计') - .05, '难处一', '保险在降价', bigat=WT('c6e', '第一件') + .05)
low(WT('c6e', '保费跌了'), WT('c6e', '怡安靠多接') - .1, '保费跌了', '佣金也受压', bigat=WT('c6e', '按比例'))
low(WT('c6e', '怡安靠多接'), WT('c6e', '可原来的') - .05, '收入还在增长，靠的是', '多接生意', bigat=WT('c6e', '怡安靠多接') + .1)
low(WT('c6e', '可原来的'), E('c6e') + .15, '原来的', '顺风 → 逆风', bigat=WT('c6e', '可原来的') + .1)
low(S('c6f') + .03, WT('c6f', '二零二六年二月') + .02, '难处二', '人工智能', bigat=S('c6f') + .15)
def _phone():
    t0, t1 = WT('c6f', '二零二六年二月'), WT('c6f', '几天后') + .15; cx = HV(540, 960); w, h = HV(560, 470), HV(960, 800); x0, y0 = cx - w / 2, HV(330, 110); q1, q2 = WT('c6f', '比价买'), WT('c6f', '搬进了')
    def bub(cv, x, y, bw, L, col, tc, a, k):
        sz = HV(36, 31); hh = 34 + len(L) * sz * 1.4; cv.box(x, y + 16 * (1 - k), x + bw, y + hh + 16 * (1 - k), col, a * k, 22)
        for j, s in enumerate(L): cv.text(s, x + 26, y + 17 + sz * .7 + j * sz * 1.4 + 16 * (1 - k), sz, 'sans_med', tc, a * k, 'l', shadow=0)
        return hh
    def f(cv, t, a):
        k = on(t, t0, .5); dy = 40 * (1 - k); cv.box(x0, y0 + dy, x0 + w, y0 + h + dy, (12, 14, 18), a * k, 54); cv.box(x0 + 14, y0 + 14 + dy, x0 + w - 14, y0 + h - 14 + dy, (236, 238, 242), a * k, 44); cv.box(cx - 70, y0 + 30 + dy, cx + 70, y0 + 50 + dy, (12, 14, 18), a * k, 10)
        cv.text('AI 助手（示意）', cx, y0 + 92 + dy, HV(34, 30), 'sans_bold', (70, 76, 88), a * k, shadow=0); y = y0 + HV(150, 140)
        if t > q1 - .4: u = on(t, q1 - .4, .4); y += bub(cv, x0 + HV(120, 96), y, w - HV(156, 128), ['帮我比一比车险报价'], (52, 112, 220), WHITE, a, u) + 30
        if t > q2 - .3:
            u = on(t, q2 - .3, .4); yy = y + HV(20, 10); cv.text('找到 3 份报价', x0 + 44, yy + 20, HV(36, 31), 'sans_bold', (40, 44, 52), a * u, 'l', shadow=0); yy += HV(66, 56)
            for j, r in enumerate((.9, .72, .56)):
                v = on(t, q2 - .2 + .12 * j, .4); hh = HV(112, 92); cv.box(x0 + 40, yy, x0 + w - 40, yy + hh - 14, WHITE, a * v, 16); cv.text(f'保险公司 {"ABC"[j]}', x0 + 66, yy + hh / 2 - 8, HV(34, 30), 'sans_med', (40, 44, 52), a * v, 'l', shadow=0)
                cv.box(x0 + w - 66 - 170 * r, yy + hh / 2 - 16, x0 + w - 66, yy + hh / 2, (52, 112, 220), a * v, 7); yy += hh
    add(t0, t1, f, 'full', name='手机')
_phone()
low(WT('c6f', '几天后') + .2, WT('c6f', '给一辆车') - .1, '2026 年 2 月 9 日，怡安股价', '−9.3%', col=RED, fnt='oswald', sz=160, bigat=WT('c6f', '百分之九'))
rows(WT('c6f', '给一辆车'), WT('c6f', '可市场怕') - .05, [(WT('c6f', '给一辆车'), '一辆车', '比个价', CREAM, None), (WT('c6f', '和给一家'), '跨国公司', '设计一整套保险', GOLD2, None)])
low(WT('c6f', '可市场怕'), WT('c6f', '怡安自己也') - .1, '市场怕的是', '绕过中间人', bigat=WT('c6f', '绕过'))
doc(WT('c6f', '怡安自己也') + .05, E('c6f') + .5, 'ai', WT('c6f', '怡安自己也') + .3, '“… disintermediation (including through the use of artificial intelligence …)”', '去中间化，包括借助人工智能。', '', zhat=WT('c6f', '写进了'), who='—— 怡安 2025 年年报，风险提示')
low(S('c6g') + .1, WT('c6g', '二零二四年') - .1, '难处三', '要长大，就得花大钱', bigat=WT('c6g', '要长大'), sz=100)
def _c6g():
    t0, t1 = WT('c6g', '二零二四年'), E('c6g') + .4; a1, a2, a3 = WT('c6g', '一百三十亿'), WT('c6g', '一百七十亿'), WT('c6g', '两笔加起来'); xs, yb, sc, bw = HV((320, 760), (700, 1220)), HV(1130, 770), HV(1.95, 1.55), HV(250, 250)
    def f(cv, t, a):
        cv.text('怡安花出去的钱（亿美元）', HV(540, 960), HV(380, 170), HV(48, 44), 'sans_bold', CREAM, a * on(t, t0)); cv.box(HV(130, 460), yb, HV(950, 1460), yb + 3, CREAM, a * .5)
        k1, k2, k3 = eo((t - a1) / .7), eo((t - a2) / .7), eo((t - a3) / .9); x = xs[0]
        if t > a1: cv.box(x - bw / 2, yb - 130 * sc * k1, x + bw / 2, yb, BLUE, a, 6); cv.text('NFP 约 130', x, yb - 65 * sc, HV(42, 42), 'sans_bold', WHITE, a * on(t, a1 + .2))
        if t > a2: cv.box(x - bw / 2, yb - 130 * sc - 6 - 170 * sc * k2, x + bw / 2, yb - 130 * sc - 6, GOLD, a, 6); cv.text('USI 170', x, yb - 130 * sc - 6 - 85 * sc, HV(42, 42), 'sans_bold', (26, 20, 10), a * on(t, a2 + .2), shadow=0)
        if t > a3: x = xs[1]; cv.box(x - bw / 2, yb - 262 * sc * k3, x + bw / 2, yb, CREAM, a * .55, 6); cv.text('约 262', x, yb - 131 * sc, HV(52, 52), 'sans_bold', WHITE, a * on(t, a3 + .3))
        cv.text('两笔收购', xs[0], yb + 48, HV(44, 40), 'sans_med', CREAM, a * on(t, a1)); cv.text('2012—2025 年回购', xs[1], yb + 48, HV(40, 38), 'sans_med', CREAM, a * on(t, a3))
    add(t0, t1, f, 'full', '资料：Insurance Journal；怡安 2025 年年报', name='两笔收购')
_c6g()
bars(WT('c6h', '从二零二一年'), E('c6h') + .4, [(WT('c6h', '涨了五成'), '怡安', '+53%', 53, GOLD2), (WT('c6h', '标普'), '标普 500 指数', '+72%', 72, CREAM)], '2021 年 3 月底 → 2025 年底，不含分红', '赚了，却没有跑赢大盘', src='按季末收盘价计算', noteat=WT('c6h', '却没有跑赢'))
low(WT('c6i', '截至'), WT('c6i', '就是赔了') - .1, '伯克希尔持有的安达，2026 年 9 月底', '111 亿美元', '34,249,183 股', bigat=WT('c6i', '一百一十一'), noteat=WT('c6i', '一百一十一') + .3, src=F13)
low(WT('c6i', '就是赔了'), WT('c6i', '也是二零零八年') - .1, '赔了那座大桥', '安达', sz=140)
low(WT('c6i', '也是二零零八年'), E('c6i') + .3, '2008 年，买走怡安的保险公司', '还是安达', '当时叫 ACE；2016 年买下丘博，改名 Chubb', sz=130, noteat=WT('c6i', '也是二零零八年') + .7)
tag(S('c6j') + .1, WT('c6j', '保险公司先收') - .1, '回顾', 'GEICO')
pool(WT('c6j', '保险公司先收'), WT('c6j', '中间人也会') - .1, WT('c6j', '保险公司先收') + .1, WT('c6j', '后赔钱'), WT('c6j', '中间这段'))
_t = WT('c6j', '中间人也会'); rows(_t, WT('c6j', '二零二五年底') - .05, [(_t, '保险公司', '浮存金，可以拿去投资', CREAM, None), (WT('c6j', '可那是要'), '中间人', '只是经手，要转交出去', GOLD2, None)])
low(WT('c6j', '二零二五年底'), E('c6j') + .1, '2025 年底，怡安代为保管', '74 亿美元', '不能挪作自己用，只能赚点利息', bigat=WT('c6j', '七十四亿'), noteat=WT('c6j', '这笔钱不能'), src=AR)
rows(S('c6k') + .1, E('c6k') + .4, [(S('c6k') + .1, '怡安', '不担赔付的风险', CREAM, None), (WT('c6k', '而伯克希尔'), '伯克希尔', '替别人承担风险', GOLD2, None)])

# ---------------------------------------------------------------- 第七章
low(WT('c7a', '一个不承担'), WT('c7a', '因为大企业') - .1, '第一个问题', '凭什么赚这么多？', bigat=WT('c7a', '凭什么'), sz=104)
words(WT('c7a', '因为大企业'), WT('c7a', '它自己也不用') - .05, [(WT('c7a', '数据'), '数据'), (WT('c7a', '网络'), '网络'), (WT('c7a', '信誉'), '信誉')], '大企业需要它的', sz=HV(84, 84))
low(WT('c7a', '它自己也不用'), E('c7a') + .15, '它自己', '不用压着大笔资本', bigat=WT('c7a', '压着'), sz=104)
low(S('c7b') + .1, WT('c7b', '不过，阿贝尔') - .1, '第二个问题', '为什么没有留下？', bigat=WT('c7b', '为什么没有'), sz=104)
doc(WT('c7b', '不过，阿贝尔') + .05, WT('c7b', '苹果、') - .05, 'ltr', WT('c7b', '不过，阿贝尔') + .5, '“… with limited activity in these holdings …”', '预计很少变动的几家公司。', '', zhat=WT('c7b', '不过，阿贝尔') + 1.1, who='—— 阿贝尔，2025 年致股东信')
_L = [(WT('c7b', '苹果、'), '苹果'), (WT('c7b', '美国运通'), '美国运通'), (WT('c7b', '可口可乐'), '可口可乐'), (WT('c7b', '穆迪'), '穆迪'), (WT('c7b', '日本五大'), '日本五大商社')]
def _c7b():
    t0, t1 = _L[0][0], WT('c7b', '另有几家') - .1; y0 = LB - HV(230, 214); cw = LW / 3
    def f(cv, t, a):
        cv.text('预计很少变动', LX, y0 - HV(96, 90), HV(42, 38), 'sans_med', GOLD2, a * on(t, t0), 'l')
        for j, (at, s) in enumerate(_L):
            k = on(t, at, .35); x, y = LX + (j % 3) * cw, y0 + (j // 3) * HV(118, 110); cv.text(s, x, y, HV(58, 56), 'serif_black', CREAM, a * k, 'l'); cv.box(x, y + HV(46, 44), x + (min(tw(s, 'serif_black', HV(58, 56)), cw * 2)) * k, y + HV(50, 48), GOLD, a * k)
    add(t0, t1, f, 'mid', name='名单')
_c7b()
low(WT('c7b', '那份很少'), E('c7b') + .4, '那份很少变动的名单里', '没有怡安', bigat=WT('c7b', '没有怡安'), sz=130)
bars(WT('c7c', '可口可乐'), E('c7c') + .4, [(WT('c7c', '可口可乐'), '可口可乐', '38 年，一股没卖', 38, GOLD2), (WT('c7c', '台积电'), '台积电', '最多 9 个月', .75, CREAM), (WT('c7c', '怡安，'), '怡安', '5 年', 5, CREAM)], '伯克希尔拿了多久')
rows(S('c7d') + .1, WT('c7d', '第一个问题') - .05, [(S('c7d') + .1, '好不好？', '一个问题', CREAM, None), (WT('c7d', '该不该'), '该不该一直拿？', '另一个问题', GOLD2, None)])
rows(WT('c7d', '第一个问题'), E('c7d') + .3, [(WT('c7d', '第一个问题'), '好不好', '看护城河', CREAM, None), (WT('c7d', '第二个问题'), '拿不拿', '看价钱，看有没有更好的去处', GOLD2, None)])
rows(WT('c7e', '好生意') - .1, E('c7e') + 1.2, [(WT('c7e', '好生意'), '好生意，要认得出来', '', CREAM, None), (WT('c7e', '却不必'), '不必每一家都留下', '', GOLD2, None)])

# ---------------------------------------------------------------- 预告
low(S('p1') + .1, WT('p1', '二零零八年') - .1, '芒格当年极力推荐', '一家中国公司', bigat=S('p1') + .3)
low(WT('p1', '二零零八年'), E('p1') + .15, '2008 年，出资约 2.3 亿美元', '买下将近一成', '前后十六年多，最后一股不留', bigat=WT('p1', '将近一成'), noteat=WT('p1', '前后十六'))
low(S('p2') + .1, E('p2') + .15, '一家造电池起家的公司', '凭什么？为什么？', bigat=WT('p2', '凭什么'), sz=110)
low(S('p3') - .05, S('p3') + 2.0, '下一期', '比亚迪', sz=HV(150, 150), bigat=WT('p3', '比亚迪'))
for o in OV:
    if o['name'] == '下一期': o['cap'] = CH['end'][0] + 1.75
hold([CH[f'ch{j}'][0] for j in range(1, 8)] + [CH['title'][0], CH['end'][0] + 1.8])
