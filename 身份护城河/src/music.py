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
TITLE = tl.SE('o6') + 0.55; HITS['title'] = TITLE
G = lambda lid: grid(tl.S(lid) - BEAT)
END = tl.SE('z3') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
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


CHAPKEY = {'a1': '第一关', 'b1': '第二关', 'c1': '第三关', 'm1': '贵州茅台', 'g1': '小区门口', 'd1': '有三个', 'q1': '分四步', 'z1': '回答开头'}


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
_idl = [s['id'] for s in tl.d['segs']]; _nxt = dict(zip(_idl, _idl[1:])); GATE = {'o6': TITLE - 2 * BAR}
for _c in ('a1', 'b1', 'c1', 'm1', 'g1', 'd1', 'q1', 'z1'): GATE[_idl[_idl.index(_c) - 1]] = G(_c) - 2 * BAR
def marks(l, words, ps=(72, 74, 77, 81, 84, 86), v=54, f=None):
    """列举：每个词一声钢片琴 + 轻通鼓；f 再给每个词配一个实景音"""
    for k_, w in enumerate(words):
        t = W_(l, w); note('celesta', ps[k_ % len(ps)], t, t + 1.2, v); drum((41, 43, 45, 47)[k_ % 4], t, 66, .2)
        if f: f(t)

# 引子：出租的菠萝（羽管键琴小步舞曲）→ 爱马仕 → 片名
note('pad', 38, 0.0, TITLE, 26); ramp('pad', 0.0, 2.0, 30, 100); lampon('open', .35, 'Dm'); tune(BAR * .5, 'harpsi', 0, 62, 0, 16); tune(BAR * .5, 'cello', -24, 46, 0, 16); tune(BAR * 4.5, 'harpsi', 12, 50, 0, 8)
run([('o1', PRT, 0, 34, [('rent', '可以租的', 78, .45), ('noeat', '不能吃', 74, .35), ('back', '还得还回去', 82, .5)]), ('o2', prU, 1, 36, [('dear', '太贵了', 80, .45), ('b80', '八十英镑', 84, .5, 'F'), ('coach', '新马车', 84, .5)]), ('o3', prU, 2, 34, [('cheap', '十几块钱', 78, .4)]), ('o4', prS, 2, 36, [('hermes', '爱马仕的皮包', 82, .5, 'Dm'), ('y1837', '一八三七年', 78, .4), ('cant', '有钱也不一定', 82, .5)]),
     ('o5', prD, 1, 38, [('seen', '别人看得见', 86, .55, 'F'), ('why0', '不值钱了', 80, .45), ('still', '一直卖得这么贵', 82, .5)]), ('o6', prU, 2, 38, [('q0', '明天，客人', 80, .45), ('ask0', '买的到底是什么', 84, .5)])])
thud(W_('o1', '摆在餐桌') - .05, .8); hoof(HITS['coach'] - .5, 10, .5); wind(W_('o2', '英国天气冷') - .5, W_('o2', '才能结出') + .5, .45); coin(HITS['b80'], 54); coin(HITS['cheap'], 50); thud(tl.T('o5') + .1, .8); fall(HITS['why0'], 7)
riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); lampon('t_on', TITLE, 'Dm'); harpup(TITLE, 84, 38); harpup(TITLE + .5, 66, 50); stab(TITLE, 'Dm', 92); ensemble(TITLE + 0.02, 0, 4, 14); tune(TITLE + .02, 'harpsi', 0, 66, 0, 4)
P1 = G('p1')

