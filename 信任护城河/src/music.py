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
TITLE = tl.SE('o6') + 0.55; HITS['title'] = TITLE
G = lambda lid: grid(tl.S(lid) - BEAT)
END = tl.SE('z5') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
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


CHAPKEY = {'a1': '第一个问题', 'b1': '第二个问题', 'c1': '这就是第三个', 'g1': '把这三个', 'f1': '靠让人放心', 'v1': '下次听到', 'z1': '回到开头'}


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


# ─────────────────────────── 本期声音母题：降落伞 ───────────────────────────
# 一段“升上去，再慢慢飘下来”的旋律贯穿全片：讲高度时往上走，伞打开时全体奏出；离地越高风声越大；
# 伞包是布料的轻响，检验是盖章声，开伞是“嘭”的一声，然后安静；结尾是木地板上的脚步，走到舱门，跳下去，伞打开。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, trumpet=56, mbox=10, vibes=11)
THEME = [(0, 69, 1), (1, 72, 1), (2, 77, 2), (4, 74, 1), (5, 77, 1), (6, 82, 1.5), (7.5, 81, .5), (8, 81, 1.5), (9.5, 79, .5), (10, 77, 1), (11, 74, 1), (12, 76, 1.5), (13.5, 74, .5), (14, 72, 2)]
PRT = ['F', 'Bb', 'Dm', 'C']; SFX = []      # (时刻, 种类, 音量, 时长)


def tune(t0, name, tr=0, v=60, a=0, b=16, key=0):
    """某件乐器拉主旋律的第 a–b 拍。key=-3 → D 大调"""
    for s, p, d in THEME:
        if a <= s < b: note(name, p + tr + key, t0 + (s - a) * BEAT, t0 + (s - a + d * 0.96) * BEAT, v)


SEC = (('violin', 0, 62), ('viola', -12, 54), ('flute', 12, 46), ('clar', 0, 44), ('cello', -24, 58), ('horn', -12, 44))
def ensemble(t0, a=0, b=16, v=0, key=0, n=6):
    for nm, tr, vv in SEC[:n]: tune(t0, nm, tr, vv + v, a, b, key=key)


def cloth(t, g=0.5, d=0.5): SFX.append((t, 'cloth', g, d))
def whoomp(t, g=1.0):
    """伞打开：“嘭”的一声 + 定音鼓 + 竖琴往下飘"""
    SFX.append((t, 'whoomp', g, 1.6)); timp(t, 38, 96 * min(1, g)); SUBS.append((t, 0.8 * g, 'boom')); [note('harp', p, t + .25 + .11 * i, t + 1.6 + .11 * i, 54 - 2 * i) for i, p in enumerate((93, 89, 86, 84, 81, 77, 74, 72))]
def stampf(t, g=0.8): SFX.append((t, 'stamp', g, 0.35)); drum(41, t, 74, 0.2); note('celesta', 86, t + .02, t + 1.0, 44)
def coin(t, v=60):
    """钱：清脆的两声"""
    note('celesta', 98, t, t + 1.2, v); note('vibes', 86, t + .02, t + 1.4, v - 12)
def rise(t, d=1.4, n=9, v=46):
    """升上去：竖琴上行 + 风"""
    for i in range(n): tt = t + d * i / n; note('harp', (62, 65, 69, 72, 74, 77, 81, 84, 86, 89)[i % 10], tt, tt + 1.0, v + 1.5 * i)
def steps(t0, t1, every=0.42, g=0.5, g1=None):
    t = t0
    while t < t1: u = (t - t0) / max(1e-6, t1 - t0); SFX.append((t, 'step', g + ((g1 if g1 is not None else g) - g) * u, 0.22)); t += every
def wind(t0, t1, g=0.6): SFX.append((t0, 'wind', g, t1 - t0))
def rain(t0, t1, g=0.5): SFX.append((t0, 'rain', g, t1 - t0))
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

