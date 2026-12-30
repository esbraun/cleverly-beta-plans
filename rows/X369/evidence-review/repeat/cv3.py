import numpy as np
from scipy.stats import t
for j in (30,100):
 for h in (0,1,2,3,4,6):
    rng=np.random.default_rng([9369,j,h])
    m=j//5; q=t.ppf(.975,j-2) if j<40 else 1.96
    out=[]
    for _ in range(250):
        x=rng.normal(size=(400,5,m,2))
        z=x[...,1]-x[...,0]+h/j**.5
        d=z.sum(2); train=d.sum(1)[:,None]-d; a=train>0
        y=x[...,0]+a[:,:,None]*(z-h/j**.5)
        err=y.mean((1,2))
        residual=y-y.mean(2,keepdims=True)
        ic=np.linalg.norm(residual,axis=(1,2))/j
        delete=-residual/(j-5)
        again=delete.copy()
        for k in range(5):
            flip=(train[:,k,None,None]>z).astype(float)-a[:,k,None,None]
            flip[:,k]=0
            again+=flip*d[:,k,None,None]/j
        main=again.std((1,2))*np.sqrt(j-1)
        out.append(np.array([err,ic,main,ic*j/(j-5)*np.sqrt(1-1/j)]))
    e,i,b,c=np.hstack(out)
    I,B,C=[abs(e)<q*s for s in (i*np.sqrt(j/(j-1)),b,c)]
    print(j,h,*['%.4f'%v for v in (I.mean(),B.mean(),C.mean(),b.mean()/e.std(),c.mean()/e.std(),(B&~C).mean(),(C&~B).mean(),(b<c).mean(),(b[C==False].mean()/e.std()),np.median(b)/e.std())],flush=True)

