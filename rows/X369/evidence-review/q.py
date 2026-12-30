import numpy as np
rng=np.random.default_rng(369)
for J in (30,100):
    rows=[]
    for _ in range(40):
        a=rng.binomial(10,[.35,.65],(50,J,2))
        n=np.stack((10-a,a),2)
        y=rng.binomial(n,[[.1,.7],[.25,.85]])
        def stats(x):
            s=x.reshape(50,5,J//5,2,2).sum(2)
            return s,s.sum(1,keepdims=True)-s
        v,u=stats(n)
        w,t=stats(y)
        k=(t/u).mean(3).argmax(2)
        def value(v,u,w,t,k):
            # inverse training propensity, common factor cancels
            p=(w/u).sum(3)/(v/u).sum(3)
            return np.take_along_axis(p,k[:,:,None],2).mean((1,2))
        p=u.sum(2,keepdims=True)*np.array([[.65,.35],[.35,.65]])
        target=.4+.15*k.mean(1)
        known=value(v,p,w,t,k)-target
        err=value(v,u,w,t,k)-target

        r,h=[],[]
        for i in range(J):
            m=(np.arange(5)==i//(J//5))[:,None,None]
            b,c=v-m*n[:,i,None],u-(~m)*n[:,i,None]
            d,e=w-m*y[:,i,None],t-(~m)*y[:,i,None]
            h.append(value(b,c,d,e,k))
            r.append(value(b,c,d,e,(e/c).mean(3).argmax(2)))
        rows.extend(zip(err,known,*[np.std(x,axis=0)*np.sqrt(J-1) for x in (r,h)]))
    e,known,r,h=np.array(rows).T
    print(J,np.round([e.mean(),e.std(),known.std(),r.mean(),h.mean(),(r>1.25*h).mean()],5))
