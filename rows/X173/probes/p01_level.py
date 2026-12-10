"""X173 p01: level of the generated-outcome tests on correctly specified pipelines.

Promise (UG refutation.md, EquivalenceBands docstring): at 400 draws a calibrated estimator
passes all three readings with probability at least 0.90; "a sound analysis still fails one of
the three numbers by chance in roughly one run of fifteen". Each run draws fresh data from
``_law``, fits a correctly specified pipeline, and runs one generated test at 400 draws.

Usage: python -I p01_level.py CONFIG K [WORKERS]   (appends to results/p01_<CONFIG>.jsonl, resumes)
"""

import json
import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / "results"
SEED0 = 173_000_000  # outside earlier study ranges (0-1e6, 8.1e6-8.100601e6, 9.1e6-1e7)
CONFIGS = {
    # name: (index, n, kind, cross_fit, fit kwargs, test, process expression)
    "A_sim_gauss": (0, 1000, "gaussian", False, {}, "simulated_outcome", None),
    "B_dummy_gauss": (1, 1000, "gaussian", False, {}, "dummy_outcome", None),
    "C_plasmode_gauss": (2, 1000, "gaussian", False, {}, "plasmode", None),
    "D_sim_binary": (3, 1000, "binary", False, {}, "simulated_outcome", "BernoulliAdjustmentOutcome()"),
    "E_sim_bounded_cf": (4, 1000, "gaussian", True, {"q_bounds": (-5.0, 5.0)}, "simulated_outcome",
                         "BoundedAdjustmentOutcome()"),
    "F_sim_gauss_n200": (5, 200, "gaussian", False, {}, "simulated_outcome", None),
    "G_dummy_binary": (6, 1000, "binary", False, {}, "dummy_outcome",
                       "BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)"),
    # Control for E (findings review 1 item 3): the bounded process with no covariate part, so a
    # linear outcome learner is not misspecified for the generated mean.
    "H_sim_bounded_cf_flat": (7, 1000, "gaussian", True, {"q_bounds": (-5.0, 5.0)}, "simulated_outcome",
                              "BoundedAdjustmentOutcome(adjustment_scale=0.0)"),
}


def one(args):
    name, k = args
    warnings.simplefilter("ignore")
    import cleverly.validation as cv
    from _law import fit, frame

    idx, n, kind, cf, kw, test, proc = CONFIGS[name]
    seed = SEED0 + idx * 100_000 + k
    f = frame(n, seed, kind=kind, bounded=bool(kw.get("q_bounds")))
    r = fit(f, kind=kind, cross_fit=cf, seed=seed, **kw)
    opts = {}
    if proc is not None:
        opts["dummy_outcome" if test == "dummy_outcome" else "simulated_outcome"] = eval(proc, vars(cv))
    rep = r.diagnostics.refute(tests=(test,), n_replicates=400, random_state=seed, **opts)
    t = rep[test]
    return {
        "k": k, "seed": seed, "passed": t.passed, "rung": t.rung, "n_failed": t.n_failed,
        "readings": [
            {"name": b.name, "est": b.estimate, "lo": b.lower, "hi": b.upper, "inside": b.inside,
             "carries": b.carries_verdict}
            for b in t.readings
        ],
    }


def main():
    name, kk = sys.argv[1], int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    OUT.mkdir(exist_ok=True)
    path = OUT / f"p01_{name}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(line)["k"] for line in path.read_text().splitlines() if line.strip()}
    todo = [(name, k) for k in range(kk) if k not in done]
    with Pool(workers) as pool, path.open("a") as fh:
        for row in pool.imap_unordered(one, todo):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    fails = sum(r["passed"] is False for r in rows)
    print(name, "runs", len(rows), "fail", fails, "rate", round(fails / len(rows), 3),
          "passed values", sorted({str(r["passed"]) for r in rows}))
    for j, rd in enumerate(rows[0]["readings"]):
        out = sum(not r["readings"][j]["inside"] for r in rows)
        print("  ", rd["name"], "not inside", out)


if __name__ == "__main__":
    main()
