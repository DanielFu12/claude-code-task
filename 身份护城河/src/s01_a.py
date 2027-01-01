# 第 01 期分镜 · 菠萝（o1–o4）+ 片名 + 为什么付钱（p1–p6）
def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o1', '有些人家', '摆在餐桌', '客人只能看', '因为宴会')
    if t < m1: r3d(cv, t, 'table', at=am(t, [(0, 0), (m1, 105)])); say3(cv, t, 0.45, ['十八世纪的英国', '菠萝是可以租的'], te=m1 - .02, y=P(None, 230), size=P(92, 78)); return
    if t < m2: shot(cv, t, 'gt_a', m1, m2, gain=.92); low(cv, t, m1 + .08, '请客前，专门租一个回来'); return
    if t < m4: r3d(cv, t, 'guests', at=am(t, [(m2, 6), (m3, 50), (m4, 150)])); say3(cv, t, m2 + .3, ['摆在餐桌正中间'], WHITE, te=m3 - .02, y=P(None, 230)); say3(cv, t, m3 + .05, ['只能看', '不能吃'], y=P(None, 230)); return
    r3d(cv, t, 'table', at=am(t, [(m4, 232), (m4 + .35, 262), (t1, 352)])); (say3(cv, t, m4 + .1, ['宴会结束', '还得还回去']) if VERT else [label(cv, s, 110, 230 + 106 * i, 72, (WHITE, GOLD)[i], on(t, m4 + .1), 'sans_black', 'l') for i, s in enumerate(('宴会结束', '还得还回去'))])


def s_o2(cv, t, t0, t1):
    m1, m2, mw, m3, m4, m5, mb, mg = M('o2', '因为在当时', '英国天气冷', '得专门盖', '日夜烧火', '等上三四年', '一位研究', '当时种出', '所以，')
    if t < m1: shot(cv, t, 'charles2', t0, m1, z=(1.05, 1.10), c0=P((.52, .60), (.5, .62))); low(cv, t, t0 + .2, '一个水果，为什么要租？', size=P(74, 84)); return
    if t < m2: shot(cv, t, 'charles2b', m1, m2, z=(1.08, 1.0), c0=P((.5, .40), (.5, .52))); low(cv, t, m1 + .05, '实在太贵了', '园丁向国王献上菠萝', col=GOLD, size=P(110, 110)); return
    if t < m3: cut(cv, t, [(m2, 'snowrd', {}), (mw, 'dunm', dict(z=(1.0, 1.08), c0=P((.5, .42), (.5, .34))))], m3); low(cv, t, m2 + .05, '英国天气冷', te=mw - .02); low(cv, t, mw + .05, '得专门盖一间温室', '邓莫尔菠萝屋 · 苏格兰'); return
    if t < m4: shot(cv, t, 'stoke', m3, m4, c0=P((.62, .5), (.5, .5))); low(cv, t, m3 + .05, '日夜烧火保温'); return
    if t < m5: shot(cv, t, 'dunm2', m4, m5, z=(1.04, 1.14)); q = pop(t, m4 + .1); nlab(cv, '等到结出果子', q[1]); num(cv, NX, NY, '3–4', '年', q[1], NS, anchor='l'); return
    if t < mb: shot(cv, t, 'fruitst', m5, mb, z=P((1.0, 1.06), (1.0, 1.08)), c0=P((.5, .36), (.5, .22)), gain=.72); low(cv, t, m5 + .05, '有位作家估算过', '专门研究菠萝的历史'); return
    if t < mg:
        deep(cv, t, (0.09, 0.066, 0.04)); a = on(t, mb, .3); k = pop(t, HIT['b80']); kc = pop(t, HIT['coach']); py, cy = P(560, 420), P(1050, 430); x1, x2 = P(CX, 520), P(CX, 1370); title(cv, '种出一个菠萝，平均要花', a, WHITE, P(300, 176), P(62, 62))
        glowlamp(cv, x1, P(330, 215), P(300, 300), P(400, 420), a); pine2(cv, x1, py, P(370, 400) * (0.92 + .08 * a), a); num(cv, P(CX + 20, x1), P(825, 740), '80', '英镑左右', k[1], P(130, 130), scale=k[0], pre='')
        if VERT: label(cv, '差不多够买', 250, cy, 56, WHITE, kc[1], 'sans_black'); coach(cv, 680 + 120 * (1 - ease(kc[1])), cy, 440, kc[1]); label(cv, '一辆新马车', CX, 1250, 72, GOLD, kc[1], 'sans_black')
        else: label(cv, '≈', 940, cy, 130, WHITE, kc[1], 'sans_black'); coach(cv, x2 + 140 * (1 - ease(kc[1])), cy, 640, kc[1]); label(cv, '一辆新马车', x2, 740, 84, GOLD, kc[1], 'sans_black')
        source(cv, '估算出自《菠萝》作者弗兰·博曼（Fran Beauman），Cabinet 杂志，2006', a * on(t, mb + .4)); return
    r3d(cv, t, 'guests', at=am(t, [(mg, 30), (t1, 185)])); say3(cv, t, mg + .3, ['餐桌上有菠萝'], WHITE, te=HIT['look'] - .25, y=P(None, 230)); say3(cv, t, HIT['look'] - .2, ['客人就会', '高看主人一眼'], y=P(None, 230))


