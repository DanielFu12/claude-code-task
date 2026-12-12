"""巴芒价值 · 片尾配乐（12 秒，D 大调，80 BPM），与 brand/outro.py 的画面逐拍对齐。
    0.00–2.25  汇聚：弦乐与人声渐强、钢片琴上行、低频气声吸入
    2.25 LAND  logo 落定：定音鼓 + 低频冲击 + 竖琴上滑
    3.75 BRAND 重拍：定音鼓滚奏落地 + 更深的低频冲击 + 铜管和弦 + 管钟
    6.00 SLOGAN 关注语：竖琴分解和弦 + 钢琴主题
   10.20–12.00 淡出
没有镲片、没有高频扫频（系列配乐规则）。
python3 brand/outro_music.py   → brand/outro_sting.wav（48 kHz 立体声，约 −16 LUFS）
"""
import os, subprocess, tempfile
import numpy as np, soundfile as sf, pretty_midi as pm
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'outro_sting.wav')
SR = 48000; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
B = 0.75; LAND, BRAND, SLOGAN, DUR = 3 * B, 5 * B, 8 * B, 12.0; FADE = DUR - 1.8
PROG = dict(piano=0, celesta=8, bells=14, strings=48, slow=49, cello=42, bass=43, timp=47, choir=52, brass=61, horn=60, harp=46)
mid = pm.PrettyMIDI(initial_tempo=80); INS = {}


def ins(n):
    if n not in INS: INS[n] = pm.Instrument(program=PROG[n], name=n); mid.instruments.append(INS[n])
    return INS[n]


def note(n, p, t0, t1, v): ins(n).notes.append(pm.Note(int(np.clip(v, 1, 127)), int(p), float(t0), float(min(t1, DUR))))
def cc(n, t, v, num=11): ins(n).control_changes.append(pm.ControlChange(num, int(np.clip(v, 0, 127)), float(t)))
def ramp(n, t0, t1, v0, v1, k=24):
    for i in range(k + 1): cc(n, t0 + (t1 - t0) * i / k, v0 + (v1 - v0) * i / k)


D_LO = [38, 45, 50, 54, 57]; D_HI = [62, 66, 69, 74]; G_D = [50, 55, 59, 62, 67]
# 汇聚
for p in D_LO + [62]: note('slow', p, 0.0, LAND + 0.2, 70)
ramp('slow', 0.0, LAND, 18, 118)
for p in (62, 66, 69): note('choir', p, 0.7, LAND + 0.1, 52)
ramp('choir', 0.7, LAND, 10, 100)
note('cello', 38, 0.0, LAND + 0.1, 70); ramp('cello', 0.0, LAND, 20, 110)
for i, p in enumerate((74, 78, 81, 86, 90)):
    t = 0.55 + i * 0.30; note('celesta', p, t, t + 1.0, 40 + 6 * i)
# 落定
note('timp', 38, LAND, LAND + 2.5, 96)
for i, p in enumerate((62, 66, 69, 74, 78, 81, 86)): note('harp', p, LAND + 0.04 * i, LAND + 1.6, 46 + 3 * i)
for p in (38, 45): note('brass', p, LAND, BRAND - 0.05, 52)
for p in D_LO: note('strings', p, LAND, DUR, 62)
for p in D_HI: note('choir', p, LAND, FADE + 1.0, 56)
# 重拍
for i in range(8): note('timp', 38, BRAND - 0.48 + i * 0.06, BRAND - 0.42 + i * 0.06, 30 + 9 * i)
note('timp', 38, BRAND, BRAND + 3.0, 118); note('timp', 45, BRAND + 0.02, BRAND + 2.0, 70)
for p in (38, 45, 50, 54, 57, 62, 66): note('brass', p, BRAND, BRAND + 2.6, 92)
for p in (50, 57, 62): note('horn', p, BRAND, SLOGAN + 0.5, 64)
note('bells', 74, BRAND + 0.02, BRAND + 4.0, 70); note('celesta', 86, BRAND + 0.05, BRAND + 1.5, 48); note('celesta', 93, BRAND + 0.30, BRAND + 1.6, 34)
note('bass', 26, BRAND, DUR, 70)
ramp('brass', BRAND + 0.6, SLOGAN, 110, 60)
# 换到 G/D 再回 D，托住关注语
for p in G_D: note('slow', p, BRAND + 2 * B, SLOGAN + 0.05, 52)
for p in D_LO: note('slow', p, SLOGAN, DUR, 54)
# 关注语
for i, p in enumerate((62, 66, 69, 74, 78)): note('harp', p, SLOGAN + i * B / 2, SLOGAN + 3.0, 56)
for p, t, d, v in ((74, 0.0, 1.5, 58), (73, 1.5, 0.75, 50), (69, 2.25, 0.75, 50), (71, 3.0, 1.5, 52), (74, 4.5, 3.0, 56)):
    note('piano', p, SLOGAN + 0.75 + t, SLOGAN + 0.75 + t + d, v)
