"""旁白：整篇一次合成（豆包 Seed-TTS 3.0 刘飞，1.0 倍速）→ 逐字时间戳 → work/timeline.json；并提供词锚点 WT()。

<集目录>/script.py 里 LINES = [(句号, 章号, 文本, 出处id), ...]；每句以 。？！ 结尾（拼接后不连读，时间戳不断）。
python3 kit/voice.py EP synth     # 合成（已存在则跳过；改稿后删 work/voice.mp3 再跑）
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
    {'synth': synth, 'check': check, 'timeline': build_timeline}[cmd](ep)
