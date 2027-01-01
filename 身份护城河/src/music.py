"""原创配乐：按旁白时间线写 MIDI → FluidSynth(FluidR3 GM) 渲染 → 叠加合成低频冲击/气声 → 卷积混响。
第 09 期起按用户要求加强“唤醒感”：96 BPM（每拍 0.625 秒），全片铺一层持续律动（drive：低音弦乐八分音符固定音型 +
底鼓 + 低音通鼓过门 + 十六分音符拨弦 / 钢琴琶音，按段落分三档强度），每章前两小节弦乐与通鼓渐强（riser），
章节句首和关键数字用太鼓 + 定音鼓 + 铜管短促和弦；D 小调为主，答案段转 D 大调推到最高点。
重拍直接取旁白里某个字的发声时刻。没有镲片、没有高频扫频。
python3 src/music.py WORK → WORK/music.wav（48k 立体声）、WORK/hits.json（给画面用的重拍时刻）
"""
import os, sys, json, math, subprocess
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
TITLE = tl.SE('o4') + 0.55; HITS['title'] = TITLE
G = lambda lid: grid(tl.S(lid) - BEAT)
END = tl.SE('q4') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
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


CHAPKEY = {'e1': '看到一样', 'f1': '平时看', 'h1': '如果三个', 'm1': '光是别的', 'k1': '现在', 'd1': '地位在', 'q1': '以后看到', 'q3': '现在可以'}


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


# ─────────────────────────── 本期声音母题：一盏灯 ───────────────────────────
# 主旋律像一支小步舞曲：十八世纪的餐桌上由羽管键琴奏出，后面交给单簧管、弦乐、马林巴；关灯时律动全停，只剩钢琴单音，灯亮再回来。
# 灯：开关“咔哒”一声 + 一层暖音；菠萝和东西放上桌是木头闷响；船、海风、马蹄、门铃各在自己的场景出现；答案段转 D 大调。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, harpsi=6, vibes=11, marimba=12)
THEME = [(0, 69, 1), (1, 74, .5), (1.5, 72, .5), (2, 69, 1), (3, 67, 1), (4, 65, 1.5), (5.5, 67, .5), (6, 69, 2), (8, 67, 1), (9, 72, .5), (9.5, 69, .5), (10, 67, 1), (11, 65, 1), (12, 64, 1), (13, 62, .5), (13.5, 64, .5), (14, 62, 2)]
PRT = ['Dm', 'F', 'C', 'Dm']; SFX = []      # (时刻, 种类, 音量, 时长)


def tune(t0, name, tr=0, v=60, a=0, b=16, major=False):
    """某件乐器拉主旋律的第 a–b 拍。major=True → D 大调（F→F#、C→C#、Bb→B）"""
    up = {5: 1, 0: 1, 10: 1}
    for s, p, d in THEME:
        if a <= s < b: q = p + (up.get(p % 12, 0) if major else 0) + tr; note(name, q, t0 + (s - a) * BEAT, t0 + (s - a + d * 0.96) * BEAT, v)


SEC = (('violin', 0, 58), ('viola', -12, 54), ('flute', 12, 44), ('clar', -12, 44), ('cello', -24, 58), ('horn', -12, 42))
def ensemble(t0, a=0, b=16, v=0, major=False, n=6):
    for nm, tr, vv in SEC[:n]: tune(t0, nm, tr, vv + v, a, b, major=major)


def harpup(t, v=60, lo=38):
    """竖琴一串上行：低 → 高"""
    for i, p in enumerate((0, 7, 12, 15, 19, 24)): note('harp', lo + p, t + .07 * i, t + 1.8 + .07 * i, v - 3 * i)
def thud(t, g=.8): SFX.append((t, 'thud', g, 1.0))                  # 东西放上桌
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
def hoof(t, n=8, g=.5):
    for i in range(n): SFX.append((t + .19 * i + (.05 if i % 2 else 0), 'hoof', g * (1 if i % 2 == 0 else .75), .2))
def bell(t, v=60): note('celesta', 93, t, t + 1.4, v); note('celesta', 89, t + .15, t + 1.6, v - 8)
def stitch(t, n=5, gap=.36, g=.4):
    for i in range(n): SFX.append((t + gap * i, 'stitch', g, .3))
def off(name, t):
    """关灯：咔哒一声，低音往下沉"""
    HITS[name] = t; SFX.append((t, 'click', 1.0, .5)); note('piano', 38, t, t + 3, 54); note('piano', 50, t, t + 3, 40)
