"""Summarize the r5_diagnosis rows: SE ratio (99% bootstrap), coverage (99% CP), paired LTMLE - SDR.

Usage: r5_diagnosis_summary.py PATH, where PATH is r5_diagnosis_rows.parquet or the directory of
diag_*.parquet chunks that r5_diagnosis.py writes.
"""
import sys, glob
import numpy as np, pandas as pd
from scipy.stats import beta

path = sys.argv[1]
files = [path] if path.endswith(".parquet") else sorted(glob.glob(path + "/diag_*.parquet"))
d = pd.concat([pd.read_parquet(p) for p in files])
d["err"] = d.psi - d.truth
rng = np.random.default_rng(5)
rows = []
for (tag, est, name), g in d.groupby(["tag", "est", "estimand"]):
    e = g.err.to_numpy(); n = len(e)
    for var in ("se_ic", "se"):
        if tag == "tau3" and var == "se":
            continue
        s = g[var].to_numpy()
        ratio = s.mean() / e.std(ddof=1)
        idx = rng.integers(0, n, (2000, n))
        rb = s[idx].mean(1) / e[idx].std(1, ddof=1)
        lo, hi = np.quantile(rb, [0.005, 0.995])
        k = int((np.abs(e) <= 1.959964 * s).sum())
        cl, cu = beta.ppf(0.005, k, n - k + 1), beta.ppf(0.995, k + 1, n - k)
        rows.append({"tag": tag, "est": est, "q": name[:6], "var": "wald" if var == "se_ic" else "option",
                     "draws": n, "se_ratio": round(ratio, 3), "lo": round(lo, 3), "hi": round(hi, 3),
                     "coverage": round(k / n, 4), "cp_lo": round(cl, 3), "cp_hi": round(cu, 3),
                     "std_bias": round(e.mean() / e.std(ddof=1), 3)})
print(pd.DataFrame(rows).to_string())
w = d.pivot_table(index=["tag", "rep", "estimand"], columns="est", values=["psi", "se_ic"])
for tag in ("tau2", "tau3"):
    x = w.loc[tag]
    dpsi = (x["psi"]["ltmle"] - x["psi"]["sdr"]).abs()
    rse = x["se_ic"]["ltmle"] / x["se_ic"]["sdr"]
    print(tag, "max |psi_ltmle - psi_sdr|", float(dpsi.max()), "SE ratio ltmle/sdr range",
          float(rse.min()), float(rse.max()))
# the round-1 pilot comparison: 400-draw blocks of the paired draws
for tag in ("tau2", "tau3"):
    g = d[(d.tag == tag) & (d.est == "ltmle") & d.estimand.str.startswith("ate")].sort_values("rep")
    e = g.err.to_numpy(); s = g.se_ic.to_numpy()
    blocks = [s[i:i + 400].mean() / e[i:i + 400].std(ddof=1) for i in range(0, len(e) - 399, 400)]
    print(tag, "ltmle ate Wald SE ratio in 400-draw blocks", np.round(blocks, 3))
