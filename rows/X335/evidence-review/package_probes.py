"""Package probes: harness comparison, sign of C, ratio_trim status, exception routes, timing."""
import sys, time, numpy as np
import regimen_copy as R, run_copy as C, package_prototype as P
from cleverly.inference.fold_covariance import FoldTransfer
L=R.L
def fit(law="null",n=2000,V=10,i=335,extra={},**kw):
    R.set_law(**C.LAWS[law]); x=L.draw(n,i); t=time.perf_counter()
    r=P.LTMLE(P.LearnedRegimen(),n_folds=V,random_state=i,outcome_learner=L.outcome_learner(),pseudo_learner=L.declared_node1(),
        treatment_learner=L.nuisance_learner(),censoring_learner=L.nuisance_learner(),**kw).fit(x,**L.COLUMNS,**extra)
    return r,r.estimates[L.ESTIMAND],time.perf_counter()-t,x
which=sys.argv[1]
if which=="harness":
    r,e,t,x=fit(); s=time.perf_counter(); c=P.term()[2]; s=time.perf_counter()-s
    v=L.curve_variance(r); print("fit s",round(t,3),"pairs s",round(s,3),"(both forms; one core)")
    print("curve var",v,"reported today",e.std_error**2,"C",c,"corrected",v+max(c,0)); print("harness on today's:",abs(v-e.std_error**2)<=L.EXACTNESS_TOLERANCE*e.std_error**2,
      " on corrected:",abs(v-(v+c))<=L.EXACTNESS_TOLERANCE*(v+c), "relative gap",c/(v+c))
if which=="sign":
    for i in range(10,22):
        r,e,t,x=fit(n=503,V=3,i=i); print(i,"C",round(P.term()[2],7),"curve var",round(e.std_error**2,7))
if which=="trim":
    k=dict(treatment_probabilities=np.full((2000,2),.5),censoring_probabilities=np.full((2000,2),.9))
    for q in (None,.99):
        r,e,_,_=fit(extra=k,ratio_trim=q); print("known .5,.9 trim",q,e.inference,e.psi,e.plugin_std_error)
    for q in (.99,.999,.9999):
        r,e,_,_=fit(ratio_trim=q); print("estimated trim",q,e.inference)
if which=="errors":
    from cleverly.estimators._nuisance import pair_errors
    from cleverly.utils.parallel import map_parallel
    def job(i):
        with pair_errors(0,[1]):
            if i==0: raise RuntimeError("a defect")
            if i==1: raise ValueError("wrong matrix shape")
            return np.zeros((2,3))@np.zeros((2,3))
    for jobs in (1,2):
        for order in ([0],[1],[2],[0,1],[1,0]):
            try: map_parallel(job,order,n_jobs=jobs)
            except Exception as err: print(jobs,order,type(err).__name__,str(err)[:80])
