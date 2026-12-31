"""Independent design and coverage probes. Run from cleverly-tmle."""
import numpy as np
from scipy.special import ndtri
z=ndtri(.975)
line=.93**2

def gate(m,c=0,h=1,fixed=False):
    m=np.asarray(m)
    u=1/np.maximum(m,1)
    A=u.sum(-1)
    loss=(u*u).sum(-1)/A
    if fixed:
        loss=u.max(-1)
        A=loss*m.shape[-1]
    return (m.min(-1)>=2)&(1-(2*h-1-c)*loss>=line*(1+c*A)*(1-1e-12))

def mass(w):
    m=(w>0).sum(-1)
    w=w/w.max((-1,-2),keepdims=True)
    q=w*(m.sum(-1)/w.sum((-1,-2)))[...,None,None]
    c=(q*q).sum((-1,-2))/m.sum(-1)-1
    return gate(m,np.maximum(c,0),q.max((-1,-2)))

def update(k,m):
    g=(k/m).mean(-1)
    return gate(k)&(((k-1)/m**2).sum(-1)>=line*g*g*(1/np.maximum(k,1)).sum(-1)*(1-1e-12))

def summary(s,c,t):
    return [(int(i.sum()),round(c[i].mean().item(),5),round(t[i].mean().item(),5)) if i.any() else '-' for i in (~s,s)]

def counts():
    assert not gate([1]+[17]*255)
    assert gate([7,8]*5) and not gate([7,8]*5,fixed=True)
    assert not gate([3]+[100]*49) and gate([4]+[100]*49)
    assert not gate([4]+[100]*49,fixed=True)
    assert update(np.array([9,11]*5),20)
    for k in (np.array([7]+[10]*9),np.array([13]+[10]*9)):
        assert update(k,20)
    assert not gate([7]+[10]*9,fixed=True)
    assert not mass(np.array([20]+[1]*79).reshape(10,8))
    for m in (3,5,8,10,16,20,30,60,100):
        rng=np.random.default_rng([391,m,98])
        k=np.concatenate([rng.integers(2,size=(100,10,m)).sum(2) for _ in range(100)])
        ok=(k.min(1)>0)&(k.max(1)<m)
        print('cost m,occupied,ATE,ATT,refit',m,ok.sum(),10000*int(m<8),(ok&~gate(k)).sum(),(~(update(k,m)&update(m-k,m))).sum())
    for V in [5,10,50]:
        for m in [1,2,3,7,8]:
            assert gate([m]*V)==(m==8)
        for ratio in (1,2.5,4):
            a=(ratio-1)/(ratio+1)
            print('floor',V,ratio,next(m for m in range(2,500) if gate([m]*V,a*a,1+a)))
        for m in (1,2,3,4,5,6,7):
            k=[m]+[100]*(V-1)
            u=1/np.array(k)
            print('thin',V,m,round((u@u)/u.sum(),6),gate(k),gate(k,fixed=True))
    for m in (7,8,36,37,38):
        w=np.ones((10,m))
        if m>8:w.ravel()[::2]=4
        for a in [1e-200,1.,1e200]:
            assert mass(w*a)==(m in [8,37,38])
    for R in [100,1000]:
        print('old floor',R,next(m for m in range(2,50000) if m*(m-1)/(R+m-1)**2>=line*(1+10*(R-1)**2/(4*R*m))))
    for a in [0,.001,1e-6]:
        w=np.ones((10,1000))
        w[0,0]=a
        print('tiny',a,mass(w))

