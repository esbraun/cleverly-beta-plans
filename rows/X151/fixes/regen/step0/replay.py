"""X151 post-release Q3 step 0: replay every finished few_cluster_point_estimands key's audit block.

For each key with a ``done`` marker in the 9029c60e property shards, refit replicates 0-99 on the
``property`` stream at the checked-out cleverly-tmle (RUN) and compare bytewise with the stored
``property-audit-rows.parquet``, and the replacement and lost records of those replicates with the
stored ``property-replacements.csv`` and ``property-failures.csv``. One JSON verdict per key goes
to ``<out>/<label>.json`` (the resume mark). Any difference fails step 0 (design review,
``step0/review.md``).

    PYTHONPATH=src:. python replay.py <stored property dir> <out dir> <procs> [<i> <n>]

``<stored property dir>`` holds ``<label>/`` folders merged from the P0-P11 branches; ``<i> <n>``
takes every n-th finished key starting at i (to split over runners).
"""

import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

AUDIT = 100


def _sorted(frame: pd.DataFrame) -> pd.DataFrame:
    # text columns read back as object or as pandas' string dtype depending on the pandas and
    # pyarrow versions; compare their values, not their storage type
    frame = frame.copy()
    for c in frame.columns:
        if not pd.api.types.is_numeric_dtype(frame[c]) and not pd.api.types.is_bool_dtype(frame[c]):
            frame[c] = frame[c].astype(object)
    cols = list(frame.columns)
    return frame.sort_values(cols, kind="mergesort").reset_index(drop=True)


def one(task: tuple[str, str, str]) -> str:
    stored_dir, out_dir, label = task
    from tests.studies import few_cluster_point_estimands as s

    warnings.simplefilter("ignore")
    key = next(k for k in s.keys() if s.key_label(k) == label)
    here = Path(stored_dir) / label
    verdict: dict = {"key": label}
    try:
        rows = s.key_rows(key, stream="property", replicates=AUDIT)
        # requested_replicates records the key's run length (8,000 stored, 100 here); every
        # other column must match bytewise
        new = _sorted(s.audit_rows(rows, below=AUDIT).drop(columns="requested_replicates"))
        old = _sorted(
            pd.read_parquet(here / "property-audit-rows.parquet").drop(
                columns="requested_replicates"
            )
        )
        verdict["audit_rows"] = len(old)
        verdict["audit_equal"] = bool(
            list(new.columns) == list(old.columns) and new.shape == old.shape and new.equals(old)
        )
        new_rep = s.replaced_frame(rows)
        old_rep = pd.read_csv(here / "property-replacements.csv")
        if "replicate" in old_rep.columns:
            old_rep = old_rep[old_rep["replicate"] < AUDIT]
        verdict["replaced_equal"] = bool(
            _sorted(new_rep.reset_index(drop=True)).astype(str).equals(
                _sorted(old_rep.reset_index(drop=True)).astype(str)
            )
        )
        new_lost = pd.DataFrame(rows.attrs["lost"], columns=list(s.LOST_COLUMNS))
        verdict["lost_new"] = len(new_lost)
        failures = here / "property-failures.csv"
        if failures.exists():
            old_lost = pd.read_csv(failures)
            col = "replicate" if "replicate" in old_lost.columns else "replicates"
            old_lost = old_lost[old_lost[col] < AUDIT]
            verdict["lost_old"] = len(old_lost)
        else:
            verdict["lost_old"] = 0
        verdict["lost_equal"] = verdict["lost_new"] == verdict["lost_old"]
        verdict["equal"] = verdict["audit_equal"] and verdict["replaced_equal"] and verdict["lost_equal"]
    except Exception as exc:  # recorded, never retried
        verdict["error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
        verdict["equal"] = False
    (Path(out_dir) / f"{label}.json").write_text(json.dumps(verdict) + "\n")
    return label


def main() -> None:
    stored, out, procs = sys.argv[1], sys.argv[2], int(sys.argv[3])
    i, n = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
    Path(out).mkdir(parents=True, exist_ok=True)
    finished = sorted(p.parent.name for p in Path(stored).glob("*/done"))[i::n]
    todo = [lab for lab in finished if not (Path(out) / f"{lab}.json").exists()]
    print(f"finished keys {len(finished)}, to replay {len(todo)}", flush=True)
    with ProcessPoolExecutor(procs) as ex:
        for label in ex.map(one, [(stored, out, lab) for lab in todo]):
            print("replayed", label, flush=True)
    verdicts = [json.loads(p.read_text()) for p in sorted(Path(out).glob("*.json"))]
    bad = [v["key"] for v in verdicts if not v["equal"]]
    print(f"replayed {len(verdicts)} keys; differing {len(bad)}: {bad[:20]}", flush=True)


if __name__ == "__main__":
    main()
