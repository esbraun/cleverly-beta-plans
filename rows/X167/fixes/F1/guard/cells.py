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
- ``smoke-plain``: the base cell at n 2,000 without a sidecar (runs on the pin too).
- ``heldout``: change 10's held-out cells and change 11's check cells (run after the
  implementation review; never in the fit; amendment A6).  ``heldout-1`` to ``heldout-4``
  split it across four machines: H1 the 10k cells and the 5k batch cell, H2 the R0
  default-network cells, H3 the tiny network along n and p at 100k and 300k, H4 the stacked
  initial (R1 learners) and R2.  ``heldout-5`` and ``heldout-6`` (amendment A7) hold A6 rule 4's
  replacement cells and rule 5's replications after the H1-H4 misses (H5 tiny network, H6 the
  default network).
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
HELD_SETS = {"heldout-1": "H1", "heldout-2": "H2", "heldout-3": "H3", "heldout-4": "H4",
             "heldout-5": "H5", "heldout-6": "H6"}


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
    base = {"n": base_n, "p": 100, "nodes": 5, "R": 2, "network": "tiny", "members": 1, "jobs": 1, "batch": None}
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
        # Design review: a second worker cell (the per-worker slope against the panel and helper
        # terms) and a training-batch cell (the activation term's batch branch; at the default
        # batch of 64 the no-grad forward chunk always binds).
        grid += [dict(base, n=30000, network="default", jobs=4), dict(base, network="default", batch=1024)]
    out = []
    for c in grid:
        name = (f"cal-n{c['n']}-p{c['p']}-T{c['nodes']}-R{c['R']}-"
                f"{c['network']}-m{c['members']}-j{c['jobs']}" + (f"-b{c['batch']}" if c["batch"] else ""))
        data = {"n": c["n"], "p": c["p"], "nodes": c["nodes"]}
        options = {"network": c["network"], "max_epochs": 2, "n_networks": c["members"],
                   "regimens": c["R"], "joint_initial": "network"}
        if c["batch"]:
            options["batch_size"] = c["batch"]
        out.append((name, data, options, c["jobs"]))
    return out


