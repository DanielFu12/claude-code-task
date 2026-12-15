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
TITLE_ = '《不喜欢它的位置——巴菲特与台积电》'
w(f'# {TITLE_}出处与口径\n')
w(f'第二季第三期。片长 {ts(TL["total"])}。一手来源：伯克希尔 13F 持股报告（2022-09-30、2022-12-31、2023-03-31、2026-09-30）、台积电 2025 年年报与 Form 20-F、'
  '台积电 4Q25 与 3Q26 业绩新闻稿及 4Q25 业绩会、台积电与 Apple 新闻稿、英特尔 2025 年年报、CNBC 巴菲特档案 2023 年股东会逐字稿；核实过程见 `research/核实笔记.md`。\n')
w('**口径原则**：13F 只给季末持股和季末市值，不给买卖日期和成交价，所以只说“三季度买入、四季度大幅减持、一季度清仓”“从买入到清仓最多九个月”，不算这笔买卖的盈亏；'
  '“约值 219 亿美元”= 60,060,880 份 × 2026-11-30 收盘价 365.37 美元，为本片推算（只按股价，不含分红和税）；伯克希尔持有的是美国存托凭证（ADR），1 份对应 5 股台股；'
  '市场份额是 TrendForce“前十大晶圆代工厂收入”口径；公开资料没有写明是谁拍板买入，片中买卖主语一律用“伯克希尔”。\n')
w('## 逐句旁白\n')
cur = None
for lid, ch, text, say, mood, src in LINES:
    if ch != cur:
        w(f'\n### {CHN.get(ch) or "开场"}\n'); cur = ch
    w(f'- `{ts(SEG[lid]["start"])}` {text}' + (f'\n  - 出处：{src}' if src else ''))
w(f'\n### 片尾\n\n- `{ts(TL["chapters"]["end"][0])}` 无旁白：下期预告的落版字“下期 · 精密铸件”化作粒子，汇聚成「巴芒价值」logo')
w('\n## 原声\n')
w('本期没有原声。2023 年伯克希尔股东会的视频收在 CNBC 巴菲特档案，网站拒绝直接下载（不绕过验证）；巴菲特的原话只用屏幕引语卡，措辞按 CNBC 逐字稿（上午场第 26 节）核对。\n')
w('## 屏幕原话（英文原句 + 中文翻译）\n')
for k, (en, cn, who) in QUOTES.items():
    w(f'- **{who}**：“{en}” —— {cn}')
w('- 另：屏幕引用 13F 信息表、台积电 2025 年年报与 20-F、Apple Newsroom 2025-02-24、伯克希尔 2020 年致股东信原文。')
w('\n## 数据口径\n')
w('- 伯克希尔持股（13F）：2022-09-30 台积电 ADR 60,060,880 份、市值 4,117,774 千美元；2022-12-31 8,292,724 份、617,725,010 美元（减少 86.2%）；2023-03-31 无；2026-09-30 无。')
w('- 台积电 2025 年：营收 3.809 万亿新台币 / 1224.2 亿美元，毛利率 59.9%，营业利润率 50.8%，ROE 35.4%，资本开支 409 亿美元；五年资本开支 1670 亿美元、研发 300 亿美元；2026 年资本预算 520–560 亿美元。')
w('- 台积电 2025 年业务：305 种工艺、534 家客户、12,682 种产品；出货 1500 万片 12 英寸约当晶圆；按平台 HPC 58%、智能手机 29%；按客户总部所在地北美 75%；最大客户 19%、前十大 78%（20-F）。')
w('- 台积电 2026 年三季度：营收 467.2 亿美元，毛利率 66.4%；2 纳米 8%、3 纳米 33%、5 纳米 28%、7 纳米 10%，7 纳米及更先进合计 79%（董事会尚未通过）。')
w('- 份额：TrendForce 2026-09-09，2026 年二季度前十大晶圆代工厂收入，台积电 72.5%、三星 5.9%。英特尔代工 2025 年经营亏损 103.18 亿美元（英特尔 2025 年年报）。')
w('- 股价：台积电 ADR 月末收盘价（雅虎财经，未按分红调整，`assets/media/tsm_monthly.csv`）；2022-09-30 收盘 68.56 美元，2026-11-30 收盘 365.37 美元。')
w('- 示意画面（持股条、晶圆示意、环形图、厂区位置地图、生态环）均为示意；客户只写名字，自绘图形不使用任何公司的商标。')
w('\n## 影像素材\n')
_SRC = ''.join(open(os.path.join(ROOT, 'src', f_)).read() for f_ in ('gg.py', 'gg_base.py', 'common.py', 'media.py'))
USED = lambda k: f"'{k}'" in _SRC                      # 只列成片里实际用到的素材
for k, v in [(k, v) for k, v in IA.items() if USED(k)]:
    w(f'- `{k}`：{v["source"]}（片源起点 {v["start"]}s，{v["dur"]}s）{("—— " + v["note"]) if v.get("note") else ""}，{v["ia"]}')
