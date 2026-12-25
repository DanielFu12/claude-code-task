"""切点落在上一句尾音里：把下一句开头那一小截（尾音 + 停顿）还给上一句，并把下一句开头几个字的时间重新排到真正的起音之后。
python3 src/cut_fix.py WORK 上一句 下一句 挪动秒数 真正起音秒（挪动前的下一句里） 重排到第几个字
第 18 期：python3 src/cut_fix.py work c9 g1 0.40 0.54 6"""
import sys, json, os, numpy as np, soundfile as sf
W, a, b, d, on, k = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); p = os.path.join(W, 'vo.json'); v = json.load(open(p))
if v[b].get('cutfix'): sys.exit('已修过')
f = lambda i: os.path.join(W, 'vo', i + '.wav'); ya, sr = sf.read(f(a)); yb, _ = sf.read(f(b)); n = int(d * sr); h = yb[:n].copy(); m = int(.012 * sr); h[-m:] *= np.linspace(1, 0, m); r = yb[n:].copy(); r[:m] *= np.linspace(0, 1, m)
sf.write(f(a), np.concatenate([ya, h]).astype(np.float32), sr); sf.write(f(b), r.astype(np.float32), sr)
v[a]['dur'] += d; v[a]['speech'][1] += 0.12; v[b]['dur'] -= d; c = v[b]['chars']; t1 = c[k][1]; t0 = c[0][1]; q = (t1 - on) / (t1 - t0)
v[b]['chars'] = [[x, round((on + (s - t0) * q if i < k else s) - d, 3), round((on + (min(e, t1) - t0) * q if i < k else e) - d, 3)] for i, (x, s, e) in enumerate(c)]; v[b]['speech'] = [on - d, v[b]['speech'][1] - d]; v[b]['cutfix'] = 1
json.dump(v, open(p, 'w'), ensure_ascii=False, indent=0); print(a, v[a]['dur'], '|', b, v[b]['speech'], v[b]['chars'][:9])
