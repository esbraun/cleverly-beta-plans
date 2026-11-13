"""Rev 5 exploratory: candidate intervals on the diagnosis-law probes (probe.py CSVs).

Continuous targets: N identity normal (shipped), T moment t at max(nu,5) (rev 4, refuted),
EZ Cornish-Fisher studentized correction with the IC acceleration,
  q_p = z_p - a(2 z_p^2 + 1),  interval [psi - se q_.975, psi - se q_.025]   [derivation]
ET the same with t_{max(nu,5),p} in place of z_p, EP/EPZ as ET/EZ with the pooled-shape acceleration of pooled_accel.py  [derivation],
ES as ET with the acceleration shrunk by its
own estimated variance, a_s = a max(0, 1 - var_hat(a)/a^2) (positive-part, James-Stein type)
[derivation], BC the acceleration-only BCa closed form
psi + se z_p / (1 - a z_p) (DiCiccio-Efron (2.3) with z0 = 0 and a normal G)  [derivation].
Binary differences: N, LG range-logit normal (rev 4, refuted), LT range-logit moment t,
MV correlated MOVER on range-logit arm intervals   [derivation], EZ as above (truncated to the range).
Binary arm means: LG (PR 2's rule) for reference.  Coverage counts withheld fits (constant cell or
an arm on its bound) as misses; 'below' = interval entirely below the truth, 'above' = above.
Usage: python candidates.py <dir with p_*.csv>
"""
import sys, glob, os
import numpy as np, pandas as pd
from scipy import stats

D = sys.argv[1]; z = stats.norm.ppf(.975)
def tq(nu): return stats.t.ppf(.975, np.maximum(np.nan_to_num(nu, nan=1e9), 5.0))

def cf(psi, se, a, base):  # Cornish-Fisher studentized, base = upper critical value (z or t)
    k = 2 * z * z + 1
    return psi - se * (base - a * k), psi + se * (base + a * k)

def bca(psi, se, a):
    lo = psi + se * (-z) / (1 + a * z); hi = psi + se * z / (1 - a * z)
    bad = (1 - a * z) <= 0
    return np.where(bad, np.nan, lo), np.where(bad, np.nan, hi)

def rl(psi, se, lo_b, hi_b, crit):
    x = (psi - lo_b) / (hi_b - lo_b)
    ok = (x > 0) & (x < 1)
    xc = np.clip(x, 1e-12, 1 - 1e-12)
    f = np.log(xc / (1 - xc)); sf = se / ((hi_b - lo_b) * xc * (1 - xc))
    inv = lambda y: lo_b + (hi_b - lo_b) / (1 + np.exp(-y))
    return np.where(ok, inv(f - crit * sf), np.nan), np.where(ok, inv(f + crit * sf), np.nan)

def summarize(lo, hi, truth, held):
    lo = np.where(held, np.nan, lo); hi = np.where(held, np.nan, hi)
    cov = (lo <= truth) & (truth <= hi)
    below = hi < truth; above = lo > truth
    shown = ~np.isnan(lo)
    return f"{cov.mean():.4f} ({below.mean():.3f}/{above.mean():.3f})"

