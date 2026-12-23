# 第 14 期分镜 · OpenAI 和 Anthropic（由 scenes14.py 载入）。两家公司：画面大小、颜色亮度、出现方式一律对等。
VIO = (0.86, 0.66, 0.98); TCOL = (SKY, TEAL, GOLD)
TN = [('网上公开的代码', 'public'), ('自带答案的练习题', 'fact_check'), ('用户用出来的数据', 'forum')]


def tiers(cv, t, a, ks, on=(1, 1, 1), con=(1, 1, 1), sub=(None, None, None), who=('大家都有', '大家都能出', '只有自己有')):
    """三种数据：前两层连着好几个圈，第三层只连着自己的圈"""
    for i in range(3):
        k = a * ks[i]
        if k <= 0.003: continue
        if VERT: x0, x1, y0, h = 60, 1020, 230 + i * 312, 274
        else: x0, x1, y0, h = 200, 1720, 148 + i * 226, 200
        c = mix(LINE, TCOL[i], on[i]); card(cv, x0, y0, x1, y0 + h, mix(c, INK, 0.84), 0.95 * k, c, glow=0.6 * on[i], w=3); yc = y0 + (82 if VERT else h / 2); w_ = mix(MUTE, WHITE, on[i]); icon(cv, TN[i][1], x0 + P(66, 86), yc, P(72, 84), c, k); label(cv, TN[i][0], x0 + P(118, 158), yc - (0 if not sub[i] or VERT else 24), P(54, 56), w_, k, 'sans_black', 'l')
        if sub[i] and not VERT: label(cv, sub[i], x0 + 158 + 8, yc + 42, 30, MUTE, k, 'sans_bold', 'l')
        n = 5 if i < 2 else 1; r_ = P(32, 38); yr = y0 + P(196, h / 2); kk = con[i] * k
        for j in range(n):
            x = x0 + (70 + j * 96 if VERT else 780 + j * 106); q = ease(clamp(con[i] * 1.6 - j * 0.12)) * k; ring(cv, x, yr, r_, 0.5 * t + j * 0.2, q, 0.4 + 0.6 * on[i], w=6, col=TCOL[i] if i == 2 else (0.62, 0.70, 0.84), head=False)
        label(cv, who[i], x0 + (70 + n * 96 - 30 if VERT else 780 + n * 106 - 34), yr, P(40, 38), c, kk, 'sans_black', 'l')


