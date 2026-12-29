"""旧块体检：逐块抽帧，和当前源码重新渲的画面对比，找出改了源码却忘记重渲的分块（没有 DIFF 就是全部最新）。
工程目录下跑：python3 src/stale_check.py v|h 0 与 … 1（奇偶分两半；同时最多跑 2 个，每个约 3–4GB 内存；横版前面加 ORIENT=h）"""
import sys,os,subprocess
sys.argv=['x','work']+sys.argv[1:]; o=sys.argv[2]; part=int(sys.argv[3])
sys.path.insert(0, 'src')
import cv2,numpy as np
import video as V
STEP=(V.NF+31)//32; V.load_clips(); px='h' if o=='h' else ''
for k in range(part,32,2):
    c=cv2.VideoCapture('work/%sseg%d.mp4'%(px,k)); want=set(range(35,STEP,74)); i=0
    while True:
        ok,f=c.read()
        if not ok: break
        if i in want:
            r=V.to8(V.render(k*STEP+i))[...,::-1]; a=cv2.resize(f,None,fx=.25,fy=.25,interpolation=3).astype(int); b=cv2.resize(r,None,fx=.25,fy=.25,interpolation=3).astype(int); d=np.abs(a-b).max(2); n=(d>24).mean()
            if n>0.001: print('DIFF %s%d t=%.2f %.4f'%(px,k,(k*STEP+i)/30,n),flush=True)
        i+=1
print('done',o,part)
