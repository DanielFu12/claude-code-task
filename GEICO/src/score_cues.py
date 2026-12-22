"""配乐：授权音乐按叙事剪辑、卡点（不循环、不重复用同一段）。
曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，片尾文档署名。源文件在 work/music_src/（不入库）。
· cue(曲, 起, 止, (时间线 T, 曲中 τ))：曲子的 τ 处落在 T；hit=True 时先在 τ 附近 ±0.7 秒找到真正的起音，再对到 T，重拍前留 0.42 秒静默；
· 每段单独对齐响度（lufs）：揭晓处 −17～−18，叙述处 −20～−21，引语与原声底下 −24～−26；
· 动机：Wounded 的钢琴 = “六楼那四个小时”，开场、第二章的短文、第四章“和 1951 年一样”、结尾、片尾标志各出现一段，乐句不重复。
python3 src/score_cues.py WORK [起-止秒]
"""
import os, sys, json, subprocess, functools
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import S, E, WT, CH, SEG, TL
WORK = 'work'; SRC = ['work/music_src', '../内布拉斯加家具城/work/music_src']; SR = 48000
KM = ('Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com')
T_ = dict(wounded='Wounded', nerves='Nerves', ends='To the Ends', constancy='Constancy Part One', machin='Machinations', overture='Overture', prelude='Prelude in C - BWV 846', windswept='Windswept', bathed='Bathed in the Light',
          second='Second Coming - no percussion', ideals='Reflecting on Ideals', time='Time Passes', relent='Relent', door='The Other Side of the Door', seems='Not As It Seems', evening='Evening Fall - Piano', failing='Failing Defense', private='Private Reflection',
          rumin='Rumination', noble='Noble Race', tranq='Tranquility Base', launch='At Launch', wholesome='Wholesome', invest='Investigations', promising='Promising Relationship', touching='Touching Moments Four - Melody')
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
def cue(n, Ta, Tb, anchor, fi=.4, fo=.6, hit=False, lufs=-21):
    T, t = anchor
    if hit: t = snap(n, t); HITS.append(round(T, 3)); Ta = T - .03; fi = .012
    ta, tb = t - (T - Ta), t + (Tb - T); D = len(wav(n)) / SR
    if tb > D + 1.5: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 超出全长 {D:.1f}')
    for c in CUES:
        if c['n'] == n and min(c['tb'], tb) - max(c['ta'], ta) > .6: ERR.append(f'{n} T{Ta:.1f} 曲中 {ta:.1f}–{tb:.1f} 与 T{c["Ta"]:.1f} 的 {c["ta"]:.1f}–{c["tb"]:.1f} 重复')
    CUES.append(dict(n=n, Ta=Ta, Tb=Tb, ta=ta, tb=tb, fi=fi, fo=fo, lufs=lufs, hit=hit, T=T))
