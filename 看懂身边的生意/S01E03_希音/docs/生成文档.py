"""由 script.py、media.json、分镜和脚本终稿生成三份交付文档：docs/数字出处表.md、docs/SOURCES.md、发布包.md。
在「看懂身边的生意/」目录下运行：python3 S01E03_希音/docs/生成文档.py
章节时间取当前时间轴；配音或停顿改过以后重跑一次即可。"""
import json, os, re, sys, urllib.parse
EP = 'S01E03_希音'; sys.path[:0] = ['kit', EP]
from render import Film
from audit import used_clips
import script

M = json.load(open(f'{EP}/media.json'))['clips']; film = Film(EP); used = used_clips(film)
final = open(f'{EP}/docs/脚本终稿_第五版.md').read()
part = lambda a, b=None: final[final.index(a):final.index(b) if b else None].strip()

# ---- 数字出处表 ----
rows = [f'| {l[0]} | {l[1]} | {l[2]} | {l[3]} |' for l in script.LINES if l[3] != '-']
open(f'{EP}/docs/数字出处表.md', 'w').write('\n'.join([
    '# S01E03 数字与事实出处表（第五版）', '',
    '原文存档在 `research/`。招股书、业绩公告的页码是正文页脚页码。没有列出的句子是提问、过渡或本片的判断。', '',
    part('## 出处', '## 关键数字怎么来的'), '', part('## 关键数字怎么来的'), '',
    '## 逐句出处', '', '| 句 | 章 | 旁白 | 出处代号 |', '|---|---|---|---|', *rows, '',
    '## 只出现在画面上的年份', '', '| 画面 | 出处 |', '|---|---|',
    '| L039 “2024 年，转去伦敦” | rt2：2023 年 12 月与伦敦证券交易所接触，2024 年 5 月加紧准备，6 月向英国监管机构秘密递表 |', '| L054 “2026 年 11 月，美国也来了一笔” | ap：2026-11-24 |', '',
    '## 配音前复查（2026-12-24）', '',
    '- 美国联邦贸易委员会和解：查到的报道仍写“待法院批准”，旁白说的是“同意付”，不受影响。',
    '- 欧盟《数字服务法》立案：没有查到初步认定或最终结论，旁白“目前，还没有结论”仍成立。', '']))

# ---- 素材分组 ----
def lic(m):
    return re.split('[（(]', m['license'])[0].strip()
seen, groups = set(), {'wiki': [], 'flickr': [], 'gov': [], 'mixkit': [], 'coverr': []}
for u in used:
    m = M[u]; url = m['url']
    if url in seen: continue
    seen.add(url)
    k = ('gov' if '联邦政府' in m['license'] else 'flickr' if 'flickr.com' in url else 'mixkit' if 'mixkit' in url else 'coverr' if 'coverr' in url else 'wiki')
    groups[k].append((u, m))
NAME = dict(wiki='维基共享资源，逐条署名；照片做了裁切、推拉，部分有调色或打码', flickr='Flickr，逐条署名', gov='美国联邦政府作品，公有领域',
            mixkit='Mixkit，免费许可', coverr='Coverr，免费许可')
fence = lambda s: s.replace('|', '／')
src = ['# S01E03 素材与资料来源（第五版）', '',
       f'素材明细（时段、裁切、审片结论）见 `素材清单.md`。成片用到 {len(used)} 条素材，同一原片裁成多段的只列一次。', '',
       '- 工厂、仓库、街景、电梯、会议画面只作行业示意，**不是希音的合作工厂、仓库或员工**，片尾同样说明。',
       '- 希音的门店与快闪店是本片的报道对象，可以出现店招；孟加拉国制衣厂的画面在标注里写明了国家。',
       '- 交易所、欧盟委员会、联邦贸易委员会、法院等机构只作地点画面，没有使用它们的标志做图形。', '']
for k, g in groups.items():
    if g: src += [f'## 画面：{NAME[k]}', '', '| id | 资料 | 作者 | 授权 |', '|---|---|---|---|'] + [f'| `{u}` | [{fence(m["title"])}]({m["url"]}) | {fence(m["author"])} | {fence(m["license"])} |' for u, m in g] + ['']
src += ['## 许可页面', '', '- Coverr：https://coverr.co/license ；Mixkit：https://mixkit.co/license/#videoFree',
        '- CC BY 2.0 / 3.0 / 4.0：https://creativecommons.org/licenses/by/4.0/ ；CC BY-SA 2.0 / 3.0 / 4.0：https://creativecommons.org/licenses/by-sa/4.0/ （旧版本把网址末尾的版本号换掉即可）',
        '- CC0 1.0：https://creativecommons.org/publicdomain/zero/1.0/', '',
        '## 配乐', '', '从 incompetech.com 直接下载，作者 Kevin MacLeod，许可均为 **CC BY 4.0**。只做了截取、淡入淡出与音量；其他各期没有用过。', '', '| 章 | 曲目 | 下载地址 |', '|---|---|---|']
