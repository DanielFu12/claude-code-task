"""配乐：授权音乐按叙事剪辑、卡点（不循环、不重复用同一段）。
曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，片尾文档署名。源文件在 work/music_src/（不入库）。
· cue(曲, 起, 止, (时间线 T, 曲中 τ))：曲子的 τ 处落在 T；hit=True 时先在 τ 附近 ±0.7 秒找到真正的起音，再对到 T，重拍前留 0.42 秒静默；
· 每段单独对齐响度（lufs）：揭晓处 −17～−18，叙述处 −20～−21，引语与原声底下 −24～−26；
· 动机：Water Prelude 的流水钢琴 = “钱从中间人手里流过”，开场揭晓、第一章开头、第二章设问、第六章浮存金、第七章和片尾各出现一段，乐句不重复。
python3 src/score_cues.py WORK [起-止秒]
"""
import os, sys, json, subprocess, functools
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import S, E, WT, CH, SEG, TL
WORK = 'work'; SRC = ['../GEICO/work/music_src', '../内布拉斯加家具城/work/music_src']; SR = 48000
KM = ('Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com')
T_ = dict(water='Water Prelude', plans='Plans in Motion', serene='Serene', longb='Long Road Ahead B', day='Daybreak', think='Thinking Music', vision='Vision of Persistence', meantone='Impromptu in Quarter Comma Meantone', pam='Pamgaea',
          sea='With the Sea', fallen='For the Fallen', majestic='Majestic Hills', remin='Reminiscing', march='March of the Mind', smoking='Smoking Gun', dreams='Dreams Become Real', rynos='Rynos Theme', unans='Unanswered Questions',
          comfy='Comfortable Mystery', hidden='Hidden Agenda', hand='Hand Balance Redux', arcadia='Arcadia', touch1='Touching Moments One - Pulse', touch2='Touching Moments Two - Higher', touch5='Touching Moments Five - Circle', frost='Frost Waltz',
          crisis='Crisis', parting='The Parting', colossus='Colossus', night='Night Vigil', era='End of the Era', ghost='Ghostpocalypse - 3 Road of Trials', stages='Stages of Grief')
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
    W = lambda i, w: WT(i, w)
    # 开场：脉动 → 九亿 → 抽空（起诉书原话）→ 推进 → 一股不剩（落空）→ 流水动机 → 片名
    n9, z0 = W('h1', '九亿多'), W('h5', '一股不剩')
    cue('plans', .1, g(n9), (.1, 2.6), fi=.05, fo=q, lufs=-20)
    cue('plans', n9, S('h3') - .2, (n9, 28.5), fo=.7, hit=True, lufs=-18.5)
    cue('serene', S('h3') - .3, S('h4') - .2, (S('h3'), 14.1), fo=.8, lufs=-24)
    cue('plans', S('h4'), g(z0), (S('h4'), 57.1), fo=q, hit=True, lufs=-19.5)
    cue('longb', z0, S('h6') - .1, (z0, 33.6), fo=.7, hit=True, lufs=-17.5)
    cue('water', S('h6'), E('h6') + .25, (S('h6'), 23.3), fo=.5, hit=True, lufs=-19.5)
    cue('day', c('title'), S('c1a') + .5, (c('title'), 143.8), fo=1.5, hit=True, lufs=-14.5)
    # 一 一张大保单：动机轻 → 四个词 → 讲理 → 咖啡馆（十七世纪的律制）→ 劳合社 → 大洋中央 → 大桥（压低）→ 分工落定
    cue('water', S('c1a') - .3, S('c1b') - .2, (S('c1a'), 71.5), lufs=-21.5)
    cue('think', S('c1b'), S('c1d') - .2, (S('c1b'), 30.7), hit=True, lufs=-19.5)
    cue('vision', S('c1d') - .2, S('c1e') - .1, (S('c1d'), 11.8), lufs=-21)
    cue('pam', S('c1e') - .1, S('c1f') - .3, (S('c1e'), 20.0), lufs=-20.5)
    cue('meantone', S('c1f') - .3, S('c1g') - .2, (S('c1f'), 34.4), fo=.8, lufs=-20.5)
    cue('pam', S('c1g'), S('c1h') - .2, (S('c1g'), 81.7), hit=True, lufs=-20)
    cue('sea', S('c1h') - .2, S('c1i') - .3, (S('c1h'), 24.5), fo=.9, lufs=-22)
    cue('fallen', S('c1i') - .4, S('c1j') - .3, (S('c1i'), 12.0), fi=.9, fo=1.0, lufs=-23.5)
    cue('vision', S('c1j'), g(c('ch2')), (S('c1j'), 64.4), fo=q, hit=True, lufs=-19.5)
    # 二 不赔钱的生意：行进（斯通）→ 交接 → 收购 → 改名 → 卖掉保险公司 → 设问留白 → 飓风 → 讲账 → 172 亿 → 铁路 → 262 亿 → 反过来也成立
    aon, sold, r172, b262, rev = W('c2d', '一九八七'), W('c2e', '二十五点六亿'), W('c2i', '一百七十二亿'), W('c2k', '两百六十二亿'), W('c2l', '不过')
    cue('majestic', c('ch2'), S('c2c') - .2, (c('ch2'), 2.4), hit=True, lufs=-19.5)
    cue('remin', S('c2c') - .2, g(S('c2d')), (S('c2c'), 19.0), fo=q, lufs=-21.5)
    cue('plans', S('c2d'), g(aon), (S('c2d'), 82.0), fo=q, hit=True, lufs=-20)
    cue('majestic', aon, S('c2e') - .2, (aon, 93.2), fo=.6, hit=True, lufs=-18.5)
    cue('march', S('c2e') - .2, g(sold), (S('c2e'), 29.1), fo=q, lufs=-22)
    cue('longb', sold, S('c2f') - .1, (sold, 69.9), fo=.9, hit=True, lufs=-18.5)
    cue('water', S('c2f') - .1, S('c2g') - .3, (S('c2f'), 113.5), fo=.8, lufs=-22.5)
    cue('smoking', S('c2g'), S('c2h') - .2, (S('c2g'), 67.9), hit=True, lufs=-19.5)
    cue('think', S('c2h') - .1, g(r172), (S('c2h'), 68.8), fo=q, lufs=-20.5)
    cue('dreams', r172, S('c2j') - .2, (r172, 115.2), fo=.8, hit=True, lufs=-18.5)
    cue('rynos', S('c2j'), S('c2k') - .2, (S('c2j'), 40.0), hit=True, lufs=-20)
    cue('dreams', S('c2k') - .2, g(b262), (S('c2k'), 234.2), fo=q, lufs=-20.5)
    cue('day', b262, S('c2l') - .1, (b262, 17.4), fo=.7, hit=True, lufs=-18)
    cue('unans', S('c2l') - .1, g(rev), (S('c2l'), 23.1), fo=q, lufs=-20.5)
    cue('unans', rev, g(c('ch3')), (rev, 45.8), fo=q, hit=True, lufs=-20)
    # 三 抢不走的生意：设问 → 翻起诉书 → 三样逐层加厚 → 引语 → 起、落空 → 百分之九十五 → 苹果回顾
    fell, w3 = W('c3g', '还是没从'), W('c3a', '为什么没人')
    cue('comfy', c('ch3'), S('c3b') - .2, (c('ch3'), 64.0), hit=True, lufs=-19)
    cue('hidden', S('c3b'), S('c3c') - .3, (S('c3b'), 21.9), hit=True, fo=.7, lufs=-20.5)
    cue('hand', S('c3c'), S('c3f') - .2, (S('c3c'), 136.3), hit=True, fo=.9, lufs=-19.5)
    cue('serene', S('c3f') - .2, S('c3g') - .2, (S('c3f'), 62.0), lufs=-24)
    cue('hidden', S('c3g'), g(fell), (S('c3g'), 58.6), fo=q, hit=True, lufs=-19.5)
    cue('stages', fell, S('c3h') - .1, (fell, 55.6), fo=.9, hit=True, lufs=-19)
    cue('arcadia', S('c3h') - .1, S('c3i') - .1, (S('c3h'), 48.6), lufs=-20)
    cue('touch1', S('c3i') - .1, g(c('ch4')), (S('c3i'), 42.3), fo=q, lufs=-21)
    # 四 中间人替谁干活：暖 → 圆舞曲（俏皮）→ 转暗 → 斯皮策 → 报高一点（重拍）→ 1.7 亿 → 和解 → 设问
    up, b17 = W('c4f', '建议对方'), W('c4g', '一点七亿')
    cue('touch2', c('ch4'), S('c4b') - .2, (c('ch4'), 22.3), hit=True, lufs=-19.5)
    cue('frost', S('c4b') - .2, S('c4c') - .1, (S('c4b'), 52.7), lufs=-20.5)
    cue('touch2', S('c4c') - .2, g(S('c4d')), (S('c4c'), 80.7), fo=q, lufs=-21)
    cue('smoking', S('c4d'), S('c4e') - .1, (S('c4d'), 13.3), hit=True, lufs=-20)
    cue('crisis', S('c4e'), S('c4f') - .3, (S('c4e'), 8.0), hit=True, lufs=-18.5)
    cue('smoking', S('c4f') - .3, g(up), (S('c4f'), 100.6), fo=q, lufs=-21.5)
    cue('crisis', up, S('c4g') - .1, (up, 57.5), fo=.9, hit=True, lufs=-18)
    cue('hidden', S('c4g') - .1, g(b17), (S('c4g'), 94.7), fo=q, lufs=-20.5)
    cue('unans', b17, S('c4h') - .2, (b17, 80.3), fo=.8, hit=True, lufs=-18.5)
    cue('parting', S('c4h') - .3, S('c4i') - .2, (S('c4h'), 24.9), lufs=-21)
    cue('march', S('c4i') - .3, E('c4i') + .7, (S('c4i'), 74.1), fo=1.0, lufs=-21.5)
    # 五 三家变两家：招标 → 还是输了 → 门合上（静）→ 三百亿 → 两家都有份 → 协议 → 司法部（到顶）→ 引语 → 分手费 → 边界
    lost, b300, two, bn1 = W('c5a', '还是输了'), W('c5c', '三百亿'), W('c5f', '三巨头会'), W('c5g', '十亿美元分手费')
    cue('hand', c('ch5'), g(lost), (c('ch5'), 78.0), fo=q, hit=True, lufs=-19.5)
    cue('hand', lost, S('c5b') - .2, (lost, 300.0), fo=.8, hit=True, lufs=-18.5)
    cue('comfy', S('c5b') - .2, S('c5c') - .2, (S('c5b'), 133.9), fo=.5, lufs=-22)
    cue('colossus', S('c5c') - .2, g(b300), (S('c5c'), 13.6), fo=q, lufs=-20.5)
    cue('colossus', b300, S('c5d') - .1, (b300, 49.9), fo=.7, hit=True, lufs=-17.5)
    cue('vision', S('c5d') - .1, S('c5e') - .2, (S('c5d'), 107.2), lufs=-20.5)
    cue('think', S('c5e') - .2, S('c5f') - .2, (S('c5e'), 119.0), fo=.7, lufs=-21.5)
    cue('night', S('c5f'), g(two), (S('c5f'), 75.6), fo=q, hit=True, lufs=-19.5)
    cue('night', two, g(W('c5f', '开场那位')), (two, 93.3), fo=.3, hit=True, lufs=-17.5)
    cue('serene', g(W('c5f', '开场那位')), S('c5g') - .2, (W('c5f', '开场那位'), 84.0), fo=.7, lufs=-24)
    cue('parting', S('c5g') - .2, g(bn1), (S('c5g'), 47.0), fo=q, lufs=-21)
    cue('parting', bn1, S('c5h') - .1, (bn1, 98.0), fo=.8, hit=True, lufs=-19)
    cue('era', S('c5h') - .2, g(c('ch6')), (S('c5h'), 25.0), fo=q, lufs=-19.5)
    # 六 五年以后：行走 → 全部卖光（落空）→ 三条线索 → 抽空（没有证据）→ 逆风 → 下跌 → 叠砖 → 粗算 → 安达揭晓 → 流水（浮存金）→ 边界
    out, d9, b17b, chubb, jan = W('c6b', '全部卖光'), W('c6f', '怡安一天就'), W('c6g', '花一百七十亿'), W('c6i', '就是赔了'), W('c6e', '还记得')
    cue('ghost', c('ch6'), g(out), (c('ch6'), 2.0), fo=q, hit=True, lufs=-19.5)
    cue('ghost', out, S('c6c') - .1, (out, 103.6), fo=.9, hit=True, lufs=-18)
    cue('march', S('c6c') - .2, S('c6d') - .3, (S('c6c'), 104.0), fo=.8, lufs=-21)
    cue('water', S('c6d') - .2, S('c6e') - .3, (S('c6d'), 162.5), fo=.8, lufs=-24)
    cue('night', S('c6e'), g(jan), (S('c6e'), 110.6), fo=q, hit=True, lufs=-20)
    cue('night', jan, S('c6f') - .1, (jan, 165.5), fo=.7, hit=True, lufs=-20)
    cue('unans', S('c6f') - .1, g(d9), (S('c6f'), 98.0), fo=q, lufs=-20.5)
    cue('stages', d9, S('c6g') - .2, (d9, 7.3), fo=.8, hit=True, lufs=-18.5)
    cue('hand', S('c6g') - .2, g(b17b), (S('c6g'), 184.0), fo=q, lufs=-20)
    cue('hand', b17b, S('c6h') - .1, (b17b, 330.0), fo=.8, hit=True, lufs=-18)
    cue('march', S('c6h') - .2, S('c6i') - .2, (S('c6h'), 130.0), lufs=-21.5) if False else cue('comfy', S('c6h') - .2, S('c6i') - .2, (S('c6h'), 165.4), lufs=-21)
    cue('touch5', S('c6i') - .2, g(chubb), (S('c6i'), 23.7), fo=q, lufs=-21)
    cue('day', chubb, S('c6j') - .2, (chubb, 70.8), fo=.9, hit=True, lufs=-17.5)
    cue('water', S('c6j') - .2, S('c6k') - .2, (S('c6j'), 185.3), lufs=-21)
    cue('sea', S('c6k'), g(c('ch7')), (S('c6k'), 75.3), fo=.8, hit=True, lufs=-20)
    # 七 带走什么：动机转明亮 → 名单 → 三条时间 → 两个问题 → 动机收束 → 比亚迪 → 标志
    cue('water', c('ch7'), S('c7b') - .2, (c('ch7'), 240.0), hit=True, lufs=-19)
    cue('vision', S('c7b') - .2, S('c7c') - .2, (S('c7b'), 122.4 + 25), lufs=-21)
    cue('arcadia', S('c7c'), S('c7d') - .2, (S('c7c'), 20.1), hit=True, lufs=-20)
    cue('touch5', S('c7d') - .2, S('c7e') - .3, (S('c7d'), 95.2), lufs=-20.5)
    cue('water', S('c7e') - .2, S('p1') - .4, (S('c7e'), 285.0), fo=1.6, lufs=-20)
    cue('dreams', S('p1') - .2, g(S('p3')), (S('p1'), 300.0), fo=q, lufs=-20)
    cue('majestic', S('p3'), TL['total'] + .5, (S('p3'), 155.0), hit=True, fo=2.2, lufs=-17.5)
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
