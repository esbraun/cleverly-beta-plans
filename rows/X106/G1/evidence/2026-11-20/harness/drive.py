"""Paired baseline/candidate runs: python drive.py CELL PAIRS OUT [BUDGET_S] [START]"""
import json, os, random, subprocess, sys
cell, pairs, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 600
start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
SRC = {"base": os.environ.get("G1_BASE_SRC", "/home/user/g1-base/src"), "cand": os.environ.get("G1_CAND_SRC", "/home/user/cleverly-tmle/src")}
PY = os.environ.get("G1_PY", "/home/user/cleverly-tmle/.venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.environ.get("G1_TESTS_REPO", "/home/user/cleverly-tmle")
for pair in range(start, start + pairs):
    arms = ["base", "cand"]; random.Random(1000 + pair).shuffle(arms)
    for arm in arms:
        try:
            p = subprocess.run([PY, os.path.join(HERE, "measure.py"), cell], env={"PYTHONPATH": SRC[arm], "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/root"), "G1_TESTS_REPO": TESTS},
                               capture_output=True, text=True, timeout=budget, cwd="/tmp")
            line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None
            rec = json.loads(line) if line else {"error": p.stderr[-2000:]}
        except subprocess.TimeoutExpired:
            rec = {"censored": True}
        rec.update(pair=pair, arm=arm)
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("pair", "arm", "t_refute", "rss_refute_incr", "values_sha", "censored", "error")}), flush=True)
