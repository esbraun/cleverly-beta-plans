"""Policy ratios, attributable risks and tilted bounds."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from cleverly.estimators import TMLE
from cleverly.inference import Transform, interval_reference, skew_widened_ci
from cleverly.inference._hidden import hidden_variance
from cleverly.inference.results import ratio_contrast, smooth_contrast, transform_estimate, median_covariance
from tests.unit.test_correlated_contrast_interval import _pair, _record
from tests.unit.test_hidden_flag import _two

def _ratio(pair=None, **kw):
    a,b=(pair or _pair()).components
    return ratio_contrast({"a":a,"b":b},"a","b",name="result",n=100,**kw)

def _part(u,v):
    return ((1-.025**.02)/norm.isf(.025))**2*((u+.5*v)**2+(.5*v)**2)

@pytest.mark.parametrize("kind,complement",[("rr",False),("or",False),("rr",True)])
def test_formula(kind,complement):
    a,b=_pair().components
    e=_ratio(kind=kind,complement=complement)
    def slope(p):
        return 1/(p*(1-p)) if kind=="or" else 1/(1-p if complement else p)
    part=_part(slope(a.psi),-slope(b.psi))
    assert e._added==pytest.approx(part)
    assert e.interval_scale=="log_skew_t"
    assert e.ci==pytest.approx(np.exp(skew_widened_ci(e.inference_value,np.sqrt(e.variance+part),.05,df=e.effective_df,acceleration=e.acceleration)))

def test_disjoint():
    for kind in ("rr","or"):
        e=_ratio(_pair(shared=False),kind=kind)
        assert e.interval_scale=="log"
        assert e.ci==pytest.approx(np.exp(e.inference_value+np.array([-1,1])*norm.isf(.025)*e.std_error))
        assert e.pvalue==pytest.approx(2*norm.sf(abs(e.inference_value/e.std_error)))

def _lr():
    return LogisticRegression(C=1e6,max_iter=500)

def _ix():
    return make_pipeline(PolynomialFeatures(2,interaction_only=True),_lr())

def _paf(missing=False,repeats=1):
    n=3000 if missing else 2000
    rng=np.random.default_rng(927)
    w=rng.binomial(1,.5,n)
    a=rng.binomial(1,.04 if missing else .02,n)
    r=rng.binomial(1,.9-.2*a-.2*w) if missing else np.ones(n)
    y=np.where(r,rng.binomial(1,.035+.03*w if missing else .05,n),np.nan)
    return TMLE(outcome_learner=_ix() if missing else _lr(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=repeats>1,n_folds=5,repeats=repeats,simultaneous=False,random_state=1,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=y,A=a,W=w,R=r)),delta="R" if missing else None,outcome="Y",treatment="A",covariates=["W"]).single()

@pytest.mark.parametrize("missing,repeats",[(False,1),(False,3),(True,1)],ids=["paf_hidden","paf_median","paf_missing"])
def test_attributable(missing,repeats):
    fit=_paf(missing,repeats)
    for name,e in fit.estimates.items():
        if name.startswith(("par","paf")):
            assert e.interval_scale=="skew_t"
            if repeats>1:
                parts=[d.estimates[name] for d in fit.repeats]
                v=np.median([p.variance+p._added+(p.psi-e.psi)**2 for p in parts])
                assert e.variance==pytest.approx(v)
                assert median_covariance([d.estimates for d in fit.repeats],[name])[0,0]==pytest.approx(v)
            else:
                assert fit.estimates["ey_obs"]._record is not None

def test_mediation_rare():
    from cleverly.data.mediation_data import MediationData
    from cleverly.estimators.mediation import MediationTMLE
    rng=np.random.default_rng(952)
    n=2000
    w=rng.binomial(1,.5,n)
    a=rng.binomial(1,.3,n)
    z=rng.binomial(1,.4+.2*a)
    m=rng.binomial(1,.3+.2*a)
    y=rng.binomial(1,.005+.015*m)
    data=MediationData.from_design(pd.DataFrame(dict(W=w,A=a,Z=z,M=m,Y=y)).astype(float),outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder="Z",family="binomial")
    fit=MediationTMLE(scale="ratio",outcome_learner=_ix(),treatment_learner=_lr(),intermediate_learner=_ix(),mediated_treatment_learner=_ix(),mediated_intermediate_learner=_ix(),pseudo_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),LinearRegression()),n_folds=5,random_state=1).fit(data)
    assert next(v for k,v in fit.estimates.items() if k.startswith("iie")).interval_scale=="log_skew_t"

def test_leverage():
    from cleverly.inference.influence import LeverageCorrection,with_leverage
    e=with_leverage(_ratio(),LeverageCorrection(20.,20.,1.))
    assert e._added>0
    assert e.std_error**2==pytest.approx(e.variance*e.leverage.multiplier+e._added)

def test_reference():
    e=_ratio()
    ref=interval_reference(e)
    assert (ref.lower,ref.upper)==pytest.approx(e.ci)
    assert ref.interval_scale=="log_skew_t"

def test_inversion():
    e=_ratio()
    a,b=_pair().components
    inv=_ratio(replace(_pair(),components=(b,a)))
    assert inv.ci==pytest.approx(1/np.array(e.ci[::-1]))
    for null in (.5,1.,3.):
        test=e.wald_test(null)
        assert np.sign(test.statistic)==np.sign(e.psi-null)
        for level in (.5,.8,.9,.95,.99):
            ref=interval_reference(e,level=level)
            assert (test.pvalue<1-level)==(not ref.lower<=null<=ref.upper)
    assert e.reads_skew_t

def test_maps():
    a,b=_pair().components
    def smooth(**kw):
        return smooth_contrast({"a":a,"b":b},lambda x:x[0]/x[1],["a","b"],n=100,**kw)
    e=_ratio()
    for q in (smooth(scale="ratio"),smooth(transform=Transform.log()),transform_estimate(smooth(),Transform.log())):
        assert q.interval_scale=="log_skew_t"
        assert q._added==pytest.approx(e._added,rel=1e-7)
        assert q.ci==pytest.approx(e.ci,rel=1e-7)

def test_shared():
    a=np.arange(100)%2
    r=_record(a,np.zeros(100),.8)
    assert hidden_variance(r,r,.05,slopes=(5.,-10.))==pytest.approx((4**2+1)*((1-.025**.02)/norm.isf(.025))**2)

def test_containment():
    e=_ratio()
    for v in np.linspace(.0001,1,2000):
        d=replace(e,variance=v)
        lo,hi=d.ci
        assert lo<=np.exp(e.inference_value-norm.isf(.025)*np.sqrt(v))*(1+1e-12)
        assert hi>=np.exp(e.inference_value+norm.isf(.025)*np.sqrt(v))*(1-1e-12)

def test_incompatible():
    a,b=_pair().components
    r=b._record
    b=replace(b,_record=replace(r,population=replace(r.population,target=(2,None))))
    e=_ratio(replace(_pair(),components=(a,b)))
    assert e.reads_skew_t and not e._added and e.support.label=="experimental"

def test_flag():
    e=_ratio(_two(1.4))
    assert e._hidden>0
    for f in (1.299,1.301):
        q=replace(e,variance=e._hidden/(f*f-1))
        assert bool(q._added)==bool(q._flag)==(f>1.3)

def test_withholding():
    from cleverly.inference._hidden import withhold_tilt
    for f in (1.099999,1.1,1.100001):
        assert withhold_tilt(.5,.5,f*f-.5)==(f>1.1)
