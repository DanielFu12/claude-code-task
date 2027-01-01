# 第 01 期分镜 · 三个问题（e1–e5）+ 别的解释（f1–f3）
def s_e1(cv, t, t0, t1):
    m1, m2, m3, q1, q2, q3 = M('e1', '怎么知道客人', '既然地位', '再看客人自己', '第一，', '第二，', '第三，'); mb = WT('e1', '就得先看别人') - .1
    if t < m2: cut(cv, t, [(t0, 'hermes_scarf', dict(z=(1.06, 1.14))), (m1, 'shibuya', dict(off=7.9))], m2); low(cv, t, t0 + .3, '看到一样东西卖得贵', te=m1 - .02); low(cv, t, m1 + .05, '客人在为地位付钱吗？', col=GOLD, size=P(76, 84)); return
    if t < q1:
        deep(cv, t); a = on(t, m2, .25); k1, k2 = on(t, mb), on(t, m3); C = P([(300, 660), (780, 660)], [(560, 470), (1360, 470)]); title(cv, '地位，在别人的心里', a, GOLD, P(330, 196), P(76, 68))
        for (x, y), ic, s, s2, c, k in zip(C, ('groups', 'person'), ('先看别人', '再看客人'), ('认得吗？高看吗？', '为什么多付钱？'), (SKY, GOLD), (k1, k2)): L = layer(); circle(L, (x, y), P(150, 150), fill=True); fill(cv, L, mix(c, INK, .88 - .14 * k), a); icon(cv, ic, x, y, P(165, 165), mix(GDIM, c, k), a); label(cv, s, x, y + P(230, 225), P(72, 70), WHITE, a * k, 'sans_black'); label(cv, s2, x, y + P(325, 312), P(48, 50), c, a * k, 'sans_black')
        garrow(cv, *P(((460, 660), (620, 660)), ((760, 470), (1160, 470))), k2, 1.0); return
    r3d(cv, t, 'five', at=am(t, [(q1, 20), (q1 + .35, 34), (q2, 48), (q2 + .35, 64), (q3, 78), (q3 + .35, 94), (t1, 112)])); k = [pop(t, q) for q in (q1, q2, q3)]; i = 0 if t < q2 else 1 if t < q3 else 2
    for j, (ts, te, l) in enumerate(((q1, q2, ['第一：', '别人认得出它吗？']), (q2, q3, ['第二：', '会高看他一眼吗？']), (q3, None, ['第三：客人是', '为了让人高看吗？']))): say3(cv, t, ts + .05, l, C5[j], te=None if te is None else te - .02)


def crowdhot(cv, t, a, hot, k, y0=None):
    """一群人，只有少数几个亮起来"""
    hund(cv, a, lambda i: ((GOLD, 1.0) if i in hot and k > .02 else (mix((0.52, 0.58, 0.68), GDIM, .7 * k), 1.0)), y0=y0 or P(430, 300))


