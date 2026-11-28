import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import variable_importance
from cleverly.estimators import TMLE
from design_calc import laws
law = laws()["nulls_beside_signals"]; psi, _, _ = law.exact(); null = {k for k, v in zip(law.names, psi) if abs(v) < 1e-12}
fd = []
for r in range(30):
    f = law.sample(2000, np.random.default_rng([7, r]))
    est = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6, max_iter=2000), cross_fit=False, simultaneous=False, random_state=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = variable_importance(f, outcome="Y", candidates=[f"X{j+1}" for j in range(10)] + ["Z"], covariates=["W"], estimator=est, adjust_for_other_candidates=False, keep_fits=False)
    keys = [e.candidate if e.candidate != "Z" else ("Z:1" if "[1" in e.parameter else "Z:2") for e in res.entries]
    rej = [k for k, e in zip(keys, res.entries) if e.adjusted_pvalue <= 0.05]
    V = sum(k in null for k in rej); fd.append(V / max(1, len(rej)))
print("mutation FDR at q=0.05 over 30 reps:", np.mean(fd).round(3), "min", np.min(fd).round(3))
