"""X164 alarm A1 design test: the truths' Monte Carlo stability, and each gate's error rates at
the declared R.  Usage: python a1_design.py [pilot_dir].  Fails (exit 1) on any check.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probes"))
import _law5  # noqa: E402

from a1_read import BOOT, COVER_FLOOR, SE_BAND, TREND_PLATEAU, TREND_SHRINK  # noqa: E402

R = {2000: 3000, 8000: 3000, 32000: 4000}
R_DENSE = 6000
DENSE_CELLS = 4   # 2 dense laws (always, never) x 2 estimators
CELLS = 6
ok = True

# 1. Truth: two independent 4M-draw evaluations agree within 0.001 at horizon 5.
t1 = _law5.truth(); t2 = _law5.truth(seed=54321)
gap = max(abs(t1[k] - t2[k]) for k in t1 if k.endswith("t=5]"))
print(f"truth: max |seed 12345 - seed 54321| at horizon 5 = {gap:.5f}")
ok &= gap < 0.001

# 2. Coverage gates at nominal 0.95: false alarm of G1, false failure of G2's coverage part.
for n, r in R.items():
    p_one = binom.cdf(np.floor(COVER_FLOOR * r), r, 0.95)
    print(f"n={n} R={r}: P(one cell reads <= {COVER_FLOOR} | 0.95) = {p_one:.2e}; "
          f"any of {CELLS} <= {1 - (1 - p_one) ** CELLS:.2e}")
    ok &= 1 - (1 - p_one) ** CELLS < 0.01
# Power: a true coverage of 0.92 (the pilot's short 2k cells read 0.90-0.92) reads <= 0.935.
pw = binom.cdf(np.floor(COVER_FLOOR * 3000), 3000, 0.92)
print(f"G1 power at true coverage 0.92, R=3000: {pw:.4f}")
ok &= pw > 0.99
pw2 = binom.cdf(np.floor(COVER_FLOOR * 4000), 4000, 0.925)
print(f"G2 power to fail at true coverage 0.925, R=4000: {pw2:.4f}")

# 3. The SE-ratio rule by simulation: normal psi (or a t with the pilot's excess kurtosis, and
# with kurtosis 1 as a sensitivity), SE noise relative sd 0.1, the reader's bootstrap.  Gated at a
# true ratio of 1 (G2's six cells at R = 4,000; G3 is read below); the ratio grid is
# reported so the band's power against high (> 1) and low (< 1) SEs is declared.
rng = np.random.default_rng(2718)
kurt = 0.0
if len(sys.argv) > 1:
    import pandas as pd
    d = pd.concat(pd.read_csv(p) for p in Path(sys.argv[1]).glob("fits-n32000*.csv"))
    h5 = d[(d.horizon == 5) & (d.arm == "insample")]
    kurt = float(h5.groupby(["est", "estimand"]).psi.apply(lambda x: x.kurt()).max())
    print(f"pilot n=32000 horizon-5 max excess kurtosis of psi: {kurt:.3f}")


def band_outcome(r, ratio, k, se_noise=0.1):
    """One simulated cell: (coverage, bootstrap 99% SE-ratio interval)."""
    if k > 0:   # a t with matching excess kurtosis 6/(df-4)
        df = 4 + 6 / k
        z = rng.standard_t(df, r) / np.sqrt(df / (df - 2))
    else:
        z = rng.standard_normal(r)
    se = ratio * (1 + se_noise * rng.standard_normal(r))
    idx = rng.integers(0, r, size=(BOOT // 4, r))
    ratios = se[idx].mean(axis=1) / z[idx].std(axis=1, ddof=1)
    lo, hi = np.quantile(ratios, [0.005, 0.995])
    return float(np.mean(np.abs(z) <= 1.959964 * se)), lo, hi


def pass_prob(r, ratio, k, sims=300):
    """G2's SE-band part: the interval lies inside the band."""
    passes = 0
    for _ in range(sims):
        _, lo, hi = band_outcome(r, ratio, k)
        passes += SE_BAND[0] <= lo and hi <= SE_BAND[1]
    return passes / sims


