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
TITLE = tl.SE('o6') + 0.55; HITS['title'] = TITLE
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


# 引子 · 两场追赶：赛跑的固定音型（低音弦乐八分音符）→ 液晶追上（上扬）→ 3 纳米：三星先冲线 → 份额一沉 → 对照
prO = ['Dm', 'Bb', 'F', 'C']
note('pad', 38, 0.0, tl.T('o6'), 30); ramp('pad', 0.0, 2.0, 30, 100)
ostinato(tl.T('o1'), tl.T('o6'), prO, 40, step=BEAT / 2)
pulse(tl.T('o2'), tl.T('o4'), 30, BEAT)
hit('lcd30', 'o2', '三十年', 56)
hit('caught', 'o2', '追了上来', 70, 0.3)
hit('sdc_exit', 'o3', '最后一条液晶产线', 0, 0.35)
hit('lgd_sell', 'o3', 'TCL华星', 56)
hit('eighty', 'o3', '大约八成', 74)
arp(tl.T('o4'), tl.T('o5'), ['Dm', 'Bb', 'Gm', 'A'], 36, lo=62, name='pizz', step=BEAT / 2)
hit('euv', 'o4', '一亿多欧元', 56)
hit('first3', 'o4', '早了半年', 66)
hit('share', 'o5', '七成多', 76)
hit('samsung6', 'o5', '不到百分之六', 0, 0.4)
hit('apology', 'o5', '公开道歉', 0, 0.3)
for p in voicing('Bb', 50): note('slow', p, tl.T('o6'), tl.WT('o6', '这一期'), 40)
hit('contrast', 'o6', '怎么也追不上', 84, 0.5)
for p in voicing('Dm', 50): note('strings', p, tl.WT('o6', '这一期'), TITLE, 44)
timp(TITLE, 38, 108, roll=0.6); SUBS.append((TITLE, 1.0, 'boom')); SUBS.append((TITLE - 1.6, 0.5, 'swell'))
for p in voicing('Dm', 38, 3) + voicing('Dm', 62, 4): note('brass', p, TITLE, TITLE + 2.6, 74)
for p in voicing('Dm', 50, 4): note('slow', p, TITLE, G('p1'), 46)

# 01 一只浴缸：曲线一级一级往下（钢片琴下行）→ 自由轮（拨弦越来越快）→ 浴缸（竖琴注水）→ 公式两项 → 三关三声
P1 = G('p1'); prP = ['F', 'C', 'Dm', 'Bb']
pad(P1, G('a1'), prP, 34, name='strings', bassname='bass', bv=36)
tw = hit('wright', 'p1', '降掉一截', 62)
for i in range(6): note('celesta', (81, 79, 77, 76, 74, 72)[i], tw + i * BEAT / 2, tw + i * BEAT / 2 + 0.9, 46)
hit('twenty', 'p1', '两成左右', 0)
hit('liberty', 'p2', '两千七百多艘', 56)
t200 = hit('l200', 'p2', '两百多天', 0); t40 = hit('l40', 'p2', '四十天左右', 72)
for (s_, e_, st) in ((t200, t40, BEAT / 2), (t40, tl.T('p3'), BEAT / 4)):
    arp(s_, e_, prP, 30, lo=62, name='pizz', step=st)
hit('curve', 'p3', '学习曲线', 66)
ttub = hit('tub', 'p4', '浴缸里的水', 70)
for i in range(8): note('harp', 55 + (0, 2, 5, 7, 9, 12, 14, 17)[i], ttub + i * BEAT / 3, ttub + i * BEAT / 3 + 1.2, 38 + 2 * i)
hit('splash', 'p4', '溅出去的越多', 0, 0.3)
hit('tcd', 'p4', '时间压缩不经济', 82, 0.45)
hit('baby', 'p5', '一个孩子', 66)
hit('formula', 'p6', '两种', 0)
hit('buy', 'p6', '钱买得到的', 52); hit('earn', 'p6', '一年一年攒的', 60)
hit('only', 'p6', '后面这一种', 74)
hit('samsung_gap', 'p7', '全在后一种', 72)
hit('not_history', 'p8', '不等于时间壁垒', 78, 0.4)
for k_, key in enumerate(('经验真值钱', '经验带不走', '对手追不上')):
    t = tl.WT('p8', key); HITS['gate%d' % k_] = t; note('celesta', (74, 77, 81)[k_], t, t + 1.4, 56)

# 02 第一关：经验真值钱：良率（拨弦一颗颗点亮）→ 毛利率 → 张忠谋 → 液晶一沉 → “换不来钱”
A1 = G('a1'); prA = ['F', 'Dm', 'Bb', 'C']
pad(A1, G('b1'), prA, 36, name='strings', bassname='bass', bv=40)
hit('gate_a', 'a1', '经验真值钱', 82, 0.4)
hit('yield', 'a1', '良率', 60)
arp(tl.T('a2'), tl.T('a3'), ['F', 'C', 'Dm', 'Bb'], 34, lo=62, name='pizz', step=BEAT / 2)
hit('double', 'a2', '两倍', 70)
hit('qualcomm', 'a3', '台积电生产', 56)
hit('gm', 'a3', '百分之五十九点九', 74)
hit('chang', 'a4', '张忠谋', 56)
hit('yield30', 'a4', '两三成', 70)
hit('pricing', 'a4', '用到了定价上', 0)
hit('lcd_back', 'a5', '液晶屏', 0, 0.3)
hit('equip', 'a5', '跟着设备一起买来的', 66)
hit('sdc_share', 'a6', '百分之二左右', 0, 0.45)
hit('no_money', 'a6', '就换不来钱', 74)

