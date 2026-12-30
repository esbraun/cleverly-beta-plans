import numpy as np
from scipy.stats import t
rng=np.random.default_rng(369)
for J,delta,b in [(10,0,0),(20,0,0),(100,0,0),(100,.05,0),(100,.6,1)]:
    V=5
    f=np.arange(J)%V
    m=J//V
    rows=[]
    for _ in range(100):
        x=rng.normal(size=(100,J,2))
        x[:,:,1]+=delta
        z=rng.normal(size=(100,J))
        own=(f[:,None]==np.arange(V))
        s=own.T@x
        train=x.sum(1)[:,None]-s
        a=train.argmax(2)
        def est(g,again):
            keep=(np.arange(J)!=g)
            u=own&keep[:,None]
            w=(~own)&keep[:,None]
            k=(w.T@x).argmax(2) if again else a
            q=np.take_along_axis(u.T@x,k[:,:,None],axis=2)[:,:,0]/u.sum(0)
            return (q+b*(z@u/u.sum(0)-z@w/w.sum(0))).mean(1)
        err=est(-1,False)-delta*a.mean(1)
        def se(again):
            return np.std([est(g,again) for g in range(J)],axis=0)*np.sqrt(J-1)
        rows.extend(zip(err,se(True),se(False)))
    e,r,h=np.array(rows).T
    q=t.ppf(.975,J-2) if J<40 else t.ppf(.975,np.inf)
    print(J,delta,b,np.round([e.std(),r.mean(),h.mean(),(r<.99*h).mean(),
          (r>1.25*h).mean(),*(np.mean(abs(e)<q*y) for y in [r,h,e.std()])],4))
