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


CHAPKEY = {'m1': '冰没了', 'a1': '第一问', 'b1': '第二问', 'c1': '第三问', 'g1': '身边的例子', 'v1': '以后再看', 'z1': '现在，可以'}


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


def harpup(t, v=60, lo=38):
    """竖琴一串上行：低 → 高"""
    for i, p in enumerate((0, 7, 12, 15, 19, 24)): note('harp', lo + p, t + .07 * i, t + 1.8 + .07 * i, v - 3 * i)
def drips(t, n=3, gap=0.5, g=0.6):
    """水滴：间隔略有长短"""
    for i in range(n): SFX.append((t + i * gap + (.07 if i % 2 else 0), 'drip', g * (1 - .1 * i), 0.7))
def crack(t, g=0.8): SFX.append((t, 'crack', g, 1.1))
def ice(t, n=3, gap=0.4, g=0.8):
    """凿 / 锯冰：短促的敲击"""
    for i in range(n): SFX.append((t + i * gap, 'chip', g, 0.45))
def hum(t0, t1, g=0.4): SFX.append((t0, 'hum', g, max(.8, t1 - t0)))
def shutter(t, g=0.7): SFX.append((t, 'shut', g, 0.4))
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
for _c in ('a1', 'b1', 'c1', 'g1', 'v1', 'z1'): GATE[_idl[_idl.index(_c) - 1]] = G(_c) - 2 * BAR

# 引子：积木（拨弦、马林巴式的短音）→ 手机之王 → 选谁 → 片名（一滴水落下）
note('pad', 38, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100); tune(BAR, 'clar', 0, 50, 0, 8); twinkle(.6, 1.6, 5)
run([('o1', PRT, 1, 36, [('lego', '叫乐高', 72, .35), ('loss', '亏了大约', 82, .5, 'Gm')]), ('o2', prU, 2, 38, [('nok', '叫诺基亚', 74, .4), ('n32', '三十二亿', 82, .45, 'F'), ('four', '差不多就有四部', 86, .55, 'Bb'), ('king', '手机之王', 80, .45)]), ('o3', prD, 1, 36, [('pick', '你会选谁', 82, .5)]), ('o4', prS, 2, 38, [('sold', '卖给微软', 84, .55, 'Dm'), ('x13', '十三倍', 86, .5, 'F')])])
fall(HITS['loss'], 7); rise(HITS['n32'] - .3, 1.2); coin(HITS['n32'], 50); fall(HITS['sold'], 7); rise(HITS['x13'] - .2, 1.3)
for k_, w in enumerate(('有牌子', '有工厂', '有卖到')): t = W_('o5', w); note('celesta', (74, 77, 81)[k_], t, t + 1.2, 56); drum((41, 43, 45)[k_], t, 72, .2)
drive(tl.T('o5'), TITLE - 2 * BAR, prU, 2, 40); hit('ask', 'o5', '为什么今天失效了', 82, .5); crack(HITS['ask'] - .1, .7); riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); harpup(TITLE, 84, 38); harpup(TITLE + .5, 66, 50); stab(TITLE, 'Dm', 92); ensemble(TITLE + 0.02, 0, 4, 14)
P1 = G('p1')

# 01 一湖的冰：冬天的风 → 帆船 → 三天凑钱 → 机器来了 → 差距 → 一块冰
wind(P1, tl.E('p1') - 2, .45); pad(P1, tl.T('p2'), ['Dm', 'Bb'], 32, bassname=None); tune(P1 + BAR, 'cello', -12, 54, 0, 8); water(W_('p1', '装上船') - .6, W_('p2', '出发的时候'), .45); shiphorn(W_('p2', '船走了') - .2, .28)
run([('p1', PRT, 1, 34, [('tudor', '叫图德', 72, .35)]), ('p2', prU, 2, 38, [('calc', '加尔各答', 80, .45, 'F'), ('t180', '一百八十吨', 78, .4), ('half', '一多半', 80, .45), ('house', '盖一座冰库', 78, .4)]), ('p3', PRT, 1, 38, [('hard', '很难抢', 78, .45), ('king2', '冰王', 82, .5, 'F')]), ('p4', prD, 2, 38, [('mach', '机器来了', 90, .65, 'Dm'), ('y1878', '一八七八年', 76, .4), ('gone', '卖不动了', 82, .5, 'Gm')]),
     ('p5', prS, 1, 36, [('no', '没有。', 78, .4), ('city', '那座城', 80, .45)]), ('p6', prU, 2, 38, [('what', '到底是什么', 78, .45), ('gap', '是一段差距', 90, .6, 'F'), ('catch', '追上来', 82, .5)]), ('p7', PRT, 1, 36, [('ice', '一块冰', 88, .6, 'Dm'), ('warm', '一变暖', 74, .4)]), ('p8', prD, 2, 38, [('cd', '创造性破坏', 88, .6, 'Dm'), ('life', '根基和性命', 86, .55, 'Gm')])])
