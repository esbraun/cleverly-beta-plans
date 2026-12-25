"""d2.py CODE OUT [JOBS]: run every cell of the baselines' guard grid, traced and resident, in fresh processes."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
CODE, OUT, JOBS = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2
sys.path[:0] = [CODE + "/src", CODE]
from tests.diagnostics.x137_baseline_memory.cases import CELLS
ENV = dict(os.environ, PYTHONPATH=CODE + "/src:" + CODE, **{k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})
def one(job):
    cell, mode = job
    if os.path.exists(f"{OUT}/{mode}/{cell}.json"): return
    cmd = [sys.executable, "-m", "tests.diagnostics.x137_baseline_memory.run", cell, "--out", f"{OUT}/{mode}"] + (["--resident"] if mode == "resident" else [])
    p = subprocess.run(cmd, env=ENV, cwd=CODE, capture_output=True, text=True)
    print("ok" if p.returncode == 0 else "FAILED", mode, (p.stdout if p.returncode == 0 else p.stderr).strip().splitlines()[-1][:300], flush=True)
jobs = [(c, m) for m in ("traced", "resident") for c in CELLS if not (m == "traced" and CELLS[c].jobs > 1)]
FIRST = [s for s in os.environ.get("FIRST", "").split(",") if s]
jobs.sort(key=lambda j: not any(s in j[0] for s in FIRST))
with ThreadPoolExecutor(JOBS) as pool: list(pool.map(one, jobs))
print("DONE", flush=True)
