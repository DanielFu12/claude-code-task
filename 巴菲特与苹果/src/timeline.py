"""根据旁白排出全片时间线：work/timeline.json（第二版，docs/旁白一致性与自然衔接.md 第二节 5）

旁白按章一次合成（src/tts_take.py），src/voice_build.py 在停顿正中切成逐句；这里：
  · 段内首尾相接：t_next = t + dur + 原录音里的自然间隔（vo.json 的 gap），不插停顿——放回去就是原来那一条录音；
  · 只在“本来就该停”的地方留白：“卖错了吗？”之后、片名、章节卡；
  · 少数关键句之后加“讲故事的停顿”（STORY），比整体放慢更有效；
  · 配乐按这里给出的叙事节点剪辑卡点（src/score_cues.py），旁白不为音乐让步。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, TEASE

HOOK_START = 1.2           # 开场心跳后第一句
AFTER_HOOK = 1.2           # “卖错了吗？”之后的空气（随后标题重拍）
TITLE_HOLD = 4.2           # 标题段落（含重拍）
PRE_CARD = 0.7             # 章节最后一句之后、下一章节卡之前
CHAPTER_CARD = 2.0         # 章节卡
CARD_EXTRA = {}            # 章节卡之后再多留的空气
# 讲故事的停顿：揭晓、转折、数字落地、引语之后（其余句子首尾相接，保留录音里的自然换气）
STORY = {'h1': 0.5, 'h2': 1.0, 'h3': 0.4, 'h4': 0.6,
         'c1a': 0.3, 'c1b': 0.4, 'c1c': 0.6, 'c1d': 0.6, 'c1e': 0.4, 'c1g': 0.5, 'c1h': 0.4, 'c1i': 0.6, 'c1j': 0.3, 'c1o': 0.3,
         'c1k': 0.6, 'c1l': 0.3, 'c1m': 0.3, 'c1n': 0.7, 'c1p': 0.7, 'c1q': 0.4, 'c1r': 0.6, 'c1s': 0.6,
         'c2a': 0.3, 'c2b': 0.4, 'c2c': 0.6, 'c2d': 0.6, 'c2e': 0.4, 'c2f': 0.6, 'c2j': 0.4, 'c2g': 0.3, 'c2h': 0.4, 'c2i': 0.6, 'c2k': 0.6,
         'c3a': 0.4, 'c3b': 0.5, 'c3c': 0.6, 'c3d': 0.4, 'c3e': 0.6, 'c3f': 0.5, 'c3g': 0.4, 'c3h': 0.9, 'c3i': 0.8,
         'c4a': 0.4, 'c4b': 0.6, 'c4c': 0.4, 'c4d': 0.5, 'c4e': 0.5, 'c4f': 0.6, 'c4g': 0.6, 'c4h': 0.5, 'c4i': 0.6, 'c4j': 0.6, 'c4k': 0.8,
         'c5a': 0.4, 'c5b': 0.6, 'c5c': 0.8, 'c5d': 0.4, 'c5d2': 0.5, 'c5e': 0.8, 'c5f': 0.4, 'c5g': 0.3, 'c5h': 0.3, 'c5i': 0.3, 'c5j': 0.6,
         'c5k': 0.6, 'c5l': 0.9}
END_GAP = 0.9              # 最后一句之后 → 片尾卡
TEASE_LEAD, DISSOLVE, POST_LOGO = 0.8, 1.5, 5.8   # 片尾：预告 → 文字化作粒子汇聚成 logo → 品牌字/关注语 → 淡出


def build(work, quiet=False):
    vo = json.load(open(os.path.join(work, 'vo', 'vo.json')))
    t = HOOK_START
    segs, chapters = [], {}
    cur = None
    for k, l in enumerate(LINES):
        lid, ch = l[0], l[1]
        if ch != cur:
            if cur is not None:
                last = segs[-1]; t = last['start'] + last['dur']
                if cur == 'hook':
                    t += AFTER_HOOK
                    chapters['title'] = [t, t + TITLE_HOLD]; t += TITLE_HOLD
                else:
                    t += PRE_CARD
            chapters[ch] = [0 if ch == 'hook' else t, None]
            if ch != 'hook': t += CHAPTER_CARD + CARD_EXTRA.get(ch, 0)
            cur = ch
        elif segs:
            prev = segs[-1]; pm = vo[prev['id']]
            t = prev['start'] + prev['dur'] + pm['gap'] + STORY.get(prev['id'], 0)
        m = vo[lid]
        segs.append(dict(id=lid, ch=ch, text=l[2], start=round(t, 3), dur=m['dur'], ct=m['ct']))
    last = segs[-1]
    E = last['start'] + last['dur'] + END_GAP
    order = ['hook', 'ch1', 'ch2', 'ch3', 'ch4', 'ch5']
    for a, b in zip(order, order[1:]):
        chapters[a][1] = chapters['title'][0] if a == 'hook' else chapters[b][0]
    chapters['ch5'][1] = E
    tm = vo['tease']
    ts = E + TEASE_LEAD
    segs.append(dict(id='tease', ch='end', text=TEASE[0], start=round(ts, 3), dur=tm['dur'], ct=tm['ct']))
    logo = ts + tm['dur'] + DISSOLVE
    total = logo + POST_LOGO
    chapters['end'] = [E, total]
    tl = dict(total=round(total, 3), segs=segs, chapters=chapters, logo=round(logo, 3), dissolve=DISSOLVE)
    json.dump(tl, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    return tl


if __name__ == '__main__':
    tl = build(sys.argv[1])
    print('total %.2f s = %d:%05.2f' % (tl['total'], tl['total'] // 60, tl['total'] % 60))
    for k, v in tl['chapters'].items(): print(k, [round(x, 2) for x in v])
