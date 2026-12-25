"""每句旁白配什么字与图：按读到的词出现（WT = 逐字对齐时刻）。这里只写内容与时刻，画法见 ov.py。"""
from ov import *
D = GOLD
def money(a, b, t0, t1, f): return lambda t: f(a + (b - a) * eio((t - t0) / (t1 - t0)))
LTR95 = '致股东信，1995'

# ---- 开场
low(1.0, E('h1') - .1, '1951 年 1 月，一个星期六', '纽约 → 华盛顿', noteat=None)
low(WT('h3', '那个人'), E('h3') + .1, '六楼，还在上班的那个人', '聊了约 4 小时', bigat=WT('h3', '大约四个'))
quote(S('h4') + .1, E('h4') + 1.35, 'I was more excited about GEICO than I have ever been about a stock.', '我对 GEICO 的兴奋，超过我对任何一只股票。', LTR95)
low(WT('h5', '押在了') - .3, WT('h5', '可到了') - .1, '1951 年', '押上一大半身家')
low(WT('h5', '可到了') + .1, E('h5') + .1, '1952 年，全部卖出', '$15,259', bigat=WT('h5', '拿回'), fnt='oswald', sz=130, src='资料：伯克希尔 1995 年致股东信')
_a, _b = WT('h6', '涨到了'), WT('h6', '一百三十')
low(WT('h6', '他卖掉的'), E('h6') + .15, '他卖掉的这些股票，20 年后值', lambda t: f'约 ${1300000:,}' if t >= _b else f'${15259 + (1300000 - 15259) * eio((t - _a) / (_b - _a)):,.0f}', fnt='oswald', sz=130, bigat=_a - .3, src='资料：伯克希尔 1995 年致股东信')
_y = [S('h7') + .3, WT('h7', '一九七六'), WT('h7', '一九九六')]; _q = WT('h8', '前后买了')
years(S('h7') + .2, E('h8') + .3, _y, ('买入', '再次买入', '全部买下'), ([_q, _q + .55, _q + 1.1], ('$1 万', '$4,700 万', '$23 亿')), (WT('h8', '凭什么') - .56, '凭什么？'))

# ---- 第一章
low(WT('c1a', '叫洛里默'), E('c1a') + .1, '六楼的那个人', '洛里默·戴维森', 'Lorimer Davidson，后来的 GEICO 首席执行官', noteat=WT('c1a', '后来当上'))
if not HZ: low(WT('c1b', '盖可的车险'), E('c1b') + .1, 'GEICO 的车险', '为什么能便宜？', bigat=WT('c1b', '为什么'))
chain(WT('c1c', '它们争的'), E('c1c') + .1, [(WT('c1c', '它们争的'), '保险公司'), (WT('c1c', '代理人：'), '代理人'), (WT('c1c', '代理人就'), '车主')], note='佣金越高，代理人越卖力', noteat=WT('c1c', '佣金高'))
def _c1d():
    t0, t1 = S('c1d') + .1, E('c1d') + .15; g, m = WT('c1d', '代理人拿得多'), WT('c1d', '车主就付得多'); y = LB - HV(200, 190); B = LW * .78
    def f(cv, t, a):
        k = on(t, t0, .7); ex = LW * .20 * eio((t - g) / .9); w1, w2 = B * .66, B * .14
        cv.text('车主付的保费', LX, y - HV(170, 160), HV(60, 56), 'serif_black', CREAM, a * k, 'l')
        cv.box(LX, y - 48, LX + w1 * k, y + 48, (92, 120, 150), a, 8); cv.box(LX + w1 + 6, y - 48, LX + w1 + 6 + w2 * k, y + 48, (120, 124, 128), a, 8); cv.box(LX + w1 + w2 + 12, y - 48, LX + w1 + w2 + 12 + (B * .20 + ex) * k, y + 48, GOLD, a, 8)
        for x, s, at, c in ((LX + w1 / 2, '赔款', t0 + .3, WHITE), (LX + w1 + 6 + w2 / 2, '费用', t0 + .45, WHITE)): cv.text(s, x, y, HV(40, 38), 'sans_bold', c, a * on(t, at))
        cv.text('代理人佣金', LX + w1 + w2 + 12, y + 96, HV(46, 42), 'sans_bold', GOLD2, a * on(t, WT('c1d', '算在车主') if '算在车主' in _SAY['c1d'] else t0 + .6), 'l')
        q = on(t, m); cv.box(LX, y - 84, LX + (B + ex + 12) * q, y - 80, GOLD2, a); cv.text('佣金多，保费就高（示意）', LX, y + HV(96, 96), HV(38, 36), 'sans_med', CREAM, a * q, 'l')
    add(t0, t1, f, 'mid', name='佣金')