rows = []
for path in sorted(glob.glob(f"{D}/p_*.csv")):
    cols = list(pd.read_csv(path, nrows=0).columns)
    if "err" not in cols:  # a chunk with a failed fit appends an 'err' column to its rows
        cols = cols + ["err"]
    d = pd.read_csv(path, skiprows=1, names=cols)
    d = d[d.psi.notna() & d.err.isna()]
    label = d.label.iloc[0]
    gaussian = label in ("ho_hurdle", "lognormal06", "student", "lognormal")
    for nm, g in d.groupby("estimand"):
        g = g.sort_values("r")
        psi, se, t, a, nu = (g[c].to_numpy(float) for c in ("psi", "se", "truth", "a_hat", "nu"))
        av = g["a_var"].to_numpy(float) if "a_var" in g else np.full(len(g), np.nan)
        a_s = a * np.maximum(0.0, 1.0 - av / np.maximum(a * a, 1e-300))
        held = g.withheld.astype(object).fillna("").astype(str).ne("").to_numpy()
        err = psi - t
        out = dict(label=label, estimand=nm, R=len(g), med_nu=np.nanmedian(nu), med_a=np.median(a),
                   skew_est=stats.skew(psi), se_ratio=se.mean() / psi.std(ddof=1),
                   corr_a_err=np.corrcoef(a, err)[0, 1])
        out["N"] = summarize(psi - z * se, psi + z * se, t, held)
        if gaussian:
            out["T"] = summarize(psi - tq(nu) * se, psi + tq(nu) * se, t, held)
            out["EZ"] = summarize(*cf(psi, se, a, z), t, held)
            out["ET"] = summarize(*cf(psi, se, a, tq(nu)), t, held)
            out["ES"] = summarize(*cf(psi, se, a_s, tq(nu)), t, held)
            out["shrunk0"] = float(np.mean(a_s == 0))
            out["BC"] = summarize(*bca(psi, se, a), t, held)
            pa = os.path.join(D, f"pa_{label}.csv")
            if os.path.exists(pa):  # pooled-shape acceleration (pooled_accel.py), same frames
                ap = pd.read_csv(pa); ap = ap[ap.estimand == nm].set_index("r").reindex(g.r).a_pool.to_numpy(float)
                out["corr_ap_err"] = np.corrcoef(np.nan_to_num(ap), err)[0, 1]
                out["EP"] = summarize(*cf(psi, se, ap, tq(nu)), t, held)
                out["EPZ"] = summarize(*cf(psi, se, ap, z), t, held)
        elif nm.startswith("ate"):
            # inherit arm triggers
            arms = {k: d[(d.estimand == k)].set_index("r").reindex(g.r) for k in d.estimand.unique() if k != nm}
            e1 = [k for k in arms if k.startswith("ey[1]")][0]; e0 = [k for k in arms if k.startswith("ey[0]")][0]
            A1, A0 = arms[e1], arms[e0]
            heldi = held | A1.withheld.astype(object).fillna("").astype(str).ne("").to_numpy() | A0.withheld.astype(object).fillna("").astype(str).ne("").to_numpy()
            out["N"] = summarize(psi - z * se, psi + z * se, t, heldi)
            out["LG"] = summarize(*rl(psi, se, -1.0, 1.0, z), t, heldi)
            out["LT"] = summarize(*rl(psi, se, -1.0, 1.0, tq(nu)), t, heldi)
            p1, s1, p0, s0 = (A1.psi.to_numpy(), A1.se.to_numpy(), A0.psi.to_numpy(), A0.se.to_numpy())
            l1, u1 = rl(p1, s1, 0.0, 1.0, z); l0, u0 = rl(p0, s0, 0.0, 1.0, z)
            c = (s1 ** 2 + s0 ** 2 - se ** 2) / 2; rho = np.clip(c / (s1 * s0), -1, 1)
            dl1, du0, du1, dl0 = p1 - l1, u0 - p0, u1 - p1, p0 - l0
            L = psi - np.sqrt(np.maximum(dl1 ** 2 + du0 ** 2 - 2 * rho * dl1 * du0, 0))
            U = psi + np.sqrt(np.maximum(du1 ** 2 + dl0 ** 2 - 2 * rho * du1 * dl0, 0))
            out["MV"] = summarize(L, U, t, heldi)
            lo, hi = cf(psi, se, a, z)
            out["EZ"] = summarize(np.clip(lo, -1, 1), np.clip(hi, -1, 1), t, heldi)
            lo, hi = cf(psi, se, a_s, z)
            out["ESZ"] = summarize(np.clip(lo, -1, 1), np.clip(hi, -1, 1), t, heldi)
            out["rho_med"] = np.median(rho)
            out["withheld"] = heldi.mean()
        else:
            out["LG"] = summarize(*rl(psi, se, 0.0, 1.0, z), t, held)
            out["EZ"] = summarize(*cf(psi, se, a, z), t, held)
            out["withheld"] = held.mean()
        rows.append(out)
res = pd.DataFrame(rows)
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
for col in ("med_nu", "med_a", "skew_est", "se_ratio", "corr_a_err", "rho_med", "withheld", "shrunk0", "corr_ap_err"):
    if col in res: res[col] = res[col].astype(float).round(3)
print(res.astype(object).fillna("").to_string(index=False))
