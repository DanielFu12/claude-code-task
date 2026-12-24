"""生成 docs/SOURCES.md（逐句出处含片中时间戳、屏幕原话、数据口径、影像素材、配乐分段与卡点表）、docs/配乐能量曲线.png，
并把用到的影像写进 assets/media/ia_clips.json、把配图署名写进 公众号长文.md。用法：python3 src/make_docs.py work"""
import sys, os, json, re, glob, shutil, subprocess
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
IAF = 'assets/media/ia_clips.json'; IA0 = json.load(open(IAF)); IA0.setdefault('bf_pow', json.load(open('../比亚迪/' + IAF))['bf_pow']); IA = {}; CU = json.load(open(f'{work}/music/cues2.json'))
def ts(s): return f'{int(s // 60)}:{s % 60:04.1f}'
def refs(o): return json.loads(subprocess.run([sys.executable, '-c', "import sys, json; sys.path.insert(0, 'src'); import edit; print(json.dumps([s[0] for _, L in edit.V for s in L]))"], env={**os.environ, 'ORIENT': o}, capture_output=True, text=True, check=True).stdout.splitlines()[-1])
REFS = refs('h'); REFV = refs('v')
NOLIC = {}
LIC = lambda u: 'CC0' if '/zero/' in u else '公有领域' if 'publicdomain' in u else (lambda m: f'CC {m[1].upper()} {m[2]}' if m else '')(re.search(r'licenses/([a-z-]+)/([\d.]+)', u))
NUM = '一 二 三 四 五 六 七 八 九 十 十一'.split()
NAMES = {'ch%d' % (i + 1): (f'第{NUM[i]}章 {n}' if i < len(CHN) - 1 else f'尾声 {n}') for i, n in enumerate(CHN)}
out = []; w = out.append
w('# 《八分之一美元——巴菲特、芒格与伯克希尔》出处与口径\n')
w(f'片长 {ts(TL["total"])}。主要来源：伯克希尔 1977—2025 年致股东信、2025-11-10 致股东信与 2026-11-16 感恩节信、2026 年三季度季报与 13F、1964 年年报、股东会文字稿、CNBC 2010-10-18 访谈文字稿，以及本系列各期的核实笔记。'
  '巴菲特去世见伯克希尔公告（Business Wire，2026-12-01），片中不涉及死因。原文摘录、互相冲突的说法和不用的说法见 `research/核实笔记.md`。“某年信”指该年度的致股东信，次年初发布。\n')
w('## 逐句旁白\n'); cur = None
for l in LINES:
    if l[1] != cur: cur = l[1]; w(f'\n### {NAMES.get(cur, "开场")}\n')
    w(f'- `{ts(SEG[l[0]]["start"])}` {l[2]}' + (f'\n  - 出处：{l[5]}' if l[5] and l[5] != '—' else ''))
w('\n## 屏幕原话（英文原句 + 中文翻译）\n')
for t, en, zh, src in sorted(QT): w(f'- `{ts(t)}` **{src}**：“{en}” —— {zh}')
art = open('公众号长文.md').read()
w('\n## 数据口径\n\n' + re.search(r'## 数据口径\n\n(.*?)\n\n## ', art, re.S)[1])
w('- **图表**：两条净值曲线、浮存金柱、赌局结果等按实际数据画。\n- **厂房与人物**：1910 年代福尔里弗 King Philip 纺织厂（后来归伯克希尔）的照片由 Lewis Hine 拍摄，1941 年新贝德福德的照片由美国农业安全局摄影师拍摄，画面署名写明年份与地点；没有把通用资料影像说成伯克希尔自己的工厂。\n- **文件原页**：1964 年年报、历年致股东信、收购信摘录等取自伯克希尔官网 PDF 与 2014 年年报附录，只加标亮，不改动文字。')
films = {}; ims = set()
for r in REFS + REFV:
    if r.startswith('sot:'): continue
    if r.startswith('i:'): ims.add(r[2:])
    else: films.setdefault(r.split('@')[0], set()).add(float(r.split('@')[1].rstrip('!')))
