"""X173 p02: power against each test's documented alternative (deliberate-mutation controls).

Generated tests (UG refutation.md): a pipeline that does not recover the declared effect fails
the bias band; one whose standard error misstates the spread fails the SE ratio or coverage.
  M1  outcome and propensity learners both constant (DummyRegressor / DummyClassifier) on a
      strongly confounded law (pcoef=(0.8, 0.8)): confounding left in, bias must fail.
  M2  in-sample random forests for both nuisances (no cross-fitting): influence-curve SE too
      small, SE ratio / coverage must fail.
Reassignment (TR validation-methods.md, X130 A3): P-mis on L1 at n=1000 is detected in 27 of
30 samples; its ``passed`` is False or None, never True. Fresh seeds, the study's own law and
pipeline code.

Usage: python -I p02_power.py MODE K [WORKERS]  -> results/p02_<MODE>.jsonl (resumes)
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
sys.path.insert(0, "/home/user/cleverly-tmle")
OUT = HERE.parent / "results"
SEED0 = 173_500_000
MODES = {"M1_sim": 0, "M1_plasmode": 1, "M2_sim": 2, "M2_dummy": 3, "M2_plasmode": 4, "R_pmis": 5}


def _learners(mode):
    from sklearn.dummy import DummyClassifier, DummyRegressor
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

    if mode.startswith("M1"):
        return DummyRegressor(), DummyClassifier(strategy="prior")
    return (RandomForestRegressor(n_estimators=100, min_samples_leaf=1, random_state=0),
            RandomForestClassifier(n_estimators=100, min_samples_leaf=1, random_state=0))


def one(args):
    mode, k, draws = args
    warnings.simplefilter("ignore")
    seed = SEED0 + MODES[mode] * 100_000 + k
    if mode == "R_pmis":
        from tests.studies import _learner_assessment_laws as laws
        from cleverly.validation import ReassignmentLaw

        f = laws.draw_law("L1", 1000, seed)
        r = laws.fit("L1", "P-mis", f, seed)
        rep = r.diagnostics.refute(tests=("reassignment",), n_replicates=draws,
                                   reassignment=ReassignmentLaw(), random_state=seed)
        test = "reassignment"
    else:
        from _law import fit, frame

        f = frame(1000, seed, pcoef=(0.8, 0.8))
        out, trt = _learners(mode)
        r = fit(f, seed=seed, outcome=out, treatment=trt)
        test = {"sim": "simulated_outcome", "dummy": "dummy_outcome", "plasmode": "plasmode"}[mode.split("_")[1]]
        rep = r.diagnostics.refute(tests=(test,), n_replicates=draws, random_state=seed)
    t = rep[test]
    return {"k": k, "seed": seed, "passed": t.passed, "rung": t.rung, "n_failed": t.n_failed,
            "readings": [{"name": b.name, "est": b.estimate, "lo": b.lower, "hi": b.upper,
                          "inside": b.inside, "carries": b.carries_verdict,
                          "outside": bool(b.upper < b.band[0] or b.lower > b.band[1])}
                         for b in t.readings],
            "extras": [(a, float(v)) for a, v in getattr(t, "extras", ()) or ()
                       if isinstance(v, (int, float))]}


def main():
    mode, kk = sys.argv[1], int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    draws = 400
    OUT.mkdir(exist_ok=True)
    path = OUT / f"p02_{mode}.jsonl"
    done = {json.loads(x)["k"] for x in path.read_text().splitlines() if x.strip()} if path.exists() else set()
    with Pool(workers) as pool, path.open("a") as fh:
        for row in pool.imap_unordered(one, [(mode, k, draws) for k in range(kk) if k not in done]):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    print(mode, "runs", len(rows), "passed values",
          {str(v): sum(str(r["passed"]) == str(v) for r in rows) for v in {r["passed"] for r in rows}})
    for j, rd in enumerate(rows[0]["readings"]):
        print("  ", rd["name"], "not inside", sum(not r["readings"][j]["inside"] for r in rows),
              "wholly outside", sum(r["readings"][j]["outside"] for r in rows),
              "mean est", round(sum(r["readings"][j]["est"] for r in rows) / len(rows), 3))


if __name__ == "__main__":
    main()