def arm():
    # Uniform effect on treated. Compare with equal-weight pooled effect.
    for n,p,V in [(1000,.1,10),(1000,.05,5),(1000,.08,10),(5000,.1,50)]:
        r=np.random.default_rng([39,n,int(100*p),V])
        k=r.binomial(n//V,p,(20000,V))
        occ=(k.min(1)>0)&(k.max(1)<n//V)
        s=gate(k)
        old=k.min(1)>=8
        def test(K):
            x=r.uniform(-1,1,(*K.shape,k.max()))
            M=np.arange(k.max())<K[...,None]
            mu=(x*M).sum(2)/np.maximum(K,1)
            ss=(((x-mu[...,None])**2)*M).sum(2)/np.maximum(K,1)**2
            t=(x*M).sum((1,2))/K.sum(1)
            ts=(((x-t[:,None,None])*M)**2).sum((1,2))/K.sum(1)**2
            return np.c_[abs(mu.sum(1))<=z*np.sqrt(ss.sum(1)),abs(t)<=z*np.sqrt(ts)]
        c,t=np.concatenate([test(b) for b in np.split(k[:5000],50)]).T
        a=occ[:5000]
        print('ATT',n,p,V,occ.sum(),old.sum(),s.sum(),summary(s[:5000][a],c[a],t[a]),'recovered',c[(s&~old)[:5000]].mean())
    n=200
    r=np.random.default_rng([3911,n,50])
    K=r.binomial(20,.5,(20000,10))
    result=[]
    for k in np.split(K,100):
        e=r.normal(size=(*k.shape,20))
        M=np.arange(20)<k[...,None]
        def part(M,k):
            mu=(e*M).sum(2)/np.maximum(k,1)
            ss=(((e-mu[...,None])*M)**2).sum(2)/np.maximum(k.mean(1,keepdims=True),.01)**2
            return mu,ss
        a,u=part(M,k)
        b,v=part(~M,20-k)
        result.extend(abs((a-b).sum(1))<=z*np.sqrt((u+v).sum(1)))
    s=update(K,20)&update(20-K,20)
    print('update',s.sum(),(s&(np.minimum(K,20-K).min(1)>=8)).sum(),np.mean(np.array(result)[s]))

def trial(V,m,kind,B=4000):
    # Actual observed-mean interval algebra, compared to the first library fit.
    from noise import limits,fit,sample,random_partition
    r=np.random.default_rng([39102,V,m,kind])
    out=[]
    for i in range(0,B,40):
        shape=(40,V,max(m,2))
        w=np.ones(shape)
        x=np.zeros(shape)
        truth=5.
        if kind==0:w[:,:,m:]=0
        if kind in (1,2):
            p,R=(.5,4) if kind==1 else (.02,20)
            x=r.random(shape)<p
            w=1+(R-1)*x
            truth+=R*p/(1+(R-1)*p)
        if kind==3:
            w[:,:1,:3]=8
        if kind in (4,5):
            w[:,0,kind-1:]=0
        if kind==6:w[:,0,0]=.001
        if kind==7:
            w=np.exp(.5*r.normal(size=shape))
            x=w
            truth+=np.exp(.375)
        y=5+x+r.uniform(-.1,.1,shape)
        S=w.sum(2,keepdims=True)
        f=(w*y).sum(2,keepdims=True)/S
        pt=f.mean((1,2))
        N=w[0].size
        c=(N/V*w/S*(y-f)).reshape(40,N)
        st=(w*y).sum((1,2))/w.sum((1,2))
        d=(N*w*(y-st[:,None,None])/w.sum((1,2))[:,None,None]).reshape(40,N)
        if i==0:
            data=sample(shape[-1],391,V)
            j=np.concatenate([j for _,j in random_partition(N,V,seed=0)])
            data.loc[j,['w','y']]=np.c_[w[0].ravel(),y[0].ravel()]
            b=fit(data,t='ey_obs',cv_evaluation=True,n_folds=V,g_bounds=(.05,.95)).single()
            e=b.estimates['ey_obs']
            u=b.cv_targeting.pooled['ey_obs']
        def cover(v,t,D,cv):
            lo,hi,se=limits(v,t,D,cv)
            if i==0:
                np.testing.assert_allclose(v.influence_curve[j],D[0],atol=1e-8)
                np.testing.assert_allclose([v.psi,*v.ci],[t[0],lo[0],hi[0]],atol=1e-8)
            return (lo<=truth)&(hi>=truth)
        out.append(np.c_[mass(w),cover(e,pt,c,True),cover(u,st,d,False)])
    s,a,b=np.concatenate(out).T
    print('law,V,m, hidden/shown(count,fold,stack)',kind,V,m,summary(s,a,b),flush=True)

if __name__=='__main__':
    counts()
    arm()
    from base import d,run,random_partition
    run(d.iloc[:20],t='ey_obs',n_folds=20,cv_evaluation=True,g_bounds=(.05,.95))
    for h in (5,10,15,20,30,50,300):
        k=np.array([[sum(j<h) for _,j in random_partition(300,5,seed=i)] for i in range(1000)])
        print('padded',h,(k.min(1)>0).sum(),(k.min(1)==1).sum(),((k.min(1)>0)&~gate(k)).sum())
    for m in (1,2,3,7,8):trial(10,m,0)
    for V,ms in [(5,[24,26,28]),(10,[15,35,37,39,48]),(50,[48,124,128,132])]:
        for m in ms:trial(V,m,1)
    for m in [8,150,250]:trial(10,m,2)
    for m in [100,140,160]:trial(10,m,3)
    for V in [5,10,50]:
        for kind in [4,5]:trial(V,100,kind)
    trial(10,100,6)
    trial(5,40,7,20000)
