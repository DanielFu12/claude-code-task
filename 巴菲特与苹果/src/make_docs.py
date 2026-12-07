"""生成 docs/SOURCES.md（第二版）：数据口径、逐句旁白出处（含片中时间戳）、屏幕原话出处、素材授权、配乐分段表与卡点表；
另画 docs/配乐能量曲线.png（制作宪章 三.3：自检要量化）。时间戳取自 work/timeline.json。
python3 src/make_docs.py work
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, QUOTES, TEASE, CHAPTERS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
work = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work')
TL = json.load(open(os.path.join(work, 'timeline.json')))
C = json.load(open(os.path.join(ROOT, 'data', 'calc.json')))
CR = json.load(open(os.path.join(ROOT, 'assets', 'media', 'credits.json')))
IA = json.load(open(os.path.join(ROOT, 'assets', 'media', 'ia_clips.json')))
SEG = {s['id']: s for s in TL['segs']}
LET = 'https://www.berkshirehathaway.com/letters/'


def ts(sec):
    d = int(round(sec * 10)); return f'{d // 600}:{(d % 600) / 10:04.1f}'


def first_use(qid):
    """引语卡所在镜头的第一句旁白：film_ch*.py 里 quote_card 调用之前最近的“# ---- 句号”注释"""
    import re, glob
    for f in sorted(glob.glob(os.path.join(ROOT, 'src', 'film_ch*.py'))):
        src = open(f).read()
        m = re.search(r"quote_card\(cv, '%s'" % qid, src)
        if not m: continue
        heads = re.findall(r"# ---- (\w+)", src[:m.start()])
        if heads: return heads[-1]
    return None


MEET = 'https://steadycompounding.com/transcript/'
QSRC = {
    'q2017dq': ('CNBC Squawk Box 访谈，2017-02-27', 'https://www.cnbc.com/id/104681222?view=story'),
    'q2017': ('CNBC Squawk Box 访谈，2017-02-27', 'https://fortune.com/2017/02/27/warren-buffett-apple-shares'),
    'q2018': ('伯克希尔 2018 年股东大会（2018-05-05）', 'https://buffett.cnbc.com/video/2018/05/05/warren-buffett-supports-apples-stock-buyback-program.html'),
    'q2020flip': ('CNBC Squawk Box 访谈，2020-02-24', 'https://www.cnbc.com/2020/02/24/warren-buffett-says-he-finally-has-an-iphone.html'),
    'q2020best': ('CNBC Squawk Box 访谈，2020-02-24', 'https://www.cnbc.com/2020/02/24/warren-buffett-says-apple-is-probably-the-best-business-i-know-in-the-world.html'),
    'q2020third': ('CNBC Squawk Box 访谈，2020-02-24', 'https://www.cnbc.com/2020/02/24/warren-buffett-says-apple-is-probably-the-best-business-i-know-in-the-world.html'),
    'q2021': ('2021 年致股东信', LET + '2021ltr.pdf'),
    'q2023a': ('伯克希尔 2023 年股东大会（2023-05-06）', MEET + 'brk-2023/'),
    'q2023b': ('伯克希尔 2023 年股东大会（2023-05-06）', MEET + 'brk-2023/'),
    'q2023c': ('伯克希尔 2023 年股东大会（2023-05-06）', MEET + 'brk-2023/'),
    'q2024am': ('伯克希尔 2024 年股东大会（2024-05-04）', MEET + 'brk-2024/'),
    'q2024nfm': ('伯克希尔 2024 年股东大会（2024-05-04）', MEET + 'brk-2024/'),
    'q2024greatest': ('伯克希尔 2024 年股东大会（2024-05-04）', MEET + 'brk-2024/'),
    'q2024a': ('伯克希尔 2024 年股东大会（2024-05-04）', 'https://buffett.cnbc.com/video/2024/05/06/buffett-prospect-of-higher-tax-rate-in-the-future-made-sale-of-apple-shares-more-attractive-now.html'),
    'q2024b': ('伯克希尔 2024 年股东大会（2024-05-04）', MEET + 'brk-2024/'),
    'q2024c': ('伯克希尔 2024 年股东大会（2024-05-04）', MEET + 'brk-2024/'),
    'q2024tax': ('2024 年致股东信', LET + '2024ltr.pdf'),
    'q2025': ('伯克希尔 2025 年股东大会（2025-05-03）', 'https://buffett.cnbc.com/video/2025/05/05/tim-cook-has-made-berkshire-a-lot-more-money-than-i-have.html'),
    'q2004': ('2004 年致股东信', LET + '2004ltr.pdf'),
    'qduan2006a': ('美联社（AP）报道，2006 年（段永平拍得与巴菲特共进午餐）', ''),
    'qduan2006': ('美联社（AP）报道，2006 年（段永平拍得与巴菲特共进午餐）', ''),
    'qduan2018': ('段永平浙江大学讲座，2025-01-05（回忆 2018 年与巴菲特的晚餐）', ''),
    'qduan2024': ('段永平网络问答，2024-09-12，收录于《大道：段永平投资问答录》', ''),
}