# 引子：天上的风（轻）→ “应该能”落地 → 要命的东西反而便宜了 → 头疼药反而贵 → 片名：伞打开
note('pad', 41, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100); wind(0.0, W_('o1', '店里有两具'), 0.55); tune(BAR, 'flute', 0, 46, 0, 8); cloth(W_('o1', '一具贵'), .5); cloth(W_('o1', '一具便宜'), .5)
run([('o1', prU, 1, 36, [('maybe', '应该能', 78, .5)]), ('o2', prS, 2, 38, [('bet', '去赌', 80, .5, 'Dm')]), ('o3', prD, 2, 40, [('imp', '够要命了吧', 72, .35), ('p700', '七百元', 88, .6, 'Bb'), ('p93', '百分之九十三', 86, .55)]), ('o4', prU, 1, 38, [('asp', '六美元', 70, .3), ('own', '一美元', 74, .35), ('one4', '就有一次', 80, .45)]), ('o5', prS, 2, 38, [('down', '价钱掉了', 72, .35), ('up', '反倒有人', 74, .35), ('noexp', '还解释不了', 82, .5)])])
rise(W_('o2', '越是要命'), 1.4); fall(HITS['p700'], 8); coin(HITS['asp']); coin(HITS['own'])
drive(tl.T('o6'), TITLE - 2 * BAR, prU, 2, 40); hit('dare', 'o6', '我们不敢', 76, .4); riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); whoomp(TITLE, 1.0); stab(TITLE, 'F', 92); ensemble(TITLE + 0.02, 0, 4, 14)
P1 = G('p1')

# 01 雨伞（雨声）→ 降落伞（升上去，风变大）→ 口香糖 → 效应的名字随开伞声出来 → 乘法
rain(P1 - 0.3, tl.WT('p1', '所以便宜') + .6, 0.5); pad(P1, tl.T('p2'), ['F', 'Bb'], 32, bassname=None); tune(P1 + BAR, 'clar', 0, 52, 0, 8); rise(W_('p2', '是降落伞') - .3, 1.6); wind(W_('p2', '是降落伞') - .4, tl.E('p2'), 0.7)
run([('p2', prD, 1, 36, [('high', '高度', 84, .55, 'Dm')]), ('p3', prU, 1, 38, [('c40', '一个卖四十', 64, .25), ('c30', '一个卖三十', 64, .25), ('dime', '区区十美分', 78, .4)]), ('p4', PRT, 1, 38, [('calm', '是不用担心', 74, .35), ('ease_', '图个放心', 74, .35)]), ('p5', prS, 1, 38, [('open_q', '它能不能打开', 82, .5)]), ('p6', prU, 1, 38, [('q1', '第一样', 74, .4), ('q2', '第二样', 76, .4)]), ('p7', prD, 2, 38, [('zero', '是零', 84, .55), ('neq', '不等于', 90, .65, 'Bb')]), ('p8', PRT, 1, 38, [])])
coin(HITS['c40']); coin(HITS['c30']); whoomp(W_('p4', '降落伞效应') - .02, 0.8); ensemble(grid(W_('p4', '降落伞效应')), 0, 4, 2); wind(tl.T('p5') + 3, tl.E('p5') + .3, 0.4); fall(HITS['zero'] + .1, 6); chime((('p8', '从多高'), ('p8', '伞和伞'), ('p8', '叠伞的人')), (74, 77, 81), 56, 74); riser(G('a1'), 2)

# 02 第一问
A1 = G('a1'); pad(A1, G('b1'), prD, 34, bv=38); chapter('a1', 'Dm'); rise(W_('a1', '会赔进去') - .3, 1.3)
run([('a1', prD, 1, 36, [('lose', '会赔进去', 72, .35)]), ('a2', prS, 2, 38, [('inf', '气体发生器', 72, .35), ('blink', '眨眼', 78, .45), ('your', '它就是你的', 80, .45, 'F')]), ('a3', prD, 1, 38, [('tk', '日本的高田', 70, .35), ('ult', '我们就去买', 80, .45), ('few', '几美元', 82, .5)]), ('a4', prD, 2, 38, [('pick', '挑伞的', 70, .3), ('jump', '真要跳的', 78, .45), ('late', '很多年以后', 80, .45), ('nohurt', '自己不会疼', 78, .4)]), ('a5', prU, 1, 38, [('ibm', '从来没有人', 74, .4), ('who', '当初是谁选的', 86, .55, 'Dm')]), ('a6', prU, 2, 38, [('calm2', '个人的安心', 78, .45)]), ('a7', PRT, 1, 38, [])])
whoomp(W_('a2', '把气囊充满'), 0.55); coin(HITS['few']); steps(W_('a4', '真要跳的') - .1, W_('a4', '真要跳的') + 1.1, .4, .35); chime((('a7', '损失比省下'), ('a7', '自己疼不疼')), (77, 81)); riser(G('b1'), 2)

