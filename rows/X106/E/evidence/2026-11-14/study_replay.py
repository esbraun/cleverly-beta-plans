"""Spot replay of the adaptive-TMLE studies at both arms (X106 part E, plan section 6).

Fits replicate 0 of every scenario of adaptive_tmle_trial and adaptive_tmle_selective through
each study's own draw_and_fit, once per arm in a fresh subprocess whose cwd and PYTHONPATH are
that arm's worktree, and compares every output column bitwise (NaN equal to NaN).

Usage: python study_replay.py --baseline WT --candidate WT --python VENV_PYTHON --out DIR --jobs 4
"""

import argparse
import json
import os
import pathlib
import subprocess
import sys

CHILD = r'''
import importlib, json, os, sys, hashlib, subprocess
import cleverly, cleverly.estimators.atmle as atmle
worktree = os.path.realpath(sys.argv[1]); out = sys.argv[2]; jobs = int(sys.argv[3]); study = sys.argv[4]
committed = subprocess.run(["git", "-C", worktree, "show", "HEAD:src/cleverly/estimators/atmle.py"], capture_output=True, check=True).stdout
dirty = subprocess.run(["git", "-C", worktree, "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True, check=True).stdout.strip()
assert os.path.realpath(cleverly.__file__).startswith(worktree + os.sep), cleverly.__file__
assert hashlib.sha256(open(atmle.__file__, "rb").read()).digest() == hashlib.sha256(committed).digest()
assert not dirty, dirty
module = importlib.import_module(f"tests.studies.{study}")
result = module.draw_and_fit(replicates=1, n=module.PRIMARY_N, n_jobs=jobs)
rows = result.rows
failures = result.failures
rows.to_pickle(out)
(failures if failures is not None else rows.iloc[0:0]).to_pickle(out + ".failures")
head = subprocess.run(["git", "-C", worktree, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
print(json.dumps({"study": study, "head": head, "rows": len(rows), "failures": 0 if failures is None else len(failures), "sentinel": hasattr(atmle._RLoss, "path")}))
'''

parser = argparse.ArgumentParser()
for name in ("--baseline", "--candidate", "--python", "--out"):
    parser.add_argument(name, required=True)
parser.add_argument("--jobs", type=int, default=4)
args = parser.parse_args()
out = pathlib.Path(args.out); out.mkdir(parents=True, exist_ok=True)
threads = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
failures = 0
for study in ("adaptive_tmle_trial", "adaptive_tmle_selective"):
    for arm, worktree in (("baseline", args.baseline), ("candidate", args.candidate)):
        env = dict(os.environ, PYTHONPATH=f"{worktree}/src:{worktree}", **threads)
        done = subprocess.run([args.python, "-c", CHILD, worktree, str(out / f"{study}-{arm}.pkl"), str(args.jobs), study],
                              cwd=worktree, env=env, capture_output=True, text=True)
        print(study, arm, done.returncode, done.stdout.strip().splitlines()[-1:] if done.stdout else "", done.stderr[-1500:] if done.returncode else "", flush=True)
        if done.returncode:
            failures += 1
        else:
            child = json.loads(done.stdout.strip().splitlines()[-1])
            if child["sentinel"] != (arm == "candidate"):
                print("sentinel does not match the arm", flush=True)
                failures += 1
    import pandas as pd
    import numpy as np
    b = pd.read_pickle(out / f"{study}-baseline.pkl"); c = pd.read_pickle(out / f"{study}-candidate.pkl")
    same = list(b.columns) == list(c.columns) and len(b) == len(c)
    differing = []
    if same:
        # Wall-clock columns differ run to run and are not results.
        for column in [c for c in b.columns if not str(c).endswith("_seconds")]:
            x, y = b[column].to_numpy(), c[column].to_numpy()
            if x.dtype.kind == "f":
                equal = np.array_equal(x, y, equal_nan=True)
            else:
                equal = bool((pd.Series(x).astype(str) == pd.Series(y).astype(str)).all())
            if not equal:
                differing.append(column)
    lost_b = pd.read_pickle(out / f"{study}-baseline.pkl.failures"); lost_c = pd.read_pickle(out / f"{study}-candidate.pkl.failures")
    same_lost = len(lost_b) == len(lost_c)
    verdict = {"study": study, "rows": len(b), "columns": len(b.columns), "same_shape": same, "lost": [len(lost_b), len(lost_c)],
               "differing_columns": differing, "excluded_timing_columns": [c for c in b.columns if str(c).endswith("_seconds")]}
    failures += not same_lost
    print(json.dumps(verdict), flush=True)
    failures += bool(differing) or not same
print("FAILURES", failures)
sys.exit(1 if failures else 0)
