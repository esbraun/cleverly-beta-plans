"""Self-tests of the K2d replay harness and judge (plan rev 3.1, item 5, controls (a) to (f)).

    python selftest.py judge                          # (a) to (e) on constructed records, no cleverly
    OMP_NUM_THREADS=1 ... PYTHONPATH=<K2d>/src:<K2d> \
        python selftest.py harness --reference <baseline worktree> --keys DIR/project-baseline.json

``judge`` plants each control in a constructed pair of arms and checks the judge's class:
(a) a membership flip inside one fold path that leaves every record (and so the ``path`` union)
unchanged, inside and outside ``delta_active``; (b) an estimate change above tolerance, inside
tier two (explained) and outside it (REVISE); (c) one indicator flip of each kind: interval and
rejection (near tie by margin, REVISE outside it) and an exact-equality reading (option-patience
``covered``, and an integer column), REVISE; (d) a row-count mismatch, REVISE; (e) a
reference-only and a candidate-only refusal, REVISE, beside the same refusal on both arms.

``harness`` runs the real wrapper in the candidate arm: (e) a planted refusal on each solver alone
is recorded as a refusal mismatch and the study sees only the candidate's outcome; (f) the
candidate's ``_newton`` patched to zero its smallest nonzero coefficient (and to report its
residual as met, so the path keeps that solution instead of refusing) shows ``flips > 0`` on an
``L1Logistic`` call (``binary_learners``), a ``cv_penalty`` fold call (derivative, ``lambdas=None``),
a C-TMLE lasso path and a pair solve (derivative with a declared pair).
"""

from __future__ import annotations

import argparse
import json
import runpy
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
judge = runpy.run_path(str(HERE / "judge.py"), run_name="judge_selftest")

TOL = {
    "delta_active": 1e-9,
    "delta_risk": 1e-8,
    "delta_probability": 1e-9,
    "columns": {"estimate": 1e-9, "std_error": 1e-11, "tmle_estimate": 1e-9, "tmle_std_error": 1e-11,
                "ci_lower": 1e-12, "ci_upper": 1e-12},
    "candidate_blobs": {"src/cleverly/learners/_l1_logistic.py": "x"},
}


def _item(records: list[Any], rows: list[dict[str, Any]], paths: list[dict[str, Any]] | None = None,
          *, study: str = "canonical-ctmle-sequences", error: str | None = None) -> dict[str, Any]:
    paths = [] if paths is None else paths
    return {"study": study, "job": 0, "position": 0, "cell": "c", "replicate": 0, "error": error,
            "records": records, "rows": rows, "paths": paths, "calls": len(paths)}


def _selection(selected: int = 0, risk: tuple[float, ...] = (0.5, 0.6, 0.7)) -> dict[str, Any]:
    return {"type": "CTMLESelection", "strategy": "lasso", "selected": selected, "final": None,
            "stopped_at": None, "cv_risk": list(risk), "train_risk": list(risk), "n_steps": [1, 1, 1],
            "path": [["W1"], ["W2"], ["W3"]], "labels": ["a", "b", "c"]}


def _derivative(penalties: list[list[float]], risk: list[list[float]]) -> dict[str, Any]:
    return {"type": "CTMLEDerivativeFit", "strategy": "derivative", "source": "cv",
            "penalties": penalties, "cv_risk": risk}


def _path(**extra: Any) -> dict[str, Any]:
    entry = {"candidate_error": None, "reference_error": None, "refusal_mismatch": False, "prob_gap": 0.0,
             "grad_gap": 0.0, "flips": 0, "flip_margin": float("inf"), "min_margin": 0.1}
    entry.update(extra)
    return entry


ROW = {"estimand": "ate", "cell": "c", "estimate": 0.1, "std_error": 0.01, "truth": 0.1, "covered": True}


def _row(**extra: Any) -> dict[str, Any]:
    return {**ROW, **extra}


