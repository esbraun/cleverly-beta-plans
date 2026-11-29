"""For every replicate of an S0 IPSI cell (seed 21, R = 1,000, POP_TILT=engine, the pilot's
max_pass of 2,000), count the inner solves that return singular_hessian, and list each fit with
more than one, with the pass and position of each extra code and its column RMS.  Tests the plan's
attribution of the 13 extra codes of S0 p1 and S0 h1+p1 to the two refused fits.
Usage (from this folder): POP_TILT=engine r6_sing_all.py <cell> [R]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
CELL = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
F = ownsd.LawF("S0"); rng = np.random.default_rng(21)
co = ownsd.glm_coefs(pop.law_S("S0")); tags = CELL.split("+")
pk = next((t for t in tags if t.startswith("p")), "pc")
orig = pop.tilt; calls = []
def tilt(off, C, y, w, iters=200, tol=1e-14):
    beta = orig(off, C, y, w, iters=iters, tol=tol)
    C = np.asarray(C, float).reshape(len(y), -1)
    calls.append((C.shape[1], pop.TILT_FAIL[-1] if pop.TILT_FAIL else None,
                  np.round(np.sqrt(np.mean(C ** 2, axis=0)), 4).tolist()))
    return beta
pop.tilt = tilt
total = 0
for r in range(R):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    for t in tags:
        if not t.startswith("p"):
            nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
    calls.clear()
    with np.errstate(all="ignore"):
        e, it = ownsd.ipsi_est(dd, nu, pk, False, max_pass=2000)
    s = [(i, k, rms) for i, (k, f, rms) in enumerate(calls) if f == "singular_hessian"]
    total += len(s)
    finite = all(np.isfinite(v) for v in e.values())
    if len(s) != 1 or not finite:
        print(f"replicate {r}: passes {it + 1}, finite {finite}, singular codes {len(s)}")
        for i, k, rms in s[:20]:
            print(f"   solve {i} (pass {i // 3}, position {i % 3}): {k} columns, RMS {rms}")
    pop.TILT_FAIL.clear(); pop.TILT_SCORES.clear(); pop.TILT_NEWTON.clear()
print(f"{CELL}: {R} fits, singular-Hessian codes {total}")
