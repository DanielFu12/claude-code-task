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


CHAPKEY = {'a1': '第一个问题', 'b1': '第二个问题', 'c1': '第三个问题', 'g1': '把这三个', 'f1': '靠默认', 'v1': '下次听到', 'z1': '回到开头'}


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


# ─────────────────────────── 本期声音母题：雪坡 ───────────────────────────
# 一段往下滑的旋律贯穿全片：雪橇落地一声轻响 → 滑行（下行旋律 + 雪面的沙沙声）；滑得越多，旋律越厚越顺（习惯）；
# 收租金是一声清脆的铃；雪橇被挪走，旋律停，只剩踩雪的脚步声；大雪来了，先是风声，然后安静；结尾是由远到近的脚步。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, trumpet=56, mbox=10, vibes=11)
THEME = [(0, 77, 1), (1, 76, .5), (1.5, 74, .5), (2, 72, 1), (3, 69, 1), (4, 70, 1), (5, 69, .5), (5.5, 67, .5), (6, 65, 2), (8, 77, 1), (9, 76, .5), (9.5, 74, .5), (10, 72, 1), (11, 74, 1), (12, 72, 1.5), (13.5, 69, .5), (14, 67, 2)]
PRT = ['F', 'Bb', 'Dm', 'C']; SFX = []      # (时刻, 种类, 音量, 时长)


def tune(t0, name, tr=0, v=60, a=0, b=16, key=0):
    """某件乐器拉主旋律的第 a–b 拍。key=-3 → D 大调"""
    for s, p, d in THEME:
        if a <= s < b: note(name, p + tr + key, t0 + (s - a) * BEAT, t0 + (s - a + d * 0.96) * BEAT, v)


SEC = (('violin', 0, 62), ('viola', -12, 54), ('flute', 12, 46), ('clar', 0, 44), ('cello', -24, 58), ('horn', -12, 44))
def ensemble(t0, a=0, b=16, v=0, key=0, n=6):
    for nm, tr, vv in SEC[:n]: tune(t0, nm, tr, vv + v, a, b, key=key)


def land(t, v=80):
    """雪橇落地"""
    drum(76, t, v, 0.08); drum(77, t + 0.05, v - 14, 0.08); drum(41, t, v - 20, 0.2); SFX.append((t, 'thud', 0.7, 0.3))
def slide(t, dur=2.0, g=0.5, v=46, n=9):
    """滑下来：竖琴下行 + 雪面沙沙声"""
    SFX.append((t, 'slide', g, dur)); sc = (89, 86, 84, 81, 79, 77, 74, 72, 69, 67, 65, 62)
    for i in range(n): u = (i / max(1, n - 1)) ** 0.6; tt = t + dur * 0.75 * u; note('harp', sc[i % 12], tt, tt + 0.8, v + 10 * u)
def rent(t, v=66):
    """收租金：清脆的铃"""
    note('celesta', 98, t, t + 1.4, v); note('vibes', 86, t, t + 1.6, v - 12); drum(81, t, 34, 0.3)
def steps(t0, t1, every=0.42, g=0.5, g1=None):
    t = t0; k = 0
    while t < t1: u = (t - t0) / max(1e-6, t1 - t0); SFX.append((t, 'step', g + ((g1 if g1 is not None else g) - g) * u, 0.22)); t += every; k += 1
def wind(t0, t1, g=0.6): SFX.append((t0, 'wind', g, t1 - t0))
def tick(t0, t1, v=40, every=BEAT):
    t = t0
    while t < t1 - 1e-6: drum(76, t, v, 0.08); drum(77, t + every / 2, v - 10, 0.08); t += every
def tap(t, v=70): drum(76, t, v, .05); note('celesta', 86, t, t + .5, v - 24)      # 手机上点一下