w('\n影像只取画面、不用原声，画面上逐镜署名；回顾片段 `s1_apple`、`s1_japan` 取自本系列《十年苹果》《东京下注》成片（只取画面，画面标「回顾 · 某期」）。新闻与资料影像（非凡新闻、首相官邸、白宫、意法半导体、IBM 研究院）均取自维基共享资源、授权见上表；新闻影像裁掉台标和字幕，意法半导体、IBM 的厂内画面在画面署名里标明是谁家的工厂，不当作台积电工厂。照片：')
for k, v in [(k, v) for k, v in CR.items() if USED(k)]:
    w(f'- `{k}`：{v.get("title") or v.get("file")}，{v.get("artist", "")}，{v.get("license", "")}，{v["page"]}')
w('\n照片来自维基共享资源（逐张核对授权，作者与协议见上表；`src/fetch_commons.py`、`src/fetch_commons2.py` 下载；第二批因原图限流，取维基共享资源的标准缩略图与转码视频）。')
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色 multi_male_liufei2_v3_uranus_bigtts），每章一条录完（段内不拼接），另逐句合成参考音频只用于对齐；逐句 DTW 切句（`src/tts_take.py`、`src/voice_build.py`）。'
  '对齐校验全部通过；各章分开录，音高、亮度、响度各章不同：用 `src/voice_match.py` 对所有章一视同仁地只过一遍处理——每章音高（Praat 基频，有声帧中位数）常数平移到全片中位数、一次 Praat 重合成，长时平均频谱逐章对齐（±4 dB 内，10.5 kHz 以上不动），有声响度逐章对齐；复测逐句切片，各章音高与全片相差 ≤0.1 个半音，主要频带偏差 ≤2 dB（2026-12-15 起；此前按 pYIN 误测的结果只给个别章再单独移调一遍，那几章声色与别的章对不上）；有声语速 4.8–6.0 字/秒。逐句中文识别（`src/check_vo.py`）最低相似度 0.92，差异为同音字（它/他、飞/非等）。')
w('- 成片：竖版 1080×1920 与横版 1920×1080 两条（同一次渲染、同一条音轨；横版按区域重新排版，见 `src/film.py` 的 landscape）。不再输出预览版，成片不入库。')
# 配乐：授权音乐按叙事剪辑卡点（src/score_cues.py）
import score_cues as SC
SC.CUES.clear(); SC.HITS.clear(); SC.plan()
_hn = [('h2', '百分之八十六', '“百分之八十六”'), ('h4', '两百一十九亿', '“两百一十九亿”'), ('c1e', '我不喜欢', '“我不喜欢它的位置”'), ('c2e', '二纳米', '“二纳米”'),
       ('c3g', '三十五元', '“三十五元”'), ('c4b', '百分之七十二点五', '“百分之七十二点五”'), ('c4e', '跟不起', '“跟不起的，只能退出”'),
       ('c5f', '护城河挡得住', '“护城河挡得住对手”'), ('c6a', '两百一十九亿', '“两百一十九亿”（再现）'), ('c7e', '再好的公司', '“再好的公司”')]
