"""P03: known-truth check of the bound on a law with a real omitted binary confounder U.

Population (exact formulas, Monte Carlo over W at N = 4M): short and long regressions and
representers, cf_y = 1 - E(Y-g)^2 / E(Y-g_s)^2, cf_d = 1 - E a_s^2 / E a^2, rho = Cor(g-g_s, a-a_s),
S_s = sqrt(sigma_s^2 nu_s^2). Theorem 2 of Chernozhukov et al. (2026): theta_s - theta =
rho * sqrt(cf_y cf_d/(1-cf_d)) * S_s exactly. Then a cleverly fit that omits U, at the true
(cf_y, cf_d, rho), must put the far end of its bound at theta (asymptotic, judged in SE units).
Also: the population identity itself (exact to MC error) and the paper's worked example arithmetic.
"""
import sys, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.sensitivity.omitted_variable import _confounding_strength

THETA, GU, BU = 1.0, 1.5, 1.2
def law(n, rng):
    W1, W2 = rng.normal(size=n), rng.normal(size=n)
    U = rng.binomial(1, 0.5, n)
    lin = 0.5 * W1 - 0.3 * W2
    gl = expit(lin + BU * (U - 0.5))
    A = rng.binomial(1, gl)
    Y = THETA * A + W1 + 0.5 * W2 + GU * U + rng.normal(size=n)
    return W1, W2, U, lin, gl, A, Y

rng = np.random.default_rng(7)
W1, W2, U, lin, gl, A, Y = law(4_000_000, rng)
g1, g0 = expit(lin + BU * 0.5), expit(lin - BU * 0.5)
gs = 0.5 * (g1 + g0)
pu_a1 = 0.5 * g1 / gs; pu_a0 = 0.5 * (1 - g1) / (1 - gs)      # P(U=1 | A=a, W)
pu = np.where(A == 1, pu_a1, pu_a0)
Ql = THETA * A + W1 + 0.5 * W2 + GU * U
Qs = THETA * A + W1 + 0.5 * W2 + GU * pu
al = A / gl - (1 - A) / (1 - gl); as_ = A / gs - (1 - A) / (1 - gs)
theta_s = np.mean(THETA + GU * (pu_a1 - pu_a0))
sig2_s, sig2_l = np.mean((Y - Qs) ** 2), np.mean((Y - Ql) ** 2)
nu2_s, nu2_l = np.mean(1 / gs + 1 / (1 - gs)), np.mean(1 / gl + 1 / (1 - gl))
cf_y = 1 - sig2_l / sig2_s; cf_d = 1 - nu2_s / nu2_l
rho = np.corrcoef(Ql - Qs, al - as_)[0, 1]
S = np.sqrt(sig2_s * nu2_s)
pred = rho * _confounding_strength(cf_y, cf_d, 1.0) * S
print(f"population: theta={THETA} theta_s={theta_s:.4f} bias={theta_s-THETA:.4f} cf_y={cf_y:.4f} cf_d={cf_d:.4f} rho={rho:.4f}")
print(f"  sigma2_s={sig2_s:.4f} nu2_s={nu2_s:.4f} S={S:.4f}; theorem rho*C*S={pred:.4f} (|identity| holds to MC error: {abs(abs(pred)-abs(theta_s-THETA))<0.005})")

n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
rng = np.random.default_rng(11)
W1, W2, U, lin, gl, A, Y = law(n, rng)
df = pd.DataFrame({"W1": W1, "W2": W2, "A": A, "Y": Y})
study = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
fit = study.estimate(ATE(), outcome_learner=HistGradientBoostingRegressor(max_iter=200, random_state=0),
                     treatment_learner=HistGradientBoostingClassifier(max_iter=200, random_state=0),
                     cross_fit=True, q_bounds=(-15.0, 15.0), random_state=3)
e = fit["ate"]; el = fit.sensitivity.elements()
print(f"fit n={n}: psi={e.psi:.4f} se={e.std_error:.4f} (theta_s {theta_s:.4f}, z={(e.psi-theta_s)/e.std_error:.2f}); sigma2={el.sigma2:.4f} nu2={el.nu2:.4f}")
for r in (1.0, rho):
    b = fit.sensitivity.omitted_confounding(cf_y=cf_y, cf_d=cf_d, rho=r)
    print(f"  rho={r:.3f}: bound [{b.lower:.4f}, {b.upper:.4f}] limits [{b.ci_lower:.4f}, {b.ci_upper:.4f}]; "
          f"theta inside bound: {b.lower <= THETA <= b.upper}; (lower - theta)/se = {(b.lower-THETA)/e.std_error:.2f}")
bm = None
print("RV", fit.sensitivity.robustness_value())

# Paper worked example (Table 2, nonparametric, 401(k)): theta 7949, |bias| 4516, C_Y^2 0.04, C_D^2 0.03
s_np = 4516 / _confounding_strength(0.04, 0.03, 1.0)
print(f"paper: implied S = {s_np:.0f}; bound by library strength [{7949-4516:.0f}, {7949+4516:.0f}] vs published [3452; 12460]")
t = 7949 / s_np; print(f"paper: implied point RV = {(-t**2 + np.sqrt(t**4 + 4*t**2))/2:.4f} (published RVa 0.045 must be below it)")
