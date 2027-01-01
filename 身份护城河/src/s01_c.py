# 第 01 期分镜 · 换得掉吗（h1–h4）+ 留得下吗（m1–m6）
def S3T(cv, t, ts, l, col=GOLD, te=None): (say3(cv, t, ts, l, col, te) if VERT else say(cv, t, ts, l, col, te, top=True))


def s_h1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('h1', '就说明有护城河', '还不能这么说', '这只能证明', '巴菲特说过', '最重要的是', '也就是涨价', '所以还要问')
    if t < m3: deep(cv, t); a = on(t, t0, .2); q5(cv, t, a, [1, 1, 1], None, 3, tick=[t0 + .5, t0 + .8, t0 + 1.1]); title(cv, '有护城河了吗？', a * (1 - on(t, m2 - .2, .2)), WHITE, P(300, 168), P(74, 66)); title(cv, '还不能这么说', on(t, m2 + .02, .25), PINK, P(300, 168), P(74, 66)); return
    if t < m4: shot(cv, t, 'birkin2', m3, m4, z=(1.02, 1.10)); low(cv, t, m3 + .05, '只证明，客人愿意多付钱', size=P(74, 84)); return
    if t < m6: shot(cv, t, 'buffett_2015', m4, m6, z=(1.0, 1.05), c0=P((.52, .4), (.5, .42))); low(cv, t, m4 + .1, '评价一家企业，看什么？', '沃伦·巴菲特 · 2010 年访谈', te=m5 - .02, size=P(74, 84)); low(cv, t, m5 + .02, '最重要的，是定价权', '沃伦·巴菲特 · 2010 年访谈', col=GOLD); return
    if t < m7: shot(cv, t, 'fl_tag', m6, m7); low(cv, t, m6 + .05, '涨价后，生意会被抢走吗？', '定价权', size=P(72, 84)); return
    deep(cv, t); q5(cv, t, on(t, m7, .2), [1, 1, 1, on(t, HIT['q4th'] - .15, .4), 0], '第四个问题')


def s_h2(cv, t, t0, t1):
    a1, a2, a3, m1, m2, m3, m4, m5, m6, mt, m7, m8, m9, mb = M('h2', '当年的客人', '看见它就会', '也真的有人', '大家心里记住', '不是哪一家', '谁都可以运来', '一八四二年', '成批地', '不到十年', '一年就要', '街边的小贩', '半个便士', '连普通人', '菠萝也就慢慢'); m7 += .35
    if t < a1: r3d(cv, t, 'pine', at=am(t, [(t0, 10), (a1, 50)])); say3(cv, t, t0 + .35, ['菠萝', '就输在这里'], PINK); return
    if t < m1: deep(cv, t); q5(cv, t, on(t, a1, .2), [1, 1, 1], '当年的菠萝', 3, tick=[a1 + .6, a2 + .6, a3 + .6]); return
    if t < m3: cut(cv, t, [(m1, 'fruitst', dict(z=(1.0, 1.06), c0=P((.5, .36), (.5, .22)), gain=.75)), (m2, 'pr_field', {})], m3); low(cv, t, m1 + .1, '客人记住的，是菠萝', te=m2 - .02); low(cv, t, m2 + .05, '不是哪一家的菠萝', col=GOLD); return
    if t < m4: cut(cv, t, [(m3, 'pr_sea', {}), (WT('h2', '也就没有哪一家') - .1, 'mk_fruit', {})], m4); low(cv, t, m3 + .05, '谁都可以运来卖', te=WT('h2', '也就没有哪一家') - .12); low(cv, t, WT('h2', '也就没有哪一家') - .05, '没有哪一家，管得住价格', size=P(74, 84)); return
    if t < m5: shot(cv, t, 'nas_palm', m4, m5); q = pop(t, HIT['y1842']); nlab(cv, '从巴哈马群岛运来', q[1]); num(cv, NX, NY, '1842', '年', q[1], NS, anchor='l'); return
    if t < m6: shot(cv, t, 'af_load', m5, m6); low(cv, t, m5 + .05, '成批地，运回来'); return
    if t < mt: shot(cv, t, 'ld_tb', m6, mt); low(cv, t, m6 + .05, '不到十年', '伦敦'); return
    if t < m7: docs(cv, t, 'may_tab', mt, m7, mt + .3, ['伦敦，一年大约', '20 万个菠萝'], HIT['b20'] - .5, w=P(.98, .80), cx=P(None, .45), cap='《伦敦劳工与伦敦贫民》，1851 年'); return
    if t < m8 - 1.0: shot(cv, t, 'ld_mkt', m7, m8 - 1.0); low(cv, t, m7 + .05, '街边的小贩，切成片卖'); return
    if t < m9: docs(cv, t, 'may_slice', m8 - 1.0, m9, m8 - .7, ['便宜的', '半个便士一片'], HIT['half'] - .1, w=P(.98, .98), cap='《伦敦劳工与伦敦贫民》，1851 年'); return
    r3d(cv, t, 'flood', at=am(t, [(m9, 18), (t1, 178)]), snap=True, clr=P((200, 300), (252, 350, on(t, mb - .2)))); S3T(cv, t, mb, ['普通人都吃得起', '显不出主人的地位'], WHITE)


