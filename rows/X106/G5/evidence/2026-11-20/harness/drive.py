"""Paired baseline/candidate runs, one fresh process per arm: python drive.py CELL N PAIRS OUT [START]"""
import json, os, random, subprocess, sys
cell, n, pairs, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
SRC = {"base": os.environ.get("G5_BASE_SRC", "/home/user/g3-cand/src"), "cand": os.environ.get("G5_CAND_SRC", "/home/user/g5-cand/src")}
PY = os.environ.get("G5_PY", "/home/user/cleverly-tmle/.venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.environ.get("G5_TESTS_REPO", "/home/user/g5-cand")
for pair in range(start, start + pairs):
    arms = ["base", "cand"]; random.Random(5000 + pair).shuffle(arms)
    for arm in arms:
        p = subprocess.run([PY, os.path.join(HERE, "measure.py"), cell, n], env={"PYTHONPATH": SRC[arm], "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/root"), "G5_TESTS_REPO": TESTS}, capture_output=True, text=True, cwd="/tmp")
        line = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None
        rec = json.loads(line) if line else {"error": p.stderr[-2000:]}
        rec.update(pair=pair, arm=arm)
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("pair", "arm", "t_refute", "values_sha", "error")}), flush=True)
