"""配乐：授权音乐按叙事剪辑、卡点（不循环、不重复用同一段）。
曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，片尾文档署名。源文件在 work/music_src/（不入库）。
· cue(曲, 起, 止, (时间线 T, 曲中 τ))：曲子的 τ 处落在 T；hit=True 时先在 τ 附近 ±0.7 秒找到真正的起音，再对到 T，重拍前留 0.42 秒静默；
· 每段单独对齐响度（lufs）：揭晓处 −17～−18，叙述处 −20～−21，引语与原声底下 −24～−26；
· 动机：Long Road Ahead（A、B 两版）= “一个不听劝的人往前走”：开场设问、片名、第一章收尾、F3 站住脚、四人关系成环、种子未发芽、第六章“自己造”、第八章两个问题和片尾各出现一段，乐句不重复。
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
          longa='Long Road Ahead', rising='Rising Tide', shen='Shenyang', ferret='Industrious Ferret', light='Light Thought var 1', medit='Meditation Impromptu 01', medit2='Meditation Impromptu 02', descent='The Descent', overheat='Overheat', inspired='Inspired', persp='Perspectives', tech='Tech Live', atrest='At Rest', virt='Virtutes Instrumenti', clean='Clean Soul')
TRACKS = {k: (v + '.mp3',) + KM for k, v in T_.items()}
def path(n): return next(p for p in (os.path.join(d, TRACKS[n][0]) for d in SRC) if os.path.exists(p))
@functools.lru_cache(None)
def wav(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path(n), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def snap(n, t, w=1.6):
    """τ 附近最像“重拍”的起音：前 60 毫秒低、后 0.4 秒响；离指定处越远扣分越多"""
    a = max(int((t - w) * SR), 4800); x = wav(n)[a - 4800:int((t + w + .5) * SR)].mean(1); h = 240; p = np.add.reduceat(x[:len(x) // h * h] ** 2, np.arange(0, len(x) // h * h, h)) / h; c = np.concatenate([[0], np.cumsum(p)]); f = lambda i, k: 10 * np.log10((c[i + k] - c[i]) / k + 1e-7)
    best = max(range(20, len(p) - 82), key=lambda i: min(f(i, 8) - f(i - 10, 9), 14) + 1.1 * f(i, 80) + .3 * f(i, 12) - 1.2 * abs((i - 20) * h / SR + a / SR - t))
    return a / SR + (best - 20) * h / SR
CUES, HITS, ERR, G = [], [], [], .42
def cue(n, Ta, Tb, anchor, fi=.4, fo=.6, hit=False, lufs=-21, arc=None):      # arc：[(时间, dB)…]，平的曲子按句意推一把
    T, t = anchor
    if hit: t = snap(n, t); HITS.append(round(T, 3)); Ta = T - .03; fi = .012
    ta, tb = t - (T - Ta), t + (Tb - T); D = len(wav(n)) / SR
    if tb > D + 1.5: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 超出全长 {D:.1f}')
    for c in CUES:
        if c['n'] == n and min(c['tb'], tb) - max(c['ta'], ta) > .6: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 与 T{c["Ta"]:.1f} 的 {c["ta"]:.1f}–{c["tb"]:.1f} 重复')
    CUES.append(dict(n=n, Ta=Ta, Tb=Tb, ta=ta, tb=tb, fi=fi, fo=fo, lufs=lufs, hit=hit, T=T, arc=arc))
def plan():
    c = lambda k: CH[k][0]; g = lambda t: t - G; q = .09                         # q：重拍前收得干脆
    W = lambda i, w: WT(i, w)
    # 开场：脉动 → 两天跌三成（落空）→ 电话 → 引语留白 → 推进、两个数字 → 一股不剩（落空）→ 动机设问 → 片名
    fall, n90, z0 = W('h2', '两天跌掉'), W('h4', '大约九十亿'), W('h5', '一股不剩')
    cue('rising', .1, g(fall), (.1, 1.2), fi=.05, fo=q, lufs=-20)
    cue('stages', fall, W('h2', '回到酒店') - .1, (fall, 7.3), fo=.9, hit=True, lufs=-18)
    cue('hidden', W('h2', '回到酒店') - .2, S('h3') - .1, (W('h2', '回到酒店'), 21.9), fo=.5, lufs=-21.5)
    cue('serene', S('h3') - .2, S('h4') - .2, (S('h3'), 14.1), fo=.8, lufs=-24)
    cue('rising', S('h4'), g(n90), (S('h4'), 60.0), fo=q, hit=True, lufs=-19.5)
    cue('rising', n90, S('h5') - .1, (n90, 122.0), fo=.8, hit=True, lufs=-18)
    cue('night', S('h5') - .1, g(z0), (S('h5'), 75.6), fo=q, lufs=-20.5)
    cue('longb', z0, S('h6') - .1, (z0, 33.6), fo=.6, hit=True, lufs=-17.5)
    cue('longa', S('h6'), E('h6') + .3, (S('h6'), 20.0), fo=.5, lufs=-19.5)
    cue('longa', c('title'), S('c1a') + .5, (c('title'), 105.5), fo=1.5, hit=True, lufs=-14.5)
    # 一 电池厂里的人：单音钢琴 → 沈阳（拨弦，明亮）→ 三块电池（俏皮）→ 开工 → 拆产线 → 十五分之一 → 动机三拍
    byd, one15, take = W('c1d', '就是比亚迪'), W('c1e', '只有日本'), W('c1g', '就拆开')
    cue('medit', S('c1a') - .3, S('c1b') - .2, (S('c1a'), 6.0), lufs=-22)
    cue('shen', S('c1b'), S('c1c') - .2, (S('c1b'), .6), hit=True, lufs=-20)
    cue('ferret', S('c1c') - .2, S('c1d') - .2, (S('c1c'), 32.0), lufs=-20.5)
    cue('shen', S('c1d') - .2, g(byd), (S('c1d'), 40.0), fo=q, lufs=-20.5)
    cue('shen', byd, S('c1e') - .1, (byd, 75.0), fo=.6, hit=True, lufs=-18)
    cue('ferret', S('c1e') - .1, g(one15), (S('c1e'), 90.0), fo=q, lufs=-20)
    cue('ferret', one15, S('c1f') - .2, (one15, 140.0), fo=.7, hit=True, lufs=-18.5)
    cue('shen', S('c1f') - .2, S('c1g') - .2, (S('c1f'), 100.0), lufs=-20)
    cue('longb', S('c1g') - .2, g(take), (S('c1g'), 2.0), fo=q, lufs=-20.5)
    cue('longa', take, g(c('ch2')), (take, 34.0), fo=q, hit=True, lufs=-18.5)
    # 二 机场边的小旅馆：大洋 → 讲座（上扬）→ 电话接通 → 钟表 → 从道理想起 → 第一批
    call, shr, buy1 = W('c2c', '就直接把'), W('c2e', '他拿出自己'), W('c2f', '李录当年')
    cue('vision', c('ch2'), S('c2b') - .2, (c('ch2'), 11.8), hit=True, lufs=-20)
    cue('pam', S('c2b') - .2, S('c2c') - .2, (S('c2b'), 20.0), lufs=-20.5)
    cue('light', S('c2c'), g(call), (S('c2c'), 1.0), fo=q, lufs=-20.5)
    cue('light', call, S('c2d') - .1, (call, 40.0), fo=.6, hit=True, lufs=-19)
    cue('comfy', S('c2d') - .1, S('c2e') - .2, (S('c2d'), 64.0), fo=1.2, lufs=-20.5)
    cue('think', S('c2e') - .2, g(shr), (S('c2e'), 30.7), fo=q, lufs=-20.5)
    cue('think', shr, S('c2f') - .1, (shr, 90.0), fo=.6, hit=True, lufs=-19)
    cue('light', S('c2f') - .1, g(buy1), (S('c2f'), 75.0), fo=q, lufs=-21)
    cue('light', buy1, g(c('ch3')), (buy1, 105.0), fo=q, hit=True, lufs=-19)
    # 三 千万别干这种傻事：闯进车业 → 跌 → 沉 → 上赌场 → 自己的算盘（推进）→ 坟场（低）→ 感恩节（暖）→ 时间轴 → 引语 → 太难了 → 砍掉 → 拆 → F3
    down, bet, ev, hard, cut, cars, f3 = W('c3a', '开场说到'), W('c3b', '你连驾照'), W('c3c', '所以他认定'), W('c3h', '造车，太难'), W('c3i', '砍了'), W('c3j', '现在'), W('c3k', '十四个月')
    cue('crisis', c('ch3'), g(down), (c('ch3'), 8.0), fo=q, hit=True, lufs=-19)
    cue('stages', down, S('c3b') - .1, (down, 55.6), fo=.7, hit=True, lufs=-18.5)
    cue('descent', S('c3b') - .1, g(bet), (S('c3b'), 20.0), fo=q, lufs=-20.5)
    cue('descent', bet, S('c3c') - .2, (bet, 90.0), fo=.8, hit=True, lufs=-19)
    cue('overheat', S('c3c') - .2, g(ev), (S('c3c'), 20.0), fo=q, lufs=-20.5)
    cue('overheat', ev, S('c3d') - .3, (ev, 120.0), fo=.9, hit=True, lufs=-19)
    cue('descent', S('c3d') - .3, S('c3e') - .4, (S('c3d'), 130.0), fo=1.2, lufs=-21.5)
    cue('touch2', S('c3e') - .4, S('c3g') - .2, (S('c3e'), 22.3), fi=.7, lufs=-20.5)
    cue('think', S('c3g') - .2, S('c3h') - .2, (S('c3g'), 125.0), lufs=-20.5)
    cue('serene', S('c3h') - .2, g(hard), (S('c3h'), 50.0), fo=q, lufs=-24)
    cue('crisis', hard, S('c3i') - .1, (hard, 57.5), fo=.7, hit=True, lufs=-18.5)
    cue('hidden', S('c3i') - .1, g(cut), (S('c3i'), 58.6), fo=q, lufs=-20.5)
    cue('stages', cut, S('c3j') - .1, (cut, 80.0), fo=.8, hit=True, lufs=-18.5)
    cue('hand', S('c3j') - .1, W('c3j', '绕着') + .1, (S('c3j'), 78.0), fo=.25, lufs=-20)
    cue('hand', cars, S('c3k') - .1, (cars, 300.0), fo=.5, hit=True, lufs=-18.5)
    cue('hand', S('c3k') - .1, g(f3), (S('c3k'), 184.0), fo=q, lufs=-20)
    cue('longb', f3, g(c('ch4')), (f3, 60.0), fo=q, hit=True, lufs=-18)
    # 四 三次推荐：由疑到信 → 夸口（停）→ 三个段子各一拍 → 请人 → 引语 → 价值与价格 → 留白 → 恐慌 → 18 亿 → 涨四成 → 奇迹 → 四人成环（动机）→ 买买买
    n1, n2, n3, ok, b18, up4, mir, back, bb = W('c4c', '芒格第一次'), W('c4c', '第二次'), W('c4c', '第三次'), W('c4c', '那咱们'), W('c4g', '认购比亚迪'), W('c4g', '收盘涨了'), W('c4h', '这简直'), W('c4i', '他发现的公司'), W('c4j', '买，买')
    cue('remin', c('ch4'), S('c4b') - .2, (c('ch4'), 19.0), hit=True, lufs=-19.5)
    cue('comfy', S('c4b') - .2, S('c4c') - .2, (S('c4b'), 133.9), lufs=-20.5)
    cue('ferret', S('c4c') - .2, g(n1), (S('c4c'), 3.0), fo=q, lufs=-20.5)
    cue('ferret', n1, g(n2), (n1, 60.0), fo=q, hit=True, lufs=-19.5)
    cue('ferret', n2, g(n3), (n2, 112.0), fo=q, hit=True, lufs=-19.5)
    cue('ferret', n3, g(ok), (n3, 160.0), fo=q, hit=True, lufs=-19.5)
    cue('ferret', ok, S('c4d') - .1, (ok, 185.0), fo=.8, hit=True, lufs=-18.5)
    cue('plans', S('c4d'), W('c4d', '他对巴菲特') - .1, (S('c4d'), 28.5), fo=.6, hit=True, lufs=-20)
    cue('serene', W('c4d', '他对巴菲特') - .2, S('c4e') - .1, (W('c4d', '他对巴菲特'), 84.0), fo=.6, lufs=-24)
    cue('plans', S('c4e') - .1, S('c4f') - .2, (S('c4e'), 62.0), lufs=-20)
    cue('medit2', S('c4f') - .2, S('c4g') - .2, (S('c4f'), 20.0), lufs=-22)
    cue('ghost', S('c4g'), g(b18), (S('c4g'), 2.0), fo=q, hit=True, lufs=-20)
    cue('ghost', b18, g(up4), (b18, 103.6), fo=q, hit=True, lufs=-18.5)
    cue('day', up4, S('c4h') - .1, (up4, 70.8), fo=.8, hit=True, lufs=-18)
    cue('sea', S('c4h') - .1, g(mir), (S('c4h'), 24.5), fo=q, lufs=-21.5)
    cue('majestic', mir, S('c4i') - .1, (mir, 2.4), fo=.7, hit=True, lufs=-18)
    cue('longa', S('c4i') - .1, g(back), (S('c4i'), 62.0), fo=q, lufs=-20)
    cue('longb', back, S('c4j') - .1, (back, 80.0), fo=.8, hit=True, lufs=-18)
    cue('touch5', S('c4j') - .1, g(bb), (S('c4j'), 23.7), fo=q, lufs=-21.5)
    cue('touch5', bb, g(c('ch5')), (bb, 95.2), fo=q, hit=True, lufs=-19)
    # 五 涨到八十八，跌到十一：一路推到顶 → 轻快 → 五拍上行、第六拍落空 → 俯冲、触底 → 稳住 → 急 → 熬（单音）→ 动机抬头
    top, six, bott, stay, plunge, buy3 = W('c5a', '八十八点四'), W('c5c', '第六次'), W('c5d', '十点九二'), W('c5e', '不过'), W('c5f', '盘中突然'), W('c5f', '结果两边')
    cue('rising', c('ch5'), g(top), (c('ch5'), 160.0), fo=q, hit=True, lufs=-19)
    cue('rising', top, S('c5b') - .1, (top, 215.0), fo=.8, hit=True, lufs=-17.5)
    cue('comfy', S('c5b') - .1, S('c5c') - .2, (S('c5b'), 175.0), lufs=-20.5)
    cue('hand', S('c5c') - .2, g(six), (S('c5c'), 230.0), fo=q, lufs=-20)
    cue('smoking', six, S('c5d') - .1, (six, 13.3), fo=.6, hit=True, lufs=-19)
    cue('colossus', S('c5d') - .1, g(bott), (S('c5d'), 28.0), fo=q, lufs=-19.5)
    cue('colossus', bott, S('c5e') - .1, (bott, 49.9), fo=.8, hit=True, lufs=-17.5)
    cue('night', S('c5e') - .1, g(plunge), (S('c5e'), 110.6), fo=q, lufs=-21)
    cue('smoking', plunge, g(buy3), (plunge, 67.9), fo=q, hit=True, lufs=-19)
    cue('parting', buy3, S('c5g') - .2, (buy3, 24.9), fo=.8, lufs=-21.5)
    cue('parting', S('c5g') - .2, S('c5h') - .3, (S('c5g'), 98.0), fo=1.0, lufs=-22)
    cue('longa', S('c5h') - .3, g(c('ch6')), (S('c5h'), 84.0), fo=q, lufs=-19.5)
    # 六 自己造：新节奏 → 刀片 → 三级上扬 → 超越 → 动机“自己造” → 拆开算 → 两件事 → 三十年 → 公道话 → 剪刀差 → 一落一起一平 → 不解决
    blade, y22, y24, over, own, cost, kf, sc, dn, geely, flat = W('c6a', '同一年'), W('c6b', '一百八十六'), W('c6b', '四百二十七'), W('c6c', '第一次'), W('c6d', '答案'), W('c6e', '它的成本'), W('c6f', '成本真的'), W('c6i', '净利润'), W('c6i', '那年五月'), W('c6j', '少了四分之一'), W('c6j', '总数')
    cue('inspired', c('ch6'), g(blade), (c('ch6'), 3.0), fo=q, hit=True, lufs=-19.5, arc=[(c('ch6') + .8, 0), (c('ch6') + 3.2, -4.5), (W('c6a', '后来一天'), -2), (g(blade), 1)])
    cue('inspired', blade, S('c6b') - .1, (blade, 60.0), fo=.5, hit=True, lufs=-19, arc=[(blade + 1, .5), (blade + 2.6, -4), (W('c6a', '第二年'), -2.5), (S('c6b'), 1)])
    cue('dreams', S('c6b') - .1, g(y22), (S('c6b'), 40.0), fo=q, lufs=-20)
    cue('dreams', y22, g(y24), (y22, 115.2), fo=q, hit=True, lufs=-19)
    cue('dreams', y24, S('c6c') - .1, (y24, 190.0), fo=.5, hit=True, lufs=-18)
    cue('dreams', S('c6c') - .1, g(over), (S('c6c'), 234.2), fo=q, lufs=-20)
    cue('day', over, S('c6d') - .1, (over, 17.4 + 24), fo=.8, hit=True, lufs=-18)
    cue('longb', own, W('c6d', '芒格说起') - .1, (own, 88.0), fo=.5, hit=True, lufs=-19)
    cue('medit2', W('c6d', '芒格说起') - .2, S('c6e') - .2, (W('c6d', '芒格说起'), 80.0), lufs=-22)
    cue('persp', S('c6e') - .2, g(cost), (S('c6e'), 30.0), fo=q, lufs=-20.5)
    cue('persp', cost, S('c6f') - .1, (cost, 120.0), fo=.5, hit=True, lufs=-19)
    cue('persp', S('c6f') - .1, g(kf), (S('c6f'), 200.0), fo=q, lufs=-20.5)
    cue('arcadia', kf, S('c6g') - .1, (kf, 20.1), fo=.6, hit=True, lufs=-19.5)
    cue('inspired', S('c6g') - .1, S('c6h') - .2, (S('c6g'), 140.0), fo=.8, lufs=-20, arc=[(S('c6g'), -5), (W('c6g', '从第一块'), -3.5), (W('c6g', '十一万'), 0), (W('c6g', '连大车企') + .5, -3), (S('c6h') - 1, 1)])
    cue('march', S('c6h') - .2, S('c6i') - .2, (S('c6h'), 29.1), lufs=-21.5)
    cue('night', S('c6i') - .1, g(sc), (S('c6i'), 165.5), fo=q, lufs=-20)
    cue('night', sc, g(dn), (sc, 225.0), fo=q, hit=True, lufs=-19)
    cue('smoking', dn, S('c6j') - .1, (dn, 100.6), fo=.5, hit=True, lufs=-19.5)
    cue('smoking', S('c6j') - .1, g(geely), (S('c6j'), 125.0), fo=q, lufs=-20.5)
    cue('smoking', geely, S('c6k') - .1, (geely, 150.0), fo=.7, hit=True, lufs=-19)
    cue('unans', S('c6k') - .1, g(c('ch7')), (S('c6k'), 23.1), fo=q, lufs=-20.5)
    # 七 一股不留：第一次缩短 → 阶梯下行 → 零（抽空）→ 芒格（钢琴独奏）→ 三段原话（只留铺底）→ 台积电 → 冲高、回落 → 留下的
    n277, zero, hi, lo = W('c7a', '两百七十七'), W('c7b', '就已经是零'), W('c7i', '创出了'), W('c7i', '大约是')
    cue('ghost', c('ch7'), g(n277), (c('ch7'), 36.0), fo=q, hit=True, lufs=-20)
    cue('colossus', n277, S('c7b') - .1, (n277, 130.0), fo=.7, hit=True, lufs=-18)
    cue('descent', S('c7b') - .1, g(zero), (S('c7b'), 45.0), fo=q, lufs=-20.5)
    cue('era', zero, S('c7c') - .3, (zero, 60.0), fo=.7, hit=True, lufs=-18.5)
    cue('atrest', S('c7c') - .3, S('c7e') - .3, (S('c7c'), 5.0), fi=.8, fo=1.0, lufs=-22.5)
    cue('virt', S('c7e') - .3, S('c7f') - .2, (S('c7e'), 20.0), fi=.8, lufs=-23)
    cue('virt', S('c7f') - .2, S('c7g') - .2, (S('c7f'), 85.0), lufs=-23)
    cue('sea', S('c7g') - .2, S('c7h') - .2, (S('c7g'), 75.3), lufs=-22)
    cue('comfy', S('c7h') - .2, S('c7i') - .2, (S('c7h'), 25.0), fo=.8, lufs=-21.5)
    cue('unans', S('c7i'), g(hi), (S('c7i'), 45.8), fo=q, hit=True, lufs=-20.5)
    cue('unans', hi, g(lo), (hi, 80.3), fo=q, hit=True, lufs=-19)
    cue('unans', lo, S('c7j') - .1, (lo, 115.0), fo=.8, hit=True, lufs=-19)
    cue('touch1', S('c7j') - .1, g(c('ch8')), (S('c7j'), 42.3), fo=q, lufs=-20.5)
    # 八 带走什么：转明亮 → 事实变了 → 不只是不听劝 → 左右两拍 → 收住（悼念）→ 动机回来，两个问题 → 预告 → 标志
    fact, guts = W('c8a', '因为事实'), W('c8b', '王传福敢')
    cue('vision', c('ch8'), g(fact), (c('ch8'), 64.4), fo=q, hit=True, lufs=-20)
    cue('vision', fact, S('c8b') - .1, (fact, 122.0), fo=.6, hit=True, lufs=-19)
    cue('remin', S('c8b') - .1, g(guts), (S('c8b'), 60.0), fo=q, lufs=-21)
    cue('majestic', guts, S('c8c') - .2, (guts, 93.2), fo=.7, hit=True, lufs=-19.5)
    cue('think', S('c8c') - .2, S('c8d') - .3, (S('c8c'), 162.0), fo=.9, lufs=-21)
    cue('atrest', S('c8d') - .3, S('c8e') - .4, (S('c8d'), 80.0), fi=.8, fo=1.0, lufs=-22)
    cue('medit', S('c8e') - .4, W('c8e', '第一个问题') - .2, (S('c8e'), 60.0), fi=.6, fo=.7, lufs=-21)
    cue('longa', W('c8e', '第一个问题') - .2, S('p1') - .3, (W('c8e', '第一个问题'), 1.0), fo=1.4, lufs=-20)
    cue('dreams', S('p1') - .2, S('p2') - .1, (S('p1'), 300.0), lufs=-20.5)
    cue('shen', S('p2'), g(S('p3')), (S('p2'), 122.0), fo=q, hit=True, lufs=-20)
    cue('longa', S('p3'), TL['total'] + .5, (S('p3'), 122.0), hit=True, fo=2.2, lufs=-17.5)
USED = []
def plan_names():
    import re, inspect
    USED.extend(sorted(set(re.findall(r"cue\('(\w+)'", inspect.getsource(plan)))))
def render(a=0.0, b=None):
    from concurrent.futures import ThreadPoolExecutor as P
    from kit import S as _S; plan_names(); list(P(3).map(wav, USED)); plan()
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