def s_h3(cv, t, t0, t1):
    m1, m2, m3, mk, m4, m5, m6, m7 = M('h3', '大家心里记住', '拿凯莉包来说', '二十世纪五十年代', '拎着它的照片', '后来，', '别的公司可以', '做出同样好', '却很难让'); mg = WT('h3', '摩纳哥王妃') - .1
    if t < m2: cut(cv, t, [(t0, 'hermes_paris2', {}), (m1, 'hm_georgev', {})], m2); low(cv, t, t0 + .25, '爱马仕不一样', te=m1 - .02); low(cv, t, m1 + .05, '大家记住的，是它的名字', col=GOLD, size=P(76, 84)); return
    if t < m3: r3d(cv, t, 'kelly', at=am(t, [(m2, 0), (m3, 40)]), dy=P(-190, -185)); say3(cv, t, m2 + .05, ['就说这款包'], WHITE); return
    if t < m4: cut(cv, t, [(m3, 'gk_3', dict(c0=P((.5, .5), (.5, .22)))), (mg, 'gk_1', dict(c0=P((.5, .5), (.5, .25)))), (mk, 'gk_2', dict(c0=P((.5, .5), (.5, .35))))], m4); q = pop(t, m3 + .1); nlab(cv, '二十世纪', q[1] * (1 - on(t, mg - .17, .15))); num(cv, NX, NY, '50', '年代', q[1] * (1 - on(t, mg - .17, .15)), NS, anchor='l'); low(cv, t, mg + .05, '格蕾丝·凯莉', '摩纳哥王妃', te=mk - .02, col=GOLD, size=P(96, 104)); low(cv, t, mk + .05, '拎着它的照片，流传开来'); return
    if t < m5: shot(cv, t, 'kelly_red', m4, m5, z=(1.10, 1.0), c0=P((.45, .5), (.5, .42))); low(cv, t, m4 + .1, '从此，它叫“凯莉包”', col=GOLD); return
    if t < m7: cut(cv, t, [(m5, 'cut_cloth', dict(gain=1.9, c0=P((0.10, 0.42), (0.40, 0.45)), c1=P((0.16, 0.42), (0.42, 0.45)), z=P((1.12, 1.18), (1.05, 1.12)))), (m6, 'sew', {})], m7); low(cv, t, m5 + .05, '别家，也能请来好工匠', te=m6 - .02); low(cv, t, m6 + .02, '也能做出同样好的包'); return
    r3d(cv, t, 'minds', at=am(t, [(m7, 96), (t1, 158)]), dy=P(-84, 36)); saytop(cv, t, m7 + .2, ['却很难，让那么多人', '一起改变想法'] if VERT else ['却很难让那么多人，一起改变想法'])