# 01 多付的钱：三种理由 → 关灯测试 → 信号 → 三种心理 → 菠萝跌价
pad(P1, tl.T('p3'), prU, 30, bv=34); tune(P1 + BAR, 'clar', 0, 52, 0, 16)
run([('p1', PRT, 1, 34, []), ('p2', prU, 1, 36, [('self', '也很开心', 78, .4), ('bigmark', '很大的标志', 78, .4), ('part', '有地位的成分', 82, .5)])])
marks('p1', ('第一种', '第二种', '第三种'), (69, 72, 77), 58); [stab(W_('p1', w), c, 60) for w, c in (('为了功能', 'F'), ('出于认同', 'C'), ('为了地位', 'Dm'))]
t_off = W_('p3', '把灯关掉', end=True) - .12; t_on = W_('p3', '这一期要讲的') - .15; drive(tl.T('p3'), t_off - BEAT, prD, 1, 34); hit('test', 'p3', '关灯测试', 86, .6); stab(HITS['test'], 'Dm', 70); off('off_p3', t_off); pad(t_off + .2, t_on, ['Dm', 'Bb'], 26, bassname=None)
for i, (w, p) in enumerate((('谁也不知道', 62), ('你还愿意', 69), ('如果愿意', 72), ('花给自己的；', 74), ('如果不愿意', 69), ('就是花给别人', 65))): note('piano', p, W_('p3', w), W_('p3', w) + 2.2, 56)
lampon('on_p3', t_on); drive(t_on, tl.T('p4'), prU, 1, 36)
run([('p4', prU, 2, 34, [('human', '人之常情', 80, .45, 'F'), ('signal', '一种信号', 84, .55, 'Dm')]), ('p5', PRT, 1, 36, [('cost', '不能太便宜', 80, .45), ('hard', '不能太容易', 80, .45), ('rich', '主人很有钱', 82, .5, 'F'), ('rent2', '租一个来撑场面', 78, .4)]), ('p6', prU, 2, 36, [('envy6', '嫉妒', 84, .55, 'Dm')]),
     ('p7', prS, 2, 38, [('y1842', '一八四二年', 82, .5, 'Dm'), ('b20', '二十万个', 88, .6, 'F'), ('half', '半个便士', 80, .45), ('flat', '显不出主人', 82, .5, 'Gm')]), ('p8', prD, 1, 38, [('neq', '不等于它有护城河', 84, .55, 'Dm'), ('power', '有没有定价权', 84, .5), ('g3', '三道关', 82, .5, 'F')])])
thud(W_('p5', '往餐桌上') + .1, .8); tune(W_('p5', '当年的菠萝'), 'harpsi', 0, 50, 0, 8); marks('p6', ('这是地位', '这是从众', '第三种'), (69, 74, 77), 56); water(W_('p7', '一八四二年') - .6, W_('p7', '街边的小贩'), .5); wind(W_('p7', '一八四二年') - .4, W_('p7', '光是伦敦'), .35); shiphorn(W_('p7', '成批地') - .1, .4); [thud(HITS['b20'] - .9 + .22 * i, .28) for i in range(7)]; coin(HITS['half'], 48); fall(HITS['flat'] - .1, 7)
marks('p8', ('认得出', '仿不了', '稀释不了'), (72, 77, 81), 60); riser(G('a1'), 2)

# 02 第一关：认得出
A1 = G('a1'); pad(A1, G('b1'), prU, 30, bv=36); chapter('a1', 'Dm'); tune(A1 + 2 * BAR, 'clar', 0, 48, 0, 16)
run([('a1', PRT, 1, 36, [('see', '看得见', 80, .45), ('read_', '看得懂', 80, .45), ('dark', '没有人知道', 82, .5)]), ('a2', prU, 2, 34, [('bed', '客人看不见', 80, .45), ('hand', '拿在手上', 80, .45, 'F')]), ('a3', prU, 2, 38, [('orange', '橙色', 84, .55, 'F'), ('easy', '太好认了', 84, .5)]), ('a4', prS, 1, 36, [('good', '因为它好用', 78, .4), ('more', '多花一些钱', 80, .45)])])
marks('a4', ('好用', '不是为了面子', '让别人看见'), (72, 74, 79), 46); riser(G('b1'), 2)

# 03 第二关：仿不了 —— 码头 → 拍卖 → 工匠
B1 = G('b1'); pad(B1, G('c1'), prD, 32, bv=36); chapter('b1', 'Dm')
run([('b1', prS, 1, 36, [('lost', '输在这一关', 84, .5, 'Gm'), ('drop0', '就掉下去了', 82, .5)]), ('b2', prD, 2, 38, [('mis', '别人仿不了', 80, .45), ('labubu', '拉布布就是', 76, .4), ('b108', '一百零八万元', 90, .65, 'F'), ('hot', '越炒越高', 82, .5), ('half2', '跌了一半以上', 88, .6, 'Gm')]), ('b3', prD, 1, 38, [('short', '缺货造成的', 82, .5), ('make', '多生产一些', 80, .45), ('nomoat', '算不上护城河', 86, .55, 'Dm')]),
     ('b4', PRT, 1, 36, [('diff', '情况不一样', 80, .45), ('hand2', '手工制作', 80, .45), ('m18', '十八个月', 86, .55, 'F')])])
