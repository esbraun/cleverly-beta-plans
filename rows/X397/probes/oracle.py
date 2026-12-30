"""Oracle: a fit with weight-0 rows against the fit of the positive rows alone, same fold labels."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from routes import *
from cleverly.learners.crossfit import Folds
from cleverly.interventions.learned import LearnedRule
def frozen(dd, labels, **k):
    cols=k.pop("columns",dict(weights="wt")); est=k.pop("estimator",TMLE)
    o=dict(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=1e6,tol=1e-10,max_iter=1000),n_folds=5,random_state=0,simultaneous=False,q_bounds=(0.,20.),g_bounds=(.01,.99))|k
    e=est(**o); u,l=np.unique(labels,return_inverse=True)
    e._frozen_folds=(Folds(l,len(u)),); e._frozen_seeds=(0,)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=e.fit(dd,outcome="Y",treatment="A",covariates=["V","W"],**cols)
    return r.single() if hasattr(r,"single") else r
lab=np.empty(N,int)
for i,t in enumerate(FOLDS): lab[t]=i
rng=np.random.default_rng(3)
base=frame(np.arange(40)).assign(wt=rng.uniform(.5,2,N))
z=base.copy(); z.loc[lab==1,"wt"]=0.; keep=(z.wt>0).to_numpy()
cases=[dict(estimands=(a,)) for a in ("ate","att","atc","par","ey_obs")]+[msm(additive=True),dict(estimands=("ey_learned_rule",),learned_rule=LearnedRule())]
if __name__ == "__main__":
    for ts in ("pooled","fold"):
        for k in cases:
            try:
                a=frozen(z,lab,targeting_scheme=ts,**k); b=frozen(z[keep].reset_index(drop=True),lab[keep],targeting_scheme=ts,**k)
                for n in a.estimates:
                    x,y=a.estimates[n],b.estimates[n]; cv=a.cv_targeting
                    print(ts,n,f"{x.psi:.6f} dpsi {x.psi-y.psi:.1e} dse {x.std_error-y.std_error if np.isfinite(x.variance) else np.nan:.1e}",x.inference,"| fold report", None if cv is None else sorted(cv.fold_evaluated))
                if cv is not None: cv.summary(); cv.to_frame(); str(a.summary())
            except Exception as e: print(ts,list(k),type(e).__name__,str(e)[:200])
