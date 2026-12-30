# 第 01 期分镜 · 01 菠萝（o1–o6）+ 片名 + 02 多付的钱（p1–p8）
NX, NY, NS = P(56, 96), P(1186, 744), P(150, 160)          # 实拍上左下大数字的位置
SAYY = 1172
def say3(cv, t, ts, lines, col=GOLD, te=None, size=None, y=None):
    """灯下三维画面配字：竖版放在东西下面的暗处，横版放右侧"""
    n = 1 if isinstance(lines, str) else len(lines); say(cv, t, ts, lines, col, te, size or P(78, 72), (y or SAYY + (50 if n == 1 else 0)) if VERT else (y or 430))


# ── 小图：菠萝、马车 ──
@functools.lru_cache(16)
def _pine2(s, dim):
    """菠萝小图（返回 rgb、alpha）；s 为总高"""
    q = 4; h = int(s * q); w = int(s * .62 * q); im = np.zeros((h, w, 3), np.float32); m = np.zeros((h, w), np.float32); cx = w / 2; by = h * .66; rx, ry = w * .40, h * .32
    for ring, (n, L_, wd, c) in enumerate(((7, .40, .075, (0.16, 0.36, 0.20)), (6, .34, .080, (0.24, 0.50, 0.27)), (5, .25, .078, (0.36, 0.63, 0.35)))):
        for j in range(n):
            an = math.radians(-90 + (j - (n - 1) / 2) * (30 - ring * 5)); tip = (cx + math.cos(an) * h * L_ * (.62 + .2 * abs(math.cos(an))), by - ry * .86 + math.sin(an) * h * L_); bs = (cx + math.cos(an) * w * .09, by - ry * .84); nx, ny = -math.sin(an) * w * wd, math.cos(an) * w * wd
            mid = ((bs[0] + tip[0]) / 2, (bs[1] + tip[1]) / 2); pts = np.int32([[bs[0] - nx, bs[1] - ny], [mid[0] - nx * .9, mid[1] - ny * .9], tip, [mid[0] + nx * .9, mid[1] + ny * .9], [bs[0] + nx, bs[1] + ny]]); g = 0.86 + 0.28 * ((j * 7 + ring) % 3) / 2; cv2.fillPoly(im, [pts], tuple(v * g for v in c), cv2.LINE_AA); cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA)
    B = np.zeros((h, w), np.float32); cv2.ellipse(B, (int(cx), int(by)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1, cv2.LINE_AA); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (xx - cx) / rx, (yy - by) / ry; z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1)); d = w * .105
    a1, a2 = (xx - cx) / np.maximum(.35, .55 + .45 * z) * .86 + (yy - by) * .62, -(xx - cx) / np.maximum(.35, .55 + .45 * z) * .86 + (yy - by) * .62; g = np.minimum(np.abs((a1 / d) % 1 - .5), np.abs((a2 / d) % 1 - .5)); cell = np.clip((.5 - np.maximum(np.abs((a1 / d) % 1 - .5), np.abs((a2 / d) % 1 - .5))) * 7, 0, 1)
    lit = np.clip(.42 + .50 * z - .30 * u - .26 * v, .18, 1.15); col = np.asarray((0.93, 0.62, 0.20), np.float32) * (0.55 + 0.45 * cell[..., None]) * lit[..., None]; eye = np.exp(-(((a1 / d) % 1 - .5) ** 2 + ((a2 / d) % 1 - .5) ** 2) * 60)[..., None]; col = col * (1 - .45 * eye) + np.asarray((0.50, 0.38, 0.14), np.float32) * .45 * eye
    im = im * (1 - B[..., None]) + col * B[..., None]; m = np.maximum(m, B); W2, H2 = max(2, w // q), max(2, h // q); im = cv2.resize(im, (W2, H2), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (W2, H2), interpolation=cv2.INTER_AREA); return im * (1 - .66 * dim), m
def pine2(cv, x, y, s, a=1.0, dim=0.0):
    if a > .003: im, m = _pine2(int(s), round(dim, 1)); blit(cv, im, m, x, y, 'c', a)


@functools.lru_cache(4)
def _coach(s):
    """十八世纪四轮马车侧影（自绘）；s 为总宽"""
    q = 3; w = int(s * q); h = int(s * .66 * q); im = np.zeros((h, w, 3), np.float32); m = np.zeros((h, w), np.float32); U = w / 1000.0
    def pol(p, c): p = np.int32([[x * U, y * U] for x, y in p]); cv2.fillPoly(im, [p], c, cv2.LINE_AA); cv2.fillPoly(m, [p], 1.0, cv2.LINE_AA)
    def ln(p, c, k): p = np.int32([[x * U, y * U] for x, y in p]); cv2.polylines(im, [p], False, c, max(1, int(k * U)), cv2.LINE_AA); cv2.polylines(m, [p], False, 1.0, max(1, int(k * U)), cv2.LINE_AA)
    def cir(x, y, r, c, k): cv2.circle(im, (int(x * U), int(y * U)), int(r * U), c, max(1, int(k * U)) if k > 0 else -1, cv2.LINE_AA); cv2.circle(m, (int(x * U), int(y * U)), int(r * U), 1.0, max(1, int(k * U)) if k > 0 else -1, cv2.LINE_AA)
    G, D, R_ = (0.93, 0.72, 0.36), (0.20, 0.13, 0.10), (0.52, 0.13, 0.12); BZ = lambda a, b, c: bez(a, b, c, 24)
    ln(BZ((90, 400), (500, 520), (900, 400)), D, 22); ln(BZ((90, 400), (500, 520), (900, 400)), (0.42, 0.28, 0.18), 10)                      # 车架
    ln([(150, 470), (110, 330), (150, 200)], (0.42, 0.28, 0.18), 14); ln([(850, 470), (890, 330), (850, 260)], (0.42, 0.28, 0.18), 14)      # 弹簧臂
    body = [(270, 110)] + BZ((270, 110), (520, 60), (730, 110)) + BZ((730, 110), (770, 300), (690, 360)) + BZ((690, 360), (500, 440), (340, 360)) + BZ((340, 360), (250, 300), (270, 110)); pol(body, R_); ln(body, G, 9)
    pol([(420, 140), (590, 140), (590, 262), (420, 262)], (0.98, 0.84, 0.55)); ln([(420, 140), (590, 140), (590, 262), (420, 262), (420, 140)], G, 8); ln([(505, 140), (505, 262)], G, 5); ln([(420, 290), (590, 290), (580, 380), (430, 380), (420, 290)], G, 6); [pol(p, (0.92, 0.80, 0.55)) for p in ([(305, 150), (385, 145), (385, 262), (318, 262)], [(625, 145), (708, 150), (700, 262), (625, 262)])]
    pol(BZ((240, 112), (520, 36), (760, 112)) + [(760, 128), (240, 128)], D); ln(BZ((240, 112), (520, 36), (760, 112)), G, 8); pol([(800, 250), (930, 240), (940, 275), (810, 290)], R_); ln([(850, 290), (860, 400)], (0.42, 0.28, 0.18), 12); ln([(150, 205), (270, 230)], G, 7); cir(292, 205, 0, G, 0); [pol([(x - 13, 168), (x + 13, 168), (x + 17, 212), (x - 17, 212)], (1.0, 0.86, 0.50)) for x in (246, 778)]
    for x, y, r in ((235, 480, 158), (800, 515, 124)):
        cir(x, y, r, (0.10, 0.08, 0.07), 22); cir(x, y, r - 9, G, 7); [ln([(x + 26 * math.cos(k * math.pi / 6), y + 26 * math.sin(k * math.pi / 6)), (x + (r - 12) * math.cos(k * math.pi / 6), y + (r - 12) * math.sin(k * math.pi / 6))], (0.62, 0.42, 0.22), 11) for k in range(12)]; cir(x, y, 30, (0.42, 0.28, 0.18), 0); cir(x, y, 14, G, 0)
    s_ = (int(s), int(s * .66)); return cv2.resize(im, s_, interpolation=cv2.INTER_AREA), cv2.resize(m, s_, interpolation=cv2.INTER_AREA)
def coach(cv, x, y, s, a=1.0):
    if a > .003: im, m = _coach(int(s)); blit(cv, im, m, x, y, 'c', a)


def glowlamp(cv, x, y, w, h, on_, a=1.0):
    """二维的“一盏灯”：顶上一点光 + 一束锥光 + 桌面光斑；on_ 是亮度"""
    if on_ * a <= .003: return
    X0, X1, Y0_, Y1_ = int(max(0, x - w * 1.8)), int(min(W, x + w * 1.8)), int(max(0, y - 30)), int(min(H, y + h + w * .6)); yy, xx = np.mgrid[Y0_:Y1_, X0:X1].astype(np.float32); u = np.clip((yy - y) / h, 0, 1.0); half = w * (.10 + .74 * u); c = np.exp(-((xx - x) / half) ** 2 * 2.2) * np.clip((yy - y) / (h * .10), 0, 1) * (.72 - .30 * u) * np.clip((y + h * 1.02 - yy) / (h * .16), 0, 1)
    p = np.exp(-(((xx - x) / (w * .78)) ** 2 + ((yy - y - h) / (w * .20)) ** 2) * 1.6) * .8; cv[Y0_:Y1_, X0:X1] += ((c * .36 + p * .42) * on_ * a)[..., None] * np.asarray((1.0, 0.76, 0.42), np.float32)


# ── 01 菠萝 ──
def s_o1(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o1', '有些人家', '摆在餐桌', '客人只能看', '因为宴会')
    if t < m1: r3d(cv, t, 'table', at=am(t, [(0, 0), (m1, 105)])); say3(cv, t, 0.45, ['十八世纪的英国', '菠萝可以租'], te=m1 - .02, y=P(None, 230), size=P(92, 78)); return
    if t < m2: shot(cv, t, 'gt_a', m1, m2, gain=.92); low(cv, t, m1 + .08, '请客前，先租一个菠萝'); return
    if t < m4: r3d(cv, t, 'guests', at=am(t, [(m2, 6), (m3, 50), (m4, 150)])); say3(cv, t, m2 + .3, ['摆在餐桌正中间'], WHITE, te=m3 - .02, y=P(None, 230)); say3(cv, t, m3 + .05, ['只能看', '不能吃'], y=P(None, 230)); return
    r3d(cv, t, 'table', at=am(t, [(m4, 232), (m4 + .35, 262), (t1, 352)])); say3(cv, t, m4 + .1, ['宴会结束', '还得还回去'], y=P(None, 230))


def s_o2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = M('o2', '因为在当时', '英国天气冷', '日夜烧火', '等上三四年', '一位研究', '差不多够买')
    if t < m1: shot(cv, t, 'charles2', t0, m1, z=(1.05, 1.10), c0=P((.52, .60), (.5, .62))); low(cv, t, t0 + .2, '一个水果，凭什么要租？', size=P(74, 84)); return
    if t < m2: shot(cv, t, 'charles2b', m1, m2, z=(1.08, 1.0), c0=P((.5, .40), (.5, .52))); low(cv, t, m1 + .05, '太贵了', '园丁向国王献上菠萝', col=GOLD, size=P(110, 110)); return
    if t < m3: cut(cv, t, [(m2, 'snowrd', {}), (WT('o2', '得专门盖') - .1, 'dunm', dict(z=(1.0, 1.08), c0=P((.5, .42), (.5, .34))))], m3); low(cv, t, m2 + .05, '英国天气冷', te=WT('o2', '得专门盖') - .12); low(cv, t, WT('o2', '得专门盖') - .05, '得专门盖一间温室', '邓莫尔菠萝屋 · 苏格兰'); return
    if t < m4: shot(cv, t, 'stoke', m3, m4, c0=P((.62, .5), (.5, .5))); low(cv, t, m3 + .05, '日夜烧火保温'); return
    if t < m5: shot(cv, t, 'dunm2', m4, m5, z=(1.04, 1.14)); q = pop(t, m4 + .1); nlab(cv, '等到结出果子', q[1]); num(cv, NX, NY, '3–4', '年', q[1], NS, anchor='l'); return
    mb = WT('o2', '当时种出') - .1
    if t < mb: shot(cv, t, 'fruitst', m5, mb, z=P((1.0, 1.06), (1.0, 1.08)), c0=P((.5, .36), (.5, .22)), gain=.72); low(cv, t, m5 + .05, '有位作家估算过', '专门研究菠萝的历史'); return
    deep(cv, t, (0.09, 0.066, 0.04)); a = on(t, mb, .3); k = pop(t, HIT['b80']); kc = pop(t, HIT['coach']); py, cy = P(560, 420), P(1050, 430); x1, x2 = P(CX, 520), P(CX, 1370); title(cv, '种出一个菠萝，平均要花', a * (1 - 0), WHITE, P(300, 176), P(62, 62))
    glowlamp(cv, x1, P(330, 215), P(300, 300), P(400, 420), a); pine2(cv, x1, py, P(370, 400) * (0.92 + .08 * a), a); num(cv, P(CX + 20, x1), P(825, 740), '80', '英镑左右', k[1], P(130, 130), scale=k[0], pre='')
    if VERT: label(cv, '差不多够买', 250, cy, 56, WHITE, kc[1], 'sans_black'); coach(cv, 680 + 120 * (1 - ease(kc[1])), cy, 440, kc[1]); label(cv, '一辆新马车', CX, 1250, 72, GOLD, kc[1], 'sans_black')
    else: label(cv, '≈', 940, cy, 130, WHITE, kc[1], 'sans_black'); coach(cv, x2 + 140 * (1 - ease(kc[1])), cy, 640, kc[1]); label(cv, '一辆新马车', x2, 740, 84, GOLD, kc[1], 'sans_black')
    source(cv, '估算出自《菠萝》作者弗兰·博曼（Fran Beauman），Cabinet 杂志，2006', a * on(t, mb + .4))


def s_o3(cv, t, t0, t1):
    m1, m2 = M('o3', '今天花十几块', '再也不会')
    if t < m1: cut(cv, t, [(t0, 'pr_boy', {}), (t0 + (m1 - t0) * .55, 'mk_fruit', {})], m1); low(cv, t, t0 + .3, '后来，成了普通水果'); return
    r3d(cv, t, 'pine', at=am(t, [(m1, 0), (t1, 112)])); q = pop(t, m1 + .35); X = P(CX, 1470); label(cv, '今天，买一个菠萝', X, P(1172, 340), P(56, 58), WHITE, on(t, m1 + .1) * (1 - on(t, m2 - .1, .2)), 'sans_black'); tag(cv, '十几元一个', X, P(1295, 470), q[1], GOLD, P(80, 80), q[0]); label(cv, '没人再租了', X, P(1165, 340), P(64, 68), WHITE, on(t, m2 + .5), 'sans_black')


def s_o4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o4', '比如爱马仕', '爱马仕一八三七', '到现在快', '它最抢手')
    if t < m1: shot(cv, t, 'hm_georgev', t0, m1); low(cv, t, t0 + .3, '有的东西，一直这么贵', '过了很多年', size=P(76, 84)); return
    if t < m2: cut(cv, t, [(m1, 'birkin_croc', dict(z=(1.02, 1.12), c0=(.5, .55)))], m2); low(cv, t, m1 + .1, '爱马仕的皮包', col=GOLD); return
    if t < m3: shot(cv, t, 'hm_1923', m2, m3, z=(1.0, 1.05), gain=.80, c0=(.5, .45)); q = pop(t, HIT['y1837']); nlab(cv, '爱马仕，创立于', q[1]); num(cv, NX, NY, '1837', '年', q[1], NS, anchor='l'); return
    if t < m4: cut(cv, t, [(m3, 'hermes_paris2', {}), (m3 + (m4 - m3) * .55, 'hermes_ginza', {})], m4); q = pop(t, m3 + .5); nlab(cv, '到今天', q[1]); num(cv, NX, NY, '190', '年', q[1], NS, anchor='l', pre='快 '); return
    r3d(cv, t, 'offbag', at=am(t, [(m4, 0), (t1, 72)])); say3(cv, t, m4 + .15, ['有钱，也不一定', '马上买得到'])


def s_o5(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o5', '人们愿意花', '不只是因为', '也是因为别人', '那么，为什么'); mb = WT('o5', '爱马仕却') - .1
    if t < m1: r3d(cv, t, 'pair', at=am(t, [(t0, 0), (m1, 88)])); say3(cv, t, t0 + 1.0, ['当年的菠萝', '今天的皮包'], WHITE) if VERT else say(cv, t, t0 + 1.0, ['当年的菠萝', '今天的皮包'], WHITE, top=True); return
    if t < m2: shot(cv, t, 'hm_ostrich', m1, m2); low(cv, t, m1 + .08, '愿意花那么多钱'); return
    if t < m3: shot(cv, t, 'birkin', m2, m3, z=(1.05, 1.12)); low(cv, t, m2 + .05, '不只是因为东西好'); return
    if t < m4: r3d(cv, t, 'guests', at=am(t, [(m3, 62), (m4, 170)])); say3(cv, t, m3 + .3, ['也因为', '别人看得见']); return
    r3d(cv, t, 'pair', at=am(t, [(m4, 76), (m4 + .4, 90), (mb, 152), (t1, 206)])); a1, a2 = on(t, m4 + .5), on(t, mb + .1)
    if VERT: label(cv, '菠萝', 275, 1178, 66, WHITE, a1, 'sans_black'); label(cv, '不值钱了', 275, 1266, 60, MUTE, a1, 'sans_black'); label(cv, '爱马仕', 805, 1178, 66, WHITE, a2, 'sans_black'); label(cv, '还这么贵？', 805, 1266, 60, GOLD, a2, 'sans_black')
    else: label(cv, '菠萝：不值钱了', 560, 205, 64, WHITE, a1, 'sans_black'); label(cv, '爱马仕：还这么贵？', 1360, 205, 64, GOLD, a2, 'sans_black')


def s_o6(cv, t, t0, t1):
    m1, m2, m3, m4 = M('o6', '整个系列', '明天，客人', '这一期先从', '客人多付的钱')
    if t < m2: cut(cv, t, [(t0, 'crowd_wh', {}), (m1, 'nj_street', {})], m2); low(cv, t, t0 + .2, '《企业的护城河》', '第 01 期', col=GOLD, te=m1 - .02); low(cv, t, m1 + .05, '整个系列，只问一句话'); return
    if t < m3: deep(cv, t); big(cv, '明天，', CX, P(560, 360), P(120, 120), on(t, m2, .25), WHITE); big(cv, '客人凭什么', CX, P(735, 520), P(140, 140), on(t, m2 + .4, .25), WHITE); big(cv, '还选它？', CX, P(925, 700), P(150, 150), on(t, WT('o6', '还选它') - .1, .25), GOLD, GOLDG); return
    if t < m4: shot(cv, t, 'shop_counter', m3, m4); low(cv, t, m3 + .1, '这一期，先从价格讲起'); return
    r3d(cv, t, 'offbag', at=am(t, [(m4, 8), (t1, 72)])); say3(cv, t, m4 + .05, ['多付的钱', '买的到底是什么？'], size=P(88, 72))


def s_title(cv, t, t0, t1):
    r3d(cv, t, 'pine', at=am(t, [(t0, 10), (t1, 92)]), gain=.62, dx=0); u = lin(t, t0, t0 + .5); a = fade(t, t0 - .2, t1, .25, .4); s = 1.10 - .10 * eout(u); X, Y = CX, P(600, 390); _shade(cv, P(60, 330), Y - 110, P(1020, 1590), Y + P(400, 380), .55 * a)
    big(cv, '多付的钱，', X, Y, P(156, 156), a, WHITE, scale=s); big(cv, '买的是什么？', X, Y + P(190, 196), P(142, 156), a, GOLD, GOLDG, scale=s, glow=.5); label(cv, '身份成为护城河的三道关', X, Y + P(345, 352), P(60, 60), WHITE, a * on(t, t0 + .5, .5), 'serif_semi', track=.04)
    if t < t0 + .35: cv += .30 * (1 - ease(lin(t, t0, t0 + .35)))


# ── 02 多付的钱 ──
def s_p1(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p1', '我们平时', '理由通常', '第一种是', '这是为了功能', '第二种是', '第三种是', '这是为了地位'); me = WT('p1', '这是出于认同') - .1
    if t < m2: cut(cv, t, [(t0, 'cl_try', {}), (m1, 'shop_pay', {})], m2); low(cv, t, m1 + .1, '我们为什么花钱？'); return
    if t < m3:
        deep(cv, t); a = on(t, m2, .2); title(cv, '花钱的三种理由', a, WHITE, P(420, 260), P(76, 76))
        for i in range(3): k = pop(t, m2 + .25 + .16 * i); x, y = P((230 + 310 * i, 800), (560 + 400 * i, 560)); L = layer(); circle(L, (x, y), P(110, 130) * k[0], fill=True); fill(cv, L, mix(QCOL[i], INK, .72), k[1]); label(cv, '？', x, y, P(110, 120), QCOL[i], k[1], 'sans_black')
        return
    ch = ((m3, m4, 'rain_girl', '下雨了，买一把伞', '第一种：需要', '功能', SKY), (m5, me, 'vio1', '这样东西，很像我', '第二种：喜欢', '认同', TEAL), (m6, m7, 'dd_show', '想让别人高看一眼', '第三种：给别人看', '地位', GOLD)); i = 0 if t < m5 else 1 if t < m6 else 2; a0, b0, k_, s1, s0, w_, c_ = ch[i]; e_ = (m5, m6, t1)[i]
    shot(cv, t, k_, a0, e_); low(cv, t, a0 + .1, s1, s0, te=b0 - .05); q = pop(t, b0 + .1)
    if q[1] > .003: _shade(cv, NX - 40, NY - 130, NX + 360, NY + 90, .5 * q[1]); label(cv, '为了' if i != 1 else '出于', NX - 14, NY - P(110, 116), P(48, 50), WHITE, q[1], 'sans_black', 'l'); big(cv, w_, NX - 30, NY + 10, P(150, 156), q[1], c_, anchor='l')


def s_p2(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p2', '举个例子', '晚上关起门', '没有人看见', '这是认同', '也有人花', '胸前印着', '见朋友才穿', '这里面就有')
    if t < m1: shot(cv, t, 'esc', t0, m1); low(cv, t, t0 + .2, '认同、地位，容易混在一起', size=P(70, 84)); return
    if t < m2: shot(cv, t, 'lg_col', m1, m2, z=(1.02, 1.12)); low(cv, t, m1 + .1, '花几千元，买一盒乐高'); return
    if t < m5: cut(cv, t, [(m2, 'lb_c', dict(gain=.62)), (m3, 'lb_b', dict(gain=.62))], m5); low(cv, t, m2 + .05, '晚上，关起门自己拼', te=m3 - .02); low(cv, t, m3 + .05, '没人看见，也很开心', te=m4 - .02); q = pop(t, m4); q[1] > .003 and (_shade(cv, NX - 40, NY - 90, NX + 360, NY + 90, .5 * q[1]), big(cv, '认同', NX - 30, NY, P(150, 156), q[1], TEAL, anchor='l')); return
    if t < m7: cut(cv, t, [(m5, 'cl_rack', {}), (m6, 'cl_try', dict(off=8.0))], m7); low(cv, t, m5 + .05, '花几千元，买一件外套', te=m6 - .02); low(cv, t, m6 + .05, '胸前，印着很大的标志'); return
    if t < m8: shot(cv, t, 'mg_mir', m7, m8); low(cv, t, m7 + .05, '见朋友，才穿出来'); return
    shot(cv, t, 'cafe', m8, t1); q = pop(t, WT('p2', '地位的成分') - .1); q[1] > .003 and (_shade(cv, NX - 40, NY - 90, NX + 360, NY + 90, .5 * q[1]), big(cv, '地位', NX - 30, NY, P(150, 156), q[1], GOLD, anchor='l'))


def offtest(cv, t, nm, t0, t1, off_, on_, lit=119, dark=(126, 188), f0=0):
    """关灯测试：母带第 4.0 秒关、6.5 秒亮（pine），按旁白的关灯 / 开灯时刻对齐"""
    r3d(cv, t, nm, at=am(t, [(t0, f0), (off_, lit), (off_ + .22, dark[0]), (on_, dark[1]), (on_ + .35, dark[1] + 16), (t1, dark[1] + 44)]))


def s_p3(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7 = M('p3', '有一个简单', '把别人的目光', '现在把灯', '你还愿意', '如果愿意', '如果不愿意', '这一期要讲'); of_, on_ = HIT['off_p3'], HIT['on_p3']
    if t < m1:
        deep(cv, t); a = on(t, t0, .25); title(cv, '多付的这笔钱', a, WHITE, P(420, 280), P(80, 80)); k1, k2 = pop(t, WT('p3', '花给自己的') - .1), pop(t, WT('p3', '还是花给') - .1); Y = P(770, 540)
        for (x, ic, s_, c), k in zip(((P(290, 640), 'person', '花给自己？', TEAL), (P(790, 1280), 'groups', '给别人看？', GOLD)), (k1, k2)): g = .32 * on(t, t0 + .45); sc = max(k[0], .94) if k[1] > 0 else .94; L = layer(); circle(L, (x, Y), P(150, 150) * sc, fill=True); fill(cv, L, mix(c, INK, .74), max(k[1], g * 1.6)); icon(cv, ic, x, Y, P(170, 170) * sc, c, max(k[1], g)); label(cv, s_, x, Y + P(235, 230), P(64, 64), WHITE, k[1], 'sans_black')
        return
    r3d(cv, t, 'pine', at=am(t, [(m1, 20), (of_, 119), (of_ + .22, 126), (on_, 192), (on_ + .35, 208), (t1, 238)])); q = pop(t, HIT['test'] - .1)
    if t < m2: big(cv, '关灯测试', *P((CX, 1200), (1500, 520)), P(150, 124), q[1], GOLD, GOLDG, scale=q[0], glow=.5); return
    if t < of_: say3(cv, t, m2 + .1, ['灯光', '就是别人的目光'], te=of_ - .05); return
    if t < m5: say3(cv, t, m4 + .02, ['没人知道', '还愿意多付吗？'], te=m5 - .05); return
    X = P(CX, 1470); label(cv, '愿意：花给自己', X, P(1172, 470), P(70, 66), TEAL, fade(t, m5, m7 - .02, .3, .2), 'sans_black'); label(cv, '不愿意：花给别人看', X, P(1272, 590), P(70, 66), GOLD, fade(t, m6, m7 - .02, .3, .2), 'sans_black'); say3(cv, t, m7 + .02, ['这一期，讲的是', '花给别人看的钱'])


def s_p4(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p4', '其实，这是', '一个人有没有', '所以人们', '这些东西，')
    if t < m2: cut(cv, t, [(t0, 'wine1', {}), (m1, 'crowd_gz', {})], m2); low(cv, t, t0 + .3, '这不就是虚荣吗？', te=m1 - .02); low(cv, t, m1 + .05, '其实，这是人之常情'); return
    if t < m3: cut(cv, t, [(m2, 'hall', {}), (WT('p4', '从脸上') - .1, 'tube_read', {})], m3); low(cv, t, m2 + .05, '有没有本事、品位？', te=WT('p4', '从脸上') - .12); low(cv, t, WT('p4', '从脸上') - .05, '脸上，看不出来'); return
    if t < m4: cut(cv, t, [(m3, 'dd_turn', {}), (WT('p4', '来告诉别人') - .1, 'dd_car', {})], m4); low(cv, t, m3 + .05, '用看得见的东西', '告诉别人'); return
    k = pick('v_pea', 'peacock'); shot(cv, t, k, m4, t1, z=(1.02, 1.10)); q = pop(t, HIT['signal'] - .1); q[1] > .003 and (_shade(cv, NX - 40, NY - 100, NX + 400, NY + 100, .5 * q[1]), big(cv, '信号', NX - 30, NY, P(170, 176), q[1], GOLD, GOLDG, 'l'))


def s_p5(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = M('p5', '也不能太容易', '如果谁都能', '当年的菠萝', '往餐桌上', '所以，有些人')
    if t < m2: shot(cv, t, 'peacock', t0, m2, z=(1.04, 1.16), c0=(.5, .6)); low(cv, t, t0 + .3, '不能太便宜', '信号，要让人相信', te=m1 - .02); low(cv, t, m1 + .05, '也不能太容易得到', '信号，要让人相信'); return
    if t < m3: shot(cv, t, 'coins', m2, m3); low(cv, t, m2 + .05, '谁都有，就不说明什么'); return
    if t < m4: r3d(cv, t, 'pine', at=am(t, [(m3, 20), (m4, 80)])); say3(cv, t, m3 + .3, ['当年的菠萝', '是个好信号'], te=m4 - .02); return
    if t < m5: r3d(cv, t, 'guests', at=am(t, [(m4, 10), (m4 + 1.2, 50), (m5, 190)])); say3(cv, t, m4 + .8, ['一看，就知道', '主人很有钱'], y=P(None, 230)); return
    if t < m5 + 2.2: shot(cv, t, 'gt_a', m5, m5 + 2.2, off=8.0); low(cv, t, m5 + .05, '买不起，也要租一个'); return
    r3d(cv, t, 'table', at=am(t, [(m5 + 2.2, 90), (t1, 160)])); q = pop(t, WT('p5', '撑场面') - .4); stamp(cv, '租来的', P(CX, 1470), P(1190, 480), q[1], RED, P(84, 84))


def s_p6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p6', '但是这种心理', '第一种是', '这是地位', '第二种是', '这是从众', '第三种是', '办一张', '花的钱不算')
    mg, mv, mw, ml = M('p6', '芒格说过', '别人有的', '人一跟', '这样的心理'); mb = WT('p6', '为别人的目光') - .15
    if t < mg: cut(cv, t, [(t0, 'ld_fleet', {}), (m1, 'shibuya', dict(off=7.9))], mg); low(cv, t, t0 + .3, '菠萝的时代，过去了', te=m1 - .02); low(cv, t, m1 + .05, '这种心理，一直都在'); return
    if t < mv:                                  # 芒格：驱动这个世界的，不是贪婪，而是嫉妒
        shot(cv, t, 'munger', mg, mv, z=(1.0, 1.03)); X, Y = P(CX, 510), P(990, 380); VERT and _shade(cv, 60, Y - 90, 1020, Y + 290, .72 * on(t, mg + .2)); a = on(t, mg + .15); q1, q2 = on(t, WT('p6', '不是贪婪') - .1, .25), pop(t, HIT['envy6'] - .05)
        label(cv, '查理·芒格', X, P(284, 236), P(50, 52), GOLD, 0 if VERT else a, 'sans_black'); label(cv, '“The world is not driven by greed,', X, Y + P(150, 190), P(48, 52), (.84, .86, .90), a, 'corm_med'); label(cv, 'it’s driven by envy.”', X, Y + P(208, 252), P(48, 52), (.84, .86, .90), a, 'corm_med'); label(cv, '查理·芒格，2022 年 Daily Journal 股东会' if VERT else '2022 年，Daily Journal 股东会', X, Y + P(266, 322), 30, GOLD, a, 'sans_bold')
        d = P(215, 215); g = q2[1]; big(cv, '贪婪', X - d, Y, P(140, 150), q1 * (1 - .55 * g), WHITE, glow=0); u = ease(lin(t, HIT['envy6'] - .35, HIT['envy6'] - .05)); u > .01 and _bar(cv, X - d - 160, Y - 4, X - d - 160 + 320 * u, 9, PINK, 1.0); big(cv, '嫉妒', X + d, Y, P(140, 150), g, GOLD, GOLDG, scale=q2[0]); return
    if t < mw: r3d(cv, t, 'envy', at=am(t, [(mv - .1, 9), (mv + .55, 30), (mv + 1.25, 60), (mv + 1.6, 94), (mv + 2.4, 123), (mw, 138)]), dx=P(None, 0), dy=P(-84, 20)); (say3(cv, t, mv + .1, ['别人有', '自己没有']) if VERT else (big(cv, '别人有', 870, 640, 78, on(t, mv + .1), GOLD), big(cv, '自己没有', 1650, 640, 78, on(t, WT('p6', '自己没有') - .1), PINK))); return
    if t < ml: shot(cv, t, 'dd_clap', mw, ml); low(cv, t, mw + .1, '一比较', te=mb - .02); low(cv, t, mb + .05, '就想花钱给别人看', col=GOLD); return
    if t < m2: shot(cv, t, 'bj_walk', ml, m2); low(cv, t, ml + .1, '常见的，有三种'); return
    D = ((m2, m4, m3, 'dd_car', '显得更有钱、更有品位', '第一种', '地位', GOLD), (m4, m6, m5, 'queue1', '羡慕的人都在用', '第二种', '从众', SKY), (m6, t1, None, 'card_pay', '迈过一道门槛', '第三种', '门槛', TEAL)); i = 0 if t < m4 else 1 if t < m6 else 2; a0, e0, b0, k_, s1, s0, w_, c_ = D[i]
    if i == 2: cut(cv, t, [(m6, 'sams_sz', {}), (m7, 'card_pay', {}), (m8, 'sams_bj', {})], t1); low(cv, t, m6 + .1, '迈过一道门槛', '第三种', te=m7 - .02); low(cv, t, m7 + .02, '一张要交年费的会员卡', '第三种', te=m8 - .02); q = pop(t, m8); q[1] > .003 and (_shade(cv, NX - 40, NY - 90, NX + 360, NY + 90, .5 * q[1]), big(cv, '门槛', NX - 30, NY, P(150, 156), q[1], c_, anchor='l')); return
    shot(cv, t, k_, a0, e0, off=2.6 if k_ == 'dd_car' else None); low(cv, t, a0 + .1, s1, s0, te=b0 - .05); q = pop(t, b0 + .05); q[1] > .003 and (_shade(cv, NX - 40, NY - 90, NX + 360, NY + 90, .5 * q[1]), big(cv, w_, NX - 30, NY, P(150, 156), q[1], c_, anchor='l'))


def s_p7(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6, m7, m8 = M('p7', '不过，今天', '菠萝就是这样', '一八四二年', '成批地运', '不到十年', '街边的小贩', '半个便士', '连普通人'); mt = WT('p7', '一年就要') - .1; m6 += .35          # 「20 万个」多停一会儿
    if t < m1: shot(cv, t, 'sl_shop', t0, m1); low(cv, t, t0 + .3, '抓住心理，就能卖得更贵', size=P(74, 84)); return
    if t < m3: r3d(cv, t, 'pine', at=am(t, [(m1, 20), (m3, 112)])); say3(cv, t, m1 + .1, ['今天卖得贵', '不等于一直贵'], WHITE); return
    if t < m4: shot(cv, t, 'nas_palm', m3, m4); q = pop(t, HIT['y1842']); nlab(cv, '从巴哈马群岛运来', q[1]); num(cv, NX, NY, '1842', '年', q[1], NS, anchor='l'); return
    if t < m5: shot(cv, t, 'af_load', m4, m5); low(cv, t, m4 + .05, '成批地，运回来'); return
    if t < mt: shot(cv, t, 'ld_tb', m5, mt); low(cv, t, m5 + .05, '不到十年', '伦敦'); return
    if t < m6: docs(cv, t, 'may_tab', mt, m6, mt + .3, ['伦敦，一年大约', '20 万个菠萝'], HIT['b20'] - .5, w=P(.98, .80), cx=P(None, .45), cap='《伦敦劳工与伦敦贫民》，1851 年'); return
    if t < m7: shot(cv, t, 'ld_mkt', m6, m7); low(cv, t, m6 + .05, '街边的小贩，切成片卖'); return
    if t < m8: docs(cv, t, 'may_slice', m7, m8, m7 + .1, ['便宜的', '半个便士一片'], HIT['half'] - .1, w=P(.98, .98), cap='《伦敦劳工与伦敦贫民》，1851 年'); return
    r3d(cv, t, 'flood', at=am(t, [(m8, 18), (t1, 178)]), snap=True, clr=P((200, 300), (252, 350, on(t, WT('p7', '菠萝也就显不出') - .3)))); say3(cv, t, WT('p7', '菠萝也就显不出') - .1, ['普通人都吃得起', '显不出主人有钱'], WHITE) if VERT else say(cv, t, WT('p7', '菠萝也就显不出') - .1, ['普通人都吃得起', '显不出主人有钱'], WHITE, top=True)


def s_p8(cv, t, t0, t1):
    m1, m2, m3, m4 = M('p8', '巴菲特说过', '最重要的是', '也就是涨价', '靠身份卖高价'); q1, q2, q3 = M('p8', '认得出', '仿不了', '稀释不了')
    if t < m1: deep(cv, t); neq(cv, t, '卖得贵', '护城河', t0 + .4, HIT['neq'] - .1, WT('p8', '不等于它有') + .2); return
    if t < m3: k = pick('buf2'); shot(cv, t, k, m1, m3, z=(1.02, 1.07), c0=P((.52, .4), (.5, .45))); low(cv, t, m1 + .1, '评价一家企业，看什么？', '沃伦·巴菲特 · 2010 年访谈', te=m2 - .02, size=P(74, 84)); low(cv, t, m2 + .02, '最重要的，是定价权', '沃伦·巴菲特 · 2010 年访谈', col=GOLD); return
    if t < m4: shot(cv, t, 'shop_counter', m3, m4, off=6.0); low(cv, t, m3 + .05, '涨价以后，客人还买吗？', '定价权'); return
    deep(cv, t); three(cv, t, on(t, m4, .25), [on(t, q) for q in (q1, q2, q3)], title_='要过三道关', size=P(84, 80))
