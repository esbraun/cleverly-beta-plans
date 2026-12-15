"""Refit listed adaptive TMLE primary keys without the C1 hook, for plan section 5's attribution.

    PYTHONPATH=<checkout>/src:<checkout> python refit_keys.py {trial,selective} KEYS.json OUT.parquet

``KEYS.json`` is ``compare``'s ``over_tolerance`` list (``[scenario, replicate, n, gap]`` each).
Run it once at the baseline commit (merged main without X141) and once at the run commit, on one
machine with the five thread variables at 1; the two parquet files are then compared column by
column. The draw, fold seed and cells are the study's own, so each row is the declared run's.
"""

from __future__ import annotations

import json
import sys

import pandas as pd


def main() -> None:
    study, keys_path, out = sys.argv[1:4]
    from tests.studies import adaptive_tmle_trial as base

    if study == "trial":
        record, cells = base.STUDY, None
    else:
        from tests.studies import adaptive_tmle_selective as selective

        record, cells = selective.STUDY, selective.CELLS
    rows = []
    for scenario, replicate, n, *_ in json.load(open(keys_path, encoding="utf-8")):
        key = (scenario, int(replicate), int(n))
        frame = base._sample(record, key, cells=cells)
        rows.extend(base._primary(record, key, frame, cells))
    columns = ["scenario", "replicate", "n", "estimate", "std_error", "ci_lower", "ci_upper"]
    pd.DataFrame(rows).loc[:, columns].to_parquet(out, index=False)
    print(f"refitted {len(rows)} keys into {out}")


if __name__ == "__main__":
    main()
