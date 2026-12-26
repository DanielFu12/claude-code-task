"""切出点筛查：每个实拍镜头取三帧（切入后 0.35 秒、切走前 1.0 秒、切走前 0.25 秒），内容变了的挑出来拼图。
专抓素材自带的叠化——只看切入和中段看不出来，尾巴上却带出了陌生人的脸。直接量横版成片（deliver/），结论两版通用。
python3 src/shot_ends.py 输出目录 0|1|2（三片并行）→ 输出目录/outs*.npz；再 python3 src/shot_ends.py 输出目录 sheet 出图"""
import sys,os
S=sys.argv[1].rstrip('/')+'/'
if sys.argv[2]=='sheet':
    import numpy as np,cv2
    R=[]
    for p in range(3): z=np.load(f'{S}outs{p}.npz'); R+=list(zip(z['k'],z['a'],z['f']))
    R.sort(key=lambda r:r[0]); L=[]; G=lambda a:cv2.GaussianBlur(cv2.cvtColor(a,6)[14:100],(9,9),0).astype(float).ravel(); sim=lambda a,b:np.corrcoef(G(a),G(b))[0,1]
    for k,a,f in R:
        c=min(sim(f[0],f[2]),sim(f[1],f[2]))
        if c<.75: g=np.hstack(f); cv2.putText(g,f'{k} {a:.0f}s {c:.2f}',(3,40),0,.5,(0,255,255),1); L.append(g)
    for p in range(0,len(L),45): M=L[p:p+45]; M+=[M[0]*0]*(-len(M)%3); cv2.imwrite(f'{S}ends{p//45}.jpg',np.vstack([np.hstack(M[i:i+3]) for i in range(0,len(M),3)]))
    print(len(R),len(L)); sys.exit()
part=int(sys.argv[2]); os.environ['ORIENT']='h'; sys.argv=['x','work','x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import film,cv2,numpy as np
K=[(k,s) for k,s in enumerate(film.SH) if '@' in s[2]][part::3]; C={}; R=[]
def fr(t):          # 先做好代理片再抽帧（成片关键帧稀，逐帧跳读太慢）：每 240 秒一段，-vf scale=256:144 -g 1 → 输出目录/p0..3.mp4
    i=min(int(t//240),3); c=C.setdefault(i,cv2.VideoCapture(f'{S}p{i}.mp4')); n=int(round((t-i*240)*30))
    c.set(1,min(n,int(c.get(7))-1)); ok,g=c.read(); return g
for k,s in K:
    a,b=s[0],s[1]; m=max(a+.35,b-1.0); R.append((k,a,[fr(a+.35),fr(m),fr(b-.25)]))
np.savez(f'{S}outs{part}.npz',k=[r[0] for r in R],a=[r[1] for r in R],f=[r[2] for r in R]); print(len(R))
