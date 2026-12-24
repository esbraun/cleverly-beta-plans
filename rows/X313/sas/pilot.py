"""Pilot of the clustered cells of sparse-arm-support under the row's rule (plan 5.2), on its own seeds.

usage: PYTHONPATH=<checkout>/src:<checkout> python pilot.py run OUT JOBS [CELL=R ...]
It writes the study's own checkpoint units; the readings use the study's `load(allow_partial=True)`.
"""
import os, sys, json, warnings
warnings.simplefilter("ignore")
from pathlib import Path
from tests.studies import sparse_arm_support as sas

sas.SEED_PREFIX = "x313-sparse-arm-pilot"
SIZES = {c.name: 1200 for c in sas.CELLS if c.clustered} | {"ct_equal100": 12000}

if __name__ == "__main__":
    import multiprocessing as mp
    out, jobs = Path(sys.argv[2]), int(sys.argv[3])
    sizes = {a.split("=")[0]: int(a.split("=")[1]) for a in sys.argv[4:]} or SIZES
    meta = json.dumps(sas.provenance() | {"head": sys.argv[1], "seed_prefix": sas.SEED_PREFIX})
    tasks = [(str(out / "pilot"), c, a, min(R, a + sas.BY_NAME[c].unit), meta) for c, R in sizes.items() for a in range(0, R, sas.BY_NAME[c].unit)]
    with mp.get_context("fork").Pool(jobs) as pool:
        for n, (name, a, b, cpu, bad, what) in enumerate(pool.imap_unordered(sas.run_unit, tasks), 1):
            print(n, len(tasks), name, a, b, round(cpu / (b - a), 3), bad, what, flush=True)
    print("done")
