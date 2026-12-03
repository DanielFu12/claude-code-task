"""原创配乐 + 巴菲特原声混音。G 大调，76 BPM，51 小节（约 163 秒）。比上一集更温暖、更从容。

结构：
  1–2   片名：第 1 小节吊镲与定音鼓落拍（没有冷开场）
  3–46  十条智慧：钢琴八分音符持续音型（G–D/F#–Em–C，五小节的一条加 D），每条开头一记定音鼓；
        原声出现时音乐自动压低（ducking）
  47–50 结尾原声：C–G/B–Am–Dsus 收束
  51    G 大调终止和弦
用法：python3 src/music.py <work 目录> <钢琴 sf2> <GM sf2>
"""
import sys, os, json, subprocess
import numpy as np, pretty_midi, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
from timeline import BPM, BEAT, BAR, DURATION, END_BAR, SECTIONS, VOICE_AT

WORK, PIANO_SF2, GM_SF2 = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 48000
rng = np.random.default_rng(1942)

# 和弦：(低音, 分解和弦用的音)
G = (43, [50, 55, 59, 62]); D_F = (42, [50, 54, 57, 62]); EM = (40, [52, 55, 59, 64]); C = (36, [48, 52, 55, 60])
D = (38, [50, 54, 57, 62]); DSUS = (38, [50, 55, 57, 62]); AM = (45, [52, 57, 60, 64]); G_B = (35, [50, 55, 59, 62])

OPEN_END = 0                                   # 没有冷开场，第 1 小节就是片名
TITLE_A, TITLE_B = [(a, b) for n, a, b in SECTIONS if n == 'title'][0]
CLOSE_A = [a for n, a, b in SECTIONS if n == 'close'][0]
CASES = [s for s in SECTIONS if s[0] not in ('open', 'title', 'close', 'end')]
CHORDS = {TITLE_A: G, TITLE_B: D}
CASE_START = {}
for k, (name, a, b) in enumerate(CASES):
    CASE_START[a] = k
    prog = [G, D_F, EM, C] if b - a == 3 else [G, D_F, EM, C, D]
    for i, bar in enumerate(range(a, b + 1)): CHORDS[bar] = prog[i]
CHORDS.update({CLOSE_A: C, CLOSE_A + 1: G_B, CLOSE_A + 2: AM, CLOSE_A + 3: DSUS, END_BAR: G})
LAST_CASES = set(range(CASES[-2][1], CASES[-1][2] + 1))
VOICE_BARS = set()          # 原声出现的小节：钢琴更轻、右手不弹
for name, t in VOICE_AT.items():
    L = sf.info(os.path.join(WORK, f'voice_{name}.wav')).duration          # 原声片段实际长度
    for bar in range(1, END_BAR + 1):
        if t - 0.3 < (bar - 1) * BAR + BAR and (bar - 1) * BAR < t + L: VOICE_BARS.add(bar)


def dyn(bar):
    """力度：开场轻，随案例推进增强，结尾回落"""
    if bar <= OPEN_END: return 0.34
    if bar <= TITLE_B: return 0.5 + 0.1 * (bar - TITLE_A)
    if bar < CLOSE_A: return 0.48 + 0.26 * (bar - TITLE_B - 1) / (CLOSE_A - TITLE_B - 2)
    return 0.5 - 0.02 * (bar - CLOSE_A)


def t_of(bar, beat=0.0):
    return (bar - 1) * BAR + beat * BEAT


