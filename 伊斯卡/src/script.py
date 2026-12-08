"""第二季第五期《一封来信——巴菲特与伊斯卡》旁白脚本（单一事实来源：字幕 = text，TTS 朗读 = say 或 text）。

定稿见 视频脚本.md（用户 2026-12-08 确认开工）；口径见 research/核实笔记.md。
一手来源：伯克希尔 1983、2006–2014 年致股东信，伯克希尔 2006-05-05 新闻稿，伯克希尔 2013、2016–2025 年 10-K，
山特维克 2024 年年报；报道：Globes（2006-05-07、2006-07-17、2013-05-01）、ISRAEL21c（2006-09-25）、
Ynet / Reuters（2006-09-18）、Times of Israel（2022-04-04）；Wikipedia（斯特夫·韦特海默、特芬工业园）。
大师原话：只用屏幕引语卡（股东信原文）。本期不做前几期回顾（用户要求）。
旁白只用豆包刘飞音色，按章整录；开场直接入题；片尾预告下一期（内布拉斯加家具城）。
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cnnum import to_reading

TITLE = ('一封来信', '巴菲特与伊斯卡')
TITLE_EN = 'A LETTER FROM ISRAEL'
SEASON = ''
CHAPTERS = [
    ('hook', None, None),
    ('ch1', '一封来信', 'THE LETTER'),
    ('ch2', '一家什么样的公司', 'WHAT IT MAKES'),
    ('ch3', '护城河：让客户多赚钱', 'THE MOAT'),
    ('ch4', '战火与危机', 'WAR AND CRISIS'),
    ('ch5', '这笔账', 'THE NUMBERS'),
    ('ch6', '为什么是它', 'WHY ISCAR'),
    ('ch7', '带走什么', 'WHAT TO TAKE AWAY'),
]

L06 = '伯克希尔 2006 年致股东信'
L83 = '伯克希尔 1983 年致股东信'
BRK = '伯克希尔新闻稿（2006-05-05）'
K = '伯克希尔 10-K（2016–2025 年，制造业板块 IMC 描述）'
SV = '山特维克 2024 年年报'
I21 = 'ISRAEL21c（2006-09-25）'
TOI = 'Times of Israel（2022-04-04）'
WS = 'Wikipedia：Stef Wertheimer'

LINES = [
    ('h1', 'hook', '2005 年 10 月 25 日，巴菲特收到一封一页多的信。写信的人，他此前一无所知。', None, '', L06 + "（“On October 25, 2005, I received a 1¼-page letter from someone of whom I knew nothing”）"),
    ('h2', 'hook', '信的开头是：我写信，是想向您介绍伊斯卡。', None, '', L06 + "（“I am writing to introduce you to ISCAR”）"),
    ('h3', 'hook', '伊斯卡是以色列的一家刀具公司。八个多月后，伯克希尔花 40 亿美元，买下了它八成的股份。巴菲特说，这是他第一次买下总部在美国以外的公司。', None, '', L06 + "（80%、40 亿美元；“having never bought a business based outside of the U.S.”）"),
    ('h4', 'hook', '交易完成刚好一周，以色列和黎巴嫩真主党之间爆发战争。一个多月里，四千多枚火箭弹落在以色列北部；伊斯卡的总部特芬，就在北部，离黎巴嫩边境不远。', None, '', I21 + "（四千多枚火箭弹落在以色列北部；特芬离边境不远）；战争 2006-07-12 开始；交割 07-05（2006 年致股东信）"),
    ('h5', 'hook', '一封陌生人的来信，一家离战火不远的工厂。一向谨慎的巴菲特，第一次收购总部在美国以外的公司，为什么选了它？这 40 亿美元，又买得值不值？', None, '', "本片设问"),
    ('c1a', 'ch1', '写信的人叫埃坦·韦特海默，是伊斯卡的董事长。信里说，伊斯卡的刀具生意，做到了 61 个国家。', None, '', L06 + "（Eitan Wertheimer, chairman；61 个国家）"),
    ('c1b', 'ch1', '接着，他谈到家族的打算：像很多大家族企业一样，他们一直在考虑传承和所有权的问题，也为伊斯卡的将来想了很多。', None, '', L06 + "（“like many large family businesses … generational and ownership issues”）"),
    ('c1c', 'ch1', '他们的结论是：伯克希尔，会是伊斯卡理想的归宿。', None, '', L06 + "（“Berkshire Hathaway would be the ideal home for ISCAR”）"),
    ('c1d', 'ch1', '为什么是伯克希尔？巴菲特早在 1983 年就写明：不管出价多高，伯克希尔都无意卖掉旗下任何一家好企业。对一个正在考虑传承的家族来说，这意味着公司卖出去以后，不会再被转手。', None, '', L83 + "（“regardless of price, we have no interest at all in selling any good businesses”）"),
    ('c1e', 'ch1', '巴菲特后来写道：这封信，让公司的质量和管理层的品格，跃然纸上。', None, '', L06 + "（“made the quality of the company and the character of its management leap off the page”）"),
    ('c1f', 'ch1', '2005 年 11 月，埃坦带着 CEO 雅各布·哈帕兹和财务总监丹尼·戈德曼来到奥马哈。谈了几个小时，巴菲特就认定：这是一群能干又可以托付的经理人，公司卖掉以后，他们会像从前一样全力经营。', None, '', L06 + "（2005 年 11 月奥马哈；Jacob Harpaz、Danny Goldman；能干、可托付，卖后同样努力）"),
    ('c1g', 'ch1', '剩下的难处在巴菲特自己。他买过不少外国股票，却从没买过总部在美国以外的公司。所以他先补课，把税务和司法管辖上的问题弄清楚。', None, '', L06 + "（外国股票 vs 外国公司；“tax and jurisdictional issues”）"),
    ('c1h', 'ch1', '2006 年 5 月，双方宣布交易，给伊斯卡的估值是 50 亿美元。7 月 5 日交割：伯克希尔付 40 亿美元，拿下八成；剩下两成留在韦特海默家族手里，巴菲特称他们是宝贵的合伙人。', None, '', BRK + "（估值 50 亿美元）；" + L06 + "（7 月 5 日，40 亿美元，80%；“valued partners”）"),
    ('c2a', 'ch2', '伊斯卡的故事，要从埃坦的父亲斯特夫说起。斯特夫 1926 年生在德国，1937 年，为了躲避纳粹，随家人移居当时由英国托管的巴勒斯坦。', None, '', WS + "（1926 年生于德国基彭海姆；1937 年移居英国托管的巴勒斯坦）"),
    ('c2b', 'ch2', '1952 年，他在以色列北部的纳哈里亚，自家旁边的一间小棚子里，开了一家做金属加工和刀具的小作坊，取名伊斯卡。', None, '', WS + "（1952 年纳哈里亚自家旁的小棚子）"),
    ('c2c', 'ch2', '1982 年，伊斯卡搬进斯特夫在加利利山区建起的特芬工业园。', None, '', WS + "（1982 年特芬工业园）"),
    ('c2d', 'ch2', '在儿子埃坦的带领下，伊斯卡从以色列走向欧洲、亚洲和美洲，成了一家精密切削刀具公司；1995 年，埃坦出任 CEO。', None, '', TOI + "（埃坦 1995 年起任 CEO；扩张至欧洲、亚洲、美洲）"),
    ('c2e', 'ch2', '伊斯卡卖的是什么？是装在机床上的小刀片。刀片用碳化钨硬质合金做成，夹在钢制的刀杆上，用来车削、铣削、钻孔、切槽，加工各种金属零件。', None, '', K + "（IMC：硬质合金刀片、钢制刀杆；车削、铣削、钻孔、切槽）"),
    ('c2f', 'ch2', '刀片在加工中会磨损，用完就得换新的。巴菲特说，这是和昂贵的大型机床配套使用的小型消耗性刀具。', None, '', L06 + "（“small, consumable cutting tools that are used in conjunction with large and expensive machine tools”）"),
    ('c2g', 'ch2', '这些刀片，占了伊斯卡销售额和利润的大部分。它的客户主要是跨国大企业，分布在汽车、航空航天、工程和机械等行业。', None, '', K + "（刀片占销售额和利润的大部分；跨国客户：汽车、航空航天、工程、机械）"),
    ('c2h', 'ch2', '严格说，伯克希尔买下的是伊斯卡所属的集团 IMC，旗下还有韩国的特固克、英格索尔等品牌。巴菲特早年一直把整个集团叫作伊斯卡，本片也沿用这个叫法。', None, '', K + "（IMC 旗下 ISCAR、TaeguTec、Ingersoll 等）；伯克希尔 2014 年致股东信（“IMC (I’ve called it Iscar)”）"),
    ('c2i', 'ch2', '按伯克希尔的年报，IMC 是全球三大跨国硬质合金刀具制造商之一。', None, '', K + "（“one of the three largest multinational manufacturers of consumable carbide cutting tools”）"),
    ('c3a', 'ch3', '刀片是个小东西，伊斯卡凭什么把它做成一门大生意？先看客户怎么算账。', None, '', "本章设问"),
    ('c3b', 'ch3', '伊斯卡的主要对手之一、瑞典的山特维克，在年报里写过：对客户来说，刀具只占总制造成本的一小部分，却对生产效率和质量影响很大。', None, '', SV + "（刀具占总制造成本一小部分，却对生产效率和质量影响很大）"),
    ('c3c', 'ch3', '山特维克把伊斯卡列为高端市场的主要对手。它还写道：在高端市场，拉开差距的是服务和解决方案；中端市场对价格更敏感，要的服务也少。', None, '', SV + "（高端市场主要对手含 IMC（ISCAR）；高端靠服务和解决方案，中端更看价格）"),
    ('c3d', 'ch3', '巴菲特把伊斯卡的生意说得更透：他们不断开发新刀具，让客户的机床更有效率。结果是，伊斯卡赚钱，是因为它让客户赚到了更多的钱。', None, '', L06 + "（“makes money because it enables its customers to make more money”）"),
    ('c3e', 'ch3', '他说，要持续成功，没有比这更好的配方了。', None, '', L06 + "（“There is no better recipe for continued success.”）"),
    ('c3f', 'ch3', '让客户多赚钱，靠的是两样东西。一是刀片本身：伊斯卡每条产品线都有几百种刀片，都是针对客户的技术要求、为提高效率而设计的。二是工程师：它的销售网络遍布几乎每一个主要的制造业中心，配的是技术娴熟的工程师。', None, '', K + "（每条产品线数百种刀片，针对客户技术要求、为提高效率设计；销售网络与工程师遍布主要制造业中心）"),
    ('c3g', 'ch3', '一门生意的优势算不算护城河，要过两道关：优势是不是真的？对手能不能学得来？', None, '', "护城河两关（宪章一·9）"),
    ('c3h', 'ch3', '第一关，看最难的年份。2009 年，制造业一片低迷。巴菲特写道：全球另外两家领先的小型刀具商都很艰难，大半年都在亏损；伊斯卡的业绩虽然比 2008 年大幅下滑，却始终保持盈利。', None, '', "伯克希尔 2009 年致股东信（另外两家领先的小型刀具商大半年亏损；伊斯卡始终盈利）"),
    ('c3i', 'ch3', '2010 年，伊斯卡的利润增长 159%，巴菲特说，表现远远好过它的主要对手。2011 年他又写道：伊斯卡的销售增长和整体表现，在行业里独一无二。', None, '', "伯克希尔 2010 年致股东信（+159%）；2011 年致股东信（“unique in its industry”）"),
    ('c3j', 'ch3', '第二关，对手学得来吗？这一行有几百家厂商，不缺实力雄厚的跨国公司，机床和原料在市场上都买得到。可在同一场低谷里，有的领先同行在亏损，伊斯卡照样赚钱；复苏的时候，它也跑在前面。', None, '', K + "（数百家竞争者，含多家大型跨国公司）；伯克希尔 2009–2011 年致股东信"),
    ('c3k', 'ch3', '差别在哪？巴菲特的回答很直白：这门生意本身没有什么魔法，魔法来自经营它的人。', None, '', L06 + "（“It’s a business without magic except for that imparted by the people who run it.”）"),
    ('c3l', 'ch3', '几百种刀片背后的研发，遍布各地的工程师队伍，都是几十年一点点攒起来的，不是对手砸钱就能马上复制的。', None, '', K + "（研发与工程师网络）；本片归纳"),
    ('c3m', 'ch3', '所以，伊斯卡的护城河不是天生的垄断，而是一种要不断加固的优势：靠一代代经理人持续开发新刀具，一年年守住。', None, '', "本片结论"),
    ('c4a', 'ch4', '再回到 2006 年夏天，战争刚打响的那几天。', None, '', "时间回拨"),
    ('c4b', 'ch4', '7 月 17 日，伊斯卡的 CEO 哈帕兹对以色列《环球报》说：原则上，我们在全世界的布局，就是为了即使以色列或别处的生产不得不停下来，客户也感觉不到变化。', None, '', "Globes 2006-07-17（哈帕兹：全球布局使客户感受不到变化）"),
    ('c4c', 'ch4', '8 月 14 日停火。9 月，巴菲特、芒格和五位伯克希尔的同事飞到以色列，参观伊斯卡。这是巴菲特第一次去以色列。', None, '', I21 + "（8 月 14 日停火；巴菲特、芒格和五位同事访问）；Ynet / Reuters 2006-09-18（首次访问以色列）"),
    ('c4d', 'ch4', '访问特芬时，巴菲特说：这是我这辈子见过的最令人印象深刻的企业之一。芒格说：这是世界上伟大的公司之一。', None, '', "Ynet / Reuters 2006-09-18（“one of the most impressive businesses”）；" + I21 + "（芒格原话）"),
    ('c4e', 'ch4', '回去后，他在股东信里写道：我们每一个人，都从没对哪一家企业这么佩服过。在伊斯卡，就像在整个以色列，头脑和干劲随处可见。', None, '', L06 + "（“never been more impressed with any operation … brains and energy are ubiquitous”）"),
    ('c4f', 'ch4', '接下来，伊斯卡一路扩张。2007 年秋天，巴菲特去看了它在韩国大邱的工厂；那年年底，伊斯卡在中国大连开了一座大厂。', None, '', "伯克希尔 2007 年致股东信（韩国工厂；大连）"),
    ('c4g', 'ch4', '巴菲特这样解释：做刀片的原料是钨，伊斯卡用的钨产自中国。几十年来，伊斯卡把钨运到以色列，用头脑把它变成值钱得多的东西；现在，等于把头脑搬到了钨的身边。', None, '', "伯克希尔 2007 年致股东信（“moved the brains to the tungsten”）"),
    ('c4h', 'ch4', '2008 年 11 月，全球经济正在崩塌。伊斯卡却在这时出手，买下了日本的刀具大厂泰珂洛。', None, '', "伯克希尔 2008 年致股东信（2008 年 11 月收购泰珂洛）"),
    ('c4i', 'ch4', '在 2009 年的股东信里，巴菲特写道：什么都挡不住伊斯卡，不管是战争、衰退，还是竞争对手。', None, '', "伯克希尔 2009 年致股东信（“Nothing stops Israel-based Iscar – not wars, recessions or competitors.”）"),
    ('c4j', 'ch4', '2011 年 3 月，海啸袭击日本东北部沿海，泰珂洛损失惨重；可这一年，泰珂洛的销售额仍然创了新高。那年 11 月，巴菲特去了泰珂洛在福岛县磐城的工厂。', None, '', "伯克希尔 2011 年致股东信（海啸；泰珂洛销售创新高；11 月访问磐城）"),
    ('c5a', 'ch5', '那么，40 亿美元买对了吗？伯克希尔不单独公布伊斯卡的利润金额，但有三笔账看得清楚。', None, '', K + "（IMC 利润不单独披露）"),
    ('c5b', 'ch5', '第一笔：2011 年，伊斯卡和 BNSF 铁路、中美能源、路博润、马蒙一起，被巴菲特列为伯克希尔除保险以外最赚钱的五家公司，五家的利润都创了新高。此后几年，他一直称它们为“五大引擎”。', None, '', "伯克希尔 2011 年致股东信（除保险外最赚钱的五家，均创新高）；2012–2014 年致股东信（“Powerhouse Five”）"),
    ('c5c', 'ch5', '第二笔：韦特海默家族手里有一份卖出期权，可以要求伯克希尔买下他们剩下的两成。2013 年，家族行使了这份期权，作价 20.5 亿美元。', None, '', "伯克希尔 2013 年致股东信（put option）；伯克希尔 2013 年 10-K（2013-04-29，20.5 亿美元）"),
    ('c5d', 'ch5', '按这个价钱推算，伊斯卡整体值约 102.5 亿美元，大约是 2006 年 50 亿估值的两倍。七年，翻了一番。', None, '', "本片推算：20.5 亿 ÷ 20% = 102.5 亿；Globes 2013-05-01（约两倍）"),
    ('c5e', 'ch5', '巴菲特说：从我们为剩下股份付的价钱，你们就能猜到，这七年 IMC 增长得非常可观。', None, '', "伯克希尔 2013-05-01 声明，路透报道（“As you can surmise from the price we’re paying for the remaining interest, IMC has enjoyed very significant growth over the last seven years”）"),
    ('c5f', 'ch5', '第三笔：据报道，2005 年伊斯卡的销售额超过 10 亿美元；到 2025 年，IMC 的收入约 41 亿美元，员工一万四千多人，主要工厂分布在 11 个国家。这里面有自己长出来的，也有泰珂洛这样买进来的。', None, '', "Globes 2006-05-07（2005 年销售额超过 10 亿美元）；伯克希尔 2025 年 10-K（收入约 41 亿美元；14,206 名员工；11 个国家）"),
    ('c5g', 'ch5', '2025 年的年报还写着：IMC 很大一部分产品在以色列制造，地区冲突没有对它在以色列的运营造成重大影响。', None, '', "伯克希尔 2025 年 10-K（以色列运营未受重大影响）"),
    ('c6a', 'ch6', '回到开头的问题：巴菲特第一次收购总部在美国以外的公司，为什么选了伊斯卡？', None, '', "回扣开场设问"),
    ('c6b', 'ch6', '第一，生意看得懂。小小的刀片，用完就换；它让客户的机床多干活，让客户多赚钱。', None, '', L06),
    ('c6c', 'ch6', '第二，人靠得住。巴菲特说，收购一家公司时，能得到一位像埃坦、雅各布或丹尼这样的经理人，已经是福气；一下得到三位，就像赢了赛马的“三冠王”。', None, '', "伯克希尔 2008 年致股东信（“Getting three is like winning the Triple Crown.”）"),
    ('c6d', 'ch6', '第三，是卖家自己挑中了伯克希尔。家族要为公司找一个长久的归宿；伯克希尔不卖好企业，原来的经理人也接着经营。', None, '', L06 + "；" + L83),
    ('c6e', 'ch6', '2013 年，埃坦说：巴菲特承诺，只要他在世，伊斯卡就不会离开以色列。这正是父亲斯特夫一直的梦想：一家在以色列制造、在以色列成长、为以色列创造就业的公司。', None, '', "Globes 2013-05-01（埃坦：巴菲特承诺在世时伊斯卡不离开以色列；斯特夫的梦想）"),
    ('c6f', 'ch6', '写信的埃坦，2022 年因病去世，终年 70 岁；创始人斯特夫，2025 年去世，终年 98 岁；读信的巴菲特，2026 年 12 月 1 日去世。', None, '', TOI + "（埃坦 70 岁）；" + WS + "（2025-03-26，98 岁）；伯克希尔公告 2026-12-01"),
    ('c6g', 'ch6', '如今，伊斯卡的总部，仍在斯特夫当年在加利利山区建起的特芬工业园里。', None, '', "伯克希尔 2025 年 10-K（IMC 总部：以色列特芬）"),
    ('c7a', 'ch7', '从伊斯卡这笔买卖里，至少能带走三件事。', None, '', "本片归纳"),
    ('c7b', 'ch7', '第一，好生意的道理可以很朴素：帮客户多赚钱，客户才会一直回来买。', None, '', "本片归纳"),
    ('c7c', 'ch7', '第二，买公司就是选人。这笔交易里，巴菲特最看重的，是经理人值不值得托付。', None, '', "本片归纳"),
    ('c7d', 'ch7', '第三，跨出熟悉的领域，先补课。第一次买总部在美国以外的公司，他先把税务和司法管辖上的问题弄清楚，再出手。', None, '', L06),
    ('c7e', 'ch7', '一封陌生人的来信，换来一笔 40 亿美元的交易。靠的是写信人的公司够好，也靠收信人几十年攒下的信誉。', None, '', "本片归纳"),
    ('p1', 'ch7', '伊斯卡，是主人自己找上门来。还有一家公司，是巴菲特自己走进店里去谈的。', None, '', L83 + "（内布拉斯加家具城）"),
    ('p2', 'ch7', '1983 年 8 月 30 日，他生日那天，带着一份一页多的收购提议书，走进了奥马哈的内布拉斯加家具城。没有审计，也没有盘点存货。', None, '', L83 + "（1983-08-30 生日，一页多提议书，无审计、无存货盘点）"),
    ('p3', 'ch7', '下一期：内布拉斯加家具城。一位初到美国时一句英语都不会的移民，凭什么让巴菲特说：宁可和灰熊摔跤，也不愿和她的家族竞争？', None, '', L83 + "（“I’d rather wrestle grizzlies than compete with Mrs. B and her progeny”）"),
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
    _r = (_l[3] or _l[2]).replace('CEO', 'C E O').replace('IMC', 'I M C').replace('BNSF', 'B N S F')
    if _r != (_l[3] or _l[2]): LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])


# 多音字与易误读处：字幕照原文，朗读文本用同音字（用户要求：“同行”读 tóng háng）
POLY = [('同行', '同航'), ('这一行', '这一航'), ('行业', '航业'), ('车削', '车消'), ('铣削', '洗消'), ('切削', '切消')]
for _k, _l in enumerate(LINES):
    _r = _l[3] or _l[2]
    for a, b in POLY: _r = _r.replace(a, b)
    if _r != (_l[3] or _l[2]): LINES[_k] = (_l[0], _l[1], _l[2], _r, _l[4], _l[5])

DROPPED = {}

SOT_SRC = ''
SOTS = {}

QUOTES = {
    'qintro': ('I am writing to introduce you to ISCAR.',
               '我写信，是想向您介绍伊斯卡。', 'Eitan Wertheimer · quoted in Buffett’s 2006 Letter'),
    'qhome': ('Berkshire Hathaway would be the ideal home for ISCAR.',
              '伯克希尔，会是伊斯卡理想的归宿。', 'Eitan Wertheimer · quoted in Buffett’s 2006 Letter'),
    'qleap': ('[The letter] made the quality of the company and the character of its management leap off the page.',
              '这封信，让公司的质量和管理层的品格，跃然纸上。', 'Warren Buffett · 2006 Letter to Shareholders'),
    'qrecipe': ('ISCAR makes money because it enables its customers to make more money. There is no better recipe for continued success.',
                '伊斯卡赚钱，是因为它让客户赚到了更多的钱。要持续成功，没有比这更好的配方了。', 'Warren Buffett · 2006 Letter to Shareholders'),
    'qmagic': ('It’s a business without magic except for that imparted by the people who run it.',
               '这门生意本身没有什么魔法，魔法来自经营它的人。', 'Warren Buffett · 2006 Letter to Shareholders'),
    'qimpressed': ('We – and I mean every one of us – have never been more impressed with any operation.',
                   '我们每一个人，都从没对哪一家企业这么佩服过。', 'Warren Buffett · 2006 Letter to Shareholders'),
    'qnothing': ('Nothing stops Israel-based Iscar – not wars, recessions or competitors.',
                 '什么都挡不住伊斯卡，不管是战争、衰退，还是竞争对手。', 'Warren Buffett · 2009 Letter to Shareholders'),
    'qgrowth': ('As you can surmise from the price we’re paying for the remaining interest, IMC has enjoyed very significant growth over the last seven years.',
                '从我们为剩下股份付的价钱，你们就能猜到，这七年 IMC 增长得非常可观。', 'Warren Buffett · Berkshire statement, May 1, 2013'),
    'qtriple': ('Getting three is like winning the Triple Crown.',
                '一下得到三位，就像赢了赛马的“三冠王”。', 'Warren Buffett · 2008 Letter to Shareholders'),
}
