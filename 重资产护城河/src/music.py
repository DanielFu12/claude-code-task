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
END = tl.SE('z4') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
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


CHAPKEY = {'a1': '先看要花多少钱', 'b1': '再造很难', 'c1': '难再造', 'g1': '身边的例子', 'f1': '老周怕的', 'v1': '以后再听说', 'z1': '现在，可以'}


def knock(t, v=88, n=1, gap=0.16):
    """积木落桌 / 碰撞：木鱼两声 + 一点低音（和三维镜头里落点对齐）"""
    for i in range(n): drum(76, t + i * gap, v - 8 * i, 0.1); drum(77, t + i * gap + 0.05, v - 18 - 8 * i, 0.1); drum(41, t + i * gap, 40, 0.15)


def twinkle(t0, t1, n, lo=74, v=46, scale=(0, 3, 5, 7, 10)):
    """灯一盏盏亮起来：钢片琴上行，间隔均匀"""
    for i in range(n):
        t = t0 + (t1 - t0) * i / max(1, n - 1); p = lo + 12 * (i // 5) + scale[i % 5]; note('celesta', min(p, 96), t, t + 0.7, v - 6 * (i % 2))


def chime(items, ps=(74, 77, 81, 86, 89), v=54, dr=66):
    """列举：每个词一声钢片琴 + 一记轻通鼓"""
    for k_, (l_, w) in enumerate(items):
        t = tl.WT(l_, w); note('celesta', ps[k_ % len(ps)], t, t + 1.2, v); drum((41, 43, 45, 47)[k_ % 4], t, dr, 0.2)


def fall(t, n=8, v=46):
    """灯灭 / 掉下来：钢片琴下行"""
    for i in range(n): note('celesta', (89, 86, 84, 81, 77, 74, 72, 69)[i % 8], t + i * 0.14, t + i * 0.14 + 0.6, v)


# ─────────────────────────── 本期声音母题：一座桥 ───────────────────────────
# 旋律像走一段桥：一步步上到桥中间，再慢慢落到对岸；低音拨弦是钢索，车轮压过桥面接缝是“咚哒”两下，
# 造东西是铆钉锤，收钱是清脆的两声；讲到“变旧”时往下落，讲到“对岸有人”时全体奏出主旋律。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, trumpet=56, mbox=10, vibes=11)
THEME = [(0, 62, 1), (1, 65, 1), (2, 69, 1.5), (3.5, 72, .5), (4, 74, 2), (6, 77, 1), (7, 74, 1), (8, 76, 1.5), (9.5, 77, .5), (10, 74, 1), (11, 72, 1), (12, 69, 1), (13, 67, 1), (14, 69, 2)]
PRT = ['Dm', 'Bb', 'C', 'F']; SFX = []      # (时刻, 种类, 音量, 时长)


def tune(t0, name, tr=0, v=60, a=0, b=16, major=False):
    """某件乐器拉主旋律的第 a–b 拍。major=True → D 大调（F→F#、C→C#、Bb→B）"""
    up = {5: 1, 0: 1, 10: 1}
    for s, p, d in THEME:
        if a <= s < b: q = p + (up.get(p % 12, 0) if major else 0) + tr; note(name, q, t0 + (s - a) * BEAT, t0 + (s - a + d * 0.96) * BEAT, v)


SEC = (('violin', 12, 58), ('viola', 0, 54), ('flute', 12, 46), ('clar', 0, 44), ('cello', -12, 58), ('horn', 0, 44))
def ensemble(t0, a=0, b=16, v=0, major=False, n=6):
    for nm, tr, vv in SEC[:n]: tune(t0, nm, tr, vv + v, a, b, major=major)


def cable(t, v=60, lo=38):
    """一根根钢索被拨响：低 → 高"""
    for i, p in enumerate((0, 7, 12, 15, 19, 24)): note('harp', lo + p, t + .07 * i, t + 1.8 + .07 * i, v - 3 * i)
def rivet(t, n=3, gap=0.21, g=0.6):
    for i in range(n): SFX.append((t + i * gap, 'rivet', g * (1 - .12 * i), 0.5))
def wheels(t0, t1, every=0.95, g=0.5):
    """车轮压过桥面接缝"""
    t = t0
    while t < t1: SFX.append((t, 'joint', g, 0.4)); t += every
def stampf(t, g=0.8): SFX.append((t, 'stamp', g, 0.35)); drum(41, t, 74, 0.2); note('celesta', 86, t + .02, t + 1.0, 44)
def coin(t, v=60):
    """钱：清脆的两声"""
    note('celesta', 98, t, t + 1.2, v); note('vibes', 86, t + .02, t + 1.4, v - 12)
def rise(t, d=1.4, n=9, v=46):
    for i in range(n): tt = t + d * i / n; note('harp', (62, 65, 69, 72, 74, 77, 81, 84, 86, 89)[i % 10], tt, tt + 1.0, v + 1.5 * i)
def wind(t0, t1, g=0.6): SFX.append((t0, 'wind', g, t1 - t0))
def water(t0, t1, g=0.5): SFX.append((t0, 'water', g, t1 - t0))
def shiphorn(t, g=0.6): SFX.append((t, 'horn', g, 2.4))
def tick(t0, t1, v=40, every=BEAT):
    t = t0
    while t < t1 - 1e-6: drum(76, t, v, 0.08); drum(77, t + every / 2, v - 10, 0.08); t += every


prD = ['Dm', 'Bb', 'Gm', 'A']; prU = ['F', 'C', 'Dm', 'Bb']; prS = ['Dm', 'C', 'Bb', 'C']
def W_(l, w, **k): return tl.WT(l, w, **k)
def run(rows):
    """逐段铺律动 + 重点字的重拍：rows=[(句号, 和弦, 强度, 力度, [(键, 字, 力度, 低频[, 和弦])])]"""
    for l, pr, lv, v, hs in rows:
        nx = _nxt.get(l); drive(tl.T(l), min(tl.T(nx) if nx else END, GATE.get(l, 1e9)), pr, lv, v)
        for h_ in hs:
            hit(h_[0], l, h_[1], h_[2], h_[3])
            if len(h_) > 4: stab(HITS[h_[0]], h_[4], max(56, h_[2] - 16))
_idl = [s['id'] for s in tl.d['segs']]; _nxt = dict(zip(_idl, _idl[1:])); GATE = {}
for _c in ('a1', 'b1', 'c1', 'g1', 'f1', 'v1', 'z1'): GATE[_idl[_idl.index(_c) - 1]] = G(_c) - 2 * BAR

# 引子：河面 + 车轮过接缝 → 两笔桥账 → 屏幕厂往下落 → 为什么 → 片名（钢索全部拨响）
note('pad', 38, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100); water(0.0, W_('o1', '它不归政府') + .5, 0.5); tune(BAR, 'clar', 0, 50, 0, 8); cable(W_('o1', '河上有一座桥') - .1, 56); wheels(W_('o1', '车开过去') - .3, tl.E('o1'), .8, .55); coin(W_('o1', '交一次钱'))
run([('o1', PRT, 1, 36, [('y1929', '一九二九年通车', 70, .35)]), ('o2', prU, 2, 38, [('buy', '大约三千万', 82, .5), ('toll', '大约有六千万', 88, .6, 'F'), ('two', '不到两年', 78, .4)]), ('o3', prD, 1, 38, [('pdp', '六点七五亿', 78, .4), ('sell', '六千四百二十万', 86, .55, 'Gm')]), ('o4', prS, 2, 38, [('up', '越来越能挣钱', 76, .4), ('down', '卖不出什么价钱', 78, .45)])])
coin(HITS['toll']); rivet(W_('o3', '开始建一条') - .1, 3, .2, .4); fall(HITS['sell'], 8); fall(W_('o5', '越用越不值钱') - .1, 6, 40)
drive(tl.T('o5'), TITLE - 2 * BAR, prU, 2, 40); hit('ask', 'o5', '反而越老越值钱', 82, .5); riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); cable(TITLE, 84, 38); cable(TITLE + .5, 66, 50); stab(TITLE, 'Dm', 92); ensemble(TITLE + 0.02, 0, 4, 14)
P1 = G('p1')

