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
END = tl.SE('z7') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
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


CHAPKEY = {'a1': '第一问', 'b1': '第二问', 'c1': '第三问', 'g1': '再看看你家楼下', 'd1': '三种塌法', 'q1': '一张图', 'z1': '回到开头'}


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


# ─────────────────────────── 本期声音母题：一座石拱 ───────────────────────────
# 主旋律只有一句，五声音阶；“堆在一起”时只有零散的单音，“顶在一起”时第二件乐器晚一小节、低八度追上来（卡农），一声托着一声。
# 石头落地是闷闷的一声，落到拱上是石头碰石头，木架是木头吱呀，塌是一串滚落；答案段转 D 大调，全体奏出主旋律。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, trumpet=56, mbox=10, vibes=11, marimba=12)
THEME = [(0, 62, 1), (1, 69, 1.5), (2.5, 67, .5), (3, 69, 1), (4, 65, 1), (5, 74, 1.5), (6.5, 72, .5), (7, 69, 1), (8, 67, 1), (9, 72, 1.5), (10.5, 74, .5), (11, 72, 1), (12, 69, 1.5), (13.5, 67, .5), (14, 69, 2)]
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
def canon(t0, a=0, b=16, v=0, lead='violin', foll='cello', major=False):
    """卡农：第二件乐器晚一小节、低八度，一声托着一声"""
    tune(t0, lead, 12, 56 + v, a, b, major=major); tune(t0 + BAR, foll, -12, 60 + v, a, b, major=major)
def thud(t, g=.8): SFX.append((t, 'thud', g, 1.0))                  # 石头落地
def clack(t, n=1, gap=.4, g=.7):                                      # 石头碰石头：落到拱上
    for i in range(n): SFX.append((t + i * gap, 'clack', g, 0.5))
def creak(t, g=.5, d=1.1): SFX.append((t, 'creak', g, d))            # 木架吱呀
def rubble(t, g=.8, d=2.0): SFX.append((t, 'rubble', g, d))          # 塌：一串滚落
def alarm(t, n=4, gap=.45, v=52):
    for i in range(n): note('celesta', 81 if i % 2 else 82, t + i * gap, t + i * gap + .5, v)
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
for _c in ('a1', 'b1', 'c1', 'g1', 'd1', 'q1', 'z1'): GATE[_idl[_idl.index(_c) - 1]] = G(_c) - 2 * BAR
def marks(l, words, ps=(72, 74, 77, 81, 84, 86), v=54, f=None):
    """列举：每个词一声钢片琴 + 轻通鼓；f 再给每个词配一个实景音"""
    for k_, w in enumerate(words):
        t = W_(l, w); note('celesta', ps[k_ % len(ps)], t, t + 1.2, v); drum((41, 43, 45, 47)[k_ % 4], t, 66, .2)
        if f: f(t)

# 引子：最高的楼 → 一间大仓库 → 倒了 → 片名
note('pad', 38, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100); tune(BAR, 'horn', 0, 48, 0, 8); marks('o1', ('还不止商场', '财产保险', '房产中介', '证券公司', '信用卡'), (62, 67, 69, 65, 72), 50, lambda t: thud(t - .02, .7))
run([('o1', PRT, 1, 36, [('sears', '西尔斯', 74, .4), ('tower', '最高的楼', 80, .45, 'F')]), ('o2', prU, 2, 38, [('costco', '叫Costco', 80, .45, 'F'), ('learn', '学来的', 76, .4)]), ('o3', prD, 1, 36, [('plain', '都不稀奇', 78, .45)]), ('o4', prS, 2, 38, [('bk', '申请了破产保护', 86, .55, 'Dm'), ('b300', '三千亿美元', 88, .55, 'F')])])
rubble(HITS['bk'] - .1, .5, 1.6); coin(HITS['b300'], 56); rise(HITS['b300'] - .2, 1.2); drive(tl.T('o5'), TITLE - 2 * BAR, prU, 2, 40); hit('why2', 'o5', '反而倒了', 78, .45); hit('last_', 'o5', '最后一期', 80, .45); hit('ask', 'o5', '为什么不止一条', 82, .5)
riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); thud(TITLE, 1.0); harpup(TITLE, 84, 38); harpup(TITLE + .5, 66, 50); stab(TITLE, 'Dm', 92); ensemble(TITLE + 0.02, 0, 4, 14)
P1 = G('p1')

