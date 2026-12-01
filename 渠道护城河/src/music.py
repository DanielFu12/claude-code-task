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


CHAPKEY = {'a1': '绕得过去吗', 'b1': '谁离不开谁', 'c1': '收得有没有分寸', 'g1': '体检', 'f1': '也会失守', 'k1': '一张清单', 'z1': '回到开头的问题'}

# 引子 · 两个中间商：一开场就推着走；经销商亏损处收紧（小调下沉），App Store 抽成处一记铜管，片名最大的重拍
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, TITLE, 30); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o4'), ['Dm', 'Gm', 'Bb', 'A'], 2, 40)
hit('mid', 'o1', '中间商赚差价', 60)
hit('dealer', 'o2', '三万多家', 62)
hit('loss', 'o2', '超过一半', 74, 0.45)
hit('newcar', 'o2', '整体是亏的', 0, 0.35)
hit('gh', 'o3', '广汇汽车', 58)
hit('delist', 'o3', '退市', 70, 0.45)
drive(tl.T('o4'), TITLE - 2 * BAR, prO, 2, 42)
hit('phone', 'o4', '就在你的手机里', 60)
hit('cut25', 'o4', '百分之二十五', 72, 0.3); stab(HITS['cut25'], 'F', 62)
hit('contrast', 'o5', '四分之一', 80, 0.5)
hit('why', 'o5', '凭什么收', 66)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom'))
stab(TITLE, 'Dm', 92)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 钱沿着路往回分：钱一段段往回流（拨弦下行）→ 上限（定音鼓）→ 两张图（铺 / 守）→ 波特三条（钢片琴）→ 三个问题
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, G('a1') - 2 * BAR, prP, 1, 36)
hit('chain', 'p1', '好几道手', 56)
tb = hit('back', 'p1', '往回分', 0)
for i in range(5): note('harp', 74 - (0, 2, 5, 7, 9)[i], tb + i * BEAT / 3, tb + i * BEAT / 3 + 1.0, 46 - 2 * i)
hit('cap', 'p2', '上限', 72, 0.4)
hit('detour', 'p2', '绕路的代价', 0, 0.3)
hit('direct', 'p3', '直营店', 56)
hit('easy', 'p3', '都不难', 60)
hit('only', 'p4', '这一条路', 70, 0.35)
hit('built', 'p4', '自己修的', 60)
hit('wide', 'p5', '渠道广', 58)
hit('must', 'p5', '必经之路', 66)
hit('pu', 'p5', '靠铺', 0); hit('shou', 'p5', '靠守', 72, 0.35)
hit('porter', 'p6', '迈克尔·波特', 54)
for k_, key in enumerate(('越集中', '越没有替代品', '换掉它越难')):
    t = tl.WT('p6', key); HITS['cond%d' % k_] = t; note('celesta', (77, 81, 84)[k_], t, t + 1.4, 56)
for k_, key in enumerate(('绕得过去吗', '谁离不开谁', '收得有没有分寸')):
    t = tl.WT('p7', key); HITS['ask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 58); drum(45 + 2 * k_, t, 70, 0.2)
riser(G('a1'), 2)

# 02 第一问：绕得过去吗？运河（宽、上行）→ 机票代理（路断了，一沉）
A1 = G('a1'); prA = ['Dm', 'Bb', 'F', 'C']
pad(A1, G('b1'), prA, 34, name='strings', bassname='bass', bv=38)
drive(A1, G('b1') - 2 * BAR, prA, 2, 38)
chapter('a1', 'Dm')
hit('suez', 'a2', '苏伊士运河', 62)
hit('cape', 'a2', '好望角', 0)
hit('week', 'a2', '一到两个星期', 58)
hit('p12', 'a2', '百分之十二', 60)
hit('rev102', 'a3', '一百零二亿美元', 76, 0.4); stab(HITS['rev102'], 'F', 62)
hit('agent', 'a4', '机票代理', 56)
hit('ownroad', 'a4', '自己修了路', 62)
hit('zero', 'a4', '降到了零', 74, 0.45)
hit('broke', 'a5', '断了', 0, 0.3)
hit('platform', 'a5', '那几个平台', 58)
riser(G('b1'), 2)

# 03 第二问：谁离不开谁？沙漏（App Store 稳）→ 巨人（一记重拍、让步）→ 汽车经销商（收紧、挤压）
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, tl.T('b4'), ['F', 'C', 'Dm', 'Bb'], 2, 38)
chapter('b1', 'Dm')
hit('devs', 'b2', '数不清的开发者', 56)
hit('one', 'b2', '苹果一家', 66)
hit('giant', 'b3', '巨人', 76, 0.45)
hit('p15', 'b3', '百分之十五', 70); stab(HITS['p15'], 'Bb', 60)
hit('canpay', 'b3', '也能付费了', 0)
drive(tl.T('b4'), G('c1') - 2 * BAR, ['Dm', 'Gm', 'A', 'Dm'], 2, 40)
hit('fewbig', 'b4', '也大得多', 62)
hit('need', 'b4', '离不开对方的', 0, 0.3)
hit('war', 'b5', '价格战', 66)
hit('squeeze', 'b5', '挤到了中间', 72, 0.45)
hit('squeezed', 'b6', '被挤压的', 60)
riser(G('c1'), 2)

