"""听写核对：用两个离线语音识别模型（SenseVoice、Paraformer，本机运行，不上传录音）把成品旁白逐句听写一遍，跟脚本比读音。
    python3 kit/listen.py EP
报三件事：① 两个模型都听出跟脚本不同的地方（按拼音比，同音字不算）；② 字时间戳和实际声音差 0.22 秒以上的字（写进 script.py 的 CT_FIX）；
③ 呼吸停顿的切点是不是落在声音上（会卡顿）。依赖：pip install sherpa-onnx pypinyin librosa；模型首次运行时下载到 ~/.cache/kandong_asr（约 470MB，不入库）。"""
import difflib, json, os, re, sys, urllib.request
import numpy as np

HF = 'https://huggingface.co/csukuangfj/'
MODELS = {'sv': HF + 'sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/resolve/main/', 'pf': HF + 'sherpa-onnx-paraformer-zh-2023-09-14/resolve/main/'}
CACHE = os.environ.get('KANDONG_ASR', os.path.expanduser('~/.cache/kandong_asr'))


def recognizers():
    import sherpa_onnx as so
    os.makedirs(CACHE, exist_ok=True)
    for n, u in MODELS.items():
        for src, dst in (('model.int8.onnx', n + '.onnx'), ('tokens.txt', n + '.txt')):
            f = os.path.join(CACHE, dst)
            if not os.path.exists(f): urllib.request.urlretrieve(u + src, f + '.part'); os.rename(f + '.part', f)
    P = lambda x: os.path.join(CACHE, x)
    return {'sv': so.OfflineRecognizer.from_sense_voice(model=P('sv.onnx'), tokens=P('sv.txt'), num_threads=4, language='zh', use_itn=False),
            'pf': so.OfflineRecognizer.from_paraformer(paraformer=P('pf.onnx'), tokens=P('pf.txt'), num_threads=4)}


def main(ep):
    import librosa
    from pypinyin import lazy_pinyin
    y, sr = librosa.load(os.path.join(ep, 'work', 'voice.wav'), sr=16000)
    tl = json.load(open(os.path.join(ep, 'work', 'timeline.json'))); L, LD = tl['lines'], tl['lead']; R = recognizers()
    cl = lambda s: re.sub(r'[^\u4e00-\u9fff]', '', s.replace('〇', '零'))
    miss, off = [], {}
    for k, l in enumerate(L):
        a = max(0.0, l['start'] - LD - 0.12); b = l['end'] - LD + 0.9
        if k + 1 < len(L): b = min(b, L[k + 1]['start'] - LD - 0.05)
        t = cl(l['text']); pt = lazy_pinyin(t); T = l['text'].replace('〇', '零'); diff = {}
        for n, r in R.items():
            s = r.create_stream(); s.accept_waveform(sr, y[int(a * sr):int(b * sr)]); r.decode_stream(s)
            H = [(c, ts + a + LD) for w, ts in zip(s.result.tokens, s.result.timestamps) for c in w if '\u4e00' <= c <= '\u9fff']
            h = ''.join(c for c, _ in H)
            diff[n] = [(t[p:q], h[u:v]) for o, p, q, u, v in difflib.SequenceMatcher(None, pt, lazy_pinyin(h), False).get_opcodes() if o != 'equal']
            for p, q, z in difflib.SequenceMatcher(None, T, h, False).get_matching_blocks():
                for j in range(z): off.setdefault((k, p + j), {})[n] = H[q + j][1] - l['ct'][p + j]
        if all(diff.values()): miss.append((l['id'], diff))
    med = {n: float(np.median([v[n] for v in off.values() if n in v])) for n in R}
    late = []
    for (k, i), v in sorted(off.items()):
        e = [v[n] - med[n] for n in v]
        if len(e) == 2 and min(map(abs, e)) > 0.22 and e[0] * e[1] > 0: late.append((L[k]['id'], i, L[k]['text'][i], [round(float(x), 2) for x in e]))
    db = lambda t: 20 * np.log10(np.sqrt((y[max(0, int(t * sr)):int(t * sr) + 320] ** 2).mean()) + 1e-6)
    clip = [(lid, round(c, 2), round(float(db(c - LD - 0.022)))) for lid, c, add in tl['pauses'] if db(c - LD - 0.022) > -40]
    print(f'听写 {len(L)} 句；两个模型都不符：{len(miss)} 句'); [print('  ', *m) for m in miss]
    print(f'比对时间 {len(off)} 字；偏差 > 0.22s：{len(late)} 字'); [print('  ', *m) for m in late]
    print(f'呼吸停顿 {len(tl["pauses"])} 处；切在声音上：{len(clip)} 处', *clip)
    return not (late or clip)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
