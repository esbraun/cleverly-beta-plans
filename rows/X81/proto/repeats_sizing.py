"""X81 plan rev 3, section 5.1: R for `adaptive-iptw-repeats` by the shared arm-pooled rule.

Run from the cleverly-tmle checkout:  .venv/bin/python <this file>
Optional: SHIFT=<float> adds one shift to every reading (the pilot rerun of 5.1, uniform case).

Input: the 20 single-draw known-mechanism calibration cells of the `adaptive-iptw` gate study
(`tests/canonical/adaptive_iptw/property-replicates.parquet`), each read on the same 2,000 frames.

Rule (declared): `tests.studies.mtp_study_tools.replicates_from_pilot(readings, 2000)` over the
20 rows of the family. That is the shared arm-pooled rule with its per-arm screen
(`screen_half_width`), the pooled mean, tau = max(`tau_upper`, `tau_from_pilot`), the `OFF_MEAN`
defect test, and `smallest_replicates` (family >= 0.95, every cell >= 0.90, multiples of 400).

Duplicate rows. The rule takes its arms' pilot errors as independent; here 26 pairs of rows
correlate above 0.98, forming 7 distinct cells. The script measures what that does: it recomputes
the family-wise pass probability at the rule's R with the joint bootstrap covariance kept, one
departure per distinct cell (tau at its 80% upper bound under the correlated noise), and each
cell's own reading conditioned on. The rule's R stands only if that check is >= 0.95.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as tools  # noqa: E402

PILOT = 2000
BOOT = 4000
MC = 200_000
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


x = ratio(np.arange(PILOT)) + float(os.environ.get("SHIFT", "0"))
boot = np.array([ratio(rng.integers(0, PILOT, PILOT)) for _ in range(BOOT)])
S = np.cov(boot, rowvar=False)
sd = np.sqrt(np.diag(S))
corr = S / np.outer(sd, sd)
print(f"readings: min {x.min():.4f} max {x.max():.4f}; bootstrap SD {sd.min():.4f}-{sd.max():.4f} "
      f"(model sigma_P {tools.pilot_sigma(PILOT):.4f})")

# ---- the declared rule ------------------------------------------------------------------------
rule = tools.replicates_from_pilot(x.tolist(), PILOT)
half = tools.screen_half_width(PILOT)
print(f"per-arm screen: half-width {half:.4f}, max |x - 1| {np.abs(x - 1).max():.4f}, "
      f"all inside: {all(rule['screened'])}")
print(f"OFF_MEAN: |mean - 1| = {abs(rule['mean'] - 1):.4f} against {tools.OFF_MEAN}; "
      f"suspect: {rule['suspect']}")
print(f"tau used {rule['tau']:.4f} (tau_upper(2000, 20) {tools.tau_upper(PILOT, 20):.4f}, "
      f"tau_from_pilot {tools.tau_from_pilot(x, PILOT):.4f})")
R = rule["R"]
print(f"shared rule over the 20 rows: R = {R}, per-cell {rule['per_cell']:.4f}, "
      f"family {rule['family_wise']:.4f}")
if R is None:
    sys.exit("no R up to R_MAX: the rule marks the family a defect suspect (5.1, the pilot)")

# ---- the shared function at other arm counts, recorded beside it ------------------------------
for arms in (4, 7, 9, 20):
    print(f"  smallest_replicates(mean, 2000, {arms:2d}) at the agreeing-arms tau: "
          f"{tools.smallest_replicates(rule['mean'], PILOT, arms)[0]}")

# ---- the duplicate rows -----------------------------------------------------------------------
parent = list(range(20))


def root(i: int) -> int:
    while parent[i] != i:
        i = parent[i]
    return i


for i in range(20):
    for j in range(i + 1, 20):
        if corr[i, j] > 0.98:
            parent[root(j)] = root(i)
groups = sorted({root(i) for i in range(20)})
rep = [max((i for i in range(20) if root(i) == g), key=lambda i: abs(x[i] - 1)) for g in groups]
cross = max(corr[i, j] for i in range(20) for j in range(20) if root(i) != root(j))
spread = max(np.ptp(x[[i for i in range(20) if root(i) == g]]) for g in groups)
print(f"pairs with correlation > 0.98: "
      f"{sum(corr[i, j] > 0.98 for i in range(20) for j in range(i + 1, 20))}; distinct cells "
      f"{len(groups)}; largest spread inside one {spread:.4f}; largest correlation across {cross:.3f}")
x7, S7, sd7 = x[rep], S[np.ix_(rep, rep)], sd[rep]
seven = tools.replicates_from_pilot(x7.tolist(), PILOT)
print(f"  the rule over the 7 distinct cells as exchangeable arms: R = {seven['R']}, "
      f"tau {seven['tau']:.4f}, family at R_MAX {seven['family_wise']:.4f}")

L7 = np.linalg.cholesky(S7)
e7 = rng.standard_normal((MC, 7)) @ L7.T
u7 = rng.standard_normal((MC, 7))
ss7 = float(((x7 - x7.mean()) ** 2).sum())
tau_c = next(t for t in np.arange(0, 0.1, 0.0025)
             if (((v := e7 + t * u7) - v.mean(1, keepdims=True)) ** 2).sum(1).__le__(ss7).mean() <= 0.2)
one = np.ones(7)
P = np.outer(one, one) + tau_c**2 * np.eye(7)  # flat mean, one departure per distinct cell
G = P @ np.linalg.inv(P + S7)
m_post, V_post = G @ x7, P - G @ P
w, Q = np.linalg.eigh((V_post + V_post.T) / 2)
z_post = rng.standard_normal((MC, 7)) @ (Q * np.sqrt(np.clip(w, 0, None))).T
noise = rng.standard_normal((MC, 7)) @ L7.T


def check(r: int) -> tuple[float, float]:
    reading = m_post + z_post + np.sqrt(PILOT / r) * noise
    h = tools.Z * sd7 * np.sqrt(PILOT / r)
    ok = (reading - h > 0.93) & (reading + h < 1.07)
    return float(ok.all(axis=1).mean()), float(ok.mean(axis=0).min())


first = next(r for r in range(400, 40_001, 400) if check(r)[0] >= 0.95)
print(f"check (correlation kept, 7 cells, tau {tau_c:.4f}, readings conditioned on): "
      f"family at R={R} {check(R)[0]:.4f}, min cell {check(R)[1]:.4f}; first reaches 0.95 at {first}; "
      f"at 8400 {check(8400)[0]:.4f}")
assert check(R)[0] >= 0.95

# ---- what the declaration records -------------------------------------------------------------
print(f"expected red calibration rows at R={R}: {20 * (1 - rule['per_cell']):.3f}; "
      f"P(at least one) {1 - rule['family_wise']:.3f}")
cov_read = C.mean(axis=0)
s_pilot = np.sqrt(cov_read * (1 - cov_read) / PILOT)
p_true = cov_read + s_pilot * rng.standard_normal((20000, 20))
p_hat = p_true + np.sqrt(p_true * (1 - p_true) / R) * rng.standard_normal((20000, 20))
h = tools.Z * np.sqrt(p_hat * (1 - p_hat) / R)
print(f"coverage leg at R={R}: min cell pass {((p_hat - h > 0.92) & (p_hat + h < 0.98)).mean(0).min():.4f}")
hw = tools.Z * sd.max() * np.sqrt(PILOT / R)
print(f"99% half-width of an SE ratio at R={R}: {hw:.4f}; a red row reads above {1.07 - hw:.4f} "
      f"or below {0.93 + hw:.4f}, so its interval cannot contain 1")
