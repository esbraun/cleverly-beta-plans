"""Rev 5, EXPLORATORY (D3 phase A already viewed): where the shortfall comes from, by vs.

Per vs bin and per cell-estimand: coverage at 90/95/99%, SE ratio r = mean(se)/sd(psi), the
coverage of the bias-free rescaled interval se/r (what is left once the SE's mean is right:
mechanism 3, noise and SE-error dependence), corr(se, |e|), and the variance factor
k^2 = 1 + c/vs that makes each level cover (c95, and c90, c99 for the shape: a pure variance-scale
defect gives c90 = c95 = c99; a t-shaped defect gives c99 > c95 > c90).
"""
import numpy as np
import pandas as pd
from scipy import optimize, stats

from r5_common import covered, load

df = load()
df = df[df.c_vs.notna()]
LEV = {0.90: stats.norm.ppf(0.95), 0.95: stats.norm.ppf(0.975), 0.99: stats.norm.ppf(0.995)}


def need_c(g: pd.DataFrame, level: float) -> float:
    q = LEV[level]
    f = lambda c: covered(g.e.to_numpy(), g.se.to_numpy() * np.sqrt(1 + c / g.c_vs.to_numpy()), q).mean() - level
    if f(0.0) >= 0:
        return 0.0
    if f(200.0) < 0:
        return np.inf
    return optimize.brentq(f, 0.0, 200.0, xtol=0.05)


def summ(g: pd.DataFrame) -> pd.Series:
    e, se = g.e.to_numpy(), g.se.to_numpy()
    r = se.mean() / e.std(ddof=1)
    return pd.Series({
        "n": len(g), "vs_med": np.median(g.c_vs), "tvs_med": np.median(g.t_vs) if g.t_vs.notna().all() else np.nan,
        "cov90": covered(e, se, LEV[0.90]).mean(), "cov95": covered(e, se).mean(), "cov99": covered(e, se, LEV[0.99]).mean(),
        "r": r, "bias_sd": e.mean() / e.std(ddof=1), "cov95_se/r": covered(e, se / r).mean(),
        "corr_se_abs_e": np.corrcoef(se, np.abs(e))[0, 1], "corr_se_e": np.corrcoef(se, e)[0, 1],
        "c90": need_c(g, 0.90), "c95": need_c(g, 0.95), "c99": need_c(g, 0.99),
    })


df["t_vs"] = df.c_t_vs
pd.set_option("display.width", 250)
print("EXPLORATORY: D3 phase A replicates (C=1 cells incl. routed, bootstrap rows excluded), viewed data.\n")
bins = pd.cut(df.c_vs, [0, 10, 15, 20, 25, 30, 40, 60, 100, 200, 1e9])
print("== by vs bin (all cells, all estimands)")
print(df.groupby(bins, observed=True).apply(summ).round(3).to_string())
print("\n== by vs bin, excluding the truncation cells (L0.01_*, S0.01_*)")
nt = df[~df.cell.str.match(r"L0\.01|S0\.01")]
print(nt.groupby(pd.cut(nt.c_vs, [0, 10, 15, 20, 25, 30, 40, 60, 100, 200, 1e9]), observed=True).apply(summ).round(3).to_string())
print("\n== by cell-estimand (gated-type readings: vs median < 120)")
pc = df.groupby(["cell", "est"]).apply(summ)
print(pc[pc.vs_med < 120].sort_values("vs_med").round(3).to_string())
print("\n== c95 dispersion over cell-estimands with vs median in [15, 120) and n = 2000")
sel = pc[(pc.vs_med >= 15) & (pc.vs_med < 120)]
print(sel.c95.describe().round(2).to_string())
print("share of those with c95 = 0 (already at 0.95):", round(float((sel.c95 == 0).mean()), 3))
pc.round(4).to_csv("out/r5_decomp_cells.csv")
