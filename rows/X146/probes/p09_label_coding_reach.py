"""X146 probe 09: does a non-0/1 treatment coding reach a SuperLearner? (X146-F2 reach, C2 invariance)

Fits the same ATE with the treatment coded {0,1}, {1,2} and {2,1} and records the targets every
SuperLearner.fit received. Expected: only {0, 1} targets, and the same estimate up to the
stratified inner folds of a flipped target.

Run: python -I p09_label_coding_reach.py
"""

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

import cleverly.learners.super_learner as slm
from cleverly import ATE, CausalStudy, PointTreatment, SuperLearner

warnings.simplefilter("ignore")
seen = []
_orig = slm.SuperLearner.fit


def spy(self, X, y, sample_weight=None, **kw):
    seen.append(tuple(np.unique(np.asarray(y)).tolist()))
    return _orig(self, X, y, sample_weight, **kw)


slm.SuperLearner.fit = spy
rng = np.random.default_rng(0)
n = 1500
w = rng.normal(size=n)
a = rng.binomial(1, 1 / (1 + np.exp(-w)))
y = rng.binomial(1, 1 / (1 + np.exp(-(w + a))))
lib = [("l", LogisticRegression()), ("t", DecisionTreeClassifier(max_depth=3, random_state=0))]
for coding in [(0, 1), (1, 2), (2, 1)]:
    f = pd.DataFrame({"W": w, "A": np.where(a == 1, coding[1], coding[0]), "Y": y})
    seen.clear()
    e = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W",))).identify(ATE(reference=coding[0]))
    r = e.estimate(outcome_learner=SuperLearner(library=lib, n_folds=3), treatment_learner=SuperLearner(library=lib, n_folds=3), n_folds=3, random_state=1)
    print(coding, r["ate"].psi, r.to_frame()["support"].iloc[0], sorted(set(seen)))