# 01 会变旧的是桥 → 再造一座越来越贵 → 织布机：26 美元 → 两个数 → HALO → 三个问题
water(P1, tl.E('p2'), .35); pad(P1, tl.T('p2'), ['Dm', 'Bb'], 32, bassname=None); tune(P1 + BAR, 'cello', -12, 54, 0, 8)
run([('p1', PRT, 1, 34, [('work', '还在干活', 72, .35)]), ('p2', prD, 1, 36, [('old', '只会更旧', 74, .4), ('what', '到底是什么', 78, .45)]), ('p3', prU, 2, 38, [('again', '再造一座', 88, .6, 'F'), ('b45', '四十五亿', 82, .5), ('x10', '十倍左右', 86, .55, 'Bb')]), ('p4', PRT, 1, 38, [('higher', '越涨越高', 78, .45)]),
     ('p5', prD, 1, 38, [('auction', '拍卖了', 70, .3), ('n50', '三千万到五千万', 78, .4), ('n16', '十六万多', 84, .5, 'Gm'), ('n26', '二十六美元', 88, .6, 'Dm')]), ('p6', prS, 1, 38, [('num1', '一个是，今天', 74, .4), ('num2', '另一个是', 74, .4), ('small', '哪个小', 84, .5, 'F')]), ('p7', prD, 1, 38, [('notmoat', '不等于护城河', 88, .6, 'Dm')]),
     ('p8', prU, 2, 38, [('halo', '叫HALO', 82, .5)]), ('p9', prS, 1, 36, [('head', '站到桥头', 80, .45)])])
