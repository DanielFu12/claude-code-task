# 第 01 期分镜 · 看看山姆（k1–k3）+ 怎么丢掉（d1–d4）+ 五个问题（q1–q4）
def qk(i): return '第%s · %s' % ('一二三四五'[i], Q5[i])


def chatpost(cv, t, t0, a):
    """一条朋友圈（自绘）：三张示意小图 + 报道里的那句话"""
    x0, y0, x1, y1 = P((110, 430, 970, 1080), (560, 220, 1360, 800)); box(cv, x0, y0, x1, y1, (0.955, 0.96, 0.968), a, 26); L = layer(); circle(L, (x0 + 92, y0 + 92), 50, fill=True); fill(cv, L, (0.52, 0.60, 0.72), a); icon(cv, 'person', x0 + 92, y0 + 92, 70, WHITE, a)
    ink(cv, '县城里的一位买家', x0 + 170, y0 + 66, 38, a, (0.26, 0.36, 0.56)); ink(cv, '刚刚', x0 + 170, y0 + 118, 30, a, (0.58, 0.60, 0.64)); ink(cv, '终于吃上山姆啦', x0 + 60, y0 + P(226, 212), P(70, 66), a * on(t, HIT['post'] - .15), (0.09, 0.10, 0.13), 'l', 'sans_black')
    w = (x1 - x0 - 120 - 40) / 3; yt = y0 + P(300, 284)
    for i, (ic, c) in enumerate((('inventory_2', (0.20, 0.42, 0.74)), ('restaurant', (0.86, 0.60, 0.28)), ('shopping_bag', (0.36, 0.62, 0.50)))): x = x0 + 60 + i * (w + 20); k = on(t, t0 + .25 + .12 * i); box(cv, x, yt, x + w, yt + w, mix(c, WHITE, .72), a * k, 14); icon(cv, ic, x + w / 2, yt + w / 2, w * .56, c, a * k)


def s_k1(cv, t, t0, t1):
    m1, a1, a2, a3, b1, b2, b3, b4, b5, c1, c2, c3, c4, c5, c6 = M('k1', '二零二四年', '第一，', '有个代购', '买的人拍了', '第二，', '一位老板', '发的是山姆', '东西本身', '可是看上去', '第三，', '报道里说', '早些时候', '每件多花', '当然，', '不全是为了')
    if t < a1: cut(cv, t, [(t0, 'sams_bj', {}), (m1, 'walk_n', {})], a1); low(cv, t, t0 + .2, '用五个问题，看看山姆', te=m1 - .02); low(cv, t, m1 + .05, '县城里的山姆代购', '2024 年的一篇报道', col=GOLD); return
    if t < a2: deep(cv, t); q5(cv, t, on(t, a1, .2), [on(t, HIT['gate_k1'] - .15, .4), 0, 0, 0, 0], '看看山姆'); return
    if t < a3: shot(cv, t, 'parcel_door', a2, a3); low(cv, t, a2 + .05, '做了盒子，标志放大', qk(0)); return
    if t < b1: deep(cv, t); a = on(t, a3, .2); title(cv, '买的人，发了朋友圈', a, WHITE, P(300, 150), P(68, 60)); chatpost(cv, t, a3, a); source(cv, '澎湃号·湃客，2024 年 4 月；画面为示意', a); return
    if t < b2: deep(cv, t); q5(cv, t, on(t, b1, .2), [1, on(t, b1 + .15, .4), 0, 0, 0], '看看山姆'); return
    if t < c1:                                    # 礼盒：东西不高档，档次不一样
        r3d(cv, t, 'give', at=am(t, [(b2, 0), (b3, 30), (b4, 78), (c1, 132)])); say3(cv, t, b2 + .1, ['老板发中秋福利'] if VERT else ['老板发', '中秋福利'], WHITE, te=b3 - .02); say3(cv, t, b3 + .02, ['山姆的洗衣液', '和牙膏礼盒'], WHITE, te=b4 - .02); say3(cv, t, b4 + .02, ['东西，不算高档'], MUTE, te=b5 - .02); say3(cv, t, b5 + .02, ['看上去', '档次就不一样']); return
    if t < c2: deep(cv, t); q5(cv, t, on(t, c1, .2), [1, 1, on(t, c1 + .15, .4), 0, 0], '看看山姆'); return
    if t < c4 - .1: cut(cv, t, [(c2, 'market1', {}), (c3, 'typing_phone', {})], c4 - .1); low(cv, t, c2 + .05, '当地人，很看重面子', qk(2), te=c3 - .02); low(cv, t, c3 + .05, '早些时候，找人代购', qk(2)); return
    if t < c5: shot(cv, t, 'parcel_woman', c4 - .1, c5); ntag(cv, t, c4, '每件多花，也不在意', '20–50', '元'); return
    cut(cv, t, [(c5, 'shop_phone', {})], t1); low(cv, t, c5 + .05, '也有跑腿的辛苦钱', te=c6 - .02); low(cv, t, c6 + .02, '不全是为了面子')


