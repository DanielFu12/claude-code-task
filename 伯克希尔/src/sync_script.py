"""把成片的实际章节时间与镜头写回 视频脚本.md（先跑 research/make_script.py 生成正文）。python3 src/sync_script.py"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['ORIENT'] = 'h'
import film
from script import LINES
TL = json.load(open('work/timeline.json')); CH = TL['chapters']; f = '视频脚本.md'; s = open(f).read().split('\n## 七、成片镜头一览')[0].rstrip() + '\n'
ts = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'
rows = [('开场（片名前后）', CH['hook'][0], CH['title'][1])] + [(f'第{film.NUM[i]}章 {n}' if i < len(film.CHN) - 1 else f'尾声 {n}', *CH[f'ch{i + 1}']) for i, n in enumerate(film.CHN)] + [('十六期蒙太奇与片尾', CH['mont'][0], TL['total'])]
tb = '| 段落 | 开始 | 时长 |\n|---|---|---|\n' + '\n'.join(f'| {n} | {ts(a)} | {ts(b - a)} |' for n, a, b in rows)
s, k = re.subn(r'\| 段落 \| 大约从 \|.*?(?=\n\n)', lambda m: tb, s, count=1, flags=re.S); assert k or '| 段落 | 开始 |' in s
out = ['\n## 七、成片镜头一览\n', '竖横两版用同一套镜头，构图分别处理。画面署名照成片左下角小字；无署名的是天空、海浪、街道等氛围实拍。\n', '| 时间 | 句 | 镜头 |\n|---|---|---|']; G = {}
for a, b, r, o in film.SH: G.setdefault(o['id'], []).append((a, next((c[2] for c in film.CAPS if c[0] - .05 <= a < c[1]), '') or ('文件原页' if r.startswith('i:doc_') else '两人照片并排' if 'pair' in r else '人像' if r.startswith('i:') else '氛围实拍')))
for i, L in G.items():
    q = []
    for _, c in L: q.append(c) if not q or q[-1] != c else None
    if i == '@mont': q = [f'铺垫 4 小节：敲门、门口寒暄、写信；{ts(CH["mont"][0] + 9.8)} 全奏起每两拍一家：喜诗（巧克力）、可口可乐、Costco、美国运通、GEICO、BNSF、穆迪、台积电、精密铸件、伊斯卡、家具城、怡安（劳合社）、比亚迪、谷歌（看手机的人）、日本商社（东京）、苹果；{ts(CH["mont"][0] + 29)} 股东会；{ts(CH["mont"][0] + 33.8)} 芒格与巴菲特并排']
    out.append(f'| {ts(max(L[0][0], 0))} | {i} | {"；".join(q)} |')
open(f, 'w').write(s + '\n'.join(out) + '\n'); print(len(out))
