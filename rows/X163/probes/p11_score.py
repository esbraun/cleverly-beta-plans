"""X163 probe 11: the targeted fit solves P_n D = 0 (mean influence curve, in SE units), in sample and cross-fitted."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.datasets.longitudinal import RULE_LABEL, rule_arm_at_node_two
from cleverly.longitudinal import LTMLE, DynamicRegimen
frame, truth = make_longitudinal(n=3000, seed=8)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
rule = DynamicRegimen(RULE_LABEL, (1, lambda h: rule_arm_at_node_two(h["L2"])), rule_kind="known")
for nf in (1, 5):
    r = LTMLE({"always": 1, "never": 0, "rule": rule}, reference="never", n_folds=nf, random_state=0, **kw).fit(frame, **spec)
    for k, ic in r.influence_curves.items():
        print(f"n_folds={nf} {k:40s} mean IC / SE = {np.mean(ic)/r[k].std_error:.2e}   SE from IC = {np.std(ic)/np.sqrt(len(ic)):.5f} vs {r[k].std_error:.5f}")
