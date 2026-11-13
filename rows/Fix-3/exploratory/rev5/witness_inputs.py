"""Rev 5 exploratory, DIAGNOSIS laws only (probe.py CSVs): the inputs rev5_sizing.py needs for
the owner cells, paired gains and deliberate-mutation witnesses of the PR 3 study.

WO: the skew-widened interval (plan 9.3): psi - se max(t, t - a K), psi + se max(t, t + a K),
K = 2 z^2 + 1, t = t_{max(nu,5)}, a = the curve's acceleration (DiCiccio-Efron (6.6)).
WO_flip: the same with -a (the mutation: widen the wrong side).
MV: correlated MOVER on range-logit arm intervals (plan 9.2); MV_swap: the mutation that pairs
each arm's wrong side (L from u1 and l0, U from l1 and u0).
Prints (coverage, below, above) per interval, and the discordant counts b (first covers, second
misses) and c (reverse) per 1,000 fits for the paired gains.  Withheld fits count as misses.
Usage: python witness_inputs.py <dir with p_*.csv>
"""
import sys
import numpy as np, pandas as pd
from scipy import stats

D = sys.argv[1]; z = stats.norm.ppf(.975); K = 2 * z * z + 1


def load(label):
    path = f"{D}/p_{label}.csv"
    cols = list(pd.read_csv(path, nrows=0).columns); cols = cols if "err" in cols else cols + ["err"]
    d = pd.read_csv(path, skiprows=1, names=cols)
    return d[d.psi.notna() & d.err.isna()]


def rl(psi, se, lo_b, hi_b):
    x = np.clip((psi - lo_b) / (hi_b - lo_b), 1e-12, 1 - 1e-12)
    f = np.log(x / (1 - x)); sf = se / ((hi_b - lo_b) * x * (1 - x))
    inv = lambda y: lo_b + (hi_b - lo_b) / (1 + np.exp(-y))
    return inv(f - z * sf), inv(f + z * sf)


def read(lo, hi, t, held):
    cov = (lo <= t) & (t <= hi) & ~held
    return cov, f"{cov.mean():.4f} ({np.mean((hi < t) & ~held):.4f}/{np.mean((lo > t) & ~held):.4f})"


def gain(c1, c2):
    return f"b {1000 * np.mean(c1 & ~c2):.1f} c {1000 * np.mean(~c1 & c2):.1f} per 1000"


for label, nm in (("ho_hurdle", "ey[1][V=2]"), ("lognormal06", "ey[1][V=2]"), ("ho_hurdle", "ate[V=2]"),
                  ("student", "ey[1][V=2]"), ("student", "ate[V=2]")):
    g = load(label); g = g[g.estimand == nm]
    psi, se, t, a, nu = (g[c].to_numpy(float) for c in ("psi", "se", "truth", "a_hat", "nu"))
    held = g.withheld.astype(object).fillna("").astype(str).ne("").to_numpy()
    tq = stats.t.ppf(.975, np.maximum(np.nan_to_num(nu, nan=1e9), 5))
    cT, sT = read(psi - tq * se, psi + tq * se, t, held)
    cW, sW = read(psi - se * np.maximum(tq, tq - a * K), psi + se * np.maximum(tq, tq + a * K), t, held)
    cF, sF = read(psi - se * np.maximum(tq, tq + a * K), psi + se * np.maximum(tq, tq - a * K), t, held)
    cN, sN = read(psi - z * se, psi + z * se, t, held)
    print(f"{label:12s} {nm:11s} R={len(g)}  N {sN}  T {sT}  WO {sW}  WO_flip {sF}  WO-vs-T {gain(cW, cT)}  WO-vs-N {gain(cW, cN)}")

for label in ("ho_sparse_treat", "boundary_1000", "rare"):
    d = load(label)
    nm = "ate" if label == "ho_sparse_treat" else "ate[V=2]"
    g = d[d.estimand == nm].sort_values("r")
    arms = {k: d[d.estimand == k].set_index("r").reindex(g.r) for k in d.estimand.unique() if k != nm}
    A1 = arms[[k for k in arms if k.startswith("ey[1]")][0]]; A0 = arms[[k for k in arms if k.startswith("ey[0]")][0]]
    held = (g.withheld.astype(object).fillna("").astype(str).ne("").to_numpy()
            | A1.withheld.astype(object).fillna("").astype(str).ne("").to_numpy()
            | A0.withheld.astype(object).fillna("").astype(str).ne("").to_numpy())
    psi, se, t = (g[c].to_numpy(float) for c in ("psi", "se", "truth"))
    p1, s1, p0, s0 = A1.psi.to_numpy(), A1.se.to_numpy(), A0.psi.to_numpy(), A0.se.to_numpy()
    l1, u1 = rl(p1, s1, 0.0, 1.0); l0, u0 = rl(p0, s0, 0.0, 1.0)
    rho = np.clip((s1**2 + s0**2 - se**2) / 2 / (s1 * s0), -1, 1)
    def mover(dl1, du0, du1, dl0, r):
        return (psi - np.sqrt(np.maximum(dl1**2 + du0**2 - 2 * r * dl1 * du0, 0)),
                psi + np.sqrt(np.maximum(du1**2 + dl0**2 - 2 * r * du1 * dl0, 0)))
    cM, sM = read(*mover(p1 - l1, u0 - p0, u1 - p1, p0 - l0, rho), t, held)
    cS, sS = read(*mover(u1 - p1, p0 - l0, p1 - l1, u0 - p0, rho), t, held)
    c0, s0r = read(*mover(p1 - l1, u0 - p0, u1 - p1, p0 - l0, 0 * rho), t, held)
    cN, sN = read(psi - z * se, psi + z * se, t, held)
    print(f"{label:15s} {nm:9s} R={len(g)} withheld {held.mean():.4f}  N {sN}  MV {sM}  MV_swap {sS}  MV_rho0 {s0r}  "
          f"MV-vs-N {gain(cM, cN)}  |MV-MV_rho0| max endpoint {np.nanmax(np.abs(mover(p1 - l1, u0 - p0, u1 - p1, p0 - l0, rho)[0] - mover(p1 - l1, u0 - p0, u1 - p1, p0 - l0, 0 * rho)[0])):.2e}")