w(f'\n## 影像素材\n\n全片 {len(REFS)} 个镜头，其中影片镜头取自 {len(films)} 部影片，另有 {len(ims)} 张照片（多数为本系列前几期已入库的）。影片都来自 archive.org，只用画面，不用原声。\n')
GR = [('voa_', '美国之音（公有领域；片中第三方通讯社的画面不用）'), ('by_', '比亚迪实车'), ('bf_', '天空、海浪、城市等氛围实拍（Beachfront Productions）'), ('fl_ flw mj_ pdx_ daff', '其他开放授权实拍'), ('', '历史影片（Prelinger 等馆藏）')]
done = set()
for pre, t in GR:
    ks = [f for f in films if f not in done and (not pre or f.startswith(tuple(pre.split())))]; done |= set(ks)
    if not ks: continue
    w(f'\n### {t}\n')
    for f in sorted(ks, key=lambda f: IA0[f]['title']):
        c = IA0[f]; w(f'- [{c["title"].strip()}]({c["url"]})，{c.get("creator") or "作者未注明"}，{LIC(c.get("license", "")) or NOLIC[f]}（取 {len(films[f])} 个镜头，约 {"、".join(ts(x)[:-2] for x in sorted(films[f]))}）')
        IA[f] = dict(c, at=sorted(films[f]))
json.dump(IA, open(IAF, 'w'), ensure_ascii=False, indent=1)
w('\n### 照片（公众号配图同）\n'); tab = []; REP = {'巴菲特与可口可乐/coke_ad_1890s': dict(page='https://commons.wikimedia.org/wiki/File%3ACocacola-5cents-1900_edit1.jpg', artist='佚名', license='Public domain', use='可口可乐广告画，1890 年代'), '巴菲特与可口可乐/evans_coke_shack_1935': dict(page='https://commons.wikimedia.org/wiki/File%3ACoca-Cola_shack_in_Alabama_by_Walker_Evans.jpg', artist='Walker Evans', license='Public domain', use='亚拉巴马州路边的可口可乐小店，1935 年')}
ZH = {'GEICO/costco_ext': 'Costco 门店外景', '喜诗糖果/costco_int': 'Costco 卖场（南旧金山）', '喜诗糖果/costco_int2': 'Costco 卖场（台北内湖，2016 年）', '喜诗糖果/sees_hq': '喜诗糖果总部外景', '巴菲特与苹果/apple_5th_2006': '苹果第五大道店的玻璃楼梯', '巴菲特与苹果/apple_5th_displays': '苹果第五大道店内', '巴菲特与苹果/buffett_ku': '巴菲特与堪萨斯大学商学院学生见面', '巴菲特与苹果/buffett_pitch': '巴菲特在一场棒球赛上开球', '巴菲特与苹果/iphone7': 'iPhone 7', '巴菲特与苹果/treasury': '美国财政部大楼北门', '谷歌/ibm_chq': 'IBM 总部（纽约州阿蒙克）', '巴菲特与苹果/apple_5th': '苹果第五大道店', '巴菲特与苹果/iphone11': 'iPhone 11', '巴菲特与苹果/apple_park_aerial': '苹果公司总部航拍，2024 年', '巴菲特与苹果/apple_park_dusk': '苹果公司总部航拍，2023 年', '巴菲特与苹果/kiewit': '奥马哈基威特大楼', '巴菲特与苹果/omaha_2026': '奥马哈天际线，2026 年 8 月', '巴菲特与苹果/omaha_river': '奥马哈，密苏里河畔'}
def cred(k):
    if k == 'pair': return k, None
    m = re.match(r'(?:怡安/|比亚迪/)?(abel|buffett10|buffett15|munger|agm15l)n?_[hv]$', k)
    if m: k = dict(abel='BNSF/c_abel', buffett10='GEICO/buffett10', buffett15='GEICO/buffett15', munger='BNSF/c_munger', agm15l='GEICO/agm15')[m[1]]
    if re.match(r'article_(face|head)_h$', k): k = 'GEICO/' + k[:-1] + 'v'
    if k.startswith('pitchn'): k = '巴菲特与苹果/buffett_pitch'
    if k in REP: return k, REP[k]
    if '/' in k: d, n = k.split('/'); return k, json.load(open(f'../{d}/assets/media/credits.json')).get(n) or {}
    c = json.load(open('assets/media/credits.json')).get(k); return k, dict(use=c['caption'], artist=re.sub(r', (\d{4}-.*|photographer.*)$', '', c['author']), license=c['license'], page=c['source']) if c else {}
