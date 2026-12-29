# -*- coding: utf-8 -*-
"""由 script_data.py 生成 ../视频脚本.md（连读版与分镜表同源，不会对不上）。"""
import os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from script_data import S
from script_front import HEAD,TAIL,MUSIC
say=lambda x:x.replace('¶','')
n=sum(len(re.findall(r'[\u4e00-\u9fff0-9]',say(r[1]))) for _,_,rows in S for r in rows if r[1]!='—')
o=[HEAD.replace('{N}',str(n)).replace('{MIN}',str(round(n/4527*15.6)))]
o.append('## 旁白全文（连读版）\n')
for t,_,rows in S:
    o.append(f'\n**{t}**'); buf=''
    for r in rows:
        if r[1]=='—': continue
        if r[1].startswith('¶') and buf: o.append('\n'+buf); buf=''
        buf+=say(r[1])
    o.append('\n'+buf)
o.append('\n---\n\n## 分镜表\n')
for t,note,rows in S:
    o.append(f'\n### {t}\n\n*{note}*　**配乐与卡点**：{MUSIC[t]}\n\n| # | 旁白 | 画面与素材 | 屏幕文字 | 依据 |\n|---|---|---|---|---|')
    for r in rows: o.append('| '+' | '.join([r[0],say(r[1])]+[c.replace('|','／').replace('｜','／') for c in r[2:]])+' |')
o.append(TAIL)
open(os.path.join(H,'..','视频脚本.md'),'w').write('\n'.join(o)+'\n'); print(n,'字')