def _cases() -> dict[str, tuple[dict[str, Any], dict[str, Any], str, bool | None]]:
    sel, dv = _selection(), _derivative([[1e-3, 5e-4]], [[0.5, 0.5 + 5e-9, 0.7]])
    near_low = 0.1 - 1.959963984540054 * 0.01  # truth exactly at the baseline interval's edge
    far_low = 0.1 - 1.0 * 0.01
    reject = 1.959963984540054 * 0.01
    return {
        # name: (baseline, candidate, expected outcome, expected regenerate or None)
        "agree": (_item([sel], [_row()], [_path()]), _item([sel], [_row()], [_path()]), "agree", None),
        "a_fold_flip_inside": (_item([sel], [_row()], [_path()]),
                               _item([sel], [_row()], [_path(), _path(flips=1, flip_margin=5e-10)]),
                               "near_tie", False),
        "a_fold_flip_outside": (_item([sel], [_row()], [_path()]),
                                _item([sel], [_row()], [_path(), _path(flips=1, flip_margin=5e-8)]),
                                "REVISE", None),
        "b_estimate_tier_two": (_item([sel], [_row()]), _item([sel], [_row(estimate=0.1 + 5e-9)]),
                                "explained", None),
        "b_estimate_outside": (_item([sel], [_row()]), _item([sel], [_row(estimate=0.1 + 1e-7)]),
                               "REVISE", None),
        "b_estimate_tier_two_but_prob_gap": (_item([sel], [_row()]),
                                             _item([sel], [_row(estimate=0.1 + 5e-9)], [_path(prob_gap=1e-6)]),
                                             "REVISE", None),
        "c_interval_near": (_item([sel], [_row(truth=near_low + 1e-10)]),
                            _item([sel], [_row(truth=near_low + 1e-10, covered=False)]), "near_tie", True),
        "c_interval_far": (_item([sel], [_row(truth=far_low)]), _item([sel], [_row(truth=far_low, covered=False)]),
                           "REVISE", None),
        "c_rejection_near": (_item([sel], [_row(estimate=reject + 1e-11, rejected=True)]),
                             _item([sel], [_row(estimate=reject + 1e-11, rejected=False)]), "near_tie", True),
        "c_rejection_far": (_item([sel], [_row(estimate=0.05, rejected=True)]),
                            _item([sel], [_row(estimate=0.05, rejected=False)]), "REVISE", None),
        "c_exact_option_patience": (_item([sel], [_row()], study="option-patience"),
                                    _item([sel], [_row(covered=False)], study="option-patience"), "REVISE", None),
        "c_exact_integer_column": (_item([sel], [_row(n_selected=3)]), _item([sel], [_row(n_selected=4)]),
                                   "REVISE", None),
        "d_row_count": (_item([sel], [_row()]), _item([sel], [_row(), _row()]), "REVISE", None),
        "e_reference_only_refusal": (_item([sel], [_row()], [_path()]),
                                     _item([sel], [_row()], [_path(reference_error="L1ConvergenceError",
                                                                   refusal_mismatch=True)]), "REVISE", None),
        "e_candidate_only_refusal": (_item([sel], [_row()], [_path()]),
                                     _item([sel], [_row()], [_path(candidate_error="L1ConvergenceError",
                                                                   refusal_mismatch=True)]), "REVISE", None),
        "e_same_refusal": (_item([], [], error="DataError: x"), _item([], [], error="DataError: x"),
                           "same_refusal", None),
        "e_one_arm_refusal": (_item([sel], [_row()]), _item([], [], error="DataError: x"), "REVISE", None),
        "unmeasured_call": (_item([sel], [_row()], [_path()]),
                            {**_item([sel], [_row()], [_path()]), "calls": 2}, "REVISE", None),
        "selection_risk_near_tie": (_item([_selection(0, (0.5, 0.5 + 5e-9, 0.7))], [_row()]),
                                    _item([_selection(1, (0.5, 0.5 + 5e-9, 0.7))], [_row(estimate=0.1 + 1e-4)]),
                                    "near_tie", True),
        "selection_risk_outside": (_item([_selection(0, (0.5, 0.5 + 5e-7, 0.7))], [_row()]),
                                   _item([_selection(1, (0.5, 0.5 + 5e-7, 0.7))], [_row()]), "REVISE", None),
        # Implementation review finding 1: a one-sided NaN, None or missing value is REVISE.
        "tier_two_estimate_nan": (_item([sel], [_row()]), _item([sel], [_row(estimate=float("nan"))]),
                                  "REVISE", None),
        "tier_two_estimate_none": (_item([sel], [_row()]), _item([sel], [_row(estimate=None)]), "REVISE", None),
        "tier_two_se_nan": (_item([sel], [_row()]), _item([sel], [_row(std_error=float("nan"))]), "REVISE", None),
        "tier_two_estimate_missing": (_item([sel], [_row()]),
                                      _item([sel], [{k: v for k, v in _row().items() if k != "estimate"}]),
                                      "REVISE", None),
        "tier_two_ci_inside": (_item([sel], [_row(ci_lower=0.08, ci_upper=0.12)]),
                               _item([sel], [_row(ci_lower=0.08 + 2e-8, ci_upper=0.12)]), "explained", None),
        # Finding 2: the same error text with a one-sided refusal or an unmeasured call is REVISE.
        "same_error_with_mismatch": (_item([], [], error="DataError: x"),
                                     _item([], [], [_path(candidate_error="L1ConvergenceError",
                                                          refusal_mismatch=True)], error="DataError: x"),
                                     "REVISE", None),
        "same_error_unmeasured": (_item([], [], error="DataError: x"),
                                  {**_item([], [], error="DataError: x"), "calls": 1}, "REVISE", None),
        # Finding 3: an interval flip is judged on the row's own bounds when it has them.
        "c_interval_bounds_near": (_item([sel], [_row(truth=0.08 + 1e-13, ci_lower=0.08, ci_upper=0.12)]),
                                   _item([sel], [_row(truth=0.08 + 1e-13, ci_lower=0.08, ci_upper=0.12,
                                                      covered=False)]), "near_tie", True),
        "c_interval_bounds_far": (_item([sel], [_row(truth=0.0804, ci_lower=0.08, ci_upper=0.12)]),
                                  _item([sel], [_row(truth=0.0804, ci_lower=0.08, ci_upper=0.12, covered=False)]),
                                  "REVISE", None),
        # Finding 5: a solve the wrapper did not see is an unmeasured call.
        "extra_candidate_column": (_item([sel], [_row()]), _item([sel], [_row(extra=1)]), "REVISE", None),
        "inference_estimate_log_scale": (_item([sel], [_row(inference_estimate=0.1, inference_scale="log")]),
                                         _item([sel], [_row(inference_estimate=0.1 + 1e-9, inference_scale="log")]),
                                         "REVISE", None),
        "bypassed_solve": (_item([sel], [_row()]), {**_item([sel], [_row()]), "bypassed": 1}, "REVISE", None),
        "derivative_pair_near_tie": (_item([dv], [_row()]),
                                     _item([_derivative([[1e-3, 2e-4]], [[0.5, 0.5 + 5e-9, 0.7]])], [_row()]),
                                     "near_tie", True),
    }


