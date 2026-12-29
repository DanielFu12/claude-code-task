"""临时时间线：配音还没合成时，按字数估一份 vo.json（每字约 0.165 秒，逗号停 0.12 秒、句号停 0.3 秒），
让画面可以先按 T / WT 锚点开发和做版面审计。拿到真实配音后，tts_single.py 会覆盖 vo.json，再重跑 timeline 即可。
python3 src/vo_placeholder.py WORK
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

WORK = sys.argv[1]; os.makedirs(WORK, exist_ok=True)
CH, COMMA, STOP = 1 / 5.7, 0.12, 0.30   # 语速 1.10 实测约 5.7 字/秒（第 09 期）
vo = {}
for lid, txt, sub in LINES:
    t = 0.0; chars = []
    for c in txt:
        if c in '，、；：':
            chars.append([c, t, t]); t += COMMA
        elif c in '。？！':
            chars.append([c, t, t]); t += STOP
        elif c in '“”「」（）':
            chars.append([c, t, t])
        else:
            chars.append([c, t, t + CH * 0.9]); t += CH
    end = max(x[2] for x in chars)
    vo[lid] = dict(dur=t + 0.05, speech=[0.0, end], text=txt, sub=sub or txt, chars=chars)
json.dump(vo, open(os.path.join(WORK, 'vo.json'), 'w'), ensure_ascii=False, indent=0)
print('placeholder vo.json: %d lines, %.1f s of speech' % (len(vo), sum(v['dur'] for v in vo.values())))
