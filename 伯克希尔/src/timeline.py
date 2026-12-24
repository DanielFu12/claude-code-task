"""根据旁白排出全片时间线：WORK/timeline.json（docs/旁白一致性与自然衔接.md 第二节 5）

整篇旁白一次合成（src/tts_take.py），src/voice_build.py 在停顿正中切成逐句；这里：
  · 段内首尾相接：t_next = t + dur + 原录音里的自然间隔（vo.json 的 gap），不插停顿——放回去就是原来那一条录音；
  · 只在“本来就该停”的地方留白：片名、本章要点卡 + 章节卡、屏幕引语卡（引语读完再接下一句）；
  · 少数关键句之后加“讲故事的停顿”（0.6–1.3 秒），比整体放慢更有效；
  · 配乐反过来按这里给出的叙事节点逐帧对位（src/music.py），旁白不为音乐让步。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SOTS

HOOK_START = 0.9           # 开场：织机声起，第一句
AFTER_HOOK = 1.1           # “到底学会了什么？”之后留两拍
TITLE_HOLD = 3.6           # 片名
CHAPTER_CARD = 2.3         # 章节卡
QUOTE_HOLD = {}
# 讲故事的停顿：只放在“该停”的地方——揭晓、转折、数字落地之后（其余句子首尾相接）
STORY = dict(h1=.5, h2=.9, h3=.95, h4=1.55, h5=.8, h6=1.2, h7=.9, h8=.6,
    a1=.6, a2=.6, a3=.7, a4=.6, a5=.9, a6=.9, a7=.8, a8=.8, a9=1.4, a10=.7, a11=.7, a12=.8, a13=.9, a14=1.0, a15=1.3,
    b1=.8, b2=.7, b3=.9, b4=.6, b4b=1.1, b5=.5, b7=.8, b9=.7, b10=1.4,
    c1=.8, c2=.7, c3=1.1, c4=.8, c5=.7, c6=.8, c7=.7, c8=.8, c9=1.4,
    d2=.6, d3=.6, d4=1.0, d5=.8, d6=1.0, d7=.8, d8=.8, d9=.6, d10=.8, d11=1.4,
    e1=.7, e2=.7, e3=.8, e5=.8, e6=1.0, e7=.9, e9=1.4,
    f1=.8, f2=.7, f3=.7, f4=.8, f5=.7, f6=1.0, f7=1.0, f8=.8, f12=1.0, f13=.8, f14=1.3,
    g1=.7, g2=.9, g3=.6, g4=.9, g5=.8, g6=.8, g7=.8, g8=.7, g9=1.3,
    i1b=1.0, i2=.5, i3=.7, i4=.7, i5=.8, i6=.7, i7=.8, i8=.8, i9=1.1, i10=.6, i11=.7, i12=.8, i13=1.8,
    j1=.8, j2=1.2, j3=.6, j3b=.9, j4=.8, j5=.7, j7=1.25, j8=.8, j9=1.1, j10=.8, j11=2.0,
    k5=.9, k7=.8, k8=.7, k8b=1.1, k9=1.2, k10=1.0, k11=1.3, k12a=1.0, k12=.7, k12b=1.3, k13=1.4, k14=1.4, k15=1.6)
SOT_PRE = .75              # 旁白 → 原声
SOT_AFTER = dict(lousy=.9, pricing=1.0, good=.9, mcoke=.9, attacks=.9, sexy=.9, trick=1.0, decider=1.0, davy=1.3)     # 原声说完到下一句旁白的空气
MONT = 41.0                # 尾声蒙太奇（无旁白）
END_HOLD, DISSOLVE, POST_LOGO = 0.4, 1.0, 7.4
ORDER = ['hook'] + [f'ch{k}' for k in range(1, 11)]


# 个别句子的逐字时间戳在句尾缺失：按录音里实测的发声段补齐（字串, 起, 止；相对发声起点的秒数）
CT_ADD = dict(b5=[('芒格说', 17.17, 17.62), ('值', 17.90, 18.05), ('巴菲特最多只肯出两千五百万', 18.73, 20.78), ('心里还直打鼓', 21.12, 21.86)])
def patch(lid, text, ct):
    if lid not in CT_ADD: return ct
    p0 = text.find(CT_ADD[lid][0][0]); ct = [c for c in ct if c[0] < p0]
    for w, a, b in CT_ADD[lid]:
        k = text.index(w, p0); ct += [[k + j, round(a + (b - a) * j / len(w), 3)] for j in range(len(w))]; p0 = k + len(w)
    return ct
def even(ct):
    """参考音频映射过来的逐字时刻，个别处会挤成一团再空一段：挤住的字在这一段里匀开"""
    c = [list(x) for x in ct]; k = 0
    while k < len(c) - 1:
        j = k
        while j < len(c) - 1 and c[j + 1][1] - c[j][1] < .075: j += 1
        if j - k >= 3 and j + 1 < len(c) and c[j + 1][1] - c[j][1] > .3:
            a, b = c[k][1], c[j + 1][1]
            for q in range(k, j + 1): c[q][1] = round(a + (b - a) * (q - k) / (j + 1 - k), 3)
        k = j + 1
    return c


def build(work, quiet=False):
    vo = json.load(open(os.path.join(work, 'vo', 'vo.json')))
    sotp = os.path.join(work, 'sot', 'sot.json')
    sot = json.load(open(sotp)) if os.path.exists(sotp) else {}
    t = HOOK_START; segs, chapters, cur = [], {}, None
    for l in LINES:
        lid, ch = l[0], l[1]
        if ch != cur:
            if cur is not None:
                last = segs[-1]; t = last['start'] + last['dur'] + STORY.get(last['id'], 0)
                if cur == 'hook': chapters['title'] = [t + AFTER_HOOK - .4, t + AFTER_HOOK - .4 + TITLE_HOLD]; t = chapters['title'][1]
            chapters[ch] = [0 if ch == 'hook' else t, None]
            if ch != 'hook': t += CHAPTER_CARD
            cur = ch
        elif segs[-1].get('kind') == 'sot': t = segs[-1]['start'] + segs[-1]['dur'] + SOT_AFTER[segs[-1]['id'][4:]]
        else:
            prev = segs[-1]; t = prev['start'] + prev['dur'] + vo[prev['id']]['gap'] + QUOTE_HOLD.get(prev['id'], 0) + STORY.get(prev['id'], 0)
        m = vo[lid]; segs.append(dict(id=lid, ch=ch, text=l[2], start=round(t, 3), dur=m['dur'], ct=even(patch(lid, l[3] or l[2], m['ct']))))
        for sid, so in SOTS.items():
            if so['after'] != lid: continue
            sm = sot[sid]; ts_ = t + m['dur'] + SOT_PRE
            segs.append(dict(id='sot_' + sid, ch=ch, kind='sot', text='', start=round(ts_, 3), dur=sm['dur'], lead=sm.get('lead', 0), len=sm.get('len', sm['dur']), ph=[[a - sm['lead'], b - sm['lead']] for a, b in sm['ph']], ct=[]))
    last = segs[-1]; M = last['start'] + last['dur'] + STORY[last['id']]; E = M + MONT
    for a, b in zip(ORDER, ORDER[1:]): chapters[a][1] = chapters['title'][0] if a == 'hook' else chapters[b][0]
    chapters[ORDER[-1]][1] = M; chapters['mont'] = [M, E]
    logo = E + END_HOLD + DISSOLVE; total = logo + POST_LOGO; chapters['end'] = [E, total]
    tl = dict(total=round(total, 3), segs=segs, chapters=chapters, logo=round(logo, 3), dissolve=DISSOLVE)
    json.dump(tl, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    return tl


if __name__ == '__main__':
    tl = build(sys.argv[1])
    print('total %.2f s = %d:%05.2f' % (tl['total'], tl['total'] // 60, tl['total'] % 60))
    for k, v in tl['chapters'].items(): print(k, [round(x, 2) for x in v])