def lampon(name, t, ch='F'):
    """灯亮：咔哒一声，一串暖音上来"""
    HITS[name] = t; SFX.append((t, 'click', .9, .5)); harpup(t + .03, 60, 41); [note('vibes', p, t + .04, t + 2.4, 46) for p in voicing(ch, 65, 3)]


prD = ['Dm', 'Bb', 'Gm', 'A']; prU = ['F', 'C', 'Dm', 'Bb']; prS = ['Dm', 'C', 'Bb', 'C']
def W_(l, w, **k): return tl.WT(l, w, **k)
def run(rows):
    """逐段铺律动 + 重点字的重拍：rows=[(句号, 和弦, 强度, 力度, [(键, 字, 力度, 低频[, 和弦])])]"""
    for l, pr, lv, v, hs in rows:
        nx = _nxt.get(l)
        if lv: drive(tl.T(l), min(tl.T(nx) if nx else END, GATE.get(l, 1e9)), pr, lv, v)
        for h_ in hs:
            hit(h_[0], l, h_[1], h_[2], h_[3])
            if len(h_) > 4: stab(HITS[h_[0]], h_[4], max(56, h_[2] - 16))
_idl = [s['id'] for s in tl.d['segs']]; _nxt = dict(zip(_idl, _idl[1:])); GATE = {'o4': TITLE - 2 * BAR}
for _c in ('e1', 'f1', 'h1', 'm1', 'k1', 'd1', 'q1', 'q3'): GATE[_idl[_idl.index(_c) - 1]] = G(_c) - 2 * BAR
def marks(l, words, ps=(72, 74, 77, 81, 84, 86), v=54, f=None):
    """列举：每个词一声钢片琴 + 轻通鼓；f 再给每个词配一个实景音"""
    for k_, w in enumerate(words):
        t = W_(l, w); note('celesta', ps[k_ % len(ps)], t, t + 1.2, v); drum((41, 43, 45, 47)[k_ % 4], t, 66, .2)
        if f: f(t)

# 引子：出租的菠萝（羽管键琴小步舞曲）→ 爱马仕 → 片名
note('pad', 38, 0.0, TITLE, 26); ramp('pad', 0.0, 2.0, 30, 100); lampon('open', .35, 'Dm'); tune(BAR * .5, 'harpsi', 0, 62, 0, 16); tune(BAR * .5, 'cello', -24, 46, 0, 16); tune(BAR * 4.5, 'harpsi', 12, 50, 0, 8)
run([('o1', PRT, 0, 34, [('rent', '可以租的', 78, .45), ('noeat', '不能吃', 74, .35), ('back', '还得还回去', 82, .5)]),
     ('o2', prU, 1, 36, [('dear', '太贵了', 80, .45), ('b80', '八十英镑', 84, .5, 'F'), ('coach', '新马车', 84, .5), ('look', '高看主人', 84, .5, 'Dm')]),
     ('o3', prS, 2, 36, [('cheap', '十几块钱', 78, .4), ('hermes', '爱马仕的皮包', 84, .55, 'Dm'), ('why0', '过去了', 80, .45), ('still', '一直卖得这么贵', 84, .5)]),
     ('o4', prU, 2, 38, [('ask0', '买的到底是什么', 84, .5)])])
thud(W_('o1', '摆在餐桌') - .05, .8); wind(W_('o2', '英国天气冷') - .4, W_('o2', '才能结出') + .4, .45); coin(HITS['b80'], 54); hoof(HITS['coach'] - .4, 10, .5); thud(W_('o2', '餐桌上摆着') + .1, .6); coin(HITS['cheap'], 50); fall(HITS['why0'] - .1, 7)
riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); lampon('t_on', TITLE, 'Dm'); harpup(TITLE, 84, 38); harpup(TITLE + .5, 66, 50); stab(TITLE, 'Dm', 92); ensemble(TITLE + 0.02, 0, 4, 14); tune(TITLE + .02, 'harpsi', 0, 66, 0, 4)
P1 = G('p1')