def judge_controls() -> None:
    failures = []
    for name, (a, b, expected, regenerate) in _cases().items():
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            (d / "tolerances.json").write_text(json.dumps(TOL))
            (d / "replay-candidate-environment.json").write_text(json.dumps({"blobs": TOL["candidate_blobs"]}))
            (d / "replay-baseline.jsonl").write_text(json.dumps(a) + "\n")
            (d / "replay-candidate.jsonl").write_text(json.dumps(b) + "\n")
            judge["replay"](d)
            verdict = json.loads((d / "replay-verdict.json").read_text())["verdicts"][0]
            if verdict["outcome"] != expected or (regenerate is not None and verdict.get("regenerate") != regenerate):
                failures.append((name, expected, regenerate, verdict))
    if failures:
        raise SystemExit("judge controls failed:\n" + "\n".join(map(str, failures)))
    print("judge controls: ok,", len(_cases()), "cases")
    # The blob guard: a replay whose candidate blobs differ from the tolerances' is refused.
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        (d / "tolerances.json").write_text(json.dumps(TOL))
        (d / "replay-candidate-environment.json").write_text(json.dumps({"blobs": {"other": "y"}}))
        try:
            judge["replay"](d)
        except SystemExit as stop:
            assert "differ" in str(stop), stop
        else:
            raise SystemExit("the blob guard did not fire")
    print("blob guard: ok")


