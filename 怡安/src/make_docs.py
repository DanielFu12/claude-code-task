"""生成 docs/SOURCES.md（逐句出处含片中时间戳、屏幕原话、数据口径、影像素材、配乐分段与卡点表）、docs/配乐能量曲线.png，
并把用到的影像写进 assets/media/ia_clips.json、把配图署名写进 公众号长文.md。用法：python3 src/make_docs.py work"""
import sys, os, json, re, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
work = sys.argv[1] if len(sys.argv) > 1 else 'work'
from script import LINES
import ov
QT = []; _q = ov.quote
def quote(t0, t1, en, zh, src, *a, **k): QT.append((t0, en, zh.replace('\n', ''), src)); return _q(t0, t1, en, zh, src, *a, **k)
ov.quote = quote
import scenes, edit, prep
from film import CHN
TL = json.load(open(f'{work}/timeline.json')); SEG = {s['id']: s for s in TL['segs']}; CH = TL['chapters']
CR = json.load(open('assets/media/credits.json')); IAF = 'assets/media/ia_clips.json'; IA0 = json.load(open(IAF)); IA = {}; CU = json.load(open(f'{work}/music/cues2.json'))
def ts(s): return f'{int(s // 60)}:{s % 60:04.1f}'
REFS = [s[0] for _, L in edit.V for s in L]
LIC = lambda u: 'CC0' if '/zero/' in u else '公有领域' if 'publicdomain' in u else (lambda m: f'CC {m[1].upper()} {m[2]}' if m else '')(re.search(r'licenses/([a-z-]+)/([\d.]+)', u))
DVC = dict(tow='924359', lift='926255', lift2='926255', pier='926255', far='926255', frame='926255')
NAMES = {'ch%d' % (i + 1): f'第{"一二三四五六七"[i]}章 {n}' for i, n in enumerate(CHN)}
out = []; w = out.append
w('# 《离不开的中间人——伯克希尔与怡安》出处与口径\n')
w(f'片长 {ts(TL["total"])}。一手来源：伯克希尔历季 13F、历年致股东信与股东会逐字稿、美国司法部诉怡安与韦莱韬悦起诉书（2021）、怡安 2025 年年报与业绩会、达信全球保险市场指数。'
  '巴菲特去世见伯克希尔公告（Business Wire，2026-12-01）。原文摘录、二手来源、有冲突的数字和不用的说法见 `research/核实笔记.md`。全片没有使用人物原声。\n')
w('## 逐句旁白\n'); cur = None
for l in LINES:
    if l[1] != cur: cur = l[1]; w(f'\n### {NAMES.get(cur, "开场")}\n')
    w(f'- `{ts(SEG[l[0]]["start"])}` {l[2]}' + (f'\n  - 出处：{l[5]}' if l[5] and l[5] != '—' else ''))
w('\n## 屏幕原话（英文原句 + 中文翻译）\n')
for t, en, zh, src in sorted(QT): w(f'- `{ts(t)}` **{src}**：“{en}” —— {zh}')
w('\n画面里的文件原页取自官方 PDF：司法部起诉书（1:21-cv-01633）第 1、3、13、27 页，怡安 2025 年年报第 22、30 页，伯克希尔 2025 年致股东信第 15 页（均为 PDF 页序）；只做放大与标亮，不改字，裁到页边的半行已遮白。')
art = open('公众号长文.md').read()
w('\n## 数据口径\n\n' + re.search(r'## 数据口径\n\n(.*?)\n\n## ', art, re.S)[1])
w('- **分工图、拆单图、报价条、保费与佣金曲线、降价柱、浮存金水池、手机比价界面**均为自绘示意；没有具体数字的图，长短不代表比例。\n- **库存实拍**里的楼宇、会议、工地、电脑等画面只作氛围，不是怡安、达信或韦莱韬悦的实景；安达和三巨头都没有用商标。')
films = {}; mix = set(); rep = set(); ims = set(); dv = set()
for r in REFS:
    if r.startswith('i:'): ims.add(r[2:])
    elif r.startswith('r:怡安/work/dv'): dv.add(re.search(r'dv_(\w+)\.mp4', r)[1])
    elif r.startswith('r:'): rep.add(r[2:].split('@')[0])
    elif re.match(r'm\d+@', r): mix.add(r.split('@')[0][1:])
    elif r.split('@')[0] in IA0: films.setdefault(r.split('@')[0], set()).add(float(r.split('@')[1].rstrip('!')))
    else: rep.add(r)
w(f'\n## 影像素材\n\n全片 {len(REFS)} 个镜头；影片只用画面，不用原声。页面没有写明授权的影片一律不用（旧版用过的三部已全部换掉）。\n\n### archive.org 与维基共享资源影片\n')
def row(f, at): c = IA0[f]; IA[f] = dict(c, at=at); return f'- [{c["title"].strip()}]({c["url"]})，{c.get("creator") or "作者未注明"}{"，" + str(c["year"]) if c.get("year") else ""}，{LIC(c.get("license", "")) or c.get("license", "")}'
for f in sorted(films, key=lambda f: IA0[f]['title']): w(row(f, sorted(films[f])) + f'（取 {len(films[f])} 个镜头，约 {"、".join(ts(x)[:-2] for x in sorted(films[f]))}）')
w('\n### 美国国防部 DVIDS 影像（公有领域）\n')
for v in sorted({DVC[x] for x in dv}): w(row('dvids_' + v, IA0['dvids_' + v].get('at', [])) + f'（用作 {sum(DVC[x] == v for x in dv)} 个镜头）')
w('- 使用国防部影像不代表其认可本片。')
json.dump(IA, open(IAF, 'w'), ensure_ascii=False, indent=1)
slug = {}
for h in glob.glob(f'{work}/mx/lic/*.html'):
    k = os.path.basename(h)[:-5]; m = re.search(r'https://mixkit\.co/free-stock-video/([a-z0-9-]+-' + k + r')/?', open(h, errors='ignore').read())
    if m: slug[k] = m[1]