# 01 石拱：近两千年的桥 → 顶住 → 芒格 → 可口可乐 → 波特的账
wind(P1, tl.E('p1') - 2, .45); pad(P1, tl.T('p2'), ['Dm', 'Bb'], 32, bassname=None); tune(P1 + BAR, 'cello', -12, 56, 0, 16)
run([('p1', PRT, 1, 34, [('seg', '塞哥维亚', 72, .35), ('m28', '二十八米', 76, .4), ('y2000', '将近两千年', 84, .5, 'F')]), ('p2', prD, 1, 38, [('nofall', '为什么不塌', 78, .45), ('hold', '互相一顶', 88, .6, 'Dm')]), ('p3', PRT, 1, 34, [('leo', '合成的一股力量', 80, .5, 'F')]), ('p4', prU, 2, 38, [('tight', '挤得越紧', 82, .5), ('arch', '还是顶在一起', 88, .6, 'F')]),
     ('p5', prS, 1, 36, [('one', '都是一块石头', 78, .4), ('made', '砌成了一座拱', 86, .55, 'F')]), ('p6', PRT, 2, 38, [('munger', '查理·芒格', 74, .35), ('lolla', 'Lollapalooza', 90, .65, 'Dm'), ('sum', '合在一起', 82, .5)]), ('p7', prU, 1, 36, [('y1884', '一八八四年', 76, .4), ('t2', '两万亿美元', 84, .5, 'F'), ('all', '一起上', 80, .45)]), ('p8', prU, 2, 36, []),
     ('p9', prS, 2, 38, [('auto', '自催化反应', 84, .55, 'Dm'), ('same', '同一个方向', 86, .55, 'F')]), ('p10', prD, 1, 38, [('p90', '都是九成', 74, .35), ('p81', '八成一', 78, .4), ('p66', '六成六', 80, .45), ('p35', '三成半', 86, .55, 'Gm')]), ('p11', prD, 1, 36, [('worse', '还可能变差', 80, .45), ('alone', '孤零零', 80, .45)])])
drive(tl.T('p12'), G('a1') - 2 * BAR, prS, 1, 38); clack(W_('p2', '就会顶住右边') - .05); clack(W_('p2', '又会顶住左边') - .05); clack(HITS['hold'], 2, .22, .9); thud(W_('p4', '堆在地上'), .7); [thud(W_('p4', '一块一块') + .5 * i, .4) for i in range(2)]; clack(HITS['arch'] - .05, 1, .3, .9); canon(W_('p6', '真正巨大') - .1, 0, 8, 2)
clack(W_('p5', '把几块石头') - .1, 5, .32, .55); marks('p8', ('第一样', '第二样', '第三样', '再加上', '配方要保密'), (69, 72, 74, 77, 81), 56, lambda t: clack(t, 1, .3, .6)); twinkle(HITS['auto'] - .1, HITS['auto'] + 2.6, 12); fall(HITS['p35'], 7); thud(HITS['alone'], .7)
marks('p5', ('讲品牌', '讲规模', '讲牌照', '讲转换成本'), (62, 65, 67, 69), 48); riser(G('a1'), 2)

# 02 第一问：Costco 顶一圈 → 西尔斯连不上
A1 = G('a1'); pad(A1, G('b1'), prU, 32, bv=36); chapter('a1', 'Dm')
run([('a1', PRT, 1, 36, [('bc', '连起来', 78, .45)]), ('a2', prU, 2, 38, [('k4', '不到四千种', 82, .5, 'F'), ('low_', '进价压得低', 78, .4)]), ('a3', prU, 2, 38, [('fee', '交一笔会费', 80, .45)]), ('a4', prU, 2, 38, [('half', '一半的营业利润', 80, .45), ('loop', '顶了回来', 88, .6, 'F')]), ('a5', prD, 1, 38, [('b21', '差不多二十一块', 80, .45), ('b11', '只赚十一块', 82, .5), ('lose', '亏得越多', 84, .5, 'Gm')]),
     ('a6', prS, 2, 38, [('sams', '山姆会员店', 76, .4), ('whole', '把整座拱', 82, .5)]), ('a7', PRT, 1, 36, [('desk', '金融柜台', 78, .45)]), ('a8', prD, 1, 38, [('nolink', '连不上了', 86, .55, 'Dm'), ('nohelp', '几乎没有互相帮上忙', 82, .5)]), ('a9', prS, 2, 38, [('card', '那张信用卡', 76, .4), ('rival', '帮对手的卡赚钱', 82, .5, 'Gm'), ('b100', '一百多亿美元', 82, .5, 'F')])])
