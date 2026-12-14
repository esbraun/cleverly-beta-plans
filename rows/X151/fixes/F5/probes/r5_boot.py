"""Rev 5: the D3 phase A bootstrap-pilot rows, read against the IC interval and the hc3t correction.

EXPLORATORY: D3 phase A (viewed). Normal-reference intervals psi +/- z * se for the bootstrap SE
and the IC SE; hc3t (b = 0) is sqrt(1 + 2/vs) t(vs - 1) on the IC SE (vs = bounding variance-share count).
"""
import pickle

import numpy as np
from scipy import stats

Z = stats.norm.ppf(0.975)
raw = pickle.load(open("/tmp/f5_units.pkl", "rb"))
import pandas as pd  # noqa: E402

df = raw if isinstance(raw, pd.DataFrame) else pd.DataFrame(raw)
b = df[df.boot_se.notna() & df.err.isna()].copy()
ARM = {"ey1": "vs_a1", "ey0": "vs_a0", "att": "vs_att"}
with open("out/r5_boot.txt", "w") as out:
    print(__doc__, file=out)
    print(f"rows: {len(b)}; columns with vs: {[c for c in b.columns if c.startswith('vs')]}", file=out)
    e = b.psi - b.truth
    b["cov_ic"] = np.abs(e) <= Z * b.se
    b["cov_bs"] = np.abs(e) <= Z * b.boot_se
    vs = np.where(b.est == "ate", np.minimum(b.vs_a1, b.vs_a0),
                  np.select([b.est == k for k in ARM], [b[v] for v in ARM.values()], np.nan))
    b["vs"] = vs
    q = np.sqrt(1 + 2 / np.maximum(vs, 1)) * stats.t.ppf(0.975, np.maximum(vs - 1, 1))
    b["cov_hc3t"] = np.abs(e) <= q * b.se
    g = b.groupby(["cell", "est"]).agg(n=("psi", "size"), cov_ic=("cov_ic", "mean"), cov_bs=("cov_bs", "mean"), cov_hc3t=("cov_hc3t", "mean"), vs=("vs", "median"),
                                        sd_psi=("psi", "std"), se_ic=("se", "mean"), se_bs=("boot_se", "mean"))
    g["r_ic"] = g.se_ic / g.sd_psi
    g["r_bs"] = g.se_bs / g.sd_psi
    print(g.round(3).to_string(), file=out)
