"""C1: the rev 2.1 calibration rule with its declared cap, and how often a correct
implementation goes red, across true SE ratios inside the gate's band.

Rule (declared before P2 and P5).  R is the smallest multiple of 400 at which the union bound
over arms of the predictive failure probability (X32a's pooled reading within each arm, tau
at its 80% bound from every arm) is at most 0.016333.  If no R up to 50,000 meets it, R is
50,000 and the gate gives the verdict: the cap is not a diagnosis.  A red calibration verdict
is the only route to a diagnosis.

For each true pattern and pilot size: P(cap), the median and mean R, and P(red): the mean over
pilots of the union bound, over the gated cells, of P(cell fails its two-sided gate | R, true
ratio) (X32a _calibration_pass, bias 0).  Cost: pilot plus E[R], one replicate costing one
pilot draw (timing_rev2.out).  Arms: IPSI C1 (15 labels), C3 (5), C6 (5), Kim correlations;
SDR C1 (13), C3 (5), C6 (5), X32a correlations.  Left out: the C4 cell and SDR's one-sided C5,
which are easier to pass than a two-sided arm.

usage: python calibration_cap.py IPSI|SDR
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

import rev21_rules as R

STUDY = sys.argv[1] if len(sys.argv) > 1 else "IPSI"
FIVE_I = [(0.5, 3, None), (1.0, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)]
T3 = ["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"]
if STUDY == "IPSI":
    PC = R.L.with_latent(R.L.CONTINUOUS.paths)
    WC = PC["p"].to_numpy()
    cur = {}
    for d in (0.5, 1.0, 2.0):
        psi, phi, _ = R.K.eif(PC, WC, d, 3)
        cur[d] = phi - psi
    S = np.array([cur[d] if ref is None else cur[d] - cur[ref] for d, h, ref in FIVE_I])
    cov = (S * WC) @ S.T
    c6 = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
    ARMS = [R.ipsi_correlations(R.IPSI_PRIMARY), R.ipsi_correlations(FIVE_I), c6]
else:
    ARMS = [R.sdr_correlations(R.SDR_PRIMARY), R.sdr_correlations(T3), R.sdr_correlations(T3)]

T = {}
for line in (Path(__file__).resolve().parent / "timing_rev2.out").read_text().splitlines():
    kind, n, folds, q, sec = line.split()
    T[(kind, int(n), int(folds), q)] = float(sec.rstrip("s"))
PER_DRAW = (  # every calibration arm the pilot and the run fit, seconds per draw
    T[("ipsi", 8000, 1, "backoff")] * 2 + T[("ipsi", 8000, 5, "backoff")] if STUDY == "IPSI"
    else T[("sdr", 8000, 1, "backoff")] * 2 + T[("sdr", 8000, 5, "backoff")] + T[("sdr", 8000, 5, "boosted")]
)


def run(truths, pilot, sims=400, seed=41):
    rng = np.random.default_rng(seed)
    sr = 1.0 / (2.0 * (pilot - 1))
    chols = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in ARMS]
    sizes, capped, red = [], 0, []
    for _ in range(sims):
        groups = [R.P.PilotGroup(t + np.sqrt(sr) * t * (ch @ rng.standard_normal(len(c))), sr * c ** 2)
                  for t, ch, c in zip(truths, chols, ARMS)]
        tau = R.P.heterogeneity_bound(groups)
        r, met = R.calibration_size(groups, tau)
        sizes.append(r)
        capped += not met
        red.append(R.gate_red_bound(r, truths))
    sizes = np.array(sizes)
    cost = (pilot + sizes.mean()) * PER_DRAW / 3600.0
    return capped / sims, float(np.median(sizes)), float(sizes.mean()), float(np.mean(red)), cost


def ones():
    return [np.ones(len(c)) for c in ARMS]


rows = [("every ratio 1", ones())]
for r6 in (0.94, 0.95, 0.96, 0.97, 0.98, 1.03, 1.05, 1.06):
    t = ones(); t[2] = np.full(len(ARMS[2]), r6)
    rows.append((f"C6 at {r6}, others 1", t))
for rc in (0.96, 1.04):
    rows.append((f"every ratio {rc}", [np.full(len(c), rc) for c in ARMS]))
if STUDY == "SDR":
    ratios = R.P.CALIBRATION_PILOT_RATIOS
    real = [np.array([ratios[f"{l}__{a}"] for l in labels]) for a, labels in (
        ("estimated_mechanisms", R.SDR_PRIMARY), ("crossfit_glm", T3), ("continuous_gaussian", T3))]
    for scale in (0.5, 1.0):
        rows.append((f"1 + {scale} x (X32a pilot ratio - 1)", [1 + scale * (x - 1) for x in real]))

print(f"{STUDY}: budget {R.SIZED_FAIL:.6f} over arms; cap {R.R_MAX}; {PER_DRAW:.2f} s per draw over the arms")
for cap_ratio in (0.94, 0.95, 0.96):
    print(f"  one cell at true ratio {cap_ratio}: P(fails its gate) at the cap {1 - float(R.P._calibration_pass(R.R_MAX, np.asarray(cap_ratio))):.2e}")
for pilot in (4000, 8000):
    for label, truths in rows:
        cap, med, mean, red, cost = run(truths, pilot)
        print(f"{STUDY} pilot {pilot} | {label} | P(cap) {cap:.3f} | median R {med:.0f} | mean R {mean:.0f} | "
              f"P(red) {red:.4f} | pilot + E[R] {cost:.1f} CPU-h", flush=True)
