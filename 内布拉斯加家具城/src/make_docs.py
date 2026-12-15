"""生成 docs/SOURCES.md：逐句旁白的出处（含片中时间戳）、原声、屏幕原话、数据口径、影像素材与配乐说明。时间戳取自 work/timeline.json。"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, QUOTES, CHAPTERS, SOTS, SOT_SRC
WHO = {'buffett': '巴菲特', 'buffett94': '巴菲特（1994）'}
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
TITLE_ = '《一张支票，换一句话——巴菲特与内布拉斯加家具城》'
w(f'# {TITLE_}出处与口径\n')
w(f'片长 {ts(TL["total"])}。一手来源：伯克希尔历年致股东信原文（1983–2020）、伯克希尔 2013 年年报所附 1983-08-30 收购提议书与 NFM 1946 年报表原件、'
  '伯克希尔 2024、2025 年年报（Form 10-K）、Costco 2026 财年 10-K、Adam Smith《Supermoney》（1972）、Nomad 合伙人信（Nick Sleep）；'
  '原声：CNBC Squawk Box 2026-07-15 专访、1994 年伯克希尔股东会录像；巴菲特去世见伯克希尔公告（Business Wire，2026-12-01）。核实过程与流行说法的勘误见 `research/核实笔记.md`。\n')
w('**口径原则**：凡巴菲特信里有原话的一律以原信为准；“握手成交、一页纸合同”这类流行说法改为原件所示的“一页多一点的提议书、五位股东签字”；'
  '500 美元与 1937 年按 1983–2011 年历封信与 NFM 官网（2020 年信另记作 1936 年、2500 美元，片中不用）；NFM 近年的营收与利润伯克希尔不单独披露，片中不报；'
  '四家家具零售商合计营收为业界媒体估算，不说成 NFM 一家；巴菲特一律用回顾口吻，2026-12-01 之后的事主语是“伯克希尔”。\n')
w('## 逐句旁白\n')
cur = None
for lid, ch, text, say, mood, src in LINES:
    if ch != cur:
        w(f'\n### {CHN.get(ch) or "开场"}\n'); cur = ch
    w(f'- `{ts(SEG[lid]["start"])}` {text}' + (f'\n  - 出处：{src}' if src else ''))
w(f'\n### 片尾\n\n- `{ts(TL["chapters"]["end"][0])}` 无旁白：下期预告的落版字“下期 · GEICO”化作粒子，汇聚成「巴芒价值」logo')
w('\n## 原声\n')
w('巴菲特真实原声 3 段：原速、不改词、不拼接，入出点切在自然停顿，经离线英文语音识别逐句核对；出点前后单独核查最后 1.5 秒，确认没有混入主持人（`src/cut_sot.py` 的 tail_check）；再查出点前 0.6 秒内停顿之后有没有残片（清辅音开头的短词如主持人的“Okay”，基频检测认不出）。CNBC 第一段巴菲特说完 “…to run it.” 后 0.18 秒主持人就接话，出点之前的这一小段直接静音（script.py 的 mute），画面同一处的双人镜头只取巴菲特一侧。屏幕同时给出英文原话、中文翻译与出处。\n')
for sid, so in SOTS.items(): w(sot_line(sid, so))
w('- 1994 年股东会一段：转载件中有一句听不清的插话，原样保留，屏幕记作“……”；画面裁掉了转载水印与烧录字幕。\n')
w('## 屏幕原话（英文原句 + 中文翻译）\n')
for k, (en, cn, who) in QUOTES.items():
    w(f'- **{who}**：“{en}” —— {cn}')
w('\n- 致股东信原文均可在 https://www.berkshirehathaway.com/letters/letters.html 查到；收购提议书与 1946 年报表见 https://www.berkshirehathaway.com/2013ar/2013ar.pdf 第 114–117 页。')
w('\n## 数据口径\n')
w('- 1983 年收购：提议书日期 1983-08-30（巴菲特 53 岁生日）；现金 $55,350,000 买下 90%（金额手写），其余 10% 留给路易与儿子们；五位股东签字；1984 年信“a check for $55 million”是约数。'
  '后来伯克希尔长期持有约 80%，因为另有 10% 期权给了家族的年轻经理人（1983 年信）。')
w('- 没有审计：1984 年信（没审计、没盘点、没核对应收账款、没查产权）；1993 年信（没有经审计的报表、没查不动产记录、没有任何担保）。')
w('- 1946 年：现金 $50.00；年末净资产（合伙人资本）$72,264.41（报表原件；1984 年信“not a misprint”）。')
w('- 好价钱：1984 年 NFM 全公司税前利润 $1451.1 万（1984 年信利润表）；整体估值约 $6150 万 = 5535 万 ÷ 90%（本片推算，2020 年信说“值 6000 万美元”），约为 1984 年税前利润的 4.2 倍（“四倍出头”）；'
  '1984–1990 年七年税前合计约 $1.145 亿（各年信利润表，本片加总），约为估值的 1.9 倍（“将近两倍”）。均为全公司税前口径，不是伯克希尔所占份额，不是“几年回本”。')
w('- 1983 年：一家约 20 万平方英尺的店，年销售一亿多美元，超过奥马哈所有同行之和（1983 年信）。')
w('- Levitz 对比（1984 年信，引 Levitz 1984 财年 10-K）：Levitz 毛利率 44.4%，NFM“not much more than half”；营业费用率 NFM 约 16.5%，Levitz 35.6%；NFM 每年至少替顾客省 $3000 万。'
  '“倒贴十美元左右”：毛利率按 44.4% 的一半多一点约 22%–26%，减去 35.6% 的费用率，每 100 美元销售约亏 10–14 美元，未计利息和税（本片推算）。1990 年费用率 NFM 15%、Levitz 约 40%（1990 年信）。片中 NFM 毛利率柱长为示意。')
w('- “接近全美任何一家的两倍”：巴菲特自己说无法确证，片中写“巴菲特估计”。')
w('- 得梅因调查（1990 年信）：服务该市的 20 家家具零售商中 NFM 人气第 3，另 19 家在本地，NFM 在 130 英里外。')
w('- 回顾 · Costco：2026 财年 10-K，商品毛利率 11.09%，商品毛利 $329.68 亿、销售和管理费用 $271.90 亿，全球 939 家仓库；热狗套餐 $1.50 自 1985 年起。规模经济分享出自 Nomad 合伙人信（Nick Sleep）。')
w('- 回顾 · 喜诗糖果：1972 年卖家要价 $3000 万，巴菲特只肯出 $2500 万，卖家让步（2014 年信等）。')
w('- 风波：1989 年 5 月辞职（95 岁）；过去三年其他部门 +24%、地毯 −17%；第四季度奥马哈地毯份额 67.7% → 75.3%，是第二名的六倍多（1989 年信）；在隔壁自有大楼开新店（1989 年信）；'
  '“having been incautious on this point when she was 89”（1992 年信）。1992 年底大楼与土地卖给 NFM，99 岁签竞业禁止（1992 年信）。1993-12-03 满 100 岁；工作到 103 岁，1998-08-09 去世，享年 104 岁。')
w('- 扩张：R.C. Willey（1995）、Star Furniture（1997）、Jordan’s（1999）；堪萨斯城店 2003 年开业（25 英亩停车场；2003 年信）；2011 年利润创纪录、超过 1983 年十倍（2011 年信）；'
  '达拉斯北郊 The Colony 店 2015 年开业，一个屋顶下卖场加仓库 180 万平方英尺（2013 年信）；2016 年股东会一周奥马哈店 $4550 万、平时一周约 $900 万（2016、2014 年信）；2020 年三家店均创纪录（疫情关店六周多，2020 年信）。')
w('- 今天：四个零售园区，在各自市场都是最大的家居零售商（2025 年 10-K）；奥斯汀郊外园区预计 2027 年春开业（NFM 官网）；四家 2025 年合计营收约 $33.4 亿（Home News Now 2026-06-22，业界媒体估算）。')
w('- 风险：伯克希尔家居零售收入 2024 年 −6.4%（销量下降、价格竞争加剧；2024 年 10-K）；2025 年零售板块中除 NFM 外利润持平或下降（2025 年 10-K）。')
w('- 下期预告：2007 年信举低成本护城河例子点了 Costco 与 GEICO；1951 年 1 月一个星期六，巴菲特到 GEICO 华盛顿总部，一位高管陪他聊了约四个小时（1995 年信）。')
w('- 示意画面（提议书、支票、店面方盒子、价签、飞轮、手机比价、地图）均为示意；自绘图形不使用任何公司的商标。2005 年 WIBW 转载的 NFM 广告带转载水印与品牌商标，不用。')
w('\n## 影像素材\n')
_SRC = ''.join(open(os.path.join(ROOT, 'src', f_)).read() for f_ in ('gg.py', 'gg_base.py', 'common.py', 'media.py'))
USED = lambda k: f"'{k}'" in _SRC                      # 只列成片里实际用到的素材
for k, v in [(k, v) for k, v in IA.items() if USED(k)]:
    w(f'- `{k}`：{v["source"]}（片源起点 {v["start"]}s，{v["dur"]}s）{("—— " + v["note"]) if v.get("note") else ""}，{v["ia"]}')
w('\n影像只取画面、不用原声，画面上逐镜署名。2001 年 WOWT 节目里的 NFM 节日广告只取片尾卡静帧（“You’ll Find It Here For Less”），广告演员不是布鲁姆金家人，片中不用他的镜头；1958 年家具影片和约 1960 年地毯宣传片里的演员（连同手、脚、鞋的特写）都不放在讲 B 太太的句子下，地毯宣传片只用样块、纹理、门厅这类不出现人的镜头；影片段按接近原速串接（不低于 0.68 倍），一句话长于一个镜头时接同一片源的其他镜头，不靠慢放撑满；得州店画面取自 The Colony 市政府 2015 年旅游宣传片的静帧；美国国会图书馆的底片 / 照片扫描件裁掉黑边、手写底片号、色卡与标尺后使用（`media.NEG`）。照片与文件影像：')
for k, v in [(k, v) for k, v in CR.items() if USED(k)]:
    w(f'- `{k}`：{v.get("title") or v.get("file")}，{v.get("artist", "")}，{v.get("license", "")}，{v["page"]}')
w('\n照片来自美国国会图书馆与维基共享资源（逐张核对授权，作者与协议见上表；维基共享资源限流时取标准缩略图）。')
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），按章一条录完（段内不拼接，段与段只在章节卡处相接），逐句子序列 DTW 切句并在停顿正中下刀，对齐校验全部通过（`src/tts_take.py`、`src/voice_build.py`）；'
  '各章分开录，音高、亮度、响度各章不同：用 `src/voice_match.py` 对所有章一视同仁地只过一遍处理——每章音高（Praat 基频，有声帧中位数）常数平移到全片中位数、一次 Praat 重合成，长时平均频谱逐章对齐（±4 dB 内，10.5 kHz 以上不动），有声响度逐章对齐；复测逐句切片，各章音高与全片相差 ≤0.1 个半音，主要频带偏差 ≤2 dB（2026-12-15 起；此前按 pYIN 误测的结果只给个别章再单独移调一遍，那几章声色与别的章对不上）；有声语速 5.1–5.7 字/秒。')
w('- 巴菲特原声：单独一轨，不压缩、不加混响，响度对齐旁白；原声与引语卡下面配乐只留铺底。')
w('- 成片：竖版 1080×1920 与横版 1920×1080 两条，同一条旁白、配乐与时间线；横版按 1920×1080 原生渲染、逐镜头摆位（`ORIENT=h`）。成片不入库。')
import score_cues as SC
SC.CUES.clear(); SC.HITS.clear(); SC.plan()
_hn = [('h5', '抢生意', '“抢生意”（开场悬念）'), ('c1d', '卖得便宜', '“卖得便宜”'), ('c2m', '差距没有缩小', '“差距没有缩小”'),
       ('c3f', '四倍出头', '“四倍出头”'), ('c4d', '开了一家新店', '“开了一家新店”'), ('c4g', '看得太准', '“看得太准”'),
       ('c5c', '一九九五年', '“1995 年”（开始复制）')]
HITNAME = {round(SC.WT(i, w_), 3): lab for i, w_, lab in _hn}
HITNAME.update({round(SC.HITS[1] if len(SC.HITS) > 1 else 0, 3): '“卖家是一位 89 岁的俄国移民”', round(TL['chapters']['title'][0], 3): '片名', round(TL['logo'], 3): '片尾 logo'})
HITNAME.update({round(TL['chapters'][c][0], 3): '第' + '一二三四五六七'[int(c[2]) - 1] + '章章节卡' for c in ('ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7')})
HITNAME.update({round(SC.S('c1k'), 3): '“无价的资产……路易”', round(SC.S('c2d'), 3): '“价格低，顾客就多”（飞轮）', round(SC.S('c2h'), 3): '“低价是策略，低成本是优势”',
                round(SC.S('c2s'), 3): '“护城河不是低价本身”', round(SC.S('c3x'), 3): '回顾 · 喜诗糖果', round(SC.S('c3i'), 3): '“对的人，也一直在店里”',
                round(SC.S('c4e'), 3): '“少了一条：竞业禁止”', round(SC.S('c4i'), 3): '“1992 年底……卖给了家具城”', round(SC.S('c4k'), 3): '“B 太太满 100 岁”',
                round(SC.S('c5h'), 3): '“股东会那一周”', round(SC.S('c6c'), 3): '“第一，家具是大件”', round(SC.S('c6e'), 3): '“第三，靠人的生意”',
                round(SC.S('c7f'), 3): '“一张支票，换一句话”'})
used = sorted({c['name'] for c in SC.CUES})
w('- 配乐（`src/score_cues.py`）：用高质量授权音乐按旁白剪辑、卡点。先做了开场到第一章约 100 秒的小样发给用户。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名）：'
  + '、'.join('《' + SC.TRACKS[n][0][:-4].replace(' v2', '') + '》' for n in used) + '。')
w('  - 做法：每段把曲子的某一段原速放到时间线上；曲子里的齐奏或段落进入正好落在关键词、章节卡和片尾 logo 上；重拍前留真正的静默；'
  '能量曲线：开场《Hidden Agenda》悬疑推进到“抢生意”→ 片名《Long Road Ahead》→ 第一章温暖（《Lasting Hope》作全片主题，在“无价的资产”、“对的人”、竞业禁止补签和全片收束句处换段出现）'
  '→ 第二章飞轮与两关逐步加速（《The Builder》《Hidden Agenda》《Crossing the Chasm》），“差距没有缩小”处重拍 → 第三章“四倍出头”落点 → 第四章《Dark Times》转暗、“看得太准”《Heroic Age》揭晓'
  ' → 第五章《Five Armies》在“1995 年”起扩张 → 第六章回落 → 第七章《Morning》明亮收束。引语卡与原声下面只留铺底；各段按 LUFS 匹配响度；同一首曲子的同一段不重复使用。')
w('  - 自检：全片配乐按 2 秒窗口统计能量（`docs/配乐能量曲线.png`）；混音实测见下。')
w('\n### 配乐分段表\n')
w('| 时间线 | 曲目 | 曲中段落 | 变速 |'); w('|---|---|---|---|')
for c in SC.CUES:
    w(f"| {ts(c['Ta'])}–{ts(c['Tb'])} | {SC.TRACKS[c['name']][0][:-4]} | {c['ta']:.1f}–{c['tb']:.1f} s | {(c['rate'] - 1) * 100:+.1f}% |")
w('\n### 卡点表（重拍与画面同帧）\n')
w('| 时间 | 落点 |'); w('|---|---|')
for h in sorted(set(SC.HITS)):
    w(f'| {ts(h)} | {HITNAME.get(round(h, 3), "")} |')
w('')
w('- 混音（`src/audio_mix.py`）：旁白高通、轻压缩，保持干声（不加房间混响、不垫噪底）；配乐保留自身起伏；闪避放在最后一步，逐句保底旁白高出配乐 ≥ 16 LU（实测说话时旁白比配乐高约 19.3 LU）；重拍只在片名、章节转场、片尾 logo 的停顿处放开；线性增益到 −14 LUFS 并限峰（实测 −14.0 LUFS，峰值 −1.0 dBFS）。'
  '旁白不模仿、不合成任何真实人物的声音。')
open(os.path.join(ROOT, 'docs', 'SOURCES.md'), 'w').write('\n'.join(out) + '\n')
print('docs/SOURCES.md', len(out), 'lines')


# ------------------------------------------------------------------ docs/脚本.md：旁白全文（含时间戳与原声）
o = []; w = o.append
w(f'# {TITLE_}旁白脚本\n')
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