def s_m1(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('m1', 'OpenAI做的') - 0.12, WT('m1', 'Anthropic做的') - 0.12, WT('m1', '写代码的本事', nth=1) - 0.12, WT('m1', '那么，这些') - 0.12
    if t < m1: cut(cv, t, [(t0, 'sv_lights', {})], m1); lower(cv, ease(lin(t, t0 + 0.3, t0 + 0.6)), '最受关注的两家 AI 公司', size=P(66, 80)); return
    if t < m3:
        deep(cv, t); a = ease(lin(t, m1, m1 + 0.25)); kb = ease(lin(t, m2, m2 + 0.3)); w, h = P(440, 560), P(560, 500); xs = P((290, 790), (540, 1380)); y0 = P(260, 140)
        for x, key, nm, who, prod, big_, un, c, k in ((xs[0], 'altman2', 'OpenAI', '萨姆·奥尔特曼', 'ChatGPT', '12 亿人', '每周在用', OAC, a), (xs[1], 'amodei1', 'Anthropic', '达里奥·阿莫代伊', 'Claude', '写代码', '受程序员欢迎', ANC, a * (0.28 + 0.72 * kb))):
            panel(cv, key, t, x - w / 2, y0, x + w / 2, y0 + h, k, m1, m3, c); label(cv, nm, x, y0 + h + P(56, 50), P(56, 54), c, k, 'sans_black'); label(cv, who, x, y0 + h + P(114, 102), P(30, 28), MUTE, k, 'sans_bold')
            kk = k * (1 if c == OAC else kb) * reveal(t, 'm1', '每周有' if c == OAC else '写代码的本事'); label(cv, prod, x, y0 + h + P(196, 0), P(44, 44), WHITE, k, 'sans_black') if VERT else None
            if VERT: big(cv, big_, x, y0 + h + 290, 84, kk, GOLD, GOLDG); label(cv, un, x, y0 + h + 372, 40, WHITE, kk, 'sans_black')
            else: label(cv, '%s：%s，%s' % (prod, big_, un), x, y0 + h + 158, 42, WHITE, kk, 'sans_black')
        source(cv, '图：Steve Jurvetson、TechCrunch，维基共享资源' if False else SRC_M1, a); return
    if t < m4: cut(cv, t, [(m3, P('code_v', 'prog_hand'), {})], m4); lower(cv, ease(lin(t, m3 + 0.15, m3 + 0.45)), '也是用数据练出来的'); return
    deep(cv, t); a = ease(lin(t, m4, m4 + 0.25)); y, R = P(560, 430), P(180, 210); two(cv, t, a, y=y, R=R); k = reveal(t, 'm1', '是不是它'); big(cv, '数据，是不是护城河？', CX, P(980, 790), P(88, 92), k, GOLD, GOLDG)


def codewin(cv, x0, y0, x1, y1, a, t, lines, title_='', size=None):
    """自绘的代码窗口：lines=[(缩进, [(宽, 色)…], 进度)]"""
    if a <= 0.003: return
    card(cv, x0, y0, x1, y1, (0.055, 0.065, 0.09), a, (0.22, 0.26, 0.34), r=18, glow=0.1); L = [layer() for _ in range(3)]
    for i, c in enumerate(((0.92, 0.38, 0.34), (0.95, 0.74, 0.30), (0.36, 0.78, 0.42))): circle(L[i], (x0 + 34 + i * 34, y0 + 32), 9, fill=True); fill(cv, L[i], c, a)
    if title_: label(cv, title_, x1 - 24, y0 + 32, 26, MUTE, a, 'sans_bold', 'r', shadow=0)
    lh = (y1 - y0 - 90) / max(1, len(lines)); h = min(20, lh * 0.36)
    for i, (ind, segs, k) in enumerate(lines):
        x = x0 + 40 + ind * 46; y = y0 + 80 + (i + 0.5) * lh; tot = sum(s[0] + 16 for s in segs); lim = x + tot * clamp(k)
        for w, c in segs:
            xb = min(x + w, lim)
            if xb > x + 3: M = layer(); rect(M, x, y - h / 2, xb, y + h / 2, r=h / 2); fill(cv, M, c, a)
            x += w + 16


CC = ((0.55, 0.72, 0.98), (0.80, 0.58, 0.92), (0.52, 0.84, 0.62), (0.92, 0.70, 0.46), (0.62, 0.66, 0.74))
def codelines(n, seed, u, wmax=720):
    r = np.random.default_rng(seed); out = []
    for i in range(n): ind = int(r.integers(0, 3)); segs = []; w = 0; m = wmax * r.uniform(0.35, 0.86) - ind * 46; 
    r = np.random.default_rng(seed)
    for i in range(n):
        ind = int([0, 1, 1, 2, 2, 1, 1, 2, 0, 1][i % 10]); lim = wmax * r.uniform(0.40, 0.92) - ind * 46; segs = []; w = 0
        while w < lim - 60: s = float(r.uniform(50, 170)); s = min(s, lim - w); segs.append((s, CC[r.integers(5)])); w += s + 16
        out.append((ind, segs, clamp(u * n - i)))
    return out


def s_m2(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('m2', '粗略地分') - 0.12, WT('m2', '第一种') - 0.1, WT('m2', 'OpenAI') - 0.12, WT('m2', '这种数据很') - 0.12
    if t < m1: cut(cv, t, [(t0, 'code_html', {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), 'AI 学写代码，用哪些数据？', size=P(64, 80)); return
    if m3 <= t < m4:
        bgshot(cv, t, 'code_html', m3, m4, 0.20); a = ease(lin(t, m3, m3 + 0.25)); x0, y0, x1, y1 = P((80, 330, 1000, 1000), (240, 170, 1100, 760)); codewin(cv, x0, y0, x1, y1, a, t, codelines(10, 3, lin(t, m3, m3 + 2.4), P(800, 740)), 'GitHub 上公开的代码（示意）'); x, y = P(CX, 1440), P(1170, 440); label(cv, 'OpenAI 的编程模型', x, y - P(40, 60), P(56, 58), WHITE, a, 'sans_black'); label(cv, '用公开的代码训练', x, y + P(46, 40), P(56, 58), SKY, a * reveal(t, 'm2', '就是用代码'), 'sans_black'); label(cv, '2021 年', x, y - P(116, 160), P(40, 42), GOLD, a, 'sans_black'); source(cv, 'OpenAI《Evaluating Large Language Models Trained on Code》，2021 年', a); return
    deep(cv, t); a = ease(lin(t, m1 if t < m3 else m4, (m1 if t < m3 else m4) + 0.25)); k3 = [ease(lin(t, m1 + 0.1 + i * 0.14, m1 + 0.4 + i * 0.14)) for i in range(3)] if t < m3 else [1] * 3; f = ease(lin(t, m2, m2 + 0.35)); c = ease(lin(t, WT('m2', '可你找得到') - 0.1, WT('m2', '可你找得到') + 0.6)); tiers(cv, t, a, k3, (1, 1 - 0.85 * f, 1 - 0.85 * f), (c if t > m4 else 0, 0, 0))


def s_m3(cv, t, t0, t1):
    m1, m2, m3 = WT('m3', '让AI写') - 0.12, WT('m3', '这很像') - 0.12, WT('m3', '两家都在') - 0.12; r1 = WT('m3', '通过还是') - 0.1
    if t < m1 or t >= m3:
        deep(cv, t); a = ease(lin(t, t0 if t < m1 else m3, (t0 if t < m1 else m3) + 0.25)); c = ease(lin(t, WT('m3', '可你能出题') - 0.1, WT('m3', '可你能出题') + 0.6)) if t > m3 else 0; tiers(cv, t, a, (1, 1, 1), (0.15, 1, 0.15), (1, c, 0)); return
    if t >= m2:
        bgshot(cv, t, 'go_b1', m2, m3, 0.16); a = ease(lin(t, m2, m2 + 0.25)); w = P(560, 560); x0, y0 = P(CX - 280, 230), P(250, 170); paste(cv, board(w, _game()[:int(60 + 30 * (t - m2))]), x0, y0, a); wx0, wy0, wx1, wy1 = P((130, 850, 950, 1200), (1110, 170, 1690, 730)); codewin(cv, wx0, wy0, wx1, wy1, a, t, codelines(P(5, 8), 6, 1, P(700, 480))); L = layer(); s1, s2 = P(((CX, 806), (CX, 834)), ((880, 450), (1040, 450))); big(cv, '≈', *P((CX, 818), (960, 450)), P(60, 130), a, GOLD); label(cv, '对错分明，机器自己就能对答案', CX, P(1270, 830), P(56, 56), WHITE, a * reveal(t, 'm3', '机器自己'), 'sans_black'); return
    bgshot(cv, t, P('code_v', 'prog_hand'), m1, m2, 0.22); a = ease(lin(t, m1, m1 + 0.25)); x0, y0, x1, y1 = P((80, 240, 1000, 700), (150, 150, 930, 780)); codewin(cv, x0, y0, x1, y1, a, t, codelines(P(7, 9), 12, lin(t, m1, m1 + 1.6), P(800, 660)), 'AI 写的代码（示意）'); xa, xb = P(80, 1010), P(1000, 1770); ya = P(770, 170); hh = P(92, 100); fix = ease(lin(t, r1 + 1.5, r1 + 1.8))
    for i in range(5):
        k = ease(lin(t, WT('m3', '跑一遍') + i * 0.18, WT('m3', '跑一遍') + 0.25 + i * 0.18)) * a; bad = i == 3; y = ya + i * (hh + P(16, 22)); c = mix(RED, GRN, fix) if bad else GRN; card(cv, xa, y, xb, y + hh, mix(c, INK, 0.82), 0.95 * k, mix(c, INK, 0.3), r=14, glow=0.2); label(cv, '测试 %d' % (i + 1), xa + 26, y + hh / 2, P(42, 42), WHITE, k, 'sans_black', 'l')
        s = '通过' if not bad or fix > 0.5 else '没通过'; kk = k * (1 if not bad else abs(2 * fix - 1)); label(cv, s, xb - 96, y + hh / 2, P(42, 42), c, kk, 'sans_black', 'r'); icon(cv, 'check' if s == '通过' else 'close', xb - 50, y + hh / 2, 58, c, kk)


def s_m4(cv, t, t0, t1):
    m1, m2, m3 = WT('m4', '程序员和AI') - 0.12, WT('m4', 'Anthropic自己') - 0.12, WT('m4', '你看，这就是') - 0.12
    if t < m1: deep(cv, t); a = ease(lin(t, t0, t0 + 0.25)); tiers(cv, t, a, (1, 1, 1), (0.15, 0.15, 1), (1, 1, 0)); return
    if t < m2: cut(cv, t, [(m1, 'desk_code', {}), (WT('m4', '怎么改') - 0.1, P('code_v2', 'code_html'), {})], m2); lower(cv, ease(lin(t, WT('m4', '过程里') - 0.1, WT('m4', '过程里') + 0.2)), '过程里，都有线索'); lower(cv, fade(t, m1 + 0.2, WT('m4', '过程里') - 0.12, 0.3, 0.15), '和 AI 一起改错'); return
    if t < m3: bgshot(cv, t, 'desk_code', m2, m3, 0.22); quote(cv, P(56, 260), P(330, 180), P(1024, 1660), ['“开发者和 AI 一起调试代码时，', '这样的互动，能提供有价值的信号……', '形成反馈循环，让模型越来越好。”'], ['“…when a developer debugs code by collaborating', 'with an AI model, that interaction offers valuable', 'signals… This creates a feedback loop that helps', 'models get better over time.”'], 'Anthropic 公告，2025 年 8 月 28 日', ease(lin(t, m2, m2 + 0.3)), t, m2 + 0.1, size=P(51, 60), esize=P(38, 42), hl=(2,)); return
    deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); x, y, R = P(CX, CX), P(600, 430), P(260, 262); ring(cv, x, y, R, 0.7 * (t - m3), a, 1.0, col=mix(GOLD, (0.36, 0.66, 1.0), 0.55)); LB = [('一起改代码', 'code'), ('留下线索', 'forum'), ('改好模型', 'build'), ('更多人用', 'groups')]; global RL; old = RL; RL = LB; rlabels(cv, x, y, R, 1, a, P(44, 50)); RL = old; k = reveal(t, 'm4', '数据飞轮')
    if VERT: big(cv, '数据飞轮', x, 1090, 120, k, GOLD, GOLDG)
    else: big(cv, '数据', x, y - 40, 92, k, GOLD, GOLDG); big(cv, '飞轮', x, y + 62, 92, k, GOLD, GOLDG)


def s_m5(cv, t, t0, t1):
    m1, m2, m3 = WT('m5', '但前两种') - 0.1, WT('m5', '有可能成为') - 0.1, WT('m5', '那就拿它') - 0.12; a, b = xfade(t, m3 + 0.1, 0.4); deep(cv, t); en = ease(lin(t, t0, t0 + 0.25))
    if a > 0.003: d = ease(lin(t, m1, m1 + 0.35)); d2 = ease(lin(t, m2, m2 + 0.35)); tiers(cv, t, a * en, (1 - 0.6 * d2, 1 - 0.6 * d2, 1), (1 - 0.85 * d, 1 - 0.85 * d, 1), (1, 1, 1), who=('别人也有', '别人也有', '只有自己有'))
    if b > 0.003:
        label(cv, '用户用出来的数据', CX, P(300, 190), P(64, 64), GOLD, b, 'sans_black')
        for i in range(3): yq = P(470 + i * 200, 350 + i * 158); qcard(cv, i, P(80, 420), yq - P(76, 62), P(1000, 1500), yq + P(76, 62), b, ease(lin(t, m3 + 0.2 + i * 0.25, m3 + 0.5 + i * 0.25)), P(56, 54))


def bubble(cv, x0, y0, x1, y1, s, a, me=False, size=None):
    if a <= 0.003: return
    card(cv, x0, y0, x1, y1, (0.20, 0.36, 0.62) if me else (0.17, 0.19, 0.25), a, None, r=30); label(cv, s, x0 + 34 - (size or 42) * 0.35, (y0 + y1) / 2, size or 42, WHITE, a, 'sans_bold', 'l', shadow=0)


def s_m6(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = WT('m6', '写代码，有') - 0.12, WT('m6', '聊天就难') - 0.12, WT('m6', '二零二五年') - 0.12, WT('m6', '结果模型') - 0.12, WT('m6', '三天后') - 0.1, WT('m6', '用户喜欢') - 0.12; m7 = WT('m6', '所以，数据') - 0.12
    if t < m1: bgshot(cv, t, 'ph_silh', t0, m1, 0.2); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 0, P(80, 420), P(560, 370), P(1000, 1500), P(760, 540), a, 1.0, P(60, 66)); return
    if t < m2: cut(cv, t, [(m1, P('code_v2', 'code_dark'), {})], m2); k = ease(lin(t, WT('m6', '一试就知道') - 0.15, WT('m6', '一试就知道') + 0.15)); lower(cv, k, '能不能用，一试就知道', '写代码：有答案'); return
    if t < m3: cut(cv, t, [(m2, 'ph_woman' if VERT else 'ph_cafe', {})], m3); lower(cv, ease(lin(t, m2 + 0.1, m2 + 0.35)), '聊天，就难多了'); return
    if t < m6:
        bgshot(cv, t, 'ph_night', m3, m6, 0.20); a = ease(lin(t, m3, m3 + 0.25)); x0, y0, x1, y1 = P((90, 330, 990, 960), (170, 150, 1010, 780)); card(cv, x0, y0, x1, y1, (0.085, 0.095, 0.125), a, LINE, r=26, glow=0.1); label(cv, '自绘示意，不是真实对话', x1 - 22, y1 - 28, 24, MUTE, a, 'sans_med', 'r', shadow=0); bubble(cv, x0 + P(270, 250), y0 + 34, x1 - 34, y0 + 128, '我这个想法怎么样？', a, True, P(44, 42)); A = ['有几个地方要改。', '挺好的，很有想法！', '太棒了，简直是天才！']; kd = [m3 + 0.5, WT('m6', '加进了用户') + 0.6, m4 + 0.3]
        for i, s in enumerate(A): k = a * ease(lin(t, kd[i], kd[i] + 0.35)); yy = y0 + P(158, 158) + i * P(124, 124); bubble(cv, x0 + 34, yy, x0 + P(660, 604), yy + 98, s, k, False, P(44, 42)); icon(cv, 'thumb_up', x0 + P(720, 662), yy + 49, 58, GOLD, k * (0.35 + 0.65 * (i > 0))); label(cv, ('', '+', '+++')[i], x0 + P(756, 698), yy + 46, 50, GOLD, k, 'sans_black', 'l') if i else None
        k1 = ease(lin(t, WT('m6', '加进了用户') - 0.1, WT('m6', '加进了用户') + 0.25)); xl = P(CX, 1400); an = 'c'
        if VERT: label(cv, '2025 年 4 月 · OpenAI 新版模型', CX, 262, 44, GOLD, a, 'sans_black'); q = seq(t, [WT('m6', '又叠上') + 0.1, m4 + 0.15, m5 + 0.15], 0.3); S_ = ['训练时，加进了用户的赞和踩', '又叠上别的几处改动', '变得特别爱讨好人', '4 月 25 日上线，28 日开始撤回']; [label(cv, s, CX, 1060, 54, (WHITE, WHITE, RED, GOLD)[i], a * q[i] * (k1 if i == 0 else 1), 'sans_black') for i, s in enumerate(S_)]
        else:
            label(cv, '2025 年 4 月 · OpenAI 新版模型', xl, 210, 42, GOLD, a, 'sans_black'); [label(cv, s, xl, 330 + i * 112, 48, c, a * ease(lin(t, ts, ts + 0.3)), 'sans_black') for i, (s, c, ts) in enumerate((('训练时，加进了用户的赞和踩', WHITE, WT('m6', '加进了') - 0.1), ('又叠上别的几处改动', WHITE, WT('m6', '又叠上') - 0.1), ('结果：特别爱讨好人', RED, m4 + 0.1), ('4 月 25 日上线，28 日开始撤回', GOLD, m5)))]
        source(cv, 'OpenAI 复盘文章，2025 年 5 月 2 日', a); return
    deep(cv, t); a = ease(lin(t, m6, m6 + 0.25)); q = xfade(t, m7 + 0.1, 0.4); y = P(640, 420); xs = P((290, 790), (600, 1320))
    if q[0] > 0.003: icon(cv, 'thumb_up', xs[0], y, P(210, 220), GOLD, a * q[0], 0.3); label(cv, '用户喜欢', xs[0], y + P(190, 200), P(60, 60), GOLD, a * q[0], 'sans_black'); icon(cv, 'fact_check', xs[1], y, P(210, 220), GRN, a * q[0], 0.3); label(cv, '回答得对', xs[1], y + P(190, 200), P(60, 60), GRN, a * q[0], 'sans_black'); big(cv, '≠', CX, y, P(140, 160), a * q[0] * reveal(t, 'm6', '不等于'), RED)
    if q[1] > 0.003: big(cv, '不只看多少', CX, P(560, 370), P(100, 108), q[1], MUTE); big(cv, '还要看里面有没有答案', CX, P(740, 540), P(92, 108), q[1] * reveal(t, 'm6', '还要看里面'), GOLD, GOLDG)


def s_m7(cv, t, t0, t1):
    m1, m2, m3, m4, m5 = WT('m7', '这个数') - 0.12, WT('m7', '但有一个') - 0.12, WT('m7', '可到了三月') - 0.12, WT('m7', '而三年前') - 0.12, WT('m7', '用户多了') - 0.12
    if t < m2: bgshot(cv, t, 'shibuya', t0, m2, 0.2); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 1, P(80, 420), P(500, 320), P(1000, 1500), P(700, 490), a, 1.0, P(60, 66)); label(cv, '两家都没有公布这个数', CX, P(860, 660), P(60, 62), WHITE, a * ease(lin(t, m1, m1 + 0.3)), 'sans_black'); return
    if t < m3: cut(cv, t, [(m2, 'hall', {}), (WT('m7', '每周用Chat') - 0.1, 'shibuya', dict(off=6.0))], m3); k = ease(lin(t, WT('m7', '已经超过') - 0.15, WT('m7', '已经超过') + 0.2)); x, y = P(CX, CX), P(720, 460); _shade(cv, x - P(420, 460), y - 190, x + P(420, 460), y + 160, 0.6 * k); label(cv, '每周用 ChatGPT 的人 · 2026 年 2 月', x, y - P(130, 140), P(44, 46), WHITE, k, 'sans_black'); num(cv, x, y, '9', '亿', k, P(210, 220), P(90, 96), pre='超过'); return
    deep(cv, t); a = ease(lin(t, m3, m3 + 0.25)); x0, x1 = P(236, 480), P(650, 1240); yb, yt = P(1120, 716), P(420, 250); f = lambda v: yb - (v - 1100) / (1520 - 1100) * (yb - yt); k0 = ease(lin(t, m4, m4 + 0.4)); kl = ease(lin(t, m4 + 0.5, m4 + 2.0)); D = [('Anthropic', None, 1503, ANC), ('xAI', None, 1495, (0.80, 0.82, 0.88)), ('谷歌', 1117, 1494, SKY), ('OpenAI', 1322, 1481, OAC)]
    label(cv, '网友盲选投票排行榜 · 得分', CX, P(280, 160), P(48, 48), WHITE, a, 'sans_black'); L = layer(); line(L, (x0, yt - 50), (x0, yb + 20), 3); line(L, (x1, yt - 50), (x1, yb + 20), 3); stroke_layer(cv, L, LINE, a); label(cv, '2023 年初', x0, yb + P(60, 54), P(38, 38), MUTE, a * k0, 'sans_black'); label(cv, '2026 年 3 月', x1, yb + P(60, 54), P(38, 38), MUTE, a, 'sans_black')
    for i, (nm, v0, v1, c) in enumerate(D):
        k = a * ease(lin(t, m3 + 0.2 + i * 0.12, m3 + 0.5 + i * 0.12)); ly = yt - P(10, 6) + i * P(76, 70); L = layer(); circle(L, (x1, f(v1)), 11, fill=True); stroke_layer(cv, L, c, k, glow=0.6); path(cv, [(x1 + 18, f(v1)), (x1 + P(46, 60), ly)], c, k * 0.7, 1, 2, 0); label(cv, nm, x1 + P(52, 70), ly, P(36, 42), c, k, 'sans_black', 'l'); label(cv, str(v1), W - P(24, 250), ly, P(36, 42), c, k, 'sans_black', 'r')
        if v0: L = layer(); circle(L, (x0, f(v0)), 13, fill=True); stroke_layer(cv, L, c, a * k0, glow=0.6); label(cv, nm, x0 - 22, f(v0) - 24, P(36, 42), c, a * k0, 'sans_black', 'r'); label(cv, str(v0), x0 - 22, f(v0) + 22, P(36, 40), c, a * k0, 'sans_black', 'r'); path(cv, [(x0, f(v0)), (x1, f(v1))], c, a * 0.8, kl, 5, 0.5)
    kg = ease(lin(t, m4 + 0.4, m4 + 0.8)) * a; ym = (f(1322) + f(1117)) / 2; L = layer(); gx = x0 + P(48, 60); line(L, (gx, f(1322) + 8), (gx, f(1117) - 8), 4); line(L, (gx - 12, f(1322) + 8), (gx + 12, f(1322) + 8), 4); line(L, (gx - 12, f(1117) - 8), (gx + 12, f(1117) - 8), 4); g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, GOLD, kg); _e.GMASK = g_
    label(cv, '相差 205 分', x1 - P(24, 40) if VERT else gx + 150, P(ym + 60, yb - 24), P(44, 50), GOLD, kg, 'sans_black', 'r' if VERT else 'l'); label(cv, '相差不到 25 分', x1 + P(30, 70), yt + P(330, 320), P(42, 48), GOLD, a * reveal(t, 'm7', '前后相差'), 'sans_black', 'l')
    k5 = ease(lin(t, m5, m5 + 0.35)); label(cv, '用户多了这么多，大幅领先却不见了', CX, P(1258, 842), P(54, 50), WHITE, a * k5, 'sans_black'); source(cv, '斯坦福《AI 指数报告 2026》；榜单每天在变，此后名次仍有变动', a)


def s_m8(cv, t, t0, t1):
    m1, m2, m3, m4, m5, m6 = WT('m8', '先看用户') - 0.12, WT('m8', 'Anthropic有') - 0.12, WT('m8', '有媒体') - 0.12, WT('m8', '到了八月') - 0.12, WT('m8', '而十月') - 0.12, WT('m8', '你追我赶') - 0.12
    if t < m1: bgshot(cv, t, 'rd_green', t0, m1, 0.22); a = ease(lin(t, t0, t0 + 0.3)); qcard(cv, 2, P(80, 420), P(560, 370), P(1000, 1500), P(760, 540), a, 1.0, P(60, 66)); return
    if t < m2: cut(cv, t, [(m1, 'prog_hand', {})], m2); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), '用户数据，只有你有吗？'); return
    deep(cv, t); a = ease(lin(t, m2, m2 + 0.25)); q = seq(t, [m3 + 0.1, m6 + 0.1], 0.36); xs = P((290, 790), (560, 1360))
    if q[0] > 0.003:
        kk = (1, ease(lin(t, WT('m8', 'OpenAI也') - 0.1, WT('m8', 'OpenAI也') + 0.25))); y, R = P(620, 420), P(190, 210)
        for x, nm, c, k in ((xs[1], 'Anthropic', ANC, 1), (xs[0], 'OpenAI', OAC, kk[1])): k = k * a * q[0]; ring(cv, x, y, R, 0.45 * t, k, 0.9, col=c); label(cv, nm, x, y, P(54, 60), WHITE, k, 'sans_black'); icon(cv, 'code', x - P(110, 120), y + R + P(84, 74), P(64, 64), c, k); label(cv, '有程序员在用', x - P(72, 76), y + R + P(84, 74), P(42, 44), WHITE, k, 'sans_black', 'l')
    if q[1] > 0.003:
        b = q[1]; label(cv, '编程工具：谁更热门？', CX, P(290, 176), P(58, 58), WHITE, b, 'sans_black'); xa, xb = P(150, 620), P(930, 1300 + 200); mid = (xa + xb) / 2; label(cv, 'OpenAI', xa, P(384, 270), P(48, 50), OAC, b, 'sans_black', 'l'); label(cv, 'Anthropic', xb, P(384, 270), P(48, 50), ANC, b, 'sans_black', 'r')
        for i, (m_, how, pos, s, ts) in enumerate((('4 月以前', '看下载量', 0.42, 'Anthropic 更热门', m3 + 0.7), ('8 月', '看下载量', -0.16, 'OpenAI 小幅反超', m4), ('10 月', '看一份调查', 0.42, 'Anthropic 用得最多', m5))):
            k = b * ease(lin(t, ts, ts + 0.3)); y = P(566 + i * 230, 380 + i * 150); c = ANC if pos > 0 else OAC; u = eout(lin(t, ts + 0.1, ts + 0.9)); L = layer(); rect(L, xa, y - 9, xb, y + 9, r=9); fill(cv, L, (0.20, 0.23, 0.30), k); xx = mid + (xb - xa) / 2 * pos * u; L = layer(); rect(L, min(mid, xx), y - 9, max(mid, xx), y + 9, r=9); fill(cv, L, c, k); L = layer(); circle(L, (xx, y), P(26, 26), fill=True); stroke_layer(cv, L, c, k, glow=0.8); L = layer(); line(L, (mid, y - 24), (mid, y + 24), 3); g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, MUTE, k * 0.7); _e.GMASK = g_
            if VERT: label(cv, m_, xa - 14, y - 70, 44, WHITE, k, 'sans_black', 'l'); label(cv, how, xa + (190 if i < 2 else 122), y - 68, 32, MUTE, k, 'sans_bold', 'l'); label(cv, s, xb, y - 70, 42, c, k, 'sans_black', 'r')
            else: label(cv, m_, 440, y - 18, 46, WHITE, k, 'sans_black'); label(cv, how, 440, y + 34, 30, MUTE, k, 'sans_bold'); label(cv, s, (xa + xb) / 2, y + 54, 38, c, k, 'sans_black')
        for i in range(3): y = P(566 + i * 230, 380 + i * 150); L = layer(); rect(L, xa, y - 9, xb, y + 9, r=9); fill(cv, L, (0.20, 0.23, 0.30), b * 0.45 * (1 - ease(lin(t, (m3 + 0.7, m4, m5)[i], (m3 + 0.7, m4, m5)[i] + 0.3))))
        source(cv, 'TechCrunch 2026-08-24、2026-10-28；前两次看下载量，第三次是调查，口径不同', b)
    if q[2] > 0.003: two(cv, t, q[2], y=P(560, 410), R=P(190, 210), spd=0.6); label(cv, '两家的飞轮都在转', CX, P(940, 760), P(64, 62), WHITE, q[2], 'sans_black'); label(cv, '谁也没把谁关在门外', CX, P(1050, 846), P(64, 62), GOLD, q[2] * reveal(t, 'm8', '谁也没把'), 'sans_black')


