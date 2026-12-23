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


CHAPKEY = {'a1': '会碰到', 'b1': '第二个问题', 'c1': '第三个问题', 'g1': '你家楼下', 'f1': '保质期', 'v1': '我们的模式', 'z1': '开头'}


def knock(t, v=88, n=1, gap=0.16):
    """积木落桌 / 碰撞：木鱼两声 + 一点低音（和三维镜头里落点对齐）"""
    for i in range(n): drum(76, t + i * gap, v - 8 * i, 0.1); drum(77, t + i * gap + 0.05, v - 18 - 8 * i, 0.1); drum(41, t + i * gap, 40, 0.15)


def slide(t, d=1.2, v=52):
    """抽积木：低音弦上滑一小段 + 几声轻木响"""
    for i in range(6): note('cello', 45 + i, t + d * i / 6, t + d * (i + 1.2) / 6, v - 14 + 4 * i)
    for i in range(3): drum(77, t + d * (0.2 + 0.3 * i), 34 + 8 * i, 0.1)


def wobble(t, d=2.0, v=46):
    """塔晃：两个相邻音来回"""
    n = int(d / 0.24)
    for i in range(n): note('pizz', (57, 58)[i % 2], t + i * 0.24, t + i * 0.24 + 0.3, v * (1 - 0.7 * i / n)); drum(77, t + i * 0.24, 36 * (1 - 0.8 * i / n), 0.08)


def crash(t):
    rr = np.random.default_rng(5)
    for i in range(26): u = rr.random() ** 1.6 * 1.3; drum(int(rr.choice([76, 77, 41, 43])), t + u, 92 * (1 - 0.6 * u / 1.3), 0.1)
    SUBS.append((t, 0.8, 'boom'))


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


# 引子 · 周末租碟（怀旧、轻快的拨弦）→ 滞纳金（一沉）→ 网飞 → 5000 万没买（停一下）→ Instagram 八个月追上（推进）→ 片名最大的重拍
prO = ['F', 'C', 'Dm', 'Bb']; prO2 = ['Dm', 'Bb', 'F', 'C']; prT = ['Dm', 'Gm', 'Bb', 'A']
note('pad', 41, 0.0, TITLE, 28); ramp('pad', 0.0, 2.0, 30, 100)
drive(tl.T('o1'), tl.WT('o1', '可它有一条'), prO, 1, 36); drive(tl.WT('o1', '可它有一条'), tl.T('o2'), prT, 1, 38)
hit('n9000', 'o1', '九千多家', 66, 0.35); hit('late', 'o1', '滞纳金', 78, 0.5)
drive(tl.T('o2'), tl.T('o3'), prO2, 2, 38)
hit('mail', 'o2', '影碟寄到家', 58); chime((('o2', '影碟寄到家'), ('o2', '每月交一笔'), ('o2', '没有滞纳金')), (74, 77, 81)); hit('m50', 'o2', '五千万', 76, 0.45); hit('nobuy', 'o2', '没有买', 72, 0.45)
drive(tl.T('o3'), tl.T('o4'), prT, 1, 38)
hit('bk', 'o3', '破产保护', 78, 0.5); hit('m325', 'o3', '三亿两千五百万', 84, 0.55); stab(HITS['m325'], 'F', 66)
drive(tl.T('o4'), tl.T('o6'), ['Dm', 'C', 'Bb', 'C'], 2, 40)
hit('m5', 'o4', '五亿', 66, 0.3); twinkle(tl.WT('o4', '快拍'), tl.WT('o4', '快拍') + 1.2, 8); hit('credit', 'o4', '功劳都该', 64, 0.3)
hit('m2', 'o5', '两亿', 82, 0.5); stab(HITS['m2'], 'Dm', 66)
drive(tl.T('o6'), TITLE - 2 * BAR, prT, 2, 40)
hit('v8', 'o6', '八个月', 62, 0.3); hit('v10', 'o6', '十年后', 70, 0.4); hit('fight', 'o6', '真的反击过', 66, 0.35)
riser(TITLE, 2)
timp(TITLE, 38, 112, roll=0.6); SUBS.append((TITLE, 1.1, 'boom')); stab(TITLE, 'Dm', 92); slide(TITLE + 0.4, 1.5); wobble(TITLE + 1.7, 1.4, 50)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 48)

