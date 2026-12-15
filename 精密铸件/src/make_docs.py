"""生成 docs/SOURCES.md：逐句旁白的出处（含片中时间戳）、原声、屏幕原话、数据口径、影像素材与配乐说明。时间戳取自 work/timeline.json。"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, QUOTES, CHAPTERS, SOTS, SOT_SRC
WHO = {'buffett': '巴菲特'}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
work = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work')
TL = json.load(open(os.path.join(work, 'timeline.json')))
IA = json.load(open(os.path.join(ROOT, 'assets', 'media', 'ia_clips.json')))
CR = json.load(open(os.path.join(ROOT, 'assets', 'media', 'credits.json')))
SEG = {s['id']: s for s in TL['segs']}
CHN = {c[0]: c[1] for c in CHAPTERS}


def ts(sec): return f'{int(sec // 60)}:{sec % 60:04.1f}'


def sot_line(sid, so):
    sg = SEG['sot_' + sid]
    return (f'- `{ts(sg["start"])}` 🔊 **{WHO[so["who"]]}原声**：“{so["en"]}” —— ' + ''.join(c for _, c in so['ph']) +
            f'\n  - 出处：{so.get("srcname", SOT_SRC)}' + (f'，片中 {so["ts"]}' if so.get('ts') else '') + '（切点见 `src/cut_sot.py`、`work/sot/sot.json`）')


out = []; w = out.append
TITLE_ = '《买贵了——巴菲特与精密铸件》'
w(f'# {TITLE_}出处与口径\n')
w(f'第二季第四期。片长 {ts(TL["total"])}。一手来源：PCC 并购委托书（DEFM14A，2015-10-13）、PCC 与伯克希尔联合新闻稿（2015-08-10）、PCC 2015 财年 10-K、'
  '伯克希尔 2015/2016/2019–2025 年 10-K、伯克希尔 1989/2015/2020/2025 年致股东信、FTC 1999 年同意令分析（联邦公报）、豪梅特 2025 年 10-K、'
  '《航空周刊》2020-02-07、Leeham News 2026-09-09、波音交付新闻稿、FAA 停飞令、国际航空运输协会 2021-02-03；核实过程见 `research/核实笔记.md`。\n')
w('**口径原则**：买价一律用约 327 亿美元（伯克希尔 2016 年年报的总对价，含此前已持有的股份，不含承接的债务）；“约 21 倍”= 327 亿 ÷ 2015 财年净利润 15.33 亿，为本片推算'
  '（巴菲特说的是并购委托书里的 EBITDA 倍数“远高于以往任何一笔收购”，片中按 EBITDA 口径表述，不说 21 倍是史上最高）；“约 100 亿”减值是伯克希尔 2020 年二季度税前减值中与 PCC 有关的部分；'
  '税前利润 2015 财年取 PCC 自己的利润表，2020–2023 年取伯克希尔年报给出的金额，其余年份按年报给出的增幅推算（本片推算，口径大致可比）。'
  '2026-12-01 之后的事，主语一律是“伯克希尔”。\n')
w('## 逐句旁白\n')
cur = None
for lid, ch, text, say, mood, src in LINES:
    if ch != cur:
        w(f'\n### {CHN.get(ch) or "开场"}\n'); cur = ch
    w(f'- `{ts(SEG[lid]["start"])}` {text}' + (f'\n  - 出处：{src}' if src else ''))
w(f'\n### 片尾\n\n- `{ts(TL["chapters"]["end"][0])}` 无旁白：下期预告的落版字“下期 · 伊斯卡”化作粒子，汇聚成「巴芒价值」logo')
w('\n## 原声\n')
w('本期没有原声。巴菲特关于精密铸件的话都出自股东信和收购公告的文字，只用屏幕引语卡呈现。\n')
w('## 屏幕原话（英文原句 + 中文翻译）\n')
for k, (en, cn, who) in QUOTES.items():
    w(f'- **{who}**：“{en}” —— {cn}')
w('- 另：屏幕引用伯克希尔 2016 年年报（无形资产）、2020 年年报（减值）、2020 年致股东信原文页面。')
w('\n## 数据口径\n')
w('- 收购：2015-08-10 公布，每股 235 美元现金；2016-01-29 完成，总对价约 327 亿美元（伯克希尔 2016 年 10-K）。经过（太阳谷、两次报价、请求加价）按并购委托书“Background of the Merger”。')
w('- PCC 2015 财年（截至 2015-03-29）：销售额约 100 亿美元、净利润 15.33 亿美元；航空约占销售的 70%；锻造压机最高 5 万吨（PCC 2015 财年 10-K）。')
w('- 护城河：多数主要市场排第一或第二（PCC 10-K）；《航空周刊》2020：航空铸件由豪梅特与 PCC 两家主导、都在提价；FTC 1999：钛合金航空结构铸件全世界有能力的供应商 4 家，'
  'PCC 收购怀曼-戈登须剥离 2 座铸造厂；伯克希尔 2025 年致股东信：2025 年 2 月宾州工厂失火后没有一家客户转单、700 多种零件独家供应。')
w('- 周期：波音交付 2018 年 806 架、2019 年 380 架、2020 年 157 架（波音公告）；2020 年全球航空客运量（RPK）比上一年少 65.9%（国际航空运输协会 2021-02-03）。')
w('- 减值：伯克希尔 2020 年二季度税前减值中与 PCC 有关约 100 亿美元；巴菲特信里的“110 亿美元”为全年税后减值合计（含卡夫亨氏份额）。')
w('- 税前利润（亿美元）：2015 财年 25.4；2020 6.5；2021 约 12；2022 约 12；2023 约 15；2024 约 18.7；2025 约 25.0（部分年份为本片推算）。十年里收入只多了约 8%。')
w('- 回顾 · 可口可乐：1988 年买入时市盈率约 15 倍、净资产收益率 34.7%；1998 年市盈率约 47 倍，此后股价约 16 年没有回到 1998 年高点（可口可乐 1993、1998 年年报，股价日线）。')
w('- 示意画面（时间轴、四家供应商、温度对照、叶片剖面、天平、周期示意、柱状图与折线图）均为示意；自绘图形不使用任何公司的商标。')
w('\n## 影像素材\n')
_SRC = ''.join(open(os.path.join(ROOT, 'src', f_)).read() for f_ in ('gg.py', 'gg_base.py', 'common.py', 'media.py'))
USED = lambda k: f"'{k}'" in _SRC                      # 只列成片里实际用到的素材
for k, v in [(k, v) for k, v in IA.items() if USED(k)]:
    w(f'- `{k}`：{v["source"]}（片源起点 {v["start"]}s，{v["dur"]}s）{("—— " + v["note"]) if v.get("note") else ""}，{v["ia"]}')
w('\n影像只取画面、不用原声，画面上逐镜署名；回顾片段 `s1_ko88`、`s1_ko98` 取自本系列《巴菲特与可口可乐》横版成片（只取画面，画面标「回顾 · 可口可乐」）。'
  '别家工厂与总装线（波音、空客、GE、罗罗、普惠、西门子、达美航空等）的画面，都在画面署名里写明是谁家的，不当作精密铸件的工厂。照片：')
for k, v in [(k, v) for k, v in CR.items() if USED(k)]:
    w(f'- `{k}`：{v.get("title") or v.get("file")}，{v.get("artist", "")}，{v.get("license", "")}，{v["page"]}')
w('\n照片与视频来自维基共享资源与美国政府公有领域资料（逐张核对授权，作者与协议见上表；`src/fetch_commons2.py` 下载，原图限流时取标准缩略图与转码视频）。')
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），每章一条录完（段内不拼接），逐句 DTW 切句，对齐校验全部通过；各章分开录，音高、亮度、响度各章不同：用 `src/voice_match.py` 对所有章一视同仁地只过一遍处理——每章音高（Praat 基频，有声帧中位数）常数平移到全片中位数、一次 Praat 重合成，长时平均频谱逐章对齐（±4 dB 内，10.5 kHz 以上不动），有声响度逐章对齐；复测逐句切片，各章音高与全片相差 ≤0.1 个半音，主要频带偏差 ≤2 dB（2026-12-15 起；此前按 pYIN 误测的结果只给个别章再单独移调一遍，那几章声色与别的章对不上）；'
  '有声语速 5.1–5.9 字/秒。多音字按读音替换后送合成：“同行”读 tóng háng（送“同航”）、“这一行”“行当”“周期行业”同理。')
w('- 成片：竖版 1080×1920 与横版 1920×1080 两条，同一条旁白、配乐与时间线；横版按 1920×1080 原生渲染、逐镜头摆位（`ORIENT=h`）。成片不入库。')
import score_cues as SC
SC.CUES.clear(); SC.HITS.clear(); SC.plan()
_hn = [('h3', '三百二十七亿', '“三百二十七亿”'), ('c1c', '开出每股', '“开出每股两百三十五”'), ('c2c', '一千三百', '“一千三百多度”'),
       ('c2e', '五万吨', '“五万吨”'), ('c3f', '没有一家', '“没有一家客户”'), ('c4b', '二十一倍', '“二十一倍”'),
       ('c5d', '约一百亿', '“约一百亿”'), ('c6b', '约二十五亿', '“约二十五亿”')]
HITNAME = {round(SC.WT(i, w_), 3): lab for i, w_, lab in _hn}
HITNAME.update({round(TL['chapters']['title'][0], 3): '片名', round(TL['logo'], 3): '片尾 logo'})
HITNAME.update({round(TL['chapters'][c][0], 3): '第' + '一二三四五六七'[int(c[2]) - 1] + '章章节卡' for c in ('ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7')})
HITNAME.update({round(SC.S('c1f'), 3): '“收购完成”', round(SC.S('c3c'), 3): '“第二关”', round(SC.S('c5b'), 3): '“疫情”', round(SC.S('c7e'), 3): '“好公司，也要买在好价格上”'})
used = sorted({c['name'] for c in SC.CUES})
w('- 配乐（`src/score_cues.py`）：用高质量授权音乐按旁白剪辑、卡点。本期先做了开场约 90 秒的小样（`work/sample/opening_sample.mp3`）。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名），本系列此前各期都没用过：'
  + '、'.join('《' + SC.TRACKS[n][0][:-4].replace(' v2', '') + '》' for n in used) + '。')
w('  - 做法：每段把曲子的某一段放到时间线上；两个锚点之间最多变速 ±3%，让曲子里的齐奏或段落进入正好落在关键词、章节卡和片尾 logo 上；重拍前留约 0.4 秒真正的静默；'
  '引语卡下面只留铺底（“付的钱太多了”“同行里最好的”“这一次犯得很大”）；回顾可口可乐两处用同一首《Echoes of Time》的回顾动机；各段按 LUFS 匹配响度；同一首曲子的同一段不重复使用。')
w('  - 自检：全片配乐按 2 秒窗口统计能量（`docs/配乐能量曲线.png`）；说话时旁白比配乐高约 19.1 LU，逐句最低 16.0 LU（实测，`work/music/per_line.json`）；配乐重拍只在片名、章节转场和片尾 logo 的停顿处放开（`work/music/open_hits.json`）。')
w('\n### 配乐分段表\n')
w('| 时间线 | 曲目 | 曲中段落 | 变速 |'); w('|---|---|---|---|')
for c in SC.CUES:
    w(f"| {ts(c['Ta'])}–{ts(c['Tb'])} | {SC.TRACKS[c['name']][0][:-4]} | {c['ta']:.1f}–{c['tb']:.1f} s | {(c['rate'] - 1) * 100:+.1f}% |")
w('\n### 卡点表（重拍与画面同帧）\n')
w('| 时间 | 落点 |'); w('|---|---|')
for h in sorted(set(SC.HITS)):
    w(f'| {ts(h)} | {HITNAME.get(round(h, 3), "")} |')
w('')
w('- 混音（`src/audio_mix.py`）：旁白高通、轻压缩，保持干声（不加房间混响、不垫噪底，2026-12-12 起）；配乐保留自身起伏；闪避放在最后一步（说话时全频 −11 dB、人声频段再 −5 dB，逐句保底旁白高出配乐 ≥ 16 LU），配乐整体 −25.5 LUFS；重拍只在片名、章节转场、片尾 logo 的停顿处放开；线性增益到 −14 LUFS 并限峰（实测 −14.0 LUFS，峰值 −1.0 dBFS）。'
  '旁白不模仿、不合成任何真实人物的声音。')
open(os.path.join(ROOT, 'docs', 'SOURCES.md'), 'w').write('\n'.join(out) + '\n')
print('docs/SOURCES.md', len(out), 'lines')


# ------------------------------------------------------------------ docs/脚本.md：旁白全文（含时间戳与原声）
o = []; w = o.append
w(f'# {TITLE_}旁白脚本（第二季第四期）\n')
w(f'片长 {ts(TL["total"])}。出处见 `docs/SOURCES.md`，核实过程与勘误见 `research/核实笔记.md`。旁白按章整录（docs/旁白一致性与自然衔接.md）。\n')
CHE = {c[0]: c for c in CHAPTERS}
cur = None
w(f'\n## 开场（0:00.0）\n')
for lid, ch, text, say, mood, src in LINES:
    if ch != cur and ch in CHE and CHE[ch][1]:
        c = CHE[ch]; en = c[2] if len(c) > 2 and isinstance(c[2], str) else ''
        st = TL['chapters'].get(ch, [SEG[lid]['start']])[0]
        w(f'\n## {c[1]}' + (f'  ·  {en}' if en else '') + f'（{ts(st)}）\n')
    cur = ch
    w(f'- `{ts(SEG[lid]["start"])}` {text}')
    for sid, so in SOTS.items():
        if so['after'] == lid: w(f'  - 🔊 原声（{so["srcname"]}）：“{so["en"]}”')
w(f'\n## 片尾（{ts(TL["chapters"]["end"][0])}）\n')
w('- 无旁白：下期预告的落版字化作粒子，汇聚成「巴芒价值」logo。')
open(os.path.join(ROOT, 'docs', '脚本.md'), 'w').write('\n'.join(o) + '\n')
print('docs/脚本.md', len(o), 'lines')


# ------------------------------------------------------------------ 配乐能量曲线（制作宪章 三.3：自检要量化）
import numpy as np, soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m, sr = sf.read(os.path.join(work, 'music', 'score_raw.wav')); m = m.mean(1) if m.ndim > 1 else m
tt = np.arange(0, len(m) / sr - 2, 1.0)
db = [20 * np.log10(np.sqrt(np.mean(m[int(t * sr):int((t + 2) * sr)] ** 2)) + 1e-6) for t in tt]
fig, ax = plt.subplots(figsize=(14, 3.2), dpi=120)
ax.plot(tt, db, color='#d9a441', lw=1.4)
for h in sorted(set(SC.HITS)): ax.axvline(h, color='#c0392b', lw=0.8, alpha=0.6)
for k, (a_, b_) in TL['chapters'].items():
    ax.axvspan(a_, a_ + 0.01, color='#555'); ax.text(a_ + 1, max(db) + 1, k, fontsize=7, color='#333')
ax.set_xlim(0, tt[-1]); ax.set_ylim(-45, max(db) + 4); ax.set_xlabel('s'); ax.set_ylabel('dB (2 s RMS)')
ax.set_title('Music energy curve (red lines = hit points)')
fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'docs', '配乐能量曲线.png')); print('docs/配乐能量曲线.png')