out = []; w = out.append
w('# 《十年苹果——巴菲特为什么卖掉了大半》资料来源、引语出处与素材授权（第二版）\n')
w(f'成片时长 {ts(TL["total"])}。下文时间戳为该句旁白在成片中开始的时刻（由 `work/timeline.json` 自动生成，竖版、横版共用同一条时间线）。\n')

w('## 1. 事实前提与行情\n')
w('- **巴菲特去世**：[伯克希尔公告（Business Wire，2026-12-01）](https://www.businesswire.com/news/home/20261201817704/en/Berkshire-Hathaway-Announces-the-Passing-of-Warren-E.-Buffett-its-Chairman-Emeritus)：'
  '以名誉董事长身份安详离世，享年 96 岁；公告未公布死因，片中不推测。格雷格·阿贝尔自 2026-01-01 起任首席执行官。')
w(f'- **行情**：Yahoo Finance 日线（`data/aapl_daily.json`，拆股调整）。苹果历史最高收盘 {C["ath"]["date"]} ${C["ath"]["close"]:.2f}；'
  f'本片所有市值、收益均按 **{C["asof"]} 收盘 ${C["close"]:.2f}** 计算（`data/calc.py` 的 ASOF）。')
w('- **市值约 5.2 万亿美元**：$358.54 × 苹果 FY2026 10-K 期末流通股约 145.3 亿股 ≈ $5.21 万亿（本片推算）。\n')

w('## 2. 持仓（伯克希尔 13F，CIK 1067983；2020 年 1 拆 4 已调整）\n')
w('| 季度末 | 持股 |'); w('|---|---|')
for per, sh in C['holdings']:
    w(f'| {per} | {int(sh):,} |')
w(f'\n- 峰值：{C["peak"]["period"]} 约 {C["peak"]["shares"] / 1e8:.2f} 亿股（“可最多的时候，伯克希尔持有超过 10 亿股”）。')
w(f'- 截至 2026-09-30 的 13F：{C["shares_now"]:,} 股（约 2.28 亿股），与 2025 年底相同——2026 年起没有再卖；苹果仍是第一大持仓。')
s23 = C['sells_since_2023']
w(f'- 2023 年 9 月底约 9.16 亿股 → 此后两年多卖出 {s23["shares"] / 1e8:.2f} 亿股（约四分之三），按各季度减持股数 × 季度日均价估算，套现约 ${s23["proceeds_est"] / 1e8:,.0f} 亿，'
  f'估算均价约 ${s23["avg_price"]:.0f}（本片估算，税前）。')
w(f'- “假如一股不卖”：9.16 亿股 × ${C["close"]:.2f} ≈ ${C["value_if_held_915m"] / 1e8:,.0f} 亿（本片推算）。')
w('- 2024 年第二季度一个季度卖出约 3.89 亿股（13F 2024Q1 → 2024Q2 的差），接近当时持仓的一半。\n')

