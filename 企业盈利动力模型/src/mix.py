"""混音：配乐按时间线剪接 + 章节重拍处的低频重击 + 旁白（同一个小房间）+ 闪避 + −14 LUFS。

python3 src/mix.py WORK  →  WORK/mix.wav（48k 立体声），WORK/voice.wav，WORK/music.wav
"""
import json, os, sys
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import numpy as np, soundfile as sf, librosa, scipy.signal as ss, pyloudnorm as pyln

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from timeline import SRC, build
from script import ORDER

SR = 48000
MDIR = os.path.join(HERE, '..', 'assets', 'music')


def load_src(name, cache={}):
    if name not in cache:
        y, _ = librosa.load(os.path.join(MDIR, SRC[name]), sr=SR, mono=False)
        if y.ndim == 1: y = np.stack([y, y])
        cache[name] = y.astype(np.float32)
    return cache[name]


def fade(n, d, kind='in'):
    k = np.ones(n, np.float32)
    m = min(n, int(d * SR))
    if m > 0:
        r = np.linspace(0, 1, m, dtype=np.float32) ** (0.5 if kind == 'in' else 1.0)
        if kind == 'in': k[:m] = r
        else: k[-m:] = r[::-1]
    return k


def boom(dur=2.2, f0=95, f1=32, gain=0.5):
    """低频重击：正弦下扫 + 低通的撞击（没有高频沙沙声）"""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 2.2)
    rng = np.random.default_rng(3)
    click = rng.standard_normal(n) * np.exp(-t * 40)
    b, a = ss.butter(2, 220 / (SR / 2))
    click = ss.lfilter(b, a, click) * 1.6
    y = (body + click) * gain
    hb, ha = ss.butter(2, 38 / (SR / 2), 'high'); y = ss.lfilter(hb, ha, y)
    y[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return y.astype(np.float32)


def tail_ir(dur=2.4):
    n = int(dur * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(21)
    ir = rng.standard_normal((2, n)) * np.exp(-t * 6.9 / dur)
    b, a = ss.butter(2, [150 / (SR / 2), 6000 / (SR / 2)], 'band')
    ir = ss.lfilter(b, a, ir, axis=1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    return ir.astype(np.float32)


def riser(dur=1.3):
    """章节重拍前的反向“吸气”：带通噪声上扫，渐强后在重拍处戛然而止"""
    n = int(dur * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(9)
    x = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32); hop = 2400
    for i in range(0, n, hop):
        fc = 400 * (12 ** (i / n))
        b, a = ss.butter(2, [fc * 0.7 / (SR / 2), min(fc * 1.4, 20000) / (SR / 2)], 'band')
        out[i:i + hop] = ss.lfilter(b, a, x[max(0, i - 4800):i + hop])[-len(out[i:i + hop]):]
    return (out * (t / dur) ** 2.5).astype(np.float32)


def room_ir():
    n = int(0.5 * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(11)
    ir = rng.standard_normal(n) * np.exp(-t * 6.9 / 0.55)
    b, a = ss.butter(2, [300 / (SR / 2), 5000 / (SR / 2)], 'band')
    ir = ss.lfilter(b, a, ir); ir /= np.abs(ir).sum() ** 0.5 * 6
    return ir.astype(np.float32)


def voice_chapter(work, k, T):
    y, sr = sf.read(os.path.join(work, 'vo', k + '.wav'), dtype='float32')
    assert sr == SR
    holds = T['holds']
    if not holds: return y
    # 在提示点前 0.45 秒内最安静处切开，补静音
    env = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, 'same'))
    out, last = [], 0
    for tq, s in holds:
        i1 = int(tq * SR); i0 = max(last, i1 - int(0.45 * SR))
        cut = i0 + int(np.argmin(env[i0:i1]))
        out += [y[last:cut], np.zeros(int(s * SR), np.float32)]; last = cut
    out.append(y[last:])
    return np.concatenate(out)


def comp(x, thr=-20, ratio=2.2, att=0.01, rel=0.15):
    e = np.abs(x)
    a1, r1 = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR))
    env = ss.lfilter([1 - r1], [1, -r1], e)            # 简化：平滑包络
    db = 20 * np.log10(env + 1e-6)
    g = np.where(db > thr, (thr + (db - thr) / ratio) - db, 0)
    return x * 10 ** (g / 20)


