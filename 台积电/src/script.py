"""第二季第三期《不喜欢它的位置——巴菲特与台积电》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。

定稿见 视频脚本.md（用户 2026-12-01 确认开工）；口径见 research/核实笔记.md。
一手来源：伯克希尔 13F 持股报告（2022-09-30、2022-12-31、2023-03-31、2026-09-30）、台积电 2025 年年报与 20-F、
台积电 4Q25 与 3Q26 业绩新闻稿及 4Q25 业绩会、台积电 2025-03-04 新闻稿、Apple Newsroom 2025-02-24、英特尔 2025 年年报、
TrendForce 2026-09-09 代工排名、SEMI 博客（高通戴路访谈）、伯克希尔 2020 年致股东信。
大师原话：只用屏幕引语卡（2023 年股东会的原话按 CNBC 巴菲特档案逐字稿核对）。
旁白只用豆包刘飞音色，按章整录；开场直接入题（不承接、不报季数期数）；片尾预告下一期（精密铸件）。
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cnnum import to_reading

TITLE = ('不喜欢它的位置', '巴菲特与台积电')
SEASON = ''
CHAPTERS = [
    ('hook', None, None),
    ('ch1', '快进快出', 'IN AND OUT'),
    ('ch2', '台积电从哪来', 'WHERE TSMC CAME FROM'),
    ('ch3', '它怎么赚钱', 'HOW IT MAKES MONEY'),
    ('ch4', '护城河', 'THE MOAT'),
    ('ch5', '护城河外面', 'BEYOND THE MOAT'),
    ('ch6', '卖飞了吗', 'SOLD TOO SOON?'),
    ('ch7', '带走什么', 'WHAT TO TAKE AWAY'),
]

F13 = '伯克希尔 13F 持股报告'
Q1 = F13 + '（2022-09-30：台积电 ADR 60,060,880 份，市值 4,117,774 千美元）'
Q2 = F13 + '（2022-12-31：8,292,724 份，减少 86.2%）'
Q3 = F13 + '（2023-03-31：无台积电）'
AR = '台积电 2025 年年报'
F20 = '台积电 2025 年 Form 20-F'
CALL = '台积电 4Q25 业绩会（2026-01-15）'
Q3R = '台积电 3Q26 业绩新闻稿（2026-10-15，SEC 6-K）'
PX = '本片推算：60,060,880 份 × 2026-11-30 收盘价 365.37 美元 ≈ 219.4 亿美元（雅虎财经；只按股价，不含分红和税），约为 2022-09-30 市值的 5.3 倍'
AGM = '巴菲特，伯克希尔 2023 年股东会（2023-05-06，上午场；CNBC 巴菲特档案逐字稿第 26 节）'

LINES = [
    # ---------------------------------------------------------------- 开场
    ('h1', 'hook', '2022 年三季度，伯克希尔买入了约 6000 万份台积电在美国上市的股票。按 9 月底的股价，值约 41 亿美元。', None, '', Q1),
    ('h2', 'hook', '到年底，已经卖掉 86%；又过了一个季度，一股不剩。从买入到清仓，最多九个月。', None, '', Q2 + '；' + Q3 + '；13F 只给季末数字，买卖日期不详'),
    ('h3', 'hook', '卖完之后，巴菲特反倒大大夸了它一番：这是世界上管理最好、最重要的公司之一；至少在他看来，芯片行业里，没有谁跟它在一个级别。', None, '', AGM + '（“Taiwan Semiconductor’s one of the best managed companies and important companies in the world.”；“And there’s nobody in the chip industry that’s in their league, at least in my view.”）'),
    ('h4', 'hook', '要是这些股票一直留到今天，按 2026 年 11 月底的股价，约值 219 亿美元，是 2022 年 9 月底市值的五倍多。', None, '', PX),
    ('h5', 'hook', '生意这么好，连巴菲特都说没人比得上，伯克希尔为什么这么快就离场？是卖飞了，还是看到了别人没在意的东西？', None, '', '本片设问'),
    # ---------------------------------------------------------------- 第一章
    ('c1a', 'ch1', '先把账摆清楚。伯克希尔每个季度都要向美国证监会报告持股。2022 年 9 月底的报告里，第一次出现了台积电的美国存托凭证，可以理解成台积电在美国上市的股票，一共约 6006 万份。', None, '', Q1),
    ('c1b', 'ch1', '到 12 月底，只剩 829 万份；到第二年 3 月底，报告里已经没有它了。', None, '', Q2 + '；' + Q3),
    ('c1c', 'ch1', '这笔买卖是赚是亏？伯克希尔没有公布买卖价格，季度报告也只给季末的数字，外界算不出准账。', None, '', '13F 只披露季末持股与季末市值'),
    ('c1d', 'ch1', '2023 年 4 月，巴菲特在东京接受日经采访时承认：地缘政治的紧张，是卖出时的“一个考虑因素”。', None, '', '日经采访（2023-04-11，东京），Fortune 2023-04-12 转引（“a consideration”）'),
    ('c1e', 'ch1', '几周后，在伯克希尔股东会上，他说得更直白：我不喜欢它的位置。', None, '', AGM + '（“I don’t like its location. And I’ve reevaluated that.”）'),
    # ---------------------------------------------------------------- 第二章
    ('c2a', 'ch2', '要看懂这笔买卖，先得看懂台积电。1987 年，张忠谋在台湾新竹创办了它；最初的大股东，是台湾当局的开发基金和荷兰的飞利浦。', None, '', '台积电官网公司简介（“Established in 1987 by Dr. Morris Chang”）；创立出资方见 TechInsights《Trip down TSMC memory lane》、chiphistory.org（二手资料）'),
    ('c2b', 'ch2', '那时候，做芯片的公司大多自己设计、自己建厂。台积电反过来：只替别人造芯片，自己不设计，也不卖任何自有品牌的芯片。这种模式叫“纯代工”，是它开创的。', None, '', AR + '（“pioneered the pure-play foundry business model”）；“大多自己建厂”为本片解释'),
    ('c2c', 'ch2', '从 1987 年开业起，它就承诺：永远不和客户竞争。近四十年来，它没有以自己的名义设计、生产或销售过一颗芯片。', None, '', AR + ' 2.2.4（“a commitment TSMC made when it opened for business in 1987 to never compete with its customers … never designed, manufactured or marketed any integrated circuits … under its own name”）'),
    ('c2d', 'ch2', '1994 年，台积电在台湾上市。2018 年，张忠谋退休，魏哲家接任 CEO；2024 年起，他兼任董事长。', None, '', '台积电投资人关系首页（“since listing in 1994”）；台积电新闻稿 2017-10-02（张忠谋 2018 年 6 月股东会后退休）；台积电官网高管介绍（魏哲家 2018-06 起任 CEO，2024-06 起任董事长兼 CEO）'),
    ('c2e', 'ch2', '2025 年四季度，它最先进的 2 纳米工艺，进入了大规模量产。', None, '', AR + ' 致股东信（“Our 2-nanometer technology successfully entered high volume manufacturing in 4Q’25”）'),
    # ---------------------------------------------------------------- 第三章
    ('c3a', 'ch3', '有了台积电，设计芯片的公司就不必自己建厂。今天，苹果、英伟达、AMD、博通、高通，都是它的客户。', None, '', '台积电新闻稿 2025-03-04（“customers, including … Apple, NVIDIA, AMD, Broadcom, and Qualcomm”）'),
    ('c3b', 'ch3', '拿苹果来说：2025 年，苹果宣布在台积电亚利桑那工厂生产先进芯片，并说自己是那座工厂最大的客户。', None, '', 'Apple Newsroom 2025-02-24（“produce advanced silicon in TSMC’s Fab 21 facility in Arizona”；“Apple is the largest customer at this state-of-the-art facility”）'),
    ('c3c', 'ch3', '它卖的是晶圆：客户把芯片设计交过来，它在一片硅片上做出几十到上千颗芯片，再按片收钱。', None, '', '本片解释（台积电财报中的“wafer revenue”）'),
    ('c3d', 'ch3', '2025 年，它用 305 种工艺，为 534 家客户，造了 12,682 种产品，折合 12 英寸晶圆约 1500 万片。', None, '', AR + '（305 种工艺、534 家客户、12,682 种产品；出货 1500 万片 12 英寸约当晶圆）'),
    ('c3e', 'ch3', '钱从哪来？按用途，以 AI 和服务器为主的高性能计算芯片占 58%，手机芯片占 29%；按客户总部所在地，75% 来自北美。', None, '', AR + ' 2.2.4（按平台：HPC 58%、智能手机 29%；按地区：北美 75%）'),
    ('c3f', 'ch3', '客户也很集中：最大的一家客户，贡献了 19% 的收入；前十大客户加起来，占 78%。', None, '', F20 + ' 风险因素（最大客户 19%，前十大 78%，2025 年）'),
    ('c3g', 'ch3', '这门生意有多赚钱？2025 年，台积电营收 1224 亿美元，毛利率 59.9%；股东每投进去 100 元，一年赚回约 35 元。', None, '', AR + '（营收 1224.2 亿美元、毛利率 59.9%）；' + CALL + '（ROE 35.4%）'),
    ('c3h', 'ch3', '代价是不停地砸钱。2025 年，它的资本开支是 409 亿美元；过去五年加起来 1670 亿，研发另花了 300 亿。它的财务长说：这是一门资本非常密集的生意。', None, '', CALL + '（“spent … USD40.9 billion on capital expenditures”；“In the last five years alone, our CapEx totaled USD167 billion, while our R&D investments totaled USD30 billion”；“we are in a very capital-intensive business”）'),
    # ---------------------------------------------------------------- 第四章
    ('c4a', 'ch4', '这么赚钱，对手为什么抢不走？护城河宽不宽，还是过两关。台积电自己把优势归成三条：技术领先、制造卓越、客户信任。', None, '', AR + ' 2.2.4（“technology leadership, manufacturing excellence, and customer trust”）；两关为本片分析框架'),
    ('c4b', 'ch4', '第一关：优势是不是真的。2026 年二季度，全球前十大晶圆代工厂的收入里，台积电一家占了 72.5%；排第二的三星，只有 5.9%。', None, '', 'TrendForce 2026-09-09（2026 年二季度前十大晶圆代工厂收入份额：台积电 72.5%、三星 5.9%）'),
    ('c4c', 'ch4', '而且，它赚的钱越来越多来自最先进的工艺。2026 年三季度，7 纳米及更先进的工艺，占它晶圆收入的 79%；这个季度的毛利率，是 66.4%。', None, '', Q3R + '（7 纳米及更先进占晶圆收入 79%；毛利率 66.4%）；2025 年全年为 74%（' + AR + '）'),
    ('c4d', 'ch4', '第二关：对手能不能复制。第一道坎，是钱。每往前走一代，建厂就更贵；2026 年这一年，台积电的资本预算就是 520 亿到 560 亿美元。', None, '', CALL + '（“the CapEx dollar required to build 1k wafer-per-month capacity of N2 is substantially higher than … N3”）；台积电 4Q25 业绩新闻稿（2026 年资本预算 520–560 亿美元）'),
    ('c4e', 'ch4', '跟不起的，只能退出。2018 年，格芯宣布无限期搁置 7 纳米研发；同一天，AMD 宣布，把 7 纳米产品主要交给台积电来造。', None, '', '格芯新闻稿 2018-08-27（“putting its 7nm FinFET program on hold indefinitely”）；AMD 博客 2018-08-27（“focus the breadth of our 7nm product portfolio on TSMC’s industry-leading 7nm process”）'),
    ('c4f', 'ch4', '第二道坎，是经验和良率。有钱也不一定追得上：英特尔造了几十年芯片，也开始替别人代工，可 2025 年，这块业务亏了约 103 亿美元。', None, '', '英特尔 2025 年年报（Intel Foundry 经营亏损 103.18 亿美元）'),
    ('c4g', 'ch4', '第三道坎，是信任和转换成本。台积电不做自己的芯片，客户把最核心的设计交给它，不用担心被拿去和自己竞争。', None, '', AR + ' 2.2.4（不与客户竞争的承诺）；本片解读'),
    ('c4h', 'ch4', '芯片又是照着某一家的工艺设计的，搬家不容易。高通的一位高管说：把同一个设计搬到另一种工艺上，不是小事，很费人力。', None, '', 'SEMI 博客《Qualcomm’s Lu Dai on Bridging the Silicon Divide》（2026-04-20：“Porting to another process is not a small job. It’s labor intensive …”）'),
    ('c4i', 'ch4', '台积电还把设计软件、芯片模块和设计服务公司拉到一起，组成一个“大联盟”，让客户的设计更快、更省地在它的工艺上做出来。当然，客户也在想办法：这位高管就希望，设计将来能自由地搬到任何一家工厂。', None, '', AR + ' 2.2.4（Grand Alliance：“accelerate innovation, reduce development costs”）；SEMI 博客（“fully portable to any kind of manufacturing process or foundry”）'),
    ('c4j', 'ch4', '两关都过了，护城河又宽又真。巴菲特自己也说：芯片行业里，没有谁跟它在一个级别。问题是，护城河这么宽，伯克希尔为什么还要走？', None, '', AGM + '；本片设问'),
    # ---------------------------------------------------------------- 第五章
    ('c5a', 'ch5', '问题不在生意，在位置。台积电最大的六座 12 英寸超大晶圆厂，全都在台湾。', None, '', '台积电官网公司简介（“six 12-inch wafer GIGAFAB® fabs … – all in Taiwan”）'),
    ('c5b', 'ch5', '它在交给美国证监会的年报里也写着：两岸关系的一些变化，曾被市场当作压低台湾公司股价的理由，包括它自己的股价。', None, '', F20 + ' 风险因素（“the financial markets have viewed certain past developments in relations between the R.O.C. and the P.R.C. as occasions to depress general market prices of the securities of R.O.C. companies, including our own”）'),
    ('c5c', 'ch5', '2023 年股东会上，巴菲特说：人才出色，竞争地位也出色，但他宁愿在美国找到这样的公司。', None, '', AGM + '（“But marvelous people and marvelous competitive position and everything, I’d rather find it in the United States.”）'),
    ('c5d', 'ch5', '同一场股东会上，他还说：比起投在台湾，他对投在日本的资本感觉更踏实；他希望不是这样，但这就是现实。', None, '', AGM + '（“I feel better about the capital that we’ve got deployed in Japan than Taiwan. I wish it weren’t so, but I think that’s the reality.”）'),
    ('c5e', 'ch5', '我们讲日本商社时说过：到 2025 年底，伯克希尔在五大商社上前后投入 154 亿美元，市值涨到了 354 亿。', None, '', '回顾 · 本系列《东京下注》（伯克希尔 2025 年年报：投入 154 亿美元、市值 354 亿美元）'),
    ('c5f', 'ch5', '护城河挡得住对手，挡不住护城河外面的风险。我们讲苹果时说过：巴菲特减持苹果，卖的是对价格、税和仓位的判断，不是对生意的否定。台积电也一样：他放心不下的，不是这家公司，而是它所在的位置。', None, '', '本片解读；回顾 · 本系列《十年苹果》（“卖掉的，是对价格、税和仓位的判断，而不是对这门生意的否定”）'),
    ('c5g', 'ch5', '台积电自己也在分散：亚利桑那和日本熊本的第一座厂，都在 2024 年底开始量产；2025 年，它宣布在美国的总投资预计达到 1650 亿美元。不过，最先进的 2 纳米工厂，仍在新竹和高雄建设。', None, '', AR + '（亚利桑那第一座厂 2024 年四季度量产；熊本 JASM 2024 年底量产；“preparing multiple phases of 2nm fabs in both Hsinchu and Kaohsiung Science Parks”）；台积电新闻稿 2025-03-04（美国总投资预计 1650 亿美元）'),
    # ---------------------------------------------------------------- 第六章
    ('c6a', 'ch6', '回头看，这次是卖飞了吗？按 2026 年 11 月底的股价，那 6000 万份约值 219 亿美元，是 2022 年 9 月底市值的五倍多。', None, '', PX),
    ('c6b', 'ch6', '可是判断一个决定，要看当时知道什么。到目前为止，他担心的事没有发生；但没发生，不等于那份风险不存在。', None, '', '本片观点'),
    ('c6c', 'ch6', '把它和 BNSF 放在一起看，就更清楚了。两门生意都要不停地砸钱。BNSF 在美国，巴菲特说它的回报只算“可以接受”，伯克希尔却买下全部，一拿就是十几年；台积电一年能给股东赚回三成多，伯克希尔却最多只拿了九个月。', None, '', '伯克希尔 2023 年致股东信（BNSF：“an acceptable return on its purchase price”）；' + CALL + '（台积电 2025 年 ROE 35.4%）'),
    ('c6d', 'ch6', '巴菲特在意的，不只是护城河有多宽，还有自己能不能放心地拿上几十年。', None, '', '本片解读（“I’d rather find it in the United States”）'),
    # ---------------------------------------------------------------- 第七章
    ('c7a', 'ch7', '从台积电这笔买卖里，至少能带走三件事。', None, '', '本片总结'),
    ('c7b', 'ch7', '第一，护城河只挡对手。地缘、政治这些护城河外面的风险，要单独算。', None, '', '本片总结'),
    ('c7c', 'ch7', '第二，判断变了，就该敢改主意，也要把原因说清楚。伯克希尔买入后不久，巴菲特就重新评估了这笔投资，并公开讲了原因。', None, '', AGM + '（“I don’t like its location. And I’ve reevaluated that.”；“And I’ve reevaluated that in the light of certain things that were going on.”）'),
    ('c7d', 'ch7', '第三，卖飞不等于卖错。结果要和当时的判断分开看。', None, '', '本片总结'),
    ('c7e', 'ch7', '再好的公司，也要买在你能放心拿住的地方。', None, '', '本片结语'),
    ('p1', 'ch7', '台积电，伯克希尔是卖得快。下一家，是巴菲特承认买贵了：2020 年的股东信里，他为一笔 2016 年的收购写道，我付的价钱太高了。', None, '', '伯克希尔 2020 年致股东信（“That year, Berkshire purchased Precision Castparts (“PCC”), and I paid too much for the company.”）'),
    ('p2', 'ch7', '下一期，我们讲精密铸件。同行里最好的公司，为什么也会买贵？', None, '', '伯克希尔 2020 年致股东信（“a fine company – the best in its business”）；下期预告（docs/第二季规划.md）'),
]

for _k, _l in enumerate(LINES):                 # 含数字且未手写朗读文本的句子，自动生成读法
    if _l[3] is None and any(c.isdigit() for c in _l[2]):
        _r = re.sub(r'(?<=[一-鿿]) (?=[一-鿿])', '', to_reading(_l[2]))
        _r = re.sub(r'(?<![一二三四五六七八九十零千百万])二(?=[千百])', '两', _r)
        _r = re.sub(r'(?<=[一-鿿A]) (?=[一-鿿A])', '', _r)
        LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])
    elif _l[3] is None:
        _r = re.sub(r'(?<=[一-鿿A]) (?=[一-鿿A])', '', _l[2])
        if _r != _l[2]: LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])


for _k, _l in enumerate(LINES):                 # 英文缩写按字母读
    _r = (_l[3] or _l[2]).replace('BNSF', 'B N S F').replace('CEO', 'C E O').replace('AMD', 'A M D').replace('AI', 'A I')
    if _r != (_l[3] or _l[2]): LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])

DROPPED = {}

SOT_SRC = ''
SOTS = {}

QUOTES = {
    'qbest': ('Taiwan Semiconductor’s one of the best managed companies and important companies in the world … there’s nobody in the chip industry that’s in their league, at least in my view.',
              '台积电是世界上管理最好、最重要的公司之一……至少在我看来，芯片行业里没有谁跟它在一个级别。', 'Warren Buffett · Berkshire Annual Meeting (May 6, 2023)'),
    'qlocation': ('I don’t like its location. And I’ve reevaluated that.', '我不喜欢它的位置。我重新评估了这一点。', 'Warren Buffett · Berkshire Annual Meeting (May 6, 2023)'),
    'qconsider': ('A consideration.', '（地缘政治紧张）是一个考虑因素。', 'Warren Buffett · Nikkei interview, Tokyo (Apr 11, 2023)'),
    'qnever': ('By choosing not to design, manufacture or market any semiconductor products under its own name, the Company ensures that it never competes with its customers.',
               '台积电不以自己的名义设计、制造或销售任何半导体产品，以此确保永远不和客户竞争。', 'TSMC · 2025 Annual Report'),
    'qcapital': ('We are in a very capital-intensive business.', '我们做的，是一门资本非常密集的生意。', 'Wendell Huang, TSMC CFO · 4Q25 earnings call (Jan 15, 2026)'),
    'qport': ('Porting to another process is not a small job. It’s labor intensive going from a same design in one process to another process.',
              '把设计搬到另一种工艺上不是小事。同一个设计，从一种工艺换到另一种，很费人力。', 'Lu Dai, Qualcomm · SEMI interview (Apr 2026)'),
    'qusa': ('But marvelous people and marvelous competitive position and everything, I’d rather find it in the United States.',
             '人才出色，竞争地位也出色，样样都好，但我宁愿在美国找到这样的公司。', 'Warren Buffett · Berkshire Annual Meeting (May 6, 2023)'),
    'qjapan': ('I feel better about the capital that we’ve got deployed in Japan than Taiwan. I wish it weren’t so, but I think that’s the reality.',
               '比起投在台湾，我对投在日本的资本感觉更踏实。我希望不是这样，但我想这就是现实。', 'Warren Buffett · Berkshire Annual Meeting (May 6, 2023)'),
    'qpcc': ('That year, Berkshire purchased Precision Castparts (“PCC”), and I paid too much for the company.',
             '那一年，伯克希尔买下了精密铸件，而我付的价钱太高了。', 'Warren Buffett · 2020 Letter to Shareholders'),
}
