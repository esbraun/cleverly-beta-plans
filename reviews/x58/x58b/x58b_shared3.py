# Run from the cleverly-tmle clone: .venv/bin/python -I -c "import sys; sys.path[:0]=['.','src']; exec(open('../cleverly-beta-plans/reviews/x58/x58b/<script>').read())"
import numpy as np
exec(open('../cleverly-beta-plans/reviews/x58/x58b/x58b_k3.py').read().split("for n in (20, 26):")[0])
for u in ((2.5, 0.8), (3.5, 0.8)):
    law = laws.OatLaw(name="three_arm_shared", c=(-0.4, 0.0, 0.4), u=(u, u, u), v=laws.THREE_ARM_ACTIVE.v)
    cov, mass = nodes3(24)
    M, psis, psi_obs, st, sh, obs, eps = population(law, cov, mass)
    sdv = lambda c: float(np.sqrt(M @ c**2))
    corr = np.corrcoef(np.sqrt(M)[:, None] * st, rowvar=False)
    print("u", u, "psi", np.round(psis, 4), "corr", np.round(corr[np.triu_indices(3, 1)], 3))
    for a in (1, 2):
        full = sdv(st[:, a] - st[:, 0]); dropped = np.hypot(sdv(st[:, a]), sdv(st[:, 0])); ship = sdv(sh[:, a] - sh[:, 0])
        print(f"  ate[{a} vs 0]: stacked {full:.4f} dropped-cross ratio {dropped/full:.3f} shipped ratio {ship/full:.3f}")
    for a in range(3):
        print(f"  ey[{a}] shipped ratio {sdv(sh[:, a])/sdv(st[:, a]):.3f}")
