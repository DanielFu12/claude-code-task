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
TITLE = tl.SE('o7') + 0.55; HITS['title'] = TITLE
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


CHAPKEY = {'a1': '第一个问题', 'b1': '第二个问题', 'c1': '第三个问题', 'g1': '你家楼下', 'f1': '看不见的东西', 'v1': '下次听到', 'z1': '回到弗里蒙特'}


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


# ─────────────────────────── 本期声音母题：同一段旋律（合奏） ───────────────────────────
# 一段四小节的旋律贯穿全片：各拉各的 → 合到一起；拉绳子时响起它的头几个音（丰田的安灯真的会放一小段旋律）；
# 走了一个人旋律还在；换掉一整排就散；绳子剪断，旋律断在半路；没人赶过来时，那几个音一直空响；结尾全体合奏。
PROG.update(violin=40, viola=41, flute=73, clar=71, oboe=68, trumpet=56, mbox=10, vibes=11)
THEME = [(0, 69, 1), (1, 72, 1), (2, 74, 1), (3, 77, 1), (4, 76, 1.5), (5.5, 72, .5), (6, 74, 2), (8, 69, 1), (9, 72, 1), (10, 74, 1), (11, 79, 1), (12, 77, 1.5), (13.5, 74, .5), (14, 72, 2)]
PRT = ['F', 'C', 'Dm', 'Bb']; BELL = [(0, 81, .5), (.5, 84, .5), (1, 86, .5), (1.5, 89, .75), (2.25, 88, .25), (2.5, 84, .5), (3, 86, 1)]
_mr = np.random.default_rng(16)


def tune(t0, name, tr=0, v=60, a=0, b=16, late=0.0, mess=0.0, key=0, drop=0.0):
    """某件乐器拉主旋律的第 a–b 拍。late：整体慢多少秒；mess：每个音乱掉多少秒；key=-3 → D 大调"""
    for s, p, d in THEME:
        if not a <= s < b or _mr.random() < drop: continue
        off = late + (mess * _mr.uniform(-1, 1) if mess else 0); wrong = int(_mr.choice([-1, 1, 2])) if mess > 0.15 and _mr.random() < 0.22 else 0
        note(name, p + tr + key + wrong, t0 + (s - a) * BEAT + off, t0 + (s - a + d * 0.96) * BEAT + off, v + _mr.uniform(-3, 3))


SEC = (('violin', 0, 66), ('viola', -12, 56), ('flute', 12, 48), ('clar', 0, 46), ('cello', -24, 60), ('horn', -12, 46))
def ensemble(t0, a=0, b=16, v=0, mess=0.0, skip=(), key=0, n=6, drop=0.0):
    for nm, tr, vv in SEC[:n]:
        if nm not in skip: tune(t0, nm, tr, vv + v, a, b, mess=mess, key=key, drop=drop)


def bell(t0, n=7, v=62, tr=0, step=0.30):
    """安灯的一小段旋律：八音盒 + 钢片琴；n 个音后停"""
    for s, p, d in BELL[:n]: note('mbox', p + tr, t0 + s * step * 2, t0 + s * step * 2 + 1.1, v); note('celesta', p + tr - 12, t0 + s * step * 2, t0 + s * step * 2 + 0.9, v - 12)


def tick(t0, t1, v=40, every=BEAT):
    t = t0
    while t < t1 - 1e-6: drum(76, t, v, 0.08); drum(77, t + every / 2, v - 10, 0.08); t += every


def clank(t0, t1, v=44):
    """老流水线：每拍一声闷铁（低音通鼓 + 木鱼低音），不刺耳"""
    t = grid(t0); k = 0
    while t < t1 - 1e-6: drum(41 if k % 2 == 0 else 43, t, v + (8 if k % 4 == 0 else 0), 0.1); drum(77, t + BEAT / 2, v - 16, 0.06); t += BEAT; k += 1