from kit import _SAY
_c1d()
low(WT('c1e', '利奥'), WT('c1e', '不要代理人') - .12, '1936 年，和妻子莉莲创办 GEICO', '利奥·古德温', 'Leo Goodwin')
_t = WT('c1e', '不要代理人'); chain(_t, E('c1e') + .3, [(_t, '保险公司'), (_t + .15, '代理人', _t + .5), (_t + .3, '车主')], note='直接跟车主打交道', noteat=WT('c1e', '直接跟车主'))
rows(WT('c1f', '大多数车主'), E('c1f') + .1, [(WT('c1f', '大多数车主'), '自己会买', '多数车主清楚自己要什么', CREAM, None), (WT('c1f', '必需品'), '非买不可', '对有车的人是必需品', CREAM, None), (WT('c1f', '又不便宜'), '不便宜', '少一层，就少掏一份钱', GOLD2, None)])
low(S('c1g') + .2, WT('c1g', '早年') - .1, 'Government Employees Insurance Company', '政府雇员保险公司', '取首字母：GEICO')
low(WT('c1g', '保费最多'), E('c1g') + .15, '1951 年，比行业标准保费', '最多低 30%', src='资料：《商业与金融纪事报》，1951 年 12 月 6 日')
bars(WT('c1h', '一百三十五家'), E('c1h') + .25, [(WT('c1h', '只剩三'), '135 家同行合计', '$3', 3, GREY), (WT('c1h', '剩下十八'), 'GEICO', '$18', 18, GOLD2)], '每收 $100 保费，付完赔款和费用还剩（1950 年）', src='资料：《商业与金融纪事报》，1951 年 12 月 6 日')
rows(WT('c1i', '这份优势'), E('c1i') + .15, [(WT('c1i', '这份优势'), '优势真不真？', '', CREAM, 'tick'), (WT('c1i', '可还有'), '学不学得来？', '', CREAM, 'q')])
low(WT('c1j', '占公司'), E('c1j') + .15, '1948 年，公司大半的股份要卖', '推销半年，无人接手', '整家公司当时只值一百多万美元', bigat=WT('c1j', '推销了半年'), noteat=WT('c1j', '当时整家'), src='资料：伯克希尔股东会，1997 年')
chain(WT('c1k', '一旦改成'), E('c1k') + .05, [(WT('c1k', '一旦改成'), '改成直接卖'), (WT('c1k', '最先得罪'), '先得罪代理人')], note='得罪的，正是替自己拉生意的人', noteat=WT('c1k', '就是替自己'))
quote(E('c1k') + .2, E('c1k') + 4.35, '…a form of distribution so ingrained in the business of these insurers that it was impossible for them to give it up.', HV('这种卖法，早已长在这些公司的生意里，\n它们不可能放弃。', '这种卖法，早已长在这些公司的生意里，它们不可能放弃。'), LTR95, zhat=E('c1k') + .5)
low(WT('c1l', '格雷厄姆当上'), WT('c1l', '巴菲特正是') - .1, 'GEICO 董事长，后来也是巴菲特的老师', '本杰明·格雷厄姆', 'Benjamin Graham')
low(WT('c1l', '名人录'), WT('c1l', '才坐上'), '《美国名人录》里的一个头衔', '格雷厄姆，GEICO 董事长', sz=86)
tag(S('c1m') + .1, WT('c1m', '内布拉斯加') - .1, '回顾', 'Costco'); tag(WT('c1m', '内布拉斯加'), WT('c1m', '盖可靠的是') - .1, '回顾', '内布拉斯加家具城')
low(WT('c1m', '盖可靠的是'), WT('c1m', '做法不同') - .1, 'GEICO 靠的是', '少一个中间人')
_t = WT('c1m', '做法不同'); rows(_t, E('c1m') + .2, [(_t, 'Costco', '遍布全球的规模', CREAM, None), (_t + .35, '家具城', '一座城里的超大卖场', CREAM, None), (_t + .7, 'GEICO', '少一个中间人', GOLD2, None), (WT('c1m', '成本比同'), '结果一样', '成本低，所以能卖得便宜', GOLD2, None)])

# ---- 第二章
low(WT('c2a', '回奥马哈'), WT('c2a', '可他那时') - .1, '1951 年，毕业回乡卖股票', '奥马哈', '逢人就推荐 GEICO', noteat=WT('c2a', '见人就'))
low(WT('c2a', '可他那时'), E('c2a') + .1, '那时他 20 岁', '看上去像 17 岁', bigat=WT('c2a', '看上去像'))
def _c2b():
    t0, t1 = WT('c2b', '一九五一年'), E('c2b') + .25; p = WT('c2b', '一共花了'); r = WT('c2b', '占了他'); cx, cy, R = HV(300, 520), HV(760, 460), HV(180, 190); tx = HV(560, 860); q4 = WT('c2b', '分四次')
    def f(cv, t, a):
        k = on(t, t0, .5); cv.text('1951 年，分四次买进', tx - HV(0, 0), cy - HV(220, 210), HV(44, 42), 'sans_med', CREAM, a * k, 'l')
        for j in range(4): z = on(t, q4 + .28 * j, .35); cv.box(tx + j * HV(106, 126), cy - 130, tx + j * HV(106, 126) + HV(88, 106), cy - 130 + 16, GOLD, a * (.18 + .82 * z), 5)
        cv.text('350 股', tx, cy - HV(48, 46), HV(76, 74), 'serif_black', CREAM, a * on(t, WT('c2b', '三百五十')), 'l'); cv.text('$10,282', tx, cy + HV(62, 62), HV(118, 120), 'oswald', GOLD2, a * on(t, p), 'l')
        fr = .65 * eio((t - r) / 1.1); cv.arc(cx, cy, R, 0, 360, CREAM, a * k * .20, 40); cv.arc(cx, cy, R, 0, 360 * fr, GOLD, a, 40)
        cv.text('他的全部身家', cx, cy + R + HV(76, 72), HV(40, 38), 'sans_med', CREAM, a * k)
        if t > r: cv.text('65%', cx, cy - 12, HV(104, 104), 'oswald', GOLD2, a * on(t, r)); cv.text('以上', cx, cy + 66, HV(40, 38), 'sans_bold', CREAM, a * on(t, r))
    add(t0, t1, f, 'full', '资料：伯克希尔 1995 年致股东信', name='四次买进')
