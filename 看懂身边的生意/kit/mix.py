"""混音与封装：旁白 + 配乐（说话时闪避）+ 片尾 sting → 响度 −16 LUFS、真峰 ≤ −1.5 dBTP → 成片 / 预览版。

python3 kit/mix.py EP            # 需要先有 EP/work/voice.wav（kit/voice.py）和 EP/work/video.mp4（kit/render.py chunks）

做法（系列 CLAUDE.md 第五、七节；冲突表 C7）：
  · 旁白保持干声：只做 80 Hz 高通，不加混响、不垫噪底；从 voice.LEAD 秒开口（与字幕、画面时间轴一致）。
  · 配乐：分镜 plan['music'] 指定的授权曲目；说话时比旁白低约 11 LU，句间停顿超过 0.8 秒时放开 4 dB；
    正片结尾前 1.5 秒淡出，片尾接 brand/outro_sting.wav（与 brand/outro.py 画面逐拍对齐），
    sting 的响度对齐正片最后 20 秒、低 1 dB（与 brand/outro.py build_audio 相同做法）。
  · 整片 −16 LUFS；真峰用 4 倍过采样估计，超出就用前视限幅器压，目标 −2.0 dBTP（给 AAC 编码留 0.5 dB 余量）；
    最后用 ffmpeg ebur128 实测成片，写进 EP/work/loudness.json。
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from voice import LEAD, TL
from render import load_storyboard
from media import Footage
from ending import BrandEnding

SR = 48000
TARGET_LUFS, TARGET_TP, SAFETY_TP = -16.0, -1.5, -2.0
VOICE_OVER_MUSIC = 11.0       # LU：说话时旁白比配乐高多少
GAP_OPEN = 4.0                # dB：句间长停顿里配乐放开多少
PREVIEW_MB = 30


def load(path):
    """任意音频 → 48 kHz 立体声 float"""
    y, r = sf.read(path, always_2d=True) if path.endswith('.wav') else (None, None)
    if y is None or r != SR:
        tmp = path + '.48k.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ar', str(SR), '-ac', '2', tmp], check=True)
        y, r = sf.read(tmp, always_2d=True); os.remove(tmp)
    if y.shape[1] == 1: y = np.repeat(y, 2, 1)
    return y.astype(np.float64)


def true_peak_db(y):
    up = resample_poly(y, 4, 1, axis=0)
    return 20 * np.log10(np.abs(up).max() + 1e-12)


def limit(y, ceil_db, look=0.005, release=0.08):
    """前视限幅：按 4 倍过采样包络算增益，5 毫秒前视、80 毫秒释放"""
    lim = 10 ** (ceil_db / 20)
    env = np.abs(resample_poly(y, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)[:len(y)]
    g = np.minimum(1.0, lim / np.maximum(env, 1e-9))
    n = int(look * SR) * 2 + 1
    g = minimum_filter1d(g, n)                                   # 前后各 5 毫秒取最小，峰值到来前已压好
    g = np.minimum(g, uniform_filter1d(g, int(release * SR)))    # 平滑释放
    return y * g[:, None]


def envelope(T, n, t_shift=0.0):
    """配乐增益包络（dB）：说话 0 dB，句间停顿 > 0.8 秒放开 GAP_OPEN，0.3 秒起落"""
    t = np.arange(n) / SR
    g = np.full(n, GAP_OPEN)
    for l in T.d['lines']:
        g[(t >= l['start'] - 0.25) & (t <= l['end'] + 0.35)] = 0.0
    k = int(0.3 * SR)
    return uniform_filter1d(g, k)


def mix(ep):
    work = os.path.join(ep, 'work')
    T = TL(ep); plan = load_storyboard(ep).build(T, Footage(ep))
    end = plan['end']; total = end + BrandEnding.DUR
    n = int(round(total * SR)); i_end = int(round(end * SR))
    meter = pyln.Meter(SR)

    # 旁白：干声，高通 80 Hz
    v = load(os.path.join(work, 'voice.wav'))
    v = sosfilt(butter(2, 80, 'hp', fs=SR, output='sos'), v, axis=0)
    voice = np.zeros((n, 2)); i0 = int(round(LEAD * SR)); voice[i0:i0 + len(v)] = v[:n - i0]
    voice *= 10 ** ((-18.0 - meter.integrated_loudness(voice[:i_end])) / 20)     # 先把旁白放到 −18，最后整体再定
    L_voice = meter.integrated_loudness(voice[:i_end])

    # 配乐：说话时比旁白低 11 LU
    music = np.zeros((n, 2))
    mu = plan.get('music')
    if mu:
        m = load(os.path.join(ep, mu['file']))[int(mu.get('start', 0) * SR):]
        if len(m) < i_end:
            m = np.concatenate([m] * (i_end // len(m) + 1))
        m = m[:i_end].copy()
        fo = int(1.5 * SR); m[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
        fi = int(0.4 * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]
        g_db = envelope(T, i_end)
        speech = g_db < 0.5
        L_m = meter.integrated_loudness(m[speech]) if speech.sum() > 3 * SR else meter.integrated_loudness(m)
        m *= 10 ** ((L_voice - VOICE_OVER_MUSIC - L_m) / 20)
        m *= 10 ** (g_db / 20)[:, None]
        music[:i_end] = m

    head = voice + music
    # 片尾 sting：对齐正片最后 20 秒的响度、低 1 dB
    st = load(BrandEnding.STING)
    ref = meter.integrated_loudness(head[max(0, i_end - 20 * SR):i_end])
    stl = meter.integrated_loudness(st[:int(BrandEnding.FADE * SR)])
    st *= 10 ** ((ref - 1.0 - stl) / 20)
    out = head.copy(); out[i_end:i_end + len(st)] += st[:n - i_end]

    # 整片响度与真峰
    for _ in range(3):
        out *= 10 ** ((TARGET_LUFS - meter.integrated_loudness(out)) / 20)
        if true_peak_db(out) <= SAFETY_TP: break
        out = limit(out, SAFETY_TP - 0.3)
    wav = os.path.join(work, 'mix.wav')
    sf.write(wav, out.astype(np.float32), SR, subtype='PCM_24')
    print('mix  LUFS %.2f  TP %.2f dBTP  (voice over music %.0f LU)' % (meter.integrated_loudness(out), true_peak_db(out), VOICE_OVER_MUSIC))
    return wav, plan


def ebur128(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = r[r.rfind('Summary:'):]
    I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)); LRA = float(re.search(r'LRA:\s+(-?[\d.]+) LU', s).group(1))
    TPk = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1))
    return dict(I=I, LRA=LRA, TP=TPk)


def mux(ep, wav, name):
    out_dir = os.path.join(ep, '成片'); os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(ep, 'work', 'video.mp4')
    master = os.path.join(out_dir, f'{name}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', master], check=True)
    dur = float(json.load(open(os.path.join(ep, 'work', 'render.json')))['dur'])
    # 预览版：720p，按 30MB 上限反推码率（留 8% 余量）
    kbps = int((PREVIEW_MB * 8 * 1024 * 0.92) / dur - 128)
    kbps = max(600, min(kbps, 4000))
    preview = os.path.join(out_dir, f'{name}_预览.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master, '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow',
                    '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.3)}k', '-bufsize', f'{kbps * 2}k', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', preview], check=True)
    rep = dict(master=master, preview=preview, master_MB=round(os.path.getsize(master) / 2 ** 20, 1),
               preview_MB=round(os.path.getsize(preview) / 2 ** 20, 1), master_loud=ebur128(master), preview_loud=ebur128(preview),
               target=dict(I=TARGET_LUFS, TP=TARGET_TP))
    assert rep['preview_MB'] < PREVIEW_MB, '预览版超过 30MB'
    json.dump(rep, open(os.path.join(ep, 'work', 'loudness.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


if __name__ == '__main__':
    ep = sys.argv[1].rstrip('/')
    wav, plan = mix(ep)
    mux(ep, wav, plan.get('name') or os.path.basename(ep))
