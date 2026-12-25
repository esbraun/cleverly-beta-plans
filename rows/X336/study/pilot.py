"""The sizing pilot of replicate-thin-projections (X336), on its own seed root.

    python pilot.py --kept 20000 --jobs 4 --out DIR [--shard i/k] [--cells a,b]
    python pilot.py --read DIR [DIR ...]

Run it from the root of a cleverly-tmle checkout, with every thread variable at 1. Each cell writes chunks of
500 kept fits as parquet files, and a stopped run goes on from the chunks it finds. `--read` prints the
gates and the references of every chunk it is given. The pilot is no part of the evidence.
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
import pandas as pd
from joblib import Parallel, delayed

from tests.studies import replicate_thin_projections as study
from tests.studies import replicate_thin_projections_properties as properties

CHUNK = 500


def chunk(cell, start, stop, path):
    began = time.process_time()
    rows = [
        row
        for index in range(start, stop)
        for row in properties._fit((cell, index, stop, study.PILOT_SEED), None)
    ]
    pd.DataFrame(rows).assign(seconds=(time.process_time() - began) / (stop - start)).to_parquet(
        path.with_suffix(".tmp")
    )
    path.with_suffix(".tmp").rename(path)
    print(path.name, f"{(time.process_time() - began) / (stop - start):.3f} s a fit", flush=True)


def read(folders):
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    rows = pd.concat(pd.read_parquet(p) for f in folders for p in sorted(Path(f).glob("*.parquet")))
    assert not rows.duplicated(["cell", "replicate"]).any()
    whole = {name: cell for name, cell in study.CELLS.items() if rows["cell"].str.startswith(name).any()}
    study.CELLS = whole
    print(study.thin.gate_table(rows, whole, study.STUDY).round(4).to_string())
    print(study.reference_table(rows).round(4).to_string())
    print(study.attempt_table(rows)[["cell", "kept", "attempts", "share_kept"]].to_string())
    print(rows.groupby(rows["cell"].str.split("__").str[0])["seconds"].mean().round(3).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kept", type=int, default=20_000)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--shard", default="1/1")
    parser.add_argument("--cells", default="")
    parser.add_argument("--read", nargs="+")
    a = parser.parse_args()
    if a.read:
        sys.exit(read(a.read))
    a.out.mkdir(parents=True, exist_ok=True)
    index, total = map(int, a.shard.split("/"))
    tasks = []
    for name, cell in study.CELLS.items():
        if (a.cells and name not in a.cells.split(",")) or cell.kind == "reported":
            continue
        for number, start in enumerate(range(0, a.kept, CHUNK)):
            path = a.out / f"{name}-{start:06d}.parquet"
            if number % total == index - 1 and not path.exists():
                tasks.append((name, start, min(start + CHUNK, a.kept), path))
    Parallel(a.jobs)(delayed(chunk)(*task) for task in tasks)