drive(tl.T('a10'), G('b1') - 2 * BAR, prD, 1, 38); hit('nohold', 'a10', '没有顶住', 86, .55); hit('fell', 'a10', '没有托住它', 84, .55); [clack(W_(l, w) - .05, 1, .3, .6) for l, w in (('a2', '都卖得特别多'), ('a2', '进价压得低'), ('a3', '所以卖得便宜'), ('a4', '会员就越来越多'), ('a4', '顶了回来'))]; canon(HITS['loop'] - .1, 0, 4, 2, 'flute'); coin(HITS['b21'], 50); coin(HITS['b11'], 50); fall(HITS['lose'], 6); coin(HITS['b100'], 52)
thud(HITS['nolink'], .8); thud(HITS['nohold'], .8); [thud(W_('a10', '一块一块分出去') + .55 * i, .5) for i in range(3)]; rubble(HITS['fell'] - .5, .45, 1.6); riser(G('b1'), 2)

# 03 第二问：木架 → 电影月票 → 微信红包
B1 = G('b1'); pad(B1, G('c1'), prD, 34, bv=36); chapter('b1', 'Dm'); creak(W_('b1', '先搭一个木架'), .6); creak(W_('b1', '木架拆掉以后') - .1, .7, 1.4)
run([('b1', prS, 1, 36, [('frame', '那就是木架', 80, .45), ('after', '会怎么样', 80, .45)]), ('b2', prU, 1, 38, [('mp', 'MoviePass', 76, .4), ('n995', '九点九五美元', 78, .4), ('loss2', '它就亏了', 84, .5, 'Gm')]), ('b3', prU, 2, 36, [('likes', '一块石头', 78, .45)]), ('b4', prD, 2, 38, [('m3', '大约三百万', 80, .45, 'F'), ('burn', '四千万美元', 84, .5, 'Gm'), ('out', '钱用光了', 82, .5), ('dead', '还是停了', 86, .55, 'Dm')]),
     ('b5', prU, 2, 36, [('hb', '发红包', 80, .45, 'F'), ('n800', '八百多万人', 78, .4), ('self', '用户自己', 78, .4)]), ('b6', prU, 2, 38, [('stick', '离不开微信', 86, .55, 'F')]), ('b7', prS, 1, 38, [('n5', '超过五亿元', 80, .45), ('rm', '一点一点拆掉', 82, .5), ('feee', '收手续费', 78, .45)]), ('b8', prU, 2, 38, [('stay', '没有走', 86, .55, 'F'), ('n6', '超过六亿个', 78, .4), ('n6b', '一天超过六亿笔', 84, .5, 'F')])])
drive(tl.T('b9'), G('c1') - 2 * BAR, prS, 1, 38); hit('burden', 'b9', '多一份负担', 80, .45); hit('force', 'b9', '多一份力气', 84, .5); clack(HITS['force'], 1, .3, .8); creak(HITS['burden'] - .1, .7); [coin(W_('b2', '把票钱付给') + .3 * i, 50) for i in range(2)]; creak(W_('b4', '担子') - .1, .8, 1.4); [coin(HITS['burn'] - .9 + .3 * i, 54) for i in range(4)]; rubble(HITS['out'] - .1, .8, 2.0); fall(HITS['dead'] - .3, 7)
twinkle(HITS['hb'], HITS['hb'] + 1.6, 9); [coin(W_('b5', '你发给我') + .35 * i, 52) for i in range(4)]; [clack(W_('b6', w) - .05, 1, .3, .6) for w in ('红包发得出去', '绑上了银行卡', '贴出了收款码', '离不开微信')]; creak(HITS['rm'] - .1, .6, 1.4); knock(HITS['rm'] + .6, 70, 2, .5); riser(G('c1'), 2)

