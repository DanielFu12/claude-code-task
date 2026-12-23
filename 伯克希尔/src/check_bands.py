"""各章长时平均频谱与全片中位之差最大的频带（交付前核对）"""
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'src')
from script import LINES
import voice_match as V
vo=json.load(open('work/vo/vo.json')); C={}
for l in LINES:
    y,sr=sf.read(f'work/vo/{l[0]}.wav',dtype='float32'); m=vo[l[0]]; k=l[1]+('b' if (l[1]=='ch3' and l[0]>='c3h') or (l[1]=='ch4' and l[0]>='c4g') or (l[1]=='ch6' and l[0]>='c6f') else '')
    C.setdefault(k,[]).append(y[int(m['lead']*sr):int((m['lead']+m['dur'])*sr)])
L={k:V.ltas(np.concatenate(v)) for k,v in C.items()}; t=np.median(list(L.values()),0); f=[(a*b)**.5 for a,b in V.BANDS]
for k,v in L.items(): d=v-t; o=np.argsort(-abs(d))[:3]; print(k,[(int(f[i]),round(float(d[i]),1)) for i in o])
