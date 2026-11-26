"""Alternating baseline/candidate pairs of one cell, each in a fresh process (ABAB...).

Usage: python pairs.py <cell> <pairs> <out.jsonl> [--candidate-only] [extra cell.py args]
Arms: BASE (main after Fix-9) and CAND (claude/x106-part-d), from the environment.
Every record is appended as it finishes, so a stopped run keeps its pairs.
"""

import json
import os
import subprocess
import sys

cell, pairs, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rest = sys.argv[4:]
candidate_only = "--candidate-only" in rest
rest = [r for r in rest if r != "--candidate-only"]
here = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ)
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    env[key] = "1"
env.pop("PYTHONPATH", None)
arms = [("candidate", os.environ["CAND"])] if candidate_only else [("baseline", os.environ["BASE"]), ("candidate", os.environ["CAND"])]
for i in range(pairs):
    order = arms if i % 2 == 0 or candidate_only else arms[::-1]
    for label, arm in order:
        done = subprocess.run(
            [sys.executable, os.path.join(here, "cell.py"), arm, cell, *rest],
            capture_output=True, text=True, env=env, cwd="/tmp",
        )
        line = done.stdout.strip().splitlines()[-1] if done.stdout.strip() else json.dumps({"status": "no output", "stderr": done.stderr[-2000:]})
        record = json.loads(line)
        record.update(pair=i, label=label, returncode=done.returncode, extra=rest)
        with open(out, "a") as handle:
            handle.write(json.dumps(record) + "\n")
        print(label, i, record.get("status"), round(record.get("wall_s", 0), 2), round(record.get("peak_rss_mib", 0)), record.get("section_peak_bytes"), flush=True)
