"""上一句结尾带着下一句开头的一两个字（“……有钱了。所以｜一样东西”）：把这一小截还给下一句，下一句提前同样的时长起播，后面所有时间点不变。
python3 src/head_back.py WORK 上一句 下一句 切点秒（上一句里、两个词之间的静音处） 字数
第 01 期重做：python3 src/head_back.py work p7 p8 24.20 2（“所以”后面有停顿，切点落在了停顿里；cut_check 只看波形查不出，逐字时间戳会倒退，逐句单独听写也能查出）"""
import sys, os, json, numpy as np, soundfile as sf
W, a, b, c, n = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]); P = lambda i: os.path.join(W, 'vo', i + '.wav')
v = json.load(open(W + '/vo.json')); t = json.load(open(W + '/timeline.json')); S = {s['id']: s for s in t['segs']}
if v[b].get('headback'): sys.exit('已修过')
x, sr = sf.read(P(a)); y, _ = sf.read(P(b)); k = int(c * sr); h = x[k:].copy(); x = x[:k].copy(); m = int(.01 * sr); h[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m); d = len(h) / sr
r = np.array([np.sqrt(np.mean(x[i:i + 480] ** 2)) for i in range(0, len(x) - 480, 480)]); e = (np.flatnonzero(r > 10 ** (-38 / 20))[-1] + 1) * 480 / sr
r = np.array([np.sqrt(np.mean(h[i:i + 480] ** 2)) for i in range(0, len(h) - 480, 480)]); on = np.flatnonzero(r > 10 ** (-38 / 20))[0] * 480 / sr
sf.write(P(a), x.astype(np.float32), sr); sf.write(P(b), np.concatenate([h, y]).astype(np.float32), sr)
for o in (v, S):
    o[a]['dur'] = c; o[a]['speech'][1] = round(e, 3); o[a]['chars'] = [[q, min(s, e), min(z, e)] for q, s, z in o[a]['chars']]
    o[b]['dur'] += d; o[b]['speech'] = [round(on, 3), o[b]['speech'][1] + d]; w = (d - on) / n
    o[b]['chars'] = [[q, round(on + i * w, 3), round(on + (i + 1) * w, 3)] if i < n else [q, round(max(d, s + d), 3), round(max(d, z + d), 3)] for i, (q, s, z) in enumerate(o[b]['chars'])]
v[b]['headback'] = 1; S[b]['start'] = round(S[b]['start'] - d, 4)
json.dump(v, open(W + '/vo.json', 'w'), ensure_ascii=False, indent=0); json.dump(t, open(W + '/timeline.json', 'w'), ensure_ascii=False, indent=1)
print(a, S[a]['dur'], S[a]['speech'], '|', b, S[b]['start'], S[b]['speech'], S[b]['chars'][:6])
