"""R9: adjustment_support reads 'supported' only inside the measured envelope.

Measured envelope (exposure_ranking.py:80-100, 161-262): TMLE, ATE, binary outcome,
LogisticRegression for both nuisances, adjust_for_other_candidates, no id/weights/delta,
n >= 4000, 5 folds when cross-fitted, <= 12 rows, each row's own estimate supported.
Probe: reach 'supported', then move one lever at a time, including levers the key does not
read (learner hyperparameters), and print the label and the row-level support.
"""
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.exposure_ranking import rank_exposures

from _common import exposures_frame

warnings.filterwarnings("ignore")
f = exposures_frame(n=4000, m=3, seed=4, effects=[0.4, 0.0, 0.2])
f["Y"] = (f["Y"] > f["Y"].median()).astype(int)


def est(**kw):
    out = dict(outcome_learner=LogisticRegression(max_iter=2000),
               treatment_learner=LogisticRegression(max_iter=2000), random_state=1, n_folds=5)
    out.update(kw)
    return TMLE(**out)


def run(label, estimator, frame=f, **kw):
    try:
        r = rank_exposures(frame, outcome="Y", candidates=["X0", "X1", "X2"],
                           covariates=["W1", "W2"], estimator=estimator, keep_fits=False, **kw)
        s = r.adjustment_support
        rows = sorted({e.estimate.support.label for e in r})
        psi = np.round([e.estimate.psi for e in r], 3).tolist()
        print(f"| {label} | {s.label} | {rows} | {psi} | {s.reason[:110]} |")
    except Exception as exc:  # noqa: BLE001
        print(f"| {label} | {type(exc).__name__} | | | {str(exc)[:110]} |")


print("| variant | adjustment_support | row supports | psi | reason |")
print("| --- | --- | --- | --- | --- |")
run("default n_folds (10)", est(n_folds=10))
run("baseline cross-fitted, n_folds=5", est())
run("in sample", est(cross_fit=False))
run("outcome C=1e-4 (near-constant outcome model)", est(outcome_learner=LogisticRegression(C=1e-4, max_iter=2000)))
run("treatment C=1e-4", est(treatment_learner=LogisticRegression(C=1e-4, max_iter=2000)))
run("treatment fit_intercept=False", est(treatment_learner=LogisticRegression(fit_intercept=False, max_iter=2000)))
run("treatment class_weight=balanced", est(treatment_learner=LogisticRegression(class_weight="balanced", max_iter=2000)))
run("outcome penalty=None + treatment C=1e-4, in sample", est(cross_fit=False, outcome_learner=LogisticRegression(penalty=None, max_iter=2000), treatment_learner=LogisticRegression(C=1e-4, max_iter=2000)))
run("simultaneous=True", est(simultaneous=True))
run("learner_folds=2", est(learner_folds=2))
run("BH", est(), adjustment="bh")
run("n=3999", est(), frame=f.iloc[:3999])