def s_o3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('o3', '今天花十几块', '再也没有人', '可是有些东西', '还是有人愿意', '比如爱马仕', '同样是让人', '为什么菠萝', '爱马仕却')
    if t < m1: cut(cv, t, [(t0, 'pr_field', {}), (t0 + (m1 - t0) * .55, 'mk_fruit', {})], m1); low(cv, t, t0 + .3, '后来，成了普通水果'); return
    if t < m3: r3d(cv, t, 'pine', at=am(t, [(m1, 0), (m3, 112)])); q = pop(t, HIT['cheap'] - .3); X = P(CX, 1470); label(cv, '今天，买一个菠萝', X, P(1172, 340), P(56, 58), WHITE, on(t, m1 + .1) * (1 - on(t, m2 - .1, .2)), 'sans_black'); tag(cv, '十几元一个', X, P(1295, 470), q[1], GOLD, P(80, 80), q[0]); label(cv, '再也没人租了', X, P(1165, 340), P(64, 68), WHITE, on(t, m2 + .3), 'sans_black'); return
    if t < m5: cut(cv, t, [(m3, 'hm_georgev', {}), (m4, 'hermes_ginza', {})], m5); low(cv, t, m3 + .1, '有些东西，过了很多年', te=m4 - .02); low(cv, t, m4 + .05, '还是有人花很多钱去买'); return
    if t < m6: shot(cv, t, 'birkin', m5, m6, z=(1.04, 1.12)); low(cv, t, m5 + .1, '爱马仕的皮包', col=GOLD, size=P(92, 100)); return
    r3d(cv, t, 'pair', at=am(t, [(m6, 0), (m7, 80), (m7 + .5, 92), (m8, 152), (t1, 206)])); a0, a1, a2 = on(t, m6 + .3) * (1 - on(t, m7 - .15, .2)), on(t, m7 + .4), on(t, m8 + .1); label(cv, '都能让人高看一眼', CX, P(1210, 205), P(76, 76), WHITE, a0, 'sans_black')
    if VERT: label(cv, '菠萝', 275, 1178, 66, WHITE, a1, 'sans_black'); label(cv, '好日子过去了', 275, 1266, 60, MUTE, a1, 'sans_black'); label(cv, '爱马仕', 805, 1178, 66, WHITE, a2, 'sans_black'); label(cv, '还卖得这么贵', 805, 1266, 60, GOLD, a2, 'sans_black')
    else: label(cv, '菠萝：好日子过去了', 560, 205, 62, WHITE, a1, 'sans_black'); label(cv, '爱马仕：还卖得这么贵', 1360, 205, 62, GOLD, a2, 'sans_black')


def s_o4(cv, t, t0, t1):
    m1, m2, m3 = M('o4', '这一期，', '客人多付的钱', '企业又凭什么')
    if t < m2: cut(cv, t, [(t0, 'crowd_wh', {}), (m1, 'bj_night', {})], m2); low(cv, t, t0 + .2, '《企业的护城河》', '第 01 期', col=GOLD, te=m1 - .02); low(cv, t, m1 + .05, '这一期，弄清楚两件事'); return
    r3d(cv, t, 'offbag', at=am(t, [(m2, 0), (t1, 72)])); say3(cv, t, m2 + .05, ['多付的钱', '买的到底是什么？'], te=m3 - .02, size=P(88, 72)); say3(cv, t, m3 + .05, ['企业凭什么', '能一直赚到？'], size=P(88, 72))


