"""X81 plan rev 5, section 5.1: the sizing procedure of `adaptive-iptw-repeats` and its operating
characteristics, by frame count F of the extended sizing input.

Run from the cleverly-tmle checkout:  .venv/bin/python <this file>
Environment: SIMS (default 1000; 0 prints only today's readings), STAGES (frames per stage,
default "4000,8000"), SCEN (comma list of taumom, tau80, flat, stress2x, stresslow).
The plan's figures: SIMS=500 STAGES=4000,8000 SCEN=<one each>, seed 20261129.

The procedure (declared in 5.1):
  input  the gate's 2,000 single-draw readings x_j of the 20 known-mechanism cells, plus fresh PD
         frames on which the gate's four single-draw fits and the four repeats=5 fits both run.
         Pooled single-draw reading y_j over 2,000 + F frames; paired d_j (repeated minus single)
         over the F fresh frames, with a paired-bootstrap 99% interval.
  stages stage 1 adds 4,000 frames. Only if `per_arm_replicates` then finds no R (and nothing
         else stopped), stage 2 adds 8,000 more and the procedure reruns on all of them.
  shift  y_j + d_j where that interval excludes 0, y_j elsewhere.
  stops  a row whose interval lies wholly outside [-0.01, 0.01] (defect trigger: the procedure
         stops at that stage, stage 2 does not run on its account, and no R is declared);
         `per_arm_replicates` over the 7 distinct cells returning no R after the last stage; the
         duplicate check below 0.95 at the declared R.
  diagnosis triggers, not stops (reported beside an R): a row whose 99% interval
         z_j +/- 2.576 sigma_P excludes 1 (a confirmed departure, diagnosed before the
         declaration), and the family when |mean z - 1| >= OFF_MEAN. Neither changes R.
  R      the larger of `per_arm_replicates` (7 distinct cells, each represented by its member
         farthest from 1) and `replicates_from_pilot` (20 rows), counting only the R that exist.

Truth models for the simulated sizing runs (the true single-draw SE ratios of the 20 rows):
  taumom  a flat common mean plus one N(0, tau^2) departure per distinct cell, tau at its moment
          estimate (GLS Q(tau) = 6 df, 0.016), conditioned on the 7 readings: the headline.
  tau80   the same at tau 0.030, the 80% upper bound the duplicate check uses.
  flat    N(x, S), each cell about its own reading (the per-arm rule's own predictive; the most
          spread).
Then: the new frames' single-draw readings from N(true, S * 2000 / F) (S the gate's joint
bootstrap covariance, duplicates kept); the paired d_j from a true shift (0; +0.0003 with twice
the paired SD in stress2x; -0.005 in the lowest cell in stresslow) plus noise shared inside each
distinct cell, SD 0.0015 at 400 frames (review 3, `review3_pilot_noise.py`) scaled by
sqrt(400 / F). It reports P(no R), P(no R) given every true ratio inside [0.95, 1.05], the R
distribution, the expected sizing and study CPU, and the realised family pass probability at
the declared R under the simulated truth.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as tools  # noqa: E402

GATE = 2000
BOOT = 4000
SIMS = int(os.environ.get("SIMS", "1000"))
SEC_STUDY = 7.26  # one pd_repeats draw, four repeats=5 fits (review2_timing.py)
SEC_FRAME = 7.26 + 1.36  # one sizing frame: + the gate's four single-draw fits (rem3_timing.py)
D_SD_400 = 0.0015
rng = np.random.default_rng(20261129)

d = pd.read_parquet("tests/canonical/adaptive_iptw/property-replicates.parquet")
d = d[d.cell.str.contains("known_arms|known_regimes") & (d.property == "interval_calibration")]
E = d.pivot(index="replicate", columns="cell", values="estimate")
NAMES = [str(c).split("/")[-1].removesuffix("__correctly_specified") for c in E.columns]
E = E.to_numpy()
SE = d.pivot(index="replicate", columns="cell", values="std_error").to_numpy()
assert E.shape == (GATE, 20)


def ratio(idx: np.ndarray) -> np.ndarray:
    return SE[idx].mean(axis=0) / E[idx].std(axis=0, ddof=1)


x = ratio(np.arange(GATE))
S = np.cov(np.array([ratio(rng.integers(0, GATE, GATE)) for _ in range(BOOT)]), rowvar=False)
sd = np.sqrt(np.diag(S))
corr = S / np.outer(sd, sd)
_w, _Q = np.linalg.eigh(S)
L = _Q * np.sqrt(np.clip(_w, 0, None))  # S = L L^T; S is singular (ey0 and ey_never coincide)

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
label = np.array([groups.index(root(i)) for i in range(20)])
assert len(groups) == 7

# the duplicate check of rev 3, as a function of the readings and the pilot size
MC = 10_000
E7 = rng.standard_normal((MC, 7))
U7 = rng.standard_normal((MC, 7))
Z7 = rng.standard_normal((MC, 7))
N7 = rng.standard_normal((MC, 7))


def dup_check(y: np.ndarray, pilot: int, R: int) -> float:
    rep = [max(np.flatnonzero(label == g), key=lambda i: abs(y[i] - 1)) for g in range(7)]
    y7, S7 = y[rep], S[np.ix_(rep, rep)] * GATE / pilot
    L7 = np.linalg.cholesky(S7)
    e7 = E7 @ L7.T
    ss = float(((y7 - y7.mean()) ** 2).sum())
    tau = 0.1
    for t in np.arange(0, 0.1, 0.0025):
        v = e7 + t * U7
        if (((v - v.mean(1, keepdims=True)) ** 2).sum(1) <= ss).mean() <= 0.2:
            tau = t
            break
    P = np.ones((7, 7)) + tau**2 * np.eye(7)
    G = P @ np.linalg.inv(P + S7)
    m, V = G @ y7, P - G @ P
    w, Q = np.linalg.eigh((V + V.T) / 2)
    reading = m + Z7 @ (Q * np.sqrt(np.clip(w, 0, None))).T + np.sqrt(pilot / R) * (N7 @ L7.T)
    h = tools.Z * np.sqrt(np.diag(S7)) * np.sqrt(pilot / R)
    return float(((reading - h > 0.93) & (reading + h < 1.07)).all(axis=1).mean())


def procedure(y: np.ndarray, d_lo: np.ndarray, d_hi: np.ndarray, d: np.ndarray, pilot: int):
    """Return (R or None, reason)."""
    if ((d_lo > 0.01) | (d_hi < -0.01)).any():
        return None, "defect trigger"
    z = y + np.where((d_lo > 0) | (d_hi < 0), d, 0.0)
    pooled = tools.replicates_from_pilot(z.tolist(), pilot)
    rep = [max(np.flatnonzero(label == g), key=lambda i: abs(z[i] - 1)) for g in range(7)]
    per = tools.per_arm_replicates(z[rep].tolist(), pilot)
    if per["R"] is None:
        return None, "per_arm no R"
    R = max(r for r in (per["R"], pooled["R"]) if r is not None)
    if dup_check(z, pilot, R) < 0.95:
        return None, "duplicate check"
    departed = np.abs(z - 1) > tools.Z * tools.pilot_sigma(pilot)
    named = ", ".join(NAMES[i] for i in np.flatnonzero(departed))
    flags = ["diagnose " + named] if departed.any() else []
    flags += ["diagnose family"] if abs(float(z.mean()) - 1) >= tools.OFF_MEAN else []
    return R, "ok" + (" (" + "; ".join(flags) + ")" if flags else "")


def realised(true: np.ndarray, R: int) -> float:
    """Family pass probability at R under the simulated truth (7 distinct cells, farthest member)."""
    rep = [max(np.flatnonzero(label == g), key=lambda i: abs(true[i] - 1)) for g in range(7)]
    return float(np.prod(tools.cell_pass(true[rep], R, tools.C_FIT)))


REP = [max(np.flatnonzero(label == g), key=lambda i: abs(x[i] - 1)) for g in range(7)]
X7, S7G = x[REP], S[np.ix_(REP, REP)]


def gls_q(tau: float) -> float:
    W = np.linalg.inv(S7G + tau**2 * np.eye(7))
    one = np.ones(7)
    mu = one @ W @ X7 / (one @ W @ one)
    return float((X7 - mu) @ W @ (X7 - mu))


TAU_MOM = next(t for t in np.arange(0, 0.1, 0.0005) if gls_q(t) <= 6)  # Q(tau) = df


def truth_sampler(model: str):
    """A draw of the 20 true single-draw SE ratios given the gate's readings.

    flat:  N(x, S), each cell about its own reading (the per-arm rule's own predictive).
    tau:   a flat common mean plus one N(0, tau^2) departure per distinct cell, conditioned on
           the 7 readings (the duplicate check's model); rows inside a distinct cell keep their
           reading offsets and the flat posterior's within-cell residual.
    """
    if model == "flat":
        return lambda: x + L @ rng.standard_normal(20)
    tau = {"tau80": 0.030, "taumom": TAU_MOM}[model]
    P = np.ones((7, 7)) + tau**2 * np.eye(7)
    G = P @ np.linalg.inv(P + S7G)
    m, V = G @ X7, P - G @ P
    w, Q = np.linalg.eigh((V + V.T) / 2)
    root7 = Q * np.sqrt(np.clip(w, 0, None))

    def draw() -> np.ndarray:
        rho = m + root7 @ rng.standard_normal(7)
        e = L @ rng.standard_normal(20)
        return x + (rho - X7)[label] + (e - e[np.array(REP)[label]])

    return draw


print(f"gate readings: min {x.min():.4f} max {x.max():.4f}; groups {len(groups)}; sims {SIMS}; "
      f"tau moment estimate {TAU_MOM:.4f}")
at_gate = tools.per_arm_replicates(X7.tolist(), GATE)
print(f"per_arm_replicates at the 2,000-draw input alone: R {at_gate['R']}, "
      f"family at R_MAX {at_gate['family_wise']:.4f}")

for pilot in (GATE + 4000, GATE + 12000):
    R_now, why_now = procedure(x, -np.ones(20), np.ones(20), np.zeros(20), pilot)
    pooled_now = tools.replicates_from_pilot(x.tolist(), pilot)
    print(f"the procedure at today's readings and a pilot of {pilot}: R {R_now} ({why_now}); "
          f"pooled 20-row rule R {pooled_now['R']}; duplicate check at R "
          f"{dup_check(x, pilot, R_now) if R_now else float('nan'):.4f}")

SCENARIOS = {
    "flat": ("H2, truth flat about each reading", "flat", 1.0, 0.0),
    "tau80": ("H2, truth shrunk at tau 0.030 (80% bound)", "tau80", 1.0, 0.0),
    "taumom": ("H2, truth shrunk at the moment tau", "taumom", 1.0, 0.0),
    "stress2x": ("truth tau 0.030, paired SD x2, shift +0.0003", "tau80", 2.0, 0.0003),
    "stresslow": ("truth tau 0.030, true shift -0.005 in the lowest cell", "tau80", 1.0, None),
}
STAGES = tuple(int(f) for f in os.environ.get("STAGES", "4000,8000").split(","))
for key in [k for k in os.environ.get("SCEN", ",".join(SCENARIOS)).split(",") if k and SIMS]:
    stress, model, d_mult, delta = SCENARIOS[key]
    draw_truth = truth_sampler(model)
    print(f"--- {key}: {stress}; stages {STAGES}", flush=True)
    Rs, reasons, fam, frames_used, sizeable, none_sizeable = [], {}, [], [], 0, 0
    for _ in range(SIMS):
        true = draw_truth()
        shift = (np.where(label == label[np.argmin(x)], -0.005, 0.0) if delta is None
                 else np.full(20, delta))
        tot_y, tot_d, F = GATE * x, np.zeros(20), 0
        for k, Fk in enumerate(STAGES):
            if Fk == 0:
                break
            # stage k: Fk new frames; single-draw reading and paired noise on those frames
            yk = true + np.sqrt(GATE / Fk) * (L @ rng.standard_normal(20))
            sdk = d_mult * D_SD_400 * np.sqrt(400 / Fk)
            nk = sdk * rng.standard_normal(7)[label] + 0.2 * sdk * rng.standard_normal(20)
            tot_y, tot_d, F = tot_y + Fk * yk, tot_d + Fk * nk, F + Fk
            pilot = GATE + F
            y = tot_y / pilot
            d_sd = d_mult * D_SD_400 * np.sqrt(400 / F)
            dd = shift + tot_d / F
            R, why = procedure(y, dd - tools.Z * d_sd, dd + tools.Z * d_sd, dd, pilot)
            if why != "per_arm no R":
                break
        key = why if not why.startswith("ok") else "ok" + (
            " (diagnose cell)" if "diagnose " in why.replace("diagnose family", "") else "") + (
            " (diagnose family)" if "diagnose family" in why else "")
        reasons[key] = reasons.get(key, 0) + 1
        frames_used.append(F)
        ok = bool(np.all(np.abs(true + shift - 1) <= 0.05))
        sizeable += ok
        if why.startswith("ok"):
            Rs.append(R)
            fam.append(realised(true + shift, R))
        elif ok:
            none_sizeable += 1
    Rs, frames_used = np.array(Rs), np.array(frames_used)
    sizing_h = frames_used.mean() * SEC_FRAME / 3600
    cost = sizing_h + Rs.mean() * SEC_STUDY / 3600
    print(f"P(no R) {1 - Rs.size / SIMS:.3f}; P(no R | every true ratio in [0.95, 1.05]) "
          f"{none_sizeable / max(sizeable, 1):.3f} (P(sizeable) {sizeable / SIMS:.3f}); "
          f"P(second stage) {(frames_used > STAGES[0]).mean():.3f}; "
          f"{dict(sorted(reasons.items()))}; R mean {Rs.mean():.0f} sd {Rs.std():.0f} "
          f"q05/50/95 {np.percentile(Rs, [5, 50, 95]).astype(int).tolist()}; "
          f"expected sizing {sizing_h:.1f} CPU-h (stage 1 {STAGES[0] * SEC_FRAME / 3600:.1f}); "
          f"expected sizing + pd_repeats {cost:.1f} CPU-h; "
          f"realised family pass mean {np.mean(fam):.3f}", flush=True)
