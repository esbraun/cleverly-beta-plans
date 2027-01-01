"""Exploratory paired screens on BASE. No study keys."""
import sys,time,warnings
from dataclasses import replace
from scipy.special import expit
from scipy.stats import norm
from base import np,pd,fit,data,TMLE,LogisticRegression
from functools import lru_cache
from scipy.optimize import brentq


@lru_cache(None)
def truth(rate,poor):
    h,p=np.polynomial.hermite.hermgauss(48)
    h=h*np.sqrt(2)
    p=p/np.sqrt(np.pi)
    g=expit(-.3+(.9 if poor else .4)*h[:,None]-.3*h)@p
    v=.6*h[:,None]+np.sqrt(.52)*h
    k=brentq(lambda a:p@expit(a+v)@p-rate,-12,5)
    return k,p@((1-g)*(expit(k+v)@p)+g*(expit(k+v+.5)@p))


def ordinary(name,seed):
    clusters,percent,poor=map(int,name.split("_"))
    rng=np.random.default_rng(seed)
    z=np.arange(2000)//(2000//clusters)
    x=rng.normal(size=clusters)[z]
    w,v=rng.normal(size=(2,2000))
    e=.6*rng.normal(size=clusters)[z]
    b=percent/100
    k,o=truth(b,poor)
    a=rng.binomial(1,expit(-.3+(.9 if poor else .4)*x-.3*v))
    r=rng.binomial(1,expit((.9 if poor else 1.6)+(.8 if poor else .3)*w-.3*a))
    y=rng.binomial(1,expit(k+.6*x+.4*w+.5*a+e))
    d=pd.DataFrame(dict(W=x,X=w,V=v,Z=z,A=a,R=r,Y=np.where(r,y,np.nan)))
    return d,b,o


def logistic(d,keys):
    lr=lambda:LogisticRegression(C=1e6,max_iter=500)
    return TMLE(outcome_learner=lr(),treatment_learner=lr(),missingness_learner=lr(),
                cross_fit=False,random_state=791428,simultaneous=False,estimands=keys).fit(
                d,outcome="Y",treatment="A",delta="R",covariates=["W","X","V"],id="Z").single()


def bounds(f,unit,truth):
    x,y=f["ey0"],f["ey_obs"]
    arm,nat=x._record,y._record
    p=arm.population
    node=p.nodes[0]
    B,O=x.psi,y.psi
    unit=unit[p.rows]
    u=p.weights/p.weights.sum()
    F=np.asarray(f.fluctuations["mean"].targeted.arms[0])
    D=np.asarray(f.fluctuations["natural_course"].targeted.observed)
    np.testing.assert_allclose([u@F,u@D],[B,O],atol=1e-12,rtol=0)
    i,j=[np.bincount(unit,weights=e.influence_curve)/len(u) for e in (x,y)]
    z=norm.isf(f["paf"].alpha/2)
    gram=np.array([i@i,i@j,j@j])
    def noise(b,o):
        return z*np.sqrt(np.maximum(0,gram[0]-2*b/o*gram[1]+(b/o)**2*gram[2]))/o
    s=noise(B,O)
    total=np.zeros(3)
    for a,G in enumerate(nat.chances[0].T):
        J=arm.chances[0][:,a]
        K=node.taken==a
        L=-u*J/O/node.bounded[:,a]
        V=u*B/O**2/nat.response[:,a]
        M=u*abs(-J/O+B/O**2*G)
        valid=K&np.isfinite(p.outcome)&(u>0)
        amt=L*arm.residuals[0]+V*nat.residuals[0]
        credit=np.sum(np.bincount(unit[valid],weights=amt[valid])**2)
        U=arm.predictions[0][:,a]
        best=np.zeros(3)
        use=np.flatnonzero(M>0)
        if not len(use):
            continue
        with np.errstate(divide="ignore",invalid="ignore"):
            raw=M/np.where(G>0,node.raw[:,a],1.)
        for key,value in [(abs(L+V),None),(raw,None),(-U,0),(U,1)]:
            h=use[np.argsort(-key[use],kind="stable")]
            k=key[h]
            with np.errstate(invalid="ignore"):
                edge=(abs(np.diff(k))>1e-9*np.maximum(abs(k[1:]),abs(k[:-1])))|(np.isfinite(k[1:])!=np.isfinite(k[:-1]))
            r=np.flatnonzero(valid[h])
            first=np.zeros(len(h),int)
            first[r[np.unique(unit[h[r]],return_index=True)[1]]]=1
            m=first.cumsum()
            Y=p.outcome[h]
            lo=np.minimum.accumulate(np.where(valid[h],Y,np.inf))
            hi=np.maximum.accumulate(np.where(valid[h],Y,-np.inf))
            e=np.flatnonzero(np.r_[edge,True]&((m==0)|((lo==hi)&((value is None)|(lo==value)))))
            if not len(e):
                continue
            empty=m[e]==0
            q=np.where(empty,1,1-.025**(1/np.maximum(m[e],1)))
            mass,cb,co,ab,ao=[v[h].cumsum()[e] for v in (M,u*J*F,u*K*D,u*J,u*K)]
            best=np.maximum(best,max(mass*q)**2)
            for t in [0,1]:
                T=np.where(empty,t,q if t else 1-q)
                b=np.clip(B-cb+T*ab,0,1)
                o=O-co+T*ao
                ok=(empty|(lo[e]==1-t))&(o>8*np.spacing(np.maximum.reduce([np.full(len(e),O),co,T*ao])))
                if ok.any():
                    best=np.maximum(best,max(abs(B/O-b[ok]/o[ok]))**2)
                ok &= empty
                if ok.any():
                    d=abs(B/O-b[ok]/o[ok])
                    best[1]=max(best[1],max((d+noise(b[ok],o[ok]))**2-s*s))
                    best[2]=max(best[2],max((d+noise(*truth))**2-s*s))
        total+=np.maximum(0,best/z**2-credit)
    return total


