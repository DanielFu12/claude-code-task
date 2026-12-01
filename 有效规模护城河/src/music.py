"""原创配乐：按旁白时间线写 MIDI → FluidSynth(FluidR3 GM) 渲染 → 叠加合成低频冲击/气声 → 卷积混响。
80 BPM（每拍 0.75 秒），D 小调为主；飞轮段和结尾转 D 大调。
重拍（片名、"合成了一家"、"停刊"、三关、片尾 logo）直接取旁白里某个字的发声时刻。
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


# 引子 · 两场价格战：低音弦乐八分音符（砸钱）→ 电梯广告：两家都疼、合成一家（一沉一合）→ 快递：价格一路往下（拨弦下行）→ 对照
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, tl.T('o7'), 30); ramp('pad', 0.0, 2.0, 30, 100)
ostinato(tl.T('o1'), tl.T('o7'), prO, 40, step=BEAT / 2)
pulse(tl.T('o2'), tl.T('o4'), 30, BEAT)
hit('xc21', 'o2', '二十一亿元', 56)
hit('fm_drop', 'o3', '十八亿七千万元', 0, 0.4)
hit('merge', 'o4', '合成了一家', 74, 0.3)
hit('jt', 'o5', '极兔速递', 56)
tp = hit('p751', 'o6', '七块五毛一', 0, 0.35)
for i in range(6): note('pizz', (74, 72, 70, 69, 67, 65)[i], tp - 1.6 + i * BEAT / 3, tp - 1.6 + i * BEAT / 3 + 0.5, 40)
hit('floor', 'o6', '价格下限', 60)
hit('contrast', 'o7', '还有七八张', 84, 0.5)
for p in voicing('Dm', 50): note('strings', p, tl.WT('o7', '这一期'), TITLE, 44)
timp(TITLE, 38, 108, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); SUBS.append((TITLE - 1.6, 0.5, 'swell'))
for p in voicing('Dm', 38, 3) + voicing('Dm', 62, 4): note('brass', p, TITLE, TITLE + 2.6, 74)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 46)

# 01 一座城，一份报纸：旧报馆（钢琴单音动机）→ 硬碰硬（大提琴固定音型）→ 停刊（一记）→ 利润起来（上行）→ 除法（钢片琴三声）
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
piano_motif(tl.T('p1'), 62, 52)
hit('bn1977', 'p1', '布法罗晚报', 56)
hit('sunday', 'p2', '周日版', 62)
hit('court', 'p2', '告上了法庭', 0, 0.3)
ostinato(tl.WT('p2', '硬碰硬'), tl.T('p3'), ['Dm', 'Bb', 'Gm', 'A'], 36, step=BEAT / 2)
hit('loss', 'p2', '年年亏损', 0, 0.4)
hit('close', 'p3', '停刊', 74, 0.4)
t19 = hit('p19', 'p3', '一千九百多万美元', 62)
hit('p34', 'p3', '三千四百多万美元', 72)
for i in range(6): note('harp', 55 + (0, 2, 5, 7, 9, 12)[i], t19 + i * BEAT / 3, t19 + i * BEAT / 3 + 1.2, 38 + 2 * i)
hit('fixed', 'p4', '固定的地方', 56)
hit('es', 'p5', '有效规模', 80, 0.4)
td = hit('divide', 'p5', '一道除法', 62)
for i in range(3): note('celesta', (81, 77, 74)[i], td + i * BEAT / 2, td + i * BEAT / 2 + 0.9, 48)
hit('mes', 'p5', '最低有效规模', 70)
hit('below', 'p6', '成本线以下', 0, 0.3)
hit('morningstar', 'p6', '五种来源之一', 60)
hit('third', 'p7', '三流报纸', 66)
for k_, key in enumerate(('只装得下一两家', '进来的钱拿不回', '市场不再长大')):
    t = tl.WT('p8', key); HITS['gate%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 56)

# 02 第一关：只装得下一两家：方块放进长条（拨弦一格一格）→ 快递：长条很长（低音长音）→ 价格一沉
A1 = G('a1'); prA = ['F', 'Dm', 'Bb', 'C']
pad(A1, G('b1'), prA, 36, name='strings', bassname='bass', bv=40)
hit('gate_a', 'a1', '只装得下一两家', 82, 0.4)
hit('only1', 'a1', '只装得下一家', 70)
hit('kd2000', 'a2', '两千亿件', 56)
hit('cr8', 'a2', '八成以上', 66)
arp(tl.T('a3'), tl.T('a4'), ['F', 'C', 'Dm', 'Bb'], 32, lo=62, name='pizz', step=BEAT / 2)
hit('down', 'a3', '一路往下走', 0, 0.35)
hit('rank', 'a4', '不是排名', 74)

# 03 第二关：进来的钱拿不回：理论（钢片琴）→ 铁路（低音弦乐行进，像车轮）→ 电梯屏（轻拨弦）→ 流血应战
B1 = G('b1'); prB = ['Dm', 'C', 'Bb', 'A']
pad(B1, G('c1'), prB, 36, name='strings', bassname='bass', bv=40)
hit('gate_b', 'b1', '进来的钱拿不回', 82, 0.4)
hit('baumol', 'b2', '可竞争市场', 66)
ostinato(tl.T('b3'), tl.T('b6'), ['Dm', 'Bb', 'F', 'C'], 38, step=BEAT / 2)
pulse(tl.T('b3'), tl.T('b5'), 28, BEAT)
hit('allin', 'b3', '一次全押', 62)
hit('two', 'b3', '联合太平洋', 56)
hit('rail', 'b4', '几千公里的铁路', 60)
hit('miles', 'b5', '十四万英里', 0, 0.35)
hit('bnsf235', 'b5', '二十三块五', 72)
arp(tl.T('b6'), tl.T('b7'), ['Dm', 'Bb', 'Gm', 'A'], 32, lo=62, name='pizz', step=BEAT / 2)
hit('xcsold', 'b6', '七十八亿元', 64)
hit('bleed', 'b7', '流血应战', 0, 0.4)

# 04 第三关：市场不再长大：人口一级一级往下（钢片琴下行）→ 机场一亿人次（圆号）→ 大兴（第二个音）→ 回答开头（弦乐上扬）
C1 = G('c1'); prC = ['Gm', 'Dm', 'Bb', 'A']
pad(C1, G('g1'), prC, 36, name='strings', bassname='bass', bv=38)
hit('gate_c', 'c1', '市场不再长大', 82, 0.4)
te = hit('erie', 'c2', '九十七万', 0, 0.3)
for i in range(5): note('celesta', (79, 77, 76, 74, 72)[i], te - 2.0 + i * BEAT / 2, te - 2.0 + i * BEAT / 2 + 0.9, 44)
hit('pek1', 'c3', '一亿人次', 66)
th = hit('daxing', 'c3', '大兴机场', 72)
note('horn', 50, th, th + 2.2, 48); note('horn', 57, th + BEAT, th + 2.6, 44)
hit('pek_loss', 'c4', '六亿三千万元', 0, 0.4)
hit('kd31', 'c5', '三成多', 66)
for p in voicing('F', 62, 4): note('slow', p, tl.T('c6'), tl.SE('c6') + 0.5, 40)
hit('answer0', 'c6', '七八张网都站得住', 80, 0.4)

# 05 中国考题：稳重（圆号根音）；体检三声；铁塔（低音长音）；“由谁说了算”一沉
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('f1'), prG, 36, name='strings', bassname='bass', bv=38)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g5'), prG): note('horn', root(c, 50), s_, e_, 40)
hit('fm', 'g1', '分众传媒', 56)
hit('half', 'g2', '一半左右', 66)
hit('q', 'g3', '打个问号', 0, 0.3)
hit('four', 'g4', '百分之四', 60)
hit('cap', 'g5', '不得高于', 0, 0.35)
hit('tower', 'g6', '中国铁塔', 56)
hit('t179', 'g6', '将近两家', 62)
hit('pass3', 'g7', '三关都过了', 74)
hit('t116', 'g8', '十一块六', 64)
hit('who', 'g8', '由谁说了算', 70, 0.3)

# 06 有效规模也会失效：两记，一记比一记低
F1 = G('f1')
pad(F1, G('k1'), ['Dm', 'C', 'Bb', 'A'], 34, name='slow', bassname='bass', bv=36)
for k_, (name, lid, w) in enumerate((('fail1', 'f2', '边界被打开'), ('fail2', 'f3', '门槛被拆低'))):
    t = hit(name, lid, w, 0); timp(t, (38, 34)[k_], 80); SUBS.append((t, 0.35, 'boom'))
hit('web', 'f2', '新闻网站', 60)
hit('free', 'f3', '几乎不要钱', 0, 0.3)
hit('toast', 'f4', '再到完蛋', 0, 0.45)
hit('sold', 'f4', '一亿四千万美元', 66)
hit('nodiv', 'f5', '不成立了', 74)

# 07 验证清单：三关三声钢片琴，风险一声低音
K1 = G('k1')
pad(K1, G('z1'), ['F', 'C', 'Bb', 'C'], 36, name='strings', bassname='bass', bv=36)
for k_, (lid, key) in enumerate((('k2', '只装得下一两家'), ('k3', '进来的钱拿不回'), ('k4', '市场不再长大'), ('k5', '风险'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 52)

# 08 答案：转 D 大调；最后一句最大重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62)
hit('answer', 'z1', '市场就这么大', 84, 0.5)
t_last = hit('last', 'z2', '才是护城河', 108, 1.0)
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
