"""生成 docs/SOURCES.md（逐句出处含片中时间戳、原声、屏幕原话、数据口径、影像素材、配乐分段与卡点表）、docs/配乐能量曲线.png，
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
NAMES = {'ch%d' % (i + 1): f'第{"一二三四五六七八"[i]}章 {n}' for i, n in enumerate(CHN)}
out = []; w = out.append
w('# 《切钢的小刀片——巴菲特与伊斯卡》出处与口径\n')
w(f'片长 {ts(TL["total"])}。一手来源：伯克希尔历年致股东信（1983、2006–2015）、伯克希尔与伊斯卡联合公告（2006-05-05、2006-07-05）、伯克希尔 10-K（2013、2020、2021、2025）与 2026 年三季报；斯特夫、埃坦、哈帕兹接受行业媒体的专访。巴菲特去世见伯克希尔公告（Business Wire，2026-12-01）。核实过程与流行说法的勘误见 `research/核实笔记.md`。\n')
w('**口径原则**：“第一次”指伯克希尔第一笔**控股收购**总部在美国以外的企业，此前只买过外国公司的股票；伯克希尔不单独公布 IMC 的利润金额，片中只说增减幅度；公司自己的算法（3%、15%—20%、七秒半）都说明是谁说的；战时主厂停工几天的报道与埃坦的回忆并列；巴菲特一律用回顾口吻。\n')
w('## 逐句旁白\n'); cur = None
for l in LINES:
    if l[1] != cur: cur = l[1]; w(f'\n### {NAMES.get(cur, "开场")}\n')
    w(f'- `{ts(SEG[l[0]]["start"])}` {l[2]}' + (f'\n  - 出处：{l[5]}' if l[5] and l[5] != '—' else ''))
w('\n## 屏幕原话（英文原句 + 中文翻译）\n')
for t, en, zh, src in sorted(QT): w(f'- `{ts(t)}` **{src}**：“{en}” —— {zh}')
w('\n致股东信原文：https://www.berkshirehathaway.com/letters/letters.html 。文件原页（来信、收购、三冠王等各年股东信）的截图与标亮位置见 `src/make_doc.py`。')
art = open('公众号长文.md').read()
w('\n## 数据口径\n\n' + re.search(r'## 数据口径\n\n(.*?)\n\n## ', art, re.S)[1])
w('- **三维示意动画**（换刃、车削、切断、夹持、压制、烧结、磨削、涂层、合金结构、齿轮与发动机缸体、刀片阵列、护城河）是用 Blender 自己建模渲染的（`src/b3/`），只说明原理，不是伊斯卡的产品图或真实加工数据；地图、环形图、柱图为自绘示意。')
w('- 老影片与库存实拍里的车间、机床、街道只作时代与行业背景，**不是伊斯卡的实景**，画面里的人都不是韦特海默家族或伊斯卡的员工；伊斯卡与特芬的实景只有署名“U.S. Embassy Tel Aviv”“Yair Talmor / Talmoryair”“Hanay”的照片。纳哈里亚的厨房没有找到照片，用同年代的厨房影片代替。')
films = {}; mix = set(); rep = set(); ims = set(); b3 = set()
for r in REFS:
    if r.startswith('b3_'): b3.add(r.split('@')[0].rsplit('_', 1)[0][3:]); continue
    if r.startswith('i:'): ims.add(r[2:])
    elif r.startswith('r:'):
        n = os.path.basename(r); q = re.match(r'm(\d{4,})_', n)
        if q: mix.add(q[1])
        elif not n.startswith('sot_'): rep.add(r[2:].split('@')[0])
    elif re.match(r'm\d+@', r): mix.add(r.split('@')[0][1:])
    elif r.split('@')[0] in IA0: films.setdefault(r.split('@')[0], set()).add(float(r.split('@')[1].rstrip('!')))
    elif not r.startswith('sot'): rep.add(r)
w(f'\n## 影像素材\n\n全片 {len(REFS)} 个镜头；影片只用画面，不用原声。页面没有写明授权的影片一律不用。另有自制三维动画 {len(b3)} 组，剪成 {sum(r.startswith("b3_") for r in REFS)} 个镜头。\n\n### archive.org 与维基共享资源影片\n')
def row(f, at): c = IA0[f]; IA[f] = dict(c, at=at); return f'- [{c["title"].strip()}]({c["url"]})，{c.get("creator") or "作者未注明"}{"，" + str(c["year"]) if c.get("year") else ""}，{LIC(c.get("license", "")) or c.get("license", "")}'
for f in sorted(films, key=lambda f: IA0[f]['title']): w(row(f, sorted(films[f])) + f'（取 {len(films[f])} 个镜头，约 {"、".join(ts(x)[:-2] for x in sorted(films[f]))}）')
json.dump(IA, open(IAF, 'w'), ensure_ascii=False, indent=1)
slug = {}
for h in glob.glob(f'{work}/mx/lic/*.html'):
    k = os.path.basename(h)[:-5]; m = re.search(r'https://mixkit\.co/free-stock-video/([a-z0-9-]+-' + k + r')/?', open(h, errors='ignore').read())
    if m: slug[k] = m[1]
for f in sorted(glob.glob('../*/assets/media/mixkit.json')): slug = {**json.load(open(f)), **slug}
slug = {k: v for k, v in slug.items() if k in mix}; print('Mixkit 缺链接', sorted(mix - set(slug)))
w(f'\n### Mixkit 实拍（Mixkit Free License，可商用；{len(mix)} 条，“Restricted”许可的一律不用）\n')
w('、'.join(f'[{slug[k][:-len(k) - 1].replace("-", " ")}](https://mixkit.co/free-stock-video/{slug[k]}/)' if k in slug else k for k in sorted(mix, key=int)))
w('\n### 沿用本系列前几期截好的片段\n'); GRP = {}
FLW = dict(id='IMB_SF_C9', title='Stock Footage - Time Lapse Blooming Flowers - Camera Two', creator='Ivan Bridgewater', year='2006', license='http://creativecommons.org/licenses/by/2.5/', url='https://archive.org/details/IMB_SF_C9')
def src_of(r):
    if 'flw9' in r: return '伯克希尔', 'flw9', FLW
    d, n = r.split('/')[0], os.path.basename(r); I = json.load(open(f'../{d}/assets/media/ia_clips.json')); k = next((k for k in sorted(I, key=len, reverse=True) if re.match(re.escape(k) + r'[_.]', n)), None)
    if not k and d != '伯克希尔': return src_of(r.replace(d, '伯克希尔', 1))
    return d, k, I.get(k)
for r in sorted(rep):
    d, k, c = src_of(r)
    if not c: print('沿用片段缺来源', r); continue
    GRP.setdefault(c.get('url') or c.get('ia') or k, [c, d, 0]); GRP[c.get('url') or c.get('ia') or k][2] += 1
for u, (c, d, n) in sorted(GRP.items(), key=lambda x: str(x[1][0].get('title'))):
    lic = LIC(c.get('license', '')) or c.get('license', '')
    if not lic or 'http' not in u: print('沿用片段缺授权或链接', d, c)
    w(f'- [{str(c.get("title") or c.get("source")).strip()}]({u})，{c.get("creator") or "作者未注明"}{"，" + str(c["year"]) if c.get("year") else ""}，{lic}（{n} 个片段，最初用于《{d}》一期）')
w('\n### 照片\n'); tab = []
GC = json.load(open('../GEICO/assets/media/credits.json'))
def cred(k):
    k = k.replace('内布拉斯加家具城/', '')
    if k.startswith('nfm_'): return k[:-2], dict(use='1983 年家具城收购提议书正文', artist='', license='文件影像，注明出处', page='')
    if k.startswith('doc_'): return 'doc', dict(use='伯克希尔致股东信原页（1983、2006–2011、2015 年）', artist='Berkshire Hathaway Inc.', license='文件影像，注明出处', page='https://www.berkshirehathaway.com/letters/letters.html')
    q = {'eitan': 'c_p_eitan', 'tefview': 'c_i_tef_view', 'stefk': 'c_p_stef_k', 'stefl': 'c_i_tef_lathe2', 'steflob': 'c_i_tef_lobby', 'stef': 'c_p_stef77', 'sign': 'c_i_iscar_mach'}.get(re.sub(r'_[hv]$', '', k)); q = 'c_t_lathe_tool' if k == 'lathe_tool_r' else q
    if q: return q, CR[q]
    m = re.match(r'(?:怡安/|伯克希尔/|GEICO/)?(munger|buffett10|buffett15|buffettku)n?_[hv]$', k)
    if m: k = dict(munger='munger', buffett10='buffett10', buffett15='buffett15', buffettku='buffett_ku')[m[1]]; return k, GC[k]
    if k in CR: return k, CR[k]
    if '/' in k: d, n = k.split('/'); return k, json.load(open(f'../{d}/assets/media/credits.json')).get(n) or {}
    return k, {}
CC = dict(cred(k) for k in sorted(ims))
for k in sorted(CC):
    c = CC[k]
    if not c: print('缺署名', k); continue
    use = (c.get('use') or c.get('desc') or c.get('title')).replace('下期预告：', ''); use = use; who = c.get('artist') or ''; lib = '美国国会图书馆 · ' if 'loc.gov' in (c.get('page') or '') else ''; w(f'- `{k}`：{use}；{who or "伯克希尔年报原件"}；{lib}{c.get("license", "")}；{c.get("page") or "伯克希尔 2013 年年报第 114 页起"}')
    if k.startswith('nfm_'): tab.insert(0, (use, '伯克希尔 2013 年年报第 114 页起 · 文件影像，注明出处'))
    elif c.get('page'): tab.append((use, f'{who} · {lib}{c.get("license", "")}'))
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章整录，逐句子序列 DTW 切句，对齐与逐字核对通过；各章音高、频谱、响度统一到全片（`src/voice_match.py`，只过一遍处理）；填充音“嗯”等全文排查（`src/scan_filler.py`）。旁白保持干声，不加混响、不垫噪底，不模仿任何真实人物。')
ti = list(dict.fromkeys(c['title'] for c in CU))
w(f'- 配乐：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0，可商用、可改编、需署名。共 {len(ti)} 首，全片 {len(CU)} 段：一章一首完整的曲子，用乐曲自己的开头和收尾；曲内只在小节线上转接，转接点两侧的和声、音色、力度相近；《Rise Above》是主题动机：片名处全奏扬起一次，第八章整章用它，三个人的离去落在它最静的一段，“七十多年前”全奏回来，一直推到片尾 logo。')
w('- 配乐署名（发布到视频平台时，**必须写进视频简介**；不要把成片音轨登记到 Content ID 一类的音频指纹库）：\n')
for x in ti: w(f'  - ‘{x}’ by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au')
w('\n- 混音：旁白优先，说话时旁白平均比配乐高约 13.6 LU，逐句不低于 10.5 LU；句间、章节卡、重拍处配乐放开；尾声一条乐句推到片尾，logo 落在最后一次扬起上。整片 −14 LUFS，编码前过一遍限幅，防止 AAC 编码后削波。能量曲线见 `docs/配乐能量曲线.png`。')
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
shutil.copy(f'{work}/music/curve.png', 'docs/配乐能量曲线.png')
open('docs/SOURCES.md', 'w').write('\n'.join(out) + '\n')
tab = list(dict.fromkeys(tab))
T = '| 图片内容 | 作者与授权 |\n|---|---|\n' + '\n'.join(f'| {a} | {b} |' for a, b in tab)
art = re.sub(r'(## 配图与署名（发布时按此标注）\n\n).*?(\n\n---\n\n\*本文只讨论)', lambda m: m[1] + T + m[2], art, flags=re.S); open('公众号长文.md', 'w').write(art)
print('SOURCES', len(out), '影片', len(films), 'Mixkit', len(mix), '有链接', len([k for k in mix if k in slug]), '沿用', len(rep), '照片', len(ims))
