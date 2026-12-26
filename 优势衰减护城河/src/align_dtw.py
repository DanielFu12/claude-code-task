"""补全整篇录音的逐字时间戳（第 08 期起）。

背景：Seed-TTS 整篇一次合成时，音频总是完整的，但逐字时间戳（subtitle）经常只返回前一部分
（第 08 期 3,300 字，12 条候选里时间戳全都不完整）。`tts_single.py` 需要逐字时间戳来切句、测音高。

做法（整篇录音本身不动，仍是一次合成、没有接缝）：
  1. 逐句单独合成一条“参考录音”（同音色、同语速；短文本的时间戳是完整的），按文本哈希缓存在 WORK/vo_ref/；
  2. 两边都算对数梅尔谱（10 毫秒一帧），逐句用子序列 DTW 在整篇录音里找到这句参考录音的位置，
     得到“参考录音时间 → 整篇录音时间”的映射，把参考录音的逐字时间搬过去；
  3. 服务已经返回的那部分时间戳用来验收：同一批字，DTW 推出的时间与服务给的时间相比，报告中位数 / 95% / 最大误差；
  4. 把补全后的逐字时间写回 vo_takes/<hash>.json（原文件另存 .partial.json），之后 `NOSYN=1 tts_single.py` 照常择优。

python3 src/align_dtw.py WORK [N=12]
"""
import sys, os, json, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, librosa, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SPEED
from tts import synth
from tts_chunks import TXT, WIDS

WORK = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 12
TK = os.path.join(WORK, 'vo_takes'); REF = os.path.join(WORK, 'vo_ref'); os.makedirs(REF, exist_ok=True)
IDS = WIDS + [l[0] for l in LINES]; TEXT = ''.join(TXT[i] for i in IDS)
SR = 16000; HOP = 160; FR = HOP / SR
PUNCT = set('，。、；：？！“”《》（）—…·,.;:?! ')


def voiced(c): return c not in PUNCT


def ref_line(lid):
    """一句的参考录音。时间戳缺得太多就从中间的标点拆成两半，分别合成再拼起来（第 18 期 o3：重取四次都缺一大半）"""
    try: return ref_text(TXT[lid], lid)
    except RuntimeError as err:
        t = TXT[lid]; cut = min([i + 1 for i, c in enumerate(t[:-1]) if c in '。；：，？！'], key=lambda i: (abs(i - len(t) / 2) - (12 if t[i - 1] in '。？！' else 0))); ws = []; ys = []; off = 0.0
        print('  ', err, '→ 拆成两半', file=sys.stderr)
        for j, part in enumerate((t[:cut], t[cut:])):
            m, w = ref_text(part, '%s.%d' % (lid, j)); y, _ = librosa.load(m, sr=SR, mono=True); ws += [[a, b + off, c + off] for a, b, c in w]; ys.append(y); off += len(y) / SR
        f = os.path.join(REF, hashlib.md5((t + '|join').encode()).hexdigest()[:12] + '.wav'); sf.write(f, np.concatenate(ys), SR); return f, ws


def ref_text(t, lid):
    h = hashlib.md5((t + '|ref|%s' % SPEED).encode()).hexdigest()[:12]
    mp3 = os.path.join(REF, h + '.mp3'); js = mp3.replace('.mp3', '.json')
    if not os.path.exists(js): json.dump(synth(t, mp3, tag='ref:' + lid, voice_settings={'speed': SPEED}), open(js, 'w'), ensure_ascii=False)
    w = json.load(open(js)); got = ''.join(x[0] for x in w)
    for _ in range(3):          # 第 16 期 p1：短句也会一个时间戳都不返回（音频正常），这种只重合成这一句参考录音
        if t.startswith(got) and len(got) >= 0.5 * len(t): break
        w = synth(t, mp3, tag='ref:' + lid, voice_settings={'speed': SPEED}); json.dump(w, open(js, 'w'), ensure_ascii=False); got = ''.join(x[0] for x in w)
    if len(got) >= 0.97 * len(t.replace(' ', '')): return mp3, w
    # 句尾缺时间戳（第 15 期 o2 三次都缺最后 7 个字）：音频完整，按波形把缺的字补在剩下的声音里，不重合成
    if not t.startswith(got) or len(got) < 0.5 * len(t): raise RuntimeError('参考录音时间戳缺得太多：' + lid)
    y, _ = librosa.load(mp3, sr=SR, mono=True); e = rms(y); thr = 0.12 * np.percentile(e, 95); last = max([x[2] for x in w if voiced(x[0])] or [0.0])
    v = np.flatnonzero(e > thr) * FR; end = float(v[-1]) if len(v) else len(y) / SR; st = onset(e, last, end, thr) or last + 0.05
    rest = t[len(got):]; n = max(1, sum(voiced(c) for c in rest)); k = 0; d = (end - st) / n; print('  参考录音 %s 补尾：%r %.2f–%.2f 秒' % (lid, rest, st, end), file=sys.stderr)
    for c in rest:
        if voiced(c): w.append([c, st + k * d, st + (k + 1) * d]); k += 1
        else: w.append([c, st + k * d, st + k * d])
    return mp3, w