_c2b()
low(S('c2c') + .2, WT('c2c', '他在结尾') - .1, '1951 年 12 月 6 日', '“我最喜欢的证券”', '巴菲特，21 岁', bigat=WT('c2c', '我最喜欢'), noteat=WT('c2c', '我最喜欢') + .5)
def _c2cq():
    t0, t1 = WT('c2c', '他在结尾') + .2, E('c2c') + 1.05; en = 'no price is being paid for the tremendous growth potential of the company.'; w = HV(930, 720); L = wrap_en('“…' + en + '”', 'corm_med', HV(54, 50), w); Z = wrap_zh('公司巨大的成长潜力，等于白送。', 'serif_semi', HV(48, 44), w)
    def f(cv, t, a):
        y = HV(1075, 520); cv.text('他在结尾写道', LX, y - 70, HV(38, 34), 'sans_med', GREY, a * on(t, t0), 'l')
        for j, s in enumerate(L): cv.text(s, LX, y + j * HV(64, 60), HV(54, 50), 'corm_med', WHITE, a * on(t, t0 + .15 * j + .1, .5), 'l')
        y += len(L) * HV(64, 60) + 26
        for j, s in enumerate(Z): cv.text(s, LX, y + j * HV(70, 64), HV(48, 44), 'serif_semi', GOLD2, a * on(t, WT('c2c', '盖可巨大') - .1, .5), 'l')
    add(t0, t1, f, 'left', '资料：《商业与金融纪事报》，1951 年 12 月 6 日', name='文章结尾')
_c2cq()
low(WT('c2d', '他把'), E('c2d') + .2, '1952 年，350 股全部卖出', '$15,259', '买入 $10,282，赚了约 48%', bigat=WT('c2d', '拿回'), noteat=WT('c2d', '赚了'), fnt='oswald', sz=130, src='资料：伯克希尔 1995 年致股东信')
low(WT('c2e', '西部保险'), E('c2e') + .15, '西部保险证券公司', '市盈率 1 倍出头', '股价只有每股盈利的一倍多一点', bigat=WT('c2e', '它的股价'), noteat=WT('c2e', '一倍多') + .2)
bars(WT('c2f', '他卖掉的'), E('c2f') + .2, [(WT('c2f', '他卖掉的') + .1, '1952 年卖出价', '$15,259', 15259, GREY), (WT('c2f', '涨到了'), '后来的市值', '约 $130 万', 1300000, GOLD2)], '他卖掉的那批 GEICO', '约为卖出价的 85 倍', '资料：伯克希尔 1995 年致股东信（倍数为本片推算）', noteat=WT('c2f', '是卖出价'))
quote(WT('c2g', '说自己'), E('c2g') + 1.1, 'a lesson about the inadvisability of selling a stake in an identifiably-wonderful company', '手里握着一家明明很出色的公司，就不要轻易卖掉它的股份。', LTR95, zhat=WT('c2g', '手里握着'))
rows(S('c2h') + .1, E('c2h') + .15, [(S('c2h') + .1, '买得对', '看懂了生意', GOLD2, None), (WT('c2h', '卖得早'), '卖得早', '只盯着价格', CREAM, None)])
low(S('c2i') + .2, WT('c2i', '快要破产') + 1.0 if False else E('c2i') + .1, '再次大举买进', '1952 → 1976', bigat=WT('c2i', '已经是'), fnt='oswald', sz=130)

