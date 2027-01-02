"""Compare raw binary64 values from two independent import paths."""
import warnings
import hashlib
import numpy as np
from sklearn.linear_model import LinearRegression
from cleverly.estimators import CTMLE,DRTMLE
from cleverly.sensitivity.missingness import missingness_tilt
from tests.unit.test_attributable_mar_stack import _frame,_estimator
from tests.unit.test_missingness_tilt_targeted import _fit
from tests.unit.test_replicate_weights import _brr_frame,_data
from repro import fit

def bits(v):
    return np.asarray(v,dtype="<f8").tobytes().hex()
def record(label,f,unchanged=False):
    print(label)
    for key,e in f.estimates.items():
        print(key,e.inference,e.support.label,e.support.reason,e.interval_scale,bits([e.psi,e.variance,e.std_error,*e.ci] if e.supplies_inference else [e.psi,e.variance]),hashlib.sha256(bits(e.influence_curve).encode()).hexdigest())
    obj=missingness_tilt(f,[-1.,0.,2.])
    for row in obj.to_frame().to_dict("records"):
        full=unchanged or not row["gamma"] or not row["estimand"].startswith(("par","paf"))
        print(*(f"{k}={bits(v) if isinstance(v,float) else v}" for k,v in row.items() if full or k not in ("std_err","ci_lower","ci_upper","interval_status")))
    if unchanged:
        print(str(obj.summary()))

def main(kind):
    if kind=="sparse": return record(kind,fit())
    if kind in ("constant","zero"):
        d=_frame()
        d.loc[d.Delta==1,"Y"]=0.
        return record(kind,_estimator(("par","paf") if kind=="constant" else ("par",),cross_fit=False).fit(d,outcome="Y",treatment="A",delta="Delta",covariates=["W1","W2"]).single(),True)
    if kind=="regime":
        from cleverly.interventions import Rule,Static
        rule=Rule(lambda w:np.where(w["W1"]>=0,1,0),name="rule",rule_kind="known")
        return record(kind,_fit(interventions=[rule,Static(0,name="ref")],estimands=("ey_regime",)),True)
    if kind=="ordinary": return record(kind,_fit(),True)
    if kind=="fold": return record(kind,_fit(cross_fit=True,cv_evaluation=True,estimands=("ey1","ey0","ate","att")),True)
    if kind=="ctmle": return record(kind,_fit(CTMLE,strategy="oat",estimands=("ey1","ey0","ate")),True)
    if kind=="drtmle": return record(kind,_fit(DRTMLE,reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression(),estimands=("ey1","ey0","ate")),True)
    if kind=="brr":
        d,design=_brr_frame(per=25)
        d["r"]=(d.index%7!=0).astype(int)
        d.loc[d.r==0,"y"]=np.nan
        return record(kind,_estimator(("par","paf"),cross_fit=False).fit(_data(d,replicates=design,delta="r")).single(),True)
    d=_frame(n=800)
    d["w"]=1+d.W2
    d["id"]=d.index//4
    options={"cluster":{"id":"id"},"weight":{"weights":"w"},"strata":{"strata":"W2"}}.get(kind,{})
    model=_estimator(("ey0","ey_obs","par","paf"),cross_fit=kind in ("stack","repeat","excluded"),repeats=3 if kind=="repeat" else 1,cv_evaluation=kind=="excluded")
    f=model.fit(d,outcome="Y",treatment="A",delta="Delta",covariates=["W1","W2"],**options).single()
    record(kind,f,kind=="cluster")
    if kind=="strata":
        missingness_tilt(f,[1.],estimands=[next(k for k in f.estimates if k.startswith("par") and k!="par")])
for kind in "sparse regime ordinary fold ctmle drtmle constant zero brr plain cluster weight strata stack repeat excluded".split():
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try: main(kind)
        except Exception as exc: print(kind,"error",type(exc).__name__,str(exc))
        print(kind,"warnings",[(w.category.__name__,str(w.message)) for w in ws],flush=True)