def g3_split(r, ratio, sims=300):
    """G3 per dense cell: fail (coverage < floor or interval wholly below the band, 0.93), red
    (nominal coverage, interval wholly below 1 or reaching below 0.93; diagnosed by the dense
    n = 8,000 rung), high (noted), pass. SE noise 0.05 as in the pilot's dense cells."""
    o = dict.fromkeys(("fail", "red", "high", "inside"), 0)
    for _ in range(sims):
        cov, lo, hi = band_outcome(r, ratio, 0.0, se_noise=0.05)
        o["fail" if cov < COVER_FLOOR or hi < SE_BAND[0] else
          "red" if hi < 1 or lo < SE_BAND[0] else
          "high" if hi > SE_BAND[1] else "inside"] += 1
    return {q: v / sims for q, v in o.items()}


p = pass_prob(R[32000], 1.0, kurt, sims=400)
print(f"G2: SE-ratio rule pass probability per cell at ratio 1, R={R[32000]}: {p:.3f}; family "
      f"of {CELLS} (independent, a lower bound): {p ** CELLS:.3f}")
ok &= p ** CELLS >= 0.95
for k in sorted({kurt, 1.0}):
    grid = {q: pass_prob(R[32000], q, k) for q in (0.96, 0.97, 1.03, 1.04, 1.05)}
    print(f"G2 R={R[32000]} kurtosis {k:.2f}: pass probability by true ratio "
          + ", ".join(f"{q}: {v:.2f}" for q, v in grid.items()))

# 4. G3 at R = 6,000 over 4 dense cells: at a true ratio of 1 a cell is not fail and not red
# (a high band passes) with family probability >= 0.95; the split by true ratio is declared.
s1 = g3_split(R_DENSE, 1.0, sims=400)
p3 = 1 - s1["fail"] - s1["red"]
print(f"G3 R={R_DENSE} ratio 1: per cell {s1}; family of {DENSE_CELLS} passes "
      f"(independent, a lower bound): {p3 ** DENSE_CELLS:.3f}")
ok &= p3 ** DENSE_CELLS >= 0.95
for q in (0.94, 0.96, 0.97, 1.03, 1.05):
    print(f"G3 R={R_DENSE} true ratio {q}: " + ", ".join(
        f"{a}: {v:.2f}" for a, v in g3_split(R_DENSE, q).items()))
p_one = binom.cdf(np.floor(COVER_FLOOR * R_DENSE) - 1, R_DENSE, 0.95)
print(f"G3: P(any of {DENSE_CELLS} dense cells reads < {COVER_FLOOR} | 0.95) = "
      f"{1 - (1 - p_one) ** DENSE_CELLS:.2e}")
ok &= 1 - (1 - p_one) ** DENSE_CELLS < 0.01


# 5. Trend reading error rates under the declared interval rule: each failing 32k cell's deficit
# ratio between rungs, max(1 - SE ratio, |bias| / sd), its 95% interval from independent
# bootstraps of the two rungs; worst read over failing cells (plateau > unclear > shrinking).
# Scenarios use the pilot's 32k deficits (never 0.115, contrast 0.104, always 0.045).
TB = 250   # bootstrap draws per rung here (the reader uses 1,000)


def boot_deficits(r, ratio):
    z = rng.standard_normal(r)
    se = ratio * (1 + 0.03 * rng.standard_normal(r))
    idx = rng.integers(0, r, size=(TB, r))
    zz, ss = z[idx], se[idx]
    sd = zz.std(axis=1, ddof=1)
    b = np.maximum(1 - ss.mean(axis=1) / sd, np.abs(zz.mean(axis=1)) / sd)
    sd0 = z.std(ddof=1)
    q = se.mean() / sd0
    q_lo = np.quantile(ss.mean(axis=1) / sd, 0.005)
    return b, np.mean(np.abs(z) <= 1.959964 * se), q_lo


