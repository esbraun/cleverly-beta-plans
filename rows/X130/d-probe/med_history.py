"""Part D probe: Part C's history test on MediationTMLE's mechanisms (law S, n = 2000).

Run from a cleverly-tmle checkout of origin/main (for tests/studies) with the Part C branch's
library first on the path:  PYTHONPATH=<partC>/src python med_history.py N
It fits the registered mediation-static learners ("truth"), the declared wrong GLMs h1 (h without
M1, M2) and h2 (h without M1), and reads the true h (oracle, fixed) for the exact-null check.
"""
import sys, time, warnings, json
warnings.simplefilter("ignore")
import numpy as np
sys.path.insert(0, ".")
from tests.studies import _mediation_static_law as ml
from cleverly.validation import _density_checks as dc  # Part C branch

N_SETS = int(sys.argv[1]); n = 2000; K = 4
draws = max(200, int(np.ceil(20 * K / 0.05))) - 1   # M + 1 = 1600
L = ml.LAWS["S"]
out = {c: [] for c in ("truth", "h2", "h1", "oracle_h", "truth_g")}
t0 = time.process_time()
for i in range(N_SETS):
    frame = L.draw(n, 9_100_000 + i)
    data = ml.mediation_data(L, frame)
    a = np.asarray(data.treatment, dtype=int)
    mw = np.column_stack([np.asarray(data.mediators, float), np.asarray(data.covariates, float)])
    ind = [True, False, False, False, True]
    for cell in ("truth", "h2", "h1"):
        r = ml.fit(L, frame, cell, seed=i)
        h = r.nuisance.oof.h[:, 1]
        t = dc.history_test(a, h, mw, ind, np.random.default_rng(1000 * i + len(cell)), draws=draws)
        out[cell].append([t.pvalue, t.statistic / t.null_mean])
        if cell == "truth":
            g = r.nuisance.oof.g[:, 1]
            tg = dc.history_test(a, g, np.asarray(data.covariates, float), [False, False, True],
                                 np.random.default_rng(7 + i), draws=draws)
            out["truth_g"].append([tg.pvalue, tg.statistic / tg.null_mean])
    ho = ml.Oracle("S", "h").probability(mw)
    to = dc.history_test(a, ho, mw, ind, np.random.default_rng(55 + i), draws=draws)
    out["oracle_h"].append([to.pvalue, to.statistic / to.null_mean])
summary = {c: {"flag_at_bonferroni": int(sum(p <= 0.05 / K for p, _ in v)),
               "flag_unadjusted_5pct": int(sum(p <= 0.05 for p, _ in v)),
               "mean_S_over_Sstar": round(float(np.mean([s for _, s in v])), 3), "sets": len(v)}
           for c, v in out.items()}
summary["cpu_seconds"] = round(time.process_time() - t0, 1)
print(json.dumps(summary, indent=1))
