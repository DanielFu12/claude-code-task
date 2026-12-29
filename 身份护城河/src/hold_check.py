"""大字停留体检：hits.json 里每个关键词的时刻 → 之后第一个画面切换，间隔 <1 秒的列出来，逐个抽帧看是不是一闪而过。
工程目录下跑：python3 src/hold_check.py v|h（分块渲完、拼接之前）；约 3 分钟"""
import json,subprocess,re,glob,os,sys
W='work/'; P=sys.argv[1] if len(sys.argv)>1 else 'h'
pre='hseg' if P=='h' else 'seg'; ST=868/30; cuts=[]
for k in range(32):
    if not os.path.exists(f'{W}{pre}{k}.ok'): continue
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f'{W}{pre}{k}.mp4','-vf',"scale=240:-2,select='gt(scene,0.12)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
    cuts+=[k*ST+float(x) for x in re.findall(r'pts_time:([\d.]+)',r)]
cuts.sort(); print(len(cuts),'cuts'); H=json.load(open(W+'hits.json'))
for n,h in sorted(H.items(),key=lambda x:x[1]):
    if not isinstance(h,(int,float)): continue
    c=[x for x in cuts if x>h+.12]
    if c and c[0]-h<1.0: print(n,round(h,2),'->',round(c[0],2),round(c[0]-h,2))
