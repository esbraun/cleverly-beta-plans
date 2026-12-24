"""Sizing pilot of clustered-arm-reference: kept fits of each cell on the pilot's own root, in chunks.

usage: python pilot.py OUTDIR [JOBS] [KEPT]    (from a cleverly-tmle checkout, one BLAS thread)
A chunk that exists is not run again, so the same command resumes and a larger KEPT extends.
"""
import os, sys, time
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
sys.path.insert(0, ".")
import warnings
from pathlib import Path
import pandas as pd
from joblib import Parallel, delayed

CHUNK = 500
out, jobs, size = Path(sys.argv[1]), int((sys.argv[2:] or [4])[0]), int((sys.argv[3:] or [20000])[0])


def chunk(name, start):
    path = out / f"{name}-{start:06d}.parquet"
    if path.exists():
        return
    warnings.simplefilter("ignore")
    from tests.studies import clustered_arm_reference as study, clustered_arm_reference_properties as properties
    begun = time.process_time()
    rows = [row for i in range(start, start + CHUNK) for row in properties._fit((name, i, size, study.PILOT_SEED), None)]
    frame = pd.DataFrame(rows).drop(columns=["property", "requested_replicates", "failed_replicates", "n", "rejected"])
    frame.to_parquet(path.with_suffix(".part"))
    os.replace(path.with_suffix(".part"), path)
    print(name, start, f"{(time.process_time() - begun) / CHUNK:.4f} s a fit", flush=True)


if __name__ == "__main__":
    from tests.studies import clustered_arm_reference as study
    out.mkdir(parents=True, exist_ok=True)
    todo = [(name, s) for s in range(0, size, CHUNK) for name in study.CELLS if name != "drtmle14" or s < 1000]
    Parallel(jobs, batch_size=1)(delayed(chunk)(*t) for t in todo)
