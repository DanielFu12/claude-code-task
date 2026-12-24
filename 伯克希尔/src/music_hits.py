"""配乐自检：每个卡点前后的响度变化与起音偏差、每个转接点有没有空洞或爆音。python3 src/music_hits.py"""
import soundfile as sf,numpy as np,json
S=48000;m=sf.read('work/music/mus_d.wav',dtype='float32')[0].mean(1);C=json.load(open('work/music/cues2.json'));B=S//100
f=lambda x:10*np.log10(np.mean(x**2)+1e-9)
H=sorted([(a[0],a[2]) for c in C for a in c['anchors'] if a[1]]+[(a[0],a[2]+'°') for c in C for a in c['snaps']])
for t,w in H:
    e=np.array([f(np.diff(m[int(t*S)+k*B:int(t*S)+(k+3)*B])) for k in range(-40,40)]);r=[e[k:k+6].mean()-e[max(k-8,0):k].mean() for k in range(8,74)];k=int(np.argmax(r))+8
    a=int(t*S);print(f'{int(t//60)}:{t%60:05.2f}',w,'重拍前后 %+.1f dB'%(f(m[a:a+S])-f(m[a-S:a])),'最近起音偏 %+.0f ms (%.1f)'%((k-40)*10+20,max(r)))
for c in C:
    for j in c['joins']:
        a=int(j[0]*S);e=np.array([f(m[a+int(q*S):a+int((q+.25)*S)]) for q in np.arange(-3,3,.25)]);d=np.abs(np.diff(m[a-S:a+S]));print('接点',c['title'],round(j[0],1),'前3秒 %.1f 后3秒 %.1f 最低 %.1f'%(e[:12].mean(),e[12:].mean(),e.min()),'跳变比 %.1f'%(d.max()/(np.percentile(d,99.9)+1e-9)))
