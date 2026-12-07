"""把每章录音的逐字时间戳映射回脚本：得到每个提示点 [cue] 的时刻、每条字幕的起止。

时间都是“章内时间”（相对本章录音开头）。数字在 TTS 里换成了口语读法，
所以先把字幕文本逐段换成口语文本，再和录音返回的字逐个对齐（difflib）。
"""
import json, os, re, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import SCENES, SAY, CUE

PUNCT = set('，。？！：；、“”,.?!:;')


def say_seg(s):
    for k in sorted(SAY, key=len, reverse=True):
        s = s.replace(k, SAY[k])
    return s.replace('“', '').replace('”', '').replace(' ', '')


def strip(s):
    return ''.join(ch for ch in s if ch not in PUNCT and not ch.isspace())


def load(work, k):
    j = json.load(open(os.path.join(work, 'vo', k + '.json')))
    chars, times = [], []
    for w in j['words']:
        tx = strip(w['w'])
        if not tx: continue
        n = len(tx)
        for i, ch in enumerate(tx):
            chars.append(ch)
            times.append((w['s'] + (w['e'] - w['s']) * i / n, w['s'] + (w['e'] - w['s']) * (i + 1) / n))
    return ''.join(chars), times


def chapter(work, k):
    """返回 dict(cues={name: t}, subs=[(t0, t1, text)], dur)"""
    hyp, times = load(work, k)
    # 构造参考序列：逐段（提示点之间）口语化，记录每个口语字属于哪条字幕
    ref, owner, cue_at = [], [], {}
    subs_text = []
    for line in SCENES[k]:
        parts = CUE.split(line)          # [text, cue, text, cue, text ...]
        # 字幕：按句号/问号/分号/冒号/逗号（太长时）切
        cur = ''
        pend = None
        for i, p in enumerate(parts):
            if i % 2 == 1:
                cue_at[p] = len(ref); continue
            for ch in p:
                cur += ch
                if ch in PUNCT:
                    sp = strip(say_seg(ch))
                if ch in '。？！；：，':
                    pass
            # 逐字口语化：按片段整体口语化后分配给片段
            sp = strip(say_seg(p))
            ref += list(sp)
        # 字幕切分（以显示文本为准）
        disp = CUE.sub('', line)
        subs_text += split_subs(disp)
    # 字幕与参考字的对应：逐条字幕口语化后连续占位
    sub_span, pos = [], 0
    for s in subs_text:
        n = len(strip(say_seg(s)))
        sub_span.append((pos, pos + n)); pos += n
    assert pos == len(ref), (k, pos, len(ref))
    sm = difflib.SequenceMatcher(None, ''.join(ref), hyp, autojunk=False)
    m = [None] * (len(ref) + 1)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): m[a + i] = b + i
    # 填补未匹配：线性插值
    known = [(i, times[j][0]) for i, j in enumerate(m[:-1]) if j is not None]
    import numpy as np
    ki = np.array([x[0] for x in known]); kt = np.array([x[1] for x in known])
    tstart = np.interp(np.arange(len(ref) + 1), ki, kt)
    known_e = [(i, times[j][1]) for i, j in enumerate(m[:-1]) if j is not None]
    tend = np.interp(np.arange(len(ref)), [x[0] for x in known_e], [x[1] for x in known_e])
    cues = {c: float(tstart[i]) if i < len(ref) else float(tend[-1]) for c, i in cue_at.items()}
    subs = [(float(tstart[a]), float(tend[b - 1]), s) for (a, b), s in zip(sub_span, subs_text)]
    import soundfile as sf
    dur = sf.info(os.path.join(work, 'vo', k + '.wav')).duration
    return dict(cues=cues, subs=subs, dur=dur, first=float(times[0][0]), last=float(times[-1][1]))


def split_subs(disp, maxc=22):
    """按标点切字幕；每条不超过 maxc 个字（不含标点），去掉句末标点"""
    out, cur = [], ''
    pieces = re.findall(r'[^，。？！；：]*[，。？！；：]?', disp)
    pieces = [p for p in pieces if p]
    for p in pieces:
        body = p
        if len(strip(cur + body)) <= maxc and not (cur and cur[-1] in '。？！；'):
            cur += body
        else:
            if cur: out.append(cur)
            cur = body
    if cur: out.append(cur)
    return [o.strip() for o in out if strip(o)]


if __name__ == '__main__':
    from script import ORDER
    for k in ORDER:
        c = chapter(sys.argv[1], k)
        print(k, '%.1f' % c['dur'], ' '.join('%s=%.1f' % kv for kv in list(c['cues'].items())[:8]))
        for s in c['subs'][:4]: print('   %.2f-%.2f %s' % s)
