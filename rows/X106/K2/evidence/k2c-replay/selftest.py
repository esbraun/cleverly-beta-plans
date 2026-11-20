"""Self-tests of the replay harness (implementation review findings 1, 2 and 5).

1. A glmstar fallback inside the wrapped path returns the built-in path and does not recurse.
2. The judge's positive controls: constructed near ties in risk units and at the active-set
   boundary are counted as near ties; the same flips just outside delta are REVISE; a flip in the
   final step or path construction (no measured margin) is REVISE.

Run from the cleverly-tmle root with PYTHONPATH=. and threads at 1.
"""

from __future__ import annotations

import json
import runpy
import tempfile
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
replay = runpy.run_path(str(HERE / "replay.py"), run_name="replay_selftest")
judge = runpy.run_path(str(HERE / "judge.py"), run_name="judge_selftest")


def fallback_does_not_recurse() -> None:
    import pandas as pd
    from scipy.special import expit
    from sklearn.linear_model import LogisticRegression

    from cleverly.estimators import CTMLE
    from cleverly.learners import GLM, _glmstar

    replay["install"]()
    state = replay["_STATE"]
    state.update(arm="glmstar", paths=[], records=[])

    def fail(problem, penalties):  # type: ignore[no-untyped-def]
        raise _glmstar.GlmstarFallback("short_path")

    _glmstar.starts = fail
    rng = np.random.default_rng(1)
    w = rng.normal(size=(400, 3))
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3"])
    frame["A"] = rng.binomial(1, expit(w[:, 0]))
    frame["Y"] = rng.binomial(1, expit(0.3 * w[:, 0] + 0.4 * frame["A"]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        CTMLE(
            outcome_learner=GLM(family="binomial"),
            treatment_learner=LogisticRegression(),
            strategy="lasso",
            lambdas=[0.1, 0.01, 0.0],
            n_folds=2,
            random_state=0,
            estimands=("ate",),
        ).fit(frame, outcome="Y", treatment="A")
    assert state["paths"], "no path measured"
    assert all(p["fallbacks"] == 1 for p in state["paths"]), state["paths"][:2]
    assert all(p["prob_gap"] == 0.0 for p in state["paths"])
    print("fallback: ok,", len(state["paths"]), "paths fell back without recursion")


def _item(arm, records, paths, rows):  # type: ignore[no-untyped-def]
    return {
        "study": "s", "job": 0, "position": 0, "cell": "c", "replicate": 0, "arm": arm,
        "error": None, "records": records, "paths": paths, "rows": rows,
    }


def _selection(selected, risk, final=None, steps=(1, 1, 1)):  # type: ignore[no-untyped-def]
    return {
        "type": "CTMLESelection", "strategy": "lasso", "selected": selected, "final": final,
        "stopped_at": None, "cv_risk": risk, "train_risk": risk, "n_steps": list(steps),
        "path": [], "labels": [],
    }


def judge_controls() -> None:
    tol = {"delta_risk": 1e-8, "delta_active": 1e-9, "tolerance_estimate": 1e-9,
           "tolerance_std_error": 1e-11}
    row = [{"estimate": 0.1, "std_error": 0.01}]
    cases = {
        "risk_near_tie": (_selection(0, [0.5, 0.5 + 5e-9, 0.7]), _selection(1, [0.5, 0.5 + 5e-9, 0.7]),
                          [], "near_tie"),
        "risk_outside": (_selection(0, [0.5, 0.5 + 5e-7, 0.7]), _selection(1, [0.5, 0.5 + 5e-7, 0.7]),
                         [], "REVISE"),
        "active_near_tie": (_selection(0, [0.5, 0.6]), _selection(0, [0.5, 0.6]),
                            [{"flips": 1, "flip_margin": 5e-10, "min_margin": 5e-10}], "near_tie"),
        "active_outside": (_selection(0, [0.5, 0.6]), _selection(0, [0.5, 0.6]),
                           [{"flips": 1, "flip_margin": 5e-8, "min_margin": 5e-8}], "REVISE"),
        "final_step_flip": (_selection(0, [0.5, 0.5 + 5e-9], final=0),
                            _selection(0, [0.5, 0.5 + 5e-9], final=1), [], "REVISE"),
        "path_flip": (_selection(0, [0.5, 0.6], steps=(1, 1)), _selection(0, [0.5, 0.6], steps=(1, 2)),
                      [], "REVISE"),
        "agree": (_selection(0, [0.5, 0.6]), _selection(0, [0.5, 0.6]), [], "agree"),
        "record_missing": ({"error": "Traceback"}, {"error": "Traceback"}, [], "REVISE"),
    }
    for name, (a, b, paths, expected) in cases.items():
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            (d / "tolerances.json").write_text(json.dumps(tol))
            lines = [_item("builtin", [a], [], row), _item("glmstar", [b], paths, row)]
            (d / "replay.jsonl").write_text("\n".join(json.dumps(x) for x in lines))
            judge["replay"](d)
            verdict = json.loads((d / "replay-verdict.json").read_text())["verdicts"][0]
            assert verdict["outcome"] == expected, (name, verdict)
    print("judge controls: ok,", len(cases), "cases")


def multi_arm_record() -> None:
    """A three-arm C-TMLE fit yields a captured record, not an error (acceptance review 1)."""
    import pandas as pd
    from scipy.special import softmax
    from sklearn.linear_model import LogisticRegression

    from cleverly.estimators import CTMLE
    from cleverly.learners import GLM

    replay["install"]()
    state = replay["_STATE"]
    state.update(arm="builtin", paths=[], records=[])
    rng = np.random.default_rng(2)
    w = rng.normal(size=(600, 3))
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3"])
    prob = softmax(np.column_stack([np.zeros(600), 0.5 * w[:, 0], -0.5 * w[:, 1]]), axis=1)
    frame["A"] = [rng.choice(3, p=row) for row in prob]
    frame["Y"] = rng.binomial(1, 0.3 + 0.1 * (frame["A"] == 1))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        CTMLE(
            outcome_learner=GLM(family="binomial"),
            treatment_learner=LogisticRegression(max_iter=1000),
            strategy="lasso",
            n_folds=2,
            random_state=0,
        ).fit(frame, outcome="Y", treatment="A")
    assert state["records"], "no record captured"
    assert all("error" not in r for r in state["records"]), state["records"][0]
    print("multi-arm record: ok,", len(state["records"]), "records")


if __name__ == "__main__":
    judge_controls()
    multi_arm_record()
    fallback_does_not_recurse()