drive(tl.T('b5'), G('c1') - 2 * BAR, prU, 1, 38); hit('fake', 'b5', '它的样子', 78, .4); hit('fame', 'b5', '积累下来的名声', 86, .55); stab(HITS['fame'], 'F', 70); water(W_('b1', '等到商人们'), W_('b1', '就掉下去了') + .6, .4); stampf(HITS['b108'] - .05, 1.0); rise(HITS['hot'] - .5, 1.3); fall(HITS['half2'] - .5, 8); [thud(HITS['make'] + .2 * i, .22) for i in range(6)]; stitch(W_('b4', '这些包要靠'), 7); stitch(HITS['m18'] + .6, 4); tune(tl.T('b4') + BAR, 'oboe', 0, 44, 0, 12)
riser(G('c1'), 2)

# 04 第三关：稀释不了 —— 爱马仕 → 苹果 → 山姆 → 一笔账
C1 = G('c1'); pad(C1, G('m1'), prD, 32, bv=36); chapter('c1', 'Dm')
run([('c1', prD, 1, 36, [('worst', '最难的一关', 82, .5), ('common', '越来越不稀奇', 82, .5, 'Gm'), ('want', '更想买了', 80, .45), ('unwant', '更不想买了', 80, .45)]), ('c2', prU, 2, 36, [('status', '靠的是地位', 80, .45, 'F'), ('layer', '分成几层', 78, .4), ('wait', '要等很久', 82, .5), ('few', '却很少', 84, .5)]),
     ('c3', prU, 2, 38, [('q4', '有一部是iPhone', 84, .5, 'F'), ('herd', '更多是从众', 84, .5), ('notalike', '和你们不一样', 82, .5, 'Gm'), ('fail', '就不灵了', 80, .45), ('alike', '和你们一样”，身边', 86, .55, 'F')]), ('c4', prS, 1, 36, [('gate', '靠的是门槛', 80, .45), ('b260', '二百六十元', 82, .5, 'F')]),
     ('c5', prD, 2, 38, [('pie', '好丽友派', 80, .45), ('same', '就能买到', 82, .5, 'Gm'), ('quit', '要退卡', 80, .45), ('downs', '下架了', 80, .45), ('dil', '跟外面一样', 86, .55, 'Dm')]), ('c6', prU, 1, 36, [('n1', '有多少人买', 80, .45), ('n2', '愿意多付多少钱', 80, .45), ('mul', '乘起来', 86, .55, 'F'), ('hold', '第二个数', 84, .5)]),
     ('c7', prU, 2, 38, [('b41', '四十一欧元', 88, .6, 'F'), ('six', '将近六成', 88, .6, 'F'), ('notall', '并不全是', 78, .4)])])
marks('c2', ('香水和丝巾', '最抢手的皮包'), (69, 77), 54); twinkle(HITS['alike'], HITS['alike'] + 3.0, 14); fall(HITS['fail'] - .5, 6); [thud(HITS['common'] - 1.0 + .22 * i, .24) for i in range(6)]; bell(W_('c4', '办一张')); fall(HITS['same'] - .1, 6); lampon('sam_on', W_('c5', '下架了') - .1, 'Bb'); coin(HITS['b41'], 54); coin(HITS['six'], 54); coin(HITS['b260'], 50); stampf(HITS['mul'] - .02, .7)
riser(G('m1'), 2)

