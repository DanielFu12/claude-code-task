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


CHAPKEY = {'a1': '真实的反馈', 'b1': '再多一份', 'c1': '别人能不能绕开', 'm1': '两家', 'g1': '面包店', 'f1': '停下来', 'v1': '三个问题', 'z1': '开头的谜题'}


def twinkle(t0, t1, n, lo=74, v=46, scale=(0, 3, 5, 7, 10)):
    """灯一盏盏亮起来：钢片琴上行，间隔均匀"""
    for i in range(n):
        t = t0 + (t1 - t0) * i / max(1, n - 1); p = lo + 12 * (i // 5) + scale[i % 5]; note('celesta', min(p, 96), t, t + 0.7, v - 6 * (i % 2))


def chime(items, ps=(74, 77, 81, 86, 89), v=54, dr=66):
    """列举：每个词一声钢片琴 + 一记轻通鼓"""
    for k_, (l_, w) in enumerate(items):
        t = tl.WT(l_, w); note('celesta', ps[k_ % len(ps)], t, t + 1.2, v); drum((41, 43, 45, 47)[k_ % 4], t, dr, 0.2)


def spin(t0, t1, prog, v=46):
    """飞轮转起来：拨弦十六分音符，越转越密越响（四小节一圈）"""
    n = 0; t = t0
    while t < t1 - 0.05:
        u = (t - t0) / (t1 - t0); step = BEAT / (2 if u < 0.35 else 4); c = prog[int((t - t0) / BAR) % len(prog)]; ps = voicing(c, 62, 4) + [voicing(c, 62, 4)[0] + 12]
        note('harp', ps[(0, 1, 2, 3, 4, 3, 2, 1)[n % 8]], t, t + 0.5, v + 14 * u); t += step; n += 1


def fall(t, n=8, v=46):
    """灯灭 / 掉下来：钢片琴下行"""
    for i in range(n): note('celesta', (89, 86, 84, 81, 77, 74, 72, 69)[i % 8], t + i * 0.14, t + i * 0.14 + 0.6, v)


# 引子 · 小拖车拉着九十九部手机（低音弦缓步、钢片琴一格格点亮）→ 地图由绿变红（下沉）→ 错字改对（轻快）→ 片名最大的重拍
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, TITLE, 30); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.T('o2'), prO, 1, 36)
hit('ph99', 'o1', '九十九', 66, 0.35); twinkle(tl.WT('o1', '九十九'), tl.WT('o1', '九十九') + 1.5, 10)
drive(tl.T('o2'), tl.T('o3'), ['Dm', 'Gm', 'Bb', 'A'], 2, 38)
hit('red', 'o2', '变成了红色', 78, 0.5); fall(HITS['red'] + 0.1, 6); hit('wrong', 'o2', '看错', 72, 0.4)
drive(tl.T('o3'), tl.T('o4'), ['F', 'C', 'Dm', 'Bb'], 1, 38)
hit('typo', 'o3', '打错字', 58); hit('guess', 'o3', '猜到', 62); twinkle(tl.WT('o3', '猜到'), tl.WT('o3', '猜到') + 0.9, 6)
drive(tl.T('o4'), tl.T('o5'), ['Dm', 'Gm', 'Bb', 'A'], 2, 38)
hit('better', 'o4', '越来越准', 62, 0.3); hit('worse', 'o4', '反而错', 76, 0.45)
drive(tl.T('o5'), TITLE - 2 * BAR, ['F', 'C', 'Dm', 'Bb'], 2, 40)
hit('ai2', 'o5', 'OpenAI', 60); hit('ask', 'o5', '数据越多，AI', 76, 0.45)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom')); stab(TITLE, 'Dm', 92)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 刷题要对答案（稳步推进）→ 飞轮一段段接上、转起来（竖琴越转越密）→ 三个问题
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, tl.T('p3'), prP, 1, 36); drive(tl.T('p3'), tl.T('p5'), ['Dm', 'Bb', 'F', 'C'], 2, 38); drive(tl.T('p5'), G('a1') - 2 * BAR, prP, 2, 38)
hit('check', 'p1', '对答案', 70, 0.35); hit('wrong2', 'p2', '还是错', 66, 0.3); hit('know', 'p2', '才知道', 60)
hit('fb', 'p3', '就叫反馈', 78, 0.5); stab(HITS['fb'], 'F', 64)
hit('magic', 'p4', '魔力', 72, 0.4)
chime((('p5', '有人用'), ('p5', '留下反馈'), ('p5', '把产品改好'), ('p5', '来的人更多')), (62 + 12, 77, 81, 86)); spin(tl.WT('p5', '一圈推着'), tl.SE('p5') + 0.4, prP, 44)
hit('fly', 'p5', '数据飞轮', 84, 0.55); stab(HITS['fly'], 'Bb', 70)
hit('moat', 'p6', '才算护城河', 72, 0.4); chime((('p6', '前两个'), ('p6', '第三个')))
riser(G('a1'), 2)

