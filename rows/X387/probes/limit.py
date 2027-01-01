from check import *
from cleverly.inference._hidden import _full_levels

def worst(c,alpha):
    x=np.sort(np.abs(c))[::-1]
    assert len(x) and np.isfinite(x).all() and x[-1]>0
    y=np.log(x)
    t=(np.cumsum(y)+np.log(alpha)-np.log(2))/np.arange(1,len(x)+1)
    k=np.flatnonzero(t<=y)[-1]
    return float(x@(-np.expm1(np.minimum(0,t[k]-y))))

def trial(e,prefix=1.):
    a,old,_=assess(e)
    r=a._record
    w=r.population.weights
    msk,=_full_levels(r,r,a.alpha,(1.,0.),(1,1))
    m=msk[0]
    lev,=np.unique(r.population.nodes[-1].taken[m])
    p=np.average(prefix*r._policy(len(r.population.nodes)-1)[:,lev],weights=w)
    b=worst(r.final_score[m]/w.sum(),a.alpha)
    d=max(b,-p*np.expm1(np.log(a.alpha/2)/m.sum()))
    def add(x):
        return replace(a,variance=(np.sqrt(a.variance)+x/norm.isf(a.alpha/2))**2)
    return a,old,add(b),add(d),int(m.sum()),p,b,d

if __name__=="__main__":
    for x in ([.03,.04],[.19,.0001],[.2],[.001]*1000):
        print(len(x),worst(x,.05),worst(x,.001))
    for n,k,o in [(800,1,.02),(800,1,.98),(1000,5,.4),(10000,1,.2)]:
        q=.02 if n<2000 else .5
        f=data(np.random.default_rng([38762011,n,k,int(100*o),3]),n,q,0,o)
        if n==800:
            f.loc[f.W>.98,"A"]=0
            f.loc[0,["W","A","Y"]]=[.999,1,0]
        if k==5:
            f["H"]=1.
            f.loc[f.index[(f.W>.98)&(f.A==1)][0],"H"]=27.
        for flip in (False,True):
            t=f.copy()
            if flip: t.Y=1-t.Y
            e=fit(t,q,k,**({"weights":"H"} if k==5 else {})).estimates["ey_regimen[rule]"]
            a,b,_,c,m,p,u,d=trial(e)
            print(n,k,flip,m,a.psi,np.ptp(b.ci),c.ci,u,d)

def two(g,censor=False):
    n=1000
    w=g.uniform(size=n)
    a=g.binomial(1,.5,n)
    l=g.binomial(1,.5,n)
    b=g.binomial(1,np.where(w>.85,.03,.4))
    y=g.binomial(1,np.where((w>.85)&(b==1),.5,.4))
    f=pd.DataFrame(dict(W=w,A=a,L=l,B=b,Y=y))
    kw={}
    if censor:
        f["C1"]=g.binomial(1,.7,n)
        f["C2"]=1.
        f.loc[f.C1==0,["L","B","Y","C2"]]=np.nan
        kw=dict(censoring_learner=LogisticRegression())
    z=f.Y[(f.W>.85)&(f.A==1)&(f.B==1)]
    if not len(z) or z.min()!=z.max(): return
    plan=DynamicRegimen("rule",(1,lambda h:(h["W"]>.85).astype(float)),rule_kind="known")
    result=LTMLE({"rule":plan},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        n_folds=1,random_state=387170011,**kw).fit(f,outcome="Y",treatment=["A","B"],
        baseline=["W"],censoring=["C1","C2"] if censor else None,time_varying=[[],["L"]])
    steps={s.time:s for s in next(iter(result.fits.values())).steps}
    prefix=np.where(steps[2].at_risk,steps[1].clever,0.)
    assert np.all(prefix[f.B.isna()]==0)
    return next(iter(result.estimates.values())),prefix

if __name__=="__main__":
    for cens in (False,True):
        g=np.random.default_rng([38762011,2,9,int(cens),3])
        while not (got:=two(g,cens)): pass
        a,b,u,c,m,p,x,d=trial(*got)
        print(cens,m,p,x,d,u.ci,c.ci)
