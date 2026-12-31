"""Run one mutation at a time on live function bodies, always restoring the original."""
import inspect, textwrap, warnings, sys
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
from cleverly.inference import _hidden as h, influence as i, results as r
from cleverly.sensitivity import _tilt_targeting as tt, missingness as mm
from tests.unit import test_policy_ratio_interval as t
from tests.unit.test_correlated_contrast_interval import test_prediction_direction
warnings.simplefilter("ignore")
out=Path(__file__).with_suffix(".txt")
def mutate(fn,old,new,label,check):
    source=textwrap.dedent(inspect.getsource(fn))
    assert old in source,(label,old)
    ns={}
    exec("from __future__ import annotations\n"+source.replace(old,new),fn.__globals__,ns)
    original=fn.__code__
    fn.__code__=ns[fn.__name__].__code__
    result="SURVIVED"
    try:
        check()
    except AssertionError as ex:
        result="failed assertion"
    except Exception as ex:
        result="error "+type(ex).__name__+" "+str(ex)[:80]
    finally:
        fn.__code__=original
    print(label,result,flush=True)
    with out.open("a",newline="\n") as f: print(label,result,file=f)
out.write_text("")
def paths():
    for seed,value in [(0,3.5374291357068124),(1,38.70963599803236),(6,67.18105761275305),(9,13.456895727911233),(10,12.60635237384815)]:
        t.test_stopped_paths(seed,value)
def tilt():
    t.test_exact_change(2.,1.)
    t.test_exact_change(-2.,0.)
def formula():t.test_formula("rr",False)
def orders():
    t.test_orders()
    paths()
def predictions():
    test_prediction_direction(True)
    test_prediction_direction(False)
for check in (formula,t.test_disjoint,paths,t.test_skew_sign,t.test_orders,t.test_natural_credit,t.test_median_complete,tilt,t.test_tilt_by_gamma,t.test_complete_transform,predictions,t.test_shared,t.test_identical_and_flat,t.test_empty_shared,t.test_package_maps):
    if check!=t.test_package_maps: check()
t.test_package_maps(3)
mutate(r.ratio_contrast,"-slopes[1]","abs(slopes[1])","T1 positive second",formula)
mutate(r.policy_contrast,"or not one.shared(zero)","or False","T2 overlap dropped",t.test_disjoint)
mutate(r.policy_contrast,"not one.shared(zero)","one.shared(zero)","T2 overlap reversed",t.test_disjoint)
mutate(i.median_estimates,"[part._split_variance for part in parts]","[part.variance+np.median([x._added for x in parts]) for part in parts]","T5 separate medians",t.test_median_complete)
mutate(i.median_estimates,"if len(per_repeat) == 1:","if per_repeat:","T5 first split",t.test_median_complete)
mutate(r.median_derived,"mapped: list[ParameterEstimate] = []","return transform_estimate(median_estimates([{e.name:e} for e in results])[results[0].name],transform)","T5 transform last",lambda:t.test_package_maps(3))
mutate(h._groups,"if not np.array_equal(raw, bounded[use, level]):","if False:","T9 bounded only",orders)
mutate(h._groups,"_cuts(c[use],","_cuts(mass[use]/before[use,level],","T9 raw only",orders)
mutate(h._groups,"_cuts(c[use],","_cuts(mass[use],","T9 mass order",orders)
mutate(h._cuts,"return max(","return _reach(weight,mass,y,alpha)\n    return max(","T9 prediction omitted",predictions)
mutate(h._groups,"gaps = _gap(a, b)","gaps = slopes[0]*a+slopes[1]*b","T9 signed groups",paths)
mutate(h.hidden_variance,"and abs(sum(slopes))","and False and abs(sum(slopes))","T9 shared omitted",t.test_shared)
mutate(h._shared_views,"views = [levels]","views = [[]]","T9 level omitted",t.test_empty_shared)
mutate(h._shared_views,"if len(p.nodes) > 1 and f.any():","if False:","T9 follow-up omitted",paths)
mutate(h.hidden_variance,"parts[-1] += max(","parts[-1] += sum(","T9 add views",paths)
mutate(h._groups,"((1, one), (-1, zero))","((1,one),)","T9 one side",formula)
mutate(h._groups,"slopes[0] * a[:, level] + slopes[1] * b[:, level]","slopes[1]*a[:,level]+slopes[0]*b[:,level]","T9 swapped",formula)
mutate(i.ParameterEstimate._skew_reference,"float(self.acceleration)","-float(self.acceleration)","T9 sign",t.test_skew_sign)
mutate(h._groups,"slopes[0] if sign == 1 else slopes[1]","-slopes[1] if sign == 1 else -slopes[0]","T9 early slopes",paths)
mutate(h._shared_views,"(full > 0) & common","node.active & (full > 0) & common","T9 early events",paths)
mutate(h.hidden_variance,"parts = np.zeros","credit=np.ones_like(credit)\n    parts = np.zeros","T9 credit",paths)
mutate(h.hidden_variance,"np.sqrt(parts).sum() ** 2","parts.sum()","T9 node sum",paths)
mutate(r.policy_contrast,"elif one.identical(zero):","elif False:","T9 label",t.test_identical_and_flat)
mutate(h.observed_variance,"slopes[1] / pi[:, a]","slopes[1] * g[:,a]/node.bounded[:,a]","T12 bounded",t.test_natural_credit)
mutate(h.observed_variance,"right * natural.residuals","right * arm.residuals","T12 one residual",t.test_natural_credit)
mutate(h.observed_variance,"g = natural.chances[0]","g = node.raw","T12 joint chance",t.test_natural_credit)
mutate(h.observed_variance,"np.sum(amount**2)","np.sum(np.where(f,(left*arm.residuals[0])**2+(right*natural.residuals[0])**2,0.))","T12 separate squares",t.test_natural_credit)
mutate(h.observed_variance,"if natural.kappa is None","if True","T12 omit kappa",tilt)
mutate(tt.targeted_tilt_estimates,"tilt_slope(arm.outcome, pi, tilt)","tilt_slope(natural.outcome, pi, tilt)","T12 natural kappa",t.test_tilt_by_gamma)
mutate(tt.targeted_tilt_estimates,"y - arm.outcome[ix]","y - arm.outcome[ix]+(d-pi[ix])","T12 response credit",t.test_tilt_by_gamma)
mutate(tt.targeted_tilt_estimates,"return attributable(","return __import__('dataclasses').replace(estimate,_contrast=reported._contrast) if True else attributable(","T12 copied T",t.test_tilt_by_gamma)
mutate(r.median_covariance,"part._split_variance","part.variance","T13 curve only",t.test_median_complete)
mutate(h._reach,"v == 1, -gamma, gamma","v == 1, -gamma, 0.","T15 no mirror",tilt)
mutate(h.observed_variance,"max(small, large)","small","T15 slope alone",tilt)
mutate(mm._tilt_payload,"hide = tilted._withheld_tilt","hide = True","T15 all gammas",t.test_tilt_by_gamma)
t.test_attributable_scale_and_direction()
mutate(i.ParameterEstimate._skew_reference,"float(self.acceleration)","float(self.acceleration)*(-1 if self.name=='paf' else 1)","T12 kept acceleration",t.test_attributable_scale_and_direction)
