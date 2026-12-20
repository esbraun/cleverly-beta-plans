"""Fixed public support readings for G10. No study runner, coverage or pass-rate estimate."""
import json
import math
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root/"src")]

from tests.studies import canonical_longitudinal_mtp as study
from tests.studies import longitudinal_mtp_properties as prop

SEED = 712
N = 2000
MARK = "mtp-longitudinal-limits"


def finite(v):
    x = float(v)
    return x if math.isfinite(x) else str(x)


def observe(tag, scenario, name, row, expected_limit, fit):
    rec = dict(tag=tag, scenario=scenario, name=name, expected_row=row, expected_limit=expected_limit,
               seed=SEED, n=N, fit_seed=0, limit_name=MARK)
    stage = "sample"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            frame, _ = study.draw_from_seed(scenario, N, SEED)
            rec["observed_levels"] = [int(frame[col].nunique()) for col in ("A1", "A2")]
            stage = "fit"
            result = fit(frame)
            stage = "read"
            estimate = result[name]
            s = estimate.support
            rec.update(status="returned", psi=finite(estimate.psi),
                       ci=[finite(x) for x in estimate.ci], alpha=finite(estimate.alpha),
                       label=s.label, row=s.row, reason=s.reason, evidence=s.evidence, limits=s.limits,
                       has_limit=any(MARK in t for t in s.limits))
        except Exception as exc:
            rec.update(status=stage+"_error", error=type(exc).__name__, message=str(exc))
        rec["warnings"] = [[w.category.__name__, str(w.message)] for w in caught]
    print(json.dumps(rec, allow_nan=False), flush=True)


if __name__ == "__main__":
    observe("categorical-property-and-primary", study.CATEGORICAL, prop.CATEGORICAL_NAME,
            "G10.categorical", True, prop.categorical_fit)
    observe("continuous-property", study.CONTINUOUS, prop.UP, "G10.continuous", False,
            lambda f: prop.continuous_fit(f, "both_correct"))
    observe("continuous-primary", study.CONTINUOUS, prop.UP, "G10.continuous", False,
            lambda f: study.fit(f, study.CONTINUOUS))
