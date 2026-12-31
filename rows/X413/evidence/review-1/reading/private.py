from types import SimpleNamespace as S
from dataclasses import replace
import numpy as np
from cleverly.inference.influence import ParameterEstimate, median_estimates
from cleverly._support import Support
from cleverly.validation._interpretation import Resolution, cap_tilt
from cleverly.longitudinal.estimator import _fitted_replay_matches
from cleverly._assessment_cache import _cache_key
rng = np.random.default_rng(413)
r = Resolution("L2", True, "", S(scope=S(tilts=(-1.,1.))))
s = Support("supported","ok")
for obj, field in [(S(support=s),"support"),(S(_support=s),"support"),
                   (S(_support=s),"_support")]:
    print([cap_tilt(r,getattr(obj,field,None),g).rung for g in (1.,.5)])
tot = np.zeros(5,int)
for i in range(100):
    x = rng.normal(size=200)
    a = ParameterEstimate("a",x.mean(),x-x.mean(),x.var()/200,200,200,support=s)
    b = replace(a,support=replace(s,label="experimental"))
    def accepts(p):
        try:
            median_estimates([{"a":a},{"a":p}])
            return True
        except ValueError as e:
            assert "different support" in str(e)
            return False
    def rec(p):
        return S(estimates={"a":replace(a,components=(a,p))},
                 fits={},msm_fits={},n_repeats=1)
    def matches(p):
        return _fitted_replay_matches(rec(a),rec(a),rec(p))
    tot += [accepts(a),accepts(b),matches(a),matches(b),
            _cache_key("k",[a],{}) != _cache_key("k",[b],{})]
print(tot.tolist())