w('## 3. 总账与年化回报（`data/calc.py` → `data/calc.json`，全部税前、本片估算）\n')
w(f'- 累计买入约 ${C["est_buys"] / 1e8:,.0f} 亿（各季度增持股数 × 季度日均价；伯克希尔 2018 年报持仓表官方成本 ${C["cost_official_2018"] / 1e8:,.0f} 亿，与估算一致）。')
w(f'- 卖出所得约 ${C["est_sells"] / 1e8:,.0f} 亿；累计股息约 ${C["cum_dividends_est"] / 1e8:,.0f} 亿（每股股息 × 除息日前一季末持股）；'
  f'剩下的 {C["shares_now"] / 1e8:.2f} 亿股 × ${C["close"]:.2f} ≈ ${C["value_now"] / 1e8:,.0f} 亿。')
w(f'- 合计约 ${C["total_value_est"] / 1e8:,.0f} 亿，约为投入的 **{C["total_multiple_est"]:.1f} 倍**。')
w(f'- 年化回报：按每季度买卖与股息的实际时间计算内部收益率，约 **{C["irr_aapl"] * 100:.1f}%**；同额同时点买入标普 500 全收益指数（^SP500TR，`data/sp500tr_daily.json`）并持有至 {C["asof"]}，'
  f'约值 ${C["sp500_same_buys"] / 1e8:,.0f} 亿，年化约 **{C["irr_sp500_same_buys"] * 100:.1f}%**。片中“差不多是它的两倍”= {C["irr_aapl"] * 100:.1f}% ÷ {C["irr_sp500_same_buys"] * 100:.1f}%。')
pp = C['pe_points']
w(f'- 市盈率（季度日均价 ÷ 上一财年摊薄每股收益，苹果 10-K，拆股调整）：2016 年四季度约 {pp["q4_2016"]:.0f} 倍；2018 年一季度约 {pp["q1_2018"]:.0f} 倍；'
  f'2024 年二季度约 {pp["q2_2024"]:.0f} 倍；{C["asof"]} 约 {pp["now"]:.1f} 倍。')
w('- 卖出那 6.9 亿股如今多值约 1040 亿：6.88 亿股 × ($345.87 − 估算均价 $195) ≈ $1037 亿（本片推算，税前、只算股价的账面差额）。\n')

w('## 4. 苹果经营数据（苹果 10-K）\n')
ni, eps, so, bb = C['net_income'], C['eps'], C['shares_out'], C['buybacks']
w('| 财年 | 净利润 | 摊薄每股收益 | 期末股数 | 回购 |'); w('|---|---|---|---|---|')
for y in sorted(ni):
    w(f'| {y} | ${ni[y] / 1e8:,.0f} 亿 | ${eps[y]:.2f} | {so[y] / 1e8:,.1f} 亿 | ${bb[y] / 1e8:,.0f} 亿 |')
w('- FY2026（2026-09-27 财年末，10-K）：净利润约 $1322 亿、摊薄每股收益约 $8.98（片中“从 457 亿增至 1322 亿，约 2.9 倍；每股收益从 2.08 增至 8.98，约 4.3 倍”）。')
w('- 2016–2026 财年累计回购约 8000 亿美元（片中口径：流通在外的股票减少约三成）。')
w('- 2021 年：伯克希尔没有增持，持股比例从 5.39% 升到 5.55%（2021 年致股东信）；当年苹果净利润 946.8 亿 × 5.55% ≈ 56 亿（“伯克希尔应占的苹果利润”），伯克希尔收到股息 7.85 亿。\n')

w('## 5. 屏幕上的原话（只用公开文字记录；英文原句 + 中文翻译）\n')
w('| 首次出现 | 原文 | 中文 | 出处 |'); w('|---|---|---|---|')
items = []
for k, (en, cn, who) in QUOTES.items():
    sid = first_use(k)
    items.append((SEG[sid]['start'] if sid in SEG else 1e9, k, en, cn))
for t0, k, en, cn in sorted(items):
    name, url = QSRC.get(k, ('', ''))
    src = f'[{name}]({url})' if url else name
    w(f'| {ts(t0) if t0 < 1e8 else "—"} | {("“" + en + "”") if en else "（中文原话）"} | {cn} | {src} |')
w('\n- 片中没有使用任何巴菲特或段永平的原声，也没有任何 AI 模仿的人声；原话只以屏幕引语卡呈现。更完整的核实记录见 `research/meeting_quotes.md`、`research/letters_apple.md`、`research/stories.md`。\n')

