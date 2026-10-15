"""Summarize the design pilot and apply the arm-pooled predictive sizing rule."""
import glob, json, sys
import numpy as np, pandas as pd
from scipy.stats import chi2, norm

PILOT = "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/pilot"

def load():
    return pd.concat([pd.read_csv(p, float_precision="round_trip") for p in sorted(glob.glob(f"{PILOT}/*.csv"))], ignore_index=True)

def summary(rows):
    out = {}
    for (fam, cell), g in rows.groupby(["property", "cell"]):
        est = g["estimate"].to_numpy(); se = g["std_error"].to_numpy(); truth = g["truth"].iloc[0]
        sd = est.std(ddof=1)
        out[f"{fam}/{cell}"] = dict(k=len(g), ratio=float(se.mean() / sd), noise=float(se.std(ddof=1) / se.mean()),
            bias_over_sd=float((est.mean() - truth) / sd), coverage=float(((est - 1.959964 * se <= truth) & (truth <= est + 1.959964 * se)).mean()),
            sqrt_n_sd=float(sd * np.sqrt(2000)), cpu=float(g["cpu_seconds"].mean()) if "cpu_seconds" in g else np.nan)
    return out

if __name__ == "__main__":
    rows = load()
    print(rows.groupby("property").replicate.nunique())
    s = summary(rows)
    json.dump(s, open(f"{PILOT}/../pilot_summary.json", "w"), indent=1)
    for k, v in s.items():
        print(k, {a: round(b, 4) for a, b in v.items()})
