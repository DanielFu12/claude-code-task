"""候选曲目的和声周期、起音周期与每 5 秒电平曲线。python3 src/periods.py 曲…"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mus, numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(k):
    A=mus.analyse(k); F=mus.FR/4; c=A['ch'][:,:A['ch'].shape[1]//4*4].reshape(12,-1,4).sum(2); c=np.sqrt(c); c=c/(np.linalg.norm(c,axis=0)+1e-9); c=c-c.mean(1,keepdims=True)
    L=[]
    for lag in np.arange(1.,36,.02):
        i=int(round(lag*F)); L.append((lag,(c[:,:-i]*c[:,i:]).sum(0).mean()))
    L=np.array(L); v=L[:,1]; pk=sorted(((round(float(v[i]),3),round(float(L[i,0]),2)) for i in range(5,len(v)-5) if v[i]==v[max(0,i-20):i+21].max()),reverse=True)
    on=A['on'].astype(float); on-=on.mean(); a=np.fft.irfft(np.abs(np.fft.rfft(on,2*len(on)))**2)[:int(mus.FR*9)]; a/=a[0]; q=sorted(((round(float(a[i]),2),round(i/mus.FR,3)) for i in range(20,len(a)-20) if a[i]==a[i-12:i+13].max()),reverse=True)
    r=A['rms']**2; s=int(5*mus.FR); e=[10*np.log10(r[i:i+s].mean()+1e-9) for i in range(0,len(r)-s,s)]; m=max(e)
    return f"{k} bpm {float(A['bpm'])} 拍 {60/float(A['bpm']):.3f} 时长 {float(A['dur']):.0f} 调 {A['key']}\n  和声 {pk[:10]}\n  起音 {q[:10]}\n  5秒电平 "+' '.join(f'{x-m:.0f}' for x in e)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:]): print(r,flush=True)
