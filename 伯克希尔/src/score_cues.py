"""配乐：授权音乐按叙事剪辑、卡点（不循环、不重复用同一段）。
曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，片尾文档署名。源文件在 work/music_src/（不入库）。
· cue(曲, 起, 止, (时间线 T, 曲中 τ))：曲子的 τ 处落在 T；hit=True 时先在 τ 附近 ±0.7 秒找到真正的起音，再对到 T，重拍前留 0.42 秒静默；
· 每段单独对齐响度（lufs）：揭晓处 −17～−18，叙述处 −20～−21，引语与原声底下 −24～−26；
· 动机：Long Road Ahead（A、B 两版）= “两个人一辈子走的那条路”：片名、芒格画图纸、两个人的答案、鲜花盛开、尾声那扇门和片尾各出现一段，乐句不重复。
python3 src/score_cues.py WORK [起-止秒]
"""
import os, sys, json, subprocess, functools
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import S, E, WT, CH, SEG, TL
WORK = 'work'; SRC = ['work/music_src']; SR = 48000
KM = ('Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com')
T_ = dict(water='Water Prelude', plans='Plans in Motion', serene='Serene', longb='Long Road Ahead B', day='Daybreak', think='Thinking Music', vision='Vision of Persistence', meantone='Impromptu in Quarter Comma Meantone', pam='Pamgaea',
          sea='With the Sea', fallen='For the Fallen', majestic='Majestic Hills', remin='Reminiscing', march='March of the Mind', smoking='Smoking Gun', dreams='Dreams Become Real', rynos='Rynos Theme', unans='Unanswered Questions',
          comfy='Comfortable Mystery', hidden='Hidden Agenda', hand='Hand Balance Redux', arcadia='Arcadia', touch1='Touching Moments One - Pulse', touch2='Touching Moments Two - Higher', touch5='Touching Moments Five - Circle', frost='Frost Waltz',
          crisis='Crisis', parting='The Parting', colossus='Colossus', night='Night Vigil', era='End of the Era', ghost='Ghostpocalypse - 3 Road of Trials', stages='Stages of Grief',
          longa='Long Road Ahead', rising='Rising Tide', shen='Shenyang', ferret='Industrious Ferret', light='Light Thought var 1', medit='Meditation Impromptu 01', medit2='Meditation Impromptu 02', descent='The Descent', overheat='Overheat', inspired='Inspired', persp='Perspectives', tech='Tech Live', atrest='At Rest', virt='Virtutes Instrumenti', clean='Clean Soul',
          vale='Ascending the Vale', bitter='Bittersweet', dark='Dark Times', dreamer='Dreamer', echoes='Echoes of Time v2', envision='Envision', gymno='Gymnopedie No 1', heart='Heartbreaking', kalimba='Kalimba Relaxation Music', dawn='Lightless Dawn', move='Movement Proposition', ossuary='Ossuary 5 - Rest', beauty='Beauty Flow', balance='Finding the Balance', haze='Deep Haze', eastern='Eastern Thought', anguish='Anguish')