# 引子 · 老工厂（暗，机器一声声往前走）→ 重新开门（转亮）→ 1/5 变 1/50（推上去）→ 随便看、随便拍 → 拍不下来（停一下）→ 学得太晚 → 片名
prD = ['Dm', 'Bb', 'Gm', 'A']; prU = ['F', 'C', 'Dm', 'Bb']; prS = ['Dm', 'C', 'Bb', 'C']
note('pad', 41, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o2'), prD, 1, 38); clank(tl.T('o1'), tl.WT('o1', '一九八二年'), 40)
hit('fifth', 'o1', '每五个工人', 66, 0.3); hit('shut', 'o1', '把它关了', 84, 0.6); stab(HITS['shut'], 'Dm', 60)
drive(tl.T('o2'), tl.T('o3'), prU, 1, 38); hit('open', 'o2', '又开门了', 70, 0.35); twinkle(tl.WT('o2', '又开门了'), tl.WT('o2', '又开门了') + 1.0, 5); hit('p85', 'o2', '百分之八十五', 78, 0.4)
drive(tl.T('o3'), tl.T('o4'), prU, 2, 40); hit('fifty', 'o3', '每五十个里', 82, 0.5); twinkle(HITS['fifty'], HITS['fifty'] + 1.6, 12); hit('best', 'o3', '质量最好的', 86, 0.55); stab(HITS['best'], 'F', 72)
drive(tl.T('o4'), tl.WT('o4', '我们的厂'), prS, 2, 38); hit('inch', 'o4', '每一寸', 66, 0.3)
_t = tl.WT('o4', '每一寸') - 0.2
for i in range(7): drum(76, _t + 0.21 * i, 62, 0.05); drum(77, _t + 0.21 * i + 0.05, 48, 0.05)      # 快门
pad(tl.WT('o4', '我们的厂'), tl.T('o6'), ['Bb', 'C', 'Dm', 'A'], 38); ostinato(tl.T('o5'), tl.WT('o5', '这些东西'), ['Bb', 'C', 'Dm', 'A'], 34)
hit('nopic', 'o5', '拍不下来', 84, 0.6)
drive(tl.T('o6'), tl.T('o7'), prD, 1, 38); hit('y1', 'o6', '一年就变了样', 62, 0.3); hit('y15', 'o6', '十五年', 72, 0.4); hit('bk', 'o6', '破产保护', 80, 0.5); hit('late', 'o6', '太晚了', 74, 0.4)
drive(tl.T('o7'), TITLE - 2 * BAR, prD, 2, 40); chime((('o7', '厂房看得见'), ('o7', '机器买得到'), ('o7', '连工人')), (74, 77, 81)); hit('what', 'o7', '到底是什么', 72, 0.4)
riser(TITLE, 2); timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom')); stab(TITLE, 'F', 92)
P1 = G('p1'); ensemble(TITLE + 0.02, 0, 4, 16)

# 01 乐谱与合奏：先乱后齐，一处慢了、旁边带上来
M1 = grid(tl.WT('p1', '两支乐团') - 0.2); M2 = grid(tl.WT('p1', '演出来') - 0.1)
pad(P1, M2, ['F'], 30); ensemble(M1, 0, 8, -8, mess=0.30, n=5); fall(M2 - 0.6, 3, 34)
prP = PRT; pad(M2, G('a1'), prP, 36, bv=38); ensemble(M2, 0, 8, 2)
L2 = M2 + 2 * BAR                                    # p2 起，和声跟旋律对齐
drive(L2, tl.T('p6'), prP, 1, 36)
_q = grid(tl.WT('p2', '大家看着指挥') - 0.1); _q = L2 + round((_q - L2) / (4 * BAR)) * 4 * BAR; HITS['ens1'] = _q
for nm, tr, vv in SEC[:5]:
    if nm != 'clar': tune(_q, nm, tr, vv - 6)
_s = tl.WT('p2', '稍微慢了'); HITS['slip'] = _s; HITS['catch'] = tl.WT('p2', '马上就能')
note('clar', 74, _s, _s + 0.45, 58); note('clar', 77, _s + 0.62, _s + 1.0, 58); note('clar', 76, HITS['catch'], HITS['catch'] + 0.8, 60)
hit('prac', 'p2', '一遍一遍', 66, 0.3)
for w in ('机器，', '流程手册'): note('celesta', 81, tl.WT('p3', w), tl.WT('p3', w) + 1, 54); drum(43, tl.WT('p3', w), 60, .2)
hit('real', 'p3', '才是合奏', 82, 0.5); ensemble(grid(HITS['real']), 0, 4, 4)
hit('watch', 'p4', '没人盯着', 76, 0.45); hit('habit', 'p4', '惯例', 66, 0.3); _n = tl.WT('p4', '做上一千遍'); tick(grid(_n), grid(_n) + 5, 40, BEAT)
hit('wb', 'p5', '是文化', 76, 0.45); drive(tl.T('p6'), tl.T('p7'), prD, 1, 38); hit('w8', 'p6', '八样产品', 76, 0.45); hit('fine', 'p6', '一亿八千五百万', 84, 0.55)
drive(tl.T('p7'), G('a1') - 2 * BAR, prU, 2, 38); hit('power', 'p7', '流程优势', 84, 0.5); stab(HITS['power'], 'F', 68); hit('bad', 'p8', '一身坏习惯', 76, 0.45)
chime((('p9', '出了问题'), ('p9', '换了人'), ('p9', '有没有变成钱')), (74, 77, 81), 56, 74); riser(G('a1'), 2)

# 02 第一问：老规矩（闷）→ 绳子一拉，旋律响起、线停、修好、再走 → 剪断 → 信任一格格亮、一声吼灭掉
A1 = G('a1'); pad(A1, G('b1'), prD, 34, bv=38); chapter('a1', 'Dm')
drive(A1, tl.T('a2'), prD, 1, 38); clank(tl.T('a2'), tl.T('a3') - 0.3, 46); drive(tl.T('a2'), tl.T('a3'), prD, 1, 38); hit('never', 'a2', '永远不能停', 78, 0.45); hit('fired', 'a2', '就会被开除', 80, 0.5)
ostinato(tl.T('a3'), tl.WT('a3', '绳子一拉'), prU, 34); hit('rope', 'a3', '一根绳子', 66, 0.3); PULL = tl.WT('a3', '绳子一拉') + 0.1; HITS['pull'] = PULL; drum(76, PULL, 70, .1); bell(tl.WT('a3', '会响起') - 0.05, 7, 74)
for i in range(9): drum(77, tl.WT('a3', '组长马上') - 0.2 + i * 0.18, 44 - 2 * i, 0.05)        # 小跑
hit('stop', 'a3', '整条线就停', 80, 0.5); hit('go', 'a3', '修好再走', 66, 0.3); drive(tl.WT('a3', '修好再走'), tl.T('a5'), prU, 2, 38); ensemble(grid(tl.WT('a3', '修好再走')), 0, 4, -4)
hit('right', 'a4', '停线的权利', 62, 0.3); hit('duty', 'a4', '停线的义务', 86, 0.55); stab(HITS['duty'], 'F', 72)
drive(tl.T('a5'), tl.T('a6'), prD, 1, 38); bell(tl.WT('a5', '工人一拉') + .1, 3, 62); hit('scold', 'a5', '挨骂', 78, 0.45); _c = tl.WT('a5', '剪了'); HITS['snip'] = _c; bell(_c - 1.05, 4, 58); drum(76, _c, 86, .05); drum(77, _c + .05, 80, .05); fall(_c + .15, 4, 40); hit('bonus', 'a5', '他们的奖金', 66, 0.35)
drive(tl.T('a6'), tl.T('a8'), prU, 1, 38); hit('score', 'a6', '才是合奏', 72, 0.35); _t = tl.WT('a6', '一次一次'); twinkle(_t, _t + 1.8, 10); hit('yell', 'a6', '骂上一次', 86, 0.55); fall(HITS['yell'] + .2, 8)
hit('hot', 'a7', '举报热线', 68, 0.35); hit('hotf', 'a7', '开除了', 72, 0.4)
drive(tl.T('a8'), G('b1') - 2 * BAR, prU, 2, 38); hit('n338', 'a8', '三百三十八', 74, 0.4); chime((('a8', '换货架'), ('a8', '换商品'), ('a8', '涨工资')), (74, 77, 81)); hit('d19', 'a8', '十九天', 66, 0.3); hit('unseen', 'a8', '看不见的，学', 70, 0.35)
hit('truth', 'a9', '第一个说真话', 84, 0.55); stab(HITS['truth'], 'Bb', 68); riser(G('b1'), 2)

# 03 第二问：走了一个人，旋律还在 → 一个人带不回一支乐团 → 换指挥（旋律不变）→ 换一整排（散）→ 刚刚开始
B1 = G('b1'); pad(B1, G('c1'), PRT, 34, bv=38); chapter('b1', 'Dm'); drive(B1, tl.T('b2'), PRT, 1, 36)
_q = B1 + BAR * round((tl.WT('b1', '真正属于') - B1) / BAR); HITS['ens_b1'] = _q; ensemble(_q, 0, 8, -4, skip=('clar',))
drive(tl.T('b2'), tl.T('b3'), prD, 1, 38); hit('n16', 'b2', '十六名', 74, 0.4); twinkle(HITS['n16'], HITS['n16'] + 1.6, 16); hit('noask', 'b2', '从来没有人', 70, 0.35); _t = grid(tl.WT('b2', '他带得来') - .1); tune(_t, 'violin', 0, 60, 0, 4); HITS['solo'] = _t; hit('noband', 'b2', '带不来整支', 72, 0.4)
_b3 = B1 + 4 * BAR * round((tl.T('b3') - B1) / (4 * BAR)); drive(tl.T('b3'), tl.T('b5'), PRT, 2, 38); hit('dhr', 'b3', '丹纳赫', 66, 0.3); hit('n5', 'b4', '第五位', 78, 0.45); hit('n25', 'b4', '二十五个人', 70, 0.35)
_q = B1 + BAR * 4 * round((tl.WT('b3', '变成了自己') - B1) / (4 * BAR)); ensemble(_q, 0, 8, -10)
drive(tl.T('b5'), tl.T('b6'), PRT, 1, 38); hit('m4', 'b5', '四个月左右', 66, 0.3); hit('w3', 'b5', '三个星期', 80, 0.45); twinkle(HITS['w3'], HITS['w3'] + 1, 8)
drive(tl.T('b6'), tl.T('b7'), prD, 1, 38); hit('back', 'b6', '三四个月', 78, 0.45); fall(HITS['back'] + .2, 6); hit('stick', 'b6', '可它没有', 82, 0.5)
_q = grid(tl.WT('b7', '丹纳赫每次') - 0.1); HITS['ens_dhr'] = _q; ensemble(_q, 0, 8, 0); _q = grid(tl.WT('b7', 'Wiremold换掉') - 0.1); HITS['ens_wire'] = _q; ensemble(_q, 0, 8, -6, mess=0.34, n=5, drop=0.2)
hit('front', 'b7', '一排首席', 76, 0.45)
drive(tl.T('b8'), G('c1') - 2 * BAR, PRT, 2, 38); hit('brk', 'b8', '很难复制', 66, 0.3); hit('abel', 'b8', '接任了', 74, 0.4); hit('test', 'b8', '才刚刚开始', 80, 0.5); hit('one', 'b9', '一个人身上', 66, 0.3); hit('many', 'b9', '一群人身上', 82, 0.5); stab(HITS['many'], 'F', 66); riser(G('c1'), 2)

# 04 第三问：人民捷运（轻快→下坠）→ 十分钟（秒表推进）→ 因果链 → 47 年 → 对手学 → 说不说得清
C1 = G('c1'); pad(C1, G('g1'), prU, 34, bv=36); chapter('c1', 'Dm'); drive(C1, tl.T('c2'), prD, 1, 38); hit('save', 'c1', '比对手更省', 70, 0.35)
drive(tl.T('c2'), tl.WT('c2', '可它长得'), prU, 2, 38); drive(tl.WT('c2', '可它长得'), tl.T('c3'), prD, 2, 40); hit('buy3', 'c2', '买下三家', 74, 0.4); hit('debt', 'c2', '一身债', 80, 0.5); hit('gone', 'c2', '牌子也没了', 78, 0.5); fall(HITS['gone'] - .1, 6)
drive(tl.T('c3'), tl.WT('c3', '那时候'), prU, 1, 38); hit('sold', 'c3', '卖掉一架', 70, 0.35); hit('q', 'c3', '怎么办', 64, 0.3); drive(tl.WT('c3', '那时候'), tl.T('c4'), prU, 2, 42); hit('ten', 'c3', '十分钟', 86, 0.55); stab(HITS['ten'], 'F', 72); tick(grid(HITS['ten']), tl.WT('c3', '有时候'), 52, BEAT / 2)
chime((('c3', '搬行李的'), ('c3', '倒垃圾的'), ('c3', '补零食的')), (74, 77, 81))
drive(tl.T('c4'), tl.T('c5'), PRT, 1, 36); hit('yell2', 'c4', '对着人吼', 74, 0.4)
drive(tl.T('c5'), tl.T('c6'), prU, 2, 40)
for i, (w, n_) in enumerate((('不怕说真话', 0), ('问题就改得快', 0), ('飞机就停得短', 0), ('多飞几趟', 0), ('就低了', 0))): t = tl.WT('c5', w, nth=n_); HITS['ch%d' % i] = t; note('celesta', (74, 77, 79, 81, 86)[i], t, t + 1.2, 58); drum((41, 43, 45, 47, 48)[i], t, 74, .2)
hit('y47', 'c5', '四十七年', 86, 0.55); stab(HITS['y47'], 'F', 72); _t = tl.WT('c5', '从一九七三'); twinkle(_t, HITS['y47'], 14)
drive(tl.T('c6'), tl.T('c7'), prS, 2, 38); hit('u94', 'c6', '一九九四年', 62, 0.3); hit('ten1', 'c6', '一成的生意', 70, 0.35); hit('u96', 'c6', '还比原来', 80, 0.45); hit('u01', 'c6', '停掉了', 74, 0.45)
drive(tl.T('c7'), G('g1') - 2 * BAR, prU, 1, 38); hit('c7a', 'c7', '帮它省钱', 70, 0.35); hit('c7b', 'c7', '挡不住一身', 72, 0.4); hit('how', 'c7', '一步一步变成', 82, 0.5); riser(G('g1'), 2)

# 05 包子铺：明亮（拨弦 + 单簧管哼主旋律）→ 掀笼一惊 → 消失一个月
G1 = G('g1'); pad(G1, G('f1'), PRT, 32, bv=36); chapter('g1', 'F', 0.4); drive(G1, tl.T('g3'), PRT, 2, 36); _q = G1 + 4 * BAR * round((tl.WT('g1', '揉面') - G1) / (4 * BAR)); tune(_q, 'clar', 0, 58, 0, 16)
hit('off', 'g1', '差了一点', 72, 0.4); hit('self', 'g2', '自己抄自己', 72, 0.35)
for lid, w in (('g3', '第一问'), ('g5', '第二问'), ('g6', '第三问')): t = hit('gq_' + lid, lid, w, 74, 0.35); note('celesta', 77, t, t + 1.2, 56)
drive(tl.T('g3'), tl.T('g7'), PRT, 1, 36); hit('lid', 'g3', '皮皱了', 74, 0.45); hit('wage', 'g3', '会不会扣', 66, 0.35); hit('sold2', 'g3', '卖出去了', 74, 0.4); hit('bit', 'g4', '只皱了一点', 66, 0.3); hit('here', 'g4', '差在这里', 76, 0.45)
hit('dare', 'g5', '这盆面不行', 70, 0.35); hit('earn', 'g6', '挣回来了', 74, 0.4); drive(tl.T('g7'), G('f1') - 2 * BAR, PRT, 2, 38); hit('month', 'g7', '消失一个月', 86, 0.55); stab(HITS['month'], 'F', 70); _q = grid(tl.WT('g7', '要是味道没变')); ensemble(_q, 0, 8, -4); hit('visit', 'g8', '老板不在的那天', 82, 0.5); riser(G('f1'), 2)

# 06 也会丢：暗；新人涌进来，旋律散掉；绳子拉了，那几个音空响
F1 = G('f1'); pad(F1, G('v1'), prD, 34, bv=38); chapter('f1', 'Dm', 0.4); drive(F1, tl.T('f2'), prD, 1, 36)
_q = grid(tl.WT('f2', '一支乐团') - .1); ensemble(_q, 0, 4, 0); _t = tl.WT('f2', '来了一大批'); HITS['flood'] = _t; ensemble(grid(_t), 4, 12, -4, mess=0.36, drop=0.1); hit('scat', 'f2', '合奏先散', 78, 0.5)
drive(tl.T('f3'), tl.T('f5'), prD, 2, 38); hit('h544', 'f3', '五百四十四', 80, 0.45); twinkle(HITS['h544'] - .8, HITS['h544'] + 1.2, 16); hit('h300', 'f3', '三百家左右', 82, 0.5); fall(HITS['h300'], 8); hit('l41', 'f3', '四十一亿', 80, 0.5); hit('hh', 'f3', '都来不及', 78, 0.45)
hit('recall', 'f4', '几百万辆', 74, 0.4); hit('akio', 'f4', '超过了我们', 72, 0.4)
_t = tl.WT('f5', '有人拉了'); HITS['pull2'] = _t; bell(_t, 7, 66); bell(_t + 2.4, 7, 52); bell(_t + 4.8, 5, 40); drive(tl.WT('f5', '二零二二年'), G('v1') - 2 * BAR, prD, 1, 38); hit('c169', 'f5', '一万六千九百', 86, 0.6); fall(HITS['c169'] + .3, 8)
hit('mess', 'f6', '我们搞砸了', 84, 0.55); hit('hear', 'f6', '还要有人听', 78, 0.45); riser(G('v1'), 2)

# 07 验证清单
V1 = G('v1'); pad(V1, G('z1'), ['F', 'C', 'Bb', 'C'], 34, bv=36); drive(V1, G('z1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 36); chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v2', '第一，'), ('v3', '第二，'), ('v4', '第三，'))): t = tl.WT(l_, w); HITS['check%d' % k_] = t; note('celesta', (72, 74, 77)[k_], t, t + 1.2, 54); knock(t, 70)
for k_, w in enumerate(('长得太快', '现在还有没有')): t = tl.WT('v5', w); HITS['risk%d' % k_] = t; drum((43, 41)[k_], t, 70, 0.2)
for k_, w in enumerate(('员工走得', '主管是', '生意不好')): t = tl.WT('v6', w); note('celesta', (77, 79, 81)[k_], t, t + 1, 50)
riser(G('z1'), 2)

