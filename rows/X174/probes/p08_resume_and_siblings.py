"""X174 p08: longitudinal plasmode stop-and-resume, and the panel tests p01-p07 did not run (tmle 4b50873d).

(a) refute(plasmode, n_replicates=10) on a panel LTMLE fit, stopped by the progress callback
    after 1, 5 and 9 draws, resumed from RefutationCheckpoint: the report equals the
    uninterrupted call's (to_frame and detail).
(b) subset, dummy_outcome and simulated_outcome on the same panel fit: each runs and reads.
"""
from __future__ import annotations

import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly.validation import GaussianAdjustmentOutcome, RefutationCheckpoint, refute

C = "ate_regimen[never vs always]"
COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])


class Stop(Exception):
    pass


def stopper(after):
    def cb(p):
        if p.completed >= after and p.resumed == 0:
            raise Stop
    return cb


def q(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f()


frame = make_longitudinal(n=800, seed=11)[0]
frame["Y"] = frame["Y"] + np.random.default_rng(1).normal(0.0, 0.5, len(frame))
res = q(lambda: LTMLE({"always": 1, "never": 0}, n_folds=1, random_state=3, simultaneous=False,
                      outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                      treatment_learner=LogisticRegression(max_iter=1000),
                      censoring_learner=LogisticRegression(max_iter=1000)).fit(frame, **COLS))
args = dict(estimand=C, tests=("plasmode",), n_replicates=10, random_state=4,
            simulated_outcome=GaussianAdjustmentOutcome(history_effect=1.0))
if __name__ == "__main__":
    full = q(lambda: refute(res, **args))
    ref_frame, ref_detail = full.to_frame(), full["plasmode"].detail
    for after in (1, 5, 9):
        with tempfile.TemporaryDirectory() as d:
            ck = RefutationCheckpoint(Path(d))
            try:
                q(lambda: refute(res, **args, checkpoint=ck, progress=stopper(after)))
                print(f"(a) after={after}: callback did not stop the call")
                continue
            except Stop:
                pass
            stored = len(list(Path(d).rglob("*.json")))
            again = q(lambda: refute(res, **args, checkpoint=ck))
            same = again.to_frame().equals(ref_frame) and again["plasmode"].detail == ref_detail
            print(f"(a) stop after {after} draws, {stored} json files stored, resume equals uninterrupted: {same}")
    for test, extra in (("subset", {}), ("dummy_outcome", {}), ("simulated_outcome", {})):
        try:
            r = q(lambda: refute(res, estimand=C, tests=(test,), n_replicates=10, random_state=4, **extra))[test]
            print(f"(b) {test}: passed={r.passed} values[:3]={np.round(r.values[:3], 4).tolist()} "
                  f"expectation={r.expectation!r} detail={r.detail[:160]!r}")
        except Exception as e:  # noqa: BLE001
            print(f"(b) {test}: {type(e).__name__}: {str(e)[:300]}")
