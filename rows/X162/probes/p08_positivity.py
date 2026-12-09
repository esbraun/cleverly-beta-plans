"""X162 p08: severe near-positivity on point TMLE and on a mediation fit (findings review 1).

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p08_positivity.py``.
"""
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, InterventionalMediation, MediatedTreatment, PointTreatment

rng = np.random.default_rng(7)
n = 2000
w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = rng.binomial(1, expit(-1 + 4 * w1))
z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2))
f = pd.DataFrame(dict(W1=w1, W2=w2, A=a, Z=z, M=m, Y=y))
for tag, fit in (
    ("point", lambda: CausalStudy(f, design=PointTreatment(
        outcome="Y", treatment="A", adjustment=("W1", "W2"))).estimate(
        ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        random_state=0)),
    ("mediation", lambda: CausalStudy(f, design=MediatedTreatment(
        outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"),
        intermediate_confounder="Z")).estimate(
        InterventionalMediation(), outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(), intermediate_learner=LogisticRegression(),
        pseudo_learner=LinearRegression(), random_state=0)),
):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        r = fit()
    labels = sorted({e.support.label for e in r.values()})
    print(tag, [f"{w.category.__name__}: {str(w.message)[:110]}" for w in seen], labels)
    if tag == "mediation":
        print(r.diagnostics.support().to_frame().to_string())
        print("summary notes:", [n.text[:100] for n in r.summary().notes])