drive(tl.T('p10'), G('a1') - 2 * BAR, PRT, 2, 38); rivet(HITS['again'] - .02, 4, .19, .5); rise(HITS['b45'] - .4, 1.4); knock(W_('p5', '一共只卖了') - .1, 72); fall(HITS['n16'], 6); fall(HITS['n26'], 8); coin(HITS['higher']); cable(HITS['head'], 62)
for k_, w in enumerate(('旁边，还能', '往后的人', '收来的过桥费')): t = W_('p10', w); note('celesta', (74, 77, 81)[k_], t, t + 1.3, 56); stampf(t, .5)
riser(G('a1'), 2)

# 02 第一问：铁路 → 十八年 + 八年 → 集装箱船（船笛）→ 下订单就能买到
A1 = G('a1'); pad(A1, G('b1'), prD, 34, bv=38); chapter('a1', 'Dm')
run([('a1', prD, 2, 36, [('b700', '七百亿', 74, .4), ('b5000', '五千亿', 88, .6, 'Bb'), ('dec', '几十年', 74, .35)]), ('a2', PRT, 1, 36, [('line', '一条连着一条', 72, .35), ('cant', '很难再拼出', 78, .45)]), ('a3', prS, 1, 38, [('y2000', '二零零零年', 70, .35), ('vote', '全州公投', 78, .45), ('lose', '官司没有打赢', 82, .5)]),
     ('a4', prD, 1, 38, [('y2026', '二零二六年夏天', 78, .45), ('y18', '将近十八年', 86, .55, 'Dm'), ('time_', '是时间', 80, .45)]), ('a5', prU, 2, 38, [('hold', '它守得住吗', 78, .4)]), ('a6', prS, 2, 38, [('w10', '一万多美元', 80, .45), ('w17', '一千七百多', 86, .55, 'Gm')]), ('a7', prD, 1, 38, [('yard', '谁有钱', 76, .4), ('nostop', '再重，也拦不住人', 84, .5, 'Dm')])])
wheels(tl.T('a1') + 4, W_('a1', '在账本上') - .3, .62, .35); stampf(W_('a4', '审批'), .6); stampf(W_('a4', '征地'), .6); shiphorn(W_('a5', '集装箱船') - .2, .5); water(W_('a5', '集装箱船') - .5, tl.E('a5'), .45); coin(HITS['w10']); fall(HITS['w17'], 8); twinkle(W_('a6', '一条接一条') - .2, tl.E('a6'), 6)
for k_, w in enumerate(('而是地', '是许可', '是时间')): t = W_('a4', w); note('celesta', (81, 77, 74)[k_], t, t + 1.2, 54)
riser(G('b1'), 2)

