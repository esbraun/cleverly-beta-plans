"""Blocked baseline/candidate runs (amendment 2.2): python drive_block.py CELL PAIRS OUT [BUDGET_S] [START] [REPS]

Each pair is a block of 2*REPS fresh processes (default REPS=3) that alternate the arms, with the
first arm drawn from a seeded shuffle. analyze.py reduces each arm of a block to the median of its
refute-stage times before the paired log ratio."""
import json, os, random, subprocess, sys
cell, pairs, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 600
start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
reps = int(sys.argv[6]) if len(sys.argv) > 6 else 3
SRC = {"base": os.environ.get("G1_BASE_SRC", "/home/user/g1-base/src"), "cand": os.environ.get("G1_CAND_SRC", "/home/user/cleverly-tmle/src")}
PY = os.environ.get("G1_PY", "/home/user/cleverly-tmle/.venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.environ.get("G1_TESTS_REPO", "/home/user/cleverly-tmle")
for pair in range(start, start + pairs):
    arms = ["base", "cand"]; random.Random(1000 + pair).shuffle(arms)
    for rep in range(reps):
        for arm in arms:
            try:
                p = subprocess.run([PY, os.path.join(HERE, "measure.py"), cell], env={"PYTHONPATH": SRC[arm], "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/root"), "G1_TESTS_REPO": TESTS},
                                   capture_output=True, text=True, timeout=budget, cwd="/tmp")
                line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None
                rec = json.loads(line) if line else {"error": p.stderr[-2000:]}
            except subprocess.TimeoutExpired:
                rec = {"censored": True}
            rec.update(pair=pair, arm=arm, rep=rep)
            with open(out, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps({k: rec.get(k) for k in ("pair", "rep", "arm", "t_refute", "values_sha", "censored", "error")}), flush=True)