if len(slug) >= len(mix): json.dump(slug, open('assets/media/mixkit.json', 'w'), indent=1, sort_keys=True)
elif os.path.exists('assets/media/mixkit.json'): slug = json.load(open('assets/media/mixkit.json'))
w(f'\n### Mixkit 实拍（Mixkit Free License，可商用；{len(mix)} 条，“Restricted”许可的一律不用）\n')
w('、'.join(f'[{slug[k][:-len(k) - 1].replace("-", " ")}](https://mixkit.co/free-stock-video/{slug[k]}/)' if k in slug else k for k in sorted(mix, key=int)))
w('\n### 沿用本系列前几期的素材\n\n' + '\n'.join(f'- `{r}`：来源见 `{r.split("/")[0]}/docs/SOURCES.md`' for r in sorted(rep)))
w('\n### 照片\n'); tab = []; REP = {'巴菲特与可口可乐/coke_ad_1890s': dict(page='https://commons.wikimedia.org/wiki/File%3ACocacola-5cents-1900_edit1.jpg', artist='佚名', license='Public domain', use='可口可乐广告画，1890 年代')}
ZH = {'巴菲特与苹果/apple_5th': '苹果第五大道店', '巴菲特与苹果/iphone11': 'iPhone 11', '巴菲特与苹果/apple_park_aerial': '苹果公司总部航拍，2024 年', '巴菲特与苹果/apple_park_dusk': '苹果公司总部航拍，2023 年', '巴菲特与苹果/kiewit': '奥马哈基威特大楼', '巴菲特与苹果/omaha_2026': '奥马哈天际线，2026 年 8 月', '巴菲特与苹果/omaha_river': '奥马哈，密苏里河畔'}
def cred(k):
    m = re.match(r'(abel|buffett10|buffett15|buffettku)n?_[hv]$', k)
    if m: k = dict(abel='BNSF/c_abel', buffett10='GEICO/buffett10', buffett15='GEICO/buffett15', buffettku='GEICO/buffett_ku')[m[1]]
    if k in CR: return k, CR[k]
    if k in REP: return k, REP[k]
    if '/' in k: d, n = k.split('/'); return k, json.load(open(f'../{d}/assets/media/credits.json')).get(n) or {}
    return k, {}
for k in sorted(ims):
    if k.startswith('doc_'): continue
    k, c = cred(k)
    if not c: print('缺署名', k); continue
    use = ZH.get(k) or c.get('use') or c.get('desc'); who = c.get('artist') or ''; lib = '美国国会图书馆 · ' if 'loc.gov' in c['page'] else ''; w(f'- `{k}`：{use}；{who}；{lib}{c.get("license", "")}；{c["page"]}')
    tab.append((use, f'{who} · {lib}{c.get("license", "")}'))
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章整录，逐句子序列 DTW 切句，对齐与逐字核对通过；各章音高、频谱、响度统一到全片（`src/voice_match.py`，只过一遍处理）；填充音“嗯”等全文排查（`src/scan_filler.py`）。旁白保持干声，不加混响、不垫噪底，不模仿任何真实人物。')
ti = list(dict.fromkeys(c['title'] for c in CU))
w(f'- 配乐：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0，可商用、可改编、需署名。共 {len(ti)} 首，全片 {len(CU)} 段：一章一首完整的曲子，用乐曲自己的开头和收尾；曲内只在小节线上转接，转接点两侧的和声、音色、力度相近；《The Climb》是主题动机：开场提出两个问题时屏住气、片名处全奏，最后一章回来，说到“第一个问题的答案”时再全奏，推到片尾。九首都没有在下一期（伯克希尔）用过。')
w('- 配乐署名（发布到视频平台时，**必须写进视频简介**；不要把成片音轨登记到 Content ID 一类的音频指纹库）：\n')
for x in ti: w(f'  - ‘{x}’ by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au')
w('\n- 混音：旁白优先，说话时旁白平均比配乐高约 13.3 LU，逐句不低于 10.5 LU；句间、章节卡、重拍处配乐放开；尾声逐步推到全片最高点，片尾 logo 落在最后一个重拍上。整片 −14 LUFS，编码前过一遍限幅，防止 AAC 编码后削波。能量曲线见 `docs/配乐能量曲线.png`。')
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
w('\n## 版式审查\n\n`src/audit.py` 对竖版、横版各按每秒 8 次检查文字互压、停留时间、出界、压角标、闯字幕带、字号、线穿字，并每秒一次实测文字与底图的对比度；报告存在 `work/audit_v|h/report.txt`，两版均已清零。')
open('docs/SOURCES.md', 'w').write('\n'.join(out) + '\n')
tab = list(dict.fromkeys(tab))
T = '| 图片内容 | 作者与授权 |\n|---|---|\n' + '\n'.join(f'| {a} | {b} |' for a, b in tab)
art = re.sub(r'(## 配图与署名\n\n).*?(\n\n\*本文不构成)', lambda m: m[1] + T + m[2], art, flags=re.S); open('公众号长文.md', 'w').write(art)
print('SOURCES', len(out), '影片', len(films), 'Mixkit', len(mix), '有链接', len([k for k in mix if k in slug]), '沿用', len(rep), '照片', len(ims))
