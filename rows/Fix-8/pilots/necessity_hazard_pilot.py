# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# Part A L4 necessity redesign: wrong hazard (InterceptOnly), correct mechanisms; one-step hazard
# walk under scaled_var with threshold x K; read arm1 risk at t=5 and the t=5 difference.
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
import cleverly.fluctuation._score as S
from cleverly.longitudinal import LTMLE
from tests.studies import canonical_point_survival_curve as c
from tests.studies import point_survival_hazard_properties as hp
from tests.studies.canonical_point_survival_hazard import primary_learners
orig = S.rule_thresholds
K = float(sys.argv[1]); R = int(sys.argv[2]); seed0 = int(sys.argv[3]); conf = sys.argv[4]
S.rule_thresholds = lambda co, st, s: K * orig(co, st, s)
T = c.TRUTH["survival"]; names = ["risk_regimen[arm1 @ t=5]", "ate_regimen[arm1 vs arm0 @ t=5]"]
rows = []
for rep in range(R):
    fr = c.LAW.draw(2000, seed0 + rep)
    f = LTMLE(c.REGIMENS, reference=c.REFERENCE, n_folds=1, simultaneous=False, survival_model="hazard",
              targeting="one_step", step_size=1e-3, tol=1e-10, max_iter=200, random_state=0, stopping="scaled_var",
              **(primary_learners() if conf == "primary" else hp.learners(conf))).fit(c.LAW.container(fr))
    for nm in names:
        e = f.estimates[nm]; se = float(e.std_error); s = float(e.score); p = float(e.psi); tv = T[nm]
        rows.append(dict(est=nm[:4], b=s/se, err=(p-tv)/se, se=se, psi=p, cv=abs(p-tv) <= 1.96*se, covw=abs(p-tv) <= 1.96*se+abs(s)))
d = pd.DataFrame(rows); d["gt01"] = d.b.abs() > 0.01; d.to_csv(f"/tmp/claude-0/fix8-plan/nec_haz_K{K}_{conf}_{seed0}.csv", index=False)
for est, g in d.groupby("est"):
    print(f"K={K} {conf} {est} R={len(g)} share_gt01={g.gt01.mean():.3f} cov={g.cv.mean():.4f} covw={g.covw.mean():.4f} mean_b={g.b.mean():.4f} sd_b={g.b.std():.4f} "
          f"bias_se={g.err.mean():.4f} sd_err={g.err.std():.4f} sdpsi/se={g.psi.std()/g.se.mean():.4f}")
