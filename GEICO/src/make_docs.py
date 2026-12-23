"""生成 docs/SOURCES.md（逐句出处含片中时间戳、原声、屏幕原话、数据口径、影像素材、配乐分段与卡点表）、docs/配乐能量曲线.png，
并把用到的影像写进 assets/media/ia_clips.json、把配图署名写进 公众号长文.md。用法：python3 src/make_docs.py work"""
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
CR = json.load(open('assets/media/credits.json')); IAF = 'assets/media/ia_clips.json'; IA = json.load(open(IAF)); CL = json.load(open(f'{work}/clips.json')); CU = json.load(open(f'{work}/music/cues.json'))
def ts(s): return f'{int(s // 60)}:{s % 60:04.1f}'
REFS = [s[0] for _, L in edit.V for s in L]
KUN, AGM = 'Kunhardt Film Foundation 巴菲特访谈', '1994 年伯克希尔·哈撒韦股东大会录像'
NAMES = {'ch%d' % (i + 1): f'第{"一二三四五六七"[i]}章 {n}' for i, n in enumerate(CHN)}
out = []; w = out.append
w('# 《买了三次——巴菲特与 GEICO》出处与口径\n')
w(f'片长 {ts(TL["total"])}。一手来源：伯克希尔历年致股东信、年报与季报、历年股东会逐字稿、巴菲特 1951 年发表在《商业与金融纪事报》上的短文（伯克希尔 2005 年年报影印件）、GEICO 1995 年委托书（SEC DEFM14A）。'
  '原声：1994 年伯克希尔股东会录像、Kunhardt Film Foundation 巴菲特访谈。巴菲特去世见伯克希尔公告（Business Wire，2026-12-01）。原文摘录、有冲突的数字和不用的流行说法见 `research/核实笔记.md`。\n')
w('## 逐句旁白\n'); cur = None
for l in LINES:
    if l[1] != cur: cur = l[1]; w(f'\n### {NAMES.get(cur, "开场")}\n')
    w(f'- `{ts(SEG[l[0]]["start"])}` {l[2]}' + (f'\n  - 出处：{l[5]}' if l[5] and l[5] != '—' else ''))
w('\n## 原声\n\n两段都是巴菲特的真实原声：原速、不改词、不拼接；入出点切在自然停顿，经离线语音识别逐句核对；出点前 1.5 秒单独查过，没有混入别人的声音。\n')
for i, s in SOTS.items():
    g = SEG['sot_' + i]; w(f'- `{ts(g["start"])}` 🔊 “{s["en"]}” —— {"".join(z for _, z in s["ph"])}\n  - 出处：{AGM if i == "losing" else KUN}，{IA["sot_" + i]["ia"]}（片源 {ts(IA["sot_" + i]["start"])} 起，{g["dur"]:.1f} 秒）')
w('- 股东会录像是第三方转载件，画面裁掉了转载水印与烧录字幕；片中一处听不清的短语，屏幕记作“…”。Kunhardt 访谈的画面带片名水印，只用声音。两段都没有开放授权，按短引用处理并署名。')
w('\n## 屏幕原话（英文原句 + 中文翻译）\n')
for t, en, zh, src in sorted(QT): w(f'- `{ts(t)}` **{src}**：“{en}” —— {zh}')
w('\n致股东信原文：https://www.berkshirehathaway.com/letters/letters.html ；1951 年文章影印件：https://www.berkshirehathaway.com/2005ar/2005ar.pdf 第 24 页。')
art = open('公众号长文.md').read()
w('\n## 数据口径\n\n' + re.search(r'## 数据口径\n\n(.*?)\n\n## ', art, re.S)[1])
w('- **飞轮、浮存金水池、判断灯、柱图里的说明**均为自绘示意；画面里不使用 GEICO、前进保险等公司的商标，“会说话的小壁虎”只用普通壁虎的实拍，不用其广告形象。')
films = {}; mix = set(); rep = set(); ims = set()
for r in REFS:
    if r.startswith('i:'): ims.add(r[2:])
    elif r.startswith('r:'): rep.add(r[2:].split('@')[0])
    elif re.match(r'm\d+@', r): mix.add(r.split('@')[0][1:])
    elif r.split('@')[0] in prep.FILMS: films.setdefault(r.split('@')[0], set()).add(float(r.split('@')[1]))
    elif not r.startswith('sot'): rep.add(r)
w(f'\n## 影像素材\n\n全片 {len(REFS)} 个镜头。\n\n### archive.org 公有领域影片（Prelinger 等）\n')
for f in sorted(films, key=lambda f: prep.FILMS[f][1]):
    p, n = prep.FILMS[f][:2]; u = 'https://archive.org/details/' + p.split('/')[0]; w(f'- {n}：{u}（取 {len(films[f])} 个镜头，约 {"、".join(ts(x)[:-2] for x in sorted(films[f]))}）')
    IA['film_' + f] = dict(source=n, ia=u, at=sorted(films[f]), note='只用画面；镜头表见 src/edit.py')
json.dump(IA, open(IAF, 'w'), ensure_ascii=False, indent=1)
slug = {}
for h in glob.glob(f'{work}/mx/lic/*.html'):
    k = os.path.basename(h)[:-5]; m = re.search(r'https://mixkit\.co/free-stock-video/([a-z0-9-]+-' + k + r')/?', open(h, errors='ignore').read())
    if m: slug[k] = m[1]