def s_h4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma, mb = M('h4', '还要知道别人', '背出去才有用', '这种大家心里', '往往要很多年', '在一个又一个', '打一次广告', '地位信号有可能', '当然，', '有人就是喜欢', '而且它的皮包', '数量也有限')
    if t < m2:                                    # 我认得它，还知道别人也认得它
        deep(cv, t); a = on(t, t0, .25); k = on(t, m1, .4); title(cv, '自己认得它，还不够', a * (1 - on(t, m1 - .22, .2)), WHITE, P(300, 176), P(70, 68)); label(cv, '还要知道，别人也认得', CX, P(300, 176), P(70, 68), GOLD, on(t, m1 + .02), 'sans_black'); xs = P([200, 420, 660, 880], [500, 800, 1120, 1420]); y = P(960, 660)
        for i, x in enumerate(xs): me = i == P(1, 1); q = on(t, t0 + .3) if me else on(t, m1 + .15 + .12 * i); c = GOLD if me else mix((0.40, 0.45, 0.54), SKY, q); icon(cv, 'person', x, y, P(220, 230), c, a); L = layer(); circle(L, (x, y - P(250, 240)), P(74, 82) * (.8 + .2 * q), fill=True); fill(cv, L, mix(c, INK, .72), a * q); icon(cv, 'shopping_bag', x, y - P(252, 242), P(84, 92), LAMP, a * q)
        label(cv, '我', xs[1], y + P(158, 160), P(56, 56), GOLD, a, 'sans_black'); return
    if t < m3: shot(cv, t, 'hm_ny', m2, m3, z=(1.06, 1.12)); low(cv, t, m2 + .02, '背出去，才有用'); return
    if t < m6: cut(cv, t, [(m3, 'hm_1923', dict(z=(1.0, 1.05), gain=.80, c0=(.5, .45))), (m4, 'dd_mir', dict(off=1.55)), (m5, 'dd_show', {}), (WT('h4', '慢慢积累') - .1, 'dd_car', dict(off=2.6))], m6); low(cv, t, m3 + .05, '大家心里都有数', '这种名声', te=m4 - .02); low(cv, t, m4 + .05, '往往要很多年', te=m5 - .02); low(cv, t, m5 + .05, '一个又一个场合，攒出来', size=P(76, 84)); return
    if t < m7: shot(cv, t, 'hm_scarf', m6, m7, z=(1.14, 1.04)); low(cv, t, m6 + .05, '打一次广告，买不来', col=PINK); return
    if t < m8: deep(cv, t); big(cv, '地位信号', CX, P(600, 370), P(130, 124), on(t, m7, .25), WHITE); big(cv, '有可能成为护城河', CX, P(800, 560), P(112, 130), pop(t, HIT['moat'] - .1)[1], GOLD, GOLDG); return
    if t < ma: cut(cv, t, [(m8, 'hm_ams', {}), (m9, 'hm_ostrich', {})], ma); low(cv, t, m8 + .1, '卖得贵，也不全因为地位', te=m9 - .02, size=P(74, 84)); low(cv, t, m9 + .02, '有人，就是喜欢它'); return
    cut(cv, t, [(ma, 'kelly_red', dict(z=(1.5, 1.6), c0=P((.55, .55), (.5, .45)))), (mb, 'birkin_croc', dict(c0=(.5, .55), z=(1.04, 1.10)))], t1); low(cv, t, ma + .05, '法国手工制作，做工好', te=mb - .02); low(cv, t, mb + .02, '数量也有限')


# ── 留得下吗 ──
def s_m1(cv, t, t0, t1):
    m1, m2, m3, m4, p1, p2, p3 = M('m1', '还要问第五个', '不一定都进了', '贵州茅台就是', '同一瓶飞天', '第一个是', '第二个是', '第三个是'); mc = WT('m1', '这笔钱') - .1
    if t < mc: deep(cv, t); q5(cv, t, on(t, t0, .2), [1, 1, 1, 1, on(t, HIT['q5th'] - .15, .4)], '第五个问题' if t > m1 else '换不掉，还不够', hdc=GOLD if t > m1 else WHITE); return
    if t < m3: shot(cv, t, 'coins', mc, m3); low(cv, t, mc + .05, '不一定都进了企业的口袋', size=P(74, 84)); return
    if t < m4: shot(cv, t, 'mt_town', m3, m4); low(cv, t, m3 + .05, '贵州茅台，是个好例子'); return
    if t < p1: shot(cv, t, 'mt_bot2', m4, p1, z=(1.0, 1.08)); low(cv, t, m4 + .05, '同一瓶，有三个价格', '飞天茅台', col=GOLD); return
    deep(cv, t); a = on(t, p1, .2); title(cv, '一瓶飞天茅台的三个价格', a, WHITE, P(290, 168), P(64, 62)); Y, g, h = P(480, 300), P(270, 190), P(224, 158); x0, x1 = P(60, 330), P(1020, 1590); hot = 0 if t < p2 else 1 if t < p3 else 2
    for i, (s, s2, ic, c, ts) in enumerate((('出厂价', '经销商付给公司', 'factory', ORANGE, p1), ('官方零售价', '公司自己定', 'sell', SKY, p2), ('批发价', '酒商之间买卖，有涨有跌', 'swap_horiz', GOLD, p3))):
        k = on(t, ts); y = Y + i * g; cc = mix(LINE, c, k); card(cv, x0, y - h / 2, x1, y + h / 2, mix(cc, INK, .85), .95 * a, cc, r=24, w=4, glow=.6 * k * (i == hot)); icon(cv, ic, x0 + P(104, 110), y, P(110, 96), mix(GDIM, c, k), a); xt = x0 + P(190, 210); label(cv, s, xt, y - P(40, 0), P(76, 72), WHITE, k, 'sans_black', 'l'); label(cv, s2, *P((xt, y + 52), (x0 + 640, y + 4)), P(48, 48), c, k, 'sans_black', 'l')


