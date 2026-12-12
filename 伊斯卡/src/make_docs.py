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
TITLE_ = '《一封来信——巴菲特与伊斯卡》'
w(f'# {TITLE_}出处与口径\n')
w(f'片长 {ts(TL["total"])}。一手来源：伯克希尔 1983、2006–2015、2025 年致股东信，伯克希尔 2013、2016–2025 年 10-K 与 2024、2025 年年报，'
  '伯克希尔与伊斯卡联合公告（2006-05-05）、伯克希尔声明（2013-05-01，路透报道）、山特维克 2024 年年报；报道：Globes（2006-05-07、2006-07-17、2013-05-01、2025-03-26）、'
  'ISRAEL21c（2006-09-25）、路透 / Ynet（2006-09-18）、《以色列时报》（2022-04-04）、CNBC（2007-10-29）；核实过程见 `research/核实笔记.md`。\n')
w('**口径原则**：买价写“40 亿美元买下八成”（2006 年致股东信），宣布时的估值 50 亿美元（2006-05-05 联合公告）；“八个多月”= 2005-10-25 → 2006-07-05（本片推算）；'
  '2013 年整体约 102.5 亿美元 = 20.5 亿 ÷ 20%（本片推算，Globes 同日报道“两倍”）；2005 年“超过 10 亿美元”是媒体报道的销售额，2025 年“约 41 亿美元”是伯克希尔 10-K 的收入，两者都不是利润，中间含泰珂洛等收购。'
  '伯克希尔不单独公布伊斯卡的利润金额，片中不写利润数字。战争期间主厂停没停工，报道说法相反，旁白不说。2026-12-01 之后的事，主语一律是“伯克希尔”。\n')
w('## 逐句旁白\n')
cur = None
for lid, ch, text, say, mood, src in LINES:
    if ch != cur:
        w(f'\n### {CHN.get(ch) or "开场"}\n'); cur = ch
    w(f'- `{ts(SEG[lid]["start"])}` {text}' + (f'\n  - 出处：{src}' if src else ''))
w(f'\n### 片尾\n\n- `{ts(TL["chapters"]["end"][0])}` 无旁白：下期预告的落版字“下期 · 内布拉斯加家具城”化作粒子，汇聚成「巴芒价值」logo')
w('\n## 原声\n')
w('本期没有原声。巴菲特、埃坦、芒格的话都出自股东信、公告和署名报道的文字，只用屏幕引语卡或屏幕文字呈现。\n')
w('## 屏幕原话（英文原句 + 中文翻译）\n')
for k, (en, cn, who) in QUOTES.items():
    w(f'- **{who}**：“{en}” —— {cn}')
w('- 另：屏幕文字引用哈帕兹对 Globes 的话（2006-07-17）、巴菲特与芒格访问特芬时的话（路透 / Ynet 2006-09-18、ISRAEL21c 2006-09-25）、埃坦的话（Globes 2013-05-01），以及伯克希尔 2025 年年报关于以色列运营的原句（中文译文）。')
w('\n## 数据口径\n')
w('- 来信与收购：2005-10-25 收到一页多的信（2006 年致股东信）；2006-05-05 宣布按 50 亿美元估值买 80%（联合公告）；2006-07-05 交割，40 亿美元买 80%，韦特海默家族留 20%（2006 年致股东信）。')
w('- 战争：2006-07-12 爆发，08-14 停火；四千多枚火箭弹落在以色列北部，特芬离黎巴嫩边境不远（ISRAEL21c 2006-09-25）。地图为 Natural Earth 1:10m 海岸线与边界（公有领域），火箭弹闪光为示意，不对应真实落点。')
w('- 公司：硬质合金刀片 + 钢制刀杆；刀片占销售和利润的大部分（2013 年 10-K）；客户主要是汽车、航空航天、工程和机械行业的跨国大企业；全球三大跨国硬质合金刀具制造商之一（10-K）。')
w('- 护城河：刀具只占客户总制造成本的一小部分（山特维克 2024 年年报，示意条按“一小部分”绘制，不代表具体比例）；2009 年另外两家领先同行大半年亏损、伊斯卡一直盈利；2010 年利润 +159%；2011 年“在行业里独一无二”（各年致股东信）。')
w('- 扩张：2007 年秋巴菲特到访大邱；2007 年底大连新厂；2008 年 11 月买下泰珂洛；2011 年海啸后泰珂洛销售创纪录，11 月巴菲特到访磐城工厂（各年致股东信）。')
w('- 这笔账：2011 年“五大”除保险外最赚钱的公司（2011 年致股东信）；2013-04-29 以 20.5 亿美元买下剩余 20%（2013 年 10-K）；2025 年 IMC 收入约 41 亿美元、员工 14,206 人、主要工厂在 11 个国家（2025 年 10-K 与年报）。')
w('- 人物：埃坦 2022 年因病去世，70 岁（《以色列时报》）；斯特夫 2025-03-26 去世，98 岁（Globes 讣告）；巴菲特 2026-12-01 去世（伯克希尔公告）。')
w('- 示意画面（信封、时间轴、世界点阵地图、刀片与刀杆线稿、三大台阶、流程图、柱状图）均为示意；自绘图形不使用任何公司的商标。')
w('\n## 影像素材\n')
_SRC = ''.join(open(os.path.join(ROOT, 'src', f_)).read() for f_ in ('gg.py', 'gg_base.py', 'common.py', 'media.py'))
USED = lambda k: f"'{k}'" in _SRC                      # 只列成片里实际用到的素材
for k, v in [(k, v) for k, v in IA.items() if USED(k)]:
    w(f'- `{k}`：{v["source"]}（片源起点 {v["start"]}s，{v["dur"]}s）{("—— " + v["note"]) if v.get("note") else ""}，{v["ia"]}')