# 03 第二问：布料 → 26 / 9（一粒粒）→ 盖章 → 拆开一验 → 一张纸
B1 = G('b1'); pad(B1, G('c1'), prU, 34, bv=36); chapter('b1', 'Dm'); cloth(tl.WT('b1', '还是说'), .5, .6)
run([('b1', prD, 1, 36, [('unk', '只是你不知道', 72, .35)]), ('b2', prU, 1, 38, [('rx', '药剂师。', 74, .4), ('p26', '百分之二十六', 80, .45), ('p9', '百分之九', 82, .5, 'F'), ('same', '是一回事', 76, .4)]), ('b3', prS, 1, 38, [('unkn', '是买的人不知道', 78, .45), ('less1', '就少赚一份', 72, .35)]), ('b4', prD, 1, 38, [('hard', '就很难再有人说', 72, .35)]), ('b5', prU, 2, 38, [('worse', '质量变差了吗', 70, .3), ('nomore', '没有变多', 82, .5, 'F'), ('price', '也很难卖出', 74, .4)]), ('b6', prD, 1, 38, [('an', '是硝酸铵', 84, .55, 'Dm'), ('unst', '很不稳定', 76, .4)]), ('b7', prD, 2, 38, [('no', '不行，我们', 80, .5), ('fake', '一直拿假的', 86, .55, 'Bb')]), ('b8', prS, 2, 38, [('n6', '六万多个', 80, .45), ('n39', '三千九百多万', 78, .45), ('name', '一个靠得住', 82, .5, 'F')]), ('b9', prU, 1, 38, [])])
twinkle(W_('b2', '百分之二十六') - .3, HITS['p26'] + 1.5, 13); [stampf(tl.WT('b4', '都是国家批准') + 0.15 + (0.55) * i, .7) for i in range(4)]; tick(grid(tl.WT('b6', '一样一样')), grid(tl.WT('b6', '里面用的')), 42); knock(tl.WT('b7', '懂行的人一拆'), 70); stampf(W_('b8', '合格证明'), .8); fall(W_('b8', '可证明是假的'), 6); chime((('b9', '愿意，这个'), ('b9', '不愿意，那')), (81, 74)); riser(G('c1'), 2)

# 04 第三问：叠伞（布料声、脚步）→ 誓词 → 1982 → 再保险 → 高田 / 奥托立夫
C1 = G('c1'); pad(C1, G('g1'), prD, 34, bv=36); chapter('c1', 'Dm'); [cloth(tl.WT('c1', '该信谁') - .6 + .7 * i, .45, .6) for i in range(2)]
run([('c1', prD, 1, 36, [('whom', '该信谁', 74, .4)]), ('c2', PRT, 2, 38, [('must', '必须会跳伞', 74, .4), ('sure', '我保证，永远', 90, .6, 'F')]), ('c3', prS, 1, 38, [('show', '才看得出来', 0, 0), ('first', '是自己先扛', 74, .4)]), ('c4', prD, 1, 34, [('p7', '掉到了百分之七', 84, .55)]), ('c5', prU, 2, 38, [('recall', '召回三千', 84, .55, 'Bb'), ('p29', '百分之二十九', 82, .5, 'F'), ('how', '出事时候的做法', 74, .4)]), ('c6', prS, 1, 38, [('nopay', '也不赔', 76, .4), ('fool', '是傻瓜才做', 82, .5), ('opn', '才知道伞', 78, .45)]), ('c7', prD, 1, 34, [('e1', '一亿个', 82, .5), ('bk', '申请了破产', 76, .45)]), ('c8', PRT, 2, 38, [('no2', '说了“不行”' if '说了“不行”' in tl.seg['c8']['text'] else '说了', 72, .35), ('p44', '百分之四十四', 84, .55, 'F'), ('p3', '百分之三左右', 76, .4), ('buy', '花钱买不来', 82, .5)]), ('c9', prU, 1, 38, [])])
steps(tl.WT('c2', '背上任何') - .2, tl.WT('c2', '跳下去'), .42, .35); ensemble(grid(HITS['sure']), 0, 8, 2); whoomp(tl.WT('c3', '才看得出来') - .06, 0.85); wind(tl.WT('c3', '只有出了事') - .3, tl.E('c3'), .5); fall(HITS['p7'], 7); wind(tl.WT('c6', '也就是保险') - .2, tl.WT('c6', '钱今天') + .4, .4); chime((('c9', '它有没有'), ('c9', '是客户，')), (77, 81)); riser(G('g1'), 2)

