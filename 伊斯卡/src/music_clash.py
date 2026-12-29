import sys,json;sys.path.insert(0,'src');import mus,numpy as np,score2 as Q
C=json.load(open('work/music/cues2.json'));K={v[0]:k for k,v in Q.G.items()};_={}
def chroma(title,m0,m1):
    A=mus.analyse(K[title]);c=A['ch'];n=c.shape[1]/A['dur'];x=c[:,int(max(m0,0)*n):max(int(m1*n),int(max(m0,0)*n)+1)].mean(1);r=A['rms'];q=len(r)/A['dur'];return x/(np.linalg.norm(x)+1e-9),20*np.log10(np.sqrt((r[int(max(m0,0)*q):int(m1*q)+1]**2).mean())+1e-9)
def at(c,T):
    for a,b,m,r in c['pieces']:
        if a<=T<=b+.01:return m+(T-a)*r
for a,b in zip(C,C[1:]):
    t0,t1=b['T0'],a['T1'];x,lx=chroma(a['title'],at(a,t0),at(a,t1));y,ly=chroma(b['title'],at(b,t0),at(b,t1));top=lambda v:[mus.NN[i] for i in np.argsort(-v)[:4]]
    print(f"{int(t0//60)}:{t0%60:04.1f} 重叠{t1-t0:.1f}s {a['title']}→{b['title']} 相似 {x@y:.2f} 半音冲突 {max(x@np.roll(y,1),x@np.roll(y,-1)):.2f} 尾 {lx:.0f}dB {top(x)} 头 {ly:.0f}dB {top(y)}")