drive(tl.T('p9'), G('m1') - 2 * BAR, prS, 1, 38); ice(W_('p1', '锯成大块') - .1, 4, .3, .5); drips(HITS['half'] - .6, 4, .5, .7); hum(HITS['mach'] - .1, W_('p4', '又过了几年'), .5); crack(HITS['gap'], .6); crack(HITS['ice'] - .05, .9); drips(HITS['warm'], 5, .55, .7); fall(HITS['gone'], 7); drips(W_('p9', '怎么没的') - .1, 3, .5, .7)
for k_, w in enumerate(('要有湖', '要有船', '要懂得', '盖好存冰')): t = W_('p3', w); note('celesta', (72, 74, 77, 81)[k_], t, t + 1.2, 54); drum((41, 43, 45, 45)[k_], t, 68, .2)
riser(G('m1'), 2)

# 02 冰是怎么没的：敲门 → 光盘 → 门还在 → 搬走
M1 = G('m1'); pad(M1, G('a1'), prD, 34, bv=38); chapter('m1', 'Dm'); knock(W_('m1', '挨家挨户') - .1, 88, 3, .2)
run([('m1', prD, 2, 36, [('melt1', '第一种，化掉了', 84, .5), ('n11', '十一万多套', 82, .45, 'F'), ('men', '两千多名', 74, .35)]), ('m2', prS, 2, 38, [('cdrom', '推出了一张光盘', 82, .5), ('n4', '四万套', 84, .5, 'Gm'), ('wiki', '维基百科', 76, .4), ('end12', '不再印了', 84, .55, 'Dm')]), ('m3', PRT, 1, 38, [('enough', '它够用了', 80, .45), ('better', '不一定比你好', 86, .55, 'Bb')]), ('m4', prU, 2, 38, [('round_', '绕开了', 84, .5), ('dime', '一毛钱', 74, .35), ('n348', '三百四十八亿', 86, .55, 'Gm')]),
     ('m5', PRT, 1, 36, [('door', '没人过了', 78, .45)]), ('m6', prU, 2, 38, [('moved', '搬走了', 84, .5), ('iph', 'iPhone出来', 80, .45), ('scr', '屏幕里面', 80, .45)]), ('m7', prD, 2, 38, [('war', '生态系统之间的战争', 90, .6, 'Dm')])])
drive(tl.T('m8'), G('a1') - 2 * BAR, prS, 1, 38); drips(HITS['melt1'], 4, .4, .7); coin(HITS['cdrom'], 50); fall(HITS['n4'], 7); fall(HITS['n348'], 8); coin(HITS['dime'], 56); twinkle(HITS['scr'] - .1, HITS['scr'] + 1.3, 8); hit('thin', 'm8', '悄悄变薄了', 82, .5); drips(HITS['thin'], 3, .5, .7)
for k_, w in enumerate(('化掉了', '绕开了', '搬走了')): t = W_('m8', w); note('celesta', (81, 77, 74)[k_], t, t + 1.2, 54); stampf(t, .45)
riser(G('a1'), 2)

# 03 第一问：总数涨、人均掉 → 份额 → 车险 → 凿冰
A1 = G('a1'); pad(A1, G('b1'), prD, 34, bv=38); chapter('a1', 'Dm')
run([('a1', PRT, 1, 36, [('q1', '在变厚，还是', 80, .45), ('late', '最后一个才知道', 82, .5)]), ('a2', prU, 2, 38, [('n9000', '九千亿条', 78, .4), ('per', '八百零几条', 84, .5, 'Gm')]), ('a3', prS, 2, 38, [('p36', '三成多', 74, .35), ('p73', '七成多', 82, .5), ('p31', '百分之三十一', 86, .55, 'Gm')]), ('a4', PRT, 2, 38, [('back', '往后退', 84, .5, 'Dm')]),
     ('a5', prU, 1, 36, [('geico', '盖可', 74, .4), ('first', '第一个例子', 78, .4)]), ('a6', prS, 1, 38, [('box', '装一个小盒子', 78, .45), ('lateg', '动手晚了', 78, .45), ('why6', '最大的原因', 80, .45)]), ('a7', prU, 2, 38, [('m19', '亏了钱', 76, .45), ('n78', '七十八亿', 88, .55, 'F')]), ('a8', prD, 1, 38, [('butice', '可是，冰呢', 84, .55, 'Dm'), ('third', '变成了第三', 84, .5, 'Gm')]),
     ('a9', prD, 1, 36, [('two', '利润有两种', 78, .45), ('chip', '凿下一块', 88, .6, 'Dm'), ('thin2', '薄了一层', 82, .5)]), ('a10', PRT, 1, 38, [('n34', '三成多', 80, .45)])])
