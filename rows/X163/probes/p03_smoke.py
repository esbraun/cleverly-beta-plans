"""X163 probe 03: Monte Carlo smoke on make_longitudinal (alarm rule of plan C2): 200 reps, n=2000.
Arms: in-sample and 5-fold cross-fit; regimens always, never and the known L2 rule. GLM learners."""
import sys, warnings, json, time
import numpy as np
from joblib import Parallel, delayed

def one(seed, n_folds):
    warnings.simplefilter("ignore")
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly.datasets import make_longitudinal
    from cleverly.datasets.longitudinal import RULE_LABEL, rule_arm_at_node_two
    from cleverly.longitudinal import LTMLE, DynamicRegimen
    frame, truth = make_longitudinal(n=2000, seed=seed)
    rule = DynamicRegimen(RULE_LABEL, (1, lambda h: rule_arm_at_node_two(h["L2"])), rule_kind="known")
    est = LTMLE({"always": 1, "never": 0, RULE_LABEL: rule}, reference="never", n_folds=n_folds, random_state=seed,
                outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
    r = est.fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    out = {}
    for k in r.keys():
        if k in truth:
            p = r[k]; lo, hi = p.ci
            out[k] = (p.psi - truth[k], p.std_error, lo <= truth[k] <= hi, p.support.label)
    return out

if __name__ == "__main__":
    reps = int(sys.argv[1]); n_folds = int(sys.argv[2])
    t = time.time()
    res = Parallel(n_jobs=4)(delayed(one)(s, n_folds) for s in range(reps))
    print("wall", round(time.time() - t, 1))
    for k in res[0]:
        b = np.array([r[k][0] for r in res]); se = np.array([r[k][1] for r in res]); cov = np.mean([r[k][2] for r in res])
        mcse = b.std(ddof=1) / np.sqrt(len(b))
        print(f"{k:60s} bias={b.mean():+.4f} (|bias|/MCSE={abs(b.mean())/mcse:.1f}) sd={b.std(ddof=1):.4f} meanSE={se.mean():.4f} ratio={se.mean()/b.std(ddof=1):.3f} cov={cov:.3f} label={res[0][k][3]}")