HITNAME = {round(SC.WT(i, w_), 3): lab for i, w_, lab in _hn}
HITNAME.update({round(TL['chapters']['title'][0], 3): '片名', round(TL['logo'], 3): '片尾 logo'})
HITNAME.update({round(TL['chapters'][c][0], 3): '第' + '一二三四五六七'[int(c[2]) - 1] + '章章节卡' for c in ('ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7')})
HITNAME.update({round(SC.S('c3e'), 3): '“钱从哪来？”', round(SC.S('c4f'), 3): '“第二道坎”', round(SC.S('c4g'), 3): '“第三道坎”', round(SC.S('c7c'), 3): '“第二”（台阶 2）', round(SC.S('c7d'), 3): '“第三”（台阶 3）'})
used = sorted({c['name'] for c in SC.CUES})
w('- 配乐（`src/score_cues.py`，沿用第一期第二版的做法）：用高质量授权音乐按旁白剪辑、卡点。本期先做了开场约 97 秒的小样（`配乐小样_台积电_开场.m4a`）。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名）：'
  + '、'.join('《' + SC.TRACKS[n][0][:-4] + '》' for n in used) + '。')
w('  - 做法：每段把曲子的某一段放到时间线上；两个锚点之间最多变速 ±3%（ffmpeg atempo），让曲子里的齐奏或段落进入正好落在关键词、章节卡和片尾 logo 上；'
  '重拍前留 0.4–0.6 秒真正的静默；“一股不剩”与设问处整段静默；回顾日本商社的段落换成《Clean Soul》钢琴；第三章的《Floating Cities》在第五章台积电分散布局时再现，第一章的《Ice Flow》在下期预告再现；第四章“三道坎”与第七章“三件事”做成逐级加强的台阶；同一首曲子的同一段不重复使用。')
w('  - 自检：全片配乐按 2 秒窗口统计能量，没有连续 20 秒起伏小于 2 dB 的平直段（`docs/配乐能量曲线.png`）；说话时旁白比配乐高约 17 LU。')
w('\n### 配乐分段表\n')
w('| 时间线 | 曲目 | 曲中段落 | 变速 |'); w('|---|---|---|---|')
for c in SC.CUES:
    w(f"| {ts(c['Ta'])}–{ts(c['Tb'])} | {SC.TRACKS[c['name']][0][:-4]} | {c['ta']:.1f}–{c['tb']:.1f} s | {(c['rate'] - 1) * 100:+.1f}% |")
w('\n### 卡点表（重拍与画面同帧）\n')
w('| 时间 | 落点 |'); w('|---|---|')
for h in sorted(set(SC.HITS)):
    w(f'| {ts(h)} | {HITNAME.get(round(h, 3), "")} |')
w('')
w('- 混音（`src/audio_mix.py`）：旁白 70 Hz 高通、2.2:1 轻压缩，保持干声（不加房间混响、不垫噪底，2026-12-12 起）；配乐保留自身起伏（各章只做 ±3 dB 内的校平）；'
  '闪避放在最后一步（−9 dB，人声频段再 −3 dB，重拍只短暂放开 35%），配乐短时电平封顶在旁白电平以下 6 dB（句间、片名卡、章节卡不冒过旁白），说话时旁白比配乐高约 17 LU（实测 16.7 LU，2026-12-15 按用户反馈再调小）；线性增益到 −14 LUFS 并限峰。'
  '旁白不模仿、不合成任何真实人物的声音。')
open(os.path.join(ROOT, 'docs', 'SOURCES.md'), 'w').write('\n'.join(out) + '\n')
print('docs/SOURCES.md', len(out), 'lines')


# ------------------------------------------------------------------ docs/脚本.md：旁白全文（含时间戳与原声）
o = []; w = o.append
w(f'# {TITLE_}旁白脚本（第二季第三期）\n')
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
