"""把脚本、笔记里的英文引语逐条与 raw/*.txt 比对"""
import re, glob, os
D = os.path.dirname(os.path.abspath(__file__))
def N(x):
    x = x.lower()
    x = re.sub(r'[^a-z0-9$%&]+', '', x)
    return x
T = {os.path.basename(f): N(re.sub(r'\n\s*\d{1,2}\s*\n', '\n', open(f, errors='ignore').read())) for f in glob.glob(f'{D}/raw/*.txt')}
seen = set(); ok = 0
for f in ('make_script.py', 'make_script2.py', '核实笔记.md'):
    for q in re.findall(r'“([^“”]*[A-Za-z][^“”]*)”', open(f'{D}/{f}').read()):
        if len(re.findall('[A-Za-z]+', q)) < 3 or re.search('[\u4e00-\u9fff]', q) or q in seen: continue
        seen.add(q)
        parts = [p for p in re.split(r'…', q) if len(N(p)) > 5]
        hit = [k for k, v in T.items() if all(N(p) in v for p in parts)]
        if hit: ok += 1
        else: print('未对上', f, '|', q[:150])
print('对上', ok, '/', len(seen))
