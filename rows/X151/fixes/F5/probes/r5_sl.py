"""Rev 5: the derived correction on D3's SuperLearner readings (EXPLORATORY: viewed data).

Reads d3/result/units/63c4ee0f3c_a8e33bfe54 (default `TMLE()` SuperLearner fits): the count
pre-pilot (k = 30, lo 0.03-0.07, no id, 10 fits each) and mix6 no id (R = 300, report-only in D3).
"""
from __future__ import annotations

import glob
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, ".")
from r5_common import ARM, PAIR, Z  # noqa: E402

U = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d3/result/units/63c4ee0f3c_a8e33bfe54"


def main():
    df = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(f"{U}/*/*.csv.gz"))], ignore_index=True)
    df = df[df.err.isna()].copy() if "err" in df else df
    vs = np.full(len(df), np.nan)
    for est, arm in ARM.items():
        m = (df.est == est).to_numpy()
        if f"vs_{arm}" in df:
            vs[m] = df.loc[m, f"vs_{arm}"]
    for est, (a, b) in PAIR.items():
        m = (df.est == est).to_numpy()
        if m.any():
            vs[m] = np.minimum(df.loc[m, f"vs_{a}"], df.loc[m, f"vs_{b}"])
    df["vs"] = vs
    out = open("out/r5_sl.txt", "w")
    P = lambda *a: print(*a, file=out)
    P("EXPLORATORY: D3 phase A-SL (viewed). Shipped CI, and corrected by sqrt(1+(2+b)/vs) t(vs-1)/z.\n")
    for b in (0, 3):
        k = np.sqrt(1 + (2 + b) / np.maximum(df.vs, 1)) * stats.t.ppf(0.975, np.maximum(df.vs - 1, 1)) / Z
        df[f"cv{b}"] = (df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)
    df["cvs"] = (df.lo <= df.truth) & (df.truth <= df.hi)
    g = df.groupby(["cell", "est"]).agg(n=("cvs", "size"), vs_med=("vs", "median"), vs_p10=("vs", lambda s: s.quantile(.1)),
                                         cov_shipped=("cvs", "mean"), cov_b0=("cv0", "mean"), cov_b3=("cv3", "mean"),
                                         r=("se", "mean"), sd=("psi", "std"))
    g["r"] = g.r / g.sd
    P(g.drop(columns="sd").to_string(float_format=lambda x: f"{x:.3f}"))
    out.close()


if __name__ == "__main__":
    main()
