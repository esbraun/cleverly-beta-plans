"""Independent check of the RMTL/RMST influence curve at the empirical NPMLE.

Discrete W, continuous distinct times, two causes.  Stratified Nelson-Aalen hazards and censoring
and the empirical propensity are the NPMLE, so the walk takes no step and the engine's influence
curve must equal the complex-step Gateaux derivative of the plug-in functional at P_n, computed
here from scratch (weighted Nelson-Aalen, Aalen-Johansen, exact step integral to tau).
tau lies past the last target time and between grid points.
"""
import sys
import warnings

import numpy as np
import pandas as pd

from cleverly.survival import ContinuousSurvivalTMLE, StratifiedNelsonAalen, engine

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
n = 160
W = rng.binomial(1, 0.5, n)
A = rng.binomial(1, 0.35 + 0.3 * W)
h1 = 0.5 * np.exp(0.4 * W - 0.5 * A)
h2 = 0.3 * np.exp(-0.3 * W + 0.4 * A)
T0 = rng.exponential(1 / (h1 + h2))
cause = np.where(rng.uniform(size=n) < h1 / (h1 + h2), 1, 2)
C = rng.exponential(1 / 0.2, n)
T = np.minimum(T0, C)
D = np.where(T0 <= C, cause, 0)
frame = pd.DataFrame({"time": T, "event": D, "A": A, "W": W.astype(float)})

times = np.sort(np.unique(T))
t1 = float(np.quantile(T[D > 0], 0.4))
tau = float(np.quantile(T[D > 0], 0.7))
tau = 0.5 * (times[times <= tau][-1] + times[times > tau][0])  # strictly between grid points
assert tau > t1


def exact_propensity(learner, L, A_, train, predict, folds, random_state):
    p = np.array([np.mean(A_[L[:, 0] == w] == 1) for w in L[:, 0]])
    return p[predict], None


engine._fit_propensity = exact_propensity


def fit(restricted):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return ContinuousSurvivalTMLE(
            [t1],
            restricted_horizons=restricted,
            cross_fit=False,
            hazard_library=[StratifiedNelsonAalen((0, 1))],
            censoring_library=[StratifiedNelsonAalen((0, 1))],
            random_state=0,
            causes={1: "c1", 2: "c2"},
            arms={"0": 0, "1": 1},
        ).fit(frame, time="time", event="event", treatment="A", baseline=["W"])


def functional(omega, kind, arm, cause, upto):
    """Plug-in of the weighted empirical law: kind 'rmtl' (cause) or 'risk' at upto."""
    total = omega.sum()
    value = 0.0
    for w in (0, 1):
        pw = omega[w == W].sum() / total
        s = (A == arm) & (w == W)
        surv = 1.0 + 0j
        F = 0.0 + 0j
        integral = 0.0 + 0j
        prev = 0.0
        for u in times:
            if u > upto:
                break
            integral += F * (u - prev)
            prev = u
            at_risk = omega[s & (T >= u)].sum()
            if at_risk == 0:
                continue
            dl = [omega[s & (T == u) & (D == j)].sum() / at_risk for j in (1, 2)]
            F += surv * dl[cause - 1]
            surv *= 1 - dl[0] - dl[1]
        integral += F * (upto - prev)
        value += pw * (integral if kind == "rmtl" else F)
    return value


def gateaux(kind, arm, cause, upto):
    base = np.full(n, 1.0 / n, dtype=complex)
    out = np.empty(n)
    h = 1e-30
    for i in range(n):
        omega = (1 - 1j * h) * base
        omega[i] += 1j * h
        out[i] = np.imag(functional(omega, kind, arm, cause, upto)) / h
    return out


with_r = fit((tau,))
without = fit(())
print("steps with/without:", with_r.record.steps, without.record.steps)
print("grid size with/without:", with_r.record.grid_size, without.record.grid_size)
worst = 0.0
for a in (0, 1):
    for j in (1, 2):
        est = with_r.rmtl(str(a), tau, f"c{j}")
        g = gateaux("rmtl", a, j, tau)
        psi = np.real(functional(np.full(n, 1.0 / n, dtype=complex), "rmtl", a, j, tau))
        e_psi, e_ic = abs(est.psi - psi), np.max(np.abs(est.influence_curve - g))
        worst = max(worst, e_ic)
        print(f"RMTL a={a} j={j}: psi err {e_psi:.2e}  IC err {e_ic:.2e}  sd(IC) {g.std():.3f}")
# RMST difference: -(sum_j RMTL_1j - sum_j RMTL_0j)
g_diff = -sum(gateaux("rmtl", 1, j, tau) - gateaux("rmtl", 0, j, tau) for j in (1, 2))
est = with_r.rmst("1", tau, versus="0")
print(f"RMST diff IC err {np.max(np.abs(est.influence_curve - g_diff)):.2e}")
est = with_r.rmtl("0", tau, "c2", versus="1")
g = gateaux("rmtl", 0, 2, tau) - gateaux("rmtl", 1, 2, tau)
print(f"RMTL 0 vs 1 cause 2 IC err {np.max(np.abs(est.influence_curve - g)):.2e}")
# Risks at the original target time: unchanged by the grid extension (saturated, no step)?
for name in without:
    a, b = without[name], with_r[name]
    d_psi = abs(a.psi - b.psi)
    d_ic = np.max(np.abs(a.influence_curve - b.influence_curve))
    if d_psi or d_ic:
        print(f"{name}: psi diff {d_psi:.2e} IC diff {d_ic:.2e}")
g = gateaux("risk", 1, 1, t1)
print(f"risk IC vs Gateaux err {np.max(np.abs(with_r['cif_regimen[1, c1 @ t=%g]' % t1].influence_curve - g)) if ('cif_regimen[1, c1 @ t=%g]' % t1) in with_r else 'name?'}")
r1, r0 = with_r.record, without.record
print("bounded_share", r1.bounded_share, r0.bounded_share)
print("last_time_floor_share", r1.last_time_floor_share, r0.last_time_floor_share)
print("off_grid_share", r1.off_grid_share, r0.off_grid_share)
