"""原创配乐：钢琴 + 弦乐，D 大调，64 BPM，16 小节（约 59 秒）。

做法：
1. 用 pretty_midi 把乐谱写成 MIDI（钢琴一份、弦乐一份）；
2. 用 fluidsynth 分别渲染：钢琴用 YDP 三角钢琴音色库（CC-BY 3.0），弦乐用 FluidR3 GM 音色库；
3. 在 numpy 里加混响、混音、淡出，输出 work/music.wav。

用法：python3 src/music.py <work 目录> <钢琴 sf2> <GM sf2>
"""
import sys, os, subprocess
import numpy as np, pretty_midi, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
from timeline import BEAT, BAR, DURATION

WORK, PIANO_SF2, GM_SF2 = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 48000
rng = np.random.default_rng(1930)          # 固定随机种子：每次渲染结果一致

# ------------------------------------------------------------------ 乐谱
# 每小节的和弦：(拍数, 低音, 分解和弦用的音)。数字是 MIDI 音高（60 = 中央 C）。
G_ADD9 = (31, [38, 45, 47, 50]); D = (38, [45, 50, 54, 57]); A_C = (37, [45, 49, 52, 57])
BM7 = (35, [42, 47, 50, 57]); G = (31, [38, 43, 47, 50]); A = (33, [40, 45, 49, 52])
D_F = (42, [45, 50, 54, 57]); EM7 = (40, [47, 50, 55, 59]); A7 = (33, [40, 45, 49, 55])
BM = (35, [42, 47, 50, 54]); GMAJ7 = (31, [38, 43, 47, 54]); GM6 = (31, [38, 43, 46, 52])
A7SUS = (33, [40, 45, 50, 55]); A_UP = (33, [45, 49, 52, 57])
CHORDS = {
    1: [(4, *G_ADD9)],                  # 片名：悬而未决的 IV 级
    2: [(4, *D)], 3: [(4, *A_C)], 4: [(4, *BM7)], 5: [(2, *G), (2, *A)],          # 生平：低音 D–C#–B–G 下行
    6: [(4, *D_F)], 7: [(2, *EM7), (2, *A7)],                                     # 挚友：大提琴进入
    8: [(4, *BM)], 9: [(4, *GMAJ7)],                                              # 智慧
    10: [(2, *EM7), (2, *A_UP)], 11: [(4, *D)], 12: [(2, *BM), (2, *A_C)],        # 复利传奇：全曲高潮
    13: [(2, *G), (2, *GM6)],                                                     # 老友重逢：小调 iv 级，带一点苦涩
    14: [(4, *D_F)], 15: [(2, *EM7), (1, *A7SUS), (1, *A7)],                      # 肖像：主题再现
    16: [(4, *D)],                                                                # 终止
}
# 旋律：(小节, 拍内起点, 时值(拍), 音高)
MELODY = [
    (1, 2, 2, 81),
    (2, 0, 1, 69), (2, 1, 1, 66), (2, 2, 2, 74),
    (3, 0, 1.5, 73), (3, 1.5, 0.5, 71), (3, 2, 2, 69),
    (4, 0, 1, 71), (4, 1, 1, 69), (4, 2, 1, 66), (4, 3, 1, 62),
    (5, 0, 1.5, 67), (5, 1.5, 0.5, 66), (5, 2, 2, 64),
    (6, 0, 1, 69), (6, 1, 1, 66), (6, 2, 1, 74), (6, 3, 1, 76),
    (7, 0, 2, 78), (7, 2, 1, 76), (7, 3, 1, 73),
    (8, 0, 1.5, 74), (8, 1.5, 0.5, 73), (8, 2, 2, 71),
    (9, 0, 2, 69), (9, 2, 1, 67), (9, 3, 1, 66),
    (10, 0, 1, 67), (10, 1, 1, 69), (10, 2, 1, 71), (10, 3, 1, 73),
    (11, 0, 2, 74), (11, 2, 1, 78), (11, 3, 1, 81),
    (12, 0, 1.5, 83), (12, 1.5, 0.5, 81), (12, 2, 1, 78), (12, 3, 1, 76),
    (13, 0, 2, 74), (13, 2, 2, 70),
    (14, 0, 1, 69), (14, 1, 1, 66), (14, 2, 2, 74),
    (15, 0, 1, 71), (15, 1, 1, 67), (15, 2, 1, 69), (15, 3, 1, 73),
    (16, 0, 6, 74),
]
# 力度曲线（每小节 0..1）：开头轻，第 11 小节最强，结尾回到很轻
DYN = {1: .42, 2: .48, 3: .5, 4: .53, 5: .5, 6: .6, 7: .64, 8: .64, 9: .64,
       10: .76, 11: .92, 12: .84, 13: .64, 14: .6, 15: .57, 16: .52}