def _heldout() -> list[tuple[str, str, dict, dict, int, str, int]]:
    """Change 10's held-out cells (one per fitted count, off the grid) and change 11's check
    cells (amendment A6); never used in the fit.  Each entry names its machine (H1 to H4).
    Tiny-network cells keep two epochs, like the grid; default-network cells run the default
    epochs."""
    tiny = {"network": "tiny", "max_epochs": 2, "n_networks": 1, "regimens": 2, "joint_initial": "network"}
    default = {"network": "default", "n_networks": 1, "regimens": 2, "joint_initial": "network"}
    ens = {"network": "ensemble", "regimens": 2, "joint_initial": "network"}
    d = {"n": 10000, "p": 100, "nodes": 5}
    big = dict(d, n=100000)
    h = 3600
    return [
        # H1: 10k cells, one count off the grid each, and the network checks.
        ("H1", "held-n10000-p100-T6-R2-tiny", dict(d, nodes=6), tiny, 1, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R3-tiny", d, dict(tiny, regimens=3), 1, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R2-tiny-m3", d, dict(tiny, n_networks=3), 1, "L0", 3 * h),
        ("H1", "held-n10000-p300-T5-R2-tiny", dict(d, p=300), tiny, 1, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R2-tiny-j4", d, tiny, 4, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R2-tiny-f1", d, dict(tiny, n_folds=1), 1, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R2-tiny-f2", d, dict(tiny, n_folds=2), 1, "L0", 3 * h),
        ("H1", "held-n10000-p100-T5-R2-tiny-f2-j4", d, dict(tiny, n_folds=2), 4, "L0", 3 * h),
        ("H1", "held-n5000-p100-T5-R2-default-b256", dict(d, n=5000), dict(default, batch_size=256),
         1, "L0", 4 * h),
        ("H1", "held-n10000-p100-T5-R2-ensemble", d, ens, 1, "L0", 6 * h),
        ("H1", "held-n10000-p100-T5-R2-ensemble-f1", d, dict(ens, n_folds=1), 1, "L0", 6 * h),
        # H2: the default network at R0, one job and four.
        ("H2", "held-R0-default", big, default, 1, "L0", 8 * h),
        ("H2", "held-R0-default-j4", big, default, 4, "L0", 8 * h),
        # H3: the tiny network along n (R0 = 100k) and p at 100k.
        ("H3", "held-n100000-p100-T5-R2-tiny", big, tiny, 1, "L0", 6 * h),
        ("H3", "held-n100000-p20-T5-R2-tiny", dict(big, p=20), tiny, 1, "L0", 6 * h),
        ("H3", "held-n100000-p300-T5-R2-tiny", dict(big, p=300), tiny, 1, "L0", 6 * h),
        ("H3", "held-n300000-p100-T5-R2-tiny", dict(big, n=300000), tiny, 1, "L0", 8 * h),
        # H4: the stacked initial with the R1 learners, and R2 (memory only).
        ("H4", "held-R1-stack", big, dict(default, joint_initial="stack"), 1, "L1", 8 * h),
        ("H4", "held-R2-default", dict(big, p=300), default, 1, "L1", 8 * h),
        # A6 rule 4 replacements (amendment A7), written before the refit that joins the missed
        # cells: each replaces a missed cell at an untouched count; the 300k cell is fresh, so it
        # alone can extend n to 300k.  "-rep" cells are rule-5 replications (RSS twin only) of the
        # two held cells that read within 3% of a floor after the refit.
        ("H5", "held-n20000-p100-T5-R2-tiny-j4", dict(d, n=20000), tiny, 4, "L0", 3 * h),
        ("H5", "held-n50000-p300-T5-R2-tiny", dict(big, n=50000, p=300), tiny, 1, "L0", 6 * h),
        ("H5", "held-n300000-p150-T5-R2-tiny", dict(big, n=300000, p=150), tiny, 1, "L0", 8 * h),
        ("H5", "held-n10000-p100-T5-R2-tiny-f2-j4-rep", d, dict(tiny, n_folds=2), 4, "L0", 3 * h),
        # H6: the default-network replacement for R2 (p 300, R1 learners, at 50k) and the
        # rule-5 replication of the 5k batch cell.
        ("H6", "held-n50000-p300-T5-R2-default", dict(big, n=50000, p=300), default, 1, "L1", 8 * h),
        ("H6", "held-n5000-p100-T5-R2-default-b256-rep", dict(d, n=5000), dict(default, batch_size=256),
         1, "L0", 4 * h),
    ]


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
        if name == "calibration":
            # In-range epoch control (amendment A4): the default network at 10k with its default
            # epochs, RSS twin only; it is fitted like any calibration cell, and the thread checks
            # that its joint-phase reading sits with the two-epoch 10k default cell.
            cid = "cal-n10000-p100-T5-R2-default-m1-j1-full-rss"
            specs.append(_spec(cid, {"n": 10000, "p": 100, "nodes": 5},
                               {"network": "default", "n_networks": 1, "regimens": 2, "joint_initial": "network",
                                "sidecar": os.path.join(out_root, cid, "sidecar.jsonl")}, wall=6 * 3600))
    elif name == "smoke-plain":
        specs.append(_spec("smoke-plain", {"n": 2000, "p": 100, "nodes": 5},
                           {"network": "tiny", "max_epochs": 2, "joint_initial": "network"}))
    elif name == "heldout" or name in HELD_SETS:
        # heldout-1 .. heldout-4 run on four machines (H1 to H4); "heldout" is all of them.
        for machine, cell_id, data, options, jobs, learner, wall in _heldout():
            if name != "heldout" and HELD_SETS[name] != machine:
                continue
            for twin in ("rss", "traced"):
                # Traced twins wherever they run in minutes (every tiny-network cell, any n); the
                # default network, the ensemble and the stack keep the RSS twin only, except the
                # 5k batch cell, which tests the activation term in both readings.
                slow = options["network"] != "tiny" and "-b256" not in cell_id
                rep = cell_id.endswith("-rep")
                if twin == "traced" and (slow or rep or jobs > 1 and data["n"] >= 100000):
                    continue
                cid = f"{cell_id}-{twin}"
                opts = dict(options, sidecar=os.path.join(out_root, cid, "sidecar.jsonl"))
                if twin == "traced":
                    opts["traced"] = True
                specs.append(_spec(cid, data, opts, n_jobs=jobs, learner=learner, wall=wall))
    elif name in ("time-r1", "time-r1-repeat"):
        ids = ["time-r1"] if name == "time-r1" else ["time-r1-r2", "time-r1-r3"]
        for cid in ids:
            options = {"network": "default", "joint_initial": "network",
                       "sidecar": os.path.join(out_root, cid, "sidecar.jsonl")}  # phase walls for F3
            specs.append(_spec(cid, {"n": 100000, "p": 100}, options,
                               learner="L1", wall=6 * 3600))
    elif name == "pair10k":
        specs.append(_spec("pair10k", {"n": 10000, "p": 100}, {"network": "default", "joint_initial": "network"},
                           repeats=3, wall=8 * 3600))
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