def s_m2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('m2', '官方零售价没有变', '每卖给经销商', '可是，', '这两百元是', '公司还可以', '二零二五年', '第一次超过', '中间的差价', '客人并没有')
    if t < m5:                                    # 一瓶 1499 元怎么分：出厂价往右推，经销商那一段变短
        deep(cv, t); a = on(t, t0, .25); X0, X1 = P(70, 220), P(1010, 1700); Y, h = P(700, 525), P(190, 170); S_ = lambda v: X0 + (X1 - X0) * v / 1499; u = ease(lin(t, HIT['p1169'] - .8, HIT['p1169'] + .2)); v = 969 + 200 * u; title(cv, '2023 年 11 月，出厂价上调', a, WHITE, P(300, 176), P(64, 64))
        hseg(cv, X0, S_(969), Y, h, mix(ORANGE, INK, .06), a, '公司' if VERT else '归公司', P(60, 66)); hseg(cv, S_(969), S_(v), Y, h, GOLD, a * (u > .02), '+200' if u > .9 else None, P(46, 58)); hseg(cv, S_(v), X1, Y, h, (0.36, 0.42, 0.54), a, '经销商' if VERT else '经销商', P(44, 58), WHITE)
        q = pop(t, t0 + .5); big(cv, '969' if u < .5 else '1169', S_(v), Y - h / 2 - P(84, 84), P(92, 96), a, GOLD); label(cv, '出厂价（元）', S_(v) - P(0, 0), Y - h / 2 - P(168, 166), P(46, 46), WHITE, a, 'sans_black'); k = on(t, m1); L = layer(); line(L, (X1 - 2, Y - h / 2 - 16), (X1 - 2, Y + h / 2 + 34), 6); stroke_layer(cv, L, SKY, a * (.4 + .6 * k), glow=.4 * k); label(cv, '官方零售价 1499，没有变', X1, Y + h / 2 + P(78, 76), P(54, 56), SKY, k, 'sans_black', 'r')
        z = seq(t, [m3, m4]); z = [z[0] * on(t, m2), z[1], z[2]]; [label(cv, s, CX, P(1130, 800), P(68, 68), c, zz, 'sans_black') for s, c, zz in (('每瓶，公司多收约 200 元', GOLD, z[0]), ('客人并没有多付钱', WHITE, z[1]), ('是经销商少赚了', PINK, z[2]))]; return
    if t < m6: shot(cv, t, 'typing_phone', m5, m6); low(cv, t, m5 + .05, '公司，也可以自己卖', '比如，用自家的手机应用'); return
    deep(cv, t); a = on(t, m6, .2); yb = P(1060, 740); xs = P((330, 750), (700, 1220)); w = P(250, 280); k1, k2 = ease(lin(t, m6 + .5, HIT['b845'])), ease(lin(t, m7, m7 + .7)); z = xfade(t, m8); title(cv, '2025 年，茅台酒卖给谁？', a, WHITE, P(300, 176), P(66, 66)); H_ = P(520, 365)
    for x, v, n, s, c, k in ((xs[0], 845.43, '845', '自己直接卖', GOLD, k1), (xs[1], 842.32, '842', '交给经销商卖', (0.50, 0.57, 0.70), k2)): vbar(cv, x, yb, w, H_ * v / 860 * k, mix(c, INK, .06), a, n if k > .95 else None, P(92, 92), s, P(50, 52)); k > .95 and label(cv, '亿元', x, yb - H_ * .5, P(52, 54), INK, a, 'sans_black', shadow=0)
    label(cv, '第一次超过', *P((CX, 1225), (1610, 420)), P(68, 62), GOLD, on(t, m7 + .6) * z[0], 'sans_black'); label(cv, '更多差价，留给了公司' if VERT else '更多差价留给公司', *P((CX, 1225), (1610, 420)), P(68, 50), GOLD, z[1], 'sans_black'); source(cv, '贵州茅台 2025 年年报（媒体转引）', a)


