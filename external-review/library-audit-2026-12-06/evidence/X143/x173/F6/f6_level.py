"""X173-F6 level study: false-fail rate of the generated-outcome readings on non-Gaussian processes.

Declared in external-review/library-audit-2026-12-06/evidence/X143/x173/F6/plan.md. Two modes:

* ``primary``: each run draws fresh data from ``_law``, fits the declared pipeline, runs one generated
  test at 400 draws on the default bands, and records the verdict, the readings, and every draw's
  estimate and reported standard error (the offline injection controls need them).
* ``nested``: each of 40 designs draws data and fits once, then runs the same test under 20 refute
  seeds on that one fit. Each record holds the per-seed log SE ratio, its delta variance and the
  verdict, so the analysis can split the run-to-run spread of the log ratio into a within-design
  part (does the reported interval match the seed-to-seed spread on one design?) and a
  between-design part (does the ratio itself move with the design?).

Seed streams (all distinct; X173 probes used 173_000_000-173_899_999):
  primary run k of cell i        174_000_000 + 100_000 i + k              (k < 3_200)
  nested design d of cell i      174_000_000 + 100_000 i + 50_000 + d     (d < 40)
  nested refute seed j           175_500_000 + 10_000 i + 100 d + j       (j < 20)
  A0 spare anchor stream         175_700_000 + k                          (used only on anchor failure)
  fix confirmation stream        175_800_000 + 10_000 i + k               (declared by the fix review)
  analysis bootstrap, injection  175_990_001 and up                       (f6_analyze.py)
The primary block (i <= 12) spans 174_000_000-175_203_199, so every other stream starts above it.
One integer per primary run seeds the data, the folds and the refute (its child seeds are hashed
from it by ``_generated_child_seeds``), so the three never share a stream position.

Usage: python -I f6_level.py CELL MODE N [WORKERS]   (MODE primary|nested|spare; N = runs or designs)
Appends to $F6_OUT/f6_<CELL>[_nested|_spare].jsonl (default ./out), resumes from the keys written.
"""

import json
import math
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
SEED0 = 174_000_000
NESTED0 = 175_500_000
SPARE0 = 175_700_000
DRAWS = 400
NESTED_SEEDS = 20
BOUNDS = {"q_bounds": (-5.0, 5.0)}
RARE = -3.4  # frame intercept: prevalence about 0.05 under the binary law
RARE_PROC = round(math.log(0.05 / 0.95), 4)  # dummy process intercept logit(0.05)


def cell(i, n, kind, cf, test, proc, *, fit=None, estimand=None, intercept=-0.2):
    return {"i": i, "n": n, "kind": kind, "cf": cf, "test": test, "proc": proc,
            "fit": fit or {}, "estimand": estimand, "intercept": intercept}


B0 = "BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)"
CELLS = {
    "A0_sim_gauss": cell(0, 1000, "gaussian", False, "simulated_outcome", None),
    "G1_dummy_binary": cell(1, 1000, "binary", False, "dummy_outcome", B0),
    "G2_dummy_binary_n4000": cell(2, 4000, "binary", False, "dummy_outcome", B0),
    "K1_sim_binary_flat": cell(3, 1000, "binary", False, "simulated_outcome",
                               "BernoulliAdjustmentOutcome(adjustment_scale=0.0)"),
    "P1_plasmode_binary": cell(4, 1000, "binary", False, "plasmode", "BernoulliAdjustmentOutcome()"),
    "H1_sim_bounded_cf_flat": cell(5, 1000, "gaussian", True, "simulated_outcome",
                                   "BoundedAdjustmentOutcome(adjustment_scale=0.0)", fit=BOUNDS),
    "H2_sim_bounded_cf_flat_n4000": cell(6, 4000, "gaussian", True, "simulated_outcome",
                                         "BoundedAdjustmentOutcome(adjustment_scale=0.0)", fit=BOUNDS),
    "J1_dummy_bounded_cf": cell(7, 1000, "gaussian", True, "dummy_outcome",
                                "BoundedAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)", fit=BOUNDS),
    "G3_dummy_binary_rare": cell(8, 1000, "binary", False, "dummy_outcome",
                                 f"BernoulliAdjustmentOutcome(intercept={RARE_PROC}, effect=0.0, "
                                 "adjustment_scale=0.0)", intercept=RARE),
    "G4_dummy_binary_cf": cell(9, 1000, "binary", True, "dummy_outcome", B0),
    "B1_plasmode_bounded_cf": cell(10, 1000, "gaussian", True, "plasmode",
                                   "BoundedAdjustmentOutcome(adjustment_scale=0.0)", fit=BOUNDS),
    "R1_dummy_binary_rr": cell(11, 1000, "binary", False, "dummy_outcome", B0, estimand=("RiskRatio", "rr")),
    "T1_dummy_binary_att": cell(12, 1000, "binary", False, "dummy_outcome", B0, estimand=("ATT", "att")),
}
NESTED_CELLS = ("A0_sim_gauss", "G1_dummy_binary", "K1_sim_binary_flat", "P1_plasmode_binary",
                "H1_sim_bounded_cf_flat", "J1_dummy_bounded_cf", "B1_plasmode_bounded_cf")


