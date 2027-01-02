import warnings
from tests.unit.test_policy_ratio_interval import _mar_data,_ix,_lr
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import loads,dumps
import numpy as np
warnings.simplefilter("ignore")
d=_mar_data()
d["Z"]=np.arange(len(d))%2
model=TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),
          intermediate_learner=_lr(),cross_fit=False,random_state=71,simultaneous=False,
          estimands=("ey0","ey1","ate","rr","or"))
fit=model.fit(d,outcome="Y",treatment="A",delta="R",intermediate="Z",covariates=["W"])
for level in (0.,1.):
    f=fit[level]
    restored=loads(dumps(f))
    replay,_=model.retarget(f.data,f.nuisance,estimands=f.config.estimands,intermediate_value=level)
    draw=model._bootstrap_point_estimates(f.data,level,f.config.estimands)
    for k,e in f.estimates.items():
        assert e._mar is not None
        np.testing.assert_allclose(replay[k]._mar.gross,e._mar.gross,atol=1e-11,rtol=1e-11)
        assert restored[k]._added==e._added
        assert np.isfinite(draw[k]).all()
    print(level,[(k,float(e._added)) for k,e in f.estimates.items()])
