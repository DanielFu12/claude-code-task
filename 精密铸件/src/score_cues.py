"""配乐（第二版，按第二季第一期教训重做）：用高质量授权音乐按叙事剪辑、卡点，取代 score.py 的程序作曲。

曲目：Kevin MacLeod（incompetech.com），CC BY 4.0，可商用，片尾与 docs/SOURCES.md 署名。源文件下载到 work/music_src/（不入库）。
做法：
  · 每个 cue 把某首曲子的一段 [τa, τb] 放到时间线 [Ta, Tb]；两个锚点之间允许 ±3% 以内的变速（ffmpeg atempo，听不出来），
    让曲子里选好的重拍（段落进入、乐队齐奏）正好落在旁白的关键词或画面切换上；
  · “抽空再重拍”：重拍前留 0.4–0.6 秒真正的静默；设问处整段静默；
  · 不循环：同一首曲子的同一段不重复使用；每个 cue 都取曲子里有发展的段落（引子、推进、高潮），按能量曲线排；
  · 输出 WORK/music/score_raw.wav（48 kHz 立体声，−18 LUFS）与 beats.json（重拍时刻给画面用）。
python3 src/score_cues.py WORK [起-止秒]      # 可只渲染一段（做小样）
第二季第四期（精密铸件）曲目与卡点见 plan()。
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

WORK = sys.argv[1] if len(sys.argv) > 1 else 'work'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(WORK, 'music_src')
SR = 48000
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
SEG = {s['id']: s for s in TL['segs']}
CH = TL['chapters']
_SAY = {l[0]: (l[3] or l[2]) for l in LINES}

TRACKS = {   # 简称: (文件名, 作者, 授权, 链接)
    'plans': ('Plans in Motion.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'fanfare': ('Fanfare for Space.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'gloom': ('Oppressive Gloom.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'hope': ('Eternal Hope.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'mecha': ('Mechanolith.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'builder': ('The Builder.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'shiny': ('Shiny Tech.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'techtalk': ('Tech Talk.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'static': ('Static Motion.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'clash': ('Clash Defiant.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'storm': ('Stormfront.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'earth': ('Earth Prelude.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'impact': ('Impact Prelude.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'lord': ('Lord of the Land.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'unans': ('Unanswered Questions.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'echoes': ('Echoes of Time v2.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'course': ('Stay the Course.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'gather': ('Gathering Darkness.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'vigil': ('Night Vigil.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'road': ('Long Road Ahead.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'sovereign': ('Sovereign.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'dreamer': ('Dreamer.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'danse': ('Danse Morialta.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
    'firesong': ('Firesong.mp3', 'Kevin MacLeod', 'CC BY 4.0', 'https://incompetech.com'),
}


def S(i): return SEG[i]['start']
def E(i): return SEG[i]['start'] + SEG[i]['dur']


def WT(i, sub):
    k = _SAY[i].find(sub)
    if k < 0: raise KeyError((i, sub))
    for idx, tt in SEG[i].get('ct', []):
        if idx >= k: return S(i) + tt
    return S(i) + SEG[i]['dur'] * k / max(len(_SAY[i]), 1)


_cache = {}
def load(name, ta, tb, rate):
    """取曲子 [ta, tb]，按 rate 变速（rate>1 变快），返回 48k 立体声"""
    key = (name, round(ta, 3), round(tb, 3), round(rate, 5))
    if key not in _cache:
        assert 0.97 <= rate <= 1.03, f'{name} 变速 {rate:.3f} 超过 ±3%'
        f = os.path.join(SRC, TRACKS[name][0])
        af = f'atempo={rate:.5f}' if abs(rate - 1) > 1e-4 else 'anull'
        pre = max(0.0, -ta); ta0 = max(ta, 0.0)              # 起点早于曲子开头：前面补静音
        x = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ta0:.3f}', '-t', f'{tb - ta0:.3f}', '-i', f, '-af', af,
                            '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        y = np.frombuffer(x, np.float32).reshape(-1, 2)
        _cache[key] = np.concatenate([np.zeros((int(pre / rate * SR), 2), np.float32), y])
    return _cache[key]


CUES = []      # dict(name, Ta, Tb, ta, tb, fi, fo, db)
HITS = []      # 重拍时刻（画面闪光、混音时短暂放开闪避）


def cue(name, Ta, Tb, anchor, rate=1.0, fi=0.08, fo=0.25, db=0.0, hit=False, lufs=None):
    """anchor = (T, τ)：曲子 τ 处落在时间线 T；rate 为变速；lufs：把这一段的响度对齐到给定值（第二章起用，代替手调 db）"""
    T0, t0 = anchor
    ta = t0 + (Ta - T0) * rate; tb = t0 + (Tb - T0) * rate
    for c in CUES:                                        # 不循环：同一首曲子的同一段不重复使用
        if c['name'] == name and min(c['tb'], tb) - max(c['ta'], ta) > 0.5:
            raise ValueError(f'{name} 曲中 {ta:.1f}–{tb:.1f} 与已用的 {c["ta"]:.1f}–{c["tb"]:.1f} 重复')
    CUES.append(dict(name=name, Ta=Ta, Tb=Tb, ta=ta, tb=tb, rate=rate, fi=fi, fo=fo, db=db, lufs=lufs))
    if hit: HITS.append(round(T0, 3))


def cue2(name, Ta, Tb, a1, a2, **kw):
    """两个锚点 (T1, τ1)、(T2, τ2)：按两点定变速，保证两个重拍都对齐"""
    (T1, t1), (T2, t2) = a1, a2
    cue(name, Ta, Tb, a1, rate=(t2 - t1) / (T2 - T1), **kw)


def plan():
    title = CH['title'][0]; ch = lambda k: CH[k][0]
    G = 0.42                                              # 重拍前的静默
    # ======== 开场（第四期）
    #   Plans in Motion（136 拍，明亮的拨奏脉冲）从第一拍进入，旁白在两拍后开口；
    #   “三百二十七亿”前抽空 → Fanfare for Space 40.0 s 的铜管齐奏（揭晓买价）；
    #   “减值”一句换 Oppressive Gloom 的低沉铺底（引语卡“付的钱太多了”下面只留铺底）；
    #   “同行里最好的”换 Eternal Hope 的柔和长音；设问几乎静默；片名落在 Mechanolith 2.5 s 的机械重拍上
    t327 = WT('h3', '三百二十七亿')
    cue('plans', 0.0, t327 - G, (0.0, 1.95), fi=0.02, fo=0.10, db=-1.0)
    cue('fanfare', t327 - 0.02, S('h4') + 0.6, (t327, 40.0), fi=0.01, fo=1.6, db=0.0, hit=True)
    cue('gloom', S('h4') - 0.2, S('h5') - 0.3, (S('h4') - 0.2, 0.2), fi=1.2, fo=0.8, db=-2.0)
    cue('hope', S('h5') - 0.6, title - G, (S('h5') - 0.6, 41.6), fi=0.8, fo=0.10, db=8.0)
    cue('mecha', title - 0.02, ch('ch1') + 1.2, (title, 2.5), fi=0.01, fo=1.0, db=0.0, hit=True)
    # ======== 第一章 太阳谷的报价：The Builder（123 拍，一步步搭起来）；章卡落在 7.3 s 的进入；
    #   “开出每股两百三十五”前抽空 → 64.4 s 的进入；“收购完成”落在 95.6 s 的进入
    t235 = WT('c1c', '开出每股'); tdone = S('c1f')
    cue('builder', ch('ch1') - 0.02, t235 - G, (ch('ch1'), 7.3), fi=0.01, fo=0.10, db=-1.0, hit=True)
    cue2('builder', t235 - 0.02, ch('ch2') + 0.3, (t235, 64.4), (tdone, 95.6), fi=0.01, fo=1.0, db=0.0, hit=True)
    HITS.append(round(tdone, 3))
    # ======== 第二章 它造什么：Shiny Tech（明亮的拨奏，6.4 s 进入落在章节卡）→“一千三百”落在 Tech Talk 82.1 s 的进入（揭晓）
    #   →“五万吨”换 Static Motion 90.5 s 的低音进入（锻压机，低音加重），收住到第三章
    c2 = ch('ch2'); t1300 = WT('c2c', '一千三百'); t5w = WT('c2e', '五万吨')
    cue('shiny', c2 - 0.02, t1300 - G, (c2, 6.4), fi=0.01, fo=0.10, hit=True, lufs=-19)
    cue('techtalk', t1300 - 0.02, t5w - G, (t1300, 82.1), fi=0.01, fo=0.10, hit=True, lufs=-19)
    cue('static', t5w - 0.02, ch('ch3') - G, (t5w, 90.5), fi=0.01, fo=0.10, hit=True, lufs=-19)
    # ======== 第三章 护城河：Clash Defiant（坚定，章节卡重拍）→“第二关”落在 Stormfront 78.6 s 的进入
    #   → 失火一句抽空，只留 Earth Prelude 的铺底 →“没有一家客户”落在 Impact Prelude 29.4 s 的重拍
    #   → 客户不甘心一句回落到 Lord of the Land →“那巴菲特错在哪”前抽空，章节卡重拍
    c3 = ch('ch3'); tg2 = S('c3c'); tfire = WT('c3e', '二零二五年'); tzero = WT('c3f', '没有一家'); tq = WT('c3i', '那巴菲特')
    cue('clash', c3 - 0.02, tg2 - G, (c3, 0.0), fi=0.01, fo=0.10, hit=True, lufs=-19)
    cue('storm', tg2 - 0.02, tfire - G, (tg2, 78.6), fi=0.01, fo=0.30, hit=True, lufs=-19)
    cue('earth', tfire - 0.1, tzero - G, (tfire - 0.1, 4.1), fi=0.6, fo=0.10, lufs=-23)
    cue('impact', tzero - 0.02, S('c3h') + 0.5, (tzero, 29.4), fi=0.01, fo=1.2, hit=True, lufs=-18)
    cue('lord', S('c3h') - 0.3, tq - G, (S('c3h') - 0.3, 62.8), fi=0.8, fo=0.10, lufs=-21)
    # ======== 第四章 贵在哪：Unanswered Questions（悬疑，23.4 s 进入落在章节卡）→“二十一倍”前抽空，落在 85.6 s 的齐奏
    #   → 回顾 · 可口可乐换 Echoes of Time 的回顾动机 → 商誉一句 Stay the Course 低音推进
    #   → 董事会的疑问回到 Unanswered Questions 117.9 s →“几年后”前抽空，章节卡重拍
    c4 = ch('ch4'); t21 = WT('c4b', '二十一倍'); tyrs = WT('c4g', '几年后')
    cue('unans', c4 - 0.02, t21 - G, (c4, 23.4), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('unans', t21 - 0.02, S('c4c') - 0.2, (t21, 85.6), fi=0.01, fo=0.6, hit=True, lufs=-18)
    cue('echoes', S('c4c') - 0.4, S('c4e') - 0.2, (S('c4c') - 0.4, 10.1), fi=0.5, fo=0.6, lufs=-21)
    cue('course', S('c4e') - 0.3, S('c4f') - 0.2, (S('c4e') - 0.3, 18.7), fi=0.4, fo=0.5, lufs=-20)
    cue('unans', S('c4f') - 0.3, tyrs - G, (S('c4f') - 0.3, 117.9), fi=0.3, fo=0.10, lufs=-20)
    # ======== 第五章 周期来了：Gathering Darkness（低沉，2.0 s 进入落在章节卡）→ 疫情一句前抽空，落在 Night Vigil 38.9 s
    #   →“约一百亿”前抽空，落在 Night Vigil 75.6 s 的重拍 → 引语卡下面只留 Earth Prelude 的铺底
    c5 = ch('ch5'); tcov = S('c5b'); t100 = WT('c5d', '约一百亿')
    cue('gather', c5 - 0.02, tcov - G, (c5, 2.0), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('vigil', tcov - 0.02, t100 - G, (tcov, 38.9), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('vigil', t100 - 0.02, S('c5e') - 0.2, (t100, 75.6), fi=0.01, fo=0.8, hit=True, lufs=-18)
    cue('earth', S('c5e') - 0.5, ch('ch6') - G, (S('c5e') - 0.5, 124.1), fi=0.8, fo=0.10, lufs=-23)
    # ======== 第六章 买贵了就是买错了吗：Long Road Ahead（回暖，16.6 s 进入落在章节卡）→“约二十五亿”落在 101.4 s（小高潮）
    #   →“可是”抽空，只剩 Sovereign 的单音铺底 → 回顾 · 可口可乐换 Echoes of Time 105.3 s 的回顾动机，收住
    c6 = ch('ch6'); t25 = WT('c6b', '约二十五亿'); tbut = WT('c6c', '可是')
    cue('road', c6 - 0.02, t25 - G, (c6, 16.6), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('road', t25 - 0.02, tbut - G, (t25, 101.4), fi=0.01, fo=0.10, hit=True, lufs=-18)
    cue('sovereign', tbut - 0.05, S('c6d') - 0.2, (tbut - 0.05, 8.0), fi=0.3, fo=0.6, lufs=-23)
    cue('echoes', S('c6d') - 0.4, ch('ch7') - G, (S('c6d') - 0.4, 105.3), fi=0.5, fo=0.10, lufs=-21)
    # ======== 第七章 带走什么：Dreamer（明亮、上行，9.4 s 进入落在章节卡）→“好公司，也要买在好价格上”落在 90.9 s 的全奏
    #   → 下期预告 Danse Morialta（悬疑）→ logo 前抽空，Firesong 5.5 s 的重拍落在 logo 上
    c7 = ch('ch7'); tgood = S('c7e'); logo = TL['logo']
    cue('dreamer', c7 - 0.02, tgood - G, (c7, 9.4), fi=0.01, fo=0.10, hit=True, lufs=-20)
    cue('dreamer', tgood - 0.02, S('p1') - 0.2, (tgood, 90.9), fi=0.01, fo=0.8, hit=True, lufs=-18)
    cue('danse', S('p1') - 0.4, logo - G, (S('p1') - 0.4, 9.4), fi=0.6, fo=0.10, lufs=-21)
    cue('firesong', logo - 0.02, TL['total'] + 0.8, (logo, 5.5), fi=0.01, fo=2.5, hit=True, lufs=-17)


def render(t_from=0.0, t_to=None):
    plan()
    total = TL['total'] + 1.0
    N = int(total * SR); out = np.zeros((N, 2), np.float32)
    for c in CUES:
        if t_to is not None and c['Ta'] > t_to: continue
        x = load(c['name'], c['ta'], c['tb'], c['rate'])
        n = min(len(x), int((c['Tb'] - c['Ta']) * SR))
        x = x[:n] * 10 ** (c['db'] / 20)
        if c.get('lufs') is not None and n > SR:                  # 本段响度对齐（相对开场小样的 −18 LUFS 基准）
            import pyloudnorm as pyln
            L = pyln.Meter(SR).integrated_loudness(x)
            if np.isfinite(L): x = x * 10 ** ((c['lufs'] - L) / 20)
        fi, fo = int(c['fi'] * SR), int(c['fo'] * SR)
        if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo: x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        p = int(c['Ta'] * SR); e = min(p + n, N)
        out[p:e] += x[:e - p]
    import pyloudnorm as pyln
    seg = out[int(t_from * SR):int((t_to or total) * SR)]
    out *= 10 ** ((-18.0 - pyln.Meter(SR).integrated_loudness(seg)) / 20)
    os.makedirs(os.path.join(WORK, 'music'), exist_ok=True)
    sf.write(os.path.join(WORK, 'music', 'score_raw.wav'), out, SR, subtype='PCM_24')
    # 节拍：取每个 cue 所用曲子的节拍，映射到时间线（画面的节拍脉动用）
    import librosa
    beats = []
    for c in CUES:
        y, sr = librosa.load(os.path.join(SRC, TRACKS[c['name']][0]), sr=22050, offset=max(c['ta'], 0), duration=c['tb'] - c['ta'])
        _, b = librosa.beat.beat_track(y=y, sr=sr)
        beats += [round(c['Ta'] + float(t) / c['rate'], 3) for t in librosa.frames_to_time(b, sr=sr)]
    json.dump(dict(beats=sorted(beats), hits=sorted(HITS), soft=[]), open(os.path.join(WORK, 'music', 'beats.json'), 'w'))
    print('cues', len(CUES), 'hits', sorted(HITS))
    for c in CUES: print(f"  {c['name']:10} T {c['Ta']:7.2f}–{c['Tb']:7.2f}  曲中 {c['ta']:7.2f}–{c['tb']:7.2f}  变速 {c['rate']:.4f}")


if __name__ == '__main__':
    a, b = (map(float, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0.0, None))
    render(a, b)
