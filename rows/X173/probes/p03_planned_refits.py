"""X173 p03: ``planned_refits`` against the refits and learner fits each generated test makes.

T10: planned_refits equals the refits made (major if off by more than 2x). The user's two
learners are subclasses that count every ``fit``; ``progress`` counts draws. Reassignment's
selection library is counted by the plan under ``preparation``; its own members are not the
user's classes, so the count compared is the user's learners' fits.
"""

import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from _law import fit, frame  # noqa: E402
from cleverly.validation import planned_refits  # noqa: E402

COUNT = {"n": 0}


class CLin(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)


class CLog(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)


def main():
    rows = []
    R = 20
    for cf in (False, True):
        for test in ("simulated_outcome", "dummy_outcome", "plasmode", "reassignment"):
            f = frame(1000, 173_900_001)
            kw = {"q_bounds": (-6.0, 7.0)} if cf else {}
            f["Y"] = f["Y"].clip(-6.0, 7.0)
            r = fit(f, cross_fit=cf, seed=5, outcome=CLin(), treatment=CLog(C=1e6, max_iter=2000), **kw)
            opts = {}
            if cf and test != "reassignment":
                import cleverly.validation as cv
                opts["simulated_outcome" if test != "dummy_outcome" else "dummy_outcome"] = (
                    cv.BoundedAdjustmentOutcome() if test != "dummy_outcome"
                    else cv.BoundedAdjustmentOutcome(effect=0.0, adjustment_scale=0.0))
            try:
                plan = planned_refits(r, tests=(test,), n_replicates=R, random_state=7, **opts)
            except Exception as e:  # noqa: BLE001
                rows.append({"cross_fit": cf, "test": test, "plan_error": f"{type(e).__name__}: {e}"[:300]})
                continue
            p = plan.tests[0]
            draws = {"n": 0}
            COUNT["n"] = 0
            try:
                rep = r.diagnostics.refute(tests=(test,), n_replicates=R, random_state=7,
                                           progress=lambda _: draws.__setitem__("n", draws["n"] + 1), **opts)
                err = None
                failed = rep[test].n_failed
            except Exception as e:  # noqa: BLE001
                err, failed = f"{type(e).__name__}: {e}"[:300], None
            rows.append({"cross_fit": cf, "test": test, "planned_refits": p.refits,
                         "planned_learner_fits": p.learner_fits, "planned_min_fits": p.min_fits,
                         "preparation": p.preparation, "bound": p.bound,
                         "progress_draws": draws["n"], "user_learner_fits": COUNT["n"],
                         "failed": failed, "error": err})
            print(rows[-1], flush=True)
    (HERE.parent / "results" / "p03_planned_refits.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
