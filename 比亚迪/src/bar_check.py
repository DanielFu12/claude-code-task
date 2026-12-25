"""核对 score2.G 里的小节长度：和声自相关（和弦循环周期）与起音自相关，小节长度应能整除两者的主峰。python3 src/bar_check.py"""
import sys; sys.path.insert(0,'src'); import mus, numpy as np, score2 as Q
from concurrent.futures import ProcessPoolExecutor
def one(k):
    A=mus.analyse(k); F=mus.FR/4; c=A['ch'][:,:A['ch'].shape[1]//4*4].reshape(12,-1,4).sum(2); c=c/(np.linalg.norm(c,axis=0)+1e-9); D=A['D'][:,:c.shape[1]]; D=D-D.mean(1,keepdims=True)
    n=c.shape[1]; out=[]
    c=c-c.mean(1,keepdims=True)
    for lag in np.arange(1.0,34,.02):
        i=int(round(lag*F)); out.append((lag,(c[:,:-i]*c[:,i:]).sum(0).mean()))
    L=np.array(out); v=L[:,1]; pk=[(round(float(v[i]),3),round(float(L[i,0]),2)) for i in range(5,len(v)-5) if v[i]==v[max(0,i-20):i+21].max()]
    pk.sort(reverse=True)
    on=A['on'].astype(float); on=on-on.mean(); a=np.fft.irfft(np.abs(np.fft.rfft(on,2*len(on)))**2)[:int(mus.FR*9)]; a/=a[0]; q=[(round(float(a[i]),2),round(i/mus.FR,3)) for i in range(20,len(a)-20) if a[i]==a[i-12:i+13].max()]; q.sort(reverse=True)
    return k,Q.G[k][1:],pk[:9],sorted([x[1] for x in q[:14]]),q[:5]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for k,g,p,o,q in ex.map(one,list(Q.G)): print(k,'网格',g,'小节',round(g[0]*4,2),'\n  和声周期',p,'\n  起音周期',o,q)
