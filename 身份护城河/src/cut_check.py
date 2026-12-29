"""切句体检（不依赖逐字时间戳，只看波形）：python3 src/cut_check.py WORK [WORK2 ...]
第 10 期 2:10 的教训：TTS 给 p7 句尾“分寸”的时间戳被压扁，切点落在“寸”里，后半截被切到 a1 开头，隔着章节留白才冒出来
（听起来“收得有没有分……（停顿）……寸？第一个问题”）。fix_tail（要求 ≥0.1 秒静音）和 leak 检查（只看首字时间戳之前）
都依赖时间戳，一起漏检。这里只看两句交界两侧的能量：
  · 交界处切在声音里：上一句最后 60 毫秒和下一句开头 60 毫秒都有声音（> -38 dB）；
  · 下一句开头先有一小截声音（≤0.45 秒），再有一段变弱（比后面的正文低 ≥10 dB、≥40 毫秒），然后才是正文——上一句的尾巴。
交界处插了留白（BREAK 或章节停顿）时，这两种都会被听成“字断了 / 冒出半个字”，必须修。"""
import sys, os, json
import numpy as np, soundfile as sf

def env(x, sr, hop=0.01, win=0.02):
    h, w = int(sr * hop), int(sr * win)
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + w] ** 2)) + 1e-9) for i in range(0, max(1, len(x) - w), h)])

def load(work, lid):
    f = os.path.join(work, 'vo', lid + '.wav')
    if not os.path.exists(f): return None
    x, sr = sf.read(f)
    return env(x.mean(1) if x.ndim > 1 else x, sr)

def tailpiece(e):
    """开头有没有“一小截声音 + 低谷 + 正文”"""
    h = e[:70]
    if len(h) < 20 or h[:3].max() <= -38: return None
    i = 0
    while i < len(h) and h[i] > -38 and not (i > 2 and h[i] < h[:i].max() - 10): i += 1
    if i > 45 or i >= len(h): return None
    rest = h[i:]
    body = rest.max()
    j = 0
    while j < len(rest) and rest[j] < body - 10: j += 1
    if j >= 4 and j < len(rest): return (i / 100, j / 100)
    return None

OKAY = {'m5|m6'}   # 第 01 期重做：m6 开头“既”的起音从 −72 dB 平滑升到 −15 dB，不是上一句的尾巴（波形逐 5 毫秒复核过）


def check(work):
    vo = json.load(open(os.path.join(work, 'vo.json')))
    tl = json.load(open(os.path.join(work, 'timeline.json')))
    segs = tl['segs']; ids = [s['id'] for s in segs]
    bad = []
    for k in range(1, len(ids)):
        a, b = ids[k - 1], ids[k]
        ea, eb = load(work, a), load(work, b)
        if ea is None or eb is None or a + '|' + b in OKAY: continue
        gap = segs[k]['start'] - (segs[k - 1]['start'] + segs[k - 1]['dur'])
        end, beg = ea[-6:].max(), eb[:6].max()
        tp = tailpiece(eb)
        if end > -38 and beg > -38:
            bad.append((a + '|' + b, '交界切在声音里', '尾 %.0f dB / 头 %.0f dB，中间留白 %.2fs' % (end, beg, gap)))
        elif tp:
            bad.append((a + '|' + b, '下一句开头有上一句的尾巴', '开头 %.2fs 声音 + %.2fs 低谷，留白 %.2fs' % (tp[0], tp[1], gap)))
    for i in ids:          # 逐字时间戳倒退 / 为负 = 开头的字被切到了上一句（第 01 期重做：“所以”后面有停顿，切点落在停顿里，波形上看不出来）
        c = vo[i].get('chars') or []
        if any(x[1] < -0.05 for x in c[:8]): bad.append((i, '开头的字可能留在了上一句', ''.join(x[0] for x in c[:6])))
        d = [x for x in c if '\u4e00' <= x[0] <= '\u9fff']          # 时间戳挤成一团 = 错位，字幕会晚（用 src/respace.py 按停顿重排）
        for j in range(len(d) - 6):
            if d[j + 6][1] - d[j][1] < 0.45 and c.index(d[j + 6]) - c.index(d[j]) < 10: bad.append((i, '逐字时间戳挤在一起', ''.join(x[0] for x in d[j:j + 7]))); break
    return bad

def clips(work, out=None):
    """把每个插了留白的交界（前一句最后 2 秒 + 留白 + 后一句开头 2 秒）连成一条，供人耳逐个交界听（中间隔 1 秒静音）"""
    import subprocess
    tl = json.load(open(os.path.join(work, 'timeline.json'))); segs = tl['segs']; parts = []; sr = None
    for k in range(1, len(segs)):
        a, b = segs[k - 1], segs[k]; gap = b['start'] - (a['start'] + a['dur'])
        if gap < 0.2: continue
        fa, fb = os.path.join(work, 'vo', a['id'] + '.wav'), os.path.join(work, 'vo', b['id'] + '.wav')
        if not (os.path.exists(fa) and os.path.exists(fb)): continue
        xa, sr = sf.read(fa); xb, _ = sf.read(fb)
        if xa.ndim > 1: xa = xa.mean(1)
        if xb.ndim > 1: xb = xb.mean(1)
        parts += [xa[-int(2 * sr):], np.zeros(int(gap * sr)), xb[:int(2 * sr)], np.zeros(int(1.0 * sr))]
    if not parts: return
    out = out or os.path.join(work, '交界试听.mp3'); tmp = out + '.wav'
    sf.write(tmp, np.concatenate(parts), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-b:a', '128k', out]); os.remove(tmp)
    print('交界试听：', out, '（%d 处带留白的交界）' % (len(parts) // 4))


if __name__ == '__main__':
    tot = 0
    if '--clips' in sys.argv:
        sys.argv.remove('--clips')
        for w in sys.argv[1:]: clips(w)
    for w in sys.argv[1:]:
        b = check(w); tot += len(b)
        print('==', w, '切句问题 %d 处' % len(b))
        for r in b: print('  ', *r)
    sys.exit(1 if tot else 0)