for ch, m in zip(['00', '01–02', '03–05', '06', '07–08', '09–10', '11–12', '13 + 署名卡'], ['Crypto', 'Digital Lemonade', 'The Complex', 'Movement Proposition', 'Floating Cities', 'Voltaic', 'Perspectives', 'Eternal Hope']):
    src.append(f'| {ch} | {m} | https://incompetech.com/music/royalty-free/mp3-royaltyfree/{urllib.parse.quote(m)}.mp3 |')
src += ['', '署名：`"<曲名>" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0`。片尾品牌动画的配乐用仓库现成的 `brand/outro_sting.wav`。', '',
        '## 文字资料', '', '逐条列在 `docs/数字出处表.md`，原文存档在 `research/`。', '']
open(f'{EP}/docs/SOURCES.md', 'w').write('\n'.join(src))

# ---- 发布包 ----
mmss = lambda t: '%02d:%02d' % divmod(int(t), 60)
ch = [f'{mmss(c["t0"])} {c["name"]}' for c in film.plan['chapters']]
pub = f'''# S01E03 发布包（第五版）

## 标题

- 主标题：**几十块一件的衣服，希音怎么赚钱？**
- 封面副标：从近一千亿到两百六十多亿美元，发生了什么？
- 备选短标题：
  1. 上市那天，希音创始人站在角落里
  2. 每 100 块营收只赚 4 块，希音凭什么值过近千亿美元？
  3. 一款衣服只做 100 件：希音是怎么做大的

## 简介（可直接粘贴，约 {{N}} 字）

2026 年 9 月 1 日，希音在香港上市。上台敲锣的人里有一位仓储经理，创始人许仰天站在合影的角落里。

这一期从南京的婚纱生意讲起：许仰天怎么把别人嫌麻烦的“一百件”，做成一门大生意。然后算账：每 100 块营收，只剩 4 块经营利润，它靠什么活着？最后倒过来想：哪两件事，它不能出错？

标有“示例账”的按假设估算，不是哪家工厂的真实账；工厂、仓库、街景为资料画面，与片中公司没有对应关系。只讲商业常识，不构成任何投资建议。

章节：
{chr(10).join(ch)}

资料：希音招股书、配发结果公告、2026 年第三季度业绩公告；迅销年报；伯克希尔·哈撒韦 1991、2007 年致股东信；每日经济新闻、《晚点 LatePost》《财经》、财新等报道。
画面：Mixkit、Coverr、维基共享资源、Flickr。配乐：Kevin MacLeod（incompetech.com，CC BY 4.0）。逐条署名见置顶评论。

## 置顶评论（素材署名，可直接粘贴）

{{CREDITS}}

## 上传时

- 勾选平台的“内容由 AI 生成 / 含 AI 合成”声明（旁白是 AI 合成）。片子里和简介里都不写，只在平台后台勾选。
- 发布前确认账号是否需要财经认证；是否算“财经专业内容”由平台判定。
- 发布前再查一次：欧盟对希音的调查有没有新结论（片中说“目前，还没有结论”，截至 2026-12-24 成立）；美国一亿美元和解有没有变化。
- 完整素材清单（作品名、作者、许可、网址）在 `docs/SOURCES.md`。

'''
from collections import OrderedDict
by = OrderedDict()
for k in ('wiki', 'flickr', 'gov'):
    for _, m in groups[k]: by.setdefault(lic(m), []).append(re.split('[（(]', m['author'])[0].strip())
cred = '\n'.join(f'{l}：' + '、'.join(dict.fromkeys(a)) for l, a in by.items())
cred = '画面作者（照片做过裁切、推拉，部分有调色）\n' + cred + '\n其余画面：Mixkit、Coverr 免费许可\n配乐：Crypto · Digital Lemonade · The Complex · Movement Proposition · Floating Cities · Voltaic · Perspectives · Eternal Hope，Kevin MacLeod（incompetech.com），CC BY 4.0'
body = pub[pub.index('字）\n') + 3:pub.index('## 置顶评论')].strip()
pub = pub.replace('{N}', str(len(body))).replace('{CREDITS}', cred)
pub += '''## 标签

#看懂身边的生意 #希音 #SHEIN #许仰天 #跨境电商 #供应链 #商业思维 #巴菲特 #芒格 #巴芒价值
'''
open(f'{EP}/发布包.md', 'w').write(pub)
print('素材', len(used), {k: len(v) for k, v in groups.items()}, '章节', len(ch))
