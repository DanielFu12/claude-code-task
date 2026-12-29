"""个别句子的逐字时间戳错位（字幕和画面会晚几秒）：按波形里的停顿重新排字。只改时间戳，不动声音。
python3 src/respace.py WORK 句 首字序-末字序:起:止 ...（字序从 0 数，含标点；标点不占时间）
第 01 期重做：q1 0-1:.30:.56 3-19:.84:3.34 21-33:3.58:5.52；d2 0-2:.46:.84 3-9:.96:2.04"""
import sys, json
W, k = sys.argv[1:3]
for f in ('vo.json', 'timeline.json'):
    p = '%s/%s' % (W, f); d = json.load(open(p)); o = d[k] if f == 'vo.json' else next(s for s in d['segs'] if s['id'] == k); C = o['chars']
    for q in sys.argv[3:]:
        r, a, b = q.split(':'); i, j = map(int, r.split('-')); a, b = float(a), float(b); I = [x for x in range(i, j + 1) if C[x][0].isalnum()]; w = (b - a) / len(I)
        for n, x in enumerate(I): C[x][1:] = [round(a + n * w, 3), round(a + (n + 1) * w, 3)]
        if j + 1 < len(C) and not C[j + 1][0].isalnum(): C[j + 1][1:] = [round(b, 3)] * 2
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=0 if f == 'vo.json' else 1)
print(k, [(c[0], c[1]) for c in C[:40]])
