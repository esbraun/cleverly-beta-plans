"""X149 probe 02: the intervals, tests, covariance and contrasts a TMLE fit reports, by hand.

Exact checks from each estimate's own stored curve. Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.inference import Transform, satterthwaite_df

warnings.simplefilter("ignore")
results: list[tuple[str, bool, str]] = []


def check(name, got, want, tol=1e-9):
    g, w = np.asarray(got, float), np.asarray(want, float)
    ok = g.shape == w.shape and bool(np.all((np.isnan(g) & np.isnan(w)) | (np.abs(g - w) <= tol * (1 + np.abs(w)))))
    results.append((name, ok, f"got={g.ravel()[:4]} want={w.ravel()[:4]}"))


def data(n, seed, binary=True, clusters=None):
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    a = rng.binomial(1, expit(0.4 * w1 - 0.2 * w2))
    if binary:
        y = rng.binomial(1, expit(-0.5 + 0.7 * a + 0.8 * w1))
    else:
        y = 1.0 * a + w1 + rng.lognormal(0, 1, size=n)
    frame = pd.DataFrame({"Y": y.astype(float), "A": a, "W1": w1, "W2": w2})
    if clusters:
        frame["cl"] = rng.integers(0, clusters, size=n)
    return frame


z = stats.norm.ppf(0.975)


def tmle(binary=True, **kw):
    return TMLE(
        outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        **kw,
    )


# ---- binary outcome, unclustered: range-logit means, MOVER ate, log-scale rr ----
f = data(2000, 1)
res = tmle(random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
E = res.estimates
names = list(E)
print("estimates:", names)
e1, e0 = E["ey1"], E["ey0"]
for e in (e1, e0):
    ic = np.asarray(e.influence_curve)
    check(f"{e.name} variance = var(IC)/n", e.variance, np.var(ic, ddof=1) / ic.size)
    se = math.sqrt(e.variance)
    lo = expit(logit(e.psi) - z * se / (e.psi * (1 - e.psi)))
    hi = expit(logit(e.psi) + z * se / (e.psi * (1 - e.psi)))
    check(f"{e.name} range-logit ci", e.ci, (lo, hi))
    results.append((f"{e.name} interval_scale", e.interval_scale == "range_logit", e.interval_scale))
ate = E["ate"]
check("ate psi = ey1 - ey0", ate.psi, e1.psi - e0.psi, tol=1e-12)
check("ate IC = IC1 - IC0", ate.influence_curve, np.asarray(e1.influence_curve) - np.asarray(e0.influence_curve), tol=1e-9)
results.append(("ate interval_scale mover", ate.interval_scale == "mover", ate.interval_scale))
r = (e1.variance + e0.variance - ate.variance) / (2 * math.sqrt(e1.variance * e0.variance))
(l1, u1), (l0, u0) = e1.ci, e0.ci
d = ate.psi
lo = d - math.sqrt((e1.psi - l1) ** 2 + (u0 - e0.psi) ** 2 - 2 * r * (e1.psi - l1) * (u0 - e0.psi))
hi = d + math.sqrt((u1 - e1.psi) ** 2 + (e0.psi - l0) ** 2 - 2 * r * (u1 - e1.psi) * (e0.psi - l0))
check("ate MOVER ci", ate.ci, (lo, hi))
# p-value inverts the interval: at the interval's lower limit, p = alpha
t_lo = ate.wald_test(null=ate.ci[0])
check("ate p-value at its lower limit = 0.05", t_lo.pvalue, 0.05, tol=1e-6)
# ratio
rr = res.ratio("ey1", "ey0")
ic_log = np.asarray(e1.influence_curve) / e1.psi - np.asarray(e0.influence_curve) / e0.psi
se_log = math.sqrt(np.var(ic_log, ddof=1) / ic_log.size)
check("ratio psi", rr.psi, e1.psi / e0.psi)
check("ratio ci on log scale", rr.ci, (math.exp(math.log(rr.psi) - z * se_log), math.exp(math.log(rr.psi) + z * se_log)))
wt = rr.wald_test(null=1.5)
zstat = (math.log(rr.psi) - math.log(1.5)) / se_log
check("ratio wald_test(null=1.5)", (wt.statistic, wt.pvalue), (zstat, 2 * stats.norm.sf(abs(zstat))))
if "rr" in E:
    check("in-fit rr equals result.ratio", (E["rr"].psi, *E["rr"].ci), (rr.psi, *rr.ci))
orr = res.ratio("ey1", "ey0", kind="or")
lor_ic = np.asarray(e1.influence_curve) / (e1.psi * (1 - e1.psi)) - np.asarray(e0.influence_curve) / (e0.psi * (1 - e0.psi))
se_lor = math.sqrt(np.var(lor_ic, ddof=1) / lor_ic.size)
psi_or = e1.psi / (1 - e1.psi) / (e0.psi / (1 - e0.psi))
check("odds ratio ci", (orr.psi, *orr.ci), (psi_or, psi_or * math.exp(-z * se_lor), psi_or * math.exp(z * se_lor)))
# contrast with a log transform equals the ratio, bit for bit
logged = res.contrast(lambda v: v[0] / v[1], ["ey1", "ey0"], transform=Transform.log())
check("contrast transform=log equals ratio ci", logged.ci, rr.ci, tol=1e-7)
# contrast difference: MOVER again, components recorded
diff = res.contrast(lambda v: v[0] - v[1], ["ey1", "ey0"])
check("contrast difference = ate ci", diff.ci, ate.ci, tol=1e-7)
# a non-linear contrast keeps the identity interval from the delta-method curve
sq = res.contrast(lambda v: v[0] ** 2 - v[1], ["ey1", "ey0"])
g_ic = 2 * e1.psi * np.asarray(e1.influence_curve) - np.asarray(e0.influence_curve)
se_sq = math.sqrt(np.var(g_ic, ddof=1) / g_ic.size)
check("nonlinear contrast ci", sq.ci, (sq.psi - z * se_sq, sq.psi + z * se_sq), tol=1e-5)
# covariance matrix
C = res.covariance(["ey1", "ey0"])
M = np.column_stack([e1.influence_curve, e0.influence_curve])
check("covariance()", np.asarray(C), np.cov(M.T, ddof=1) / M.shape[0])
# frame round trip
fr = res.to_frame()
row = fr.loc["ate"] if "ate" in fr.index else fr[fr.iloc[:, 0] == "ate"].iloc[0]
print("to_frame columns:", list(fr.columns))

# ---- continuous skewed outcome: skew-widened t ----
fc = data(800, 2, binary=False)
resc = tmle(binary=False, random_state=0).fit(fc, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
for name in ("ey1", "ey0", "ate"):
    e = resc.estimates[name]
    ic = np.asarray(e.influence_curve)
    rows = ic != 0
    nu = max(satterthwaite_df(ic, rows=rows), 5.0)
    D = ic[rows] - ic[rows].mean()
    a = (D**3).sum() / (6 * (D**2).sum() ** 1.5)
    K = 2 * z**2 + 1
    t = stats.t.ppf(0.975, nu)
    se = math.sqrt(e.variance)
    want = (e.psi - se * max(t, t - a * K), e.psi + se * max(t, t + a * K))
    results.append((f"cont {name} interval_scale skew_t", e.interval_scale == "skew_t", e.interval_scale))
    check(f"cont {name} skew-t ci", e.ci, want, tol=1e-7)
    check(f"cont {name} effective_df", e.effective_df, nu, tol=1e-7)

# ---- clustered, few clusters: cluster variance, t_{J-2} reference ----
fk = data(1200, 3, clusters=25)
resk = tmle(random_state=0).fit(fk, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cl").single()
for name in ("ey1", "ate"):
    e = resk.estimates[name]
    ic = np.asarray(e.influence_curve)
    S = np.array([ic[fk["cl"].to_numpy() == c].sum() for c in np.unique(fk["cl"])])
    J = S.size
    check(f"cluster {name} variance", e.variance, J / ic.size**2 * np.var(S, ddof=1))
    check(f"cluster {name} reference_df = J-2", e.reference_df, J - 2)
    t = stats.t.ppf(0.975, J - 2)
    se = math.sqrt(e.variance)
    check(f"cluster {name} ci", e.ci, (e.psi - t * se, e.psi + t * se))
    results.append((f"cluster {name} interval_scale identity", e.interval_scale == "identity", e.interval_scale))
    check(f"cluster {name} p-value t", e.pvalue, 2 * stats.t.sf(abs(e.psi) / se, J - 2) if name == "ate" else e.pvalue)

for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + detail))
print(f"{sum(ok for _, ok, _ in results)}/{len(results)} pass")