drive(tl.T('a11'), G('b1') - 2 * BAR, prS, 2, 38); hit('daily', 'a11', '每天都在变', 84, .5); fall(HITS['per'], 7); fall(HITS['p31'], 7); coin(HITS['n78']); rise(HITS['n78'] - .3, 1.3); drips(HITS['butice'] + .3, 4, .5, .8); ice(HITS['chip'] - .1, 3, .42, .9); [coin(W_('a9', '拿去卖的') + .22 * i, 58 - 6 * i) for i in range(3)]; crack(HITS['thin2'], .6)
riser(G('b1'), 2)

# 04 第二问：电表 → 补冰 → 加厚
B1 = G('b1'); pad(B1, G('c1'), prU, 34, bv=36); chapter('b1', 'Dm'); hum(B1 + .5, tl.E('b1'), .35)
run([('b1', prS, 1, 36, [('cost', '要花多少', 78, .45)]), ('b2', prD, 2, 38, [('fill', '叫补冰', 86, .55, 'Dm'), ('n39', '三十九亿', 80, .45), ('x3', '三倍', 82, .5)]), ('b3', prD, 1, 38, [('one', '一款手机', 80, .45), ('faster', '化得更快', 82, .5)]), ('b4', PRT, 2, 38, [('nomoat', '等于没有护城河', 92, .65, 'Dm'), ('elec', '交电费', 82, .5)]),
     ('b5', prU, 2, 38, [('thick', '叫加厚', 88, .55, 'F'), ('nowin', '都没有赢', 78, .45)]), ('b6', prS, 1, 38, [('n10k', '一万多种', 76, .4), ('back2', '放回了积木上', 82, .5, 'F')]), ('b7', prU, 2, 38, [('new_', '差不多一半是新的', 76, .4), ('y58', '一九五八年', 80, .45), ('fit', '还能拼在一起', 86, .55, 'F'), ('work', '替它干活', 80, .45)])])
drive(tl.T('b8'), G('c1') - 2 * BAR, PRT, 1, 38); hit('stop', 'b8', '要是停一年', 84, .55); hum(HITS['fill'], W_('b2', '回到诺基亚') + 3.5, .45); drips(HITS['faster'], 4, .45, .8); hum(W_('b4', '要是天天') - .2, HITS['elec'] + .3, .5); [coin(HITS['elec'] - .7 + .3 * i, 56) for i in range(4)]; knock(HITS['nowin'], 78); stampf(HITS['y58'], .5); stampf(HITS['fit'], .8); rise(HITS['fit'], 1.4)
t_ = W_('b7', '今天玩得高兴'); [note('celesta', p, t_ + .75 * i, t_ + .75 * i + 1.4, 50 + 2 * i) for i, p in enumerate((74, 76, 77, 79, 81, 84, 86, 88))]; drips(W_('b8', '马上就化') - .1, 4, .35, .8)
riser(G('c1'), 2)

# 05 第三问：顶点 → 不到十分之一 → 摊开来看 → 重新冻几块 → 会变 ≠ 护城河还在 → 提成
C1 = G('c1'); pad(C1, G('g1'), prD, 34, bv=36); chapter('c1', 'Dm')
run([('c1', prD, 1, 34, [('peak', '最高点', 78, .4), ('tenth', '十分之一', 88, .6, 'Gm')]), ('c2', prS, 1, 36, [('kod', '柯达', 76, .4), ('spread', '摊开来看', 78, .45)]), ('c3', prU, 2, 38, [('film', '叫片基', 74, .35), ('lcd', '液晶屏幕', 80, .45, 'F'), ('skin', '护肤品', 80, .45)]), ('c4', prU, 2, 38, [('third3', '三分之一', 82, .5, 'F')]), ('c5', prD, 1, 38, [('gone5', '没有留住', 82, .5), ('fresh', '重新冻了几块', 80, .45), ('gone6', '没有了', 78, .45)]),
     ('c6', PRT, 2, 38, [('neq', '不等于', 90, .6, 'Dm'), ('win', '次次都赢', 78, .45)]), ('c7', prD, 1, 38, [('n600', '五六百美元', 80, .45), ('n100', '不到一百美元', 82, .5), ('off', '解散了', 82, .5, 'Gm')])])