def s_m9(cv, t, t0, t1):
    m1, m2, m3 = WT('m9', '企业客户') - 0.12, WT('m9', '个人用户') - 0.12, WT('m9', '所以，客户') - 0.12
    if t < m1: cut(cv, t, [(t0, 'of_open', {})], m1); lower(cv, ease(lin(t, t0 + 0.2, t0 + 0.5)), '用的人多 ≠ 能训练的多'); return
    bgshot(cv, t, 'of_type', m1, t1, 0.18); a = ease(lin(t, m1, m1 + 0.25)); b2 = ease(lin(t, m2, m2 + 0.3)); rows = [(P(440, 300), 'work', '企业客户的数据', '默认不拿来训练', RED, a), (P(840, 570), 'person', '个人用户的数据', '可以选择不让用', GOLD, a * b2)]; xa, xg, xr = P(140, 420), P(610, 1130), P(870, 1500)
    for i, (y, ic, s1, s2, c, k) in enumerate(rows):
        icon(cv, ic, xa, y, P(130, 140), WHITE, k); L = layer(); r = np.random.default_rng(i); tog = 0.5 + 0.5 * math.cos((t - m2) * 1.6) if i else 0; opn = ease(clamp((tog - 0.35) * 3.3)) if i else 0
        for j in range(16): u = ((t * 0.30 + j / 16) % 1.0); x = xa + P(90, 100) + u * ((xr - P(110, 120)) - xa - P(90, 100)); L_ok = x < xg - 26 or opn > 0.9; circle(L, (x, y + math.sin(j * 2.1) * 26), 8, v=1.0 if x < xg - 26 else opn, fill=True)
        g_ = _e.GMASK; _e.GMASK = None; stroke_layer(cv, L, GOLD_HI, k, glow=0.6); _e.GMASK = g_
        L = layer(); hh = 78; rect(L, xg - 9, y - hh, xg + 9, y - hh + 2 * hh * (1 - 0.72 * opn), r=6); fill(cv, L, c, k); ring(cv, xr, y, P(76, 84), 0.4 * t, k, 0.35 + 0.65 * opn, w=9); label(cv, s1, xa - 60, y + P(130, 122), P(44, 44), WHITE, k, 'sans_black', 'l'); label(cv, s2, xg - P(30, 0) if VERT else xg - 40, y + P(130, 122), P(44, 44), c, k, 'sans_black', 'l')
    label(cv, '客户再多，飞轮也未必转得一样快', CX, P(1170, 822), P(56, 54), WHITE, a * ease(lin(t, m3, m3 + 0.35)), 'sans_black'); source(cv, '两家公司的隐私说明；企业数据“默认不用”，另有约定的除外', a)


