"""Run from anywhere with BASE on PYTHONPATH. Adapted from X385 fit.py."""
import warnings
from pathlib import Path
import sys

import cleverly
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.dummy import DummyClassifier, DummyRegressor

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "X385/evidence/ratios-pairs-repair"))
from search import X, Z, check, smallest

print(cleverly.__file__)
smallest()
seed = 430801733
i = np.arange(240)
s = np.minimum(i // 20, 4)
a = i % 2
rare = ((s < 2) == (a == 1)) & (s < 3)
b = np.where(rare, s == 1, i // 2 % 2)
b[1] = 1
prob = np.where(rare, np.where(s == 1, 0.95, 0.05), 0.5)
y = np.where(s == 4, (i - 80) < 8, ~rare & (b == 0) & (i // 4 % 5 == 0))
order = np.random.default_rng(seed).permutation(i)
data = pd.DataFrame(dict(S=s, A=a, B=b, Y=y.astype(int))).iloc[order].reset_index(drop=True)


def plan(name, paths):
    rules = np.array([list(p) for p in paths], int)
    return DynamicRegimen(name, (
        lambda h: rules[h["S"].astype(int), 0],
        lambda h: rules[h["S"].astype(int), 1],
    ), rule_kind="known")


with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    r = LTMLE(
        {"x": plan("x", X), "z": plan("z", Z)}, reference="z",
        n_folds=1, random_state=seed, outcome_learner=DummyClassifier(),
        pseudo_learner=DummyRegressor(), simultaneous=False,
    ).fit(data, treatment=["A", "B"], baseline=["S"], outcome="Y",
          treatment_probabilities=np.column_stack([np.full(len(i), .5), prob[order]]))
x, z = (r.estimates[f"ey_regimen[{k}]"] for k in ("x", "z"))
check(x._record, z._record)
e, = [v for k, v in r.estimates.items() if k.startswith("ate_")]
assert e._restored and np.isclose(e.psi, -.045454545)
print(e.name, e.psi, e.ci, getattr(e, "support", None))
print(sorted(set(str(w.message) for w in caught)))
