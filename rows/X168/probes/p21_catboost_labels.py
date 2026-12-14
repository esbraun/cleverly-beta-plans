"""X168 probe 21: CatBoost (no family marker, reads adaptive) on the survival routes: support labels
under B2 (in-sample adaptive fits) and warning counts on a reference-shaped workload.

n 5,000, 8 intervals, 20 extra normal covariates, CatBoost (iterations 100, depth 4, 4 threads).
Configurations: iterated mean and hazard one step, each cross-fitted (default) and in sample.
Prints per configuration the labels, the summary's label words, and every warning (category,
first 160 characters, count). Usage: p21_catboost_labels.py
"""
import collections, time, warnings

import numpy as np
from catboost import CatBoostClassifier, CatBoostRegressor

from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival

n, T, P = 5000, 8, 20
frame, _ = make_point_survival(n=n, seed=21, n_times=T)
rng = np.random.default_rng(21)
for k in range(P):
    frame[f"X{k}"] = rng.normal(size=n)
design = TimeToEvent(time="time", event="event", treatment="A",
                     baseline=("W1", "W2", *[f"X{k}" for k in range(P)]), grid=tuple(range(1, T + 1)))
cb = dict(iterations=100, depth=4, thread_count=4, random_seed=0, verbose=0, allow_writing_files=False)
C, R = CatBoostClassifier(**cb), CatBoostRegressor(**cb)
estimand = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4, 8))
for model in ("iterated_mean", "hazard"):
    for cross_fit in (True, False):
        kw = dict(treatment_learner=C, censoring_learner=C, cross_fit=cross_fit, random_state=0)
        if model == "hazard":
            kw.update(outcome_learner=C, survival_model="hazard", targeting="one_step")
        else:
            kw.update(outcome_learner=C, pseudo_learner=R)
        t0 = time.time()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = CausalStudy(frame, design=design).estimate(estimand, **kw)
            text = str(result.summary())
        counts = collections.Counter((w.category.__name__, str(w.message)[:160]) for w in caught)
        labels = {k: e.support.label for k, e in result.estimates.items()}
        print(f"\n== {model} cross_fit={cross_fit} ({time.time() - t0:.0f} s)")
        print("labels:", sorted(set(labels.values())), "estimates", len(labels))
        print("summary mentions:", [w for w in ("supported", "experimental", "adaptive", "in-sample", "in sample") if w in text])
        for (cat, msg), c in counts.most_common():
            print(f"  {c} x {cat}: {msg}")
