"""X137 part 3: route-level equivalence of X165's routes, base against candidate.

usage:
    route_eq.py run OUT_JSON            # from a cleverly-tmle worktree, PYTHONPATH=<worktree>/src
    route_eq.py compare BASE_JSON CAND_JSON

``run`` fits each case below once (X165's routes, ``external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py``, learner set
L0, the harness's seeded data) and stores every number of ``result.to_frame()`` as
``float.hex`` strings, plus a SHA-256 of the numeric block.  Cases already in OUT_JSON are skipped,
so a relaunch resumes.  BLAS threads come from the environment: the brief runs the file once with
every pool pinned to one thread and once at 4 threads (each arm against its own base); ``run``
records the five thread variables and threadpoolctl's pools and refuses to start unless all of
them equal ``X137_THREADS`` (default 1).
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
sys.path.insert(0, f"{PLANS}/external-review/library-audit-2026-12-06/evidence/X165/probes")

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
#: Full-width cases.  L0 reads only the first five design columns, so the cases above cannot see
#: a change in a later column; ``"full": True`` swaps in the same least squares / logistic
#: learners on every column.  ``"markov": 1`` fits blip on the container restricted to Markov
#: order 1; ``ltmle3`` is LTMLE with node A1 recoded to three levels (0, 1, 2), static regimes.
CASES += [
    (route, data, opts, n, p)
    for n, p in ((3_000, 30), (40_000, 12))
    for route, data, opts in (
        ("blip", {"censoring": True}, {"full": True}),
        ("blip", {"censoring": False}, {"full": True, "markov": 1}),
        ("snmm", {"censoring": False}, {"full": True}),
        ("learned", {"nodes": 3}, {"full": True}),
        ("separable", {"family": "discrete_survival"}, {"intervals": 20, "full": True}),
        ("ltmle3", {"censoring": True}, {"full": True}),
    )
]
if os.environ.get("X137_SMOKE"):
    CASES = [c[:3] + (2_000, 20) for c in CASES[-6:]]

#: The thread pools a run must have; ``run`` records them and refuses a mismatch.
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")

def key(case) -> str:
    route, data, opts, n, p = case
    return f"{route} {json.dumps(data, sort_keys=True)} {json.dumps(opts, sort_keys=True)} {n}x{p}"


def check_threads(out: dict, want: str) -> None:
    """Record the thread variables and threadpoolctl's view, and refuse a mismatch."""
    from threadpoolctl import threadpool_info

    env = {v: os.environ.get(v) for v in THREAD_VARS}
    bad = {v: x for v, x in env.items() if x != want}
    pools = [{"api": i.get("internal_api"), "threads": i.get("num_threads")} for i in threadpool_info()]
    if bad or any(p_["threads"] != int(want) for p_ in pools):
        sys.exit(f"thread pins are not all {want}: env {bad}, pools {pools}")
    seen = out.setdefault("_threads", {"env": env, "pools": pools})
    if seen["env"] != env:
        sys.exit(f"this file was started under {seen['env']}, now {env}")


def _ltmle3(ctx, opts):
    """LTMLE with node A1 recoded to three levels, static regimes all-0 and all-2 on A1."""
    import numpy as np

    from cleverly.longitudinal import LTMLE

    frame = ctx.frame.copy()
    design = dict(ctx.truth.design)
    a1 = design["treatment"][1]
    rng = np.random.default_rng(2024)
    lift = rng.random(len(frame)) < 0.5
    frame[a1] = np.where(frame[a1].notna() & (frame[a1] == 1) & lift, 2.0, frame[a1])
    k = len(design["treatment"])
    regimens = {"low": [0] * k, "high": [1, 2] + [1] * (k - 2)}
    est = LTMLE(regimens=regimens, outcome_learner=ctx.outcome_learner(binary=True),
                pseudo_learner=ctx.learner_for(False), treatment_learner=ctx.treatment_learner(),
                censoring_learner=ctx.learner_for(True), random_state=ctx.random_state,
                n_jobs=ctx.n_jobs)
    return lambda: est.fit(frame, **design)


def run(path: str) -> None:
    import numpy as np

    import x165_routes
    from harness import data as hdata
    from harness.learners import L0Classifier, L0Regressor, learner_set
    from harness.routes import Context

    warnings.simplefilter("ignore")
    out = json.load(open(path)) if os.path.exists(path) else {}
    check_threads(out, os.environ.get("X137_THREADS", "1"))
    for case in CASES:
        k = key(case)
        if k in out:
            continue
        route, data, opts, n, p = case
        try:
            data = dict(data)
            family = data.pop("family", "longitudinal")
            frame, truth = hdata.make(family, n=n, p=p, n_truth=20_000, **data)
            learners = learner_set("L0")
            if opts.get("full"):
                reg, cls = L0Regressor(columns=10**9), L0Classifier(columns=10**9)
                learners = {"outcome_regression": reg, "outcome_classification": cls,
                            "treatment": cls, "regression": reg, "classification": cls}
            ctx = Context(frame=frame, truth=truth, learners=learners, options=dict(opts))
            if route == "ltmle3":
                fit, report = _ltmle3(ctx, opts), (lambda r: (str(r.summary()), r.to_frame())[1])
            else:
                work = getattr(x165_routes, route)(ctx)
                fit, report = work.fit, work.report
                if opts.get("markov") is not None:
                    from cleverly.longitudinal import LongitudinalData

                    design = dict(truth.design)
                    container = LongitudinalData.from_frame(frame, **design).with_markov_order(opts["markov"])
                    from cleverly.longitudinal import BlipProjection

                    bp = BlipProjection(outcome_learner=ctx.outcome_learner(binary=True),
                                        pseudo_learner=ctx.learner_for(False),
                                        treatment_learner=ctx.treatment_learner(),
                                        censoring_learner=ctx.learner_for(True),
                                        random_state=ctx.random_state, n_jobs=ctx.n_jobs)
                    fit = lambda: bp.fit(container)  # noqa: E731
            table = report(fit())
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
    report = [{"threads": {"base": base.get("_threads"), "cand": cand.get("_threads")}}]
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
