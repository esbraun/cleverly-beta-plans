"""Replay the C tail-pilot draws at 20,000 whose IC gap exceeds 0.10: where the gap comes from."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
from cleverly.learners import density as dm

DRAWS = [int(x) for x in sys.argv[1:]] or [2107, 951, 522, 300, 2891, 1066, 515, 2303]
for r in DRAWS:
    frame = law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r))
    w1, w2, a, y = law.columns(frame)
    fitted = fits.fit_density("C", frame)
    gap = fitted.influence_curve - fits.eif("C", frame)
    sd = fits.efficiency_sd("C")
    total = np.sum(gap**2)
    order = np.argsort(-gap**2)
    edges = dm.bin_edges(a, dm.default_density_bins(a.size))
    occ = dm.bin_occupancy(a, edges)
    r0 = fits.true_ratio("C", a, w1, w2)
    print(f"draw {r}: gap {np.std(gap)/sd:.4f}; top-5 share {gap[order[:5]]@gap[order[:5]]/total:.3f}; bins {edges.size-1}; far rows (A>12) {np.sum(a>12)}")
    for i in order[:4]:
        b = np.searchsorted(edges, a[i], 'right') - 1; bm = np.searchsorted(edges, a[i] - 1, 'right') - 1
        cnt = lambda k: int(np.sum((a >= edges[k]) & (a < edges[k+1])))
        print(f"   row a={a[i]:.3f} share {gap[i]**2/total:.3f} r_n={fitted.ratio[i]:.3f} r0={r0[i]:.3f} "
              f"| bin(a) {b} [{edges[b]:.3f},{edges[b+1]:.3f}) n={cnt(b)} occ={occ[b]} "
              f"| bin(a-1) {bm} [{edges[bm]:.3f},{edges[bm+1]:.3f}) n={cnt(bm)} occ={occ[bm]}")
    far = edges[edges > 8]
    print("   edges above 8:", np.round(far, 3).tolist())
    print("   counts above 8:", [int(np.sum((a >= x) & (a < z))) for x, z in zip(far[:-1], far[1:])])
    print("   far doses sorted:", np.round(np.sort(a[a > 12]), 2).tolist())
