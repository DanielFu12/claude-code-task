"""生成 docs/SOURCES.md（逐句出处含片中时间戳、原声、屏幕原话、数据口径、影像素材、配乐分段与卡点表）、docs/配乐能量曲线.png、docs/视频简介署名.md。用法：ORIENT=h python3 src/make_docs.py work"""
import sys, os, json, re, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
work = sys.argv[1] if len(sys.argv) > 1 else 'work'
from script import LINES, SOTS
import ov
QT = []; _q = ov.quote
def quote(t0, t1, en, zh, src, *a, **k): QT.append((t0, en, zh.replace('\n', ''), src)); return _q(t0, t1, en, zh, src, *a, **k)
ov.quote = quote
import scenes, edit, prep
from film import CHN
TL = json.load(open(f'{work}/timeline.json')); SEG = {s['id']: s for s in TL['segs']}; CH = TL['chapters']
CR = json.load(open('assets/media/credits.json')); IAF = 'assets/media/ia_clips.json'; IA0 = json.load(open(IAF)); CU = json.load(open(f'{work}/music/cues2.json'))
def ts(s): return f'{int(s // 60)}:{s % 60:04.1f}'
REFS = [s[0] for _, L in edit.V for s in L]
LIC = lambda u: 'CC0' if '/zero/' in u else '公有领域' if 'publicdomain' in u else (lambda m: f'CC {m[1].upper()} {m[2]}' if m else '')(re.search(r'licenses/([a-z-]+)/([\d.]+)', u))
NAMES = {'ch%d' % (i + 1): f'第{"一二三四五六七"[i]}章 {n}' for i, n in enumerate(CHN)}
OLD = open('docs/SOURCES.md').read(); KJ = OLD.split('## 数据口径\n')[1].split('\n## ')[0].strip()
out = []; w = out.append
w('# 《一块五的热狗——芒格为什么最爱 Costco》出处与口径\n')
w(f'本文对应 2026-12-26 重做的**横版**（1920×1080，片长 {ts(TL["total"])}）：旁白文字与旧版相同、整篇重录，配乐、画面全部重做，加顶部章节栏。旧竖版不动，它的时间点与素材表见 Git 历史（提交 3d3c6d4 之前的本文件）。\n')
w('Costco 财务数字取自 2026 财年 10-K（截至 2026-08-30，2026-10-07 提交）；伯克希尔原话取自致股东信原文；核实过程与每条数字的交叉来源见 `research/核实笔记.md`。\n')
w('**口径原则**' + OLD.split('**口径原则**')[1].split('\n')[0] + '\n')
w('## 逐句旁白\n'); cur = None
for l in LINES:
    if l[1] != cur: cur = l[1]; w(f'\n### {NAMES.get(cur, "开场")}\n')
    w(f'- `{ts(SEG[l[0]]["start"])}` {l[2]}' + (f'\n  - 出处：{l[5]}' if l[5] and l[5] != '—' else ''))
w('\n## 原声\n\n五段都是公开影像里的真实原声（芒格 3 段、辛内格尔 1 段、巴菲特 1 段）：原速、不改词、不拼接；入出点切在自然停顿，经离线语音识别逐句核对；出点前 1.5 秒单独查过，没有混入主持人或别人的声音。原声播放时，画面上有时会接别的实拍，声音不断。\n')
for i, s in SOTS.items():
    g = SEG['sot_' + i]; c = IA0['sot_' + i]; w(f'- `{ts(g["start"])}` 🔊 “{s["en"]}” —— {"".join(z for _, z in s["ph"])}\n  - 出处：{s["srcname"]}，{c["ia"]}（片源 {ts(c["start"])} 起，{g["dur"]:.1f} 秒）')
w('- 2011 年股东大会的“劫机笑话”和 2024 年股东大会的“买、买、买”，原声没有合规来源，片中只用屏幕引语。每日期刊股东会录像是第三方转载件，画面裁掉了转载台标。')
w('\n## 屏幕原话（英文原句 + 中文翻译）\n')
for t, en, zh, src in sorted(QT): w(f'- `{ts(t)}` **{src}**：“{en}” —— {zh}')
w('\n致股东信原文：https://www.berkshirehathaway.com/letters/letters.html')
w('\n## 数据口径\n\n' + KJ)
OWN = dict(abc='a_open', dj='m_dj1', fm82='fm_check', sol82='fm_ext', sol82p='sol_int1', sol66p='sol66_cu', wh91='w_ext')
own = {}; mix = set(); rep = set(); ims = set()
for r in REFS + [m[0] if isinstance(m, tuple) else m for m in edit.MONT]:
    if not isinstance(r, str) or r.startswith('sot_'): continue
    if r.startswith('i:'): ims.add(r[2:])
    elif r.startswith('r:'):
        n = os.path.basename(r); q = re.match(r'm(\d{3,})_', n); mix.add(q[1]) if q else rep.add(r[2:].split('@')[0])
    else: own.setdefault(r.split('@')[0], set()).add(float(r.split('@')[1].rstrip('!')))
