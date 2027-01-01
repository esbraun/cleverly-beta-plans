from base import draw, np
from cleverly.fluctuation.mechanism import solve_bounded_mechanism

def key(y,i,p,w,form,bounds=(1e-8,1-1e-8),oracle=None,cap=20):
    g=np.clip(p,*bounds)
    m=np.average(y[np.isfinite(y)],weights=w[np.isfinite(y)]) if form in "CJ" else 0.
    t=np.nan_to_num(y-m)
    use=(i>0)&(w>0)
    for r in range(cap+1):
        if oracle is None:
            x=np.c_[np.ones(len(g)),g]
            a=w[use,None]**.5
            q=x@np.linalg.lstsq(x[use]*a,t[use]*a[:,0],rcond=None)[0]
        else:
            q=oracle-m
        h=(q/g)[:,None]
        if form=="J":
            h=np.c_[h,1/g]
        wh=w[:,None]*h
        ratio=max(abs(wh.T@(i-g))/np.maximum(abs(wh).sum(0),1e-300))
        if ratio<=1e-10 or r==cap or (r and form=="P"):
            break
        g=solve_bounded_mechanism(i,g,h,w,bounds=bounds).propensity
    x=i*t/g
    b=np.average(x,weights=w)
    return b+m,w/w.mean()*(x-q*(i-g)/g-b),ratio,r

def witness(d,p,form,truth=False,**kw):
    v=d.W1.values-d.W2.values/2
    out=[]
    for a in [0,1]:
        q=a+.8*v+.8+.16*v*v if truth else None
        out.append(key(d.Y.values,(d.A.values==a)*1.,p if a else 1-p,
                       np.ones(len(d)),form,oracle=q,**kw))
    l,h=out
    return h[0]-l[0],(h[1]-l[1]).std(ddof=1)/len(d)**.5,max(h[2],l[2]),max(h[3],l[3])

if __name__=="__main__":
    d,p=draw(0)
    for f in "BCJ":
        for c in (0,7):
            s=d.assign(Y=d.Y+c)
            v=d.W1.values-d.W2.values/2
            z=[key(s.Y.values,(s.A.values==a)*1.,p if a else 1-p,
                   np.ones(len(d)),f,oracle=a+.8*v+.8+.16*v*v+c) for a in (0,1)]
            print(f,c,z[1][0]-z[0][0],(z[1][1]-z[0][1]).std(ddof=1)/len(d)**.5,
                  max(j[2] for j in z),max(j[3] for j in z))