def build():
    pno = pretty_midi.Instrument(0, name='piano')
    pad = pretty_midi.Instrument(49, name='strings'); cel = pretty_midi.Instrument(42, name='cello')
    vln = pretty_midi.Instrument(48, name='violins'); tim = pretty_midi.Instrument(47, name='timpani')
    drm = pretty_midi.Instrument(0, is_drum=True, name='drums')
    for bar in range(1, END_BAR + 1):
        bass, tones = CHORDS[bar]; t0 = t_of(bar); d = dyn(bar); quiet = bar in VOICE_BARS
        pno.control_changes += [pretty_midi.ControlChange(64, 0, max(t0 - 0.04, 0)), pretty_midi.ControlChange(64, 100, t0 + 0.03)]
        if bar == END_BAR:                                   # 终止和弦：从低到高琶音
            for k, p in enumerate([31, 43, 50, 55, 59, 62, 67, 71, 79]):
                pno.notes.append(pretty_midi.Note(56, p, t0 + k * 0.06, t0 + 7))
            for p in [55, 59, 62, 67]: pad.notes.append(pretty_midi.Note(60, p, t0, t0 + 6))
            cel.notes.append(pretty_midi.Note(64, 43, t0, t0 + 6))
            tim.notes.append(pretty_midi.Note(70, 43, t0, t0 + 2))
            continue
        if TITLE_A <= bar < CLOSE_A:                         # 钢琴八分音符持续音型（开场和结尾不弹）
            pat = [bass + 12, tones[0], tones[1], tones[2], tones[3], tones[2], tones[1], tones[0]]
            for k in range(8):
                s = t0 + k * BEAT / 2 + rng.normal(0, 0.004)
                v = 62 * d * (1.15 if k in (0, 4) else 0.9) * (0.7 if quiet else 1)
                pno.notes.append(pretty_midi.Note(int(np.clip(v, 15, 110)), pat[k], s, s + BEAT * 0.9))
        else:                                                # 开场 / 结尾：每小节两个长音
            for k, p in enumerate([tones[1] + 12, tones[3] + 12]):
                s = t0 + k * 2 * BEAT + 0.02
                pno.notes.append(pretty_midi.Note(int(48 * d / 0.34 * 0.5), p, s, s + BEAT * 2.2))
        if TITLE_B < bar < CLOSE_A and not quiet and (bar - TITLE_B - 1) % 2 == 0:   # 右手主题：每两小节一句
            top = tones[-1] + 12
            for (b, du, dp) in [(0, 1.5, 0), (1.5, 0.5, -2), (2, 2, -3)]:
                s = t_of(bar, b) + 0.01
                pno.notes.append(pretty_midi.Note(int(70 * d), top + dp, s, s + du * BEAT))
        if True:                                             # 弦乐长音与大提琴
            for p in sorted({(x % 12) + 60 for x in tones})[:3]:
                pad.notes.append(pretty_midi.Note(int(58 * (0.75 if quiet else 1)), p, t0, t0 + BAR + 0.1))
            cel.notes.append(pretty_midi.Note(int(66 * (0.8 if quiet else 1)), bass + 12 if bass < 36 else bass, t0 + 0.02, t0 + BAR + 0.1))
        if bar in CASE_START or bar == TITLE_A:              # 案例切换：定音鼓重音 + 底鼓
            tim.notes.append(pretty_midi.Note(int(60 + 40 * d), bass + 12 if bass < 36 else bass, t0, t0 + 1.2))
            drm.notes.append(pretty_midi.Note(int(50 + 40 * d), 35, t0, t0 + 0.4))
        if bar == TITLE_A:                                    # 片名落拍：吊镲 + 定音鼓
            drm.notes.append(pretty_midi.Note(62, 49, t0 + 0.02, t0 + 2))
        if bar == TITLE_A - 1:                                # 片名前定音鼓滚奏渐强
            for k in range(16):
                s = t_of(bar, 2 + k * 0.125)
                tim.notes.append(pretty_midi.Note(int(30 + 4 * k), 45, s, s + 0.12))
            drm.notes.append(pretty_midi.Note(70, 49, t_of(TITLE_A), t_of(TITLE_A) + 2))       # 片名落拍：吊镲
        if bar in LAST_CASES and not quiet:                   # 最后两个案例：小提琴叠主题
            for p in [tones[-1] + 12, tones[-2] + 12]:
                vln.notes.append(pretty_midi.Note(int(50 * d), p, t0, t0 + BAR))
    # 弦乐表情：随整体力度
    for inst in (pad, cel, vln):
        ts = np.arange(0, DURATION, 0.1)
        for t in ts:
            bar = int(t // BAR) + 1
            v = 70 + 50 * (dyn(min(bar, END_BAR)) - 0.34) / 0.5
            if bar in VOICE_BARS: v *= 0.8
            inst.control_changes.append(pretty_midi.ControlChange(11, int(np.clip(v, 30, 120)), float(t)))
    return pno, [pad, cel, vln, tim, drm]


def render(insts, sf2, name):
    pm = pretty_midi.PrettyMIDI(initial_tempo=BPM)
    pm.instruments += insts
    mid = os.path.join(WORK, name + '.mid'); wav = os.path.join(WORK, name + '_dry.wav')
    pm.write(mid)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', str(SR), '-R', '0', '-C', '0', '-F', wav, sf2, mid],
                   check=True, capture_output=True)
    x, _ = sf.read(wav, dtype='float32')
    return x


