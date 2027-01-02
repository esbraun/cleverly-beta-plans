import hashlib,warnings
from unittest.mock import patch
from contextlib import nullcontext
import numpy as np
from cleverly.inference import _hidden as h
from cleverly.estimators import AdaptiveIPTW
from tests.unit import test_shift_fit as shift,test_missingness_tilt_targeted as tilt
from tests.unit.test_policy_ratio_interval import _paf
from tests.studies import point_survival_curve_properties as surv
from tests.unit.test_ipsi_e2e import IPSI,TILTS,make_longitudinal,LONGITUDINAL_NODES,longitudinal_learners
from tests.unit.test_mediation_incremental import _cached
from tests.unit.test_hidden_variance_refits import _point_fit
from tests.unit.test_learned_rule_in_sample import _fit as learned
from cleverly.interventions import Incremental
from cleverly.inference.results import smooth_contrast

def digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()

def check(label,fn,only=None):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        obj=fn()
        es=obj if isinstance(obj,dict) else obj.estimates
        rows=[]
        for key,e in es.items():
            if only and key not in only: continue
            meta=(e.inference,e.support.label,e.support.reason,e.interval_scale)
            values=[e.std_error,*e.ci,e.pvalue] if e.supplies_inference else [e.plugin_std_error,*e.plugin_interval]
            data=np.asarray([e.psi,e.variance,e._added,*values],dtype=float)
            rows.append((key,meta,data.tobytes(),e.influence_curve.tobytes()))
        assert rows
        notes=[(v.category.__name__,str(v.message)) for v in ws]
    print(label,len(rows),len(notes),digest((rows,notes)),flush=True)

def off():
    with patch.object(h,"_mar_mode",return_value="off") if hasattr(h,"_mar_mode") else nullcontext():
        return tilt._fit()
def nonzero():
    f=tilt._fit()
    return tilt.targeted_tilt_estimates(f,f.repeats[0],list(tilt._tilt_targets(f).values()),1.,dict.fromkeys(f.data.arm_codes,1.))[0]
def smooth():
    f=tilt._fit()
    return {"smooth":smooth_contrast(f.estimates,lambda v:v[0]**2+v[1],["ey1","ey0"],n=f.n)}
check("off",off)
check("natural-PAR-PAF",lambda:_paf(True),{"ey_obs","par","paf"})
check("complete",_paf)
check("known-complete",lambda:_point_fit()[1])
check("tilt",nonzero)
check("smooth",smooth)
check("ATT",tilt._fit,{"att"})
check("shift",lambda:shift.fit(policies=shift.SHIFTS))
check("learned",learned)
check("mediation",lambda:_cached("with_z"))
check("survival",lambda:surv.fit_label("survival_t5",surv.draw("survival_t5",2000,701863208)))
check("longitudinal",lambda:IPSI(TILTS,**longitudinal_learners()).fit(make_longitudinal(n=400,seed=701863209)[0],outcome="Y",**LONGITUDINAL_NODES))
check("adaptive-IPTW",lambda:tilt._fit(AdaptiveIPTW,estimands=("ey0","ey1","ate"),form="one_step"))
check("incremental",lambda:tilt._fit(incremental=[Incremental(1.),Incremental(2.)],estimands=None))
from tests.unit.test_attributable_mar_stack import _frame
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE
from tests.unit.test_policy_ratio_interval import _lr
def continuous():
    d=_frame()
    d["Y"]+=d.W1
    return TMLE(outcome_learner=LinearRegression(),treatment_learner=_lr(),missingness_learner=_lr(),cross_fit=False,random_state=71,simultaneous=False,estimands=("ey0","ey1","ate")).fit(d,outcome="Y",treatment="A",delta="Delta",covariates=["W1","W2"]).single()
check("continuous",continuous)
from tests.unit.test_policy_ratio_interval import _mar_data,_mar_fit
check("empty ratios",lambda:_mar_fit(_mar_data()),{"rr","or","ey_obs","ey0"})
def responded():
    d=_mar_data()
    ii=d.index[(d.W==1)&(d.A==1)][:2]
    d.loc[ii,"R"]=1
    d.loc[ii,"Y"]=[0.,1.]
    return _mar_fit(d)
check("responders",responded)