# 01 积木塔（稳步推进，积木落桌的木响；抽走、塔晃）
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
drive(P1, tl.T('p3'), prP, 1, 36); drive(tl.T('p3'), tl.T('p5'), prO2, 2, 38); drive(tl.T('p5'), tl.T('p7'), prP, 1, 38); drive(tl.T('p7'), G('a1') - 2 * BAR, prP, 2, 38)
hit('half', 'p1', '学不学得会', 70, 0.35); chime((('p2', '网上租碟'), ('p2', '取消了滞纳金')), (74, 77)); hit('both', 'p2', '它都学了', 66, 0.3)
hit('hurt', 'p3', '会不会受伤', 80, 0.5); stab(HITS['hurt'], 'Bb', 62)
for w in ('放上一块', '就多一块'): knock(tl.WT('p4', w) + 0.32)
for w in ('少收一笔', '少来一批'): slide(tl.WT('p4', w), 1.2)
hit('shake', 'p4', '老塔先晃', 78, 0.5); wobble(HITS['shake'], 2.2)
hit('name', 'p5', '反向定位', 86, 0.55); stab(HITS['name'], 'F', 70); hit('moat', 'p5', '护城河', 66, 0.3)
hit('geico', 'p6', 'GEICO', 58); hit('ingr', 'p6', '根本不可能', 70, 0.4)
hit('two1', 'p7', '第一，', 62); hit('two2', 'p7', '第二，', 66, 0.3)
chime((('p8', '会碰到'), ('p8', '丢不丢'), ('p8', '谁会站')), (74, 77, 81), 56, 74); slide(tl.WT('p8', '丢不丢'), 1.1)
riser(G('a1'), 2)

# 02 第一问：塔顶加一块（轻快）→ 百视达塔底（转暗）→ 两座塔
A1 = G('a1'); prA = ['F', 'C', 'Dm', 'Bb']; prA2 = ['Dm', 'Gm', 'Bb', 'A']
pad(A1, G('b1'), prA2, 34, name='strings', bassname='bass', bv=38)
drive(A1, tl.T('a3'), prA, 2, 38); drive(tl.T('a3'), tl.T('a5'), prA2, 2, 40); drive(tl.T('a5'), tl.T('a6'), prA2, 1, 38); drive(tl.T('a6'), G('b1') - 2 * BAR, prA2, 2, 38)
chapter('a1', 'Dm')
twinkle(tl.WT('a2', '小圆圈') - 0.5, tl.WT('a2', '小圆圈') + 0.6, 7, lo=77); knock(tl.WT('a2', '又加了一块') + 0.25, 92, 2)
hit('p16', 'a3', '百分之十六', 82, 0.5); timp(HITS['p16'], 34, 88)
slide(tl.WT('a4', '光是取消'), 1.5); wobble(tl.WT('a4', '光是取消') + 1.2, 1.8); hit('m25', 'a4', '两亿五千万', 84, 0.55)
hit('s5800', 'a5', '五千八百', 72, 0.4); hit('rent', 'a5', '房租却', 66, 0.3)
hit('base2', 'a6', '都在塔底', 70, 0.4); knock(tl.WT('a6', '塔顶加一块') + 0.4, 92, 2); slide(tl.WT('a6', '塔底抽一块'), 1.0); wobble(tl.WT('a6', '塔底抽一块') + 0.9, 1.4)
riser(G('b1'), 2)

# 03 第二问：老牌不跟 → 抽掉塔底就塌 → 360 抽了、人来了（推上去）→ 一年一年等（木响一层层）→ 管得好才输（收住）
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']; prB2 = ['F', 'C', 'Dm', 'Bb']
pad(B1, G('c1'), prB, 34, name='strings', bassname='bass', bv=38)
drive(B1, tl.T('b3'), prB, 2, 38); drive(tl.T('b3'), tl.T('b5'), prB, 1, 38); drive(tl.T('b5'), tl.T('b7'), ['Gm', 'Dm', 'Bb', 'A'], 2, 40); drive(tl.T('b7'), tl.T('b8'), prB2, 2, 42); drive(tl.T('b8'), tl.T('b10'), prB, 1, 38); drive(tl.T('b10'), tl.T('b11'), prB, 2, 40); drive(tl.T('b11'), G('c1') - 2 * BAR, ['Gm', 'Dm', 'Bb', 'A'], 1, 38)
chapter('b1', 'Dm')
hit('free', 'b2', '永久免费', 76, 0.45); chime((('b3', '瑞星'), ('b3', '金山'), ('b3', '江民当时')), (77, 74, 70), 52, 70)
slide(tl.WT('b4', '免费，就') + 0.1, 1.1); crash(tl.WT('b4', '免费，就') + 1.75); HITS['crash'] = tl.WT('b4', '免费，就') + 1.75
hit('p50', 'b5', '一半', 80, 0.5); hit('drop', 'b6', '不到四百万', 80, 0.5); fall(tl.WT('b6', '掉到了'), 7)
hit('ppl', 'b7', '是人', 74, 0.4); hit('m248', 'b7', '两亿四千八百万', 86, 0.55); stab(HITS['m248'], 'F', 72); hit('up8', 'b7', '将近八成', 78, 0.45); twinkle(tl.WT('b7', '将近八成') - 0.9, tl.WT('b7', '将近八成') + 0.2, 8)
chime((('b8', '金山'), ('b8', '瑞星')), (74, 77)); hit('y28', 'b8', '两年零八个月', 78, 0.45)
slide(tl.WT('b9', '抽掉一块'), 0.8); knock(tl.WT('b9', '有广告') + 0.7, 90, 2); hit('what', 'b9', '拿什么', 70, 0.4)
_q, _e = tl.WT('b10', '所以每一年'), tl.WT('b10', '新来的已经') + 0.5
for k_ in range(9): knock((tl.T('b10') + 0.6) if k_ == 0 else _q + (_e - _q) * (k_ - 1) / 7.6 + 0.32, 78 + k_, 1)
hit('grown', 'b10', '已经长大', 72, 0.4)
hit('why', 'b11', '管得好才输', 82, 0.5); hit('lost', 'b11', '最后却输', 74, 0.45)
riser(G('c1'), 2)

