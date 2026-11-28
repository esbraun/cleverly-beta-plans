"""Driver: ``run.py SET SHARD SHARDS``, SET ``fit`` or ``final`` (``cells-SET.json``).

Each cell runs in a fresh process (``child.py``) and writes ``out/<id>.jsonl``; a cell whose
file holds a line is done and skipped, so a stopped run resumes.  ``threads: 1`` pins BLAS and
OpenMP to one thread (as every earlier record); ``threads: "default"`` leaves the environment as is.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PINNED = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
SKIP = {"id", "mode", "n", "jobs", "threads"}

which, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cells = json.load(open(os.path.join(HERE, f"cells-{which}.json")))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
for cell in cells[shard::shards]:
    out = os.path.join(HERE, "out", cell["id"] + ".jsonl")
    if os.path.exists(out) and open(out).read().strip():
        continue
    case = {k: v for k, v in cell.items() if k not in SKIP}
    env = dict(os.environ)
    if cell.get("threads", 1) == 1:
        env.update(PINNED)
    else:
        for k in PINNED:
            env.pop(k, None)
    log = open(os.path.join(HERE, "out", cell["id"] + ".log"), "a")
    if cell["mode"] == "traced":
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump([dict(case, n_jobs=cell.get("jobs", 1))], fh)
        args = ["traced", str(cell["n"]), out, "@" + fh.name]
    else:
        args = ["rss", out, json.dumps(case, sort_keys=True), str(cell["n"]), str(cell.get("jobs", 1))]
    subprocess.run([sys.executable, os.path.join(HERE, "child.py"), *args], env=env, stdout=log,
                   stderr=subprocess.STDOUT, check=False)
    print(cell["id"], "done", flush=True)
