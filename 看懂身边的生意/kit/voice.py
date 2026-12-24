"""旁白：按章合成（豆包 Seed-TTS 3.0 刘飞，1.0 倍速；整篇一次合成会越念越高、越念越响，见 CLAUDE.md 三）→ 逐字时间戳 → work/timeline.json；并提供词锚点 WT()。

<集目录>/script.py 里 LINES = [(句号, 章号, 文本, 出处id), ...]；每句以 。？！ 结尾（拼接后不连读，时间戳不断）。
python3 kit/voice.py EP parts     # 按章合成并拼接（work/parts/ 里已有的章跳过；改了哪章就删哪章再跑）
python3 kit/voice.py EP drift     # 查声音有没有漂：每章音高、响度、声纹
python3 kit/voice.py EP synth     # 旧做法：整篇一次合成（只为重建 E01–E07 旧版保留）
python3 kit/voice.py EP check     # 录音与脚本逐字核对 + 语速
"""
import importlib.util, json, os, subprocess, sys
import numpy as np

LEAD = 0.6          # 旁白在画面第几秒开口


def script(ep):
    spec = importlib.util.spec_from_file_location('script', os.path.join(ep, 'script.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def synth(ep):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tts import synth as tts_synth
    S = script(ep); work = os.path.join(ep, 'work'); os.makedirs(work, exist_ok=True)
    for lid, _, txt, _ in S.LINES:
        assert txt[-1] in '。？！', f'{lid} 必须以句号/问号/叹号结尾'
    full = ''.join(l[2] for l in S.LINES)
    mp3 = os.path.join(work, 'voice.mp3'); aj = os.path.join(work, 'voice_align.json')
    if not os.path.exists(mp3):
        import tts as _tts
        _tts.LEDGER = os.path.join(work, 'tts_usage.tsv')
        words = tts_synth(full, mp3, tag='voice:' + os.path.basename(os.path.abspath(ep)), **getattr(S, 'TTS_EXTRA', {}))
        # 服务偶尔只返回前一段的逐字时间（音频是完整的）：长稿更常见，S01E03 第四版两次都这样：覆盖不全就用 kit/align.py 补
        said = sum(len(w.strip()) for w, _, _ in words if w.strip() not in '，。？！、：；')
        need = sum(1 for c in full if c not in '，。？！、：；“”《》')
        if said < need * 0.98:
            print(f'逐字时间只覆盖 {said}/{need} 字，用本机识别模型补（kit/align.py）')
            json.dump(words, open(os.path.join(work, 'voice_align_partial.json'), 'w'), ensure_ascii=False)
            import align
            align.main(ep, mp3, words)
        else:
            json.dump(words, open(aj, 'w'), ensure_ascii=False)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', os.path.join(work, 'voice_raw.wav')], check=True)
    build_timeline(ep)


GAP = 0.45          # 两章之间的自然间隔（秒）；再长的停顿由 PAUSES 加
TAKES = 6           # 每章最多录几遍
BASE = dict(f0=126.0, st=0.8, sim=0.955, span=1.6)     # 声音基准：音高中位数 126 Hz（刘飞音色刚开口时的平常高度）±0.8 半音；声纹相似度下限；一章内三段音高差上限（半音）
SPK_MODEL = os.environ.get('SPK_MODEL', os.path.expanduser('~/.cache/kandong_asr/campplus.onnx'))   # 3D-Speaker CAM++ 声纹模型（28MB，不入库，首次运行自动下载）
SPK_URL = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx'


def voice_print(path, a=None, b=None):
    """一段录音 → 音高中位数（Hz）、起伏（半音标准差）、声纹向量"""
    import librosa, sherpa_onnx as so
    if not os.path.exists(SPK_MODEL):
        os.makedirs(os.path.dirname(SPK_MODEL), exist_ok=True); subprocess.run(['curl', '-sSLf', '-o', SPK_MODEL + '.part', SPK_URL], check=True); os.replace(SPK_MODEL + '.part', SPK_MODEL)
    y, sr = librosa.load(path, sr=16000)
    if a is not None: y = y[int(a * sr):int(b * sr)]
    f = librosa.yin(y, fmin=70, fmax=320, sr=sr, frame_length=1024, hop_length=160); e = librosa.feature.rms(y=y, frame_length=1024, hop_length=160)[0]
    n = min(len(f), len(e)); v = f[:n][e[:n] > e.max() * 0.06]; m = float(np.median(v))
    X = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=SPK_MODEL, num_threads=1)); st = X.create_stream(); st.accept_waveform(sr, y); st.input_finished()
    z = np.array(X.compute(st)); return dict(f0=m, sd=float(np.std(12 * np.log2(v / m))), emb=[round(float(q), 5) for q in z / np.linalg.norm(z)])


