"""第二季第四期《买贵了——巴菲特与精密铸件》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。

定稿见 视频脚本.md（用户 2026-12-07 确认开工）；口径见 research/核实笔记.md。
一手来源：PCC 并购委托书（DEFM14A，2015-10-13）、2015-08-10 联合新闻稿、PCC 2015 财年 10-K、伯克希尔 2015/2016/2019–2025 年 10-K、
伯克希尔 1989/2015/2020/2025 年致股东信、FTC 1999 年同意令分析（联邦公报）、豪梅特 2025 年 10-K、Aviation Week 2020-02-07、
Leeham News 2026-09-09、波音交付新闻稿、FAA 停飞令、IATA 2021-02-03。
大师原话：只用屏幕引语卡（股东信与收购公告原文）。
旁白只用豆包刘飞音色，按章整录；开场直接入题；片尾预告下一期（伊斯卡）。
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cnnum import to_reading

TITLE = ('买贵了', '巴菲特与精密铸件')
SEASON = ''
CHAPTERS = [
    ('hook', None, None),
    ('ch1', '太阳谷的报价', 'THE OFFER IN SUN VALLEY'),
    ('ch2', '它造什么', 'WHAT IT MAKES'),
    ('ch3', '护城河：两关', 'THE MOAT'),
    ('ch4', '贵在哪', 'THE PRICE'),
    ('ch5', '周期来了', 'THE CYCLE TURNS'),
    ('ch6', '买贵了，就是买错了吗', 'OVERPAID, OR WRONG?'),
    ('ch7', '带走什么', 'WHAT TO TAKE AWAY'),
]

PX = 'PCC 并购委托书（DEFM14A，2015-10-13，“Background of the Merger”）'
PR = 'PCC 与伯克希尔联合新闻稿（2015-08-10，PCC 8-K 附件 99.1）'
K16 = '伯克希尔 2016 年 10-K（“The aggregate consideration paid was approximately $32.7 billion, which included the value of PCC shares we already owned.”）'
PK = 'PCC 2015 财年 10-K（截至 2015-03-29）'
L15 = '伯克希尔 2015 年致股东信'
L20 = '伯克希尔 2020 年致股东信（2021-02-27）'
L25 = '伯克希尔 2025 年致股东信（阿贝尔署名）'
FTC = 'FTC 拟议同意令分析，联邦公报 1999-11-17（PCC / Wyman-Gordon）'
AW = 'Aviation Week，2020-02-07（“While Arconic and PCC Continue Castings Dominance, A New Rival Rises”）'
K20 = '伯克希尔 2020 年 10-K'
KREV = '伯克希尔 2019–2025 年 10-K（制造业板块 PCC 收入与税前利润）'
EST = '本片推算（research/核实笔记.md 第八节）：按 10-K 给出的金额与增幅连乘，口径大致可比'
KO = '回顾 · 可口可乐（巴菲特与可口可乐/视频脚本.md）'

LINES = [
    # ---------------------------------------------------------------- 开场
    ('h1', 'hook', '2015 年 7 月，爱达荷州太阳谷。巴菲特当面向一家公司的 CEO 开价：每股 235 美元，全部付现金，而且不做尽职调查。', None, '', PX + '（2015-07-09 太阳谷；“subject neither to its due diligence nor to any financing condition”）'),
    ('h2', 'hook', '两周多后，这位 CEO 来到奥马哈，请他再加点价。巴菲特说，这就是最终报价：按利润算，这个价的倍数，已经比伯克希尔以往任何一笔收购都高得多。', None, '', PX + '（2015-07-25 奥马哈；“his final offer and represented an EBITDA multiple well in excess of any acquisition Berkshire had undertaken in the past”）'),
    ('h3', 'hook', '这家公司叫精密铸件，它造的零件，用在大多数大型飞机上。2016 年 1 月，伯克希尔以约 327 亿美元，把它整个买了下来。', None, '', L15 + '（“key components in most large aircraft”）；' + K16),
    ('h4', 'hook', '2020 年，伯克希尔为精密铸件记下了约 100 亿美元的减值。第二年，巴菲特在致股东信里写：这是我 2016 年犯下的一个错误，我为这家公司付的钱太多了。', None, '', K20 + '（2020 年二季度商誉减值，约 100 亿美元与 PCC 有关，税前）；' + L20 + '（“a mistake I made in 2016 … I paid too much for the company”）'),
    ('h5', 'hook', '可在同一封信里，他又说：我们买到的是一家好公司，同行里最好的。', None, '', L20 + '（“Berkshire bought a fine company – the best in its business”）'),
    ('h6', 'hook', '公司是好的，钱却付多了。一向最看重价格的巴菲特，到底错在哪？多付了钱，是不是就等于买错了？', None, '', '本片设问'),
    # ---------------------------------------------------------------- 第一章
    ('c1a', 'ch1', '这笔买卖，要从托德·库姆斯说起。他是伯克希尔的投资经理。巴菲特说，几年前正是他把精密铸件介绍给自己，又帮自己了解这门生意和它的 CEO。伯克希尔从 2012 年 8 月起，就在股市上陆续买入精密铸件的股票。', None, '', L15 + '（“Todd Combs, who brought the company to my attention a few years ago and went on to educate me about both the business and Mark”）；' + PX + '（“In August 2012, Berkshire first purchased shares of the Company on the open market”）'),
    ('c1b', 'ch1', '2015 年 7 月 1 日，精密铸件的 CEO 马克·多尼根到奥马哈拜访伯克希尔这位股东，巴菲特在会谈后半程加入。第二天，库姆斯打来电话：伯克希尔有意出价，买下整家公司。多尼根回答，公司并没有考虑出售。', None, '', PX + '（2015-07-01 奥马哈会面；07-02 来电；“the Company had not been considering a sale”）'),
    ('c1c', 'ch1', '一周后，就是开头那一幕。在太阳谷，巴菲特开出每股 235 美元。他给的承诺是：不做尽职调查，也不用等融资到位；他只提了一个要求：多尼根留下来。', None, '', PX + '（2015-07-09）'),
    ('c1d', 'ch1', '多尼根回去和董事会商量，又到奥马哈请他加价，巴菲特没有松口。8 月 10 日，交易公布：每股 235 美元，比公布前最后一个交易日的收盘价高约 21%。', None, '', PX + '（溢价 21.2%，对 2015-08-07 收盘价 193.88 美元）；' + PR),
    ('c1e', 'ch1', '巴菲特说：我欣赏它的经营已经很久了；它成为全世界航空业首选的供应商，是有充分理由的。', None, '', PR + '（“I’ve admired PCC’s operation for a long time. For good reasons, it is the supplier of choice for the world’s aerospace industry”）'),
    ('c1f', 'ch1', '2016 年 1 月 29 日，收购完成，总对价约 327 亿美元。', None, '', K16),
    # ---------------------------------------------------------------- 第二章
    ('c2a', 'ch2', '收购完成一个月后，巴菲特在股东信里这样夸多尼根：他能把很普通的原材料，变成非凡的产品，是这一行的达·芬奇。', None, '', L15 + '（“transform very ordinary raw materials into extraordinary products … Each is the da Vinci of his craft.”）'),
    ('c2b', 'ch2', '精密铸件的看家本领，叫熔模铸造，也叫失蜡法：先用蜡做出零件的模样，外面裹上陶瓷壳，再把蜡熔掉，往空壳里浇进熔化的金属。这门手艺，已经有六千多年的历史。', None, '', PK + ' Item 1（“wax pattern … ceramic shell … melting and draining the wax … molten metal is poured into the shell”）；Smithsonian 2016-11（梅赫尔格尔铜护身符，约公元前 4000 年）'),
    ('c2c', 'ch2', '今天，精密铸件用这门古老的手艺，铸造喷气发动机的涡轮叶片。发动机最热的部分，温度可能超过一千三百摄氏度，比叶片金属本身的熔点还高。叶片扛得住，靠的主要是铸在叶片里面的细小冷却通道。', None, '', PK + '（2,400°F；“internal cooling passages that enable the airfoils to operate in an environment with temperatures higher than the melting point of the metal”）'),
    ('c2d', 'ch2', '最先进的叶片是单晶的：整片叶片是一整块晶体，没有晶粒之间的交界，而那里正是金属最薄弱的地方。所以，它更结实，寿命也更长。', None, '', PK + '（单晶铸件，无晶界）'),
    ('c2e', 'ch2', '除了铸件，它还用最高五万吨的锻压机锻造零件，自己熔炼钛合金和镍合金，也造把机翼和机身连在一起的紧固件。', None, '', PK + '（锻造压机最高 50,000 吨；特种合金；紧固件）'),
    ('c2f', 'ch2', '它最大的客户，就是造飞机和造发动机的那几家：波音、空客，还有 GE、罗罗、普惠。大部分生意来自长期协议。收购前的 2015 财年，它卖了约 100 亿美元，净赚约 15 亿美元。', '它最大的客户，就是造飞机和造发动机的那几家：波音、空客，还有 GE、罗罗、普惠。大部分生意来自长期协议。收购前的二零一五财年，它卖了约一百亿美元，净赚约十五亿美元。', '', '伯克希尔 2025 年 10-K（大客户与长期协议）；' + PK + ' 五年摘要（销售 100.05 亿美元，净利润 15.33 亿美元）'),
    # ---------------------------------------------------------------- 第三章
    ('c3a', 'ch3', '这样的生意，护城河有多宽？我们用两道关来检验：优势是不是真的，对手能不能学得来。', None, '', '本片分析框架（制作宪章 一·9）'),
    ('c3b', 'ch3', '第一关。精密铸件自己说，在多数主要市场，它排第一或第二。《航空周刊》2020 年写道：航空铸件这一行，由两家公司主导，一家是今天的豪梅特，另一家就是精密铸件；而且两家都在提价。', None, '', PK + ' Competition（“number one or two supplier in most of our principal markets”）；' + AW + '；豪梅特 2025 年 10-K'),
    ('c3c', 'ch3', '第二关。1999 年，精密铸件要收购同行怀曼-戈登。美国联邦贸易委员会调查后认定：钛合金航空结构铸件，全世界只有四家有能力的供应商，精密铸件和怀曼-戈登就是其中两家。交易可以做，但必须卖掉两座铸造厂。', None, '', FTC + '（“two of only four viable suppliers”）'),
    ('c3d', 'ch3', '委员会还写下了新来者要过的坎：建厂、买专用设备、攒工艺经验；而且零件关乎飞行安全，必须先拿到客户和第三方的认证，才能开始生产销售。客户也不愿把订单交给没有质量记录的工厂。', None, '', FTC + '（“obtain customer and other third-party certifications and approvals before it could begin to manufacture and sell”；“reluctant to contract with suppliers that have not developed a proven reputation”）'),
    ('c3e', 'ch3', '反过来，一家供应商一旦通过认证，客户也很难换掉它。2025 年 2 月，精密铸件在宾夕法尼亚的一座工厂失火。这座厂生产七百多种零件，每一种都只有精密铸件一家供应。', None, '', L25 + '（詹金敦工厂失火；“700+ sole-sourced parts”）'),
    ('c3f', 'ch3', '客户没有别家可换，只能等精密铸件自己想办法。多尼根的团队把生产转到自家在美国和海外的其他工厂，没有一家客户因此停线。', None, '', L25),
    ('c3g', 'ch3', '伯克希尔的会计处理，也给出了同样的判断：收购时，精密铸件的一部分客户关系被记为“使用寿命不确定”的资产，也就是看不到这些关系会在哪天结束。', None, '', K16 + '；' + K20 + '（“certain customer relationships with indefinite lives”）'),
    ('c3h', 'ch3', '当然，客户并不甘心被卡住。发动机厂一直想多找几家供应商；2026 年，GE 航空还花了约 117.5 亿美元，买下另一家铸件厂，把产能抓在自己手里。不过，肯花这么多钱买铸件厂，本身就说明，合格的铸件有多难得。', None, '', AW + '（引穆迪：双供应商、三供应商）；Leeham News 2026-09-09（GE 航空约 117.5 亿美元收购 CPP）'),
    ('c3i', 'ch3', '两关都过了：护城河是宽的，公司确实是好公司。那巴菲特错在哪？', None, '', L20 + '（“a fine company – the best in its business”）'),
    # ---------------------------------------------------------------- 第四章
    ('c4a', 'ch4', '错在价格。巴菲特 1989 年就写过：以合理的价格买入一家出色的公司，远胜于以便宜的价格买入一家平庸的公司。', None, '', '伯克希尔 1989 年致股东信（“It’s far better to buy a wonderful company at a fair price than a fair company at a wonderful price.”）'),
    ('c4b', 'ch4', '精密铸件当然出色，可价格合理吗？伯克希尔付的约 327 亿美元，大约是它 2015 财年净利润的 21 倍。开头说过，巴菲特自己也清楚：按息税折旧摊销前利润算，这个价的倍数，比伯克希尔以往任何一笔收购都高得多。', '精密铸件当然出色，可价格合理吗？伯克希尔付的约三百二十七亿美元，大约是它二零一五财年净利润的二十一倍。开头说过，巴菲特自己也清楚：按息税折旧摊销前利润算，这个价的倍数，比伯克希尔以往任何一笔收购都高得多。', '', '本片推算：327 亿 ÷ 15.33 亿 ≈ 21.3 倍；' + PX + '（2015-07-25 奥马哈：“an EBITDA multiple well in excess of any acquisition Berkshire had undertaken in the past”；21 倍是净利润口径，不是巴菲特说的那个倍数）'),
    ('c4c', 'ch4', '对比一下可口可乐：1988 年伯克希尔开始买它时，市盈率约 15 倍，而它的净资产收益率高达 34.7%。好公司，配的是好价格。', None, '', KO),
    ('c4d', 'ch4', '不过，光比倍数还不够。一家公司值多少钱，最终要看它以后平均每年能赚多少。', None, '', L20 + '（“wrong, however, in judging the average amount of future earnings”）'),
    ('c4e', 'ch4', '伯克希尔买的，主要也正是这份未来。按收购时的入账，精密铸件的厂房和设备约 28 亿美元，还不到买价的十分之一；光是商誉一项，就有约 160 亿美元，接近买价的一半。商誉，说白了，就是为它将来的赚钱能力额外付的钱。', None, '', K16 + ' 收购价分摊（厂房设备 27.65 亿，商誉 160.11 亿）'),
    ('c4f', 'ch4', '将来能赚多少，取决于航空业：它七成的生意来自航空。签约前，精密铸件的董事会自己讨论过：这一轮航空上行周期还能持续多久？一旦周期往下走，会怎样？', None, '', PK + '（航空占销售 70%）；' + PX + '（“the duration of the current aerospace upcycle … implications of a downward shift in the cycle”）'),
    ('c4g', 'ch4', '巴菲特出价时，估的是它在“正常年份”能赚多少，也就是好年景和坏年景平均下来的水平。几年后，周期给出了答案。', None, '', L20 + '（“normalized profit potential”）'),
    # ---------------------------------------------------------------- 第五章
    ('c5a', 'ch5', '2019 年 3 月，两起空难之后，波音 737 MAX 在全球停飞。波音一年交付的飞机，从 2018 年的 806 架，掉到 2019 年的 380 架。', '二零一九年三月，两起空难之后，波音七三七 MAX 在全球停飞。波音一年交付的飞机，从二零一八年的八百零六架，掉到二零一九年的三百八十架。', '', 'FAA 2019-03-13 停飞令；波音 2019-01-08、2020-01-14 交付新闻稿'),
    ('c5b', 'ch5', '2020 年，新冠疫情来了。全球航空客运量比上一年少了近三分之二；波音这一年只交付了 157 架。', None, '', 'IATA 2021-02-03（2020 年收入客公里 -65.9%）；Aviation Week 2021-01（波音 2020 年交付 157 架）'),
    ('c5c', 'ch5', '飞机造得少了，零件订单也跟着大减。精密铸件的收入，从 2019 年的 103 亿美元掉到 73 亿；税前利润只剩 6.5 亿，少了六成多。全球员工减少了约四成。', None, '', K20 + '（收入 -28.9%，税前利润 6.5 亿、-64.5%，员工约 -40%）'),
    ('c5d', 'ch5', '这一年二季度，伯克希尔记下了开头说的那笔减值，约 100 亿美元。它等于在账上承认：当初为精密铸件付的价钱，有一大块已经不值了。', None, '', K20 + '（2020 年二季度商誉减值，约 100 亿美元与 PCC 有关，税前）'),
    ('c5e', 'ch5', '第二年 2 月，巴菲特在信里写：没有人误导我，我只是对它在正常年份的盈利能力太乐观了。去年整个航空业的不利变化，让我的误判暴露无遗。', None, '', L20 + '（“No one misled me in any way – I was simply too optimistic about PCC’s normalized profit potential. Last year, my miscalculation was laid bare by adverse developments throughout the aerospace industry”）'),
    ('c5f', 'ch5', '他还写：我判断对了一点，它长期能在投入的有形资产上赚到好回报；我错在估计它未来平均能赚多少，所以也算错了该付的价钱。这远不是我第一次犯这类错误，但这一次犯得很大。', None, '', L20 + '（“I was right in concluding that PCC would, over time, earn good returns on the net tangible assets … I was wrong, however, in judging the average amount of future earnings … PCC is far from my first error of that sort. But it’s a big one.”）'),
    # ---------------------------------------------------------------- 第六章
    ('c6a', 'ch6', '故事没有停在 2020 年。航空旅行回来了，订单也回来了。精密铸件的税前利润，2023 年升到约 15 亿美元，2024 年又涨了两成多，2025 年再涨三成多。', None, '', L25 + '（航空旅行与订单恢复）；' + KREV + '（2023 年 15 亿；2024 年 +24.4%；2025 年 +34.2%）'),
    ('c6b', 'ch6', '按这些增幅推算，2025 年，它的税前利润约 25 亿美元，比疫情前的 2019 年还多三成多。', None, '', EST + '（2025 ≈ 15 × 1.244 × 1.342 ≈ 25 亿；2019 ≈ 6.5 ÷ 0.355 ≈ 18.3 亿）'),
    ('c6c', 'ch6', '可是，收购前的 2015 财年，它的税前利润就已经有 25 亿。按年报推算，从 2016 年到 2024 年，它没有一年赚到收购前那么多；直到第十年，利润才回到原点。十年里，收入也只多了约 8%。', '可是，收购前的二零一五财年，它的税前利润就已经有二十五亿。按年报推算，从二零一六年到二零二四年，它没有一年赚到收购前那么多；直到第十年，利润才回到原点。十年里，收入也只多了约百分之八。', '', PK + '（税前利润 25.39 亿）；' + EST + '；收入 108 亿 vs 100 亿'),
    ('c6d', 'ch6', '这就是巴菲特说的，高估了它未来平均能赚多少。可口可乐也说明过同一个道理：1998 年，它的市盈率高达 47 倍；那时买入的人，等了整整 16 年，股价才回到那个高点。好公司买贵了，就要用时间来还。', None, '', L20 + '；' + KO),
    ('c6e', 'ch6', '所以，这笔买卖错在价钱，没有错在公司。生意还在，护城河也还在；只是多付的那部分，伯克希尔要用很多年偏低的回报来消化。', None, '', L20 + '；' + L25),
    # ---------------------------------------------------------------- 第七章
    ('c7a', 'ch7', '从精密铸件这笔买卖里，至少能带走三件事。', None, '', '本片总结'),
    ('c7b', 'ch7', '第一，护城河决定一门生意能不能长期赚钱，价格决定你的回报有多少。再宽的护城河，也弥补不了买贵的价钱。', None, '', L15 + '（“a business with terrific economics can be a bad investment if it is bought at too high a price”）'),
    ('c7c', 'ch7', '第二，周期行业要按好坏年景的平均来估，别把景气的年份当成常态。巴菲特就错在，把它正常年份的利润估高了。', None, '', L20 + '（“too optimistic about PCC’s normalized profit potential”）'),
    ('c7d', 'ch7', '第三，错了就认，并说清楚错在哪。巴菲特没有把账推给疫情，他写的是：没有人误导我。', None, '', L20 + '（“No one misled me in any way”）'),
    ('c7e', 'ch7', '好公司，也要买在好价格上。', None, '', '伯克希尔 1989 年致股东信'),
    # ---------------------------------------------------------------- 下期预告
    ('p1', 'ch7', '在 2015 年的股东信里，巴菲特把多尼根和另一位经理人并称“各自行当里的达·芬奇”。另一位，来自以色列的刀具公司伊斯卡。', None, '', L15 + '（“Each is the da Vinci of his craft.”）'),
    ('p2', 'ch7', '2005 年，伊斯卡的董事长给巴菲特写了一封一页多的信，开头是：我写信，是想向您介绍伊斯卡。', None, '', '伯克希尔 2006 年致股东信（“I am writing to introduce you to ISCAR”）'),
    ('p3', 'ch7', '下一期：伊斯卡。同样是工业里的精密活儿，这一次，是卖家自己找上门。巴菲特第一次收购总部在美国以外的公司，为什么选了它？', None, '', '伯克希尔 2006 年致股东信（“having never bought a business based outside of the U.S.”）'),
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
    _r = (_l[3] or _l[2]).replace('CEO', 'C E O').replace('GE', 'G E')
    if _r != (_l[3] or _l[2]): LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])


# 多音字与易误读处：字幕照原文，朗读文本用同音字（用户要求：“同行”读 tóng háng）
POLY = [('同行', '同航'), ('这一行', '这一航'), ('行当', '航当'), ('怀曼-戈登', '怀曼戈登'), ('用时间来还', '用时间来环'), ('周期行业', '周期航业')]
for _k, _l in enumerate(LINES):
    _r = _l[3] or _l[2]
    for a, b in POLY: _r = _r.replace(a, b)
    if _r != (_l[3] or _l[2]): LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])

DROPPED = {}

SOT_SRC = ''
SOTS = {}

QUOTES = {
    'qpaid': ('That year, Berkshire purchased Precision Castparts (“PCC”), and I paid too much for the company.',
              '那一年，伯克希尔买下了精密铸件，而我为这家公司付的钱太多了。', 'Warren Buffett · 2020 Letter to Shareholders'),
    'qfine': ('In purchasing PCC, Berkshire bought a fine company – the best in its business.',
              '买下精密铸件，伯克希尔买到的是一家好公司——同行里最好的。', 'Warren Buffett · 2020 Letter to Shareholders'),
    'qadmire': ('I’ve admired PCC’s operation for a long time. For good reasons, it is the supplier of choice for the world’s aerospace industry.',
                '我欣赏精密铸件的经营已经很久了。它成为全世界航空业首选的供应商，是有充分理由的。', 'Warren Buffett · Acquisition announcement (Aug 10, 2015)'),
    'qdavinci': ('The two men transform very ordinary raw materials into extraordinary products … Each is the da Vinci of his craft.',
                 '他们能把很普通的原材料，变成非凡的产品……各自是本行里的达·芬奇。', 'Warren Buffett · 2015 Letter to Shareholders'),
    'qfair': ('It’s far better to buy a wonderful company at a fair price than a fair company at a wonderful price.',
              '以合理的价格买入一家出色的公司，远胜于以便宜的价格买入一家平庸的公司。', 'Warren Buffett · 1989 Letter to Shareholders'),
    'qmisled': ('No one misled me in any way – I was simply too optimistic about PCC’s normalized profit potential.',
                '没有任何人误导我——我只是对精密铸件在正常年份的盈利能力太乐观了。', 'Warren Buffett · 2020 Letter to Shareholders'),
    'qerror': ('PCC is far from my first error of that sort. But it’s a big one.',
               '这远不是我第一次犯这类错误。但这一次犯得很大。', 'Warren Buffett · 2020 Letter to Shareholders'),
    'qdavinci2': ('Each is the da Vinci of his craft.', '各自是本行里的达·芬奇。', 'Warren Buffett · 2015 Letter to Shareholders'),
    'qiscar': ('I am writing to introduce you to ISCAR.', '我写信，是想向您介绍伊斯卡。', 'Eitan Wertheimer · quoted in Buffett’s 2006 Letter'),
}
