"""Summarize _lra_runs/*.csv: bias/SD, mean term/SD, SE ratio, coverage, per setting x n x estimand."""
import glob
import os

import numpy as np
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
frames = [pd.read_csv(p) for p in sorted(glob.glob(os.path.join(here, "_lra_runs", "*.csv")))]
df = pd.concat(frames, ignore_index=True)
err = df[df.estimand == "error"]
if len(err):
    print("errors:", len(err), err.error.head(3).tolist())
df = df[df.estimand != "error"]
rows = []
for (setting, n, est), g in df.groupby(["setting", "n", "estimand"], sort=True):
    sd = g.psi.std(ddof=1)
    R = len(g)
    cov = g.covered.mean()
    rows.append(
        {
            "setting": setting,
            "n": n,
            "estimand": est,
            "R": R,
            "bias/SD": (g.psi - g.truth).mean() / sd,
            "MCSE(bias/SD)": 1 / np.sqrt(R),
            "term/SD": g.term.mean() / sd,
            "SE ratio": g.se.mean() / sd,
            "coverage": cov,
            "MCSE(cov)": np.sqrt(cov * (1 - cov) / R),
            "status": ",".join(sorted(set(map(str, g.status)))),
            "secs/fit": g.secs.mean(),
        }
    )
out = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(out.round(3).to_string(index=False))