TRACKS = {k: (v + '.mp3',) + KM for k, v in T_.items()}
def path(n): return next(p for p in (os.path.join(d, TRACKS[n][0]) for d in SRC) if os.path.exists(p))
@functools.lru_cache(None)
def wav(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path(n), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def snap(n, t, w=1.6):
    """τ 附近最像“重拍”的起音：前 60 毫秒低、后 0.4 秒响；离指定处越远扣分越多"""
    a = max(int((t - w) * SR), 4800); x = wav(n)[a - 4800:int((t + w + .5) * SR)].mean(1); h = 240; p = np.add.reduceat(x[:len(x) // h * h] ** 2, np.arange(0, len(x) // h * h, h)) / h; c = np.concatenate([[0], np.cumsum(p)]); f = lambda i, k: 10 * np.log10((c[i + k] - c[i]) / k + 1e-7)
    best = max(range(20, len(p) - 82), key=lambda i: min(f(i, 8) - f(i - 10, 9), 14) + 1.1 * f(i, 80) + .3 * f(i, 12) - 1.2 * abs((i - 20) * h / SR + a / SR - t))
    return a / SR + (best - 20) * h / SR
USED = []
CUES, HITS, ERR, G = [], [], [], .42
def cue(n, Ta, Tb, anchor, fi=.4, fo=.6, hit=False, lufs=-21, arc=None):      # arc：[(时间, dB)…]，平的曲子按句意推一把
    T, t = anchor
    if hit: t = snap(n, t); HITS.append(round(T, 3)); Ta = T - .03; fi = .012
    ta, tb = t - (T - Ta), t + (Tb - T); D = len(wav(n)) / SR
    if tb > D + 1.5: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 超出全长 {D:.1f}')
    for c in CUES:
        if c['n'] == n and min(c['tb'], tb) - max(c['ta'], ta) > .6: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 与 T{c["Ta"]:.1f} 的 {c["ta"]:.1f}–{c["tb"]:.1f} 重复')
    CUES.append(dict(n=n, Ta=Ta, Tb=Tb, ta=ta, tb=tb, fi=fi, fo=fo, lufs=lufs, hit=hit, T=T, arc=arc))
def score():
    """一行一段：(时刻, 曲, 响度, 重拍?, 曲中起点)。每段到下一段为止；下一段是重拍时，先收干净、留 0.42 秒静默"""
    W = WT; c = lambda k: CH[k][0]
    return [
    # 开场：一间老纺织厂 → 少了八分之一（落空）→ 赌气 → 鼓声前抽空 → 万亿（顶点）→ 告别 → 设问 → 片名
    (.1, 'night', -21, 0, 60), (W('h2', '每股'), 'stages', -18, 1, None), (S('h3') - .1, 'crisis', -19.5, 0, 2), (W('h3', '斯坦顿丢了'), 'crisis', -18, 1, 40), (S('h4') + .2, 'serene', -25, 0, 62),
    (S('h5') - .1, 'rising', -19.5, 0, 1.2), (W('h5', '一点三万亿'), 'rising', -17, 1, 95), (S('h6') - .2, 'gymno', -22, 0, 8), (W('h6', '直到今天'), 'gymno', -20, 0, 40), (S('h7') - .1, 'longa', -20, 0, 20), (c('title'), 'longa', -14.5, 1, 105.5),
    # 一 最后一口烟：机器声一样的脉动 → 烟头（俏皮）→ 一步步算账 → 收购价来了 → 少八分之一 → 三万美元换了主人 → 追上汽车的狗
    (c('ch1'), 'overheat', -19.5, 1, None), (S('c1b') - .1, 'comfy', -21, 0, 30), (W('c1b', '巴菲特打过'), 'ferret', -20.5, 0, 3), (S('c1c') - .1, 'ferret', -20.5, 0, None), (W('c1c', '二十块多'), 'ferret', -19, 1, None), (S('c1d') - .1, 'plans', -20.5, 0, 28),
    (S('c1e') - .1, 'plans', -20, 0, None), (W('c1e', '少了八分'), 'stages', -18, 1, 55), (S('c1f') - .1, 'unans', -21.5, 0, 4), (W('c1f', '还不到三万'), 'unans', -19.5, 1, None), (S('c1g') - .1, 'march', -20.5, 0, 40), (W('c1g', '这时候'), 'march', -19, 1, 120), (S('c1h') + .9, 'bitter', -23, 0, 10), (S('c1i'), 'smoking', -18.5, 1, 13),
    # 二 漏水的船：短暂的亮 → 十八年 → 四条理由 → 踮脚的人 → 三十亿打水漂 → 关厂（低）→ 二十六美元 → 换船
    (c('ch2'), 'water', -20, 1, 20), (S('c2b') - .1, 'water', -21.5, 0, None), (S('c2c'), 'dark', -19, 1, 8), (S('c2d') - .1, 'hand', -20.5, 0, 78), (W('c2d', '最后都变成'), 'hand', -18.5, 1, None), (S('c2e') - .1, 'think', -23, 0, 5), (S('c2f') - .1, 'colossus', -20, 0, 14), (W('c2f', '折算下来'), 'colossus', -18.5, 1, 100),
    (S('c2g') - .1, 'hidden', -20.5, 0, 20), (S('c2h') - .2, 'parting', -20.5, 0, 22), (W('c2i', '一九八一年') - .2, 'march', -21, 0, 60), (W('c2i', '二十六美元'), 'stages', -18, 1, 80), (S('c2j') - .1, 'sea', -23, 0, 4), (S('c2k') - .1, 'sea', -19.5, 1, 100),
    # 三 查理的图纸：两个少年 → 一句“这个决定很蠢” → 图纸（动机）→ 一盒糖（暖）→ 十九亿 → 原声 → 发问
    (c('ch3'), 'remin', -20, 1, 19), (S('c3b') - .1, 'remin', -21, 0, None), (W('c3b', '这个决定'), 'stages', -18.5, 1, 30), (S('c3c') - .2, 'longb', -22.5, 0, 2), (W('c3c', '换句话说'), 'longb', -20, 1, 26), (S('c3d') - .1, 'majestic', -19, 1, 2.4), (S('c3e') - .1, 'medit', -23.5, 0, 6),
    (S('c3f') - .1, 'touch5', -20.5, 0, 4), (W('c3f', '三千万'), 'touch5', -19.5, 1, None), (S('c3g') - .1, 'touch5', -20.5, 0, None), (W('c3g', '只有四千万'), 'day', -18, 1, 70.8), (S('c3h') - .1, 'light', -20.5, 0, 1), (W('c3h', '还有一样'), 'light', -21, 0, None), (S('sot_pricing') - .3, 'atrest', -28, 0, 20), (S('c3i') - .1, 'virt', -18.5, 1, 120),
    # 四 下一块钱：十五分钟（轻快）→ 旧船拆下的木板 → 一池水 → 一千七百八十五亿 → 规矩 → 钱往奥马哈流 → 一毛钱 → 189 家 → 六万一千 → 一千亿的代价
    (c('ch4'), 'pam', -20, 1, 1), (W('c4a', '十五分钟'), 'pam', -18.5, 1, None), (W('c4a', '合同一页半'), 'pam', -20.5, 0, None), (S('c4b') - .1, 'inspired', -20.5, 0, 2), (W('c4b', '搬到别的'), 'inspired', -19, 1, None), (S('c4c') - .1, 'clean', -21.5, 0, 60), (S('c4d') - .1, 'rising', -19.5, 0, 130), (W('c4d', '一千七百八十五亿'), 'rising', -17, 1, 170),
    (S('c4e') - .1, 'comfy', -21, 0, 70), (W('c4e', '三百二十亿'), 'comfy', -18.5, 1, 130), (S('c4f') - .1, 'balance', -20, 0, 2), (W('c4f', '下一块钱'), 'balance', -19, 1, None), (S('c4g') - .1, 'balance', -23, 0, None), (W('c4g', '糖果店赚'), 'balance', -19.5, 1, 100), (S('c4h') - .1, 'meantone', -20.5, 0, 12), (S('c4i') - .1, 'persp', -20.5, 0, 4), (W('c4i', '两百六十八亿'), 'persp', -18.5, 1, None),
    (S('c4j') - .1, 'dreams', -20.5, 0, 55), (W('c4j', '六万一千'), 'dreams', -16.5, 1, 160), (S('c4k') - .1, 'heart', -21, 0, 2), (S('c4l') - .1, 'longb', -20, 0, 42), (W('c4l', '而是因为'), 'longb', -18.5, 1, 58),
    # 五 永远的家：发问 → 三条路 → B 太太与伊斯卡（暖）→ 危机里的现金 → 名声（重）→ 承诺 → 变慢 → 四次腰斩 → 一张单子
    (c('ch5'), 'vision', -19.5, 1, 11.8), (S('c5b') - .1, 'medit2', -21, 0, 4), (W('c5b', '第三条路'), 'medit2', -19, 1, None), (S('c5c') - .1, 'touch2', -20, 0, 4), (W('c5c', '四十亿'), 'touch2', -18.5, 1, 100), (S('c5d') - .1, 'touch2', -23.5, 0, 128), (S('c5e') - .1, 'descent', -21, 0, 20), (W('c5e', '二零零八年九月'), 'descent', -19, 1, 62), (W('c5e', '伯克希尔却'), 'ghost', -18, 1, 103.6),
    (S('c5f') - .1, 'think', -20.5, 0, 40), (W('c5f', '让公司赔了钱'), 'anguish', -22, 1, 30), (S('c5g') - .1, 'arcadia', -20.5, 0, 2), (W('c5g', '早在'), 'arcadia', -22, 0, None), (S('c5h') - .1, 'majestic', -20.5, 0, 40), (W('c5h', '几十年攒下'), 'majestic', -18, 1, 155), (S('c5i') - .1, 'echoes', -20.5, 0, 60), (S('c5j') - .1, 'era', -20, 0, 2), (W('c5j', '有四次'), 'era', -17.5, 1, 40), (S('c5k') - .1, 'longa', -20.5, 0, 46),
    # 六 四个条件：四下重拍，一条一下 → 三十年 → 并不存在的油 → 照用 → 四成 → 恐惧与贪婪 → 买贵了 → 东京 → 前三关
    (c('ch6'), 'dawn', -19.5, 1, 170), (W('c6a', '第一'), 'dawn', -19, 1, None), (W('c6a', '第二'), 'dawn', -19, 1, None), (W('c6a', '第三'), 'dawn', -18.5, 1, None), (W('c6a', '第四'), 'dawn', -17.5, 1, None), (S('c6b') - .1, 'kalimba', -22, 0, 60), (S('c6c') - .1, 'kalimba', -20, 0, None), (S('c6d') - .1, 'beauty', -20.5, 0, 2),
    (S('c6e') - .1, 'night', -20.5, 0, 90), (W('c6e', '并不存在'), 'stages', -18.5, 1, 42), (W('c6e', '据报道'), 'smoking', -20.5, 0, 45), (W('c6e', '照用'), 'smoking', -18, 1, 90), (S('c6f') - .1, 'beauty', -20.5, 0, None), (W('c6f', '一九七三年'), 'beauty', -19.5, 1, None), (W('c6f', '二零零九年'), 'rynos', -18.5, 1, 26), (S('c6g') - .1, 'rynos', -23.5, 0, 62), (W('c6g', '难的是'), 'rynos', -19.5, 1, 118),
    (S('c6h') - .1, 'haze', -20, 0, 28), (W('c6h', '将近一百亿'), 'anguish', -18, 1, 75), (W('c6h', '还有做食品'), 'anguish', -21, 0, None), (S('c6i') - .1, 'eastern', -20, 0, 40), (W('c6i', '低得离谱'), 'eastern', -19, 1, None), (W('c6i', '三百五十四亿'), 'eastern', -17.5, 1, 140), (S('c6j') - .1, 'balance', -20, 0, 125),
    # 七 抢不走的生意：发问 → 一块糖 → 五十二年 → 原声 → 八亿一千六百万 → 四条护城河 → 时间是朋友
    (c('ch7'), 'dreamer', -19.5, 1, 2), (S('c7b') - .1, 'dreamer', -20.5, 0, None), (W('c7b', '世界上还有'), 'inspired', -20, 1, 90), (W('c7b', '直到一九八八年'), 'inspired', -20, 0, None), (S('sot_mcoke') - .3, 'atrest', -28, 0, 70), (S('c7c') - .1, 'day', -20.5, 0, 90), (W('c7c', '八亿一千六百万'), 'day', -17.5, 1, 120), (S('c7d') - .1, 'move', -20.5, 0, 3),
    (W('c7d', '一百二十六亿'), 'move', -18, 1, None), (S('c7d2') - .1, 'hidden', -20.5, 0, 60), (W('c7d2', '二零二六年初'), 'hidden', -19.5, 1, None), (S('c7e') - .1, 'shen', -20, 0, 2), (W('c7e', '它们厉害'), 'shen', -19, 1, None), (S('c7f') - .1, 'overheat', -20, 0, 90), (W('c7f', '每赚一块钱'), 'overheat', -19, 1, None), (S('c7g') - .1, 'touch1', -21, 0, 2),
    # 八 靠得住的人：一句老话 → 支票换一句话 → 隔壁开店 → 王传福 → 那个星期六的阿吉特 → 一个对的人
    (c('ch8'), 'medit', -21.5, 1, 45), (S('c8b') - .1, 'remin', -20.5, 0, 50), (W('c8b', '合同里漏了'), 'remin', -20.5, 0, None), (W('c8b', '真的在'), 'crisis', -18.5, 1, 57.5), (S('c8c') - .1, 'shen', -20, 0, 60), (W('c8c', '这是犯傻'), 'shen', -19, 1, None), (W('c8c', '大约九十亿'), 'shen', -17.5, 1, 115), (S('c8d') - .1, 'vale', -20.5, 0, 2), (W('c8d', '一天都没有'), 'vale', -19, 1, None), (S('c8e') - .1, 'vale', -20, 0, None),
    # 九 看得懂的边界：圈 → 吮手指 → 十亿股 → 九十五岁 → 不喜欢它的位置 → 清空 → 不停下来
    (c('ch9'), 'virt', -20, 1, 10), (W('c9a', '巴菲特说'), 'virt', -23, 0, None), (S('c9b') - .1, 'tech', -20.5, 0, 4), (W('c9b', '是我搞砸'), 'stages', -18.5, 1, 96), (W('c9b', '芒格说得'), 'think', -21.5, 0, 75), (S('c9c') - .1, 'tech', -20.5, 0, 50), (W('c9c', '十亿多股'), 'tech', -18, 1, 120), (W('c9c', '九十五岁'), 'tech', -19, 1, None),
    (S('c9d') - .1, 'plans', -20, 0, 70), (W('c9d', '就卖得'), 'plans', -18.5, 1, None), (W('c9d', '可是') - .1, 'serene', -23.5, 0, 20), (S('c9e') - .1, 'water', -20.5, 0, 110), (W('c9e', '全部清空'), 'water', -18, 1, 150), (S('c9f') - .1, 'bitter', -21.5, 0, 90), (W('c9f', '没有停下来'), 'bitter', -20.5, 1, None),
    # 十 单子上没写的事：卖早了、卖晚了 → 鞋厂 → 打电话给查理 → 五百亿 → 马马虎虎 → 鲜花（动机）→ 改错 → 没有变的
    (c('ch10'), 'think', -19.5, 1, 110), (S('c10b') - .1, 'comfy', -20.5, 0, 160), (W('c10b', '一百三十万'), 'comfy', -18.5, 1, None), (W('c10b', '一九九八年'), 'hand', -20.5, 0, 184), (W('c10b', '四十七倍'), 'hand', -19, 1, None), (S('c10c') - .1, 'light', -20.5, 0, 60), (W('c10c', '能做的'), 'light', -19.5, 1, None), (S('c10d') - .1, 'march', -20.5, 0, 82), (W('c10d', '五十七亿'), 'anguish', -17.5, 1, 170), (W('c10d', '税前亏了'), 'heart', -21, 0, 36), (W('c10d', '他在信里'), 'heart', -23, 0, None),
    (S('c10e') - .1, 'overheat', -20.5, 0, 190), (W('c10e', '二零二零年'), 'overheat', -18.5, 1, None), (S('c10f') - .1, 'hand', -20.5, 0, 240), (W('c10f', '沃尔玛'), 'hand', -19, 1, None), (W('c10f', '五百亿'), 'stages', -17.5, 1, 18), (S('c10g') - .1, 'touch1', -21, 0, 24), (W('c10g', '大约十二个'), 'touch1', -19, 1, None), (W('c10g', '他写道'), 'longb', -20.5, 0, 74), (S('c10h') - .1, 'dreams', -20.5, 0, 60 + 160), (W('c10h', '最大的罪过'), 'dreams', -18.5, 1, None), (S('c10i') - .1, 'kalimba', -20, 0, 160), (S('c10j') - .1, 'dawn', -19.5, 1, 240),
    # 十一 普通人带得走什么：四样东西，一样比一样轻，最后一问
    (c('ch11'), 'ferret', -20, 1, 110), (W('c11a', '他手里有过'), 'ferret', -20.5, 0, None), (W('c11a', '可有几样'), 'day', -19.5, 1, 150), (S('c11b') - .1, 'persp', -20.5, 0, 120), (W('c11b', '指数基金赚了'), 'persp', -18, 1, None), (S('c11c') - .1, 'descent', -21, 0, 95), (W('c11c', '巴菲特写过'), 'sea', -23, 0, 36), (S('c11d') - .1, 'vision', -20, 0, 60), (S('c11e') - .1, 'vision', -20, 0, None), (W('c11e', '下一块钱'), 'vision', -18.5, 1, None),
    # 尾声 那个星期六：建筑师 → 冬天的一扇门 → 敲门 → 四个小时 → 归了伯克希尔 → 复利 → 十二美分半与四个小时 → 去做那个人
    (c('ch12'), 'gymno', -21.5, 0, 72), (W('e1', '巴菲特在信里'), 'gymno', -23, 0, None), (S('e2') - .1, 'fallen', -22.5, 0, 4), (W('e2', '想变得'), 'fallen', -20, 1, 56), (S('e3') - .1, 'atrest', -21, 0, 98), (S('e4') - .1, 'clean', -21, 0, 130), (S('e5') - .1, 'touch5', -20, 0, 100), (S('sot_davy') - .3, 'kalimba', -28, 0, 220), (S('e6') - .1, 'vale', -20, 0, 90), (W('e6', '也整个归了'), 'vale', -17.5, 1, None),
    (S('e7') - .1, 'remin', -21.5, 0, 104), (W('e7', '它会复利'), 'dreamer', -21, 0, 120), (S('e8') - .1, 'parting', -20.5, 0, 60), (W('e8', '有人白白') + .3, 'parting', -19, 1, 130), (S('e9') - .1, 'longa', -21, 0, 70), (W('e10', '更好的是'), 'longa', -20, 0, 88),
    # 蒙太奇：一首曲子从轻到满，不再剪断 → 片尾
    (c('mont'), 'era', -16, 1, 46), (c('end'), 'longa', -16.5, 1, 131.5), (TL['total'] - .05, None, 0, 0, None)]
def plan():
    R = score(); ptr = {}
    for (T, n, L, hit, tau), (T2, n2, _, h2, _) in zip(R, R[1:]):
        assert T2 > T + .5, (n, T, n2, T2)
        t = tau if tau is not None else ptr.get(n, 2.0); d = T2 - T; Tb = T2 - G if h2 else T2 + .1
        if tau is None and hit: t += 2.2
        cue(n, T - (0 if T < 1 else .1), Tb, (T, t), fi=.05 if T < 1 else .4, fo=.09 if h2 else (2.6 if n2 is None else .6), hit=bool(hit), lufs=L); ptr[n] = CUES[-1]['tb'] + (.7 if h2 else -.1)
def plan_names(): USED.extend(sorted({r[1] for r in score() if r[1]}))
def render(a=0.0, b=None):
    from concurrent.futures import ThreadPoolExecutor as P
    R = score(); bad = [(x[0], x[1], y[0]) for x, y in zip(R, R[1:]) if y[0] < x[0] + 1.2]; bad and sys.exit(str(bad)); plan_names(); list(P(3).map(wav, USED)); plan()
    if ERR: sys.exit('\n'.join(ERR))
    N = int((TL['total'] + 1) * SR); out = np.zeros((N, 2), np.float32); M = pyln.Meter(SR)
    for c in CUES:
        if b is not None and (c['Ta'] > b or c['Tb'] < a): continue
        x = wav(c['n']); i0 = int(round(c['ta'] * SR)); n = int((c['Tb'] - c['Ta']) * SR); y = np.zeros((n, 2), np.float32); s0 = max(i0, 0); z = x[s0:i0 + n]; y[s0 - i0:s0 - i0 + len(z)] = z
        k = SR // 2; e = np.array([np.mean(y[max(j - 2 * k, 0):j + 3 * k] ** 2) for j in range(0, n, k)]) + 1e-9; e = 10 * np.log10(e); r = np.clip((np.percentile(e, 70) - e) * .6, -5, 14)        # 慢速电平校正（2.5 秒窗）：轻的地方托起来，起伏留四成
        y *= (10 ** (np.interp(np.arange(n), np.arange(len(r)) * k, r) / 20)).astype(np.float32)[:, None]
        L = M.integrated_loudness(np.concatenate([y] * (1 + int(SR // max(n, 1))))) if n < SR else M.integrated_loudness(y)
        if np.isfinite(L): y *= 10 ** (min(c['lufs'] - L, 26) / 20)
        pk = np.abs(y).max()
        if pk > .7: y *= .7 / pk
        if c['arc']: y *= (10 ** (np.interp(c['Ta'] + np.arange(n) / SR, *zip(*c['arc'])) / 20)).astype(np.float32)[:, None]
        fi, fo = max(int(c['fi'] * SR), 1), min(int(c['fo'] * SR), n); y[:fi] *= np.linspace(0, 1, fi)[:, None] ** .7; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; p = int(c['Ta'] * SR); p0 = max(p, 0); y = y[p0 - p:]; out[p0:p0 + len(y)] += y[:N - p0]; c['L'] = L
    os.makedirs('work/music', exist_ok=True); sf.write('work/music/score_raw.wav', out, SR, subtype='PCM_24'); json.dump(dict(beats=[], hits=sorted(HITS), soft=[]), open('work/music/beats.json', 'w'))
    json.dump([dict(c, file=TRACKS[c['n']][0]) for c in CUES], open('work/music/cues.json', 'w'), ensure_ascii=False, indent=1)
    C = sorted(CUES, key=lambda c: c['Ta']); print('段落', len(C), '重拍', len(HITS), '曲目', len({c['n'] for c in C}))
    for x, y in zip(C, C[1:]):
        if y['Ta'] - x['Tb'] > .8 or x['Tb'] - y['Ta'] > 1.2: print(f'  接缝 {x["n"]} {x["Tb"]:.2f} → {y["n"]} {y["Ta"]:.2f}（{y["Ta"] - x["Tb"]:+.2f}）')
if __name__ == '__main__': render(*(map(float, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0.0, None)))
