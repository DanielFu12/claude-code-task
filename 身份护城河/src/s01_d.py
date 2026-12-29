# 第 01 期分镜 · 07 水果店（g1–g5）+ 08 怎么丢（d1–d4）+ 09 带走什么（q1–q3、z1–z3）
RED2 = (0.74, 0.14, 0.12)
def notag(cv):
    """还没讲到贴标签：把礼盒标签上的「老陈」抹成空白"""
    x0, y0, x1, y1 = P((470, 1095, 665, 1180), (695, 792, 880, 888)); r_ = cv[y0:y1, x0:x1]
    if r_.size:
        k = cv2.dilate((r_.mean(2) < np.median(r_.mean(2)) * P(.74, .52)).astype(np.float32), np.ones((17, 17)))[..., None]; w = 1 - k; g = lambda x: cv2.GaussianBlur(x.astype(np.float32), (0, 0), 22, borderType=cv2.BORDER_REPLICATE)
        f_ = g(r_ * w) / (g(np.repeat(w, 3, 2)) + 1e-4); k = cv2.GaussianBlur(k, (0, 0), 3.0)[..., None]; r_ *= 1 - k; r_ += f_ * k


def gsay(cv, t, ts, lines, te=None):
    """礼盒镜头配字：竖版并成一行放在盒子下面，不压标签"""
    if VERT: say3(cv, t, ts, ''.join(lines), te=te, y=1352)
    else: say3(cv, t, ts, [x.rstrip('，') for x in lines], te=te)


def warm(cv, t): deep(cv, t, (0.085, 0.064, 0.042))


# ── 07 水果店 ──
def s_g1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('g1', '小区门口的小店', '假设有一家', '同样是十斤', '装进礼盒', '自己家里吃', '过年走亲戚'); md = WT('g1', '多花八十八元') - .1; me = WT('g1', '因为拿出去') - .1
    if t < m2: cut(cv, t, [(t0, 'city_n', {}), (m1, 'counter_w', {})], m2); low(cv, t, t0 + .25, '不光是大公司', te=m1 - .02); low(cv, t, m1 + .02, '小区门口的小店，也一样', size=P(76, 84)); return
    if t < m3: warm(cv, t); shop(cv, t, on(t, m2, .3), walkers(t, [(m2 - .8, -760, -60, 1, '', 1.1, 1, 'o'), (m2 + .3, 760, 150, 3, '', 1.6, -1, 'g')])); label(cv, '假设，有一家水果店', CX, P(330, 150), P(70, 0) or 60, WHITE, on(t, m2 + .1), 'sans_black') if VERT else None; return
    if t < me:
        warm(cv, t); a = on(t, m3, .25); XS, yb = P([285, 795], [540, 1380]), P(830, 610); k1, k2 = pop(t, HIT['b80o'] - .05), pop(t, HIT['b168'] - .05); title(cv, '同样是十斤橙子', a * (1 - on(t, m5 - .25, .2)), WHITE, P(330, 190), P(74, 74)); q = on(t, md, .4)
        pile(cv, XS[0], yb, P(330, 400), a); gbox(cv, XS[1], yb, P(400, 440), on(t, m4 - .15)); [(label(cv, s, x, yb + P(80, 78), P(56, 58), WHITE, on(t, ts), 'sans_black'), num(cv, x, yb + P(190, 185), n, '元', k[1], P(110, 116), scale=k[0])) for s, x, n, k, ts in (('散装', XS[0], '80', k1, m3 + .2), ('礼盒', XS[1], '168', k2, m4))]
        b1, b2 = fade(t, m5, m6 - .02, .3, .2), on(t, m6); label(cv, '自己家吃，买散装', CX, P(330, 190), P(74, 74), TEAL, b1, 'sans_black'); label(cv, '走亲戚，买礼盒', CX, P(330, 190), P(74, 74), GOLD, b2, 'sans_black'); label(cv, '多花 88 元', CX, P(1190, 420), P(76, 80), GOLD, q, 'sans_black') if VERT else (label(cv, '多花 88 元', 960, 440, 66, GOLD, q, 'sans_black'), garrow(cv, (850, 520), (1070, 520), q, 1.0)); return
    r3d(cv, t, 'gift', dy=P(-84, -30), at=am(t, [(me, 0), (t1, 44)])); notag(cv); gsay(cv, t, me + .05, ['送礼，', '拿得出手'])


