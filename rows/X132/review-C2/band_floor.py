"""Plan C2 2.3, floor rule. Censoring-part variance of sum_i K_i w_i X_i, w_i = 1/max(S_i, f),
K_i ~ Bernoulli(S_i) given (L, T) (independent censoring, S = S_c(tau-) correct).
Compares the Monte Carlo variance over censoring draws with
  (a) the plan's estimate: sum_known K (1 - S)/S^2 X^2 on rows where the floor does not bind,
      floored rows' censoring term dropped;
  (b) the floored-weight IPCW form: sum_known K w^2 (1 - S) X^2 on every row.
"""
import numpy as np

rng = np.random.default_rng(20261204)
n = 2000
f = 0.05
L = rng.normal(size=n)
S = 1 / (1 + np.exp(-(1.2 + 1.6 * L)))          # retention just before tau, given (A, L, T)
S = np.clip(S, 0.005, 0.995)
X = 1.0 + 0.8 * L + rng.normal(size=n) * 0.5    # covariate, centred later
X = X - X.mean()
w = 1 / np.maximum(S, f)
bind = S < f
print(f"share of rows where the floor binds: {bind.mean():.3f}")
true_var = np.sum(w**2 * S * (1 - S) * X**2)
R = 20000
K = rng.random((R, n)) < S
tot = (K * w * X).sum(axis=1)
mc = tot.var()
est_a = ((K & ~bind) * (1 - S) / S**2 * X**2).sum(axis=1)
est_b = (K * w**2 * (1 - S) * X**2).sum(axis=1)
print(f"MC variance over censoring draws      {mc:12.1f}")
print(f"exact w^2 S(1-S) X^2 sum               {true_var:12.1f}")
print(f"(a) plan: floored rows dropped, mean   {est_a.mean():12.1f}  ratio {est_a.mean()/mc:.3f}")
print(f"(b) floored-weight IPCW, mean          {est_b.mean():12.1f}  ratio {est_b.mean()/mc:.3f}")
# z-statistic size of (sum - E)/sqrt(est) at 0.05 two-sided
E = np.sum(w * S * X)
for name, est in (("a", est_a), ("b", est_b)):
    z = (tot - E) / np.sqrt(est)
    print(f"({name}) |z| > 1.96 rate: {np.mean(np.abs(z) > 1.96):.4f}")
