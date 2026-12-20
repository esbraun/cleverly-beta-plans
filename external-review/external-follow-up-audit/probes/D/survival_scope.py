"""Seven public survival fits on specified draws. No bootstrap or study regeneration."""
import json
import math
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

import numpy as np
from tests.studies import full_refit_bootstrap_properties as refit
from tests.studies import point_survival_common as names
from tests.studies import point_survival_curve_properties as hazard
from tests.studies import point_survival_properties as mean
from tests.studies import survival_grid_law as grid

N = 2000


def number(x):
    if x is None:
        return None
    return float(x) if math.isfinite(x) else str(x)


def failure(exc):
    return dict(error=type(exc).__name__, message=str(exc))


def read(e):
    support = e.support
    issued = bool(e.supplies_inference)
    entry = dict(name=e.name, psi=number(e.psi), alpha=number(e.alpha), scale=e.scale,
                 inference=e.inference, issued=issued, n=int(e.n), clusters=int(e.n_clusters),
                 df=number(e.reference_df), boot=e.bootstrap is not None,
                 row=support.row, label=support.label, evidence=support.evidence,
                 limits=support.limits, reason=support.reason)
    try:
        entry.update(se=number(e.std_error) if issued else None,
                     ci=[number(x) for x in e.ci] if issued else None)
    except Exception as exc:
        entry.update(failure(exc))
    return entry


def check(row, label, folds, seed):
    four = label in ("derived_survival", "derived_crossfit")
    clustered = label.startswith("clustered")
    item = dict(expected_row=row, fixture=label, n=N, seed=seed, random_state=0,
                folds=folds, bootstrap=0, estimates={}, rmst={},
                expected="measured control vs experimental or qualified other Wald targets")
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            item["phase"] = "draw"
            if four:
                frame = grid.sample(N, np.random.default_rng(seed))
                item["controls"] = ["always RMST t=5", "always minus never RMST t=5"]
                item["focus"] = [names.risk_name("never", 4), names.risk_name("always", 4),
                                 names.contrast_name("always", "never", 4)]
                item["phase"] = "fit"
                result = refit.fit_grid(frame, n_folds=folds, random_state=0)
            else:
                study = mean if row == "G16" else hazard
                frame = study.draw(label, N, seed)
                item["controls"] = [study.ESTIMAND[label]]
                if clustered:
                    item["sample_clusters"] = int(frame["id"].nunique())
                    item["focus"] = [names.risk_name("arm1", 5),
                                     names.contrast_name("arm1", "arm0", 5)]
                else:
                    item["focus"] = [names.risk_name(a, 4, c)
                                     for c in ("death", "relapse") for a in ("arm0", "arm1")]
                    item["focus"].append(names.contrast_name("arm1", "arm0", 4, "relapse"))
                item["phase"] = "fit"
                result = study.fit_label(label, frame, n_folds=folds, simultaneous=False)
            item["phase"] = "read"
            for key, estimate in result.estimates.items():
                try:
                    item["estimates"][key] = read(estimate)
                except Exception as exc:
                    item["estimates"][key] = failure(exc)
            if four:
                for description, versus in zip(item["controls"], (None, "never"), strict=True):
                    try:
                        item["rmst"][description] = read(result.rmst("always", 5, versus=versus))
                    except Exception as exc:
                        item["rmst"][description] = failure(exc)
            expected = item["focus"] + ([] if four else item["controls"])
            item["absent"] = [key for key in expected if key not in item["estimates"]]
            item["phase"] = "returned"
        except Exception as exc:
            item.update(failure(exc))
        item["warnings"] = [[w.category.__name__, str(w.message)] for w in seen]
    print(json.dumps(item, allow_nan=False), flush=True)


if __name__ == "__main__":
    for spec in (
        ("G11.nodes4", "derived_survival", 1, 78024),
        ("G12.nodes4", "derived_crossfit", 5, 78024),
        ("G16", "clustered_t5", 1, 78025),
        ("G31.clustered", "clustered_t5", 1, 78025),
        ("G31.clustered_per_horizon", "clustered_t5_per_horizon", 1, 78025),
        ("G31.competing", "competing_t4", 1, 78026),
        ("G32.competing", "competing_t4", 5, 78026),
    ):
        check(*spec)