w('\n影像只取画面、不用原声，画面上逐镜署名。伊斯卡与特芬的照片来自美国驻以色列使馆 2011 年参观特芬的公开照片（CC BY-SA 2.0）；'
  '别家车间、生产线和工厂（德国 EGU-Metall、美国空军车间、NASA 机加工车间、汽车与飞机总装线、GE 发动机等）的画面，都在画面署名里写明，不当作伊斯卡的工厂。照片：')
for k, v in [(k, v) for k, v in CR.items() if USED(k)]:
    w(f'- `{k}`：{v.get("title") or v.get("file")}，{v.get("artist", "")}，{v.get("license", "")}，{v["page"]}')
w('\n照片与视频来自维基共享资源与美国政府公有领域资料（逐张核对授权，作者与协议见上表；`src/fetch_commons2.py` 下载，原图限流时取标准缩略图与转码视频）。')
w('\n## 声音\n')
w('- 旁白：豆包语音合成 3.0（刘飞 3.0 音色），每章一条录完（段内不拼接），逐句 DTW 切句，对齐校验全部通过；拉平长文本音高漂移后，每分钟音高中位数首尾差 0.95 个半音；'
  '多音字按读音替换后送合成：“同行”读 tóng háng（送“同航”），“这一行”“行业”同理；“车削”“铣削”“切削”按 xuē 送合成。')
w('- 成片：竖版 1080×1920 与横版 1920×1080 两条，同一条旁白、配乐与时间线；横版按 1920×1080 原生渲染、逐镜头摆位（`ORIENT=h`）。成片不入库。')
import score_cues as SC
SC.CUES.clear(); SC.HITS.clear(); SC.plan()
_hn = [('h3', '四十亿美元', '“40 亿美元”'), ('h4', '以色列和黎巴嫩', '“以色列和黎巴嫩……爆发战争”'), ('c1h', '七月五日', '“7 月 5 日交割”'),
       ('c2i', '全球三大', '“全球三大”'), ('c3i', '百分之一百五十九', '“159%”'), ('c4i', '什么都挡不住', '“什么都挡不住伊斯卡”'),
       ('c5d', '一百零二点五亿', '“约 102.5 亿”')]
HITNAME = {round(SC.WT(i, w_), 3): lab for i, w_, lab in _hn}
HITNAME.update({round(TL['chapters']['title'][0], 3): '片名', round(TL['logo'], 3): '片尾 logo'})
HITNAME.update({round(TL['chapters'][c][0], 3): '第' + '一二三四五六七'[int(c[2]) - 1] + '章章节卡' for c in ('ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7')})
HITNAME.update({round(SC.S('c1d'), 3): '“为什么是伯克希尔？”', round(SC.S('c2d'), 3): '“走向欧洲、亚洲和美洲”', round(SC.S('c3f'), 3): '“两样东西”',
                round(SC.S('c3h'), 3): '“第一关，看最难的年份”', round(SC.S('c3l'), 3): '“几十年一点点攒起来”', round(SC.S('c4c'), 3): '“8 月 14 日停火”',
                round(SC.S('c4f'), 3): '“一路扩张”'})
used = sorted({c['name'] for c in SC.CUES})
w('- 配乐（`src/score_cues.py`）：用高质量授权音乐按旁白剪辑、卡点。先做了开场到第一章约 100 秒的小样发给用户。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名）：'
  + '、'.join('《' + SC.TRACKS[n][0][:-4].replace(' v2', '') + '》' for n in used) + '。')
w('  - 做法：每段把曲子的某一段放到时间线上（本期全部原速，没有变速）；曲子里的齐奏或段落进入正好落在关键词、章节卡和片尾 logo 上；重拍前留 0.42 秒真正的静默；'
  '《Dreamy Flashback》作“来信主题”，在设问、引语卡“跃然纸上”、三人去世和全片收束句四处出现；《Despair and Triumph》的“绝望”段与“胜利”段分别放在 2008 年崩塌和“什么都挡不住伊斯卡”；'
  '引语卡下面只留铺底；各段按 LUFS 匹配响度；同一首曲子的同一段不重复使用。')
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
w('- 混音（`src/audio_mix.py`）：旁白高通、轻压缩，保持干声（不加房间混响、不垫噪底，2026-12-12 起）；配乐保留自身起伏；闪避放在最后一步（说话时全频 −11 dB、人声频段再 −5 dB，逐句保底旁白高出配乐 ≥ 16 LU），配乐整体 −25.5 LUFS；重拍只在片名、章节转场、片尾 logo 的停顿处放开；线性增益到 −14 LUFS 并限峰（实测 −14.0 LUFS，峰值 −1.0 dBFS）。'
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