def tolerances_controls() -> None:
    """Finding 4: a key with a flip adds nothing to any delta, and every column is capped."""
    sel = _selection()

    def run(pairs: list[tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            for i, (a, b) in enumerate(pairs):
                a["position"] = b["position"] = i
            (d / "pilot-baseline.jsonl").write_text("\n".join(json.dumps(a) for a, _ in pairs) + "\n")
            (d / "pilot-candidate.jsonl").write_text("\n".join(json.dumps(b) for _, b in pairs) + "\n")
            (d / "pilot-candidate-environment.json").write_text(json.dumps({"blobs": {}}))
            try:
                judge["tolerances"](d)
            except SystemExit as stop:
                return {"stopped": str(stop)}
            return json.loads((d / "tolerances.json").read_text())

    clean = (_item([sel], [_row()], [_path(grad_gap=1e-14)]), _item([sel], [_row()], [_path(grad_gap=1e-14)]))
    flipped = (_item([sel], [_row()], [_path()]),
               _item([sel], [_row(estimate=0.2)], [_path(flips=1, flip_margin=1e-3, grad_gap=1e-3, prob_gap=1e-3)]))
    out = run([clean, flipped])
    assert out["delta_active"] == 1e-12 and out["delta_probability"] == 1e-12, out
    assert out["columns"]["estimate"] == 1e-12 and out["keys_with_a_flip_or_mismatch"] == 1, out
    wide = (_item([sel], [_row(ci_lower=0.08)]), _item([sel], [_row(ci_lower=0.08 + 1e-8)]))
    out = run([clean, wide])
    assert "ci_lower" in out.get("stopped", ""), out
    print("tolerance controls: ok (a flipped key adds nothing; an uncapped column stops the judge)")


# ------------------------------------------------------------------------------ harness


def _harness(reference: str) -> dict[str, Any]:
    import os

    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(name, "1")
    sys.argv = [sys.argv[0]]
    module = runpy.run_path(str(HERE / "replay.py"), run_name="replay_selftest")
    module["_STATE"]["arm"] = "candidate"
    module["_ARGS"]["reference"] = reference
    module["install"]()
    return module


def harness_refusals(reference: str) -> None:
    import numpy as np

    from cleverly.learners import _l1_logistic as l1

    h = _harness(reference)
    state, ref = h["_STATE"], h["_reference"]()
    rng = np.random.default_rng(5)
    x = rng.normal(size=(300, 3))
    y = rng.binomial(1, 0.4, size=300)
    grid = [0.05, 0.01]

    class Planted(Exception):
        pass

    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise Planted("planted refusal")

    # Both solve: no mismatch, and the call is measured (the first project run recorded every
    # call as a mismatch until this case was added).
    state.update(paths=[], calls=0, depth=0)
    l1.penalty_path(x, y, None, grid)
    entry = state["paths"][-1]
    assert entry["refusal_mismatch"] is False and "prob_gap" in entry and state["calls"] == 1, entry
    # Reference-only refusal: the study sees the candidate's path.
    saved = ref.penalty_path
    ref.penalty_path = refuse
    try:
        state.update(paths=[], calls=0, depth=0)
        fits = l1.penalty_path(x, y, None, grid)
        assert len(fits) == 2 and state["paths"][-1]["refusal_mismatch"], state["paths"]
        assert state["paths"][-1]["reference_error"] == "Planted"
    finally:
        ref.penalty_path = saved
    # Candidate-only refusal: the study sees the candidate's refusal.
    candidate = l1

    saved_newton = candidate._newton
    candidate._newton = refuse
    try:
        state.update(paths=[], calls=0, depth=0)
        try:
            candidate.penalty_path(x, y, None, grid)
        except Planted:
            pass
        else:
            raise SystemExit("the candidate's refusal did not reach the caller")
        entry = state["paths"][-1]
        assert entry["refusal_mismatch"] and entry["candidate_error"] == "Planted", entry
        assert entry["reference_error"] is None, entry
    finally:
        candidate._newton = saved_newton
    print("harness refusals: ok (reference-only and candidate-only recorded; the caller sees the candidate)")


def _choose(keys_file: Path) -> list[tuple[str, int, int]]:
    data = json.loads(keys_file.read_text())
    cells = [c for c in data["cells"] if c["paths"] and not c["error"]]

    def first(study: str, *parts: str, avoid: tuple[str, ...] = ()) -> tuple[str, int, int]:
        for c in cells:
            if c["study"] == study and all(p in c["cell"] for p in parts) and not any(a in c["cell"] for a in avoid):
                return (c["study"], c["job"], c["first"])
        raise SystemExit(f"no path-reading cell for {study} {parts}")

    return [
        first("canonical-ctmle-sequences", "binary_learners"),
        first("canonical-ctmle-sequences", "lasso"),
        first("ctmle-derivative", "binary_declared_pair"),
        first("ctmle-derivative", "in_sample"),
    ]


#: The four kinds of call (f) must see flip: L1Logistic.fit, a cv_penalty fold path, a C-TMLE
#: lasso path (ctmle.py:4853) and a pair solve (ctmle.py:3625).
CALLERS = ("_l1_logistic.py:fit", "_l1_logistic.py:cv_penalty", "ctmle.py:_lasso_propensities",
           "ctmle.py:_derivative_nuisances")


def harness_mutation(reference: str, keys_file: Path) -> None:
    """(f): the patched candidate shows flips on each kind of call."""
    import numpy as np

    import cleverly.learners._l1_logistic as candidate

    h = _harness(reference)
    h["_load_jobs"]()
    newton = candidate._newton

    def zero_smallest(problem: Any, point: Any, penalty: float, previous: Any) -> Any:
        out = newton(problem, point, penalty, previous)
        coef = np.array(out.coef, copy=True)
        nonzero = np.flatnonzero(coef)
        if nonzero.size:
            flat = coef.ravel()
            flat[nonzero[np.argmin(np.abs(flat[nonzero]))]] = 0.0
            mutated = candidate._Point(problem, out.intercept, coef).finish()
            # Report the residual as met, so the path keeps the mutated solution rather than
            # refusing; the in-call measurement must then see the membership flip.
            mutated.residual = lambda penalty: 0.0  # type: ignore[method-assign]
            return mutated
        return out

    candidate._newton = zero_smallest
    callers: dict[str, list[int]] = {}
    errors = {}
    try:
        for key in _choose(keys_file):
            item = h["_fit_task"](key)
            errors[str(key)] = item["error"]
            for p in item["paths"]:
                callers.setdefault(p.get("caller", "?"), []).append(int(p.get("flips", 0) > 0))
    finally:
        candidate._newton = newton
    summary = {c: {"calls": len(v), "flipped": sum(v)} for c, v in sorted(callers.items())}
    print(json.dumps({"callers": summary, "errors": errors}, indent=1))
    missing = [c for c in CALLERS if not summary.get(c, {}).get("flipped")]
    if missing:
        raise SystemExit(f"(f) the mutation was not seen on: {missing}")
    print("harness mutation: ok")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=("judge", "harness"))
    parser.add_argument("--reference")
    parser.add_argument("--keys", type=Path)
    arguments = parser.parse_args()
    if arguments.part == "judge":
        judge_controls()
        tolerances_controls()
    else:
        harness_refusals(arguments.reference)
        harness_mutation(arguments.reference, arguments.keys)