def s_g2(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g2', '老陈在礼盒里', '又贵又好吃', '可是收礼', '送礼的人', '后来，老陈只放')
    warm(cv, t); a = on(t, t0, .25); yb, w = P(970, 660), P(660, 640); nx, xs = (CX, P(330, 190)), 1
    if t < m1: three(cv, t, a, [on(t, t0 + .2), 0, 0], title_='老陈水果', size=P(84, 80)); return
    if t < m5:
        a = on(t, m1, .25); gbox(cv, P(CX, 620), yb, w, a, kind='x', dim=.45 * on(t, m4)); X = P(CX, 1420)
        label(cv, '一种进口水果', X, P(330, 330), P(76, 72), WHITE, fade(t, m1 + .1, m3 - .02 if VERT else 1e9, .3, .2), 'sans_black'); 
        if VERT: label(cv, '又贵，又好吃', X, 1110, 72, GOLD, fade(t, m2, m3 - .02, .3, .2), 'sans_black'); big(cv, '没见过？', X, 340, 110, on(t, m3 + .1), WHITE); label(cv, '不知道它有多贵', X, 1110, 72, WHITE, fade(t, WT('g2', '不知道它') - .1, m4 - .02, .3, .2), 'sans_black'); label(cv, '这钱，白花了', X, 1110, 84, PINK, on(t, WT('g2', '白花了') - .4), 'sans_black')
        else: label(cv, '又贵，又好吃', X, 440, 66, GOLD, on(t, m2), 'sans_black'); label(cv, '收礼的人，没见过', X, 550, 66, WHITE, on(t, m3 + .1), 'sans_black'); label(cv, '这钱，白花了', X, 680, 84, PINK, on(t, WT('g2', '白花了') - .4), 'sans_black')
        return
    a = on(t, m5, .25); gbox(cv, P(CX, 620), yb, w, a, kind='m'); X = P(CX, 1420); label(cv, '只放大家都认识的', X, P(330, 420), P(80, 74), WHITE, on(t, m5 + .1), 'sans_black'); label(cv, '好水果', X, P(1120, 550), P(110, 120), GOLD, on(t, WT('g2', '好水果') - .1), 'sans_black')


def s_g3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8, m9, m10 = M('g3', '老陈的礼盒是', '隔壁超市', '每盒还便宜', '可是有两件事', '一件是', '另一件是', '收礼的人发现', '他就送新的', '几年下来', '因为送出去')
    warm(cv, t); yb = P(850, 650)
    if t < m1: three(cv, t, on(t, t0, .2), [1, on(t, t0 + .1), 0], title_='老陈水果', size=P(84, 80)); return
    if t < m4:
        a = on(t, m1, .25); x1, x2 = P((290, 790), (600, 1320)); w = P(410, 440); gbox(cv, x1, yb, w, a); k = pop(t, m2 + .2); gbox(cv, x2, yb, w, k[1]); label(cv, '老陈', x1, yb + P(84, 80), P(64, 66), WHITE, a, 'sans_black'); label(cv, '隔壁超市', x2, yb + P(84, 80), P(64, 66), WHITE, k[1], 'sans_black'); q, r_ = on(t, m1 + .2) * (1 - on(t, m2, .2)), on(t, m2 + .25); label(cv, '盒子，是批发市场买的', CX, P(330, 190), P(74, 74), WHITE, q, 'sans_black'); label(cv, '很快，用上同样的盒子', CX, P(330, 190), P(74, 74), PINK, r_, 'sans_black'); k3 = pop(t, WT('g3', '二十元') - .1); stamp(cv, '便宜 20 元', x2, yb + P(200, 180), k3[1], RED, P(56, 58)); return
    if t < m5: warm(cv, t); shop(cv, t, on(t, m4, .25), []); q = on(t, m4 + .1); label(cv, '两件事，隔壁没有学', CX, P(360, 150), P(76, 0) or 56, GOLD, q, 'sans_black') if VERT else None; return
    if t < m6: shot(cv, t, 'market2', m5, m6, off=3.0); low(cv, t, m5 + .1, '一个一个，自己挑', '第一件'); return
    if t < m7: a = on(t, m6, .25); X, Y = P((CX, 700), (720, 480)); ltag(cv, X, Y, P(820, 760), a, .25, tel=on(t, WT('g3', '写着店名') + .3)); label(cv, '贴一张标签', P(CX, 1500), P(330, 480), P(80, 76), GOLD, a, 'sans_black'); return
    if t < m9:
        a = on(t, m7, .2)
        if t < m8: shot(cv, t, 'phone_boy' if False else 'ph_woman', m7, m8); low(cv, t, m7 + .05, '发现有坏的，打个电话'); return
        shot(cv, t, 'parcel_woman', m8, m9); low(cv, t, m8 + .05, '他就送新的上门', col=GOLD); return
    r3d(cv, t, 'gift', dy=P(-84, -30), at=am(t, [(m9, 0), (HIT['lab_on'] - .1, 46), (HIT['lab_on'] + .8, 90), (t1, 178)])); gsay(cv, t, HIT['more20'] - .1, ['宁愿', '多花 20 元'], te=m10 - .02); gsay(cv, t, m10 + .05, ['送老陈的，', '错不了'])


def s_g4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('g4', '有人想花钱', '贴到别家', '老陈没有答应', '因为别家', '这张标签'); m4 += .6; warm(cv, t)
    if t < m1: three(cv, t, on(t, t0, .2), [1, 1, on(t, t0 + .2)], title_='老陈水果', size=P(84, 80)); return
    if t < m4:
        a = on(t, m1, .25); q = ease(lin(t, m2, m2 + .9)); b = ease(lin(t, HIT['no'] - .05, HIT['no'] + .45)); x2, yb, w = P(CX, 1330), P(1150, 730), P(480, 500); xa, ya = P((CX, 480), (520, 420)); gbox(cv, x2, yb, w, on(t, m2 - .2), col=(0.30, 0.36, 0.48), kind='o'); lx, ly = xa + (x2 - xa) * .62 * q * (1 - b), ya + (yb - w * .5 - ya) * .62 * q * (1 - b)
        for j in (2, 1): ltag(cv, xa + j * 16, ya - j * 16, P(420, 430), a, dim=.25 * j, txt=0)
        ltag(cv, lx, ly, P(420, 430), a, .2 * b); label(cv, '有人想买他的标签', *P((CX, 268), (CX, 172)), P(62, 64), WHITE, a * (1 - on(t, m2, .2)), 'sans_black'); label(cv, '贴到别家的礼盒上', *P((CX, 268), (CX, 172)), P(62, 64), WHITE, on(t, m2 + .2) * (1 - on(t, m3, .2)), 'sans_black'); label(cv, '老陈没有答应', *P((CX, 268), (CX, 172)), P(66, 68), GOLD, on(t, m3 + .2), 'sans_black'); k = pop(t, HIT['no'] - .05); stamp(cv, '不卖', x2, yb - w * .3, k[1], RED, P(84, 84)); return
    if t < m5: a = on(t, m4, .2); gbox(cv, P(CX, 620), P(900, 660), P(620, 620), a, col=(0.30, 0.36, 0.48), kind='o', lab=1, dim=.35 * on(t, WT('g4', '丢的是') - .1)); label(cv, '别家的水果，坏了', P(CX, 1420), P(330, 420), P(74, 66), WHITE, a, 'sans_black'); label(cv, '丢的是老陈的名声', P(CX, 1420), P(1070, 550), P(80, 70), PINK, on(t, WT('g4', '丢的是') - .1), 'sans_black'); return
    a = on(t, m5, .25); X, Y = P((CX, 640), (720, 480)); k = pop(t, HIT['b20l'] - .05); ltag(cv, X, Y, P(780, 740), a, .2 + .8 * k[1]); label(cv, '没有到处乱贴', P(CX, 1500), P(330, 380), P(76, 74), WHITE, on(t, m5 + .2), 'sans_black'); label(cv, '一直值', P(CX, 1500), P(980, 520), P(60, 60), WHITE, k[1], 'sans_black'); num(cv, P(CX, 1500), P(1130, 660), '20', '元', k[1], P(150, 150), scale=k[0])


def s_g5(cv, t, t0, t1):
    m1, m2, m3 = M('g5', '盒子谁都', '客人愿意多付', '知道他的水果')
    if t < m1: warm(cv, t); shop(cv, t, on(t, t0, .25), walkers(t, [(t0 - 1.2, 760, 120, 5, '', 1.6, 1, 'g'), (t0 - .2, -760, -120, 2, '', 3.0, 0, 'g')])); label(cv, '店虽然小，道理一样', CX, P(360, 0) or 100, P(74, 40), WHITE, on(t, t0 + .2), 'sans_black') if VERT else None; return
    if t < m2: warm(cv, t); a = on(t, m1, .2); w = P(300, 380); [gbox(cv, x, y, w, on(t, m1 + .12 * i), dim=.25) for i, (x, y) in enumerate(P([(290, 640), (790, 640), (290, 1010), (790, 1010)], [(420, 620), (960, 620), (1500, 620)]))]; label(cv, '盒子，谁都买得到', CX, P(1180, 780), P(76, 80), WHITE, a, 'sans_black'); return
    r3d(cv, t, 'gift', dy=P(-84, -30), at=am(t, [(m2, 40), (m2 + 1.2, 92), (t1, 170)])); gsay(cv, t, HIT['trust'] - .1, ['多付的钱，', '买的是信得过'])


# ── 08 怎么丢 ──
def s_d1(cv, t, t0, t1):
    m1, m2, m3 = M('d1', '常见的原因', '第一个是', '二零二五年的茅台')
    if t < m1: shot(cv, t, 'hm_1923', t0, m1, z=(1.05, 1.0), gain=.62, c0=(.5, .45)); low(cv, t, t0 + .3, '建起来，要很多年', te=WT('d1', '丢掉却') - .12); low(cv, t, WT('d1', '丢掉却') - .05, '丢掉，可能很快', col=PINK); return
    if t < m2:
        deep(cv, t); a = on(t, m1, .2); title(cv, '三种常见的丢法', a, WHITE, P(330, 190), P(74, 74))
        for i in range(3): k = pop(t, m1 + .1 + .15 * i); x, y = P((CX, 560 + 230 * i), (500 + 460 * i, 520)); L = layer(); circle(L, (x, y), P(84, 110) * k[0], fill=True); fill(cv, L, mix(PINK, INK, .70), k[1]); label(cv, str(i + 1), x, y - 2, P(92, 120), PINK, k[1], 'sans_black')
        return
    r3d(cv, t, 'leave', at=am(t, [(m2, 6), (m2 + .4, 24), (t1, 176)])); (say3(cv, t, m2 + .1, ['场合变少了'], PINK, m3 - .02), say3(cv, t, m3 + .05, ['2025 年的茅台', '场合变少了'], PINK)) if VERT else say(cv, t, m2 + .1, ['第一种：场合变少了'], PINK, top=True)


def nametag(cv, x, y, w, a, dim=0.0):
    """皮尔·卡丹的授权标签（自绘文字，不用商标图形）"""
    if a <= .003: return
    h = w * .34; g = 1 - .72 * dim; box(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, (0.97, 0.95, 0.90), a * (1 - .45 * dim), 10); ink(cv, '皮尔·卡丹', x, y, int(w * .155), a * (1 - .78 * dim), (0.10, 0.12, 0.20), 'c', 'sans_black')
def goods(cv, k, x, y, s, a):
    """床单、平底锅、毛巾、打火机、钟、领带……（自绘小图）"""
    if a <= .003: return
    c = [(0.44, 0.55, 0.72), (0.30, 0.32, 0.37), (0.80, 0.52, 0.44), (0.56, 0.66, 0.54), (0.72, 0.60, 0.40), (0.52, 0.42, 0.62)][k % 6]
    if k == 0: box(cv, x - s * .5, y - s * .30, x + s * .5, y + s * .34, c, a, s * .05); box(cv, x - s * .44, y - s * .40, x - s * .04, y - s * .18, (0.90, 0.91, 0.94), a, s * .06); box(cv, x + s * .04, y - s * .40, x + s * .44, y - s * .18, (0.90, 0.91, 0.94), a, s * .06); box(cv, x - s * .5, y - s * .10, x + s * .5, y - s * .05, mix(c, WHITE, .4), a, 2)
    elif k == 1:
        box(cv, x + s * .22, y - s * .045, x + s * .66, y + s * .045, (0.20, 0.21, 0.25), a, s * .04)
        for r_, cc in ((.36, c), (.30, mix(c, (0, 0, 0), .35))): L = layer(); circle(L, (x - s * .10, y), s * r_, fill=True); fill(cv, L, cc, a)
    elif k == 2: [box(cv, x - s * .38, y - s * .30 + j * s * .22, x + s * .38, y - s * .11 + j * s * .22, mix(c, WHITE, .16 * j), a, s * .05) for j in range(3)]
    elif k == 3: L = layer(); circle(L, (x, y), s * .36, fill=True); fill(cv, L, c, a); L = layer(); circle(L, (x, y), s * .29, fill=True); fill(cv, L, (0.95, 0.95, 0.93), a); L = layer(); line(L, (x, y), (x, y - s * .2), 7); line(L, (x, y), (x + s * .13, y + s * .06), 7); fill(cv, L, INK, a)
    elif k == 4: poly_(cv, [(x - s * .11, y - s * .40), (x + s * .11, y - s * .40), (x + s * .06, y - s * .26), (x - s * .06, y - s * .26)], c, a); poly_(cv, [(x - s * .06, y - s * .25), (x + s * .06, y - s * .25), (x + s * .15, y + s * .26), (x, y + s * .42), (x - s * .15, y + s * .26)], c, a)
    else: box(cv, x - s * .20, y - s * .20, x + s * .20, y + s * .38, c, a, s * .05); box(cv, x - s * .10, y - s * .38, x + s * .10, y - s * .20, (0.80, 0.78, 0.70), a, s * .03)
def poly_(cv, p, c, a): L = layer(); cv2.fillPoly(L, [np.int32(np.round(p))], 1.0, cv2.LINE_AA); fill(cv, L, c, a)
def s_d2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('d2', '法国设计师', '最多的时候', '床单上有', '平底锅上', '每多一份', '可是，这个名字', '也就很难')
    if t < m1: shot(cv, t, 'sh_in1', t0, m1); low(cv, t, t0 + .2, '第二种：名字用得太滥'); return
    if t < m2:
        shot(cv, t, 'cut_cloth', m1, m2, off=0.5); low(cv, t, m1 + .1, '皮尔·卡丹', '法国设计师', col=GOLD, te=WT('d2', '授权给') - .12, size=P(104, 110)); low(cv, t, WT('d2', '授权给') - .05, '名字，授权给很多厂家'); return
    deep(cv, t); a = on(t, m2, .25)
    if t < m3: k = pop(t, HIT['b800'] - .05); label(cv, '授权，最多的时候', CX, P(560, 360), P(66, 68), WHITE, a, 'sans_black'); num(cv, CX, P(760, 540), '800', '份左右', k[1], P(230, 230), scale=k[0]); return
    if t < m6:
        N = P(6, 6); xs, dx, ys, dy, s = P((300, 480, 480, 290, 300), (420, 540, 322, 262, 245)); cl = P(2, 3); TS = [m3, m4, m5 + .1, m5 + .35, m5 + .6, m5 + .85]; title(cv, '他的名字，到处都有', on(t, m3), WHITE, P(300, 170), P(66, 62))
        for i in range(N): r_, c = divmod(i, cl); x, y = xs + c * dx, ys + r_ * dy; q = pop(t, TS[i]); goods(cv, i, x, y, s, q[1]); nametag(cv, x, y + s * P(.40, .42), P(250, 230), on(t, TS[i] + .25))
        k = on(t, m5 + .2); label(cv, '每多一份，多一笔收入', CX, P(1290, 806), P(56, 56), GOLD, k, 'sans_black'); return
    q = on(t, m6 + .1, 1.2); q2 = lin(t, m6, m6 + 2.2); cl, rw = P((4, 9), (7, 6)); W0, H0 = P((254, 100), (262, 118)); X0, Y0_ = CX - (cl - 1) * W0 / 2, P(320, 200)
    for i in range(cl * rw): r_, c = divmod(i, cl); a_ = on(t, m6 + .03 * i, .2); tx, ty = X0 + c * W0, Y0_ + r_ * H0; a_ *= 1 - on(t, m7 - .2, .28) * (P(500, 380) < ty < P(960, 690) and abs(tx - CX) < P(900, 470)); nametag(cv, tx, ty, P(236, 240), a_, dim=clamp(q2 * 1.1 - .15))
    q = on(t, m7 + .1); label(cv, '到处都是', CX, P(650, 470), P(92, 92), WHITE, q, 'sans_black'); label(cv, '就不特别了', CX, P(800, 600), P(104, 104), PINK, q, 'sans_black')


def s_d3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('d3', '皮草曾经', '后来，越来越多', '不应该为了', '古驰等', '美国农业部', '从二零一一年', '原因当然', '但是穿皮草'); mv = WT('d3', '到二零二四年') - .05; mn = HIT['nine'] - .5
    if t < m2: cut(cv, t, [(t0, 'fh_fur2', dict(c0=P((.42, .4), (.5, .10)))), (m1, 'fh_fur', dict(c0=P((.86, .4), (.5, .14))))], m2); low(cv, t, t0 + .2, '第三种：看法变了', te=m1 - .02); low(cv, t, m1 + .02, '皮草，曾经象征富贵'); return
    if t < m4: cut(cv, t, [(m2, 'crowd_gz', dict(off=6.0)), (m3, 'glasses', {})], m4); low(cv, t, m2 + .05, '越来越多的人觉得', te=m3 - .02); low(cv, t, m3 + .05, '不该为衣服伤害动物'); return
    if t < m5: shot(cv, t, 'dp_in2', m4, m5); low(cv, t, m4 + .05, '古驰等品牌，不再用皮草', size=P(74, 84)); return
    if t < mv: docs(cv, t, 'mink11', m5, mv, m5 + .5, ['美国水貂皮，2011 年', '产值约 2.9 亿美元'], m5 + 1.0, w=P(.98, .96), cap='美国农业部，《水貂》年报'); return
    if t < mn: docs(cv, t, 'mink24', mv, mn, mv + .1, ['到 2024 年', '只剩约 2800 万美元'], mv + .35, w=P(.98, .96), cap='美国农业部，《水貂》年报'); return
    if t < m7 + .0:
        deep(cv, t); a = on(t, mn, .15); yb = P(1040, 740); x1, x2 = P((320, 760), (700, 1220)); w = P(230, 260); h1, h2 = P(560, 430), P(54, 42); title(cv, '美国水貂皮产值', a, WHITE, P(300, 178), P(66, 66)); k = pop(t, HIT['nine'] - .05)
        for x, h, n, s, c in ((x1, h1, '2.9 亿', '2011 年', GOLD), (x2, h2, '0.28 亿', '2024 年', PINK)): box(cv, x - w / 2, yb - h, x + w / 2, yb, mix(c, INK, .15), a, 12); label(cv, s, x, yb + P(60, 56), P(52, 52), WHITE, a, 'sans_black'); label(cv, n, x, yb - h - P(48, 46), P(56, 56), c, a, 'sans_black')
        big(cv, '−90%', x2 + P(0, 20), P(720, 470), P(150, 150), k[1], RED, scale=k[0]); source(cv, '单位：美元；美国农业部《水貂》年报', a); return
    if t < m8: shot(cv, t, 'fh_fur', m7, m8, off=6.0, c0=P(None, (.5, .14))); low(cv, t, m7 + .02, '原因，不止这一个'); return
    shot(cv, t, 'fh_fur2', m8, t1, off=8.0, gain=1 - .55 * ease(lin(t, m8 + .6, m8 + 2.0)), c0=P((.42, .4), (.5, .10))); low(cv, t, m8 + .5, '不那么让人羡慕了', col=PINK)


def s_d4(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('d4', '东西本身不一定', '变的是别人', '身份护城河建在', '所以公司', '还得一直')
    if t < m3: r3d(cv, t, 'mood', at=am(t, [(t0, 0), (m1, 40), (m2, 50), (m2 + 1.5, 95), (m3, 110)])); say3(cv, t, m1 + .1, ['东西', '不一定变差了'], WHITE, m2 - .02); say3(cv, t, m2 + .02, ['变的是', '别人怎么看它']); return
    if t < m4: deep(cv, t); a = on(t, m3, .2); label(cv, '身份护城河', CX, P(640, 400), P(110, 120), WHITE, a, 'sans_black'); label(cv, '建在别人的看法上', CX, P(810, 560), P(96, 104), GOLD, on(t, WT('d4', '别人的看法上') - .1), 'sans_black'); return
    if t < m5: shot(cv, t, 'sew', m4, m5); low(cv, t, m4 + .05, '光把东西做好，还不够'); return
    r3d(cv, t, 'mood', at=am(t, [(m5, 104), (m5 + 1.8, 182), (t1, 205)])); say3(cv, t, m5 + .1, ['还得一直', '守住名声'])


# ── 09 带走什么 ──
PAPERC = np.array([0.90, 0.885, 0.84], np.float32); PEN = (0.13, 0.16, 0.24); OCH = (0.72, 0.42, 0.10)
@functools.lru_cache(1)
def _paper():
    n = cv2.GaussianBlur(np.random.default_rng(4).standard_normal((H, W)).astype(np.float32), (0, 0), 1.2); n /= n.std(); b = cv2.resize(cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H // 16, W // 16)).astype(np.float32), (0, 0), 8), (W, H)); b /= b.std(); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - .22 * (((xx - W / 2) / W) ** 2 + ((yy - H * .42) / H) ** 2) * 2; return (PAPERC * (v + .010 * n + .012 * b)[..., None]).astype(np.float32)
PX0, PY0, PX1, PY1 = P((40, 250, 1040, 1300), (250, 130, 1670, 905))
def paper(cv, t, a=1.0): deep(cv, t); m = _rmask(PX1 - PX0, PY1 - PY0, 14)[..., None] * a; reg = cv[PY0:PY1, PX0:PX1]; reg *= 1 - m; reg += _paper()[PY0:PY1, PX0:PX1] * m
STEPS = (('关灯', '没人知道，还愿意付吗？'), ('认得出吗？', '在意的人，一眼认得出吗？'), ('仿得了吗？', '货源足了，价格守得住吗？'), ('会稀释吗？', '人多了，老客人还在吗？'))
def steps(cv, t, tss, a=1.0, hot=-1):
    """纸上四步：标题一笔一笔写出来，说明小一号"""
    paper(cv, t, a); y0, g = P(400, 238), P(228, 172)
    for i, ((s, s2), ts) in enumerate(zip(STEPS, tss)):
        k = on(t, ts, .3); x, y = P(120, 420), y0 + i * g
        if k <= .003: continue
        L = layer(); circle(L, (x, y), P(46, 46), fill=True); fill(cv, L, OCH, a * k); label(cv, str(i + 1), x, y - 1, 56, (1, 1, 1), a * k, 'sans_black', shadow=0); label(cv, s, x + P(66, 66), y - P(30, 0), P(80, 78), PEN, a * k, 'sans_black', 'l', shadow=0); q = on(t, ts + .5); label(cv, s2, *P((x + 66, y + 52), (x + 560, y + 4)), P(48, 46), (0.40, 0.42, 0.48), a * q, 'sans_bold', 'l', shadow=0)


def s_q1(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('q1', '怎么判断', '可以分四步', '第一步，关灯', '客人还愿意', '如果不愿意'); of_, on_ = HIT['off_q1'], HIT['on_q1']
    if t < m2: cut(cv, t, [(t0, 'esc', dict(off=2.3)), (m1, 'think', {})], m2); low(cv, t, t0 + .3, '它，比同行卖得贵', '以后，看到一家公司', te=m1 - .02); low(cv, t, m1 + .02, '有没有身份护城河？'); return
    if t < m3: steps(cv, t, [m2 + .1 + .22 * i for i in range(4)], on(t, m2, .2)); return
    r3d(cv, t, 'offbag', at=am(t, [(m3, 30), (of_, 73), (of_ + .24, 82), (on_, 161), (on_ + .35, 172), (t1, 205)])); X, Y = P((CX, 1210), (1470, 420)); k = pop(t, HIT['gate_q1'] - .1); label(cv, '第一步：关灯', X, Y, P(88, 76), GOLD, k[1] * (1 - on(t, of_, .15)), 'sans_black'); say3(cv, t, m4 + .05, ['还愿意', '付这么多钱吗？'], WHITE, m5 - .02); say3(cv, t, on_ + .1, ['少付的那部分', '就是身份值的钱'])


def s_q2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('q2', '客人在意', '第三步', '等到货源', '第四步', '用的人多了', '老客人')
    if t < m2:
        if t < m1 + .2: steps(cv, t, [-9, t0 + .1, 1e9, 1e9]); return
        shot(cv, t, 'ip17a' if has('ip17a') else 'iphone_orange', m1 + .2, m2); low(cv, t, m1 + .3, '在意的人，一眼认得出？', '第二步'); return
    if t < m4:
        if t < m3: steps(cv, t, [-9, -9, m2 + .05, 1e9]); return
        shot(cv, t, 'queue1', m3, m4, off=3.0); low(cv, t, m3 + .05, '货源足了，价格守得住？', '第三步'); return
    if t < m5: steps(cv, t, [-9, -9, -9, m4 + .05]); return
    if t < m6 + 1.0: shot(cv, t, 'sams_sz', m5, m6 + 1.0); low(cv, t, m5 + .05, '老客人，还在不在？', '第四步'); return
    steps(cv, t, [-9] * 4)          # 四步放全，留给观众截图


def s_q3(cv, t, t0, t1):
    m1, m2 = M('q3', '产品值得客人', '不代表股票'); 
    if t < m1: shot(cv, t, 'news_paper', t0, m1, off=2.0); low(cv, t, t0 + .2, '四步都过了，先别急着买'); return
    deep(cv, t); neq(cv, t, '产品值得', '股票值得', m1 + .1, HIT['stock'] - .1, HIT['stock'] + .15)


def s_z1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('z1', '为什么菠萝成了', '因为菠萝谁都', '而爱马仕的', '它自己也没有')
    if t < m1: shot(cv, t, 'charles2', t0, m1, z=(1.10, 1.05)); low(cv, t, t0 + .2, '回到开头的问题'); return
    if t < m2:
        r3d(cv, t, 'pair', at=am(t, [(m1, 88), (m1 + .5, 100), (m2, 170)])); mb = WT('z1', '爱马仕却') - .1; a1, a2 = on(t, m1 + .3), on(t, mb + .1)
        if VERT: label(cv, '菠萝：普通了', 275, 1190, 56, WHITE, a1, 'sans_black'); label(cv, '爱马仕：还贵', 805, 1190, 56, GOLD, a2, 'sans_black')
        else: label(cv, '菠萝：普通了', 560, 205, 64, WHITE, a1, 'sans_black'); label(cv, '爱马仕：还是贵', 1360, 205, 64, GOLD, a2, 'sans_black')
        return
    if t < m3: r3d(cv, t, 'flood', at=am(t, [(m2, 10), (m3, 165)]), snap=True, clr=P((200, 300), (252, 350, on(t, m2)))); S3D(cv, t, m2 + .2, ['谁都能运来卖', '就不稀奇了'], PINK); return
    if t < m4: cut(cv, t, [(m3, 'sew', dict(off=4.0)), (WT('z1', '别人很难学走') - .1, 'hm_ny', {})], m4); low(cv, t, m3 + .05, '手艺、名声，很难学走'); return
    r3d(cv, t, 'offbag', at=am(t, [(m4, 0), (t1, 60)])); say3(cv, t, HIT['keep'] - .1, ['它自己', '也没有滥用'])


def s_z2(cv, t, t0, t1):
    m1, m2, m3 = M('z2', '它们靠的是', '那么，便宜', '下一期')
    if t < m2: cut(cv, t, [(t0, 'px_belt', {}), (m1, 'mk_two', dict(off=3.0))], m2); low(cv, t, t0 + .2, '也有一些，正好相反', te=m1 - .02); low(cv, t, m1 + .02, '让客人少花钱', col=TEAL); return
    if t < m3: deep(cv, t); big(cv, '便宜，', CX, P(650, 420), P(150, 140), on(t, m2, .25), WHITE); big(cv, '算不算护城河？', CX, P(850, 610), P(132, 140), on(t, WT('z2', '算不算') - .1), GOLD, GOLDG); return
    shot(cv, t, 'sh_cart', m3, t1); low(cv, t, m3 + .05, '便宜 ≠ 护城河', '下一期 · 第 02 期', col=GOLD)


def s_z3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('z3', '下次想为', '如果没有人知道', '我还愿意', '如果愿意', '如果不愿意', '两种都没有错', '自己买的是哪一种'); of_ = HIT['off_z3']
    r3d(cv, t, 'final', at=am(t, [(t0, 0), (of_ - 1.7, 98), (of_, 149), (of_ + .3, 158), (HIT['logo'] + .5, 296)]), dx=P(None, -440)); S = lambda ts, l, c=GOLD, te=None: say3(cv, t, ts, l, c, te)
    S(t0 + .3, ['最后，请你也做', '一次关灯测试'], GOLD, m1 - .02); S(m1 + .1, ['先问问自己'], WHITE, m2 - .02); S(m3, ['没有人知道', '我还愿意多付吗？'], WHITE, m4 - .02); S(m4 + .05, ['愿意：', '你买的是东西本身'], TEAL, m5 - .02); S(m5 + .05, ['不愿意：', '你买的是别人的目光'], GOLD, m6 - .02); S(m6 + .1, ['两种都没有错'], WHITE, WT('z3', '心里最好清楚') - .2); S(WT('z3', '心里最好清楚') - .1, ['心里清楚', '自己买的是哪一种'], GOLD)
