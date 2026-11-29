"""X81 plan rev 2, section 5.1: R for `adaptive-iptw-repeats` from the gate study's 2,000-draw readings.

Run from the cleverly-tmle checkout:  .venv/bin/python <this file>

Input: the 20 single-draw known-mechanism calibration cells of the `adaptive-iptw` gate study
(`tests/canonical/adaptive_iptw/property-replicates.parquet`, cells `*known_arms*` and
`*known_regimes*`). All 20 cells are read on the same 2,000 data frames (replicate-aligned), so
their SE-ratio estimates are correlated: targeted vs one-step correlate about 1.0, `ey0` arms and
`ey_never` regimes are the same estimate, and `ate`/`rr`/`or` are one estimate on three scales.

Model.
- The SE ratio of cell j is rho_j = mean(se_j) / sd(est_j). A joint bootstrap of the 2,000
  replicates (rows resampled together across cells) gives the readings x and their covariance S.
- Declared rule (the arm-pooled model of guide/studies.md "Sizing", correlation kept):
  rho_j = mu + u_g(j), mu flat, one u_g ~ N(0, tau^2) per distinct estimand (9), x = rho + eps,
  eps ~ N(0, S). tau = max(REML 80% upper bound, the shared rule's agreeing-arms floor at the
  effective k = 4). At R draws the study's reading is the posterior of rho plus N(0, S 2000 / R).
  Cell j passes when its 99% interval, half-width Z sd_j sqrt(2000 / R), lies inside
  [0.93, 1.07]; the family passes when all 20 do (Monte Carlo over the joint law).
- For comparison: the flat predictive (rho ~ N(x, S)), the plug-in with correlated noise
  (rho = x), and the review's independent plug-in product.
- Rule: the smallest multiple of 400 with family >= 0.95 and every cell >= 0.90.
- The coverage leg (99% interval inside [0.92, 0.98]) is checked per cell at the chosen R.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm

Z = float(norm.ppf(0.995))
LO, HI = 0.93, 1.07
PILOT = 2000
BOOT = 4000
MC = 400_000
rng = np.random.default_rng(20261129)

d = pd.read_parquet("tests/canonical/adaptive_iptw/property-replicates.parquet")
d = d[d.cell.str.contains("known_arms|known_regimes") & (d.property == "interval_calibration")]
est = d.pivot(index="replicate", columns="cell", values="estimate")
se = d.pivot(index="replicate", columns="cell", values="std_error")
cov = d.pivot(index="replicate", columns="cell", values="covered")
cells = list(est.columns)
E, S_, C = est.to_numpy(), se.to_numpy(), cov.to_numpy()
assert E.shape == (PILOT, 20) and np.isfinite(E).all() and np.isfinite(S_).all()


def ratio(idx: np.ndarray) -> np.ndarray:
    return S_[idx].mean(axis=0) / E[idx].std(axis=0, ddof=1)


x = ratio(np.arange(PILOT))
boot = np.array([ratio(rng.integers(0, PILOT, PILOT)) for _ in range(BOOT)])
S = np.cov(boot, rowvar=False)
sd = np.sqrt(np.diag(S))
corr = S / np.outer(sd, sd)
model_sd = 1.0692 / np.sqrt(2 * PILOT)

print(f"readings: min {x.min():.4f} max {x.max():.4f}; bootstrap SD {sd.min():.4f}-{sd.max():.4f} "
      f"(model c/sqrt(2P) = {model_sd:.4f})")
# effective number of independent cells: eigenvalue participation of the correlation matrix
ev = np.linalg.eigvalsh(corr)
print(f"effective independent cells (sum ev)^2 / sum ev^2 = {ev.sum() ** 2 / (ev ** 2).sum():.1f} of 20")
dup = [(a, b, corr[i, j]) for i, a in enumerate(cells) for j, b in enumerate(cells) if j > i and corr[i, j] > 0.98]
print(f"pairs with ratio-estimate correlation > 0.98: {len(dup)}")

L = np.linalg.cholesky(S + 1e-14 * np.eye(20))
noise = rng.standard_normal((MC, 20)) @ L.T


def passes(R: int, predictive: bool) -> tuple[float, np.ndarray]:
    k = np.sqrt((1 + PILOT / R) if predictive else PILOT / R)
    rho_hat = x + k * noise
    half = Z * sd * np.sqrt(PILOT / R)
    ok = (rho_hat - half > LO) & (rho_hat + half < HI)
    return float(ok.all(axis=1).mean()), ok.mean(axis=0)


def indep_plugin(R: int) -> float:
    s = sd * np.sqrt(PILOT / R)
    p = norm.cdf((HI - Z * s - x) / s) - norm.cdf((LO + Z * s - x) / s)
    return float(np.prod(np.clip(p, 0, 1)))



# ---- arm-pooled reading (guide/studies.md "Sizing"), correlated version ----------------------
# rho_j = mu + u_{g(j)}: one departure u_g ~ N(0, tau^2) per distinct estimand g (targeted and
# one-step share it; ey0 arms and ey_never regimes share it), mu flat. x = rho + eps, eps ~ N(0, S).
# tau is taken at its 80% one-sided upper bound from the REML profile likelihood.
from scipy.stats import chi2

def group(c: str) -> str:
    g = c.split("__")[0]
    return "ey0" if g == "ey_never" else g

groups = sorted({group(c) for c in cells})
A = np.array([[1.0 if group(c) == g else 0.0 for g in groups] for c in cells])
one = np.ones(20)
# S is singular (ey0 arms and ey_never regimes are the same estimate); a ridge of 1e-7, 0.04% of
# a cell's variance, makes it invertible without moving any reading.
Sr = S + 1e-7 * np.eye(20)

def reml(tau: float) -> float:
    V = tau**2 * A @ A.T + Sr
    Vi = np.linalg.inv(V)
    mu = (one @ Vi @ x) / (one @ Vi @ one)
    r = x - mu
    return -0.5 * (np.linalg.slogdet(V)[1] + np.log(one @ Vi @ one) + r @ Vi @ r)

grid = np.linspace(0, 0.06, 601)
ll = np.array([reml(t) for t in grid])
tau_hat = grid[ll.argmax()]
tau_reml_up = grid[(ll >= ll.max() - chi2.ppf(0.6, 1) / 2)].max()
# The floor of the shared rule (tests/studies/mtp_study_tools.py tau_upper): the 80% upper bound of
# tau when the arms agree, sigma_P sqrt(chi2.median(k-1) / chi2.ppf(0.2, k-1) - 1). It is read at
# k = 4, the effective number of independent cells (3.5, rounded up), not at the 9 distinct
# estimands, because the estimands' noise is correlated; fewer arms give the larger floor.
K_EFF = 4
sigma_P = float(np.sqrt(np.mean(np.diag(S))))
tau_floor = sigma_P * np.sqrt(chi2.median(K_EFF - 1) / chi2.ppf(0.2, K_EFF - 1) - 1)
tau_up = max(tau_reml_up, tau_floor)
print(f"distinct estimands: {len(groups)}; tau REML {tau_hat:.4f}, REML 80% upper {tau_reml_up:.4f}, "
      f"floor at k={K_EFF} {tau_floor:.4f}; tau used {tau_up:.4f}")

def posterior(tau: float) -> tuple[np.ndarray, np.ndarray]:
    P = 1.0 * np.outer(one, one) + tau**2 * A @ A.T  # v0 = 1 is flat on the SE-ratio scale
    G = P @ np.linalg.inv(P + Sr)
    return G @ x, P - G @ P

m_post, V_post = posterior(tau_up)
print(f"posterior means: min {m_post.min():.4f} max {m_post.max():.4f}; pooled mu "
      f"{(one @ np.linalg.inv(tau_up**2 * A @ A.T + Sr) @ x) / (one @ np.linalg.inv(tau_up**2 * A @ A.T + Sr) @ one):.4f}")
w, Q = np.linalg.eigh((V_post + V_post.T) / 2)
Lp = Q * np.sqrt(np.clip(w, 0, None))
z_post = rng.standard_normal((MC, 20)) @ Lp.T

def pooled(R: int) -> tuple[float, np.ndarray]:
    rho_hat = m_post + z_post + np.sqrt(PILOT / R) * noise
    half = Z * sd * np.sqrt(PILOT / R)
    ok = (rho_hat - half > LO) & (rho_hat + half < HI)
    return float(ok.all(axis=1).mean()), ok.mean(axis=0)

print("\n    R  pooled-family  min-cell | flat predictive  | plug-in correlated | independent plug-in")
chosen = None
for R in range(2400, 12001, 400):
    fam_q, cell_q = pooled(R)
    fam, _ = passes(R, True)
    fam_p, _ = passes(R, False)
    print(f"{R:5d}  {fam_q:13.3f}  {cell_q.min():8.3f} | {fam:15.3f}  | {fam_p:18.3f} | {indep_plugin(R):.3f}")
    if chosen is None and fam_q >= 0.95 and cell_q.min() >= 0.90:
        chosen = R
print(f"\nchosen R (arm-pooled predictive, family >= 0.95, cells >= 0.90): {chosen}")

fam, cell = pooled(chosen)
order = np.argsort(cell)
print(f"expected red calibration rows at R={chosen}: {np.sum(1 - cell):.3f}; "
      f"P(at least one) {1 - fam:.3f}")
print("weakest cells at chosen R:")
for i in order[:4]:
    print(f"  {cells[i]:55s} reading {x[i]:.4f}  posterior {m_post[i]:.4f}  pass {cell[i]:.3f}")
hi = np.argsort(-x)[:2]
for i in hi:
    print(f"  highest reading {cells[i]:47s} reading {x[i]:.4f}  posterior {m_post[i]:.4f}  pass {cell[i]:.3f}")
# coverage leg at the chosen R: 99% normal interval inside [0.92, 0.98], predictive over the reading
cov_read = C.mean(axis=0)
s_pilot = np.sqrt(cov_read * (1 - cov_read) / PILOT)
p_true = cov_read + s_pilot * rng.standard_normal((20000, 20))
p_hat = p_true + np.sqrt(p_true * (1 - p_true) / chosen) * rng.standard_normal((20000, 20))
h = Z * np.sqrt(p_hat * (1 - p_hat) / chosen)
cov_ok = ((p_hat - h > 0.92) & (p_hat + h < 0.98)).mean(axis=0)
print(f"coverage leg at R={chosen}: min cell pass {cov_ok.min():.4f}")
# where a 1.02-1.03 row lands at the chosen R
half = Z * sd.max() * np.sqrt(PILOT / chosen)
print(f"99% half-width of an SE ratio at R={chosen}: {half:.4f}; a row passes up to a point reading of {HI - half:.4f}")