# 01 为什么付钱：四种理由 → 自己喝和请客 → 山姆 → 三种“被看见” → 社会比较 → 地位在别人心里
pad(P1, G('e1'), prU, 30, bv=34); tune(P1 + BAR, 'clar', 0, 50, 0, 16); tune(tl.T('p3') + BAR, 'oboe', 0, 42, 0, 12); tune(tl.T('p5') + BAR, 'cello', -12, 46, 0, 12)
run([('p1', PRT, 1, 34, []), ('p2', prU, 1, 34, [('self', '符合自己的身份', 76, .35), ('face', '主人有面子', 82, .5, 'F')]), ('p3', prU, 2, 34, [('gift0', '也有面子', 80, .45, 'F'), ('change', '跟着变', 80, .45)]),
     ('p4', PRT, 2, 36, [('courtesy', '这是礼数', 78, .4), ('circle', '圈内认同', 78, .4), ('status', '地位信号', 86, .6, 'Dm')]), ('p5', prD, 1, 36, [('compare', '社会比较', 82, .5), ('envy', '而是嫉妒', 88, .65, 'Dm'), ('spend', '为别人的目光', 82, .5)]),
     ('p6', prU, 1, 38, [('mind', '在别人的心里', 88, .6, 'F'), ('nobody', '没有人会因此', 80, .45, 'Gm')])])
marks('p1', ('第一种', '第二种', '第三种', '第四种'), (69, 72, 77, 81), 58); [note('celesta', p, W_('p1', w), W_('p1', w) + 1.0, 44) for w, p in (('东西本身好', 74), ('自己心里舒服', 77), ('在乎别人', 81), ('为以后打算', 84))]
thud(W_('p2', '给自己倒') + .3, .35); thud(W_('p2', '桌上摆一瓶'), .7); bell(W_('p3', '拿去送礼')); coin(W_('p4', '拿出好酒'), 44); twinkle(HITS['mind'] - .2, HITS['mind'] + 2.0, 10); fall(HITS['nobody'] - .2, 7); riser(G('e1'), 2)

# 02 三个问题：认得出 → 会高看 → 关灯测试
E1 = G('e1'); pad(E1, W_('e4', '灯关了以后'), prD, 30, bv=36); chapter('e1', 'Dm'); tune(E1 + 2 * BAR, 'clar', 0, 48, 0, 16); tune(tl.T('e3') + BAR, 'oboe', 0, 42, 0, 12)
run([('e1', PRT, 2, 36, []), ('e2', prU, 1, 36, [('kelly', '凯莉包', 80, .45, 'F'), ('cover', '遮住', 78, .4), ('depend', '在意谁的看法', 84, .5, 'Dm'), ('enough', '就够了', 78, .4)]),
     ('e3', prS, 2, 36, [('exp1', '得到别人的优待', 82, .5, 'F'), ('richer', '更有钱；', 78, .4), ('none', '都没有发现', 84, .55, 'Gm'), ('real', '真实的反应', 82, .5)])])
marks('e1', ('第一，', '第二，', '第三，'), (72, 77, 81), 60, lambda t: lampon('tmp', t, 'F')); HITS.pop('tmp')
t_off = W_('e4', '灯关了以后', end=False) + .35; t_on = W_('e5', '另外的二十元') - .1; drive(tl.T('e4'), t_off - BEAT, prD, 1, 34); hit('test', 'e4', '关灯测试', 86, .6); stab(HITS['test'], 'Dm', 70); hit('p30', 'e4', '三十元', 82, .5); coin(HITS['p30'], 52); hit('p10', 'e4', '多付十元', 66, .3); off('off_e4', t_off); pad(t_off + .2, t_on, ['Dm', 'Bb'], 26, bassname=None)
for l, w, p in (('e4', '谁也看不见', 62), ('e4', '你只愿意', 65), ('e5', '关了灯也', 69), ('e5', '可能是你喜欢', 72), ('e5', '可能是觉得它符合', 74), ('e5', '也可能是觉得', 69)): note('piano', p, W_(l, w), W_(l, w) + 2.4, 56)
lampon('on_e5', t_on); pad(t_on, G('f1'), prU, 30, bv=34); drive(t_on, G('f1') - 2 * BAR, prU, 2, 36); hit('p20', 'e5', '花给别人看的', 84, .55); coin(HITS['p20'], 52); hit('sure', 'e5', '为地位付钱', 84, .55); twinkle(W_('e5', '要是别人'), W_('e5', '你就越') + 1.0, 10); riser(G('f1'), 2)