PH = [(0, 2220), (.05, 2230), (.11, 2180), (.17, 2120), (.22, 1980), (.26, 1860), (.31, 1830), (.36, 1760), (.41, 1660), (.45, 1580), (.475, 1485), (.54, 1540), (.62, 1560), (.72, 1620), (.80, 1650), (.90, 1690), (.96, 1700), (1.0, 1670)]
def pf(u): return float(np.interp(u, [p[0] for p in PH], [p[1] for p in PH]))
def mtchart(cv, t, a, u, hd, ks, offi=1.0):
    """飞天茅台（单瓶）批发价走势 + 官方零售价台阶；u：画到哪里（0–1 = 2025 年初–2026 年底）"""
    x0, x1 = P(90, 260), P(990, 1560); y = lambda v: P(1075, 770) - (v - 1230) / 1000 * P(620, 455); title(cv, hd, a, WHITE, P(290, 172), P(64, 64)); L = layer(); line(L, (x0, y(1230)), (x1, y(1230)), 4); line(L, ((x0 + x1) / 2, y(1230)), ((x0 + x1) / 2, y(1230) - 16), 4); stroke_layer(cv, L, LINE, a); X = lambda v: x0 + (x1 - x0) * v
    [label(cv, s, X(v), y(1230) + P(50, 48), P(46, 46), MUTE, a, 'sans_black') for s, v in (('2025 年', .25), ('2026 年', .75))]
    st = [(0, 1499), (.62, 1499), (.62, 1539), (.775, 1539), (.775, 1639), (1.0, 1639)]; ue = max(.5, u); pts = [(X(min(v, ue)), y(p)) for v, p in st if v <= ue + .001] + [(X(ue), y([p for v, p in st if v <= ue + .001][-1]))]; path(cv, pts, SKY, a * offi, 1.0, 6, .2)
    N = 110; u > .005 and path(cv, [(X(u * j / N), y(pf(u * j / N))) for j in range(N + 1)], GOLD, a, 1.0, 10)
    (a2200, a1485, a1670) = ks; big(cv, '2200', X(.09), y(2230) - P(64, 62), P(84, 88), a2200, GOLD); big(cv, '1485', X(.475), y(1485) + P(72, 62), P(80, 76), a1485, PINK); big(cv, '1670', X(.95) - P(10, 0), y(1690) - P(70, 70), P(84, 88), a1670, GOLD); label(cv, '官方零售价', X(.0) + P(10, 10), y(1499) + P(40, 38), P(44, 44), SKY, a * offi, 'sans_black', 'l')
    source(cv, '单位：元；批发价为第三方报价，中间走势为示意', a); return X, y