def draw(name,i):
    seed=[0x728CA41,91,i]
    if "_" in name:
        return ordinary(name,seed)
    if name=="mixed":
        return data("few",i,"mixed",seed)[0],.05,.067
    rng=np.random.default_rng(seed)
    size={"shared":4,"unequal":[1,7]*250}.get(name,1)
    n=500 if name in ("shared","unequal") else 2000
    w,a=rng.binomial(1,.5,(2,n))
    r=rng.binomial(1,np.where(a*w,.002,.9))
    y=rng.binomial(1,np.array([[.01,.30],[.05,.01]])[a,w])
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=np.arange(n)))
    d=d.iloc[np.repeat(np.arange(n),size)].reset_index(drop=True)
    if n==2000:
        d.Z=np.arange(n)//(100 if name=="twenty" else 4)
    return d,.155,.0925


def one(name,i):
    d,b,o=draw(name,i)
    kw={} if name=="iid" else dict(id="Z")
    if name=="zero":
        d["wt"]=(np.arange(len(d))%13!=0).astype(float)
        kw["weights"]="wt"
    keys=["ey0","ey_obs","par","paf"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if "_" in name:
            f=logistic(d,keys)
        elif name=="wrong":
            lr=lambda:LogisticRegression(C=1e6,max_iter=500)
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures
            f=TMLE(outcome_learner=lr(),treatment_learner=lr(),
                   missingness_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),lr()),
                   cross_fit=True,n_folds=5,random_state=791428,simultaneous=False,estimands=keys).fit(
                   d,outcome="Y",treatment="A",delta="R",covariates=["W"],**kw).single()
        else:
            f=fit(d,keys,"ids",dict(cross_fit=name!="mixed",n_folds=5),**kw)
    x=f["paf"]
    truth=1-b/o
    unit=np.arange(len(d)) if name=="iid" else d.Z.to_numpy()
    old,new,oracle=bounds(f,unit,(b,o))
    def reading(bound):
        if name=="iid":
            return replace(x,_contrast=replace(x._contrast,bound=bound)).ci
        a=max(0,bound-(x.node.node_variance if x.node else 0))
        return x.psi+(np.array(x.ci)-x.psi)*np.sqrt(1+a/x.variance)
    intervals=[x.ci,reading(old),reading(new)]
    widths=[h-l for l,h in intervals]
    group=-1 if "_" in name else d.Y[(d.W==1)&(d.A==1)].nunique()
    return [i,group,*[l<=truth<=h for l,h in intervals],*widths,old,new,reading(oracle)[0]<=truth<=reading(oracle)[1]]


if __name__=="__main__":
    start=time.process_time()
    for name in sys.argv[2:]:
        v=pd.DataFrame([one(name,i) for i in range(int(sys.argv[1]))],
                       columns="i group base old new wb wo wn before after oracle".split())
        v.to_csv(name+".csv",index=False)
        print(name,v.groupby("group")[["base","old","new"]].sum(),v.group.value_counts(),
              v[["base","old","new"]].sum(),v[["wb","wo","wn"]].median(),
              (v.wn>v.wo*1.000000001).sum(),time.process_time()-start,flush=True)