# 05 茅台
M1 = G('m1'); pad(M1, G('g1'), PRT, 32, bv=36); chapter('m1', 'Dm'); tune(M1 + 2 * BAR, 'cello', -12, 52, 0, 16)
run([('m1', PRT, 1, 36, [('yes', '有身份护城河', 86, .55, 'F'), ('narrow', '变窄了不少', 82, .5, 'Gm')]), ('m2', prU, 2, 36, [('ok1', '茅台过了', 84, .5, 'F')]), ('m3', prU, 1, 36, [('y5', '至少要五年', 82, .5), ('ok2', '茅台也过了', 84, .5, 'F')]), ('m4', prS, 2, 38, [('app', '手机应用', 76, .4), ('p1499', '一千四百九十九', 78, .4), ('p1639', '一千六百三十九', 86, .55, 'F')]),
     ('m5', prS, 1, 38, [('whole2', '批发价，', 78, .4), ('p1700', '一千七百元', 86, .55, 'F'), ('pay', '多付钱', 80, .45), ('ok3', '茅台也过了', 86, .55, 'F')]), ('m6', prD, 2, 38, [('why1', '变窄了呢', 82, .5), ('few2', '场合变少了', 82, .5, 'Gm'), ('rule', '不上酒', 84, .5), ('p2200', '两千二百元', 78, .4), ('p1500', '跌破了', 88, .6, 'Dm'), ('first', '还是第一次', 86, .55, 'Gm')])])
drive(tl.T('m7'), G('g1') - 2 * BAR, PRT, 1, 38); hit('has', 'm7', '有，三道关', 86, .55); hit('level', 'm7', '还没有恢复', 80, .45); hit('watch', 'm7', '批发价能不能', 84, .5); [stampf(HITS[k] - .02, .7) for k in ('ok1', 'ok2', 'ok3')]; thud(W_('m2', '摆出一瓶'), .7); coin(HITS['p1639'], 52); coin(HITS['p1700'], 54); fall(HITS['p1500'] - .8, 8); shutter(HITS['rule'] - .1, .5)
riser(G('g1'), 2)

# 06 水果店：明亮（马林巴拨弦 + 单簧管主旋律），门铃
G1 = G('g1'); pad(G1, G('d1'), prU, 30, bv=36); chapter('g1', 'F', 0.4); tune(G1 + 2 * BAR, 'clar', 0, 54, 0, 16); arp(G1, G('d1') - 2 * BAR, prU, 34, lo=60, step=BEAT / 2, name='marimba')
run([('g1', prU, 2, 34, [('chen', '老板姓陈', 72, .3), ('b80o', '卖八十元', 78, .4), ('b168', '一百六十八元', 84, .5, 'F'), ('face', '拿出去体面', 82, .5)]), ('g2', prD, 1, 36, [('strange', '没见过', 78, .4), ('waste', '白花了', 82, .5, 'Gm'), ('known', '都认识的', 82, .5, 'F')]), ('g3', prU, 1, 36, [('copy', '同样的盒子', 78, .4), ('less20', '便宜二十元', 78, .4), ('two', '有两件事', 80, .45), ('lab', '贴了标签', 82, .5, 'F'), ('more20', '多花二十元', 84, .5, 'F'), ('safe', '不会丢面子', 82, .5)]),
     ('g4', prS, 1, 36, [('no', '没有答应', 84, .5, 'Dm'), ('b20l', '值这二十元', 84, .5, 'F')])])
drive(tl.T('g5'), G('d1') - 2 * BAR, PRT, 2, 36); hit('trust', 'g5', '信得过老陈', 86, .55); stab(HITS['trust'], 'F', 66); bell(W_('g1', '假设有一家') - .1); bell(W_('g3', '他就送新的') - .1); coin(HITS['b80o'], 48); coin(HITS['b168'], 54); [thud(W_('g3', '一个一个') + .3 * i, .3) for i in range(3)]; stampf(HITS['lab'], .7); lampon('lab_on', HITS['more20'] - .1); [thud(W_('g2', w), .4) for w in ('放过一种', '只放大家')]
riser(G('d1'), 2)

# 07 三种丢法
D1 = G('d1'); pad(D1, G('q1'), prD, 34, bv=36); chapter('d1', 'Dm')
run([('d1', prD, 1, 34, [('lessuse', '场合变少了', 84, .5, 'Gm')]), ('d2', prU, 2, 36, [('b800', '八百份授权', 86, .55, 'F'), ('every', '到处都是', 82, .5), ('dull', '觉得特别了', 82, .5, 'Gm')]), ('d3', prD, 2, 38, [('fur', '富贵的象征', 80, .45, 'F'), ('harm', '伤害动物', 80, .45), ('nine', '下降了九成', 90, .65, 'Dm'), ('envy', '让人羡慕了', 80, .45)])])
drive(tl.T('d4'), G('q1') - 2 * BAR, prS, 1, 38); hit('eyes', 'd4', '别人怎么看它', 86, .55); stab(HITS['eyes'], 'Dm', 68); hit('name_', 'd4', '自己的名声', 84, .5); [stampf(W_('d2', w), .7) for w in ('床单上', '平底锅上')]; [stampf(HITS['every'] - .4 + .28 * i, .4) for i in range(5)]; fall(HITS['dull'] - .2, 6); fall(HITS['nine'] - .3, 8); fall(W_('d1', '场合变少了'), 6)
riser(G('q1'), 2)