for p in (50, 54, 57): note('piano', p, SLOGAN + 0.75, SLOGAN + 3.0, 36)
for p in (50, 55, 59): note('piano', p, SLOGAN + 3.75, SLOGAN + 6.0, 34)
for n in ('strings', 'slow', 'choir', 'bass', 'horn', 'piano', 'harp'): ramp(n, FADE - 0.3, DUR, 110, 0)

with tempfile.TemporaryDirectory() as td:
    for i in mid.instruments:
        if not any(c.number == 11 for c in i.control_changes): cc(i.name, 0, 100)
        i.control_changes.append(pm.ControlChange(91, 45, 0.0))
    mp = os.path.join(td, 'o.mid'); wp = os.path.join(td, 'o.wav'); mid.write(mp)
    subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', str(SR), '-F', wp, SF2, mp], check=True, stdout=subprocess.DEVNULL)
    y, sr = sf.read(wp, always_2d=True)
N = int(DUR * SR); y = np.pad(y, ((0, max(0, N - len(y))), (0, 0)))[:N]
lp = lambda x, f, o=4: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
rng = np.random.default_rng(3); fx = np.zeros((N, 2))


def add(t, s):
    i0 = int(t * SR); j = min(N, i0 + len(s)) - i0
    if j > 0: fx[i0:i0 + j] += s[:j] if s.ndim == 2 else s[:j, None]


def boom(t, g):
    n = int(3.0 * SR); tt = np.arange(n) / SR
    f = 30 + 38 * np.exp(-tt * 5.0); ph = 2 * np.pi * np.cumsum(f) / SR
    add(t, (np.sin(ph) + 0.2 * np.sin(2 * ph)) * np.exp(-tt * 1.5) * np.minimum(1, tt / 0.005) * 0.6 * g)


def swell(t0, t1, g, f=1500):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    w = np.cumsum(rng.standard_normal((n, 2)), 0); w -= np.stack([np.convolve(w[:, k], np.ones(400) / 400, 'same') for k in range(2)], 1)
    w = lp(w, f); w /= np.abs(w).max() + 1e-9
    add(t0, w * (tt / tt[-1])[:, None] ** 3 * 0.18 * g)


def air(t, g):
    n = int(2.4 * SR); tt = np.arange(n) / SR
    w = lp(hp(rng.standard_normal((n, 2)), 2500), 7000); w /= np.abs(w).max() + 1e-9
    add(t, w * np.exp(-tt * 2.2)[:, None] * np.minimum(1, tt / 0.01)[:, None] * 0.05 * g)


swell(0.5, LAND, 1.0); boom(LAND, 0.8)
swell(BRAND - 1.2, BRAND, 0.7, 1100); boom(BRAND, 1.1); air(BRAND, 1.0)
y = y + fx
n = int(3.0 * SR); tt = np.arange(n) / SR                      # 厅堂混响（RT60 ≈ 2.6 秒）
ir = rng.standard_normal((n, 2)) * np.exp(-tt * 6.9 / 2.6)[:, None]; ir = lp(ir, 4000); ir[:int(0.015 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(y[:, k], ir[:, k])[:N] for k in range(2)], 1)
y = hp(0.8 * y + 0.34 * wet, 28); y = lp(y, 12000, 2)
y *= np.minimum(1, np.arange(N) / (0.25 * SR))[:, None]       # 起头 0.25 秒淡入，便于与正片交叉
y *= (1 - np.clip((np.arange(N) / SR - FADE) / (DUR - FADE), 0, 1) ** 1.2)[:, None]
import pyloudnorm as pyln
m = pyln.Meter(SR); y *= 10 ** ((-16.0 - m.integrated_loudness(y[:int(FADE * SR)])) / 20)
pk = np.abs(y).max()
if pk > 0.84: y *= 0.84 / pk
sf.write(OUT, y.astype(np.float32), SR, subtype='PCM_16')
print('outro_sting.wav  %.1fs  LUFS %.1f  peak %.2f dBFS' % (N / SR, m.integrated_loudness(y[:int(FADE * SR)]), 20 * np.log10(np.abs(y).max())))