prD = ['Dm', 'Bb', 'Gm', 'A']; prU = ['F', 'C', 'Dm', 'Bb']; prS = ['Dm', 'C', 'Bb', 'C']
# 引子：点手机（轻）→ 263 亿（推）→ 点几下就换掉（反差）→ 微软不灵 → 两边对着放 → 生活片段 → 片名
note('pad', 41, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o2'), prU, 1, 38); [tap(tl.WT('o1', '输几个字') + 0.16 * i, 56) for i in range(4)]; hit('def', 'o1', '默认选项', 80, 0.5); stab(HITS['def'], 'Dm', 58)
drive(tl.T('o2'), tl.T('o3'), prD, 2, 40); hit('pay', 'o2', '要付钱', 70, 0.35); rent(HITS['pay']); hit('n263', 'o2', '二百六十三', 88, 0.6); stab(HITS['n263'], 'Bb', 72); hit('x4', 'o2', '四倍', 78, 0.4); hit('n200', 'o2', '两百亿', 78, 0.45); rent(HITS['n200'])
drive(tl.T('o3'), tl.WT('o3', '那谷歌'), prU, 1, 38); [tap(tl.WT('o3', w)) for w in ('打开设置', '点几下', '就换掉了')]; drive(tl.WT('o3', '那谷歌'), tl.T('o4'), prD, 2, 38); hit('why', 'o3', '为什么还', 66, 0.3); hit('n68', 'o3', '六到八成', 88, 0.6); fall(HITS['n68'] + .1, 8)
drive(tl.T('o4'), tl.T('o5'), prS, 1, 38); hit('dull', 'o4', '不灵了', 72, 0.4); hit('res', 'o4', '结果呢', 60, 0.25); hit('p80', 'o4', '八成的搜索', 82, 0.5)
ostinato(tl.T('o5'), tl.T('o6'), ['Bb', 'C', 'Dm', 'A'], 36); pad(tl.T('o5'), tl.T('o6'), ['Bb', 'C', 'Dm', 'A'], 36); hit('sideA', 'o5', '有人花', 66, 0.35); hit('sideB', 'o5', '有人把', 66, 0.35); hit('use', 'o5', '有没有用', 86, 0.55)
drive(tl.T('o6'), TITLE - 2 * BAR, prU, 2, 40); chime((('o6', '每天早上'), ('o6', '每天打开'), ('o6', '总是选择')), (74, 77, 81)); hit('notsel', 'o6', '根本没有在选', 74, 0.4)
riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom')); stab(TITLE, 'F', 92); ensemble(TITLE + 0.02, 0, 4, 14)
P1 = G('p1')

# 01 雪坡：安静 → 雪橇落地 → 滑（独奏）→ 又滑（加人）→ 深槽（全体）→ 一出发还是滑进槽里
pad(P1, tl.T('p2'), ['F', 'Bb'], 30, bassname=None); wind(P1 - 0.3, tl.WT('p1', '有人在坡顶'), 0.30); hit('sled', 'p1', '一架雪橇', 0, 0); land(HITS['sled'] + 0.02); hit('go1', 'p1', '滑下来', 0, 0); slide(HITS['go1'] + .05, 2.4); tune(grid(HITS['go1']) + BEAT * 0, 'flute', 0, 54, 0, 4)
drive(tl.T('p2'), tl.T('p3'), PRT, 1, 34); hit('go2', 'p2', '又顺着它', 0, 0); slide(HITS['go2'] - .1, 1.8, 0.45); hit('hun', 'p2', '滑上一百次', 60, 0.25); [slide(HITS['go2'] + d, u, 0.4, 44, 6) for d, u in ((1.9, 1.1), (3.1, .9), (4.1, .8))]
_q = grid(HITS['go2']); tune(_q, 'clar', 0, 52, 0, 4); tune(_q, 'flute', 12, 44, 0, 4); hit('deep', 'p2', '一道深槽', 80, 0.45); ensemble(grid(HITS['deep']), 0, 4, 0); hit('off', 'p2', '雪橇一出发', 0, 0); slide(HITS['off'], 2.0, 0.6); hit('ingr', 'p2', '还是会滑进', 74, 0.35)
drive(tl.T('p3'), tl.T('p4'), PRT, 2, 38); hit('tDef', 'p3', '就是默认选项', 80, 0.45); hit('tHab', 'p3', '就是习惯', 80, 0.45); drive(tl.T('p4'), tl.T('p5'), prS, 1, 36); hit('brain', 'p4', '不大愿意改变', 72, 0.35)
drive(tl.T('p5'), tl.T('p6'), prU, 1, 38); hit('d7', 'p5', '七天', 74, 0.4); hit('same', 'p5', '差不多一样多', 84, 0.5); stab(HITS['same'], 'Bb', 60)
drive(tl.T('p6'), tl.WT('p6', '不是爆米花'), prD, 1, 36); hit('less', 'p6', '明显吃得少', 72, 0.35); hit('brk', 'p6', '断了', 88, 0.6); fall(HITS['brk'] + .1, 6)
drive(tl.T('p7'), tl.T('p8'), prS, 2, 38); hit('mail', 'p7', '二零零五年', 64, 0.3); hit('most', 'p7', '大多数用户', 82, 0.5); stab(HITS['most'], 'F', 64)
drive(tl.T('p8'), tl.T('p9'), prU, 1, 38); chime((('p8', '它就摆在面前'), ('p8', '人已经用顺手'), ('p8', '人是真的想要')), (74, 77, 81), 56, 70); hit('freq', 'p8', '使用频率高', 78, 0.4)
drive(tl.T('p9'), tl.T('p10'), prD, 2, 38); hit('neq', 'p9', '不等于换不掉', 86, 0.55); hit('torch', 'p9', '自带了手电筒', 74, 0.4); fall(HITS['torch'] + .3, 6); hit('swipe', 'p9', '手指一滑', 72, 0.35); SFX.append((HITS['swipe'], 'slide', 0.4, 0.5))
drive(tl.T('p10'), G('a1') - 2 * BAR, PRT, 1, 38); hit('snowp', 'p10', '印在雪上', 78, 0.45); chime((('p10', '是谁摆的'), ('p10', '挪开'), ('p10', '再下一场大雪')), (74, 77, 81), 56, 74); riser(G('a1'), 2)

# 02 第一问：收租的铃 → 涨到三成（推上去）→ 换回去（掉下来）→ 雪橇挪走，人跟着走 → 租不到
A1 = G('a1'); pad(A1, G('b1'), prD, 34, bv=38); chapter('a1', 'Dm'); steps(tl.WT('a1', '也就是说') - 0.8, tl.WT('a1', '也就是说') + 0.4, 0.26, 0.35)
drive(A1, tl.T('a3'), prD, 1, 38); hit('r200', 'a2', '两百亿', 80, 0.45); rent(HITS['r200']); hit('say', 'a2', '它说了算', 74, 0.4)
drive(tl.T('a3'), tl.T('a4'), prU, 2, 38); hit('renter', 'a3', '来租位置', 66, 0.3); rent(tl.WT('a3', '付租金')); hit('own', 'a3', '自己修坡', 78, 0.4)
drive(tl.T('a4'), tl.T('a5'), prD, 1, 38); hit('swap', 'a4', '换成了雅虎', 74, 0.4); hit('n375', 'a4', '三亿七千五百万', 82, 0.5); rent(HITS['n375'])
drive(tl.T('a5'), tl.WT('a5', '可要把这笔'), prU, 2, 40); hit('up30', 'a5', '涨到了三成', 80, 0.45); drive(tl.WT('a5', '可要把这笔'), tl.T('a6'), prD, 1, 38); [tap(tl.WT('a5', '更多广告') + .22 * i, 60) for i in range(4)]; hit('back', 'a5', '又把默认换回', 78, 0.45); hit('gone', 'a5', '也跟着没了', 72, 0.4); fall(HITS['gone'], 8)
hit('moved', 'a6', '雪橇一挪走', 74, 0.35); land(HITS['moved'] + 0.9, 74); steps(tl.WT('a6', '人就跟着'), tl.E('a6') + 0.2, 0.13, 0.35)
drive(tl.T('a7'), tl.T('a8'), prD, 1, 36); hit('shut', 'a7', '它关掉了', 84, 0.55); hit('one', 'a7', '是一回事', 64, 0.3); hit('other', 'a7', '完全是另一回事', 76, 0.4)
drive(tl.T('a8'), G('b1') - 2 * BAR, prU, 2, 38); chime((('a8', '自己的'), ('a8', '租来的'), ('a8', '还剩下多少')), (74, 77, 81)); riser(G('b1'), 2)

# 03 第二问：雪橇挪开，人踩着雪走回来 → 七成 / 三成 → 有答案了 → 实验 → 伦敦
B1 = G('b1'); pad(B1, G('c1'), prU, 34, bv=36); chapter('b1', 'Dm'); land(tl.WT('b1', '把雪橇挪开') + 1.0, 74); drive(B1, tl.T('b2'), prD, 1, 36)
drive(tl.T('b2'), tl.WT('b2', '可大多数'), prD, 1, 38); hit('drop67', 'b2', '掉到了六七成', 80, 0.45); fall(HITS['drop67'], 6); hit('most2', 'b2', '可大多数的搜索', 70, 0.3); steps(tl.WT('b2', '还是回到') - .5, tl.WT('b2', '还是回到') + 1.8, 0.10, 0.35); hit('earn', 'b2', '自己挣来', 82, 0.5); stab(HITS['earn'], 'F', 68)
drive(tl.T('b3'), tl.T('b4'), prS, 1, 38); hit('inst', 'b3', '另外装一个', 70, 0.35); hit('weak', 'b3', '就会变小', 72, 0.35); hit('not0', 'b3', '不等于没有', 80, 0.45)
drive(tl.T('b4'), tl.T('b5'), prU, 1, 38); hit('b70', 'b4', '七成的搜索', 76, 0.4); hit('b30', 'b4', '三成', 76, 0.45)
drive(tl.T('b5'), tl.T('b6'), PRT, 2, 38); hit('yes', 'b5', '有用：', 86, 0.55); stab(HITS['yes'], 'F', 70); hit('okp', 'b5', '差不多就行', 66, 0.3); hit('must', 'b5', '非它不可', 80, 0.45); steps(tl.WT('b5', '留不住的'), tl.E('b5'), 0.27, 0.4)
drive(tl.T('b6'), tl.T('b7'), prD, 1, 38); hit('p12', 'b6', '百分之一点二', 84, 0.5); drive(tl.T('b7'), tl.T('b8'), prU, 2, 38); hit('usd10', 'b7', '十美元', 66, 0.3); rent(HITS['usd10'], 56); hit('third', 'b7', '三分之一', 82, 0.5); hit('never', 'b7', '从来没有比较', 78, 0.45)
drive(tl.T('b8'), tl.T('b9'), prD, 1, 38); hit('strike', 'b8', '工人罢工', 72, 0.4); hit('in20', 'b8', '每二十个人', 70, 0.35); hit('best', 'b8', '不等于它最好', 78, 0.45)
drive(tl.T('b9'), G('c1') - 2 * BAR, prU, 2, 38); chime((('b9', '自己找回来'), ('b9', '愿意留下')), (77, 81)); riser(G('c1'), 2)

# 04 第三问：大雪（风声，然后安静）→ IE：稳 → 五年空白（只剩钟摆）→ 雪越下越大 → 走到头 → 谷歌：又一道新印
C1 = G('c1'); pad(C1, G('g1'), prD, 34, bv=36); chapter('c1', 'Dm'); wind(tl.WT('c1', '下一场大雪') - 0.4, tl.WT('c1', '这场雪') + 1.5, 0.75); hit('cover', 'c1', '都盖住', 70, 0.35); drive(tl.WT('c1', '这场雪'), tl.T('c2'), prD, 1, 36); hit('void', 'c1', '不算数', 74, 0.4)
drive(tl.T('c2'), tl.T('c3'), prS, 2, 38); hit('p95', 'c2', '百分之九十五', 88, 0.6); stab(HITS['p95'], 'Dm', 70)
tick(grid(tl.T('c3')), grid(tl.WT('c3', '这中间')), 44); hit('y5', 'c3', '五年多', 78, 0.45); drive(tl.WT('c3', '这中间'), tl.T('c4'), prD, 2, 38); hit('ff', 'c3', '火狐来了', 66, 0.3); hit('cr', 'c3', 'Chrome也', 66, 0.3); wind(tl.WT('c3', '雪越下越大') - .3, tl.T('c4'), 0.6); hit('mob', 'c3', '搬到了手机', 78, 0.45)
drive(tl.T('c4'), tl.T('c5'), prD, 1, 38); hit('cross', 'c4', '超过了', 78, 0.45); hit('end', 'c4', '走到了头', 86, 0.6); fall(HITS['end'] + .1, 8); hit('left', 'c4', '没有留下来', 72, 0.4)
drive(tl.T('c5'), tl.T('c6'), prU, 2, 40); hit('buy', 'c5', '买下了安卓', 80, 0.45); rent(tl.WT('c5', '付租金'), 54); chime((('c5', '八成；'), ('c5', '将近九成'), ('c5', '百分之九十五')), (74, 77, 81), 58, 76)
drive(tl.T('c6'), tl.T('c7'), PRT, 1, 38); hit('put', 'c6', '把雪橇摆好', 0, 0); land(HITS['put'] + 0.2, 76); slide(tl.WT('c6', '人坐上去') + 0.75, 2.0, 0.4); hit('both', 'c6', '两样都有', 82, 0.5); slide(tl.WT('c6', '新的印子') - .3, 2.2, 0.5); ensemble(grid(HITS['both']), 0, 8, 0)
drive(tl.T('c7'), G('g1') - 2 * BAR, prU, 1, 38); hit('again', 'c7', '重新选了一次', 78, 0.45); riser(G('g1'), 2)

# 05 咖啡店：明亮（拨弦 + 单簧管哼主旋律）→ 位置值钱 → 搬走，三十个人走过来 → 下雪 → 多走三分钟的理由
G1 = G('g1'); pad(G1, G('f1'), PRT, 32, bv=36); chapter('g1', 'F', 0.4); drive(G1, tl.T('g3'), PRT, 2, 36); tune(G1 + 4 * BAR, 'clar', 0, 56, 0, 16); hit('usual', 'g1', '老样子', 66, 0.3); rent(tl.WT('g1', '扫码'), 50); hit('cups', 'g1', '两百多杯', 72, 0.35); hit('really', 'g2', '真的是这样', 70, 0.35)
for lid, w in (('g3', '第一问'), ('g4', '第二问'), ('g6', '第三问')): t = hit('gq_' + lid, lid, w, 74, 0.35); note('celesta', 77, t, t + 1.2, 56)
drive(tl.T('g3'), tl.T('g7'), PRT, 1, 36); hit('half', 'g3', '涨一半', 78, 0.45); rent(HITS['half'], 60); hit('slot', 'g3', '是这个位置', 70, 0.35); hit('n30', 'g4', '有三十位', 86, 0.55); steps(tl.WT('g4', '走过来') - 1.0, HITS['n30'] + 0.4, 0.12, 0.35); hit('hisc', 'g5', '他的咖啡', 74, 0.4); wind(tl.WT('g6', '再下一场') - .2, tl.WT('g6', '楼上的'), 0.4); hit('far', 'g6', '没有那么要紧', 70, 0.35); hit('find', 'g6', '找他这一家', 74, 0.4)
drive(tl.T('g7'), tl.T('g8'), PRT, 2, 38); hit('n40', 'g7', '四十个', 66, 0.3); hit('n50', 'g7', '五十个', 72, 0.35); hit('min3', 'g7', '多走三分钟', 84, 0.5); stab(HITS['min3'], 'F', 66); drive(tl.T('g8'), G('f1') - 2 * BAR, prU, 1, 38); hit('ask', 'g8', '还会去买吗', 80, 0.45); riser(G('f1'), 2)

# 06 印子是怎么没的
F1 = G('f1'); pad(F1, G('v1'), prD, 34, bv=38); chapter('f1', 'Dm', 0.4); drive(F1, tl.T('f3'), prD, 1, 38); hit('w1', 'f2', '规矩变了', 72, 0.4); hit('ill', 'f2', '违反了', 80, 0.5); hit('yr1', 'f2', '只能签一年', 84, 0.5); hit('want0', 'f2', '因为想用', 62, 0.25)
drive(tl.T('f3'), tl.T('f4'), prS, 2, 38); hit('w2', 'f3', '忘了退的钱', 72, 0.4); hit('newc', 'f3', '明显变多', 74, 0.4); hit('dbl', 'f3', '翻了一倍', 84, 0.5)
drive(tl.T('f4'), tl.T('f5'), prD, 1, 38); hit('n25', 'f4', '二十五亿', 84, 0.55); [tap(tl.WT('f4', '四个页面') + .30 * i, 62) for i in range(6)]; hit('deny', 'f4', '没有承认', 62, 0.3)
drive(tl.T('f5'), tl.T('f6'), prS, 2, 38); hit('w3', 'f5', '换成了别人', 76, 0.45); steps(HITS['w3'] - .9, HITS['w3'] + .3, 0.22, 0.35); hit('ai', 'f5', 'AI助手', 76, 0.4)
drive(tl.T('f6'), tl.T('f7'), prD, 1, 38); hit('first', 'f6', '第一次下降', 82, 0.5); fall(HITS['first'], 6); hit('grow', 'f6', '还在增长', 66, 0.3); hit('p12b', 'f6', '百分之十二', 78, 0.45)
wind(tl.T('f7') - 0.2, tl.E('f7') + 0.6, 0.55); drive(tl.WT('f7', '能确定'), G('v1') - 2 * BAR, prD, 1, 36); hit('q3', 'f7', '第三个问题', 74, 0.4); riser(G('v1'), 2)

# 07 验证清单
V1 = G('v1'); pad(V1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(V1, G('z1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v2', '第一，'), ('v3', '第二，'), ('v4', '第三，'))): t = tl.WT(l_, w); HITS['check%d' % k_] = t; note('celesta', (72, 74, 77)[k_], t, t + 1.2, 54); knock(t, 70)
for k_, w in enumerate(('是不是把', '是不是靠')): t = tl.WT('v5', w); HITS['risk%d' % k_] = t; drum((43, 41)[k_], t, 70, 0.2)
for k_, w in enumerate(('付给渠道', '风险提示里', '再找几个')): t = tl.WT('v6', w); note('celesta', (77, 79, 81)[k_], t, t + 1, 50)
hit('lost', 'v6', '消失了', 76, 0.4); riser(G('z1'), 2)

# 08 答案：转 D 大调；一个光点变成一片 → 片名 → 雪地安静下来，脚步由远到近 → 三句金字
Z1 = G('z1'); prZ = ['D', 'G', 'Bm', 'A']; Z4 = tl.WT('z4', '雪橇挪走了') - 0.2; pad(Z1, END, prZ, 44); arp(Z1, Z4, prZ, 40, lo=62, step=BEAT / 4); drive(Z1, tl.T('z4'), prZ, 2, 38); chapter('z1', 'D', 0.5)
for w in ('租来的', '回来了', '走过来了'): t = tl.WT('z1', w); note('celesta', 78, t, t + 1, 56); drum(43, t, 66, .2)
hit('noans', 'z1', '还没有答案', 70, 0.35); hit('sec1', 'z2', '那一秒钟', 84, 0.55); stab(HITS['sec1'], 'D', 66); _t = tl.WT('z2', '那么多人'); hit('n200b', 'z2', '两百多亿', 84, 0.5, end=False) if False else None
HITS['n200b'] = tl.WT('z2', '两百多亿', nth=1); timp(HITS['n200b'], 38, 84); SUBS.append((HITS['n200b'], 0.5, 'boom')); twinkle(_t, HITS['n200b'], 20)
hit('nosel', 'z3', '没有在选', 78, 0.45); hit('zdef', 'z3', '别人替我们', 66, 0.3); hit('zhab', 'z3', '习惯替我们', 66, 0.3)
steps(tl.WT('z4', '还有人') - 0.3, tl.WT('z5', '想要，') + 0.3, 0.43, 0.25, 1.0); land(tl.WT('z4', '雪橇挪走了'), 60); wind(tl.WT('z4', '印子盖住') - .5, tl.WT('z4', '还有人') + .6, 0.5); hit('moat', 'z4', '那才是护城河', 88, 0.6); stab(HITS['moat'], 'D', 72)
Z5 = grid(tl.S('z5') - 0.1); drive(Z5, END, prZ, 3, 40); ensemble(Z5, 0, 8, 6, key=-3); chime((('z5', '默认，'), ('z5', '习惯，')), (74, 78), 58, 76); t_last = hit('last', 'z5', '想要，', 110, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 58)
stab(t_last, 'D', 92)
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
# 实景音效单独一条（混音时少压一点）：雪橇落地、雪面沙沙声、踩雪、风雪
sx = np.zeros((N, 2)); r2 = np.random.default_rng(17)
def bp(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
for t, kd, g, du in SFX:
    n = int(du * SR); tt = np.arange(n) / SR; w = r2.standard_normal(n); u = tt / max(du, 1e-6); pan = 0.5
    if kd == 'thud': x = bp(w, 90, 420) * np.exp(-tt * 22) * 1.1 + 0.5 * np.sin(2 * np.pi * 86 * tt) * np.exp(-tt * 26)
    elif kd == 'step':      # 踩雪：两下很短的“咯吱”
        e = np.exp(-((tt - 0.035) / 0.018) ** 2) + 0.75 * np.exp(-((tt - 0.10) / 0.026) ** 2); gr = np.repeat(r2.random(n // 90 + 1) ** 3, 90)[:n]; x = bp(w, 500, 2600) * e * (0.35 + gr) * 1.5 + bp(w, 90, 260) * e * 0.8; pan = 0.5 + r2.uniform(-.08, .08)
    elif kd == 'slide': x = bp(w, 700, 3000) * np.sin(np.pi * u ** 0.8) ** 1.4 * 0.42 + bp(w, 180, 500) * np.sin(np.pi * u) * 0.35; pan = 0.5
    else:
        m = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt + 1) * np.sin(2 * np.pi * 0.11 * tt); x = (bp(w, 160, 520) * 0.8 + bp(w, 520, 1200) * 0.28 * m) * m * np.minimum(1, tt / 1.2) * np.minimum(1, (du - tt) / 1.4) * 0.55
    i0 = int(t * SR); m_ = min(N, i0 + n) - i0
    if i0 >= 0 and m_ > 0: sx[i0:i0 + m_, 0] += (x * g * 2 * (1 - pan))[:m_]; sx[i0:i0 + m_, 1] += (x * g * 2 * pan)[:m_]
sx = lp(sx, 6500, 2); wet = np.stack([fftconvolve(sx[:, k], ir[:, k])[:N] for k in range(2)], 1); sx = 0.9 * sx + 0.18 * wet
sf.write(os.path.join(WORK, 'sfx.wav'), (sx * 0.34).astype(np.float32), SR)
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
