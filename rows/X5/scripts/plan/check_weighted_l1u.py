"""Plan rev 8, mutation M19 under the weighted static tilts: on the finite law of A.1 (W 8 levels),
the q-only TMLE limit with the plan's u and with the Lemma-1 u, under the pooled and the weighted
submodels (max |bias| over blocks).  Usage (from this folder): check_weighted_l1u.py"""
import numpy as np, pop, disc
disc.NW = 8
P, b = disc.tables(20261129)
L = disc.law_from(P, b)
blocks = [(1, 1), (1, 0), (0, 0)]
th0 = np.array([disc.theta_static(P, b, *k) for k in blocks])
wrong = disc.perturbed(L, 7)
for cell, keys in (("q", "Q"), ("g", "G"), ("none", "")):
    nu = {k: v.copy() for k, v in L.truth.items()}
    for k in keys:
        nu[k] = wrong[k]
    for mode in ("pooled", "weighted"):
        pop.STATIC_TILT = mode
        out = [np.max(np.abs(pop.static_fit(L, nu, blocks, ustyle=us) - th0)) for us in ("plan", "lemma1")]
        print(f"{cell:5s} {mode:8s}: plan u {out[0]:.2e}, Lemma-1 u {out[1]:.2e}")