w(f'\n## 影像素材\n\n全片 {len(REFS)} 个镜头，全部取自仓库里已有的素材（本期旧版用过的影片，以及后来各期截好的片段）；除原声段落外只取画面、不用原声。\n\n### 新闻与资料影像（没有开放授权，按短引用使用，画面上逐镜署名）\n')
for k in sorted(own):
    c = IA0[OWN[k]]; w(f'- {c["source"]}，{c["ia"]}（取 {len(own[k])} 个镜头，片源约 {"、".join(ts(x)[:-2] for x in sorted(own[k]))}）')
slug = {}
for f in sorted(glob.glob('../*/assets/media/mixkit.json')): slug.update(json.load(open(f)))
print('Mixkit 缺链接', sorted(mix - set(slug)))
w(f'\n### Mixkit 实拍（Mixkit Free License，{len(mix)} 条）\n')
w('、'.join(f'[{slug[k][:-len(k) - 1].replace("-", " ")}](https://mixkit.co/free-stock-video/{slug[k]}/)' if k in slug else k for k in sorted(mix, key=int)))
w('\n### 沿用本系列其他各期截好的片段\n'); GRP = {}; BYL = {}
def src_of(r):
    d, n = r.split('/')[0], os.path.basename(r); ks = [d] + [x for x in ('伯克希尔', '比亚迪', '怡安', 'GEICO', '内布拉斯加家具城') if x != d]
    for e in ks:
        I = json.load(open(f'../{e}/assets/media/ia_clips.json')); k = next((k for k in sorted(I, key=len, reverse=True) if re.match(re.escape(k) + r'[_.]', n)), None)
        if k: return d, k, I[k]
    return d, None, None
for r in sorted(rep):
    d, k, c = src_of(r)
    if not c: print('沿用片段缺来源', r); continue
    u = c.get('url') or c.get('ia') or k; GRP.setdefault(u, [c, d, 0]); GRP[u][2] += 1
for u, (c, d, n) in sorted(GRP.items(), key=lambda x: str(x[1][0].get('title'))):
    lic = LIC(c.get('license', '') or '') or c.get('license', '') or '页面未写授权'; t = str(c.get('title') or c.get('source')).strip(); BYL[t] = (c.get('creator') or '', lic)
    w(f'- [{t}]({u})，{c.get("creator") or "作者未注明"}{"，" + str(c["year"]) if c.get("year") else ""}，{lic}（{n} 个片段，取自《{d}》一期）')
w('\n### 照片\n'); PH = {}
GC = json.load(open('../GEICO/assets/media/credits.json'))
def cred(k):
    if k.startswith('pc_'): return k, dict(use=dict(pc_sign='Price Club 门口的营业时间牌', pc_card='Price Club 会员证')[k], artist='CBS 8 圣地亚哥 1982 年新闻画面截图', license='新闻画面，短引用', page=IA0['fm_ext']['ia'])
    m = re.match(r'(?:怡安/|伯克希尔/|GEICO/)?(munger|buffett10|buffett15|buffett05|buffettku|bm)n?\d?_[hv]$', k)
    if m and m[1] != 'bm': k = dict(munger='munger', buffett10='buffett10', buffett15='buffett15', buffett05='buffett05', buffettku='buffett_ku')[m[1]]; return k, GC.get(k) or {}
    if k == '伯克希尔/pair_h': return k, dict(use='', title='芒格与巴菲特（两张肖像拼合：munger、buffett10）', artist='见上面两条', license='同上', page='同上')
    if k in CR: return k, CR[k]
    if '/' in k: d, n = k.split('/'); return k, json.load(open(f'../{d}/assets/media/credits.json')).get(n) or {}
    return k, {}
CC = dict(cred(k) for k in sorted(ims))
for k in sorted(CC):
    c = CC[k]
    if not c: print('缺署名', k); continue
    use = (c.get('desc') or c.get('title') or c.get('file') or c.get('use')).replace('File:', '') if not k.startswith('pc_') else c['use']; use = re.sub(r'\.(jpe?g|png|JPG)$', '', use); PH[use] = (c.get('artist') or '', c.get('license') or ''); w(f'- `{k}`：{use}；{c.get("artist") or "作者未注明"}；{c.get("license", "")}；{c.get("page")}')
