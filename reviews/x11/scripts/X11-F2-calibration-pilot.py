"""Throwaway-seed calibration pilot of ``learned-rule-in-sample`` (X11 PR F2), at the declared size.

4,000 draws of each calibration positive (``non_exceptional``, ``misspecified_limit``) and of the
``targeting_necessity`` pair, at n = 2,000, from ``SeedSequence([LABEL, cell, draw])
.generate_state(2)`` (sample seed, fit/fold seed). LABEL is read by no declared stream.

Every calibration draw records the declared in-sample fit (the marked parametric
``InteractionLogistic``): estimate, SE, truth (the full-sample rule's value, rule L4 on every
row), oracle SE, solver and in-sample-learner warnings. A ``non_exceptional`` draw also records
the interpolating control (``ClippedInterpolatingTree``) fitted in sample on the same draw, and the
fold-average target of the 10-fold rules of the same draw (the ``target_distinction`` diagnostic).
A necessity draw records the ``DropW1Logistic`` fit and its untargeted plug-in. Errors are
recorded, not hidden.

Run from the cleverly worktree with PYTHONPATH=src:. and one thread per library:

    python X11-F2-calibration-pilot.py <out dir> [jobs]

A second pass, run after the first had shown the ``DropW1Logistic`` targeted arm's bias at
+0.30 of its SD (the design record, D2), refits the declared ``misspecified_limit`` draws of
the first pass (same seeds) and records the untargeted plug-in beside the targeted estimate:

    python X11-F2-calibration-pilot.py <out dir> [jobs] untargeted

A third pass pilots the replacement necessity learner ``WithoutW1MainLogistic`` on
``non_exceptional``: 4,000 draws (cell index 3 of the label), targeted and untargeted:

    python X11-F2-calibration-pilot.py <out dir> [jobs] without_w1_main
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from tests.studies import _learned_rule_in_sample_law as law

OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
LABEL = 20267601  # no declared stream reads this label
DRAWS = 4_000
N = 2_000
CELLS = ("non_exceptional", "misspecified_limit", "targeting_necessity")


def _fit(frame, scenario, kind, seed):
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as other:
        warnings.simplefilter("always")
        result, truth, counts = law.measured(frame, scenario, kind, seed)
    estimate = result.estimates[law.ESTIMAND]
    return result, {
        "estimate": float(estimate.psi),
        "se": float(estimate.std_error),
        "truth": truth.truth,
        "oracle_se": truth.oracle_se,
        "rows_checked": truth.rows_checked,
        "solver": counts.solver,
        "in_sample": counts.in_sample,
        "other_warnings": "|".join(sorted({w.category.__name__ for w in other})),
        "seconds": time.perf_counter() - start,
    }


def one(cell: str, i: int) -> dict:
    k = CELLS.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    scenario = "non_exceptional" if cell == "targeting_necessity" else cell
    frame = law.base.draw(scenario, N, int(s))
    row: dict = {"cell": cell, "i": i, "error": ""}
    kind = "drop_w1" if cell == "targeting_necessity" else "declared"
    try:
        result, fitted = _fit(frame, scenario, kind, int(f))
    except Exception as exc:  # recorded, not hidden
        row["error"] = repr(exc)
        return row
    row.update(fitted)
    if cell == "targeting_necessity":
        row["untargeted"] = law.untargeted_estimate(result)
        return row
    if cell == "non_exceptional":
        start = time.perf_counter()
        average = law.fold_average(result, scenario, int(f))
        row.update(
            fold_average_truth=average.truth,
            grid_disagreement=average.grid_disagreement,
            fold_average_seconds=time.perf_counter() - start,
        )
        try:
            _, tree = _fit(frame, scenario, "interpolating", int(f))
        except Exception as exc:
            row["tree_error"] = repr(exc)
            return row
        row.update({f"tree_{name}": value for name, value in tree.items()})
        row["tree_error"] = ""
    return row


def untargeted(i: int) -> dict:
    """The declared misspecified_limit draw ``i`` of the first pass, with its untargeted fit."""
    k = CELLS.index("misspecified_limit")
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = law.base.draw("misspecified_limit", N, int(s))
    result, fitted = _fit(frame, "misspecified_limit", "declared", int(f))
    return {"i": i, **fitted, "untargeted": law.untargeted_estimate(result)}


def without_w1_main(i: int) -> dict:
    """Necessity draw ``i`` of the replacement learner, on its own seeds (cell index 3)."""
    s, f = np.random.SeedSequence([LABEL, 3, i]).generate_state(2)
    frame = law.base.draw("non_exceptional", N, int(s))
    row: dict = {"i": i, "error": ""}
    try:
        result, fitted = _fit(frame, "non_exceptional", "without_w1_main", int(f))
    except Exception as exc:
        row["error"] = repr(exc)
        return row
    return {**row, **fitted, "untargeted": law.untargeted_estimate(result)}


if __name__ == "__main__" and sys.argv[3:] == ["without_w1_main"]:
    rows = Parallel(n_jobs=JOBS, batch_size=16)(delayed(without_w1_main)(i) for i in range(DRAWS))
    pd.DataFrame(rows).to_parquet(f"{OUT}/without_w1_main.parquet")
    print("without_w1_main done", flush=True)
elif __name__ == "__main__" and sys.argv[3:] == ["untargeted"]:
    rows = Parallel(n_jobs=JOBS, batch_size=16)(delayed(untargeted)(i) for i in range(DRAWS))
    pd.DataFrame(rows).to_parquet(f"{OUT}/misspecified_limit_untargeted.parquet")
    print("misspecified_limit untargeted done", flush=True)
elif __name__ == "__main__":
    for cell in CELLS:
        start = time.time()
        rows = Parallel(n_jobs=JOBS, batch_size=16)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
