"""X149 probe 01: each public inference helper against a hand computation (exact checks).

Run from the cleverly-tmle clone: .venv/bin/python <plans>/rows/X149/probes/p01_helpers_by_hand.py
Prints one line per check: PASS or FAIL with the two numbers.
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

import cleverly.inference as I
from cleverly.inference import bootstrap as B

rng = np.random.default_rng(149)
results: list[tuple[str, bool, str]] = []


def check(name: str, got, want, tol: float = 1e-10) -> None:
    got_a, want_a = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
    ok = got_a.shape == want_a.shape and bool(
        np.all((np.isnan(got_a) & np.isnan(want_a)) | (np.abs(got_a - want_a) <= tol * (1 + np.abs(want_a))))
    )
    results.append((name, ok, f"got={got_a.ravel()[:4]} want={want_a.ravel()[:4]}"))


n = 500
ic = rng.gamma(2.0, size=n) - 2.0
ic2 = 0.6 * ic + rng.normal(size=n)
cluster = rng.integers(0, 37, size=n)

# influence_variance, unclustered: var(ddof=1)/n
check("influence_variance iid", I.influence_variance(ic), np.var(ic, ddof=1) / n)
# clustered: m/n^2 * var(S, ddof=1)
S = np.array([ic[cluster == c].sum() for c in np.unique(cluster)])
m = S.size
check("influence_variance cluster", I.influence_variance(ic, cluster), m / n**2 * np.var(S, ddof=1))
# arbitrary, non-contiguous labels give the same answer
labels = cluster * 7 + 1000
check("influence_variance cluster relabel", I.influence_variance(ic, labels), m / n**2 * np.var(S, ddof=1))
# singleton clusters collapse to iid
check("influence_variance singletons", I.influence_variance(ic, np.arange(n)), np.var(ic, ddof=1) / n)
# covariance matrix
M = np.column_stack([ic, ic2])
check("influence_covariance iid", I.influence_covariance(M), np.cov(M.T, ddof=1) / n)
SM = np.column_stack([[M[cluster == c, j].sum() for c in np.unique(cluster)] for j in range(2)])
check("influence_covariance cluster", I.influence_covariance(M, cluster), m / n**2 * np.cov(SM.T, ddof=1))
check("cluster_sums", I.cluster_sums(ic, labels), S)

# cross_validated_variance: V^-2 sum_v n_v^-2 sum_{i in v} IC^2
folds = np.array_split(rng.permutation(n), 5)
want = sum((ic[f] ** 2).sum() / len(f) ** 2 for f in folds) / 25
check("cross_validated_variance", I.cross_validated_variance(ic, folds), want)

# reference quantiles and Wald interval
check("reference_quantile normal", I.reference_quantile(0.05), stats.norm.ppf(0.975))
check("reference_quantile t", I.reference_quantile(0.05, 7.5), stats.t.ppf(0.975, 7.5))
check("wald_ci t", I.wald_ci(1.0, 0.5, df=10), (1 - stats.t.ppf(0.975, 10) * 0.5, 1 + stats.t.ppf(0.975, 10) * 0.5))
check("wald_ci margin", I.wald_ci(1.0, 0.5, margin=0.1), (1 - 1.959963984540054 * 0.5 - 0.1, 1 + 1.959963984540054 * 0.5 + 0.1))
check("two_sided_pvalue normal", I.two_sided_pvalue(1.0, 0.5), 2 * stats.norm.sf(2.0))
check("two_sided_pvalue t", I.two_sided_pvalue(1.0, 0.5, df=6), 2 * stats.t.sf(2.0, 6))
st, pv = I.wald_statistic(1.0, 0.2, 0.5)
check("wald_statistic", (st, pv), ((1.0 - 0.2) / 0.5, 2 * stats.norm.sf(1.6)))

# skew-widened t: K = 2 z^2 + 1, [psi - se*max(t, t - aK), psi + se*max(t, t + aK)]
z = stats.norm.ppf(0.975)
K = 2 * z**2 + 1
check("cornish_fisher_factor", I.cornish_fisher_factor(0.05), K)
for a in (0.03, -0.03, 0.0):
    t = stats.t.ppf(0.975, 12)
    want = (1 - 0.5 * max(t, t - a * K), 1 + 0.5 * max(t, t + a * K))
    check(f"skew_widened_ci a={a}", I.skew_widened_ci(1.0, 0.5, df=12, acceleration=a), want)

# curve acceleration: DiCiccio-Efron (6.6): sum D^3 / (6 (sum D^2)^1.5), D centred
D = ic - ic.mean()
check("curve_acceleration", I.curve_acceleration(ic), (D**3).sum() / (6 * (D**2).sum() ** 1.5))
check("bca_acceleration iid", B.bca_acceleration(ic), (D**3).sum() / (6 * (D**2).sum() ** 1.5))
# The code sums the raw curve within clusters and centres the sums; the docs say "the centred
# curve, summed within each cluster". The two agree when the curve has mean zero, as a targeted
# curve does; they differ by N_c * mean(IC) otherwise. Hand computation follows the code.
SD = np.array([ic[cluster == c].sum() for c in np.unique(cluster)])
SDc = SD - SD.mean()
check("bca_acceleration cluster", B.bca_acceleration(ic, cluster), (SDc**3).sum() / (6 * (SDc**2).sum() ** 1.5))

# Kish count: (sum d^2)^2 / sum d^4
check("kish_count", I.kish_count(ic), (D**2).sum() ** 2 / (D**4).sum())

# implied correlation and MOVER
v1, v0 = 0.04, 0.09
cov = 0.01
vd = v1 + v0 - 2 * cov
r = cov / math.sqrt(v1 * v0)
check("implied_correlation", I.implied_correlation(vd, v1, v0), r)
p1, l1, u1 = 0.6, 0.5, 0.68
p0, l0, u0 = 0.3, 0.22, 0.4
d = p1 - p0
lo = d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2 - 2 * r * (p1 - l1) * (u0 - p0))
hi = d + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2 - 2 * r * (u1 - p1) * (p0 - l0))
check("mover_ci", I.mover_ci(p1, (l1, u1), p0, (l0, u0), correlation=r), (lo, hi))
# symmetric arms: MOVER equals the difference's Wald interval for every r
s1, s0 = math.sqrt(v1), math.sqrt(v0)
got = I.mover_ci(p1, (p1 - z * s1, p1 + z * s1), p0, (p0 - z * s0, p0 + z * s0), correlation=r)
check("mover_ci symmetric = Wald", got, (d - z * math.sqrt(vd), d + z * math.sqrt(vd)))

# log ratio and log odds ratio curves
a1, a0 = 0.4, 0.25
c1, c0 = rng.normal(size=n), rng.normal(size=n)
lr, lric = I.log_ratio_influence(a1, c1, a0, c0)
check("log_ratio_influence", (lr, *lric[:3]), (math.log(a1 / a0), *(c1 / a1 - c0 / a0)[:3]))
lor, loric = I.log_odds_ratio_influence(a1, c1, a0, c0)
want_ic = c1 / (a1 * (1 - a1)) - c0 / (a0 * (1 - a0))
check("log_odds_ratio_influence", (lor, *loric[:3]), (math.log(a1 / (1 - a1) * (1 - a0) / a0), *want_ic[:3]))

# delta method: analytic gradient of psi1/psi0
val, dic = I.delta_method(lambda v: v[0] / v[1], [a1, a0], [c1, c0])
check("delta_method ratio", (val, *dic[:3]), (a1 / a0, *(c1 / a0 - a1 * c0 / a0**2)[:3]), tol=1e-6)

# BCa interval by hand (DiCiccio and Efron 1996)
draws = rng.normal(0.1, 1.0, size=199) + 0.3 * rng.exponential(size=199)
psi = 0.2
a_hat = B.bca_acceleration(ic)
z0 = stats.norm.ppf(((draws < psi).sum() + 0.5 * (draws == psi).sum()) / draws.size)
ordered = np.sort(draws)
lims = []
for q in (0.025, 0.975):
    zq = stats.norm.ppf(q)
    level = stats.norm.cdf(z0 + (z0 + zq) / (1 - a_hat * (z0 + zq)))
    pos = level * (draws.size + 1)
    rank = math.floor(pos) if q < 0.5 else math.ceil(pos)
    lims.append(ordered[min(max(rank, 1), draws.size) - 1])
got = B.bca_interval(draws, psi, a_hat, 0.05)
check("bca_interval", got, (*lims, z0))

for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + detail))
print(f"{sum(ok for _, ok, _ in results)}/{len(results)} pass")
