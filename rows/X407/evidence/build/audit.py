"""Check the final witnesses on BASE and the final policy ordering and contrasts on tmle."""
from pathlib import Path
from unittest.mock import patch
import warnings
import pytest
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.longitudinal import LTMLE, DynamicRegimen, LongitudinalData
from cleverly.interventions import FittedPolicy, Incremental, JointPolicy, Shift, DoseQuantile
from cleverly.exceptions import CapabilityError
from cleverly.estimators.serialize import loads, dumps
import tests.unit

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
tests.unit.__path__.insert(0, str(Path("../tmle/tests/unit").resolve()))
from tests.unit import test_cluster_jackknife_fitted as j, test_fitted_policy as f

warnings.simplefilter("ignore")
if Path.cwd().name == "base":
    for v in (None,"influence_curve","jackknife"):
        for reverse in (False,True):
            try:
                j.test_tilt_with_fitted_policy(reverse,v)
            except ValueError as e:
                print(v,reverse,type(e).__name__,e)
            else:
                raise AssertionError("unexpected BASE success")
    for kind in ("fitted","separate","held"):
        with pytest.MonkeyPatch.context() as mp:
            try:
                if kind=="held":
                    f.test_held_tilt_refuses_before_a_separate_policy()
                else:
                    f.test_tilt_refuses_before_any_policy(mp,"fit",False,False,kind)
            except AssertionError as e:
                assert "fit was called" in str(e)
                print(kind,e)
            else:
                raise AssertionError("unexpected BASE success")
    print("9 BASE failures reproduced")
    raise SystemExit

frame=j.tilt_frame()
t=Incremental(2.)
node=FittedPolicy("f",fit=f._never,target="fold_average")
data=LongitudinalData.from_frame(frame.assign(A3=frame.A1,A4=frame.A2),outcome="Y",baseline=["W"],treatment=["A1","A2","A3","A4"])
for plans in ({"earlier":(1,node,t,t),"other":(t,node,1,1)}, {"earlier":(1,node,t,node)}):
    try:
        LTMLE(plans,n_folds=5,random_state=0,**j.CONTINUOUS).fit(data)
    except CapabilityError as e:
        assert all(x in str(e) for x in ("'earlier'","'A2'","'A3'")) and "'A4'" not in str(e)
        print(e)
    else:
        raise AssertionError("missed first tilt")
joint=JointPolicy("joint",{"A2":j.to_arm(1),"D":Shift(.25,cap=DoseQuantile(.75),target="fold_average")},policy_kind="known")
cols=dict(outcome="Y",baseline=["W"],treatment=["A1",["A2","D"]],continuous_treatment=["D"])
panel=frame.assign(D=np.random.default_rng(42).normal(size=400))
with patch("cleverly.longitudinal.regimen.fit_tuner",side_effect=AssertionError):
    with pytest.raises(CapabilityError) as caught:
        LTMLE([DynamicRegimen("joint",(t,joint))],n_folds=5,random_state=0,**j.CONTINUOUS).fit(panel,**cols)
    print(caught.value)
    assert "Stochastic" in str(caught.value)
fit,oracle,_=j.tilt_pair(panel,lambda tilt:[DynamicRegimen("joint",(t if tilt else j.known_policy(1/3,2/3),joint))],columns=cols|dict(treatment_probabilities={"A1":f.HALF}),density_bins=10)
j.check_replay(fit,oracle)
print("joint component fit and replay equal")

fr=frame.assign(id=np.arange(400)//25)
fr["wt"]=np.where(fr.id==3,0.,1.+fr.id%3)
calls=[]
def weighted(tilt):
    fitted,count=j.scripted([j.to_arm(a) for a in j.ARMS])
    calls.append(count)
    return [DynamicRegimen("p",(fitted,t if tilt else j.known_policy(1/3,2/3))),DynamicRegimen("control",(1,1))]
fit,oracle,_=j.tilt_pair(fr,weighted,columns=dict(weights="wt",mechanism_law="target"),variance="jackknife",reference="control")
print("training sizes",calls)
assert calls[0]==calls[1] and len(calls[0])==5
for x in (fit,loads(dumps(fit))):
    for key,a in x.estimates.items():
        assert a.supplies_inference and a.jackknife and not a.jackknife.failures
        print(key,a.psi,a.ci,a.support.label,len(a.jackknife.covariance.clusters))
    assert len(j.complete(x).clusters)==15
    def contrast(r):
        return r.contrast(lambda v:v[0]-v[1],list(r.estimates)[:2],gradient=lambda v:np.array([1.,-1.]))
    j.check_estimate(contrast(x),contrast(oracle))
    print("smooth",contrast(x).psi,contrast(x).ci)
print("audit PASS")

