"""Rep 604, call 9: the two inner solves streamed leaves at the sweep limit, refitted on
main's dense inputs and on streamed's, each plus symmetric noise of the observed input gap.
Reads cap604.pkl written by inv604b.py. Run with PYTHONPATH=src from cleverly-tmle 69ac9df02b."""
import pickle, sys, numpy as np
from cleverly.riesz.min_distance import coordinate_descent
C = pickle.load(open(sys.argv[1], "rb"))
S, D = C[("streamed", 9)], C[("dense", 9)]
for i in [i for i, x in enumerate(S) if not x[5]]:
    gs, ms, rs, ss, _, _ = S[i]; gd, md_, rd, sd, _, _ = D[i]
    scale = np.abs(gs - gd).max()
    print(i, "dense sweeps/converged", D[i][4], D[i][5], "max|dG|/max|G|", scale / np.abs(gd).max(),
          "asymmetry streamed", np.abs(gs - gs.T).max(), "dense", np.abs(gd - gd.T).max())
    print("  smallest eigenvalues dense", np.linalg.eigvalsh(gd)[:3], "streamed", np.linalg.eigvalsh(gs)[:3])
    rng = np.random.default_rng(0)
    for label, g, m, start in (("dense", gd, md_, sd), ("streamed", gs, ms, ss)):
        fails = 0
        for _ in range(200):
            e = rng.standard_normal(g.shape) * scale
            fails += not coordinate_descent(g + (e + e.T) / 2, m, rd, start).converged
        print(f"  {label} + symmetric noise of that size: {fails} of 200 at the sweep limit")
