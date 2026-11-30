"""原创配乐：按旁白时间线写 MIDI → FluidSynth(FluidR3 GM) 渲染 → 叠加合成低频冲击/气声 → 卷积混响。
80 BPM（每拍 0.75 秒），D 小调为主；飞轮段和结尾转 D 大调。
重拍（片名、"失血"、"效率"、"先拥有它的规模"、"值不值"、片尾 logo）直接取旁白里某个字的发声时刻。
没有镲片、没有高频扫频：转场只用低频轰鸣、弦乐渐强和低通过的气声。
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
mid = pm.PrettyMIDI(initial_tempo=80)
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
END = tl.SE('z2') + 0.8; HITS['logo'] = END                   # 片尾起点（成片里由 brand/outro.py 接管）
LAND = grid(END + 2.25); HITS['logo_land'] = LAND
BRAND = LAND + 2 * BEAT; HITS['brand'] = BRAND
SLOGAN = BRAND + 3 * BEAT; HITS['slogan'] = SLOGAN
FADE = TOTAL - 1.8; HITS['fade'] = FADE


def hit(name, lid, word, v=80, boom=0.0, end=False):
    t = tl.WT(lid, word, end=end); HITS[name] = t
    if v: timp(t, 38, v)
    if boom: SUBS.append((t, boom, 'boom'))
    return t


# 引子 · 航空：机场的忙碌（低弦八分 + 拨弦 + 轻鼓脉冲）；“亏了二十五亿”一沉；春秋“二十三亿”上扬；“赚不过小的”空拍
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, tl.T('o5'), 30); ramp('pad', 0.0, 2.0, 30, 100)
ostinato(tl.T('o1'), tl.T('o5'), prO, 44, step=BEAT / 2)
pulse(tl.T('o1') + BEAT, tl.T('o4'), 32)
arp(tl.T('o2'), tl.T('o4'), prO, 38, lo=62, name='pizz', step=BEAT / 2)
hit('record', 'o1', '创了新高', 66)
hit('loss3', 'o2', '二十五亿元', 0, 0.55)
hit('spring', 'o3', '二十三亿元', 78)
hit('reverse', 'o4', '赚不过小的', 0, 0.35)
# 引子 · 芯片代工：洁净室的冷光（低弦长音 + 钢片琴）；“七成以上”“四十五元”上行；英特尔“一百零三亿”一沉
pad(tl.T('o5'), tl.T('o7'), ['Dm', 'Gm', 'Dm', 'A'], 34, name='slow', bassname='cello', bv=40)
for k_, w in enumerate(('台积电', '七成以上', '四十五元')): note('celesta', (69, 72, 76)[k_], tl.WT('o5', w), tl.WT('o5', w) + 1.4, 44)
hit('tsmc', 'o5', '七成以上', 66)
hit('profit', 'o5', '四十五元', 78)
hit('intel', 'o6', '一百零三亿', 0, 0.5)
# 反差 → 问题 → 片名
for p in voicing('Bb', 50): note('slow', p, tl.T('o7'), tl.WT('o7', '这一期'), 40)
hit('contrast', 'o7', '护城河', 84, 0.5)
for p in voicing('Dm', 50): note('strings', p, tl.WT('o7', '这一期'), TITLE, 44)
timp(TITLE, 38, 108, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); SUBS.append((TITLE - 1.6, 0.5, 'swell'))
for p in voicing('Dm', 38, 3) + voicing('Dm', 62, 4): note('brass', p, TITLE, TITLE + 2.6, 74)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 46)

# 01 一碗面的账：钢片琴轻快（面馆）→ 100 碗 / 1000 碗 → 公式一记 → 三个前提三声 → “只是大”回落
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('q1'), prP, 34, name='strings', bassname='bass', bv=36)
arp(tl.T('p1'), tl.T('p4'), prP, 36, lo=74, name='celesta', step=BEAT / 2)
hit('bowl100', 'p3', '一百碗', 56)
hit('bowl1000', 'p3', '一千碗', 66)
hit('formula', 'p4', '第一性原理', 84, 0.45)
for k_, key in enumerate(('摊得薄', '比对手大', '对手追不上')):
    t = tl.WT('p6', key); HITS['prem%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 56)
hit('justbig', 'p7', '只是', 0, 0.3)

# 02 芒格与巴菲特：两位老人（圆号对答）；“想想航空业”一记；“三个前提”调和
Q1 = G('q1')
pad(Q1, G('a1'), ['Dm', 'Bb', 'Gm', 'A'], 36, name='slow', bassname='cello', bv=40)
hit('munger', 'q1', '连锁店', 60)
for c, s_, e_ in bars(tl.T('q2'), tl.T('q3'), ['Gm', 'Dm']): note('horn', root(c, 50), s_, e_, 42)
hit('airlines', 'q2', '想想航空业', 82, 0.45)
hit('reconcile', 'q3', '三个前提', 70)

# 03 前提一：摊得薄：座位一个个坐满（竖琴上行）→ 机队翻倍（低音重复）→ “密”第一次出现 → 台积电的大投入（低频）
A1 = G('a1'); prA = ['Dm', 'Gm', 'Bb', 'A']
pad(A1, G('b1'), prA, 36, name='strings', bassname='bass', bv=40)
hit('prem_a', 'a1', '摊得薄', 82, 0.4)
for i in range(8): note('harp', 50 + 3 * i, tl.WT('a2', '坐一百人') + i * BEAT / 2, tl.WT('a2', '坐一百人') + i * BEAT / 2 + 1.5, 42 + 2 * i)
ostinato(tl.T('a3'), tl.T('a3b'), prA, 36, step=BEAT / 2)
hit('fuel', 'a3', '近三成', 66)
hit('dense1', 'a3b', '够不够密', 76, 0.35)
hit('elusive', 'a4', '可望而不可及', 70)
hit('fullseat', 'a4b', '坐得满', 62)
hit('fab', 'a5', '上百亿美元', 80, 0.45)
hit('capex', 'a6', '四百零九亿', 70)

# 04 前提二：比对手大：光伏四根一样高的柱子（四声同音）→ 亏近三百亿一沉 → 沃尔玛一圈圈铺开（拨弦扩散）→ 超过西尔斯一记
B1 = G('b1'); prB = ['F', 'C', 'Dm', 'Bb']
pad(B1, G('c1'), prB, 36, name='slow', bassname='bass', bv=38)
hit('prem_b', 'b1', '比对手大', 82, 0.4)
for k_, w in enumerate(('隆基', '通威', '晶科', '天合')): note('celesta', 69, tl.WT('b2', w), tl.WT('b2', w) + 0.9, 46)
hit('solarloss', 'b3', '三百亿元', 0, 0.55)
arp(tl.T('b4'), tl.T('b6'), prB, 38, lo=62, name='pizz', step=BEAT / 2)
hit('rings', 'b4', '一圈一圈', 64)
hit('dense2', 'b5', '密', 70)
hit('overtake', 'b6', '全美第一', 86, 0.45)
hit('relative', 'b7', '比对手密', 70)

# 05 前提三：对手追不上：飞机能租（轻）→ 英特尔“还没追上”→ Costco 飞轮（竖琴循环）→ “城墙”最大一记 → 两条路
C1 = G('c1'); prC = ['Dm', 'Bb', 'Gm', 'A']
pad(C1, G('f1'), prC, 36, name='strings', bassname='cello', bv=40)
hit('prem_c', 'c1', '对手追不上', 82, 0.4)
hit('lease', 'c2', '租来的', 58)
hit('notyet', 'c3', '还没追上', 72)
hit('costco', 'c5', '百分之十一', 64)
for i in range(12): note('harp', (62, 65, 69, 74)[i % 4], tl.T('c6') + i * BEAT / 2, tl.T('c6') + i * BEAT / 2 + 1.2, 46)
hit('shared', 'c6', '规模经济分享', 78)
hit('wall', 'c7', '城墙', 90, 0.6)
hit('twoways', 'c8', '两条路', 64)

# 06 规模也会反过来伤人：三记，一记比一记低
F1 = G('f1')
pad(F1, G('g1'), ['Dm', 'C', 'Bb', 'A'], 34, name='slow', bassname='bass', bv=36)
for k_, (name, lid, w) in enumerate((('fail1', 'f2', '官僚主义'), ('fail2', 'f3', '反过来压人'), ('fail3', 'f4', '技术换代'))):
    t = hit(name, lid, w, 0); timp(t, (38, 36, 33)[k_], 80); SUBS.append((t, 0.35, 'boom'))

# 07 中国考题：稳重（圆号根音）；份额追平一沉；“能买到”一记；比亚迪“九十万辆”上扬
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('k1'), prG, 36, name='strings', bassname='bass', bv=38)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g4'), prG): note('horn', root(c, 50), s_, e_, 40)
hit('mt_q', 'g2', '会不会是规模', 64)
hit('dense3', 'g3', '那个', 60)
hit('share_eq', 'g4', '百分之四十三', 74, 0.4)
hit('buyable', 'g5', '能买到的', 82, 0.45)
hit('mt_profit', 'g6', '五十六点七亿', 64)
hit('byd', 'g7', '九十万辆', 74)
hit('byd_q', 'g9', '守得住', 70)

# 08 验证清单：三个前提三声钢片琴，风险一声低音
K1 = G('k1')
pad(K1, G('z1'), ['F', 'C', 'Bb', 'C'], 36, name='strings', bassname='bass', bv=36)
for k_, (lid, key) in enumerate((('k2', '摊得薄'), ('k2', '比对手大'), ('k3', '对手追不上'), ('k4', '规模不经济'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 52)

# 09 答案：转 D 大调；最后一句最大重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62)
hit('answer', 'z1', '不等于护城河', 84, 0.5)
t_last = hit('last', 'z2', '规模才是护城河', 108, 1.0)
for p in voicing('D', 62, 4): note('choir', p, t_last, END + 0.3, 56)
for p in voicing('D', 38, 3) + voicing('D', 62, 4): note('brass', p, t_last, t_last + 2.6, 72)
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
