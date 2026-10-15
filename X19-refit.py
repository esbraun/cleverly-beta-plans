"""Refit chosen property families of an X19 study and splice them into its committed rows.

usage:
  refit.py run MODULE JOBS OUTDIR FAMILIES [BUDGET] [--down-to START]
  refit.py splice MODULE OUTDIR DEST FAMILIES [BUDGET]

MODULE is the property module (for example tests.studies.longitudinal_incremental_properties).
FAMILIES is a comma-separated list of property families.  ``run`` fits only the keys of those
families, in saved parts of PART keys, so a rerun resumes.  ``--down-to START`` runs the
parts from the last one down to the part that starts at START, so a second machine can work
from the other end.  Each part is deterministic, so any
machine may compute any part.  ``splice`` reads DEST/property-replicates.csv.gz, replaces the
rows of FAMILIES with the refitted rows, and writes the rows and properties.csv back to DEST.
The refitted families have no derived calibration controls, so the splice adds none.
Run from a cleverly-tmle checkout with PYTHONPATH=<checkout>/src:<checkout>.
"""

import functools
import importlib
import pickle
import sys
from pathlib import Path

import pandas as pd

from cleverly.utils.parallel import map_parallel

PART = 40


def _keys(module, families, budget):
    keys_of = getattr(module, "_fit_keys", None) or module._payloads
    return [key for key in keys_of(budget) if key[0] == "fit_set" and key[1][0] in families]


def _one(name, key):
    module = importlib.import_module(name)
    fit = getattr(module, "_fit_key", None) or module._run
    return list(fit(key, module._draw(key)))


def run(name, jobs, out, families, budget, down_to=None):
    module = importlib.import_module(name)
    keys = _keys(module, families, budget)
    out.mkdir(parents=True, exist_ok=True)
    starts = list(range(0, len(keys), PART))
    if down_to is not None:
        starts = [start for start in reversed(starts) if start >= down_to]
    for start in starts:
        part = out / f"part_{start:06d}.pkl"
        if part.exists():
            continue
        batch = [(key,) for key in keys[start : start + PART]]
        result = map_parallel(functools.partial(_one, name), batch, n_jobs=jobs)
        tmp = part.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps([list(r) for r in result]))
        tmp.rename(part)
        print("done", start, len(keys), flush=True)
    print("complete", flush=True)


def splice(name, out, dest, families, budget):
    from tests.studies.evidence.manifest import write_csv

    module = importlib.import_module(name)
    keys = _keys(module, families, budget)
    outcomes = []
    for start in range(0, len(keys), PART):
        outcomes += pickle.loads((out / f"part_{start:06d}.pkl").read_bytes())
    assert len(outcomes) == len(keys)
    new = pd.DataFrame([row for result in outcomes for row in result])
    path = dest / "property-replicates.csv.gz"
    old = pd.read_csv(path, float_precision="round_trip")
    kept = old.loc[~old["property"].isin(families)]
    rows = pd.concat([kept, new.loc[:, list(old.columns)]], ignore_index=True)
    rows = rows.loc[:, list(module.REPLICATE_COLUMNS)].sort_values(
        ["property", "cell", "replicate"], ignore_index=True
    )
    write_csv(rows, path, compression={"method": "gzip", "mtime": 0})
    summary = module.summarize_properties(rows)
    write_csv(summary, dest / "properties.csv")
    print(summary.loc[summary["property"].isin(families)].to_string(), flush=True)


if __name__ == "__main__":
    down_to = None
    if "--down-to" in sys.argv:
        i = sys.argv.index("--down-to")
        down_to = int(sys.argv[i + 1])
        del sys.argv[i : i + 2]
    mode, name = sys.argv[1], sys.argv[2]
    if mode == "run":
        jobs, out, families = int(sys.argv[3]), Path(sys.argv[4]), set(sys.argv[5].split(","))
        run(name, jobs, out, families, int(sys.argv[6]) if len(sys.argv) > 6 else None, down_to)
    else:
        out, dest, families = Path(sys.argv[3]), Path(sys.argv[4]), set(sys.argv[5].split(","))
        splice(name, out, dest, families, int(sys.argv[6]) if len(sys.argv) > 6 else None)
