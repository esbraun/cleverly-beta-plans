"""X137 part 3: direct witness of the history designs, base against candidate.

usage:
    design_eq.py run OUT_JSON            # from a cleverly-tmle worktree, PYTHONPATH=<worktree>/src
    design_eq.py compare BASE_JSON CAND_JSON

The route-level file (``route_eq.py``) fits learner set L0, which reads only the first five design
columns, so it cannot see a change in a later column.  This file hashes the designs themselves.
On the harness's longitudinal law (censored, 5 nodes) at 20k x 30 and 40k x 12, full history and
Markov order 1, it records for every node t the SHA-256 (with shape, dtype and memory order) of

- ``history_design(t)``, ``history_design(t, include_current=True)``, and the treated-arm design
  ``history_design(t, treatment=[1] * T)``;
- ``history_design(t)[idx]`` for a sorted and an unsorted row index;
- ``covariate_history(t)``;
- ``from_node(t)``: the mask, the sub-panel's baseline block and its first- and last-node history designs.

Cases already in OUT_JSON are skipped, so a relaunch resumes.  ``compare`` requires every hash to
match.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import warnings

PLANS = "/home/user/cleverly-beta-plans"
sys.path.insert(0, f"{PLANS}/external-review/library-audit-2026-12-06")

CASES = [(n, p, markov) for n, p in ((20_000, 30), (40_000, 12)) for markov in (None, 1)]
if os.environ.get("X137_SMOKE"):
    CASES = [(2_000, 20, None), (2_000, 20, 1)]


def key(case) -> str:
    n, p, markov = case
    return f"{n}x{p} markov={markov}"


def digest(a) -> dict:
    import numpy as np

    a = np.asarray(a)
    order = "C" if a.flags.c_contiguous else ("F" if a.flags.f_contiguous else "A")
    return {
        "sha256": hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest(),
        "shape": list(a.shape),
        "dtype": str(a.dtype),
        "order": order,
    }


def _try(fn):
    try:
        return digest(fn())
    except Exception as exc:  # recorded, compared like a value
        return {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}


def witness(n: int, p: int, markov) -> dict:
    import numpy as np

    from cleverly.longitudinal import LongitudinalData
    from harness import data as hdata

    frame, truth = hdata.make("longitudinal", n=n, p=p, censoring=True, n_truth=20_000)
    design = dict(truth.design)
    data = LongitudinalData.from_frame(frame, **design)
    if markov is not None:
        data = data.with_markov_order(markov)
    rng = np.random.default_rng(7)
    out: dict = {"n_times": data.n_times}
    for t in range(1, data.n_times + 1):
        full = data.history_design(t)
        m = full.shape[0]
        sorted_idx = np.sort(rng.choice(m, size=m // 3, replace=False))
        unsorted_idx = rng.permutation(m)[: m // 3]
        node: dict = {
            "history": digest(full),
            "history_current": _try(lambda: data.history_design(t, include_current=True)),
            "history_treated": _try(lambda: data.history_design(t, treatment=[1] * data.n_times)),
            "rows_sorted": digest(full[sorted_idx]),
            "rows_unsorted": digest(full[unsorted_idx]),
            "covariate_history": _try(lambda: data.covariate_history(t)),
        }
        del full
        try:
            sub, mask = data.from_node(t)
            node["from_node_mask"] = digest(mask)
            node["from_node_baseline"] = _try(lambda: sub.baseline)
            node["from_node_history1"] = _try(lambda: sub.history_design(1))
            node["from_node_history_last"] = _try(lambda: sub.history_design(sub.n_times))
            node["from_node_n_times"] = sub.n_times
            del sub
        except Exception as exc:
            node["from_node_error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
        out[f"t{t}"] = node
    return out


def run(path: str) -> None:
    warnings.simplefilter("ignore")
    out = json.load(open(path)) if os.path.exists(path) else {}
    for case in CASES:
        k = key(case)
        if k in out:
            continue
        try:
            entry = witness(*case)
        except Exception as exc:
            entry = {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}
        out[k] = entry
        json.dump(out, open(path, "w"), indent=0)
        print(k, "error" if "error" in entry else "ok", flush=True)
    print("DESIGNDONE", flush=True)


def compare(base_path: str, cand_path: str) -> None:
    base, cand = json.load(open(base_path)), json.load(open(cand_path))
    report = []
    for case in CASES:
        k = key(case)
        a, b = base.get(k), cand.get(k)
        if a is None or b is None:
            report.append({"case": k, "missing": [s for s, e in (("base", a), ("cand", b)) if e is None]})
            continue
        diffs = []
        for t in sorted(set(a) | set(b)):
            if a.get(t) != b.get(t):
                if isinstance(a.get(t), dict) and isinstance(b.get(t), dict):
                    diffs += [f"{t}.{f}" for f in sorted(set(a[t]) | set(b[t])) if a[t].get(f) != b[t].get(f)]
                else:
                    diffs.append(t)
        errors = sorted({f"{t}.{f}" for t, node in a.items() if isinstance(node, dict)
                         for f, v in node.items() if isinstance(v, dict) and "error" in v})
        report.append({"case": k, "bitwise": not diffs, "differs": diffs, "base_errors": errors})
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.path.insert(0, ".")
        run(sys.argv[2])
    else:
        compare(sys.argv[2], sys.argv[3])