# 04 第三问：通用电气 → 伯克希尔 → 赵州桥
C1 = G('c1'); pad(C1, G('g1'), prD, 34, bv=36); chapter('c1', 'Dm'); rubble(W_('c1', '一起往下掉') - .7, .8, 2.0)
run([('c1', prD, 1, 34, [('weak', '最要紧的那一块没了', 84, .5)]), ('c2', prU, 2, 36, [('ge', '通用电气', 76, .4), ('aaa', '三个A', 80, .45, 'F'), ('p40', '四成多', 82, .5)]), ('c3', prS, 1, 36, [('sameone', '靠着同一样', 80, .45), ('b1000', '一千亿美元', 82, .5)]), ('c4', prD, 2, 38, [('leh', '雷曼兄弟倒了', 90, .65, 'Dm'), ('loose', '那块石头，松了', 86, .55, 'Gm'), ('b30', '三十亿美元', 78, .4)]), ('c5', prD, 1, 38, [('div', '削减了', 78, .45), ('lostA', '也丢了', 84, .5, 'Gm'), ('three_', '三家公司', 78, .45)]),
     ('c6', prU, 2, 38, [('brk', '它也是一座拱', 80, .45, 'F'), ('more', '收得更多', 80, .45)]), ('c7', PRT, 1, 36, [('oxy', '氧气对于人', 86, .55, 'Dm'), ('b200', '两百亿美元', 80, .45), ('b156', '一百五十六亿', 86, .55, 'F')]), ('c8', PRT, 1, 36, [('zz', '赵州桥', 80, .45, 'F'), ('n28', '二十八道', 76, .4), ('stand', '没有倒', 84, .5, 'F')])])
drive(tl.T('c9'), G('g1') - 2 * BAR, prS, 1, 38); hit('know', 'c9', '最怕丢的', 80, .45); hit('spare', 'c9', '留一手', 84, .5); alarm(HITS['leh'] + .4, 5); [clack(W_('c2', w) - .05, 1, .3, .55) for w in ('信用评级', '借钱很便宜', '发动机的生意')]; creak(HITS['loose'] - .15, .7); clack(HITS['loose'], 1, .3, .8); fall(HITS['lostA'], 7); coin(HITS['b156'], 56); rubble(W_('c8', '西边塌了') - .1, .55, 1.5); rubble(W_('c8', '东边又塌') - .1, .5, 1.4); clack(W_('c8', '又补了回去') - .4, 3, .3, .7); clack(HITS['spare'], 1, .3, .8); tune(tl.T('c8') + BAR, 'flute', 12, 46, 0, 12)
riser(G('g1'), 2)

# 05 小区门口：明亮（马林巴拨弦 + 单簧管主旋律），门铃
G1 = G('g1'); pad(G1, G('d1'), prU, 30, bv=36); chapter('g1', 'F', 0.4); tune(G1 + 2 * BAR, 'clar', 0, 54, 0, 16); arp(G1, G('d1') - 2 * BAR, prU, 34, lo=60, step=BEAT / 2, name='marimba')
def bell(t, v=60): note('celesta', 93, t, t + 1.4, v); note('celesta', 89, t + .15, t + 1.6, v - 8)
run([('g1', prU, 2, 34, [('zhou', '老板姓周', 72, .3)]), ('g2', prD, 1, 36, [('none', '谁也没帮上谁', 82, .5, 'Gm')]), ('g3', prU, 1, 36, [('dinner', '今晚吃什么', 84, .5, 'F')]), ('g4', prU, 2, 36, [('both', '顶在了一起', 86, .55, 'F')]), ('g5', prS, 1, 36, [('halfg', '散了一半', 78, .4), ('real', '真正的客人', 82, .5, 'F')]), ('g6', prD, 1, 36, [('locker', '一排快递柜', 78, .45), ('veg', '为了菜来', 80, .45, 'F')])])
drive(tl.T('g7'), G('d1') - 2 * BAR, PRT, 2, 36); hit('helpn', 'g7', '在帮旁边', 82, .5); hit('better', 'g7', '会不会变得更好', 84, .5); marks('g1', ('代收快递', '打印复印', '代收干洗', '配钥匙', '抓娃娃机'), (69, 72, 74, 77, 81), 50, lambda t: knock(t, 60)); bell(W_('g2', '取快递的') - .3); bell(W_('g4', '来取快递') - .1); bell(W_('g4', '也会来') - .2); bell(HITS['veg'] - .5); thud(HITS['none'], .7); marks('g3', ('青菜', '豆腐', '鸡蛋'), (77, 81, 84), 56); [clack(W_('g4', w) - .05, 1, .3, .5) for w in ('顺手带把菜', '天天都新鲜', '也会来', '就又多了')]; coin(W_('g5', '卖一斤'), 50)
[knock(tl.WT(l, w), 62) for l, w in (('g4', '第一问'), ('g5', '第二问'), ('g6', '第三问'))]; canon(HITS['both'] - .1, 0, 4, 0, 'flute'); riser(G('d1'), 2)

