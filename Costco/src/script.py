"""《一块五的热狗——芒格为什么最爱 Costco》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。

2026-12-26 横版重做：旁白文字与第一季定稿一字不差（用户：“旁白脚本可以保持不变”），只是整篇重录、预告两句并入 LINES（p1、p2）。

每条旁白标注出处（src），口径见 research/核实笔记.md。参考了用户提供的两版脚本：V1 的叙事节奏与可读性、V2 的财务口径与思辨，
凡两版中无法核实或口径有误的说法，一律按核实笔记更正或删去（核实笔记末尾“参考脚本勘误”）。
大师原话：有公开原声的，播放真实原声（原速、不改词、不拼接，经语音识别逐句核对），屏幕同时给出英文原话 + 中文翻译 + 出处；
没有原声可合规取得的（2011、2024 伯克希尔股东大会），只做屏幕引语卡。
旁白只用豆包刘飞音色，不用 AI 模仿任何真实人物的声音。
"""

import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cnnum import to_reading

TITLE = ('一块五的热狗', '芒格为什么最爱 Costco')
TITLE_EN = 'THE $1.50 HOT DOG'
SEASON = ''
CHAPTERS = [
    ('hook', None, None),
    ('ch1', '一块五的热狗', 'THE $1.50 HOT DOG'),
    ('ch2', '飞机库里的师徒', 'BORN IN A HANGAR'),
    ('ch3', '省下的钱归谁', 'SCALE ECONOMIES SHARED'),
    ('ch4', '利润从哪里来', 'WHERE THE PROFIT COMES FROM'),
    ('ch5', '谁在 Costco 买东西', 'WHO SHOPS AT COSTCO'),
    ('ch6', '买、买、买', 'BUY, BUY, BUY'),
    ('ch7', '好公司与好价格', 'GREAT BUSINESS, FAIR PRICE'),
]

FY = 'Costco 2026 财年 10-K（截至 2026-08-30）'