def chapter_print(mp3):
    D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout)
    t = [voice_print(mp3, D * i / 3, D * (i + 1) / 3)['f0'] for i in range(3)]
    return dict(voice_print(mp3), thirds=t, span=12 * float(np.log2(max(t) / min(t))))


def pick(d, chs, txt):
    """每章挑离基准最近的一遍 → {章: (第几遍, 偏离分)}；偏离分 ≤ 1 算合格"""
    import glob
    C = {c: [(int(p.split('.')[-2]), json.load(open(p))) for p in glob.glob(f'{d}/{c}.*.json')] for c in chs}
    C = {c: [(k, o['feat']) for k, o in v if o['text'] == txt[c]] for c, v in C.items()}
    off = lambda f: abs(12 * np.log2(f['f0'] / BASE['f0'])) / BASE['st']
    core = [np.array(f['emb']) for v in C.values() for _, f in v if off(f) <= 1] or [np.array(f['emb']) for v in C.values() for _, f in v]
    ref = np.mean(core, 0); ref /= np.linalg.norm(ref)
    cost = lambda f: max(off(f), (1 - float(np.dot(f['emb'], ref))) / (1 - BASE['sim'])) + 0.5 * max(0, f.get('span', 0) / BASE['span'] - 1)
    # 逐章动态规划：自身偏离分 + 和上一章接缝处的音高差（半音），取总和最小的一串
    jump = lambda f, g: abs(12 * np.log2(g['thirds'][0] / f['thirds'][2])); T = []
    for c in chs:
        V = [(k, f, cost(f)) for k, f in C[c]]; V = [v for v in V if v[2] <= 1.05] or [min(V, key=lambda v: v[2])]
        T.append([(k, f, x, *(min((q[3] + jump(q[1], f), i) for i, q in enumerate(T[-1])) if T else (0.0, None))) for k, f, x in V])
        T[-1] = [(k, f, x, w + x, i) for k, f, x, w, i in T[-1]]
    i = min(range(len(T[-1])), key=lambda j: T[-1][j][3]); out = {}
    for c, row in zip(reversed(chs), reversed(T)): k, _, x, _, prev = row[i]; out[c] = (k, x); i = prev
    return {c: out[c] for c in chs}


def drift(ep):
    """拼好的旁白逐章（长章再分前后两半）查音高和声纹；相邻两段差 > 1.6 半音或整体最高最低差 > 2.4 半音算不合格"""
    L = TL(ep).d['lines']; wav = os.path.join(ep, 'work', 'voice.wav'); R = []
    for c in dict.fromkeys(l['ch'] for l in L):
        k = [l for l in L if l['ch'] == c]; h = len(k) // 2
        for n, g in (('前', k[:h]), ('后', k[h:])): R.append((c + n, voice_print(wav, max(0, g[0]['start'] - LEAD), g[-1]['end'] - LEAD)))
    ref = np.mean([f['emb'] for _, f in R], 0); ref /= np.linalg.norm(ref); st = [12 * np.log2(f['f0'] / R[0][1]['f0']) for _, f in R]
    for (n, f), x in zip(R, st): print(n, '音高 %.0f Hz（%+.1f 半音）起伏 %.1f 声纹 %.3f' % (f['f0'], x, f['sd'], np.dot(f['emb'], ref)))
    j = max(abs(np.diff(st))); w = max(st) - min(st); ok = j <= 1.6 and w <= 2.4
    print(('✓' if ok else '✗') + f' 相邻最大跳变 {j:.1f} 半音，全片高低差 {w:.1f} 半音'); return ok



