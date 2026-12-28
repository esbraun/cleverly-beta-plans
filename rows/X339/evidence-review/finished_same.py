"""Verdicts and shares on ordinary random designs: python same.py out.npz (run per tree, then compared)."""
import sys, numpy as np
from cleverly import _model_scope as m
out = []; sh = []
for seed in range(3000):
    r = np.random.default_rng([340, seed]); G = r.integers(6, 40); n = 20*G; g = r.integers(0, G, n)
    k = r.integers(1, 5); W = r.normal(size=(n, k)); S = r.normal(size=G)[g]
    if seed % 3 == 0: W[:, 0] = S
    if seed % 3 == 1 and k > 1: W[:, 1] = W[:, 0] + 10**r.uniform(-4, 0)*S
    W = W*10**r.uniform(-3, 3, k) + r.normal(size=k)
    o = np.ones(n) if seed % 2 else r.exponential(size=n)
    out.append(m.between_cluster_direction(W, g, o))
    sh += list(m.cluster_shares(np.column_stack([np.ones(n), W])[:, None, :], np.ones((n, 1)), g, o))
np.savez(sys.argv[1], a=out, s=sh); print(np.mean(out), len(sh))
