"""Reviewer's same-machine A/B of repeats=1 fits whose learners consume random_state.

Usage: PYTHONPATH=<tree>/src:<tree> python ab_review.py dump OUT.pkl
       python ab_review.py compare A.pkl B.pkl
"""

from __future__ import annotations

import pickle
import sys
import warnings
from typing import Any

import numpy as np


def _frame(frame: Any) -> dict[str, list[Any]]:
    return {str(c): list(frame[c]) for c in frame.columns}


def _est(estimates: Any) -> dict[str, Any]:
    return {
        n: (e.psi, e.variance, np.asarray(e.influence_curve).copy(), e.inference, e.log_psi)
        for n, e in estimates.items()
    }


def record(result: Any, warned: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "estimates": _est(result.estimates),
        "folds": np.asarray(result.folds.assignment).copy(),
        "fp": result.provenance.fold_fingerprint,
        "warnings": warned,
        "summary": result.summary(),
        "frame": _frame(result.to_frame()),
        "bands": None
        if result.simultaneous is None
        else (result.simultaneous.critical_value, dict(result.simultaneous.bands)),
        "mech": {
            k: np.asarray(v).copy()
            for k, v in vars(result.mechanism).items()
            if isinstance(v, np.ndarray)
        },
        "support": _frame(result.diagnostics.support().to_frame()),
        "nuisance": _frame(result.diagnostics.nuisance_models().to_frame()),
        "validate": [(i.name, str(i.status), i.detail) for i in result.validate().items],
    }
    if result.config.estimator == "tmle":
        out["scores"] = _frame(result.diagnostics.score_equations().to_frame())
    levels = [n for n, e in result.estimates.items() if e.scale == "level"]
    if len(levels) >= 2:
        d = result.contrast(lambda v: v[0] - v[1], levels[:2])
        out["contrast"] = (d.psi, d.variance)
        out["cov"] = result.covariance(levels[:3])
        try:
            r = result.ratio(levels[0], levels[1])
            out["ratio"] = (r.psi, r.variance)
        except Exception as error:  # noqa: BLE001
            out["ratio"] = repr(error)
    try:
        out["trunc"] = _frame(result.diagnostics.truncation_curve(bounds=[0.05, 0.2]))
    except Exception as error:  # noqa: BLE001
        out["trunc"] = repr(error)
    return out


def builds() -> dict[str, Any]:
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.linear_model import LinearRegression, LogisticRegression

    import tests.discrete_law_longitudinal as law
    import tests.discrete_law_longitudinal_incremental as inc
    from cleverly.learners import SuperLearner
    from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen
    from tests.studies.longitudinal_incremental_common import Q_BOUNDS, constant_plans, regimens
    from tests.studies.ltmle_crossfit_properties import sample

    def cls() -> Any:
        return SuperLearner(
            [LogisticRegression(max_iter=500), RandomForestClassifier(n_estimators=15, max_depth=3, random_state=0)],
            task="classification",
            n_folds=2,
        )

    def reg() -> Any:
        return SuperLearner(
            [LinearRegression(), RandomForestRegressor(n_estimators=15, max_depth=3, random_state=0)],
            task="regression",
            n_folds=2,
        )

    regs = {
        "never": 0,
        "always": 1,
        "treat_if_l2": DynamicRegimen(
            "treat_if_l2", (0, lambda h: h["L2"]), rule_kind="known"
        ),
    }
    cols = {
        "outcome": "Y",
        "treatment": ["A1", "A2"],
        "baseline": ["W"],
        "time_varying": [[], ["L2"]],
        "censoring": ["C1", "C2"],
    }

    def learners() -> dict[str, Any]:
        return {
            "outcome_learner": cls(),
            "pseudo_learner": reg(),
            "treatment_learner": cls(),
            "censoring_learner": cls(),
        }

    out: dict[str, Any] = {}
    for seed in (3, 17):
        rows = sample(law.PROBS, 900, seed)
        out[f"ltmle|{seed}"] = lambda r=rows, s=seed: LTMLE(
            regs, reference="never", n_folds=3, learner_folds=2, g_bounds=(0.01, 1),
            random_state=s, **learners()
        ).fit(r, **cols)
        out[f"sdr|{seed}"] = lambda r=rows, s=seed: SDR(
            regs, reference="never", n_folds=3, learner_folds=2, g_bounds=(0.01, 1),
            random_state=s, **learners()
        ).fit(r, **cols)
        irows = inc.sample(inc.LAW_C, 900, seed)
        out[f"ipsi|{seed}"] = lambda r=irows, s=seed: IPSI(
            regimens(constant_plans(inc.DELTAS)),
            reference=inc.REFERENCE,
            n_folds=3,
            learner_folds=2,
            q_bounds=Q_BOUNDS,
            outcome_learner=reg(),
            treatment_learner=cls(),
            censoring_learner=cls(),
            random_state=s,
        ).fit(r, **inc.columns(inc.LAW_C))
    return out


def dump(path: str) -> None:
    import cleverly

    records: dict[str, Any] = {"__file__": cleverly.__file__}
    for name, build in builds().items():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = build()
            rec = record(result, [])
        rec["warnings"] = [f"{w.category.__name__}: {w.message}" for w in caught]
        records[name] = rec
        print("done", name, flush=True)
    with open(path, "wb") as handle:
        pickle.dump(records, handle)
    print(f"dumped {len(records) - 1} fits from {cleverly.__file__}")


def _equal(a: Any, b: Any, path: str, bad: list[str]) -> None:
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape != b_.shape or not np.array_equal(a_, b_, equal_nan=True):
            bad.append(path)
        return
    if isinstance(a, dict):
        if not isinstance(b, dict) or list(a) != list(b):
            bad.append(path + " (keys)")
            return
        for key in a:
            _equal(a[key], b[key], f"{path}/{key}", bad)
        return
    if isinstance(a, (list, tuple)):
        if not isinstance(b, (list, tuple)) or len(a) != len(b):
            bad.append(path + f" (len {len(a)} vs {len(b) if hasattr(b, '__len__') else '?'})")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            _equal(x, y, f"{path}[{i}]", bad)
        return
    if isinstance(a, float) and isinstance(b, float) and np.isnan(a) and np.isnan(b):
        return
    if a != b:
        bad.append(f"{path}: {a!r} != {b!r}")


def compare(left: str, right: str) -> int:
    with open(left, "rb") as h:
        a = pickle.load(h)
    with open(right, "rb") as h:
        b = pickle.load(h)
    print("left ", a.pop("__file__"))
    print("right", b.pop("__file__"))
    bad: list[str] = []
    _equal(a, b, "", bad)
    for line in bad[:60]:
        print("DIFF", line[:400])
    print(f"{len(a)} fits compared at rtol=0; {len(bad)} differences")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        dump(sys.argv[2])
    else:
        sys.exit(compare(sys.argv[2], sys.argv[3]))