seen = set()
for k in sorted(ims):
    if re.match(r'doc_|nfm_sign|nfm_prop|(GEICO/)?article|pair_', k): continue       # 文件原页、报纸影印件：出处见上文与屏幕小字
    k, c = cred(k)
    if k in seen: continue
    seen.add(k)
    if not c: print('缺署名', k); continue
    if not c.get('license') or not c.get('page'): print('缺授权', k, c)
    use = ZH.get(k) or c.get('use') or c.get('desc'); who = c.get('artist') or ''; lib = '美国国会图书馆 · ' if 'loc.gov' in c['page'] else ''; w(f'- `{k}`：{use}；{who}；{lib}{c.get("license", "")}；{c["page"]}')
    tab.append((use, f'{who} · {lib}{c.get("license", "")}'))
w('\n## 声音\n')
from script import SOTS
UR = dict(hbo='https://archive.org/details/youtube-F6s2HAzMeL0', kun='https://archive.org/details/youtube-ieXLNVwshRU', fcic='美国金融危机调查委员会 2010-05-26 访谈录音（公开档案）', cnbc='CNBC Squawk Box，2026-07-15')
w(f'- 人物原声 {len(SOTS)} 段：全部原速、不改词、不拼接，入出点切在自然停顿。CNBC、Kunhardt/HBO 的片源没有开放授权，按短引用处理并在画面上署名；Kunhardt 的画面带片名水印，只用声音。\n')
for k, v in SOTS.items(): w(f'  - `{ts(SEG["sot_" + k]["start"] if "sot_" + k in SEG else SEG[k]["start"])}` {v["name"].replace(" · 原声", "")}，{v["srcname"]}（片源 {ts(v["in"])}—{ts(v["out"])}，{UR[v["src"]]}）：“' + ' '.join(a for a, _ in v['ph']) + '”')
w('')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章整录，逐句子序列 DTW 切句，对齐与逐字核对通过；各章音高、频谱、响度统一到全片（`src/voice_match.py`，只过一遍处理）；填充音“嗯”等全文排查（`src/scan_filler.py`）。旁白保持干声，不加混响、不垫噪底，不模仿任何真实人物。')
ti = list(dict.fromkeys(c['title'] for c in CU))
w(f'- 配乐：Scott Buckley（www.scottbuckley.com.au），CC BY 4.0，可商用、可改编、需署名。共 {len(ti)} 首，全片 {len(CU)} 段：一章一首完整的曲子，用乐曲自己的开头和收尾；曲内只在小节线上转接，转接点两侧的和声、音色、力度相近；《Shoulders of Giants》是主题动机，第三章轻轻出现，尾声回来，推到片尾。')
w('- 配乐署名（发布到视频平台时，**必须写进视频简介**；不要把成片音轨登记到 Content ID 一类的音频指纹库）：\n')
for x in ti: w(f'  - ‘{x}’ by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au')
w('\n- 混音：旁白优先，说话时旁白平均比配乐高约 13.6 LU，逐句不低于 10.5 LU；句间、章节卡、重拍处配乐放开；尾声蒙太奇逐步推到全片最高点。整片 −14 LUFS，编码前过一遍限幅，防止 AAC 编码后削波。能量曲线见 `docs/配乐能量曲线.png`。')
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
M0 = CH['mont'][0]; w(f'\n蒙太奇（{ts(M0)} 起）按乐曲小节剪：前 4 小节铺垫；{ts(M0 + 9.8)} 全奏起，每两拍（1.2 秒）换一家公司；{ts(M0 + 33.8)} 切到两个人；{ts(CH["mont"][1])} 乐曲落下，出片尾。')
w('\n## 版式审查\n\n`src/audit.py` 对竖版、横版各按每秒 8 次检查文字互压、停留时间、出界、压角标、闯字幕带、字号、线穿字，并每秒一次实测文字与底图的对比度；报告存在 `work/audit_v|h/report.txt`，两版均已清零。')
open('docs/SOURCES.md', 'w').write('\n'.join(out) + '\n')
tab = list(dict.fromkeys(tab))
T = '| 图片内容 | 作者与授权 |\n|---|---|\n' + '\n'.join(f'| {a} | {b} |' for a, b in tab)
art = re.sub(r'(## 配图与署名\n\n).*?(\n\n\*本文不构成)', lambda m: m[1] + T + m[2], art, flags=re.S); open('公众号长文.md', 'w').write(art)
print('SOURCES', len(out), '影片', len(films), '照片', len(ims))
