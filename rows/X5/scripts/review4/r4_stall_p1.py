"""Review 4: do the S0 IPSI p1 / h1+p1 fits that ran all 2,000 passes in own5_S0_ipsi_p.txt
(seed 21, engine solver) converge with a larger cap, or are they stalled?  Replays the same draws
as ownsd.py, finds each replicate that needs >= 499 passes, and refits it at caps of 2,000,
10,000 and 40,000.  Run with POP_TILT=engine.  Usage: r4_stall_p1.py <cell> [seed] [R]"""
import sys, numpy as np
sys.path.insert(0, "../plan")
import ownsd, pop
cell = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 21
R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
Lg = pop.law_S("S0"); co = ownsd.glm_coefs(Lg); F = ownsd.LawF("S0")
tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
rng = np.random.default_rng(seed); slow = []
for r in range(R):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    for t in tags:
        if not t.startswith("p"):
            nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
    try:
        with np.errstate(all="ignore"):
            _, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ, max_pass=500)
    except np.linalg.LinAlgError:
        print(f"rep {r}: LinAlgError", flush=True); continue
    if it >= 499:
        slow.append((r, dd, nu))
print(f"{cell}: {len(slow)} replicates need >= 500 passes: {[s[0] for s in slow]}", flush=True)
for r, dd, nu in slow:
    for cap in (2000, 10000, 40000):
        with np.errstate(all="ignore"):
            _, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ, max_pass=cap)
        print(f"  rep {r} cap {cap}: passes {it + 1}{' (cap reached)' if it >= cap - 1 else ' (converged)'}", flush=True)
        if it < cap - 1:
            break