def even_out(Y, sr, ref):
    """各章之间抹平音色和响度，不碰句子里的轻重：① 每章的长时频谱往全片中位数靠（只修七成，每个频段最多 ±2.5 dB）；
    ② 章内响度约 6 秒平滑后拉到 ref（最多 ±2 dB）。合成每章都是开头轻、结尾响，直接拼会在章节交界处掉 1.7 dB（S01E03）。"""
    import pyloudnorm as pyln
    from scipy.signal import welch, firwin2, fftconvolve
    from scipy.ndimage import gaussian_filter1d
    F = np.array([80, 170, 300, 550, 1000, 1800, 3000, 4500, 6500, 11000]); cen = np.sqrt(F[1:] * F[:-1]); P = []
    for y in Y:
        f, p = welch(y, sr, nperseg=4096); b = np.array([10 * np.log10(p[(f >= a) & (f < c)].sum() + 1e-15) for a, c in zip(F, F[1:])]); P.append(b - b[2:4].mean())
    med = np.median(P, 0); out = []; meter = pyln.Meter(sr)
    for y, b in zip(Y, P):
        eq = np.clip(0.7 * (med - b), -2.5, 2.5); fx = np.concatenate([[0], cen, [sr / 2]]); gx = np.concatenate([[0], eq, [0]])
        fr = np.linspace(0, sr / 2, 513); h = firwin2(1025, fr, 10 ** (np.interp(np.log(fr + 40), np.log(fx + 40), gx) / 20), fs=sr)
        z = fftconvolve(y, h, 'same'); z *= 10 ** ((ref - meter.integrated_loudness(z)) / 20)
        k = z
        for flt in meter._filters.values(): k = flt.apply_filter(k)
        hop = int(0.1 * sr); e = np.array([np.mean(k[i:i + 4 * hop] ** 2) for i in range(0, len(k), hop)]); on = (10 * np.log10(e + 1e-12) - 0.691) > ref - 10
        loc = -0.691 + 10 * np.log10(gaussian_filter1d(e * on, 60, mode='constant') / np.maximum(gaussian_filter1d(on.astype(float), 60, mode='constant'), 1e-6) + 1e-12)
        g = np.clip(ref - loc, -2, 2); out.append(z * 10 ** (np.interp(np.arange(len(z)), np.arange(len(g)) * hop, g) / 20))
    return out


def synth_parts(ep):
    """每章一次请求 → 剪掉头尾空白、响度对齐 → 拼成 voice_raw.wav + voice_align.json。每章都从同一个起点开口，声音不会越念越高。"""
    import concurrent.futures as cf, align, pyloudnorm as pyln, soundfile as sf, tts as _tts
    S = script(ep); work = os.path.join(ep, 'work'); d = os.path.join(work, 'parts'); os.makedirs(d, exist_ok=True)
    _tts.LEDGER = os.path.join(work, 'tts_usage.tsv')
    chs = list(dict.fromkeys(l[1] for l in S.LINES)); txt = {c: ''.join(l[2] for l in S.LINES if l[1] == c) for c in chs}
    def one(job):
        c, k = job; mp3, js = f'{d}/{c}.{k}.mp3', f'{d}/{c}.{k}.json'
        if os.path.exists(js) and json.load(open(js))['text'] == txt[c]: return
        w = _tts.synth(txt[c], mp3, tag=f'voice-{c}.{k}:' + os.path.basename(os.path.abspath(ep)), **getattr(S, 'TTS_EXTRA', {}))
        json.dump(dict(text=txt[c], words=w, feat=chapter_print(mp3)), open(js, 'w'), ensure_ascii=False)
    todo = list(chs); best = {}
    for k in range(1, TAKES + 1):                  # 只给还不合格的章补录
        with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, [(c, k) for c in todo]))
        best = pick(d, chs, txt); todo = [c for c in chs if best[c][1] > 1.05]
        print(f'第 {k} 遍后还不合格：', {c: round(best[c][1], 2) for c in todo})
        if not todo: break
    sr = 48000; meter = pyln.Meter(sr); A = {}
    for c in chs:
        src = f'{d}/{c}.{best[c][0]}'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{src}.mp3', '-ar', str(sr), '-ac', '1', f'{d}/{c}.wav'], check=True)
        y, _ = sf.read(f'{d}/{c}.wav'); w = json.load(open(f'{src}.json'))['words']
        w = align.words_for(txt[c], f'{src}.mp3', w)         # 服务的逐字时间在“二〇二五”“一亿五千万”这类数字处会差到 1 秒，一律用本机识别模型重新对齐
        db, st = _db(y, sr); on = np.where(db > -45)[0]; a, b = max(0, on[0] * st - 0.04), min(len(y) / sr, on[-1] * st + 0.12)
        A[c] = (y[int(a * sr):int(b * sr)], [(x, s - a, min(e, b) - a) for x, s, e in w])
    ref = np.median([meter.integrated_loudness(A[c][0]) for c in chs]); out, words, t = [], [], 0.0
    Y = dict(zip(chs, even_out([A[c][0] for c in chs], sr, ref)))
    for c in chs:
        w = A[c][1]; g = ref - meter.integrated_loudness(A[c][0]); fd = int(0.01 * sr); y = Y[c].copy()
        y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
        words += [(x, round(s + t, 3), round(e + t, 3)) for x, s, e in w]; out += [y, np.zeros(int(GAP * sr))]; t += (len(y) + int(GAP * sr)) / sr
        print(c, f'{len(y) / sr:.1f}s 响度修正 {g:+.1f} dB')
    sf.write(os.path.join(work, 'voice_raw.wav'), np.concatenate(out), sr, subtype='PCM_24')
    json.dump(words, open(os.path.join(work, 'voice_align.json'), 'w'), ensure_ascii=False)
    build_timeline(ep)


