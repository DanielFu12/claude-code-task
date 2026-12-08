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
SRC = dict(hook='hook.mp3', champ='champion.mp3', drive='drive.mp3', synth='synth.mp3', dark='dark.mp3', climax='climax.mp3',
           lesson='lesson.mp3', tao='tao.mp3')
SRC_END = dict(hook=61.0, champ=181.0, drive=174.5, synth=177.8, dark=139.5, climax=121.0, lesson=161.0, tao=161.0)

# 章：配乐源、源内重拍时刻（章节卡落点）、章节卡时长（重拍→开口）、章尾留白
PLAN = {
    'hook': dict(src='hook',   hit=0.0,     lead=3.0),
    'fp':   dict(src='hook',   hit=48.019,  lead=3.2),             # 片名在这个重拍上炸开
    'arch': dict(src='champ',  hit=83.313,  lead=2.6, tail=1.4),
    'A':    dict(src='drive',  hit=18.396,  lead=2.6, tail=1.4),
    'B':    dict(src='synth',  hit=16.115,  lead=2.6, tail=1.4),
    'C':    dict(src='lesson', hit=7.593,   lead=2.6, tail=1.4),
    'neg':  dict(src='dark',   hit=16.086,  lead=2.6, tail=1.4),
    'L':    dict(src='tao',    hit=58.317,  lead=2.6, tail=1.4),
    'val':  dict(src='drive',  hit=114.44,  lead=2.6, tail=1.4),
    'end':  dict(src='climax', hit=37.454,  lead=3.7),
}
# 第一性原理一章后半：champion 的引子接在片名曲后面，它的大落点正好砸在“经济利润”公式上，
# 再一路连到三大维度的章节卡（champion 第二个重拍），所以这一章的留白由两拍之差决定
FP_DROP = dict(src='champ', at=32.107, cue='ep')
# 章内停顿：在该提示点之前的停顿里加静音（秒）
HOLDS = {
    'fp':  {'pos': 0.5, 'q0': 1.6, 'q1': 0.5, 'q4': 0.9, 'dec': 2.0, 'regen': 2.0},
    'end': {'rare': 2.5, 'rare2': 1.2},
}
# 章内落拍：停顿长度自动算出，让该提示点正好落在源曲的这个重拍上（同时记为重拍特效）
HOLD_TO = {
    'A':   {'peak': 75.535},          # “周期见顶”落在副歌重拍
    'C':   {'cap': 120.111},          # 苹果“少了四成多”之后，凯歌段落进来
    'neg': {'cut': 48.089, 'cam': 75.84},
    'end': {'fin': 85.444},           # 最后一句落在终曲最大的重拍上
}
OUTRO_AT = 106.789     # 片尾品牌在终章最后一记重拍上出现（climax 源内时刻）


def build(work):
    T = {}; music = []; hits = []
    H = 0.0
    chs = {k: voice.chapter(work, k) for k in ORDER}
    for k in ORDER:
        P = PLAN[k]; c = chs[k]
        vo = H + P['lead']
        hl = dict(HOLDS.get(k, {}))
        inner = []
        # 逐个求“落拍”停顿：按提示点先后，先算前面的停顿
        for q, src_t in sorted(HOLD_TO.get(k, {}).items(), key=lambda x: c['cues'][x[0]]):
            pre = sum(s for qq, s in hl.items() if c['cues'][qq] <= c['cues'][q] + 1e-6 and qq != q)
            natural = vo + c['cues'][q] + pre
            target = H + src_t - P['hit']
            need = target - natural + hl.get(q, 0.0)
            assert 0.15 <= need <= 6.0, (k, q, need)
            hl[q] = need; inner.append(target)
        holds = sorted((c['cues'][q], s) for q, s in hl.items())
        def shift(x):
            return x + sum(s for (tq, s) in holds if x >= tq - 1e-6)
        dur = c['dur'] + sum(s for _, s in holds)
        T[k] = dict(hit=H, vo=vo, dur=dur, cues={q: vo + shift(v) for q, v in c['cues'].items()},
                    subs=[[vo + shift(a), vo + shift(b), s] for a, b, s in c['subs']],
                    holds=[[tq, s] for tq, s in holds], src=P['src'], src_hit=P['hit'])
        if k == 'hook':
            nxt = PLAN['fp']['hit']                         # 片名重拍由源曲决定
        elif k == 'fp':
            ep = T[k]['cues'][FP_DROP['cue']]
            nxt = ep + PLAN['arch']['hit'] - FP_DROP['at']
            T[k]['drop'] = ep
            assert nxt >= vo + dur + 0.8, ('fp too long', nxt - vo - dur)
            inner.append(ep)
        elif k == 'end':
            nxt = None
        else:
            nxt = vo + dur + P['tail']
        T[k]['next'] = nxt
        hits.append(H); hits += inner
        if nxt is None: break
        H = nxt
    # 配乐：每章从自己的重拍处起播；章与章在下一章重拍处交接（前一段在重拍前 0.35 秒内收掉，“抽空”再重击）
    fp = T['fp']; ep = fp['drop']
    music.append(['hook', 0.0, SRC_END['hook'] - 0.5, 0.0, 0.0, 1.2])           # 片头 + 片名，同一首
    ch_in = SRC_END['hook'] - 2.0                                              # champion 引子在片名曲收尾时淡入
    ch_off = ep - FP_DROP['at']
    music.append(['champ', ch_in - ch_off, T['arch']['next'] - ch_off, ch_in, 1.5, 0.35])   # 一直连到三大维度章尾
    for k in ORDER:
        if k in ('hook', 'fp', 'arch'): continue
        t = T[k]; src = t['src']; off = t['hit'] - t['src_hit']
        a, b = t['hit'], t['next'] if t['next'] is not None else off + SRC_END[src]
        fi, fo = 0.02, 0.35
        if k == 'end': fi = 0.0
        music.append([src, a - off, b - off, a, fi, fo])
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
        print('%-5s hit %6.2f  vo %6.2f  end %6.2f  next %s  holds %s' % (k, t['hit'], t['vo'], t['vo'] + t['dur'], t['next'], [(round(a,1),round(b,2)) for a,b in t['holds']]))
    for m in o['music']: print('  music', m)
    print('outro %.2f  dur %.2f' % (o['outro'], o['dur']))