def s_m3(cv, t, t0, t1):
    m0, m1, m2, m3, m4, r1, r2, r3, m5, m6, m7 = M('m3', '大家愿意出', '二零二五年年初', '到十二月', '不到一年', '分析人士', '请客送礼的需求', '市场上的货', '买来等着', '二零二六年', '到十二月底', '但是比二零二五'); mb = WT('m3', '比官方零售价') - .1; mi = WT('m3', '批发价也有回升') - .1
    if t < m1: shot(cv, t, 'mt_bot2', t0, m1, z=(1.0, 1.08)); low(cv, t, t0 + .2, '再看批发价', te=m0 - .02); low(cv, t, m0 + .05, '大家愿意出多少钱，看它', size=P(74, 84)); return
    if t < m4:
        deep(cv, t); a = on(t, m1, .2); u = .05 * lin(t, m1 + .6, HIT['p2200']) + .425 * ease(lin(t, m2 - .3, HIT['p1485'] + .2)); X, y = mtchart(cv, t, a, u, '批发价：从 2200 到 1485', (pop(t, HIT['p2200'] - .05)[1], pop(t, HIT['p1485'] + .1)[1], 0)); k = on(t, m3 + .2); label(cv, '跌了三成左右', P(800, 1290), P(y(1485) - 420, y(1485) - 260), P(64, 70), PINK, k, 'sans_black'); label(cv, '比官方零售价还低', P(780, 1290), P(y(1485) - 335, y(1485) - 168), P(52, 58), WHITE, on(t, mb), 'sans_black'); return
    if t < m5: cut(cv, t, [(m4, 'banquet', dict(z=(1.10, 1.0))), (r2, pick('mt_shelf3', 'mt_vendor'), {}), (r3, 'mt_auct', {})], m5); low(cv, t, r1, '请客送礼的需求弱了', '分析人士提到的原因', te=r2 - .02); low(cv, t, r2 + .02, '市场上的货多了', '分析人士提到的原因', te=r3 - .02); low(cv, t, r3 + .02, '等着涨价的人少了', '分析人士提到的原因'); return
    deep(cv, t); a = on(t, m5, .2); u = .475 + .525 * ease(lin(t, m5 + .3, HIT['p1670'] - .1)); z = xfade(t, m7); X, y = mtchart(cv, t, a, u, '2026 年：零售价提高，批发价回升', (on(t, m5), on(t, m5), pop(t, HIT['p1670'] - .05)[1])); q = on(t, WT('m3', '提高零售价'))
    label(cv, '比低点高了一些', *P((690, 560), (1180, 330)), P(60, 64), GOLD, on(t, WT('m3', '比一年前') - .05) * z[0], 'sans_black'); label(cv, '比年初，还低不少', *P((690, 560), (1180, 330)), P(60, 64), PINK, z[1], 'sans_black'); label(cv, '零售价：i茅台 1639 元，自营店 1766 元', *P((CX, 1245), (1180, 420)), P(48, 46), SKY, q, 'sans_black')


def s_m4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, r0, mg, mw, w1, w2 = M('m4', '我们的判断是', '宴席上摆出', '大多数客人', '主人也觉得', '换成别的酒', '钱也留得下来', '不过，有多少人', '没有找到实验', '而且，', '二零二五年批发价', '以后要看', '再提价的时候', '批发价稳不稳'); rs = M('m4', '有人图味道', '有人图礼数', '有人图放心', '有人觉得它', '还有人是')
    if t < m2: r3d(cv, t, 'bottle', at=am(t, [(t0, 0), (m2, 78)])); say3(cv, t, t0 + .3, ['茅台有没有', '地位护城河？'], WHITE, te=HIT['yes'] - .3); q = pop(t, HIT['yes'] - .1); big(cv, '有', *P((CX, 1240), (1500, 480)), P(190, 190), q[1], GOLD, GOLDG, scale=q[0], glow=.6); return
    if t < m6: cut(cv, t, [(m2, 'banquet', {}), (m3, 'moutai_bottle', dict(z=(1.02, 1.08))), (m4, pick('mt_rest', 'wine1'), {}), (m5, 'jiao', {})], m6); low(cv, t, m2 + .05, '宴席上，摆出一瓶飞天', te=m3 - .02); low(cv, t, m3 + .05, '大多数客人，都认得', te=m4 - .02); low(cv, t, m4 + .05, '主人也觉得有面子', te=m5 - .02); low(cv, t, m5 + .05, '别的酒，很难有这个分量', size=P(76, 84)); return
    if t < m7:
        deep(cv, t); a = on(t, m6, .2); k = lin(t, HIT['b93'] - 1.6, HIT['b93'] + .3); hund(cv, a, lambda i: (mix(GOLD, (0.34, 0.37, 0.44), on(k, 0.0, 1.0) if i >= 93 else 0), 1.0), y0=P(400, 290), dy=P(78, 92), ic='payments'); label(cv, '每卖 100 元茅台酒', CX, P(290, 170), P(66, 66), WHITE, a, 'sans_black'); q = pop(t, HIT['b93'] - .05); num(cv, CX, P(1235, 800), '93', '元多，扣掉生产成本后剩下', q[1], P(104, 106), P(44, 54)); source(cv, '贵州茅台 2025 年年报：茅台酒毛利率 93.53%', a); return
    if t < r0: cut(cv, t, [(m7, 'food_serve', {}), (m8, 'st_home', dict(off=1.0, gain=0.72))], r0); low(cv, t, m7 + .1, '多少人，是为了面子才买？', te=m8 - .02, size=P(72, 84)); low(cv, t, m8 + .02, '没有实验来证明，只是推断', size=P(72, 84)); return
    if t < mg:
        deep(cv, t); a = on(t, r0, .2); title(cv, '卖得贵，也不全是地位', a, WHITE, P(290, 176), P(70, 68)); R_ = (('restaurant', '图味道', SKY), ('handshake', '图礼数', ORANGE), ('verified', '图放心', TEAL), ('person', '符合自己的身份', LAV), ('inventory_2', '买来收藏', GOLD))
        for i, (ic, s, c) in enumerate(R_):
            k = on(t, rs[i]); x0, y, x1, h = P((110, 440 + 170 * i, 970, 140), (470, 290 + 118 * i, 1450, 100)); cc = mix(LINE, c, k); card(cv, x0, y - h / 2, x1, y + h / 2, mix(cc, INK, .86), .9 * a, cc, r=20, w=3, glow=.4 * k); icon(cv, ic, x0 + 90, y, P(80, 64), mix(GDIM, c, k), a); label(cv, s, x0 + 160, y, P(62, 56), WHITE, k, 'sans_black', 'l')
        return
    if t < mw: r3d(cv, t, 'bottle', at=am(t, [(mg, 78), (WT('m4', '这条护城河') - .1, 88), (HIT['narrow'] + .5, 146), (mw, 168)])); say3(cv, t, mg + .1, ['批发价大跌', '也提醒我们'], WHITE, te=WT('m4', '这条护城河') - .12); say3(cv, t, WT('m4', '这条护城河') - .08, ['这条护城河', '也有可能变窄'], PINK); return
    deep(cv, t); a = on(t, mw, .2); title(cv, '以后，要看两件事', a, GOLD, P(330, 210), P(76, 74)); rows3(cv, t, [('redeem', '再提价，送礼的人还买吗？', w1, GOLD), ('trending_up', '批发价，稳得住吗？', w2, SKY)], P(620, 430), P(290, 220), P(230, 170), P(50, 330), P(1030, 1590), P(64, 64))


