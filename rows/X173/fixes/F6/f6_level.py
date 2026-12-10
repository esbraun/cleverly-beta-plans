"""X173-F6 level study: false-fail rate of the generated-outcome readings on non-Gaussian processes.

Declared in rows/X173/fixes/F6/plan.md. Each run draws fresh data from ``_law``, fits a correctly
specified pipeline, runs one generated test at 400 draws on the default bands, and records the
verdict, the three readings, and every draw's estimate and reported standard error, so the
variance decomposition and the mutation control are computed offline from the record.

Usage: python -I f6_level.py CELL K [WORKERS]
Appends to $F6_OUT/f6_<CELL>.jsonl (default ./out), resumes from the k already written.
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
OUT = Path(os.environ.get("F6_OUT", HERE / "out"))
SEED0 = 174_000_000  # X173 probes used 173_000_000-173_899_999
DRAWS = 400
CELLS = {
    # name: (index, n, kind, cross_fit, fit kwargs, test, process expression)
    "A0_sim_gauss": (0, 1000, "gaussian", False, {}, "simulated_outcome", None),
    "G1_dummy_binary": (1, 1000, "binary", False, {}, "dummy_outcome",
                        "BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)"),
    "G2_dummy_binary_n4000": (2, 4000, "binary", False, {}, "dummy_outcome",
                              "BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)"),
    "K1_sim_binary_flat": (3, 1000, "binary", False, {}, "simulated_outcome",
                           "BernoulliAdjustmentOutcome(adjustment_scale=0.0)"),
    "P1_plasmode_binary": (4, 1000, "binary", False, {}, "plasmode", "BernoulliAdjustmentOutcome()"),
    "H1_sim_bounded_cf_flat": (5, 1000, "gaussian", True, {"q_bounds": (-5.0, 5.0)}, "simulated_outcome",
                               "BoundedAdjustmentOutcome(adjustment_scale=0.0)"),
    "H2_sim_bounded_cf_flat_n4000": (6, 4000, "gaussian", True, {"q_bounds": (-5.0, 5.0)},
                                     "simulated_outcome", "BoundedAdjustmentOutcome(adjustment_scale=0.0)"),
    "J1_dummy_bounded_cf": (7, 1000, "gaussian", True, {"q_bounds": (-5.0, 5.0)}, "dummy_outcome",
                            "BoundedAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)"),
}


def one(args):
    name, k = args
    warnings.simplefilter("ignore")
    import cleverly.validation as cv
    from _law import fit, frame

    idx, n, kind, cf, kw, test, proc = CELLS[name]
    seed = SEED0 + idx * 100_000 + k
    f = frame(n, seed, kind=kind, bounded=bool(kw.get("q_bounds")))
    r = fit(f, kind=kind, cross_fit=cf, seed=seed, **kw)
    opts = {}
    if proc is not None:
        # The plasmode takes its process through ``simulated_outcome``.
        opts["dummy_outcome" if test == "dummy_outcome" else "simulated_outcome"] = eval(proc, vars(cv))
    rep = r.diagnostics.refute(tests=(test,), n_replicates=DRAWS, random_state=seed, **opts)
    t = rep[test]
    return {
        "k": k, "seed": seed, "passed": t.passed, "rung": t.rung, "n_failed": t.n_failed,
        "truth": t.declared_effect,
        "readings": [
            {"name": b.name, "est": b.estimate, "lo": b.lower, "hi": b.upper, "inside": b.inside}
            for b in t.readings
        ],
        "values": [float(v) for v in t.values],
        "se": [float(s) for s in t.standard_errors],
    }


def main():
    name, kk = sys.argv[1], int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else (os.cpu_count() or 1)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"f6_{name}.jsonl"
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
    print(f"{name} runs {len(rows)} fail {fails} rate {fails / max(len(rows), 1):.3f}")


if __name__ == "__main__":
    main()
