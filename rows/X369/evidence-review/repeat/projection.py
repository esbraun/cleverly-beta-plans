import numpy as np
from scipy.stats import t
for J in (30,100):
 for gap in (0,.03,.06):
    rng=np.random.default_rng([369,J,int(gap*100)])
    m=J//5
    rows=[]
    for _ in range(100):
        a=rng.binomial(10,[.35,.65],(200,5,m,2))
        n=np.stack((10-a,a),3)
        y=rng.binomial(n,[[.05,.90],[.05+gap,.90+gap]])
        v=n.sum(2); u=v.sum(1,keepdims=True)-v
        w=y.sum(2); t0=w.sum(1,keepdims=True)-w
        k=(t0/u).mean(3).argmax(2)
        r,b=np.indices(k.shape)
        def psi(w,v,u): return (w/u).sum(-1)/(v/u).sum(-1)
        p=psi(w,v,u)[r,b,k]
        err=p.mean(1)-.475-gap*k.mean(1)
        g=u[r,b,k]/(40*m)
        ic=np.linalg.norm(((y[r,b,:,k]-p[:,:,None,None]*n[r,b,:,k])/g[:,:,None]).sum(-1),axis=(1,2))/(20*J)
        deletes=[]; redraw=[]
        for j in range(5):
            own=psi(w[:,j,None]-y[:,j],v[:,j,None]-n[:,j],u[:,j,None])[r[:,0],:,k[:,j]]
            same=own.copy(); again=own.copy()
            for l in range(5):
                if l!=j:
                    ul=u[:,l,None]-n[:,j]
                    kl=((t0[:,l,None]-y[:,j])/ul).mean(-1).argmax(-1)
                    val=psi(w[:,l,None],v[:,l,None],ul)
                    same+=val[r[:,0],:,k[:,l]]
                    again+=np.take_along_axis(val,kl[...,None],axis=2)[...,0]
            deletes.append(same/5); redraw.append(again/5)
        held,main=[np.hstack(x).std(1)*np.sqrt(J-1) for x in (deletes,redraw)]
        rows.append([err,ic*np.sqrt(J/(J-1)),held,main])
    e,i,h,b=np.hstack(rows)
    q=t.ppf(.975,J-2) if J<40 else 1.96
    I,H,B=[(abs(e)<q*s)*1. for s in (i,h,b)]
    print(J,gap,np.round([e.std(),i.mean(),h.mean(),b.mean(),I.mean(),H.mean(),B.mean(),(I-H).std()/len(e)**.5],5),flush=True)
