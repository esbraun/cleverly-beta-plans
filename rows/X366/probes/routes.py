"""Every route with a validation fold of weight 0, on main: one line per fit."""
import os, sys, warnings
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from tests.unit.test_projection_fold_rank import *
import itertools
def show(tag, f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = f(); r = r.single() if hasattr(r,'single') else r
            for k,x in r.estimates.items():
                cv = r.cv_targeting
                fe = None if cv is None else cv.fold_evaluated.get(k)
                print(tag, k, f"{x.psi:.5f} {np.sqrt(x.variance):.5f} {x.inference}", "foldrep", None if fe is None else (round(fe.psi,5), round(float(np.sqrt(fe.variance)),5)))
        except Exception as e:
            print(tag, type(e).__name__, str(e)[:170])
def go(d, **k):
    cols = k.pop('columns', dict(weights='wt')); est=k.pop('estimator',TMLE)
    o=dict(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=5,random_state=0,simultaneous=False,q_bounds=(0.,20.))
    cov=[c for c in ("V","W") if c in d]
    return est(**(o|k)).fit(d,outcome="Y",treatment="A",covariates=cov,**cols)
d=frame([1]).assign(wt=1.); d.loc[FOLDS[1],"wt"]=0.
if __name__=="__main__":
    for ts,cv in itertools.product(["pooled","fold"],[False,True]):
        for a in ["ate","att","atc","rr","ey_obs","par"]:
            dd = d.assign(Y=(d.Y>6).astype(float)) if a=="rr" else d
            kw = dict(q_bounds=(0.005,.995)) if a=="rr" else {}
            show(f"{ts} cv={cv}", lambda: go(dd,targeting_scheme=ts,cv_evaluation=cv,estimands=(a,),**kw))
    # treated rows of one fold have weight 0, the fold has mass
    e=frame([1]).assign(wt=1.); m=np.zeros(N,bool); m[FOLDS[1]]=True; e.loc[m&(e.A==1),"wt"]=0.
    for ts,cv in itertools.product(["pooled","fold"],[False,True]):
        for a in ["ate","att","atc"]:
            show(f"noarm {ts} cv={cv}", lambda: go(e,targeting_scheme=ts,cv_evaluation=cv,estimands=(a,)))
    for est in (CTMLE,DRTMLE):
        for cv in (False,True):
            show(f"{est.__name__} fold cv={cv}", lambda: go(d,estimator=est,targeting_scheme="fold",cv_evaluation=cv,estimands=("ate",)))
            show(f"{est.__name__} pooled cv={cv}", lambda: go(d,estimator=est,targeting_scheme="pooled",cv_evaluation=cv,estimands=("ate",)))
    dc=d.assign(c=np.arange(N)//1)
    show("cluster fold cv", lambda: go(dc,targeting_scheme="fold",cv_evaluation=True,estimands=("ate",),columns=dict(weights="wt",id="c")))
    show("msm fold cv", lambda: go(d,targeting_scheme="fold",cv_evaluation=True,**msm()))
    show("msm fold", lambda: go(d,targeting_scheme="fold",**msm(additive=True)))
    show("em fold cv", lambda: go(d,targeting_scheme="fold",cv_evaluation=True,**contrast()))
    show("repeats fold cv", lambda: go(d,targeting_scheme="fold",cv_evaluation=True,estimands=("ate",),repeats=3))
    show("boot", lambda: go(d,targeting_scheme="fold",cv_evaluation=True,estimands=("ate",),n_bootstrap=20))
