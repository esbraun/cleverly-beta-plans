"""Resumable S1 property phase: saved parts, then the exact generate_property_rows assembly.

usage: s1props.py run JOBS OUTDIR [BUDGET] [--down-to START] | assemble OUTDIR DEST [BUDGET]

Parts hold PART consecutive payloads and are named by their first payload index.  Each part is
deterministic, so any machine may compute any part.  ``--down-to START`` runs the parts from the
last one down to the part that starts at START, so a second machine can work from the other end.
Run from a cleverly-tmle checkout at the X19 branch tip with PYTHONPATH=<checkout>/src:<checkout>.
"""
import pickle
import sys
from pathlib import Path

import pandas as pd

from cleverly.utils.parallel import map_parallel
from tests.studies import longitudinal_incremental_properties as p


PART = 40


def _budget(args, i):
    return int(args[i]) if len(args) > i else None


def run(jobs, out, budget, down_to=None):
    payloads = p._payloads(budget)
    starts = list(range(0, len(payloads), PART))
    if down_to is not None:
        starts = [s for s in reversed(starts) if s >= down_to]
    out.mkdir(parents=True, exist_ok=True)
    for start in starts:
        part = out / f"part_{start:06d}.pkl"
        if part.exists():
            continue
        result = map_parallel(p._run, payloads[start : start + PART], n_jobs=jobs)
        tmp = part.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps([list(r) for r in result]))
        tmp.rename(part)
        print("done", start, len(payloads), flush=True)
    print("complete", flush=True)


def assemble(out, budget):
    payloads = p._payloads(budget)
    outcomes = []
    for start in range(0, len(payloads), PART):
        outcomes += pickle.loads((out / f"part_{start:06d}.pkl").read_bytes())
    assert len(outcomes) == len(payloads)
    rows = pd.DataFrame([row for result in outcomes for row in result])
    rows = pd.concat(
        [
            rows,
            p.calibration_controls(
                rows,
                p.STUDY,
                labels=p.CALIBRATION_LABELS,
                efficiency_bounds=p.EFFICIENCY_SD,
                calibration_n=p.CALIBRATION_N,
                shrunken_se_factor=p.SHRUNKEN_SE_FACTOR,
                critical=p.CRITICAL,
            ),
        ],
        ignore_index=True,
    )
    return rows.loc[:, list(p.REPLICATE_COLUMNS)].sort_values(
        ["property", "cell", "replicate"], ignore_index=True
    )


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "run":
        args = sys.argv[1:]
        down_to = None
        if "--down-to" in args:
            i = args.index("--down-to")
            down_to = int(args[i + 1])
            del args[i : i + 2]
        sys.argv = [sys.argv[0], *args]
        run(int(sys.argv[2]), Path(sys.argv[3]), _budget(sys.argv, 4), down_to)
    else:
        from tests.studies.evidence.manifest import write_csv

        out, dest = Path(sys.argv[2]), Path(sys.argv[3])
        rows = assemble(out, _budget(sys.argv, 4))
        dest.mkdir(parents=True, exist_ok=True)
        write_csv(rows, dest / "property-replicates.csv.gz", compression={"method": "gzip", "mtime": 0})
        write_csv(p.summarize_properties(rows), dest / "properties.csv")
        print(p.summarize_properties(rows).to_string(), flush=True)