def feat(y):
    m = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=400, hop_length=HOP, n_mels=40, fmin=60, fmax=7600)
    return np.log(m + 1e-6)


def rms(y):
    return librosa.feature.rms(y=y, frame_length=320, hop_length=HOP)[0]


def onset(e, t0, t1, thr, sil=True):
    """e：10 毫秒一帧的 RMS；在 [t0, t1] 内先等到一段 ≥80 毫秒的静音（sil=True），再找第一个连续 3 帧超过 thr 的时刻"""
    a, b = max(0, int(t0 / FR)), min(len(e) - 3, int(t1 / FR))
    quiet = 0 if sil else 99
    for i in range(a, b):
        if e[i] < thr: quiet += 1; continue
        if quiet >= 8 and e[i + 1] > thr and e[i + 2] > thr: return i * FR
        if quiet < 8: quiet = 0
    return None


def align_take(path_mp3, refs, partial):
    y, _ = librosa.load(path_mp3, sr=SR, mono=True); E = rms(y)
    F = feat(y); mu, sd = F.mean(1, keepdims=True), F.std(1, keepdims=True) + 1e-6; F = (F - mu) / sd
    # 起点：第一个发声字
    pos = next((a for w, a, b in partial if voiced(w)), 0.0) if partial else 0.0
    out = []
    for li, lid in enumerate(IDS):
        ry, rw = refs[lid]
        vw = [(w, a, b) for w, a, b in rw if voiced(w)]
        r0, r1 = max(0.0, vw[0][1] - 0.05), vw[-1][2] + 0.05
        R = feat(ry[int(r0 * SR):int(r1 * SR)]); R = (R - mu) / sd
        dur = r1 - r0; NR = R.shape[1]
        # 第 15 期 b6|b7、b9|b10：只拿本句去对，句尾会被拖进下一句的开头。后面接上“停顿 + 下一句开头 2.6 秒”一起对齐，句尾就被卡住了
        nxt = None
        if li + 1 < len(IDS):
            ny, nw = refs[IDS[li + 1]]; n0 = max(0.0, next(a for w, a, b in nw if voiced(w)) - 0.05)
            R2 = (feat(ny[int(n0 * SR):int((n0 + 2.6) * SR)]) - mu) / sd; sl = np.repeat(R[:, -1:], 30, axis=1); R = np.concatenate([R, sl, R2], 1)
        w0 = max(0.0, pos - 0.6); w1 = min(len(y) / SR, pos + dur * 1.35 + 5.5)
        W = F[:, int(w0 / FR):int(w1 / FR)]
        _, wp = librosa.sequence.dtw(X=R, Y=W, metric='cosine', subseq=True)
        wp = wp[::-1]
        h2 = wp[wp[:, 0] >= NR + 30]; nxt = float(h2[0, 1] * FR + w0) if len(h2) else None      # 下一句真正开口的位置
        wp = wp[wp[:, 0] < NR]; ri = wp[:, 0] * FR + r0; ti = wp[:, 1] * FR + w0
        # 同一参考帧对应多帧时取中位；保证单调
        u, idx = np.unique(ri, return_inverse=True)
        tm = np.array([np.median(ti[idx == k]) for k in range(len(u))]); tm = np.maximum.accumulate(tm)
        f = lambda t: float(np.interp(t, u, tm))
        last = None; line = []
        for w, a, b in rw:
            if voiced(w): na, nb = f(a), f(b); last = nb
            else: na = nb = last if last is not None else f(a)
            line.append([w, na, max(na, nb)])
        # 句首字：DTW 在句前停顿里容易把起点放晚（实测 0.15–0.5 秒）。用能量找整篇录音里这句的真实起音，
        # 再加上参考录音里“服务给的首字时间 − 起音”的差，重定首字起点
        er = rms(ry); ron = onset(er, 0, vw[0][2] + 0.3, 0.15 * np.percentile(er, 95), sil=False)
        fv = next(i for i, x in enumerate(line) if voiced(x[0]))
        lo = (pos + 0.03) if out else max(0.0, line[fv][1] - 1.0)
        ton = onset(E, lo, line[fv][1] + 0.4, 0.15 * np.percentile(E[int(lo / FR):int((lo + 4) / FR)], 95), sil=bool(out))
        if ron is not None and ton is not None:
            ns = ton + (vw[0][1] - ron)
            if line[fv][1] - ns > 0.35:      # 第 15 期 b7“换回来的，是人”：DTW 从逗号后面才对上，前半句被压成 0 秒 → 逗号前这几个字按参考录音的节奏从真正开口处排
                for j in range(fv, len(line)):
                    if not voiced(line[j][0]): break
                    o = rw[j][1] - rw[fv][1]; line[j][1] = ns + o; line[j][2] = ns + o + max(0.05, rw[j][2] - rw[j][1])
                for x in line[j:]: x[1] = max(x[1], line[j - 1][2]); x[2] = max(x[2], x[1])
            if abs(ns - line[fv][1]) > 0.04:
                line[fv][1] = ns; line[fv][2] = max(line[fv][2], ns + 0.04)
                for x in line[:fv]: x[1] = x[2] = ns
        out += [[w, round(a, 5), round(b, 5)] for w, a, b in line]
        pos = last if nxt is None else min(last, nxt)
    return out, len(y) / SR