# ---- 第三章
low(WT('c3a', '做到了'), WT('c3a', '全国每') - .1, '1975 年', '全美第 4 大车险公司', bigat=WT('c3a', '第四大'))
def _c3a():
    t0, t1 = WT('c3a', '全国每'), E('c3a') + .15; h = WT('c3a', '有四美元'); p = LW / 25; y0 = LB - HV(250, 236)
    def f(cv, t, a):
        cv.text('全国每 $100 车险保费', LX, y0 - HV(80, 74), HV(48, 44), 'sans_med', CREAM, a * on(t, t0), 'l'); k = on(t, h)
        cv.text('GEICO 收 $4', LX + LW, y0 - HV(80, 74), HV(62, 58), 'serif_black', GOLD2, a * k, 'r')
        for j in range(100):
            q = cl((t - t0 - .006 * j) / .2); x, y = LX + (j % 25) * p, y0 + (j // 25) * p; g = (j % 25) == 0
            cv.box(x, y, x + p - 7, y + p - 7, GOLD2 if g and k > .3 else CREAM, a * q * (1 if g and k > .3 else .26), 4)
    add(t0, t1, f, 'low', '资料：伯克希尔 2004 年致股东信', name='每百元')
_c3a()
low(WT('c3b', '接班的'), E('c3b') + .1, '1970 年之后', '将来要赔的，算少了', bigat=WT('c3b', '把将来'))
rows(WT('c3c', '卖家具'), E('c3c') + .15, [(WT('c3c', '卖家具'), '卖家具', '进货花了多少，当场就知道', CREAM, None), (WT('c3c', '卖保单'), '卖保单', '要赔多少，几年后才知道', GOLD2, None)])
cyc(S('c3d') + .1, E('c3d') + .05, [(S('c3d') + .1, '赔款算少'), (WT('c3d', '成本看上去就低'), '成本看低'), (WT('c3d', '价格就定得低'), '价格定低'), (WT('c3d', '买的人越多'), '卖得越多')], (WT('c3d', '亏得也'), '亏得越多', ''), RED)
rows(WT('c3e', '一九五一'), E('c3e') + .15, [(WT('c3e', '一九五一'), '1951', '便宜，因为花得少', GOLD2, None), (WT('c3e', '这时候的'), '1975', '便宜，因为算错了', RED, None)])
low(S('c3f') + .2, WT('c3f', '到一九七六') - .1, '1975 年净亏损', '1.26 亿美元', col=RED, bigat=WT('c3f', '净亏损'), sz=124)
bars(WT('c3f', '股价从'), WT('c3f', '更难办') - .1, [(WT('c3f', '六十一'), '几年前', '$61', 61, GOLD2), (WT('c3f', '两美元') - .4, '1976 年最低', '$2 出头', 2.1, RED)], 'GEICO 股价')
low(WT('c3f', '更难办'), E('c3f') + .15, '定价过低，还没到期', '230 万张保单', '要等好几个月，才能陆续重新定价', bigat=WT('c3f', '两百三十万'), noteat=WT('c3f', '要等好'), src='资料：伯克希尔 2018 年致股东信；GEICO 1995 年委托书')
low(WT('c3g', '约翰') - .25, WT('c3g', '他涨价') - .1, '1976 年 5 月，临危受命', '约翰·伯恩', 'John J. Byrne，GEICO 首席执行官')
_t = WT('c3g', '他涨价'); rows(_t, E('c3g') + .15, [(_t, '涨价裁员', '关掉一批办事处', CREAM, None), (WT('c3g', '退出新泽西'), '退出', '新泽西州', CREAM, None), (WT('c3g', '又拉来'), '拉来', '27 家保险公司分担风险', GOLD2, None)])
low(WT('c3h', '认定'), E('c3h') + .15, '认准了人', '伯克希尔大举买进', bigat=WT('c3h', '大举'))
quote(WT('c3i', '他在一九八零'), E('c3i') + 1.1, '…it is the reputation of the business that remains intact.', '……最后名声不变的，是那门生意。', '致股东信，1980', zhat=WT('c3i', '最后名声'))
quote(WT('c3j', '低成本的优势'), E('c3j') + .9, 'still intact within the company, although submerged in a sea of financial and operating troubles', HV('优势仍在公司里，完好无损，\n只是淹没在一大堆\n财务和经营的麻烦之中。', '优势仍在公司里，完好无损，\n只是淹没在一大堆财务和经营的麻烦之中。'), '致股东信，1980')
tag(S('c3k') + .1, WT('c3k', '当时') - .1, '回顾', '美国运通')
low(WT('c3k', '当时'), WT('c3k', '可顾客') - .1, '1964 年，美国运通', '卷进色拉油骗案', bigat=WT('c3k', '色拉油'))
low(WT('c3k', '可顾客'), WT('c3k', '在他看来') - .1, '要赔一大笔钱，可顾客', '照样用它的卡')
_t = WT('c3k', '在他看来'); rows(_t, E('c3k') + .2, [(WT('c3k', '底子都'), '底子', '很好', GOLD2, None), (WT('c3k', '只是长'), '肿瘤', '切得掉', CREAM, None), (WT('c3k', '需要一位'), '还需要', '“a skilled surgeon” 高明的外科医生', CREAM, None)], src='资料：伯克希尔 1980 年致股东信')
low(WT('c3l', '有人问'), WT('c3l', '他说，就算') - .1, '伯克希尔股东会', '1994 年', fnt='oswald', sz=120)
low(WT('c3l', '不是绝对'), WT('c3l', '接着'), '眼下一点现金流都没有', '也不是绝对不能买', bigat=WT('c3l', '不是绝对') + .1)
ring(S('c3m') + .5, E('c3m') + .3, WT('c3m', '三分之一'), WT('c3m', '占的比例'), [(WT('c3m', '花了') - .1, WT('c3m', '后来盖可'), '一共约 $4,700 万'), (WT('c3m', '不断回购') , WT('c3m', '伯克希尔没有再'), '公司回购，总股数变少'), (WT('c3m', '伯克希尔没有再') + .05, 1e9, '没有再掏一分钱')])
bars(WT('c3n', '到一九八零'), E('c3n') + .3, [(WT('c3n', '从百分之四'), '1975 年', '4%', 4, GREY), (WT('c3n', '百分之一点八') - .15, '1980 年', '1.8%', 1.8, GOLD2)], 'GEICO 的市场份额', src='资料：伯克希尔 2004 年致股东信')

# ---- 第四章
low(WT('c4a', '份额迟迟'), WT('c4a', '就在这') - .1, '市场份额，1980 年 → 1993 年', '1.8% → 1.9%', bigat=WT('c4a', '到一九九三'), fnt='oswald', sz=126)
low(WT('c4a', '托尼'), E('c4a') + .1, '1993 年，新任首席执行官', '托尼·奈斯利', 'Tony Nicely，18 岁进公司，干了 32 年', noteat=WT('c4a', '他十八岁'))
low(WT('c4b', '剩下的一半'), WT('c4b', '前一半只') - .1, '1995 年，买下剩下的一半', '$23 亿', bigat=WT('c4b', '二十三亿'), fnt='oswald', sz=140)
bars(WT('c4b', '前一半只'), E('c4b') + .3, [(WT('c4b', '前一半只'), '前一半', '约 $4,700 万', .47, GREY), (WT('c4b', '后一半的'), '后一半', '$23 亿', 23, GOLD2)], '买下 GEICO 花的钱', '将近 50 倍', '资料：伯克希尔致股东信（1995、2018；倍数为本片推算）', noteat=WT('c4b', '将近五十'))
quote(S('c4c') + .3, E('c4c') + 1.1, '(and people say I never pay up!)', '（还有人说，我从来不肯出高价！）', '致股东信，2018', enz=HV(76, 84), zhat=WT('c4c', '还有人'))
low(S('c4d') + .2, WT('c4d', '当年为了') - .1, '1951 年，整家 GEICO', '$700 万', bigat=WT('c4d', '七百万'), fnt='oswald', sz=140, src='资料：伯克希尔致股东信（1996、2005）')
low(WT('c4d', '如今为什么'), E('c4d') + .1, '1995 年，只买一半', '$23 亿', fnt='oswald', sz=140, bigat=WT('c4d', '如今为什么') + .1)
quote(WT('c4e', '这家公司'), E('c4e') + .9, 'for precisely the same reasons that prevailed in 1951', '原因，和 1951 年一模一样。', LTR95, enz=HV(68, 70), zhat=WT('c4e', '和一九'))
cyc(S('c4f') + .1, E('c4f') + .25, [(S('c4f') + .1, '成本低'), (WT('c4f', '价格就能低'), '价格低'), (WT('c4f', '引来好客户'), '好客户'), (WT('c4f', '推荐给朋友'), '介绍朋友'), (WT('c4f', '招揽客户的钱'), '少花招揽费')], (WT('c4f', '成本又低'), '成本更低', ''), GOLD, src='资料：伯克希尔 1996 年致股东信')
def _c4g():
    t0, t1 = WT('c4g', '新客户刚来'), WT('c4g', '单独上市') - .1; x0, x1, y0 = LX, LX + LW, LB - HV(190, 180); u = np.linspace(0, 1, 60); v = np.where(u < .42, -np.sin(u / .42 * math.pi) * .55, np.sin((u - .42) / .58 * math.pi / 2) * 1.0)
    def f(cv, t, a):
        k = on(t, t0, .6); cv.text('一个新客户带来的利润（示意）', x0, y0 - HV(300, 280), HV(44, 40), 'sans_med', CREAM, a * k, 'l'); cv.box(x0, y0 - 1, x0 + LW * k, y0 + 2, CREAM, a * .55)
        n = int(60 * eio((t - t0 - .3) / 3.2)); P = [(x0 + (x1 - x0) * p, y0 - 190 * q) for p, q in zip(u, v)]
        if n > 2:
            m = min(n, 26); cv.poly(P[:m], RED, a, 7)
            if n > 26: cv.poly(P[25:n], GOLD2, a, 7)
        cv.text('刚来：先花钱', x0 + LW * .20, y0 + HV(150, 144), HV(46, 42), 'sans_bold', RED, a * on(t, WT('c4g', '往往不赚')))
        cv.text('留下来：后赚钱', x0 + LW * .74, y0 + HV(60, 56), HV(46, 42), 'sans_bold', GOLD2, a * on(t, WT('c4g', '招得越多')))
    add(t0, t1, f, 'mid', name='先花后赚')
_c4g()
low(WT('c4g', '单独上市'), WT('c4g', '；归了') - .05, '单独上市时', '要顾每季的成绩单', bigat=WT('c4g', '每个季度'))
low(WT('c4g', '；归了') + .2, E('c4g') + .15, '归了伯克希尔', '可以放手去招', bigat=WT('c4g', '奈斯利'))
bars(WT('c4h', '一九九五年花'), WT('c4h', '一只会') - .1, [(WT('c4h', '三千一百'), '1995 年', '$3,100 万', .31, GREY), (WT('c4h', '花了九亿'), '2010 年', '$9 亿', 9, GOLD2)], 'GEICO 一年的广告费', src='资料：伯克希尔致股东信（1996、2010）')
tag(S('c4i') + .1, WT('c4i', '有人在') - .1, '回顾', '谷歌')
low(WT('c4i', '有人在'), WT('c4i', '省掉了') - .1, '谷歌上，广告每被点一下', '$10–11', bigat=WT('c4i', '十到十一') if '十到十一' in _SAY['c4i'] else None, fnt='oswald', sz=140, src='资料：伯克希尔股东会，2017 年')
low(WT('c4i', '低成本不是'), E('c4i') + .15, '低成本，不是不花钱', '是花得比别人少', bigat=WT('c4i', '花得比'))
low(S('c4j') + .2, WT('c4j', '这期间') - .1, '1995 年 → 2018 年', '全美第 7 → 第 2', bigat=WT('c4j', '全美第七'))
low(WT('c4j', '承保利润累计'), WT('c4j', '承保利润，就是') - .1, '累计承保利润（税前）', '$155 亿', fnt='oswald', sz=140, bigat=WT('c4j', '一百五十五'), src='资料：伯克希尔 2018 年致股东信')
_t = WT('c4j', '承保利润，就是'); rows(_t, E('c4j') + .2, [(_t, '承保利润', '＝ 保费 − 赔款 − 费用', GOLD2, None)])

# ---- 第五章
def _c5a():
    t0, t1 = S('c5a') + .1, E('c5b') + .1; p = LW / 13; y = LB - HV(170, 160); j1, o1, s1, w = WT('c5a', '一月份'), WT('c5a', '十月份'), WT('c5a', '又过了'), S('c5b')
    def f(cv, t, a):
        cv.text('假设的例子', LX, y - HV(180, 168), HV(40, 36), 'sans_med', CREAM, a * on(t, t0), 'l')
        for j in range(13):
            x = LX + j * p; g = j == 0 and t > j1; r = j == 9 and t > o1; m = t > w and 0 <= j < 12 and t > w + .08 * j
            cv.box(x, y - 36, x + p - 8, y + 36, GOLD if g else RED if r else (170, 140, 86) if m else CREAM, a * (1 if g or r else .85 if m else .20), 6)
            cv.text(f'{j + 1}月' if j < 12 else '次年', x + (p - 8) / 2, y, HV(26, 28), 'sans_bold', (18, 18, 22) if g or m else WHITE, a, shadow=0 if g or m else .6)
        cv.text('交一年保费', LX, y - HV(86, 84), HV(48, 44), 'serif_black', GOLD2, a * on(t, j1), 'l'); cv.text('出了事故', LX + 9.5 * p, y - HV(86, 84), HV(48, 44), 'serif_black', RED, a * on(t, o1))
        if t > w: cv.text('这大半年，钱在保险公司手里', LX, y + HV(98, 92), HV(50, 46), 'serif_black', GOLD2, a * on(t, WT('c5b', '在保险公司')), 'l')
        else: cv.text('账单过一阵子才结清', LX + LW, y + HV(98, 92), HV(46, 42), 'sans_med', CREAM, a * on(t, s1), 'r')
    add(t0, t1, f, 'mid', name='月份')['cap'] = S('c5c') + .02
_c5a()
pool(WT('c5c', '可一边') + .1, E('c5c') + .3, WT('c5c', '有新客户') if '有新客户' in _SAY['c5c'] else WT('c5c', '可一边') + .8, WT('c5c', '可一边') + .4, WT('c5c', '浮存金'))
quote(WT('c5d', '浮存金'), E('c5d') + 1.1, 'Float is money we hold but don’t own.', '浮存金，是我们拿着、但不属于我们的钱。', LTR95, enz=HV(84, 92))
chain(WT('c5e', '在赔出去'), E('c5e') + .15, [(WT('c5e', '在赔出去'), '浮存金'), (WT('c5e', '拿去投资'), '拿去投资'), (WT('c5e', '赚到的'), '赚到归自己')])
beam(S('c5f') + .2, E('c5f') + .3, WT('c5f', '要是不够'), WT('c5f', '要是够了'), ('不够：好比付利息', '有剩：倒收一笔保管费'))
rows(WT('c5g', '保险公司'), E('c5g') + .2, [(WT('c5g', '保险公司'), '多数同行', '保费通常不够', CREAM, None), (WT('c5g', '盖可成本低'), 'GEICO', '更有机会“有剩”', GOLD2, None)], src='资料：伯克希尔 1995 年致股东信')
bars(S('c5h') + .2, E('c5h') + .35, [(WT('c5h', '二十五亿'), '买下全部股份时', '$25 亿', 25, GREY), (WT('c5h', '两百二十一'), '2018 年', '$221 亿', 221, GOLD2)], 'GEICO 的浮存金', src='资料：伯克希尔 2018 年致股东信')
low(WT('c5i', '截至'), WT('c5i', '从二零') - .1, '伯克希尔的浮存金，截至 2026 年 9 月 30 日', '约 $1,785 亿', bigat=WT('c5i', '一千七百'), fnt='oswald', sz=140, src='资料：伯克希尔 2026 年三季度报告')
low(WT('c5i', '从二零'), E('c5i') + .15, '平均成本，2023 年至 2026 年前三季度', '都是负数', '用别人的钱，还有得赚', bigat=WT('c5i', '都是负数'), noteat=WT('c5i', '还有得赚'), src='资料：伯克希尔年报与 2026 年三季度报告')
low(S('c5j') + .1, E('c5j') + .1, '买股票、买公司的钱', '有一部分来自浮存金', bigat=WT('c5j', '有一部分'), sz=92)
quote(WT('c5k', '浮存金本身'), E('c5k') + .75, 'Float, per se, is not a blessing.', '浮存金，本身不是福气。', '巴菲特，伯克希尔 1996 年股东会', enz=HV(80, 88))
lamps(WT('c5l', '花得少') - .1, E('c5l') + .3, [(WT('c5l', '花得少'), '花得少', 'on'), (WT('c5l', '算得准'), '算得准', 'on')])

# ---- 第六章
lamps(S('c6a') + .1, E('c6a') + .15, [(S('c6a') + .15, '花得少', 'on'), (WT('c6a', '可在算得准') + .2, '算得准', 'q')])
low(WT('c6b', '前进保险'), E('c6b') + .15, '1937 年创办', '前进保险', 'Progressive，代理人和直销两条路都走', noteat=WT('c6b', '它既通过'))
rows(WT('c6c', '十六岁'), WT('c6c', '要是收') - .1, [(WT('c6c', '十六岁'), '16 岁', '男孩', CREAM, None), (WT('c6c', '和四十岁'), '40 岁', '已婚，有工作', CREAM, None)], '同样一辆车，风险差别很大')
rows(WT('c6c', '要是收'), E('c6c') + .2, [(WT('c6c', '要是收'), '收一样的价', '', GOLD2, None), (WT('c6c', '稳当'), '稳当的司机', '嫌贵，走了', CREAM, None), (WT('c6c', '留下来的'), '留下来的', '多半容易出事', RED, None)])
low(WT('c6d', '请车主'), E('c6d') + .15, '装一个小设备', '按实际怎么开车定价', bigat=WT('c6d', '按他实际'), sz=92)
quote(WT('c6e', '但在他看来'), E('c6e') + .9, 'I don’t see in this new experiment — anything that threatens GEICO in any way.', '我看不出这项新试验，会对 GEICO 构成任何威胁。', '巴菲特，伯克希尔 2012 年股东会', cy=1050)
def _c6f():
    t0, t1 = WT('c6f', '每收'), E('c6f') + .3; f1, f2, n = WT('c6f', '少七'), WT('c6f', '多出十二'), WT('c6f', '省下来的'); cx = HV(540, 960); u = HV(34, 58); y = HV(560, 330)
    def f(cv, t, a):
        cv.text('每收 $100 保费，GEICO 比前进保险', cx, y - HV(170, 130), HV(48, 46), 'sans_med', CREAM, a * on(t, t0)); cv.box(cx - 2, y - 60, cx + 2, y + HV(400, 330), CREAM, a * .55)
        k = eio((t - f1) / .8); cv.box(cx - 7 * u * k, y - 44, cx - 4, y + 44, GOLD, a * (t > f1), 6); cv.text('费用少 $7', cx + 30, y, HV(62, 60), 'serif_black', GOLD2, a * on(t, f1), 'l')
        k = eio((t - f2) / .9); y2 = y + HV(170, 150); cv.box(cx + 4, y2 - 44, cx + 12 * u * k, y2 + 44, RED, a * (t > f2), 6); cv.text('赔款多 $12', cx - 30, y2, HV(62, 60), 'serif_black', RED, a * on(t, f2), 'r')
        k = eio((t - n) / .8); y3 = y2 + HV(170, 150); cv.box(cx + 4, y3 - 44, cx + 5 * u * k, y3 + 44, RED, a * (t > n), 6); cv.text('合计落后约 $5', cx - 30, y3, HV(62, 60), 'serif_black', CREAM, a * on(t, n), 'r')
    add(t0, t1, f, 'full', '资料：伯克希尔 2019 年股东会（均为约数）', name='费用与赔款')['cap'] = S('c6g') + .02
_c6f()
quote(WT('c6g', '世上的事') - .1, E('c6g') + 1.1, '…every once in a while, somebody’s a little better at something than we are.', '……隔一阵子，总有人在某件事上比我们强一点。', '芒格，伯克希尔 2019 年股东会', zhat=WT('c6g', '隔一阵'), cy=1030)
rows(WT('c6h', '盖可的承保亏损'), E('c6h') + .2, [(WT('c6h', '盖可的承保亏损'), 'GEICO', '承保亏损 $18.8 亿', RED, None), (WT('c6h', '前进保险'), '前进保险', '照样有承保利润', GOLD2, None)], '2022 年', src='资料：伯克希尔、前进保险 2022 年年报')
low(WT('c6h2', '有效保单') - .38, WT('c6h2', '也是在') - .05, 'GEICO 有效保单，2022 年', '少了 8.9%', bigat=WT('c6h2', '少了将近'), col=RED, sz=124, src='资料：伯克希尔 2022 年年报')
bars(WT('c6h2', '也是在'), E('c6h2') + .3, [(WT('c6h2', '前进保险的'), '前进保险，第 2', '$389 亿', 389, GOLD2), (WT('c6h2', '超过了'), 'GEICO，第 3', '$381 亿', 381, GREY)], '2022 年美国车险保费', src='资料：标普全球市场财智，2023 年 3 月')
low(WT('c6i', '托德'), WT('c6i', '他补定价') - .1, 'GEICO 首席执行官，2020—2025 年', '托德·库姆斯', 'Todd Combs，早年在前进保险工作过', noteat=WT('c6i', '他早年'))
rows(WT('c6i', '他补定价'), E('c6i') + .15, [(WT('c6i', '他补定价'), '补功课', '定价、驾驶数据', CREAM, None), (WT('c6i', '又把员工'), '减员工', '约 5 万人 → 约 3 万人', GOLD2, None)])
cols(WT('c6j', '二零二四年'), WT('c6j', '巴菲特在信里') - .1, [(WT('c6j', '二零二四年') + .2, '2022', '−18.8', -18.8, RED), (WT('c6j', '二零二四年') + .6, '2023', '36.4', 36.4, GREY), (WT('c6j', '七十八'), '2024', '78.1', 78.1, GOLD2)], 'GEICO 的承保利润（亿美元）', '', '资料：伯克希尔 2023、2024 年年报')
low(WT('c6j', '盖可是一块'), WT('c6j', '第二年') - .1, '巴菲特，2024 年致股东信', '“握了很久的宝石”', '“a long-held gem that needed major repolishing”')
rows(WT('c6j', '第二年'), E('c6j') + .15, [(WT('c6j', '定价和'), '定价', '', CREAM, 'tick'), (WT('c6j', '驾驶数据'), '驾驶数据', '', CREAM, 'tick')], '贾恩，伯克希尔 2025 年股东会')
cols(WT('c6k', '二零二六'), E('c6k') + .2, [(WT('c6k', '二零二六') + .3, '2025 年前三季度', '57.7', 57.7, GREY), (WT('c6k', '三十四亿'), '2026 年前三季度', '33.9', 33.9, GOLD2)], 'GEICO 的承保利润（亿美元）', '', '资料：伯克希尔 2026 年三季度报告', '少了四成')
bars(WT('c6l', '截至') if '截至' in _SAY['c6l'] else S('c6l') + 1, E('c6l') + .35, [(WT('c6l', '前进保险'), '前进保险', '$702 亿', 702, GOLD2), (WT('c6l', '超过了'), '州立农业保险', '$687 亿', 687, GREY)], '车险保费，截至 2026 年 3 月的 12 个月', '标普估算；公开数据中，州立农业保险仍略高', '资料：Insurance Journal，2026 年 5 月 19 日', noteat=WT('c6l', '做到全美'))
low(WT('c6m', '低成本的') - .35, WT('c6m', '二零二四') - .05, 'GEICO 的护城河', '低成本的底子还在')
quote(WT('c6m', '二零二四'), E('c6m') + .9, 'very few companies that can compete with that', '在费用上能跟它比的公司，非常少。', '巴菲特，伯克希尔 2024 年股东会', enz=HV(76, 80), zhat=WT('c6m', '在费用上'))
low(WT('c6n', '护城河不是'), E('c6n') + .2, '不是挖好一次，就能守一辈子', '护城河，要一直修', bigat=WT('c6n', '守一辈子') - .3)

# ---- 第七章
years(S('c7a') + .1, E('c7a') + .2, [WT('c7a', '同一家'), WT('c7a', '同一家') + .5, WT('c7a', '同一家') + 1.0], ('买入', '再次买入', '全部买下'))
low(S('c7b') + .1, E('c7b') + .15, '第一次，1951 年', '看懂了生意', bigat=WT('c7b', '看懂了'))
low(S('c7c') + .1, E('c7c') + .15, '第二次，1976 年', '分清了病和根本', bigat=WT('c7c', '分得清'))
low(S('c7d') + .1, E('c7d') + .15, '第三次，1996 年', '好公司，值得好价钱', bigat=WT('c7d', '记住'))
low(S('c7e') + .1, E('c7e') + .15, '还有一句提醒', '护城河，天天修', bigat=WT('c7e', '护城河也要'))
quote(WT('c7f', '要不是'), E('c7f') + 1.5, 'Berkshire would not be where it is today if Davy had not been so generous with his time on a cold Saturday in 1951.', HV('要不是戴维森\n在 1951 年那个寒冷的星期六，\n那么慷慨地拿出时间，\n伯克希尔不会有今天。', '要不是戴维森在 1951 年那个寒冷的星期六，\n那么慷慨地拿出时间，伯克希尔不会有今天。'), LTR95)
def _c7h():
    t0, t1 = S('c7h') + .15, E('c7h') + .4; b = WT('c7h', '二零二六'); y = LB - HV(330, 300)
    def f(cv, t, a):
        for at, z, e, yy in ((t0, '洛里默·戴维森', 'Lorimer Davidson，1902 — 1999', y), (b, '沃伦·巴菲特', 'Warren Buffett，1930 — 2026', y + HV(220, 196))):
            k = on(t, at, .9); cv.box(LX, yy - 34, LX + 5, yy - 34 + HV(134, 124) * k, GOLD, a); cv.text(z, LX + 30, yy, HV(76, 72), 'serif_black', CREAM, a * k, 'l'); cv.text(e, LX + 30, yy + HV(74, 70), HV(46, 44), 'corm_med', GOLD2, a * k, 'l')
    add(t0, t1, f, 'mid', fi=.6, fo=.5, name='生卒')
_c7h()
low(WT('p2', '它叫怡安'), E('p2') + .1, '替客户张罗保险的中间人', '怡安', 'Aon', sz=130)
def _p3():
    t0, t1 = S('p3') - .05, CH['end'][0] + 2.0
    def f(cv, t, a):
        cx, y = HV(540, 960), HV(740, 430); k = on(t, t0, .5); cv.text('下一期', cx, y, HV(56, 52), 'sans_med', CREAM, a * k); q = on(t, WT('p3', '怡安'), .5); cv.text('怡安', cx, y + HV(150, 140), HV(170, 170), 'serif_black', GOLD2, a * q); cv.text('Aon', cx, y + HV(280, 262), HV(70, 66), 'corm_med', CREAM, a * q)
    add(t0, t1, f, 'full', fo=.6, name='下期')
_p3()
hold([CH[c][0] for c in CH] + [SEG[k]['start'] - .3 for k in SEG if k.startswith('sot')] + [CH['end'][0] + 2.0])