def plan():
    c = lambda k: CH[k][0]; g = lambda t: t - G; q = .09                         # q：重拍前收得干脆
    # 开场：钢琴动机 → “可到了第二年”转暗 → 130 万 → 1976 → 23 亿 → 凭什么（静）→ 片名
    y2, m13, y76, b23, why = WT('h5', '可到了'), WT('h6', '涨到了'), S('h7'), WT('h7', '再花二十三'), WT('h8', '凭什么')
    cue('wounded', .1, g(y2), (.1, 2.75), fi=.05, fo=q, lufs=-19)
    cue('nerves', y2, g(m13), (y2, 3.53), fo=q, hit=True, lufs=-20)
    cue('ends', m13, y76 - .1, (m13, 49.0), fo=.5, hit=True, lufs=-17.5)
    cue('nerves', y76, g(b23), (y76, 17.7), fo=q, hit=True, lufs=-19)
    cue('machin', b23, g(why) + .15, (b23, 43.8), fo=q, hit=True, lufs=-17.5)
    cue('constancy', c('title'), S('c1a') + .6, (c('title'), 28.5), fo=1.6, hit=True, lufs=-14)
    # 一 那四个小时：弦乐钢琴 → 平均律（讲账）→ 吉他（古德温）→ 3 美元 / 18 美元 → 设问 → 暗流（没人肯买）→ 引语 → 回暖
    a18, nobuy = WT('c1h', '盖可却'), WT('c1j', '却没有')
    cue('overture', S('c1a') - .3, S('c1c') - .5, (WT('c1a', '六楼的'), 17.6), lufs=-21)
    cue('prelude', S('c1c') - .4, S('c1e') - .3, (S('c1c'), 22.9), lufs=-21)
    cue('windswept', S('c1e'), S('c1h') - .3, (S('c1e'), 26.4), hit=True, lufs=-20.5)
    cue('relent', S('c1h') - .2, g(a18), (S('c1h'), 20.1), fo=q, lufs=-22)
    cue('bathed', a18, WT('c1i', '可还有') - .1, (a18, 22.3), fo=.5, hit=True, lufs=-18)
    cue('second', S('c1j') - .2, g(nobuy), (S('c1j') - .2, 5.0), fo=q, lufs=-22)
    cue('second', nobuy, E('c1k') + .1, (nobuy, 31.7), fo=.6, hit=True, lufs=-19.5)
    cue('ideals', E('c1k') - .2, S('c1l') - .2, (E('c1k') - .2, 12.0), fo=.8, lufs=-23)
    cue('touching', S('c1l') - .3, S('c1m') - .3, (S('c1l'), 33.1), lufs=-21)
    cue('bathed', S('c1m'), g(c('ch2')), (S('c1m'), 80.8), fo=q, hit=True, lufs=-19.5)
    # 二 卖早了：弦乐推进（分四次买进）→ 动机（21 岁的短文）→ 转冷（卖掉）→ 130 万 → 引语 → 渐紧，重拍砸在第三章
    cue('time', c('ch2'), S('c2c') - .2, (c('ch2'), 11.2), hit=True, lufs=-19.5)
    cue('wounded', S('c2c') - .2, g(S('c2d')), (S('c2c'), 42.3), fo=q, lufs=-20)
    r13 = WT('c2f', '涨到了')
    cue('evening', S('c2d'), g(r13), (S('c2d'), 21.4), fo=q, hit=True, lufs=-21)
    cue('door', r13, S('c2g') + .1, (r13, 41.4), fo=.8, hit=True, lufs=-18)
    cue('ideals', S('c2g') - .1, S('c2h') - .2, (S('c2g'), 40.0), lufs=-23.5)
    cue('seems', c('ch3'), S('c3b') - .2, (c('ch3'), 22.3), fo=.8, hit=True, lufs=-17.5)
    cs = [k for k in CUES if k['n'] == 'seems'][0]
    cue('seems', S('c2h') - .2, g(c('ch3')), (c('ch3'), cs['ta'] + .03), fo=q, lufs=-21) if cs['ta'] - (c('ch3') - S('c2h')) > 0 else None
    # 三 快破产：全片最紧的一段。脉动 → 骤停（两种便宜）→ 亏损重拍 → 伯恩动手 → 引语 → 根本没有坏 → 运通 → 原声只留铺底
    root, half = WT('c3j', '它的根本'), WT('c3m', '占的比例')
    cue('nerves', S('c3b'), g(S('c3e')), (S('c3b'), 49.7), fo=q, hit=True, lufs=-19.5)
    cue('evening', S('c3e') - .1, g(S('c3f')), (S('c3e'), 63.1), fo=q, lufs=-22)
    cue('seems', S('c3f'), g(S('c3g')), (S('c3f'), 57.3), fo=q, hit=True, lufs=-18)
    cue('failing', S('c3g'), S('c3i') - .1, (S('c3g'), 58.5), fo=.8, hit=True, lufs=-18.5)
    cue('private', S('c3i') - .3, g(root), (S('c3i'), 18.0), fo=q, lufs=-23)
    cue('rumin', root, S('c3k') - .2, (root, 45.7), fo=.8, hit=True, lufs=-18)
    cue('noble', S('c3k') - .3, S('c3l') + .2, (S('c3k'), 66.4), lufs=-20.5)
    cue('noble', S('c3l') - .2, SEG['sot_losing']['start'] - .2, (S('c3l'), 88.9), fo=.8, lufs=-21.5)
    cue('tranq', SEG['sot_losing']['start'] - .5, S('c3m') - .3, (SEG['sot_losing']['start'], 34.8), fi=.8, fo=.8, lufs=-26)
    cue('noble', S('c3m') - .3, g(half), (S('c3m'), 116.9), fo=q, lufs=-21)
    cue('launch', half, S('c3n') + .1, (half, 108.4), fo=.8, hit=True, lufs=-18.5)
    cue('private', S('c3n') - .1, g(c('ch4')), (S('c3n'), 60.0), fo=q, lufs=-22)
    # 四 将近五十倍：吉他再起 → 23 亿 → 自嘲（静，只剩钢琴）→ 动机“和 1951 年一样” → 飞轮 = 循环上行的琶音 → 广告轻快 → 155 亿
    p23, p155 = WT('c4b', '价钱是'), WT('c4j', '一百五十五')
    cue('windswept', c('ch4'), g(p23), (c('ch4'), 62.4), fo=q, hit=True, lufs=-20)
    cue('machin', p23, S('c4c') - .1, (p23, 63.4), fo=.7, hit=True, lufs=-17.5)
    cue('touching', S('c4c') - .2, S('c4e') - .3, (S('c4c'), 58.0), lufs=-22)
    cue('wounded', S('c4e') - .2, S('c4f') - .2, (S('c4e'), 72.0), lufs=-20.5)
    cue('prelude', S('c4f'), S('c4g') - .2, (S('c4f'), 55.1), lufs=-19.5, hit=True)
    cue('windswept', S('c4g') - .2, S('c4h') - .2, (S('c4g'), 101.2), lufs=-21)
    cue('wholesome', S('c4h'), S('c4j') - .2, (S('c4h'), 24.0), hit=True, lufs=-19.5)
    cue('ends', S('c4j') - .1, g(p155), (p155 - .4, 24.6), fo=q, lufs=-21)
    cue('launch', p155, S('c4k') - .1, (p155, 129.0), fo=.8, hit=True, lufs=-18)
    cue('ideals', S('c4k') - .2, g(c('ch5')), (S('c4k'), 60.0), fo=q, lufs=-22.5)
    # 五 别人的钱：全片最亮的一章。钢琴讲理 → “浮存金”揭晓 → 引语 → 天平 → 221 亿 → 1785 亿 → 提醒转暗
    fl, b221, b1785 = WT('c5c', '这笔钱，叫'), WT('c5h', '涨到了'), WT('c5i', '一千七百')
    cue('promising', c('ch5'), S('c5c') - .2, (c('ch5'), 24.1), hit=True, lufs=-20)
    cue('prelude', S('c5c') - .2, g(fl), (S('c5c'), 80.8), fo=q, lufs=-20.5)
    cue('bathed', fl, S('c5d') - .1, (fl, 100.8), fo=.7, hit=True, lufs=-18)
    cue('private', S('c5d') - .2, S('c5e') - .2, (S('c5d'), 38.0), lufs=-23)
    cue('windswept', S('c5e'), S('c5g') - .2, (S('c5e'), 155.0), hit=True, lufs=-20)
    cue('overture', S('c5g') - .2, g(b221), (S('c5g'), 56.3), fo=q, lufs=-21)
    cue('ends', b221, g(b1785), (b221, 66.6), fo=q, hit=True, lufs=-18.5)
    cue('bathed', b1785, S('c5j') - .1, (b1785, 132.6), fo=.8, hit=True, lufs=-18)
    cue('overture', S('c5j') - .2, S('c5k') + .2, (S('c5j'), 78.0), lufs=-21)
    cue('second', S('c5k') - .1, g(WT('c5l', '花得少')), (S('c5k'), 62.0), fo=q, lufs=-21)
    cue('door', WT('c5l', '花得少'), g(c('ch6')), (WT('c5l', '花得少'), 63.9), fo=q, hit=True, lufs=-19)
    # 六 追上来的人：紧张回来。脉动 → 摊开的账 → 芒格 → 2022 重拍 → 修补 → 78 亿 → 又起波澜 → 护城河
    acc, b19, b78 = WT('c6f', '每收'), WT('c6h', '盖可的承保'), WT('c6j', '七十八')
    cue('failing', c('ch6'), S('c6c') - .1, (c('ch6'), 11.9), hit=True, lufs=-19.5)
    cue('noble', S('c6c') - .2, S('c6e') - .2, (S('c6c'), 158.0), lufs=-20.5)
    cue('relent', S('c6e') - .2, g(acc), (S('c6e'), 46.2), fo=q, lufs=-22)
    cue('second', acc, S('c6g') - .1, (acc, 89.3), fo=.8, hit=True, lufs=-19)
    cue('private', S('c6g') - .2, S('c6h') - .1, (S('c6g'), 74.0), lufs=-23.5)
    cue('nerves', S('c6h') - .1, g(b19), (S('c6h'), 88.2), fo=q, lufs=-20.5)
    cue('nerves', b19, S('c6i') - .1, (b19, 112.2), fo=.8, hit=True, lufs=-18)
    cue('relent', S('c6i') - .2, S('c6j') - .1, (S('c6i'), 84.6), lufs=-21)
    cue('time', S('c6j') - .1, g(b78), (b78 - .4, 49.0), fo=q, lufs=-20)
    cue('rumin', b78, S('c6k') - .1, (b78, 77.9), fo=.8, hit=True, lufs=-18)
    cue('machin', S('c6k'), S('c6m') - .2, (S('c6k'), 3.4), hit=True, lufs=-20)
    cue('touching', S('c6m') - .2, S('c6n') - .2, (S('c6m'), 81.3), lufs=-21.5)
    cue('failing', S('c6n'), g(c('ch7')), (S('c6n'), 44.4), fo=q, hit=True, lufs=-20)
    # 七 三个道理：回到开头 → 弦乐层层加厚 → 引语 → 原声铺底 → 两个人走了 → 动机收束 → 下期 → 标志
    good = WT('c7d', '他也要')
    cue('overture', c('ch7'), S('c7b') - .2, (c('ch7'), 101.5), hit=True, lufs=-20)
    cue('noble', S('c7b') - .2, S('c7d') - .2, (S('c7b'), 238.0), lufs=-20.5)
    cue('door', S('c7d') - .2, g(good), (S('c7d'), 112.7), fo=q, lufs=-20)
    cue('rumin', good, S('c7f') - .2, (good, 124.2), fo=1.2, hit=True, lufs=-18.5)
    cue('wounded', S('c7f') - .3, S('c7g') + .2, (S('c7f'), 120.9), fo=.8, lufs=-21.5)
    d0 = SEG['sot_davy']['start']; cue('tranq', S('c7g') - .2, S('c7h') - .2, (S('c7g'), 68.2), fi=.8, fo=1.0, lufs=-26)
    cue('evening', S('c7h') - .2, S('c7i') - .2, (S('c7h'), 96.0), fi=.6, lufs=-22)
    cue('wounded', S('c7i') - .1, S('p1') - .3, (S('c7i'), 140.6), fo=1.0, lufs=-19.5)
    cue('invest', S('p1') - .2, g(TL['logo']), (S('p1'), 42.0), fo=q, lufs=-21)
    cue('wounded', TL['logo'], TL['total'] + .5, (TL['logo'], 188.0), hit=True, fo=2.2, lufs=-18)
