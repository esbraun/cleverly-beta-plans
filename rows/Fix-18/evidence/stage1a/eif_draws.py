"""Fix-18 Stage 1a: the exact first-order term on the registered mtp-density-tails draws.

usage (from cleverly-tmle, its .venv): python eif_draws.py LTMLE|SDR LO HI OUTDIR
Regenerates each registered longitudinal draw of `interval_calibration` from its seed (no refit)
and writes, per replicate, P_n D0 and the row variance of the exact EIF for natural, scale at 2
and up, and for the two contrasts with natural."""
import sys
import pandas as pd
from tests.studies import mtp_density_tails_properties as P
from tests.studies import mtp_density_tails_fits as f
from tests.studies import longitudinal_mtp_common as c

est, lo, hi, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rows = []
for rep in range(lo, hi):
    fr = f.draw_longitudinal(2000, P._seed("interval_calibration", f"longitudinal_{est}", rep))
    E = {l: c.continuous_eif(l, fr) for l in ("natural", "scale at 2", "up")}
    row = dict(replicate=rep)
    for l, e in E.items():
        row[f"pn_{l}"], row[f"var_{l}"] = e.mean(), e.var(ddof=1)
    for l in ("scale at 2", "up"):
        d = E[l] - E["natural"]
        row[f"pn_c_{l}"], row[f"var_c_{l}"] = d.mean(), d.var(ddof=1)
    rows.append(row)
pd.DataFrame(rows).to_csv(f"{outdir}/eif_{est}_{lo}.csv", index=False)