# 03 第二问：老水电站（水声 + 单簧管哼主旋律）→ 屏幕厂 → 5–6 年 / 30 年 → 会锈 → 熄灭的线路
B1 = G('b1'); pad(B1, G('c1'), prU, 34, bv=36); chapter('b1', 'Dm'); water(W_('b1', '石龙坝') - .5, tl.E('b2'), .5); tune(grid(tl.T('b2')), 'clar', 0, 54, 0, 16)
run([('b1', prU, 1, 36, [('y1912', '一九一二年', 76, .4)]), ('b2', PRT, 1, 36, [('still', '还在发电', 78, .45), ('low', '往低处流', 72, .3)]), ('b3', prD, 1, 38, [('lcd', '液晶成了主流', 74, .4), ('loss', '二十一亿多', 86, .55, 'Gm')]), ('b4', PRT, 1, 38, [('cross', '今天的人也需要', 76, .4), ('that', '会不会过时', 82, .5)]),
     ('b5', prS, 2, 38, [('y30', '三十年以上', 78, .4), ('y56', '五到六年', 80, .45), ('y5', '缩短到了五年', 78, .45)]), ('b6', prU, 1, 36, [('lindy', '林迪效应', 80, .45), ('y40', '再印四十年', 74, .35)]), ('b7', prD, 1, 38, [('rust', '钢铁会锈', 84, .55, 'Dm')])])
drive(tl.T('b8'), G('c1') - 2 * BAR, prS, 2, 38); hit('r40', 'b8', '四十万公里出头', 78, .45); hit('r22', 'b8', '二十二万公里出头', 86, .55); hit('useful', 'b8', '一直有用的', 82, .45); fall(HITS['loss'], 7); fall(HITS['r22'] - .4, 8); twinkle(HITS['y30'] - .2, HITS['y30'] + 1, 6); riser(G('c1'), 2)

# 04 第三问：头十五年（低沉）→ 曲线 → 折旧 → 过桥费
C1 = G('c1'); pad(C1, G('g1'), prD, 34, bv=36); chapter('c1', 'Dm')
run([('c1', prD, 1, 34, [('crash', '刚刚崩盘', 80, .5), ('tun', '公路隧道', 74, .4), ('less', '一年比一年少', 76, .4)]), ('c2', prD, 1, 34, [('noint', '付不起利息', 86, .55, 'Gm'), ('y1944', '一九四四年', 76, .4), ('n15', '通车十五年', 80, .45)]), ('c3', PRT, 2, 38, [('young', '年轻的时候', 78, .45), ('thru', '熬不过去', 78, .45)]), ('c4', prS, 2, 38, [('m220', '两百二十亿', 88, .6, 'Bb')]),
     ('c5', prU, 1, 38, [('thenp', '当年的价钱', 74, .4), ('nowp', '今天的价钱', 80, .45)]), ('c6', prD, 1, 36, [('must', '必须比折旧多', 80, .5)]), ('c7', prS, 2, 38, [('d5', '五美元', 74, .35), ('d15', '十五美元', 84, .5, 'F'), ('low2', '高一点的', 74, .4)])])
drive(tl.T('c8'), G('g1') - 2 * BAR, PRT, 1, 38); hit('left', 'c8', '剩得下', 80, .45); hit('burden', 'c8', '剩不下', 80, .45); fall(HITS['crash'], 7); coin(HITS['y1944'], 46); rise(HITS['young'] + .4, 1.6); rivet(W_('c5', '换铁轨') - .1, 2, .24, .45); rivet(W_('c5', '换车头') - .1, 2, .24, .45); coin(HITS['d5']); coin(HITS['d15']); wheels(W_('c7', '过老桥的大卡车') - .2, W_('c7', '二零二一年') - .3, .7, .5); coin(HITS['left']); riser(G('g1'), 2)