def s_k2(cv, t, t0, t1):
    a1, a2, a3, a4, b1, b2, b3, b4 = M('k2', '别的超市', '可是很多人', '就觉得东西', '这个印象', '第五，', '代购多收', '山姆得到的', '还有多卖货')
    if t < a1: deep(cv, t); q5(cv, t, on(t, t0, .2), [1, 1, 1, on(t, t0 + .3, .4), 0], '看看山姆'); return
    if t < b1: cut(cv, t, [(a1, 'card_pay', {}), (WT('k2', '也可以卖') - .1, 'dl_shelf', {}), (a2, 'sams_sz', {}), (a4, 'fam_din', {})], b1); low(cv, t, a1 + .05, '别家，也能办会员卡', te=WT('k2', '也可以卖') - .12); low(cv, t, WT('k2', '也可以卖') - .05, '也能卖差不多的东西', te=a2 - .02); low(cv, t, a2 + .05, '一提起山姆', te=a3 - .02); low(cv, t, a3 + .02, '东西不差，拿得出手', col=GOLD, te=a4 - .02); low(cv, t, a4 + .02, '这个印象，很难换掉'); return
    if t < b2: deep(cv, t); q5(cv, t, on(t, b1, .2), [1, 1, 1, 1, on(t, b1 + .15, .4)], '看看山姆'); return
    deep(cv, t); a = on(t, b2, .2); title(cv, '钱，归了谁？', a, WHITE, P(320, 190), P(72, 70)); rows3(cv, t, [('local_shipping', '代购多收的钱，归代购', b2 + .1, ORANGE), ('redeem', '会员费，归山姆', HIT['fee2'] - .15, GOLD), ('shopping_bag', '多卖货赚的钱，归山姆', b4, GOLD)], P(540, 340), P(230, 190), P(180, 150), P(50, 330), P(1030, 1590), P(64, 64))


