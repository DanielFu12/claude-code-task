"""第五章 · 真正可以复制的（逆向思考、失败条件、核心结论）"""
from common import *  # noqa


def rot_text(cv, s, x, y, size, fnt, ang, col, a):
    m, base, w, h = text_mask(s, fnt, size)
    M = cv2.getRotationMatrix2D((m.shape[1] / 2, m.shape[0] / 2), ang, 1.0)
    rm = cv2.warpAffine(m, M, (m.shape[1], m.shape[0]))
    cv.over(np.asarray(col, np.float32), rm * a, x - m.shape[1] / 2, y - m.shape[0] / 2)


def shot_ch5(cv, t):
    # ---- s43：反过来想
    t0, t1 = S('s43') - 0.5, S('s44') + 0.1
    a = env(t, t0, t1, 0.4, 0.3)
    if a > 0:
        p = t - t0
        ang = 180 * (1 - eio((p - 0.6) / 1.2))
        blk = at(cv, (40, 560, 1040, 1140), FB, s=1); blk.__enter__()     # 横版：整组居中
        clear_glow(cv, 60, 560, VW - 60, 680, a)
        rot_text(cv, 'Invert, always invert.', CX, 620, 64, 'typewriter', ang, GOLD_L, a)
        cv.text('反过来想，总是反过来想。', CX, 760, 56, 'serif_black', col=CREAM, a=a * eo((p - 1.8) / 0.5))
        cv.text('数学家雅可比的名言 · 芒格常引用（1996）', CX, 840, 26, 'sans_light', col=GREY, a=a * eo((p - 2.0) / 0.5))
        k = eo((p - 2.8) / 0.5)
        cv.text('什么会让这笔投资失败？', CX, 1100, 52, 'sans_bold', col=WHITE, a=a * k)
        blk.__exit__(None, None, None)
    # ---- s44：四种失败
    t0, t1 = S('s44') - 0.2, S('s45') + 0.1
    a = env(t, t0, t1, 0.3, 0.3)
    if a > 0:
        p = t - t0
        items = [('买得太贵', '再好的公司，价格也有上限'), ('借钱，被迫卖出', '杠杆让你等不到回报'),
                 ('恐慌中离场', '在最低点交出筹码'), ('护城河被攻破', '基本面真的变了')]
        blk = at(cv, (60, 440, 1040, 1060), FB, s=1.15); blk.__enter__()    # 横版：2×2 放大居中
        for i, (h1, h2) in enumerate(items):
            x = 290 + (i % 2) * 500; y = 560 + (i // 2) * 360
            ti = 0.2 + i * 1.25
            k = eo((p - ti) / 0.4)
            cv.text(f'0{i + 1}', x - 200, y - 95, 30, 'oswald', col=RED, a=a * k, anchor='l')
            cv.line((x - 200, y - 70), (x - 200 + 400 * k, y - 70), RED * 0.7, a * k, 2)
            cv.text(h1, x - 200, y - 10, 50, 'serif_black', col=CREAM, a=a * k, anchor='l')
            cv.text(h2, x - 200, y + 60, 26, 'sans_light', col=GREY, a=a * k, anchor='l')
            ks = eio((p - ti - 0.5) / 0.4)
            if ks > 0:
                tw = text_size(h1, 'serif_black', 50)[0]
                cv.line((x - 205, y - 10), (x - 205 + (tw + 10) * ks, y - 10), RED, a, 4)
        blk.__exit__(None, None, None)
    # ---- s45 + 停顿：1996 年的提醒
    quote_card(cv, 'q1996', t, S('s45') - 0.3, S('s46') + 0.1, cy=820, en_size=40, cn_size=46)
    # ---- s46：核心结论
    t0, t1 = S('s46') - 0.3, S('s47') + 0.1
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        x0, x1, y0, y1 = 120, 820, 560, 1080                       # 右侧留出标签位置
        blk = at(cv, (100, 480, 1000, 1140), LB); blk.__enter__()       # 横版：示意图在左栏，两句结论在右栏
        xs = np.linspace(x0, x1, 400)
        u = (xs - x0) / (x1 - x0)
        val = y1 - (u ** 1.5) * (y1 - y0) * 0.9
        price = val + 70 * np.sin(u * 23) * np.cos(u * 7) + 40 * np.sin(u * 51)
        n = max(2, int(400 * eio((p - 0.2) / 3.0)))
        cv.poly(np.stack([xs[:n], price[:n]], 1), GREY, a * 0.8, 2)
        cv.poly(np.stack([xs[:n], val[:n]], 1), GOLD, a, 5)
        if n > 380:
            cv.text('内在价值', xs[-1] + 26, val[-1] - 24, 34, 'sans_bold', col=GOLD, a=a, anchor='l')
            cv.text('股价', xs[-1] + 26, val[-1] + 26, 28, 'sans_med', col=GREY, a=a, anchor='l')
        cv.text('示意图', x1, y1 + 40, 20, 'sans_light', col=DIM, a=a, anchor='r')
        blk.__exit__(None, None, None)
        with at(cv, (180, 290, 900, 370), (990, 380, 1840, 460)):
            cv.text('长期持有本身并不创造价值', CX, 330, 56, 'serif_black', col=CREAM, a=a * eo(p / 0.5))
        with at(cv, (130, 1160, 950, 1240), (990, 540, 1840, 620)):
            cv.text('创造财富的，是企业持续增长的内在价值', CX, 1200, 44, 'serif_black', gold=True, a=a * eo((p - 2.6) / 0.6), glow=0.25)
    # ---- s47：三个能力
    t0, t1 = S('s47') - 0.3, S('s48') + 0.1
    a = env(t, t0, t1, 0.4, 0.4)
    if a > 0:
        p = t - t0
        g = sh('RAYS')(t=t, c=(0.5, 0.52), col=(1.0, 0.75, 0.38), k=0.16 * a, spin=t * 0.05)
        cv.img += g[..., :3]
        words = [('合理的价格', S('s47') + 0.9), ('伟大的企业', S('s47') + 2.4), ('耐心陪伴', S('s47') + 5.2)]
        blk = at(cv, (100, 540, 980, 1140), FB, s=1); blk.__enter__()
        for i, (wd, ta) in enumerate(words):
            k = eo((t - ta) / 0.5)
            cv.text(wd, CX, 620 + i * 190, 92, 'serif_black', gold=True, a=a * k, glow=0.35, scale=1.08 - 0.08 * k)
        cv.text('识别', CX - 330, 715, 30, 'sans_light', col=CREAM, a=a * eo((t - S('s47') - 2.2) / 0.5))
        cv.text('基本面未变时', CX, 1100, 30, 'sans_light', col=CREAM, a=a * eo((t - S('s47') - 5.0) / 0.5))
        blk.__exit__(None, None, None)
    # ---- s48：时间是优秀企业的朋友
    t0, t1 = S('s48') - 0.3, S('s49') + 0.3
    a = env(t, t0, t1, 0.4, 0.6)
    if a > 0:
        p = t - t0
        rng = np.random.default_rng(12)
        n = HV(700, 900); xs = rng.uniform(60, W - 60, n); sp = rng.uniform(30, 120, n)
        ys = HV(1300, 900) - (p * sp + rng.uniform(0, 900, n)) % HV(1100, 860)      # 横版：金色光点铺满整屏（屏幕坐标）
        cv.splat(xs, ys, GOLD_L, a * 0.5, glow=1.5)
        blk = at(cv, (40, 620, 1040, 1100), FB, s=1); blk.__enter__()
        cv.text('时间，', CX, 700, 120, 'serif_black', gold=True, a=a * eo(p / 0.6), glow=0.3)
        cv.text('是优秀企业的朋友', CX, 860, 92, 'serif_black', gold=True, a=a * eo((p - 0.6) / 0.6), glow=0.3)
        clear_glow(cv, 40, 975, VW - 40, 1100, a * 0.8)
        cv.text('“Time is the friend of the wonderful business.”', CX, 1010, 34, 'typewriter', col=CREAM, a=a * eo((p - 1.2) / 0.6), shadow=0.8)
        cv.text('Warren Buffett · 2010 Chairman’s Letter', CX, 1070, 24, 'corm', col=GOLD, a=a * eo((p - 1.4) / 0.6))
        blk.__exit__(None, None, None)

    # ---- s49（第三版新增）：“如今他走了。截至2026年9月底，这4亿股可口可乐，还在伯克希尔的账上。”
    #   13F 持仓表的一行被点亮；上方小字 1930–2026
    t0, t1 = S('s49') - 0.3, CH['end'][0] + 0.15
    a = env(t, t0, t1, 0.5, 0.9)
    if a > 0:
        p = t - t0
        blk = at(cv, (100, 520, 1000, 1240), FB, s=1); blk.__enter__()
        cv.text('1930 – 2026', CX, 560, 44, 'oswald', col=GOLD, a=a * eo(p / 0.8), track=0.14)
        cv.text('伯克希尔 13F 持仓报告 · 截至 2026-09-30', CX, 700, 30, 'sans_light', col=CREAM, a=a * eo((p - 0.4) / 0.6))
        rows = [('APPLE INC', '…'), ('AMERICAN EXPRESS CO', '…'), ('ALPHABET INC', '…'), ('COCA COLA CO', '400,000,000'), ('BANK OF AMER CORP', '…')]   # 13F 按市值前五（原表名称）
        for i, (nm, sh_) in enumerate(rows):
            y = 800 + i * 100; hl = nm.startswith('COCA')
            k = eo((p - 0.6 - i * 0.12) / 0.5)
            if k <= 0: continue
            aa = a * k * (1.0 if hl else 0.28)
            if hl:
                kk = eo((t - WT('s49', '四亿股') + 0.1) / 0.5)
                cv.rrect(110, y - 42, 970, y + 42, 12, (0.18, 0.06, 0.05), a * kk * 0.9)
                cv.rrect(110, y - 42, 970, y + 42, 12, GOLD, a * kk, fill=False, th=2)
            cv.text(nm, 150, y, 34, 'oswald', col=GOLD_L if hl else GREY, a=aa, anchor='l', track=0.04)
            cv.text(sh_, 930, y, 34, 'oswald', col=GOLD_L if hl else GREY, a=aa, anchor='r')
        blk.__exit__(None, None, None)
        source(cv, '伯克希尔 13F-HR（SEC，2026-11-16 提交，accession 0001193125-26-463399）：可口可乐合计 400,000,000 股', a)
