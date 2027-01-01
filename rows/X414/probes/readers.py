from types import SimpleNamespace as S
from dataclasses import replace
import numpy as np
from cleverly.inference.influence import ParameterEstimate, median_estimates
from cleverly._support import Support
from cleverly.validation._interpretation import Resolution, cap_tilt
from cleverly.longitudinal.estimator import _fitted_replay_matches
from cleverly._assessment_cache import _cache_key
rng = np.random.default_rng(int.from_bytes(b"X414-metadata"))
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

import warnings
import pandas as pd
from cleverly.data.causal_data import CausalData
from cleverly.estimators import TMLE
from tests.conftest import linear_in_sample
for i in range(12):
    w = rng.normal(size=600)
    a = rng.binomial(1, 1/(1+np.exp(-.3*w)))
    y = rng.binomial(1, 1/(1+np.exp(-.4*w-.5*a)))
    data = CausalData.from_frame(pd.DataFrame(dict(W=w,A=a,Y=y)),outcome="Y",treatment="A")
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        e = TMLE(**linear_in_sample()).fit(data).single().ate
    print(i,repr(e),e.support.label,[cap_tilt(r,e.support,g).rung for g in (1.,.5)],
          [m.category.__name__ for m in log])

from cleverly._design_width import _WIDE_OPENING
from cleverly.inference._readings import design
from cleverly.interventions.learned import _split_support
import pickle
for p,n in [(3,33.99),(3,34),(4,34)]:
    msg = (f"{_WIDE_OPENING} {p} columns to {n} effective events, or non-events if fewer, "
           "in the treatment group with the fewest")
    print(p,n,[cap_tilt(r,Support("experimental",msg),g).rung for g in (1.,.5)])
print("split",_split_support([b,replace(b,support=s)]) is None)
for j in (8,19,20,39,40):
    x = np.zeros(200)
    z = ParameterEstimate("z",0.,x,0.,200,j,support=s,estimand_floor=40)
    z = pickle.loads(pickle.dumps(z))
    for ids in (np.arange(200)%j,(np.arange(200)%j)[::-1]):
        print(j,[len(design(z,ids,True,longitudinal=l).cautions) for l in (False,True)])