w('## 6. 旁白逐句出处\n')
names = {c[0]: (c[1] or '开场') for c in CHAPTERS}
cur = None
w('| 时间 | 旁白 | 出处 |'); w('|---|---|---|')
for l in LINES:
    if l[1] != cur:
        cur = l[1]; w(f'| | **{names.get(cur, cur)}** | |')
    t = ts(SEG[l[0]]['start']) if l[0] in SEG else '—'
    w(f'| {t} | {l[2]} | {l[5] or "本片叙述"} |')
w(f'| {ts(SEG["tease"]["start"])} | {TEASE[0]}（下期预告） | {TEASE[2]} |\n')

w('## 7. 素材与授权\n')
w('**图片（Wikimedia Commons 等，公有领域或知识共享授权；画面中另有小字署名）**\n')
for k, c in sorted(CR.items()):
    w(f'- `{k}` — [{c["title"].replace("File:", "")}]({c["page"]}) · 作者：{(c.get("artist") or "—").strip()} · 授权：{c.get("license") or "—"}')
w('\n**视频片段（Internet Archive 公开存档，按时间段截取，无原声；版权归原权利人）**\n')
for k, v in IA.items():
    w(f'- `{k}` — {v["source"]}（{v["ia"]}，原片 {v["start"]}s 起 {v["dur"]}s）')
w('- 奥马哈街区、邓迪街区航拍与冰雪皇后门店视频：Wikimedia Commons（授权见上）。')
w('- 回顾 · 可口可乐：第五章引用本系列《38 年一股未卖——巴菲特与可口可乐》的画面与数字。\n')

w('**旁白**\n')
w('- 豆包语音合成（刘飞音色）。整篇一次合成、一条录完（`src/tts_take.py`），另逐句合成参考音频只用于对齐；拉平音高漂移、逐句子序列 DTW 在停顿正中切句（`src/voice_build.py`），'
  '`src/pitch_level.py` 找平各章音高与响度，`src/voice_check.py` 自检（各章音高中位数最大相差 0.80 个半音，要求 < 1.5），离线中文识别逐句回听（`src/check_vo.py`）。'
  '旁白为本片中文讲述，**未模仿巴菲特、段永平或任何真实人物的声音**。第一版的 Gemini TTS 旁白与 Lyria 配乐均已不再使用。\n')

import score_cues as SC
SC.CUES.clear(); SC.HITS.clear(); SC.plan()
CH = TL['chapters']
HITNAME = {round(SC.WT('h4', '假如'), 3): '“假如一股不卖”', round(SC.WT('c1p', '苹果，成了'), 3): '“苹果，成了伯克希尔第一大持仓”',
           round(SC.WT('c3h', '合计'), 3): '“合计约 2320 亿”（总账落地）', round(SC.WT('c4h', '二零二三年'), 3): '“卖错了吗？”揭晓卖出之后的价格',
           round(SC.WT('c5f', '这十年'), 3): '“这十年，留下了四条朴素的道理”', round(TL['logo'], 3): '片尾 logo',
           round(CH['title'][0], 3): '片名'}
used = sorted({c['name'] for c in SC.CUES})
w('**配乐**（`src/score_cues.py`）\n')
w('- 授权音乐按旁白剪辑、卡点；先做了开场约 90 秒的小样（配旁白）发给用户确认方向。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名）：'
  + '、'.join('《' + SC.TRACKS[n][0][:-4] + '》' for n in used) + '。')
w('- 能量曲线：开场心跳式加压，“巴菲特去世”处抽空只留铺底 → “假如一股不卖”重拍 → 片名全奏 → 第一章从怀旧到科技感、“苹果成了第一大持仓”落地 → '
  '第二章生意逻辑分三级抬升 → 第三章英雄式推进、减持段落转入紧张、“合计 2320 亿”重拍 → 第四章沉思、“卖错了吗”转入悬疑 → 第五章“这十年”重拍后转为希望、'
  '“如今，他走了”与下期预告退成铺底 → 片尾 logo 与片名首尾呼应。同一首曲子的同一段不重复使用；引语卡下只留铺底；旁白时配乐闪避，说话时旁白比配乐高约 11 LU，只有大重拍短暂放开。')
