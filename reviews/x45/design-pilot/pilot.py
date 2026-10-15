"""X45 design pilot: fit sets on an independent design stream, saved in resumable chunks.

Usage (from the cleverly checkout):
    PYTHONPATH=. python pilot.py <replicates> <fit_set,fit_set,...> <jobs>

Each chunk of CHUNK replicates is written to pilot/<fit_set>_<start>.csv once complete, and
a rerun skips the chunks that exist.  The draws come from the ``design_pilot`` stream and the
simulation seeds from replicate ids offset by OFFSET, so no published cell reads them.
"""
import sys
import time
import warnings
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

from cleverly.exceptions import DataError
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

OUT = Path(__file__).resolve().parent / "pilot"
FAIL = Path(__file__).resolve().parent / "failures"
CHUNK = 50
OFFSET = 1_000_000


def one(fit_set: str, r: int) -> list[dict]:
    warnings.simplefilter("ignore")
    law, n, _ = p.FIT_SETS[fit_set]
    wall = time.perf_counter()
    cpu = time.process_time()
    frame = p.draw(law, n, stream_seed(p.STUDY, "design_pilot", fit_set, r))
    try:
        rows = p.fit_set_rows(fit_set, OFFSET + r, frame)
    except DataError as error:
        FAIL.mkdir(exist_ok=True)
        (FAIL / f"{fit_set}_{r}.txt").write_text(f"{type(error).__name__}: {error}\n")
        return []
    cpu = time.process_time() - cpu
    wall = time.perf_counter() - wall
    for row in rows:
        row["cpu_seconds"] = cpu
        row["wall_seconds"] = wall
        row["replicate"] = r
    return rows


if __name__ == "__main__":
    total = int(sys.argv[1])
    sets = sys.argv[2].split(",")
    jobs = int(sys.argv[3])
    OUT.mkdir(exist_ok=True)
    for fit_set in sets:
        for start in range(0, total, CHUNK):
            path = OUT / f"{fit_set}_{start:05d}.csv"
            if path.exists():
                continue
            t = time.perf_counter()
            res = Parallel(n_jobs=jobs)(
                delayed(one)(fit_set, r) for r in range(start, min(start + CHUNK, total))
            )
            frame = pd.DataFrame([row for rows in res for row in rows])
            tmp = path.with_suffix(".tmp")
            frame.to_csv(tmp, index=False, float_format="%.17g")
            tmp.rename(path)
            print(fit_set, start, round(time.perf_counter() - t, 1), flush=True)
