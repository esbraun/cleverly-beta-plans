"""A declared rule must not read a loose tol: the slope of an age-like modifier, 5,000 rows, by tol, shipped and repaired."""
import warnings,probe,prototype,numpy as np
from multiprocessing import Pool
import cleverly.estimators.targeting as T
from cleverly.estimators import TMLE
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
def go(a):
    how,rule,tol,(lo,hi)=a
    if how=="after": prototype.install("info")
    else: T.solve_one_step=prototype.shipped
    f=probe.frame(0,5000,"age");f["V"]=lo+(hi-lo)*f["V"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=TMLE(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=5,random_state=0,simultaneous=False,targeting="one_step",stopping=rule,tol=tol,q_bounds=(-10.,25.),cross_fit=False,**probe.axis("difference")).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
    e=list(r.estimates.values())[-1];x=next(iter(r.fluctuations.values()))
    return how,rule,tol,(lo,hi),e.psi*(hi-lo),e.plugin_std_error*(hi-lo),x.converged,x.n_iter
if __name__=="__main__":
    with Pool(4) as p:
        for r in p.imap(go,[(h,ru,t,c) for h in("before","after") for ru in("scaled_var","sample_size") for t in(1e-10,1e-3,.05) for c in((0,1),(50,60))],1): print(*r[:4],f"{r[4]:.8f} se {r[5]:.4f}",*r[6:],flush=True)
