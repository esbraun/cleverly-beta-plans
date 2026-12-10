"""X137 part 3: route-level equivalence of X165's routes, base against candidate.

usage:
    route_eq.py run OUT_JSON            # from a cleverly-tmle worktree, PYTHONPATH=<worktree>/src
    route_eq.py compare BASE_JSON CAND_JSON

``run`` fits each case below once (X165's routes, ``rows/X165/probes/x165_routes.py``, learner set
L0, the harness's seeded data) and stores every number of ``result.to_frame()`` as
``float.hex`` strings, plus a SHA-256 of the numeric block.  Cases already in OUT_JSON are skipped,
so a relaunch resumes.  BLAS threads come from the environment: the brief runs the file once with
every pool pinned to one thread and once at 4 threads (each arm against its own base).
``compare`` prints, per case, ``bitwise`` and the largest absolute difference.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import warnings

PLANS = "/home/user/cleverly-beta-plans"
sys.path.insert(0, f"{PLANS}/external-review/library-audit-2026-12-06")
sys.path.insert(0, f"{PLANS}/rows/X165/probes")

#: (route, data family keywords, route options, n, p).  Blip with 5 declared features stresses
#: the projection design; learned at 3 nodes and censored blip are the variants X165 named.
CASES = [
    (route, data, opts, n, p)
    for n, p in ((3_000, 30), (40_000, 12), (20_000, 100))
    for route, data, opts in (
        ("blip", {"censoring": False}, {}),
        ("blip", {"censoring": True}, {}),
        ("blip", {"censoring": False}, {"features": 5}),
        ("snmm", {"censoring": False}, {}),
        ("snmm", {"censoring": False}, {"features": 5}),
        ("learned", {"nodes": 2}, {}),
        ("learned", {"nodes": 3}, {}),
        ("separable", {"family": "discrete_survival"}, {"intervals": 20}),
    )
]


def key(case) -> str:
    route, data, opts, n, p = case
    return f"{route} {json.dumps(data, sort_keys=True)} {json.dumps(opts, sort_keys=True)} {n}x{p}"


def run(path: str) -> None:
    import numpy as np

    import x165_routes
    from harness import data as hdata
    from harness.learners import learner_set
    from harness.routes import Context

    warnings.simplefilter("ignore")
    out = json.load(open(path)) if os.path.exists(path) else {}
    for case in CASES:
        k = key(case)
        if k in out:
            continue
        route, data, opts, n, p = case
        data = dict(data)
        family = data.pop("family", "longitudinal")
        frame, truth = hdata.make(family, n=n, p=p, **data)
        ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options=dict(opts))
        work = getattr(x165_routes, route)(ctx)
        try:
            table = work.report(work.fit())
            numbers = table.select_dtypes("number").to_numpy(dtype=float)
            entry = {
                "sha256": hashlib.sha256(np.ascontiguousarray(numbers).tobytes()).hexdigest(),
                "columns": list(table.select_dtypes("number").columns),
                "values": [[float(v).hex() for v in row] for row in numbers],
                "labels": table.select_dtypes(exclude="number").astype(str).to_numpy().tolist(),
            }
        except Exception as exc:  # recorded, compared like a value
            entry = {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}
        out[k] = entry
        json.dump(out, open(path, "w"), indent=0)
        print(k, entry.get("sha256", entry.get("error"))[:24], flush=True)
    print("ROUTEDONE", flush=True)


def compare(base_path: str, cand_path: str) -> None:
    base, cand = json.load(open(base_path)), json.load(open(cand_path))
    report = []
    for case in CASES:
        k = key(case)
        a, b = base.get(k), cand.get(k)
        if a is None or b is None:
            report.append({"case": k, "missing": [s for s, e in (("base", a), ("cand", b)) if e is None]})
            continue
        if "error" in a or "error" in b or a["columns"] != b["columns"] or a["labels"] != b["labels"]:
            same = a == b
            report.append({"case": k, "bitwise": same, "flip": not same,
                           "base_error": a.get("error"), "cand_error": b.get("error")})
            continue
        va = [[float.fromhex(v) for v in row] for row in a["values"]]
        vb = [[float.fromhex(v) for v in row] for row in b["values"]]
        worst = 0.0
        for ra, rb in zip(va, vb):
            for x, y in zip(ra, rb):
                if x == x or y == y:  # skip NaN on both sides
                    worst = max(worst, abs(x - y)) if (x == x and y == y) else float("inf")
        report.append({"case": k, "bitwise": a["sha256"] == b["sha256"], "max_abs_diff": worst})
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.path.insert(0, ".")
        run(sys.argv[2])
    else:
        compare(sys.argv[2], sys.argv[3])
