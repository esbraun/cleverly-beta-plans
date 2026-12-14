"""Rev 5.1, no fits, EXPLORATORY: clustered composition alternatives on D3's clustered cells.

Reads D3 phase A units (viewed) through r5_common and the per-replicate true-g ratio vs_cl/vs from
out/r51_cl_ratio.csv.gz (written by r51_cl.py). For each clustered cell-estimand it reports:

  part 1: shipped calibration (sd(error)/rms(se), coverage where vs_cl < 15);
  part 2: four compositions of the hc3t multiplier at b = 0 and 2 on the shipped interval:
          row   factor and df on row vs (rev 5 unclustered form);
          full  factor and df on vs_cl (rev 5 as written);
          split factor on row vs, df on vs_cl;
          decl  factor on vs_cl, df on row vs (rev 5.1 declared), with median and p90 multiplier;
          and the share of fits with vs_cl >= 15 (what a vs_cl label floor at 15 would keep).

  .venv/bin/python r51_alt.py > out/r51_alt.txt
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r5_common import ARM, PAIR, Z, load  # noqa: E402

df = load()
df = df[np.isfinite(df.c_vs) & (df.se > 0)]
r = pd.read_csv(os.path.join(HERE, "out", "r51_cl_ratio.csv.gz"))
df = df.merge(r, on=["cell", "rep"], how="left", suffixes=("", "_r"))
for a in ("a0", "a1", "att"):
    df[f"vscl_{a}"] = df[f"vs_{a}"] * df[f"t_vscl_{a}"] / df[f"t_vs_{a}_r"]
c = np.full(len(df), np.nan)
for est, a in ARM.items():
    if f"vscl_{a}" not in df:
        continue
    m = (df.est == est).values
    c[m] = df.loc[m, f"vscl_{a}"]
for est, (a, b) in PAIR.items():
    if f"vscl_{a}" not in df or f"vscl_{b}" not in df:
        continue
    m = (df.est == est).values
    c[m] = np.minimum(df.loc[m, f"vscl_{a}"], df.loc[m, f"vscl_{b}"])
df["c_cl"] = c
idc = df[df.c_cl.notna()]


def mult(cf, cd, b):
    return np.sqrt(1 + (2 + b) / np.maximum(cf, 1.01)) * stats.t.ppf(0.975, np.maximum(cd - 1, 1)) / Z


def cover(d, k):
    return ((d.truth >= d.psi - (d.psi - d.lo) * k) & (d.truth <= d.psi + (d.hi - d.psi) * k)).mean()


pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 200)
print(__doc__)
rows = []
for (cell, est), d in idc.groupby(["cell", "est"]):
    small = d.c_cl < 15
    o = dict(
        cell=cell,
        est=est,
        vs=d.c_vs.median(),
        vscl=d.c_cl.median(),
        sd_rmsse=d.e.std() / np.sqrt((d.se**2).mean()),
        ship=cover(d, 1.0),
        ship_vscl_lt15=((np.abs(d.e) <= (d.hi - d.lo) / 2)[small]).mean() if small.any() else np.nan,
        keep15_cl=(d.c_cl >= 15).mean(),
    )
    rows.append(o)
print("part 1: shipped calibration")
print(pd.DataFrame(rows).round(3).to_string(index=False))
rows = []
for (cell, est), d in idc.groupby(["cell", "est"]):
    o = dict(cell=cell, est=est)
    for b in (0, 2):
        o[f"row{b}"] = cover(d, mult(d.c_vs, d.c_vs, b))
        o[f"full{b}"] = cover(d, mult(d.c_cl, d.c_cl, b))
        ks = mult(d.c_vs, d.c_cl, b)
        o[f"full_p90_{b}"] = np.quantile(mult(d.c_cl, d.c_cl, b), 0.9)
        o[f"split{b}"] = cover(d, ks)
        o[f"split_p90_{b}"] = np.quantile(ks, 0.9)
        kd = mult(d.c_cl, d.c_vs, b)
        o[f"decl{b}"] = cover(d, kd)
        o[f"decl_med{b}"] = np.median(kd)
        o[f"decl_p90_{b}"] = np.quantile(kd, 0.9)
    rows.append(o)
print("\npart 2: compositions (coverage; multipliers median / p90)")
print(pd.DataFrame(rows).round(3).to_string(index=False))
