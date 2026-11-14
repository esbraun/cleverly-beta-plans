"""Registered gated rows of continuous-time-survival (replicates.parquet, both_cf_1k, 7,586 fits):
SD and mean SE over the closed-form efficient SD, SE ratio, and coverage as recorded."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law
d = pd.read_parquet("/home/user/cleverly-tmle/tests/canonical/continuous_survival/replicates.parquet")
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES:
        e = law.efficiency_sd(code, t)
        eff[law.level_name("treated", cause, t)] = e["treated"]
        eff[law.level_name("control", cause, t)] = e["control"]
        eff[law.difference_name(cause, t)] = e["difference"]
for name, g in d.groupby("estimand", sort=False):
    e = eff[name] / np.sqrt(1000)
    sd = g.estimate.std(ddof=1)
    short = name.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd[")
    print(f"{short:32s} sd/eff {sd / e:.3f} meanSE/eff {g.std_error.mean() / e:.3f} "
          f"SEratio {g.std_error.mean() / sd:.3f} cov {g.covered.mean():.3f}")
