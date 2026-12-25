"""Two stochastic policies whose treatment probabilities differ by e; no event in arm 0."""
from common import *
from cleverly.estimators import TMLE
from cleverly.interventions import Stochastic
rng=np.random.default_rng(0); n=2000; w=rng.normal(size=n); a=rng.binomial(1,.5,n)
d=pd.DataFrame(dict(w=w,a=a,y=np.where(a==1,rng.random(n)<.3,0).astype(int)))
def pol(p,nm): return Stochastic(lambda f,p=p: np.column_stack([np.full(len(f),1-p),np.full(len(f),p)]),name=nm,density_kind="known")
for e in (.1,1e-4,1e-6,1e-7,1e-8,1e-10):
    try: r=TMLE(outcome_learner=KnownClass(lambda x: np.where(x[:,0]>.5,.3,.02)),treatment_learner=half(),n_folds=2,random_state=0,interventions=(pol(.3,"p1"),pol(.3+e,"p2")),estimands=["regime"] if False else ["ey_regime"]).fit(d,outcome="y",treatment="a",covariates=["w"]).single()
    except Exception as x: print(e,type(x).__name__,str(x)[:200]); continue
    print("## e=%g"%e); show("",r); info(r)