def s_m10(cv, t, t0, t1):
    m1, m2, m3 = WT('m10', 'Anthropic在') - 0.12, WT('m10', '你辛苦') - 0.12, WT('m10', '这叫蒸馏') - 0.1
    if m1 <= t < m2: bgshot(cv, t, 'sv_rack', m1, m2, 0.20); quote(cv, P(56, 260), P(310, 170), P(1024, 1660), ['“竞争对手、客户或其他第三方，', '过去试过、今后还可能继续试图', '复制、蒸馏……我们模型的能力。”'], ['“…competitors, customers, or other third parties', 'have attempted in the past and will likely continue', 'to attempt to replicate, distill, extract, or', 'otherwise derive the functionality or capabilities', 'of our models…”'], 'Anthropic 招股文件 S-1/A，风险提示，2026 年 11 月', ease(lin(t, m1, m1 + 0.3)), t, m1 + 0.1, size=P(54, 58), esize=P(38, 40), hl=(1, 2)); return
    s0 = t0 if t < m1 else m2; deep(cv, t); a = ease(lin(t, s0, s0 + 0.3)); g = ease(lin(t, WT('m10', '去教自己') - 0.2, m3 + 0.8)) if t < m1 else 1; x1, x2 = P(CX, 520), P(CX, 1400); y1, y2 = P(430, 430), P(1000, 430); R1, R2 = P(190, 230), P(150, 190)
    ring(cv, x1, y1, R1, 0.45 * t, a, 1.0, col=GOLD); label(cv, '你的模型', x1, y1, P(56, 60), WHITE, a, 'sans_black'); ring(cv, x2, y2, R2, 0.45 * t, a, 0.15 + 0.7 * g, col=mix((0.55, 0.60, 0.70), GOLD, 0.75 * g)); label(cv, '对手的模型', x2, y2, P(46, 50), WHITE, a, 'sans_black')
    A, B = ((CX, y1 + R1 + 24), (CX, y2 - R2 - 24)) if VERT else ((x1 + R1 + 30, y1), (x2 - R2 - 30, y1)); 
    for j in range(4):
        u = (t * 0.32 + j / 4) % 1.0; x, y = A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u; k = a * min(1, 5 * u, 5 * (1 - u)); L = layer(); w, h = P(36, 34), P(24, 44); rect(L, x - w, y - h, x + w, y + h, r=5); fill(cv, L, PAPER, k); L = layer(); [rect(L, x - w + 9, y - h + 9 + q * P(12, 16), x + w - 9 - 14 * (q % 2), y - h + 13 + q * P(12, 16), r=2) for q in range(P(3, 5))]; fill(cv, L, (0.45, 0.50, 0.60), k)
    label(cv, '写出来的回答', *P((CX + 70, (A[1] + B[1]) / 2), ((A[0] + B[0]) / 2, y1 - 100)), P(42, 44), GOLD_HI, a, 'sans_black', P('l', 'c')); k = ease(lin(t, m3, m3 + 0.3)) if t < m1 else 0; big(cv, '蒸馏', CX, P(1270, 780), P(110, 116), k, WHITE); label(cv, '辛苦练出来的本事，可能被抄走一部分', CX, P(1262, 790), P(52, 58), WHITE, ease(lin(t, m2 + 0.2, m2 + 0.55)), 'sans_black') if t >= m2 else None