# 05 修车铺：明亮（拨弦 + 单簧管哼主旋律）
G1 = G('g1'); pad(G1, G('f1'), PRT, 32, bv=36); chapter('g1', 'F', 0.4); tune(G1 + 4 * BAR, 'clar', 0, 56, 0, 16)
run([('g1', PRT, 2, 36, [('sq', '你就不敢', 72, .35)]), ('g2', PRT, 1, 36, [('fam', '是你，', 74, .4), ('sky_', '一样东西在天上', 74, .4)]), ('g3', prU, 1, 36, [('samef', '同一家厂', 72, .35), ('nodare', '我不敢给你', 80, .45)]), ('g4', PRT, 2, 38, [('save', '他替你省', 80, .45), ('guard', '他替你守', 86, .55, 'F')]), ('g5', PRT, 1, 36, [('go', '行了，你', 74, .4)]), ('g6', prU, 1, 36, [('zero2', '一分钱', 72, .35), ('noask', '就不去别家', 74, .4)]), ('g7', prD, 2, 38, [('lost', '一次就够了', 84, .55)]), ('g8', PRT, 1, 38, [('ask', '你自己家里', 82, .5)])])
for lid, w in (('g2', '第一问'), ('g3', '第二问'), ('g5', '第三问')): t = tl.WT(lid, w); note('celesta', 77, t, t + 1.2, 56); knock(t, 66)
rise(tl.WT('g2', '刹车片买错') - .1, 1.3); steps(tl.WT('g5', '他自己先') - .1, tl.WT('g5', '把车开出去'), .4, .4); coin(tl.WT('g6', '那一次，他'), 40); twinkle(tl.WT('g7', '信任，是'), tl.WT('g7', '攒起来'), 12); fall(HITS['lost'] - .1, 8); riser(G('f1'), 2)

# 06 三种丢法
F1 = G('f1'); pad(F1, G('v1'), prD, 34, bv=38); chapter('f1', 'Dm', 0.4)
run([('f1', prD, 1, 36, []), ('f2', prS, 2, 38, [('w1', '第一种', 72, .35), ('heico', '叫海科', 68, .3), ('n45', '四十五亿', 80, .45), ('move', '有一部分，搬', 78, .45)]), ('f3', prD, 1, 38, [('w2', '第二种', 72, .4), ('metal', '金属碎屑', 78, .45), ('yr1', '将近一年', 80, .45), ('n25', '两千五百万', 80, .45), ('hand', '问题出在', 82, .5, 'Bb')]), ('f4', prD, 2, 38, [('n22', '二十二家', 74, .4), ('n87', '八十七家', 74, .4), ('two', '两罐', 82, .5)]), ('f5', prU, 1, 38, [('w3', '第三种', 72, .35), ('d7', '七天之内', 78, .4), ('soft', '摔不疼', 76, .4)]), ('f6', prD, 1, 38, [('less', '就不值那么多', 80, .5)])])
[stampf(tl.WT('f2', w), .7) for w in ('把每一具伞', '经过美国')]; cloth(HITS['soft'], .8, .8); cloth(tl.WT('f5', '铺了一层'), .7, .8); chime((('f6', '差别被验平'), ('f6', '信用被花掉'), ('f6', '摔下来不疼')), (81, 77, 74), 54, 72); riser(G('v1'), 2)

# 07 清单
V1 = G('v1'); pad(V1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(V1, G('z1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v2', '第一，'), ('v3', '第二，'), ('v4', '第三，'))): t = tl.WT(l_, w); note('celesta', (72, 74, 77)[k_], t, t + 1.2, 54); stampf(t, .55)
for k_, w in enumerate(('是不是只因为', '会不会有一天')): t = tl.WT('v5', w); drum((43, 41)[k_], t, 70, 0.2)
for k_, w in enumerate(('查一查', '翻一翻', '再找一个')): t = tl.WT('v6', w); note('celesta', (77, 79, 81)[k_], t, t + 1, 50)
hit('home', 'v6', '你自己家里', 78, 0.4); riser(G('z1'), 2)