# 每条：(id, 章节, 字幕文本, 朗读文本或 None, 情绪提示, 出处)
LINES = [
    # ---------------------------------------------------------------- 开场
    ('h1', 'hook', '2011 年伯克希尔股东大会上，巴菲特讲过一个笑话：假如他和芒格的飞机被劫持了，劫匪答应，临死前每人可以提一个愿望。',
     '二零一一年伯克希尔股东大会上，巴菲特讲过一个笑话：假如他和芒格的飞机被劫持了，劫匪答应，临死前每人可以提一个愿望。',
     '', '2011-04-30 伯克希尔股东大会下午场（CNBC Warren Buffett Archive 逐字稿；UMD David Kass 2011 年会笔记）'),
    ('h2', 'hook', '芒格说：我想再讲一遍我那篇演讲，讲 Costco 有多好，还要配上插图。劫匪又问巴菲特。巴菲特说：那就先毙了我吧。',
     None, '', '同上：“I would like to give once more my speech on the virtues of Costco, with illustrations.” … “Shoot me first.”'),
    ('h3', 'hook', '芒格从 1997 年起担任 Costco 的董事，一直到 2023 年去世。',
     '芒格从一九九七年起担任 Costco 的董事，一直到二零二三年去世。',
     '', 'Barchart、Morningstar、《Acquired》2023 访谈报道（1997 年 1 月任董事）；伯克希尔 2023 年信（2023-11-28 去世）'),
    ('h4', 'hook', '上一期的喜诗糖果，靠的是顾客愿意多付钱。Costco 走的却是相反的路：它刻意少赚顾客的钱，2026 财年，商品毛利率只有 11.09%。',
     '上一期的喜诗糖果，靠的是顾客愿意多付钱。Costco 走的却是相反的路：它刻意少赚顾客的钱，二零二六财年，商品毛利率只有百分之十一点零九。',
     '', FY + '：gross margin percentage 11.09%'),
    ('h5', 'hook', '可就在这一年，它赚了 92 亿美元净利润。少赚，为什么反而赚得多？一家芒格眼里近乎完美的公司，又为什么不一定是一笔好投资？',
     '可就在这一年，它赚了九十二亿美元净利润。少赚，为什么反而赚得多？一家芒格眼里近乎完美的公司，又为什么不一定是一笔好投资？',
     '', FY + '：net income $9,226M（Costco 2026-09-24 财报公告）'),

    # ---------------------------------------------------------------- 第一章：一块五的热狗
    ('c1a', 'ch1', '先看 Costco 美食区的招牌：一根热狗，加一杯可以续杯的汽水，1.5 美元。这个价，从 1985 年到今天，没变过。',
     '先看 Costco 美食区的招牌：一根热狗，加一杯可以续杯的汽水，一块五美元。这个价，从一九八五年到今天，没变过。',
     '', 'NPR 2024-06-03；Fox Business（“kept $1.50 price tag since 1985”）；Motley Fool（维基百科记为 1984 年推出，起始年有两说）'),
    ('c1b', 'ch1', '这四十年里，美国的物价，大约涨到了原来的三倍。',
     None, '', 'BLS CPI-U：1985 年年均 107.6；2025 年 12 月 326.0'),
    ('c1c', 'ch1', '2018 年，时任 CEO 耶利内克回忆：他曾去找创始人辛内格尔，说一块五卖下去要亏钱。辛内格尔回答：你要是敢给热狗涨价，我就宰了你。自己想办法。',
     '二零一八年，时任 CEO 耶利内克回忆：他曾去找创始人辛内格尔，说一块五卖下去要亏钱。辛内格尔回答：你要是敢给热狗涨价，我就宰了你。自己想办法。',
     '', 'Craig Jelinek 2018 年演讲（Yahoo/AOL、MediaPost、Snopes 转述）：“If you raise the effing hot dog, I will kill you. Figure it out.”'),
    ('c1d', 'ch1', '办法，是从源头省钱：原来的供应商涨价，Costco 干脆自己建厂做热狗。',
     None, '', 'Chowhound、Food Republic、247wallst：2008–2009 年前后 Hebrew National 涨价，Costco 改为自建工厂生产（先加州，后芝加哥一带）'),
    ('c1e', 'ch1', '4.99 美元的烤鸡也一样。为了守住这个价，Costco 在内布拉斯加州牵头建起饲料厂、孵化场和加工厂，投资超过 4.5 亿美元。',
     '四块九毛九美元的烤鸡也一样。为了守住这个价，Costco 在内布拉斯加州牵头建起饲料厂、孵化场和加工厂，投资超过四点五亿美元。',
     '', 'NPR 2018-10-22（守住 $4.99）；弗里蒙特市长：“over $450 million has been invested in the feed mill, the hatchery and the processing plant”；2019-09 投产（WATTPoultry、Supermarket News）'),
    ('c1f', 'ch1', '这不等于 Costco 什么都不涨价，热狗和烤鸡也未必一直在亏钱。它们更像两只价格的锚：顾客记得住、随时能比，一看就知道，这里没有趁机涨价。',
     None, '', '本片解读'),
    ('c1g', 'ch1', '成本涨了，先逼自己把成本降下来，而不是先找顾客要钱。这个习惯，是从哪来的？',
     None, '', '本片解读'),

    # ---------------------------------------------------------------- 第二章：飞机库里的师徒
    ('c2a', 'ch2', '答案在加州圣地亚哥。1954 年，索尔·普莱斯在这里开了一家折扣店，叫 FedMart，起初只对政府雇员开放，会费两美元。',
     '答案在加州圣地亚哥。一九五四年，索尔普莱斯在这里开了一家折扣店，叫 FedMart，起初只对政府雇员开放，会费两美元。',
     '', '维基百科 FedMart；Rational Walk《The Story of FedMart》；Supermarket News 2012 名人堂'),
    ('c2b', 'ch2', '一个十几岁的年轻人来这里打工，从卸床垫干起。他叫吉姆·辛内格尔，在普莱斯手下，学会了做零售。',
     '一个十几岁的年轻人来这里打工，从卸床垫干起。他叫吉姆辛内格尔，在普莱斯手下，学会了做零售。',
     '', 'ABC《20/20》2005：“began in the warehouse business by loading mattresses”；维基/Fox Business：“started … by working for Sol Price at FedMart”'),
    ('c2c', 'ch2', '1970 年代中期，德国商人雨果·曼买下 FedMart，普莱斯被挤出了自己创办的公司。',
     '一九七零年代中期，德国商人雨果曼买下 FedMart，普莱斯被挤出了自己创办的公司。',
     '', 'CBS 8 1982-04-29 报道（“$25 million buyout”）；encyclopedia.com：“lost leadership of the company in 1976”'),
    ('c2d', 'ch2', '1976 年，他在圣地亚哥一座旧飞机库里，开出了第一家 Price Club：不装修，品种少，整箱卖，只对交了会费的会员开放。',
     '一九七六年，他在圣地亚哥一座旧飞机库里，开出了第一家 Price Club：不装修，品种少，整箱卖，只对交了会费的会员开放。',
     '', 'San Diego Jewish World（“an old airplane hanger once occupied by Howard Hughes”）；Supermarket News（“a former aircraft hangar”）；维基 Price Club（1976-07-12）'),
    ('c2e', 'ch2', '1982 年，FedMart 关门清仓。当地电视台报道说，就在马路对面，普莱斯的新店，生意正旺。',
     '一九八二年，FedMart 关门清仓。当地电视台报道说，就在马路对面，普莱斯的新店，生意正旺。',
     '', 'CBS 8（KFMB News 8）1982-04-29：“across the street here in San Diego, stores opened by FedMart’s own founder are quietly booming”'),
    ('c2f', 'ch2', '1983 年，辛内格尔和西雅图律师杰夫·布罗特曼，开出了第一家 Costco。他们后来说，就是照着 Price Club 复制的。',
     '一九八三年，辛内格尔和西雅图律师杰夫布罗特曼，开出了第一家 Costco。他们后来说，就是照着 Price Club 复制的。',
     '', '维基 Costco（1983-09-15 西雅图；两人对 CNN 说计划“clone Price Club”）'),
    ('c2g', 'ch2', '同一年，沃尔玛创始人山姆·沃尔顿，也开出了第一家山姆会员店。他在自传里承认：从普莱斯那里“借”来的点子，比从任何人那里都多。',
     '同一年，沃尔玛创始人山姆沃尔顿，也开出了第一家山姆会员店。他在自传里承认：从普莱斯那里借来的点子，比从任何人那里都多。',
     '', 'Sam Walton《Made in America》：“I guess I’ve stolen—I actually prefer the word ‘borrowed’—as many ideas from Sol Price as from anybody else in the business.”'),
    ('c2h', 'ch2', '1993 年，Costco 和 Price Club 合并。徒弟和师傅，又走到了一起。',
     '一九九三年，Costco 和 Price Club 合并。徒弟和师傅，又走到了一起。', '', '维基 Costco；encyclopedia.com（PriceCostco，1993）'),
    ('c2i', 'ch2', '会员卡、大仓库、整箱卖，这些都容易学。最难学的，是另一件事：生意做大了，省下来的钱，归谁？',
     None, '', '本片解读'),

    # ---------------------------------------------------------------- 第三章：省下的钱归谁
    ('c3a', 'ch3', '先看 Costco 怎么省钱。一家普通超市，大约有三万种商品；一家 Costco，只卖四千种左右。',
     None, '', 'Costco 官网公司介绍：“about 4,000 SKUs … compared to the 30,000 found at most supermarkets”'),
    ('c3b', 'ch3', '品种少了，每一种就卖得多。同一款商品的订单越大，进价就压得越低，运输、上架也越省事。',
     None, '', '本片解读'),
    ('c3c', 'ch3', '2022 年，芒格在《每日期刊》的股东会上，这样说 Costco：',
     '二零二二年，芒格在每日期刊的股东会上，这样说 Costco：', '', '2022-02-16 Daily Journal 年度股东会（原声见 SOTS titan）'),
    ('c3d', 'ch3', '省下来的钱，怎么用？据多家媒体报道，Costco 一直给自己定着加价的上限：名牌商品，在进价上最多加 14%；自有品牌科克兰，最多 15%。',
     '省下来的钱，怎么用？据多家媒体报道，Costco 一直给自己定着加价的上限：名牌商品，在进价上最多加百分之十四；自有品牌科克兰，最多百分之十五。',
     '', 'Supermarket News、Mashed、Moneywise、RetailWire（转述《华尔街日报》）；Costco 无正式披露'),
    ('c3e', 'ch3', '注意，加价率不是毛利率：进价 100 美元，加价 14%，卖 114 美元，毛利率约 12.3%。2026 财年，Costco 实际的商品毛利率，是 11.09%。',
     '注意，加价率不是毛利率：进价一百美元，加价百分之十四，卖一百一十四美元，毛利率约百分之十二点三。二零二六财年，Costco 实际的商品毛利率，是百分之十一点零九。',
     '', '14 ÷ 114 = 12.28%；' + FY),
    ('c3f', 'ch3', '芒格讲过一个反面的例子。伯克希尔早年有家纺织厂，有人来推销新织布机，效率能翻一倍。巴菲特却希望它不灵：在一门大宗商品生意里，机器省下的成本，最后都归了买布的人。',
     None, '', '芒格 1994 年南加大演讲《A Lesson on Elementary, Worldly Wisdom》：“…would all go to the benefit of the buyers of the textiles.”'),
    ('c3g', 'ch3', '纺织厂，是被竞争逼着把好处让出去；Costco 是自己主动让：进价降了，售价马上跟着降。',
     None, '', '本片解读'),
    ('c3h', 'ch3', '投资人尼克·斯利普，给这种做法起了个名字，叫“规模经济共享”：规模越大，成本越低；把省下的钱让给顾客，顾客越多，规模又越大。',
     '投资人尼克斯利普，给这种做法起了个名字，叫“规模经济共享”：规模越大，成本越低；把省下的钱让给顾客，顾客越多，规模又越大。',
     '', 'Nomad Investment Partnership 致合伙人信（“scale efficiencies / economies shared”，以 Costco 为例）'),
    ('c3i', 'ch3', '这要放弃眼前的钱，换长远的生意。2005 年，辛内格尔在电视采访里说：',
     '这要放弃眼前的钱，换长远的生意。二零零五年，辛内格尔在电视采访里说：', '', 'ABC《20/20》2005（原声见 SOTS sinegal）'),

    # ---------------------------------------------------------------- 第四章：利润从哪里来
    ('c4a', 'ch4', '东西卖得这么便宜，Costco 是不是全靠会员费赚钱？用它 2026 财年的年报，算一笔账。',
     '东西卖得这么便宜，Costco 是不是全靠会员费赚钱？用它二零二六财年的年报，算一笔账。', '', FY),
    ('c4b', 'ch4', '这一年，Costco 卖货收入 2972 亿美元，毛利 330 亿；扣掉 272 亿的销售和管理费用，还剩下 58 亿左右。',
     '这一年，Costco 卖货收入两千九百七十二亿美元，毛利三百三十亿；扣掉两百七十二亿的销售和管理费用，还剩下五十八亿左右。',
     '', FY + '：net sales $297,247M；merchandise gross margin $32,968M；SG&A $27,190M'),
    ('c4c', 'ch4', '再加上 59 亿美元会员费，营业利润大约 117 亿；交完税，净利润 92 亿。',
     '再加上五十九亿美元会员费，营业利润大约一百一十七亿；交完税，净利润九十二亿。',
     '', FY + '：membership fees $5,907M；operating income ≈ $11.7B；net income $9,226M'),
    ('c4d', 'ch4', '所以，卖货本身并不亏：毛利付完整个公司的开销，还有结余。会员费是在这之上，又加的一层，大约占营业利润的一半。',
     None, '', '5,907 ÷ 11,685 ≈ 50.6%（本片计算）'),
    ('c4e', 'ch4', '会员费能不能年年收上来，才是关键。2026 财年，Costco 有 8410 万付费会员；美国和加拿大的续费率是 92.3%，全球是 89.8%。',
     '会员费能不能年年收上来，才是关键。二零二六财年，Costco 有八千四百一十万付费会员；美国和加拿大的续费率是百分之九十二点三，全球是百分之八十九点八。',
     '', FY + '：paid members 84.1M；renewal rate 92.3% (US & Canada), 89.8% (worldwide)'),
    ('c4f', 'ch4', '在美国，普通会员卡一年 65 美元。十个会员里，九个愿意续费：大多数人算过账，留下来划算。',
     '在美国，普通会员卡一年六十五美元。十个会员里，九个愿意续费：大多数人算过账，留下来划算。',
     '', '2024-09-01 起 Gold Star $65（Axios、Doctor of Credit）；续费率见上（“划算”为本片解读）'),
    ('c4g', 'ch4', '还有一个细节。2026 财年末，Costco 的存货是 193 亿美元，欠供应商的货款是 226 亿。很多货，在付款之前就已经卖掉了。',
     '还有一个细节。二零二六财年末，Costco 的存货是一百九十三亿美元，欠供应商的货款是两百二十六亿。很多货，在付款之前就已经卖掉了。',
     '', FY + ' 资产负债表：merchandise inventories $19,324M；accounts payable $22,591M（stockanalysis、beancount.io 二手数据一致）'),
    ('c4h', 'ch4', '不过，这不等于做 Costco 不用花本钱：全球 939 家仓库的土地、房子和物流，都是实打实的重资产。',
     '不过，这不等于做 Costco 不用花本钱：全球九百三十九家仓库的土地、房子和物流，都是实打实的重资产。',
     '', FY + '：939 warehouses at August 30, 2026'),

    # ---------------------------------------------------------------- 第五章：谁在 Costco 买东西
    ('c5a', 'ch5', '有意思的是，Costco 卖的是低价，顾客却并不穷。YouGov 的调查显示，Costco 的顾客里，高收入家庭占 18%；山姆会员店，是 12%。',
     '有意思的是，Costco 卖的是低价，顾客却并不穷。YouGov 的调查显示，Costco 的顾客里，高收入家庭占百分之十八；山姆会员店，是百分之十二。',
     '', 'YouGov：“Costco customers are more likely to be higher-income households (18%), versus BJ’s Wholesale (15%) and Sam’s Club (12%)”'),
    ('c5b', 'ch5', '道理不难想。整箱买才便宜，可你得一次拿得出钱，家里有地方放，人口多，吃得完。这些条件，更多落在中高收入家庭身上。',
     None, '', '本片解读（参考脚本 V2 的观点）'),
    ('c5c', 'ch5', '这些家庭买得多、续得稳，又让 Costco 的采购量更大、价格更低。这套循环，靠的不是面子，是一笔算得清的账。',
     None, '', '本片解读'),
    ('c5d', 'ch5', '那么，同样是普莱斯的“徒弟”，Costco 和山姆会员店的护城河，到底差在哪？先看美国。两家的门店数差不多：Costco 647 家，山姆约 600 家；可 Costco 平均每家店一年卖出约 3.3 亿美元，山姆约 1.5 亿，相差一倍多。',
     '那么，同样是普莱斯的“徒弟”，Costco 和山姆会员店的护城河，到底差在哪？先看美国。两家的门店数差不多：Costco 六百四十七家，山姆约六百家；可 Costco 平均每家店一年卖出约三点三亿美元，山姆约一点五亿，相差一倍多。',
     '', 'Costco 2026 财年 10-K（美国 647 家；美国占净销售额 72.7%，× $297,247M ÷ 647 ≈ $3.3 亿，本片计算）；Walmart 2026 财年 10-K（Sam’s Club U.S. 601 家，净销售额 $93.0B，≈ $1.5 亿，本片计算）；MMCG 2026 研报（单店约 2.0 倍）。两家财年截止月不同'),
    ('c5e', 'ch5', '差距的一部分，在顾客。山姆背靠沃尔玛，顾客更偏中低收入：YouGov 的调查里，山姆顾客中低收入家庭占 28%，Costco 是 18%。在美国，那批买得多、续得稳的会员，更多留在了 Costco。',
     '差距的一部分，在顾客。山姆背靠沃尔玛，顾客更偏中低收入：YouGov 的调查里，山姆顾客中低收入家庭占百分之二十八，Costco 是百分之十八。在美国，那批买得多、续得稳的会员，更多留在了 Costco。',
     '', 'YouGov（Sam’s Club 与 BJ’s 低收入家庭各 28%，Costco 18%）；“更多留在了 Costco”为本片解读（呼应上文的高收入占比与单店销售）'),
    ('c5f', 'ch5', '到了中国，位置却反了过来。山姆 1996 年就在深圳开了第一家店，比 Costco 早了 23 年；如今已开到约 70 家，据报道付费会员超过 1070 万。Costco 2019 年才进上海，到今天只有 7 家店。',
     '到了中国，位置却反了过来。山姆一九九六年就在深圳开了第一家店，比 Costco 早了二十三年；如今已开到约七十家，据报道付费会员超过一千零七十万。Costco 二零一九年才进上海，到今天只有七家店。',
     '', '36kr、界面（山姆 1996 深圳首店）；每日经济新闻（2026-05 山姆 67 家）、赢商网等（2026 年约 70 家）；付费会员超 1070 万（多家媒体报道，沃尔玛未披露）；CNBC 2019-08-27；China Daily 2026-08（Costco 在华 7 家）'),
    ('c5g', 'ch5', '先到的山姆，在中国的大城市里成了一种生活方式。在小红书上，有人专门分享山姆里买什么、怎么吃；早在 2021 年，以“山姆”为关键词的笔记就超过了 22 万篇。这份名气，是一把锋利的矛，替山姆拉来了一批又一批新会员。',
     '先到的山姆，在中国的大城市里成了一种生活方式。在小红书上，有人专门分享山姆里买什么、怎么吃；早在二零二一年，以“山姆”为关键词的笔记就超过了二十二万篇。这份名气，是一把锋利的矛，替山姆拉来了一批又一批新会员。',
     '', '36kr（截至 2021-11，小红书“山姆”相关笔记 22 万+ 篇，以食品推荐为主）；“生活方式”“矛”为本片概括'),
    ('c5h', 'ch5', '可矛不是盾。名气能让人办下第一张卡；第二年还续不续，要看两件事：这里的东西，别处买不买得到；这里的价格，算下来值不值。冲着面子办的卡，一旦觉得不值，说不续就不续。',
     None, '', '本片解读（参考脚本 V1 第五章“拉新矛 / 留存盾”的思路）'),
    ('c5i', 'ch5', '这面盾，山姆已经被试过几次。2025 年 7 月，它下架了一批会员口碑很好的商品，又上了好丽友、卫龙这类随处能买到的零食。不少会员在网上质疑：买这些，还值得交会员费吗？争议商品很快在线上下架了。',
     None, '', '澎湃新闻 2025-07、36kr、财联社（山姆下架蛋黄酥、米布丁等口碑商品，上架好丽友派、卫龙魔芋等引发会员质疑；山姆客服称线上已下架争议商品）'),
    ('c5j', 'ch5', '第二个考验，是扩张。2025 年，山姆在中国新开了 10 家店，是入华以来最多的一年。店开得越快，品控越难。2026 年 6 月，市场监管总局就食品安全问题，约谈了沃尔玛中国。',
     '第二个考验，是扩张。二零二五年，山姆在中国新开了十家店，是入华以来最多的一年。店开得越快，品控越难。二零二六年六月，市场监管总局就食品安全问题，约谈了沃尔玛中国。',
     '', '钛媒体、赢商网（2025 年山姆在华新开 10 家，入华以来最多）；“店开得越快，品控越难”为本片解读；市场监管总局 2026-06-15 约谈沃尔玛（中国）投资有限公司（每日经济新闻等）'),
    ('c5k', 'ch5', '第三个考验，是对手。盒马曾对标山姆开会员店，到 2025 年 8 月全部关停：会员店的样子好学，里子难学。奥乐齐走的是另一条路：小店、低价，据报道九成左右是自有品牌，到 2026 年 10 月底，已在中国开出 131 家。山姆的爆品一旦有了平替，差异就会变薄。',
     '第三个考验，是对手。盒马曾对标山姆开会员店，到二零二五年八月全部关停：会员店的样子好学，里子难学。奥乐齐走的是另一条路：小店、低价，据报道九成左右是自有品牌，到二零二六年十月底，已在中国开出一百三十一家。山姆的爆品一旦有了平替，差异就会变薄。',
     '', '第一财经、新华网、澎湃（盒马X会员店 2025-08-31 全部关停）；奥乐齐官网 / 第一财经（截至 2026-10-30 在华 131 家）；赢商网、澎湃（自有品牌约九成，口径不一）；“里子难学”“差异变薄”为本片解读'),
    ('c5l', 'ch5', '回头再看 Costco。它在美国和加拿大的续费率是 92.3%，留住会员的不是面子，是一件件比得了价的商品。名气是拉新的矛，商品和价格，才是留存的盾。这一点，Costco 和山姆谁都绕不开。',
     '回头再看 Costco。它在美国和加拿大的续费率是百分之九十二点三，留住会员的不是面子，是一件件比得了价的商品。名气是拉新的矛，商品和价格，才是留存的盾。这一点，Costco 和山姆谁都绕不开。',
     '', 'Costco 2026 财年 10-K（renewal rate 92.3%, US & Canada）；其余为本片解读'),

    # ---------------------------------------------------------------- 第六章：买、买、买
    ('c6a', 'ch6', '回到芒格。1997 年，Costco 本来想请巴菲特当董事。巴菲特婉拒了，推荐了芒格。',
     '回到芒格。一九九七年，Costco 本来想请巴菲特当董事。巴菲特婉拒了，推荐了芒格。',
     '', 'Barchart、moomoo/Yahoo 引《Acquired》2023 访谈：“This seat was first offered to Warren Buffett in 1997, which he declined”'),
    ('c6b', 'ch6', '巴菲特对零售业一向谨慎。1995 年他写道：零售是门难做的生意，他见过太多零售商风光一阵，然后一头栽下去，常常一路栽到破产。',
     '巴菲特对零售业一向谨慎。一九九五年他写道：零售是门难做的生意，他见过太多零售商风光一阵，然后一头栽下去，常常一路栽到破产。',
     '', '1995 年致股东信：“Retailing is a tough business… and then suddenly nosedive, often all the way into bankruptcy.”'),
    ('c6c', 'ch6', '他自己就吃过亏：早年买下巴尔的摩的一家百货公司，三年后卖掉，只拿回了差不多当初的本钱。',
     None, '', '1989 年致股东信：“three years later I was lucky to sell the business for about what I had paid.”'),
    ('c6d', 'ch6', '芒格看到的，是另一面。2022 年，98 岁的芒格说：',
     '芒格看到的，是另一面。二零二二年，九十八岁的芒格说：', '', '2022-02-16 Daily Journal 年度股东会（原声见 SOTS culture）'),
    ('c6e', 'ch6', '伯克希尔持有 Costco 股票多年，2020 年第三季度，把 433 万股全部卖掉了。芒格自己的那份，一股没卖。',
     '伯克希尔持有 Costco 股票多年，二零二零年第三季度，把四百三十三万股全部卖掉了。芒格自己的那份，一股没卖。',
     '', '伯克希尔 2020 年 Q3 13F（4,333,363 股，Motley Fool、Yahoo Finance）；芒格 2022：“I’m never going to sell a share.”'),
    ('c6f', 'ch6', '2023 年 11 月，芒格去世。Costco 在公告里说：没有人比查理更爱 Costco。',
     '二零二三年十一月，芒格去世。Costco 在公告里说：没有人比查理更爱 Costco。',
     '', 'Costco 2023-11-29 公告，CEO Craig Jelinek：“No one loved Costco more than Charlie.”'),
    ('c6g', 'ch6', '半年后的伯克希尔股东大会上，巴菲特身边第一次没有了芒格。他说，这么多年，查理只有两次拍着桌子对他说“买、买、买”：一次是比亚迪，一次是 Costco。他说，他本该在 Costco 上更大胆一些。',
     None, '', '2024-05-04 伯克希尔股东大会（Steady Compounding 转写、CNBC 报道）：“Charlie twice pounded the table with me and just said… ‘Buy, buy, buy.’ … BYD was one of them, and Costco was the other… But I should have been more aggressive in Costco.”'),

    # ---------------------------------------------------------------- 第七章：好公司与好价格
    ('c7a', 'ch7', '不过，最爱 Costco 的芒格，也给追捧它的人泼过冷水。2022 年那次股东会上，有人问他：Costco 的估值已经创了历史新高，新投资者该怎么看？',
     '不过，最爱 Costco 的芒格，也给追捧它的人泼过冷水。二零二二年那次股东会上，有人问他：Costco 的估值已经创了历史新高，新投资者该怎么看？',
     '', '2022-02-16 Daily Journal 年度股东会（Becky Quick 代读提问：“Costco has never traded at a higher price to sales or price to earnings multiple”；原声见 SOTS price，一段播完）'),
    ('c7d', 'ch7', '好公司，不等于什么价格都值得买。2026 年秋天，Costco 的市盈率，在四十多倍到五十倍之间。',
     '好公司，不等于什么价格都值得买。二零二六年秋天，Costco 的市盈率，在四十多倍到五十倍之间。',
     '', 'GuruFocus（2026-08-29：47.6 倍）；fullratio（2026-11-02：约 50 倍）；Motley Fool 2026-08'),
    ('c7e', 'ch7', '所以，研究 Costco，要盯住三件事：低毛利、大采购、高续费的循环，有没有松动；新开的仓库和线上投入，回报好不好；今天的价格，有没有给你留出余地。',
     None, '', '本片解读'),
    ('c7f', 'ch7', '巴菲特在 2007 年的信里，把两种护城河并排写过：一种是强大的品牌，比如可口可乐；一种是成本最低，比如 Costco。',
     '巴菲特在二零零七年的信里，把两种护城河并排写过：一种是强大的品牌，比如可口可乐；一种是成本最低，比如 Costco。',
     '', '2007 年致股东信：“the low-cost producer (GEICO, Costco) or possessing a powerful world-wide brand (Coca-Cola, Gillette, American Express)”'),
    ('c7g', 'ch7', '一盒年年涨价的糖，一根四十年不涨价的热狗。路是相反的，靠的却是同一样东西：顾客愿意一次又一次地回来。',
     None, '', '本片解读'),
]

