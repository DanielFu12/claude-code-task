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


CHAPKEY = {'a1': '别人愿意', 'b1': '容易搬走吗', 'c1': '钱，', 'g1': '三个问题讲完了', 'f1': '再说回', 'v1': '最后', 'z1': '回到开头'}


def twinkle(t0, t1, n, lo=74, v=46, scale=(0, 3, 5, 7, 10)):
    """灯一盏盏亮起来：钢片琴上行，间隔均匀"""
    for i in range(n):
        t = t0 + (t1 - t0) * i / max(1, n - 1); p = lo + 12 * (i // 5) + scale[i % 5]; note('celesta', min(p, 96), t, t + 0.7, v - 6 * (i % 2))


# 引子 · 十六个应用的手机点亮一个世界（钢片琴，一盏盏灯）；微软那一部始终不亮（下沉）→ 片名最大的重拍
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, TITLE, 30); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o2'), prO, 1, 36)
hit('sixteen', 'o1', '十六个', 62, 0.3)
twinkle(tl.WT('o1', '十六个'), tl.WT('o1', '十六个') + 1.4, 8)
drive(tl.T('o2'), tl.T('o3'), ['F', 'C', 'Dm', 'Bb'], 2, 38)
twinkle(tl.T('o2') + 0.6, tl.T('o2') + 3.6, 14)
hit('big', 'o2', '一点四万亿', 80, 0.5)
drive(tl.T('o3'), tl.T('o5'), ['Dm', 'Gm', 'Bb', 'A'], 2, 38)
hit('ms', 'o3', '微软', 58); hit('m79', 'o3', '七十九', 68, 0.35)
hit('m75', 'o4', '七十五', 80, 0.55); timp(HITS['m75'], 34, 92)
hit('gone', 'o4', '打了水漂', 64); hit('few', 'o4', '用户太少', 68, 0.3)
drive(tl.T('o5'), TITLE - 2 * BAR, ['F', 'C', 'Dm', 'Bb'], 2, 40)
twinkle(tl.T('o5') + 0.2, tl.WT('o5', '变成了') + 0.7, 10)
hit('cold', 'o5', '冷冷清清', 64, 0.3); hit('how', 'o5', '一件产品', 74, 0.4)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom')); stab(TITLE, 'Dm', 92)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 世界，是别人造出来的：录像机大战（稳步推进）→ 标准 → 生态 → 乐视（音色变暗、下沉）→ 三个问题
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, tl.T('p3'), prP, 1, 36)
drive(tl.T('p3'), tl.T('p6'), ['Dm', 'Gm', 'Bb', 'A'], 2, 38)
drive(tl.T('p6'), tl.T('p9'), prP, 1, 38)
drive(tl.T('p9'), G('a1') - 2 * BAR, ['Dm', 'Gm', 'Bb', 'A'], 2, 36)
for k_, w in enumerate(('应用', '配件', '各种服务')): t = tl.WT('p1', w); HITS['part%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.2, 52)
hit('comp', 'p2', '互补品', 66, 0.3); twinkle(tl.WT('p2', '互补品越多') - 0.1, tl.WT('p2', '互补品越多') + 2.1, 10)
hit('beta', 'p3', '一九七五', 60); hit('vhs', 'p3', '第二年', 60)
hit('forty', 'p4', '四十', 74, 0.4); hit('ten', 'p4', '十来', 60)
for k_, w in enumerate(('厂家多了', '录像机就多', '就多进', '就更愿意')): t = tl.WT('p5', w); HITS['loop%d' % k_] = t; drum((41, 43, 45, 47)[k_], t, 64, 0.2); note('pizz', (62, 65, 69, 74)[k_], t, t + 0.5, 56)
hit('sony', 'p5', '也开始', 72, 0.4)
hit('std', 'p6', '标准', 64); hit('eco', 'p6', '这就是生态', 78, 0.5); stab(HITS['eco'], 'F', 66)
hit('bring', 'p7', '人带来东西', 62)
hit('others', 'p8', '而是看', 68, 0.35)
for k_, w in enumerate(('视频', '电视', '手机', '体育', '汽车')): t = tl.WT('p9', w); drum((41, 43, 41, 43, 45)[k_], t, 56, 0.15)
hit('seven', 'p9', '七个', 66, 0.3)
hit('huafan', 'p10', '没有形成', 70, 0.35); hit('delist', 'p10', '摘牌', 80, 0.55); timp(HITS['delist'], 34, 92)
hit('spread', 'p10', '那是摊子大', 74, 0.4)
for k_, key in enumerate(('别人愿意', '造好的东西', '钱，')): t = tl.WT('p11', key); HITS['ask%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 58); drum(45 + 2 * k_, t, 70, 0.2)
riser(G('a1'), 2)

# 02 别人愿意来造吗：算账（拨弦如硬币）→ 微软点不亮（下行）→ Unity（更紧）
A1 = G('a1'); prA = ['Dm', 'Bb', 'F', 'C']
pad(A1, G('b1'), prA, 34, name='strings', bassname='bass', bv=38)
drive(A1, tl.T('a5'), prA, 2, 38); drive(tl.T('a5'), G('b1') - 2 * BAR, ['Dm', 'Gm', 'Bb', 'A'], 2, 40)
chapter('a1', 'Dm')
hit('biz', 'a1', '做生意', 60)
hit('p90', 'a2', '九成以上', 74, 0.4)
tc = tl.WT('a2', '别人有钱赚')
for i in range(6): note('pizz', (74, 77, 79, 81, 84, 86)[i], tc + i * 0.1, tc + i * 0.1 + 0.4, 48)
hit('late', 'a3', '两年多', 62); hit('less', 'a3', '用户少', 66, 0.3); hit('less2', 'a3', '应用少', 66, 0.3)
hit('money', 'a4', '花钱', 58); hit('cant', 'a4', '造不出', 72, 0.4)
hit('unity', 'a5', '它突然宣布', 62); hit('fee', 'a5', '开发者就要', 76, 0.45)
hit('ceo', 'a6', '首席执行官', 66, 0.35); hit('cancel', 'a6', '彻底取消', 72, 0.4)
for k_, (l_, w) in enumerate((('a7', '别人在你'), ('a7', '你定的规矩'))): t = tl.WT(l_, w); note('celesta', (74, 77)[k_], t, t + 1.2, 54); drum(45, t, 60, 0.2)
riser(G('b1'), 2)

# 03 容易搬走吗：搬家（拨弦流动）→ CUDA 一层层垒高（低音弦 + 太鼓）→ 开了一条缝
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, tl.T('b4'), prB, 1, 38); drive(tl.T('b4'), tl.T('b8'), ['Dm', 'Gm', 'Bb', 'C'], 2, 40); drive(tl.T('b8'), G('c1') - 2 * BAR, prB, 2, 38)
chapter('b1', 'Dm')
hit('rebuy', 'b2', '一般要重新买', 60); hit('no', 'b3', '他是不会答应', 72, 0.4)
hit('cuda', 'b4', '库达', 70, 0.35); hit('only', 'b4', '不过', 60)
hit('far', 'b5', '远远甩开', 74, 0.4)
for k_, w in enumerate(('程序库', '教程', '会用它的人')): t = tl.WT('b6', w); HITS['layer%d' % k_] = t; note('taiko', (41, 43, 45)[k_], t, t + 0.4, 78); note('cello', (38, 41, 45)[k_], t, t + 0.8, 62)
twinkle(tl.WT('b6', '一年比一年'), tl.WT('b6', '一年比一年') + 1.2, 8)
hit('dev', 'b7', '一千一百万', 80, 0.5); hit('strong', 'b7', '芯片本身够强', 60)
hit('proton', 'b8', '就能在', 66, 0.3); hit('p90b', 'b9', '将近九成', 74, 0.4); hit('crack', 'b9', '可这道门', 62, 0.3)
hit('amd', 'b10', '对手', 60); hit('tpu', 'b10', '就能在谷歌', 70, 0.35)
for k_, w in enumerate(('换个地方', '有没有人')): t = tl.WT('b11', w); note('celesta', (74, 77)[k_], t, t + 1.2, 54); drum(45, t, 60, 0.2)
riser(G('c1'), 2)

# 04 钱留在谁手里：IBM（铜管，辉煌）→ 份额下滑（低沉）→ 绕不开的那两块
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('g1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, G('g1') - 2 * BAR, prC, 2, 38)
chapter('c1', 'Gm')
hit('ibm', 'c1', 'IBM', 64); hit('intel', 'c2', '处理器', 62); hit('msft', 'c2', '操作系统', 62)
stab(tl.WT('c3', '成了行业标准'), 'Bb', 64); hit('right', 'c3', '保留了一项权利', 66, 0.3); hit('clone', 'c3', '拿过来', 70, 0.35)
hit('two', 'c4', '两成左右', 80, 0.55); timp(HITS['two'], 34, 90); hit('sold', 'c4', '卖给了', 66, 0.3)
hit('stdwin', 'c5', '标准赢了', 70, 0.35); hit('must', 'c5', '真正绕不开', 74, 0.4)
hit('keep', 'c6', '握在自己手里', 70, 0.35)
for k_, w in enumerate(('哪一块', '在不在你')): t = tl.WT('c7', w); note('celesta', (74, 77)[k_], t, t + 1.2, 54); drum(45, t, 60, 0.2)
riser(G('g1'), 2)

# 05 一张点餐码：明亮、生活气（F 大调，level 1）→ 十年前的这一天（一亮）→ 三问再走一遍
G1 = G('g1'); prG = ['F', 'C', 'Dm', 'Bb']
pad(G1, G('f1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, tl.T('g3'), prG, 1, 36); drive(tl.T('g3'), tl.T('g6'), prG, 2, 36); drive(tl.T('g6'), G('f1') - 2 * BAR, ['Dm', 'Bb', 'F', 'C'], 2, 38)
chapter('g1', 'F', 0.4)
tq = hit('scan', 'g1', '菜单就出来', 0)
for i in range(4): note('celesta', (77, 81, 84, 89)[i], tq + i * 0.07, tq + i * 0.07 + 0.6, 48)
hit('mini', 'g2', '小程序正式上线', 64); hit('ten_y', 'g2', '正好十年', 70, 0.35); hit('iph', 'g2', '第一代', 78, 0.5); stab(HITS['iph'], 'F', 68)
for k_, w in enumerate(('来吃饭的', '不用教', '忙的时候')): t = tl.WT('g3', w); note('pizz', (69, 72, 77)[k_], t, t + 0.5, 56)
twinkle(tl.WT('g3', '微信自己'), tl.WT('g3', '大多是'), 14, lo=77)
hit('stay', 'g4', '人不一定', 70, 0.35); hit('here', 'g4', '人还在', 66, 0.3)
hit('mostly', 'g5', '绝大部分', 60); hit('sum', 'g5', '加在一起', 72, 0.4)
hit('leeco', 'g6', '乐视', 58); hit('door', 'g6', '再把门打开', 66, 0.3); hit('diff', 'g6', '差别', 68, 0.35)
hit('leave', 'g7', '离开这里', 76, 0.45)
riser(G('f1'), 2)

# 06 世界也会变：转暗，灯一盏盏灭（钢片琴下行）→ 人群换地方 → 规矩被改
F1 = G('f1'); prF = ['Dm', 'Gm', 'Bb', 'A']
pad(F1, G('v1'), prF, 34, name='strings', bassname='bass', bv=38)
drive(F1, G('v1') - 2 * BAR, prF, 2, 38)
chapter('f1', 'Dm', 0.4)
td = tl.WT('f1', '生态明天')
for i in range(8): note('celesta', (89, 86, 84, 81, 77, 74, 72, 69)[i], td + i * 0.16, td + i * 0.16 + 0.6, 46)
hit('move', 'f2', '大家换了', 62); hit('zero', 'f2', '几乎要从零', 76, 0.45)
hit('rule', 'f3', '规矩被改了', 62); hit('usbc', 'f3', '充电接口', 70, 0.35); hit('shared', 'f3', '变成了', 66, 0.3)
hit('yday', 'f4', '也不会', 74, 0.45)
riser(G('v1'), 2)

# 07 验证清单：level 2，三问三声 + 三个风险 + 一句提醒
V1 = G('v1'); prK = ['F', 'C', 'Bb', 'C']
pad(V1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(V1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('v1', 'F', 0.4)
for k_, lid in enumerate(('v2', 'v3', 'v4')): t = tl.T(lid); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77)[k_], t, t + 1.2, 54); drum(45, t, 64, 0.2)
for k_, w in enumerate(('用户会不会', '规矩会不会', '自己会不会')): t = tl.WT('v5', w); HITS['risk%d' % k_] = t; drum((43, 41, 45)[k_], t, 66, 0.2)
hit('mind', 'v6', '离开这里', 70, 0.35)
riser(G('z1'), 2)

# 08 答案：转 D 大调，灯全亮，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62, step=BEAT / 4)
drive(Z1, END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
hit('let', 'z1', '而是让', 68, 0.35); twinkle(tl.WT('z1', '而是让') + 0.2, tl.WT('z1', '东西越多') + 3.0, 20, lo=74, scale=(0, 4, 7, 9, 12))
hit('noteq', 'z2', '不等于', 70, 0.35)
for k_, w in enumerate(('别人愿意', '造好的东西', '最绕不开')):
    t = tl.WT('z2', w); HITS['cond%d' % k_] = t; drum(45 + 2 * k_, t, 66, 0.2); note('celesta', (74, 78, 81)[k_], t, t + 1.2, 56)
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