# 02 第一问：短视频（轻快点按）→ 流感（弦乐转暗，越估越高）→ 答案没拿来对（下沉）→ 小拖车再出现（带一点幽默的拨弦）
A1 = G('a1'); prA = ['Dm', 'Bb', 'F', 'C']; prA2 = ['Dm', 'Gm', 'Bb', 'A']
pad(A1, G('b1'), prA, 34, name='strings', bassname='bass', bv=38)
drive(A1, tl.T('a3'), prA, 2, 38); drive(tl.T('a3'), tl.T('a6'), prA2, 2, 40); drive(tl.T('a6'), tl.T('a9'), prA2, 1, 38); drive(tl.T('a9'), G('b1') - 2 * BAR, prA, 2, 38)
chapter('a1', 'Dm')
twinkle(tl.WT('a2', '上百个回答') - 0.2, tl.WT('a2', '上百个回答') + 1.6, 14, lo=77); hit('fit', 'a2', '正好对得上', 66, 0.3)
hit('gft', 'a3', '二零零八', 60); hit('q50', 'a4', '五千万', 64, 0.3); hit('dbl', 'a4', '两倍', 80, 0.55); timp(HITS['dbl'], 34, 92)
hit('w100', 'a5', '有一百周', 78, 0.5)
hit('real', 'a6', '真的得了', 70, 0.35); hit('cal', 'a7', '不断校准', 64, 0.3); hit('never', 'a8', '却没有', 72, 0.4); fall(tl.WT('a8', '不再公开'), 7)
hit('slow', 'a9', '手机慢慢挪', 58); hit('jam', 'a9', '车堵', 68, 0.3)
for k_, w in enumerate(('汽车和', '摩托车', '小拖车')): t = tl.WT('a9', w); note('pizz', (69, 72, 65)[k_], t, t + 0.5, 60); note('pizz', (76, 79, 60)[k_], t + 0.16, t + 0.6, 54)
chime((('a10', '不是数据'), ('a10', '有没有人告诉')))
riser(G('b1'), 2)

# 03 第二问：多一份的用处越来越小（拨弦由密到疏）→ 过期、少见两个例外（亮一点）→ 法庭上的争论（低音弦对峙）
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']; prB2 = ['Gm', 'Dm', 'Bb', 'A']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, tl.T('b3'), prB, 1, 38); drive(tl.T('b3'), tl.T('b5'), prB, 2, 38); drive(tl.T('b5'), tl.T('b7'), ['F', 'C', 'Dm', 'Bb'], 2, 40); drive(tl.T('b7'), G('c1') - 2 * BAR, prB2, 2, 40)
chapter('b1', 'Dm')
hit('noone', 'b2', '几乎没什么用', 60); hit('knew', 'b2', '知道”。', 70, 0.35)
td = tl.WT('b3', '越往后'); [note('pizz', (86, 84, 81, 79, 77, 76, 75, 74)[i], td + 0.16 * i ** 1.35, td + 0.16 * i ** 1.35 + 0.4, 58 - 4 * i) for i in range(8)]
hit('dim', 'b3', '边际递减', 76, 0.45)
hit('amz', 'b4', '越来越小', 62, 0.3); hit('flat', 'b4', '基本没有', 66, 0.3)
hit('expire', 'b5', '会过期', 68, 0.35); hit('amap', 'b5', '三点七亿', 80, 0.5); stab(HITS['amap'], 'F', 62)
hit('rare', 'b6', '很少见', 64, 0.3); hit('p93', 'b6', '百分之九十三', 82, 0.55); timp(HITS['p93'], 34, 90)
hit('p29', 'b7', '百分之二点九', 80, 0.5); hit('judge', 'b8', '没有被说服', 74, 0.45)
hit('half', 'b9', '砍掉一半', 80, 0.5); chime((('b9', '变差很多'), ('b9', '几乎不变')))
riser(G('c1'), 2)

