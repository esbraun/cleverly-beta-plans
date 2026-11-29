"""Replay one slow replicate of an IPSI pilot cell and show where its loop stalls.

Usage: stall_q2.py <law> <cell> <seed> <rep> <passes>
Same draws as ownsd.py.  Prints, per pass, the solved score and Newton steps of each tilt
(g, u-bar, q, b) and the loop's largest score after the pass.
"""
import sys, numpy as np, pop, ownsd

v, cell, seed, rep, P = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
F = ownsd.LawF(v); Lg = pop.law_S(v); co = ownsd.glm_coefs(Lg)
tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
rng = np.random.default_rng(seed)
for r in range(rep + 1):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
for t in tags:
    if not t.startswith("p"):
        nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
for k in "GQBHR":
    x = nu[k]; print(k, "range", float(np.min(x)), float(np.max(x)))
pop.TILT_SCORES.clear(); pop.TILT_NEWTON.clear()
with np.errstate(all="ignore"):
    _, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ, max_pass=P)
S, Nw = pop.TILT_SCORES, pop.TILT_NEWTON
for p in range(0, len(S) // 4):
    if p < 10 or p % 10 == 0 or p == len(S) // 4 - 1:
        print(f"pass {p}: " + " ".join(f"{nm} {S[4*p+i]:.1e}/{Nw[4*p+i]}" for i, nm in enumerate(("g", "ubar", "q", "b"))))
print("passes", it)
