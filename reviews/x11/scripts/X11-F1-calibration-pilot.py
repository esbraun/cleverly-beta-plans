"""Throwaway-seed calibration pilot of ``learned-rule-stacked`` (X11 PR F1), at the declared size.

4,000 draws of each calibration positive (``rows``, ``weighted``, ``clustered``) at n = 2,000,
V = 10, from ``SeedSequence([LABEL, cell, draw]).generate_state(2)`` (sample seed, fold seed).
LABEL is read by no declared stream. Every draw records the stacked fit's estimate, SE, truth and
the two extra variance terms; a clustered draw also records the row-level SE of the
``row_variance_control`` and the fold-evaluated fit of the same draw and fold seed (the
reporting row), with its 1/V truth and a check that both fits drew the same folds and rules.

Run from the cleverly worktree with PYTHONPATH=src:. :

    python X11-F1-calibration-pilot.py <out dir> [jobs]
"""

import sys
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from tests.studies import _learned_rule_law as base
from tests.studies import _learned_rule_stacked_law as law

OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
LABEL = 20267501  # no declared stream reads this label
DRAWS = 4_000
N = 2_000


def one(cell: str, i: int) -> dict:
    k = law.SCENARIOS.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = law.draw(cell, N, int(s))
    try:
        result, truth, warn = law.measured(frame, cell, base.outcome_learner(), int(f))
    except Exception as exc:  # recorded, not hidden
        return {"cell": cell, "i": i, "error": repr(exc)}
    e = result.estimates[law.ESTIMAND]
    cross, between = law.variance_terms(result)
    row = {
        "cell": cell,
        "i": i,
        "rows": int(result.data.n),
        "truth": truth.truth,
        "estimate": float(e.psi),
        "se": float(e.std_error),
        "df": e.reference_df,
        "oracle_se": truth.oracle_se,
        "cross": cross,
        "between": between,
        "warn": warn,
        "error": "",
    }
    if cell == "clustered":
        row["row_se"] = law.row_variance_se(result)
        try:
            other, other_truth, other_warn = law.measured(
                frame, cell, base.outcome_learner(), int(f), cv_evaluation=True
            )
        except Exception as exc:
            row["fe_error"] = repr(exc)
            return row
        fe = other.estimates[law.ESTIMAND]
        row.update(
            {
                "fe_estimate": float(fe.psi),
                "fe_se": float(fe.std_error),
                "fe_truth": other_truth.truth,
                "fe_warn": other_warn,
                "same_partition": law.same_partition(result, other),
                "fe_error": "",
            }
        )
    return row


if __name__ == "__main__":
    for cell in law.SCENARIOS:
        start = time.time()
        rows = Parallel(n_jobs=JOBS, batch_size=8)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
