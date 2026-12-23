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
STORY = dict(h1=.5, h2=.9, h3=.6, h4=1.1, h5=.8, h6=.9,
    c1a=.6, c1b=.5, c1c=.7, c1d=.6, c1e=.9, c1f=.9, c1g=.7, c1h=.8, c1i=1.4,
    c2a=.5, c2b=.5, c2c=.7, c2d=.9, c2e=.6, c2f=.8, c2g=.6, c2h=.9, c2i=.9, c2j=1.0, c2k=1.0,
    c3a=.6, c3b=.6, c3c=1.0, c3d=.5, c3e=.6, c3f=.5, c3g=1.0, c3h=.0, c3i=1.4,
    c4a=.8, c4b=.6, c4c=.6, c4d=.9, c4e=.8, c4f=.7, c4g=.5, c4h=.9, c4i=.9, c4j=1.3, c4k=.7, c4l=1.4,
    c5a=.9, c5b=.7, c5c=.7, c5d=.6, c5e=.8, c5f=1.0, c5g=.6, c5h=1.0, c5i=.6, c5j=.7, c5k=1.0,
    c6a=.8, c6b=.7, c6c=.7, c6d=.8, c6e=.8, c6f=.7, c6g=.7, c6h=.7, c6i=.7, c6j=1.1,
    c7a=.8, c7b=.0, c7c=.7, c7d=.7, c7d2=.7, c7e=.7, c7f=.7, c7g=1.4,
    c8a=.8, c8b=.7, c8c=.6, c8d=.7, c8e=1.3,
    c9a=.8, c9b=.8, c9c=.6, c9d=.7, c9e=.7, c9f=1.2,
    c10a=.8, c10b=.6, c10c=.7, c10d=.7, c10e=.6, c10f=.8, c10g=.9, c10h=.7, c10i=.7, c10j=1.4,
    c11a=.7, c11b=.7, c11c=.7, c11d=.7, c11e=1.8,
    e1=1.2, e2=1.0, e3=.8, e4=.8, e5=.0, e6=.9, e7=1.2, e8=1.0, e9=1.2, e10=1.6)
SOT_PRE = .75              # 旁白 → 原声
SOT_AFTER = {'pricing': 1.0, 'mcoke': .9, 'davy': 1.3}     # 原声说完到下一句旁白的空气
MONT = 41.0                # 尾声蒙太奇（无旁白）
END_HOLD, DISSOLVE, POST_LOGO = 0.4, 1.0, 7.4
ORDER = ['hook'] + [f'ch{k}' for k in range(1, 13)]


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
        m = vo[lid]; segs.append(dict(id=lid, ch=ch, text=l[2], start=round(t, 3), dur=m['dur'], ct=even(m['ct'])))
        for sid, so in SOTS.items():
            if so['after'] != lid: continue
            sm = sot[sid]; ts_ = t + m['dur'] + SOT_PRE
            segs.append(dict(id='sot_' + sid, ch=ch, kind='sot', text='', start=round(ts_, 3), dur=sm['dur'], lead=sm.get('lead', 0), len=sm.get('len', sm['dur']), ph=[[a - sm['lead'], b - sm['lead']] for a, b in sm['ph']], ct=[]))
    last = segs[-1]; M = last['start'] + last['dur'] + STORY[last['id']]; E = M + MONT
    for a, b in zip(ORDER, ORDER[1:]): chapters[a][1] = chapters['title'][0] if a == 'hook' else chapters[b][0]
    chapters['ch12'][1] = M; chapters['mont'] = [M, E]
    logo = E + END_HOLD + DISSOLVE; total = logo + POST_LOGO; chapters['end'] = [E, total]
    tl = dict(total=round(total, 3), segs=segs, chapters=chapters, logo=round(logo, 3), dissolve=DISSOLVE)
    json.dump(tl, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    return tl


if __name__ == '__main__':
    tl = build(sys.argv[1])
    print('total %.2f s = %d:%05.2f' % (tl['total'], tl['total'] // 60, tl['total'] % 60))
    for k, v in tl['chapters'].items(): print(k, [round(x, 2) for x in v])
