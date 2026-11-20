"""Paired plain/checkpoint runs: python drive.py PAIRS OUT N R [START] [MODE]. MODE "separate"
(default) runs each arm in its own fresh process; "inprocess" runs both arms of a pair in one
fresh process after a warm-up call."""
import json, os, random, subprocess, sys
pairs, out, n, r = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
mode = sys.argv[6] if len(sys.argv) > 6 else "separate"
SRC = os.environ.get("G3_CAND_SRC", "/home/user/g3-cand/src")
PY = os.environ.get("G3_PY", "/home/user/cleverly-tmle/.venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
def call(arm):
    p = subprocess.run([PY, os.path.join(HERE, "measure.py"), arm, n, r],
                       env={"PYTHONPATH": SRC, "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/root")},
                       capture_output=True, text=True, cwd="/tmp")
    lines = p.stdout.strip().splitlines()
    return [json.loads(line) for line in lines] if lines else [{"error": p.stderr[-2000:], "arm": arm}]
for pair in range(start, start + pairs):
    if mode == "inprocess":
        recs = call(f"both:{3000 + pair}")
    else:
        arms = ["plain", "checkpoint"]; random.Random(3000 + pair).shuffle(arms)
        recs = [rec for arm in arms for rec in call(arm)]
    for rec in recs:
        rec.update(pair=pair, mode=mode)
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("pair", "arm", "t_refute", "files", "values_sha", "error")}), flush=True)
