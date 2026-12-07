"""P02: the bound, robustness values, limits and contour by hand from the fit's own pieces.

Checks (exact): sigma2, nu2 (DR form 2 m(alpha) - alpha^2), representer from an independent
refit of the same sklearn nuisances (cross_fit=False); lower/upper = psi -/+ |rho| sqrt(cf_y cf_d /
(1-cf_d)) sqrt(sigma2 nu2); RV closed form; limits = edge -/+ z * sd(IF_psi -/+ s * IF_maxbias)/sqrt(n);
contour equals single calls; zero strength returns psi; monotone in each strength; rho scales.
"""
import numpy as np
from scipy import optimize, stats
from sklearn.linear_model import LinearRegression, LogisticRegression
from _common import guide_fit, ADJ

frame, study, fit = guide_fit()
psi = fit["ate"].psi
el = fit.sensitivity.elements()
print("elements:", el.estimand, "sigma2", el.sigma2, "nu2", el.nu2, "max_bias", el.max_bias, el.nu2_estimator)

# Independent refit of the nuisances on the same data
W = frame[list(ADJ)].to_numpy(); A = frame["A"].to_numpy(); Y = frame["Y"].to_numpy(); n = len(Y)
g = LogisticRegression(max_iter=1000).fit(W, A).predict_proba(W)[:, 1]
alpha = A / g - (1 - A) / (1 - g)
m_alpha = 1 / g + 1 / (1 - g)
nu2_dr = np.mean(2 * m_alpha - alpha ** 2)
nu2_plugin = np.mean(alpha ** 2)
print("hand nu2 DR", nu2_dr, "plugin E[alpha^2]", nu2_plugin, "lib", el.nu2, "rel diff", el.nu2 / nu2_dr - 1)
print("representer max abs diff vs hand:", np.max(np.abs(np.asarray(el.riesz_representer) - alpha)))
# Initial Q from LinearRegression on (A, W); library sigma2 uses Q*; compare both
X = np.column_stack([A, W])
q = LinearRegression().fit(X, Y)
Q = q.predict(X)
print("hand sigma2 (initial Q)", np.mean((Y - Q) ** 2), "lib (Q*)", el.sigma2)

S = np.sqrt(el.sigma2 * el.nu2)
print("max_bias == sqrt(s2 nu2):", np.isclose(el.max_bias, S, rtol=1e-12, atol=0))

def strength(cy, cd, rho=1.0):
    return abs(rho) * np.sqrt(cy * cd / (1 - cd))

for cy, cd, rho in [(0.05, 0.05, 1.0), (0.2, 0.01, 1.0), (0.01, 0.4, 0.5), (1.0, 0.3, -1.0), (0.0, 0.5, 1.0)]:
    b = fit.sensitivity.omitted_confounding(cf_y=cy, cf_d=cd, rho=rho)
    hand_lo, hand_hi = psi - strength(cy, cd, rho) * S, psi + strength(cy, cd, rho) * S
    print(f"cy={cy} cd={cd} rho={rho}: lib [{b.lower:.10f}, {b.upper:.10f}] hand [{hand_lo:.10f}, {hand_hi:.10f}] ok={np.allclose([b.lower,b.upper],[hand_lo,hand_hi],rtol=1e-12,atol=1e-12)}")
    # limits by hand: Theorem 4: lower limit = (psi - s S) - z * se(IF_psi - s IF_S)
    IF_psi = fit["ate"].influence_curve if hasattr(fit["ate"], "influence_curve") else None
    if IF_psi is not None and el.psi_max_bias is not None and b.ci_lower is not None:
        s = strength(cy, cd, rho)
        z = stats.norm.ppf(0.95)
        se_lo = np.std(np.asarray(IF_psi) - s * np.asarray(el.psi_max_bias), ddof=0) / np.sqrt(n)
        se_hi = np.std(np.asarray(IF_psi) + s * np.asarray(el.psi_max_bias), ddof=0) / np.sqrt(n)
        print(f"   limits lib [{b.ci_lower:.6f}, {b.ci_upper:.6f}] hand(z, ddof0) [{hand_lo - z*se_lo:.6f}, {hand_hi + z*se_hi:.6f}]")

