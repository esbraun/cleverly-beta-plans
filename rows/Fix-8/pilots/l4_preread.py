# Rev 2.1 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread.
# Usage: l4_preread.py <draws> <seed>. It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# L4 K-cell pre-read: survival law, study learners, one-step hazard walk under each rule.
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.longitudinal import LTMLE
from tests.studies import canonical_point_survival_curve as c
from tests.studies.canonical_point_survival_hazard import primary_learners
R = int(sys.argv[1]); seed0 = int(sys.argv[2])
T = c.TRUTH["survival"]; names = ["risk_regimen[arm1 @ t=5]", "ate_regimen[arm1 vs arm0 @ t=5]"]
rows = []
for rep in range(R):
    fr = c.LAW.draw(2000, seed0 + rep)
    for rule in ("scaled_var", "sample_size"):
        f = LTMLE(c.REGIMENS, reference=c.REFERENCE, n_folds=1, simultaneous=False, survival_model="hazard",
                  targeting="one_step", step_size=1e-3, tol=1e-10, max_iter=200, random_state=0, stopping=rule,
                  **primary_learners()).fit(c.LAW.container(fr))
        for nm in names:
            e = f.estimates[nm]; se = float(e.std_error); s = float(e.score); p = float(e.psi); tv = T[nm]
            rows.append(dict(rule=rule, est=nm[:4], rep=seed0 + rep, psi=p, se=se, b=s/se,
                             cv=abs(p - tv) <= 1.96*se, covw=abs(p - tv) <= 1.96*se + abs(s)))
    if rep % 50 == 49:
        pd.DataFrame(rows).to_csv(f"/tmp/claude-0/fix8-plan/l4_{seed0}.csv", index=False)
pd.DataFrame(rows).to_csv(f"/tmp/claude-0/fix8-plan/l4_{seed0}.csv", index=False)
