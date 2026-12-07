"""时间线：章节卡对齐配乐重拍；章内旁白一条录完，只在少数停顿里“多停一口气”，让揭晓点落在配乐的下一个重拍上。

输出 WORK/timeline.json：
  chapters[k] = {hit, vo, end, cues{名字: 绝对秒}, subs[[t0,t1,文字]], holds[[章内时刻, 秒]]}
  music = [[源, 源起, 源止, 放置起点, 淡入, 淡出]]
  hits = [重拍绝对时刻]（画面闪光、冲击波、低频重击音效共用）
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import ORDER
import voice

# 源曲（都是本仓库其他分支用 Lyria 生成的原创配乐，出处见 README）
SRC = dict(hook='hook.mp3', champ='champion.mp3', drive='drive.mp3', synth='synth.mp3', dark='dark.mp3', climax='climax.mp3')
SRC_END = dict(hook=61.0, champ=181.0, drive=174.5, synth=177.8, dark=139.5, climax=121.0)

# 章：配乐源、源内重拍时刻、章节卡时长（重拍→开口）、章尾留白
PLAN = {
    'hook':  dict(src='hook',   hit=0.0,     lead=3.0),
    'core':  dict(src='hook',   hit=48.019,  lead=3.2, tail=1.6),     # 片名在这个重拍上炸开
    'L0':    dict(src='champ',  hit=32.119,  lead=2.6, tail=1.4),
    'L1':    dict(src='drive',  hit=18.396,  lead=2.6, tail=1.4),
    'L2':    dict(src='drive',  hit=114.44,  lead=2.6, tail=1.4),
    'L3':    dict(src='synth',  hit=16.115,  lead=2.6, tail=1.4),
    'L4':    dict(src='dark',   hit=16.086,  lead=2.6, tail=1.4),
    'L5':    dict(src='champ',  hit=83.313,  lead=2.6, tail=1.4),
    'map':   dict(src='climax', hit=37.454,  lead=1.6),
    'end':   dict(src='climax', hit=74.159,  lead=3.7),
}
# 章内“多停一口气”：在该提示点之前的停顿里加静音（秒），让它落在配乐重拍上
HOLDS = {
    'L1': {'cyc': 1.3},      # “还要提防一个坑”落在副歌重拍
    'L2': {'sum': 1.6},      # “13.5 亿”落在大重拍
    'L3': {'bad': 1.9},      # “最怕的是另一种”落在主歌重拍
    'L4': {'imp': 0.8},      # “154 亿美元的减值”落在能量抬升
    'L5': {'bk': 1.8},       # “柯达申请破产保护”落在第二段重拍
}
# 章内的额外重拍（源内时刻 → 画面同步闪光）
INNER = {'L0': [58.526], 'L1': [75.54], 'L2': [134.972], 'L3': [72.115], 'L4': [24.091, 48.089], 'L5': [115.322],
         'end': [85.455, 106.789]}
OUTRO_AT = 106.789     # 片尾品牌在终章最后一记重拍上出现（climax 源内时刻）


def build(work):
    T = {}; music = []; hits = []
    H = 0.0
    chs = {k: voice.chapter(work, k) for k in ORDER}
    for i, k in enumerate(ORDER):
        P = PLAN[k]; c = chs[k]
        holds = sorted((c['cues'][q], s) for q, s in HOLDS.get(k, {}).items())
        def shift(x):
            return x + sum(s for (tq, s) in holds if x >= tq - 1e-6)
        vo = H + P['lead']
        dur = c['dur'] + sum(s for _, s in holds)
        T[k] = dict(hit=H, vo=vo, dur=dur, cues={q: vo + shift(v) for q, v in c['cues'].items()},
                    subs=[[vo + shift(a), vo + shift(b), s] for a, b, s in c['subs']],
                    holds=[[tq, s] for tq, s in holds], src=P['src'], src_hit=P['hit'])
        if k == 'hook':
            nxt = PLAN['core']['hit']                       # 片名重拍由源曲决定
        elif k == 'map':
            nxt = H + (PLAN['end']['hit'] - P['hit'])       # 与终章同一首曲子，连续
            assert nxt >= vo + dur + 0.4, ('map too long', nxt - vo - dur)
        elif k == 'end':
            nxt = None
        else:
            nxt = vo + dur + P['tail']
        T[k]['next'] = nxt
        hits.append(H)
        for s in INNER.get(k, []): hits.append(H + s - P['hit'])
        if nxt is None: break
        H = nxt
    # 配乐：每章从自己的重拍处起播；章与章在下一章重拍处交接（前一段在重拍前 0.35 秒内收掉，“抽空”再重击）
    for k in ORDER:
        t = T[k]; src = t['src']; off = t['hit'] - t['src_hit']
        if k == 'hook': continue                                   # 片头与片名同一首曲子，连续播放
        a, b = t['hit'], t['next'] if t['next'] is not None else off + SRC_END[src]
        fi, fo = 0.02, 0.35
        if k == 'core': a, b, fo = 0.0, off + SRC_END['hook'] - 0.5, 1.2
        if k == 'map': fo = 0.0                                    # 与终章同一首曲子，连续
        if k == 'end': fi = 0.0
        music.append([src, a - off, b - off, a, fi, fo])
    # 公式一章：片名曲收尾后，接 champion 的引子，让它的第一个重拍正好落在第一层的章节卡上
    L0 = T['L0']; ch_off = L0['hit'] - PLAN['L0']['hit']
    music.append(['champ', 0.0, PLAN['L0']['hit'], ch_off, 2.5, 0.3])
    end = T['end']
    outro = end['hit'] + OUTRO_AT - PLAN['end']['hit']
    dur = end['hit'] + SRC_END['climax'] - PLAN['end']['hit'] + 0.5
    out = dict(chapters=T, music=music, hits=sorted(hits), outro=outro, dur=dur, order=ORDER)
    json.dump(out, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    o = build(sys.argv[1])
    for k in ORDER:
        t = o['chapters'][k]
        print('%-5s hit %6.2f  vo %6.2f  end %6.2f  next %s' % (k, t['hit'], t['vo'], t['vo'] + t['dur'], t['next']))
    for m in o['music']: print('  music', m)
    print('outro %.2f  dur %.2f' % (o['outro'], o['dur']))