# 03 还有别的解释吗：苹果、开市客
F1 = G('f1'); pad(F1, G('h1'), prU, 30, bv=36); chapter('f1', 'F'); arp(F1, G('h1') - 2 * BAR, prU, 30, lo=60, step=BEAT / 2, name='marimba')
run([('f1', PRT, 1, 36, [('wrong', '这是因为地位', 82, .5, 'Gm')]), ('f2', prU, 2, 36, [('b25', '二十五亿台', 88, .6, 'F'), ('hardto', '已经很难显出', 80, .45), ('nosee', '没有人看见也成立', 82, .5)]), ('f3', prU, 2, 36, [('fee', '先交会员费', 78, .4), ('b92', '百分之九十二', 88, .6, 'F'), ('notsure', '不一定', 80, .45), ('save', '省钱', 82, .5)])])
marks('f2', ('好用', '几样设备', '换成别的', '用它符合'), (72, 74, 77, 81), 50); coin(HITS['save'], 52); bell(HITS['fee'], 50); riser(G('h1'), 2)

# 04 换得掉吗：巴菲特 → 菠萝 → 爱马仕
H1 = G('h1'); pad(H1, G('m1'), prD, 32, bv=36); chapter('h1', 'Dm'); tune(tl.T('h3') + BAR, 'harpsi', 0, 46, 0, 16); tune(tl.T('h3') + BAR, 'cello', -24, 44, 0, 16)
run([('h1', prD, 1, 38, [('notyet', '还不能这么说', 80, .45), ('power', '定价权', 86, .55, 'Dm'), ('q4th', '别的牌子换得掉', 86, .55, 'F')]), ('h2', prS, 2, 38, [('lost', '输在这里', 84, .5, 'Gm'), ('noone', '不是哪一家', 82, .5), ('y1842', '一八四二年', 82, .5, 'Dm'), ('b20', '二十万个', 88, .6, 'F'), ('half', '半个便士', 80, .45), ('flat', '显不出主人', 84, .5, 'Gm')]),
     ('h3', PRT, 1, 36, [('hname', '爱马仕这个名字', 84, .5, 'F'), ('grace', '格蕾丝', 80, .45), ('mindchg', '一起改变想法', 84, .55, 'Dm')]), ('h4', prU, 2, 36, [('others', '别人也认得它', 82, .5, 'F'), ('years', '很多年', 80, .45), ('moat', '有可能成为护城河', 88, .6, 'F'), ('limit', '数量也有限', 78, .4)])])
water(W_('h2', '一八四二年') - .5, W_('h2', '街边的小贩'), .5); shiphorn(W_('h2', '成批地') - .1, .4); [thud(HITS['b20'] - .9 + .22 * i, .28) for i in range(7)]; coin(HITS['half'], 48); fall(HITS['flat'] - .1, 7); shutter(HITS['grace'] - .25, .6); shutter(HITS['grace'] + .5, .5); twinkle(HITS['others'], HITS['others'] + 2.6, 12); stitch(W_('h4', '它的皮包在'), 6); riser(G('m1'), 2)

# 05 留得下吗：茅台 → 一笔账 → 爱马仕
M1 = G('m1'); pad(M1, G('k1'), PRT, 32, bv=36); chapter('m1', 'Dm'); tune(M1 + 2 * BAR, 'cello', -12, 52, 0, 16); tune(tl.T('m4') + BAR, 'cello', -12, 50, 0, 16)
run([('m1', PRT, 1, 36, [('q5th', '企业自己留得下', 86, .55, 'F'), ('mt', '贵州茅台就是', 80, .45)]), ('m2', prS, 2, 36, [('p1169', '一千一百六十九', 84, .5, 'F'), ('p1499', '一千四百九十九', 78, .4), ('m200', '多收两百元', 82, .5), ('dealer', '经销商少赚的', 80, .45), ('b845', '八百四十五亿', 88, .6, 'F')]),
     ('m3', prD, 2, 38, [('p2200', '两千两百元', 78, .4), ('p1485', '一千四百八十五', 88, .6, 'Gm'), ('below', '还低。', 80, .45), ('p1670', '一千六百七十', 84, .5, 'F')]),
     ('m4', PRT, 1, 36, [('yes', '有。', 90, .65, 'F'), ('b93', '九十三元', 86, .55, 'F'), ('noexp', '没有找到实验', 76, .35), ('narrow', '有可能变窄', 84, .55, 'Gm'), ('two', '两件事', 80, .45)]),
     ('m5', prS, 2, 36, [('a100', '一百元。', 80, .45), ('a35', '三十五元', 80, .45), ('a15', '只有十五元', 80, .45), ('a15w', '十五万元', 82, .5, 'F'), ('a3w', '少赚了三万', 88, .6, 'Gm'), ('neq', '不等于赚得多', 84, .5, 'Dm')])])
