"""时间线：旁白逐句排布 + 章节起点对齐配乐网格。
python3 src/timeline.py WORK → WORK/timeline.json
被 import 时提供 T(id) 句首、WT(id, '词') 某词发声时刻、CH 章节表。
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, BREAK

BPM = 96.0; BEAT = 60 / BPM; BAR = 4 * BEAT
INTRO = 1.5            # 冷开场：第一句前的环境声 + 画面起
OUTRO = 12.0           # 最后一句后：片尾品牌动画
CHAPTERS = [  # (起始句, 章节全名, 英文, 章节栏短名)
    ('o1', '', '', '两家'), ('p1', '01 · 一座石拱', 'AN ARCH OF STONE', '石拱'), ('a1', '02 · 第一问：石头和石头，顶住了吗？', 'DO THE STONES HOLD EACH OTHER', '顶住'),
    ('b1', '03 · 第二问：拆了木架，它还站得住吗？', 'TAKE THE SCAFFOLD AWAY', '木架'), ('c1', '04 · 第三问：抽掉哪一块，它会塌？', 'WHICH STONE BRINGS IT DOWN', '要害'),
    ('g1', '05 · 小区门口的小超市', 'THE CORNER STORE', '小超市'), ('d1', '06 · 石拱是怎么塌的', 'HOW ARCHES FALL', '怎么塌'),
    ('q1', '07 · 一张图', 'ONE DRAWING', '一张图'), ('z1', '08 · 最后一问', 'THE LAST QUESTION', '尾声')]
SNAP = {c[0] for c in CHAPTERS[1:]}


def build(work):
    vo = json.load(open(os.path.join(work, 'vo.json')))
    t = INTRO; segs = []
    for lid, *_ in LINES:
        t += BREAK.get(lid, 0.0)
        if lid in SNAP:  # 章节句首（第一个发声字）对齐半小节
            sp = vo[lid]["speech"][0]; g = BEAT
            k = -(-(t + sp - 1e-6) // g); t = k * g - sp
        segs.append(dict(id=lid, start=round(t, 4), dur=vo[lid]['dur'], speech=vo[lid]['speech'],
                         chars=vo[lid]['chars'], sub=vo[lid]['sub'], text=vo[lid]['text']))
        t += vo[lid].get('adv', vo[lid]['dur'])   # adv：局部修补后，新旧时长差在这句后面的停顿里消化（tts_patch.py）
    total = t + OUTRO
    ch = []
    for i, (lid, name, en, tab) in enumerate(CHAPTERS):
        s = next(x for x in segs if x['id'] == lid)['start']
        ch.append(dict(id=lid, name=name, en=en, tab=tab, start=s))
    tl = dict(total=round(total, 3), bpm=BPM, segs=segs, chapters=ch)
    json.dump(tl, open(os.path.join(work, 'timeline.json'), 'w'), ensure_ascii=False, indent=0)
    return tl


class TL:
    def __init__(self, work):
        self.d = json.load(open(os.path.join(work, 'timeline.json')))
        self.seg = {s['id']: s for s in self.d['segs']}
        self.total = self.d['total']

    def T(self, lid): return self.seg[lid]['start']
    def E(self, lid): return self.seg[lid]['start'] + self.seg[lid]['dur']
    def S(self, lid): return self.seg[lid]['start'] + self.seg[lid]['speech'][0]   # 第一个字发声
    def SE(self, lid): return self.seg[lid]['start'] + self.seg[lid]['speech'][1]  # 最后一个字结束

    def WT(self, lid, sub, end=False, nth=0):
        s = self.seg[lid]; txt = s['text']; k = -1
        for _ in range(nth + 1): k = txt.find(sub, k + 1)
        if k < 0: raise KeyError((lid, sub))
        # chars 与 text 逐字对应（含标点）
        c = s['chars'][min(k + (len(sub) - 1 if end else 0), len(s['chars']) - 1)]
        return s['start'] + (c[2] if end else c[1])


if __name__ == '__main__':
    tl = build(sys.argv[1])
    print('total %.1fs' % tl['total'])
    for c in tl['chapters']: print('%6.2f %s' % (c['start'], c['name']))
