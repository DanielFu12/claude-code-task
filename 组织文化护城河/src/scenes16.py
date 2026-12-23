# 第 16 期分镜（由 video.py exec 载入，共用其全部函数）；按章节分在 s16_a / s16_b / s16_c / s16_d
for _n in ('s16_base', 'ensemble', 's16_a', 's16_b', 's16_c', 's16_d'):
    _p = os.path.join(_D, _n + '.py')
    if os.path.exists(_p): exec(compile(open(_p, encoding='utf-8').read(), _n + '.py', 'exec'))

SC = []
def add(fn, s0): SC.append([s0, None, fn])
def gap0(lid): return (tl.E(PREV[lid]) + tl.T(lid)) / 2
_ids = [s['id'] for s in tl.d['segs']]; PREV = {b: a for a, b in zip(_ids, _ids[1:])}
for _i in _ids:
    _f = globals().get('s_' + _i)
    if _f is None: continue          # v2–v6 与 v1 同一张清单
    add(_f, 0.0 if _i == 'o1' else HIT['title'] + 2.75 if _i == 'p1' else gap0(_i))
SC.append([HIT['title'], None, s_title]); SC.sort(key=lambda s: s[0])
SC = [(s[0], (SC[i + 1][0] if i + 1 < len(SC) else TOTAL), s[2]) for i, s in enumerate(SC)]
