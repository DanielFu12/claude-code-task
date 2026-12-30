"""把 tts_mid.py 补录的一句装进成片旁白：音高、响度按上下文同文差值对齐，按需加长句内停顿，让后面整体顺延“正好 SHIFT 秒”。
python3 src/mid_put.py WORK 句 k 半音 分贝 SHIFT 停顿位置词...      例：python3 src/mid_put.py work p6 0 1.05 .1 12.5 芒格说过 别人有的
SHIFT 取拍长（0.625 秒）和帧长的公倍数（2.5 的倍数），后面的配乐网格、画面、已渲好的分块就都能原样沿用，只需平移帧号。"""
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts_single import shift_line
W, L, k, st, g, SH = sys.argv[1:7]; cut = sys.argv[7:]; SR = 48000; D = '%s/vo_mid/%s_%s/' % (W, L, k)
V = json.load(open(W + '/vo.json')); m = json.load(open(D + 'meta.json'))[L]; x = shift_line(sf.read(D + L + '.wav')[0], SR, float(st)) * 10 ** (float(g) / 20)
old = V[L].get('adv', V[L]['dur']); need = old + float(SH) - m['dur']; assert 0 <= need < 1.2, need
C = m['chars']; txt = ''.join(c[0] for c in C); pos = []
for w in cut:
    i = txt.index(w); a, b = C[i - 2][2], C[i][1]; r = [np.sqrt(np.mean(x[int(q * SR):int((q + .02) * SR)] ** 2)) for q in np.arange(a, max(b - .02, a + .001), .01)]; pos.append((i, a + .01 * int(np.argmin(r)) + .01, 20 * np.log10(min(r) + 1e-9)))
e = need / len(cut)
for i, p, d in reversed(pos):
    q = int(p * SR); x = np.concatenate([x[:q], np.zeros(int(round(e * SR))), x[q:]]); n = int(.005 * SR); x[q - n:q] *= np.linspace(1, 0, n); s = q + int(round(e * SR)); x[s:s + n] *= np.linspace(0, 1, n)
    for c in C[i:]: c[1] = round(c[1] + e, 4); c[2] = round(c[2] + e, 4)
    m['speech'][1] += e; print('停顿处 %.2f 秒（底噪 %.0f dB）加长 %.2f 秒' % (p, d, e))
m['dur'] = old + float(SH); x = np.concatenate([x, np.zeros(SR)])[:int(round(m['dur'] * SR))]; m.pop('adv', None)
sf.write('%s/vo/%s.wav' % (W, L), x.astype(np.float32), SR); V[L] = {**V[L], **m}; V[L].pop('adv', None); json.dump(V, open(W + '/vo.json', 'w'), ensure_ascii=False, indent=0); print(L, m['dur'], m['speech'])
