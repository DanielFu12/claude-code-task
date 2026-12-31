"""文件原页镜头各自取自哪一份文件（供 make_docs.py 列来源）"""
import re
S = open('src/make_doc.py').read()
def _src(x):
    m = re.search(r"\b" + re.escape(x) + r"=\('(k?\d{4})'", S); return m and m[1]
def name(y): return f'{y[1:]} 年年报' if y.startswith('k') else f'{y} 年致股东信'
def uniq(L):
    miss = [x for x in L if not _src(x)]
    if miss: print('原页不在 make_doc.py 清单（提议书、报表）', miss)
    return sorted({_src(x) for x in L if _src(x)}, key=lambda y: y.lstrip('k') + y[:1])