def s_m11(cv, t, t0, t1):
    m1, m2, m3 = WT('m11', '微软投资') - 0.12, WT('m11', '可它的办公') - 0.12, WT('m11', 'Anthropic的招股书') - 0.12
    if t < m1: deep(cv, t, (0.045, 0.085, 0.115)); a = ease(lin(t, t0, t0 + 0.3)); L1, L2 = bypass(cv, t, a, 1, ease(lin(t, t0 + 0.2, m1 - 0.2)), on1=0.25); lab2(cv, L1, L2, a * 0.4, a); return
    if t < m2: cut(cv, t, [(m1, 'ms_aerial', dict(z=(1.02, 1.12)))], m2); lower(cv, ease(lin(t, m1 + 0.15, m1 + 0.45)), '微软投资了 OpenAI'); return
    if t >= m3: bgshot(cv, t, 'of_tab', m3, t1, 0.20); quote(cv, P(56, 260), P(330, 190), P(1024, 1660), ['“模型表现哪怕只是略微变差，', '或者响应慢了一点，客户就可能', '减少使用，或者转向竞争对手。”'], ['“Even minor degradations in model performance', 'or increases in response latency could cause', 'customers to reduce usage or switch', 'to competitors.”'], 'Anthropic 招股文件 S-1/A，2026 年 11 月', ease(lin(t, m3, m3 + 0.3)), t, m3 + 0.1, size=P(54, 60), esize=P(40, 42), hl=(2,)); return
    bgshot(cv, t, 'of_woman', m2, m3, 0.20); a = ease(lin(t, m2, m2 + 0.25)); x0, y0, x1, y1 = P((90, 300, 990, 1080), (420, 140, 1500, 720)); card(cv, x0, y0, x1, y1, PAPER, a, None, r=24); L = layer(); rect(L, x0, y0, x1, y0 + 76, r=24); rect(L, x0, y0 + 40, x1, y0 + 76); fill(cv, L, (0.20, 0.34, 0.60), a); label(cv, '办公助手（自绘示意）', x0 + 30, y0 + 38, 32, WHITE, a, 'sans_bold', 'l', shadow=0); r = np.random.default_rng(5); L = layer()
    for i in range(P(5, 4)): rect(L, x0 + 50, y0 + 120 + i * 48, x0 + 50 + (x1 - x0 - 100) * r.uniform(0.55, 0.98), y0 + 138 + i * 48, r=8)
    fill(cv, L, (0.72, 0.75, 0.80), a); ys = y0 + P(470, 380); label(cv, '用哪个模型？', x0 + 42, ys, P(46, 44), INKD, a, 'sans_black', 'l', shadow=0); k = ease(lin(t, WT('m11', '也加上') - 0.1, WT('m11', '也加上') + 0.3)); pick_ = 0.5 - 0.5 * math.cos(clamp((t - WT('m11', '让企业') + 0.1) / 1.2) * math.pi); w = (x1 - x0 - 130) / 2; hy = ys + P(70, 56)
    for i, (nm, c, kk) in enumerate((('OpenAI 的模型', OAC, 1), ('Claude', ANC, k))): xx = x0 + 50 + i * (w + 30); on = (1 - pick_) if i == 0 else pick_; card(cv, xx, hy, xx + w, hy + P(140, 120), mix((0.88, 0.89, 0.92), c, 0.25 + 0.35 * on), a * kk, c, r=18, w=5, glow=0); label(cv, nm, xx + w / 2, hy + P(70, 60), P(46, 46), INKD, a * kk, 'sans_black', shadow=0)
    label(cv, '让企业自己挑', CX, P(1190, 808), P(64, 62), WHITE, a * reveal(t, 'm11', '让企业'), 'sans_black')