drive(tl.T('m6'), G('k1') - 2 * BAR, prU, 1, 36); hit('b41', 'm6', '四十一欧元', 88, .6); stab(HITS['b41'], 'F', 72); hit('kept', 'm6', '留下来了', 82, .5); coin(HITS['b41'], 54); [stampf(W_('m1', w), .6) for w in ('第一个是', '第二个是', '第三个是')]; coin(HITS['p1169'], 50); coin(HITS['b845'], 54); fall(HITS['p1485'] - .7, 8); thud(W_('m4', '摆出一瓶'), .7); coin(HITS['b93'], 52)
marks('m4', ('有人图味道', '有人图礼数', '有人图放心', '有人觉得', '还有人'), (72, 74, 77, 79, 81), 50); [fall(W_('m5', w) - .05, 4, 40) for w in ('六十五元', '二十元，', '十八万元')]; riser(G('k1'), 2)

# 06 看看山姆：明亮（马林巴 + 单簧管）
K1 = G('k1'); pad(K1, G('d1'), prU, 30, bv=36); chapter('k1', 'F', 0.4); tune(K1 + 2 * BAR, 'clar', 0, 54, 0, 16); arp(K1, G('d1') - 2 * BAR, prU, 34, lo=60, step=BEAT / 2, name='marimba'); tune(tl.T('k3') + BAR, 'clar', 0, 48, 0, 16)
run([('k1', prU, 2, 34, [('box', '放大', 78, .4), ('post', '终于吃上', 82, .5, 'F'), ('class_', '档次就不一样', 82, .5), ('mind50', '也不在意', 82, .5, 'F')]), ('k2', prU, 1, 36, [('impr', '拿得出手', 82, .5), ('hard2', '不是一两天', 80, .45), ('fee2', '是会员费', 80, .45)]), ('k3', prU, 2, 36, [('kyes', '山姆也有地位护城河', 90, .65, 'F'), ('pick_', '挑得好', 82, .5), ('pie', '好丽友派', 80, .45, 'Gm'), ('downs', '下架了', 82, .5), ('thin', '变薄', 84, .5, 'Gm')])])
marks('k1', ('第一，', '第二，', '第三，'), (72, 77, 81), 56); marks('k2', ('第四，', '第五，'), (84, 86), 56); bell(W_('k1', '有个代购'), 54); shutter(W_('k1', '拍了照片'), .6); thud(W_('k1', '礼盒，'), .5); coin(W_('k1', '二十到五十'), 48); coin(HITS['fee2'], 50); lampon('sam_on', HITS['downs'] - .1, 'Bb'); fall(HITS['thin'] - .2, 6); riser(G('d1'), 2)

# 07 怎么丢掉
D1 = G('d1'); pad(D1, G('q1'), prD, 34, bv=36); chapter('d1', 'Dm')
run([('d1', prD, 2, 36, [('every', '显不出区别', 82, .5, 'Gm'), ('b800', '八百份授权', 86, .55, 'F'), ('dull', '让人觉得特别', 82, .5, 'Gm')]), ('d2', prU, 1, 36, [('x26', '二点六倍', 84, .5, 'F'), ('x17', '一点七倍', 86, .55, 'Gm')]), ('d3', prD, 2, 36, [('view', '看法变了', 80, .45), ('lessuse', '场合变少了', 80, .45), ('fame', '名声坏了', 84, .5, 'Gm')]), ('d4', prS, 1, 38, [('hold', '忍住不多卖', 86, .55, 'Dm'), ('less1', '少了一点特别', 80, .45)])])
marks('d1', ('第一个，',), (72,), 56); marks('d3', ('第二个，', '第三个，', '第四个，'), (74, 77, 81), 56); [stampf(W_('d1', w), .7) for w in ('床单上', '平底锅上')]; fall(HITS['x17'] - .5, 7); fall(W_('d3', '还可能让人'), 6); riser(G('q1'), 2)

# 08 五个问题
Q1 = G('q1'); pad(Q1, G('q3'), ['F', 'C', 'Bb', 'C'], 32, bv=36); chapter('q1', 'F', 0.4); tune(Q1 + 2 * BAR, 'clar', 0, 48, 0, 12)
run([('q1', ['F', 'C', 'Bb', 'C'], 2, 36, [('f3_', '前三个问题', 82, .5), ('l2_', '后两个问题', 84, .5, 'F')]), ('q2', prS, 1, 36, [('other', '别的本事', 80, .45), ('cheapq', '便宜算不算', 84, .5, 'F'), ('next', '下一期', 80, .45), ('stock', '别急着买', 82, .5, 'Dm')])])
marks('q1', ('第一，', '第二，', '第三，', '第四，', '第五，'), (72, 74, 77, 81, 84), 60, lambda t: stampf(t, .5)); coin(HITS['stock'], 50); riser(G('q3'), 1)