def fit(x, n):
    if x.ndim == 1: x = np.stack([x, x], 1)
    out = np.zeros((n, 2), np.float32); m = min(n, len(x)); out[:m] = x[:m]
    return out


def hall_ir(rt60=2.4, pre=0.02, seconds=3.5):
    n = int(seconds * SR); t = np.arange(n) / SR
    ir = rng.normal(0, 1, (n, 2)).astype(np.float32) * np.exp(-6.91 * t / rt60)[:, None]
    lo = sosfilt(butter(2, 3500, 'low', fs=SR, output='sos'), ir, axis=0)
    mix = np.clip(t / 1.2, 0, 1)[:, None]; ir = ir * (1 - mix) + lo * mix
    ir[:int(pre * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0, keepdims=True))


if __name__ == '__main__':
    N = int((DURATION + 0.3) * SR)
    pno, others = build()
    piano = fit(render([pno], PIANO_SF2, 'piano'), N)
    orch = fit(render(others, GM_SF2, 'orch'), N)
    orch = sosfilt(butter(2, 7000, 'low', fs=SR, output='sos'), orch, axis=0)
    ir = hall_ir()
    music = 0.8 * piano + 0.28 * fftconvolve(piano, ir, axes=0)[:N] + 0.6 * orch + 0.45 * fftconvolve(orch, ir, axes=0)[:N]
    music /= np.abs(music).max() / 0.8
    # 原声：高通去低频、轻压缩、统一响度；放到时间轴上，并据此生成压低音乐用的包络
    voice = np.zeros(N, np.float32); duck = np.zeros(N, np.float32)
    for name, t in VOICE_AT.items():
        v, sr = sf.read(os.path.join(WORK, f'voice_{name}.wav'), dtype='float32')
        assert sr == SR
        v = sosfilt(butter(2, 110, 'high', fs=SR, output='sos'), v)
        v = v / (np.sqrt((v ** 2).mean()) + 1e-9) * 0.085                # 统一 RMS
        v = np.tanh(v * 2.2) / 2.2                                        # 柔和限幅
        fl = int(0.02 * SR); v[:fl] *= np.linspace(0, 1, fl); v[-fl:] *= np.linspace(1, 0, fl)
        i = int(t * SR); voice[i:i + len(v)] += v[:max(0, N - i)]
        duck[max(0, i - int(0.35 * SR)):i + len(v) + int(0.25 * SR)] = 1
    k = int(0.3 * SR); duck = np.convolve(duck, np.ones(k) / k, mode='same')
    music *= (1 - 0.72 * duck)[:, None]                                  # 原声时音乐压低约 11 dB
    mix = music + voice[:, None]
    t = np.arange(N) / SR
    mix *= (np.clip((DURATION - t) / 2.0, 0, 1) ** 1.5)[:, None]
    mix /= np.abs(mix).max() / 0.89
    sf.write(os.path.join(WORK, 'mix_raw.wav'), mix.astype(np.float32), SR, subtype='FLOAT')
    print('mix_raw.wav', round(N / SR, 1), 's')
