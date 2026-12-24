"""黑边检查：逐镜头看画面四边有没有素材自带的黑条。ORIENT=v|h python3 src/edges.py；人像黑底、剪影地面属正常，其余要放大裁掉。"""
import os,sys; sys.path.insert(0,'src')
import film,numpy as np,cv2
from kit import Shot,W,PIC_H
from multiprocessing import Pool
def job(k):
    a,b,r,o=film.SH[k]; out=[]
    if o.get('bl'): return out
    try: s=Shot(a,b,r,dict(o,g=0))
    except Exception as e: return [(k,r,'ERR',str(e))]
    i0=int(np.ceil(a*30)); L=[]
    fr=[i0+2,int((a+b)/2*30),int(b*30)-3]
    for i in sorted(set(fr)): L.append(s.frame(i).copy())
    s.close()
    for nm,g in (('L',lambda f:f),('R',lambda f:f[:,::-1]),('T',lambda f:f.transpose(1,0,2)),('B',lambda f:f[::-1].transpose(1,0,2))):
        m=9999
        for f in L:
            c=g(f).max(2).astype(float); n=c.shape[0]; q=np.percentile(c[:, :c.shape[1]//3],96,axis=0); w=0
            while w<len(q) and q[w]<26: w+=1
            if w==len(q): w=0
            elif w>=2 and q[min(w+6,len(q)-1)]-q[max(w-2,0)]<25: w=0     # 只认陡边
            m=min(m,w)
        if m>=2: out.append((k,round(a,1),r,o['id'],nm,m))
    return out
if __name__=='__main__':
    with Pool(2) as p:
        for x in p.imap(job,range(int(os.environ.get("A",0)),min(len(film.SH),int(os.environ.get("B",9999))))):
            for y in x: print(os.environ['ORIENT'],*y,flush=True)