def _db(raw, sr, step=0.01, win=0.03):
    m = raw if raw.ndim == 1 else raw.mean(1); h = int(step * sr); w = int(win * sr)
    e = np.convolve(m.astype(np.float64) ** 2, np.ones(w) / w, 'same')[::h]
    return 10 * np.log10(e + 1e-12), step


def quiet_point(raw, sr, a, b, thr=-42.0):
    """原始音频 a–b 秒之间最长一段安静处的中点。TTS 的字时间戳偶尔比声音早收几百毫秒，直接取中点会切进尾音（S01E06 L102）。"""
    db, st = _db(raw[int(a * sr):int(b * sr)], sr); q = db < thr
    best = (0, None); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > best[0]: best = (j - i, (i + j) / 2)
            i = j
        else: i += 1
    k = best[1] if best[1] is not None else int(np.argmin(db))
    return a + k * st


def fix_times(lines, raw, sr, ct_fix):
    """script.py 的 CT_FIX = {句号: (起始字下标, [每个字推迟的秒数])}：TTS 时间戳有误的字，按 kit/listen.py 听写出来的时间改正。"""
    for l in lines:
        if l['id'] in ct_fix:
            i, ds = ct_fix[l['id']]
            for j, d in enumerate(ds): l['ct'][i + j] += d
            for j in range(i + len(ds), len(l['ct'])): l['ct'][j] = max(l['ct'][j], l['ct'][j - 1] + 0.02)
            l['end'] = max(l['end'], l['ct'][-1] + 0.12)


