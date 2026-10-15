import sys
import numpy as np, pandas as pd
from scipy.stats import binom
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies.evidence import clopper_pearson
from tests.studies import longitudinal_repeated_crossfit as s
r = pd.read_csv("/home/claude/cleverly-tmle/tests/diagnostics/x46_sizing/rows.csv.gz")
name = s.D_CONTRASTS["static"]
for sc in ("law_d_ltmle", "law_d_sdr"):
    sd = {}
    for st, n in (("d@2000", 2000), ("d@8000", 8000)):
        g = r[(r.set == st) & (r.scenario == sc) & (r.name == name)]
        e = g.psi_med - g.truth
        sd[n] = e.std(ddof=1)
        cov = ((g.psi_med - 1.959964*g.se_med <= g.truth) & (g.truth <= g.psi_med + 1.959964*g.se_med)).mean()
        print(sc, n, "k", len(g), "sd*sqrt(n)", round(sd[n]*np.sqrt(n), 4), "coverage", round(cov, 4))
    print(sc, "slope 2000->8000", round(np.log(sd[8000]/sd[2000])/np.log(4), 4))
# ladder control rule at 800 reps: passes iff upper < 0.95 or lower >= 0.90
R = 800
fail = [k for k in range(R+1) if not ((lambda iv: iv.high < 0.95 or iv.low >= 0.90)(clopper_pearson(k, R, confidence_level=0.99)))]
print("control fails for k in", (min(fail), max(fail)) if fail else "none", "i.e. p_hat", (min(fail)/R, max(fail)/R) if fail else "")
for p in (0.90, 0.92, 0.934, 0.95):
    print("true coverage", p, "control fail prob", round(float(binom.pmf(fail, R, p).sum()) if fail else 0.0, 4))