# 05 停车场：明亮（拨弦 + 单簧管主旋律）
G1 = G('g1'); pad(G1, G('f1'), prU, 32, bv=36); chapter('g1', 'F', 0.4); tune(G1 + 4 * BAR, 'clar', 0, 56, 0, 16)
run([('g1', prU, 2, 36, [('zhou', '姓周', 70, .3)]), ('g2', prU, 1, 36, [('full', '就停满了', 78, .4), ('line2', '还磨淡了', 74, .35)]), ('g3', PRT, 1, 36, [('hard', '难。', 78, .45)]), ('g4', prU, 2, 36, [('park', '总得找个地方停', 78, .45)]), ('g5', PRT, 2, 38, [('worth', '越老越值钱', 84, .5, 'F')]), ('g6', prD, 1, 38, [('fear', '怕什么呢', 74, .4), ('leave', '医院搬走了', 84, .55, 'Dm')])])
drive(tl.T('g7'), G('f1') - 2 * BAR, PRT, 1, 38); hit('two2', 'g7', '还有两样东西', 78, .45); coin(W_('g2', '比当年贵得多')); fall(W_('g7', '只是没有人来') - .1, 7)
for lid, w in (('g3', '第一问'), ('g4', '第二问'), ('g5', '第三问')): t = tl.WT(lid, w); note('celesta', 77, t, t + 1.2, 56); knock(t, 64)
for w in ('第一件', '第二件', '第三件'): knock(W_('g6', w), 74)
riser(G('f1'), 2)

# 06 三种失去：新桥通车 → 铁钩磨断（只留低音，不渲染灾难）→ 高线铁路 → 反应堆
F1 = G('f1'); pad(F1, G('v1'), prD, 34, bv=38); chapter('f1', 'Dm', 0.4); cable(W_('f1', '新桥通车') - .1, 70); water(W_('f1', '底特律河') - .5, tl.E('f1') - 6, .35)
run([('f1', prD, 2, 36, [('open_', '新桥通车', 86, .55, 'Bb'), ('d875', '八美元七十五', 78, .45)]), ('f2', prS, 2, 38, [('q4', '四分之一', 80, .45), ('p8', '百分之八', 76, .4), ('p44', '百分之四十四', 82, .5), ('cut', '五块五', 82, .5)]), ('f3', prD, 1, 38, [('look', '看一眼旁边', 76, .4), ('timeonly', '不是永远', 84, .5, 'Dm')]),
     ('f4', prD, 1, 32, [('y1921', '一九二一年', 72, .35), ('worn', '磨断了', 80, .55), ('y97', '九十七年', 82, .5)]), ('f5', prD, 1, 34, [('bk', '申请了破产保护', 78, .5), ('care', '不等于可以不管', 82, .5)]), ('f6', prS, 1, 38, [('w2', '两节车皮', 76, .4), ('turkey', '冷冻火鸡', 74, .35)]), ('f7', prU, 1, 36, [('hl', '高线公园', 76, .35), ('none', '收不到一分钱', 78, .4)]), ('f8', prS, 2, 38, [('close', '关掉了', 78, .5), ('ms', '微软签下', 86, .55, 'Bb')])])
drive(tl.T('f9'), G('v1') - 2 * BAR, PRT, 2, 38); hit('changed', 'f9', '变的是要用电的人', 80, .45); coin(HITS['cut']); fall(HITS['turkey'], 6); tune(grid(tl.T('f7')), 'flute', 0, 46, 0, 12); wheels(W_('f6', '最后一趟车') - .2, HITS['turkey'], .62, .4); twinkle(HITS['ms'], HITS['ms'] + 1.4, 8)
for w in ('看旁边', '看对岸', '看有没有人'): t = W_('f9', w); note('celesta', 79, t, t + 1, 54); drum(43, t, 68, .2)
riser(G('v1'), 2)

# 07 清单
V1 = G('v1'); pad(V1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(V1, G('z1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v1', '第一，'), ('v2', '第二，'), ('v3', '第三，'))): t = tl.WT(l_, w); note('celesta', (72, 74, 77)[k_], t, t + 1.2, 54); stampf(t, .55)
for k_, w in enumerate(('要地', '要许可', '要等上')): t = tl.WT('v1', w); drum((41, 43, 45)[k_], t, 72, 0.2); note('celesta', (74, 77, 81)[k_], t, t + 1, 50)
hit('price', 'v4', '价钱', 82, .5); hit('n30', 'v4', '三十亿美元', 84, .5); hit('y50', 'v4', '五十年', 86, .55); twinkle(W_('v4', '一年六千万'), HITS['y50'], 20, v=38); hit('self', 'v5', '一直在练它', 78, .4); riser(G('z1'), 2)