# 04 第三问：公司里的人 → 百视达反击（最激烈）→ 自己也疼 → 离开、下滑 → 好事达、芒格（沉思）
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']; prC2 = ['Dm', 'F', 'Gm', 'A']
pad(C1, G('g1'), prC, 34, name='strings', bassname='bass', bv=38)
drive(C1, tl.T('c3'), prC, 2, 38); drive(tl.T('c3'), tl.T('c5'), prC2, 3, 40); drive(tl.T('c5'), tl.T('c7'), prC, 2, 38); drive(tl.T('c7'), tl.T('c8'), prC, 1, 36); drive(tl.T('c8'), tl.T('c9'), prP, 2, 36); drive(tl.T('c9'), G('g1') - 2 * BAR, prC, 1, 38)
chapter('c1', 'Gm')
_q = tl.WT('c1', '不是一个人') - 0.9
for i in (0, 1, 2, 3, 4): knock(_q + 0.22 * i + 0.3, 66)
hit('h550', 'c2', '五百五十', 80, 0.5); hit('noctl', 'c2', '说了不算', 72, 0.4)
hit('punch', 'c3', '狠的', 70, 0.35); hit('weap', 'c3', '没有的武器', 84, 0.55); stab(HITS['weap'], 'Dm', 74)
hit('n55', 'c4', '五万五千', 76, 0.45); hit('m36', 'c4', '三百六十万', 84, 0.5); stab(HITS['m36'], 'F', 68)
hit('self', 'c5', '自己也疼', 72, 0.4); hit('l137', 'c5', '一千三百七十万', 78, 0.5); hit('leave', 'c5', '离开了公司', 76, 0.45); fall(tl.WT('c5', '离开了公司') + 0.2, 6)
hit('c310', 'c6', '三百一十万', 74, 0.4); fall(tl.WT('c6', '掉到三百'), 5); hit('debt', 'c7', '十亿', 68, 0.35); hit('dunno', 'c7', '也不知道', 66, 0.35)
hit('all99', 'c8', '一九九九', 60); hit('c2p', 'c8', '百分之二', 74, 0.4); hit('c10p', 'c8', '百分之十以上', 78, 0.4)
hit('munger', 'c9', '该想激励', 78, 0.45); slide(tl.WT('c10', '谁的收入'), 1.0); knock(tl.WT('c10', '这个人') + 0.5, 84)
riser(G('g1'), 2)

# 05 楼下的快剪店：明亮、生活气（F 大调，拨弦）→ 三问 → 一排小塔 → 收获
G1 = G('g1'); prG = ['F', 'C', 'Dm', 'Bb']
pad(G1, G('f1'), prG, 34, name='strings', bassname='bass', bv=36)
drive(G1, tl.T('g3'), prG, 2, 36); drive(tl.T('g3'), tl.T('g6'), prG, 1, 36); drive(tl.T('g6'), G('f1') - 2 * BAR, prG, 2, 38)
chapter('g1', 'F', 0.4)
for k_, w in enumerate(('十块', '十五块', '十来分钟')): t = tl.WT('g1', w); note('pizz', (77, 72, 69)[k_], t, t + 0.5, 60); note('pizz', (81, 76, 74)[k_], t + 0.14, t + 0.6, 54)
chime((('g1', '不洗头'), ('g1', '不办卡'), ('g1', '不推销')), (77, 79, 81)); hit('sure', 'g2', '当然会', 68, 0.3)
for lid, w in (('g3', '第一问'), ('g4', '第二问'), ('g5', '第三问')): t = hit('gq_' + lid, lid, w, 74, 0.35); note('celesta', 77, t, t + 1.2, 56)
hit('gbase', 'g3', '才是塔底', 74, 0.4); slide(tl.WT('g3', '不办卡'), 1.0); hit('x45', 'g4', '四五个人', 74, 0.4); hit('same', 'g4', '自己的客人', 70, 0.35); hit('card68', 'g5', '凭什么', 72, 0.35)
knock(tl.WT('g6', '小店只要') + 0.45, 92, 2); hit('ache', 'g6', '会心疼', 82, 0.5); stab(HITS['ache'], 'F', 66)
for k_ in range(2): knock(tl.WT('g7', '隔壁新来的') + 0.55 + 0.16 * k_, 80)
_w = tl.WT('g7', '全国的快剪')
for i in range(2, 9): knock(_w + 0.32 * (i - 2) + 0.36, 70, 2, 0.14)
hit('g32', 'g7', '三万两千', 78, 0.45); hit('take', 'g8', '很多客人讨厌', 82, 0.5); stab(HITS['take'], 'Bb', 66)
riser(G('f1'), 2)