def s_m12(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('m12', '数据，确实') - 0.12, WT('m12', '但三种') - 0.12, WT('m12', '第三种最') - 0.1, WT('m12', 'ChatGPT也') - 0.12
    if t < m2: cut(cv, t, [(t0, P('code_v', 'desk_code'), {}), (t0 + 2.6, P('desk_code', 'prog_hand'), dict(off=2.0))], m2); lower(cv, ease(lin(t, m1 + 0.1, m1 + 0.4)), '数据，确实是重要原因', 'Claude 会写代码'); return
    deep(cv, t); a, b = xfade(t, m4 + 0.1, 0.4); en = ease(lin(t, m2, m2 + 0.25))
    if a > 0.003:
        k3 = ease(lin(t, m3, m3 + 0.35)); tiers(cv, t, a * en, (1, 1, 1), (1 - 0.7 * k3, 1 - 0.7 * k3, 0.15 + 0.85 * k3), (1, 1, 0.0)); i = 2; y0, h = P(230 + 624, 148 + 452), P(274, 200); yr = y0 + P(196, h / 2); q = a * k3
        for j, (nm, c) in enumerate((('OpenAI', OAC), ('Anthropic', ANC))): x = P(130 + j * 450, 1080 + j * 330); ring(cv, x, yr, P(34, 40), 0.5 * t, q, 1, w=7, col=c, head=False); label(cv, nm, x + P(48, 54), yr, P(38, 38), c, q, 'sans_black', 'l')
    if b > 0.003: two(cv, t, b, y=P(560, 410), R=P(190, 210)); label(cv, '12 亿人在用', P(290, 560), P(860, 730), P(52, 52), OAC, b, 'sans_black'); label(cv, '也没有把别人甩开', CX, P(1050, 840), P(72, 70), WHITE, b * reveal(t, 'm12', '也没有让'), 'sans_black')


def s_m13(cv, t, t0, t1):
    m1, m2, m3, m4 = WT('m13', '要等到') - 0.12, WT('m13', '到今天') - 0.12, WT('m13', '数据让它们') - 0.12, WT('m13', '但还没有') - 0.1; deep(cv, t); a = ease(lin(t, t0, t0 + 0.3)); y, R = P(470, 380), P(150, 160); xs = P((300, 780), (620, 1300)); q = seq(t, [m1 + 0.1, m3 + 0.1], 0.36); two(cv, t, a, y=y, R=R, xs=xs, spd=0.45 if t < m3 else 0.75, size=P(46, 48)); oa, ob = P((490, 330), (720, 285)); L = layer(); n = 44
    for i in range(n):                                            # 外圈：“别人追不上”还是虚线
        a0, a1 = i / n * 2 * math.pi + t * 0.05, (i + 0.5) / n * 2 * math.pi + t * 0.05; line(L, (CX + oa * math.cos(a0), y + ob * math.sin(a0)), (CX + oa * math.cos(a1), y + ob * math.sin(a1)), 5)
    stroke_layer(cv, L, GOLD, a * (0.35 + 0.25 * math.sin(t * 2)), glow=0.4); yk = P(930, 735)
    label(cv, '外面这一圈：别人追不上', CX, yk, P(56, 56), GOLD, a * q[0], 'sans_black') if q[0] > 0 else None
    if q[1] > 0.003:
        for i, (s, w_) in enumerate((('攒不出来', '对手攒不出来'), ('抄不走', '也抄不走'), ('舍不得换', '客户因此'))):
            k = reveal(t, 'm13', w_) * q[1]; x, yy = P(CX, 440 + i * 520), P(880 + i * 124, 740); w = P(700, 460); h = P(100, 96); done = ease(lin(t, m2 + i * 0.2, m2 + 0.3 + i * 0.2)); card(cv, x - w / 2, yy - h / 2, x + w / 2, yy + h / 2, mix(GOLD, INK, 0.86), 0.95 * k, mix(GOLD, LINE, 0.4), r=h / 2, glow=0.2); label(cv, s, x - w / 2 + 40, yy, P(50, 48), WHITE, k, 'sans_black', 'l'); label(cv, '还没证明', x + w / 2 - 36, yy, P(40, 36), GOLD, k * done, 'sans_black', 'r')
    if q[2] > 0.003: label(cv, '跑得更快：有', CX, P(930, 730), P(66, 62), GRN, q[2], 'sans_black'); label(cv, '别人追不上：还没有', CX, P(1050, 826), P(66, 62), GOLD, q[2] * ease(lin(t, m4, m4 + 0.3)), 'sans_black')
    label(cv, '只讲商业机制，不构成投资建议', P(50, 80) - 8, P(1338, 896), 24, MUTE, a, 'sans_med', 'l')
SRC_M1 = '图：Steve Jurvetson / TED、TechCrunch · 维基共享资源；周活：雅虎财经 2026-11-10'
