import glob
import json

import numpy as np
import pandas as pd

BASE = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/"
ART = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/canonical/full_refit_bootstrap/property-replicates.csv.gz"
TRUTH = {"ey_regimen[always]": 0.625, "ate_regimen[always vs never]": 0.15625}
EMP = {"ey_regimen[always]": 0.13512204166381186, "ate_regimen[always vs never]": 0.14574412442799478}
CELL = {"ey_regimen[always]": "boot_ey_crossfit__correctly_specified",
        "ate_regimen[always vs never]": "boot_ate_crossfit__correctly_specified"}

art = pd.read_csv(ART, float_precision="round_trip")
for mode in ("current", "grouped"):
    rows = []
    for path in sorted(glob.glob(BASE + f"_x20_postrun_{mode}_*.jsonl")):
        with open(path) as fh:
            rows += [json.loads(line) for line in fh if line.strip()]
    print(f"== {mode}: {len(rows)} replicates")
    for name, truth in TRUTH.items():
        psi = np.array([r[name][0] for r in rows])
        se = np.array([r[name][1] for r in rows])
        cov = np.array([r[name][2] <= truth <= r[name][3] for r in rows])
        print(f"  {name}: mean boot SE {se.mean():.4f}  ratio to artifact empirical SD "
              f"{se.mean() / EMP[name]:.3f}  probe empirical SD {psi.std(ddof=1):.4f}  coverage {cov.mean():.3f}")
        if mode == "current":
            sub = art[art["cell"] == CELL[name]].set_index("replicate")
            reps = [r["replicate"] for r in rows]
            a = sub.loc[reps]
            print(f"    match artifact: max|psi diff| {np.max(np.abs(a['estimate'].to_numpy() - psi)):.2e}"
                  f"  max|se diff| {np.max(np.abs(a['std_error'].to_numpy() - se)):.2e}")
    secs = np.array([r["seconds"] for r in rows])
    print(f"  seconds/replicate {secs.mean():.1f}")