# 08 答案：转 D 大调；绳子一拉，全体应答；最后一句全体合奏
Z1 = G('z1'); prZ = ['D', 'A', 'Bm', 'G']; pad(Z1, END, prZ, 46); arp(Z1, END, prZ, 40, lo=62, step=BEAT / 4); drive(Z1, tl.T('z3'), prZ, 2, 38); drive(tl.T('z3'), END, prZ, 3, 40); chapter('z1', 'D', 0.5)
for w in ('四千二百万', '有的搬走', '有的拍卖'): t = tl.WT('z1', w); note('celesta', 78, t, t + 1, 54); drum(43, t, 62, .2)
_t = tl.WT('z1', '绳子一拉') + .1; HITS['pull3'] = _t; bell(_t, 7, 70, tr=-3); hit('nobuy', 'z1', '没有人买得走', 80, 0.5)
hit('see', 'z2', '看不见', 80, 0.5); hit('between', 'z2', '人和人之间', 84, 0.55); stab(HITS['between'], 'D', 68); _q = Z1 + 4 * BAR * round((HITS['between'] - Z1) / (4 * BAR)); ensemble(_q, 0, 16, -4, key=-3)
hit('does', 'z3', '每天重复', 78, 0.45); hit('moat', 'z3', '算得上护城河', 82, 0.5); stab(HITS['moat'], 'G', 66)
t_last = hit('last', 'z4', '一起练', 110, 1.0); ensemble(grid(tl.S('z4')), 0, 8, 14, key=-3); tune(grid(tl.S('z4')), 'trumpet', 0, 62, 0, 8, key=-3)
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
json.dump(HITS, open(os.path.join(WORK, 'hits.json'), 'w'), indent=1)
print('music %.1fs' % (N / SR), {k: round(v, 2) for k, v in HITS.items()})
