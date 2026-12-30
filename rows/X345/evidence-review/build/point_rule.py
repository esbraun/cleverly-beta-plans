# independent rule against the build, on random laws: K arms, strata, missing outcomes, zero weights, CDE
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,itertools,sys
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import TMLE
A="constant_arm_cell_plugin"
bad=0;checked=0;held=0
def const(y,m,scale): 
    v=y[m]; return v.size>0 and (max(v)-min(v))<=8*2.220446049250313e-16*scale
import re
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    r=np.random.default_rng(seed); n=700
    K=r.choice([2,3]); binary=bool(r.integers(2)); strata=bool(r.integers(2)); wts=bool(r.integers(2)); miss=bool(r.integers(2)); cde=bool(r.integers(2)) and K==2 and not strata
    w=r.normal(size=n); v=r.integers(0,2,n); a=r.integers(0,K,n); z=r.integers(0,2,n)
    y=(r.random(n)<.4).astype(float) if binary else r.gamma(2,2.5,n)
    c=float(r.integers(2)) if binary else float(r.choice([0,5.,100.,.3]))
    # which cells constant
    arm=int(r.integers(K)); sub=r.choice(["all","v1","z1","none"])
    cell=(a==arm)&{"all":np.ones(n,bool),"v1":v==1,"z1":z==1,"none":np.zeros(n,bool)}[sub]
    y[cell]=c
    if not binary and c==.3: y[cell&(r.random(n)<.5)]=.1+.2
    wt=np.ones(n)
    if wts:
        wt=r.uniform(.5,2,n)
        k=np.flatnonzero(cell)[:3]; wt[k]=0; y[k]=1-c if binary else 7.7
    obs=np.ones(n,bool)
    if miss: obs=r.random(n)<.85
    d=pd.DataFrame(dict(W=w,V=v,A=a,Z=z,Y=np.where(obs,y,np.nan),wt=wt))
    kw={}
    d["R"]=obs.astype(int)
    if miss: kw["delta"]="R"
    if strata: kw["strata"]="V"
    if wts: kw["weights"]="wt"
    if cde: kw["intermediate"]="Z"
    est=("ey","ate","att","atc","ey_obs") if not (miss or cde) else ("ey","ate")
    if K==2: est=tuple(x for e in est for x in (("ey0","ey1") if e=="ey" else (e,)))
    try:
        f=TMLE(estimands=est,outcome_learner=LogisticRegression() if binary else LinearRegression(),treatment_learner=LogisticRegression(),missingness_learner=LogisticRegression(),random_state=1,**({} if binary else dict(q_bounds=(0.,200.)))).fit(d,outcome="Y",treatment="A",covariates=["W","V"],**kw)
    except TypeError as e:
        print("ERR",seed,e); continue
    except Exception as e:
        print("ERR",seed,type(e).__name__,str(e)[:150]); continue
    for lev in ([0.,1.] if cde else [None]):
        res=f[lev] if cde else f.single()
        base=(wt>0)&obs&((z==lev) if cde else True)
        for name,e in res.estimates.items():
            m=base
            mm=re.search(r"V=(\d)",name)
            if mm: m=base&(v==int(mm.group(1)))
            stem=name.split("[")[0]
            if stem=="ey_obs": arms=[]
            elif stem in("ey0","ey1"): arms=[int(stem[2])]
            elif stem=="ey": arms=[int(re.match(r"ey\[(\d)",name).group(1))]
            else:
                q=re.search(r"\[(\d)\S* vs (\d)",name); arms=[int(q.group(1)),int(q.group(2))] if q else [0,1]
            exp=any(const(y,m&(a==k),np.abs(y[base]).max()) for k in arms)
            got=e.inference==A
            checked+=1; held+=exp
            if exp!=got: bad+=1; print("DIFF",seed,dict(K=K,binary=binary,sub=sub,c=c,wts=wts,miss=miss,cde=cde,strata=strata),lev,name,e.inference,exp)
print("checked",checked,"withheld",held,"bad",bad)