# 04 第三问：两条路 → 棋盘（落子般的拨弦）→ 一百比零（最响）→ 被绕开（下沉）
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('m1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, tl.T('c3'), prC, 2, 38); drive(tl.T('c3'), tl.T('c4'), ['Dm', 'F', 'Gm', 'A'], 2, 42); drive(tl.T('c4'), G('m1') - 2 * BAR, prC, 2, 38)
chapter('c1', 'Gm')
chime((('c1', '不用你的数据'), ('c1', '客户直接换')))
hit('ag', 'c2', '四比一', 72, 0.4)
for i, dt in enumerate((0, 0.42, 0.95, 1.3, 1.85, 2.3)): note('pizz', (62, 69, 65, 72, 67, 74)[i], tl.WT('c2', '看人类') + dt, tl.WT('c2', '看人类') + dt + 0.3, 56)
hit('zero0', 'c3', '一盘人类', 70, 0.35); spin(tl.WT('c3', '自己跟自己'), tl.WT('c3', '一百比零') - 0.2, ['Dm', 'F', 'Gm', 'A'], 42)
hit('h100', 'c3', '一百比零', 92, 0.75); timp(HITS['h100'], 34, 96); stab(HITS['h100'], 'Dm', 82)
hit('byp', 'c4', '被绕开', 72, 0.4); hit('ppl', 'c4', '真实的人', 60)
hit('sw', 'c5', '直接换一家', 66, 0.3); hit('weak', 'c5', '都会变得', 68, 0.35)
riser(G('m1'), 2)

# 05 OpenAI 和 Anthropic：三种数据一层层数过来 → 三问逐条检验（每问一记重拍）→ 你追我赶（两条旋律交替）→ 答案（收住，不判输赢）
M1 = G('m1'); prM = ['Dm', 'Bb', 'F', 'C']; prM2 = ['Dm', 'Gm', 'Bb', 'A']; prM3 = ['F', 'C', 'Bb', 'C']
pad(M1, G('g1'), prM, 34, name='strings', bassname='bass', bv=38)
drive(M1, tl.T('m2'), prM, 2, 40); drive(tl.T('m2'), tl.T('m4'), prM, 1, 38); drive(tl.T('m4'), tl.T('m6'), prM3, 2, 38)
drive(tl.T('m6'), tl.T('m7'), prM2, 2, 40); drive(tl.T('m7'), tl.T('m8'), prM, 2, 40); drive(tl.T('m8'), tl.T('m10'), prM2, 2, 40); drive(tl.T('m10'), tl.T('m12'), ['Gm', 'Dm', 'Bb', 'A'], 2, 38); drive(tl.T('m12'), G('g1') - 2 * BAR, prM, 2, 42)
chapter('m1', 'Dm')
hit('u12', 'm1', '十二亿', 72, 0.4); hit('isit', 'm1', '是不是它的护城河', 78, 0.45)
for k_, (l_, w) in enumerate((('m2', '第一种'), ('m3', '第二种'), ('m4', '第三种'))): t = tl.WT(l_, w); HITS['kind%d' % k_] = t; note('taiko', (41, 43, 45)[k_], t, t + 0.4, 80); note('celesta', (74, 77, 81)[k_], t, t + 1.2, 56); note('cello', (38, 41, 45)[k_], t, t + 0.9, 62)
hit('pass', 'm3', '当场就知道', 60); spin(tl.WT('m4', '形成一个反馈'), tl.SE('m4') + 0.3, prM3, 44); hit('fly2', 'm4', '数据飞轮', 74, 0.4)
hit('only3', 'm5', '只有第三种', 76, 0.45)
for k_, (l_, w) in enumerate((('m6', '第一问'), ('m7', '第二问'), ('m8', '第三问'))): t = tl.WT(l_, w); HITS['mq%d' % k_] = t; timp(t, 38, 78); note('celesta', (74, 77, 81)[k_], t, t + 1.4, 58); SUBS.append((t, 0.35, 'boom'))
hit('try', 'm6', '一试就知道', 60); hit('please', 'm6', '特别爱讨好', 74, 0.4); fall(tl.WT('m6', '开始撤回'), 6); hit('neq', 'm6', '不等于', 74, 0.4)
hit('u9', 'm7', '超过九亿', 72, 0.4); hit('gap25', 'm7', '不到二十五分', 74, 0.4); hit('gap200', 'm7', '两百多分', 76, 0.45); hit('lost', 'm7', '却不见了', 72, 0.4)
for k_, w in enumerate(('Anthropic的更', '小幅反超', '还是Anthropic')): t = tl.WT('m8', w); note('pizz', (69, 74, 69)[k_], t, t + 0.4, 62); note('pizz', (74, 79, 74)[k_], t + 0.15, t + 0.6, 58); drum((43, 45, 43)[k_], t, 64, 0.2)
hit('chase', 'm8', '两家的飞轮', 72, 0.4)
hit('entp', 'm9', '默认不', 66, 0.3); hit('dist', 'm10', '这叫蒸馏', 76, 0.45); hit('copy', 'm10', '直接抄走', 70, 0.35)
hit('msft', 'm11', '也加上了', 64, 0.3); hit('turn', 'm11', '转向对手', 74, 0.4)
hit('ans', 'm12', '重要原因', 72, 0.4); hit('own3', 'm12', '第三种最独特', 62); hit('nolead', 'm12', '也没有让它', 68, 0.35)
chime((('m13', '对手攒不出来'), ('m13', '也抄不走'), ('m13', '舍不得换')), (74, 77, 81), 56, 68)
hit('notyet', 'm13', '都还没有证明', 78, 0.5); hit('m_end', 'm13', '还没有让别人', 80, 0.5); stab(HITS['m_end'], 'Bb', 68)
riser(G('g1'), 2)

# 06 楼下的面包店：明亮、生活气（F 大调，拨弦）→ 小本子 → 小小的飞轮 → 对面开店
G1 = G('g1'); prG = ['F', 'C', 'Dm', 'Bb']
pad(G1, G('f1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, tl.T('g3'), prG, 1, 36); drive(tl.T('g3'), tl.T('g6'), prG, 2, 36); drive(tl.T('g6'), G('f1') - 2 * BAR, ['Dm', 'Bb', 'F', 'C'], 2, 38)
chapter('g1', 'F', 0.4)
for k_, (l_, w) in enumerate((('g1', '烤多了'), ('g1', '烤少了'))): t = tl.WT(l_, w); note('pizz', (77, 69)[k_], t, t + 0.5, 60); note('pizz', (81, 65)[k_], t + 0.14, t + 0.6, 54)
hit('miss', 'g2', '不记空手', 68, 0.35)
hit('sold', 'g3', '一卖光', 66, 0.3); chime((('g3', '几点卖光'), ('g3', '后来还有')), (77, 81)); hit('note', 'g3', '就是答案', 74, 0.4)
hit('school', 'g4', '新学校', 68, 0.35)
spin(tl.WT('g5', '烤得准'), tl.SE('g5') + 0.3, prG, 42); hit('small', 'g5', '小小的飞轮', 70, 0.35)
chime((('g6', '对面新开'), ('g6', '而客人过')), (74, 77)); hit('both', 'g6', '都走得通', 70, 0.35); hit('stop', 'g6', '却挡不住', 74, 0.4)
hit('two', 'g7', '是两回事', 76, 0.45)
riser(G('f1'), 2)

# 07 飞轮也会停：转暗，三次停转（每次一记低沉的重拍 + 下行）
F1 = G('f1'); prF = ['Dm', 'Gm', 'Bb', 'A']
pad(F1, G('v1'), prF, 34, name='strings', bassname='bass', bv=38)
drive(F1, G('v1') - 2 * BAR, prF, 2, 38)
chapter('f1', 'Dm', 0.4)
for k_, (l_, w) in enumerate((('f2', '第一种'), ('f4', '第二种'), ('f5', '第三种'))): t = tl.WT(l_, w); HITS['stop%d' % k_] = t; timp(t, 36, 78); note('taiko', 41, t, t + 0.4, 76); SUBS.append((t, 0.35, 'boom'))
hit('asku', 'f2', '同不同意', 66, 0.3); hit('b10', 'f3', '一百亿', 82, 0.55); timp(HITS['b10'], 34, 90); fall(tl.WT('f3', '水龙头却'), 6)
hit('y17', 'f4', '十七年', 78, 0.5); hit('share', 'f4', '提供给', 68, 0.35)
hit('llm', 'f5', '并没有用到', 72, 0.4); hit('reval', 'f5', '重新算', 74, 0.4)
riser(G('v1'), 2)

# 08 验证清单：level 2，三问三声 + 三个风险
V1 = G('v1'); prK = ['F', 'C', 'Bb', 'C']
pad(V1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(V1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('v1', 'F', 0.4)
for k_, lid in enumerate(('v2', 'v3', 'v4')): t = tl.T(lid); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77)[k_], t, t + 1.2, 54); drum(45, t, 64, 0.2)
for k_, w in enumerate(('数据的源头', '法院会不会', '用户会不会')): t = tl.WT('v5', w); HITS['risk%d' % k_] = t; drum((43, 41, 45)[k_], t, 66, 0.2)
riser(G('z1'), 2)

# 09 答案：转 D 大调，飞轮全亮，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 48, name='strings'); arp(Z1, END, prZ, 42, lo=62, step=BEAT / 4)
drive(Z1, tl.T('z3'), prZ, 2, 38); drive(tl.T('z3'), END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
twinkle(tl.WT('z1', '错的后面'), tl.WT('z1', '错的后面') + 1.8, 10, lo=74, scale=(0, 4, 7, 9, 12)); hit('noc', 'z2', '其实没有车', 68, 0.35)
hit('no', 'z3', '不一定', 82, 0.55); hit('qa', 'z3', '反馈才是答案', 80, 0.5); stab(HITS['qa'], 'D', 74); hit('chs', 'z3', '追不追得上', 66, 0.3)
hit('ruler', 'z4', '同一把尺子', 70, 0.35); chime((('z4', '有没有答案'), ('z4', '别人是不是')), (74, 78))
chime((('z5', '更好的产品'), ('z5', '绕不开你')), (78, 81), 58, 70)
t_last = hit('last', 'z5', '才是护城河', 110, 1.0)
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