def t_of(bar, beat):
    return (bar - 1) * BAR + beat * BEAT


def jitter(ms):
    return rng.normal(0, ms / 1000)


def build_piano():
    pm = pretty_midi.PrettyMIDI(initial_tempo=64)
    pno = pretty_midi.Instrument(program=0, name='piano')
    for bar, segs in CHORDS.items():
        beat = 0
        for (nb, bass, tones) in segs:
            t0 = t_of(bar, beat)
            dyn = DYN[bar]
            # 踏板：换和弦前抬起，换完马上踩下
            pno.control_changes += [pretty_midi.ControlChange(64, 0, max(t0 - 0.05, 0)),
                                    pretty_midi.ControlChange(64, 110, t0 + 0.03)]
            if bar == 16:   # 最后一个和弦：从低到高快速琶音，然后一直延续
                for k, p in enumerate([26, 38, 45, 50, 54, 57, 62]):
                    pno.notes.append(pretty_midi.Note(int(48 * dyn / .44 * .9), p, t0 + k * 0.07, t0 + 7))
                break
            # 左手八分音符分解和弦：低音 → 往上 → 再往下
            pat = [bass] + tones + tones[-2::-1]
            for k in range(nb * 2):
                p = pat[k % len(pat)]
                v = 60 * dyn * (1.12 if k == 0 else 0.92 if k % 2 else 1.0)
                s = t0 + k * BEAT / 2 + jitter(4)
                pno.notes.append(pretty_midi.Note(int(np.clip(v + rng.normal(0, 3), 18, 110)), p, s, s + BEAT * 1.6))
            if bar == 11:   # 高潮小节在最低音区加一个 D，增加厚度
                pno.notes.append(pretty_midi.Note(int(70 * dyn), 26, t0, t0 + BAR))
            beat += nb
    for (bar, b, d, p) in MELODY:
        s = t_of(bar, b) + 0.012 + jitter(3)       # 旋律略晚一点点，像在“唱”
        v = 78 * DYN[bar] + rng.normal(0, 2)
        if bar == 15 and b >= 2: s += 0.05 * (b - 1)  # 结尾前轻微渐慢
        pno.notes.append(pretty_midi.Note(int(np.clip(v, 20, 120)), p, s, s + d * BEAT * 1.05))
        if 10 <= bar <= 12:                       # 高潮处右手八度加厚
            pno.notes.append(pretty_midi.Note(int(np.clip(v * 0.7, 20, 120)), p - 12, s + 0.008, s + d * BEAT))
    pno.control_changes.append(pretty_midi.ControlChange(64, 0, DURATION + 2))
    pm.instruments.append(pno)
    return pm


def voices(tones):
    """把和弦音放进 52–67 的中音区，给弦乐铺底"""
    pcs = sorted({p % 12 for p in tones})
    out = []
    for pc in pcs:
        n = 52 + ((pc - 52) % 12)
        out.append(n)
    return sorted(out)[:4]


def build_strings():
    pm = pretty_midi.PrettyMIDI(initial_tempo=64)
    pad = pretty_midi.Instrument(program=49, name='strings')    # 慢起音弦乐群
    cel = pretty_midi.Instrument(program=42, name='cello')      # 大提琴
    vln = pretty_midi.Instrument(program=48, name='violins')    # 高潮处小提琴群叠旋律
    for bar, segs in CHORDS.items():
        if bar < 6: continue
        beat = 0
        for (nb, bass, tones) in segs:
            t0 = t_of(bar, beat); t1 = t0 + nb * BEAT + 0.15
            if bar == 16: t1 = t0 + 6.5
            for p in voices([bass] + tones):
                pad.notes.append(pretty_midi.Note(64, p, t0, t1))
            b = bass if bass >= 36 else bass + 12
            cel.notes.append(pretty_midi.Note(70, b, t0 + 0.02, t1))
            beat += nb
    for (bar, b, d, p) in MELODY:
        if 10 <= bar <= 12 or bar >= 14:
            s = t_of(bar, b) + 0.03
            vln.notes.append(pretty_midi.Note(62 if bar <= 12 else 50, p, s, s + d * BEAT * 1.02))
    # 表情控制器 CC11：弦乐随叙事起伏
    curve = [(t_of(6, 0), 30), (t_of(7, 0), 62), (t_of(9, 2), 70), (t_of(10, 0), 80), (t_of(11, 0), 108),
             (t_of(11, 2), 114), (t_of(12, 0), 108), (t_of(13, 0), 90), (t_of(13, 2), 84), (t_of(14, 0), 82),
             (t_of(15, 0), 86), (t_of(15, 3), 78), (t_of(16, 0), 74), (t_of(16, 0) + 3.2, 0)]
    ts = np.arange(curve[0][0], curve[-1][0], 0.05)
    vals = np.interp(ts, [c[0] for c in curve], [c[1] for c in curve])
    for inst in (pad, cel, vln):
        inst.control_changes += [pretty_midi.ControlChange(11, int(v), float(t)) for t, v in zip(ts, vals)]
        inst.control_changes.append(pretty_midi.ControlChange(7, 100, 0))
    pm.instruments += [pad, cel, vln]
    return pm