# 06 也会过期：转暗，三次；网飞自己抽掉最早那块（从阴影走出来）
F1 = G('f1'); prF = ['Dm', 'Gm', 'Bb', 'A']
pad(F1, G('v1'), prF, 34, name='strings', bassname='bass', bv=38)
drive(F1, tl.T('f5'), prF, 2, 38); drive(tl.T('f5'), tl.T('f8'), prF, 1, 38); drive(tl.T('f8'), G('v1') - 2 * BAR, ['F', 'C', 'Bb', 'C'], 2, 42)
chapter('f1', 'Dm', 0.4)
for k_, (l_, w) in enumerate((('f2', '第一种'), ('f4', '第二种'), ('f5', '第三种'))): t = tl.WT(l_, w); HITS['stop%d' % k_] = t; timp(t, 36, 78); note('taiko', 41, t, t + 0.4, 76); SUBS.append((t, 0.35, 'boom'))
hit('d495', 'f2', '四点九五', 70, 0.35); hit('p4', 'f3', '百分之四', 74, 0.4); hit('zero', 'f3', '降到零', 84, 0.55); slide(HITS['zero'] - 0.1, 0.8)
for w in ('更低的成本', '更好的口碑', '舍不得走'): knock(tl.WT('f4', w) + 0.4, 88, 2)
hit('seat', 'f5', '位子上', 66, 0.35); hit('afraid', 'f6', '害怕伤到', 76, 0.45)
hit('u80', 'f7', '八十万', 76, 0.4); hit('p35', 'f7', '百分之三十五', 82, 0.55); fall(tl.WT('f7', '跌了百分之') + 0.2, 7)
hit('lastd', 'f8', '最后一张', 74, 0.4); slide(tl.WT('f8', '抽掉了') - 0.3, 1.5); hit('done', 'f8', '做到底了', 82, 0.5); stab(HITS['done'], 'F', 70); hit('m325b', 'f8', '三亿两千五百万', 72, 0.35)
riser(G('v1'), 2)

# 07 验证清单
V1 = G('v1'); prK = ['F', 'C', 'Bb', 'C']
pad(V1, G('z1'), prK, 34, name='strings', bassname='bass', bv=36)
drive(V1, G('z1') - 2 * BAR, prK, 2, 36)
chapter('v1', 'F', 0.4)
for k_, (l_, w) in enumerate((('v2', '客户是不是'), ('v3', '第一，'), ('v4', '第二，'), ('v5', '第三，'))): t = tl.WT(l_, w); HITS['check%d' % k_] = t; note('celesta', (72, 74, 76, 77)[k_], t, t + 1.2, 54); knock(t, 70)
for k_, w in enumerate(('大公司舍不得', '做法相同', '这家新公司')): t = tl.WT('v6', w); HITS['risk%d' % k_] = t; drum((43, 41, 45)[k_], t, 66, 0.2)
riser(G('z1'), 2)

# 08 答案：转 D 大调，level 3 推到最高点；最后一句最大的重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 48, name='strings'); arp(Z1, END, prZ, 42, lo=62, step=BEAT / 4)
drive(Z1, tl.T('z3'), prZ, 2, 38); drive(tl.T('z3'), END, prZ, 3, 40)
chapter('z1', 'D', 0.5)
knock(tl.WT('z1', '塔顶加一块') + 0.4, 92, 2); slide(tl.WT('z1', '塔底抽一块'), 1.0); wobble(tl.WT('z1', '塔就晃'), 1.2); knock(tl.WT('z1', '塔里的人') + 0.7, 80)
hit('see', 'z2', '无法反击', 82, 0.5); hit('zbase', 'z2', '塔底', 80, 0.5); stab(HITS['zbase'], 'G', 66); slide(tl.WT('z2', '要先抽'), 1.1)
hit('price', 'z3', '付出什么代价', 80, 0.5); stab(HITS['price'], 'A', 70)
t_last = hit('last', 'z4', '那份心疼', 110, 1.0)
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