def s_k3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma, mb = M('k3', '在送礼、请客', '平时买给自己', '也有人是觉得', '它跟爱马仕', '爱马仕有面子', '山姆有面子', '二零二五年七月', '这个牌子在', '不少会员', '后来山姆', '哪天东西')
    if t < m1: r3d(cv, t, 'card', at=am(t, [(t0, 0), (m1, 62)])); say3(cv, t, t0 + .35, ['我们的判断是'], WHITE, te=HIT['kyes'] - .3); say3(cv, t, HIT['kyes'] - .1, ['山姆也有', '地位护城河']); return
    if t < m4: cut(cv, t, [(m1, 'diners', {}), (m2, 'fam_din', {}), (m3, 'cafe_w', {})], m4); low(cv, t, m1 + .05, '送礼、请客时，最明显', te=m2 - .02, col=GOLD); low(cv, t, m2 + .05, '平时：图品质、图方便', te=m3 - .02); low(cv, t, m3 + .05, '也有人觉得，符合身份'); return
    if t < m7:                                    # 两种面子
        deep(cv, t); a = on(t, m4, .2); title(cv, '同样有面子，来路不一样', a, WHITE, P(300, 176), P(68, 68)); k1, k2 = on(t, m5), on(t, m6); B = P([(60, 420, 1020, 740), (60, 800, 1020, 1120)], [(170, 290, 930, 740), (990, 290, 1750, 740)])
        for (x0, y0, x1, y1), hd, ic, l, c, k in zip(B, ('爱马仕', '山姆'), ('diamond', 'verified'), ('都知道它贵，又难买', '都知道它挑得好'), (GOLD, SKY), (k1, k2)):
            cc = mix(LINE, c, k); card(cv, x0, y0, x1, y1, mix(cc, INK, .85), .95 * a, cc, r=26, w=3, glow=.5 * k); 
            if VERT: icon(cv, ic, x0 + 150, (y0 + y1) / 2, 150, mix(GDIM, c, k), a); label(cv, hd, x0 + 290, y0 + 108, 78, WHITE, a, 'sans_black', 'l'); label(cv, l, x0 + 290, y0 + 218, 58, c, k, 'sans_black', 'l')
            else: icon(cv, ic, (x0 + x1) / 2, y0 + 120, 130, mix(GDIM, c, k), a); label(cv, hd, (x0 + x1) / 2, y0 + 252, 78, WHITE, a, 'sans_black'); label(cv, l, (x0 + x1) / 2, y0 + 360, 60, c, k, 'sans_black')
        return
    if t < mb: cut(cv, t, [(m7, 'sams_sz', dict(z=(1.08, 1.0))), (m8, 'yh_cash', {}), (m9, 'ph_woman', {}), (ma, 'sams_bj', dict(z=(1.10, 1.0)))], mb); low(cv, t, m7 + .05, '上架了一款好丽友派', '2025 年 7 月', te=m8 - .02); low(cv, t, m8 + .05, '普通超市里，随处可见', '这个牌子', te=m9 - .02); low(cv, t, m9 + .05, '不少会员，很不满意', te=ma - .02, col=PINK); low(cv, t, ma + .05, '后来，下架了'); return
    r3d(cv, t, 'give', at=am(t, [(mb, 112), (HIT['thin'] - .9, 136), (HIT['thin'] + .5, 186), (t1, 206)])); say3(cv, t, mb + .1, ['哪天，东西', '挑得不好了'], WHITE, te=HIT['thin'] - .5); say3(cv, t, HIT['thin'] - .45, ['这份面子', '也会变薄'], PINK)