# 04 第三问：收得有没有分寸？两根柱子（钢片琴）→ 运河打折（松开，大调）→ 五五开（收紧）→ 自己修路（重拍）
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('g1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, G('g1') - 2 * BAR, prC, 2, 38)
chapter('c1', 'Gm')
hit('limit', 'c1', '上限', 62)
hit('build2', 'c1', '去修路', 0, 0.3)
hit('fuel', 'c2', '燃油便宜', 56)
hit('discount', 'c2', '打折', 66); stab(HITS['discount'], 'F', 58)
hit('stay', 'c2', '留在这条路上', 0)
hit('fifty', 'c3', '五五开', 72, 0.35)
hit('thirty', 'c3', '三成', 0)
hit('ownway', 'c4', '自己修路', 74, 0.4)
hit('gs', 'c4', '原神', 56)
hit('distance', 'c5', '多大的距离', 62)
riser(G('g1'), 2)

# 05 中国考题：稍收（level 1），“过 / 问号”各一声
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('f1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, G('f1') - 2 * BAR, prG, 1, 36)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g5'), prG): note('horn', root(c, 50), s_, e_, 38)
chapter('g1', 'Dm', 0.4)
hit('wx', 'g1', '新华文轩', 58)
hit('wx13', 'g1', '十三亿元', 62)
hit('single', 'g2', '单一来源', 60)
for k_, lid in enumerate(('g2', 'g4', 'g6', 'g8')):
    t = tl.WT(lid, '基本过了'); HITS['pass%d' % k_] = t; note('celesta', 81, t, t + 1.0, 52)
for k_, lid in enumerate(('g3', 'g7')):
    t = tl.WT(lid, '打个问号'); HITS['q%d' % k_] = t; note('celesta', 70, t, t + 1.0, 50); SUBS.append((t, 0.25, 'boom'))
hit('gov', 'g3', '掏钱的是政府', 58)
hit('down48', 'g4', '百分之四点八', 56)
hit('nari', 'g5', '国电南瑞', 58)
hit('blackout', 'g6', '大面积停电', 60)
hit('sgcc', 'g7', '国家电网', 0)
hit('margin', 'g8', '十二块五', 66)
hit('result', 'g9', '体检结果', 62)
riser(G('f1'), 2)

# 06 必经之路也会失守：更紧（level 3），两种失效各一记更低的重拍
F1 = G('f1'); prF = ['Dm', 'Bb', 'Gm', 'A']
pad(F1, G('k1'), prF, 34, name='slow', bassname='bass', bv=38)
drive(F1, G('k1') - 2 * BAR, prF, 3, 36)
chapter('f1', 'Dm', 0.5)
for k_, (name, lid, w) in enumerate((('fail1', 'f1', '账算反了'), ('fail2', 'f1', '规则把路拆开了'))):
    t = hit(name, lid, w, 0); timp(t, (38, 34)[k_], 88); SUBS.append((t, 0.45, 'boom'))
hit('attack', 'f2', '遭到袭击', 70, 0.4)
hit('reroute', 'f2', '绕开它', 62)
hit('half', 'f3', '少了一半', 66)
hit('rev40', 'f3', '四十亿美元左右', 0, 0.5)
hit('notback', 'f3', '还没回到危机之前', 58)
hit('rules', 'f4', '规则拆路', 64)
for k_, w in enumerate(('欧盟', '日本', '在美国')):
    t = tl.WT('f4', w); HITS['reg%d' % k_] = t; note('celesta', (69, 72, 76)[k_], t, t + 1.0, 50); drum(45 + 2 * k_, t, 62, 0.2)
hit('cn', 'f5', '在中国', 62); HITS['reg3'] = HITS['cn']
hit('notall', 'f5', '不全由守路的人说了算', 76, 0.4)
riser(G('k1'), 2)

# 07 验证清单：level 2，三问三声 + 风险一声
K1 = G('k1'); prK = ['F', 'C', 'Bb', 'C']
pad(K1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(K1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('k1', 'F', 0.4)
for k_, (lid, key) in enumerate((('k2', '绕得过去吗'), ('k3', '谁离不开谁'), ('k4', '收得有没有分寸'), ('k5', '风险'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 54); drum(45, t, 64, 0.2)
riser(G('z1'), 2)

# 08 答案：转 D 大调，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62, step=BEAT / 4)
drive(Z1, END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
hit('answer', 'z1', '凭什么收', 70)
hit('zshop', 'z1', '铺遍了全国', 0)
hit('zapp', 'z1', '谁也绕不开它', 80, 0.45); stab(HITS['zapp'], 'D', 74)
hit('leak', 'z2', '钱就留不住', 66)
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
