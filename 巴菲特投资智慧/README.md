# 巴菲特投资智慧

- 成片：`巴菲特投资智慧_竖版.mp4`（1080×1920 · 30fps · 约 2 分 56 秒，视频号全屏）
- 封面：`封面_3x4.png`（1080×1440，与片尾同一张黑白肖像）
- 文案：`文案.md`（已确认版，含全部英文原文与逐条出处）
- 形式：人物微纪录片。真实照片 + 巴菲特采访影像 + 数据可视化 + **巴菲特本人原声 6 段** + 原创配乐；没有旁白。
- 右上角全程挂「巴芒价值」品牌角标，片尾是品牌大 logo（素材取自仓库根目录 `brand/`）。
- 画面里不出现系列名和集数。字体沿用前两集：数字与英文 Source Serif 4，标题与原话思源宋体 Bold，正文思源黑体。

## 结构

每条统一四层：**序号与标题 → 致股东信原话（中文 + 英文原文，标注年份）→ 伯克希尔的真实例子 → 数据模块 → 一句话**。十条按巴菲特投资理念的逻辑排列（看待股票与市场 → 买什么、什么价格买 → 守住结果），底部是 01—10 进度条，当前这条上方标出原话出自哪一年的致股东信。有原声的四条，原声响起时照片位置切到 2015 年 HBO 采访影像，字幕叠在影像下部。

| # | 智慧 | 原话出处 | 例子与数据 | 原声 |
|---|---|---|---|---|
| 开场 | — | — | — | 谈怎样写致股东信 |
| 01 | 买股票就是买企业 | 1996 年信 | 可口可乐股息 1994 年 7,500 万 → 2025 年 8.16 亿（约 11 倍） | 买进好企业，然后坐着不动 |
| 02 | 市场先生 | 1987 年信 | 1987.10.2—10.27 股价 4,250 → 2,675 美元（−37.1%）；当年净值 +19.5% | 股票不知道你持有它 |
| 03 | 别人贪婪时恐惧 | 1986 年信 | 2008—2009 年投入 211 亿美元 → 每年股息利息 21 亿（约 10%） | — |
| 04 | 安全边际 | 1992 年信 | 华盛顿邮报：市值约 1 亿 vs 内在价值 4—5 亿 | — |
| 05 | 能力圈 | 1996 年信 | 1999 年 −19.9%（标普 +21.0%）；2000—02 年 +29.7%（标普 −37.6%） | — |
| 06 | 护城河 | 2007 年信 | GEICO 市场份额 1995 年 2.5% → 2024 年约 11.6% | — |
| 07 | 以合理价格买好公司 | 1989 年信 | 喜诗糖果 2,500 万 → 累计税前利润 19 亿，追加投资 4,000 万 | 芒格让我转向好公司 |
| 08 | 重视管理层与资本配置 | 1989 年信 | 内布拉斯加家具城：1937 年 500 美元起家 → 1983 年 5,500 万美元买下 90%，没做审计 | 最糟糕的错误是没把人看透 |
| 09 | 别做裸泳的人 | 2001 年信 | 伯克希尔四次大跌 −59.1% / −37.1% / −48.9% / −50.7%；始终持有 300 亿以上现金 | — |
| 10 | 低成本指数基金 | 2017 年信 | 十年赌约：指数基金 +125.8% vs 5 只基金 +2.8%—87.7% | — |
| 结尾 | 看得懂 · 买得便宜 · 选对人 · 拿得住 | — | — | 长期做明智的决定，得到合理的回报 |

口径说明：
- **05**：涨跌是伯克希尔每股市值与含股息的标普 500，取自 2025 年年报业绩表；2000—2002 年为三年连乘：伯克希尔 1.266 × 1.065 × 0.962 − 1 = +29.7%，标普 0.909 × 0.881 × 0.779 − 1 = −37.6%。
- **01**：“持股再没变过”的依据：2022 年信写明 1994 年 8 月买完、成本 13 亿美元的 4 亿股（拆股后口径）至今持有；2025 年年报持仓表成本仍为 12.99 亿美元。“约 11 倍”= 8.16 亿 ÷ 7,500 万。
- **06**：1995 年 2.5% 为巴菲特信中的个人车险市场份额；2024 年约 11.6% 为 2025 年 10-K 引用的 A.M. Best 数据（按签单保费），口径接近但不完全相同。
- **08**：英文原话在 1989 年信中以 “Conversely,” 开头，片中从 “We do not wish…” 截起；“5,500 万美元的支票换她的承诺”见 1984 年信，买入发生在 1983 年。
- “一句话”是本片的提炼，不是巴菲特原话。

## 数据出处

