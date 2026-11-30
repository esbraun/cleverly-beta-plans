"""Plan review 5: the direct control-variate SE ratio along n (representer-only pilot at
n = 1,000 and 2,000, 200 draws; calibration pilot at n = 4,000, 1,200 draws)."""
import sys
import numpy as np
import pandas as pd
from tests.studies import _riesz_laws as L, riesz_direct as sd, riesz_direct_pilot as dp
from tests.studies.evidence.seeds import stream_seed
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/R1/proto/review5")
from check import phi_rows, dose_rows, agreement  # noqa: E402

d = pd.read_csv(dp.DRAWS_CSV)
rng = np.random.default_rng(3)
for law in ("dl_point", "dl_mar", "dl_na", "dl_mtp"):
    for pilot, n in (("representer", 1000), ("representer", 2000), ("calibration", 4000)):
        g = d[(d.pilot == pilot) & (d.law == law) & (d.n == n)].sort_values("replicate")
        fr = [sd.draw(law, n, stream_seed(sd.STUDY, dp.STREAMS[pilot], law, n, int(r))) for r in g.replicate]
        if law == "dl_mtp":
            dt = L.dose_truths(); ve = dt["var_smooth"]
            l = [dt["smooth"] + dose_rows(f, dt["smooth"]).mean() for f in fr]
        else:
            lw = sd.ARM_LAWS[law]; tr = L.arm_truths(lw); ve = tr["var_ate"]
            l = [tr["ate"] + phi_rows(lw, f, tr)["ate"].mean() for f in fr]
        full, z, cvsd = agreement(g.estimate, g.std_error, l, ve, n, rng, boot=400)
        print(f"{law} n={n} R={len(g)}: cv {full[1]:.3f} (SD {cvsd:.3f}) emp {full[0]:.3f} "
              f"meanSE/eff {g.std_error.mean()/np.sqrt(ve/n):.3f} cov {g.covered.mean():.3f}")
