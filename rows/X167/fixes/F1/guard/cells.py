"""X167-F1 runner cells: the guard calibration grid (plan change 10) and the time cells.

Usage (from the plans checkout, any directory)::

    python cells.py SET OUT_ROOT

writes ``OUT_ROOT/<cell>/spec.json`` for every cell of ``SET`` and prints the cell ids.
Sets:

- ``calibration``: the change-10 grid, every count varied one at a time around the base cell
  (n 5,000, p 100, 5 nodes, R 2, the tiny network, one member, one job), each cell twice: a
  resident-memory twin (``-rss``) and a traced twin (``-traced``, never read for time or RSS).
  ``joint_initial="network"`` (the estimator's default) and ``max_epochs=2``: the joint phase's
  memory is set by the shapes, the chunk rows and the kept state, all present from the first
  epoch, so epochs beyond the second change time, not the peak (the plan's grid varies counts,
  not epochs).  The default network runs at every n and at the widest T and R.
- ``smoke``: the base cell's two twins at n 2,000 (the runner's first step).
- ``time-r1``: change 11's time cell: R1 (n 100,000, p 100, L1), the default ``TDTransformer()``,
  ``joint_initial="network"``, the default 10 folds, ``n_jobs=1``, cold fit only, library thread
  defaults (``blas_threads`` unset, so torch uses every core), wall budget 6 h; with a sidecar, so
  the joint and recursion phases' walls are read apart (F3 targets the slower one).
- ``time-r1-repeat``: two more runs of the same cell (``-r2``, ``-r3``), only when the first reads
  within 15% of 1 h or of 4 h.
- ``pair10k``: the pin-against-branch wall pair at 10,000 (default route, default network, 10
  folds, one job, cold fit plus 3 warm repeats); run once from each tree (the route works on
  both: no ``sidecar``).

Every memory cell sets ``blas_threads`` unset as well, so torch runs as a user's would.
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTE = os.path.normpath(os.path.join(HERE, "..", "..", "..", "probes", "deep_route.py")) + ":build"
GB = 1024**3


def _spec(cell_id: str, data: dict, options: dict, *, learner: str = "L0", n_jobs: int = 1,
          repeats: int = 0, wall: int = 3 * 3600, budget: int = 13 * GB) -> dict:
    return {
        "cell_id": cell_id,
        "route": ROUTE,
        "data": {"family": "longitudinal", **data},
        "learner": learner,
        "route_options": options,
        "repeats": repeats,
        "n_jobs": n_jobs,
        "blas_threads": None,
        "catboost_threads": 4,
        "thread_limit": "default",
        "seed": 0,
        "wall_budget_s": wall,
        "memory_budget_bytes": budget,
        "max_memory_bytes": None,
        "plan": False,
        "poll_seconds": 0.2,
    }


def _calibration(base_n: int = 5000, smoke: bool = False) -> list[tuple[str, dict, dict, int]]:
    base = {"n": base_n, "p": 100, "nodes": 5, "R": 2, "network": "tiny", "members": 1, "jobs": 1}
    grid: list[dict] = []
    if smoke:
        grid.append(dict(base))
    else:
        for n in (2000, 5000, 10000, 30000):
            for network in ("tiny", "default"):
                grid.append(dict(base, n=n, network=network))
        grid += [dict(base, p=20), dict(base, p=400)]  # no 1,000-level cell: LongitudinalData refuses >50 levels
        grid += [dict(base, nodes=3), dict(base, nodes=8), dict(base, nodes=8, network="default")]
        grid += [dict(base, R=1), dict(base, R=4), dict(base, R=4, network="default")]
        grid += [dict(base, members=5), dict(base, jobs=4)]
    out = []
    for c in grid:
        name = (f"cal-n{c['n']}-p{c['p']}-T{c['nodes']}-R{c['R']}-"
                f"{c['network']}-m{c['members']}-j{c['jobs']}")
        data = {"n": c["n"], "p": c["p"], "nodes": c["nodes"]}
        options = {"network": c["network"], "max_epochs": 2, "n_networks": c["members"],
                   "regimens": c["R"], "joint_initial": "network"}
        out.append((name, data, options, c["jobs"]))
    return out


def cells(name: str, out_root: str) -> list[dict]:
    specs = []
    if name in ("calibration", "smoke"):
        for cell_id, data, options, jobs in _calibration(2000 if name == "smoke" else 5000, name == "smoke"):
            for twin in ("rss", "traced"):
                cid = f"{cell_id}-{twin}"
                opts = dict(options, sidecar=os.path.join(out_root, cid, "sidecar.jsonl"))
                if twin == "traced":
                    opts["traced"] = True
                specs.append(_spec(cid, data, opts, n_jobs=jobs))
    elif name in ("time-r1", "time-r1-repeat"):
        ids = ["time-r1"] if name == "time-r1" else ["time-r1-r2", "time-r1-r3"]
        for cid in ids:
            options = {"network": "default", "joint_initial": "network",
                       "sidecar": os.path.join(out_root, cid, "sidecar.jsonl")}  # phase walls for F3
            specs.append(_spec(cid, {"n": 100000, "p": 100}, options,
                               learner="L1", wall=6 * 3600))
    elif name == "pair10k":
        specs.append(_spec("pair10k", {"n": 10000, "p": 100}, {"network": "default", "joint_initial": "network"},
                           repeats=3, wall=4 * 3600))
    else:
        raise SystemExit(f"unknown set {name!r}")
    return specs


def main() -> None:
    name, out_root = sys.argv[1], os.path.abspath(sys.argv[2])
    for spec in cells(name, out_root):
        cell_dir = os.path.join(out_root, spec["cell_id"])
        os.makedirs(cell_dir, exist_ok=True)
        with open(os.path.join(cell_dir, "spec.json"), "w") as handle:
            json.dump(spec, handle, indent=1)
        print(spec["cell_id"])


if __name__ == "__main__":
    main()
