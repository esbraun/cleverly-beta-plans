"""Same-machine A/B of repeats=1 fits: dump everything at one commit, compare with rtol=0.

Usage (from the cleverly-tmle root):
    .venv/bin/python /home/claude/cleverly-beta-plans/_x46/impl/ab.py dump OUT.pkl
    .venv/bin/python /home/claude/cleverly-beta-plans/_x46/impl/ab.py compare A.pkl B.pkl
"""

from __future__ import annotations

import pickle
import sys
import warnings
from typing import Any

import numpy as np


def _frame_payload(frame: Any) -> dict[str, list[Any]]:
    return {str(column): list(frame[column]) for column in frame.columns}


def _estimates(estimates: Any) -> dict[str, Any]:
    return {
        name: {
            "psi": e.psi,
            "variance": e.variance,
            "curve": np.asarray(e.influence_curve).copy(),
            "inference": e.inference,
            "reference_df": e.reference_df,
            "log_psi": e.log_psi,
            "scale": e.scale,
        }
        for name, e in estimates.items()
    }


def record(result: Any, warned: list[str]) -> dict[str, Any]:
    contrast = any(e.scale != "level" for e in result.estimates.values())
    out: dict[str, Any] = {
        "estimates": _estimates(result.estimates),
        "folds": np.asarray(result.folds.assignment).copy(),
        "fold_fingerprint": result.provenance.fold_fingerprint,
        "data_fingerprint": result.provenance.data_fingerprint,
        "warnings": warned,
        "describe": list(result.config.describe(contrast=contrast)),
        "bands": None
        if result.simultaneous is None
        else (result.simultaneous.critical_value, dict(result.simultaneous.bands)),
        "fits": {
            key: (fit.psi_scaled, np.asarray(fit.influence_curve_scaled).copy())
            for key, fit in result.fits.items()
        },
        "support": _frame_payload(result.diagnostics.support().to_frame()),
        "nuisance": _frame_payload(result.diagnostics.nuisance_models().to_frame()),
        "converged": result.converged,
    }
    if result.config.estimator == "tmle":
        out["scores"] = _frame_payload(result.diagnostics.score_equations().to_frame())
    names = list(result.estimates)
    levels = [n for n in names if result.estimates[n].scale == "level"]
    if len(levels) >= 2 and result.msm is None:
        d = result.contrast(lambda v: v[0] - v[1], levels[:2])
        out["contrast"] = (d.psi, d.variance)
        try:
            r = result.ratio(levels[0], levels[1])
            out["ratio"] = (r.psi, r.variance)
        except Exception as error:  # noqa: BLE001
            out["ratio"] = repr(error)
        out["covariance"] = result.covariance(levels[:2])
    if result.data.is_survival and result.msm is None:
        out["rmst"] = result.rmst("always", 3, versus="never").psi
    try:
        out["truncation"] = _frame_payload(
            result.diagnostics.truncation_curve(bounds=[0.05, 0.2])
        )
    except Exception as error:  # noqa: BLE001
        out["truncation"] = repr(error)
    return out


def builds() -> dict[str, Any]:
    from tests.studies import longitudinal_incremental_common as common
    from tests.studies import ltmle_crossfit_properties as ltmle_props
    sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/impl")
    import ab_support as support
    import tests.discrete_law_longitudinal_incremental as incremental

    out: dict[str, Any] = {}
    for name, (rows_of, build) in support.GOLDEN.items():
        for seed in (0, 7):
            out[f"{name}|{seed}"] = (lambda b=build, r=rows_of, s=seed: b(r(), random_state=s))
    for seed in (1, 2):
        out[f"study_ltmle|{seed}"] = lambda s=seed: ltmle_props.fit(
            ltmle_props.sample(ltmle_props.law.PROBS, 1500, s)
        )
        out[f"study_ipsi|{seed}"] = lambda s=seed: common.fit(
            incremental.sample(incremental.LAW_A, 1500, s),
            incremental.LAW_A,
            common.constant_plans(incremental.DELTAS),
            n_folds=5,
            reference=incremental.REFERENCE,
            simultaneous=True,
        )
    return out


def dump(path: str) -> None:
    import cleverly

    records: dict[str, Any] = {"__file__": cleverly.__file__}
    for name, build in builds().items():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = build()
        warned = [f"{w.category.__name__}: {w.message}" for w in caught]
        records[name] = record(result, warned)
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
            bad.append(path + " (len)")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            _equal(x, y, f"{path}[{i}]", bad)
        return
    if isinstance(a, float) and isinstance(b, float) and np.isnan(a) and np.isnan(b):
        return
    if a != b:
        bad.append(f"{path}: {a!r} != {b!r}")


def compare(left: str, right: str) -> int:
    with open(left, "rb") as handle:
        a = pickle.load(handle)
    with open(right, "rb") as handle:
        b = pickle.load(handle)
    print("left ", a.pop("__file__"))
    print("right", b.pop("__file__"))
    bad: list[str] = []
    _equal(a, b, "", bad)
    for line in bad[:50]:
        print("DIFF", line)
    print(f"{len(a)} fits compared at rtol=0; {len(bad)} differences")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        dump(sys.argv[2])
    else:
        sys.exit(compare(sys.argv[2], sys.argv[3]))
