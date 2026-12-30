import warnings,collections,itertools; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,importlib
from sklearn.linear_model import LinearRegression as L,LogisticRegression as G
from cleverly.exceptions import DataError
from cleverly.survival import result as R
from tests.unit import test_continuous_longitudinal as panel, test_continuous_survival_functionals as ct
r=np.random.default_rng(5)
# exact time: own oracle against the check
pool=["a","b","a, b","b, a","a vs b","b vs a","c","b, c","b vs a, c","a, c","c @ t=1"]
C=collections.Counter()
def clash(arms,causes,times,taus):
    ev=[""] if len(causes)==1 else [", "+c for c in causes]; out=[]
    for t in times:
        out+=[("risk",f"{a}{c}",t) for a in arms for c in ev]
        out+=[("diff",f"{a} vs {arms[0]}{c}",t) for a in arms[1:] for c in ev]
    for t in taus:
        labs=[*arms,f"{arms[1]} vs {arms[0]}"]
        out+=[("rmtl",f"{a}{c}",t) for a in labs for c in ev]+[("rmst",a,t) for a in labs]
    return len(set(out))<len(out)
for _ in range(20000):
    base=bool(r.integers(2)); k=2 if base else int(r.integers(1,5))
    arms=[str(z) for z in r.choice(pool,k,replace=False)]; causes=[str(z) for z in r.choice(pool,r.integers(1,4),replace=False)]
    taus=(1.5,) if base and r.integers(2) else ()
    w=clash(arms,causes,(.5,1.),taus)
    try: R._check_survival_names(arms,causes,(.5,1.),taus); g=False
    except DataError: g=True
    C[("exact",w,g)]+=1
print(C)
# are the checked names a superset of those reported by a fit
seen=[]
orig=R._check_parameter_names
def spy(e): e=list(e); seen.append([a for a,_ in e]); orig(iter(e))
R._check_parameter_names=spy
for lab,run in (("ct",lambda:ct._fit()),("panel",lambda:panel.ContinuousLongitudinalTMLE([10.,20.],regimens={"a":0,"a, b":1},reference="a, b",causes={1:"c",2:"d"},cross_fit=False,random_state=0,**panel.COX).fit(panel.simulate_ct(300,1),**panel.CT_COLUMNS))):
    seen.clear(); f=run(); n=set(f.estimates); print(lab,len(n),"missing",sorted(n-set(seen[-1])),"extra",sorted(set(seen[-1])-n))
# duplicate times
for h in ([.5,.5,1.],[1.,1.]):
    try: ct.ContinuousSurvivalTMLE(h,cross_fit=False); print("dup horizons constructed")
    except Exception as e: print(type(e).__name__,str(e)[:100])
# DRTMLE strata collisions
from cleverly.estimators import DRTMLE,CTMLE,TMLE
from cleverly.interventions import Static,LearnedRule,NaturalCourse
d=np.random.default_rng(1);n=600;x=d.normal(size=n);s=d.integers(0,2,n);a=d.integers(0,3,n)
f=pd.DataFrame(dict(y=(x+a+s+d.normal(size=n)>1).astype(int),x=x,S=s))
for last in ("a][S=1","a][S=9"):
    g=f.assign(t=np.array(["a","b",last])[a])
    for cls,kw in ((DRTMLE,dict(reduced_outcome_learner=L(),reduced_treatment_learner=L(),reduced_mechanism_residual_learner=L())),(TMLE,{})):
        for how in ("_planned_fits","fit"):
            try: o=getattr(cls(estimands=("ey","ate"),reference="b",treatment_learner=G(),outcome_learner=G(),cross_fit=False,random_state=1,simultaneous=False,**kw),how)(g,outcome="y",treatment="t",covariates=["x","S"],strata=["S"]); print(cls.__name__,how,last,"accepted",len(o.single().estimates) if how=="fit" else "")
            except Exception as e: print(cls.__name__,how,last,type(e).__name__,str(e)[:110])