DROPPED = {}

# 原声（SOT）。全部原速、不改词、不拼接；入出点切在自然停顿，经本地语音识别（sherpa-onnx whisper）逐句核对。
DJ_SRC = '2022 年《每日期刊》（Daily Journal）年度股东会 · 2022-02-16'
SOT_SRC = 'CNBC Squawk Box · Becky Quick 专访巴菲特 · 2026-07-15'
ABC_SRC = 'ABC News《20/20》· Costco 与辛内格尔 · 2005'
SOTS = {
    'titan': dict(after='c3c', ch='ch3', **{'in': 100.9, 'out': 112.3}, span=0.15, who='munger', src='dj', srcname=DJ_SRC,
                  en='Costco’s gonna be an absolute titan on the internet, ’cause they got curated products that everybody trusts and huge purchasing power on a limited number of stocking units.',
                  ph=[('Costco’s gonna be an absolute titan on the internet,', 'Costco 会成为互联网上的一个巨头，'),
                      ('’cause they got curated products that everybody trusts', '因为它的商品都经过精挑细选，人人信得过，'),
                      ('and huge purchasing power on a limited number of stocking units.', '而且只在有限的几种商品上，集中了巨大的采购量。')]),
    'sinegal': dict(after='c3i', ch='ch3', **{'in': 453.3, 'out': 468.5}, span=0.08, who='sinegal', src='abc', srcname=ABC_SRC, ts='7:33',
                    en='Wall Street is in the business of making money between now and next Tuesday. We’re in the business of building an organization, an institution that we hope will be here 50 years from now. And paying good wages and keeping your people working with you is very good business.',
                    ph=[('Wall Street is in the business of making money between now and next Tuesday.', '华尔街的生意，是从现在到下周二之间赚到钱。'),
                        ('We’re in the business of building an organization, an institution that we hope will be here 50 years from now.', '我们的生意，是建立一个组织、一个机构，希望它五十年后还在。'),
                        ('And paying good wages and keeping your people working with you is very good business.', '付好工资，留住和你一起干的人，本身就是非常好的生意。')]),
    'culture': dict(after='c6d', ch='ch6', **{'in': 133.15, 'out': 150.6}, span=0.15, who='munger', src='dj', srcname=DJ_SRC,
                    en='I think it has a good culture and a good moral ethos and so. I wish everything else in America is working as well as Costco does. Think what a blessing that would be for us all.',
                    ph=[('I think it has a good culture and a good moral ethos and so.', '它有好的文化，也有好的道德风气。'),
                        ('I wish everything else in America is working as well as Costco does.', '我真希望，美国别的一切，都能像 Costco 运转得这么好。'),
                        ('Think what a blessing that would be for us all.', '想想看，那对我们所有人，会是多大的福气。')]),
    'price': dict(after='c7a', ch='ch7', **{'in': 14.2, 'out': 68.72}, span=0.08, who='munger', src='dj', srcname=DJ_SRC, cuts=[7.05, 16.5, 26.6, 35.25, 40.0, 48.45],
                  en='Well, that’s a very good question, and I’ve always believed that nothing was worth an infinite price. So even an admirable place like Costco could get to a price where you would say that’s too high. But I would argue that if I were investing money for some sovereign wealth fund or some pension fund and at 30, 40, 50 year time horizon, I would buy Costco at the current price. I think it’s that strong an enterprise and that admirable a place. Now, I’m not saying I would — I can’t bring myself with my habits to pay these big prices. But I never even think about selling a share of Costco just because it’s selling at a high price.',
                  ph=[('Well, that’s a very good question, and I’ve always believed that nothing was worth an infinite price.', '这个问题问得很好。我一向认为，没有什么东西，值得付无限高的价钱。'),
                      ('So even an admirable place like Costco could get to a price where you would say that’s too high.', '所以，即便是 Costco 这样令人钦佩的公司，价格也可能高到让你说：太贵了。'),
                      ('But I would argue that if I were investing money for some sovereign wealth fund or some pension fund', '但我会说，如果我是在替某个主权基金、或者某个养老基金投资，'),
                      ('and at 30, 40, 50 year time horizon, I would buy Costco at the current price.', '看三十年、四十年、五十年，我会在现在的价格买 Costco。'),
                      ('I think it’s that strong an enterprise and that admirable a place.', '我认为它就是这么强大、这么令人钦佩的一家企业。'),
                      ('Now, I’m not saying I would — I can’t bring myself with my habits to pay these big prices.', '我不是说我会——以我的习惯，我下不了手付这么高的价钱。'),
                      ('But I never even think about selling a share of Costco just because it’s selling at a high price.', '但我从来没想过，因为价格高，就卖掉一股 Costco。')]),
    'amex': dict(after='p2', ch='ch7', **{'in': 232.7, 'out': 248.87}, span=0.025, who='buffett', src='cnbc', srcname=SOT_SRC, ts='3:52',
                 en='But American Express would come up with some figure similar, but it’s so different that it earns 30% plus on capital and does not incur more risk in doing so than the banks that earn 13 or 14 percent.',
                 ph=[('But American Express would come up with some figure similar, but it’s so different', '美国运通，你可能也会猜个差不多的数，可它完全不同：'),
                     ('that it earns 30% plus on capital', '它的资本回报率在百分之三十以上，'),
                     ('and does not incur more risk in doing so than the banks that earn 13 or 14 percent.', '而它承担的风险，并不比那些只赚百分之十三、十四的银行更大。')]),
}