# zero strength
b0 = fit.sensitivity.omitted_confounding(cf_y=0.0, cf_d=0.0)
print("zero strength returns psi:", b0.lower == psi == b0.upper, "limits", b0.ci_lower, b0.ci_upper, "estimate CI", fit["ate"].ci)

# RV closed form: cf/sqrt(1-cf) = |psi|/S  ->  cf^2 + (psi/S)^2 cf - (psi/S)^2 = 0
t = abs(psi) / S
rv_hand = (-t**2 + np.sqrt(t**4 + 4 * t**2)) / 2
rv = fit.sensitivity.robustness_value()
print("RV lib", rv, "hand", rv_hand)
# RV with null_hypothesis
rv1 = fit.sensitivity.omitted_confounding(null_hypothesis=1.0).robustness_value
t1 = abs(psi - 1.0) / S
print("RV(null=1) lib", rv1, "hand", (-t1**2 + np.sqrt(t1**4 + 4 * t1**2)) / 2)
# RVa by hand: smallest cf with lower limit == 0
def lower_limit(cf):
    return fit.sensitivity.omitted_confounding(cf_y=cf, cf_d=cf).ci_lower
rva_hand = optimize.brentq(lower_limit, 1e-6, 0.99, xtol=1e-12)
print("RVa lib", fit.sensitivity.omitted_confounding().robustness_value_ci, "root of lower limit", rva_hand)

# monotonicity in each strength
grid = np.linspace(0, 0.9, 10)
lows = [fit.sensitivity.omitted_confounding(cf_y=0.1, cf_d=c).lower for c in grid]
print("lower non-increasing in cf_d:", np.all(np.diff(lows) <= 0))
lows = [fit.sensitivity.omitted_confounding(cf_y=c, cf_d=0.1).lower for c in np.linspace(0, 1, 11)]
print("lower non-increasing in cf_y:", np.all(np.diff(lows) <= 0))

# contour vs single calls
c = fit.sensitivity.contour()
print(type(c).__name__, [a for a in dir(c) if not a.startswith("_")][:30])

# zero strength at level 0.975 reproduces the estimate's two-sided 95% interval (docstring of _limit)
b0 = fit.sensitivity.omitted_confounding(cf_y=0.0, cf_d=0.0, level=0.975)
print("zero strength level .975 limits", (b0.ci_lower, b0.ci_upper), "== CI", fit["ate"].ci,
      np.allclose((b0.ci_lower, b0.ci_upper), fit["ate"].ci, rtol=1e-12))
cf = c.to_frame(); print(cf.head(3)); print(cf.columns.tolist(), len(cf))
bad = 0
for _, r in cf.iterrows():
    keys = {k: r[k] for k in cf.columns if k in ("cf_y", "cf_d")}
    if len(keys) < 2: break
    b = fit.sensitivity.omitted_confounding(cf_y=float(r["cf_y"]), cf_d=float(r["cf_d"]))
    val = {"lower": b.lower, "upper": b.upper, "ci_lower": b.ci_lower, "ci_upper": b.ci_upper}[c.bound]
    if not np.isclose(r["value"], val, rtol=1e-12, atol=1e-14):
        bad += 1
print("contour bound", c.bound, "scale", c.scale, "cells disagreeing with single calls:", bad, "of", len(cf))

for bound in ("lower", "upper", "ci_lower", "ci_upper"):
    try:
        cc = fit.sensitivity.contour(bound=bound, rho=0.5)
        f = cc.to_frame(); r = f.iloc[123]
        b = fit.sensitivity.omitted_confounding(cf_y=float(r["cf_y"]), cf_d=float(r["cf_d"]), rho=0.5)
        print("contour", bound, "rho .5 cell 123 equal:", np.isclose(r["value"], getattr(b, bound), rtol=1e-12))
    except Exception as ex:
        print("contour", bound, type(ex).__name__, str(ex)[:200])
