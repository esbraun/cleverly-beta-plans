"""C2/C7: seeded repeat, n_jobs agreement, global RNG and torch thread state untouched."""

from _common import REGIMENS, SMALL, fit_kwargs, simulate

import numpy as np
import torch

from cleverly.learners.torch import TDTransformer
from cleverly.longitudinal import LTMLE

frame = simulate(400, n_nodes=3, seed=1)
kw = fit_kwargs(3)


def fit(n_jobs=1, seed=7, rs=3, initial="network"):
    est = LTMLE(REGIMENS, n_folds=2, horizons=(3,), random_state=seed, n_jobs=n_jobs,
                joint_learner=TDTransformer(random_state=rs, **SMALL), joint_initial=initial)
    return est.fit(frame, **kw)


def numbers(res):
    s = res.summary() if callable(getattr(res, "summary", None)) else res
    return np.asarray(res.estimates if hasattr(res, "estimates") else s, dtype=float) \
        if False else res


torch.set_num_threads(3)
torch.manual_seed(123)
np.random.seed(5)
np_state = np.random.get_state()[1].copy()
torch_state = torch.random.get_rng_state().clone()
a = fit()
print("threads after fit", torch.get_num_threads(), "(set 3 before)")
print("numpy global untouched", bool((np.random.get_state()[1] == np_state).all()))
print("torch global untouched", bool(torch.equal(torch.random.get_rng_state(), torch_state)))
b = fit()
c = fit(n_jobs=2)
for name, other in (("repeat", b), ("n_jobs=2", c)):
    ea, eb = a.to_frame() if hasattr(a, "to_frame") else a.summary(), (
        other.to_frame() if hasattr(other, "to_frame") else other.summary())
    print(name, "frames equal:", ea.equals(eb))
# random_state=None on the learner, estimator seed fixed: does the estimator seed reach it?
d1 = fit(rs=None)
d2 = fit(rs=None)
f1 = d1.to_frame() if hasattr(d1, "to_frame") else d1.summary()
f2 = d2.to_frame() if hasattr(d2, "to_frame") else d2.summary()
print("unset learner seed, fixed estimator seed: repeat equal:", f1.equals(f2))
print(f1.head(4).to_string())
