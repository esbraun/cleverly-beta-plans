"""X173 p07: declaration API — repr, equality, pickle, frozen, field validation (P21, P22).

Usage: python -I p07_api.py -> results/p07_api.json
"""

import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/cleverly-tmle")
OUT = Path(__file__).resolve().parent.parent / "results" / "p07_api.json"

import cleverly.validation as cv  # noqa: E402

CLASSES = ["GaussianIndependentOutcome", "GaussianAdjustmentOutcome", "BernoulliAdjustmentOutcome",
           "BoundedAdjustmentOutcome", "LogisticHazardOutcome", "MultinomialHazardOutcome",
           "EquivalenceBands", "ReassignmentLaw", "PropensitySelection", "FrozenReassignment",
           "BandReading"]
BAD = {
    "BernoulliAdjustmentOutcome": [{"link": "probit"}, {"effect": float("nan")}, {"intercept": float("inf")},
                                   {"adjustment_scale": -1.0}],
    "BoundedAdjustmentOutcome": [{"precision": 0.0}, {"precision": float("inf")}, {"link": "log"},
                                 {"effect": float("nan")}],
    "GaussianAdjustmentOutcome": [{"effect": float("nan")}, {"adjustment_scale": float("inf")}],
    "GaussianIndependentOutcome": [],
    "LogisticHazardOutcome": [{"effect": float("nan")}],
}


def main():
    rows = []
    for name in CLASSES:
        row = {"class": name, "exported": hasattr(cv, name)}
        cls = getattr(cv, name, None)
        if cls is None:
            rows.append(row)
            continue
        row["doc_first_line"] = (cls.__doc__ or "").strip().splitlines()[0] if cls.__doc__ else None
        try:
            obj = cls()
            row["default_repr"] = repr(obj)[:200]
            row["eq_self_copy"] = pickle.loads(pickle.dumps(obj)) == obj
            try:
                setattr(obj, next(iter(obj.__dataclass_fields__)), 1)
                row["frozen"] = False
            except Exception as e:  # noqa: BLE001
                row["frozen"] = type(e).__name__
            row["hashable"] = bool(hash(obj)) or True
        except Exception as e:  # noqa: BLE001
            row["default_error"] = f"{type(e).__name__}: {str(e)[:160]}"
        bad = []
        for kw in BAD.get(name, []):
            try:
                cls(**kw)
                bad.append({"kw": repr(kw), "accepted": True})
            except Exception as e:  # noqa: BLE001
                bad.append({"kw": repr(kw), "accepted": False, "error": f"{type(e).__name__}: {str(e)[:160]}"})
        row["bad_fields"] = bad
        rows.append(row)
        print(row)
    OUT.write_text(json.dumps(rows, indent=1, default=str))


if __name__ == "__main__":
    main()