def trend_scenario(cells, sims=200):
    out = dict.fromkeys(("plateau", "unclear", "shrinking", "none failing"), 0)
    for _ in range(sims):
        reads = []
        for r8, r32 in cells:
            b32, cov, q_lo = boot_deficits(R[32000], r32)
            if not (cov < COVER_FLOOR or q_lo < SE_BAND[0]):
                continue
            b8, _, _ = boot_deficits(R[8000], r8)
            ratio = b8 / b32
            med, lo, hi = np.quantile(ratio, [0.5, 0.025, 0.975])
            reads.append("plateau" if med <= TREND_PLATEAU and hi < TREND_SHRINK else
                         "shrinking" if med >= TREND_SHRINK and lo > TREND_PLATEAU else "unclear")
        key = next((t for t in ("plateau", "unclear", "shrinking") if t in reads), "none failing")
        out[key] += 1
    return {k: round(v / sims, 3) for k, v in out.items()}


D32 = (0.115, 0.104, 0.045)
sq = [(1 - 2 * d, 1 - d) for d in D32]
scen = {"n^-1/2 (deficit x2 per 4x)": sq,
        "pilot pace (x1.67 per 4x)": [(1 - 1.67 * d, 1 - d) for d in D32],
        "1/n (x4 per 4x)": [(1 - 4 * d, 1 - d) for d in D32[:2]] + [(1 - 2 * D32[2], 1 - D32[2])],
        "n^-1/2, always cell flat at 0.955": sq[:2] + [(0.955, 0.955)],
        "true plateau (flat)": [(1 - d, 1 - d) for d in D32]}
reads = {}
for name, cells in scen.items():
    reads[name] = trend_scenario(cells)
    print(f"trend {name}: {reads[name]}")
# Declared limits: a true plateau reads plateau at >= 0.90; n^-1/2 and the pilot pace read
# plateau at <= 0.05 (a wrong F5 major); the rest go to unclear, which routes to the 128k rung.
ok &= reads["true plateau (flat)"]["plateau"] >= 0.90
ok &= reads["n^-1/2 (deficit x2 per 4x)"]["plateau"] <= 0.05
ok &= reads["pilot pace (x1.67 per 4x)"]["plateau"] <= 0.05


# 6. A red dense control's diagnosis: its deficit ratio from n = 2,000 to the declared dense
# n = 8,000 rung (R = 6,000 each), read by the same trend rule, worst over the red cells of the
# 4 dense cells (plateau > unclear > shrinking > gone). Scenarios: all 4 cells at a true 2k
# ratio q, and at 8k the shortfall halves (n^-1/2), quarters (1/n), or stays (a defect).
def dense_trend(q2, q8, sims=200):
    out = dict.fromkeys(("plateau", "unclear", "shrinking", "not red"), 0)
    for _ in range(sims):
        reads = []
        for _c in range(DENSE_CELLS):
            b2, cov, _ = boot_deficits(R_DENSE, q2)
            z_hi = np.quantile(b2, 0.005)   # deficit >= 1 - hi: red when 1 - ratio_hi > 0
            if not (z_hi > 0 and cov >= COVER_FLOOR):
                continue
            b8, _, _ = boot_deficits(R_DENSE, q8)
            ratio = b2 / b8
            med, lo, hi = np.quantile(ratio, [0.5, 0.025, 0.975])
            reads.append("plateau" if med <= TREND_PLATEAU and hi < TREND_SHRINK else
                         "shrinking" if med >= TREND_SHRINK and lo > TREND_PLATEAU else "unclear")
        key = next((t for t in ("plateau", "unclear", "shrinking") if t in reads), "not red")
        out[key] += 1
    return {k: round(v / sims, 3) for k, v in out.items()}


dreads = {}
for q2 in (0.96, 0.97):
    d = 1 - q2
    for name, q8 in (("n^-1/2", 1 - d / 2), ("1/n", 1 - d / 4), ("defect (flat)", q2)):
        dreads[(q2, name)] = dense_trend(q2, q8)
        print(f"dense trend 2k ratio {q2}, 8k {name} ({q8:.4f}): {dreads[(q2, name)]}")
# Declared limit: a benign n^-1/2 or 1/n shortfall reads plateau (a wrong F5 major) at <= 0.10;
# unclear routes to a non-major F5 judged at the findings review. Power against a true defect
# is reported, not gated.
for q2 in (0.96, 0.97):
    for name in ("n^-1/2", "1/n"):
        ok &= dreads[(q2, name)]["plateau"] <= 0.10
print("DESIGN TEST", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
