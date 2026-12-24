"""混音与封装：旁白 + 配乐（说话时闪避）+ 片尾 sting → 响度 −16 LUFS、真峰 ≤ −1.5 dBTP → 成片 / 预览版。

python3 kit/mix.py EP            # 需要先有 EP/work/voice.wav（kit/voice.py）和 EP/work/video.mp4（kit/render.py chunks）

做法（系列 CLAUDE.md 第五、七节；冲突表 C7）：
  · 旁白保持干声：只做 80 Hz 高通，不加混响、不垫噪底；从 voice.LEAD 秒开口（与字幕、画面时间轴一致）。
  · 配乐：分镜 plan['music'] 指定的授权曲目；说话时比旁白低约 11 LU，句间停顿超过 0.8 秒时放开 4 dB；
    多曲目时 plan['music'] = dict(segments=[...], energy=[(时刻, dB)], hits=[...])：每段一首，从 cue 时刻起让该曲的
    第一拍落在切点上（first_beat），align_end 让曲子的自然结尾对齐正片结尾；不循环（不够长直接报错）；
    能量曲线 energy 按关键帧线性插值叠加；hits 里的 drop 在旁白落点后让配乐抽空一拍；配乐 1.5–4 kHz 让出 3 dB 给人声；
    能量曲线画成 EP/docs/配乐能量曲线.png。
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


def peak_env(y, block=20.0, pad=2048):
    """4 倍过采样后的逐样本峰值包络（两声道取大）；分块算，长片不爆内存，块两头多取 pad 个样本，结果与整段算一致"""
    env = np.empty(len(y)); B = int(block * SR)
    for i in range(0, len(y), B):
        a, b = max(0, i - pad), min(len(y), i + B + pad); n = min(B, len(y) - i)
        up = np.abs(resample_poly(y[a:b], 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
        env[i:i + n] = up[i - a:i - a + n]
    return env


def true_peak_db(y):
    return 20 * np.log10(peak_env(y).max() + 1e-12)


def limit(y, ceil_db, look=0.005, release=0.08):
    """前视限幅：按 4 倍过采样包络算增益，5 毫秒前视、80 毫秒释放"""
    lim = 10 ** (ceil_db / 20)
    env = peak_env(y)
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


def peaking(y, f0, gain_db, q):
    """RBJ 峰值均衡（双二阶）"""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    from scipy.signal import lfilter
    return lfilter(b / a[0], a / a[0], y, axis=0)


def audible_end(m, rel_db=-30):
    """曲子真正响到哪里（去掉结尾的静音 / 混响尾巴）：100 毫秒 RMS 高于峰值 rel_db 的最后一刻"""
    hop = SR // 10; k = len(m) // hop
    r = np.sqrt((m[:k * hop] ** 2).mean(1).reshape(k, hop).mean(1)) + 1e-12
    db = 20 * np.log10(r); idx = np.where(db > db.max() + rel_db)[0]
    return (idx[-1] + 1) * hop


def keyframes(t, keys):
    ts, vs = zip(*keys)
    return np.interp(t, ts, vs)


def music_segments(ep, mu, T, i_end, L_voice, meter):
    """多曲目配乐 → (配乐, 逐样本增益 dB, 段落信息)"""
    music = np.zeros((i_end, 2)); info = []
    for sg in mu['segments']:
        m = load(os.path.join(ep, sg['file']))
        t_until = min(sg['until'], i_end / SR)
        if 'align_end' in sg:                                     # 自然结尾对齐
            e = int(sg['src_end'] * SR) if 'src_end' in sg else audible_end(m)   # src_end：手动指定曲中要对齐到 align_end 的那一刻（如最后一个和弦收住处）
            at = sg.get('at', t_until - e / SR)
            src = e / SR - (sg['align_end'] - at)
        else:
            at = sg['cue'] - (sg.get('first_beat', 0.0) - sg.get('src', 0.0)) if 'cue' in sg else sg.get('at', 0.0)
            src = sg.get('src', 0.0)
        i0 = int(round(max(at, 0) * SR)); s0 = int(round((src + max(0, -at)) * SR)); n = int(round(t_until * SR)) - i0
        assert s0 >= 0 and s0 + n <= len(m), f"{sg['file']} 不够长：需要 {n / SR:.1f}s（从 {src:.1f}s 起），曲长 {len(m) / SR:.1f}s——配乐不循环"
        x = m[s0:s0 + n].copy()
        fi, fo = int(sg.get('fade_in', 0.4) * SR), int(sg.get('fade_out', 1.5) * SR)
        if fi: x[:fi] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi)))[:, None]
        if fo: x[-fo:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))[:, None]
        L = meter.integrated_loudness(x[fi:len(x) - fo] if len(x) - fi - fo > 3 * SR else x)
        x *= 10 ** ((L_voice - VOICE_OVER_MUSIC - L) / 20)        # 每首单独校到“旁白 − 11 LU”
        music[i0:i0 + n] += x
        info.append(dict(file=sg['file'], start=round(at, 2), end=round(t_until, 2), src=round(src, 2), credit=sg.get('credit', '')))
    music = peaking(music, 2500, -3.0, 0.8)                        # 1.5–4 kHz 给人声让位
    t = np.arange(i_end) / SR
    g = envelope(T, i_end)
    if mu.get('energy'): g = g + keyframes(t, mu['energy'])
    for h in mu.get('hits', []):
        if h['kind'] == 'drop':                                    # 旁白落点后抽空：50 毫秒压下去，dur 后 0.4 秒回来
            d = np.full(i_end, 0.0)
            d[(t >= h['t']) & (t < h['t'] + h['dur'])] = -h.get('depth', 14.0)
            d = uniform_filter1d(d, int(0.05 * SR))
            rel = (t >= h['t'] + h['dur']) & (t < h['t'] + h['dur'] + 0.4)
            d[rel] = -h.get('depth', 14.0) * (1 - (t[rel] - h['t'] - h['dur']) / 0.4)
            g = g + d
    return music, g, info


def plot_energy(ep, plan, g, info):
    """能量曲线图（PIL 直接画）：设计曲线（橙）+ 实际配乐增益（蓝，含闪避与卡点）+ 章节线 + 曲目条"""
    from PIL import Image, ImageDraw, ImageFont
    from style import font_path
    Wd, Hd, L, R, Tp, B = 1800, 520, 70, 30, 50, 70
    im = Image.new('RGB', (Wd, Hd), 'white'); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font_path('sans_m'), 16); fb = ImageFont.truetype(font_path('sans_b'), 20)
    dur = len(g) / SR; lo, hi = -18.0, 8.0
    X = lambda t: L + t / dur * (Wd - L - R); Y = lambda v: Tp + (hi - v) / (hi - lo) * (Hd - Tp - B)
    d.text((L, 12), '配乐能量曲线（橙：设计）与实际增益（蓝：含说话闪避、停顿放开、卡点）　0 dB = 说话时“旁白 − 11 LU”', font=fb, fill='black')
    for v in range(-15, 9, 5):
        d.line([(L, Y(v)), (Wd - R, Y(v))], fill='#e5e5e5'); d.text((10, Y(v) - 9), f'{v:+d} dB', font=f, fill='#666')
    for tt in range(0, int(dur) + 1, 30): d.text((X(tt) - 10, Hd - B + 30), f'{tt}s', font=f, fill='#666')
    for c in plan['chapters']:
        d.line([(X(c['t0']), Tp), (X(c['t0']), Hd - B)], fill='#999'); d.text((X(c['t0']) + 4, Tp + 2), f"{c['no']} {c['name']}", font=f, fill='#333')
    for k, s_ in enumerate(info):
        y = Hd - B + 6; d.rectangle([X(s_['start']), y, X(s_['end']), y + 16], fill=('#4CC97A', '#9AD1B0')[k % 2])
        d.text((X(s_['start']) + 4, y), os.path.splitext(os.path.basename(s_['file']))[0], font=f, fill='black')
    step = SR // 20; ts = np.arange(0, len(g), step) / SR
    d.line([(X(t), Y(v)) for t, v in zip(ts, g[::step])], fill='#2b6cb0', width=1)
    if plan['music'].get('energy'):
        d.line([(X(t), Y(v)) for t, v in plan['music']['energy']], fill='#d97706', width=3)
    for h in plan['music'].get('hits', []):
        d.line([(X(h['t']), Tp), (X(h['t']), Hd - B)], fill='#F2554C', width=2)
        d.text((X(h['t']) + 4, Y(-14)), '卡点：' + h.get('note', h['kind']), font=f, fill='#F2554C')
    os.makedirs(os.path.join(ep, 'docs'), exist_ok=True)
    im.save(os.path.join(ep, 'docs', '配乐能量曲线.png'))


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
    if mu and 'segments' in mu:
        m, g_db, info = music_segments(ep, mu, T, i_end, L_voice, meter)
        music[:i_end] = m * 10 ** (g_db / 20)[:, None]
        plot_energy(ep, plan, g_db, info)
        json.dump(info, open(os.path.join(work, 'music.json'), 'w'), ensure_ascii=False, indent=1)
    elif mu:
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


def chapter_meta(ep, plan, dur):
    """章节标记（播放器进度条上能看到章名）→ work/chapters.txt；预览版从成片转码，标记自动带过去"""
    cs = [(0.0 if i == 0 else c['t0'], c['name']) for i, c in enumerate(plan['chapters'])]
    ends = [t for t, _ in cs[1:]] + [dur]
    path = os.path.join(ep, 'work', 'chapters.txt')
    with open(path, 'w') as f:
        f.write(';FFMETADATA1\n')
        for (a, n), b in zip(cs, ends): f.write(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int(b * 1000)}\ntitle={n}\n')
    return path


def preview_audio(master, preview, akbps):
    """预览版音轨：低码率 AAC 会抬高真峰，逐级收紧限幅，直到实测 ≤ −1.5 dBTP；画面流直接拷贝"""
    for lim in (0.8, 0.7, 0.62, 0.55, 0.5):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', preview + '.v', '-i', master, '-map', '0:v', '-map', '1:a', '-map_chapters', '1', '-c:v', 'copy',
                        '-af', f'alimiter=limit={lim}:level=disabled:attack=1:release=50', '-c:a', 'aac', '-b:a', f'{akbps}k', '-movflags', '+faststart', preview], check=True)
        if ebur128(preview)['TP'] <= TARGET_TP: break
    else: raise SystemExit('预览版真峰压不下来')
    os.remove(preview + '.v')


def mux(ep, wav, name, plan):
    out_dir = os.path.join(ep, '成片'); os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(ep, 'work', 'video.mp4')
    master = os.path.join(out_dir, f'{name}.mp4')
    dur = float(json.load(open(os.path.join(ep, 'work', 'render.json')))['dur'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-i', chapter_meta(ep, plan, dur), '-map', '0:v', '-map', '1:a', '-map_chapters', '2', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest'] + (['-metadata', 'comment=' + plan['file_note']] if plan.get('file_note') else []) + ['-movflags', '+faststart', master], check=True)
    # 预览版：720p，按 30MB 上限反推码率（留 6% 余量），两遍编码保证码率准；音频 96k，超过 14 分钟的片子用 64k（把字节让给画面）；低码率 AAC 会把真峰值抬高约 1 dB，先过 −1.9 dBFS 限幅器（实测 TP −1.8 dBTP）
    akbps = 64 if dur > 840 else 96
    kbps = int((PREVIEW_MB * 8 * 1000 * 0.94) / dur - akbps)
    kbps = max(150, min(kbps, 4000))
    preview = os.path.join(out_dir, f'{name}_预览.mp4')
    plog = os.path.join(ep, 'work', 'x264_2pass')
    vargs = ['-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'slower', '-b:v', f'{kbps}k', '-pix_fmt', 'yuv420p', '-passlogfile', plog]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master] + vargs + ['-pass', '1', '-an', '-f', 'mp4', os.devnull], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master] + vargs + ['-pass', '2', '-an', '-f', 'mp4', preview + '.v'], check=True)
    preview_audio(master, preview, akbps)
    for f in os.listdir(os.path.join(ep, 'work')):
        if f.startswith('x264_2pass'): os.remove(os.path.join(ep, 'work', f))
    rep = dict(master=master, preview=preview, master_MB=round(os.path.getsize(master) / 2 ** 20, 1),
               preview_MB=round(os.path.getsize(preview) / 2 ** 20, 1), master_loud=ebur128(master), preview_loud=ebur128(preview),
               target=dict(I=TARGET_LUFS, TP=TARGET_TP))
    assert os.path.getsize(preview) < PREVIEW_MB * 1e6, '预览版超过 30MB（按 1 MB = 10^6 字节算）'
    json.dump(rep, open(os.path.join(ep, 'work', 'loudness.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


if __name__ == '__main__':
    ep = sys.argv[1].rstrip('/')
    wav, plan = mix(ep)
    mux(ep, wav, plan.get('name') or os.path.basename(ep), plan)
