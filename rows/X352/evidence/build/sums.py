"""Compare package routes to the plan's reference, reading each fitted input."""
from pathlib import Path
from unittest.mock import patch
import sys, warnings
import numpy as np
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ratio_hidden as reference
from cleverly.inference import _hidden as h
from tests.unit import test_policy_ratio_interval as t
from tests.unit.test_missingness_tilt_targeted import _fit,_tilt_targets,targeted_tilt_estimates
warnings.simplefilter('ignore')
hidden,observed=h.hidden_variance,h.observed_variance
def equal(label,a,b):
    np.testing.assert_allclose(a,b,atol=1e-13,rtol=1e-12)
    print(route,label,a)
def check(a,b,alpha,slopes=(1.,-1.)):
    T=hidden(a,b,alpha,slopes)
    if a.compatible(b) and a.response is None and b.response is None and not a.splits:
        equal('signed',T,reference.hidden(a,b,*slopes,alpha=alpha))
    return T
def check_natural(a,b,alpha,slopes):
    result=observed(a,b,alpha,slopes)
    node=a.population.nodes[0]
    ref=np.argmax(a.chances[0][0])
    y=a.population.outcome
    args=(node.taken,np.isfinite(y),y,ref,b.chances[0],node.bounded,node.raw,b.response,a.residuals[0],b.residuals[0],a.predictions[0],*slopes)
    if b.tilt is None:
        equal('A',result[0],reference.observed_mean(*args,w=a.population.weights,alpha=alpha))
    elif np.all(b.tilt==b.tilt[0]) and np.allclose(a.population.weights,1):
        equal('A,B',result,reference.tilt_check(*args,b.kappa,b.response,b.tilt[0],alpha=alpha)[:2])
    return result
with patch.object(h,'hidden_variance',check),patch.object(h,'observed_variance',check_natural):
    for route in ['stochastic','tilt','modified','fold']:
        t.test_point_policy_builders(route)
    for route in ['ratio','difference','incremental']:
        t.test_mediation_rare(route)
    for route in ['plain','weights','strata']:
        for missing in [False,True]:
            t.test_attributable_second_paths(route,missing)
    for route in ['G63.held.mtp','G49.in_sample']:
        if route.startswith('G63'):
            t.test_ratio_builders(route,'risk_regimen[up @ t=1]','risk_regimen[natural @ t=1]')
        else:
            t.test_ratio_builders(route,'cif_regimen[sep10, relapse @ t=2]','cif_regimen[a0, relapse @ t=2]')
    for route in [False,True]:
        f=_fit(estimands=('ey0','ey_obs','par','paf'),calibrate_propensity=route)
        for gamma in [-1.,0.,1.,2.]:
            targeted_tilt_estimates(f,f.repeats[0],list(_tilt_targets(f).values()),gamma,dict.fromkeys(f.data.arm_codes,1.))
print('matched')

