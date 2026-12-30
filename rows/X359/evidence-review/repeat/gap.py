from form import *
rng=np.random.default_rng(359)
def one(n,low,sd):
    p=rng.uniform(.45,.8,n); rare=rng.random(n)<.04
    p[rare]=rng.uniform(low-.005,low+.005,rare.sum())
    a=rng.binomial(1,p); y=.5+.6*(.6-p)+rng.uniform(-sd,sd,n)
    g=np.c_[1-p,p]; x=np.c_[np.ones(n),rng.normal(size=n)]
    q=np.full_like(g,.5)
    b,t,d,u,c,Q=fit(x,a,y,g,q,np.ones(n))
    _,r,_,v,*_=fit(x,a,y,g,Q,np.ones(n),nearest=False,solve=False)
    return [not a[rare].any(),b[0],t[0],r[0],*np.array([d,u,v])[:,:,0].std(1)/np.sqrt(n)]
for low,sd in [(.05,.1)]:
    z=np.array([one(1000,low,sd) for _ in range(1000)])
    for f in [z,z[z[:,0]>0]]:
        b=f[:,1:4];s=f[:,4:]
        print(low,sd,len(b),'ordinary nearest raw','cover',np.mean(abs(b)<1.96*s,0).round(3),'RMSE',np.sqrt((b*b).mean(0)).round(4),'bias',b.mean(0).round(4))
