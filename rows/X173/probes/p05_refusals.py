"""X173 p05: refusals and draw-budget rules of the generated tests (C3, C4, T10).

Each case states what the docs promise (refused before any refit, or runs) and records what
happens. Sources: UG refutation.md 165-246, TR validation-methods.md 4061-4160 and 4597-4708,
refute() docstring.
"""

import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
import numpy as np  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

import cleverly as cl  # noqa: E402
import cleverly.validation as cv  # noqa: E402
from _law import fit, frame  # noqa: E402

REFITS = {"n": 0}


class CLin(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        REFITS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)


def gauss(**kw):
    return fit(frame(600, 173_920_001), seed=1, outcome=CLin(), **kw)


def binary(**kw):
    return fit(frame(600, 173_920_002, kind="binary"), kind="binary", seed=1, **kw)


def bounded_cf():
    f = frame(600, 173_920_003, bounded=True)
    return fit(f, cross_fit=True, q_bounds=(-5.0, 5.0), seed=1, outcome=CLin())


def weighted():
    f = frame(600, 173_920_004)
    f["wt"] = np.random.default_rng(1).uniform(0.5, 2.0, len(f))
    s = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"], weights="wt"))
    return s.estimate(cl.ATE(), outcome_learner=CLin(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)


def clustered():
    f = frame(600, 173_920_005)
    f["cl"] = np.arange(len(f)) // 6
    s = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"], cluster="cl"))
    return s.estimate(cl.ATE(), outcome_learner=CLin(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)


def three_arm():
    f = frame(600, 173_920_006)
    f["A"] = np.random.default_rng(2).integers(0, 3, len(f))
    s = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"]))
    return s.estimate(cl.ATE(), outcome_learner=CLin(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)


def gcomp():
    # Non-TMLE point method (adaptive IPTW) for the reassignment "TMLE fits only" refusal.
    f = frame(600, 173_920_007)
    s = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"]))
    return s.estimate(cl.ATE(), method=cl.AdaptiveIPTWMethod(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)


def missing_y():
    f = frame(600, 173_920_008)
    f.loc[f.index[:40], "Y"] = np.nan
    f["obs"] = f["Y"].notna()
    s = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"], missingness="obs"))
    return s.estimate(cl.ATE(), outcome_learner=CLin(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)


# (case id, fit builder, refute kwargs, promise: "refuse" | "run" | "L1")
CASES = [
    ("budget-9-sim", gauss, dict(tests=("simulated_outcome",), n_replicates=9), "refuse"),
    ("budget-9-dummy", gauss, dict(tests=("dummy_outcome",), n_replicates=9), "refuse"),
    ("budget-9-plasmode", gauss, dict(tests=("plasmode",), n_replicates=9), "refuse"),
    ("budget-9-reassign", gauss, dict(tests=("reassignment",), n_replicates=9), "refuse"),
    ("budget-10-sim", gauss, dict(tests=("simulated_outcome",), n_replicates=10), "L1"),
    ("budget-399-dummy", gauss, dict(tests=("dummy_outcome",), n_replicates=399), "L1"),
    ("bernoulli-on-gaussian", gauss, dict(tests=("simulated_outcome",), n_replicates=10,
                                          simulated_outcome=cv.BernoulliAdjustmentOutcome()), "refuse"),
    ("gaussian-on-binary", binary, dict(tests=("simulated_outcome",), n_replicates=10,
                                        simulated_outcome=cv.GaussianAdjustmentOutcome()), "refuse"),
    ("default-gaussian-on-binary", binary, dict(tests=("simulated_outcome",), n_replicates=10), "refuse"),
    ("default-dummy-on-binary", binary, dict(tests=("dummy_outcome",), n_replicates=10), "refuse"),
    ("bounded-without-qbounds", gauss, dict(tests=("simulated_outcome",), n_replicates=10,
                                            simulated_outcome=cv.BoundedAdjustmentOutcome()), "refuse"),
    ("gaussian-on-qbounds-fit", bounded_cf, dict(tests=("simulated_outcome",), n_replicates=10), "refuse"),
    ("identity-mean-outside-01", binary, dict(tests=("simulated_outcome",), n_replicates=10,
        simulated_outcome=cv.BernoulliAdjustmentOutcome(link="identity", intercept=0.7, effect=0.5)), "refuse"),
    ("dummy-bernoulli-nonzero-effect", binary, dict(tests=("dummy_outcome",), n_replicates=10,
        dummy_outcome=cv.BernoulliAdjustmentOutcome(effect=0.5, adjustment_scale=0.0)), "refuse"),
    ("dummy-bernoulli-nonzero-adjust", binary, dict(tests=("dummy_outcome",), n_replicates=10,
        dummy_outcome=cv.BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=1.0)), "refuse"),
    ("dummy-takes-gaussian-adjustment", gauss, dict(tests=("dummy_outcome",), n_replicates=10,
        dummy_outcome=cv.GaussianAdjustmentOutcome(effect=0.0)), "refuse"),
    ("plasmode-weighted", weighted, dict(tests=("plasmode",), n_replicates=10), "refuse"),
    ("reassign-weighted", weighted, dict(tests=("reassignment",), n_replicates=10), "refuse"),
    ("sim-weighted", weighted, dict(tests=("simulated_outcome",), n_replicates=10), "run"),
    ("reassign-clustered", clustered, dict(tests=("reassignment",), n_replicates=10), "refuse"),
    ("reassign-3arm", three_arm, dict(tests=("reassignment",), n_replicates=10, estimand="ate[1.0 vs 0.0]"), "refuse"),
    ("reassign-gcomp", gcomp, dict(tests=("reassignment",), n_replicates=10), "refuse"),
    ("reassign-missing-y", missing_y, dict(tests=("reassignment",), n_replicates=10), "refuse"),
    ("reassign-cate-binary", binary, dict(tests=("reassignment",), n_replicates=10,
                                          reassignment=cv.ReassignmentLaw(effect="cate")), "refuse"),
    ("reassign-effect-0.5", gauss, dict(tests=("reassignment",), n_replicates=10,
                                        reassignment=cv.ReassignmentLaw(effect=0.5)), "refuse"),
    ("reassign-folds-1", gauss, dict(tests=("reassignment",), n_replicates=10,
                                     reassignment=cv.ReassignmentLaw(folds=1)), "refuse"),
    ("reassign-subclass-bands", gauss, dict(tests=("reassignment",), n_replicates=10,
        outcome_bands=type("B", (cv.EquivalenceBands,), {})()), "refuse"),
    ("sim-missing-y", missing_y, dict(tests=("simulated_outcome",), n_replicates=10), "run"),
    ("plasmode-clustered", clustered, dict(tests=("plasmode",), n_replicates=10), "run"),
    ("sim-3arm", three_arm, dict(tests=("simulated_outcome",), n_replicates=10, estimand="ate[1.0 vs 0.0]"), "run"),
    ("sim-gcomp", gcomp, dict(tests=("simulated_outcome",), n_replicates=10), "run"),
]


def main():
    # Optional argument: resume from the saved file, rerunning only cases not yet recorded.
    out = HERE.parent / "results" / "p05_refusals.json"
    rows = json.loads(out.read_text()) if len(sys.argv) > 1 and sys.argv[1] == "resume" and out.exists() else []
    done = {row["case"] for row in rows}
    cache = {}
    for cid, builder, kw, promise in CASES:
        if cid in done:
            continue
        try:
            r = cache.setdefault(builder.__name__, builder())
        except Exception as e:  # noqa: BLE001
            rows.append({"case": cid, "promise": promise, "outcome": "fit-error", "detail": f"{type(e).__name__}: {e}"[:300]})
            print(rows[-1], flush=True)
            continue
        REFITS["n"] = 0
        try:
            rep = cv.refute(r, random_state=3, **kw)
            t = rep.tests[0]
            outcome = {"ran": True, "rung": t.rung, "passed": t.passed, "n_failed": t.n_failed,
                       "first_failure": str(t.failures[0])[:200] if t.failures else None}
        except Exception as e:  # noqa: BLE001
            outcome = {"ran": False, "error": type(e).__name__, "message": str(e)[:400],
                       "fits_before_refusal": REFITS["n"]}
        rows.append({"case": cid, "promise": promise, **outcome})
        print(rows[-1], flush=True)
        (HERE.parent / "results" / "p05_refusals.json").write_text(json.dumps(rows, indent=1, default=str))


if __name__ == "__main__":
    main()
