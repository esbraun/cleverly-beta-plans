"""Coverage of a limit at a benchmarked strength, against the population bound at the population
benchmark strength (random strength) and, on the same fits, at that population strength (fixed)."""
import sys, warnings, numpy as np, pandas as pd, time
warnings.simplefilter("ignore")
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
LAWS={ # treatment coefs, outcome coefs over W1..W4
 "study":([.4,-.3,.2,0],[.5,-.4,0,.3]),
 "strong":([.7,-.3,.2,0],[.8,-.4,0,.3]),
 "weakA":([.2,-.3,.2,0],[.8,-.4,0,.3]),
 "strongA":([.7,-.3,.2,0],[.3,-.4,0,.3])}
def draw(law,n,p,rng,family):
    a,b=LAWS[law]; w=rng.normal(size=(n,p)); g=expit(-.4+w[:,:4]@a); A=rng.binomial(1,g).astype(float); m=w[:,:4]@b
    y=1+A+m+rng.normal(size=n) if family=="gaussian" else rng.binomial(1,expit(-.5+.8*A+m)).astype(float)
    return pd.DataFrame(w,columns=[f"W{j+1}" for j in range(p)]).assign(A=A,Y=y)
def fit(fr,family,seed,est=("ate","atc","ey1")):
    o={"q_bounds":(-40.,45.)} if family=="gaussian" else {}
    lr=LogisticRegression(C=np.inf,max_iter=2000)
    return TMLE(outcome_learner=LinearRegression() if family=="gaussian" else lr,treatment_learner=lr,estimands=est,simultaneous=False,random_state=seed,cross_fit=True,n_folds=5,**o).fit(fr,outcome="Y",treatment="A").single()
EST=("ate","atc","ey1")
def pop(law,family):
    fr=draw(law,1_500_000,4,np.random.default_rng(99),family); f=fit(fr,family,1); out={}
    for e in EST:
        b=f.sensitivity.benchmark(covariates=("W1",),estimand=e,random_state=1); el=ov.sensitivity_elements(f,e)
        out[e]=(b.cf_y,b.cf_d,float(f[e].psi),float(el.max_bias))
    return out
if __name__=="__main__":
    law,family,n,reps,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    P=pop(law,family); print(law,family,{k:tuple(round(x,4) for x in v) for k,v in P.items()},flush=True)
    rows=[]; t0=time.time()
    for r in range(reps):
        rng=np.random.default_rng([seed,r]); fr=draw(law,n,10,rng,family); f=fit(fr,family,r)
        for e in EST:
            cy,cd,psi,mb=P[e]; S=np.sqrt(cy*cd/(1-cd))
            try: b=f.sensitivity.benchmark(covariates=("W1",),estimand=e,random_state=r)
            except Exception as x: rows.append(dict(e=e,err=str(x)[:60])); continue
            B=ov.omitted_variable_bounds(f,e,benchmark=b); F=ov.omitted_variable_bounds(f,e,cf_y=cy,cf_d=cd)
            B2=ov.omitted_variable_bounds(f,e,benchmark=b,level=.975)
            lo,hi=psi-S*mb,psi+S*mb
            rows.append(dict(e=e,S=B.confounding_strength,Spop=S,lic=B.limit_reading.licensed,bl=B.ci_lower<=lo,bu=B.ci_upper>=hi,fl=F.ci_lower<=lo,fu=F.ci_upper>=hi,bl2=B2.ci_lower<=lo,bu2=B2.ci_upper>=hi,psi=psi<=B.ci_upper and psi>=B.ci_lower,cfy=b.cf_y,cfd=b.cf_d,lower=B.lower,upper=B.upper,lse=(B.lower-B.ci_lower)/1.6449))
        if time.time()-t0>420: break
    d=pd.DataFrame(rows); d.to_csv(f"data/f1_{law}_{family}_{n}_{seed}.csv",index=False)
    print("draws",r+1,"sec",time.time()-t0)
    print(d.groupby("e").agg(S=("S","mean"),sdS=("S","std"),Spop=("Spop","mean"),lic=("lic","mean"),bl=("bl","mean"),bu=("bu","mean"),fl=("fl","mean"),fu=("fu","mean"),bl2=("bl2","mean"),bu2=("bu2","mean"),sdlow=("lower","std"),se=("lse","mean")).round(4).to_string())