# 08 答案：转 D 大调；两样东西 → 片名 → 店员转身 → 脚步走到舱门 → 跳 → 伞打开，进片尾
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z5 = grid(tl.S('z5') - 0.1); pad(Z1, END, prZ, 44); arp(Z1, tl.T('z4'), prZ, 40, lo=62, step=BEAT / 4); drive(Z1, tl.T('z4'), prZ, 2, 38); chapter('z1', 'D', 0.5)
for k_, a in (('val', ('z1', '重要，和值钱', 84, .55)), ('why', ('z2', '为什么有些', 80, .45)), ('trust', ('z2', '信得过的人', 80, .45)), ('fear', ('z3', '让你害怕', 72, .35)), ('nofear', ('z3', '不用害怕', 78, .45)), ('mine', ('z4', '是我叠的', 78, .45)), ('show2', ('z4', '先跳给你看', 84, .5))): hit(k_, *a)
stab(HITS['val'], 'D', 66); cloth(tl.WT('z4', '要是他说') + .3, .8, .9); steps(tl.WT('z4', '我背着它') - .25, tl.E('z4') - .4, .26, .45); wind(tl.WT('z5', '可真正的') - .4, END + .4, .75)
drive(Z5, END, prZ, 3, 40); ensemble(Z5, 0, 12, 6, key=-3); chime((('z5', '重要，'), ('z5', '差别，')), (74, 78), 58, 76); steps(tl.WT('z5', '是叠伞的人') - .2, tl.WT('z5', '第一个跳') - .3, .42, .8); t_last = hit('last', 'z5', '第一个跳下去', 108, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 92); whoomp(tl.WT('z5', '第一个跳下去', end=True) - 0.1, 1.0)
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
# 实景音效单独一条（混音时少压一点）：布料、开伞、盖章、木地板上的脚步、雨、风
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'stamp': x = bp(w, 90, 420) * np.exp(-tt * 26) * 1.2 + 0.6 * np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 28) + bp(w, 1200, 3200) * np.exp(-tt * 90) * 0.35
    elif kd == 'step':      # 木地板：脚跟、脚掌两下闷响
        x = 0
        for d_, q_ in ((0.0, 1.0), (0.075, 0.6)): z = np.clip(tt - d_, 0, None); on_ = tt >= d_; x = x + on_ * q_ * (np.sin(2 * np.pi * 112 * z) * np.exp(-z * 42) * 0.8 + bp(w, 180, 900) * np.exp(-z * 60) * 1.3)
        pan = 0.5 + r2.uniform(-.08, .08)
    elif kd == 'cloth':     # 布料摩擦：两三下轻轻的窸窣
        e = sum(np.exp(-((u - c_) / 0.13) ** 2) * k_ for c_, k_ in ((0.22, 0.8), (0.52, 1.0), (0.80, 0.55))); x = bp(w, 900, 4200) * e * (0.55 + 0.45 * np.repeat(r2.random(n // 260 + 1), 260)[:n]) * 0.62
    elif kd == 'whoomp':    # 伞衣鼓开：先是布料抖开，再是低沉的一声“嘭”，余下一点风
        z = np.clip(tt - 0.10, 0, None); on_ = tt >= 0.10; x = bp(w, 500, 2600) * np.exp(-((tt - 0.06) / 0.05) ** 2) * 0.9 + on_ * (np.sin(2 * np.pi * (58 + 40 * np.exp(-z * 14)) * z) * np.exp(-z * 6.5) * 1.1 + bp(w, 70, 480) * np.exp(-z * 7) * 1.5) + bp(w, 260, 1100) * np.exp(-z * 2.2) * on_ * 0.30
    elif kd == 'rain': x = (bp(w, 900, 5200) * 0.30 + bp(w, 250, 900) * 0.20) * np.minimum(1, tt / 1.0) * np.minimum(1, (du - tt) / 1.2) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.31 * tt))
    else:
        m = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt + 1) * np.sin(2 * np.pi * 0.11 * tt); x = (bp(w, 160, 520) * 0.8 + bp(w, 520, 1200) * 0.28 * m) * m * np.minimum(1, tt / 1.2) * np.minimum(1, (du - tt) / 1.4) * 0.55
    i0 = int(t * SR); m_ = min(N, i0 + n) - i0
    if i0 >= 0 and m_ > 0: sx[i0:i0 + m_, 0] += (x * g * 2 * (1 - pan))[:m_]; sx[i0:i0 + m_, 1] += (x * g * 2 * pan)[:m_]
sx = lp(sx, 6500, 2); wet = np.stack([fftconvolve(sx[:, k], ir[:, k])[:N] for k in range(2)], 1); sx = 0.9 * sx + 0.18 * wet
sf.write(os.path.join(WORK, 'sfx.wav'), (sx * 0.34).astype(np.float32), SR)
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
