"""Find law G's 20,000-draw ic_gap outlier among the 15 review draws of ic_gap_pos.py and
locate where its influence-curve gap sits (rows carrying the squared gap, their doses)."""
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
import cleverly.learners.density as dm

for d in range(15):
    f = law.draw("G", 20000, stream_seed(study.STUDY, "review_gappos", "G", 20000, d))
    fit = fits.fit_density("G", f)
    gap = fits.ic_gap("G", f, fit)
    if gap < 0.06:
        continue
    w1, w2, a, y = law.columns(f)
    diff = fit.influence_curve - fits.eif("G", f)
    diff = diff - diff.mean()
    sq = diff**2
    order = np.argsort(sq)[::-1]
    r0 = law.r0("G", a, w1, w2)
    edges = dm.bin_edges(a, dm.default_density_bins(a.size))
    print(f"draw {d}: gap {gap:.4f}; top-5 rows carry {sq[order[:5]].sum() / sq.sum():.2f} of the squared gap; "
          f"top-20 {sq[order[:20]].sum() / sq.sum():.2f}; bins {len(edges) - 1}; dose range [{a.min():.2f}, {a.max():.2f}]")
    for i in order[:6]:
        b = np.searchsorted(edges, a[i], side="right") - 1
        print(f"   row {i}: A {a[i]:.3f} (bin {b} [{edges[max(b,0)]:.3f}, {edges[min(b+1, len(edges)-1)]:.3f}]) W1 {w1[i]:+.2f} W2 {w2[i]:.0f} "
              f"r_n {fit.ratio[i]:.3f} r0 {r0[i]:.3f} resid {y[i] - law.q0(a[i], w1[i], w2[i]):+.2f} diff {diff[i]:+.2f}")
    print("   top edges:", np.round(edges[-6:], 3), " top doses:", np.round(np.sort(a)[-5:], 3))
    print("   bottom edges:", np.round(edges[:6], 3), " bottom doses:", np.round(np.sort(a)[:5], 3))