见 `文案.md` 末尾的出处表（已按新编号排列，全部来自伯克希尔致股东信与年报）。

## 原声与影像

全部来自 HBO / Kunhardt Film Foundation 纪录片《成为沃伦·巴菲特》对巴菲特的完整采访（2015 年 10 月 7 日录制；官方发布版 “Rule #1: Never Lose Money” 的互联网档案馆镜像），都是前两集没用过的片段。截取时间与逐词时间见 `src/voice.json`；英文已对照音频逐词核对，音频未剪；影像裁掉了右上角时间码与底部片名水印。**原声、影像与新闻照片的版权归原作者所有，公开发布前请确认授权**；这些素材不入库，构建时自动下载。

| 用在 | 原片位置 | 章节 |
|---|---|---|
| 开场 | 1:40.3—1:51.5 | On writing the annual report |
| 01 | 4:43.1—4:50.0 | On decision making |
| 02 | 34:52.5—35:00.7 | Business and emotion |
| 07 | 19:18.3—19:31.0 | On Charlie Munger |
| 08 | 40:49.6—40:58.5 | The worst mistake he's made |
| 结尾 | 40:24.0—40:30.9 | The danger of inequity |

## 照片

片尾与封面的黑白肖像沿用《致敬 · 沃伦·巴菲特》的照片清单（CNBC）。其余照片来自 Wikimedia Commons，CC BY / BY-SA 素材发布时需署名：

| 用在 | 文件 | 作者 | 许可 |
|---|---|---|---|
| goldman | [200 West Street 001.jpg](https://commons.wikimedia.org/wiki/File%3A200_West_Street_001.jpg) | Kidfly182 | CC BY 4.0 |
| wallsign | [Monochrome wall street sign (Unsplash).jpg](https://commons.wikimedia.org/wiki/File%3AMonochrome_wall_street_sign_%28Unsplash%29.jpg) | Chris Li chrisli | CC0 |
| sees | [PIC 0070, Sees Candies, Sunnyvale, CA (4491198172).jpg](https://commons.wikimedia.org/wiki/File%3APIC_0070%2C_Sees_Candies%2C_Sunnyvale%2C_CA_%284491198172%29.jpg) | Jim G from Silicon Valley, CA, USA | CC BY 2.0 |
| wapo | [Washington Post building.jpg](https://commons.wikimedia.org/wiki/File%3AWashington_Post_building.jpg) | Daniel X. O'Neil from USA | CC BY 2.0 |
| nasdaq | [NASDAQ Market Site 201506.jpg](https://commons.wikimedia.org/wiki/File%3ANASDAQ_Market_Site_201506.jpg) | Luca Marfè at Italia all'ONU | CC BY 2.0 |
| coke | [Coca-Cola 6 bottle pack.JPG](https://commons.wikimedia.org/wiki/File%3ACoca-Cola_6_bottle_pack.JPG) | Shahroozporia | CC0 |
| tide | [Beach Arromanches Calvados low tide.jpg](https://commons.wikimedia.org/wiki/File%3ABeach_Arromanches_Calvados_low_tide.jpg) | Jebulon | CC0 |
| geico | [GEICO headquarters.jpg](https://commons.wikimedia.org/wiki/File%3AGEICO_headquarters.jpg) | Coolcaesar at en.wikipedia | CC BY-SA 3.0 |
| nyse | [New York Stock Exchange August 2017 02.jpg](https://commons.wikimedia.org/wiki/File%3ANew_York_Stock_Exchange_August_2017_02.jpg) | Arild Vågen | CC BY-SA 4.0 |
| nfm | [Nebraska Furniture Mart (KC).jpg](https://commons.wikimedia.org/wiki/File%3ANebraska_Furniture_Mart_%28KC%29.jpg) | Lectrician2 | CC BY-SA 4.0 |

## 配乐

原创，G 大调，76 BPM，55 小节：钢琴八分音符持续音型（G–D/F#–Em–C）+ 弦乐 + 大提琴，每条开头一记定音鼓，原声出现时音乐自动压低约 11 dB，最后落在 G 大调和弦上。乐谱在 `src/music.py`。钢琴音色 FreePats YDP Grand Piano（CC-BY 3.0），其他乐器 FluidR3 GM。

## 重新生成

```bash
./build.sh                 # 只出竖版
python3 src/cover.py       # 3:4 封面
```

- `src/timeline.py`：段落与小节、原声出现时间
- `src/video.py`：十条的文字与数据 `CASES`、版式与全部动画；`python3 src/video.py still 80 a.png` 预览任意一帧
- `src/music.py`：乐谱与混音；`src/fetch_assets.py`：下载照片、截取原声与影像
