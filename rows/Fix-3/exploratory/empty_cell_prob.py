"""Rev 2: exact probability of a constant arm cell (review finding 20).

Usage (from cleverly-tmle, PYTHONPATH=.): python empty_cell_prob.py
Boundary law (stratified_law), arm 1 in V = 2: the cell is constant when no treated V = 2 row has
Y = 0 (the cell with no Y = 1 has negligible probability). Rare law (sim_fresh.py), arm 1 in
V = 2: no treated V = 2 row has Y = 1. Each is (1 - q)^n with q = P(V = 2, A = 1, Y = the missing
value); an empty cell is included, since it also has no row of that value.
"""
import numpy as np
from scipy.special import expit
from tests.studies import stratified_law as law
q = sum(law.P_V[2] * law.P_W_GIVEN_V[2, w] * law.propensity(w, 2) * (1 - expit(-0.8 + 1.0 + 0.6 * w + 0.9 * 2))
        for w in law.LEVELS_W)
for n in (500, 1000, 2000, 8000):
    print(f"boundary law n={n}: P(constant arm-1 cell in V=2) = {(1 - q) ** n:.4f}")
w = np.random.default_rng(1).normal(size=2_000_000)
r = 0.15 * np.mean(expit(0.1 + 0.5 * w - 0.4) * expit(-2.2 - 0.8 + 0.7 * w - 0.8))
for n in (2000,):
    print(f"rare law n={n}: P(constant arm-1 cell in V=2) = {(1 - r) ** n:.4f}")