# 预告两句（原 TEASE，文字不变；字幕按朗读文字写成阿拉伯数字）
LINES += [
    ('p1', 'ch7', '下期，我们讲美国运通。它曾是 Costco 美国门店唯一能刷的信用卡，两家合作了十六年，2016 年分了手。',
     '下期，我们讲美国运通。它曾是 Costco 美国门店唯一能刷的信用卡，两家合作了十六年，二零一六年分了手。', '', 'AP / Star Tribune 2015-03-02（独家合作约 16 年，2016-03-31 到期）；CS Monitor 2016-05-15（2016-06-20 起改收 Visa）'),
    ('p2', 'ch7', '2026 年夏天，巴菲特在专访里说，大多数银行的资本回报率，只有 13% 到 14%。',
     '二零二六年夏天，巴菲特在专访里说，大多数银行的资本回报率，只有百分之十三到十四。', '', 'CNBC 专访 2026-07-15（原声见 SOTS amex）'),
]
_f = lambda s: re.sub(r'(?<=[一-鿿]) (?=[一-鿿])', '', to_reading(s)) if re.search(r'\d', s) else None
LINES = [(*l[:3], l[3] or _f(l[2]), *l[4:]) for l in LINES]

# 屏幕上出现的原话（英文原句 + 中文翻译 + 出处）
QUOTES = {
    'qhijack': ('I would like to give once more my speech on the virtues of Costco, with illustrations.',
                '我想再讲一遍我那篇“Costco 的美德”，还要配上插图。', 'Charlie Munger’s last wish, as told by Warren Buffett · Berkshire Annual Meeting 2011'),
    'qshoot': ('Shoot me first.', '那就先毙了我吧。', 'Warren Buffett · Berkshire Annual Meeting, Apr 30, 2011'),
    'qhotdog': ('If you raise the effing hot dog, I will kill you. Figure it out.', '你要是敢给热狗涨价，我就宰了你。自己想办法。',
                'Jim Sinegal, as recalled by Craig Jelinek · 2018'),
    'qborrow': ('I guess I’ve stolen — I actually prefer the word “borrowed” — as many ideas from Sol Price as from anybody else in the business.',
                '我从索尔·普莱斯那里偷来的——我更愿意说“借来的”——点子，不比从这一行任何人那里少。', 'Sam Walton · Made in America (1992)'),
    'qloom': ('the huge productivity increases … would all go to the benefit of the buyers of the textiles.',
              '巨大的效率提升……最后全都便宜了买布的人。', 'Charlie Munger · USC Business School, 1994'),
    'qretail': ('Retailing is a tough business.', '零售是一门难做的生意。', 'Warren Buffett · 1995 Letter to Shareholders'),
    'qlucky': ('three years later I was lucky to sell the business for about what I had paid.', '三年后，我很幸运，差不多按原价把它卖掉了。',
               'Warren Buffett · 1989 Letter to Shareholders'),
    'qcostco': ('No one loved Costco more than Charlie.', '没有人比查理更爱 Costco。', 'Craig Jelinek, Costco CEO · Nov 29, 2023'),
    'qbuy': ('Charlie twice pounded the table with me and just said, “Buy, buy, buy.” BYD was one of them, and Costco was the other.',
             '查理两次拍着桌子对我说：“买、买、买。”一次是比亚迪，另一次是 Costco。', 'Warren Buffett · Berkshire Annual Meeting, May 4, 2024'),
    'qaggr': ('I should have been more aggressive in Costco.', '我本该在 Costco 上更大胆一些。', 'Warren Buffett · Berkshire Annual Meeting, May 4, 2024'),
    'qmoat': ('the low-cost producer (GEICO, Costco) or possessing a powerful world-wide brand (Coca-Cola, Gillette, American Express)',
              '成为成本最低的生产者（GEICO、Costco），或者拥有强大的全球品牌（可口可乐、吉列、美国运通）', 'Warren Buffett · 2007 Letter to Shareholders'),
    'qaddict': ('I’m a total addict, and I’m never going to sell a share.', '我彻底上瘾了，一股也不会卖。', 'Charlie Munger · Daily Journal Meeting, Feb 2022'),
}
