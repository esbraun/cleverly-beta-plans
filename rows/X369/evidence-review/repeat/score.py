import numpy as np
from scipy.stats import t
for J in (30,100):
 for gap in (0,.03,.15):
    rng=np.random.default_rng([369,J,int(gap*100)])
    m=J//5
    rows=[]
    for _ in range(100):
        a=rng.binomial(10,[.35,.65],(200,5,m,2))
        n=np.stack((10-a,a),3)
        y=rng.binomial(n,[[.1,.7],[.1+gap,.7+gap]])
        v=n.sum(2); u=v.sum(1,keepdims=True)-v
        w=y.sum(2); t0=w.sum(1,keepdims=True)-w
        k=(t0/u).mean(3).argmax(2)
        r,b=np.indices(k.shape)
        n=n[r,b,:,k]; y=y[r,b,:,k]
        v,u,w=v[r,b,k],u[r,b,k],w[r,b,k]
        def psi(w,v,u): return (w/u).sum(-1)/(v/u).sum(-1)
        p=psi(w,v,u)
        err=p.mean(1)-.4-gap*k.mean(1)
        g=u/(40*m)
        ic=np.linalg.norm(((y-p[:,:,None,None]*n)/g[:,:,None]).sum(-1),axis=(1,2))/(20*J)
        deletes=[]
        for j in range(5):
            diff=psi(w[:,j,None]-y[:,j],v[:,j,None]-n[:,j],u[:,j,None])-p[:,j,None]
            for l in range(5):
                if l!=j:
                    diff+=psi(w[:,l,None],v[:,l,None],u[:,l,None]-np.stack((10-a[:,j],a[:,j]),2)[np.arange(len(k)),:,k[:,l]])-p[:,l,None]
            deletes.append(diff/5)
        held=np.hstack(deletes).std(1)*np.sqrt(J-1)
        rows.append([err,ic,held])
    e,i,h=np.hstack(rows)
    q=t.ppf(.975,J-2) if J<40 else 1.96
    print(J,gap,np.round([e.std(),i.mean(),h.mean(),(abs(e)<q*i*np.sqrt(J/(J-1))).mean(),(abs(e)<q*h).mean()],5),flush=True)

