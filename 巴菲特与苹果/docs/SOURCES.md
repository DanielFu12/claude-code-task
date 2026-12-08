# 《十年苹果——巴菲特为什么卖掉了大半》资料来源、引语出处与素材授权（第二版）

成片时长 11:09.0。下文时间戳为该句旁白在成片中开始的时刻（由 `work/timeline.json` 自动生成，竖版、横版共用同一条时间线）。

## 1. 事实前提与行情

- **巴菲特去世**：[伯克希尔公告（Business Wire，2026-12-01）](https://www.businesswire.com/news/home/20261201817704/en/Berkshire-Hathaway-Announces-the-Passing-of-Warren-E.-Buffett-its-Chairman-Emeritus)：以名誉董事长身份安详离世，享年 96 岁；公告未公布死因，片中不推测。格雷格·阿贝尔自 2026-01-01 起任首席执行官。
- **行情**：Yahoo Finance 日线（`data/aapl_daily.json`，拆股调整）。苹果历史最高收盘 2026-11-27 $358.54；本片所有市值、收益均按 **2026-12-04 收盘 $345.87** 计算（`data/calc.py` 的 ASOF）。
- **市值约 5.2 万亿美元**：$358.54 × 苹果 FY2026 10-K 期末流通股约 145.3 亿股 ≈ $5.21 万亿（本片推算）。

## 2. 持仓（伯克希尔 13F，CIK 1067983；2020 年 1 拆 4 已调整）

| 季度末 | 持股 |
|---|---|
| 2016-03-31 | 39,246,988 |
| 2016-06-30 | 60,910,808 |
| 2016-09-30 | 60,910,808 |
| 2016-12-31 | 229,438,608 |
| 2017-03-31 | 517,428,424 |
| 2017-06-30 | 520,767,840 |
| 2017-09-30 | 536,371,128 |
| 2017-12-31 | 661,335,848 |
| 2018-03-31 | 958,270,532 |
| 2018-06-30 | 1,007,823,508 |
| 2018-09-30 | 1,009,915,116 |
| 2018-12-31 | 998,357,316 |
| 2019-03-31 | 998,357,316 |
| 2019-06-30 | 998,357,316 |
| 2019-09-30 | 995,354,716 |
| 2019-12-31 | 980,622,264 |
| 2020-03-31 | 980,622,264 |
| 2020-06-30 | 980,622,264 |
| 2020-09-30 | 944,295,554 |
| 2020-12-31 | 887,135,554 |
| 2021-03-31 | 887,135,554 |
| 2021-06-30 | 887,135,554 |
| 2021-09-30 | 887,135,554 |
| 2021-12-31 | 887,135,554 |
| 2022-03-31 | 890,923,410 |
| 2022-06-30 | 894,802,319 |
| 2022-09-30 | 894,802,319 |
| 2022-12-31 | 895,136,175 |
| 2023-03-31 | 915,560,382 |
| 2023-06-30 | 915,560,382 |
| 2023-09-30 | 915,560,382 |
| 2023-12-31 | 905,560,000 |
| 2024-03-31 | 789,368,450 |
| 2024-06-30 | 400,000,000 |
| 2024-09-30 | 300,000,000 |
| 2024-12-31 | 300,000,000 |
| 2025-03-31 | 300,000,000 |
| 2025-06-30 | 280,000,000 |
| 2025-09-30 | 238,212,764 |
| 2025-12-31 | 227,917,808 |
| 2026-03-31 | 227,917,808 |
| 2026-06-30 | 227,917,808 |
| 2026-09-30 | 227,917,808 |

- 峰值：2018-09-30 约 10.10 亿股（“可最多的时候，伯克希尔持有超过 10 亿股”）。
- 截至 2026-09-30 的 13F：227,917,808 股（约 2.28 亿股），与 2025 年底相同——2026 年起没有再卖；苹果仍是第一大持仓。
- 2023 年 9 月底约 9.16 亿股 → 此后两年多卖出 6.88 亿股（约四分之三），按各季度减持股数 × 季度日均价估算，套现约 $1,342 亿，估算均价约 $195（本片估算，税前）。
- “假如一股不卖”：9.16 亿股 × $345.87 ≈ $3,167 亿（本片推算）。
- 2024 年第二季度一个季度卖出约 3.89 亿股（13F 2024Q1 → 2024Q2 的差），接近当时持仓的一半。

## 3. 总账与年化回报（`data/calc.py` → `data/calc.json`，全部税前、本片估算）

- 累计买入约 $412 亿（各季度增持股数 × 季度日均价；伯克希尔 2018 年报持仓表官方成本 $360 亿，与估算一致）。
- 卖出所得约 $1,467 亿；累计股息约 $61 亿（每股股息 × 除息日前一季末持股）；剩下的 2.28 亿股 × $345.87 ≈ $788 亿。
- 合计约 $2,316 亿，约为投入的 **5.6 倍**。
- 年化回报：按每季度买卖与股息的实际时间计算内部收益率，约 **29.4%**；同额同时点买入标普 500 全收益指数（^SP500TR，`data/sp500tr_daily.json`）并持有至 2026-12-04，约值 $1,336 亿，年化约 **14.3%**。片中“差不多是它的两倍”= 29.4% ÷ 14.3%。
- 市盈率（季度日均价 ÷ 上一财年摊薄每股收益，苹果 10-K，拆股调整）：2016 年四季度约 14 倍；2018 年一季度约 19 倍；2024 年二季度约 30 倍；2026-12-04 约 38.5 倍。
- 卖出那 6.9 亿股如今多值约 1040 亿：6.88 亿股 × ($345.87 − 估算均价 $195) ≈ $1037 亿（本片推算，税前、只算股价的账面差额）。

## 4. 苹果经营数据（苹果 10-K）

| 财年 | 净利润 | 摊薄每股收益 | 期末股数 | 回购 |
|---|---|---|---|---|
| FY2014 | $395 亿 | $1.61 | 244.9 亿 | $450 亿 |
| FY2015 | $534 亿 | $2.31 | 231.7 亿 | $353 亿 |
| FY2016 | $457 亿 | $2.08 | 220.0 亿 | $297 亿 |
| FY2017 | $484 亿 | $2.30 | 210.1 亿 | $329 亿 |
| FY2018 | $595 亿 | $2.98 | 200.0 亿 | $727 亿 |
| FY2019 | $553 亿 | $2.97 | 186.0 亿 | $669 亿 |
| FY2020 | $574 亿 | $3.28 | 175.3 亿 | $724 亿 |
| FY2021 | $947 亿 | $5.61 | 168.6 亿 | $860 亿 |
| FY2022 | $998 亿 | $6.11 | 163.3 亿 | $894 亿 |
| FY2023 | $970 亿 | $6.13 | 158.1 亿 | $776 亿 |
| FY2024 | $937 亿 | $6.08 | 154.1 亿 | $949 亿 |
| FY2025 | $1,120 亿 | $7.46 | 150.0 亿 | $907 亿 |
| FY2026 | $1,322 亿 | $8.98 | 147.2 亿 | $864 亿 |
- FY2026（2026-09-27 财年末，10-K）：净利润约 $1322 亿、摊薄每股收益约 $8.98（片中“从 457 亿增至 1322 亿，约 2.9 倍；每股收益从 2.08 增至 8.98，约 4.3 倍”）。
- 2016–2026 财年累计回购约 8000 亿美元（片中口径：流通在外的股票减少约三成）。
- 2021 年：伯克希尔没有增持，持股比例从 5.39% 升到 5.55%（2021 年致股东信）；当年苹果净利润 946.8 亿 × 5.55% ≈ 56 亿（“伯克希尔应占的苹果利润”），伯克希尔收到股息 7.85 亿。

## 5. 屏幕上的原话（只用公开文字记录；英文原句 + 中文翻译）

| 首次出现 | 原文 | 中文 | 出处 |
|---|---|---|---|
| 1:27.4 | “I learned a lot from Warren Buffett and his philosophy.” | 我从巴菲特和他的理念中学到了很多。 | 美联社（AP）报道，2006 年（段永平拍得与巴菲特共进午餐） |
| 1:41.4 | （中文原话） | “苹果确实做到了我想做的事情，2011年1月的时候我就是想通了这点才开始买苹果的。” | 段永平网络问答，2024-09-12，收录于《大道：段永平投资问答录》 |
| 2:36.9 | “When I take a dozen kids, as I do on Sundays out to Dairy Queen they're all holding their Apple, they barely can talk to me except if I'm ordering ice cream or something like that.” | 周日我带十几个孩子去冰雪皇后，他们个个拿着苹果，除了我给他们点冰淇淋的时候，几乎顾不上跟我说话。 | [CNBC Squawk Box 访谈，2017-02-27](https://www.cnbc.com/id/104681222?view=story) |
| 2:50.7 | “if we didn't have it, people left the store and went to Best Buy or someplace.” | 如果我们缺货，顾客就离开，去百思买或者别的店。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://steadycompounding.com/transcript/brk-2024/) |
| 3:01.2 | “But I think the psychologists call this apperceptive mass… big action in the case of Apple.” | 我想心理学家管这叫“统觉团”……在苹果上，是一次大行动。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://steadycompounding.com/transcript/brk-2024/) |
| 3:23.3 | （中文原话） | “我觉得苹果的生意模式，是比可口可乐要好的。” | 段永平浙江大学讲座，2025-01-05（回忆 2018 年与巴菲特的晚餐） |
| 3:41.7 | “My flip phone is permanently gone.” | 我的翻盖手机，永远退役了。 | [CNBC Squawk Box 访谈，2020-02-24](https://www.cnbc.com/2020/02/24/warren-buffett-says-he-finally-has-an-iphone.html) |
| 3:54.2 | “I don't think of Apple as a stock. I think of it as our third business.” | 我不把苹果当成一只股票，我把它当成我们的第三大生意。 | [CNBC Squawk Box 访谈，2020-02-24](https://www.cnbc.com/2020/02/24/warren-buffett-says-apple-is-probably-the-best-business-i-know-in-the-world.html) |
| 4:02.4 | “It's probably the best business I know in the world.” | 这可能是我所知道的，世界上最好的生意。 | [CNBC Squawk Box 访谈，2020-02-24](https://www.cnbc.com/2020/02/24/warren-buffett-says-apple-is-probably-the-best-business-i-know-in-the-world.html) |
| 4:06.8 | “And if they had to give up a second car or give up their iPhone, they'd give up their second car.” | 如果让他们在第二辆车和 iPhone 之间放弃一个，他们会放弃第二辆车。 | [伯克希尔 2023 年股东大会（2023-05-06）](https://steadycompounding.com/transcript/brk-2023/) |
| 5:02.3 | “We spent no Berkshire funds to gain our accretion. Apple's repurchases did the job.” | 我们没有花伯克希尔一分钱，苹果的回购替我们做到了。 | [2021 年致股东信](https://www.berkshirehathaway.com/letters/2021ltr.pdf) |
| 5:51.5 | “having heard me say that, it was a dumb decision.” | （2020 年卖出一部分）听我这么说，那是个愚蠢的决定。 | [伯克希尔 2023 年股东大会（2023-05-06）](https://steadycompounding.com/transcript/brk-2023/) |
| 7:54.5 | “But I don't mind at all, under current conditions, building the cash position.” | 在当前情况下，我一点也不介意增加现金。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://steadycompounding.com/transcript/brk-2024/) |
| 8:18.3 | “we will have Apple as our largest investment.” | 苹果仍会是我们最大的投资。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://steadycompounding.com/transcript/brk-2024/) |
| 9:20.9 | “I talked when I should have walked.” | 我只是说了，却没有做。 | [2004 年致股东信](https://www.berkshirehathaway.com/letters/2004ltr.pdf) |
| 10:07.6 | “I'm somewhat embarrassed to say that Tim Cook has made Berkshire a lot more money than I've ever made Berkshire Hathaway.” | 说来有点惭愧，蒂姆·库克为伯克希尔赚的钱，比我为伯克希尔赚的还要多得多。 | [伯克希尔 2025 年股东大会（2025-05-03）](https://buffett.cnbc.com/video/2025/05/05/tim-cook-has-made-berkshire-a-lot-more-money-than-i-have.html) |
| — | “Apple strikes me as having quite a sticky product and an enormously useful product to people that use it, not that I do” | 在我看来，苹果的产品很有黏性，对使用它的人非常有用——虽然我自己不用。 | [CNBC Squawk Box 访谈，2017-02-27](https://fortune.com/2017/02/27/warren-buffett-apple-shares) |
| — | “I love the idea of having our 5 percent, or whatever it may be, grow to 6 or 7 percent without us laying out a dime.” | 我很喜欢这样：我们的 5% 不花一分钱，就涨到 6% 或 7%。 | [伯克希尔 2018 年股东大会（2018-05-05）](https://buffett.cnbc.com/video/2018/05/05/warren-buffett-supports-apples-stock-buyback-program.html) |
| — | “It just happens to be a better business than any we own” | 它恰好比我们拥有的任何生意都更好。 | [伯克希尔 2023 年股东大会（2023-05-06）](https://steadycompounding.com/transcript/brk-2023/) |
| — | “And we are paying a 21% federal rate on the gains we're taking in Apple.” | 我们在苹果上实现的收益，要缴 21% 的联邦税。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://buffett.cnbc.com/video/2024/05/06/buffett-prospect-of-higher-tax-rate-in-the-future-made-sale-of-apple-shares-more-attractive-now.html) |
| — | “it's one of the great products, maybe the greatest product of all time.” | 它是伟大的产品之一，也许是有史以来最伟大的产品。 | [伯克希尔 2024 年股东大会（2024-05-04）](https://steadycompounding.com/transcript/brk-2024/) |
| — | “To be precise, Berkshire last year made four payments to the IRS that totaled $26.8 billion.” | 确切地说，伯克希尔去年向美国国税局缴了四笔税，合计 268 亿美元。 | [2024 年致股东信](https://www.berkshirehathaway.com/letters/2024ltr.pdf) |
| — | “I wanted to find a chance to say thanks to him.” | 我只是想找个机会，当面谢谢他。 | 美联社（AP）报道，2006 年（段永平拍得与巴菲特共进午餐） |

- 片中没有使用任何巴菲特或段永平的原声，也没有任何 AI 模仿的人声；原话只以屏幕引语卡呈现。更完整的核实记录见 `research/meeting_quotes.md`、`research/letters_apple.md`、`research/stories.md`。

## 6. 旁白逐句出处

| 时间 | 旁白 | 出处 |
|---|---|---|
| | **开场** | |
| 0:01.2 | 2026年11月27日，苹果收盘创下历史新高，市值约5.2万亿美元。 | Yahoo Finance 日线：2026-11-27 收盘 $358.54（历史最高收盘）× 苹果 FY2026 10-K 期末股数 145.3 亿 ≈ $5.21 万亿 |
| 0:07.8 | 四天后，12月1日，伯克希尔宣布：沃伦·巴菲特安详离世，享年96岁。 | 伯克希尔公告（Business Wire 2026-12-01）：Berkshire Hathaway Announces the Passing of Warren E. Buffett, its Chairman Emeritus |
| 0:15.0 | 在伯克希尔最新的持仓报告里，苹果仍是第一大，约2.28亿股；可最多的时候，伯克希尔持有超过10亿股。 | 13F 2026-09-30：227,917,808 股，$75.9B，占 13F 总市值 25.0%，第一大；13F 2018-09-30：1,009,915,116 股（按 2020 年 1 拆 4 调整） |
| 0:24.0 | 2023年9月底，伯克希尔还持有约9.16亿股；此后两年多，它卖掉了其中约四分之三，套现约1340亿美元。假如一股不卖，这些股票如今值约3170亿。 | 13F：2023-09-30 915,560,382 股 → 2025-12-31 227,917,808 股（此后至 2026-09-30 未变）；套现 = 各季度减持股数 × 季度日均收盘价（估算，税前）；915,560,382 × $345.87（2026-12-04 收盘） |
| 0:38.4 | 他为什么要卖？卖错了吗？ | 本片叙述 |
| | **看懂一部手机** | |
| 0:47.3 | 巴菲特一生都守着一条规矩：只做自己看得懂的生意。看得懂的范围，他叫作“能力圈”。 | 本片叙述 |
| 0:54.6 | 所以，他长期远离科技股。少有的一次例外，是2011年买入IBM，投入一百多亿美元；后来他承认判断有误，到2018年全部卖光。 | Bloomberg 2018-05-04（Buffett: almost certain Berkshire holds zero IBM after Q1 2018 sales）；伯克希尔 2011 年起买入 IBM 逾 $100 亿 |
| 1:07.2 | 就连他自己用的手机，也一直是一部老式翻盖机。 | CNBC 2020-02-24（此前约 20 美元的三星翻盖手机） |
| 1:11.5 | 而另一个人，比他更早看懂了苹果。 | 本片叙述 |
| 1:15.0 | 2006年，一位中国企业家以62万美元，拍下了与巴菲特共进午餐的机会，只比第二名多出100美元。他竞拍用的账户名，意思是“快即是慢”。 | 美联社 2006-06-23：eBay 格莱德基金会拍卖，2006-06-22 结束，“fastisslow” 出价 $620,100，第二名 $620,000 |
| 1:27.4 | 他叫段永平，步步高的创始人。他说，自己从巴菲特身上学到了很多，只是想找个机会，当面道一声谢。 | 美联社 2006-06-23：“I learned a lot from Warren Buffett and his philosophy” / “I wanted to find a chance to say thanks to him.” |
| 1:35.8 | 他还准备了一个问题：钱太多，又找不到好的投资对象，该怎么办？ | 美联社 2006-06-23：“when you have too much money in your hand, and don’t find very good targets, what do you do?” |
| 1:41.4 | 2011年初，段永平开始买入苹果。按他自己的说法，那时他终于想通了：苹果把用户体验做到了极致，它的生意模式，已经形成了护城河。 | 段永平网络问答 2011-01-22、2024-09-12（《大道：段永平投资问答录》收录） |
| 1:53.0 | 后来，苹果成了他投资组合里分量最重的股票。 | H&H International 13F（2018 起有数据）：苹果占比约五成至八成，均为第一 |
| 1:58.3 | 五年后，2016年第一季度，伯克希尔第一次买入苹果，投入约10亿美元。出手的并不是巴菲特本人，而是他的两位投资经理之一，托德·库姆斯或特德·韦施勒。巴菲特后来证实了这一点，但始终没有说是哪一位。 | 13F 2016Q1（2016-05-16 披露）：拆股前 9,811,747 股，约 $1.07B；CNBC 2017-08-30：巴菲特确认由两位投资经理之一买入，拒绝透露是谁 |
| 2:15.8 | 当时的苹果，正被市场看淡：2016财年，iPhone的销量第一次出现下滑，苹果的全年营收，也出现了15年来的首次下降。 | 苹果 FY2016 10-K：iPhone 销量 2.119 亿部（FY2015 2.312 亿部）；营收 $215.6B（FY2015 $233.7B，上一次下降为 FY2001） |
| 2:25.9 | 那年年底，巴菲特亲自出手，开始大举买入。那时，苹果的股价只相当于它一年每股利润的约14倍，也就是市盈率约14倍。 | 2020 年致股东信：“We began buying Apple stock late in 2016”；2016Q4 均价 $28.35 ÷ FY2016 摊薄 EPS $2.08 ≈ 13.6 倍 |
| 2:36.9 | 他看懂苹果，靠的不只是财报，还有身边的小事。周日，他常带十几个孩子去伯克希尔旗下的冰雪皇后吃冰淇淋；孩子们个个拿着自己的苹果设备，除了点单，几乎顾不上跟他说话。 | CNBC Squawk Box 2017-02-27 实录（冰雪皇后为伯克希尔旗下企业） |
| 2:50.7 | 在伯克希尔旗下的内布拉斯加家具城，他又注意到：店里卖苹果产品，定价低到自己不赚钱；可只要一缺货，顾客就转身离开，去别的店买。 | 2024 年股东大会：“selling Apple products at a price where we weren’t even making any money… people left the store and went to Best Buy” |
| 3:01.2 | 多年以后他回忆：这些零散的观察日积月累，会在某一刻凝结成行动。心理学家把这种积累起来的认识，叫作“统觉团”；在苹果上，它促成了一次大行动。 | 2024 年股东大会：“apperceptive mass… crystallizes your thinking into action… big action in the case of Apple” |
| 3:13.6 | 到2018年7月初，伯克希尔已持有略多于10亿股苹果，成本约360亿美元。苹果，成了它的第一大持仓。 | 2020 年致股东信；2018 年持仓表（苹果市值 $40.3B 居首） |
| 3:23.3 | 也是在2018年，段永平专程去见了巴菲特。饭桌上，他说：我觉得苹果的生意模式，比可口可乐还要好。巴菲特回了一句：I got it，我明白。 | 段永平 2025-01-05 浙江大学讲座（IT之家、证券之星文字实录一致） |
| 3:35.0 | 不过那时，巴菲特已经买了两年。段永平后来说：他买苹果，跟我没关系。 | 同上讲座：“他买了很多苹果（股票），这个跟我没关系”；段永平雪球：“巴菲特买苹果是他自己的决定” |
| 3:41.7 | 2020年，巴菲特终于换上了iPhone。他说：我的翻盖手机，永远退役了。 | CNBC 2020-02-24：“My flip phone is permanently gone.”（iPhone 11） |
| | **买的是生意** | |
| 3:50.1 | 在巴菲特眼里，苹果从来不只是一家卖手机的公司。 | 本片叙述 |
| 3:54.2 | 2020年他说：我不把苹果当成一只股票，我把它当作伯克希尔的第三大生意，仅次于保险和铁路。 | CNBC 2020-02-24：“I don’t think of Apple as a stock. I think of it as our third business… a bigger commitment than… any business except insurance and the railroad” |
| 4:02.4 | 他还说，这可能是他所知道的，世界上最好的生意。 | CNBC 2020-02-24：“It's probably the best business I know in the world.” |
| 4:06.8 | 好在哪里？2023年，他打了个比方：如果让用户在第二辆车和iPhone之间放弃一个，他们会放弃第二辆车。 | 2023 年股东大会实录 |
| 4:15.3 | 这背后，是他一生的信条：买股票，就是买下一门生意的一部分。股价每天都在变，而生意的价值，取决于它未来能赚多少钱。 | 本片叙述（巴菲特历年致股东信的一贯观点） |
| 4:25.4 | 那么，这门生意替伯克希尔赚了多少？以2021年为例：苹果付给伯克希尔的股息是7.85亿美元；而按持股比例，伯克希尔应占的苹果利润，高达56亿美元。 | 2021 年致股东信 |
| 4:38.5 | 股息之外，那些没有发下来的利润，同样属于伯克希尔。把它们也算进来，这样算出的收益，巴菲特称之为“透视盈余”。 | 巴菲特历年致股东信（look-through earnings）；2021 年致股东信：only dividends are counted in GAAP earnings |
| 4:47.6 | 这些留在苹果的利润，大部分被拿去从市场上买回自己的股票，再注销掉，这就是回购。 | 2021 年致股东信：“Much of what the company retained was used to repurchase Apple shares” |
| 4:54.4 | 从2016到2026财年，苹果累计花了约8000亿美元回购，流通在外的股票减少了约三成。 | 苹果 10-K 现金流量表（PaymentsForRepurchaseOfCommonStock）FY2016–FY2026 合计 $799.6B（FY2016–FY2025 $713.2B + FY2026 $86.4B）；期末流通股 21.34B → 14.53B（−31.9%） |
| 5:02.3 | 结果是：仅2021年一年，苹果的股数减少了约3%；伯克希尔没有花钱增持，持股比例就从5.39%升到了5.55%。巴菲特写道：我们没花伯克希尔一分钱，苹果的回购替我们做到了。 | 2021 年致股东信 |
| 5:18.8 | 回购还有一个效果：同样的利润，由更少的股票来分。从2016到2026财年，苹果的净利润从457亿美元增至1322亿，约为原来的2.9倍；每股收益从2.08美元增至8.98美元，约为原来的4.3倍。 | 苹果 10-K：FY2016 净利 $45.7B、摊薄 EPS $2.08（拆股调整）；FY2026 净利 $132.2B、摊薄 EPS $8.98 |
| | **十年账本** | |
| 5:39.0 | 好生意，加上好价格，账本会说话。 | 本片叙述 |
| 5:42.8 | 到2023年底，伯克希尔持有的苹果市值约1743亿美元，几乎占了它全部股票投资的一半。 | 2023 年报 K-84/85：$174.3B ÷ $353.8B ≈ 49% |
| 5:51.5 | 这些年里，他也零星卖过一些。卖得最多的是2020年，落袋约110亿美元；三年后，他在股东大会上说：那是个愚蠢的决定。 | 2020 年致股东信（$11 billion）；2023 年股东大会（“it was a dumb decision”） |
| 6:02.9 | 然而，从2023年第四季度开始，真正的减持来了。 | 13F：2023Q4 −1,000 万股；2024Q1 −1.16 亿股 |
| 6:07.9 | 2024年第二季度，伯克希尔一个季度就卖出约3.89亿股，接近当时持仓的一半。 | 13F 2024Q2：789,368,450 → 400,000,000 |
| 6:15.4 | 到2025年底，只剩约2.28亿股。2026年起，格雷格·阿贝尔接任首席执行官；截至2026年9月底的持仓报告显示，伯克希尔没有再卖苹果。 | 13F 2025Q4、2026Q1、2026Q2、2026Q3：均为 227,917,808 股；伯克希尔公告：阿贝尔 2026-01-01 起任 CEO |
| 6:28.1 | 算算总账。按估算，十年间伯克希尔前后累计买入苹果约410亿美元。 | data/calc.py（估算）：各季度增持股数 × 季度日均收盘价 |
| 6:35.2 | 卖出所得约1470亿，股息约60亿，再加上手里剩下的股票约790亿，合计约2320亿美元，约为投入的5.6倍。这些都是税前的数字。 | data/calc.py（估算，税前）：卖出 $146.7B + 股息 $6.1B + 现值 $78.8B（227,917,808 × $345.87）= $231.6B；÷ 买入 $41.2B ≈ 5.6 倍 |
| 6:50.0 | 把每一笔买入、卖出和股息的时间都算进去，年化回报约29%。如果同样的钱、在同样的时间买入标普500指数，并一直持有到2026年12月4日，含股息约值1340亿美元，年化约14%。苹果这笔投资的年化回报，差不多是它的两倍。 | data/calc.py（估算，税前）：苹果现金流内部收益率 29.4%；同期同额买入 ^SP500TR 并持有至 2026-12-04 价值 $133.6B，IRR 14.3% |
| | **他为什么卖** | |
| 7:13.3 | 既然这么好，为什么要卖？2024年的股东大会上，他给出了线索。 | 2024 年股东大会 |
| 7:18.7 | 第一，价格。他开始大举买入时，苹果的市盈率约14倍；2024年大举卖出时，已接近30倍。生意还是那门好生意，可同样一块钱的利润，市场的出价却高了一倍多。 | data/calc.py：2016Q4 13.6 倍；2024Q2 30.4 倍（季度均价 ÷ 上一财年摊薄 EPS） |
| 7:33.8 | 第二，税。他说，伯克希尔在苹果上实现的收益，要按21%缴联邦税；这个税率，不久前还是35%，过去更曾高达52%。 | 2024 年股东大会：“we are paying a 21% federal rate on the gains we’re taking in Apple… that rate was 35% not that long ago, and it’s been 52% in the past” |
| 7:46.1 | 他判断，未来税率上调的可能性不小。言下之意：与其将来按更高的税率缴，不如趁现在先卖一部分。 | 2024 年股东大会（CNBC 段落摘要：higher taxes are quite likely）；“言下之意”为本片解读 |
| 7:54.5 | 第三，现金。他说，在当前情况下，他一点也不介意增加现金。当年段永平准备带去饭桌的那个问题——钱太多，好机会太少，该怎么办——这时，轮到巴菲特自己来回答了。 | 2024 年股东大会：“But I don’t mind at all, under current conditions, building the cash position.”；后半句为本片叙述 |
| 8:08.2 | 还有一点，他没有明说，却摆在桌面上：一只股票，占了伯克希尔股票投资的近一半。再好的生意，这样的集中度，也是风险。 | 2023 年报（49%）；本片解读，非巴菲特原话 |
| 8:18.3 | 但他同时强调：苹果，仍会是我们最大的投资。后来也确实如此。 | 2024 年股东大会；2024、2025 年致股东信持仓表与 13F 至 2026-09-30（苹果均居首） |
| 8:24.4 | 那么，卖错了吗？2023年第四季度以来卖出的约6.9亿股，估算均价约195美元；而2026年12月4日，苹果的收盘价是346美元。 | data/calc.py（估算）：687,642,574 股，均价 $195.10；2026-12-04 收盘 $345.87 |
| 8:37.1 | 如果没卖，这些股票如今会比当初卖出的价钱多值约1040亿美元。不过，这只是税前、只看股价的账面差额，还没算那笔现金买国债挣到的利息。 | 687.6M × ($345.87 − $195.10) ≈ $1,037 亿（税前） |
| 8:50.1 | 卖出之后的这两年多，苹果的每股收益又增长了近一半，市场给它的估值，也从约30倍升到了38倍多。而这两件事，在他卖出的那一刻，谁也无法确知。 | 摊薄 EPS：FY2023 $6.13 → FY2026 $8.98（+46%）；P/E：2024Q2 30.4 → 2026-12-04 38.5（$345.87 ÷ FY2026 EPS $8.98） |
| 9:02.7 | 所以，他的卖出，出于对价格、税、现金和仓位的考量，而不是对这门生意的否定。 | 本片观点 |
| | **卖与不卖** | |
| 9:12.1 | 回头看，同样是伟大的企业：可口可乐，他持有38年，一股未卖；苹果，不到十年，就卖掉了四分之三以上。 | 回顾 · 可口可乐（2003 信：KO 持仓最后一次变动在 1994 年；13F 2026-09-30：4 亿股）；13F |
| 9:20.9 | 1998年，可口可乐的市盈率高达约47倍。泡沫年代，他说过手里有些股票的价格跑到了价值前面，却没有卖。后来，他在致股东信里承认：我只是说了，却没有做。 | KO 1998 10-K；2004 年致股东信：“Though I said at the time that certain of the stocks we held were priced ahead of themselves… I talked when I should have walked.” |
| 9:35.1 | 2024年，苹果的市盈率接近30倍，又占了伯克希尔股票投资的近一半。这一次，他卖了。 | 13F；data/calc.py |
| 9:43.0 | 比他更早重仓苹果的段永平，也在减持。外界普遍认为，有一只基金由他管理；它的持仓报告显示：苹果从2024年6月底的约6400万股，减到了2026年9月底的约2100万股，少了约三分之二。 | H&H International 13F：2024-06-30 63,924,255 股 → 2026-09-30 21,202,403 股（−66.8%；苹果仍占其 13F 市值 41.1%，第一大）；基金归属为媒体报道 |
| 9:59.3 | 2026年7月，他在网上打了个比方：自己的“水果”，已经比较成熟了。卖出的钱，他也买了美国短期国债。 | 澎湃新闻 2026-07-23（香港01 同日报道相同内容）：“我的水果（苹果公司）已经比较成熟了，刚刚被call走了一些（买了t-bill了）” |
| 10:07.6 | 2025年，在他以首席执行官身份主持的最后一次股东大会上，巴菲特说：说来有点惭愧，蒂姆·库克为伯克希尔赚的钱，比我为伯克希尔赚的还要多得多。 | 2025 年股东大会（2025-05-03；会上宣布年底卸任 CEO，阿贝尔 2026-01-01 接任） |
| 10:19.5 | 这十年，留下了四条朴素的道理。 | 本片总结 |
| 10:22.4 | 第一，看得懂，才下重注。 | 本片总结 |
| 10:25.0 | 第二，买股票，就是买生意。 | 本片总结 |
| 10:27.6 | 第三，再好的生意，也要看价格。 | 本片总结 |
| 10:30.6 | 第四，仓位和税，都要算进账里。 | 本片总结 |
| 10:33.8 | 至于他卖错了没有：比起有没有卖在最高点，更值得学的，是每一个决定在做出的那一刻，是否算得清、讲得通。 | 本片观点 |
| 10:42.6 | 伟大的企业，值得长期陪伴；但没有任何一只股票，值得不计价格、不计仓位地拥有。 | 全片主题 |
| 10:49.7 | 如今，他走了。他大举买下的苹果，截至2026年9月底，仍是伯克希尔的第一大持仓。 | 伯克希尔公告 2026-12-01；13F 2026-09-30：苹果 227,917,808 股，$75.9B，占 25.0%，第一大 |
| 10:57.8 | 下期：日本五大商社——巴菲特为什么在东京下注？（下期预告） | 2020 年致股东信：伯克希尔投资日本五家大型商社 |

## 7. 素材与授权

**图片（Wikimedia Commons 等，公有领域或知识共享授权；画面中另有小字署名）**

- `apple_5th` — [Apple Store - Fifth Avenue (7181848534).jpg](https://commons.wikimedia.org/wiki/File%3AApple_Store_-_Fifth_Avenue_%287181848534%29.jpg) · 作者：Jorge Láscar from Australia · 授权：CC BY 2.0
- `apple_5th_2006` — [Apple Store Fifth Avenue New York NY-2006-05-20.jpg](https://commons.wikimedia.org/wiki/File%3AApple_Store_Fifth_Avenue_New_York_NY-2006-05-20.jpg) · 作者：https://www.flickr.com/people/brianoberkirch/ · 授权：CC BY-SA 2.0
- `apple_5th_displays` — [Apple Fifth Avenue store displays.jpg](https://commons.wikimedia.org/wiki/File%3AApple_Fifth_Avenue_store_displays.jpg) · 作者：Anders Carlsson · 授权：CC BY 2.0
- `apple_campus2_2016` — [Apple Campus 2 1 2016-09-19.jpg](https://commons.wikimedia.org/wiki/File%3AApple_Campus_2_1_2016-09-19.jpg) · 作者：FASTILY · 授权：CC BY-SA 4.0
- `apple_logo` — [Apple logo black.svg](https://commons.wikimedia.org/wiki/File:Apple_logo_black.svg) · 作者：Apple Inc. · 授权：Public domain（商标归 Apple Inc. 所有）
- `apple_park_aerial` — [Apple Park aerial view, June 2024.jpg](https://commons.wikimedia.org/wiki/File%3AApple_Park_aerial_view%2C_June_2024.jpg) · 作者：Nils Huenerfuerst · 授权：CC0
- `apple_park_dusk` — [Apple Park dusk aerial.jpg](https://commons.wikimedia.org/wiki/File%3AApple_Park_dusk_aerial.jpg) · 作者：Dicklyon · 授权：CC BY-SA 4.0
- `best_buy` — [Best Buy Store (13919887146).jpg](https://commons.wikimedia.org/wiki/File%3ABest_Buy_Store_%2813919887146%29.jpg) · 作者：Mike Mozart from Funny YouTube, USA · 授权：CC BY 2.0
- `brk_meeting_2025` — [Berkshire Hathaway Annual Meeting 2025.jpg](https://commons.wikimedia.org/wiki/File%3ABerkshire_Hathaway_Annual_Meeting_2025.jpg) · 作者：Good-investing · 授权：CC0
- `buffett_2010` — [Warren Buffett Wall Street Money Never Sleeps Premiere, New York City, 2010 (55363166973)-corp.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett_Wall_Street_Money_Never_Sleeps_Premiere%2C_New_York_City%2C_2010_%2855363166973%29-corp.jpg) · 作者：Anthony Quintano · 授权：CC BY 4.0
- `buffett_2015` — [Warren Buffett at the 2015 SelectUSA Investment Summit.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett_at_the_2015_SelectUSA_Investment_Summit.jpg) · 作者：USA International Trade Administration · 授权：Public domain
- `buffett_ku` — [Warren Buffett KU Visit.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett_KU_Visit.jpg) · 作者：Mark Hirschey · 授权：CC BY-SA 2.0
- `buffett_osu` — [Warren Buffett with Fisher College of Business Student - 4395164676.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett_with_Fisher_College_of_Business_Student_-_4395164676.jpg) · 作者：Aaron Friedman · 授权：CC BY 2.0
- `buffett_osu2` — [Warren Buffett with Fisher College of Business Student - 4394391213.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett_with_Fisher_College_of_Business_Student_-_4394391213.jpg) · 作者：Aaron Friedman · 授权：CC BY 2.0
- `buffett_pitch` — [Warren Buffett! He caught a ceremonial first pitch tonight.jpg](https://commons.wikimedia.org/wiki/File%3AWarren_Buffett%21_He_caught_a_ceremonial_first_pitch_tonight.jpg) · 作者：Minda Haas Kuhlmann · 授权：CC BY 2.0
- `coke_bottles` — [Coca-Cola Bottles Alaska 2010.jpg](https://commons.wikimedia.org/wiki/File%3ACoca-Cola_Bottles_Alaska_2010.jpg) · 作者：Rowanswiki · 授权：CC0
- `cook_2017` — [Tim Cook (2017, cropped).jpg](https://commons.wikimedia.org/wiki/File%3ATim_Cook_%282017%2C_cropped%29.jpg) · 作者：Austin Community College · 授权：CC BY 2.0
- `dairy_queen` — [Dairy Queen - October 2023 - Sarah Stierch.jpg](https://commons.wikimedia.org/wiki/File%3ADairy_Queen_-_October_2023_-_Sarah_Stierch.jpg) · 作者：Missvain · 授权：CC BY 4.0
- `duan_buffett_2007` — [巴菲特与段永平，2007-05-09 纽约午餐](https://finance.ifeng.com/people/200705/0523_188_122564.shtml) · 作者：— · 授权：新闻图片
- `duan_portrait` — [段永平](https://news.qq.com/rain/a/20250401A09Y5300) · 作者：— · 授权：新闻图片
- `flip_moto` — [Motorola flip phone, closed.jpg](https://commons.wikimedia.org/wiki/File%3AMotorola_flip_phone%2C_closed.jpg) · 作者：Jud McCranie · 授权：CC BY-SA 4.0
- `glide` — [Glide Memorial.jpg](https://commons.wikimedia.org/wiki/File%3AGlide_Memorial.jpg) · 作者：Rob Thomas · 授权：CC BY-SA 4.0
- `ibm_chq` — [IBM CHQ - Oct 2014.jpg](https://commons.wikimedia.org/wiki/File%3AIBM_CHQ_-_Oct_2014.jpg) · 作者：Treesmittenex · 授权：CC BY-SA 4.0
- `iphone11` — [IPhone 11.jpeg](https://commons.wikimedia.org/wiki/File%3AIPhone_11.jpeg) · 作者：Rberchie · 授权：CC BY-SA 4.0
- `iphone7` — [Apple iPhone 7 in Apple leather case.jpg](https://commons.wikimedia.org/wiki/File%3AApple_iPhone_7_in_Apple_leather_case.jpg) · 作者：Jiří Sedláček · 授权：CC BY-SA 4.0
- `jobs_2010` — [Steve Jobs Headshot 2010-CROP (cropped 2).jpg](https://commons.wikimedia.org/wiki/File%3ASteve_Jobs_Headshot_2010-CROP_%28cropped_2%29.jpg) · 作者：Matthew Yohe (talk) · 授权：CC BY-SA 3.0
- `kiewit` — [Kiewit Plaza Omaha.jpg](https://commons.wikimedia.org/wiki/File%3AKiewit_Plaza_Omaha.jpg) · 作者：JonClee86 · 授权：CC BY-SA 3.0
- `nfm_kc` — [Nebraska Furniture Mart (KC).jpg](https://commons.wikimedia.org/wiki/File%3ANebraska_Furniture_Mart_%28KC%29.jpg) · 作者：Lectrician2 · 授权：CC BY-SA 4.0
- `omaha_2026` — [Omaha Skyline viewed from Harrah's, August 2026.jpg](https://commons.wikimedia.org/wiki/File%3AOmaha_Skyline_viewed_from_Harrah%27s%2C_August_2026.jpg) · 作者：Hurstbergn · 授权：CC0
- `omaha_river` — [City of Omaha, Nebraska Skyline on the Missouri River (30899969517) (cropped).jpg](https://commons.wikimedia.org/wiki/File%3ACity_of_Omaha%2C_Nebraska_Skyline_on_the_Missouri_River_%2830899969517%29_%28cropped%29.jpg) · 作者：Tony Webster from Minneapolis, Minnesota, United States · 授权：CC BY 2.0
- `oppo_vivo` — [Dabri Oppo-Vivo shop.jpg](https://commons.wikimedia.org/wiki/File%3ADabri_Oppo-Vivo_shop.jpg) · 作者：VartamanVarta · 授权：CC BY 4.0
- `smith_wollensky` — [Smith & Wollensky steakhouse (Manhattan, New York) 001.jpg](https://commons.wikimedia.org/wiki/File%3ASmith_%26_Wollensky_steakhouse_%28Manhattan%2C_New_York%29_001.jpg) · 作者：Leonard J. DeFrancisci · 授权：CC BY-SA 3.0
- `treasury` — [U.S. Treasury Building and Albert Gallatin Statue.jpg](https://commons.wikimedia.org/wiki/File%3AU.S._Treasury_Building_and_Albert_Gallatin_Statue.jpg) · 作者：Sealy j · 授权：CC BY-SA 4.0
- `v_cars_night` — [Cars driving at night.webm](https://commons.wikimedia.org/wiki/File%3ACars_driving_at_night.webm) · 作者：https://www.youtube.com/user/Editor · 授权：CC BY 3.0
- `v_dq_sign` — [Rotating Dairy Queen sign.webm](https://commons.wikimedia.org/wiki/File%3ARotating_Dairy_Queen_sign.webm) · 作者：[1] · 授权：CC BY 2.0
- `v_dundee_drone` — [Nebraska OMAHA, Memorial Park, Dundee ~AERIAL DRONE 4K Video.webm](https://commons.wikimedia.org/wiki/File%3ANebraska_OMAHA%2C_Memorial_Park%2C_Dundee_~AERIAL_DRONE_4K_Video.webm) · 作者：Everything SP · 授权：CC BY 3.0
- `v_omaha_drone` — [Flying over Omaha, NE, USA - HD Photography Drone.webm](https://commons.wikimedia.org/wiki/File%3AFlying_over_Omaha%2C_NE%2C_USA_-_HD_Photography_Drone.webm) · 作者：OmahaTom · 授权：CC BY 3.0
- `v_tokyo` — [Marunouchi,Tokyo shoot by iPhone 5s.webm](https://commons.wikimedia.org/wiki/File%3AMarunouchi%2CTokyo_shoot_by_iPhone_5s.webm) · 作者：Kentaro · 授权：CC BY 3.0

**视频片段（Internet Archive 公开存档，按时间段截取，无原声；版权归原权利人）**

- `x_park_top` — Apple WWDC24 Keynote（Apple, 2024）（https://archive.org/details/wwdc24，原片 78s 起 12s）
- `x_cook_roof` — Apple WWDC24 Keynote（Apple, 2024）（https://archive.org/details/wwdc24，原片 98s 起 14s）
- `x_park_green` — Apple WWDC24 Keynote（Apple, 2024）（https://archive.org/details/wwdc24，原片 858s 起 10s）
- `x_iphones_wall` — Apple WWDC24 Keynote（Apple, 2024）（https://archive.org/details/wwdc24，原片 898s 起 10s）
- `x_iphone_hand` — Apple WWDC24 Keynote（Apple, 2024）（https://archive.org/details/wwdc24，原片 938s 起 10s）
- `x_park_ring1` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 432s 起 14s）
- `x_park_ring2` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 612s 起 16s）
- `x_park_ring3` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 703s 起 18s）
- `x_park_ring4` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 958s 起 12s）
- `x_park_theater` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 733s 起 10s）
- `x_jobs_council` — The Genius Design of Apple Park（Polyphonic / Nebula, 2023）（https://archive.org/details/youtube-VbeM8Lf7s5A，原片 148s 起 18s）
- `x_bwb_cherrycoke` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 166s 起 7s）
- `x_bwb_cokestore` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 190s 起 6s）
- `x_bwb_ko_shelf` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 162.8s 起 3.6s）
- `x_bwb_ko_bottle` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 171.2s 起 2.1s）
- `x_bwb_ko_fountain` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 187.85s 起 5.4s）
- `x_bwb_walk` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 184s 起 6s）
- `x_bwb_desk` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 262s 起 12s）
- `x_bwb_office` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 310s 起 12s）
- `x_bwb_meeting` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 346s 起 30s）
- `x_bwb_arena` — Becoming Warren Buffett（HBO, 2017）片段（https://archive.org/details/youtube-pKWN0YFf_14，原片 424s 起 6s）
- `x_bwbi_a` — Becoming Warren Buffett 访谈（HBO, 2017）（https://archive.org/details/youtube-cd-w9H0G6nQ，原片 598s 起 20s）
- `x_bwbi_b` — Becoming Warren Buffett 访谈（HBO, 2017）（https://archive.org/details/youtube-cd-w9H0G6nQ，原片 1618s 起 20s）
- `x_bwbi_c` — Becoming Warren Buffett 访谈（HBO, 2017）（https://archive.org/details/youtube-cd-w9H0G6nQ，原片 2338s 起 20s）
- `x_i6s_store` — iPhone 6S Launch & Unboxing（Gear Live, 2015）（https://archive.org/details/IPhone6SLaunchUnboxing4k，原片 110s 起 36s）
- `x_i6s_unbox` — iPhone 6S Launch & Unboxing（Gear Live, 2015）（https://archive.org/details/IPhone6SLaunchUnboxing4k，原片 168s 起 32s）
- `x_jobs07_stage` — Macworld 2007 Keynote（Apple, 2007；4K AI 修复版）（https://archive.org/details/macworld-san-francisco-2007-keynote-address-steve-jobs-introduces-i-phone-4-k-ai-upscale，原片 1398s 起 14s）
- `x_jobs07_wave` — Macworld 2007 Keynote（Apple, 2007；4K AI 修复版）（https://archive.org/details/macworld-san-francisco-2007-keynote-address-steve-jobs-introduces-i-phone-4-k-ai-upscale，原片 2196s 起 10s）
- `x_jobs07_hand` — Macworld 2007 Keynote（Apple, 2007；4K AI 修复版）（https://archive.org/details/macworld-san-francisco-2007-keynote-address-steve-jobs-introduces-i-phone-4-k-ai-upscale，原片 1518s 起 10s）
- 奥马哈街区、邓迪街区航拍与冰雪皇后门店视频：Wikimedia Commons（授权见上）。
- 回顾 · 可口可乐：第五章引用本系列《38 年一股未卖——巴菲特与可口可乐》的画面与数字。

**旁白**

- 豆包语音合成（刘飞音色）。整篇一次合成、一条录完（`src/tts_take.py`），另逐句合成参考音频只用于对齐；拉平音高漂移、逐句子序列 DTW 在停顿正中切句（`src/voice_build.py`），`src/pitch_level.py` 找平各章音高与响度，`src/voice_check.py` 自检（各章音高中位数最大相差 0.80 个半音，要求 < 1.5），离线中文识别逐句回听（`src/check_vo.py`）。旁白为本片中文讲述，**未模仿巴菲特、段永平或任何真实人物的声音**。第一版的 Gemini TTS 旁白与 Lyria 配乐均已不再使用。

**配乐**（`src/score_cues.py`）

- 授权音乐按旁白剪辑、卡点；先做了开场约 90 秒的小样（配旁白）发给用户确认方向。曲目全部出自 **Kevin MacLeod（incompetech.com），授权 CC BY 4.0**（可商用，需署名；片尾已署名）：《Five Armies》、《Clean Soul》、《Decisions》、《Deliberate Thought》、《Floating Cities》、《Heroic Age》、《Eternal Hope》、《Movement Proposition》、《Plans in Motion》、《Shiny Tech》、《Unanswered Questions》。
- 能量曲线：开场心跳式加压，“巴菲特去世”处抽空只留铺底 → “假如一股不卖”重拍 → 片名全奏 → 第一章从怀旧到科技感、“苹果成了第一大持仓”落地 → 第二章生意逻辑分三级抬升 → 第三章英雄式推进、减持段落转入紧张、“合计 2320 亿”重拍 → 第四章沉思、“卖错了吗”转入悬疑 → 第五章“这十年”重拍后转为希望、“如今，他走了”与下期预告退成铺底 → 片尾 logo 与片名首尾呼应。同一首曲子的同一段不重复使用；引语卡下只留铺底；旁白时配乐闪避，说话时旁白比配乐高约 11 LU，只有大重拍短暂放开。
- 自检：`docs/配乐能量曲线.png`（2 秒窗口能量，红线为卡点）；母带 −14 LUFS、峰值 −1 dBFS（`src/audio_mix.py`）。平直段检查（连续 20 秒起伏 < 2 dB）只有 2:37–2:58 一处：冰雪皇后、家具城两张引语卡接连出现，按规则只留铺底，属刻意压低；其余段落都有起伏。

**配乐分段表**

| 时间线 | 曲目 | 曲中段落 | 变速 |
|---|---|---|---|
| 0:00.2–0:07.6 | Movement Proposition | 1.1–8.5 s | +0.0% |
| 0:07.3–0:15.4 | Clean Soul | 0.5–8.6 s | +0.0% |
| 0:14.7–0:33.1 | Movement Proposition | 97.5–115.8 s | +0.0% |
| 0:33.5–0:40.4 | Movement Proposition | 116.2–123.1 s | +0.0% |
| 0:41.1–0:46.0 | Five Armies | 14.2–19.1 s | +0.0% |
| 0:45.3–1:11.7 | Floating Cities | 2.2–28.6 s | +0.0% |
| 1:10.7–1:36.2 | Floating Cities | 27.6–53.2 s | +0.0% |
| 1:35.0–1:58.0 | Floating Cities | 52.0–75.0 s | +0.0% |
| 1:57.8–2:16.1 | Shiny Tech | 5.7–23.9 s | +0.0% |
| 2:15.1–2:26.2 | Shiny Tech | 22.9–34.1 s | +0.0% |
| 2:25.2–2:37.2 | Shiny Tech | 33.1–45.0 s | +0.0% |
| 2:36.2–3:01.5 | Shiny Tech | 44.0–69.3 s | +0.0% |
| 3:00.3–3:19.5 | Shiny Tech | 68.1–87.3 s | +0.0% |
| 3:19.9–3:48.4 | Shiny Tech | 125.2–153.7 s | +0.0% |
| 3:48.1–4:25.6 | Plans in Motion | 1.8–39.3 s | +0.0% |
| 4:25.2–5:19.0 | Plans in Motion | 38.9–92.7 s | +0.0% |
| 5:18.6–5:37.3 | Plans in Motion | 92.3–111.0 s | +0.0% |
| 5:37.0–6:02.7 | Heroic Age | 4.0–29.7 s | +0.0% |
| 6:02.6–6:27.9 | Decisions | 2.0–27.3 s | +0.0% |
| 6:27.7–6:42.1 | Heroic Age | 37.7–52.1 s | +0.0% |
| 6:42.5–7:11.6 | Heroic Age | 52.5–81.6 s | +0.0% |
| 7:11.3–8:24.1 | Deliberate Thought | 1.0–73.8 s | +0.0% |
| 8:24.1–9:10.4 | Unanswered Questions | 43.6–89.8 s | +0.0% |
| 9:10.1–10:19.1 | Eternal Hope | 13.2–82.3 s | +0.0% |
| 10:19.5–10:49.9 | Eternal Hope | 82.7–113.0 s | +0.0% |
| 10:49.5–10:58.1 | Eternal Hope | 112.6–121.2 s | +0.0% |
| 10:57.4–11:02.8 | Eternal Hope | 120.5–125.9 s | +0.0% |
| 11:03.2–11:09.5 | Five Armies | 27.0–33.3 s | +0.0% |

**卡点表（重拍与画面切换、数字出现同帧）**

| 时间 | 落点 |
|---|---|
| 0:01.0 | 开场动机起势（“创下历史新高”） |
| 0:33.5 | “假如一股不卖” |
| 0:41.1 | 片名 |
| 0:45.3 | 第一章章节卡 |
| 1:58.1 | “五年后，伯克希尔第一次买入苹果” |
| 3:19.9 | “苹果，成了伯克希尔第一大持仓” |
| 3:48.1 | 第二章章节卡 |
| 5:37.0 | 第三章章节卡 |
| 6:42.5 | “合计约 2320 亿”（总账落地） |
| 7:11.3 | 第四章章节卡 |
| 8:25.7 | “卖错了吗？”揭晓卖出之后的价格 |
| 10:19.5 | “这十年，留下了四条朴素的道理” |
| 11:03.2 | 片尾 logo |

**成片**

- 竖版 1080×1920 与横版 1920×1080 两条，同一条旁白、配乐与时间线；横版原生 1920×1080 单独渲染（`ORIENT=h`），逐镜头摆位（画面左栏、文字与图表右栏或居中，宽幅图表按横版坐标重画），不是从竖版裁切。交付前跑全片版式审查 `src/audit.py`（横竖两版，报告见 `work/audit_v/report.txt`、`work/audit_h/report.txt`）。
- 数据图表、环形图、持仓曲线、四条道理清单：本项目代码原创渲染。品牌角标全程使用 `brand.Hud`；片尾 logo 为 `brand/logo_baman.png`。
- 本片不构成投资建议。