drive(tl.T('c8'), G('g1') - 2 * BAR, prS, 1, 38); hit('left', 'c8', '还能剩下多少', 82, .5); fall(HITS['tenth'], 9); drips(HITS['gone5'] - .2, 4, .4, .7); crack(HITS['fresh'], .8); twinkle(HITS['fresh'], HITS['fresh'] + 1.4, 8); knock(W_('c7', '上门推销') - .1, 84, 3, .2); coin(HITS['n600']); [note('celesta', p, W_('c2', '一样一样') + .4 * i, W_('c2', '一样一样') + .4 * i + 1.2, 50) for i, p in enumerate((74, 77, 81, 84))]
riser(G('g1'), 2)

# 06 照相馆：明亮（拨弦 + 单簧管主旋律），快门
G1 = G('g1'); pad(G1, G('v1'), prU, 32, bv=36); chapter('g1', 'F', 0.4); tune(G1 + 4 * BAR, 'clar', 0, 56, 0, 16)
run([('g1', prU, 2, 36, [('qin', '姓秦', 70, .3), ('only', '只有他一家', 78, .4)]), ('g2', prD, 1, 36, [('g2a', '冲胶卷，化掉了', 76, .4), ('g2b', '绕开了', 76, .4)]), ('g3', prU, 1, 36, [('g3a', '搬走了', 78, .4), ('smile', '笑出来', 80, .4, 'F')]), ('g4', prS, 1, 36, [('grad', '毕业照', 74, .35), ('told', '胶卷告诉他了', 82, .5)]), ('g5', prD, 1, 38, [('fill2', '这是补冰', 80, .5)]), ('g6', prU, 2, 38, [('again', '明年再来', 76, .35), ('y10', '第十年', 82, .45, 'F'), ('thick2', '这是加厚', 82, .5)]), ('g7', PRT, 1, 38, [('scrap', '当废铁', 78, .45), ('still', '照样有人要', 80, .45)])])
drive(tl.T('g8'), G('v1') - 2 * BAR, PRT, 2, 38); hit('door8', 'g8', '推门进来', 82, .5); shutter(W_('g1', '拍全家福') - .05); shutter(W_('g2', '拿手机一拍')); shutter(HITS['smile'] + .25); drips(HITS['g2a'] + .5, 3, .4, .6); [coin(W_('g4', '数钱') + .25 * i, 54) for i in range(3)]; fall(HITS['told'] - 1.2, 6); hum(W_('g5', '一台更快') - .2, tl.E('g5') - 1.2, .35)
for i in range(10): shutter(W_('g6', '孩子一年') + i * (W_('g6', '有的人家') + .9 - W_('g6', '孩子一年')) / 10, .42); note('celesta', (74, 76, 77, 79, 81, 82, 84, 86, 88, 89)[i], W_('g6', '孩子一年') + i * (W_('g6', '有的人家') + .9 - W_('g6', '孩子一年')) / 10, W_('g6', '孩子一年') + i * (W_('g6', '有的人家') + .9 - W_('g6', '孩子一年')) / 10 + 1, 46 + i)
bell_ = W_('g8', '推门进来') - .1; note('celesta', 93, bell_, bell_ + 1.6, 64); note('celesta', 89, bell_ + .16, bell_ + 1.8, 56)
for lid, w in (('g4', '第一问'), ('g5', '第二问'), ('g7', '第三问')): t = tl.WT(lid, w); note('celesta', 77, t, t + 1.2, 56); knock(t, 64)
riser(G('v1'), 2)

# 07 清单
V1 = G('v1'); pad(V1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(V1, G('z1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v1', '第一，'), ('v2', '第二，'), ('v3', '第三，'), ('v4', '第四，'))): t = tl.WT(l_, w); note('celesta', (72, 74, 77, 79)[k_], t, t + 1.2, 54); stampf(t, .55)
hit('refill', 'v3', '在补冰', 82, .5); hit('price', 'v4', '别忘了价钱', 82, .5); hit('yest', 'v4', '它的昨天', 86, .55); drips(HITS['price'] + 1, 4, .6, .7); hit('self', 'v5', '问问自己', 78, .4); hit('self3', 'v5', '还有人要', 80, .45)
for k_, w in enumerate(('你最拿得出手', '你每天花', '要是真有一天')): t = W_('v5', w); note('celesta', (74, 77, 81)[k_], t, t + 1.3, 54); drum((41, 43, 45)[k_], t, 72, .2)
riser(G('z1'), 2)

