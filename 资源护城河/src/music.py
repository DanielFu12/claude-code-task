"""原创配乐：按旁白时间线写 MIDI → FluidSynth(FluidR3 GM) 渲染 → 叠加合成低频冲击/气声 → 卷积混响。
第 09 期起按用户要求加强“唤醒感”：96 BPM（每拍 0.625 秒），全片铺一层持续律动（drive：低音弦乐八分音符固定音型 +
底鼓 + 低音通鼓过门 + 十六分音符拨弦 / 钢琴琶音，按段落分三档强度），每章前两小节弦乐与通鼓渐强（riser），
章节句首和关键数字用太鼓 + 定音鼓 + 铜管短促和弦；D 小调为主，答案段转 D 大调推到最高点。
重拍直接取旁白里某个字的发声时刻。没有镲片、没有高频扫频。
python3 src/music.py WORK → WORK/music.wav（48k 立体声）、WORK/hits.json（给画面用的重拍时刻）
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
import pretty_midi as pm
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import TL, BEAT, BAR

WORK = sys.argv[1]; tl = TL(WORK); TOTAL = tl.total
SR = 48000; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
mid = pm.PrettyMIDI(initial_tempo=96)
INS = {}


def ins(name, prog, drum=False):
    if name not in INS:
        INS[name] = pm.Instrument(program=prog, is_drum=drum, name=name); mid.instruments.append(INS[name])
    return INS[name]


def note(name, p, t0, t1, v):
    if t1 <= t0 or v <= 0: return
    ins(name, PROG[name]).notes.append(pm.Note(int(np.clip(v, 1, 127)), int(p), float(t0), float(t1)))


def cc(name, t, val, num=11):
    ins(name, PROG[name]).control_changes.append(pm.ControlChange(num, int(np.clip(val, 0, 127)), float(t)))


def ramp(name, t0, t1, v0, v1, n=24):
    for i in range(n + 1): cc(name, t0 + (t1 - t0) * i / n, v0 + (v1 - v0) * i / n)


PROG = dict(piano=0, celesta=8, strings=48, slow=49, cello=42, bass=43, pizz=45, timp=47, choir=52, horn=60,
            brass=61, pad=89, taiko=116, harp=46)
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'sus2': (0, 2, 7), 'sus4': (0, 5, 7), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14),
        'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10)}


def parse(c):
    r = c[:2] if len(c) > 1 and c[1] in '#b' else c[:1]
    return NOTE[r], QUAL[c[len(r):]]


def voicing(c, lo=50, n=4):
    r, iv = parse(c); pcs = sorted({(r + x) % 12 for x in iv}); out = []; p = lo
    while len(out) < n:
        if p % 12 in pcs: out.append(p)
        p += 1
    return out


def root(c, oct_=36):
    r, _ = parse(c); return oct_ + r


def grid(t): return round(t / BEAT) * BEAT
def bars(t0, t1, prog):
    """把和弦进行按小节铺到 [t0,t1)，返回 [(chord, s, e)]"""
    out = []; t = t0; i = 0
    while t < t1 - 1e-6:
        e = min(t + BAR, t1); out.append((prog[i % len(prog)], t, e)); t += BAR; i += 1
    return out


def pad(t0, t1, prog, v=46, lo=50, name='strings', bassname='bass', bv=None):
    for c, s, e in bars(t0, t1, prog):
        for p in voicing(c, lo): note(name, p, s, e + 0.08, v)
        if bassname: note(bassname, root(c, 38), s, e + 0.05, bv or v + 4)


def piano_motif(t0, tonic=62, v=58, major=False, step=BEAT):
    seq = [0, 7, 3, 2] if not major else [0, 7, 4, 2]
    for i, d in enumerate(seq):
        note('piano', tonic + d, t0 + i * step, t0 + i * step + step * (2.4 if i == 3 else 1.4), v - i * 3)


def arp(t0, t1, prog, v=44, lo=62, step=BEAT / 2, name='piano', pat=(0, 1, 2, 1, 3, 2, 1, 2)):
    for c, s, e in bars(t0, t1, prog):
        ps = voicing(c, lo, 4); t = s; k = 0
        while t < e - 1e-6:
            note(name, ps[pat[k % len(pat)] % 4], t, t + step * 1.6, v + (6 if k % 4 == 0 else 0)); t += step; k += 1


def ostinato(t0, t1, prog, v=50, step=BEAT / 2, name='cello', oct_=38, accent=4):
    for c, s, e in bars(t0, t1, prog):
        t = s; k = 0
        while t < e - 1e-6:
            note(name, root(c, oct_) + (12 if k % 8 == 6 else 0), t, t + step * 0.8, v + (10 if k % accent == 0 else 0))
            t += step; k += 1


def pulse(t0, t1, v=40, every=BEAT):
    """很轻的低鼓脉冲（GM 鼓：36 底鼓）"""
    t = t0
    while t < t1 - 1e-6:
        ins('drums', 0, True).notes.append(pm.Note(int(v), 36, float(t), float(t + 0.2))); t += every


def timp(t, p=38, v=90, roll=0.0):
    if roll > 0:
        n = int(roll / 0.07)
        for i in range(n): note('timp', p, t - roll + i * 0.07, t - roll + i * 0.07 + 0.1, 25 + 60 * i / n)
    note('timp', p, t, t + 2.5, v)


HITS = {}   # name -> time（画面用）
SUBS = []   # (t, gain, kind)

# ─────────────────────────── 时刻表 ───────────────────────────
TITLE = tl.SE('o5') + 0.55; HITS['title'] = TITLE
G = lambda lid: grid(tl.S(lid) - BEAT)
END = tl.SE('z2') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
LAND = grid(END + 2.25); HITS['logo_land'] = LAND
BRAND = LAND + 2 * BEAT; HITS['brand'] = BRAND
SLOGAN = BRAND + 3 * BEAT; HITS['slogan'] = SLOGAN
FADE = TOTAL - 1.8; HITS['fade'] = FADE


def hit(name, lid, word, v=80, boom=0.0, end=False):
    t = tl.WT(lid, word, end=end); HITS[name] = t
    if v: timp(t, 38, v)
    if boom: SUBS.append((t, boom, 'boom'))
    return t



def drum(p, t, v, d=0.25):
    ins('drums', 0, True).notes.append(pm.Note(int(np.clip(v, 1, 127)), int(p), float(t), float(t + d)))


def drive(t0, t1, prog, level=1, v=40):
    """持续律动：level 1 = 八分音符低音固定音型 + 每小节一记底鼓；2 = + 第三拍底鼓、第四拍后半低音通鼓、十六分音符拨弦琶音；
    3 = + 太鼓（每拍）与弦乐短促八分音符。"""
    ostinato(t0, t1, prog, v, step=BEAT / 2, name='cello', oct_=38, accent=4)
    for c, s, e in bars(t0, t1, prog):
        drum(36, s, v + 18)
        if level >= 2:
            if s + 2 * BEAT < e: drum(36, s + 2 * BEAT, v + 8)
            if s + 3.5 * BEAT < e: drum(45, s + 3.5 * BEAT, v + 4, 0.15)
        if level >= 3:
            for k in range(4):
                if s + k * BEAT < e: note('taiko', 48 if k % 2 == 0 else 45, s + k * BEAT, s + k * BEAT + 0.3, v + (16 if k == 0 else 4))
            ps = voicing(c, 50, 3); tt = s
            while tt < e - 1e-6:
                for p_ in ps: note('strings', p_, tt, tt + BEAT * 0.3, v - 2)
                tt += BEAT / 2
    if level >= 2:
        arp(t0, t1, prog, v - 8, lo=62, name='pizz', step=BEAT / 4, pat=(0, 1, 2, 3, 2, 1, 2, 3))


def riser(t1, bars_=2, v0=30, v1=96):
    """章节前的渐强：弦乐长音 + 通鼓滚奏（低 → 高）+ 气声，落在 t1。"""
    t0 = t1 - bars_ * BAR
    for p_ in voicing('A', 45, 4): note('slow', p_, t0, t1, 60)
    ramp('slow', t0, t1, v0, v1)
    n = int(bars_ * 8); 
    for i in range(n):
        tt = t0 + i * BAR * bars_ / n; drum((41, 43, 45, 47)[min(3, i * 4 // n)], tt, 30 + 60 * i / n, 0.12)
    SUBS.append((t1 - 1.6, 0.6, 'swell'))
    ramp('slow', t1, t1 + 0.05, v1, 100)


def stab(t, chord='Dm', v=74):
    for p_ in voicing(chord, 38, 3) + voicing(chord, 62, 4): note('brass', p_, t, t + BEAT * 0.9, v)
    note('taiko', 45, t, t + 0.5, v + 10)


def chapter(lid, chord='Dm', boom=0.6):
    t = tl.WT(lid, CHAPKEY[lid]); HITS['gate_' + lid] = t
    timp(t, 38, 92); stab(t, chord, 78); SUBS.append((t, boom, 'boom'))
    return t


CHAPKEY = {'a1': '比别人便宜多少', 'b1': '能便宜多久', 'c1': '好处拿得住吗', 'd1': '资源不只埋在地下', 'g1': '体检', 'f1': '也会失效', 'v1': '一张清单', 'z1': '回到片名的问题'}

# 引子 · 一桶油，两种结局：负油价一记下沉的重拍 → 破产（收紧）→ 阿美照样赚（大调一亮）→ 十倍 → 片名最大的重拍
prO = ['Dm', 'Bb', 'Gm', 'A']
note('pad', 38, 0.0, TITLE, 30); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o3'), prO, 2, 40)
hit('date', 'o1', '四月二十日', 56)
hit('neg', 'o1', '负三十七点六三美元', 84, 0.55); timp(HITS['neg'], 34, 96)
hit('pay', 'o1', '倒贴钱', 62)
hit('bust', 'o2', '接连破产', 66, 0.35)
hit('chk', 'o2', '切萨皮克能源', 58)
hit('ch11', 'o2', '破产保护', 70, 0.4)
drive(tl.T('o3'), TITLE - 2 * BAR, ['F', 'C', 'Dm', 'Bb'], 2, 42)
hit('aramco', 'o3', '沙特阿美', 62); stab(HITS['aramco'], 'F', 60)
hit('ni490', 'o3', '四百九十亿美元', 70)
hit('div750', 'o3', '七百五十亿美元', 74, 0.35)
hit('cost', 'o4', '在成本', 66)
hit('c30', 'o4', '三十美元左右', 62)
hit('c3', 'o4', '只要三美元左右', 74, 0.4)
hit('tenx', 'o5', '十倍', 84, 0.5); stab(HITS['tenx'], 'Dm', 70)
hit('why', 'o5', '天生就比别人便宜', 62)
hit('moat', 'o5', '算不算护城河', 66)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom'))
stab(TITLE, 'Dm', 92)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 排在队伍前面：柱子一根根排上来（钢片琴上行）→ 价格线落下（定音鼓）→ 价格一跌、队尾熄灭 → 李嘉图（竖琴）→ 算式 → 三个问题
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, G('a1') - 2 * BAR, prP, 1, 36)
hit('choice', 'p1', '低价是选择', 54)
hit('ability', 'p1', '低成本是能力', 58)
hit('occupy', 'p1', '而是占住的', 70, 0.35)
tq = hit('queue', 'p2', '排成一队', 0)
for i in range(8): note('celesta', (62, 65, 67, 69, 72, 74, 77, 79)[i], tq - 1.2 + i * 0.16, tq - 1.0 + i * 0.16 + 0.6, 44 + 2 * i)
hit('notenough', 'p3', '是供不上的', 56)
hit('tailon', 'p3', '也要开工', 60)
hit('stop', 'p3', '就会停产', 58)
hit('price', 'p3', '刚好不亏', 76, 0.45)
hit('thick', 'p4', '厚厚的利润', 64)
hit('even', 'p4', '刚够保本', 0)
hit('drop', 'p4', '油价一跌', 66, 0.3)
hit('tailoff', 'p4', '就是队尾', 70, 0.35)
hit('ricardo', 'p5', '大卫·李嘉图', 58)
tg = hit('grain', 'p5', '粮食不够吃', 0)
for i in range(5): note('harp', 62 + (0, 2, 5, 7, 9)[i], tg + i * BEAT / 3, tg + i * BEAT / 3 + 1.0, 44 + 2 * i)
hit('rent', 'p6', '好地的租金', 66, 0.3)
hit('relative', 'p6', '相对肥力', 70)
hit('better', 'p6', '比别人的好多少', 64)
hit('formula', 'p7', '队尾的成本', 66, 0.3)
hit('minus', 'p7', '减去你的成本', 70, 0.35)
hit('mine', 'p8', '矿山', 0); hit('office', 'p8', '写字楼', 0)
hit('bank', 'p8', '钱就是原料', 66, 0.3)
hit('scale', 'p8b', '便宜靠做大', 56)
hit('hold', 'p8b', '靠占住', 70, 0.35)
hit('cantmove', 'p8b', '搬不走你的油田', 62)
for k_, key in enumerate(('比别人便宜多少', '能便宜多久', '好处拿得住吗')):
    t = tl.WT('p9', key); HITS['ask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 58); drum(45 + 2 * k_, t, 70, 0.2)
riser(G('a1'), 2)

# 02 第一问：比别人便宜多少？阿美在队首（铜管一亮）→ 页岩（压裂：低音通鼓）→ 2020 先倒下的是队尾 → 距离缩短
A1 = G('a1'); prA = ['Dm', 'Bb', 'F', 'C']
pad(A1, G('b1'), prA, 34, name='strings', bassname='bass', bv=38)
drive(A1, G('b1') - 2 * BAR, prA, 2, 38)
chapter('a1', 'Dm')
hit('where', 'a1', '站在哪儿', 58)
hit('front', 'a2', '最前头一批', 70, 0.35); stab(HITS['front'], 'F', 60)
hit('shale', 'a3', '排在后面', 60)
hit('frac', 'a3', '压裂', 58)
hit('decline', 'a3', '掉得又快', 56)
hit('newwell', 'a3', '不停地打新井', 0)
hit('be65', 'a3', '六十五美元', 72, 0.4)
hit('crash', 'a4', '先倒下的是队尾', 74, 0.45)
hit('still', 'a4', '还在赚钱', 0)
hit('rel', 'a5', '是相对的', 58)
hit('shrink', 'a5', '就会缩短', 66, 0.3)
riser(G('b1'), 2)

# 03 第二问：能便宜多久？沙漏（竖琴下行）→ 智利铜矿（低沉、下行）→ 退到后面
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, G('c1') - 2 * BAR, prB, 2, 38)
chapter('b1', 'Dm')
hit('less', 'b1', '就少一点', 58)
hit('reserve', 'b2', '两千四百七十二亿桶油当量', 66, 0.3)
hit('fifty', 'b2', '五十多年', 70, 0.35)
hit('codelco', 'b3', '智利国家铜业公司', 60)
hit('century', 'b3', '一百多年', 0)
hit('grade', 'b3', '品位不断下降', 62)
hit('low25', 'b4', '二十五年来最低', 72, 0.4)
hit('double', 'b4', '翻了一倍多', 70, 0.35)
hit('back', 'b5', '退到后面', 66, 0.3)
hit('years', 'b5', '还剩多少年', 62)
riser(G('c1'), 2)

# 04 第三问：好处拿得住吗？巴拿马（抗议：太鼓 → 违宪一记重拍）→ 分账条（一刀一刀切走）
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('d1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, G('d1') - 2 * BAR, prC, 2, 38)
chapter('c1', 'Gm')
hit('notyours', 'c1', '不完全属于你', 60)
hit('panama', 'c2', '巴拿马', 58)
hit('inv100', 'c2', '一百亿美元', 62)
hit('fq40', 'c2', '约四成的收入', 0)
hit('protest', 'c3', '全国性的抗议', 70, 0.35)
hit('unconst', 'c3', '违宪', 84, 0.5)
hit('halt', 'c3', '随即停产', 0)
hit('talk', 'c3', '开始谈判', 56)
hit('gov', 'c4', '是政府给的', 66, 0.3)
hit('royalty', 'c5', '资源使用费', 60)
hit('higher', 'c5', '费率越高', 0)
hit('tax50', 'c5', '百分之五十的所得税', 72, 0.4)
hit('state', 'c6', '先归了国家', 64)
riser(G('d1'), 2)

# 05 钱，也是一种原料：水库注水（竖琴上行）→ 巴菲特（铜管）→ 硅谷银行（一天抽空：低沉重拍）→ 北岩（更低）
D1 = G('d1'); prD = ['Bb', 'F', 'Gm', 'A']
pad(D1, G('g1'), prD, 34, name='strings', bassname='bass', bv=38)
drive(D1, tl.T('d3'), prD, 2, 38)
chapter('d1', 'Bb')
hit('deposit', 'd1', '吸收存款', 0)
hit('spread', 'd1', '中间这一截', 66, 0.3)
hit('front2', 'd1', '站得越靠前', 60)
hit('buffett', 'd2', '巴菲特', 58); stab(HITS['buffett'], 'F', 58)
hit('lowcost', 'd2', '低成本的存款', 66)
drive(tl.T('d3'), G('g1') - 2 * BAR, ['Dm', 'Gm', 'A', 'Dm'], 3, 36)
hit('walk', 'd3', '说走就走', 62)
hit('svb', 'd3', '硅谷银行', 58)
hit('unins', 'd3', '近九成', 66)
hit('run420', 'd3', '四百二十亿美元', 80, 0.5); timp(HITS['run420'], 34, 92)
hit('seized', 'd3', '被监管部门接管了', 70, 0.35)
hit('nr', 'd4', '北岩银行', 58)
hit('borrow', 'd4', '金融市场上借来的', 62)
hit('freeze', 'd4', '市场一冻结', 70, 0.35)
hit('queue2', 'd4', '排起长队', 72, 0.4)
hit('first', 'd4', '第一次银行挤兑', 66)
for k_, key in enumerate(('比别人便宜多少', '会不会搬家', '会不会一起跑')):
    t = tl.WT('d5', key); HITS['bask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.2, 54); drum(45 + 2 * k_, t, 62, 0.2)
riser(G('g1'), 2)

# 06 中国考题：稍收（level 1），“过 / 问号”各一声
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('f1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, G('f1') - 2 * BAR, prG, 1, 36)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g8'), prG): note('horn', root(c, 50), s_, e_, 38)
chapter('g1', 'Dm', 0.4)
hit('zijin', 'g1', '紫金矿业', 58)
hit('zcost', 'g2', '二点五万元', 62)
hit('lme', 'g2', '七万多元人民币', 64)
hit('zres', 'g3', '五千六百六十万吨', 62)
hit('z17', 'g4', '十七个国家', 58)
hit('flood', 'g4', '引发涌水', 66, 0.3)
hit('cut3', 'g4', '近三成', 62)
hit('cmb', 'g5', '招商银行', 58)
hit('c117', 'g5', '百分之一点一七', 60)
hit('c007', 'g5', '百分之零点零七', 64)
hit('nim', 'g5', '净息差', 58)
hit('fixed', 'g6', '存款定期化', 60)
hit('d52', 'g6', '五成二左右', 62)
hit('retail', 'g7', '两亿多零售客户', 62)
for k_, lid in enumerate(('g2', 'g3', 'g5', 'g7')):
    t = tl.WT(lid, '基本过了'); HITS['pass%d' % k_] = t; note('celesta', 81, t, t + 1.0, 52)
for k_, lid in enumerate(('g4', 'g6')):
    t = tl.WT(lid, '打个问号'); HITS['q%d' % k_] = t; note('celesta', 70, t, t + 1.0, 50); SUBS.append((t, 0.25, 'boom'))
hit('result', 'g8', '体检结果', 62)
riser(G('f1'), 2)

# 07 队伍也会重新排：更紧（level 3），两种失效各一记更低的重拍
F1 = G('f1'); prF = ['Dm', 'Bb', 'Gm', 'A']
pad(F1, G('v1'), prF, 34, name='slow', bassname='bass', bv=38)
drive(F1, G('v1') - 2 * BAR, prF, 3, 36)
chapter('f1', 'Dm', 0.5)
for k_, (name, lid, w) in enumerate((('fail1', 'f1', '更便宜的人'), ('fail2', 'f1', '掉下来了'))):
    t = hit(name, lid, w, 0); timp(t, (38, 34)[k_], 88); SUBS.append((t, 0.45, 'boom'))
hit('tech', 'f2', '压裂技术成熟', 60)
hit('us54', 'f2', '五百四十万桶', 0)
hit('us87', 'f2', '八百七十万桶', 70, 0.35)
hit('insert', 'f3', '一插进队伍', 66, 0.3)
hit('unused', 'f3', '就用不上了', 0)
hit('opec', 'f3', '不减产', 72, 0.4)
hit('p100', 'f3', '一百美元以上', 0)
hit('p27', 'f3', '不到二十七美元', 80, 0.5)
hit('yeb', 'f4', '余额宝', 62)
hit('yeb57', 'f4', '五千七百多亿元', 70, 0.35)
hit('elsewhere', 'f4', '还有别的去处', 0)
hit('gm', 'f5', '中国国贸', 58)
hit('above', 'f5', '在地上', 0)
hit('loc', 'f5', '还有位置', 62)
hit('bj11', 'f6', '降了一成多', 66, 0.3)
hit('gm5', 'f6', '约百分之五', 68)
hit('cant', 'f6', '它也挡不住', 72, 0.4)
hit('notyou', 'f7', '不由你一个人决定', 76, 0.45)
riser(G('v1'), 2)

# 08 验证清单：level 2，三问三声 + 风险一声
V1 = G('v1'); prK = ['F', 'C', 'Bb', 'C']
pad(V1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(V1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('v1', 'F', 0.4)
for k_, (lid, key) in enumerate((('v2', '比别人便宜多少'), ('v3', '能便宜多久'), ('v4', '好处拿得住吗'), ('v5', '风险'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 54); drum(45, t, 64, 0.2)
riser(G('z1'), 2)

# 09 答案：转 D 大调，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62, step=BEAT / 4)
drive(Z1, END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
hit('answer', 'z1', '比别人便宜', 70)
for k_, w in enumerate(('更好的油田', '更富的矿', '更好的地段', '更便宜的存款')):
    t = tl.WT('z1', w); HITS['res%d' % k_] = t; note('celesta', (74, 78, 81, 86)[k_], t, t + 1.2, 56)
hit('notforever', 'z2', '不等于永远便宜', 66)
for k_, w in enumerate(('便宜得多', '便宜得久', '好处还拿得住')):
    t = tl.WT('z2', w); HITS['cond%d' % k_] = t; drum(45 + 2 * k_, t, 66, 0.2)
t_last = hit('last', 'z2', '才是护城河', 110, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 96)
for p in voicing('D', 50, 4): note('slow', p, END, TOTAL, 40)
ramp('slow', FADE - 0.5, TOTAL, 100, 0)

# ─────────────────────────── 渲染 ───────────────────────────
os.makedirs(os.path.join(WORK, 'music'), exist_ok=True)
mp = os.path.join(WORK, 'music', 'score.mid'); wp = os.path.join(WORK, 'music', 'score.wav')
for i in mid.instruments:
    if not i.is_drum and not any(c.number == 11 for c in i.control_changes): cc(i.name, 0, 100)
    i.control_changes.append(pm.ControlChange(91, 40, 0.0))  # GM 混响发送
mid.write(mp)
subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', str(SR), '-F', wp, SF2, mp], check=True, stdout=subprocess.DEVNULL)
y, sr = sf.read(wp); assert sr == SR
N = int(TOTAL * SR); y = np.pad(y, ((0, max(0, N - len(y))), (0, 0)))[:N]


def lp(x, f, o=4): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)


# 合成层：低频冲击（正弦下滑 + 轻微谐波）、气声渐强（粉噪低通到 1.2k，不刺耳）
fx = np.zeros((N, 2))
rng = np.random.default_rng(7)
for t, g, kind in SUBS:
    i0 = int(t * SR)
    if kind == 'boom':
        n = int(2.8 * SR); tt = np.arange(n) / SR
        f = 32 + 34 * np.exp(-tt * 5.5); ph = 2 * np.pi * np.cumsum(f) / SR
        s = (np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-tt * 1.6) * np.minimum(1, tt / 0.006)
        s = s * 0.55 * g
    else:  # swell：起于 t，长 1.6 秒
        n = int(1.6 * SR); tt = np.arange(n) / SR
        w = rng.standard_normal(n); w = np.cumsum(w); w -= np.convolve(w, np.ones(400) / 400, 'same')
        w = lp(w, 1200) / (np.abs(w).max() + 1e-9)
        s = w * (tt / tt[-1]) ** 2.5 * 0.16 * g
    j = min(N, i0 + n) - i0
    if j > 0: fx[i0:i0 + j] += s[:j, None]
y = y + fx

# 卷积混响（暗色厅堂，RT60 ≈ 2.4s）
n = int(2.6 * SR); tt = np.arange(n) / SR
ir = rng.standard_normal((n, 2)) * np.exp(-tt * 6.9 / 2.4)[:, None]; ir = lp(ir, 3500)
ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(y[:, k], ir[:, k])[:N] for k in range(2)], 1)
y = hp(0.82 * y + 0.30 * wet, 28)
y = lp(y, 11000, 2)
# 慢速电平均衡（3 秒窗 RMS，2:1 往中间收），再按响度归一到 −18 LUFS，软限幅
import pyloudnorm as pyln
from scipy.ndimage import uniform_filter1d, minimum_filter1d
rms = np.sqrt(uniform_filter1d((y ** 2).mean(1), int(3 * SR)) + 1e-10); db = 20 * np.log10(rms)
ref = np.median(db[db > -60]); g = np.clip(-(db - ref) * 0.5, -6, 9)
y *= (10 ** (g / 20))[:, None]
meter = pyln.Meter(SR); y *= 10 ** ((-18.0 - meter.integrated_loudness(y)) / 20)
lim = 10 ** (-2 / 20); pk = np.abs(y).max(1)
gg = minimum_filter1d(np.minimum(1, lim / np.maximum(pk, 1e-9)), 480); gg = np.convolve(gg, np.ones(480) / 480, 'same')
y *= np.minimum(gg, 1)[:, None]
sf.write(os.path.join(WORK, 'music.wav'), y.astype(np.float32), SR)
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