w('\n老影片、深圳街景、仓库与商店实拍只作时代与行业背景，不是片中所说的那家门店；画面里的人不是旁白提到的人物（芒格、巴菲特、辛内格尔、普莱斯的镜头都是本人）。索尔·普莱斯 1966 年的画面裁掉了右上角台标，左侧补边。')
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章整录，逐句子序列 DTW 切句，对齐与逐字核对通过；各章音高、频谱、响度统一到全片（`src/voice_match.py`，只过一遍处理）；填充音“嗯”等全文排查（`src/scan_filler.py`）。旁白保持干声，不加混响、不垫噪底，不模仿任何真实人物。')
ti = list(dict.fromkeys(c['title'] for c in CU))
w(f'- 配乐：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0，可商用、可改编、需署名。共 {len(ti)} 首，全片 {len(CU)} 段：一章一首完整的曲子，用乐曲自己的开头和收尾；曲内只在小节线上转接，转接点两侧的和声、音色、力度相近；《The Miracle of Flight》是主题动机：片名处奏一次，第七章回来，从最安静处起，一条乐句不剪断，在“一盒年年涨价的糖，一根四十年不涨价的热狗”处全奏，一直推到片尾 logo。')
w('- 配乐署名（发布到视频平台时，**必须写进视频简介**；不要把成片音轨登记到 Content ID 一类的音频指纹库）：\n')
for x in ti: w(f'  - ‘{x}’ by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au')
w('\n- 混音：旁白优先，说话时旁白平均比配乐高约 13.4 LU，逐句不低于 10.5 LU；句间、章节卡、重拍处配乐放开；尾声一条乐句推到片尾，logo 落在最后一次扬起上。整片 −14 LUFS，编码前过一遍限幅，防止 AAC 编码后削波。能量曲线见 `docs/配乐能量曲线.png`。')
w('\n### 配乐分段\n\n| 时间 | 曲目 | 对位（片中 → 曲中） |\n|---|---|---|')
for c in CU: w(f'| {ts(c["T0"])}–{ts(c["T1"])} | {c["title"]} | ' + '；'.join(f'{ts(a[0])} {a[2].lstrip("*")}' + (f'（曲中 {ts(a[1])}）' if a[1] else '') for a in c['anchors'] if a[2]) + ' |')
def label(t):
    for k, (a, b) in CH.items():
        if abs(t - a) < .3: return {'title': '片名', 'end': '片尾'}.get(k) or (NAMES[k] + '（章节卡）' if k in NAMES else k)
    if abs(t - TL['logo']) < .4: return '片尾 logo'
    for l in LINES:
        g = SEG[l[0]]
        if g['start'] - .25 <= t <= g['start'] + g['dur'] + .1:
            x = l[3] or l[2]; k = next((i for i, tt in g['ct'] if g['start'] + tt >= t - .06), 0); s = re.split('[，。？：；！]', x[k:])[0][:22]; return f'“{s}”'
    return '句间停顿'
w('\n### 卡点表（乐曲的段落点与小节重拍，对到章节卡、关键词和画面）\n\n| 时间 | 落点 |\n|---|---|')
hits = {round(a[0], 2): a[2].lstrip('*') for c in CU for a in c['anchors'] if a[1] and a[2]}; hits.update({round(a[0], 2): label(a[0] + .06) for c in CU for a in c['snaps']})
for t, x in sorted(hits.items()): w(f'| {ts(t)} | {x} |')
w('\n## 版式审查\n\n`src/audit.py` 按每秒 8 次检查文字互压、停留时间、出界、压角标、闯字幕带、字号、线穿字，并每秒一次实测文字与底图的对比度；横版已清零。')
open('docs/SOURCES.md', 'w').write('\n'.join(out) + '\n')
D = ['# 视频简介署名（发布时整段粘贴）\n', '```', '配乐（均为 CC BY 4.0，有剪辑）', ', '.join(f"'{x}'" for x in ti) + ' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au\n', '资料影像（短引用）']
D += list(dict.fromkeys(IA0[OWN[k]]['source'].split('（转载')[0] for k in sorted(own))) + ['CNBC Squawk Box：Becky Quick 专访巴菲特（2026-07-15）', '\n影像（有裁切、调色）'] + [f'{t} – {a}, {l}' for t, (a, l) in BYL.items() if l.startswith('CC BY')] + ['\n照片（有裁切、调色，来自 Wikimedia Commons）'] + [f'{t} – {a}, {l}' for t, (a, l) in PH.items() if l.startswith('CC BY')] + ['```', '\n逐条来源链接见 `SOURCES.md`。']
open('docs/视频简介署名.md', 'w').write('\n'.join(D) + '\n')
print('SOURCES', len(out), '自有影片', len(own), 'Mixkit', len(mix), '沿用', len(rep), '照片', len(ims))