def build_timeline(ep):
    S = script(ep); work = os.path.join(ep, 'work')
    words = json.load(open(os.path.join(work, 'voice_align.json')))
    full = ''.join(l[2] for l in S.LINES)
    t_char = [None] * len(full); p = 0; miss = 0
    for w, st, en in words:
        w = w.strip()
        if not w: continue
        k = full.find(w[0], p)
        if k < 0 or k - p > 6: miss += 1; continue
        for j, ch in enumerate(w):
            if k + j < len(full): t_char[k + j] = st + (en - st) * j / max(len(w), 1)
        p = k + len(w)
    # 缺时间的字（极少）按前后插值
    idx = [i for i, v in enumerate(t_char) if v is not None]
    t_char = list(np.interp(range(len(full)), idx, [t_char[i] for i in idx]))
    lines = []; o = 0
    for lid, ch, txt, src in S.LINES:
        ct = [t_char[o + i] for i in range(len(txt))]
        end = max(e for (w, s, e) in words if s <= t_char[o + len(txt) - 1] + 0.01)
        lines.append(dict(id=lid, ch=ch, text=txt, src=src, start=ct[0], end=end, ct=ct)); o += len(txt)
    # 呼吸停顿（script.py 的 PAUSES = {句号: 秒}）：在这句和下一句之间的停顿中点插入静音，只加留白、不改语速
    import soundfile as sf
    raw, sr = sf.read(os.path.join(work, 'voice_raw.wav'))
    fix_times(lines, raw, sr, getattr(S, 'CT_FIX', {}))
    pauses = getattr(S, 'PAUSES', {}); segs = []; prev = 0; shift = 0.0; cuts = []
    for k, l in enumerate(lines):
        l['start'] += shift + LEAD; l['end'] += shift + LEAD; l['ct'] = [round(c + shift + LEAD, 3) for c in l['ct']]
        l['start'] = round(l['start'], 3); l['end'] = round(l['end'], 3)
        add = pauses.get(l['id'], 0.0)
        if add and k + 1 < len(lines):
            cut = quiet_point(raw, sr, l['end'] - shift - LEAD, lines[k + 1]['start'])   # 两句之间最静的一处（不能落在尾音上）
            i = int(round(cut * sr)); segs += [raw[prev:i], np.zeros(int(round(add * sr)))]; prev = i
            cuts.append((l['id'], round(cut + shift + LEAD, 3), add)); shift += add
    segs.append(raw[prev:])
    assert set(pauses) <= {l['id'] for l in lines}, '呼吸停顿里有不存在的句号'
    sf.write(os.path.join(work, 'voice.wav'), np.concatenate(segs).astype(np.float32), sr, subtype='PCM_24')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                os.path.join(work, 'voice.wav')], capture_output=True, text=True).stdout)
    tl = dict(lead=LEAD, voice_dur=dur, lines=lines, miss_tokens=miss, pauses=cuts, pause_total=round(shift, 2))
    json.dump(tl, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    print('timeline', len(lines), 'lines; voice', round(dur, 2), 's; unmatched tokens', miss, '; pauses +%.1fs' % shift)


class TL:
    """分镜用：S(句) 开口时刻、E(句) 说完时刻、WT(句, 词) 这个词开口的时刻（词必须在该句里，否则报错）"""

    def __init__(self, ep):
        self.d = json.load(open(os.path.join(ep, 'work', 'timeline.json')))
        self.L = {l['id']: l for l in self.d['lines']}

    def S(self, i): return self.L[i]['start']
    def E(self, i): return self.L[i]['end']

    def WT(self, i, word, nth=0):
        l = self.L[i]; k = -1
        for _ in range(nth + 1):
            k = l['text'].find(word, k + 1)
            if k < 0: raise KeyError(f'词锚点缺失：{i} 里没有「{word}」')
        return l['ct'][k]

    @property
    def end(self):
        return self.d['lines'][-1]['end']


def check(ep):
    S = script(ep); work = os.path.join(ep, 'work')
    words = json.load(open(os.path.join(work, 'voice_align.json')))
    said = ''.join(w for w, _, _ in words)
    full = ''.join(l[2] for l in S.LINES)
    strip = lambda s: ''.join(c for c in s if c not in '，。？！；：、“”‘’《》「」（）,.?!;: ')
    a, b = strip(said), strip(full)
    import difflib
    r = difflib.SequenceMatcher(None, a, b).ratio()
    tl = json.load(open(os.path.join(work, 'timeline.json')))
    span = tl['lines'][-1]['end'] - tl['lines'][0]['start'] - tl.get('pause_total', 0)
    n = len(b)
    print(f'逐字一致率 {r:.4f}；正文 {n} 字；开口到收尾 {span:.1f} 秒；语速 {n / span * 60:.0f} 字/分钟（含合成时的句间停顿，不含后加的呼吸停顿 {tl.get("pause_total", 0)} 秒）')
    if r < 0.999:
        for op in difflib.SequenceMatcher(None, a, b).get_opcodes():
            if op[0] != 'equal': print('  差异', op, a[op[1]:op[2]], '→', b[op[3]:op[4]])
    return r


if __name__ == '__main__':
    ep, cmd = sys.argv[1], sys.argv[2]
    {'synth': synth, 'parts': synth_parts, 'drift': drift, 'check': check, 'timeline': build_timeline}[cmd](ep)
