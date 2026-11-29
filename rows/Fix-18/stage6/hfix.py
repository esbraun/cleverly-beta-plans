"""Rerun declared law H arms on pilot replicates with a logger that keeps `groups` visible."""
import contextlib, json, sys, time, warnings
import numpy as np
from cleverly.learners import SuperLearner
from tests.studies import mtp_ratio_second_order_run as run

@contextlib.contextmanager
def ensemble_log():
    log = []
    original = SuperLearner.fit
    def logged(self, X, y, sample_weight=None, *, groups=None):
        fitted = original(self, X, y, sample_weight, groups=groups)
        if len(np.unique(np.asarray(y))) == 2:
            failed = [str(v) for v in self.diagnostics_.failed]
            log.append({"width": int(np.asarray(X).shape[1]), "grouped": groups is not None,
                        "attempted": [str(v) for v in self.learner_names_] + failed, "failed": failed,
                        "names": [str(v) for v in self.learner_names_],
                        "weights": [float(v) for v in np.asarray(self.coef_, dtype=float)],
                        "cv_risk": [float(v) for v in np.asarray(self.cv_risk_, dtype=float)]})
        return fitted
    SuperLearner.fit = logged
    try:
        yield log
    finally:
        SuperLearner.fit = original
run.ensemble_log = ensemble_log
arm, n, rep, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
frame = run.frame_for("pilot", n, rep)
t = time.process_time()
row = run.record(arm, "pilot", rep, frame, run.fit(arm, frame))
row["cpu"] = time.process_time() - t
open(out, "a").write(json.dumps(row) + "\n")