def check(partial, full):
    """服务返回的那部分时间戳 vs DTW 推出的时间（按字序逐个对比发声字的起点）"""
    a = [x for x in partial if voiced(x[0])]; b = [x for x in full if voiced(x[0])]
    n = min(len(a), len(b)); err = []
    for i in range(n):
        if a[i][0] != b[i][0]: break
        err.append(abs(a[i][1] - b[i][1]))
    if not err: return None
    e = np.array(err); return len(e), float(np.median(e)), float(np.percentile(e, 95)), float(e.max())


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as ex: R = dict(zip(IDS, ex.map(ref_line, IDS)))
    refs = {lid: (librosa.load(m, sr=SR, mono=True)[0], w) for lid, (m, w) in R.items()}
    print('参考录音：%d 句，合计 %.1f 秒' % (len(refs), sum(len(v[0]) for v in refs.values()) / SR))
    for k in range(N):
        h = hashlib.md5((TEXT + '|%s|full|%d' % (SPEED, k)).encode()).hexdigest()[:12]
        mp3 = os.path.join(TK, h + '.mp3'); js = mp3.replace('.mp3', '.json'); pj = mp3.replace('.mp3', '.partial.json')
        if not (os.path.exists(mp3) and os.path.exists(js)): print('take %d 缺音频，跳过' % k); continue
        w = json.load(open(js))
        if os.path.exists(pj): w = json.load(open(pj))
        elif sum(len(x[0]) for x in w) >= 0.97 * len(TEXT): print('take %d 时间戳本来就完整' % k); continue
        full, dur = align_take(mp3, refs, w)
        c = check(w, full)
        if not os.path.exists(pj): json.dump(w, open(pj, 'w'), ensure_ascii=False)
        json.dump(full, open(js, 'w'), ensure_ascii=False)
        print('take %d：%.1f 秒；服务给了 %d/%d 字；验收 %s' % (k, dur, sum(len(x[0]) for x in w), len(TEXT),
              '%d 字，中位 %.3f 秒，95%% %.3f 秒，最大 %.3f 秒' % c if c else '无可比'))
