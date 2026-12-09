"""C7: rank_exposures, rank_exposures_plan, targeting_curve and assess_score leave global
state alone: numpy's legacy RNG, random, warnings filters, sklearn config, pandas options,
logging levels, np.seterr, and the caller's frame and estimator objects."""
import copy
import logging
import random
import warnings

import numpy as np
import pandas as pd
import sklearn

from cleverly.exposure_ranking import rank_exposures, rank_exposures_plan

from _common import exposures_frame, tmle
from _tc import FIT, curve, effect_of, tc_frame


def snap():
    return dict(np_rng=np.random.get_state()[1][:5].tolist() + [np.random.get_state()[2]],
                py_rng=hash(random.getstate()), filters=len(warnings.filters),
                filters_head=str(warnings.filters[:2]), skl=sklearn.get_config(),
                pd_opt=pd.get_option("mode.copy_on_write"), seterr=np.geterr(),
                loggers={n: logging.getLogger(n).level for n in ("", "cleverly", "sklearn")})


np.random.seed(123); random.seed(5)
f = exposures_frame(n=600, m=3, seed=1); f0 = f.copy()
est = tmle(cross_fit=True); est0 = copy.deepcopy(est.get_params()) if hasattr(est, "get_params") else None
g = tc_frame(1000, 2); g0 = g.copy()
before = snap()
rank_exposures_plan(f, outcome="Y", candidates=["X0", "X1", "X2"], covariates=["W1", "W2"], estimator=est)
rank_exposures(f, outcome="Y", candidates=["X0", "X1", "X2"], covariates=["W1", "W2"], estimator=est)
curve(effect_of(g)); g["T"] = 1 + g.W1; g0["T"] = g["T"]
effect_of(g).assess_score("T", computed_from=["W1"], score_kind="external", **FIT)
after = snap()
for k in before:
    print(f"{k}: {'same' if before[k] == after[k] else f'CHANGED {before[k]} -> {after[k]}'}")
print("exposure frame unchanged:", f.equals(f0), "| curve frame unchanged:", g.equals(g0))
if est0 is not None:
    print("estimator params unchanged:", str(est.get_params()) == str(est0))
