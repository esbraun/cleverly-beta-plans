"""Blocked arm runs (plan 2.2 amendment, as X106 G1): python drive_block.py CELL PAIRS OUT [BUDGET_S] [START] [REPS]

Each pair is a block of 2*REPS fresh processes (default 3 per arm) alternating the arms, the
first arm drawn from a seeded shuffle. Both arms import cleverly from the same tree."""
import json, os, random, subprocess, sys
cell, pairs, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 3600
start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
reps = int(sys.argv[6]) if len(sys.argv) > 6 else 3
SRC = os.environ.get("H_SRC", "/home/user/cleverly-tmle/src")
PY = os.environ.get("H_PY", "/home/user/cleverly-tmle/.venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
for pair in range(start, start + pairs):
    arms = ["base", "cand"]; random.Random(2000 + pair).shuffle(arms)
    for rep in range(reps):
        for arm in arms:
            try:
                p = subprocess.run([PY, os.path.join(HERE, "measure.py"), cell, arm],
                                   env={"PYTHONPATH": SRC, "H_N": os.environ.get("H_N", ""), "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/root")},
                                   capture_output=True, text=True, timeout=budget, cwd="/tmp")
                line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None
                rec = json.loads(line) if line else {"error": p.stderr[-2000:]}
            except subprocess.TimeoutExpired:
                rec = {"censored": True}
            rec.update(pair=pair, arm=arm, rep=rep)
            with open(out, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps({k: rec.get(k) for k in ("pair", "rep", "arm", "t_refute", "values_sha", "censored", "error")}), flush=True)
