"""Refit listed adaptive TMLE primary keys without the C1 hook, for plan section 5's attribution.

    PYTHONPATH=<checkout>/src:<checkout> python refit_keys.py {trial,selective} KEYS.json OUT.parquet

``KEYS.json`` is ``compare``'s report (or its ``over_tolerance`` list, ``[scenario, replicate, n,
gap]`` each, largest first); the first 50 keys are refitted. A key whose fit raises is written
with its error and no values.
Run it once at the baseline commit (merged main without X141) and once at the run commit, on one
machine with the five thread variables at 1; the two parquet files are then compared column by
column. The draw, fold seed and cells are the study's own, so each row is the declared run's.
"""

from __future__ import annotations

import json
import os
import sys

import pandas as pd


def main() -> None:
    study, keys_path, out = sys.argv[1:4]
    threads = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")
    unset = [name for name in threads if os.environ.get(name) != "1"]
    if unset:
        raise SystemExit(f"refused: set {', '.join(unset)} to 1")
    listed = json.load(open(keys_path, encoding="utf-8"))
    if isinstance(listed, dict):
        listed = listed["over_tolerance"]
    from tests.studies import adaptive_tmle_trial as base

    if study == "trial":
        record, cells = base.STUDY, None
    else:
        from tests.studies import adaptive_tmle_selective as selective

        record, cells = selective.STUDY, selective.CELLS
    rows = []
    for scenario, replicate, n, *_ in listed[:50]:
        key = (scenario, int(replicate), int(n))
        try:
            frame = base._sample(record, key, cells=cells)
            rows.extend(base._primary(record, key, frame, cells))
        except Exception as error:  # a refusal at one commit is itself a difference
            rows.append({"scenario": key[0], "replicate": key[1], "n": key[2], "error": repr(error)})
    columns = ["scenario", "replicate", "n", "estimate", "std_error", "ci_lower", "ci_upper", "error"]
    pd.DataFrame(rows).reindex(columns=columns).to_parquet(out, index=False)
    print(f"refitted {len(rows)} keys into {out}")


if __name__ == "__main__":
    main()
