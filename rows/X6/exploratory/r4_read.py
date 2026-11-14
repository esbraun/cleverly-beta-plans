"""X6 plan rev 4, N5: does S (or any PV-based candidate) beat a width-matched IC on the same draws?

For each candidate X the width-matched control is IC x k_X, with k_X = mean SE_X / mean SE_IC in the
row: the same average width and no per-draw information.  Coverage on the shipped scale (range-logit
for levels, identity for differences).  The paired difference cov_X - cov_(IC x k_X) is read over
draws, with its 99% interval (normal, paired).  Candidates:
  S      max(IC, PV) where the IC's variance_rel_sd > 0.125, else IC (the plan's S)
  MAX    max(IC, PV) everywhere
  PV     PV everywhere
  PVSW   PV where variance_rel_sd > 0.125, else IC (targeted, no floor)
  GMSW   sqrt(IC * PV) where variance_rel_sd > 0.125, else IC
  HALL   the IC interval shifted by SE * g (2 z^2 + 1) / (6 sqrt(n)), g the IC's skewness: the
         first-order Edgeworth correction of a studentized mean's quantiles **[derivation, source
         not read in this project]**; same width as IC, so k = 1 and its control is IC itself
Sources: the 1,637 regenerated B1 fits (r4_draws.py) and review 1's 193 draws
(review/review_draws.csv.gz, which carry no variance_rel_sd, so S = MAX there; first quartile only).
"""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import norm
z, z99 = norm.ppf(0.975), norm.ppf(0.995)
EXP = "/home/user/cleverly-beta-plans/rows/X6/exploratory"
here = sys.argv[1] if len(sys.argv) > 1 else "<scratch>"
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{here}/d*.csv"))])
d = d[d.error.isna() | (d.error.astype(str) == "")].dropna(subset=["estimand"])
d["se_ic"] = np.sqrt(d.var_ic / 1000)
d["se_pv"] = np.sqrt(d.var_pv / 1000)
d["src"] = "b1"
rv = pd.read_csv(f"{EXP}/review/review_draws.csv.gz")
rv = rv[rv.error.isna()].rename(columns={"se_mb": "se_pv"})
rv["rel_sd"] = np.inf  # unknown: treat as switched (93% to 100% of first-quartile draws switch)
rv["src"] = "review"
rv["t"] = rv.estimand.str.extract(r"t=([0-9.]+)")[0].astype(float)
rv["skew"] = np.nan
cols = ["src", "estimand", "t", "truth", "estimate", "se_ic", "se_pv", "rel_sd", "skew"]
a = pd.concat([d[cols], rv[cols]])

def covered(est, se, truth, level, shift=0.0):
    """shift is in SE units on the reported scale (logit for levels)."""
    if level:
        lo = lambda p: np.log(p / (1 - p))
        s = se / (est * (1 - est))
        return np.abs(lo(est) + shift * s - lo(truth)) <= z * s
    return np.abs(est + shift * se - truth) <= z * se

def short(n):
    return n.replace("cif_regimen", "cif").replace("ate_regimen[treated vs control, ", "rd[")

def candidates(g):
    ic, pv, sw = g.se_ic.values, g.se_pv.values, g.rel_sd.values > 0.125
    return {"S": np.where(sw, np.maximum(ic, pv), ic), "MAX": np.maximum(ic, pv), "PV": pv,
            "PVSW": np.where(sw, pv, ic), "GMSW": np.where(sw, np.sqrt(ic * pv), ic)}

def read(sub, label):
    out = []
    for name, g in sub.groupby("estimand", sort=False):
        level = name.startswith("cif")
        est, tr, ic = g.estimate.values, g.truth.values, g.se_ic.values
        c_ic = covered(est, ic, tr, level)
        sd = est.std(ddof=1)
        row = dict(target=short(name), n=len(g), cov_ic=c_ic.mean(), ser_ic=ic.mean() / sd)
        cands = {key: (se, 0.0) for key, se in candidates(g).items()}
        if g["skew"].notna().all():
            cands["HALL"] = (ic, g["skew"].values * (2 * z ** 2 + 1) / (6 * np.sqrt(1000)))
        for key, (se, shift) in cands.items():
            k = se.mean() / ic.mean()
            cx, ck = covered(est, se, tr, level, shift), covered(est, k * ic, tr, level)
            diff = cx.astype(float) - ck.astype(float)
            half = z99 * diff.std(ddof=1) / np.sqrt(len(diff)) if diff.std() > 0 else 0.0
            row[f"{key}_k"] = k
            row[f"{key}_cov"] = cx.mean()
            row[f"{key}_vs_ICk"] = diff.mean()
            row[f"{key}_lo99"] = diff.mean() - half
        out.append(row)
    t = pd.DataFrame(out)
    pd.set_option("display.width", 400); pd.set_option("display.max_columns", 60)
    print(f"\n== {label}")
    print(t.round(3).to_string(index=False))
    return t

first = a[a.t.isin([0.46])]
read(first[first.src == "b1"], "first quartile, 1,637 B1 fits")
read(first, "first quartile, B1 fits + review's 193 draws (S = MAX on the review's draws)")
rest = d[d.t > 0.5]
read(rest, "median and upper quartile, 1,637 B1 fits")
