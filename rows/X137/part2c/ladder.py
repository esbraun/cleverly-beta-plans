"""X137 parts 2b + 2c ladder: base and candidate harness cells in alternation, plus records.

usage: ladder.py LANE BUDGET_GB CELL...   (LANE names the log; cells below)

Base is part 2a's head, candidate the part 2c head; each side runs from its own worktree's src
(``BASE_SRC`` / ``CAND_SRC`` below).  Every cell runs the X145 harness on X168's survival route
(L0, warm repeats 3 unless named, RSS judged).  A node-wise cell (no ``pooled``) also runs
``part2b/retained.py`` on each side for the result's retained records.  Results go to
``OUT/{base,cand}/<cell>/`` (harness ``record.json`` + ``spec.json``; ``retained.json``).  A cell
whose output already exists is skipped, so a relaunch resumes.
"""
import json, os, subprocess, sys

PY = "/home/user/cleverly-tmle/.venv/bin/python"
PLANS = "/home/user/cleverly-beta-plans"
ROOT = f"{PLANS}/external-review/library-audit-2026-12-06"
RETAINED = f"{PLANS}/rows/X137/part2b/retained.py"
BASE_SPEC = f"{PLANS}/rows/X137/ladder/after/hz-R0/spec.json"
OUT = "/tmp/x137-ladder"
SRC = {"base": "/tmp/x137-base/src", "cand": "/tmp/x137-cand/src"}

CELLS = {}
for model, tag in (("iterated_mean", "im"), ("hazard", "hz")):
    CELLS[f"{tag}-R0"] = dict(n=100_000, p=100, opts={"model": model})
    CELLS[f"{tag}-n300k"] = dict(n=300_000, p=100, opts={"model": model}, repeats=1)
    CELLS[f"{tag}-p20"] = dict(n=100_000, p=20, opts={"model": model})
    CELLS[f"{tag}-n300k-p20"] = dict(n=300_000, p=20, opts={"model": model})
    for n in (30_000, 100_000):
        CELLS[f"{tag}-pooled-n{n // 1000}k"] = dict(
            n=n, p=100, opts={"model": model, "pooled": True})
    for n in (10_000, 30_000, 100_000):
        CELLS[f"{tag}-pooled-cf0-n{n // 1000}k"] = dict(
            n=n, p=100, opts={"model": model, "pooled": True, "cross_fit": False})


def env_for(side):
    env = dict(os.environ, PYTHONPATH=SRC[side])
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[var] = "1"
    return env


def run_side(lane, side, name, cell, budget):
    out = f"{OUT}/{side}/{name}"
    os.makedirs(out, exist_ok=True)
    log = open(f"{OUT}/{lane}.log", "a")
    if not os.path.exists(f"{out}/record.json"):
        base = json.load(open(BASE_SPEC))
        spec = dict(base, cell_id=name, group="x137-2c", route_options=cell["opts"],
                    data=dict(base["data"], n=cell["n"], p=cell["p"]),
                    n_jobs=1, repeats=cell.get("repeats", 3),
                    memory_budget_bytes=int(budget * 2**30))
        json.dump(spec, open(f"{out}/spec.json", "w"), indent=1)
        log.write(f"start harness {side} {name}\n"); log.flush()
        subprocess.run([PY, "-m", "harness", "cell", f"{out}/spec.json", "--out", out],
                       cwd=ROOT, env=env_for(side), stdout=log, stderr=subprocess.STDOUT)
    if not cell["opts"].get("pooled") and not os.path.exists(f"{out}/retained.json"):
        log.write(f"start retained {side} {name}\n"); log.flush()
        args = [PY, RETAINED, cell["opts"]["model"], str(cell["n"]), str(cell["p"])]
        done = subprocess.run(args, env=env_for(side), capture_output=True, text=True)
        if done.returncode == 0:
            open(f"{out}/retained.json", "w").write(done.stdout)
        else:
            open(f"{out}/retained.err", "w").write(done.stderr[-20000:])
            log.write(f"FAILED retained {side} {name}\n")
    log.close()


lane, budget = sys.argv[1], float(sys.argv[2])
for i, name in enumerate(sys.argv[3:]):
    for side in (("base", "cand") if i % 2 == 0 else ("cand", "base")):
        run_side(lane, side, name, CELLS[name], budget)
with open(f"{OUT}/{lane}.log", "a") as log:
    log.write("LANEDONE\n")