# 03 第二关：经验带不走：供应链（竖琴汇聚）→ 拆不出 → 学习是本地的 → 八个人走了（一沉）→ 一大桶
B1 = G('b1'); prB = ['Dm', 'Gm', 'Bb', 'A']
pad(B1, G('c1'), prB, 36, name='slow', bassname='bass', bv=38)
hit('gate_b', 'b1', '经验带不走', 82, 0.4)
hit('twenty_y', 'b2', '走了二十年', 66)
tz = hit('zeiss', 'b2', '德国蔡司', 56)
for i in range(6): note('harp', 62 + (0, 3, 5, 7, 10, 12)[i], tz + i * BEAT / 2, tz + i * BEAT / 2 + 1.2, 42 + 2 * i)
hit('cant_strip', 'b3', '拆不出那二十年', 74)
hit('arizona', 'b4', '投产推迟了', 0, 0.3)
hit('local', 'b5', '学习是本地的', 80, 0.4)
hit('eight', 'b6', '一起辞职', 0, 0.35)
hit('fairchild', 'b6', '仙童半导体', 66)
hit('sold60', 'b7', '被卖掉了', 0, 0.3)
hit('intel_amd', 'b7', '仙童走出来的', 64)
hit('bucket', 'b7', '一大桶', 70)

# 04 第三关：对手追不上：发动机（低音持续）→ 一张订单都没有 → 载客 → 三菱一沉 → 英特尔停下 → 追上来
C1 = G('c1'); prC = ['Dm', 'Bb', 'Gm', 'A']
pad(C1, G('g1'), prC, 36, name='strings', bassname='cello', bv=40)
hit('gate_c', 'c1', '对手追不上', 82, 0.4)
hit('cfm74', 'c2', '第一次试车', 56)
hit('noorder', 'c2', '一张订单都没有', 0, 0.3)
hit('twoweeks', 'c2', '两个星期', 0)
hit('cfm82', 'c2', '第一次载客飞行', 72)
hit('forty', 'c3', '四十多年', 66)
ostinato(tl.T('c4'), tl.T('c5'), prC, 34, step=BEAT / 2)
hit('msj', 'c4', '支线客机', 56)
hit('six', 'c4', '推迟了六次', 0, 0.3)
hit('trillion', 'c4', '一万亿日元', 0, 0.5)
hit('lesson', 'c4', '理解不足', 66)
hit('intel10', 'c5', '一拖再拖', 0, 0.3)
hit('tsmc7', 'c5', '就已经量产', 72)
hit('catchup', 'c6', '追赶者就追上来了', 80, 0.4)

# 05 中国考题：稳重（圆号根音）；电池曲线下行；老窖四百五十年（低音长音）；需求一沉
G1 = G('g1'); prG = ['Dm', 'Gm', 'Bb', 'A']
pad(G1, G('f1'), prG, 36, name='strings', bassname='bass', bv=38)
for c, s_, e_ in bars(tl.T('g2'), tl.T('g4'), prG): note('horn', root(c, 50), s_, e_, 40)
hit('catl', 'g2', '宁德时代', 56)
hit('b93', 'g2', '百分之九十三', 70)
hit('catl_gm', 'g3', '百分之二十六', 64)
hit('forty_pct', 'g3', '将近四成', 66)
hit('catl_q', 'g4', '打个问号', 0, 0.3)
hit('jiao', 'g5', '泸州老窖', 56)
hit('y450', 'g5', '四百五十多年', 70)
hit('cant_buy', 'g6', '钱压不缩的时间', 66)
hit('jgm', 'g6', '百分之八十六点六', 64)
hit('jdown', 'g7', '百分之十七点五', 0, 0.45)
hit('demand', 'g7', '挡不住需求的变化', 76)

# 06 时间壁垒也会失效：两记，一记比一记低
F1 = G('f1')
pad(F1, G('k1'), ['Dm', 'C', 'Bb', 'A'], 34, name='slow', bassname='bass', bv=36)
for k_, (name, lid, w) in enumerate((('fail1', 'f2', '路换了'), ('fail2', 'f4', '经验断了'))):
    t = hit(name, lid, w, 0); timp(t, (38, 34)[k_], 80); SUBS.append((t, 0.35, 'boom'))
hit('nev', 'f3', '百分之五十三点九', 60)
hit('jv', 'f3', '百分之八点二', 0, 0.3)
hit('vog', 'f4', '三百五十亿美元', 0, 0.45)
hit('leak', 'f5', '漏光', 0, 0.3)

# 07 验证清单：三关三声钢片琴，风险一声低音
K1 = G('k1')
pad(K1, G('z1'), ['F', 'C', 'Bb', 'C'], 36, name='strings', bassname='bass', bv=36)
for k_, (lid, key) in enumerate((('k2', '经验真值钱'), ('k3', '经验带不走'), ('k4', '对手追不上'), ('k5', '最后看风险'))):
    t = tl.WT(lid, key); HITS['check%d' % k_] = t; note('celesta', (74, 76, 77, 65)[k_], t, t + 1.2, 52)

# 08 答案：转 D 大调；最后一句最大重拍
Z1 = G('z1'); prZ = ['D', 'Bm', 'G', 'A']
pad(Z1, END, prZ, 50, name='strings'); arp(Z1, END, prZ, 44, lo=62)
hit('answer', 'z1', '买不来时间', 84, 0.5)
t_last = hit('last', 'z2', '时间才是护城河', 108, 1.0)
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
