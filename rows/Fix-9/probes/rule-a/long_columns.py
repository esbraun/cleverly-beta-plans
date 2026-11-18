"""Do rule (a) and the parent's both-sides observed range ever give different step columns on
the longitudinal pilot draws?  Every step evaluation of a cheap logistic fit (the columns do
not depend on the learner) is computed under both rules and compared.
usage: long_columns.py LABEL lane lanes out"""
import sys, warnings, json
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/rule-a")
warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly.longitudinal.sequential as sequential
from steps_rules import observed_range
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
label, lane, lanes, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
real = sequential._policy_steps
parent_build = observed_range(real)
diff = [0]
import os
DETAIL = bool(os.environ.get('DETAIL'))
effective = [0]
train_diff = [0]
def both(*args):
    a, p = real(*args), parent_build(*args)
    seen = {}
    def steps(dose, rows, fold, train):
        x, y = a(dose, rows, fold, train), p(dose, rows, fold, train)
        is_train = np.size(rows) == np.size(train) and np.array_equal(np.sort(np.asarray(rows)), np.sort(np.asarray(train)))
        if is_train:
            seen.setdefault(fold, []).append(x)
        if x.shape != y.shape or not np.array_equal(x, y):
            diff[0] += 1
            if is_train:
                train_diff[0] += 1
                effective[0] += 1
            else:
                stacked = np.vstack(seen.get(fold, [x[:0]]))
                cols = np.flatnonzero((x != y).any(axis=0))
                # a column constant on the fold's stacked training rows is dropped under both rules
                if stacked.shape[0] == 0 or any(np.ptp(stacked[:, c]) > 0 for c in cols):
                    effective[0] += 1
        return x
    return steps
sequential._policy_steps = both
est = fits.longitudinal_estimator("SDR" if "SDR" in label else "LTMLE")
est.treatment_learner = LogisticRegression(max_iter=200)
with open(out, "a") as fh:
    for r in range(lane, 400, lanes):
        diff[0] = 0; effective[0] = 0; train_diff[0] = 0
        frame = fits.draw_longitudinal(2_000, pilot.seed(label, r))
        try:
            est.fit(frame, **fits.LONGITUDINAL_COLUMNS)
        except Exception as error:  # a refusal is recorded, not hidden
            fh.write(json.dumps({"r": r, "error": repr(error)[:200]}) + "\n"); continue
        fh.write(json.dumps({"r": r, "differing_calls": diff[0], "train_diff": train_diff[0], "effective": effective[0]}) + "\n"); fh.flush()