def s_e2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma, mb = M('e2', '爱马仕有一款', '包身是梯形', '正面挂着', '假如把', '懂包的人', '不懂包的人', '这算不算', '要看买的人', '有一项研究', '去买标志很低调', '对他们来说')
    if t < m1: deep(cv, t); q5(cv, t, on(t, t0, .2), [on(t, t0 + .4), 0, 0], '三个问题', 3); return
    if t < m2: shot(cv, t, 'kelly_red', m1, m2, z=(1.0, 1.10), c0=P((.45, .5), (.5, .42))); low(cv, t, HIT['kelly'] - .1, '凯莉包', '爱马仕', col=GOLD, size=P(110, 110)); return
    if t < m9:
        r3d(cv, t, 'kelly', at=am(t, [(m2, 0), (m4 + .2, 44), (m4 + 1.2, 72), (m7 + .3, 112), (m8 + 1.2, 158), (m9, 200)]), dy=P(-325, -185)); say3(cv, t, m2 + .05, ['包身是梯形'], WHITE, te=m3 - .02); say3(cv, t, m3 + .02, ['正面一把小锁'], WHITE, te=m4 - .02); say3(cv, t, m4 + .05, ['把牌子的名字遮住'] if VERT else ['把牌子的', '名字遮住'], GOLD, te=m5 - .02)
        say3(cv, t, m5 + .02, ['懂的人：', '还是认得出来'], GOLD, te=m6 - .02); say3(cv, t, m6 + .02, ['不懂的人：', '只觉得做工不错'], MUTE, te=m7 - .02); say3(cv, t, m7 + .02, ['这算认得出吗？'], WHITE, te=m8 - .02); say3(cv, t, m8 + .02, ['要看，买的人', '在意谁的看法']); return
    if t < ma: cut(cv, t, [(m9, 'glasses', {}), (WT('e2', '有些有钱人') - .1, 'letter', dict(off=10.0, gain=1.25, c0=P((0.34, 0.5), (0.5, 0.5))))], ma); low(cv, t, m9 + .1, '一项研究发现', te=WT('e2', '有些有钱人') - .12); low(cv, t, WT('e2', '有些有钱人') - .05, '有些有钱人，并不想张扬', size=P(74, 84)); return
    if t < mb: shot(cv, t, 'hm_scarf', ma, mb, z=(1.04, 1.14)); low(cv, t, ma + .1, '愿意多花钱，买低调标志', size=P(74, 84)); return
    deep(cv, t); a = on(t, mb, .2); k = on(t, WT('e2', '懂的人认得出', ) - .1, .5); crowdhot(cv, t, a, {P(34, 27), P(36, 29), P(45, 48), P(63, 71)}, k); label(cv, '懂的人认得出，就够了', CX, P(300, 176), P(76, 72), GOLD, k, 'sans_black'); source(cv, '研究：Han、Nunes、Drèze，2010 年，《营销杂志》', a)


def shirt(cv, x, y, s, a, logo=0.0, col=(0.80, 0.82, 0.86)):
    """一件上衣（自绘）；logo：胸前的小标志"""
    if a <= .003: return
    p = [(-.16, -.46), (-.34, -.38), (-.60, .18), (-.44, .26), (-.32, .00), (-.32, .48), (.32, .48), (.32, .00), (.44, .26), (.60, .18), (.34, -.38), (.16, -.46), (.06, -.34), (0, -.20), (-.06, -.34)]; L = layer(); cv2.fillPoly(L, [np.int32([[x + u * s, y + v * s] for u, v in p])], 1.0, cv2.LINE_AA); fill(cv, L, col, a); L = layer(); line(L, (x, y - s * .20), (x, y + s * .10), 4); fill(cv, L, mix(col, INK, .4), a)
    if logo > .01: icon(cv, 'workspace_premium', x + s * .15, y - s * .12, s * .17, (0.78, 0.48, 0.10), a * logo)


