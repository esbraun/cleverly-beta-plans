"""Mean-SE ratios (the study's SE-ratio definition) of the IC, model-based and max SEs, split 0."""
import glob, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("<scratch>/diag_*.csv"))])
d = d[(d["error"].fillna("") == "") & (d.split == 0)]
rows = []
for name, g in d.groupby("estimand", sort=False):
    sd = g.estimate.std(ddof=1)
    mx = np.maximum(g.se_ic, g.se_mb)
    rows.append(dict(estimand=name.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd["),
                     se_ratio_ic=g.se_ic.mean() / sd, se_ratio_mb=g.se_mb.mean() / sd,
                     se_ratio_max=mx.mean() / sd, max_over_ic=(mx / g.se_ic).mean(),
                     share_mb_wins=(g.se_mb > g.se_ic).mean(),
                     mean_mb_over_ic=(g.se_mb / g.se_ic).mean()))
print(pd.DataFrame(rows).round(3).to_string(index=False))