def s_m5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma, mb, mc = M('m5', '要知道企业', '假设有一家', '比买同类', '其中六十五元', '公司只多收', '为了配得上', '剩下的就只有', '一年卖一万件', '要是开店', '算下来', '这个牌子反而', '所以，')
    if t < m2: cut(cv, t, [(t0, 'calc1', {}), (m1, 'pos', {})], m2); low(cv, t, t0 + .2, '只扣掉生产成本，还不够', te=m1 - .02, size=P(76, 84)); low(cv, t, m1 + .05, '别的花销，也要减掉'); return
    if t < m3 - .12: shot(cv, t, 'shop_counter', m2, m3 - .12, off=5.0); low(cv, t, m2 + .05, '假设有一家公司', '假设的例子'); return
    if t < m8:                                    # 100 元一段段被拿走
        deep(cv, t); a = on(t, m3 - .12, .2); X0, X1 = P(70, 220), P(1010, 1700); Y, h = P(560, 430), P(180, 170); S_ = lambda v: X0 + (X1 - X0) * v / 100; g = ease(lin(t, m3, HIT['a100'])); k1, k2, k3 = ease(lin(t, m4, m4 + .7)), ease(lin(t, m6 + .2, m6 + .9)), pop(t, HIT['a15'] - .1); title(cv, '客人多付的 100 元', a, WHITE, P(300, 176), P(70, 68)); DY = P(330, 250)
        w_ = lambda v: S_(v * g)
        hseg(cv, w_(0), w_(15), Y, h, GOLD, a * (g > .05), '15' if k3[1] > .5 else None, P(62, 84)); hseg(cv, w_(15), w_(35), Y + DY * .62 * k2, h, mix(GOLD, (0.52, 0.40, 0.30), k2), a * (g > .05), '20' if k2 > .9 else None, P(72, 84), mix(INK, WHITE, k2)); hseg(cv, w_(35), w_(100), Y - 0 + DY * .62 * k1, h, mix(GOLD, (0.36, 0.42, 0.54), k1), a * (g > .05), '65' if k1 > .9 else ('100 元' if g > .95 and k1 < .02 else None), P(84, 92), mix(INK, WHITE, k1))
        yl = Y + DY * .62 + h / 2 + P(62, 56); label(cv, '留给卖货的渠道', (S_(35) + S_(100)) / 2, yl, P(54, 56), WHITE, on(t, m4 + .5), 'sans_black'); label(cv, '包装服务', (S_(15) + S_(35)) / 2 + P(6, 0), yl, P(46, 50), WHITE, on(t, m6 + .8), 'sans_black'); z = [on(t, m5) * xfade(t, m7)[0], xfade(t, m7)[1]]; label(cv, '公司只多收到 35 元', CX, P(1180, 830) if VERT else 838, P(72, 64), GOLD, z[0], 'sans_black'); label(cv, '最后只剩下 15 元', CX, P(1180, 830) if VERT else 838, P(72, 64), GOLD, z[1], 'sans_black'); source(cv, '假设的例子', a) if VERT else None; return
    if t < mc:                                    # 15 万 − 18 万
        deep(cv, t); a = on(t, m8, .2); base = P(800, 520); u = P(21, 15); xs = P((230, 540, 850), (480, 960, 1440)); w = P(210, 260); k1, k2, k3 = ease(lin(t, m8 + .3, HIT['a15w'])), ease(lin(t, m9 + .3, WT('m5', '十八万元') + .1)), pop(t, HIT['a3w'] - .1); title(cv, '一年卖 1 万件', a, WHITE, P(300, 176), P(70, 68)); L = layer(); line(L, (P(90, 260), base), (P(990, 1660), base), 4); stroke_layer(cv, L, LINE, a)
        H1, H2, H3 = 15 * u * k1, 18 * u * k2, 3 * u; box(cv, xs[0] - w / 2, base - H1, xs[0] + w / 2, base - 3, GOLD, a * (k1 > .02), 10); box(cv, xs[1] - w / 2, base + 3, xs[1] + w / 2, base + H2, (0.56, 0.44, 0.34), a * (k2 > .02), 10); box(cv, xs[2] - w / 2, base + 3, xs[2] + w / 2, base + H3, RED, k3[1], 10)
        [label(cv, s, x, yy, P(52, 54), WHITE, kk, 'sans_black') for s, x, yy, kk in (('多赚的', xs[0], base + P(54, 52), a), ('开店、广告', xs[1], base - P(54, 52), on(t, m9)), ('算下来', xs[2], base - P(54, 52), on(t, ma)))]; big(cv, '+15 万', xs[0], base - 15 * u - P(64, 62), P(76, 84), pop(t, HIT['a15w'] - .05)[1], GOLD); big(cv, '−18 万', xs[1], base + 18 * u + P(66, 60), P(76, 84), pop(t, WT('m5', '十八万元') + .05)[1], (0.90, 0.70, 0.52)); big(cv, '−3 万', xs[2], base + H3 + P(78, 76), P(96, 104), k3[1], RED, scale=k3[0]); source(cv, '假设的例子；单位：元', a); return
    deep(cv, t); neq(cv, t, '卖得贵', '赚得多', mc + .2, HIT['neq'] - .1, HIT['neq'] + .15)


def s_m6(cv, t, t0, t1):
    m1, m2, m3, m4 = M('m6', '二零二五年', '这里面有多少', '外人算不出来', '钱是真的'); mh = m1 + .7
    if t < mh: shot(cv, t, 'hermes_ginza', t0, mh); low(cv, t, t0 + .2, '爱马仕，就留得住', col=GOLD); return
    if t < m2: docs(cv, t, 'hm41', mh, m2, HIT['b41'] - .7, ['每 100 欧元收入', '41 欧元是营业利润'], HIT['b41'] - .1, w=P(.80, .62), cx=.32, cap='爱马仕 2025 年注册文件，第 9 页'); return
    cut(cv, t, [(m2, 'hermes_paris2', dict(z=(1.08, 1.0))), (m4, 'hm_ny', dict(z=(1.0, 1.06)))], t1); low(cv, t, m2 + .05, '多少来自地位？', te=m3 - .02); low(cv, t, m3 + .02, '外人，算不出来', te=m4 - .02); low(cv, t, m4 + .02, '但是，钱真的留下来了', col=GOLD)