# 06 三种塌法：英特尔 → 好莱坞 → 地动
D1 = G('d1'); pad(D1, G('q1'), prD, 34, bv=36); chapter('d1', 'Dm'); rubble(W_('d1', '也会塌') - .3, .6, 1.8)
run([('d1', prD, 1, 34, [('rev', '倒着转了', 84, .5)]), ('d2', prU, 2, 36, [('intel', '英特尔自己', 74, .35), ('pass_', '没有接', 82, .5, 'Gm'), ('x100', '一百倍', 88, .6, 'Dm')]), ('d3', prU, 2, 38, [('tsmc', '交给台积电', 80, .45), ('vol', '最要紧的一块石头', 80, .45), ('back', '倒了过来', 84, .55, 'Gm')]), ('d4', prD, 1, 38, [('b188', '一百八十八亿', 86, .55, 'Gm'), ('b18', '十八亿多', 78, .4), ('heavy', '多费力', 84, .5), ('bad', '也有坏的', 82, .5, 'Dm')]),
     ('d5', prS, 1, 36, [('five', '五家电影公司', 76, .4), ('p70', '至少七成', 78, .45), ('court', '违反了反垄断法', 88, .6, 'Dm'), ('split', '分了出去', 80, .45)])])
drive(tl.T('d6'), G('q1') - 2 * BAR, prD, 1, 38); hit('ground', 'd6', '动了', 86, .6); hit('want', 'd6', '客人想要什么', 80, .45); hit('nosave', 'd6', '救不了它', 86, .55); fall(HITS['pass_'], 6); fall(HITS['back'], 7); fall(HITS['b188'], 7); [shutter(W_('d5', w)) for w in ('自己拍片', '自己发行', '还自己开')]; stampf(HITS['court'], .9); [thud(HITS['split'] + .5 * i, .5) for i in range(2)]; rubble(W_('d6', '地一动') - .05, .9, 2.4); SUBS.append((W_('d6', '地一动'), .7, 'boom'))
riser(G('q1'), 2)