def _fit(c, seed):
    import cleverly
    from _law import fit, frame

    f = frame(c["n"], seed, kind=c["kind"], bounded=bool(c["fit"].get("q_bounds")), intercept=c["intercept"])
    est = getattr(cleverly, c["estimand"][0])() if c["estimand"] else None
    return fit(f, kind=c["kind"], cross_fit=c["cf"], seed=seed, estimand=est, **c["fit"])


def _refute(c, r, seed):
    import cleverly.validation as cv

    opts = {"estimand": c["estimand"][1]} if c["estimand"] else {}
    if c["proc"] is not None:
        # The plasmode takes its process through ``simulated_outcome``.
        key = "dummy_outcome" if c["test"] == "dummy_outcome" else "simulated_outcome"
        opts[key] = eval(c["proc"], vars(cv))
    return r.diagnostics.refute(tests=(c["test"],), n_replicates=DRAWS, random_state=seed, **opts)[c["test"]]


def _readings(t):
    return [{"name": b.name, "est": b.estimate, "lo": b.lower, "hi": b.upper, "inside": b.inside}
            for b in t.readings]


def log_ratio_and_var(values, se):
    """The SE-ratio reading on the log scale and its delta variance, as ``_readings.band_readings``."""
    import numpy as np

    psi, s = np.asarray(values, float), np.asarray(se, float)
    m = s.mean()
    d2 = (psi - psi.mean()) ** 2
    v = d2.mean()
    influence = (s - m) / m - (d2 - v) / (2.0 * v)
    return math.log(m / psi.std(ddof=1)), float(influence.var(ddof=1)) / len(psi)


def log_scale(c):
    """Ratio estimands read on the log scale: ``values`` are ratios, ``standard_errors`` log-scale SEs."""
    return bool(c["estimand"]) and c["estimand"][1] in ("rr", "or")


def reading_values(c, values):
    return [math.log(v) for v in values] if log_scale(c) else list(values)


def _primary(name, k, seed):
    c = CELLS[name]
    t = _refute(c, _fit(c, seed), seed)
    return {"k": k, "seed": seed, "passed": t.passed, "rung": t.rung, "n_failed": t.n_failed,
            "log_scale": log_scale(c),
            "truth": t.declared_effect, "readings": _readings(t),
            "values": [float(v) for v in t.values], "se": [float(s) for s in t.standard_errors]}


def one(args):
    name, mode, k = args
    warnings.simplefilter("ignore")
    c = CELLS[name]
    try:
        if mode == "primary":
            return _primary(name, k, SEED0 + 100_000 * c["i"] + k)
        if mode == "spare":
            return _primary(name, k, SPARE0 + k)
        dseed = SEED0 + 100_000 * c["i"] + 50_000 + k
        r = _fit(c, dseed)
        seeds = []
        for j in range(NESTED_SEEDS):
            rseed = NESTED0 + 10_000 * c["i"] + 100 * k + j
            t = _refute(c, r, rseed)
            lr, var = log_ratio_and_var(reading_values(c, t.values), t.standard_errors)
            seeds.append({"j": j, "seed": rseed, "passed": t.passed, "rung": t.rung, "log_ratio": lr,
                          "log_recorded": math.log(next(b.estimate for b in t.readings if b.name == "se_ratio")),
                          "delta_var": var, "readings": _readings(t)})
        return {"k": k, "seed": dseed, "seeds": seeds}
    except Exception as exc:  # recorded, never retried silently: the analysis reports every one
        return {"k": k, "error": f"{type(exc).__name__}: {exc}"}


def main():
    name, mode, kk = sys.argv[1], sys.argv[2], int(sys.argv[3])
    if name not in CELLS or mode not in ("primary", "nested", "spare"):
        raise SystemExit(f"unknown cell or mode: {name} {mode}")
    if mode == "nested" and name not in NESTED_CELLS:
        raise SystemExit(f"{name} has no nested sub-study")
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else (os.cpu_count() or 1)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (f"f6_{name}.jsonl" if mode == "primary" else f"f6_{name}_{mode}.jsonl")
    done = set()
    if path.exists():
        done = {json.loads(line)["k"] for line in path.read_text().splitlines() if line.strip()}
    todo = [(name, mode, k) for k in range(kk) if k not in done]
    with Pool(workers) as pool, path.open("a") as fh:
        for row in pool.imap_unordered(one, todo):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    errors = sum("error" in r for r in rows)
    if mode == "nested":
        print(f"{name} nested designs {len(rows)} errors {errors}")
        return
    fails = sum(r.get("passed") is False for r in rows)
    print(f"{name} {mode} runs {len(rows)} fail {fails} errors {errors} rate {fails / max(len(rows), 1):.3f}")


if __name__ == "__main__":
    main()