# ── 怎么丢掉 ──
D4 = (('inventory_2', '到处都是', GOLD), ('visibility_off', '看法变了', SKY), ('event_busy', '场合少了', TEAL), ('campaign', '名声坏了', PINK))
def lose4(cv, t, a, ks, hd='地位，怎么丢掉？', hot=None):
    """四个原因：竖版 2×2，横版一排"""
    title(cv, hd, a, WHITE, P(330, 210), P(72, 72))
    for i, (ic, s, c) in enumerate(D4):
        x, y = P((300 + 480 * (i % 2), 600 + 370 * (i // 2)), (330 + 420 * i, 480)); k = ks[i]; r = P(112, 116); L = layer(); circle(L, (x, y), r, fill=True); fill(cv, L, mix(mix(c, INK, .74), (0.11, 0.13, 0.18), 1 - k), a); icon(cv, ic, x, y, P(112, 116), mix(GDIM, c, k), a); label(cv, s, x, y + P(172, 182), P(58, 58), mix(MUTE, WHITE, k), a * max(.45, k), 'sans_black')


def s_d1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('d1', '别人的想法一变', '常见的原因', '第一个，', '法国设计师', '最多的时候', '床单上', '平底锅上', '名字到处都是', '也就很难')
    if t < m2: r3d(cv, t, 'minds', at=am(t, [(t0, 110), (m1, 150), (m1 + 2.2, 236), (m2, 252)]), dy=P(-84, 36)); saytop(cv, t, t0 + .25, ['地位', '在别人的心里'], WHITE, te=m1 - .02); saytop(cv, t, m1 + .1, ['想法一变', '地位也可能没了'], PINK); return
    if t < m4: deep(cv, t); a = on(t, m2, .2); lose4(cv, t, a, [on(t, m3) if i == 0 else 0 for i in range(4)]); return
    if t < m5: cut(cv, t, [(m4, pick('pc_man', 'pc_shop'), {}), (WT('d1', '授权给很多') - .1, 'pc_shop', {})], m5); low(cv, t, m4 + .1, '皮尔·卡丹', '法国设计师', te=WT('d1', '授权给很多') - .12, col=GOLD, size=P(96, 104)); low(cv, t, WT('d1', '授权给很多') - .05, '把名字，授权给厂家'); return
    if t < m6: cut(cv, t, [(m5, 'pc_pens', {}), (WT('d1', '八百份') - .3, 'pc_car', {})], m6); ntag(cv, t, HIT['b800'] - .1, '最多的时候，大约有', '800', '份授权'); return
    if t < m8:
        deep(cv, t); a = on(t, m6, .2); title(cv, '床单上有，平底锅上也有', a, WHITE, P(300, 176), P(68, 68)); pos = P([(300, 620), (780, 620)], [(600, 480), (1320, 480)]); s = P(400, 500)
        for i, (x, y) in enumerate(pos): k = pop(t, (m6, m7)[i] + .05); goods(cv, i, x, y, s * k[0], k[1]); nametag(cv, x + (0 if i == 0 else -s * .10), y + s * (.10 if i == 0 else 0), s * .52, pop(t, (m6, m7)[i] + .5)[1]); label(cv, ('床单', '平底锅')[i], x, y + s * .62, P(62, 64), WHITE, k[1], 'sans_black')
        return
    deep(cv, t); a = on(t, m8, .2); cols, rows = P((4, 5), (8, 3)); gx, gy = P(235, 205), P(168, 188); x0, y0 = CX - gx * (cols - 1) / 2, P(420, 300); dim = on(t, m9, .6)
    for i in range(cols * rows): x, y = x0 + (i % cols) * gx, y0 + (i // cols) * gy; k = pop(t, m8 + .03 * i); goods(cv, i * 7 % 6, x, y, P(150, 160) * k[0], k[1] * (1 - .55 * dim)); nametag(cv, x, y + P(8, 8), P(150, 150), k[1], dim)
    z = xfade(t, m9); title(cv, '名字，到处都是', a * z[0], WHITE, P(290, 166), P(72, 70)); title(cv, '也就很难让人觉得特别', z[1], PINK, P(290, 166), P(68, 68))


def s_d2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('d2', '有机构统计过', '二零二二年', '到二零二六年', '一个重要的原因', '就是市面上')
    if t < m2: cut(cv, t, [(t0, 'hermes_paris2', dict(z=(1.06, 1.0))), (m1, 'birkin', {})], m2); low(cv, t, t0 + .1, '爱马仕，也要当心', te=m1 - .02); low(cv, t, m1 + .05, '铂金包的二手价', '有机构统计过', col=GOLD); return
    if t < m4:
        deep(cv, t); a = on(t, m2, .2); yb = P(1060, 740); xs = P((230, 540, 850), (480, 960, 1440)); w = P(210, 260); u = P(205, 138); k1, k2 = ease(lin(t, m2 + .4, HIT['x26'])), ease(lin(t, m3 + .3, HIT['x17'])); title(cv, '铂金包二手价，是店价的几倍？', a, WHITE, P(300, 172), P(64, 64))
        vbar(cv, xs[0], yb, w, u, (0.46, 0.52, 0.64), a, None, None, '店里价格', P(48, 50)); label(cv, '1 倍', xs[0], yb - u / 2, P(60, 64), INK, a, 'sans_black', shadow=0); vbar(cv, xs[1], yb, w, 2.6 * u * k1, GOLD, a, '2.6 倍' if k1 > .95 else None, P(84, 92), '2022 年', P(48, 50)); vbar(cv, xs[2], yb, w, 1.7 * u * k2, ORANGE, a * (t > m3), '1.7 倍' if k2 > .95 else None, P(84, 92)); label(cv, '2026 年三季度' if not VERT else '2026 三季度', xs[2], yb + P(48, 50) * 1.15, P(48, 50), WHITE, on(t, m3), 'sans_black'); source(cv, 'Birkin 25，Bernstein 统计，路透社 2026 年 10 月报道', a); return
    shot(cv, t, 'birkin_croc', m4, t1, c0=(.5, .55), z=(1.0, 1.08)); low(cv, t, m4 + .05, '一个重要的原因', te=m5 - .02); low(cv, t, m5 + .02, '转手的包，越来越多')


def s_d3(cv, t, t0, t1):
    a1, a2, b1, b2, b3, c1, c2, c3, c4 = M('d3', '是大家的看法', '或者有更便宜', '第三个，', '比如前面讲的', '请客送礼的需求', '第四个，', '名声一坏', '拿着它不但', '还可能让人')
    if t < a2: deep(cv, t); lose4(cv, t, on(t, t0, .2), [1, on(t, t0 + .15), 0, 0]); return
    if t < b1: shot(cv, t, 'cl_sale', a2, b1); low(cv, t, a2 + .05, '更便宜的，也有面子'); return
    if t < b2: deep(cv, t); lose4(cv, t, on(t, b1, .2), [1, 1, on(t, b1 + .15), 0]); return
    if t < c1: shot(cv, t, 'banquet', b2, c1, z=(1.10, 1.0)); low(cv, t, b2 + .05, '比如，茅台', te=b3 - .02); low(cv, t, b3 + .02, '请客送礼少了，价格就受影响', size=P(68, 84)); return
    if t < c2: deep(cv, t); lose4(cv, t, on(t, c1, .2), [1, 1, 1, on(t, c1 + .15)]); return
    cut(cv, t, [(c2, 'hall', {}), (c4, 'cafe', {})], t1); low(cv, t, c2 + .05, '名声一坏', te=c3 - .02, size=P(96, 104)); low(cv, t, c3 + .05, '不但没有面子', te=c4 - .02); low(cv, t, c4 + .05, '还可能让人说闲话', col=PINK)


def s_d4(cv, t, t0, t1):
    m1, m2, m3 = M('d4', '常常要忍住', '今天多卖', '明天可能')
    if t < m2: cut(cv, t, [(t0, 'hm_ams', {}), (m1, 'hermes_ginza', dict(z=(1.06, 1.0)))], m2); low(cv, t, t0 + .15, '靠地位赚钱的公司', te=m1 - .02); low(cv, t, m1 + .05, '常常要忍住，不多卖', col=GOLD); return
    r3d(cv, t, 'bags', at=am(t, [(m2, 10), (t1, 190)]), snap=True, clr=P((200, 300), (252, 350))); saytop(cv, t, m2 + .1, ['今天，多卖一件'], WHITE, te=m3 - .02); saytop(cv, t, m3 + .05, ['明天，可能就', '少了一点特别'], PINK)


# ── 五个问题 ──
def s_q1(cv, t, t0, t1):
    m1, a1, a2, a3, a4, a5, b1, b2, c1, c2 = M('q1', '可以问五个', '第一，', '第二，', '第三，', '第四，', '第五，', '前三个问题', '后两个问题', '问的时候', '自己用和')
    if t < m1: shot(cv, t, 'crowd_wh', t0, m1, off=3.0); low(cv, t, t0 + .3, '比同行，卖得贵', '以后看到一家公司的东西'); return
    if t < c1:
        deep(cv, t); a = on(t, m1, .2); ks = [on(t, x + .1) for x in (a1, a2, a3, a4, a5)]; g1, g2 = on(t, b1), on(t, b2)
        if t >= b1: ks = [1 - .75 * g2] * 3 + [(1 - g1) + g2] * 2 if t < b2 else [1 - .75 * g2] * 3 + [g2] * 2; ks = [clamp(k) for k in ks]
        hd = xfade(t, b1); hd2 = xfade(t, b2); title(cv, '问五个问题', a * hd[0], GOLD, P(290, 168), P(70, 64)); title(cv, '前三个：有没有为地位付钱', hd[1] * hd2[0], GOLD, P(290, 168), P(66, 62)); title(cv, '后两个：能不能变成护城河', hd2[1], ORANGE, P(290, 168), P(66, 62)); q5(cv, t, a, ks); return
    r3d(cv, t, 'give', at=am(t, [(c1, 0), (t1, 110)])); say3(cv, t, c1 + .1, ['还要分场合'], WHITE, te=c2 - .02); say3(cv, t, c2 + .05, ['自己用，送别人', '答案可能不一样'])


def s_q2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('q2', '也不代表它没有', '比如有些公司', '而是让客人少', '那么，便宜', '我们下一期', '另外，', '产品值得', '不代表股票')
    if t < m2: deep(cv, t); a = on(t, t0, .2); q5(cv, t, a, [.35] * 3, None, 3, cross=[t0 + .5, t0 + .75, t0 + 1.0]); title(cv, '三个都是“不”？', a * (1 - on(t, m1 - .2, .2)), WHITE, P(300, 168), P(72, 66)); title(cv, '它靠的，可能是别的本事', on(t, m1 + .02, .25), TEAL, P(300, 168), P(68, 66)); return
    if t < m4: cut(cv, t, [(m2, 'px_belt', {}), (m3, 'mk_two', dict(off=3.0))], m4); low(cv, t, m2 + .05, '有些公司，靠的是', te=m3 - .02); low(cv, t, m3 + .02, '让客人少花钱', col=TEAL); return
    if t < m5: deep(cv, t); big(cv, '便宜，', CX, P(650, 420), P(150, 140), on(t, m4, .25), WHITE); big(cv, '算不算护城河？', CX, P(850, 610), P(132, 140), on(t, WT('q2', '算不算') - .1), GOLD, GOLDG); return
    if t < m6: shot(cv, t, 'sh_cart', m5, m6); low(cv, t, m5 + .05, '便宜 ≠ 护城河', '下一期 · 第 02 期', col=GOLD); return
    if t < m7: shot(cv, t, 'news_paper', m6, m7, off=2.0); low(cv, t, m6 + .1, '五个都满意，也别急着买', size=P(76, 84)); return
    deep(cv, t); neq(cv, t, '产品值得', '股票值得', m7 + .1, HIT['stock'] - .1, HIT['stock'] + .15)


def s_q3(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('q3', '菠萝谁都能卖', '所以谁也留不住', '而爱马仕的', '别的牌子很难', '钱也就留得')
    if t < m1: shot(cv, t, 'charles2', t0, m1, z=(1.10, 1.05)); low(cv, t, t0 + .2, '回到开头的问题'); return
    if t < m3: r3d(cv, t, 'flood', at=am(t, [(m1, 10), (m3, 160)]), snap=True, clr=P((200, 300), (252, 350, on(t, m1)))); S3T(cv, t, m1 + .1, ['菠萝，谁都能卖', '谁也留不住这笔钱'], PINK); return
    if t < m4: shot(cv, t, 'hm_georgev', m3, m4, z=(1.0, 1.08)); low(cv, t, m3 + .05, '爱马仕的名声，只属于自己'); return
    r3d(cv, t, 'offbag', at=am(t, [(m4, 0), (t1, 66)])); say3(cv, t, m4 + .05, ['别的牌子', '很难换掉它'], WHITE, te=m5 - .02); say3(cv, t, m5 + .05, ['钱，也就', '留得下来'])


def s_q4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma = M('q4', '下次想为', '先问问自己', '如果没有别人', '如果不愿意', '买的就是别人的', '如果愿意', '也可能是喜欢', '哪一种都没有错', '不过付钱', '自己买的是哪一种'); of_ = HIT['off_q4']
    r3d(cv, t, 'final', at=am(t, [(t0, 62), (of_ - .05, 97), (of_ + .6, 149), (of_ + 1.0, 160), (m7, 205), (HIT['logo'] + .5, 296)]), dx=P(None, -440)); S = lambda ts, l, c=GOLD, te=None: say3(cv, t, ts, l, c, te)
    S(t0 + .2, ['最后，请你', '也关一次灯'], GOLD, m1 - .02); S(m1 + .1, ['想多付钱的时候', '先问问自己'], WHITE, m3 - .02); S(m3, ['没有别人知道', '我还愿意多付吗？'], WHITE, m4 - .02); S(m4 + .05, ['不愿意：', '买的是别人的目光'], GOLD, m6 - .02); S(m6 + .05, ['愿意：', '买的是东西本身'], TEAL, m7 - .02); S(m7 + .05, ['或者，是喜欢它', '觉得符合自己的身份'], TEAL, m8 - .02); S(m8 + .05, ['哪一种，都没有错'] if VERT else ['哪一种', '都没有错'], WHITE, m9 - .02); S(m9 + .1, ['心里清楚', '自己买的是哪一种'], GOLD)
