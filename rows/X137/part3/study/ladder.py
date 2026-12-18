"""X137 part 3 ladder: base and candidate harness cells in alternation, plus a traced peak.

usage: ladder.py LANE CELL...   (LANE names the log; cells below)

Base is tmle main at part 3's branch point, candidate the part 3 head; each side runs from its
own worktree's src (``SRC``).  Every cell runs the X145 harness on X165's route
(``external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py``, learner set L0, one worker, one BLAS thread, RSS judged,
warm repeats 3 unless the cell names 1).  A cell marked ``traced`` also runs ``traced.py`` on each
side (tracemalloc peak of one warm fit, in designs).  Results go to ``OUT/{base,cand}/<cell>/``
(harness ``record.json`` + ``spec.json``; ``m_train.json``, the largest learner fit call's
rows x cols x 8 bytes read from the harness's learner log, the unit separable is judged in;
``traced.json`` (traced peak and the result's retained records) or ``traced.err``).  A cell whose output
exists is skipped, so a relaunch resumes.

Cells: ``<route>-n10k``, ``-n30k``, ``-n100k`` (the R0 cell), ``-n300k`` and ``-p20``, ``-p300``
(n 100k) for routes ``blip`` (no censoring), ``blipc`` (censored), ``snmm``, ``learned``
(2 nodes, censored) and ``separable`` (discrete survival, 20 intervals).
"""
import json
import os
import subprocess
import sys

PY = "/home/user/cleverly-tmle/.venv/bin/python"
PLANS = "/home/user/cleverly-beta-plans"
ROOT = f"{PLANS}/external-review/library-audit-2026-12-06"
ROUTES = "../../external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py"
TRACED = f"{PLANS}/rows/X137/part3/study/traced.py"
OUT = "/tmp/x137p3-ladder"
SRC = {"base": "/tmp/x137p3-base/src", "cand": "/tmp/x137p3-cand/src"}
BUDGET = 13 * 2**30

ROUTE_DATA = {
    "blip": ("blip", {"family": "longitudinal", "censoring": False}, {}),
    "blipc": ("blip", {"family": "longitudinal", "censoring": True}, {}),
    "snmm": ("snmm", {"family": "longitudinal", "censoring": False}, {}),
    "learned": ("learned", {"family": "longitudinal", "nodes": 2}, {}),
    "separable": ("separable", {"family": "discrete_survival"}, {"intervals": 20}),
}
CELLS = {}
for tag, (route, data, opts) in ROUTE_DATA.items():
    for n, p, repeats, traced in ((10_000, 100, 3, True), (30_000, 100, 3, True),
                                  (100_000, 100, 3, True), (300_000, 100, 1, False)):
        CELLS[f"{tag}-n{n // 1000}k"] = dict(route=route, data=data, opts=opts, n=n, p=p,
                                             repeats=repeats, traced=traced)
    CELLS[f"{tag}-p20"] = dict(route=route, data=data, opts=opts, n=100_000, p=20, repeats=3,
                               traced=True)
    CELLS[f"{tag}-p300"] = dict(route=route, data=data, opts=opts, n=100_000, p=300, repeats=1,
                                traced=False)


def env_for(side):
    env = dict(os.environ, PYTHONPATH=SRC[side])
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[var] = "1"
    return env


def m_train(out):
    """Largest learner fit (and predict) call in the harness learner log, rows x cols x 8."""
    best = {"fit": None, "predict": None}
    log_dir = f"{out}/learner-log"
    for f in sorted(os.listdir(log_dir)) if os.path.isdir(log_dir) else ():
        for line in open(f"{log_dir}/{f}"):
            try:
                call = json.loads(line)
            except ValueError:
                continue
            kind = "fit" if call.get("call") == "fit" else "predict"
            size = 8 * int(call.get("rows", 0)) * int(call.get("cols", 0))
            if best[kind] is None or size > best[kind]["bytes"]:
                best[kind] = {"bytes": size, "rows": call.get("rows"), "cols": call.get("cols"),
                              "learner": call.get("learner")}
    return best


def run_side(lane, side, name, cell):
    out = f"{OUT}/{side}/{name}"
    os.makedirs(out, exist_ok=True)
    log = open(f"{OUT}/{lane}.log", "a")
    if not os.path.exists(f"{out}/record.json"):
        spec = {
            "cell_id": name, "group": "x137-p3", "route": f"{ROUTES}:{cell['route']}",
            "data": dict(cell["data"], n=cell["n"], p=cell["p"]), "learner": "L0",
            "route_options": cell["opts"], "repeats": cell["repeats"], "n_jobs": 1,
            "blas_threads": 1, "seed": 0, "wall_budget_s": 4 * 3600, "plan": True,
            "memory_budget_bytes": BUDGET, "harness_root": ROOT,
        }
        json.dump(spec, open(f"{out}/spec.json", "w"), indent=1)
        log.write(f"start harness {side} {name}\n")
        log.flush()
        subprocess.run([PY, "-m", "harness", "cell", f"{out}/spec.json", "--out", out],
                       cwd=ROOT, env=env_for(side), stdout=log, stderr=subprocess.STDOUT)
    if os.path.exists(f"{out}/record.json") and not os.path.exists(f"{out}/m_train.json"):
        json.dump(m_train(out), open(f"{out}/m_train.json", "w"), indent=1)
    if cell["traced"] and not os.path.exists(f"{out}/traced.json"):
        log.write(f"start traced {side} {name}\n")
        log.flush()
        args = [PY, TRACED, cell["route"], json.dumps(cell["data"]), json.dumps(cell["opts"]),
                str(cell["n"]), str(cell["p"])]
        done = subprocess.run(args, env=env_for(side), capture_output=True, text=True)
        if done.returncode == 0:
            open(f"{out}/traced.json", "w").write(done.stdout)
        else:
            open(f"{out}/traced.err", "w").write(done.stderr[-20000:])
            log.write(f"FAILED traced {side} {name}\n")
    log.close()


if __name__ == "__main__":
    lane = sys.argv[1]
    for i, name in enumerate(sys.argv[2:]):
        for side in (("base", "cand") if i % 2 == 0 else ("cand", "base")):
            run_side(lane, side, name, CELLS[name])
    with open(f"{OUT}/{lane}.log", "a") as log:
        log.write("LANEDONE\n")