w('- 自检：`docs/配乐能量曲线.png`（2 秒窗口能量，红线为卡点）；母带 −14 LUFS、峰值 −1 dBFS（`src/audio_mix.py`）。'
  '平直段检查（连续 20 秒起伏 < 2 dB）只有 2:37–2:58 一处：冰雪皇后、家具城两张引语卡接连出现，按规则只留铺底，属刻意压低；其余段落都有起伏。')
w('\n**配乐分段表**\n')
w('| 时间线 | 曲目 | 曲中段落 | 变速 |'); w('|---|---|---|---|')
for c in SC.CUES:
    w(f"| {ts(c['Ta'])}–{ts(c['Tb'])} | {SC.TRACKS[c['name']][0][:-4]} | {c['ta']:.1f}–{c['tb']:.1f} s | {(c.get('rate', 1) - 1) * 100:+.1f}% |")
w('\n**卡点表（重拍与画面切换、数字出现同帧）**\n')
w('| 时间 | 落点 |'); w('|---|---|')
for h in sorted(set(SC.HITS)):
    lab = HITNAME.get(round(h, 3), '')
    if not lab:
        for c in ('ch1', 'ch2', 'ch3', 'ch4', 'ch5'):
            if abs(CH[c][0] - h) < 0.6: lab = '第' + '一二三四五'[int(c[2]) - 1] + '章章节卡'
        if not lab and h < 2: lab = '开场动机起势（“创下历史新高”）'
        if not lab and abs(h - SEG['c1j']['start']) < 1.0: lab = '“五年后，伯克希尔第一次买入苹果”'
    w(f'| {ts(h)} | {lab} |')
w('')
w('**成片**\n')
w('- 竖版 1080×1920 与横版 1920×1080 两条，同一条旁白、配乐与时间线；横版原生 1920×1080 单独渲染（`ORIENT=h`），逐镜头摆位（画面左栏、文字与图表右栏或居中，宽幅图表按横版坐标重画），'
  '不是从竖版裁切。交付前跑全片版式审查 `src/audit.py`（横竖两版，报告见 `work/audit_v/report.txt`、`work/audit_h/report.txt`）。')
w('- 数据图表、环形图、持仓曲线、四条道理清单：本项目代码原创渲染。品牌角标全程使用 `brand.Hud`；片尾 logo 为 `brand/logo_baman.png`。')
w('- 本片不构成投资建议。')
os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
open(os.path.join(ROOT, 'docs', 'SOURCES.md'), 'w').write('\n'.join(out) + '\n')
print('wrote docs/SOURCES.md', len(out), 'lines')

# ------------------------------------------------------------------ 配乐能量曲线
import numpy as np, soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m, sr = sf.read(os.path.join(work, 'music', 'score_raw.wav')); m = m.mean(1) if m.ndim > 1 else m
tt = np.arange(0, len(m) / sr - 2, 1.0)
db = np.array([20 * np.log10(np.sqrt(np.mean(m[int(t * sr):int((t + 2) * sr)] ** 2)) + 1e-6) for t in tt])
fig, ax = plt.subplots(figsize=(14, 3.2), dpi=120)
ax.plot(tt, db, color='#d9a441', lw=1.4)
for h in sorted(set(SC.HITS)): ax.axvline(h, color='#c0392b', lw=0.8, alpha=0.6)
for k, (a_, b_) in CH.items():
    ax.axvspan(a_, a_ + 0.01, color='#555'); ax.text(a_ + 1, db.max() + 1, k, fontsize=7, color='#333')
ax.set_xlim(0, tt[-1]); ax.set_ylim(-45, db.max() + 4); ax.set_xlabel('s'); ax.set_ylabel('dB (2 s RMS)')
ax.set_title('Music energy curve (red lines = hit points)')
fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'docs', '配乐能量曲线.png')); print('docs/配乐能量曲线.png')
# 平直段检查：连续 20 秒起伏 < 2 dB
flat = [(tt[i], tt[i + 20]) for i in range(len(db) - 20) if db[i:i + 21].max() - db[i:i + 21].min() < 2.0]
print('平直段（20 s 内起伏 < 2 dB）：', flat[:5] if flat else '无')