def render(a=0.0, b=None):
    from concurrent.futures import ThreadPoolExecutor as P
    list(P(4).map(wav, TRACKS)); plan()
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
        fi, fo = max(int(c['fi'] * SR), 1), min(int(c['fo'] * SR), n); y[:fi] *= np.linspace(0, 1, fi)[:, None] ** .7; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; p = int(c['Ta'] * SR); p0 = max(p, 0); y = y[p0 - p:]; out[p0:p0 + len(y)] += y[:N - p0]; c['L'] = L
    os.makedirs('work/music', exist_ok=True); sf.write('work/music/score_raw.wav', out, SR, subtype='PCM_24'); json.dump(dict(beats=[], hits=sorted(HITS), soft=[]), open('work/music/beats.json', 'w'))
    json.dump([dict(c, file=TRACKS[c['n']][0]) for c in CUES], open('work/music/cues.json', 'w'), ensure_ascii=False, indent=1)
    C = sorted(CUES, key=lambda c: c['Ta']); print('段落', len(C), '重拍', len(HITS), '曲目', len({c['n'] for c in C}))
    for x, y in zip(C, C[1:]):
        if y['Ta'] - x['Tb'] > .8 or x['Tb'] - y['Ta'] > 1.2: print(f'  接缝 {x["n"]} {x["Tb"]:.2f} → {y["n"]} {y["Ta"]:.2f}（{y["Ta"] - x["Tb"]:+.2f}）')
if __name__ == '__main__': render(*(map(float, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0.0, None)))
