"""Does the pooled-moment rule survive the plan's own selection attacks?  Law of units.py/confirm.py:
X~Bern(p), Y=5+X+U(-.1,.1), w=1 or r.  Coverage among shown draws, both sides of the line."""
import numpy as np
from scipy.stats import norm,t
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from need_f import ok
z=norm.ppf(.975)
def run(p,rr,m,V,B,seed):
    r=np.random.default_rng([3910,seed,m,V]); out=[]
    for b in range(0,B,2000):
        x=r.random((2000,V,m))<p; y=5+x+r.uniform(-.1,.1,x.shape); w=np.where(x,float(rr),1.)
        S=w.sum(2,keepdims=True); q=(w*y).sum(2,keepdims=True)/S; se=np.sqrt(((w/S*(y-q))**2).sum((1,2)))/V
        wb=w.mean((1,2)); cv2=(w**2).mean((1,2))/wb**2-1; h=w.max((1,2))/wb/m
        a=(1-2*h+(1+cv2)/m)>=.8649*(1+V*cv2/m)
        R=w.max((1,2))/w.min((1,2)); o=np.where(R>1,ok(float(m),V,float(rr)),ok(float(m),V,1.))
        truth=5+p*rr/(1-p+p*rr); c=abs(q.mean((1,2))-truth)<=z*se
        out.append(np.c_[a,o,c])
    a,o,c=np.concatenate(out).T.astype(bool); f=lambda s:f'{s.mean():.4f} cov {c[s].mean():.4f}' if s.sum()>200 else f'{s.mean():.4f}'
    print(f'p={p} ratio={rr} V={V} rows/fold={m}: all cov {c.mean():.4f} | plan shows {f(o)} | pooled-moment shows {f(a)}',flush=True)
i=0
for p,rr,V,ms in [(.5,4,10,(15,30,36,38,48,86)),(.5,4,50,(48,120,130,231)),(.5,2.5,5,(20,25,35)),(.05,10,10,(20,60,100,150)),(.02,20,10,(8,50,150,250)),(.5,10,10,(60,90,120))]:
    for m in ms:
        i+=1; run(p,rr,m,V,20000 if m*V<3000 else 8000,i)