# 08 四步
Q1 = G('q1'); pad(Q1, G('z1'), ['F', 'C', 'Bb', 'C'], 32, bv=36); q_off = W_('q1', '第一步，关灯', end=True) - .1; q_on = W_('q1', '少付的') - .1; drive(Q1, q_off - BEAT, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('q1', 'F', 0.4); off('off_q1', q_off); [note('piano', p, W_('q1', w), W_('q1', w) + 2.2, 54) for w, p in (('如果没有人', 62), ('客人还愿意', 69), ('如果不愿意', 65))]; lampon('on_q1', q_on); drive(q_on, tl.T('q2'), prU, 1, 36)
drive(tl.T('q2'), tl.T('q3'), ['F', 'C', 'Bb', 'C'], 2, 36); hit('idv', 'q1', '身份值的钱', 84, .5)
for k_, w in enumerate(('第二步', '第三步', '第四步')): t = tl.WT('q2', w); note('celesta', (74, 77, 79)[k_], t, t + 1.2, 54); stampf(t, .55)
hit('stay', 'q2', '留下来了', 78, .4); hit('gone', 'q2', '还是走了', 80, .45); drive(tl.T('q3'), G('z1') - 2 * BAR, prS, 1, 36); hit('stock', 'q3', '急着买它的股票', 84, .5); hit('stock2', 'q3', '股票也值得', 80, .45); coin(HITS['stock'], 54)
riser(G('z1'), 1)

# 尾声：转 D 大调；最后一次关灯，只剩窗外夜色和钢琴，收在一个和弦上
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z3 = grid(tl.S('z3') - 0.1); pad(Z1, Z3, prZ, 40); arp(Z1, Z3, prZ, 36, lo=62, step=BEAT / 4); drive(Z1, tl.T('z2'), prZ, 2, 38); drive(tl.T('z2'), Z3, prZ, 1, 36); chapter('z1', 'D', 0.5); tune(Z1 + BAR, 'harpsi', 0, 52, 0, 16, major=True); tune(Z1 + BAR, 'violin', 0, 50, 0, 16, major=True)
hit('many', 'z1', '它就不稀奇了', 82, .5); [thud(W_('z1', '运来的多了') + .2 * i, .26) for i in range(5)]; hit('keep', 'z1', '也没有滥用', 84, .5); stab(HITS['keep'], 'D', 68); hit('cheapq', 'z2', '便宜算不算', 82, .5); hit('next', 'z2', '下一期', 80, .45)
z_off = W_('z3', '如果没有人知道') - .15; pad(Z3, z_off, prZ, 36); drive(Z3, z_off - BEAT, prZ, 1, 34); hit('test2', 'z3', '关灯测试', 86, .55); stab(HITS['test2'], 'D', 66); ensemble(Z3 + BAR, 0, 8, 0, major=True, n=5); off('off_z3', z_off); pad(z_off + .2, W_('z3', '两种都没有错'), ['Bm', 'G'], 26, bassname=None)
for w, p in (('如果没有人', 66), ('我还愿意', 71), ('如果愿意', 74), ('东西本身', 78), ('如果不愿意', 74), ('别人的目光', 69)): note('piano', p, W_('z3', w), W_('z3', w) + 2.6, 56)
hit('selfz', 'z3', '东西本身', 74, .35); hit('gaze', 'z3', '别人的目光', 80, .45); Z5 = grid(W_('z3', '两种都没有错')); pad(Z5, END, prZ, 38); arp(Z5, END, prZ, 36, lo=62, step=BEAT / 2, name='harp'); tune(Z5, 'clar', 0, 52, 0, 12, major=True); tune(Z5, 'cello', -12, 52, 0, 12, major=True); t_last = hit('last', 'z3', '是哪一种', 100, .9)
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