# 08 答案：转 D 大调；桥还在，对岸有人要去
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z4 = grid(tl.S('z4') - 0.1); pad(Z1, END, prZ, 44); arp(Z1, tl.T('z3'), prZ, 40, lo=62, step=BEAT / 4); drive(Z1, Z4, prZ, 2, 38); chapter('z1', 'D', 0.5)
hit('why', 'z1', '越老越值钱', 82, .5); hit('wait', 'z2', '二十多年', 78, .45); hit('nomoat', 'z3', '重，不是护城河', 86, .55); hit('nomoat2', 'z3', '老，也不是', 84, .5); water(tl.T('z2'), tl.E('z2'), .4); wheels(W_('z2', '一直要过来') - .2, W_('z2', '也是一直'), .7, .45); rivet(W_('z2', '有人在修它') - .1, 3, .22, .45); stab(HITS['nomoat'], 'Bm', 66)
drive(Z4, END, prZ, 3, 40); ensemble(Z4, 0, 14, 6, major=True); cable(W_('z4', '越来越值钱'), 70, 38); hit('hard2', 'z4', '很难再造一座', 84, .5); water(tl.T('z4'), END + .4, .5); wheels(W_('z4', '而对岸') - .2, END, .7, .5); t_last = hit('last', 'z4', '一直有人要去', 108, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 92); cable(t_last, 84, 38)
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
# 实景音效单独一条（混音时少压一点）：盖章、车轮过接缝、铆钉锤、船笛、河水、风
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'stamp': x = bp(w, 90, 420) * np.exp(-tt * 26) * 1.2 + 0.6 * np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 28) + bp(w, 1200, 3200) * np.exp(-tt * 90) * 0.35
    elif kd == 'joint':     # 前后轮先后压过桥面接缝：两下闷响
        x = 0
        for d_, q_ in ((0.0, 1.0), (0.13, 0.75)): z = np.clip(tt - d_, 0, None); on_ = tt >= d_; x = x + on_ * q_ * (np.sin(2 * np.pi * 78 * z) * np.exp(-z * 30) * 0.9 + bp(w, 140, 700) * np.exp(-z * 46) * 1.1)
        pan = 0.5 + r2.uniform(-.14, .14)
    elif kd == 'rivet':     # 铆钉锤：几个不成整数比的低频金属泛音，衰减快，不刺耳
        x = sum(q_ * np.sin(2 * np.pi * f_ * tt) * np.exp(-tt * k_) for f_, q_, k_ in ((523, .5, 14), (1187, .30, 20), (1874, .16, 28), (2690, .07, 40))) + bp(w, 300, 1800) * np.exp(-tt * 85) * 1.1
        pan = 0.5 + r2.uniform(-.12, .12)
    elif kd == 'horn':      # 远处的船笛
        x = sum(q_ * np.sin(2 * np.pi * f_ * tt) for f_, q_ in ((110, .5), (110.7, .4), (165, .24), (220, .16), (330, .06))) * np.minimum(1, tt / .35) * np.minimum(1, (du - tt) / .9) * 0.5
    elif kd == 'water':     # 河面：慢慢起伏的低频水声
        m = 0.62 + 0.38 * np.sin(2 * np.pi * 0.17 * tt) * np.sin(2 * np.pi * 0.071 * tt + .8); x = (bp(w, 240, 900) * 0.36 * m + bp(w, 900, 2400) * 0.10 * m * m) * np.minimum(1, tt / 1.3) * np.minimum(1, (du - tt) / 1.4)
    else:
        m = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt + 1) * np.sin(2 * np.pi * 0.11 * tt); x = (bp(w, 160, 520) * 0.8 + bp(w, 520, 1200) * 0.28 * m) * m * np.minimum(1, tt / 1.2) * np.minimum(1, (du - tt) / 1.4) * 0.55
    i0 = int(t * SR); m_ = min(N, i0 + n) - i0
    if i0 >= 0 and m_ > 0: sx[i0:i0 + m_, 0] += (x * g * 2 * (1 - pan))[:m_]; sx[i0:i0 + m_, 1] += (x * g * 2 * pan)[:m_]
sx = lp(sx, 6500, 2); wet = np.stack([fftconvolve(sx[:, k], ir[:, k])[:N] for k in range(2)], 1); sx = 0.9 * sx + 0.18 * wet
sf.write(os.path.join(WORK, 'sfx.wav'), (sx * 0.55).astype(np.float32), SR)
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