if slug: json.dump(slug, open('assets/media/mixkit.json', 'w'), indent=1, sort_keys=True)
elif os.path.exists('assets/media/mixkit.json'): slug = json.load(open('assets/media/mixkit.json'))
w(f'\n### Mixkit 实拍（Mixkit Free License，可商用；{len(mix)} 条，“Restricted”许可的一律不用）\n')
w('、'.join(f'[{slug[k][:-len(k) - 1].replace("-", " ")}](https://mixkit.co/free-stock-video/{slug[k]}/)' if k in slug else k for k in sorted(mix, key=int)))
w('\n### 沿用本系列前几期的素材\n\n' + '\n'.join(f'- `{r}`：来源见 `{r.split("/")[0]}/docs/SOURCES.md`' for r in sorted(rep)))
w('\n### 照片与文件影像\n'); tab = []
for k in sorted(ims):
    c = CR.get(k) or CR.get(k + '1951') or {}
    if not c: print('缺署名', k); continue
    who = c.get('artist') or ''; w(f'- `{k}`：{c.get("use") or c.get("desc") or c.get("title")}；{who}；{c.get("license", "")}' + (f'；{c["page"]}' if c.get('page') else '；伯克希尔 2005 年年报第 24 页影印件，按引用使用'))
    if c.get('page'): tab.append((c.get('use') or c.get('desc') or c.get('title'), who + ' · ' + ('美国国会图书馆 · ' if 'loc.gov' in c['page'] else '') + c.get('license', '')))
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章整录，逐句子序列 DTW 切句，对齐与逐字核对通过；各章音高、频谱、响度统一到全片（`src/voice_match.py`，只过一遍处理）；填充音“嗯”等全文排查（`src/scan_filler.py`）。旁白保持干声，不加混响、不垫噪底，不模仿任何真实人物。')
w('- 配乐：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用、需署名。共 ' + str(len({c['n'] for c in CU})) + ' 首：' + '、'.join(f'《{f[:-4]}》' for f in sorted({c['file'] for c in CU})) + '。按旁白的冲突、揭晓、转折重新剪辑，不循环；主题《Wounded》的钢琴在开场、卖早了、终章和片尾反复出现。')
w('- 混音：旁白与原声优先，逐句保证旁白比配乐高 14.5 LU 以上（平均约 17 LU）；原声下面配乐只留铺底（低约 24 LU）；整片 −14 LUFS，峰值 −1.0 dBFS。能量曲线见 `docs/配乐能量曲线.png`。')
w('\n### 配乐分段\n\n| 时间 | 曲目 | 取自曲中 |\n|---|---|---|')
for c in sorted(CU, key=lambda c: c['Ta']): w(f'| {ts(c["Ta"])}–{ts(c["Tb"])} | {c["file"][:-4]} | {ts(c["ta"])}–{ts(c["tb"])} |')
def label(t):
    for k, (a, b) in CH.items():
        if abs(t - a) < .3: return {'title': '片名', 'end': '片尾'}.get(k) or (NAMES[k] + '（章节卡）' if k in NAMES else k)
    if abs(t - TL['logo']) < .4: return '片尾 logo'
    for l in LINES:
        g = SEG[l[0]]
        if g['start'] - .25 <= t <= g['start'] + g['dur'] + .1:
            x = l[3] or l[2]; k = next((i for i, tt in g['ct'] if g['start'] + tt >= t - .06), 0); s = re.split('[，。？：；！]', x[k:])[0][:14]; return f'“{s.replace("盖可", "GEICO").replace("同航", "同行")}”'
    return '句间停顿'
w('\n### 卡点表（重拍与画面、关键词同帧）\n\n| 时间 | 落点 |\n|---|---|')
for c in sorted(CU, key=lambda c: c['T']):
    if c['hit']: w(f'| {ts(c["T"])} | {label(c["T"])} |')
w('\n## 版式审查\n\n`src/audit.py` 对竖版、横版各按每秒 8 次检查文字互压、停留时间、出界、压角标、闯字幕带、字号、线穿字，并每秒一次实测文字与底图的对比度；报告存在 `work/audit_v|h/report.txt`，两版均已清零。唯一保留项：片名前的“凭什么？”上屏 1.0 秒，它同时也是旁白和字幕，是刻意的停顿。')
open('docs/SOURCES.md', 'w').write('\n'.join(out) + '\n')
if os.path.exists(f'{work}/music/curve.png'): shutil.copy(f'{work}/music/curve.png', 'docs/配乐能量曲线.png')
tab = list(dict.fromkeys(x for x in tab if '缩小、边缘淡出' not in x[0] and '裁片' not in x[0]))
T = '| 图片内容 | 作者与授权 |\n|---|---|\n' + '\n'.join(f'| {a} | {b} |' for a, b in tab)
art = re.sub(r'(## 配图与署名\n\n).*?(\n\n\*本文不构成)', lambda m: m[1] + T + m[2], art, flags=re.S); open('公众号长文.md', 'w').write(art)
print('SOURCES', len(out), '影片', len(films), 'Mixkit', len(mix), '有链接', len([k for k in mix if k in slug]), '沿用', len(rep), '照片', len(ims))
