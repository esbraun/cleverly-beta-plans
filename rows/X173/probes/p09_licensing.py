"""X173 p09: which fits the generated tests license at L2 (findings review 1 item 7).

UG refutation.md "Which fits take a generated outcome" promises a pass or fail at 400 draws on
one-treatment fits by TMLE, collaborative TMLE, DRTMLE and AdaptiveIPTW, on differences, means,
ratios, the natural course, regimes, policies, working-model coefficients, and incremental
estimates through plasmode. Running 400 draws per case is costly, so the probe uses
``EquivalenceBands(minimum_draws=10)`` (the X173-F1 path) at 10 draws as a licensing oracle:
the rung is L2 exactly when a registry row covers the fit (``refute.py`` 4745-4766), L1 when not.
The verdict itself is meaningless at 10 draws and is not read.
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
from _law import frame, study  # noqa: E402

ORACLE = cv.EquivalenceBands(minimum_draws=10)
from cleverly.methods import CrossFitting  # noqa: E402

NOCF = CrossFitting(enabled=False)
MODELS = cl.ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression())


def est(estimand, method=None, f=None, **kw):
    f = frame(600, 173_990_001) if f is None else f
    s = study(f)
    if method is None:
        return s.estimate(estimand, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
                          cross_fit=False, random_state=1, **kw)
    return s.estimate(estimand, method=method, random_state=1, **kw)


def binary_frame():
    return frame(600, 173_990_002, kind="binary")


def three_arm():
    f = frame(600, 173_990_003)
    f["A"] = np.random.default_rng(2).integers(0, 3, len(f))
    return est(cl.ATE(), f=f)


def ratio():
    f = binary_frame()
    return study(f).estimate(cl.RiskRatio(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                             cross_fit=False, random_state=1)


def msm():
    from cleverly.msm import MSM

    return est(cl.MSMProjection(MSM.linear(modifiers=("W1",))))


def incremental():
    from cleverly.interventions import Incremental

    return est(cl.IncrementalMean([Incremental(delta=1.5)]))


def policy():
    from cleverly.interventions import Shift

    return est(cl.ModifiedTreatmentPolicy([Shift(0.0, cap=None)]))


BIN_OUT = dict(simulated_outcome=cv.BernoulliAdjustmentOutcome())
CASES = [
    ("tmle-ate", lambda: est(cl.ATE()), "simulated_outcome", {}),
    ("tmle-ate-dummy", lambda: est(cl.ATE()), "dummy_outcome", {}),
    ("tmle-ate-plasmode", lambda: est(cl.ATE()), "plasmode", {}),
    ("ctmle-ate", lambda: est(cl.ATE(), cl.CollaborativeTMLEMethod(models=MODELS, cross_fitting=NOCF)), "simulated_outcome", {}),
    ("drtmle-ate", lambda: est(cl.ATE(), cl.DRTMLEMethod(models=MODELS, cross_fitting=NOCF)), "simulated_outcome", {}),
    ("aiptw-ate", lambda: est(cl.ATE(), cl.AdaptiveIPTWMethod(models=MODELS, cross_fitting=NOCF)), "simulated_outcome", {}),
    ("tmle-mean", lambda: est(cl.CounterfactualMean(1)), "simulated_outcome", {}),
    ("tmle-rr", ratio, "simulated_outcome", BIN_OUT),
    ("tmle-3arm", three_arm, "simulated_outcome", {"estimand": "ate[1.0 vs 0.0]"}),
    ("tmle-natural-course", lambda: est(cl.NaturalCourseMean()), "simulated_outcome", {}),
    ("tmle-regime", lambda: est(cl.RegimeMean((0, 1))), "simulated_outcome", {}),
    ("tmle-policy", policy, "simulated_outcome", {}),
    ("tmle-msm", msm, "simulated_outcome", {}),
    ("tmle-incremental-plasmode", incremental, "plasmode", {}),
    ("tmle-incremental-sim", incremental, "simulated_outcome", {}),
]


def main():
    out = HERE.parent / "results" / "p09_licensing.json"
    rows = []
    for cid, builder, test, kw in CASES:
        try:
            r = builder()
        except Exception as e:  # noqa: BLE001
            rows.append({"case": cid, "outcome": "fit-error", "detail": f"{type(e).__name__}: {e}"[:300]})
            print(rows[-1], flush=True)
            continue
        kw = dict(kw)
        keys = list(getattr(r, "estimates", {}) or {})
        if "estimand" not in kw and keys and "ate" not in keys:
            kw["estimand"] = keys[0]
        try:
            rep = cv.refute(r, tests=(test,), n_replicates=10, outcome_bands=ORACLE, random_state=3, **kw)
            t = rep.tests[0]
            row = {"case": cid, "test": test, "ran": True, "rung": t.rung, "licensed": t.rung == "L2",
                   "readings": [b.name for b in t.readings]}
        except Exception as e:  # noqa: BLE001
            row = {"case": cid, "test": test, "ran": False, "error": type(e).__name__, "message": str(e)[:400]}
        rows.append(row)
        print(row, flush=True)
    out.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