def render(pm, sf2, name):
    mid = os.path.join(WORK, name + '.mid'); wav = os.path.join(WORK, name + '_dry.wav')
    pm.write(mid)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', str(SR), '-R', '0', '-C', '0',
                    '-F', wav, sf2, mid], check=True, capture_output=True)
    x, sr = sf.read(wav, dtype='float32')
    assert sr == SR
    return x


def hall_ir(rt60=2.8, pre=0.022, seconds=4.0):
    """合成一个音乐厅混响的脉冲响应：立体声衰减噪声，越往后越暗"""
    n = int(seconds * SR); t = np.arange(n) / SR
    ir = rng.normal(0, 1, (n, 2)).astype(np.float32)
    ir *= np.exp(-6.91 * t / rt60)[:, None]
    # 尾巴逐渐变暗：分段低通
    lo = sosfilt(butter(2, 3500, 'low', fs=SR, output='sos'), ir, axis=0)
    mix = np.clip(t / 1.2, 0, 1)[:, None]
    ir = ir * (1 - mix) + lo * mix
    ir[:int(pre * SR)] = 0
    early = [(0.011, .5), (0.017, .35), (0.029, .3), (0.041, .22)]
    for d, g in early:
        ir[int(d * SR), 0] += g; ir[int((d + 0.003) * SR), 1] += g
    return ir / np.sqrt((ir ** 2).sum(0, keepdims=True))


def peaking(x, f0, gain_db, q=0.9):
    """RBJ 峰值均衡器：在 f0 附近提升/衰减 gain_db"""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return sosfilt(np.concatenate([b / a[0], a / a[0]])[None, :], x, axis=0)


def fit(x, n):
    if x.ndim == 1: x = np.stack([x, x], 1)
    out = np.zeros((n, 2), np.float32); m = min(n, len(x)); out[:m] = x[:m]
    return out


if __name__ == '__main__':
    N = int((DURATION + 0.2) * SR)
    piano = fit(render(build_piano(), PIANO_SF2, 'piano'), N)
    strings = fit(render(build_strings(), GM_SF2, 'strings'), N)
    # 弦乐：去掉过亮的高频，保留温暖
    strings = sosfilt(butter(2, 6000, 'low', fs=SR, output='sos'), strings, axis=0)
    strings = sosfilt(butter(2, 55, 'high', fs=SR, output='sos'), strings, axis=0)   # 切掉超低频
    strings = peaking(strings, 200, -2.0)            # 给钢琴左手让出 200Hz 附近
    piano = peaking(piano, 150, -2.5)                # 钢琴低频减一点，去浑浊
    ir = hall_ir()
    wet_p = fftconvolve(piano, ir, axes=0)[:N]
    wet_s = fftconvolve(strings, ir, axes=0)[:N]
    mix = 0.85 * piano + 0.30 * wet_p + 0.55 * strings + 0.55 * wet_s
    # 结尾淡出（片尾卡最后 1.8 秒）
    t = np.arange(N) / SR
    fade = np.clip((DURATION - t) / 1.8, 0, 1) ** 1.5
    mix *= fade[:, None]
    # 开头 30ms 防爆音
    mix[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
    mix /= np.abs(mix).max() / 0.89
    sf.write(os.path.join(WORK, 'music_raw.wav'), mix.astype(np.float32), SR, subtype='FLOAT')
    print('music_raw.wav', len(mix) / SR, 's')