def main(work):
    TL = build(work)
    D = TL['dur']; N = int(D * SR) + SR
    mus = np.zeros((2, N), np.float32)
    hitset = [TL['chapters'][k]['hit'] for k in ORDER[2:] if k != 'end']
    tir = tail_ir()
    for src, s0, s1, at, fi, fo in TL['music']:
        y = load_src(src)
        a, b = int(max(s0, 0) * SR), min(int(s1 * SR), y.shape[1])
        seg = y[:, a:b] * fade(b - a, fi, 'in') * fade(b - a, fo, 'out')
        p = int(at * SR) + (int(-s0 * SR) if s0 < 0 else 0)
        mus[:, p:p + seg.shape[1]] += seg[:, :N - p]
        # 在章节交接处被收掉的段落：给它留一条混响尾巴，不是硬切
        e = p + seg.shape[1]
        if 0 < fo < 1 and any(abs(e / SR - h) < 0.05 for h in hitset):
            src_tail = y[:, b - int(0.5 * SR):b] * fade(int(0.5 * SR), 0.5, 'in')
            wet = np.stack([ss.fftconvolve(src_tail[i], tir[i]) for i in range(2)]) * 0.35
            q0 = e - int(0.5 * SR); q1 = min(N, q0 + wet.shape[1])
            mus[:, q0:q1] += wet[:, :q1 - q0]
    # 每个章节重拍前一口“吸气”
    rs = riser()
    for h in hitset:
        p = int(h * SR) - len(rs)
        mus[:, p:p + len(rs)] += rs * 0.05
    # 章节重拍：低频重击
    bm = boom()
    for k in ORDER[1:]:
        p = int(TL['chapters'][k]['hit'] * SR)
        mus[:, p:p + len(bm)] += bm[:N - p] * (0.9 if k in ('fp', 'end') else 0.6)
    # 章内落拍：轻一点的重击
    chits = [TL['chapters'][k]['hit'] for k in ORDER]
    for h in TL['hits']:
        if min(abs(h - x) for x in chits) < 0.05: continue
        p = int(h * SR); mus[:, p:p + len(bm)] += bm[:N - p] * 0.35
    # 旁白
    vo = np.zeros(N, np.float32)
    for k in ORDER:
        T = TL['chapters'][k]
        y = voice_chapter(work, k, T)
        p = int(T['vo'] * SR); vo[p:p + len(y)] += y[:N - p]
    b, a = ss.butter(2, 70 / (SR / 2), 'high'); vo = ss.lfilter(b, a, vo).astype(np.float32)
    vo = comp(vo).astype(np.float32)
    wet = ss.fftconvolve(vo, room_ir())[:N].astype(np.float32)
    vo = vo + 0.1 * wet
    vo += (np.random.default_rng(5).standard_normal(N).astype(np.float32) * 10 ** (-66 / 20))
    # 旁白响度：有声部分对齐 −20 dBFS RMS
    act = np.abs(vo) > 0.01
    vo *= 10 ** (-20 / 20) / np.sqrt(np.mean(vo[act] ** 2))
    # 闪避：说话时配乐 −11 dB，人声频段再 −4 dB；提前 0.15 秒压、句间短停顿不放开
    hop = 480
    e = np.sqrt(np.convolve(vo ** 2, np.ones(hop) / hop, 'same'))[::hop]
    on = (20 * np.log10(e + 1e-7) > -42).astype(np.float32)
    hold = int(0.9 * SR / hop); on = np.convolve(on, np.ones(hold), 'full')[:len(on)] > 0
    look = int(0.15 * SR / hop); on = np.concatenate([on[look:], np.zeros(look, bool)]) | on
    g = np.where(on, 10 ** (-11 / 20), 1.0).astype(np.float32)
    # 平滑：起 80ms、放 550ms
    sm = np.empty_like(g); cur = 1.0
    for i, x in enumerate(g):
        c = 1 - np.exp(-hop / SR / (0.08 if x < cur else 0.55)); cur += (x - cur) * c; sm[i] = cur
    gd = np.interp(np.arange(N), np.arange(len(sm)) * hop, sm).astype(np.float32)
    bb, ab = ss.butter(2, [700 / (SR / 2), 4000 / (SR / 2)], 'band')
    mid = ss.lfilter(bb, ab, mus, axis=1).astype(np.float32)
    dmid = 1 - gd; mus_d = mus * gd - mid * (dmid * (1 - 10 ** (-4 / 20)))
    # 配乐整体电平：响度定在 −16 LUFS，再与旁白相加
    meter = pyln.Meter(SR)
    mus_d *= 10 ** ((-17 - meter.integrated_loudness(mus.T)) / 20)
    # 终章：配乐高潮更满，旁白段再压 2 dB
    m = TL['chapters']['end']; i0, i1 = int(m['vo'] * SR), int((m['vo'] + m['dur']) * SR)
    rmp = np.ones(N, np.float32); rmp[i0:i1] = 10 ** (-2 / 20)
    rmp = uniform_filter1d(rmp, int(0.8 * SR)); mus_d *= rmp
    mix = mus_d + vo[None, :]
    L = meter.integrated_loudness(mix.T)
    mix *= 10 ** ((-14 - L) / 20)
    # 峰值限制（简单前视限幅到 −1 dBFS）
    lim = 10 ** (-1 / 20)
    req = np.minimum(1, lim / np.maximum(np.abs(mix).max(0), 1e-9))
    g = uniform_filter1d(minimum_filter1d(req, 481), 240)
    mix = mix * np.minimum(g, req)
    mix = mix[:, :int(D * SR)]
    sf.write(os.path.join(work, 'mix.wav'), mix.T, SR, subtype='PCM_16')
    sf.write(os.path.join(work, 'voice.wav'), vo[:int(D * SR)], SR, subtype='PCM_16')
    sf.write(os.path.join(work, 'music.wav'), (mus_d[:, :int(D * SR)]).T, SR, subtype='PCM_16')
    print('LUFS', round(meter.integrated_loudness(mix.T), 2), 'peak', round(float(np.abs(mix).max()), 3), 'dur', D)


if __name__ == '__main__':
    main(sys.argv[1])
