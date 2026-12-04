"""Probe: censoring-step risk set at tied times (engine convention: event first).

Discrete grid u=1..K. Per row: event hazard le, censoring hazard lc (true, oracle).
At a time, event is checked first; a row with an event at u_k is not at risk for
censoring at u_k. Cumulative member total sum_k M_{k-1}(rho_k - 1) over censoring steps.
Compare risk sets: (a) engine's (exclude event rows at own time), (b) plan's literal
"observed time >= u_k" (event row at u_k gets label 'not censored' at u_k).
"""
import numpy as np

rng = np.random.default_rng(1)
K, n, R = 8, 2000, 2000
le, lc = 0.15, 0.10
tot_a, tot_b = [], []
for _ in range(R):
    # event-first discrete process
    alive = np.ones(n, bool); M = np.ones(n); sa = np.zeros(n); sb = np.zeros(n)
    for k in range(K):
        ev = alive & (rng.random(n) < le)
        cens = alive & ~ev & (rng.random(n) < lc)
        rho_a = np.where(cens, 0.0, 1.0 / (1 - lc))
        # (a) engine: rows at risk for censoring = alive & ~ev
        ra = alive & ~ev
        sa += np.where(ra, M * (rho_a - 1), 0.0)
        # (b) plan literal: alive rows incl. event rows at u_k, labelled uncensored
        sb += np.where(alive, M * (rho_a - 1), 0.0)
        M = np.where(ra & ~cens, M / (1 - lc), M)
        alive = alive & ~ev & ~cens
    tot_a.append(sa.sum()); tot_b.append(sb.sum())
tot_a, tot_b = np.array(tot_a), np.array(tot_b)
for name, t in (("engine risk set", tot_a), ("plan literal risk set", tot_b)):
    print(f"{name}: mean {t.mean():.2f}, sd {t.std():.2f}, z of mean per data set {t.mean()/t.std():.2f}")