# 08 答案：转 D 大调
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z4 = grid(tl.S('z4') - 0.1); pad(Z1, END, prZ, 44); arp(Z1, tl.T('z3'), prZ, 40, lo=62, step=BEAT / 4); drive(Z1, Z4, prZ, 2, 38); chapter('z1', 'D', 0.5); wind(Z1, tl.E('z1') + 1, .35)
hit('why', 'z1', '为什么今天失效了', 82, .5); hit('gapz', 'z2', '那一段差距', 84, .5); hit('machz', 'z2', '造冰的机器', 76, .4); hit('inz', 'z2', '屏幕里面', 78, .45); hit('stillz', 'z2', '还是会没', 84, .5); crack(HITS['gapz'], .6); drips(HITS['stillz'] - .4, 3, .45, .7); hit('slow', 'z3', '慢慢结厚', 82, .45); crack(HITS['slow'], .8); hit('past', 'z3', '不等于将来强', 82, .5); hit('weak', 'z3', '不等于将来一直弱', 82, .5); stab(HITS['stillz'], 'Bm', 66)
drive(Z4, END, prZ, 3, 40); ensemble(Z4, 0, 14, 6, major=True); harpup(W_('z4', '早一点看出来'), 70, 38); hit('today', 'z4', '今天，它是', 84, .5); hit('melting', 'z4', '在化', 88, .5); drips(HITS['melting'] - .1, 2, .5, .9); t_last = hit('last', 'z4', '还是在结', 108, 1.0); crack(t_last + .1, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 92); harpup(t_last, 84, 38)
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
# 实景音效单独一条（混音时少压一点）：盖章、水滴、冰裂、凿冰、压缩机、快门、船笛、水、风
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'stamp': x = bp(w, 90, 420) * np.exp(-tt * 26) * 1.2 + 0.6 * np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 28) + bp(w, 1200, 3200) * np.exp(-tt * 90) * 0.35
    elif kd == 'drip':      # 一滴水：音高快速上扬的短鸣 + 很轻的水面声
        f0 = r2.uniform(620, 900); f_ = f0 * (1 + 0.55 * np.clip(tt / .07, 0, 1)); x = np.sin(2 * np.pi * np.cumsum(f_) / SR) * np.exp(-tt * 24) * np.minimum(1, tt / .003) * 0.75 + bp(w, 500, 1600) * np.exp(-tt * 60) * 0.25
        pan = 0.5 + r2.uniform(-.2, .2)
    elif kd == 'crack':     # 冰面轻响：一小串疏密不匀的脆响，带低频的一声
        x = 0.35 * np.sin(2 * np.pi * (150 - 60 * u) * tt) * np.exp(-tt * 9)
        for d_ in np.sort(r2.gamma(1.4, .13, 13)): z = np.clip(tt - d_, 0, None); f_ = r2.uniform(900, 2600); x = x + (tt >= d_) * r2.uniform(.12, .4) * np.sin(2 * np.pi * f_ * z) * np.exp(-z * 120) + (tt >= d_) * w * np.exp(-z * 420) * .10
        pan = 0.5 + r2.uniform(-.15, .15)
    elif kd == 'chip':      # 凿冰
        x = bp(w, 700, 2600) * np.exp(-tt * 55) * 1.0 + 0.4 * np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 48) + 0.3 * np.sin(2 * np.pi * 210 * tt) * np.exp(-tt * 40); pan = 0.5 + r2.uniform(-.12, .12)
    elif kd == 'hum':       # 压缩机
        x = sum(q_ * np.sin(2 * np.pi * f_ * tt + q_) for f_, q_ in ((50, .5), (100, .42), (150, .16), (200, .10))) * (1 + .12 * np.sin(2 * np.pi * 6.2 * tt)) * np.minimum(1, tt / .5) * np.minimum(1, (du - tt) / .6) * 0.5 + bp(w, 180, 700) * .05 * np.minimum(1, tt / .5) * np.minimum(1, (du - tt) / .6)
    elif kd == 'shut':      # 快门：两下轻的机械声
        x = 0
        for d_, q_ in ((0.0, 1.0), (0.085, 0.7)): z = np.clip(tt - d_, 0, None); on_ = tt >= d_; x = x + on_ * q_ * (bp(w, 900, 3600) * np.exp(-z * 120) * .8 + .35 * np.sin(2 * np.pi * 340 * z) * np.exp(-z * 70))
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