# 07 一张图
Q1 = G('q1'); pad(Q1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(Q1, tl.T('q6'), ['F', 'C', 'Bb', 'C'], 2, 36); chapter('q1', 'F', 0.4)
for k_, (l_, w) in enumerate((('q2', '第一步'), ('q3', '第二步'), ('q4', '第三步'), ('q5', '第四步'))): t = tl.WT(l_, w); note('celesta', (72, 74, 77, 79)[k_], t, t + 1.2, 54); stampf(t, .55)
hit('circle', 'q2', '回到起点', 80, .45); hit('drop', 'q3', '收入掉了多少', 78, .4); hit('backup', 'q4', '备好后手', 78, .4); hit('price', 'q5', '别忘了价钱', 84, .5); hit('dear', 'q5', '买贵了', 80, .45); drive(tl.T('q6'), G('z1') - 2 * BAR, prU, 1, 36); hit('you', 'q6', '给自己画一张', 78, .4); [clack(W_('q6', w) - .05, 1, .3, .55) for w in ('所以写得准', '同行愿意来找你', '更懂行')]; hit('ring', 'q6', '一整圈了', 86, .55); canon(W_('q6', '可要是') - .1, 0, 12, 0, 'viola'); coin(HITS['price'], 54)
riser(G('z1'), 2)

# 08 尾声：转 D 大调。先是散落的石头，再一声托一声，最后全体
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z4 = grid(tl.S('z4') - 0.1); Z7 = grid(tl.S('z7') - 0.1); pad(Z1, END, prZ, 42); arp(Z1, Z7, prZ, 38, lo=62, step=BEAT / 4); drive(Z1, tl.T('z3'), prZ, 2, 38); drive(tl.T('z3'), Z4, prZ, 1, 36); drive(Z4, tl.T('z5'), prZ, 2, 38); drive(tl.T('z6'), Z7, prZ, 2, 38); chapter('z1', 'D', 0.5)
[thud(W_('z1', '堆在一起') + .3 * i, .5) for i in range(2)]; clack(W_('z1', '一块顶着一块') - .05, 3, .42, .7); hit('y40', 'z1', '四十多年', 82, .5); hit('whyz', 'z2', '为什么不止一条', 82, .5); hit('allr', 'z2', '每一样都做对', 82, .5); hit('tightz', 'z2', '挤得更紧', 88, .6); stab(HITS['tightz'], 'D', 72); clack(HITS['tightz'] - .3, 3, .2, .8); canon(HITS['tightz'] + .3, 0, 16, 2, major=True); hit('lollaz', 'z2', '这么来的', 82, .5)
hit('together', 'z3', '还是顶在一起', 86, .55); hit('nomove', 'z3', '那股互相顶着', 80, .45); hit('stayz', 'z3', '劲，搬不走', 88, .6); stab(HITS['stayz'], 'Bm', 68); wind(tl.T('z3'), tl.E('z3'), .3)
marks('z4', ('愿意多付钱', '舍不得搬走', '越摊越薄', '绕不过去', '学不走的合奏', '近百年的老桥', '慢慢化掉的冰'), (74, 78, 81, 83, 86, 88, 90), 56); ensemble(Z4, 0, 16, 2, major=True, n=5); tune(Z4 + 4 * BAR, 'oboe', 12, 52, 0, 8, major=True)
hit('who', 'z5', '还选它', 86, .55); hit('moat', 'z6', '这才叫护城河', 86, .55); stab(HITS['moat'], 'D', 74); harpup(HITS['moat'], 66, 38); hit('tag', 'z6', '也只是标签', 78, .4)
ensemble(Z7, 0, 12, 4, major=True); drive(Z7, END, prZ, 3, 38); harpup(W_('z7', '留一句给自己'), 66, 38); hit('tomorrow', 'z7', '明天，别人', 84, .5); t_last = hit('last', 'z7', '还选你', 108, 1.0); clack(t_last, 1, .3, 1.0)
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
# 实景音效单独一条（混音时少压一点）：石头落地、石头碰石头、木架、塌落、盖章、快门、风
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'stamp': x = bp(w, 90, 420) * np.exp(-tt * 26) * 1.2 + 0.6 * np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 28) + bp(w, 1200, 3200) * np.exp(-tt * 90) * 0.35
    elif kd == 'thud':      # 石头落地：闷的一声 + 一点砂砾
        x = 0.8 * np.sin(2 * np.pi * (58 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 13) + bp(w, 120, 600) * np.exp(-tt * 34) * 1.1 + bp(w, 900, 2800) * np.exp(-np.clip(tt - .03, 0, None) * 18) * (tt > .03) * .07; pan = 0.5 + r2.uniform(-.12, .12)
    elif kd == 'clack':     # 石头碰石头：短、硬、没有金属声
        x = bp(w, 700, 2200) * np.exp(-tt * 95) * .9 + 0.32 * np.sin(2 * np.pi * r2.uniform(620, 760) * tt) * np.exp(-tt * 70) + 0.5 * np.sin(2 * np.pi * 118 * tt) * np.exp(-tt * 30); pan = 0.5 + r2.uniform(-.18, .18)
    elif kd == 'creak':     # 木架吱呀：一串越来越密的木头摩擦
        x = np.zeros(n); d_ = 0.02
        while d_ < du * .85: z = np.clip(tt - d_, 0, None); x += (tt >= d_) * r2.uniform(.25, .5) * np.sin(2 * np.pi * (260 + 120 * d_ / du + r2.uniform(-14, 14)) * z) * np.exp(-z * 75); d_ += r2.uniform(.028, .055)
        x *= np.sin(np.pi * np.clip(u, 0, 1)) ** .6; pan = 0.5 + r2.uniform(-.15, .15)
    elif kd == 'rubble':    # 塌：先一声闷响，再一串大小不一的滚落
        x = 0.6 * np.sin(2 * np.pi * (46 + 30 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 4.5)
        for d_ in np.sort(r2.gamma(1.6, du * .16, 16)): z = np.clip(tt - d_, 0, None); x = x + (tt >= d_) * r2.uniform(.2, .8) * (0.5 * np.sin(2 * np.pi * r2.uniform(80, 170) * z) * np.exp(-z * 30) + bp(w, 260, 1500) * np.exp(-z * 45) * .7)
        x = x * np.minimum(1, (du - tt) / .3)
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
