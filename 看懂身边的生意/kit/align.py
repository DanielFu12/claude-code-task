"""补逐字时间戳：豆包服务偶尔只返回前一小段的逐字时间，录音却是完整的（长稿更常见）。这时不必重合成，
用本机的两个离线识别模型（同 kit/listen.py，不上传录音）给整段录音逐字对时间，写出 work/voice_align.json。
    python3 kit/align.py EP 录音.mp3 [服务给的部分时间戳.json]   # 有第三个参数就拿它校准，并报告误差
做法：按静音切成小段分别听写 → 听写结果按拼音跟脚本全文对齐 → 两个模型取平均 → 停顿后的第一个字、停顿前的最后一个字按音量修到真正开口 / 收声处。
"""
import difflib, json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice import script
SR = 16000; HOP = 0.01


def load16(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()


def loud(y):
    n = int(SR * HOP); w = int(SR * 0.03)
    e = np.convolve(y.astype(np.float64) ** 2, np.ones(w) / w, 'same')[::n]
    return 10 * np.log10(e + 1e-12)


def chunks(db, lo=6.0, hi=18.0, thr=-42.0):
    """在静音处下刀，每段约 6–18 秒"""
    q = db < thr; gaps = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * HOP >= 0.10: gaps.append(((i + j) / 2 * HOP, (j - i) * HOP))
            i = j
        else: i += 1
    out = []; a = 0.0; end = len(db) * HOP
    while end - a > hi:
        c = [g for g in gaps if a + lo <= g[0] <= a + hi] or [g for g in gaps if g[0] > a + 1][:1]
        if not c: break
        b = max(c, key=lambda g: g[1])[0]; out.append((a, b)); a = b
    return out + [(a, end)]


def heard(y, segs, models=('sv', 'pf')):
    from listen import recognizers
    R = recognizers(); H = {n: [] for n in models}
    for a, b in segs:
        for n in models:
            s = R[n].create_stream(); s.accept_waveform(SR, y[int(a * SR):int(b * SR)]); R[n].decode_stream(s)
            H[n] += [(c, ts + a) for w, ts in zip(s.result.tokens, s.result.timestamps) for c in w if '\u4e00' <= c <= '\u9fff']
    return H


def align(full, H):
    """→ {字下标: 开口秒}，full 是脚本全文"""
    from pypinyin import lazy_pinyin
    idx = [i for i, c in enumerate(full) if '\u4e00' <= c <= '\u9fff' or c == '〇']
    T = [full[i].replace('〇', '零') for i in idx]; py = lambda L: [lazy_pinyin(c)[0] for c in L]; pt = py(T); per = {}
    for n, h in H.items():
        ph = py([c for c, _ in h]); per[n] = {}
        for p, q, z in difflib.SequenceMatcher(None, pt, ph, False).get_matching_blocks():
            for j in range(z): per[n][idx[p + j]] = h[q + j][1]
    return idx, per


def main(ep, mp3, ref=None):
    words = words_for(''.join(l[2] for l in script(ep).LINES), mp3, ref)
    json.dump(words, open(os.path.join(ep, 'work', 'voice_align.json'), 'w'), ensure_ascii=False)
    return words


def words_for(full, mp3, ref=None):
    """一段文字 + 它的录音 → 逐字时间 [(字, 开口, 收声), ...]"""
    y = load16(mp3); db = loud(y); H = heard(y, chunks(db)); idx, per = align(full, H)
    off = {n: 0.0 for n in per}
    if ref:
        k = 0; rt = {}
        for w, s, e in ref:
            for j, ch in enumerate(w):
                p = full.find(ch, k)
                if 0 <= p - k <= 3: rt[p] = s + (e - s) * j / len(w); k = p + 1
        for n in per: off[n] = float(np.median([per[n][i] - rt[i] for i in per[n] if i in rt]))
    print('覆盖', {n: f'{len(v)}/{len(idx)}' for n, v in per.items()}, '系统偏差', {n: round(v, 3) for n, v in off.items()})
    t = {i: float(np.mean([per[n][i] - off[n] for n in per if i in per[n]])) for i in idx if any(i in per[n] for n in per)}
    far = [(i, full[i], round(per['sv'][i] - off['sv'] - per['pf'][i] + off['pf'], 2)) for i in idx if all(i in per[n] for n in per) and abs(per['sv'][i] - off['sv'] - per['pf'][i] + off['pf']) > 0.3]
    print('两个模型相差 > 0.3 秒的字：', len(far), far[:12])
    ks = sorted(t); T = np.maximum.accumulate(np.interp(idx, ks, [t[k] for k in ks]))
    quiet = db < -42.0; words = []
    def edges(a, b):
        """a–b 秒之间最长的安静段 → (收声, 开口)；短于 0.12 秒当作没有停顿"""
        i, e = int(a / HOP), min(int(b / HOP), len(quiet)); best = (0, None)
        while i < e:
            if quiet[i]:
                j = i
                while j < e and quiet[j]: j += 1
                if j - i > best[0]: best = (j - i, (i * HOP, j * HOP))
                i = j
            else: i += 1
        return best[1] if best[0] * HOP >= 0.12 else None
    S = list(T); E = [None] * len(idx)
    for k in range(len(idx) - 1):
        if idx[k + 1] - idx[k] == 1: E[k] = T[k + 1]; continue           # 中间没标点：连着读
        g = edges(T[k], T[k + 1] + 0.25)
        E[k], S[k + 1] = g if g else (T[k + 1], T[k + 1])
    last = np.where(~quiet)[0][-1] * HOP; E[-1] = max(last, S[-1] + 0.1)
    for k, i in enumerate(idx): words.append((full[i], round(float(S[k]), 3), round(float(max(E[k], S[k] + 0.03)), 3)))
    if ref:
        d = np.array([S[k] - rt[i] for k, i in enumerate(idx) if i in rt]); print('跟服务时间戳比：%d 字，中位 %.3f，90%% 在 ±%.3f 内，最大 %.3f' % (len(d), np.median(d), np.percentile(abs(d), 90), abs(d).max()))
    return words


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None)