def s_e3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, ma, mb = M('e3', '二零一一年', '发现衣服上', '更容易得到', '可是后来', '看照片的时候', '到了街上', '可见，', '换一个地方', '会不会高看', '得看别人', '都没有发现')
    if t < m1: deep(cv, t); q5(cv, t, on(t, t0, .2), [1, on(t, t0 + .4), 0], '三个问题', 3); return
    if t < m2: shot(cv, t, 'cl_rack', m1, m2); q = pop(t, m1 + .1); nlab(cv, '荷兰两位学者的实验', q[1]); num(cv, NX, NY, '2011', '年', q[1], NS, anchor='l'); return
    if t < m4:
        deep(cv, t); a = on(t, m2, .2); k = on(t, m3); X, Y, s = P((290, 790), (560, 1360)), P(640, 450), P(390, 400); title(cv, '两件衣服，差一个标志', a, WHITE, P(300, 176), P(68, 68)); shirt(cv, X[0], Y, s, a * (1 - .45 * k)); shirt(cv, X[1], Y, s, a, on(t, m2 + .5)); [label(cv, z, x, Y + P(290, 270), P(54, 56), WHITE, a, 'sans_black') for z, x in zip(('没有标志', '有奢侈品牌标志'), X)]; label(cv, '更容易得到优待', *P((CX, 1110), (X[1], 805)), P(80, 66), GOLD, k, 'sans_black'); source(cv, 'Nelissen、Meijers，2011 年，《进化与人类行为》', a); return
    if t < m5: shot(cv, t, 'snow', m4, m5); low(cv, t, m4 + .1, '后来，瑞士又做了一次', '类似的实验', size=P(76, 84)); return
    if t < m6: shot(cv, t, 'ph_cafe', m5, m6, off=5.0); low(cv, t, m5 + .05, '看照片：觉得更有钱', col=SKY); return
    if t < m7:
        mk = mb - .35
        if t < mk: shot(cv, t, 'note', m6, mk); low(cv, t, m6 + .05, '到街上：填问卷、募捐', te=None); return
        deep(cv, t); a = on(t, mk, .15); title(cv, '街头实验，前后四次', a, WHITE, P(330, 200), P(72, 72)); ic = ('assignment', 'assignment', 'volunteer_activism', 'volunteer_activism')
        for i in range(4): x, y = P((330 + 420 * (i % 2), 600 + 320 * (i // 2)), (420 + 360 * i, 470)); L = layer(); circle(L, (x, y), P(112, 116), fill=True); fill(cv, L, (0.12, 0.14, 0.19), a); icon(cv, ic[0], x, y, P(110, 114), (0.62, 0.68, 0.78), a); k = pop(t, mb + .05 + .13 * i); k[1] > .003 and icon(cv, 'cancel', x + P(84, 88), y - P(78, 80), P(88, 90) * k[0], PINK, k[1])
        label(cv, '都没有发现同样的好处', CX, P(1130, 740), P(72, 74), PINK, on(t, mb + .3), 'sans_black'); source(cv, 'Berger，2017 年，PLOS ONE', a); return
    if t < m8: deep(cv, t); neq(cv, t, '觉得你有钱', '对你更好', m7 + .05, WT('e3', '不一定就') - .1, WT('e3', '不一定就') + .15, sz=P(128, 124)); return
    if t < m9: cut(cv, t, [(m8, 'esc', dict(off=2.0)), (WT('e3', '换一群人') - .1, 'walk_n', {})], m9); low(cv, t, m8 + .05, '换个地方，换一群人', te=WT('e3', '结果也可能') - .12); low(cv, t, WT('e3', '结果也可能') - .05, '结果也可能不一样'); return
    cut(cv, t, [(m9, 'crowd_gz', dict(off=5.0)), (ma, 'dd_show', dict(off=2.2))], t1); low(cv, t, m9 + .05, '会不会高看，不能靠猜', te=ma - .02); low(cv, t, ma + .05, '要看别人真实的反应', col=GOLD)


def dimlogo(cv, k):
    """灯关了：包上的金色标志跟着暗下去，融进皮面（标志比周围亮的部分压掉八成多）"""
    if k <= 0: return
    x, y = P((793, 1056), (1443, 838)); r = P(44, 52); q = cv[y - r:y + r, x - r:x + r]; g = np.median(q.reshape(-1, 3), axis=0); q[:] = q + (np.minimum(q, g * 1.12) - q) * (0.84 * k)


def s_e4(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('e4', '这里有一个', '把别人的目光', '假设有两只包', '只是其中一只', '灯亮着的时候', '愿意为这个', '灯关了以后', '你只愿意'); of_ = HIT['off_e4']
    if t < m1: deep(cv, t); q5(cv, t, on(t, t0, .2), [1, 1, on(t, t0 + .4)], '三个问题', 3); return
    if t < m3: r3d(cv, t, 'pine', at=am(t, [(m1, 0), (m3, 112)])); q = pop(t, HIT['test'] - .1); a = 1 - on(t, m2 - .25, .2); big(cv, '关灯测试', *P((CX, 1200), (1500, 480)), P(150, 124), q[1] * a, GOLD, GOLDG, scale=q[0], glow=.5); say3(cv, t, m2 + .05, ['灯光', '就是别人的目光']); return
    r3d(cv, t, 'twob', at=am(t, [(m3, 0), (m5, 42), (of_, 89), (of_ + .2, 96), (t1, 140)])); dimlogo(cv, on(t, of_, .2)); S = lambda ts, l, c=GOLD, te=None: saymid(cv, t, ts, l, c, te)
    S(m3 + .1, ['两只包', '材质、做工都一样'], WHITE, m4 - .02); S(m4 + .02, ['其中一只，带着', '大家认得的标志'], GOLD, m5 - .02); S(m5 + .02, ['灯亮着：', '背着去聚会'], WHITE, m6 - .02); X = CX
    a = fade(t, m6, of_ - .05, .25, .2); label(cv, '为这个标志，多付', X, P(1180, 320), P(58, 54), WHITE, a, 'sans_black'); q = pop(t, HIT['p30'] - .05); num(cv, X, P(1305, 440), '30', '元', q[1] * (1 - on(t, of_ - .25, .2)), P(140, 150), scale=q[0]); S(of_ + .15, ['灯关了', '谁也看不见'], WHITE, m8 - .02); label(cv, '只愿意多付', X, P(1180, 320), P(58, 54), WHITE, on(t, m8), 'sans_black'); q = pop(t, HIT['p10'] + .05); num(cv, X, P(1305, 440), '10', '元', q[1], P(140, 150), scale=q[0], grad=BLUEG, col=SKY)


def paybar(cv, t, a, k1, k2, y=None, parts=None):
    """多付的 30 元拆开：10 元（关灯也愿意付）+ 20 元（有人看见才付）"""
    y = y or P(640, 400); h = P(190, 170); X0, X1 = P(80, 300), P(1000, 1620); xm = X0 + (X1 - X0) / 3; hseg(cv, X0, xm, y, h, mix(SKY, INK, .08), a * k1, '10 元', P(72, 80)); w = (X1 - xm) * ease(k2)
    if parts is None: hseg(cv, xm, xm + w, y, h, mix(GOLD, INK, .05), a * min(1, k2 * 3), '20 元' if k2 > .9 else None, P(84, 92))
    else:
        for i, (s, c) in enumerate(parts): d = (X1 - xm) / len(parts); hseg(cv, xm + d * i, xm + d * (i + 1), y, h, mix(c, INK, .08), a, s, P(44, 54))
    return X0, xm, X1, y, h


def s_e5(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9 = M('e5', '可能是你喜欢', '可能是觉得它符合', '也可能是觉得', '另外的二十元', '不过，这二十元', '前面说的礼数', '要是别人', '你就越愿意', '那就更有'); on_ = HIT['on_e5']
    if t < m4:
        r3d(cv, t, 'twob', at=am(t, [(t0, 140), (m4, 176)]), gain=.9); dimlogo(cv, 1); S = lambda ts, l, c=SKY, te=None: saymid(cv, t, ts, l, c, te); S(t0 + .2, ['关了灯也愿意付', '10 元'], SKY, m1 - .02); S(m1 + .02, ['因为喜欢它', '信得过它'], SKY, m2 - .02); S(m2 + .02, ['或者觉得', '它符合自己的身份'], SKY, m3 - .02); S(m3 + .02, ['或者觉得', '以后好转手'], SKY); return
    if t < m5: r3d(cv, t, 'twob', at=am(t, [(m4, 176), (on_ + .05, 180), (on_ + .4, 191), (m5, 224)])); dimlogo(cv, 1 - on(t, on_ + .05, .35)); saymid(cv, t, m4 + .2, ['另外的 20 元', '有人看见才会付'], GOLD, te=HIT['p20'] - .3); saymid(cv, t, HIT['p20'] - .25, ['这才是', '花给别人看的']); return
    if t < m7:
        deep(cv, t); a = on(t, m5, .2); k = on(t, m6, .5); title(cv, '多付的 30 元', a, WHITE, P(330, 190), P(74, 72)); X0, xm, X1, y, h = paybar(cv, t, a, 1, 1, parts=(('地位', GOLD), ('礼数', ORANGE), ('圈内认同', TEAL)) if k > .5 else None); label(cv, '花给自己', (X0 + xm) / 2, y + h / 2 + P(62, 60), P(50, 52), SKY, a, 'sans_black'); label(cv, '花给别人看', (xm + X1) / 2, y + h / 2 + P(62, 60), P(50, 52), GOLD, a, 'sans_black'); label(cv, '不一定全是为了地位', CX, P(1000, 690), P(76, 76), WHITE, on(t, m5 + .3), 'sans_black'); source(cv, '金额为假设的例子，后三段长短只是示意', a); return
    # 别人越高看，越愿意多付：人一圈圈多起来，柱子跟着长
    deep(cv, t); a = on(t, m7, .2); n = 4; u = lin(t, m7 + .15, m9 - .2) * n; X0, dx, yb = P(215, 420), P(217, 360), P(1010, 730); w = P(128, 170); title(cv, '别人越高看，越愿意多付', a * (1 - on(t, m9 - .12, .2)), WHITE, P(300, 176), P(66, 68)); label(cv, '才更像是，在为地位付钱', CX, P(300, 176), P(70, 68), GOLD, on(t, m9 + .12), 'sans_black')
    for i in range(n): k = ease(clamp(u - i)); x = X0 + i * dx; h = P(90, 70) + P(118, 92) * i; icon(cv, 'visibility', x, yb + P(80, 72), P(70, 74) + P(14, 12) * i, mix((0.50, 0.44, 0.30), LAMP, (i + 1) / n), a * k); vbar(cv, x, yb, w, h * k, mix(mix(GOLD, INK, .55), GOLD, i / 3), a)
    L = layer(); line(L, (P(90, 220), yb + 3), (P(990, 1700), yb + 3), 4); stroke_layer(cv, L, LINE, a); label(cv, '高看的程度', CX, yb + P(178, 148) if VERT else yb + 140, P(46, 44), MUTE, a, 'sans_black'); source(cv, '高低为示意', a)


# ── 还有别的解释吗 ──
def s_f1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('f1', '我们很少有机会', '能做的，', '再想一想', '最容易犯的错', '这是因为地位')
    if t < m2: cut(cv, t, [(t0, 'meeting', {}), (m1, 'city_n', {})], m2); low(cv, t, t0 + .2, '平时看一家公司', te=m1 - .02); low(cv, t, m1 + .05, '很少有机会去做实验'); return
    if t < m4: cut(cv, t, [(m2, 'typing_phone', {}), (m3, 'think', {})], m4); low(cv, t, m2 + .05, '能做的，是多找线索', te=m3 - .02); low(cv, t, m3 + .05, '有没有别的解释？', col=GOLD); return
    deep(cv, t); neq(cv, t, '卖得贵', '因为地位', m4 + .3, HIT['wrong'] + .35, HIT['wrong'] - .1)


def s_f2(cv, t, t0, t1):
    m1, m2, m3, r1, r2, r3, r4, m4, m5, m6 = M('f2', '二零二六年年初', '到处都能看到', '很多人买它', '因为好用', '几样设备', '换成别的', '也有人是觉得', '这些理由', '刚上市的', '但是这要有')
    if t < m1: shot(cv, t, 'ap_5', t0, m1); low(cv, t, t0 + .2, '比如，苹果'); return
    if t < m2: shot(cv, t, 'iphone_line', m1, m2, z=(1.0, 1.10)); q = pop(t, HIT['b25'] - .1); nlab(cv, '正在使用的苹果设备，超过', on(t, m1 + .2)); num(cv, NX, NY, '25', '亿台', q[1], NS, anchor='l'); return
    if t < m3: cut(cv, t, [(m2, 'tube_read', {}), (WT('f2', '光靠一个标志') - .1, 'shibuya', dict(off=12.3))], m3); low(cv, t, m2 + .05, '到处都能看到', te=WT('f2', '光靠一个标志') - .12); low(cv, t, WT('f2', '光靠一个标志') - .05, '很难显出谁的地位更高', size=P(76, 84)); return
    if t < m5:
        deep(cv, t); a = on(t, m3, .2); z = xfade(t, m4 + .1); title(cv, '为什么买它？', a * z[0], WHITE, P(300, 176), P(74, 72)); title(cv, '没有人看见，也成立', z[1], SKY, P(300, 176), P(74, 72)); backphone(cv, *P((CX, 530), (430, 490)), P(330, 560), (0.34, 0.38, 0.46), a)
        for i, (ic, s, ts) in enumerate((('thumb_up', '好用', r1), ('devices', '几样设备配合得好', r2), ('sync_problem', '换成别的又麻烦', r3), ('person', '符合自己的身份', r4))): k = on(t, ts); x0, x1, y = P(90, 740), P(990, 1640), P(790 + 138 * i, 300 + 132 * i); h = P(116, 110); card(cv, x0, y - h / 2, x1, y + h / 2, mix(SKY, INK, .84), .92 * k, SKY, r=20, w=3, glow=.15 + .4 * z[1]); icon(cv, ic, x0 + 78, y, P(66, 66), SKY, k); label(cv, s, x0 + 130, y, P(56, 58), WHITE, k, 'sans_black', 'l')
        return
    cut(cv, t, [(m5, 'iphone_orange', dict(z=(1.0, 1.08), c0=P((.5, .35), (.5, .22)))), (m6, 'ip17a', {})], t1); low(cv, t, m5 + .1, '最新款，也许能', '让人高看一眼', te=m6 - .02) if False else low(cv, t, m5 + .1, '最新款，也许让人高看', te=m6 - .02, size=P(76, 84)); low(cv, t, m6 + .05, '但是，要有证据才能说')


def s_f3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('f3', '要先交会员费', '在美国和加拿大', '这是因为当会员', '它的东西一向', '光是省钱', '当然，', '只是光看')
    if t < m2: cut(cv, t, [(t0, 'co_monc', {}), (m1, 'co_card', dict(z=(1.04, 1.12)))], m2); low(cv, t, t0 + .2, '开市客 Costco', '美国的会员制超市', te=m1 - .02, size=P(92, 100)); low(cv, t, m1 + .02, '进店买东西，先交会员费'); return
    if t < m3:
        deep(cv, t); a = on(t, m2, .2); k = lin(t, HIT['b92'] - .5, HIT['b92'] + .6); hund(cv, a, lambda i: ((GOLD if i / 92 < k and i < 92 else (0.30, 0.33, 0.40)), 1.0), y0=P(400, 290), dy=P(78, 92)); label(cv, '美国和加拿大的会员', CX, P(290, 170), P(64, 64), WHITE, a, 'sans_black'); q = pop(t, HIT['b92'] - .05); num(cv, CX, P(1235, 800), '92', '% 以上，到期接着续费', q[1], P(110, 110), P(50, 58), pre=''); source(cv, 'Costco 2026 财年年报', a); return
    if t < m6: cut(cv, t, [(m3, 'co_self', {}), (m4, 'costco_int2', {}), (m5, 'co_cart', {})], m6); low(cv, t, m3 + .05, '因为当会员有面子？', te=HIT['notsure'] - .12); low(cv, t, HIT['notsure'] - .05, '不一定', te=m4 - .02, col=PINK, size=P(110, 110)); low(cv, t, m4 + .05, '东西，一向卖得便宜', te=m5 - .02); low(cv, t, m5 + .05, '光是省钱，就够了', col=TEAL); return
    cut(cv, t, [(m6, 'co_shop', {}), (m7, 'co_haul', {})], t1); low(cv, t, m6 + .05, '也可能有人在意身份', te=m7 - .02); low(cv, t, m7 + .05, '光看续费率，看不出来')
