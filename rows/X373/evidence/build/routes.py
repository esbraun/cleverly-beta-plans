import hashlib,sys,warnings
from pathlib import Path
import numpy as np
from tests.unit import test_threads_per_fit as t
from cleverly.estimators.serialize import dumps,loads
from cleverly.learners import _threads as u
from cleverly.exceptions import MethodConfigurationError

late=len(sys.argv)>1
if late:
    from tests.unit.test_thread_limit import Torch
    u._controller()
    m=Torch()
    m.set_num_threads(4)
    sys.modules["torch"]=m
def note(_,step):
    if late:
        assert m.pair()==(2,2)
t._Logged._note=note
def fingerprint(e):
    arr=np.r_[e.psi,e.variance,(e.ci if e.supplies_inference else ()),e.influence_curve]
    return hashlib.sha256(arr.tobytes()).hexdigest(),e.support.label,e.inference,hashlib.sha256(repr(e.bootstrap).encode()).hexdigest()
def run(case):
    data=t._frame()
    k=np.arange(300)
    kw={}
    if case=="weights":
        data["w"]=(k%5!=0).astype(float)
        kw["weights"]="w"
    if case=="clusters":
        data["id"]=k//3
        kw["id"]="id"
    if case=="strata":
        data["s"]=k%2
        kw["strata"]=["s"]
    if case=="missing":
        data["d"]=(k%7!=0).astype(int)
        data.loc[data.d==0,"Y"]=np.nan
        kw["delta"]="d"
    if case=="constant": data["Y"]=2.
    est=t._tmle(Path("unused"),.04,threads_per_fit=2,n_jobs=1,repeats=2 if case=="repeat" else 1,n_bootstrap=2 if case=="bootstrap" else 0)
    if case=="missing": est.missingness_learner=t.SpyClassifier("unused")
    est.n_folds=3 if case=="folds" else 5
    if case=="scale":
        data["Y"]*=10
        est.q_bounds=(-300.,300.)
    def fit():
        return est.fit(data,outcome="Y",treatment="A",covariates=["W1","W2"]+(["s"] if case=="strata" else []),**kw).single()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            r=fit()
        except MethodConfigurationError as ex:
            assert case=="folds"
            print(case,type(ex).__name__)
            return
        e=r.estimates["ate"]
        result=fingerprint(e)
        s=loads(dumps(r))
        assert fingerprint(s.estimates["ate"])==result
        other=fingerprint(s.estimator.refit(s.data,random_state=1).estimates["ate"])
        contrast=s.contrast(lambda x:2*x[0],["ate"]).psi
        assert contrast==2*e.psi
        if case not in ("repeat","strata","missing","constant"):
            a,_=s.estimator.retarget(s.data,s.nuisance,estimands=["ate"])
            print("retarget",fingerprint(a["ate"]))
        if late:
            t._openmp=lambda:2
            assert fingerprint(fit().estimates["ate"])==result
            t._openmp=m.get_num_threads
        print(case,e.psi,result,other,[(w.category.__name__,str(w.message)) for w in caught],r.fit_warnings)
for case in "plain weights clusters repeat constant scale folds strata missing bootstrap".split():
    if late:t._openmp=m.get_num_threads
    try:run(case)
    except Exception as exc:
        print(case,"ERROR",type(exc).__name__,str(exc)[:160])
    assert not u._STACK and u._ROOT is None
    if late:assert m.pair()==(4,4)
