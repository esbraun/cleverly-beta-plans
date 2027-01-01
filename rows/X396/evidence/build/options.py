"""Fit, round trip, replay, refit and read the same options."""
from pathlib import Path
import warnings,importlib
from unittest.mock import patch
import numpy as np
import cleverly
from cleverly.estimators.serialize import loads,dumps
from cleverly.inference import ParameterEstimate
from cleverly.sensitivity.positivity import truncation_curve
from cleverly.validation import refute
from cases import case
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
warnings.filterwarnings("ignore")
from cleverly.plotting import forest
from cleverly.plotting._forest import _row

def read(f):
    return {k:v for k,v in f.estimates.items() if k.startswith("ate")}
def draw(f,mode):
    diff=read(f)
    k=next(iter(diff))
    e=diff[k]
    restored=loads(dumps(f))
    assert e.plugin_interval==restored[k].plugin_interval or not e.supplies_inference
    for name,v in diff.items():
        assert restored[name]._added==v._added and restored[name]._split_added==v._split_added
        if mode in ("cluster","missing","estimated","constant","continuous","disjoint","none"):
            assert not v._adaptive_checked and not v._added
        else:
            assert v._adaptive_checked or not v.supplies_inference
    print(k,e.inference,e.interval_scale,e.variance_source,end=" ")
    for method in ["sweep","retarget","bootstrap"]:
        try:
            if method=="sweep":
                z=truncation_curve(restored,bounds=[.02,f.config.g_bounds])
                for name,x in diff.items():
                    rows=z[(z.estimand==name)&z.is_fitted_bound]
                    assert len(rows)==1
                    for col,val in x.spread_columns(pvalue=False).items():
                        np.testing.assert_allclose(rows[col],val,atol=1e-13,rtol=1e-10)
            elif method=="retarget":
                for split in f.repeats:
                    rr,_=f.estimator.retarget(f.data,split.nuisance,estimands=f.config.estimands)
                    for name in diff:
                        assert rr[name]._added==split.estimates[name]._added
            else:
                index=np.random.default_rng(39638970).integers(f.data.n,size=f.data.n)
                sample=f.data.subset(index)
                values=f.estimator._bootstrap_point_estimates(sample,None,f.config.estimands)
                assert k in values
            print(method,"ok",end=" ")
        except Exception as ex:
            print(method,type(ex).__name__,str(ex)[:95],end=" ")
    print(flush=True)
    if mode!="plain":
        return
    frame=f.to_frame()
    row=frame[frame.estimand==k].iloc[0]
    assert (row.ci_lower,row.ci_upper)==e.ci
    print("frame",list(frame.columns))
    print("summary",str(e.summary()).replace("\n"," ")[:450])
    row=_row("contrast",e,None)
    assert (row.interval.lower,row.interval.upper)==e.ci
    fig=forest(e)
    assert fig is not None
    original=ParameterEstimate._plugin_wald_test
    seen=[]
    def traced(self,null):
        test=original(self,null)
        if self.name==k:
            seen.append((self.interval_scale,test.pvalue))
        return test
    control=np.random.default_rng(39147).binomial(1,.2,f.n)
    with patch.object(ParameterEstimate,"_plugin_wald_test",traced):
        check=refute(f,estimand=k,tests=("negative_control_outcome",),negative_control_outcome=control,random_state=5)
    print("refuter",seen,check.tests[0].statistic,flush=True)
    assert any(scale=="skew_t" for scale,p in seen)
for form in ("targeted","one_step"):
    for mode in "plain stochastic strata cluster weight scaled missing estimated estimated_weights none constant continuous disjoint sample even ten cap empty bound".split():
        print(form,mode,end=" ",flush=True)
        try:
            draw(case(mode,form),mode)
        except Exception as ex:
            print("inspect",type(ex).__name__,str(ex)[:160],flush=True)
