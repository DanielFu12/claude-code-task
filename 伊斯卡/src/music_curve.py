"""配乐自检：全片能量曲线（灰=混音，橙=配乐，蓝=换曲，红=卡点，绿虚线=曲内转接）→ docs/配乐能量曲线.png。python3 src/music_curve.py"""
import soundfile as sf,numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
S=48000;h=S//2;f=lambda p:(lambda x:10*np.log10(np.add.reduceat((x**2).mean(1)[:len(x)//h*h],np.arange(0,len(x)//h*h,h))/h+1e-7))(sf.read(p,dtype='float32',always_2d=True)[0])
m,x=f('work/music/mus_d.wav'),f('work/mix.wav');T=json.load(open('work/timeline.json'));H=json.load(open('work/music/beats.json'))['hits'];C=json.load(open('work/music/cues2.json'))
g,A=plt.subplots(3,1,figsize=(20,10));n=len(m)/2/3
for i,a in enumerate(A):
    t=np.arange(len(m))/2;a.plot(t,x[:len(m)],color='#bbb',lw=.6);a.plot(t,m,color='#c80',lw=1.3);a.set_xlim(i*n,(i+1)*n);a.set_ylim(-60,-8)
    for q in H:a.axvline(q,color='r',zorder=9,lw=.8)
    for c in C:
        a.axvline(c['T0'],color='b',lw=1)
        if i*n-1<=c['T0']<(i+1)*n:a.text(c['T0']+2,-11-2.6*(C.index(c)%2),c['title'],fontsize=8,clip_on=True)
        for j in c['joins']:a.axvline(j[0],color='g',lw=.6,ls=':')
plt.tight_layout();plt.savefig('docs/配乐能量曲线.png',dpi=75)