def s_title(cv, t, t0, t1):
    r3d(cv, t, 'pine', at=am(t, [(t0, 10), (t1, 92)]), gain=.62, dx=0); u = lin(t, t0, t0 + .5); a = fade(t, t0 - .2, t1, .25, .4); s = 1.10 - .10 * eout(u); X, Y = CX, P(600, 390); _shade(cv, P(60, 330), Y - 110, P(1020, 1590), Y + P(400, 380), .55 * a)
    big(cv, '多付的钱，', X, Y, P(156, 156), a, WHITE, scale=s); big(cv, '买的是什么？', X, Y + P(190, 196), P(142, 156), a, GOLD, GOLDG, scale=s, glow=.5); label(cv, '社会地位象征型护城河', X, Y + P(345, 352), P(64, 64), WHITE, a * on(t, t0 + .5, .5), 'serif_semi', track=.04)
    if t < t0 + .35: cv += .30 * (1 - ease(lin(t, t0, t0 + .35)))


# ── 为什么付钱 ──
def s_p1(cv, t, t0, t1):
    m0, m1, a1, b1, a2, b2, a3, b3, a4, b4 = M('p1', '一个人买东西', '大致有四种', '第一种', '好吃、好用', '第二种', '或者觉得它', '第三种', '或者想让对方', '第四种', '还能卖个')
    if t < m1: cut(cv, t, [(t0, 'esc', {}), (m0, 'cl_try', {})], m1); low(cv, t, m0 + .05, '到底在为什么付钱？'); return
    if t < a1: deep(cv, t); quad(cv, t, on(t, m1, .2), [0, 0, 0, 0], hd='付钱的四种理由'); [label(cv, '？', *P((300 + 480 * (i % 2), 600 + 370 * (i // 2)), (330 + 420 * i, 480)), P(110, 116), R4[i][2], pop(t, m1 + .2 + .14 * i)[1], 'sans_black') for i in range(4)]; return
    if t < a2: cut(cv, t, [(a1, 'food_plate', {}), (WT('p1', '好用') - .1, 'ph_cafe', {})], a2); low(cv, t, a1 + .1, '东西本身好', '第一种', col=SKY); return
    if t < a3: cut(cv, t, [(a2, 'vio1', {}), (b2, 'mg_mir', dict(off=1.5))], a3); low(cv, t, a2 + .1, '自己心里舒服', '第二种', te=b2 - .02, col=TEAL); low(cv, t, b2 + .02, '觉得它符合自己的身份', '第二种', col=TEAL, size=P(74, 84)); return
    if t < a4: cut(cv, t, [(a3, 'dd_show', {}), (b3, 'diners', {})], a4); low(cv, t, a3 + .1, '想让别人看得起我', '第三种', te=b3 - .02, col=GOLD); low(cv, t, b3 + .02, '想让对方觉得受重视', '第三种', col=GOLD); return
    shot(cv, t, 'mt_auct', a4, t1, z=(1.0, 1.10), gain=P(0.9, 0.6)); low(cv, t, a4 + .1, '为以后打算', '第四种', te=b4 - .02, col=GOLD); low(cv, t, b4 + .02, '还能卖个好价钱', '第四种', col=GOLD)


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p2', '比如一个人', '他可能是喜欢', '可能是想犒劳', '也可能是觉得', '换成请客', '桌上摆一瓶', '主人有面子', '客人也觉得')
    if t < m1: deep(cv, t); quad(cv, t, on(t, t0, .2), [on(t, t0 + .1 * i) for i in range(4)], hd='常常混在一起'); return
    r3d(cv, t, 'solo', at=am(t, [(m1, 0), (m5, 74), (m5 + 1.9, 140), (t1, 222)])); S = lambda ts, l, c=GOLD, te=None, y=None: say3(cv, t, ts, l, c, te, y=y)
    S(m1 + .15, ['自己在家', '倒一杯茅台'], WHITE, m2 - .02); S(m2 + .02, ['也许，喜欢这个味道'] if VERT else ['也许，喜欢', '这个味道'], SKY, m3 - .02); S(m3 + .02, ['也许，犒劳自己'] if VERT else ['也许，', '犒劳自己'], TEAL, m4 - .02); S(m4 + .02, ['也许觉得', '它符合自己的身份'], TEAL, m5 - .02); S(m5 + .1, ['换成请客'], WHITE, m7 - .02, y=P(None, 230)); S(m7 + .02, ['主人有面子', ' '], WHITE, y=P(None, 230)); (label(cv, '客人受重视', *P((CX, int(SAYY + 78 * 1.36)), (1300, int(230 + 72 * 1.46))), P(78, 72), GOLD, on(t, m8 + .02), 'sans_black', P('c', 'l')))


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p3', '买回家自己吃', '也可能是觉得', '拿去送礼', '送的人也有', '所以，', '场合变了', '付钱的理由')
    if t < m1: shot(cv, t, 'sams_bj', t0, m1, z=(1.0, 1.06)); low(cv, t, t0 + .2, '山姆会员店，也一样'); return
    if t < m3: cut(cv, t, [(m1, 'sams_sz', {}), (WT('p3', '买着省心') - .1, 'fam_din', {})], m2) if t < m2 else r3d(cv, t, 'card', at=am(t, [(m2, 0), (m3, 28)])); low(cv, t, m1 + .05, '自己吃：东西好、省心', te=m2 - .02); say3(cv, t, m2 + .05, ['也可能觉得', '它符合自己的身份'], TEAL); return
    if t < m5: r3d(cv, t, 'give', at=am(t, [(m3, 0), (WT('p3', '对方一看') - .1, 22), (m4, 82), (m5, 132)])); say3(cv, t, m3 + .1, ['拿去送礼'], WHITE, te=WT('p3', '就知道东西') - .12); say3(cv, t, WT('p3', '就知道东西') - .08, ['东西不差'], SKY, te=m4 - .02); say3(cv, t, m4 + .02, ['送的人', '也有面子']); return
    deep(cv, t); a = on(t, m5, .25); k1, k2 = on(t, m6), on(t, m7); title(cv, '同一样东西', a, WHITE, P(300, 190), P(72, 72)); C = P([(300, 620), (780, 620)], [(560, 400), (1360, 400)]); g = .5 + .5 * k1
    for (x, y), ic, s, s2, c in zip(C, ('home', 'redeem'), ('自己用', '送给别人'), ('东西好、省心', '让人看得起'), (SKY, GOLD)): L = layer(); circle(L, (x, y), P(140, 140), fill=True); fill(cv, L, mix(c, INK, .76), a); icon(cv, ic, x, y, P(150, 150), c, a); label(cv, s, x, y + P(215, 210), P(66, 66), WHITE, a, 'sans_black'); label(cv, s2, x, y + P(310, 290), P(54, 56), c, a * k2, 'sans_black')
    garrow(cv, *P(((450, 620), (630, 620)), ((760, 400), (1160, 400))), k1, 1.0); label(cv, '场合变了，理由也会变', CX, P(1130, 815), P(74, 66), GOLD, k2, 'sans_black')


def s_p4(cv, t, t0, t1):
    m1, a1, b1, a2, b2, c2, a3, b3, c3 = M('p4', '同样是让别人', '客人看见主人', '这是礼数', '球迷看见', '会想：这是自己人', '这叫圈内', '当年的客人', '会想：这家', '这叫地位')
    if t < a1: cut(cv, t, [(t0, 'gt_b', {}), (m1, 'gt_w', dict(c0=P((0.6, 0.5), (0.5, 0.0)), z=P((1.02, 1.09), (1.0, 1.04))))], a1); low(cv, t, t0 + .2, '给别人看，也分三种', '第三种理由', te=m1 - .02); low(cv, t, m1 + .05, '别人心里，想的不一样'); return
    if t < a2: shot(cv, t, 'banquet', a1, a2, z=(1.0, 1.10)); low(cv, t, WT('p4', '他很看重我') - .1, '“他很看重我”', '主人拿出好酒', te=b1 - .05); word(cv, t, b1, '礼数', SKY); return
    if t < a3:
        deep(cv, t); a = on(t, a2, .25); q = on(t, b2 + .5, .5); n = P(6, 10); xs, dx, ys, dy, s = P((270, 270, 480, 330, 210), (400, 280, 330, 290, 190)); cl = P(3, 5); R_ = np.random.default_rng(5); CL = [(0.30, 0.36, 0.48), (0.44, 0.40, 0.34), (0.34, 0.44, 0.40), (0.42, 0.34, 0.42)]; me, he = P((1, 3), (2, 8)); title(cv, '球场里', a * (1 - q), WHITE, P(300, 176), P(66, 64)); label(cv, '“这是自己人”', CX, P(300, 176), P(80, 76), TEAL, q if q > .5 else 0, 'sans_black')
        for i in range(n): r_, c_ = divmod(i, cl); hot = i in (me, he); k = on(t, a2 + .12 * i, .3); jersey(cv, xs + c_ * dx, ys + r_ * dy, s * (1 + .08 * q * hot), (0.20, 0.62, 0.56) if hot else CL[i % 4], k * (1 if hot else 1 - .62 * q), str((i * 7 + 3) % 23 + 1), glow=q * hot)
        label(cv, '圈内认同', CX, P(1120, 800), P(110, 104), TEAL, pop(t, c2)[1], 'sans_black'); return
    r3d(cv, t, 'guests', at=am(t, [(a3, 20), (c3, 110), (t1, 200)])); say3(cv, t, a3 + .2, ['当年的菠萝'], WHITE, te=b3 - .02, y=P(None, 230)); say3(cv, t, b3 + .2, ['“这家主人', '地位不一般”'], WHITE, te=c3 - .02, y=P(None, 230)); q = pop(t, HIT['status'] - .1); big(cv, '地位信号', *P((CX, 1225), (1500, 250)), P(140, 120), q[1], GOLD, GOLDG, scale=q[0], glow=.5)


def s_p5(cv, t, t0, t1):
    m1, m2, m3, mg, mv, mw, ms = M('p5', '心理学里', '没有现成的', '人就会拿', '芒格说得', '别人有的', '人一跟', '就容易')
    if t < m1: shot(cv, t, 'crowd_gz', t0, m1); low(cv, t, t0 + .3, '人为什么这么在意地位？', size=P(74, 84)); return
    if t < mg:                                    # 尺子淡掉，只剩旁边的人可以比
        deep(cv, t); a = on(t, m1, .25); q = pop(t, HIT['compare'] - .05); big(cv, '社会比较', CX, P(330, 200), P(104, 96), q[1], GOLD, GOLDG, scale=q[0]); yb = P(1060, 730); gone = on(t, m2 + .1, .6); k = on(t, m3, .5); xs = P([300, 540, 780], [620, 960, 1300]); hs = P([270, 310, 360], [260, 320, 390]); rx = P(960, 1560); rh = P(560, 420)
        L = layer(); rect(L, rx - 34, yb - rh, rx + 34, yb, r=8); [line(L, (rx - 34, yb - rh + j * rh / 10), (rx - (4 if j % 5 else -14), yb - rh + j * rh / 10), 4) for j in range(1, 10)] if False else None; fill(cv, L, (0.80, 0.66, 0.36), a * (1 - gone)); L = layer(); [line(L, (rx - 34, yb - rh + j * rh / 10), (rx - (6 if j % 5 else -12), yb - rh + j * rh / 10), 4) for j in range(1, 10)]; fill(cv, L, INK, a * (1 - gone))
        for i, (x, h) in enumerate(zip(xs, hs)): me = i == 1; c = mix((0.50, 0.56, 0.66), GOLD if me else SKY, k * (1 if me else .8)); icon(cv, 'person', x, yb - h / 2 + h * .02, h, c, a)
        L = layer(); line(L, (xs[0] - 170, yb), (rx + 90, yb), 4); stroke_layer(cv, L, LINE, a)
        for i, s in ((0, '比他强'), (2, '不如他')): u = k; x = xs[i]; y = yb - hs[i]; path(cv, [(xs[1], yb - hs[1] - 20), ((x + xs[1]) / 2, min(y, yb - hs[1]) - P(70, 60)), (x, y - 20)], C5[i], u, u, 5, .3, dash=14) if u > .02 else None; label(cv, s, x, yb + P(64, 58), P(54, 52), WHITE, on(t, m3 + .35), 'sans_black')
        label(cv, '我', xs[1], yb + P(64, 58), P(54, 52), GOLD, a, 'sans_black'); label(cv, '没有现成的尺子', CX, P(1230, 850) if VERT else 850, P(62, 50), WHITE, fade(t, m2, m3 - .02, .3, .2), 'sans_black') if VERT else None; label(cv, '就拿别人来衡量自己', CX, 1230, 62, GOLD, on(t, m3 + .02), 'sans_black') if VERT else None; return
    if t < mv:                                    # 芒格：不是贪婪，而是嫉妒
        shot(cv, t, 'munger', mg, mv, z=(1.0, 1.03)); X, Y = P(CX, 510), P(990, 380); VERT and _shade(cv, 60, Y - 90, 1020, Y + 290, .72 * on(t, mg + .2)); a = on(t, mg + .15); q1, q2 = on(t, WT('p5', '不是贪婪') - .1, .25), pop(t, HIT['envy'] - .05)
        label(cv, '查理·芒格', X, P(284, 236), P(50, 52), GOLD, 0 if VERT else a, 'sans_black'); label(cv, '“The world is not driven by greed,', X, Y + P(150, 190), P(48, 52), (.84, .86, .90), a, 'corm_med'); label(cv, 'it’s driven by envy.”', X, Y + P(208, 252), P(48, 52), (.84, .86, .90), a, 'corm_med'); label(cv, '查理·芒格，2022 年 Daily Journal 股东会' if VERT else '2022 年，Daily Journal 股东会', X, Y + P(266, 322), 30, GOLD, a, 'sans_bold')
        d = P(215, 215); g = q2[1]; big(cv, '贪婪', X - d, Y, P(140, 150), q1 * (1 - .55 * g), WHITE, glow=0); u = ease(lin(t, HIT['envy'] - .35, HIT['envy'] - .05)); u > .01 and _bar(cv, X - d - 160, Y - 4, X - d - 160 + 320 * u, 9, PINK, 1.0); big(cv, '嫉妒', X + d, Y, P(140, 150), g, GOLD, GOLDG, scale=q2[0]); return
    if t < mw: r3d(cv, t, 'envy', at=am(t, [(mv - .1, 9), (mv + .55, 30), (mv + 1.25, 60), (mv + 1.6, 94), (mv + 2.2, 123), (mw, 138)]), dx=P(None, 0), dy=P(-84, 20)); (say3(cv, t, mv + .1, ['别人有', '自己没有']) if VERT else (big(cv, '别人有', 870, 640, 78, on(t, mv + .1), GOLD), big(cv, '自己没有', 1650, 640, 78, on(t, WT('p5', '自己没有') - .1), PINK))); return
    cut(cv, t, [(mw, 'dd_clap', {}), (ms, 'dd_turn', {})], t1); low(cv, t, mw + .1, '一跟别人比', te=ms - .02); low(cv, t, ms + .05, '就容易为别人的目光花钱', col=GOLD, size=P(74, 84))


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p6', '不在包里', '也不在酒里', '而在别人的', '别人觉得', '你拿着它', '别人要是', '也没有人会', '记住这一点')
    if t < m1: shot(cv, t, 'hall', t0, m1); low(cv, t, t0 + .3, '地位，在哪里？'); return
    if t < m3: cut(cv, t, [(m1, 'hm_ostrich', dict(gain=.72)), (m2, 'moutai_bottle', dict(z=(1.02, 1.08), gain=.72))], m3); low(cv, t, m1, '不在包里', te=m2 - .02, size=P(100, 104)); low(cv, t, m2, '也不在酒里', size=P(100, 104)); return
    if t < m8: r3d(cv, t, 'minds', at=am(t, [(m3, 20), (m4 + .6, 100), (m6, 158), (m6 + 1.9, 228), (m8, 250)]), dy=P(-84, 36)); saytop(cv, t, HIT['mind'] - .1, ['而在', '别人的心里'], te=m4 - .02); saytop(cv, t, m4 + .02, ['他们觉得了不起'] if VERT else ['他们觉得', '了不起'], WHITE, te=m5 - .02); saytop(cv, t, m5 + .02, ['你才会', '被高看一眼'], te=m6 - .02); saytop(cv, t, m6 + .02, ['别人不认得它'] if VERT else ['别人', '不认得它'], WHITE, te=m7 - .02); saytop(cv, t, m7 + .02, ['再贵', '也没人高看你'], PINK); return
    deep(cv, t); big(cv, '地位，', CX, P(620, 400), P(150, 140), on(t, m8, .25), WHITE); big(cv, '在别人的心里', CX, P(820, 590), P(132, 140), on(t, m8 + .35), GOLD, GOLDG)
