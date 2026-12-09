"""X159 p02: heterogeneity test level under no heterogeneity (C2 smoke, T5).

Law: _law.make with beta=(1, 0) (constant CATE 1), correct GLM nuisances, n = 2000.
The test runs on Linear(q modifiers): x1 plus q-1 noise covariates z_j (also adjusted for).
Alarm rule (plan section 2): rejection rate at 0.05 outside its Monte Carlo bound
0.05 + 3 * sqrt(0.05 * 0.95 / R). Usage: python p02_het_level.py R q1,q2,... [binary]
"""
import os, sys, json, warnings
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def one(args):
    seed, q, binary = args
    warnings.simplefilter("ignore")
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Linear, Modifiers
    from _law import make
    frame, _ = make(2000, seed=seed, beta=(1.0, 0.0), binary=binary, p_extra=max(q - 1, 0))
    mods = ["x1"] + [f"z{j}" for j in range(q - 1)]
    adj = tuple(["x1", "x2", "x3"] + mods[1:])
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
    eff = study.identify(ConditionalContrast(Modifiers(mods), model=Linear(mods)))
    kw = dict(outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
              treatment_learner=LogisticRegression(max_iter=1000), outcome_by_arm=True, random_state=seed)
    if not binary:
        kw["q_bounds"] = (-10, 10)
    fit = eff.estimate(**kw)
    t = fit.heterogeneity_test()
    return dict(seed=seed, q=q, p=t.p_value, stat=t.statistic)

if __name__ == "__main__":
    R = int(sys.argv[1]); qs = [int(x) for x in sys.argv[2].split(",")]
    binary = len(sys.argv) > 3 and sys.argv[3] == "binary"
    out = []
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 3))) as ex:
        for q in qs:
            res = list(ex.map(one, [(1000 + s, q, binary) for s in range(R)]))
            ps = np.array([r["p"] for r in res])
            rate = float((ps < 0.05).mean()); bound = 0.05 + 3 * np.sqrt(0.05 * 0.95 / R)
            line = dict(q=q, R=R, binary=binary, reject=rate, upper_bound=round(bound, 4),
                        mean_stat=float(np.mean([r["stat"] for r in res])), alarm=bool(rate > bound))
            print(json.dumps(line), flush=True)