# 尾声：转 D 大调；最后一次关灯，只剩窗外夜色和钢琴，收在一个和弦上
Z1 = G('q3'); prZ = ['D', 'G', 'Bm', 'A']; z_off = W_('q4', '关一次灯', end=True) - .05; Z5 = grid(W_('q4', '哪一种都没有错'))
pad(Z1, z_off, prZ, 40); arp(Z1, tl.T('q4'), prZ, 36, lo=62, step=BEAT / 4); drive(Z1, tl.T('q4'), prZ, 2, 38); chapter('q3', 'D', 0.5); tune(Z1 + BAR, 'harpsi', 0, 52, 0, 12, major=True); tune(Z1 + BAR, 'violin', 0, 50, 0, 12, major=True)
hit('pineans', 'q3', '谁也留不住', 82, .5); [thud(W_('q3', '菠萝谁都能卖') + .2 * i, .26) for i in range(5)]; hit('hermans', 'q3', '只属于它自己', 86, .55); stab(HITS['hermans'], 'D', 70)
off('off_q4', z_off); pad(z_off + .2, Z5, ['Bm', 'G'], 26, bassname=None)
for w, p in (('先问问自己', 66), ('如果没有别人', 69), ('我还愿意', 71), ('如果不愿意', 69), ('买的就是别人', 66), ('如果愿意', 74), ('你可能是看中', 76), ('也可能是喜欢', 78), ('觉得它符合', 74)): note('piano', p, W_('q4', w), W_('q4', w) + 2.6, 56)
hit('gaze', 'q4', '别人的目光', 80, .45); pad(Z5, END, prZ, 38); arp(Z5, END, prZ, 36, lo=62, step=BEAT / 2, name='harp'); tune(Z5, 'clar', 0, 52, 0, 8, major=True); tune(Z5, 'cello', -12, 52, 0, 8, major=True); t_last = hit('last', 'q4', '是哪一种', 100, .9)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 56)
stab(t_last, 'D', 84); harpup(t_last, 80, 38)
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
# 实景音效单独一条（混音时少压一点）：开关、放上桌、马蹄、缝线、盖章、快门、船笛、水、风
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'stamp': x = bp(w, 90, 420) * np.exp(-tt * 26) * 1.2 + 0.6 * np.sin(2 * np.pi * 92 * tt) * np.exp(-tt * 28) + bp(w, 1200, 3200) * np.exp(-tt * 90) * 0.35
    elif kd == 'thud':      # 东西放上木桌：闷的一声
        x = 0.8 * np.sin(2 * np.pi * (58 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 13) + bp(w, 120, 600) * np.exp(-tt * 34) * 1.1 + bp(w, 900, 2800) * np.exp(-np.clip(tt - .03, 0, None) * 18) * (tt > .03) * .07; pan = 0.5 + r2.uniform(-.12, .12)
    elif kd == 'click':     # 灯的开关：短促的两下咔哒，带一点金属壳的共鸣
        x = 0
        for d_, q_ in ((0.0, 1.0), (0.045, 0.55)): z = np.clip(tt - d_, 0, None); x = x + (tt >= d_) * q_ * (bp(w, 1500, 4200) * np.exp(-z * 260) * 1.2 + .42 * np.sin(2 * np.pi * 1180 * z) * np.exp(-z * 120) + .5 * np.sin(2 * np.pi * 190 * z) * np.exp(-z * 60))
    elif kd == 'hoof':      # 马蹄：石板路上的一声
        f_ = r2.uniform(360, 520); x = (.8 * np.sin(2 * np.pi * f_ * tt) * np.exp(-tt * 60) + bp(w, 500, 1600) * np.exp(-tt * 90) * .6 + .4 * np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 45)) * .8; pan = 0.5 + .22 * math.sin(t * 1.3)
    elif kd == 'stitch':    # 缝线拉过皮子
        x = bp(w, 1100, 3000) * np.exp(-((tt - .10) / .055) ** 2) * .55 + .35 * np.sin(2 * np.pi * 150 * tt) * np.exp(-tt * 60); pan = 0.5 + r2.uniform(-.2, .2)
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
