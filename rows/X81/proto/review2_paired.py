"""Review 2 check: repeats=5 against repeats=1 on the same 16 PD frames (paired spread)."""
import warnings, sys
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.estimators import iptw as mod
orig = mod.settings_refusal
mod.settings_refusal = lambda setting: orig(lambda name: 1 if name == "repeats" else setting(name))
rows = []
for i in range(16):
    f = s.draw_frame("pd", 2000, 1000 + i)
    out = []
    for R in (1, 5):
        r = s._estimator(s.DEGREE["pd"], seed=i, repeats=R, estimands=list(s.PD_ARM_KEYS)).fit(
            f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS),
            treatment_probabilities=s.known_mechanism("pd", f)).single()
        out.append([(r.estimates[k].psi, r.estimates[k].std_error) for k in ("ate", "ey1")])
    rows.append(out)
a = np.array(rows)  # (frames, R in {1,5}, key, (psi, se))
for j, k in enumerate(("ate", "ey1")):
    d = a[:, 1, j, 0] - a[:, 0, j, 0]
    se1 = a[:, 0, j, 1]
    print(f"{k}: sd(psi5-psi1)/mean se1 = {d.std(ddof=1)/se1.mean():.4f}; "
          f"mean(se5/se1)-1 = {np.mean(a[:,1,j,1]/se1)-1:+.5f}; sd(se5/se1) = {np.std(a[:,1,j,1]/se1, ddof=1):.5f}; "
          f"corr(psi1,psi5) = {np.corrcoef(a[:,0,j,0], a[:,1,j,0])[0,1]:.5f}")
