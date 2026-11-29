"""Time each IPSI pilot replicate of one cell and report the slow ones.

Usage: [OWN_MAXPASS=N] reptime.py <law> <cell> <R> <seed>
Same draws as ownsd.py for that seed.  Prints, for every replicate that takes over 5 s,
its index, wall time, pass count and the largest Newton step count of one tilt.
"""
import sys, time, numpy as np, pop, ownsd

v, cell, R_, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
F = ownsd.LawF(v); Lg = pop.law_S(v); co = ownsd.glm_coefs(Lg)
tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
rng = np.random.default_rng(seed)
T = []
for r in range(R_):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    for t in tags:
        if not t.startswith("p"):
            nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
    pop.TILT_NEWTON.clear(); s = time.time()
    try:
        with np.errstate(all="ignore"):
            _, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ)
    except np.linalg.LinAlgError:
        it = -1
    dt = time.time() - s; T.append(dt)
    if dt > 5:
        print(f"rep {r} {dt:.1f} s passes {it} max Newton {max(pop.TILT_NEWTON)}", flush=True)
T = np.array(T)
print(f"{v} {cell} R={R_} seed={seed} | median {np.median(T):.2f} s p99 {np.quantile(T, .99):.1f} s max {T.max():.1f} s total {T.sum():.0f} s", flush=True)
