"""Part D probe: Part C's history test on ContinuousSurvivalTMLE's propensity (base law, n = 1000).

Run from a cleverly-tmle checkout of origin/main (for tests/studies) with the Part C branch's
library first on the path:  PYTHONPATH=<partC>/src python cs_history.py N
Pipelines: one main-terms Cox per hazard; propensity main-terms logistic on X1..X4 (correct),
the registered study's wrong propensity (logistic on X1, X2: drops X3), and the true propensity.
"""
import sys, time, warnings, json
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from cleverly.validation import _density_checks as dc  # Part C branch
from tests.studies import continuous_survival_law as law
from tests.studies.stratified_incremental_msm_properties import Columns

K = 1; draws = 199  # one tested mechanism
def engine(treatment):
    return ContinuousSurvivalTMLE(law.TIMES, arms=law.ARMS, reference=law.REFERENCE, causes=law.CAUSES,
        cross_fit=True, n_folds=5, simultaneous=False, random_state=0,
        hazard_library=(CoxHazard(),), censoring_library=(CoxHazard(),), treatment_learner=treatment)
cells = {"correct": lambda: LogisticRegression(C=np.inf, max_iter=2000),
         "drop_x3": lambda: Columns(LogisticRegression(C=np.inf, max_iter=2000), keep=(0, 1))}
out = {c: [] for c in (*cells, "oracle")}
t0 = time.process_time(); fit_seconds = []
for i in range(int(sys.argv[1])):
    frame = law.sample(1000, 9_200_000 + i)
    x = frame[list(law.BASELINE)].to_numpy(float); z = frame["Z"].to_numpy(int)
    ind = [True, True, False, True]
    for c, make in cells.items():
        s = time.process_time()
        r = engine(make()).fit(frame, time="time", event="event", treatment="Z", baseline=list(law.BASELINE))
        fit_seconds.append(time.process_time() - s)
        p1 = r.record.p1
        t = dc.history_test(z, p1, x, ind, np.random.default_rng(31 * i + len(c)), draws=draws)
        out[c].append([t.pvalue, t.statistic / t.null_mean])
    w = law.OMEGA
    po = expit(w[0] * x[:, 0] + w[1] * x[:, 1] + w[2] * x[:, 2])
    t = dc.history_test(z, po, x, ind, np.random.default_rng(77 + i), draws=draws)
    out["oracle"].append([t.pvalue, t.statistic / t.null_mean])
print(json.dumps({**{c: {"flag_5pct": int(sum(p <= 0.05 for p, _ in v)), "mean_S_over_Sstar": round(float(np.mean([s for _, s in v])), 3), "sets": len(v)} for c, v in out.items()},
                  "cpu_seconds_per_fit": round(float(np.mean(fit_seconds)), 2)}, indent=1))
